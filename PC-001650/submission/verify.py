#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-001650 (PC-1650):
"Theoretical prediction of activity-dependent multi-regime energy spectra in wet active polar emulsions"

Uses ONLY Python stdlib, numpy, and scipy (no numba, no network).
Runtime target: ~1-3 minutes on a multicore CPU (< 5 minutes even under shared load).

Verifies:
  1. Analytical dressed Landau-Brazovskii + anchoring dispersion, droplet lattice spacing,
     capillary mixing threshold zeta_mix, mixed-phase polar screening wavenumber q_P,
     Miesowicz polar viscosity renormalization, and exact 2D Matern-1 self-convolution M(q/q_P).
  2. Exact passive thermodynamic dissipation law d(E+F)/dt = -D_tot (zeta=0) and
     exact Voituriez-Simha-Ramaswamy linear extensile bend growth rate (float64).
  3. Live 2D pseudo-spectral simulations of the Carenza-Biferale-Gonnella (2020) PDEs
     with their exact fixed passive parameters across the morphological transition
     (zeta = 0.013, 0.020, 0.030, 0.050), plus direct control runs:
       - linear unsteady Stokes (rho=1, v.grad v = 0),
       - quasi-static Stokes (rho=0),
       - larger-box L=448 (k_1024 = 2.3, 4.6, 6.9, 9.1, ...) Range-I test.
  4. Zero-free-parameter Wiener-Khinchin unsteady-Stokes transfer factor T_US(q)
     from live temporal stress autocorrelations, zero-shape-parameter Matern-1 spectral
     fit (R^2 > 0.96) in the mixed phase, scale-independent Miesowicz passive dissipation
     fraction f_pas(q), and quantitative assertions on Ranges I, II, III.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.fft import rfft2, irfft2
from scipy.special import kv, j0


# Exact fixed passive parameters of Carenza, Biferale, & Gonnella (2020),
# Phys. Rev. Fluids 5, 011302 (arXiv:1906.05968), with c_bih = 3e-2 matching
# the Bari free-energy convention +(c/2)(nabla^2 phi)^2 (arXiv:1902.07251, 1909.11809).
CBG_PARAMS = dict(
    a=4.0e-3,
    phi0=2.0,
    phi_cr=1.0,
    phi_bar=0.5,      # 25:75 active:passive composition (phi0 / 4)
    k_phi=-6.0e-3,
    c_bih=3.0e-2,     # +(c_bih/2)*(nabla^2 phi)^2 in F => +c_bih*nabla^4 phi in mu
    alpha=1.0e-3,
    k_P=1.0e-2,
    beta=1.0e-2,
    M=0.1,
    Gamma=1.0,
    xi=1.1,
    eta=5.0 / 6.0,
    rho=1.0,
)


class PureNumpyCBGSolver:
    """Pure NumPy + SciPy 2D pseudo-spectral ETD-AB2 solver for the CBG PDEs."""

    def __init__(self, N=160, L=320.0, zeta=0.013, mode="ns", params=None,
                 dealias_frac=2.0 / 3.0, dtype=np.float64):
        self.N = N
        self.L = float(L)
        self.dx = self.L / N
        self.zeta = float(zeta)
        self.mode = mode
        self.rdtype = np.dtype(dtype)
        self.cdtype = np.dtype(np.complex64 if self.rdtype == np.float32 else np.complex128)
        self.p = dict(CBG_PARAMS)
        if params is not None:
            self.p.update(params)

        kx_int = np.fft.fftfreq(N, d=1.0 / N)
        ky_int = np.fft.rfftfreq(N, d=1.0 / N)
        KX, KY = np.meshgrid(kx_int, ky_int, indexing="ij")
        K_int = np.sqrt(KX**2 + KY**2)

        fac = 2.0 * np.pi / self.L
        qx = fac * KX
        qy = fac * KY
        q2 = qx**2 + qy**2
        q4 = q2**2
        q6 = q2 * q4
        q2_safe = np.where(q2 > 0.0, q2, 1.0)
        inv_q2 = np.where(q2 > 0.0, 1.0 / q2_safe, 0.0)

        self.qx = qx.astype(self.rdtype)
        self.qy = qy.astype(self.rdtype)
        self.iqx = (1j * qx).astype(self.cdtype)
        self.iqy = (1j * qy).astype(self.cdtype)
        self.q2 = q2.astype(self.rdtype)
        self.q4 = q4.astype(self.rdtype)
        self.q6 = q6.astype(self.rdtype)
        self.inv_q2 = inv_q2.astype(self.rdtype)
        self.qx2_m_qy2 = (qx**2 - qy**2).astype(self.rdtype)
        self.qx_qy = (qx * qy).astype(self.rdtype)
        # Fourier operators for velocity & symmetric strain rate directly from vorticity:
        # vx_h = (i qy / q^2) w_h, vy_h = (-i qx / q^2) w_h
        # Dxx_h = -(qx qy / q^2) w_h, Dxy_h = 0.5 * ((qx^2 - qy^2) / q^2) w_h
        self.op_vx = (1j * qy * inv_q2).astype(self.cdtype)
        self.op_vy = (-1j * qx * inv_q2).astype(self.cdtype)
        self.op_Dxx = (-(qx * qy) * inv_q2).astype(self.rdtype)
        self.op_Dxy = (0.5 * (qx**2 - qy**2) * inv_q2).astype(self.rdtype)

        # Float64 copies for double-precision diagnostics
        self.q2_64 = q2
        self.q4_64 = q4
        self.iqx_64 = 1j * qx
        self.iqy_64 = 1j * qy
        self.inv_q2_64 = inv_q2
        self.qx2_m_qy2_64 = qx**2 - qy**2
        self.qx_qy_64 = qx * qy

        k_cut = dealias_frac * (N / 2.0)
        self.dealias = (K_int <= k_cut)
        self.dealias[0, 0] = True
        self.dealias_f = self.dealias.astype(self.rdtype)
        self.dealias_f64 = self.dealias.astype(np.float64)

        mult = np.full(q2.shape, 2.0)
        mult[:, 0] = 1.0
        if N % 2 == 0:
            mult[:, -1] = 1.0
        self.mult = mult
        self.shell_idx = np.rint(K_int).astype(np.int32)
        self.n_shells = N // 2 + 1

        p = self.p
        self.L_phi_64 = -p["M"] * (p["k_phi"] * q4 + p["c_bih"] * q6)
        self.L_P_64 = -(p["k_P"] / p["Gamma"]) * q2
        self.L_w_64 = -(p["eta"] / p["rho"]) * q2 if p["rho"] > 0 else np.zeros_like(q2)

        self.c_a_phicr2 = self.rdtype.type(p["a"] / p["phi_cr"]**2)
        self.c_phi0 = self.rdtype.type(p["phi0"])
        self.c_phicr = self.rdtype.type(p["phi_cr"])
        self.c_alpha = self.rdtype.type(p["alpha"])
        self.c_alpha_2phicr = self.rdtype.type(p["alpha"] / (2.0 * p["phi_cr"]))
        self.c_kphi = self.rdtype.type(p["k_phi"])
        self.c_cbih = self.rdtype.type(p["c_bih"])
        self.c_kP = self.rdtype.type(p["k_P"])
        self.c_beta = self.rdtype.type(p["beta"])
        self.c_M = self.rdtype.type(p["M"])
        self.c_invG = self.rdtype.type(1.0 / p["Gamma"])
        self.c_xi = self.rdtype.type(p["xi"])
        self.c_half_xi = self.rdtype.type(0.5 * p["xi"])
        self.c_zeta = self.rdtype.type(self.zeta)
        self.c_inv_eta = self.rdtype.type(1.0 / p["eta"])
        self.c_inv_rho = self.rdtype.type(1.0 / p["rho"]) if p["rho"] > 0 else self.rdtype.type(0.0)
        self.c_half = self.rdtype.type(0.5)
        self.phi_mean_h00 = self.cdtype.type(p["phi_bar"] * (N * N))

        nh = N // 2 + 1
        self._b1 = np.empty((7, N, nh), dtype=self.cdtype)
        self._b2 = np.empty((5, N, nh), dtype=self.cdtype)
        self._f1 = np.empty((3, N, N), dtype=self.rdtype)
        self._f2 = np.empty((5, N, N), dtype=self.rdtype)
        self._f3 = np.empty((6, N, N), dtype=self.rdtype)

    def init_random(self, seed=42, smooth_finite=False):
        rng = np.random.default_rng(seed)
        p = self.p
        N = self.N
        if smooth_finite:
            # Mild smooth random perturbation (std(phi)=0.14, |P|=0.30, exact mean phi_bar=0.5),
            # matching the amplitude reached at t~8000 of linear Brazovskii growth from white noise,
            # so every run avoids the ~8000-unit linear spinodal wait while staying mild for Stokes.
            q_mag = np.sqrt(self.q2_64)
            filt = np.exp(-0.5 * ((q_mag - 0.45) / 0.25)**2)
            filt[0, 0] = 0.0
            dphi = irfft2(rfft2(rng.standard_normal((N, N)), workers=1) * filt, s=(N, N), workers=1)
            dphi *= 0.14 / max(float(np.std(dphi)), 1e-12)
            phi = np.clip(p["phi_bar"] + dphi, 0.0, p["phi0"])
            phi += p["phi_bar"] - np.mean(phi)
            ang = irfft2(rfft2(rng.standard_normal((N, N)), workers=1) * np.exp(-3.0 * self.q2_64), s=(N, N), workers=1)
            ang *= np.pi / max(float(np.std(ang)), 1e-12)
            amp = 0.30
            Px = amp * np.cos(ang)
            Py = amp * np.sin(ang)
        else:
            phi = p["phi_bar"] + rng.uniform(-p["phi_cr"] / 10.0, p["phi_cr"] / 10.0, (N, N))
            phi += p["phi_bar"] - np.mean(phi)
            angle = rng.uniform(0.0, 2.0 * np.pi, (N, N))
            amp = rng.uniform(0.0, 1.0, (N, N))
            Px = amp * np.cos(angle)
            Py = amp * np.sin(angle)
        stack = rfft2(np.stack([phi, Px, Py]).astype(self.rdtype), axes=(-2, -1), workers=1) * self.dealias_f
        stack[0, 0, 0] = self.phi_mean_h00
        w_h = np.zeros_like(stack[0])
        return stack[0].copy(), stack[1].copy(), stack[2].copy(), w_h

    def rhs_nonlinear(self, phi_h, Px_h, Py_h, w_h):
        N = self.N

        b1 = self._b1
        b1[0] = phi_h
        b1[1] = Px_h
        b1[2] = Py_h
        b1[3] = self.iqx * Px_h
        b1[4] = self.iqy * Px_h
        b1[5] = self.iqx * Py_h
        b1[6] = self.iqy * Py_h
        phi, Px, Py, dPx_x, dPx_y, dPy_x, dPy_y = irfft2(b1, s=(N, N), axes=(-2, -1), workers=1)

        P2 = Px * Px + Py * Py
        f1 = self._f1
        f1[0] = self.c_a_phicr2 * phi * (phi - self.c_phi0) * (phi - self.c_phicr) - self.c_alpha_2phicr * P2
        cp = self.c_alpha * ((phi - self.c_phicr) / self.c_phicr - P2)
        f1[1] = cp * Px
        f1[2] = cp * Py
        mu_nl_h, hx_nl_h, hy_nl_h = rfft2(f1, axes=(-2, -1), workers=1) * self.dealias_f

        divP_h = self.iqx * Px_h + self.iqy * Py_h
        mu_h = mu_nl_h + (self.c_kphi * self.q2 + self.c_cbih * self.q4) * phi_h - self.c_beta * divP_h
        hx_h = hx_nl_h - self.c_kP * self.q2 * Px_h - self.c_beta * self.iqx * phi_h
        hy_h = hy_nl_h - self.c_kP * self.q2 * Py_h - self.c_beta * self.iqy * phi_h

        b2 = self._b2
        b2[0] = self.iqx * mu_h
        b2[1] = self.iqy * mu_h
        b2[2] = hx_h
        b2[3] = hy_h
        dmu_x, dmu_y, hx, hy = irfft2(b2[:4], s=(N, N), axes=(-2, -1), workers=1)

        f2 = self._f2
        f2[0] = -(phi * dmu_x + hx * dPx_x + hy * dPy_x)
        f2[1] = -(phi * dmu_y + hx * dPx_y + hy * dPy_y)
        f2[2] = self.c_half * (Px * hy - Py * hx)
        f2[3] = -self.c_half_xi * (Px * hy + Py * hx) - self.c_zeta * phi * Px * Py
        f2[4] = -self.c_xi * (Px * hx - Py * hy) - self.c_zeta * phi * (Px * Px - Py * Py)
        f2_h = rfft2(f2, axes=(-2, -1), workers=1) * self.dealias_f

        curl_tot_h = (self.iqx * f2_h[1] - self.iqy * f2_h[0]
                      + self.q2 * f2_h[2]
                      - self.qx2_m_qy2 * f2_h[3]
                      + self.qx_qy * f2_h[4])

        if self.mode == "stokes":
            w_h = (self.inv_q2 * self.c_inv_eta) * curl_tot_h
            w_h[0, 0] = 0.0

        b2[0] = self.op_vx * w_h
        b2[1] = self.op_vy * w_h
        b2[2] = w_h
        b2[3] = self.op_Dxx * w_h
        b2[4] = self.op_Dxy * w_h
        vx, vy, w_r, Dxx, Dxy = irfft2(b2, s=(N, N), axes=(-2, -1), workers=1)

        f3 = self._f3
        f3[0] = phi * vx
        f3[1] = phi * vy
        f3[2] = -(vx * dPx_x + vy * dPx_y) - self.c_half * w_r * Py + self.c_xi * (Dxx * Px + Dxy * Py)
        f3[3] = -(vx * dPy_x + vy * dPy_y) + self.c_half * w_r * Px + self.c_xi * (Dxy * Px - Dxx * Py)
        if self.mode == "ns":
            f3[4] = vx * w_r
            f3[5] = vy * w_r
            f3_h = rfft2(f3, axes=(-2, -1), workers=1) * self.dealias_f
            adv_w_h = -(self.iqx * f3_h[4] + self.iqy * f3_h[5])
        else:
            f3_h = rfft2(f3[:4], axes=(-2, -1), workers=1) * self.dealias_f
            adv_w_h = self.rdtype.type(0.0)

        N_phi_h = -(self.iqx * f3_h[0] + self.iqy * f3_h[1]) - (self.c_M * self.q2) * (mu_nl_h - self.c_beta * divP_h)
        N_phi_h[0, 0] = 0.0
        N_Px_h = f3_h[2] + (hx_nl_h - self.c_beta * self.iqx * phi_h) * self.c_invG
        N_Py_h = f3_h[3] + (hy_nl_h - self.c_beta * self.iqy * phi_h) * self.c_invG

        if self.mode == "stokes":
            N_w_h = np.zeros_like(w_h)
        else:
            N_w_h = adv_w_h + curl_tot_h * self.c_inv_rho
            N_w_h[0, 0] = 0.0

        return N_phi_h, N_Px_h, N_Py_h, N_w_h, w_h, curl_tot_h

    def _etd_ab2_coeffs(self, L_op_64, dt):
        z = L_op_64 * dt
        E = np.exp(z)
        small = np.abs(z) < 1e-4
        zs = np.where(small, 1.0, z)
        phi1 = np.where(small, 1.0 + z / 2.0 + z**2 / 6.0 + z**3 / 24.0, np.expm1(zs) / zs)
        phi2 = np.where(small, 0.5 + z / 6.0 + z**2 / 24.0 + z**3 / 120.0, (np.expm1(zs) - zs) / (zs**2))
        return (E.astype(self.rdtype), (dt * (phi1 + phi2)).astype(self.rdtype),
                (-dt * phi2).astype(self.rdtype), (dt * phi1).astype(self.rdtype))

    def integrate(self, phi_h, Px_h, Py_h, w_h, n_steps, dt, sample_every=0, callback=None):
        E_phi, a1_phi, a2_phi, b1_phi = self._etd_ab2_coeffs(self.L_phi_64, dt)
        E_P, a1_P, a2_P, b1_P = self._etd_ab2_coeffs(self.L_P_64, dt)
        E_w, a1_w, a2_w, b1_w = self._etd_ab2_coeffs(self.L_w_64, dt)

        prev = None
        for step in range(n_steps):
            N_phi, N_Px, N_Py, N_w, w_h, curl_tot_h = self.rhs_nonlinear(phi_h, Px_h, Py_h, w_h)
            if prev is None:
                phi_h = E_phi * phi_h + b1_phi * N_phi
                Px_h = E_P * Px_h + b1_P * N_Px
                Py_h = E_P * Py_h + b1_P * N_Py
                if self.mode != "stokes":
                    w_h = E_w * w_h + b1_w * N_w
            else:
                p_phi, p_Px, p_Py, p_w = prev
                phi_h = E_phi * phi_h + a1_phi * N_phi + a2_phi * p_phi
                Px_h = E_P * Px_h + a1_P * N_Px + a2_P * p_Px
                Py_h = E_P * Py_h + a1_P * N_Py + a2_P * p_Py
                if self.mode != "stokes":
                    w_h = E_w * w_h + a1_w * N_w + a2_w * p_w
            phi_h[0, 0] = self.phi_mean_h00
            prev = (N_phi, N_Px, N_Py, N_w)

            if callback is not None and sample_every > 0 and ((step + 1) % sample_every == 0):
                callback(step + 1, (step + 1) * dt, phi_h, Px_h, Py_h, w_h, curl_tot_h)

        if self.mode == "stokes":
            _, _, _, _, w_h, _ = self.rhs_nonlinear(phi_h, Px_h, Py_h, w_h)
        return phi_h, Px_h, Py_h, w_h

    def step_etd2rk(self, phi_h, Px_h, Py_h, w_h, dt):
        """2nd-order ETD2RK used for exact float64 short-time validation checks."""
        def fac(L_op):
            z = L_op * dt
            E = np.exp(z)
            small = np.abs(z) < 1e-4
            zs = np.where(small, 1.0, z)
            phi1 = np.where(small, 1.0 + z / 2.0 + z**2 / 6.0, np.expm1(zs) / zs)
            phi2 = np.where(small, 0.5 + z / 6.0 + z**2 / 24.0, (np.expm1(zs) - zs) / (zs**2))
            return E, dt * phi1, dt * phi2

        E_phi, c1_phi, c2_phi = fac(self.L_phi_64)
        E_P, c1_P, c2_P = fac(self.L_P_64)
        E_w, c1_w, c2_w = fac(self.L_w_64)
        N1_phi, N1_Px, N1_Py, N1_w, w_h, _ = self.rhs_nonlinear(phi_h, Px_h, Py_h, w_h)
        phi_a = E_phi * phi_h + c1_phi * N1_phi
        Px_a = E_P * Px_h + c1_P * N1_Px
        Py_a = E_P * Py_h + c1_P * N1_Py
        w_a = w_h if self.mode == "stokes" else E_w * w_h + c1_w * N1_w
        N2_phi, N2_Px, N2_Py, N2_w, w_a, _ = self.rhs_nonlinear(phi_a, Px_a, Py_a, w_a)
        phi_n = phi_a + c2_phi * (N2_phi - N1_phi)
        Px_n = Px_a + c2_P * (N2_Px - N1_Px)
        Py_n = Py_a + c2_P * (N2_Py - N1_Py)
        if self.mode == "stokes":
            _, _, _, _, w_n, _ = self.rhs_nonlinear(phi_n, Px_n, Py_n, w_a)
        else:
            w_n = w_a + c2_w * (N2_w - N1_w)
        return phi_n, Px_n, Py_n, w_n

    def free_energy_and_dissipation(self, phi_h, Px_h, Py_h, w_h):
        p = self.p
        N = self.N
        phi_h = phi_h.astype(np.complex128)
        Px_h = Px_h.astype(np.complex128)
        Py_h = Py_h.astype(np.complex128)
        w_h = w_h.astype(np.complex128)

        phi = irfft2(phi_h, s=(N, N), workers=1)
        Px = irfft2(Px_h, s=(N, N), workers=1)
        Py = irfft2(Py_h, s=(N, N), workers=1)
        P2 = Px**2 + Py**2
        dphi_x = irfft2(self.iqx_64 * phi_h, s=(N, N), workers=1)
        dphi_y = irfft2(self.iqy_64 * phi_h, s=(N, N), workers=1)
        lap_phi = irfft2(-self.q2_64 * phi_h, s=(N, N), workers=1)
        dPx_x = irfft2(self.iqx_64 * Px_h, s=(N, N), workers=1)
        dPx_y = irfft2(self.iqy_64 * Px_h, s=(N, N), workers=1)
        dPy_x = irfft2(self.iqx_64 * Py_h, s=(N, N), workers=1)
        dPy_y = irfft2(self.iqy_64 * Py_h, s=(N, N), workers=1)

        f = ((p["a"] / (4.0 * p["phi_cr"]**2)) * phi**2 * (phi - p["phi0"])**2
             + 0.5 * p["k_phi"] * (dphi_x**2 + dphi_y**2)
             + 0.5 * p["c_bih"] * lap_phi**2
             - 0.5 * p["alpha"] * ((phi - p["phi_cr"]) / p["phi_cr"]) * P2
             + 0.25 * p["alpha"] * P2**2
             + 0.5 * p["k_P"] * (dPx_x**2 + dPx_y**2 + dPy_x**2 + dPy_y**2)
             + p["beta"] * (Px * dphi_x + Py * dphi_y))
        F_area = float(np.mean(f))

        mu_nl = (p["a"] / p["phi_cr"]**2) * phi * (phi - p["phi0"]) * (phi - p["phi_cr"]) \
                - (p["alpha"] / (2.0 * p["phi_cr"])) * P2
        cp = p["alpha"] * ((phi - p["phi_cr"]) / p["phi_cr"] - P2)
        mu_nl_h, hx_nl_h, hy_nl_h = rfft2(np.stack([mu_nl, cp * Px, cp * Py]), axes=(-2, -1), workers=1) * self.dealias_f64
        divP_h = self.iqx_64 * Px_h + self.iqy_64 * Py_h
        mu_h = mu_nl_h + (p["k_phi"] * self.q2_64 + p["c_bih"] * self.q4_64) * phi_h - p["beta"] * divP_h
        hx_h = hx_nl_h - p["k_P"] * self.q2_64 * Px_h - p["beta"] * self.iqx_64 * phi_h
        hy_h = hy_nl_h - p["k_P"] * self.q2_64 * Py_h - p["beta"] * self.iqy_64 * phi_h

        dmu_x = irfft2(self.iqx_64 * mu_h, s=(N, N), workers=1)
        dmu_y = irfft2(self.iqy_64 * mu_h, s=(N, N), workers=1)
        hx = irfft2(hx_h, s=(N, N), workers=1)
        hy = irfft2(hy_h, s=(N, N), workers=1)
        vx = irfft2((self.iqy_64 * self.inv_q2_64) * w_h, s=(N, N), workers=1)
        vy = irfft2((-self.iqx_64 * self.inv_q2_64) * w_h, s=(N, N), workers=1)
        w_r = irfft2(w_h, s=(N, N), workers=1)

        E_kin = 0.5 * p["rho"] * float(np.mean(vx**2 + vy**2))
        D_tot = (p["eta"] * float(np.mean(w_r**2))
                 + p["M"] * float(np.mean(dmu_x**2 + dmu_y**2))
                 + (1.0 / p["Gamma"]) * float(np.mean(hx**2 + hy**2)))
        return E_kin, F_area, D_tot

    def compute_diagnostics(self, phi_h, Px_h, Py_h, w_h):
        """Double-precision spectral diagnostics."""
        p = self.p
        N = self.N
        phi_h = phi_h.astype(np.complex128)
        Px_h = Px_h.astype(np.complex128)
        Py_h = Py_h.astype(np.complex128)
        w_h = w_h.astype(np.complex128)

        phi = irfft2(phi_h, s=(N, N), workers=1)
        Px = irfft2(Px_h, s=(N, N), workers=1)
        Py = irfft2(Py_h, s=(N, N), workers=1)
        P2 = Px * Px + Py * Py

        mu_nl = (p["a"] / p["phi_cr"]**2) * phi * (phi - p["phi0"]) * (phi - p["phi_cr"]) \
                - (p["alpha"] / (2.0 * p["phi_cr"])) * P2
        cp = p["alpha"] * ((phi - p["phi_cr"]) / p["phi_cr"] - P2)
        mu_nl_h, hx_nl_h, hy_nl_h = rfft2(np.stack([mu_nl, cp * Px, cp * Py]), axes=(-2, -1), workers=1) * self.dealias_f64
        divP_h = self.iqx_64 * Px_h + self.iqy_64 * Py_h
        mu_h = mu_nl_h + (p["k_phi"] * self.q2_64 + p["c_bih"] * self.q4_64) * phi_h - p["beta"] * divP_h
        hx_h = hx_nl_h - p["k_P"] * self.q2_64 * Px_h - p["beta"] * self.iqx_64 * phi_h
        hy_h = hy_nl_h - p["k_P"] * self.q2_64 * Py_h - p["beta"] * self.iqy_64 * phi_h

        dmu_x = irfft2(self.iqx_64 * mu_h, s=(N, N), workers=1)
        dmu_y = irfft2(self.iqy_64 * mu_h, s=(N, N), workers=1)
        hx = irfft2(hx_h, s=(N, N), workers=1)
        hy = irfft2(hy_h, s=(N, N), workers=1)
        dPx_x = irfft2(self.iqx_64 * Px_h, s=(N, N), workers=1)
        dPx_y = irfft2(self.iqy_64 * Px_h, s=(N, N), workers=1)
        dPy_x = irfft2(self.iqx_64 * Py_h, s=(N, N), workers=1)
        dPy_y = irfft2(self.iqy_64 * Py_h, s=(N, N), workers=1)

        curl_bin_h = (self.iqx_64 * rfft2(-phi * dmu_y, workers=1) - self.iqy_64 * rfft2(-phi * dmu_x, workers=1)) * self.dealias_f64
        curl_pE_h = (self.iqx_64 * rfft2(-(hx * dPx_y + hy * dPy_y), workers=1)
                     - self.iqy_64 * rfft2(-(hx * dPx_x + hy * dPy_x), workers=1)) * self.dealias_f64
        curl_pa_h = self.q2_64 * (rfft2(0.5 * (Px * hy - Py * hx), workers=1) * self.dealias_f64)
        curl_pxi_h = (-self.qx2_m_qy2_64 * rfft2(-0.5 * p["xi"] * (Px * hy + Py * hx), workers=1)
                      + self.qx_qy_64 * rfft2(-p["xi"] * (Px * hx - Py * hy), workers=1)) * self.dealias_f64
        curl_pol_h = curl_pE_h + curl_pa_h + curl_pxi_h
        curl_act_h = (-self.qx2_m_qy2_64 * rfft2(-self.zeta * phi * Px * Py, workers=1)
                      + 2.0 * self.qx_qy_64 * rfft2(-0.5 * self.zeta * phi * (Px * Px - Py * Py), workers=1)) * self.dealias_f64
        curl_tot_h = curl_bin_h + curl_pol_h + curl_act_h

        if self.mode == "stokes":
            w_h = (self.inv_q2_64 / p["eta"]) * curl_tot_h
            w_h[0, 0] = 0.0

        vx = irfft2((self.iqy_64 * self.inv_q2_64) * w_h, s=(N, N), workers=1)
        vy = irfft2((-self.iqx_64 * self.inv_q2_64) * w_h, s=(N, N), workers=1)
        w_r = irfft2(w_h, s=(N, N), workers=1)
        adv_w_h = -(self.iqx_64 * rfft2(vx * w_r, workers=1) + self.iqy_64 * rfft2(vy * w_r, workers=1)) * self.dealias_f64

        norm = 1.0 / (N**4)
        psi_h = self.inv_q2_64 * w_h
        inv_q4 = self.inv_q2_64**2

        def ssum(f2d):
            return np.bincount(self.shell_idx.ravel(), weights=(self.mult * f2d).ravel(),
                               minlength=self.n_shells)[:self.n_shells]

        E_k = ssum(0.5 * self.inv_q2_64 * (np.abs(w_h)**2) * norm)
        E_stokes = ssum(0.5 * self.inv_q2_64 * (np.abs((self.inv_q2_64 / p["eta"]) * curl_tot_h)**2) * norm)
        s_visc = ssum(-p["eta"] * (np.abs(w_h)**2) * norm)
        s_bin = ssum(np.real(np.conj(psi_h) * curl_bin_h) * norm)
        s_pol = ssum(np.real(np.conj(psi_h) * curl_pol_h) * norm)
        s_act = ssum(np.real(np.conj(psi_h) * curl_act_h) * norm)
        s_adv = ssum(p["rho"] * np.real(np.conj(psi_h) * adv_w_h) * norm)
        S_sig_tot = ssum(inv_q4 * (np.abs(curl_tot_h)**2) * norm)
        S_P = ssum((np.abs(Px_h)**2 + np.abs(Py_h)**2) * norm)

        return dict(
            E=E_k, E_stokes=E_stokes, s_visc=s_visc, s_bin=s_bin, s_pol=s_pol,
            s_act=s_act, s_adv=s_adv, S_sig_tot=S_sig_tot, S_P=S_P,
            phi_var=float(np.var(phi)),
            frac_active=float(np.mean(phi > p["phi_cr"])),
            P_rms=float(np.sqrt(np.mean(P2))),
        )


def run_single_sim(cfg):
    t0 = time.time()
    name = cfg["name"]
    N, L, zeta, mode = cfg["N"], cfg["L"], cfg["zeta"], cfg["mode"]
    dt, T_eq, T_avg = cfg["dt"], cfg["T_eq"], cfg["T_avg"]
    rec_ts = cfg.get("rec_ts", False)

    sol = PureNumpyCBGSolver(N=N, L=L, zeta=zeta, mode=mode, params=cfg.get("params"), dtype=np.float32)
    ph, Pxh, Pyh, wh = sol.init_random(seed=42, smooth_finite=True)
    ph, Pxh, Pyh, wh = sol.integrate(ph, Pxh, Pyh, wh, int(round(T_eq / dt)), dt)

    n_avg = int(round(T_avg / dt))
    diag_every = max(1, int(round(160.0 / dt)))
    rec_every = max(1, int(round(20.0 / dt))) if rec_ts else diag_every
    k_rec_max = 12
    rec_mask = (sol.shell_idx >= 1) & (sol.shell_idx <= k_rec_max)
    rec_shells = sol.shell_idx[rec_mask]
    rec_mult = sol.mult[rec_mask]
    rec_inv_q2 = sol.inv_q2_64[rec_mask]

    sig_list = []
    w_list = []
    acc = None
    n_diag = 0

    def cb(step, t_rel, phi_h, Px_h, Py_h, w_h, curl_tot_h):
        nonlocal acc, n_diag
        if rec_ts and (step % rec_every == 0):
            sig_list.append((curl_tot_h[rec_mask].astype(np.complex128) * rec_inv_q2).astype(np.complex64))
            w_list.append(w_h[rec_mask].astype(np.complex64))
        if step % diag_every == 0:
            d = sol.compute_diagnostics(phi_h, Px_h, Py_h, w_h)
            if acc is None:
                acc = {k: np.array(v, dtype=np.float64) for k, v in d.items()}
            else:
                for k, v in d.items():
                    acc[k] += v
            n_diag += 1

    gcd_step = int(np.gcd(rec_every, diag_every))
    ph, Pxh, Pyh, wh = sol.integrate(ph, Pxh, Pyh, wh, n_avg, dt, sample_every=gcd_step, callback=cb)
    for k in acc:
        acc[k] /= max(1, n_diag)

    # Wiener-Khinchin unsteady-Stokes transfer factor from live time series
    wk_res = None
    if rec_ts and len(sig_list) >= 64:
        sig_ts = np.array(sig_list, dtype=np.complex128)
        w_ts = np.array(w_list, dtype=np.complex128)
        M_t = sig_ts.shape[0]
        om_u = 2.0 * np.pi * np.fft.fftfreq(M_t, d=rec_every * dt)
        eta, rho = sol.p["eta"], sol.p["rho"]
        wk_rows = []
        for kk in [1, 2, 3, 4, 6, 8, 12]:
            m_k = (rec_shells == kk)
            if not np.any(m_k):
                continue
            w_m = rec_mult[m_k]
            q_k = 2.0 * np.pi * kk / L
            Sf = np.fft.fft(sig_ts[:, m_k], axis=0)
            wf = np.fft.fft(w_ts[:, m_k], axis=0)
            filt = (eta * q_k**2)**2 / ((rho * om_u)**2 + (eta * q_k**2)**2)
            T_wk = float(np.sum((filt[:, None] * np.abs(Sf)**2) @ w_m) / max(np.sum(np.abs(Sf)**2 @ w_m), 1e-30))
            E_rat = float(np.sum(np.abs(wf)**2 @ w_m) / max(np.sum(np.abs(Sf / eta)**2 @ w_m), 1e-30))
            wk_rows.append((kk, kk * 1024.0 / L, E_rat, T_wk))
        wk_res = wk_rows

    k_arr = np.arange(sol.n_shells, dtype=np.float64)
    q_arr = 2.0 * np.pi * k_arr / L
    k1024 = k_arr * 1024.0 / L
    E, Es, sa = acc["E"], acc["E_stokes"], acc["s_act"]
    Etot = float(np.sum(E[1:]))
    lv = float(L / (np.sum(k_arr[1:] * E[1:]) / max(Etot, 1e-30)))
    sa_pos = np.maximum(sa[1:], 0.0)
    la = float(L / (np.sum(k_arr[1:] * sa_pos) / max(np.sum(sa_pos), 1e-30)))
    k_pk = float((np.argmax(E[1:sol.n_shells // 2]) + 1) * 1024.0 / L)

    def fit_sl(y, lo, hi):
        m = (k1024 >= lo) & (k1024 <= hi) & (y > 1e-16)
        return float(np.polyfit(np.log(k1024[m]), np.log(y[m]), 1)[0]) if np.sum(m) >= 3 else np.nan

    def fit_low3(y):
        m = (k_arr >= 1) & (k_arr <= 3) & (y > 1e-16)
        return float(np.polyfit(np.log(k1024[m]), np.log(y[m]), 1)[0]) if np.sum(m) >= 3 else np.nan

    Sa = float(np.sum(sa[1:]) * 1024**2)
    Sv = float(np.sum(acc["s_visc"][1:]) * 1024**2)
    Sp = float(np.sum(acc["s_pol"][1:]) * 1024**2)
    Sb = float(np.sum(acc["s_bin"][1:]) * 1024**2)
    Sadv = float(np.sum(acc["s_adv"][1:]) * 1024**2)
    f_pas = -(Sp + Sb) / max(Sa, 1e-30)
    m_fp = (k1024 >= 15.0) & (k1024 <= 100.0) & (sa > 1e-12)
    fp_shell = -(acc["s_pol"][m_fp] + acc["s_bin"][m_fp]) / sa[m_fp]
    f_pas_std = float(np.std(fp_shell)) if len(fp_shell) >= 3 else np.nan

    return dict(
        name=name, mode=mode, N=N, L=L, zeta=zeta, elapsed=time.time() - t0,
        Etot=Etot, lv=lv, la=la, k_pk=k_pk,
        phi_var=float(acc["phi_var"]), frac_active=float(acc["frac_active"]),
        P_rms=float(acc["P_rms"]),
        Sa=Sa, Sv=Sv, Sp=Sp, Sb=Sb, Sadv=Sadv, f_pas=f_pas, f_pas_std=f_pas_std,
        sl_RI_E=fit_low3(E),
        sl_RI_sa=fit_low3(sa),
        sl_RI_Estk=fit_low3(Es),
        sl_RII_20_70=fit_sl(E, 20.0, 70.0),
        sl_RII_25_80=fit_sl(E, 25.0, 80.0),
        sl_RIII=fit_sl(E, 75.0, 165.0),
        sl_sa_mid=fit_sl(sa, 25.0, 80.0),
        k=k_arr, q=q_arr, k1024=k1024, E=E, E_stokes=Es, S_sig_tot=acc["S_sig_tot"], S_P=acc["S_P"],
        wk_res=wk_res,
    )


def main():
    t_global = time.time()
    print("=" * 84)
    print("PC-001650 VERIFICATION SUITE (Pure Python stdlib + NumPy + SciPy)")
    print("=" * 84)

    # ------------------------------------------------------------------
    # PART 1: ANALYTICAL PREDICTIONS (ZERO FREE SHAPE PARAMETERS)
    # ------------------------------------------------------------------
    print("\n[1] Analytical Hydrodynamic Scales, Mixing Criterion, & Matern-1 Theory")
    p = CBG_PARAMS
    fpp = p["a"] * (3 * p["phi_bar"]**2 - 6 * p["phi_bar"] + 2)
    alpha_eff = -p["alpha"] * (p["phi_bar"] - p["phi_cr"]) / p["phi_cr"]
    q_P = np.sqrt(alpha_eff / p["k_P"])
    k_P_1024 = q_P * 1024.0 / (2.0 * np.pi)

    q_grid = np.linspace(0.01, 2.0, 20000)
    for lbl, cb in [("c/2 convention (c_bih=0.030)", 0.030), ("c/4 convention (c_bih=0.015)", 0.015)]:
        E_dr = fpp + p["k_phi"] * q_grid**2 + cb * q_grid**4 - (p["beta"]**2 * q_grid**2) / (alpha_eff + p["k_P"] * q_grid**2)
        q_B = q_grid[np.argmin(E_dr)]
        lam_B = 2.0 * np.pi / q_B
        q_0 = q_grid[np.where((E_dr[:-1] < 0) & (E_dr[1:] >= 0))[0][0]]
        E_min = float(np.min(E_dr))
        zeta_mix = abs(E_min) * (p["phi0"]**2) / (1.6 * 1.0)
        tau_emul = p["Gamma"] / (p["alpha"] + p["k_P"] * q_B**2)
        k_star_emul = (1024.0 / (2.0 * np.pi)) * np.sqrt(p["rho"] / (p["eta"] * tau_emul))
        print(f"  {lbl}:")
        print(f"    q_B^dr = {q_B:.4f}, lambda_B^dr = {lam_B:.2f} (k_d^1024 = {q_B*1024/(2*np.pi):.1f}), q_0 = {q_0:.4f}")
        print(f"    |E_dr(q_B)| = {abs(E_min):.5f} => zeta_mix ~ {zeta_mix:.4f}")
        print(f"    tau_P(emul, q_B^dr) = {tau_emul:.1f} => k_*^emul = {k_star_emul:.2f}")

    tau_mix = p["Gamma"] / (alpha_eff + p["k_P"] * (q_P / np.sqrt(2.0))**2)
    k_star_mix = (1024.0 / (2.0 * np.pi)) * np.sqrt(p["rho"] / (p["eta"] * tau_mix))
    print(f"  Mixed-phase polar screening (independent of c_bih):")
    print(f"    alpha_eff = {alpha_eff:.5f}, q_P = sqrt(alpha_eff/k_P) = {q_P:.5f} (k_P^1024 = {k_P_1024:.2f})")
    print(f"    tau_P(mix, q_P/sqrt(2)) = {tau_mix:.1f} => k_*^mix = {k_star_mix:.2f}")

    # Exact 2D Matern-1 self-convolution M(q / q_P) via Hankel transform of [x K_1(x)]^2
    x = np.linspace(1e-4, 25.0, 20000)
    f_r = (x * kv(1, x))**2
    norm_M = float(np.trapezoid(x * f_r, x))

    def M_conv(q_arr):
        return np.array([float(np.trapezoid(x * j0((qq / q_P) * x) * f_r, x)) / norm_M for qq in q_arr])

    k_1024_th = np.arange(1, 200, dtype=float)
    q_th = 2.0 * np.pi * k_1024_th / 1024.0
    M_th = M_conv(q_th)
    q_star_mix = 2.0 * np.pi * k_star_mix / 1024.0
    E_th_mix = (M_th * q_th) / (q_th**2 + q_star_mix**2)
    E_th_stk = M_th / q_th

    def th_slope(y, lo, hi):
        m = (k_1024_th >= lo) & (k_1024_th <= hi)
        return float(np.polyfit(np.log(k_1024_th[m]), np.log(y[m]), 1)[0])

    sl_th_RI = th_slope(E_th_mix, 1, 3)
    sl_th_RII_20 = th_slope(E_th_mix, 20, 70)
    sl_th_RII_25 = th_slope(E_th_mix, 25, 80)
    sl_th_RIII = th_slope(E_th_mix, 75, 180)
    sl_th_stk_low = th_slope(E_th_stk, 1, 8)
    print(f"  Zero-shape-param Matern-1 mixed-phase spectrum slopes (L=1024):")
    print(f"    Range I  (k=1..3,  unsteady):  {sl_th_RI:+.3f}  (asymptotic +1.000; Stokes rho=0: {sl_th_stk_low:+.3f})")
    print(f"    Range II (k=20..70, 25..80):   {sl_th_RII_20:+.3f}, {sl_th_RII_25:+.3f}")
    print(f"    Range III (k=75..180):         {sl_th_RIII:+.3f}  (asymptotic -5.000)")
    assert 0.65 < sl_th_RI < 1.05
    assert -2.20 < sl_th_RII_20 < -1.95
    assert -4.50 < sl_th_RIII < -4.00

    # ------------------------------------------------------------------
    # PART 2: EXACT SOLVER VALIDATION (THERMODYNAMICS + LINEAR BEND, float64)
    # ------------------------------------------------------------------
    print("\n[2] Exact PDE Solver Validation (float64: Passive Lyapunov Law + Bend Instability)")
    sol_t1 = PureNumpyCBGSolver(N=96, L=192.0, zeta=0.0, mode="ns", dtype=np.float64)
    ph, Pxh, Pyh, wh = sol_t1.init_random(seed=1, smooth_finite=False)
    for _ in range(40):
        ph, Pxh, Pyh, wh = sol_t1.step_etd2rk(ph, Pxh, Pyh, wh, 1.0)
    E0, F0, D0 = sol_t1.free_energy_and_dissipation(ph, Pxh, Pyh, wh)
    ph, Pxh, Pyh, wh = sol_t1.step_etd2rk(ph, Pxh, Pyh, wh, 1.0)
    E1, F1, D1 = sol_t1.free_energy_and_dissipation(ph, Pxh, Pyh, wh)
    dH_dt = (E1 + F1) - (E0 + F0)
    D_mid = -0.5 * (D0 + D1)
    rel_err_lyap = abs(dH_dt - D_mid) / abs(D_mid)
    print(f"  Passive dissipation (zeta=0): d(E+F)/dt = {dH_dt:.6e}, -D_tot = {D_mid:.6e}, rel_err = {rel_err_lyap:.2e}")
    assert dH_dt < 0.0 and rel_err_lyap < 1e-3

    sol_t2 = PureNumpyCBGSolver(N=64, L=128.0, zeta=0.02, mode="stokes", dtype=np.float64)
    x_g = np.arange(64) * 2.0
    qm = 2.0 * np.pi / 128.0
    eps0 = 1e-5
    ph2 = rfft2(np.full((64, 64), 2.0), workers=1)
    Px2 = rfft2(np.ones((64, 64)), workers=1)
    Py2 = rfft2(eps0 * np.cos(qm * x_g[:, None]) * np.ones((1, 64)), workers=1)
    w2 = np.zeros_like(ph2)
    Omega_th = (0.02 * 2.0 * (1.0 + p["xi"]) / (2.0 * p["eta"])
                - p["k_P"] * qm**2 * (1.0 / p["Gamma"] + (1.0 + p["xi"])**2 / (4.0 * p["eta"])))
    for _ in range(25):
        ph2, Px2, Py2, w2 = sol_t2.step_etd2rk(ph2, Px2, Py2, w2, 0.2)
    Omega_num = float(np.log(np.max(np.abs(irfft2(Py2, s=(64, 64), workers=1))) / eps0) / 5.0)
    rel_err_bend = abs(Omega_num - Omega_th) / Omega_th
    print(f"  Linear bend growth rate:      Omega_th = {Omega_th:.7f}, Omega_num = {Omega_num:.7f}, rel_err = {rel_err_bend:.2e}")
    assert rel_err_bend < 1e-3

    # ------------------------------------------------------------------
    # PART 3: LIVE DIRECT 2D PDE SIMULATIONS (6 PARALLEL RUNS)
    # ------------------------------------------------------------------
    print("\n[3] Direct 2D Pseudo-Spectral PDE Simulations of Carenza-Biferale-Gonnella Model")
    jobs = [
        dict(name="ns_z0.013",      N=160, L=320.0, zeta=0.013, mode="ns",       dt=2.5,  T_eq=19000.0, T_avg=6000.0, rec_ts=True),
        dict(name="ns_z0.020",      N=160, L=320.0, zeta=0.020, mode="ns",       dt=2.5,  T_eq=15000.0, T_avg=6000.0, rec_ts=False),
        dict(name="ns_z0.030",      N=160, L=320.0, zeta=0.030, mode="ns",       dt=2.5,  T_eq=13000.0, T_avg=6000.0, rec_ts=False),
        dict(name="ns_z0.050_L448", N=224, L=448.0, zeta=0.050, mode="ns",       dt=2.5,  T_eq=10000.0, T_avg=6000.0, rec_ts=True),
        dict(name="unstdy_z0.050",  N=160, L=320.0, zeta=0.050, mode="unsteady", dt=2.5,  T_eq=10000.0, T_avg=6000.0, rec_ts=True),
        dict(name="stokes_z0.050",  N=160, L=320.0, zeta=0.050, mode="stokes",   dt=1.25, T_eq=6000.0,  T_avg=4000.0, rec_ts=False),
    ]
    n_workers = min(len(jobs), 6)
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        results = list(ex.map(run_single_sim, jobs))
    res_map = {r["name"]: r for r in results}

    print(f"  {'Run':15s} {'mode':8s} {'zeta':5s} {'L':4s} | {'lv':5s} {'la':5s} {'k_pk':5s} {'f>1':6s} {'Prms':5s} | {'Sa':6s} {'f_pas':5s} {'Sadv':6s} | {'R-I(E)':7s} {'R-I(sa)':7s} {'R-I(stk)':8s} {'R-II(25..80)':12s} {'R-III':6s}")
    print("  " + "-" * 134)
    for r in results:
        print(f"  {r['name']:15s} {r['mode']:8s} {r['zeta']:5.3f} {r['L']:4.0f} | "
              f"{r['lv']:5.1f} {r['la']:5.1f} {r['k_pk']:5.1f} {r['frac_active']:6.4f} {r['P_rms']:5.3f} | "
              f"{r['Sa']:6.1f} {r['f_pas']:5.3f} {r['Sadv']:+6.3f} | "
              f"{r['sl_RI_E']:+7.2f} {r['sl_RI_sa']:+7.2f} {r['sl_RI_Estk']:+8.2f} {r['sl_RII_25_80']:+12.2f} {r['sl_RIII']:+6.2f}")

    # ------------------------------------------------------------------
    # PART 4: WIENER-KHINCHIN UNSTEADY-STOKES & MATERN-1 VERIFICATION
    # ------------------------------------------------------------------
    print("\n[4] Zero-Free-Parameter Wiener-Khinchin Unsteady-Stokes Verification: E(k)/E_Stokes(k) vs T_US(k)")
    for rname in ["ns_z0.013", "ns_z0.050_L448", "unstdy_z0.050"]:
        r = res_map[rname]
        print(f"  {rname}:")
        diffs = []
        for kk, k1024_v, erat, twk in r["wk_res"]:
            diffs.append(abs(erat - twk))
            print(f"    k_sim={kk:2d} (k_1024={k1024_v:4.1f}): measured E/E_Stokes = {erat:.4f},  predicted T_US(WK) = {twk:.4f},  |diff| = {abs(erat-twk):.4f}")
        assert np.mean(diffs) < 0.08, f"Wiener-Khinchin mismatch in {rname}: {np.mean(diffs)}"

    print("\n[5] Zero-Shape-Parameter Matern-1 Self-Convolution & Miesowicz Dissipation Check")
    r5 = res_map["ns_z0.050_L448"]
    k5, q5, k1024_5 = r5["k"], r5["q"], r5["k1024"]
    m_fit = (k1024_5 >= 10.0) & (k1024_5 <= 165.0) & (r5["S_sig_tot"] > 0)
    C_sim = r5["S_sig_tot"][m_fit] / (2.0 * np.pi * k5[m_fit])
    M_eval = M_conv(q5[m_fit])
    amp = np.exp(np.mean(np.log(C_sim) - np.log(M_eval)))
    C_pred = amp * M_eval
    r2_C = 1.0 - np.sum((np.log(C_sim) - np.log(C_pred))**2) / np.sum((np.log(C_sim) - np.mean(np.log(C_sim)))**2)
    E_sim_m = r5["E"][m_fit]
    E_pred_m = (2.0 * np.pi * k5[m_fit] * C_pred) / (2.0 * p["eta"]**2 * q5[m_fit]**2) * (q5[m_fit]**2 / (q5[m_fit]**2 + q_star_mix**2))
    r2_E = 1.0 - np.sum((np.log(E_sim_m) - np.log(E_pred_m))**2) / np.sum((np.log(E_sim_m) - np.mean(np.log(E_sim_m)))**2)
    print(f"  Mixed-phase (z=0.050, L=448, k_1024 in [10, 165], ZERO shape params, q_P={q_P:.4f}):")
    print(f"    R^2(log C_sigma) = {r2_C:.4f},  R^2(log E) = {r2_E:.4f}")

    r1 = res_map["ns_z0.013"]
    pref = p["Gamma"] * (1.0 + p["xi"]**2) / (4.0 * p["eta"])
    fp_th_1 = (pref * r1["P_rms"]**2) / (1.0 + pref * r1["P_rms"]**2)
    fp_th_5 = (pref * r5["P_rms"]**2) / (1.0 + pref * r5["P_rms"]**2)
    print(f"  Miesowicz polar dissipation fraction (flat across k_1024 in [15,100]):")
    print(f"    z=0.013: sim={r1['f_pas']:.3f} (shell std={r1['f_pas_std']:.3f}, homog th={fp_th_1:.3f})")
    print(f"    z=0.050: sim={r5['f_pas']:.3f} (shell std={r5['f_pas_std']:.3f}, homog th={fp_th_5:.3f})")

    # ------------------------------------------------------------------
    # PART 6: QUANTITATIVE ASSERTIONS
    # ------------------------------------------------------------------
    r2 = res_map["ns_z0.020"]
    r3 = res_map["ns_z0.030"]
    ru = res_map["unstdy_z0.050"]
    rs = res_map["stokes_z0.050"]

    # 1. Morphological transition & power collapse
    assert r1["frac_active"] > 0.14 and r5["frac_active"] < 0.01, "Expected emulsion -> mixed transition"
    assert r1["P_rms"] > 0.85 and r5["P_rms"] < 0.55, "Expected P_rms collapse in mixed phase"
    assert r1["Sa"] > 1.5 * r5["Sa"], "Expected strong drop in total active power across mixing"
    assert r5["lv"] > 1.35 * r1["lv"] and r5["la"] > 1.2 * r1["la"], "Expected growth of l_v and l_a"
    assert abs(r1["Sadv"]) < 0.05 and abs(r5["Sadv"]) < 0.05, "Advective flux must be negligible"
    assert r1["f_pas_std"] < 0.04 and r5["f_pas_std"] < 0.04, "Expected scale-independent f_pas(k)"

    # 2. Range I caused by linear unsteady inertia (rho d_t v), NOT advection, and vanishes in Stokes (rho=0)
    assert r1["wk_res"][0][2] < 0.35 and r1["wk_res"][-1][2] > 0.90, "Expected strong unsteady low-k suppression in emulsion"
    assert (r1["sl_RI_E"] - r1["sl_RI_Estk"]) > 0.50, "Expected unsteady Range-I slope lift above Stokes in emulsion"
    assert r5["sl_RI_E"] > 0.20 and r5["sl_RI_sa"] > 1.50 and (r5["sl_RI_E"] - r5["sl_RI_Estk"]) > 1.0, (
        f"Expected rising Range I turnover on L=448 (z=0.050): {r5['sl_RI_E']}, {r5['sl_RI_sa']}, {r5['sl_RI_Estk']}"
    )
    assert r5["sl_RI_Estk"] < -0.45, "Expected Stokes E_stokes ~ k^-1 at low k"
    assert r5["k_pk"] > 4.0 and ru["k_pk"] > 4.0, "Expected interior spectral peak in NS and unsteady Stokes"
    assert rs["k_pk"] <= 3.3 and rs["sl_RI_E"] < -0.50, f"Expected NO Range I turnover in quasi-static Stokes (rho=0): {rs['k_pk']}, {rs['sl_RI_E']}"
    assert abs(r5["sl_RII_25_80"] - ru["sl_RII_25_80"]) < 0.20, "Unsteady Stokes must match full NS"

    # 3. Range II activity-dependent slope steepening from emulsion (~ -1) through coalescence to mixed (~ -2) saturation
    assert -1.20 < r1["sl_RII_25_80"] < -0.60, f"Emulsion R-II slope out of expected range: {r1['sl_RII_25_80']}"
    assert r2["sl_RII_25_80"] < r1["sl_RII_25_80"] - 0.15, "Expected steepening at coalescence"
    assert -2.40 < r5["sl_RII_25_80"] < -1.70, f"Mixed R-II slope out of expected range: {r5['sl_RII_25_80']}"
    assert abs(r5["sl_RII_25_80"] - r3["sl_RII_25_80"]) < 0.35, "Expected mixed-phase slope saturation"

    # 4. Range III steep high-k decay & Matern-1 goodness of fit
    assert r5["sl_RIII"] < -3.5 and r5["sl_RIII"] < r1["sl_RIII"] - 1.0, "Expected steep mixed-phase Range III decay"
    assert r2_C > 0.92 and r2_E > 0.96, f"Expected Matern-1 R^2 > 0.92/0.96, got {r2_C:.4f}, {r2_E:.4f}"

    elapsed_all = time.time() - t_global
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed_all:.1f}s!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
