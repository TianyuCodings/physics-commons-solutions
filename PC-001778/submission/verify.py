#!/usr/bin/env python3
"""
Verification script for PC-001778 (PC-1778):
"Origin of the PAMELA and AMS-02 cosmic-ray positron excess"

Uses only Python stdlib, numpy, and scipy; requires no network access.
Reproduces every quantitative result in SOLUTION.md and asserts all analytical
identities, numerical convergence tests, duality gaps, and physical bounds.
"""

import time
import numpy as np
from scipy import linalg, optimize, special, stats

# ==============================================================================
# 1. Exact Physical Constants (CODATA / PDG) & Published Model Parameters
# ==============================================================================
C_CGS = 2.99792458e10           # cm s^-1
SIGMA_T = 6.6524587321e-25      # cm^2
M_E_GEV = 0.51099895000e-3      # GeV
M_E_EV = 0.51099895000e6        # eV
K_B_EV_K = 8.617333262e-5       # eV K^-1
EV_TO_ERG = 1.602176634e-12     # erg eV^-1
GEV_TO_ERG = 1.602176634e-3     # erg GeV^-1
PC_CM = 3.0856775814913673e18   # cm
KPC_CM = 1e3 * PC_CM            # cm
YR_S = 3.15576e7                # s (Julian year)
KYR_S = 1e3 * YR_S              # s
MYR_S = 1e6 * YR_S              # s
KPC2_MYR_TO_CM2_S = KPC_CM**2 / MYR_S
PC2_S_TO_CM2_S = PC_CM**2
B0_TH = (4.0 / 3.0) * SIGMA_T * C_CGS * 1e-9 / (M_E_GEV**2)  # GeV^-1 s^-1 / (eV cm^-3)

# Local ISRF (Fang, Bi, Lin, & Yuan 2021, Chin. Phys. Lett. 38, 039801, arXiv:2007.15601)
ISRF_FANG2021 = [
    ("CMB",     2.725,  0.26),   # (name, T [K], u [eV cm^-3])
    ("IR",      30.0,   0.50),
    ("Optical", 5000.0, 0.50),
    ("UV",      20000., 0.10),
]

# AMS-02 positron flux fit (Aguilar et al. 2019, Phys. Rev. Lett. 122, 041102)
AMS_C_D = 6.51e-2   # (m^2 sr s GeV)^-1 (+/- 0.14e-2)
AMS_G_D = -4.07     # (+/- 0.06)
AMS_E_1 = 7.0       # GeV
AMS_C_S = 6.80e-5   # (m^2 sr s GeV)^-1 (+/- 0.15e-5)
AMS_G_S = -2.58     # (+/- 0.05)
AMS_E_2 = 60.0      # GeV
AMS_E_S = 810.0     # +310 / -180 GeV
AMS_PHI = 1.10      # +/- 0.03 GeV
AMS_DIPOLE_LIM = 0.019  # 95% CL upper limit for E > 16 GeV

# Planck 2018 CMB 95% CL s-wave annihilation ceiling (Aghanim et al. 2020, A&A 641, A6)
P_ANN_PLANCK = 3.2e-28  # cm^3 s^-1 GeV^-1
F_EFF_FLOOR = 0.40      # Conservative high-E asymptote floor for e+- (Slatyer 2016, arXiv:1506.03811)

# Representative AMS-02 high-energy positron bin centers above 20 GeV (38 bins)
E_AMS_BINS = np.array([
    21.1, 22.8, 24.7, 26.7, 28.8, 31.1, 33.5, 36.1, 38.9, 41.9,
    45.1, 48.5, 52.2, 56.1, 60.3, 64.8, 69.7, 74.9, 80.5, 86.5,
    93.0, 100.0, 108.0, 117.0, 127.0, 138.0, 151.0, 166.0, 183.0, 203.0,
    227.0, 256.0, 292.0, 338.0, 400.0, 485.0, 605.0, 775.0
])
_mid_edges = np.sqrt(E_AMS_BINS[:-1] * E_AMS_BINS[1:])
EDGES_AMS = np.concatenate([[E_AMS_BINS[0]**2 / _mid_edges[0]], _mid_edges,
                            [E_AMS_BINS[-1]**2 / _mid_edges[-1]]])
DE_AMS = np.diff(EDGES_AMS)

# ==============================================================================
# 2. Exact Blumenthal & Gould (1970) Klein-Nishina + Synchrotron Cooling & Kernel
# ==============================================================================
def u_B_eV_cm3(B_uG):
    return ((B_uG * 1e-6)**2 / (8.0 * np.pi)) / EV_TO_ERG

_GL_Q, _GL_WQ = np.polynomial.legendre.leggauss(64)
_Q = 0.5 * (_GL_Q + 1.0); _WQ = 0.5 * _GL_WQ
_GL_T, _GL_WT = np.polynomial.legendre.leggauss(80)
_T = 0.5 * (_GL_T + 1.0); _WT = 0.5 * _GL_WT
_X_BB = _T / (1.0 - _T)
_PW = np.where(_X_BB < 500.0, (_X_BB**3 / np.expm1(np.minimum(_X_BB, 500.0))) / (1.0 - _T)**2 * _WT, 0.0)
_PNORM = np.pi**4 / 15.0

def f_KN_mono(Gamma):
    G = np.atleast_1d(np.asarray(Gamma, dtype=float))
    Gq = _Q[:, None] * G[None, :]
    Gkn = (2.0 * _Q[:, None] * np.log(_Q[:, None])
           + (1.0 + 2.0 * _Q[:, None]) * (1.0 - _Q[:, None])
           + 0.5 * (Gq**2 / (1.0 + Gq)) * (1.0 - _Q[:, None]))
    return np.sum(_WQ[:, None] * 9.0 * _Q[:, None] * Gkn / (1.0 + Gq)**3, axis=0)

def f_KN_bb(Gamma_T):
    GT = np.atleast_1d(np.asarray(Gamma_T, dtype=float))
    Gmat = (_X_BB[:, None] * GT[None, :]).ravel()
    fv = f_KN_mono(Gmat).reshape(len(_X_BB), len(GT))
    return np.sum(_PW[:, None] * fv, axis=0) / _PNORM

def f2_KN_mono(Gamma):
    G = np.atleast_1d(np.asarray(Gamma, dtype=float))
    Gq = _Q[:, None] * G[None, :]
    Gkn = (2.0 * _Q[:, None] * np.log(_Q[:, None])
           + (1.0 + 2.0 * _Q[:, None]) * (1.0 - _Q[:, None])
           + 0.5 * (Gq**2 / (1.0 + Gq)) * (1.0 - _Q[:, None]))
    return np.sum(_WQ[:, None] * 9.0 * (Gq * _Q[:, None]) * Gkn / (1.0 + Gq)**4, axis=0)

def f2_KN_bb(Gamma_T):
    GT = np.atleast_1d(np.asarray(Gamma_T, dtype=float))
    Gmat = (_X_BB[:, None] * GT[None, :]).ravel()
    fv = f2_KN_mono(Gmat).reshape(len(_X_BB), len(GT))
    return np.sum(_PW[:, None] * fv, axis=0) / _PNORM

def b_syn(E_GeV, B_uG=4.0):
    return B0_TH * u_B_eV_cm3(B_uG) * np.asarray(E_GeV, dtype=float)**2

def b_IC_comp(E_GeV, comp):
    _, T_K, u_val = comp
    E = np.atleast_1d(np.asarray(E_GeV, dtype=float))
    GT = 4.0 * (K_B_EV_K * T_K) * (E * 1e9) / (M_E_EV**2)
    res = B0_TH * u_val * E**2 * f_KN_bb(GT)
    return res if np.ndim(E_GeV) > 0 else float(res[0])

def b_tot_exact(E_GeV, B_uG=4.0, isrf=ISRF_FANG2021):
    tot = b_syn(E_GeV, B_uG)
    for comp in isrf:
        tot = tot + b_IC_comp(E_GeV, comp)
    return tot

def D_E_KN_exact(E_GeV, isrf=ISRF_FANG2021):
    """Exact Kramers-Moyal 2nd-moment energy-straggling coefficient (1/2) int (E-E')^2 K_IC dE'."""
    E = np.atleast_1d(np.asarray(E_GeV, dtype=float))
    tot = np.zeros_like(E)
    for _, T_K, u_val in isrf:
        GT = 4.0 * (K_B_EV_K * T_K) * (E * 1e9) / (M_E_EV**2)
        tot += 0.5 * B0_TH * u_val * E**3 * f2_KN_bb(GT)
    return tot if np.ndim(E_GeV) > 0 else float(tot[0])

_GL_S, _GL_WS = np.polynomial.legendre.leggauss(48)
_S_NODES = 0.5 * (_GL_S + 1.0); _S_WEIGHTS = 0.5 * _GL_WS

def K_IC_diff(E_GeV, Ep_GeV, isrf=ISRF_FANG2021):
    """Blumenthal & Gould (1970) differential ICS rate K_IC(E -> E') [s^-1 GeV^-1]."""
    Ep = np.atleast_1d(np.asarray(Ep_GeV, dtype=float))
    y = (E_GeV - Ep) / E_GeV
    y_ratio = y / (1.0 - y)
    gamma = E_GeV / M_E_GEV
    pref_base = (3.0 * SIGMA_T * C_CGS) / (4.0 * gamma**2) * 1e9
    rate = np.zeros_like(Ep)
    u_var = _S_NODES[:, None]
    du_w = _S_WEIGHTS[:, None] / (1.0 - u_var)**2
    shift = u_var / (1.0 - u_var)
    for _, T_K, u_eV in isrf:
        kT_eV = K_B_EV_K * T_K
        Gamma_T = 4.0 * kT_eV * (E_GeV * 1e9) / (M_E_EV**2)
        x_min = y_ratio / Gamma_T
        active = x_min < 500.0
        if not np.any(active):
            continue
        xm = x_min[active][None, :]
        x = xm + shift
        q = xm / x
        Gq = y_ratio[active][None, :]
        Gkn = 2.0 * q * np.log(q) + (1.0 + 2.0 * q) * (1.0 - q) + 0.5 * (Gq**2 / (1.0 + Gq)) * (1.0 - q)
        bose = np.where(x < 500.0, x / np.expm1(np.minimum(x, 500.0)), 0.0)
        rate[active] += pref_base * (15.0 * u_eV) / (np.pi**4 * kT_eV**2) * np.sum(du_w * bose * Gkn, axis=0)
    return rate

def phi_ams_lis(E_GeV, E_s=AMS_E_S):
    E = np.asarray(E_GeV, dtype=float)
    phi_d = AMS_C_D * (E / AMS_E_1)**AMS_G_D * 1e-4
    phi_s = AMS_C_S * (E / AMS_E_2)**AMS_G_S * np.exp(-E / E_s) * 1e-4
    return phi_d, phi_s, phi_d + phi_s

# ==============================================================================
# 3. 3D Cylindrical-Slab Milky Way Halo Function I(lambda_D; L) & LP Solver
# ==============================================================================
def rho_ratio_profile(r_kpc, profile="NFW"):
    r = np.maximum(np.asarray(r_kpc, dtype=float), 1e-3)
    R_sun = 8.33  # kpc (Cirelli et al. 2011, JCAP 03, 051, arXiv:1012.4515)
    if profile == "NFW":
        r_s = 24.42; f = lambda x: 1.0 / ((x / r_s) * (1.0 + x / r_s)**2)
    elif profile == "Einasto":
        r_s = 28.44; a = 0.17; f = lambda x: np.exp(-(2.0 / a) * ((x / r_s)**a - 1.0))
    elif profile == "Isothermal":
        r_s = 4.38; f = lambda x: 1.0 / (1.0 + (x / r_s)**2)
    elif profile == "Uniform":
        return np.ones_like(r)
    else:
        raise ValueError(profile)
    return f(r) / f(R_sun)

def G_z_slab(z_kpc, lam_kpc, L_kpc):
    z = np.asarray(z_kpc, dtype=float)
    if lam_kpc < 0.7 * L_kpc:
        n_max = int(np.ceil((4.5 * lam_kpc + L_kpc) / (2.0 * L_kpc))) + 2
        res = np.zeros_like(z)
        for n in range(-n_max, n_max + 1):
            res += (1.0 if n % 2 == 0 else -1.0) * np.exp(-((z - 2.0 * n * L_kpc) / lam_kpc)**2)
        return res / (np.sqrt(np.pi) * lam_kpc)
    m_max = int(np.ceil(12.0 * L_kpc / (np.pi * lam_kpc))) + 15
    m = np.arange(m_max)
    k = (2 * m + 1) * np.pi / (2.0 * L_kpc)
    return np.sum(np.cos(k[:, None] * z[None, :]) * np.exp(-(0.5 * k[:, None] * lam_kpc)**2), axis=0) / L_kpc

_HALO_CACHE = {}
def get_halo_table(L_kpc, profile, power):
    key = (round(L_kpc, 4), profile, power)
    if key in _HALO_CACHE:
        return _HALO_CACHE[key]
    lam_tab = np.concatenate([[0.0], np.geomspace(1e-3, 12.0, 100)])
    I_tab = np.zeros_like(lam_tab)
    R_sun = 8.33
    xz, wz = np.polynomial.legendre.leggauss(44)
    xr, wr = np.polynomial.legendre.leggauss(60)
    for idx, lam_kpc in enumerate(lam_tab):
        if lam_kpc < 1e-3:
            I_tab[idx] = 1.0
        elif profile == "Uniform":
            m = np.arange(200)
            k = (2 * m + 1) * np.pi / (2.0 * L_kpc)
            I_tab[idx] = float((4.0 / np.pi) * np.sum(((-1.0)**m / (2 * m + 1)) * np.exp(-(0.5 * k * lam_kpc)**2)))
        else:
            z_max = min(L_kpc, 6.0 * lam_kpc)
            zn = 0.5 * z_max * (xz + 1.0); zw = z_max * wz
            gz = G_z_slab(zn, lam_kpc, L_kpc)
            R_lo = max(0.0, R_sun - 6.0 * lam_kpc); R_hi = R_sun + 6.0 * lam_kpc
            Rn = 0.5 * (R_hi - R_lo) * xr + 0.5 * (R_hi + R_lo); Rw = 0.5 * (R_hi - R_lo) * wr
            gR = (2.0 * Rn / lam_kpc**2) * np.exp(-((R_sun - Rn) / lam_kpc)**2) * special.i0e(2.0 * R_sun * Rn / lam_kpc**2)
            rg = np.sqrt(Rn[:, None]**2 + zn[None, :]**2)
            I_tab[idx] = float(np.sum((Rw * gR)[:, None] * (zw * gz)[None, :] * (rho_ratio_profile(rg, profile)**power)))
    _HALO_CACHE[key] = (lam_tab, I_tab)
    return lam_tab, I_tab

def compute_lambda_D_kpc(E_GeV, E_prime_GeV, K10=0.31, delta=0.48, B_uG=4.0):
    if E_prime_GeV <= E_GeV:
        return 0.0
    u0, u1 = np.log(E_GeV), np.log(E_prime_GeV)
    x, w = np.polynomial.legendre.leggauss(48)
    u = 0.5 * (u1 - u0) * x + 0.5 * (u1 + u0); wu = 0.5 * (u1 - u0) * w
    Et = np.exp(u)
    D_kpc2_s = (K10 / MYR_S) * (Et / 10.0)**delta
    return float(np.sqrt(4.0 * np.sum(wu * Et * D_kpc2_s / b_tot_exact(Et, B_uG))))

def solve_dm_lp(E_grid, Eprime_grid, B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64,
                profile="NFW", power=2, P_budget=None, f_eff_floor=F_EFF_FLOOR, E_s=AMS_E_S):
    """Primal and Dual LP for arbitrary non-negative DM injection spectrum Q(E') >= 0."""
    NE, NP = len(E_grid), len(Eprime_grid)
    bt = b_tot_exact(E_grid, B_uG=B_uG)
    _, phi_s, phi_tot = phi_ams_lis(E_grid, E_s=E_s)
    lam_tab, I_tab = get_halo_table(L_kpc, profile, power)
    E_all = np.unique(np.concatenate([E_grid, Eprime_grid]))
    E_hi = E_all[-1] * 1.001
    F_all = np.array([compute_lambda_D_kpc(e, E_hi, K10=K10, delta=delta, B_uG=B_uG)**2 for e in E_all])
    F_E = np.interp(E_grid, E_all, F_all); F_Ep = np.interp(Eprime_grid, E_all, F_all)

    M = np.zeros((NE, NP))
    for i in range(NE):
        m = Eprime_grid >= E_grid[i]
        lam = np.sqrt(np.maximum(F_E[i] - F_Ep[m], 0.0))
        M[i, m] = (C_CGS / (4.0 * np.pi * bt[i])) * np.interp(lam, lam_tab, I_tab)

    c_vec = Eprime_grid * f_eff_floor
    A = (M * P_budget) / (phi_s[:, None] * c_vec[None, :])
    f_pt_src = np.max(A, axis=1)
    f_pt_tot = (f_pt_src * phi_s) / phi_tot

    # Primal LP
    c_obj = np.zeros(NP + 1); c_obj[-1] = -1.0
    A_ub = np.zeros((NE + 1, NP + 1))
    A_ub[:NE, :NP] = -A; A_ub[:NE, -1] = 1.0; A_ub[NE, :NP] = 1.0
    b_ub = np.zeros(NE + 1); b_ub[NE] = 1.0
    res_p = optimize.linprog(c_obj, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs")
    assert res_p.success, f"Primal LP failed: {res_p.message}"
    alpha_p = -res_p.fun

    # Dual LP
    c_d = np.zeros(NE + 1); c_d[-1] = 1.0
    A_ub_d = np.zeros((NP, NE + 1)); A_ub_d[:, :NE] = A.T; A_ub_d[:, -1] = -1.0
    A_eq_d = np.zeros((1, NE + 1)); A_eq_d[0, :NE] = 1.0
    res_d = optimize.linprog(c_d, A_ub=A_ub_d, b_ub=np.zeros(NP), A_eq=A_eq_d, b_eq=np.array([1.0]),
                             bounds=(0, None), method="highs")
    assert res_d.success, f"Dual LP failed: {res_d.message}"
    alpha_d = res_d.fun
    return {
        "alpha": float(alpha_p), "dual": float(alpha_d), "gap": float(abs(alpha_p - alpha_d)),
        "f_pt_src": f_pt_src, "f_pt_tot": f_pt_tot
    }

# ==============================================================================
# 4. Two-Zone Spherical Diffusion Green's Function (Talbot Laplace + CN PDE Check)
# ==============================================================================
def two_zone_G_and_dGdr(r_pc, tau_s, r_h_pc, D1_cm2_s, D2_cm2_s, M_talbot=32):
    if tau_s <= 0.0:
        return 0.0, 0.0
    D1 = D1_cm2_s / PC2_S_TO_CM2_S; D2 = D2_cm2_s / PC2_S_TO_CM2_S
    r_T = 2.0 * M_talbot / (5.0 * tau_s)
    k = np.arange(1, M_talbot); th = k * np.pi / M_talbot; cot = 1.0 / np.tan(th)
    s_k = r_T * th * (cot + 1j); sig = th + (th * cot - 1.0) * cot
    def F(s):
        k1 = np.sqrt(s / D1); k2 = np.sqrt(s / D2); z1 = k1 * r_h_pc
        em2 = np.exp(-2.0 * z1); sh = 0.5 * (1.0 - em2); ch = 0.5 * (1.0 + em2)
        den = D1 * (z1 * ch - sh) + D2 * (k2 * r_h_pc + 1.0) * sh
        C_e = (1.0 / (4.0 * np.pi)) * z1 * np.exp(-z1 - k2 * (r_pc - r_h_pc)) / den
        return C_e / r_pc, -C_e * (k2 * r_pc + 1.0) / r_pc**2
    G0, dG0 = F(complex(r_T)); Gk, dGk = F(s_k)
    fk = np.exp(tau_s * s_k) * (1.0 + 1j * sig)
    G = (r_T / M_talbot) * (0.5 * np.real(G0) * np.exp(r_T * tau_s) + np.sum(np.real(fk * Gk)))
    dG = (r_T / M_talbot) * (0.5 * np.real(dG0) * np.exp(r_T * tau_s) + np.sum(np.real(fk * dGk)))
    return float(max(G, 0.0)), float(dG)

def crank_nicolson_twozone(r_eval_pc, tau_s, r_h_pc, D1_cm2_s, D2_cm2_s, Nr=1200, R_max=3000.0, Nt=600):
    D1 = D1_cm2_s / PC2_S_TO_CM2_S; D2 = D2_cm2_s / PC2_S_TO_CM2_S
    dr = R_max / Nr; r = (np.arange(Nr) + 0.5) * dr; rf = np.arange(Nr + 1) * dr
    Dc = np.where(r < r_h_pc, D1, D2)
    Df = np.zeros(Nr + 1); Df[1:Nr] = 2.0 * Dc[:-1] * Dc[1:] / (Dc[:-1] + Dc[1:]); Df[Nr] = D2
    vol = (4.0 / 3.0) * np.pi * (rf[1:]**3 - rf[:-1]**3); area = 4.0 * np.pi * rf**2
    chi = area[1:] * Df[1:] / (vol * dr); clo = area[:-1] * Df[:-1] / (vol * dr)
    t_init = (5.0**2) / (2.0 * D1)
    u = (4.0 * np.pi * D1 * t_init)**(-1.5) * np.exp(-r**2 / (4.0 * D1 * t_init))
    u /= np.sum(u * vol)
    dt = (tau_s - t_init) / Nt
    ab = np.zeros((3, Nr))
    ab[0, 1:] = -0.5 * dt * chi[:-1]; ab[1, :] = 1.0 + 0.5 * dt * (clo + chi); ab[2, :-1] = -0.5 * dt * clo[1:]
    for _ in range(Nt):
        rhs = u + 0.5 * dt * (-(clo + chi) * u)
        rhs[:-1] += 0.5 * dt * chi[:-1] * u[1:]
        rhs[1:]  += 0.5 * dt * clo[1:] * u[:-1]
        u = linalg.solve_banded((1, 1), ab, rhs)
    return float(np.interp(r_eval_pc, r, u))

# ==============================================================================
# 5. Deterministic Zero-Diffusion Comoving-Coordinate Discrete-KN Boltzmann Solver
# ==============================================================================
def build_comoving_solver(B_uG=4.0, E_min=150.0, E_max=3e4, dxi_kyr=5.0):
    E_fine = np.geomspace(1.0, 1e6, 8000); u_f = np.log(E_fine)
    b_sc_f = b_syn(E_fine, B_uG) + b_IC_comp(E_fine, ISRF_FANG2021[0])
    xi_f = np.zeros_like(E_fine)
    xi_f[:-1] = np.cumsum((0.5 * (E_fine[:-1]/b_sc_f[:-1] + E_fine[1:]/b_sc_f[1:]) * np.diff(u_f))[::-1])[::-1]
    xi_lo = float(np.interp(E_max, E_fine, xi_f)); xi_hi = float(np.interp(E_min, E_fine, xi_f))
    dxi = dxi_kyr * KYR_S
    N_xi = int(np.ceil((xi_hi - xi_lo) / dxi))
    xi_edges = xi_lo + np.arange(N_xi + 1) * dxi; xi_mid = 0.5 * (xi_edges[:-1] + xi_edges[1:])
    E_edges = np.interp(xi_edges, xi_f[::-1], E_fine[::-1]); E_mid = np.interp(xi_mid, xi_f[::-1], E_fine[::-1])
    dE_cell = E_edges[:-1] - E_edges[1:]
    gx2, gw2 = np.polynomial.legendre.leggauss(2)
    W = np.zeros((N_xi, N_xi))
    b_irou_ref = (b_IC_comp(E_mid, ISRF_FANG2021[1]) + b_IC_comp(E_mid, ISRF_FANG2021[2]) + b_IC_comp(E_mid, ISRF_FANG2021[3]))
    for j in range(N_xi - 1):
        Ej = E_mid[j]
        lo_i = E_edges[j + 2:][:, None]; hi_i = E_edges[j + 1:-1][:, None]
        Ep_n = 0.5 * (hi_i - lo_i) * gx2[None, :] + 0.5 * (hi_i + lo_i)
        Ep_w = 0.5 * (hi_i - lo_i) * gw2[None, :]
        K_v = K_IC_diff(Ej, Ep_n.ravel(), ISRF_FANG2021[1:]).reshape(N_xi - 1 - j, 2)
        W_col = np.sum(Ep_w * K_v, axis=1)
        b_rem = b_irou_ref[j] - np.sum((Ej - E_mid[j + 1:]) * W_col)
        if b_rem > 0.0:
            W_col[0] += b_rem / (Ej - E_mid[j + 1])
        W[j + 1:, j] = W_col
        W[j, j] = -np.sum(W_col)
    b_got = np.array([np.sum((E_mid[j] - E_mid[j+1:]) * W[j+1:, j]) for j in range(N_xi - 1)])
    rel_err = float(np.max(np.abs(b_got / b_irou_ref[:-1] - 1.0)))
    return {"N": N_xi, "dxi": dxi, "E_mid": E_mid, "dE": dE_cell, "W": W, "rel_err": rel_err}

def evolve_comoving(solver, age_kyr, mode="burst", tau0_kyr=10.0, gamma_inj=1.7, E_cut_inj=1e4):
    dxi = solver["dxi"]; E_mid = solver["E_mid"]; dE = solver["dE"]; W = solver["W"]
    def exp_half(v):
        h = 0.5 * dxi
        t1 = h * (W @ v); t2 = (0.5*h)*(W @ t1); t3 = (h/3.0)*(W @ t2); t4 = (0.25*h)*(W @ t3); t5 = (0.2*h)*(W @ t4)
        return v + t1 + t2 + t3 + t4 + t5
    q0 = (E_mid**(-gamma_inj)) * np.exp(-E_mid / E_cut_inj) * dE
    q0 /= np.sum(q0)
    n_steps = int(round(age_kyr * KYR_S / dxi))
    if mode == "burst":
        n = q0.copy()
        for _ in range(n_steps):
            n = exp_half(n)
            ns = np.zeros_like(n); ns[1:] = n[:-1]
            n = exp_half(ns)
    else:
        n = np.zeros_like(q0)
        for k in range(n_steps):
            t_k = (k + 0.5) * (dxi / KYR_S)
            n = n + (1.0 + t_k / tau0_kyr)**(-2) * q0
            n = exp_half(n)
            ns = np.zeros_like(n); ns[1:] = n[:-1]
            n = exp_half(ns)
    return np.maximum(n / dE, 0.0), n_steps * dxi / KYR_S

def compute_triplet_I2(E_bins, phi_bins, sigma_bins):
    M = len(E_bins)
    z2_all = []
    for i in range(1, M - 1):
        beta = np.log(E_bins[i - 1] / E_bins[i]) / np.log(E_bins[i - 1] / E_bins[i + 1])
        pt = (phi_bins[i - 1]**(1.0 - beta)) * (phi_bins[i + 1]**beta)
        var = (sigma_bins[i]**2
               + ((1.0 - beta) * pt / phi_bins[i - 1] * sigma_bins[i - 1])**2
               + (beta * pt / phi_bins[i + 1] * sigma_bins[i + 1])**2)
        z2_all.append((phi_bins[i] - pt)**2 / var)
    z2_all = np.array(z2_all)
    I2_ph = [float(np.sum(z2_all[p::3])) for p in range(3)]
    return float(np.mean(I2_ph)), float(np.max(I2_ph)), float(np.max(z2_all))

def analytic_continuous_binned(age_kyr, B_uG=4.0, mode="burst", tau0_kyr=10.0, gamma_inj=1.7, E_cut_inj=1e4):
    age_s = age_kyr * KYR_S
    E_f = np.geomspace(1.0, 1e6, 6000); u_f = np.log(E_f); b_f = b_tot_exact(E_f, B_uG)
    T_c = np.zeros_like(E_f)
    T_c[:-1] = np.cumsum((0.5 * (E_f[:-1]/b_f[:-1] + E_f[1:]/b_f[1:]) * np.diff(u_f))[::-1])[::-1]
    Emax = float(np.interp(age_s, T_c[::-1], E_f[::-1]))
    en = np.geomspace(150.0, 3e4, 1500)
    nq = np.trapezoid(en * en**(-gamma_inj) * np.exp(-en/E_cut_inj), np.log(en))
    out = np.zeros(len(E_AMS_BINS))
    for b in range(len(E_AMS_BINS)):
        if EDGES_AMS[b] < 152.0:
            continue
        eg = np.geomspace(EDGES_AMS[b], EDGES_AMS[b+1], 32)
        nv = np.zeros_like(eg)
        if mode == "burst":
            for ii, E in enumerate(eg):
                if E >= Emax:
                    continue
                T0 = float(np.interp(E, E_f, T_c)) - age_s
                if T0 <= 0:
                    continue
                E0 = float(np.interp(T0, T_c[::-1], E_f[::-1]))
                if E0 > 3e4:
                    continue
                nv[ii] = (float(np.interp(E0, E_f, b_f)) / float(np.interp(E, E_f, b_f))) * (E0**(-gamma_inj) * np.exp(-E0/E_cut_inj) / nq)
        else:
            # Continuous spin-down: N(E) = (1/b(E)) int_E^{min(E_hi, E0_max)} L(age - (T(E)-T(E'))) Q(E') dE'
            for ii, E in enumerate(eg):
                TE = float(np.interp(E, E_f, T_c))
                T_lo = max(TE - age_s, float(np.interp(3e4, E_f, T_c)))
                if T_lo >= TE:
                    continue
                E_hi = float(np.interp(T_lo, T_c[::-1], E_f[::-1]))
                if E_hi <= E:
                    continue
                ep = np.geomspace(E, E_hi, 80)
                dt_prop = TE - np.interp(ep, E_f, T_c)
                t_inj_kyr = np.maximum((age_s - dt_prop) / KYR_S, 0.0)
                Lt = (1.0 + t_inj_kyr / tau0_kyr)**(-2)
                nv[ii] = (1.0 / float(np.interp(E, E_f, b_f))) * np.trapezoid(ep * Lt * (ep**(-gamma_inj)*np.exp(-ep/E_cut_inj)/nq), np.log(ep))
        out[b] = np.trapezoid(nv, eg) / DE_AMS[b]
    return out, Emax

# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 84)
    print("PC-001778 VERIFICATION SUITE: COSMIC-RAY POSITRON EXCESS CONSTRAINTS")
    print("=" * 84)

    # --- SECTION A: Cooling & Kernel Identities ---
    planck_err = abs(np.sum(_PW) / _PNORM - 1.0)
    th_err = abs(f_KN_mono(np.array([1e-12]))[0] - 1.0)
    assert planck_err < 1e-13 and th_err < 1e-9
    k_errs = []
    for E_chk in [10.0, 100.0, 300.0, 1000.0, 10000.0]:
        u1 = np.linspace(np.log(1e-10), np.log(0.5), 400); y1 = np.exp(u1); Ep1 = E_chk*(1-y1)
        u2 = np.linspace(np.log(1e-8), np.log(0.5), 400); om2 = np.exp(u2); Ep2 = E_chk*om2
        b_k = (np.trapezoid((E_chk - Ep1) * K_IC_diff(E_chk, Ep1) * (E_chk * y1), u1)
               + np.trapezoid((E_chk - Ep2) * K_IC_diff(E_chk, Ep2) * (E_chk * om2), u2))
        b_ref = b_tot_exact(E_chk, 4.0) - b_syn(E_chk, 4.0)
        k_errs.append(abs(b_k / b_ref - 1.0))
    assert max(k_errs) < 5e-5, f"K_IC consistency failed: {max(k_errs)}"
    print(f"\n[A] Blumenthal-Gould KN Kernel Verified: Planck err={planck_err:.2e}, "
          f"Thomson err={th_err:.2e}, max K_IC mean-loss err={max(k_errs):.2e}")

    # Slab Green's function Image vs Fourier check
    z_chk = np.linspace(0.0, 4.64, 15)
    slab_diff = float(np.max(np.abs(G_z_slab(z_chk, 0.7*4.64 - 1e-6, 4.64) - G_z_slab(z_chk, 0.7*4.64 + 1e-6, 4.64))))
    assert slab_diff < 1e-6
    print(f"    3D Slab Green's Function Image vs Fourier max diff = {slab_diff:.2e}")

    # --- SECTION B: Part I — Theorem 1 (Discrete-KN Radiative Power) & Theorem 2 (3D Halo LP) ---
    print("\n[B] PART I: MODEL-INDEPENDENT DARK MATTER CEILINGS (s-WAVE CMB, DECAYING IGRB, p-WAVE)")
    # B1. Homogeneous Radiative Power (Theorem 1)
    u_int = np.linspace(np.log(20.0), np.log(5000.0), 400)
    E_int = np.exp(u_int)
    _, ps_int, _ = phi_ams_lis(E_int)
    P_rad_20 = float((4*np.pi/C_CGS) * np.trapezoid(E_int * b_tot_exact(E_int, 4.0) * ps_int, u_int))
    _, ps20, _ = phi_ams_lis(20.0)
    P_bdy_syn_20 = float((4*np.pi/C_CGS) * 20.0 * b_syn(20.0, 4.0) * ps20)
    P_bdy_tot_20 = float((4*np.pi/C_CGS) * 20.0 * b_tot_exact(20.0, 4.0) * ps20)
    P_cmb_fid = 0.5 * (0.4**2) * P_ANN_PLANCK / F_EFF_FLOOR
    frac_pow_disc = P_cmb_fid / (P_rad_20 + P_bdy_syn_20)
    frac_pow_cont = P_cmb_fid / (P_rad_20 + P_bdy_tot_20)
    print(f"  Theorem 1 (E_min=20 GeV, rho=0.4 GeV/cm^3, B=4 uG, f_eff>=0.40):")
    print(f"    AMS-02 excess radiative power P_rad={P_rad_20:.4e}, +bdy_syn={P_rad_20+P_bdy_syn_20:.4e}, "
          f"+bdy_tot={P_rad_20+P_bdy_tot_20:.4e} GeV cm^-3 s^-1")
    print(f"    Planck CMB ceiling P_CMB^max = {P_cmb_fid:.4e} GeV cm^-3 s^-1 -> "
          f"max power share = {frac_pow_disc:.4f} (discrete-KN exact), {frac_pow_cont:.4f} (continuous)")
    assert 0.165 < frac_pow_disc < 0.175 and 0.150 < frac_pow_cont < 0.158

    # B2. 3D Cylindrical-Slab Primal-Dual LP (Theorem 2)
    E_g = np.geomspace(20.0, 1000.0, 120)
    Ep_g = np.geomspace(20.0, 1e5, 300)
    P_bud_fid = 0.5 * (0.4**2) * P_ANN_PLANCK
    prof_res = {}
    for prof in ["NFW", "Einasto", "Isothermal", "Uniform"]:
        out = solve_dm_lp(E_g, Ep_g, B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64,
                          profile=prof, power=2, P_budget=P_bud_fid)
        assert out["gap"] < 1e-13, f"Duality gap too large: {out['gap']}"
        prof_res[prof] = out
        print(f"  3D Halo LP [20-1000 GeV] ({prof:10s}, fiducial): alpha_DM^max = {out['alpha']:.4f} "
              f"(duality gap={out['gap']:.2e})")

    # Astrophysical uncertainty bracket
    out_strict = solve_dm_lp(E_g, Ep_g, B_uG=5.0, K10=0.36, delta=0.53, L_kpc=3.7,
                             profile="NFW", power=2, P_budget=0.5*(0.3**2)*P_ANN_PLANCK, E_s=1120.0)
    out_cons = solve_dm_lp(E_g, Ep_g, B_uG=3.0, K10=0.26, delta=0.43, L_kpc=6.0,
                           profile="Einasto", power=2, P_budget=0.5*(0.5**2)*P_ANN_PLANCK, E_s=630.0)
    assert out_strict["gap"] < 1e-13 and out_cons["gap"] < 1e-13
    assert out_cons["alpha"] < 0.45, "Extreme DM-favorable corner must remain strictly < 50%!"
    print(f"  Full Uncertainty Bracket [20-1000 GeV]: strict={out_strict['alpha']:.4f}, "
          f"fiducial(NFW)={prof_res['NFW']['alpha']:.4f}, extreme-DM-favorable={out_cons['alpha']:.4f}")
    print(f"  Guaranteed Minimum Astrophysical Primary Share (1 - alpha_DM^max): "
          f"fiducial={1-prof_res['NFW']['alpha']:.4f} (extreme-conservative>={1-out_cons['alpha']:.4f})")

    # Pointwise f_DM^max(E) & mixture table at key energies
    print("  Pointwise s-wave DM ceiling f_DM^max(E) (fiducial NFW, vs source / vs total):")
    for E_c in [20.0, 50.0, 100.0, 300.0, 500.0, 810.0, 1000.0]:
        idx = int(np.argmin(np.abs(E_g - E_c)))
        pd_i, ps_i, pt_i = phi_ams_lis(E_g[idx])
        print(f"    E={E_g[idx]:6.1f} GeV: f_sec(AMS-diff)={pd_i/pt_i:.3f}, "
              f"f_DM^max(src)={prof_res['NFW']['f_pt_src'][idx]:.3f}, "
              f"f_DM^max(tot)={prof_res['NFW']['f_pt_tot'][idx]:.3f}")

    # B3. Exact Discrete-KN vs Continuous-Loss Invariance of Broadband LP
    N_bol = 200
    Eg_b = np.geomspace(5.0, 5e4, N_bol)
    r_b = Eg_b[1] / Eg_b[0]; Elo_b = Eg_b / np.sqrt(r_b); Ehi_b = Eg_b * np.sqrt(r_b); dE_b = Ehi_b - Elo_b
    gx4, gw4 = np.polynomial.legendre.leggauss(4)
    M_disc = np.zeros((N_bol, N_bol)); M_cont = np.zeros((N_bol, N_bol))
    bt_b = b_tot_exact(Eg_b, 4.0); bs_b = b_syn(Eg_b, 4.0); bic_b = bt_b - bs_b
    M_disc[0, 0] = -bt_b[0] / dE_b[0]; M_cont[0, 0] = -bt_b[0] / dE_b[0]
    for j in range(1, N_bol):
        Ej = Eg_b[j]
        M_cont[j-1, j] = bt_b[j] / (Ej - Eg_b[j-1]); M_cont[j, j] = -M_cont[j-1, j]
        lo_i = Elo_b[:j][:, None]; hi_i = Ehi_b[:j][:, None]
        Ep_n = 0.5*(hi_i - lo_i)*gx4[None, :] + 0.5*(hi_i + lo_i); Ep_w = 0.5*(hi_i - lo_i)*gw4[None, :]
        W_ij = np.sum(Ep_w * K_IC_diff(Ej, Ep_n.ravel()).reshape(j, 4), axis=1)
        b_sub = bs_b[j] + max(bic_b[j] - np.sum((Ej - Eg_b[:j]) * W_ij), 0.0)
        M_disc[:j, j] = W_ij; M_disc[j-1, j] += b_sub / (Ej - Eg_b[j-1])
        M_disc[j, j] = -np.sum(M_disc[:j, j])
    loss_err_b = float(np.max(np.abs(np.array([np.sum((Eg_b[j]-Eg_b[:j])*M_disc[:j,j]) for j in range(1, N_bol)]) / bt_b[1:] - 1.0)))
    col_err_b = float(np.max(np.abs(np.sum(M_disc[:, 1:], axis=0))))
    assert loss_err_b < 1e-13 and col_err_b < 1e-20
    G_disc = linalg.solve_triangular(-M_disc, np.eye(N_bol), lower=False)
    G_cont = linalg.solve_triangular(-M_cont, np.eye(N_bol), lower=False)
    mb = (Eg_b >= 20.0) & (Eg_b <= 1000.0)
    _, ps_mb, _ = phi_ams_lis(Eg_b[mb])
    alphas_bol = []; pts300 = []; pts100 = []
    for Gm in [G_cont, G_disc]:
        Km = (C_CGS / (4*np.pi)) * (Gm[mb, :] / dE_b[mb, None])
        A_m = (Km * P_bud_fid) / (ps_mb[:, None] * (Eg_b * F_EFF_FLOOR)[None, :])
        NE_m, NP_m = A_m.shape
        co = np.zeros(NP_m + 1); co[-1] = -1.0
        Au = np.zeros((NE_m + 1, NP_m + 1)); Au[:NE_m, :NP_m] = -A_m; Au[:NE_m, -1] = 1.0; Au[NE_m, :NP_m] = 1.0
        bu = np.zeros(NE_m + 1); bu[NE_m] = 1.0
        rp = optimize.linprog(co, A_ub=Au, b_ub=bu, bounds=(0, None), method="highs")
        alphas_bol.append(-rp.fun)
        pts100.append(float(np.max(A_m[np.argmin(np.abs(Eg_b[mb] - 100.0)), :])))
        pts300.append(float(np.max(A_m[np.argmin(np.abs(Eg_b[mb] - 300.0)), :])))
    rel_inv = abs(alphas_bol[1] / alphas_bol[0] - 1.0)
    assert rel_inv < 0.005, f"Broadband discrete-KN invariance failed: {rel_inv}"
    assert pts100[1] > pts100[0] and pts300[1] > pts300[0]
    print(f"  Discrete-KN vs Continuous Broadband LP Invariance (N={N_bol}, loss_err={loss_err_b:.2e}):")
    print(f"    alpha_DM^max: cont={alphas_bol[0]:.4f}, discrete-KN={alphas_bol[1]:.4f} (diff={rel_inv:.3%})")
    print(f"    Pointwise peak enhancement: @100 GeV {pts100[0]:.3f}->{pts100[1]:.3f} (+{(pts100[1]/pts100[0]-1):.1%}), "
          f"@300 GeV {pts300[0]:.3f}->{pts300[1]:.3f} (+{(pts300[1]/pts300[0]-1):.1%})")

    # B4. Decaying DM & Velocity-Independent / p-Wave Halo Cross-Section Lower Bound
    out_dec_1e28 = solve_dm_lp(E_g, Ep_g, B_uG=4.0, K10=0.31, delta=0.48, L_kpc=4.64,
                               profile="NFW", power=1, P_budget=0.5 * 0.4 / 1.0e28, f_eff_floor=1.0)
    out_dec_cons = solve_dm_lp(E_g, Ep_g, B_uG=3.0, K10=0.26, delta=0.43, L_kpc=6.0,
                               profile="Einasto", power=1, P_budget=0.5 * 0.5 / 1.0e28, f_eff_floor=1.0, E_s=630.0)
    tau_req_fid = 1.0e28 * out_dec_1e28["alpha"]
    tau_req_cons = 1.0e28 * out_dec_cons["alpha"]
    sv_m_nfw = (P_ANN_PLANCK / F_EFF_FLOOR) / prof_res["NFW"]["alpha"]
    sv_m_ein = (P_ANN_PLANCK / F_EFF_FLOOR) / prof_res["Einasto"]["alpha"]
    assert 4.8e26 < tau_req_fid < 5.2e26 and out_dec_1e28["alpha"] < 0.06
    print(f"  Decaying DM 3D Halo LP [20-1000 GeV]:")
    print(f"    Required lifetime for 100% coverage: tau_req <= {tau_req_fid:.2e} s (fiducial NFW), "
          f"<= {tau_req_cons:.2e} s (extreme-DM-favorable)")
    print(f"    Max decaying DM share at tau=2e27 s: {tau_req_fid/2e27:.4f}; at tau=1e28 s: {out_dec_1e28['alpha']:.4f}; "
          f"at tau=5e28 s: {tau_req_fid/5e28:.4f}")
    print(f"  Velocity-Independent / p-Wave Halo Bound (100% coverage [20-1000 GeV]):")
    print(f"    eps_e+ * (<sv>_halo / m_chi) >= {sv_m_nfw:.3e} (NFW), >= {sv_m_ein:.3e} cm^3 s^-1 GeV^-1 (Einasto)")
    print(f"    At m=700 GeV (Einasto, eps_e+<=1): <sv>_halo >= {sv_m_ein*700:.2e} cm^3/s "
          f"({sv_m_ein*700/1.2e-26:.0f}x H.E.S.S. 2022 tau+tau- GC limit 1.2e-26)")
    print(f"    At m=1500 GeV (Einasto, eps_e+<=1): <sv>_halo >= {sv_m_ein*1500:.2e} cm^3/s "
          f"({sv_m_ein*1500/3.7e-26:.0f}x H.E.S.S. 2022 W+W- GC limit 3.7e-26)")

    # --- SECTION C: Part II — Exact Kramers-Moyal Straggling & Lv et al. (2024) Irregularity Test ---
    print("\n[C] PART II: KRAMERS-MOYAL KN STRAGGLING & Lv et al. (2024, 2402.15149) IRREGULARITY SUPPRESSION")
    print("  Exact Analytical Single-Cooling-Time KN Straggling Width (B=4 uG, Fang et al. 2021 ISRF):")
    ir_shares = {}
    for E_t in [30.0, 100.0, 300.0, 500.0, 810.0, 1000.0]:
        bt = b_tot_exact(E_t, 4.0); de = D_E_KN_exact(E_t)
        de_ir = D_E_KN_exact(E_t, isrf=[ISRF_FANG2021[1]])
        de_ou = D_E_KN_exact(E_t, isrf=ISRF_FANG2021[2:])
        rms = float(np.sqrt(2.0 * de / (E_t * bt)))
        ir_shares[E_t] = float(de_ir / de)
        print(f"    E={E_t:6.1f} GeV: sqrt(2 D_E/(E b_tot)) = {rms:.3f} | "
              f"D_E shares: Opt+UV={de_ou/de:.1%}, IR(30K)={de_ir/de:.1%}, CMB={1.0-(de_ou+de_ir)/de:.1%}")
    assert ir_shares[500.0] > 0.50 and ir_shares[1000.0] > 0.75

    # Comoving deterministic solver convergence (dxi = 5 kyr vs 2.5 kyr on B1055-52)
    sol_5 = build_comoving_solver(B_uG=4.0, E_min=150.0, E_max=3e4, dxi_kyr=5.0)
    assert sol_5["rel_err"] < 1e-13
    _, _, phi_tot_ams = phi_ams_lis(E_AMS_BINS)
    N_est = phi_tot_ams * DE_AMS
    N_est = N_est / N_est[np.argmin(np.abs(E_AMS_BINS - 30.0))] * 4500.0
    rel_err_20yr = np.sqrt(1.0 / (N_est * (20.0 / 6.5)) + 0.01**2)
    mask_hi = E_AMS_BINS >= 160.0
    Eb = E_AMS_BINS[mask_hi]; pb = phi_tot_ams[mask_hi]; eb = rel_err_20yr[mask_hi]

    print(f"\n  Deterministic Zero-Diffusion Comoving Discrete-KN Solver (dxi=5 kyr, N={sol_5['N']}, "
          f"mean-loss err={sol_5['rel_err']:.2e}):")
    kn_ratios = []
    for age_kyr, pname in [(535.0, "B1055-52 (535 kyr)"), (700.0, "700 kyr pulsar"), (1000.0, "1000 kyr pulsar")]:
        for mode in ["burst", "spindown"]:
            N_det, actual_age = evolve_comoving(sol_5, age_kyr, mode=mode)
            Em = sol_5["E_mid"][::-1]; Nm = N_det[::-1]
            b_det = np.array([np.trapezoid(np.interp(np.geomspace(EDGES_AMS[b], EDGES_AMS[b+1], 30), Em, Nm),
                                           np.geomspace(EDGES_AMS[b], EDGES_AMS[b+1], 30)) / DE_AMS[b]
                              for b in np.where(mask_hi)[0]])
            b_an_all, Emax_c = analytic_continuous_binned(actual_age, B_uG=4.0, mode=mode)
            b_an = b_an_all[mask_hi]
            phi_c = 0.50 * pb + (0.50 / np.max(b_an / pb)) * b_an
            phi_k = 0.50 * pb + (0.50 / np.max(b_det / pb)) * b_det
            I2_c, _, z2_c = compute_triplet_I2(Eb, phi_c, phi_c * eb)
            I2_k, _, z2_k = compute_triplet_I2(Eb, phi_k, phi_k * eb)
            r_I2 = I2_k / I2_c
            kn_ratios.append(r_I2)
            print(f"    {pname:18s} [{mode:8s}] Emax={Emax_c:5.1f} GeV: "
                  f"dI2_20yr(C/KN)={I2_c:5.2f}/{I2_k:5.2f} (KN/C={r_I2:.2f}x) | "
                  f"max_z2(C/KN)={z2_c:5.2f}/{z2_k:5.2f} (KN/C={z2_k/z2_c:.2f}x)")
    assert all(0.25 < r < 0.70 for r in kn_ratios), f"Unexpected KN/C ratio: {kn_ratios}"

    # Verify grid convergence dxi=5.0 vs dxi=2.5 kyr for B1055-52 burst
    sol_2p5 = build_comoving_solver(B_uG=4.0, E_min=150.0, E_max=3e4, dxi_kyr=2.5)
    N_b5, _ = evolve_comoving(sol_5, 535.0, mode="burst")
    N_b25, _ = evolve_comoving(sol_2p5, 535.0, mode="burst")
    b5 = np.array([np.trapezoid(np.interp(np.geomspace(EDGES_AMS[b], EDGES_AMS[b+1], 30), sol_5["E_mid"][::-1], N_b5[::-1]),
                                np.geomspace(EDGES_AMS[b], EDGES_AMS[b+1], 30)) / DE_AMS[b] for b in np.where(mask_hi)[0]])
    b25 = np.array([np.trapezoid(np.interp(np.geomspace(EDGES_AMS[b], EDGES_AMS[b+1], 30), sol_2p5["E_mid"][::-1], N_b25[::-1]),
                                 np.geomspace(EDGES_AMS[b], EDGES_AMS[b+1], 30)) / DE_AMS[b] for b in np.where(mask_hi)[0]])
    I2_5, _, _ = compute_triplet_I2(Eb, 0.5*pb + (0.5/np.max(b5/pb))*b5, (0.5*pb + (0.5/np.max(b5/pb))*b5)*eb)
    I2_25, _, _ = compute_triplet_I2(Eb, 0.5*pb + (0.5/np.max(b25/pb))*b25, (0.5*pb + (0.5/np.max(b25/pb))*b25)*eb)
    conv_err = abs(I2_5 / I2_25 - 1.0)
    assert conv_err < 0.01, f"Comoving solver convergence failed: {conv_err}"
    print(f"  Comoving Grid Convergence (B1055-52 burst, dxi=5.0 vs 2.5 kyr): "
          f"dI2={I2_5:.3f} vs {I2_25:.3f} (rel diff={conv_err:.2%})")

    # Independent Feynman-Kac Subordination: Coupled Two-Zone Diffusion + Discrete-KN MC
    E_tab = np.geomspace(5.0, 5e4, 80)
    y_lo = np.geomspace(1e-6, 0.5, 120); y_hi = 1.0 - np.geomspace(1e-6, 0.5, 120)[::-1]
    y_grid = np.concatenate([[0.0], y_lo[:-1], y_hi, [1.0]])
    y_sub = 0.5 * (y_grid[1:] - y_grid[:-1])[:, None] * gx4[None, :] + 0.5 * (y_grid[1:] + y_grid[:-1])[:, None]
    w_sub = 0.5 * (y_grid[1:] - y_grid[:-1])[:, None] * gw4[None, :]
    Lambda_irou = np.zeros(len(E_tab)); CDF_irou = np.zeros((len(E_tab), len(y_grid)))
    for i_e, E_v in enumerate(E_tab):
        dR = E_v * K_IC_diff(E_v, (E_v * (1.0 - y_sub)).ravel(), ISRF_FANG2021[1:]).reshape(y_sub.shape)
        pr = np.sum(w_sub * dR, axis=1)
        Lambda_irou[i_e] = np.sum(pr)
        CDF_irou[i_e, 1:] = np.cumsum(pr) / max(Lambda_irou[i_e], 1e-30)

    delta_sub = 0.48
    D2_100TeV_sub = 0.31 * KPC2_MYR_TO_CM2_S * (1e5 / 10.0)**delta_sub
    D1_100TeV_sub = 4.5e27
    E_fine_s = np.geomspace(1.0, 1e6, 4000); u_fs = np.log(E_fine_s); h_fs = (E_fine_s / 1e5)**delta_sub
    b_sc_s = b_syn(E_fine_s, 4.0) + b_IC_comp(E_fine_s, ISRF_FANG2021[0])
    b_tot_s = b_tot_exact(E_fine_s, 4.0)
    def _cum(ba):
        it = E_fine_s / ba; itau = E_fine_s * h_fs / ba
        Tc = np.zeros_like(E_fine_s); tauc = np.zeros_like(E_fine_s)
        Tc[:-1] = np.cumsum((0.5*(it[:-1]+it[1:])*np.diff(u_fs))[::-1])[::-1]
        tauc[:-1] = np.cumsum((0.5*(itau[:-1]+itau[1:])*np.diff(u_fs))[::-1])[::-1]
        return Tc, tauc
    T_sc_s, tau_sc_s = _cum(b_sc_s); T_tot_s, tau_tot_s = _cum(b_tot_s)
    tau_tab_s = np.geomspace(1e8, 1e14, 160); log_tau_tab_s = np.log(tau_tab_s)
    log_E_tab_s = np.log(E_tab)

    print("  Feynman-Kac Subordinated Coupled Two-Zone Diffusion + Discrete-KN (r_h=40 pc, E>=166 GeV, N=200k):")
    for lbl_fk, d_pc_s, age_s_k in [("B1055-52-like (d=250pc, 535kyr)", 250.0, 535.0),
                                    ("700kyr PSR    (d=300pc, 700kyr)", 300.0, 700.0)]:
        G_tab_s = np.array([two_zone_G_and_dGdr(d_pc_s, tv, 40.0, D1_100TeV_sub, D2_100TeV_sub, M_talbot=28)[0]
                            for tv in tau_tab_s])
        for mode_fk in ["burst", "spindown"]:
            rng = np.random.default_rng(123)
            N_p = 200000
            g1 = 1.0 - 1.7
            E0 = (150.0**g1 + rng.random(N_p) * (3e4**g1 - 150.0**g1))**(1.0 / g1)
            w0 = np.exp(-E0 / 1e4)
            if mode_fk == "burst":
                dt_all = np.full(N_p, age_s_k * KYR_S)
            else:
                cmax = 1.0 - 1.0 / (1.0 + age_s_k / 10.0)
                t_inj = 10.0 * (1.0 / (1.0 - rng.random(N_p) * cmax) - 1.0)
                dt_all = (age_s_k - t_inj) * KYR_S
            # Continuous 2-zone
            Ec = np.interp(np.interp(E0, E_fine_s, T_tot_s) + dt_all, T_tot_s[::-1], E_fine_s[::-1])
            tauc = np.maximum(np.interp(Ec, E_fine_s, tau_tot_s) - np.interp(E0, E_fine_s, tau_tot_s), 1e8)
            wc = w0 * np.interp(np.log(tauc), log_tau_tab_s, G_tab_s)
            # Discrete-KN 2-zone subordinated
            Ek = E0.copy(); tr = dt_all.copy(); ta = np.zeros(N_p)
            Lm = float(np.max(Lambda_irou)) * 1.05
            alive = tr > 0.0
            while np.any(alive):
                ix = np.where(alive)[0]
                dt = rng.exponential(1.0 / Lm, size=len(ix))
                hit = dt < tr[ix]; step = np.where(hit, dt, tr[ix])
                Ta = np.interp(Ek[ix], E_fine_s, T_sc_s); taua = np.interp(Ek[ix], E_fine_s, tau_sc_s)
                Es = np.interp(Ta + step, T_sc_s[::-1], E_fine_s[::-1])
                ta[ix] += np.maximum(np.interp(Es, E_fine_s, tau_sc_s) - taua, 0.0)
                ts = tr[ix] - step; chk = hit & (Es > 100.0)
                if np.any(chk):
                    ci = np.where(chk)[0]
                    acc = rng.random(len(ci)) < (np.interp(np.log(Es[ci]), log_E_tab_s, Lambda_irou) / Lm)
                    if np.any(acc):
                        al = ci[acc]; Ea = Es[al]
                        pos = np.clip(np.searchsorted(log_E_tab_s, np.log(Ea)) - 1, 0, len(E_tab) - 2)
                        uy = rng.random(len(Ea)); yd = np.empty(len(Ea))
                        for p in np.unique(pos):
                            m = (pos == p); yd[m] = np.interp(uy[m], CDF_irou[p], y_grid)
                        Es[al] = Ea * (1.0 - yd)
                Ek[ix] = Es; tr[ix] = np.where(hit & (Es > 100.0), ts, 0.0); alive = tr > 0.0
            wk = w0 * np.interp(np.log(np.maximum(ta, 1e8)), log_tau_tab_s, G_tab_s)
            Nc = (np.histogram(Ec, bins=EDGES_AMS, weights=wc)[0] / DE_AMS)[mask_hi]
            Nk = (np.histogram(Ek, bins=EDGES_AMS, weights=wk)[0] / DE_AMS)[mask_hi]
            ph_c = 0.50 * pb + (0.50 / np.max(Nc / pb)) * Nc
            ph_k = 0.50 * pb + (0.50 / np.max(Nk / pb)) * Nk
            I2c_fk, _, z2c_fk = compute_triplet_I2(Eb, ph_c, ph_c * eb)
            I2k_fk, _, z2k_fk = compute_triplet_I2(Eb, ph_k, ph_k * eb)
            assert I2k_fk < I2c_fk and I2k_fk < 1.2
            print(f"    {lbl_fk} [{mode_fk:8s}]: dI2_20yr(C/KN)={I2c_fk:.2f}/{I2k_fk:.2f} "
                  f"(KN/C={I2k_fk/I2c_fk:.2f}x) | max_z2(C/KN)={z2c_fk:.2f}/{z2k_fk:.2f}")

    # Non-central chi-square 20-year 3-sigma detection power collapse
    p_3sig = stats.norm.sf(3.0)
    print("  Non-Central Chi-Square 20-yr AMS-02 3-sigma Detection Rate (baseline 71% -> discrete-KN):")
    for k_dof in [12, 18, 25, 38]:
        th = stats.chi2.isf(p_3sig, df=k_dof)
        lam71 = optimize.brentq(lambda lam: stats.ncx2.sf(th, df=k_dof, nc=lam) - 0.71, 0.1, 200.0)
        p_lo = stats.ncx2.sf(th, df=k_dof, nc=0.35 * lam71)
        p_mid = stats.ncx2.sf(th, df=k_dof, nc=0.50 * lam71)
        p_hi = stats.ncx2.sf(th, df=k_dof, nc=0.60 * lam71)
        assert p_lo < 0.12 and p_hi < 0.35
        print(f"    dof={k_dof:2d} (lam_cont={lam71:5.2f}): R=0.35->{p_lo:.1%}, R=0.50->{p_mid:.1%}, R=0.60->{p_hi:.1%}")

    # --- SECTION D: Part III — Two-Zone Diffusion Verification & Joint Multi-Messenger Fit ---
    print("\n[D] PART III: TWO-ZONE PULSAR HALOS, H.E.S.S. 2024 CEILING, & JOINT AMS-02 MIXTURE FIT")
    # Verify Talbot Laplace inversion vs 1-zone exact Gaussian AND vs Crank-Nicolson radial PDE
    D2_chk = 1.0e29; D1_chk = 1.0e27; tau_chk = 200.0 * KYR_S
    G1z_t, dG1z_t = two_zone_G_and_dGdr(250.0, tau_chk, 50.0, D2_chk, D2_chk)
    D2_pc = D2_chk / PC2_S_TO_CM2_S
    G1z_ex = (4*np.pi*D2_pc*tau_chk)**(-1.5) * np.exp(-250.0**2 / (4*D2_pc*tau_chk))
    dG1z_ex = G1z_ex * (-250.0 / (2*D2_pc*tau_chk))
    err_1z = max(abs(G1z_t/G1z_ex - 1.0), abs(dG1z_t/dG1z_ex - 1.0))
    G2z_t, _ = two_zone_G_and_dGdr(250.0, tau_chk, 50.0, D1_chk, D2_chk)
    G2z_cn = crank_nicolson_twozone(250.0, tau_chk, 50.0, D1_chk, D2_chk)
    err_2z = abs(G2z_t / G2z_cn - 1.0)
    assert err_1z < 1e-9 and err_2z < 1e-3
    print(f"  Two-Zone Talbot Inversion Verified: 1-zone rel_err={err_1z:.2e}, "
          f"2-zone (D1=D2/100) vs Crank-Nicolson PDE rel_diff={err_2z:.2e}")

    # Geminga double-edged two-zone filtering (AMS-02 enhancement vs H.E.S.S. 2024 TeV suppression)
    delta_fid = 0.48
    D2_10 = 0.31 * KPC2_MYR_TO_CM2_S
    D2_100TeV = D2_10 * (1e5 / 10.0)**delta_fid
    E_f = np.geomspace(1.0, 1e6, 5000); u_f = np.log(E_f); b_f = b_tot_exact(E_f, 4.0); h_f = (E_f / 1e5)**delta_fid
    T_cum = np.zeros_like(E_f); tau_cum = np.zeros_like(E_f)
    T_cum[:-1] = np.cumsum((0.5*(E_f[:-1]/b_f[:-1] + E_f[1:]/b_f[1:])*np.diff(u_f))[::-1])[::-1]
    tau_cum[:-1] = np.cumsum((0.5*(E_f[:-1]*h_f[:-1]/b_f[:-1] + E_f[1:]*h_f[1:]/b_f[1:])*np.diff(u_f))[::-1])[::-1]

    def psr_template(E_arr, d_pc, tc_kyr, edot, d1, rh_pc, gamma_inj=1.7, tau0_kyr=10.0, E_cut=1e5):
        t_age_s = max(tc_kyr - tau0_kyr, 1.0) * KYR_S; tau0_s = tau0_kyr * KYR_S
        L0 = (edot / GEV_TO_ERG) * (tc_kyr / tau0_kyr)**2
        eg = np.geomspace(0.1, 1e6, 2000)
        nQ = np.trapezoid(eg**2 * eg**(-gamma_inj) * np.exp(-eg / E_cut), np.log(eg))
        dt_e = np.concatenate([[0.0], np.geomspace(1e-4 * t_age_s, t_age_s, 50)])
        dt_m = 0.5*(dt_e[:-1] + dt_e[1:]); dt_w = np.diff(dt_e)
        Lt = L0 / (1.0 + (t_age_s - dt_m) / tau0_s)**2
        ph = np.zeros(len(E_arr)); dph = np.zeros(len(E_arr)); ba = b_tot_exact(E_arr, 4.0)
        for i, E in enumerate(E_arr):
            TE = float(np.interp(E, E_f, T_cum)); tauE = float(np.interp(E, E_f, tau_cum))
            sv = 0.0; dsv = 0.0
            for k in range(len(dt_m)):
                T0 = TE - dt_m[k]
                if T0 <= 0:
                    continue
                E0 = float(np.interp(T0, T_cum[::-1], E_f[::-1]))
                if E0 > 9e5:
                    continue
                teff = tauE - float(np.interp(E0, E_f, tau_cum))
                if teff <= 0:
                    continue
                if rh_pc <= 0.0:
                    D2p = D2_100TeV / PC2_S_TO_CM2_S
                    G = (4*np.pi*D2p*teff)**(-1.5) * np.exp(-d_pc**2 / (4*D2p*teff))
                    dG = G * (-d_pc / (2*D2p*teff))
                else:
                    G, dG = two_zone_G_and_dGdr(d_pc, teff, rh_pc, d1, D2_100TeV, M_talbot=28)
                if G <= 0:
                    continue
                wt = dt_w[k] * (float(np.interp(E0, E_f, b_f)) / ba[i]) * 0.5 * Lt[k] * (E0**(-gamma_inj)*np.exp(-E0/E_cut)/nQ)
                sv += wt * (G / PC_CM**3); dsv += wt * (dG / PC_CM**3)
            ph[i] = (C_CGS / (4*np.pi)) * sv; dph[i] = (C_CGS / (4*np.pi)) * dsv
        return ph, dph

    E_diag = np.array([300.0, 810.0, 2000.0, 5000.0, 10000.0])
    _, ps_diag, _ = phi_ams_lis(E_diag)
    phi_hess_diag = (150.0 * (E_diag[2:] / 1000.0)**(3.0 - 4.49) / E_diag[2:]**3) * 1e-4
    gem_1z, _ = psr_template(E_diag, 250.0, 342.0, 3.25e34, 4.5e27, 0.0)
    gem_50, _ = psr_template(E_diag, 250.0, 342.0, 3.25e34, 4.5e27, 50.0)
    gem_70, _ = psr_template(E_diag, 250.0, 342.0, 3.25e34, 4.5e27, 70.0)
    enh_810 = gem_50[1] / gem_1z[1]
    sup_hess_50 = np.max(2*0.10*gem_1z[2:]/phi_hess_diag) / np.max(2*0.10*gem_50[2:]/phi_hess_diag)
    sup_hess_70 = np.max(2*0.10*gem_1z[2:]/phi_hess_diag) / np.max(2*0.10*gem_70[2:]/phi_hess_diag)
    assert enh_810 > 4.0 and sup_hess_50 > 4.5 and sup_hess_70 > 25.0
    print(f"  Geminga Double-Edged Two-Zone Filtering (eta=0.10, D1(100TeV)=4.5e27 cm^2/s):")
    print(f"    r_h=50 pc vs 1-zone: 810 GeV AMS-02 flux ENHANCED {enh_810:.2f}x ({0.10*gem_1z[1]/ps_diag[1]:.3f}->{0.10*gem_50[1]/ps_diag[1]:.3f}), "
          f"2-10 TeV H.E.S.S. ratio SUPPRESSED {sup_hess_50:.2f}x ({np.max(2*0.10*gem_1z[2:]/phi_hess_diag):.3f}->{np.max(2*0.10*gem_50[2:]/phi_hess_diag):.3f})")
    print(f"    r_h=70 pc vs 1-zone: 810 GeV AMS-02 flux ENHANCED {gem_70[1]/gem_1z[1]:.2f}x, "
          f"2-10 TeV H.E.S.S. ratio SUPPRESSED {sup_hess_70:.1f}x")

    # Joint secondary + local 3 two-zone pulsars + Galactic PWN disk continuum fit
    def galactic_pwn_disk(E_arr, gamma_bg, E_cut_bg, L_kpc=4.64, h_disk=0.1):
        out = np.zeros(len(E_arr))
        for i, E in enumerate(E_arr):
            eg = np.geomspace(E, 5e4, 200)
            q = eg**(-gamma_bg) * np.exp(-eg / E_cut_bg)
            lam_kpc = np.sqrt(np.maximum(4.0 * D2_100TeV * (float(np.interp(E, E_f, tau_cum)) - np.interp(eg, E_f, tau_cum)), 1e34)) / KPC_CM
            s2 = lam_kpc**2 + 2.0 * h_disk**2
            gz = sum((1.0 if n % 2 == 0 else -1.0) * np.exp(-(2.0*n*L_kpc)**2 / s2) / np.sqrt(np.pi * s2) for n in range(-4, 5))
            out[i] = (1.0 / b_tot_exact(E, 4.0)) * np.trapezoid(eg * q * gz, np.log(eg))
        return out / (out[np.argmin(np.abs(E_arr - 100.0))] * 1e5)

    E_fit = np.geomspace(10.0, 1000.0, 45)
    E_ext = np.concatenate([E_fit, np.array([2000.0, 5000.0, 10000.0])])
    phi_d_fit, phi_s_fit, phi_tot_fit = phi_ams_lis(E_fit)
    p_gem, dp_gem = psr_template(E_ext, 250.0, 342.0, 3.25e34, 4.5e27, 50.0, gamma_inj=1.7)
    p_mon, dp_mon = psr_template(E_ext, 288.0, 111.0, 3.80e34, 3.2e27, 45.0, gamma_inj=1.7)
    p_b10, dp_b10 = psr_template(E_ext, 250.0, 535.0, 3.00e34, 4.5e27, 45.0, gamma_inj=1.7)

    def fit_obj(params):
        p_bg = galactic_pwn_disk(E_ext, params[0], np.exp(params[1]))
        X = np.column_stack([p_gem[:45], p_mon[:45], p_b10[:45], p_bg[:45]])
        return optimize.lsq_linear(X / phi_s_fit[:, None], np.ones(45),
                                   bounds=([0.05, 0.05, 0.05, 0.0], [0.25, 0.25, 0.25, np.inf])).cost

    opt = optimize.minimize(fit_obj, [1.80, np.log(1020.0)], bounds=[(1.3, 2.3), (np.log(400.0), np.log(1e4))])
    g_bg_opt, Ec_bg_opt = float(opt.x[0]), float(np.exp(opt.x[1]))
    p_bg = galactic_pwn_disk(E_ext, g_bg_opt, Ec_bg_opt)
    X = np.column_stack([p_gem[:45], p_mon[:45], p_b10[:45], p_bg[:45]])
    res_ls = optimize.lsq_linear(X / phi_s_fit[:, None], np.ones(45),
                                 bounds=([0.05, 0.05, 0.05, 0.0], [0.25, 0.25, 0.25, np.inf]))
    egem, emon, eb10, cbg = res_ls.x
    phi_prim = egem*p_gem + emon*p_mon + eb10*p_b10 + cbg*p_bg
    phi_tot_m = phi_d_fit + phi_prim[:45]
    rms_res = float(np.sqrt(np.mean((phi_tot_m / phi_tot_fit - 1.0)**2)))
    max_res = float(np.max(np.abs(phi_tot_m / phi_tot_fit - 1.0)))
    E_h = E_ext[45:]
    phi_h = (150.0 * (E_h / 1000.0)**(3.0 - 4.49) / E_h**3) * 1e-4
    hess_max = float(np.max((2.0 * phi_prim[45:]) / phi_h))
    gem_1TeV_share = float((egem * p_gem[44]) / phi_tot_m[44])

    dips = []
    for E_d in [20.0, 100.0, 300.0, 810.0]:
        idx = int(np.argmin(np.abs(E_fit - E_d)))
        D2_E = D2_10 * (E_fit[idx] / 10.0)**delta_fid
        gsum = (egem*abs(dp_gem[idx]) + emon*abs(dp_mon[idx]) + eb10*abs(dp_b10[idx])) / PC_CM
        dips.append((float(E_fit[idx]), float((3.0 * D2_E / C_CGS) * gsum / phi_tot_m[idx])))

    assert rms_res < 0.01 and max_res < 0.02
    assert hess_max < 1.0 and gem_1TeV_share < 0.20
    assert all(d < AMS_DIPOLE_LIM for _, d in dips)
    print(f"  Joint Secondary + Two-Zone Local Pulsars + Galactic PWN Fit [10-1000 GeV]:")
    print(f"    eta_Gem={egem:.3f}, eta_Mon={emon:.3f}, eta_B1055={eb10:.3f} | "
          f"GalPWN gamma_bg={g_bg_opt:.3f}, E_cut={Ec_bg_opt:.0f} GeV")
    print(f"    AMS-02 flux residual: RMS={rms_res:.2%}, max={max_res:.2%} | "
          f"Geminga share @1 TeV={gem_1TeV_share:.1%} (<=20% Di Mauro+19)")
    print(f"    H.E.S.S. 2024 (2-10 TeV) max (e++e-)/HESS = {hess_max:.3f} (<1.0 PASS)")
    print("    Dipole anisotropy upper bound (<0.019 PASS): " +
          ", ".join([f"@{e:.0f}GeV={d:.4f}" for e, d in dips]))

    # Global Galactic PWN pair power density sanity check
    P_pair_ams = 2.0 * (P_rad_20 + P_bdy_tot_20)
    V_halo = np.pi * (12.0 * KPC_CM)**2 * (2.0 * 4.64 * KPC_CM)
    P_psr_gal = ((1.0 / (50.0 * YR_S)) * 0.10 * (1e49 / GEV_TO_ERG)) / V_halo
    print(f"  Global Galactic PWN Energy Budget: P_PSR/P_AMS = {P_psr_gal/P_pair_ams:.2f} "
          f"(only eta_eff={0.10*P_pair_ams/P_psr_gal:.2%} needed above 20 GeV)")

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY! Total runtime: {time.time()-t_start:.1f}s")
    print("=" * 84)


if __name__ == "__main__":
    main()
