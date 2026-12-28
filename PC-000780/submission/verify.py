#!/usr/bin/env python3
"""
Deterministic, offline verification script for Physics Commons PC-000780 (PC-780):
"Robustness of gap-gene expression boundaries after maternal gradients fade"

Uses Python 3 stdlib + numpy + scipy ONLY. Zero external file or network dependencies.
Reproduces every analytical identity, bifurcation threshold, Freidlin-Wentzell barrier,
spatial Chemical Langevin Equation (CLE) stability curve, and real Drosophila Verd et al.
(2017) circuit ablation reported in SOLUTION.md, checking all quantitative claims via asserts.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import eig, eigvals, solve_banded
from scipy.optimize import brentq

T_START = time.time()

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

beta_A = 0.20                       # s^-1 (Table A)
muM_A = 0.05                        # s^-1
muD_A = 0.005                       # s^-1
kD_on_A = 4.0 / VN                  # s^-1 (dimerization propensity per pair)
kD_off_A = 0.062                    # s^-1
KD_eff = (kD_off_A + muD_A) / kD_on_A
kR_on_A = 20.1 / VN                 # s^-1 (repressor binding)
ks_off_A = 0.06                     # s^-1
Ks_A = ks_off_A / kR_on_A           # 0.195373 dimers/nucleus

# Isolated unrepressed steady state under exact 2 X1 <-> X2 stoichiometry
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
L1_NEU = np.zeros((Nz, Nz))
for _i in range(Nz):
    if _i > 0:
        L1_NEU[_i, _i - 1] = 1.0; L1_NEU[_i, _i] -= 1.0
    if _i < Nz - 1:
        L1_NEU[_i, _i + 1] = 1.0; L1_NEU[_i, _i] -= 1.0
L1_PER = L1_NEU.copy()
L1_PER[0, -1] = 1.0; L1_PER[0, 0] = -2.0
L1_PER[-1, 0] = 1.0; L1_PER[-1, -1] = -2.0


def build_Kinv_and_koff(kappa, eta=1.0, unidir=False):
    Kw = kappa * Ks_A
    Kinv = np.zeros((4, 4)); koff = np.zeros((4, 4))
    for g, r in [(0, 2), (2, 0), (1, 3), (3, 1)]:
        Kinv[g, r] = 1.0 / Ks_A; koff[g, r] = ks_off_A
    for g, r in [(0, 1), (1, 2), (2, 3), (3, 0)]:
        Kinv[g, r] = (1.0 / Kw) if unidir else (eta / Kw)
        koff[g, r] = (kappa * ks_off_A) if unidir else ((kappa / eta) * ks_off_A)
    for g, r in [(1, 0), (2, 1), (3, 2), (0, 3)]:
        Kinv[g, r] = 0.0 if unidir else (1.0 / (eta * Kw))
        koff[g, r] = np.inf if unidir else ((kappa * eta) * ks_off_A)
    return Kinv, koff


def cyclic_rates(kappa, eta=1.0, unidir=False):
    Kw = kappa * Ks_A
    ki0 = 1.0 / Ks_A; ko0 = ks_off_A
    ki1 = (1.0 / Kw) if unidir else (eta / Kw)
    ko1 = (kappa * ks_off_A) if unidir else ((kappa / eta) * ks_off_A)
    ki2 = 0.0 if unidir else (1.0 / (eta * Kw))
    ko2 = 1e30 if unidir else ((kappa * eta) * ks_off_A)
    return ki0, ki1, ki2, ko0, ko1, ko2


def n1_n2_derivs(N):
    Np = np.maximum(0.0, N)
    sq = np.sqrt(KD_eff**2 + 8.0 * KD_eff * Np)
    n1 = 0.25 * (sq - KD_eff)
    n2 = 0.5 * (Np - n1)
    dn1 = KD_eff / sq
    dn2 = 0.5 * (1.0 - dn1)
    return n1, n2, dn1, dn2


def compute_f_Sprom_cyclic(n2, ki0, ki1, ki2, ko0, ko1, ko2,
                           pin_ant=1.0, pin_post=1.0, alpha_auto=0.0, c_basal=1.0, k_auto_off=0.06):
    """Exact 8-state OR-logic f and S_prom using cyclic indexing (zero 4D temporaries)."""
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


def drift_jac_160(N_flat, Kinv, pin_ant=1.0, pin_post=1.0,
                  alpha_auto=0.0, c_basal=1.0, periodic=False):
    N = N_flat.reshape(4, Nz)
    n1, n2, dn1, dn2 = n1_n2_derivs(N)
    f_rep = np.ones((4, Nz))
    for g in range(4):
        for r in range(4):
            if r != g and Kinv[g, r] > 0.0:
                f_rep[g] /= (1.0 + Kinv[g, r] * n2[r])
    if alpha_auto > 0.0 or c_basal != 1.0:
        ua = (alpha_auto / n2_ss) * n2
        f_act = (c_basal + ua) / (1.0 + ua)
        df_act = (1.0 - c_basal) * (alpha_auto / n2_ss) / (1.0 + ua)**2
    else:
        f_act = np.ones((4, Nz)); df_act = np.zeros((4, Nz))
    f = f_act * f_rep
    df_dn2 = np.zeros((4, 4, Nz))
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
    Lmat = L1_PER if periodic else L1_NEU
    b = beta_A * f - muM_A * n1 - 2.0 * muD_A * n2 + k_hop * (N @ Lmat.T)
    J = np.zeros((4 * Nz, 4 * Nz))
    idx = np.arange(Nz)
    for g in range(4):
        ig = g * Nz
        J[ig:ig + Nz, ig:ig + Nz] = k_hop * Lmat
        J[ig + idx, ig + idx] += -muM_A * dn1[g] - 2.0 * muD_A * dn2[g]
        for r in range(4):
            ir = r * Nz
            J[ig + idx, ir + idx] += beta_A * df_dn2[g, r] * dn2[r]
    return b.ravel(), J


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


def init_5_160():
    N = np.zeros((4, Nz))
    for g, i0, i1 in [(0, 0, 8), (1, 8, 16), (2, 16, 24), (3, 24, 32), (0, 32, 40)]:
        N[g, i0:i1] = N_ss
    return N.ravel()


def det_survival_h(kappa, eta=1.0, unidir=False, pin_ant=1.0, pin_post=1.0, T_max_h=100.0):
    Kinv, _ = build_Kinv_and_koff(kappa, eta=eta, unidir=unidir)
    def ev(t, y):
        N = y.reshape(4, Nz); tot = N.sum(axis=1); s = max(1e-9, tot.sum())
        return min(0.45 - max(tot[0], tot[2]) / s, 0.43 - max(tot[1], tot[3]) / s)
    ev.terminal = True; ev.direction = -1
    sol = solve_ivp(lambda t, y: drift_jac_160(y, Kinv, pin_ant, pin_post)[0],
                    [0.0, T_max_h * 3600.0], init_5_160(), method='BDF',
                    jac=lambda t, y: drift_jac_160(y, Kinv, pin_ant, pin_post)[1],
                    events=ev, rtol=1e-6, atol=1e-8)
    return (sol.t_events[0][0] / 3600.0) if len(sol.t_events[0]) > 0 else np.inf


def run_cle(kappa, n_traj=60, T_max_h=6.0, dt=5.0, seed=42,
            eta=1.0, unidir=False, pin_ant=1.0, pin_post=1.0,
            alpha_auto=0.0, c_basal=1.0, rho_SE=1.0, b_burst=0.0,
            scale_burst_by_SE=True, Nphi_eff=Nphi, relax_h=0.5,
            handoff_t_min=None, eta_early=1.0, eta_late=None, track_shifts=False):
    rng = np.random.default_rng(seed)
    r_main = cyclic_rates(kappa, eta=eta, unidir=unidir)
    r_rel = cyclic_rates(kappa, eta=(eta_early if handoff_t_min is not None else 1.0), unidir=False)
    if handoff_t_min is not None:
        r_early = r_rel
        r_late = cyclic_rates(kappa, eta=(eta if eta_late is None else eta_late), unidir=unidir)

    N = np.zeros((n_traj, 4, Nz))
    for g, i0, i1 in [(0, 0, 8), (1, 8, 16), (2, 16, 24), (3, 24, 32), (0, 32, 40)]:
        N[:, g, i0:i1] = N_ss
    inv_Nphi = 1.0 / float(Nphi_eff)
    sqrt_dt = np.sqrt(dt)
    n_relax = int(relax_h * 3600.0 / dt)
    n_steps = int(T_max_h * 3600.0 / dt)
    check_every = max(1, int(180.0 / dt))
    b_eff = (rho_SE * b_burst) if scale_burst_by_SE else b_burst
    K2 = KD_eff * KD_eff; K8 = 8.0 * KD_eff
    lap_buf = np.empty_like(N)

    def step(N_cur, rates):
        sq = np.sqrt(K2 + K8 * N_cur)
        n1 = 0.25 * (sq - KD_eff)
        n2 = 0.5 * (N_cur - n1)
        f, Sprom = compute_f_Sprom_cyclic(n2, *rates, pin_ant=pin_ant, pin_post=pin_post,
                                          alpha_auto=alpha_auto, c_basal=c_basal)
        M = N_cur.shape[0]
        lap = lap_buf[:M]
        lap[:, :, 1:-1] = N_cur[:, :, :-2] - 2.0 * N_cur[:, :, 1:-1] + N_cur[:, :, 2:]
        lap[:, :, 0] = N_cur[:, :, 1] - N_cur[:, :, 0]
        lap[:, :, -1] = N_cur[:, :, -2] - N_cur[:, :, -1]
        drift = beta_A * f - muM_A * n1 - 2.0 * muD_A * n2 + k_hop * lap
        vloc = inv_Nphi * (beta_A * f * (1.0 + b_eff) + rho_SE * (beta_A**2) * Sprom
                           + muM_A * n1 + 4.0 * muD_A * n2)
        vbnd = inv_Nphi * k_hop * ((n1[:, :, :-1] + n1[:, :, 1:]) + 4.0 * (n2[:, :, :-1] + n2[:, :, 1:]))
        out = N_cur + drift * dt + rng.standard_normal(N_cur.shape) * np.sqrt(np.maximum(0.0, vloc)) * sqrt_dt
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
    alive = valid.copy(); fpt = np.full(n_traj, np.nan); fpt[~valid] = 0.0
    pw = np.full(n_traj, -1, dtype=int)
    step_1h = int(round(3600.0 / dt)); surv_1h = np.nan

    for st in range(1, n_steps + 1):
        if not np.any(alive):
            if np.isnan(surv_1h) and st >= step_1h:
                surv_1h = 0.0
            break
        if handoff_t_min is not None:
            rc = r_early if (st * dt / 60.0 < handoff_t_min) else r_late
        else:
            rc = r_main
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
                    if lAC[kl] > 0.45:
                        pw[gi] = 0 if ta[kl, 0] < ta[kl, 2] else 2
                    else:
                        pw[gi] = 1 if ta[kl, 1] < ta[kl, 3] else 3
                alive[e_idx] = False
        if st == step_1h:
            surv_1h = float(alive[valid].mean()) if np.any(valid) else 0.0
            if track_shifts and np.any(alive):
                comC_1h[alive] = np.sum(N[alive, 2, :] * z_um[None, :], axis=1) / np.maximum(1e-6, N[alive, 2, :].sum(axis=1))

    nv = int(valid.sum()); nd = int((valid & (~alive)).sum())
    tot_t = float(np.sum(np.where(alive[valid], T_max_h, fpt[valid])))
    tau_mle = tot_t / nd if nd > 0 else np.inf
    pw_cnt = [int((pw[valid] == g).sum()) for g in range(4)]
    dX_C = float(np.nanmean(comC_1h - comC_0)) if track_shifts and np.any(~np.isnan(comC_1h)) else np.nan
    return dict(tau=tau_mle, nd=nd, nv=nv, surv_1h=surv_1h, pw=pw_cnt, dX_C=dX_C)


# ==============================================================================
# BLOCK 1: THEOREM 1 — MICROSCOPIC-TO-EFFECTIVE STOICHIOMETRY & SPECTRUM
# ==============================================================================
print("=" * 78)
print("BLOCK 1: MICROSCOPIC-TO-EFFECTIVE REDUCTION & LINEAR STABILITY SPECTRUM")
print("=" * 78)
KD_ggg = (0.062 + 0.00625) / 0.062
Aq_ggg = 2.0 * 0.00625 / KD_ggg
n1_ggg = (-0.0625 + np.sqrt(0.0625**2 + 4.0 * Aq_ggg * 0.25)) / (2.0 * Aq_ggg)
n2_ggg = n1_ggg**2 / KD_ggg
Ks_ggg = 0.06 / 0.31
kappa_theor_ggg = n2_ggg / Ks_ggg

Aq_1to1 = muD_A / KD_eff
n1_1to1 = (-muM_A + np.sqrt(muM_A**2 + 4.0 * Aq_1to1 * beta_A)) / (2.0 * Aq_1to1)
n2_1to1 = n1_1to1**2 / KD_eff
kappa_1to1 = n2_1to1 / Ks_A

print(f"Table A exact 2X1<->X2 steady state: n1*={n1_ss:.4f}, n2*={n2_ss:.4f}, N_tot*={N_ss:.4f} copies/nuc")
print(f"  X2*={X2_ss:.5f} um^-3, gamma_eff={gamma_eff_corr:.5f} s^-1, lambda={lam_corr:.3f} um")
print(f"  Corrected kappa_theor (Table A)   = {kappa_theor_corr:.2f} (error vs 31.6: {100*(kappa_theor_corr-31.6)/31.6:+.1f}%)")
print(f"  Corrected kappa_theor (Pabra-GGG) = {kappa_theor_ggg:.2f} (error vs 31.6: {100*(kappa_theor_ggg-31.6)/31.6:+.1f}%)")
print(f"  1:1-stoichiometry Eqs.(20)-(26)   = {kappa_1to1:.2f} (X2={n2_1to1/VN:.5f} um^-3); total-protein N_tot/Ks = {N_ss/Ks_A:.2f} (Majka text: H/g~0.23, kap~76, +139% error)")
assert abs(kappa_theor_corr - 33.66) < 0.05
assert abs(kappa_theor_ggg - 33.90) < 0.05
assert abs(kappa_1to1 - 45.30) < 0.05
assert abs(N_ss / Ks_A - 81.06) < 0.10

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
s20 = solve_ivp(lambda t, y: drift_jac_160(y, K20)[0], [0, 7200.0], init_5_160(),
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
assert 3.0 < tau_rels[10.0] < 4.5 and 7.0 < tau_rels[31.6] < 9.5
assert tau_rels[10.0] < tau_rels[31.6] < tau_rels[100.0] < tau_rels[1000.0]

# ==============================================================================
# BLOCK 2: THEOREM 2 — OPEN-BOUNDARY SYMMETRY BREAKING & BOUNDARY PINNING
# ==============================================================================
print("\n" + "=" * 78)
print("BLOCK 2: OPEN-BOUNDARY SYMMETRY BREAKING & BOUNDARY PINNING BIFURCATION")
print("=" * 78)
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

print("\nSpatial CLE benchmark (dt=5s, n=60, T=6h) vs Majka et al. (2024) Fig. 4 & Fig. K:")
pin_results = {}
for pa, pp, lbl in [(1.0, 1.0, "BOTH-PINNED"), (1.0, 0.0, "ANT-ONLY"), (0.0, 0.0, "UNPINNED")]:
    pin_results[lbl] = {}
    row = []
    for kap in [10.0, 31.6, 100.0, 316.0, 1000.0]:
        td = det_survival_h(kap, pin_ant=pa, pin_post=pp, T_max_h=120.0)
        r = run_cle(kap, n_traj=60, T_max_h=6.0, dt=5.0, seed=202, pin_ant=pa, pin_post=pp)
        pin_results[lbl][kap] = (td, r)
        td_s = f"{td:5.1f}" if np.isfinite(td) else "  inf"
        row.append(f"k={kap:g}: det={td_s}h CLE={r['tau']:5.1f}h(d={r['nd']:2d}) pw={r['pw']}")
    print(f"  {lbl:11s} | " + " | ".join(row))

assert pin_results["BOTH-PINNED"][31.6][1]["tau"] > 4.0 * pin_results["BOTH-PINNED"][1000.0][1]["tau"]
assert pin_results["BOTH-PINNED"][31.6][1]["tau"] > 10.0 * pin_results["BOTH-PINNED"][10.0][1]["tau"]
assert pin_results["BOTH-PINNED"][10.0][1]["pw"][0] == 0
assert pin_results["UNPINNED"][31.6][1]["pw"][0] > 4 * pin_results["UNPINNED"][31.6][1]["pw"][2]
assert pin_results["UNPINNED"][100.0][1]["tau"] > 1.8 * pin_results["UNPINNED"][31.6][1]["tau"]
assert pin_results["ANT-ONLY"][100.0][1]["tau"] > 1.8 * pin_results["ANT-ONLY"][31.6][1]["tau"]

# ==============================================================================
# BLOCK 3: EXACT 8-STATE PROMOTER NOISE, SADDLE POINT & FW BARRIER SCALING
# ==============================================================================
print("\n" + "=" * 78)
print("BLOCK 3: EXACT 8-STATE PROMOTER NOISE, SADDLE POINT & FW BARRIER SCALING")
print("=" * 78)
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
S_emp = {}
for kap, nphis in [(10.0, [4, 6, 8]), (31.6, [4, 5, 6]), (100.0, [4, 6, 8]), (1000.0, [4, 6, 8])]:
    taus = []
    for nph in nphis:
        if nph == 8 and kap in pin_results["BOTH-PINNED"]:
            r = pin_results["BOTH-PINNED"][kap][1]
        else:
            r = run_cle(kap, n_traj=60, T_max_h=6.0, dt=5.0, seed=123, Nphi_eff=nph)
        taus.append((nph, r["tau"], r["nd"]))
    xs = np.array([t[0] for t in taus if t[2] >= 2])
    ys = np.array([np.log(t[1]) for t in taus if t[2] >= 2])
    slope, _ = np.polyfit(xs, ys, 1)
    S_emp[kap] = 8.0 * slope
    pts_s = ", ".join(f"N={t[0]}:{t[1]:.1f}h(d={t[2]})" for t in taus)
    print(f"  k={kap:6.1f}: {pts_s:42s} => S_FW^(emp)(8) = {S_emp[kap]:.2f}")
assert S_emp[31.6] > S_emp[10.0] and S_emp[31.6] > S_emp[100.0] > S_emp[1000.0]
assert S_emp[31.6] < S_rev15

# ==============================================================================
# BLOCK 4: THEOREM 3 — ASYMMETRIC CROSS-REPRESSION & TEMPORAL HANDOFF
# ==============================================================================
print("\n" + "=" * 78)
print("BLOCK 4: ASYMMETRIC POSTERIOR->ANTERIOR CROSS-REPRESSION & ENHANCER HANDOFF")
print("=" * 78)
def exact_tgep_v(kappa, eta, kc=kappa_theor_corr, D=DP, gam=gamma_eff_corr):
    cx = 1.0 - (eta * kc) / kappa
    cy = 1.0 - kc / (eta * kappa)
    assert cx > 0 and cy > 0
    def resid(u):
        sq = np.sqrt(1.0 + u**2); V = u / sq
        Ax = 2.0 * cx / kc; Ay = 2.0 * cy / kc
        return (sq + u) * np.log((1.0 + V) / Ax) - (sq - u) * np.log((1.0 - V) / Ay)
    u_sol = brentq(resid, -0.8, 0.0)
    ve = u_sol * 2.0 * np.sqrt(D * gam) * 3600.0
    va = -2.0 * np.sqrt(D * gam) * 3600.0 * np.log(cy / cx) / (2.0 * (1.0 + np.log(kc / (2.0 * np.sqrt(cx * cy)))))
    return ve, va

print("Exact 1D TGEP anterior drift velocity vs closed-form slow-drift law (Crombach 2012 exp: -24 to -43 um/h):")
for kap, eta in [(100.0, 1.5), (150.0, 1.5), (200.0, 1.5), (150.0, 2.0), (200.0, 2.0)]:
    ve, va = exact_tgep_v(kap, eta)
    rel = abs(va - ve) / abs(ve) * 100.0
    print(f"  kap={kap:5.1f}, eta={eta:.1f} [gap ({kappa_theor_corr/eta:.1f}, {kappa_theor_corr*eta:.1f})]: v_exact={ve:+6.2f} um/h, v_closed={va:+6.2f} um/h (err={rel:.2f}%)")
    assert rel < 1.5

eta_cs = {}
for kap in [10.0, 15.0, 31.6, 100.0]:
    lo_e, hi_e = 1.0, 1.12
    for _ in range(11):
        mid = 0.5 * (lo_e + hi_e)
        Km, _ = build_Kinv_and_koff(kap, eta=mid)
        sol = solve_ivp(lambda t, y: drift_jac_160(y, Km)[0], [0, 360000.0], init_5_160(),
                        method='BDF', jac=lambda t, y: drift_jac_160(y, Km)[1])
        N = sol.y[:, -1].reshape(4, Nz); fr = N.sum(axis=1) / N.sum()
        b_end = np.linalg.norm(drift_jac_160(sol.y[:, -1], Km)[0])
        if max(fr[0], fr[2]) <= 0.45 and max(fr[1], fr[3]) <= 0.43 and fr.min() > 0.08 and b_end < 1e-4:
            lo_e = mid
        else:
            hi_e = mid
    eta_cs[kap] = 0.5 * (lo_e + hi_e)
print("Pinned critical depinning asymmetry eta_c(kappa) (ratio eta_c^2 = Kw+/Kw-):")
print("  " + ", ".join(f"k={k:g}: eta_c={eta_cs[k]:.4f} (eta_c^2={eta_cs[k]**2:.3f})" for k in [10.0, 15.0, 31.6, 100.0]))
for ec in eta_cs.values():
    assert 1.01 < ec < 1.05
assert eta_cs[10.0] < eta_cs[15.0] < eta_cs[31.6] < eta_cs[100.0]

print("\nAsymmetric CLE sweep (both pinned, dt=5s, n=50, T=6h; SYM baseline reused from Block 2):")
asym_res = {}
for eta_v, unid, lbl in [(1.5, False, "eta=1.50"), (1.0, True, "UNIDIR (Kw+=inf)")]:
    asym_res[lbl] = {}
    row = []
    for kap in [31.6, 100.0, 316.0, 3000.0]:
        td = det_survival_h(kap, eta=eta_v, unidir=unid, T_max_h=50.0)
        r = run_cle(kap, n_traj=50, T_max_h=6.0, dt=5.0, seed=303, eta=eta_v, unidir=unid, track_shifts=True)
        asym_res[lbl][kap] = (td, r)
        td_s = f"{td:4.1f}" if np.isfinite(td) else " inf"
        row.append(f"k={kap:g}: det={td_s}h CLE={r['tau']:5.1f}h dX={r['dX_C']:+5.1f}um pw={r['pw']}")
    print(f"  {lbl:16s} | " + " | ".join(row))

assert asym_res["eta=1.50"][31.6][1]["tau"] < 1.3
assert asym_res["UNIDIR (Kw+=inf)"][31.6][1]["tau"] < 1.3
assert asym_res["eta=1.50"][3000.0][1]["tau"] > 10.0 * asym_res["eta=1.50"][31.6][1]["tau"]
assert asym_res["UNIDIR (Kw+=inf)"][316.0][1]["pw"][1] >= asym_res["UNIDIR (Kw+=inf)"][316.0][1]["pw"][2]
assert -55.0 < asym_res["UNIDIR (Kw+=inf)"][316.0][1]["dX_C"] < -25.0

print("\nEl-Sherif & Levine (2016) Temporal Enhancer Handoff (k=316, unidir late, dt=5s, n=50, T=5h):")
ho_res = {}
for t_ho in [0.0, 15.0, 30.0]:
    r = run_cle(316.0, n_traj=50, T_max_h=5.0, dt=5.0, seed=606,
                eta=1.0, unidir=True, handoff_t_min=t_ho, eta_early=1.0, eta_late=1.0, track_shifts=True)
    ho_res[t_ho] = r
    print(f"  t_handoff={t_ho:4.1f} min: tau_CLE={r['tau']:5.2f}h, S1h={r['surv_1h']:.2f}, dX_C(1h)={r['dX_C']:+5.1f} um, pw={r['pw']}")
assert abs(ho_res[30.0]["dX_C"]) < abs(ho_res[15.0]["dX_C"]) < abs(ho_res[0.0]["dX_C"])
assert ho_res[15.0]["surv_1h"] >= 0.95 and -38.0 < ho_res[15.0]["dX_C"] < -24.0

# ==============================================================================
# BLOCK 5: THEOREM 4 — AUTOACTIVATION UNDER FADING MATERNAL/CONSTITUTIVE DRIVE
# ==============================================================================
print("\n" + "=" * 78)
print("BLOCK 5: AUTOACTIVATION & FADING MATERNAL/CONSTITUTIVE DRIVE")
print("=" * 78)
K100, _ = build_Kinv_and_koff(100.0)
alpha_crits = {}
for c_bas in [0.5, 0.2, 0.0]:
    lo_a, hi_a = 0.0, 6.0
    for _ in range(16):
        mid = 0.5 * (lo_a + hi_a)
        sol = solve_ivp(lambda t, y: drift_jac_160(y, K100, alpha_auto=mid, c_basal=c_bas)[0],
                        [0, 36000.0], init_5_160(), method='BDF',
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
auto_res = {}
for c_bas, alp, lbl in [(0.5, 0.0, "Faded(c=0.5,a=0)  "),
                        (0.5, 5.0, "Rescue(c=0.5,a=5) "),
                        (0.2, 2.0, "Subcrit(c=0.2,a=2)"),
                        (0.0, 5.0, "ZeroDrv(c=0.0,a=5)")]:
    auto_res[lbl.strip()] = {}
    row = []
    for kap in [31.6, 100.0, 316.0, 1e6]:
        r = run_cle(kap, n_traj=50, T_max_h=6.0, dt=5.0, seed=404, alpha_auto=alp, c_basal=c_bas)
        auto_res[lbl.strip()][kap] = r
        row.append(f"k={kap:g}:{r['tau']:5.1f}h(d={r['nd']:2d})")
    print(f"  {lbl} | " + " ".join(row))

assert auto_res["Faded(c=0.5,a=0)"][100.0]["tau"] < 3.0
assert auto_res["Rescue(c=0.5,a=5)"][100.0]["tau"] > 100.0
assert auto_res["Subcrit(c=0.2,a=2)"][100.0]["tau"] < 2.0
assert auto_res["ZeroDrv(c=0.0,a=5)"][31.6]["tau"] < 2.0
assert auto_res["ZeroDrv(c=0.0,a=5)"][100.0]["tau"] > 100.0
assert auto_res["ZeroDrv(c=0.0,a=5)"][316.0]["tau"] > 2.0 * pin_results["BOTH-PINNED"][316.0][1]["tau"]

# ==============================================================================
# BLOCK 6: THEOREM 5 — SHADOW ENHANCERS, BURSTY NOISE BUDGET & DRIFT CONTRAST
# ==============================================================================
print("\n" + "=" * 78)
print("BLOCK 6: SHADOW ENHANCERS, BURSTY NOISE BUDGET & DRIFT CONTRAST")
print("=" * 78)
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
se_res = {}
for rse, lbl in [(1.00, "1-Enhancer (rho=1.00)"),
                 (0.50, "Shadow Ind (rho=0.50)"),
                 (0.29, "Shadow Str (rho=0.29)")]:
    se_res[rse] = {}
    row = []
    for kap in [7.0, 10.0, 316.0, 1000.0, 1e6]:
        r = run_cle(kap, n_traj=50, T_max_h=6.0, dt=5.0, seed=505,
                    rho_SE=rse, b_burst=12.0, Nphi_eff=40)
        se_res[rse][kap] = r["tau"]
        row.append(f"k={kap:g}:{r['tau']:5.1f}h(d={r['nd']:2d})")
    print(f"  {lbl} | " + " ".join(row))

assert se_res[0.50][10.0] > 7.0 * se_res[1.00][10.0]
assert se_res[0.50][1000.0] > 1.5 * se_res[1.00][1000.0]
assert se_res[0.29][1e6] > 5.0 * se_res[1.00][1e6]

print("\nDrift vs Noise Contrast (b=12, Nphi_eff=40, dt=5s, n=50, T=6h):")
for eta_t, pa_t, pp_t, kap_t, lbl in [(1.5, 1.0, 1.0, 31.6, "Asym eta=1.5, k=31.6"),
                                      (1.0, 0.0, 0.0, 10.0, "Unpinned sym, k=10.0")]:
    r1 = run_cle(kap_t, n_traj=50, T_max_h=6.0, dt=5.0, seed=515, eta=eta_t, pin_ant=pa_t, pin_post=pp_t,
                 rho_SE=1.00, b_burst=12.0, Nphi_eff=40)
    r2 = run_cle(kap_t, n_traj=50, T_max_h=6.0, dt=5.0, seed=515, eta=eta_t, pin_ant=pa_t, pin_post=pp_t,
                 rho_SE=0.29, b_burst=12.0, Nphi_eff=40)
    ratio = r2["tau"] / r1["tau"]
    print(f"  {lbl}: 1E={r1['tau']:5.2f}h -> SE(0.29)={r2['tau']:6.2f}h | ratio={ratio:5.2f}x")
    assert 0.7 < ratio < 1.4
t_pin_se = se_res[0.29][10.0]
pin_ratio_lb = (300.0 / se_res[1.00][10.0]) if np.isinf(t_pin_se) else (t_pin_se / se_res[1.00][10.0])
tag_ge = ">" if np.isinf(t_pin_se) else ""
print(f"  Pinned sym,   k=10.0: 1E={se_res[1.00][10.0]:5.2f}h -> SE(0.29)={tag_ge}{300.0 if np.isinf(t_pin_se) else t_pin_se:6.2f}h | ratio={tag_ge}{pin_ratio_lb:5.2f}x")
assert pin_ratio_lb > 15.0

# ==============================================================================
# BLOCK 7: REAL FITTED DROSOPHILA CIRCUIT (Verd 2017 + Sokolowski 2025 + Waymack 2020)
# ==============================================================================
print("\n" + "=" * 78)
print("BLOCK 7: REAL FITTED DROSOPHILA CIRCUIT (Verd 2017 W_v + D=0.5 + b=12 + SE)")
print("=" * 78)
R_v = np.array([10.0001, 16.9328, 15.9656, 13.0138]) / 60.0       # s^-1 [hb, Kr, gt, kni]
t_half_v = np.array([15.4725, 9.6659, 9.6622, 19.9993]) * 60.0    # s
lam_v = np.log(2.0) / t_half_v
W_v = np.array([
    [ 0.0102,  0.0000,  0.0246, -0.2625],  # hb
    [-0.0040,  0.0113, -0.2723, -0.0106],  # Kr
    [-0.0060, -0.3882,  0.0047,  0.0162],  # gt
    [-0.1821,  0.0000, -0.0642,  0.0055],  # kni
])
gmax_v = R_v / lam_v
W_dimless = W_v * gmax_v[None, :]
print("Dimensionless autoactivation W_aa * gmax_a [hb, Kr, gt, kni]:",
      np.round(np.diag(W_dimless), 2).tolist(), "vs threshold h=-2.5")
assert W_dimless[1, 1] > 2.5

k_hop_dros = 0.5 / (8.5**2)
z_el = 30.0 + np.arange(Nz) * (68.0 / Nz)

def phi_verd(u):
    return 0.5 * (u / np.sqrt(u**2 + 1.0) + 1.0)

def init_verd():
    g = np.zeros((4, Nz))
    g[0] = gmax_v[0] * (0.5 * (1 - np.tanh((z_el - 46.0) / 2.5)) + 0.7 * 0.5 * (1 + np.tanh((z_el - 84.0) / 2.5)))
    g[1] = gmax_v[1] * 0.5 * (1 + np.tanh((z_el - 45.0) / 2.5)) * 0.5 * (1 - np.tanh((z_el - 62.0) / 2.5))
    g[3] = gmax_v[3] * 0.5 * (1 + np.tanh((z_el - 59.0) / 2.5)) * 0.5 * (1 - np.tanh((z_el - 74.0) / 2.5))
    g[2] = gmax_v[2] * 0.5 * (1 + np.tanh((z_el - 73.0) / 2.5)) * 0.5 * (1 - np.tanh((z_el - 90.0) / 2.5))
    return g

def mod_W(mode="WT", nn_scale=1.0):
    W = W_v.copy()
    nn_pairs = [((0, 1), (1, 0)), ((1, 3), (3, 1)), ((3, 2), (2, 3)), ((2, 0), (0, 2))]
    if mode == "no_auto":
        np.fill_diagonal(W, 0.0)
    elif mode == "sym_NN":
        for (a, b), _ in nn_pairs:
            da = 0.5 * (W[a, b] * gmax_v[b] + W[b, a] * gmax_v[a])
            W[a, b] = da / gmax_v[b]; W[b, a] = da / gmax_v[a]
    elif mode == "no_NN":
        for (a, b), _ in nn_pairs:
            W[a, b] = 0.0; W[b, a] = 0.0
    if nn_scale != 1.0:
        for (a, b), _ in nn_pairs:
            W[a, b] *= nn_scale; W[b, a] *= nn_scale
    return W

def get_b_el(g_arr, gene, left_to_right=False, z_lo=35.0, z_hi=92.0):
    mask = (z_el >= z_lo) & (z_el <= z_hi)
    zs = z_el[mask]; vals = g_arr[:, mask]
    mx = np.max(vals, axis=1, keepdims=True)
    norm = vals / np.maximum(1e-6, mx)
    pos = np.full(g_arr.shape[0], np.nan)
    for m in range(g_arr.shape[0]):
        if mx[m, 0] < 0.15 * gmax_v[gene]: continue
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

def run_verd(W, h_eff=0.5, pin_ant=True, pin_post=True, N_m=6480.0, b_burst=12.0, rho_SE=0.50,
             n_traj=50, T_max_min=120.0, dt=5.0, seed=707):
    rng = np.random.default_rng(seed)
    g = np.tile(init_verd()[None, :, :], (n_traj, 1, 1))
    s_copy = N_m / gmax_v
    inv_Nphi = 1.0 / 8.0; sqrt_dt = np.sqrt(dt)
    n_steps = int(T_max_min * 60.0 / dt)
    st44 = int(round(44.0 * 60.0 / dt))
    bKr0 = get_b_el(g[:, 1, :], 1, False, 40, 75)
    bkni0 = get_b_el(g[:, 3, :], 3, False, 50, 85)
    bgt0 = get_b_el(g[:, 2, :], 2, True, 50, 85)
    alive = np.ones(n_traj, dtype=bool); fpt = np.full(n_traj, T_max_min)
    s44 = np.nan; bKr44 = bkni44 = bgt44 = None
    lap = np.empty_like(g)
    Rc = R_v[None, :, None] * s_copy[None, :, None]
    inv_s2 = 1.0 / (s_copy[None, :, None]**2)
    for st in range(1, n_steps + 1):
        u = np.einsum('ab,mbz->maz', W, g) + h_eff
        f = phi_verd(u)
        if pin_ant: f[:, 0, :2] = 1.0
        if pin_post: f[:, 0, -2:] = 1.0
        lap[:, :, 1:-1] = g[:, :, :-2] - 2.0 * g[:, :, 1:-1] + g[:, :, 2:]
        lap[:, :, 0] = g[:, :, 1] - g[:, :, 0]; lap[:, :, -1] = g[:, :, -2] - g[:, :, -1]
        drift = R_v[None, :, None] * f - lam_v[None, :, None] * g + k_hop_dros * lap
        gc = np.maximum(0.0, g * s_copy[None, :, None])
        vloc = inv_Nphi * (Rc * f * (1.0 + rho_SE * b_burst) + rho_SE * 2.0 * (Rc**2) * f * (1.0 - f) * 10.0
                           + lam_v[None, :, None] * gc) * inv_s2
        vbnd = inv_Nphi * k_hop_dros * (gc[:, :, :-1] + gc[:, :, 1:]) * inv_s2
        g = g + drift * dt + rng.standard_normal(g.shape) * np.sqrt(np.maximum(0.0, vloc)) * sqrt_dt
        fl = rng.standard_normal(vbnd.shape) * np.sqrt(np.maximum(0.0, vbnd)) * sqrt_dt
        g[:, :, :-1] += fl; g[:, :, 1:] -= fl
        np.maximum(0.0, g, out=g)
        if st % 12 == 0:
            ng = g / gmax_v[None, :, None]
            ok = np.all(ng.max(axis=2) > 0.20, axis=1) & (ng.sum(axis=2).min(axis=1) / np.maximum(1e-9, ng.sum(axis=(1, 2))) > 0.03)
            dn = alive & (~ok)
            if np.any(dn): fpt[dn] = st * dt / 60.0; alive[dn] = False
        if st == st44:
            s44 = float(alive.mean())
            bKr44 = get_b_el(g[:, 1, :], 1, False, 35, 75)
            bkni44 = get_b_el(g[:, 3, :], 3, False, 40, 85)
            bgt44 = get_b_el(g[:, 2, :], 2, True, 45, 85)
    nd = int((~alive).sum()); tau = float(fpt.sum()) / nd if nd > 0 else np.inf
    return dict(tau=tau, s44=s44,
                dKr=float(np.nanmean(bKr44 - bKr0)), dkni=float(np.nanmean(bkni44 - bkni0)), dgt=float(np.nanmean(bgt44 - bgt0)),
                sKr=float(np.nanstd(bKr44)), skni=float(np.nanstd(bkni44)), sgt=float(np.nanstd(bgt44)))

verd_res = {}
print("\nVerd 2017 post-maternal-fade ablations (t=44 min Crombach 2012 T1->T8 window, n=50):")
for lbl, Wm, rse, Nm, he in [
    ("WT_1E",       mod_W("WT"),      1.00, 6480.0,  0.5),
    ("WT_SE0.50",   mod_W("WT"),      0.50, 6480.0,  0.5),
    ("WT_SE0.29",   mod_W("WT"),      0.29, 6480.0,  0.5),
    ("WT_LowN_1E",  mod_W("WT"),      1.00,  200.0,  0.5),
    ("WT_LowN_SE",  mod_W("WT"),      0.29,  200.0,  0.5),
    ("NoAuto",      mod_W("no_auto"), 0.50, 6480.0,  0.5),
    ("SymNN",       mod_W("sym_NN"),  0.50, 6480.0,  0.5),
    ("NoNN",        mod_W("no_NN"),   0.50, 6480.0,  0.5),
    ("HalfNN",      mod_W("WT", 0.5), 0.50, 6480.0,  0.5),
    ("DoubleNN",    mod_W("WT", 2.0), 0.50, 6480.0,  0.5),
    ("WT_LowDrv",   mod_W("WT"),      0.50, 6480.0, -0.5),
    ("NoAuto_LD",   mod_W("no_auto"), 0.50, 6480.0, -0.5),
]:
    r = run_verd(Wm, h_eff=he, N_m=Nm, rho_SE=rse)
    verd_res[lbl] = r
    print(f"  {lbl:11s}: tau={r['tau']:6.1f}m S44={r['s44']:.2f} | "
          f"d(Kr,kni,gt)=({r['dKr']:+5.2f},{r['dkni']:+5.2f},{r['dgt']:+5.2f})%EL | "
          f"sig=({r['sKr']:.2f},{r['skni']:.2f},{r['sgt']:.2f})%EL")

assert verd_res["WT_SE0.50"]["s44"] == 1.0 and 50.0 < verd_res["WT_SE0.50"]["tau"] < 60.0
assert -6.5 < verd_res["WT_SE0.50"]["dKr"] < -4.5 and -4.0 < verd_res["WT_SE0.50"]["dgt"] < -2.5
assert verd_res["WT_SE0.29"]["sKr"] < verd_res["WT_SE0.50"]["sKr"] < verd_res["WT_1E"]["sKr"]
assert verd_res["NoAuto"]["tau"] < 0.85 * verd_res["WT_SE0.50"]["tau"] and verd_res["NoAuto"]["s44"] == 0.0
assert verd_res["NoAuto_LD"]["tau"] < 0.75 * verd_res["WT_LowDrv"]["tau"]
assert verd_res["SymNN"]["dgt"] > 0.0 and verd_res["SymNN"]["tau"] > 80.0
assert np.isinf(verd_res["NoNN"]["tau"]) and np.isinf(verd_res["HalfNN"]["tau"])
assert verd_res["DoubleNN"]["tau"] < 42.0 and verd_res["DoubleNN"]["s44"] == 0.0

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED! Total elapsed: {time.time() - T_START:.2f} s")
print("=" * 78)
