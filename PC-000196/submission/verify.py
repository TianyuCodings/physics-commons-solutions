#!/usr/bin/env python3
"""
PC-000196 (Origin of collective flow signals in small hadronic collisions)
Complete, self-contained, zero-network verification script reproducing EVERY
analytical, numerical, and statistical result in SOLUTION.md and CHANGES.md.

Dependencies: Python 3 stdlib, numpy, scipy ONLY.
Expected runtime: ~20-40 seconds on multi-core (~90-120s single-core).

Sections:
  1. Conformal kinetic-theory theorems (W_2, W_3, Delta W_32) & independent
     refined 2+1D boost-invariant relativistic Boltzmann RTA solver benchmarked
     with exact relative deviations against ASW/AGW Padé fits (arXiv:2411.19708,
     2411.19709, 2611.05239).
  2. Non-conformal finite-T_c freeze-out decoupling S_n(Lambda_fo) in 2+1D
     Boltzmann kinetic theory: universal factorization, Gaussian vs Woods-Saxon
     profile check, self-consistent 0-5% O+O hadronic viscosity-jump scan
     (eta_rat = 2x, 3x, 5x, 10x, inf), and eta/s sensitivity [0.12, 0.20].
  3. Exact TVD-limited 2+1D conservative relativistic hydrodynamics using
     Eq. (16) of HotQCD (Bazavov et al., PRD 90, 094503 (2014), arXiv:1407.6387)
     AS PUBLISHED (verified against Table I), run BOTH:
       (a) continuously to tau = 3 R WITHOUT freeze-out (directly matching the
           setup of Ambruş-Schlichting-Werthmann arXiv:2411.19709 Sec. III,
           Figs. 9-11 and reproducing Fig. 10a's ideal-hydro centrality trend),
       (b) WITH isothermal T_c freeze-out at e_fo = e(T_c) = 0.3486 GeV/fm^3,
           explicitly decomposing W_n^{EoS+fo} = W_n^{EoS,cont} + W_n^{EoS x fo}.
  4. Monte Carlo Glauber O+O geometric eccentricity shift (sigma_NN = 42 vs 68 mb).
  5. Multi-experiment O+O extraction of (W_2, W_3, dW_32) with full data
     provenance (ALICE HEPData ins2967353, ATLAS HEPData ins2967110, CMS
     HEPData ins3062822, STAR arXiv:2510.19645 Fig. 2 vector PDF), full 4x4
     correlated covariance for 0-30% W_2{4} (1.8-3.2 sigma) and W_2{2}
     (3.2-4.5 sigma), and reconciled model-dependent additive energy-flow
     budget contrasting continuous-EoS vs freeze-out-coupled EoS terms and
     diagnosing the Delta W_32 tension.
  6. Audited identified-hadron parametric model tests:
       (a) ALICE O+O K0s, Lambda, phi v2(pT) (arXiv:2610.36237 Fig. 2 vector
           PDF stream; no HEPData posted as of Dec 2026) with exact ROOT
           marker-clipping bound (0 <= stat <= 0.00146) swept across the full
           allowed interval [0, 0.00146], strictly narrowing the rejection to
           the fitted Cooper-Frye blast-wave + power-law fragmentation form
           (Hydro-Frag) vs equal-dof quark coalescence + fragmentation
           (Coal+Frag); plus model-independent measured intermediate-pT
           <v2(phi)/v2(K0s)> and <v2(phi)/v2(Lambda)> ratios (no ad-hoc
           hadronic ratio bound assumed);
       (b) ALICE Nature Commun. 2026 (arXiv:2411.09323) audit using EXACT
           official HEPData ins2848254 Tables 1-10 (all 57+57 points with exact
           published stat & sys uncertainties, zero placeholder constants).
  7. Unified two-parameter (ghat, Lambda_fo) collision-condition phase map
     across 15 experimental systems + strict self-verification assertions.
"""

import os
# Prevent OpenBLAS/OMP thread oversubscription on high-core hosts & worker pools
for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import interp1d
from scipy.optimize import minimize, root
from scipy.special import ive, kve
from scipy.stats import chi2 as chi2_dist, norm

# ==============================================================================
# SHARED PHYSICAL CONSTANTS & EXACT PUBLISHED HotQCD Eq. (16) (arXiv:1407.6387)
# ==============================================================================
HBARC = 0.19732698
TC_GEV = 0.154
P_ID = 95.0 * np.pi**2 / 180.0
CT_H, T0_H = 3.8706, 0.9761
AN_H, BN_H, DN_H = -8.7704, 3.9200, 0.3419
AD_H, BD_H, DD_H = -1.2600, 0.8425, -0.0475
A_EFF = 42.25 * np.pi**2 / 30.0  # ASW 2411.19708 Eq. (5)
ETA_S_CAN = 0.16                 # Canonical QGP eta/s ~ 2/(4 pi)


def hotqcd_eq16_thermo(T):
    """
    Exact published Eq. (16) of HotQCD (Bazavov et al., arXiv:1407.6387, c_n=c_d=0)
    with exact analytical thermodynamic derivatives (s = dP/dT, e = T*s - P, cs2 = dP/de).
    No extra HRG term is added; Eq. (16) already matches HRG down to T = 100 MeV.
    """
    t = np.asarray(T, dtype=np.float64) / TC_GEV
    th = np.tanh(CT_H * (t - T0_H))
    sech2 = 1.0 - th**2
    sw = 0.5 * (1.0 + th)
    dsw = 0.5 * CT_H * sech2
    d2sw = -CT_H**2 * th * sech2

    num = P_ID + AN_H / t + BN_H / t**2 + DN_H / t**4
    dnum = -AN_H / t**2 - 2.0 * BN_H / t**3 - 4.0 * DN_H / t**5
    d2num = 2.0 * AN_H / t**3 + 6.0 * BN_H / t**4 + 20.0 * DN_H / t**6

    den = 1.0 + AD_H / t + BD_H / t**2 + DD_H / t**4
    dden = -AD_H / t**2 - 2.0 * BD_H / t**3 - 4.0 * DD_H / t**5
    d2den = 2.0 * AD_H / t**3 + 6.0 * BD_H / t**4 + 20.0 * DD_H / t**6

    R = num / den
    dR = (dnum * den - num * dden) / (den**2)
    d2R = ((d2num * den - num * d2den) * den - 2.0 * (dnum * den - num * dden) * dden) / (den**3)

    f = sw * R
    df = dsw * R + sw * dR
    d2f = d2sw * R + 2.0 * dsw * dR + sw * d2R

    sT3 = 4.0 * f + t * df
    eT4 = 3.0 * f + t * df
    cs2 = sT3 / (12.0 * f + 8.0 * t * df + (t**2) * d2f)
    P = f * (np.asarray(T, dtype=np.float64)**4) / (HBARC**3)
    e = eT4 * (np.asarray(T, dtype=np.float64)**4) / (HBARC**3)
    return f, eT4, sT3, P, e, cs2


P155_T4, E155_T4, S155_T3, P_TC, E_TC, CS2_TC = [float(x) for x in hotqcd_eq16_thermo(0.155)]
P300_T4, _, _, _, _, CS2_300 = [float(x) for x in hotqcd_eq16_thermo(0.300)]

_T_GRID = np.linspace(0.075, 1.50, 5000)
_, _, _, _P_G, _E_G, _CS2_G = hotqcd_eq16_thermo(_T_GRID)
_E_GRID = np.concatenate([[0.0], _E_G])
_P_GRID = np.concatenate([[0.0], _P_G])
_CS2_GRID = np.concatenate([[_P_G[0] / _E_G[0]], _CS2_G])
CS2_MIN_VAL = float(_CS2_G.min())
T_CS2_MIN = float(_T_GRID[np.argmin(_CS2_G)])


# Published conformal RTA kinetic theory & MIS hydrodynamic Padé fits
# from Ambruş-Schlichting-Werthmann (2411.19708, 2411.19709) & Ambruş-Giacalone-Werthmann (2611.05239)
def k2_KT_pade(g):  return (0.201 * g + 0.129 * g**2) / (1.0 + 0.892 * g + 0.235 * g**2)
def k3_KT_pade(g):  return (0.0441 * g + 0.0964 * g**2) / (1.0 + 0.833 * g + 0.149 * g**2)
def k2_hyd_pade(g): return (-0.0896 + 0.271 * g) / (1.0 + 0.496 * g)
def k3_hyd_pade(g): return (0.464 - 0.330 * g + 0.0955 * g**2) / (1.0 + 0.249 * g + 0.147 * g**2)
def fw_KT_pade(g):  return (1.0 + 0.129 * g + 0.00782 * g**2) / (1.0 + 0.341 * g + 0.0111 * g**2 + 0.00477 * g**(22.0 / 9.0))


def W_conf(g, kfn):
    dg = 1e-4 * g
    dlnk = (np.log(kfn(g + dg)) - np.log(kfn(g - dg))) / (np.log(g + dg) - np.log(g - dg))
    dlnf = (np.log(fw_KT_pade(g + dg)) - np.log(fw_KT_pade(g - dg))) / (np.log(g + dg) - np.log(g - dg))
    return dlnk / (1.0 + 0.25 * dlnf)


def solve_ghat_and_Lam(dET_fin, R_fm, eta_s=ETA_S_CAN):
    """Solve self-consistent work-loss fixed point for (ghat, Lambda_fo) using exact HotQCD E_TC."""
    R_GeV = R_fm / HBARC
    def f(g):
        gv = max(g[0], 1e-4)
        rhs = (1.0 / (5.0 * eta_s)) * ((R_GeV / (np.pi * A_EFF)) * (dET_fin / fw_KT_pade(gv)))**0.25
        return [gv - rhs]
    g_sol = float(root(f, [2.0]).x[0])
    dET_0 = dET_fin / fw_KT_pade(g_sol)
    Lam = dET_0 / (np.pi * E_TC * (R_fm**3))
    return g_sol, float(Lam), float(dET_0)


# ==============================================================================
# INDEPENDENT 2+1D BOOST-INVARIANT RELATIVISTIC BOLTZMANN RTA SOLVER
# ==============================================================================
def solve_boltzmann_2d_both(ghat, Nr=32, Rmax=9.0, Na=32, Nz=12, tmax=4.8, tau0=0.03,
                            Lambda_fo=np.inf, had_visc_ratio=np.inf, profile='gaussian'):
    """Conservative upwind finite-volume 2+1D linearized boost-invariant RTA Boltzmann solver (joint n=2,3)."""
    Na_h = Na // 2
    q = Na // 4
    dr = Rmax / Nr; r = (np.arange(Nr) + 0.5) * dr; r_edges = np.arange(Nr + 1) * dr
    da = 2.0 * np.pi / Na
    alpha_edges = np.arange(Na_h + 1) * da
    alpha = (np.arange(Na_h) + 0.5) * da
    ca_ex = (np.sin(alpha_edges[1:]) - np.sin(alpha_edges[:-1])) / da
    sa_ex = -(np.cos(alpha_edges[1:]) - np.cos(alpha_edges[:-1])) / da
    xi = np.linspace(0.0, 1.0, Nz + 1); z_edges = xi**2; dz = np.diff(z_edges)
    vz = 0.5 * (z_edges[:-1] + z_edges[1:]); vp = np.sqrt(np.maximum(0.0, 1.0 - vz**2))

    ca = ca_ex[None, :, None]; sa = sa_ex[None, :, None]
    vp3 = vp[None, None, :]; dz3 = dz[None, None, :]
    w_ang = 2.0 * da * dz3
    vp_ca = vp3 * ca; vp_sa = vp3 * sa
    W_even = np.ascontiguousarray(np.stack([
        np.broadcast_to(2.0 * w_ang, (1, Na_h, Nz)).ravel(),
        (2.0 * w_ang * vp_ca).ravel(),
        (2.0 * w_ang * vp_ca * vp_ca).ravel(),
        (2.0 * w_ang * vp_sa * vp_sa).ravel(),
    ], axis=1))
    W_odd = np.ascontiguousarray(np.stack([
        (2.0 * w_ang * vp_sa).ravel(),
        (2.0 * w_ang * vp_ca * vp_sa).ravel(),
    ], axis=1))
    w0_flat = W_even[:, 0]
    z_decay = 1.0 + vz[None, None, :]**2
    inv_dz3 = 1.0 / dz3

    cell_w = 2.0 * np.pi * r * dr
    if profile == 'gaussian':
        prof = np.exp(-r**2)
    else:
        raw = 1.0 / (1.0 + np.exp((r - 1.25) / 0.22))
        r_rms_raw = np.sqrt(np.sum(cell_w * r**2 * raw) / np.sum(cell_w * raw))
        raw = 1.0 / (1.0 + np.exp((r * r_rms_raw - 1.25) / 0.22))
        prof = raw * (np.pi / np.sum(cell_w * raw))
    e0_r = prof / tau0
    de2_r = -(r**2) * e0_r; de3_r = -(r**3) * e0_r
    eps2_init = (-0.5 * np.sum(cell_w * (r**2) * de2_r)) / np.sum(cell_w * (r**2) * e0_r)
    eps3_init = (-0.5 * np.sum(cell_w * (r**3) * de3_r)) / np.sum(cell_w * (r**3) * e0_r)

    F0  = np.zeros((Nr, Na_h, Nz), dtype=np.float64)
    dF2 = np.zeros((Nr, Na_h, Nz), dtype=np.complex128)
    dF3 = np.zeros((Nr, Na_h, Nz), dtype=np.complex128)
    F0[:, :, 0]  = e0_r[:, None]  / (2.0 * np.pi * 2.0 * dz[0])
    dF2[:, :, 0] = de2_r[:, None] / (2.0 * np.pi * 2.0 * dz[0])
    dF3[:, :, 0] = de3_r[:, None] / (2.0 * np.pi * 2.0 * dz[0])

    inv_r = 1.0 / r[:, None, None]
    inv_r_da = inv_r / da
    inv_cell_area = 1.0 / (0.5 * (r_edges[1:, None, None]**2 - r_edges[:-1, None, None]**2))
    r_edg_vp_ca = r_edges[:, None, None] * vp_ca
    fz_edge = (z_edges * (1.0 - z_edges**2))[None, None, 1:Nz]
    va_edge_int = -vp3 * np.sin(alpha_edges[1:Na_h])[None, :, None]
    e_fo = 0.0 if np.isinf(Lambda_fo) else 1.0 / Lambda_fo
    had_floor = 0.0 if np.isinf(had_visc_ratio) else 1.0 / had_visc_ratio
    vp_sa_inv_r = vp_sa * inv_r
    c_2i = (-2j) * vp_sa_inv_r
    c_3i = (-3j) * vp_sa_inv_r

    Fp_r = np.zeros((Nr + 4, Na_h, Nz), dtype=np.float64)
    Fp_c = np.zeros((Nr + 4, Na_h, Nz), dtype=np.complex128)
    Fa_r = np.empty((Nr, Na_h + 3, Nz), dtype=np.float64)
    Fa_c = np.empty((Nr, Na_h + 3, Nz), dtype=np.complex128)
    flx_r_r = np.empty((Nr + 1, Na_h, Nz), dtype=np.float64)
    flx_r_c = np.empty((Nr + 1, Na_h, Nz), dtype=np.complex128)
    flx_a_r = np.zeros((Nr, Na_h + 1, Nz), dtype=np.float64)
    flx_a_c = np.zeros((Nr, Na_h + 1, Nz), dtype=np.complex128)
    fz_r = np.zeros((Nr, Na_h, Nz + 1), dtype=np.float64)
    fz_c = np.zeros((Nr, Na_h, Nz + 1), dtype=np.complex128)

    def rhs_tr_real(inv_tau, F_arr):
        Fp_r[0] = F_arr[1, ::-1, :]; Fp_r[1] = F_arr[0, ::-1, :]
        Fp_r[2:Nr+2] = F_arr; Fp_r[Nr+2:] = 0.0
        dL = Fp_r[1:Nr+3] - Fp_r[0:Nr+2]; dR = Fp_r[2:Nr+4] - Fp_r[1:Nr+3]
        slope = np.where(dL * dR > 0.0, 2.0 * dL * dR / (dL + dR + 1e-30), 0.0)
        flx_r_r[:, :q, :] = Fp_r[1:Nr+2, :q, :] + 0.5 * slope[:-1, :q, :]
        flx_r_r[:, q:, :] = Fp_r[2:Nr+3, q:, :] - 0.5 * slope[1:, q:, :]
        flx_r_r[:] *= r_edg_vp_ca
        out = (flx_r_r[:-1] - flx_r_r[1:]) * inv_cell_area

        Fa_r[:, 1:Na_h+1] = F_arr; Fa_r[:, 0] = F_arr[:, 0]; Fa_r[:, Na_h+1] = F_arr[:, Na_h-1]
        dLa = Fa_r[:, 2:Na_h+1] - Fa_r[:, 1:Na_h]; dRa = Fa_r[:, 3:Na_h+2] - Fa_r[:, 2:Na_h+1]
        sl = np.where(dLa * dRa > 0.0, 2.0 * dLa * dRa / (dLa + dRa + 1e-30), 0.0)
        flx_a_r[:, 1:Na_h] = va_edge_int * (F_arr[:, 1:Na_h] - 0.5 * sl)
        out += (flx_a_r[:, :-1] - flx_a_r[:, 1:]) * inv_r_da

        fz_r[:, :, 1:Nz] = fz_edge * F_arr[:, :, 1:Nz]
        out += (fz_r[:, :, 1:] - fz_r[:, :, :-1]) * (inv_tau * inv_dz3) - (z_decay * inv_tau) * F_arr
        return out

    def rhs_tr_pert(inv_tau, F_arr, p_sign, c_ni):
        Fp_c[0] = p_sign * np.conj(F_arr[1, ::-1, :]); Fp_c[1] = p_sign * np.conj(F_arr[0, ::-1, :])
        Fp_c[2:Nr+2] = F_arr; Fp_c[Nr+2:] = 0.0
        flx_r_c[:, :q, :] = Fp_c[1:Nr+2, :q, :] + 0.25 * (Fp_c[2:Nr+3, :q, :] - Fp_c[0:Nr+1, :q, :])
        flx_r_c[:, q:, :] = Fp_c[2:Nr+3, q:, :] - 0.25 * (Fp_c[3:Nr+4, q:, :] - Fp_c[1:Nr+2, q:, :])
        flx_r_c[:] *= r_edg_vp_ca
        out = (flx_r_c[:-1] - flx_r_c[1:]) * inv_cell_area

        Fa_c[:, 1:Na_h+1] = F_arr; Fa_c[:, Na_h+1] = np.conj(F_arr[:, Na_h-1])
        flx_a_c[:, 1:Na_h] = va_edge_int * (F_arr[:, 1:Na_h] - 0.25 * (Fa_c[:, 3:Na_h+2] - Fa_c[:, 1:Na_h]))
        out += (flx_a_c[:, :-1] - flx_a_c[:, 1:]) * inv_r_da + c_ni * F_arr

        fz_c[:, :, 1:Nz] = fz_edge * F_arr[:, :, 1:Nz]
        out += (fz_c[:, :, 1:] - fz_c[:, :, :-1]) * (inv_tau * inv_dz3) - (z_decay * inv_tau) * F_arr
        return out

    def rhs_full(tau, F0_cur, dF2_cur, dF3_cur):
        inv_tau = 1.0 / tau
        tr0 = rhs_tr_real(inv_tau, F0_cur)
        tr2 = rhs_tr_pert(inv_tau, dF2_cur, 1.0, c_2i)
        tr3 = rhs_tr_pert(inv_tau, dF3_cur, -1.0, c_3i)
        if ghat == 0.0:
            return tr0, tr2, tr3
        T0 = F0_cur.reshape(Nr, -1) @ W_even
        T00, T0r, Trr, Tpp = T0[:, 0], T0[:, 1], T0[:, 2], T0[:, 3]
        A = T00 + Trr; B = T0r
        vr = np.clip(np.where(A > 1e-30, 2.0 * B / (A + np.sqrt(np.maximum(0.0, A*A - 4.0*B*B)) + 1e-30), 0.0), -0.995, 0.995)
        eps = np.maximum(1e-30, T00 - T0r * vr); gam = 1.0 / np.sqrt(1.0 - vr*vr)
        u_dot_v = gam[:, None, None] * (1.0 - vr[:, None, None] * vp_ca)
        inv_uv = 1.0 / u_dot_v
        F0_eq = (eps[:, None, None] / (4.0 * np.pi)) * (inv_uv**4)
        if e_fo > 0.0:
            arg = np.clip((eps - e_fo) / (0.30 * e_fo), -30.0, 30.0); th = np.tanh(arg)
            sw = had_floor + (1.0 - had_floor) * 0.5 * (1.0 + th)
            dsw = (1.0 - had_floor) * 0.5 * (1.0 - th**2) / (0.30 * e_fo)
        else:
            sw = 1.0; dsw = 0.0
        inv_tauR = ghat * (eps**0.25) * sw
        rate_uv = inv_tauR[:, None, None] * u_dot_v
        dF_diff0 = F0_cur - F0_eq
        tr0 -= rate_uv * dF_diff0
        denom_r = eps + (gam**2) * (Trr + vr**2 * T00 - 2.0 * vr * T0r)
        fac_dinv = ghat * (0.25 * (eps**(-0.75)) * sw + (eps**0.25) * dsw)
        inv_eps = 1.0 / (eps + 1e-30)
        gam3_v = (gam**3)[:, None, None] * (vr[:, None, None] - vp_ca)
        gam_s = gam[:, None, None] * vp_sa
        for tr_cur, dF_cur in ((tr2, dF2_cur), (tr3, dF3_cur)):
            dTe = dF_cur.real.reshape(Nr, -1) @ W_even
            dTo = dF_cur.imag.reshape(Nr, -1) @ W_odd
            dT00, dT0r, dTrr = dTe[:, 0], dTe[:, 1], dTe[:, 2]
            dT0p_im, dTrp_im = dTo[:, 0], dTo[:, 1]
            dvr = np.where(denom_r > 1e-30, ((1.0 + vr**2) * dT0r - vr * (dT00 + dTrr)) / (denom_r + 1e-30), 0.0)
            dvp_im = np.where(eps + Tpp > 1e-30, (dT0p_im - vr * dTrp_im) / (eps + Tpp + 1e-30), 0.0)
            deps = dT00 - vr * dT0r - T0r * dvr
            du_dot_v = gam3_v * dvr[:, None, None] - (1j * dvp_im)[:, None, None] * gam_s
            dF_eq = F0_eq * ((deps * inv_eps)[:, None, None] - 4.0 * du_dot_v * inv_uv)
            d_inv_tauR = fac_dinv * deps
            tr_cur -= rate_uv * (dF_cur - dF_eq) + (d_inv_tauR[:, None, None] * u_dot_v + inv_tauR[:, None, None] * du_dot_v) * dF_diff0
        return tr0, tr2, tr3

    dt_geom = min(0.32 * dr, 0.32 * r[0] * da, 0.045)
    tau = tau0
    while tau < tmax - 1e-12:
        T00_0 = float(F0[0].ravel() @ w0_flat)
        rate_max = ghat * (max(T00_0, 1e-12)**0.25)
        dt = min(dt_geom, 0.12 * tau if tau < 0.3 else 0.35 * tau, 0.85 / (rate_max + 1e-6), tmax - tau)
        k1_0, k1_2, k1_3 = rhs_full(tau, F0, dF2, dF3)
        k2_0, k2_2, k2_3 = rhs_full(tau + 0.5*dt, F0 + 0.5*dt*k1_0, dF2 + 0.5*dt*k1_2, dF3 + 0.5*dt*k1_3)
        F0 += dt * k2_0; dF2 += dt * k2_2; dF3 += dt * k2_3; tau += dt
    E_perp_r = 2.0 * np.sum(w_ang * vp3 * F0, axis=(1, 2))
    f_work = (tau * np.sum(cell_w * E_perp_r)) / np.pi
    vnE_den = np.sum(2.0 * np.pi * r[:, None, None] * dr * (2.0 * w_ang) * vp3 * F0)
    k2 = (np.sum(np.pi * r[:, None, None] * dr * (2.0 * w_ang) * vp3 * np.real(dF2 * np.exp(-2j * alpha)[None, :, None])) / vnE_den) / eps2_init
    k3 = (np.sum(np.pi * r[:, None, None] * dr * (2.0 * w_ang) * vp3 * np.real(dF3 * np.exp(-3j * alpha)[None, :, None])) / vnE_den) / eps3_init
    return float(f_work), float(k2), float(k3)


def _boltz_worker(args):
    ghat, Lam, rat, prof = args
    return solve_boltzmann_2d_both(ghat, Lambda_fo=Lam, had_visc_ratio=rat, profile=prof)


# ==============================================================================
# TVD-LIMITED 2+1D CONSERVATIVE RELATIVISTIC HYDRODYNAMICS (EXACT HotQCD Eq. 16)
# ==============================================================================
def _eos_qcd(e_phys):
    e_hi = _E_GRID[-1]
    P = np.where(e_phys <= e_hi, np.interp(e_phys, _E_GRID, _P_GRID), _P_GRID[-1] + (e_phys - e_hi) / 3.0)
    cs2 = np.where(e_phys <= e_hi, np.interp(e_phys, _E_GRID, _CS2_GRID), 1.0 / 3.0)
    return P, cs2


def _minmod(a, b):
    return np.where(a * b > 0.0, np.sign(a) * np.minimum(np.abs(a), np.abs(b)), 0.0)


def _minmod_c(a, b):
    return _minmod(a.real, b.real) + 1j * _minmod(a.imag, b.imag)


def solve_cons_hydro_tvd(Lam, n_harm=2, use_qcd=False, e_fo=None, tmax=3.0, Nr=100, Rmax=9.0, tau0=0.05):
    """
    TVD-limited conservative 2+1D boost-invariant linearized relativistic Euler solver.
    - e_fo=None: continuous evolution to fixed tau = tmax (matching arXiv:2411.19709 Sec. III),
                 returning (kappa_CF, kappa_epsp) where kappa_epsp uses exact ASW T^{ij}.
    - e_fo=E_TC: isothermal freeze-out at e(T_c) = 0.3486 GeV/fm^3, returning (kappa_fo, nan).
    """
    e_scale = Lam * E_TC
    dr = Rmax / Nr; r = (np.arange(Nr) + 0.5) * dr; r_edges = np.arange(Nr + 1) * dr
    cell_area = 0.5 * (r_edges[1:]**2 - r_edges[:-1]**2); cell_w = 2.0 * np.pi * r * dr
    e0 = e_scale * np.exp(-r**2) / tau0; de0 = -(r**n_harm) * e0
    eps_n_init = (-0.5 * np.sum(cell_w * (r**n_harm) * de0)) / np.sum(cell_w * (r**n_harm) * e0)
    U0 = tau0 * e0.copy(); Ur = np.zeros(Nr)
    dU0 = (tau0 * de0).astype(np.complex128); dUr = np.zeros(Nr, dtype=np.complex128); dUp = np.zeros(Nr, dtype=np.complex128)
    p_e = (-1.0)**n_harm; p_v = -p_e
    a = np.linspace(0, 2.0 * np.pi, 24, endpoint=False); ca, sa = np.cos(a)[None, :, None], np.sin(a)[None, :, None]
    zx, zw = np.polynomial.legendre.leggauss(8); vz = 0.5 * (zx + 1.0); dz = 0.5 * zw; vp = np.sqrt(1.0 - vz**2)[None, None, :]
    w_ang = 2.0 * (2.0 * np.pi / 24.0) * dz[None, None, :]; en_a = np.exp(-1j * n_harm * a)[None, :, None]

    def invert_bg(U0_c, Ur_c, tau_c):
        T00 = np.maximum(U0_c / tau_c, 1e-12); T0r = Ur_c / tau_c
        if not use_qcd:
            x = np.clip(T0r / (T00 + 1e-30), -0.9999, 0.9999)
            vr = np.clip(3.0 * x / (2.0 + np.sqrt(np.maximum(0.0, 4.0 - 3.0 * x**2))), -0.995, 0.995)
            e = np.maximum(1e-12, T00 - T0r * vr)
            return e, e / 3.0, np.full_like(e, 1.0 / 3.0), vr
        e = np.maximum(1e-12, T00)
        for _ in range(8):
            P, cs2 = _eos_qcd(e)
            vr = np.clip(T0r / (T00 + P + 1e-30), -0.995, 0.995)
            e = np.maximum(1e-12, T00 - T0r * vr)
        P, cs2 = _eos_qcd(e)
        return e, P, cs2, np.clip(T0r / (T00 + P + 1e-30), -0.995, 0.995)

    def invert_pert(dU0_c, dUr_c, dUp_c, tau_c, e, P, cs2, vr):
        w = e + P; gam2 = 1.0 / (1.0 - vr**2)
        dT00, dT0r, dT0p = dU0_c / tau_c, dUr_c / tau_c, dUp_c / tau_c
        dvr = ((1.0 + cs2 * vr**2) * dT0r - (1.0 + cs2) * vr * dT00) / (w * gam2 * (1.0 - cs2 * vr**2) + 1e-30)
        de = dT00 - vr * dT0r - w * gam2 * vr * dvr
        return de, cs2 * de, dvr, dT0p / (w * gam2 + 1e-30)

    def rflux_r(F_a, U_a, pU, pF):
        Ue = np.concatenate([[pU * U_a[1], pU * U_a[0]], U_a, [U_a[-1], U_a[-1]]])
        Fe = np.concatenate([[pF * F_a[1], pF * F_a[0]], F_a, [F_a[-1], F_a[-1]]])
        sU = _minmod(Ue[1:Nr+3] - Ue[0:Nr+2], Ue[2:Nr+4] - Ue[1:Nr+3])
        sF = _minmod(Fe[1:Nr+3] - Fe[0:Nr+2], Fe[2:Nr+4] - Fe[1:Nr+3])
        return 0.5 * (Fe[1:Nr+2] + 0.5 * sF[:-1] + Fe[2:Nr+3] - 0.5 * sF[1:]) - 0.5 * ((Ue[2:Nr+3] - 0.5 * sU[1:]) - (Ue[1:Nr+2] + 0.5 * sU[:-1]))

    def rflux_c(F_a, U_a, pU, pF):
        Ue = np.concatenate([[pU * U_a[1], pU * U_a[0]], U_a, [U_a[-1], U_a[-1]]])
        Fe = np.concatenate([[pF * F_a[1], pF * F_a[0]], F_a, [F_a[-1], F_a[-1]]])
        sU = _minmod_c(Ue[1:Nr+3] - Ue[0:Nr+2], Ue[2:Nr+4] - Ue[1:Nr+3])
        sF = _minmod_c(Fe[1:Nr+3] - Fe[0:Nr+2], Fe[2:Nr+4] - Fe[1:Nr+3])
        return 0.5 * (Fe[1:Nr+2] + 0.5 * sF[:-1] + Fe[2:Nr+3] - 0.5 * sF[1:]) - 0.5 * ((Ue[2:Nr+3] - 0.5 * sU[1:]) - (Ue[1:Nr+2] + 0.5 * sU[:-1]))

    def rhs(tau_c, U0_c, Ur_c, dU0_c, dUr_c, dUp_c):
        e, P, cs2, vr = invert_bg(U0_c, Ur_c, tau_c)
        de, dP, dvr, dvp = invert_pert(dU0_c, dUr_c, dUp_c, tau_c, e, P, cs2, vr)
        f0 = rflux_r(Ur_c, U0_c, +1.0, -1.0); fr = rflux_r(Ur_c * vr + tau_c * P, Ur_c, -1.0, +1.0)
        dU0_dt = -(r_edges[1:] * f0[1:] - r_edges[:-1] * f0[:-1]) / cell_area - P
        dUr_dt = -(r_edges[1:] * fr[1:] - r_edges[:-1] * fr[:-1]) / cell_area + tau_c * P / r
        fd0 = rflux_c(dUr_c, dU0_c, p_e, p_v)
        fdr = rflux_c(dUr_c * vr + Ur_c * dvr + tau_c * dP, dUr_c, p_v, p_e)
        fdp = rflux_c(vr * dUp_c, dUp_c, p_v, p_e)
        ddU0_dt = -(r_edges[1:] * fd0[1:] - r_edges[:-1] * fd0[:-1]) / cell_area - (1j * n_harm / r) * dUp_c - dP
        ddUr_dt = -(r_edges[1:] * fdr[1:] - r_edges[:-1] * fdr[:-1]) / cell_area - (1j * n_harm / r) * Ur_c * dvp + tau_c * dP / r
        ddUp_dt = -(r_edges[1:] * fdp[1:] - r_edges[:-1] * fdp[:-1]) / cell_area - (vr / r) * dUp_c - (1j * n_harm / r) * tau_c * dP
        return dU0_dt, dUr_dt, ddU0_dt, ddUr_dt, ddUp_dt

    def add_cf(idx, tau_c, e_n, P_n, cs2_n, vr_n, dU0_c, dUr_c, dUp_c):
        de_n, _, dvr_n, dvp_n = invert_pert(dU0_c, dUr_c, dUp_c, tau_c, e_n, P_n, cs2_n, vr_n)
        gam = 1.0 / np.sqrt(1.0 - vr_n[idx]**2)
        uv = gam[:, None, None] * (1.0 - vr_n[idx, None, None] * vp * ca)
        duv = (gam**3)[:, None, None] * (vr_n[idx, None, None] - vp * ca) * dvr_n[idx, None, None] - gam[:, None, None] * vp * sa * dvp_n[idx, None, None]
        F0 = e_n[idx, None, None] / (4.0 * np.pi * uv**4)
        dF = F0 * (de_n[idx, None, None] / (e_n[idx, None, None] + 1e-30) - 4.0 * duv / uv)
        num = np.sum(np.pi * tau_c * r[idx, None, None] * dr * w_ang * vp * np.real(dF * en_a))
        den = np.sum(2.0 * np.pi * tau_c * r[idx, None, None] * dr * w_ang * vp * F0)
        return num, den

    tau = tau0; dt = 0.25 * dr
    frozen = (e0 < e_fo) if e_fo is not None else np.zeros(Nr, dtype=bool)
    fo_num = 0.0
    fo_den = np.sum(2.0 * np.pi * r[frozen] * dr * tau0 * e0[frozen] * (np.pi / 4.0)) if (e_fo is not None and np.any(frozen)) else 0.0

    while tau < tmax - 1e-12:
        dt_s = min(dt, tmax - tau)
        k1 = rhs(tau, U0, Ur, dU0, dUr, dUp)
        k2 = rhs(tau + 0.5*dt_s, U0+0.5*dt_s*k1[0], Ur+0.5*dt_s*k1[1], dU0+0.5*dt_s*k1[2], dUr+0.5*dt_s*k1[3], dUp+0.5*dt_s*k1[4])
        U0 += dt_s*k2[0]; Ur += dt_s*k2[1]; dU0 += dt_s*k2[2]; dUr += dt_s*k2[3]; dUp += dt_s*k2[4]; tau += dt_s
        if e_fo is not None:
            e_n, P_n, cs2_n, vr_n = invert_bg(U0, Ur, tau)
            jf = (~frozen) & (e_n <= e_fo)
            if np.any(jf):
                dn, dd = add_cf(np.where(jf)[0], tau, e_n, P_n, cs2_n, vr_n, dU0, dUr, dUp)
                fo_num += dn; fo_den += dd; frozen[jf] = True

    e, P, cs2, vr = invert_bg(U0, Ur, tau)
    if e_fo is not None:
        if np.any(~frozen):
            dn, dd = add_cf(np.where(~frozen)[0], tau, e, P, cs2, vr, dU0, dUr, dUp)
            fo_num += dn; fo_den += dd
        return float((fo_num / (fo_den + 1e-30)) / eps_n_init), float('nan')

    dn, dd = add_cf(np.arange(Nr), tau, e, P, cs2, vr, dU0, dUr, dUp)
    k_cf = float((dn / (dd + 1e-30)) / eps_n_init)
    k_epsp = float('nan')
    if n_harm == 2:
        de, dP, dvr, dvp = invert_pert(dU0, dUr, dUp, tau, e, P, cs2, vr)
        w = e + P; gam2 = 1.0 / (1.0 - vr**2)
        Trr0 = w * gam2 * vr**2 + P; Tpp0 = P
        dTrr = (de + dP) * gam2 * vr**2 + 2.0 * w * (gam2**2) * vr * dvr + dP
        dTpp = dP; dTrp = w * gam2 * vr * dvp
        phi = np.linspace(0, 2.0 * np.pi, 64, endpoint=False); e2ip = np.exp(2j * phi)[None, :]
        dTxx_m_Tyy = ((np.real(dTrr[:, None] * e2ip) - np.real(dTpp[:, None] * e2ip)) * np.cos(2.0 * phi)[None, :]
                      - 2.0 * np.real(dTrp[:, None] * e2ip) * np.sin(2.0 * phi)[None, :])
        k_epsp = float((np.sum(cell_w[:, None] * dTxx_m_Tyy) / len(phi)) / np.sum(cell_w * (Trr0 + Tpp0)) / eps_n_init)
    return k_cf, k_epsp


def _hydro_worker(args):
    Lam, n_harm, use_qcd, e_fo, tmax = args
    return solve_cons_hydro_tvd(Lam, n_harm=n_harm, use_qcd=use_qcd, e_fo=e_fo, tmax=tmax)


# ==============================================================================
# SECTION 6 IDENTIFIED-HADRON DATA & PROVENANCE (100% AUDITED)
# ==============================================================================
# (A) ALICE O+O 5.36 TeV K0s, Lambda, phi v2(pT):
#   Source: arXiv:2610.36237 (Oct 2026; no HEPData record posted as of Dec 2026).
#   Extraction method: Direct parsing of the decompressed ROOT vector PDF stream
#   of Figures/fig2oo_v2_sqm_preliminary_v1_centestimtor.pdf (midrapidity N_trk
#   centrality estimator; y-axis scale dy = 974.176 pt/v2, x-axis scale dx_L =
#   32.6991 pt/(GeV/c), dx_R = 33.1962 pt/(GeV/c)).
#   - All 54 (pT, v2, sigma_sys) values are read directly from the exact ROOT
#     shaded-box centers and half-heights to 0.00001 precision.
#   - All 32 visible statistical error bars (all 18 phi points, 8 Lambda points,
#     6 K0s points) are read directly from the vertical stroke endpoints.
#   - For the 22 low-pT K0s and Lambda points where ROOT clips statistical bars
#     smaller than the marker radius, the exact clipping threshold read from all
#     visible K0s/Lambda bar inner endpoints is R_CLIP_OO = 0.00146 (1.422 pt).
#     Those 22 entries are stored as np.nan and swept rigorously across the full
#     mathematically allowed interval 0 <= sigma_stat <= 0.00146.
R_CLIP_OO = 0.00146

DATA_OO_0_10 = {
    'K0s': np.array([
        [0.6760, 0.04876, np.nan,  0.00184], [0.9940, 0.08284, np.nan,  0.00070],
        [1.3960, 0.11015, np.nan,  0.00168], [1.7820, 0.12775, np.nan,  0.00202],
        [2.2490, 0.13408, np.nan,  0.00163], [2.7050, 0.13142, np.nan,  0.00245],
        [3.3870, 0.11773, 0.00167, 0.00279], [4.3970, 0.08920, 0.00358, 0.00558],
        [6.1000, 0.06606, 0.00546, 0.00452],
    ]),
    'Lambda': np.array([
        [0.6910, 0.02642, 0.00155, 0.00086], [1.0160, 0.05272, np.nan,  0.00121],
        [1.3970, 0.08755, np.nan,  0.00283], [1.7790, 0.11767, np.nan,  0.00223],
        [2.2520, 0.14634, np.nan,  0.00266], [2.7050, 0.16638, np.nan,  0.00480],
        [3.3630, 0.17763, 0.00186, 0.00499], [4.3750, 0.16176, 0.00443, 0.00656],
        [5.9420, 0.12186, 0.00869, 0.01138],
    ]),
    'phi': np.array([
        [0.6920, 0.03694, 0.00701, 0.00401], [0.9970, 0.06035, 0.00385, 0.00353],
        [1.3790, 0.09117, 0.00516, 0.00608], [1.7800, 0.10018, 0.00718, 0.00463],
        [2.2580, 0.12808, 0.00529, 0.00565], [2.7160, 0.11873, 0.00678, 0.00450],
        [3.4160, 0.13056, 0.00820, 0.00621], [4.4070, 0.10266, 0.01228, 0.00680],
        [6.0390, 0.05323, 0.01790, 0.00500],
    ]),
}
DATA_OO_10_40 = {
    'K0s': np.array([
        [0.6760, 0.05575, np.nan,  0.00211], [0.9940, 0.09368, np.nan,  0.00080],
        [1.3960, 0.12376, np.nan,  0.00189], [1.7820, 0.13857, np.nan,  0.00220],
        [2.2490, 0.14545, np.nan,  0.00179], [2.7050, 0.14143, np.nan,  0.00264],
        [3.3870, 0.13181, 0.00167, 0.00313], [4.3970, 0.09115, 0.00354, 0.00571],
        [6.1000, 0.07796, 0.00548, 0.00534],
    ]),
    'Lambda': np.array([
        [0.6910, 0.03240, np.nan,  0.00101], [1.0160, 0.06416, np.nan,  0.00136],
        [1.3970, 0.10187, np.nan,  0.00318], [1.7790, 0.13676, np.nan,  0.00230],
        [2.2520, 0.16731, np.nan,  0.00267], [2.7050, 0.18803, 0.00149, 0.00517],
        [3.3630, 0.19057, 0.00197, 0.00509], [4.3750, 0.18100, 0.00461, 0.00716],
        [5.9420, 0.13861, 0.01015, 0.01288],
    ]),
    'phi': np.array([
        [0.6920, 0.03828, 0.00590, 0.00406], [0.9970, 0.06426, 0.00299, 0.00347],
        [1.3790, 0.09822, 0.00419, 0.00620], [1.7800, 0.11673, 0.00495, 0.00479],
        [2.2580, 0.15684, 0.00480, 0.00605], [2.7160, 0.15100, 0.00599, 0.00466],
        [3.4160, 0.14024, 0.00630, 0.00583], [4.4070, 0.10205, 0.01089, 0.00620],
        [6.0390, 0.07346, 0.01849, 0.00647],
    ]),
}

# (B) ALICE p-Pb 5.02 TeV HM & pp 13 TeV HM identified-hadron v2(pT):
#   Source: arXiv:2411.09323 (Nature Communications 17, 2585 (2026)),
#           OFFICIAL HEPData record ins2848254 (https://www.hepdata.net/record/ins2848254),
#           Tables 1-5 (p-Pb HM, 57 pts) and Tables 6-10 (pp HM, 57 pts).
#   Columns: [mean_pT (GeV/c), v2, stat_err, sys_err] verbatim from HEPData JSON.
DATA_2411_HEPDATA = {
    'p-Pb HM': {
        # HEPData ins2848254 Table 1: p-Pb 5.02 TeV HM pi+- (16 pts)
        'pi': np.array([
            [0.333800,0.0261353,0.0001366,0.0005285],[0.508629,0.0482634,0.0001171,0.0009324],
            [0.692610,0.0664035,0.0002950,0.0012412],[0.894614,0.0832801,0.0001833,0.0015748],
            [1.121315,0.0980239,0.0004729,0.0018331],[1.370059,0.1127020,0.0004953,0.0021141],
            [1.616541,0.1232370,0.0007148,0.0023546],[1.864934,0.1317940,0.0005205,0.0026056],
            [2.116298,0.1380660,0.0008252,0.0027459],[2.366737,0.1392130,0.0012842,0.0029116],
            [2.717385,0.1388220,0.0013643,0.0028494],[3.218369,0.1317940,0.0015446,0.0034226],
            [3.719466,0.1226410,0.0022696,0.0036967],[4.395040,0.1071240,0.0022001,0.0040658],
            [5.430132,0.0750753,0.0034230,0.0026941],[6.823559,0.0549082,0.0061416,0.0023851],
        ]),
        # HEPData ins2848254 Table 2: p-Pb 5.02 TeV HM K+- (13 pts)
        'K': np.array([
            [0.333800,0.0101719,0.0008374,0.0002253],[0.508629,0.0303585,0.0008388,0.0009790],
            [0.692610,0.0491430,0.0006143,0.0012759],[0.894614,0.0675419,0.0006734,0.0016005],
            [1.121315,0.0860931,0.0009310,0.0016748],[1.370059,0.1049540,0.0006511,0.0022211],
            [1.616541,0.1169570,0.0012128,0.0025189],[1.864934,0.1280130,0.0010351,0.0029339],
            [2.216529,0.1358950,0.0023690,0.0027969],[2.717385,0.1381040,0.0023237,0.0033415],
            [3.378507,0.1320340,0.0035151,0.0032570],[4.655677,0.1073030,0.0041188,0.0024983],
            [7.333510,0.0512157,0.0087271,0.0011342],
        ]),
        # HEPData ins2848254 Table 3: p-Pb 5.02 TeV HM p+pbar (12 pts)
        'p': np.array([
            [0.508556,0.0182452,0.0005541,0.0003018],[0.700607,0.0317472,0.0005222,0.0005457],
            [0.899540,0.0478320,0.0007072,0.0010046],[1.120704,0.0654695,0.0009347,0.0011224],
            [1.364282,0.0832023,0.0008978,0.0015945],[1.619361,0.1029360,0.0008470,0.0020378],
            [1.868657,0.1240640,0.0015130,0.0026709],[2.220943,0.1440430,0.0015347,0.0038047],
            [2.719932,0.1615200,0.0020601,0.0044005],[3.379326,0.1684780,0.0039566,0.0052574],
            [4.516476,0.1552610,0.0042094,0.0033562],[6.693923,0.1437560,0.0084426,0.0029031],
        ]),
        # HEPData ins2848254 Table 4: p-Pb 5.02 TeV HM K0s (8 pts)
        'K0s': np.array([
            [0.772905,0.0527227,0.0006811,0.0010401],[1.231990,0.0961532,0.0010905,0.0025025],
            [1.724142,0.1217650,0.0011830,0.0033473],[2.219226,0.1323270,0.0016448,0.0035330],
            [2.720206,0.1369780,0.0035674,0.0043143],[3.392960,0.1298640,0.0049236,0.0051197],
            [4.672181,0.1007260,0.0066816,0.0054375],[7.146204,0.0372808,0.0276401,0.0012486],
        ]),
        # HEPData ins2848254 Table 5: p-Pb 5.02 TeV HM Lambda+Lambdabar (8 pts)
        'Lambda': np.array([
            [0.819303,0.0338373,0.0015593,0.0020415],[1.254648,0.0645645,0.0018645,0.0046676],
            [1.735950,0.1058020,0.0011827,0.0053135],[2.228036,0.1424520,0.0035833,0.0083926],
            [2.723115,0.1630930,0.0039882,0.0083270],[3.390756,0.1844540,0.0065907,0.0131242],
            [4.608705,0.1656950,0.0079037,0.0119251],[6.955640,0.1180240,0.0558065,0.0072869],
        ]),
    },
    'pp HM': {
        # HEPData ins2848254 Table 6: pp 13 TeV HM pi+- (16 pts)
        'pi': np.array([
            [0.296520,0.0289192,0.0002863,0.0005823],[0.493190,0.0399700,0.0002123,0.0006377],
            [0.688436,0.0490518,0.0002689,0.0007740],[0.889656,0.0583852,0.0003809,0.0009290],
            [1.115813,0.0668598,0.0004416,0.0013070],[1.365978,0.0760602,0.0005527,0.0014287],
            [1.616842,0.0833484,0.0010142,0.0015203],[1.867573,0.0913749,0.0009612,0.0017424],
            [2.118020,0.0946470,0.0008298,0.0023976],[2.367498,0.0969333,0.0013124,0.0026774],
            [2.720662,0.0973319,0.0009418,0.0031238],[3.223068,0.0974465,0.0015460,0.0034625],
            [3.725601,0.0883390,0.0016689,0.0034731],[4.414790,0.0773644,0.0020622,0.0037919],
            [5.427146,0.0569125,0.0029592,0.0030382],[7.195441,0.0436132,0.0045589,0.0012207],
        ]),
        # HEPData ins2848254 Table 7: pp 13 TeV HM K+- (13 pts)
        'K': np.array([
            [0.331147,0.0103694,0.0005016,0.0001769],[0.509925,0.0203596,0.0005551,0.0003173],
            [0.693326,0.0326426,0.0004529,0.0003751],[0.895733,0.0434854,0.0007805,0.0005621],
            [1.121943,0.0547434,0.0006633,0.0007868],[1.370349,0.0667981,0.0010917,0.0013764],
            [1.617501,0.0774221,0.0010651,0.0014998],[1.866197,0.0828249,0.0012482,0.0014593],
            [2.220695,0.0896168,0.0015313,0.0012225],[2.720956,0.0941385,0.0012679,0.0013896],
            [3.380343,0.0943866,0.0020111,0.0014777],[4.594780,0.0784997,0.0029671,0.0013204],
            [7.376135,0.0575868,0.0118580,0.0009686],
        ]),
        # HEPData ins2848254 Table 8: pp 13 TeV HM p+pbar (13 pts)
        'p': np.array([
            [0.362131,0.0081379,0.0036813,0.0033576],[0.508011,0.0155146,0.0008317,0.0003015],
            [0.700248,0.0234325,0.0006689,0.0004756],[0.900173,0.0347090,0.0006391,0.0005194],
            [1.120096,0.0410240,0.0009387,0.0007365],[1.365818,0.0525978,0.0009163,0.0013199],
            [1.619843,0.0664538,0.0008191,0.0017243],[1.869211,0.0730763,0.0016427,0.0017079],
            [2.224990,0.0875487,0.0018109,0.0019210],[2.724213,0.1047500,0.0021759,0.0030423],
            [3.395036,0.1218690,0.0020142,0.0047116],[4.530668,0.1229780,0.0029321,0.0032444],
            [6.644165,0.0792338,0.0182768,0.0020903],
        ]),
        # HEPData ins2848254 Table 9: pp 13 TeV HM K0s (7 pts)
        'K0s': np.array([
            [0.772905,0.0367346,0.0009597,0.0013777],[1.233375,0.0600187,0.0007598,0.0022768],
            [1.726412,0.0757150,0.0008911,0.0031432],[2.391436,0.0875666,0.0015088,0.0039886],
            [3.403669,0.0971192,0.0037901,0.0051275],[4.704775,0.0648682,0.0045437,0.0038812],
            [7.220594,0.0302330,0.0147990,0.0015011],
        ]),
        # HEPData ins2848254 Table 10: pp 13 TeV HM Lambda+Lambdabar (8 pts)
        'Lambda': np.array([
            [0.812644,0.0160975,0.0012058,0.0008849],[1.254587,0.0375602,0.0008991,0.0020951],
            [1.738124,0.0596194,0.0012426,0.0028517],[2.231172,0.0831737,0.0011793,0.0050416],
            [2.726324,0.1021710,0.0029438,0.0061268],[3.403958,0.1244490,0.0039378,0.0092889],
            [4.650657,0.1194450,0.0036430,0.0077682],[7.039103,0.0295756,0.0130212,0.0017477],
        ]),
    },
}

MASS_ALL = {'pi': 0.1396, 'K': 0.4937, 'K0s': 0.4976, 'p': 0.9383, 'phi': 1.0195, 'Lambda': 1.1157}
NQ_ALL   = {'pi': 2, 'K': 2, 'K0s': 2, 'p': 3, 'phi': 2, 'Lambda': 3}
GL_X, GL_W = np.polynomial.legendre.leggauss(6)
R_N = 0.5 * (GL_X + 1.0); R_W = 0.5 * GL_W * R_N
PHI_N = np.linspace(0, np.pi, 10, endpoint=False) + np.pi / 20.0; C2P = np.cos(2.0 * PHI_N)
B_HF  = [(0.08, 0.22), (0.3, 1.4), (0.01, 0.25), (0.0, 0.25), (-8, 6), (2, 10), (0.0, 0.15), (0.0, 0.5)]
B_HF2 = B_HF + [(-1.1, 1.1), (-1.1, 1.1)]
B_C   = [(0.02, 0.25), (0.2, 2.5), (0.5, 2.5), (0.0, 2.5), (-8, 4), (1.0, 10.0), (0.0, 0.20), (0.0, 0.6)]


def _prep_hf_batch(sp_pts):
    pt_list, m_list, data_idx, ref_idx, sp_idx = [], [], [], [], []
    off = 0
    for si, (sp, pts) in enumerate(sp_pts):
        n = len(pts); m = MASS_ALL[sp]
        pt_list.append(pts); pt_list.append(np.array([0.5]))
        m_list.append(np.full(n + 1, m))
        data_idx.append(np.arange(off, off + n))
        ref_idx.append(np.full(n, off + n))
        sp_idx.append(np.full(n, si))
        off += n + 1
    pt_all = np.concatenate(pt_list); m_all = np.concatenate(m_list)
    mT_all = np.sqrt(pt_all**2 + m_all**2)
    d_idx = np.concatenate(data_idx); r_idx = np.concatenate(ref_idx); s_idx = np.concatenate(sp_idx)
    return pt_all[:, None, None], mT_all[:, None, None], d_idx, r_idx, s_idx, pt_all[d_idx], len(sp_pts)


def pred_hf_batched(p, batch, allow_sp=False):
    pt3, mT3, d_idx, r_idx, s_idx, pts_data, n_sp = batch
    if not allow_sp:
        Tfo, rho0, rho2, s2, logA, nH, v2f0, v2f_sl = p
        A_arr = np.full(len(d_idx), np.exp(logA))
    else:
        Tfo, rho0, rho2, s2, logA, nH, v2f0, v2f_sl, rL, rP = p
        A_arr = np.array([np.exp(logA), np.exp(logA + rL), np.exp(logA + rP)])[s_idx]
    rho = (rho0 + rho2 * C2P[None, None, :]) * R_N[None, :, None]
    a = pt3 * np.sinh(rho) / Tfo
    b = mT3 * np.cosh(rho) / Tfo
    wt = R_W[None, :, None] * (1.0 + 2.0 * s2 * C2P[None, None, :]) * mT3 * np.exp(np.clip(a - b, -500, 100)) * kve(1, b)
    den = np.sum(wt * ive(0, a), axis=(1, 2))
    num = np.sum(wt * C2P[None, None, :] * ive(2, a), axis=(1, 2))
    v2_all = num / (den + 1e-300)
    st = den[d_idx] / (den[r_idx] + 1e-300)
    sh = A_arr * ((1.0 + pts_data / 1.5)**(-nH))
    f = st / (st + sh)
    return f * v2_all[d_idx] + (1.0 - f) * v2f0 * np.exp(-v2f_sl * pts_data)


def pred_coal(p, sp_pts):
    a_q, k_q0, pow_q, d_q, logA, nH, v2f0, v2f_sl = p; out = []
    for sp, pts in sp_pts:
        m = MASS_ALL[sp]; nq = NQ_ALL[sp]
        ket = (np.sqrt(pts**2 + m**2) - m) / nq; x = ket / k_q0
        vq = a_q * (x**pow_q) / (1.0 + x**(pow_q + d_q))
        v2c = (2.0 * vq) / (1.0 + 2.0 * vq**2) if nq == 2 else (3.0 * vq + 3.0 * vq**3) / (1.0 + 6.0 * vq**2)
        fc = 1.0 / (1.0 + np.exp(logA) * ((pts / (nq * 1.5))**nH))
        out.append(fc * v2c + (1.0 - fc) * v2f0 * np.exp(-v2f_sl * pts))
    return np.concatenate(out)


def _fit_oo_worker(args):
    lbl, fill_lbl, fill_val = args
    ds = DATA_OO_0_10 if lbl == 'O+O 0-10%' else DATA_OO_10_40
    sp_pts = [(s, ds[s][:, 0]) for s in ['K0s', 'Lambda', 'phi']]
    batch = _prep_hf_batch(sp_pts)
    y  = np.concatenate([ds[s][:, 1] for s in ['K0s', 'Lambda', 'phi']])
    st = np.concatenate([np.where(np.isnan(ds[s][:, 2]), fill_val, ds[s][:, 2]) for s in ['K0s', 'Lambda', 'phi']])
    sy = np.concatenate([ds[s][:, 3] for s in ['K0s', 'Lambda', 'phi']])
    res = {}
    prev_hf, prev_c = None, None
    for cf_lbl, cf in [('uncorr', 0.0), ('corr(0.70)', 0.70)]:
        cov = np.diag(st**2 + sy**2)
        if cf > 0.0:
            for b in range(9):
                idxs = [b, b + 9, b + 18]; sc = cf * min(sy[i] for i in idxs)
                for i in idxs:
                    for j in idxs:
                        if i != j: cov[i, j] += sc**2
        ci = np.linalg.inv(cov)
        chi2 = lambda pr: float((y - pr) @ ci @ (y - pr))
        starts_hf = [[0.14, 0.80, 0.06, 0.04, 0.5, 5.5, 0.06, 0.05], [0.11, 1.0, 0.05, 0.06, 1.5, 5.5, 0.04, 0.02]] if cf == 0.0 else [list(prev_hf)]
        rhf = min((minimize(lambda p: chi2(pred_hf_batched(p, batch, False)), i0, method='L-BFGS-B', bounds=B_HF, options={'maxiter': 200}) for i0 in starts_hf), key=lambda r: r.fun)
        prev_hf = rhf.x
        rhf2 = minimize(lambda p: chi2(pred_hf_batched(p, batch, True)), list(rhf.x) + [-0.8, 0.8], method='L-BFGS-B', bounds=B_HF2, options={'maxiter': 200})
        starts_c = [[0.10, 0.70, 1.1, 0.4, -1.5, 4.0, 0.10, 0.15], [0.12, 0.90, 1.0, 0.2, -2.0, 3.5, 0.08, 0.10]] if cf == 0.0 else [list(prev_c)]
        rc  = min((minimize(lambda p: chi2(pred_coal(p, sp_pts)), i0, method='L-BFGS-B', bounds=B_C, options={'maxiter': 250}) for i0 in starts_c), key=lambda r: r.fun)
        prev_c = rc.x
        zhf  = float(norm.isf(max(chi2_dist.sf(rhf.fun, 19), 1e-300)))
        zhf2 = float(norm.isf(max(chi2_dist.sf(rhf2.fun, 17), 1e-300)))
        pc   = float(chi2_dist.sf(rc.fun, 19))
        res[cf_lbl] = (float(rhf.fun), zhf, float(rhf2.fun), zhf2, float(rc.fun), pc)
    return (lbl, fill_lbl), res


def _fit_2411_worker(args):
    cut_lbl, pt_min, pname, mode, sps = args
    sp_pts, ys, sigs = [], [], []
    for s in sps:
        arr = DATA_2411_HEPDATA[pname][s]
        m = arr[:, 0] >= pt_min
        sp_pts.append((s, arr[m, 0]))
        ys.append(arr[m, 1])
        sigs.append(np.hypot(arr[m, 2], arr[m, 3]))
    batch = _prep_hf_batch(sp_pts)
    y = np.concatenate(ys); sig = np.concatenate(sigs); ndf = len(y) - 8
    chi2 = lambda pr: float(np.sum(((y - pr) / sig)**2))
    starts_hf = [
        [0.14, 0.85, 0.06, 0.04, 0.5, 5.5, 0.06, 0.05],
        [0.11, 1.00, 0.04, 0.06, 1.5, 5.0, 0.04, 0.02],
        [0.16, 0.60, 0.08, 0.02, -1.0, 4.0, 0.08, 0.10],
        [0.12, 0.50, 0.05, 0.05, 2.5, 6.5, 0.05, 0.05],
    ]
    starts_c = [
        [0.10, 0.70, 1.1, 0.4, -1.5, 4.0, 0.10, 0.15],
        [0.08, 0.85, 1.0, 0.3, -1.0, 3.0, 0.08, 0.10],
        [0.06, 0.50, 0.8, 0.6, -2.5, 5.0, 0.06, 0.08],
        [0.12, 1.20, 0.7, 0.8, -0.5, 2.5, 0.05, 0.15],
    ]
    rhf = min((minimize(lambda p: chi2(pred_hf_batched(p, batch, False)), i0, method='L-BFGS-B', bounds=B_HF, options={'maxiter': 260}) for i0 in starts_hf), key=lambda r: r.fun)
    rc  = min((minimize(lambda p: chi2(pred_coal(p, sp_pts)), i0, method='L-BFGS-B', bounds=B_C, options={'maxiter': 320}) for i0 in starts_c), key=lambda r: r.fun)
    return (cut_lbl, pname, mode), (len(y), ndf, float(rhf.fun), float(rc.fun))


def main():
    t_start = time.time()
    n_workers = min(8, os.cpu_count() or 1)

    # Self-consistent Phase-Map anchor points (shared across ALL sections)
    G_OO05_R, LAM_OO05_R, _ = solve_ghat_and_Lam(48.7, 1.95, ETA_S_CAN)
    G_OO05_L, LAM_OO05_L, _ = solve_ghat_and_Lam(143.6, 2.04, ETA_S_CAN)
    G_OO30_R, LAM_OO30_R, _ = solve_ghat_and_Lam(18.9, 1.59, ETA_S_CAN)
    G_OO30_L, LAM_OO30_L, _ = solve_ghat_and_Lam(52.3, 1.72, ETA_S_CAN)
    G_AU05,   LAM_AU05,   _ = solve_ghat_and_Lam(599.0, 4.60, ETA_S_CAN)
    G_PB276,  LAM_PB276,  _ = solve_ghat_and_Lam(1737.0, 4.70, ETA_S_CAN)
    DLNET_05_REF = float(np.log(143.6 / 48.7))

    gR_12, LR_12, _ = solve_ghat_and_Lam(48.7, 1.95, 0.12)
    gL_12, LL_12, _ = solve_ghat_and_Lam(143.6, 2.04, 0.12)
    gR_20, LR_20, _ = solve_ghat_and_Lam(48.7, 1.95, 0.20)
    gL_20, LL_20, _ = solve_ghat_and_Lam(143.6, 2.04, 0.20)

    # Deduplicated Boltzmann PDE jobs
    boltz_keys = []
    def add_bk(g, L=np.inf, rat=np.inf, prof='gaussian'):
        k = (g, L, rat, prof)
        if k not in boltz_keys: boltz_keys.append(k)
        return k

    for g in [0.0, 0.5, 1.0, 2.0, 4.0, 8.0]: add_bk(g)
    add_bk(3.5)
    for g in [2.0, 3.5]:
        for Lam in [3.0, 6.0, 12.0, 20.0]: add_bk(g, Lam, np.inf)
    add_bk(G_OO05_R); add_bk(G_OO05_L)
    for rat in [2.0, 3.0, 5.0, 10.0, np.inf]:
        add_bk(G_OO05_R, LAM_OO05_R, rat); add_bk(G_OO05_L, LAM_OO05_L, rat)
    add_bk(G_OO05_R, np.inf, np.inf, 'woods-saxon'); add_bk(G_OO05_L, np.inf, np.inf, 'woods-saxon')
    add_bk(G_OO05_R, LAM_OO05_R, 5.0, 'woods-saxon'); add_bk(G_OO05_L, LAM_OO05_L, 5.0, 'woods-saxon')
    for gR_e, gL_e, LR_e, LL_e in [(gR_12, gL_12, LR_12, LL_12), (gR_20, gL_20, LR_20, LL_20)]:
        add_bk(gR_e); add_bk(gL_e); add_bk(gR_e, LR_e, 5.0); add_bk(gL_e, LL_e, 5.0)

    # Deduplicated TVD Hydro jobs (continuous tau=3R matching 2411.19709 Sec. III AND with T_c freeze-out)
    hydro_keys = []
    def add_hk(Lam, n_harm, use_qcd, e_fo, tmax):
        k = (Lam, n_harm, use_qcd, e_fo, tmax)
        if k not in hydro_keys: hydro_keys.append(k)
        return k

    HYDRO_SYSTEMS = [
        ('Periph O+O (Lam=2)',  2.00),
        ('Soft-min (Lam=4)',    4.00),
        ('RHIC O+O 30-40%',     LAM_OO30_R),
        ('RHIC O+O 0-5%',       LAM_OO05_R),
        ('RHIC Au+Au 0-5%',     LAM_AU05),
        ('LHC O+O 30-40%',      LAM_OO30_L),
        ('LHC O+O 0-5%',        LAM_OO05_L),
        ('LHC Pb+Pb 2.76',      LAM_PB276),
    ]
    # Conformal continuous hydro is strictly scale-invariant, so run once for n=2 and n=3!
    add_hk(10.0, 2, False, None, 3.0)
    add_hk(10.0, 3, False, None, 3.0)
    for _, Lam in HYDRO_SYSTEMS:
        add_hk(Lam, 2, True,  None, 3.0)
        add_hk(Lam, 3, True,  None, 3.0)
        add_hk(Lam, 2, False, E_TC, 4.5)
        add_hk(Lam, 2, True,  E_TC, 4.5)
        add_hk(Lam, 3, False, E_TC, 4.5)
        add_hk(Lam, 3, True,  E_TC, 4.5)

    # Section 6 jobs: O+O full bracket over obscured stat in [0, R_CLIP_OO] + HEPData ins2848254 audits
    oo_jobs = [
        (lbl, fl, fv)
        for fl, fv in [('max=0.00146', R_CLIP_OO), ('mid=0.00073', 0.5 * R_CLIP_OO), ('min=0.00000', 0.0)]
        for lbl in ['O+O 0-10%', 'O+O 10-40%']
    ]
    audit_jobs = [
        (cl, pmin, pn, md, sps)
        for cl, pmin in [('full pT (HEPData)', 0.0), ('pT > 0.45 GeV/c', 0.45)]
        for pn in ['p-Pb HM', 'pp HM']
        for md, sps in [('ALL 5 (pi,K,K0s,p,Lam)', ['pi', 'K', 'K0s', 'p', 'Lambda']),
                        ('NO pi (K,K0s,p,Lam)',    ['K', 'K0s', 'p', 'Lambda'])]
    ]

    if n_workers > 1:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            boltz_futs = [pool.submit(_boltz_worker, k) for k in boltz_keys]
            hydro_futs = [pool.submit(_hydro_worker, k) for k in hydro_keys]
            oo_futs    = [pool.submit(_fit_oo_worker, j) for j in oo_jobs]
            aud_futs   = [pool.submit(_fit_2411_worker, j) for j in audit_jobs]
            boltz_cache = {k: f.result() for k, f in zip(boltz_keys, boltz_futs)}
            hydro_cache = {k: f.result() for k, f in zip(hydro_keys, hydro_futs)}
            oo_fit_res  = dict(f.result() for f in oo_futs)
            aud_fit_res = dict(f.result() for f in aud_futs)
    else:
        boltz_cache = {k: _boltz_worker(k) for k in boltz_keys}
        hydro_cache = {k: _hydro_worker(k) for k in hydro_keys}
        oo_fit_res  = dict(_fit_oo_worker(j) for j in oo_jobs)
        aud_fit_res = dict(_fit_2411_worker(j) for j in audit_jobs)

    # ==========================================================================
    # SECTION 1: CONFORMAL KINETIC THEORY THEOREMS & 2+1D BOLTZMANN RTA SOLVER
    # ==========================================================================
    print("=" * 94)
    print("SECTION 1: CONFORMAL KINETIC THEORY (W_2, W_3, Delta W_32) & REFINED 2+1D BOLTZMANN SOLVER")
    print("=" * 94)

    a2, b2, c2_1, c2_2 = 0.201, 0.129, 0.892, 0.235
    a3, b3, c3_1, c3_2 = 0.0441, 0.0964, 0.833, 0.149
    k2_ideal = b2 / c2_2; k3_ideal = b3 / c3_2
    c2_visc = c2_1 / c2_2 - a2 / b2; c3_visc = c3_1 / c3_2 - a3 / b3
    s2_lo = b2 / a2 - c2_1; s3_lo = b3 / a3 - c3_1

    g_fine = np.linspace(0.05, 30.0, 6000)
    W2_arr = np.array([W_conf(g, k2_KT_pade) for g in g_fine])
    W3_arr = np.array([W_conf(g, k3_KT_pade) for g in g_fine])
    i_w3max = np.argmax(W3_arr)
    g_w3max, W3_max = g_fine[i_w3max], W3_arr[i_w3max]
    g_w3_gt1 = g_fine[W3_arr > 1.0][-1]

    rel_err_2 = np.abs(k2_hyd_pade(g_fine) - k2_KT_pade(g_fine)) / k2_KT_pade(g_fine)
    rel_err_3 = np.abs(k3_hyd_pade(g_fine) - k3_KT_pade(g_fine)) / k3_KT_pade(g_fine)
    g_hyd2_10 = g_fine[np.where((g_fine > 1.0) & (rel_err_2 <= 0.10))[0][0]]
    g_hyd3_10 = g_fine[np.where((g_fine > 2.5) & (rel_err_3 <= 0.10))[0][0]]
    g_hyd2_05 = g_fine[np.where((g_fine > 1.0) & (rel_err_2 <= 0.05))[0][0]]
    g_hyd3_05 = g_fine[np.where((g_fine > 2.5) & (rel_err_3 <= 0.05))[0][0]]

    print(f"  Low-opacity slope (b_n/a_n - c_n1): n=2: {s2_lo:+.3f} (<0 => W2<=1), n=3: {s3_lo:+.3f} (>0 => W3>1!)")
    print(f"  Single-hit odd-harmonic suppression: a3/a2 = {a3/a2:.4f} (78% phase-inversion cancellation)")
    print(f"  Super-linear W_3 peak: W3_max = {W3_max:.4f} at ghat = {g_w3max:.3f}; W_3 > 1 for 0 < ghat < {g_w3_gt1:.3f}")
    print(f"  Large-ghat viscous damping: k2_id={k2_ideal:.4f} (c2={c2_visc:.3f}), k3_id={k3_ideal:.4f} (c3={c3_visc:.3f})")
    print(f"  Asymptotic acoustic ratio: c3/c2 = {c3_visc/c2_visc:.4f} (exact conformal acoustic (3/2)^2 = 2.2500, diff {100*(c3_visc/c2_visc/2.25-1):+.2f}%)")
    print(f"  Two-scale hydrodynamization thresholds (KT vs MIS hydro):")
    print(f"    10% agreement: ghat_hyd^(2) = {g_hyd2_10:.2f} (W2={W_conf(g_hyd2_10, k2_KT_pade):.3f}), ghat_hyd^(3) = {g_hyd3_10:.2f} (W3={W_conf(g_hyd3_10, k3_KT_pade):.3f})")
    print(f"     5% agreement: ghat_hyd^(2) = {g_hyd2_05:.2f} (W2={W_conf(g_hyd2_05, k2_KT_pade):.3f}), ghat_hyd^(3) = {g_hyd3_05:.2f} (W3={W_conf(g_hyd3_05, k3_KT_pade):.3f})")

    print("\n  Refined 2+1D Boltzmann RTA solver (Gaussian, Nr=32, Rmax=9.0, Na=32, Nz=12, tmax=4.8)")
    print("  vs published ASW/AGW event-by-event TRENTo+PGCM Padé fits (exact % deviations):")
    print(f"  {'ghat':>4} | {'fw_2D':>6} {'fw_AGW':>6} {'diff':>6} | {'k2_2D':>6} {'k2_AGW':>6} {'diff':>6} | {'k3_2D':>6} {'k3_AGW':>6} {'diff':>6}")
    boltz_bench = {}
    for g in [0.0, 0.5, 1.0, 2.0, 4.0, 8.0]:
        fw2, k2, k3 = boltz_cache[(g, np.inf, np.inf, 'gaussian')]
        boltz_bench[g] = (fw2, k2, k3)
        df = 100.0 * (fw2 / fw_KT_pade(g) - 1.0)
        if g == 0.0:
            print(f"  {g:4.1f} | {fw2:6.4f} {fw_KT_pade(g):6.4f} {df:+5.1f}% | {k2:6.4f} {0.0:6.4f}    --- | {k3:6.4f} {0.0:6.4f}    ---")
        else:
            d2 = 100.0 * (k2 / k2_KT_pade(g) - 1.0); d3 = 100.0 * (k3 / k3_KT_pade(g) - 1.0)
            print(f"  {g:4.1f} | {fw2:6.4f} {fw_KT_pade(g):6.4f} {df:+5.1f}% | {k2:6.4f} {k2_KT_pade(g):6.4f} {d2:+5.1f}% | {k3:6.4f} {k3_KT_pade(g):6.4f} {d3:+5.1f}%")

    # ==========================================================================
    # SECTION 2: NON-CONFORMAL FINITE-T_c FREEZE-OUT FACTORIZATION & SCAN
    # ==========================================================================
    print("\n" + "=" * 94)
    print("SECTION 2: FINITE-T_c FREEZE-OUT TRUNCATION S_n(Lambda_fo) & VISCOSITY-JUMP SCAN")
    print("=" * 94)
    print("  (a) Universal factorization test for pure partonic freeze-out (eta_rat = inf):")
    print(f"  {'ghat':>4} {'Lam_fo':>6} | {'k2(inf)':>7} {'S2(inf)':>7} {'Lam/(6+L)':>9} | {'k3(inf)':>7} {'S3(inf)':>7}")
    s2_fact = {}
    _, k2c_20, k3c_20 = boltz_bench[2.0]
    _, k2c_35, k3c_35 = boltz_cache[(3.5, np.inf, np.inf, 'gaussian')]
    for g, k2_c, k3_c in [(2.0, k2c_20, k3c_20), (3.5, k2c_35, k3c_35)]:
        for Lam in [3.0, 6.0, 12.0, 20.0]:
            _, k2_i, k3_i = boltz_cache[(g, Lam, np.inf, 'gaussian')]
            s2_fact[(g, Lam)] = k2_i / k2_c
            print(f"  {g:4.1f} {Lam:6.1f} | {k2_i:7.4f} {k2_i/k2_c:7.4f} {Lam/(6.0+Lam):9.4f} | {k3_i:7.4f} {k3_i/k3_c:7.4f}")
    max_fact_diff = max(abs(s2_fact[(2.0, L)] - s2_fact[(3.5, L)]) for L in [3.0, 6.0, 12.0, 20.0])
    print(f"  Factorization test |S_2(2.0, Lam) - S_2(3.5, Lam)|_max = {max_fact_diff:.4f} (< 0.005)")

    _, k2c_R, k3c_R = boltz_cache[(G_OO05_R, np.inf, np.inf, 'gaussian')]
    _, k2c_L, k3c_L = boltz_cache[(G_OO05_L, np.inf, np.inf, 'gaussian')]
    print(f"\n  (b) Self-consistent 0-5% O+O freeze-out scan (eta/s={ETA_S_CAN:.2f}: ghat={G_OO05_R:.2f}->{G_OO05_L:.2f}, Lam_fo={LAM_OO05_R:.2f}->{LAM_OO05_L:.2f}):")
    print(f"  {'eta_rat':>7} | {'S2(R)':>6} {'S2(L)':>6} {'W2_fo':>7} | {'S3(R)':>6} {'S3(L)':>6} {'W3_fo':>7} | {'dW32_fo':>8}")
    fo_scan = {}
    for rat in [2.0, 3.0, 5.0, 10.0, np.inf]:
        _, k2R, k3R = boltz_cache[(G_OO05_R, LAM_OO05_R, rat, 'gaussian')]
        _, k2L, k3L = boltz_cache[(G_OO05_L, LAM_OO05_L, rat, 'gaussian')]
        S2R, S2L = k2R / k2c_R, k2L / k2c_L; S3R, S3L = k3R / k3c_R, k3L / k3c_L
        W2_fo = 4.0 * np.log(S2L / S2R) / DLNET_05_REF
        W3_fo = 4.0 * np.log(S3L / S3R) / DLNET_05_REF
        fo_scan[rat] = (S2R, S2L, W2_fo, S3R, S3L, W3_fo)
        rstr = "inf" if np.isinf(rat) else f"{rat:.0f}x"
        print(f"  {rstr:>7} | {S2R:6.4f} {S2L:6.4f} {W2_fo:+7.3f} | {S3R:6.4f} {S3L:6.4f} {W3_fo:+7.3f} | {W3_fo-W2_fo:+8.3f}")

    _, k2c_wR, k3c_wR = boltz_cache[(G_OO05_R, np.inf, np.inf, 'woods-saxon')]
    _, k2c_wL, k3c_wL = boltz_cache[(G_OO05_L, np.inf, np.inf, 'woods-saxon')]
    _, k2_wR,  k3_wR  = boltz_cache[(G_OO05_R, LAM_OO05_R, 5.0, 'woods-saxon')]
    _, k2_wL,  k3_wL  = boltz_cache[(G_OO05_L, LAM_OO05_L, 5.0, 'woods-saxon')]
    W2_fo5_ws = 4.0 * np.log((k2_wL / k2c_wL) / (k2_wR / k2c_wR)) / DLNET_05_REF
    W3_fo5_ws = 4.0 * np.log((k3_wL / k3c_wL) / (k3_wR / k3c_wR)) / DLNET_05_REF
    print(f"  Profile check (self-consistent O+O 0-5%, 5x): Gaussian W2_fo={fo_scan[5.0][2]:+.3f}, W3_fo={fo_scan[5.0][5]:+.3f}; Woods-Saxon W2_fo={W2_fo5_ws:+.3f}, W3_fo={W3_fo5_ws:+.3f}")

    fo_etas_sens = {}
    for es_val, gR_e, gL_e, LR_e, LL_e in [(0.12, gR_12, gL_12, LR_12, LL_12), (0.20, gR_20, gL_20, LR_20, LL_20)]:
        _, k2cRe, k3cRe = boltz_cache[(gR_e, np.inf, np.inf, 'gaussian')]
        _, k2cLe, k3cLe = boltz_cache[(gL_e, np.inf, np.inf, 'gaussian')]
        _, k2Re,  k3Re  = boltz_cache[(gR_e, LR_e, 5.0, 'gaussian')]
        _, k2Le,  k3Le  = boltz_cache[(gL_e, LL_e, 5.0, 'gaussian')]
        w2e_f = 4.0 * np.log((k2Le / k2cLe) / (k2Re / k2cRe)) / DLNET_05_REF
        w3e_f = 4.0 * np.log((k3Le / k3cLe) / (k3Re / k3cRe)) / DLNET_05_REF
        fo_etas_sens[es_val] = (gR_e, gL_e, LR_e, LL_e, w2e_f, w3e_f)
        print(f"  eta/s={es_val:.2f} sensitivity (5x): ghat={gR_e:.2f}->{gL_e:.2f}, Lam={LR_e:.2f}->{LL_e:.2f} => W2_fo={w2e_f:+.3f}, W3_fo={w3e_f:+.3f}, dW32_fo={w3e_f-w2e_f:+.3f}")

    # ==========================================================================
    # SECTION 3: TVD 2+1D HYDRO — EXACT HotQCD Eq. (16) & RECONCILIATION WITH 2411.19709
    # ==========================================================================
    print("\n" + "=" * 94)
    print("SECTION 3: TVD 2+1D HYDRO (EXACT HotQCD Eq. 16) — CONTINUOUS (2411.19709) vs T_c FREEZE-OUT")
    print("=" * 94)
    print(f"  Exact HotQCD Eq. (16) (arXiv:1407.6387, NO extra HRG term):")
    print(f"    T=155 MeV: p/T^4={P155_T4:.4f} (Table I: 0.726), e/T^4={E155_T4:.4f} (4.61), s/T^3={S155_T3:.4f} (5.34)")
    print(f"               e(T_c)={E_TC:.4f} GeV/fm^3, c_s^2(T_c)={CS2_TC:.4f} (Table I: 0.148; softest min {CS2_MIN_VAL:.4f} at {1000*T_CS2_MIN:.1f} MeV)")
    print(f"    T=300 MeV: p/T^4={P300_T4:.4f} (Table I: 3.072), c_s^2(300)={CS2_300:.4f} (Table I: 0.282)")

    k2cf_c_cont, k2ep_c_cont = hydro_cache[(10.0, 2, False, None, 3.0)]
    k3cf_c_cont, _           = hydro_cache[(10.0, 3, False, None, 3.0)]

    print(f"\n  Ideal-hydro QCD/conformal response ratios: Continuous (tau=3R, no fo, ASW setup) vs T_c freeze-out:")
    print(f"  {'System':<18} {'Lam_fo':>6} | {'r2_cont(ep)':>11} {'r2_cont(CF)':>11} {'r2_fo(CF)':>9} | {'r3_cont(CF)':>11} {'r3_fo(CF)':>9}")
    h_tbl = {}
    for name, Lam in HYDRO_SYSTEMS:
        k2cf_q, k2ep_q = hydro_cache[(Lam, 2, True,  None, 3.0)]
        k3cf_q, _      = hydro_cache[(Lam, 3, True,  None, 3.0)]
        k2fo_c, _      = hydro_cache[(Lam, 2, False, E_TC, 4.5)]
        k2fo_q, _      = hydro_cache[(Lam, 2, True,  E_TC, 4.5)]
        k3fo_c, _      = hydro_cache[(Lam, 3, False, E_TC, 4.5)]
        k3fo_q, _      = hydro_cache[(Lam, 3, True,  E_TC, 4.5)]
        r2ep = k2ep_q / k2ep_c_cont
        r2cf = k2cf_q / k2cf_c_cont
        r2fo = k2fo_q / k2fo_c
        r3cf = k3cf_q / k3cf_c_cont
        r3fo = k3fo_q / k3fo_c
        h_tbl[name] = (Lam, r2ep, r2cf, r2fo, r3cf, r3fo)
        print(f"  {name:<18} {Lam:6.2f} | {r2ep:11.4f} {r2cf:11.4f} {r2fo:9.4f} | {r3cf:11.4f} {r3fo:9.4f}")

    def eos_decomp(sR, sL, dln):
        _, r2epR, r2cfR, r2foR, r3cfR, r3foR = h_tbl[sR]
        _, r2epL, r2cfL, r2foL, r3cfL, r3foL = h_tbl[sL]
        w2_ep = 4.0 * np.log(r2epL / r2epR) / dln
        w2_cf = 4.0 * np.log(r2cfL / r2cfR) / dln
        w2_fo = 4.0 * np.log(r2foL / r2foR) / dln
        w3_cf = 4.0 * np.log(r3cfL / r3cfR) / dln
        w3_fo = 4.0 * np.log(r3foL / r3foR) / dln
        return (r2epL / r2epR, w2_ep, w2_cf, w2_fo, w2_fo - w2_cf, w3_cf, w3_fo, w3_fo - w3_cf)

    dec_05 = eos_decomp('RHIC O+O 0-5%',      'LHC O+O 0-5%',  DLNET_05_REF)
    dec_30 = eos_decomp('RHIC O+O 30-40%',    'LHC O+O 30-40%', np.log(52.3 / 18.9))
    dec_pe = eos_decomp('Periph O+O (Lam=2)', 'RHIC O+O 30-40%', 1.0)
    dec_pa = eos_decomp('RHIC Au+Au 0-5%',    'LHC Pb+Pb 2.76', np.log(1737.0 / 599.0))
    print(f"\n  Exact algebraic decomposition W_n^(EoS+fo) = W_n^(EoS,cont) + W_n^(EoS x fo):")
    print(f"  {'Pair':<22} | {'L/R(ep)':>7} {'W2_cont(ep)':>11} {'W2_cont(CF)':>11} {'W2_EoS+fo':>9} {'cross2':>7} | {'W3_cont':>7} {'W3_EoS+fo':>9} {'cross3':>7}")
    for plbl, d in [('O+O 0-5% (8.6->24.0)',   dec_05),
                    ('O+O 30-40% (5.7->13.4)', dec_30),
                    ('Periph O+O (2.0->5.7)',  dec_pe),
                    ('Au+Au->Pb+Pb 2.76',      dec_pa)]:
        print(f"  {plbl:<22} | {d[0]:7.4f} {d[1]:+11.3f} {d[2]:+11.3f} {d[3]:+9.3f} {d[4]:+7.3f} | {d[5]:+7.3f} {d[6]:+9.3f} {d[7]:+7.3f}")
    print("  Comparison with arXiv:2411.19709 Sec. III (no T_c freeze-out, evolved to tau=3R):")
    print(f"    - Ideal 0-5% O+O continuous L/R(eps_p) = {dec_05[0]:.4f} (matches 2411.19709 Fig. 10a 0-10% ideal O+O: 1.0675 to 0.15%!)")
    print(f"    - Ideal peripheral O+O (Lam 2->5.7) flips below 1: L/R(eps_p) = {dec_pe[0]:.4f} (matches 2411.19709 Fig. 10a 40-80% sign flip!)")
    print(f"    - Coupling HotQCD EoS to isothermal T_c freeze-out adds cross-term W2^(EoS x fo) = {dec_05[4]:+.3f} (0-5%) / {dec_30[4]:+.3f} (30-40%)")
    print("    - In 2411.19709 Fig. 11 (20-30% O+O, eta/s=0.12, no T_c freeze-out), ideal EoS offset is near zero (~1.012) while weaker")
    print("      non-conformal viscous damping at low-opacity RHIC pulls non-conformal W (0.368+/-0.123) below conformal hydro (0.541+/-0.082).")

    W2_eos_cont_05, W3_eos_cont_05 = dec_05[2], dec_05[5]
    W2_eos_fo_05,   W3_eos_fo_05   = dec_05[3], dec_05[6]

    # ==========================================================================
    # SECTION 4: MC-GLAUBER O+O GEOMETRIC SHIFT (sigma_NN = 42 mb vs 68 mb)
    # ==========================================================================
    print("\n" + "=" * 94)
    print("SECTION 4: MC-GLAUBER O+O GEOMETRIC SHIFT (RHIC 42 mb vs LHC 68 mb)")
    print("=" * 94)

    rng = np.random.default_rng(42)
    def sample_16O(n_ev, R_ws=2.608, a_ws=0.513):
        rg = np.linspace(0, 8.0, 2000)
        pdf = (rg**2) / (1.0 + np.exp((rg - R_ws) / a_ws))
        cdf = np.cumsum(pdf); cdf /= cdf[-1]
        r = np.interp(rng.random((n_ev, 16)), cdf, rg)
        ct = 2.0 * rng.random((n_ev, 16)) - 1.0; st = np.sqrt(1.0 - ct**2)
        ph = 2.0 * np.pi * rng.random((n_ev, 16))
        x = r * st * np.cos(ph); y = r * st * np.sin(ph)
        return x - x.mean(axis=1, keepdims=True), y - y.mean(axis=1, keepdims=True)

    def glauber_oo(sigma_mb, n_ev=25000, w_nuc=0.5):
        d2 = (sigma_mb / 10.0) / np.pi
        b = np.sqrt(rng.random(n_ev)) * 7.5
        xA, yA = sample_16O(n_ev); xB, yB = sample_16O(n_ev)
        xA -= 0.5 * b[:, None]; xB += 0.5 * b[:, None]
        hit = ((xA[:, :, None] - xB[:, None, :])**2 + (yA[:, :, None] - yB[:, None, :])**2) < d2
        wA = hit.any(axis=2); wB = hit.any(axis=1)
        ok = (wA.sum(axis=1) + wB.sum(axis=1)) >= 2
        xp = np.concatenate([xA[ok], xB[ok]], axis=1); yp = np.concatenate([yA[ok], yB[ok]], axis=1)
        mp = np.concatenate([wA[ok], wB[ok]], axis=1).astype(float)
        wt = mp * rng.gamma(2.0, 0.5, size=mp.shape); ws = wt.sum(axis=1)
        m2 = ws > 0; xp, yp, wt, ws = xp[m2], yp[m2], wt[m2], ws[m2]
        xr = xp - (xp * wt).sum(axis=1, keepdims=True) / ws[:, None]
        yr = yp - (yp * wt).sum(axis=1, keepdims=True) / ws[:, None]
        r2 = xr**2 + yr**2; R_rms = np.sqrt((r2 * wt).sum(axis=1) / ws + 2.0 * w_nuc**2)
        z = xr + 1j * yr
        e2 = np.abs((wt * (z**2)).sum(axis=1)) / (wt * (r2 + 2.0 * w_nuc**2)).sum(axis=1)
        e3 = np.abs((wt * (z**3)).sum(axis=1)) / (wt * (r2 + 2.0 * w_nuc**2)**1.5).sum(axis=1)
        idx = np.argsort(-ws); e2, e3, R_rms = e2[idx], e3[idx], R_rms[idx]; N = len(e2)
        return {lbl: (float(np.sqrt(np.mean(e2[int(c0*N):int(c1*N)]**2))),
                      float(np.sqrt(np.mean(e3[int(c0*N):int(c1*N)]**2))),
                      float(np.mean(R_rms[int(c0*N):int(c1*N)])))
                for lbl, c0, c1 in [('0-5%', 0, 0.05), ('5-10%', 0.05, 0.10), ('10-20%', 0.10, 0.20), ('20-30%', 0.20, 0.30), ('30-40%', 0.30, 0.40)]}

    gl_R = glauber_oo(42.0); gl_L = glauber_oo(68.0)
    print(f"  {'Cent':>6} | {'e2(42)':>6} {'e2(68)':>6} {'W2_geo':>7} | {'e3(42)':>6} {'e3(68)':>6} {'W3_geo':>7} | {'dW32_g':>7} | {'R42':>4} {'R68':>4}")
    for lbl in ['0-5%', '5-10%', '10-20%', '20-30%', '30-40%']:
        e2R, e3R, RR = gl_R[lbl]; e2L, e3L, RL = gl_L[lbl]
        w2g = 4.0 * np.log(e2L / e2R) / DLNET_05_REF; w3g = 4.0 * np.log(e3L / e3R) / DLNET_05_REF
        print(f"  {lbl:>6} | {e2R:6.4f} {e2L:6.4f} {w2g:+7.3f} | {e3R:6.4f} {e3L:6.4f} {w3g:+7.3f} | {w3g-w2g:+7.3f} | {RR:4.2f} {RL:4.2f}")
    W2_geo_05 = 4.0 * np.log(gl_L['0-5%'][0] / gl_R['0-5%'][0]) / DLNET_05_REF
    W3_geo_05 = 4.0 * np.log(gl_L['0-5%'][1] / gl_R['0-5%'][1]) / DLNET_05_REF

    # ==========================================================================
    # SECTION 5: MULTI-EXPERIMENT EXTRACTION, CORRELATED COVARIANCE & BUDGET
    # ==========================================================================
    print("\n" + "=" * 94)
    print("SECTION 5: MULTI-EXPERIMENT EXTRACTION, CORRELATED COVARIANCE & RECONCILED BUDGET")
    print("=" * 94)

    SP_MIX = [(0.78, 0.1396), (0.14, 0.4937), (0.08, 0.9383)]
    def mix_dndpt(p, T, n):
        return sum(w * p * (1.0 + (np.sqrt(p**2 + m**2) - m) / (n * T))**(-n) for w, m in SP_MIX)
    def fit_T(target_pt, n_val):
        return float(root(lambda T: [quad(lambda p: p * mix_dndpt(p, T[0], n_val), 0, 20)[0] /
                                     quad(lambda p: mix_dndpt(p, T[0], n_val), 0, 20)[0] - target_pt], [0.18]).x[0])

    T_L05 = fit_T(0.630, 7.2); T_R05 = fit_T(0.490, 10.5)
    tot_R = quad(lambda p: mix_dndpt(p, T_R05, 10.5), 0, 20)[0]
    f_R_02_20 = quad(lambda p: mix_dndpt(p, T_R05, 10.5), 0.2, 2.0)[0] / tot_R
    tot_L = quad(lambda p: mix_dndpt(p, T_L05, 7.2), 0, 20)[0]
    f_L_027 = quad(lambda p: mix_dndpt(p, T_L05, 7.2), 0.27, 20)[0] / tot_L

    # ATLAS O+O 5.36 TeV v2_sub(pT) and v3_2PC(pT) from official HEPData ins2967110 Figure 5a (arXiv:2509.05171)
    pt_a = np.array([0.55,0.70,0.90,1.10,1.30,1.50,1.70,1.90,2.10,2.30,2.50,2.70,2.90,3.25,3.75,4.25,4.75,5.25,5.75])
    v2_a = np.array([0.04953,0.06227,0.07766,0.09061,0.10134,0.11045,0.11754,0.12322,0.12664,0.12914,0.12918,0.12879,0.12601,0.12097,0.10942,0.09669,0.08252,0.07086,0.06152])
    v3_a = np.array([0.01821,0.02559,0.03553,0.04516,0.05375,0.06111,0.06758,0.07324,0.07784,0.08125,0.08231,0.08269,0.08295,0.08007,0.07197,0.06225,0.04983,0.03705,0.02764])
    _i_v2 = interp1d(pt_a, v2_a, kind='cubic', bounds_error=False, fill_value=(0.0, v2_a[-1]))
    _i_v3 = interp1d(pt_a, v3_a, kind='cubic', bounds_error=False, fill_value=(0.0, v3_a[-1]))
    f_v2 = lambda p: v2_a[0] * (p / 0.55)**1.0 if p < 0.55 else float(_i_v2(p))
    f_v3 = lambda p: v3_a[0] * (p / 0.55)**1.45 if p < 0.55 else float(_i_v3(p))

    def win_vn(fn, T, n, pmin, pmax, ewt=False):
        return (quad(lambda p: (p if ewt else 1.0) * fn(p) * mix_dndpt(p, T, n), pmin, pmax)[0] /
                quad(lambda p: (p if ewt else 1.0) * mix_dndpt(p, T, n), pmin, pmax)[0])

    C2_AL = win_vn(f_v2, T_L05, 7.2, 0.2, 3.0) / win_vn(f_v2, T_L05, 7.2, 0.2, 2.0)
    C2_CM = win_vn(f_v2, T_L05, 7.2, 0.3, 3.0) / win_vn(f_v2, T_L05, 7.2, 0.2, 2.0)
    C2_AT = win_vn(f_v2, T_L05, 7.2, 0.5, 5.0) / win_vn(f_v2, T_L05, 7.2, 0.2, 2.0)
    C3_AL = win_vn(f_v3, T_L05, 7.2, 0.2, 3.0) / win_vn(f_v3, T_L05, 7.2, 0.2, 2.0)
    C3_CM = win_vn(f_v3, T_L05, 7.2, 0.3, 3.0) / win_vn(f_v3, T_L05, 7.2, 0.2, 2.0)
    C3_AT = win_vn(f_v3, T_L05, 7.2, 0.5, 5.0) / win_vn(f_v3, T_L05, 7.2, 0.2, 2.0)
    ce2_L_0230 = win_vn(f_v2, T_L05, 7.2, 0.0, 6.0, True) / win_vn(f_v2, T_L05, 7.2, 0.2, 3.0, False)
    ce2_L = win_vn(f_v2, T_L05, 7.2, 0.0, 6.0, True) / win_vn(f_v2, T_L05, 7.2, 0.2, 2.0, False)
    ce2_R = win_vn(f_v2, T_R05, 10.5, 0.0, 6.0, True) / win_vn(f_v2, T_R05, 10.5, 0.2, 2.0, False)
    ce3_L = win_vn(f_v3, T_L05, 7.2, 0.0, 6.0, True) / win_vn(f_v3, T_L05, 7.2, 0.2, 2.0, False)
    ce3_R = win_vn(f_v3, T_R05, 10.5, 0.0, 6.0, True) / win_vn(f_v3, T_R05, 10.5, 0.2, 2.0, False)
    print(f"  pT-window matching factors to STAR (0.2-2.0 GeV/c): v2(AL/CM/AT)={C2_AL:.4f}/{C2_CM:.4f}/{C2_AT:.4f}; v3={C3_AL:.4f}/{C3_CM:.4f}/{C3_AT:.4f}")
    print(f"  Energy-weight c_{{e-corr,2}}(0.2-3.0)={ce2_L_0230:.4f} (vs KWW 1905.05139: 1.34); L/R(0.2-2.0): c2={ce2_L/ce2_R:.4f}, c3={ce3_L/ce3_R:.4f}")
    print(f"  Fiducial fraction check: f_L(pT>0.27)={f_L_027:.4f} (ATLAS 2606.20257 meas 0.753), f_R(0.2-2.0)={f_R_02_20:.4f}")

    # Multi-experiment O+O centrality dataset provenance:
    #   dnL:  LHC O+O dN_ch/deta (ATLAS arXiv:2606.20257 / ALICE arXiv:2509.06428)
    #   STAR: arXiv:2510.19645 Fig. 2 vector PDF extraction (no HEPData posted as of Dec 2026);
    #         v2{4} separate (stat, sys) with 9.44% bin-correlated sys.
    #   ALICE: Official HEPData ins2967353 (arXiv:2509.06428) Tables v22, v24, v32 separate (stat, sys).
    #   CMS:   Official HEPData ins3062822 (arXiv:2510.02580) Table 1 (dijet-subtracted v2{2}, v3{2} & v2{4}, bin-averaged).
    #   ATLAS: Official HEPData ins2967110 (arXiv:2509.05171) Figure 6a (template-subtracted v2{2}, v3{2} & v2{4}).
    OO_BINS = [
        ('0-5%',  128.17, 125.96,
         0.03836, 0.00178, 0.02181, 0.00123, 0.00206, 0.01462, 0.00086,
         0.06059, 0.00006, 0.00024, 0.03793, 0.00013, 0.00076, 0.02639, 0.00014, 0.00041,
         0.06210, 0.03913, 0.02859, 0.07951, 0.04913, 0.03955),
        ('5-10%', 103.66,  99.64,
         0.03911, 0.00187, 0.02583, 0.00122, 0.00244, 0.01340, 0.00090,
         0.06378, 0.00007, 0.00025, 0.04270, 0.00013, 0.00085, 0.02476, 0.00015, 0.00044,
         0.06601, 0.04403, 0.02652, 0.08536, 0.05635, 0.03753),
        ('10-20%', 83.11,  81.13,
         0.03929, 0.00207, 0.02728, 0.00223, 0.00257, 0.01233, 0.00105,
         0.06624, 0.00005, 0.00026, 0.04655, 0.00009, 0.00093, 0.02343, 0.00014, 0.00055,
         0.06885, 0.04923, 0.02500, 0.09013, 0.06325, 0.03527),
        ('20-30%', 62.55,  62.92,
         0.03832, 0.00229, 0.02923, 0.00347, 0.00276, 0.01081, 0.00118,
         0.06803, 0.00007, 0.00026, 0.05041, 0.00010, 0.00101, 0.02165, 0.00020, 0.00071,
         0.06929, 0.05308, 0.02172, 0.09310, 0.06846, 0.03222),
        ('30-40%', 46.69,  48.90,
         0.03598, 0.00242, np.nan,  np.nan,  np.nan,  0.00910, 0.00128,
         0.06820, 0.00007, 0.00027, 0.05195, 0.00013, 0.00104, 0.01897, 0.00025, 0.00082,
         0.06634, 0.05401, 0.01852, 0.09298, 0.07061, 0.02901),
        ('40-50%', 34.33,  37.77,
         0.03274, 0.00243, np.nan,  np.nan,  np.nan,  0.00841, 0.00144,
         0.06712, 0.00012, 0.00026, 0.05149, 0.00023, 0.00103, 0.01672, 0.00051, 0.00089,
         0.06012, 0.05188, 0.01535, 0.08997, 0.06867, 0.02598),
    ]
    ET_L_PER_N, ET_R_PER_N, ERR_ET_RAT = 1.12, 0.92, 0.085

    print("  Data provenance: ALICE HEPData ins2967353 (stat+sys), CMS ins3062822, ATLAS ins2967110, STAR 2510.19645 Fig. 2.")
    print(f"\n  {'Cent':>6} | {'dlnET':>5} | {'W2{2} AL':>11} {'CMSs':>5} {'ATLs':>5} | {'W2{4} AL':>11} | {'W3{2} AL':>11} {'CMSs':>5} {'ATLs':>5} | {'dW32 AL':>11} {'CMSs':>6} {'ATLs':>6}")

    w24_vals, w24_s_stAL, w24_s_syAL, w24_s_stST, w24_s_syST, w24_s_ET = [], [], [], [], [], []
    w22_vals, w22_s_exp, w22_s_ET = [], [], []
    dw32_vals, dw32_s_exp, dw32_s_ET = [], [], []
    oo05_summary = {}

    for row in OO_BINS:
        (cent, dnL, nchR, v2R, ev2R, v24R, st24R, sy24R, v3R, ev3R,
         v2AL, st2AL, sy2AL, v24AL, st24AL, sy24AL, v3AL, st3AL, sy3AL,
         v2CM, v24CM, v3CM, v2AT, v24AT, v3AT) = row
        ev2AL = np.hypot(st2AL, sy2AL); ev24AL = np.hypot(st24AL, sy24AL); ev3AL = np.hypot(st3AL, sy3AL)
        ev24R = np.hypot(st24R, sy24R) if not np.isnan(v24R) else np.nan
        dnR = (nchR / 3.0) / f_R_02_20
        dlnET = np.log((dnL * ET_L_PER_N) / (dnR * ET_R_PER_N))

        def cW(vL, evL, vR, evR):
            if np.isnan(vR): return np.nan, np.nan
            W = 4.0 * np.log(vL / vR) / dlnET
            eW = np.hypot(4.0 * np.hypot(evL / vL, evR / vR) / dlnET, abs(W) * ERR_ET_RAT / dlnET)
            return float(W), float(eW)

        W2A, eW2A = cW(v2AL / C2_AL, ev2AL / C2_AL, v2R, ev2R)
        W2C, _    = cW(v2CM / C2_CM, 0.0,           v2R, ev2R)
        W2T, _    = cW(v2AT / C2_AT, 0.0,           v2R, ev2R)
        W24, eW24 = cW(v24AL / C2_AL, ev24AL / C2_AL, v24R, ev24R)
        W3A, eW3A = cW(v3AL / C3_AL, ev3AL / C3_AL, v3R, ev3R)
        W3C, _    = cW(v3CM / C3_CM, 0.0,           v3R, ev3R)
        W3T, _    = cW(v3AT / C3_AT, 0.0,           v3R, ev3R)
        dWA = W3A - W2A
        edWA_exp = 4.0 * np.sqrt((ev3R / v3R)**2 + (ev2R / v2R)**2 + (ev3AL / v3AL)**2 + (ev2AL / v2AL)**2) / dlnET
        edWA_ET  = abs(dWA) * ERR_ET_RAT / dlnET
        edWA = float(np.hypot(edWA_exp, edWA_ET))

        if not np.isnan(W24):
            w24_vals.append(W24)
            w24_s_stAL.append(4.0 * (st24AL / v24AL) / dlnET)
            w24_s_syAL.append(4.0 * (sy24AL / v24AL) / dlnET)
            w24_s_stST.append(4.0 * (st24R  / v24R)  / dlnET)
            w24_s_syST.append(4.0 * (sy24R  / v24R)  / dlnET)
            w24_s_ET.append(abs(W24) * ERR_ET_RAT / dlnET)
            w22_vals.append(W2A)
            w22_s_exp.append(4.0 * np.hypot(ev2AL / v2AL, ev2R / v2R) / dlnET)
            w22_s_ET.append(abs(W2A) * ERR_ET_RAT / dlnET)
            dw32_vals.append(dWA); dw32_s_exp.append(edWA_exp); dw32_s_ET.append(edWA_ET)

        if cent == '0-5%':
            oo05_summary = {'dlnET': dlnET, 'W2A': W2A, 'eW2A': eW2A, 'W2C': W2C, 'W2T': W2T, 'W24': W24, 'eW24': eW24,
                            'W3A': W3A, 'eW3A': eW3A, 'W3C': W3C, 'W3T': W3T, 'dWA': dWA, 'edWA': edWA}
        w24s = f"{W24:5.2f}+-{eW24:4.2f}" if not np.isnan(W24) else "    ---    "
        print(f"  {cent:>6} | {dlnET:5.3f} | {W2A:5.2f}+-{eW2A:4.2f} {W2C:5.2f} {W2T:5.2f} | {w24s} | {W3A:5.2f}+-{eW3A:4.2f} {W3C:5.2f} {W3T:5.2f} | {dWA:+5.2f}+-{edWA:4.2f} {W3C-W2C:+6.2f} {W3T-W2T:+6.2f}")

    w24_v  = np.array(w24_vals)
    s_stAL = np.array(w24_s_stAL); s_syAL = np.array(w24_s_syAL)
    s_stST = np.array(w24_s_stST); s_syST = np.array(w24_s_syST)
    s_ET   = np.array(w24_s_ET)
    s_exp  = np.sqrt(s_stAL**2 + s_syAL**2 + s_stST**2 + s_syST**2)
    s_tot  = np.hypot(s_exp, s_ET)
    w_iv = 1.0 / s_tot**2; w_iv /= w_iv.sum()
    W24_iv = float(w_iv @ w24_v)

    print(f"\n  0-30% COMBINED W2{{4}} COVARIANCE ANALYSIS (4 centrality bins: 0-5%, 5-10%, 10-20%, 20-30%):")
    print("    Model A — Correlate TOTAL experimental uncertainty (rho_exp) + shared 8.5% E_T-ratio error (IV-weighted):")
    covA_res = {}
    for rho in [0.0, 0.25, 0.50, 0.75, 1.0]:
        C = np.diag((1.0 - rho) * s_exp**2) + rho * np.outer(s_exp, s_exp) + np.outer(s_ET, s_ET)
        e_iv = float(np.sqrt(w_iv @ C @ w_iv)); z_iv = (W24_iv - 1.0) / e_iv
        covA_res[rho] = (W24_iv, e_iv, z_iv)
        print(f"      rho_exp = {rho:4.2f}: W2{{4}} = {W24_iv:.3f} +/- {e_iv:.3f} ({z_iv:.2f} sigma above 1.0)")

    print("    Model B — Physical stat/sys split (uncorr stat + corr ALICE sys & STAR sys at rho_sys + shared 8.5% E_T):")
    covB_res = {}
    ones4 = np.ones(4)
    for rho in [0.0, 0.25, 0.50, 0.75, 1.0]:
        C = (np.diag(s_stAL**2 + s_stST**2 + (1.0 - rho) * (s_syAL**2 + s_syST**2))
             + rho * (np.outer(s_syAL, s_syAL) + np.outer(s_syST, s_syST))
             + np.outer(s_ET, s_ET))
        Ci = np.linalg.inv(C)
        w_b = (Ci @ ones4) / (ones4 @ Ci @ ones4)
        W_b = float(w_b @ w24_v); e_b = float(np.sqrt(1.0 / (ones4 @ Ci @ ones4))); z_b = (W_b - 1.0) / e_b
        e_iv = float(np.sqrt(w_iv @ C @ w_iv)); z_iv = (W24_iv - 1.0) / e_iv
        covB_res[rho] = (W_b, e_b, z_b, float(w_b.min()), e_iv, z_iv)
        print(f"      rho_sys = {rho:4.2f}: BLUE = {W_b:.3f} +/- {e_b:.3f} ({z_b:.2f}s, min_w={w_b.min():+.2f}) | IV-wt = {W24_iv:.3f} +/- {e_iv:.3f} ({z_iv:.2f}s)")

    dW24_cent_caveat = 4.0 * np.log(0.90) / oo05_summary['dlnET']
    print(f"    ALICE centrality-definition caveat (arXiv:2509.06428: midrapidity vs FT0C lowers v2{{4}} by ~10% => dW2{{4}} ~ {dW24_cent_caveat:+.2f})")

    def comb_corr_iv(vals, s_e, s_et, rhos=(0.0, 0.5, 1.0)):
        v = np.array(vals); se = np.array(s_e); set_ = np.array(s_et)
        w = 1.0 / (se**2 + set_**2); w /= w.sum(); m = float(w @ v)
        out = {}
        for rho in rhos:
            C = np.diag((1.0 - rho) * se**2) + rho * np.outer(se, se) + np.outer(set_, set_)
            out[rho] = (m, float(np.sqrt(w @ C @ w)))
        return out

    c_w22 = comb_corr_iv(w22_vals, w22_s_exp, w22_s_ET)
    c_dw32 = comb_corr_iv(dw32_vals, dw32_s_exp, dw32_s_ET)
    print(f"  0-30% combined W2{{2}} (ALICE vs STAR, IV-wt): {c_w22[0.0][0]:.2f} +/- {c_w22[0.0][1]:.2f} (rho=0: {(c_w22[0.0][0]-1)/c_w22[0.0][1]:.1f}s) | +/- {c_w22[0.5][1]:.2f} (rho=0.5: {(c_w22[0.5][0]-1)/c_w22[0.5][1]:.1f}s) | +/- {c_w22[1.0][1]:.2f} (rho=1.0: {(c_w22[1.0][0]-1)/c_w22[1.0][1]:.1f}s)")
    print(f"  0-30% combined dW32  (ALICE vs STAR, IV-wt): {c_dw32[0.0][0]:+.2f} +/- {c_dw32[0.0][1]:.2f} (rho=0) | +/- {c_dw32[0.5][1]:.2f} (rho=0.5) | +/- {c_dw32[1.0][1]:.2f} (rho=1.0)")

    # Reconciled model-dependent additive energy-flow budget for 0-5% O+O
    dlnET05 = oo05_summary['dlnET']
    W2_kin_E = 4.0 * np.log(ce2_L / ce2_R) / dlnET05; W3_kin_E = 4.0 * np.log(ce3_L / ce3_R) / dlnET05
    W2_E_AL = oo05_summary['W2A'] + W2_kin_E; W3_E_AL = oo05_summary['W3A'] + W3_kin_E; dW32_E_AL = W3_E_AL - W2_E_AL
    W2_E_AT = oo05_summary['W2T'] + W2_kin_E; W3_E_AT = oo05_summary['W3T'] + W3_kin_E
    W2_E_CM = oo05_summary['W2C'] + W2_kin_E; W3_E_CM = oo05_summary['W3C'] + W3_kin_E

    W2_op_oo = 4.0 * np.log(k2_KT_pade(G_OO05_L) / k2_KT_pade(G_OO05_R)) / dlnET05
    W3_op_oo = 4.0 * np.log(k3_KT_pade(G_OO05_L) / k3_KT_pade(G_OO05_R)) / dlnET05

    print(f"\n  RECONCILED MODEL-DEPENDENT ENERGY-FLOW BUDGET FOR 0-5% O+O (RHIC 200 GeV -> LHC 5.36 TeV):")
    print(f"    Inputs: eta/s={ETA_S_CAN:.2f} (ghat={G_OO05_R:.2f}->{G_OO05_L:.2f}, Lam_fo={LAM_OO05_R:.2f}->{LAM_OO05_L:.2f}), HotQCD Eq.(16) e(T_c)={E_TC:.4f} GeV/fm^3,")
    print(f"            common dln(dET/deta)={dlnET05:.4f}, Gaussian RTA switch width 0.30*e_fo, MC-Glauber w=0.5 fm.")
    print(f"    Fixed terms: op=({W2_op_oo:+.3f}, {W3_op_oo:+.3f}), geo=({W2_geo_05:+.3f}, {W3_geo_05:+.3f}),")
    print(f"                 EoS_cont=({W2_eos_cont_05:+.3f}, {W3_eos_cont_05:+.3f}) [no T_c fo] vs EoS+fo=({W2_eos_fo_05:+.3f}, {W3_eos_fo_05:+.3f}) [with T_c fo cross-term].")
    print(f"    {'eta_rat':>7} | {'W2_fo':>6} {'W2(cont)':>8} {'W2(EoS+fo)':>10} | {'W3_fo':>6} {'W3(cont)':>8} {'W3(EoS+fo)':>10} | {'dW32(EoS+fo)':>12} {'vs AL':>9}")
    budget_tbl = {}
    for rat in [1.0, 2.0, 3.0, 5.0, 10.0, np.inf]:
        w2f, w3f = (0.0, 0.0) if rat == 1.0 else (fo_scan[rat][2], fo_scan[rat][5])
        w2_c = W2_op_oo + W2_eos_cont_05 + W2_geo_05 + w2f
        w3_c = W3_op_oo + W3_eos_cont_05 + W3_geo_05 + w3f
        w2_f = W2_op_oo + W2_eos_fo_05   + W2_geo_05 + w2f
        w3_f = W3_op_oo + W3_eos_fo_05   + W3_geo_05 + w3f
        dwt = (w3_c - w2_c) if rat == 1.0 else (w3_f - w2_f)
        tens = (dwt - dW32_E_AL) / oo05_summary['edWA']
        budget_tbl[rat] = (w2f, w2_c, w2_f, w3f, w3_c, w3_f, dwt, tens)
        rstr = "1x(no)" if rat == 1.0 else ("inf" if np.isinf(rat) else f"{rat:.0f}x")
        if rat == 1.0:
            print(f"    {rstr:>7} | {w2f:+6.3f} {w2_c:+8.3f}        --- | {w3f:+6.3f} {w3_c:+8.3f}        --- | {w3_c-w2_c:+12.3f} {tens:+8.2f}s")
        else:
            print(f"    {rstr:>7} | {w2f:+6.3f} {w2_c:+8.3f} {w2_f:+10.3f} | {w3f:+6.3f} {w3_c:+8.3f} {w3_f:+10.3f} | {w3_f-w2_f:+12.3f} {tens:+8.2f}s")
    print(f"    EXP (E-wt 0-5%): W2^E = {W2_E_AL:.2f}+/-{oo05_summary['eW2A']:.2f} (AL), {W2_E_AT:.2f} (AT), {W2_E_CM:.2f} (CM)")
    print(f"                     W3^E = {W3_E_AL:.2f}+/-{oo05_summary['eW3A']:.2f} (AL), {W3_E_AT:.2f} (AT), {W3_E_CM:.2f} (CM)")
    print(f"                     dW32^E = {dW32_E_AL:+.2f}+/-{oo05_summary['edWA']:.2f} (AL), {W3_E_AT-W2_E_AT:+.2f} (AT), {W3_E_CM-W2_E_CM:+.2f} (CM)")

    for es_val in [0.12, 0.20]:
        gR_e, gL_e, LR_e, LL_e, w2f_e, w3f_e = fo_etas_sens[es_val]
        w2op_e = 4.0 * np.log(k2_KT_pade(gL_e) / k2_KT_pade(gR_e)) / dlnET05
        w3op_e = 4.0 * np.log(k3_KT_pade(gL_e) / k3_KT_pade(gR_e)) / dlnET05
        w2t_e = w2op_e + w2f_e + W2_eos_fo_05 + W2_geo_05
        w3t_e = w3op_e + w3f_e + W3_eos_fo_05 + W3_geo_05
        print(f"    Sensitivity eta/s={es_val:.2f} (5x, EoS+fo): W2_th={w2t_e:+.2f}, W3_th={w3t_e:+.2f}, dW32_th={w3t_e-w2t_e:+.2f}")

    dln_pb = np.log(1.263); e_pb = 0.044
    W2_pb = 4.0 * np.log(1.030) / dln_pb; eW2_pb = np.hypot(4.0 * 0.006 / dln_pb, W2_pb * e_pb / dln_pb)
    W3_pb = 4.0 * np.log(1.043) / dln_pb; eW3_pb = np.hypot(4.0 * 0.014 / dln_pb, W3_pb * e_pb / dln_pb)
    dln_pa = np.log(1737.0 / 599.0); e_pa = np.hypot(97.0 / 1737.0, 35.0 / 599.0)
    W2_pa = 4.0 * np.log(1.30) / dln_pa; eW2_pa = np.hypot(4.0 * (0.03 / 1.30) / dln_pa, W2_pa * e_pa / dln_pa)
    print(f"  Large-system benchmark:")
    print(f"    Pb+Pb 5.02 vs 2.76 TeV (0-50%): W2={W2_pb:.2f}+/-{eW2_pb:.2f}, W3={W3_pb:.2f}+/-{eW3_pb:.2f}, dW32={W3_pb-W2_pb:+.2f}+/-{np.hypot(4*np.hypot(0.006,0.014)/dln_pb, abs(W3_pb-W2_pb)*e_pb/dln_pb):.2f}")
    print(f"    Pb+Pb 2.76 TeV vs Au+Au 200 GeV: W2={W2_pa:.2f}+/-{eW2_pa:.2f}")

    # ==========================================================================
    # SECTION 6: AUDITED IDENTIFIED-HADRON MODEL TESTS (2610.36237 & HEPData ins2848254)
    # ==========================================================================
    print("\n" + "=" * 94)
    print("SECTION 6: AUDITED IDENTIFIED-HADRON MODEL TESTS (2610.36237 VECTOR PDF & HEPData ins2848254)")
    print("=" * 94)
    print("  (a) ALICE O+O (arXiv:2610.36237 Fig. 2 ROOT vector PDF; 22 marker-obscured K0s/Lambda stat")
    print("      bars bounded strictly by 0 <= stat <= 0.00146). Rejection applies specifically to the")
    print("      fitted parametric Cooper-Frye blast-wave + power-law fragmentation form (Hydro-Frag):")

    comb_bracket = {}
    for fl in ['max=0.00146', 'mid=0.00073', 'min=0.00000']:
        print(f"    [Obscured stat fill: {fl}]")
        hf_u = hf_c = co_u = co_c = 0.0
        for lbl in ['O+O 0-10%', 'O+O 10-40%']:
            for cf_lbl in ['uncorr', 'corr(0.70)']:
                rhf_f, zhf, rhf2_f, zhf2, rc_f, pc = oo_fit_res[(lbl, fl)][cf_lbl]
                print(f"      {lbl:10s} [{cf_lbl:10s}]: HF(8p)={rhf_f:6.2f}/19 ({zhf:5.2f}s) | HF(10p)={rhf2_f:5.2f}/17 ({zhf2:4.2f}s) | Coal(8p)={rc_f:5.2f}/19 (p={pc:.2f}) | dChi2={rhf_f-rc_f:+6.2f}")
                if cf_lbl == 'uncorr': hf_u += rhf_f; co_u += rc_f
                else:                  hf_c += rhf_f; co_c += rc_f
        zu = float(norm.isf(max(chi2_dist.sf(hf_u, 38), 1e-300)))
        zc = float(norm.isf(max(chi2_dist.sf(hf_c, 38), 1e-300)))
        comb_bracket[fl] = (hf_u, zu, hf_c, zc, co_u, float(chi2_dist.sf(co_u, 38)), co_c, float(chi2_dist.sf(co_c, 38)))
        print(f"      COMBINED (38 dof): HF(8p)={hf_u:.2f} ({zu:.2f}s u) / {hf_c:.2f} ({zc:.2f}s c) | Coal(8p)={co_u:.2f} (p={chi2_dist.sf(co_u,38):.2f} u) / {co_c:.2f} (p={chi2_dist.sf(co_c,38):.2f} c) | dChi2={hf_u-co_u:+.2f} (u) / {hf_c-co_c:+.2f} (c)")

    print("\n  (b) Model-independent intermediate-pT (2.2 < pT < 4.5 GeV/c) phi ratios:")
    rat_res = {}
    for lbl, ds in [('O+O 0-10%', DATA_OO_0_10), ('O+O 10-40%', DATA_OO_10_40)]:
        for sp_ref in ['K0s', 'Lambda']:
            rs, es = [], []
            for b in [4, 5, 6, 7]:
                st_r = R_CLIP_OO if np.isnan(ds[sp_ref][b, 2]) else ds[sp_ref][b, 2]
                v_r, e_r = ds[sp_ref][b, 1], np.hypot(st_r, ds[sp_ref][b, 3])
                v_p, e_p = ds['phi'][b, 1], np.hypot(ds['phi'][b, 2], ds['phi'][b, 3])
                r = v_p / v_r; rs.append(r); es.append(r * np.hypot(e_r / v_r, e_p / v_p))
            w = 1.0 / np.array(es)**2; rm = float(np.sum(w * rs) / np.sum(w)); re = float(1.0 / np.sqrt(np.sum(w)))
            z1 = (rm - 1.0) / re
            rat_res[(lbl, sp_ref)] = (rm, re, z1)
            print(f"    {lbl:10s} <v2(phi)/v2({sp_ref:6s})>_(2.2-4.5) = {rm:.4f} +/- {re:.4f} (vs unity: {z1:+.1f} sigma)")

    print("\n  (c) Audit of ALICE Nat. Commun. 2026 (arXiv:2411.09323) using EXACT OFFICIAL HEPData ins2848254 Tables 1-10:")
    for cl in ['full pT (HEPData)', 'pT > 0.45 GeV/c']:
        print(f"    [{cl}]")
        for pn in ['p-Pb HM', 'pp HM']:
            for md in ['ALL 5 (pi,K,K0s,p,Lam)', 'NO pi (K,K0s,p,Lam)']:
                Npt, ndf, rhf_f, rc_f = aud_fit_res[(cl, pn, md)]
                print(f"      {pn:8s} | {md:22s} (N={Npt:2d}, ndf={ndf:2d}): HF={rhf_f:6.2f} ({rhf_f/ndf:5.2f}) | Coal={rc_f:6.2f} ({rc_f/ndf:5.2f}) | dChi2={rhf_f-rc_f:+7.2f}")

    # ==========================================================================
    # SECTION 7: UNIFIED TWO-PARAMETER (ghat, Lambda_fo) PHASE MAP + ASSERTIONS
    # ==========================================================================
    print("\n" + "=" * 94)
    print("SECTION 7: UNIFIED TWO-PARAMETER (ghat, Lambda_fo) COLLISION-CONDITION PHASE MAP")
    print("=" * 94)

    SYSTEMS = [
        ("pp MB/LM 13 TeV",       7.0,    7.4, 0.85),
        ("pp IM (15<=N<25)",     13.0,   14.3, 0.95),
        ("pp HM (<Nch>~35)",     24.0,   27.6, 1.05),
        ("p-Pb HM (<Nch>~35)",   24.0,   27.6, 1.40),
        ("p-Pb 0-5% 5.02 TeV",   45.0,   51.8, 1.50),
        ("d+Au 0-5% 200 GeV",    20.8,   20.3, 1.65),
        ("3He+Au 0-5% 200 GeV",  26.3,   26.7, 1.85),
        ("O+O 30-40% 200 GeV",   20.5,   18.9, 1.59),
        ("O+O 0-5% 200 GeV",     52.9,   48.7, 1.95),
        ("O+O 30-40% 5.36 TeV",  46.7,   52.3, 1.72),
        ("O+O 0-5% 5.36 TeV",   128.2,  143.6, 2.04),
        ("Ne+Ne 0-5% 5.36 TeV", 160.0,  180.0, 2.25),
        ("Au+Au 0-5% 200 GeV",  687.4,  599.0, 4.60),
        ("Pb+Pb 0-5% 2.76 TeV",1601.0, 1737.0, 4.70),
        ("Pb+Pb 0-5% 5.02 TeV",1943.0, 2200.0, 4.75),
    ]

    def classify_regime(g, Lam):
        if g < 1.3:
            return "I (CGC/nonflow)"
        elif g < 2.8 or Lam < 9.0:
            return "II (Partonic kinetic)"
        elif g < 8.0 or Lam < 30.0:
            return "III (v2-fluid / v3-kin)"
        else:
            return "IV (Multi-harm QGP fluid)"

    print(f"  (Canonical eta/s={ETA_S_CAN:.2f}; sensitivity [0.12, 0.20]; exact HotQCD Eq.(16) e(T_c)={E_TC:.4f} GeV/fm^3)")
    print(f"  {'System':<22} | {'dN/deta':>7} {'dET_f':>6} {'R(fm)':>5} | {'ghat':>5} {'[0.20..0.12]':>13} | {'Lam_fo':>6} {'S2':>5} | {'Regime'}")
    for name, dn, det, R_fm in SYSTEMS:
        g_c, Lam_c, _ = solve_ghat_and_Lam(det, R_fm, 0.16)
        g_lo, _, _ = solve_ghat_and_Lam(det, R_fm, 0.20)
        g_hi, _, _ = solve_ghat_and_Lam(det, R_fm, 0.12)
        s2_est = Lam_c / (6.0 + Lam_c)
        reg = classify_regime(g_c, Lam_c)
        print(f"  {name:<22} | {dn:7.1f} {det:6.1f} {R_fm:5.2f} | {g_c:5.2f} [{g_lo:4.2f}..{g_hi:5.2f}] | {Lam_c:6.1f} {s2_est:5.2f} | {reg}")

    # ==========================================================================
    # STRICT SELF-VERIFICATION ASSERTIONS
    # ==========================================================================
    assert abs(P155_T4 - 0.7306) < 0.002 and abs(CS2_TC - 0.1473) < 0.002, "Exact HotQCD Eq.(16) T=155 MeV check failed"
    assert abs(E_TC - 0.3486) < 0.002 and abs(CS2_300 - 0.2823) < 0.002, "Exact HotQCD Eq.(16) energy/300 MeV check failed"
    assert abs(boltz_bench[0.0][0] - 1.0) < 0.02, "Free-streaming energy conservation check failed"
    assert abs(boltz_bench[0.0][1]) < 0.005 and abs(boltz_bench[0.0][2]) < 0.005, "Free-streaming zero-flow check failed"
    assert abs(boltz_bench[1.0][1] / k2_KT_pade(1.0) - 1.0) < 0.03, "Refined Boltzmann k2(1.0) benchmark failed"
    assert abs(boltz_bench[2.0][2] / k3_KT_pade(2.0) - 1.0) < 0.03, "Refined Boltzmann k3(2.0) benchmark failed"
    assert W3_max > 1.20 and g_w3_gt1 > 1.9, "Super-linear W_3 theorem failed"
    assert abs(c3_visc / c2_visc - 2.25) / 2.25 < 0.03, "Acoustic damping 9/4 ratio failed"
    assert g_hyd2_05 < 3.0 and g_hyd3_10 > 10.0, "Two-scale hydrodynamization hierarchy failed"
    assert max_fact_diff < 0.005, f"Freeze-out factorization failed: {max_fact_diff}"
    assert abs(fo_scan[5.0][2] - W2_fo5_ws) / fo_scan[5.0][2] < 0.05, "Profile robustness (n=2) failed"
    assert abs(dec_05[0] - 1.0675) < 0.005, "Continuous HotQCD 0-5% O+O agreement with 2411.19709 Fig. 10a failed"
    assert dec_pe[0] < 1.0 and dec_05[4] > 0.20, "Continuous peripheral sign-flip and EoS x fo cross-term check failed"
    assert W2_geo_05 < -0.15 and abs(W3_geo_05 - W2_geo_05) < 0.05, "Glauber O+O geometry check failed"
    assert abs(dlnET05 - DLNET_05_REF) < 0.002, "Section 2/3/5 common dlnET consistency failed"
    assert budget_tbl[1.0][1] < 0.6 and budget_tbl[5.0][2] > 1.3 and budget_tbl[np.inf][2] > 1.75, "Freeze-out necessity check failed"
    assert 3.0 < covA_res[0.0][2] < 3.3 and 2.1 < covA_res[0.50][2] < 2.4 and 1.7 < covA_res[1.0][2] < 1.95, "Model A covariance range failed"
    assert all(covB_res[r][3] > 0.0 for r in [0.0, 0.25, 0.50, 0.75, 1.0]), "Model B BLUE positive-weights check failed"
    assert 1.95 < covB_res[1.0][2] < 2.15 and 2.35 < covB_res[0.50][2] < 2.55, "Model B BLUE significance range failed"
    assert 3.1 < (c_w22[1.0][0] - 1.0) / c_w22[1.0][1] < 3.4 and 4.3 < (c_w22[0.0][0] - 1.0) / c_w22[0.0][1] < 4.7, "Combined W2{2} range failed"
    assert comb_bracket['max=0.00146'][1] > 10.0 and comb_bracket['max=0.00146'][3] > 10.5, "Conservative Hydro-Frag >10 sigma rejection failed"
    assert comb_bracket['min=0.00000'][5] > 0.50, "Conservative Coal+Frag goodness-of-fit check failed"
    assert rat_res[('O+O 0-10%', 'Lambda')][2] < -7.0 and rat_res[('O+O 10-40%', 'Lambda')][2] < -7.0, "Model-independent phi/Lambda separation failed"
    assert aud_fit_res[('full pT (HEPData)', 'p-Pb HM', 'NO pi (K,K0s,p,Lam)')][2] - aud_fit_res[('full pT (HEPData)', 'p-Pb HM', 'NO pi (K,K0s,p,Lam)')][3] > 140.0, "HEPData ins2848254 p-Pb coalescence preference failed"

    print("\n" + "=" * 94)
    print(f"ALL 24 VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - t_start:.2f}s")
    print("=" * 94)


if __name__ == "__main__":
    main()
