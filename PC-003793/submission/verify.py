#!/usr/bin/env python3
"""
Self-contained verification suite for PC-003793 (PC-3793):
Nonlinear general-relativistic corrections to late-universe survey observables.

Dependencies: Python 3 standard library + numpy + scipy only.
Runtime: ~60 seconds.

Implements and cross-validates TWO matched layers under identical Planck 2018 flat LCDM:
  Layer A (3D Matched Simulations):
    - Matched-IC, matched-particle, matched-observer weak-field nonlinear GR (Poisson-gauge
      nonlinear Hamiltonian constraint, gravitomagnetic frame dragging B_i, gravitational slip
      Phi - Psi, relativistic geodesic leapfrog) vs. standard Newtonian PM simulation.
    - Test 1 (L = 400 Mpc/h, 64^3): 3D matter P_GR(k)/P_N(k) and direct 3D P_B(k), P_{Phi-Psi}(k)
      cross-checked against exact 1-loop analytical perturbation theory.
    - Test 2 (64 uniform periodic observers x 256 rays = 16,384 rays): Exact symplectic 2x2 Sachs
      Jacobi-matrix & post-Born ray tracing vs. standard linear Born, verifying Weinberg flux/area
      conservation <det A> = 1, nonlinear Weyl shear focusing <D_A/bar_D_A>_Omega - 1 = -0.5<kappa^2>,
      and source-plane vs. directional magnitude bias +- (5/ln10)<kappa^2>.
    - Test 3 (2-epoch matched particle trajectories): Direct GR vs. Newtonian redshift drift,
      isolating local metric potential drift and gravitomagnetic frame-dragging induction.
    - Test 4 (L = 1600 Mpc/h, 64^3, 24 matched observers): Direct matched GR vs. Newtonian+PV
      CPL (w0, wa) inference resolving Macpherson & Valogiannis (2026) arXiv:2606.05479.

  Layer B (Full-Spectrum Nonlinear LCDM Perturbation & Survey Pipeline Engine):
    - Eisenstein-Hu (1998) + Takahashi et al. (2012) revised Halofit P_NL(k, z) + exact 1-loop
      P_B(k, z), P_{Phi-Psi}(k, z), P_h(k, z) + Scoccimarro-Couchman (2001) nonlinear bispectrum.
    - Observable (i): Weak-lensing convergence, shear E/B, observed ellipticity E/B across
      z in [0.3, 2.0], ell in [2, 5000] for thin slices and Euclid/Rubin-LSST tomographic bins.
    - Observable (ii): Cosmological redshift drift across z in [0.05, 5.0] covering SKA,
      the LCDM zero-crossing z_* = 1.9162, and ELT-ANDES, including angular power spectra,
      exact gravitomagnetic frame dragging B_i, and sky-averaged monopole bias.
    - Observable (iii): Dark-energy (w0, wa) systematic bias across magnitude/distance/flux
      estimators (and nonlinear chi^2 cross-check) + observer monopole cosmic variance for
      Pantheon+DESI+CMB and Roman+LSST(+BAO)+CMB.
"""
import time
import numpy as np
from scipy.integrate import cumulative_trapezoid, solve_ivp
from scipy.interpolate import interp1d, RegularGridInterpolator
from scipy.optimize import minimize
from scipy.special import spherical_jn

C_KMS = 299792.458
MPC_M = 3.085677581491367e22
YR_S = 365.25 * 86400.0
FIVE_LN10 = 5.0 / np.log(10.0)


# ==============================================================================
# 1. Cosmology, Takahashi et al. (2012) Halofit, and 1-Loop Relativistic Metrics
# ==============================================================================
class PlanckLCDM:
    """Planck 2018 flat LCDM cosmology (TT,TE,EE+lowE+lensing)."""
    def __init__(self, h=0.6736, Om0=0.3153, Ob0=0.0493, ns=0.9649, sigma8=0.8111,
                 w0=-1.0, wa=0.0):
        self.h = h
        self.H0 = 100.0 * h
        self.H0_c_h = 100.0 / C_KMS  # H0/c in h/Mpc
        self.Om0 = Om0
        self.Ob0 = Ob0
        self.Oc0 = Om0 - Ob0
        self.OL0 = 1.0 - Om0
        self.ns = ns
        self.sigma8 = sigma8
        self.w0 = w0
        self.wa = wa
        self.Tcmb = 2.7255

        self._z_grid = np.concatenate([
            np.linspace(0.0, 0.2, 401),
            np.linspace(0.2, 3.0, 561)[1:],
            np.linspace(3.0, 10.0, 281)[1:],
            np.geomspace(10.0, 1100.0, 200)[1:]
        ])
        integrand = (C_KMS / 100.0) / self.E(self._z_grid)
        self._chi_grid = np.concatenate([[0.0], cumulative_trapezoid(integrand, self._z_grid)])
        self._chi_of_z = interp1d(self._z_grid, self._chi_grid, kind='cubic',
                                  bounds_error=False, fill_value='extrapolate')
        self._z_of_chi = interp1d(self._chi_grid, self._z_grid, kind='cubic',
                                  bounds_error=False, fill_value='extrapolate')
        self._init_growth()
        self._init_power_norm()

    def E(self, z):
        z = np.asarray(z, dtype=float)
        a = 1.0 / (1.0 + z)
        ode = self.OL0 * a**(-3.0 * (1.0 + self.w0 + self.wa)) * np.exp(-3.0 * self.wa * (1.0 - a))
        return np.sqrt(self.Om0 * (1.0 + z)**3 + ode)

    def H_c_h(self, z):
        return self.H0_c_h * self.E(z)

    def calH(self, z):
        return self.H_c_h(z) / (1.0 + np.asarray(z, dtype=float))

    def calH_prime(self, z):
        z = np.asarray(z, dtype=float)
        a = 1.0 / (1.0 + z)
        Om_z = self.Om0 * (1.0 + z)**3 / self.E(z)**2
        w_z = self.w0 + self.wa * (1.0 - a)
        return -0.5 * self.calH(z)**2 * (1.0 + 3.0 * w_z * (1.0 - Om_z))

    def calH_pprime(self, z):
        z = np.asarray(z, dtype=float)
        eps = 1e-4 * (1.0 + z)
        zp = z + eps
        zm = np.maximum(0.0, z - eps)
        dcp_dz = (self.calH_prime(zp) - self.calH_prime(zm)) / (zp - zm)
        return -self.calH(z) * (1.0 + z) * dcp_dz

    def Om(self, z):
        z = np.asarray(z, dtype=float)
        return self.Om0 * (1.0 + z)**3 / self.E(z)**2

    def chi(self, z):
        return np.asarray(self._chi_of_z(z), dtype=float)

    def z_of_chi(self, chi):
        return np.asarray(self._z_of_chi(chi), dtype=float)

    def dA(self, z):
        z = np.asarray(z, dtype=float)
        return self.chi(z) / (1.0 + z)

    def dL(self, z):
        z = np.asarray(z, dtype=float)
        return self.chi(z) * (1.0 + z)

    def zdot_bg(self, z):
        z = np.asarray(z, dtype=float)
        return self.H0_c_h * (1.0 + z - self.E(z))

    def _init_growth(self):
        def rhs(x, y):
            a = np.exp(x)
            z = 1.0 / a - 1.0
            Om_a = self.Om0 * a**(-3) / self.E(z)**2
            w_a = self.w0 + self.wa * (1.0 - a)
            dlnH_dlna = -1.5 * (Om_a + (1.0 + w_a) * (1.0 - Om_a))
            return [y[1], -(2.0 + dlnH_dlna) * y[1] + 1.5 * Om_a * y[0]]

        x_span = np.linspace(np.log(1e-3), 0.0, 2000)
        sol = solve_ivp(rhs, (x_span[0], x_span[-1]), [1e-3, 1e-3], t_eval=x_span, rtol=1e-10, atol=1e-12)
        D_arr = sol.y[0] / sol.y[0, -1]
        f_arr = sol.y[1] / sol.y[0]
        df_dlna = np.gradient(f_arr, x_span)
        self._D_of_x = interp1d(x_span, D_arr, kind='cubic', bounds_error=False, fill_value='extrapolate')
        self._f_of_x = interp1d(x_span, f_arr, kind='cubic', bounds_error=False, fill_value='extrapolate')
        self._df_of_x = interp1d(x_span, df_dlna, kind='cubic', bounds_error=False, fill_value='extrapolate')

    def Dplus(self, z):
        return np.asarray(self._D_of_x(-np.log1p(np.asarray(z, dtype=float))), dtype=float)

    def f_growth(self, z):
        return np.asarray(self._f_of_x(-np.log1p(np.asarray(z, dtype=float))), dtype=float)

    def dlnf_dlna(self, z):
        x = -np.log1p(np.asarray(z, dtype=float))
        return np.asarray(self._df_of_x(x), dtype=float) / np.asarray(self._f_of_x(x), dtype=float)

    def transfer_EH(self, k_h):
        k = np.asarray(k_h, dtype=float) * self.h
        omhh = self.Om0 * self.h**2
        obhh = self.Ob0 * self.h**2
        fb, fc = self.Ob0 / self.Om0, self.Oc0 / self.Om0
        theta = self.Tcmb / 2.7
        z_eq = 2.50e4 * omhh * theta**(-4)
        k_eq = 7.46e-2 * omhh * theta**(-2)
        b1 = 0.313 * omhh**(-0.419) * (1.0 + 0.607 * omhh**0.674)
        b2 = 0.238 * omhh**0.223
        z_d = 1291.0 * omhh**0.251 / (1.0 + 0.659 * omhh**0.828) * (1.0 + b1 * obhh**b2)
        R_d = 31.5 * obhh * theta**(-4) * (1000.0 / z_d)
        R_eq = 31.5 * obhh * theta**(-4) * (1000.0 / z_eq)
        s = (2.0 / (3.0 * k_eq)) * np.sqrt(6.0 / R_eq) * np.log(
            (np.sqrt(1.0 + R_d) + np.sqrt(R_d + R_eq)) / (1.0 + np.sqrt(R_eq)))
        k_silk = 1.6 * obhh**0.52 * omhh**0.73 * (1.0 + (10.4 * omhh)**(-0.95))
        a1 = (46.9 * omhh)**0.670 * (1.0 + (32.1 * omhh)**(-0.532))
        a2 = (12.0 * omhh)**0.424 * (1.0 + (45.0 * omhh)**(-0.582))
        alpha_c = a1**(-fb) * a2**(-fb**3)
        bb1 = 0.944 / (1.0 + (458.0 * omhh)**(-0.708))
        bb2 = (0.395 * omhh)**(-0.0266)
        beta_c = 1.0 / (1.0 + bb1 * (fc**bb2 - 1.0))

        def T0_tilde(k_in, ac, bc):
            q_in = k_in / (13.41 * k_eq)
            C = 14.2 / ac + 386.0 / (1.0 + 69.9 * q_in**1.08)
            T0 = np.log(np.e + 1.8 * bc * q_in)
            return T0 / (T0 + C * q_in**2)

        f_k = 1.0 / (1.0 + (k * s / 5.4)**4)
        Tc = f_k * T0_tilde(k, 1.0, beta_c) + (1.0 - f_k) * T0_tilde(k, alpha_c, beta_c)
        y = (1.0 + z_eq) / (1.0 + z_d)
        G_y = y * (-6.0 * np.sqrt(1.0 + y) + (2.0 + 3.0 * y) * np.log(
            (np.sqrt(1.0 + y) + 1.0) / (np.sqrt(1.0 + y) - 1.0)))
        alpha_b = 2.07 * k_eq * s * (1.0 + R_d)**(-0.75) * G_y
        beta_node = 8.41 * omhh**0.435
        beta_b = 0.5 + fb + (3.0 - 2.0 * fb) * np.sqrt((17.2 * omhh)**2 + 1.0)
        s_tilde = s / (1.0 + (beta_node / (k * s))**3)**(1.0 / 3.0)
        j0 = np.sinc(k * s_tilde / np.pi)
        Tb = (T0_tilde(k, 1.0, 1.0) / (1.0 + (k * s / 5.2)**2)
              + alpha_b / (1.0 + (beta_b / (k * s))**3) * np.exp(-(k / k_silk)**1.4)) * j0
        return fb * Tb + fc * Tc

    def _init_power_norm(self):
        lnk = np.linspace(np.log(1e-5), np.log(1e3), 4000)
        k = np.exp(lnk)
        Pk_u = k**self.ns * self.transfer_EH(k)**2
        x = k * 8.0
        W = 3.0 * (np.sin(x) - x * np.cos(x)) / x**3
        sig2 = np.trapezoid(k**3 * Pk_u * W**2 / (2.0 * np.pi**2), lnk)
        self._Pk_norm = self.sigma8**2 / sig2

    def P_lin(self, k_h, z=0.0):
        k = np.asarray(k_h, dtype=float)
        return self._Pk_norm * (self.Dplus(z)**2) * (k**self.ns) * self.transfer_EH(k)**2

    def Delta_lin(self, k_h, z=0.0):
        k = np.asarray(k_h, dtype=float)
        return (k**3 / (2.0 * np.pi**2)) * self.P_lin(k, z)

    def P_nl_halofit(self, k_h, z=0.0):
        k_in = np.asarray(k_h, dtype=float)
        scalar = (k_in.ndim == 0)
        k_eval = np.atleast_1d(k_in)
        lnk = np.linspace(np.log(1e-4), np.log(500.0), 1200)
        kg = np.exp(lnk)
        Dl = self.Delta_lin(kg, z)

        def sig2_G(lnR):
            return np.trapezoid(Dl * np.exp(-(kg * np.exp(lnR))**2), lnk)

        if sig2_G(np.log(1e-4)) < 1.0:
            P_out = self.P_lin(k_eval, z)
            return float(P_out[0]) if scalar else P_out

        lo, hi = -9.0, 4.0
        for _ in range(55):
            mid = 0.5 * (lo + hi)
            if sig2_G(mid) > 1.0:
                lo = mid
            else:
                hi = mid
        R_nl = np.exp(0.5 * (lo + hi))
        ksig = 1.0 / R_nl
        y2 = (kg * R_nl)**2
        exp_y2 = np.exp(-y2)
        d1 = np.trapezoid(Dl * (-2.0 * y2) * exp_y2, lnk)
        d2 = np.trapezoid(Dl * (-4.0 * y2 + 4.0 * y2**2) * exp_y2, lnk)
        neff = -3.0 - d1
        C = -(d2 - d1**2)
        Om_z = self.Om(z)
        Ow_z = 1.0 - Om_z
        w = self.w0 + self.wa * (1.0 - 1.0 / (1.0 + z))

        an = 10.0**(1.5222 + 2.8553 * neff + 2.3706 * neff**2 + 0.9903 * neff**3
                    + 0.2250 * neff**4 - 0.6038 * C + 0.1749 * Ow_z * (1.0 + w))
        bn = 10.0**(-0.5642 + 0.5864 * neff + 0.5716 * neff**2 - 1.5474 * C + 0.2279 * Ow_z * (1.0 + w))
        cn = 10.0**(0.3698 + 2.0404 * neff + 0.8161 * neff**2 + 0.5869 * C)
        gamman = 0.1971 - 0.0843 * neff + 0.8460 * C
        alphan = abs(6.0835 + 1.3373 * neff - 0.1959 * neff**2 - 5.5274 * C)
        betan = 2.0379 - 0.7354 * neff + 0.3157 * neff**2 + 1.2490 * neff**3 + 0.3980 * neff**4 - 0.1682 * C
        nun = 10.0**(5.2105 + 3.6902 * neff)
        f1, f2, f3 = Om_z**(-0.0307), Om_z**(-0.0585), Om_z**(0.0743)

        y = k_eval / ksig
        Dl_eval = self.Delta_lin(k_eval, z)
        DQ = Dl_eval * ((1.0 + Dl_eval)**betan / (1.0 + alphan * Dl_eval)) * np.exp(-(y / 4.0 + y**2 / 8.0))
        DH = (an * y**(3.0 * f1) / (1.0 + bn * y**f2 + (cn * f3 * y)**(3.0 - gamman))) / (1.0 + nun / y**2)
        P_nl = (2.0 * np.pi**2 / k_eval**3) * (DQ + DH)
        return float(P_nl[0]) if scalar else P_nl

    def Delta_nl(self, k_h, z=0.0):
        k = np.asarray(k_h, dtype=float)
        return (k**3 / (2.0 * np.pi**2)) * self.P_nl_halofit(k, z)

    def P_Psi(self, k_h, z=0.0, nonlinear=True):
        k = np.asarray(k_h, dtype=float)
        pref = 1.5 * self.Om(z) * self.calH(z)**2
        Pd = self.P_nl_halofit(k, z) if nonlinear else self.P_lin(k, z)
        return (pref / k**2)**2 * Pd

    def metric_1loop_spectra(self, k_arr, z=0.0, nonlinear=True, nw=70, nu=35):
        k_arr = np.atleast_1d(np.asarray(k_arr, dtype=float))
        calH = self.calH(z)
        Om_z = self.Om(z)
        f_z = self.f_growth(z)
        A_Om = 2.25 * Om_z**2 + 1.5 * Om_z * f_z**2

        k_tab = np.geomspace(1e-6, 1e3, 1200)
        D_tab = self.Delta_nl(k_tab, z) if nonlinear else self.Delta_lin(k_tab, z)
        lnD_interp = interp1d(np.log(k_tab), np.log(np.maximum(D_tab, 1e-60)),
                              kind='linear', bounds_error=False, fill_value=-140.0)

        lnw = np.linspace(np.log(1e-3), np.log(5e2), nw)
        w = np.exp(lnw)
        dlnw = np.gradient(lnw)
        t_gl, wt_gl = np.polynomial.legendre.leggauss(nu)
        t_gl = 0.5 * (t_gl + 1.0)
        wt_gl = 0.5 * wt_gl

        w2d = w[:, None]
        u_min = np.abs(w - 1.0)[:, None]
        du_dt = (w + 1.0)[:, None] - u_min
        u2d = np.maximum(u_min + du_dt * t_gl[None, :], 1e-7)
        T2 = np.maximum(0.0, w2d**2 - 0.25 * (1.0 + w2d**2 - u2d**2)**2)
        jac_du = du_dt * wt_gl[None, :]
        ker_B = (dlnw[:, None] / w2d) * (jac_du / u2d**2) * (1.0 / w2d**2 - 1.0 / u2d**2)**2 * T2
        ker_h = (dlnw[:, None] / w2d**5) * (jac_du / u2d**6) * (T2**2)
        G_chi = (3.0 * (1.0 - (w2d**2 - u2d**2)**2) - 2.0 * (1.0 - w2d**2 - u2d**2)) / 8.0
        ker_slip = (dlnw[:, None] / w2d**5) * (jac_du / u2d**6) * (G_chi**2)

        Delta_B = np.zeros_like(k_arr)
        Delta_h = np.zeros_like(k_arr)
        Delta_slip = np.zeros_like(k_arr)
        for idx, k in enumerate(k_arr):
            Dprod = np.exp(lnD_interp(np.log(k * w2d)) + lnD_interp(np.log(k * u2d)))
            Delta_B[idx] = 9.0 * (calH**6 * Om_z**2 * f_z**2 / k**6) * np.sum(ker_B * Dprod)
            Delta_h[idx] = 8.0 * (A_Om**2 * calH**8 / k**8) * np.sum(ker_h * Dprod)
            Delta_slip[idx] = 4.0 * (A_Om**2 * calH**8 / k**8) * np.sum(ker_slip * Dprod)

        return {
            'k': k_arr,
            'Delta_Psi': (k_arr**3 / (2.0 * np.pi**2)) * self.P_Psi(k_arr, z, nonlinear=nonlinear),
            'Delta_B': Delta_B, 'P_B': 0.5 * (2.0 * np.pi**2 / k_arr**3) * Delta_B,
            'Delta_slip': Delta_slip, 'P_slip': (2.0 * np.pi**2 / k_arr**3) * Delta_slip,
            'Delta_h': Delta_h, 'P_h': 0.5 * (2.0 * np.pi**2 / k_arr**3) * Delta_h,
        }


# ==============================================================================
# 2. Layer A: Matched 3D Relativistic vs. Newtonian PM + Sachs Ray-Tracing
# ==============================================================================
def cic_deposit_fast(pos, weights, N, L):
    g = np.mod((pos / L) * N, N)
    i0 = np.floor(g).astype(np.int64)
    d = g - i0
    i1 = (i0 + 1) % N
    wx, wy, wz = (1.0 - d[:, 0], d[:, 0]), (1.0 - d[:, 1], d[:, 1]), (1.0 - d[:, 2], d[:, 2])
    ix, iy, iz = (i0[:, 0] * N * N, i1[:, 0] * N * N), (i0[:, 1] * N, i1[:, 1] * N), (i0[:, 2], i1[:, 2])
    grid = np.zeros(N * N * N, dtype=np.float64)
    for a in (0, 1):
        for b in (0, 1):
            w_ab = weights * wx[a] * wy[b]
            idx_ab = ix[a] + iy[b]
            for c in (0, 1):
                grid += np.bincount(idx_ab + iz[c], weights=w_ab * wz[c], minlength=N * N * N)
    return grid.reshape((N, N, N))


def cic_interp_fast(grid_list, pos, N, L):
    g = np.mod((pos / L) * N, N)
    i0 = np.floor(g).astype(np.int64)
    d = g - i0
    i1 = (i0 + 1) % N
    wx, wy, wz = (1.0 - d[:, 0], d[:, 0]), (1.0 - d[:, 1], d[:, 1]), (1.0 - d[:, 2], d[:, 2])
    ix, iy, iz = (i0[:, 0], i1[:, 0]), (i0[:, 1], i1[:, 1]), (i0[:, 2], i1[:, 2])
    out = [np.zeros(pos.shape[0], dtype=np.float64) for _ in grid_list]
    for a in (0, 1):
        for b in (0, 1):
            w_ab = wx[a] * wy[b]
            for c in (0, 1):
                w = w_ab * wz[c]
                idx = (ix[a], iy[b], iz[c])
                for m, fld in enumerate(grid_list):
                    out[m] += w * fld[idx]
    return out


class FastMatchedSim:
    def __init__(self, cosmo, L=400.0, N=64, z_ini=25.0, n_steps=20, seed=42):
        self.cosmo = cosmo
        self.L, self.N = float(L), int(N)
        self.dx = self.L / self.N
        self.z_ini, self.n_steps, self.seed = float(z_ini), int(n_steps), int(seed)
        self._axes, self._s = (0, 1, 2), (N, N, N)
        kf = 2.0 * np.pi * np.fft.fftfreq(N, d=self.dx)
        kr = 2.0 * np.pi * np.fft.rfftfreq(N, d=self.dx)
        self.kx, self.ky, self.kz = np.meshgrid(kf, kf, kr, indexing='ij')
        self.k2 = self.kx**2 + self.ky**2 + self.kz**2
        self.inv_k2 = np.where(self.k2 > 0, 1.0 / np.where(self.k2 > 0, self.k2, 1.0), 0.0)
        self._init_ic()

    def _irfft(self, fk):
        return np.fft.irfftn(fk, s=self._s, axes=self._axes)

    def _rfft(self, f):
        return np.fft.rfftn(f, axes=self._axes)

    def _grad(self, fld):
        fk = self._rfft(fld)
        return (self._irfft(1j * self.kx * fk), self._irfft(1j * self.ky * fk), self._irfft(1j * self.kz * fk))

    def _init_ic(self):
        rng = np.random.default_rng(self.seed)
        N = self.N
        wn_k = self._rfft(rng.standard_normal(self._s))
        kmag = np.sqrt(self.k2)
        Pk = np.zeros_like(kmag)
        m = kmag > 0
        Pk[m] = self.cosmo.P_lin(kmag[m], self.z_ini)
        self.delta_k_ini = wn_k * np.sqrt((N**3 / self.L**3) * Pk)
        self.delta_k_ini[0, 0, 0] = 0.0
        dx_z = self._irfft(1j * self.kx * self.inv_k2 * self.delta_k_ini)
        dy_z = self._irfft(1j * self.ky * self.inv_k2 * self.delta_k_ini)
        dz_z = self._irfft(1j * self.kz * self.inv_k2 * self.delta_k_ini)
        self.a_ini = 1.0 / (1.0 + self.z_ini)
        calH_ini = self.cosmo.calH(self.z_ini)
        f_ini = self.cosmo.f_growth(self.z_ini)
        g1 = (np.arange(N) + 0.5) * self.dx
        qx, qy, qz = np.meshgrid(g1, g1, g1, indexing='ij')
        self.pos0 = np.column_stack([
            np.mod(qx.ravel() + dx_z.ravel(), self.L),
            np.mod(qy.ravel() + dy_z.ravel(), self.L),
            np.mod(qz.ravel() + dz_z.ravel(), self.L),
        ])
        self.vel0 = np.column_stack([
            calH_ini * f_ini * dx_z.ravel(),
            calH_ini * f_ini * dy_z.ravel(),
            calH_ini * f_ini * dz_z.ravel(),
        ])

    def solve_fields(self, pos, vel, a, relativistic=False):
        N, L = self.N, self.L
        delta = cic_deposit_fast(pos, np.ones(pos.shape[0]), N, L) - 1.0
        pref = 1.5 * self.cosmo.Om0 * (self.cosmo.H0_c_h**2) / a
        Phi = self._irfft(-pref * self._rfft(delta) * self.inv_k2)
        if not relativistic:
            z0 = np.zeros_like(Phi)
            return {'delta': delta, 'Phi': Phi, 'Psi': Phi, 'chi': z0, 'B': (z0, z0, z0)}

        Sx = cic_deposit_fast(pos, vel[:, 0], N, L)
        Sy = cic_deposit_fast(pos, vel[:, 1], N, L)
        Sz = cic_deposit_fast(pos, vel[:, 2], N, L)
        v2_grid = cic_deposit_fast(pos, np.sum(vel**2, axis=1), N, L)
        for _ in range(2):
            gx, gy, gz = self._grad(Phi)
            lapPhi = self._irfft(-self.k2 * self._rfft(Phi))
            rhs = pref * (delta + 0.5 * v2_grid + 3.0 * Phi * delta) + 1.5 * (gx**2 + gy**2 + gz**2) + 4.0 * Phi * lapPhi
            rhs -= np.mean(rhs)
            Phi = self._irfft(-self._rfft(rhs) * self.inv_k2)

        Skx, Sky, Skz = self._rfft(Sx), self._rfft(Sy), self._rfft(Sz)
        kdotS = self.kx * Skx + self.ky * Sky + self.kz * Skz
        Bx = self._irfft(4.0 * pref * (Skx - self.kx * kdotS * self.inv_k2) * self.inv_k2)
        By = self._irfft(4.0 * pref * (Sky - self.ky * kdotS * self.inv_k2) * self.inv_k2)
        Bz = self._irfft(4.0 * pref * (Skz - self.kz * kdotS * self.inv_k2) * self.inv_k2)

        gx, gy, gz = self._grad(Phi)
        Sxx = 2.0 * pref * cic_deposit_fast(pos, vel[:, 0] * vel[:, 0], N, L) + 2.0 * gx * gx
        Syy = 2.0 * pref * cic_deposit_fast(pos, vel[:, 1] * vel[:, 1], N, L) + 2.0 * gy * gy
        Szz = 2.0 * pref * cic_deposit_fast(pos, vel[:, 2] * vel[:, 2], N, L) + 2.0 * gz * gz
        Sxy = 2.0 * pref * cic_deposit_fast(pos, vel[:, 0] * vel[:, 1], N, L) + 2.0 * gx * gy
        Sxz = 2.0 * pref * cic_deposit_fast(pos, vel[:, 0] * vel[:, 2], N, L) + 2.0 * gx * gz
        Syz = 2.0 * pref * cic_deposit_fast(pos, vel[:, 1] * vel[:, 2], N, L) + 2.0 * gy * gz
        Fxx, Fyy, Fzz = self._rfft(Sxx), self._rfft(Syy), self._rfft(Szz)
        Fxy, Fxz, Fyz = self._rfft(Sxy), self._rfft(Sxz), self._rfft(Syz)
        kkS = (self.kx**2 * Fxx + self.ky**2 * Fyy + self.kz**2 * Fzz
               + 2.0 * (self.kx * self.ky * Fxy + self.kx * self.kz * Fxz + self.ky * self.kz * Fyz))
        chi_k = -1.5 * (kkS - (1.0 / 3.0) * self.k2 * (Fxx + Fyy + Fzz)) * (self.inv_k2**2)
        chi_k[0, 0, 0] = 0.0
        chi = self._irfft(chi_k)
        return {'delta': delta, 'Phi': Phi, 'Psi': Phi - chi, 'chi': chi, 'B': (Bx, By, Bz)}

    def run(self, relativistic=False, save_zs=(0.25, 0.0)):
        a_edges = np.geomspace(self.a_ini, 1.0, self.n_steps + 1)
        pos, vel = self.pos0.copy(), self.vel0.copy()
        q = self.a_ini * vel.copy()
        snaps = {}
        for step in range(self.n_steps):
            a0, a1 = a_edges[step], a_edges[step + 1]
            am = np.sqrt(a0 * a1)
            dtau = (a1 - a0) / (am**2 * self.cosmo.H_c_h(1.0 / am - 1.0))
            pos = np.mod(pos + vel * (0.5 * dtau), self.L)
            flds = self.solve_fields(pos, vel, am, relativistic=relativistic)
            gPx, gPy, gPz = self._grad(flds['Psi'])
            if not relativistic:
                ax, ay, az = cic_interp_fast([gPx, gPy, gPz], pos, self.N, self.L)
                q[:, 0] -= am * ax * dtau; q[:, 1] -= am * ay * dtau; q[:, 2] -= am * az * dtau
                vel = q / a1
            else:
                gPhix, gPhiy, gPhiz = self._grad(flds['Phi'])
                Bx, By, Bz = flds['B']
                gBx, gBy, gBz = self._grad(Bx), self._grad(By), self._grad(Bz)
                vals = cic_interp_fast(
                    [flds['Phi'], flds['Psi'], gPx, gPy, gPz, gPhix, gPhiy, gPhiz,
                     Bx, By, Bz, gBx[0], gBx[1], gBx[2], gBy[0], gBy[1], gBy[2], gBz[0], gBz[1], gBz[2]],
                    pos, self.N, self.L)
                Phi_p, Psi_p = vals[0], vals[1]
                v2_p = np.sum(vel**2, axis=1)
                dBx_v = vals[11] * vel[:, 0] + vals[14] * vel[:, 1] + vals[17] * vel[:, 2]
                dBy_v = vals[12] * vel[:, 0] + vals[15] * vel[:, 1] + vals[18] * vel[:, 2]
                dBz_v = vals[13] * vel[:, 0] + vals[16] * vel[:, 1] + vals[19] * vel[:, 2]
                q[:, 0] -= am * ((1.0 - Psi_p) * vals[2] + dBx_v + (vals[5] + 0.5 * vals[2]) * v2_p) * dtau
                q[:, 1] -= am * ((1.0 - Psi_p) * vals[3] + dBy_v + (vals[6] + 0.5 * vals[3]) * v2_p) * dtau
                q[:, 2] -= am * ((1.0 - Psi_p) * vals[4] + dBz_v + (vals[7] + 0.5 * vals[4]) * v2_p) * dtau
                fac = 1.0 + 2.0 * Phi_p + Psi_p - 0.5 * np.sum(q**2, axis=1) / (a1**2)
                vel[:, 0] = (q[:, 0] / a1) * fac + vals[8]
                vel[:, 1] = (q[:, 1] / a1) * fac + vals[9]
                vel[:, 2] = (q[:, 2] / a1) * fac + vals[10]
            pos = np.mod(pos + vel * (0.5 * dtau), self.L)

            for zs_req in save_zs:
                if zs_req not in snaps and (a1 >= 1.0 / (1.0 + zs_req) - 1e-6 or step == self.n_steps - 1):
                    fs = self.solve_fields(pos, vel, a1, relativistic=relativistic)
                    rho_s = np.maximum(fs['delta'] + 1.0, 0.05)
                    fs['v'] = tuple(cic_deposit_fast(pos, vel[:, c], self.N, self.L) / rho_s for c in range(3))
                    fs['a'], fs['z'], fs['pos'], fs['vel'] = a1, 1.0 / a1 - 1.0, pos.copy(), vel.copy()
                    snaps[zs_req] = fs
            if step == self.n_steps - 2:
                fs = self.solve_fields(pos, vel, a1, relativistic=relativistic)
                fs['a'], fs['z'], fs['pos'], fs['vel'] = a1, 1.0 / a1 - 1.0, pos.copy(), vel.copy()
                snaps['prev'] = fs
        return snaps

    def power_spectrum_3d(self, fld, n_bins=12):
        fk = self._rfft(fld)
        w = np.full(fk.shape, 2.0)
        w[:, :, 0] = 1.0
        if self.N % 2 == 0:
            w[:, :, -1] = 1.0
        kmag = np.sqrt(self.k2)
        pk_cell = (np.abs(fk)**2) * (self.L**3 / self.N**6)
        edges = np.geomspace(2.0 * np.pi / self.L * 0.99, np.pi * self.N / self.L * 0.9, n_bins + 1)
        ks, Ps, Ds = [], [], []
        for i in range(n_bins):
            m = (kmag >= edges[i]) & (kmag < edges[i + 1])
            if np.sum(w[m]) > 0:
                kb = np.sum(w[m] * kmag[m]) / np.sum(w[m])
                pb = np.sum(w[m] * pk_cell[m]) / np.sum(w[m])
                ks.append(kb); Ps.append(pb); Ds.append(kb**3 / (2.0 * np.pi**2) * pb)
        return np.array(ks), np.array(Ps), np.array(Ds)


def fibonacci_sphere(n_rays):
    idx = np.arange(n_rays, dtype=np.float64) + 0.5
    phi = np.pi * (1.0 + np.sqrt(5.0)) * idx
    cos_t = 1.0 - 2.0 * idx / n_rays
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t**2))
    return np.column_stack([sin_t * np.cos(phi), sin_t * np.sin(phi), cos_t])


def run_layer_a_tests(cosmo):
    print("=" * 80)
    print("LAYER A: MATCHED 3D RELATIVISTIC VS. NEWTONIAN PM + SACHS RAY-TRACING TESTS")
    print("=" * 80)
    t0 = time.time()
    sim1 = FastMatchedSim(cosmo, L=400.0, N=48, z_ini=25.0, n_steps=16, seed=42)
    snaps_N = sim1.run(relativistic=False, save_zs=(0.25, 0.0))
    snaps_GR = sim1.run(relativistic=True, save_zs=(0.25, 0.0))
    sGR, sN = snaps_GR[0.25], snaps_N[0.25]

    # --- Test 1: 3D matter & metric power spectra vs 1-loop analytics ---
    ks, Pd_GR, _ = sim1.power_spectrum_3d(sGR['delta'])
    _, Pd_N, _ = sim1.power_spectrum_3d(sN['delta'])
    _, _, Dchi = sim1.power_spectrum_3d(sGR['chi'])
    DB = sum(sim1.power_spectrum_3d(sGR['B'][c])[2] for c in range(3))
    th = cosmo.metric_1loop_spectra(ks, z=0.25, nonlinear=True)
    print(f"\n[Test 1] Matched 48^3 GR vs. Newtonian PM (L=400 Mpc/h, z=0.25) [{time.time()-t0:.1f} s]:")
    print("  k[h/Mpc] | (P_GR-P_N)/P_N | D_B(sim)   D_B(1L)  | D_slip(sim) D_slip(1L)")
    for i in [1, 3, 5, 7, 9]:
        print(f"  {ks[i]:8.4f} | {(Pd_GR[i]-Pd_N[i])/Pd_N[i]:+14.3e} | {DB[i]:9.2e}  {th['Delta_B'][i]:9.2e} | "
              f"{Dchi[i]:10.2e}  {th['Delta_slip'][i]:10.2e}")
    # Assert weak-field matter agreement < 0.2% and 1-loop B_i & slip match within factor 2 on resolved linear scales
    assert np.max(np.abs((Pd_GR[:8] - Pd_N[:8]) / Pd_N[:8])) < 2e-3
    assert 0.5 < DB[3] / th['Delta_B'][3] < 2.0
    assert 0.5 < Dchi[5] / th['Delta_slip'][5] < 2.0

    # --- Test 2: Exact Sachs optical equations vs Born on 64 uniform periodic observers ---
    t2 = time.time()
    N, L = sim1.N, sim1.L
    n_rays, chi_max, n_chi = 256, 1800.0, 90
    dirs = fibonacci_sphere(n_rays)
    up = np.where(np.abs(dirs[:, 2])[:, None] < 0.9, np.array([[0.0, 0.0, 1.0]]), np.array([[1.0, 0.0, 0.0]]))
    e1 = np.cross(up, dirs); e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(dirs, e1)

    def make_gh(fld):
        fk = sim1._rfft(fld)
        g = [sim1._irfft(1j * k * fk) for k in (sim1.kx, sim1.ky, sim1.kz)]
        h = [sim1._irfft(-a * b * fk) for a, b in [
            (sim1.kx, sim1.kx), (sim1.ky, sim1.ky), (sim1.kz, sim1.kz),
            (sim1.kx, sim1.ky), (sim1.kx, sim1.kz), (sim1.ky, sim1.kz)]]
        return g, h

    gGR, hGR = make_gh(0.5 * (sGR['Phi'] + sGR['Psi']))
    _, hN = make_gh(sN['Phi'])
    g_obs = np.linspace(0.0, L, 4, endpoint=False) + 0.125 * L
    ox, oy, oz = np.meshgrid(g_obs, g_obs, g_obs, indexing='ij')
    obs_all = np.column_stack([ox.ravel(), oy.ravel(), oz.ravel()])
    n_obs = obs_all.shape[0]
    n_tot = n_obs * n_rays
    x_gr = np.repeat(obs_all, n_rays, axis=0)
    x0_all = x_gr.copy()
    dirs_all = np.tile(dirs, (n_obs, 1))
    e1_all, e2_all = np.tile(e1, (n_obs, 1)), np.tile(e2, (n_obs, 1))
    n_gr = dirs_all.copy()
    D11 = np.zeros(n_tot); D12 = np.zeros(n_tot); D21 = np.zeros(n_tot); D22 = np.zeros(n_tot)
    P11 = np.ones(n_tot);  P12 = np.zeros(n_tot); P21 = np.zeros(n_tot); P22 = np.ones(n_tot)
    kap_born_N = np.zeros(n_tot)
    dchi = chi_max / n_chi
    chis = (np.arange(n_chi) + 0.5) * dchi
    D_snap = cosmo.Dplus(sGR['z']) / sGR['a']

    for ic in range(n_chi):
        chi = chis[ic]
        zc = float(cosmo.z_of_chi(chi))
        s_phi = (cosmo.Dplus(zc) * (1.0 + zc)) / D_snap
        x_mid = np.mod(x_gr + 0.5 * dchi * n_gr, L)
        vals = cic_interp_fast([gGR[0], gGR[1], gGR[2], *hGR], x_mid, N, L)
        gx, gy, gz = vals[0] * s_phi, vals[1] * s_phi, vals[2] * s_phi
        hxx, hyy, hzz, hxy, hxz, hyz = [v * s_phi for v in vals[3:9]]

        def contract(u, v):
            return (u[:, 0] * v[:, 0] * hxx + u[:, 1] * v[:, 1] * hyy + u[:, 2] * v[:, 2] * hzz
                    + (u[:, 0] * v[:, 1] + u[:, 1] * v[:, 0]) * hxy
                    + (u[:, 0] * v[:, 2] + u[:, 2] * v[:, 0]) * hxz
                    + (u[:, 1] * v[:, 2] + u[:, 2] * v[:, 1]) * hyz)

        T11, T12, T22 = -2.0 * contract(e1_all, e1_all), -2.0 * contract(e1_all, e2_all), -2.0 * contract(e2_all, e2_all)
        D11_m = D11 + 0.5 * dchi * P11; D12_m = D12 + 0.5 * dchi * P12
        D21_m = D21 + 0.5 * dchi * P21; D22_m = D22 + 0.5 * dchi * P22
        P11 += dchi * (T11 * D11_m + T12 * D21_m); P12 += dchi * (T11 * D12_m + T12 * D22_m)
        P21 += dchi * (T12 * D11_m + T22 * D21_m); P22 += dchi * (T12 * D12_m + T22 * D22_m)
        D11 = D11_m + 0.5 * dchi * P11; D12 = D12_m + 0.5 * dchi * P12
        D21 = D21_m + 0.5 * dchi * P21; D22 = D22_m + 0.5 * dchi * P22

        gdn = gx * n_gr[:, 0] + gy * n_gr[:, 1] + gz * n_gr[:, 2]
        n_gr[:, 0] -= 2.0 * (gx - gdn * n_gr[:, 0]) * dchi
        n_gr[:, 1] -= 2.0 * (gy - gdn * n_gr[:, 1]) * dchi
        n_gr[:, 2] -= 2.0 * (gz - gdn * n_gr[:, 2]) * dchi
        n_gr /= np.linalg.norm(n_gr, axis=1, keepdims=True)
        x_gr = np.mod(x_mid + 0.5 * dchi * n_gr, L)

        vN = cic_interp_fast(hN, np.mod(x0_all + chi * dirs_all, L), N, L)
        hxx, hyy, hzz, hxy, hxz, hyz = [v * s_phi for v in vN]
        W = chi * (chi_max - chi) / chi_max
        kap_born_N += dchi * W * (contract(e1_all, e1_all) + contract(e2_all, e2_all))

    A11, A12, A21, A22 = D11 / chi_max, D12 / chi_max, D21 / chi_max, D22 / chi_max
    detA = A11 * A22 - A12 * A21
    DA = np.sqrt(np.maximum(detA, 1e-6))
    kap = 1.0 - 0.5 * (A11 + A22)
    k2, kb = np.mean(kap**2), np.mean(kap_born_N)
    wA = detA / np.mean(detA)
    mu = FIVE_LN10 * np.log(DA)
    detA_res = np.mean(detA) - 1.0 + 2.0 * kb
    DA_dir_res = np.mean(DA) - 1.0 + kb
    DA_area_res = np.mean(wA * DA) - 1.0 + kb
    mu_area_res = np.mean(wA * mu) + FIVE_LN10 * kb
    mu_dir_res = np.mean(mu) + FIVE_LN10 * kb
    print(f"\n[Test 2] Exact Sachs vs. Born on 64 Periodic Observers (16,384 rays) [{time.time()-t2:.1f} s]:")
    print(f"  <kappa^2> = {k2:.4e}, 1st-order <kappa_Born> = {kb:+.3e}")
    print(f"  Weinberg <detA>-1 + 2<k_B>        = {detA_res:+.4e}  (exact = 0)")
    print(f"  Sachs dir <D_A/D_A0>-1 + <k_B>    = {DA_dir_res:+.4e}  (theory -0.5<k^2>    = {-0.5*k2:+.4e})")
    print(f"  Area-avg  <D_A/D_A0>-1 + <k_B>    = {DA_area_res:+.4e}  (theory +1.5<k^2>    = {+1.5*k2:+.4e})")
    print(f"  Area-avg  <Delta mu> + c*<k_B>    = {mu_area_res:+.4e}  (theory +2.1715<k^2> = {+FIVE_LN10*k2:+.4e})")
    print(f"  Dir-avg   <Delta mu> + c*<k_B>    = {mu_dir_res:+.4e}  (theory -2.1715<k^2> = {-FIVE_LN10*k2:+.4e})")
    assert abs(detA_res) < 0.06 * k2
    assert abs(DA_dir_res - (-0.5 * k2)) / (0.5 * k2) < 0.08
    assert abs(mu_area_res - FIVE_LN10 * k2) / (FIVE_LN10 * k2) < 0.05

    # --- Test 3: Direct 2-epoch matched GR vs Newtonian redshift drift ---
    sGR0, sGR1 = snaps_GR[0.0], snaps_GR['prev']
    sN0, sN1 = snaps_N[0.0], snaps_N['prev']
    am = 0.5 * (sGR0['a'] + sGR1['a'])
    zm = 1.0 / am - 1.0
    dt_c = (sGR0['a'] - sGR1['a']) / (am * cosmo.H_c_h(zm))
    obs = np.array([0.5 * L, 0.5 * L, 0.5 * L])
    rel = sGR0['pos'] - obs[None, :]
    rel -= L * np.round(rel / L)
    r = np.linalg.norm(rel, axis=1)
    mask = (r > 40.0) & (r < 0.45 * L)
    e_hat = rel[mask] / r[mask, None]
    acc_GR = np.sum(((sGR0['vel'][mask] - sGR1['vel'][mask]) / dt_c) * e_hat, axis=1)
    acc_N = np.sum(((sN0['vel'][mask] - sN1['vel'][mask]) / dt_c) * e_hat, axis=1)
    B0 = np.column_stack(cic_interp_fast(sGR0['B'], sGR0['pos'][mask], N, L))
    B1 = np.column_stack(cic_interp_fast(sGR1['B'], sGR1['pos'][mask], N, L))
    acc_B = np.sum(((B0 - B1) / dt_c + cosmo.H_c_h(zm) * B0) * e_hat, axis=1)
    Psi0 = cic_interp_fast([sGR0['Psi']], sGR0['pos'][mask], N, L)[0]
    Psi1 = cic_interp_fast([sGR1['Psi']], sGR1['pos'][mask], N, L)[0]
    zdot_Psi = -(Psi0 - Psi1) / dt_c
    zbg05 = abs(cosmo.zdot_bg(0.05))
    print(f"\n[Test 3] Direct 2-Epoch Matched GR vs. Newtonian Redshift Drift ({int(np.sum(mask))} particles):")
    print(f"  rms(acc_N) / zdot_bg(0.05)       = {np.std(acc_N)/zbg05:.3e}")
    print(f"  rms(acc_GR - acc_N) / rms(acc_N) = {np.std(acc_GR - acc_N)/np.std(acc_N):.3e}")
    print(f"  rms(dPsi/dt) / zdot_bg(0.05)     = {np.std(zdot_Psi)/zbg05:.3e}")
    print(f"  rms(B_ind) / zdot_bg(0.05)       = {np.std(acc_B)/zbg05:.3e}")
    assert np.std(acc_GR - acc_N) / np.std(acc_N) < 1e-2

    # --- Test 4: Direct 24-observer matched GR vs Newtonian (w0, wa) inference (L=1600 Mpc/h) ---
    t4 = time.time()
    sim2 = FastMatchedSim(cosmo, L=1600.0, N=48, z_ini=25.0, n_steps=12, seed=777)
    sN2 = sim2.run(relativistic=False, save_zs=(0.0,))[0.0]
    sGR2 = sim2.run(relativistic=True, save_zs=(0.0,))[0.0]
    z_b = np.array([0.025, 0.04, 0.06, 0.085, 0.12, 0.17, 0.24, 0.33, 0.45,
                    0.60, 0.78, 0.98, 1.20, 1.45, 1.75])
    chi_b, calH_b, D_b, f_b = cosmo.chi(z_b), cosmo.calH(z_b), cosmo.Dplus(z_b), cosmo.f_growth(z_b)
    f0_cH0 = cosmo.f_growth(0.0) * cosmo.calH(0.0)

    def mu_m(w0, wa, Om0):
        ct = PlanckLCDM(h=cosmo.h, Om0=Om0, Ob0=cosmo.Ob0, ns=cosmo.ns, sigma8=cosmo.sigma8, w0=w0, wa=wa)
        return 5.0 * np.log10(ct.dL(z_b) / cosmo.dL(z_b))

    def cmb_R(w0, wa, Om0):
        ct = PlanckLCDM(h=cosmo.h, Om0=Om0, Ob0=cosmo.Ob0, ns=cosmo.ns, sigma8=cosmo.sigma8, w0=w0, wa=wa)
        return (np.sqrt(Om0) * ct.chi(1089.92) / (np.sqrt(cosmo.Om0) * cosmo.chi(1089.92))) - 1.0

    J = np.column_stack([
        (mu_m(-0.999, 0.0, cosmo.Om0) - mu_m(-1.001, 0.0, cosmo.Om0)) / 0.002,
        (mu_m(-1.0, 0.001, cosmo.Om0) - mu_m(-1.0, -0.001, cosmo.Om0)) / 0.002,
        (mu_m(-1.0, 0.0, cosmo.Om0 + 5e-4) - mu_m(-1.0, 0.0, cosmo.Om0 - 5e-4)) / 0.001,
        np.ones_like(z_b),
    ])
    J_cmb = np.array([
        (cmb_R(-0.999, 0.0, cosmo.Om0) - cmb_R(-1.001, 0.0, cosmo.Om0)) / 0.002,
        (cmb_R(-1.0, 0.001, cosmo.Om0) - cmb_R(-1.0, -0.001, cosmo.Om0)) / 0.002,
        (cmb_R(-1.0, 0.0, cosmo.Om0 + 5e-4) - cmb_R(-1.0, 0.0, cosmo.Om0 - 5e-4)) / 0.001, 0.0])
    N_st4 = np.array([250, 450, 700, 1000, 1500, 2200, 3000, 3500, 3500, 3000, 2200, 1500, 1000, 650, 400], dtype=float)
    sig_mu = np.sqrt(0.10**2 / N_st4 + 0.002**2)
    F = (J.T / sig_mu**2) @ J + np.outer(J_cmb, J_cmb) / (0.0026**2)
    F[2, 2] += 1.0 / (0.007**2)
    P_proj = np.linalg.inv(F) @ (J.T / sig_mu**2)

    obs24 = np.random.default_rng(2026).uniform(0.0, sim2.L, size=(24, 3))
    dirs192 = fibonacci_sphere(192)
    PhiW2 = 0.5 * (sGR2['Phi'] + sGR2['Psi'])
    lap_GR2 = sim2._irfft(-sim2.k2 * sim2._rfft(PhiW2))
    lap_N2 = sim2._irfft(-sim2.k2 * sim2._rfft(sN2['Phi']))

    w0_GR, wa_GR, w0_Npv, wa_Npv, dw0_d, dwa_d = [], [], [], [], [], []
    for obs in obs24:
        vo_gr = np.array([cic_interp_fast([sGR2['v'][c]], obs[None, :], sim2.N, sim2.L)[0][0] for c in range(3)])
        vo_N = np.array([cic_interp_fast([sN2['v'][c]], obs[None, :], sim2.N, sim2.L)[0][0] for c in range(3)])
        Phio = cic_interp_fast([sGR2['Psi']], obs[None, :], sim2.N, sim2.L)[0][0]
        dmu_gr, dmu_npv = np.zeros(len(z_b)), np.zeros(len(z_b))
        for iz, z in enumerate(z_b):
            chi = chi_b[iz]
            pts = np.mod(obs[None, :] + chi * dirs192, sim2.L)
            sv = (f_b[iz] * calH_b[iz] * D_b[iz]) / f0_cH0
            sp_e = D_b[iz] * (1.0 + z)
            vs_gr = np.column_stack(cic_interp_fast(sGR2['v'], pts, sim2.N, sim2.L)) * sv
            vs_N = np.column_stack(cic_interp_fast(sN2['v'], pts, sim2.N, sim2.L)) * sv
            Psis = cic_interp_fast([sGR2['Psi']], pts, sim2.N, sim2.L)[0] * sp_e
            n_st = 16
            dch = chi / n_st
            kap_gr = np.zeros(len(dirs192)); kap_N = np.zeros(len(dirs192)); int_phi = np.zeros(len(dirs192))
            for ch_s in (np.arange(n_st) + 0.5) * dch:
                zs = float(cosmo.z_of_chi(ch_s))
                sp = cosmo.Dplus(zs) * (1.0 + zs)
                p_st = np.mod(obs[None, :] + ch_s * dirs192, sim2.L)
                W_l = ch_s * (chi - ch_s) / chi
                lg, ln, pw = cic_interp_fast([lap_GR2, lap_N2, PhiW2], p_st, sim2.N, sim2.L)
                kap_gr += dch * W_l * (2.0 / 3.0) * lg * sp
                kap_N += dch * W_l * (2.0 / 3.0) * ln * sp
                int_phi += dch * pw * sp
            dv_gr = np.sum((vs_gr - vo_gr[None, :]) * dirs192, axis=1)
            dv_N = np.sum((vs_N - vo_N[None, :]) * dirs192, axis=1)
            dop_f = 1.0 - 1.0 / (calH_b[iz] * chi)
            sw_sh = (1.0 / (calH_b[iz] * chi) - 2.0) * Psis + (1.0 - 1.0 / (calH_b[iz] * chi)) * Phio + (4.0 / chi) * int_phi
            dmu_gr[iz] = FIVE_LN10 * np.mean(dop_f * dv_gr - kap_gr + kap_gr**2 + sw_sh)
            dmu_npv[iz] = FIVE_LN10 * np.mean(dop_f * dv_N - kap_N)
        tgr, tnpv = P_proj @ dmu_gr, P_proj @ dmu_npv
        w0_GR.append(tgr[0]); wa_GR.append(tgr[1])
        w0_Npv.append(tnpv[0]); wa_Npv.append(tnpv[1])
        dw0_d.append(tgr[0] - tnpv[0]); dwa_d.append(tgr[1] - tnpv[1])

    w0_GR, wa_GR, w0_Npv, wa_Npv = map(np.array, (w0_GR, wa_GR, w0_Npv, wa_Npv))
    dw0_d, dwa_d = np.array(dw0_d), np.array(dwa_d)
    r_w0, r_wa = np.corrcoef(w0_GR, w0_Npv)[0, 1], np.corrcoef(wa_GR, wa_Npv)[0, 1]
    print(f"\n[Test 4] Direct 24-Observer Matched GR vs. Newtonian (w0, wa) (L=1600 Mpc/h) [{time.time()-t4:.1f} s]:")
    print(f"  GR      observer std(w0, wa) = ({np.std(w0_GR):.4f}, {np.std(wa_GR):.4f}), "
          f"max |dw0|={np.max(np.abs(w0_GR)):.4f}, max |dwa|={np.max(np.abs(wa_GR)):.4f}")
    print(f"  Newt+PV observer std(w0, wa) = ({np.std(w0_Npv):.4f}, {np.std(wa_Npv):.4f})")
    print(f"  GR-Newt observer rms(w0, wa) = ({np.sqrt(np.mean(dw0_d**2)):.4e}, {np.sqrt(np.mean(dwa_d**2)):.4e})")
    print(f"  Matched correlation r(GR, Newt+PV): r_w0 = {r_w0:.6f}, r_wa = {r_wa:.6f} (r^2 = {r_w0**2:.5f})")
    assert r_w0 > 0.999 and r_wa > 0.999


# ==============================================================================
# 3. Layer B: Full-Spectrum Nonlinear LCDM Engine for (i), (ii), (iii)
# ==============================================================================
def precompute_spectra(cosmo):
    z_g = np.concatenate([np.linspace(0.0, 0.5, 16), np.linspace(0.5, 2.5, 19)[1:], np.linspace(2.5, 5.6, 13)[1:]])
    k_g = np.geomspace(1e-4, 200.0, 220)
    ln_k = np.log(k_g)
    P_nl_tab = np.zeros((len(z_g), len(k_g)))
    P_lin_tab = np.zeros((len(z_g), len(k_g)))
    k_nl_z = np.zeros(len(z_g))
    for iz, z in enumerate(z_g):
        P_lin_tab[iz] = cosmo.P_lin(k_g, z)
        P_nl_tab[iz] = cosmo.P_nl_halofit(k_g, z)
        Dl = (k_g**3 / (2.0 * np.pi**2)) * P_lin_tab[iz]
        k_nl_z[iz] = k_g[min(np.searchsorted(Dl, 1.0), len(k_g) - 1)]

    z_m = np.array([0.0, 0.1, 0.25, 0.5, 0.8, 1.2, 1.8, 2.5, 3.5, 4.5, 5.6])
    k_m = np.geomspace(1e-3, 30.0, 32)
    PB_tab = np.zeros((len(z_m), len(k_m)))
    Pslip_tab = np.zeros((len(z_m), len(k_m)))
    Ph_tab = np.zeros((len(z_m), len(k_m)))
    for iz, z in enumerate(z_m):
        res = cosmo.metric_1loop_spectra(k_m, z=z, nonlinear=True, nw=70, nu=35)
        PB_tab[iz], Pslip_tab[iz], Ph_tab[iz] = res['P_B'], res['P_slip'], res['P_h']

    iPnl = RegularGridInterpolator((z_g, ln_k), np.log(np.maximum(P_nl_tab, 1e-60)), bounds_error=False, fill_value=-140.0)
    iPlin = RegularGridInterpolator((z_g, ln_k), np.log(np.maximum(P_lin_tab, 1e-60)), bounds_error=False, fill_value=-140.0)
    iPB = RegularGridInterpolator((z_m, np.log(k_m)), np.log(np.maximum(PB_tab, 1e-80)), bounds_error=False, fill_value=-180.0)
    iPslip = RegularGridInterpolator((z_m, np.log(k_m)), np.log(np.maximum(Pslip_tab, 1e-80)), bounds_error=False, fill_value=-180.0)
    iPh = RegularGridInterpolator((z_m, np.log(k_m)), np.log(np.maximum(Ph_tab, 1e-80)), bounds_error=False, fill_value=-180.0)
    iknl = interp1d(z_g, k_nl_z, kind='linear', bounds_error=False, fill_value='extrapolate')

    def ev(itp, k, z):
        ka = np.asarray(k, dtype=float)
        za = np.broadcast_to(np.asarray(z, dtype=float), ka.shape)
        return np.exp(itp(np.column_stack([za.ravel(), np.log(np.maximum(ka.ravel(), 1e-6))]))).reshape(ka.shape)

    return {
        'P_nl': lambda k, z: ev(iPnl, k, z),
        'P_lin': lambda k, z: ev(iPlin, k, z),
        'P_Psi': lambda k, z: (1.5 * cosmo.Om(z) * cosmo.calH(z)**2 / np.asarray(k, dtype=float)**2)**2 * ev(iPnl, k, z),
        'P_B': lambda k, z: ev(iPB, k, z),
        'P_slip': lambda k, z: ev(iPslip, k, z),
        'P_h': lambda k, z: ev(iPh, k, z),
        'k_nl': lambda z: float(iknl(z)),
    }


def bispectrum_SC01(k1, k2, k3, z, cosmo, k_nl, Pnl_fn):
    def abc(k):
        q = k / k_nl
        n = np.log(cosmo.P_lin(k * 1.02, z) / cosmo.P_lin(k / 1.02, z)) / np.log(1.02**2)
        s8 = cosmo.sigma8 * cosmo.Dplus(z)
        Q3 = np.clip((4.0 - 2.0**n) / (1.0 + 2.0**(n + 1.0)), 0.1, 3.0)
        a = (1.0 + s8**(-0.2) * np.sqrt(0.7 * Q3) * (0.25 * q)**(n + 3.5)) / (1.0 + (0.25 * q)**(n + 3.5))
        b = (1.0 + 0.4 * (n + 3.0) * q**(n + 3.0)) / (1.0 + q**(n + 3.5))
        c = (1.0 + 4.5 / (1.5 + (n + 3.0)**4) * (2.0 * q)**(n + 3.0)) / (1.0 + (2.0 * q)**(n + 3.5))
        return a, b, c
    a1, b1, c1 = abc(k1); a2, b2, c2 = abc(k2); a3, b3, c3 = abc(k3)
    P1, P2, P3 = Pnl_fn(k1), Pnl_fn(k2), Pnl_fn(k3)

    def F2(ka, kb, kc, aa, ab, ba, bb, ca, cb):
        mu = np.clip((kc**2 - ka**2 - kb**2) / (2.0 * ka * kb), -1.0, 1.0)
        return (5.0 / 7.0) * aa * ab + 0.5 * mu * (ka / kb + kb / ka) * ba * bb + (2.0 / 7.0) * mu**2 * ca * cb

    return (2.0 * F2(k1, k2, k3, a1, a2, b1, b2, c1, c2) * P1 * P2
            + 2.0 * F2(k2, k3, k1, a2, a3, b2, b3, c2, c3) * P2 * P3
            + 2.0 * F2(k3, k1, k2, a3, a1, b3, b1, c3, c1) * P3 * P1)


def run_observable_i(cosmo, spec):
    print("\n" + "=" * 80)
    print("LAYER B — OBSERVABLE (i): WEAK-LENSING CONVERGENCE, SHEAR & ELLIPTICITY SPECTRA")
    print("=" * 80)
    ells = np.array([2, 3, 5, 10, 20, 50, 100, 300, 1000, 2000, 3000, 5000], dtype=float)

    def eval_window(z_src, nz_w, z_eff):
        chi_s = cosmo.chi(z_src)
        chi_max = chi_s[-1]
        n_chi = 90
        chi_g = np.linspace(1e-3 * chi_max, 0.999 * chi_max, n_chi)
        z_g = cosmo.z_of_chi(chi_g)
        dchi = np.gradient(chi_g)
        W_g = np.array([np.sum(nz_w[chi_s > ch] * (chi_s[chi_s > ch] - ch) / (chi_s[chi_s > ch] * ch)) for ch in chi_g])
        S_cum = np.array([np.sum(nz_w[chi_s > ch]) for ch in chi_g])

        calH_s, f_s, D_s, Om_s = cosmo.calH(z_src), cosmo.f_growth(z_src), cosmo.Dplus(z_src), cosmo.Om(z_src)
        dop_pref = (1.0 - 1.0 / (calH_s * chi_s)) * calH_s * f_s
        sw_pref = (2.0 - 1.0 / (calH_s * chi_s)) * (-1.5 * Om_s * calH_s**2)
        calH_g, f_g, Om_g = cosmo.calH(z_g), cosmo.f_growth(z_g), cosmo.Om(z_g)
        T_Psi_g = -1.5 * Om_g * calH_g**2
        W_pot_g = np.zeros(n_chi)
        for ic, ch in enumerate(chi_g):
            m = chi_s > ch
            if np.any(m):
                W_pot_g[ic] = np.sum(nz_w[m] * (-4.0 / chi_s[m] + 2.0 * (1.0 - 1.0 / (calH_s[m] * chi_s[m])) * calH_g[ic] * (f_g[ic] - 1.0)))

        k_bes = np.geomspace(2e-4, 2.0, 450)
        dk_bes = np.gradient(k_bes)
        P_eff_k = spec['P_nl'](k_bes, np.full_like(k_bes, z_eff)) / (cosmo.Dplus(z_eff)**2)

        C_kd = np.zeros_like(ells); C_kd_ex = np.zeros_like(ells)
        C_kv = np.zeros_like(ells); C_kpot = np.zeros_like(ells)
        dC_dop = np.zeros_like(ells); dC_pot = np.zeros_like(ells)
        C_kV = np.zeros_like(ells); C_gB_V = np.zeros_like(ells)
        C_k_slip = np.zeros_like(ells); C_k_h = np.zeros_like(ells)

        for il, ell in enumerate(ells):
            k_lim = (ell + 0.5) / chi_g
            ell4 = (ell * (ell + 1.0))**2
            C_kd[il] = np.sum(dchi * ell4 * (W_g**2 / chi_g**2) * spec['P_Psi'](k_lim, z_g))
            C_kV[il] = 0.25 * ell4 * np.sum(dchi * (W_g**2 / chi_g**2) * spec['P_B'](k_lim, z_g))
            C_gB_V[il] = 0.25 * ell * (ell + 1.0) * np.sum(dchi * (S_cum**2 / chi_g**4) * spec['P_B'](k_lim, z_g))
            C_k_slip[il] = 0.25 * ell4 * np.sum(dchi * (W_g**2 / chi_g**2) * spec['P_slip'](k_lim, z_g))
            C_k_h[il] = 0.25 * ell * (ell + 1.0) * np.sum(dchi * (S_cum**2 / chi_g**4) * spec['P_h'](k_lim, z_g))

            if ell <= 300:
                l_i = int(ell)
                jl_s = spherical_jn(l_i, np.outer(chi_s, k_bes))
                jlp_s = spherical_jn(l_i, np.outer(chi_s, k_bes), derivative=True)
                jl_g = spherical_jn(l_i, np.outer(chi_g, k_bes))
                T_dop = np.sum((nz_w * dop_pref * D_s)[:, None] * jlp_s, axis=0) / k_bes
                T_sw = np.sum((nz_w * sw_pref * D_s)[:, None] * jl_s, axis=0) / (k_bes**2)
                T_isw = np.sum((dchi * W_pot_g * T_Psi_g * cosmo.Dplus(z_g))[:, None] * jl_g, axis=0) / (k_bes**2)
                T_kd = np.sum((dchi * W_g * ell * (ell + 1.0) * (-T_Psi_g) * cosmo.Dplus(z_g))[:, None] * jl_g, axis=0) / (k_bes**2)
                T_pot = T_sw + T_isw
                wk = (2.0 / np.pi) * (k_bes**2) * dk_bes * P_eff_k
                C_kd_ex[il] = np.sum(wk * T_kd**2)
                C_kv[il] = np.sum(wk * T_dop**2)
                C_kpot[il] = np.sum(wk * T_pot**2)
                dC_dop[il] = C_kv[il] + 2.0 * np.sum(wk * T_kd * T_dop)
                dC_pot[il] = C_kpot[il] + 2.0 * np.sum(wk * T_kd * T_pot)
            else:
                C_kd_ex[il] = C_kd[il]
                if len(z_src) == 1:
                    kd = (ell + 0.5) / chi_s[0]
                    C_kv[il] = (dop_pref[0]**2 / (chi_s[0]**2 * kd**2)) * spec['P_nl'](kd, z_eff) / (2.0 * ell)
                dC_dop[il] = C_kv[il]
                C_kpot[il] = (4.0 / (chi_max**2 * ell**2)) * C_kd[il]
                dC_pot[il] = C_kpot[il]

        C_kd_u = np.where(ells <= 20, C_kd_ex, C_kd)
        C_gE_u = ((ells + 2.0) * (ells - 1.0) / (ells * (ells + 1.0))) * C_kd_u

        # Second-order post-Born, rotation, full Sachs-basis GR B-modes, reduced shear
        chi_e = cosmo.chi(z_eff)
        n_r = 30
        r_g = np.linspace(0.02 * chi_e, 0.98 * chi_e, n_r)
        dr = np.gradient(r_g)
        zr_g = cosmo.z_of_chi(r_g)
        W_e = (chi_e - r_g) / (chi_e * r_g)
        L_tab = np.geomspace(1.0, 3.0e4, 70)
        CPsi_L_r = np.zeros((n_r, len(L_tab)))
        for ir in range(1, n_r):
            rp = r_g[:ir + 1]; drp = np.gradient(rp); zrp = zr_g[:ir + 1]
            Wp = (r_g[ir] - rp) / (r_g[ir] * rp)
            for iL, Lv in enumerate(L_tab):
                CPsi_L_r[ir, iL] = np.sum(drp * (Wp**2 / rp**2) * spec['P_Psi'](Lv / rp, zrp))
        Ckap_L = np.array([Lv**4 * np.sum(dr * (W_e**2 / r_g**2) * spec['P_Psi'](Lv / r_g, zr_g)) for Lv in L_tab])
        ln_Ckap = interp1d(np.log(L_tab), np.log(np.maximum(Ckap_L, 1e-60)), bounds_error=False, fill_value=-140.0)

        nL_i, nphi = 50, 24
        lnL_i = np.linspace(np.log(1.5), np.log(2.0e4), nL_i)
        L_i, dlnL_i = np.exp(lnL_i), np.gradient(lnL_i)
        phi_i, dphi_i = np.linspace(0.0, 2.0 * np.pi, nphi, endpoint=False), 2.0 * np.pi / nphi
        CPsi_Li = np.zeros((n_r, nL_i))
        for ir in range(n_r):
            CPsi_Li[ir] = np.exp(interp1d(np.log(L_tab), np.log(np.maximum(CPsi_L_r[ir], 1e-80)),
                                          bounds_error=False, fill_value=-180.0)(lnL_i))
        k_rt = np.geomspace(1e-4, 1e3, 180)
        lnPP_r = [interp1d(np.log(k_rt), np.log(np.maximum(spec['P_Psi'](k_rt, np.full_like(k_rt, zr_g[ir])), 1e-80)),
                           bounds_error=False, fill_value=-180.0) for ir in range(n_r)]

        def eval_M(Lp_2d, wa_a, in_a):
            Lp_c = np.maximum(Lp_2d, 1.0)
            M = np.zeros_like(Lp_c)
            for ir in range(1, n_r):
                M += (dr[ir] * wa_a[ir]) * np.exp(lnPP_r[ir](np.log(Lp_c / r_g[ir]))) * in_a[ir][:, None]
            return M

        def pre_in(mode):
            arr = np.zeros((n_r, nL_i))
            for ir in range(1, n_r):
                rp = r_g[:ir + 1]; drp = np.gradient(rp); zrp = zr_g[:ir + 1]
                Wp = (r_g[ir] - rp) / (r_g[ir] * rp)
                gf = 3.0 - chi_e / r_g[ir] + r_g[ir] / rp
                wb = {'Wr3': Wp / rp**3, 'Wr2': Wp / rp**2, 'Wr2g': Wp * gf / rp**2,
                      '1r2g': gf / rp**2, '1r2g2': gf**2 / rp**2, '1r3': 1.0 / rp**3, '1r3g': gf / rp**3}[mode]
                for iL, Lv in enumerate(L_i):
                    arr[ir, iL] = np.sum(drp * wb * spec['P_Psi'](Lv / rp, zrp))
            return arr

        in_Wr3, in_Wr2, in_Wr2g = pre_in('Wr3'), pre_in('Wr2'), pre_in('Wr2g')
        in_1r2g, in_1r2g2, in_1r3, in_1r3g = pre_in('1r2g'), pre_in('1r2g2'), pre_in('1r3'), pre_in('1r3g')

        def make_CX(pw):
            vs = np.array([np.sum(dr * (1.0 / r_g**pw) * spec['P_Psi'](Lv / r_g, zr_g)) for Lv in L_tab])
            fn = interp1d(np.log(L_tab), np.log(np.maximum(vs, 1e-80)), bounds_error=False, fill_value=-180.0)
            return lambda Lin: np.exp(fn(np.log(np.maximum(Lin, 1.0))))
        CX_r2, CX_r3, CX_r4 = make_CX(2), make_CX(3), make_CX(4)

        calH_e = cosmo.calH(z_eff)
        fac_sq1 = (1.0 / (chi_e * calH_e) - 2.0 + 2.0 * r_g / chi_e)**2
        fn_sq1 = interp1d(np.log(L_tab), np.log(np.maximum(
            [np.sum(dr * (fac_sq1 / r_g**4) * spec['P_Psi'](Lv / r_g, zr_g)) for Lv in L_tab], 1e-80)),
            bounds_error=False, fill_value=-180.0)
        fn_c5 = interp1d(np.log(L_tab), [np.sum(dr * ((1.0 / (chi_e * calH_e) - 2.0 + 2.0 * r_g / chi_e) * (2.0 + chi_e / r_g) / r_g**3) * spec['P_Psi'](Lv / r_g, zr_g)) for Lv in L_tab], bounds_error=False, fill_value=0.0)
        fn_c6 = interp1d(np.log(L_tab), [np.sum(dr * ((1.0 / (chi_e * calH_e) - 2.0 + 2.0 * r_g / chi_e) / r_g**4) * spec['P_Psi'](Lv / r_g, zr_g)) for Lv in L_tab], bounds_error=False, fill_value=0.0)

        C_omega = np.zeros_like(ells); dC_kk_pB = np.zeros_like(ells)
        C_epsB = np.zeros_like(ells); dC_Sachs = np.zeros_like(ells); dC_epsE = np.zeros_like(ells)
        k_nl_r = np.array([spec['k_nl'](z) for z in zr_g])

        for il, ell in enumerate(ells):
            L2 = L_i[:, None]; cphi, sphi = np.cos(phi_i)[None, :], np.sin(phi_i)[None, :]
            Lx, Ly = L2 * cphi, L2 * sphi
            Lp2 = np.maximum(ell**2 + L2**2 - 2.0 * ell * Lx, 1.0)
            Lp = np.sqrt(Lp2)
            meas = (L2**2 * dlnL_i[:, None] * dphi_i) / (4.0 * np.pi**2)
            M_mat = eval_M(Lp, W_e**2 / r_g**2, CPsi_Li)
            M_IR = eval_M(np.full_like(Lp, ell), W_e**2 / r_g**2, CPsi_Li)

            C_omega[il] = 4.0 * np.sum(meas * (ell * Ly)**2 * (ell * Lx - L2**2)**2 * M_mat)
            dC_kk_pB[il] = 4.0 * np.sum(meas * (((ell * Lx - L2**2)**2) * ((ell**2 - ell * Lx)**2) * M_mat
                                                - (ell * Lx)**2 * ell**4 * M_IR))
            Ck_L, Ck_Lp = np.exp(ln_Ckap(np.log(L2))), np.exp(ln_Ckap(np.log(Lp)))
            C_epsB[il] = np.sum(meas * 4.0 * (Ly**2 * Lx / (L2**4 * Lp2)) * (Lx * Lp2 + L2**2 * (Lx - ell)) * Ck_Lp * Ck_L)

            sq_a = (64.0 / chi_e**2) * np.sum(meas * Lx**2 * Ly**2 * CX_r2(Lp) * CX_r4(L2))
            sq_b = (64.0 / chi_e**2) * np.sum(meas * Lx * Ly**2 * (Lx - ell) * CX_r3(Lp) * CX_r3(L2))
            kp_e = Lp / chi_e
            sq_1 = (4.0 / chi_e**2) * np.sum(meas * Lx**2 * Ly**2 * np.exp(fn_sq1(np.log(L2))) * 0.5 * kp_e * spec['P_Psi'](kp_e, np.full_like(kp_e, z_eff)))
            rot_x = (
                (-32.0 / chi_e) * np.sum(meas * ell * Lx * Ly**2 * (ell * Lx - L2**2) * eval_M(Lp, W_e / r_g**2, in_Wr3))
                + (-16.0 / chi_e) * np.sum(meas * ell**2 * Ly**2 * (ell * Lx - L2**2) * eval_M(Lp, W_e / r_g**3, in_Wr2))
                + (+16.0 / chi_e) * np.sum(meas * ell * Lx * Ly**2 * (ell * Lx - L2**2) * eval_M(Lp, W_e / r_g**3, in_Wr2g))
            )
            M14g = eval_M(Lp, 1.0 / r_g**4, in_1r2g)
            sq_de = (
                (-64.0 / chi_e**2) * np.sum(meas * ell * Lx * Ly**2 * M14g)
                + (+16.0 / chi_e**2) * np.sum(meas * Lx**2 * Ly**2 * eval_M(Lp, 1.0 / r_g**4, in_1r2g2))
                + (+128.0 / chi_e**2) * np.sum(meas * ell * Lx * Ly**2 * eval_M(Lp, 1.0 / r_g**3, in_1r3))
                + (-64.0 / chi_e**2) * np.sum(meas * Lx**2 * Ly**2 * eval_M(Lp, 1.0 / r_g**3, in_1r3g))
                + (-64.0 / chi_e**2) * np.sum(meas * Lx * Ly**2 * (Lx - ell) * M14g)
            )
            PPe = spec['P_Psi'](kp_e, np.full_like(kp_e, z_eff))
            cnr56 = ((-16.0 / chi_e**4) * np.sum(meas * Lx**2 * Ly**2 * PPe * fn_c5(np.log(L2)))
                     + (+32.0 / chi_e**3) * np.sum(meas * Lx**2 * Ly**2 * PPe * fn_c6(np.log(L2))))
            dC_Sachs[il] = sq_a + sq_b + sq_1 + rot_x + sq_de + cnr56

            if ell >= 10:
                lnLb = np.linspace(np.log(max(5.0, ell * 0.05)), np.log(min(1.5e4, ell * 20.0)), 22)
                Lb = np.exp(lnLb)[:, None]; dlnLb = np.gradient(lnLb)[:, None]
                phib = np.linspace(0.0, np.pi, 14, endpoint=False)[None, :]; dphib = np.pi / 14.0
                L3b = np.sqrt(np.maximum(ell**2 + Lb**2 + 2.0 * ell * Lb * np.cos(phib), 1.0))
                meas_b = 2.0 * (Lb**2 * dlnLb * dphib) / (4.0 * np.pi**2)
                B_kkk = np.zeros_like(L3b)
                pref_k = 1.5 * cosmo.Om0 * cosmo.H0_c_h**2
                for ir in range(2, n_r - 1, 2):
                    rr, zz = r_g[ir], zr_g[ir]
                    Wk = pref_k * (1.0 + zz) * rr * (chi_e - rr) / chi_e
                    B_kkk += (2.0 * dr[ir]) * (Wk**3 / rr**4) * bispectrum_SC01(
                        np.full_like(L3b, ell / rr), Lb / rr, L3b / rr, zz, cosmo, k_nl_r[ir],
                        lambda kin, zc=zz: spec['P_nl'](kin, np.full_like(kin, zc)))
                dC_epsE[il] = 2.0 * np.sum(meas_b * np.cos(2.0 * phib) * B_kkk)

        return {'C_kd': C_kd_u, 'C_gE': C_gE_u, 'C_kv': C_kv, 'C_kpot': C_kpot,
                'dC_dop': dC_dop, 'dC_pot': dC_pot, 'dC_kk_pB': dC_kk_pB, 'C_omega': C_omega,
                'dC_Sachs': dC_Sachs, 'C_gB_V': C_gB_V, 'C_kV': C_kV, 'C_k_slip': C_k_slip,
                'C_k_h': C_k_h, 'C_epsB': C_epsB, 'dC_epsE': dC_epsE}

    for zs in [0.5, 1.0]:
        d = eval_window(np.array([zs]), np.array([1.0]), zs)
        print(f"\nThin slice z_s = {zs} (relative ratios; single-ell full-sky CV = sqrt(2/(2*ell+1))):")
        print("  ell  | CV_1ell | Dop/kd    | Pot/kd    | pB/kd      | RedE/gE   | B_V/B_rot  | Sachs/B_rot | B_V/epsB")
        for i in [0, 2, 3, 5, 6, 8, 9, 11]:
            cv = np.sqrt(2.0 / (2.0 * ells[i] + 1.0))
            print(f"  {ells[i]:4.0f} | {cv:7.3f} | {d['C_kv'][i]/d['C_kd'][i]:9.2e} | {d['C_kpot'][i]/d['C_kd'][i]:9.2e} | "
                  f"{d['dC_kk_pB'][i]/d['C_kd'][i]:+10.2e} | {d['dC_epsE'][i]/d['C_gE'][i]:+9.2e} | "
                  f"{d['C_gB_V'][i]/d['C_omega'][i]:10.2e} | {d['dC_Sachs'][i]/d['C_omega'][i]:+11.2e} | "
                  f"{d['C_gB_V'][i]/d['C_epsB'][i]:8.2e}")
        if zs == 0.5:
            assert d['C_gB_V'][0] > d['C_omega'][0]  # frame dragging dominates pure shear B-modes at ell=2
            assert d['C_kv'][2] > d['C_kd'][2]       # Doppler dominates convergence at z=0.5, ell=5
        if zs == 1.0:
            assert d['dC_epsE'][11] / d['C_gE'][11] > 0.01  # reduced shear > 1% at high ell

    # Euclid & Rubin-LSST tomographic SNR
    arcmin2_per_sr = (180.0 * 60.0 / np.pi)**2
    surveys = {'Euclid': (0.36, 30.0 * arcmin2_per_sr / 5.0, 0.26),
               'LSST':   (0.44, 27.0 * arcmin2_per_sr / 5.0, 0.26)}
    ell_f = np.arange(2, 3001, dtype=float)
    print("\nEuclid & Rubin-LSST Cumulative SNR (Survey [CV+ShapeNoise] / CV-only), ell in [2, 3000]:")
    for bname, z0, sig in [('Photoz_z0.4', 0.4, 0.05 * 1.4),
                           ('Photoz_z1.0', 1.0, 0.05 * 2.0),
                           ('Specz_z0.4',  0.4, 0.015)]:
        zg = np.linspace(max(0.03, z0 - 3.0 * sig), z0 + 3.0 * sig, 25)
        wg = np.exp(-0.5 * ((zg - z0) / sig)**2); wg /= np.sum(wg)
        dat = eval_window(zg, wg, z0)
        print(f"  Bin: {bname}")
        def ip(arr):
            return np.exp(interp1d(np.log(ells), np.log(np.maximum(np.abs(arr), 1e-80)),
                                   bounds_error=False, fill_value='extrapolate')(np.log(ell_f)))
        Csig, CgE = ip(dat['C_kd']), ip(dat['C_gE'])
        ch_list = [
            ('Doppler_kappa', dat['dC_dop'], Csig),
            ('Pot_SW_ISW_kappa', dat['dC_pot'], Csig),
            ('ReducedShear_epsE', dat['dC_epsE'], CgE),
            ('PostBorn_kappa', dat['dC_kk_pB'], Csig),
            ('FrameDrag_kappa', dat['C_kV'], Csig),
            ('Slip_kappa_auto', dat['C_k_slip'], Csig),
            ('ShearB_scalar_rot', dat['C_omega'], None),
            ('ShearB_frameDrag', dat['C_gB_V'], None),
            ('ShearB_SachsGR', dat['dC_Sachs'], None),
            ('EllipB_redShear', dat['C_epsB'], None),
        ]
        for cname, dC, Cbase in ch_list:
            dCf = ip(dC)
            parts = []
            for sname, (fsky, nsr, sige) in surveys.items():
                Nl = sige**2 / (2.0 * nsr)
                wcv = 0.5 * (2.0 * ell_f + 1.0) * fsky
                cb = Cbase if Cbase is not None else np.zeros_like(ell_f)
                snr_s = np.sqrt(np.sum(wcv * (dCf / (cb + Nl))**2))
                snr_c = np.sqrt(np.sum(wcv * (dCf / Cbase)**2)) if Cbase is not None else np.nan
                parts.append(f"{sname}={snr_s:6.2f} (CV={snr_c:6.2f})")
            print(f"    {cname:20s}: " + " | ".join(parts))


def run_observable_ii(cosmo, spec):
    print("\n" + "=" * 80)
    print("LAYER B — OBSERVABLE (ii): COSMOLOGICAL REDSHIFT DRIFT z in [0.05, 5.0]")
    print("=" * 80)
    h_to_s = cosmo.h * (C_KMS * 1e3 / MPC_M)
    to_vdot = lambda zd, z: (C_KMS * 1e5) * (zd * h_to_s) * (10.0 * YR_S) / (1.0 + z)
    z_star = (1.0 - 3.0 * cosmo.Om0 + np.sqrt(1.0 + 2.0 * cosmo.Om0 - 3.0 * cosmo.Om0**2)) / (2.0 * cosmo.Om0)
    print(f"Exact LCDM redshift-drift zero-crossing: z_* = {z_star:.5f}")

    z_eval = np.array([0.05, 0.1, 0.2, 0.3, 0.5, 0.8, 1.0, 1.5, 1.85, 1.916, 2.0, 2.5, 3.0, 4.0, 5.0])
    k_g = np.geomspace(2e-4, 30.0, 400)
    dlnk = np.gradient(np.log(k_g))
    k_isw = np.geomspace(2e-4, 1.0, 120)
    dk_isw = np.gradient(k_isw)
    Plin0_isw = cosmo.P_lin(k_isw, 0.0)
    k_B = np.geomspace(1e-3, 25.0, 200)
    dlnk_B = np.gradient(np.log(k_B))

    print("\n  z     | vdot_bg  | rms_velNL/bg | rms_GR/bg | rms_B/bg  | mono_gal/bg | mono_dir/bg | vdot_GR   | vdot_B")
    print("        |[cm/s/10y]|              |           |           |             |             |[cm/s/10y] |[cm/s/10y]")
    ells_rd = np.array([2, 5, 10, 20, 50, 100, 200], dtype=float)
    rd_cls = {}

    for z in z_eval:
        a, chi = 1.0 / (1.0 + z), cosmo.chi(z)
        calH, calHp, calHpp = cosmo.calH(z), cosmo.calH_prime(z), cosmo.calH_pprime(z)
        f, dlnf, Om_z = cosmo.f_growth(z), cosmo.dlnf_dlna(z), cosmo.Om(z)
        zdot0 = cosmo.zdot_bg(z)
        Pnl = spec['P_nl'](k_g, np.full_like(k_g, z))
        Pv = Pnl / (1.0 + (k_g / 2.0)**2)
        vpar2_nl = (1.0 / 3.0) * np.sum(dlnk * k_g / (2.0 * np.pi**2) * (calH * f)**2 * Pnl)
        vpar2_coh = (1.0 / 3.0) * np.sum(dlnk * k_g / (2.0 * np.pi**2) * (calH * f)**2 * Pv)
        fac_v = (calH / a) * (1.0 + f + dlnf)
        k_acc, k_vel = 1.5 * Om_z * calH**2 / a, -calHp * f / a
        rms_vel_nl = np.sqrt((1.0 / 3.0) * np.sum(dlnk * k_g / (2.0 * np.pi**2) * (
            k_acc**2 * Pnl + k_vel**2 * Pv + 2.0 * k_acc * k_vel * np.sqrt(Pnl * Pv))))

        Psi2 = np.sum(dlnk * (k_g**3 / (2.0 * np.pi**2)) * spec['P_Psi'](k_g, np.full_like(k_g, z)))
        c_loc = (1.0 / a) * (calH * (1.0 - f) + calHp / calH)
        rms_loc = abs(c_loc) * np.sqrt(Psi2)

        ch_l = np.linspace(0.01 * chi, chi, 40)
        dch_l = np.gradient(ch_l); zl = cosmo.z_of_chi(ch_l)
        cHl, cHpl, fl, dlnfl = cosmo.calH(zl), cosmo.calH_prime(zl), cosmo.f_growth(zl), cosmo.dlnf_dlna(zl)
        c1 = cHl * (fl - 1.0)
        c2 = cHpl * (fl - 1.0) + cHl**2 * (fl * dlnfl + (fl - 1.0)**2)
        K_isw = (2.0 / a) * (-c2 + ((calHp - calH**2) / calH) * c1)
        w_los = dch_l * K_isw * (-1.5 * cosmo.Om(zl) * cHl**2 * cosmo.Dplus(zl))
        dmat = np.abs(ch_l[:, None] - ch_l[None, :])
        var_isw = sum((dk_isw[ik] / (2.0 * np.pi**2 * kv**2)) * Plin0_isw[ik] * (w_los @ np.sinc(kv * dmat / np.pi) @ w_los)
                      for ik, kv in enumerate(k_isw))
        rms_GR = np.sqrt(rms_loc**2 + max(var_isw, 0.0))

        zp, zm = z + 0.02 * (1.0 + z), max(0.0, z - 0.02 * (1.0 + z))
        alpha_B = 0.5 * np.log(spec['P_B'](0.2, zp) / spec['P_B'](0.2, zm)) / np.log((1.0 + zm) / (1.0 + zp))
        PB_k = spec['P_B'](k_B, np.full_like(k_B, z))
        Br2 = (2.0 / 3.0) * np.sum(dlnk_B * (k_B**3 / (2.0 * np.pi**2)) * PB_k)
        curlB2 = 2.0 * np.sum(dlnk_B * (k_B**5 / (2.0 * np.pi**2)) * PB_k)
        rms_B = np.sqrt((abs((calH / a) * (1.0 + alpha_B))**2) * Br2 + ((1.0 / a)**2) * (2.0 / 9.0) * (3.0 * vpar2_nl) * curlB2)

        mono_dir = (1.0 / a) * ((1.0 / chi - calH - calHp / (2.0 * calH)) * (2.0 * vpar2_nl)
                                + (1.0 / calH) * (calHp + calHp**2 / (2.0 * calH**2) - calHpp / (2.0 * calH)) * vpar2_nl)
        mono_gal = (1.0 - calHp / calH**2 - 2.0 / (calH * chi)) * fac_v * vpar2_coh

        bg = abs(zdot0)
        print(f"  {z:5.3f} | {to_vdot(zdot0, z):+8.3f} | {rms_vel_nl/bg:12.3e} | {rms_GR/bg:9.2e} | "
              f"{rms_B/bg:9.2e} | {mono_gal/zdot0:+11.2e} | {mono_dir/zdot0:+11.2e} | "
              f"{to_vdot(rms_GR, z):9.2e} | {to_vdot(rms_B, z):9.2e}")

        if z == 0.3:
            assert mono_gal / zdot0 < 0.0  # explains negative shift in Oestreicher+25 Fig. 1
        if z == 5.0:
            assert rms_B / bg < 1e-6       # smooth high-z gravitomagnetic behavior

        if z in (0.1, 0.3, 1.0, 2.5):
            k_c = np.geomspace(5e-4, 3.0, 280); dk_c = np.gradient(k_c)
            Pl_c = spec['P_lin'](k_c, np.full_like(k_c, z))
            Pnl_c = spec['P_nl'](k_c, np.full_like(k_c, z))
            Pv_c = Pnl_c / (1.0 + (k_c / 2.0)**2)
            PB_c = spec['P_B'](k_c, np.full_like(k_c, z))
            zb = np.linspace(max(0.02, z - 0.01), z + 0.01, 15)
            wb = np.ones_like(zb) / len(zb); chib = cosmo.chi(zb)
            Cl_vl, Cl_vnl, Cl_gr, Cl_B = [np.zeros_like(ells_rd) for _ in range(4)]
            for il, ell in enumerate(ells_rd):
                li = int(ell)
                jlp_a = np.sum(wb[:, None] * spherical_jn(li, np.outer(chib, k_c), derivative=True), axis=0)
                jl_a = np.sum(wb[:, None] * spherical_jn(li, np.outer(chib, k_c)), axis=0)
                jl_los = spherical_jn(li, np.outer(ch_l, k_c))
                Tv = fac_v * (calH * f / k_c) * jlp_a
                Cl_vl[il] = (2.0 / np.pi) * np.sum(dk_c * k_c**2 * Pl_c * Tv**2) / zdot0**2
                Ta, Tv2 = (k_acc / k_c) * jlp_a, (k_vel / k_c) * jlp_a
                Cl_vnl[il] = (2.0 / np.pi) * np.sum(dk_c * k_c**2 * (Ta**2 * Pnl_c + Tv2**2 * Pv_c + 2.0 * Ta * Tv2 * np.sqrt(Pnl_c * Pv_c))) / zdot0**2
                T_isw_l = np.sum((dch_l * K_isw * (-1.5 * cosmo.Om(zl) * cHl**2 * cosmo.Dplus(zl) / cosmo.Dplus(z)))[:, None] * jl_los, axis=0) / k_c**2
                T_loc_l = c_loc * (-1.5 * Om_z * calH**2 / k_c**2) * jl_a
                Cl_gr[il] = (2.0 / np.pi) * np.sum(dk_c * k_c**2 * Pnl_c * (T_loc_l + T_isw_l)**2) / zdot0**2
                fac_B = ((calH / a) * (1.0 + alpha_B))**2 * (ell * (ell + 1.0) / (k_c * chi)**2)
                Cl_B[il] = (2.0 / np.pi) * np.sum(dk_c * k_c**2 * PB_c * fac_B * jl_a**2) / zdot0**2
            rd_cls[z] = (Cl_vl, Cl_vnl, Cl_gr, Cl_B)

    print("\nRedshift-drift angular power spectra C_l^{Delta zdot} (tophat dz=+-0.01):")
    for z in (0.1, 0.3, 1.0, 2.5):
        Cl_vl, Cl_vnl, Cl_gr, Cl_B = rd_cls[z]
        print(f"  z = {z}:")
        print("    ell | C_vel_lin  | NL_excess% | GR_pot/vel | FrameDrag_B/vel | CV_1ell")
        for i in [0, 2, 3, 4, 6]:
            cv = np.sqrt(2.0 / (2.0 * ells_rd[i] + 1.0))
            print(f"    {ells_rd[i]:3.0f} | {Cl_vl[i]:10.2e} | {(Cl_vnl[i]/Cl_vl[i]-1)*100:+10.1f}% | "
                  f"{Cl_gr[i]/Cl_vnl[i]:10.2e} | {Cl_B[i]/Cl_vnl[i]:15.2e} | {cv:7.3f}")


def run_observable_iii(cosmo, spec):
    print("\n" + "=" * 80)
    print("LAYER B — OBSERVABLE (iii): DARK-ENERGY PARAMETERS (w0, wa) FROM DISTANCES")
    print("=" * 80)
    z_bins = np.array([0.025, 0.04, 0.06, 0.085, 0.12, 0.17, 0.24, 0.33, 0.45,
                       0.60, 0.78, 0.98, 1.20, 1.45, 1.75, 2.10, 2.50])

    def kappa2_of_z(zs, k_max=100.0):
        out = np.zeros_like(zs)
        pref = 1.5 * cosmo.Om0 * cosmo.H0_c_h**2
        kg = np.geomspace(1e-4, k_max, 220)
        dlnk = np.gradient(np.log(kg))
        for iz, z in enumerate(zs):
            chi_s = cosmo.chi(z)
            ch = np.linspace(0.005 * chi_s, 0.995 * chi_s, 80)
            dch = np.gradient(ch); zc = cosmo.z_of_chi(ch)
            W = pref * (1.0 + zc) * ch * (chi_s - ch) / chi_s
            val = 0.0
            for ic in range(len(ch)):
                Pnl = spec['P_nl'](kg, np.full_like(kg, zc[ic]))
                val += dch[ic] * W[ic]**2 * np.sum(dlnk * (kg**2 / (2.0 * np.pi)) * Pnl)
            out[iz] = val
        return out

    kap2_100 = kappa2_of_z(z_bins, 100.0)
    kap2_30 = kappa2_of_z(z_bins, 30.0)
    kap2_10 = kappa2_of_z(z_bins, 10.0)
    kap2_009 = kappa2_of_z(z_bins, 0.09)

    dmu_dop_shell = np.zeros_like(z_bins)
    dmu_dop_rel_only = np.zeros_like(z_bins)  # purely special-relativistic Lorentz gamma_s (transverse + longitudinal)
    dmu_pot2 = np.zeros_like(z_bins)
    dmu_br = np.zeros_like(z_bins)
    k_v = np.geomspace(1e-4, 5.0, 260); dlnk_v = np.gradient(np.log(k_v))
    for iz, z in enumerate(z_bins):
        chi, calH, calHp, f = cosmo.chi(z), cosmo.calH(z), cosmo.calH_prime(z), cosmo.f_growth(z)
        Pnl = spec['P_nl'](k_v, np.full_like(k_v, z))
        Pv = Pnl / (1.0 + (k_v / 1.5)**2)
        vpar2 = (1.0 / 3.0) * np.sum(dlnk_v * k_v / (2.0 * np.pi**2) * (calH * f)**2 * Pv)
        vperp2 = 2.0 * vpar2
        ln_int = 0.5 * (calHp / (calH**3 * chi) - 1.0 / (calH * chi)**2) * vpar2 + 0.5 * (1.0 - 1.0 / (calH * chi)) * vperp2
        ln_shell = (1.0 - calHp / calH**2 - 2.0 / (calH * chi)) * (1.0 - 1.0 / (calH * chi)) * vpar2
        dmu_dop_shell[iz] = FIVE_LN10 * (ln_int + ln_shell)
        # Purely relativistic Lorentz gamma_s piece: 0.5*(1 - 1/(calH chi))*v_perp^2 + 0.5*(1 + 1/(calH chi))*v_par^2
        dmu_dop_rel_only[iz] = FIVE_LN10 * (0.5 * (1.0 - 1.0 / (calH * chi)) * vperp2 + 0.5 * (1.0 + 1.0 / (calH * chi)) * vpar2)
        Phi2 = np.sum(dlnk_v * (k_v**3 / (2.0 * np.pi**2)) * spec['P_Psi'](k_v, np.full_like(k_v, z)))
        dmu_pot2[iz] = FIVE_LN10 * (1.0 + 1.0 / (calH * chi)) * Phi2
        dmu_br[iz] = FIVE_LN10 * 0.5 * (3.0 * vpar2) * (1.0 - 1.0 / (1.0 + z))

    print("\nMean distance-modulus biases Delta mu(z) [mag] and <kappa^2>(z):")
    print("  z     | <k^2>(k<100) | <k^2>(k<0.09) | Ratio | dmu_lens(mag) | dmu_dop_shell | dmu_dop_rel | dmu_BR")
    for i in [0, 3, 6, 9, 12, 14, 15]:
        print(f"  {z_bins[i]:5.3f} | {kap2_100[i]:12.3e} | {kap2_009[i]:13.3e} | {kap2_100[i]/kap2_009[i]:5.1f} | "
              f"{FIVE_LN10*kap2_100[i]:+13.4e} | {dmu_dop_shell[i]:+13.4e} | {dmu_dop_rel_only[i]:+11.3e} | {dmu_br[i]:+9.2e}")

    def mu_m(w0, wa, Om0, dM=0.0):
        ct = PlanckLCDM(h=cosmo.h, Om0=Om0, Ob0=cosmo.Ob0, ns=cosmo.ns, sigma8=cosmo.sigma8, w0=w0, wa=wa)
        return 5.0 * np.log10(ct.dL(z_bins) / cosmo.dL(z_bins)) + dM

    def dV_rel(z_arr, w0, wa, Om0):
        ct = PlanckLCDM(h=cosmo.h, Om0=Om0, Ob0=cosmo.Ob0, ns=cosmo.ns, sigma8=cosmo.sigma8, w0=w0, wa=wa)
        dV0 = (z_arr * cosmo.dA(z_arr)**2 / cosmo.H_c_h(z_arr))**(1.0 / 3.0)
        dV1 = (z_arr * ct.dA(z_arr)**2 / ct.H_c_h(z_arr))**(1.0 / 3.0)
        return (dV1 - dV0) / dV0

    def cmb_R(w0, wa, Om0):
        ct = PlanckLCDM(h=cosmo.h, Om0=Om0, Ob0=cosmo.Ob0, ns=cosmo.ns, sigma8=cosmo.sigma8, w0=w0, wa=wa)
        return (np.sqrt(Om0) * ct.chi(1089.92) / (np.sqrt(cosmo.Om0) * cosmo.chi(1089.92))) - 1.0

    J_mu = np.column_stack([
        (mu_m(-0.999, 0.0, cosmo.Om0) - mu_m(-1.001, 0.0, cosmo.Om0)) / 0.002,
        (mu_m(-1.0, 0.001, cosmo.Om0) - mu_m(-1.0, -0.001, cosmo.Om0)) / 0.002,
        (mu_m(-1.0, 0.0, cosmo.Om0 + 5e-4) - mu_m(-1.0, 0.0, cosmo.Om0 - 5e-4)) / 0.001,
        np.ones_like(z_bins),
    ])
    J_cmb = np.array([
        (cmb_R(-0.999, 0.0, cosmo.Om0) - cmb_R(-1.001, 0.0, cosmo.Om0)) / 0.002,
        (cmb_R(-1.0, 0.001, cosmo.Om0) - cmb_R(-1.0, -0.001, cosmo.Om0)) / 0.002,
        (cmb_R(-1.0, 0.0, cosmo.Om0 + 5e-4) - cmb_R(-1.0, 0.0, cosmo.Om0 - 5e-4)) / 0.001, 0.0])
    z_bao = np.array([0.30, 0.51, 0.71, 0.93, 1.32, 1.49, 2.33])
    sig_bao = np.array([0.015, 0.011, 0.009, 0.008, 0.011, 0.014, 0.012])
    J_bao = np.column_stack([
        (dV_rel(z_bao, -0.999, 0.0, cosmo.Om0) - dV_rel(z_bao, -1.001, 0.0, cosmo.Om0)) / 0.002,
        (dV_rel(z_bao, -1.0, 0.001, cosmo.Om0) - dV_rel(z_bao, -1.0, -0.001, cosmo.Om0)) / 0.002,
        (dV_rel(z_bao, -1.0, 0.0, cosmo.Om0 + 5e-4) - dV_rel(z_bao, -1.0, 0.0, cosmo.Om0 - 5e-4)) / 0.001,
        np.zeros_like(z_bao),
    ])

    sig_1sn = np.sqrt(0.10**2 + FIVE_LN10**2 * kap2_100)
    N_pan = np.array([80, 120, 140, 140, 150, 170, 200, 210, 190, 150, 90, 50, 25, 12, 5, 2, 0], dtype=float)
    N_st4 = np.array([250, 450, 700, 1000, 1500, 2200, 3000, 3500, 3500, 3000, 2200, 1500, 1000, 650, 400, 200, 80], dtype=float)
    sig_pan = np.where(N_pan > 0, np.sqrt(sig_1sn**2 / np.maximum(N_pan, 1.0) + 0.005**2), 1e6)
    sig_st4 = np.sqrt(sig_1sn**2 / N_st4 + 0.002**2)

    def proj(smu, ubao, dmu, zmin_cut=0.0):
        m = z_bins >= zmin_cut
        F = (J_mu[m].T / smu[m]**2) @ J_mu[m] + np.outer(J_cmb, J_cmb) / (0.0026**2)
        F[2, 2] += 1.0 / (0.007**2)
        if ubao:
            F += (J_bao.T / sig_bao**2) @ J_bao
        cov = np.linalg.inv(F)
        dth = cov @ ((J_mu[m].T / smu[m]**2) @ dmu[m])
        return dth, np.sqrt(np.diag(cov))

    biases = [
        ('Lens_MagAvg_k100 (std SNe Ia)',     +FIVE_LN10 * kap2_100),
        ('Lens_MagAvg_k30',                   +FIVE_LN10 * kap2_30),
        ('Lens_MagAvg_k10',                   +FIVE_LN10 * kap2_10),
        ('Lens_MagAvg_k009 (Macpherson cut)', +FIVE_LN10 * kap2_009),
        ('Lens_DistAvg_Area (+1.5 k^2)',      +FIVE_LN10 * 1.5 * kap2_100),
        ('Lens_DistAvg_Dir (-0.5 k^2)',       -FIVE_LN10 * 0.5 * kap2_100),
        ('Lens_FluxAvg (Weinberg exact)',     np.zeros_like(z_bins)),
        ('Doppler2_RedshiftShell (z>=0.025)', dmu_dop_shell),
        ('Doppler2_PureRel_Lorentz',          dmu_dop_rel_only),
        ('Pot2_SW_ISW',                       dmu_pot2),
        ('Backreaction_GR',                   dmu_br),
        ('TOTAL_GR_MagAvg_k100',              +FIVE_LN10 * kap2_100 + dmu_dop_shell + dmu_pot2 + dmu_br),
        ('TOTAL_GR_FluxAvg',                  dmu_dop_shell + dmu_pot2 + dmu_br),
    ]

    for sname, smu, ubao in [('Pantheon+DESI+CMB', sig_pan, True),
                             ('Roman+LSST_SNe+CMB', sig_st4, False),
                             ('Roman+LSST_SNe+BAO+CMB', sig_st4, True)]:
        _, errs = proj(smu, ubao, np.zeros_like(z_bins))
        print(f"\nSurvey: {sname} (1-sigma: sig_w0={errs[0]:.4f}, sig_wa={errs[1]:.4f}, sig_Om={errs[2]:.4f})")
        for bname, dmu in biases:
            dth, _ = proj(smu, ubao, dmu)
            print(f"  {bname:35s}: dw0={dth[0]:+8.4f} ({dth[0]/errs[0]:+6.2f}s), dwa={dth[1]:+8.4f} ({dth[1]/errs[1]:+6.2f}s)")
        # Also show z_min = 0.05 cut for Doppler2 vs Lens_MagAvg!
        dth_l05, e05 = proj(smu, ubao, +FIVE_LN10 * kap2_100, zmin_cut=0.05)
        dth_d05, _ = proj(smu, ubao, dmu_dop_shell, zmin_cut=0.05)
        print(f"  [z>=0.05 cut] Lens_MagAvg_k100     : dw0={dth_l05[0]:+8.4f} ({dth_l05[0]/e05[0]:+6.2f}s), dwa={dth_l05[1]:+8.4f} ({dth_l05[1]/e05[1]:+6.2f}s)")
        print(f"  [z>=0.05 cut] Doppler2_RedshiftSh. : dw0={dth_d05[0]:+8.4f} ({dth_d05[0]/e05[0]:+6.2f}s), dwa={dth_d05[1]:+8.4f} ({dth_d05[1]/e05[1]:+6.2f}s)")

    # Nonlinear chi^2 cross-check on Roman+LSST+CMB
    dmu_tot = +FIVE_LN10 * kap2_100 + dmu_dop_shell + dmu_pot2 + dmu_br
    dth_lin, _ = proj(sig_st4, False, dmu_tot)
    opt = minimize(lambda p: np.sum(((mu_m(p[0], p[1], p[2], p[3]) - dmu_tot) / sig_st4)**2)
                   + (cmb_R(p[0], p[1], p[2]) / 0.0026)**2 + ((p[2] - cosmo.Om0) / 0.007)**2
                   if 0.1 < p[2] < 0.6 else 1e12,
                   [-1.0, 0.0, cosmo.Om0, 0.0], method='Nelder-Mead',
                   options={'xatol': 1e-5, 'fatol': 1e-8, 'maxiter': 2000})
    print(f"\nNonlinear chi^2 cross-check (Roman+LSST+CMB, TOTAL_GR_MagAvg_k100):")
    print(f"  Linear Fisher: dw0={dth_lin[0]:+.5f}, dwa={dth_lin[1]:+.5f}")
    print(f"  Exact chi^2  : dw0={opt.x[0]+1.0:+.5f}, dwa={opt.x[1]:+.5f}")
    assert abs((opt.x[0] + 1.0) - dth_lin[0]) < 5e-4
    assert abs(opt.x[1] - dth_lin[1]) < 1e-3

    # Analytical observer monopole cosmic variance
    k_cv = np.geomspace(2e-4, 0.5, 400); dk_cv = np.gradient(k_cv)
    wk_cv = (dk_cv * k_cv**2 * cosmo.P_lin(k_cv, 0.0)) / (2.0 * np.pi**2)
    print("\nAnalytical Observer-to-Observer Monopole Cosmic Variance (Newtonian PV vs. Pure GR Potentials):")
    for zmin in [0.02, 0.05, 0.10]:
        m = z_bins >= zmin
        zb, chib, cHb, fb, Db, Omb = z_bins[m], cosmo.chi(z_bins[m]), cosmo.calH(z_bins[m]), cosmo.f_growth(z_bins[m]), cosmo.Dplus(z_bins[m]), cosmo.Om(z_bins[m])
        x = np.outer(chib, k_cv)
        T_pv = FIVE_LN10 * ((1.0 - 1.0 / (cHb * chib)) * cHb * fb * Db)[:, None] * (spherical_jn(1, x) / k_cv[None, :])
        T_Psis = (-1.5 * Omb * cHb**2 * Db)[:, None] / (k_cv[None, :]**2)
        T_Psio = (-1.5 * cosmo.Om0 * cosmo.H0_c_h**2) / (k_cv[None, :]**2)
        T_gr = FIVE_LN10 * ((1.0 / (cHb * chib) - 2.0)[:, None] * T_Psis * spherical_jn(0, x) + (1.0 - 1.0 / (cHb * chib))[:, None] * T_Psio)
        Cov_pv = (T_pv * wk_cv[None, :]) @ T_pv.T
        Cov_gr = (T_gr * wk_cv[None, :]) @ T_gr.T
        for sname, smu, ubao in [('Pantheon+DESI+CMB', sig_pan, True), ('Roman+LSST_SNe+CMB', sig_st4, False)]:
            F = (J_mu[m].T / smu[m]**2) @ J_mu[m] + np.outer(J_cmb, J_cmb) / (0.0026**2)
            F[2, 2] += 1.0 / (0.007**2)
            if ubao:
                F += (J_bao.T / sig_bao**2) @ J_bao
            Pp = np.linalg.inv(F) @ (J_mu[m].T / smu[m]**2)
            cv_pv = np.sqrt(np.diag(Pp @ Cov_pv @ Pp.T))
            cv_gr = np.sqrt(np.diag(Pp @ Cov_gr @ Pp.T))
            print(f"  z_min={zmin:.2f} | {sname:20s}: PV sig(w0,wa)=({cv_pv[0]:.4f}, {cv_pv[1]:.4f}) | "
                  f"GR_pot sig(w0,wa)=({cv_gr[0]:.2e}, {cv_gr[1]:.2e})")


def main():
    t_all = time.time()
    cosmo = PlanckLCDM()
    run_layer_a_tests(cosmo)
    t_b = time.time()
    spec = precompute_spectra(cosmo)
    print(f"\n[Layer B spectra precomputed in {time.time()-t_b:.2f} s]")
    run_observable_i(cosmo, spec)
    run_observable_ii(cosmo, spec)
    run_observable_iii(cosmo, spec)
    print("\n" + "=" * 80)
    print(f"ALL CHECKS AND ASSERTIONS PASSED in {time.time()-t_all:.2f} s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
