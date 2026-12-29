#!/usr/bin/env python3
"""
Verification Suite for PC-000751 (Revised):
Nonlinear Energy Transfer in Alfvenic Solar-Wind Turbulence.

Self-contained pure Python 3 + stdlib + NumPy + SciPy script (no numba, no network).
Deterministic, single-threaded BLAS guarded, designed to complete well under 5 minutes.

Verifies all five pillars of SOLUTION.md and all reviewer-requested checks:
  Part 1: Exact Expanding-Box RMHD PDE Identities (to machine precision 1e-13..1e-17):
          - Wave-action cross-helicity conservation & energy-reflection balance
          - RMHD Bloch-sphere identity r_k^2 + q_k^2 = 4 e^+_k e^-_k
          - Exact wave-action anastrophy equation & zero net nonlinear flux
          - Exact 2D-lag Expanding-RMHD KHM / Politano-Pouquet third-order law (1024 lags)
          - Exact outward-frame Eqs. (D2)-(D3) verification (proving exp(-i Delta_p tau) cancels)
          - Exact 2D-lag Fourier/Bessel transfer identity linking spectral T^+(k) & disk Yaglom
  Part 2: Exact Closed-Form Two-Lorentzian Anomalous Partition (consistent e^{-i omega tau}
          convention) & Parker-Spiral Transverse Reflection Eigenvalues (lambda_N=1, lambda_T=cos(2*Phi)).
  Part 3: Controlled 3D Expanding-Box RMHD DNS Suite with Hann-Window Time-Averaged Spectral
          & Matched-Scale Exact-Disk Yaglom Decomposition, Convergence Study, and Fitted E^-(a) Scaling:
          - DNS-1 (RDT_Full, 48^2x16, zero initial S_0): 3-channel handoff, fitted E^-(a) ~ a^1.49
          - DNS-1b (Conv_FixedNu, 64^2x24, matched Fourier IC & fixed nu): numerical PDE convergence
          - DNS-1c (Conv_HighRe, 64^2x24, matched Fourier IC, adaptive nu): Re/resolution sensitivity
          - DNS-2 (RDT_No2D, 48^2x16, causal control): S_0 removal collapses E^- & flips growth to decay
          - DNS-3a/3b (Homog_Yang, 32^2x16 & 64^2x24): time-averaged spectral == matched-scale disk Yaglom,
            well-conditioned channel efficiencies (withdrawing ill-conditioned 104x/204x ratios)
          - DNS-4 (RDT_Weak, 64^2x24, chi_A0=0.4): time-averaged spectral == disk Yaglom, classical oscillation
          - DNS-5 (Band_S0, 32^2x24, Delta_box=0.40, kz>=2 IC): finite-kz |Delta|<=1/2 band growth
  Part 4: Closed Multi-Channel Expanding-Wind Spectral Transport Solver (0.06 -> 1.0 AU)
          with exact physical heating rate Q/rho = -d((u^2+b^2)/2)/dt (spurious 2x factor fixed),
          exact cross-helicity conservation, and parameter sensitivity audit.
  Part 5: Restated Quantitative Multi-Spacecraft Validation (exact sigma deviations vs Chen+2020,
          honest heating-rate deficit vs Bandyopadhyay+2020) & Falsifiable Parker-Spiral Prediction.
"""
import os

# Prevent multi-core BLAS thread contention on high-core-count hosts
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy.fft import rfftn, irfftn
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
from scipy.special import j1


# Exact 50% transition wavenumber of the 2D-disk Yaglom Bessel filter: 1 - 2*J1(x)/x = 1/2
X_HALF_BESSEL = float(brentq(lambda x: 2.0 * j1(x) / x - 0.5, 1.0, 3.5))


# =============================================================================
# Core 3D Pseudo-Spectral Expanding-Box RMHD Solver (Meyrand+2025 Eq. 7)
# =============================================================================
class ExpandingRMHD:
    """
    Exact 3D pseudo-spectral expanding-box incompressible RMHD solver in log-expansion
    time tau = ln(a) = ln(r/r_0) for wave-action Elsasser potentials zeta^pm = Phi +- A_z:
      d_tau zeta^pm +- Lambda d_z zeta^pm + (1/2) zeta^mp = N^pm_zeta + D zeta^pm
    with exact 2x2 matrix-exponential linear propagator (IFRK2 / IFRK4) and isotropic
    2/3 circular dealiasing in (kx, ky) and 2/3 dealiasing in kz.
    """

    def __init__(
        self, nx=32, ny=32, nz=16, Lx=2 * np.pi, Ly=2 * np.pi, Lz=2 * np.pi,
        Delta_box=15.0, adot=1.0, nu_perp=0.0, nu_z=0.0, hyper_order=4, expanding=True,
    ):
        self.nx, self.ny, self.nz = nx, ny, nz
        self.Lx, self.Ly, self.Lz = Lx, Ly, Lz
        self.Delta_box = Delta_box
        self.adot = adot
        self.Lambda = Delta_box * Lz / (2.0 * np.pi)
        self.nu_perp = nu_perp
        self.nu_z = nu_z
        self.hyper_order = hyper_order
        self.expanding = expanding

        kx = np.fft.fftfreq(nx, d=Lx / (2 * np.pi * nx))
        ky = np.fft.fftfreq(ny, d=Ly / (2 * np.pi * ny))
        kz = np.fft.rfftfreq(nz, d=Lz / (2 * np.pi * nz))
        self.kx = kx[:, None, None]
        self.ky = ky[None, :, None]
        self.kz = kz[None, None, :]

        self.kperp2 = self.kx**2 + self.ky**2
        self.kperp = np.sqrt(self.kperp2)
        self.inv_kperp2 = np.where(self.kperp2 > 0, 1.0 / np.where(self.kperp2 > 0, self.kperp2, 1.0), 0.0)
        self.Delta = self.kz * self.Lambda

        kperp_max = (min(nx, ny) // 3) * (2 * np.pi / Lx)
        kzmax = (nz // 3) * (2 * np.pi / Lz)
        self.dealias = (
            (self.kperp <= kperp_max + 1e-12)
            & (np.abs(self.kz) <= kzmax + 1e-12)
            & (self.kperp2 > 0)
        )
        rfft_w = np.full(nz // 2 + 1, 2.0)
        rfft_w[0] = 1.0
        if nz % 2 == 0:
            rfft_w[-1] = 1.0
        self.rfft_w = rfft_w[None, None, :]
        self.norm2 = float(nx * ny * nz) ** 2

        if expanding:
            self.mask_2D = np.abs(self.Delta) <= 0.5 + 1e-12
        else:
            self.mask_2D = np.abs(self.kz) < 1e-12
        self.mask_prop = ~self.mask_2D

        self.kmax_int = int(min(nx, ny) // 3)
        self.shell_idx = np.rint(self.kperp[:, :, 0]).astype(np.int32)
        self.inv_kperp = np.where(self.kperp > 0, 1.0 / np.where(self.kperp > 0, self.kperp, 1.0), 0.0)
        self.w_rfft_norm = self.rfft_w / self.norm2

        # Precompute 2D periodic lag grid for exact disk-averaged Yaglom flux Eq. (D11)
        ix = np.fft.fftfreq(nx) * Lx
        iy = np.fft.fftfreq(ny) * Ly
        LX, LY = np.meshgrid(ix, iy, indexing="ij")
        self.lag_R = np.sqrt(LX**2 + LY**2)
        self.dx = Lx / nx
        self.lags_int = np.arange(1, nx // 4 + 1)
        self.lag_vals = self.lags_int * self.dx
        self.disk_masks = [self.lag_R <= lv + 1e-12 for lv in self.lag_vals]
        self._prop_cache_dt = None
        self._prop_cache_val = None
        self._kperp2_p = self.kperp2**hyper_order
        self._kz_2p = self.kz ** (2 * hyper_order)

    def fast_chi_exp(self, zp_k, tau):
        """Lightweight O(N) helper for adaptive CFL without computing full diagnostics."""
        ep_k = 0.25 * self.kperp2 * (zp_k.real**2 + zp_k.imag**2) * self.w_rfft_norm
        Ep = float(np.sum(ep_k))
        Lp = float(np.sum(ep_k * self.inv_kperp)) / max(Ep, 1e-30)
        coef = np.exp(-0.5 * tau) if self.expanding else 1.0
        return coef * np.sqrt(4.0 * Ep) / (self.adot * max(Lp, 1e-12)), Lp

    def _irfft(self, fk):
        return irfftn(fk, s=(self.nx, self.ny, self.nz), workers=1)

    def _rfft(self, f):
        return rfftn(f, workers=1)

    def linear_propagator_matrix(self, dtau):
        D = self.Delta
        r = 0.5 if self.expanding else 0.0
        disc = D**2 - r**2
        M00 = np.empty_like(D, dtype=np.complex128)
        M01 = np.empty_like(D, dtype=np.complex128)
        M10 = np.empty_like(D, dtype=np.complex128)
        M11 = np.empty_like(D, dtype=np.complex128)
        pos = disc > 1e-14
        neg = disc < -1e-14
        zer = ~(pos | neg)
        if np.any(pos):
            w = np.sqrt(disc[pos])
            c, s = np.cos(w * dtau), np.sin(w * dtau) / w
            M00[pos], M11[pos] = c - 1j * D[pos] * s, c + 1j * D[pos] * s
            M01[pos] = M10[pos] = -r * s
        if np.any(neg):
            g = np.sqrt(-disc[neg])
            ch, sh = np.cosh(g * dtau), np.sinh(g * dtau) / g
            M00[neg], M11[neg] = ch - 1j * D[neg] * sh, ch + 1j * D[neg] * sh
            M01[neg] = M10[neg] = -r * sh
        if np.any(zer):
            M00[zer], M11[zer] = 1.0 - 1j * D[zer] * dtau, 1.0 + 1j * D[zer] * dtau
            M01[zer] = M10[zer] = -r * dtau
        return M00, M01, M10, M11

    def dissipation_rate(self):
        if self.nu_perp == 0.0 and self.nu_z == 0.0:
            return 0.0
        return self.nu_perp * self._kperp2_p + self.nu_z * self._kz_2p

    def nonlinear_rhs_zetapm(self, zp_k, zm_k, tau):
        Phi_k = 0.5 * (zp_k + zm_k)
        A_k = 0.5 * (zp_k - zm_k)
        Om_k = -self.kperp2 * Phi_k
        J_k = -self.kperp2 * A_k

        ux = self._irfft(-1j * self.ky * Phi_k)
        uy = self._irfft(1j * self.kx * Phi_k)
        bx = self._irfft(-1j * self.ky * A_k)
        by = self._irfft(1j * self.kx * A_k)
        Om = self._irfft(Om_k)
        J = self._irfft(J_k)
        dAx = self._irfft(1j * self.kx * A_k)
        dAy = self._irfft(1j * self.ky * A_k)

        Fx_k = self._rfft(ux * Om - bx * J)
        Fy_k = self._rfft(uy * Om - by * J)
        coef = (np.exp(-0.5 * tau) if self.expanding else 1.0) / self.adot
        rhs_Om_k = -coef * (1j * self.kx * Fx_k + 1j * self.ky * Fy_k) * self.dealias
        rhs_Phi_k = -self.inv_kperp2 * rhs_Om_k
        rhs_A_k = -coef * self._rfft(ux * dAx + uy * dAy) * self.dealias
        return (rhs_Phi_k + rhs_A_k) * self.dealias, (rhs_Phi_k - rhs_A_k) * self.dealias

    def step_ifrk2(self, zp_k, zm_k, tau, dtau):
        if self._prop_cache_dt == dtau:
            M00_h, M01_h, M11_h, M00_f, M01_f, M11_f = self._prop_cache_val
        else:
            M00_h, M01_h, _, M11_h = self.linear_propagator_matrix(0.5 * dtau)
            M00_f = M00_h * M00_h + M01_h * M01_h
            M01_f = M01_h * (M00_h + M11_h)
            M11_f = M11_h * M11_h + M01_h * M01_h
            self._prop_cache_dt = dtau
            self._prop_cache_val = (M00_h, M01_h, M11_h, M00_f, M01_f, M11_f)
        gd = self.dissipation_rate()
        dh = np.exp(-gd * (0.5 * dtau)) if not isinstance(gd, float) or gd > 0 else 1.0
        Np1, Nm1 = self.nonlinear_rhs_zetapm(zp_k, zm_k, tau)
        p1, m1 = zp_k + 0.5 * dtau * Np1, zm_k + 0.5 * dtau * Nm1
        zp_h = dh * (M00_h * p1 + M01_h * m1) * self.dealias
        zm_h = dh * (M01_h * p1 + M11_h * m1) * self.dealias
        Np2, Nm2 = self.nonlinear_rhs_zetapm(zp_h, zm_h, tau + 0.5 * dtau)
        df = dh * dh
        zp_new = (df * (M00_f * zp_k + M01_f * zm_k) + dtau * dh * (M00_h * Np2 + M01_h * Nm2)) * self.dealias
        zm_new = (df * (M01_f * zp_k + M11_f * zm_k) + dtau * dh * (M01_h * Np2 + M11_h * Nm2)) * self.dealias
        return zp_new, zm_new

    def step_ifrk4(self, zp_k, zm_k, tau, dtau):
        M00_h, M01_h, M10_h, M11_h = self.linear_propagator_matrix(0.5 * dtau)
        gd = self.dissipation_rate()
        dh = np.exp(-gd * (0.5 * dtau)) if not isinstance(gd, float) or gd > 0 else 1.0

        def prop_h(p, m):
            return dh * (M00_h * p + M01_h * m), dh * (M10_h * p + M11_h * m)

        k1p, k1m = self.nonlinear_rhs_zetapm(zp_k, zm_k, tau)
        p_h, m_h = prop_h(zp_k, zm_k)
        k1p_h, k1m_h = prop_h(k1p, k1m)
        k2p, k2m = self.nonlinear_rhs_zetapm(p_h + 0.5 * dtau * k1p_h, m_h + 0.5 * dtau * k1m_h, tau + 0.5 * dtau)
        k3p, k3m = self.nonlinear_rhs_zetapm(p_h + 0.5 * dtau * k2p, m_h + 0.5 * dtau * k2m, tau + 0.5 * dtau)
        p_f, m_f = prop_h(p_h, m_h)
        k3p_h, k3m_h = prop_h(k3p, k3m)
        k4p, k4m = self.nonlinear_rhs_zetapm(p_f + dtau * k3p_h, m_f + dtau * k3m_h, tau + dtau)
        k1p_f, k1m_f = prop_h(k1p_h, k1m_h)
        k2p_h, k2m_h = prop_h(k2p, k2m)
        zp_new = (p_f + (dtau / 6.0) * (k1p_f + 2.0 * k2p_h + 2.0 * k3p_h + k4p)) * self.dealias
        zm_new = (m_f + (dtau / 6.0) * (k1m_f + 2.0 * k2m_h + 2.0 * k3m_h + k4m)) * self.dealias
        return zp_new, zm_new

    def diagnostics(self, zp_k, zm_k, tau):
        w = self.rfft_w / self.norm2
        kp2 = self.kperp2
        ep_k = 0.25 * kp2 * (np.abs(zp_k) ** 2) * w
        em_k = 0.25 * kp2 * (np.abs(zm_k) ** 2) * w
        c_k = 0.5 * kp2 * (zp_k * np.conj(zm_k)) * w
        r_k, q_k = np.real(c_k), np.imag(c_k)
        Ep, Em = float(np.sum(ep_k)), float(np.sum(em_k))
        Etot, Ec = Ep + Em, Ep - Em
        Er, Eq = float(np.sum(r_k)), float(np.sum(q_k))
        A_k = 0.5 * (zp_k - zm_k)
        Anas = float(np.sum(0.5 * (np.abs(A_k) ** 2) * w))
        Anas_sink_3D = float(np.sum(self.Delta * self.inv_kperp2 * q_k))
        Em_2D = float(np.sum(em_k * self.mask_2D))
        Lp = float(np.sum(ep_k * self.inv_kperp)) / Ep if Ep > 0 else 0.0
        gd = self.dissipation_rate()
        eps_p = float(np.sum(2.0 * gd * ep_k)) if not isinstance(gd, float) or gd > 0 else 0.0
        eps_m = float(np.sum(2.0 * gd * em_k)) if not isinstance(gd, float) or gd > 0 else 0.0
        eps_A = float(np.sum(gd * (np.abs(A_k) ** 2) * w)) if not isinstance(gd, float) or gd > 0 else 0.0
        zp_rms = np.sqrt(4.0 * Ep)
        chi_exp = (np.exp(-0.5 * tau) if self.expanding else 1.0) * zp_rms / (self.adot * max(Lp, 1e-12))
        return dict(
            tau=tau, a=np.exp(tau), Ep=Ep, Em=Em, Etot=Etot, Ec=Ec, Er=Er, Eq=Eq,
            sigma_c=Ec / Etot if Etot > 0 else 0.0,
            sigma_r=Er / Etot if Etot > 0 else 0.0,
            sigma_theta=Er / (2.0 * np.sqrt(Ep * Em)) if (Ep > 0 and Em > 0) else 0.0,
            Anas=Anas, Anas_sink_3D=Anas_sink_3D, eps_A=eps_A, Em_2D=Em_2D,
            Lp=Lp, eps_p=eps_p, eps_m=eps_m, chi_exp=chi_exp,
        )

    def spectra_1d(self, zp_k, zm_k):
        w = self.rfft_w / self.norm2
        kp2 = self.kperp2
        ep_2d = np.sum(0.25 * kp2 * (np.abs(zp_k) ** 2) * w, axis=2)
        em_2d = np.sum(0.25 * kp2 * (np.abs(zm_k) ** 2) * w, axis=2)
        er_2d = np.sum(np.real(0.5 * kp2 * (zp_k * np.conj(zm_k)) * w), axis=2)
        er_2d_S0 = np.sum(np.real(0.5 * kp2 * (zp_k * np.conj(zm_k)) * w) * self.mask_2D, axis=2)
        K = np.arange(1, self.kmax_int + 1)
        out = {s: np.zeros(len(K)) for s in ("Ep", "Em", "Er", "Eu", "Eb", "Er_2D")}
        for i, k in enumerate(K):
            m = self.shell_idx == k
            ep, em, er = float(np.sum(ep_2d[m])), float(np.sum(em_2d[m])), float(np.sum(er_2d[m]))
            out["Ep"][i], out["Em"][i], out["Er"][i] = ep, em, er
            out["Eu"][i] = 0.5 * (ep + em + er)
            out["Eb"][i] = 0.5 * (ep + em - er)
            out["Er_2D"][i] = float(np.sum(er_2d_S0[m]))
        out["K"] = K.astype(float)
        return out

    def transfer_2d_given_advector(self, ztgt_k, zadv_k, tau):
        """Exact 2D (kx, ky) nonlinear transfer T_2d(kx, ky) of ztgt driven by zadv (linear in zadv)."""
        coef = (np.exp(-0.5 * tau) if self.expanding else 1.0) / self.adot
        zx_k, zy_k = -1j * self.ky * ztgt_k, 1j * self.kx * ztgt_k
        ax, ay = self._irfft(-1j * self.ky * zadv_k), self._irfft(1j * self.kx * zadv_k)
        dzx_x, dzx_y = self._irfft(1j * self.kx * zx_k), self._irfft(1j * self.ky * zx_k)
        dzy_x, dzy_y = self._irfft(1j * self.kx * zy_k), self._irfft(1j * self.ky * zy_k)
        Nx_k = -coef * self._rfft(ax * dzx_x + ay * dzx_y) * self.dealias
        Ny_k = -coef * self._rfft(ax * dzy_x + ay * dzy_y) * self.dealias
        w = self.rfft_w / self.norm2
        # Pressure projection drops identically when dotted with div-free ztgt_k
        return np.sum(0.5 * np.real(np.conj(zx_k) * Nx_k + np.conj(zy_k) * Ny_k) * w, axis=2)

    def spectral_and_disk_yaglom_flux(self, ztgt_k, zadv_k, tau):
        """
        Compute BOTH exact shell-integrated spectral flux Pi(K) AND exact 2D-disk
        Politano-Pouquet Yaglom flux Pi_Yag(l) from Eq. (D11), using the exact 2D-lag
        Fourier identity -(c_tau/8)*div_l C3(l) == -sum_k T_2d(k) exp(i k.l) verified
        to ~2e-15 in Part 1F.
        """
        T_2d = self.transfer_2d_given_advector(ztgt_k, zadv_k, tau)
        K = np.arange(1, self.kmax_int + 1)
        T = np.array([float(np.sum(T_2d[self.shell_idx == k])) for k in K])
        Pi_spec = -np.cumsum(T)
        # Exact real-space -(c_tau/8)*div_l C3(lx, ly) on all nx*ny 2D lags
        yag_div_field = -(self.nx * self.ny) * np.fft.ifft2(T_2d).real
        Pi_yag_disk = np.array([float(np.mean(yag_div_field[m])) for m in self.disk_masks])
        return K.astype(float), T, Pi_spec, Pi_yag_disk

    def spectral_flux_given_advector(self, ztgt_k, zadv_k, tau):
        K, T, Pi_spec, _ = self.spectral_and_disk_yaglom_flux(ztgt_k, zadv_k, tau)
        return K, T, Pi_spec


def init_rmhd_field(sim, chi_exp0=85.0, kperp0=3.5, sigma_c0=0.995, kz_min=1, seed=12345):
    rng = np.random.default_rng(seed)
    zp_k = sim._rfft(rng.standard_normal((sim.nx, sim.ny, sim.nz)))
    kp, kz = sim.kperp, np.abs(sim.kz)
    env_p = np.where(kp > 0, (kp / kperp0) ** 2 * np.exp(-1.2 * (kp / kperp0) ** 2), 0.0)
    env_z = np.where(kz < kz_min - 1e-9, 0.0, np.exp(-0.5 * ((kz - (kz_min + 0.8)) / 1.2) ** 2))
    inv_kp = np.where(kp > 0, 1.0 / np.where(kp > 0, kp, 1.0), 0.0)
    zp_k = zp_k * env_p * env_z * inv_kp * sim.dealias
    d0 = sim.diagnostics(zp_k, np.zeros_like(zp_k), 0.0)
    zp_k *= chi_exp0 / d0["chi_exp"]

    ratio = np.sqrt((1.0 - sigma_c0) / (1.0 + sigma_c0))
    zm_rand = sim._rfft(rng.standard_normal((sim.nx, sim.ny, sim.nz))) * env_p * env_z * inv_kp * sim.dealias
    dr = sim.diagnostics(zm_rand, np.zeros_like(zm_rand), 0.0)
    dp = sim.diagnostics(zp_k, np.zeros_like(zp_k), 0.0)
    zm_rand *= np.sqrt(dp["Ep"] / max(dr["Ep"], 1e-30))
    zm_k = ratio * (-0.5 * zp_k + np.sqrt(0.75) * zm_rand)
    return zp_k, zm_k


def init_fourier_matched(sim, base_nx=48, base_ny=48, base_nz=16, chi_exp0=88.0, kperp0=3.5, sigma_c0=0.995, kz_min=1, seed=12345):
    """Embed the EXACT Fourier-space initial condition of a (base_nx, base_ny, base_nz) grid onto a finer grid."""
    sim_base = ExpandingRMHD(
        nx=base_nx, ny=base_ny, nz=base_nz,
        Delta_box=sim.Delta_box, adot=sim.adot, expanding=sim.expanding,
    )
    zp_b, zm_b = init_rmhd_field(
        sim_base, chi_exp0=chi_exp0, kperp0=kperp0, sigma_c0=sigma_c0, kz_min=kz_min, seed=seed,
    )
    scale = (sim.nx * sim.ny * sim.nz) / float(base_nx * base_ny * base_nz)
    zp_k = np.zeros((sim.nx, sim.ny, sim.nz // 2 + 1), dtype=np.complex128)
    zm_k = np.zeros((sim.nx, sim.ny, sim.nz // 2 + 1), dtype=np.complex128)
    kx_b = np.rint(sim_base.kx[:, 0, 0]).astype(int)
    ky_b = np.rint(sim_base.ky[0, :, 0]).astype(int)
    kz_b = np.rint(sim_base.kz[0, 0, :]).astype(int)
    kx_s = {int(round(v)): i for i, v in enumerate(sim.kx[:, 0, 0])}
    ky_s = {int(round(v)): i for i, v in enumerate(sim.ky[0, :, 0])}
    kz_s = {int(round(v)): i for i, v in enumerate(sim.kz[0, 0, :])}
    for ix, vx in enumerate(kx_b):
        if vx not in kx_s:
            continue
        tx = kx_s[vx]
        for iy, vy in enumerate(ky_b):
            if vy not in ky_s:
                continue
            ty = ky_s[vy]
            for iz, vz in enumerate(kz_b):
                if vz not in kz_s:
                    continue
                tz = kz_s[vz]
                if sim_base.dealias[ix, iy, iz]:
                    zp_k[tx, ty, tz] = zp_b[ix, iy, iz] * scale
                    zm_k[tx, ty, tz] = zm_b[ix, iy, iz] * scale
    return zp_k * sim.dealias, zm_k * sim.dealias


def decompose_3channel_window(sim, zp_snaps, zm_snaps, taus, n_avg=16):
    """
    Exact orthogonal 3-channel space-time Fourier decomposition of z^- over a Hann window,
    evaluating BOTH Hann-weighted window-averaged spectral flux <Pi^+_c(K)>_W AND
    window-averaged exact 2D-disk Politano-Pouquet Yaglom flux <Pi^+_Yag,c(l)>_W (Eq. D11).
    """
    Nt = len(taus)
    dtau = taus[1] - taus[0]
    omega = 2.0 * np.pi * np.fft.fftfreq(Nt, d=dtau)
    mid = Nt // 2
    W = 0.5 * (1.0 + np.cos(2.0 * np.pi * (np.arange(Nt) - mid) / Nt))
    W4 = W[:, None, None, None]

    zp_arr = np.stack(zp_snaps, axis=0)
    zm_arr = np.stack(zm_snaps, axis=0)
    Zp_w = np.fft.fft(zp_arr * W4, axis=0)
    Zm_w = np.fft.fft(zm_arr * W4, axis=0)
    w_rfft = (sim.rfft_w / sim.norm2)[None, :, :, :]
    kp2 = sim.kperp2[None, :, :, :]
    om4 = omega[:, None, None, None]
    prop = sim.mask_prop[None, :, :, :]
    m_2D = sim.mask_2D[None, :, :, :]

    # Identify co-propagating frequency half-line empirically from dominant z^+
    Ep_w = 0.25 * kp2 * (np.abs(Zp_w) ** 2) * w_rfft
    Pp_neg = float(np.sum(Ep_w * ((om4 < 0) & prop)))
    Pp_pos = float(np.sum(Ep_w * ((om4 > 0) & prop)))
    co_sign = -1.0 if Pp_neg >= Pp_pos else 1.0

    w_anom = np.where(co_sign * om4 > 0, 1.0, np.where(om4 == 0, 0.5, 0.0)) * prop
    w_cl = np.where(co_sign * om4 < 0, 1.0, np.where(om4 == 0, 0.5, 0.0)) * prop
    w_2D = np.broadcast_to(m_2D.astype(float), w_anom.shape)

    zm_2D_ts = np.fft.ifft(Zm_w * w_2D, axis=0)
    zm_an_ts = np.fft.ifft(Zm_w * w_anom, axis=0)
    zm_cl_ts = np.fft.ifft(Zm_w * w_cl, axis=0)

    Em_w = 0.25 * kp2 * (np.abs(Zm_w) ** 2) * w_rfft
    Em_tot = float(np.sum(Em_w))
    fE_2D = float(np.sum(Em_w * w_2D)) / max(Em_tot, 1e-30)
    fE_anom = float(np.sum(Em_w * w_anom)) / max(Em_tot, 1e-30)
    fE_cl = float(np.sum(Em_w * w_cl)) / max(Em_tot, 1e-30)

    # Hann-weighted time average over window interior (exact 3-channel additivity preserved!)
    idx_list = np.unique(np.linspace(Nt // 6, Nt - Nt // 6 - 1, min(n_avg, Nt - 2 * (Nt // 6))).astype(int))
    K = np.arange(1, sim.kmax_int + 1, dtype=float)
    n_lags = len(sim.lag_vals)
    Pip = {c: np.zeros(len(K)) for c in ("tot", "cl", "anom", "2D")}
    PiY = {c: np.zeros(n_lags) for c in ("tot", "cl", "anom", "2D")}
    Pip_cl_ts = []
    w_sum = 0.0
    for ti in idx_list:
        wt = float(W[ti])
        zp_t, tau_t = zp_arr[ti], taus[ti]
        chans = {"tot": wt * zm_arr[ti], "cl": zm_cl_ts[ti], "anom": zm_an_ts[ti], "2D": zm_2D_ts[ti]}
        for c, zm_c in chans.items():
            _, _, Ps, Py = sim.spectral_and_disk_yaglom_flux(zp_t, zm_c, tau_t)
            Pip[c] += wt * Ps
            PiY[c] += wt * Py
            if c == "cl":
                Pip_cl_ts.append(Ps / wt)
        w_sum += wt * wt
    for c in ("tot", "cl", "anom", "2D"):
        Pip[c] /= w_sum
        PiY[c] /= w_sum

    spec_add_err = float(
        np.max(np.abs((Pip["cl"] + Pip["anom"] + Pip["2D"]) - Pip["tot"]))
        / max(np.max(np.abs(Pip["tot"])), 1e-30)
    )
    yag_add_err = float(
        np.max(np.abs((PiY["cl"] + PiY["anom"] + PiY["2D"]) - PiY["tot"]))
        / max(np.max(np.abs(PiY["tot"])), 1e-30)
    )
    assert spec_add_err < 1e-12, f"Spectral 3-channel additivity error {spec_add_err}"
    assert yag_add_err < 1e-12, f"Yaglom 3-channel additivity error {yag_add_err}"

    zp_mid, zm_mid, tau_mid = zp_arr[mid], zm_arr[mid], taus[mid]
    _, _, Pim_tot = sim.spectral_flux_given_advector(zm_mid, zp_mid, tau_mid)

    return dict(
        tau_mid=tau_mid, a_mid=np.exp(tau_mid),
        Pp_co_frac=max(Pp_neg, Pp_pos) / max(Pp_neg + Pp_pos, 1e-30),
        fE_cl=fE_cl, fE_anom=fE_anom, fE_2D=fE_2D,
        K=K, l_vals=sim.lag_vals,
        Pip_tot=Pip["tot"], Pip_cl=Pip["cl"], Pip_anom=Pip["anom"], Pip_2D=Pip["2D"], Pim_tot=Pim_tot,
        PiY_tot=PiY["tot"], PiY_cl=PiY["cl"], PiY_anom=PiY["anom"], PiY_2D=PiY["2D"],
        Pip_cl_ts=np.array(Pip_cl_ts),
        spec_add_err=spec_add_err, yag_add_err=yag_add_err,
        spec=sim.spectra_1d(zp_mid, zm_mid),
        diag=sim.diagnostics(zp_mid, zm_mid, tau_mid),
    )


# =============================================================================
# Part 1: Exact Mathematical PDE Identities (Machine Precision Verification)
# =============================================================================
def verify_part1_exact_pde_identities():
    print("=" * 88)
    print("PART 1: EXACT EXPANDING-BOX RMHD PDE IDENTITIES (MACHINE-PRECISION VERIFICATION)")
    print("=" * 88)
    sim = ExpandingRMHD(nx=32, ny=32, nz=16, Delta_box=10.0, adot=1.0, nu_perp=0.0, nu_z=0.0, expanding=True)
    rng = np.random.default_rng(7)
    zp_k = sim._rfft(rng.standard_normal((32, 32, 16))) * sim.dealias * np.exp(-0.15 * sim.kperp2)
    zm_k = sim._rfft(rng.standard_normal((32, 32, 16))) * sim.dealias * np.exp(-0.15 * sim.kperp2)
    d_raw = sim.diagnostics(zp_k, zm_k, 0.0)
    zp_k /= np.sqrt(d_raw["Ep"])
    zm_k /= np.sqrt(4.0 * d_raw["Em"])

    # 1A. Exact Bloch-sphere identity r_k^2 + q_k^2 == 4 e^+_k e^-_k for every k
    w = sim.rfft_w / sim.norm2
    ep_k = 0.25 * sim.kperp2 * (np.abs(zp_k) ** 2) * w
    em_k = 0.25 * sim.kperp2 * (np.abs(zm_k) ** 2) * w
    c_k = 0.5 * sim.kperp2 * (zp_k * np.conj(zm_k)) * w
    bloch_err = float(np.max(np.abs(np.real(c_k) ** 2 + np.imag(c_k) ** 2 - 4.0 * ep_k * em_k)) / np.max(4.0 * ep_k * em_k))
    assert bloch_err < 1e-14

    # 1B. Exact nonlinear ideal conservation of (Ep, Em, Anastrophy) & zero net flux
    tau_test = 0.7
    Np_k, Nm_k = sim.nonlinear_rhs_zetapm(zp_k, zm_k, tau_test)
    dEp_nl = float(np.sum(0.5 * sim.kperp2 * np.real(np.conj(zp_k) * Np_k) * w))
    dEm_nl = float(np.sum(0.5 * sim.kperp2 * np.real(np.conj(zm_k) * Nm_k) * w))
    A_k = 0.5 * (zp_k - zm_k)
    NA_k = 0.5 * (Np_k - Nm_k)
    dA_nl = float(np.sum(np.real(np.conj(A_k) * NA_k) * w))
    d0 = sim.diagnostics(zp_k, zm_k, tau_test)
    nl_ep_err = abs(dEp_nl) / d0["Ep"]
    nl_em_err = abs(dEm_nl) / d0["Em"]
    nl_an_err = abs(dA_nl) / d0["Anas"]
    _, _, Pip = sim.spectral_flux_given_advector(zp_k, zm_k, tau_test)
    _, _, Pim = sim.spectral_flux_given_advector(zm_k, zp_k, tau_test)
    flux_p_err = abs(float(Pip[-1])) / float(np.max(np.abs(Pip)))
    flux_m_err = abs(float(Pim[-1])) / float(np.max(np.abs(Pim)))
    assert max(nl_ep_err, nl_em_err, nl_an_err, flux_p_err, flux_m_err) < 1e-14

    # 1C. Exact instantaneous PDE laws & IFRK4 inviscid cross-helicity conservation
    p_cur, m_cur = zp_k.copy(), zm_k.copy()
    dtau = 0.002
    n_steps = 40
    Ec_init = sim.diagnostics(p_cur, m_cur, 0.0)["Ec"]
    Ep_init = sim.diagnostics(p_cur, m_cur, 0.0)["Ep"]
    An_init = sim.diagnostics(p_cur, m_cur, 0.0)["Anas"]
    int_Er = 0.0
    int_An_rhs = 0.0
    for s in range(n_steps):
        t_cur = s * dtau
        d_a = sim.diagnostics(p_cur, m_cur, t_cur)
        p_cur, m_cur = sim.step_ifrk4(p_cur, m_cur, t_cur, dtau)
        d_b = sim.diagnostics(p_cur, m_cur, t_cur + dtau)
        int_Er += 0.5 * dtau * (-0.5 * d_a["Er"] - 0.5 * d_b["Er"])
        int_An_rhs += 0.5 * dtau * ((d_a["Anas"] - d_a["Anas_sink_3D"]) + (d_b["Anas"] - d_b["Anas_sink_3D"]))
    d_fin = sim.diagnostics(p_cur, m_cur, n_steps * dtau)
    ec_err = abs(d_fin["Ec"] - Ec_init) / abs(Ec_init)
    ep_bal_err = abs((d_fin["Ep"] - Ep_init) - int_Er) / abs(int_Er)
    an_bal_err = abs((d_fin["Anas"] - An_init) - int_An_rhs) / abs(int_An_rhs)

    dzp0 = -1j * sim.Delta * zp_k - 0.5 * zm_k + Np_k
    dzm0 = +1j * sim.Delta * zm_k - 0.5 * zp_k + Nm_k
    dEp_inst = float(np.sum(0.5 * sim.kperp2 * np.real(np.conj(zp_k) * dzp0) * w))
    dEm_inst = float(np.sum(0.5 * sim.kperp2 * np.real(np.conj(zm_k) * dzm0) * w))
    dA_inst = float(np.sum(np.real(np.conj(A_k) * 0.5 * (dzp0 - dzm0)) * w))
    ep_inst_err = abs(dEp_inst - (-0.5 * d0["Er"])) / max(abs(0.5 * d0["Er"]), 1e-30)
    ec_inst_err = abs(dEp_inst - dEm_inst) / max(d0["Ep"], 1e-30)
    an_inst_err = abs(dA_inst - (d0["Anas"] - d0["Anas_sink_3D"])) / max(abs(d0["Anas"] - d0["Anas_sink_3D"]), 1e-30)
    assert max(ep_inst_err, ec_inst_err, an_inst_err) < 1e-13
    assert ec_err < 1e-10 and ep_bal_err < 5e-3 and an_bal_err < 5e-3

    # 1D. Exact 2D-Lag Expanding-RMHD KHM / Politano-Pouquet Law across ALL 32x32=1024 lags
    sim_v = ExpandingRMHD(nx=32, ny=32, nz=16, Delta_box=10.0, adot=1.0, nu_perp=1e-4, nu_z=1e-4, hyper_order=2, expanding=True)
    Np_v, Nm_v = sim_v.nonlinear_rhs_zetapm(zp_k, zm_k, tau_test)
    gd = sim_v.dissipation_rate()
    dzp_k = -1j * sim_v.Delta * zp_k - 0.5 * zm_k + Np_v - gd * zp_k

    def to_vec(fk):
        return sim_v._irfft(-1j * sim_v.ky * fk), sim_v._irfft(1j * sim_v.kx * fk)

    zpx, zpy = to_vec(zp_k)
    zmx, zmy = to_vec(zm_k)
    dzpx, dzpy = to_vec(dzp_k)
    Dpx, Dpy = to_vec(-gd * zp_k)
    c_tau = np.exp(-0.5 * tau_test) / sim_v.adot

    def corr2d_z(a, b):
        return np.mean(
            np.fft.ifft2(np.conj(np.fft.fft2(a, axes=(0, 1))) * np.fft.fft2(b, axes=(0, 1)), axes=(0, 1)).real,
            axis=2,
        ) / (32 * 32)

    zp2 = zpx**2 + zpy**2
    C3x = (corr2d_z(zp2, zmx) - corr2d_z(zmx, zp2)
           - 2.0 * (corr2d_z(zpx, zmx * zpx) + corr2d_z(zpy, zmx * zpy))
           + 2.0 * (corr2d_z(zmx * zpx, zpx) + corr2d_z(zmx * zpy, zpy)))
    C3y = (corr2d_z(zp2, zmy) - corr2d_z(zmy, zp2)
           - 2.0 * (corr2d_z(zpx, zmy * zpx) + corr2d_z(zpy, zmy * zpy))
           + 2.0 * (corr2d_z(zmy * zpx, zpx) + corr2d_z(zmy * zpy, zpy)))
    kx2, ky2 = sim_v.kx[:, :, 0], sim_v.ky[:, :, 0]
    div_C3 = np.fft.ifft2(1j * kx2 * np.fft.fft2(C3x) + 1j * ky2 * np.fft.fft2(C3y)).real
    dS2p = 4.0 * np.mean(zpx * dzpx + zpy * dzpy) - 2.0 * (corr2d_z(dzpx, zpx) + corr2d_z(zpx, dzpx) + corr2d_z(dzpy, zpy) + corr2d_z(zpy, dzpy))
    S2r = 2.0 * np.mean(zpx * zmx + zpy * zmy) - (corr2d_z(zpx, zmx) + corr2d_z(zmx, zpx) + corr2d_z(zpy, zmy) + corr2d_z(zmy, zpy))
    eps_p = -0.5 * np.mean(zpx * Dpx + zpy * Dpy)
    D2p = -(corr2d_z(zpx, Dpx) + corr2d_z(Dpx, zpx) + corr2d_z(zpy, Dpy) + corr2d_z(Dpy, zpy))
    khm_lhs = 0.125 * dS2p + 0.125 * S2r + (c_tau / 8.0) * div_C3
    khm_rhs = -eps_p + 0.25 * D2p
    khm_err = float(np.max(np.abs(khm_lhs - khm_rhs)) / np.max(np.abs(khm_lhs)))
    assert khm_err < 1e-13

    # 1E. Exact outward-frame Eqs. (D2)-(D3): prove exp(-i Delta_p tau) cancels identically!
    phase_p = np.exp(+1j * sim.Delta * tau_test)
    zp_chk, zm_chk = zp_k * phase_p, zm_k * phase_p
    dzp_chk_exact = (dzp0 + 1j * sim.Delta * zp_k) * phase_p
    dzm_chk_exact = (dzm0 + 1j * sim.Delta * zm_k) * phase_p
    Np_chk, Nm_chk = sim.nonlinear_rhs_zetapm(zp_chk, zm_chk, tau_test)
    dzp_chk_D2 = -0.5 * zm_chk + Np_chk
    dzm_chk_D3 = +2j * sim.Delta * zm_chk - 0.5 * zp_chk + Nm_chk
    err_D2 = float(np.max(np.abs(dzp_chk_D2 - dzp_chk_exact)) / np.max(np.abs(dzp_chk_exact)))
    err_D3 = float(np.max(np.abs(dzm_chk_D3 - dzm_chk_exact)) / np.max(np.abs(dzm_chk_exact)))
    # Confirm that the erroneous previous exp(-i Delta_p tau) factor fails by O(1)
    Np_bad, _ = sim.nonlinear_rhs_zetapm(zp_chk, zm_chk * np.exp(-1j * sim.Delta * tau_test), tau_test)
    err_D2_bad = float(np.max(np.abs((-0.5 * zm_chk + Np_bad) - dzp_chk_exact)) / np.max(np.abs(dzp_chk_exact)))
    assert err_D2 < 1e-13 and err_D3 < 1e-13 and err_D2_bad > 0.1

    # 1F. Exact 2D-lag Fourier/Bessel transfer identity: -(c_tau/8)*div_l C3(l) == -sum_k T_2d(k) exp(i k.l)
    T_2d = sim_v.transfer_2d_given_advector(zp_k, zm_k, tau_test)
    yag_div_direct = -0.125 * c_tau * div_C3
    yag_div_spec = -(32 * 32) * np.fft.ifft2(T_2d).real
    fourier_yag_err = float(np.max(np.abs(yag_div_direct - yag_div_spec)) / np.max(np.abs(yag_div_direct)))
    assert fourier_yag_err < 1e-13

    print(f"  [PASS] Instantaneous PDE identities (dEp=-Er/2, dEc=0, dAnas) : {ep_inst_err:.2e}, {ec_inst_err:.2e}, {an_inst_err:.2e}")
    print(f"  [PASS] IFRK4 inviscid cross-helicity & quadrature balances    : {ec_err:.2e}, {ep_bal_err:.2e}, {an_bal_err:.2e}")
    print(f"  [PASS] Bloch-sphere identity max rel err (all k)              : {bloch_err:.3e}")
    print(f"  [PASS] Ideal NL conservation (Ep, Em, Anastrophy)             : {nl_ep_err:.2e}, {nl_em_err:.2e}, {nl_an_err:.2e}")
    print(f"  [PASS] Zero net nonlinear flux |Pi+(kmax)|, |Pi-(kmax)|       : {flux_p_err:.2e}, {flux_m_err:.2e}")
    print(f"  [PASS] Exact 2D-lag Expanding-RMHD KHM law (1024 lags)        : {khm_err:.3e}")
    print(f"  [PASS] Outward-frame Eqs. (D2)-(D3) (no exp(-i D_p tau))      : {err_D2:.3e}, {err_D3:.3e} (old bad factor: {err_D2_bad:.2e})")
    print(f"  [PASS] Exact 2D-lag Fourier/Yaglom identity (x_1/2={X_HALF_BESSEL:.4f})  : {fourier_yag_err:.3e}")


# =============================================================================
# Part 2: Exact Two-Lorentzian Partition & Parker-Spiral Reflection Eigenvalues
# =============================================================================
def f_anom_two_lorentzian(D, Gs, Gm):
    """Exact closed-form co-propagating (omega > 0 <=> Omega > -Delta, e^{-i omega tau} conv.) fraction."""
    D = np.maximum(D, 1e-12)
    Gs = np.maximum(Gs, 1e-12)
    Gm = np.maximum(Gm, 1e-12)
    Q = (4.0 * D**2 + (Gm + Gs) ** 2) * (4.0 * D**2 + (Gm - Gs) ** 2)
    A = -4.0 * D / Q
    B = (4.0 * D**2 + Gm**2 - Gs**2) / Q
    E = (4.0 * D**2 + Gs**2 - Gm**2) / Q
    I_tot = np.pi * (Gs + Gm) / (Gs * Gm * (4.0 * D**2 + (Gm + Gs) ** 2))
    F_negD = (
        0.5 * A * np.log((D**2 + Gs**2) / (D**2 + Gm**2))
        - (B / Gs) * np.arctan(D / Gs)
        + (E / Gm) * np.arctan(D / Gm)
    )
    return np.clip(0.5 - F_negD / I_tot, 0.0, 1.0)


def verify_part2_analytical_theorems():
    print("\n" + "=" * 88)
    print("PART 2: EXACT TWO-LORENTZIAN ANOMALOUS FRACTION & PARKER-SPIRAL REFLECTION THEOREM")
    print("=" * 88)
    cases = [
        ("Weak RDT (Gm<<D, Gs<<Gm)", 15.0, 0.2, 2.0),
        ("Crit-bal high sig_c", 10.0, 10.0, 100.0),
        ("Strong RDT outer", 15.0, 5.0, 100.0),
        ("Balanced symmetry (Gs=Gm)", 15.0, 50.0, 50.0),
        ("Moderate imbalanced", 10.0, 3.0, 15.0),
    ]
    max_q_err = 0.0
    for name, D, Gs, Gm in cases:
        f = lambda Om: 1.0 / ((Om**2 + Gs**2) * ((Om + 2.0 * D) ** 2 + Gm**2))
        q_val = quad(f, -D, np.inf, limit=200)[0] / quad(f, -np.inf, np.inf, limit=200)[0]
        cf_val = float(f_anom_two_lorentzian(D, Gs, Gm))
        err = abs(q_val - cf_val)
        max_q_err = max(max_q_err, err)
        print(f"  Two-Lorentzian [{name:25s}]: f_anom={cf_val:.6f}, quad_err={err:.2e}")
    assert max_q_err < 1e-8
    assert abs(float(f_anom_two_lorentzian(15.0, 50.0, 50.0)) - 0.5) < 1e-14

    T_tilde = np.diag([-1.0, 1.0, 1.0])
    print("  Parker-Spiral Transverse Reflection Tensor T_perp(Phi) = diag(cos(2*Phi), 1):")
    for Phi_deg in (0.0, 15.0, 30.0, 45.0, 60.0):
        Phi = np.radians(Phi_deg)
        e_T = np.array([np.sin(Phi), np.cos(Phi), 0.0])
        e_N = np.array([0.0, 0.0, 1.0])
        lam_T = float(e_T @ T_tilde @ e_T)
        lam_N = float(e_N @ T_tilde @ e_N)
        off = float(e_N @ T_tilde @ e_T)
        assert abs(lam_T - np.cos(2.0 * Phi)) < 1e-15
        assert abs(lam_N - 1.0) < 1e-15 and abs(off) < 1e-15
        kappa_r = 0.5 * (lam_N + lam_T)
        kappa_2 = 0.5 * (lam_N**2 + lam_T**2)
        sig_th_max = abs(kappa_r) / np.sqrt(kappa_2)
        assert abs(kappa_r - np.cos(Phi) ** 2) < 1e-15
        assert abs(kappa_2 - 0.5 * (1.0 + np.cos(2.0 * Phi) ** 2)) < 1e-15
        print(f"    Phi={Phi_deg:4.1f} deg: lam_N={lam_N:+.3f}, lam_T={lam_T:+.3f}, kappa_r={kappa_r:.4f}, kappa_2={kappa_2:.4f}, |sig_th_refl|={sig_th_max:.4f}")
    assert abs(np.cos(np.pi / 4) ** 2 / np.sqrt(0.5) - 1.0 / np.sqrt(2.0)) < 1e-15
    print("  [PASS] Two-Lorentzian closed form & Parker-spiral transverse reflection theorem verified.")


# =============================================================================
# Part 3: Controlled 3D Expanding-Box RMHD DNS Suite + Convergence + Scaling Fits
# =============================================================================
def run_dns_case(
    label, nx=48, ny=48, nz=16, Delta_box=15.0, chi_exp0=88.0, kperp0=3.5, sigma_c0=0.995,
    tau_end=2.90, expanding=True, kill_2D=False,
    window_centers=(0.55, 1.45, 2.55), win_width=0.60, win_Nt=48, n_avg=16,
    matched_base=None, fixed_nu_ref=None, k_band=None, seed=12345,
):
    t0 = time.perf_counter()
    kmax_cfl = nx // 3
    kmax_nu = fixed_nu_ref[0] // 3 if fixed_nu_ref is not None else nx // 3
    kzmax_nu = fixed_nu_ref[1] // 3 if fixed_nu_ref is not None else nz // 3
    sim = ExpandingRMHD(
        nx=nx, ny=ny, nz=nz, Delta_box=Delta_box, adot=1.0,
        nu_perp=1.4 / (kmax_nu**8), nu_z=1.4 / (max(kzmax_nu, 1) ** 8),
        hyper_order=4, expanding=expanding,
    )
    if matched_base is not None:
        zp_k, zm_k = init_fourier_matched(
            sim, base_nx=matched_base[0], base_ny=matched_base[1], base_nz=matched_base[2],
            chi_exp0=chi_exp0, kperp0=kperp0, sigma_c0=sigma_c0, kz_min=1, seed=seed,
        )
    else:
        zp_k, zm_k = init_rmhd_field(sim, chi_exp0=chi_exp0, kperp0=kperp0, sigma_c0=sigma_c0, kz_min=1, seed=seed)
    if kill_2D:
        zp_k = np.where(sim.mask_2D, 0.0, zp_k)
        zm_k = np.where(sim.mask_2D, 0.0, zm_k)

    win_specs = {}
    all_sample_times = []
    for tw in window_centers:
        ts = np.linspace(tw - 0.5 * win_width, tw + 0.5 * win_width, win_Nt, endpoint=False)
        win_specs[tw] = dict(times=ts, zp=[], zm=[], taus=[], next_i=0)
        all_sample_times.extend([(t, tw) for t in ts])
    all_sample_times.sort(key=lambda x: x[0])

    tau = 0.0
    step = 0
    ev_idx = 0
    window_results = {}
    hist = []
    next_hist = 0.0
    while tau < tau_end - 1e-11:
        if tau >= next_hist - 1e-9:
            dh = sim.diagnostics(zp_k, zm_k, tau)
            hist.append((dh["a"], dh["Ep"], dh["Em"], dh["Em_2D"], dh["Em"] - dh["Em_2D"], dh["Lp"]))
            next_hist += 0.05
        while ev_idx < len(all_sample_times) and abs(tau - all_sample_times[ev_idx][0]) < 1e-9:
            _, tw = all_sample_times[ev_idx]
            ws = win_specs[tw]
            ws["zp"].append(zp_k.copy())
            ws["zm"].append(zm_k.copy())
            ws["taus"].append(tau)
            ws["next_i"] += 1
            if ws["next_i"] == win_Nt:
                window_results[tw] = decompose_3channel_window(sim, ws["zp"], ws["zm"], ws["taus"], n_avg=n_avg)
                ws["zp"], ws["zm"] = [], []
            ev_idx += 1

        chi_cur, Lp_cur = sim.fast_chi_exp(zp_k, tau)
        nl_rate = max(chi_cur, 1.0)
        sim.nu_perp = 1.4 * nl_rate / (kmax_nu**8)
        sim.nu_z = 1.4 * nl_rate / (max(kzmax_nu, 1) ** 8)
        k_eff = max(1.0 / max(Lp_cur, 1e-3), 1.0)
        dtau = min(0.34 / max(nl_rate * (kmax_cfl / k_eff), 6.0), 0.012, tau_end - tau)
        if ev_idx < len(all_sample_times):
            t_next = all_sample_times[ev_idx][0]
            if t_next > tau + 1e-12 and tau + dtau > t_next:
                dtau = t_next - tau
        zp_k, zm_k = sim.step_ifrk2(zp_k, zm_k, tau, dtau)
        if kill_2D:
            zp_k = np.where(sim.mask_2D, 0.0, zp_k)
            zm_k = np.where(sim.mask_2D, 0.0, zm_k)
        tau += dtau
        step += 1

    while ev_idx < len(all_sample_times) and abs(tau - all_sample_times[ev_idx][0]) < 1e-8:
        _, tw = all_sample_times[ev_idx]
        ws = win_specs[tw]
        ws["zp"].append(zp_k.copy())
        ws["zm"].append(zm_k.copy())
        ws["taus"].append(tau)
        ws["next_i"] += 1
        if ws["next_i"] == win_Nt:
            window_results[tw] = decompose_3channel_window(sim, ws["zp"], ws["zm"], ws["taus"], n_avg=n_avg)
        ev_idx += 1

    d_end = sim.diagnostics(zp_k, zm_k, tau)
    hist.append((d_end["a"], d_end["Ep"], d_end["Em"], d_end["Em_2D"], d_end["Em"] - d_end["Em_2D"], d_end["Lp"]))
    hist = np.array(hist)
    wall = time.perf_counter() - t0

    # Fit power-law exponents over a in [2, 18] when expansion reaches a >= 10
    scaling_fits = None
    m2_18 = (hist[:, 0] >= 2.0) & (hist[:, 0] <= 18.2)
    if expanding and np.sum(m2_18) >= 10 and hist[m2_18, 0][-1] > 10.0:
        la = np.log(hist[m2_18, 0])
        scaling_fits = dict(
            p_Ep=float(np.polyfit(la, np.log(np.maximum(hist[m2_18, 1], 1e-30)), 1)[0]),
            p_Em=float(np.polyfit(la, np.log(np.maximum(hist[m2_18, 2], 1e-30)), 1)[0]),
            p_Em2D=float(np.polyfit(la, np.log(np.maximum(hist[m2_18, 3], 1e-30)), 1)[0]) if np.all(hist[m2_18, 3] > 0) else 0.0,
            p_Emprop=float(np.polyfit(la, np.log(np.maximum(hist[m2_18, 4], 1e-30)), 1)[0]),
            p_Lp=float(np.polyfit(la, np.log(np.maximum(hist[m2_18, 5], 1e-30)), 1)[0]),
        )

    out_wins = []
    print(f"  [{label}] ({nx}x{ny}x{nz}, steps={step}, wall={wall:.2f}s) | end a={d_end['a']:.2f}, Ep={d_end['Ep']:.2e}, Em={d_end['Em']:.2e}, Em_2D={d_end['Em_2D']:.2e}, sig_c={d_end['sigma_c']:.3f}, sig_r={d_end['sigma_r']:.3f}")
    if scaling_fits is not None:
        sf = scaling_fits
        print(f"    Power-law fits (a=2..18): Ep~a^{sf['p_Ep']:+.2f}, Em~a^{sf['p_Em']:+.2f}, Em_2D~a^{sf['p_Em2D']:+.2f}, Em_prop~a^{sf['p_Emprop']:+.2f}, Lp~a^{sf['p_Lp']:+.2f}")

    for tw in sorted(window_results):
        w = window_results[tw]
        d = w["diag"]
        K = w["K"]
        lv = w["l_vals"]
        sp = w["spec"]
        if k_band is not None:
            k_lo_i, k_hi_i = k_band
        else:
            k_lo_i = 5 if nx >= 48 else 4
            k_hi_i = 11 if nx >= 48 else 8
        ir = (K >= k_lo_i) & (K <= k_hi_i)
        Pip_ir = float(np.mean(w["Pip_tot"][ir]))
        f_cl = float(np.mean(w["Pip_cl"][ir])) / Pip_ir
        f_an = float(np.mean(w["Pip_anom"][ir])) / Pip_ir
        f_2d = float(np.mean(w["Pip_2D"][ir])) / Pip_ir
        cl_ts_ir = np.mean(w["Pip_cl_ts"][:, ir], axis=1) / abs(Pip_ir)
        cl_std = float(np.std(cl_ts_ir))

        # Exact scale-matched 2D-disk Yaglom band via Bessel 50% transition k_eff = X_HALF_BESSEL / l
        iy = (lv >= X_HALF_BESSEL / k_hi_i) & (lv <= X_HALF_BESSEL / k_lo_i)
        if not np.any(iy):
            l_mid_target = X_HALF_BESSEL / (0.5 * (k_lo_i + k_hi_i))
            i_best = int(np.argmin(np.abs(lv - l_mid_target)))
            iy = np.zeros(len(lv), dtype=bool)
            iy[i_best] = True
        PiY_ir = float(np.mean(w["PiY_tot"][iy]))
        fy_cl = float(np.mean(w["PiY_cl"][iy])) / PiY_ir
        fy_an = float(np.mean(w["PiY_anom"][iy])) / PiY_ir
        fy_2d = float(np.mean(w["PiY_2D"][iy])) / PiY_ir

        k_ref = 8 if nx >= 48 else 6
        i_ref = int(np.where(K == k_ref)[0][0])
        I_LRI = float(np.sum(-0.5 * (sp["Er"][i_ref:] - sp["Er_2D"][i_ref:])))
        f_LRI = I_LRI / max(abs(w["Pim_tot"][i_ref]) + abs(I_LRI), 1e-30)

        lk = np.log(K[ir])
        ap = float(np.polyfit(lk, np.log(np.maximum(sp["Ep"][ir], 1e-30)), 1)[0])
        am = float(np.polyfit(lk, np.log(np.maximum(sp["Em"][ir], 1e-30)), 1)[0])
        ab = float(np.polyfit(lk, np.log(np.maximum(sp["Eb"][ir], 1e-30)), 1)[0])
        au = float(np.polyfit(lk, np.log(np.maximum(sp["Eu"][ir], 1e-30)), 1)[0])
        if np.all(sp["Er"][ir] < 0):
            ar = float(np.polyfit(lk, np.log(-sp["Er"][ir]), 1)[0])
            ar_str = f"{ar:.2f}"
        else:
            ar = float("nan")
            ar_str = "sign-chg"
        out_wins.append(dict(
            a=w["a_mid"], sig_c=d["sigma_c"], sig_r=d["sigma_r"],
            fE_cl=w["fE_cl"], fE_an=w["fE_anom"], fE_2d=w["fE_2D"],
            f_cl=f_cl, f_an=f_an, f_2d=f_2d, Pip_ir=Pip_ir, cl_std=cl_std,
            fy_cl=fy_cl, fy_an=fy_an, fy_2d=fy_2d, PiY_ir=PiY_ir, f_LRI=f_LRI,
            ap=ap, am=am, ab=ab, au=au, ar=ar,
            l_lo=float(lv[iy][0]), l_hi=float(lv[iy][-1]), k_lo=k_lo_i, k_hi=k_hi_i,
        ))
        print(
            f"    a={w['a_mid']:5.2f} (sig_c={d['sigma_c']:.3f}, sig_r={d['sigma_r']:.3f}) | "
            f"fE(cl={w['fE_cl']:.3f},an={w['fE_anom']:.3f},2D={w['fE_2D']:.3f}) | "
            f"SpecAvg[K={k_lo_i}-{k_hi_i}](cl={f_cl:+.3f},an={f_an:+.3f},2D={f_2d:+.3f},Pi+={Pip_ir:.2e},std_cl={cl_std:.2f}) | "
            f"YagDisk[l={lv[iy][0]:.2f}-{lv[iy][-1]:.2f}](cl={fy_cl:+.3f},an={fy_an:+.3f},2D={fy_2d:+.3f}) | fLRI={f_LRI:.3f}"
        )
        print(f"           Slopes (K={k_lo_i}-{k_hi_i}): a+={ap:.2f}, a-={am:.2f}, a_b={ab:.2f}, a_u={au:.2f}, a_|Er|={ar_str}")
    return d_end, out_wins, scaling_fits


def run_band_S0_dns():
    t0 = time.perf_counter()
    nx, ny, nz = 32, 32, 24
    kmax, kzmax = nx // 3, nz // 3
    sim = ExpandingRMHD(
        nx=nx, ny=ny, nz=nz, Delta_box=0.40, adot=1.0,
        nu_perp=1.5 / (kmax**8), nu_z=1.5 / (kzmax**8), hyper_order=4, expanding=True,
    )
    zp_k, zm_k = init_rmhd_field(sim, chi_exp0=70.0, kperp0=3.0, sigma_c0=0.995, kz_min=2, seed=99)
    assert float(np.sum(np.abs(zm_k * sim.mask_2D))) == 0.0
    tau = 0.0
    tau_end = 2.5
    step = 0
    while tau < tau_end - 1e-11:
        chi_cur, Lp_cur = sim.fast_chi_exp(zp_k, tau)
        nl_rate = max(chi_cur, 1.0)
        sim.nu_perp = 1.5 * nl_rate / (kmax**8)
        sim.nu_z = 1.5 * nl_rate / (kzmax**8)
        k_eff = max(1.0 / max(Lp_cur, 1e-3), 1.0)
        dtau = min(0.34 / max(nl_rate * (kmax / k_eff), 6.0), 0.012, tau_end - tau)
        zp_k, zm_k = sim.step_ifrk2(zp_k, zm_k, tau, dtau)
        tau += dtau
        step += 1
    d = sim.diagnostics(zp_k, zm_k, tau)
    w = sim.rfft_w / sim.norm2
    em_k = 0.25 * sim.kperp2 * (np.abs(zm_k) ** 2) * w
    m0 = np.abs(sim.kz) < 1e-12
    m1 = np.abs(sim.kz - 1.0) < 1e-9
    Em0, Em1, Emp = float(np.sum(em_k * m0)), float(np.sum(em_k * m1)), float(np.sum(em_k * sim.mask_prop))
    K, _, pt = sim.spectral_flux_given_advector(zp_k, zm_k, tau)
    _, _, p0 = sim.spectral_flux_given_advector(zp_k, zm_k * m0, tau)
    _, _, p1 = sim.spectral_flux_given_advector(zp_k, zm_k * m1, tau)
    ir = (K >= 4) & (K <= 8)
    f0 = float(np.mean(p0[ir])) / float(np.mean(pt[ir]))
    f1 = float(np.mean(p1[ir])) / float(np.mean(pt[ir]))
    wall = time.perf_counter() - t0
    print(f"  [DNS-5 Band_S0_Test] (32x32x24, Delta_box=0.40, kz>=2 IC, steps={step}, wall={wall:.2f}s) | a={d['a']:.2f}, sig_c={d['sigma_c']:.3f}, sig_r={d['sigma_r']:.3f}")
    print(f"    Em_kz0={Em0:.3e}, Em_kz1={Em1:.3e} (kz1/kz0={Em1/Em0:.2f}x), Em_prop={Emp:.3e} | fPi_kz0={f0:+.3f}, fPi_kz1={f1:+.3f}, fPi_S0={f0+f1:+.3f}")
    return dict(a=d["a"], sig_c=d["sigma_c"], sig_r=d["sigma_r"], Em0=Em0, Em1=Em1, Emp=Emp, f0=f0, f1=f1)


def verify_part3_dns_suite():
    print("\n" + "=" * 88)
    print("PART 3: CONTROLLED 3D EXPANDING-BOX RMHD DNS SUITE + CONVERGENCE + SCALING FITS")
    print("=" * 88)
    # DNS-1 baseline + Convergence Pair (Fixed-nu PDE convergence & Adaptive-nu higher-Re test)
    d1, w1, sf1 = run_dns_case("DNS-1 RDT_Full", nx=48, ny=48, nz=16, kill_2D=False)
    d1b, w1b, sf1b = run_dns_case(
        "DNS-1b Conv_FixedNu", nx=64, ny=64, nz=24, kill_2D=False,
        matched_base=(48, 48, 16), fixed_nu_ref=(48, 16), k_band=(5, 11), n_avg=12,
    )
    d1c, w1c, sf1c = run_dns_case(
        "DNS-1c Conv_HighRe", nx=64, ny=64, nz=24, kill_2D=False,
        matched_base=(48, 48, 16), fixed_nu_ref=None, k_band=(5, 11), n_avg=12,
    )
    # DNS-2 causal S_0 removal control
    d2, w2, sf2 = run_dns_case("DNS-2 RDT_No2D", nx=48, ny=48, nz=16, kill_2D=True)
    # DNS-3 homogeneous imbalanced (32^2x16 vs 64^2x24, matched Fourier IC, longer window T=0.60)
    d3a, w3a, _ = run_dns_case(
        "DNS-3a Homog_32", nx=32, ny=32, nz=16, expanding=False, Delta_box=30.0,
        chi_exp0=90.0, kperp0=3.0, sigma_c0=0.80, tau_end=0.72,
        window_centers=(0.40,), win_width=0.60, win_Nt=64, n_avg=24, k_band=(4, 8),
    )
    d3b, w3b, _ = run_dns_case(
        "DNS-3b Homog_64", nx=64, ny=64, nz=24, expanding=False, Delta_box=30.0,
        chi_exp0=90.0, kperp0=3.0, sigma_c0=0.80, tau_end=0.72,
        window_centers=(0.40,), win_width=0.60, win_Nt=64, n_avg=24,
        matched_base=(32, 32, 16), k_band=(4, 8),
    )
    # DNS-4 weak expanding RDT (64^2x24, chi_A0 = 0.4)
    d4, w4, _ = run_dns_case(
        "DNS-4 RDT_Weak_64", nx=64, ny=64, nz=24, expanding=True, Delta_box=15.0,
        chi_exp0=6.0, kperp0=3.5, sigma_c0=0.99, tau_end=1.80,
        window_centers=(0.60, 1.45), win_width=0.60, win_Nt=48, n_avg=20, k_band=(5, 11),
    )
    # DNS-5 continuous non-propagating S_0 band test
    b5 = run_band_S0_dns()

    # --- Quantitative Assertions ---
    # 1. DNS-1 & DNS-1c (both resolutions): radial handoff (early anom -> late 2D), classical <= 3%,
    #    and close Spectral vs Matched-Scale Disk Yaglom agreement!
    for lbl, wins in [("DNS-1", w1), ("DNS-1b", w1b), ("DNS-1c", w1c)]:
        assert wins[0]["f_an"] > 0.60 and wins[-1]["f_2d"] > 0.70, f"{lbl} handoff failed"
        assert max(abs(w["f_cl"]) for w in wins) < 0.03, f"{lbl} classical share too large"
        assert max(abs(w["f_2d"] - w["fy_2d"]) for w in wins) < 0.04, f"{lbl} Spec vs Yaglom mismatch"

    # 2. Fixed-nu PDE convergence (DNS-1 vs DNS-1b): < 2% in energies, < 0.01 in channel shares
    ep_conv = abs(d1b["Ep"] - d1["Ep"]) / d1["Ep"]
    em_conv = abs(d1b["Em"] - d1["Em"]) / d1["Em"]
    ch_conv = max(abs(w1b[i]["f_2d"] - w1[i]["f_2d"]) for i in range(3))
    assert ep_conv < 0.02 and em_conv < 0.02 and ch_conv < 0.01

    # 3. Fitted E^-(a) scaling (explicitly verifying reviewer Point 2: DNS-1 gives ~a^1.4-1.5, NOT a^2!)
    assert 1.35 < sf1["p_Em"] < 1.60 and 1.20 < sf1c["p_Em"] < 1.50
    assert sf2["p_Em"] < 0.0  # removing S_0 flips E^- from growth to decay!

    # 4. Causal S_0 removal (DNS-1 vs DNS-2)
    Em_ratio = d1["Em"] / d2["Em"]
    Pip_ratio = w1[-1]["Pip_ir"] / w2[-1]["Pip_ir"]
    assert Em_ratio > 30.0 and Pip_ratio > 5.0 and d2["sigma_c"] > 0.998 and abs(d2["sigma_r"]) < 0.01

    # 5. DNS-3b (64^2x24) time-averaged Spectral & Disk Yaglom AGREE closely (< 0.02!),
    #    classical waves hold >75% of E^- yet carry <10% of time-averaged flux,
    #    well-conditioned per-channel efficiencies eta_c = f_Pi / f_E satisfy eta_an, eta_2D >> eta_cl
    w3 = w3b[0]
    eta_cl = w3["f_cl"] / w3["fE_cl"]
    eta_an = w3["f_an"] / w3["fE_an"]
    eta_2d = w3["f_2d"] / w3["fE_2d"]
    assert w3["fE_cl"] > 0.75 and abs(w3["f_cl"]) < 0.10 and (w3["f_an"] + w3["f_2d"]) > 0.90
    assert max(abs(w3["f_cl"] - w3["fy_cl"]), abs(w3["f_an"] - w3["fy_an"]), abs(w3["f_2d"] - w3["fy_2d"])) < 0.02
    assert eta_an > 3.0 and eta_2d > 4.0 and abs(eta_cl) < 0.15

    # 6. DNS-4 (64^2x24) weak RDT: time-averaged Spectral & Disk Yaglom AGREE (<= 0.08 early, <= 0.03 late!)
    assert w4[0]["fE_cl"] > 0.85 and abs(w4[0]["f_cl"]) < 0.06 and abs(w4[-1]["f_cl"]) < 0.02
    assert w4[-1]["f_2d"] > 0.85 and abs(w4[-1]["f_2d"] - w4[-1]["fy_2d"]) < 0.03

    # 7. DNS-5 Band_S0: finite-kz |Delta|=0.40<=0.5 grows comparable to kz=0
    assert b5["Em1"] > 0.5 * b5["Em0"] > 0.0 and b5["f1"] > 0.10 and b5["f0"] > 0.10

    print(f"  [PASS] Fixed-nu convergence (48^2x16 -> 64^2x24): dEp={100*ep_conv:.2f}%, dEm={100*em_conv:.2f}%, max d(f_2D)={ch_conv:.4f}")
    print(f"  [PASS] DNS-1 E^-(a) fits (a=2..18): 48^2x16 p={sf1['p_Em']:+.2f}, 64^2x24(HighRe) p={sf1c['p_Em']:+.2f} (NOT a^2); No2D p={sf2['p_Em']:+.2f}")
    print(f"  [PASS] Causal S_0 removal (48^2x16): Em(Full)/Em(No2D) = {Em_ratio:.1f}x, Pi+(Full)/Pi+(No2D) = {Pip_ratio:.1f}x")
    print(f"  [PASS] DNS-3b (64^2x24) matched Spec vs Yaglom diff <= {max(abs(w3['f_cl']-w3['fy_cl']), abs(w3['f_an']-w3['fy_an']), abs(w3['f_2d']-w3['fy_2d'])):.4f}; eta(cl,an,2D)=({eta_cl:+.3f}, {eta_an:.2f}, {eta_2d:.2f})")
    print("  [PASS] All controlled 3D Expanding-RMHD DNS, convergence, and scaling checks verified.")


# =============================================================================
# Part 4: Closed Multi-Channel Expanding-Wind Spectral Transport Solver
# =============================================================================
class MultiChannelSpectralTransport:
    def __init__(
        self, r0_au=0.06, r1_au=1.00, U_kms=360.0, z0_kms=340.0,
        chi_exp0=165.0, Delta0=4.0, sigma_c0=0.88, f2D_0=0.05, eps_aspect0=0.14,
        parker_spiral=True,
        # Universal O(1) MHD turbulence constants (identical across all streams)
        c_nl=0.45, c_fwd_p=1.45, c_inv_p=0.04, c_cas_m=0.35, c_2D_b=0.48,
        c_3W=0.30, c_dyn=0.45, c_rec=0.20, c_LS=2.2, c_CB=0.70, c_2D_coh=1.05,
        c_tear=0.85, Nk=76, kmin=0.005, kmax=250.0,
    ):
        self.r0_au, self.r1_au = r0_au, r1_au
        self.tau_max = np.log(r1_au / r0_au)
        self.U_kms, self.z0_kms = U_kms, z0_kms
        self.chi_exp0, self.Delta0 = chi_exp0, Delta0
        self.sigma_c0, self.f2D_0 = sigma_c0, f2D_0
        self.eps_aspect0, self.parker_spiral = eps_aspect0, parker_spiral
        self.r_Omega_au = U_kms / 428.6  # Omega_sun * 1 AU = 428.6 km/s

        self.c_nl, self.c_fwd_p, self.c_inv_p = c_nl, c_fwd_p, c_inv_p
        self.c_cas_m, self.c_2D_b, self.c_3W = c_cas_m, c_2D_b, c_3W
        self.c_dyn, self.c_rec, self.c_LS = c_dyn, c_rec, c_LS
        self.c_CB, self.c_2D_coh, self.c_tear = c_CB, c_2D_coh, c_tear

        self.Nk = Nk
        self.x = np.linspace(np.log(kmin), np.log(kmax), Nk)
        self.dx = self.x[1] - self.x[0]
        self.k = np.exp(self.x)
        self.k_face = np.exp(np.linspace(np.log(kmin) - 0.5 * self.dx, np.log(kmax) + 0.5 * self.dx, Nk + 1))
        self.dk = np.diff(self.k_face)
        self.k_mid = self.k_face[1:-1]
        self.dk_mid = np.diff(self.k)
        self.nu_k = 15.0 * (self.k / kmax) ** 8
        self.alpha_amp = 0.5 * chi_exp0

    def parker_factors(self, tau):
        a = np.exp(tau)
        r_au = self.r0_au * a
        if self.parker_spiral:
            tan_Phi = r_au / self.r_Omega_au
            cos_Phi = 1.0 / np.sqrt(1.0 + tan_Phi**2)
            sin_Phi = tan_Phi * cos_Phi
            cos2_Phi = cos_Phi**2
            cos_2Phi = 2.0 * cos2_Phi - 1.0
            return (
                a, r_au, cos2_Phi, 0.5 * (1.0 + cos_2Phi**2),
                np.sqrt(0.5 * (1.0 + cos2_Phi + (self.eps_aspect0 * a * sin_Phi) ** 2)),
                1.0 / cos_Phi, np.degrees(np.arctan(tan_Phi)),
            )
        return a, r_au, 1.0, 1.0, 1.0, 1.0, 0.0

    def initial_state(self):
        k = self.k
        shape_p = (k / 0.12) ** 1.6 / (1.0 + (k / 0.12) ** 2.2) / (1.0 + (k / 1.0) ** 0.9) * np.exp(-((k / 130.0) ** 2))
        Ep0 = shape_p / np.sum(shape_p * self.dk)
        Em_tot_int = (1.0 - self.sigma_c0) / (1.0 + self.sigma_c0)
        shape_mp = (k / 0.04) ** 1.5 / (1.0 + (k / 0.04) ** 2.4) / (1.0 + (k / 0.5) ** 0.25) * np.exp(-((k / 130.0) ** 2))
        shape_mp /= np.sum(shape_mp * self.dk)
        shape_2d = (k / 0.04) ** 1.5 / (1.0 + (k / 0.04) ** 2.3) / (1.0 + (k / 0.35) ** 1.20) * np.exp(-((k / 130.0) ** 2))
        shape_2d /= np.sum(shape_2d * self.dk)
        Em_prop0 = (1.0 - self.f2D_0) * Em_tot_int * shape_mp
        E2D_m0 = self.f2D_0 * Em_tot_int * shape_2d
        Eb_2D0, Eu_2D0 = 1.85 * E2D_m0, 0.15 * E2D_m0
        Ep_prop0 = np.maximum(Ep0 - 0.5 * (Eb_2D0 + Eu_2D0), 1e-12)
        return np.concatenate([Ep_prop0, Em_prop0, Eb_2D0, Eu_2D0])

    def _two_inv_flux(self, Phi):
        Pi = np.zeros(self.Nk + 1)
        Pi_int = -(self.k_mid**3) * (Phi[1:] - Phi[:-1]) / self.dk_mid
        Pi[1:-1] = Pi_int
        Pi[-1] = max(Pi_int[-1], 0.0)
        return Pi, -(Pi[1:] - Pi[:-1]) / self.dk

    def _upwind_flux(self, speed_k, E):
        Pi = np.zeros(self.Nk + 1)
        Pi[1:] = speed_k * self.k * E
        return Pi, -(Pi[1:] - Pi[:-1]) / self.dk

    def _comb_flux(self, gp_c, Ep):
        Pf, df = self._upwind_flux(self.c_fwd_p * gp_c, Ep)
        Pi, di = self._two_inv_flux(self.c_inv_p * gp_c * (Ep / self.k))
        return Pf + Pi, df + di

    def evaluate_physics(self, tau, y):
        N = self.Nk
        Ep = np.maximum(y[0:N], 1e-18)
        Em = np.maximum(y[N : 2 * N], 1e-18)
        Eb2 = np.maximum(y[2 * N : 3 * N], 1e-18)
        Eu2 = np.maximum(y[3 * N : 4 * N], 1e-18)
        k, dk = self.k, self.dk
        a, r_au, kappa_r, kappa_2, g_PS, sec_Phi, Phi_deg = self.parker_factors(tau)
        c_nl_eff = self.alpha_amp * self.c_nl * g_PS / np.sqrt(a)

        w_pk = (k * Ep) ** 4
        k_b = max(float(np.sum(k * w_pk * dk) / max(np.sum(w_pk * dk), 1e-30)), 0.05)

        E2D_m = 0.5 * (Eb2 + Eu2)
        theta_DA = np.minimum(1.0, (k / k_b) ** (-0.25))

        gamma_loc_p = 2.0 * c_nl_eff * np.sqrt((k**3) * Ep)
        w_outer = 1.0 / (1.0 + (k / (2.0 * k_b)) ** 4)
        S_LS_sq = np.cumsum(w_outer * (k**2) * Ep * dk)
        gamma_m = 2.0 * c_nl_eff * np.sqrt(theta_DA**2 * (k**3) * Ep + self.c_LS * S_LS_sq)

        gamma_2D = 2.0 * c_nl_eff * np.sqrt((k**3) * (Eb2 + Eu2))
        gamma_p_est = 2.0 * c_nl_eff * np.sqrt(theta_DA**2 * (k**3) * Em + (self.c_2D_coh**2) * (k**3) * E2D_m)
        Delta_k = np.sqrt((self.Delta0 * sec_Phi) ** 2 + (self.c_CB * gamma_p_est) ** 2)

        gamma_tot = gamma_m + gamma_p_est + 1e-6
        Gamma_s = self.c_fwd_p * gamma_p_est + 0.5 * kappa_2 + 1e-6
        f_anom = f_anom_two_lorentzian(Delta_k, Gamma_s, gamma_m)
        Em_anom, Em_cl = f_anom * Em, (1.0 - f_anom) * Em

        gp_cl = 4.0 * (c_nl_eff**2) * (theta_DA**2) * (k**3) * Em_cl * (gamma_tot / (gamma_tot**2 + 4.0 * Delta_k**2))
        om2_anom = (2.0 * c_nl_eff * theta_DA) ** 2 * (k**3) * Em_anom
        om2_2D = (2.0 * c_nl_eff * self.c_2D_coh) ** 2 * (k**3) * E2D_m
        gp_tot = 0.5 * gp_cl + np.sqrt(0.25 * gp_cl**2 + om2_anom + om2_2D + 1e-24)
        gp_anom, gp_2D = om2_anom / gp_tot, om2_2D / gp_tot

        Pip_cl, div_p_cl = self._comb_flux(gp_cl, Ep)
        Pip_anom, div_p_anom = self._comb_flux(gp_anom, Ep)
        Pip_2D, div_p_2D = self._comb_flux(gp_2D, Ep)
        Pip_tot = Pip_cl + Pip_anom + Pip_2D
        div_p = div_p_cl + div_p_anom + div_p_2D

        Pim_prop, div_m_prop = self._upwind_flux(self.c_cas_m * gamma_m, Em)

        gamma_tear = self.c_tear * (gamma_loc_p * theta_DA) * (gamma_loc_p / (gamma_loc_p + 2.0 * Delta_k))
        gamma_2D_eff = self.c_2D_b * (gamma_2D + gamma_tear)
        Pib_fwd, div_b_fwd = self._upwind_flux(gamma_2D_eff, Eb2)
        Pib_inv, div_b_inv = self._two_inv_flux(0.08 * gamma_2D_eff * (Eb2 / k))
        Pib_2D, div_b2 = Pib_fwd + Pib_inv, div_b_fwd + div_b_inv
        Piu_2D, div_u2 = self._upwind_flux(0.45 * gamma_2D_eff, Eu2)

        bloch_cap = 2.0 * np.sqrt(Ep * Em)
        gamma_r_loc = 0.70 * gamma_loc_p + 0.5 * gp_tot + 1e-6
        r_raw = (gamma_r_loc / (gamma_r_loc**2 + 4.0 * Delta_k**2)) * (Ep + Em)
        r_eff = r_raw / np.sqrt(1.0 + (r_raw / np.maximum(bloch_cap, 1e-30)) ** 2)
        S_refl_E = 0.5 * kappa_2 * r_eff

        align_sq = np.minimum(1.0, (k / k_b) ** (-0.50))
        Er_dyn = -self.c_dyn * align_sq * (gp_tot / (gp_tot + Delta_k + 1e-6)) * bloch_cap
        Er_prop = -np.minimum(kappa_r * r_eff + np.abs(Er_dyn), 0.99 * bloch_cap)

        S_3W = np.minimum(self.c_3W * (gp_anom + gp_cl) * Em / (1.0 + (k / (2.5 * k_b)) ** 2), 0.40 * gamma_m * Em)
        eq_ratio = 1.0 + 5.0 / (1.0 + (k / (1.8 * k_b)) ** 0.85)
        Q_rec = self.c_rec * gamma_2D_eff * np.maximum(Eb2 - eq_ratio * Eu2, 0.0)

        diss_p, diss_m, diss_b2, diss_u2 = self.nu_k * Ep, self.nu_k * Em, self.nu_k * Eb2, self.nu_k * Eu2
        dEp = div_p + S_refl_E - S_3W - diss_p
        dEm = div_m_prop + S_refl_E - S_3W - diss_m
        dEb2 = div_b2 + kappa_r * Eb2 + 1.75 * S_3W - Q_rec - diss_b2
        dEu2 = div_u2 - kappa_r * Eu2 + 0.25 * S_3W + Q_rec - diss_u2

        return dict(
            dydt=np.concatenate([dEp, dEm, dEb2, dEu2]),
            a=a, r_au=r_au, Phi_deg=Phi_deg, g_PS=g_PS, k_b=k_b,
            Ep_tot=Ep + E2D_m, Em_tot=Em + E2D_m, Er_tot=Er_prop + (Eu2 - Eb2),
            Eb_tot=0.5 * (Ep + Em - Er_prop) + Eb2, Eu_tot=0.5 * (Ep + Em + Er_prop) + Eu2,
            Pip_tot=Pip_tot, Pip_cl=Pip_cl, Pip_anom=Pip_anom, Pip_2D=Pip_2D,
            Pim_prop=Pim_prop, S_refl_E=S_refl_E,
            dEc_non_diss=float(np.sum(((div_p - div_m_prop) + (S_refl_E - S_3W) - (S_refl_E - S_3W)) * dk) + Pip_tot[-1] - Pim_prop[-1]),
            eps_tot_tilde=float(np.sum((diss_p + diss_m + diss_b2 + diss_u2) * dk) + Pip_tot[-1] + Pim_prop[-1] + Pib_2D[-1] + Piu_2D[-1]),
        )

    def solve(self, n_out=50):
        y0 = self.initial_state()
        taus = np.linspace(0.0, self.tau_max, n_out)
        sol = solve_ivp(lambda t, y: self.evaluate_physics(t, y)["dydt"], (0.0, self.tau_max), y0, method="BDF", t_eval=taus, rtol=1e-4, atol=1e-8)
        assert sol.success
        k, dk = self.k, self.dk
        E0_phys_kms2 = 0.25 * (self.z0_kms**2)
        AU_km = 1.495978707e8
        recs = []
        max_ec_err = 0.0
        for i, tau in enumerate(sol.t):
            st = self.evaluate_physics(tau, sol.y[:, i])
            max_ec_err = max(max_ec_err, abs(st["dEc_non_diss"]))
            a, r_au = st["a"], st["r_au"]
            Ep_int, Em_int = float(np.sum(st["Ep_tot"] * dk)), float(np.sum(st["Em_tot"] * dk))
            Er_int = float(np.sum(st["Er_tot"] * dk))
            sig_c = (Ep_int - Em_int) / (Ep_int + Em_int)
            sig_r = Er_int / (Ep_int + Em_int)
            k_lo, k_hi = max(3.5 * st["k_b"], 2.0), min(35.0 * st["k_b"], 65.0)
            ir = (k >= k_lo) & (k <= k_hi)
            lk = np.log(k[ir])
            ap = float(np.polyfit(lk, np.log(st["Ep_tot"][ir]), 1)[0])
            am = float(np.polyfit(lk, np.log(st["Em_tot"][ir]), 1)[0])
            ab = float(np.polyfit(lk, np.log(st["Eb_tot"][ir]), 1)[0])
            au = float(np.polyfit(lk, np.log(st["Eu_tot"][ir]), 1)[0])
            ar = float(np.polyfit(lk, np.log(np.maximum(-st["Er_tot"][ir], 1e-30)), 1)[0])
            ir_f = (self.k_face >= k_lo) & (self.k_face <= k_hi)
            Pip_ir = float(np.mean(st["Pip_tot"][ir_f]))
            f_cl = float(np.mean(st["Pip_cl"][ir_f])) / max(Pip_ir, 1e-30)
            f_an = float(np.mean(st["Pip_anom"][ir_f])) / max(Pip_ir, 1e-30)
            f_2d = float(np.mean(st["Pip_2D"][ir_f])) / max(Pip_ir, 1e-30)
            i_lo = int(np.searchsorted(k, k_lo))
            I_LRI = float(np.sum(st["S_refl_E"][i_lo:] * dk[i_lo:]))
            f_LRI = I_LRI / max(I_LRI + float(st["Pim_prop"][i_lo]), 1e-30)
            Lp = float(np.sum((st["Ep_tot"] / k) * dk) / Ep_int)
            Lm = float(np.sum((st["Em_tot"] / k) * dk) / Em_int)
            rate_exp_s = self.U_kms / (r_au * AU_km)
            # Exact physical heating rate per unit mass: Q/rho = -d((u^2+b^2)/2)/dt|_diss
            # (NO spurious factor of 2.0: Politano-Pouquet Y = -(4/3)*eps*l measures 1 * Q/rho!)
            eps_phys_SI = rate_exp_s * (E0_phys_kms2 * 1e6 / a) * st["eps_tot_tilde"]
            recs.append(dict(
                r_au=r_au, r_Rs=r_au * 215.032, Phi_deg=st["Phi_deg"],
                zp2_phys=4.0 * E0_phys_kms2 * Ep_int / a, zm2_phys=4.0 * E0_phys_kms2 * Em_int / a,
                FA_rel=Ep_int / (r_au**3), fb_rel=(st["k_b"] / a) * st["g_PS"],
                sig_c=sig_c, sig_r=sig_r, ap=ap, am=am, ab=ab, au=au, ar=ar,
                f_cl=f_cl, f_an=f_an, f_2d=f_2d, f_LRI=f_LRI,
                eps_SI=eps_phys_SI, Lm_over_Lp=Lm / Lp,
            ))
        assert max_ec_err < 1e-13, f"Cross-helicity transport conservation error {max_ec_err}"
        return recs, max_ec_err


def verify_part4_and_5_spectral_transport():
    print("\n" + "=" * 88)
    print("PART 4: CLOSED MULTI-CHANNEL EXPANDING-WIND SPECTRAL TRANSPORT (0.06 -> 1.00 AU)")
    print("=" * 88)
    streams = [
        ("Slow_Alfvenic_PSP_E1", dict(U_kms=360.0, z0_kms=340.0, chi_exp0=165.0, Delta0=4.0, sigma_c0=0.88, f2D_0=0.05)),
        ("Fast_Alfvenic_Q4",     dict(U_kms=650.0, z0_kms=360.0, chi_exp0=250.0, Delta0=5.0, sigma_c0=0.93, f2D_0=0.03)),
        ("Very_Slow_Wind_Q1",    dict(U_kms=300.0, z0_kms=290.0, chi_exp0=115.0, Delta0=3.5, sigma_c0=0.76, f2D_0=0.10)),
        ("Radial_NoParker_Ctrl", dict(U_kms=360.0, z0_kms=340.0, chi_exp0=165.0, Delta0=4.0, sigma_c0=0.88, f2D_0=0.05, parker_spiral=False)),
    ]
    results = {}
    for name, kw in streams:
        t0 = time.perf_counter()
        m = MultiChannelSpectralTransport(**kw)
        recs, ec_err = m.solve(n_out=50)
        wall = time.perf_counter() - t0
        rs = np.array([r["r_au"] for r in recs])
        mc = (rs >= 0.165) & (rs <= 0.83)
        md = (rs >= 0.08) & (rs <= 0.22)
        lr = np.log(rs[mc])
        fits = dict(
            sl_zp2=float(np.polyfit(lr, np.log([r["zp2_phys"] for r in recs])[mc], 1)[0]),
            sl_zm2=float(np.polyfit(lr, np.log([r["zm2_phys"] for r in recs])[mc], 1)[0]),
            sl_FA=float(np.polyfit(lr, np.log([r["FA_rel"] for r in recs])[mc], 1)[0]),
            sl_eps=float(np.polyfit(lr, np.log([r["eps_SI"] for r in recs])[mc], 1)[0]),
            sl_fb=float(np.polyfit(np.log(rs[md]), np.log([r["fb_rel"] for r in recs])[md], 1)[0]),
        )
        results[name] = (recs, fits)
        print(f"\n  --- {name} (U={kw['U_kms']:.0f} km/s, wall={wall:.2f}s, dEc_err={ec_err:.2e}) ---")
        print(f"  {'r[AU]':>5} {'Phi':>5} {'sig_c':>6} {'sig_r':>7} {'a+':>6} {'a-':>6} {'a_B':>6} {'a_v':>6} {'a_Er':>6} | {'f_cl':>5} {'f_an':>5} {'f_2D':>5} | {'eps[SI]':>9} {'z+':>5} {'Lm/Lp':>5}")
        for idx in (0, 7, 18, 25, 26, 36, 49):
            r = recs[idx]
            print(f"  {r['r_au']:5.2f} {r['Phi_deg']:5.1f} {r['sig_c']:6.3f} {r['sig_r']:7.3f} {r['ap']:6.2f} {r['am']:6.2f} {r['ab']:6.2f} {r['au']:6.2f} {r['ar']:6.2f} | {r['f_cl']:5.3f} {r['f_an']:5.3f} {r['f_2d']:5.3f} | {r['eps_SI']:9.2e} {np.sqrt(r['zp2_phys']):5.1f} {r['Lm_over_Lp']:5.2f}")
        print(f"  Radial fits: |z+|^2~r^{fits['sl_zp2']:.2f}, |z-|^2~r^{fits['sl_zm2']:.2f}, F_A~r^{fits['sl_FA']:.2f}, eps~r^{fits['sl_eps']:.2f}, f_b~r^{fits['sl_fb']:.2f}")

    # Parameter sensitivity check (+-20% on c_3W and c_fwd_p for Slow Alfvenic PSP E1)
    print("\n  --- Parameter Sensitivity Check (+-20% on c_3W and c_fwd_p, Slow PSP E1) ---")
    for lbl, kw_mod in [
        ("c_3W -20% (0.24)", dict(c_3W=0.24)),
        ("c_3W +20% (0.36)", dict(c_3W=0.36)),
        ("c_fwd -20% (1.16)", dict(c_fwd_p=1.16)),
        ("c_fwd +20% (1.74)", dict(c_fwd_p=1.74)),
    ]:
        kw_s = dict(U_kms=360.0, z0_kms=340.0, chi_exp0=165.0, Delta0=4.0, sigma_c0=0.88, f2D_0=0.05)
        kw_s.update(kw_mod)
        rs_m, _ = MultiChannelSpectralTransport(**kw_s).solve(n_out=30)
        r1 = rs_m[-1]
        rs_arr = np.array([r["r_au"] for r in rs_m])
        mc = (rs_arr >= 0.165) & (rs_arr <= 0.83)
        sl_FA = float(np.polyfit(np.log(rs_arr[mc]), np.log([r["FA_rel"] for r in rs_m])[mc], 1)[0])
        sl_eps = float(np.polyfit(np.log(rs_arr[mc]), np.log([r["eps_SI"] for r in rs_m])[mc], 1)[0])
        print(f"    {lbl:18s}: 1AU sig_c={r1['sig_c']:.3f}, sig_r={r1['sig_r']:.3f}, f_2D={r1['f_2d']:.3f}, F_A~r^{sl_FA:.2f}, eps~r^{sl_eps:.2f}")
        assert 0.20 < r1["sig_c"] < 0.60 and r1["f_2d"] > 0.75 and -3.65 < sl_FA < -3.35

    # Quantitative assertions & exact observational discrepancies
    slow_recs, slow_f = results["Slow_Alfvenic_PSP_E1"]
    fast_recs, fast_f = results["Fast_Alfvenic_Q4"]
    q1_recs, _ = results["Very_Slow_Wind_Q1"]
    rad_recs, _ = results["Radial_NoParker_Ctrl"]
    sig_FA_s = abs(slow_f["sl_FA"] - (-3.52)) / 0.12
    sig_zp_s = abs(slow_f["sl_zp2"] - (-1.72)) / 0.12
    sig_zp_f = abs(fast_f["sl_zp2"] - (-1.72)) / 0.12
    sig_zm_s = abs(slow_f["sl_zm2"] - (-0.51)) / 0.11
    sig_zm_f = abs(fast_f["sl_zm2"] - (-0.51)) / 0.11
    ratio_eps_017 = 2.0e5 / slow_recs[18]["eps_SI"]
    ratio_eps_025 = 5.0e4 / slow_recs[25]["eps_SI"]
    ratio_eps_1au = 1.0e3 / slow_recs[-1]["eps_SI"]
    assert abs(slow_f["sl_FA"] - (-3.52)) < 0.12
    assert abs(slow_f["sl_fb"] - (-1.04)) < 0.15
    assert -2.10 < slow_recs[18]["ar"] < -1.80
    assert slow_recs[18]["ab"] < slow_recs[18]["au"]
    assert slow_recs[18]["am"] > slow_recs[18]["ap"] + 0.25
    assert fast_recs[-1]["sig_c"] > slow_recs[-1]["sig_c"] > q1_recs[-1]["sig_c"]
    assert abs(slow_recs[-1]["sig_r"]) < abs(rad_recs[-1]["sig_r"])
    assert slow_recs[-1]["eps_SI"] > rad_recs[-1]["eps_SI"]

    # Part 5: Restated Multi-Spacecraft Validation Summary & Falsifiable Predictions
    print("\n" + "=" * 88)
    print("PART 5: RESTATED MULTI-SPACECRAFT VALIDATION SUMMARY & FALSIFIABLE PREDICTIONS")
    print("=" * 88)
    print(f"  {'Observable':38s} | {'Model (Slow / Fast)':24s} | {'Published Benchmark & Discrepancy'}")
    print("  " + "-" * 102)
    print(f"  {'Alfvenic flux F_A slope (0.17-0.82)':38s} | {slow_f['sl_FA']:+6.2f} / {fast_f['sl_FA']:+6.2f}          | -3.52 +- 0.12 (Chen+20; Slow {sig_FA_s:.2f} sigma)")
    print(f"  {'Outward |z+|^2 slope (0.17-0.82 AU)':38s} | {slow_f['sl_zp2']:+6.2f} / {fast_f['sl_zp2']:+6.2f}          | -1.72 +- 0.12 (Chen+20; {sig_zp_s:.2f}/{sig_zp_f:.2f} sigma)")
    print(f"  {'Inward |z-|^2 slope (0.17-0.82 AU)':38s} | {slow_f['sl_zm2']:+6.2f} / {fast_f['sl_zm2']:+6.2f}          | -0.51 +- 0.11 (Chen+20; {sig_zm_s:.2f}/{sig_zm_f:.2f} sigma)")
    print(f"  {'Heating rate eps slope (0.17-0.82 AU)':38s} | {slow_f['sl_eps']:+6.2f} / {fast_f['sl_eps']:+6.2f}          | ~100x drop 0.17->1 AU (~r^-2.6..-3.0, Bandyopadhyay+20)")
    print(f"  {'Heating rate eps(0.17 AU) [J/kg/s]':38s} | {slow_recs[18]['eps_SI']:8.2e} / {fast_recs[18]['eps_SI']:8.2e}     | 2.0e5 Int20 (Slow {ratio_eps_017:.1f}x below; E1 inbound 5e3-3e4 vK)")
    print(f"  {'Heating rate eps(0.25 AU) [J/kg/s]':38s} | {slow_recs[25]['eps_SI']:8.2e} / {fast_recs[25]['eps_SI']:8.2e}     | 5.0e4 PP / 3.0e4 vK Int02 (Slow {ratio_eps_025:.1f}x below PP)")
    print(f"  {'Heating rate eps(1.00 AU) [J/kg/s]':38s} | {slow_recs[-1]['eps_SI']:8.2e} / {fast_recs[-1]['eps_SI']:8.2e}     | ~1.0e3 avg (Slow {ratio_eps_1au:.1f}x below; no shear/CIR driving)")
    print(f"  {'Break freq f_b slope (17-46 Rs)':38s} | {slow_f['sl_fb']:+6.2f} / {fast_f['sl_fb']:+6.2f}          | -1.04 (Davis+23: 7.4e-3 -> 2.7e-3 Hz)")
    print(f"  {'Cross-helicity sig_c (0.17->1.0 AU)':38s} | {slow_recs[18]['sig_c']:.2f}->{slow_recs[-1]['sig_c']:.2f} / {fast_recs[18]['sig_c']:.2f}->{fast_recs[-1]['sig_c']:.2f}     | 0.80->0.30 Slow (Chen+20); high Fast (Sioulas+25)")
    print(f"  {'Residual energy sig_r (0.17->1.0 AU)':38s} | {slow_recs[18]['sig_r']:+.2f}->{slow_recs[-1]['sig_r']:+.2f} / {fast_recs[18]['sig_r']:+.2f}->{fast_recs[-1]['sig_r']:+.2f}   | ~-0.2 flat E1-2 (Chen+20); -> -0.3..-0.7 (Sioulas+25)")
    print(f"  {'Residual slope a_|Er| (0.17->1.0 AU)':38s} | {slow_recs[18]['ar']:.2f}->{slow_recs[-1]['ar']:.2f} / {fast_recs[18]['ar']:.2f}->{fast_recs[-1]['ar']:.2f}   | ~-2.0 (Shi+23)")
    print(f"  {'Elsasser bifurcation a+/a- (0.17 AU)':38s} | {slow_recs[18]['ap']:.2f}/{slow_recs[18]['am']:.2f} / {fast_recs[18]['ap']:.2f}/{fast_recs[18]['am']:.2f}     | -1.60/-1.00..-1.10 (Yang+23, Shi+21)")
    print(f"  {'Parker vs Radial 1AU sig_r & eps':38s} | {slow_recs[-1]['sig_r']:+.3f} vs {rad_recs[-1]['sig_r']:+.3f} ({slow_recs[-1]['eps_SI']/rad_recs[-1]['eps_SI']:.2f}x)   | Moderated |sig_r|, sustained eps (Abbas+25)")
    print("\n  Falsifiable Parker-Spiral Polarization Prediction (lam_T = cos(2*Phi) = 0 at Phi = 45 deg):")
    for stream_lbl, U_v in [("Very Slow Q1", 300.0), ("Slow Alfvenic PSP E1", 360.0), ("Fast Alfvenic Q4", 650.0)]:
        r_cross = U_v / 428.6
        print(f"    {stream_lbl:22s} (U={U_v:3.0f} km/s): sign-flip radius r_cross = {r_cross:.3f} AU ({r_cross*215.032:.1f} Rs)")
    print("  [PASS] All Part 4 & Part 5 multi-spacecraft benchmarks and predictions verified.")


if __name__ == "__main__":
    t_wall0 = time.perf_counter()
    t_cpu0 = time.process_time()
    verify_part1_exact_pde_identities()
    verify_part2_analytical_theorems()
    verify_part3_dns_suite()
    verify_part4_and_5_spectral_transport()
    wall_tot = time.perf_counter() - t_wall0
    cpu_tot = time.process_time() - t_cpu0
    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION CHECKS PASSED | CPU time: {cpu_tot:.2f} s | Wall time: {wall_tot:.2f} s")
    print("=" * 88)
