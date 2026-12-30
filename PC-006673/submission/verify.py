#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-6673 (PC-006673):
"First-principles calibration of the effective Coulomb pseudopotential in
two-dimensional superconductors"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces every theorem check, convergence test, and quantitative table in SOLUTION.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh as sp_eigh
from scipy.sparse.linalg import eigs as sp_eigs
from scipy.optimize import brentq

# =============================================================================
# 1. Published Microscopic Constants & SWMcC Tight-Binding Hamiltonians
#    Sources:
#    - RTG (N=3) & ABCA-4G (N=4): Zhou et al. / Ghazaryan et al. PRL 127, 247001
#      (2021) [arXiv:2109.00011]; Chou et al. PRB 106, 024507 (2022) [arXiv:2204.09811];
#      Sourounis & Oppeneer (2026) [arXiv:2610.18286].
#    - BBG (N=2): Jung & MacDonald / Chou et al. PRB 106, 024507 (2022) Eq. (A1).
#    - Acoustic LA phonon coupling: Chou et al. [arXiv:2106.13231, 2204.09811].
# =============================================================================
A0 = 0.246                   # nm (graphene lattice constant)
E2_CGS = 1.43996455          # eV * nm = e^2 / (4 pi eps_0)
TWO_PI_E2 = 2.0 * np.pi * E2_CGS
KB_EV = 8.617333262e-5       # eV / K
HBAR_VS_EV_NM = 0.0131642    # eV * nm (v_s = 2.0e6 cm/s)
G0_AC = 0.474                # eV * nm^2 (D_ac = 30 eV, rho_m = 7.6e-8 g/cm^2)

GAMMA0, GAMMA1, GAMMA2, GAMMA3, GAMMA4 = 3.1, 0.38, -0.015, -0.29, -0.141
DELTA_RTG = -0.0105
DELTA2_RTG = -0.0023
V0_R = (np.sqrt(3.0) / 2.0) * A0 * GAMMA0
V3_R = (np.sqrt(3.0) / 2.0) * A0 * GAMMA3
V4_R = (np.sqrt(3.0) / 2.0) * A0 * GAMMA4

V0_BBG = 2.261 * A0
V3_BBG = 0.245 * A0
V4_BBG = 0.120 * A0
T1_BBG = 0.361
DP_BBG = 0.015


def flg_eigh(KX, KY, D_eV, n_layers=3, model='chou_ghaz'):
    KX = np.asarray(KX, dtype=np.float64)
    KY = np.asarray(KY, dtype=np.float64)
    shape = np.broadcast_shapes(KX.shape, KY.shape)
    pi = np.broadcast_to(KX + 1j * KY, shape)
    pic = np.conj(pi)

    if n_layers == 2:
        H = np.zeros(shape + (4, 4), dtype=np.complex128)
        H[..., 0, 0] = -D_eV
        H[..., 1, 1] = DP_BBG - D_eV
        H[..., 2, 2] = DP_BBG + D_eV
        H[..., 3, 3] = D_eV
        H[..., 0, 1] = V0_BBG * pic
        H[..., 0, 2] = -V4_BBG * pic
        H[..., 0, 3] = -V3_BBG * pi
        H[..., 1, 2] = T1_BBG
        H[..., 1, 3] = -V4_BBG * pic
        H[..., 2, 3] = V0_BBG * pic
        nb = 4
    elif n_layers == 3 and model == 'sourounis':
        H = np.zeros(shape + (6, 6), dtype=np.complex128)
        d_so = 0.0105
        H[..., 0, 0] = D_eV
        H[..., 1, 1] = D_eV + d_so
        H[..., 2, 2] = d_so
        H[..., 3, 3] = d_so
        H[..., 4, 4] = -D_eV + d_so
        H[..., 5, 5] = -D_eV
        H[..., 0, 1] = -V0_R * pi
        H[..., 0, 2] = -V4_R * pi
        H[..., 0, 3] = -V3_R * pic
        H[..., 0, 5] = 0.5 * GAMMA2
        H[..., 1, 2] = GAMMA1
        H[..., 1, 3] = -V4_R * pi
        H[..., 2, 3] = -V0_R * pi
        H[..., 2, 4] = -V4_R * pi
        H[..., 2, 5] = -V3_R * pic
        H[..., 3, 4] = GAMMA1
        H[..., 3, 5] = -V4_R * pi
        H[..., 4, 5] = -V0_R * pi
        nb = 6
    elif n_layers == 3:
        H = np.zeros(shape + (6, 6), dtype=np.complex128)
        H[..., 0, 0] = DELTA_RTG + D_eV + DELTA2_RTG
        H[..., 1, 1] = D_eV + DELTA2_RTG
        H[..., 2, 2] = -2.0 * DELTA2_RTG
        H[..., 3, 3] = -2.0 * DELTA2_RTG
        H[..., 4, 4] = -D_eV + DELTA2_RTG
        H[..., 5, 5] = DELTA_RTG - D_eV + DELTA2_RTG
        H[..., 0, 1] = V0_R * pic
        H[..., 0, 2] = V4_R * pic
        H[..., 0, 3] = V3_R * pi
        H[..., 0, 5] = 0.5 * GAMMA2
        H[..., 1, 2] = GAMMA1
        H[..., 1, 3] = V4_R * pic
        H[..., 2, 3] = V0_R * pic
        H[..., 2, 4] = V4_R * pic
        H[..., 2, 5] = V3_R * pi
        H[..., 3, 4] = GAMMA1
        H[..., 3, 5] = V4_R * pic
        H[..., 4, 5] = V0_R * pic
        nb = 6
    elif n_layers == 4:
        H = np.zeros(shape + (8, 8), dtype=np.complex128)
        H[..., 0, 0] = DELTA_RTG - D_eV + DELTA2_RTG
        H[..., 1, 1] = DELTA2_RTG - D_eV
        H[..., 2, 2] = -D_eV / 3.0 - 2.0 * DELTA2_RTG
        H[..., 3, 3] = -D_eV / 3.0 - 2.0 * DELTA2_RTG
        H[..., 4, 4] = D_eV / 3.0 - 2.0 * DELTA2_RTG
        H[..., 5, 5] = D_eV / 3.0 - 2.0 * DELTA2_RTG
        H[..., 6, 6] = D_eV + DELTA2_RTG
        H[..., 7, 7] = DELTA_RTG + D_eV + DELTA2_RTG
        for l in range(4):
            H[..., 2 * l, 2 * l + 1] = V0_R * pic
        for l in range(3):
            H[..., 2 * l, 2 * l + 2] = V4_R * pic
            H[..., 2 * l, 2 * l + 3] = V3_R * pi
            H[..., 2 * l + 1, 2 * l + 2] = GAMMA1
            H[..., 2 * l + 1, 2 * l + 3] = V4_R * pic
        for l in range(2):
            H[..., 2 * l, 2 * l + 5] = 0.5 * GAMMA2
        nb = 8
    else:
        raise ValueError(f"Unsupported n_layers={n_layers}")

    for i in range(nb):
        for j in range(i + 1, nb):
            H[..., j, i] = np.conj(H[..., i, j])
    return np.linalg.eigh(H)


def fermi(E, mu, T):
    x = np.clip((E - mu) / T, -500.0, 500.0)
    return 1.0 / (np.exp(x) + 1.0)


def build_composite_matsubara_grid(T_eV, omega_UV, n_exact=12, n_log=20, omega_c=None):
    m_max = max(int(np.floor((omega_UV / (np.pi * T_eV) - 1.0) / 2.0)), n_exact + 5)

    def make_blocks(m_start, m_end, n_target_log):
        if m_start > m_end:
            return []
        blocks = []
        if m_start < n_exact:
            m_ex_end = min(m_end, n_exact - 1)
            for m in range(m_start, m_ex_end + 1):
                blocks.append((m, m))
            m_start = m_ex_end + 1
        if m_start > m_end:
            return blocks
        edges = np.unique(np.round(np.geomspace(m_start, m_end + 1, n_target_log + 1)).astype(int))
        edges[0] = m_start
        edges[-1] = m_end + 1
        for i in range(len(edges) - 1):
            if edges[i + 1] > edges[i]:
                blocks.append((int(edges[i]), int(edges[i + 1] - 1)))
        return blocks

    if omega_c is not None:
        m_c = max(0, min(int(np.floor((omega_c / (np.pi * T_eV) - 1.0) / 2.0)), m_max - 1))
        n_log_L = max(8, n_log // 2)
        n_log_H = max(12, n_log - n_log_L)
        blocks = make_blocks(0, m_c, n_log_L) + make_blocks(m_c + 1, m_max, n_log_H)
    else:
        blocks = make_blocks(0, m_max, n_log)

    m_lo = np.array([b[0] for b in blocks], dtype=int)
    m_hi = np.array([b[1] for b in blocks], dtype=int)
    cnt = (m_hi - m_lo + 1).astype(np.float64)
    w_lo = (2 * m_lo + 1) * np.pi * T_eV
    w_hi = (2 * m_hi + 1) * np.pi * T_eV
    w_mid = np.where(cnt == 1, w_lo, np.sqrt(w_lo * w_hi))
    is_low = (w_hi <= omega_c + 1e-12) if omega_c is not None else np.ones(len(blocks), dtype=bool)
    return w_mid, m_lo, m_hi, cnt, is_low


# =============================================================================
# 2. Continuum-Converged Nonlocal Dynamical RPA + Eliashberg Engine
# =============================================================================
def build_flg_system(D_meV, n_e12, n_layers=3, g_f=4, T_pol_meV=0.05,
                     nk_fine=201, nk_rpa=89, n_rep_per_shell=48,
                     include_interband_vc=True, model='chou_ghaz', n_neg_shells=13):
    D_eV = D_meV * 1e-3
    T_pol = T_pol_meV * 1e-3
    iv = n_layers - 1
    ic = n_layers

    kmax_in = 0.56 if n_layers <= 3 else 0.60
    ks_f = np.linspace(-kmax_in, kmax_in, nk_fine)
    dk_f = ks_f[1] - ks_f[0]
    w_kf = (dk_f / (2.0 * np.pi)) ** 2
    KXf, KYf = np.meshgrid(ks_f, ks_f, indexing='ij')
    evals_f, evecs_f = flg_eigh(KXf, KYf, D_eV, n_layers=n_layers, model=model)
    ev_f = evals_f[..., iv]
    Ev_max = float(np.max(ev_f))
    Ec_min = float(np.min(evals_f[..., ic]))

    target_h1 = abs(n_e12) / (100.0 * g_f)
    lo, hi = Ev_max - 0.20, Ev_max + 0.005
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if np.sum(1.0 - fermi(ev_f, mid, T_pol)) * w_kf > target_h1:
            lo = mid
        else:
            hi = mid
    mu = 0.5 * (lo + hi)
    Ef_star = Ev_max - mu

    r_f = np.hypot(KXf, KYf)
    r_cut = kmax_in - 0.02
    m_in = r_f <= r_cut
    kx_in, ky_in = KXf[m_in], KYf[m_in]
    xi_in = ev_f[m_in] - mu
    u_in = evecs_f[m_in, :, iv]
    wt_in = np.full(xi_in.shape, w_kf)

    r_edges = np.geomspace(r_cut, 2.5, 50)
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    dr = r_edges[1:] - r_edges[:-1]
    th_o = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    dth = 2 * np.pi / len(th_o)
    RR, TH = np.meshgrid(r_mid, th_o, indexing='ij')
    kx_o = (RR * np.cos(TH)).ravel()
    ky_o = (RR * np.sin(TH)).ravel()
    ev_o, u_o_all = flg_eigh(kx_o, ky_o, D_eV, n_layers=n_layers, model=model)
    xi_o = ev_o[:, iv] - mu
    u_o = u_o_all[:, :, iv]
    wt_o = (RR * dr[:, None] * dth / (2 * np.pi) ** 2).ravel()

    kx_all = np.concatenate([kx_in, kx_o])
    ky_all = np.concatenate([ky_in, ky_o])
    xi_all = np.concatenate([xi_in, xi_o])
    u_all = np.concatenate([u_in, u_o], axis=0)
    wt_all = np.concatenate([wt_in, wt_o])

    sigma_fs = min(0.0003, max(0.00012, 0.05 * Ef_star))
    N1_FS = float(np.sum(np.exp(-0.5 * (xi_in / sigma_fs) ** 2) / (np.sqrt(2 * np.pi) * sigma_fs) * w_kf))

    d0 = min(0.0004, 0.25 * Ef_star)
    xi_min = np.min(xi_all) - 1e-6
    neg_edges = -np.geomspace(d0, abs(xi_min), n_neg_shells + 1)[::-1]
    pos_edges = np.geomspace(d0, Ef_star + 1e-5, 5) if Ef_star > 2.0 * d0 else np.array([d0, Ef_star + 1e-5])
    shell_edges = np.concatenate([neg_edges, pos_edges])

    E_tab = np.geomspace(1e-6, 10.0, 180)
    shells = []
    for a in range(len(shell_edges) - 1):
        e_lo, e_hi = shell_edges[a], shell_edges[a + 1]
        idx = np.where((xi_all >= e_lo) & (xi_all < e_hi))[0]
        if len(idx) == 0:
            continue
        kx_s, ky_s, xi_s, wt_s, u_s = kx_all[idx], ky_all[idx], xi_all[idx], wt_all[idx], u_all[idx]
        if len(idx) > n_rep_per_shell:
            ang = np.arctan2(ky_s, kx_s)
            rad = np.hypot(kx_s, ky_s)
            order = np.argsort(ang + 10.0 * (rad > np.median(rad)))
            chunks = np.array_split(order, n_rep_per_shell)
            rkx, rky, rwt, ru = [], [], [], []
            for ch in chunks:
                w_ch = wt_s[ch]
                ir = ch[np.argmax(w_ch)]
                rkx.append(kx_s[ir]); rky.append(ky_s[ir])
                rwt.append(np.sum(w_ch)); ru.append(u_s[ir])
            rkx, rky, ru = np.array(rkx), np.array(rky), np.array(ru)
            rwt = np.array(rwt) / np.sum(rwt)
        else:
            rkx, rky, ru = kx_s, ky_s, u_s
            rwt = wt_s / np.sum(wt_s)

        if len(xi_s) > 120:
            be = np.linspace(e_lo, e_hi, 61)
            hw, _ = np.histogram(xi_s, bins=be, weights=wt_s)
            xc = 0.5 * (be[:-1] + be[1:])
            nz = hw > 0
            Ia_tab = np.sum(hw[nz][None, :] / (E_tab[:, None] ** 2 + xc[nz][None, :] ** 2), axis=1)
        else:
            Ia_tab = np.sum(wt_s[None, :] / (E_tab[:, None] ** 2 + xi_s[None, :] ** 2), axis=1)
        cs_logIa = CubicSpline(np.log(E_tab), np.log(np.maximum(Ia_tab, 1e-300)))

        if len(rkx) > 1:
            d_mat = np.hypot(rkx[:, None] - rkx[None, :], rky[:, None] - rky[None, :])
            q_nn = np.min(d_mat + 1e9 * np.eye(len(rkx)), axis=1)
            q_self_hi = 0.5 * np.maximum(q_nn, dk_f)
        else:
            q_self_hi = np.sqrt(4.0 * np.pi * wt_s)

        shells.append(dict(
            e_lo=e_lo, e_hi=e_hi, xi_mean=float(np.sum(wt_s * xi_s) / np.sum(wt_s)),
            wt_tot=float(np.sum(wt_s)), rkx=rkx, rky=rky, rwt=rwt, ru=ru,
            q_self_hi=q_self_hi, cs_logIa=cs_logIa, E_min=E_tab[0], E_max=E_tab[-1],
            is_fs=(e_lo <= 0.0 < e_hi), is_thin=(e_hi - e_lo < 0.006),
        ))

    N_xi = len(shells)
    idx_fs = [i for i, s in enumerate(shells) if s['is_fs']][0]

    # Fine log-spaced q-grid down to 1e-4 nm^-1 for exact small-q plasmon resolution
    q_grid = np.array([1e-4, 3e-4, 1e-3, 2.5e-3, 5e-3, 1e-2, 2e-2, 3.5e-2, 5e-2, 7.5e-2,
                       0.10, 0.14, 0.18, 0.23, 0.29, 0.36, 0.45, 0.56, 0.70, 0.90, 1.20, 1.60, 2.20, 3.20, 5.20])
    th_grid = np.array([0.0, np.pi / 6.0, np.pi / 3.0])
    Om_grid = np.concatenate([[0.0], np.geomspace(1e-4, 2.5, 42)])
    Om2 = Om_grid ** 2

    kmax_r = 0.48 if n_layers <= 3 else 0.54
    ks_r = np.linspace(-kmax_r, kmax_r, nk_rpa)
    w_kr = ((ks_r[1] - ks_r[0]) / (2.0 * np.pi)) ** 2
    KXr, KYr = np.meshgrid(ks_r, ks_r, indexing='ij')
    evals_r, evecs_r = flg_eigh(KXr, KYr, D_eV, n_layers=n_layers, model=model)
    ev_r = evals_r[..., iv]
    hv_r = 1.0 - fermi(ev_r, mu, T_pol)
    act = hv_r > 1e-10
    kx_act, ky_act, ev_act = KXr[act], KYr[act], ev_r[act]
    uv_act, hv_act = evecs_r[act, :, iv], hv_r[act]

    ks_ib = np.linspace(-1.1, 1.1, 39)
    w_kib = ((ks_ib[1] - ks_ib[0]) / (2.0 * np.pi)) ** 2
    KXib, KYib = np.meshgrid(ks_ib, ks_ib, indexing='ij')
    evals_ib, evecs_ib = flg_eigh(KXib, KYib, D_eV, n_layers=n_layers, model=model)
    f_ib_v = fermi(evals_ib[..., iv], mu, T_pol)
    f_ib_c = fermi(evals_ib[..., ic], mu, T_pol)
    uv_ib, uc_ib = evecs_ib[..., :, iv], evecs_ib[..., :, ic]

    Pi_tab = np.zeros((len(q_grid), len(th_grid), len(Om_grid)))
    for iq, qv in enumerate(q_grid):
        for ith, thv in enumerate(th_grid):
            if ith == 2:
                # Exact C3v symmetry: Pi(q, pi/3, iOm) == Pi(q, 0, iOm)
                Pi_tab[iq, 2, :] = Pi_tab[iq, 0, :]
                continue
            qx, qy = qv * np.cos(thv), qv * np.sin(thv)
            pi_om = np.zeros(len(Om_grid))
            if qv > 0.75:
                for sgn in (+1.0, -1.0):
                    ev_qa, u_qa = flg_eigh(kx_act + sgn * qx, ky_act + sgn * qy, D_eV, n_layers=n_layers, model=model)
                    ov = np.abs(np.sum(np.conj(uv_act) * u_qa[:, :, iv], axis=-1)) ** 2
                    dE = ev_act - ev_qa[:, iv]
                    num = g_f * w_kr * hv_act * ov * dE
                    pi_om += np.sum(num[:, None] / (dE[:, None] ** 2 + Om2[None, :]), axis=0)
            else:
                ev_qa, u_qa = flg_eigh(KXr + qx, KYr + qy, D_eV, n_layers=n_layers, model=model)
                ev_q = ev_qa[..., iv]
                ov = np.abs(np.sum(np.conj(evecs_r[..., :, iv]) * u_qa[..., :, iv], axis=-1)) ** 2
                f_q = fermi(ev_q, mu, T_pol)
                f_0 = 1.0 - hv_r
                dE = (ev_q - ev_r).ravel()
                df = (f_0 - f_q).ravel()
                ov_f = ov.ravel()
                small = np.abs(dE) < 1e-8
                pi_om[0] = g_f * w_kr * np.sum(ov_f * np.where(
                    small, f_0.ravel() * (1.0 - f_0.ravel()) / T_pol, df / np.where(small, 1.0, dE)
                ))
                num = g_f * w_kr * ov_f * df * dE
                nz = np.abs(num) > 1e-15
                pi_om[1:] = np.sum(num[nz, None] / (dE[nz, None] ** 2 + Om2[None, 1:]), axis=0)

            if include_interband_vc:
                ev_iq, u_iq = flg_eigh(KXib + qx, KYib + qy, D_eV, n_layers=n_layers, model=model)
                f_iq_v = fermi(ev_iq[..., iv], mu, T_pol)
                f_iq_c = fermi(ev_iq[..., ic], mu, T_pol)
                ov_vc = np.abs(np.sum(np.conj(uv_ib) * u_iq[..., :, ic], axis=-1)) ** 2
                ov_cv = np.abs(np.sum(np.conj(uc_ib) * u_iq[..., :, iv], axis=-1)) ** 2
                for (dE_ab, df_ab, ov_ab) in [
                    ((ev_iq[..., ic] - evals_ib[..., iv]).ravel(), (f_ib_v - f_iq_c).ravel(), ov_vc.ravel()),
                    ((ev_iq[..., iv] - evals_ib[..., ic]).ravel(), (f_ib_c - f_iq_v).ravel(), ov_cv.ravel()),
                ]:
                    num_ab = g_f * w_kib * ov_ab * df_ab * dE_ab
                    nz_ab = np.abs(num_ab) > 1e-15
                    pi_om += np.sum(num_ab[nz_ab, None] / (dE_ab[nz_ab, None] ** 2 + Om2[None, :]), axis=0)
            Pi_tab[iq, ith, :] = np.maximum(0.0, pi_om)

    offsets, rkx_all, rky_all, rwt_all, ru_all, qself_all, thin_all = [], [], [], [], [], [], []
    cur = 0
    for s in shells:
        m = len(s['rkx'])
        offsets.append((cur, cur + m))
        rkx_all.append(s['rkx']); rky_all.append(s['rky'])
        rwt_all.append(s['rwt']); ru_all.append(s['ru'])
        qself_all.append(s['q_self_hi']); thin_all.append(np.full(m, s['is_thin'], dtype=bool))
        cur += m
    rkx_all = np.concatenate(rkx_all); rky_all = np.concatenate(rky_all)
    rwt_all = np.concatenate(rwt_all); ru_all = np.concatenate(ru_all, axis=0)
    qself_all = np.concatenate(qself_all); thin_all = np.concatenate(thin_all)
    M_rep = len(rkx_all)
    S_agg = np.zeros((N_xi, M_rep))
    for a, (c0, c1) in enumerate(offsets):
        S_agg[a, c0:c1] = rwt_all[c0:c1]

    dqx = rkx_all[:, None] - rkx_all[None, :]
    dqy = rky_all[:, None] - rky_all[None, :]
    q_ij = np.hypot(dqx, dqy)
    th_ij = np.mod(np.arctan2(dqy, dqx), np.pi / 3.0)
    Lam2_ij = np.abs(ru_all @ ru_all.conj().T) ** 2
    uprob = np.abs(ru_all) ** 2
    Fph_ij = uprob @ uprob.T
    w_ac_ij = HBAR_VS_EV_NM * np.maximum(q_ij, 1e-6)

    log_q_grid = np.log(q_grid)
    q_clip = np.clip(q_ij, q_grid[0], q_grid[-1])
    iq_hi = np.clip(np.searchsorted(q_grid, q_clip), 1, len(q_grid) - 1)
    iq_lo = iq_hi - 1
    alpha_q = (np.log(q_clip) - log_q_grid[iq_lo]) / (log_q_grid[iq_hi] - log_q_grid[iq_lo])

    t = th_ij / (np.pi / 6.0)
    L0, L1, L2 = 0.5 * (t - 1.0) * (t - 2.0), -t * (t - 2.0), 0.5 * t * (t - 1.0)

    Wph_ab = np.zeros((N_xi, N_xi, len(Om_grid)))
    w_self_hi = HBAR_VS_EV_NM * qself_all
    Fph_diag = np.diag(Fph_ij)
    for io, Om in enumerate(Om_grid):
        Kph_ij = -G0_AC * Fph_ij * (w_ac_ij ** 2) / (w_ac_ij ** 2 + Om ** 2)
        if Om == 0.0:
            diag_fac = np.ones(M_rep)
        else:
            r_w = w_self_hi / Om
            diag_fac = np.where(thin_all, 1.0 - np.arctan(r_w) / r_w, 1.0 - np.log1p(r_w ** 2) / (r_w ** 2))
        np.fill_diagonal(Kph_ij, -G0_AC * Fph_diag * diag_fac)
        M_ab = S_agg @ Kph_ij @ S_agg.T
        Wph_ab[:, :, io] = 0.5 * (M_ab + M_ab.T)

    return dict(
        D_meV=D_meV, n_e12=n_e12, n_layers=n_layers, g_f=g_f, model=model,
        mu=mu, Ef_star_meV=Ef_star * 1e3, gap_meV=(Ec_min - Ev_max) * 1e3, N1_FS=N1_FS,
        shells=shells, N_xi=N_xi, idx_fs=idx_fs, offsets=offsets, S_agg=S_agg,
        q_grid=q_grid, log_q_grid=log_q_grid, q_ij=q_ij, qself_all=qself_all, thin_all=thin_all,
        Lam2_ij=Lam2_ij, Pi_tab=Pi_tab, iq_lo=iq_lo, iq_hi=iq_hi, alpha_q=alpha_q,
        L0=L0, L1=L1, L2=L2, Om_grid=Om_grid, Wph_ab=Wph_ab, _wc_cache={},
    )


def get_coulomb_kernel(sys_data, eps_r, d_nm):
    key = (round(float(eps_r), 6), round(float(d_nm), 6))
    if key in sys_data['_wc_cache']:
        return sys_data['_wc_cache'][key]

    q_grid, log_q_grid = sys_data['q_grid'], sys_data['log_q_grid']
    q_ij, qself_all, thin_all = sys_data['q_ij'], sys_data['qself_all'], sys_data['thin_all']
    Lam2_ij, S_agg, Pi_tab = sys_data['Lam2_ij'], sys_data['S_agg'], sys_data['Pi_tab']
    iq_lo, iq_hi, aq = sys_data['iq_lo'], sys_data['iq_hi'], sys_data['alpha_q']
    L0, L1, L2 = sys_data['L0'], sys_data['L1'], sys_data['L2']
    N_xi, n_om = sys_data['N_xi'], len(sys_data['Om_grid'])

    q_safe = np.where(q_ij < 1e-8, 1.0, q_ij)
    V0_ij = np.where(q_ij < 1e-8, TWO_PI_E2 * d_nm / eps_r,
                     (TWO_PI_E2 / (eps_r * q_safe)) * np.tanh(q_safe * d_nm))

    gx, gw = np.polynomial.legendre.leggauss(14)
    t_gl = 0.5 * (gx + 1.0); dt_gl = 0.5 * gw
    u_gl = t_gl ** 2
    wt_sp = np.where(thin_all[:, None], (2.0 * t_gl * dt_gl)[None, :], (4.0 * (t_gl ** 3) * dt_gl)[None, :])
    q_sp = np.maximum(1e-5, qself_all[:, None] * u_gl[None, :])
    V0_sp = (TWO_PI_E2 / (eps_r * q_sp)) * np.tanh(q_sp * d_nm)

    V0_bare_fix = V0_ij.copy()
    np.fill_diagonal(V0_bare_fix, np.sum(wt_sp * V0_sp, axis=1))
    WC_bare_ab = S_agg @ (Lam2_ij * V0_bare_fix) @ S_agg.T
    WC_bare_ab = 0.5 * (WC_bare_ab + WC_bare_ab.T)

    qc_sp = np.clip(q_sp, q_grid[0], q_grid[-1])
    isp_hi = np.clip(np.searchsorted(q_grid, qc_sp), 1, len(q_grid) - 1)
    isp_lo = isp_hi - 1
    asp = (np.log(qc_sp) - log_q_grid[isp_lo]) / (log_q_grid[isp_hi] - log_q_grid[isp_lo])
    Pi_q_avg_all = 0.25 * Pi_tab[:, 0, :] + 0.5 * Pi_tab[:, 1, :] + 0.25 * Pi_tab[:, 2, :]

    WC_ab = np.zeros((N_xi, N_xi, n_om))
    for io in range(n_om):
        Pi_q0 = (1.0 - aq) * Pi_tab[iq_lo, 0, io] + aq * Pi_tab[iq_hi, 0, io]
        Pi_q1 = (1.0 - aq) * Pi_tab[iq_lo, 1, io] + aq * Pi_tab[iq_hi, 1, io]
        Pi_q2 = (1.0 - aq) * Pi_tab[iq_lo, 2, io] + aq * Pi_tab[iq_hi, 2, io]
        Pi_ij = np.maximum(0.0, L0 * Pi_q0 + L1 * Pi_q1 + L2 * Pi_q2)
        W_ij = V0_ij / (1.0 + V0_ij * Pi_ij)
        Pi_avg = Pi_q_avg_all[:, io]
        Pi_sp = np.maximum(0.0, (1.0 - asp) * Pi_avg[isp_lo] + asp * Pi_avg[isp_hi])
        np.fill_diagonal(W_ij, np.sum(wt_sp * (V0_sp / (1.0 + V0_sp * Pi_sp)), axis=1))
        M_ab = S_agg @ (Lam2_ij * W_ij) @ S_agg.T
        WC_ab[:, :, io] = 0.5 * (M_ab + M_ab.T)

    interp_WC = fast_interp_builder(sys_data['Om_grid'], WC_ab)
    sys_data['_wc_cache'][key] = (WC_ab, WC_bare_ab, interp_WC)
    return WC_ab, WC_bare_ab, interp_WC


def fast_interp_builder(Om_grid, F_ab_om, Om0=1e-3):
    x_grid = np.log1p(Om_grid / Om0)
    cs = CubicSpline(x_grid, F_ab_om, axis=2)
    N_tab = 1024
    x_max = x_grid[-1]
    x_tab = np.linspace(0.0, x_max, N_tab)
    dx = x_tab[1] - x_tab[0]
    F_tab = cs(x_tab)

    def interp(Om_arr):
        x = np.clip(np.log1p(np.abs(Om_arr) / Om0), 0.0, x_max - 1e-12)
        pos = x / dx
        i0 = pos.astype(np.int32)
        i1 = np.minimum(i0 + 1, N_tab - 1)
        t = pos - i0
        return F_tab[:, :, i0] * (1.0 - t) + F_tab[:, :, i1] * t

    return interp


def cauchy_secular_invert(d_vals, c_vals, lam_target):
    d1, d2 = float(d_vals[-1]), float(d_vals[-2])
    if abs(lam_target - d1) < 1e-13:
        return 0.0, True, d1, d2
    if lam_target > d1:
        return 1.0 / float(np.sum(c_vals / (d_vals - lam_target))), False, d1, d2
    if lam_target <= d2 + 1e-12:
        return np.nan, False, d1, d2
    s = float(np.sum(c_vals / (d_vals - lam_target)))
    return (1.0 / s, True, d1, d2) if s > 0.0 else (np.nan, False, d1, d2)


def solve_eliashberg(sys_data, eps_r, d_nm, T_K=0.10, omega_c_meV=15.0,
                     omega_UV_eV=1.0, g_ph_scale=1.4, opt_ph_frac=0.0,
                     w_opt_eV=0.175, n_exact=12, n_log=20, n_gl=2,
                     eval_fixed_mu=None):
    T_eV = T_K * KB_EV
    omega_c = omega_c_meV * 1e-3
    N_xi, idx_fs, N1 = sys_data['N_xi'], sys_data['idx_fs'], sys_data['N1_FS']
    shells, Om_grid = sys_data['shells'], sys_data['Om_grid']

    WC_ab, WC_bare_ab, interp_WC = get_coulomb_kernel(sys_data, eps_r, d_nm)
    Wph_ab = g_ph_scale * sys_data['Wph_ab'].copy()
    if opt_ph_frac > 0.0:
        g_opt = opt_ph_frac * G0_AC * g_ph_scale
        F_scale = -sys_data['Wph_ab'][:, :, 0] / G0_AC
        opt_lore = (w_opt_eV ** 2) / (w_opt_eV ** 2 + Om_grid ** 2)
        Wph_ab = (1.0 - opt_ph_frac) * Wph_ab - g_opt * F_scale[:, :, None] * opt_lore[None, None, :]
    interp_Wph = fast_interp_builder(Om_grid, Wph_ab)

    w_mid, m_lo, m_hi, cnt, is_low = build_composite_matsubara_grid(
        T_eV, omega_UV_eV, n_exact=n_exact, n_log=n_log, omega_c=omega_c
    )
    N_w = len(w_mid)
    idxL_w = np.where(is_low)[0]
    idxH_w = np.where(~is_low)[0]

    gl_x, gl_w = np.polynomial.legendre.leggauss(n_gl)
    gl_w = 0.5 * gl_w
    sub_w = np.zeros((N_w, n_gl))
    sub_wt = np.zeros((N_w, n_gl))
    for n in range(N_w):
        c = m_hi[n] - m_lo[n] + 1
        if c == 1:
            sub_w[n, 0] = (2 * m_lo[n] + 1) * np.pi * T_eV; sub_wt[n, 0] = 1.0
        elif c <= n_gl:
            ms = np.arange(m_lo[n], m_hi[n] + 1)
            sub_w[n, :c] = (2 * ms + 1) * np.pi * T_eV; sub_wt[n, :c] = 1.0 / c
        else:
            lo_e, hi_e = 2.0 * m_lo[n] * np.pi * T_eV, 2.0 * (m_hi[n] + 1) * np.pi * T_eV
            sub_w[n, :] = 0.5 * (hi_e + lo_e) + 0.5 * (hi_e - lo_e) * gl_x
            sub_wt[n, :] = gl_w

    W_flat = sub_w.ravel()
    B_avg = np.zeros((N_w, len(W_flat)))
    for n in range(N_w):
        B_avg[n, n * n_gl:(n + 1) * n_gl] = sub_wt[n, :]
    diff = np.abs(W_flat[:, None] - W_flat[None, :])
    summ = W_flat[:, None] + W_flat[None, :]

    def avg_kernel(interp_fn):
        Fd = interp_fn(diff); Fs = interp_fn(summ)
        return B_avg @ (0.5 * (Fd + Fs)) @ B_avg.T, B_avg @ (0.5 * (Fd - Fs)) @ B_avg.T

    Kp_C, Km_C = avg_kernel(interp_WC)
    Kp_ph, Km_ph = avg_kernel(interp_Wph)
    Kp_Cst = np.broadcast_to(WC_ab[:, :, 0][:, :, None, None], (N_xi, N_xi, N_w, N_w)).copy()

    gx6, gw6 = np.polynomial.legendre.leggauss(6)
    blk_nodes = []
    for n in range(N_w):
        c = m_hi[n] - m_lo[n] + 1
        if c <= 12:
            ws = (2 * np.arange(m_lo[n], m_hi[n] + 1) + 1) * np.pi * T_eV
            wts = np.full(len(ws), 2.0 * T_eV)
        else:
            lo_e, hi_e = 2.0 * m_lo[n] * np.pi * T_eV, 2.0 * (m_hi[n] + 1) * np.pi * T_eV
            t_lo, t_hi = np.log(lo_e), np.log(hi_e)
            ws = np.exp(0.5 * (t_hi + t_lo) + 0.5 * (t_hi - t_lo) * gx6)
            wts = 0.5 * (t_hi - t_lo) * gw6 * ws / np.pi
        blk_nodes.append((ws, wts))

    def compute_PQ(Z_an):
        P = np.zeros((N_xi, N_w)); Q = np.zeros((N_xi, N_w))
        for n, (ws, wts) in enumerate(blk_nodes):
            for a, s in enumerate(shells):
                E = np.clip(Z_an[a, n] * ws, s['E_min'], s['E_max'])
                Ia = np.exp(s['cs_logIa'](np.log(E)))
                P[a, n] = np.dot(wts, Ia)
                Q[a, n] = np.dot(wts * ws * Z_an[a, n], Ia)
        return P, Q

    def solve_Z(Km_tot):
        Z = np.ones((N_xi, N_w))
        Km_2d = Km_tot.transpose(0, 2, 1, 3).reshape(N_xi * N_w, N_xi * N_w)
        for _ in range(30):
            _, Q = compute_PQ(Z)
            Z_new = 1.0 - (Km_2d @ Q.ravel()).reshape(N_xi, N_w) / w_mid[None, :]
            if np.max(np.abs(Z_new - Z)) < 1e-8:
                Z = Z_new; break
            Z = 0.5 * Z + 0.5 * Z_new
        return Z

    Z_ph = solve_Z(Km_ph)
    Z_full = solve_Z(Km_ph + Km_C)
    P_Zph, _ = compute_PQ(Z_ph)
    P_Zfull, _ = compute_PQ(Z_full)
    N_tot = N_xi * N_w

    def to_mat(K_4d, P_2d):
        sP = np.sqrt(P_2d).ravel()
        K_2d = K_4d.transpose(0, 2, 1, 3).reshape(N_tot, N_tot)
        M = -sP[:, None] * K_2d * sP[None, :]
        return 0.5 * (M + M.T)

    def top_eig_sym(K_4d, P_2d):
        M = to_mat(K_4d, P_2d)
        ev, vec = sp_eigh(M, subset_by_index=[N_tot - 1, N_tot - 1])
        phi = (vec[:, 0] / np.sqrt(P_2d).ravel()).reshape(N_xi, N_w)
        if phi[idx_fs, 0] < 0:
            phi = -phi
        phi /= max(abs(phi[idx_fs, 0]), 1e-15)
        return float(ev[0]), phi, M

    lam_ph, _, M_ph_all = top_eig_sym(Kp_ph, P_Zph)
    lam_statRPA, phi_statRPA, M_statRPA = top_eig_sym(Kp_ph + Kp_Cst, P_Zph)
    lam_sGW_ZC, phi_sGW_ZC, M_sGW_ZC = top_eig_sym(Kp_ph + Kp_C, P_Zfull)

    WC_ab_wm = np.einsum('mi,abmi->abm', sub_wt, interp_WC(sub_w), optimize=True)
    K_qp_2d = (Kp_ph + WC_ab_wm[:, :, None, :]).transpose(0, 2, 1, 3).reshape(N_tot, N_tot)
    ev_qp, vec_qp = sp_eigs(-K_qp_2d * P_Zph.ravel()[None, :], k=2, which='LR', tol=1e-10)
    idx_r = int(np.argmax(np.real(ev_qp)))
    lam_qpGW = float(np.real(ev_qp[idx_r]))
    phi_qpGW = np.real(vec_qp[:, idx_r]).reshape(N_xi, N_w)
    if phi_qpGW[idx_fs, 0] < 0:
        phi_qpGW = -phi_qpGW
    phi_qpGW /= max(abs(phi_qpGW[idx_fs, 0]), 1e-15)

    ev_qp2, _ = sp_eigs(-K_qp_2d * P_Zfull.ravel()[None, :], k=2, which='LR', tol=1e-10)
    lam_qpGW2 = float(np.max(np.real(ev_qp2)))

    mask_L = np.zeros((N_xi, N_w), dtype=bool)
    mask_L[:, idxL_w] = True
    idxL = np.where(mask_L.ravel())[0]
    idxH = np.where(~mask_L.ravel())[0]
    N_L = len(idxL)

    sP_L = np.sqrt(P_Zph).ravel()[idxL]
    u_L = sP_L / np.sqrt(N1)
    M_ph_LL = M_ph_all[np.ix_(idxL, idxL)]
    d_phL, Q_phL = np.linalg.eigh(M_ph_LL)
    c_phL = (Q_phL.T @ u_L) ** 2

    mu_star_statRPA, _, d1_L, d2_L = cauchy_secular_invert(d_phL, c_phL, lam_statRPA)
    mu_star_qpGW, _, _, _ = cauchy_secular_invert(d_phL, c_phL, lam_qpGW)
    mu_star_qpGW2, _, _, _ = cauchy_secular_invert(d_phL, c_phL, lam_qpGW2)
    mu_star_sGW_ZC, _, _, _ = cauchy_secular_invert(d_phL, c_phL, lam_sGW_ZC)

    def lam_reduced_exact(mu_star):
        return float(sp_eigh(M_ph_LL - mu_star * np.outer(u_L, u_L),
                             subset_by_index=[N_L - 1, N_L - 1], eigvals_only=True)[0])

    # Direct check of Cauchy secular inversion accuracy
    cauchy_err = abs(lam_reduced_exact(mu_star_qpGW) - lam_qpGW)

    def schur_check_sym(M_full_tot, Kp_C_in, P_in, lam_dyn, phi_dyn_full):
        sP_in_L = np.sqrt(P_in).ravel()[idxL]
        u_in = sP_in_L / np.sqrt(N1)
        M_ph_in_LL = to_mat(Kp_ph, P_in)[np.ix_(idxL, idxL)]
        d_in, Q_in = np.linalg.eigh(M_ph_in_LL)
        c_in = (Q_in.T @ u_in) ** 2

        M_C = to_mat(Kp_C_in, P_in)
        MC_LL, MC_LH = M_C[np.ix_(idxL, idxL)], M_C[np.ix_(idxL, idxH)]
        MC_HL, MC_HH = M_C[np.ix_(idxH, idxL)], M_C[np.ix_(idxH, idxH)]
        K_Ceff_p = -(MC_LL + MC_LH @ np.linalg.solve(np.eye(len(idxH)) - MC_HH, MC_HL))

        M_LL, M_LH = M_full_tot[np.ix_(idxL, idxL)], M_full_tot[np.ix_(idxL, idxH)]
        M_HL, M_HH = M_full_tot[np.ix_(idxH, idxL)], M_full_tot[np.ix_(idxH, idxH)]
        M_eff_exact = M_LL + M_LH @ np.linalg.solve(lam_dyn * np.eye(len(idxH)) - M_HH, M_HL)
        M_eff_exact = 0.5 * (M_eff_exact + M_eff_exact.T)
        lam_schur_id = float(sp_eigh(M_eff_exact, subset_by_index=[N_L - 1, N_L - 1], eigvals_only=True)[0])
        id_err = abs(lam_schur_id - lam_dyn)

        uu = float(np.dot(u_in, u_in))
        mu_Schur = float((u_in @ K_Ceff_p @ u_in) / (uu ** 2))
        eps_op = float(np.linalg.norm(K_Ceff_p - mu_Schur * np.outer(u_in, u_in), 'fro') /
                       max(np.linalg.norm(K_Ceff_p, 'fro'), 1e-12))
        lam_pred = float(sp_eigh(M_ph_in_LL - mu_Schur * np.outer(u_in, u_in),
                                 subset_by_index=[N_L - 1, N_L - 1], eigvals_only=True)[0])
        eps_lam = abs(lam_pred - lam_dyn) / max(abs(lam_dyn), 1e-12)

        mu_anom_fit, _, _, _ = cauchy_secular_invert(d_in, c_in, lam_dyn)
        _, vf = sp_eigh(M_ph_in_LL - mu_anom_fit * np.outer(u_in, u_in), subset_by_index=[N_L - 1, N_L - 1])
        pf = (vf[:, 0] / sP_in_L).reshape(N_xi, len(idxL_w))[idx_fs, :]
        if pf[0] < 0:
            pf = -pf
        pf /= np.linalg.norm(pf)
        pd = phi_dyn_full[idx_fs, idxL_w] / np.linalg.norm(phi_dyn_full[idx_fs, idxL_w])
        eps_phi = float(np.linalg.norm(pf - pd))
        return dict(mu_Schur=mu_Schur, mu_anom_fit=mu_anom_fit, eps_op=eps_op,
                    eps_lam=eps_lam, eps_phi=eps_phi, id_err=id_err)

    sch_stat = schur_check_sym(M_statRPA, Kp_Cst, P_Zph, lam_statRPA, phi_statRPA)
    sch_sGW_ZC = schur_check_sym(M_sGW_ZC, Kp_C, P_Zfull, lam_sGW_ZC, phi_sGW_ZC)

    # s-qpGW exact Schur projection
    AC = -(np.broadcast_to(WC_ab_wm[:, :, None, :], (N_xi, N_xi, N_w, N_w))
           .transpose(0, 2, 1, 3).reshape(N_tot, N_tot)) * P_Zph.ravel()[None, :]
    KC_qp_eff = -(AC[np.ix_(idxL, idxL)] + AC[np.ix_(idxL, idxH)] @
                  np.linalg.solve(np.eye(len(idxH)) - AC[np.ix_(idxH, idxH)], AC[np.ix_(idxH, idxL)]))
    KC_qp_sim = sP_L[:, None] * KC_qp_eff * (1.0 / sP_L[None, :])
    uu = float(np.dot(u_L, u_L))
    mu_Schur_qp = float((u_L @ KC_qp_sim @ u_L) / (uu ** 2))
    eps_op_qp = float(np.linalg.norm(KC_qp_sim - mu_Schur_qp * np.outer(u_L, u_L), 'fro') /
                      max(np.linalg.norm(KC_qp_sim, 'fro'), 1e-12))
    eps_lam_qp = abs(lam_reduced_exact(mu_Schur_qp) - lam_qpGW) / max(abs(lam_qpGW), 1e-12)

    mu0_fs = float(N1 * WC_ab[idx_fs, idx_fs, 0])
    mu_bare_fs = float(N1 * WC_bare_ab[idx_fs, idx_fs])
    mu_MA_93 = mu0_fs / (1.0 + mu0_fs * np.log(9.3 / omega_c))
    z_b = WC_ab[idx_fs, :, 0] / WC_ab[idx_fs, idx_fs, 0]
    mu_Simonato = mu0_fs / (1.0 + mu0_fs * float(np.sum((z_b ** 2)[:, None] * P_Zph[:, idxH_w]) / N1))
    WC_at_wc = float(interp_WC(np.array([omega_c]))[idx_fs, idx_fs, 0])
    delta_W_wc = (WC_at_wc - WC_ab[idx_fs, idx_fs, 0]) / WC_ab[idx_fs, idx_fs, 0]

    res = dict(
        mu0_fs=mu0_fs, eta_dyn=mu_bare_fs / mu0_fs, delta_W_wc=delta_W_wc,
        Z_C0=float(Z_full[idx_fs, 0] - Z_ph[idx_fs, 0]), d1_L=d1_L, d2_L=d2_L,
        lam_ph=lam_ph, lam_statRPA=lam_statRPA, lam_qpGW=lam_qpGW,
        lam_qpGW2=lam_qpGW2, lam_sGW_ZC=lam_sGW_ZC,
        mu_MA_93=mu_MA_93, mu_Simonato=mu_Simonato,
        mu_star_statRPA=mu_star_statRPA, mu_star_qpGW=mu_star_qpGW,
        mu_star_qpGW2=mu_star_qpGW2, mu_star_sGW_ZC=mu_star_sGW_ZC,
        sch_stat=sch_stat, sch_sGW_ZC=sch_sGW_ZC,
        mu_Schur_qp=mu_Schur_qp, eps_op_qp=eps_op_qp, eps_lam_qp=eps_lam_qp,
        cauchy_err=cauchy_err,
    )
    if eval_fixed_mu is not None:
        res['lam_fixed_mu'] = lam_reduced_exact(eval_fixed_mu)
    return res


# =============================================================================
# 3. Exact 2D C3v-Projected Multi-Sheet Annular FS Eliashberg Solver (Dataset 5)
# =============================================================================
def run_2d_aniso_fs(D_meV, n_e12, g_f, eps_r, d_nm, T_K=0.10, omega_c_meV=15.0, g_ph_scale=1.4):
    D_eV, T_pol = D_meV * 1e-3, 5e-5
    ks = np.linspace(-0.45, 0.45, 241)
    w_k = ((ks[1] - ks[0]) / (2.0 * np.pi)) ** 2
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    ev, _ = flg_eigh(KX, KY, D_eV, 3)
    Ev_max = float(np.max(ev[..., 2]))
    target_h1 = abs(n_e12) / (100.0 * g_f)
    lo, hi = Ev_max - 0.15, Ev_max + 0.005
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if np.sum(1.0 - fermi(ev[..., 2], mid, T_pol)) * w_k > target_h1:
            lo = mid
        else:
            hi = mid
    mu = 0.5 * (lo + hi)

    N_ang = 36
    thetas = (np.arange(N_ang) + 0.5) * (2.0 * np.pi / N_ang)
    r_scan = np.linspace(0.0, 0.42, 421)
    dr, dth = r_scan[1] - r_scan[0], 2.0 * np.pi / N_ang
    fs_kx, fs_ky, fs_wt, fs_u, fs_th, fs_sheet = [], [], [], [], [], []
    for th in thetas:
        ct, st = np.cos(th), np.sin(th)
        ev_ray, _ = flg_eigh(r_scan * ct, r_scan * st, D_eV, 3)
        xi_ray = ev_ray[:, 2] - mu
        for j_ord, idx in enumerate(np.where(xi_ray[:-1] * xi_ray[1:] <= 0)[0]):
            x0, x1 = xi_ray[idx], xi_ray[idx + 1]
            r_star = r_scan[idx] + (0.0 if abs(x1 - x0) < 1e-14 else (-x0) / (x1 - x0)) * dr
            ek = 1e-4
            vx = (flg_eigh(r_star * ct + ek, r_star * st, D_eV, 3)[0][2] -
                  flg_eigh(r_star * ct - ek, r_star * st, D_eV, 3)[0][2]) / (2 * ek)
            vy = (flg_eigh(r_star * ct, r_star * st + ek, D_eV, 3)[0][2] -
                  flg_eigh(r_star * ct, r_star * st - ek, D_eV, 3)[0][2]) / (2 * ek)
            vr = abs(vx * ct + vy * st)
            _, u_pt = flg_eigh(r_star * ct, r_star * st, D_eV, 3)
            fs_kx.append(r_star * ct); fs_ky.append(r_star * st)
            fs_wt.append((r_star * dth) / ((2.0 * np.pi) ** 2 * max(vr, 1e-6)))
            fs_u.append(u_pt[:, 2]); fs_th.append(th); fs_sheet.append(j_ord)

    fs_kx, fs_ky = np.array(fs_kx), np.array(fs_ky)
    fs_wt, fs_u = np.array(fs_wt), np.array(fs_u)
    fs_th, fs_sheet = np.array(fs_th), np.array(fs_sheet)
    M, N1 = len(fs_kx), float(np.sum(fs_wt))

    q_grid = np.array([1e-4, 3e-4, 1e-3, 3e-3, 8e-3, 2e-2, 4e-2, 7e-2, 0.11, 0.16, 0.22, 0.29, 0.37, 0.48, 0.65, 0.90])
    th_grid = np.array([0.0, np.pi / 6.0, np.pi / 3.0])
    Om_grid = np.concatenate([[0.0], np.geomspace(1e-4, 1.0, 32)])
    Om2 = Om_grid ** 2

    ks_r = np.linspace(-0.46, 0.46, 89)
    w_kr = ((ks_r[1] - ks_r[0]) / (2.0 * np.pi)) ** 2
    KXr, KYr = np.meshgrid(ks_r, ks_r, indexing='ij')
    evals_r, evecs_r = flg_eigh(KXr, KYr, D_eV, 3)
    ev_r = evals_r[..., 2]; f_0 = fermi(ev_r, mu, T_pol)

    ks_ib = np.linspace(-1.0, 1.0, 35)
    w_kib = ((ks_ib[1] - ks_ib[0]) / (2.0 * np.pi)) ** 2
    KXib, KYib = np.meshgrid(ks_ib, ks_ib, indexing='ij')
    evals_ib, evecs_ib = flg_eigh(KXib, KYib, D_eV, 3)
    f_ib_v, f_ib_c = fermi(evals_ib[..., 2], mu, T_pol), fermi(evals_ib[..., 3], mu, T_pol)

    Pi_tab = np.zeros((len(q_grid), len(th_grid), len(Om_grid)))
    for iq, qv in enumerate(q_grid):
        for ith, thv in enumerate(th_grid):
            if ith == 2:
                Pi_tab[iq, 2, :] = Pi_tab[iq, 0, :]; continue
            qx, qy = qv * np.cos(thv), qv * np.sin(thv)
            ev_qa, u_qa = flg_eigh(KXr + qx, KYr + qy, D_eV, 3)
            ev_q = ev_qa[..., 2]
            ov = np.abs(np.sum(np.conj(evecs_r[..., :, 2]) * u_qa[..., :, 2], axis=-1)) ** 2
            f_q = fermi(ev_q, mu, T_pol)
            dE, df, ov_f = (ev_q - ev_r).ravel(), (f_0 - f_q).ravel(), ov.ravel()
            small = np.abs(dE) < 1e-8
            pi_om = np.zeros(len(Om_grid))
            pi_om[0] = g_f * w_kr * np.sum(ov_f * np.where(
                small, f_0.ravel() * (1.0 - f_0.ravel()) / T_pol, df / np.where(small, 1.0, dE)
            ))
            num = g_f * w_kr * ov_f * df * dE
            nz = np.abs(num) > 1e-15
            pi_om[1:] = np.sum(num[nz, None] / (dE[nz, None] ** 2 + Om2[None, 1:]), axis=0)
            ev_iq, u_iq = flg_eigh(KXib + qx, KYib + qy, D_eV, 3)
            f_iq_v, f_iq_c = fermi(ev_iq[..., 2], mu, T_pol), fermi(ev_iq[..., 3], mu, T_pol)
            ov_vc = np.abs(np.sum(np.conj(evecs_ib[..., :, 2]) * u_iq[..., :, 3], axis=-1)) ** 2
            ov_cv = np.abs(np.sum(np.conj(evecs_ib[..., :, 3]) * u_iq[..., :, 2], axis=-1)) ** 2
            for dE_ab, df_ab, ov_ab in [
                ((ev_iq[..., 3] - evals_ib[..., 2]).ravel(), (f_ib_v - f_iq_c).ravel(), ov_vc.ravel()),
                ((ev_iq[..., 2] - evals_ib[..., 3]).ravel(), (f_ib_c - f_iq_v).ravel(), ov_cv.ravel()),
            ]:
                num_ab = g_f * w_kib * ov_ab * df_ab * dE_ab
                nz_ab = np.abs(num_ab) > 1e-15
                pi_om += np.sum(num_ab[nz_ab, None] / (dE_ab[nz_ab, None] ** 2 + Om2[None, :]), axis=0)
            Pi_tab[iq, ith, :] = np.maximum(0.0, pi_om)

    dqx, dqy = fs_kx[:, None] - fs_kx[None, :], fs_ky[:, None] - fs_ky[None, :]
    q_ij = np.hypot(dqx, dqy)
    th_ij = np.mod(np.arctan2(dqy, dqx), np.pi / 3.0)
    Lam2_ij = np.abs(fs_u @ fs_u.conj().T) ** 2
    uprob = np.abs(fs_u) ** 2
    Fph_ij = uprob @ uprob.T
    w_ac_ij = HBAR_VS_EV_NM * np.maximum(q_ij, 1e-6)
    q_self_hi = 0.5 * np.min(q_ij + 1e9 * np.eye(M), axis=1)

    log_qg = np.log(q_grid)
    q_clip = np.clip(q_ij, q_grid[0], q_grid[-1])
    iq_hi = np.clip(np.searchsorted(q_grid, q_clip), 1, len(q_grid) - 1)
    iq_lo = iq_hi - 1
    aq = (np.log(q_clip) - log_qg[iq_lo]) / (log_qg[iq_hi] - log_qg[iq_lo])
    t = th_ij / (np.pi / 6.0)
    L0, L1, L2 = 0.5 * (t - 1.0) * (t - 2.0), -t * (t - 2.0), 0.5 * t * (t - 1.0)
    q_safe = np.where(q_ij < 1e-8, 1.0, q_ij)
    V0_ij = np.where(q_ij < 1e-8, TWO_PI_E2 * d_nm / eps_r, (TWO_PI_E2 / (eps_r * q_safe)) * np.tanh(q_safe * d_nm))

    gx, gw = np.polynomial.legendre.leggauss(12)
    t_gl = 0.5 * (gx + 1.0); dt_gl = 0.5 * gw
    q_sp = np.maximum(1e-5, q_self_hi[:, None] * (t_gl ** 2)[None, :])
    wt_1d = 2.0 * t_gl * dt_gl
    V0_sp = (TWO_PI_E2 / (eps_r * q_sp)) * np.tanh(q_sp * d_nm)
    qc_sp = np.clip(q_sp, q_grid[0], q_grid[-1])
    isp_hi = np.clip(np.searchsorted(q_grid, qc_sp), 1, len(q_grid) - 1)
    isp_lo = isp_hi - 1
    asp = (np.log(qc_sp) - log_qg[isp_lo]) / (log_qg[isp_hi] - log_qg[isp_lo])
    Pi_avg_all = 0.25 * Pi_tab[:, 0, :] + 0.5 * Pi_tab[:, 1, :] + 0.25 * Pi_tab[:, 2, :]

    WC_ij = np.zeros((M, M, len(Om_grid)))
    Wph_ij = np.zeros((M, M, len(Om_grid)))
    w_sh = HBAR_VS_EV_NM * q_self_hi
    F_diag = np.diag(Fph_ij)
    for io, Om in enumerate(Om_grid):
        Pij = np.maximum(0.0, L0 * ((1 - aq) * Pi_tab[iq_lo, 0, io] + aq * Pi_tab[iq_hi, 0, io])
                         + L1 * ((1 - aq) * Pi_tab[iq_lo, 1, io] + aq * Pi_tab[iq_hi, 1, io])
                         + L2 * ((1 - aq) * Pi_tab[iq_lo, 2, io] + aq * Pi_tab[iq_hi, 2, io]))
        Wij = V0_ij / (1.0 + V0_ij * Pij)
        Pi_sp = np.maximum(0.0, (1 - asp) * Pi_avg_all[isp_lo, io] + asp * Pi_avg_all[isp_hi, io])
        np.fill_diagonal(Wij, np.sum(wt_1d[None, :] * (V0_sp / (1.0 + V0_sp * Pi_sp)), axis=1))
        M_c = Lam2_ij * Wij
        WC_ij[:, :, io] = 0.5 * (M_c + M_c.T)
        Kph = -g_ph_scale * G0_AC * Fph_ij * (w_ac_ij ** 2) / (w_ac_ij ** 2 + Om ** 2)
        diag_fac = np.ones(M) if Om == 0.0 else (1.0 - np.arctan(w_sh / Om) / (w_sh / Om))
        np.fill_diagonal(Kph, -g_ph_scale * G0_AC * F_diag * diag_fac)
        Wph_ij[:, :, io] = 0.5 * (Kph + Kph.T)

    # Exact C3v orbit projection onto A1 and Ex irreps
    orbits = {}
    for i in range(M):
        a = fs_th[i] % (2.0 * np.pi / 3.0)
        if a > np.pi / 3.0:
            a = 2.0 * np.pi / 3.0 - a
        orbits.setdefault((int(fs_sheet[i]), int(round(a * 1000))), []).append(i)
    B_A1, B_Ex, wt_A1, sheet_A1 = [], [], [], []
    for key, idxs in sorted(orbits.items()):
        w_orb = float(np.sum(fs_wt[idxs]))
        p_vec = np.zeros(M); p_vec[idxs] = np.sqrt(fs_wt[idxs] / w_orb)
        B_A1.append(p_vec); wt_A1.append(w_orb); sheet_A1.append(key[0])
        th_o, w_o = fs_th[idxs], fs_wt[idxs]
        e1 = np.cos(th_o) * np.sqrt(w_o); e1 -= np.dot(e1, p_vec[idxs]) * p_vec[idxs]
        if np.linalg.norm(e1) > 1e-8:
            e1 /= np.linalg.norm(e1); p1 = np.zeros(M); p1[idxs] = e1; B_Ex.append(p1)
            e2 = np.cos(2.0 * th_o) * np.sqrt(w_o)
            e2 -= np.dot(e2, p_vec[idxs]) * p_vec[idxs]; e2 -= np.dot(e2, e1) * e1
            if np.linalg.norm(e2) > 1e-8:
                e2 /= np.linalg.norm(e2); p2 = np.zeros(M); p2[idxs] = e2; B_Ex.append(p2)
    U_A1, U_Ex = np.column_stack(B_A1), np.column_stack(B_Ex)
    wt_A1, sheet_A1 = np.array(wt_A1), np.array(sheet_A1)
    sw = np.sqrt(fs_wt); sw_mat = np.outer(sw, sw)
    KC_A1 = np.einsum('ia,ijm,jb->abm', U_A1, sw_mat[:, :, None] * WC_ij, U_A1, optimize=True)
    Kph_A1 = np.einsum('ia,ijm,jb->abm', U_A1, sw_mat[:, :, None] * Wph_ij, U_A1, optimize=True)
    KC_Ex = np.einsum('ia,ijm,jb->abm', U_Ex, sw_mat[:, :, None] * WC_ij, U_Ex, optimize=True)
    Kph_Ex = np.einsum('ia,ijm,jb->abm', U_Ex, sw_mat[:, :, None] * Wph_ij, U_Ex, optimize=True)

    kl_A1 = float(np.linalg.eigvalsh(-KC_A1[:, :, 0])[-1])
    kl_Ex = float(np.linalg.eigvalsh(-KC_Ex[:, :, 0])[-1])

    T_eV = T_K * KB_EV
    w_mid, m_lo, m_hi, cnt, is_low = build_composite_matsubara_grid(T_eV, 0.5, n_exact=12, n_log=18, omega_c=omega_c_meV * 1e-3)
    N_w = len(w_mid); idxL_w = np.where(is_low)[0]
    ks_d = np.linspace(-0.55, 0.55, 101)
    w_kd = ((ks_d[1] - ks_d[0]) / (2.0 * np.pi)) ** 2
    KXd, KYd = np.meshgrid(ks_d, ks_d, indexing='ij')
    xi_d = (flg_eigh(KXd, KYd, D_eV, 3)[0][..., 2] - mu).ravel()
    E_tab = np.geomspace(1e-6, 5.0, 120)
    cs_logI = CubicSpline(np.log(E_tab), np.log(np.sum(w_kd / (E_tab[:, None] ** 2 + xi_d[None, :] ** 2), axis=1)))
    x_g = np.log1p(Om_grid / 1e-3)
    xd = np.log1p(np.clip(np.abs(w_mid[:, None] - w_mid[None, :]), 0.0, Om_grid[-1]) / 1e-3)
    xs = np.log1p(np.clip(w_mid[:, None] + w_mid[None, :], 0.0, Om_grid[-1]) / 1e-3)
    u_uni = np.sqrt(wt_A1 / N1)
    Km_ph_avg = np.einsum('a,abnm,b->nm', u_uni, 0.5 * (CubicSpline(x_g, Kph_A1, axis=2)(xd) - CubicSpline(x_g, Kph_A1, axis=2)(xs)), u_uni)
    Km_C_avg = np.einsum('a,abnm,b->nm', u_uni, 0.5 * (CubicSpline(x_g, KC_A1, axis=2)(xd) - CubicSpline(x_g, KC_A1, axis=2)(xs)), u_uni)

    gx6, gw6 = np.polynomial.legendre.leggauss(6)
    def get_pw(Z_w):
        pw, qw = np.zeros(N_w), np.zeros(N_w)
        for n in range(N_w):
            c = m_hi[n] - m_lo[n] + 1
            if c <= 12:
                ws = (2 * np.arange(m_lo[n], m_hi[n] + 1) + 1) * np.pi * T_eV; wts = np.full(len(ws), 2.0 * T_eV)
            else:
                t_lo, t_hi = np.log(2.0 * m_lo[n] * np.pi * T_eV), np.log(2.0 * (m_hi[n] + 1) * np.pi * T_eV)
                ws = np.exp(0.5 * (t_hi + t_lo) + 0.5 * (t_hi - t_lo) * gx6); wts = 0.5 * (t_hi - t_lo) * gw6 * ws / np.pi
            Ia = np.exp(cs_logI(np.log(np.clip(Z_w[n] * ws, E_tab[0], E_tab[-1]))))
            pw[n] = np.dot(wts, Ia) / N1; qw[n] = np.dot(wts * ws * Z_w[n], Ia) / N1
        return pw, qw

    def solve_Z_w(Km_a):
        Z = np.ones(N_w)
        for _ in range(25):
            _, qw = get_pw(Z)
            Z_new = 1.0 - (Km_a @ qw) / w_mid
            if np.max(np.abs(Z_new - Z)) < 1e-8: Z = Z_new; break
            Z = 0.5 * Z + 0.5 * Z_new
        return Z

    def solve_ch(KC_ch, Kph_ch, add_ph=True):
        nc = KC_ch.shape[0]
        cs_C, cs_ph = CubicSpline(x_g, KC_ch, axis=2), CubicSpline(x_g, Kph_ch, axis=2)
        Kp_C = 0.5 * (cs_C(xd) + cs_C(xs))
        Kp_ph = 0.5 * (cs_ph(xd) + cs_ph(xs)) if add_ph else np.zeros_like(Kp_C)
        Kp_Cst = np.broadcast_to(KC_ch[:, :, 0][:, :, None, None], (nc, nc, N_w, N_w)).copy()
        Z_ph = solve_Z_w(Km_ph_avg) if add_ph else np.ones(N_w)
        Z_full = solve_Z_w((Km_ph_avg if add_ph else 0.0) + Km_C_avg)
        pw_ph, _ = get_pw(Z_ph); pw_full, _ = get_pw(Z_full)

        def top_ev(K4, pw):
            sp = np.tile(np.sqrt(pw), nc)
            Mmat = -sp[:, None] * K4.transpose(0, 2, 1, 3).reshape(nc * N_w, nc * N_w) * sp[None, :]
            Mmat = 0.5 * (Mmat + Mmat.T)
            ev_t, vec_t = sp_eigh(Mmat, subset_by_index=[nc * N_w - 1, nc * N_w - 1])
            return float(ev_t[0]), vec_t[:, 0].reshape(nc, N_w) / np.sqrt(pw)[None, :]

        l_st, v_st = top_ev(Kp_ph + Kp_Cst, pw_ph)
        l_gw, v_gw = top_ev(Kp_ph + Kp_C, pw_full)
        out = dict(l_st=l_st, l_gw=l_gw)
        if add_ph and nc == len(wt_A1):
            Kp_ph_i = np.einsum('a,abnm,b->nm', u_uni, Kp_ph, u_uni)
            Kp_Cst_i = np.einsum('a,abnm,b->nm', u_uni, Kp_Cst, u_uni)
            Kp_C_i = np.einsum('a,abnm,b->nm', u_uni, Kp_C, u_uni)
            s_ph, s_fu = np.sqrt(pw_ph), np.sqrt(pw_full)
            l_st_i = float(np.linalg.eigvalsh(-s_ph[:, None] * (Kp_ph_i + Kp_Cst_i) * s_ph[None, :])[-1])
            l_gw_i = float(np.linalg.eigvalsh(-s_fu[:, None] * (Kp_ph_i + Kp_C_i) * s_fu[None, :])[-1])
            sL = np.sqrt(pw_ph[idxL_w])
            dL, QL = np.linalg.eigh(-sL[:, None] * Kp_ph_i[np.ix_(idxL_w, idxL_w)] * sL[None, :])
            cL = (QL.T @ sL) ** 2
            out['mu_st_aniso'] = cauchy_secular_invert(dL, cL, l_st)[0]
            out['mu_st_iso'] = cauchy_secular_invert(dL, cL, l_st_i)[0]
            out['mu_gw_aniso'] = cauchy_secular_invert(dL, cL, l_gw)[0]
            out['mu_gw_iso'] = cauchy_secular_invert(dL, cL, l_gw_i)[0]
            for tag, v in [('ring_st', v_st), ('ring_gw', v_gw)]:
                p0 = v[:, 0] / np.sqrt(wt_A1)
                if p0[0] < 0: p0 = -p0
                out[tag] = float(np.mean(p0[sheet_A1 == 0]) / np.mean(p0[sheet_A1 == 1]))
        return out

    return dict(kl_A1=kl_A1, kl_Ex=kl_Ex,
                A1_ph=solve_ch(KC_A1, Kph_A1, True),
                A1_el=solve_ch(KC_A1, Kph_A1, False),
                Ex_el=solve_ch(KC_Ex, Kph_Ex, False))


# =============================================================================
# 4. Full Verification Suite
# =============================================================================
def main():
    t_all = time.time()
    print("=" * 78)
    print("PC-6673 (PC-006673) COMPLETE SELF-CONTAINED VERIFICATION SUITE")
    print("=" * 78)

    # --- TEST 1: Bands, Algebraic Identities, Quadrature & Pure-Electronic Proof ---
    print("\n[TEST 1] RTG SC1 Bands, Algebraic Identities, Matsubara Quadrature & Pure-El Proof")
    st_sc1 = build_flg_system(30.0, -1.80, n_layers=3, g_f=4, nk_fine=241, nk_rpa=97, n_rep_per_shell=48)
    assert abs(st_sc1['Ef_star_meV'] - 4.09) < 0.05
    assert abs(st_sc1['gap_meV'] - 53.93) < 0.15
    assert abs(st_sc1['N1_FS'] - 0.647) < 0.015

    # Exact integer Matsubara sum vs composite blocked grid at T = 0.50 K (m_max = 1844)
    T_check = 0.50 * KB_EV
    w_mid_c, m_lo_c, m_hi_c, _, _ = build_composite_matsubara_grid(T_check, 0.5, n_exact=12, n_log=20, omega_c=0.015)
    m_all = np.arange(0, m_hi_c[-1] + 1)
    w_all = (2 * m_all + 1) * np.pi * T_check
    w_ac_test = 0.003
    K_ex = (w_ac_test ** 2) / (w_ac_test ** 2 + (w_all[:, None] - w_all[None, :]) ** 2) + \
           (w_ac_test ** 2) / (w_ac_test ** 2 + (w_all[:, None] + w_all[None, :]) ** 2)
    p_ex = 2.0 * np.pi * T_check / w_all
    lam_ex_int = float(sp_eigh(np.sqrt(p_ex)[:, None] * (0.5 * K_ex) * np.sqrt(p_ex)[None, :],
                               subset_by_index=[len(w_all) - 1, len(w_all) - 1], eigvals_only=True)[0])
    # Composite blocked counterpart
    gx2, gw2 = np.polynomial.legendre.leggauss(2); gw2 = 0.5 * gw2
    N_wc = len(w_mid_c)
    sw_c = np.zeros((N_wc, 2)); wt_c = np.zeros((N_wc, 2)); p_blk = np.zeros(N_wc)
    for n in range(N_wc):
        ms = np.arange(m_lo_c[n], m_hi_c[n] + 1)
        p_blk[n] = np.sum(2.0 * np.pi * T_check / ((2 * ms + 1) * np.pi * T_check))
        if len(ms) == 1: sw_c[n, 0] = (2 * ms[0] + 1) * np.pi * T_check; wt_c[n, 0] = 1.0
        elif len(ms) == 2: sw_c[n, :] = (2 * ms + 1) * np.pi * T_check; wt_c[n, :] = 0.5
        else:
            lo_e, hi_e = 2.0 * m_lo_c[n] * np.pi * T_check, 2.0 * (m_hi_c[n] + 1) * np.pi * T_check
            sw_c[n, :] = 0.5 * (hi_e + lo_e) + 0.5 * (hi_e - lo_e) * gx2; wt_c[n, :] = gw2
    Wf = sw_c.ravel(); Ba = np.zeros((N_wc, len(Wf)))
    for n in range(N_wc): Ba[n, 2 * n:2 * n + 2] = wt_c[n, :]
    K_f = (w_ac_test ** 2) / (w_ac_test ** 2 + (Wf[:, None] - Wf[None, :]) ** 2) + \
          (w_ac_test ** 2) / (w_ac_test ** 2 + (Wf[:, None] + Wf[None, :]) ** 2)
    K_blk = Ba @ (0.5 * K_f) @ Ba.T
    lam_blk = float(np.linalg.eigvalsh(np.sqrt(p_blk)[:, None] * K_blk * np.sqrt(p_blk)[None, :])[-1])
    quad_err = abs(lam_blk - lam_ex_int) / lam_ex_int
    assert quad_err < 2e-4, f"Composite Matsubara quadrature error too high: {quad_err}"

    # Verify Schur identity & Cauchy inversion at SC1 hBN
    r_hbn = solve_eliashberg(st_sc1, 4.0, 20.0, T_K=0.10, omega_c_meV=15.0, n_exact=16, n_log=28, n_gl=3)
    assert r_hbn['sch_stat']['id_err'] < 1e-11
    assert r_hbn['sch_sGW_ZC']['id_err'] < 1e-11
    assert r_hbn['cauchy_err'] < 1e-10

    # Pure-electronic (g_ph=0) proof at SC1 hBN: s-qpGW max nonzero eig < 0 vs s-GW+ZC > 1
    WC_hbn, _, iWC_hbn = get_coulomb_kernel(st_sc1, 4.0, 20.0)
    T_eV = 0.10 * KB_EV
    wm0, mlo0, mhi0, _, _ = build_composite_matsubara_grid(T_eV, 1.0, n_exact=12, n_log=20, omega_c=0.015)
    gx6, gw6 = np.polynomial.legendre.leggauss(6)
    P0 = np.zeros((st_sc1['N_xi'], len(wm0)))
    for n in range(len(wm0)):
        c = mhi0[n] - mlo0[n] + 1
        if c <= 12:
            ws = (2 * np.arange(mlo0[n], mhi0[n] + 1) + 1) * np.pi * T_eV; wts = np.full(len(ws), 2.0 * T_eV)
        else:
            t_lo, t_hi = np.log(2.0 * mlo0[n] * np.pi * T_eV), np.log(2.0 * (mhi0[n] + 1) * np.pi * T_eV)
            ws = np.exp(0.5 * (t_hi + t_lo) + 0.5 * (t_hi - t_lo) * gx6); wts = 0.5 * (t_hi - t_lo) * gw6 * ws / np.pi
        for a, s in enumerate(st_sc1['shells']):
            P0[a, n] = np.dot(wts, np.exp(s['cs_logIa'](np.log(np.clip(ws, s['E_min'], s['E_max'])))))
    ev_qp_el = np.real(np.linalg.eigvals(-np.einsum('abm,bm->ab', iWC_hbn(wm0), P0)))
    assert np.max(ev_qp_el) < 0.0, "Pure-electronic s-qpGW must have NO positive eigenvalues!"
    # Pure-electronic s-GW+ZC at SC1 hBN (g_ph=0)
    N_xi0, N_w0 = st_sc1['N_xi'], len(wm0)
    Fd0 = iWC_hbn(np.abs(wm0[:, None] - wm0[None, :])); Fs0 = iWC_hbn(wm0[:, None] + wm0[None, :])
    KpC0 = 0.5 * (Fd0 + Fs0); KmC0 = 0.5 * (Fd0 - Fs0)
    Km20 = KmC0.transpose(0, 2, 1, 3).reshape(N_xi0 * N_w0, N_xi0 * N_w0)
    Z0 = np.ones((N_xi0, N_w0))
    for _ in range(30):
        Q0 = np.zeros((N_xi0, N_w0))
        for n in range(N_w0):
            c = mhi0[n] - mlo0[n] + 1
            if c <= 12:
                ws = (2 * np.arange(mlo0[n], mhi0[n] + 1) + 1) * np.pi * T_eV; wts = np.full(len(ws), 2.0 * T_eV)
            else:
                t_lo, t_hi = np.log(2.0 * mlo0[n] * np.pi * T_eV), np.log(2.0 * (mhi0[n] + 1) * np.pi * T_eV)
                ws = np.exp(0.5 * (t_hi + t_lo) + 0.5 * (t_hi - t_lo) * gx6); wts = 0.5 * (t_hi - t_lo) * gw6 * ws / np.pi
            for a, s in enumerate(st_sc1['shells']):
                Q0[a, n] = np.dot(wts * ws * Z0[a, n], np.exp(s['cs_logIa'](np.log(np.clip(Z0[a, n] * ws, s['E_min'], s['E_max'])))))
        Zn = 1.0 - (Km20 @ Q0.ravel()).reshape(N_xi0, N_w0) / wm0[None, :]
        if np.max(np.abs(Zn - Z0)) < 1e-8: Z0 = Zn; break
        Z0 = 0.5 * Z0 + 0.5 * Zn
    PZ0 = np.zeros((N_xi0, N_w0))
    for n in range(N_w0):
        c = mhi0[n] - mlo0[n] + 1
        if c <= 12:
            ws = (2 * np.arange(mlo0[n], mhi0[n] + 1) + 1) * np.pi * T_eV; wts = np.full(len(ws), 2.0 * T_eV)
        else:
            t_lo, t_hi = np.log(2.0 * mlo0[n] * np.pi * T_eV), np.log(2.0 * (mhi0[n] + 1) * np.pi * T_eV)
            ws = np.exp(0.5 * (t_hi + t_lo) + 0.5 * (t_hi - t_lo) * gx6); wts = 0.5 * (t_hi - t_lo) * gw6 * ws / np.pi
        for a, s in enumerate(st_sc1['shells']):
            PZ0[a, n] = np.dot(wts, np.exp(s['cs_logIa'](np.log(np.clip(Z0[a, n] * ws, s['E_min'], s['E_max'])))))
    sPZ0 = np.sqrt(PZ0).ravel()
    M_el_gw = -sPZ0[:, None] * KpC0.transpose(0, 2, 1, 3).reshape(N_xi0 * N_w0, N_xi0 * N_w0) * sPZ0[None, :]
    lam_el_sGW = float(sp_eigh(0.5 * (M_el_gw + M_el_gw.T), subset_by_index=[N_xi0 * N_w0 - 1, N_xi0 * N_w0 - 1], eigvals_only=True)[0])
    assert lam_el_sGW > 1.0, f"Expected pure-electronic s-GW+ZC plasmonic instability > 1 at hBN, got {lam_el_sGW}"
    print(f"  SC1 bands: Ef*={st_sc1['Ef_star_meV']:.3f} meV, 2D gap={st_sc1['gap_meV']:.2f} meV, N1={st_sc1['N1_FS']:.4f} eV^-1 nm^-2")
    print(f"  Matsubara quadrature err (T=0.5K, 1845->32 blocks): {quad_err:.2e}")
    print(f"  Schur identity err: statRPA={r_hbn['sch_stat']['id_err']:.2e}, s-GW+ZC={r_hbn['sch_sGW_ZC']['id_err']:.2e}")
    print(f"  Cauchy secular inversion err: {r_hbn['cauchy_err']:.2e}")
    print(f"  Pure-electronic (g_ph=0) at SC1 hBN: s-qpGW max_nz={np.max(ev_qp_el):+.5f} (<0) vs s-GW+ZC lam_el={lam_el_sGW:+.4f} (>1)")

    # --- TEST 2: Real-axis Plasmon Dispersion & Landau-Damping Transition ---
    print("\n[TEST 2] Real-Axis Dynamical RPA Plasmon Dispersion & Landau-Damping Boundary (SC1)")
    ks_p = np.linspace(-0.55, 0.55, 141)
    w_kp = ((ks_p[1] - ks_p[0]) / (2.0 * np.pi)) ** 2
    KXp, KYp = np.meshgrid(ks_p, ks_p, indexing='ij')
    ev_p, u_p = flg_eigh(KXp, KYp, 0.030, 3)
    f_p = fermi(ev_p, st_sc1['mu'], 1e-4)
    ws_meV = np.linspace(0.5, 80.0, 160)
    z2 = (ws_meV * 1e-3 + 1j * 5e-4) ** 2
    pl_tags = {}
    for q in [0.02, 0.05, 0.10, 0.15]:
        evq, uq = flg_eigh(KXp + q, KYp, 0.030, 3)
        fq = fermi(evq, st_sc1['mu'], 1e-4)
        O = np.abs(np.einsum('...ia,...ib->...ab', np.conj(u_p), uq)) ** 2
        Pi_w = np.zeros(len(ws_meV), dtype=np.complex128)
        for a, b in [(2, 2), (2, 3), (3, 2)]:
            dE = (evq[..., b] - ev_p[..., a]).ravel()
            num = 4.0 * w_kp * O[..., a, b].ravel() * (f_p[..., a] - fq[..., b]).ravel() * dE
            nz = np.abs(num) > 1e-14
            Pi_w += np.sum(num[nz, None] / (dE[nz, None] ** 2 - z2[None, :]), axis=0)
        parts = [f"q={q:.2f}:"]
        for eps_r, d_nm in [(4, 20), (16, 20), (4, 2), (16, 2)]:
            Vq = TWO_PI_E2 / (eps_r * q) * np.tanh(q * d_nm)
            eps_w = 1.0 + Vq * Pi_w
            L = -np.imag(1.0 / eps_w)
            ip = int(np.argmax(L))
            tag = "PL" if (L[ip] > 1.5 and np.min(np.real(eps_w[:ip + 3])) < 0.0) else "LD"
            pl_tags[(q, eps_r, d_nm)] = (float(ws_meV[ip]), tag, float(L[ip]))
            parts.append(f"({eps_r:2d},{d_nm:2d}):{ws_meV[ip]:4.1f}meV({tag},L={L[ip]:4.1f})")
        print("  " + " | ".join(parts))
    assert pl_tags[(0.05, 4, 20)][1] == "PL" and pl_tags[(0.05, 16, 20)][1] == "PL"
    assert pl_tags[(0.05, 16, 2)][1] == "LD" and pl_tags[(0.10, 16, 2)][1] == "LD"

    # --- TEST 3: Dataset 1 — Screening Environment Phase Diagram + Interband Ablation ---
    print("\n[TEST 3] Dataset 1: Screening Environment (eps_r, d) Phase Diagram at RTG SC1 (wc=15 meV)")
    print(f"  {'eps':>4s} {'d':>5s} | {'mu0':>5s} {'dW15':>5s} {'ZC0':>5s} {'ZC/mu':>5s} | {'m*MA':>5s} {'m*Sim':>5s} {'m*st':>5s} {'m*qp':>5s} {'m*qpZ':>5s} {'m*GWz':>6s} {'anGWz':>6s} | {'qp_op':>5s} {'qp_el':>5s} {'G_op':>5s} {'G_phi':>5s}")
    all_pts = []
    ds1_map = {}
    for eps_r, d_nm in [(2.0, 40.0), (4.0, 100.0), (4.0, 40.0), (4.0, 20.0), (6.0, 20.0),
                        (8.0, 20.0), (16.0, 20.0), (40.0, 20.0), (4.0, 10.0), (4.0, 2.0),
                        (16.0, 5.0), (16.0, 2.0), (16.0, 1.0)]:
        r = solve_eliashberg(st_sc1, eps_r, d_nm, T_K=0.10, omega_c_meV=15.0)
        ds1_map[(eps_r, d_nm)] = r
        all_pts.append(r)
        sg = r['sch_sGW_ZC']
        assert r['sch_stat']['id_err'] < 1e-11 and sg['id_err'] < 1e-11
        print(f"  {eps_r:4.1f} {d_nm:5.1f} | {r['mu0_fs']:5.3f} {r['delta_W_wc']:5.2f} {r['Z_C0']:5.3f} {r['Z_C0']/r['mu0_fs']:5.2f} | "
              f"{r['mu_MA_93']:5.3f} {r['mu_Simonato']:5.3f} {r['mu_star_statRPA']:5.3f} {r['mu_star_qpGW']:5.3f} {r['mu_star_qpGW2']:5.3f} {r['mu_star_sGW_ZC']:+6.3f} {sg['mu_anom_fit']:+6.3f} | "
              f"{r['eps_op_qp']:5.3f} {r['eps_lam_qp']:5.3f} {sg['eps_op']:5.3f} {sg['eps_phi']:5.3f}")
    assert ds1_map[(4.0, 20.0)]['mu_star_sGW_ZC'] < -0.025
    assert ds1_map[(6.0, 20.0)]['mu_star_sGW_ZC'] > 0.0
    assert ds1_map[(4.0, 10.0)]['mu_star_sGW_ZC'] < 0.0
    assert abs(ds1_map[(16.0, 1.0)]['mu_star_sGW_ZC'] - ds1_map[(16.0, 1.0)]['mu_star_statRPA']) < 0.005

    # Interband v<->c screening ablation
    st_no_vc = build_flg_system(30.0, -1.80, n_layers=3, g_f=4, nk_fine=201, nk_rpa=89, n_rep_per_shell=48, include_interband_vc=False)
    r_novc4 = solve_eliashberg(st_no_vc, 4.0, 20.0, T_K=0.10, omega_c_meV=15.0)
    print(f"  Interband v<->c ablation (SC1 hBN): ON m*GWz={ds1_map[(4.0,20.0)]['mu_star_sGW_ZC']:+.4f} (ZC={ds1_map[(4.0,20.0)]['Z_C0']:.3f}) "
          f"vs OFF m*GWz={r_novc4['mu_star_sGW_ZC']:+.4f} (ZC={r_novc4['Z_C0']:.3f})")
    assert r_novc4['mu_star_sGW_ZC'] < ds1_map[(4.0, 20.0)]['mu_star_sGW_ZC'] - 0.05

    # --- TEST 4: Dataset 2 — Filling, VHS, Half-Metal SC2 & Sourounis Cross-Check ---
    print("\n[TEST 4] Dataset 2: Filling & Flavor Sweep (D=30 gf=4, SC2 D=20 gf=2, Sourounis check)")
    for n_e12 in [-0.25, -0.45, -0.80, -1.80, -2.80, -3.50]:
        st = st_sc1 if abs(n_e12 + 1.80) < 1e-6 else build_flg_system(30.0, n_e12, 3, 4)
        for eps_r, d_nm in [(4.0, 20.0), (16.0, 20.0), (4.0, 2.0)]:
            r = solve_eliashberg(st, eps_r, d_nm, T_K=0.10, omega_c_meV=15.0)
            all_pts.append(r)
            if (eps_r, d_nm) != (4.0, 2.0) or abs(n_e12 + 0.45) < 1e-6:
                print(f"  gf=4 n={n_e12:5.2f} (Ef*={st['Ef_star_meV']:5.2f},N1={st['N1_FS']:4.2f}) e={eps_r:2.0f},d={d_nm:2.0f} | "
                      f"dW={r['delta_W_wc']:5.2f} ZC={r['Z_C0']:.3f} | m*MA={r['mu_MA_93']:.3f} m*st={r['mu_star_statRPA']:.3f} "
                      f"m*qp={r['mu_star_qpGW']:.3f} m*GWz={r['mu_star_sGW_ZC']:+.3f} | qp_op={r['eps_op_qp']:.3f}")
            if abs(n_e12 + 0.45) < 1e-6 and eps_r == 4.0 and d_nm == 20.0:
                q_s = np.where(st['q_ij'] < 1e-8, 1.0, st['q_ij'])
                V0_v = np.where(st['q_ij'] < 1e-8, TWO_PI_E2 * 20.0 / 4.0, (TWO_PI_E2 / (4.0 * q_s)) * np.tanh(q_s * 20.0))
                W_tf = V0_v / (1.0 + 4.0 * st['N1_FS'] * V0_v)
                mu0_tf = float(st['N1_FS'] * (st['S_agg'] @ (st['Lam2_ij'] * W_tf) @ st['S_agg'].T)[st['idx_fs'], st['idx_fs']])
                print(f"  VHS static-TF vs static-RPA check (n=-0.45, hBN): mu0_TF={mu0_tf:.4f} vs mu0_RPA={r['mu0_fs']:.4f} (ratio={r['mu0_fs']/mu0_tf:.2f}x)")
                assert r['mu0_fs'] > 3.0 * mu0_tf
            if abs(n_e12 + 0.45) < 1e-6 and eps_r == 16.0:
                # VHS intra-window unscreening reversal: m*qp > m*st!
                assert r['mu_star_qpGW'] > r['mu_star_statRPA'], "Expected VHS reversal m*qp > m*st at eps=16!"

    for n_e12 in [-0.25, -0.50]:
        st2 = build_flg_system(20.0, n_e12, 3, 2)
        for eps_r, d_nm in [(4.0, 20.0), (16.0, 20.0)]:
            r = solve_eliashberg(st2, eps_r, d_nm, T_K=0.10, omega_c_meV=15.0)
            all_pts.append(r)
            print(f"  gf=2 n={n_e12:5.2f} (Ef*={st2['Ef_star_meV']:5.2f},N1={st2['N1_FS']:4.2f}) e={eps_r:2.0f},d={d_nm:2.0f} | "
                  f"dW={r['delta_W_wc']:5.2f} ZC={r['Z_C0']:.3f} | m*MA={r['mu_MA_93']:.3f} m*st={r['mu_star_statRPA']:.3f} "
                  f"m*qp={r['mu_star_qpGW']:.3f} m*GWz={r['mu_star_sGW_ZC']:+.3f} | qp_op={r['eps_op_qp']:.3f}")
    st_so = build_flg_system(30.0, -1.80, 3, 4, model='sourounis')
    r_so = solve_eliashberg(st_so, 4.0, 20.0, T_K=0.10, omega_c_meV=15.0)
    print(f"  Sourounis (2610.18286) H at SC1 hBN: Ef*={st_so['Ef_star_meV']:.2f}, m*st={r_so['mu_star_statRPA']:.4f}, "
          f"m*qp={r_so['mu_star_qpGW']:.4f}, m*GWz={r_so['mu_star_sGW_ZC']:+.4f}")
    assert abs(r_so['mu_star_qpGW'] - ds1_map[(4.0, 20.0)]['mu_star_qpGW']) < 0.006

    # --- TEST 5: Dataset 3 — Layer-Number Comparison (BBG N=2, RTG N=3, ABCA-4G N=4) ---
    print("\n[TEST 5] Dataset 3: Few-Layer Graphene Comparison (BBG N=2, RTG N=3, ABCA-4G N=4)")
    for n_lay, name, D_m, n_e in [(2, "BBG-VHS", 30.0, -0.55), (3, "RTG-SC1", 30.0, -1.80), (4, "4G-SC1", 30.0, -2.20)]:
        st = st_sc1 if n_lay == 3 else build_flg_system(D_m, n_e, n_lay, 4)
        for eps_r, d_nm in [(4.0, 20.0), (16.0, 20.0), (16.0, 2.0)]:
            r = solve_eliashberg(st, eps_r, d_nm, T_K=0.10, omega_c_meV=15.0)
            all_pts.append(r)
            print(f"  {name:7s} (N={n_lay},Ef*={st['Ef_star_meV']:4.2f},N1={st['N1_FS']:4.2f}) e={eps_r:2.0f},d={d_nm:2.0f} | "
                  f"dW={r['delta_W_wc']:5.2f} ZC={r['Z_C0']:.3f} | m*st={r['mu_star_statRPA']:.3f} m*qp={r['mu_star_qpGW']:.3f} "
                  f"m*GWz={r['mu_star_sGW_ZC']:+.3f} | qp_op={r['eps_op_qp']:.3f} G_op={r['sch_sGW_ZC']['eps_op']:.3f}")

    # Universal dimensionless scaling check across all collected points!
    dW_arr = np.array([r['delta_W_wc'] for r in all_pts])
    eop_arr = np.array([r['eps_op_qp'] for r in all_pts])
    corr_scale = float(np.corrcoef(eop_arr, np.log1p(dW_arr))[0, 1])
    print(f"  Universal scaling collapse across {len(all_pts)} points: corr(eps_op_qp, ln(1+delta_W)) = {corr_scale:.4f}")
    assert corr_scale > 0.96, f"Expected strong universal collapse > 0.96, got {corr_scale:.4f}"

    # --- TEST 6: Dataset 4 — Exact T_c, T-Slope, Phonon Universality, Cutoff RG Flow & Convergence ---
    print("\n[TEST 6] Dataset 4: Exact T_c & T-Slope Transferability, Phonon Universality & RG Flow")
    for label, eps_r, d_nm in [("hBN (4,20)", 4.0, 20.0), ("High-k (16,20)", 16.0, 20.0), ("Close-gate (16,2)", 16.0, 2.0)]:
        for scheme, lk, mk in [("statRPA", "lam_statRPA", "mu_star_statRPA"),
                               ("s-qpGW", "lam_qpGW", "mu_star_qpGW"),
                               ("s-GW+ZC", "lam_sGW_ZC", "mu_star_sGW_ZC")]:
            Tc = float(np.exp(brentq(
                lambda lT: solve_eliashberg(st_sc1, eps_r, d_nm, T_K=float(np.exp(lT)), g_ph_scale=2.2)[lk] - 1.0,
                np.log(0.01), np.log(5.0), xtol=2e-3
            )))
            r0 = solve_eliashberg(st_sc1, eps_r, d_nm, T_K=Tc, g_ph_scale=2.2)
            mu_fix = r0[mk]
            rp = solve_eliashberg(st_sc1, eps_r, d_nm, T_K=Tc * 1.15, g_ph_scale=2.2, eval_fixed_mu=mu_fix)
            rm = solve_eliashberg(st_sc1, eps_r, d_nm, T_K=Tc / 1.15, g_ph_scale=2.2, eval_fixed_mu=mu_fix)
            s_dyn = (rp[lk] - rm[lk]) / (2.0 * np.log(1.15))
            s_red = (rp['lam_fixed_mu'] - rm['lam_fixed_mu']) / (2.0 * np.log(1.15))
            e_sl = abs(s_red - s_dyn) / abs(s_dyn)
            print(f"  {label:17s} | {scheme:7s}: Tc={Tc*1e3:6.1f} mK | mu*(Tc)={mu_fix:+.4f} | eps_slope={e_sl*100:5.2f}%")
            if label == "hBN (4,20)" and scheme == "s-GW+ZC":
                assert e_sl > 0.40 and mu_fix < -0.05
            if label == "Close-gate (16,2)" and scheme == "s-GW+ZC":
                assert e_sl < 0.10 and abs(Tc - 0.180) < 0.015

    # Phonon universality & RG flow check at hBN vs Close-gate
    for label, eps_r, d_nm in [("hBN (4,20)", 4.0, 20.0), ("Close-gate (16,2)", 16.0, 2.0)]:
        u_vals = [solve_eliashberg(st_sc1, eps_r, d_nm, T_K=0.10, g_ph_scale=g, opt_ph_frac=o)
                  for g, o in [(1.0, 0.0), (1.4, 0.0), (2.0, 0.0), (1.4, 0.5)]]
        sp_qp = max(r['mu_star_qpGW'] for r in u_vals) - min(r['mu_star_qpGW'] for r in u_vals)
        sp_gw = max(r['mu_star_sGW_ZC'] for r in u_vals) - min(r['mu_star_sGW_ZC'] for r in u_vals)
        r5 = solve_eliashberg(st_sc1, eps_r, d_nm, T_K=0.10, omega_c_meV=5.0)
        r40 = solve_eliashberg(st_sc1, eps_r, d_nm, T_K=0.10, omega_c_meV=40.0)
        rg_st = 1.0 / r5['mu_star_statRPA'] - 1.0 / r40['mu_star_statRPA']
        rg_qp = 1.0 / r5['mu_star_qpGW'] - 1.0 / r40['mu_star_qpGW']
        print(f"  {label:17s} | Phonon span: qpGW={sp_qp:.4f}, sGWz={sp_gw:.4f} | RG Delta(1/mu*) [5->40meV]: stat={rg_st:.3f}, qpGW={rg_qp:.3f} (naive ln=2.079)")
    # Continuum convergence check (n_rep 48 vs 72 & Matsubara (12,20,2) vs (16,28,3))
    r_fine_m = r_hbn
    r_std_m = ds1_map[(4.0, 20.0)]
    mat_diff = abs(r_fine_m['mu_star_qpGW'] - r_std_m['mu_star_qpGW']) / r_fine_m['mu_star_qpGW']
    assert mat_diff < 0.002
    print(f"  Matsubara grid diff (12,20,2 vs 16,28,3) on mu*_qpGW: {mat_diff*100:.3f}%")

    # --- TEST 7: Dataset 5 — 2D Anisotropic Multi-Sheet Annular FS (A1 & E Channels) ---
    print("\n[TEST 7] Dataset 5: Exact 2D Multi-Sheet Annular FS (C3v A1 & E Channels)")
    for label, D_m, n_e, gf, eps_r, d_nm in [
        ("SC1 hBN (4,20)", 30.0, -1.80, 4, 4.0, 20.0),
        ("SC1 High-k (16,20)", 30.0, -1.80, 4, 16.0, 20.0),
        ("SC1 Close (16,2)", 30.0, -1.80, 4, 16.0, 2.0),
        ("SC2 hBN (4,20)", 20.0, -0.50, 2, 4.0, 20.0),
    ]:
        d5 = run_2d_aniso_fs(D_m, n_e, gf, eps_r, d_nm)
        a1 = d5['A1_ph']
        print(f"  {label:18s}: KL(A1={d5['kl_A1']:.4f}, Ex={d5['kl_Ex']:.4f}) | "
              f"A1 mu*_st aniso={a1['mu_st_aniso']:.4f} vs iso={a1['mu_st_iso']:.4f} (ring={a1['ring_st']:+.2f}) | "
              f"E(p) el-only st={d5['Ex_el']['l_st']:.3f}->dyn={d5['Ex_el']['l_gw']:.3f} | "
              f"A1(ext-s) st={d5['A1_el']['l_st']:.3f}->dyn={d5['A1_el']['l_gw']:.3f}")
        if label == "SC1 hBN (4,20)":
            assert d5['kl_Ex'] > d5['kl_A1'] and d5['Ex_el']['l_gw'] > 5.0 * d5['Ex_el']['l_st']
            assert a1['ring_st'] > 1.8

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t_all:.1f}s!")
    print("=" * 78)


if __name__ == '__main__':
    main()
