#!/usr/bin/env python3
"""
Deterministic, offline verification script for Physics Commons PC-000780 (PC-780):
"Robustness of gap-gene expression boundaries after maternal gradients fade"

Uses Python 3 stdlib + numpy + scipy ONLY. Zero external file or network dependencies.
Reproduces every analytical identity, bifurcation threshold, Freidlin-Wentzell barrier,
spatial Chemical Langevin Equation (CLE) stability curve (with chi-square/Garwood 95%
confidence intervals, high-statistics zero-pinning periodic-ring benchmark, and rigorous
microscopic offset tests including matched-dt substepped bounded 8-state CTMC promoter
switching with two-sample F-test ratio CIs and pinned/unpinned rate-scaling + adiabatic
sequestration comparisons), corrected asymmetric traveling-wave theory, and real
Drosophila Verd et al. (2017/2018) circuit sweeps (using one consistent unified survival
criterion 0.15 g_max strictly intact at t=44.0 min across both published S1 Data T1 and
synthetic tanh profiles, full threshold sensitivity at 0.10/0.15/0.20 g_max, and explicit
separation of all-NN vs. repressive-only NN scaling) reported in SOLUTION.md and CHANGES.md,
checking all quantitative claims via asserts.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eig, eigvals, solve_banded
from scipy.optimize import brentq
from scipy.stats import chi2, f as fdist

T_START = time.time()
N_WORKERS = min(8, os.cpu_count() or 1)

# ==============================================================================
# SHARED PARAMETERS: Majka et al. (2024) PLOS Comput. Biol. 20(12):e1012555
# S1 Text Table A & Pabra-GGG (https://github.com/TheSokoLab/Pabra-GGG)
# ==============================================================================
r_N = 2.5                           # nuclear radius (um)
VN = (4.0 / 3.0) * np.pi * r_N**3   # 65.449847 um^3
l_nuc = 8.5                         # inter-nuclear spacing (um)
Nz = 40                             # axial nuclear rings (L = 340 um)
Nphi = 8                            # circumferential nuclei per ring
DP = 1.0                            # protein diffusion constant (um^2/s)
k_hop = DP / l_nuc**2               # 0.01384083 s^-1 per axial bond

# S1 Text Table A parameters
beta_A = 0.20                       # s^-1
muM_A = 0.05                        # s^-1
muD_A = 0.005                       # s^-1
kD_on_A = 4.0 / VN                  # s^-1 (dimerization propensity per pair)
kD_off_A = 0.062                    # s^-1
KD_eff = (kD_off_A + muD_A) / kD_on_A
kR_on_A = 20.1 / VN                 # s^-1 (repressor binding)
ks_off_A = 0.06                     # s^-1
Ks_A = ks_off_A / kR_on_A           # 0.195373 dimers/nucleus

# Pabra-GGG inputAI actual simulated rates (1.25x faster turnover at same D_P)
beta_G = 0.25
muM_G = 0.0625
muD_G = 0.00625
kD_on_G = 0.062
kD_off_G = 0.062
KD_eff_G = (kD_off_G + muD_G) / kD_on_G
kR_on_G = 0.31
ks_off_G = 0.06
Ks_G = ks_off_G / kR_on_G

# Isolated unrepressed steady state under exact 2 X1 <-> X2 stoichiometry (Table A)
_Aq = 2.0 * muD_A / KD_eff
n1_ss = (-muM_A + np.sqrt(muM_A**2 + 4.0 * _Aq * beta_A)) / (2.0 * _Aq)
n2_ss = n1_ss**2 / KD_eff
N_ss = n1_ss + 2.0 * n2_ss
X2_ss = n2_ss / VN
gamma_eff_corr = (muM_A * (n1_ss / n2_ss) + 2.0 * muD_A) / (n1_ss / n2_ss + 2.0)
lam_corr = np.sqrt(DP / gamma_eff_corr)
kappa_theor_corr = n2_ss / Ks_A

# Cyclic neighbor index tuples: NNN=(g+2)%4, post->ant=(g+1)%4, ant->post=(g+3)%4
I_NNN = (2, 3, 0, 1)
I_PA = (1, 2, 3, 0)
I_AP = (3, 0, 1, 2)


# 1D discrete Neumann and periodic Laplacians
def make_L_neu(nz):
    L = np.zeros((nz, nz))
    for i in range(nz):
        if i > 0:
            L[i, i - 1] = 1.0; L[i, i] -= 1.0
        if i < nz - 1:
            L[i, i + 1] = 1.0; L[i, i] -= 1.0
    return L


L1_NEU = make_L_neu(Nz)
L1_PER = L1_NEU.copy()
L1_PER[0, -1] = 1.0; L1_PER[0, 0] = -2.0
L1_PER[-1, 0] = 1.0; L1_PER[-1, -1] = -2.0


def exp_mle_ci(tot_t, nd):
    """Chi-square (Garwood) 95% CI for exponential mean lifetime from Type-I censored total
    exposure tot_t and nd events (exact for Poisson exposure and d=0 lower bound; standard
    conservative interval under Type-I exponential censoring)."""
    tau = tot_t / nd if nd > 0 else np.inf
    lo = 2.0 * tot_t / chi2.ppf(0.975, 2 * nd + 2)
    hi = (2.0 * tot_t / chi2.ppf(0.025, 2 * nd)) if nd > 0 else np.inf
    return tau, lo, hi


def exp_ratio_ci(r1, r2):
    """Two-sample F-distribution 95% CI and two-sided p-value for exponential lifetime ratio tau1 / tau2."""
    d1, d2 = r1["nd"], r2["nd"]
    if d1 <= 0 or d2 <= 0:
        return np.inf, np.nan, np.nan, np.nan
    rat = r1["tau"] / r2["tau"]
    lo = rat / fdist.ppf(0.975, 2 * d1, 2 * d2)
    hi = rat / fdist.ppf(0.025, 2 * d1, 2 * d2)
    p = 2.0 * min(fdist.cdf(rat, 2 * d1, 2 * d2), 1.0 - fdist.cdf(rat, 2 * d1, 2 * d2))
    return rat, lo, hi, p


def build_Kinv_and_koff(kappa, eta=1.0, unidir=False, Ks=Ks_A, kso=ks_off_A):
    Kw = kappa * Ks
    Kinv = np.zeros((4, 4)); koff = np.zeros((4, 4))
    for g, r in [(0, 2), (2, 0), (1, 3), (3, 1)]:
        Kinv[g, r] = 1.0 / Ks; koff[g, r] = kso
    for g, r in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        Kinv[g, r] = (1.0 / Kw) if unidir else (eta / Kw)
        koff[g, r] = (kappa * kso) if unidir else ((kappa / eta) * kso)
    for g, r in [(1, 0), (2, 1), (3, 2), (0, 3)]:
        Kinv[g, r] = 0.0 if unidir else (1.0 / (eta * Kw))
        koff[g, r] = np.inf if unidir else ((kappa * eta) * kso)
    return Kinv, koff


def cyclic_rates(kappa, eta=1.0, unidir=False, Ks=Ks_A, kso=ks_off_A):
    Kw = kappa * Ks
    ki0 = 1.0 / Ks; ko0 = kso
    ki1 = (1.0 / Kw) if unidir else (eta / Kw)
    ko1 = (kappa * kso) if unidir else ((kappa / eta) * kso)
    ki2 = 0.0 if unidir else (1.0 / (eta * Kw))
    ko2 = 1e30 if unidir else ((kappa * eta) * kso)
    return ki0, ki1, ki2, ko0, ko1, ko2


def n1_n2_derivs(N, KD=KD_eff):
    Np = np.maximum(0.0, N)
    sq = np.sqrt(KD**2 + 8.0 * KD * Np)
    n1 = 0.25 * (sq - KD)
    n2 = 0.5 * (Np - n1)
    dn1 = KD / sq
    dn2 = 0.5 * (1.0 - dn1)
    return n1, n2, dn1, dn2


def solve_n1_n2_seq(N_tot, KD, Ks, Kw):
    """Newton inversion (<1e-12 residual) of the adiabatic mass-action promoter-dimer sequestration relation:
    N_tot = n1 + 2*n2_free + 2*(n2_free/(Ks+n2_free) + 2*n2_free/(Kw+n2_free)), n1 = sqrt(KD*n2_free)."""
    Np = np.maximum(0.0, N_tot)
    sKD = np.sqrt(KD)
    y = (-sKD + np.sqrt(KD + 8.0 * Np)) * 0.25
    for _ in range(4):
        y2 = y * y
        d1 = Ks + y2; d2 = Kw + y2
        F = sKD * y + 2.0 * y2 + 2.0 * (y2 / d1 + 2.0 * y2 / d2) - Np
        dF = sKD + 4.0 * y + 4.0 * y * (Ks / (d1 * d1) + 2.0 * Kw / (d2 * d2))
        y = np.maximum(0.0, y - F / dF)
    return sKD * y, y * y


def compute_f_Sprom_cyclic(n2, ki0, ki1, ki2, ko0, ko1, ko2,
                           pin_ant=1.0, pin_post=1.0, alpha_auto=0.0, c_basal=1.0, k_auto_off=0.06):
    """Exact 8-state OR-logic f and S_prom using cyclic indexing."""
    u0 = ki0 * n2[..., I_NNN, :]
    u1 = ki1 * n2[..., I_PA, :]
    u2 = ki2 * n2[..., I_AP, :]
    o0 = ko0 * (1.0 + u0)
    o1 = ko1 * (1.0 + u1)
    o2 = ko2 * (1.0 + u2)
    f_rep = 1.0 / ((1.0 + u0) * (1.0 + u1) * (1.0 + u2))
    ssum = (u0 / o0 + u1 / o1 + u2 / o2
            + (u0 * u1) / (o0 + o1) + (u0 * u2) / (o0 + o2) + (u1 * u2) / (o1 + o2)
            + (u0 * u1 * u2) / (o0 + o1 + o2))
    if alpha_auto > 0.0 or c_basal != 1.0:
        ua = (alpha_auto / n2_ss) * n2
        f_act = (c_basal + ua) / (1.0 + ua)
        f = f_rep * f_act
        Sprom = 2.0 * (f * f) * ssum
        if alpha_auto > 0.0 and c_basal < 1.0:
            om_a = k_auto_off * (1.0 + ua)
            p_a = ua / (1.0 + ua)
            Sprom = Sprom + 2.0 * ((1.0 - c_basal) * f_rep)**2 * p_a * (1.0 - p_a) / om_a
    else:
        f = f_rep
        Sprom = 2.0 * (f * f) * ssum
    if pin_ant > 0.0:
        f[..., 0, 0] = (1.0 - pin_ant) * f[..., 0, 0] + pin_ant
        Sprom[..., 0, 0] *= (1.0 - pin_ant)**2
    if pin_post > 0.0:
        f[..., 0, -1] = (1.0 - pin_post) * f[..., 0, -1] + pin_post
        Sprom[..., 0, -1] *= (1.0 - pin_post)**2
    return f, Sprom


def drift_jac_gen(N_flat, Kinv, nz=Nz, Lmat=L1_NEU, pin_ant=1.0, pin_post=1.0,
                  alpha_auto=0.0, c_basal=1.0):
    N = N_flat.reshape(4, nz)
    n1, n2, dn1, dn2 = n1_n2_derivs(N)
    f_rep = np.ones((4, nz))
    for g in range(4):
        for r in range(4):
            if r != g and Kinv[g, r] > 0.0:
                f_rep[g] /= (1.0 + Kinv[g, r] * n2[r])
    if alpha_auto > 0.0 or c_basal != 1.0:
        ua = (alpha_auto / n2_ss) * n2
        f_act = (c_basal + ua) / (1.0 + ua)
        df_act = (1.0 - c_basal) * (alpha_auto / n2_ss) / (1.0 + ua)**2
    else:
        f_act = np.ones((4, nz)); df_act = np.zeros((4, nz))
    f = f_act * f_rep
    df_dn2 = np.zeros((4, 4, nz))
    for g in range(4):
        df_dn2[g, g] = df_act[g] * f_rep[g]
        for r in range(4):
            if r != g and Kinv[g, r] > 0.0:
                df_dn2[g, r] = -f[g] * Kinv[g, r] / (1.0 + Kinv[g, r] * n2[r])
    if pin_ant > 0.0:
        f[0, 0] = (1.0 - pin_ant) * f[0, 0] + pin_ant
        df_dn2[0, :, 0] *= (1.0 - pin_ant)
    if pin_post > 0.0:
        f[0, -1] = (1.0 - pin_post) * f[0, -1] + pin_post
        df_dn2[0, :, -1] *= (1.0 - pin_post)
    b = beta_A * f - muM_A * n1 - 2.0 * muD_A * n2 + k_hop * (N @ Lmat.T)
    J = np.zeros((4 * nz, 4 * nz))
    idx = np.arange(nz)
    for g in range(4):
        ig = g * nz
        J[ig:ig + nz, ig:ig + nz] = k_hop * Lmat
        J[ig + idx, ig + idx] += -muM_A * dn1[g] - 2.0 * muD_A * dn2[g]
        for r in range(4):
            ir = r * nz
            J[ig + idx, ir + idx] += beta_A * df_dn2[g, r] * dn2[r]
    return b.ravel(), J


def drift_jac_160(N_flat, Kinv, pin_ant=1.0, pin_post=1.0,
                  alpha_auto=0.0, c_basal=1.0, periodic=False):
    return drift_jac_gen(N_flat, Kinv, nz=Nz, Lmat=(L1_PER if periodic else L1_NEU),
                         pin_ant=pin_ant, pin_post=pin_post, alpha_auto=alpha_auto, c_basal=c_basal)


def diffusion_tridiag(N_flat, kappa, eta=1.0, unidir=False, pin_ant=1.0, pin_post=1.0,
                      alpha_auto=0.0, c_basal=1.0, rho_SE=1.0, b_burst=0.0,
                      scale_burst_by_SE=True, Nphi_eff=Nphi):
    N = N_flat.reshape(4, Nz)
    n1, n2, _, _ = n1_n2_derivs(N)
    n1_r = np.maximum(1e-3, n1); n2_r = np.maximum(1e-3, n2)
    f, Sprom = compute_f_Sprom_cyclic(n2, *cyclic_rates(kappa, eta, unidir),
                                      pin_ant=pin_ant, pin_post=pin_post,
                                      alpha_auto=alpha_auto, c_basal=c_basal)
    inv_Nphi = 1.0 / float(Nphi_eff)
    b_eff = (rho_SE * b_burst) if scale_burst_by_SE else b_burst
    v_loc = inv_Nphi * (beta_A * f * (1.0 + b_eff) + rho_SE * (beta_A**2) * Sprom
                        + muM_A * n1_r + 4.0 * muD_A * n2_r)
    v_bond = inv_Nphi * k_hop * ((n1_r[:, :-1] + n1_r[:, 1:]) + 4.0 * (n2_r[:, :-1] + n2_r[:, 1:]))
    return v_loc, v_bond


def solve_G_inv(v_loc, v_bond, vec_flat):
    vec = vec_flat.reshape(4, Nz)
    out = np.zeros_like(vec)
    for g in range(4):
        diag = v_loc[g].copy()
        diag[:-1] += v_bond[g]; diag[1:] += v_bond[g]
        off = -v_bond[g]
        ab = np.zeros((3, Nz))
        ab[0, 1:] = off; ab[1, :] = diag; ab[2, :-1] = off
        out[g] = solve_banded((1, 1), ab, vec[g], overwrite_ab=True, overwrite_b=False)
    return out.ravel()


def find_ss_160(N_guess, Kinv, pin_ant=1.0, pin_post=1.0, alpha_auto=0.0,
                c_basal=1.0, periodic=False, max_iter=45):
    y = np.maximum(0.0, N_guess.copy())
    I = np.eye(4 * Nz)
    for _ in range(max_iter):
        b, J = drift_jac_160(y, Kinv, pin_ant, pin_post, alpha_auto, c_basal, periodic)
        nb = np.linalg.norm(b)
        if nb < 1e-11:
            return y, True
        try:
            dx = np.linalg.solve(J, -b)
        except np.linalg.LinAlgError:
            dx = np.linalg.solve(J - 1e-3 * I, -b)
        yt = y + dx
        if np.min(yt) >= -1e-9:
            yt = np.maximum(0.0, yt)
            bt, _ = drift_jac_160(yt, Kinv, pin_ant, pin_post, alpha_auto, c_basal, periodic)
            if np.linalg.norm(bt) < nb or np.linalg.norm(bt) < 1e-7:
                y = yt; continue
        ok_s = False
        for lp in [1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0]:
            dx = np.linalg.solve(J - lp * I, -b)
            yt = np.maximum(0.0, y + dx)
            bt, _ = drift_jac_160(yt, Kinv, pin_ant, pin_post, alpha_auto, c_basal, periodic)
            if np.linalg.norm(bt) < nb:
                y = yt; ok_s = True; break
        if not ok_s:
            return y, (nb < 1e-7)
    b, _ = drift_jac_160(y, Kinv, pin_ant, pin_post, alpha_auto, c_basal, periodic)
    return y, (np.linalg.norm(b) < 1e-7)


def init_5_gen(nz=Nz, n_ss=N_ss):
    N = np.zeros((4, nz))
    w = nz // 5
    for g, i0, i1 in [(0, 0, w), (1, w, 2 * w), (2, 2 * w, 3 * w), (3, 3 * w, 4 * w), (0, 4 * w, nz)]:
        N[g, i0:i1] = n_ss
    return N.ravel()


def det_survival_h(kappa, eta=1.0, unidir=False, pin_ant=1.0, pin_post=1.0, T_max_h=120.0):
    Kinv, _ = build_Kinv_and_koff(kappa, eta=eta, unidir=unidir)
    def ev(t, y):
        N = y.reshape(4, Nz); tot = N.sum(axis=1); s = max(1e-9, tot.sum())
        return min(0.45 - max(tot[0], tot[2]) / s, 0.43 - max(tot[1], tot[3]) / s)
    ev.terminal = True; ev.direction = -1
    sol = solve_ivp(lambda t, y: drift_jac_160(y, Kinv, pin_ant, pin_post)[0],
                    [0.0, T_max_h * 3600.0], init_5_gen(), method='BDF',
                    jac=lambda t, y: drift_jac_160(y, Kinv, pin_ant, pin_post)[1],
                    events=ev, rtol=1e-6, atol=1e-8)
    return (sol.t_events[0][0] / 3600.0) if len(sol.t_events[0]) > 0 else np.inf


def det_unpinned_seq_h(kappa, use_ggg=True, use_seq=True, T_max_h=200.0):
    b, mM, mD, KD, Ks = (beta_G, muM_G, muD_G, KD_eff_G, Ks_G) if use_ggg else (beta_A, muM_A, muD_A, KD_eff, Ks_A)
    Kw = kappa * Ks
    Aq = 2.0 * mD / KD
    n1s = (-mM + np.sqrt(mM**2 + 4.0 * Aq * b)) / (2.0 * Aq)
    n2s = n1s**2 / KD
    bnds = (n2s / (Ks + n2s) + 2.0 * n2s / (Kw + n2s)) if use_seq else 0.0
    Nss_loc = n1s + 2.0 * n2s + 2.0 * bnds

    def rhs(t, y):
        N = y.reshape(4, Nz)
        if use_seq:
            n1, n2 = solve_n1_n2_seq(N, KD, Ks, Kw)
        else:
            n1, n2, _, _ = n1_n2_derivs(N, KD=KD)
        f = 1.0 / ((1.0 + n2[list(I_NNN)] / Ks) * (1.0 + n2[list(I_PA)] / Kw) * (1.0 + n2[list(I_AP)] / Kw))
        N_mob = n1 + 2.0 * n2
        return (b * f - mM * n1 - 2.0 * mD * n2 + k_hop * (N_mob @ L1_NEU.T)).ravel()

    def ev(t, y):
        N = y.reshape(4, Nz); tot = N.sum(axis=1); s = max(1e-9, tot.sum())
        return min(0.45 - max(tot[0], tot[2]) / s, 0.43 - max(tot[1], tot[3]) / s)
    ev.terminal = True; ev.direction = -1
    sol = solve_ivp(rhs, [0.0, T_max_h * 3600.0], init_5_gen(Nz, Nss_loc), method='BDF',
                    events=ev, rtol=1e-6, atol=1e-8)
    return (sol.t_events[0][0] / 3600.0) if len(sol.t_events[0]) > 0 else np.inf


def run_cle(kappa, n_traj=60, T_max_h=6.0, dt=5.0, seed=42,
            eta=1.0, unidir=False, pin_ant=1.0, pin_post=1.0, periodic=False,
            alpha_auto=0.0, c_basal=1.0, rho_SE=1.0, b_burst=0.0,
            scale_burst_by_SE=True, Nphi_eff=Nphi, relax_h=0.5,
            handoff_t_min=None, eta_early=1.0, eta_late=None, track_shifts=False,
            use_ggg=False, use_seq=False, prom_scale=1.0):
    rng = np.random.default_rng(seed)
    if use_ggg:
        b, mM, mD, KD, Ks, kso = beta_G, muM_G, muD_G, KD_eff_G, Ks_G, ks_off_G
    else:
        b, mM, mD, KD, Ks, kso = beta_A, muM_A, muD_A, KD_eff, Ks_A, ks_off_A
    Kw = kappa * Ks
    Aq = 2.0 * mD / KD
    n1s = (-mM + np.sqrt(mM**2 + 4.0 * Aq * b)) / (2.0 * Aq)
    n2s = n1s**2 / KD
    bnds = (n2s / (Ks + n2s) + 2.0 * n2s / (Kw + n2s)) if use_seq else 0.0
    Nss_loc = n1s + 2.0 * n2s + 2.0 * bnds

    r_main = cyclic_rates(kappa, eta=eta, unidir=unidir, Ks=Ks, kso=kso)
    r_rel = cyclic_rates(kappa, eta=(eta_early if handoff_t_min is not None else 1.0), unidir=False, Ks=Ks, kso=kso)
    if handoff_t_min is not None:
        r_early = r_rel
        r_late = cyclic_rates(kappa, eta=(eta if eta_late is None else eta_late), unidir=unidir, Ks=Ks, kso=kso)

    N = np.zeros((n_traj, 4, Nz))
    if periodic:
        for g, i0, i1 in [(0, 0, 10), (1, 10, 20), (2, 20, 30), (3, 30, 40)]:
            N[:, g, i0:i1] = Nss_loc
    else:
        for g, i0, i1 in [(0, 0, 8), (1, 8, 16), (2, 16, 24), (3, 24, 32), (0, 32, 40)]:
            N[:, g, i0:i1] = Nss_loc
    inv_Nphi = 1.0 / float(Nphi_eff)
    sqrt_dt = np.sqrt(dt)
    n_relax = int(relax_h * 3600.0 / dt)
    n_steps = int(T_max_h * 3600.0 / dt)
    check_every = max(1, int(180.0 / dt))
    b_eff = (rho_SE * b_burst) if scale_burst_by_SE else b_burst
    K2 = KD * KD; K8 = 8.0 * KD
    lap_buf = np.empty_like(N)

    def step(N_cur, rates):
        if use_seq:
            n1, n2 = solve_n1_n2_seq(N_cur, KD, Ks, Kw)
            N_mob = n1 + 2.0 * n2
        else:
            sq = np.sqrt(K2 + K8 * N_cur)
            n1 = 0.25 * (sq - KD)
            n2 = 0.5 * (N_cur - n1)
            N_mob = N_cur
        f, Sprom = compute_f_Sprom_cyclic(n2, *rates, pin_ant=pin_ant, pin_post=pin_post,
                                          alpha_auto=alpha_auto, c_basal=c_basal)
        M = N_cur.shape[0]
        lap = lap_buf[:M]
        lap[:, :, 1:-1] = N_mob[:, :, :-2] - 2.0 * N_mob[:, :, 1:-1] + N_mob[:, :, 2:]
        if periodic:
            lap[:, :, 0] = N_mob[:, :, -1] - 2.0 * N_mob[:, :, 0] + N_mob[:, :, 1]
            lap[:, :, -1] = N_mob[:, :, -2] - 2.0 * N_mob[:, :, -1] + N_mob[:, :, 0]
        else:
            lap[:, :, 0] = N_mob[:, :, 1] - N_mob[:, :, 0]
            lap[:, :, -1] = N_mob[:, :, -2] - N_mob[:, :, -1]
        drift = b * f - mM * n1 - 2.0 * mD * n2 + k_hop * lap
        vloc = inv_Nphi * (b * f * (1.0 + b_eff) + prom_scale * rho_SE * (b**2) * Sprom
                           + mM * n1 + 4.0 * mD * n2)
        out = N_cur + drift * dt + rng.standard_normal(N_cur.shape) * np.sqrt(np.maximum(0.0, vloc)) * sqrt_dt
        if periodic:
            n1_nx = np.roll(n1, -1, axis=2); n2_nx = np.roll(n2, -1, axis=2)
            vbnd = inv_Nphi * k_hop * ((n1 + n1_nx) + 4.0 * (n2 + n2_nx))
            fl = rng.standard_normal(vbnd.shape) * np.sqrt(np.maximum(0.0, vbnd)) * sqrt_dt
            out += fl - np.roll(fl, 1, axis=2)
        else:
            vbnd = inv_Nphi * k_hop * ((n1[:, :, :-1] + n1[:, :, 1:]) + 4.0 * (n2[:, :, :-1] + n2[:, :, 1:]))
            fl = rng.standard_normal(vbnd.shape) * np.sqrt(np.maximum(0.0, vbnd)) * sqrt_dt
            out[:, :, :-1] += fl
            out[:, :, 1:] -= fl
        np.maximum(0.0, out, out=out)
        return out

    for _ in range(n_relax):
        N = step(N, r_rel)

    z_um = np.arange(Nz, dtype=float) * l_nuc
    comC_0 = np.sum(N[:, 2, :] * z_um[None, :], axis=1) / np.maximum(1e-6, N[:, 2, :].sum(axis=1))
    comC_1h = np.full(n_traj, np.nan)
    tot = N.sum(axis=2); Ns = np.maximum(1e-9, tot.sum(axis=1))
    valid = (np.maximum(tot[:, 0], tot[:, 2]) / Ns <= 0.45) & (np.maximum(tot[:, 1], tot[:, 3]) / Ns <= 0.43)
    alive = valid.copy(); fpt = np.full(n_traj, T_max_h); fpt[~valid] = 0.0
    pw = np.full(n_traj, -1, dtype=int)
    step_1h = int(round(3600.0 / dt)); surv_1h = np.nan

    for st in range(1, n_steps + 1):
        if not np.any(alive):
            if np.isnan(surv_1h) and st >= step_1h:
                surv_1h = 0.0
            break
        rc = (r_early if (st * dt / 60.0 < handoff_t_min) else r_late) if (handoff_t_min is not None) else r_main
        if np.all(alive):
            N = step(N, rc)
        else:
            N[alive] = step(N[alive], rc)
        if st % check_every == 0:
            t_h = st * dt / 3600.0
            ta = N[alive].sum(axis=2); Nsa = np.maximum(1e-9, ta.sum(axis=1))
            lAC = np.maximum(ta[:, 0], ta[:, 2]) / Nsa
            lBD = np.maximum(ta[:, 1], ta[:, 3]) / Nsa
            ex = (lAC > 0.45) | (lBD > 0.43)
            if np.any(ex):
                a_idx = np.where(alive)[0]; e_idx = a_idx[ex]
                fpt[e_idx] = t_h
                for kl, gi in zip(np.where(ex)[0], e_idx):
                    pw[gi] = (0 if ta[kl, 0] < ta[kl, 2] else 2) if (lAC[kl] > 0.45) else (1 if ta[kl, 1] < ta[kl, 3] else 3)
                alive[e_idx] = False
        if st == step_1h:
            surv_1h = float(alive[valid].mean()) if np.any(valid) else 0.0
            if track_shifts and np.any(alive):
                comC_1h[alive] = np.sum(N[alive, 2, :] * z_um[None, :], axis=1) / np.maximum(1e-6, N[alive, 2, :].sum(axis=1))

    nv = int(valid.sum()); nd = int((valid & (~alive)).sum())
    tot_t = float(np.sum(fpt[valid]))
    tau_mle, ci_lo, ci_hi = exp_mle_ci(tot_t, nd)
    pw_cnt = [int((pw[valid] == g).sum()) for g in range(4)]
    dX_C = float(np.nanmean(comC_1h - comC_0)) if track_shifts and np.any(~np.isnan(comC_1h)) else np.nan
    return dict(tau=tau_mle, ci_lo=ci_lo, ci_hi=ci_hi, nd=nd, nv=nv, tot_t=tot_t,
                surv_1h=surv_1h, pw=pw_cnt, dX_C=dX_C)


def run_cle_bounded_prom(kappa, n_traj=20, T_max_h=12.0, dt=2.0, n_sub=4, seed=202,
                         pin_ant=1.0, pin_post=1.0, use_ggg=False, Nphi_eff=Nphi, relax_h=0.5):
    """
    Hybrid bounded-promoter spatial CLE directly testing bounded 8-state dichotomous
    CTMC promoter switching (O_{g,i,m}(t) in {0, 1}, three independent binary repressor sites
    per nucleus across Nphi_eff nuclei per ring, exact two-state finite-time transition
    probabilities substepped at dt_sub = dt / n_sub) against white-noise S_prom.
    """
    rng = np.random.default_rng(seed)
    if use_ggg:
        b, mM, mD, KD, Ks, kso = beta_G, muM_G, muD_G, KD_eff_G, Ks_G, ks_off_G
    else:
        b, mM, mD, KD, Ks, kso = beta_A, muM_A, muD_A, KD_eff, Ks_A, ks_off_A
    Aq = 2.0 * mD / KD
    n1s = (-mM + np.sqrt(mM**2 + 4.0 * Aq * b)) / (2.0 * Aq)
    Nss_loc = n1s + 2.0 * (n1s**2 / KD)

    ki0, ki1, ki2, ko0, ko1, ko2 = cyclic_rates(kappa, eta=1.0, unidir=False, Ks=Ks, kso=kso)
    dt_sub = dt / float(n_sub)

    N = np.zeros((n_traj, 4, Nz))
    for g, i0, i1 in [(0, 0, 8), (1, 8, 16), (2, 16, 24), (3, 24, 32), (0, 32, 40)]:
        N[:, g, i0:i1] = Nss_loc

    K2 = KD * KD; K8 = 8.0 * KD
    sq0 = np.sqrt(K2 + K8 * N); n2_0 = 0.5 * (N - 0.25 * (sq0 - KD))
    u0_0 = ki0 * n2_0[:, I_NNN, :]; u1_0 = ki1 * n2_0[:, I_PA, :]; u2_0 = ki2 * n2_0[:, I_AP, :]
    sh0 = (n_traj, 4, Nz, Nphi_eff)
    # s_all has shape (n_traj, 3, 4, Nz, Nphi_eff) for the 3 independent repressor binding sites
    s_all = np.empty((n_traj, 3, 4, Nz, Nphi_eff), dtype=bool)
    p_init = np.stack([1.0 / (1.0 + u0_0), 1.0 / (1.0 + u1_0), 1.0 / (1.0 + u2_0)], axis=1).astype(np.float32)
    s_all[:] = (rng.random(s_all.shape, dtype=np.float32) < p_init[:, :, :, :, None])

    inv_Nphi = 1.0 / float(Nphi_eff)
    sqrt_dt = np.sqrt(dt)
    lap_buf = np.empty_like(N)
    r_buf = np.empty((n_traj, n_sub, 3, 4, Nz, Nphi_eff), dtype=np.float32)
    ko_vec = np.array([ko0, ko1, ko2], dtype=np.float64)[None, :, None, None]

    def step(N_cur, s_c):
        M = N_cur.shape[0]
        sq = np.sqrt(K2 + K8 * N_cur)
        n1 = 0.25 * (sq - KD)
        n2 = 0.5 * (N_cur - n1)
        u_all = np.stack([ki0 * n2[:, I_NNN, :], ki1 * n2[:, I_PA, :], ki2 * n2[:, I_AP, :]], axis=1)
        e_all = -np.expm1(-ko_vec * (1.0 + u_all) * dt_sub)
        p_01 = (e_all / (1.0 + u_all)).astype(np.float32)[:, None, :, :, :, None]
        p_10 = (e_all * u_all / (1.0 + u_all)).astype(np.float32)[:, None, :, :, :, None]

        rb = r_buf[:M]
        rng.random(dtype=np.float32, out=rb)
        m10 = rb >= p_10
        m01 = rb < p_01
        O_cnt = np.zeros((M, 4, Nz), dtype=np.int32)
        for k_s in range(n_sub):
            s_c = (s_c & m10[:, k_s]) | ((~s_c) & m01[:, k_s])
            O_cnt += (s_c[:, 0] & s_c[:, 1] & s_c[:, 2]).sum(axis=3)
        O_avg = O_cnt.astype(np.float64) * (inv_Nphi / float(n_sub))

        if pin_ant > 0.0:
            O_avg[:, 0, 0] = (1.0 - pin_ant) * O_avg[:, 0, 0] + pin_ant
        if pin_post > 0.0:
            O_avg[:, 0, -1] = (1.0 - pin_post) * O_avg[:, 0, -1] + pin_post

        lap = lap_buf[:M]
        lap[:, :, 1:-1] = N_cur[:, :, :-2] - 2.0 * N_cur[:, :, 1:-1] + N_cur[:, :, 2:]
        lap[:, :, 0] = N_cur[:, :, 1] - N_cur[:, :, 0]
        lap[:, :, -1] = N_cur[:, :, -2] - N_cur[:, :, -1]

        drift = b * O_avg - mM * n1 - 2.0 * mD * n2 + k_hop * lap
        vloc = inv_Nphi * (b * O_avg + mM * n1 + 4.0 * mD * n2)
        vbnd = inv_Nphi * k_hop * ((n1[:, :, :-1] + n1[:, :, 1:]) + 4.0 * (n2[:, :, :-1] + n2[:, :, 1:]))
        out = N_cur + drift * dt + rng.standard_normal(N_cur.shape) * np.sqrt(np.maximum(0.0, vloc)) * sqrt_dt
        fl = rng.standard_normal(vbnd.shape) * np.sqrt(np.maximum(0.0, vbnd)) * sqrt_dt
        out[:, :, :-1] += fl
        out[:, :, 1:] -= fl
        np.maximum(0.0, out, out=out)
        return out, s_c

    n_relax = int(relax_h * 3600.0 / dt)
    n_steps = int(T_max_h * 3600.0 / dt)
    check_every = max(1, int(180.0 / dt))

    for _ in range(n_relax):
        N, s_all = step(N, s_all)

    tot = N.sum(axis=2); Ns = np.maximum(1e-9, tot.sum(axis=1))
    valid = (np.maximum(tot[:, 0], tot[:, 2]) / Ns <= 0.45) & (np.maximum(tot[:, 1], tot[:, 3]) / Ns <= 0.43)
    alive = valid.copy(); fpt = np.full(n_traj, T_max_h); fpt[~valid] = 0.0
    pw = np.full(n_traj, -1, dtype=int)

    for st in range(1, n_steps + 1):
        if not np.any(alive):
            break
        if np.all(alive):
            N, s_all = step(N, s_all)
        else:
            N[alive], s_all[alive] = step(N[alive], s_all[alive])
        if st % check_every == 0:
            t_h = st * dt / 3600.0
            ta = N[alive].sum(axis=2); Nsa = np.maximum(1e-9, ta.sum(axis=1))
            lAC = np.maximum(ta[:, 0], ta[:, 2]) / Nsa
            lBD = np.maximum(ta[:, 1], ta[:, 3]) / Nsa
            ex = (lAC > 0.45) | (lBD > 0.43)
            if np.any(ex):
                a_idx = np.where(alive)[0]; e_idx = a_idx[ex]
                fpt[e_idx] = t_h
                for kl, gi in zip(np.where(ex)[0], e_idx):
                    pw[gi] = (0 if ta[kl, 0] < ta[kl, 2] else 2) if (lAC[kl] > 0.45) else (1 if ta[kl, 1] < ta[kl, 3] else 3)
                alive[e_idx] = False

    nv = int(valid.sum()); nd = int((valid & (~alive)).sum())
    tot_t = float(np.sum(fpt[valid]))
    tau_mle, ci_lo, ci_hi = exp_mle_ci(tot_t, nd)
    pw_cnt = [int((pw[valid] == g).sum()) for g in range(4)]
    return dict(tau=tau_mle, ci_lo=ci_lo, ci_hi=ci_hi, nd=nd, nv=nv, tot_t=tot_t, pw=pw_cnt)


def _cle_worker(kwargs):
    return run_cle(**kwargs)


def _bp_worker(kwargs):
    return run_cle_bounded_prom(**kwargs)


def _find_eta_c_worker(args):
    kap, nz = args
    Lm = make_L_neu(nz)
    y0 = init_5_gen(nz, N_ss)
    lo_e, hi_e = 1.0, 1.12
    for _ in range(11):
        mid = 0.5 * (lo_e + hi_e)
        Km, _ = build_Kinv_and_koff(kap, eta=mid)
        sol = solve_ivp(lambda t, y: drift_jac_gen(y, Km, nz=nz, Lmat=Lm)[0], [0, 360000.0], y0,
                        method='BDF', jac=lambda t, y: drift_jac_gen(y, Km, nz=nz, Lmat=Lm)[1])
        N = sol.y[:, -1].reshape(4, nz); fr = N.sum(axis=1) / N.sum()
        b_end = np.linalg.norm(drift_jac_gen(sol.y[:, -1], Km, nz=nz, Lmat=Lm)[0])
        if max(fr[0], fr[2]) <= 0.45 and max(fr[1], fr[3]) <= 0.43 and fr.min() > 0.08 and b_end < 1e-4:
            lo_e = mid
        else:
            hi_e = mid
    return 0.5 * (lo_e + hi_e)


# ==============================================================================
# BLOCK 7 SHARED CONSTANTS & PICKLABLE WORKERS (Verd et al. 2017/2018)
# ==============================================================================
R_v = np.array([10.0001, 16.9328, 15.9656, 13.0138]) / 60.0       # s^-1 [hb, Kr, gt, kni]
t_half_v = np.array([15.4725, 9.6659, 9.6622, 19.9993]) * 60.0    # s
lam_v = np.log(2.0) / t_half_v
gmax_v = R_v / lam_v
W_v = np.array([
    [ 0.0102,  0.0000,  0.0246, -0.2625],  # hb
    [-0.0040,  0.0113, -0.2723, -0.0106],  # Kr
    [-0.0060, -0.3882,  0.0047,  0.0162],  # gt
    [-0.1821,  0.0000, -0.0642,  0.0055],  # kni
])
# External input matrix E_v ordered as [Bcd, Cad, Tll, Hkb] matching S1 Data columns
E_v = np.array([
    [ 0.0790,  0.0016, -0.8470,  0.1702],  # hb
    [ 0.0691,  0.0244,  0.0000, -3.1254],  # Kr
    [ 0.0912,  0.0258,  0.0000, -0.0947],  # gt
    [ 0.0000,  0.0276,  0.0000, -0.7241],  # kni
])
h_v = np.array([-2.5, -2.5, -2.5, -2.5])

# Published C14A T1..T8 experimental protein & maternal profiles (Verd 2018 S1 Data / Surkova 2008)
Z_EXP = np.linspace(35.0, 92.8, 35)
MAT_REL_T = np.array([0.0, 6.25, 12.5, 18.75, 25.0, 31.25, 37.5, 43.75])
G_EXP_T1 = np.array([[156.31, 152.54, 145.74, 138.94, 127.49, 112.25, 93.63, 73.56, 53.4, 36.43, 23.96, 15.39, 9.56, 5.77, 3.32, 1.44, 0.19, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.15, 1.34, 2.61, 3.7, 5.31, 6.12, 6.89], [9.11, 11.82, 16.32, 23.73, 32.53, 43.92, 57.13, 67.76, 78.5, 88.31, 92.36, 95.36, 94.17, 88.73, 78.65, 65.61, 50.75, 36.41, 24.21, 15.89, 10.44, 6.98, 4.46, 2.55, 1.62, 0.92, 0.55, 0.21, 0.0, 0.0, 0.0, 0.11, 0.34, 0.56, 0.55], [56.4, 48.05, 36.59, 24.29, 14.32, 8.2, 4.27, 2.54, 1.27, 0.81, 0.38, 0.3, 0.01, 0.0, 0.0, 0.11, 0.7, 2.15, 4.53, 8.23, 14.65, 22.09, 31.39, 40.91, 49.48, 56.68, 59.87, 62.17, 60.22, 55.02, 48.49, 42.85, 37.06, 31.27, 27.45], [0.12, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.14, 1.04, 1.71, 3.75, 7.95, 13.79, 24.23, 37.4, 51.41, 63.38, 72.37, 74.3, 74.07, 69.04, 59.8, 49.14, 36.34, 25.44, 16.43, 10.68, 6.17, 3.75, 2.49, 1.35, 1.04, 0.66, 0.69, 0.0]])
G_EXP_T8 = np.array([[143.99, 139.61, 140.19, 142.22, 160.44, 169.94, 125.97, 73.44, 36.37, 17.96, 9.16, 4.78, 2.65, 1.67, 1.02, 0.68, 0.25, 0.0, 0.0, 0.0, 0.0, 0.0, 0.02, 4.02, 17.99, 43.91, 70.85, 89.85, 106.11, 110.21, 97.5, 73.87, 45.73, 23.39, 12.59], [4.46, 5.83, 10.66, 20.37, 46.52, 104.6, 151.26, 183.84, 189.72, 199.78, 190.96, 169.5, 124.37, 98.37, 67.8, 34.61, 17.37, 8.39, 4.05, 2.1, 1.49, 1.02, 0.33, 0.0, 0.0, 0.08, 0.17, 0.05, 0.0, 0.0, 0.0, 0.0, 0.0, 2.56, 5.28], [188.67, 145.23, 80.28, 30.06, 9.63, 3.24, 1.78, 1.29, 1.35, 1.36, 0.97, 0.5, 0.03, 0.06, 0.0, 0.09, 4.11, 20.51, 56.68, 99.22, 131.78, 146.1, 132.97, 102.89, 70.55, 41.11, 20.6, 9.95, 4.55, 2.13, 0.43, 0.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 2.48, 1.46, 0.3, 0.32, 1.68, 4.56, 4.54, 15.62, 40.91, 66.63, 102.13, 146.87, 184.68, 170.99, 162.83, 134.34, 89.83, 52.34, 31.46, 17.97, 9.62, 5.77, 5.41, 3.97, 2.57, 1.4, 0.18, 0.54, 0.32, 0.0, 0.0, 0.0]])
MAT_EXP_T1_T8 = np.array([[[50.86, 46.68, 42.57, 38.23, 34.26, 30.56, 27.29, 24.5, 21.49, 19.16, 16.62, 14.63, 12.76, 11.16, 9.69, 8.05, 7.2, 5.84, 4.74, 4.02, 3.24, 2.69, 2.03, 1.57, 1.17, 0.66, 0.18, 0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [28.58, 30.88, 35.49, 42.39, 47.3, 55.62, 60.46, 66.24, 75.01, 80.34, 86.87, 94.02, 96.65, 102.79, 106.47, 110.39, 114.24, 115.88, 114.1, 117.22, 118.2, 117.67, 117.74, 118.25, 116.93, 115.65, 109.22, 107.89, 105.26, 101.93, 102.1, 100.61, 99.37, 96.41, 93.48], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.19, 1.06, 1.7, 3.92, 5.99, 8.83, 12.98, 19.94, 29.4, 39.28, 49.81, 61.15, 71.4, 73.73], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.79, 3.49, 5.89, 9.39, 17.14, 26.09, 36.01, 48.36]], [[44.65, 41.2, 37.1, 33.31, 30.11, 26.08, 23.34, 20.3, 17.89, 15.27, 13.42, 11.55, 10.03, 8.6, 7.23, 6.05, 5.06, 4.22, 3.41, 2.64, 2.17, 1.67, 1.11, 0.66, 0.33, 0.21, 0.03, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [29.31, 31.37, 36.15, 42.36, 50.98, 54.53, 62.03, 69.29, 77.61, 82.76, 87.68, 93.46, 98.88, 104.98, 107.73, 112.71, 115.2, 117.42, 119.58, 122.32, 123.44, 125.95, 126.47, 126.87, 125.29, 125.96, 126.72, 127.26, 126.5, 127.35, 126.19, 125.75, 123.88, 119.43, 116.73], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.06, 2.34, 7.12, 14.39, 27.34, 48.09, 71.02, 92.06, 102.15, 109.3, 116.83], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.24, 5.68, 7.32, 12.56, 21.48, 35.72, 48.36]], [[39.78, 36.41, 33.21, 29.41, 25.9, 23.0, 20.95, 18.23, 16.04, 14.04, 12.3, 10.56, 8.87, 7.63, 6.26, 5.41, 4.21, 3.28, 2.66, 2.02, 1.58, 1.09, 0.83, 0.43, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [14.32, 18.32, 23.44, 27.82, 33.37, 38.61, 45.37, 52.55, 56.71, 62.41, 69.67, 75.43, 79.71, 84.11, 86.2, 88.6, 91.97, 93.41, 94.91, 98.45, 99.68, 101.32, 102.47, 105.08, 108.91, 112.2, 110.53, 113.06, 111.2, 111.67, 114.09, 113.69, 105.46, 100.35, 85.17], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.73, 1.51, 3.57, 5.79, 10.82, 20.04, 35.42, 63.13, 94.76, 121.02, 137.8, 147.61, 141.65], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 2.11, 7.27, 10.11, 21.38, 39.43, 60.75, 79.32]], [[40.6, 38.01, 34.74, 31.0, 27.85, 24.62, 22.07, 19.57, 17.6, 14.98, 12.91, 11.17, 9.38, 7.78, 6.49, 5.15, 4.15, 3.15, 2.56, 1.9, 1.16, 0.66, 0.38, 0.11, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [13.59, 16.96, 22.02, 25.97, 31.74, 36.77, 43.28, 50.09, 55.61, 57.39, 61.21, 65.06, 68.1, 71.19, 72.96, 75.63, 77.29, 78.03, 77.67, 80.44, 83.17, 82.53, 82.5, 85.35, 86.25, 87.46, 92.32, 93.07, 93.35, 94.59, 94.67, 94.7, 89.22, 82.82, 75.45], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.82, 1.61, 1.8, 2.86, 6.0, 10.48, 15.75, 26.44, 46.1, 76.47, 109.7, 138.66, 145.68, 152.31], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 2.72, 4.22, 8.75, 18.83, 30.8, 42.01, 57.33]], [[39.76, 36.01, 32.88, 29.66, 27.1, 24.13, 21.25, 18.72, 16.38, 14.78, 12.99, 11.21, 9.69, 8.15, 6.95, 6.0, 4.92, 4.09, 3.45, 2.78, 2.04, 1.88, 1.84, 1.25, 0.64, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [11.28, 13.25, 16.56, 20.49, 25.06, 31.65, 38.02, 41.68, 43.88, 46.58, 52.11, 57.02, 60.68, 58.8, 64.01, 67.72, 68.27, 68.46, 69.45, 72.3, 74.9, 75.95, 75.74, 83.59, 87.8, 90.36, 90.4, 91.14, 93.23, 96.64, 96.56, 93.5, 85.25, 80.18, 74.22], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.58, 1.72, 2.94, 4.62, 8.32, 16.48, 27.98, 48.46, 75.03, 101.66, 120.29, 146.22], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 2.98, 4.23, 4.59, 9.86, 18.38, 33.06, 52.74, 78.75]], [[35.23, 32.66, 29.4, 25.52, 23.28, 20.21, 18.03, 15.26, 12.9, 11.39, 9.91, 7.96, 6.46, 5.49, 4.43, 3.2, 2.2, 1.53, 0.9, 0.58, 0.08, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [11.4, 13.68, 15.52, 18.94, 23.45, 27.69, 35.05, 39.76, 40.18, 41.83, 49.14, 54.86, 55.07, 57.39, 62.29, 67.45, 67.15, 65.79, 67.81, 73.85, 75.62, 74.84, 75.68, 82.67, 87.48, 92.32, 92.2, 92.79, 95.5, 101.4, 101.22, 95.56, 88.11, 78.2, 68.86], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.89, 1.9, 2.4, 4.4, 8.8, 16.97, 30.26, 53.5, 84.79, 115.94, 133.93, 142.59], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 3.05, 10.23, 18.34, 28.22, 47.07, 66.72]], [[31.19, 28.95, 25.25, 21.73, 19.28, 16.95, 14.78, 11.8, 9.34, 7.94, 6.69, 4.94, 3.55, 2.82, 1.74, 0.52, 0.04, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [14.79, 17.3, 20.45, 23.52, 25.92, 27.56, 29.57, 32.09, 37.84, 42.79, 45.25, 48.4, 51.02, 50.57, 51.86, 54.01, 54.18, 54.06, 56.54, 56.55, 56.61, 57.75, 61.1, 62.1, 64.21, 68.81, 69.72, 73.21, 79.95, 81.91, 76.6, 66.0, 57.51, 49.99, 42.74], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.99, 3.04, 5.06, 9.7, 17.74, 29.29, 55.92, 85.9, 113.54, 135.51, 146.31], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.59, 3.06, 3.86, 12.66, 22.62, 38.56, 75.45, 92.76]], [[27.28, 25.18, 21.44, 17.73, 15.39, 13.42, 11.61, 8.29, 5.7, 4.56, 3.54, 1.78, 0.51, 0.27, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], [20.33, 19.74, 22.44, 27.45, 28.48, 27.51, 28.23, 33.42, 38.84, 39.18, 37.42, 35.89, 37.14, 35.9, 36.21, 37.43, 39.31, 39.44, 37.56, 37.41, 39.26, 42.27, 41.41, 39.53, 44.55, 52.94, 57.24, 60.11, 66.76, 76.32, 75.95, 57.47, 39.54, 28.66, 22.92], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.43, 1.59, 1.26, 1.09, 2.38, 4.66, 8.3, 16.74, 33.22, 56.1, 77.18, 86.63, 82.29], [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.63, 12.18, 19.25, 39.03, 67.49, 89.46]]])

Z_TANH = 30.0 + np.arange(Nz) * (68.0 / Nz)
G_TANH = np.zeros((4, Nz))
G_TANH[0] = gmax_v[0] * (0.5 * (1 - np.tanh((Z_TANH - 46.0) / 2.5)) + 0.7 * 0.5 * (1 + np.tanh((Z_TANH - 84.0) / 2.5)))
G_TANH[1] = gmax_v[1] * 0.5 * (1 + np.tanh((Z_TANH - 45.0) / 2.5)) * 0.5 * (1 - np.tanh((Z_TANH - 62.0) / 2.5))
G_TANH[3] = gmax_v[3] * 0.5 * (1 + np.tanh((Z_TANH - 59.0) / 2.5)) * 0.5 * (1 - np.tanh((Z_TANH - 74.0) / 2.5))
G_TANH[2] = gmax_v[2] * 0.5 * (1 + np.tanh((Z_TANH - 73.0) / 2.5)) * 0.5 * (1 - np.tanh((Z_TANH - 90.0) / 2.5))

NN_PAIRS_V = [((0, 1), (1, 0)), ((1, 3), (3, 1)), ((3, 2), (2, 3)), ((2, 0), (0, 2))]


def phi_verd(u):
    return 0.5 * (u / np.sqrt(u**2 + 1.0) + 1.0)


def mod_W_verd(mode="WT", nn_scale=1.0, rep_only=False, zero_pos_nn=False):
    """Modify Verd 2017 interconnectivity matrix W_v.
    When rep_only=False: scales ALL NN entries (including positive hb<-gt=+0.0246 and gt<-kni=+0.0162).
    When rep_only=True: scales ONLY negative (repressive) NN entries (Kr<-hb, Kr<-kni, kni<-gt, gt<-hb),
    leaving positive activating NN entries fixed at WT 1x (or zeroed if zero_pos_nn=True)."""
    W = W_v.copy()
    if mode == "no_auto":
        np.fill_diagonal(W, 0.0)
    elif mode == "sym_NN":
        for (a, b), _ in NN_PAIRS_V:
            da = 0.5 * (W[a, b] * gmax_v[b] + W[b, a] * gmax_v[a])
            W[a, b] = da / gmax_v[b]; W[b, a] = da / gmax_v[a]
    elif mode == "no_NN":
        for (a, b), _ in NN_PAIRS_V:
            W[a, b] = 0.0; W[b, a] = 0.0
    if zero_pos_nn:
        for (a, b), (c, d) in NN_PAIRS_V:
            if W[a, b] > 0.0: W[a, b] = 0.0
            if W[c, d] > 0.0: W[c, d] = 0.0
    if nn_scale != 1.0:
        for (a, b), (c, d) in NN_PAIRS_V:
            if rep_only:
                if W[a, b] < 0.0: W[a, b] *= nn_scale
                if W[c, d] < 0.0: W[c, d] *= nn_scale
            else:
                W[a, b] *= nn_scale; W[c, d] *= nn_scale
    return W


def get_mat_interp(t_min):
    tc = min(t_min, MAT_REL_T[-1])
    idx = max(0, min(len(MAT_REL_T) - 2, int(np.searchsorted(MAT_REL_T, tc) - 1)))
    w = (tc - MAT_REL_T[idx]) / (MAT_REL_T[idx + 1] - MAT_REL_T[idx])
    return (1.0 - w) * MAT_EXP_T1_T8[idx] + w * MAT_EXP_T1_T8[idx + 1]


def eval_ext_mode(ext_mode, t_min):
    if ext_mode == "dyn_full":
        return E_v @ get_mat_interp(t_min) + h_v[:, None]
    elif ext_mode == "frozen_T8":
        return E_v @ MAT_EXP_T1_T8[-1] + h_v[:, None]
    elif ext_mode == "fade_bc15":
        m = get_mat_interp(t_min).copy()
        m[:2] *= np.exp(-t_min / 15.0)
        return E_v @ m + h_v[:, None]
    return None


def get_b_el(g_arr, z_grid, left_to_right=False, z_lo=35.0, z_hi=92.0, min_abs=10.0):
    mask = (z_grid >= z_lo) & (z_grid <= z_hi)
    zs = z_grid[mask]; vals = g_arr[:, mask]
    mx = np.max(vals, axis=1, keepdims=True)
    norm = vals / np.maximum(1e-6, mx)
    pos = np.full(g_arr.shape[0], np.nan)
    for m in range(g_arr.shape[0]):
        if mx[m, 0] < min_abs: continue
        idx = np.where(norm[m] >= 0.5)[0]
        if len(idx) == 0: continue
        if left_to_right:
            i = idx[0]
            if i > 0 and norm[m, i] > norm[m, i - 1]:
                pos[m] = zs[i - 1] + (0.5 - norm[m, i - 1]) / (norm[m, i] - norm[m, i - 1]) * (zs[i] - zs[i - 1])
        else:
            i = idx[-1]
            if i < len(zs) - 1 and norm[m, i] > norm[m, i + 1]:
                pos[m] = zs[i] + (norm[m, i] - 0.5) / (norm[m, i] - norm[m, i + 1]) * (zs[i + 1] - zs[i])
    return pos


def run_verd_gen(W, init_name="exp", h_eff=0.5, ext_mode=None, pin_ant=True, pin_post=True,
                 D_val=0.5, N_m=6480.0, b_burst=12.0, rho_SE=0.50,
                 n_traj=40, T_max_min=120.0, dt=5.0, seed=707, min_max_frac=0.15, t_eval_min=44.0):
    g0 = G_EXP_T1 if init_name == "exp" else G_TANH
    z_grid = Z_EXP if init_name == "exp" else Z_TANH
    rng = np.random.default_rng(seed)
    dx_um = (z_grid[1] - z_grid[0]) * 5.0
    kh = D_val / (dx_um**2) if D_val > 0 else 0.0
    g = np.tile(g0[None, :, :], (n_traj, 1, 1))
    s_copy = N_m / gmax_v
    inv_Nphi = 1.0 / 8.0; sqrt_dt = np.sqrt(dt)
    n_steps = int(T_max_min * 60.0 / dt)
    st_ev = int(round(t_eval_min * 60.0 / dt))
    # One consistent absolute boundary detection floor (10.0) across all profiles and thresholds
    bKr0 = get_b_el(g[:, 1, :], z_grid, False, 40, 75, 10.0)
    bkni0 = get_b_el(g[:, 3, :], z_grid, False, 50, 85, 10.0)
    bgt0 = get_b_el(g[:, 2, :], z_grid, True, 50, 85, 10.0)
    alive = np.ones(n_traj, dtype=bool); fpt = np.full(n_traj, T_max_min)
    s44 = np.nan; bKr44 = bkni44 = bgt44 = None
    lap = np.empty_like(g)
    Rc = R_v[None, :, None] * s_copy[None, :, None]
    inv_s2 = 1.0 / (s_copy[None, :, None]**2)
    for st in range(1, n_steps + 1):
        t_min = (st - 1) * dt / 60.0
        ext_val = eval_ext_mode(ext_mode, t_min) if ext_mode is not None else None
        u = np.einsum('ab,mbz->maz', W, g) + (ext_val[None, :, :] if ext_val is not None else h_eff)
        f = phi_verd(u)
        if pin_ant: f[:, 0, :2] = 1.0
        if pin_post: f[:, 0, -2:] = 1.0
        if kh > 0:
            lap[:, :, 1:-1] = g[:, :, :-2] - 2.0 * g[:, :, 1:-1] + g[:, :, 2:]
            lap[:, :, 0] = g[:, :, 1] - g[:, :, 0]; lap[:, :, -1] = g[:, :, -2] - g[:, :, -1]
            drift = R_v[None, :, None] * f - lam_v[None, :, None] * g + kh * lap
        else:
            drift = R_v[None, :, None] * f - lam_v[None, :, None] * g
        gc = np.maximum(0.0, g * s_copy[None, :, None])
        vloc = inv_Nphi * (Rc * f * (1.0 + rho_SE * b_burst) + rho_SE * 2.0 * (Rc**2) * f * (1.0 - f) * 10.0
                           + lam_v[None, :, None] * gc) * inv_s2
        g = g + drift * dt + rng.standard_normal(g.shape) * np.sqrt(np.maximum(0.0, vloc)) * sqrt_dt
        if kh > 0:
            vbnd = inv_Nphi * kh * (gc[:, :, :-1] + gc[:, :, 1:]) * inv_s2
            fl = rng.standard_normal(vbnd.shape) * np.sqrt(np.maximum(0.0, vbnd)) * sqrt_dt
            g[:, :, :-1] += fl; g[:, :, 1:] -= fl
        np.maximum(0.0, g, out=g)
        if st % 12 == 0:
            ng = g / gmax_v[None, :, None]
            ok = np.all(ng.max(axis=2) > min_max_frac, axis=1) & (ng.sum(axis=2).min(axis=1) / np.maximum(1e-9, ng.sum(axis=(1, 2))) > 0.03)
            dn = alive & (~ok)
            if np.any(dn): fpt[dn] = st * dt / 60.0; alive[dn] = False
        if st == st_ev:
            s44 = float(alive.mean())
            bKr44 = get_b_el(g[:, 1, :], z_grid, False, 35, 75, 10.0)
            bkni44 = get_b_el(g[:, 3, :], z_grid, False, 40, 85, 10.0)
            bgt44 = get_b_el(g[:, 2, :], z_grid, True, 45, 85, 10.0)
    nd = int((~alive).sum()); tau = float(fpt.sum()) / nd if nd > 0 else np.inf
    def smean(a, b):
        v = a - b; v = v[~np.isnan(v)]
        return float(np.mean(v)) if len(v) > 0 else np.nan
    def sstd(a):
        v = a[~np.isnan(a)]
        return float(np.std(v)) if len(v) > 1 else np.nan
    return dict(tau=tau, s44=s44, dKr=smean(bKr44, bKr0), dkni=smean(bkni44, bkni0), dgt=smean(bgt44, bgt0),
                sKr=sstd(bKr44), skni=sstd(bkni44), sgt=sstd(bgt44))


def det_verd_tau(W, init_name, h_eff, D_val, min_max_frac, T_max_min=180.0, dt=5.0):
    g0 = G_EXP_T1 if init_name == "exp" else G_TANH
    z_grid = Z_EXP if init_name == "exp" else Z_TANH
    dx_um = (z_grid[1] - z_grid[0]) * 5.0
    kh = D_val / (dx_um**2) if D_val > 0 else 0.0
    g = g0.copy()
    for st in range(1, int(T_max_min * 60.0 / dt) + 1):
        f = phi_verd(W @ g + h_eff)
        f[0, :2] = 1.0; f[0, -2:] = 1.0
        if kh > 0:
            lap = np.empty_like(g)
            lap[:, 1:-1] = g[:, :-2] - 2.0 * g[:, 1:-1] + g[:, 2:]
            lap[:, 0] = g[:, 1] - g[:, 0]; lap[:, -1] = g[:, -2] - g[:, -1]
            g = np.maximum(0.0, g + (R_v[:, None] * f - lam_v[:, None] * g + kh * lap) * dt)
        else:
            g = np.maximum(0.0, g + (R_v[:, None] * f - lam_v[:, None] * g) * dt)
        if st % 12 == 0:
            ng = g / gmax_v[:, None]
            if not (np.all(ng.max(axis=1) > min_max_frac) and ng.sum(axis=1).min() / max(1e-9, ng.sum()) > 0.03):
                return st * dt / 60.0
    return np.inf


def bisect_sNN_max(init_name, h_eff, D_val, min_max_frac, rep_only=False, zero_pos_nn=False,
                   T_target=44.0, hi_max=15.0, strict_at_target=True):
    """Bisect the deterministic 44-min NN-scaling ceiling.
    When strict_at_target=True (primary): requires the pattern to remain intact AT t = T_target
    (det_verd_tau > T_target, matching S_44 in run_verd_gen). When strict_at_target=False:
    requires first failed 1-min checkpoint >= T_target (intact through T_target - 1 min)."""
    t_cap = T_target + 2.0
    ok_fn = (lambda tau: tau > T_target) if strict_at_target else (lambda tau: tau >= T_target)
    if not ok_fn(det_verd_tau(mod_W_verd("WT", 0.0, rep_only, zero_pos_nn), init_name, h_eff, D_val, min_max_frac, T_max_min=t_cap)):
        return 0.0
    if ok_fn(det_verd_tau(mod_W_verd("WT", hi_max, rep_only, zero_pos_nn), init_name, h_eff, D_val, min_max_frac, T_max_min=t_cap)):
        return np.inf
    lo, hi = 0.0, hi_max
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        if ok_fn(det_verd_tau(mod_W_verd("WT", mid, rep_only, zero_pos_nn), init_name, h_eff, D_val, min_max_frac, T_max_min=t_cap)):
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _verd_worker(kwargs):
    return run_verd_gen(**kwargs)


def _bisect_worker(args):
    return bisect_sNN_max(*args)


_POOL = None


def run_cle_par(kappa, n_chunks=8, n_per=15, T_max_h=12.0, dt=5.0, seed=202, **kw):
    """Bit-for-bit deterministic parallel CLE across fixed chunk seeds seed..seed+n_chunks-1."""
    tasks = [dict(kappa=kappa, n_traj=n_per, T_max_h=T_max_h, dt=dt, seed=seed + i, **kw) for i in range(n_chunks)]
    if _POOL is not None and n_chunks > 1:
        res = list(_POOL.map(_cle_worker, tasks))
    else:
        res = [_cle_worker(t) for t in tasks]
    nv = sum(r["nv"] for r in res); nd = sum(r["nd"] for r in res)
    tot_t = sum(r["tot_t"] for r in res)
    pw = [sum(r["pw"][g] for r in res) for g in range(4)]
    tau_mle, ci_lo, ci_hi = exp_mle_ci(tot_t, nd)
    return dict(tau=tau_mle, ci_lo=ci_lo, ci_hi=ci_hi, nd=nd, nv=nv, tot_t=tot_t, pw=pw)


def run_bp_par(kappa, n_chunks=8, n_per=20, T_max_h=12.0, dt=2.0, n_sub=4, seed=202, **kw):
    """Bit-for-bit deterministic parallel hybrid bounded-8-state-CTMC-promoter CLE."""
    tasks = [dict(kappa=kappa, n_traj=n_per, T_max_h=T_max_h, dt=dt, n_sub=n_sub, seed=seed + i, **kw) for i in range(n_chunks)]
    if _POOL is not None and n_chunks > 1:
        res = list(_POOL.map(_bp_worker, tasks))
    else:
        res = [_bp_worker(t) for t in tasks]
    nv = sum(r["nv"] for r in res); nd = sum(r["nd"] for r in res)
    tot_t = sum(r["tot_t"] for r in res)
    pw = [sum(r["pw"][g] for r in res) for g in range(4)]
    tau_mle, ci_lo, ci_hi = exp_mle_ci(tot_t, nd)
    return dict(tau=tau_mle, ci_lo=ci_lo, ci_hi=ci_hi, nd=nd, nv=nv, tot_t=tot_t, pw=pw)


def main():
    global _POOL
    if N_WORKERS > 1:
        _POOL = ProcessPoolExecutor(max_workers=N_WORKERS)

    # ==============================================================================
    # BLOCK 1: MICROSCOPIC-TO-EFFECTIVE STOICHIOMETRY & LINEAR STABILITY SPECTRUM
    # ==============================================================================
    print("=" * 80)
    print("BLOCK 1: CORRECTED STOICHIOMETRIC EFFECTIVE REDUCTION & LINEAR STABILITY")
    print("=" * 80)
    Aq_ggg = 2.0 * muD_G / KD_eff_G
    n1_ggg = (-muM_G + np.sqrt(muM_G**2 + 4.0 * Aq_ggg * beta_G)) / (2.0 * Aq_ggg)
    n2_ggg = n1_ggg**2 / KD_eff_G
    gamma_eff_ggg = (muM_G * (n1_ggg / n2_ggg) + 2.0 * muD_G) / (n1_ggg / n2_ggg + 2.0)
    lam_ggg = np.sqrt(DP / gamma_eff_ggg)
    kappa_theor_ggg = n2_ggg / Ks_G

    Aq_1to1 = muD_A / KD_eff
    n1_1to1 = (-muM_A + np.sqrt(muM_A**2 + 4.0 * Aq_1to1 * beta_A)) / (2.0 * Aq_1to1)
    n2_1to1 = n1_1to1**2 / KD_eff
    kappa_1to1 = n2_1to1 / Ks_A

    err_p_A = 100.0 * (kappa_theor_corr - 31.6) / 31.6
    err_np_A = 100.0 * (kappa_theor_corr - 100.0) / 100.0
    err_p_G = 100.0 * (kappa_theor_ggg - 31.6) / 31.6
    err_np_G = 100.0 * (kappa_theor_ggg - 100.0) / 100.0

    print(f"Table A exact 2X1<->X2 steady state: n1*={n1_ss:.4f}, n2*={n2_ss:.4f}, N_tot*={N_ss:.4f} copies/nuc")
    print(f"  X2*={X2_ss:.5f} um^-3, gamma_eff={gamma_eff_corr:.5f} s^-1, lambda={lam_corr:.3f} um (Pabra-GGG lambda={lam_ggg:.3f} um)")
    print(f"  Corrected kappa_theor (Table A)   = {kappa_theor_corr:.2f} (vs pinned/bulk 31.6: {err_p_A:+.1f}%; vs open unpinned 100: {err_np_A:+.1f}%)")
    print(f"  Corrected kappa_theor (Pabra-GGG) = {kappa_theor_ggg:.2f} (vs pinned/bulk 31.6: {err_p_G:+.1f}%; vs open unpinned 100: {err_np_G:+.1f}%)")
    print(f"  1:1-stoichiometry Eqs.(20)-(26)   = {kappa_1to1:.2f} (X2={n2_1to1/VN:.5f} um^-3); total-protein N_tot/Ks = {N_ss/Ks_A:.2f}")
    print(f"  Majka et al. (2024) text estimate = ~76 (vs pinned 31.6: +139% [exact +140.5%]; vs unpinned 100: -24%)")
    assert abs(kappa_theor_corr - 33.66) < 0.05
    assert abs(kappa_theor_ggg - 33.90) < 0.05
    assert abs(err_p_A - 6.5) < 0.2 and abs(err_np_A - (-66.3)) < 0.2
    assert abs(err_p_G - 7.3) < 0.2 and abs(err_np_G - (-66.1)) < 0.2
    assert abs(lam_ggg - 7.953) < 0.005
    assert abs(kappa_1to1 - 45.30) < 0.05
    assert abs(N_ss / Ks_A - 81.06) < 0.10

    # Isolated-nucleus exact discrete CTMC check with Pabra-GGG reaction.cpp propensity k_on^D * n1*(n1-1)
    def isolated_ctmc_means(b_r, mM_r, mD_r, kDon_r, kDoff_r, M1=25, M2=25):
        S = M1 * M2
        Q = np.zeros((S, S))
        for i in range(M1):
            for j in range(M2):
                s = i * M2 + j
                if i + 1 < M1: Q[s, (i + 1) * M2 + j] += b_r; Q[s, s] -= b_r
                if i > 0: r = mM_r * i; Q[s, (i - 1) * M2 + j] += r; Q[s, s] -= r
                if j > 0: r = mD_r * j; Q[s, i * M2 + j - 1] += r; Q[s, s] -= r
                if i >= 2 and j + 1 < M2: r = kDon_r * i * (i - 1); Q[s, (i - 2) * M2 + j + 1] += r; Q[s, s] -= r
                if j > 0 and i + 2 < M1: r = kDoff_r * j; Q[s, (i + 2) * M2 + j - 1] += r; Q[s, s] -= r
        A_m = Q.T.copy(); A_m[-1, :] = 1.0; rhs = np.zeros(S); rhs[-1] = 1.0
        pi = np.linalg.solve(A_m, rhs).reshape(M1, M2)
        en1 = float(np.sum(pi * np.arange(M1)[:, None]))
        en2 = float(np.sum(pi * np.arange(M2)[None, :]))
        return en1, en2

    en1_A, en2_A = isolated_ctmc_means(beta_A, muM_A, muD_A, kD_on_A, kD_off_A)
    en1_G, en2_G = isolated_ctmc_means(beta_G, muM_G, muD_G, kD_on_G, kD_off_G)
    print(f"  Discrete CTMC n1(n1-1) check: Table A E[n2]/Ks={en2_A/Ks_A:.2f} (mass-action {kappa_theor_corr:.2f}, -0.6%); "
          f"Pabra-GGG E[n2]/Ks={en2_G/Ks_G:.2f} (mass-action {kappa_theor_ggg:.2f}, -0.6%)")
    assert abs(en2_A / Ks_A - kappa_theor_corr) / kappa_theor_corr < 0.01
    assert abs(en2_G / Ks_G - kappa_theor_ggg) / kappa_theor_ggg < 0.01

    def pitchfork_residual(kappa):
        Kw = kappa * Ks_A
        def g_ss(N):
            n1, n2, _, _ = n1_n2_derivs(N)
            return beta_A / (1.0 + n2 / Kw) - muM_A * n1 - 2.0 * muD_A * n2
        N_sym = brentq(g_ss, 1e-6, N_ss)
        n1, n2, dn1, dn2 = n1_n2_derivs(N_sym)
        f = 1.0 / (1.0 + n2 / Kw)
        df_dn2 = -f / (Kw + n2)
        return (-beta_A * df_dn2 * dn2) - (muM_A * dn1 + 2.0 * muD_A * dn2)

    kappa_B_single = brentq(pitchfork_residual, 1.5, 20.0)

    K20, _ = build_Kinv_and_koff(20.0)
    s20 = solve_ivp(lambda t, y: drift_jac_160(y, K20)[0], [0, 7200.0], init_5_gen(),
                    method='BDF', jac=lambda t, y: drift_jac_160(y, K20)[1])
    xA20, ok20 = find_ss_160(s20.y[:, -1], K20); assert ok20

    xAs = {20.0: xA20}
    yc = xA20
    for k in [15.0, 10.0, 7.0, 6.0, 5.5, 5.1, 5.0]:
        yc, ok = find_ss_160(yc, build_Kinv_and_koff(k)[0])
        if ok: xAs[k] = yc
    lo_sn, hi_sn = 4.5, 5.0
    y_hi = xAs[5.0]
    for _ in range(18):
        mid = 0.5 * (lo_sn + hi_sn)
        ym, ok = find_ss_160(y_hi, build_Kinv_and_koff(mid)[0])
        if ok:
            _, Jm = drift_jac_160(ym, build_Kinv_and_koff(mid)[0])
            fracs = ym.reshape(4, Nz).sum(axis=1) / ym.sum()
            if np.max(np.real(eigvals(Jm))) < 0 and fracs[2] > 0.10:
                hi_sn = mid; y_hi = ym; continue
        lo_sn = mid
    kappa_SN_pinned = hi_sn

    yc = xA20
    for k in [31.6, 50.0, 100.0, 200.0, 316.0, 500.0, 750.0, 1000.0]:
        Kk = build_Kinv_and_koff(k)[0]
        yc, ok = find_ss_160(yc, Kk)
        if not ok:
            sk = solve_ivp(lambda t, y: drift_jac_160(y, Kk)[0], [0, 36000.0], yc,
                           method='BDF', jac=lambda t, y: drift_jac_160(y, Kk)[1])
            yc, ok = find_ss_160(sk.y[:, -1], Kk)
        assert ok
        xAs[k] = yc

    print(f"Exact single-nucleus 2-gene OR-logic pitchfork kappa_B = {kappa_B_single:.3f}")
    print(f"Full 160-var PDE pinned lower saddle-node kappa_SN^(p) = {kappa_SN_pinned:.3f}")
    assert 5.30 < kappa_B_single < 5.50
    assert 4.55 < kappa_SN_pinned < 4.80 and kappa_SN_pinned < kappa_B_single

    tau_rels = {}
    for k in [10.0, 20.0, 31.6, 50.0, 100.0, 1000.0]:
        _, Jk = drift_jac_160(xAs[k], build_Kinv_and_koff(k)[0])
        lam1 = float(np.max(np.real(eigvals(Jk))))
        tau_rels[k] = -1.0 / (lam1 * 3600.0)
    print("Pinned linear relaxation times tau_rel = -1/lam1 (h): " +
          ", ".join(f"k={k:g}:{tau_rels[k]:.2f}h" for k in [10.0, 20.0, 31.6, 50.0, 100.0, 1000.0]))
    assert tau_rels[10.0] < tau_rels[31.6] < tau_rels[100.0] < tau_rels[1000.0]

    # ==============================================================================
    # BLOCK 2: OPEN-BOUNDARY PINNING, PERIODIC BULK OPTIMUM, CLE & OFFSET TESTS
    # ==============================================================================
    print("\n" + "=" * 80)
    print("BLOCK 2: PINNING BIFURCATION, PERIODIC RING OPTIMUM, 1D CLE & OFFSET TESTS")
    print("=" * 80)
    p_crits = {}
    for kap in [25.0, 31.6, 50.0, 100.0, 200.0]:
        Kk = build_Kinv_and_koff(kap)[0]
        y_cur = xAs[31.6] if kap == 25.0 else xAs[kap]
        y_cur, ok = find_ss_160(y_cur, Kk, pin_ant=1.0, pin_post=1.0); assert ok
        p_hi = 1.0
        for p_step in np.linspace(0.9, 0.2, 8):
            yn, ok = find_ss_160(y_cur, Kk, pin_ant=p_step, pin_post=p_step)
            if ok:
                fr = yn.reshape(4, Nz).sum(axis=1) / yn.sum()
                if fr[0] > 0.15 and fr[2] > 0.15:
                    y_cur = yn; p_hi = p_step
        p_lo = 0.0
        for _ in range(16):
            pm = 0.5 * (p_lo + p_hi)
            yn, ok = find_ss_160(y_cur, Kk, pin_ant=pm, pin_post=pm)
            if ok:
                _, Jm = drift_jac_160(yn, Kk, pin_ant=pm, pin_post=pm)
                fr = yn.reshape(4, Nz).sum(axis=1) / yn.sum()
                if np.max(np.real(eigvals(Jm))) < 0 and fr[0] > 0.15 and fr[2] > 0.15:
                    p_hi = pm; y_cur = yn; continue
            p_lo = pm
        p_crits[kap] = p_hi

    print("Critical pinning saddle-node p_crit(kappa) (NO static 5-stripe attractor at p=0):")
    print("  " + ", ".join(f"k={k:g}: p_crit={p_crits[k]:.3f}" for k in [25.0, 31.6, 50.0, 100.0, 200.0]))
    for pc in p_crits.values():
        assert 0.10 < pc < 0.22

    N_per0 = np.zeros((4, Nz))
    for g, i0, i1 in [(0, 0, 10), (1, 10, 20), (2, 20, 30), (3, 30, 40)]:
        N_per0[g, i0:i1] = N_ss
    K31, _ = build_Kinv_and_koff(31.6)
    s_per = solve_ivp(lambda t, y: drift_jac_160(y, K31, pin_ant=0.0, pin_post=0.0, periodic=True)[0],
                      [0, 14400.0], N_per0.ravel(), method='BDF',
                      jac=lambda t, y: drift_jac_160(y, K31, pin_ant=0.0, pin_post=0.0, periodic=True)[1])
    y_per, ok_per = find_ss_160(s_per.y[:, -1], K31, pin_ant=0.0, pin_post=0.0, periodic=True)
    b_per, _ = drift_jac_160(y_per, K31, pin_ant=0.0, pin_post=0.0, periodic=True)
    fr_per = y_per.reshape(4, Nz).sum(axis=1) / y_per.sum()
    print(f"Periodic-ring zero-pinning check (k=31.6): ok={ok_per}, ||b||={np.linalg.norm(b_per):.2e}, fracs={np.round(fr_per, 4).tolist()}")
    assert ok_per and np.linalg.norm(b_per) < 1e-10 and np.max(np.abs(fr_per - 0.25)) < 1e-4

    print("\nZero-pinning Periodic-Ring CLE (bulk geometry with NO pinning & NO Neumann end-walls, T=12h, n=240):", flush=True)
    per_res = {}
    for kap in [10.0, 31.6, 100.0, 316.0, 1000.0]:
        r = run_cle_par(kap, n_chunks=8, n_per=30, T_max_h=12.0, dt=5.0, seed=202,
                        pin_ant=0.0, pin_post=0.0, periodic=True)
        per_res[kap] = r
        print(f"  Periodic k={kap:6.1f}: CLE={r['tau']:5.1f}h [95%CI {r['ci_lo']:5.1f},{r['ci_hi']:6.1f}] (d={r['nd']:3d}/{r['nv']:3d})", flush=True)
    rat_per, lo_per, hi_per, p_per = exp_ratio_ci(per_res[31.6], per_res[100.0])
    print(f"  Periodic k=31.6 / k=100.0 ratio: {rat_per:.2f}x [95% CI {lo_per:.2f}, {hi_per:.2f}]x (two-sided F-test p={p_per:.4f})", flush=True)
    # Confirms bulk optimum without pinning peaks decisively at k=31.6 (statistically significant over k=100, p<0.01!)
    assert per_res[31.6]["tau"] > 2.0 * per_res[100.0]["tau"] and lo_per > 1.3 and p_per < 0.01
    assert per_res[31.6]["tau"] > 10.0 * per_res[10.0]["tau"]
    assert per_res[31.6]["tau"] > 8.0 * per_res[1000.0]["tau"]

    print("\nHigh-statistics 1D white-noise CLE benchmark (Table A, unsequestered, uniform T=12h, dt=5s, chi-square/Garwood 95% CIs):")
    pin_results = {}
    for pa, pp, lbl in [(1.0, 1.0, "BOTH-PINNED"), (1.0, 0.0, "ANT-ONLY"), (0.0, 0.0, "UNPINNED")]:
        pin_results[lbl] = {}
        print(f"  [{lbl}]")
        for kap in [10.0, 31.6, 100.0, 316.0, 1000.0]:
            td = det_survival_h(kap, pin_ant=pa, pin_post=pp, T_max_h=120.0)
            nper = 40 if (lbl == "BOTH-PINNED" and kap == 31.6) else 20
            r = run_cle_par(kap, n_chunks=8, n_per=nper, T_max_h=12.0, dt=5.0, seed=202, pin_ant=pa, pin_post=pp)
            pin_results[lbl][kap] = (td, r)
            td_s = f"{td:5.1f}h" if np.isfinite(td) else "   inf"
            print(f"    k={kap:6.1f}: det={td_s} | CLE={r['tau']:5.1f}h [95%CI {r['ci_lo']:5.1f},{r['ci_hi']:6.1f}] (d={r['nd']:3d}/{r['nv']:3d}, exp={r['tot_t']:6.0f}h) pw={r['pw']}")

    assert pin_results["BOTH-PINNED"][31.6][1]["nd"] >= 4
    assert pin_results["UNPINNED"][100.0][1]["nd"] >= 10
    assert pin_results["BOTH-PINNED"][31.6][1]["tau"] > 10.0 * pin_results["BOTH-PINNED"][1000.0][1]["tau"]
    assert pin_results["BOTH-PINNED"][31.6][1]["tau"] > 20.0 * pin_results["BOTH-PINNED"][10.0][1]["tau"]
    assert pin_results["BOTH-PINNED"][10.0][1]["pw"][0] == 0
    assert pin_results["UNPINNED"][31.6][1]["pw"][0] > 4 * pin_results["UNPINNED"][31.6][1]["pw"][2]
    assert pin_results["UNPINNED"][100.0][1]["tau"] > 2.0 * pin_results["UNPINNED"][31.6][1]["tau"]
    assert pin_results["ANT-ONLY"][100.0][1]["tau"] > 1.7 * pin_results["ANT-ONLY"][31.6][1]["tau"]

    # Rigorous Microscopic Offset Tests (BOTH Unpinned AND Pinned!)
    print("\nMicroscopic offset tests vs. Majka Fig. 4 (~1600h pinned k=31.6, ~50h pinned k=10, ~250h pinned k=100; ~170h unpinned k=100):")
    print("  [2A] Unpinned deterministic & CLE (drift-dominated): Pabra-GGG rate scaling + adiabatic sequestration")
    for lbl_d, u_ggg, u_seq in [
        ("TableA unsequestered", False, False),
        ("TableA + sequestration", False, True),
        ("Pabra-GGG unsequestered", True, False),
        ("Pabra-GGG + sequestration", True, True),
    ]:
        ts_u = [det_unpinned_seq_h(k, use_ggg=u_ggg, use_seq=u_seq) for k in [10.0, 31.6, 100.0]]
        print(f"    Unpinned det ({lbl_d:25s}): k=10:{ts_u[0]:5.1f}h, k=31.6:{ts_u[1]:5.1f}h, k=100:{ts_u[2]:5.1f}h")
    t_unp_100_ggg_seq = det_unpinned_seq_h(100.0, use_ggg=True, use_seq=True)
    assert 150.0 < t_unp_100_ggg_seq < 185.0

    r_unp_seq = run_cle_par(100.0, n_chunks=8, n_per=20, T_max_h=12.0, dt=5.0, seed=202,
                            pin_ant=0.0, pin_post=0.0, use_ggg=True, use_seq=True)
    print(f"    Unpinned k=100 CLE (Pabra-GGG + sequestration): tau={r_unp_seq['tau']:5.1f}h [95%CI {r_unp_seq['ci_lo']:5.1f},{r_unp_seq['ci_hi']:6.1f}] (d={r_unp_seq['nd']}/{r_unp_seq['nv']}) vs Majka ~170h")
    assert r_unp_seq["tau"] > 3.0 * pin_results["UNPINNED"][100.0][1]["tau"]

    print("  [2B] Pinned CLE (barrier-crossing): SAME Pabra-GGG rate scaling & adiabatic sequestration tests", flush=True)
    r_p10_gu = run_cle_par(10.0, n_chunks=8, n_per=15, T_max_h=8.0, dt=5.0, seed=202, pin_ant=1.0, pin_post=1.0, use_ggg=True, use_seq=False)
    r_p10_ts = run_cle_par(10.0, n_chunks=8, n_per=15, T_max_h=8.0, dt=5.0, seed=202, pin_ant=1.0, pin_post=1.0, use_ggg=False, use_seq=True)
    r_p10_gs = run_cle_par(10.0, n_chunks=8, n_per=15, T_max_h=8.0, dt=5.0, seed=202, pin_ant=1.0, pin_post=1.0, use_ggg=True, use_seq=True)
    r_p31_gu = run_cle_par(31.6, n_chunks=8, n_per=20, T_max_h=12.0, dt=5.0, seed=202, pin_ant=1.0, pin_post=1.0, use_ggg=True, use_seq=False)
    r_p100_gs = run_cle_par(100.0, n_chunks=8, n_per=20, T_max_h=12.0, dt=5.0, seed=202, pin_ant=1.0, pin_post=1.0, use_ggg=True, use_seq=True)
    print(f"    Pinned k= 10.0 (T=8h, n=120): TableA={pin_results['BOTH-PINNED'][10.0][1]['tau']:5.1f}h | GGG_unseq={r_p10_gu['tau']:5.1f}h [{r_p10_gu['ci_lo']:4.1f},{r_p10_gu['ci_hi']:5.1f}] (d={r_p10_gu['nd']}/{r_p10_gu['nv']}) | "
          f"TableA+seq={r_p10_ts['tau']:6.1f}h [{r_p10_ts['ci_lo']:5.1f},{r_p10_ts['ci_hi']:7.1f}] (d={r_p10_ts['nd']}/{r_p10_ts['nv']}) | "
          f"GGG+seq={r_p10_gs['tau']:6.1f}h [{r_p10_gs['ci_lo']:5.1f},{r_p10_gs['ci_hi']:7.1f}] (d={r_p10_gs['nd']}/{r_p10_gs['nv']})", flush=True)
    print(f"    Pinned k= 31.6 (T=12h,n=160): TableA={pin_results['BOTH-PINNED'][31.6][1]['tau']:5.1f}h | GGG_unseq={r_p31_gu['tau']:5.1f}h [{r_p31_gu['ci_lo']:5.1f},{r_p31_gu['ci_hi']:6.1f}] (d={r_p31_gu['nd']}/{r_p31_gu['nv']})", flush=True)
    print(f"    Pinned k=100.0 (T=12h,n=160): TableA={pin_results['BOTH-PINNED'][100.0][1]['tau']:5.1f}h | GGG+seq={r_p100_gs['tau']:6.1f}h [{r_p100_gs['ci_lo']:5.1f},{r_p100_gs['ci_hi']:7.1f}] (d={r_p100_gs['nd']}/{r_p100_gs['nv']})", flush=True)
    # Pabra-GGG 1.25x faster rates alone REDUCE pinned lifetimes; adiabatic sequestration OVERSHOOTS Majka (~50h at k=10, ~250h at k=100)!
    assert r_p10_gu["tau"] < pin_results["BOTH-PINNED"][10.0][1]["tau"]
    assert r_p31_gu["tau"] < pin_results["BOTH-PINNED"][31.6][1]["tau"]
    assert r_p10_ts["ci_lo"] > 200.0   # severely overshoots Majka's ~50h at k=10!
    assert r_p10_gs["ci_lo"] > 100.0   # severely overshoots Majka's ~50h at k=10!
    assert r_p100_gs["ci_lo"] > 500.0  # overshoots Majka's ~250h at k=100!

    print("  [2C] Pinned CLE direct matched-dt test: White-noise S_prom vs. Substepped Bounded 8-State CTMC vs. S_prom=0 (all dt=2.0s, n=160)", flush=True)
    bp_diag = {}
    for kap, nph, nper, Th in [(10.0, 8, 20, 6.0), (31.6, 5, 20, 8.0)]:
        rw = run_cle_par(kap, n_chunks=8, n_per=nper, T_max_h=Th, dt=2.0, seed=202,
                         pin_ant=1.0, pin_post=1.0, Nphi_eff=nph, prom_scale=1.0)
        rb = run_bp_par(kap, n_chunks=8, n_per=nper, T_max_h=Th, dt=2.0, n_sub=4, seed=202,
                        pin_ant=1.0, pin_post=1.0, Nphi_eff=nph)
        r0 = run_cle_par(kap, n_chunks=8, n_per=nper, T_max_h=Th, dt=2.0, seed=202,
                         pin_ant=1.0, pin_post=1.0, Nphi_eff=nph, prom_scale=0.0)
        bp_diag[(kap, nph)] = (rw, rb, r0)
        rat_bw, lo_bw, hi_bw, p_bw = exp_ratio_ci(rb, rw)
        rat_0w, lo_0w, hi_0w, p_0w = exp_ratio_ci(r0, rw)
        print(f"    Pinned k={kap:4.1f}, Nphi={nph} (n={8*nper}, T={Th:g}h, matched dt=2.0s):", flush=True)
        print(f"      White S_prom=1       : {rw['tau']:6.1f}h [{rw['ci_lo']:5.1f},{rw['ci_hi']:6.1f}] (d={rw['nd']:3d}/{rw['nv']})")
        print(f"      Bounded CTMC(0.50s)  : {rb['tau']:6.1f}h [{rb['ci_lo']:5.1f},{rb['ci_hi']:6.1f}] (d={rb['nd']:3d}/{rb['nv']}) | Bounded/White = {rat_bw:.2f}x [95%CI {lo_bw:.2f},{hi_bw:.2f}]x (p={p_bw:.2f})")
        print(f"      No prom (S=0)        : {r0['tau']:6.1f}h [{r0['ci_lo']:5.1f},{r0['ci_hi']:6.1f}] (d={r0['nd']:3d}/{r0['nv']}) | NoProm/White  = {rat_0w:.2f}x [95%CI {lo_0w:.2f},{hi_0w:.2f}]x (removes promoter noise!)", flush=True)
        # Verify high failure counts and that bounded CTMC ratio stays modest (<=1.85x upper 95% CI, p>0.1) while S=0 separates sharply
        assert rw["nd"] >= 45 and rb["nd"] >= 40
        assert 0.75 < rat_bw < 1.40 and hi_bw < 2.0 and p_bw > 0.10
        assert lo_0w > 1.5  # S_prom=0 separates sharply only because promoter noise is deleted
    # Substep refinement check (dt_sub=0.25s, n_sub=8, n=80) at fastest weak-unbinding rate k=31.6, Nphi=5:
    rb_ref = run_bp_par(31.6, n_chunks=8, n_per=10, T_max_h=8.0, dt=2.0, n_sub=8, seed=202,
                        pin_ant=1.0, pin_post=1.0, Nphi_eff=5)
    rat_ref, lo_ref, hi_ref, p_ref = exp_ratio_ci(rb_ref, bp_diag[(31.6, 5)][0])
    print(f"      Substep check (0.25s, n=80): {rb_ref['tau']:6.1f}h [{rb_ref['ci_lo']:5.1f},{rb_ref['ci_hi']:6.1f}] (d={rb_ref['nd']:3d}/{rb_ref['nv']}) | "
          f"Bounded/White = {rat_ref:.2f}x [95%CI {lo_ref:.2f},{hi_ref:.2f}]x (p={p_ref:.2f})", flush=True)
    assert 0.65 < rat_ref < 1.40 and hi_ref < 2.3 and p_ref > 0.10

    # ==============================================================================
    # BLOCK 3: EXACT 8-STATE PROMOTER NOISE, SADDLE POINT & FW BARRIER SCALING
    # ==============================================================================
    print("\n" + "=" * 80)
    print("BLOCK 3: EXACT 8-STATE PROMOTER NOISE, SADDLE POINT & FW BARRIER SCALING")
    print("=" * 80)
    us_test = np.array([1.7, 0.45, 0.18])
    koffs_test = np.array([0.06, 0.35, 1.80])
    kons_test = us_test * koffs_test
    Q8 = np.zeros((8, 8))
    for s in range(8):
        for bit in range(3):
            s2 = s ^ (1 << bit)
            rate = kons_test[bit] if ((s >> bit) & 1) == 0 else koffs_test[bit]
            Q8[s, s2] += rate; Q8[s, s] -= rate
    pi8 = np.ones(8)
    for s in range(8):
        for bit in range(3):
            if (s >> bit) & 1: pi8[s] *= us_test[bit]
    pi8 /= pi8.sum()
    e0 = np.zeros(8); e0[0] = 1.0
    z_sol = np.linalg.solve(-Q8 + np.outer(np.ones(8), pi8), e0 - pi8[0])
    S_ctmc = 2.0 * pi8[0] * (z_sol[0] - float(np.dot(pi8, z_sol)))
    f0 = 1.0 / np.prod(1.0 + us_test)
    ssum = 0.0
    for mask in range(1, 8):
        num = 1.0; den = 0.0
        for bit in range(3):
            if mask & (1 << bit): num *= us_test[bit]; den += koffs_test[bit] * (1.0 + us_test[bit])
        ssum += num / den
    S_formula = 2.0 * (f0**2) * ssum
    print(f"8-state OR-logic CTMC verification: S_CTMC={S_ctmc:.12f}, S_formula={S_formula:.12f}, err={abs(S_ctmc-S_formula):.2e}")
    assert abs(S_ctmc - S_formula) < 1e-12

    xs_1d = np.linspace(-1.0, 1.0, 201)
    S_1d = 0.0
    for k in range(len(xs_1d) - 1):
        phi = 0.5 * (xs_1d[k] + xs_1d[k + 1]); dphi = xs_1d[k + 1] - xs_1d[k]
        b1 = -8.0 * phi * (phi**2 - 1.0); G1 = 0.5
        S_1d += np.sqrt((dphi**2) / G1) * np.sqrt((b1**2) / G1) - dphi * b1 / G1
    print(f"1D double-well FW normalization check: exact=8.000000, discrete gMAM={S_1d:.6f}")
    assert abs(S_1d - 8.0) < 1e-3

    def eval_S_path(P, kappa):
        Kinv, _ = build_Kinv_and_koff(kappa)
        S = 0.0
        for k in range(len(P) - 1):
            phi = 0.5 * (P[k] + P[k + 1]); dphi = P[k + 1] - P[k]
            if np.linalg.norm(dphi) < 1e-12: continue
            b, _ = drift_jac_160(phi, Kinv)
            vl, vb = diffusion_tridiag(phi, kappa)
            u = solve_G_inv(vl, vb, dphi); v = solve_G_inv(vl, vb, b)
            S += np.sqrt(max(1e-18, float(np.dot(dphi, u)))) * np.sqrt(max(1e-18, float(np.dot(b, v)))) - float(np.dot(dphi, v))
        return S

    K15, _ = build_Kinv_and_koff(15.0)
    N_Cas = np.zeros((4, Nz)); N_Cas[0, :] = N_ss; N_Cas[1, :15] = N_ss; N_Cas[3, 15:] = N_ss
    sC15 = solve_ivp(lambda t, y: drift_jac_160(y, K15)[0], [0, 7200.0], N_Cas.ravel(),
                     method='BDF', jac=lambda t, y: drift_jac_160(y, K15)[1])
    xC15, _ = find_ss_160(sC15.y[:, -1], K15)
    lo_b, hi_b = 0.0, 1.0
    for _ in range(28):
        mid = 0.5 * (lo_b + hi_b)
        sol_b = solve_ivp(lambda t, y: drift_jac_160(y, K15)[0], [0, 35000.0], (1 - mid) * xAs[15.0] + mid * xC15,
                          method='BDF', jac=lambda t, y: drift_jac_160(y, K15)[1])
        if np.linalg.norm(sol_b.y[:, -1] - xAs[15.0]) < 5.0: lo_b = mid
        else: hi_b = mid
    ts_s = np.linspace(0, 45000.0, 451)
    slo = solve_ivp(lambda t, y: drift_jac_160(y, K15)[0], [0, 45000.0], (1 - lo_b) * xAs[15.0] + lo_b * xC15,
                    method='BDF', jac=lambda t, y: drift_jac_160(y, K15)[1], t_eval=ts_s)
    shi = solve_ivp(lambda t, y: drift_jac_160(y, K15)[0], [0, 45000.0], (1 - hi_b) * xAs[15.0] + hi_b * xC15,
                    method='BDF', jac=lambda t, y: drift_jac_160(y, K15)[1], t_eval=ts_s)
    close_i = np.where(np.linalg.norm(slo.y - shi.y, axis=0) < 2.0)[0]
    bnorms = [np.linalg.norm(drift_jac_160(0.5 * (slo.y[:, k] + shi.y[:, k]), K15)[0]) for k in close_i]
    xsad15 = 0.5 * (slo.y[:, close_i[int(np.argmin(bnorms))]] + shi.y[:, close_i[int(np.argmin(bnorms))]])
    _, Js15 = drift_jac_160(xsad15, K15)
    vals15, vecs15 = eig(Js15); ord15 = np.argsort(np.real(vals15))
    lam_plus15 = float(np.real(vals15[ord15[-1]]))
    n_pos15 = int(np.sum(np.real(vals15) > 1e-5))
    vu15 = np.real(vecs15[:, ord15[-1]]); vu15 /= np.linalg.norm(vu15)
    S_rev15 = np.nan
    for sgn in [+1.0, -1.0]:
        sm = solve_ivp(lambda t, y: drift_jac_160(y, K15)[0], [0, 200000.0],
                       np.maximum(0.0, xsad15 + sgn * 1e-2 * vu15),
                       method='BDF', jac=lambda t, y: drift_jac_160(y, K15)[1], dense_output=True)
        if np.linalg.norm(sm.y[:, -1] - xAs[15.0]) < 1.0:
            P_rev15 = sm.sol(np.linspace(0, sm.t[-1], 300)).T[::-1]
            S_rev15 = eval_S_path(P_rev15, 15.0)
            break
    f_sad15 = np.round(xsad15.reshape(4, Nz).sum(axis=1) / xsad15.sum(), 3)
    print(f"Index-1 transition saddle at k=15.0: #pos={n_pos15}, lam+={lam_plus15:.3e} s^-1, f_sad={f_sad15.tolist()}, S_rev={S_rev15:.2f}")
    assert n_pos15 == 1 and 1.5e-3 < lam_plus15 < 2.5e-3 and 10.0 < S_rev15 < 16.0

    print("Empirical small-noise FW barrier S_FW^(emp)(Nphi=8) = 8 * d(ln tau_D)/d(Nphi) (n=60, T=6h):")
    fw_specs = [(10.0, [4, 6, 8]), (31.6, [4, 5, 6]), (100.0, [4, 6, 8]), (1000.0, [4, 6, 8])]
    fw_jobs = [(kap, nph, dict(kappa=kap, n_traj=60, T_max_h=6.0, dt=5.0, seed=123, Nphi_eff=nph))
               for kap, nphis in fw_specs for nph in nphis if not (nph == 8 and kap in pin_results["BOTH-PINNED"])]
    fw_out = list(_POOL.map(_cle_worker, [j[2] for j in fw_jobs])) if _POOL is not None else [_cle_worker(j[2]) for j in fw_jobs]
    fw_map = {(kap, nph): r for (kap, nph, _), r in zip(fw_jobs, fw_out)}
    S_emp = {}
    for kap, nphis in fw_specs:
        taus = []
        for nph in nphis:
            r = pin_results["BOTH-PINNED"][kap][1] if (nph == 8 and kap in pin_results["BOTH-PINNED"]) else fw_map[(kap, nph)]
            taus.append((nph, r["tau"], r["nd"]))
        xs = np.array([t[0] for t in taus if t[2] >= 2])
        ys = np.array([np.log(t[1]) for t in taus if t[2] >= 2])
        slope, _ = np.polyfit(xs, ys, 1)
        S_emp[kap] = 8.0 * slope
        pts_s = ", ".join(f"N={t[0]}:{t[1]:.1f}h(d={t[2]})" for t in taus)
        print(f"  k={kap:6.1f}: {pts_s:44s} => S_FW^(emp)(8) = {S_emp[kap]:.2f}")
    assert S_emp[31.6] > S_emp[10.0] and S_emp[31.6] > S_emp[100.0] > S_emp[1000.0]
    assert S_emp[31.6] < S_rev15

    # ==============================================================================
    # BLOCK 4: CORRECTED ASYMMETRIC NON-EXISTENCE THEOREM & TEMPORAL HANDOFF
    # ==============================================================================
    print("\n" + "=" * 80)
    print("BLOCK 4: ASYMMETRIC NON-EXISTENCE THEOREM (ALL kappa FOR eta>1) & HANDOFF")
    print("=" * 80)
    v_scale_umh = 2.0 * np.sqrt(DP * gamma_eff_corr) * 3600.0

    def solve_exact_tw(PX, PY):
        assert 0.0 < PX < 1.0 and 0.0 < PY < 1.0
        if abs(PX - PY) < 1e-14:
            d = (-np.log(2.0 * PX) if PX <= 0.5 else np.log(2.0 * (1.0 - PX))) * lam_corr
            return 0.0, d, "SGEP"
        if abs(PX + PY - 1.0) < 1e-14:
            V = 2.0 * PX - 1.0
            u = V / np.sqrt(1.0 - V**2)
            return u * v_scale_umh, 0.0, "TGEP-zero"
        elif PX + PY < 1.0:
            V_lo = max(-1.0 + 1e-12, 2.0 * PX - 1.0 + 1e-12)
            V_hi = min( 1.0 - 1e-12, 1.0 - 2.0 * PY - 1e-12)
            def res(V):
                u = V / np.sqrt(1.0 - V**2); sq = 1.0 / np.sqrt(1.0 - V**2)
                return (sq + u) * np.log((1.0 + V) / (2.0 * PX)) - (sq - u) * np.log((1.0 - V) / (2.0 * PY))
            Vs = brentq(res, V_lo, V_hi)
            u = Vs / np.sqrt(1.0 - Vs**2)
            d = (np.log((1.0 + Vs) / (2.0 * PX)) / np.sqrt((1.0 - Vs) / (1.0 + Vs))) * lam_corr
            return u * v_scale_umh, d, "TGEP-gap"
        else:
            V_lo = max(-1.0 + 1e-12, 1.0 - 2.0 * PY + 1e-12)
            V_hi = min( 1.0 - 1e-12, 2.0 * PX - 1.0 - 1e-12)
            def res(V):
                u = V / np.sqrt(1.0 - V**2); sq = 1.0 / np.sqrt(1.0 - V**2)
                return (sq - u) * np.log((1.0 - V) / (2.0 * (1.0 - PX))) - (sq + u) * np.log((1.0 + V) / (2.0 * (1.0 - PY)))
            Vs = brentq(res, V_lo, V_hi)
            u = Vs / np.sqrt(1.0 - Vs**2)
            w = (np.log((1.0 - Vs) / (2.0 * (1.0 - PX))) / np.sqrt((1.0 + Vs) / (1.0 - Vs))) * lam_corr
            return u * v_scale_umh, -w, "TGEP-ovlp"

    print("Double obstruction for eta > 1: NO static (v=0) five-stripe solution at ANY finite kappa:")
    for eta in [1.1, 1.5, 2.0]:
        assert kappa_theor_corr / eta < eta * kappa_theor_corr
        kap_ii = 0.5 * kappa_theor_corr / eta
        px_ii = kap_ii / (eta * kappa_theor_corr); py_ii = eta * kap_ii / kappa_theor_corr
        v_ii, d_ii, m_ii = solve_exact_tw(px_ii, py_ii)
        assert px_ii < py_ii and v_ii < -10.0
        print(f"  eta={eta:.1f}: disjoint existence (0, {kappa_theor_corr/eta:.2f}] vs ({eta*kappa_theor_corr:.2f}, inf); Type-(ii) at k={kap_ii:.2f}: v_(ii)={v_ii:+7.2f} um/h ({m_ii})")

    print("\nExact 1D Type-(i) anterior drift velocity vs closed-form slow-drift law (kappa > eta*kc):")
    for kap, eta in [(100.0, 1.5), (150.0, 1.5), (200.0, 1.5), (150.0, 2.0), (200.0, 2.0)]:
        cx = 1.0 - (eta * kappa_theor_corr) / kap
        cy = 1.0 - kappa_theor_corr / (eta * kap)
        ve, de, _ = solve_exact_tw(cx / kappa_theor_corr, cy / kappa_theor_corr)
        va = -v_scale_umh * np.log(cy / cx) / (2.0 * (1.0 + np.log(kappa_theor_corr / (2.0 * np.sqrt(cx * cy)))))
        rel = abs(va - ve) / abs(ve) * 100.0
        print(f"  kap={kap:5.1f}, eta={eta:.1f}: v_exact={ve:+6.2f} um/h, v_closed={va:+6.2f} um/h (err={rel:.2f}%), Delta={de:+5.2f} um")
        assert ve < 0.0 and rel < 1.5

    eta_tasks = [(10.0, Nz), (15.0, Nz), (31.6, Nz), (100.0, Nz), (31.6, 25), (31.6, 60), (31.6, 80)]
    eta_vals = list(_POOL.map(_find_eta_c_worker, eta_tasks)) if _POOL is not None else [_find_eta_c_worker(t) for t in eta_tasks]
    eta_map = dict(zip(eta_tasks, eta_vals))
    eta_cs = {kap: eta_map[(kap, Nz)] for kap in [10.0, 15.0, 31.6, 100.0]}
    print("Pinned critical depinning asymmetry eta_c(kappa) at Nz=40 (L=340um):")
    print("  " + ", ".join(f"k={k:g}: eta_c={eta_cs[k]:.4f} (eta_c^2={eta_cs[k]**2:.3f})" for k in [10.0, 15.0, 31.6, 100.0]))
    assert eta_cs[10.0] < eta_cs[15.0] < eta_cs[31.6] < eta_cs[100.0]

    eta_c_L = {nz: eta_map[(31.6, nz)] for nz in [25, 40, 60, 80]}
    print("Finite-L scaling of depinning threshold at k=31.6 (eta_c -> 1+ as L/lambda -> inf):")
    print("  " + ", ".join(f"Nz={nz}(L={nz*8.5:.0f}um): eta_c={eta_c_L[nz]:.4f}" for nz in [25, 40, 60, 80]))
    assert eta_c_L[80] < eta_c_L[60] < eta_c_L[40]

    print("\nAsymmetric CLE sweep (both pinned, dt=5s, n=50, T=6h):")
    asym_jobs = []
    for eta_v, unid, lbl in [(1.5, False, "eta=1.50"), (1.0, True, "UNIDIR (Kw+=inf)")]:
        for kap in [31.6, 100.0, 316.0, 3000.0]:
            asym_jobs.append((lbl, kap, eta_v, unid, dict(kappa=kap, n_traj=50, T_max_h=6.0, dt=5.0, seed=303, eta=eta_v, unidir=unid, track_shifts=True)))
    asym_out = list(_POOL.map(_cle_worker, [j[4] for j in asym_jobs])) if _POOL is not None else [_cle_worker(j[4]) for j in asym_jobs]
    asym_res = {"eta=1.50": {}, "UNIDIR (Kw+=inf)": {}}
    for (lbl, kap, eta_v, unid, _), r in zip(asym_jobs, asym_out):
        td = det_survival_h(kap, eta=eta_v, unidir=unid, T_max_h=50.0)
        asym_res[lbl][kap] = (td, r)
    for lbl in ["eta=1.50", "UNIDIR (Kw+=inf)"]:
        row = []
        for kap in [31.6, 100.0, 316.0, 3000.0]:
            td, r = asym_res[lbl][kap]
            td_s = f"{td:4.1f}" if np.isfinite(td) else " inf"
            row.append(f"k={kap:g}: det={td_s}h CLE={r['tau']:5.1f}h dX={r['dX_C']:+5.1f}um pw={r['pw']}")
        print(f"  {lbl:16s} | " + " | ".join(row))

    assert asym_res["eta=1.50"][31.6][1]["tau"] < 1.3
    assert asym_res["UNIDIR (Kw+=inf)"][31.6][1]["tau"] < 1.3
    assert asym_res["eta=1.50"][3000.0][1]["tau"] > 10.0 * asym_res["eta=1.50"][31.6][1]["tau"]
    assert asym_res["UNIDIR (Kw+=inf)"][316.0][1]["pw"][1] >= asym_res["UNIDIR (Kw+=inf)"][316.0][1]["pw"][2]

    print("\nEl-Sherif & Levine (2016) Temporal Enhancer Handoff (k=316, unidir late, dt=5s, n=50, T=5h):")
    ho_jobs = [dict(kappa=316.0, n_traj=50, T_max_h=5.0, dt=5.0, seed=606,
                    eta=1.0, unidir=True, handoff_t_min=t_ho, eta_early=1.0, eta_late=1.0, track_shifts=True)
               for t_ho in [0.0, 15.0, 30.0]]
    ho_out = list(_POOL.map(_cle_worker, ho_jobs)) if _POOL is not None else [_cle_worker(j) for j in ho_jobs]
    ho_res = {}
    for t_ho, r in zip([0.0, 15.0, 30.0], ho_out):
        ho_res[t_ho] = r
        print(f"  t_handoff={t_ho:4.1f} min: tau_CLE={r['tau']:5.2f}h, S1h={r['surv_1h']:.2f}, dX_C(1h)={r['dX_C']:+5.1f} um, pw={r['pw']}")
    assert abs(ho_res[30.0]["dX_C"]) < abs(ho_res[15.0]["dX_C"]) < abs(ho_res[0.0]["dX_C"])
    assert ho_res[15.0]["surv_1h"] >= 0.95

    # ==============================================================================
    # BLOCK 5: AUTOACTIVATION & FADING MATERNAL/CONSTITUTIVE DRIVE
    # ==============================================================================
    print("\n" + "=" * 80)
    print("BLOCK 5: AUTOACTIVATION & FADING MATERNAL/CONSTITUTIVE DRIVE")
    print("=" * 80)
    K100, _ = build_Kinv_and_koff(100.0)
    alpha_crits = {}
    for c_bas in [0.5, 0.2, 0.0]:
        lo_a, hi_a = 0.0, 6.0
        for _ in range(16):
            mid = 0.5 * (lo_a + hi_a)
            sol = solve_ivp(lambda t, y: drift_jac_160(y, K100, alpha_auto=mid, c_basal=c_bas)[0],
                            [0, 36000.0], init_5_gen(), method='BDF',
                            jac=lambda t, y: drift_jac_160(y, K100, alpha_auto=mid, c_basal=c_bas)[1])
            N = sol.y[:, -1].reshape(4, Nz); tot = N.sum(axis=1); s = max(1e-9, tot.sum())
            if max(tot[0], tot[2]) / s <= 0.45 and max(tot[1], tot[3]) / s <= 0.43 and tot[2] / s > 0.10:
                hi_a = mid
            else:
                lo_a = mid
        alpha_crits[c_bas] = 0.5 * (lo_a + hi_a)
    print("Deterministic self-locking threshold alpha_crit(c_basal) at k=100: " +
          ", ".join(f"c={c:.1f}:{alpha_crits[c]:.3f}" for c in [0.5, 0.2, 0.0]))
    assert alpha_crits[0.5] < 0.05 and 1.2 < alpha_crits[0.2] < 1.6 and 3.4 < alpha_crits[0.0] < 4.0

    print("Autoactivation rescue & upward kappa_opt shift (CLE dt=5s, n=50, T=6h):")
    auto_specs = [(0.5, 0.0, "Faded(c=0.5,a=0)  "),
                  (0.5, 5.0, "Rescue(c=0.5,a=5) "),
                  (0.2, 2.0, "Subcrit(c=0.2,a=2)"),
                  (0.0, 5.0, "ZeroDrv(c=0.0,a=5)")]
    auto_jobs = [(lbl.strip(), kap, dict(kappa=kap, n_traj=50, T_max_h=6.0, dt=5.0, seed=404, alpha_auto=alp, c_basal=c_bas))
                 for c_bas, alp, lbl in auto_specs for kap in [31.6, 100.0, 316.0, 1e6]]
    auto_out = list(_POOL.map(_cle_worker, [j[2] for j in auto_jobs])) if _POOL is not None else [_cle_worker(j[2]) for j in auto_jobs]
    auto_res = {lbl.strip(): {} for _, _, lbl in auto_specs}
    for (k_lbl, kap, _), r in zip(auto_jobs, auto_out):
        auto_res[k_lbl][kap] = r
    for _, _, lbl in auto_specs:
        row = []
        for kap in [31.6, 100.0, 316.0, 1e6]:
            rr = auto_res[lbl.strip()][kap]
            if np.isinf(rr["tau"]):
                row.append(f"k={kap:g}:inf(d=0,95%LB={rr['ci_lo']:.1f}h)")
            else:
                row.append(f"k={kap:g}:{rr['tau']:5.1f}h(d={rr['nd']:2d})")
        print(f"  {lbl} | " + " ".join(row))

    assert auto_res["Faded(c=0.5,a=0)"][100.0]["tau"] < 3.0
    assert auto_res["Rescue(c=0.5,a=5)"][100.0]["tau"] > 100.0
    assert auto_res["Subcrit(c=0.2,a=2)"][100.0]["tau"] < 2.0
    assert auto_res["ZeroDrv(c=0.0,a=5)"][31.6]["tau"] < 2.0
    assert auto_res["ZeroDrv(c=0.0,a=5)"][100.0]["tau"] > 100.0
    assert auto_res["ZeroDrv(c=0.0,a=5)"][316.0]["tau"] > 2.0 * pin_results["BOTH-PINNED"][316.0][1]["tau"]

    # ==============================================================================
    # BLOCK 6: SHADOW ENHANCERS, BURSTY NOISE BUDGET & DRIFT CONTRAST
    # ==============================================================================
    print("\n" + "=" * 80)
    print("BLOCK 6: SHADOW ENHANCERS, BURSTY NOISE BUDGET & DRIFT CONTRAST")
    print("=" * 80)
    for kap in [10.0, 31.6, 100.0, 1000.0]:
        N = xAs[kap].reshape(4, Nz); n1, n2, _, _ = n1_n2_derivs(N)
        f, Sprom = compute_f_Sprom_cyclic(n2, *cyclic_rates(kap))
        vb = float(np.sum(beta_A * f))
        vd = float(np.sum(muM_A * n1 + 4.0 * muD_A * n2))
        vp = float(np.sum((beta_A**2) * Sprom))
        vbur = 12.0 * vb
        f_prom0 = vp / (vb + vd + vp)
        f_bp12 = (vbur + vp) / (vb + vbur + vd + vp)
        rho_m = (vb + vd + 0.50 * vp) / (vb + vd + vp)
        rho_b = (vb + vd + 0.50 * (vbur + vp)) / (vb + vbur + vd + vp)
        print(f"  k={kap:6.1f}: Majka(b=0) prom/loc={f_prom0:.3f} (rho_eff={rho_m:.3f}) | Bursty(b=12) (burst+prom)/loc={f_bp12:.3f} (rho_eff={rho_b:.3f})")
        assert 0.18 < f_prom0 < 0.22 and 0.84 < f_bp12 < 0.86

    print("\nShadow enhancer amplification in bursty regime (b=12, Nphi_eff=40, dt=5s, n=50, T=6h):")
    se_specs = [(1.00, "1-Enhancer (rho=1.00)"),
                (0.50, "Shadow Ind (rho=0.50)"),
                (0.29, "Shadow Str (rho=0.29)")]
    se_jobs = [(rse, kap, dict(kappa=kap, n_traj=50, T_max_h=6.0, dt=5.0, seed=505, rho_SE=rse, b_burst=12.0, Nphi_eff=40))
               for rse, _ in se_specs for kap in [7.0, 10.0, 316.0, 1000.0, 1e6]]
    se_out = list(_POOL.map(_cle_worker, [j[2] for j in se_jobs])) if _POOL is not None else [_cle_worker(j[2]) for j in se_jobs]
    se_res = {rse: {} for rse, _ in se_specs}
    se_full = {rse: {} for rse, _ in se_specs}
    for (rse, kap, _), r in zip(se_jobs, se_out):
        se_res[rse][kap] = r["tau"]; se_full[rse][kap] = r
    for rse, lbl in se_specs:
        row = []
        for kap in [7.0, 10.0, 316.0, 1000.0, 1e6]:
            rr = se_full[rse][kap]
            if np.isinf(rr["tau"]):
                row.append(f"k={kap:g}:inf(d=0,95%LB={rr['ci_lo']:.1f}h)")
            else:
                row.append(f"k={kap:g}:{rr['tau']:5.1f}h(d={rr['nd']:2d})")
        print(f"  {lbl} | " + " ".join(row))

    assert se_res[0.50][10.0] > 7.0 * se_res[1.00][10.0]
    assert se_res[0.50][1000.0] > 1.5 * se_res[1.00][1000.0]
    assert se_res[0.29][1e6] > 5.0 * se_res[1.00][1e6]

    print("\nDrift vs Noise Contrast (b=12, Nphi_eff=40, dt=5s, n=50, T=6h):")
    dc_jobs = []
    dc_meta = [(1.5, 1.0, 1.0, 31.6, "Asym eta=1.5, k=31.6"), (1.0, 0.0, 0.0, 10.0, "Unpinned sym, k=10.0")]
    for eta_t, pa_t, pp_t, kap_t, lbl in dc_meta:
        dc_jobs.append(dict(kappa=kap_t, n_traj=50, T_max_h=6.0, dt=5.0, seed=515, eta=eta_t, pin_ant=pa_t, pin_post=pp_t, rho_SE=1.00, b_burst=12.0, Nphi_eff=40))
        dc_jobs.append(dict(kappa=kap_t, n_traj=50, T_max_h=6.0, dt=5.0, seed=515, eta=eta_t, pin_ant=pa_t, pin_post=pp_t, rho_SE=0.29, b_burst=12.0, Nphi_eff=40))
    dc_out = list(_POOL.map(_cle_worker, dc_jobs)) if _POOL is not None else [_cle_worker(j) for j in dc_jobs]
    for idx_m, (_, _, _, _, lbl) in enumerate(dc_meta):
        r1, r2 = dc_out[2 * idx_m], dc_out[2 * idx_m + 1]
        ratio = r2["tau"] / r1["tau"]
        print(f"  {lbl}: 1E={r1['tau']:5.2f}h -> SE(0.29)={r2['tau']:6.2f}h | ratio={ratio:5.2f}x")
        assert 0.7 < ratio < 1.4
    r_pin_1e = se_full[1.00][10.0]
    r_pin_se = se_full[0.29][10.0]
    pin_ratio_ci_lb = r_pin_se["ci_lo"] / r_pin_1e["tau"]
    pin_ratio_cons_lb = r_pin_se["ci_lo"] / r_pin_1e["ci_hi"]
    print(f"  Pinned sym,   k=10.0: 1E={r_pin_1e['tau']:5.2f}h [{r_pin_1e['ci_lo']:4.1f},{r_pin_1e['ci_hi']:4.1f}] (d={r_pin_1e['nd']}/50) -> "
          f"SE(0.29)=inf (d={r_pin_se['nd']}/50 over {r_pin_se['tot_t']:.0f}h exp, 95% LB {r_pin_se['ci_lo']:.1f}h) | "
          f"ratio 95% LB >= {pin_ratio_ci_lb:.1f}x (conservative CI-edge >= {pin_ratio_cons_lb:.1f}x)")
    assert pin_ratio_ci_lb > 7.0 and pin_ratio_cons_lb > 4.5

    # ==============================================================================
    # BLOCK 7: REAL FITTED DROSOPHILA CIRCUIT (Verd 2017 S1 Table + Verd 2018 S1 Data)
    # ==============================================================================
    print("\n" + "=" * 80)
    print("BLOCK 7: REAL FITTED DROSOPHILA CIRCUIT (UNIFIED CRITERION & NN SIGN AUDIT)")
    print("=" * 80)

    W_dimless = W_v * gmax_v[None, :]
    print("Dimensionless autoactivation W_aa * gmax_a [hb, Kr, gt, kni]:",
          np.round(np.diag(W_dimless), 2).tolist(), "vs fitted threshold h=-2.5")
    assert W_dimless[1, 1] > 2.5 and W_dimless[0, 0] < 2.5 and W_dimless[2, 2] < 2.5 and W_dimless[3, 3] < 2.5

    print("Dimensionless NN entries W_ab * gmax_b (explicitly separating repressive vs positive activating entries):")
    nn_audit = [(3, 2, "kni<-gt"), (1, 3, "Kr<-kni"), (2, 0, "gt<-hb"), (1, 0, "Kr<-hb"),
                (2, 3, "gt<-kni"), (0, 2, "hb<-gt"), (0, 1, "hb<-Kr"), (3, 1, "kni<-Kr")]
    print("  " + ", ".join(f"{nm}:{W_dimless[a,b]:+.2f}({'+' if W_v[a,b]>0 else ('-' if W_v[a,b]<0 else '0')})" for a, b, nm in nn_audit))
    assert W_v[0, 2] > 0.0 and W_v[2, 3] > 0.0
    assert W_dimless[0, 2] > 5.0 and W_dimless[2, 3] > 5.0

    init_fracs_exp = G_EXP_T1.max(axis=1) / gmax_v
    init_fracs_tanh = G_TANH.max(axis=1) / gmax_v
    print(f"Initial peak fractions max(g)/g_max [hb, Kr, gt, kni]:")
    print(f"  S1 Data T1 : {np.round(init_fracs_exp, 4).tolist()}  (NOTE: kni starts at {init_fracs_exp[3]:.4f} < 0.20!)")
    print(f"  Synth Tanh : {np.round(init_fracs_tanh, 4).tolist()}")
    print("UNIFIED PRIMARY SURVIVAL CRITERION (used consistently across S1 Data T1 & Synth Tanh):")
    print("  max_z(g_a / g_max,a) > 0.15 for all 4 genes AND min_a(sum_z g_a/g_max,a)/sum_{b,z}(g_b/g_max,b) > 0.03 (checked every 1 min, strictly intact AT t=44.0 min)")
    assert init_fracs_exp[3] < 0.20 and init_fracs_exp[3] > 0.15

    exp_dKr = float(get_b_el(G_EXP_T8[1:2], Z_EXP, False, 40, 75)[0] - get_b_el(G_EXP_T1[1:2], Z_EXP, False, 40, 75)[0])
    exp_dkni = float(get_b_el(G_EXP_T8[3:4], Z_EXP, False, 55, 85)[0] - get_b_el(G_EXP_T1[3:4], Z_EXP, False, 55, 85)[0])
    exp_dgt = float(get_b_el(G_EXP_T8[2:3], Z_EXP, True, 55, 85)[0] - get_b_el(G_EXP_T1[2:3], Z_EXP, True, 55, 85)[0])
    print(f"Verd 2018 S1 Data experimental T1->T8 shifts (43.75m): d(Kr, kni, gt)=({exp_dKr:+.2f}, {exp_dkni:+.2f}, {exp_dgt:+.2f})% EL")
    print("  (Crombach 2012 Table S1 protein shifts: Kr=-5.2%, kni=-6.3%, gt_post_A=-6.4% EL)")
    for ti, tlbl in [(0, "T1"), (3, "T4"), (7, "T8")]:
        u_ext = E_v @ MAT_EXP_T1_T8[ti] + h_v[:, None]
        g_ref = G_EXP_T1 if ti == 0 else G_EXP_T8
        means = []
        for gi, gn in enumerate(["hb", "Kr", "gt", "kni"]):
            if gi == 0:
                ant_mask = Z_EXP <= 52.0
                dom = ant_mask & (g_ref[0] > 0.5 * g_ref[0, ant_mask].max())
            elif gi == 2:
                dom = (Z_EXP >= 40.0) & (Z_EXP <= 80.0)
            else:
                dom = g_ref[gi] > 0.5 * g_ref[gi].max()
            means.append(f"{gn}:{u_ext[gi, dom].mean():+.2f}")
        print(f"  Empirical domain-mean u_ext = E_v*g_mat - 2.5 at {tlbl} (ant hb; trunk gt): " + ", ".join(means))

    # 7A: Full Dynamic Verd 2017 (parallelized)
    print("\n[7A] Full Dynamic Verd 2017 (S1 Data T1 init, h=-2.5 + real Bcd/Cad/Tll/Hkb, unified 0.15 g_max, n=40):")
    dyn_specs = [
        ("FullDyn_D0.00",     "dyn_full",  0.00, False, False),
        ("FullDyn_D0.05",     "dyn_full",  0.05, False, False),
        ("FullDyn_D0.10",     "dyn_full",  0.10, False, False),
        ("FullDyn_D0.20",     "dyn_full",  0.20, False, False),
        ("FullDyn_D0.50",     "dyn_full",  0.50, False, False),
        ("FrozenT8_D0.50",    "frozen_T8", 0.50, False, False),
        ("FadeBC15m_D0.50",   "fade_bc15", 0.50, False, False),
        ("NoExt_h-2.5_D0.50", None,        0.50, True,  True),
        ("NoExt_h-2.5_D0.00", None,        0.00, True,  True),
    ]
    dyn_jobs = [dict(W=mod_W_verd("WT"), init_name="exp", h_eff=-2.5, ext_mode=em, D_val=dv,
                     pin_ant=pa, pin_post=pp, n_traj=40, min_max_frac=0.15, t_eval_min=43.75)
                for _, em, dv, pa, pp in dyn_specs]
    dyn_out = list(_POOL.map(_verd_worker, dyn_jobs)) if _POOL is not None else [_verd_worker(j) for j in dyn_jobs]
    dyn_res = {}
    for (lbl, *_), r in zip(dyn_specs, dyn_out):
        dyn_res[lbl] = r
        print(f"  {lbl:18s}: tau={r['tau']:6.1f}m S44={r['s44']:.2f} | d(Kr,kni,gt)=({r['dKr']:+5.2f},{r['dkni']:+5.2f},{r['dgt']:+5.2f})%EL | sig=({r['sKr']:.2f},{r['skni']:.2f},{r['sgt']:.2f})")

    assert dyn_res["FullDyn_D0.00"]["s44"] == 1.0 and -8.5 < dyn_res["FullDyn_D0.00"]["dkni"] < -6.5
    assert dyn_res["FullDyn_D0.10"]["s44"] == 1.0 and -6.8 < dyn_res["FullDyn_D0.10"]["dkni"] < -4.8
    assert dyn_res["FullDyn_D0.50"]["s44"] == 0.0 and dyn_res["FullDyn_D0.50"]["dkni"] > 0.0
    assert dyn_res["NoExt_h-2.5_D0.50"]["tau"] < 10.0 and dyn_res["NoExt_h-2.5_D0.00"]["tau"] < 15.0

    print("\n[7A-abl] Full Dynamic Verd 2017 Ablations (S1 Data T1, h=-2.5, D=0.00 & D=0.10, unified 0.15 g_max, n=40):")
    abl_specs = [
        ("WT_1E",         mod_W_verd("WT"),             1.00, 6480.0),
        ("WT_SE0.50",     mod_W_verd("WT"),             0.50, 6480.0),
        ("WT_SE0.29",     mod_W_verd("WT"),             0.29, 6480.0),
        ("LowN_1E",       mod_W_verd("WT"),             1.00,  200.0),
        ("LowN_SE",       mod_W_verd("WT"),             0.29,  200.0),
        ("NoAuto",        mod_W_verd("no_auto"),        0.50, 6480.0),
        ("SymNN",         mod_W_verd("sym_NN"),         0.50, 6480.0),
        ("sNN_all=0.0",   mod_W_verd("WT", 0.0, False), 0.50, 6480.0),
        ("sNN_all=0.5",   mod_W_verd("WT", 0.5, False), 0.50, 6480.0),
        ("sNN_all=2.0",   mod_W_verd("WT", 2.0, False), 0.50, 6480.0),
        ("sNN_all=3.0",   mod_W_verd("WT", 3.0, False), 0.50, 6480.0),
        ("sNN_rep=2.0",   mod_W_verd("WT", 2.0, True),  0.50, 6480.0),
        ("sNN_rep=3.0",   mod_W_verd("WT", 3.0, True),  0.50, 6480.0),
    ]
    abl_jobs = [(dv, lbl, dict(W=Wm, init_name="exp", ext_mode="dyn_full", D_val=dv, pin_ant=False, pin_post=False,
                               N_m=Nm, rho_SE=rse, n_traj=40, min_max_frac=0.15, t_eval_min=43.75))
                for dv in [0.00, 0.10] for lbl, Wm, rse, Nm in abl_specs]
    abl_out = list(_POOL.map(_verd_worker, [j[2] for j in abl_jobs])) if _POOL is not None else [_verd_worker(j[2]) for j in abl_jobs]
    dyn_abl = {0.00: {}, 0.10: {}}
    for (dv, lbl, _), r in zip(abl_jobs, abl_out):
        dyn_abl[dv][lbl] = r
    for dv in [0.00, 0.10]:
        print(f"  --- D = {dv:.2f} um^2/s ---")
        for lbl, *_ in abl_specs:
            r = dyn_abl[dv][lbl]
            print(f"    {lbl:12s}: tau={r['tau']:6.1f}m S44={r['s44']:.2f} | d=({r['dKr']:+5.2f},{r['dkni']:+5.2f},{r['dgt']:+5.2f}) | sig=({r['sKr']:.2f},{r['skni']:.2f},{r['sgt']:.2f})")

    assert dyn_abl[0.00]["WT_SE0.29"]["skni"] < dyn_abl[0.00]["WT_SE0.50"]["skni"] < dyn_abl[0.00]["WT_1E"]["skni"]
    assert dyn_abl[0.00]["NoAuto"]["tau"] < 0.65 * dyn_abl[0.00]["WT_SE0.50"]["tau"]
    assert dyn_abl[0.10]["NoAuto"]["tau"] < 0.70 * dyn_abl[0.10]["WT_SE0.50"]["tau"]
    assert np.isinf(dyn_abl[0.10]["sNN_all=0.0"]["tau"]) and dyn_abl[0.10]["sNN_all=3.0"]["s44"] < 0.2
    assert dyn_abl[0.10]["sNN_rep=3.0"]["s44"] > 0.9  # rep-only survives at 3.0x where all-NN fails!

    # 7B: Bisected Deterministic 44-min Uniform-Drive Survival Ceiling s_NN^max(h_eff, D) under UNIFIED 0.15 g_max
    # (strictly intact AT t=44.0 min, matching S_44), PLUS full threshold sensitivity (0.10, 0.15, 0.20) & All-NN vs Repressive-Only NN!
    print("\n[7B-1] Bisected Deterministic 44-min Uniform-Drive Survival Ceiling under UNIFIED 0.15 g_max (strictly intact AT t=44.0m, hi_max=15.0):")
    print("  Comparing All-NN scaling (s_NN) vs Repressive-Only NN scaling (s_NN^-, holding positive hb<-gt, gt<-kni fixed at 1x):")
    hes_grid = [-2.5, -1.5, -1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0]
    b1_specs = [
        ("S1Data_D0.5 all-NN  ", "exp",  0.5, 0.15, False, False),
        ("S1Data_D0.5 rep-only", "exp",  0.5, 0.15, True,  False),
        ("S1Data_D0.1 all-NN  ", "exp",  0.1, 0.15, False, False),
        ("S1Data_D0.1 rep-only", "exp",  0.1, 0.15, True,  False),
        ("S1Data_D0.0 all-NN  ", "exp",  0.0, 0.15, False, False),
        ("S1Data_D0.0 rep-only", "exp",  0.0, 0.15, True,  False),
        ("Tanh_D0.5   all-NN  ", "tanh", 0.5, 0.15, False, False),
        ("Tanh_D0.5   rep-only", "tanh", 0.5, 0.15, True,  False),
    ]
    b1_tasks = [(init_n, he, dv, mf, ro, zp, 44.0, 15.0, True) for _, init_n, dv, mf, ro, zp in b1_specs for he in hes_grid]
    b1_out = list(_POOL.map(_bisect_worker, b1_tasks)) if _POOL is not None else [_bisect_worker(t) for t in b1_tasks]
    b1_cache = {t: v for t, v in zip(b1_tasks, b1_out)}
    snn_unif = {}
    idx_b = 0
    for lbl, *_ in b1_specs:
        snn_unif[lbl.strip()] = {}
        row = []
        for he in hes_grid:
            v = b1_out[idx_b]; idx_b += 1
            snn_unif[lbl.strip()][he] = v
            row.append(f"{he:+5.2f}:{'inf' if np.isinf(v) else f'{v:5.2f}'}")
        print(f"  {lbl} | " + " ".join(row))

    print("\n[7B-2] Threshold Sensitivity (0.10 vs 0.15 vs 0.20 g_max) & Positive-NN Ablation at h_eff = +0.50:")
    wt_det_s1_10 = det_verd_tau(mod_W_verd("WT"), "exp", 0.5, 0.5, 0.10)
    wt_det_s1_15 = det_verd_tau(mod_W_verd("WT"), "exp", 0.5, 0.5, 0.15)
    wt_det_s1_20 = det_verd_tau(mod_W_verd("WT"), "exp", 0.5, 0.5, 0.20)
    wt_det_d1_20 = det_verd_tau(mod_W_verd("WT"), "exp", 0.5, 0.1, 0.20)
    wt_det_th_10 = det_verd_tau(mod_W_verd("WT"), "tanh", 0.5, 0.5, 0.10)
    wt_det_th_15 = det_verd_tau(mod_W_verd("WT"), "tanh", 0.5, 0.5, 0.15)
    wt_det_th_20 = det_verd_tau(mod_W_verd("WT"), "tanh", 0.5, 0.5, 0.20)
    print(f"  Deterministic WT (s_NN=1, h=+0.5) failure times (1-min checkpoints, T_max=180m):")
    print(f"    S1Data_T1 (D=0.5): {wt_det_s1_10:.1f}m (0.10) | {wt_det_s1_15:.1f}m (0.15) | {wt_det_s1_20:.1f}m (0.20 -> fails before 44m!)")
    print(f"    S1Data_T1 (D=0.1): >180m (inf) at all three thresholds 0.10/0.15/0.20 (check 0.20: {wt_det_d1_20})")
    print(f"    SynthTanh (D=0.5): {wt_det_th_10:.1f}m (0.10) | {wt_det_th_15:.1f}m (0.15) | {wt_det_th_20:.1f}m (0.20)")
    assert 67.0 <= wt_det_s1_10 <= 69.0 and 50.0 <= wt_det_s1_15 <= 52.0 and 40.0 <= wt_det_s1_20 <= 42.0
    assert np.isinf(wt_det_d1_20) and 98.0 <= wt_det_th_10 <= 100.0 and 65.0 <= wt_det_th_15 <= 67.0 and 53.0 <= wt_det_th_20 <= 55.0

    # Explicit 1-min checkpoint convention check (strictly intact AT t=44.0m [>44.0, matches S_44] vs prior >=44.0 [intact through 43.0m]):
    s_rev_s1_15 = bisect_sNN_max("exp", 0.5, 0.5, 0.15, False, False, 44.0, 15.0, strict_at_target=False)
    s_rev_s1_20 = bisect_sNN_max("exp", 0.5, 0.5, 0.20, False, False, 44.0, 15.0, strict_at_target=False)
    s_rev_th_15 = bisect_sNN_max("tanh", 0.5, 0.5, 0.15, False, False, 44.0, 15.0, strict_at_target=False)
    s_rev_th_20 = bisect_sNN_max("tanh", 0.5, 0.5, 0.20, False, False, 44.0, 15.0, strict_at_target=False)
    print(f"  1-min checkpoint boundary note (h=+0.5, D=0.5, all-NN): prior >=44.0 (intact through 43m) gives "
          f"S1(0.15)={s_rev_s1_15:.2f}, S1(0.20)={s_rev_s1_20:.2f}, Tanh(0.15)={s_rev_th_15:.2f}, Tanh(0.20)={s_rev_th_20:.2f}")
    assert abs(s_rev_s1_20 - 0.93) < 0.02 and abs(s_rev_th_15 - 2.62) < 0.02

    hes_sens = [-1.0, -0.5, 0.0, 0.25, 0.5, 1.0]
    b2_specs = []
    for prof_lbl, init_n, dv in [("S1Data D=0.5", "exp", 0.5), ("S1Data D=0.1", "exp", 0.1), ("Tanh   D=0.5", "tanh", 0.5)]:
        for mf in [0.10, 0.15, 0.20]:
            for mode_lbl, ro, zp in [("all-NN", False, False), ("rep-only", True, False), ("rep(pos=0)", True, True)]:
                b2_specs.append((f"{prof_lbl} mf={mf:.2f} {mode_lbl:10s}", init_n, dv, mf, ro, zp))
    b2_tasks = [(init_n, he, dv, mf, ro, zp, 44.0, 15.0, True) for _, init_n, dv, mf, ro, zp in b2_specs for he in hes_sens]
    b2_miss = [t for t in b2_tasks if t not in b1_cache]
    b2_miss_out = list(_POOL.map(_bisect_worker, b2_miss)) if _POOL is not None else [_bisect_worker(t) for t in b2_miss]
    b2_cache = dict(b1_cache)
    b2_cache.update(zip(b2_miss, b2_miss_out))
    b2_out = [b2_cache[t] for t in b2_tasks]
    sens_map = {}
    idx_b = 0
    for lbl, *_ in b2_specs:
        sens_map[lbl] = {}
        row = []
        for he in hes_sens:
            v = b2_out[idx_b]; idx_b += 1
            sens_map[lbl][he] = v
            row.append(f"{he:+5.2f}:{'inf' if np.isinf(v) else f'{v:5.2f}'}")
        print(f"  {lbl} | " + " ".join(row))

    # Assertions for strictly-intact-at-44.0m ceilings (consistent with S_44!) + positive-NN effect:
    assert abs(sens_map["S1Data D=0.5 mf=0.15 all-NN    "][0.5] - 1.16) < 0.03
    assert abs(sens_map["S1Data D=0.5 mf=0.20 all-NN    "][0.5] - 0.90) < 0.03
    assert abs(sens_map["Tanh   D=0.5 mf=0.15 all-NN    "][0.5] - 2.29) < 0.03
    assert abs(sens_map["Tanh   D=0.5 mf=0.20 all-NN    "][0.5] - 1.37) < 0.03
    assert abs(sens_map["S1Data D=0.5 mf=0.15 rep-only  "][0.5] - 1.27) < 0.03
    assert abs(sens_map["S1Data D=0.5 mf=0.20 rep-only  "][0.5] - 0.84) < 0.03
    assert abs(sens_map["Tanh   D=0.5 mf=0.15 rep-only  "][0.5] - 3.76) < 0.03
    assert abs(sens_map["Tanh   D=0.5 mf=0.20 rep-only  "][0.5] - 1.66) < 0.03
    assert sens_map["S1Data D=0.5 mf=0.15 rep(pos=0)"][0.5] > 1.85
    assert sens_map["S1Data D=0.1 mf=0.15 rep-only  "][0.5] > sens_map["S1Data D=0.1 mf=0.15 all-NN    "][0.5] + 1.5

    # 7C: Stochastic uniform-drive sweeps under UNIFIED 0.15 g_max (BOTH S1 Data T1 & Tanh) + 0.20 sensitivity check
    print("\n[7C-1] Uniform-Drive Stochastic Sweeps under UNIFIED 0.15 g_max: Actual S1 Data T1 (D=0.5 & D=0.1, n=50):")
    c1_specs = [
        ("Exp_D0.5_h-2.5",        mod_W_verd("WT"),             0.50, 6480.0, -2.5, 0.5),
        ("Exp_D0.5_h-0.5",        mod_W_verd("WT"),             0.50, 6480.0, -0.5, 0.5),
        ("Exp_D0.5_h+0.0",        mod_W_verd("WT"),             0.50, 6480.0,  0.0, 0.5),
        ("Exp_D0.5_h+0.5_1E",     mod_W_verd("WT"),             1.00, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_h+0.5_SE50",   mod_W_verd("WT"),             0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_h+0.5_SE29",   mod_W_verd("WT"),             0.29, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_NoAuto",       mod_W_verd("no_auto"),        0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_sNN0.0",       mod_W_verd("WT", 0.0, False), 0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_sNN0.5",       mod_W_verd("WT", 0.5, False), 0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_all1.1",       mod_W_verd("WT", 1.1, False), 0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_all1.2",       mod_W_verd("WT", 1.2, False), 0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_all1.3",       mod_W_verd("WT", 1.3, False), 0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_rep1.2",       mod_W_verd("WT", 1.2, True),  0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_rep1.3",       mod_W_verd("WT", 1.3, True),  0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.5_rep1.4",       mod_W_verd("WT", 1.4, True),  0.50, 6480.0,  0.5, 0.5),
        ("Exp_D0.1_h-2.5",        mod_W_verd("WT"),             0.50, 6480.0, -2.5, 0.1),
        ("Exp_D0.1_h+0.5_SE50",   mod_W_verd("WT"),             0.50, 6480.0,  0.5, 0.1),
        ("Exp_D0.1_h+0.5_NoAu",   mod_W_verd("no_auto"),        0.50, 6480.0,  0.5, 0.1),
    ]
    c1_jobs = [dict(W=Wm, init_name="exp", h_eff=he, D_val=dv, pin_ant=True, pin_post=True,
                    N_m=Nm, rho_SE=rse, n_traj=50, min_max_frac=0.15, t_eval_min=44.0)
               for _, Wm, rse, Nm, he, dv in c1_specs]
    c1_out = list(_POOL.map(_verd_worker, c1_jobs)) if _POOL is not None else [_verd_worker(j) for j in c1_jobs]
    exp_uf = {}
    for (lbl, *_), r in zip(c1_specs, c1_out):
        exp_uf[lbl] = r
        print(f"  {lbl:20s}: tau={r['tau']:6.1f}m S44={r['s44']:.2f} | d=({r['dKr']:+5.2f},{r['dkni']:+5.2f},{r['dgt']:+5.2f})%EL | sig=({r['sKr']:.2f},{r['skni']:.2f},{r['sgt']:.2f})")

    assert exp_uf["Exp_D0.5_h-2.5"]["tau"] < 10.0 and exp_uf["Exp_D0.5_h-0.5"]["s44"] == 0.0
    assert exp_uf["Exp_D0.5_h+0.5_SE50"]["s44"] == 1.0 and exp_uf["Exp_D0.5_all1.3"]["s44"] == 0.0
    assert exp_uf["Exp_D0.5_rep1.2"]["s44"] > 0.85 and exp_uf["Exp_D0.5_rep1.4"]["s44"] == 0.0
    assert exp_uf["Exp_D0.1_h+0.5_SE50"]["s44"] == 1.0 and -8.0 < exp_uf["Exp_D0.1_h+0.5_SE50"]["dkni"] < -6.0

    print("\n[7C-2] Uniform-Drive Stochastic Sweeps under SAME UNIFIED 0.15 g_max: Synthetic Tanh (D=0.5, n=50):")
    c2_specs = [
        ("Tanh15_h-2.5",        mod_W_verd("WT"),             0.50, 6480.0, -2.5),
        ("Tanh15_h-0.5",        mod_W_verd("WT"),             0.50, 6480.0, -0.5),
        ("Tanh15_h+0.5_1E",     mod_W_verd("WT"),             1.00, 6480.0,  0.5),
        ("Tanh15_h+0.5_SE50",   mod_W_verd("WT"),             0.50, 6480.0,  0.5),
        ("Tanh15_h+0.5_SE29",   mod_W_verd("WT"),             0.29, 6480.0,  0.5),
        ("Tanh15_LowN_1E",      mod_W_verd("WT"),             1.00,  200.0,  0.5),
        ("Tanh15_LowN_SE29",    mod_W_verd("WT"),             0.29,  200.0,  0.5),
        ("Tanh15_NoAuto",       mod_W_verd("no_auto"),        0.50, 6480.0,  0.5),
        ("Tanh15_SymNN",        mod_W_verd("sym_NN"),         0.50, 6480.0,  0.5),
        ("Tanh15_sNN0.0",       mod_W_verd("WT", 0.0, False), 0.50, 6480.0,  0.5),
        ("Tanh15_sNN0.5",       mod_W_verd("WT", 0.5, False), 0.50, 6480.0,  0.5),
        ("Tanh15_all2.2",       mod_W_verd("WT", 2.2, False), 0.50, 6480.0,  0.5),
        ("Tanh15_all2.3",       mod_W_verd("WT", 2.3, False), 0.50, 6480.0,  0.5),
        ("Tanh15_all2.4",       mod_W_verd("WT", 2.4, False), 0.50, 6480.0,  0.5),
        ("Tanh15_all2.6",       mod_W_verd("WT", 2.6, False), 0.50, 6480.0,  0.5),
        ("Tanh15_rep3.5",       mod_W_verd("WT", 3.5, True),  0.50, 6480.0,  0.5),
        ("Tanh15_rep4.0",       mod_W_verd("WT", 4.0, True),  0.50, 6480.0,  0.5),
    ]
    c2_jobs = [dict(W=Wm, init_name="tanh", h_eff=he, D_val=0.5, pin_ant=True, pin_post=True,
                    N_m=Nm, rho_SE=rse, n_traj=50, min_max_frac=0.15, t_eval_min=44.0)
               for _, Wm, rse, Nm, he in c2_specs]
    c2_out = list(_POOL.map(_verd_worker, c2_jobs)) if _POOL is not None else [_verd_worker(j) for j in c2_jobs]
    tanh15_uf = {}
    for (lbl, *_), r in zip(c2_specs, c2_out):
        tanh15_uf[lbl] = r
        print(f"  {lbl:20s}: tau={r['tau']:6.1f}m S44={r['s44']:.2f} | d=({r['dKr']:+5.2f},{r['dkni']:+5.2f},{r['dgt']:+5.2f})%EL | sig=({r['sKr']:.2f},{r['skni']:.2f},{r['sgt']:.2f})")

    assert abs(tanh15_uf["Tanh15_h+0.5_SE50"]["dkni"]) < 0.5
    assert tanh15_uf["Tanh15_h+0.5_SE29"]["sKr"] < tanh15_uf["Tanh15_h+0.5_SE50"]["sKr"] < tanh15_uf["Tanh15_h+0.5_1E"]["sKr"]
    assert tanh15_uf["Tanh15_LowN_1E"]["skni"] > 1.0 and tanh15_uf["Tanh15_LowN_SE29"]["skni"] < 1.0
    assert tanh15_uf["Tanh15_all2.2"]["s44"] > 0.9 and tanh15_uf["Tanh15_all2.6"]["s44"] == 0.0
    assert tanh15_uf["Tanh15_rep3.5"]["s44"] > 0.9 and tanh15_uf["Tanh15_rep4.0"]["s44"] == 0.0

    print("\n[7C-3] Explicit 0.20 g_max Threshold-Sensitivity Stochastic Check (BOTH S1 Data T1 & Tanh, D=0.5, n=50):")
    c3_specs = [
        ("Exp20_WT_h+0.5",      "exp",  mod_W_verd("WT"),             0.5),
        ("Exp20_all0.9",        "exp",  mod_W_verd("WT", 0.9, False), 0.5),
        ("Exp20_rep0.9",        "exp",  mod_W_verd("WT", 0.9, True),  0.5),
        ("Tanh20_h-2.5",        "tanh", mod_W_verd("WT"),            -2.5),
        ("Tanh20_h-0.5",        "tanh", mod_W_verd("WT"),            -0.5),
        ("Tanh20_WT_h+0.5",     "tanh", mod_W_verd("WT"),             0.5),
        ("Tanh20_all1.2",       "tanh", mod_W_verd("WT", 1.2, False), 0.5),
        ("Tanh20_all1.3",       "tanh", mod_W_verd("WT", 1.3, False), 0.5),
        ("Tanh20_all1.4",       "tanh", mod_W_verd("WT", 1.4, False), 0.5),
        ("Tanh20_all1.5",       "tanh", mod_W_verd("WT", 1.5, False), 0.5),
        ("Tanh20_rep1.6",       "tanh", mod_W_verd("WT", 1.6, True),  0.5),
        ("Tanh20_rep1.7",       "tanh", mod_W_verd("WT", 1.7, True),  0.5),
        ("Tanh20_rep1.8",       "tanh", mod_W_verd("WT", 1.8, True),  0.5),
    ]
    c3_jobs = [dict(W=Wm, init_name=inm, h_eff=he, D_val=0.5, pin_ant=True, pin_post=True,
                    N_m=6480.0, rho_SE=0.50, n_traj=50, min_max_frac=0.20, t_eval_min=44.0)
               for _, inm, Wm, he in c3_specs]
    c3_out = list(_POOL.map(_verd_worker, c3_jobs)) if _POOL is not None else [_verd_worker(j) for j in c3_jobs]
    sens20_uf = {}
    for (lbl, *_), r in zip(c3_specs, c3_out):
        sens20_uf[lbl] = r
        print(f"  {lbl:20s}: tau={r['tau']:6.1f}m S44={r['s44']:.2f} | d=({r['dKr']:+5.2f},{r['dkni']:+5.2f},{r['dgt']:+5.2f})%EL | sig=({r['sKr']:.2f},{r['skni']:.2f},{r['sgt']:.2f})")

    assert sens20_uf["Exp20_WT_h+0.5"]["s44"] == 0.0 and 39.0 < sens20_uf["Exp20_WT_h+0.5"]["tau"] < 42.5
    assert sens20_uf["Exp20_all0.9"]["s44"] > 0.5 and sens20_uf["Exp20_rep0.9"]["s44"] < 0.2
    assert 20.0 < sens20_uf["Tanh20_h-2.5"]["tau"] < 25.0 and sens20_uf["Tanh20_h-0.5"]["s44"] == 0.0
    assert sens20_uf["Tanh20_all1.2"]["s44"] == 1.0 and sens20_uf["Tanh20_all1.3"]["s44"] == 1.0 and sens20_uf["Tanh20_all1.5"]["s44"] == 0.0
    assert sens20_uf["Tanh20_rep1.6"]["s44"] > 0.8 and sens20_uf["Tanh20_rep1.8"]["s44"] < 0.15

    if _POOL is not None:
        _POOL.shutdown(wait=True)
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED! Total elapsed: {time.time() - T_START:.2f} s")
    print("=" * 80)


if __name__ == "__main__":
    main()
