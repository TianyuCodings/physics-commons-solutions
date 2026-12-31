#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-002019 (PC-2019):
  "Mass-number scaling and shell dependence of the nuclear D-term D(0) across atomic nuclei"

Uses ONLY Python 3 standard library, numpy, and scipy (no network access, no external data).
Reproduces every benchmark and every result reported in SOLUTION.md and verifies all claims
with explicit assertions.

Sections verified:
  1. Benchmark reproduction of Hatta-Oishi-Oka (arXiv:2605.12023 Table II, DD-ME2, Nsh=12)
     + continuum convergence (Nsh=36) + independent RK4 coordinate-space Dirac verification
     + Guzey-Siddikov (hep-ph/0509158 Table 1, Walecka QHD-I) benchmark.
  2. Exact 3D harmonic-oscillator orbital shear law & U(3) major-shell sum rule
     + exact radial Dirac shear-pressure identity
     + microscopic orbital & N_osc-shell decomposition across pure-HO (16O, 40Ca, 60Ca, 80Zr, 110Zr),
       mixed HO+SO (48Ca, 68Ni, 90Zr), and doubly-SO intruder closures (56Ni, 78Ni, 100Sn, 132Sn, 208Pb),
       including the microscopic Pb N=114 -> 126 -> 132 level-inversion & N_osc=5 completion mechanism.
  3. Six modern relativistic EDFs (DD-ME2, DD-ME1, TW99, NL3, NL3*, FSUGold) across 10 magic/sub-magic
     nuclei + 3 pure doubly-HO spherical benchmarks (60Ca, 80Zr, 110Zr), Coulomb OFF and ON:
     - Experimental validation on 40Ca and 208Pb (B/A, r_ch, neutron skin).
     - Exact Coulomb theorems (matter von Laue shift, D_p^QCD - D_s^QCD virial identity,
       c_bar_QCD(0) & c_bar_QCD'(0), exact equivalence D_reg == D_fin == lim_{t->0-}[D_full - D_QED^IR]).
     - Full fit-set sensitivity of power-law exponents beta_surf (all 10, 9 w/o 78Ni, 2605.12023 Tab II 6,
       Tab II w/o 16O, stable doubly-magic 5, pure doubly-HO 5, doubly-SO 3, plus D_s^mes and D_reg).
     - Exact bulk-dilution analysis of D_tot = D_surf + A^2 D_N comparing RMF, liquid-drop, and Skyrme.
  4. Self-consistent BCS pairing across full Ca, Sn, and Pb chains (DD-ME2, NL3, FSUGold, Coulomb OFF;
     plus DD-ME2 Coulomb ON), full-chain power-law fits, pairing dichotomy (N=114 vs N=20,28,82,126),
     and EDF/Coulomb comparison of the Pb N=126 slope kink vs shallow local maximum.
  5. Leading-order SU(3)_f quark-to-total QCD matching, LO spin-2 evolution, neutron-intruder charge-weight
     suppression, and meson quark-momentum-fraction uncertainty band.
  6. Microscopic finite-t RMF D_mat(t) vs sharp-edge liquid drop D_LD(t) at diffractive dips
     + vectorized leading-order spin-0 DVCS+BH+I Poisson Fisher-information distinguishability bounds
       (calibrated to Guo-Hatta arXiv:2611.36693 Table I, then extended to realistic RMF D_mat(t),
       stylized beta=7/3 vs 1.8 separation, and shell-closure jumps at EIC & EIcC).
"""

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigh, solve_banded
from scipy.optimize import brentq
from scipy.special import eval_genlaguerre, eval_gegenbauer, gammaln, spherical_jn
from numpy.polynomial.legendre import legval

HBARC = 197.3269804         # MeV fm
ALPHA_EM = 1.0 / 137.035999084
GEV2_TO_NB = 0.3893793721e6 # (hbar c)^2 in nb * GeV^2

# ==============================================================================
# PUBLISHED RELATIVISTIC EDF PARAMETER SETS (verified from opened arXiv sources)
# ==============================================================================
EDFS = {
    # Lalazissis et al., PRC 71, 024312 (2005); arXiv:2605.12023 Table I
    "DD-ME2": dict(
        name="DD-ME2", kind="DD", M=939.0,
        m_s=550.1238, m_w=783.0, m_r=763.0,
        g_s=10.5396, g_w=13.0189, g_r=3.6836,
        a_s=1.3881, b_s=1.0943, c_s=1.7057, d_s=0.4421,
        a_w=1.3892, b_w=0.9240, c_w=1.4620, d_w=0.4775,
        a_r=0.5647, rho_sat=0.152,
    ),
    # Niksic et al., PRC 66, 024306 (2002), arXiv:nucl-th/0205009 Table 1
    "DD-ME1": dict(
        name="DD-ME1", kind="DD", M=939.0,
        m_s=549.5255, m_w=783.0, m_r=763.0,
        g_s=10.4434, g_w=12.8939, g_r=3.8053,
        a_s=1.3854, b_s=0.9781, c_s=1.5342, d_s=0.4661,
        a_w=1.3879, b_w=0.8525, c_w=1.3566, d_w=0.4957,
        a_r=0.5008, rho_sat=0.152,
    ),
    # Typel & Wolter, NPA 656, 331 (1999); quoted in arXiv:nucl-th/0205009 Table 1
    "TW99": dict(
        name="TW99", kind="DD", M=939.0,
        m_s=550.0, m_w=783.0, m_r=763.0,
        g_s=10.7285, g_w=13.2902, g_r=3.6610,
        a_s=1.3655, b_s=0.2261, c_s=0.4097, d_s=0.9020,
        a_w=1.4025, b_w=0.1726, c_w=0.3443, d_w=0.9840,
        a_r=0.5150, rho_sat=0.153,
    ),
    # Lalazissis, Konig & Ring, PRC 55, 540 (1997), arXiv:nucl-th/9607039 Table 2
    "NL3": dict(
        name="NL3", kind="NL", M=939.0,
        m_s=508.194, m_w=782.501, m_r=763.0,
        g_s=10.217, g_w=12.868, g_r=4.474,
        g2=-10.431, g3=-28.885, zeta=0.0, Lam_v=0.0,
    ),
    # Lalazissis et al., PLB 671, 36 (2009), arXiv:0909.1432 Table 3
    "NL3*": dict(
        name="NL3*", kind="NL", M=939.0,
        m_s=502.5742, m_w=782.600, m_r=763.0,
        g_s=10.0944, g_w=12.8065, g_r=4.5748,
        g2=-10.8093, g3=-30.1486, zeta=0.0, Lam_v=0.0,
    ),
    # Todd-Rutel & Piekarewicz, PRL 95, 122501 (2005), arXiv:nucl-th/0504034 & arXiv:0709.2699 Tab I
    "FSUGold": dict(
        name="FSUGold", kind="NL", M=939.0,
        m_s=491.5000, m_w=782.500, m_r=763.0,
        g_s=np.sqrt(112.1996), g_w=np.sqrt(204.5469), g_r=0.5 * np.sqrt(138.4701),
        g2=-1.4203 * (112.1996 ** 1.5) / (2.0 * HBARC),
        g3=0.0238 * (112.1996 ** 2) / 6.0,
        zeta=0.0600, Lam_v=0.0300,
    ),
    # Linear Walecka QHD-I (Serot & Walecka 1986; Guzey & Siddikov hep-ph/0509158)
    "QHD-I": dict(
        name="QHD-I", kind="NL", M=939.0,
        m_s=520.0, m_w=783.0, m_r=763.0,
        g_s=np.sqrt(109.626), g_w=np.sqrt(190.431), g_r=0.0,
        g2=0.0, g3=0.0, zeta=0.0, Lam_v=0.0,
    ),
}

# ==============================================================================
# SPHERICAL RMF + BCS SOLVER (with SHO basis caching & warm-start support)
# ==============================================================================
def couplings_dd(rho_B, p):
    x = np.maximum(rho_B, 0.0) / p["rho_sat"]
    ys = x + p["d_s"]
    num_s = 1.0 + p["b_s"] * ys * ys
    den_s = 1.0 + p["c_s"] * ys * ys
    gs = p["g_s"] * p["a_s"] * num_s / den_s
    dgs = (p["g_s"] * p["a_s"] / p["rho_sat"]) * (
        2.0 * p["b_s"] * ys / den_s - num_s * 2.0 * p["c_s"] * ys / (den_s * den_s)
    )
    yw = x + p["d_w"]
    num_w = 1.0 + p["b_w"] * yw * yw
    den_w = 1.0 + p["c_w"] * yw * yw
    gw = p["g_w"] * p["a_w"] * num_w / den_w
    dgw = (p["g_w"] * p["a_w"] / p["rho_sat"]) * (
        2.0 * p["b_w"] * yw / den_w - num_w * 2.0 * p["c_w"] * yw / (den_w * den_w)
    )
    gr = p["g_r"] * np.exp(-p["a_r"] * (x - 1.0))
    dgr = -p["a_r"] / p["rho_sat"] * gr
    return gs, gw, gr, dgs, dgw, dgr

def solve_helmholtz_fd(r, source, m_MeV):
    h = r[1] - r[0]
    m = m_MeV / HBARC
    N = len(r)
    rhs_f = r * source
    c_off = -1.0 / (h * h) + (m * m) / 12.0
    c_diag = 2.0 / (h * h) + 10.0 * (m * m) / 12.0
    ab = np.zeros((3, N))
    ab[0, 1:] = c_off
    ab[1, :] = c_diag
    ab[2, :-1] = c_off
    rhs = (10.0 / 12.0) * rhs_f
    rhs[1:] += rhs_f[:-1] / 12.0
    rhs[:-1] += rhs_f[1:] / 12.0
    ab[1, -1] += c_off * np.exp(-m * h)
    u = solve_banded((1, 1), ab, rhs)
    return u / r

def deriv_fd4(y, h):
    y0 = (15.0 * y[0] - 6.0 * y[1] + y[2]) / 10.0
    yp = np.empty(len(y) + 4)
    yp[0] = y[0]
    yp[1] = y0
    yp[2:-2] = y
    ratio = y[-1] / y[-2] if abs(y[-2]) > 1e-300 else 0.0
    ratio = np.clip(ratio, 0.0, 1.0)
    yp[-2] = y[-1] * ratio
    yp[-1] = yp[-2] * ratio
    return (-yp[4:] + 8.0 * yp[3:-1] - 8.0 * yp[1:-3] + yp[:-4]) / (12.0 * h)

def sho_radial_and_deriv(n, l, r, b0):
    xi = r / b0
    xi2 = xi * xi
    Nnl = np.exp(0.5 * (np.log(2.0) + gammaln(n + 1.0) - gammaln(n + l + 1.5))) * (b0 ** (-1.5))
    L = eval_genlaguerre(n, l + 0.5, xi2)
    env = (xi ** l) * np.exp(-0.5 * xi2)
    R = Nnl * env * L
    dL_dxi = -2.0 * xi * eval_genlaguerre(n - 1, l + 1.5, xi2) if n > 0 else 0.0
    dR_dr = (Nnl / b0) * np.exp(-0.5 * xi2) * (
        (l * (xi ** (l - 1)) if l > 0 else 0.0) * L
        - (xi ** (l + 1)) * L
        + (xi ** l) * dL_dxi
    )
    return R, dR_dr

_SHO_CACHE = {}

def _get_sho_basis(Nsh, Rmax, Nr, b0_r):
    key = (Nsh, Rmax, Nr, b0_r)
    if key in _SHO_CACHE:
        return _SHO_CACHE[key]
    h = Rmax / Nr
    r = (np.arange(Nr) + 1) * h
    if Nr % 2 == 0:
        w = np.zeros(Nr)
        w[0::2] = 4.0 * h / 3.0
        w[1::2] = 2.0 * h / 3.0
        w[-1] = h / 3.0
    else:
        w = np.ones(Nr) * h
    w3 = 4.0 * np.pi * r * r * w
    R_dict, dR_dict = {}, {}
    for l in range(Nsh + 2):
        nmax = (Nsh + 1 - l) // 2
        R_arr = np.zeros((nmax + 1, Nr))
        dR_arr = np.zeros((nmax + 1, Nr))
        for n in range(nmax + 1):
            R_arr[n], dR_arr[n] = sho_radial_and_deriv(n, l, r, b0_r)
        R_dict[l] = R_arr
        dR_dict[l] = dR_arr
    kappas = []
    for l in range(9):
        kappas.append((-(l + 1), l, l + 1, 2 * l + 2))
        if l > 0:
            kappas.append((l, l, l - 1, 2 * l))
    K_mat = {}
    for kappa, l, l_t, deg in kappas:
        nf = (Nsh - l) // 2 + 1
        ng = (Nsh + 1 - l_t) // 2 + 1
        Rf = R_dict[l][:nf]
        dRf = dR_dict[l][:nf]
        Rg = R_dict[l_t][:ng]
        op_f = -(dRf + ((1.0 + kappa) / r)[None, :] * Rf)
        K = (Rg * (r * r * w)[None, :]) @ op_f.T * HBARC
        K_mat[kappa] = (nf, ng, K)
    val = (h, r, w, w3, R_dict, dR_dict, kappas, K_mat)
    if len(_SHO_CACHE) < 128:
        _SHO_CACHE[key] = val
    return val

def solve_bcs_gap(eps_arr, deg_arr, N_target, G_pair, pair_window=12.0):
    n_lev = len(eps_arr)
    cum = np.cumsum(deg_arr)
    idx_f = min(int(np.searchsorted(cum, N_target)), n_lev - 1)
    eps_f = eps_arr[idx_f]

    def sharp():
        occ = np.zeros(n_lev)
        rem = float(N_target)
        for i in range(n_lev):
            o = min(float(deg_arr[i]), rem)
            occ[i] = o
            rem -= o
        return occ

    if G_pair <= 0.0:
        return sharp(), 0.0, eps_f, 0.0

    active = (np.abs(eps_arr - eps_f) <= pair_window) & (eps_arr < 939.0 + 5.0)
    below = (~active) & (eps_arr < eps_f)
    N_act = N_target - float(np.sum(deg_arr[below]))
    ea = eps_arr[active]
    da = deg_arr[active]
    if N_act <= 1e-9 or N_act >= np.sum(da) - 1e-9:
        return sharp(), 0.0, eps_f, 0.0

    half_da = 0.5 * da
    lo_lam, hi_lam = float(ea[0] - 25.0), float(ea[-1] + 25.0)

    def solve_lam(Delta):
        d2 = Delta * Delta
        return brentq(lambda lam: np.sum(half_da * (1.0 - (ea - lam) / np.sqrt((ea - lam)**2 + d2))) - N_act,
                      lo_lam, hi_lam, xtol=1e-11, rtol=1e-11)

    def gap_res(Delta):
        lam = solve_lam(Delta)
        return 0.25 * G_pair * np.sum(da / np.sqrt((ea - lam)**2 + Delta * Delta)) - 1.0

    if gap_res(1e-4) <= 0.0:
        return sharp(), 0.0, solve_lam(1e-4), 0.0

    d_hi = 10.0
    while gap_res(d_hi) > 0.0 and d_hi < 100.0:
        d_hi *= 2.0
    Delta = brentq(gap_res, 1e-4, d_hi, xtol=1e-9, rtol=1e-9)
    lam = solve_lam(Delta)
    E = np.sqrt((ea - lam)**2 + Delta * Delta)
    occ = np.zeros(n_lev)
    occ[below] = deg_arr[below]
    occ[active] = da * 0.5 * (1.0 - (ea - lam) / E)
    return occ, Delta, lam, -(Delta * Delta) / G_pair

def solve_rmf(
    Z, N_neut, edf_name="DD-ME2",
    Nsh=28, Rmax=24.0, Nr=500,
    coulomb=False,
    pairing=False, G_p=0.0, G_n=None, pair_window=12.0,
    max_iter=200, tol=1e-9, init_state=None,
):
    p = EDFS[edf_name]
    A = Z + N_neut
    if pairing and G_n is None:
        G_n = 18.0 / A
    hw0 = 41.0 * (A ** (-1.0 / 3.0))
    b0 = round(float(HBARC / np.sqrt(p["M"] * hw0)), 4)
    h, r, w, w3, R_dict, dR_dict, kappas_all, K_mat = _get_sho_basis(Nsh, Rmax, Nr, b0)
    l_cap = 4 if A <= 62 else (6 if A <= 150 else 7)
    kappas = [k for k in kappas_all if k[1] <= l_cap]

    if init_state is not None and len(init_state["sig"]) == Nr:
        sig = init_state["sig"].copy()
        ome = init_state["ome"].copy()
        rho_f = init_state["rho_f"].copy()
        phi_c = init_state["phi_c"].copy() if coulomb else np.zeros(Nr)
        rho_B = init_state["rho_B"].copy() * (A / np.sum(w3 * init_state["rho_B"]))
        rho_s = init_state["rho_s"].copy() * (A / np.sum(w3 * init_state["rho_B"]))
        rho_I = init_state["rho_I"].copy()
    else:
        R0 = 1.2 * (A ** (1.0 / 3.0))
        ws = 1.0 / (1.0 + np.exp((r - R0) / 0.55))
        sig = -(380.0 / HBARC) / p["g_s"] * ws
        ome = +(310.0 / HBARC) / p["g_w"] * ws
        rho_f = -((N_neut - Z) / A) * (25.0 / HBARC) / p["g_r"] * ws if p["g_r"] > 0 else np.zeros(Nr)
        phi_c = np.zeros(Nr)
        rho_B = 0.15 * ws
        rho_B *= A / np.sum(w3 * rho_B)
        rho_s = 0.92 * rho_B
        rho_I = ((Z - N_neut) / A) * rho_B

    M_nuc = p["M"]
    Delta_p = Delta_n = E_pair_p = E_pair_n = 0.0
    hist_x, hist_f = [], []

    for it in range(max_iter):
        if p["kind"] == "DD":
            gs, gw, gr, dgs, dgw, dgr = couplings_dd(rho_B, p)
            SigR = HBARC * (dgs * sig * rho_s + dgw * ome * rho_B + dgr * rho_f * rho_I)
        else:
            gs, gw, gr = p["g_s"], p["g_w"], p["g_r"]
            SigR = np.zeros(Nr)

        Mstar = M_nuc + HBARC * gs * sig
        V_n = HBARC * (gw * ome - gr * rho_f) + SigR
        V_p = HBARC * (gw * ome + gr * rho_f) + SigR + (HBARC * phi_c if coulomb else 0.0)

        def solve_species(V_pot, N_target, G_sp):
            levels = []
            w_p = (Mstar + V_pot) * r * r * w
            w_m = (-Mstar + V_pot) * r * r * w
            Hp_cache = {}
            Hm_cache = {}
            for kappa, l, l_t, deg in kappas:
                nf, ng, K = K_mat[kappa]
                hp_key = (l, nf)
                Hp = Hp_cache.get(hp_key)
                if Hp is None:
                    Rf = R_dict[l][:nf]
                    Hp = (Rf * w_p[None, :]) @ Rf.T
                    Hp_cache[hp_key] = Hp
                hm_key = (l_t, ng)
                Hm = Hm_cache.get(hm_key)
                if Hm is None:
                    Rg = R_dict[l_t][:ng]
                    Hm = (Rg * w_m[None, :]) @ Rg.T
                    Hm_cache[hm_key] = Hm
                H = np.empty((nf + ng, nf + ng))
                H[:nf, :nf] = Hp
                H[nf:, nf:] = Hm
                H[nf:, :nf] = K
                H[:nf, nf:] = K.T
                evals, evecs = eigh(H, check_finite=False, driver="evd")
                pos_idx = np.where(evals > 0.0)[0]
                for idx in pos_idx[:10]:
                    levels.append((evals[idx], kappa, l, l_t, deg, evecs[:nf, idx], evecs[nf:, idx]))
            levels.sort(key=lambda x: x[0])
            eps_arr = np.array([x[0] for x in levels])
            deg_arr = np.array([x[4] for x in levels], dtype=float)
            occ_arr, Delta, _, E_pair = solve_bcs_gap(eps_arr, deg_arr, N_target, G_sp if pairing else 0.0, pair_window=pair_window)
            occ_raw = []
            rho_v_sp = np.zeros(Nr)
            rho_s_sp = np.zeros(Nr)
            for i, (eps, kappa, l, l_t, deg, cf, cg) in enumerate(levels):
                occ = occ_arr[i]
                if occ <= 1e-12:
                    continue
                f = cf @ R_dict[l][:len(cf)]
                g = cg @ R_dict[l_t][:len(cg)]
                norm = np.sqrt(np.sum((f * f + g * g) * r * r * w))
                f /= norm; g /= norm
                rho_v_sp += occ * (f * f + g * g) / (4.0 * np.pi)
                rho_s_sp += occ * (f * f - g * g) / (4.0 * np.pi)
                occ_raw.append((eps, kappa, l, l_t, deg, occ, cf, cg, norm, f, g))
            return rho_v_sp, rho_s_sp, occ_raw, Delta, E_pair

        rho_p, rho_sp, p_raw, Delta_p, E_pair_p = solve_species(V_p, Z, G_p)
        rho_n, rho_sn, n_raw, Delta_n, E_pair_n = solve_species(V_n, N_neut, G_n)

        rho_B_new = rho_p + rho_n
        rho_s_new = rho_sp + rho_sn
        rho_I_new = rho_p - rho_n

        if p["kind"] == "DD":
            gs_n, gw_n, gr_n, _, _, _ = couplings_dd(rho_B_new, p)
            sig_new = solve_helmholtz_fd(r, -gs_n * rho_s_new, p["m_s"])
            ome_new = solve_helmholtz_fd(r, +gw_n * rho_B_new, p["m_w"])
            rho_f_new = solve_helmholtz_fd(r, +gr_n * rho_I_new, p["m_r"])
        else:
            g_r_fsu2 = (2.0 * p["g_r"]) ** 2
            src_s = -p["g_s"] * rho_s_new - p["g2"] * sig * sig - p["g3"] * sig**3
            src_w = (p["g_w"] * rho_B_new
                     - (p["zeta"] / 6.0) * (p["g_w"] ** 4) * ome**3
                     - 2.0 * p["Lam_v"] * g_r_fsu2 * (p["g_w"] ** 2) * (rho_f**2) * ome)
            src_r = (p["g_r"] * rho_I_new
                     - 2.0 * p["Lam_v"] * g_r_fsu2 * (p["g_w"] ** 2) * (ome**2) * rho_f)
            sig_new = solve_helmholtz_fd(r, src_s, p["m_s"])
            ome_new = solve_helmholtz_fd(r, src_w, p["m_w"])
            rho_f_new = solve_helmholtz_fd(r, src_r, p["m_r"]) if p["g_r"] > 0 else np.zeros(Nr)

        if coulomb:
            integ_in = 4.0 * np.pi * r * r * rho_p
            q_in = np.zeros(Nr)
            q_in[0] = 0.5 * h * integ_in[0]
            q_in[1:] = q_in[0] + np.cumsum(0.5 * h * (integ_in[:-1] + integ_in[1:]))
            integ_out = 4.0 * np.pi * r * rho_p
            q_out = np.zeros(Nr)
            q_out[:-1] = np.cumsum(0.5 * h * (integ_out[:-1] + integ_out[1:])[::-1])[::-1]
            phi_c_new = ALPHA_EM * (q_in / r + q_out)
        else:
            phi_c_new = np.zeros(Nr)

        diff = (np.max(np.abs(sig_new - sig)) + np.max(np.abs(ome_new - ome))
                + np.max(np.abs(rho_f_new - rho_f)) + np.max(np.abs(phi_c_new - phi_c))
                + np.max(np.abs(rho_B_new - rho_B)))
        if diff < tol:
            sig, ome, rho_f, phi_c = sig_new, ome_new, rho_f_new, phi_c_new
            rho_B, rho_s, rho_I = rho_B_new, rho_s_new, rho_I_new
            break

        xk = np.concatenate([sig, ome, rho_f, phi_c, rho_B, rho_s, rho_I])
        gk = np.concatenate([sig_new, ome_new, rho_f_new, phi_c_new, rho_B_new, rho_s_new, rho_I_new])
        fk = gk - xk
        hist_x.append(xk); hist_f.append(fk)
        if len(hist_x) > 6:
            hist_x.pop(0); hist_f.pop(0)

        mix = 0.30 if it < 3 else 0.42
        x_next = xk + mix * fk
        if it >= 3 and len(hist_x) >= 3:
            m_h = len(hist_x) - 1
            dF = np.column_stack([hist_f[-1] - hist_f[j] for j in range(m_h)])
            dX = np.column_stack([hist_x[-1] - hist_x[j] for j in range(m_h)])
            try:
                gam, *_ = np.linalg.lstsq(dF, fk, rcond=1e-10)
                if np.all(np.isfinite(gam)) and np.sum(np.abs(gam)) < 8.0:
                    x_try = (xk - dX @ gam) + mix * (fk - dF @ gam)
                    if np.min(x_try[4*Nr:5*Nr]) > -1e-4:
                        x_next = x_try
                        x_next[4*Nr:5*Nr] = np.maximum(x_next[4*Nr:5*Nr], 0.0)
            except np.linalg.LinAlgError:
                pass

        sig, ome, rho_f, phi_c, rho_B, rho_s, rho_I = np.split(x_next, 7)

    p_levels = [
        (eps, kappa, l, deg, occ, f, g, (cf @ dR_dict[l][:len(cf)]) / norm, (cg @ dR_dict[l_t][:len(cg)]) / norm)
        for eps, kappa, l, l_t, deg, occ, cf, cg, norm, f, g in p_raw
    ]
    n_levels = [
        (eps, kappa, l, deg, occ, f, g, (cf @ dR_dict[l][:len(cf)]) / norm, (cg @ dR_dict[l_t][:len(cg)]) / norm)
        for eps, kappa, l, l_t, deg, occ, cf, cg, norm, f, g in n_raw
    ]

    dsig = deriv_fd4(sig, h)
    dome = deriv_fd4(ome, h)
    drho_f = deriv_fd4(rho_f, h)

    if p["kind"] == "DD":
        gs, gw, gr, dgs, dgw, dgr = couplings_dd(rho_B, p)
        SigR = HBARC * (dgs * sig * rho_s + dgw * ome * rho_B + dgr * rho_f * rho_I)
        W_sig = 0.5 * (p["m_s"] / HBARC) ** 2 * sig * sig
        U_vec = 0.5 * (p["m_w"] / HBARC) ** 2 * ome * ome + 0.5 * (p["m_r"] / HBARC) ** 2 * rho_f * rho_f
        T00_Vpot = U_vec
    else:
        gs, gw, gr = p["g_s"], p["g_w"], p["g_r"]
        SigR = np.zeros(Nr)
        W_sig = 0.5 * (p["m_s"] / HBARC)**2 * sig**2 + (p["g2"] / 3.0) * sig**3 + (p["g3"] / 4.0) * sig**4
        g_r_fsu2 = (2.0 * gr) ** 2
        U_w4 = (p["zeta"] / 24.0) * (gw**4) * (ome**4)
        U_wr = p["Lam_v"] * g_r_fsu2 * (gw**2) * (rho_f**2) * (ome**2)
        U_vec = 0.5 * (p["m_w"] / HBARC)**2 * ome**2 + 0.5 * (p["m_r"] / HBARC)**2 * rho_f**2 + U_w4 + U_wr
        T00_Vpot = 0.5 * (p["m_w"] / HBARC)**2 * ome**2 + 0.5 * (p["m_r"] / HBARC)**2 * rho_f**2 + 3.0 * (U_w4 + U_wr)

    integ_p = 4.0 * np.pi * r * r * rho_p
    Q_p = np.zeros(Nr)
    Q_p[0] = 0.5 * h * integ_p[0]
    Q_p[1:] = Q_p[0] + np.cumsum(0.5 * h * (integ_p[:-1] + integ_p[1:]))

    T00_nuc = np.zeros(Nr)
    p3_nuc = np.zeros(Nr)
    s_nuc_p = np.zeros(Nr)
    s_nuc_n = np.zeros(Nr)
    for is_p, levels in [(True, p_levels), (False, n_levels)]:
        for eps, kappa, l, deg, occ, f, g, df, dg in levels:
            T00_nuc += occ * eps * (f * f + g * g) / (4.0 * np.pi)
            wron = f * dg - df * g
            p3_nuc += occ * HBARC * (wron - 2.0 * kappa * f * g / r) / (4.0 * np.pi)
            s_term = occ * HBARC * (wron + kappa * f * g / r) / (4.0 * np.pi)
            if is_p:
                s_nuc_p += s_term
            else:
                s_nuc_n += s_term
    s_nuc = s_nuc_p + s_nuc_n

    T00_mat = (T00_nuc
               + HBARC * (0.5 * dsig**2 + W_sig + 0.5 * dome**2 + 0.5 * drho_f**2 + T00_Vpot - gw * ome * rho_B - gr * rho_f * rho_I)
               - SigR * rho_B)
    if coulomb:
        T00_coul = HBARC * (ALPHA_EM * Q_p**2 / (8.0 * np.pi * r**4) - phi_c * rho_p)
        E_coul_tail = 0.5 * HBARC * ALPHA_EM * (Z**2) / r[-1]
        E_coul_exact = 0.5 * HBARC * np.sum(w3 * phi_c * rho_p)
        p_coul = HBARC * ALPHA_EM * Q_p**2 / (24.0 * np.pi * r**4)
        s_coul = -HBARC * ALPHA_EM * Q_p**2 / (4.0 * np.pi * r**4)
    else:
        T00_coul = p_coul = s_coul = np.zeros(Nr)
        E_coul_tail = E_coul_exact = 0.0

    T00 = T00_mat + T00_coul
    M_tot = np.sum(w3 * T00) + E_coul_tail
    p3_mes = HBARC * (0.5 * dome**2 + 0.5 * drho_f**2 - 0.5 * dsig**2 + 3.0 * U_vec - 3.0 * W_sig)
    p_mat = (p3_nuc + p3_mes + 3.0 * SigR * rho_B) / 3.0
    s_mes = HBARC * (dsig**2 - dome**2 - drho_f**2)
    s_mat = s_nuc + s_mes
    p_tot = p_mat + p_coul
    s_tot = s_mat + s_coul

    r2_p = np.sum(w3 * r * r * rho_p) / Z
    r2_n = np.sum(w3 * r * r * rho_n) / N_neut
    r_em = np.sqrt(r2_p + 0.8**2)
    r_B = np.sqrt(np.sum(w3 * r * r * rho_B) / A)
    r_m = np.sqrt(np.sum(w3 * r * r * T00) / M_tot) if not coulomb else np.nan

    Dp_mat = (M_tot / HBARC**2) * np.sum(w3 * r**2 * p_mat)
    Ds_mat = -(4.0 * M_tot / (15.0 * HBARC**2)) * np.sum(w3 * r**2 * s_mat)
    D_s_p = -(4.0 * M_tot / (15.0 * HBARC**2)) * np.sum(w3 * r**2 * s_nuc_p)
    D_s_n = -(4.0 * M_tot / (15.0 * HBARC**2)) * np.sum(w3 * r**2 * s_nuc_n)
    D_s_mes = -(4.0 * M_tot / (15.0 * HBARC**2)) * np.sum(w3 * r**2 * s_mes)
    D_reg = (4.0 * M_tot / (9.0 * HBARC**2)) * np.sum(w3 * r**2 * (6.0 * p_tot + s_tot))
    I_Q = np.sum(w * (Z**2 - Q_p**2)) if coulomb else 0.0
    D_fin = Ds_mat - (4.0 * M_tot * ALPHA_EM / (15.0 * HBARC)) * I_Q
    BE_per_A = (M_tot + E_pair_p + E_pair_n - A * M_nuc) / A
    von_laue_mat = np.sum(w3 * p_mat)

    return dict(
        edf=edf_name, Z=Z, N=N_neut, A=A, it=it, diff=diff, M=M_tot, BE_per_A=BE_per_A,
        r_em=r_em, r_p=np.sqrt(r2_p), r_n=np.sqrt(r2_n), r_skin=np.sqrt(r2_n) - np.sqrt(r2_p),
        r_B=r_B, r_m=r_m, Dp_mat=Dp_mat, Ds_mat=Ds_mat, D_s_p=D_s_p, D_s_n=D_s_n, D_s_mes=D_s_mes,
        D_reg=D_reg, D_fin=D_fin, I_Q=I_Q, E_coul=E_coul_exact, von_laue_mat=von_laue_mat,
        Delta_p=Delta_p, Delta_n=Delta_n, r=r, w=w, w3=w3, rho_p=rho_p, rho_B=rho_B, rho_s=rho_s,
        rho_I=rho_I, Q_p=Q_p, p_mat=p_mat, s_mat=s_mat, s_nuc=s_nuc, s_mes=s_mes,
        sig=sig, ome=ome, rho_f=rho_f, phi_c=phi_c, Mstar=Mstar, V_p=V_p, V_n=V_n,
        p_levels=p_levels, n_levels=n_levels, SigR=SigR,
    )

def decompose_by_nosc(res, levels):
    """Group occupied single-particle orbital contributions to D_s by N_osc = 2*n_r + l."""
    r, w3, M = res["r"], res["w3"], res["M"]
    nr_count = {}
    by_nosc = {}
    orbs = []
    for eps, kap, l, deg, occ, f, g, df, dg in levels:
        nr = nr_count.get(kap, 0)
        nr_count[kap] = nr + 1
        Nosc = 2 * nr + l
        s_o = occ * HBARC * (f * dg - df * g + kap * f * g / r) / (4.0 * np.pi)
        D_o = -(4.0 * M / (15.0 * HBARC**2)) * np.sum(w3 * r**2 * s_o)
        S_ho = 0.5 * Nosc * (Nosc + 3) - l * (l + 1) + 1.25 * (kap + 1)
        l_ch = "spdfghijkl"[l]
        j2 = 2 * l + 1 if kap < 0 else 2 * l - 1
        lbl = f"{nr}{l_ch}{j2}/2"
        orbs.append((lbl, Nosc, nr, l, kap, deg, occ, eps, D_o, -occ * S_ho))
        if Nosc not in by_nosc:
            by_nosc[Nosc] = [0.0, 0.0, 0.0]
        by_nosc[Nosc][0] += occ
        by_nosc[Nosc][1] += D_o
        by_nosc[Nosc][2] += -occ * S_ho
    return orbs, by_nosc

def compute_D_of_t(res, q_GeV_arr, include_coulomb=False):
    r, w, w3 = res["r"], res["w"], res["w3"]
    M_MeV, Z = res["M"], res["Z"]
    q_fm = np.asarray(q_GeV_arr, dtype=float) * 1000.0 / HBARC
    D_mat = np.zeros_like(q_fm)
    D_coul = np.zeros_like(q_fm)
    for i, q in enumerate(q_fm):
        if q < 1e-8:
            D_mat[i] = res["Ds_mat"]
            D_coul[i] = np.inf if include_coulomb else 0.0
        else:
            j2 = spherical_jn(2, q * r)
            D_mat[i] = -(4.0 * M_MeV / (HBARC**2 * q**2)) * np.sum(w3 * j2 * res["s_mat"])
            if include_coulomb:
                D_ir = (np.pi * M_MeV * (Z**2) * ALPHA_EM) / (4.0 * q * HBARC)
                D_rem = (4.0 * M_MeV * ALPHA_EM / (HBARC * q**2)) * np.sum(w * (j2 / r**2) * (res["Q_p"]**2 - Z**2))
                D_coul[i] = D_ir + D_rem
    return D_mat, D_coul

def shoot_dirac_rk4(r, Mstar, Vpot, kappa, eps_guess):
    """Independent 4th-order Runge-Kutta coordinate-space shooting verification."""
    h = r[1] - r[0]
    Nr = len(r)
    idx_surf = np.where((Mstar + Vpot) > eps_guess)[0]
    i_match = max(20, min(Nr - 40, int(idx_surf[0]) - 15)) if len(idx_surf) > 0 else Nr // 6

    def integrate(eps):
        F_out = np.zeros(i_match + 1)
        G_out = np.zeros(i_match + 1)
        a0 = (eps + Mstar[0] - Vpot[0]) / HBARC
        b0 = (eps - Mstar[0] - Vpot[0]) / HBARC
        r0 = r[0]
        if kappa < 0:
            l = -kappa - 1
            F_out[0] = r0 ** (l + 1)
            G_out[0] = b0 / (2 * l + 3) * (r0 ** (l + 2))
        else:
            l = kappa
            G_out[0] = r0 ** l
            F_out[0] = -a0 / (2 * l + 1) * (r0 ** (l + 1))
        for i in range(i_match):
            ri = r[i]; rm = ri + 0.5 * h; rn = r[i + 1]
            ai = (eps + Mstar[i] - Vpot[i]) / HBARC; bi = (eps - Mstar[i] - Vpot[i]) / HBARC
            an = (eps + Mstar[i+1] - Vpot[i+1]) / HBARC; bn = (eps - Mstar[i+1] - Vpot[i+1]) / HBARC
            am = 0.5 * (ai + an); bm = 0.5 * (bi + bn)
            f0, g0 = F_out[i], G_out[i]
            k1f = -(kappa / ri) * f0 - ai * g0; k1g = (kappa / ri) * g0 + bi * f0
            f1 = f0 + 0.5*h*k1f; g1 = g0 + 0.5*h*k1g
            k2f = -(kappa / rm) * f1 - am * g1; k2g = (kappa / rm) * g1 + bm * f1
            f2 = f0 + 0.5*h*k2f; g2 = g0 + 0.5*h*k2g
            k3f = -(kappa / rm) * f2 - am * g2; k3g = (kappa / rm) * g2 + bm * f2
            f3 = f0 + h*k3f; g3 = g0 + h*k3g
            k4f = -(kappa / rn) * f3 - an * g3; k4g = (kappa / rn) * g3 + bn * f3
            F_out[i+1] = f0 + (h/6.0)*(k1f + 2*k2f + 2*k3f + k4f)
            G_out[i+1] = g0 + (h/6.0)*(k1g + 2*k2g + 2*k3g + k4g)

        F_in = np.zeros(Nr - i_match)
        G_in = np.zeros(Nr - i_match)
        ae = (eps + Mstar[-1] - Vpot[-1]) / HBARC; be = (eps - Mstar[-1] - Vpot[-1]) / HBARC
        lam = np.sqrt(max(1e-12, -ae * be))
        F_in[-1] = 1.0
        G_in[-1] = (lam - kappa / r[-1]) / ae
        for j in range(Nr - 1, i_match, -1):
            idx = j - i_match
            ri = r[j]; rm = ri - 0.5*h; rn = r[j-1]
            ai = (eps + Mstar[j] - Vpot[j]) / HBARC; bi = (eps - Mstar[j] - Vpot[j]) / HBARC
            an = (eps + Mstar[j-1] - Vpot[j-1]) / HBARC; bn = (eps - Mstar[j-1] - Vpot[j-1]) / HBARC
            am = 0.5 * (ai + an); bm = 0.5 * (bi + bn)
            hs = -h
            f0, g0 = F_in[idx], G_in[idx]
            k1f = -(kappa / ri) * f0 - ai * g0; k1g = (kappa / ri) * g0 + bi * f0
            f1 = f0 + 0.5*hs*k1f; g1 = g0 + 0.5*hs*k1g
            k2f = -(kappa / rm) * f1 - am * g1; k2g = (kappa / rm) * g1 + bm * f1
            f2 = f0 + 0.5*hs*k2f; g2 = g0 + 0.5*hs*k2g
            k3f = -(kappa / rm) * f2 - am * g2; k3g = (kappa / rm) * g2 + bm * f2
            f3 = f0 + hs*k3f; g3 = g0 + hs*k3g
            k4f = -(kappa / rn) * f3 - an * g3; k4g = (kappa / rn) * g3 + bn * f3
            F_in[idx-1] = f0 + (hs/6.0)*(k1f + 2*k2f + 2*k3f + k4f)
            G_in[idx-1] = g0 + (hs/6.0)*(k1g + 2*k2g + 2*k3g + k4g)
        return F_out[-1] * G_in[0] - G_out[-1] * F_in[0], F_out, G_out, F_in, G_in

    eps_ex = brentq(lambda e: integrate(e)[0], eps_guess - 0.25, eps_guess + 0.25, xtol=1e-11, rtol=1e-11)
    _, F_out, G_out, F_in, G_in = integrate(eps_ex)
    sc = F_out[-1] / F_in[0]
    F = np.concatenate([F_out, sc * F_in[1:]])
    G = np.concatenate([G_out, sc * G_in[1:]])
    w = np.zeros(Nr); w[0::2] = 4*h/3; w[1::2] = 2*h/3; w[-1] = h/3
    norm = np.sqrt(np.sum(w * (F*F + G*G)))
    F /= norm; G /= norm
    dF = -(kappa / r) * F - ((eps_ex + Mstar - Vpot) / HBARC) * G
    dG = +(kappa / r) * G + ((eps_ex - Mstar - Vpot) / HBARC) * F
    return eps_ex, F, G, dF, dG

# ==============================================================================
# VECTORIZED LEADING-ORDER SPIN-0 COHERENT NUCLEAR DVCS + POISSON FISHER ENGINE
# ==============================================================================
_MNK_CACHE = {}

def compute_Mnk(n_even_arr, k_odd_arr):
    key = (int(n_even_arr[-1]), tuple(int(k) for k in k_odd_arr))
    if key in _MNK_CACHE:
        return _MNK_CACHE[key]
    z, wz = np.polynomial.legendre.leggauss(256)
    M = np.zeros((len(n_even_arr), len(k_odd_arr)))
    for j, k in enumerate(k_odd_arr):
        wt = wz * (1.0 - z * z) * eval_gegenbauer(k, 1.5, z)
        for i, n in enumerate(n_even_arr):
            if k < n:
                M[i, j] = np.sum(wt * (z ** (n - 1)))
    _MNK_CACHE[key] = M
    return M

def build_Sk(t_abs_arr, R_A_fm, n_max=180):
    n_even = np.arange(2, n_max + 1, 2)
    M = compute_Mnk(n_even, np.array([1, 3, 5]))
    x = np.sqrt(np.asarray(t_abs_arr, dtype=float)) * (1000.0 / HBARC) * R_A_fm
    F_n = np.ones((len(n_even), len(x)))
    nz = x >= 1e-6
    if np.any(nz):
        x_nz = x[nz]
        log_x = np.log(x_nz)
        x2 = x_nz * x_nz
        for i, n in enumerate(n_even):
            jn = spherical_jn(n, x_nz)
            big = np.abs(jn) > 1e-300
            out = 1.0 - x2 / (4.0*n + 6.0) + (x2 * x2) / (2.0*(4.0*n + 6.0)*(4.0*n + 10.0))
            if np.any(big):
                log_df = (n + 1) * np.log(2.0) + gammaln(n + 1.5) - 0.5 * np.log(np.pi)
                out[big] = np.sign(jn[big]) * np.exp(log_df - n * log_x[big] + np.log(np.abs(jn[big])))
            F_n[i, nz] = out
    return M.T @ F_n

def ws_form_factor(t_abs_arr, c=6.624, a=0.549):
    r = np.linspace(1e-4, 20.0, 1500)
    dr = r[1] - r[0]
    rho = 1.0 / (1.0 + np.exp((r - c) / a))
    norm = np.sum(r * r * rho) * dr
    q_fm = np.sqrt(np.asarray(t_abs_arr)) * 1000.0 / HBARC
    return np.array([np.sum(r * r * rho * spherical_jn(0, q * r)) * dr / norm for q in q_fm])

def spin0_dvcs_coeffs_vec(Q2, y, t_abs, phi_c, s_N, A, Z, M_A, F_A):
    """
    Vectorized leading-order spin-0 Kirchner & Muller (hep-ph/0302007, Sec. 2)
    coefficients (bh, dv_unit, it_unit) of shape (len(phi_c), len(t_abs)) such that
      d^4 sigma / (dQ^2 dy d|t| dphi) = bh + dv_unit * |H_A|^2 + it_unit * Re(H_A)  [nb / GeV^4].
    """
    M_N = 0.939
    sA_m = A * (s_N - M_N**2)
    x_A = Q2 / (y * sA_m)
    out_z = np.zeros((len(phi_c), len(t_abs)))
    if x_A <= 0.0 or x_A >= 1.0:
        return out_z, out_z, out_z
    eps = 2.0 * x_A * M_A / np.sqrt(Q2)
    eps2 = eps * eps
    sq = np.sqrt(1.0 + eps2)
    t_min_abs = Q2 * (2.0 * (1.0 - x_A) * (1.0 - sq) + eps2) / (4.0 * x_A * (1.0 - x_A) + eps2)
    t = -t_abs[None, :]
    t_min = -t_min_abs
    K2 = (-t / Q2) * (1.0 - x_A) * (1.0 - y - 0.25 * y * y * eps2) * (1.0 - t_min / t) * (
        sq + (4.0 * x_A * (1.0 - x_A) + eps2) / (4.0 * (1.0 - x_A)) * (t - t_min) / Q2
    )
    valid = (t_abs[None, :] > t_min_abs) & (K2 > 0.0)
    K = np.sqrt(np.maximum(K2, 0.0))
    J_kin = (1.0 - y - 0.5 * y * eps2) * (1.0 + t / Q2) - (1.0 - x_A) * (2.0 - y) * (t / Q2)
    cphi = np.cos(phi_c)[:, None]
    P1 = -(J_kin + 2.0 * K * cphi) / (y * (1.0 + eps2))
    P2 = 1.0 + t / Q2 - P1

    FA = F_A[None, :]
    qJ = (Q2 / x_A + 0.5 * (t - Q2)) * FA
    kD = 0.5 * (t - Q2 * P2)
    kJ = (Q2 / (x_A * y) + kD) * FA
    J2 = (4.0 * M_A**2 - t) * (FA**2)
    denom = P1 * P2 * (Q2**2) * t
    T_BH2 = (-8.0 / denom) * (
        2.0 * qJ * kJ - qJ**2 - 2.0 * kJ**2
        - ((Q2 - t + 2.0 * kD)**2 + 4.0 * kD**2) / (4.0 * t) * J2
    )
    xi = x_A / (2.0 - x_A)
    qV_u = Q2 / x_A + 0.5 * (t - Q2)
    T_DVCS_u = 8.0 * (2.0 - 2.0 * y + y * y) / (y * y) * (xi**2 / Q2**3) * (qV_u**2)
    bracket = (kJ - qJ / y) + 2.0 * (kD + Q2 / (2.0 * y)) * (qJ / Q2)
    T_Int_u = 2.0 * ((2.0 - 2.0 * y + y * y) / (y * y * P1 * P2)) * (4.0 * xi / (t * Q2**2)) * bracket * qV_u

    pref = (2.0 * np.pi) * (ALPHA_EM**3 * x_A * y) / (16.0 * np.pi**2 * Q2 * sq) * (x_A / Q2) * GEV2_TO_NB
    bh = np.where(valid, pref * T_BH2, 0.0)
    dv = np.where(valid, pref * T_DVCS_u, 0.0)
    it = np.where(valid, pref * T_Int_u, 0.0)
    return bh, dv, it

def nucleon_cff_model(xi_N, Q2, norm_scale=1.55):
    evo = (np.log(Q2 / 0.09) / np.log(4.0 / 0.09)) ** 0.35
    alpha_eff = 0.18 + 0.04 * np.log(Q2 / 4.0)
    im_H = norm_scale * np.pi * 0.25 * (xi_N ** (-(1.0 + alpha_eff))) * ((1.0 - xi_N) ** 3) * evo
    re_H = -np.tan(0.5 * np.pi * alpha_eff) * im_H - 2.22
    return re_H + 1j * im_H

def safe_invert_fisher(F_mat):
    diag = np.diag(F_mat)
    active = diag > 1e-30
    F_act = F_mat[np.ix_(active, active)]
    s = np.sqrt(np.diag(F_act))
    F_norm = F_act / np.outer(s, s)
    evals, evecs = np.linalg.eigh(F_norm)
    inv_evals = np.where(evals > 1e-10, 1.0 / evals, 0.0)
    C_act = ((evecs * inv_evals[None, :]) @ evecs.T) / np.outer(s, s)
    cov = np.zeros_like(F_mat)
    cov[np.ix_(active, active)] = C_act
    return cov

def dvcs_fisher(
    A, Z, M_A, f_bulk_fn, S_basis_fn, alpha_truth,
    E_e=5.0, E_N=41.0, L_per_A_fb=10.0, eff=0.7,
    sigma_t=0.005, t_max=0.1205, n_t_bins=60,
    n_Q2=6, n_y=4, n_phi=18, fit_k_indices=(0, 1, 2),
):
    s_N = 4.0 * E_e * E_N + 0.939**2
    L_eff_nb = eff * (L_per_A_fb * 1e6 / A)
    Q2_edges = np.geomspace(2.0, 16.0, n_Q2 + 1)
    y_edges = np.geomspace(0.05, 0.20, n_y + 1)
    dphi = 2.0 * np.pi / n_phi
    phi_c = (np.arange(n_phi) + 0.5) * dphi
    t_rec_edges = np.linspace(0.0005, t_max, n_t_bins + 1)
    dt_rec = t_rec_edges[1] - t_rec_edges[0]
    t_rec_c = 0.5 * (t_rec_edges[:-1] + t_rec_edges[1:])
    t_fine = np.linspace(0.0005, t_max + 4.0 * sigma_t, 260)
    dt_f = t_fine[1] - t_fine[0]
    K_smear = np.exp(-0.5 * ((t_rec_c[:, None] - t_fine[None, :]) / sigma_t) ** 2) / (np.sqrt(2.0 * np.pi) * sigma_t) * dt_f

    f_bulk_f = f_bulk_fn(t_fine)
    S_all = S_basis_fn(t_fine)
    D_surf_f = alpha_truth @ S_all[:len(alpha_truth)]
    F_A_f = Z * f_bulk_f

    n_surf = len(fit_k_indices)
    n_par = 18 + n_surf
    F_mat = np.zeros((n_par, n_par))
    F_bb = np.zeros((18, 18))
    v_b = np.zeros(18)
    chi2_quad = 0.0
    total_counts = 0.0
    u_min, u_max = np.log(2.0 / 0.20), np.log(16.0 / 0.05)

    for iQ in range(n_Q2):
        Q2 = np.sqrt(Q2_edges[iQ] * Q2_edges[iQ + 1])
        dQ2 = Q2_edges[iQ + 1] - Q2_edges[iQ]
        v_p = 2.0 * (np.log(Q2 / 2.0) / np.log(8.0)) - 1.0
        for iy in range(n_y):
            y = np.sqrt(y_edges[iy] * y_edges[iy + 1])
            dy = y_edges[iy + 1] - y_edges[iy]
            if E_e * (1.0 - y) + Q2 / (4.0 * E_e) < 1.0:
                continue
            x_B = Q2 / (y * (s_N - 0.939**2))
            if x_B <= 0.0 or x_B >= 0.8:
                continue
            u_p = 2.0 * (np.log(Q2 / y) - u_min) / (u_max - u_min) - 1.0
            phi_leg = np.array([legval(u_p, np.eye(6)[j]) for j in range(6)]
                               + [v_p * legval(u_p, np.eye(3)[j]) for j in range(3)])
            xi_N = x_B / (2.0 - x_B)
            H_N = nucleon_cff_model(xi_N, Q2)
            H_b = (A**2) * f_bulk_f * H_N
            H_t = H_b + D_surf_f
            ReH, ImH = np.real(H_t)[None, :], np.imag(H_t)[None, :]
            ReHb, ImHb = np.real(H_b)[None, :], np.imag(H_b)[None, :]

            bh, dv_u, it_u = spin0_dvcs_coeffs_vec(Q2, y, t_fine, phi_c, s_N, A, Z, M_A, F_A_f)
            vt = bh + dv_u * (ReH**2 + ImH**2) + it_u * ReH
            va = bh + dv_u * (ReHb**2 + ImHb**2) + it_u * ReHb
            pos = vt > 0.0
            ds_t = np.where(pos, vt, 0.0)
            ds_a = np.where(va > 0.0, va, 0.0)
            dRe_t = np.where(pos, 2.0 * dv_u * ReH + it_u, 0.0)
            dIm_t = np.where(pos, 2.0 * dv_u * ImH, 0.0)

            wt = dQ2 * dy * dphi * dt_rec * L_eff_nb
            mu_t = (ds_t @ K_smear.T) * wt
            mu_a = (ds_a @ K_smear.T) * wt
            total_counts += float(np.sum(mu_t))

            dRe_fb = ((dRe_t * f_bulk_f[None, :]) @ K_smear.T) * wt
            dIm_fb = ((dIm_t * f_bulk_f[None, :]) @ K_smear.T) * wt
            J_bin = np.empty((n_par, n_phi, n_t_bins))
            for m in range(9):
                J_bin[m] = phi_leg[m] * dRe_fb
                J_bin[9 + m] = phi_leg[m] * dIm_fb
            for idx_k, k_idx in enumerate(fit_k_indices):
                J_bin[18 + idx_k] = ((dRe_t * S_all[k_idx][None, :]) @ K_smear.T) * wt

            inv_mu = np.where(mu_t > 1e-6, 1.0 / np.maximum(mu_t, 1e-6), 0.0)
            J_flat = J_bin.reshape(n_par, -1)
            w_flat = inv_mu.reshape(-1)
            F_mat += (J_flat * w_flat[None, :]) @ J_flat.T
            dm_flat = (mu_t - mu_a).reshape(-1)
            Jb = J_flat[:18]
            F_bb += (Jb * w_flat[None, :]) @ Jb.T
            v_b += (Jb * w_flat[None, :]) @ dm_flat
            chi2_quad += float(np.sum(w_flat * dm_flat * dm_flat))

    cov = safe_invert_fisher(F_mat)
    cov_surf = cov[18:, 18:]
    sig_alpha = np.sqrt(np.maximum(np.diag(cov_surf), 0.0))
    cov_bb = safe_invert_fisher(F_bb)
    dchi2_prof = max(0.0, chi2_quad - float(v_b @ cov_bb @ v_b))
    return dict(sig_alpha=sig_alpha, snr_prof=np.sqrt(dchi2_prof), total_counts=total_counts)

def fit_power_law(A_arr, D_arr):
    x = np.log(np.asarray(A_arr, dtype=float))
    y = np.log(np.abs(np.asarray(D_arr, dtype=float)))
    b, logc = np.polyfit(x, y, 1)
    return float(b), float(np.exp(logc)), float(np.std(y - (b * x + logc)))

# ==============================================================================
# PARALLEL WORKER FUNCTIONS (top-level for clean ProcessPoolExecutor dispatch)
# ==============================================================================
def _w_solve_rmf(kwargs):
    return solve_rmf(**kwargs)

def _w_rk4_check(res):
    r, w3 = res["r"], res["w3"]
    s_nuc_rk = np.zeros_like(r)
    max_deps = 0.0
    for Vpot, lv in [(res["V_p"], res["p_levels"]), (res["V_n"], res["n_levels"])]:
        for eps, kap, l, deg, occ, *_ in lv:
            eps_rk, F, G, dF, dG = shoot_dirac_rk4(r, res["Mstar"], Vpot, kap, eps)
            max_deps = max(max_deps, abs(eps_rk - eps))
            s_nuc_rk += occ * HBARC * ((F*dG - dF*G)/(r*r) + kap*(F*G)/(r**3)) / (4.0 * np.pi)
    Ds_rk = -(4.0 * res["M"] / (15.0 * HBARC**2)) * np.sum(w3 * r**2 * (s_nuc_rk + res["s_mes"]))
    return max_deps, Ds_rk

def _w_sec3_pair(args):
    name, Z, N, e, pure_ho_exp, is_magic10, init_off = args
    ro = solve_rmf(Z, N, e, Nsh=28, Rmax=24.0, Nr=500, coulomb=False, init_state=init_off)
    rc = solve_rmf(Z, N, e, Nsh=28, Rmax=24.0, Nr=500, coulomb=True, init_state=ro)
    if pure_ho_exp is not None:
        _, by_p = decompose_by_nosc(ro, ro["p_levels"])
        _, by_n = decompose_by_nosc(ro, ro["n_levels"])
        assert max(by_p) == pure_ho_exp[0] and max(by_n) == pure_ho_exp[1], \
            f"Unexpected intruder in pure-HO {name} ({e})"
    if e == "DD-ME2" and is_magic10:
        vL_err = abs(rc["von_laue_mat"] + rc["E_coul"] / 3.0) / (rc["E_coul"] / 3.0)
        thm_virial = -(rc["M"] * ALPHA_EM / (10.0 * HBARC)) * rc["I_Q"]
        vir_err = abs((rc["Dp_mat"] - rc["Ds_mat"]) - thm_virial) / abs(thm_virial)
        reg_err = abs(rc["D_reg"] - rc["D_fin"]) / abs(rc["D_fin"])
        assert vL_err < 3e-3, f"Matter von Laue error on {name}: {vL_err}"
        assert vir_err < 1.5e-2, f"Coulomb virial error on {name}: {vir_err}"
        assert reg_err < 5e-3, f"D_reg == D_fin error on {name}: {reg_err}"
    keep_on = rc if (e == "DD-ME2" or name in ("40Ca", "208Pb")) else None
    keep_off = ro if e == "DD-ME2" else None
    return name, e, ro["Ds_mat"], ro["D_s_mes"], rc["Ds_mat"], rc["D_reg"], keep_off, keep_on

def _w_sec4_chain_single(args):
    cname, Z, Ns, e, coulomb, pairing = args
    st = None
    d_vals, d_mes_c, dn_list, last_orb = [], [], [], []
    for N in Ns:
        A = Z + N
        if pairing:
            r_out = solve_rmf(Z, N, e, Nsh=26, Rmax=24.0, Nr=420, coulomb=coulomb, pairing=True, G_n=18.0/A, G_p=0.0, pair_window=12.0, tol=1e-7, init_state=st)
        else:
            r_out = solve_rmf(Z, N, e, Nsh=26, Rmax=24.0, Nr=420, coulomb=coulomb, pairing=False, tol=1e-7, init_state=st)
        st = r_out
        d_vals.append(r_out["Ds_mat"])
        d_mes_c.append(r_out["D_s_mes"])
        dn_list.append(r_out["Delta_n"])
        lo = r_out["n_levels"][-1]
        l_ch = "spdfghijkl"[lo[2]]; j2 = 2*lo[2]+1 if lo[1] < 0 else 2*lo[2]-1
        last_orb.append(f"{l_ch}{j2}/2")
    return cname, e, coulomb, pairing, (Ns, np.array(d_vals), np.array(d_mes_c), np.array(dn_list), last_orb)

def _rmf_fbulk(res):
    r, w3, rho_p, Z = res["r"], res["w3"], res["rho_p"], res["Z"]
    return lambda t_arr: np.array([np.sum(w3 * spherical_jn(0, (np.sqrt(t)*1000.0/HBARC)*r) * rho_p) / Z for t in t_arr])

def _rmf_Dnorm(res):
    D0 = res["Ds_mat"]
    return lambda t_arr: (compute_D_of_t(res, np.sqrt(t_arr), include_coulomb=False)[0] / D0)[None, :]

def _sharp_j2_norm(R_fm):
    def fn(t_arr):
        x = np.sqrt(t_arr) * (1000.0 / HBARC) * R_fm
        return np.where(x < 1e-6, 1.0, 15.0 * spherical_jn(2, x) / np.maximum(x*x, 1e-12))[None, :]
    return fn

def _w_sec6_cal(args):
    kap, a_gh = args
    S_pb_ws = lambda t_arr: build_Sk(t_arr, 6.624, n_max=180)
    f_pb_ws = lambda t_arr: ws_form_factor(t_arr, c=6.624, a=0.549)
    at = -(25.0 / 18.0) * kap * (208 ** (7.0 / 3.0)) * a_gh
    o = dvcs_fisher(208, 82, 208 * 0.939, f_pb_ws, S_pb_ws, at, E_e=5.0, E_N=41.0, L_per_A_fb=10.0, sigma_t=0.005, t_max=0.1205, n_t_bins=60)
    return kap, at, o

def _w_sec6_pb_extra(args):
    mode, rc_pb, Dem_pb, kap_pb, a_gh = args
    fb = _rmf_fbulk(rc_pb)
    if mode == "rmf_n2":
        o = dvcs_fisher(208, 82, rc_pb["M"]/1000.0, fb, _rmf_Dnorm(rc_pb), np.array([2.0*Dem_pb]),
                        E_e=5.0, E_N=41.0, L_per_A_fb=10.0, sigma_t=0.005, t_max=0.1205, n_t_bins=60, fit_k_indices=(0,))
    elif mode == "sharp_j2":
        o = dvcs_fisher(208, 82, rc_pb["M"]/1000.0, fb, _sharp_j2_norm(6.624), np.array([2.0*Dem_pb]),
                        E_e=5.0, E_N=41.0, L_per_A_fb=10.0, sigma_t=0.005, t_max=0.1205, n_t_bins=60, fit_k_indices=(0,))
    else:
        S_pb_ws = lambda t_arr: build_Sk(t_arr, 6.624, n_max=180)
        o = dvcs_fisher(208, 82, rc_pb["M"]/1000.0, fb, S_pb_ws, -(25.0/18.0)*kap_pb*(208**(7.0/3.0))*a_gh,
                        E_e=5.0, E_N=41.0, L_per_A_fb=10.0, sigma_t=0.005, t_max=0.0405, n_t_bins=20, fit_k_indices=(0,1,2))
    return mode, o

def _w_sec6_iso(args):
    col_idx, name, rc, Dem, Ee, EN, Lfb, sig_t, a_gh = args
    A, Z, M_A = rc["A"], rc["Z"], rc["M"] / 1000.0
    kap = -Dem / ((5.0/9.0) * (A ** (7.0/3.0)))
    tmax = min(0.2405, max(0.1205, 0.1205 * (208.0 / A) ** (2.0 / 3.0)))
    R_ws = np.sqrt(5.0 / 3.0) * rc["r_p"] * (6.624 / 7.050)
    fb = _rmf_fbulk(rc)
    o_n2 = dvcs_fisher(A, Z, M_A, fb, _rmf_Dnorm(rc), np.array([2.0*Dem]),
                       E_e=Ee, E_N=EN, L_per_A_fb=Lfb, sigma_t=sig_t, t_max=tmax, n_t_bins=60, fit_k_indices=(0,))
    o_gh = dvcs_fisher(A, Z, M_A, fb, lambda t_arr, Rl=R_ws: build_Sk(t_arr, Rl, n_max=160),
                       -(25.0/18.0)*kap*(A**(7.0/3.0))*a_gh,
                       E_e=Ee, E_N=EN, L_per_A_fb=Lfb, sigma_t=sig_t, t_max=tmax, n_t_bins=60, fit_k_indices=(0,1,2))
    return col_idx, name, o_n2, o_gh

# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    n_workers = min(12, max(1, os.cpu_count() or 1))
    mp_ctx = mp.get_context("fork") if hasattr(os, "fork") else None
    pool = ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx)
    try:
        _run_suite(pool, t_start)
    finally:
        pool.shutdown(wait=True)

def _run_suite(pool, t_start):
    print("=" * 88)
    print("VERIFICATION SUITE FOR PC-002019 (PC-2019) — REVISED")
    print("=" * 88)

    # --------------------------------------------------------------------------
    # SECTION 1: BENCHMARK REPRODUCTION & CONTINUUM / RK4 VERIFICATION
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] BENCHMARK REPRODUCTION (2605.12023 Tab II, QHD-I GS06 Tab 1, RK4 check)")
    tab2_2605 = [
        ("16O",   8,   8, 2.574,   -90.723,  -8.418),
        ("40Ca", 20,  20, 3.303,  -930.453, -10.408),
        ("68Ni", 28,  40, 3.874, -1903.734, -10.665),
        ("90Zr", 40,  50, 4.170, -4123.965, -11.524),
        ("132Sn",50,  82, 4.739, -4192.501, -11.091),
        ("208Pb",82, 126, 5.459,-25374.209, -11.912),
    ]
    qhdi_specs = [("16O",8,8,-143.8,-189.0), ("40Ca",20,20,-1525.0,-1622.5), ("90Zr",40,50,-8258.0,-11270.2)]
    # Dispatch all Section 1 RMF solves concurrently
    f_n12 = {name: pool.submit(_w_solve_rmf, dict(Z=Z, N_neut=N, edf_name="DD-ME2", Nsh=12, Rmax=24.0, Nr=500, coulomb=False))
             for name, Z, N, *_ in tab2_2605}
    f_n36 = {name: pool.submit(_w_solve_rmf, dict(Z=Z, N_neut=N, edf_name="DD-ME2", Nsh=36, Rmax=24.0, Nr=550, coulomb=False))
             for name, Z, N, *_ in tab2_2605}
    f_ni78_12 = pool.submit(_w_solve_rmf, dict(Z=28, N_neut=50, edf_name="DD-ME2", Nsh=12, Rmax=24.0, Nr=500, coulomb=False))
    f_ni78_36 = pool.submit(_w_solve_rmf, dict(Z=28, N_neut=50, edf_name="DD-ME2", Nsh=36, Rmax=24.0, Nr=550, coulomb=False))
    f_qhdi = {name: pool.submit(_w_solve_rmf, dict(Z=Z, N_neut=N, edf_name="QHD-I", Nsh=28, Rmax=24.0, Nr=500, coulomb=False))
              for name, Z, N, *_ in qhdi_specs}

    print("  1A. DD-ME2 Coulomb OFF: Nsh=12 (DIRHBS default) vs 2605.12023 Tab II vs Continuum Nsh=36:")
    for name, Z, N, rm_pub, D_pub, EA_pub in tab2_2605:
        r12 = f_n12[name].result()
        r36 = f_n36[name].result()
        dp_ds_36 = abs(r36["Dp_mat"] - r36["Ds_mat"]) / abs(r36["Ds_mat"]) * 100.0
        print(f"    {name:>5s}: Pub(D={D_pub:9.2f}, E/A={EA_pub:7.3f}, rm={rm_pub:.3f}) | "
              f"N12(Dp={r12['Dp_mat']:9.2f}, Ds={r12['Ds_mat']:9.2f}, E/A={r12['BE_per_A']:7.3f}, rm={r12['r_m']:.3f}) | "
              f"N36(Dp={r36['Dp_mat']:9.2f}, Ds={r36['Ds_mat']:9.2f}, |Dp-Ds|={dp_ds_36:.3f}%)")
        assert abs(r12["r_m"] - rm_pub) <= 0.002, f"r_m mismatch on {name}"
        assert abs(r12["BE_per_A"] - EA_pub) <= 0.003, f"E/A mismatch on {name}"
        assert dp_ds_36 < 0.10, f"Continuum Dp vs Ds mismatch on {name}: {dp_ds_36}%"
        if name == "208Pb":
            r36_pb = r36
            pb_trunc_err = abs(D_pub - r36["Ds_mat"]) / abs(r36["Ds_mat"]) * 100.0
            print(f"    -> Confirmed 2605.12023 N_F=12 truncation bias on 208Pb: {pb_trunc_err:.2f}% (-25374 vs {r36['Ds_mat']:.1f})")
            assert 4.0 < pb_trunc_err < 6.0
        if name == "40Ca":
            r36_ca = r36
    # Extreme finite-basis artifact in 78Ni (double intruder Z=28, N=50)
    r12_ni78 = f_ni78_12.result()
    r36_ni78 = f_ni78_36.result()
    print(f"     78Ni (Coulomb OFF): N12(Dp={r12_ni78['Dp_mat']:7.1f}, Ds={r12_ni78['Ds_mat']:7.1f}) | "
          f"N36(Dp={r36_ni78['Dp_mat']:7.2f}, Ds={r36_ni78['Ds_mat']:7.2f}, D_mes={r36_ni78['D_s_mes']:.1f}, D_nuc={r36_ni78['D_s_p']+r36_ni78['D_s_n']:+.1f})")
    assert abs(r36_ni78["Ds_mat"]) < 15.0 and abs(r12_ni78["Dp_mat"]) > 40.0

    # Independent RK4 coordinate-space check on 40Ca and 208Pb (in parallel)
    print("  1B. Independent Coordinate-Space RK4 Shooting Cross-Check (40Ca, 208Pb):")
    f_rk4 = {name: pool.submit(_w_rk4_check, res) for name, res in [("40Ca", r36_ca), ("208Pb", r36_pb)]}
    for name, res in [("40Ca", r36_ca), ("208Pb", r36_pb)]:
        max_deps, Ds_rk = f_rk4[name].result()
        rel_diff = abs(Ds_rk - res["Ds_mat"]) / abs(res["Ds_mat"]) * 100.0
        print(f"    {name:>5s}: max|eps_RK4-eps_SHO|={max_deps:.2e} MeV | Ds_SHO36={res['Ds_mat']:9.2f} vs Ds_RK4={Ds_rk:9.2f} ({rel_diff:.4f}%)")
        assert max_deps < 5e-3 and rel_diff < 0.05

    # Walecka QHD-I vs Guzey & Siddikov (hep-ph/0509158 Table 1)
    print("  1C. Walecka QHD-I vs Guzey & Siddikov (hep-ph/0509158 Tab 1, d_A = 5/4 D):")
    for name, Z, N, d_pub, dmes_pub in qhdi_specs:
        rq = f_qhdi[name].result()
        dA = 1.25 * rq["Ds_mat"]; dM = 1.25 * rq["D_s_mes"]
        err = abs(dA - d_pub) / abs(d_pub) * 100.0
        print(f"    {name:>4s}: d_A={dA:8.1f} (GS06: {d_pub:8.1f}, err={err:.2f}%) | d_mes={dM:9.1f} (GS06: {dmes_pub:9.1f})")
        assert err < 0.25

    # --------------------------------------------------------------------------
    # SECTION 2: EXACT 3D HARMONIC-OSCILLATOR ORBITAL SHEAR THEOREM & U(3) SUM RULE
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] EXACT 3D HARMONIC-OSCILLATOR ORBITAL SHEAR LAW & U(3) SHELL SUM RULE")
    r_ho = np.linspace(1e-4, 15.0, 12000)
    dr_ho = r_ho[1] - r_ho[0]
    for Nosc in range(7):
        sum_shell = 0.0
        for l in range(Nosc % 2, Nosc + 1, 2):
            nr = (Nosc - l) // 2
            Nnl = np.exp(0.5 * (np.log(2.0) + gammaln(nr + 1.0) - gammaln(nr + l + 1.5)))
            L = eval_genlaguerre(nr, l + 0.5, r_ho**2)
            dL = -2.0 * r_ho * eval_genlaguerre(nr - 1, l + 1.5, r_ho**2) if nr > 0 else 0.0
            F = Nnl * (r_ho**(l + 1)) * np.exp(-0.5 * r_ho**2) * L
            dF = Nnl * np.exp(-0.5 * r_ho**2) * ((l + 1) * (r_ho**l) * L - (r_ho**(l + 2)) * L + (r_ho**(l + 1)) * dL)
            for kap, deg in ([(-(l + 1), 2*l + 2)] + ([(l, 2*l)] if l > 0 else [])):
                G = -0.5 * (dF + (kap / r_ho) * F)
                dG = np.gradient(G, dr_ho)
                S_num = np.sum(r_ho**2 * (F * dG - dF * G + (kap / r_ho) * F * G)) * dr_ho
                S_thm = 0.5 * Nosc * (Nosc + 3) - l * (l + 1) + 1.25 * (kap + 1)
                assert abs(S_num - S_thm) < 2e-3, f"HO shear mismatch N={Nosc} l={l} kap={kap}: {S_num} vs {S_thm}"
                sum_shell += deg * S_thm
        assert abs(sum_shell) < 1e-12, f"U(3) shell sum nonzero for Nosc={Nosc}: {sum_shell}"
    print("  Verified M* S^HO_{nr,l,j} = N(N+3)/2 - l(l+1) - (5/2)<L.S> and sum_{N_osc} (2j+1) S^HO == 0 for N_osc=0..6!")
    for l, lbl in [(3, "0f7/2"), (4, "0g9/2"), (5, "0h11/2"), (6, "0i13/2")]:
        val = -(2*l + 2) * (0.5*l*(l+3) - l*(l+1) - 1.25*l)
        thm = 0.5 * l * (l + 1) * (2*l + 3)
        assert abs(val - thm) < 1e-12
        print(f"    Intruder {lbl:>6s} (l={l}, kap={-(l+1):+d}, deg={2*l+2:2d}): -deg*M*S = +{thm:.1f}")
    # Verify N_osc=5 orbital breakdown explicitly (explains N=114 -> 126 in Pb!)
    n5_orbs = [
        ("0h11/2", 5, -6, 12), ("0h9/2", 5, +5, 10), ("1f7/2", 3, -4, 8),
        ("1f5/2", 3, +3, 6),   ("2p3/2", 1, -2, 4),  ("2p1/2", 1, +1, 2),
    ]
    n5_w = {lbl: -deg * (0.5*5*8 - l*(l+1) + 1.25*(kap+1)) for lbl, l, kap, deg in n5_orbs}
    assert abs(sum(n5_w.values())) < 1e-12
    assert abs((n5_w["1f5/2"] + n5_w["2p3/2"] + n5_w["2p1/2"]) - (-186.0)) < 1e-12
    print("  Verified N_osc=5 HO weights: " + ", ".join(f"{k}:{v:+.0f}" for k, v in n5_w.items())
          + " (sum=0; top three low-l/spin-down 1f5/2+2p3/2+2p1/2 = -186)")
    # Verify exact radial Dirac shear-pressure identity on 208Pb orbitals
    max_id_err = 0.0
    r_pb = r36_pb["r"]
    for lv in [r36_pb["p_levels"], r36_pb["n_levels"]]:
        for eps, kap, l, deg, occ, f, g, df, dg in lv:
            wron = f * dg - df * g
            p3_a = occ * HBARC * (wron - 2.0 * kap * f * g / r_pb) / (4.0 * np.pi)
            s_a  = occ * HBARC * (wron + kap * f * g / r_pb) / (4.0 * np.pi)
            lhs = 4.0 * np.pi * (r_pb**2) * (s_a - p3_a)
            rhs = occ * 3.0 * kap * HBARC * (r_pb * f) * (r_pb * g) / r_pb
            max_id_err = max(max_id_err, float(np.max(np.abs(lhs - rhs))))
    print(f"  Verified exact radial Dirac identity 4*pi*r^2*(s_a - 3*p_a) = 3*kappa*hbar*c*F_a*G_a/r (max err = {max_id_err:.2e})")
    assert max_id_err < 1e-11

    # --------------------------------------------------------------------------
    # SECTION 3: MULTI-EDF SHELL-CLASS AUDIT, COULOMB THEOREMS & FIT-SET SENSITIVITY
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] 6 MODERN EDFS ACROSS 10 MAGIC + 3 PURE-HO BENCHMARKS, COULOMB THEOREMS & FIT-SET SENSITIVITY")
    edfs_6 = ["DD-ME2", "DD-ME1", "TW99", "NL3", "NL3*", "FSUGold"]
    magic_10 = [
        ("16O",   8,   8), ("40Ca", 20,  20), ("48Ca", 20,  28), ("56Ni", 28,  28), ("68Ni", 28,  40),
        ("78Ni", 28,  50), ("90Zr", 40,  50), ("100Sn",50,  50), ("132Sn",50,  82), ("208Pb",82, 126),
    ]
    extra_ho = [("60Ca", 20, 40), ("80Zr", 40, 40), ("110Zr", 40, 70)]
    all_13 = magic_10 + extra_ho
    A_map = {n: Z + N for n, Z, N in all_13}

    D_off = {e: {} for e in edfs_6}
    D_on  = {e: {} for e in edfs_6}
    D_reg = {e: {} for e in edfs_6}
    D_mes = {e: {} for e in edfs_6}
    ddme2_on_store = {}
    ddme2_off_store = {}
    pb208_on_edfs = {}
    ca40_on_edfs = {}

    # Pure-HO expected max N_osc check
    pure_ho_max = {"16O": (1, 1), "40Ca": (2, 2), "60Ca": (2, 3), "80Zr": (3, 3), "110Zr": (3, 4)}
    magic10_set = {m[0] for m in magic_10}

    # Phase 1: solve DD-ME2 across all 13 nuclei + extra 196Pb/214Pb in parallel
    f_dd = [pool.submit(_w_sec3_pair, (name, Z, N, "DD-ME2", pure_ho_max.get(name), name in magic10_set, None))
            for name, Z, N in all_13]
    f_196pb_off = pool.submit(_w_solve_rmf, dict(Z=82, N_neut=114, edf_name="DD-ME2", Nsh=28, Rmax=24.0, Nr=500, coulomb=False))
    f_214pb_off = pool.submit(_w_solve_rmf, dict(Z=82, N_neut=132, edf_name="DD-ME2", Nsh=28, Rmax=24.0, Nr=500, coulomb=False))

    for fut in f_dd:
        name, e, d_o, d_m, d_c, d_r, keep_off, keep_on = fut.result()
        D_off[e][name] = d_o; D_mes[e][name] = d_m; D_on[e][name] = d_c; D_reg[e][name] = d_r
        ddme2_off_store[name] = keep_off
        ddme2_on_store[name] = keep_on
        if name == "208Pb":
            pb208_on_edfs[e] = keep_on
        if name == "40Ca":
            ca40_on_edfs[e] = keep_on

    # Phase 2: solve all 65 remaining (nucleus, EDF) pairs concurrently, warm-started from DD-ME2
    f_rest = []
    for name, Z, N in all_13:
        seed = {k: ddme2_off_store[name][k] for k in ("sig", "ome", "rho_f", "phi_c", "rho_B", "rho_s", "rho_I")}
        for e in edfs_6[1:]:
            f_rest.append(pool.submit(_w_sec3_pair, (name, Z, N, e, pure_ho_max.get(name), name in magic10_set, seed)))
    for fut in f_rest:
        name, e, d_o, d_m, d_c, d_r, _, keep_on = fut.result()
        D_off[e][name] = d_o; D_mes[e][name] = d_m; D_on[e][name] = d_c; D_reg[e][name] = d_r
        if name == "208Pb":
            pb208_on_edfs[e] = keep_on
        if name == "40Ca":
            ca40_on_edfs[e] = keep_on

    print("  3-0. Coulomb-ON Experimental Validation of All 6 Modern EDFs on 40Ca & 208Pb:")
    for e in edfs_6:
        r40 = ca40_on_edfs[e]; r208 = pb208_on_edfs[e]
        print(f"    {e:>7s}: 40Ca(B/A={r40['BE_per_A']:7.3f}, r_ch={r40['r_em']:.3f}) | "
              f"208Pb(B/A={r208['BE_per_A']:7.3f}, r_ch={r208['r_em']:.3f}, r_skin={r208['r_skin']:.3f} fm)")
        assert abs(r208["BE_per_A"] - (-7.87)) < 0.12 and abs(r208["r_em"] - 5.51) < 0.05

    print("\n  3-0b. Corrected Shell-Class & Microscopic Decomposition (DD-ME2, Coulomb OFF):")
    ro_196pb = f_196pb_off.result()
    ro_214pb = f_214pb_off.result()
    shell_class_rows = [
        ("16O",   "Pure HO (8,8)",               ddme2_off_store["16O"],   []),
        ("40Ca",  "Pure HO (20,20)",             ddme2_off_store["40Ca"],  []),
        ("60Ca",  "Pure HO (20,40)",             ddme2_off_store["60Ca"],  []),
        ("80Zr",  "Pure HO (40,40) [sph]",       ddme2_off_store["80Zr"],  []),
        ("110Zr", "Pure HO (40,70) [sph]",       ddme2_off_store["110Zr"], []),
        ("48Ca",  "Mixed (20 HO, 28 SO)",        ddme2_off_store["48Ca"],  [("n", "0f7/2")]),
        ("68Ni",  "Mixed (28 SO, 40 HO)",        ddme2_off_store["68Ni"],  [("p", "0f7/2")]),
        ("90Zr",  "Mixed (40 HO, 50 SO)",        ddme2_off_store["90Zr"],  [("n", "0g9/2")]),
        ("56Ni",  "Doubly SO (28,28)",           ddme2_off_store["56Ni"],  [("p", "0f7/2"), ("n", "0f7/2")]),
        ("78Ni",  "Doubly SO (28,50)",           ddme2_off_store["78Ni"],  [("p", "0f7/2"), ("n", "0g9/2")]),
        ("100Sn", "Doubly SO (50,50)",           ddme2_off_store["100Sn"], [("p", "0g9/2"), ("n", "0g9/2")]),
        ("132Sn", "Doubly SO (50,82)",           ddme2_off_store["132Sn"], [("p", "0g9/2"), ("n", "0h11/2")]),
        ("196Pb", "SO + unclosed N=5 (82,114)",  ro_196pb,                 [("p", "0h11/2"), ("n", "0i13/2")]),
        ("208Pb", "Doubly SO (82,126)",          ddme2_off_store["208Pb"], [("p", "0h11/2"), ("n", "0i13/2")]),
    ]
    for name, scls, ro, intr_list in shell_class_rows:
        p_orbs, p_nosc = decompose_by_nosc(ro, ro["p_levels"])
        n_orbs, n_nosc = decompose_by_nosc(ro, ro["n_levels"])
        intr_strs = []
        for sp, lbl in intr_list:
            olist = p_orbs if sp == "p" else n_orbs
            val = sum(x[8] for x in olist if x[0] == lbl)
            intr_strs.append(f"{sp} {lbl}:{val:+.0f}")
        dnuc = ro["D_s_p"] + ro["D_s_n"]
        cancel_pct = dnuc / abs(ro["D_s_mes"]) * 100.0
        print(f"    {name:>5s} [{scls:26s}]: Ds={ro['Ds_mat']:9.1f} | Dmes={ro['D_s_mes']:9.1f} | "
              f"Dp={ro['D_s_p']:+7.1f} | Dn={ro['D_s_n']:+8.1f} | Dnuc/|Dmes|={cancel_pct:+6.1f}% | {', '.join(intr_strs) if intr_strs else 'none'}")
    # Assert key reviewer-1 checks: 208Pb & 68Ni have ~45-47% cancellation (NOT close to D_mes!), while 80Zr/110Zr are within 8%!
    pb_ro = ddme2_off_store["208Pb"]
    ni68_ro = ddme2_off_store["68Ni"]
    assert 45.0 < (pb_ro["D_s_p"] + pb_ro["D_s_n"]) / abs(pb_ro["D_s_mes"]) * 100.0 < 50.0
    assert 42.0 < (ni68_ro["D_s_p"] + ni68_ro["D_s_n"]) / abs(ni68_ro["D_s_mes"]) * 100.0 < 48.0
    assert abs((ddme2_off_store["80Zr"]["D_s_p"] + ddme2_off_store["80Zr"]["D_s_n"]) / ddme2_off_store["80Zr"]["D_s_mes"]) < 0.08
    assert abs((ddme2_off_store["110Zr"]["D_s_p"] + ddme2_off_store["110Zr"]["D_s_n"]) / ddme2_off_store["110Zr"]["D_s_mes"]) < 0.05

    # Detailed Pb N=114 -> 126 -> 132 N_osc=5 & N_osc=6 decomposition
    print("\n  3-0c. Pb N=114 -> 126 -> 132 Shell-Inversion Mechanism (DD-ME2, Coulomb OFF):")
    for lbl, rpb in [("196Pb (N=114)", ro_196pb), ("208Pb (N=126)", pb_ro), ("214Pb (N=132)", ro_214pb)]:
        p_orbs, p_nosc = decompose_by_nosc(rpb, rpb["p_levels"])
        n_orbs, n_nosc = decompose_by_nosc(rpb, rpb["n_levels"])
        p_core = sum(v[1] for k, v in p_nosc.items() if k <= 4)
        p_h11  = p_nosc[5][1]
        n_core4 = sum(v[1] for k, v in n_nosc.items() if k <= 4)
        n_sh5  = n_nosc[5][1]
        n_sh6  = n_nosc[6][1]
        top3 = sum(x[8] for x in n_orbs if x[0] in ("1f5/2", "2p3/2", "2p1/2"))
        print(f"    {lbl}: Ds={rpb['Ds_mat']:9.1f} | Dmes={rpb['D_s_mes']:9.1f} | "
              f"p(core0..4={p_core:+7.1f}, 0h11/2={p_h11:+8.1f}) | "
              f"n(core0..4={n_core4:+7.1f}, N5={n_sh5:+8.1f}, N6={n_sh6:+8.1f}, f5+p3+p1={top3:+8.1f})")
    _, n_nosc_196 = decompose_by_nosc(ro_196pb, ro_196pb["n_levels"])
    _, n_nosc_208 = decompose_by_nosc(pb_ro, pb_ro["n_levels"])
    assert n_nosc_196[5][1] > 10000.0 and n_nosc_208[5][1] < -1500.0
    assert abs(ro_214pb["Ds_mat"]) < abs(pb_ro["Ds_mat"])  # shallow local max at N=126 in DD-ME2 OFF

    print("\n  3A. DD-ME2 Exact Coulomb Theorems (16O, 40Ca, 48Ca, 90Zr, 132Sn, 208Pb):")
    for name in ["16O", "40Ca", "48Ca", "90Zr", "132Sn", "208Pb"]:
        rc = ddme2_on_store[name]
        d_nc = D_off["DD-ME2"][name]
        dm_q, dc_q = compute_D_of_t(rc, [1e-3 * HBARC / 1000.0], include_coulomb=True)
        q_fm_tiny = 1e-3
        d_ir_tiny = (np.pi * rc["M"] * (rc["Z"]**2) * ALPHA_EM) / (4.0 * q_fm_tiny * HBARC)
        d_fin_num = dm_q[0] + dc_q[0] - d_ir_tiny
        cbar0 = rc["E_coul"] / (3.0 * rc["M"])
        r2_cbar = 0.3 * ALPHA_EM * rc["I_Q"] * HBARC / rc["E_coul"]
        shift_s = (abs(rc["Ds_mat"]) - abs(d_nc)) / abs(d_nc) * 100.0
        shift_p = (abs(rc["Dp_mat"]) - abs(d_nc)) / abs(d_nc) * 100.0
        shift_r = (abs(rc["D_reg"]) - abs(d_nc)) / abs(d_nc) * 100.0
        print(f"    {name:>5s}: D_noC={d_nc:9.1f} | Ds_QCD={rc['Ds_mat']:9.1f}({shift_s:+6.1f}%) | "
              f"Dp_QCD={rc['Dp_mat']:9.1f}({shift_p:+6.1f}%) | D_reg={rc['D_reg']:10.1f}({shift_r:+6.1f}%) | "
              f"D_fin(q->0)={d_fin_num:10.1f} | c_bar0={cbar0:.3e} sqrt<r2>_cbar={np.sqrt(r2_cbar):.3f}fm")
        assert abs(rc["D_fin"] - d_fin_num) / abs(rc["D_fin"]) < 1e-3

    print("\n  3B. Full 13-Nucleus (10 Magic + 3 Pure-HO) x 6-EDF Table (Coulomb OFF / ON):")
    hdr = "    Nuc   | " + " | ".join(f"{e:>11s}" for e in edfs_6)
    print(hdr)
    for name, Z, N in all_13:
        row_off = " | ".join(f"{D_off[e][name]:11.1f}" for e in edfs_6)
        row_on  = " | ".join(f"{D_on[e][name]:11.1f}" for e in edfs_6)
        print(f"    {name:>5s} | {row_off}  [OFF]")
        print(f"          | {row_on}  [ON ]")

    print("\n  3C. Full Fit-Set Dependence of Scaling Exponents Across All 6 EDFs:")
    fit_sets = [
        ("All 10 magic",                  [n for n, _, _ in magic_10]),
        ("All 10 w/o 78Ni (9 nuc)",       [n for n, _, _ in magic_10 if n != "78Ni"]),
        ("2605.12023 Tab II (6 nuc)",     ["16O", "40Ca", "68Ni", "90Zr", "132Sn", "208Pb"]),
        ("Tab II w/o 16O (5 nuc)",        ["40Ca", "68Ni", "90Zr", "132Sn", "208Pb"]),
        ("Stable doubly-magic (5 nuc)",   ["16O", "40Ca", "48Ca", "90Zr", "208Pb"]),
        ("Pure doubly-HO (5 nuc, sph)",   ["16O", "40Ca", "60Ca", "80Zr", "110Zr"]),
        ("Mixed HO+SO (3 nuc)",           ["48Ca", "68Ni", "90Zr"]),
        ("Doubly-SO heavy (3 nuc)",       ["100Sn", "132Sn", "208Pb"]),
    ]
    print("    --- Coulomb OFF (D_s^QCD) ---")
    off_results = {}
    for lbl, names in fit_sets:
        As = np.array([A_map[n] for n in names], dtype=float)
        b_edf = {e: fit_power_law(As, [D_off[e][n] for n in names]) for e in edfs_6}
        bs = [b_edf[e][0] for e in edfs_6]
        off_results[lbl] = (b_edf, min(bs), max(bs))
        print(f"    {lbl:30s}: DD-ME2={b_edf['DD-ME2'][0]:.3f} (rms={b_edf['DD-ME2'][2]:.3f}) | "
              f"6-EDF=[{min(bs):.3f}, {max(bs):.3f}] | " + " ".join(f"{e}:{b_edf[e][0]:.3f}" for e in edfs_6))
    print("    --- Coulomb ON (D_s^QCD) ---")
    on_results = {}
    for lbl, names in fit_sets:
        As = np.array([A_map[n] for n in names], dtype=float)
        b_edf = {e: fit_power_law(As, [D_on[e][n] for n in names]) for e in edfs_6}
        bs = [b_edf[e][0] for e in edfs_6]
        on_results[lbl] = (b_edf, min(bs), max(bs))
        print(f"    {lbl:30s}: DD-ME2={b_edf['DD-ME2'][0]:.3f} (rms={b_edf['DD-ME2'][2]:.3f}) | "
              f"6-EDF=[{min(bs):.3f}, {max(bs):.3f}] | " + " ".join(f"{e}:{b_edf[e][0]:.3f}" for e in edfs_6))
    print("    --- Meson Shear D_s^mes (Coulomb OFF) & D_reg (Coulomb ON) ---")
    for lbl, names in fit_sets[:6]:
        As = np.array([A_map[n] for n in names], dtype=float)
        b_m = [fit_power_law(As, [D_mes[e][n] for n in names])[0] for e in edfs_6]
        r_m_dd = fit_power_law(As, [D_mes["DD-ME2"][n] for n in names])[2]
        print(f"    D_mes {lbl:24s}: DD-ME2={b_m[0]:.3f} (rms={r_m_dd:.3f}) | 6-EDF=[{min(b_m):.3f}, {max(b_m):.3f}]")
    As_10 = np.array([A_map[n] for n, _, _ in magic_10], dtype=float)
    betas_reg = [fit_power_law(As_10, [D_reg[e][n] for n, _, _ in magic_10])[0] for e in edfs_6]
    betas_mes10 = [fit_power_law(As_10, [D_mes[e][n] for n, _, _ in magic_10])[0] for e in edfs_6]
    for i, e in enumerate(edfs_6):
        bm, cm, _ = fit_power_law(As_10, [D_mes[e][n] for n, _, _ in magic_10])
        print(f"    {e:>7s}: D_mes=-{cm:.3f}*A^{bm:.3f} | beta_Dreg(10)={betas_reg[i]:.3f}")
    # Assert reviewer-2 quantitative fit-set findings
    assert abs(off_results["All 10 magic"][0]["DD-ME2"][0] - 1.951) < 0.01
    assert abs(off_results["All 10 w/o 78Ni (9 nuc)"][0]["DD-ME2"][0] - 2.112) < 0.01
    assert abs(off_results["Tab II w/o 16O (5 nuc)"][0]["DD-ME2"][0] - 1.850) < 0.01
    assert off_results["Tab II w/o 16O (5 nuc)"][2] < 1.92  # overlaps Skyrme 1.70-1.92!
    assert 2.40 < off_results["Pure doubly-HO (5 nuc, sph)"][1] and off_results["Pure doubly-HO (5 nuc, sph)"][2] < 2.46
    assert 2.26 < min(betas_mes10) and max(betas_mes10) < 2.31
    assert 2.58 < min(betas_reg) and max(betas_reg) < 2.62

    # 3D. Total QCD D_tot = D_surf + A^2 D_N(0): demonstrate bulk dilution across models & fit sets
    print("\n  3D. Total QCD D_tot = D_surf + A^2 D_N(0) Bulk-Dilution Comparison (RMF vs LD vs Skyrme):")
    for sub_lbl, names in fit_sets[:4]:
        As = np.array([A_map[n] for n in names], dtype=float)
        ds_off = np.array([D_off["DD-ME2"][n] for n in names], dtype=float)
        ds_on  = np.array([D_on["DD-ME2"][n] for n in names], dtype=float)
        ds_ld  = -0.16 * (As ** (7.0 / 3.0))
        ds_sk  = -1.62 * (As ** 1.80)  # Skyrme-like beta=1.80 matched to |D(208Pb)| ~ 24,000
        print(f"    [{sub_lbl}]")
        for dn_val in [-1.5, -2.0, -4.0]:
            b_off, _, _ = fit_power_law(As, ds_off + (As**2) * dn_val)
            b_on,  _, _ = fit_power_law(As, ds_on  + (As**2) * dn_val)
            b_ld,  _, _ = fit_power_law(As, ds_ld  + (As**2) * dn_val)
            b_sk,  _, _ = fit_power_law(As, ds_sk  + (As**2) * dn_val)
            f_pb = abs(D_off["DD-ME2"]["208Pb"]) / abs(D_off["DD-ME2"]["208Pb"] + (208**2) * dn_val) * 100.0
            print(f"      D_N={dn_val:+.1f} (208Pb f_surf={f_pb:4.1f}%): RMF(OFF)={b_off:.4f} | RMF(ON)={b_on:.4f} | LD(7/3)={b_ld:.4f} | Skyrme(1.8)={b_sk:.4f}")
    # Assert that adding A^2 D_N(-4.0) compresses RMF, LD(7/3), and Skyrme(1.8) all inside [1.96, 2.06]!
    As_t2 = np.array([A_map[n] for n in fit_sets[2][1]], dtype=float)
    b_ld_dn4 = fit_power_law(As_t2, -0.16*(As_t2**(7.0/3.0)) - 4.0*(As_t2**2))[0]
    b_sk_dn4 = fit_power_law(As_t2, -1.62*(As_t2**1.80) - 4.0*(As_t2**2))[0]
    assert 1.96 < b_sk_dn4 < 2.00 < b_ld_dn4 < 2.06

    # --------------------------------------------------------------------------
    # SECTION 4: PAIRING IMPACT, FULL-CHAIN FITS & Pb N=126 KINK ACROSS EDFS
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] SELF-CONSISTENT BCS PAIRING, FULL-CHAIN FITS & Pb N=126 MECHANISM")
    chain_specs = [
        ("Ca", 20, list(range(16, 42, 2))),
        ("Sn", 50, list(range(50, 90, 2))),
        ("Pb", 82, list(range(100, 136, 2))),
    ]
    # Dispatch all 24 independent (noP / BCS) isotopic chain runs (longest Pb/Sn NL3 jobs first) + 3 Nsh=28 Coulomb-ON runs
    chain_jobs = [(cname, Z, Ns, e, False, pairing) for cname, Z, Ns in reversed(chain_specs) for e in ["NL3", "DD-ME2", "FSUGold"] for pairing in (True, False)]
    chain_jobs += [(cname, Z, Ns, "DD-ME2", True, pairing) for cname, Z, Ns in reversed(chain_specs) for pairing in (True, False)]
    f_chains = [pool.submit(_w_sec4_chain_single, job) for job in chain_jobs]
    f_120sn = pool.submit(_w_solve_rmf, dict(Z=50, N_neut=70, edf_name="DD-ME2", Nsh=28, Rmax=24.0, Nr=500, coulomb=True, pairing=True, G_n=18.0/120.0, G_p=0.0, pair_window=12.0))
    f_196pb = pool.submit(_w_solve_rmf, dict(Z=82, N_neut=114, edf_name="DD-ME2", Nsh=28, Rmax=24.0, Nr=500, coulomb=True, pairing=True, G_n=18.0/196.0, G_p=0.0, pair_window=12.0))
    f_196pb_nop = pool.submit(_w_solve_rmf, dict(Z=82, N_neut=114, edf_name="DD-ME2", Nsh=28, Rmax=24.0, Nr=500, coulomb=True, pairing=False))

    _raw_chains = {}
    for fut in f_chains:
        cname, e, coul, pairing, res_tuple = fut.result()
        _raw_chains[(cname, e, coul, pairing)] = res_tuple
    bcs_summary = {}
    dd_on_chains = {}
    for cname, Z, Ns in chain_specs:
        for e in ["DD-ME2", "NL3", "FSUGold"]:
            Ns0, d0, dm0, _, lo0 = _raw_chains[(cname, e, False, False)]
            _,   d1, _, dn1, _   = _raw_chains[(cname, e, False, True)]
            bcs_summary[(cname, e)] = (Ns0, d0, d1, dm0, dn1, lo0)
        Ns0, d0, dm0, _, lo0 = _raw_chains[(cname, "DD-ME2", True, False)]
        _,   d1, _, dn1, _   = _raw_chains[(cname, "DD-ME2", True, True)]
        dd_on_chains[cname] = (Ns0, d0, d1, dm0, dn1, lo0)

    for e in ["DD-ME2", "NL3", "FSUGold"]:
        Ns_ca, ca0, ca1, _, ca_dn, _ = bcs_summary[("Ca", e)]
        Ns_sn, sn0, sn1, _, sn_dn, _ = bcs_summary[("Sn", e)]
        Ns_pb, pb0, pb1, _, pb_dn, pb_lo = bcs_summary[("Pb", e)]
        ca20, ca28 = ca1[Ns_ca.index(20)], ca1[Ns_ca.index(28)]
        sn70_0, sn70_1, sn82 = sn0[Ns_sn.index(70)], sn1[Ns_sn.index(70)], sn1[Ns_sn.index(82)]
        pb114_0, pb114_1, pb126 = pb0[Ns_pb.index(114)], pb1[Ns_pb.index(114)], pb1[Ns_pb.index(126)]
        pb128_0, pb132_0 = pb0[Ns_pb.index(128)], pb0[Ns_pb.index(132)]
        drop_ca = (abs(ca28) - abs(ca20)) / abs(ca20) * 100.0
        drop_sn_nop = (abs(sn82) - abs(sn70_0)) / abs(sn70_0) * 100.0
        drop_sn_bcs = (abs(sn82) - abs(sn70_1)) / abs(sn70_1) * 100.0
        dip_pb_nop = (abs(pb114_0) - abs(pb126)) / abs(pb126) * 100.0
        dip_pb_bcs = (abs(pb114_1) - abs(pb126)) / abs(pb126) * 100.0
        sl_below = (abs(pb126) - abs(pb114_0)) / 12.0
        sl_above = (abs(pb132_0) - abs(pb126)) / 6.0
        print(f"  {e:>7s} (OFF): Ca(40->48)={drop_ca:+.1f}% | Sn(120->132): noP={drop_sn_nop:+.1f}%, BCS={drop_sn_bcs:+.1f}% | "
              f"Pb(196 vs 208): noP={dip_pb_nop:+.1f}%, BCS={dip_pb_bcs:+.1f}% (Dn_196={pb_dn[Ns_pb.index(114)]:.2f}) | "
              f"Pb N>126: {pb_lo[Ns_pb.index(128)]} (slope {sl_below:+.0f} -> {sl_above:+.0f}/n)")
        assert ca_dn[Ns_ca.index(20)] == 0.0 and ca_dn[Ns_ca.index(28)] == 0.0
        assert sn_dn[Ns_sn.index(82)] == 0.0 and pb_dn[Ns_pb.index(126)] == 0.0
        assert abs(dip_pb_bcs) < 0.60 * abs(dip_pb_nop)
        assert drop_ca < -33.0 and drop_sn_bcs < -35.0
        assert sl_above < 0.45 * sl_below  # sharp downward slope kink at N=126 across all EDFs!

    # Full Ca+Sn+Pb chain power-law fits (51 isotopes each)
    print("  Full Ca+Sn+Pb isotopic-chain power-law fits (N=51 isotopes):")
    for e in ["DD-ME2", "NL3", "FSUGold"]:
        As_c, d0_c, d1_c, dm_c = [], [], [], []
        for cname, Z, Ns in chain_specs:
            _, d0, d1, dm, _, _ = bcs_summary[(cname, e)]
            As_c.extend([Z + N for N in Ns]); d0_c.extend(d0); d1_c.extend(d1); dm_c.extend(dm)
        b0, _, r0 = fit_power_law(As_c, d0_c)
        b1, _, r1 = fit_power_law(As_c, d1_c)
        bm, _, rm = fit_power_law(As_c, dm_c)
        print(f"    {e:>7s} (OFF): noP beta={b0:.3f} (rms={r0:.3f}) | BCS beta={b1:.3f} (rms={r1:.3f}) | D_mes beta={bm:.3f} (rms={rm:.3f})")
    As_on, d0_on, d1_on, dm_on = [], [], [], []
    for cname, Z, Ns in chain_specs:
        _, d0, d1, dm, _, _ = dd_on_chains[cname]
        As_on.extend([Z + N for N in Ns]); d0_on.extend(d0); d1_on.extend(d1); dm_on.extend(dm)
    b0_on, _, r0_on = fit_power_law(As_on, d0_on)
    b1_on, _, r1_on = fit_power_law(As_on, d1_on)
    bm_on, _, rm_on = fit_power_law(As_on, dm_on)
    Ns_pb_on, pb0_on, pb1_on, _, _, pb_lo_on = dd_on_chains["Pb"]
    sl_b_on = (abs(pb0_on[Ns_pb_on.index(126)]) - abs(pb0_on[Ns_pb_on.index(114)])) / 12.0
    sl_a_on = (abs(pb0_on[Ns_pb_on.index(132)]) - abs(pb0_on[Ns_pb_on.index(126)])) / 6.0
    print(f"     DD-ME2 (ON ): noP beta={b0_on:.3f} (rms={r0_on:.3f}) | BCS beta={b1_on:.3f} (rms={r1_on:.3f}) | "
          f"D_mes beta={bm_on:.3f} (rms={rm_on:.3f}) | Pb N>126: {pb_lo_on[Ns_pb_on.index(128)]} (slope {sl_b_on:+.0f} -> {sl_a_on:+.0f}/n)")
    assert sl_a_on < 0.45 * sl_b_on

    # Print full DD-ME2 Coulomb-OFF Ca/Sn/Pb chain values (noP vs BCS)
    for cname, Z, _ in chain_specs:
        Ns, d0, d1, _, _, _ = bcs_summary[(cname, "DD-ME2")]
        s_str = ", ".join(f"{Z+N}:{d0[i]:.0f}/{d1[i]:.0f}" for i, N in enumerate(Ns))
        print(f"  DD-ME2 {cname} chain (A: noP/BCS): {s_str}")

    n_eps_pb = sorted([(eps, kap, l, deg) for eps, kap, l, deg, *_ in ddme2_off_store["208Pb"]["n_levels"]])
    cum_n = 0
    gap_114 = np.nan
    for idx_l, (eps, kap, l, deg) in enumerate(n_eps_pb):
        cum_n += deg
        if cum_n == 114 and idx_l + 1 < len(n_eps_pb):
            gap_114 = n_eps_pb[idx_l + 1][0] - eps
    print(f"  DD-ME2 208Pb neutron sub-shell gap at N=114: {gap_114:.3f} MeV (vs Delta_n(196Pb)={bcs_summary[('Pb','DD-ME2')][4][bcs_summary[('Pb','DD-ME2')][0].index(114)]:.3f} MeV)")
    assert 0.5 < gap_114 < 1.2

    # High-precision Nsh=28 Coulomb-ON 120Sn and 196Pb with BCS (used in Sections 5-6)
    res_120sn = f_120sn.result()
    res_196pb = f_196pb.result()
    res_196pb_nop = f_196pb_nop.result()
    dip_pb_on_nop = (abs(res_196pb_nop["Ds_mat"]) - abs(ddme2_on_store["208Pb"]["Ds_mat"])) / abs(ddme2_on_store["208Pb"]["Ds_mat"]) * 100.0
    dip_pb_on_bcs = (abs(res_196pb["Ds_mat"]) - abs(ddme2_on_store["208Pb"]["Ds_mat"])) / abs(ddme2_on_store["208Pb"]["Ds_mat"]) * 100.0
    print(f"  DD-ME2 Coulomb-ON BCS (Nsh=28): 120Sn Ds={res_120sn['Ds_mat']:.1f} (Dn={res_120sn['Delta_n']:.2f}) | "
          f"196Pb noP={res_196pb_nop['Ds_mat']:.1f} ({dip_pb_on_nop:+.1f}%) -> BCS={res_196pb['Ds_mat']:.1f} ({dip_pb_on_bcs:+.1f}%, Dn={res_196pb['Delta_n']:.2f})")

    # --------------------------------------------------------------------------
    # SECTION 5: LO SU(3)_f QUARK-TO-TOTAL QCD MATCHING & NEUTRON-INTRUDER SUPPRESSION
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] QUARK-TO-TOTAL QCD MATCHING (mu_0=2 GeV -> inf) & ISOSPIN SUPPRESSION")
    xu_p, xd_p, xs_p = 0.347, 0.190, 0.033
    fq_N = xu_p + xd_p + xs_p
    fu_m0 = 0.5 * (fq_N - xs_p)
    M_em_p = (4.0/9.0)*xu_p + (1.0/9.0)*xd_p + (1.0/9.0)*xs_p
    M_em_n = (4.0/9.0)*xd_p + (1.0/9.0)*xu_p + (1.0/9.0)*xs_p
    M_em_m = (5.0/9.0)*fu_m0 + (1.0/9.0)*xs_p
    print(f"  Charge weights (mu_0=2 GeV): M_em/n={M_em_n:.4f} < M_em/mes={M_em_m:.4f} < M_em/p={M_em_p:.4f}")
    assert M_em_n < M_em_m < M_em_p

    def match_dem(res, fq_m=0.570):
        fs_m = xs_p * (fq_m / fq_N)
        fu_m = 0.5 * (fq_m - fs_m)
        Dp, Dn, Dm = res["D_s_p"], res["D_s_n"], res["D_s_mes"]
        Du = xu_p * Dp + xd_p * Dn + fu_m * Dm
        Dd = xd_p * Dp + xu_p * Dn + fu_m * Dm
        Ds = xs_p * (Dp + Dn) + fs_m * Dm
        return (4.0/9.0)*Du + (1.0/9.0)*Dd + (1.0/9.0)*Ds

    key_rmf = {
        "40Ca": ddme2_on_store["40Ca"], "48Ca": ddme2_on_store["48Ca"],
        "90Zr": ddme2_on_store["90Zr"], "120Sn": res_120sn,
        "132Sn": ddme2_on_store["132Sn"], "196Pb": res_196pb, "208Pb": ddme2_on_store["208Pb"],
    }
    Dem_map = {}
    for name in ["40Ca", "48Ca", "90Zr", "120Sn", "132Sn", "196Pb", "208Pb"]:
        rc = key_rmf[name]
        Dem0 = match_dem(rc, 0.570)
        Dem_lo = match_dem(rc, 0.45)
        Dem_hi = match_dem(rc, 0.65)
        Dem_inf = (2.0 / 25.0) * rc["Ds_mat"]
        R_em = Dem0 / rc["Ds_mat"]
        kap = -Dem0 / ((5.0 / 9.0) * (rc["A"] ** (7.0 / 3.0)))
        Dem_map[name] = Dem0
        print(f"  {name:>5s}: D_QCD={rc['Ds_mat']:9.1f} | D_em(2G)={Dem0:8.1f} (R={R_em:.4f}, band=[{Dem_lo:7.1f},{Dem_hi:7.1f}]) | "
              f"D_em(inf)={Dem_inf:8.1f} | kap_eff={kap:.4f}")
    rc_fsu_pb = pb208_on_edfs["FSUGold"]
    Dem_fsu_pb = match_dem(rc_fsu_pb, 0.570)
    kap_fsu_pb = -Dem_fsu_pb / ((5.0/9.0) * (208 ** (7.0/3.0)))
    print(f"  FSUGold 208Pb: D_QCD={rc_fsu_pb['Ds_mat']:.1f}, D_em(2G)={Dem_fsu_pb:.1f}, kap_eff={kap_fsu_pb:.4f}")

    nf_ev = 3; beta0 = 11.0 - 2.0 * nf_ev / 3.0
    p_NS = 32.0 / (9.0 * beta0); p_Sig = (32.0 + 6.0 * nf_ev) / (9.0 * beta0)
    rc_pb0 = key_rmf["208Pb"]
    Dp0, Dn0, Dm0 = rc_pb0["D_s_p"], rc_pb0["D_s_n"], rc_pb0["D_s_mes"]
    Du0 = xu_p*Dp0 + xd_p*Dn0 + 0.5*(fq_N - xs_p)*Dm0
    Dd0 = xd_p*Dp0 + xu_p*Dn0 + 0.5*(fq_N - xs_p)*Dm0
    Ds0 = xs_p*(Dp0 + Dn0 + Dm0)
    DSig0 = Du0 + Dd0 + Ds0; D30 = Du0 - Dd0; D80 = Du0 + Dd0 - 2.0*Ds0; Dtot0 = rc_pb0["Ds_mat"]
    a0 = 1.0 / np.log(4.0 / 0.25**2)
    evo_vals = []
    for Q2_ev in [4.0, 10.0, 100.0, 1e4, np.inf]:
        r_al = 0.0 if np.isinf(Q2_ev) else (1.0 / np.log(Q2_ev / 0.25**2)) / a0
        DSig_Q = (3.0 * nf_ev / (16.0 + 3.0 * nf_ev)) * Dtot0 + (DSig0 - (3.0 * nf_ev / (16.0 + 3.0 * nf_ev)) * Dtot0) * (r_al ** p_Sig)
        D3_Q = D30 * (r_al ** p_NS); D8_Q = D80 * (r_al ** p_NS)
        Dem_Q = (2.0/9.0)*DSig_Q + (1.0/6.0)*D3_Q + (1.0/18.0)*D8_Q
        evo_vals.append((Q2_ev, Dem_Q))
    print("  LO spin-2 Q^2 evolution (208Pb DD-ME2): " + ", ".join(f"Q^2={q:g}:{v:.1f}" for q, v in evo_vals))
    assert abs(evo_vals[-1][1] - (2.0/25.0)*Dtot0) < 1e-10

    ca_qcd_drop = 1.0 - abs(key_rmf["48Ca"]["Ds_mat"]) / abs(key_rmf["40Ca"]["Ds_mat"])
    ca_em_drop  = 1.0 - abs(Dem_map["48Ca"]) / abs(Dem_map["40Ca"])
    sn_qcd_drop = 1.0 - abs(key_rmf["132Sn"]["Ds_mat"]) / abs(key_rmf["120Sn"]["Ds_mat"])
    sn_em_drop  = 1.0 - abs(Dem_map["132Sn"]) / abs(Dem_map["120Sn"])
    print(f"  -> Neutron-intruder charge-weight damping: 40->48Ca drop {ca_qcd_drop*100:.1f}% (QCD) -> {ca_em_drop*100:.1f}% (D_em); "
          f"120->132Sn drop {sn_qcd_drop*100:.1f}% (QCD) -> {sn_em_drop*100:.1f}% (D_em)")
    assert ca_em_drop < 0.55 * ca_qcd_drop and sn_em_drop < 0.75 * sn_qcd_drop

    # --------------------------------------------------------------------------
    # SECTION 6: FINITE-t MICROSCOPIC RMF D(t), COULOMB |t_cross|, & DVCS BOUNDS
    # --------------------------------------------------------------------------
    print("\n[SECTION 6] FINITE-t D(t) STRUCTURE, COULOMB CROSSOVER, & COHERENT DVCS BOUNDS")
    def find_dips_and_tcross(res):
        r, w3, rho_p, Z = res["r"], res["w3"], res["rho_p"], res["Z"]
        f_ch = lambda q: np.sum(w3 * spherical_jn(0, (q * 1000.0 / HBARC) * r) * rho_p) / Z
        qs = np.linspace(0.01, 0.55, 450)
        vals = np.array([f_ch(q) for q in qs])
        dips = []
        for i in range(len(qs) - 1):
            if vals[i] * vals[i + 1] < 0:
                dips.append(brentq(f_ch, qs[i], qs[i + 1]))
                if len(dips) == 2:
                    break
        q_sc = np.geomspace(1e-4, dips[0] * 0.95, 80)
        dm, dc = compute_D_of_t(res, q_sc, include_coulomb=True)
        df = dm + dc
        t_cross = np.nan
        for i in range(len(q_sc) - 1):
            if df[i] * df[i + 1] < 0:
                qc = brentq(lambda q: sum(x[0] for x in compute_D_of_t(res, [q], include_coulomb=True)), q_sc[i], q_sc[i + 1])
                t_cross = qc ** 2
                break
        return dips, t_cross

    print("  6A. Microscopic RMF D_mat(t) vs Sharp-Edge D_LD(t) at Diffractive Dips & Coulomb |t_cross|:")
    for name in ["40Ca", "132Sn", "208Pb"]:
        rc = key_rmf[name]
        dips, t_cross = find_dips_and_tcross(rc)
        dm, dc = compute_D_of_t(rc, dips, include_coulomb=True)
        R_12 = 1.2 * (rc["A"] ** (1.0 / 3.0))
        d_ld = [rc["Ds_mat"] * 15.0 * spherical_jn(2, (q * 1000.0 / HBARC) * R_12) / (((q * 1000.0 / HBARC) * R_12)**2) for q in dips]
        r_sh = np.sqrt(np.sum(rc["w3"] * (rc["r"]**2) * rc["s_mat"]) / np.sum(rc["w3"] * rc["s_mat"]))
        r_Deff = np.sqrt(np.sum(rc["w3"] * (rc["r"]**4) * rc["s_mat"]) / np.sum(rc["w3"] * (rc["r"]**2) * rc["s_mat"]))
        print(f"    {name:>5s}: r_shear={r_sh:.2f}fm, r_Deff={r_Deff:.2f}fm (R_1.2={R_12:.2f}fm) | |t_1|={dips[0]**2:.5f} GeV^2: D_mat={dm[0]:+8.1f} vs D_LD={d_ld[0]:+8.1f} (ratio={dm[0]/d_ld[0]:.2f}), D_coul={dc[0]:+7.1f} | "
              f"|t_2|={dips[1]**2:.5f}: ratio={dm[1]/d_ld[1]:+.2f} | |t_cross|={t_cross:.5f} GeV^2 ({t_cross/dips[0]**2*100:.1f}% of |t_1|)")
        if name == "208Pb":
            assert 1.65 < dm[0] / d_ld[0] < 1.85
            assert 0.20 < dm[1] / d_ld[1] < 0.35
            assert 0.010 < t_cross < 0.013

    print("\n  6B. DVCS Fisher Calibration against Guo & Hatta (arXiv:2611.36693 Tab I, 208Pb, EIC 5x41, 10 fb^-1/A):")
    a_gh = np.array([1.0, 0.25, -0.15])
    rc_pb = key_rmf["208Pb"]
    Dem_pb = Dem_map["208Pb"]
    kap_pb = -Dem_pb / ((5.0/9.0) * (208 ** (7.0/3.0)))
    col_specs = [
        ("EIC 5x41 (10 fb^-1/A, sig_t=0.005)",   5.0, 41.0,   10.0, 0.005),
        ("EIcC 3.5x10.2 (50 fb^-1/A, sig_t=0.005)", 3.5, 10.213, 50.0, 0.005),
        ("EIcC 3.5x10.2 (50 fb^-1/A, sig_t=0.002)", 3.5, 10.213, 50.0, 0.002),
    ]
    iso_names = ["40Ca", "48Ca", "120Sn", "132Sn", "196Pb", "208Pb"]
    # Dispatch all Section 6B & 6C Fisher runs concurrently
    f_cal = [pool.submit(_w_sec6_cal, (kap, a_gh)) for kap in (0.05, 0.20)]
    f_pb_ex = {m: pool.submit(_w_sec6_pb_extra, (m, rc_pb, Dem_pb, kap_pb, a_gh)) for m in ("rmf_n2", "sharp_j2", "gh_t04")}
    f_iso = {}
    for ci, (_, Ee, EN, Lfb, sig_t) in enumerate(col_specs):
        for name in iso_names:
            f_iso[(ci, name)] = pool.submit(_w_sec6_iso, (ci, name, key_rmf[name], Dem_map[name], Ee, EN, Lfb, sig_t, a_gh))

    for fut, (kap, lo_pub, hi_pub) in zip(f_cal, [(0.05, 9.5, 12.5), (0.20, 5.0, 7.0)]):
        _, at, o = fut.result()
        sig_d1 = 0.5 * o["sig_alpha"][0] / 1e3
        print(f"    kappa={kap:.2f}: d1_true={0.5*at[0]/1e3:7.2f}e3 | Fisher sig(d1)={sig_d1:5.2f}e3 (2611.36693 Tab I: {lo_pub}..{hi_pub}e3) | SNR_prof={o['snr_prof']:5.2f}")
        assert lo_pub < sig_d1 < hi_pub

    print("\n  6C. Realistic RMF Coherent DVCS Distinguishability Bounds (EIC 5x41 vs EIcC 3.5x10.213):")
    o_rmf_pb = f_pb_ex["rmf_n2"].result()[1]
    o_sh_pb  = f_pb_ex["sharp_j2"].result()[1]
    o_gh_t04 = f_pb_ex["gh_t04"].result()[1]
    print(f"    208Pb EIC (10 fb^-1/A): RMF n=2 SNR={o_rmf_pb['snr_prof']:.2f} (L_3s={10*(3/o_rmf_pb['snr_prof'])**2:.1f}) vs "
          f"Sharp j2 SNR={o_sh_pb['snr_prof']:.2f} (L_3s={10*(3/o_sh_pb['snr_prof'])**2:.1f}) | "
          f"GH 3-mom |t|<0.04 d1_SNR={abs(-(25/18)*kap_pb*208**(7/3))/o_gh_t04['sig_alpha'][0]:.3f}")
    assert o_rmf_pb["snr_prof"] > 1.25 * o_sh_pb["snr_prof"]
    assert abs(-(25/18)*kap_pb*208**(7/3)) / o_gh_t04["sig_alpha"][0] < 0.1

    for ci, (col_lbl, Ee, EN, Lfb, sig_t) in enumerate(col_specs):
        print(f"\n    --- {col_lbl} ---")
        iso = {}
        for name in iso_names:
            _, _, o_n2, o_gh = f_iso[(ci, name)].result()
            Dem = Dem_map[name]
            sig_n2 = 0.5 * o_n2["sig_alpha"][0]
            sig_3m = 0.4 * o_gh["sig_alpha"][0]
            iso[name] = (Dem, sig_n2, sig_3m, o_n2["snr_prof"], o_gh["snr_prof"])
            print(f"      {name:>5s}: D_em={Dem:8.1f} | n=2 sig={sig_n2:7.1f} (d1_SNR={abs(Dem)/sig_n2:4.2f}, SNR={o_n2['snr_prof']:4.2f}) | "
                  f"GH-3m sig={sig_3m:7.1f} (SNR_det={o_gh['snr_prof']:5.2f}, d1_SNR={abs(Dem)/sig_3m:4.2f})")

        for n1, n2 in [("40Ca", "48Ca"), ("120Sn", "132Sn"), ("196Pb", "208Pb")]:
            D1, s1n, s1m, _, _ = iso[n1]
            D2, s2n, s2m, _, _ = iso[n2]
            zn = abs(D1 - D2) / np.sqrt(s1n**2 + s2n**2)
            zm = abs(D1 - D2) / np.sqrt(s1m**2 + s2m**2)
            print(f"      Jump {n1:>5s}-{n2:>5s}: z_n2={zn:4.2f} (L_3s={Lfb*(3/max(zn,1e-9))**2:7.0f}) | "
                  f"z_3m={zm:4.2f} (L_3s={Lfb*(3/max(zm,1e-9))**2:7.0f} fb^-1/A)")

        pts = [("40Ca", 40), ("132Sn", 132), ("208Pb", 208)]
        for mlbl, idx_s in [("n=2 RMF", 1), ("GH 3-mom", 2)]:
            xs = np.array([np.log(A) for _, A in pts])
            ws = np.array([(iso[n][0] / iso[n][idx_s]) ** 2 for n, _ in pts])
            xbar = np.sum(ws * xs) / np.sum(ws)
            sig_b = 1.0 / np.sqrt(np.sum(ws * (xs - xbar) ** 2))
            z_73_18 = (7.0/3.0 - 1.8) / sig_b
            L_3s_b = Lfb * (3.0 / z_73_18) ** 2
            print(f"      Scaling beta ({mlbl:8s}): sig(beta)={sig_b:.3f} | sep(7/3 vs 1.8)={z_73_18:4.2f}s (L_3s={L_3s_b:7.1f} fb^-1/A)")

    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {time.time() - t_start:.1f} s")
    print("=" * 88)

if __name__ == "__main__":
    main()
