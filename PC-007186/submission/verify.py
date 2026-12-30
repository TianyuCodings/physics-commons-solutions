#!/usr/bin/env python3
"""
Self-contained verification script for PC-007186 (PC-7186):
Hyperon ^1S_0 pairing gaps with coupled multi-component Matsubara-RPA medium
polarization, and their self-consistent effects on neutron-star neutrino cooling,
r-mode instability windows, and binary neutron-star inspiral bulk-viscous heating.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access.
"""
import os
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import interp1d, RegularGridInterpolator
from scipy.optimize import brentq, root
from scipy.special import roots_legendre

# =============================================================================
# 1. PHYSICAL CONSTANTS & PUBLISHED MODEL PARAMETERS
# =============================================================================
HBARC = 197.3269804            # MeV fm
ALPHA_EM = 1.0 / 137.035999
G_CGS = 6.67430e-8             # cm^3 g^-1 s^-2
C_CGS = 2.99792458e10          # cm s^-1
M_SUN = 1.98847e33             # g
MEV_TO_ERG = 1.602176634e-6
FM3_TO_CM3 = 1e-39
MEV_FM3_TO_DYN_CM2 = MEV_TO_ERG / FM3_TO_CM3
MEV_FM3_TO_G_CM3 = MEV_FM3_TO_DYN_CM2 / (C_CGS**2)
KB_MEV = 8.617333262e-11       # MeV K^-1
HBAR_CGS = 1.054571817e-27     # erg s
RHO0_CGS = 2.8e14              # g cm^-3 (Ofengeim et al. 2019 normalization)
M_E = 0.51099895               # MeV
M_MU = 105.6583755             # MeV

# FSU2H parameters (Tolos, Centelles & Ramos 2017, arXiv:1708.08681 Table 1)
FSU2H_PARAMS = dict(
    m_N=939.0, m_sigma=497.479, m_omega=782.500, m_rho=763.000, m_phi=1020.0,
    g_sN=np.sqrt(102.7200), g_wN=np.sqrt(169.5315), g_rN=np.sqrt(197.2692),
    kappa=4.0014, lam=-0.013298, zeta=0.008, Lam_w=0.045,
)

# Baryon octet: (name, mass_MeV, charge, I3, x_omega, x_rho, x_phi[units of g_wN])
BARYONS = [
    ("n",    939.0,    0, -0.5, 1.0,     1.0, 0.0),
    ("p",    939.0,    1, +0.5, 1.0,     1.0, 0.0),
    ("Lam",  1115.683, 0,  0.0, 2.0/3.0, 0.0, -0.8*np.sqrt(2.0)/3.0),
    ("Sigm", 1197.449,-1, -1.0, 2.0/3.0, 1.0, -np.sqrt(2.0)/3.0),
    ("Sig0", 1192.642, 0,  0.0, 2.0/3.0, 1.0, -np.sqrt(2.0)/3.0),
    ("Sigp", 1189.370, 1, +1.0, 2.0/3.0, 1.0, -np.sqrt(2.0)/3.0),
    ("Xim",  1321.710,-1, -0.5, 1.0/3.0, 1.0, -2.0*np.sqrt(2.0)/3.0),
    ("Xi0",  1314.860, 0, +0.5, 1.0/3.0, 1.0, -2.0*np.sqrt(2.0)/3.0),
]

# Wang & Shen (2010, arXiv:1002.0204 Table 1) 3-Gaussian Lambda-Lambda ^1S_0 potentials
WS2010_BETAS = np.array([1.342, 0.777, 0.350])
WS2010_POTS = {
    "ESC00":  np.array([-21.49, -456.6, 9324.0]),
    "ND1":    np.array([-21.92, -283.5, 4745.0]),
    "ND2":    np.array([-21.49, -379.1, 9324.0]),
    "NSC97e": np.array([-21.49, -207.1, 9324.0]),
}

# HAL QCD (2020, Sasaki et al. arXiv:1912.08630 Table 2) lattice-QCD Lambda-Lambda ^1S_0
HALQCD_LL = {
    "t11": dict(a1=1466.4, b1=0.160, a2=407.1, b2=0.366, lam2=-170.3, rho2=0.918, mpi=146.0/HBARC),
    "t12": dict(a1=1486.7, b1=0.156, a2=418.2, b2=0.367, lam2=-160.0, rho2=0.929, mpi=146.0/HBARC),
    "t13": dict(a1=1338.0, b1=0.143, a2=560.7, b2=0.322, lam2=-176.2, rho2=1.033, mpi=146.0/HBARC),
}

# ESC08c Xi-Xi ^1S_0 Yukawa (Garcilazo, Valcarce & Vijande 2016, arXiv:1608.05192 Table 1)
ESC08C_XIXI = dict(A=155.0, muA=1.75, B=490.0, muB=5.60)

# Ofengeim et al. (2019, arXiv:1911.08407 Table 3) non-leptonic weak matrix factors
OFENGEIM_W = {
    "npLp": (1.1,   None, None, None),
    "nnLn": (0.48,  None, None, None),
    "nLLL": (0.38,  0.37, 0.87, 2.0),
    "nXLX": (0.068, None, None, None),
    "LnXp": (0.9,   None, None, None),
}

# =============================================================================
# 2. FSU2H RMF EOS & EXACT THERMODYNAMIC LANDAU-MIGDAL MATRIX
# =============================================================================
def scalar_density(kf, mstar):
    if kf <= 0.0:
        return 0.0
    ef = np.sqrt(kf*kf + mstar*mstar)
    return (mstar / (2.0 * np.pi**2)) * (kf * ef - mstar*mstar * np.log((kf + ef) / mstar))

def energy_density_fermi(kf, mstar):
    if kf <= 0.0:
        return 0.0
    ef = np.sqrt(kf*kf + mstar*mstar)
    return (1.0 / (8.0 * np.pi**2)) * (kf * ef * (2.0*kf*kf + mstar*mstar) - mstar**4 * np.log((kf + ef) / mstar))

def pressure_fermi(kf, mstar):
    if kf <= 0.0:
        return 0.0
    ef = np.sqrt(kf*kf + mstar*mstar)
    return (1.0 / (24.0 * np.pi**2)) * (kf * ef * (2.0*kf*kf - 3.0*mstar*mstar) + 3.0*mstar**4 * np.log((kf + ef) / mstar))

def d_nscalar_dmstar(kf_MeV, mstar_MeV):
    if kf_MeV <= 1e-8:
        return 0.0
    x = kf_MeV / mstar_MeV
    if x < 1e-2:
        return (kf_MeV**5) / (5.0 * np.pi**2 * mstar_MeV**3) * (1.0 - (15.0/14.0)*x**2)
    ef = np.sqrt(kf_MeV**2 + mstar_MeV**2)
    return (1.0 / (2.0 * np.pi**2)) * ((kf_MeV**3 + 3.0*kf_MeV*mstar_MeV**2)/ef - 3.0*mstar_MeV**2 * np.log((kf_MeV + ef)/mstar_MeV))

def make_model(x_s_Lam=0.611, x_s_Sig=0.4609, x_s_Xi=0.316, x_r_Sig=2.0):
    p = dict(FSU2H_PARAMS)
    xs_map = {"n": 1.0, "p": 1.0, "Lam": x_s_Lam, "Sigm": x_s_Sig, "Sig0": x_s_Sig, "Sigp": x_s_Sig, "Xim": x_s_Xi, "Xi0": x_s_Xi}
    species = []
    for name, mass, q, I3, xw, xr, xphi in BARYONS:
        xr_use = x_r_Sig if name == "Sigm" else xr
        species.append(dict(
            name=name, m=mass, q=q, I3=I3,
            xs=xs_map[name], xw=xw, xr=xr_use, xphi=xphi
        ))
    return p, species

def solve_beta_eq(nb_fm3, model, guess=None):
    p, species = model
    nb = nb_fm3 * HBARC**3
    if guess is None:
        xs = nb_fm3 / 0.1505
        guess = np.array([min(450.0, 260.0*xs**0.5), 250.0*xs**0.8, -15.0*xs**0.4, -5.0, 950.0+150.0*xs, 100.0*xs**0.4])

    def unpack(x):
        S, W, R, Phi, mu_n, mu_e = x
        kfs = np.zeros(len(species)); ns = np.zeros(len(species))
        n_sc = np.zeros(len(species)); mstars = np.zeros(len(species))
        for i, sp in enumerate(species):
            ms = max(10.0, sp["m"] - sp["xs"]*S)
            mstars[i] = ms
            ef_star = (mu_n - sp["q"]*mu_e) - sp["xw"]*W - sp["xr"]*sp["I3"]*R - sp["xphi"]*Phi
            if ef_star > ms:
                kf = np.sqrt(ef_star*ef_star - ms*ms)
                kfs[i] = kf; ns[i] = kf**3 / (3.0*np.pi**2); n_sc[i] = scalar_density(kf, ms)
        kfe = np.sqrt(max(0.0, mu_e*mu_e - M_E*M_E)) if mu_e > M_E else 0.0
        ne = kfe**3 / (3.0*np.pi**2)
        kfmu = np.sqrt(max(0.0, mu_e*mu_e - M_MU*M_MU)) if mu_e > M_MU else 0.0
        nmu = kfmu**3 / (3.0*np.pi**2)
        return S, W, R, Phi, mu_n, mu_e, kfs, ns, n_sc, mstars, kfe, ne, kfmu, nmu

    def res(x):
        S, W, R, Phi, mu_n, mu_e, kfs, ns, n_sc, mstars, kfe, ne, kfmu, nmu = unpack(x)
        s_xs = sum(sp["xs"]*n_sc[i] for i, sp in enumerate(species))
        s_xw = sum(sp["xw"]*ns[i] for i, sp in enumerate(species))
        s_xr = sum(sp["xr"]*sp["I3"]*ns[i] for i, sp in enumerate(species))
        s_xp = sum(sp["xphi"]*ns[i] for i, sp in enumerate(species))
        sc = max(nb, 1e6)
        return np.array([
            ((p["m_sigma"]**2/p["g_sN"]**2)*S + 0.5*p["kappa"]*S**2 + (p["lam"]/6.0)*S**3 - s_xs)/sc,
            ((p["m_omega"]**2/p["g_wN"]**2)*W + (p["zeta"]/6.0)*W**3 + 2.0*p["Lam_w"]*W*R**2 - s_xw)/sc,
            ((p["m_rho"]**2/p["g_rN"]**2)*R + 2.0*p["Lam_w"]*R*W**2 - s_xr)/sc,
            ((p["m_phi"]**2/p["g_wN"]**2)*Phi - s_xp)/sc,
            (np.sum(ns) - nb)/sc,
            (sum(sp["q"]*ns[i] for i, sp in enumerate(species)) - ne - nmu)/sc,
        ])

    sol = root(res, guess, method="hybr", tol=1e-13)
    if not sol.success or np.max(np.abs(res(sol.x))) > 1e-9:
        sol = root(res, guess, method="lm", tol=1e-13)
    assert np.max(np.abs(res(sol.x))) < 1e-8
    S, W, R, Phi, mu_n, mu_e, kfs, ns, n_sc, mstars, kfe, ne, kfmu, nmu = unpack(sol.x)

    eps_b = sum(energy_density_fermi(kfs[i], mstars[i]) for i in range(len(species)))
    eps_l = energy_density_fermi(kfe, M_E) + energy_density_fermi(kfmu, M_MU)
    eps_m = (0.5*(p["m_sigma"]**2/p["g_sN"]**2)*S**2 + (p["kappa"]/6.0)*S**3 + (p["lam"]/24.0)*S**4
             + 0.5*(p["m_omega"]**2/p["g_wN"]**2)*W**2 + (p["zeta"]/8.0)*W**4
             + 0.5*(p["m_rho"]**2/p["g_rN"]**2)*R**2 + 3.0*p["Lam_w"]*W**2*R**2
             + 0.5*(p["m_phi"]**2/p["g_wN"]**2)*Phi**2)
    eps = (eps_b + eps_l + eps_m) / HBARC**3

    P_b = sum(pressure_fermi(kfs[i], mstars[i]) for i in range(len(species)))
    P_l = pressure_fermi(kfe, M_E) + pressure_fermi(kfmu, M_MU)
    P_m = (-0.5*(p["m_sigma"]**2/p["g_sN"]**2)*S**2 - (p["kappa"]/6.0)*S**3 - (p["lam"]/24.0)*S**4
           + 0.5*(p["m_omega"]**2/p["g_wN"]**2)*W**2 + (p["zeta"]/24.0)*W**4
           + 0.5*(p["m_rho"]**2/p["g_rN"]**2)*R**2 + p["Lam_w"]*W**2*R**2
           + 0.5*(p["m_phi"]**2/p["g_wN"]**2)*Phi**2)
    P = (P_b + P_l + P_m) / HBARC**3
    assert abs((eps + P) - mu_n * nb_fm3) / (eps + P) < 1e-7

    return dict(
        x=sol.x, nb=nb_fm3, eps=eps, P=P, mu_n=mu_n, mu_e=mu_e,
        S=S, W=W, R=R, Phi=Phi, kfs_fm=kfs/HBARC,
        y={sp["name"]: ns[i]/nb for i, sp in enumerate(species)},
        ye=ne/nb, ymu=nmu/nb,
        mstar={sp["name"]: mstars[i] for i, sp in enumerate(species)},
        Efstar={sp["name"]: np.sqrt(kfs[i]**2 + mstars[i]**2) for i, sp in enumerate(species)},
        kfe_fm=kfe/HBARC, kfmu_fm=kfmu/HBARC,
    )

def compute_rmf_landau_f0(state, model):
    """Exact thermodynamic RMF Landau-Migdal matrix f_ab(q=0) = dmu_a/dn_b - delta_ab/nu_a [MeV fm^3]."""
    p, species = model
    active = [i for i, sp in enumerate(species) if state["kfs_fm"][i] > 1e-5]
    N = len(active)
    names = [species[i]["name"] for i in active]
    kfs_fm = np.array([state["kfs_fm"][i] for i in active])
    kfs_MeV = kfs_fm * HBARC
    mstars = np.array([state["mstar"][nm] for nm in names])
    Efstars = np.sqrt(kfs_MeV**2 + mstars**2)
    nu_fm = (kfs_MeV * Efstars / (np.pi**2)) / (HBARC**3)

    xs = np.array([species[i]["xs"] for i in active])
    xw = np.array([species[i]["xw"] for i in active])
    xrI = np.array([species[i]["xr"] * species[i]["I3"] for i in active])
    xphi = np.array([species[i]["xphi"] for i in active])
    v_s = xs * (mstars / Efstars)
    V_wr = np.column_stack([xw, xrI])

    S, W, R = state["S"], state["W"], state["R"]
    Cs_sum = sum(xs[a]**2 * d_nscalar_dmstar(kfs_MeV[a], mstars[a]) for a in range(N))
    M_sig2 = (p["m_sigma"]**2 / p["g_sN"]**2) + p["kappa"]*S + 0.5*p["lam"]*S**2 + Cs_sum
    M_w2   = (p["m_omega"]**2 / p["g_wN"]**2) + 0.5*p["zeta"]*W**2 + 2.0*p["Lam_w"]*R**2
    M_r2   = (p["m_rho"]**2   / p["g_rN"]**2) + 2.0*p["Lam_w"]*W**2
    M_wr   = 4.0 * p["Lam_w"] * W * R
    inv_wr = np.array([[M_r2, -M_wr], [-M_wr, M_w2]]) / (M_w2 * M_r2 - M_wr**2)
    M_phi2 = p["m_phi"]**2 / p["g_wN"]**2

    f0 = (-np.outer(v_s, v_s)/M_sig2 + V_wr @ inv_wr @ V_wr.T + np.outer(xphi, xphi)/M_phi2) * (HBARC**3)
    return active, names, f0, nu_fm, kfs_fm

# =============================================================================
# 3. YY ^1S_0 POTENTIALS, RETARDED MATSUBARA-RPA POLARIZATION & KHODEL BCS SOLVER
# =============================================================================
_R_X1, _R_W1 = roots_legendre(72)
_R_X2, _R_W2 = roots_legendre(72)
_RAD_R = np.concatenate([1.0*(_R_X1 + 1.0), 2.0 + 8.0*(_R_X2 + 1.0)])
_RAD_W = np.concatenate([1.0*_R_W1, 8.0*_R_W2])

def V0_gaussian_mat(k, kp, vs, betas):
    K = k[:, None]; KP = kp[None, :]; KK = K * KP
    res = np.zeros_like(KK)
    for v, b in zip(vs, betas):
        x = 0.5 * b * b * KK
        ratio = np.where(x > 1e-8, np.sinh(x) / np.where(x > 1e-8, x, 1.0), 1.0 + x*x/6.0)
        res += v * (np.sqrt(np.pi) * b**3 / 4.0) * np.exp(-0.25*b*b*(K*K + KP*KP)) * ratio
    return res

def V0_yukawa_mat(k, kp, A, muA, B, muB):
    K = k[:, None]; KP = kp[None, :]; KK = K * KP
    def term(C, mu):
        den = (K - KP)**2 + mu*mu
        u = 4.0 * KK / den
        ratio = np.where(u > 1e-8, np.log1p(u) / np.where(u > 1e-8, u, 1.0), 1.0 - 0.5*u + u*u/3.0)
        return C * ratio / den
    return -term(A, muA) + term(B, muB)

def V0_halqcd_LL_mat(k, kp, tag="t12"):
    p = HALQCD_LL[tag]
    V_g = V0_gaussian_mat(k, kp, [p["a1"], p["a2"]], [p["b1"], p["b2"]])
    r = _RAD_R
    Vy2 = p["lam2"] * ((1.0 - np.exp(-(r/p["rho2"])**2)) * np.exp(-p["mpi"]*r) / r)**2
    kr = k[:, None] * r[None, :]
    j0_k = np.where(kr > 1e-8, np.sin(kr) / np.where(kr > 1e-8, kr, 1.0), 1.0 - kr*kr/6.0)
    kpr = kp[:, None] * r[None, :]
    j0_kp = np.where(kpr > 1e-8, np.sin(kpr) / np.where(kpr > 1e-8, kpr, 1.0), 1.0 - kpr*kpr/6.0)
    return V_g + (j0_k * (_RAD_W * r**2 * Vy2)[None, :]) @ j0_kp.T

def compute_scattering_length(V_r_func, mass_MeV):
    pref = mass_MeV / (HBARC**2)
    sol = solve_ivp(lambda r, y: [y[1], pref * V_r_func(r) * y[0]], (1e-5, 25.0), [1e-5, 1.0], rtol=1e-10, atol=1e-12, max_step=0.05)
    return float(sol.t[-1] - sol.y[0, -1] / sol.y[1, -1])

def lindhard_matsubara(q_fm, Omega_MeV, kf_fm, Ef_star_MeV):
    q, Om = np.broadcast_arrays(np.asarray(q_fm, dtype=float), np.asarray(Omega_MeV, dtype=float))
    if kf_fm < 1e-8:
        return np.zeros_like(q, dtype=float)
    vF = (HBARC * kf_fm) / Ef_star_MeV
    x = q / kf_fm
    y = Om / (HBARC * kf_fm * vF)
    out = np.zeros_like(x)
    small_x = x < 1e-4
    if np.any(small_x):
        xs = x[small_x]; ys = y[small_x]
        u = np.where(xs > 1e-15, ys / np.where(xs > 1e-15, xs, 1.0), np.where(ys > 0.0, 1e30, 0.0))
        val = np.empty_like(u)
        ml = u < 1e-6; mh = u > 1e3; mm = (~ml) & (~mh)
        val[ml] = 1.0 - 0.5*np.pi*u[ml]
        val[mh] = 1.0/(3.0*u[mh]**2) - 1.0/(5.0*u[mh]**4)
        val[mm] = 1.0 - u[mm]*np.arctan(1.0/u[mm])
        out[small_x] = val
    reg = ~small_x
    if np.any(reg):
        xr = x[reg]; yr = y[reg]; u = yr / xr
        asym = (u > 40.0) | (xr > 80.0)
        res_r = np.empty_like(xr)
        if np.any(asym):
            xa = xr[asym]; ua = u[asym]
            t_gl = np.array([-0.86113631, -0.33998104, 0.33998104, 0.86113631])
            w_gl = np.array([ 0.34785485,  0.65214515, 0.65214515, 0.34785485])
            s = t_gl[None, :] + 0.5*xa[:, None]
            res_r[asym] = np.sum(w_gl[None, :] * (1.0 - t_gl[None, :]**2) * s / (s**2 + ua[:, None]**2), axis=1) / (2.0*xa)
        if np.any(~asym):
            xn = xr[~asym]; un = u[~asym]
            p_v = 1.0 + 0.5*xn; m_v = 1.0 - 0.5*xn
            up = un > 1e-12; us = np.where(up, un, 1.0)
            t_at = np.where(up, un*(np.arctan(p_v/us) + np.arctan(m_v/us)), 0.0)
            t_lg = np.where((np.abs(m_v) < 1e-12) & (~up), 0.0,
                            ((1.0 - 0.25*xn**2 + un**2)/(2.0*xn))*np.log((p_v**2+un**2)/np.maximum(m_v**2+un**2, 1e-30)))
            res_r[~asym] = 0.5*(1.0 - t_at + t_lg)
        out[reg] = res_r
    return np.maximum(out, 0.0)

def build_V_ind_interpolator(state, model, target_name, a0_YY_fm, G0_nn=0.8, alpha_NY_spin=0.15,
                             bath_mode="all", sigma_star_cancel=0.75):
    """Build 2D Matsubara-RPA + Sherman-Morrison Coulomb + resummed GMB lookup interpolator V_ind(q, log1p(Omega))."""
    _, names, f0_orig, nu_b, kf_b = compute_rmf_landau_f0(state, model)
    f0 = f0_orig.copy()
    if target_name not in names:
        return None
    t_idx = names.index(target_name)
    p, species = model
    act_sp = [sp for i, sp in enumerate(species) if state["kfs_fm"][i] > 1e-5]
    q_charge_b = [sp["q"] for sp in act_sp]
    Ef_b = np.array([state["Efstar"][nm] for nm in names])

    if bath_mode == "all" and sigma_star_cancel > 0.0:
        M_phi2 = p["m_phi"]**2 / p["g_wN"]**2
        for a in range(len(names)):
            for b in range(len(names)):
                if names[a] not in ("n", "p") and names[b] not in ("n", "p"):
                    f0[a, b] -= sigma_star_cancel * (act_sp[a]["xphi"]*act_sp[b]["xphi"]/M_phi2)*(HBARC**3)

    kfe, kfmu = state["kfe_fm"], state["kfmu_fm"]
    Efe = np.sqrt((kfe*HBARC)**2 + M_E**2)
    Efmu = np.sqrt((kfmu*HBARC)**2 + M_MU**2)
    nue = (kfe*HBARC)*Efe/(np.pi**2 * HBARC**3) if kfe > 1e-6 else 0.0
    numu = (kfmu*HBARC)*Efmu/(np.pi**2 * HBARC**3) if kfmu > 1e-6 else 0.0

    bath_b = [i for i, nm in enumerate(names) if nm in ("n", "p")] if bath_mode == "nuc" else [i for i in range(len(names)) if i != t_idx]
    idx_n = names.index("n")
    g_nn0 = G0_nn / nu_b[idx_n]
    g0 = np.zeros_like(f0)
    for a in range(len(names)):
        for b in range(len(names)):
            na, nb_s = names[a], names[b]
            if na in ("n", "p") and nb_s in ("n", "p"):
                g0[a, b] = g_nn0 if na == nb_s else 0.3*g_nn0
            elif (na in ("n", "p")) != (nb_s in ("n", "p")):
                g0[a, b] = alpha_NY_spin * g_nn0

    mY_star = state["mstar"][target_name]
    kfY, nuY, EfY = kf_b[t_idx], nu_b[t_idx], Ef_b[t_idx]
    v_eff0 = (4.0*np.pi*HBARC**2/mY_star) * (a0_YY_fm / (1.0 + (2.0/np.pi)*kfY*abs(a0_YY_fm)))

    q_tab = np.concatenate([np.linspace(0.0, 4.0, 29), np.geomspace(4.3, 52.0, 18)])
    Om_tab = np.concatenate([[0.0], np.geomspace(0.5, 4500.0, 28)])
    V_tab = np.zeros((len(q_tab), len(Om_tab)))

    ff_f = 1.0 / (1.0 + (q_tab / (782.5/HBARC))**2)
    ff_g = 1.0 / (1.0 + (q_tab / (763.0/HBARC))**2)
    qY = q_charge_b[t_idx]
    nb_len = len(bath_b)

    Q2, OM2 = np.meshgrid(q_tab, Om_tab, indexing="ij")
    chi0_b_all = [nu_b[i] * lindhard_matsubara(Q2, OM2, kf_b[i], Ef_b[i]) for i in bath_b]
    chi0_Y_all = nuY * lindhard_matsubara(Q2, OM2, kfY, EfY)
    chi0_e_all = nue * lindhard_matsubara(Q2, OM2, kfe, Efe) if nue > 0 else None
    chi0_mu_all = numu * lindhard_matsubara(Q2, OM2, kfmu, Efmu) if numu > 0 else None

    abs_vq = np.abs(v_eff0 / (1.0 + (q_tab / 2.5)**2))[:, None]
    V_self_tab = 0.5*(abs_vq**2)*chi0_Y_all / (1.0 + 0.5*abs_vq*chi0_Y_all)
    qs_b = [q_charge_b[i] for i in bath_b]

    for iq, qv in enumerate(q_tab):
        F_bb = f0[np.ix_(bath_b, bath_b)] * ff_f[iq]
        f_Yb = f0[t_idx, bath_b] * ff_f[iq]
        G_bb = g0[np.ix_(bath_b, bath_b)] * ff_g[iq]
        g_Yb = g0[t_idx, bath_b] * ff_g[iq]

        q_ext = list(qs_b)
        if nue > 0: q_ext.append(-1)
        if numu > 0: q_ext.append(-1)
        N_ext = len(q_ext)
        F_strong = np.zeros((N_ext, N_ext)); F_strong[:nb_len, :nb_len] = F_bb
        f_strong = np.zeros(N_ext); f_strong[:nb_len] = f_Yb
        q_vec = np.array(q_ext, dtype=float)
        inv_Vc = (qv**2) / (4.0*np.pi*ALPHA_EM*HBARC)

        for iom in range(len(Om_tab)):
            c0_b = [chi0_b_all[j][iq, iom] for j in range(nb_len)]
            c0_ext = list(c0_b)
            if nue > 0: c0_ext.append(chi0_e_all[iq, iom])
            if numu > 0: c0_ext.append(chi0_mu_all[iq, iom])
            c0_arr = np.array(c0_ext)
            pos = c0_arr > 1e-18
            v_bd = 0.0
            if np.any(pos):
                A_d = np.diag(1.0 / c0_arr[pos]) + F_strong[np.ix_(pos, pos)]
                fp = f_strong[pos]; qp = q_vec[pos]
                X = np.linalg.solve(A_d, np.column_stack([fp, qp]))
                xf, xq = X[:, 0], X[:, 1]
                q_eff = qY - float(qp @ xf)
                denom = inv_Vc + float(qp @ xq)
                v_bd = -float(fp @ xf) + ((q_eff**2)/denom if denom > 1e-30 else 0.0)
            c0_s = np.array(c0_b)
            pos_s = c0_s > 1e-18
            v_bs = 0.0
            if np.any(pos_s):
                chi_s = np.linalg.solve(np.diag(1.0/c0_s[pos_s]) + G_bb[np.ix_(pos_s, pos_s)], np.eye(np.sum(pos_s)))
                v_bs = +3.0 * float(g_Yb[pos_s] @ chi_s @ g_Yb[pos_s])
            V_tab[iq, iom] = v_bd + v_bs + V_self_tab[iq, iom]

    interp_V = RegularGridInterpolator((q_tab, np.log1p(Om_tab)), V_tab, bounds_error=False, fill_value=0.0)

    def mat_fn(k_grid, kp_grid):
        xi_k  = np.abs(np.sqrt((HBARC*k_grid)**2 + mY_star**2) - EfY)
        xi_kp = np.abs(np.sqrt((HBARC*kp_grid)**2 + mY_star**2) - EfY)
        u_om = np.log1p(xi_k[:, None] + xi_kp[None, :])
        K = k_grid[:, None]; KP = kp_grid[None, :]
        q_lo = np.abs(K - KP); q_hi = K + KP
        gl_x = np.array([-0.93246951, -0.66120939, -0.23861919, 0.23861919, 0.66120939, 0.93246951])
        gl_w = np.array([ 0.17132449,  0.36076157,  0.46791393, 0.46791393, 0.36076157, 0.17132449])
        mid = 0.5*(q_hi + q_lo); half = 0.5*(q_hi - q_lo)
        int_qV = np.zeros_like(K * KP)
        for xg, wg in zip(gl_x, gl_w):
            qg = mid + half * xg
            Vg = interp_V(np.stack([qg.ravel(), u_om.ravel()], axis=-1)).reshape(qg.shape)
            int_qV += wg * qg * Vg
        int_qV *= half
        KK = K * KP
        V_mid = interp_V(np.stack([mid.ravel(), u_om.ravel()], axis=-1)).reshape(mid.shape)
        return np.where(KK > 1e-10, int_qV / (8.0*np.pi*np.where(KK > 1e-10, KK, 1.0)), V_mid / (4.0*np.pi))
    return mat_fn

def make_momentum_grid(kf, kmax=25.0):
    dk = min(0.15 * kf, 0.15)
    segs = [(0.0, max(1e-6, kf-dk), 20), (max(1e-6, kf-dk), kf, 24), (kf, kf+dk, 24),
            (kf+dk, min(kmax, max(2.5*kf, 2.5)), 28), (min(kmax, max(2.5*kf, 2.5)), kmax, 36)]
    ks, ws = [], []
    for a, b, n in segs:
        if b <= a + 1e-9: continue
        x, w = roots_legendre(n)
        ks.append(0.5*(b-a)*x + 0.5*(b+a)); ws.append(0.5*(b-a)*w)
    return np.concatenate(ks), np.concatenate(ws)

def solve_bcs_khodel(kf, mstar, V0_bare_func, V_ind_func=None, scale_Z2=1.0, kmax=25.0):
    if kf < 1e-4:
        return 0.0
    k, w = make_momentum_grid(kf, kmax=kmax)
    xi = np.sqrt((HBARC*k)**2 + mstar**2) - np.sqrt((HBARC*kf)**2 + mstar**2)
    kf_a = np.array([kf])
    V_mat = V0_bare_func(k, k)
    V_kf  = V0_bare_func(k, kf_a)[:, 0]
    V_ff  = float(V0_bare_func(kf_a, kf_a)[0, 0])
    if V_ind_func is not None:
        V_mat = V_mat + V_ind_func(k, k)
        V_kf  = V_kf  + V_ind_func(k, kf_a)[:, 0]
        V_ff  = V_ff  + float(V_ind_func(kf_a, kf_a)[0, 0])
    if scale_Z2 != 1.0:
        V_mat *= scale_Z2; V_kf *= scale_Z2; V_ff *= scale_Z2
    if abs(V_ff) < 1e-4:
        V_ff = -1e-4 if V_ff <= 0 else 1e-4
    phi = V_kf / V_ff
    W = V_mat - V_ff * np.outer(phi, phi)
    kw = (w * k**2) / np.pi
    chi0 = np.linalg.solve(np.eye(len(k)) + W * (kw / np.abs(xi))[None, :], phi)

    def eval_g(df):
        chi = chi0.copy()
        for _ in range(18):
            E = np.sqrt(xi**2 + (df * chi)**2)
            chi_new = np.linalg.solve(np.eye(len(k)) + W * (kw / E)[None, :], phi)
            if np.max(np.abs(chi_new - chi)) < 1e-10:
                chi = chi_new; break
            chi = chi_new
        E = np.sqrt(xi**2 + (df * chi)**2)
        return float(np.sum(kw * phi * chi / E) + 1.0 / V_ff)

    dfs = np.geomspace(1e-8, 30.0, 34)
    vals = [eval_g(d) for d in dfs]
    if vals[0] <= 0.0:
        return 0.0
    for i in range(len(dfs) - 1):
        if vals[i] > 0.0 and vals[i+1] <= 0.0:
            return float(np.exp(brentq(lambda ld: eval_g(np.exp(ld)), np.log(dfs[i]), np.log(dfs[i+1]), xtol=1e-9)))
    return 0.0

# =============================================================================
# 4. TOV SOLVER, COOLING EMISSIVITIES, BULK VISCOSITY, r-MODES & BNS INSPIRAL
# =============================================================================
def build_eos_table(model, nb_max=0.92):
    nbs = np.linspace(0.05, nb_max, 88)
    rows = []; g = None
    for nb in nbs:
        st = solve_beta_eq(nb, model, g); g = st["x"]; rows.append(st)
    c_nb = np.array([r["nb"] for r in rows]); c_P = np.array([r["P"] for r in rows]); c_e = np.array([r["eps"] for r in rows])
    i_cc = np.argmin(np.abs(c_nb - 0.08))
    P_cc, e_cc = c_P[i_cc], c_e[i_cc]
    e_dr = 4.3e11 / MEV_FM3_TO_G_CM3
    P_dr = P_cc * (e_dr / e_cc)**1.35
    e_c1 = np.geomspace(1e-7, e_dr, 35, endpoint=False); P_c1 = P_dr*(e_c1/e_dr)**1.28
    e_c2 = np.geomspace(e_dr, e_cc, 35, endpoint=False); P_c2 = P_cc*(e_c2/e_cc)**1.35
    Pf = np.concatenate([P_c1, P_c2, c_P[i_cc:]])
    ef = np.concatenate([e_c1, e_c2, c_e[i_cc:]])
    nbf = np.concatenate([np.zeros_like(e_c1), np.zeros_like(e_c2), c_nb[i_cc:]])
    keep = np.concatenate([[True], np.diff(Pf) > 0])
    Pf, ef, nbf = Pf[keep], ef[keep], nbf[keep]
    return dict(
        eps_of_P=interp1d(np.log(Pf), np.log(ef), kind="linear", fill_value="extrapolate"),
        nb_of_P=interp1d(np.log(Pf[nbf > 0]), nbf[nbf > 0], kind="linear", bounds_error=False, fill_value=0.0),
        P_cc=P_cc, core_nb=c_nb, core_P=c_P, core_eps=c_e,
    )

def solve_tov_star(nb_c, eos):
    P_c = float(np.interp(nb_c, eos["core_nb"], eos["core_P"])) * MEV_FM3_TO_DYN_CM2
    e_c = float(np.interp(nb_c, eos["core_nb"], eos["core_eps"])) * MEV_FM3_TO_G_CM3
    P_s = 1e-6 * MEV_FM3_TO_DYN_CM2
    def rho_P(Pd):
        if Pd <= P_s: return 0.0
        return float(np.exp(eos["eps_of_P"](np.log(Pd / MEV_FM3_TO_DYN_CM2)))) * MEV_FM3_TO_G_CM3
    def rhs(r, y):
        m, P, phi = y
        if P <= P_s: return [0.0, 0.0, 0.0]
        rho = rho_P(P)
        dm = 4.0*np.pi*r**2*rho
        den = r*(r - 2.0*G_CGS*m/C_CGS**2)
        num = G_CGS*(rho + P/C_CGS**2)*(m + 4.0*np.pi*r**3*P/C_CGS**2)
        return [dm, -num/den, G_CGS*(m + 4.0*np.pi*r**3*P/C_CGS**2)/(C_CGS**2*den)]
    ev = lambda r, y: y[1] - P_s
    ev.terminal = True; ev.direction = -1
    r0 = 100.0
    sol = solve_ivp(rhs, (r0, 3e6), [(4.0/3.0)*np.pi*r0**3*e_c, P_c, 0.0], events=ev, rtol=1e-7, atol=1e-10, max_step=1.8e4)
    r, m, P, phi_r = sol.t, sol.y[0], sol.y[1], sol.y[2]
    R, M = r[-1], m[-1]
    phi = phi_r - phi_r[-1] + 0.5*np.log(1.0 - 2.0*G_CGS*M/(R*C_CGS**2))
    nb_p = np.array([float(eos["nb_of_P"](np.log(max(Pv/MEV_FM3_TO_DYN_CM2, 1e-12)))) if Pv >= eos["P_cc"]*MEV_FM3_TO_DYN_CM2 else 0.0 for Pv in P])
    return dict(M_sun=M/M_SUN, R_km=R/1e5, nb_c=nb_c, r=r, m=m, P=P,
                rho=np.array([rho_P(Pv) for Pv in P]), nb=nb_p,
                exp_phi=np.exp(phi), exp_lam=1.0/np.sqrt(np.maximum(1e-8, 1.0 - 2.0*G_CGS*m/(r*C_CGS**2))))

def find_star_of_mass(target_M, eos, nb_lo=0.28, nb_hi=0.88):
    nbs = np.linspace(nb_lo, nb_hi, 14)
    ms = [solve_tov_star(n, eos)["M_sun"] for n in nbs]
    imax = int(np.argmax(ms))
    for i in range(imax):
        if ms[i] <= target_M <= ms[i+1]:
            nbc = brentq(lambda n: solve_tov_star(n, eos)["M_sun"] - target_M, nbs[i], nbs[i+1], xtol=2e-4)
            return solve_tov_star(nbc, eos)
    raise ValueError("Mass not bracketed")

def compute_bulk_thermo_fsu2h(nb_fm3, model, state):
    p, species = model
    y_L, y_X, y_S = state["y"]["Lam"], state["y"]["Xim"], state["y"]["Sigm"]
    if y_L < 1e-6:
        return 0.0, 0.0
    ye0, ymu0 = state["ye"], state["ymu"]
    ys0 = y_L + 2.0*y_X + y_S
    has_X = y_X > 1e-6; has_S = y_S > 1e-6
    imap = {sp["name"]: i for i, sp in enumerate(species)}

    def solve_nb_ys(nb_v, ys_v, x_init):
        nb_M3 = nb_v * HBARC**3
        def unpack_c(yx, ys):
            yp = ye0 + ymu0 + yx + ys
            yl = ys_v - 2.0*yx - ys
            yn = 1.0 - yp - yl - yx - ys
            return max(1e-12, yn), max(1e-12, yp), max(1e-12, yl), max(0.0, ys), max(0.0, yx)
        def eqs(u):
            S, W, R, Phi = u[:4]
            yx = u[4] if has_X else 0.0
            ys = u[4 + int(has_X)] if has_S else 0.0
            yn, yp, yl, ysg, yxi = unpack_c(yx, ys)
            yd = {"n": yn, "p": yp, "Lam": yl, "Sigm": ysg, "Sig0": 0.0, "Sigp": 0.0, "Xim": yxi, "Xi0": 0.0}
            ns = np.array([yd[sp["name"]]*nb_M3 for sp in species])
            kfs = (3.0*np.pi**2*np.maximum(ns, 0.0))**(1.0/3.0)
            ms = np.array([sp["m"] - sp["xs"]*S for sp in species])
            nsc = np.array([scalar_density(kfs[i], ms[i]) for i in range(len(species))])
            mus = np.array([np.sqrt(kfs[i]**2 + ms[i]**2) + sp["xw"]*W + sp["xr"]*sp["I3"]*R + sp["xphi"]*Phi for i, sp in enumerate(species)])
            out = [
                ((p["m_sigma"]**2/p["g_sN"]**2)*S + 0.5*p["kappa"]*S**2 + (p["lam"]/6.0)*S**3 - sum(sp["xs"]*nsc[i] for i, sp in enumerate(species)))/nb_M3,
                ((p["m_omega"]**2/p["g_wN"]**2)*W + (p["zeta"]/6.0)*W**3 + 2.0*p["Lam_w"]*W*R**2 - sum(sp["xw"]*ns[i] for i, sp in enumerate(species)))/nb_M3,
                ((p["m_rho"]**2/p["g_rN"]**2)*R + 2.0*p["Lam_w"]*R*W**2 - sum(sp["xr"]*sp["I3"]*ns[i] for i, sp in enumerate(species)))/nb_M3,
                ((p["m_phi"]**2/p["g_wN"]**2)*Phi - sum(sp["xphi"]*ns[i] for i, sp in enumerate(species)))/nb_M3,
            ]
            if has_X: out.append((mus[imap["Xim"]] + mus[imap["p"]] - 2.0*mus[imap["Lam"]])/100.0)
            if has_S: out.append((mus[imap["Sigm"]] + mus[imap["p"]] - mus[imap["Lam"]] - mus[imap["n"]])/100.0)
            return out
        sol = root(eqs, x_init, tol=1e-13)
        S, W, R, Phi = sol.x[:4]
        yx = sol.x[4] if has_X else 0.0
        ys = sol.x[4 + int(has_X)] if has_S else 0.0
        yn, yp, yl, ysg, yxi = unpack_c(yx, ys)
        yd = {"n": yn, "p": yp, "Lam": yl, "Sigm": ysg, "Sig0": 0.0, "Sigp": 0.0, "Xim": yxi, "Xi0": 0.0}
        ns = np.array([yd[sp["name"]]*nb_M3 for sp in species])
        kfs = (3.0*np.pi**2*np.maximum(ns, 0.0))**(1.0/3.0)
        ms = np.array([sp["m"] - sp["xs"]*S for sp in species])
        mus = np.array([np.sqrt(kfs[i]**2 + ms[i]**2) + sp["xw"]*W + sp["xr"]*sp["I3"]*R + sp["xphi"]*Phi for i, sp in enumerate(species)])
        P_b = sum(pressure_fermi(kfs[i], ms[i]) for i in range(len(species)))
        P_l = pressure_fermi((3.0*np.pi**2*ye0*nb_M3)**(1.0/3.0), M_E) + pressure_fermi((3.0*np.pi**2*ymu0*nb_M3)**(1.0/3.0), M_MU)
        P_m = (-0.5*(p["m_sigma"]**2/p["g_sN"]**2)*S**2 - (p["kappa"]/6.0)*S**3 - (p["lam"]/24.0)*S**4
               + 0.5*(p["m_omega"]**2/p["g_wN"]**2)*W**2 + (p["zeta"]/24.0)*W**4
               + 0.5*(p["m_rho"]**2/p["g_rN"]**2)*R**2 + p["Lam_w"]*W**2*R**2
               + 0.5*(p["m_phi"]**2/p["g_wN"]**2)*Phi**2)
        return (P_b + P_l + P_m)/HBARC**3, mus[imap["n"]] - mus[imap["Lam"]]

    x0 = [state["S"], state["W"], state["R"], state["Phi"]]
    if has_X: x0.append(y_X)
    if has_S: x0.append(y_S)
    dn = 1e-4*nb_fm3; dys = 1e-4*max(ys0, 1e-3)
    Pp, dp_y = solve_nb_ys(nb_fm3, ys0+dys, x0); Pm, dm_y = solve_nb_ys(nb_fm3, ys0-dys, x0)
    _, dp_n  = solve_nb_ys(nb_fm3+dn, ys0, x0);  _, dm_n  = solve_nb_ys(nb_fm3-dn, ys0, x0)
    dP_dys = (Pp - Pm)/(2.0*dys); ddmu_dys = (dp_y - dm_y)/(2.0*dys); ddmu_dnb = (dp_n - dm_n)/(2.0*dn)
    zmax_w = abs(0.5*nb_fm3*(dP_dys*ddmu_dnb/ddmu_dys))*MEV_FM3_TO_DYN_CM2
    lmax_ow = (nb_fm3/abs(ddmu_dys))/(FM3_TO_CM3*MEV_TO_ERG)
    return zmax_w, lmax_ow

def gap_v_1s0(D0, T_K):
    if D0 <= 1e-9: return 0.0
    Tc = D0 / (1.764 * KB_MEV)
    if T_K >= Tc: return 0.0
    tau = T_K / Tc
    return float(np.sqrt(1.0 - tau) * (1.456 - 0.157/np.sqrt(tau) + 1.764/tau))

def R_durca_1s0(v):
    if v <= 1e-6: return 1.0
    if v > 150.0: return 0.0
    return float((0.2312 + np.sqrt(0.7688**2 + (0.1438*v)**2))**5.5 * np.exp(3.427 - np.sqrt(3.427**2 + v**2)))

_GL24_X, _GL24_W = roots_legendre(24)

def _J_lnu(s):
    s = np.asarray(s, dtype=float)
    out = np.empty_like(s)
    neg = s < -1.0; pos = s > 1.0; mid = (~neg) & (~pos)
    if np.any(neg):
        e1 = np.exp(np.maximum(s[neg], -300.0))
        out[neg] = 6.0*(e1 - e1**2/16.0 + e1**3/81.0 - e1**4/256.0 + e1**5/625.0)
    if np.any(pos):
        sp = s[pos]; e1 = np.exp(np.maximum(-sp, -300.0))
        fn = 6.0*(e1 - e1**2/16.0 + e1**3/81.0 - e1**4/256.0 + e1**5/625.0)
        out[pos] = 0.25*sp**4 + 0.5*(np.pi**2)*sp**2 + (7.0/60.0)*(np.pi**4) - fn
    if np.any(mid):
        x = 15.0*(_GL24_X + 1.0); wx = 15.0*_GL24_W
        arg = np.clip(x[None, :] - s[mid][:, None], -50.0, 200.0)
        out[mid] = np.sum(wx[None, :]*(x[None, :]**3)/(1.0 + np.exp(arg)), axis=1)
    return out

def _R_durca_two_raw(v1, v2):
    x = 12.0*(_GL24_X + 1.0); w = 12.0*_GL24_W
    E1 = np.sqrt(x**2 + v1**2)[:, None]; E2 = np.sqrt(x**2 + v2**2)[None, :]
    fp1 = 1.0/(1.0 + np.exp(np.minimum(E1, 300.0))); fm1 = 1.0/(1.0 + np.exp(-np.minimum(E1, 300.0)))
    fp2 = 1.0/(1.0 + np.exp(np.minimum(E2, 300.0))); fm2 = 1.0/(1.0 + np.exp(-np.minimum(E2, 300.0)))
    tot = fp1*fp2*_J_lnu(+E1+E2) + fp1*fm2*_J_lnu(+E1-E2) + fm1*fp2*_J_lnu(-E1+E2) + fm1*fm2*_J_lnu(-E1-E2)
    return float(np.sum((w[:, None]*w[None, :])*tot))

_DURCA_NORM = _R_durca_two_raw(0.0, 0.0)

def R_durca_two_1s0(v1, v2):
    v1, v2 = max(0.0, float(v1)), max(0.0, float(v2))
    if v1 < 1e-6 and v2 < 1e-6: return 1.0
    if v2 < 1e-6: return R_durca_1s0(v1)
    if v1 < 1e-6: return R_durca_1s0(v2)
    if max(v1, v2) > 150.0: return 0.0
    return _R_durca_two_raw(v1, v2) / _DURCA_NORM

def Q_durca_ch(r12, k1, k2, kl, Ef1, Ef2, T_K, v1, v2):
    if min(k1, k2, kl) < 1e-6 or (k1+k2 <= kl) or (k1+kl <= k2) or (k2+kl <= k1):
        return 0.0
    nl_n0 = (kl**3/(3.0*np.pi**2))/0.16
    return float(4.00e27*(nl_n0**(1.0/3.0))*(Ef1*Ef2/939.0**2)*((T_K/1e9)**6)*r12*R_durca_two_1s0(v1, v2))

def Q_pbf_hyperon(cA, mL, kf, D0, T_K):
    if D0 <= 1e-9 or kf <= 1e-6: return 0.0
    v = gap_v_1s0(D0, T_K)
    if v <= 1e-6 or v > 100.0: return 0.0
    tmax = np.arccosh(max(2.0, min(1e6, 55.0/v)))
    t = 0.5*tmax*(_GL24_X + 1.0); wt = 0.5*tmax*_GL24_W
    ch = np.cosh(t); ex = np.minimum(v*ch, 300.0)
    I_nu = (v**7)*float(np.sum(wt*(ch**5)*np.exp(-2.0*ex)/(1.0 + np.exp(-ex))**2))
    GF_MeV = 1.1663787e-11
    pf = HBARC*kf; nu0 = mL*pf/np.pi**2; vF = pf/mL; kBT = KB_MEV*T_K
    eps_MeV5 = 3.0*(4.0*GF_MeV**2*(6.0/7.0)/(15.0*np.pi**3))*(cA**2)*nu0*(vF**2)*I_nu*(kBT**7)
    return float(eps_MeV5 * (MEV_TO_ERG**2) / (HBAR_CGS * (HBARC*1e-13)**3))

def Q_murca_nuc(st, T_K, vp=0.0):
    kfp = st["kfs_fm"][1]
    if kfp < 1e-6: return 0.0
    np_n0 = (kfp**3/(3.0*np.pi**2))/0.16
    mn = st["Efstar"]["n"]/939.0; mp = st["Efstar"]["p"]/939.0; T9 = T_K/1e9
    return float(8.1e21*(np_n0**(1.0/3.0))*(T9**8)*(mn**3*mp + 0.5*mp**3*mn)*R_durca_1s0(vp))

def specific_heat_core(st, T_K, gaps):
    cv = 0.0
    for i, nm in enumerate(["n", "p", "Lam", "Sigm", "Sig0", "Sigp", "Xim", "Xi0"]):
        kf = st["kfs_fm"][i]
        if kf < 1e-6: continue
        c0 = (st["Efstar"][nm]*(HBARC*kf)/(3.0*HBARC**3))*(KB_MEV*T_K)*(KB_MEV*MEV_TO_ERG/FM3_TO_CM3)
        v = gap_v_1s0(gaps.get(nm, 0.0), T_K)
        if v > 100.0: c0 = 0.0
        elif v > 1e-6: c0 *= (0.4186 + np.sqrt(1.007**2 + (0.5010*v)**2))**2.5 * np.exp(1.456 - np.sqrt(1.456**2 + v**2))
        cv += c0
    for kf, ml in ((st["kfe_fm"], M_E), (st["kfmu_fm"], M_MU)):
        if kf > 1e-6:
            cv += (np.sqrt((HBARC*kf)**2 + ml**2)*(HBARC*kf)/(3.0*HBARC**3))*(KB_MEV*T_K)*(KB_MEV*MEV_TO_ERG/FM3_TO_CM3)
    return float(cv)

_GL48_X, _GL48_W = roots_legendre(48)

def _g_fourier(t_arr, v):
    if v < 1e-6:
        pt = np.pi*t_arr
        return np.where(pt < 50.0, np.pi/np.cosh(np.minimum(pt, 50.0)), 0.0)
    x = 18.0*(_GL48_X + 1.0); wx = 18.0*_GL48_W
    E = np.sqrt(x**2 + v**2)
    env = 2.0*np.exp(-0.5*(E - v))/(1.0 + np.exp(-np.minimum(E, 700.0)))
    return np.exp(-0.5*v)*(np.cos(t_arr[:, None]*E[None, :]) @ (env*wx))

def reduction_factor_4f(v1, v2, v3, v4):
    vs = [max(0.0, float(v)) for v in (v1, v2, v3, v4)]
    if max(vs) < 1e-6: return 1.0
    if sum(vs) > 120.0: return 0.0
    nt = min(384, max(48, int(14*max(vs)) + 40))
    xt, wt = roots_legendre(nt)
    t = 3.25*(xt + 1.0); w = 3.25*wt
    prod = np.ones_like(t)
    for v in vs: prod *= _g_fourier(t, v)
    return max(0.0, (3.0/(2.0*np.pi**3))*float(np.sum(w*prod)))

def compute_nonleptonic_lambda(st, T_K, rho_cgs, rho_start_nLLL, gaps):
    kfs = {nm: st["kfs_fm"][i] for i, nm in enumerate(["n", "p", "Lam", "Sigm", "Sig0", "Sigp", "Xim", "Xi0"])}
    T8 = T_K / 1e8; kF0 = (3.0*np.pi**2*0.16)**(1.0/3.0)
    vs = {nm: gap_v_1s0(gaps.get(nm, 0.0), T_K) for nm in ("n", "p", "Lam", "Xim", "Sigm")}
    procs = [("npLp","n","p","Lam","p"), ("nnLn","n","n","Lam","n"), ("nLLL","n","Lam","Lam","Lam"),
             ("nXLX","n","Xim","Lam","Xim"), ("LnXp","Lam","n","Xim","p")]
    lam_tot = 0.0
    for key, s1, s2, s3, s4 in procs:
        k1, k2, k3, k4 = kfs[s1], kfs[s2], kfs[s3], kfs[s4]
        if min(k1, k2, k3, k4) < 1e-6: continue
        qmin = max(abs(k1-k3), abs(k2-k4)); qmax = min(k1+k3, k2+k4)
        if qmax <= qmin: continue
        lam0 = 1.7e45*((qmax - qmin)/kF0)*(T8**2)
        W0, a, b, pw = OFENGEIM_W[key]
        W = W0*((max(0.0, (rho_cgs - rho_start_nLLL)/RHO0_CGS) + a)/(max(0.0, (rho_cgs - rho_start_nLLL)/RHO0_CGS) + b))**pw if a is not None else W0
        lam_tot += lam0 * W * reduction_factor_4f(vs[s1], vs[s2], vs[s3], vs[s4])
    return lam_tot

def evaluate_cooling_and_rmodes(star, model, nb_grid, zw_grid, lw_grid, gap_funcs, T_grid, proton_sf=False):
    cm = star["nb"] >= 0.08
    idx = np.unique(np.linspace(0, np.sum(cm)-1, 36, dtype=int))
    r_s = star["r"][cm][idx]; nb_s = star["nb"][cm][idx]; rho_s = star["rho"][cm][idx]
    ephi_s = star["exp_phi"][cm][idx]; elam_s = star["exp_lam"][cm][idx]
    states_s = []; g = None
    for nb in nb_s[::-1]:
        st = solve_beta_eq(nb, model, g); g = st["x"]; states_s.append(st)
    states_s = states_s[::-1]
    zw_s = np.interp(nb_s, nb_grid, zw_grid); lw_s = np.interp(nb_s, nb_grid, lw_grid)
    rho_L_on = next((rh for st, rh in zip(states_s[::-1], rho_s[::-1]) if st["kfs_fm"][2] > 1e-4), 5.82e14)

    def p_gap(nb):
        if not proton_sf or nb < 0.08 or nb > 0.52: return 0.0
        x = (nb - 0.08)/0.44
        return float(0.85*(4.0*x*(1.0-x))**1.5)

    gaps_s = [{"n": 0.0, "p": p_gap(nb), "Lam": float(gap_funcs["Lam"](nb)),
               "Xim": float(gap_funcs["Xim"](nb)), "Sigm": float(gap_funcs.get("Sigm", lambda z: 0.0)(nb))} for nb in nb_s]

    R_cm = star["r"][-1]; M_g = star["m"][-1]
    rho_bar = 3.0*M_g/(4.0*np.pi*R_cm**3)
    I_rho6 = float(np.trapezoid(star["rho"]*star["r"]**6, star["r"]))
    C_GW = (2**17*np.pi/(3**8*5**2))*(G_CGS/C_CGS**7)*I_rho6
    ne_s = np.array([(st["kfe_fm"]**3)/(3.0*np.pi**2) for st in states_s])
    rn = r_s/R_cm; geom_z = (rn**6)*(1.0 + 0.86*rn**2)*(r_s**2)
    pref_z = (4.0*np.pi/690.0)*(R_cm**2/I_rho6)/((np.pi*G_CGS*rho_bar)**2)

    L_nu = np.zeros(len(T_grid)); L_hd = np.zeros(len(T_grid)); L_pbf = np.zeros(len(T_grid)); nu_c = np.zeros(len(T_grid))
    vol_w = 4.0*np.pi*(r_s**2)*elam_s

    for iT, Tinf in enumerate(T_grid):
        T_loc = Tinf / ephi_s
        q_hd = np.zeros(len(r_s)); q_pf = np.zeros(len(r_s)); q_mu = np.zeros(len(r_s)); lam_s = np.zeros(len(r_s))
        for j, st in enumerate(states_s):
            Tj = T_loc[j]; gp = gaps_s[j]
            vp, vL, vX, vS = gap_v_1s0(gp["p"], Tj), gap_v_1s0(gp["Lam"], Tj), gap_v_1s0(gp["Xim"], Tj), gap_v_1s0(gp["Sigm"], Tj)
            kfs = st["kfs_fm"]; Ef = st["Efstar"]
            qd = 0.0
            for kfl in (st["kfe_fm"], st["kfmu_fm"]):
                if kfl < 1e-6: continue
                qd += Q_durca_ch(1.000,  kfs[0], kfs[1], kfl, Ef["n"],    Ef["p"],   Tj, 0.0, vp)
                qd += Q_durca_ch(0.0394, kfs[2], kfs[1], kfl, Ef["Lam"],  Ef["p"],   Tj, vL,  vp)
                qd += Q_durca_ch(0.0175, kfs[6], kfs[2], kfl, Ef["Xim"],  Ef["Lam"], Tj, vX,  vL)
                qd += Q_durca_ch(0.0125, kfs[3], kfs[0], kfl, Ef["Sigm"], Ef["n"],   Tj, vS,  0.0)
                qd += Q_durca_ch(0.2055, kfs[3], kfs[2], kfl, Ef["Sigm"], Ef["Lam"], Tj, vS,  vL)
            q_hd[j] = qd
            qp = Q_pbf_hyperon(-0.73, Ef["Lam"], kfs[2], gp["Lam"], Tj) + Q_pbf_hyperon(-0.58, Ef["Xim"], kfs[6], gp["Xim"], Tj)
            if gp["p"] > 0.0: qp += Q_pbf_hyperon(1.26, Ef["p"], kfs[1], gp["p"], Tj)
            q_pf[j] = qp
            q_mu[j] = Q_murca_nuc(st, Tj, vp=vp)
            if zw_s[j] > 0.0:
                lam_s[j] = compute_nonleptonic_lambda(st, Tj, rho_s[j], rho_L_on, gp)

        L_hd[iT] = float(np.trapezoid(vol_w*(ephi_s**2)*q_hd, r_s))
        L_pbf[iT] = float(np.trapezoid(vol_w*(ephi_s**2)*q_pf, r_s))
        L_nu[iT] = L_hd[iT] + L_pbf[iT] + float(np.trapezoid(vol_w*(ephi_s**2)*q_mu, r_s))

        eta_s = 1.8e19*(np.maximum(ne_s, 1e-6)/0.01)**(4.0/3.0)*(1e8/T_loc)**(5.0/3.0)
        inv_eta = 5.0*float(np.trapezoid(eta_s*(r_s**4), r_s))/I_rho6

        def bal(nu):
            Om = 2.0*np.pi*nu; w_rm = (4.0/3.0)*Om
            z_s = np.zeros(len(r_s))
            m = (zw_s > 0.0) & (lw_s > 0.0) & (lam_s > 0.0)
            if np.any(m):
                rat = lam_s[m]/(lw_s[m]*w_rm)
                z_s[m] = (zw_s[m]/w_rm)*(2.0*rat/(1.0 + rat**2))
            return C_GW*(Om**6) - (pref_z*(Om**4)*float(np.trapezoid(z_s*geom_z, r_s)) + inv_eta)
        nu_c[iT] = 10.0 if bal(10.0) > 0 else (1500.0 if bal(1500.0) < 0 else float(brentq(bal, 10.0, 1500.0, xtol=0.1)))
    return dict(L_nu=L_nu, L_hd=L_hd, L_pbf=L_pbf, nu_c=nu_c)

def compute_inspiral_heating(star, model, nb_grid, zw_grid, lw_grid, gap_funcs, T_init_K=1e7, M_comp=1.4):
    hm = star["nb"] >= 0.335
    idx = np.unique(np.linspace(0, np.sum(hm)-1, 18, dtype=int))
    r_s = star["r"][hm][idx]; nb_s = star["nb"][hm][idx]; rho_s = star["rho"][hm][idx]
    ephi_s = star["exp_phi"][hm][idx]; elam_s = star["exp_lam"][hm][idx]
    states_s = []; g = None
    for nb in nb_s[::-1]:
        st = solve_beta_eq(nb, model, g); g = st["x"]; states_s.append(st)
    states_s = states_s[::-1]
    zw_s = np.interp(nb_s, nb_grid, zw_grid); lw_s = np.interp(nb_s, nb_grid, lw_grid)
    rho_L_on = rho_s[-1]
    gaps_s = [{"n": 0.0, "p": 0.0, "Lam": float(gap_funcs["Lam"](nb)), "Xim": float(gap_funcs["Xim"](nb)), "Sigm": 0.0} for nb in nb_s]
    gaps_ref = [{"n": 0.0, "p": 0.0, "Lam": 0.0, "Xim": 100.0, "Sigm": 0.0} for _ in nb_s]
    w_fm = (r_s**6)*elam_s

    T_tab = np.geomspace(1e6, 2.0e9, 24)
    lsf_t = np.zeros((len(T_tab), len(r_s))); lrf_t = np.zeros((len(T_tab), len(r_s))); C_t = np.zeros(len(T_tab))
    for iT, Tv in enumerate(T_tab):
        T_loc = Tv/ephi_s; cv_a = np.zeros(len(r_s))
        for j, st in enumerate(states_s):
            cv_a[j] = specific_heat_core(st, T_loc[j], gaps_s[j])
            if zw_s[j] > 0 and lw_s[j] > 0:
                lsf_t[iT, j] = compute_nonleptonic_lambda(st, T_loc[j], rho_s[j], rho_L_on, gaps_s[j])
                lrf_t[iT, j] = compute_nonleptonic_lambda(st, T_loc[j], rho_s[j], rho_L_on, gaps_ref[j])
        C_t[iT] = float(np.trapezoid(4.0*np.pi*(r_s**2)*elam_s*cv_a, r_s))
    lT_t = np.log(T_tab); l_lsf = np.log(np.maximum(lsf_t, 1e-60)); l_lrf = np.log(np.maximum(lrf_t, 1e-60)); lC_t = np.log(np.maximum(C_t, 1e30))

    M1 = star["M_sun"]*M_SUN; M2 = M_comp*M_SUN; Mtot = M1 + M2; mu_r = M1*M2/Mtot
    k1_f, k2_f, wf, Qf, wg = 1.94e54, 4.23e7, 1.37e4, 0.36, 2.0*np.pi*567.0
    W22_sq = 3.0*np.pi/10.0
    C_ch = (96.0/5.0)*(G_CGS**(5.0/3.0)/C_CGS**5)*mu_r*(Mtot**(2.0/3.0))
    C_eo = (32.0/5.0)*(G_CGS**(7.0/3.0)/C_CGS**5)*(mu_r**2)*(Mtot**(4.0/3.0))

    def rhs(nu_GW, y):
        Tinf = max(1e6, y[0]); Om = np.pi*nu_GW; w = 2.0*Om
        lT = np.clip(np.log(Tinf), lT_t[0], lT_t[-1])
        ih = min(max(int(np.searchsorted(lT_t, lT)), 1), len(lT_t)-1); il = ih - 1
        fr = (lT - lT_t[il])/(lT_t[ih] - lT_t[il])
        lsf = np.exp((1-fr)*l_lsf[il] + fr*l_lsf[ih]); lrf = np.exp((1-fr)*l_lrf[il] + fr*l_lrf[ih])
        C_h = float(np.exp((1-fr)*lC_t[il] + fr*lC_t[ih]))
        m = (zw_s > 0) & (lw_s > 0)
        zsf = np.zeros(len(r_s)); zrf = np.zeros(len(r_s))
        rsf = lsf[m]/(lw_s[m]*w); rrf = lrf[m]/(lw_s[m]*w)
        zsf[m] = (zw_s[m]/w)*(2.0*rsf/(1.0 + rsf**2)); zrf[m] = (zw_s[m]/w)*(2.0*rrf/(1.0 + rrf**2))
        num = float(np.trapezoid(w_fm*zsf, r_s)); den = float(np.trapezoid(w_fm*zrf, r_s))
        rat_z = num/den if den > 1e-30 else 0.0
        D = (G_CGS*Mtot/Om**2)**(1.0/3.0)
        R_red = min(1.0, 100.0*(w/wg)**4)
        vp = ((Tinf/1e8)**2)/w
        Ek = (k1_f*vp/(1.0 + k2_f*vp**2))/w
        Ediss = 2.0*R_red*(w**2)*W22_sq*((G_CGS*M2*Qf)/(D**3*max(wf**2 - w**2, 1e4)))**2 * Ek * rat_z
        dnu_dt = (C_ch*Om**(11.0/3.0))/np.pi
        Eorb = C_eo*Om**(10.0/3.0)
        return [(Ediss/max(C_h, 1e30))/dnu_dt, (2.0*Om*(Ediss/Eorb))/dnu_dt]

    sol = solve_ivp(rhs, (10.0, 1000.0), [T_init_K, 0.0], method="RK45", rtol=1e-5, atol=1e-5, max_step=12.0)
    return float(sol.y[0, -1]), float(sol.y[1, -1])

# =============================================================================
# 5. MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-007186 (PC-7186) VERIFICATION SUITE: HYPERON PAIRING, COOLING & ROTATION")
    print("=" * 78)

    # --- SUITE 1: Published Benchmarks (FSU2H EOS, Scattering Lengths, Wang & Shen 2010, Landau Identity, Matsubara f-sum, dUrca & 4f R-factors) ---
    print("\n[Suite 1] Published Benchmarks & Mathematical Identities")
    modA = make_model(x_s_Lam=0.611, x_s_Sig=0.4609, x_s_Xi=0.316, x_r_Sig=2.0)  # FSU2H-A (U_Sig=+30 MeV)
    modC = make_model(x_s_Lam=0.611, x_s_Sig=0.541,  x_s_Xi=0.316, x_r_Sig=1.0)  # FSU2H-C (U_Sig=0 MeV, Sigma- first)

    # 1a. FSU2H EOS vs Tolos et al. (2017) arXiv:1708.08681 Tables 5-6
    st4 = solve_beta_eq(4.0*0.1505, modA); st5 = solve_beta_eq(5.0*0.1505, modA, st4["x"])
    print(f"  FSU2H-A @ 4n0: P={st4['P']:.2f} MeV/fm^3 (pub 134.02), eps={st4['eps']:.2f} (pub 661.33)")
    print(f"  FSU2H-A @ 5n0: P={st5['P']:.2f} MeV/fm^3 (pub 205.58), eps={st5['eps']:.2f} (pub 868.16)")
    assert abs(st4["P"] - 134.02)/134.02 < 0.01 and abs(st5["P"] - 205.58)/205.58 < 0.01

    # 1b. HAL QCD & ESC08c scattering lengths
    p11 = HALQCD_LL["t11"]
    a0_hal = compute_scattering_length(lambda r: p11["a1"]*np.exp(-(r/p11["b1"])**2) + p11["a2"]*np.exp(-(r/p11["b2"])**2) + p11["lam2"]*((1-np.exp(-(r/p11["rho2"])**2))*np.exp(-p11["mpi"]*r)/r)**2, 1139.8)
    a0_xi  = compute_scattering_length(lambda r: -ESC08C_XIXI["A"]*np.exp(-ESC08C_XIXI["muA"]*r)/r + ESC08C_XIXI["B"]*np.exp(-ESC08C_XIXI["muB"]*r)/r, 1321.71)
    print(f"  Scattering lengths: a0(HAL QCD t11, m_lat)={a0_hal:.3f} fm (pub -0.81), a0(ESC08c XiXi)={a0_xi:.3f} fm (pub -7.25)")
    assert abs(a0_hal - (-0.81)) < 0.05 and abs(a0_xi - (-7.25)) < 0.25

    # 1c. Wang & Shen (2010) arXiv:1002.0204 Table 2 relativistic BCS benchmark
    d_esc_ws = solve_bcs_khodel(0.789, 740.0, lambda k, kp: V0_gaussian_mat(k, kp, WS2010_POTS["ESC00"], WS2010_BETAS))
    d_nd1_ws = solve_bcs_khodel(0.738, 743.0, lambda k, kp: V0_gaussian_mat(k, kp, WS2010_POTS["ND1"],   WS2010_BETAS))
    d_nd2_ws = solve_bcs_khodel(0.681, 747.0, lambda k, kp: V0_gaussian_mat(k, kp, WS2010_POTS["ND2"],   WS2010_BETAS))
    print(f"  Wang & Shen (2010) TM1 benchmarks: ESC00={d_esc_ws:.4f} (pub 0.81), ND1={d_nd1_ws:.4f} (pub 0.17), ND2={d_nd2_ws:.4f} (pub 0.10) MeV")
    assert abs(d_esc_ws - 0.81) < 0.015 and abs(d_nd1_ws - 0.17) < 0.01 and abs(d_nd2_ws - 0.10) < 0.01

    # 1d. Exact thermodynamic Landau identity f_ab(0) == dmu_a/dn_b - delta_ab/nu_a at nb=0.50 fm^-3
    st50 = solve_beta_eq(0.50, modA)
    act, nms, f0_a, nu_a, kf_a = compute_rmf_landau_f0(st50, modA)
    p_m, sp_m = modA; ns0 = (kf_a**3)/(3.0*np.pi**2); N_a = len(act)
    def mu_of_ns(ns_v):
        kM = (3.0*np.pi**2*ns_v)**(1.0/3.0)*HBARC; nM3 = ns_v*HBARC**3
        def eq(x):
            S, W, R, Phi = x
            nsc = [scalar_density(kM[i], sp_m[act[i]]["m"]-sp_m[act[i]]["xs"]*S) for i in range(N_a)]
            return [
                (p_m["m_sigma"]**2/p_m["g_sN"]**2)*S + 0.5*p_m["kappa"]*S**2 + (p_m["lam"]/6.0)*S**3 - sum(sp_m[act[i]]["xs"]*nsc[i] for i in range(N_a)),
                (p_m["m_omega"]**2/p_m["g_wN"]**2)*W + (p_m["zeta"]/6.0)*W**3 + 2.0*p_m["Lam_w"]*W*R**2 - sum(sp_m[act[i]]["xw"]*nM3[i] for i in range(N_a)),
                (p_m["m_rho"]**2/p_m["g_rN"]**2)*R + 2.0*p_m["Lam_w"]*R*W**2 - sum(sp_m[act[i]]["xr"]*sp_m[act[i]]["I3"]*nM3[i] for i in range(N_a)),
                (p_m["m_phi"]**2/p_m["g_wN"]**2)*Phi - sum(sp_m[act[i]]["xphi"]*nM3[i] for i in range(N_a)),
            ]
        S, W, R, Phi = root(eq, [st50["S"], st50["W"], st50["R"], st50["Phi"]], tol=1e-14).x
        return np.array([np.sqrt(kM[i]**2 + (sp_m[act[i]]["m"]-sp_m[act[i]]["xs"]*S)**2) + sp_m[act[i]]["xw"]*W + sp_m[act[i]]["xr"]*sp_m[act[i]]["I3"]*R + sp_m[act[i]]["xphi"]*Phi for i in range(N_a)])
    dmu_dn = np.zeros((N_a, N_a))
    for b in range(N_a):
        dn = 1e-6*ns0[b]; vp = ns0.copy(); vp[b] += dn; vm = ns0.copy(); vm[b] -= dn
        dmu_dn[:, b] = (mu_of_ns(vp) - mu_of_ns(vm))/(2.0*dn)
    td_err = np.max(np.abs(f0_a - (dmu_dn - np.diag(1.0/nu_a))))/np.max(np.abs(f0_a))
    min_eig = float(np.min(np.linalg.eigvalsh(dmu_dn)))
    print(f"  Thermodynamic Landau identity @ nb=0.50 {nms}: rel_err={td_err:.2e}, min_eig(dmu/dn)={min_eig:.1f} MeV fm^3 > 0")
    assert td_err < 1e-7 and min_eig > 200.0

    # 1e. Matsubara Lindhard f-sum rule, dUrca 2-gap & 4-fermion Fourier reduction factor checks
    vF_t = HBARC*2.0/600.0; fsum_ex = (HBARC*0.1*vF_t)**2/(3.0*500.0**2)
    fsum_num = float(lindhard_matsubara(0.1, 500.0, 2.0, 600.0))
    r4_0 = reduction_factor_4f(0,0,0,0); r4_5 = reduction_factor_4f(5,0,0,0); r4_3L = reduction_factor_4f(0,5,5,5)
    r2_5 = R_durca_two_1s0(5.0, 5.0)
    print(f"  Matsubara f-sum: {fsum_num:.6e} vs exact {fsum_ex:.6e} (err={abs(fsum_num-fsum_ex)/fsum_ex:.2e})")
    print(f"  Reduction factors: R4(0)={r4_0:.6f}, R4(5,0,0,0)={r4_5:.4e}, R4(0,5,5,5)={r4_3L:.4e}, R_DU(5,5)={r2_5:.4e}")
    assert abs(fsum_num - fsum_ex)/fsum_ex < 1e-3 and abs(r4_0 - 1.0) < 1e-6 and r4_3L < r4_5 < 1.0 and r2_5 < R_durca_1s0(5.0)

    # --- SUITE 2: Coupled Matsubara-RPA ^1S_0 Hyperon Pairing Atlas (FSU2H-A & FSU2H-C) ---
    print("\n[Suite 2] Coupled Multi-Component Matsubara-RPA ^1S_0 Hyperon Pairing Atlas")
    nb_A = np.array([0.32, 0.34, 0.36, 0.38, 0.40, 0.44, 0.48, 0.52, 0.56, 0.64, 0.72, 0.82])
    f_hal11 = lambda k, kp: V0_halqcd_LL_mat(k, kp, "t11")
    f_hal12 = lambda k, kp: V0_halqcd_LL_mat(k, kp, "t12")
    f_hal13 = lambda k, kp: V0_halqcd_LL_mat(k, kp, "t13")
    f_nd2   = lambda k, kp: V0_gaussian_mat(k, kp, WS2010_POTS["ND2"],   WS2010_BETAS)
    f_esc   = lambda k, kp: V0_gaussian_mat(k, kp, WS2010_POTS["ESC00"], WS2010_BETAS)
    f_xi    = lambda k, kp: V0_yukawa_mat(k, kp, ESC08C_XIXI["A"], ESC08C_XIXI["muA"], ESC08C_XIXI["B"], ESC08C_XIXI["muB"])
    f_srep  = lambda k, kp: V0_yukawa_mat(k, kp, 0.0, 1.75, 490.0, 5.60)

    resA = {k: np.zeros(len(nb_A)) for k in (
        "Lam_HAL_bare", "Lam_HAL_nuc", "Lam_HAL_all", "Lam_HAL_a0", "Lam_HAL_a30", "Lam_HAL_Z09",
        "Lam_HAL11_all", "Lam_HAL13_all", "Lam_ND2_bare", "Lam_ND2_all", "Lam_ESC_bare", "Lam_ESC_all",
        "Xi_bare", "Xi_nuc_a0", "Xi_nuc_a25", "Xi_all_a25", "Xi_nuc_a50", "zw", "lw")}
    g = None
    for i, nb in enumerate(nb_A):
        st = solve_beta_eq(nb, modA, g); g = st["x"]
        kfL, mL = st["kfs_fm"][2], st["mstar"]["Lam"]
        kfX, mX = st["kfs_fm"][6], st["mstar"]["Xim"]
        if kfL > 1e-4:
            resA["zw"][i], resA["lw"][i] = compute_bulk_thermo_fsu2h(nb, modA, st)
        if kfL > 0.05:
            vi_nuc15 = build_V_ind_interpolator(st, modA, "Lam", -0.81, 0.8, 0.15, "nuc")
            vi_all15 = build_V_ind_interpolator(st, modA, "Lam", -0.81, 0.8, 0.15, "all", 0.75)
            vi_all00 = build_V_ind_interpolator(st, modA, "Lam", -0.81, 0.8, 0.00, "all", 0.75)
            vi_all30 = build_V_ind_interpolator(st, modA, "Lam", -0.81, 0.8, 0.30, "all", 0.75)
            vi_nd2   = build_V_ind_interpolator(st, modA, "Lam", -1.00, 0.8, 0.15, "all", 0.75)
            vi_esc   = build_V_ind_interpolator(st, modA, "Lam", -1.50, 0.8, 0.15, "all", 0.75)
            resA["Lam_HAL_bare"][i]  = solve_bcs_khodel(kfL, mL, f_hal12, None)
            resA["Lam_HAL_nuc"][i]   = solve_bcs_khodel(kfL, mL, f_hal12, vi_nuc15)
            resA["Lam_HAL_all"][i]   = solve_bcs_khodel(kfL, mL, f_hal12, vi_all15)
            resA["Lam_HAL_a0"][i]    = solve_bcs_khodel(kfL, mL, f_hal12, vi_all00)
            resA["Lam_HAL_a30"][i]   = solve_bcs_khodel(kfL, mL, f_hal12, vi_all30)
            resA["Lam_HAL_Z09"][i]   = solve_bcs_khodel(kfL, mL, f_hal12, vi_all15, scale_Z2=0.81)
            resA["Lam_HAL11_all"][i] = solve_bcs_khodel(kfL, mL, f_hal11, vi_all15)
            resA["Lam_HAL13_all"][i] = solve_bcs_khodel(kfL, mL, f_hal13, vi_all15)
            resA["Lam_ND2_bare"][i]  = solve_bcs_khodel(kfL, mL, f_nd2,   None)
            resA["Lam_ND2_all"][i]   = solve_bcs_khodel(kfL, mL, f_nd2,   vi_nd2)
            resA["Lam_ESC_bare"][i]  = solve_bcs_khodel(kfL, mL, f_esc,   None)
            resA["Lam_ESC_all"][i]   = solve_bcs_khodel(kfL, mL, f_esc,   vi_esc)
        if kfX > 0.05:
            vx_n0  = build_V_ind_interpolator(st, modA, "Xim", -7.25, 0.8, 0.00, "nuc")
            vx_n25 = build_V_ind_interpolator(st, modA, "Xim", -7.25, 0.8, 0.25, "nuc")
            vx_a25 = build_V_ind_interpolator(st, modA, "Xim", -7.25, 0.8, 0.25, "all", 0.75)
            vx_n50 = build_V_ind_interpolator(st, modA, "Xim", -7.25, 0.8, 0.50, "nuc")
            resA["Xi_bare"][i]    = solve_bcs_khodel(kfX, mX, f_xi, None)
            resA["Xi_nuc_a0"][i]  = solve_bcs_khodel(kfX, mX, f_xi, vx_n0)
            resA["Xi_nuc_a25"][i] = solve_bcs_khodel(kfX, mX, f_xi, vx_n25)
            resA["Xi_all_a25"][i] = solve_bcs_khodel(kfX, mX, f_xi, vx_a25)
            resA["Xi_nuc_a50"][i] = solve_bcs_khodel(kfX, mX, f_xi, vx_n50)

    print("  FSU2H-A (U_Sigma=+30 MeV) peak gaps & values at nb=0.48, 0.72 fm^-3:")
    for k in ("Lam_HAL_bare", "Lam_HAL_nuc", "Lam_HAL_all", "Lam_HAL_a0", "Lam_HAL_a30", "Lam_HAL_Z09",
              "Lam_HAL11_all", "Lam_HAL13_all", "Lam_ND2_bare", "Lam_ND2_all", "Lam_ESC_bare", "Lam_ESC_all",
              "Xi_bare", "Xi_nuc_a0", "Xi_nuc_a25", "Xi_all_a25", "Xi_nuc_a50"):
        a = resA[k]; im = int(np.argmax(a))
        print(f"    {k:14s}: peak={a[im]:.4f} MeV (Tc={a[im]/(1.764*KB_MEV)/1e9:.2f}e9 K) @ nb={nb_A[im]:.2f} | nb=0.48:{np.interp(0.48,nb_A,a):.4f} | nb=0.72:{np.interp(0.72,nb_A,a):.4f}")

    # Key assertions on Opposite-Sign Polarization Dichotomy
    assert np.max(resA["Lam_HAL_bare"]) == 0.0
    assert 0.20 < np.max(resA["Lam_HAL_nuc"]) < 0.30 and 0.25 < np.max(resA["Lam_HAL_all"]) < 0.36
    assert np.max(resA["Lam_ND2_all"]) > 2.0 * np.max(resA["Lam_ND2_bare"])
    assert np.max(resA["Lam_ESC_all"]) > 1.2 * np.max(resA["Lam_ESC_bare"])
    assert np.max(resA["Xi_bare"]) > 2.5 and np.max(resA["Xi_nuc_a25"]) < 0.40 and np.max(resA["Xi_nuc_a50"]) == 0.0
    assert np.interp(0.48, nb_A, resA["Xi_all_a25"]) < 0.20 * np.interp(0.48, nb_A, resA["Xi_bare"])

    # Composition contrast: FSU2H-C (U_Sigma=0 MeV, Sigma- appears first at 0.315 fm^-3)
    nb_C = np.array([0.36, 0.40, 0.48, 0.56, 0.64])
    resC = {k: np.zeros(len(nb_C)) for k in ("Lam_HAL_bare", "Lam_HAL_all", "Lam_ESC_bare", "Lam_ESC_all", "Sig_ESC_pol", "Sig_27_bare", "Sig_27_pol50")}
    g = None
    for i, nb in enumerate(nb_C):
        st = solve_beta_eq(nb, modC, g); g = st["x"]
        kfL, mL = st["kfs_fm"][2], st["mstar"]["Lam"]
        kfS, mS = st["kfs_fm"][3], st["mstar"]["Sigm"]
        if kfL > 0.05:
            vl15 = build_V_ind_interpolator(st, modC, "Lam", -0.81, 0.8, 0.15, "all", 0.75)
            vle  = build_V_ind_interpolator(st, modC, "Lam", -1.50, 0.8, 0.15, "all", 0.75)
            resC["Lam_HAL_bare"][i] = solve_bcs_khodel(kfL, mL, f_hal12, None)
            resC["Lam_HAL_all"][i]  = solve_bcs_khodel(kfL, mL, f_hal12, vl15)
            resC["Lam_ESC_bare"][i] = solve_bcs_khodel(kfL, mL, f_esc,   None)
            resC["Lam_ESC_all"][i]  = solve_bcs_khodel(kfL, mL, f_esc,   vle)
        if kfS > 0.05:
            vs_r = build_V_ind_interpolator(st, modC, "Sigm", +0.5,  0.8, 0.50, "nuc")
            vs_a = build_V_ind_interpolator(st, modC, "Sigm", -7.25, 0.8, 0.50, "nuc")
            resC["Sig_ESC_pol"][i]  = solve_bcs_khodel(kfS, mS, f_srep, vs_r)
            resC["Sig_27_bare"][i]  = solve_bcs_khodel(kfS, mS, f_xi,   None)
            resC["Sig_27_pol50"][i] = solve_bcs_khodel(kfS, mS, f_xi,   vs_a)
    print("  FSU2H-C (U_Sigma=0 MeV, Sigma- first @ 0.315 fm^-3) peaks & nb=0.48:")
    for k in ("Lam_HAL_all", "Lam_ESC_bare", "Lam_ESC_all", "Sig_ESC_pol", "Sig_27_bare", "Sig_27_pol50"):
        a = resC[k]; im = int(np.argmax(a))
        print(f"    {k:14s}: peak={a[im]:.4f} MeV @ nb={nb_C[im]:.2f} | nb=0.48:{np.interp(0.48,nb_C,a):.4f}")
    assert np.max(resC["Sig_ESC_pol"]) == 0.0 and np.max(resC["Sig_27_pol50"]) < np.max(resC["Sig_27_bare"])

    # --- SUITE 3: Relativistic TOV + Cooling + r-Modes + BNS Inspiral Heating ---
    print("\n[Suite 3] TOV Stars, Neutrino Cooling, r-Mode Windows & BNS Inspiral Heating (FSU2H-A)")
    eosA = build_eos_table(modA, nb_max=0.92)
    s150 = find_star_of_mass(1.50, eosA); s185 = find_star_of_mass(1.85, eosA)
    smax = solve_tov_star(0.85, eosA)
    print(f"  TOV FSU2H-A: M_max={smax['M_sun']:.3f} Msun (pub 2.02), 1.50 Msun R={s150['R_km']:.2f} km (nb_c={s150['nb_c']:.3f}), 1.85 Msun R={s185['R_km']:.2f} km (nb_c={s185['nb_c']:.3f})")
    assert 2.00 <= smax["M_sun"] <= 2.05

    # Verify thermodynamic bulk viscosity vs Ofengeim 2019 Eq. (15) (FSU2H correction factor ~1.3-1.4!)
    rho_L0 = solve_beta_eq(0.335, modA)["eps"] * MEV_FM3_TO_G_CM3
    st45 = solve_beta_eq(0.45, modA); zw45, lw45 = compute_bulk_thermo_fsu2h(0.45, modA, st45)
    x45 = (st45["eps"]*MEV_FM3_TO_G_CM3 - rho_L0)/RHO0_CGS
    z_fit45 = 6.5e30*(x45/(1.0 + x45))**0.34; l_fit45 = 8.0e45*(x45/(1.0 + 1.5*x45))**0.34
    print(f"  Thermodynamic bulk viscosity @ nb=0.45 (omega=1e4): zmax/fit={(zw45/1e4)/z_fit45:.2f} (2608.28000 uses 1.4), lmax/fit={(lw45*1e4)/l_fit45:.2f}")
    assert 1.20 < (zw45/1e4)/z_fit45 < 1.50 and 0.90 < (lw45*1e4)/l_fit45 < 1.30

    def mk(arr): return lambda nb, a=arr: float(np.interp(nb, nb_A, a, left=0.0, right=0.0))
    scens = {
        "Normal_hyp":     {"Lam": lambda x: 0.0, "Xim": lambda x: 0.0},
        "K26_Lam0_XiInf": {"Lam": lambda x: 0.0, "Xim": lambda x: 100.0},
        "Bare_HAL_Xi":    {"Lam": mk(resA["Lam_HAL_bare"]), "Xim": mk(resA["Xi_bare"])},
        "Pol_HAL_Xi_all": {"Lam": mk(resA["Lam_HAL_all"]),  "Xim": mk(resA["Xi_all_a25"])},
        "Bare_ESC_Xi":    {"Lam": mk(resA["Lam_ESC_bare"]), "Xim": mk(resA["Xi_bare"])},
        "Pol_ESC_Xi_all": {"Lam": mk(resA["Lam_ESC_all"]),  "Xim": mk(resA["Xi_all_a25"])},
    }

    T_grid = np.array([3e7, 5e7, 1e8, 2e8, 3e8, 5e8, 1e9, 2e9])
    res_n = {}; res_p = {}
    for nm, gfs in scens.items():
        res_n[nm] = evaluate_cooling_and_rmodes(s185, modA, nb_A, resA["zw"], resA["lw"], gfs, T_grid, proton_sf=False)
        res_p[nm] = evaluate_cooling_and_rmodes(s185, modA, nb_A, resA["zw"], resA["lw"], gfs, np.array([5e7, 1e8, 2e8, 5e8]), proton_sf=True)

    print("\n  [3A] 1.85 Msun Neutrino Luminosity L_nu^inf [erg/s] (normal protons vs CCDK proton ^1S_0):")
    print("    Scenario       | No-pSF(5e7)  No-pSF(1e8)  L_PBF(5e8) | pSF(5e7)    pSF(1e8)    pSF(2e8)")
    for nm in scens:
        rn, rp = res_n[nm], res_p[nm]
        print(f"    {nm:14s} | {rn['L_nu'][1]:10.2e}   {rn['L_nu'][2]:10.2e}  {rn['L_pbf'][5]:10.2e} | {rp['L_nu'][0]:9.2e}   {rp['L_nu'][1]:9.2e}   {rp['L_nu'][2]:9.2e}")

    # Cooling assertions:
    # (1) Normal protons: polarization suppresses L_nu(1e8 K) for both HAL (>2x) and ESC (>4x vs bare)
    assert res_n["Pol_HAL_Xi_all"]["L_nu"][2] < 0.5 * res_n["Bare_HAL_Xi"]["L_nu"][2]
    assert res_n["Pol_ESC_Xi_all"]["L_nu"][2] < 0.25 * res_n["Bare_ESC_Xi"]["L_nu"][2]
    # (2) With CCDK proton ^1S_0: RPA suppression of Xi- re-opens Xi-->Lam HDUrca (>20x boost in Pol_HAL vs Bare_HAL at 1e8 K),
    #     while Pol_ESC closes the leak (< Bare_ESC at 1e8 K & 5e7 K)!
    assert res_p["Pol_HAL_Xi_all"]["L_nu"][1] > 20.0 * res_p["Bare_HAL_Xi"]["L_nu"][1]
    assert res_p["Pol_ESC_Xi_all"]["L_nu"][1] < res_p["Bare_ESC_Xi"]["L_nu"][1]

    print("\n  [3B] 1.85 Msun r-Mode Critical Frequency nu_c(T^inf) [Hz]:")
    print("    Scenario       |  3e7 K  5e7 K   1e8 K   2e8 K   3e8 K   5e8 K   1e9 K   2e9 K")
    for nm in scens:
        nc = res_n[nm]["nu_c"]
        print(f"    {nm:14s} | " + "  ".join(f"{v:6.1f}" for v in nc))

    # r-mode dual-regime assertions:
    # (1) Cold LMXB (5e7 K): Pol_HAL drops nu_c by >180 Hz vs K26_Lam0_XiInf; Pol_ESC drops nu_c(1e8 K) < 150 Hz
    assert res_n["Pol_HAL_Xi_all"]["nu_c"][1] < res_n["K26_Lam0_XiInf"]["nu_c"][1] - 180.0
    assert res_n["Pol_ESC_Xi_all"]["nu_c"][2] < 150.0
    # (2) Warm/hot overdamped regime: Pol_HAL enhances nu_c(2e8 K) > K26 + 50 Hz; Pol_ESC enhances nu_c(5e8 K) > 2*K26!
    assert res_n["Pol_HAL_Xi_all"]["nu_c"][3] > res_n["K26_Lam0_XiInf"]["nu_c"][3] + 50.0
    assert res_n["Pol_ESC_Xi_all"]["nu_c"][5] > 2.0 * res_n["K26_Lam0_XiInf"]["nu_c"][5]

    print("\n  [3C] BNS Inspiral Core Heating (1.85 + 1.4 Msun, nu_GW: 10->1000 Hz, T_init=1e7 K):")
    insp = {}
    for nm in ("K26_Lam0_XiInf", "Bare_HAL_Xi", "Pol_HAL_Xi_all", "Bare_ESC_Xi", "Pol_ESC_Xi_all"):
        Tf, dphi = compute_inspiral_heating(s185, modA, nb_A, resA["zw"], resA["lw"], scens[nm], T_init_K=1e7)
        insp[nm] = (Tf, dphi)
        print(f"    {nm:14s}: T_final = {Tf/1e8:.3f} x 10^8 K, Delta_phi_diss = {dphi:.3e} rad")

    # Inspiral assertions:
    # (1) Reproduces Kantor et al. (2026) arXiv:2608.28000 ~5e8 K ceiling for K26_Lam0_XiInf!
    assert 4.5e8 < insp["K26_Lam0_XiInf"][0] < 5.5e8
    # (2) Pol_HAL_Xi_all preserves runaway heating (>4.5e8 K via weakly-paired outer shell), while Pol_ESC_Xi_all exhibits thermal lockout (<0.2e8 K)!
    assert insp["Pol_HAL_Xi_all"][0] > 4.5e8
    assert insp["Pol_ESC_Xi_all"][0] < 0.2e8 and insp["Pol_ESC_Xi_all"][1] < 1e-12

    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start:.2f}s (exit 0)")
    print("=" * 78)

if __name__ == "__main__":
    main()
