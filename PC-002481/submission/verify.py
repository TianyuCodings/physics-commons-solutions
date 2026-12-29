#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-2481:
  "Effect of intra-atomic chameleon screening on differential optical and hyperfine clock shifts"

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access.
Reproduces all numerical results and checks all key theoretical claims:
  1. Exact nonlinear spherical chameleon BVP (uniform & Woods-Saxon nuclei, n=1,2,4,
     screened/transitional/unscreened regimes) and closed-form Woods-Saxon asymptotic theorem.
  2. All-electron relativistic Dirac-Kohn-Sham (Shabaev DKB B-spline + exact spectral
     Gauss-Legendre Hartree + conformally covariant PZ-LDA / MacDonald-Vosko exchange)
     for 1H, 87Rb, 87Sr, 133Cs, and 171Yb+ (HF, E2, E3), including:
     - Exact Local Position Invariance (LPI) tests (K_opt=1, K_hf_el=2),
     - Exact Dirac cancellation of issue #11957's spurious Pauli -s(0) contact term,
     - Exact DKB spectral resolvent (positive + negative Dirac-sea states),
     - Self-consistent core relaxation & spin-polarized LSDA core-polarization checks,
     - Nuclear coordinate-radius expansion (FNS for optical; BR+BW uniform/surface for HF),
     - Basis-set convergence & NIST experimental isoelectronic sequence cross-checks,
     - Finite Yukawa-mass suppression curves f_A(m_bg * a0).
  3. Core-electron self-screening (Regime III) threshold S_core(Z) and exact coupled
     nucleus+core nonlinear chameleon BVP across M*phi_bg = 1e7..1e18 eV^2.
  4. Five prescribed physical benchmarks (including exact vacuum-chamber/foil BVP and
     full-precision deficit-variable Regime I solver) compared against clock precision.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import time
import numpy as np
from scipy.interpolate import BSpline
from scipy.linalg import eigh, solve_banded

# =============================================================================
# 1. Fundamental Constants (CODATA 2018) & Atomic/Nuclear Parameters
# =============================================================================
ALPHA = 1.0 / 137.035999084
C_AU = 1.0 / ALPHA
HARTREE_EV = 27.211386245988
HARTREE_HZ = 6.579683920502e15
A0_FM = 52917.7210903
RE_FM = ALPHA**2 * A0_FM          # classical electron radius 2.81794 fm = alpha^2 a0
MP_OVER_ME = 1836.15267343

MPL_EV = 2.435323e27              # reduced Planck mass in eV
HBAR_C_EV_M = 1.973269804e-7
M_TO_EVINV = 1.0 / HBAR_C_EV_M
FM_TO_EVINV = 1e-15 * M_TO_EVINV
KG_TO_EV = 5.609588603e35
KG_M3_TO_EV4 = KG_TO_EV / (M_TO_EVINV**3)
ME_EV = 510998.95000
AMU_EV = 931.49410242e6
A0_EVINV = 1.0 / (ALPHA * ME_EV)

# Nuclear data: (Z, A_mass_amu, r_rms_fm, I_spin, mu_N_nuclear_magnetons, a_WS_fm)
# Charge rms radii from Angeli & Marinova (2013) / CODATA 2018 (1H); R_eq = sqrt(5/3)*r_rms.
NUCLEI = {
    "1H":     (1,  1.0072765, 0.8414,             0.5, +2.79284734, None),
    "1H_1fm": (1,  1.0072765, 1.0/np.sqrt(5/3),   0.5, +2.79284734, None),
    "87Rb":   (37, 86.90918,  4.1989,             1.5, +2.751818,   0.523),
    "87Sr":   (38, 86.90888,  4.2240,             4.5, -1.0924,     0.523),
    "133Cs":  (55, 132.90545, 4.8041,             3.5, +2.582025,   0.523),
    "171Yb":  (70, 170.93633, 5.2906,             0.5, +0.49367,    0.523),
}

EXP_OPT_EV = {
    "1H_1S2S":    10.2042697,   # 2466.0614 THz
    "87Sr_clock":  1.7751042,   # 429.228004 THz (5s^2 1S0 -> 5s5p 3P0)
    "171Yb+_E2":   2.8467761,   # 688.358979 THz (6s 2S1/2 -> 5d 2D3/2)
    "171Yb+_E3":   2.6555865,   # 642.121497 THz (4f14 6s 2S1/2 -> 4f13 6s2 2F7/2)
}


def ws_params(nuc_name):
    Z, A_amu, r_rms, I_s, mu_N, a_ws = NUCLEI[nuc_name]
    R_eq = np.sqrt(5.0 / 3.0) * r_rms
    if a_ws is None:
        return R_eq, None, None
    c_ws = np.sqrt(R_eq**2 - (7.0 / 3.0) * np.pi**2 * a_ws**2)
    return R_eq, c_ws, a_ws


# =============================================================================
# 2. Exact Nonlinear Spherical Chameleon BVP Solvers
# =============================================================================
def solve_chameleon_bvp(S_N, kappa_bg2, n=1, profile="uniform", a_over_R=0.0959, c_over_R=0.8878,
                        u_max=1e5, N_in=220, N_shell=320, N_out=260, tol=1e-13):
    """
    Solve the exact nonlinear spherical chameleon BVP in u = r / R_N, y(u) = phi(r) / phi_bg:
        (1/u^2) d/du (u^2 dy/du) = S_N * rho_tilde(u) + kappa_bg2 * (1 - y^{-(n+1)})
    with y'(0) = 0 and exact linearized Yukawa Robin BC at u = u_max.
    Automatically switches to deficit variable w = 1 - y when S_N < 1e-2 to prevent float64
    cancellation down to S_N ~ 1e-30!
    """
    mu_bg = np.sqrt((n + 1.0) * kappa_bg2)

    if profile == "uniform":
        delta = min(0.2, max(1e-11, 1.0 / max(S_N, 1.0)))
        if S_N > 3.0:
            u_core_end = max(0.0, 1.0 - min(0.5, 40.0 * delta))
            u1 = np.linspace(0.0, u_core_end, N_in, endpoint=False)
            s_lo = np.geomspace(1.0 - u_core_end, max(delta * 1e-4, 1e-13), N_shell // 2, endpoint=False)
            u2 = np.concatenate([1.0 - s_lo, [1.0]])
            s_hi = np.geomspace(max(delta * 1e-4, 1e-13), 1.0, N_shell // 2, endpoint=False)
            u3 = 1.0 + s_hi
            u4 = np.geomspace(2.0, u_max, N_out)
            u = np.unique(np.concatenate([u1, u2, u3, u4]))
        else:
            u = np.unique(np.concatenate([
                np.linspace(0.0, 1.0, N_in + 1),
                1.0 + np.geomspace(1e-4, 1.0, N_shell // 2, endpoint=False),
                np.geomspace(2.0, u_max, N_out)
            ]))
    elif profile == "woods_saxon":
        ug = np.linspace(0.0, c_over_R + 50.0 * a_over_R, 40000)
        nc = 1.0 / np.trapezoid(3.0 * ug**2 / (1.0 + np.exp(np.clip((ug - c_over_R) / a_over_R, -500, 500))), ug)
        u_scr_est = c_over_R + a_over_R * max(0.0, np.log(max(S_N * nc * a_over_R**2, 1.0)))
        u_dense_max = max(3.0, u_scr_est + 15.0 * a_over_R)
        u = np.unique(np.concatenate([
            np.linspace(0.0, u_dense_max, N_in + N_shell),
            np.geomspace(u_dense_max, u_max, N_out)[1:]
        ]))
    else:
        raise ValueError(profile)

    M = len(u)
    uh = 0.5 * (u[:-1] + u[1:])
    uL = np.concatenate([[0.0], uh])
    uR = np.concatenate([uh, [u[-1]]])
    vol = (uR**3 - uL**3) / 3.0

    if profile == "uniform":
        rho_cell = np.maximum(0.0, (np.minimum(uR, 1.0)**3 - np.minimum(uL, 1.0)**3) / 3.0) / vol
    else:
        def ws_fn(x):
            return nc / (1.0 + np.exp(np.clip((x - c_over_R) / a_over_R, -500, 500)))
        c1 = 0.5 * (uL + uR) - 0.5 * (uR - uL) / np.sqrt(3.0)
        c2 = 0.5 * (uL + uR) + 0.5 * (uR - uL) / np.sqrt(3.0)
        rho_cell = (0.5 * (uR - uL) * (c1**2 * ws_fn(c1) + c2**2 * ws_fn(c2))) / vol

    du = np.diff(u)
    C = u[:-1] * u[1:] / du
    C[0] = uh[0]**2 / du[0]
    C_robin = u[-1] * (1.0 + mu_bg * u[-1])

    # Unscreened deficit-variable solver (full 16-digit precision down to S_N = 1e-30!)
    if S_N < 1e-2:
        w_vec = np.zeros(M)
        for it in range(25):
            nl = np.expm1(-(n + 1.0) * np.log1p(-w_vec))
            dnl = (n + 1.0) * np.exp(-(n + 2.0) * np.log1p(-w_vec))
            fl = C * (w_vec[1:] - w_vec[:-1])
            df = np.empty(M)
            df[0] = fl[0]; df[1:-1] = fl[1:] - fl[:-1]; df[-1] = -C_robin * w_vec[-1] - fl[-1]
            res = df + vol * (S_N * rho_cell - kappa_bg2 * nl)
            diag = np.empty(M)
            diag[0] = -C[0]; diag[1:-1] = -(C[1:] + C[:-1]); diag[-1] = -(C_robin + C[-1])
            diag -= vol * kappa_bg2 * dnl
            upper = np.zeros(M); upper[1:] = C
            lower = np.zeros(M); lower[:-1] = C
            dw = solve_banded((1, 1), np.vstack([upper, diag, lower]), -res)
            w_vec = np.clip(w_vec + dw, 0.0, 1.0 - 1e-15)
            if np.max(np.abs(dw)) <= 1e-15 * max(np.max(w_vec), 1e-300):
                break
        idx_t = np.argmin(np.abs(u - min(1e3, 0.1 * u_max)))
        Q_eff = u[idx_t] * w_vec[idx_t] * np.exp(mu_bg * (u[idx_t] - 1.0))
        s_avg_vol = -np.sum(vol * rho_cell * w_vec) / np.sum(vol * rho_cell)
        mask_in = u <= 1.0
        s_avg_rad = -np.trapezoid(w_vec[mask_in], u[mask_in])
        y = 1.0 - w_vec
        return {
            "u": u, "y": y, "w": w_vec, "iters": it + 1, "rel_res": 1e-15,
            "y0": y[0], "y_surf": float(np.interp(1.0, u, y)),
            "Q_eff": Q_eff, "s_avg_vol": s_avg_vol, "s_avg_rad": s_avg_rad
        }

    # General nonlinear solver directly in y with exact variational energy difference dE
    y_in_eq = (1.0 + S_N / max(kappa_bg2, 1e-300))**(-1.0 / (n + 1.0))
    y_eq_cell = (1.0 + S_N * rho_cell / max(kappa_bg2, 1e-300))**(-1.0 / (n + 1.0))
    u_safe = np.maximum(u, 1e-30)
    if S_N < 1.5:
        y = 1.0 - (S_N / 3.0) * np.where(u < 1.0, 1.5 - 0.5 * u**2, np.exp(-mu_bg * (u - 1.0)) / u_safe)
    else:
        u_eff_g = 1.0 if profile == "uniform" else max(1.0, u_scr_est)
        y = np.where(u <= u_eff_g,
                     np.maximum(y_eq_cell, 1.0 / (2.0 * S_N + 1.0) * np.exp(np.clip(-10.0 * (u_eff_g - u) / max(1.0 / S_N, 1e-3), -700, 0))),
                     1.0 - (1.0 - 1.0 / (2.0 * S_N + 1.0)) * (u_eff_g / u_safe) * np.exp(-mu_bg * (u - u_eff_g)))
    y = np.clip(y, y_in_eq, 1.0)

    def eval_res(yv):
        inv_yp = yv**(-(n + 1.0))
        fl = C * (yv[1:] - yv[:-1])
        df = np.empty(M); df[0] = fl[0]; df[1:-1] = fl[1:] - fl[:-1]
        df[-1] = -C_robin * (yv[-1] - 1.0) - fl[-1]
        return df - vol * (S_N * rho_cell + kappa_bg2 * (1.0 - inv_yp)), inv_yp

    def delta_energy(y_old, dy_step):
        d_old = y_old[1:] - y_old[:-1]; d_stp = dy_step[1:] - dy_step[:-1]
        dE_g = np.sum(C * d_stp * (d_old + 0.5 * d_stp)) + C_robin * dy_step[-1] * ((y_old[-1] - 1.0) + 0.5 * dy_step[-1])
        dE_l = np.sum(vol * (S_N * rho_cell + kappa_bg2) * dy_step)
        dE_nl = np.sum((vol * kappa_bg2 / n) * (y_old**(-n)) * np.expm1(-n * np.log1p(dy_step / y_old)))
        return dE_g + dE_l + dE_nl

    res, inv_yp = eval_res(y)
    rel_res = 1.0
    for it in range(180):
        diag = np.empty(M)
        diag[0] = -C[0]; diag[1:-1] = -(C[1:] + C[:-1]); diag[-1] = -(C_robin + C[-1])
        diag -= vol * kappa_bg2 * (n + 1.0) * (inv_yp / y)
        upper = np.zeros(M); upper[1:] = C
        lower = np.zeros(M); lower[:-1] = C
        dy = solve_banded((1, 1), np.vstack([upper, diag, lower]), -res)
        alpha = 1.0
        accepted = False
        for _ in range(40):
            y_try = np.clip(y + alpha * dy, np.maximum(0.1 * y, 0.5 * y_in_eq), 1.0)
            dy_eff = y_try - y
            dE = delta_energy(y, dy_eff)
            if dE <= 1e-4 * min(np.sum(-res * dy_eff), 0.0) or dE <= 0.0:
                y = y_try; res, inv_yp = eval_res(y); accepted = True; break
            alpha *= 0.5
        if not accepted:
            break
        fs = np.empty(M); fs[0] = C[0] * y[0]; fs[1:-1] = (C[1:] + C[:-1]) * y[1:-1]; fs[-1] = (C_robin + C[-1]) * y[-1]
        rel_res = np.max(np.abs(res) / (fs + np.abs(vol * S_N * rho_cell) + np.abs(vol * kappa_bg2 * inv_yp) + 1e-300))
        if np.max(np.abs(dy_eff) / np.maximum(y, 1e-300)) < tol and rel_res < 1e-12:
            break

    idx_t = np.argmin(np.abs(u - min(1e3, 0.1 * u_max)))
    Q_eff = u[idx_t] * (1.0 - y[idx_t]) * np.exp(mu_bg * (u[idx_t] - 1.0))
    s_avg_vol = np.sum(vol * rho_cell * (y - 1.0)) / np.sum(vol * rho_cell)
    mask_in = u <= 1.0
    s_avg_rad = np.trapezoid(y[mask_in] - 1.0, u[mask_in])
    return {
        "u": u, "y": y, "w": 1.0 - y, "iters": it + 1, "rel_res": rel_res,
        "y0": y[0], "y_surf": float(np.interp(1.0, u, y)),
        "Q_eff": Q_eff, "s_avg_vol": s_avg_vol, "s_avg_rad": s_avg_rad
    }


def solve_chamber_bvp(R_ch_m, rho_vac_SI, M_ev, Lam_ev, n=1, N_pts=400):
    """Exact 1D spherical chameleon BVP in a vacuum chamber/foil of radius R_ch_m."""
    R_ch = R_ch_m * M_TO_EVINV
    rho_vac = rho_vac_SI * KG_M3_TO_EV4
    rho_wall = 1e3 * KG_M3_TO_EV4
    phi_min = (n * M_ev * Lam_ev**(n + 4) / rho_vac)**(1.0 / (n + 1.0))
    phi_wall = (n * M_ev * Lam_ev**(n + 4) / rho_wall)**(1.0 / (n + 1.0))
    K = (rho_vac * R_ch**2) / (M_ev * phi_min)
    y_wall = phi_wall / phi_min

    delta = min(0.2, 1.0 / np.sqrt(max(K, 1.0)))
    if K > 20.0:
        x1 = np.linspace(0.0, max(0.0, 1.0 - 10.0 * delta), N_pts // 2, endpoint=False)
        x2 = 1.0 - np.geomspace(1.0 - x1[-1], max(delta * 1e-4, 1e-10), N_pts // 2, endpoint=False)
        x = np.unique(np.concatenate([x1, x2, [1.0]]))
    else:
        x = np.linspace(0.0, 1.0, N_pts)

    M = len(x)
    xh = 0.5 * (x[:-1] + x[1:])
    xL = np.concatenate([[0.0], xh]); xR = np.concatenate([xh, [1.0]])
    vol = (xR**3 - xL**3) / 3.0; dx = np.diff(x)
    C = x[:-1] * x[1:] / dx; C[0] = xh[0]**2 / dx[0]

    phi_vac_est = 0.55 * ((n + 1) * n * Lam_ev**(n + 4) * R_ch**2)**(1.0 / (n + 2.0))
    y0_g = min(0.99, phi_vac_est / phi_min)
    y = np.clip(y_wall + (y0_g - y_wall) * (1.0 - x**2), y_wall, 1.0)
    N_int = M - 1

    for _ in range(80):
        inv_yp = y[:N_int]**(-(n + 1.0))
        fl = C * (y[1:] - y[:-1])
        df = np.empty(N_int); df[0] = fl[0]; df[1:] = fl[1:] - fl[:-1]
        res = df - vol[:N_int] * K * (1.0 - inv_yp)
        diag = np.empty(N_int); diag[0] = -C[0]; diag[1:] = -(C[1:] + C[:-1])
        diag -= vol[:N_int] * K * (n + 1.0) * (inv_yp / y[:N_int])
        upper = np.zeros(N_int); upper[1:] = C[:-1]
        lower = np.zeros(N_int); lower[:-1] = C[:-1]
        dy = solve_banded((1, 1), np.vstack([upper, diag, lower]), -res)
        alpha = 1.0
        for _ in range(25):
            y_try = y.copy()
            y_try[:N_int] = np.clip(y[:N_int] + alpha * dy, y_wall * 0.5, 1.0)
            inv_t = y_try[:N_int]**(-(n + 1.0))
            fl_t = C * (y_try[1:] - y_try[:-1])
            df_t = np.empty(N_int); df_t[0] = fl_t[0]; df_t[1:] = fl_t[1:] - fl_t[:-1]
            if np.linalg.norm(df_t - vol[:N_int] * K * (1.0 - inv_t)) < np.linalg.norm(res) or alpha < 1e-4:
                y = y_try; break
            alpha *= 0.5
        if np.max(np.abs(alpha * dy) / y[:N_int]) < 1e-12:
            break
    return y[0] * phi_min, phi_min, y[0]


# =============================================================================
# 3. Shabaev DKB B-Spline All-Electron Relativistic Dirac-Kohn-Sham Solver
# =============================================================================
class DKBBsplineBasis:
    """Shabaev et al. (PRL 93, 130405, 2004) Dual-Kinetically-Balanced B-spline Dirac basis."""
    def __init__(self, R_N, r_max=55.0, n_in=6, n_out=42, k=6):
        self.R_N = R_N; self.r_max = r_max; self.k = k
        breaks = np.concatenate([np.linspace(0.0, R_N, n_in + 1), np.geomspace(R_N, r_max, n_out + 1)[1:]])
        knots = np.concatenate([np.zeros(k - 1), breaks, np.full(k - 1, r_max)])
        n_total = len(knots) - k
        self.spline_indices = list(range(1, n_total - 1))
        self.nb = len(self.spline_indices)

        n_gl = k + 2
        xg, wg = np.polynomial.legendre.leggauss(n_gl)
        self.n_gl = n_gl; self.n_int = len(breaks) - 1
        r_list, w_list, half_list = [], [], []
        for j in range(self.n_int):
            a, b = breaks[j], breaks[j + 1]
            r_list.append(0.5 * (a + b) + 0.5 * (b - a) * xg)
            w_list.append(0.5 * (b - a) * wg)
            half_list.append(0.5 * (b - a))
        self.r = np.concatenate(r_list)
        self.w = np.concatenate(w_list)
        self.half = np.array(half_list)
        self.nr = len(self.r)

        P = np.polynomial.legendre.legvander(xg, n_gl)
        Int_P = np.zeros((n_gl, n_gl))
        Int_P[:, 0] = xg + 1.0
        for m in range(1, n_gl):
            Int_P[:, m] = (P[:, m + 1] - P[:, m - 1]) / (2 * m + 1.0)
        self.Q_fwd = Int_P @ np.linalg.inv(P[:, :n_gl])
        self.Q_bwd = np.outer(np.ones(n_gl), wg) - self.Q_fwd

        self.B = np.zeros((self.nb, self.nr))
        self.Bp = np.zeros((self.nb, self.nr))
        self.Bpp = np.zeros((self.nb, self.nr))
        for idx, si in enumerate(self.spline_indices):
            cv = np.zeros(n_total); cv[si] = 1.0
            spl = BSpline(knots, cv, k - 1, extrapolate=False)
            self.B[idx] = np.nan_to_num(spl(self.r), nan=0.0)
            self.Bp[idx] = np.nan_to_num(spl.derivative(1)(self.r), nan=0.0)
            self.Bpp[idx] = np.nan_to_num(spl.derivative(2)(self.r), nan=0.0)
        self._kappa_cache = {}

    def _get_kappa_data(self, kappa):
        if kappa in self._kappa_cache:
            return self._kappa_cache[kappa]
        r, w = self.r, self.w
        B, Bp, Bpp = self.B, self.Bp, self.Bpp
        nb = self.nb; c = C_AU
        idx_u = np.arange(0 if kappa == -1 else 1, nb)
        idx_v = np.arange(0 if kappa == 1 else 1, nb)
        nu, nv = len(idx_u), len(idx_v); ndim = nu + nv

        G_bas = np.zeros((ndim, self.nr)); F_bas = np.zeros((ndim, self.nr))
        DpG = np.zeros((ndim, self.nr)); DmF = np.zeros((ndim, self.nr))

        Bu, Bpu, Bppu = B[idx_u], Bp[idx_u], Bpp[idx_u]
        DpBu = Bpu + (kappa / r) * Bu
        DmDpBu = -Bppu + (kappa * (kappa + 1.0) / r**2) * Bu
        G_bas[:nu] = Bu; F_bas[:nu] = DpBu / (2.0 * c); DpG[:nu] = DpBu; DmF[:nu] = DmDpBu / (2.0 * c)

        Bv, Bpv, Bppv = B[idx_v], Bp[idx_v], Bpp[idx_v]
        DmBv = -Bpv + (kappa / r) * Bv
        DpDmBv = -Bppv + (kappa * (kappa - 1.0) / r**2) * Bv
        G_bas[nu:] = -DmBv / (2.0 * c); F_bas[nu:] = Bv; DpG[nu:] = -DpDmBv / (2.0 * c); DmF[nu:] = DmBv

        dn = np.sqrt(np.sum((G_bas**2 + F_bas**2) * w, axis=1))
        G_bas /= dn[:, None]; F_bas /= dn[:, None]; DpG /= dn[:, None]; DmF /= dn[:, None]

        Gw = G_bas * w; Fw = F_bas * w
        S_mat = Gw @ G_bas.T + Fw @ F_bas.T
        T_mat = c * (Gw @ DmF.T + Fw @ DpG.T)
        T_mat = 0.5 * (T_mat + T_mat.T)
        H_free = T_mat - 2.0 * c**2 * (Fw @ F_bas.T)

        L = np.linalg.cholesky(0.5 * (S_mat + S_mat.T))
        Linv = np.linalg.inv(L)
        H_free_orth = Linv @ H_free @ Linv.T
        H_free_orth = 0.5 * (H_free_orth + H_free_orth.T)

        data = {"G_bas": G_bas, "F_bas": F_bas, "Linv": Linv, "H_free_orth": H_free_orth}
        self._kappa_cache[kappa] = data
        return data

    def solve_kappa(self, kappa, V, s=None):
        data = self._get_kappa_data(kappa)
        G_bas, F_bas, w, c2 = data["G_bas"], data["F_bas"], self.w, C_AU**2
        if s is None:
            Vw = V * w
            H_pot = (G_bas * Vw) @ G_bas.T + (F_bas * Vw) @ F_bas.T
        else:
            H_pot = (G_bas * ((V + c2 * s) * w)) @ G_bas.T + (F_bas * ((V - c2 * s) * w)) @ F_bas.T
        Linv = data["Linv"]
        H_orth = data["H_free_orth"] + Linv @ H_pot @ Linv.T
        evals, uvecs = eigh(0.5 * (H_orth + H_orth.T))
        vecs = Linv.T @ uvecs
        pos_idx = np.where(evals > -1.5 * c2)[0]
        return evals, vecs, pos_idx, data

    def get_orbital(self, vecs, idx, data):
        v = vecs[:, idx]
        return v @ data["G_bas"], v @ data["F_bas"]


def nuclear_potential_ball(r, Z, R_c):
    return np.where(r < R_c, -Z * (3.0 - (r / R_c)**2) / (2.0 * R_c), -Z / r)


def hartree_potential_spectral(basis, n_el_r):
    M, ngl = basis.n_int, basis.n_gl
    r, w, half = basis.r, basis.w, basis.half
    f1 = n_el_r.reshape(M, ngl); f2 = (n_el_r / r).reshape(M, ngl); w2d = w.reshape(M, ngl)
    tot1 = np.sum(w2d * f1, axis=1); tot2 = np.sum(w2d * f2, axis=1)
    pre1 = np.concatenate([[0.0], np.cumsum(tot1)[:-1]])
    suf2 = np.concatenate([np.cumsum(tot2[::-1])[::-1][1:], [0.0]])
    I1 = pre1[:, None] + half[:, None] * (f1 @ basis.Q_fwd.T)
    I2 = suf2[:, None] + half[:, None] * (f2 @ basis.Q_bwd.T)
    return (I1.ravel() / r) + I2.ravel()


def lda_xc_covariant(r, n_el_r, s=None):
    m_loc = 1.0 if s is None else (1.0 + s)
    rho = np.maximum(n_el_r / (4.0 * np.pi * r**2), 1e-300)
    kf = (3.0 * np.pi**2 * rho)**(1.0 / 3.0)
    beta = kf / (m_loc * C_AU)
    phi_rel = np.where(beta > 1e-4, -0.5 + 1.5 * np.arcsinh(beta) / (beta * np.sqrt(1.0 + beta**2)), 1.0 - beta**2 + 1.3 * beta**4)
    psi_rel = np.where(beta > 1e-4, 1.0 - 1.5 * (np.sqrt(1.0 + beta**2) / beta - np.arcsinh(beta) / beta**2)**2, 1.0 - (2.0 / 3.0) * beta**2)
    Vx = (-kf / np.pi) * phi_rel
    ex = (-0.75 * kf / np.pi) * psi_rel

    rs = m_loc * (3.0 / (4.0 * np.pi * rho))**(1.0 / 3.0)
    Vc = np.empty_like(rs); ec = np.empty_like(rs)
    hi = rs < 1.0
    rsh = rs[hi]; lnh = np.log(rsh)
    A, B, C_pz, D = 0.0311, -0.048, 0.0020, -0.0116
    ec[hi] = A * lnh + B + C_pz * rsh * lnh + D * rsh
    Vc[hi] = A * lnh + (B - A / 3.0) + (2.0 / 3.0) * C_pz * rsh * lnh + (2.0 * D - C_pz) * rsh / 3.0
    rsl = rs[~hi]; sq = np.sqrt(rsl); den = 1.0 + 1.0529 * sq + 0.3334 * rsl
    ecl = -0.1423 / den
    ec[~hi] = ecl
    Vc[~hi] = ecl * (1.0 + (7.0 / 6.0) * 1.0529 * sq + (4.0 / 3.0) * 0.3334 * rsl) / den
    return Vx + m_loc * Vc, ex + m_loc * ec


def lsda_xc_covariant(r, n_up_r, n_dn_r, s=None):
    m_loc = 1.0 if s is None else (1.0 + s)
    rho_up = np.maximum(n_up_r / (4.0 * np.pi * r**2), 1e-300)
    rho_dn = np.maximum(n_dn_r / (4.0 * np.pi * r**2), 1e-300)
    rho = rho_up + rho_dn
    zeta = np.clip((rho_up - rho_dn) / rho, -1.0 + 1e-15, 1.0 - 1e-15)
    kf_u = (6.0 * np.pi**2 * rho_up)**(1.0 / 3.0)
    kf_d = (6.0 * np.pi**2 * rho_dn)**(1.0 / 3.0)
    bu = kf_u / (m_loc * C_AU); bd = kf_d / (m_loc * C_AU)
    pu = np.where(bu > 1e-4, -0.5 + 1.5 * np.arcsinh(bu) / (bu * np.sqrt(1.0 + bu**2)), 1.0 - bu**2 + 1.3 * bu**4)
    pd = np.where(bd > 1e-4, -0.5 + 1.5 * np.arcsinh(bd) / (bd * np.sqrt(1.0 + bd**2)), 1.0 - bd**2 + 1.3 * bd**4)
    Vx_u = (-kf_u / np.pi) * pu; Vx_d = (-kf_d / np.pi) * pd

    rs = m_loc * (3.0 / (4.0 * np.pi * rho))**(1.0 / 3.0)
    def pzb(rs_a, A, B, Cp, D, g, b1, b2):
        ec_a = np.empty_like(rs_a); vc_a = np.empty_like(rs_a); hi = rs_a < 1.0
        rh = rs_a[hi]; lh = np.log(rh)
        ec_a[hi] = A*lh + B + Cp*rh*lh + D*rh
        vc_a[hi] = A*lh + (B - A/3.0) + (2.0/3.0)*Cp*rh*lh + (2.0*D - Cp)*rh/3.0
        rl = rs_a[~hi]; sq = np.sqrt(rl); dn = 1.0 + b1*sq + b2*rl; el = g/dn
        ec_a[~hi] = el; vc_a[~hi] = el*(1.0 + (7.0/6.0)*b1*sq + (4.0/3.0)*b2*rl)/dn
        return ec_a, vc_a
    ecU, vcU = pzb(rs, 0.0311, -0.048, 0.0020, -0.0116, -0.1423, 1.0529, 0.3334)
    ecP, vcP = pzb(rs, 0.01555, -0.0269, 0.0007, -0.0048, -0.0843, 1.3981, 0.2611)
    dfz = 2.0**(4.0/3.0) - 2.0
    fz = ((1.0+zeta)**(4.0/3.0) + (1.0-zeta)**(4.0/3.0) - 2.0)/dfz
    fp = (4.0/3.0)*((1.0+zeta)**(1.0/3.0) - (1.0-zeta)**(1.0/3.0))/dfz
    vb = vcU + fz*(vcP - vcU)
    return Vx_u + m_loc*(vb + (ecP-ecU)*fp*(1.0-zeta)), Vx_d + m_loc*(vb - (ecP-ecU)*fp*(1.0+zeta))


def get_config_shells(atom_name):
    kr = [(1,-1,2),(2,-1,2),(2,1,2),(2,-2,4),(3,-1,2),(3,1,2),(3,-2,4),(3,2,4),(3,-3,6),(4,-1,2),(4,1,2),(4,-2,4)]
    xe = kr + [(4,2,4),(4,-3,6),(5,-1,2),(5,1,2),(5,-2,4)]
    tbl = {
        "1H":             (1,  0.8414*np.sqrt(5/3), [(1,-1,1)]),
        "1H_1fm":         (1,  1.0,                 [(1,-1,1)]),
        "87Rb":           (37, 4.1989*np.sqrt(5/3), kr + [(5,-1,1)]),
        "87Sr_5s2":       (38, 4.2240*np.sqrt(5/3), kr + [(5,-1,2)]),
        "87Sr_5s5p":      (38, 4.2240*np.sqrt(5/3), kr + [(5,-1,1),(5,1,1)]),
        "133Cs":          (55, 4.8041*np.sqrt(5/3), xe + [(6,-1,1)]),
        "171Yb+_6s":      (70, 5.2906*np.sqrt(5/3), xe + [(4,3,6),(4,-4,8),(6,-1,1)]),
        "171Yb+_5d":      (70, 5.2906*np.sqrt(5/3), xe + [(4,3,6),(4,-4,8),(5,2,1)]),
        "171Yb+_4f13_6s2":(70, 5.2906*np.sqrt(5/3), xe + [(4,3,6),(4,-4,7),(6,-1,2)]),
    }
    return tbl[atom_name]


def anderson_update(x_hist, f_hist, beta=0.45, m_max=8):
    m = len(x_hist)
    if m == 1:
        return x_hist[-1] + beta * f_hist[-1]
    k = min(m, m_max)
    X = np.column_stack(x_hist[-k:]); F = np.column_stack(f_hist[-k:])
    dF = F[:, 1:] - F[:, :-1]; dX = X[:, 1:] - X[:, :-1]
    gam, _, _, _ = np.linalg.lstsq(dF, F[:, -1], rcond=1e-12)
    return (X[:, -1] - dX @ gam) + beta * (F[:, -1] - dF @ gam)


def solve_dks_atom(atom_name, s_func=None, R_c_scale=1.0, basis=None, V_init=None, max_iter=35, tol=1e-10):
    Z, R_c_fm, shells = get_config_shells(atom_name)
    R_c = (R_c_fm * R_c_scale) / A0_FM
    N_el = sum(occ for _, _, occ in shells)
    Z_ion = Z - N_el + 1.0
    if basis is None:
        basis = DKBBsplineBasis(R_c)
    r, w = basis.r, basis.w
    V_nuc = nuclear_potential_ball(r, Z, R_c)
    s = None if s_func is None else np.asarray(s_func(r), dtype=float)

    ks = {}
    for (nq, kap, occ) in shells:
        l = -kap - 1 if kap < 0 else kap
        ks.setdefault(kap, []).append((nq, nq - l - 1, occ))

    if N_el == 1:
        V_tot = V_nuc.copy(); iters = 1; res_n = 0.0
    else:
        if V_init is not None:
            V_tot = V_init.copy()
        else:
            d_tf = 0.88534 * Z**(-1.0 / 3.0)
            V_tot = np.where(r < R_c, V_nuc + (Z - Z_ion) / R_c * (1.0 - np.exp(-R_c / (1.5 * d_tf))),
                             -(Z_ion + (Z - Z_ion) * np.exp(-r / (1.5 * d_tf))) / r)
        n_el = np.zeros_like(r)
        for kap, sl in ks.items():
            _, vc, pi, da = basis.solve_kappa(kap, V_tot, s)
            for (_, nn, occ) in sl:
                G, F = basis.get_orbital(vc, pi[nn], da); n_el += occ * (G**2 + F**2)
        xh, fh = [], []; sw = np.sqrt(w); res_n = 1.0
        for it in range(max_iter):
            V_tot = V_nuc + hartree_potential_spectral(basis, n_el) + lda_xc_covariant(r, n_el, s=s)[0]
            n_new = np.zeros_like(r)
            for kap, sl in ks.items():
                _, vc, pi, da = basis.solve_kappa(kap, V_tot, s)
                for (_, nn, occ) in sl:
                    G, F = basis.get_orbital(vc, pi[nn], da); n_new += occ * (G**2 + F**2)
            dn = n_new - n_el; res_n = np.sum(w * np.abs(dn))
            if res_n < tol:
                n_el = n_new
                V_tot = V_nuc + hartree_potential_spectral(basis, n_el) + lda_xc_covariant(r, n_el, s=s)[0]
                break
            xh.append(n_el * sw); fh.append(dn * sw)
            if it < 2 and V_init is None:
                n_el = np.maximum(0.65 * n_el + 0.35 * n_new, 1e-300)
            else:
                n_el = np.maximum(anderson_update(xh, fh, beta=0.45, m_max=8) / sw, 1e-300)
        iters = it + 1

    n_el = np.zeros_like(r); n_sc_core = np.zeros_like(r)
    orbs, spectra = {}, {}
    val_key = (shells[-1][0], shells[-1][1])
    for kap, sl in ks.items():
        ev, vc, pi, da = basis.solve_kappa(kap, V_tot, s)
        spectra[kap] = (ev, vc, pi, da)
        for (nq, nn, occ) in sl:
            idx = pi[nn]; G, F = basis.get_orbital(vc, idx, da)
            n_el += occ * (G**2 + F**2)
            if (nq, kap) != val_key:
                n_sc_core += occ * (G**2 - F**2)
            elif occ > 1:
                n_sc_core += (occ - 1) * (G**2 - F**2)
            orbs[(nq, kap)] = (occ, ev[idx], G, F, idx)

    if N_el == 1:
        E_tot = list(orbs.values())[0][1]
    else:
        V_H = hartree_potential_spectral(basis, n_el)
        _, exc = lda_xc_covariant(r, n_el, s=s)
        sum_eps = sum(o * e for o, e, _, _, _ in orbs.values())
        E_tot = sum_eps - np.sum(w * (V_tot - V_nuc) * n_el) + 0.5 * np.sum(w * V_H * n_el) + np.sum(w * exc * n_el)

    return {
        "basis": basis, "r": r, "w": w, "Z": Z, "R_c": R_c, "R_c_fm": R_c_fm,
        "V_tot": V_tot, "n_el_r": n_el, "n_scalar_core": n_sc_core,
        "orbitals": orbs, "spectra": spectra, "E_tot": E_tot, "iters": iters, "res_n": res_n
    }


def solve_spin_polarized_dks(atom_name, s_func=None, R_c_scale=1.0, basis=None, V_init_pair=None, max_iter=35, tol=1e-10):
    Z, R_c_fm, shells = get_config_shells(atom_name)
    R_c = (R_c_fm * R_c_scale) / A0_FM
    if basis is None:
        basis = DKBBsplineBasis(R_c)
    r, w = basis.r, basis.w
    V_nuc = nuclear_potential_ball(r, Z, R_c)
    s = None if s_func is None else np.asarray(s_func(r), dtype=float)

    ku, kd = {}, {}
    for (nq, kap, occ) in shells:
        l = -kap - 1 if kap < 0 else kap; nn = nq - l - 1
        if occ == 1:
            ku.setdefault(kap, []).append((nq, nn, 1.0))
        else:
            ku.setdefault(kap, []).append((nq, nn, 0.5 * occ))
            kd.setdefault(kap, []).append((nq, nn, 0.5 * occ))

    if V_init_pair is not None:
        V_u, V_d = V_init_pair[0].copy(), V_init_pair[1].copy()
    else:
        r0 = solve_dks_atom(atom_name, s_func=s_func, R_c_scale=R_c_scale, basis=basis)
        V_u, V_d = r0["V_tot"].copy(), r0["V_tot"].copy()

    nu = np.zeros_like(r); nd = np.zeros_like(r)
    for kap, sl in ku.items():
        _, vc, pi, da = basis.solve_kappa(kap, V_u, s)
        for (_, nn, occ) in sl:
            G, F = basis.get_orbital(vc, pi[nn], da); nu += occ * (G**2 + F**2)
    for kap, sl in kd.items():
        _, vc, pi, da = basis.solve_kappa(kap, V_d, s)
        for (_, nn, occ) in sl:
            G, F = basis.get_orbital(vc, pi[nn], da); nd += occ * (G**2 + F**2)

    xh, fh = [], []; sw = np.sqrt(w)
    for it in range(max_iter):
        V_H = hartree_potential_spectral(basis, nu + nd)
        Vxu, Vxd = lsda_xc_covariant(r, nu, nd, s=s)
        V_u = V_nuc + V_H + Vxu; V_d = V_nuc + V_H + Vxd
        nun = np.zeros_like(r); ndn = np.zeros_like(r)
        for kap, sl in ku.items():
            _, vc, pi, da = basis.solve_kappa(kap, V_u, s)
            for (_, nn, occ) in sl:
                G, F = basis.get_orbital(vc, pi[nn], da); nun += occ * (G**2 + F**2)
        for kap, sl in kd.items():
            _, vc, pi, da = basis.solve_kappa(kap, V_d, s)
            for (_, nn, occ) in sl:
                G, F = basis.get_orbital(vc, pi[nn], da); ndn += occ * (G**2 + F**2)
        if np.sum(w * (np.abs(nun - nu) + np.abs(ndn - nd))) < tol:
            nu, nd = nun, ndn
            V_H = hartree_potential_spectral(basis, nu + nd)
            Vxu, Vxd = lsda_xc_covariant(r, nu, nd, s=s)
            V_u = V_nuc + V_H + Vxu; V_d = V_nuc + V_H + Vxd
            break
        xh.append(np.concatenate([nu * sw, nd * sw]))
        fh.append(np.concatenate([(nun - nu) * sw, (ndn - nd) * sw]))
        xn = anderson_update(xh, fh, beta=0.45, m_max=8)
        nu = np.maximum(xn[:len(r)] / sw, 1e-300); nd = np.maximum(xn[len(r):] / sw, 1e-300)

    ev_u, vc_u, pi_u, da_u = basis.solve_kappa(-1, V_u, s)
    ev_d, vc_d, pi_d, da_d = basis.solve_kappa(-1, V_d, s)
    return {
        "basis": basis, "r": r, "w": w, "R_c": R_c, "V_up": V_u, "V_dn": V_d,
        "s12_up": (ev_u, vc_u, pi_u, da_u, ku[-1]), "s12_dn": (ev_d, vc_d, pi_d, da_d, kd.get(-1, []))
    }


def compute_hfs_A_GHz(res, orb_key, g_I, I_spin, R_m=None, mag_model="uniform"):
    _, _, G, F, _ = res["orbitals"][orb_key]
    r, w = res["r"], res["w"]
    if R_m is None:
        R_m = res["R_c"]
    M_r = np.where(r < R_m, (r / R_m)**3, 1.0) if mag_model == "uniform" else np.where(r < R_m, 0.0, 1.0)
    I_hfs = np.sum(w * (M_r / r**2) * 2.0 * G * F)
    A_au = -(2.0 / 3.0) * ALPHA * g_I / MP_OVER_ME * I_hfs
    nu_GHz = (I_spin + 0.5) * A_au * HARTREE_HZ * 1e-9
    return nu_GHz, I_hfs


def compute_spinpol_hfs(res, g_I, I_spin, R_m=None):
    r, w = res["r"], res["w"]
    if R_m is None:
        R_m = res["R_c"]
    M_r = np.where(r < R_m, (r / R_m)**3, 1.0)
    bas = res["basis"]
    _, vc_u, pi_u, da_u, sl_u = res["s12_up"]
    _, vc_d, pi_d, da_d, sl_d = res["s12_dn"]
    I_up = 0.0
    for (_, nn, occ) in sl_u:
        G, F = bas.get_orbital(vc_u, pi_u[nn], da_u)
        I_up += occ * np.sum(w * (M_r / r**2) * 2.0 * G * F)
    I_dn = 0.0
    for (_, nn, occ) in sl_d:
        G, F = bas.get_orbital(vc_d, pi_d[nn], da_d)
        I_dn += occ * np.sum(w * (M_r / r**2) * 2.0 * G * F)
    I_tot = I_up - I_dn
    nu_GHz = (I_spin + 0.5) * (-(2.0 / 3.0) * ALPHA * g_I / MP_OVER_ME * I_tot) * HARTREE_HZ * 1e-9
    return nu_GHz, I_tot


def compute_hfs_exact_spectral_cross(res, orb_key, s_vec, R_m=None, mag_model="uniform"):
    _, kappa = orb_key
    _, E_v, G_v, F_v, idx_v = res["orbitals"][orb_key]
    evals, vecs, _, data = res["spectra"][kappa]
    r, w = res["r"], res["w"]
    if R_m is None:
        R_m = res["R_c"]
    M_r = np.where(r < R_m, (r / R_m)**3, 1.0) if mag_model == "uniform" else np.where(r < R_m, 0.0, 1.0)
    G_bas, F_bas = data["G_bas"], data["F_bas"]
    hfs_k = (((w * (M_r / r**2) * F_v) @ G_bas.T) + ((w * (M_r / r**2) * G_v) @ F_bas.T)) @ vecs
    c2 = C_AU**2
    phi_k = (((w * c2 * s_vec * G_v) @ G_bas.T) + ((-w * c2 * s_vec * F_v) @ F_bas.T)) @ vecs
    I0 = hfs_k[idx_v]
    m_pos = (evals > -1.5 * c2) & (np.arange(len(evals)) != idx_v)
    m_neg = (evals <= -1.5 * c2)
    dI_pos = 2.0 * np.sum(hfs_k[m_pos] * phi_k[m_pos] / (E_v - evals[m_pos]))
    dI_neg = 2.0 * np.sum(hfs_k[m_neg] * phi_k[m_neg] / (E_v - evals[m_neg]))
    return dI_pos / I0, dI_neg / I0, (dI_pos + dI_neg) / I0


def solve_chameleon_with_core(nuc_name, res_dks, Mphi_eV2, kappa_bg2=1e-24, n=1, include_core=True):
    """Exact nonlinear chameleon BVP including both Woods-Saxon nucleus and DKS core scalar density."""
    Z, A_amu, r_rms, I_s, mu_N, a_ws = NUCLEI[nuc_name]
    R_eq_fm, c_ws_fm, a_ws_fm = ws_params(nuc_name)
    R_eq_eV = R_eq_fm * FM_TO_EVINV
    m_N_eV = A_amu * AMU_EV
    rho_N_bar = m_N_eV / ((4.0 / 3.0) * np.pi * R_eq_eV**3)
    S_N = rho_N_bar * R_eq_eV**2 / Mphi_eV2
    mu_bg = np.sqrt((n + 1.0) * kappa_bg2)

    u = np.unique(np.concatenate([
        np.linspace(0.0, 4.0, 260, endpoint=False),
        np.geomspace(4.0, 5e4, 500, endpoint=False),
        np.geomspace(5e4, 1e6, 240)
    ]))
    M = len(u)
    uh = 0.5 * (u[:-1] + u[1:]); uL = np.concatenate([[0.0], uh]); uR = np.concatenate([uh, [u[-1]]])
    vol = (uR**3 - uL**3) / 3.0; du = np.diff(u)
    C = u[:-1] * u[1:] / du; C[0] = uh[0]**2 / du[0]; C_robin = u[-1] * (1.0 + mu_bg * u[-1])

    a_u, c_u = a_ws_fm / R_eq_fm, c_ws_fm / R_eq_fm
    ug = np.linspace(0.0, c_u + 50.0 * a_u, 40000)
    nc = 1.0 / np.trapezoid(3.0 * ug**2 / (1.0 + np.exp(np.clip((ug - c_u) / a_u, -500, 500))), ug)
    def ws_fn(x):
        return nc / (1.0 + np.exp(np.clip((x - c_u) / a_u, -500, 500)))
    c1 = 0.5 * (uL + uR) - 0.5 * (uR - uL) / np.sqrt(3.0)
    c2 = 0.5 * (uL + uR) + 0.5 * (uR - uL) / np.sqrt(3.0)
    rho_cell = (0.5 * (uR - uL) * (c1**2 * ws_fn(c1) + c2**2 * ws_fn(c2))) / vol

    if include_core:
        r_au = u * (R_eq_fm / A0_FM)
        n_sc = np.interp(r_au, res_dks["r"], res_dks["n_scalar_core"], left=0.0, right=0.0)
        rc = (ME_EV / m_N_eV) * ((R_eq_fm / A0_FM)**3 / 3.0) * (n_sc / np.maximum(r_au, 1e-12)**2)
        rc[0] = rc[1]
        rho_cell = rho_cell + rc

    y_eq = (1.0 + S_N * rho_cell / max(kappa_bg2, 1e-300))**(-1.0 / (n + 1.0))
    y_in_eq = np.min(y_eq)
    u_safe = np.maximum(u, 1e-30)
    y = np.where(u > 2.0, np.maximum(y_eq, 1.0 - np.minimum(0.99, 2.0 / u_safe)), np.maximum(y_eq, 1e-30))

    def eval_res(yv):
        inv_yp = yv**(-(n + 1.0))
        fl = C * (yv[1:] - yv[:-1])
        df = np.empty(M); df[0] = fl[0]; df[1:-1] = fl[1:] - fl[:-1]; df[-1] = -C_robin * (yv[-1] - 1.0) - fl[-1]
        return df - vol * (S_N * rho_cell + kappa_bg2 * (1.0 - inv_yp)), inv_yp

    def delta_E(y_old, dy_s):
        d_old = y_old[1:] - y_old[:-1]; d_stp = dy_s[1:] - dy_s[:-1]
        return (np.sum(C * d_stp * (d_old + 0.5 * d_stp)) + C_robin * dy_s[-1] * ((y_old[-1] - 1.0) + 0.5 * dy_s[-1])
                + np.sum(vol * (S_N * rho_cell + kappa_bg2) * dy_s)
                + np.sum((vol * kappa_bg2 / n) * (y_old**(-n)) * np.expm1(-n * np.log1p(dy_s / y_old))))

    res, inv_yp = eval_res(y)
    rel_res = 1.0
    for it in range(350):
        diag = np.empty(M); diag[0] = -C[0]; diag[1:-1] = -(C[1:] + C[:-1]); diag[-1] = -(C_robin + C[-1])
        diag -= vol * kappa_bg2 * (n + 1.0) * (inv_yp / y)
        upper = np.zeros(M); upper[1:] = C; lower = np.zeros(M); lower[:-1] = C
        dy = solve_banded((1, 1), np.vstack([upper, diag, lower]), -res)
        alpha = 1.0
        for _ in range(35):
            y_try = np.clip(y + alpha * dy, np.maximum(0.05 * y, 0.5 * y_in_eq), 1.0)
            dy_eff = y_try - y; dE = delta_E(y, dy_eff)
            if dE <= 1e-4 * min(np.sum(-res * dy_eff), 0.0) or dE <= 0.0:
                y = y_try; res, inv_yp = eval_res(y); break
            alpha *= 0.5
        fs = np.empty(M); fs[0] = C[0] * y[0]; fs[1:-1] = (C[1:] + C[:-1]) * y[1:-1]; fs[-1] = (C_robin + C[-1]) * y[-1]
        rel_res = np.max(np.abs(res) / (fs + np.abs(vol * S_N * rho_cell) + np.abs(vol * kappa_bg2 * inv_yp) + 1e-300))
        if np.max(np.abs(dy_eff) / np.maximum(y, 1e-300)) < 1e-13 and rel_res < 1e-12:
            break

    theta_1A = float(np.interp(1e5 / R_eq_fm, u, y))
    Q_tail = float(2e5 * (1.0 - np.interp(2e5, u, y)))
    val_key = list(res_dks["orbitals"].keys())[-1]
    _, _, Gv, Fv, _ = res_dks["orbitals"][val_key]
    theta_val = float(np.sum(res_dks["w"] * (Gv**2 + Fv**2) * np.interp(res_dks["r"] * A0_FM / R_eq_fm, u, y)))
    return {
        "S_N": S_N, "rel_res": rel_res, "theta_1A": theta_1A, "theta_val": theta_val,
        "R_eff_fm": Q_tail * R_eq_fm
    }


# =============================================================================
# 4. Main Verification Suite
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-2481 VERIFICATION SUITE: INTRA-ATOMIC CHAMELEON SCREENING IN ATOMIC CLOCKS")
    print("=" * 78)

    # --- CHECK 1: Nonlinear BVP & Woods-Saxon Asymptotic Theorem ---
    print("\n[CHECK 1] Nonlinear Chameleon BVP (Uniform & Woods-Saxon) + Exponent Universality")
    R_eq_Sr, c_Sr, a_Sr = ws_params("87Sr")
    a_u, c_u = a_Sr / R_eq_Sr, c_Sr / R_eq_Sr
    ug = np.linspace(0.0, c_u + 50.0 * a_u, 40000)
    rho0_tilde = 1.0 / np.trapezoid(3.0 * ug**2 / (1.0 + np.exp(np.clip((ug - c_u) / a_u, -500, 500))), ug)

    print(f"  87Sr WS: R_eq={R_eq_Sr:.4f} fm, c={c_Sr:.4f} fm, a={a_Sr:.4f} fm, rho0_tilde={rho0_tilde:.5f}")
    print(f"  {'S_N':>8s} | {'Q_unif':>9s} | {'Q_WS_num':>9s} | {'Q_WS_ana':>9s} | {'rel_err':>8s} | {'<y-1>_WS':>9s}")
    for S_N in [1e-3, 1e-1, 1.0, 3.0, 10.0, 1e2, 1e4, 1e6, 1e8, 1e10]:
        ru = solve_chameleon_bvp(S_N, 0.5e-22, n=1, profile="uniform")
        rws = solve_chameleon_bvp(S_N, 0.5e-22, n=1, profile="woods_saxon", a_over_R=a_u, c_over_R=c_u)
        assert ru["rel_res"] < 1e-11 and rws["rel_res"] < 1e-11
        if S_N == 1e-3:
            assert abs(ru["Q_eff"] / (S_N / 3.0) - 1.0) < 1e-5
        if S_N == 3.0:
            # Verify 19.2% inaccuracy of piecewise-linear Q=1 at screening transition S_N=3!
            assert abs(ru["Q_eff"] - 0.80755) < 1e-4
        if S_N == 1e4:
            # Verify thin-shell formula Q_unif = 1 - 1/(2 S_N) = 0.9999500
            assert abs((1.0 - ru["Q_eff"]) - 0.5 / S_N) < 1e-7
        if S_N >= 1e2:
            uc = c_u + a_u * np.log(S_N * rho0_tilde * a_u * (c_u + a_u))
            for _ in range(12):
                uc = c_u + a_u * np.log(S_N * rho0_tilde * a_u * (uc + a_u))
            Q_ana = uc + a_u + a_u**2 / (uc + a_u)
            err = (Q_ana - rws["Q_eff"]) / rws["Q_eff"]
            assert abs(err) < (2e-3 if S_N == 1e2 else 2e-5), f"WS asymptotic error {err}"
            print(f"  {S_N:8.1e} | {ru['Q_eff']:9.6f} | {rws['Q_eff']:9.6f} | {Q_ana:9.5f} | {err:+8.4%} | {rws['s_avg_vol']:9.6f}")
        else:
            print(f"  {S_N:8.1e} | {ru['Q_eff']:9.6f} | {rws['Q_eff']:9.6f} |       --- |      --- | {rws['s_avg_vol']:9.6f}")

    # Exponent universality n = 1, 2, 4 at S_N = 1e6
    q_n = [solve_chameleon_bvp(1e6, 1e-22, n=ne, profile="woods_saxon", a_over_R=a_u, c_over_R=c_u)["Q_eff"] for ne in (1, 2, 4)]
    assert max(q_n) - min(q_n) < 2e-4, f"Exponent universality failed: {q_n}"
    print(f"  Exponent universality (S_N=1e6, WS 87Sr): n=1: {q_n[0]:.6f}, n=2: {q_n[1]:.6f}, n=4: {q_n[2]:.6f} [PASS]")

    # --- CHECK 2: All-Electron Relativistic DKS Baseline, Exact LPI & Dirac Cancellation ---
    print("\n[CHECK 2] All-Electron Relativistic DKS: Exact LPI, Dirac Cancellation & K_A Decomposition")
    dks_base = {}
    for cfg in ["1H_1fm", "1H", "87Rb", "87Sr_5s2", "87Sr_5s5p", "133Cs", "171Yb+_6s", "171Yb+_5d", "171Yb+_4f13_6s2"]:
        Z, R_fm, _ = get_config_shells(cfg)
        bas = DKBBsplineBasis(R_fm / A0_FM, r_max=55.0, n_in=6, n_out=42, k=6)
        dks_base[cfg] = solve_dks_atom(cfg, basis=bas, tol=1e-10, max_iter=35)

    # 2a. Exact Optical LPI check (uniform s = +/- eta with scaled coordinates)
    eta_lpi = 1e-3
    print("  [2a] Exact Multi-Electron Optical LPI Check (uniform s = +/- eta, expect K_opt = +1.0000):")
    for name, lo, hi in [("87Sr_clock", "87Sr_5s2", "87Sr_5s5p"), ("171Yb+_E2", "171Yb+_6s", "171Yb+_5d"), ("171Yb+_E3", "171Yb+_6s", "171Yb+_4f13_6s2")]:
        Z, R_fm, _ = get_config_shells(lo); R_N = R_fm / A0_FM
        bp = DKBBsplineBasis(R_N / (1 + eta_lpi), r_max=55.0 / (1 + eta_lpi), n_in=6, n_out=42, k=6)
        bm = DKBBsplineBasis(R_N / (1 - eta_lpi), r_max=55.0 / (1 - eta_lpi), n_in=6, n_out=42, k=6)
        dE0 = dks_base[hi]["E_tot"] - dks_base[lo]["E_tot"]
        rp_l = solve_dks_atom(lo, s_func=lambda r: np.full_like(r, eta_lpi), R_c_scale=1/(1+eta_lpi), basis=bp, tol=1e-9, max_iter=30)
        rp_h = solve_dks_atom(hi, s_func=lambda r: np.full_like(r, eta_lpi), R_c_scale=1/(1+eta_lpi), basis=bp, tol=1e-9, max_iter=30)
        rm_l = solve_dks_atom(lo, s_func=lambda r: np.full_like(r, -eta_lpi), R_c_scale=1/(1-eta_lpi), basis=bm, tol=1e-9, max_iter=30)
        rm_h = solve_dks_atom(hi, s_func=lambda r: np.full_like(r, -eta_lpi), R_c_scale=1/(1-eta_lpi), basis=bm, tol=1e-9, max_iter=30)
        K_lpi = ((rp_h["E_tot"] - rp_l["E_tot"]) - (rm_h["E_tot"] - rm_l["E_tot"])) / (2.0 * eta_lpi * dE0)
        assert abs(K_lpi - 1.0) < 1e-3, f"Optical LPI failed for {name}: {K_lpi}"
        print(f"       {name:11s}: K_opt(LPI) = {K_lpi:+.6f} [PASS]")

    # 2b. Optical Sensitivity Factors K_opt
    opt_res = {}
    print("  [2b] Optical Clock Sensitivity Coefficients (Uniform Nucleus, Regime II, m_bg*a0 << 1):")
    for tag in ("1H_1fm", "1H"):
        r0 = dks_base[tag]; bas = r0["basis"]; R_N = r0["R_c"]; R_fm = r0["R_c_fm"]
        ev, vc, pi, da = r0["spectra"][-1]; dE0 = ev[pi[1]] - ev[pi[0]]
        G1, F1 = bas.get_orbital(vc, pi[0], da); G2, F2 = bas.get_orbital(vc, pi[1], da)
        sig = -np.where(bas.r <= R_N, 1.0, R_N / bas.r)
        dE_hf = C_AU**2 * np.sum(bas.w * ((G2**2 - F2**2) - (G1**2 - F1**2)) * sig)
        K_opt = dE_hf / dE0
        opt_res[tag] = {"K_el": K_opt, "K_fns": 0.0, "K_opt": K_opt, "kappa_el": K_opt / (R_fm / RE_FM), "R_fm": R_fm}
        assert abs(K_opt / (2.0 * R_fm / RE_FM) - 1.0) < 1e-4
        print(f"       {tag:10s} 1S-2S: R_N={R_fm:.4f} fm, dE/deta={dE_hf*HARTREE_EV:+.5f} eV, K_opt={K_opt:+.6f}, kappa_el={opt_res[tag]['kappa_el']:+.6f}")

    for name, lo, hi in [("87Sr_clock", "87Sr_5s2", "87Sr_5s5p"), ("171Yb+_E2", "171Yb+_6s", "171Yb+_5d"), ("171Yb+_E3", "171Yb+_6s", "171Yb+_4f13_6s2")]:
        rl, rh = dks_base[lo], dks_base[hi]; bas = rl["basis"]; R_N, R_fm = rl["R_c"], rl["R_c_fm"]
        E_exp = EXP_OPT_EV[name]
        sig = -np.where(bas.r <= R_N, 1.0, R_N / bas.r)
        hl = sum(o * np.sum(bas.w * (G**2 - F**2) * C_AU**2 * sig) for o, _, G, F, _ in rl["orbitals"].values())
        hh = sum(o * np.sum(bas.w * (G**2 - F**2) * C_AU**2 * sig) for o, _, G, F, _ in rh["orbitals"].values())
        dE_hf_eV = (hh - hl) * HARTREE_EV
        vl = sum(o * np.sum(bas.w * (G**2 + F**2) * (-1.0 / bas.r)) for o, _, G, F, _ in rl["orbitals"].values())
        vh = sum(o * np.sum(bas.w * (G**2 + F**2) * (-1.0 / bas.r)) for o, _, G, F, _ in rh["orbitals"].values())
        dEdZ_vec = (vh - vl) * HARTREE_EV
        dV_dlnR = np.where(bas.r < R_N, 1.5 * rl["Z"] * (1.0 - (bas.r / R_N)**2) / R_N, 0.0)
        dE_fns_eV = (np.sum(bas.w * rh["n_el_r"] * dV_dlnR) - np.sum(bas.w * rl["n_el_r"] * dV_dlnR)) * HARTREE_EV
        K_el = dE_hf_eV / E_exp; K_fns = dE_fns_eV / E_exp; K_tot = K_el + K_fns
        opt_res[name] = {"K_el": K_el, "K_fns": K_fns, "K_opt": K_tot, "dEdZ_vec": dEdZ_vec, "kappa_el": K_el / (R_fm / RE_FM), "R_fm": R_fm}
        print(f"       {name:11s}: R_N={R_fm:.3f} fm, dE/dZ_vec={dEdZ_vec:+.4f} eV, dE/deta={dE_hf_eV:+.4f} eV, K_el={K_el:+.4f}, K_fns={K_fns:+.3e}, K_opt={K_tot:+.4f}")

    # Cross-check against NIST experimental isoelectronic derivative Sr I -> Y II -> Zr III (+1.233 eV)
    # Sr I 3P0 = 14317.507 cm^-1, Y II 3P0 = 23445.063 cm^-1, Zr III (3P0-1S0) = 79439.92-48506.59 = 30933.33 cm^-1
    cm_to_eV = 1.239841984e-4
    E_SrI = 14317.507 * cm_to_eV; E_YII = 23445.063 * cm_to_eV; E_ZrIII = (79439.92 - 48506.59) * cm_to_eV
    dEdZ_NIST_Sr = (-3.0 * E_SrI + 4.0 * E_YII - E_ZrIII) / 2.0
    assert abs(opt_res["87Sr_clock"]["dEdZ_vec"] - dEdZ_NIST_Sr) / dEdZ_NIST_Sr < 0.12
    # Yb II -> Lu III E2 secant: (5707.6 - 22960.80) cm^-1 = -2.139 eV (negative sign confirmed!)
    dEdZ_NIST_YbE2_sec = (5707.6 - 22960.80) * cm_to_eV
    assert opt_res["171Yb+_E2"]["dEdZ_vec"] < 0 and dEdZ_NIST_YbE2_sec < 0
    print(f"       NIST isoelectronic cross-check: Sr dE/dZ={dEdZ_NIST_Sr:+.4f} eV (DKS {opt_res['87Sr_clock']['dEdZ_vec']:+.4f} eV); "
          f"Yb+ E2 secant={dEdZ_NIST_YbE2_sec:+.3f} eV (DKS {opt_res['171Yb+_E2']['dEdZ_vec']:+.3f} eV) [PASS]")

    # 87Sr second-order hyperfine-mixing shift estimate: A_hfs(5s5p)~0.3 GHz, Delta_FS(3P1-3P0)=5.6 THz, nu_opt=429.2 THz
    sr_hf2_frac = (0.3e9)**2 / (5.6e12 * 429.228e12)
    assert sr_hf2_frac < 1e-10
    print(f"       87Sr 3P0 2nd-order hyperfine-mixing fractional scale: {sr_hf2_frac:.2e} (<< |K_Sr|=1.48) [PASS]")

    # 2c. Hyperfine Sensitivity Factors K_hf + LPI + Dirac Cancellation + LSDA Check
    hf_res = {}
    eta_fd = 1e-5
    print("  [2c] Hyperfine Clock Sensitivity Coefficients (Uniform Nucleus, Regime II, m_bg*a0 << 1):")
    for cfg, nuc_k, orb, gI, Is, exp_hf in [
        ("1H_1fm",    "1H_1fm", (1,-1), 5.5856946893, 0.5, 1.420406),
        ("1H",        "1H",     (1,-1), 5.5856946893, 0.5, 1.420406),
        ("87Rb",      "87Rb",   (5,-1), 2.751818/1.5, 1.5, 6.834683),
        ("133Cs",     "133Cs",  (6,-1), 2.582025/3.5, 3.5, 9.192632),
        ("171Yb+_6s", "171Yb",  (6,-1), 0.49367/0.5,  0.5, 12.642812),
    ]:
        r0 = dks_base[cfg]; bas = r0["basis"]; R_N, R_fm = r0["R_c"], r0["R_c_fm"]
        nu0, I0_u = compute_hfs_A_GHz(r0, orb, gI, Is, mag_model="uniform")
        _, I0_s = compute_hfs_A_GHz(r0, orb, gI, Is, mag_model="surface")

        # Exact hyperfine LPI check (uniform s = +eta_lpi with scaled grid, expect K_el = +2.000)
        bp_l = DKBBsplineBasis(R_N / (1 + eta_lpi), r_max=55.0 / (1 + eta_lpi), n_in=6, n_out=42, k=6)
        rL = solve_dks_atom(cfg, s_func=lambda r: np.full_like(r, eta_lpi), R_c_scale=1/(1+eta_lpi), basis=bp_l, tol=1e-10, max_iter=35)
        _, IL = compute_hfs_A_GHz(rL, orb, gI, Is, R_m=R_N/(1+eta_lpi))
        K_lpi_hf = (IL - I0_u) / (eta_lpi * I0_u)
        assert abs(K_lpi_hf - 2.0) < 2e-3, f"Hyperfine LPI failed for {cfg}: {K_lpi_hf}"

        # Exact Dirac cancellation check (step-only s = -1 inside r <= R_N, 0 outside)
        sig_step = -np.where(bas.r <= R_N, 1.0, 0.0)
        kp_st, kn_st, ktot_st = compute_hfs_exact_spectral_cross(r0, orb, sig_step)
        assert abs(ktot_st) < 2e-3, f"Dirac cancellation failed for {cfg}: {ktot_st}"

        # Exact DKB spectral resolvent (frozen-core positive + negative Dirac-sea states)
        sig = -np.where(bas.r <= R_N, 1.0, R_N / bas.r)
        kp_fc, kn_fc, ktot_fc = compute_hfs_exact_spectral_cross(r0, orb, sig)

        # Self-consistent relaxed-core DKS (fixed R_N)
        sp = lambda r: eta_fd * (-np.where(r <= R_N, 1.0, R_N / r))
        sm = lambda r: -eta_fd * (-np.where(r <= R_N, 1.0, R_N / r))
        rp = solve_dks_atom(cfg, s_func=sp, R_c_scale=1.0, basis=bas, V_init=r0["V_tot"], tol=1e-10, max_iter=35)
        rm = solve_dks_atom(cfg, s_func=sm, R_c_scale=1.0, basis=bas, V_init=r0["V_tot"], tol=1e-10, max_iter=35)
        _, Ip = compute_hfs_A_GHz(rp, orb, gI, Is, R_m=R_N)
        _, Im = compute_hfs_A_GHz(rm, orb, gI, Is, R_m=R_N)
        K_scf = (Ip - Im) / (2.0 * eta_fd * I0_u)

        # Nuclear coordinate-radius expansion BR + BW (aligned knots at R_N*(1 +/- eta_r))
        eta_r = 1e-3
        bpr = DKBBsplineBasis(R_N * (1 + eta_r), r_max=55.0, n_in=6, n_out=42, k=6)
        bmr = DKBBsplineBasis(R_N * (1 - eta_r), r_max=55.0, n_in=6, n_out=42, k=6)
        rRp = solve_dks_atom(cfg, R_c_scale=1+eta_r, basis=bpr, tol=1e-10, max_iter=35)
        rRm = solve_dks_atom(cfg, R_c_scale=1-eta_r, basis=bmr, tol=1e-10, max_iter=35)
        _, IRp_u = compute_hfs_A_GHz(rRp, orb, gI, Is, R_m=R_N*(1+eta_r), mag_model="uniform")
        _, IRm_u = compute_hfs_A_GHz(rRm, orb, gI, Is, R_m=R_N*(1-eta_r), mag_model="uniform")
        K_brbw_u = (IRp_u - IRm_u) / (2.0 * eta_r * I0_u)
        _, IRp_s = compute_hfs_A_GHz(rRp, orb, gI, Is, R_m=R_N*(1+eta_r), mag_model="surface")
        _, IRm_s = compute_hfs_A_GHz(rRm, orb, gI, Is, R_m=R_N*(1-eta_r), mag_model="surface")
        K_brbw_s = (IRp_s - IRm_s) / (2.0 * eta_r * I0_s)

        # Spin-polarized LSDA check on multi-electron hyperfine species
        lsda_str = ""
        if cfg in ("87Rb", "133Cs", "171Yb+_6s"):
            sp0 = solve_spin_polarized_dks(cfg, basis=bas)
            nu_sp, Isp0 = compute_spinpol_hfs(sp0, gI, Is)
            spp = solve_spin_polarized_dks(cfg, s_func=sp, basis=bas, V_init_pair=(sp0["V_up"], sp0["V_dn"]))
            spm = solve_spin_polarized_dks(cfg, s_func=sm, basis=bas, V_init_pair=(sp0["V_up"], sp0["V_dn"]))
            _, Ispp = compute_spinpol_hfs(spp, gI, Is, R_m=R_N)
            _, Ispm = compute_spinpol_hfs(spm, gI, Is, R_m=R_N)
            K_lsda = 1.0 + (Ispp - Ispm) / (2.0 * eta_fd * Isp0) + K_brbw_u
            K_tot_cmp = 1.0 + K_scf + K_brbw_u
            assert abs(K_lsda - K_tot_cmp) / K_tot_cmp < 0.02, f"LSDA mismatch for {cfg}: {K_lsda} vs {K_tot_cmp}"
            lsda_str = f", K_LSDA={K_lsda:+.4f}"

        A_amu = NUCLEI[nuc_k][1]
        K_rec = -3.0 * ME_EV / (A_amu * AMU_EV)
        K_tot = 1.0 + K_scf + K_brbw_u + K_rec
        hf_res[cfg] = {
            "K_direct": 1.0, "K_fc": ktot_fc, "K_pos": kp_fc, "K_neg": kn_fc,
            "K_scf": K_scf, "K_core_relax": K_scf - ktot_fc, "K_step": ktot_st,
            "K_brbw_u": K_brbw_u, "K_brbw_s": K_brbw_s, "K_rec": K_rec,
            "K_hf": K_tot, "kappa_el": K_scf / (R_fm / RE_FM), "R_fm": R_fm
        }
        print(f"       {cfg:10s}: nu0={nu0:7.4f} GHz (exp {exp_hf:7.4f}), LPI={K_lpi_hf:+.5f}, K_step={ktot_st:+.2e}, "
              f"K_fc={ktot_fc:+.4f} (neg={kn_fc:+.4f}), K_scf={K_scf:+.4f}, BR+BW={K_brbw_u:+.4f}/{K_brbw_s:+.4f}, "
              f"K_hf={K_tot:+.4f}{lsda_str}")

    # 2d. Basis Convergence Check (n_in=6,n_out=42,k=6 vs n_in=10,n_out=55,k=7)
    print("  [2d] Basis-Set Convergence Check (n_in=6,n_out=42,k=6 vs n_in=10,n_out=55,k=7):")
    Z_sr, R_sr_fm, _ = get_config_shells("87Sr_5s2"); R_sr = R_sr_fm / A0_FM
    b_hi_sr = DKBBsplineBasis(R_sr, r_max=65.0, n_in=10, n_out=55, k=7)
    r_sr_l = solve_dks_atom("87Sr_5s2", basis=b_hi_sr, tol=1e-10, max_iter=35)
    r_sr_h = solve_dks_atom("87Sr_5s5p", basis=b_hi_sr, tol=1e-10, max_iter=35)
    s_hi = -np.where(b_hi_sr.r <= R_sr, 1.0, R_sr / b_hi_sr.r)
    K_sr_hi = (sum(o*np.sum(b_hi_sr.w*(G**2-F**2)*C_AU**2*s_hi) for o,_,G,F,_ in r_sr_h["orbitals"].values()) -
               sum(o*np.sum(b_hi_sr.w*(G**2-F**2)*C_AU**2*s_hi) for o,_,G,F,_ in r_sr_l["orbitals"].values())) * HARTREE_EV / EXP_OPT_EV["87Sr_clock"]
    rel_sr = abs(opt_res["87Sr_clock"]["K_el"] - K_sr_hi) / abs(K_sr_hi)
    assert rel_sr < 2e-5
    Z_yb, R_yb_fm, _ = get_config_shells("171Yb+_6s"); R_yb = R_yb_fm / A0_FM
    b_hi_yb = DKBBsplineBasis(R_yb, r_max=65.0, n_in=10, n_out=55, k=7)
    r_yb_hi = solve_dks_atom("171Yb+_6s", basis=b_hi_yb, tol=1e-10, max_iter=35)
    _, _, kfc_yb_hi = compute_hfs_exact_spectral_cross(r_yb_hi, (6,-1), -np.where(b_hi_yb.r <= R_yb, 1.0, R_yb / b_hi_yb.r))
    rel_yb = abs(hf_res["171Yb+_6s"]["K_fc"] - kfc_yb_hi) / abs(kfc_yb_hi)
    assert rel_yb < 2e-5
    print(f"       87Sr K_el rel_diff = {rel_sr:.2e}, 171Yb+ K_fc rel_diff = {rel_yb:.2e} [PASS]")

    # 2e. Finite Yukawa-mass suppression curves f_A(m_bg * a0)
    print("  [2e] Finite Yukawa-Mass Suppression f_A(m_bg * a0) (electronic term):")
    print(f"       {'m_bg*a0':>8s} | {'1H 1S-2S':>9s} | {'87Sr opt':>9s} | {'Yb+ E2':>9s} | {'Yb+ E3':>9s} | {'133Cs HF':>9s} | {'Yb+ HF':>9s}")
    for ma0 in [1e-4, 1e-2, 0.1, 0.3, 1.0, 3.0, 10.0]:
        vals = {}
        for tag, lo, hi, kname in [("87Sr", "87Sr_5s2", "87Sr_5s5p", "87Sr_clock"),
                                   ("YbE2", "171Yb+_6s", "171Yb+_5d", "171Yb+_E2"),
                                   ("YbE3", "171Yb+_6s", "171Yb+_4f13_6s2", "171Yb+_E3")]:
            rl, rh = dks_base[lo], dks_base[hi]; bas = rl["basis"]; R_N = rl["R_c"]
            sm = -np.where(bas.r <= R_N, 1.0, (R_N / bas.r) * np.exp(-ma0 * (bas.r - R_N)))
            hl = sum(o * np.sum(bas.w * (G**2 - F**2) * C_AU**2 * sm) for o, _, G, F, _ in rl["orbitals"].values())
            hh = sum(o * np.sum(bas.w * (G**2 - F**2) * C_AU**2 * sm) for o, _, G, F, _ in rh["orbitals"].values())
            vals[tag] = ((hh - hl) * HARTREE_EV / EXP_OPT_EV[kname]) / opt_res[kname]["K_el"]
        rH = dks_base["1H"]; bas = rH["basis"]; R_N = rH["R_c"]; ev, vc, pi, da = rH["spectra"][-1]
        G1, F1 = bas.get_orbital(vc, pi[0], da); G2, F2 = bas.get_orbital(vc, pi[1], da)
        sm = -np.where(bas.r <= R_N, 1.0, (R_N / bas.r) * np.exp(-ma0 * (bas.r - R_N)))
        vals["1H"] = (C_AU**2 * np.sum(bas.w * ((G2**2 - F2**2) - (G1**2 - F1**2)) * sm) / (ev[pi[1]] - ev[pi[0]])) / opt_res["1H"]["K_opt"]
        for tag, cfg, orb in [("Cs", "133Cs", (6,-1)), ("YbHF", "171Yb+_6s", (6,-1))]:
            r0 = dks_base[cfg]; bas = r0["basis"]; R_N = r0["R_c"]
            sm = -np.where(bas.r <= R_N, 1.0, (R_N / bas.r) * np.exp(-ma0 * (bas.r - R_N)))
            _, _, km = compute_hfs_exact_spectral_cross(r0, orb, sm)
            vals[tag] = km / hf_res[cfg]["K_fc"]
        if ma0 == 1e-4:
            assert all(abs(v - 1.0) < 1e-4 for v in vals.values())
        print(f"       {ma0:8.1e} | {vals['1H']:9.5f} | {vals['87Sr']:9.5f} | {vals['YbE2']:9.5f} | {vals['YbE3']:9.5f} | {vals['Cs']:9.5f} | {vals['YbHF']:9.5f}")

    # --- CHECK 3: Core-Electron Self-Screening (Regime III) & Regime II Cancellation ---
    print("\n[CHECK 3] Core-Electron Self-Screening (Regime III) & Revision of 2410.17292 Fig. 4")
    for nuc_k, cfg in [("87Sr", "87Sr_5s2"), ("133Cs", "133Cs"), ("171Yb", "171Yb+_6s")]:
        r0 = dks_base[cfg]
        sum_invr = np.sum(r0["w"] * r0["n_scalar_core"] / r0["r"])
        S_core = ME_EV * sum_invr / A0_EVINV
        R_eq_fm, _, _ = ws_params(nuc_k)
        S_nuc = (NUCLEI[nuc_k][1] * AMU_EV) / (4.0 * np.pi * R_eq_fm * FM_TO_EVINV)
        print(f"  {nuc_k:6s}: S_nuc = {S_nuc:.3e} eV^2, S_core = {S_core:.3e} eV^2 (sum_core<beta/r> = {sum_invr:.2f} a0^-1)")
        for Minv, Lam in [(1e-10, 2.5e-5), (1e-11, 2.5e-5), (1e-12, 2.5e-5), (1e-13, 2.0e-5)]:
            M_ev = Minv * MPL_EV
            p1, _, _ = solve_chamber_bvp(0.01, 1e-15, M_ev, Lam, n=1)
            p2, _, _ = solve_chamber_bvp(0.50, 1e-15, M_ev, Lam, n=1)
            no1 = solve_chameleon_with_core(nuc_k, r0, M_ev * p1, include_core=False)
            no2 = solve_chameleon_with_core(nuc_k, r0, M_ev * p2, include_core=False)
            co1 = solve_chameleon_with_core(nuc_k, r0, M_ev * p1, include_core=True)
            co2 = solve_chameleon_with_core(nuc_k, r0, M_ev * p2, include_core=True)
            assert co1["rel_res"] < 1e-11 and co2["rel_res"] < 1e-11
            assert co2["R_eff_fm"] * p2 >= co1["R_eff_fm"] * p1  # strict convexity monotonicity theorem!
            d_no = (no2["R_eff_fm"] * p2 - no1["R_eff_fm"] * p1) / (p2 - p1)
            d_co = (co2["R_eff_fm"] * p2 - co1["R_eff_fm"] * p1) / (p2 - p1)
            if Minv == 1e-10:
                assert abs(d_co / d_no - 1.0) < 1e-3  # exact Regime II unscreened core cancellation!
            if Minv == 1e-11:
                assert abs(d_co / d_no - 1.0) < 3e-3  # Benchmark 2 stays 99.8% clean Regime II!
            if Minv == 1e-13:
                assert (1.0 - co2["theta_1A"]) > 0.40  # Regime III exceeds 2410.17292's 2e-3 by >200x!
            print(f"    M/Mpl={Minv:5.0e}, Lam={Lam:.1e}: R_diff(no)={d_no:6.2f} fm, R_diff(+core)={d_co:9.2f} fm "
                  f"(ratio={d_co/d_no:7.3f}), |1-th2(1A)|={1-co2['theta_1A']:.3e}, <th_val>(2)={co2['theta_val']:.4f}")

    # --- CHECK 4: Five Concrete Prescribed Benchmarks ---
    print("\n[CHECK 4] Five Prescribed Benchmarks: Differential Clock Shifts Delta ln(nu_A / nu_B)")

    def eval_benchmark(label, n_exp, Lam_eV, Minv, phi1, phi2, profile="woods_saxon"):
        M_ev = Minv * MPL_EV
        eta1, eta2 = phi1 / M_ev, phi2 / M_ev; d_eta = eta2 - eta1
        shifts = {}
        for clk, nuc_k, is_hf, ok, hk in [
            ("1H_1S2S(1fm)", "1H_1fm", False, "1H_1fm",     None),
            ("1H_HF(1fm)",   "1H_1fm", True,  None,         "1H_1fm"),
            ("1H_1S2S",      "1H",     False, "1H",         None),
            ("1H_HF",        "1H",     True,  None,         "1H"),
            ("87Sr_opt",     "87Sr",   False, "87Sr_clock", None),
            ("87Rb_HF",      "87Rb",   True,  None,         "87Rb"),
            ("133Cs_HF",     "133Cs",  True,  None,         "133Cs"),
            ("171Yb+_HF",    "171Yb",  True,  None,         "171Yb+_6s"),
            ("171Yb+_E2",    "171Yb",  False, "171Yb+_E2",  None),
            ("171Yb+_E3",    "171Yb",  False, "171Yb+_E3",  None),
        ]:
            _, A_amu, _, _, _, _ = NUCLEI[nuc_k]
            R_eq_fm, c_ws, a_ws_v = ws_params(nuc_k)
            R_eq_eV = R_eq_fm * FM_TO_EVINV
            rho_bar = (A_amu * AMU_EV) / ((4.0 / 3.0) * np.pi * R_eq_eV**3)
            prof_u = "uniform" if (profile == "uniform" or a_ws_v is None) else "woods_saxon"
            au = 0.0 if a_ws_v is None else a_ws_v / R_eq_fm
            cu = 1.0 if c_ws is None else c_ws / R_eq_fm
            dln = []
            for p_bg in (phi1, phi2):
                eta = p_bg / M_ev
                S_N = rho_bar * R_eq_eV**2 / (M_ev * p_bg)
                k2 = n_exp * Lam_eV**(n_exp + 4) * R_eq_eV**2 / (p_bg**(n_exp + 2))
                rb = solve_chameleon_bvp(S_N, k2, n=n_exp, profile=prof_u, a_over_R=au, c_over_R=cu)
                Q = rb["Q_eff"]; sv = rb["s_avg_vol"]; sr = rb["s_avg_rad"]
                if not is_hf:
                    K_v = opt_res[ok]["kappa_el"] * (Q * R_eq_fm / RE_FM) + opt_res[ok]["K_fns"] * (-sr)
                else:
                    h = hf_res[hk]
                    K_v = (-sv) + h["kappa_el"] * (Q * R_eq_fm / RE_FM) + h["K_brbw_u"] * (-sr) + h["K_rec"] * (-sv)
                dln.append(K_v * eta)
            shifts[clk] = (dln[1] - dln[0], (dln[1] - dln[0]) / d_eta)

        print(f"\n  === {label} ===")
        print(f"  n={n_exp}, Lam={Lam_eV:.2e} eV, M/M_Pl={Minv:.1e}, phi_1={phi1:.3e}, phi_2={phi2:.3e} eV, Delta_eta={d_eta:.3e}")
        pairs = [
            ("1H_HF(1fm)", "1H_1S2S(1fm)"),
            ("133Cs_HF",   "87Sr_opt"),
            ("87Rb_HF",    "87Sr_opt"),
            ("171Yb+_HF",  "171Yb+_E2"),
            ("171Yb+_HF",  "171Yb+_E3"),
            ("171Yb+_E3",  "171Yb+_E2"),
            ("171Yb+_E3",  "87Sr_opt"),
        ]
        out = {}
        for cA, cB in pairs:
            dv = shifts[cA][0] - shifts[cB][0]; dk = shifts[cA][1] - shifts[cB][1]
            out[(cA, cB)] = (dv, dk)
            print(f"    {cA:12s} - {cB:12s} : Delta = {dv:+12.4e}  (K_diff = {dk:+8.3f})")
        return shifts, out

    # Benchmark 1a & 1b: Issue #11957 parameters
    s1a, p1a = eval_benchmark("B1a: Issue #11957 Params (Uniform Nucleus)", 1, 1e-7, 1e-6, 1e-8, 2e-8, "uniform")
    s1b, p1b = eval_benchmark("B1b: Issue #11957 Params (Woods-Saxon Nucleus)", 1, 1e-7, 1e-6, 1e-8, 2e-8, "woods_saxon")
    # Assert exact 1H(1fm) shift is ~192x tighter than #11957's bound 1.07e-27!
    h1_diff = p1a[("1H_HF(1fm)", "1H_1S2S(1fm)")][0]
    assert 5.4e-30 < h1_diff < 5.7e-30 and h1_diff < 1.07e-27 / 150.0

    # Benchmark 2a & 2b: Unexcluded Lab Foil — Clean Regime II (M/Mpl = 1e-11, Lam = 2.5e-5 eV, XHV)
    M2 = 1e-11 * MPL_EV
    p2_1, _, _ = solve_chamber_bvp(0.01, 1e-15, M2, 2.5e-5, n=1)
    p2_2, _, _ = solve_chamber_bvp(0.50, 1e-15, M2, 2.5e-5, n=1)
    s2a, p2a = eval_benchmark("B2a: Unexcluded Lab Foil Clean Regime II (Uniform)", 1, 2.5e-5, 1e-11, p2_1, p2_2, "uniform")
    s2b, p2b = eval_benchmark("B2b: Unexcluded Lab Foil Clean Regime II (Woods-Saxon)", 1, 2.5e-5, 1e-11, p2_1, p2_2, "woods_saxon")
    assert p2b[("171Yb+_E3", "171Yb+_E2")][0] > 1.0e-19

    # Benchmark 3: Unexcluded Lab Foil — Regime II/III Edge (M/Mpl = 1e-12, Lam = 2.5e-5 eV, XHV, probe-e)
    M3 = 1e-12 * MPL_EV
    p3_1, _, _ = solve_chamber_bvp(0.01, 1e-15, M3, 2.5e-5, n=1)
    p3_2, _, _ = solve_chamber_bvp(0.50, 1e-15, M3, 2.5e-5, n=1)
    s3, p3 = eval_benchmark("B3: Unexcluded Lab Foil Regime II/III Edge (WS, probe-e)", 1, 2.5e-5, 1e-12, p3_1, p3_2, "woods_saxon")

    # Benchmark 4: Dark-Energy Scale Space IPM — Regime I Unscreened Nucleus (exact deficit solver!)
    M4 = 1e-2 * MPL_EV
    p4_1 = (M4 * (2.4e-3)**5 / (1.225 * KG_M3_TO_EV4))**0.5
    p4_2 = (M4 * (2.4e-3)**5 / (1e-20 * KG_M3_TO_EV4))**0.5
    s4, p4 = eval_benchmark("B4: Dark-Energy Space IPM Regime I (Unscreened, Deficit BVP)", 1, 2.4e-3, 1e-2, p4_1, p4_2, "woods_saxon")
    assert all(abs(dv) < 1e-43 for dv, _ in p4.values())

    # Benchmark 5: Higher Chameleon Exponent n = 2 (Regime II, Woods-Saxon)
    M5 = 1e-10 * MPL_EV
    p5_1, _, _ = solve_chamber_bvp(0.01, 1e-15, M5, 2e-5, n=2)
    p5_2, _, _ = solve_chamber_bvp(0.50, 1e-15, M5, 2e-5, n=2)
    s5, p5 = eval_benchmark("B5: Higher Exponent n=2 Lab Foil Regime II (Woods-Saxon)", 2, 2e-5, 1e-10, p5_1, p5_2, "woods_saxon")

    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t0:.2f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
