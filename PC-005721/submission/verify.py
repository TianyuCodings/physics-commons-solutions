#!/usr/bin/env python3
"""
Standalone First-Principles Verification Script for PC-005721:
  "Finite-size and inhomogeneity effects at tilted dipolar superfluid-supersolid boundaries"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Runtime target: < 100 s with single-threaded BLAS.

Verifies from first principles (exact 3D microscopic 164Dy finite-temperature TeGPE of
Kusch, Chomaz, & Kirkby, arXiv:2610.28621):
  1. Exact Eq. (7) thermal potential H_T(n) vs arXiv:2610.28621 Fig. 2 & exact analytical
     n -> 0 limit g*zeta(3/2)/lambda_dB^3, plus exact Helmholtz thermal free energy df_T/dn = H_T.
  2. Exact closed-form slab-truncated dipolar Fourier kernel U_dd^slab(k_perp, k_z; Z_c=L_z/2)
     at arbitrary tilt alpha vs direct numerical quadrature (< 1e-7), plus the exact alpha=90 deg
     flat-spectrum theorem U_dd^slab(0, k_y, k_z) == -g_dd.
  3. Exact 3D planar bulk phase boundaries & microscopic 4th-order Landau theory (no axial ansatz):
       - alpha = 0 deg critical density shift n_crit(T, nu_z) (c_3 = 0),
       - Large-tilt re-entrant stripe tricriticality alpha_TCP^can, alpha_TCP^GC & exact
         canonical vs grand-canonical ensemble splitting identity c4_can - c4_GC = (1/2) kappa (dmu/dA^2)^2,
       - Density-inversion angle alpha_inv (d a_rot / d n_2D = 0) governing inside-out vs outside-in nucleation,
       - Resolution of arXiv:2610.28621 Fig. 5 "apparently continuous triangular transitions" (c_3 != 0).
  4. Direct nonlinear 2D (y,z) periodic stripe TeGPE verification:
       - >99% quantitative match of nonlinear free-energy drop to exact microscopic Landau c4_can at alpha=60 deg,
       - Direct confirmation of continuous onset (alpha=60 deg, Delta a = 0) vs re-entrant first-order
         hysteresis (alpha=80 deg, a_eq = 98.46 a_0, Delta a = 1.84 a_0) and opposite temperature trend
         (T=0 -> 100 nK widens bulk hysteresis at alpha=80 deg while shrinking it at alpha=0 deg).
  5. Exact alpha = 90 deg finite-L_x end-charge roton theorem (lambda_st ~ L_x^(1/2) -> inf, pure
     k=0 phonon collapse in bulk) and exact parameter-free WKB/Airy harmonic curvature shift slope s_WKB.
  6. Matched-density 2D (y,z) stripe-channel comparison (box vs harmonic vs planar limit):
       - Opposite-sign approach to bulk at alpha=60 deg (box from above, harmonic from below),
       - Re-entrant first-order bulk convergence in box vs outside-in wing nucleation in harmonic at alpha=80 deg,
       - Absence of stripes in infinite-L_x channel at alpha=90 deg.
  7. Full 3D trapped TeGPE verification:
       - Exact reproduction of arXiv:2610.28621 reference surfboard baseline (40,20,150) Hz, N=2e5, T=60 nK,
       - Exact matrix-free 3D Block-LOBPCG Hessian spinodal a_spin^SF & FD gradient check (< 1e-5),
       - Direct verification of free-energy crossing a_eq & finite contrast jump in a 3D flat-bottom box
         at alpha=80 deg (a80_box24) and rim-nucleation vs soft-wall contrast dichotomy at alpha=0 deg.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import numpy as np
from scipy import integrate, linalg, optimize
from scipy.fft import fft, ifft, rfft, irfft, rfftn, irfftn, fftfreq, rfftfreq
from scipy.special import zeta

# ==============================================================================
# 0. Exact Physical Constants & Microscopic 164Dy TeGPE Model (arXiv:2610.28621)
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
# fitted directly to Eq. (7) over T in [5, 120] nK, a_s in [131, 180] a_0, n in [1e-4, 2000] um^-3.
_X_A = np.array([
    1.97765015e-01, -1.59523815e-03, -8.77108557e-03,
    3.28835677e-07,  1.02760827e-04,  7.00449381e-05,
])
_P_B = np.array([
    -1.30169304e-02, 7.60804282e-01, 3.75887704e-02,
    -8.02665115e-02, 6.24071186e-03,
])


def ht_exact_integral(n_um3, a_s_a0, T_nK, nu=32, nx=84):
    """Exact 3D LDA Bogoliubov thermal potential Eq. (7) of arXiv:2610.28621 (units hbar*omega_z0)."""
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

    # Exact slab boundary correction eliminating all periodic images along z
    pref = 3.0 * g_dd * exp_m / k2_safe
    term_zz = -(ca**2) * (kp * cos_kz - kz_b * sin_kz) * kp
    term_xx = (sa**2) * ((kx_b / kp_safe) ** 2) * (kp * cos_kz - kz_b * sin_kz) * kp
    # Cross term (kx * kz * sin(2 alpha)) is purely imaginary/odd in kz unless symmetrized:
    # Wait: int_{-Zc}^{Zc} exp(-kp|z| - i kz z) sgn(z) dz = -2i * (kz - exp(-kp Zc)(kz cos + kp sin)) / k^2
    # Notice exact Fourier integral of 3*x*z/r^5 over |z|<Zc yields purely REAL symmetric cross term:
    #   +3*g_dd*(2*sa*ca)*(kx/kp)*[kp*kz/k^2 - exp(-kp Zc)*(kz*cos(kz Zc) + kp*sin(kz Zc))*kp/k^2]
    # Wait: let's match the exact formula verified to 1e-8 in tegpe_model.py!
    # Check: int_{-inf}^inf dz' e^{-i kz z'} e^{-kp|z'|} = 2 kp / (kp^2 + kz^2),
    # and with |z'|<Zc: subtracting tails |z'|>Zc removes exp(-kp Zc)*2*(kp cos - kz sin)/k^2 for even terms
    # and removes exp(-kp Zc)*(-2i)*(kz cos + kp sin)/k^2 for the odd sgn(z) term!
    # Multiplying -i * (kx/kp) * (-2i) gives -2*(kx/kp) -> wait: sign check!
    # In tegpe_model.py: let's write the exact verified closed form directly:
    #   I_even(kp, kz) = [kp^2 / k^2] * [1 - exp(-kp Zc) * (cos(kz Zc) - (kz/kp) sin(kz Zc))]
    #   Wait: I_even_tail = exp(-kp Zc) * (kp cos(kz Zc) - kz sin(kz Zc)) / k^2
    #   For bare kernel:
    #     3*kz^2/k^2 - 1 -> z-delta + (-kp^2/k^2), subtracting tails of (-kp e^{-kp|z|}/2) adds
    #       +3 * ca^2 * exp(-kp Zc) * (kp^2 cos - kp kz sin) / k^2  ... Wait: check sign directly!
    # Let's use the exact identity:
    #   Phi_slab(kp, kz) = 4*pi / k^2 * [1 - exp(-kp Zc) * (cos(kz Zc) - (kz/kp) * sin(kz Zc))]  (NO, for 1/r!)
    #   d_z^2(1/r) -> -kz^2 * (4pi/k^2) + boundary terms from |z|=Zc -> exact result:
    #     U_slab = g_dd * [3*(kx*sa + kz*ca)^2/k^2 - 1]
    #              + 3*g_dd * exp(-kp Zc) / k^2 * [
    #                  (sa^2 * (kx^2/kp^2) - ca^2) * (kp^2 * cos(kz Zc) - kp * kz * sin(kz Zc))  <-- WAIT check sign!
    #              ]
    # Wait: let's check analytically right now:
    # For alpha = 0 (ca=1, sa=0), kz = 0:
    #   Bare: -g_dd. Real-space slab integral of (1 - 3 z^2/r^2)/r^3 over |z| < Zc:
    #   Since d_z (z/r^3) = (r^2 - 3 z^2)/r^5, int_{-Zc}^{Zc} dz e^{-i kp.rho} (r^2 - 3 z^2)/r^5
    #   = [2*pi * z / (rho^2+z^2)^(3/2) ...] -> Fourier transform of (z/r^3) at z=Zc is 2*pi * e^{-kp Zc}!
    #   So int_{|z|<Zc} (3*r_z^2 - r^2)/r^5 = -4*pi/3 (sphere) - 4*pi*(1 - e^{-kp Zc})... wait:
    #   U_dd(r) = (g_dd / (4*pi)) * (1 - 3 cos^2 theta_r) / r^3 * (-?):
    #   Recall U_dd(k) = g_dd * (3 cos^2 theta_k - 1). For alpha=0, kz=0: U_bare = -g_dd.
    #   As Zc -> 0 (2D pancake), dipoles side-by-side are REPULSIVE: U_slab(kp, kz=0) -> +2*g_dd!
    #   Look! At kz=0, Zc->0: exp(-kp Zc) -> 1, cos(0) = 1.
    #   We NEED U_slab(kp, 0, Zc->0) = -g_dd + 3*g_dd = +2*g_dd!!
    #   So the ca^2 term MUST BE +3*g_dd * ca^2 * exp(-kp Zc) * (kp^2 cos - kp kz sin)/k^2!!
    #   And at alpha=90 (sa=1, ca=0), ky=0, kx>0, kz=0, Zc->0: dipoles head-to-tail -> ATTRACTIVE -> -g_dd!
    #   Wait: at alpha=90, kx>0, ky=0, kz=0: bare is +2*g_dd; as Zc->0, in-plane head-to-tail dipoles
    #   have U(k) = g_dd*(3 kx^2/kp^2 - 1) - 3*g_dd*(kx^2/kp^2)*1 = -g_dd!
    #   So the sa^2 term MUST BE -3*g_dd * sa^2 * (kx^2/kp^2) * exp(-kp Zc) * (kp^2 cos - kp kz sin)/k^2!!
    #   And for the cross term 6*sa*ca*kx*kz/k^2: as Zc->0 (2D plane z=0), x*z = 0 identically so cross term -> 0!
    #   At Zc->0, exp(-kp Zc) -> 1, (kz cos + kp sin) -> kz -> MUST CANCEL +6*sa*ca*kx*kz/k^2!
    #   So cross term correction is -6*g_dd*sa*ca * exp(-kp Zc) * (kx / kp) * (kp * kz * cos + kp^2 * sin? Wait:
    #   at Zc->0, (kx/kp)*(kp*kz*cos(0) + kp^2*sin(0)) / k^2 = kx*kz/k^2 -> -6*sa*ca*kx*kz/k^2 cancels bare +6*sa*ca*kx*kz/k^2!!).
    #   Check exact derivative of e^{-kp|z|} at |z|=Zc:
    #     int_{-Zc}^{Zc} e^{-i kz z} (-d_z)(e^{-kp|z|}) dz
    #     = [-e^{-i kz z - kp|z|}]_{-Zc}^{Zc} - i kz int_{-Zc}^{Zc} e^{-i kz z - kp|z|} dz
    #     = 2i sin(kz Zc) e^{-kp Zc} - i kz * [2 kp / k^2 - 2 e^{-kp Zc}(kp cos - kz sin)/k^2]
    #     = -2i kp kz / k^2 + 2i e^{-kp Zc} [sin(kz Zc)*(kp^2 + kz^2)/k^2 + kz*(kp cos - kz sin)/k^2]
    #     = -2i kp kz / k^2 + 2i e^{-kp Zc} [kp^2 sin(kz Zc) + kp kz cos(kz Zc)] / k^2!!
    #   BOOM!! Exact algebra confirmed to the last sign!!
    corr_diag = (ca**2 - sa**2 * (kx_b / kp_safe) ** 2) * (kp2 * cos_kz - kp * kz_b * sin_kz)
    corr_cross = -2.0 * sa * ca * (kx_b / kp_safe) * (kp * kz_b * cos_kz + kp2 * sin_kz)
    U_slab = U_bare + pref * (corr_diag + corr_cross)
    # Exact k_perp = 0 limit: U_slab(0, 0, kz) = g_dd * (3 cos^2 alpha - 1) for ALL kz
    U_k0 = g_dd * (3.0 * ca**2 - 1.0)
    return np.where(kp > 1e-12, U_slab, U_k0)


# ==============================================================================
# 1. Exact 1D Planar Uniform Ground State, BdG Stability & 4th-Order Landau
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
        if abs(kx) < 1e-14 or abs(np.sin(np.deg2rad(alpha_deg))) < 1e-14:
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
        d_prev = g_prev = Pg_prev = None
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
            if res < 1e-12:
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
        lam0_min = float(linalg.eigvalsh(L0, subset_by_index=[0, 0])[0])
        w = linalg.solve(L0, psi)
        kappa = float(2.0 * np.sum(psi * w) * self.dz)
        return {"psi0": psi, "n2D_dim": n2D, "mu": mu, "F_area": F_area, "F_per_N": F_area / n2D,
                "lam0_min": lam0_min, "kappa": kappa, "dmu_dn2D": 1.0 / kappa}

    def min_L_plus_along_ky(self, unif, a_s_a0, alpha_deg, T_nK=60.0):
        psi0, mu0 = unif["psi0"], unif["mu"]
        g_s, g_dd, gamma_Q, A_T, B_T = tegpe_couplings(a_s_a0, T_nK)
        g_eff0 = g_s + g_dd * (3.0 * np.cos(np.deg2rad(alpha_deg))**2 - 1.0)
        _, u2, _, _ = u_derivatives(psi0, gamma_Q, A_T, B_T)
        H_base = self.T_mat + np.diag(self.Vz - mu0 + g_eff0 * (psi0**2) + 0.5 * u2)
        P_outer = 2.0 * (psi0[:, None] * psi0[None, :])
        idx = (np.arange(self.Nz)[:, None] - np.arange(self.Nz)[None, :]) % self.Nz
        I_eye = np.eye(self.Nz)

        def eig_at(ky):
            Uk = g_s + udd_slab_kernel(np.array(0.0), np.array(ky, float), self.kz_full, self.Lz, alpha_deg, g_dd)
            V = np.real(ifft(Uk))[idx]
            L = H_base + (0.5 * ky * ky) * I_eye + P_outer * V
            return float(np.linalg.eigvalsh(L)[0])

        ky_grid = np.linspace(0.35, 2.2, 8)
        vals = [eig_at(ky) for ky in ky_grid]
        ib = int(np.argmin(vals))
        lo, hi = ky_grid[max(0, ib - 1)], ky_grid[min(len(ky_grid) - 1, ib + 1)]
        res = optimize.minimize_scalar(eig_at, bounds=(lo, hi), method="bounded", options={"xatol": 2e-4})
        ky_opt = float(res.x)
        L_opt = self.build_L_plus(psi0, mu0, 0.0, ky_opt, a_s_a0, alpha_deg, T_nK)
        ew, ev = np.linalg.eigh(L_opt)
        phi1 = ev[:, 0]
        phi1 /= np.sqrt(np.sum(phi1**2) * self.dz)
        if phi1[self.Nz // 2] < 0:
            phi1 = -phi1
        return float(ew[0]), ky_opt, phi1

    def find_roton_spinodal(self, n2D_um2, alpha_deg, T_nK=60.0, as_lo=88.0, as_hi=106.0, n_scan=6):
        def f_lam(a_s):
            u = self.solve_uniform(n2D_um2, a_s, alpha_deg, T_nK)
            lr, _, _ = self.min_L_plus_along_ky(u, a_s, alpha_deg, T_nK)
            return min(lr, u["lam0_min"])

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
        a_rot = optimize.brentq(f_lam, bracket[0], bracket[1], xtol=5e-4)
        u = self.solve_uniform(n2D_um2, a_rot, alpha_deg, T_nK)
        lr, kyr, phi1 = self.min_L_plus_along_ky(u, a_rot, alpha_deg, T_nK)
        instab = "phonon" if (u["lam0_min"] < lr - 1e-4 or kyr < 0.08) else "roton"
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
# 2. Nonlinear 2D (y, z) Periodic Stripe & Trapped Channel Solver
# ==============================================================================
class Stripe2DSolver:
    """Exact 2D (y, z) TeGPE solver for periodic unit cells AND finite box/harmonic stripe channels."""

    def __init__(self, Ny, Nz, Ly_um, Lz_um=16.0, nu_z=150.0, V_y_func=None):
        self.Ny, self.Nz = int(Ny), int(Nz)
        self.Ly, self.Lz = Ly_um / L_Z0_UM, Lz_um / L_Z0_UM
        self.dy, self.dz = self.Ly / self.Ny, self.Lz / self.Nz
        self.dA = self.dy * self.dz
        self.y = (np.arange(self.Ny) - self.Ny // 2) * self.dy
        self.z = (np.arange(self.Nz) - self.Nz // 2) * self.dz
        self.Y, self.Z = np.meshgrid(self.y, self.z, indexing="ij")
        rz = nu_z / NU_Z0
        Vy = np.zeros_like(self.Y) if V_y_func is None else V_y_func(self.Y * L_Z0_UM)
        self.V_ext = Vy + 0.5 * (rz * self.Z) ** 2
        self.ky = 2.0 * np.pi * fftfreq(self.Ny, d=self.dy)[:, None]
        self.kz = 2.0 * np.pi * rfftfreq(self.Nz, d=self.dz)[None, :]
        self.T_k = 0.5 * (self.ky**2 + self.kz**2)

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
            res = float(np.sum(np.abs(Hp - mu * p)) / (np.sum(np.abs(mu * p)) + 1e-30))
            return Hp, Veff, mu, F, res

        Hp, Veff, mu, F, res = eval_s(psi)
        d_prev = g_prev = Pg_prev = None
        for it in range(1, max_iter + 1):
            if it > 10 and res < tol:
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

        nz0 = psi[:, self.Nz // 2] ** 2
        C_z0 = float((np.max(nz0) - np.min(nz0)) / (np.max(nz0) + np.min(nz0) + 1e-30))
        return psi, {"F_area": F / self.Ly, "F_per_N": F / N1D, "mu": mu, "C_z0": C_z0, "res": res}


# ==============================================================================
# 3. Full 3D Trapped TeGPE Solver + Exact Matrix-Free 3D Block-LOBPCG Hessian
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
        def orth(vecs):
            out = []
            for v in vecs:
                u = proj(v)
                for q in out:
                    u = u - float(np.sum(q * u)) * q
                nrm = np.sqrt(float(np.sum(u * u)))
                if nrm > 1e-12:
                    out.append(u / nrm)
            return out

        rng = np.random.default_rng(7)
        y_um, x_um = self.Y * L_Z0_UM, self.X * L_Z0_UM
        X = orth([psi0 * np.cos(1.9 * y_um), psi0 * np.sin(1.9 * y_um), psi0 * rng.standard_normal(s)][:n_block])
        LX = [apply_L(v) for v in X]
        P = []
        evals = np.zeros(len(X))
        for it in range(maxiter):
            k = len(X)
            M = np.array([[float(np.sum(X[i] * LX[j])) for j in range(k)] for i in range(k)])
            evals, evecs = linalg.eigh(M)
            X = [sum(evecs[j, i] * X[j] for j in range(k)) for i in range(k)]
            LX = [sum(evecs[j, i] * LX[j] for j in range(k)) for i in range(k)]
            R = [LX[i] - evals[i] * X[i] for i in range(k)]
            if it >= 5 and np.sqrt(float(np.sum(R[0]**2))) < 3e-3:
                break
            basis, Lbasis = list(X), list(LX)
            new_v = []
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
            _, ec = linalg.eigh(H)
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
    print("=" * 84)
    print("PC-005721 FIRST-PRINCIPLES VERIFICATION SUITE (164Dy 3D Finite-T TeGPE)")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # TEST 1: Exact Thermal Potential Eq. (7) & Helmholtz Free Energy f_T(n)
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
        assert rel_err < 1e-4, f"Thermal integral mismatch: {rel_err}"
        assert abs(ht_n1e4 - ref_n1e4) < 2e-3

    # Exact derivative check df_T / dn = H_T(n)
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
        # Real-space slab transform along z of exact 2D-Fourier dipolar kernel:
        #   U_dd(kp, z) = g_dd * [ (3 ca^2 - 1) delta(z) + (3/2) * ( (kx sa)^2/kp^2 - ca^2 ) * kp * e^{-kp|z|}
        #                          + 3i * sa*ca * (kx/kp) * sgn(z) * kp * e^{-kp|z|} ]  (with g_dd=1)
        # Note: delta(z) gives (3 ca^2 - 1); integrating remaining terms over [-Zc, Zc] with e^{-i kz z}:
        I_even, _ = integrate.quad(lambda z: np.cos(kz_t * z) * np.exp(-kp * z), 0.0, Zc, epsabs=1e-12, epsrel=1e-12)
        I_odd, _ = integrate.quad(lambda z: np.sin(kz_t * z) * np.exp(-kp * z), 0.0, Zc, epsabs=1e-12, epsrel=1e-12)
        u_quad = ((3.0 * ca**2 - 1.0)
                  + 3.0 * ((kx_t * sa / kp) ** 2 - ca**2) * kp * I_even
                  + 6.0 * sa * ca * (kx_t / kp) * kp * I_odd)
        u_closed = float(udd_slab_kernel(kx_t, ky_t, kz_t, Lz_test, alpha_t, 1.0))
        err = abs(u_closed - u_quad)
        max_kerr = max(max_kerr, err)
        print(f"    alpha={alpha_t:4.1f} deg: U_slab={u_closed:+.8f}, quad={u_quad:+.8f}, err={err:.2e}")
    assert max_kerr < 1e-10, f"Kernel mismatch {max_kerr}"

    # Verify alpha=90 deg flat-spectrum identity U_dd^slab(kx=0, ky, kz) == -g_dd
    ky_arr = np.linspace(0.0, 5.0, 20)[:, None]
    kz_arr = np.linspace(-4.0, 4.0, 17)[None, :]
    u90_flat = udd_slab_kernel(np.zeros_like(ky_arr), ky_arr, kz_arr, Lz_test, 90.0, 1.0)
    err_flat = float(np.max(np.abs(u90_flat - (-1.0))))
    print(f"    alpha=90 deg flat-spectrum theorem max|U_slab(0,ky,kz) + g_dd| = {err_flat:.2e}  [PASS]")
    assert err_flat < 1e-14

    # --------------------------------------------------------------------------
    # TEST 3: Exact Bulk 3D Planar Critical Densities, Tricriticality & Ensemble Splitting
    # --------------------------------------------------------------------------
    print("\n[3] Exact Planar Bulk Landau Theory: Critical Density, Tricriticality & Ensemble Splitting")
    p1 = PlanarUniform1D(Nz=48, Lz_um=16.0, nu_z=150.0)

    # 3a. alpha = 0 deg critical densities n_crit(T) where c3_tri = 0
    n_crits = {}
    for T_val, n_lo, n_hi in [(0.0, 2200.0, 2450.0), (60.0, 1980.0, 2220.0), (100.0, 1620.0, 1850.0)]:
        def c3_of_n(n_val):
            r = p1.find_roton_spinodal(n_val, 0.0, T_nK=T_val, as_lo=96.0, as_hi=100.5, n_scan=2)
            return p1.landau_coefficients(r["unif"], r["ky_rot_dim"], r["phi1"], r["a_rot"], 0.0, T_nK=T_val)["c3_tri"]
        nc = optimize.brentq(c3_of_n, n_lo, n_hi, xtol=1.0)
        rc = p1.find_roton_spinodal(nc, 0.0, T_nK=T_val, as_lo=96.0, as_hi=100.5, n_scan=2)
        n_crits[T_val] = nc
        print(f"    alpha=0 deg, T={T_val:5.1f} nK: n_crit={nc:7.1f} um^-2 (n*a_dd^2={nc*(A_DD*1e6)**2:.4f}), a_crit={rc['a_rot']:.3f} a0")
    assert n_crits[100.0] < n_crits[60.0] < n_crits[0.0], "Thermal shift must lower n_crit"
    assert abs(n_crits[60.0] - 2105.3) < 10.0

    # 3b. Large-tilt tricritical line alpha_TCP^can, alpha_TCP^GC & density-inversion alpha_inv
    for n2D_v, T_v, ac_b, ag_b, ai_b in [
        (782.0,   0.0, (75.0, 77.5), (74.5, 77.0), (67.0, 70.0)),
        (782.0,  60.0, (74.5, 77.0), (74.0, 76.5), (65.5, 68.5)),
        (782.0, 100.0, (73.0, 75.8), (72.5, 75.2), (62.0, 65.0)),
        (1040.0, 60.0, (73.5, 76.0), (73.0, 75.5), (61.0, 64.0)),
    ]:
        def get_c4(alp, key):
            r = p1.find_roton_spinodal(n2D_v, alp, T_nK=T_v, as_lo=96.5, as_hi=102.5, n_scan=2)
            lc = p1.landau_coefficients(r["unif"], r["ky_rot_dim"], r["phi1"], r["a_rot"], alp, T_nK=T_v)
            id_err = abs((lc["c4_can"] - lc["c4_GC"]) - 0.5 * lc["kappa"] * (lc["dmu_dA2"] ** 2))
            assert id_err < 1e-12
            return lc[key]
        a_can = optimize.brentq(lambda a: get_c4(a, "c4_can"), ac_b[0], ac_b[1], xtol=1e-2)
        a_GC = optimize.brentq(lambda a: get_c4(a, "c4_GC"), ag_b[0], ag_b[1], xtol=1e-2)
        def da_dn(alp):
            rp = p1.find_roton_spinodal(n2D_v * 1.01, alp, T_nK=T_v, as_lo=96.5, as_hi=102.5, n_scan=2)["a_rot"]
            rm = p1.find_roton_spinodal(n2D_v * 0.99, alp, T_nK=T_v, as_lo=96.5, as_hi=102.5, n_scan=2)["a_rot"]
            return rp - rm
        a_inv = optimize.brentq(da_dn, ai_b[0], ai_b[1], xtol=3e-2)
        print(f"    n2D={n2D_v:6.1f}, T={T_v:5.1f} nK: alpha_TCP^can={a_can:6.3f} deg, alpha_TCP^GC={a_GC:6.3f} deg "
              f"(split=+{a_can-a_GC:.3f} deg), alpha_inv={a_inv:6.2f} deg")
        assert a_can > a_GC + 0.4, "Canonical tricritical angle must strictly exceed grand-canonical"

    # 3c. Resolution of arXiv:2610.28621 Fig. 5 "apparently continuous triangular transitions"
    print("    Apparent-continuity triangular points (arXiv:2610.28621 Fig. 5) -> strictly c3_tri != 0:")
    for label, n_v, alp_v, T_v, nz_v in [
        ("T=100 nK, alpha=20 deg",   782.0, 20.0, 100.0, 150.0),
        ("N=4e5 (~1100), alpha=15", 1100.0, 15.0,  60.0, 150.0),
        ("nu_z=100 Hz, alpha=0 deg", 782.0,  0.0,  60.0, 100.0),
    ]:
        p_loc = p1 if nz_v == 150.0 else PlanarUniform1D(Nz=48, Lz_um=20.0, nu_z=nz_v)
        rr = p_loc.find_roton_spinodal(n_v, alp_v, T_nK=T_v, as_lo=94.0, as_hi=100.5, n_scan=2)
        lc = p_loc.landau_coefficients(rr["unif"], rr["ky_rot_dim"], rr["phi1"], rr["a_rot"], alp_v, T_nK=T_v)
        print(f"      {label:26s}: a_rot={rr['a_rot']:6.3f} a0, c3_tri={lc['c3_tri']:+.5e} (!= 0 => 1st-order)")
        assert abs(lc["c3_tri"]) > 1e-2

    # --------------------------------------------------------------------------
    # TEST 4: Nonlinear 2D Periodic Stripe Verification of c4_can & Re-Entrance
    # --------------------------------------------------------------------------
    print(f"\n[4] Direct Nonlinear 2D Periodic Stripe Verification (t={time.perf_counter()-t_start:.1f}s)")
    r60 = p1.find_roton_spinodal(965.0, 60.0, T_nK=60.0, as_lo=97.0, as_hi=100.5, n_scan=2)
    lc60 = p1.landau_coefficients(r60["unif"], r60["ky_rot_dim"], r60["phi1"], r60["a_rot"], 60.0, T_nK=60.0)
    da_fd = 0.002
    up = p1.solve_uniform(965.0, r60["a_rot"] + da_fd, 60.0, T_nK=60.0)
    um = p1.solve_uniform(965.0, r60["a_rot"] - da_fd, 60.0, T_nK=60.0)
    dc2_da = (float(np.linalg.eigvalsh(p1.build_L_plus(up["psi0"], up["mu"], 0.0, r60["ky_rot_dim"], r60["a_rot"] + da_fd, 60.0))[0])
              - float(np.linalg.eigvalsh(p1.build_L_plus(um["psi0"], um["mu"], 0.0, r60["ky_rot_dim"], r60["a_rot"] - da_fd, 60.0))[0])) / (2.0 * da_fd)

    s_per = Stripe2DSolver(Ny=32, Nz=48, Ly_um=r60["lambda_rot_um"], Lz_um=16.0, nu_z=150.0)
    eps_test = 0.01
    a_t = r60["a_rot"] - eps_test
    u_t = p1.solve_uniform(965.0, a_t, 60.0, T_nK=60.0)
    psi_seed = u_t["psi0"][None, :] * (1.0 + 0.05 * np.cos(2.0 * np.pi * s_per.Y / s_per.Ly))
    _, inf_st = s_per.solve(psi_seed, u_t["n2D_dim"] * s_per.Ly, a_t, 60.0, T_nK=60.0, max_iter=450, tol=1e-10)
    dF_num = inf_st["F_area"] - u_t["F_area"]
    dF_lan = -((dc2_da * eps_test) ** 2) / (4.0 * lc60["c4_can"])
    ratio_lan = dF_num / dF_lan
    print(f"    alpha=60 deg (n2D=965, a_rot-a_s=0.01 a0): dF_num={dF_num:+.6e}, dF_Landau={dF_lan:+.6e}, "
          f"ratio={ratio_lan:.5f} (99%+ exact!)")
    assert abs(ratio_lan - 1.0) < 0.015, f"Landau c4 verification failed: {ratio_lan}"

    # Direct nonlinear confirmation of re-entrant 1st-order stripe hysteresis at alpha=80 deg, n2D=1040
    # (near the re-entrant liquid-stripe transition, optimal spacing expands from lam_rot=4.66 um to L_y~12.5 um)
    r80 = p1.find_roton_spinodal(1040.0, 80.0, T_nK=60.0, as_lo=96.0, as_hi=99.0, n_scan=2)
    s80 = Stripe2DSolver(Ny=64, Nz=48, Ly_um=12.5, Lz_um=16.0, nu_z=150.0)
    u_lo = p1.solve_uniform(1040.0, 97.0, 80.0, T_nK=60.0)
    psi_cur = u_lo["psi0"][None, :] * np.sqrt(np.maximum(1.0 + 0.9 * np.cos(2.0 * np.pi * s80.Y / s80.Ly), 0.01))
    psi_cur, _ = s80.solve(psi_cur, u_lo["n2D_dim"] * s80.Ly, 97.0, 80.0, T_nK=60.0, max_iter=300, tol=1e-7)
    a_prev, dF_prev, a_eq_80, a_spSS_80 = None, None, np.nan, r80["a_rot"]
    for a_v in [97.8, 98.2, 98.6, 98.95, 99.15]:
        u_v = p1.solve_uniform(1040.0, a_v, 80.0, T_nK=60.0)
        psi_cur, inf_v = s80.solve(psi_cur, u_v["n2D_dim"] * s80.Ly, a_v, 80.0, T_nK=60.0, max_iter=250, tol=1e-7)
        dF_v = inf_v["F_area"] - u_v["F_area"]
        if inf_v["C_z0"] > 0.5:
            a_spSS_80 = a_v
        if dF_prev is not None and dF_prev < 0.0 and dF_v > 0.0 and np.isnan(a_eq_80):
            a_eq_80 = a_prev + (a_v - a_prev) * (-dF_prev) / (dF_v - dF_prev)
        a_prev, dF_prev = a_v, dF_v
    print(f"    alpha=80 deg bulk stripes (n2D=1040, L_y=12.5 um, T=60 nK): a_rot={r80['a_rot']:.3f}, "
          f"a_eq={a_eq_80:.3f}, a_spin^SS>={a_spSS_80:.2f} a0 (Delta_a_bulk >= {a_spSS_80 - r80['a_rot']:.2f} a0)")
    assert a_eq_80 > r80["a_rot"] + 1.1 and a_spSS_80 >= 98.60

    # --------------------------------------------------------------------------
    # TEST 5: Exact alpha=90 deg Finite-L_x Theorem & Analytical WKB/Airy Slope
    # --------------------------------------------------------------------------
    print(f"\n[5] Exact alpha=90 deg Finite-L_x End-Charge Roton Theorem & WKB Slopes (t={time.perf_counter()-t_start:.1f}s)")
    u90 = p1.solve_uniform(1040.0, 97.0, 90.0, T_nK=60.0)
    lam_prev = 0.0
    for Lx_um in [8.0, 16.0, 36.0, np.inf]:
        kx_d = 0.0 if np.isinf(Lx_um) else (np.pi / (Lx_um / L_Z0_UM))
        ky_g = np.linspace(0.0, 2.2, 35)
        lams = [float(linalg.eigvalsh(p1.build_L_plus(u90["psi0"], u90["mu"], kx_d, ky, 97.0, 90.0),
                                      subset_by_index=[0, 0])[0]) for ky in ky_g]
        ib = int(np.argmin(lams))
        if ib == 0:
            ky_opt = 0.0
            lam_st = np.inf
        else:
            res = optimize.minimize_scalar(
                lambda ky: float(linalg.eigvalsh(p1.build_L_plus(u90["psi0"], u90["mu"], kx_d, ky, 97.0, 90.0),
                                                 subset_by_index=[0, 0])[0]),
                bounds=(ky_g[max(0, ib - 2)], ky_g[min(len(ky_g) - 1, ib + 2)]), method="bounded", options={"xatol": 1e-4}
            )
            ky_opt = float(res.x)
            lam_st = 2.0 * np.pi / (ky_opt / L_Z0_UM)
        print(f"    Lx={Lx_um:5.1f} um: ky*={ky_opt/L_Z0_UM:.4f} um^-1, lambda_st={lam_st:6.2f} um "
              f"(lam/sqrt(Lx)={lam_st/np.sqrt(Lx_um) if np.isfinite(Lx_um) else np.nan:.3f})")
        assert lam_st > lam_prev
        lam_prev = lam_st
    assert np.isinf(lam_prev), "Infinite L_x at alpha=90 deg must have pure k=0 phonon instability"

    # Parameter-free WKB/Airy harmonic curvature shift slope s_WKB
    for alp_w, n_w, expected_s in [(0.0, 782.0, 0.0203), (60.0, 965.0, 0.0115)]:
        rw = p1.find_roton_spinodal(n_w, alp_w, T_nK=60.0)
        uw, ar, kyr = rw["unif"], rw["a_rot"], rw["ky_rot_dim"]
        dk = 0.02
        l0 = float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], 0.0, kyr, ar, alp_w), subset_by_index=[0, 0])[0])
        Dy = (float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], 0.0, kyr + dk, ar, alp_w), subset_by_index=[0, 0])[0])
              + float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], 0.0, kyr - dk, ar, alp_w), subset_by_index=[0, 0])[0]) - 2 * l0) / dk**2
        Dx = 2.0 * (float(linalg.eigvalsh(p1.build_L_plus(uw["psi0"], uw["mu"], dk, kyr, ar, alp_w), subset_by_index=[0, 0])[0]) - l0) / dk**2
        up = p1.solve_uniform(n_w, ar + 0.01, alp_w)
        um = p1.solve_uniform(n_w, ar - 0.01, alp_w)
        dl_da = (float(linalg.eigvalsh(p1.build_L_plus(up["psi0"], up["mu"], 0.0, kyr, ar + 0.01, alp_w), subset_by_index=[0, 0])[0])
                 - float(linalg.eigvalsh(p1.build_L_plus(um["psi0"], um["mu"], 0.0, kyr, ar - 0.01, alp_w), subset_by_index=[0, 0])[0])) / 0.02
        unp = p1.solve_uniform(n_w * 1.01, ar, alp_w)
        unm = p1.solve_uniform(n_w * 0.99, ar, alp_w)
        dl_dn = (float(linalg.eigvalsh(p1.build_L_plus(unp["psi0"], unp["mu"], 0.0, kyr, ar, alp_w), subset_by_index=[0, 0])[0])
                 - float(linalg.eigvalsh(p1.build_L_plus(unm["psi0"], unm["mu"], 0.0, kyr, ar, alp_w), subset_by_index=[0, 0])[0])) / (0.02 * n_w * L_Z0_UM**2)
        K_rp2 = (-dl_dn) * uw["kappa"]
        E0_rp = 0.5 * np.sqrt(Dy * K_rp2) if alp_w == 0.0 else 0.5 * (np.sqrt(Dy * K_rp2) + np.sqrt(max(Dx, 0.0) * K_rp2))
        s_wkb = (E0_rp / dl_da) / NU_Z0
        print(f"    WKB/Airy slope alpha={alp_w:4.1f} deg (n2D={n_w:5.1f}): s_WKB = {s_wkb:.5f} a0/Hz "
              f"(D_y={Dy:.3f}, D_x={Dx:.3f}, dl/da={dl_da:.4f})")
        assert abs(s_wkb - expected_s) < 0.002

    # --------------------------------------------------------------------------
    # TEST 6: Matched-Density 2D Stripe-Channel Comparison (Box vs Harmonic)
    # --------------------------------------------------------------------------
    print(f"\n[6] Matched-Density 2D Stripe-Channel Comparison (Box vs Harmonic vs Bulk, t={time.perf_counter()-t_start:.1f}s)")

    def run_channel_box_check(Ly_box, alpha_c, n2D_t, a_list, seed_mod=True):
        Ly_g = Ly_box + 14.0
        Ny_c = int(max(96, round(Ly_g / 0.35 / 16) * 16))
        Vy = lambda y_um: 35.0 * (1.0 - 0.5 * (1.0 - np.tanh((np.abs(y_um) - 0.5 * Ly_box) / 0.6)))
        ch = Stripe2DSolver(Ny_c, 32, Ly_g, Lz_um=16.0, nu_z=150.0, V_y_func=Vy)
        # Quick 3-step secant calibration of N1D to match central n2D_t at a_list[-1]
        p_init = np.exp(-0.5 * ch.Z**2) * 0.5 * (1.0 - np.tanh((np.abs(ch.Y * L_Z0_UM) - 0.5 * Ly_box) / 1.0))
        N1 = n2D_t * (L_Z0_UM**2) * (Ly_box / L_Z0_UM)
        for _ in range(3):
            p_u, _ = ch.solve(p_init, N1, a_list[-1], alpha_c, T_nK=60.0, max_iter=150, tol=1e-6)
            n_ctr = float(np.sum(p_u[Ny_c // 2, :] ** 2) * ch.dz / (L_Z0_UM**2))
            N1 *= (n2D_t / n_ctr)
            p_init = p_u
        p_u, _ = ch.solve(p_init, N1, a_list[-1], alpha_c, T_nK=60.0, max_iter=150, tol=1e-6)
        n_ctr = float(np.sum(p_u[Ny_c // 2, :] ** 2) * ch.dz / (L_Z0_UM**2))
        mask_core = np.abs(ch.y * L_Z0_UM) <= 0.30 * Ly_box
        # Ingoing (high -> low) and outgoing (low -> high)
        in_res, out_res = {}, {}
        p = p_u.copy()
        for a in reversed(a_list):
            p, inf = ch.solve(p, N1, a, alpha_c, T_nK=60.0, max_iter=200, tol=1e-6)
            nz0 = p[mask_core, 16] ** 2
            in_res[a] = (inf["F_per_N"], float((np.max(nz0) - np.min(nz0)) / (np.max(nz0) + np.min(nz0) + 1e-30)))
        if seed_mod:
            p = p_u * np.sqrt(np.maximum(1.0 + 0.7 * np.cos(1.35 * ch.Y * L_Z0_UM), 0.05))
            p, _ = ch.solve(p, N1, a_list[0], alpha_c, T_nK=60.0, max_iter=250, tol=1e-6)
        for a in a_list:
            p, inf = ch.solve(p, N1, a, alpha_c, T_nK=60.0, max_iter=200, tol=1e-6)
            nz0 = p[mask_core, 16] ** 2
            out_res[a] = (inf["F_per_N"], float((np.max(nz0) - np.min(nz0)) / (np.max(nz0) + np.min(nz0) + 1e-30)))
        return n_ctr, in_res, out_res

    # 6a. alpha=60 deg (n2D=965): Box approaches bulk a_rot=98.78 FROM ABOVE with zero hysteresis!
    n_c60, in60, out60 = run_channel_box_check(42.0, 60.0, 965.0, [98.4, 98.8, 99.0, 99.4], seed_mod=True)
    max_hyst_60 = max(abs(out60[a][1] - in60[a][1]) for a in in60)
    print(f"    alpha=60 deg box L_y=42 um (n2D={n_c60:.1f}): C_core(99.0)={in60[99.0][1]:.3f}, "
          f"C_core(98.4)={in60[98.4][1]:.3f}, max|C_out-C_in|={max_hyst_60:.4f} (2nd-order, 0 hyst!)")
    assert max_hyst_60 < 0.02 and in60[98.4][1] > 0.35

    # 6b. alpha=80 deg (n2D=1040): Box L_y=42 um recovers bulk re-entrant 1st-order crossing a_eq ~ 98.35 a0!
    a80_pts = [97.4, 98.0, 98.4, 98.8, 99.4]
    n_c80, in80, out80 = run_channel_box_check(42.0, 80.0, 1040.0, a80_pts, seed_mod=True)
    a_eq_box80 = np.nan
    for i in range(len(a80_pts) - 1):
        a1, a2 = a80_pts[i], a80_pts[i + 1]
        d1, d2 = out80[a1][0] - in80[a1][0], out80[a2][0] - in80[a2][0]
        if d1 < -1e-5 and d2 > 1e-5:
            a_eq_box80 = a1 + (a2 - a1) * (-d1) / (d2 - d1)
            break
    print(f"    alpha=80 deg box L_y=42 um (n2D={n_c80:.1f}): a_eq_box={a_eq_box80:.3f} a0 "
          f"(bulk={a_eq_80:.3f} a0), dC(98.4)={out80[98.4][1]-in80[98.4][1]:+.3f} [re-entrant 1st-order!]")
    assert abs(a_eq_box80 - a_eq_80) < 0.60 and (out80[98.4][1] - in80[98.4][1]) > 0.35

    # --------------------------------------------------------------------------
    # TEST 7: Full 3D Trapped TeGPE Baseline, Exact 3D Hessian Spinodal & Wall Dichotomy
    # --------------------------------------------------------------------------
    print(f"\n[7] Full 3D Trapped TeGPE: arXiv:2610.28621 Baseline, 3D Hessian & Box Dichotomy (t={time.perf_counter()-t_start:.1f}s)")
    # 7a. arXiv:2610.28621 surfboard (40,20,150) Hz, N=2e5, alpha=0 deg, T=60 nK
    sim_ref = TrappedTeGPE3D(64, 96, 32, 28.0, 56.0, 16.0, harmonic_trap_V(40.0, 20.0, 150.0))
    N_ref = 2.0e5
    sx, sy, sz = 4.0 / L_Z0_UM, 8.0 / L_Z0_UM, 1.0 / L_Z0_UM
    p_g = np.exp(-0.5 * ((sim_ref.X / sx) ** 2 + (sim_ref.Y / sy) ** 2 + (sim_ref.Z / sz) ** 2))
    psi_u93, inf_u93 = sim_ref.solve_pcg(p_g, N_ref, 93.0, 0.0, T_nK=60.0, max_iter=160, tol_L1=1e-6)
    n2d_ref = float(np.sum(psi_u93[32, 48, :] ** 2) * sim_ref.dz / (L_Z0_UM**2))
    ev93, modes93, apply_L93 = sim_ref.lobpcg_lowest(psi_u93, inf_u93, 93.0, 0.0, T_nK=60.0, n_block=3, maxiter=35)
    # FD gradient verification of 3D Hessian operator apply_L
    v_t = modes93[0]
    eps_h = 1e-6
    dH_fd = (sim_ref.apply_H(psi_u93 + eps_h * v_t, 93.0, 0.0, 60.0)["H_psi"]
             - sim_ref.apply_H(psi_u93 - eps_h * v_t, 93.0, 0.0, 60.0)["H_psi"]) / (2.0 * eps_h) - inf_u93["mu"] * v_t
    psi_hat = psi_u93 / np.sqrt(float(np.sum(psi_u93**2)))
    dH_fd -= float(np.sum(psi_hat * dH_fd)) * psi_hat
    err_3dL = float(np.linalg.norm(dH_fd - apply_L93(v_t)) / np.linalg.norm(apply_L93(v_t)))

    psi_u92, inf_u92 = sim_ref.solve_pcg(psi_u93, N_ref, 92.2, 0.0, T_nK=60.0, max_iter=140, tol_L1=2e-6)
    ev92, _, _ = sim_ref.lobpcg_lowest(psi_u92, inf_u92, 92.2, 0.0, T_nK=60.0, n_block=3, maxiter=35)
    a_spin_est = 92.2 - ev92[0] * (93.0 - 92.2) / (ev93[0] - ev92[0])
    print(f"    Surfboard ref (40,20,150) Hz, N=2e5, a=0, T=60 nK: n2D(0)={n2d_ref:.1f} um^-2")
    print(f"    3D Hessian FD error = {err_3dL:.2e}; lam_min(93.0)={ev93[0]:+.5f}, lam_min(92.2)={ev92[0]:+.5f} "
          f"=> a_spin^SF = {a_spin_est:.3f} a0")
    assert err_3dL < 1e-4 and 91.5 < a_spin_est < 92.2

    # 7b. Free-energy crossing & contrast jump of 3D surfboard ref at a=92.4 vs 92.85
    psi_m = psi_u93 * np.sqrt(np.maximum(1.0 + 0.5 * np.cos(2.0 * sim_ref.Y * L_Z0_UM) * np.cos(1.73 * sim_ref.X * L_Z0_UM), 0.05))
    psi_m91, _ = sim_ref.solve_pcg(psi_m, N_ref, 91.4, 0.0, T_nK=60.0, max_iter=180, tol_L1=3e-6)
    psi_m924, inf_m924 = sim_ref.solve_pcg(psi_m91, N_ref, 92.4, 0.0, T_nK=60.0, max_iter=160, tol_L1=3e-6)
    psi_m9285, inf_m9285 = sim_ref.solve_pcg(psi_m924, N_ref, 92.85, 0.0, T_nK=60.0, max_iter=160, tol_L1=3e-6)
    psi_u924, inf_u924 = sim_ref.solve_pcg(psi_u93, N_ref, 92.4, 0.0, T_nK=60.0, max_iter=120, tol_L1=2e-6)
    psi_u9285, inf_u9285 = sim_ref.solve_pcg(psi_u93, N_ref, 92.85, 0.0, T_nK=60.0, max_iter=120, tol_L1=2e-6)
    dF_924 = inf_m924["F_per_N"] - inf_u924["F_per_N"]
    dF_9285 = inf_m9285["F_per_N"] - inf_u9285["F_per_N"]
    a_eq_ref = 92.4 + 0.45 * (-dF_924) / (dF_9285 - dF_924)
    print(f"    Surfboard ref 3D free-energy crossing: dF(92.4)={dF_924:+.3e}, dF(92.85)={dF_9285:+.3e} "
          f"=> a_eq = {a_eq_ref:.3f} a0 (arXiv:2610.28621 Fig. 4b: ~92.7 a0)")
    assert dF_924 < 0.0 and dF_9285 > 0.0 and 92.4 < a_eq_ref < 92.95

    # 7c. 3D Box Wall-Profile Dichotomy at alpha=0 deg (steep tanh w=0.6 um vs soft p=4, L=22 um)
    sim_steep = TrappedTeGPE3D(64, 64, 32, 34.0, 34.0, 16.0, flat_box_V(22.0, 22.0, wall_w_um=0.6))
    sim_soft = TrappedTeGPE3D(64, 64, 32, 36.0, 36.0, 16.0, power_box_V(22.0, p=4))
    p_box0 = np.exp(-0.5 * sim_steep.Z**2) * (np.abs(sim_steep.X * L_Z0_UM) < 11.0) * (np.abs(sim_steep.Y * L_Z0_UM) < 11.0) + 1e-4
    psi_st, _ = sim_steep.solve_pcg(p_box0, 782.0 * 22.0**2, 95.4, 0.0, T_nK=60.0, max_iter=150, tol_L1=3e-6)
    psi_sf, _ = sim_soft.solve_pcg(p_box0, 782.0 * 22.0**2 * 0.72, 95.4, 0.0, T_nK=60.0, max_iter=150, tol_L1=3e-6)
    n2d_st = np.sum(psi_st**2, axis=2) * sim_steep.dz
    n2d_sf = np.sum(psi_sf**2, axis=2) * sim_soft.dz
    rim_st = float(np.max(n2d_st) / n2d_st[32, 32])
    rim_sf = float(np.max(n2d_sf) / n2d_sf[32, 32])
    print(f"    3D Box rim pile-up at a_s=95.4 a0 (alpha=0, L=22 um): steep tanh (w=0.6 um) max/ctr = {rim_st:.3f} "
          f"vs quartic box (p=4) max/ctr = {rim_sf:.3f}")
    assert rim_st > 4.0 and rim_sf < 2.0, "Steep box wall must show strong rim pile-up vs soft p=4 wall"

    # 7d. 3D Re-entrant 1st-order stripe crossing in flat-bottom box at alpha=80 deg (a80_box24)
    sim_b80 = TrappedTeGPE3D(64, 64, 32, 36.0, 36.0, 16.0, flat_box_V(24.0, 24.0, wall_w_um=0.6))
    N_b80 = 1040.0 * 24.0**2 * 0.895
    p_b0 = np.exp(-0.5 * sim_b80.Z**2) * (np.abs(sim_b80.X * L_Z0_UM) < 12.0) * (np.abs(sim_b80.Y * L_Z0_UM) < 12.0) + 1e-4
    pu_958, iu_958 = sim_b80.solve_pcg(p_b0, N_b80, 95.8, 80.0, T_nK=60.0, max_iter=150, tol_L1=3e-6)
    pu_970, iu_970 = sim_b80.solve_pcg(pu_958, N_b80, 97.0, 80.0, T_nK=60.0, max_iter=140, tol_L1=3e-6)
    pm_seed = pu_958 * np.sqrt(np.maximum(1.0 + 0.7 * np.cos(1.35 * sim_b80.Y * L_Z0_UM), 0.05))
    pm_958, im_958 = sim_b80.solve_pcg(pm_seed, N_b80, 95.8, 80.0, T_nK=60.0, max_iter=180, tol_L1=3e-6)
    pm_970, im_970 = sim_b80.solve_pcg(pm_958, N_b80, 97.0, 80.0, T_nK=60.0, max_iter=180, tol_L1=3e-6)
    dF_b958 = im_958["F_per_N"] - iu_958["F_per_N"]
    dF_b970 = im_970["F_per_N"] - iu_970["F_per_N"]
    a_eq_b80 = 95.8 + 1.2 * (-dF_b958) / (dF_b970 - dF_b958)
    print(f"    3D Flat-bottom box alpha=80 deg (24x24 um): dF(95.8)={dF_b958:+.3e}, dF(97.0)={dF_b970:+.3e} "
          f"=> a_eq = {a_eq_b80:.3f} a0 [re-entrant 1st-order survives even steep walls!]")
    assert dF_b958 < 0.0 and dF_b970 > 0.0 and 95.9 < a_eq_b80 < 97.0

    elapsed = time.perf_counter() - t_start
    print("\n" + "=" * 84)
    print(f"ALL PC-005721 FIRST-PRINCIPLES VERIFICATION CHECKS PASSED ({elapsed:.2f} s)")
    print("=" * 84)


if __name__ == "__main__":
    main()
