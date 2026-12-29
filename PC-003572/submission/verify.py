#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-003572 (issue #11740):
  "Quantum tunneling of classical sub-basin glass defects as a quantitative theory
   of cryogenic two-level systems"

Dependencies: Python 3 standard library, numpy, and scipy ONLY (zero numba, zero network).
Self-locates saved raw atomic configuration archives in `<script_dir>/data/`:
  - data/defect_2d_n400.npz   : 5 independent clean 2D N=400 defects (primary seed=41)
  - data/ensemble_3d_2d.npz   : 696 truly equilibrated 3D N=128 glasses (209 clean DWPs)
                                + 364 truly equilibrated 2D N=144 glasses (36 clean DWPs)

Verification coverage:
  Section 1: Engine FD & Swap-MC detailed-balance checks, Theorem 1 polar MEP,
             Theorem 2 closed-form Phi_{phi^4}(z), Theorem 3 symmetric & asymmetric
             2D exact-QM benchmarks, Theorem 4 direct re-minimized strain FD check.
  Section 2: 2D N=400 real-glass IR divergence & instanton sound-horizon cure:
             (2A) raw-coordinate recomputation of all 5 archived defects + defect-to-defect
             variation; (2B) platform-robust live 2D N=400 defect search from scratch.
  Section 3: (3A) 100% raw-coordinate force-balance, e_IS, amorphicity (Q_6, |psi_6|),
             and classical-DWP audit of all 1,060 glasses & 312 DWPs, plus full
             dN-dimensional RPI + continuum determinant + Theorem 4 raw-coordinate
             recomputation on a stratified audit subset (or all clean DWPs via --full-recompute);
             (3B) live fresh-machine 3D N=128 & 2D N=144 end-to-end smoke test.
  Section 4: Full 3D & 2D stability tables, microscopic STM L_th(T, t_exp) (replacing
             assumed constant 14), direct joint-window Pbar cross-checks, dielectric
             eta_dip sensitivity, 4000-resample independent-glass cluster-bootstrap 95% CIs,
             and quantitative assertions on all claimed results.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import sys
import time
import math
import argparse
import numpy as np
from scipy import integrate, optimize, linalg, sparse, special
from scipy.spatial import cKDTree
from scipy.sparse.linalg import eigsh
from scipy.interpolate import PchipInterpolator

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# ==============================================================================
# Fundamental CODATA SI Constants & Ninarello-Berthier-Coslovich Model Constants
# ==============================================================================
HBAR_SI = 1.054571817e-34   # J s
KB_SI   = 1.380649e-23      # J / K
AMU_SI  = 1.66053906660e-27 # kg
E_CHG   = 1.602176634e-19   # C
EPS0_SI = 8.8541878128e-12  # F / m
DEBYE   = 3.33564e-30       # C m

RC_CUT = 1.25
C0 = -28.0 / (RC_CUT ** 12)
C2 =  48.0 / (RC_CUT ** 14)
C4 = -21.0 / (RC_CUT ** 16)
NONADD_EPS = 0.2
SIGMA_MIN = 0.73
SIGMA_MAX = 1.62

MATERIALS = [
    {'name': 'Metallic (NiP/Zr)', 'sigma_m': 2.45e-10,  'eps_K': 2600.0, 'm_amu': 53.0,   'hb': 0.008,  'eps_r': None, 'q_star': 0.0},
    {'name': 'Oxide (a-SiO2)',    'sigma_m': 2.60e-10,  'eps_K': 2850.0, 'm_amu': 16.0,   'hb': 0.015,  'eps_r': 3.8,  'q_star': 1.0},
    {'name': 'Argon (vdW)',       'sigma_m': 3.405e-10, 'eps_K': 119.8,  'm_amu': 39.948, 'hb': 0.0296, 'eps_r': 1.6,  'q_star': 0.0},
]

# Precomputed Gauss-Legendre nodes/weights on [0, 30] for ultra-fast exact STM L_th(T, t_exp)
_GL_X, _GL_W = np.polynomial.legendre.leggauss(64)
_STM_XS = 15.0 * (_GL_X + 1.0)
_STM_WS = 15.0 * _GL_W
_STM_KER = (_STM_XS ** 2) / (np.cosh(0.5 * _STM_XS) ** 2)
_STM_TANH = np.tanh(0.5 * _STM_XS)
_STM_NORM = 2.0 * (np.pi ** 2) / 3.0


# ==============================================================================
# Core Analytical Functions (Theorems 1, 2, 3, 4 & Microscopic STM Integral)
# ==============================================================================
def phi_phi4(z):
    """Exact closed-form non-adiabatic phonon-bath crossover function (Theorem 2)."""
    z = np.asarray(z, dtype=float)
    out = np.ones_like(z)
    mask = z > 1e-12
    zm = z[mask]
    out[mask] = 1.0 - zm + 0.5 * zm * zm * special.polygamma(1, 1.0 + 0.5 * zm)
    return float(out) if out.ndim == 0 else out


def mobius_s5_and_derivs(xi, xi_ts):
    """Saddle-centered C^2-smooth switching function f(xi) = s5(eta(xi))."""
    xi_ts_c = float(np.clip(xi_ts, 0.15, 0.85))
    r = xi_ts_c / (1.0 - xi_ts_c)
    xi_arr = np.asarray(xi, dtype=float)
    in_mid = (xi_arr > 0.0) & (xi_arr < 1.0)
    xc = np.clip(xi_arr, 0.0, 1.0)
    D = xc + r * (1.0 - xc)
    eta = xc / D
    d_eta = r / (D * D)
    d2_eta = -2.0 * r * (1.0 - r) / (D * D * D)
    s5 = 6.0 * eta**5 - 15.0 * eta**4 + 10.0 * eta**3 - 0.5
    ds5 = 30.0 * (eta**2) * ((1.0 - eta) ** 2)
    d2s5 = 60.0 * eta * (1.0 - eta) * (1.0 - 2.0 * eta)
    f = np.where(xi_arr <= 0.0, -0.5, np.where(xi_arr >= 1.0, 0.5, s5))
    df = np.where(in_mid, ds5 * d_eta, 0.0)
    d2f = np.where(in_mid, d2s5 * (d_eta**2) + ds5 * d2_eta, 0.0)
    if np.ndim(xi) == 0:
        return float(f), float(df), float(d2f)
    return f, df, d2f


def min_image(dr, L):
    return dr - L * np.round(dr / L)


def generate_diameters(N, rng):
    u = (np.arange(N) + 0.5) / N
    rng.shuffle(u)
    smin_m2 = SIGMA_MIN ** (-2)
    smax_m2 = SIGMA_MAX ** (-2)
    return (smin_m2 - u * (smin_m2 - smax_m2)) ** (-0.5)


def pair_sigma_matrix(sig):
    si = sig[:, None]
    sj = sig[None, :]
    return 0.5 * (si + sj) * (1.0 - NONADD_EPS * np.abs(si - sj))


def com_projection_basis(N, dim):
    D_full = N * dim
    T = np.zeros((D_full, dim))
    for a in range(dim):
        T[a::dim, a] = 1.0 / np.sqrt(N)
    Q_full, _ = np.linalg.qr(T, mode='complete')
    return Q_full[:, dim:]


def tensor_invariants(G_ten, dim):
    tr = float(np.trace(G_ten))
    tr2 = float(np.sum(G_ten * G_ten))
    if dim == 3:
        gL2 = (tr * tr + 2.0 * tr2) / 15.0
        gT2 = (3.0 * tr2 - tr * tr) / 30.0
    else:
        gL2 = (tr * tr + 2.0 * tr2) / 8.0
        gT2 = 0.5 * tr2 - gL2
    return float(np.sqrt(max(gL2, 0.0))), float(np.sqrt(max(gT2, 0.0)))


def compute_stm_L_th(gL_SI, gT_SI, vL_SI, vT_SI, rho_SI, T_K=0.5, t_exp_s=1.0):
    """
    Microscopic STM one-phonon relaxation logarithmic cutoff L_th(T, t_exp)
    evaluated directly from computed (gamma_L, gamma_T, v_L, v_T, rho):
      C_p(T)/T = (pi^2 / 6) * k_B^2 * Pbar * L_th(T, t_exp).
    """
    A_ph = (gL_SI**2 / vL_SI**5 + 2.0 * gT_SI**2 / vT_SI**5) / (2.0 * np.pi * rho_SI * HBAR_SI**4)
    E = _STM_XS * (KB_SI * T_K)
    ratio = A_ph * (E ** 3) / _STM_TANH * t_exp_s
    ac = np.where(ratio > 1.0, np.arccosh(np.sqrt(np.maximum(ratio, 1.0))), 0.0)
    L_eff = float(np.dot(_STM_WS, _STM_KER * ac) / _STM_NORM)
    tau_peak = float(1.0 / max(A_ph * ((2.4 * KB_SI * T_K) ** 3) / np.tanh(1.2), 1e-300))
    return L_eff, tau_peak


def continuum_phonon_tail_action(gL_vir, gT_vir, vL, vT, rho, L_box, tau_b, dim=3):
    k_min = 2.0 * np.pi / L_box
    if dim == 3:
        k_D = (6.0 * np.pi**2 * rho) ** (1.0 / 3.0)
        ks_t = np.linspace(1e-6, k_min, 300)
        ks_f = np.linspace(1e-6, k_D, 800)
        dS_tail = (1.0 / (8.0 * np.pi**2 * rho)) * (
            (gL_vir**2 / vL**3) * np.trapezoid(ks_t * phi_phi4(vL * ks_t * tau_b), ks_t) +
            2.0 * (gT_vir**2 / vT**3) * np.trapezoid(ks_t * phi_phi4(vT * ks_t * tau_b), ks_t)
        )
        dS_full = (1.0 / (8.0 * np.pi**2 * rho)) * (
            (gL_vir**2 / vL**3) * np.trapezoid(ks_f * phi_phi4(vL * ks_f * tau_b), ks_f) +
            2.0 * (gT_vir**2 / vT**3) * np.trapezoid(ks_f * phi_phi4(vT * ks_f * tau_b), ks_f)
        )
        dS_FC = (k_D**2 / (16.0 * np.pi**2 * rho)) * (gL_vir**2 / vL**3 + 2.0 * gT_vir**2 / vT**3)
    else:
        k_D = np.sqrt(4.0 * np.pi * rho)
        ks_t = np.linspace(1e-6, k_min, 300)
        ks_f = np.linspace(1e-6, k_D, 800)
        dS_tail = (1.0 / (8.0 * np.pi * rho)) * (
            (gL_vir**2 / vL**3) * np.trapezoid(phi_phi4(vL * ks_t * tau_b), ks_t) +
            (gT_vir**2 / vT**3) * np.trapezoid(phi_phi4(vT * ks_t * tau_b), ks_t)
        )
        dS_full = (1.0 / (8.0 * np.pi * rho)) * (
            (gL_vir**2 / vL**3) * np.trapezoid(phi_phi4(vL * ks_f * tau_b), ks_f) +
            (gT_vir**2 / vT**3) * np.trapezoid(phi_phi4(vT * ks_f * tau_b), ks_f)
        )
        dS_FC = (k_D / (8.0 * np.pi * rho)) * (gL_vir**2 / vL**3 + gT_vir**2 / vT**3)
    return float(dS_tail), float(dS_full), float(dS_FC)


def global_steinhardt_Q6_3d(R, sig, L):
    """Global bond-orientational order Q_6 via exact Legendre addition theorem P_6(u_a . u_b)."""
    N = len(sig)
    iu, ju = np.triu_indices(N, k=1)
    dr = min_image(R[iu] - R[ju], L)
    r = np.linalg.norm(dr, axis=1)
    sig_ij = 0.5 * (sig[iu] + sig[ju]) * (1.0 - NONADD_EPS * np.abs(sig[iu] - sig[ju]))
    m = r < 1.25 * sig_ij
    u = dr[m] / r[m, None]
    # Include both directions (+u, -u); P_6 is even so (+u) alone gives identical average!
    c = u @ u.T
    c2 = c * c
    p6 = (231.0 * c2 * c2 * c2 - 315.0 * c2 * c2 + 105.0 * c2 - 5.0) / 16.0
    return float(np.sqrt(max(float(np.mean(p6)), 0.0)))


def global_hexatic_psi6_2d(R, sig, L):
    """Global 2D hexatic bond-orientational order |psi_6|."""
    N = len(sig)
    iu, ju = np.triu_indices(N, k=1)
    dr = min_image(R[iu] - R[ju], L)
    r = np.linalg.norm(dr, axis=1)
    sig_ij = 0.5 * (sig[iu] + sig[ju]) * (1.0 - NONADD_EPS * np.abs(sig[iu] - sig[ju]))
    m = r < 1.25 * sig_ij
    ang = np.arctan2(dr[m, 1], dr[m, 0])
    e6 = np.exp(6j * ang)
    return float(abs(np.mean(e6))) if len(e6) > 0 else 0.0


# ==============================================================================
# Atomistic Polydisperse Glass Engine (Pure NumPy/SciPy, d = 2 and d = 3)
# ==============================================================================
class PolydisperseGlass:
    def __init__(self, N, dim, rho=1.0, seed=42):
        self.N = N
        self.dim = dim
        self.rho = rho
        self.L = (N / rho) ** (1.0 / dim)
        self.V = self.L ** dim
        self.rng = np.random.default_rng(seed)
        self.sig = generate_diameters(N, self.rng)
        self.iu, self.ju = np.triu_indices(N, k=1)
        self._nl_skin = 0.36 if dim == 3 else 0.50
        self._nl_R_ref = None
        self.update_sigma_cache()

    def update_sigma_cache(self):
        self.sig_mat = pair_sigma_matrix(self.sig)
        self.rc_mat = RC_CUT * self.sig_mat
        self.rc2_mat = self.rc_mat ** 2
        self.inv_sig2 = 1.0 / (self.sig_mat ** 2)
        self.inv_sig2_u = self.inv_sig2[self.iu, self.ju]
        self.rc2_u = self.rc2_mat[self.iu, self.ju]
        self._nl_rc_max = RC_CUT * float(np.max(self.sig))
        self._nl_R_ref = None

    def _get_nl(self, R):
        if self._nl_R_ref is not None:
            disp = min_image(R - self._nl_R_ref, self.L)
            if float(np.max(np.sum(disp * disp, axis=1))) < (0.48 * self._nl_skin) ** 2:
                return self._nl_iu, self._nl_ju, self._nl_inv_sig2, self._nl_rc2
        R_wrap = np.mod(R, self.L)
        r_list = min(self._nl_rc_max + self._nl_skin, 0.499 * self.L)
        pairs = cKDTree(R_wrap, boxsize=self.L).query_pairs(r_list, output_type='ndarray')
        if len(pairs) == 0:
            iu = np.empty(0, dtype=np.intp)
            ju = np.empty(0, dtype=np.intp)
        else:
            iu, ju = pairs[:, 0], pairs[:, 1]
        self._nl_R_ref = R.copy()
        self._nl_iu, self._nl_ju = iu, ju
        self._nl_inv_sig2 = self.inv_sig2[iu, ju]
        self._nl_rc2 = self.rc2_mat[iu, ju]
        return iu, ju, self._nl_inv_sig2, self._nl_rc2

    def energy_and_grad(self, R, H_box=None):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        if H_box is None:
            if self.N > 90 and (self._nl_rc_max + self._nl_skin < 0.49 * self.L):
                iu, ju, inv_s2_all, rc2_all = self._get_nl(R)
            else:
                iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            dr = R[iu] - R[ju]
            dr -= self.L * np.round(dr / self.L)
        else:
            iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            H_inv = np.linalg.inv(H_box)
            S = R @ H_inv.T
            dS = S[iu] - S[ju]
            dS -= np.round(dS)
            dr = dS @ H_box.T

        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        if not np.any(mask):
            return 0.0, np.zeros((self.N, self.dim))
        r2_m, dr_m, inv_s2 = r2[mask], dr[mask], inv_s2_all[mask]
        x2 = r2_m * inv_s2
        inv_x2 = 1.0 / x2
        inv_x6 = inv_x2 * inv_x2 * inv_x2
        inv_x12 = inv_x6 * inv_x6
        U = float(np.sum(inv_x12 + C0 + C2 * x2 + C4 * x2 * x2))
        coeff = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        f_pair = coeff[:, None] * dr_m
        grad = np.zeros((self.N, self.dim))
        np.add.at(grad, iu[mask], f_pair)
        np.add.at(grad, ju[mask], -f_pair)
        return U, grad

    def energy_only(self, R):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        if self.N > 90 and (self._nl_rc_max + self._nl_skin < 0.49 * self.L):
            iu, ju, inv_s2_all, rc2_all = self._get_nl(R)
        else:
            iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
        dr = R[iu] - R[ju]
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        x2 = r2[mask] * inv_s2_all[mask]
        inv_x6 = (1.0 / x2) ** 3
        return float(np.sum(inv_x6 * inv_x6 + C0 + C2 * x2 + C4 * x2 * x2))

    def virial_stress(self, R):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        dr = R[self.iu] - R[self.ju]
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < self.rc2_u
        dr_m = dr[mask]
        x2 = r2[mask] * self.inv_sig2_u[mask]
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        coeff = 2.0 * self.inv_sig2_u[mask] * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        return np.einsum('p,pa,pb->ab', coeff, dr_m, dr_m) / self.V

    def hessian(self, R, H_box=None):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        if H_box is None:
            if self.N > 90 and (self._nl_rc_max + self._nl_skin < 0.49 * self.L):
                iu, ju, inv_s2_all, rc2_all = self._get_nl(R)
            else:
                iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            dr = R[iu] - R[ju]
            dr -= self.L * np.round(dr / self.L)
        else:
            iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            H_inv = np.linalg.inv(H_box)
            S = R @ H_inv.T
            dS = S[iu] - S[ju]
            dS -= np.round(dS)
            dr = dS @ H_box.T

        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        iu_m, ju_m, dr_m, inv_s2 = iu[mask], ju[mask], dr[mask], inv_s2_all[mask]
        x2 = r2[mask] * inv_s2
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        c1 = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        c2 = 4.0 * (inv_s2 ** 2) * (42.0 * inv_x12 * inv_x2 * inv_x2 + 2.0 * C4)
        d = self.dim
        eye_d = np.eye(d)[None, :, :]
        K = c1[:, None, None] * eye_d + c2[:, None, None] * (dr_m[:, :, None] * dr_m[:, None, :])
        H = np.zeros((self.N, d, self.N, d))
        np.add.at(H, (iu_m, slice(None), iu_m, slice(None)), K)
        np.add.at(H, (ju_m, slice(None), ju_m, slice(None)), K)
        H[iu_m, :, ju_m, :] -= K
        H[ju_m, :, iu_m, :] -= K
        return H.reshape(self.N * d, self.N * d)

    def elastic_moduli(self, R):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        d = self.dim
        dr = R[self.iu] - R[self.ju]
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < self.rc2_u
        iu_m, ju_m, dr_m, inv_s2 = self.iu[mask], self.ju[mask], dr[mask], self.inv_sig2_u[mask]
        x2 = r2[mask] * inv_s2
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        c1 = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        c2 = 4.0 * (inv_s2 ** 2) * (42.0 * inv_x12 * inv_x2 * inv_x2 + 2.0 * C4)
        evals, evecs = linalg.eigh(self.hessian(R), check_finite=False)
        inv_ev = np.where(evals > 1e-7, 1.0 / np.maximum(evals, 1e-12), 0.0)

        def shear_G(a, b):
            G_b = np.sum(c1 * dr_m[:, b]**2 + c2 * (dr_m[:, a] * dr_m[:, b])**2) / self.V
            xi_p = c2[:, None] * (dr_m[:, a] * dr_m[:, b])[:, None] * dr_m
            xi_p[:, a] += c1 * dr_m[:, b]
            Xi = np.zeros((self.N, d))
            np.add.at(Xi, iu_m, xi_p)
            np.add.at(Xi, ju_m, -xi_p)
            pr = evecs.T @ Xi.ravel()
            return G_b - np.sum(inv_ev * pr * pr) / self.V

        pairs = [(0, 1)] if d == 2 else [(0, 1), (0, 2), (1, 2)]
        G = float(np.mean([shear_G(a, b) for a, b in pairs]))
        dU_deps = float(np.sum(c1 * r2[mask]))
        P_press = -dU_deps / (d * self.V)
        d2U_b = float(np.sum(c1 * r2[mask] + c2 * (r2[mask] ** 2)))
        xi_d = (c1 + c2 * r2[mask])[:, None] * dr_m
        Xi_d = np.zeros((self.N, d))
        np.add.at(Xi_d, iu_m, xi_d)
        np.add.at(Xi_d, ju_m, -xi_d)
        prd = evecs.T @ Xi_d.ravel()
        K = float(((d2U_b - np.sum(inv_ev * prd * prd)) - (d - 1.0) * dU_deps) / (d * d * self.V))
        M_L = K + (2.0 * (d - 1.0) / d) * G
        return {'G': G, 'K': K, 'M_L': M_L, 'P': float(P_press),
                'v_T': float(np.sqrt(max(G, 1e-12) / self.rho)),
                'v_L': float(np.sqrt(max(M_L, 1e-12) / self.rho))}

    def single_particle_energy(self, R, i, pos_i=None, sig_i=None, exclude_j=None):
        pi = R[i] if pos_i is None else pos_i
        dr = R - pi
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        if sig_i is None:
            rc2 = self.rc2_mat[i]
            inv_s2 = self.inv_sig2[i]
        else:
            s_ij = 0.5 * (sig_i + self.sig) * (1.0 - NONADD_EPS * np.abs(sig_i - self.sig))
            rc2 = (RC_CUT * s_ij) ** 2
            inv_s2 = 1.0 / (s_ij ** 2)
        mask = (r2 < rc2)
        mask[i] = False
        if exclude_j is not None:
            mask[exclude_j] = False
        if not np.any(mask):
            return 0.0
        x2 = r2[mask] * inv_s2[mask]
        inv_x6 = (1.0 / x2) ** 3
        return float(np.sum(inv_x6 * inv_x6 + C0 + C2 * x2 + C4 * x2 * x2))

    def init_random_config(self):
        n_side = int(np.ceil(self.N ** (1.0 / self.dim)))
        g1 = (np.arange(n_side) + 0.5) * (self.L / n_side)
        if self.dim == 2:
            gx, gy = np.meshgrid(g1, g1, indexing='ij')
            pts = np.column_stack([gx.ravel(), gy.ravel()])[:self.N]
        else:
            gx, gy, gz = np.meshgrid(g1, g1, g1, indexing='ij')
            pts = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])[:self.N]
        return (pts + 0.1 * (self.L / n_side) * self.rng.standard_normal(pts.shape)) % self.L

    def swap_mc_equilibrate(self, R, T, n_sweeps=60, p_swap=0.2):
        R = np.array(R, dtype=float).copy()
        beta = 1.0 / T
        step_size = min(0.35, 0.15 * np.sqrt(T / 0.1))
        n_moves = n_sweeps * self.N
        acc_d = tot_d = 0
        L_box = self.L
        for m in range(n_moves):
            if self.rng.random() < p_swap:
                i = int(self.rng.integers(0, self.N))
                j = int(self.rng.integers(0, self.N - 1))
                if j >= i:
                    j += 1
                si, sj = self.sig[i], self.sig[j]
                if abs(si - sj) < 1e-12:
                    continue
                e_old = (self.single_particle_energy(R, i, exclude_j=j) +
                         self.single_particle_energy(R, j, exclude_j=i))
                e_new = (self.single_particle_energy(R, i, sig_i=sj, exclude_j=j) +
                         self.single_particle_energy(R, j, sig_i=si, exclude_j=i))
                dE = e_new - e_old
                if dE <= 0.0 or self.rng.random() < math.exp(-beta * dE):
                    self.sig[i], self.sig[j] = sj, si
                    for idx in (i, j):
                        sr = 0.5 * (self.sig[idx] + self.sig) * (1.0 - NONADD_EPS * np.abs(self.sig[idx] - self.sig))
                        self.sig_mat[idx, :] = self.sig_mat[:, idx] = sr
                        self.rc2_mat[idx, :] = self.rc2_mat[:, idx] = (RC_CUT * sr) ** 2
                        self.inv_sig2[idx, :] = self.inv_sig2[:, idx] = 1.0 / (sr ** 2)
            else:
                i = int(self.rng.integers(0, self.N))
                tot_d += 1
                e_old = self.single_particle_energy(R, i)
                pos_new = (R[i] + step_size * (2.0 * self.rng.random(self.dim) - 1.0)) % L_box
                dE = self.single_particle_energy(R, i, pos_i=pos_new) - e_old
                if dE <= 0.0 or self.rng.random() < math.exp(-beta * dE):
                    R[i] = pos_new
                    acc_d += 1
            if m > 0 and m == (n_moves // 5) and tot_d > 0:
                rate = acc_d / tot_d
                if rate < 0.25:
                    step_size *= 0.7
                elif rate > 0.55:
                    step_size *= 1.3
        self.update_sigma_cache()
        return R

    def quench(self, R, gtol=1e-10, maxiter=1200):
        def fg(x):
            u, g = self.energy_and_grad(x)
            return u, g.ravel()
        res = optimize.minimize(fg, np.asarray(R, dtype=float).ravel(), jac=True,
                                method='L-BFGS-B', options={'gtol': gtol, 'ftol': 1e-15, 'maxiter': maxiter})
        return res.x.reshape(self.N, self.dim), float(res.fun), float(np.max(np.abs(res.jac)))

    def unwrap_relative(self, R_ref, R_other):
        dr = min_image(R_other - R_ref, self.L)
        dr -= np.mean(dr, axis=0, keepdims=True)
        return R_ref + dr

    def run_md_dwp_search(self, R_is0, T_md, n_steps=1600, dt=0.005, gamma=1.0,
                          quench_every=40, d_min=0.06, d_max=3.5):
        R = R_is0.copy()
        V = np.sqrt(T_md) * self.rng.standard_normal(R.shape)
        V -= np.mean(V, axis=0, keepdims=True)
        _, grad = self.energy_and_grad(R)
        F = -grad
        c1 = np.exp(-gamma * dt)
        c2 = np.sqrt(T_md * (1.0 - c1 * c1))

        prev_R = R_is0.copy()
        prev_U = self.energy_only(R_is0)
        seen, pairs = [], []
        for step in range(1, n_steps + 1):
            V += 0.5 * dt * F
            R += 0.5 * dt * V
            V = c1 * V + c2 * self.rng.standard_normal(R.shape)
            V -= np.mean(V, axis=0, keepdims=True)
            R += 0.5 * dt * V
            _, grad = self.energy_and_grad(R)
            F = -grad
            V += 0.5 * dt * F
            if step % quench_every == 0:
                R_q, U_q, gmax = self.quench(R, gtol=1e-9, maxiter=800)
                if gmax > 1e-5:
                    continue
                R_q_rel = self.unwrap_relative(prev_R, R_q)
                d = float(np.linalg.norm(R_q_rel - prev_R))
                if d_min < d < d_max:
                    u1, u2 = sorted([prev_U, U_q])
                    if not any(abs(u1 - su1) < 1e-4 and abs(u2 - su2) < 1e-4 and abs(d - sd) < 2e-2
                               for (su1, su2, sd) in seen):
                        seen.append((u1, u2, d))
                        if prev_U <= U_q:
                            pairs.append((prev_R.copy(), R_q_rel.copy(), prev_U, U_q, d))
                        else:
                            pairs.append((R_q_rel.copy(), prev_R.copy(), U_q, prev_U, d))
                if d > d_min:
                    prev_R, prev_U = R_q.copy(), U_q
        return pairs

    def ci_neb(self, R_L, R_R, n_images=15, k_spring=10.0, maxiter=360, tol=1e-4):
        """CI-NEB with stiff-glass-safe FIRE dt_max=0.030."""
        R_L = R_L.copy()
        R_R = self.unwrap_relative(R_L, R_R)
        t = np.linspace(0.0, 1.0, n_images)
        images = np.array([(1.0 - ti) * R_L + ti * R_R for ti in t])
        energies = np.zeros(n_images)
        grads = np.zeros_like(images)
        energies[0], grads[0] = self.energy_and_grad(images[0])
        energies[-1], grads[-1] = self.energy_and_grad(images[-1])
        vel = np.zeros((n_images - 2, self.N, self.dim))
        dt, dt_max, alpha, n_pos, climb = 0.010, 0.030, 0.1, 0, False
        fmax = 1e9
        for it in range(maxiter):
            for m in range(1, n_images - 1):
                energies[m], grads[m] = self.energy_and_grad(images[m])
            i_max = 1 + int(np.argmax(energies[1:-1]))
            if it >= 30:
                climb = True
            F_neb = np.zeros((n_images - 2, self.N, self.dim))
            for m in range(1, n_images - 1):
                dR_p, dR_m = images[m + 1] - images[m], images[m] - images[m - 1]
                e_p, e_0, e_m = energies[m + 1], energies[m], energies[m - 1]
                if e_p > e_0 > e_m:
                    tau = dR_p
                elif e_m > e_0 > e_p:
                    tau = dR_m
                else:
                    dVm, dVn = max(abs(e_p - e_0), abs(e_m - e_0)), min(abs(e_p - e_0), abs(e_m - e_0))
                    tau = dR_p * dVm + dR_m * dVn if e_p > e_m else dR_p * dVn + dR_m * dVm
                tn = np.linalg.norm(tau)
                tau = (images[m + 1] - images[m - 1]) if tn < 1e-14 else tau
                tau = tau / max(np.linalg.norm(tau), 1e-14)
                g_m = grads[m]
                g_par = np.sum(g_m * tau) * tau
                if climb and m == i_max:
                    F_m = -g_m + 2.0 * g_par
                else:
                    f_spr = k_spring * (np.linalg.norm(dR_p) - np.linalg.norm(dR_m)) * tau
                    F_m = -(g_m - g_par) + f_spr
                F_m -= np.mean(F_m, axis=0, keepdims=True)
                F_neb[m - 1] = F_m
            fmax = float(np.max(np.abs(F_neb)))
            if climb and fmax < tol:
                break
            if float(np.sum(vel * F_neb)) > 0:
                vel = (1.0 - alpha) * vel + alpha * (np.linalg.norm(vel) / max(np.linalg.norm(F_neb), 1e-14)) * F_neb
                n_pos += 1
                if n_pos > 5:
                    dt = min(dt * 1.1, dt_max)
                    alpha *= 0.99
            else:
                vel[:] = 0.0
                dt = max(dt * 0.5, 1e-4)
                alpha = 0.1
                n_pos = 0
            vel += dt * F_neb
            step = dt * vel
            sm = float(np.max(np.abs(step)))
            if sm > 0.04:
                step *= 0.04 / sm
            images[1:-1] += step
        for m in range(1, n_images - 1):
            energies[m], grads[m] = self.energy_and_grad(images[m])
        i_max = 1 + int(np.argmax(energies[1:-1]))
        is_single = energies[i_max] > max(energies[0], energies[-1]) + 1e-6
        for m in range(1, n_images - 1):
            if m != i_max and energies[m] < energies[m - 1] - 1e-5 and energies[m] < energies[m + 1] - 1e-5:
                is_single = False
                break
        seg = np.array([np.linalg.norm(images[m + 1] - images[m]) for m in range(n_images - 1)])
        s_mep = np.concatenate([[0.0], np.cumsum(seg)])
        return {'images': images, 'energies': energies, 's_mep': s_mep, 'L_mep': float(s_mep[-1]),
                'i_saddle': i_max, 'R_ts': images[i_max].copy(), 'U_ts': float(energies[i_max]),
                'is_single': is_single, 'fmax': fmax}


def resolve_elementary_dwp(glass, RL, RR, max_depth=1, n_images=15, maxiter=360, g_cut=1e-5):
    RL, UL, g1 = glass.quench(RL, gtol=1e-9)
    RR, UR, g2 = glass.quench(RR, gtol=1e-9)
    if g1 > g_cut or g2 > g_cut:
        return []
    RR = glass.unwrap_relative(RL, RR)
    d = float(np.linalg.norm(RR - RL))
    if d < 0.06 or d > 3.5:
        return []
    if UL > UR:
        RL, RR, UL, UR = RR, RL, UR, UL
    neb = glass.ci_neb(RL, RR, n_images=n_images, maxiter=maxiter, tol=1e-4)
    if neb['is_single'] and neb['fmax'] < 5e-3:
        return [(RL, RR, UL, UR, neb)]
    if max_depth <= 0:
        return []
    en = neb['energies']
    inter_mins = [m for m in range(2, len(en) - 2) if en[m] < en[m - 1] - 1e-5 and en[m] < en[m + 1] - 1e-5]
    if not inter_mins:
        return []
    m_mid = min(inter_mins, key=lambda m: en[m])
    Rm, Um, gm = glass.quench(neb['images'][m_mid], gtol=1e-9)
    if gm > g_cut:
        return []
    out = []
    out.extend(resolve_elementary_dwp(glass, RL, Rm, max_depth=max_depth - 1, n_images=n_images, maxiter=maxiter, g_cut=g_cut))
    out.extend(resolve_elementary_dwp(glass, Rm, RR, max_depth=max_depth - 1, n_images=n_images, maxiter=maxiter, g_cut=g_cut))
    return out


# ==============================================================================
# Multidimensional Ring-Polymer Instanton, Continuum Det & Theorem 4 Solver
# ==============================================================================
def fast_block_tridiag_logdet_prime(H_blocks, dtau):
    M = len(H_blocks)
    D = H_blocks[0].shape[0]
    inv_dt = 1.0 / dtau
    inv_dt2 = inv_dt * inv_dt
    eye_D = np.eye(D)

    def factor_shifted(sigma):
        S_fac, logdet, n_neg, S_prev_inv = [], 0.0, 0, None
        for m in range(M):
            A_m = (2.0 * inv_dt + sigma) * eye_D + dtau * H_blocks[m]
            S_m = A_m if m == 0 else (A_m - inv_dt2 * S_prev_inv)
            S_m = 0.5 * (S_m + S_m.T)
            try:
                L = linalg.cholesky(S_m, lower=True, check_finite=False)
                logdet += 2.0 * float(np.sum(np.log(np.diag(L))))
                S_fac.append(('cho', L))
                if m < M - 1:
                    Linv = linalg.solve_triangular(L, eye_D, lower=True, check_finite=False)
                    S_prev_inv = Linv.T @ Linv
            except linalg.LinAlgError:
                ev, vec = linalg.eigh(S_m, check_finite=False)
                n_neg += int(np.sum(ev < 0.0))
                logdet += float(np.sum(np.log(np.abs(ev))))
                S_fac.append(('eig', ev, vec))
                if m < M - 1:
                    S_prev_inv = (vec / ev[None, :]) @ vec.T
        return S_fac, logdet, n_neg

    def apply_inv(fac, rhs):
        if fac[0] == 'cho':
            return linalg.cho_solve((fac[1], True), rhs, check_finite=False)
        return fac[2] @ ((fac[2].T @ rhs) / fac[1])

    def solve_bt(S_fac, rhs):
        z = np.zeros((M, D))
        z[0] = rhs[0]
        for m in range(1, M):
            z[m] = rhs[m] + inv_dt * apply_inv(S_fac[m - 1], z[m - 1])
        y = np.zeros((M, D))
        y[M - 1] = apply_inv(S_fac[M - 1], z[M - 1])
        for m in range(M - 2, -1, -1):
            y[m] = apply_inv(S_fac[m], z[m] + inv_dt * y[m + 1])
        return y

    S_fac, _, _ = factor_shifted(1e-4)
    v = np.random.default_rng(12345).standard_normal((M, D))
    v /= np.linalg.norm(v)
    for _ in range(7):
        w = solve_bt(S_fac, v)
        v = w / np.linalg.norm(w)

    Hv = np.zeros_like(v)
    for m in range(M):
        Hv[m] = (2.0 * inv_dt) * v[m] + dtau * (H_blocks[m] @ v[m])
        if m > 0:
            Hv[m] -= inv_dt * v[m - 1]
        if m < M - 1:
            Hv[m] -= inv_dt * v[m + 1]
    lam0 = float(np.sum(v * Hv))
    sigma_safe = 1e-6 if abs(lam0 + 1e-6) > 5e-7 else 2e-6
    _, logdet_safe, n_neg_safe = factor_shifted(sigma_safe)
    return logdet_safe - np.log(abs(lam0 + sigma_safe)), lam0, n_neg_safe


def invariant_continuum_fluctuation_det(H_blocks, ev_L, ev_R, dtau, e_t_list, xi_beads, w_par_L, w_par_R):
    M = len(H_blocks)
    P = M + 1
    f_R = float(np.mean(xi_beads))
    f_L = 1.0 - f_R

    ld_inst_disc, lam0, nneg = fast_block_tridiag_logdet_prime(H_blocks, dtau)
    n_idx = np.arange(1, P)
    mu_n = (4.0 / dtau) * (np.sin(0.5 * np.pi * n_idx / P) ** 2)
    ld_0L = float(np.sum(np.log(mu_n[:, None] + dtau * ev_L[None, :])))
    ld_0R = float(np.sum(np.log(mu_n[:, None] + dtau * ev_R[None, :])))
    log_pref_disc = 0.5 * (f_L * ld_0L + f_R * ld_0R - ld_inst_disc)

    def w_tilde(w, dt):
        return (2.0 / dt) * np.arcsinh(0.5 * w * dt)

    w_L, w_R = np.sqrt(np.maximum(ev_L, 0.0)), np.sqrt(np.maximum(ev_R, 0.0))
    sum_wL_c, sum_wR_c = float(np.sum(w_L)) - w_par_L, float(np.sum(w_R)) - w_par_R
    sum_wL_d = float(np.sum(w_tilde(w_L, dtau))) - w_tilde(w_par_L, dtau)
    sum_wR_d = float(np.sum(w_tilde(w_R, dtau))) - w_tilde(w_par_R, dtau)

    Lambda_c = Lambda_d = 0.0
    H1_blocks = []
    for m in range(M):
        tm, Hm = e_t_list[m], H_blocks[m]
        Htm = Hm @ tm
        h_par = float(tm @ Htm)
        H1_blocks.append(np.array([[h_par]]))
        H_p = Hm - np.outer(tm, Htm) - np.outer(Htm, tm) + h_par * np.outer(tm, tm)
        ev_p = linalg.eigvalsh(H_p, check_finite=False)
        ev_perp = np.delete(ev_p, int(np.argmin(np.abs(ev_p))))
        w_perp = np.sqrt(np.maximum(ev_perp, 0.0))
        xm = xi_beads[m]
        Lambda_c += -0.5 * dtau * (float(np.sum(w_perp)) - ((1.0 - xm) * sum_wL_c + xm * sum_wR_c))
        Lambda_d += -0.5 * dtau * (float(np.sum(w_tilde(w_perp, dtau))) - ((1.0 - xm) * sum_wL_d + xm * sum_wR_d))

    log_pref_cont = log_pref_disc + (Lambda_c - Lambda_d)
    ld_1d_inst, _, _ = fast_block_tridiag_logdet_prime(H1_blocks, dtau)
    ld_1d_0 = (f_L * float(np.sum(np.log(mu_n + dtau * w_par_L**2))) +
               f_R * float(np.sum(np.log(mu_n + dtau * w_par_R**2))))
    log_pref_1d = 0.5 * (ld_1d_0 - ld_1d_inst)
    return {'log_pref_cont': log_pref_cont, 'log_pref_1d': log_pref_1d,
            'log_F_trans_cont': log_pref_cont - log_pref_1d,
            'Lambda_adiab_cont': Lambda_c, 'f_R': f_R, 'lam0': lam0, 'nneg': nneg}


def solve_1d_mep_instanton(s_mep, V_mep, w_par_L, w_par_R, xi_ts, P_beads=48):
    L = float(s_mep[-1])
    V_L, V_R = float(V_mep[0]), float(V_mep[-1])
    V_ref = 0.5 * (V_L + V_R)
    Delta_cl = V_R - V_L
    V_b = float(np.max(V_mep) - V_ref)
    interp_V = PchipInterpolator(s_mep, V_mep)
    d1_V, d2_V = interp_V.derivative(1), interp_V.derivative(2)

    s_int = np.linspace(0.0, L, 401)
    f_int, _, _ = mobius_s5_and_derivs(s_int / L, xi_ts)
    V_int_sym = interp_V(s_int) - Delta_cl * f_int - V_ref
    W_mep = float(np.trapezoid(np.sqrt(np.maximum(0.0, 2.0 * V_int_sym)), s_int))

    tau_b = max(L / np.sqrt(max(2.0 * V_b, 1e-8)), 0.5 / max(0.5 * (w_par_L + w_par_R), 0.1))
    beta_hbar = float(np.clip(8.0 * tau_b, 6.0, 18.0))
    dtau = beta_hbar / P_beads
    tau_int = np.linspace(-0.5 * beta_hbar, 0.5 * beta_hbar, P_beads + 1)[1:-1]
    s0 = L * 0.5 * (1.0 + np.tanh(tau_int / (0.6 * tau_b)))

    def V_sym_1d(s):
        sa = np.asarray(s, dtype=float)
        v, g = np.empty_like(sa), np.empty_like(sa)
        mL, mR = sa < 0.0, sa > L
        mM = ~(mL | mR)
        if np.any(mM):
            sm = sa[mM]
            f, df, _ = mobius_s5_and_derivs(sm / L, xi_ts)
            v[mM] = interp_V(sm) - Delta_cl * f - V_ref
            g[mM] = d1_V(sm) - (Delta_cl / L) * df
        if np.any(mL):
            v[mL], g[mL] = 0.5 * (w_par_L**2) * (sa[mL]**2), (w_par_L**2) * sa[mL]
        if np.any(mR):
            v[mR], g[mR] = 0.5 * (w_par_R**2) * ((sa[mR] - L)**2), (w_par_R**2) * (sa[mR] - L)
        return v, g

    def obj(sv):
        sf = np.concatenate([[0.0], sv, [L]])
        df = sf[1:] - sf[:-1]
        v, dv = V_sym_1d(sv)
        return 0.5 / dtau * float(np.sum(df * df)) + dtau * float(np.sum(v)), (2.0 * sv - sf[:-2] - sf[2:]) / dtau + dtau * dv

    res = optimize.minimize(obj, s0, jac=True, method='L-BFGS-B',
                            options={'gtol': 1e-9, 'ftol': 1e-15, 'maxiter': 400})
    s_inst = res.x
    sf = np.concatenate([[0.0], s_inst, [L]])
    S_kin = 0.5 / dtau * float(np.sum((sf[1:] - sf[:-1]) ** 2))
    H1_bl = []
    for sm in s_inst:
        if 0.0 < sm < L:
            _, _, d2f = mobius_s5_and_derivs(sm / L, xi_ts)
            h = float(d2_V(sm)) - (Delta_cl / (L * L)) * d2f
        else:
            h = w_par_L**2 if sm <= 0.0 else w_par_R**2
        H1_bl.append(np.array([[h]]))
    ld_inst, _, _ = fast_block_tridiag_logdet_prime(H1_bl, dtau)
    f_R = float(np.mean(np.clip(s_inst / L, 0.0, 1.0)))
    n_idx = np.arange(1, P_beads)
    mu_n = (4.0 / dtau) * (np.sin(0.5 * np.pi * n_idx / P_beads) ** 2)
    ld_0 = ((1.0 - f_R) * float(np.sum(np.log(mu_n + dtau * w_par_L**2))) +
            f_R * float(np.sum(np.log(mu_n + dtau * w_par_R**2))))
    pref_base = 2.0 * np.sqrt(max(S_kin, 1e-14) / (np.pi * dtau)) * np.exp(np.clip(0.5 * (ld_0 - ld_inst), -40.0, 40.0))
    return W_mep, float(res.fun), pref_base


def fast_batched_rpi(glass, R_L, R_R, neb_res, beta_hbar, P_beads):
    N, dim = glass.N, glass.dim
    R_R = glass.unwrap_relative(R_L, R_R)
    dR = R_R - R_L
    d_chord = float(np.linalg.norm(dR))
    e_chord = dR / d_chord
    U_L, U_R = glass.energy_only(R_L), glass.energy_only(R_R)
    U_ref, Delta_cl = 0.5 * (U_L + U_R), U_R - U_L
    xi_ts = float(np.clip(np.sum((neb_res['R_ts'] - R_L) * e_chord) / d_chord, 0.15, 0.85))

    imgs = neb_res['images']
    R_mid = 0.5 * (R_L + R_R)
    max_disp = float(np.max(np.linalg.norm(imgs - R_mid[None, :, :], axis=2)))
    r_list = min(glass._nl_rc_max + 2.0 * max_disp + 0.5, 0.499 * glass.L)
    if r_list < 0.49 * glass.L:
        pa = cKDTree(np.mod(R_mid, glass.L), boxsize=glass.L).query_pairs(r_list, output_type='ndarray')
        iu, ju = pa[:, 0], pa[:, 1]
    else:
        iu, ju = glass.iu, glass.ju
    inv_s2, rc2 = glass.inv_sig2[iu, ju], glass.rc2_mat[iu, ju]

    dtau = beta_hbar / P_beads
    M = P_beads - 1
    tau_int = np.linspace(-0.5 * beta_hbar, 0.5 * beta_hbar, P_beads + 1)[1:-1]
    tau_b_init = max(neb_res['L_mep'] / np.sqrt(max(2.0 * (neb_res['U_ts'] - U_ref), 1e-8)), 0.5)
    frac = 0.5 * (1.0 + np.tanh(tau_int / (0.6 * tau_b_init)))
    s_mep = neb_res['s_mep']
    X0 = np.zeros((M, N, dim))
    for m, fr in enumerate(frac):
        st = fr * s_mep[-1]
        idx = max(0, min(len(s_mep) - 2, int(np.searchsorted(s_mep, st)) - 1))
        w = (st - s_mep[idx]) / max(s_mep[idx + 1] - s_mep[idx], 1e-14)
        X0[m] = (1.0 - w) * imgs[idx] + w * imgs[idx + 1]
    L_box = glass.L

    def obj(xf):
        X = xf.reshape(M, N, dim)
        Xf = np.empty((P_beads + 1, N, dim))
        Xf[0], Xf[1:-1], Xf[-1] = R_L, X, R_R
        diffs = Xf[1:] - Xf[:-1]
        S_kin = 0.5 / dtau * float(np.sum(diffs * diffs))
        G = (2.0 * X - Xf[:-2] - Xf[2:]) / dtau
        dr = X[:, iu, :] - X[:, ju, :]
        dr -= L_box * np.round(dr / L_box)
        r2 = np.sum(dr * dr, axis=2)
        m_idx, p_idx = np.nonzero(r2 < rc2[None, :])
        inv_s2_a = inv_s2[p_idx]
        x2_a = r2[m_idx, p_idx] * inv_s2_a
        inv_x2_a = 1.0 / x2_a
        inv_x6_a = inv_x2_a * inv_x2_a * inv_x2_a
        inv_x12_a = inv_x6_a * inv_x6_a
        U_beads = np.bincount(m_idx, weights=inv_x12_a + C0 + C2 * x2_a + C4 * x2_a * x2_a, minlength=M)
        coeff_a = 2.0 * inv_s2_a * (-6.0 * inv_x12_a * inv_x2_a + C2 + 2.0 * C4 * x2_a)
        f_a = coeff_a[:, None] * dr[m_idx, p_idx, :]
        G_pot = np.zeros((M, N, dim))
        np.add.at(G_pot, (m_idx, iu[p_idx]), f_a)
        np.add.at(G_pot, (m_idx, ju[p_idx]), -f_a)
        xi = np.einsum('mnd,nd->m', X - R_L[None, :, :], e_chord) / d_chord
        f_sw, df_sw, _ = mobius_s5_and_derivs(xi, xi_ts)
        G_pot -= (Delta_cl * df_sw / d_chord)[:, None, None] * e_chord[None, :, :]
        G_pot -= np.mean(G_pot, axis=1, keepdims=True)
        G += dtau * G_pot
        G -= np.mean(G, axis=1, keepdims=True)
        return S_kin + dtau * float(np.sum(U_beads - Delta_cl * f_sw - U_ref)), G.ravel()

    res = optimize.minimize(obj, X0.ravel(), jac=True, method='L-BFGS-B',
                            options={'gtol': 1e-5, 'ftol': 1e-12, 'maxiter': 100})
    X_inst = res.x.reshape(M, N, dim)
    Xf = np.concatenate([R_L[None], X_inst, R_R[None]], axis=0)
    S_kin = 0.5 / dtau * float(np.sum((Xf[1:] - Xf[:-1]) ** 2))
    xi_beads = np.clip(np.einsum('mnd,nd->m', X_inst - R_L[None, :, :], e_chord) / d_chord, 0.0, 1.0)
    U_sym_min = min(
        glass.energy_only(X_inst[m]) - Delta_cl * mobius_s5_and_derivs(
            float(np.sum((X_inst[m] - R_L) * e_chord) / d_chord), xi_ts)[0] - U_ref
        for m in range(M)
    )
    return X_inst, Xf, float(res.fun), S_kin, xi_beads, xi_ts, float(U_sym_min)


def fast_zpe_gruneisen_dipole_coeff(glass, RL, RR, Q_com, ev_L, vec_L, ev_R, vec_R):
    """Exact Hellmann-Feynman trace formula (Theorem 4) via O(n_pairs * d^2) pair contraction."""
    N, dim = glass.N, glass.dim
    HL_mhalf = Q_com @ ((vec_L / np.sqrt(ev_L)[None, :]) @ vec_L.T) @ Q_com.T
    HR_mhalf = Q_com @ ((vec_R / np.sqrt(ev_R)[None, :]) @ vec_R.T) @ Q_com.T

    def build_pairs(R):
        r_list = min(glass._nl_rc_max + 0.05, 0.499 * glass.L)
        if r_list < 0.49 * glass.L:
            pa = cKDTree(np.mod(R, glass.L), boxsize=glass.L).query_pairs(r_list, output_type='ndarray')
            iu, ju = pa[:, 0], pa[:, 1]
        else:
            iu, ju = glass.iu, glass.ju
        return iu, ju, glass.inv_sig2[iu, ju], glass.rc2_mat[iu, ju]

    pL = build_pairs(RL)
    pR = build_pairs(RR)

    def grad_box(R, E_mat, pair_pack):
        iu, ju, inv_s2_all, rc2_all = pair_pack
        H_box = glass.L * E_mat
        H_inv = np.linalg.inv(H_box)
        S = R @ H_inv.T
        dS = S[iu] - S[ju]
        dS -= np.round(dS)
        dr = dS @ H_box.T
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        r2_m, dr_m, inv_s2 = r2[mask], dr[mask], inv_s2_all[mask]
        x2 = r2_m * inv_s2
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        coeff = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        f_pair = coeff[:, None] * dr_m
        grad = np.zeros((N, dim))
        np.add.at(grad, iu[mask], f_pair)
        np.add.at(grad, ju[mask], -f_pair)
        return grad.ravel()

    def hess_trace_with_M(R, E_mat, pair_pack, M_mat):
        iu, ju, inv_s2_all, rc2_all = pair_pack
        H_box = glass.L * E_mat
        H_inv = np.linalg.inv(H_box)
        S = R @ H_inv.T
        dS = S[iu] - S[ju]
        dS -= np.round(dS)
        dr = dS @ H_box.T
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        iu_m, ju_m, dr_m, inv_s2 = iu[mask], ju[mask], dr[mask], inv_s2_all[mask]
        x2 = r2[mask] * inv_s2
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        c1 = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        c2 = 4.0 * (inv_s2 ** 2) * (42.0 * inv_x12 * inv_x2 * inv_x2 + 2.0 * C4)
        M4 = M_mat.reshape(N, dim, N, dim)
        W = M4[iu_m, :, iu_m, :] + M4[ju_m, :, ju_m, :] - M4[iu_m, :, ju_m, :] - M4[ju_m, :, iu_m, :]
        trW = np.einsum('paa->p', W)
        dWd = np.einsum('pa,pab,pb->p', dr_m, W, dr_m)
        return float(np.sum(c1 * trW + c2 * dWd))

    eps_xi, eps_h = 1e-6, 1e-5
    G_tot, G_aff = np.zeros((dim, dim)), np.zeros((dim, dim))
    comps = [(0, 0), (1, 1), (0, 1)] if dim == 2 else [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
    for (a, b) in comps:
        Ep_x, Em_x = np.eye(dim), np.eye(dim)
        Ep_h, Em_h = np.eye(dim), np.eye(dim)
        if a == b:
            Ep_x[a, a] += eps_xi; Em_x[a, a] -= eps_xi
            Ep_h[a, a] += eps_h;  Em_h[a, a] -= eps_h
        else:
            Ep_x[a, b] += 0.5 * eps_xi; Ep_x[b, a] += 0.5 * eps_xi
            Em_x[a, b] -= 0.5 * eps_xi; Em_x[b, a] -= 0.5 * eps_xi
            Ep_h[a, b] += 0.5 * eps_h;  Ep_h[b, a] += 0.5 * eps_h
            Em_h[a, b] -= 0.5 * eps_h;  Em_h[b, a] -= 0.5 * eps_h

        XiL = Q_com.T @ ((grad_box(RL @ Ep_x.T, Ep_x, pL) - grad_box(RL @ Em_x.T, Em_x, pL)) / (2.0 * eps_xi))
        XiR = Q_com.T @ ((grad_box(RR @ Ep_x.T, Ep_x, pR) - grad_box(RR @ Em_x.T, Em_x, pR)) / (2.0 * eps_xi))
        dRL_na = -(Q_com @ (vec_L @ ((vec_L.T @ XiL) / ev_L))).reshape(N, dim)
        dRR_na = -(Q_com @ (vec_R @ ((vec_R.T @ XiR) / ev_R))).reshape(N, dim)

        va = 0.25 * (
            (hess_trace_with_M(RR @ Ep_h.T, Ep_h, pR, HR_mhalf) - hess_trace_with_M(RR @ Em_h.T, Em_h, pR, HR_mhalf)) -
            (hess_trace_with_M(RL @ Ep_h.T, Ep_h, pL, HL_mhalf) - hess_trace_with_M(RL @ Em_h.T, Em_h, pL, HL_mhalf))
        ) / (2.0 * eps_h)
        vt = 0.25 * (
            (hess_trace_with_M(RR @ Ep_h.T + eps_h * dRR_na, Ep_h, pR, HR_mhalf) - hess_trace_with_M(RR @ Em_h.T - eps_h * dRR_na, Em_h, pR, HR_mhalf)) -
            (hess_trace_with_M(RL @ Ep_h.T + eps_h * dRL_na, Ep_h, pL, HL_mhalf) - hess_trace_with_M(RL @ Em_h.T - eps_h * dRL_na, Em_h, pL, HL_mhalf))
        ) / (2.0 * eps_h)
        G_aff[a, b] = G_aff[b, a] = va
        G_tot[a, b] = G_tot[b, a] = vt
    return G_tot, G_aff


def analyze_dwp_full(glass, RL, RR, neb, Q_com, hbar_list=(0.008, 0.015, 0.0296), P_beads=20):
    N, dim = glass.N, glass.dim
    RL = RL.copy()
    RR = glass.unwrap_relative(RL, RR)
    dR = RR - RL
    d_chord = float(np.linalg.norm(dR))
    if d_chord < 1e-6:
        return None
    e_chord = dR / d_chord
    dr_atom2 = np.sum(dR * dR, axis=1)
    PR_atom = float((np.sum(dr_atom2) ** 2) / np.sum(dr_atom2 ** 2))

    UL, UR = glass.energy_only(RL), glass.energy_only(RR)
    U_ref, Delta_cl = 0.5 * (UL + UR), UR - UL
    V_b, V_rev = neb['U_ts'] - U_ref, neb['U_ts'] - UR
    if V_b <= 1e-6:
        return None

    HL_full, HR_full, Hts_full = glass.hessian(RL), glass.hessian(RR), glass.hessian(neb['R_ts'])
    HL, HR, Hts = Q_com.T @ HL_full @ Q_com, Q_com.T @ HR_full @ Q_com, Q_com.T @ Hts_full @ Q_com
    ev_L, vec_L = linalg.eigh(HL, check_finite=False)
    ev_R, vec_R = linalg.eigh(HR, check_finite=False)
    ev_ts = linalg.eigvalsh(Hts, check_finite=False)
    if ev_L[0] <= 1e-6 or ev_R[0] <= 1e-6 or int(np.sum(ev_ts < -1e-6)) != 1:
        return None

    w_L, w_R = np.sqrt(ev_L), np.sqrt(ev_R)
    omega_b = float(np.sqrt(abs(ev_ts[0])))
    w_ts_perp = np.sqrt(np.maximum(ev_ts[1:], 0.0))
    delta_Omega_zpe = 0.5 * float(np.sum(w_R - w_L))
    delta_Omega_ts_tot = 0.5 * float(np.sum(w_ts_perp)) - 0.25 * float(np.sum(w_L + w_R))

    t_L = neb['images'][1] - neb['images'][0]; t_L /= max(np.linalg.norm(t_L), 1e-14)
    t_R = neb['images'][-1] - neb['images'][-2]; t_R /= max(np.linalg.norm(t_R), 1e-14)
    w_par_L = float(np.sqrt(max(1e-8, float(t_L.ravel() @ HL_full @ t_L.ravel()))))
    w_par_R = float(np.sqrt(max(1e-8, float(t_R.ravel() @ HR_full @ t_R.ravel()))))

    def perp_zpe(Hint, tfull):
        ti = Q_com.T @ tfull.ravel(); ti /= np.linalg.norm(ti)
        Hti = Hint @ ti
        H_p = Hint - np.outer(ti, Hti) - np.outer(Hti, ti) + float(ti @ Hti) * np.outer(ti, ti)
        ep = linalg.eigvalsh(H_p, check_finite=False)
        ep = np.delete(ep, int(np.argmin(np.abs(ep))))
        return 0.5 * float(np.sum(np.sqrt(np.maximum(ep, 0.0))))

    delta_Omega_ts_perp = 0.5 * float(np.sum(w_ts_perp)) - 0.5 * (perp_zpe(HL, t_L) + perp_zpe(HR, t_R))
    xi_ts_chord = float(np.clip(np.sum((neb['R_ts'] - RL) * e_chord) / d_chord, 0.15, 0.85))
    xi_ts_mep = float(np.clip(neb['s_mep'][neb['i_saddle']] / max(neb['L_mep'], 1e-12), 0.15, 0.85))

    xi_s = np.linspace(0.0, 1.0, 41)
    f_str, _, _ = mobius_s5_and_derivs(xi_s, xi_ts_chord)
    U_str = np.array([glass.energy_only((1.0 - x) * RL + x * RR) for x in xi_s]) - Delta_cl * f_str
    W_straight = float(np.trapezoid(np.sqrt(np.maximum(0.0, 2.0 * (U_str - U_ref))), xi_s * d_chord))
    W_mep, S_1d_mep, pref_1d_mep_base = solve_1d_mep_instanton(
        neb['s_mep'], neb['energies'], w_par_L, w_par_R, xi_ts_mep, P_beads=48
    )

    tau_b_est = max(neb['L_mep'] / np.sqrt(max(2.0 * V_b, 1e-8)), 1.0 / max(omega_b, 0.2))
    beta_hbar = float(np.clip(7.0 * tau_b_est, 5.0, 14.0))
    dtau = beta_hbar / P_beads
    X_inst, Xf, S_inst, S_kin, xi_beads, xi_ts_used, U_sym_min = fast_batched_rpi(
        glass, RL, RR, neb, beta_hbar, P_beads
    )
    S_pot = S_inst - S_kin
    L_inst = float(np.sum(np.linalg.norm((Xf[1:] - Xf[:-1]).reshape(P_beads, -1), axis=1)))
    tau_b_inst = (L_inst ** 2) / max(6.0 * S_kin, 1e-12)
    rpi_clean = (V_rev > 0.15 * V_b) and (S_inst > 0.0) and (U_sym_min > -0.1 * V_b) and (0.5 < S_kin / max(S_pot, 1e-12) < 1.8)

    def H_sym(R):
        Hf = glass.hessian(R)
        xi = float(np.sum((R - RL) * e_chord)) / d_chord
        if 0.0 < xi < 1.0:
            _, _, d2f = mobius_s5_and_derivs(xi, xi_ts_used)
            ev = e_chord.ravel()
            Hf = Hf - (Delta_cl * d2f / (d_chord ** 2)) * np.outer(ev, ev)
        return Q_com.T @ Hf @ Q_com

    H_blocks = [H_sym(X_inst[m]) for m in range(P_beads - 1)]
    e_t_list = []
    for m in range(P_beads - 1):
        vm = Xf[m + 2] - Xf[m]
        vn = np.linalg.norm(vm)
        tm = Q_com.T @ (vm.ravel() / vn) if vn > 1e-12 else Q_com.T @ e_chord.ravel()
        e_t_list.append(tm / np.linalg.norm(tm))

    det_res = invariant_continuum_fluctuation_det(
        H_blocks, ev_L, ev_R, dtau, e_t_list, xi_beads, w_par_L, w_par_R
    )

    gamma_cl = glass.V * (glass.virial_stress(RR) - glass.virial_stress(RL))
    gL_cl, gT_cl = tensor_invariants(gamma_cl, dim)
    gamma_zc_tot, gamma_zc_aff = fast_zpe_gruneisen_dipole_coeff(
        glass, RL, RR, Q_com, ev_L, vec_L, ev_R, vec_R
    )
    gL_zc, gT_zc = tensor_invariants(gamma_zc_tot, dim)
    gL_za, gT_za = tensor_invariants(gamma_zc_aff, dim)
    gL_zna, gT_zna = tensor_invariants(gamma_zc_tot - gamma_zc_aff, dim)

    hbar_out = {}
    for hb in hbar_list:
        d_zpe = hb * delta_Omega_zpe
        d_eff = Delta_cl + d_zpe
        V_eff_bar = V_b + hb * delta_Omega_ts_tot
        S_eff = S_inst - hb * det_res['log_F_trans_cont']
        melted_1d = (V_b <= 0.25 * hb * (w_par_L + w_par_R)) or (S_1d_mep <= hb)
        melted_multi = (V_eff_bar <= 0.0) or (S_eff <= hb) or melted_1d
        Delta0_1d_mep = float(np.sqrt(hb) * pref_1d_mep_base * np.exp(-S_1d_mep / hb))
        pref_m = 2.0 * np.sqrt(hb) * np.sqrt(max(S_kin, 1e-14) / (np.pi * dtau)) * np.exp(
            np.clip(det_res['log_pref_cont'], -40.0, 40.0)
        )
        Delta0_multi = float(pref_m * np.exp(-S_inst / hb))
        gL_tot, gT_tot = tensor_invariants(gamma_cl + hb * gamma_zc_tot, dim)
        hbar_out[hb] = {
            'Delta0_1d_mep': Delta0_1d_mep, 'Delta0_multi': Delta0_multi,
            'Delta_zpe': float(d_zpe), 'Delta_eff': float(d_eff),
            'melted_1d': bool(melted_1d), 'melted_multi': bool(melted_multi),
            'log_ratio_multi_1d': float((S_1d_mep - S_inst) / hb + det_res['log_F_trans_cont']),
            'gamma_L_tot': gL_tot, 'gamma_T_tot': gT_tot, 'gamma_T_zpe': hb * gT_zc,
        }

    return {
        'd_chord': d_chord, 'L_mep': float(neb['L_mep']), 'L_inst': L_inst,
        'tortuosity': float(neb['L_mep'] / d_chord), 'PR_atom': PR_atom,
        'Delta_cl': float(Delta_cl), 'V_b': float(V_b), 'V_rev': float(V_rev),
        'W_straight': W_straight, 'W_mep': float(W_mep), 'S_1d_mep': float(S_1d_mep),
        'S_inst': S_inst, 'S_kin': S_kin, 'cc_ratio': float(S_inst / max(W_mep, 1e-12)),
        'tau_b_inst': tau_b_inst, 'rpi_clean': bool(rpi_clean),
        'log_pref_cont': float(det_res['log_pref_cont']),
        'log_F_trans_cont': float(det_res['log_F_trans_cont']),
        'Lambda_adiab_cont': float(det_res['Lambda_adiab_cont']),
        'delta_Omega_zpe': float(delta_Omega_zpe),
        'delta_Omega_ts_perp': float(delta_Omega_ts_perp),
        'gamma_L_cl': gL_cl, 'gamma_T_cl': gT_cl,
        'gamma_L_zc': gL_zc, 'gamma_T_zc': gT_zc,
        'gamma_T_za': gT_za, 'gamma_T_zna': gT_zna,
        'hbar_results': hbar_out,
    }


def analyze_2d_n400_defect(g2, mods, RL, RR, R_ts):
    """Exact 2D discrete reciprocal-space phonon sum using full virial dipole tensor gam."""
    RR = g2.unwrap_relative(RL, RR)
    dR = RR - RL
    dr_norm = np.linalg.norm(dR, axis=1)
    i_core = int(np.argmax(dr_norm))
    r_core = np.linalg.norm(min_image(0.5 * (RL + RR) - 0.5 * (RL[i_core] + RR[i_core]), g2.L), axis=1)
    UL, UR, U_ts = g2.energy_only(RL), g2.energy_only(RR), g2.energy_only(R_ts)
    Vb = float(U_ts - 0.5 * (UL + UR))
    gam = g2.V * (g2.virial_stress(RR) - g2.virial_stress(RL))
    gL, gT = tensor_invariants(gam, 2)
    A_2d = (1.0 / (2.0 * np.pi * g2.rho)) * (gL**2 / mods['v_L']**4 + gT**2 / mods['v_T']**4)
    d2_r25 = float(np.sum(dr_norm[r_core < 2.5] ** 2))
    d2_r95 = float(np.sum(dr_norm[r_core < 9.5] ** 2))
    d_core = float(np.sqrt(d2_r25))
    tau_b = d_core / np.sqrt(2.0 * Vb)
    W_core = (2.0 / 3.0) * d_core * np.sqrt(2.0 * Vb)
    k_D = np.sqrt(4.0 * np.pi * g2.rho)

    ks_inf = np.linspace(1e-7, k_D, 10000)
    dS_inf = (1.0 / (8.0 * np.pi * g2.rho)) * (
        (gL**2 / mods['v_L']**3) * np.trapezoid(phi_phi4(mods['v_L'] * ks_inf * tau_b), ks_inf) +
        (gT**2 / mods['v_T']**3) * np.trapezoid(phi_phi4(mods['v_T'] * ks_inf * tau_b), ks_inf)
    )
    S_inf = W_core + dS_inf

    rows = []
    for L_box in [8, 16, 32, 64, 128, 256]:
        nm = int(np.ceil(k_D * L_box / (2.0 * np.pi)))
        ns = np.arange(-nm, nm + 1)
        nx, ny = np.meshgrid(ns, ns, indexing='ij')
        kx, ky = (2.0 * np.pi / L_box) * nx.ravel(), (2.0 * np.pi / L_box) * ny.ravel()
        k2 = kx**2 + ky**2
        m = (k2 > 0.0) & (k2 <= k_D**2)
        kx, ky, k2 = kx[m], ky[m], k2[m]
        k = np.sqrt(k2)
        cx, cy = kx / k, ky / k
        GL = gam[0, 0] * cx**2 + 2.0 * gam[0, 1] * cx * cy + gam[1, 1] * cy**2
        GT = (gam[1, 1] - gam[0, 0]) * cx * cy + gam[0, 1] * (cx**2 - cy**2)
        dqL2 = (GL**2) / (g2.rho * L_box**2 * mods['v_L']**4 * k2)
        dqT2 = (GT**2) / (g2.rho * L_box**2 * mods['v_T']**4 * k2)
        d2_ph = float(np.sum(dqL2 + dqT2))
        W_mep_L = W_core * np.sqrt(1.0 + d2_ph / d_core**2)
        dS_L = 0.25 * float(np.sum(
            (mods['v_L'] * k) * dqL2 * phi_phi4(mods['v_L'] * k * tau_b) +
            (mods['v_T'] * k) * dqT2 * phi_phi4(mods['v_T'] * k * tau_b)
        ))
        rows.append((L_box, len(k), d2_ph, W_mep_L, W_core + dS_L))
    return {
        'd_total': float(np.linalg.norm(dR)), 'd_core': d_core,
        'd2_r25': d2_r25, 'd2_r95': d2_r95, 'Vb': Vb, 'Delta_cl': float(UR - UL),
        'gL': gL, 'gT': gT, 'v_T': mods['v_T'], 'v_L': mods['v_L'],
        'A_2d': A_2d, 'tau_b': tau_b, 'l_inst': mods['v_T'] * tau_b,
        'W_core': W_core, 'S_inf': S_inf, 'rows': rows,
        'ratio_256': rows[-1][3] / rows[-1][4],
        'growth_W': rows[-1][3] / rows[0][3],
        'rel_err_inf': abs(rows[-1][4] - S_inf) / S_inf,
    }


# ==============================================================================
# SECTION 1: Engine Checks, Theorems 1–4, & 2D Symmetric/Asymmetric QM Benchmarks
# ==============================================================================
def check_section_1(ens_data):
    print("=============================================================================")
    print("SECTION 1: ENGINE CHECKS, THEOREMS 1–4, & 2D EXACT-QM BENCHMARKS")
    print("=============================================================================")

    # 1A. Analytical gradient, Hessian, virial stress & incremental Swap-MC dE checks
    g = PolydisperseGlass(N=128, dim=3, rho=1.0, seed=7)
    R = g.swap_mc_equilibrate(g.init_random_config(), T=0.25, n_sweeps=30)
    Ris, _, _ = g.quench(R)
    U0, g0 = g.energy_and_grad(R)
    H0 = g.hessian(R)
    eps = 1e-6
    for idx in [0, 37, 150]:
        Rp, Rm = R.ravel().copy(), R.ravel().copy()
        Rp[idx] += eps; Rm[idx] -= eps
        Up, gp = g.energy_and_grad(Rp); Um, gm = g.energy_and_grad(Rm)
        assert abs((Up - Um) / (2 * eps) - g0.ravel()[idx]) < 1e-6
        assert np.max(np.abs((gp.ravel() - gm.ravel()) / (2 * eps) - H0[:, idx])) < 1e-5
    sig_v = g.virial_stress(Ris)
    for (a, b) in [(0, 0), (0, 1)]:
        Ep, Em = np.eye(3), np.eye(3)
        Ep[a, b] += eps; Em[a, b] -= eps
        Up, _ = g.energy_and_grad(Ris @ Ep.T, g.L * Ep)
        Um, _ = g.energy_and_grad(Ris @ Em.T, g.L * Em)
        assert abs((Up - Um) / (2 * eps * g.V) - sig_v[a, b]) < 1e-6
    U_bef = g.energy_only(R)
    max_swap_err = 0.0
    for i in range(15):
        dr = min_image(R - R[i], g.L)
        d2 = np.sum(dr * dr, axis=1); d2[i] = 1e9
        j = int(np.argmin(d2))
        si, sj = g.sig[i], g.sig[j]
        dE_fast = ((g.single_particle_energy(R, i, sig_i=sj, exclude_j=j) +
                    g.single_particle_energy(R, j, sig_i=si, exclude_j=i)) -
                   (g.single_particle_energy(R, i, exclude_j=j) +
                    g.single_particle_energy(R, j, exclude_j=i)))
        g.sig[i], g.sig[j] = sj, si; g.update_sigma_cache()
        dE_exact = g.energy_only(R) - U_bef
        g.sig[i], g.sig[j] = si, sj; g.update_sigma_cache()
        max_swap_err = max(max_swap_err, abs(dE_fast - dE_exact))
    assert max_swap_err < 1e-12
    print(f"[PASS 1A] Analytical grad/Hessian/virial FD & Swap-MC dE (max_err={max_swap_err:.2e})")

    # 1B. Theorem 1: Riemannian Corner-Cutting on polar MEP
    Vb, wr = 1.0, 2.0
    print("\n[PASS 1B] Theorem 1 (Riemannian Corner-Cutting) on polar MEP U(r,th) = (th^2-1)^2 + 2(r-R0)^2:")
    for R0 in [20.0, 10.0, 5.0, 3.0, 2.0]:
        kap = 1.0 / R0
        M_s = 600
        su = np.linspace(-R0, R0, M_s + 1); ds = su[1] - su[0]
        pu = np.sqrt(2.0 * Vb) * (1.0 - (su / R0) ** 2)
        pm = 0.5 * (pu[:-1] + pu[1:])
        L_mat = np.diag((pm[:-1] + pm[1:]) / ds**2 + wr**2 / pu[1:-1]) + np.diag(-pm[1:-1] / ds**2, 1) + np.diag(-pm[1:-1] / ds**2, -1)
        rhs = pu[1:-1] * kap
        dW_thm1 = 0.5 * ds * float(np.dot(rhs, linalg.solve(L_mat, rhs, assume_a='pos')))
        dW_adiab_ub = 0.5 * ds * float(np.sum((pu[1:-1] ** 3) * (kap ** 2) / wr**2))

        N_th = 400
        th = np.linspace(-1.0, 1.0, N_th + 1); dth = th[1] - th[0]; th_m = 0.5 * (th[:-1] + th[1:])
        def jac_W(ri):
            rf = np.concatenate([[R0], ri, [R0]])
            rm, drd = 0.5 * (rf[:-1] + rf[1:]), (rf[1:] - rf[:-1]) / dth
            Um = Vb * (th_m**2 - 1.0)**2 + 0.5 * wr**2 * (rm - R0)**2
            dse, pmj = np.sqrt(rm**2 + drd**2), np.sqrt(2.0 * Um)
            dW_dr = dth * ((wr**2 * (rm - R0) / pmj) * dse + pmj * (rm / dse))
            dW_dd = dth * pmj * (drd / dse)
            return dth * float(np.sum(pmj * dse)), 0.5 * (dW_dr[:-1] + dW_dr[1:]) + (dW_dd[:-1] - dW_dd[1:]) / dth
        W_mep_d, _ = jac_W(np.full(N_th - 1, R0))
        W_inst = float(optimize.minimize(jac_W, np.full(N_th - 1, R0), jac=True, method='L-BFGS-B',
                                         options={'gtol': 1e-13, 'ftol': 1e-16, 'maxiter': 1500}).fun)
        dW_ex = W_mep_d - W_inst
        rat = dW_thm1 / dW_ex
        print(f"  kappa={kap:.4f}: W_MEP={W_mep_d:.6f}, W_inst={W_inst:.6f}, dW_ex={dW_ex:.6e}, dW_Thm1={dW_thm1:.6e}, ratio={rat:.6f}")
        assert W_inst < W_mep_d and dW_thm1 <= dW_adiab_ub + 1e-12
        if R0 >= 10.0:
            assert abs(rat - 1.0) < 0.006

    # 1C. Theorem 2: Closed-form Phi_{phi^4}(z) vs quadrature
    max_phi_err = 0.0
    for z in [0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0]:
        q_val, _ = integrate.quad(
            lambda u: (1.0 / (z * z)) if u == 0 else ((0.5 * np.pi * u / np.sinh(0.5 * np.pi * u))**2 / (u*u + z*z)) if 0.5*np.pi*u < 300 else 0.0,
            0.0, np.inf, limit=200
        )
        max_phi_err = max(max_phi_err, abs((2.0 * z / np.pi) * q_val - phi_phi4(z)))
    assert max_phi_err < 1e-12
    print(f"\n[PASS 1C] Theorem 2 closed-form Phi_{{phi^4}}(z) vs quadrature (max_err={max_phi_err:.2e})")

    # 1D. Theorem 3: Exact 2D Quantum Diagonalization Benchmarks (Symmetric c=0.8 AND Asymmetric c=0.6)
    def d2m(n, h):
        return sparse.diags([-np.ones(n-2), 16*np.ones(n-1), -30*np.ones(n), 16*np.ones(n-1), -np.ones(n-2)],
                            [-2, -1, 0, 1, 2], format='csc') / (12.0 * h * h)

    # (i) Strongly curved symmetric benchmark (c=0.8, hbar=0.25)
    Vb2, wy2, c2, hb2 = 1.0, 2.0, 0.8, 0.25
    xs = np.linspace(-2.0, 2.0, 91); ys = np.linspace(-2.0, 2.0, 91)
    dx, dy = xs[1] - xs[0], ys[1] - ys[0]
    T2 = -0.5 * hb2**2 * (sparse.kron(d2m(len(xs), dx), sparse.eye(len(ys), format='csc')) +
                          sparse.kron(sparse.eye(len(xs), format='csc'), d2m(len(ys), dy)))
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    V2 = Vb2 * (X**2 - 1.0)**2 + 0.5 * wy2**2 * (Y - c2 * (X**2 - 1.0))**2
    ev2 = np.sort(eigsh(T2 + sparse.diags(V2.ravel(), 0, format='csc'), k=4, which='SA')[0])
    E_2d_exact = float(ev2[1] - ev2[0])

    xm = np.linspace(-1.8, 1.8, 601); ym = c2 * (xm**2 - 1.0)
    sm = np.concatenate([[0.0], np.cumsum(np.sqrt(np.diff(xm)**2 + np.diff(ym)**2))])
    su = np.linspace(sm[0], sm[-1], 601); dsu = su[1] - su[0]
    xu = np.interp(su, sm, xm)
    V1 = Vb2 * (xu**2 - 1.0)**2
    ev1 = np.sort(eigsh(-0.5 * hb2**2 * d2m(len(su), dsu) + sparse.diags(V1, 0, format='csc'), k=4, which='SA')[0])
    E_1d_mep = float(ev1[1] - ev1[0])

    P2, bh2 = 100, 8.0; dt2 = bh2 / P2
    t2 = np.linspace(0.0, 1.0, P2 + 1)[1:-1]
    q0 = np.column_stack([2.0 * t2 - 1.0, np.zeros_like(t2)])
    qL, qR = np.array([-1.0, 0.0]), np.array([1.0, 0.0])
    def rpi2_obj(qf):
        Q = qf.reshape(P2 - 1, 2); Qf = np.vstack([qL[None, :], Q, qR[None, :]])
        df = Qf[1:] - Qf[:-1]; x, y = Q[:, 0], Q[:, 1]; u = x*x - 1.0; dy_ = y - c2 * u
        G = (2.0 * Q - Qf[:-2] - Qf[2:]) / dt2
        G[:, 0] += dt2 * (4.0 * Vb2 * u * x - 2.0 * c2 * x * wy2**2 * dy_)
        G[:, 1] += dt2 * (wy2**2 * dy_)
        return 0.5 / dt2 * float(np.sum(df * df)) + dt2 * float(np.sum(Vb2 * u*u + 0.5 * wy2**2 * dy_*dy_)), G.ravel()
    r2 = optimize.minimize(rpi2_obj, q0.ravel(), jac=True, method='L-BFGS-B', options={'gtol': 1e-12, 'ftol': 1e-15})
    Q_i = r2.x.reshape(P2 - 1, 2); Qf = np.vstack([qL[None, :], Q_i, qR[None, :]])
    Sk2 = 0.5 / dt2 * float(np.sum((Qf[1:] - Qf[:-1]) ** 2))
    def h2(q):
        x, y = q[0], q[1]; u = x*x - 1.0; dy_ = y - c2 * u
        return np.array([[4*Vb2*(3*x*x-1) - 2*c2*wy2**2*dy_ + 4*c2**2*x*x*wy2**2, -2*c2*x*wy2**2],
                         [-2*c2*x*wy2**2, wy2**2]])
    ld_i2, _, _ = fast_block_tridiag_logdet_prime([h2(Q_i[m]) for m in range(P2 - 1)], dt2)
    ev0_2 = linalg.eigvalsh(h2(qL))
    mu2 = (4.0 / dt2) * (np.sin(0.5 * np.pi * np.arange(1, P2) / P2) ** 2)
    ld_02 = float(np.sum(np.log(mu2[:, None] + dt2 * ev0_2[None, :])))
    E_2d_rpi = float(2.0 * np.sqrt(hb2) * np.sqrt(Sk2 / (np.pi * dt2)) * np.exp(0.5 * (ld_02 - ld_i2)) * np.exp(-r2.fun / hb2))
    print(f"\n[PASS 1D] Symmetric 2D QM Benchmark (c=0.8, hbar=0.25): Exact={E_2d_exact:.5e} | "
          f"1D MEP={E_1d_mep:.5e} ({E_1d_mep/E_2d_exact:.3f}x) | 2D RPI={E_2d_rpi:.5e} ({E_2d_rpi/E_2d_exact:.3f}x)")
    assert E_1d_mep / E_2d_exact < 0.10 and 0.80 < E_2d_rpi / E_2d_exact < 1.25

    # (ii) Asymmetric curved 2D double-well benchmark (both Delta_cl != 0 and Delta_ZPE != 0)
    c_a = 0.6
    Pa, bha = 80, 8.0; dta = bha / Pa
    ta = np.linspace(0.0, 1.0, Pa + 1)[1:-1]
    q0a = np.column_stack([2.0 * ta - 1.0, np.zeros_like(ta)])
    mua = (4.0 / dta) * (np.sin(0.5 * np.pi * np.arange(1, Pa) / Pa) ** 2)
    print("  Asymmetric 2D curved double-well benchmark (c=0.6, hbar=0.25, Theorem 3):")
    for label, a_cl, alpha_w in [
        ("Symmetric (a=0, alpha=0)",           0.0,    0.0),
        ("ZPE-asym only (a=0, alpha=0.05)",    0.0,    0.05),
        ("Cl+ZPE asym (a=0.01, alpha=0.05)",   0.01,   0.05),
        ("Near-cancel (a=-0.012, alpha=0.05)", -0.012, 0.05),
    ]:
        def V_fn(x, y):
            u = x * x - 1.0
            xi = np.clip(0.5 * (x + 1.0), 0.0, 1.0)
            s5 = 6.0 * xi**5 - 15.0 * xi**4 + 10.0 * xi**3 - 0.5
            wy2_x = (wy2 ** 2) * (1.0 + alpha_w * np.tanh(2.0 * x))
            return Vb2 * u * u + a_cl * s5 + 0.5 * wy2_x * (y - c_a * u) ** 2
        ev_a = np.sort(eigsh(T2 + sparse.diags(V_fn(X, Y).ravel(), 0, format='csc'), k=4, which='SA')[0])
        E_ex_a = float(ev_a[1] - ev_a[0])
        D_cl_a = float(V_fn(1.0, 0.0) - V_fn(-1.0, 0.0))

        def hess_2d(q, sym=False):
            h = 1e-5
            H = np.zeros((2, 2))
            def fn(p):
                v = float(V_fn(p[0], p[1]))
                if sym:
                    xi = np.clip(0.5 * (p[0] + 1.0), 0.0, 1.0)
                    v -= D_cl_a * (6.0 * xi**5 - 15.0 * xi**4 + 10.0 * xi**3 - 0.5)
                return v
            f0 = fn(q)
            for i in range(2):
                for j in range(i, 2):
                    ei = np.zeros(2); ei[i] = h; ej = np.zeros(2); ej[j] = h
                    H[i, j] = H[j, i] = ((fn(q + ei) - 2*f0 + fn(q - ei)) / (h*h)) if i == j else (
                        (fn(q + ei + ej) - fn(q + ei - ej) - fn(q - ei + ej) + fn(q - ei - ej)) / (4*h*h)
                    )
            return H
        evLa, evRa = linalg.eigvalsh(hess_2d(qL)), linalg.eigvalsh(hess_2d(qR))
        D_zpe_a = 0.5 * hb2 * float(np.sum(np.sqrt(evRa) - np.sqrt(evLa)))
        D_eff_a = D_cl_a + D_zpe_a

        def rpi_a(qf):
            Q = qf.reshape(Pa - 1, 2); Qf = np.vstack([qL[None, :], Q, qR[None, :]])
            df = Qf[1:] - Qf[:-1]; x, y = Q[:, 0], Q[:, 1]; u = x*x - 1.0; dy_ = y - c_a * u
            th = np.tanh(2.0 * x); wy2_x = (wy2**2) * (1.0 + alpha_w * th)
            dwy2_x = (wy2**2) * alpha_w * 2.0 * (1.0 - th * th)
            G = (2.0 * Q - Qf[:-2] - Qf[2:]) / dta
            G[:, 0] += dta * (4.0 * Vb2 * u * x + 0.5 * dwy2_x * dy_*dy_ - 2.0 * c_a * x * wy2_x * dy_)
            G[:, 1] += dta * (wy2_x * dy_)
            return 0.5 / dta * float(np.sum(df * df)) + dta * float(np.sum(Vb2 * u*u + 0.5 * wy2_x * dy_*dy_)), G.ravel()
        ra = optimize.minimize(rpi_a, q0a.ravel(), jac=True, method='L-BFGS-B', options={'gtol': 1e-12, 'ftol': 1e-15})
        Qa = ra.x.reshape(Pa - 1, 2); Qfa = np.vstack([qL[None, :], Qa, qR[None, :]])
        Ska = 0.5 / dta * float(np.sum((Qfa[1:] - Qfa[:-1]) ** 2))
        fRa = float(np.mean(np.clip(0.5 * (Qa[:, 0] + 1.0), 0.0, 1.0)))
        ld_ia, _, _ = fast_block_tridiag_logdet_prime([hess_2d(Qa[m], sym=True) for m in range(Pa - 1)], dta)
        ld_0La = float(np.sum(np.log(mua[:, None] + dta * evLa[None, :])))
        ld_0Ra = float(np.sum(np.log(mua[:, None] + dta * evRa[None, :])))
        D0_a = float(2.0 * np.sqrt(hb2) * np.sqrt(Ska / (np.pi * dta)) *
                     np.exp(0.5 * ((1.0 - fRa) * ld_0La + fRa * ld_0Ra - ld_ia)) * np.exp(-ra.fun / hb2))
        E_rpi_a = float(np.sqrt(D_eff_a**2 + D0_a**2))
        rat_a = E_rpi_a / E_ex_a
        print(f"    {label:36s}: D_cl={D_cl_a:+.5f}, D_zpe={D_zpe_a:+.5f}, D0_rpi={D0_a:.5f} | E_exact={E_ex_a:.5f}, E_RPI={E_rpi_a:.5f} ({rat_a:.3f}x)")
        assert 0.85 < rat_a < 1.25

    # 1E. Theorem 4 Direct Re-Minimized Strain FD Check on an archived 3D clean DWP
    wi0 = int(np.nonzero(ens_data['d3_w_clean'] == 1)[0][0])
    gi0 = int(ens_data['d3_w_gidx'][wi0])
    g3 = PolydisperseGlass(N=128, dim=3, rho=1.0, seed=1)
    g3.sig = ens_data['d3_g_sig'][gi0].copy(); g3.update_sigma_cache()
    RL0, RR0 = ens_data['d3_w_RL'][wi0].copy(), ens_data['d3_w_RR'][wi0].copy()
    Q3 = com_projection_basis(128, 3)
    evL0, vecL0 = linalg.eigh(Q3.T @ g3.hessian(RL0) @ Q3, check_finite=False)
    evR0, vecR0 = linalg.eigh(Q3.T @ g3.hessian(RR0) @ Q3, check_finite=False)
    Gt0, Ga0 = fast_zpe_gruneisen_dipole_coeff(g3, RL0, RR0, Q3, evL0, vecL0, evR0, vecR0)
    eps_fd = 1e-5
    zpe_vals = []
    for sgn in (+1.0, -1.0):
        E = np.eye(3); E[0, 1] += 0.5 * sgn * eps_fd; E[1, 0] += 0.5 * sgn * eps_fd
        Hbox = g3.L * E
        def q_box(Rinit):
            R_cur = (Rinit @ E.T).copy()
            for _ in range(4):
                _, gr = g3.energy_and_grad(R_cur, H_box=Hbox)
                if float(np.max(np.abs(gr))) < 1e-13:
                    break
                H_int = Q3.T @ g3.hessian(R_cur, H_box=Hbox) @ Q3
                step = Q3 @ linalg.solve(H_int, Q3.T @ gr.ravel(), assume_a='pos')
                R_cur -= step.reshape(128, 3)
            return R_cur
        RLs, RRs = q_box(RL0), q_box(RR0)
        eLs = linalg.eigvalsh(Q3.T @ g3.hessian(RLs, H_box=Hbox) @ Q3, check_finite=False)
        eRs = linalg.eigvalsh(Q3.T @ g3.hessian(RRs, H_box=Hbox) @ Q3, check_finite=False)
        zpe_vals.append(0.5 * float(np.sum(np.sqrt(eRs) - np.sqrt(eLs))))
    fd_01 = (zpe_vals[0] - zpe_vals[1]) / (2.0 * eps_fd)
    rel_err_t4 = abs(fd_01 - Gt0[0, 1]) / max(abs(fd_01), 1e-12)
    print(f"\n[PASS 1E] Theorem 4 Direct Re-Minimized Strain FD (3D glass DWP #0): "
          f"FD={fd_01:.6f} vs Trace={Gt0[0,1]:.6f} (affine={Ga0[0,1]:.6f}, rel_err={rel_err_t4:.2e})")
    assert rel_err_t4 < 1e-4


# ==============================================================================
# SECTION 2: 2D N=400 Real-Glass Infrared Divergence & Sound-Horizon Cure
# ==============================================================================
def check_section_2():
    print("\n=============================================================================")
    print("SECTION 2: 2D N=400 INFRARED DIVERGENCE & INSTANTON SOUND-HORIZON CURE")
    print("=============================================================================")

    # 2A. Raw-coordinate recomputation of all 5 archived 2D N=400 defects
    d400 = np.load(os.path.join(DATA_DIR, "defect_2d_n400.npz"))
    n_def = len(d400['seeds'])
    print(f"[2A] Recomputing {n_def} archived clean 2D N=400 defects from raw atomic coordinates:")
    infos = []
    for k in range(n_def):
        sd = int(d400['seeds'][k])
        g2 = PolydisperseGlass(N=400, dim=2, rho=float(d400['rho']), seed=sd)
        g2.sig = d400['sigs'][k].copy(); g2.update_sigma_cache()
        Ris, RL, RR, Rts = d400['R_is'][k], d400['RL'][k], d400['RR'][k], d400['R_ts'][k]
        _, gis = g2.energy_and_grad(Ris)
        _, gL_f = g2.energy_and_grad(RL)
        _, gR_f = g2.energy_and_grad(RR)
        _, gTS_f = g2.energy_and_grad(Rts)
        assert float(np.max(np.abs(gis))) < 1e-5
        assert float(np.max(np.abs(gL_f))) < 1e-7 and float(np.max(np.abs(gR_f))) < 1e-7
        assert float(np.max(np.abs(gTS_f))) < 5e-4
        mods = g2.elastic_moduli(Ris)
        info = analyze_2d_n400_defect(g2, mods, RL, RR, Rts)
        infos.append((sd, info))
        print(f"  seed={sd:2d}: d_tot={info['d_total']:.4f}, d_core={info['d_core']:.4f}, V_b={info['Vb']:.5f}, "
              f"A_2D={info['A_2d']:.4f}, l_inst={info['l_inst']:.2f}, d2(9.5)/d2(2.5)={info['d2_r95']/info['d2_r25']:.2f}, "
              f"W(256)/S(256)={info['ratio_256']:.4f}, W(256)/W(8)={info['growth_W']:.3f}, err_inf={info['rel_err_inf']:.4f}")
        assert info['d2_r95'] > 1.25 * info['d2_r25']
        assert info['ratio_256'] > 1.10
        assert info['rel_err_inf'] < 0.015

    # Print full discrete k-lattice table for primary defect (index 0, seed=41)
    sd0, inf0 = infos[0]
    print(f"\n  Primary 2D N=400 defect (seed={sd0}) full discrete k-lattice table (S_inst(inf) = {inf0['S_inf']:.6f}):")
    print(f"    gL={inf0['gL']:.3f}, gT={inf0['gT']:.3f}, v_T={inf0['v_T']:.3f}, v_L={inf0['v_L']:.3f}, "
          f"d^2(r<2.5)={inf0['d2_r25']:.5f} -> d^2(r<9.5)={inf0['d2_r95']:.5f}")
    for (L_box, n_m, d2_ph, W_L, S_L) in inf0['rows']:
        print(f"    L={L_box:4d} ({n_m:5d} modes): d2_ph={d2_ph:.5f}, W_MEP={W_L:.6f}, S_inst={S_L:.6f}, W_MEP/S_inst={W_L/S_L:.4f}")

    # Quantify defect-to-defect / platform variation across the 5 independent defects
    A_arr = np.array([x[1]['A_2d'] for x in infos])
    l_arr = np.array([x[1]['l_inst'] for x in infos])
    r_arr = np.array([x[1]['ratio_256'] for x in infos])
    e_arr = np.array([x[1]['rel_err_inf'] for x in infos])
    print(f"  5-defect variation: A_2D in [{A_arr.min():.4f}, {A_arr.max():.4f}] (med {np.median(A_arr):.4f}), "
          f"l_inst in [{l_arr.min():.2f}, {l_arr.max():.2f}] (med {np.median(l_arr):.2f}), "
          f"W(256)/S(256) in [{r_arr.min():.4f}, {r_arr.max():.4f}] (med {np.median(r_arr):.4f}), max err_inf={e_arr.max():.4f}")

    # 2B. Platform-robust live 2D N=400 defect search from scratch (no precomputed data)
    t_live = time.time()
    live_found = None
    for sd in (41, 17, 23, 29, 31, 37, 47, 53, 61, 67, 71, 79):
        g2 = PolydisperseGlass(N=400, dim=2, rho=1.0, seed=sd)
        Req = g2.swap_mc_equilibrate(g2.init_random_config(), T=0.25, n_sweeps=30)
        Ris, Uis, _ = g2.quench(Req, gtol=1e-9)
        mods = g2.elastic_moduli(Ris)
        for T_md in (0.10, 0.125):
            pairs = g2.run_md_dwp_search(Ris, T_md=T_md, n_steps=1200, quench_every=40, d_min=0.18, d_max=3.2)
            for (RL, RR, UL, UR, d) in pairs[:6]:
                for (aL, aR, uL, uR, neb) in resolve_elementary_dwp(g2, RL, RR, max_depth=1, n_images=13, maxiter=300):
                    Vb = neb['U_ts'] - 0.5 * (uL + uR)
                    if Vb > 2e-3 and neb['fmax'] < 5e-3:
                        inf_l = analyze_2d_n400_defect(g2, mods, aL, aR, neb['R_ts'])
                        if inf_l['d2_r95'] > 1.15 * inf_l['d2_r25'] and inf_l['ratio_256'] > 1.05:
                            live_found = (sd, T_md, inf_l)
                            break
                if live_found is not None:
                    break
            if live_found is not None:
                break
        if live_found is not None:
            break
    assert live_found is not None, "Live platform-robust 2D N=400 defect search failed!"
    sdl, tmdl, infl = live_found
    assert infl['rel_err_inf'] < 0.015 and infl['rows'][-1][3] > infl['rows'][0][3]
    print(f"[PASS 2B] Live 2D N=400 search from scratch in {time.time()-t_live:.1f}s "
          f"(seed={sdl}, T_md={tmdl}): d_tot={infl['d_total']:.3f}, V_b={infl['Vb']:.4f}, "
          f"l_inst={infl['l_inst']:.2f}, W(256)/S(256)={infl['ratio_256']:.4f}, err_inf={infl['rel_err_inf']:.4f}")


# ==============================================================================
# SECTION 3: 1,060-Glass Archive Integrity Audit + Stratified Raw Recomputation + Live 3D/2D Smoke Test
# ==============================================================================
def check_section_3(ens_data, full_recompute=False):
    print("\n=============================================================================")
    print("SECTION 3: 1,060-GLASS ARCHIVE INTEGRITY, RAW RECOMPUTATION, & LIVE PIPELINE")
    print("=============================================================================")
    t0 = time.time()

    # 3A. Verify 100% of raw atomic glass inherent structures & 100% of raw DWP classical invariants
    for dim, N in [(3, 128), (2, 144)]:
        p = f'd{dim}_'
        g = PolydisperseGlass(N=N, dim=dim, rho=1.0, seed=1)
        n_g = len(ens_data[p + 'g_seed'])
        n_w = len(ens_data[p + 'w_gidx'])
        max_e_err, max_gis = 0.0, 0.0
        for i in range(n_g):
            g.sig = ens_data[p + 'g_sig'][i].copy(); g.update_sigma_cache()
            U, gr = g.energy_and_grad(ens_data[p + 'g_Ris'][i])
            max_e_err = max(max_e_err, abs(U / N - float(ens_data[p + 'g_eIS'][i])))
            max_gis = max(max_gis, float(np.max(np.abs(gr))))
        assert max_e_err < 1e-10 and max_gis < 1e-5

        max_d_err, max_vb_err, max_gcl_err, max_gwf = 0.0, 0.0, 0.0, 0.0
        for wi in range(n_w):
            gi = int(ens_data[p + 'w_gidx'][wi])
            g.sig = ens_data[p + 'g_sig'][gi].copy(); g.update_sigma_cache()
            RL, RR, Rts = ens_data[p + 'w_RL'][wi], ens_data[p + 'w_RR'][wi], ens_data[p + 'w_Rts'][wi]
            UL, grL = g.energy_and_grad(RL)
            UR, grR = g.energy_and_grad(RR)
            Uts = g.energy_only(Rts)
            max_gwf = max(max_gwf, float(np.max(np.abs(grL))), float(np.max(np.abs(grR))))
            RRu = g.unwrap_relative(RL, RR)
            d_c = float(np.linalg.norm(RRu - RL))
            Vb = Uts - 0.5 * (UL + UR)
            gam = g.V * (g.virial_stress(RRu) - g.virial_stress(RL))
            _, gT = tensor_invariants(gam, dim)
            max_d_err = max(max_d_err, abs(d_c - float(ens_data[p + 'w_d_chord'][wi])))
            max_vb_err = max(max_vb_err, abs(Vb - float(ens_data[p + 'w_V_b'][wi])))
            max_gcl_err = max(max_gcl_err, abs(gT - float(ens_data[p + 'w_gamma_T_cl'][wi])))
        assert max_gwf < 1e-6 and max_d_err < 1e-8 and max_vb_err < 1e-8 and max_gcl_err < 1e-8

        # Amorphicity audit (Q_6 in 3D, |psi_6| in 2D) across all stability groups (20 glasses per group)
        Tfs = sorted(set(np.round(ens_data[p + 'g_Tf'], 4)), reverse=True)
        ord_strs = []
        for Tf in Tfs:
            idxs = np.nonzero(np.abs(ens_data[p + 'g_Tf'] - Tf) < 1e-6)[0][:20]
            if dim == 3:
                ov = [global_steinhardt_Q6_3d(ens_data[p + 'g_Ris'][k], ens_data[p + 'g_sig'][k], g.L) for k in idxs]
                assert np.mean(ov) < 0.12
                ord_strs.append(f"Tf={Tf:.3f}:Q6={np.mean(ov):.4f}")
            else:
                ov = [global_hexatic_psi6_2d(ens_data[p + 'g_Ris'][k], ens_data[p + 'g_sig'][k], g.L) for k in idxs]
                assert np.mean(ov) < 0.25
                ord_strs.append(f"Tf={Tf:.3f}:|psi6|={np.mean(ov):.4f}")
        print(f"[PASS 3A-{dim}D] Verified 100% of {n_g} glasses (max_e_err={max_e_err:.1e}, max_gIS={max_gis:.1e}) "
              f"& {n_w} DWPs (max_gW={max_gwf:.1e}, max_Vb_err={max_vb_err:.1e}, max_gcl_err={max_gcl_err:.1e})")
        print(f"            Amorphicity (zero crystallization): " + ", ".join(ord_strs))

    # Full dN-dimensional RPI + continuum fluctuation determinant + Theorem 4 raw-coordinate audit
    audit_count = 0
    max_s_rel, max_lf_err, max_zpe_err, max_gzc_rel, max_d0_rel = 0.0, 0.0, 0.0, 0.0, 0.0
    for dim, N, Tfs in [(3, 128, [0.200, 0.100, 0.070, 0.060]), (2, 144, [0.250, 0.150, 0.120])]:
        p = f'd{dim}_'
        g = PolydisperseGlass(N=N, dim=dim, rho=1.0, seed=1)
        Q_com = com_projection_basis(N, dim)
        for Tf in Tfs:
            w_cand = [
                wi for wi in range(len(ens_data[p + 'w_gidx']))
                if ens_data[p + 'w_clean'][wi] == 1 and abs(ens_data[p + 'g_Tf'][int(ens_data[p + 'w_gidx'][wi])] - Tf) < 1e-6
            ]
            w_sel = w_cand if full_recompute else w_cand[:2]
            for wi in w_sel:
                gi = int(ens_data[p + 'w_gidx'][wi])
                g.sig = ens_data[p + 'g_sig'][gi].copy(); g.update_sigma_cache()
                RL, RR = ens_data[p + 'w_RL'][wi], ens_data[p + 'w_RR'][wi]
                neb = {
                    'images': ens_data[p + 'w_imgs'][wi],
                    'energies': ens_data[p + 'w_eneb'][wi],
                    's_mep': ens_data[p + 'w_smep'][wi],
                    'L_mep': float(ens_data[p + 'w_L_mep'][wi]),
                    'i_saddle': int(ens_data[p + 'w_isad'][wi]),
                    'R_ts': ens_data[p + 'w_Rts'][wi],
                    'U_ts': float(ens_data[p + 'w_eneb'][wi][int(ens_data[p + 'w_isad'][wi])]),
                }
                rec = analyze_dwp_full(g, RL, RR, neb, Q_com, P_beads=20)
                assert rec is not None and rec['rpi_clean']
                s_ref = float(ens_data[p + 'w_S_inst'][wi])
                lf_ref = float(ens_data[p + 'w_log_F_trans_cont'][wi])
                zpe_ref = float(ens_data[p + 'w_delta_Omega_zpe'][wi])
                gzc_ref = float(ens_data[p + 'w_gamma_T_zc'][wi])
                d0_ref = float(ens_data[p + 'w_hb_Delta0_multi'][wi][0])
                max_s_rel = max(max_s_rel, abs(rec['S_inst'] - s_ref) / max(s_ref, 1e-12))
                max_lf_err = max(max_lf_err, abs(rec['log_F_trans_cont'] - lf_ref))
                max_zpe_err = max(max_zpe_err, abs(rec['delta_Omega_zpe'] - zpe_ref))
                max_gzc_rel = max(max_gzc_rel, abs(rec['gamma_T_zc'] - gzc_ref) / max(gzc_ref, 1e-12))
                if d0_ref > 1e-30:
                    max_d0_rel = max(max_d0_rel, abs(rec['hbar_results'][0.008]['Delta0_multi'] - d0_ref) / d0_ref)
                audit_count += 1
    assert max_s_rel < 1e-4 and max_lf_err < 2e-2 and max_zpe_err < 1e-7 and max_gzc_rel < 1e-4
    print(f"[PASS 3A-RPI] Full raw-coordinate dN-dimensional RPI + det + Thm 4 audit on {audit_count} stratified clean DWPs "
          f"in {time.time()-t0:.1f}s:")
    print(f"              max rel_err(S_inst)={max_s_rel:.2e}, max err(logF_tr)={max_lf_err:.2e}, "
          f"max err(dOm_zpe)={max_zpe_err:.2e}, max rel_err(gT_zc)={max_gzc_rel:.2e}, max rel_err(D0_multi)={max_d0_rel:.2e}")

    # 3B. Live fresh-machine end-to-end 3D & 2D pipeline smoke test from scratch
    t_sm = time.time()
    for dim, N, Tf, Tmd, n_st, seeds in [
        (3, 128, 0.28, 0.055, 1600, list(range(7101, 7117))),
        (2, 144, 0.32, 0.120, 2000, list(range(8101, 8117))),
    ]:
        Q_com = com_projection_basis(N, dim)
        live_rec = None
        for sd in seeds:
            g = PolydisperseGlass(N=N, dim=dim, rho=1.0, seed=sd)
            R = g.swap_mc_equilibrate(g.init_random_config(), T=Tf, n_sweeps=35)
            Ris, Uis, _ = g.quench(R, gtol=1e-9)
            pairs = g.run_md_dwp_search(Ris, T_md=Tmd, n_steps=n_st, quench_every=40)
            for (RL, RR, UL, UR, d) in pairs[:6]:
                for (aL, aR, uL, uR, neb) in resolve_elementary_dwp(g, RL, RR, max_depth=1, n_images=13, maxiter=300):
                    rec = analyze_dwp_full(g, aL, aR, neb, Q_com, P_beads=20)
                    if rec is not None and rec['rpi_clean']:
                        live_rec = (sd, rec)
                        break
                if live_rec is not None:
                    break
            if live_rec is not None:
                break
        assert live_rec is not None, f"Live fresh-machine {dim}D smoke test failed to find a clean DWP!"
        sd, rec = live_rec
        assert rec['cc_ratio'] < 1.0 and rec['gamma_T_zna'] > 1.5 * rec['gamma_T_za']
        print(f"[PASS 3B-{dim}D] Live end-to-end {dim}D N={N} (seed={sd}): S/W={rec['cc_ratio']:.4f}<1, "
              f"logF_tr={rec['log_F_trans_cont']:+.2f}, Thm4 NA/aff={rec['gamma_T_zna']/rec['gamma_T_za']:.1f}x")
    print(f"            Live 3D+2D end-to-end smoke test completed in {time.time()-t_sm:.1f}s.")


# ==============================================================================
# SECTION 4: Fast Vectorized Statistics, Microscopic L_th, & 4000-Resample Bootstrap
# ==============================================================================
def kde_at_zero_onesided(vals):
    """Exact STM one-sided reflection KDE p_{|Delta|}(0+) for nonnegative |Delta|."""
    n = len(vals)
    if n < 2:
        return np.nan
    s = float(np.sqrt(np.mean(vals * vals)))
    if s < 1e-12:
        return np.nan
    bw = max(1.06 * s * (n ** (-0.2)), 1e-6)
    return 2.0 * float(np.mean(np.exp(-0.5 * (vals / bw) ** 2)) / (np.sqrt(2.0 * np.pi) * bw))


def p_log_delta0_fast(arr, lo, hi):
    v = arr[arr > 1e-300]
    n = len(v)
    if n < 2:
        return 0.0
    ld = np.log(v)
    bw = max(1.06 * float(np.std(ld)) * (n ** (-0.2)), 1.5)
    gr = np.linspace(lo, hi, 40)
    diff = (ld[:, None] - gr[None, :]) / bw
    return float(np.mean(np.exp(-0.5 * diff * diff)) / (np.sqrt(2.0 * np.pi) * bw))


def prepare_group_arrays(ens_data, dim, Tf):
    p = f'd{dim}_'
    N_at = int(ens_data[p + 'N'])
    L_box = N_at ** (1.0 / dim)
    g_idxs = np.nonzero(np.abs(ens_data[p + 'g_Tf'] - Tf) < 1e-6)[0]
    g_map = {int(gi): k for k, gi in enumerate(g_idxs)}
    n_g = len(g_idxs)

    vT_mean = float(np.mean(ens_data[p + 'g_vT'][g_idxs]))
    vL_mean = float(np.mean(ens_data[p + 'g_vL'][g_idxs]))

    w_gidx = ens_data[p + 'w_gidx']
    w_clean = ens_data[p + 'w_clean']
    clean_wis = []
    per_glass_loc = [[] for _ in range(n_g)]
    for wi in range(len(w_gidx)):
        gi = int(w_gidx[wi])
        if gi in g_map and w_clean[wi] == 1:
            per_glass_loc[g_map[gi]].append(len(clean_wis))
            clean_wis.append(wi)

    n_c = len(clean_wis)
    wis = np.array(clean_wis, dtype=np.int64)
    w_arr = {}
    if n_c > 0:
        gis_c = ens_data[p + 'w_gidx'][wis]
        w_arr['w_scale'] = ens_data[p + 'g_single'][gis_c].astype(float) / np.maximum(ens_data[p + 'g_analyzed'][gis_c], 1)
        for k in ['d_chord', 'tortuosity', 'PR_atom', 'Delta_cl', 'V_b', 'W_mep', 'S_inst', 'cc_ratio',
                  'log_F_trans_cont', 'Lambda_adiab_cont', 'nonadiab_boost', 'delta_Omega_zpe',
                  'delta_Omega_ts_perp', 'gamma_L_cl', 'gamma_T_cl', 'gamma_L_zc', 'gamma_T_zc',
                  'gamma_T_za', 'gamma_T_zna', 'tau_b_inst']:
            w_arr[k] = ens_data[p + 'w_' + k][wis].astype(float)
        for k in ['Delta0_1d_mep', 'Delta0_multi', 'Delta_eff', 'melted_1d', 'melted_multi',
                  'log_ratio_multi_1d', 'gamma_L_tot', 'gamma_T_tot', 'gamma_T_zpe']:
            w_arr['hb_' + k] = ens_data[p + 'w_hb_' + k][wis].astype(float)
        tails = np.array([
            continuum_phonon_tail_action(w_arr['gamma_L_cl'][i], w_arr['gamma_T_cl'][i], vL_mean, vT_mean, 1.0, L_box, w_arr['tau_b_inst'][i], dim=dim)
            for i in range(n_c)
        ])
        w_arr['dS_tail'] = tails[:, 0]
        w_arr['dS_full'] = tails[:, 1]
        w_arr['dS_FC'] = tails[:, 2]
        # Pre-apply phonon tail factor to Delta0_multi for all 3 materials!
        hbs = np.array([m['hb'] for m in MATERIALS])[None, :]
        w_arr['hb_D0_m_tail'] = w_arr['hb_Delta0_multi'] * np.exp(-w_arr['dS_tail'][:, None] / hbs)

    return {
        'dim': dim, 'N_at': N_at, 'Tf': Tf, 'n_g': n_g, 'n_c': n_c,
        'g_eIS': ens_data[p + 'g_eIS'][g_idxs],
        'g_G': ens_data[p + 'g_G'][g_idxs],
        'g_K': ens_data[p + 'g_K'][g_idxs],
        'g_ML': ens_data[p + 'g_ML'][g_idxs],
        'g_vT': ens_data[p + 'g_vT'][g_idxs],
        'g_vL': ens_data[p + 'g_vL'][g_idxs],
        'g_cand_dd': ens_data[p + 'g_cand_dd'][g_idxs],
        'g_single': ens_data[p + 'g_single'][g_idxs],
        'per_glass': [np.array(lst, dtype=np.int64) for lst in per_glass_loc],
        'w': w_arr,
    }


def eval_group_idx(grp, g_sel, mat, hb_idx, T_cal=0.5, t_exp=1.0, d_cut=0.04):
    dim, N_at = grp['dim'], grp['N_at']
    n_s = len(g_sel)
    G = float(np.mean(grp['g_G'][g_sel]))
    M_L = float(np.mean(grp['g_ML'][g_sel]))
    vT = float(np.mean(grp['g_vT'][g_sel]))
    vL = float(np.mean(grp['g_vL'][g_sel]))

    # Gather selected clean DWP indices
    lists = [grp['per_glass'][i] for i in g_sel if len(grp['per_glass'][i]) > 0]
    if not lists:
        return None
    w_sel = np.concatenate(lists)
    if len(w_sel) < 2:
        return None

    w = grp['w']
    ws = w['w_scale'][w_sel]
    rho_bist = float(np.sum(ws)) / (n_s * N_at)
    Dcl = w['Delta_cl'][w_sel]
    d_ch = w['d_chord'][w_sel]
    gT_cl = w['gamma_T_cl'][w_sel]
    unm1 = w['hb_melted_1d'][w_sel, hb_idx] < 0.5
    unmm = w['hb_melted_multi'][w_sel, hb_idx] < 0.5
    f1, fm = float(np.mean(unm1)), float(np.mean(unmm))
    d_eff = w['hb_Delta_eff'][w_sel, hb_idx]
    D0_1 = w['hb_Delta0_1d_mep'][w_sel, hb_idx]
    D0_m = w['hb_D0_m_tail'][w_sel, hb_idx]

    E_Q_sim = 1.0 / mat['eps_K']
    lo_d0, hi_d0 = 1e-6 * E_Q_sim, E_Q_sim
    lo_ln, hi_ln = math.log(lo_d0), math.log(hi_d0)

    n1, nm = int(np.sum(unm1)), int(np.sum(unmm))
    p0_1 = kde_at_zero_onesided(Dcl[unm1]) if n1 >= 2 else kde_at_zero_onesided(Dcl)
    p0_m = kde_at_zero_onesided(np.abs(d_eff[unmm])) if nm >= 2 else kde_at_zero_onesided(np.abs(d_eff))
    pl1 = p_log_delta0_fast(D0_1[unm1], lo_ln, hi_ln) if n1 >= 2 else 0.0
    plm = p_log_delta0_fast(D0_m[unmm], lo_ln, hi_ln) if nm >= 2 else 0.0

    Pb1 = rho_bist * f1 * (p0_1 if np.isfinite(p0_1) else 0.0) * pl1
    Pbm = rho_bist * fm * (p0_m if np.isfinite(p0_m) else 0.0) * plm

    in_win = unmm & (np.abs(d_eff) < d_cut) & (D0_m >= lo_d0) & (D0_m <= hi_d0)
    Pbm_win = float(np.sum(ws[in_win])) / (n_s * N_at * d_cut * (hi_ln - lo_ln))

    gT_cl_rms1 = 0.5 * float(np.sqrt(np.mean(gT_cl[unm1]**2))) if n1 > 0 else 0.5 * float(np.sqrt(np.mean(gT_cl**2)))
    gT_cl_rmsm = 0.5 * float(np.sqrt(np.mean(gT_cl[unmm]**2))) if nm > 0 else gT_cl_rms1
    gT_tot_arr = 0.5 * w['hb_gamma_T_tot'][w_sel, hb_idx]
    gL_tot_arr = 0.5 * w['hb_gamma_L_tot'][w_sel, hb_idx]
    gT_tot_rms = float(np.sqrt(np.mean(gT_tot_arr[unmm]**2))) if nm > 0 else float(np.sqrt(np.mean(gT_tot_arr**2)))
    gL_tot_rms = float(np.sqrt(np.mean(gL_tot_arr[unmm]**2))) if nm > 0 else float(np.sqrt(np.mean(gL_tot_arr**2)))
    gT_tot_med = float(np.median(gT_tot_arr[unmm])) if nm > 0 else float(np.median(gT_tot_arr))

    C1 = Pb1 * (gT_cl_rms1 ** 2) / G
    Cm_cl = Pbm * (gT_cl_rmsm ** 2) / G
    Cm_tot = Pbm * (gT_tot_rms ** 2) / G
    Cm_med = Pbm * (gT_tot_med ** 2) / G
    CL_tot = Pbm * (gL_tot_rms ** 2) / M_L
    Qinv = 0.5 * np.pi * Cm_tot

    eps_J = mat['eps_K'] * KB_SI
    vol_m3 = mat['sigma_m'] ** dim
    rho_SI = (mat['m_amu'] * AMU_SI) / (mat['sigma_m'] ** 3)
    vT_SI = vT * np.sqrt(eps_J / (mat['m_amu'] * AMU_SI))
    vL_SI = vL * np.sqrt(eps_J / (mat['m_amu'] * AMU_SI))
    Pb1_SI = Pb1 / (eps_J * vol_m3)
    Pbm_SI = Pbm / (eps_J * vol_m3)
    Pbm_win_SI = Pbm_win / (eps_J * vol_m3)

    if dim == 3:
        L_th, tau_pk = compute_stm_L_th(gL_tot_rms * eps_J, gT_tot_rms * eps_J, vL_SI, vT_SI, rho_SI, T_K=T_cal, t_exp_s=t_exp)
        c1_SI = (np.pi**2 / 6.0) * (KB_SI**2) * Pbm_SI * L_th
        kap_T2 = (KB_SI**3 / (6.0 * np.pi * HBAR_SI**2)) * (
            1.0 / max(CL_tot * vL_SI, 1e-30) + 2.0 / max(Cm_tot * vT_SI, 1e-30)
        ) if Cm_tot > 0 else np.nan
    else:
        L_th, tau_pk, c1_SI, kap_T2 = np.nan, np.nan, np.nan, np.nan

    d0_act = D0_m[unmm & (D0_m > 1e-300) & (D0_m < E_Q_sim)]
    L_emp = float(np.log(2.0 * E_Q_sim / np.min(d0_act))) if len(d0_act) > 0 else np.nan
    med_enh = float(np.exp(np.median(w['hb_log_ratio_multi_1d'][w_sel, hb_idx][unmm]))) if nm > 0 else np.nan

    p_unc_D, tan_d_unc = np.nan, np.nan
    if mat['q_star'] > 0 and dim == 3:
        d_rms = float(np.sqrt(np.mean(d_ch[unmm]**2))) * mat['sigma_m'] if nm > 0 else float(np.sqrt(np.mean(d_ch**2))) * mat['sigma_m']
        p_unc = 0.5 * mat['q_star'] * E_CHG * d_rms
        p_unc_D = p_unc / DEBYE
        tan_d_unc = (np.pi * Pbm_SI * p_unc**2) / (3.0 * EPS0_SI * mat['eps_r'])

    return {
        'n_clean': len(w_sel), 'n_unm1': n1, 'n_unmm': nm,
        'f1': f1, 'fm': fm, 'rho_bist': rho_bist,
        'p0_1': p0_1, 'p0_m': p0_m, 'Pb1': Pb1, 'Pbm': Pbm,
        'Pb1_SI': Pb1_SI, 'Pbm_SI': Pbm_SI, 'Pbm_win_SI': Pbm_win_SI, 'n_win': int(np.sum(in_win)),
        'L_th': L_th, 'tau_pk': tau_pk, 'L_emp': L_emp, 'med_enh': med_enh,
        'c1_SI': c1_SI, 'C1': C1, 'Cm_cl': Cm_cl, 'Cm_tot': Cm_tot, 'Cm_med': Cm_med,
        'CL_tot': CL_tot, 'Qinv': Qinv, 'kap_T2': kap_T2,
        'p_unc_D': p_unc_D, 'tan_d_unc': tan_d_unc,
    }


def cluster_bootstrap(grp, mat, hb_idx, n_boot=4000, seed=2026):
    rng = np.random.default_rng(seed)
    n_g = grp['n_g']
    keys = ['rho_bist', 'fm', 'Pb1_SI', 'Pbm_SI', 'Pbm_win_SI', 'L_th', 'c1_SI', 'C1', 'Cm_cl', 'Cm_tot', 'Cm_med', 'Qinv', 'kap_T2', 'tan_d_unc']
    vals = {k: np.full(n_boot, np.nan) for k in keys}
    for b in range(n_boot):
        g_sel = rng.integers(0, n_g, size=n_g)
        r = eval_group_idx(grp, g_sel, mat, hb_idx)
        if r is None:
            for k in ['rho_bist', 'Pbm_SI', 'Pbm_win_SI', 'c1_SI', 'Cm_cl', 'Cm_tot', 'Qinv', 'tan_d_unc']:
                vals[k][b] = 0.0
            continue
        for k in keys:
            vals[k][b] = r[k]
    ci = {}
    for k in keys:
        a = vals[k][np.isfinite(vals[k])]
        ci[k] = (float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))) if len(a) >= 20 else (np.nan, np.nan)
    return ci, vals


def check_section_4(ens_data):
    print("\n=============================================================================")
    print("SECTION 4: FULL 3D (696 GLASSES) & 2D (364 GLASSES) TABLES & BOOTSTRAP CIs")
    print("=============================================================================")
    t0 = time.time()

    # 3D multi-stability ensemble
    grps_3d = {Tf: prepare_group_arrays(ens_data, 3, Tf) for Tf in [0.200, 0.100, 0.070, 0.060]}
    store_3d = {}
    all_w3 = []
    eIS_3d, G_3d, rho_3d = {}, {}, {}

    for Tf in [0.200, 0.100, 0.070, 0.060]:
        grp = grps_3d[Tf]
        w = grp['w']
        all_w3.append(w)
        n_g = grp['n_g']
        eIS_3d[Tf] = float(np.mean(grp['g_eIS']))
        G_3d[Tf] = float(np.mean(grp['g_G']))
        rho_3d[Tf] = float(np.sum(w['w_scale'])) / (n_g * grp['N_at'])

        print(f"\n--- 3D T_f={Tf:.3f} (N_g={n_g}, cand_dd={int(np.sum(grp['g_cand_dd']))}, "
              f"single={int(np.sum(grp['g_single']))}, clean={grp['n_c']}, rho_bist={rho_3d[Tf]:.5f}/atom) ---")
        print(f"  Bulk: e_IS={eIS_3d[Tf]:.5f}±{np.std(grp['g_eIS'])/np.sqrt(n_g):.5f}, "
              f"G={G_3d[Tf]:.3f}±{np.std(grp['g_G'])/np.sqrt(n_g):.3f}, "
              f"K={np.mean(grp['g_K']):.3f}, v_T={np.mean(grp['g_vT']):.3f}, v_L={np.mean(grp['g_vL']):.3f}")
        print(f"  Geom: med d={np.median(w['d_chord']):.3f}, L/d={np.median(w['tortuosity']):.3f}, "
              f"PR={np.median(w['PR_atom']):.1f}, V_b={np.median(w['V_b']):.4f}, D_cl={np.median(w['Delta_cl']):.4f}")
        print(f"  Act:  med W_mep={np.median(w['W_mep']):.4f}, S_inst={np.median(w['S_inst']):.4f}, "
              f"CC mean={np.mean(w['cc_ratio']):.4f}, med={np.median(w['cc_ratio']):.4f}, frac<1={np.mean(w['cc_ratio']<1):.3f}")
        print(f"  Det:  med logF_tr={np.median(w['log_F_trans_cont']):+.3f} "
              f"(adiab={np.median(w['Lambda_adiab_cont']):+.3f}, nonadiab={np.median(w['nonadiab_boost']):+.3f})")
        print(f"  ZPE:  med dOm_ts_perp={np.median(w['delta_Omega_ts_perp']):+.3f} "
              f"(frac<0={np.mean(w['delta_Omega_ts_perp']<0):.2f}), std(dOm_zpe)={np.std(w['delta_Omega_zpe']):.2f}")
        print(f"  Thm2: med dS_tail/S_inst={np.median(w['dS_tail']/w['S_inst']):.4f}, "
              f"med dS_full/dS_FC={np.median(w['dS_full']/w['dS_FC']):.3f}")
        na_rms_rat = float(np.sqrt(np.mean(w['gamma_T_zna']**2)) / np.sqrt(np.mean(w['gamma_T_za']**2)))
        na_med_rat = float(np.median(w['gamma_T_zna'] / np.maximum(w['gamma_T_za'], 1e-9)))
        print(f"  Thm4: rms gT_cl={0.5*np.sqrt(np.mean(w['gamma_T_cl']**2)):.3f} | "
              f"ZPE rms={0.5*np.sqrt(np.mean(w['gamma_T_zc']**2)):.1f} (med={0.5*np.median(w['gamma_T_zc']):.1f}), "
              f"aff={0.5*np.sqrt(np.mean(w['gamma_T_za']**2)):.1f}, NA={0.5*np.sqrt(np.mean(w['gamma_T_zna']**2)):.1f} "
              f"(rms NA/aff={na_rms_rat:.1f}x, med NA/aff={na_med_rat:.1f}x)")

        assert float(np.mean(w['cc_ratio'] < 1.0)) >= 0.98
        assert na_rms_rat > 5.0

        all_idx = np.arange(n_g)
        for hb_idx, mat in enumerate(MATERIALS):
            r = eval_group_idx(grp, all_idx, mat, hb_idx, T_cal=0.5, t_exp=1.0)
            ci, bvals = cluster_bootstrap(grp, mat, hb_idx, n_boot=4000, seed=2026 + hb_idx * 10 + int(Tf * 1000))
            store_3d[(Tf, hb_idx)] = (r, ci, bvals)
            print(f"  [{mat['name']:17s}] surv 1D={r['f1']:.2f}({r['n_unm1']:2d})->m={r['fm']:.2f}({r['n_unmm']:2d}) | "
                  f"med(D0m/1D)={r['med_enh']:6.1f}x | p0m/1D={r['p0_m']/r['p0_1']:.2f}")
            print(f"    Pbar_1D={r['Pb1_SI']:.2e} [{ci['Pb1_SI'][0]:.2e},{ci['Pb1_SI'][1]:.2e}] -> "
                  f"Pbar_m={r['Pbm_SI']:.2e} [{ci['Pbm_SI'][0]:.2e},{ci['Pbm_SI'][1]:.2e}] (win={r['Pbm_win_SI']:.2e}, n_w={r['n_win']})")
            print(f"    L_th={r['L_th']:.2f} [{ci['L_th'][0]:.2f},{ci['L_th'][1]:.2f}] (L_emp={r['L_emp']:.1f}) | "
                  f"c1={r['c1_SI']:.2f} [{ci['c1_SI'][0]:.2f},{ci['c1_SI'][1]:.2f}] J/(m3 K2)")
            print(f"    C_T: 1D={r['C1']:.2e}, m(cl)={r['Cm_cl']:.2e} [{ci['Cm_cl'][0]:.2e},{ci['Cm_cl'][1]:.2e}], "
                  f"m(tot)={r['Cm_tot']:.2e} [{ci['Cm_tot'][0]:.2e},{ci['Cm_tot'][1]:.2e}] (med-g={r['Cm_med']:.2e})")
            print(f"    Q0^-1={r['Qinv']:.2e} [{ci['Qinv'][0]:.2e},{ci['Qinv'][1]:.2e}] | "
                  f"kap/T2={r['kap_T2']:.2e} [{ci['kap_T2'][0]:.2e},{ci['kap_T2'][1]:.2e}]")
            if mat['q_star'] > 0:
                print(f"    Diel: p_unc={r['p_unc_D']:.2f}D | tan_d(eta=1)={r['tan_d_unc']:.2e} [{ci['tan_d_unc'][0]:.2e},{ci['tan_d_unc'][1]:.2e}] "
                      f"| (0.5)={0.25*r['tan_d_unc']:.2e} | (0.2)={0.04*r['tan_d_unc']:.2e} [{0.04*ci['tan_d_unc'][0]:.2e},{0.04*ci['tan_d_unc'][1]:.2e}] | (0.1)={0.01*r['tan_d_unc']:.2e}")

    # Strict monotonic 3D stability assertions (directly addressing Reviewer Requests 2 & 3)
    assert eIS_3d[0.200] > eIS_3d[0.100] > eIS_3d[0.070] > eIS_3d[0.060]
    assert G_3d[0.200] < G_3d[0.100] < G_3d[0.070] < G_3d[0.060]
    assert rho_3d[0.200] > rho_3d[0.100] > rho_3d[0.070] > rho_3d[0.060]
    for hb_idx, mat in enumerate(MATERIALS):
        for key in ['Pbm_SI', 'c1_SI', 'Cm_tot']:
            vals_seq = [store_3d[(Tf, hb_idx)][0][key] for Tf in [0.200, 0.100, 0.070, 0.060]]
            assert vals_seq[0] > vals_seq[1] > vals_seq[2] > vals_seq[3], f"Non-monotonic {mat['name']} {key}: {vals_seq}"
        # At ordinary liquid-cooled T_f=0.100, all 3 materials (including Argon!) lie inside [1e-4, 1e-3]
        assert 1e-4 <= store_3d[(0.100, hb_idx)][0]['Cm_tot'] <= 1e-3

    # Stability depletion ratios with 95% CIs
    print("\n--- 3D Stability Depletion Ratios (4000-Resample Independent-Glass Bootstrap) ---")
    for hb_idx, mat in enumerate(MATERIALS):
        print(f"  [{mat['name']}]")
        for (Ta, Tb) in [(0.200, 0.100), (0.200, 0.070), (0.200, 0.060), (0.100, 0.060)]:
            ra, _, ba = store_3d[(Ta, hb_idx)]
            rb, _, bb = store_3d[(Tb, hb_idx)]
            for key, lbl in [('rho_bist', 'rho_bist'), ('Pbm_SI', 'Pbar_m'), ('c1_SI', 'C_p/T'), ('Cm_tot', 'C_T(tot)')]:
                pt = ra[key] / max(rb[key], 1e-300)
                m = (ba[key] > 0) & (bb[key] > 0) & np.isfinite(ba[key]) & np.isfinite(bb[key])
                rats = ba[key][m] / bb[key][m]
                lo, hi = float(np.percentile(rats, 2.5)), float(np.percentile(rats, 97.5))
                p_gt1 = float(np.mean(rats > 1.0))
                print(f"    {Ta:.3f}->{Tb:.3f} {lbl:8s}: {pt:6.1f}x [95% CI: {lo:5.1f}x, {hi:6.1f}x] (P(depl>1)={p_gt1:.4f})")
                if (Ta, Tb) in [(0.200, 0.070), (0.200, 0.060), (0.100, 0.060)]:
                    assert lo > 1.0 and p_gt1 > 0.98

    # L_th(T, t_exp) sensitivity table at T_f = 0.070
    print("\n--- Microscopic STM L_th(T, t_exp) Sensitivity (3D T_f=0.070) ---")
    grp07 = grps_3d[0.070]
    idx07 = np.arange(grp07['n_g'])
    for hb_idx, mat in enumerate(MATERIALS):
        parts = []
        for T_k in (0.1, 0.5, 1.0):
            for t_s in (1e-3, 1.0, 1e2):
                rs = eval_group_idx(grp07, idx07, mat, hb_idx, T_cal=T_k, t_exp=t_s)
                parts.append(f"T={T_k}K,t={t_s:g}s:{rs['L_th']:.2f}")
        print(f"  {mat['name']:17s}: " + " | ".join(parts))

    # Pooled 3D unmelted vs melted ZPE Grüneisen test
    gT_cl_all = np.concatenate([w['gamma_T_cl'] for w in all_w3])
    hb_mm_all = np.concatenate([w['hb_melted_multi'] for w in all_w3], axis=0)
    hb_gT_tot_all = np.concatenate([w['hb_gamma_T_tot'] for w in all_w3], axis=0)
    hb_gT_zpe_all = np.concatenate([w['hb_gamma_T_zpe'] for w in all_w3], axis=0)
    print(f"\n--- Pooled 3D Clean DWPs (N_clean={len(gT_cl_all)}) Unmelted vs Melted ZPE Grüneisen ---")
    for hb_idx, mat in enumerate(MATERIALS):
        unm = hb_mm_all[:, hb_idx] < 0.5
        mlt = ~unm
        u_cl = 0.5 * float(np.sqrt(np.mean(gT_cl_all[unm]**2)))
        u_to = 0.5 * float(np.sqrt(np.mean(hb_gT_tot_all[unm, hb_idx]**2)))
        u_cl_m = 0.5 * float(np.median(gT_cl_all[unm]))
        u_to_m = 0.5 * float(np.median(hb_gT_tot_all[unm, hb_idx]))
        m_cl = 0.5 * float(np.sqrt(np.mean(gT_cl_all[mlt]**2)))
        m_zp = 0.5 * float(np.sqrt(np.mean(hb_gT_zpe_all[mlt, hb_idx]**2)))
        print(f"  hb={mat['hb']:.4f}: UNMELTED (n={int(np.sum(unm)):3d}) rms cl={u_cl:.3f}->tot={u_to:.3f} ({u_to/u_cl:.2f}x) | "
              f"med cl={u_cl_m:.3f}->tot={u_to_m:.3f} ({u_to_m/u_cl_m:.2f}x) | MELTED (n={int(np.sum(mlt)):3d}, cl={m_cl:.3f}, zpe={m_zp:.3f})")
        assert u_to > u_cl and u_to_m > u_cl_m

    # 2D multi-stability ensemble (364 glasses across 4 stabilities)
    print("\n--- 2D N=144 Multi-Stability Ensemble (364 Truly Equilibrated Glasses) ---")
    eIS_2d, G_2d, rho_2d = {}, {}, {}
    for Tf in [0.250, 0.150, 0.120, 0.090]:
        grp = prepare_group_arrays(ens_data, 2, Tf)
        n_g = grp['n_g']
        eIS_2d[Tf] = float(np.mean(grp['g_eIS']))
        G_2d[Tf] = float(np.mean(grp['g_G']))
        rho_2d[Tf] = float(np.sum(grp['w']['w_scale'])) / (n_g * grp['N_at']) if grp['n_c'] > 0 else 0.0
        print(f"\n  2D T_f={Tf:.3f} (N_g={n_g}, atoms={n_g*grp['N_at']}, cand_dd={int(np.sum(grp['g_cand_dd']))}, "
              f"single={int(np.sum(grp['g_single']))}, clean={grp['n_c']}, rho_bist={rho_2d[Tf]:.5f}/atom)")
        print(f"    Bulk: e_IS={eIS_2d[Tf]:.5f}±{np.std(grp['g_eIS'])/np.sqrt(n_g):.5f}, "
              f"G={G_2d[Tf]:.3f}±{np.std(grp['g_G'])/np.sqrt(n_g):.3f}, "
              f"v_T={np.mean(grp['g_vT']):.3f}, v_L={np.mean(grp['g_vL']):.3f}")
        if grp['n_c'] == 0:
            ub95 = -math.log(0.05) / (n_g * grp['N_at'])
            print(f"    ZERO clean DWPs -> 95% Poisson upper bound rho_clean < {ub95:.2e}/atom (>{rho_2d[0.250]/ub95:.1f}x depletion vs T_f=0.250)")
        elif grp['n_c'] == 1:
            w = grp['w']
            print(f"    1 clean DWP: V_b={w['V_b'][0]:.4f}, D_cl={w['Delta_cl'][0]:.4f}, S/W={w['cc_ratio'][0]:.4f}, "
                  f"logF_tr={w['log_F_trans_cont'][0]:+.3f}, dOm_ts_perp={w['delta_Omega_ts_perp'][0]:+.3f}, "
                  f"melted={[bool(x > 0.5) for x in w['hb_melted_multi'][0]]}")
        else:
            w = grp['w']
            na_r = float(np.sqrt(np.mean(w['gamma_T_zna']**2)) / np.sqrt(np.mean(w['gamma_T_za']**2)))
            print(f"    RPI: CC mean={np.mean(w['cc_ratio']):.4f}, med={np.median(w['cc_ratio']):.4f}, frac<1={np.mean(w['cc_ratio']<1):.3f} | "
                  f"med logF_tr={np.median(w['log_F_trans_cont']):+.3f} (adiab={np.median(w['Lambda_adiab_cont']):+.3f}) | "
                  f"med dOm_ts_perp={np.median(w['delta_Omega_ts_perp']):+.3f} (frac<0={np.mean(w['delta_Omega_ts_perp']<0):.2f}) | NA/aff={na_r:.1f}x")
            all_idx = np.arange(n_g)
            for hb_idx, mat in enumerate(MATERIALS):
                r = eval_group_idx(grp, all_idx, mat, hb_idx)
                ci, _ = cluster_bootstrap(grp, mat, hb_idx, n_boot=4000, seed=5026 + hb_idx * 10 + int(Tf * 1000))
                print(f"    [2D {mat['name']:17s}] surv 1D={r['f1']:.2f}({r['n_unm1']:2d})->m={r['fm']:.2f}({r['n_unmm']:2d}) | "
                      f"Pbar_2D(sim): 1D={r['Pb1']:.2e}->m={r['Pbm']:.2e} | C_T(tot)={r['Cm_tot']:.2e} [{ci['Cm_tot'][0]:.2e},{ci['Cm_tot'][1]:.2e}] (cl={r['Cm_cl']:.2e})")

    assert eIS_2d[0.250] > eIS_2d[0.150] > eIS_2d[0.120] > eIS_2d[0.090]
    assert G_2d[0.250] < G_2d[0.150] < G_2d[0.120] < G_2d[0.090]
    assert rho_2d[0.250] > rho_2d[0.150] > rho_2d[0.120] > rho_2d[0.090]
    print(f"\n[PASS 4] All 3D & 2D stability, bootstrap CI, L_th, and ZPE assertions passed in {time.time()-t0:.1f}s.")


def main():
    parser = argparse.ArgumentParser(description="Verify PC-003572 results.")
    parser.add_argument('--full-recompute', action='store_true',
                        help='Recompute all 245 clean DWPs from raw coordinates in Section 3A (slower).')
    args = parser.parse_args()

    t_total = time.time()
    ens_path = os.path.join(DATA_DIR, "ensemble_3d_2d.npz")
    assert os.path.exists(ens_path), f"Missing archived dataset: {ens_path}"
    ens_data = np.load(ens_path)

    check_section_1(ens_data)
    check_section_2()
    check_section_3(ens_data, full_recompute=args.full_recompute)
    check_section_4(ens_data)
    print(f"\nALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t_total:.1f}s!")


if __name__ == '__main__':
    main()
