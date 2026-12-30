#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-4406 (PC-004406):
High-bias transport, self-consistent carrier-polariton feedback, and stability
in an Al_{0.24}Ga_{0.76}As tunnel barrier at 300 K.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import multiprocessing as mp
import numpy as np
from scipy.linalg import solve_banded, eig

# =============================================================================
# 1. Exact Physical Constants (CODATA 2018) & Material Parameters (arXiv:2407.00430)
# =============================================================================
HBAR_JS = 1.054571817e-34
M_E_KG = 9.1093837015e-31
E_C = 1.602176634e-19
K_B_JK = 1.380649e-23
EPS0_FM = 8.8541878128e-12
C_MS = 2.99792458e8

HBAR2_OVER_2ME = (HBAR_JS**2 / (2.0 * M_E_KG)) / E_C * 1e18   # 0.0380998212 eV * nm^2
KBT_300 = K_B_JK * 300.0 / E_C                                # 0.0258519910 eV
E_OVER_EPS0_VNM = E_C / (EPS0_FM * 1e-9)                      # 18.09512807 V * nm
HBAR_EVS = HBAR_JS / E_C                                      # 6.58211957e-16 eV * s

# Electronic & electrostatic parameters (arXiv:2407.00430 Sec. III.A)
M_GAAS = 0.063
M_ALGAAS = 0.083
EPS_ST_GAAS = 12.90
EPS_ST_ALGAAS = 12.21
EPS_INF_GAAS = 10.89
EPS_INF_ALGAAS = 10.230
V_BARRIER = 0.30              # eV conduction-band offset
ND_LEAD = 1e18 * 1e-21        # nm^-3 (10^18 cm^-3)
ND_ACCESS = 1e12 * 1e-21      # nm^-3 (10^12 cm^-3)

# Al_{0.24}Ga_{0.76}As LTP parameters (extracted to 6 digits from Fig. 2 of arXiv:2407.00430)
HW_L = 0.0376000              # eV (37.6000 meV)
HW_T = 0.0352688              # eV (35.2688 meV)
HB_BETA_L = 0.004218365       # eV * nm (beta_L = 6.4088e5 cm/s)
EPS_RATIO_C_OVER_INF = 1.2610047
HW_LO_GAAS = 0.03625          # eV (bulk GaAs LO phonon energy)


# =============================================================================
# 2. Fermi-Dirac Integrals, Device Builder & Poisson Operators
# =============================================================================
def fermi_dirac_half_vec(eta):
    eta = np.asarray(eta, dtype=np.float64)
    tmax = np.sqrt(np.maximum(eta, 0.0) + 40.0)
    M = 120
    s = np.linspace(0.0, 1.0, M + 1)[1:-1]
    t = tmax[:, None] * s[None, :]
    dt = tmax / M
    arg = np.clip(t * t - eta[:, None], -60.0, 60.0)
    return (4.0 / np.sqrt(np.pi)) * np.sum((t * t) / (1.0 + np.exp(arg)), axis=1) * dt


def fermi_dirac_mhalf_vec(eta):
    eta = np.asarray(eta, dtype=np.float64)
    tmax = np.sqrt(np.maximum(eta, 0.0) + 40.0)
    M = 120
    s = np.linspace(0.0, 1.0, M + 1)[1:-1]
    t = tmax[:, None] * s[None, :]
    dt = tmax / M
    val0 = 0.5 / (1.0 + np.exp(np.clip(-eta, -60.0, 60.0)))
    arg = np.clip(t * t - eta[:, None], -60.0, 60.0)
    return (2.0 / np.sqrt(np.pi)) * (val0 + np.sum(1.0 / (1.0 + np.exp(arg)), axis=1)) * dt


def inv_fermi_dirac_half_vec(targets):
    targets = np.maximum(np.asarray(targets, dtype=np.float64), 1e-25)
    eta = np.where(
        targets < 0.1,
        np.log(targets),
        np.where(
            targets < 5.0,
            np.log(targets) + 0.35355 * targets,
            (0.75 * np.sqrt(np.pi) * targets) ** (2.0 / 3.0),
        ),
    )
    for _ in range(16):
        f = fermi_dirac_half_vec(eta) - targets
        df = fermi_dirac_mhalf_vec(eta)
        step = f / np.maximum(df, 1e-30)
        eta -= step
        if np.max(np.abs(step)) < 1e-12:
            break
    return eta


def bulk_ef(N_D=ND_LEAD, m_star=M_GAAS, kBT=KBT_300):
    Nc = 2.0 * (m_star * kBT / (4.0 * np.pi * HBAR2_OVER_2ME)) ** 1.5
    eta = inv_fermi_dirac_half_vec(np.array([N_D / Nc]))[0]
    return float(eta * kBT), float(Nc)


def build_device(d_bar=3.0, L_lead=30.0, L_acc=10.0, dz=0.50):
    L_tot = 2.0 * L_lead + 2.0 * L_acc + d_bar
    N = int(round(L_tot / dz))
    z = np.linspace(-0.5 * L_tot + 0.5 * dz, 0.5 * L_tot - 0.5 * dz, N)
    dz_act = float(z[1] - z[0])
    m_arr = np.full(N, M_GAAS)
    eps_arr = np.full(N, EPS_ST_GAAS)
    Ec_arr = np.zeros(N)
    ND_arr = np.full(N, ND_LEAD)
    in_access = np.abs(z) <= (0.5 * d_bar + L_acc)
    in_bar = np.abs(z) <= (0.5 * d_bar)
    ND_arr[in_access] = ND_ACCESS
    m_arr[in_bar] = M_ALGAAS
    eps_arr[in_bar] = EPS_ST_ALGAAS
    Ec_arr[in_bar] = V_BARRIER
    return z, dz_act, m_arr, eps_arr, Ec_arr, ND_arr


def poisson_neumann_matrix(eps_arr, dz):
    N = len(eps_arr)
    inv_dz2 = 1.0 / (dz * dz)
    em = 0.5 * (eps_arr + np.roll(eps_arr, 1))
    em[0] = 0.0
    ep = 0.5 * (eps_arr + np.roll(eps_arr, -1))
    ep[-1] = 0.0
    a = em * inv_dz2
    c = ep * inv_dz2
    b = -(a + c)
    A = np.diag(b) + np.diag(a[1:], -1) + np.diag(c[:-1], 1)
    return A


def solve_poisson_predictor(phi_in, n_negf, eps_arr, m_arr, ND_arr, dz, kBT=KBT_300):
    N = len(phi_in)
    Nc_arr = 2.0 * (m_arr * kBT / (4.0 * np.pi * HBAR2_OVER_2ME)) ** 1.5
    eta0 = inv_fermi_dirac_half_vec(n_negf / Nc_arr)
    inv_dz2 = 1.0 / (dz * dz)
    em = 0.5 * (eps_arr + np.roll(eps_arr, 1))
    em[0] = 0.0
    ep = 0.5 * (eps_arr + np.roll(eps_arr, -1))
    ep[-1] = 0.0
    a = em * inv_dz2
    c = ep * inv_dz2
    b0 = -(a + c)

    dphi = np.zeros(N)
    ab = np.zeros((3, N))
    ab[0, 1:] = c[:-1]
    ab[2, :-1] = a[1:]
    for _ in range(25):
        phi = phi_in + dphi
        eta = eta0 + dphi / kBT
        n_pred = Nc_arr * fermi_dirac_half_vec(eta)
        dn_dphi = Nc_arr * fermi_dirac_mhalf_vec(eta) / kBT
        Aphi = b0 * phi
        Aphi[1:] += a[1:] * phi[:-1]
        Aphi[:-1] += c[:-1] * phi[1:]
        res = Aphi + E_OVER_EPS0_VNM * (ND_arr - n_pred)
        ab[1, :] = b0 - E_OVER_EPS0_VNM * dn_dphi
        step = solve_banded((1, 1), ab, -res)
        dphi += step
        if np.max(np.abs(step)) < 1e-12:
            break
    return phi_in + dphi


# =============================================================================
# 3. Thin-Film LTP Dispersion, Hopfield Coefficients & Rate/FOM Evaluators
# =============================================================================
def ltp_dispersion(q_arr, d_nm):
    x = 0.5 * d_nm * EPS_RATIO_C_OVER_INF
    zeta = np.pi / d_nm
    q = np.asarray(q_arr, dtype=np.float64)
    wSP = np.sqrt((HW_L**2 + q * x * HW_T**2) / (1.0 + q * x))
    wLO = np.sqrt(np.maximum(HW_L**2 - HB_BETA_L**2 * (q**2 + zeta**2), 1e-12))
    Om2 = (2.0 * HB_BETA_L**2 / d_nm**2) * (HW_L**2 - wSP**2) / (wSP * wLO)
    Th2 = 4.0 * Om2
    disc = np.sqrt((wSP**2 - wLO**2) ** 2 + 4.0 * Th2 * wSP * wLO)
    wUP = np.sqrt(0.5 * (wSP**2 + wLO**2 + disc))
    wLP = np.sqrt(0.5 * (wSP**2 + wLO**2 - disc))
    Dw = wSP - wLO
    X2_LP = 0.5 * (1.0 + Dw / np.sqrt(Dw**2 + 4.0 * Th2))
    X2_UP = 1.0 - X2_LP
    Y2_LP = 1.0 - X2_LP
    Y2_UP = 1.0 - X2_UP
    dwSP_dq_eVnm = np.abs(0.5 / wSP * x * (HW_T**2 - HW_L**2) / (1.0 + q * x) ** 2)
    vg_SP_ms = dwSP_dq_eVnm * (E_C / HBAR_JS) * 1e-9
    xi_LP = (vg_SP_ms / C_MS) * Y2_LP
    xi_UP = (vg_SP_ms / C_MS) * Y2_UP
    return {
        "wLO": wLO, "wSP": wSP, "wLP": wLP, "wUP": wUP,
        "X2_LP": X2_LP, "X2_UP": X2_UP, "Y2_LP": Y2_LP, "Y2_UP": Y2_UP,
        "xi_LP": xi_LP, "xi_UP": xi_UP,
    }


def build_k_conv_tensor(k_grid, q_grid, n_theta=28):
    NK = len(k_grid)
    NQ = len(q_grid)
    dk = k_grid[1] - k_grid[0]
    k_max = k_grid[-1]
    wk = k_grid * dk
    wk[0] *= 0.5
    wk[-1] *= 0.5
    th = (np.arange(n_theta) + 0.5) * (np.pi / n_theta)
    dth = np.pi / n_theta
    w_ang = (2.0 * dth) / (4.0 * np.pi * np.pi)

    K_conv = np.zeros((NQ, NK, NK), dtype=np.float64)
    k2 = (k_grid**2)[:, None]
    cth = np.cos(th)[None, :]
    for iq, q in enumerate(q_grid):
        kp = np.sqrt(np.maximum(k2 + q * q - 2.0 * k_grid[:, None] * q * cth, 0.0))
        valid = kp < k_max
        fk = kp / dk
        il0 = np.minimum(fk.astype(np.int64), NK - 2)
        alpha = fk - il0
        w_base = (wk[:, None] * w_ang) * valid
        for ik in range(NK):
            np.add.at(K_conv[iq, ik], il0[ik], w_base[ik] * (1.0 - alpha[ik]))
            np.add.at(K_conv[iq, ik], il0[ik] + 1, w_base[ik] * alpha[ik])
    return K_conv


def compute_ltp_rates_and_fom(A_lt, A_gt, z, dz, d_nm, E_grid, k_grid, q_grid, K_conv, gamma_lo=2.0e11):
    disp = ltp_dispersion(q_grid, d_nm)
    zeta = np.pi / d_nm
    bar_idx = np.where(np.abs(z) <= 0.5 * d_nm)[0]
    u2_bar = np.sin(zeta * (z[bar_idx] + 0.5 * d_nm)) ** 2
    C_loc = (8.0 * d_nm) / (np.pi**2 * dz)
    w_bar = C_loc * u2_bar

    dE = E_grid[1] - E_grid[0]
    NE = len(E_grid)
    NK = len(k_grid)
    NQ = len(q_grid)

    Ag_w = A_gt[bar_idx] * w_bar[:, None, None]
    Al = A_lt[bar_idx]

    hw_min = min(disp["wLP"].min(), disp["wLO"].min())
    hw_max = max(disp["wUP"].max(), disp["wLO"].max())
    s_min = max(1, int(np.floor(hw_min / dE)))
    s_max = int(np.ceil(hw_max / dE)) + 1

    C_in_cache = {}
    C_out_cache = {}
    for s in range(s_min, s_max + 1):
        n_ov = NE - s
        G1 = Ag_w[:, :n_ov, :].reshape(-1, NK)
        G2 = Al[:, s:, :].reshape(-1, NK)
        C_in_cache[s] = (G1.T @ G2) * (dE / (2.0 * np.pi))
        G1o = Ag_w[:, s:, :].reshape(-1, NK)
        G2o = Al[:, :n_ov, :].reshape(-1, NK)
        C_out_cache[s] = (G1o.T @ G2o) * (dE / (2.0 * np.pi))

    q2z2 = q_grid**2 + zeta**2
    AU2 = (E_OVER_EPS0_VNM / (EPS_INF_ALGAAS * d_nm)) * ((HW_L**2 - HW_T**2) / disp["wLO"]) / q2z2

    results = {"q": q_grid, "disp": disp}
    for br in ["LO", "LP", "UP"]:
        hw = disp["w" + br]
        X2 = np.ones(NQ) if br == "LO" else disp["X2_" + br]
        Y2 = np.zeros(NQ) if br == "LO" else disp["Y2_" + br]
        xi = np.zeros(NQ) if br == "LO" else disp["xi_" + br]
        gam_q = gamma_lo * (1.0 - 0.5 * Y2)

        B_in = np.empty(NQ)
        B_out = np.empty(NQ)
        for iq in range(NQ):
            fs = hw[iq] / dE
            s0 = int(np.floor(fs))
            a = fs - s0
            C_in_q = (1.0 - a) * C_in_cache[s0] + a * C_in_cache[s0 + 1]
            C_out_q = (1.0 - a) * C_out_cache[s0] + a * C_out_cache[s0 + 1]
            B_in[iq] = np.sum(K_conv[iq] * C_in_q)
            B_out[iq] = np.sum(K_conv[iq] * C_out_q)

        pref = (2.0 / HBAR_EVS) * AU2 * X2
        G_in = pref * B_in
        G_out = pref * B_out
        N0 = 1.0 / (np.exp(hw / KBT_300) - 1.0)
        gam_eff = gam_q + G_out - G_in
        N_ss = (N0 * gam_q + G_in) / gam_eff
        F1 = N_ss / N0
        G_net_ss = (1.0 + N_ss) * G_in - N_ss * G_out
        Iq_ss = (q_grid / (2.0 * np.pi)) * (hw * E_C) * xi * G_net_ss * 1e18
        F2_ss_all = float(np.trapezoid(Iq_ss, q_grid))
        m25 = q_grid <= 0.25 + 1e-9
        F2_ss_25 = float(np.trapezoid(Iq_ss[m25], q_grid[m25]))
        results[br] = {
            "hw": hw, "X2": X2, "Y2": Y2, "xi": xi, "gam_q": gam_q,
            "G_in": G_in, "G_out": G_out, "gam_eff": gam_eff,
            "N0": N0, "N_ss": N_ss, "F1": F1,
            "F2_ss_all": F2_ss_all, "F2_ss_25": F2_ss_25,
            "min_gam_eff_ratio": float(np.min(gam_eff / gam_q)),
        }
    return results


# =============================================================================
# 4. Exact Variable-Mass Ballistic NEGF + Exact Analytical/FD Jacobian Solver
# =============================================================================
def lead_self_energy_exact(Ez, V_lead, t_lead):
    x = 1.0 - (Ez - V_lead) / (2.0 * t_lead)
    out = np.empty(x.shape, dtype=np.complex128)
    m_hi = x >= 1.0
    m_lo = x <= -1.0
    m_in = ~(m_hi | m_lo)
    out[m_hi] = -t_lead * (x[m_hi] - np.sqrt(x[m_hi] ** 2 - 1.0))
    out[m_lo] = -t_lead * (x[m_lo] + np.sqrt(x[m_lo] ** 2 - 1.0))
    out[m_in] = -t_lead * (x[m_in] + 1j * np.sqrt(1.0 - x[m_in] ** 2))
    return out


def build_ballistic_grids(V_L, V_R, mu_L, mu_R, kBT=KBT_300):
    E_low, E_high = (V_L, V_R) if V_L <= V_R else (V_R, V_L)
    E_top = max(mu_L, mu_R) + 16.0 * kBT
    Ez_list, wE_list = [], []

    def add_sqrt(E0, E1, n):
        if E1 <= E0 + 1e-14:
            return
        u_max = np.sqrt(E1 - E0)
        x, w = np.polynomial.legendre.leggauss(n)
        u = 0.5 * u_max * (x + 1.0)
        Ez_list.append(E0 + u * u)
        wE_list.append(u_max * u * w)

    def add_lin(E0, E1, n):
        if E1 <= E0 + 1e-14:
            return
        x, w = np.polynomial.legendre.leggauss(n)
        Ez_list.append(0.5 * (E1 - E0) * x + 0.5 * (E1 + E0))
        wE_list.append(0.5 * (E1 - E0) * w)

    if E_high - E_low > 1e-9:
        E_s1 = min(E_low + 0.08, E_high)
        add_sqrt(E_low, E_s1, 18)
        if E_high > E_s1 + 1e-12:
            add_lin(E_s1, E_high, 36)
    E_s2 = min(E_high + 0.12, E_top)
    add_sqrt(E_high, E_s2, 24)
    if E_top > E_s2 + 1e-12:
        add_lin(E_s2, E_top, 24)
    Ez = np.concatenate(Ez_list)
    wE = np.concatenate(wE_list)

    Ep_top = max(0.25, max(mu_L, mu_R) - E_low) + 16.0 * kBT
    x1, w1 = np.polynomial.legendre.leggauss(12)
    x2, w2 = np.polynomial.legendre.leggauss(6)
    Ep = np.concatenate([0.5 * 0.18 * (x1 + 1.0), 0.18 + 0.5 * (Ep_top - 0.18) * (x2 + 1.0)])
    wP = np.concatenate([0.5 * 0.18 * w1, 0.5 * (Ep_top - 0.18) * w2])
    return Ez, wE, Ep, wP


def ballistic_n_J_and_dn_dphi(V_tot, m_arr, dz, mu_L, mu_R, kBT, Ez, wE, Ep, wP, compute_jac=False):
    """Fully batched (NE*NP, N) variable-mass ballistic NEGF + rank-1 BLAS analytical Jacobian."""
    N = len(V_tot)
    NE = len(Ez)
    NP = len(Ep)
    t_off = 2.0 * HBAR2_OVER_2ME / ((m_arr[:-1] + m_arr[1:]) * dz * dz)
    t_L = HBAR2_OVER_2ME / (m_arr[0] * dz * dz)
    t_R = HBAR2_OVER_2ME / (m_arr[-1] * dz * dz)
    H0 = np.empty(N)
    H0[0] = t_L + t_off[0] + V_tot[0]
    H0[1:-1] = t_off[:-1] + t_off[1:] + V_tot[1:-1]
    H0[-1] = t_off[-1] + t_R + V_tot[-1]
    m_lead = m_arr[0]
    mass_shift = (m_lead / m_arr) - 1.0
    pref_2d = m_lead / (4.0 * np.pi * HBAR2_OVER_2ME)

    sigL = lead_self_energy_exact(Ez, V_tot[0], t_L)
    sigR = lead_self_energy_exact(Ez, V_tot[-1], t_R)
    gamL = np.maximum(-2.0 * sigL.imag, 0.0)
    gamR = np.maximum(-2.0 * sigR.imag, 0.0)

    E_tot = Ez[:, None] + Ep[None, :]
    fL = 1.0 / (1.0 + np.exp(np.clip((E_tot - mu_L) / kBT, -50.0, 50.0)))
    fR = 1.0 / (1.0 + np.exp(np.clip((E_tot - mu_R) / kBT, -50.0, 50.0)))

    # Keep only active (Ez, Ep) pairs with non-negligible Fermi occupation and open lead channels
    wt2 = (wE[:, None] * wP[None, :]) * (pref_2d / (2.0 * np.pi))
    wL2 = wt2 * gamL[:, None] * fL
    wR2 = wt2 * gamR[:, None] * fR
    active = (wL2 + wR2) > 1e-22
    ie_idx, ip_idx = np.where(active)
    M = len(ie_idx)

    Ez_a = Ez[ie_idx]
    Ep_a = Ep[ip_idx]
    wL = wL2[ie_idx, ip_idx]
    wR = wR2[ie_idx, ip_idx]
    wt_a = wt2[ie_idx, ip_idx]

    diag = (Ez_a[:, None] - H0[None, :] - Ep_a[:, None] * mass_shift[None, :]).astype(np.complex128)
    diag[:, 0] -= sigL[ie_idx]
    diag[:, -1] -= sigR[ie_idx]

    dL = np.empty((M, N), dtype=np.complex128)
    dL[:, 0] = diag[:, 0]
    for i in range(1, N):
        dL[:, i] = diag[:, i] - (t_off[i - 1] ** 2) / dL[:, i - 1]

    dR = np.empty((M, N), dtype=np.complex128)
    dR[:, -1] = diag[:, -1]
    for i in range(N - 2, -1, -1):
        dR[:, i] = diag[:, i] - (t_off[i] ** 2) / dR[:, i + 1]

    G_col0 = np.empty((M, N), dtype=np.complex128)
    G_col0[:, 0] = 1.0 / dR[:, 0]
    for i in range(1, N):
        G_col0[:, i] = G_col0[:, i - 1] * (t_off[i - 1] / dR[:, i])

    G_colN = np.empty((M, N), dtype=np.complex128)
    G_colN[:, -1] = 1.0 / dL[:, -1]
    for i in range(N - 2, -1, -1):
        G_colN[:, i] = G_colN[:, i + 1] * (t_off[i] / dL[:, i])

    n_acc = (wL @ (G_col0.real**2 + G_col0.imag**2)) + (wR @ (G_colN.real**2 + G_colN.imag**2))
    T_E = gamL[ie_idx] * gamR[ie_idx] * (G_col0[:, -1].real**2 + G_col0[:, -1].imag**2)
    J_acc = float(np.sum(wt_a * T_E * (fR[ie_idx, ip_idx] - fL[ie_idx, ip_idx])))

    n_z = (2.0 / dz) * n_acc
    J_Acm2 = (2.0 * E_C * E_C / HBAR_JS) * 1e14 * J_acc

    if not compute_jac:
        return n_z, float(J_Acm2)

    inv_g0N = 1.0 / np.where(np.abs(G_col0[:, -1]) > 1e-300, G_col0[:, -1], 1.0)
    valid = (np.abs(G_col0[:, -1]) > 1e-300).astype(np.float64)
    wL_v = wL * valid
    wR_v = wR * valid

    A_u0 = (wL_v * inv_g0N)[:, None] * (G_col0.conj() * G_colN)
    B_u0 = G_col0 * G_col0
    A_l0 = (wL_v * inv_g0N)[:, None] * (G_col0.real**2 + G_col0.imag**2)
    B_l0 = G_colN * G_col0

    A_uN = (wR_v * inv_g0N)[:, None] * (G_colN.real**2 + G_colN.imag**2)
    A_lN = (wR_v * inv_g0N)[:, None] * (G_colN.conj() * G_col0)
    B_lN = G_colN * G_colN

    M_u = -2.0 * np.real(A_u0.T @ B_u0 + A_uN.T @ B_l0)
    M_l = -2.0 * np.real(A_l0.T @ B_l0 + A_lN.T @ B_lN)
    dn_dphi = (2.0 / dz) * (np.triu(M_u) + np.tril(M_l, -1))
    return n_z, float(J_Acm2), dn_dphi


def exact_ballistic_n_and_jac(phi, Ec_arr, m_arr, dz, mu_L, mu_R, kBT=KBT_300):
    V_tot = Ec_arr - phi
    Ez, wE, Ep, wP = build_ballistic_grids(V_tot[0], V_tot[-1], mu_L, mu_R, kBT)
    n, Jc, dn_dphi = ballistic_n_J_and_dn_dphi(V_tot, m_arr, dz, mu_L, mu_R, kBT, Ez, wE, Ep, wP, compute_jac=True)
    eps = 1e-6
    N = len(phi)
    for j in (0, N - 1):
        pp = phi.copy(); pp[j] += eps
        pm = phi.copy(); pm[j] -= eps
        Vtp = Ec_arr - pp; Vtm = Ec_arr - pm
        np_, _ = ballistic_n_J_and_dn_dphi(Vtp, m_arr, dz, mu_L, mu_R, kBT, *build_ballistic_grids(Vtp[0], Vtp[-1], mu_L, mu_R, kBT))
        nm_, _ = ballistic_n_J_and_dn_dphi(Vtm, m_arr, dz, mu_L, mu_R, kBT, *build_ballistic_grids(Vtm[0], Vtm[-1], mu_L, mu_R, kBT))
        dn_dphi[:, j] = (np_ - nm_) / (2.0 * eps)
    return n, Jc, dn_dphi


def ballistic_newton_solve(phi_init, V_bias, Ec_arr, m_arr, ND_arr, dz, A, EF, tol=1e-9, max_iter=18):
    mu_L = EF
    mu_R = EF + V_bias
    phi = phi_init.copy()
    for it in range(max_iter):
        n, Jc, dn_dphi = exact_ballistic_n_and_jac(phi, Ec_arr, m_arr, dz, mu_L, mu_R, KBT_300)
        F = A @ phi + E_OVER_EPS0_VNM * (ND_arr - n)
        res = float(np.max(np.abs(F)))
        J_sp = A - E_OVER_EPS0_VNM * dn_dphi
        if res < tol:
            break
        step = np.linalg.solve(J_sp, -F)
        max_s = float(np.max(np.abs(step)))
        alpha = min(1.0, 0.04 / max_s) if max_s > 0.04 else 1.0
        normF = float(np.linalg.norm(F))
        for _ in range(5):
            phi_try = phi + alpha * step
            Vt = Ec_arr - phi_try
            n_try, _ = ballistic_n_J_and_dn_dphi(Vt, m_arr, dz, mu_L, mu_R, KBT_300, *build_ballistic_grids(Vt[0], Vt[-1], mu_L, mu_R, KBT_300))
            F_try = A @ phi_try + E_OVER_EPS0_VNM * (ND_arr - n_try)
            if np.linalg.norm(F_try) < normF:
                phi = phi_try
                break
            alpha *= 0.5
        else:
            phi = phi + alpha * step
    n, Jc, dn_dphi = exact_ballistic_n_and_jac(phi, Ec_arr, m_arr, dz, mu_L, mu_R, KBT_300)
    F = A @ phi + E_OVER_EPS0_VNM * (ND_arr - n)
    J_sp = A - E_OVER_EPS0_VNM * dn_dphi
    return phi, n, Jc, J_sp, float(np.max(np.abs(F))), it + 1


# =============================================================================
# 5. Cache-Contiguous Pure-NumPy O(N) RGF + Coupled SCBA-LTP-Poisson Engine
# =============================================================================
def lead_self_energy_damped(Ez, V_lead, t_lead, eta_c=1.5e-3):
    z = 1.0 - (Ez + 1j * eta_c - V_lead) / (2.0 * t_lead)
    sq = np.sqrt(z * z - 1.0 + 0.0j)
    r_minus = z - sq
    r_plus = z + sq
    use_minus = (r_minus.real**2 + r_minus.imag**2) <= (r_plus.real**2 + r_plus.imag**2)
    eika = np.where(use_minus, r_minus, r_plus)
    return -t_lead * eika


def rgf_sweep_damped(V_tot, m_arr, dz, mu_L, mu_R, kBT, E_grid, k_grid, sig_lt_scat, sig_gt_scat, eta_c=1.5e-3, eta_floor=1e-7, compute_J=True):
    N = len(V_tot)
    NE = len(E_grid)
    NK = len(k_grid)
    dE = E_grid[1] - E_grid[0]
    dk = k_grid[1] - k_grid[0]

    t_off = 2.0 * HBAR2_OVER_2ME / ((m_arr[:-1] + m_arr[1:]) * dz * dz)
    t_L = HBAR2_OVER_2ME / (m_arr[0] * dz * dz)
    t_R = HBAR2_OVER_2ME / (m_arr[-1] * dz * dz)
    H0 = np.empty(N)
    H0[0] = t_L + t_off[0] + V_tot[0]
    H0[1:-1] = t_off[:-1] + t_off[1:] + V_tot[1:-1]
    H0[-1] = t_off[-1] + t_R + V_tot[-1]
    m_lead = m_arr[0]
    mass_shift = (m_lead / m_arr) - 1.0

    Ep = (HBAR2_OVER_2ME / m_lead) * (k_grid**2)
    Ez = E_grid[:, None] - Ep[None, :]
    sigL = lead_self_energy_damped(Ez, V_tot[0], t_L, eta_c)
    sigR = lead_self_energy_damped(Ez, V_tot[-1], t_R, eta_c)
    gamL = np.maximum(-2.0 * sigL.imag, 0.0)
    gamR = np.maximum(-2.0 * sigR.imag, 0.0)

    fL = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_L) / kBT, -50.0, 50.0)))[:, None]
    fR = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_R) / kBT, -50.0, 50.0)))[:, None]

    gL = np.empty((N, NE, NK), dtype=np.complex128)
    aL_lt = np.empty((N, NE, NK), dtype=np.float64)
    aL_gt = np.empty((N, NE, NK), dtype=np.float64)

    slt0 = sig_lt_scat[0]
    sgt0 = sig_gt_scat[0]
    d0 = (Ez - H0[0] - Ep[None, :] * mass_shift[0]) - sigL + 0.5j * (slt0 + sgt0 + eta_floor)
    g0 = 1.0 / d0
    gL[0] = g0
    ag0 = g0.real * g0.real + g0.imag * g0.imag
    aL_lt[0] = ag0 * (slt0 + gamL * fL)
    aL_gt[0] = ag0 * (sgt0 + gamL * (1.0 - fL))

    for i in range(1, N):
        t2 = t_off[i - 1] * t_off[i - 1]
        slt_i = sig_lt_scat[i]
        sgt_i = sig_gt_scat[i]
        di = (Ez - H0[i]) + 0.5j * (slt_i + sgt_i + eta_floor)
        if mass_shift[i] != 0.0:
            di = di - Ep[None, :] * mass_shift[i]
        if i == N - 1:
            di = di - sigR
        gi = 1.0 / (di - t2 * gL[i - 1])
        gL[i] = gi
        agi = gi.real * gi.real + gi.imag * gi.imag
        if i == N - 1:
            aL_lt[i] = agi * (slt_i + gamR * fR + t2 * aL_lt[i - 1])
            aL_gt[i] = agi * (sgt_i + gamR * (1.0 - fR) + t2 * aL_gt[i - 1])
        else:
            aL_lt[i] = agi * (slt_i + t2 * aL_lt[i - 1])
            aL_gt[i] = agi * (sgt_i + t2 * aL_gt[i - 1])

    A_lt = np.empty((N, NE, NK), dtype=np.float64)
    A_gt = np.empty((N, NE, NK), dtype=np.float64)
    GR_next = gL[N - 1]
    Alt_next = aL_lt[N - 1]
    Agt_next = aL_gt[N - 1]
    A_lt[N - 1] = Alt_next
    A_gt[N - 1] = Agt_next

    wE = np.full(NE, dE); wE[0] *= 0.5; wE[-1] *= 0.5
    wk = k_grid * dk; wk[0] *= 0.5; wk[-1] *= 0.5
    W2 = wE[:, None] * wk[None, :]

    J_z = np.zeros(N - 1, dtype=np.float64)
    for i in range(N - 2, -1, -1):
        t2 = t_off[i] * t_off[i]
        gi = gL[i]
        if compute_J:
            J_z[i] = 2.0 * t2 * np.sum(W2 * (aL_lt[i] * (-GR_next.imag) - (-gi.imag) * Alt_next))
        gi_GR = gi * GR_next
        GR_cur = gi + t2 * gi * gi_GR
        agi = gi.real * gi.real + gi.imag * gi.imag
        re_p = gi_GR.real
        Alt_cur = aL_lt[i] + t2 * (agi * Alt_next + 2.0 * aL_lt[i] * re_p)
        Agt_cur = aL_gt[i] + t2 * (agi * Agt_next + 2.0 * aL_gt[i] * re_p)
        A_lt[i] = Alt_cur
        A_gt[i] = Agt_cur
        GR_next = GR_cur
        Alt_next = Alt_cur
        Agt_next = Agt_cur

    pref_n = (2.0 / dz) / (4.0 * np.pi * np.pi)
    n_z = (A_lt.reshape(N, NE * NK) @ W2.ravel()) * pref_n
    pref_J_Acm2 = (2.0 * E_C / HBAR_JS) * (E_C / (2.0 * np.pi)) * (1e18 / (2.0 * np.pi)) * 1e-4
    return A_lt, A_gt, n_z, -J_z * pref_J_Acm2


def build_mode_weighted_ltp_kernels(k_grid, zeta, q_grid, N_eff_q, n_theta=24):
    dk = k_grid[1] - k_grid[0]
    wl = k_grid * dk
    wl[0] *= 0.5; wl[-1] *= 0.5
    th = (np.arange(n_theta) + 0.5) * (np.pi / n_theta)
    dth = np.pi / n_theta
    k2 = (k_grid**2)[:, None, None]
    l2 = (k_grid**2)[None, :, None]
    kl = (k_grid[:, None] * k_grid[None, :])[:, :, None]
    q_mat = np.sqrt(np.maximum(k2 + l2 - 2.0 * kl * np.cos(th)[None, None, :], 0.0))
    geom = 1.0 / (q_mat * q_mat + zeta * zeta)
    N_interp = np.interp(q_mat, q_grid, N_eff_q, left=N_eff_q[0], right=N_eff_q[-1])
    w_th = (2.0 * dth) / (4.0 * np.pi * np.pi)
    W_abs = np.sum(geom * N_interp, axis=2) * w_th * wl[None, :]
    W_em = np.sum(geom * (N_interp + 1.0), axis=2) * w_th * wl[None, :]
    return W_abs, W_em


def build_gaas_kernel(k_grid, q0_gaas=0.25):
    dk = k_grid[1] - k_grid[0]
    k2 = (k_grid**2)[:, None]
    l2 = (k_grid**2)[None, :]
    wl = k_grid * dk
    wl[0] *= 0.5; wl[-1] *= 0.5
    s_g = k2 + l2 + q0_gaas**2
    disc_g = np.sqrt(np.maximum(s_g**2 - 4.0 * k2 * l2, 1e-30))
    return (wl[None, :] / (2.0 * np.pi)) / disc_g


def compute_scba_se_coupled(A_lt, A_gt, bar_weight, W_ltp_abs_T, W_ltp_em_T, ie_ltp, C_ltp, gaas_weight, W_gaas_T, ie_ga, N_ga, C_gaas):
    N, NE, NK = A_lt.shape
    sig_lt = np.zeros((N, NE, NK), dtype=np.float64)
    sig_gt = np.zeros((N, NE, NK), dtype=np.float64)

    b_idx = np.where(bar_weight > 0.0)[0]
    if len(b_idx) > 0 and C_ltp > 0.0:
        wb = (C_ltp * bar_weight[b_idx])[:, None, None]
        sig_lt[b_idx, ie_ltp:, :] += wb * (A_lt[b_idx, :-ie_ltp, :] @ W_ltp_abs_T)
        sig_gt[b_idx, ie_ltp:, :] += wb * (A_gt[b_idx, :-ie_ltp, :] @ W_ltp_em_T)
        sig_lt[b_idx, :-ie_ltp, :] += wb * (A_lt[b_idx, ie_ltp:, :] @ W_ltp_em_T)
        sig_gt[b_idx, :-ie_ltp, :] += wb * (A_gt[b_idx, ie_ltp:, :] @ W_ltp_abs_T)

    g_idx = np.where(gaas_weight > 0.0)[0]
    if len(g_idx) > 0 and C_gaas > 0.0:
        M_lt = A_lt[g_idx] @ W_gaas_T
        M_gt = A_gt[g_idx] @ W_gaas_T
        wg = (C_gaas * gaas_weight[g_idx])[:, None, None]
        sig_lt[g_idx, ie_ga:, :] += wg * N_ga * M_lt[:, :-ie_ga, :]
        sig_gt[g_idx, ie_ga:, :] += wg * (N_ga + 1.0) * M_gt[:, :-ie_ga, :]
        sig_lt[g_idx, :-ie_ga, :] += wg * (N_ga + 1.0) * M_lt[:, ie_ga:, :]
        sig_gt[g_idx, :-ie_ga, :] += wg * N_ga * M_gt[:, ie_ga:, :]

    return sig_lt, sig_gt


def solve_coupled_scba_point(
    d_bar, V_bias, phi_init=None,
    L_lead=30.0, dz=0.50, n_div_lo=8, NK=36, k_max=1.6,
    eta_c=1.5e-3, q0_gaas=0.25, gamma_lo=2.0e11,
    use_gaas=True, use_taper=True, use_ltp_feedback=True,
    tol_phi=1e-6, tol_sig=1e-6, max_outer=18, n_polish=12
):
    z, dz_act, m_arr, eps_arr, Ec_arr, ND_arr = build_device(d_bar=d_bar, L_lead=L_lead, L_acc=10.0, dz=dz)
    N = len(z)
    EF, _ = bulk_ef()
    mu_L = EF
    mu_R = EF + V_bias

    bar_mask = np.abs(z) <= 0.5 * d_bar
    bar_weight = np.zeros(N)
    bar_weight[bar_mask] = np.sin(np.pi / d_bar * (z[bar_mask] + 0.5 * d_bar)) ** 2
    C_loc_bar = (8.0 * d_bar) / (np.pi**2 * dz_act)
    C_ltp = (E_OVER_EPS0_VNM / (EPS_INF_ALGAAS * d_bar)) * ((HW_L**2 - HW_T**2) / HW_L) * C_loc_bar

    gaas_weight = np.zeros(N)
    if use_gaas:
        if use_taper:
            for i in range(N):
                if not bar_mask[i]:
                    az = abs(z[i])
                    if az <= 0.5 * d_bar + 15.0:
                        gaas_weight[i] = 1.0
                    elif az <= 0.5 * d_bar + 25.0:
                        t = (az - (0.5 * d_bar + 15.0)) / 10.0
                        gaas_weight[i] = 0.5 * (1.0 + np.cos(np.pi * t))
        else:
            gaas_weight[~bar_mask] = 1.0

    C_gaas = ((0.5 * E_OVER_EPS0_VNM * HW_LO_GAAS / dz_act) * (1.0 / EPS_INF_GAAS - 1.0 / EPS_ST_GAAS)) if use_gaas else 0.0
    N_gaas = 1.0 / (np.exp(HW_LO_GAAS / KBT_300) - 1.0)
    N_ltp0 = 1.0 / (np.exp(HW_L / KBT_300) - 1.0)

    dE = HW_LO_GAAS / n_div_lo
    E_min = -0.08
    E_max = mu_R + 0.30
    NE = int(round((E_max - E_min) / dE)) + 1
    E_grid = E_min + np.arange(NE) * dE
    k_grid = np.linspace(0.0, k_max, NK)
    q_grid = np.linspace(0.01, 2.0, 80)
    K_conv = build_k_conv_tensor(k_grid, q_grid, n_theta=28)

    ie_ga = n_div_lo
    ie_ltp = int(round(HW_L / dE))
    zeta = np.pi / d_bar

    W_gaas_T = build_gaas_kernel(k_grid, q0_gaas=q0_gaas).T.copy()
    N_eff_q = np.full(len(q_grid), N_ltp0)
    W_abs, W_em = build_mode_weighted_ltp_kernels(k_grid, zeta, q_grid, N_eff_q)
    W_abs_T = W_abs.T.copy()
    W_em_T = W_em.T.copy()

    if phi_init is None:
        phi = np.where(z < -12.0, 0.0, np.where(z > 12.0, -V_bias, -V_bias * (z + 12.0) / 24.0))
    else:
        phi = phi_init.copy()

    sig_lt = np.zeros((N, NE, NK), dtype=np.float64)
    sig_gt = np.zeros((N, NE, NK), dtype=np.float64)

    X_hist, F_hist = [], []
    p_err = 1.0; s_err = 1.0; n_err = 1.0
    for outer in range(max_outer):
        V_tot = Ec_arr - phi
        n_in = 8 if outer == 0 else 4
        for _ in range(n_in):
            A_lt, A_gt, n_z, _ = rgf_sweep_damped(V_tot, m_arr, dz_act, mu_L, mu_R, KBT_300, E_grid, k_grid, sig_lt, sig_gt, eta_c=eta_c, compute_J=False)
            slt_n, sgt_n = compute_scba_se_coupled(A_lt, A_gt, bar_weight, W_abs_T, W_em_T, ie_ltp, C_ltp, gaas_weight, W_gaas_T, ie_ga, N_gaas, C_gaas)
            s_err = max(float(np.max(np.abs(slt_n - sig_lt))), float(np.max(np.abs(sgt_n - sig_gt))))
            sig_lt = 0.5 * sig_lt + 0.5 * slt_n
            sig_gt = 0.5 * sig_gt + 0.5 * sgt_n
            if s_err < tol_sig:
                break

        if use_ltp_feedback and (outer == 0 or outer % 3 == 2):
            ltp_cur = compute_ltp_rates_and_fom(A_lt, A_gt, z, dz_act, d_bar, E_grid, k_grid, q_grid, K_conv, gamma_lo=gamma_lo)
            N_lp = np.clip(ltp_cur["LP"]["N_ss"], 0.0, 50.0)
            N_up = np.clip(ltp_cur["UP"]["N_ss"], 0.0, 50.0)
            N_new_q = ltp_cur["LP"]["X2"] * N_lp + ltp_cur["UP"]["X2"] * N_up
            n_err = float(np.max(np.abs(N_new_q - N_eff_q)))
            N_eff_q = 0.5 * N_eff_q + 0.5 * N_new_q
            W_abs, W_em = build_mode_weighted_ltp_kernels(k_grid, zeta, q_grid, N_eff_q)
            W_abs_T = W_abs.T.copy()
            W_em_T = W_em.T.copy()
        elif not use_ltp_feedback:
            n_err = 0.0

        phi_out = solve_poisson_predictor(phi, n_z, eps_arr, m_arr, ND_arr, dz_act, KBT_300)
        g = phi_out - phi
        p_err = float(np.max(np.abs(g)))
        if p_err < tol_phi and s_err < tol_sig * 5.0 and n_err < 1e-4:
            phi = phi_out
            break
        X_hist.append(phi.copy())
        F_hist.append(g.copy())
        if len(X_hist) > 6:
            X_hist.pop(0)
            F_hist.pop(0)
        if len(X_hist) >= 2:
            dF = np.column_stack([F_hist[j + 1] - F_hist[j] for j in range(len(X_hist) - 1)])
            dX = np.column_stack([X_hist[j + 1] - X_hist[j] for j in range(len(X_hist) - 1)])
            coef, _, _, _ = np.linalg.lstsq(dF, F_hist[-1], rcond=1e-9)
            phi_aa = (X_hist[-1] + F_hist[-1]) - (dX + dF) @ coef
            phi = phi_aa if np.max(np.abs(phi_aa - phi)) < 0.08 else phi + 0.4 * g
        else:
            phi = phi_out

    V_tot = Ec_arr - phi
    for _ in range(n_polish):
        A_lt, A_gt, n_z, _ = rgf_sweep_damped(V_tot, m_arr, dz_act, mu_L, mu_R, KBT_300, E_grid, k_grid, sig_lt, sig_gt, eta_c=eta_c, compute_J=False)
        slt_n, sgt_n = compute_scba_se_coupled(A_lt, A_gt, bar_weight, W_abs_T, W_em_T, ie_ltp, C_ltp, gaas_weight, W_gaas_T, ie_ga, N_gaas, C_gaas)
        s_err = max(float(np.max(np.abs(slt_n - sig_lt))), float(np.max(np.abs(sgt_n - sig_gt))))
        sig_lt = 0.5 * sig_lt + 0.5 * slt_n
        sig_gt = 0.5 * sig_gt + 0.5 * sgt_n
        if s_err < tol_sig:
            break
    A_lt, A_gt, n_z, J_z = rgf_sweep_damped(V_tot, m_arr, dz_act, mu_L, mu_R, KBT_300, E_grid, k_grid, sig_lt, sig_gt, eta_c=eta_c, compute_J=True)
    ltp = compute_ltp_rates_and_fom(A_lt, A_gt, z, dz_act, d_bar, E_grid, k_grid, q_grid, K_conv, gamma_lo=gamma_lo)

    em = 0.5 * (eps_arr[1:-1] + eps_arr[:-2])
    ep = 0.5 * (eps_arr[1:-1] + eps_arr[2:])
    p_res = float(np.max(np.abs((em * (phi[:-2] - phi[1:-1]) + ep * (phi[2:] - phi[1:-1])) / dz_act**2 + E_OVER_EPS0_VNM * (ND_arr[1:-1] - n_z[1:-1]))))

    return {
        "z": z, "dz": dz_act, "phi": phi, "n": n_z, "J_z": J_z, "J": float(np.mean(J_z)),
        "J_cons_pct": float((J_z.max() - J_z.min()) / max(abs(J_z.mean()), 1e-12) * 100.0),
        "outer": outer + 1, "p_err": p_err, "s_err": s_err, "p_res": p_res,
        "ltp": ltp, "sig_lt": sig_lt, "sig_gt": sig_gt, "E_grid": E_grid, "k_grid": k_grid,
        "Ec_arr": Ec_arr, "m_arr": m_arr, "eps_arr": eps_arr, "ND_arr": ND_arr,
        "bar_weight": bar_weight, "gaas_weight": gaas_weight,
        "W_abs_T": W_abs_T, "W_em_T": W_em_T, "W_gaas_T": W_gaas_T,
        "ie_ltp": ie_ltp, "ie_ga": ie_ga, "C_ltp": C_ltp, "C_gaas": C_gaas, "N_gaas": N_gaas,
        "eta_c": eta_c, "mu_L": mu_L, "mu_R": mu_R,
    }


# =============================================================================
# 6. Parallel Zero-Copy Workers for Phase A / Phase B / Phase C (SCBA Jacobians)
# =============================================================================
_JAC_STATES = {}


def _scba_jac_col_batch(task):
    tag, j = task
    (phi, Ec_arr, m_arr, dz, mu_L, mu_R, E_grid, k_grid, sig_lt0, sig_gt0,
     bar_weight, W_abs_T, W_em_T, ie_ltp, C_ltp, gaas_weight, W_gaas_T, ie_ga, N_gaas, C_gaas, eta_c, eps, n_scba) = _JAC_STATES[tag]
    ns = []
    for sgn in (+1.0, -1.0):
        ph = phi.copy()
        ph[j] += sgn * eps
        Vt = Ec_arr - ph
        slt = sig_lt0.copy()
        sgt = sig_gt0.copy()
        for _ in range(n_scba):
            Alt, Agt, _, _ = rgf_sweep_damped(Vt, m_arr, dz, mu_L, mu_R, KBT_300, E_grid, k_grid, slt, sgt, eta_c=eta_c, compute_J=False)
            slt_n, sgt_n = compute_scba_se_coupled(Alt, Agt, bar_weight, W_abs_T, W_em_T, ie_ltp, C_ltp, gaas_weight, W_gaas_T, ie_ga, N_gaas, C_gaas)
            err = max(float(np.max(np.abs(slt_n - slt))), float(np.max(np.abs(sgt_n - sgt))))
            slt = 0.5 * slt + 0.5 * slt_n
            sgt = 0.5 * sgt + 0.5 * sgt_n
            if err < 1e-7:
                break
        _, _, nz, _ = rgf_sweep_damped(Vt, m_arr, dz, mu_L, mu_R, KBT_300, E_grid, k_grid, slt, sgt, eta_c=eta_c, compute_J=False)
        ns.append(nz)
    return tag, j, (ns[0] - ns[1]) / (2.0 * eps)


def compute_scba_jacobians_batch(sol_map, eps=1e-4, n_scba=2):
    """Evaluate exact N x N SCBA-Poisson Jacobians for multiple states in one parallel fork pool."""
    global _JAC_STATES
    _JAC_STATES = {}
    tasks = []
    dn_maps = {}
    for tag, sol in sol_map.items():
        N = len(sol["phi"])
        dn_maps[tag] = np.empty((N, N), dtype=np.float64)
        _JAC_STATES[tag] = (
            sol["phi"], sol["Ec_arr"], sol["m_arr"], sol["dz"], sol["mu_L"], sol["mu_R"],
            sol["E_grid"], sol["k_grid"], sol["sig_lt"], sol["sig_gt"],
            sol["bar_weight"], sol["W_abs_T"], sol["W_em_T"], sol["ie_ltp"], sol["C_ltp"],
            sol["gaas_weight"], sol["W_gaas_T"], sol["ie_ga"], sol["N_gaas"], sol["C_gaas"], sol["eta_c"], eps, n_scba,
        )
        for j in range(N):
            tasks.append((tag, j))

    n_workers = min(64, os.cpu_count() or 1)
    if n_workers > 1 and "fork" in mp.get_all_start_methods():
        ctx = mp.get_context("fork")
        with ctx.Pool(processes=n_workers) as pool:
            for tag, j, col in pool.map(_scba_jac_col_batch, tasks):
                dn_maps[tag][:, j] = col
    else:
        for t in tasks:
            tag, j, col = _scba_jac_col_batch(t)
            dn_maps[tag][:, j] = col

    out = {}
    for tag, sol in sol_map.items():
        A = poisson_neumann_matrix(sol["eps_arr"], sol["dz"])
        J_scba = A - E_OVER_EPS0_VNM * dn_maps[tag]
        vals, vecs = eig(J_scba)
        idx = np.argsort(-vals.real)
        vals = vals[idx]
        vecs = vecs[:, idx]
        n_pos = int(np.sum(vals.real > 1e-6))
        out[tag] = (vals, vecs, n_pos)
    return out


def _run_ballistic_sweep(args):
    d_bar, Vs_bal, EF = args
    z, dz, m_arr, eps_arr, Ec_arr, ND_arr = build_device(d_bar=d_bar, L_lead=30.0, L_acc=10.0, dz=0.50)
    A = poisson_neumann_matrix(eps_arr, dz)
    phi_prev = None
    phi_prev2 = None
    V_prev = 0.0
    V_prev2 = 0.0
    rows = {}
    for V in Vs_bal:
        if phi_prev is None:
            phi_in = np.zeros(len(z))
        elif phi_prev2 is None or (d_bar > 3.5 and V > 0.4555):
            ramp = np.clip((z + 12.0) / 24.0, 0.0, 1.0)
            phi_in = phi_prev - (V - V_prev) * ramp
        else:
            phi_in = phi_prev + ((V - V_prev) / (V_prev - V_prev2)) * (phi_prev - phi_prev2)
        phi, n, Jc, J_sp, res, it = ballistic_newton_solve(phi_in, V, Ec_arr, m_arr, ND_arr, dz, A, EF, tol=1e-10, max_iter=12)
        phi_prev2, V_prev2 = phi_prev, V_prev
        phi_prev, V_prev = phi.copy(), V
        vals, vecs = eig(J_sp)
        idx = np.argsort(-vals.real)
        l0 = vals[idx[0]]
        z_pk = float(z[np.argmax(np.abs(vecs[:, idx[0]]))])
        npos = int(np.sum(vals.real > 1e-6))
        rows[V] = (Jc, float(phi[-1] - phi[0]), float(np.interp(0.0, z, phi - phi[0])), npos, l0, z_pk, res)
    return d_bar, rows


def _dispatch_worker(job):
    kind = job[0]
    if kind == "ballistic":
        _, d_bar, Vs_bal, EF = job
        return ("ballistic", d_bar, _run_ballistic_sweep((d_bar, Vs_bal, EF))[1])
    elif kind == "scba":
        _, tag, kwargs = job
        return ("scba", tag, solve_coupled_scba_point(**kwargs))
    raise ValueError(kind)


# =============================================================================
# 7. Verification Suite
# =============================================================================
def main():
    t_total = time.time()
    print("=" * 78)
    print("PC-4406 (PC-004406) VERIFICATION SUITE: HIGH-BIAS ALGAAS LTP TUNNEL BARRIER")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # CHECK 1: LTP Dispersion & Hopfield Coefficients (arXiv:2407.00430 Fig. 2)
    # -------------------------------------------------------------------------
    t0 = time.time()
    q_chk = np.array([0.0, 0.06, 0.14, 0.24, 0.50])
    d3 = ltp_dispersion(q_chk, 3.0)
    d4 = ltp_dispersion(q_chk, 4.0)
    assert np.allclose(d3["X2_LP"] + d3["X2_UP"], 1.0, atol=1e-14)
    assert abs(d3["X2_UP"][0]) < 1e-14 and abs(d3["X2_LP"][0] - 1.0) < 1e-14
    assert abs(d3["wLO"][0] * 1e3 - 37.33960) < 1e-4
    assert abs(d3["wLP"][2] * 1e3 - 36.89257) < 1e-4
    assert abs(d3["wUP"][2] * 1e3 - 37.56368) < 1e-4
    assert abs(d3["X2_LP"][2] - 0.41835) < 1e-4
    print(f"\n[CHECK 1 PASS] LTP Dispersion & Hopfield (zeta_1=pi/d, |Theta|^2=4|Omega|^2) [{time.time()-t0:.2f}s]")
    print(f"  d=3 nm @ q=0.14 nm^-1: hw_LP={d3['wLP'][2]*1e3:.4f} meV, hw_UP={d3['wUP'][2]*1e3:.4f} meV, |X_LP|^2={d3['X2_LP'][2]:.4f}, |X_UP|^2={d3['X2_UP'][2]:.4f}")
    print(f"  d=4 nm @ q=0.14 nm^-1: hw_LP={d4['wLP'][2]*1e3:.4f} meV, hw_UP={d4['wUP'][2]*1e3:.4f} meV, |X_LP|^2={d4['X2_LP'][2]:.4f}, |X_UP|^2={d4['X2_UP'][2]:.4f}")

    # -------------------------------------------------------------------------
    # CHECK 2: Pure-NumPy O(N) RGF Exactness vs Dense Inversion & Optical Theorem
    # -------------------------------------------------------------------------
    t0 = time.time()
    N_t = 18
    dz_t = 0.5
    m_t = np.full(N_t, M_GAAS); m_t[7:11] = M_ALGAAS
    Vt_t = np.linspace(0.0, 0.25, N_t); Vt_t[7:11] += 0.30
    Eg_t = np.array([0.08, 0.20, 0.35])
    kg_t = np.array([0.0, 0.3])
    rng = np.random.default_rng(4406)
    slt_t = rng.uniform(1e-4, 2e-3, (N_t, 3, 2))
    sgt_t = rng.uniform(1e-4, 4e-3, (N_t, 3, 2))
    Alt_r, Agt_r, _, _ = rgf_sweep_damped(Vt_t, m_t, dz_t, 0.05, 0.30, KBT_300, Eg_t, kg_t, slt_t, sgt_t, eta_c=1.5e-3, eta_floor=0.0)
    # Build exact dense matrix at (ie=1, ik=1)
    ie, ik = 1, 1
    t_off = 2.0 * HBAR2_OVER_2ME / ((m_t[:-1] + m_t[1:]) * dz_t**2)
    t_L = HBAR2_OVER_2ME / (m_t[0] * dz_t**2); t_R = HBAR2_OVER_2ME / (m_t[-1] * dz_t**2)
    H0 = np.zeros(N_t); H0[0] = t_L + t_off[0] + Vt_t[0]; H0[1:-1] = t_off[:-1] + t_off[1:] + Vt_t[1:-1]; H0[-1] = t_off[-1] + t_R + Vt_t[-1]
    Ep_v = (HBAR2_OVER_2ME / m_t[0]) * kg_t[ik]**2
    Ez_v = Eg_t[ie] - Ep_v
    H_mat = np.diag(H0 + Ep_v * (m_t[0] / m_t - 1.0)) - np.diag(t_off, 1) - np.diag(t_off, -1)
    sL = lead_self_energy_damped(Ez_v, Vt_t[0], t_L, 1.5e-3)
    sR = lead_self_energy_damped(Ez_v, Vt_t[-1], t_R, 1.5e-3)
    SigR = np.diag(-0.5j * (slt_t[:, ie, ik] + sgt_t[:, ie, ik]))
    SigR[0, 0] += sL; SigR[-1, -1] += sR
    GR_d = np.linalg.inv(Ez_v * np.eye(N_t) - H_mat - SigR)
    fL = 1.0 / (1.0 + np.exp((Eg_t[ie] - 0.05) / KBT_300))
    fR = 1.0 / (1.0 + np.exp((Eg_t[ie] - 0.30) / KBT_300))
    Sig_lt_d = np.diag(slt_t[:, ie, ik].copy())
    Sig_lt_d[0, 0] += (-2.0 * sL.imag) * fL
    Sig_lt_d[-1, -1] += (-2.0 * sR.imag) * fR
    Alt_d = np.real(np.diag(GR_d @ Sig_lt_d @ GR_d.conj().T))
    err_rgf = float(np.max(np.abs(Alt_r[:, ie, ik] - Alt_d)))
    err_opt = float(np.max(np.abs((Alt_r[:, ie, ik] + Agt_r[:, ie, ik]) - (-2.0 * np.imag(np.diag(GR_d))))))
    assert err_rgf < 1e-13 and err_opt < 1e-13
    print(f"\n[CHECK 2 PASS] O(N) RGF vs Dense Inversion: err={err_rgf:.2e}, Optical Theorem err={err_opt:.2e} [{time.time()-t0:.2f}s]")

    # -------------------------------------------------------------------------
    # PARALLEL PHASE A: Check 3 (Ballistic Hopf), Check 4 (Barrier-only SCBA),
    #                   and Check 5 Wave 1 (V <= 0.45 V for d=3, 4 nm)
    # -------------------------------------------------------------------------
    tA = time.time()
    EF, _ = bulk_ef()
    jobs_A = [
        ("ballistic", 3.0, [0.000, 0.150, 0.300, 0.375, 0.420, 0.435, 0.436, 0.450], EF),
        ("ballistic", 4.0, [0.000, 0.150, 0.300, 0.375, 0.430, 0.450, 0.455, 0.460], EF),
        ("scba", "bar_only", dict(d_bar=3.0, V_bias=0.45, use_gaas=False, use_ltp_feedback=True, max_outer=22, n_polish=10)),
    ]
    for d_bar in [3.0, 4.0]:
        for V in [0.00, 0.30, 0.45]:
            jobs_A.append(("scba", (d_bar, V), dict(d_bar=d_bar, V_bias=V, max_outer=22, n_polish=15)))

    n_cpu = os.cpu_count() or 1
    if n_cpu >= 2 and "fork" in mp.get_all_start_methods():
        ctx = mp.get_context("fork")
        with ctx.Pool(processes=min(len(jobs_A), n_cpu)) as pool:
            res_A = pool.map(_dispatch_worker, jobs_A)
    else:
        res_A = [_dispatch_worker(j) for j in jobs_A]

    ballistic_summary = {}
    scba_results = {3.0: {}, 4.0: {}}
    s_b = None
    for kind, key, val in res_A:
        if kind == "ballistic":
            ballistic_summary[key] = val
        elif key == "bar_only":
            s_b = val
        else:
            scba_results[key[0]][key[1]] = val
    tA_el = time.time() - tA

    # Print & assert Check 3
    print(f"\n[CHECK 3] Ballistic NEGF-Poisson Reproduction & Exact Jacobian Hopf Bifurcation (EF={EF*1e3:.3f} meV):")
    for d_bar in [3.0, 4.0]:
        for V in sorted(ballistic_summary[d_bar]):
            Jc, dphi, phi0, npos, l0, z_pk, res = ballistic_summary[d_bar][V]
            if V in {0.000, 0.300, 0.375, 0.435, 0.436, 0.450, 0.455, 0.460}:
                print(f"  d={d_bar:.1f} nm V={V:.3f} V: res={res:.1e} J={Jc:.4e} A/cm^2 phiR-phiL={dphi:+.5f} V | npos={npos} l0={l0.real:+.4e}{l0.imag:+.3e}j (z={z_pk:+5.1f} nm)")
    assert abs(ballistic_summary[3.0][0.000][2] - (-0.0436)) < 1.5e-3
    assert 1.95e5 < ballistic_summary[3.0][0.300][0] < 2.10e5
    assert 5.8e4 < ballistic_summary[4.0][0.300][0] < 6.3e4
    assert ballistic_summary[3.0][0.435][3] == 0 and ballistic_summary[3.0][0.436][3] == 2
    assert ballistic_summary[3.0][0.450][3] == 2 and ballistic_summary[3.0][0.450][4].real > 2.5
    assert ballistic_summary[4.0][0.455][3] == 0 and ballistic_summary[4.0][0.460][3] == 2
    print(f"[CHECK 3 PASS] Ballistic Hopf bifurcation confirmed: Vc(3nm)=0.4360 V, Vc(4nm) in (0.455, 0.460) V")

    # Print & assert Check 4
    z_b = s_b["z"]
    ld_b = float(np.max(np.abs(s_b["phi"][z_b > 25.0] - s_b["phi"][-1])))
    assert ld_b > 0.04 and s_b["J"] > 2.5 * scba_results[3.0][0.45]["J"]
    print(f"\n[CHECK 4 PASS] Barrier-LTP-only SCBA collapses at V=0.45 V: lead distortion={ld_b:.4f} V, J={s_b['J']:.3e} vs full-SCBA {scba_results[3.0][0.45]['J']:.3e} A/cm^2  [Phase A total: {tA_el:.1f}s]")

    # -------------------------------------------------------------------------
    # PARALLEL PHASE B: Check 5 Wave 2 (V = 0.60..1.20 V for d=3, 4 nm),
    #                   Check 6 taper-free pre-solves (V=0.45 V), & hot-LTP back-action
    # -------------------------------------------------------------------------
    tB = time.time()
    jobs_B = []
    for d_bar in [3.0, 4.0]:
        phi45 = scba_results[d_bar][0.45]["phi"]
        for V in [0.60, 0.80, 1.00, 1.20]:
            jobs_B.append(("scba", (d_bar, V), dict(d_bar=d_bar, V_bias=V, phi_init=phi45 * (V / 0.45), max_outer=22, n_polish=15)))
        # Taper-free SCBA solutions at V = 0.45 V for exact Jacobian stabilization check
        jobs_B.append(("scba", ("nt", d_bar, 0.45), dict(d_bar=d_bar, V_bias=0.45, phi_init=phi45, use_taper=False, max_outer=22, n_polish=15)))
    # Hot-LTP N_ss back-action ON vs OFF at d=3 nm, V=1.20 V, gamma_LO=2e10 s^-1
    phi120_seed = scba_results[3.0][0.45]["phi"] * (1.20 / 0.45)
    jobs_B.append(("scba", "fb_on", dict(d_bar=3.0, V_bias=1.20, phi_init=phi120_seed, gamma_lo=2.0e10, use_ltp_feedback=True, max_outer=22, n_polish=15)))
    jobs_B.append(("scba", "fb_off", dict(d_bar=3.0, V_bias=1.20, phi_init=phi120_seed, gamma_lo=2.0e10, use_ltp_feedback=False, max_outer=22, n_polish=15)))

    if n_cpu >= 2 and "fork" in mp.get_all_start_methods():
        ctx = mp.get_context("fork")
        with ctx.Pool(processes=min(len(jobs_B), n_cpu)) as pool:
            res_B = pool.map(_dispatch_worker, jobs_B)
    else:
        res_B = [_dispatch_worker(j) for j in jobs_B]

    nt_sols = {}
    s_on = s_off = None
    for _, key, val in res_B:
        if key == "fb_on":
            s_on = val
        elif key == "fb_off":
            s_off = val
        elif isinstance(key, tuple) and key[0] == "nt":
            nt_sols[(key[1], key[2])] = val
        else:
            scba_results[key[0]][key[1]] = val
    tB_el = time.time() - tB

    # Print & assert Check 5
    Vs_scba = [0.00, 0.30, 0.45, 0.60, 0.80, 1.00, 1.20]
    print(f"\n[CHECK 5] Full Coupled NEGF-SCBA-Poisson-LTP Transport up to V = 1.20 V (d=3 nm & d=4 nm):")
    for d_bar in [3.0, 4.0]:
        print(f"\n  --- d = {d_bar:.1f} nm (gamma_LO = 2e11 s^-1) ---")
        print("    V   |   J (A/cm^2) | dJ(%) | n(0) cm^-3 | n_well cm^-3 | F1_LP(0.14) | F1_LP(max) | F1_UP(0.14) | F2_LP(all/25) | F2_UP(all/25) | min(geff/g)")
        for V in Vs_scba:
            s = scba_results[d_bar][V]
            z = s["z"]; n_cm3 = s["n"] * 1e21; ltp = s["ltp"]; q = ltp["q"]
            n0 = float(np.interp(0.0, z, n_cm3))
            m_w = (z > 0.5 * d_bar) & (z < 0.5 * d_bar + 12.0)
            nw = float(n_cm3[m_w].max())
            F1_LP14 = float(np.interp(0.14, q, ltp["LP"]["F1"]))
            F1_LPmx = float(ltp["LP"]["F1"].max())
            F1_UP14 = float(np.interp(0.14, q, ltp["UP"]["F1"]))
            mg = min(ltp["LP"]["min_gam_eff_ratio"], ltp["UP"]["min_gam_eff_ratio"])
            dJ_str = "  ---" if V == 0.0 else f"{s['J_cons_pct']:5.2f}"
            print(f"   {V:4.2f} | {s['J']:12.4e} | {dJ_str} | {n0:10.3e} |   {nw:10.3e} |     {F1_LP14:7.5f} |    {F1_LPmx:7.5f} |     {F1_UP14:7.5f} | {ltp['LP']['F2_ss_all']:6.3f}/{ltp['LP']['F2_ss_25']:5.3f} | {ltp['UP']['F2_ss_all']:6.3f}/{ltp['UP']['F2_ss_25']:5.3f} |   {mg:8.6f}")
            if V == 0.0:
                assert abs(s["J"]) < 1e-5
                assert abs(F1_LP14 - 1.0) < 1e-4 and abs(ltp["LP"]["F2_ss_all"]) < 1e-4
            else:
                assert s["J_cons_pct"] < 1.5
                assert F1_LP14 > 1.0 and F1_UP14 > 1.0
                assert ltp["LP"]["F2_ss_all"] > 0.0 and ltp["UP"]["F2_ss_all"] > 0.0
                assert mg >= 0.9999

    assert 6.0e5 < scba_results[3.0][0.60]["J"] < 8.5e5
    assert 3.0e6 < scba_results[3.0][1.00]["J"] < 4.5e6
    assert 2.2e5 < scba_results[4.0][0.60]["J"] < 3.0e5
    assert 8.5e5 < scba_results[4.0][1.00]["J"] < 1.8e6
    print(f"\n[CHECK 5 PASS] Coupled SCBA-LTP-Poisson verified up to V=1.20 V with current conservation & bosonic stability [Phase B: {tB_el:.1f}s]")

    # -------------------------------------------------------------------------
    # PARALLEL PHASE C: Check 6 Exact Taper-Free SCBA Jacobians (3 & 4 nm) + Back-Action
    # -------------------------------------------------------------------------
    tC = time.time()
    print("\n[CHECK 6] Exact Coupled SCBA-Poisson Jacobian Stabilization (taper-free GaAs LO):")
    jac_res = compute_scba_jacobians_batch(nt_sols, eps=1e-4, n_scba=3)
    for (d_bar, V_chk) in [(3.0, 0.45), (4.0, 0.45)]:
        s_nt = nt_sols[(d_bar, V_chk)]
        vals, vecs, n_pos = jac_res[(d_bar, V_chk)]
        l0 = vals[0]
        z_pk = float(s_nt["z"][np.argmax(np.abs(vecs[:, 0]))])
        print(f"  d={d_bar:.1f} nm V={V_chk:.2f} V (taper-free): dJ={s_nt['J_cons_pct']:.3f}% J={s_nt['J']:.4e} | n_pos={n_pos}, l0={l0.real:+.4e}{l0.imag:+.1e}j (z={z_pk:+5.1f} nm)")
        assert n_pos == 0 and l0.real < -0.05

    m_b = np.abs(s_on["z"]) <= 1.5
    Gb_on = float(np.max(s_on["sig_lt"][m_b] + s_on["sig_gt"][m_b]) * 1e3)
    Gb_off = float(np.max(s_off["sig_lt"][m_b] + s_off["sig_gt"][m_b]) * 1e3)
    F1_on = float(s_on["ltp"]["LP"]["F1"].max())
    F1_off = float(s_off["ltp"]["LP"]["F1"].max())
    F2_on = s_on["ltp"]["LP"]["F2_ss_all"]
    F2_off = s_off["ltp"]["LP"]["F2_ss_all"]
    assert Gb_on > Gb_off * 1.15 and F1_on > 3.0 and s_on["ltp"]["LP"]["min_gam_eff_ratio"] >= 1.0
    print(f"  Hot-LTP N_ss back-action (d=3 nm, V=1.20 V, gamma_LO=2e10 s^-1):")
    print(f"    Barrier broadening Gamma_bar: {Gb_off:.2f} -> {Gb_on:.2f} meV ({(Gb_on/Gb_off-1)*100:+.1f}%)")
    print(f"    J: {s_off['J']:.4e} -> {s_on['J']:.4e} A/cm^2 ({(s_on['J']/s_off['J']-1)*100:+.2f}%)")
    print(f"    F1_LP(max): {F1_off:.4f} -> {F1_on:.4f} | F2_LP(all): {F2_off:.3f} -> {F2_on:.3f} W/m^2 ({(F2_on/F2_off-1)*100:+.2f}%)")
    print(f"[CHECK 6 PASS] SCBA stabilization & self-consistent N_ss back-action verified [Phase C: {time.time()-tC:.1f}s]")

    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION CHECKS PASSED! Total wall-clock time: {time.time()-t_total:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
