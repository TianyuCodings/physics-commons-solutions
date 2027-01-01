#!/usr/bin/env python3
"""
Standalone Verification Script for PC-005721 (Revision 1):
  "Finite-size and inhomogeneity effects at tilted dipolar superfluid-supersolid boundaries"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: < 180 s (strictly < 5 min) with single-threaded BLAS.

Verifies directly within the 3D 164Dy finite-temperature TeGPE of Kusch, Chomaz, & Kirkby
(arXiv:2610.28621):
  1. Eq. (7) LDA Bogoliubov thermal potential H_T(n) vs arXiv:2610.28621 Fig. 2 & exact
     n -> 0 limit g*zeta(3/2)/lambda_dB^3, plus exact Helmholtz identity df_T/dn = H_T.
  2. Closed-form slab-truncated dipolar Fourier kernel U_dd^slab(k_perp, k_z; Z_c=L_z/2)
     at arbitrary tilt alpha vs direct numerical quadrature (< 1e-12), plus exact alpha=90 deg
     flat-spectrum theorem U_dd^slab(0, k_y, k_z) == -g_dd.
  3. 3D planar bulk phase boundaries & 4th-order Landau theory (no axial ansatz, Nz=64):
       - alpha = 0 deg critical density shift n_crit(T) (c_3 = 0),
       - Large-tilt re-entrant stripe tricriticality alpha_TCP^can, alpha_TCP^GC & exact
         canonical vs grand-canonical ensemble splitting identity c4_can - c4_GC = (1/2) kappa (dmu/dA^2)^2,
       - Density-inversion angle alpha_inv (d a_rot / d n_2D = 0),
       - Resolution of arXiv:2610.28621 Fig. 5 "apparently continuous triangular transitions" (c_3 != 0).
  4. alpha = 90 deg finite-L_x end-charge roton theorem AT ACTUAL ONSET a_spin(L_x):
       - Zero-free-parameter quasi-2D slab wavelength law lambda_st(L_x) = 2*pi/sqrt(C_dd^(2/3)*k_x^(4/3) - k_x^2)
         ~ A_lam * L_x^(2/3) verified across L_x in [12, 1000] um (< 2% at 12 um, < 0.05% at 1000 um),
       - Two-term onset shift a_ph - a_spin(L_x) ~ A_a * L_x^(-4/3) - B_a * L_x^(-2),
       - Even-z onset parity for L_x >= 12 um vs odd-z axial dipole crossover at L_x = 8 um,
       - Pure k_y = 0 bulk phonon collapse at L_x = inf (a_ph = 95.721 a_0).
  5. Weak-trap linear WKB/Airy curvature regime & nonlocal dipolar O(nu_perp^2) crossover:
       - Parameter-free WKB slopes s_WKB^ring(alpha=0) = 0.02028 a_0/Hz (1D radial k-oscillator,
         no factor of 2, m=0 strictly lowest) and s_WKB^1D(alpha=60) = 0.00677 a_0/Hz (s_WKB^2D = 0.01145),
       - Axisymmetric Bessel-DVR Hessian spinodals at alpha=0 deg (nu_perp = 28 -> 3.5 Hz)
         converging linearly to s_WKB^ring, plus direct axial-squeezing + curvature O(nu_perp^2) check,
       - 2D harmonic channel Hessian spinodals at alpha=60 deg (nu_y = 10 -> 1.8 Hz)
         converging linearly to s_WKB^1D.
  6. Bulk negative-line-tension trench theory & 2D flat-bottom box multi-branch reconciliation:
       - >99% verification of analytical c4_can at alpha=60 deg and continuous box onset (zero hysteresis),
       - Bulk alpha=80 deg periodic-cell ladder L_cell in [5, 65] um converging as 1/L_cell to a_trench ~ 98.72 a_0,
       - 2D box L_y = 42 um competing trench branches (1-trench global ground state 98.65 a_0,
         3-trench 98.41 a_0, dense cos(1.35 y) seed 98.09 a_0) with strict high-contrast bracketing,
         plus 1-trench convergence across L_y = 18, 28, 42, 64 um -> 98.73 a_0.
  7. Full 3D trapped TeGPE verification:
       - arXiv:2610.28621 reference surfboard baseline (40,20,150) Hz, N=2e5, T=60 nK & 3D Hessian FD check,
       - alpha=0 deg 3D box rim-nucleation vs soft-wall (p=4) contrast dichotomy,
       - alpha=80 deg 3D flat-bottom box multi-branch reconciliation at calibrated n_2D(0,0)=1040:
         strict high-contrast bracketing (C_core > 0.90 at BOTH endpoints) of BOTH the 1-trench global
         ground state (a_eq = 96.77 a_0) AND 2-trench / 3-stripe branch (a_eq = 96.55 a_0) in 24x24 um,
         plus the 48x24 um 1-trench global ground state (a_eq = 98.38 a_0, confirming 3D L_x convergence).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy import integrate, linalg, optimize, special
from scipy.fft import ifft, rfft, irfft, rfftn, irfftn, fftfreq, rfftfreq
from scipy.special import zeta

# ==============================================================================
# 0. Physical Constants & 164Dy TeGPE Model (arXiv:2610.28621)
# ==============================================================================
HBAR = 1.054571817e-34
KB = 1.380649e-23
A0 = 5.29177210903e-11
AMU = 1.66053906660e-27
M_DY = 163.9291748 * AMU
A_DD_A0 = 131.0
A_DD = A_DD_A0 * A0

NU_Z0 = 150.0
OMEGA_Z0 = 2.0 * np.pi * NU_Z0
E_Z0 = HBAR * OMEGA_Z0
L_Z0 = np.sqrt(HBAR / (M_DY * OMEGA_Z0))
L_Z0_UM = L_Z0 * 1e6

# Calibrated thermal surface parameters for Eqs. (A1)-(A2) of arXiv:2610.28621
_X_A = np.array([
    1.97765015e-01, -1.59523815e-03, -8.77108557e-03,
    3.28835677e-07,  1.02760827e-04,  7.00449381e-05,
])
_P_B = np.array([
    -1.30169304e-02, 7.60804282e-01, 3.75887704e-02,
    -8.02665115e-02, 6.24071186e-03,
])


def ht_exact_integral(n_um3, a_s_a0, T_nK, nu=32, nx=84):
    """3D LDA Bogoliubov thermal potential Eq. (7) of arXiv:2610.28621 (units hbar*omega_z0)."""
    n_arr = np.asarray(n_um3, dtype=float)
    if T_nK <= 0.0:
        return np.zeros_like(n_arr, dtype=float)
    n_m3 = n_arr * 1e18
    a_s = a_s_a0 * A0
    edd = A_DD / a_s
    g = 4.0 * np.pi * HBAR**2 * a_s / M_DY
    kT = KB * (T_nK * 1e-9)
    pref = (1.0 / (4.0 * np.pi**2)) * (2.0 * M_DY * kT / HBAR**2) ** 1.5

    u_nodes, u_weights = np.polynomial.legendre.leggauss(nu)
    u = 0.5 * (u_nodes + 1.0)
    wu = 0.5 * u_weights
    fu = np.maximum(1.0 + edd * (3.0 * u**2 - 1.0), 0.0)

    t_nodes, t_weights = np.polynomial.legendre.leggauss(nx)
    t = 0.5 * (t_nodes + 1.0)
    wt = 0.5 * t_weights
    L = 3.0
    y = L * t / (1.0 - t)
    wy = wt * L / (1.0 - t) ** 2
    x = y**2

    out = np.empty_like(n_m3, dtype=float)
    for idx, nval in np.ndenumerate(n_m3):
        eta = (2.0 * g * nval / kT) * fu[:, None]
        s = np.sqrt(x[None, :] + eta)
        beps = y[None, :] * s
        mask = beps < 700.0
        bose = np.zeros_like(beps)
        bose[mask] = 1.0 / np.expm1(beps[mask])
        integrand = np.where(s > 0.0, 2.0 * (y[None, :] ** 3) / np.where(s > 0.0, s, 1.0) * bose, 0.0)
        int_y = integrand @ wy
        out[idx] = pref * g * np.sum(wu * fu * int_y) / E_Z0
    return out


def thermal_AB_dimless(a_s_a0, T_nK):
    if T_nK <= 0.0:
        return 0.0, 1.0
    A_val = float(
        _X_A[0] + _X_A[1] * a_s_a0 + _X_A[2] * T_nK
        + _X_A[3] * a_s_a0**2 + _X_A[4] * a_s_a0 * T_nK + _X_A[5] * T_nK**2
    )
    X2, X3, X4, X5, X6 = _P_B
    B_um32 = float(1.0 / (X2 * T_nK + X3 * np.sqrt(T_nK) + X4) + X5 * np.exp(-X6 * a_s_a0))
    return A_val, B_um32 / (L_Z0_UM ** 1.5)


def tegpe_couplings(a_s_a0, T_nK=60.0):
    a_s_dim = (a_s_a0 * A0) / L_Z0
    a_dd_dim = A_DD / L_Z0
    edd = A_DD_A0 / a_s_a0
    g_s = 4.0 * np.pi * a_s_dim
    g_dd = 4.0 * np.pi * a_dd_dim
    gamma_Q = (32.0 / 3.0) * g_s * np.sqrt(a_s_dim**3 / np.pi) * (1.0 + 1.5 * edd**2)
    A_T, B_T = thermal_AB_dimless(a_s_a0, T_nK)
    return g_s, g_dd, gamma_Q, A_T, B_T


def H_T_func(n, A_T, B_T):
    if A_T == 0.0:
        return np.zeros_like(n)
    return A_T * np.exp(-B_T * np.sqrt(np.maximum(n, 0.0)))


def f_T_func(n, A_T, B_T):
    if A_T == 0.0:
        return np.zeros_like(n)
    u = B_T * np.sqrt(np.maximum(n, 0.0))
    return (2.0 * A_T / (B_T**2)) * (1.0 - (1.0 + u) * np.exp(-u))


def dHT_dn_times_n(n, A_T, B_T):
    if A_T == 0.0:
        return np.zeros_like(n)
    sn = np.sqrt(np.maximum(n, 0.0))
    return -0.5 * A_T * B_T * sn * np.exp(-B_T * sn)


def u_derivatives(psi, gamma_Q, A_T, B_T):
    p = np.maximum(psi, 0.0)
    if A_T == 0.0:
        return 2.0 * gamma_Q * p**4, 8.0 * gamma_Q * p**3, 24.0 * gamma_Q * p**2, 48.0 * gamma_Q * p
    Bp = B_T * p
    em = np.exp(-Bp)
    u1 = 2.0 * gamma_Q * p**4 + 2.0 * A_T * p * em
    u2 = 8.0 * gamma_Q * p**3 + 2.0 * A_T * (1.0 - Bp) * em
    u3 = 24.0 * gamma_Q * p**2 + 2.0 * A_T * B_T * (Bp - 2.0) * em
    u4 = 48.0 * gamma_Q * p + 2.0 * A_T * (B_T**2) * (3.0 - Bp) * em
    return u1, u2, u3, u4


def udd_slab_kernel(kx, ky, kz, Lz, alpha_deg, g_dd):
    """Exact closed-form slab-truncated dipolar Fourier kernel (Z_c = Lz/2) for arbitrary tilt alpha."""
    rad = np.deg2rad(alpha_deg)
    sa, ca = np.sin(rad), np.cos(rad)
    Zc = 0.5 * Lz
    kx_b, ky_b, kz_b = np.broadcast_arrays(kx, ky, kz)
    kp2 = kx_b**2 + ky_b**2
    kp = np.sqrt(kp2)
    k2 = kp2 + kz_b**2

    exp_m = np.exp(-kp * Zc)
    cos_kz = np.cos(kz_b * Zc)
    sin_kz = np.sin(kz_b * Zc)

    k2_safe = np.where(k2 > 0.0, k2, 1.0)
    kp_safe = np.where(kp > 0.0, kp, 1.0)

    kdot = kx_b * sa + kz_b * ca
    U_bare = g_dd * (3.0 * (kdot**2) / k2_safe - 1.0)

    pref = 3.0 * g_dd * exp_m / k2_safe
    corr_diag = (ca**2 - sa**2 * (kx_b / kp_safe) ** 2) * (kp2 * cos_kz - kp * kz_b * sin_kz)
    corr_cross = -2.0 * sa * ca * (kx_b / kp_safe) * (kp * kz_b * cos_kz + kp2 * sin_kz)
    U_slab = U_bare + pref * (corr_diag + corr_cross)
    U_k0 = g_dd * (3.0 * ca**2 - 1.0)
    return np.where(kp > 1e-12, U_slab, U_k0)


# ==============================================================================
# 1. 1D Planar Uniform Ground State, BdG Stability & 4th-Order Landau
# ==============================================================================
class PlanarUniform1D:
    def __init__(self, Nz=64, Lz_um=16.0, nu_z=150.0):
        self.Nz = int(Nz)
        self.Lz = Lz_um / L_Z0_UM
        self.dz = self.Lz / self.Nz
        self.z = (np.arange(self.Nz) - self.Nz // 2) * self.dz
        self.rz = nu_z / NU_Z0
        self.Vz = 0.5 * (self.rz * self.z) ** 2
        self.kz_full = 2.0 * np.pi * fftfreq(self.Nz, d=self.dz)
        self.kz_r = 2.0 * np.pi * rfftfreq(self.Nz, d=self.dz)
        self.Tz_r = 0.5 * self.kz_r**2
        I = np.eye(self.Nz)
        T = np.column_stack([irfft(self.Tz_r * rfft(I[:, j]), n=self.Nz) for j in range(self.Nz)])
        self.T_mat = 0.5 * (T + T.T)
        self._last_psi = None

    def V_kperp_matrix(self, kx, ky, a_s_a0, alpha_deg, T_nK=60.0):
        g_s, g_dd, _, _, _ = tegpe_couplings(a_s_a0, T_nK)
        Uk = g_s + udd_slab_kernel(np.array(kx, float), np.array(ky, float), self.kz_full, self.Lz, alpha_deg, g_dd)
        c = ifft(Uk)
        idx = (np.arange(self.Nz)[:, None] - np.arange(self.Nz)[None, :]) % self.Nz
        V = c[idx]
        if abs(kx) < 1e-14 or abs(np.sin(np.deg2rad(alpha_deg))) < 1e-14 or abs(np.cos(np.deg2rad(alpha_deg))) < 1e-14:
            V = np.real(V)
            return 0.5 * (V + V.T)
        return 0.5 * (V + V.conj().T)

    def build_L_plus(self, psi0, mu0, kx, ky, a_s_a0, alpha_deg, T_nK=60.0):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        g_eff0 = g_s + g_dd * (3.0 * np.cos(np.deg2rad(alpha_deg))**2 - 1.0)
        _, u2, _, _ = u_derivatives(psi0, gamma_Q, A_T, B_T)
        V_mat = self.V_kperp_matrix(kx, ky, a_s_a0, alpha_deg, T_nK)
        diag = 0.5 * (kx**2 + ky**2) + self.Vz - mu0 + g_eff0 * (psi0**2) + 0.5 * u2
        L = self.T_mat + np.diag(diag) + 2.0 * (psi0[:, None] * V_mat * psi0[None, :])
        return 0.5 * (L + (L.conj().T if np.iscomplexobj(L) else L.T))

    def solve_uniform(self, n2D_um2, a_s_a0, alpha_deg, T_nK=60.0, tol=1e-12):
        n2D = n2D_um2 * (L_Z0_UM ** 2)
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        g_eff0 = g_s + g_dd * (3.0 * np.cos(np.deg2rad(alpha_deg))**2 - 1.0)
        psi = np.exp(-0.5 * self.rz * self.z**2) if self._last_psi is None else self._last_psi.copy()
        psi *= np.sqrt(n2D / (np.sum(psi * psi) * self.dz))

        def eval_s(p):
            n = p * p
            Tp = irfft(self.Tz_r * rfft(p), n=self.Nz)
            Veff = self.Vz + g_eff0 * n + gamma_Q * n * np.sqrt(np.maximum(n, 0.0)) + H_T_func(n, A_T, B_T)
            Hp = Tp + Veff * p
            mu = float(np.sum(p * Hp) * self.dz / n2D)
            F = float((np.sum(p * Tp) + np.sum(self.Vz * n) + 0.5 * g_eff0 * np.sum(n * n)
                       + 0.4 * gamma_Q * np.sum(n * n * np.sqrt(np.maximum(n, 0.0)))
                       + np.sum(f_T_func(n, A_T, B_T))) * self.dz)
            res = float(np.sqrt(np.sum((Hp - mu * p) ** 2) * self.dz / n2D))
            return Hp, mu, F, res

        P_inv = 1.0 / (2.0 + self.Tz_r)
        Hp, mu, F_area, res = eval_s(psi)
        for _ in range(15):
            if res < 1e-2:
                break
            g = Hp - mu * psi
            Pg = irfft(P_inv * rfft(g), n=self.Nz)
            Pg -= (np.sum(psi * Pg) * self.dz / n2D) * psi
            d = -Pg
            dn = np.sqrt(float(np.sum(d * d) * self.dz))
            if dn < 1e-16:
                break
            du = d * (np.sqrt(n2D) / dn)
            slope = 2.0 * float(np.sum(g * du) * self.dz)
            theta = min(0.3, dn / np.sqrt(n2D))
            pt, Hpt, mut, Ft, rest = psi, Hp, mu, F_area, res
            for _ in range(10):
                p_c = np.cos(theta) * psi + np.sin(theta) * du
                Hp_c, mu_c, F_c, res_c = eval_s(p_c)
                if F_c <= F_area + 1e-4 * theta * slope:
                    pt, Hpt, mut, Ft, rest = p_c, Hp_c, mu_c, F_c, res_c
                    break
                theta *= 0.4
            psi, Hp, mu, F_area, res = pt, Hpt, mut, Ft, rest

        for _ in range(15):
            if res < tol:
                break
            L0 = self.build_L_plus(psi, mu, 0.0, 0.0, a_s_a0, alpha_deg, T_nK)
            M = np.zeros((self.Nz + 1, self.Nz + 1))
            M[:self.Nz, :self.Nz] = L0
            M[:self.Nz, self.Nz] = -psi
            M[self.Nz, :self.Nz] = -psi * self.dz
            rhs = np.zeros(self.Nz + 1)
            rhs[:self.Nz] = -(Hp - mu * psi)
            try:
                sol = linalg.solve(M, rhs)
            except linalg.LinAlgError:
                break
            dpsi = sol[:self.Nz]
            step = 1.0
            improved = False
            for _ in range(8):
                pt = np.maximum(psi + step * dpsi, 0.0)
                pt *= np.sqrt(n2D / (np.sum(pt * pt) * self.dz))
                Hpt, mut, Ft, rest = eval_s(pt)
                if rest < res:
                    psi, Hp, mu, F_area, res = pt, Hpt, mut, Ft, rest
                    improved = True
                    break
                step *= 0.5
            if not improved:
                break

        L0 = self.build_L_plus(psi, mu, 0.0, 0.0, a_s_a0, alpha_deg, T_nK)
        self._last_psi = psi.copy()
        ew0, ev0 = linalg.eigh(L0)
        lam0_min = float(ew0[0])
        if abs(lam0_min) > 1e-10:
            w = ev0 @ ((ev0.T @ psi) / ew0)
            kappa = float(2.0 * np.sum(psi * w) * self.dz)
        else:
            kappa = np.inf
        return {"psi0": psi, "n2D_dim": n2D, "mu": mu, "F_area": F_area, "F_per_N": F_area / n2D,
                "lam0_min": lam0_min, "kappa": kappa, "dmu_dn2D": 1.0 / kappa if np.isfinite(kappa) else 0.0}

    def min_L_plus_along_ky(self, unif, a_s_a0, alpha_deg, T_nK=60.0, kx=0.0):
        psi0, mu0 = unif["psi0"], unif["mu"]
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        g_eff0 = g_s + g_dd * (3.0 * np.cos(np.deg2rad(alpha_deg))**2 - 1.0)
        _, u2, _, _ = u_derivatives(psi0, gamma_Q, A_T, B_T)
        H_base = self.T_mat + np.diag(0.5 * kx * kx + self.Vz - mu0 + g_eff0 * (psi0**2) + 0.5 * u2)
        P_outer = 2.0 * (psi0[:, None] * psi0[None, :])
        idx = (np.arange(self.Nz)[:, None] - np.arange(self.Nz)[None, :]) % self.Nz
        I_eye = np.eye(self.Nz)
        is_real = (abs(kx) < 1e-14 or abs(np.sin(np.deg2rad(alpha_deg))) < 1e-14
                   or abs(np.cos(np.deg2rad(alpha_deg))) < 1e-14)

        def eig_at(ky):
            Uk = g_s + udd_slab_kernel(np.array(kx, float), np.array(ky, float), self.kz_full, self.Lz, alpha_deg, g_dd)
            c = ifft(Uk)
            V = np.real(c)[idx] if is_real else c[idx]
            L = H_base + (0.5 * ky * ky) * I_eye + P_outer * V
            return float(np.linalg.eigvalsh(0.5 * (L + (L.T if is_real else L.conj().T)))[0])

        if abs(kx) < 1e-14:
            ky_grid = np.linspace(0.35, 2.2, 8)
        else:
            ky_grid = np.unique(np.concatenate([[0.0], np.geomspace(1e-3, 2.5, 24)]))
        vals = [eig_at(ky) for ky in ky_grid]
        ib = int(np.argmin(vals))
        lo, hi = ky_grid[max(0, ib - 1)], ky_grid[min(len(ky_grid) - 1, ib + 1)]
        res = optimize.minimize_scalar(eig_at, bounds=(lo, hi), method="bounded", options={"xatol": 1e-5})
        ky_opt = float(res.x)
        L_opt = self.build_L_plus(psi0, mu0, kx, ky_opt, a_s_a0, alpha_deg, T_nK)
        ew, ev = np.linalg.eigh(L_opt)
        phi1 = np.real(ev[:, 0]) if is_real else ev[:, 0]
        phi1 /= np.sqrt(np.sum(np.abs(phi1)**2) * self.dz)
        if np.real(phi1[self.Nz // 2]) < 0:
            phi1 = -phi1
        return float(ew[0]), ky_opt, phi1

    def find_roton_spinodal(self, n2D_um2, alpha_deg, T_nK=60.0, as_lo=88.0, as_hi=106.0, n_scan=6, kx=0.0):
        def f_lam(a_s):
            u = self.solve_uniform(n2D_um2, a_s, alpha_deg, T_nK)
            lr, _, _ = self.min_L_plus_along_ky(u, a_s, alpha_deg, T_nK, kx=kx)
            return min(lr, u["lam0_min"]) if abs(kx) < 1e-14 else lr

        if n_scan <= 2:
            bracket = (as_lo, as_hi)
        else:
            scan = np.linspace(as_hi, as_lo, n_scan)
            ap = scan[0]
            vp = f_lam(ap)
            bracket = None
            for ac in scan[1:]:
                vc = f_lam(ac)
                if vp > 0.0 and vc <= 0.0:
                    bracket = (ac, ap)
                    break
                ap, vp = ac, vc
        a_rot = optimize.brentq(f_lam, bracket[0], bracket[1], xtol=2e-5)
        u = self.solve_uniform(n2D_um2, a_rot, alpha_deg, T_nK)
        lr, kyr, phi1 = self.min_L_plus_along_ky(u, a_rot, alpha_deg, T_nK, kx=kx)
        instab = "phonon" if (abs(kx) < 1e-14 and (u["lam0_min"] < lr - 1e-4 or kyr < 0.08)) else "roton"
        return {"a_rot": float(a_rot), "ky_rot_dim": float(kyr),
                "lambda_rot_um": float(2.0 * np.pi / (kyr / L_Z0_UM)) if kyr > 1e-6 else np.inf,
                "instab_type": instab, "unif": u, "phi1": phi1}

    def landau_coefficients(self, unif, ky0, phi1, a_s_a0, alpha_deg, T_nK=60.0):
        psi0, mu0 = unif["psi0"], unif["mu"]
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        g_eff0 = g_s + g_dd * (3.0 * np.cos(np.deg2rad(alpha_deg))**2 - 1.0)
        _, _, u3, u4 = u_derivatives(psi0, gamma_Q, A_T, B_T)
        Vk1 = self.V_kperp_matrix(0.0, ky0, a_s_a0, alpha_deg, T_nK)
        Vk2 = self.V_kperp_matrix(0.0, 2.0 * ky0, a_s_a0, alpha_deg, T_nK)
        L2 = self.build_L_plus(psi0, mu0, 0.0, 2.0 * ky0, a_s_a0, alpha_deg, T_nK)
        L0 = self.build_L_plus(psi0, mu0, 0.0, 0.0, a_s_a0, alpha_deg, T_nK)

        p1sq = phi1 * phi1
        c4_bare = float(0.5 * g_eff0 * np.sum(p1sq**2) * self.dz
                        + 0.25 * np.sum(p1sq * (Vk2 @ p1sq)) * self.dz
                        + (1.0 / 16.0) * np.sum(u4 * (p1sq**2)) * self.dz)
        Vk1_p0p1 = Vk1 @ (psi0 * phi1)
        S2 = 2.0 * psi0 * (Vk2 @ p1sq) + 4.0 * phi1 * Vk1_p0p1 + 0.5 * u3 * p1sq
        S0 = 2.0 * psi0 * (g_eff0 * p1sq) + 4.0 * phi1 * Vk1_p0p1 + 0.5 * u3 * p1sq
        dc4_2k = float(-0.125 * np.sum(S2 * linalg.solve(L2, S2)) * self.dz)
        L0_inv_S0 = linalg.solve(L0, S0)
        L0_inv_p0 = linalg.solve(L0, psi0)
        kappa = float(2.0 * np.sum(psi0 * L0_inv_p0) * self.dz)
        dc4_0_GC = float(-0.25 * np.sum(S0 * L0_inv_S0) * self.dz)
        dmu_dA2 = float((np.sum(psi0 * L0_inv_S0) * self.dz - 1.0) / kappa)
        dc4_0_can = dc4_0_GC + 0.5 * kappa * (dmu_dA2 ** 2)
        c3_tri = float(np.sqrt(2.0 / 3.0) * (
            2.0 * np.sum((psi0 * phi1) * (Vk1 @ p1sq)) * self.dz + (1.0 / 6.0) * np.sum(u3 * (phi1**3)) * self.dz
        ))
        return {"c3_tri": c3_tri, "c4_can": c4_bare + dc4_2k + dc4_0_can,
                "c4_GC": c4_bare + dc4_2k + dc4_0_GC, "dmu_dA2": dmu_dA2, "kappa": kappa}


# ==============================================================================
# 2. Axisymmetric Bessel-DVR TeGPE Solver (alpha = 0 deg Weak-Trap WKB)
# ==============================================================================
class AxisymTeGPE:
    """Axisymmetric (r, z) TeGPE solver at alpha = 0 deg using orthogonal J_m Bessel-DVR."""
    def __init__(self, Nr, Nz, R_um, Lz_um=16.0, nu_perp=20.0, nu_z=150.0):
        self.Nr, self.Nz = int(Nr), int(Nz)
        self.R = R_um / L_Z0_UM
        self.Lz = Lz_um / L_Z0_UM
        self.dz = self.Lz / self.Nz
        self.z = (np.arange(self.Nz) - self.Nz // 2) * self.dz
        self.kz = 2.0 * np.pi * rfftfreq(self.Nz, d=self.dz)
        self.nu_perp, self.nu_z = nu_perp, nu_z
        self.rp, self.rz = nu_perp / NU_Z0, nu_z / NU_Z0
        self.dvr0 = self._build_bessel_dvr(0)
        self._m_cache = {0: self.dvr0}
        self.r, self.k = self.dvr0["r"], self.dvr0["k"]
        self.T_k = 0.5 * (self.k[:, None]**2 + self.kz[None, :]**2)
        self.V_ext = 0.5 * (self.rp * self.r[:, None])**2 + 0.5 * (self.rz * self.z[None, :])**2
        self._udd0 = udd_slab_kernel(self.k[:, None], np.zeros((1, 1)), self.kz[None, :], self.Lz, 0.0, 1.0)

    def _build_bessel_dvr(self, m):
        zeros = special.jn_zeros(m, self.Nr + 1)
        jm_N, aj = zeros[-1], zeros[:-1]
        r, k = aj * (self.R / jm_N), aj / self.R
        Jp = np.abs(special.jn(m + 1, aj))
        w = 4.0 * np.pi * (self.R**2) / ((jm_N**2) * (Jp**2))
        C = (2.0 / jm_N) * special.jn(m, np.outer(aj, aj) / jm_N) / np.outer(Jp, Jp)
        C = 0.5 * (C + C.T)
        return {"m": m, "r": r, "k": k, "w": w, "sw": np.sqrt(w), "Jp": Jp, "C": C}

    def get_dvr(self, m):
        if m not in self._m_cache:
            self._m_cache[m] = self._build_bessel_dvr(m)
        return self._m_cache[m]

    def interp_psi0_to_r(self, psi0, r_target):
        d0 = self.dvr0
        Fhat = d0["C"] @ (d0["sw"][:, None] * psi0)
        coeffs = Fhat / (np.sqrt(np.pi) * self.R * d0["Jp"][:, None])
        return special.j0(np.outer(r_target, d0["k"])) @ coeffs

    def build_lda_guess(self, p1, n2D_target, a_s, T_nK):
        u0 = p1.solve_uniform(n2D_target, a_s, 0.0, T_nK=T_nK)
        mu_eff = max(1.0, u0["mu"] - 1.3 * (self.rp / (20.0 / 150.0)))
        R_tf = np.sqrt(2.0 * mu_eff) / self.rp
        env = np.maximum(1.0 - (self.r / R_tf)**2, 0.0)
        env_s = np.where(env > 1e-4, env, 1e-4 * np.exp(-3.0 * np.maximum(self.r - R_tf, 0.0)))
        psi_z = u0["psi0"] / np.sqrt(u0["n2D_dim"])
        psi_init = np.sqrt(n2D_target * (L_Z0_UM**2) * env_s)[:, None] * psi_z[None, :]
        N_est = 0.90 * float(np.sum(self.dvr0["w"][:, None] * psi_init**2) * self.dz)
        return psi_init, N_est

    def solve_ground(self, N, a_s_a0, T_nK=60.0, psi_init=None, max_iter=200, tol=5e-7):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        Uk = g_dd * self._udd0
        d0 = self.dvr0
        C, sw, w = d0["C"], d0["sw"][:, None], d0["w"][:, None]
        inv_sw = 1.0 / sw
        psi = psi_init.copy()
        psi *= np.sqrt(N / (np.sum(w * psi * psi) * self.dz))
        P_T_half = 1.0 / np.sqrt(1.5 + self.T_k)

        def eval_s(p):
            n = p * p
            Tp = inv_sw * (C @ irfft(self.T_k * rfft(C @ (sw * p), axis=1), n=self.Nz, axis=1))
            Phi = inv_sw * (C @ irfft(Uk * rfft(C @ (sw * n), axis=1), n=self.Nz, axis=1))
            Veff = self.V_ext + g_s * n + Phi + gamma_Q * n * np.sqrt(np.maximum(n, 0.0)) + H_T_func(n, A_T, B_T)
            Hp = Tp + Veff * p
            mu = float(np.sum(w * p * Hp) * self.dz / N)
            F = float(np.sum(w * (p * Tp + self.V_ext * n + 0.5 * g_s * n * n + 0.5 * n * Phi
                                  + 0.4 * gamma_Q * n * n * np.sqrt(np.maximum(n, 0.0))
                                  + f_T_func(n, A_T, B_T))) * self.dz)
            res = float(np.sqrt(np.sum(w * (Hp - mu * p)**2) * self.dz / N) / (abs(mu) + 1e-30))
            return Hp, Veff, Phi, mu, F, res

        Hp, Veff, Phi, mu, F, res = eval_s(psi)
        d_prev = g_prev = Pg_prev = None
        for it in range(1, max_iter + 1):
            if it > 5 and res < tol:
                break
            g = Hp - mu * psi
            P_V_inv = 1.0 / (1.5 + np.maximum(Veff - mu, 0.0))
            tmp = inv_sw * (C @ irfft(P_T_half * rfft(C @ (sw * g), axis=1), n=self.Nz, axis=1)) * P_V_inv
            Pg = inv_sw * (C @ irfft(P_T_half * rfft(C @ (sw * tmp), axis=1), n=self.Nz, axis=1))
            Pg -= (np.sum(w * psi * Pg) * self.dz / N) * psi
            if d_prev is None or it % 35 == 0:
                d = -Pg
            else:
                beta = max(0.0, min(2.0, float(np.sum(w * (g - g_prev) * Pg) / (np.sum(w * g_prev * Pg_prev) + 1e-30))))
                d = -Pg + beta * d_prev
                d -= (np.sum(w * psi * d) * self.dz / N) * psi
                if np.sum(w * g * d) >= 0.0:
                    d = -Pg
            dn = np.sqrt(float(np.sum(w * d * d) * self.dz))
            if dn < 1e-16:
                break
            du = d * (np.sqrt(N) / dn)
            slope = 2.0 * float(np.sum(w * g * du) * self.dz)
            theta = min(0.35, dn / np.sqrt(N))
            pt, Hpt, Vt, Phit, mut, Ft, rest = psi, Hp, Veff, Phi, mu, F, res
            for _ in range(12):
                p_c = np.cos(theta) * psi + np.sin(theta) * du
                Hp_c, V_c, Phi_c, mu_c, F_c, res_c = eval_s(p_c)
                if F_c <= F + 1e-4 * theta * slope:
                    pt, Hpt, Vt, Phit, mut, Ft, rest = p_c, Hp_c, V_c, Phi_c, mu_c, F_c, res_c
                    break
                theta *= 0.4
            g_prev, Pg_prev = g, Pg
            d_prev = d - (np.sum(w * pt * d) * self.dz / N) * pt
            psi, Hp, Veff, Phi, mu, F, res = pt, Hpt, Vt, Phit, mut, Ft, rest

        psi_r0 = self.interp_psi0_to_r(psi, np.array([0.0]))[0]
        n2D_0_um2 = float(np.sum(psi_r0**2) * self.dz / (L_Z0_UM**2))
        return psi, {"V_eff": Veff, "Phi": Phi, "mu": mu, "res": res, "n2D_0_um2": n2D_0_um2}

    def lobpcg_localized_m(self, psi0, info0, a_s_a0, m=0, T_nK=60.0, k_rot_um=2.0, n_block=4, maxiter=110, rtol=4e-4):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        dm = self.get_dvr(m)
        C, r_m, k_m = dm["C"], dm["r"], dm["k"]
        T_km = 0.5 * (k_m[:, None]**2 + self.kz[None, :]**2)
        Uk_m = udd_slab_kernel(k_m[:, None], np.zeros((1, 1)), self.kz[None, :], self.Lz, 0.0, g_dd)
        if m == 0:
            p0, Veff_m = psi0, info0["V_eff"]
        else:
            p0 = self.interp_psi0_to_r(psi0, r_m)
            Veff_m = self.interp_psi0_to_r(info0["V_eff"] - self.V_ext, r_m) + (
                0.5 * (self.rp * r_m[:, None])**2 + 0.5 * (self.rz * self.z[None, :])**2
            )
        n0, mu0 = p0 * p0, info0["mu"]
        V_diag = ((Veff_m - mu0) + 2.0 * g_s * n0
                  + 3.0 * gamma_Q * n0 * np.sqrt(np.maximum(n0, 0.0))
                  + 2.0 * dHT_dn_times_n(n0, A_T, B_T))
        sw_m = dm["sw"][:, None]
        u0_hat = (sw_m * p0) / np.sqrt(float(np.sum((sw_m * p0)**2))) if m == 0 else None
        P_T_half = 1.0 / np.sqrt(0.6 + T_km)
        P_V_inv = 1.0 / (0.6 + np.maximum(Veff_m - mu0, 0.0))

        def proj(v):
            return v - float(np.sum(u0_hat * v)) * u0_hat if m == 0 else v
        def apply_L(v):
            Tv = C @ irfft(T_km * rfft(C @ v, axis=1), n=self.Nz, axis=1)
            pv = p0 * v
            Uv = 2.0 * p0 * (C @ irfft(Uk_m * rfft(C @ pv, axis=1), n=self.Nz, axis=1))
            return proj(Tv + V_diag * v + Uv)
        def apply_P(r):
            t1 = C @ irfft(P_T_half * rfft(C @ r, axis=1), n=self.Nz, axis=1)
            return proj(C @ irfft(P_T_half * rfft(C @ (P_V_inv * t1), axis=1), n=self.Nz, axis=1))

        l_wkb = max(1.5, 2.9 * np.sqrt(20.0 / self.nu_perp))
        r_um = r_m[:, None] * L_Z0_UM
        jm = special.jn(m, k_rot_um * r_um)
        jm2 = special.jn(m, 0.92 * k_rot_um * r_um)
        seeds = [
            sw_m * p0 * np.exp(-0.5 * (r_um / l_wkb)**2) * jm,
            sw_m * p0 * np.exp(-0.5 * (r_um / (1.5 * l_wkb))**2) * jm,
            sw_m * p0 * np.exp(-0.5 * (r_um / (0.7 * l_wkb))**2) * jm,
            sw_m * p0 * np.exp(-0.5 * (r_um / l_wkb)**2) * jm2,
        ][:n_block]
        X = []
        for v in seeds:
            u = proj(v)
            for q in X:
                u = u - float(np.sum(q * u)) * q
            nrm = np.sqrt(float(np.sum(u * u)))
            if nrm > 1e-12:
                X.append(u / nrm)
        LX = [apply_L(v) for v in X]
        P, evals, rn = [], np.zeros(len(X)), 1.0
        for it in range(maxiter):
            k = len(X)
            M = np.array([[float(np.sum(X[i] * LX[j])) for j in range(k)] for i in range(k)])
            evals, evecs = linalg.eigh(0.5 * (M + M.T))
            X = [sum(evecs[j, i] * X[j] for j in range(k)) for i in range(k)]
            LX = [sum(evecs[j, i] * LX[j] for j in range(k)) for i in range(k)]
            R = [LX[i] - evals[i] * X[i] for i in range(k)]
            rn = float(np.sqrt(np.sum(R[0]**2)))
            if it >= 4 and rn < rtol:
                break
            basis, Lbasis, new_v = list(X), list(LX), []
            for c in ([apply_P(r) for r in R] + P):
                u = proj(c)
                for q in basis:
                    u = u - float(np.sum(q * u)) * q
                for q in new_v:
                    u = u - float(np.sum(q * u)) * q
                nrm = np.sqrt(float(np.sum(u * u)))
                if nrm > 1e-10:
                    new_v.append(u / nrm)
            if not new_v:
                break
            basis.extend(new_v)
            Lbasis.extend([apply_L(v) for v in new_v])
            m_b = len(basis)
            H = np.array([[float(np.sum(basis[i] * Lbasis[j])) for j in range(m_b)] for i in range(m_b)])
            _, ec = linalg.eigh(0.5 * (H + H.T))
            X = [sum(ec[j, i] * basis[j] for j in range(m_b)) for i in range(k)]
            LX = [sum(ec[j, i] * Lbasis[j] for j in range(m_b)) for i in range(k)]
            P = [sum(ec[j, i] * basis[j] for j in range(k, m_b)) for i in range(k)]
        prob = np.sum(X[0]**2, axis=1)
        r_rms_um = float(np.sqrt(np.sum((r_m * L_Z0_UM)**2 * prob) / np.sum(prob)))
        return float(evals[0]), r_rms_um, rn


# ==============================================================================
# 3. Nonlinear 2D (y, z) Periodic Stripe, Box & Harmonic Channel Solvers
# ==============================================================================
class Stripe2DSolver:
    """2D (y, z) TeGPE solver for periodic unit cells AND finite box/harmonic stripe channels."""

    def __init__(self, Ny, Nz, Ly_um, Lz_um=16.0, nu_z=150.0, V_y_func=None, sym_y=False):
        self.Ny, self.Nz = int(Ny), int(Nz)
        self.Ly, self.Lz = Ly_um / L_Z0_UM, Lz_um / L_Z0_UM
        self.dy, self.dz = self.Ly / self.Ny, self.Lz / self.Nz
        self.dA = self.dy * self.dz
        self.y = (np.arange(self.Ny) - self.Ny // 2) * self.dy
        self.z = (np.arange(self.Nz) - self.Nz // 2) * self.dz
        self.Y, self.Z = np.meshgrid(self.y, self.z, indexing="ij")
        self.rz = nu_z / NU_Z0
        Vy = np.zeros_like(self.Y) if V_y_func is None else V_y_func(self.Y * L_Z0_UM)
        self.V_ext = Vy + 0.5 * (self.rz * self.Z) ** 2
        self.ky = 2.0 * np.pi * fftfreq(self.Ny, d=self.dy)[:, None]
        self.kz = 2.0 * np.pi * rfftfreq(self.Nz, d=self.dz)[None, :]
        self.T_k = 0.5 * (self.ky**2 + self.kz**2)
        self.sym_y = sym_y
        self._idx_sym = (-np.arange(self.Ny)) % self.Ny

    def solve(self, psi0, N1D, a_s_a0, alpha_deg, T_nK=60.0, max_iter=350, tol=1e-7):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        Uk = udd_slab_kernel(np.zeros_like(self.ky), self.ky, self.kz, self.Lz, alpha_deg, g_dd)
        psi = np.array(psi0, float, copy=True)
        psi *= np.sqrt(N1D / (np.sum(psi * psi) * self.dA))
        P_T_half = 1.0 / np.sqrt(1.5 + self.T_k)

        def eval_s(p):
            n = p * p
            Tp = irfftn(self.T_k * rfftn(p), s=(self.Ny, self.Nz))
            Phi = irfftn(rfftn(n) * Uk, s=(self.Ny, self.Nz))
            Veff = self.V_ext + g_s * n + Phi + gamma_Q * n * np.sqrt(np.maximum(n, 0.0)) + H_T_func(n, A_T, B_T)
            Hp = Tp + Veff * p
            mu = float(np.sum(p * Hp) * self.dA / N1D)
            F = float((np.sum(p * Tp) + np.sum(self.V_ext * n) + 0.5 * g_s * np.sum(n * n)
                       + 0.5 * np.sum(n * Phi) + 0.4 * gamma_Q * np.sum(n * n * np.sqrt(np.maximum(n, 0.0)))
                       + np.sum(f_T_func(n, A_T, B_T))) * self.dA)
            res = float(np.sqrt(np.sum((Hp - mu * p)**2) * self.dA / N1D) / (abs(mu) + 1e-30))
            return Hp, Veff, mu, F, res

        Hp, Veff, mu, F, res = eval_s(psi)
        d_prev = g_prev = Pg_prev = None
        for it in range(1, max_iter + 1):
            if it > 8 and res < tol:
                break
            g = Hp - mu * psi
            P_V_inv = 1.0 / (1.5 + np.maximum(Veff - mu, 0.0))
            tmp = irfftn(rfftn(g) * P_T_half, s=(self.Ny, self.Nz)) * P_V_inv
            Pg = irfftn(rfftn(tmp) * P_T_half, s=(self.Ny, self.Nz))
            Pg -= (np.sum(psi * Pg) * self.dA / N1D) * psi
            if d_prev is None or it % 40 == 0:
                d = -Pg
            else:
                beta = max(0.0, min(2.0, float(np.sum((g - g_prev) * Pg) / (np.sum(g_prev * Pg_prev) + 1e-30))))
                d = -Pg + beta * d_prev
                d -= (np.sum(psi * d) * self.dA / N1D) * psi
                if np.sum(g * d) >= 0.0:
                    d = -Pg
            dn = np.sqrt(float(np.sum(d * d) * self.dA))
            if dn < 1e-16:
                break
            du = d * (np.sqrt(N1D) / dn)
            slope = 2.0 * float(np.sum(g * du) * self.dA)
            theta = min(0.35, dn / np.sqrt(N1D))
            pt, Hpt, Vt, mut, Ft, rest = psi, Hp, Veff, mu, F, res
            for _ in range(14):
                p_c = np.cos(theta) * psi + np.sin(theta) * du
                Hp_c, V_c, mu_c, F_c, res_c = eval_s(p_c)
                if F_c <= F + 1e-4 * theta * slope:
                    pt, Hpt, Vt, mut, Ft, rest = p_c, Hp_c, V_c, mu_c, F_c, res_c
                    break
                theta *= 0.4
            g_prev, Pg_prev = g, Pg
            d_prev = d - (np.sum(pt * d) * self.dA / N1D) * pt
            psi, Hp, Veff, mu, F, res = pt, Hpt, Vt, mut, Ft, rest
            if self.sym_y and it % 10 == 0:
                psi = 0.5 * (psi + psi[self._idx_sym, :])
                psi *= np.sqrt(N1D / (np.sum(psi * psi) * self.dA))

        nz0 = psi[:, self.Nz // 2] ** 2
        C_z0 = float((np.max(nz0) - np.min(nz0)) / (np.max(nz0) + np.min(nz0) + 1e-30))
        n2D_0_um2 = float(np.sum(psi[self.Ny // 2, :]**2) * self.dz / (L_Z0_UM**2))
        return psi, {"F_area": F / self.Ly, "F_per_N": F / N1D, "V_eff": Veff,
                     "mu": mu, "C_z0": C_z0, "res": res, "n2D_0_um2": n2D_0_um2}

    def lobpcg_localized_2d(self, psi0, info0, a_s_a0, alpha_deg, nu_y, R_tf_um, T_nK=60.0,
                            k_rot_um=1.86, n_block=5, maxiter=110, rtol=4e-4):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        Uk = udd_slab_kernel(np.zeros_like(self.ky), self.ky, self.kz, self.Lz, alpha_deg, g_dd)
        s = psi0.shape
        n0, mu0 = psi0 * psi0, info0["mu"]
        psi_hat = psi0 / np.sqrt(float(np.sum(n0)))
        V_diag = ((info0["V_eff"] - mu0) + 2.0 * g_s * n0
                  + 3.0 * gamma_Q * n0 * np.sqrt(np.maximum(n0, 0.0))
                  + 2.0 * dHT_dn_times_n(n0, A_T, B_T))
        P_T_half = 1.0 / np.sqrt(0.6 + self.T_k)
        P_V_inv = 1.0 / (0.6 + np.maximum(info0["V_eff"] - mu0, 0.0))

        def proj(v):
            return v - float(np.sum(psi_hat * v)) * psi_hat
        def apply_L(v):
            return proj(irfftn(self.T_k * rfftn(v), s=s) + V_diag * v
                        + 2.0 * psi0 * irfftn(rfftn(psi0 * v) * Uk, s=s))
        def apply_P(r):
            return proj(irfftn(rfftn(irfftn(rfftn(r) * P_T_half, s=s) * P_V_inv) * P_T_half, s=s))

        l_wkb = max(1.8, 3.6 * np.sqrt(20.0 / nu_y))
        y_um, y_arr = self.Y * L_Z0_UM, self.y * L_Z0_UM
        seeds = [
            psi0 * np.exp(-0.5 * (y_um / l_wkb)**2) * np.cos(k_rot_um * y_um),
            psi0 * np.exp(-0.5 * (y_um / l_wkb)**2) * np.sin(k_rot_um * y_um),
            psi0 * np.exp(-0.5 * (y_um / (1.5 * l_wkb))**2) * np.cos(k_rot_um * y_um),
            psi0 * np.exp(-0.5 * (y_um / (1.5 * l_wkb))**2) * np.sin(k_rot_um * y_um),
            psi0 * np.exp(-0.5 * (y_um / (0.7 * l_wkb))**2) * np.cos(k_rot_um * y_um),
        ][:n_block]
        X = []
        for v in seeds:
            u = proj(v)
            for q in X:
                u = u - float(np.sum(q * u)) * q
            nrm = np.sqrt(float(np.sum(u * u)))
            if nrm > 1e-12:
                X.append(u / nrm)
        LX = [apply_L(v) for v in X]
        P, evals, rn = [], np.zeros(len(X)), 1.0
        for it in range(maxiter):
            k = len(X)
            M = np.array([[float(np.sum(X[i] * LX[j])) for j in range(k)] for i in range(k)])
            evals, evecs = linalg.eigh(0.5 * (M + M.T))
            X = [sum(evecs[j, i] * X[j] for j in range(k)) for i in range(k)]
            LX = [sum(evecs[j, i] * LX[j] for j in range(k)) for i in range(k)]
            R = [LX[i] - evals[i] * X[i] for i in range(k)]
            y_rmss = [float(np.sqrt(np.sum(y_arr**2 * np.sum(X[i]**2, axis=1)) / np.sum(X[i]**2))) for i in range(k)]
            core_idxs = [i for i in range(k) if y_rmss[i] < 0.60 * R_tf_um]
            ic = core_idxs[0] if core_idxs else 0
            rn = float(np.sqrt(np.sum(R[ic]**2)))
            if it >= 5 and rn < rtol:
                break
            basis, Lbasis, new_v = list(X), list(LX), []
            for c in ([apply_P(r) for r in R] + P):
                u = proj(c)
                for q in basis:
                    u = u - float(np.sum(q * u)) * q
                for q in new_v:
                    u = u - float(np.sum(q * u)) * q
                nrm = np.sqrt(float(np.sum(u * u)))
                if nrm > 1e-10:
                    new_v.append(u / nrm)
            if not new_v:
                break
            basis.extend(new_v)
            Lbasis.extend([apply_L(v) for v in new_v])
            m_b = len(basis)
            H = np.array([[float(np.sum(basis[i] * Lbasis[j])) for j in range(m_b)] for i in range(m_b)])
            _, ec = linalg.eigh(0.5 * (H + H.T))
            X = [sum(ec[j, i] * basis[j] for j in range(m_b)) for i in range(k)]
            LX = [sum(ec[j, i] * Lbasis[j] for j in range(m_b)) for i in range(k)]
            P = [sum(ec[j, i] * basis[j] for j in range(k, m_b)) for i in range(k)]
        y_rmss = [float(np.sqrt(np.sum(y_arr**2 * np.sum(X[i]**2, axis=1)) / np.sum(X[i]**2))) for i in range(len(X))]
        core_idxs = [i for i in range(len(X)) if y_rmss[i] < 0.60 * R_tf_um]
        ic = core_idxs[0] if core_idxs else 0
        return float(evals[ic]), y_rmss[ic], rn


# ==============================================================================
# 4. Full 3D Trapped TeGPE Solver + Matrix-Free 3D Block-LOBPCG Hessian
# ==============================================================================
class TrappedTeGPE3D:
    def __init__(self, Nx, Ny, Nz, Lx_um, Ly_um, Lz_um, V_func):
        self.Nx, self.Ny, self.Nz = int(Nx), int(Ny), int(Nz)
        self.Lx, self.Ly, self.Lz = Lx_um / L_Z0_UM, Ly_um / L_Z0_UM, Lz_um / L_Z0_UM
        self.dx, self.dy, self.dz = self.Lx / self.Nx, self.Ly / self.Ny, self.Lz / self.Nz
        self.dV = self.dx * self.dy * self.dz
        self.x = (np.arange(self.Nx) - self.Nx // 2) * self.dx
        self.y = (np.arange(self.Ny) - self.Ny // 2) * self.dy
        self.z = (np.arange(self.Nz) - self.Nz // 2) * self.dz
        self.X, self.Y, self.Z = np.meshgrid(self.x, self.y, self.z, indexing="ij")
        self.V_ext = V_func(self.X, self.Y, self.Z)
        kx = 2.0 * np.pi * fftfreq(self.Nx, d=self.dx)[:, None, None]
        ky = 2.0 * np.pi * fftfreq(self.Ny, d=self.dy)[None, :, None]
        kz = 2.0 * np.pi * rfftfreq(self.Nz, d=self.dz)[None, None, :]
        self.kx, self.ky, self.kz = kx, ky, kz
        self.T_k = 0.5 * (kx**2 + ky**2 + kz**2)
        self._kcache = {}

    def get_udd(self, alpha_deg, g_dd):
        key = round(float(alpha_deg), 6)
        if key not in self._kcache:
            self._kcache[key] = udd_slab_kernel(self.kx, self.ky, self.kz, self.Lz, alpha_deg, 1.0)
        return g_dd * self._kcache[key]

    def apply_H(self, psi, a_s_a0, alpha_deg, T_nK=60.0):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        Uk = self.get_udd(alpha_deg, g_dd)
        n = psi * psi
        s = (self.Nx, self.Ny, self.Nz)
        Tp = irfftn(self.T_k * rfftn(psi), s=s)
        Phi = irfftn(rfftn(n) * Uk, s=s)
        Veff = self.V_ext + g_s * n + Phi + gamma_Q * n * np.sqrt(np.maximum(n, 0.0)) + H_T_func(n, A_T, B_T)
        Hp = Tp + Veff * psi
        N = float(np.sum(n) * self.dV)
        mu = float(np.sum(psi * Hp) * self.dV / N)
        F = float((np.sum(psi * Tp) + np.sum(self.V_ext * n) + 0.5 * g_s * np.sum(n * n)
                   + 0.5 * np.sum(n * Phi) + 0.4 * gamma_Q * np.sum(n * n * np.sqrt(np.maximum(n, 0.0)))
                   + np.sum(f_T_func(n, A_T, B_T))) * self.dV)
        res = float(np.sum(np.abs(Hp - mu * psi)) / (np.sum(np.abs(mu * psi)) + 1e-30))
        return {"H_psi": Hp, "V_eff": Veff, "mu": mu, "F_per_N": F / N, "res_L1": res}

    def solve_pcg(self, psi0, N, a_s_a0, alpha_deg, T_nK=60.0, max_iter=180, tol_L1=2e-6, min_iter=8):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        Uk = self.get_udd(alpha_deg, g_dd)
        s = (self.Nx, self.Ny, self.Nz)
        psi = np.array(psi0, float, copy=True)
        psi *= np.sqrt(N / (np.sum(psi * psi) * self.dV))
        P_T_half = 1.0 / np.sqrt(1.5 + self.T_k)

        def eval_s(p):
            n = p * p
            Tp = irfftn(self.T_k * rfftn(p), s=s)
            Phi = irfftn(rfftn(n) * Uk, s=s)
            Veff = self.V_ext + g_s * n + Phi + gamma_Q * n * np.sqrt(np.maximum(n, 0.0)) + H_T_func(n, A_T, B_T)
            Hp = Tp + Veff * p
            mu = float(np.sum(p * Hp) * self.dV / N)
            F = float((np.sum(p * Tp) + np.sum(self.V_ext * n) + 0.5 * g_s * np.sum(n * n)
                       + 0.5 * np.sum(n * Phi) + 0.4 * gamma_Q * np.sum(n * n * np.sqrt(np.maximum(n, 0.0)))
                       + np.sum(f_T_func(n, A_T, B_T))) * self.dV)
            res = float(np.sum(np.abs(Hp - mu * p)) / (np.sum(np.abs(mu * p)) + 1e-30))
            return Hp, Veff, mu, F, res

        Hp, Veff, mu, F, res = eval_s(psi)
        d_prev = g_prev = Pg_prev = None
        for it in range(1, max_iter + 1):
            if it >= min_iter and res < tol_L1:
                break
            g = Hp - mu * psi
            P_V_inv = 1.0 / (1.5 + np.maximum(Veff - mu, 0.0))
            tmp = irfftn(rfftn(g) * P_T_half, s=s) * P_V_inv
            Pg = irfftn(rfftn(tmp) * P_T_half, s=s)
            Pg -= (np.sum(psi * Pg) * self.dV / N) * psi
            if d_prev is None or it % 35 == 0:
                d = -Pg
            else:
                beta = max(0.0, min(2.0, float(np.sum((g - g_prev) * Pg) / (np.sum(g_prev * Pg_prev) + 1e-30))))
                d = -Pg + beta * d_prev
                d -= (np.sum(psi * d) * self.dV / N) * psi
                if np.sum(g * d) >= 0.0:
                    d = -Pg
            dn = np.sqrt(float(np.sum(d * d) * self.dV))
            if dn < 1e-16:
                break
            du = d * (np.sqrt(N) / dn)
            slope = 2.0 * float(np.sum(g * du) * self.dV)
            theta = min(0.35, dn / np.sqrt(N))
            pt, Hpt, Vt, mut, Ft, rest = psi, Hp, Veff, mu, F, res
            for _ in range(12):
                p_c = np.cos(theta) * psi + np.sin(theta) * du
                Hp_c, V_c, mu_c, F_c, res_c = eval_s(p_c)
                if F_c <= F + 1e-4 * theta * slope:
                    pt, Hpt, Vt, mut, Ft, rest = p_c, Hp_c, V_c, mu_c, F_c, res_c
                    break
                theta *= 0.4
            g_prev, Pg_prev = g, Pg
            d_prev = d - (np.sum(pt * d) * self.dV / N) * pt
            psi, Hp, Veff, mu, F, res = pt, Hpt, Vt, mut, Ft, rest
        return psi, {"H_psi": Hp, "V_eff": Veff, "mu": mu, "F_per_N": F / N, "res_L1": res}

    def lobpcg_lowest(self, psi0, info0, a_s_a0, alpha_deg, T_nK=60.0, n_block=3, maxiter=40):
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        Uk = self.get_udd(alpha_deg, g_dd)
        n0 = psi0 * psi0
        psi_hat = psi0 / np.sqrt(float(np.sum(n0)))
        mu0 = info0["mu"]
        V_diag = ((info0["V_eff"] - mu0) + 2.0 * g_s * n0
                  + 3.0 * gamma_Q * n0 * np.sqrt(np.maximum(n0, 0.0))
                  + 2.0 * dHT_dn_times_n(n0, A_T, B_T))
        s = psi0.shape
        P_T_half = 1.0 / np.sqrt(1.0 + self.T_k)
        P_V_inv = 1.0 / (1.0 + np.maximum(info0["V_eff"] - mu0, 0.0))

        def proj(v):
            return v - float(np.sum(psi_hat * v)) * psi_hat
        def apply_L(v):
            return proj(irfftn(self.T_k * rfftn(v), s=s) + V_diag * v
                        + 2.0 * psi0 * irfftn(rfftn(psi0 * v) * Uk, s=s))
        def apply_P(r):
            return proj(irfftn(rfftn(irfftn(rfftn(r) * P_T_half, s=s) * P_V_inv) * P_T_half, s=s))

        rng = np.random.default_rng(7)
        y_um = self.Y * L_Z0_UM
        X = []
        for v in [psi0 * np.cos(1.9 * y_um), psi0 * np.sin(1.9 * y_um), psi0 * rng.standard_normal(s)][:n_block]:
            u = proj(v)
            for q in X:
                u = u - float(np.sum(q * u)) * q
            nrm = np.sqrt(float(np.sum(u * u)))
            if nrm > 1e-12:
                X.append(u / nrm)
        LX = [apply_L(v) for v in X]
        P, evals = [], np.zeros(len(X))
        for it in range(maxiter):
            k = len(X)
            M = np.array([[float(np.sum(X[i] * LX[j])) for j in range(k)] for i in range(k)])
            evals, evecs = linalg.eigh(0.5 * (M + M.T))
            X = [sum(evecs[j, i] * X[j] for j in range(k)) for i in range(k)]
            LX = [sum(evecs[j, i] * LX[j] for j in range(k)) for i in range(k)]
            R = [LX[i] - evals[i] * X[i] for i in range(k)]
            if it >= 5 and np.sqrt(float(np.sum(R[0]**2))) < 3e-3:
                break
            basis, Lbasis, new_v = list(X), list(LX), []
            for c in ([apply_P(r) for r in R] + P):
                u = proj(c)
                for q in basis:
                    u = u - float(np.sum(q * u)) * q
                for q in new_v:
                    u = u - float(np.sum(q * u)) * q
                nrm = np.sqrt(float(np.sum(u * u)))
                if nrm > 1e-10:
                    new_v.append(u / nrm)
            if not new_v:
                break
            basis.extend(new_v)
            Lbasis.extend([apply_L(v) for v in new_v])
            m = len(basis)
            H = np.array([[float(np.sum(basis[i] * Lbasis[j])) for j in range(m)] for i in range(m)])
            _, ec = linalg.eigh(0.5 * (H + H.T))
            X = [sum(ec[j, i] * basis[j] for j in range(m)) for i in range(k)]
            LX = [sum(ec[j, i] * Lbasis[j] for j in range(m)) for i in range(k)]
            P = [sum(ec[j, i] * basis[j] for j in range(k, m)) for i in range(k)]
        return evals, X, apply_L


def harmonic_trap_V(nu_x, nu_y, nu_z=150.0):
    gx, gy, gz = (nu_x / NU_Z0) ** 2, (nu_y / NU_Z0) ** 2, (nu_z / NU_Z0) ** 2
    return lambda X, Y, Z: 0.5 * (gx * X**2 + gy * Y**2 + gz * Z**2)


def flat_box_V(Lx_um, Ly_um, wall_w_um=0.6, V0=35.0, nu_z=150.0):
    hx, hy, w = 0.5 * Lx_um / L_Z0_UM, 0.5 * Ly_um / L_Z0_UM, wall_w_um / L_Z0_UM
    gz = (nu_z / NU_Z0) ** 2
    return lambda X, Y, Z: V0 * (1.0 - 0.5 * (1.0 - np.tanh((np.abs(X) - hx) / w))
                                 * 0.5 * (1.0 - np.tanh((np.abs(Y) - hy) / w))) + 0.5 * gz * Z**2


def power_box_V(L_um, p=8, V_edge=10.0, nu_z=150.0):
    R = 0.5 * L_um / L_Z0_UM
    gz = (nu_z / NU_Z0) ** 2
    return lambda X, Y, Z: np.minimum(V_edge * (np.minimum(np.abs(X)/R, 2.5)**p
                                                + np.minimum(np.abs(Y)/R, 2.5)**p), 120.0) + 0.5 * gz * Z**2


def main():
    t_start = time.perf_counter()
    print("=" * 88)
    print("PC-005721 VERIFICATION SUITE (164Dy 3D Finite-T TeGPE, Rev. 1)")
    print("=" * 88)

    # --------------------------------------------------------------------------
    # TEST 1: Thermal Potential Eq. (7) & Exact Helmholtz Free Energy f_T(n)
    # --------------------------------------------------------------------------
    print("\n[1] Microscopic Thermal Potential Eq. (7) & Exact Helmholtz Free Energy f_T(n)")
    for T_test, ref_n1e4 in [(60.0, 0.5414), (100.0, 1.1653)]:
        ht_n0 = float(ht_exact_integral(1e-8, 131.0, T_test))
        ht_n1e4 = float(ht_exact_integral(1e-4, 131.0, T_test))
        T_K = T_test * 1e-9
        lam_dB = np.sqrt(2.0 * np.pi * HBAR**2 / (M_DY * KB * T_K))
        g131 = 4.0 * np.pi * HBAR**2 * (131.0 * A0) / M_DY
        ht_analytic = (g131 * zeta(1.5) / lam_dB**3) / E_Z0
        rel_err = abs(ht_n0 - ht_analytic) / ht_analytic
        print(f"    T={T_test:5.1f} nK, a_s=131 a0: H_T(n->0)={ht_n0:.6f} hbar*wz0 "
              f"(analytic={ht_analytic:.6f}, rel_err={rel_err:.2e}; H_T(1e-4)={ht_n1e4:.4f})")
        assert rel_err < 1e-4 and abs(ht_n1e4 - ref_n1e4) < 2e-3

    _, _, _, A60, B60 = tegpe_couplings(95.0, 60.0)
    n_pts = np.array([0.5, 5.0, 40.0, 200.0])
    eps = 1e-6
    df_fd = (f_T_func(n_pts + eps, A60, B60) - f_T_func(n_pts - eps, A60, B60)) / (2.0 * eps)
    err_df = float(np.max(np.abs(df_fd - H_T_func(n_pts, A60, B60))))
    print(f"    Helmholtz identity max|df_T/dn - H_T(n)| = {err_df:.3e}  [PASS]")
    assert err_df < 1e-9

    # --------------------------------------------------------------------------
    # TEST 2: Exact Slab-Truncated Dipolar Kernel & alpha = 90 deg Flat Spectrum
    # --------------------------------------------------------------------------
    print("\n[2] Exact Slab-Truncated Dipolar Kernel (Z_c = L_z/2) vs Numerical Quadrature")
    Lz_test = 16.0 / L_Z0_UM
    Zc = 0.5 * Lz_test
    max_kerr = 0.0
    for alpha_t in [0.0, 30.0, 60.0, 80.0, 90.0]:
        rad = np.deg2rad(alpha_t)
        sa, ca = np.sin(rad), np.cos(rad)
        kx_t, ky_t, kz_t = 0.7, 1.3, 0.9
        kp = np.hypot(kx_t, ky_t)
        I_even, _ = integrate.quad(lambda z: np.cos(kz_t * z) * np.exp(-kp * z), 0.0, Zc, epsabs=1e-12, epsrel=1e-12)
        I_odd, _ = integrate.quad(lambda z: np.sin(kz_t * z) * np.exp(-kp * z), 0.0, Zc, epsabs=1e-12, epsrel=1e-12)
        u_quad = ((3.0 * ca**2 - 1.0)
                  + 3.0 * ((kx_t * sa / kp) ** 2 - ca**2) * kp * I_even
                  + 6.0 * sa * ca * (kx_t / kp) * kp * I_odd)
        u_closed = float(udd_slab_kernel(kx_t, ky_t, kz_t, Lz_test, alpha_t, 1.0))
        err = abs(u_closed - u_quad)
        max_kerr = max(max_kerr, err)
        print(f"    alpha={alpha_t:4.1f} deg: U_slab={u_closed:+.8f}, quad={u_quad:+.8f}, err={err:.2e}")
    assert max_kerr < 1e-12

    ky_arr = np.linspace(0.0, 5.0, 20)[:, None]
    kz_arr = np.linspace(-4.0, 4.0, 17)[None, :]
    err_flat = float(np.max(np.abs(udd_slab_kernel(np.zeros_like(ky_arr), ky_arr, kz_arr, Lz_test, 90.0, 1.0) + 1.0)))
    print(f"    alpha=90 deg flat-spectrum theorem max|U_slab(0,ky,kz) + g_dd| = {err_flat:.2e}  [PASS]")
    assert err_flat < 1e-14

    # --------------------------------------------------------------------------
    # TEST 3: Planar Bulk Landau Theory: Critical Density, Tricriticality & Ensemble Splitting
    # --------------------------------------------------------------------------
    print(f"\n[3] Planar Bulk Landau Theory: Critical Density, Tricriticality & Ensemble Splitting (Nz=64, t={time.perf_counter()-t_start:.1f}s)")
    p64 = PlanarUniform1D(Nz=64, Lz_um=16.0, nu_z=150.0)
    p1 = PlanarUniform1D(Nz=48, Lz_um=16.0, nu_z=150.0)

    n_crits = {}
    for T_val, n_lo, n_hi in [(0.0, 2200.0, 2450.0), (60.0, 1980.0, 2220.0), (100.0, 1620.0, 1850.0)]:
        def c3_of_n(n_val):
            r = p64.find_roton_spinodal(n_val, 0.0, T_nK=T_val, as_lo=96.0, as_hi=100.5, n_scan=2)
            return p64.landau_coefficients(r["unif"], r["ky_rot_dim"], r["phi1"], r["a_rot"], 0.0, T_nK=T_val)["c3_tri"]
        nc = optimize.brentq(c3_of_n, n_lo, n_hi, xtol=0.05)
        rc = p64.find_roton_spinodal(nc, 0.0, T_nK=T_val, as_lo=96.0, as_hi=100.5, n_scan=2)
        n_crits[T_val] = nc
        print(f"    alpha=0 deg, T={T_val:5.1f} nK: n_crit={nc:7.1f} um^-2 (n*a_dd^2={nc*(A_DD*1e6)**2:.4f}), a_crit={rc['a_rot']:.3f} a0")
    assert n_crits[100.0] < n_crits[60.0] < n_crits[0.0] and abs(n_crits[60.0] - 2105.3) < 2.0

    for n2D_v, T_v, ac_b, ag_b, ai_b in [
        (782.0,   0.0, (75.0, 77.5), (74.5, 77.0), (67.0, 70.0)),
        (782.0,  60.0, (74.5, 77.0), (74.0, 76.5), (65.5, 68.5)),
        (782.0, 100.0, (73.0, 75.8), (72.5, 75.2), (62.0, 65.0)),
        (1040.0, 60.0, (73.5, 76.0), (73.0, 75.5), (61.0, 64.0)),
    ]:
        def get_c4(alp, key):
            r = p64.find_roton_spinodal(n2D_v, alp, T_nK=T_v, as_lo=96.5, as_hi=102.5, n_scan=2)
            lc = p64.landau_coefficients(r["unif"], r["ky_rot_dim"], r["phi1"], r["a_rot"], alp, T_nK=T_v)
            assert abs((lc["c4_can"] - lc["c4_GC"]) - 0.5 * lc["kappa"] * (lc["dmu_dA2"] ** 2)) < 1e-12
            return lc[key]
        a_can = optimize.brentq(lambda a: get_c4(a, "c4_can"), ac_b[0], ac_b[1], xtol=1e-3)
        a_GC = optimize.brentq(lambda a: get_c4(a, "c4_GC"), ag_b[0], ag_b[1], xtol=1e-3)
        def da_dn(alp):
            rp = p64.find_roton_spinodal(n2D_v * 1.01, alp, T_nK=T_v, as_lo=96.5, as_hi=102.5, n_scan=2)["a_rot"]
            rm = p64.find_roton_spinodal(n2D_v * 0.99, alp, T_nK=T_v, as_lo=96.5, as_hi=102.5, n_scan=2)["a_rot"]
            return rp - rm
        a_inv = optimize.brentq(da_dn, ai_b[0], ai_b[1], xtol=1e-2)
        print(f"    n2D={n2D_v:6.1f}, T={T_v:5.1f} nK: alpha_TCP^can={a_can:6.3f} deg, alpha_TCP^GC={a_GC:6.3f} deg "
              f"(split=+{a_can-a_GC:.3f} deg), alpha_inv={a_inv:6.2f} deg")
        assert a_can > a_GC + 0.4

    print("    Apparent-continuity triangular points (arXiv:2610.28621 Fig. 5) -> strictly c3_tri != 0:")
    for label, n_v, alp_v, T_v, nz_v in [
        ("T=100 nK, alpha=20 deg",   782.0, 20.0, 100.0, 150.0),
        ("N=4e5 (~1100), alpha=15", 1100.0, 15.0,  60.0, 150.0),
        ("nu_z=100 Hz, alpha=0 deg", 782.0,  0.0,  60.0, 100.0),
    ]:
        p_loc = p64 if nz_v == 150.0 else PlanarUniform1D(Nz=64, Lz_um=20.0, nu_z=nz_v)
        rr = p_loc.find_roton_spinodal(n_v, alp_v, T_nK=T_v, as_lo=94.0, as_hi=100.5, n_scan=2)
        lc = p_loc.landau_coefficients(rr["unif"], rr["ky_rot_dim"], rr["phi1"], rr["a_rot"], alp_v, T_nK=T_v)
        print(f"      {label:26s}: a_rot={rr['a_rot']:6.3f} a0, c3_tri={lc['c3_tri']:+.5e} (!= 0 => 1st-order)")
        assert abs(lc["c3_tri"]) > 1e-2

    # --------------------------------------------------------------------------
    # TEST 4 (Request 1): alpha=90 deg Finite-L_x Wavelength & Shift Laws AT ONSET
    # --------------------------------------------------------------------------
    print(f"\n[4] alpha=90 deg Finite-L_x Onset Law: lambda_st ~ L_x^(2/3) & da ~ L_x^(-4/3) (t={time.perf_counter()-t_start:.1f}s)")
    a_ph = optimize.brentq(lambda a: p64.solve_uniform(1040.0, a, 90.0, T_nK=60.0)["lam0_min"], 94.0, 97.5, xtol=1e-6)
    u_ph = p64.solve_uniform(1040.0, a_ph, 90.0, T_nK=60.0)
    L0_ph = p64.build_L_plus(u_ph["psi0"], u_ph["mu"], 0.0, 0.0, a_ph, 90.0, T_nK=60.0)
    _, ev0 = linalg.eigh(L0_ph)
    phi0 = ev0[:, 0] / np.sqrt(np.sum(ev0[:, 0]**2) * p64.dz)
    if phi0[p64.Nz // 2] < 0:
        phi0 = -phi0
    _, g_dd_ph, _, _, _ = tegpe_couplings(a_ph, 60.0)
    I0 = float((np.sum(u_ph["psi0"] * phi0) * p64.dz) ** 2)
    C_dd = 3.0 * g_dd_ph * I0
    f0 = u_ph["psi0"] * phi0
    D1 = float(3.0 * g_dd_ph * np.sum(f0[:, None] * np.abs(p64.z[:, None] - p64.z[None, :]) * f0[None, :]) * (p64.dz**2))
    dl0_da = (p64.solve_uniform(1040.0, a_ph + 0.005, 90.0)["lam0_min"]
              - p64.solve_uniform(1040.0, a_ph - 0.005, 90.0)["lam0_min"]) / 0.01
    A_lam = (2.0 * np.pi / ((C_dd ** (1.0 / 3.0)) * (np.pi ** (2.0 / 3.0)))) * (L_Z0_UM ** (1.0 / 3.0))
    A_a = (1.5 * (C_dd ** (2.0 / 3.0)) * (np.pi ** (4.0 / 3.0)) / dl0_da) * (L_Z0_UM ** (4.0 / 3.0))
    B_a = (D1 * (np.pi ** 2) / dl0_da) * (L_Z0_UM ** 2)
    print(f"    Bulk phonon limit: a_ph={a_ph:.5f} a0, C_dd={C_dd:.3f}, D_1={D1:.3f}, dl0/da={dl0_da:.5f}")
    print(f"    Zero-free-parameter constants: A_lam={A_lam:.6f} um^(1/3), A_a={A_a:.2f} a0*um^(4/3), B_a={B_a:.1f} a0*um^2")

    idx_rev = (-np.arange(p64.Nz)) % p64.Nz
    for Lx_um, alo, ahi in [
        (8.0, 81.0, 85.0), (12.0, 85.0, 88.5), (16.0, 87.0, 90.0), (24.0, 88.5, 91.5),
        (36.0, 90.5, 93.0), (60.0, 92.0, 94.5), (120.0, 93.8, 95.3), (500.0, 95.2, 95.7), (1000.0, 95.5, 95.72)
    ]:
        kx_d = np.pi / (Lx_um / L_Z0_UM)
        rL = p64.find_roton_spinodal(1040.0, 90.0, T_nK=60.0, as_lo=alo, as_hi=ahi, n_scan=2, kx=kx_d)
        phi_on = rL["phi1"]
        z_par = float(np.sum(phi_on * phi_on[idx_rev]) * p64.dz)
        lam_on = rL["lambda_rot_um"]
        da_on = a_ph - rL["a_rot"]
        ky_ex = np.sqrt((C_dd ** (2.0 / 3.0)) * (kx_d ** (4.0 / 3.0)) - kx_d**2)
        lam_ex = 2.0 * np.pi / (ky_ex / L_Z0_UM)
        da_2t = A_a * (Lx_um ** (-4.0 / 3.0)) - B_a * (Lx_um ** (-2.0))
        print(f"    Lx={Lx_um:6.1f} um: a_spin={rL['a_rot']:8.4f} a0 (da={da_on:7.4f}, 2-term={da_2t:7.4f}), "
              f"lam={lam_on:7.3f} um (formula={lam_ex:7.3f}, ratio={lam_on/lam_ex:.4f}, lam/Lx^(2/3)={lam_on/Lx_um**(2/3):.4f}), z_par={z_par:+.2f}")
        if Lx_um == 8.0:
            assert z_par < -0.99, "L_x=8 um onset must be odd-z axial dipole mode"
        else:
            assert z_par > +0.99, f"L_x={Lx_um} um onset must be even-z"
            assert abs(lam_on / lam_ex - 1.0) < (0.025 if Lx_um <= 16.0 else 0.005)
        if Lx_um >= 500.0:
            assert abs(da_on / da_2t - 1.0) < 0.01
    print(f"    Lx=   inf um: a_ph  ={a_ph:8.4f} a0, k_y*=0.0000 um^-1 (pure phonon collapse)  [PASS]")

    # --------------------------------------------------------------------------
    # TEST 5 (Request 2): Weak-Trap Linear WKB/Airy Regime & Nonlocal O(nu_perp^2) Crossover
    # --------------------------------------------------------------------------
    print(f"\n[5] Weak-Trap Linear WKB/Airy Regime & Nonlocal Dipolar O(nu^2) Crossover (t={time.perf_counter()-t_start:.1f}s)")
    # 5a. Parameter-free microscopic WKB slopes (Nz=48)
    wkb_slopes = {}
    for alp_w, n_w in [(0.0, 782.0), (60.0, 965.0)]:
        rw = p1.find_roton_spinodal(n_w, alp_w, T_nK=60.0)
        uw, ar, kyr = rw["unif"], rw["a_rot"], rw["ky_rot_dim"]
        dk = 0.015
        l0 = float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], 0.0, kyr, ar, alp_w), subset_by_index=[0, 0])[0])
        Dy = (float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], 0.0, kyr + dk, ar, alp_w), subset_by_index=[0, 0])[0])
              + float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], 0.0, kyr - dk, ar, alp_w), subset_by_index=[0, 0])[0]) - 2 * l0) / dk**2
        Dx = 2.0 * (float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], dk, kyr, ar, alp_w), subset_by_index=[0, 0])[0]) - l0) / dk**2
        up = p1.solve_uniform(n_w, ar + 0.005, alp_w)
        um = p1.solve_uniform(n_w, ar - 0.005, alp_w)
        dl_da = (float(linalg.eigvalsh(p1.build_L_plus(up["psi0"], up["mu"], 0.0, kyr, ar + 0.005, alp_w), subset_by_index=[0, 0])[0])
                 - float(linalg.eigvalsh(p1.build_L_plus(um["psi0"], um["mu"], 0.0, kyr, ar - 0.005, alp_w), subset_by_index=[0, 0])[0])) / 0.01
        unp = p1.solve_uniform(n_w * 1.005, ar, alp_w)
        unm = p1.solve_uniform(n_w * 0.995, ar, alp_w)
        dl_dn = (float(linalg.eigvalsh(p1.build_L_plus(unp["psi0"], unp["mu"], 0.0, kyr, ar, alp_w), subset_by_index=[0, 0])[0])
                 - float(linalg.eigvalsh(p1.build_L_plus(unm["psi0"], unm["mu"], 0.0, kyr, ar, alp_w), subset_by_index=[0, 0])[0])) / (0.01 * n_w * L_Z0_UM**2)
        K_rp2 = (-dl_dn) * uw["kappa"]
        s_1d = (0.5 * np.sqrt(Dy * K_rp2) / dl_da) / NU_Z0
        s_2d = (0.5 * (np.sqrt(Dy * K_rp2) + np.sqrt(max(Dx, 0.0) * K_rp2)) / dl_da) / NU_Z0
        wkb_slopes[alp_w] = (ar, kyr / L_Z0_UM, dl_da, uw["kappa"], s_1d, s_2d)
        if alp_w == 0.0:
            print(f"    Microscopic WKB slope alpha= 0.0 deg (n2D=782): s_WKB^ring = {s_1d:.6f} a0/Hz (1D radial k-oscillator, NO factor of 2)")
        else:
            print(f"    Microscopic WKB slope alpha=60.0 deg (n2D=965): s_WKB^1D = {s_1d:.6f} a0/Hz (2D channel), s_WKB^2D = {s_2d:.6f} a0/Hz (3D pancake)")

    # 5b. Axisymmetric Bessel-DVR weak-trap sweep at alpha=0 deg (nu_perp = 28 -> 3.5 Hz)
    ar0, kr0_um, dlda0, kap0, s_ring0, _ = wkb_slopes[0.0]
    a0_nus, a0_rats = [], []
    print("    Axisymmetric Bessel-DVR spinodals at alpha=0 deg (n2D(0)=782, T=60 nK, Nz=48):")
    for nu_t, R_t, Nr_t, a_hi, a_lo in [
        (28.0,  24.0, 128, 92.10, 91.960),
        (14.0,  47.2, 128, 92.78, 92.715),
        ( 7.0, 100.3, 200, 93.01, 92.975),
        ( 5.0, 142.8, 280, 93.055, 93.030),
        ( 3.5, 206.6, 360, 93.090, 93.070),
    ]:
        sim0 = AxisymTeGPE(Nr=Nr_t, Nz=48, R_um=R_t, Lz_um=16.0, nu_perp=nu_t, nu_z=150.0)
        p_c, N_c = sim0.build_lda_guess(p1, 782.0, a_hi, 60.0)
        def cal_a0(a_val, N_g, p_g):
            for it_c in range(10):
                p_g, inf_g = sim0.solve_ground(N_g, a_val, 60.0, psi_init=p_g, max_iter=200 if it_c == 0 else 100, tol=2e-7)
                if abs(inf_g["n2D_0_um2"] - 782.0) < 0.03 and inf_g["res"] < 4e-7:
                    break
                N_g *= (782.0 / inf_g["n2D_0_um2"]) ** 1.35
            return N_g, p_g, inf_g
        N_c, p_hi, inf_hi = cal_a0(a_hi, N_c, p_c)
        ev_hi, _, rn_hi = sim0.lobpcg_localized_m(p_hi, inf_hi, a_hi, m=0, T_nK=60.0, k_rot_um=kr0_um, rtol=2e-4)
        N_c, p_lo, inf_lo = cal_a0(a_lo, N_c, p_hi)
        ev_lo, r_rms, rn_lo = sim0.lobpcg_localized_m(p_lo, inf_lo, a_lo, m=0, T_nK=60.0, k_rot_um=kr0_um, rtol=2e-4)
        a_sp = a_lo - ev_lo * (a_hi - a_lo) / (ev_hi - ev_lo)
        da_v = ar0 - a_sp
        rat_v = da_v / nu_t
        m_str = ""
        if nu_t == 14.0:
            ev1, _, _ = sim0.lobpcg_localized_m(p_lo, inf_lo, a_lo, m=1, T_nK=60.0, k_rot_um=kr0_um, rtol=2e-4)
            m_str = f", ev(m=0)-ev(m=1)={ev_lo - ev1:+.5f}"
            assert ev_lo < ev1, "m=0 must be strictly lowest azimuthal sector"
        print(f"      nu={nu_t:4.1f} Hz: n2D(0)={inf_lo['n2D_0_um2']:6.2f}, a_spin={a_sp:.5f} a0, "
              f"da/nu={rat_v:.5f} a0/Hz, r_rms={r_rms:.2f} um, ||R||={rn_lo:.1e}{m_str}")
        assert ev_lo > 0.0 and rn_lo < 3e-4 and abs(inf_lo["n2D_0_um2"] - 782.0) < 0.05
        if nu_t <= 14.0:
            a0_nus.append(nu_t)
            a0_rats.append(rat_v)
        if nu_t == 14.0:
            # Direct nonlocal dipolar O(nu^2) axial-squeezing + curvature check at a_rot
            _, g_dd0, _, _, _ = tegpe_couplings(ar0, 60.0)
            _, p_ar, inf_ar = cal_a0(ar0, N_c, p_hi)
            psi_r0 = sim0.interp_psi0_to_r(p_ar, np.array([0.0]))[0]
            Phi_r0 = sim0.interp_psi0_to_r(inf_ar["Phi"], np.array([0.0]))[0]
            dPhi_ax = Phi_r0 - 2.0 * g_dd0 * (psi_r0**2)
            p_mod = PlanarUniform1D(Nz=48, Lz_um=16.0, nu_z=150.0)
            p_mod.Vz = p_mod.Vz + (dPhi_ax - dPhi_ax[24])
            da_ax = ar0 - p_mod.find_roton_spinodal(782.0, 0.0, T_nK=60.0, as_lo=91.5, as_hi=94.0, n_scan=2)["a_rot"]
            n2d_r = np.sum(p_ar**2, axis=1) * sim0.dz / (L_Z0_UM**2)
            r_um = sim0.r * L_Z0_UM
            msk = (r_um > 2.0) & (r_um < 7.0)
            curv_rat = np.polyfit(r_um[msk]**2, n2d_r[msk], 1)[0] / (-0.5 * kap0 * (14.0 / NU_Z0)**2 / (L_Z0_UM**4))
            da_cv = s_ring0 * 14.0 * (np.sqrt(curv_rat) - 1.0)
            c2_mech = (da_ax + da_cv) / (14.0**2)
    c2_a0, s0_a0 = np.polyfit(a0_nus, a0_rats, 1)
    print(f"      Linear fit (nu=3.5..14 Hz): s_0 = {s0_a0:.5f} a0/Hz (s_WKB^ring={s_ring0:.5f}, err={(s0_a0-s_ring0)/s_ring0*100:+.2f}%), "
          f"c_2 = {c2_a0:.2e} vs nonlocal (axial+curv) = {c2_mech:.2e} a0/Hz^2")
    assert abs(s0_a0 - s_ring0) / s_ring0 < 0.015 and abs(c2_mech - c2_a0) / c2_a0 < 0.08

    # 5c. 2D (y, z) harmonic channel weak-trap sweep at alpha=60 deg (nu_y = 10 -> 1.8 Hz)
    ar60, kr60_um, _, _, s_1d60, _ = wkb_slopes[60.0]
    a60_nus, a60_rats = [], []
    print("    2D (y, z) harmonic channel spinodals at alpha=60 deg (n2D(0)=965, T=60 nK, Nz=48):")
    for nu_y, Ly_c, Ny_c, a_hi, a_lo in [
        (10.0, 108.0,  256, 98.720, 98.685),
        ( 5.0, 216.0,  512, 98.768, 98.750),
        ( 2.5, 432.0, 1024, 98.782, 98.773),
        ( 1.8, 600.0, 1280, 98.780, 98.771),
    ]:
        ry = nu_y / NU_Z0
        ch6 = Stripe2DSolver(Ny_c, 48, Ly_c, Lz_um=16.0, nu_z=150.0,
                             V_y_func=lambda y_um, r=ry: 0.5 * (r * y_um / L_Z0_UM)**2, sym_y=True)
        u0 = p1.solve_uniform(965.0, a_hi, 60.0, T_nK=60.0)
        R_tf = np.sqrt(2.0 * max(0.8, u0["mu"] - 0.9 * nu_y / 20.0)) / ry
        env = np.maximum(1.0 - (ch6.y / R_tf)**2, 0.0)
        env_s = np.where(env > 1e-4, env, 1e-4 * np.exp(-3.0 * np.maximum(np.abs(ch6.y) - R_tf, 0.0)))
        p_g = np.sqrt(965.0 * (L_Z0_UM**2) * env_s)[:, None] * (u0["psi0"] / np.sqrt(u0["n2D_dim"]))[None, :]
        N1 = float(np.sum(p_g**2) * ch6.dA)
        def cal_2d(a_val, N_cur, p_cur):
            for it_c in range(10):
                p_cur, inf_c = ch6.solve(p_cur, N_cur, a_val, 60.0, T_nK=60.0, max_iter=220 if it_c == 0 else 100, tol=2e-7)
                if abs(inf_c["n2D_0_um2"] - 965.0) < 0.03 and inf_c["res"] < 4e-7:
                    break
                N_cur *= (965.0 / inf_c["n2D_0_um2"]) ** 1.15
            return N_cur, p_cur, inf_c
        N1, p_hi, inf_hi = cal_2d(a_hi, N1, p_g)
        ev_hi, _, _ = ch6.lobpcg_localized_2d(p_hi, inf_hi, a_hi, 60.0, nu_y, R_tf * L_Z0_UM, k_rot_um=kr60_um, rtol=2e-4)
        N1, p_lo, inf_lo = cal_2d(a_lo, N1, p_hi)
        ev_lo, y_rms, rn_lo = ch6.lobpcg_localized_2d(p_lo, inf_lo, a_lo, 60.0, nu_y, R_tf * L_Z0_UM, k_rot_um=kr60_um, rtol=2e-4)
        a_sp = a_lo - ev_lo * (a_hi - a_lo) / (ev_hi - ev_lo)
        rat_v = (ar60 - a_sp) / nu_y
        print(f"      nu_y={nu_y:4.1f} Hz: n2D(0)={inf_lo['n2D_0_um2']:6.2f}, a_spin={a_sp:.5f} a0, "
              f"da/nu={rat_v:.5f} a0/Hz, y_rms={y_rms:.2f} um, ||R||={rn_lo:.1e}")
        assert ev_lo > 0.0 and rn_lo < 3e-4 and abs(inf_lo["n2D_0_um2"] - 965.0) < 0.05
        a60_nus.append(nu_y)
        a60_rats.append(rat_v)
    c2_60, s0_60 = np.polyfit(a60_nus[1:], a60_rats[1:], 1)
    print(f"      Linear fit (nu_y=1.8..5 Hz): s_0 = {s0_60:.5f} a0/Hz (s_WKB^1D={s_1d60:.5f}, err={(s0_60-s_1d60)/s_1d60*100:+.2f}%), c_2 = {c2_60:.2e} a0/Hz^2  [PASS]")
    assert abs(s0_60 - s_1d60) / s_1d60 < 0.015

    # --------------------------------------------------------------------------
    # TEST 6 (Request 3 — Bulk & 2D Box): Negative-Line-Tension Trench Ladder & Multi-Branch Reconciliation
    # --------------------------------------------------------------------------
    print(f"\n[6] Bulk Negative-Line-Tension Trench Theory & 2D Box Multi-Branch Reconciliation (t={time.perf_counter()-t_start:.1f}s)")
    # 6a. Nonlinear verification of analytical c4_can at alpha=60 deg
    r60 = p1.find_roton_spinodal(965.0, 60.0, T_nK=60.0, as_lo=97.0, as_hi=100.5, n_scan=2)
    lc60 = p1.landau_coefficients(r60["unif"], r60["ky_rot_dim"], r60["phi1"], r60["a_rot"], 60.0, T_nK=60.0)
    up6 = p1.solve_uniform(965.0, r60["a_rot"] + 0.002, 60.0)
    um6 = p1.solve_uniform(965.0, r60["a_rot"] - 0.002, 60.0)
    dc2_da = (float(np.linalg.eigvalsh(p1.build_L_plus(up6["psi0"], up6["mu"], 0.0, r60["ky_rot_dim"], r60["a_rot"] + 0.002, 60.0))[0])
              - float(np.linalg.eigvalsh(p1.build_L_plus(um6["psi0"], um6["mu"], 0.0, r60["ky_rot_dim"], r60["a_rot"] - 0.002, 60.0))[0])) / 0.004
    s_per = Stripe2DSolver(Ny=32, Nz=48, Ly_um=r60["lambda_rot_um"], Lz_um=16.0, nu_z=150.0)
    u_t = p1.solve_uniform(965.0, r60["a_rot"] - 0.01, 60.0)
    _, inf_st = s_per.solve(u_t["psi0"][None, :] * (1.0 + 0.05 * np.cos(2.0 * np.pi * s_per.Y / s_per.Ly)),
                            u_t["n2D_dim"] * s_per.Ly, r60["a_rot"] - 0.01, 60.0, max_iter=400, tol=1e-10)
    dF_num = inf_st["F_area"] - u_t["F_area"]
    dF_lan = -((dc2_da * 0.01) ** 2) / (4.0 * lc60["c4_can"])
    print(f"    alpha=60 deg Landau check (a_rot-a_s=0.01 a0): dF_num/dF_Landau = {dF_num/dF_lan:.5f} (>99% agreement)")
    assert abs(dF_num / dF_lan - 1.0) < 0.015

    # 6b. Bulk alpha=80 deg periodic-cell negative-line-tension ladder (L_cell = 5..65 um)
    bulk_Lc, bulk_aeq = [], []
    print("    Bulk alpha=80 deg (n2D=1040, T=60 nK) periodic-cell trench ladder:")
    for L_cell, Ny_b, a_pair in [(5.0, 48, (97.90, 98.10)), (12.5, 64, (98.35, 98.55)),
                                 (22.0, 96, (98.50, 98.65)), (40.0, 160, (98.58, 98.68)),
                                 (65.0, 224, (98.60, 98.72))]:
        sb = Stripe2DSolver(Ny=Ny_b, Nz=48, Ly_um=L_cell, Lz_um=16.0, nu_z=150.0, sym_y=True)
        u0_b = p1.solve_uniform(1040.0, a_pair[0], 80.0)
        y_um = sb.Y * L_Z0_UM
        # Localized single-trench seed at y=0 (tanh dip of width ~1.6 um)
        p_s = u0_b["psi0"][None, :] * np.sqrt(np.maximum(1.0 - 0.96 * np.exp(-(y_um / 1.6)**2), 0.01))
        p1_b, inf1 = sb.solve(p_s, u0_b["n2D_dim"] * sb.Ly, a_pair[0], 80.0, max_iter=260, tol=1e-7)
        dF1 = inf1["F_area"] - u0_b["F_area"]
        u2_b = p1.solve_uniform(1040.0, a_pair[1], 80.0)
        _, inf2 = sb.solve(p1_b, u2_b["n2D_dim"] * sb.Ly, a_pair[1], 80.0, max_iter=220, tol=1e-7)
        dF2 = inf2["F_area"] - u2_b["F_area"]
        aeq_b = a_pair[0] + (a_pair[1] - a_pair[0]) * (-dF1) / (dF2 - dF1)
        print(f"      L_cell={L_cell:4.1f} um: a_eq={aeq_b:.4f} a0 [bracket {a_pair[0]:.2f}->{a_pair[1]:.2f}: "
              f"dF={dF1:+.2e}->{dF2:+.2e}, C={inf1['C_z0']:.3f}->{inf2['C_z0']:.3f}]")
        assert dF1 < 0.0 and dF2 > 0.0 and inf1["C_z0"] > 0.85 and inf2["C_z0"] > 0.85
        bulk_Lc.append(L_cell)
        bulk_aeq.append(aeq_b)
    sl_b, a_tr_inf = np.polyfit(1.0 / np.array(bulk_Lc[2:]), np.array(bulk_aeq[2:]), 1)
    print(f"      Bulk 1/L_cell fit (22..65 um) -> isolated-trench threshold a_trench = {a_tr_inf:.4f} a0 (slope {sl_b:.2f} a0*um)")
    assert 98.69 < a_tr_inf < 98.76

    # 6c. 2D flat-bottom box alpha=60 deg (zero hysteresis) + alpha=80 deg multi-branch reconciliation
    Vy42 = lambda y_um: 35.0 * (1.0 - 0.5 * (1.0 - np.tanh((np.abs(y_um) - 21.0) / 0.6)))
    ch60 = Stripe2DSolver(160, 32, 56.0, Lz_um=16.0, nu_z=150.0, V_y_func=Vy42, sym_y=True)
    p0_42 = np.exp(-0.5 * ch60.Z**2) * 0.5 * (1.0 - np.tanh((np.abs(ch60.Y * L_Z0_UM) - 21.0) / 1.0))
    N1_60 = 965.0 * (L_Z0_UM**2) * (42.0 / L_Z0_UM)
    for _ in range(3):
        pu_60, inf_u60 = ch60.solve(p0_42, N1_60, 99.4, 60.0, max_iter=150, tol=1e-6)
        N1_60 *= (965.0 / inf_u60["n2D_0_um2"])
        p0_42 = pu_60
    mask42 = np.abs(ch60.y * L_Z0_UM) <= 12.6
    p_in60, _ = ch60.solve(pu_60, N1_60, 98.4, 60.0, max_iter=200, tol=1e-6)
    p_out60, _ = ch60.solve(pu_60 * np.sqrt(np.maximum(1.0 + 0.7 * np.cos(1.35 * ch60.Y * L_Z0_UM), 0.05)),
                            N1_60, 98.4, 60.0, max_iter=220, tol=1e-6)
    c_in60 = float((np.max(p_in60[mask42, 16]**2) - np.min(p_in60[mask42, 16]**2)) / (np.max(p_in60[mask42, 16]**2) + np.min(p_in60[mask42, 16]**2)))
    c_out60 = float((np.max(p_out60[mask42, 16]**2) - np.min(p_out60[mask42, 16]**2)) / (np.max(p_out60[mask42, 16]**2) + np.min(p_out60[mask42, 16]**2)))
    print(f"    2D box alpha=60 deg (L_y=42 um): C_in(98.4)={c_in60:.4f}, C_out(98.4)={c_out60:.4f}, |dC|={abs(c_out60-c_in60):.4f} (2nd-order, 0 hyst)")
    assert abs(c_out60 - c_in60) < 0.02 and c_in60 > 0.35

    print("    2D flat-bottom boxes alpha=80 deg (n2D(0)=1040, T=60 nK, Nz=48) competing trench branches:")
    box_aeq1 = []
    for Ly_b, Ny_b, branches in [
        (18.0, 112, [("1-trench (global)", [0.0], (98.45, 98.60))]),
        (28.0, 144, [("1-trench (global)", [0.0], (98.55, 98.68))]),
        (42.0, 192, [
            ("1-trench (global)", [0.0], (98.60, 98.70)),
            ("3-trench (4 stripes)", [-10.5, 0.0, 10.5], (98.35, 98.48)),
            ("6-trench cos(1.35y)", "cos1.35", (98.00, 98.20)),
        ]),
        (64.0, 256, [("1-trench (global)", [0.0], (98.62, 98.72))]),
    ]:
        Vy_b = lambda y_um, h=0.5*Ly_b: 35.0 * (1.0 - 0.5 * (1.0 - np.tanh((np.abs(y_um) - h) / 0.6)))
        ch_b = Stripe2DSolver(Ny_b, 48, Ly_b + 14.0, Lz_um=16.0, nu_z=150.0, V_y_func=Vy_b, sym_y=True)
        y_um_b = ch_b.Y * L_Z0_UM
        p_init = np.exp(-0.5 * ch_b.Z**2) * 0.5 * (1.0 - np.tanh((np.abs(y_um_b) - 0.5 * Ly_b) / 1.0))
        N1_b = 1040.0 * (L_Z0_UM**2) * (Ly_b / L_Z0_UM)
        for _ in range(5):
            pu_b, inf_ub = ch_b.solve(p_init, N1_b, 99.4, 80.0, max_iter=150, tol=1e-6)
            if abs(inf_ub["n2D_0_um2"] - 1040.0) < 0.08:
                break
            N1_b *= (1040.0 / inf_ub["n2D_0_um2"])
            p_init = pu_b
        msk_b = np.abs(ch_b.y * L_Z0_UM) <= 0.35 * Ly_b
        iz0 = ch_b.Nz // 2
        for br_name, spec, (a1, a2) in branches:
            _, iu1 = ch_b.solve(pu_b, N1_b, a1, 80.0, max_iter=160, tol=1e-6)
            _, iu2 = ch_b.solve(pu_b, N1_b, a2, 80.0, max_iter=160, tol=1e-6)
            if spec == "cos1.35":
                p_sd = pu_b * np.sqrt(np.maximum(1.0 + 0.7 * np.cos(1.35 * y_um_b), 0.05))
                p_sd, _ = ch_b.solve(p_sd, N1_b, 97.4, 80.0, max_iter=200, tol=1e-6)
            else:
                dip = np.ones_like(y_um_b)
                for yc in spec:
                    dip *= (1.0 - 0.96 * np.exp(-((y_um_b - yc) / 1.5)**2))
                p_sd = pu_b * np.sqrt(np.maximum(dip, 0.01))
                p_sd, _ = ch_b.solve(p_sd, N1_b, min(a1 - 0.25, 98.1), 80.0, max_iter=180, tol=1e-6)
            pm1, im1 = ch_b.solve(p_sd, N1_b, a1, 80.0, max_iter=220, tol=1e-6)
            pm2, im2 = ch_b.solve(pm1, N1_b, a2, 80.0, max_iter=200, tol=1e-6)
            d1, d2 = im1["F_per_N"] - iu1["F_per_N"], im2["F_per_N"] - iu2["F_per_N"]
            c1 = float((np.max(pm1[msk_b, iz0]**2) - np.min(pm1[msk_b, iz0]**2)) / (np.max(pm1[msk_b, iz0]**2) + np.min(pm1[msk_b, iz0]**2)))
            c2 = float((np.max(pm2[msk_b, iz0]**2) - np.min(pm2[msk_b, iz0]**2)) / (np.max(pm2[msk_b, iz0]**2) + np.min(pm2[msk_b, iz0]**2)))
            aeq_c = a1 + (a2 - a1) * (-d1) / (d2 - d1)
            print(f"      L_y={Ly_b:4.1f} um [{br_name:21s}]: a_eq={aeq_c:.4f} a0 "
                  f"[{a1:.2f}->{a2:.2f}: dF={d1:+.2e}->{d2:+.2e}, C={c1:.3f}->{c2:.3f}]")
            assert d1 < 0.0 and d2 > 0.0 and c1 > 0.85 and c2 > 0.85
            if br_name.startswith("1-trench"):
                box_aeq1.append((Ly_b, aeq_c))
    sl_bx, a_bx_inf = np.polyfit(1.0 / np.array([x[0] for x in box_aeq1[1:]]), np.array([x[1] for x in box_aeq1[1:]]), 1)
    print(f"      2D Box 1-trench 1/L_y fit (28..64 um) -> a_inf = {a_bx_inf:.4f} a0 (slope {sl_bx:.2f} a0*um, matches bulk a_trench={a_tr_inf:.4f} a0!)  [PASS]")
    assert abs(a_bx_inf - a_tr_inf) < 0.03

    # --------------------------------------------------------------------------
    # TEST 7 (Request 3 — 3D Trapped TeGPE): Surfboard, Rim Dichotomy & 3D Box Reconciliation
    # --------------------------------------------------------------------------
    print(f"\n[7] Full 3D Trapped TeGPE: Surfboard Baseline, Wall Dichotomy & 3D Box Reconciliation (t={time.perf_counter()-t_start:.1f}s)")
    # 7a. arXiv:2610.28621 surfboard (40,20,150) Hz, N=2e5, alpha=0 deg, T=60 nK
    sim_ref = TrappedTeGPE3D(64, 96, 32, 28.0, 56.0, 16.0, harmonic_trap_V(40.0, 20.0, 150.0))
    N_ref = 2.0e5
    sx, sy, sz = 4.0 / L_Z0_UM, 8.0 / L_Z0_UM, 1.0 / L_Z0_UM
    p_g = np.exp(-0.5 * ((sim_ref.X / sx) ** 2 + (sim_ref.Y / sy) ** 2 + (sim_ref.Z / sz) ** 2))
    psi_u93, inf_u93 = sim_ref.solve_pcg(p_g, N_ref, 93.0, 0.0, T_nK=60.0, max_iter=150, tol_L1=1.5e-6)
    n2d_ref = float(np.sum(psi_u93[32, 48, :] ** 2) * sim_ref.dz / (L_Z0_UM**2))
    ev93, modes93, apply_L93 = sim_ref.lobpcg_lowest(psi_u93, inf_u93, 93.0, 0.0, T_nK=60.0, n_block=3, maxiter=35)
    v_t = modes93[0]
    eps_h = 1e-6
    dH_fd = (sim_ref.apply_H(psi_u93 + eps_h * v_t, 93.0, 0.0, 60.0)["H_psi"]
             - sim_ref.apply_H(psi_u93 - eps_h * v_t, 93.0, 0.0, 60.0)["H_psi"]) / (2.0 * eps_h) - inf_u93["mu"] * v_t
    psi_hat = psi_u93 / np.sqrt(float(np.sum(psi_u93**2)))
    dH_fd -= float(np.sum(psi_hat * dH_fd)) * psi_hat
    err_3dL = float(np.linalg.norm(dH_fd - apply_L93(v_t)) / np.linalg.norm(apply_L93(v_t)))
    psi_u92, inf_u92 = sim_ref.solve_pcg(psi_u93, N_ref, 92.2, 0.0, T_nK=60.0, max_iter=130, tol_L1=2e-6)
    ev92, _, _ = sim_ref.lobpcg_lowest(psi_u92, inf_u92, 92.2, 0.0, T_nK=60.0, n_block=3, maxiter=35)
    a_spin_est = 92.2 - ev92[0] * (93.0 - 92.2) / (ev93[0] - ev92[0])
    print(f"    Surfboard ref (40,20,150) Hz, N=2e5, a=0, T=60 nK: n2D(0)={n2d_ref:.1f} um^-2")
    print(f"    3D Hessian FD error = {err_3dL:.2e}; lam_min(93.0)={ev93[0]:+.5f}, lam_min(92.2)={ev92[0]:+.5f} => a_spin^SF = {a_spin_est:.3f} a0")
    assert err_3dL < 1e-4 and 91.5 < a_spin_est < 92.2

    psi_m = psi_u93 * np.sqrt(np.maximum(1.0 + 0.5 * np.cos(2.0 * sim_ref.Y * L_Z0_UM) * np.cos(1.73 * sim_ref.X * L_Z0_UM), 0.05))
    psi_m91, _ = sim_ref.solve_pcg(psi_m, N_ref, 91.4, 0.0, T_nK=60.0, max_iter=160, tol_L1=3e-6)
    psi_m924, inf_m924 = sim_ref.solve_pcg(psi_m91, N_ref, 92.4, 0.0, T_nK=60.0, max_iter=150, tol_L1=3e-6)
    psi_m9285, inf_m9285 = sim_ref.solve_pcg(psi_m924, N_ref, 92.85, 0.0, T_nK=60.0, max_iter=150, tol_L1=3e-6)
    _, inf_u924 = sim_ref.solve_pcg(psi_u93, N_ref, 92.4, 0.0, T_nK=60.0, max_iter=110, tol_L1=2e-6)
    _, inf_u9285 = sim_ref.solve_pcg(psi_u93, N_ref, 92.85, 0.0, T_nK=60.0, max_iter=110, tol_L1=2e-6)
    dF_924, dF_9285 = inf_m924["F_per_N"] - inf_u924["F_per_N"], inf_m9285["F_per_N"] - inf_u9285["F_per_N"]
    a_eq_ref = 92.4 + 0.45 * (-dF_924) / (dF_9285 - dF_924)
    print(f"    Surfboard ref 3D free-energy crossing: dF(92.4)={dF_924:+.3e}, dF(92.85)={dF_9285:+.3e} => a_eq = {a_eq_ref:.3f} a0")
    assert dF_924 < 0.0 and dF_9285 > 0.0 and 92.4 < a_eq_ref < 92.95

    # 7b. 3D Box Wall-Profile Dichotomy at alpha=0 deg (steep tanh w=0.6 um vs quartic p=4)
    sim_steep = TrappedTeGPE3D(64, 64, 32, 34.0, 34.0, 16.0, flat_box_V(22.0, 22.0, wall_w_um=0.6))
    sim_soft = TrappedTeGPE3D(64, 64, 32, 36.0, 36.0, 16.0, power_box_V(22.0, p=4))
    p_box0 = np.exp(-0.5 * sim_steep.Z**2) * (np.abs(sim_steep.X * L_Z0_UM) < 11.0) * (np.abs(sim_steep.Y * L_Z0_UM) < 11.0) + 1e-4
    psi_st, _ = sim_steep.solve_pcg(p_box0, 782.0 * 22.0**2, 95.4, 0.0, T_nK=60.0, max_iter=140, tol_L1=3e-6)
    psi_sf, _ = sim_soft.solve_pcg(p_box0, 782.0 * 22.0**2 * 0.72, 95.4, 0.0, T_nK=60.0, max_iter=140, tol_L1=3e-6)
    n2d_st, n2d_sf = np.sum(psi_st**2, axis=2) * sim_steep.dz, np.sum(psi_sf**2, axis=2) * sim_soft.dz
    rim_st, rim_sf = float(np.max(n2d_st) / n2d_st[32, 32]), float(np.max(n2d_sf) / n2d_sf[32, 32])
    print(f"    3D Box rim pile-up at a_s=95.4 a0 (alpha=0, L=22 um): steep tanh (w=0.6) max/ctr = {rim_st:.3f} vs quartic (p=4) = {rim_sf:.3f}")
    assert rim_st > 4.0 and rim_sf < 2.0

    # 7c. 3D Flat-bottom box alpha=80 deg (24x24 um, calibrated n2D(0,0)=1040): BOTH 1-trench AND 2-trench brackets!
    sim_b80 = TrappedTeGPE3D(64, 64, 32, 36.0, 36.0, 16.0, flat_box_V(24.0, 24.0, wall_w_um=0.6))
    p_b0 = (np.exp(-0.5 * sim_b80.Z**2)
            * 0.5 * (1.0 - np.tanh((np.abs(sim_b80.X * L_Z0_UM) - 12.0) / 1.0))
            * 0.5 * (1.0 - np.tanh((np.abs(sim_b80.Y * L_Z0_UM) - 12.0) / 1.0)) + 1e-4)
    N_b80 = 503483.4
    pu_b80, _ = sim_b80.solve_pcg(p_b0, N_b80, 97.4, 80.0, T_nK=60.0, max_iter=150, tol_L1=2e-6)
    n2d_ctr_b80 = float(np.sum(pu_b80[32, 32, :]**2) * sim_b80.dz / (L_Z0_UM**2))
    assert abs(n2d_ctr_b80 - 1040.0) < 1.0, f"Uncalibrated 3D box central density: {n2d_ctr_b80}"
    unmod_3d = {}
    p_u_cur = pu_b80
    for a_u in [96.80, 96.60, 96.40]:
        p_u_cur, iu = sim_b80.solve_pcg(p_u_cur, N_b80, a_u, 80.0, T_nK=60.0, max_iter=140, tol_L1=2e-6)
        unmod_3d[a_u] = iu["F_per_N"]
    y_um_3d = sim_b80.y * L_Z0_UM
    Y_um_3d = sim_b80.Y * L_Z0_UM
    msk_3d = np.abs(y_um_3d) <= 0.28 * 24.0
    print(f"    3D Flat-bottom box alpha=80 deg (24x24 um, 64x64x32, n2D(0,0)={n2d_ctr_b80:.2f} um^-2):")
    for br_lbl, M_s, par_s, a_init, (a1, a2) in [
        ("1-trench at y=0 (global)", 2, -1, 95.80, (96.60, 96.80)),
        ("2-trench / 3-stripe",      3, +1, 95.80, (96.40, 96.60)),
    ]:
        k_s = 2.0 * np.pi * M_s / 24.0
        p_sd = pu_b80 * np.sqrt(np.maximum(1.0 + 0.90 * par_s * np.cos(k_s * Y_um_3d), 0.01))
        pm, _ = sim_b80.solve_pcg(p_sd, N_b80, a_init, 80.0, T_nK=60.0, max_iter=180, tol_L1=2e-6)
        pm1, im1 = sim_b80.solve_pcg(pm, N_b80, a1, 80.0, T_nK=60.0, max_iter=180, tol_L1=2e-6)
        pm2, im2 = sim_b80.solve_pcg(pm1, N_b80, a2, 80.0, T_nK=60.0, max_iter=180, tol_L1=2e-6)
        d1, d2 = im1["F_per_N"] - unmod_3d[a1], im2["F_per_N"] - unmod_3d[a2]
        n1_y = np.sum(pm1[32, :, :]**2, axis=1) * sim_b80.dz / (L_Z0_UM**2)
        n2_y = np.sum(pm2[32, :, :]**2, axis=1) * sim_b80.dz / (L_Z0_UM**2)
        c1 = float((np.max(n1_y[msk_3d]) - np.min(n1_y[msk_3d])) / (np.max(n1_y[msk_3d]) + np.min(n1_y[msk_3d])))
        c2 = float((np.max(n2_y[msk_3d]) - np.min(n2_y[msk_3d])) / (np.max(n2_y[msk_3d]) + np.min(n2_y[msk_3d])))
        aeq_3d = a1 + (a2 - a1) * (-d1) / (d2 - d1)
        print(f"      [{br_lbl:24s}]: a_eq={aeq_3d:.4f} a0 "
              f"[{a1:.2f}->{a2:.2f}: dF={d1:+.2e}->{d2:+.2e}, C_core={c1:.3f}->{c2:.3f}]")
        assert d1 < -1e-4 and d2 > 1e-4 and c1 > 0.90 and c2 > 0.90, "Must be strictly bracketed with high contrast at both endpoints!"

    # 7d. 3D 48x24 um rectangular flat-bottom box (96x64x32): isolates L_x demagnetization recovery!
    sim_48 = TrappedTeGPE3D(96, 64, 32, 60.0, 36.0, 16.0, flat_box_V(48.0, 24.0, wall_w_um=0.6))
    p_48_0 = (np.exp(-0.5 * sim_48.Z**2)
              * 0.5 * (1.0 - np.tanh((np.abs(sim_48.X * L_Z0_UM) - 24.0) / 1.0))
              * 0.5 * (1.0 - np.tanh((np.abs(sim_48.Y * L_Z0_UM) - 12.0) / 1.0)) + 1e-4)
    N_48 = 1005087.0
    pu_48, _ = sim_48.solve_pcg(p_48_0, N_48, 98.80, 80.0, T_nK=60.0, max_iter=150, tol_L1=2e-6)
    n2d_ctr_48 = float(np.sum(pu_48[48, 32, :]**2) * sim_48.dz / (L_Z0_UM**2))
    assert abs(n2d_ctr_48 - 1040.0) < 1.0, f"Uncalibrated 48x24 3D box central density: {n2d_ctr_48}"
    pu_48_2, iu_48_2 = sim_48.solve_pcg(pu_48, N_48, 98.40, 80.0, T_nK=60.0, max_iter=120, tol_L1=2e-6)
    _, iu_48_1 = sim_48.solve_pcg(pu_48_2, N_48, 98.20, 80.0, T_nK=60.0, max_iter=120, tol_L1=2e-6)
    k_s48 = 2.0 * np.pi * 2 / 24.0
    p_sd48 = pu_48 * np.sqrt(np.maximum(1.0 - 0.90 * np.cos(k_s48 * sim_48.Y * L_Z0_UM), 0.01))
    pm48, _ = sim_48.solve_pcg(p_sd48, N_48, 97.60, 80.0, T_nK=60.0, max_iter=180, tol_L1=2e-6)
    pm48_1, im48_1 = sim_48.solve_pcg(pm48, N_48, 98.20, 80.0, T_nK=60.0, max_iter=180, tol_L1=2e-6)
    pm48_2, im48_2 = sim_48.solve_pcg(pm48_1, N_48, 98.40, 80.0, T_nK=60.0, max_iter=180, tol_L1=2e-6)
    d1_48, d2_48 = im48_1["F_per_N"] - iu_48_1["F_per_N"], im48_2["F_per_N"] - iu_48_2["F_per_N"]
    msk_48 = np.abs(sim_48.y * L_Z0_UM) <= 0.28 * 24.0
    n1_48 = np.sum(pm48_1[48, :, :]**2, axis=1) * sim_48.dz / (L_Z0_UM**2)
    n2_48 = np.sum(pm48_2[48, :, :]**2, axis=1) * sim_48.dz / (L_Z0_UM**2)
    c1_48 = float((np.max(n1_48[msk_48]) - np.min(n1_48[msk_48])) / (np.max(n1_48[msk_48]) + np.min(n1_48[msk_48])))
    c2_48 = float((np.max(n2_48[msk_48]) - np.min(n2_48[msk_48])) / (np.max(n2_48[msk_48]) + np.min(n2_48[msk_48])))
    aeq_48 = 98.20 + 0.20 * (-d1_48) / (d2_48 - d1_48)
    print(f"    3D Flat-bottom box alpha=80 deg (48x24 um, 96x64x32, n2D(0,0)={n2d_ctr_48:.2f} um^-2):")
    print(f"      [1-trench at y=0 (global)]: a_eq={aeq_48:.4f} a0 "
          f"[98.20->98.40: dF={d1_48:+.2e}->{d2_48:+.2e}, C_core={c1_48:.3f}->{c2_48:.3f}]")
    assert d1_48 < -1e-4 and d2_48 > 1e-4 and c1_48 > 0.90 and c2_48 > 0.90 and aeq_48 > 98.30

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 88)
    print(f"ALL PC-005721 VERIFICATION CHECKS PASSED ({elapsed:.2f} s)")
    print("=" * 88)


if __name__ == "__main__":
    main()
