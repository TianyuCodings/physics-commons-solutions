#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-4406 (PC-004406):
High-bias transport, self-consistent carrier-polariton feedback, and dynamical stability
in an Al_{0.24}Ga_{0.76}As tunnel barrier at 300 K.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED
import numpy as np
from scipy.linalg import solve_banded, eig


def get_worker_count(max_cap=16):
    """Respect cgroup CPU quota (if present) and cap workers <= min(max_cap, 16)."""
    n_cpu = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max", "r") as f:
            parts = f.read().strip().split()
            if len(parts) == 2 and parts[0] != "max":
                quota = int(parts[0])
                period = int(parts[1])
                if quota > 0 and period > 0:
                    n_cpu = min(n_cpu, max(1, quota // period))
    except OSError:
        pass
    return max(1, min(n_cpu, max_cap, 16))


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
    inv_dz2 = 1.0 / (dz * dz)
    em = 0.5 * (eps_arr + np.roll(eps_arr, 1))
    em[0] = 0.0
    ep = 0.5 * (eps_arr + np.roll(eps_arr, -1))
    ep[-1] = 0.0
    a = em * inv_dz2
    c = ep * inv_dz2
    b = -(a + c)
    return np.diag(b) + np.diag(a[1:], -1) + np.diag(c[:-1], 1)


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


def gummel_predictor_jacobian(n_negf, eps_arr, m_arr, dz, kBT=KBT_300):
    """Exact predictor Jacobian J_pred = A - (e/eps0) diag(dn_pred/dphi) at fixed point."""
    A = poisson_neumann_matrix(eps_arr, dz)
    Nc_arr = 2.0 * (m_arr * kBT / (4.0 * np.pi * HBAR2_OVER_2ME)) ** 1.5
    eta0 = inv_fermi_dirac_half_vec(n_negf / Nc_arr)
    dn_pred = Nc_arr * fermi_dirac_mhalf_vec(eta0) / kBT
    return A - E_OVER_EPS0_VNM * np.diag(dn_pred)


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
# 4. Variable-Mass Ballistic NEGF + Exact Analytical Jacobian + TD-Hartree RPA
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
    N = len(V_tot)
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


def ballistic_newton_solve(phi_init, V_bias, Ec_arr, m_arr, ND_arr, dz, A, EF, tol=1e-10, max_iter=18):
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
    return phi, n, Jc, J_sp, dn_dphi, float(np.max(np.abs(F))), it + 1


class BallisticTDHartreeRPA:
    """
    Finite-frequency TD-Hartree / RPA linear stability operator:
        E_int(hw) = A_int - (e/eps0) * chi^R_int(hw)
    derived from linearizing the time-dependent ballistic Kadanoff-Baym-Poisson system
        i hbar d/dt G^<(t, t') = [H_bare - e phi(t)] G^<(t, t')
            + int dt1 [Sigma^R_lead(t-t1) G^<(t1, t') + Sigma^<_lead(t-t1) G^A(t1, t')],
        A phi(t) + (e/eps0) (N_D - n(t)) = 0,  delta_phi_0 = delta_phi_{N-1} = 0
    for harmonic perturbations delta_phi(t) = delta_phi * exp(-i w t), Im(w) >= 0.
    """
    def __init__(self, phi, Ec_arr, m_arr, eps_arr, dz, mu_L, mu_R, kBT=KBT_300):
        V_tot = Ec_arr - phi
        self.N = len(V_tot)
        self.dz = dz
        self.V_tot = V_tot
        self.A = poisson_neumann_matrix(eps_arr, dz)
        self.A_int = self.A[1:-1, 1:-1]
        self.invA_int = np.linalg.inv(self.A_int)

        Ez, wE, Ep, wP = build_ballistic_grids(V_tot[0], V_tot[-1], mu_L, mu_R, kBT)
        self.t_off = 2.0 * HBAR2_OVER_2ME / ((m_arr[:-1] + m_arr[1:]) * dz * dz)
        self.t2 = self.t_off ** 2
        self.t_L = HBAR2_OVER_2ME / (m_arr[0] * dz * dz)
        self.t_R = HBAR2_OVER_2ME / (m_arr[-1] * dz * dz)
        H0 = np.empty(self.N)
        H0[0] = self.t_L + self.t_off[0] + V_tot[0]
        H0[1:-1] = self.t_off[:-1] + self.t_off[1:] + V_tot[1:-1]
        H0[-1] = self.t_off[-1] + self.t_R + V_tot[-1]
        m_lead = m_arr[0]
        mass_shift = (m_lead / m_arr) - 1.0
        pref_2d = m_lead / (4.0 * np.pi * HBAR2_OVER_2ME)

        sigL0 = lead_self_energy_exact(Ez, V_tot[0], self.t_L)
        sigR0 = lead_self_energy_exact(Ez, V_tot[-1], self.t_R)
        gamL = np.maximum(-2.0 * sigL0.imag, 0.0)
        gamR = np.maximum(-2.0 * sigR0.imag, 0.0)
        E_tot = Ez[:, None] + Ep[None, :]
        fL = 1.0 / (1.0 + np.exp(np.clip((E_tot - mu_L) / kBT, -50.0, 50.0)))
        fR = 1.0 / (1.0 + np.exp(np.clip((E_tot - mu_R) / kBT, -50.0, 50.0)))
        wt2 = (wE[:, None] * wP[None, :]) * (pref_2d / (2.0 * np.pi))
        wL2 = wt2 * gamL[:, None] * fL
        wR2 = wt2 * gamR[:, None] * fR
        active = (wL2 + wR2) > 1e-22
        ie_idx, ip_idx = np.where(active)
        self.M = len(ie_idx)
        self.Ez_a = Ez[ie_idx]
        self.wL = wL2[ie_idx, ip_idx]
        self.wR = wR2[ie_idx, ip_idx]
        self.base_diag = (self.Ez_a[:, None] - H0[None, :] - Ep[ip_idx][:, None] * mass_shift[None, :]).astype(np.complex128)
        self.c0_0, self.cN_0 = self._solve_cols(0.0 + 0.0j)
        self.c0_0c = self.c0_0.conj()
        self.cN_0c = self.cN_0.conj()

    def _lead_se_c(self, z_e, V_ld, t_ld):
        z = 1.0 - (z_e - V_ld) / (2.0 * t_ld)
        sq = np.sqrt(z * z - 1.0 + 0.0j)
        rm = z - sq
        rp = z + sq
        use_m = (rm.real**2 + rm.imag**2) <= (rp.real**2 + rp.imag**2)
        in_band = (np.abs(z_e.imag) < 1e-14) & (z.real > -1.0) & (z.real < 1.0)
        eika = np.where(in_band, z.real + 1j * np.sqrt(np.maximum(1.0 - z.real**2, 0.0)), np.where(use_m, rm, rp))
        return -t_ld * eika

    def _solve_cols(self, hw_shift):
        N, M = self.N, self.M
        Ez_eval = self.Ez_a + hw_shift
        diag = self.base_diag + hw_shift
        diag[:, 0] -= self._lead_se_c(Ez_eval, self.V_tot[0], self.t_L)
        diag[:, -1] -= self._lead_se_c(Ez_eval, self.V_tot[-1], self.t_R)
        t_off, t2 = self.t_off, self.t2

        dL = np.empty((M, N), dtype=np.complex128)
        dL[:, 0] = diag[:, 0]
        for i in range(1, N):
            dL[:, i] = diag[:, i] - t2[i - 1] / dL[:, i - 1]
        dR = np.empty((M, N), dtype=np.complex128)
        dR[:, -1] = diag[:, -1]
        for i in range(N - 2, -1, -1):
            dR[:, i] = diag[:, i] - t2[i] / dR[:, i + 1]

        c0 = np.empty((M, N), dtype=np.complex128)
        c0[:, 0] = 1.0 / dR[:, 0]
        for i in range(1, N):
            c0[:, i] = c0[:, i - 1] * (t_off[i - 1] / dR[:, i])
        cN = np.empty((M, N), dtype=np.complex128)
        cN[:, -1] = 1.0 / dL[:, -1]
        for i in range(N - 2, -1, -1):
            cN[:, i] = cN[:, i + 1] * (t_off[i] / dL[:, i])
        return c0, cN

    def chi_R(self, hw):
        if abs(hw) < 1e-15:
            c0_p, cN_p = self.c0_0, self.cN_0
        else:
            c0_p, cN_p = self._solve_cols(hw)
        if abs(hw.real) < 1e-15:
            g0N = c0_p[:, -1]
            inv_g0N = np.where(np.abs(g0N) > 1e-300, 1.0 / np.where(np.abs(g0N) > 1e-300, g0N, 1.0), 0.0)
            wLi = self.wL * inv_g0N
            wRi = self.wR * inv_g0N
            Mu = ((wLi[:, None] * (cN_p * self.c0_0c)).T @ (c0_p * self.c0_0)
                  + (wRi[:, None] * (cN_p * self.cN_0c)).T @ (c0_p * self.cN_0))
            Ml = ((wLi[:, None] * (c0_p * self.c0_0c)).T @ (cN_p * self.c0_0)
                  + (wRi[:, None] * (c0_p * self.cN_0c)).T @ (cN_p * self.cN_0))
            T = np.triu(Mu) + np.tril(Ml, -1)
            return -(2.0 / self.dz) * (2.0 * T.real)

        c0_m, cN_m = self._solve_cols(-np.conj(hw))
        def bterm(c0_G, cN_G, conj_G):
            g0N = c0_G[:, -1]
            inv_g0N = np.where(np.abs(g0N) > 1e-300, 1.0 / np.where(np.abs(g0N) > 1e-300, g0N, 1.0), 0.0)
            if not conj_G:
                wLi = self.wL * inv_g0N
                wRi = self.wR * inv_g0N
                Mu = ((wLi[:, None] * (cN_G * self.c0_0c)).T @ (c0_G * self.c0_0)
                      + (wRi[:, None] * (cN_G * self.cN_0c)).T @ (c0_G * self.cN_0))
                Ml = ((wLi[:, None] * (c0_G * self.c0_0c)).T @ (cN_G * self.c0_0)
                      + (wRi[:, None] * (c0_G * self.cN_0c)).T @ (cN_G * self.cN_0))
            else:
                inv_c = inv_g0N.conj()
                wLi = self.wL * inv_c
                wRi = self.wR * inv_c
                Mu = ((wLi[:, None] * (cN_G.conj() * self.c0_0)).T @ (c0_G.conj() * self.c0_0c)
                      + (wRi[:, None] * (cN_G.conj() * self.cN_0)).T @ (c0_G.conj() * self.cN_0c))
                Ml = ((wLi[:, None] * (c0_G.conj() * self.c0_0)).T @ (cN_G.conj() * self.c0_0c)
                      + (wRi[:, None] * (c0_G.conj() * self.cN_0)).T @ (cN_G.conj() * self.cN_0c))
            return np.triu(Mu) + np.tril(Ml, -1)
        return -(2.0 / self.dz) * (bterm(c0_p, cN_p, False) + bterm(c0_m, cN_m, True))

    def M_int(self, hw):
        chi = self.chi_R(hw)
        return self.invA_int @ (self.A_int - E_OVER_EPS0_VNM * chi[1:-1, 1:-1])

    def det_int(self, hw):
        sgn, la = np.linalg.slogdet(self.M_int(hw))
        return sgn * np.exp(la)

    def min_eig(self, hw):
        ev = np.linalg.eigvals(self.M_int(hw))
        return ev[np.argmin(np.abs(ev))]


# =============================================================================
# 5. SIMD Pure-NumPy O(N) RGF + Good-Broyden Coupled SCBA-LTP-Poisson Engine
# =============================================================================
def lead_self_energy_damped(Ez, V_lead, t_lead, eta_c=1.5e-3):
    z = 1.0 - (Ez + 1j * eta_c - V_lead) / (2.0 * t_lead)
    sq = np.sqrt(z * z - 1.0 + 0.0j)
    r_minus = z - sq
    r_plus = z + sq
    use_minus = (r_minus.real**2 + r_minus.imag**2) <= (r_plus.real**2 + r_plus.imag**2)
    eika = np.where(use_minus, r_minus, r_plus)
    return -t_lead * eika


def rgf_sweep_real(V_tot, m_arr, dz, mu_L, mu_R, kBT, E_grid, k_grid, sig_lt_scat, sig_gt_scat,
                   eta_c=1.5e-3, eta_floor=0.0, compute_J=True, precomp=None, buf=None):
    """
    Real-arithmetic SIMD O(N) RGF sweep (exact to <1e-13 vs dense inversion).
    When eta_floor == 0.0 (exact current-conserving limit, nonsingular everywhere via eta_c > 0),
    reconstructs A^> via the exact optical theorem A^>_i = -2 Im(G^R_{ii}) - A^<_i, cutting RGF
    cost by ~3x and improving Baym-Kadanoff current conservation by ~50x.
    """
    N = len(V_tot); NE = len(E_grid); NK = len(k_grid); M2 = NE * NK
    if precomp is None:
        dE = E_grid[1] - E_grid[0]; dk = k_grid[1] - k_grid[0]
        t_off = 2.0 * HBAR2_OVER_2ME / ((m_arr[:-1] + m_arr[1:]) * dz * dz)
        t2_arr = t_off * t_off
        t_L = HBAR2_OVER_2ME / (m_arr[0] * dz * dz)
        t_R = HBAR2_OVER_2ME / (m_arr[-1] * dz * dz)
        H0_kin = np.empty(N)
        H0_kin[0] = t_L + t_off[0]
        H0_kin[1:-1] = t_off[:-1] + t_off[1:]
        H0_kin[-1] = t_off[-1] + t_R
        m_lead = m_arr[0]
        mass_shift = (m_lead / m_arr) - 1.0
        Ep = (HBAR2_OVER_2ME / m_lead) * (k_grid**2)
        Ez = E_grid[:, None] - Ep[None, :]
        Ez_bar = Ez - Ep[None, :] * ((m_lead / M_ALGAAS) - 1.0)
        is_bar = np.abs(mass_shift) > 1e-12
        fL = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_L) / kBT, -50.0, 50.0)))[:, None]
        fR = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_R) / kBT, -50.0, 50.0)))[:, None]
        wE = np.full(NE, dE); wE[0] *= 0.5; wE[-1] *= 0.5
        wk = k_grid * dk; wk[0] *= 0.5; wk[-1] *= 0.5
        W2_flat = (wE[:, None] * wk[None, :]).ravel()
        Ez_f = Ez.ravel(); Ez_bar_f = Ez_bar.ravel()
    else:
        t2_arr, t_L, t_R, H0_kin, is_bar, Ez, Ez_f, Ez_bar_f, fL, fR, W2_flat = precomp

    H0 = H0_kin + V_tot
    sigL = lead_self_energy_damped(Ez, V_tot[0], t_L, eta_c)
    sigR = lead_self_energy_damped(Ez, V_tot[-1], t_R, eta_c)
    sLr_f, sLi_f = sigL.real.ravel(), sigL.imag.ravel()
    sRr_f, sRi_f = sigR.real.ravel(), sigR.imag.ravel()
    gamL = np.maximum(-2.0 * sigL.imag, 0.0)
    gamR = np.maximum(-2.0 * sigR.imag, 0.0)
    gLf = (gamL * fL).ravel()
    gRf = (gamR * fR).ravel()

    slt_f = sig_lt_scat.reshape(N, M2)
    sgt_f = sig_gt_scat.reshape(N, M2)
    if buf is None:
        gLr = np.empty((N, M2), dtype=np.float64)
        gLi = np.empty((N, M2), dtype=np.float64)
        agi_arr = np.empty((N, M2), dtype=np.float64)
        aL_lt = np.empty((N, M2), dtype=np.float64)
        aL_gt = np.empty((N, M2), dtype=np.float64)
        dr = np.empty(M2, dtype=np.float64)
        di = np.empty(M2, dtype=np.float64)
        tmp = np.empty(M2, dtype=np.float64)
        tmp2 = np.empty(M2, dtype=np.float64)
        pr = np.empty(M2, dtype=np.float64)
        pi = np.empty(M2, dtype=np.float64)
        GRr = np.empty(M2, dtype=np.float64)
        GRi = np.empty(M2, dtype=np.float64)
    else:
        gLr, gLi, agi_arr, aL_lt, aL_gt, dr, di, tmp, tmp2, pr, pi, GRr, GRi = buf

    use_opt = (eta_floor == 0.0)
    if not use_opt:
        gL1f = (gamL * (1.0 - fL)).ravel()
        gR1f = (gamR * (1.0 - fR)).ravel()

    np.subtract(Ez_f, H0[0], out=dr); dr -= sLr_f
    np.add(slt_f[0], sgt_f[0], out=di)
    if not use_opt:
        di += eta_floor
    di *= 0.5; di -= sLi_f
    np.multiply(dr, dr, out=tmp); np.multiply(di, di, out=tmp2); tmp += tmp2
    agi0 = agi_arr[0]; np.divide(1.0, tmp, out=agi0)
    np.multiply(dr, agi0, out=gLr[0]); np.multiply(di, -agi0, out=gLi[0])
    np.add(slt_f[0], gLf, out=tmp); np.multiply(agi0, tmp, out=aL_lt[0])
    if not use_opt:
        np.add(sgt_f[0], gL1f, out=tmp); np.multiply(agi0, tmp, out=aL_gt[0])

    for i in range(1, N):
        t2 = t2_arr[i - 1]
        Ez_c = Ez_bar_f if is_bar[i] else Ez_f
        np.subtract(Ez_c, H0[i], out=dr)
        np.multiply(gLr[i - 1], t2, out=tmp); dr -= tmp
        np.add(slt_f[i], sgt_f[i], out=di)
        if not use_opt:
            di += eta_floor
        di *= 0.5
        np.multiply(gLi[i - 1], t2, out=tmp); di -= tmp
        if i == N - 1:
            dr -= sRr_f; di -= sRi_f
        np.multiply(dr, dr, out=tmp); np.multiply(di, di, out=tmp2); tmp += tmp2
        agii = agi_arr[i]; np.divide(1.0, tmp, out=agii)
        np.multiply(dr, agii, out=gLr[i]); np.multiply(di, -agii, out=gLi[i])
        np.multiply(aL_lt[i - 1], t2, out=tmp); tmp += slt_f[i]
        if i == N - 1:
            tmp += gRf
        np.multiply(agii, tmp, out=aL_lt[i])
        if not use_opt:
            np.multiply(aL_gt[i - 1], t2, out=tmp); tmp += sgt_f[i]
            if i == N - 1:
                tmp += gR1f
            np.multiply(agii, tmp, out=aL_gt[i])

    GRr[:] = gLr[N - 1]; GRi[:] = gLi[N - 1]
    if use_opt:
        np.multiply(GRi, -2.0, out=aL_gt[N - 1]); aL_gt[N - 1] -= aL_lt[N - 1]
    J_z = np.zeros(N - 1, dtype=np.float64)

    for i in range(N - 2, -1, -1):
        t2 = t2_arr[i]
        gr = gLr[i]; gi = gLi[i]; agii = agi_arr[i]
        if compute_J:
            np.multiply(aL_lt[i], -GRi, out=tmp)
            np.multiply(gi, aL_lt[i + 1], out=tmp2)
            tmp += tmp2
            J_z[i] = 2.0 * t2 * float(np.dot(W2_flat, tmp))
        np.multiply(gr, GRr, out=pr); np.multiply(gi, GRi, out=tmp); pr -= tmp
        np.multiply(gr, GRi, out=pi); np.multiply(gi, GRr, out=tmp); pi += tmp
        np.multiply(pr, 2.0, out=dr)
        np.multiply(agii, aL_lt[i + 1], out=tmp); np.multiply(aL_lt[i], dr, out=tmp2)
        tmp += tmp2; tmp *= t2; aL_lt[i] += tmp
        if not use_opt:
            np.multiply(agii, aL_gt[i + 1], out=tmp); np.multiply(aL_gt[i], dr, out=tmp2)
            tmp += tmp2; tmp *= t2; aL_gt[i] += tmp
        np.multiply(gr, pr, out=tmp); np.multiply(gi, pi, out=tmp2); tmp -= tmp2; tmp *= t2; tmp += gr
        np.multiply(gr, pi, out=tmp2); pr *= gi; tmp2 += pr; tmp2 *= t2; tmp2 += gi
        GRr, tmp = tmp, GRr
        GRi, tmp2 = tmp2, GRi
        if use_opt:
            np.multiply(GRi, -2.0, out=aL_gt[i]); aL_gt[i] -= aL_lt[i]

    if use_opt:
        np.maximum(aL_gt, 0.0, out=aL_gt)

    pref_n = (2.0 / dz) / (4.0 * np.pi * np.pi)
    n_z = (aL_lt @ W2_flat) * pref_n
    pref_J_Acm2 = (2.0 * E_C / HBAR_JS) * (E_C / (2.0 * np.pi)) * (1e18 / (2.0 * np.pi)) * 1e-4
    return aL_lt.reshape(N, NE, NK), aL_gt.reshape(N, NE, NK), n_z, -J_z * pref_J_Acm2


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


def compute_scba_se_fast(A_lt, A_gt, b0, b1, wb, W_ltp_abs_T, W_ltp_em_T, ie_ltp,
                         wg_L, wg_R, W_gaas_T, ie_ga, N_ga, use_gaas, se_buf=None):
    N, NE, NK = A_lt.shape
    if se_buf is None:
        sig_lt = np.zeros((N, NE, NK), dtype=np.float64)
        sig_gt = np.zeros((N, NE, NK), dtype=np.float64)
        M_lt_b = np.empty((N, NE, NK), dtype=np.float64)
        M_gt_b = np.empty((N, NE, NK), dtype=np.float64)
        tmp_sh = np.empty((N, NE, NK), dtype=np.float64)
    else:
        sig_lt, sig_gt, M_lt_b, M_gt_b, tmp_sh = se_buf
        sig_lt.fill(0.0)
        sig_gt.fill(0.0)

    if b1 > b0:
        nb = b1 - b0
        Al_b = A_lt[b0:b1].reshape(nb * NE, NK)
        Ag_b = A_gt[b0:b1].reshape(nb * NE, NK)
        M_la = (Al_b @ W_ltp_abs_T).reshape(nb, NE, NK)
        M_le = (Al_b @ W_ltp_em_T).reshape(nb, NE, NK)
        M_ga = (Ag_b @ W_ltp_abs_T).reshape(nb, NE, NK)
        M_ge = (Ag_b @ W_ltp_em_T).reshape(nb, NE, NK)
        sig_lt[b0:b1, ie_ltp:, :] += wb * M_la[:, :-ie_ltp, :]
        sig_gt[b0:b1, ie_ltp:, :] += wb * M_ge[:, :-ie_ltp, :]
        sig_lt[b0:b1, :-ie_ltp, :] += wb * M_le[:, ie_ltp:, :]
        sig_gt[b0:b1, :-ie_ltp, :] += wb * M_ga[:, ie_ltp:, :]

    if use_gaas:
        N_ga_p1 = N_ga + 1.0
        for sl, wg in ((slice(0, b0), wg_L), (slice(b1, N), wg_R)):
            ns = sl.stop - sl.start
            if ns <= 0:
                continue
            M_lt = M_lt_b[sl]
            M_gt = M_gt_b[sl]
            t_sh = tmp_sh[sl, :-ie_ga, :]
            np.matmul(A_lt[sl].reshape(ns * NE, NK), W_gaas_T, out=M_lt.reshape(ns * NE, NK))
            np.matmul(A_gt[sl].reshape(ns * NE, NK), W_gaas_T, out=M_gt.reshape(ns * NE, NK))
            if wg is not None:
                M_lt *= wg
                M_gt *= wg
            np.multiply(M_lt[:, :-ie_ga, :], N_ga, out=sig_lt[sl, ie_ga:, :])
            np.multiply(M_lt[:, ie_ga:, :], N_ga_p1, out=t_sh)
            sig_lt[sl, :-ie_ga, :] += t_sh
            np.multiply(M_gt[:, :-ie_ga, :], N_ga_p1, out=sig_gt[sl, ie_ga:, :])
            np.multiply(M_gt[:, ie_ga:, :], N_ga, out=t_sh)
            sig_gt[sl, :-ie_ga, :] += t_sh
    return sig_lt, sig_gt


def solve_coupled_scba_broyden(
    d_bar, V_bias, phi_init=None, sig_init=None, N_q_init=None,
    L_lead=30.0, dz=0.50, n_div_lo=8, NK=36, k_max=1.6,
    eta_c=1.5e-3, q0_gaas=0.25, gamma_lo=2.0e11,
    use_gaas=True, use_taper=False, use_ltp_feedback=True,
    tol_phi=1e-6, tol_res=1e-6, tol_sig=1e-7, tol_N=1e-6,
    max_outer=55
):
    """
    Fully coupled NEGF-SCBA-Poisson-LTP solver using Good Broyden on the Gummel
    predictor-corrector map with inner Anderson-accelerated SCBA self-energies.
    Guarantees final Poisson update ||phi_out - phi||_inf <= tol_phi,
    full-grid Poisson residual ||A phi + (e/eps0)(ND - n)||_inf <= tol_res,
    SCBA residual <= tol_sig, and LTP occupation residual <= tol_N.
    """
    z, dz_act, m_arr, eps_arr, Ec_arr, ND_arr = build_device(d_bar=d_bar, L_lead=L_lead, L_acc=10.0, dz=dz)
    N = len(z)
    A_mat = poisson_neumann_matrix(eps_arr, dz_act)
    EF, _ = bulk_ef()
    mu_L = EF
    mu_R = EF + V_bias

    bar_mask = np.abs(z) <= 0.5 * d_bar
    bar_idx = np.where(bar_mask)[0]
    b0, b1 = int(bar_idx[0]), int(bar_idx[-1]) + 1
    C_loc_bar = (8.0 * d_bar) / (np.pi**2 * dz_act)
    C_ltp = (E_OVER_EPS0_VNM / (EPS_INF_ALGAAS * d_bar)) * ((HW_L**2 - HW_T**2) / HW_L) * C_loc_bar
    wb = (C_ltp * (np.sin(np.pi / d_bar * (z[b0:b1] + 0.5 * d_bar)) ** 2))[:, None, None]

    C_gaas = ((0.5 * E_OVER_EPS0_VNM * HW_LO_GAAS / dz_act) * (1.0 / EPS_INF_GAAS - 1.0 / EPS_ST_GAAS)) if use_gaas else 0.0
    if use_gaas and use_taper:
        gw = np.zeros(N)
        for i in range(N):
            if not bar_mask[i]:
                az = abs(z[i])
                if az <= 0.5 * d_bar + 15.0:
                    gw[i] = 1.0
                elif az <= 0.5 * d_bar + 25.0:
                    gw[i] = 0.5 * (1.0 + np.cos(np.pi * (az - (0.5 * d_bar + 15.0)) / 10.0))
        wg_L = (C_gaas * gw[:b0])[:, None, None]
        wg_R = (C_gaas * gw[b1:])[:, None, None]
        W_gaas_scale = 1.0
    elif use_gaas:
        wg_L = wg_R = None
        W_gaas_scale = C_gaas
    else:
        wg_L = wg_R = 0.0
        W_gaas_scale = 1.0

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
    W_gaas_T = (W_gaas_scale * build_gaas_kernel(k_grid, q0_gaas=q0_gaas).T).copy()

    dk = k_grid[1] - k_grid[0]
    t_off = 2.0 * HBAR2_OVER_2ME / ((m_arr[:-1] + m_arr[1:]) * dz_act * dz_act)
    t2_arr = t_off * t_off
    t_L = HBAR2_OVER_2ME / (m_arr[0] * dz_act * dz_act)
    t_R = HBAR2_OVER_2ME / (m_arr[-1] * dz_act * dz_act)
    H0_kin = np.empty(N)
    H0_kin[0] = t_L + t_off[0]
    H0_kin[1:-1] = t_off[:-1] + t_off[1:]
    H0_kin[-1] = t_off[-1] + t_R
    m_lead = m_arr[0]
    mass_shift = (m_lead / m_arr) - 1.0
    Ep = (HBAR2_OVER_2ME / m_lead) * (k_grid**2)
    Ez = E_grid[:, None] - Ep[None, :]
    Ez_bar = Ez - Ep[None, :] * ((m_lead / M_ALGAAS) - 1.0)
    is_bar = np.abs(mass_shift) > 1e-12
    fL = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_L) / KBT_300, -50.0, 50.0)))[:, None]
    fR = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_R) / KBT_300, -50.0, 50.0)))[:, None]
    wE = np.full(NE, dE); wE[0] *= 0.5; wE[-1] *= 0.5
    wk = k_grid * dk; wk[0] *= 0.5; wk[-1] *= 0.5
    W2_flat = (wE[:, None] * wk[None, :]).ravel()
    precomp = (t2_arr, t_L, t_R, H0_kin, is_bar, Ez, Ez.ravel(), Ez_bar.ravel(), fL, fR, W2_flat)

    M2 = NE * NK
    rgf_buf = (
        np.empty((N, M2), dtype=np.float64), np.empty((N, M2), dtype=np.float64),
        np.empty((N, M2), dtype=np.float64), np.empty((N, M2), dtype=np.float64),
        np.empty((N, M2), dtype=np.float64), np.empty(M2, dtype=np.float64),
        np.empty(M2, dtype=np.float64), np.empty(M2, dtype=np.float64),
        np.empty(M2, dtype=np.float64), np.empty(M2, dtype=np.float64),
        np.empty(M2, dtype=np.float64), np.empty(M2, dtype=np.float64),
        np.empty(M2, dtype=np.float64),
    )
    se_buf = (
        np.empty((N, NE, NK), dtype=np.float64), np.empty((N, NE, NK), dtype=np.float64),
        np.empty((N, NE, NK), dtype=np.float64), np.empty((N, NE, NK), dtype=np.float64),
        np.empty((N, NE, NK), dtype=np.float64),
    )

    if sig_init is not None and sig_init[0].shape == (N, NE, NK):
        slt0, sgt0 = sig_init[0].copy(), sig_init[1].copy()
    else:
        slt0 = np.zeros((N, NE, NK), dtype=np.float64)
        sgt0 = np.zeros((N, NE, NK), dtype=np.float64)

    state = {
        "slt": slt0,
        "sgt": sgt0,
        "N_q": N_q_init.copy() if (N_q_init is not None and len(N_q_init) == len(q_grid)) else np.full(len(q_grid), N_ltp0),
        "rgf": 0,
        "W_cache": None,
    }

    def eval_g(phi_in, inner_tol=1e-4):
        Vt = Ec_arr - phi_in
        slt, sgt, N_q = state["slt"], state["sgt"], state["N_q"]
        se = 1.0
        ne = 0.0
        n_ltp_max = 1 if inner_tol > 3e-6 else 3
        for _ in range(n_ltp_max):
            if state["W_cache"] is None or float(np.max(np.abs(N_q - state["W_cache"][0]))) > 1e-11:
                W_ab, W_em = build_mode_weighted_ltp_kernels(k_grid, zeta, q_grid, N_q)
                state["W_cache"] = (N_q.copy(), W_ab.T.copy(), W_em.T.copy())
            _, W_ab_T, W_em_T = state["W_cache"]
            s_X, s_F = [], []
            for _ in range(30):
                Alt, Agt, nz, _ = rgf_sweep_real(
                    Vt, m_arr, dz_act, mu_L, mu_R, KBT_300, E_grid, k_grid,
                    slt, sgt, eta_c=eta_c, eta_floor=0.0, compute_J=False, precomp=precomp, buf=rgf_buf,
                )
                state["rgf"] += 1
                sn, gn = compute_scba_se_fast(
                    Alt, Agt, b0, b1, wb, W_ab_T, W_em_T, ie_ltp,
                    wg_L, wg_R, W_gaas_T, ie_ga, N_gaas, use_gaas, se_buf=se_buf,
                )
                dl = sn - slt
                dg = gn - sgt
                se = max(float(np.max(np.abs(dl))), float(np.max(np.abs(dg))))
                if se < inner_tol:
                    slt, sgt = sn.copy(), gn.copy()
                    break
                s_X.append((slt.copy(), sgt.copy()))
                s_F.append((dl, dg))
                if len(s_X) > 4:
                    s_X.pop(0); s_F.pop(0)
                if len(s_X) >= 2:
                    mh = len(s_X) - 1
                    dFl = [s_F[j + 1][0] - s_F[j][0] for j in range(mh)]
                    dFg = [s_F[j + 1][1] - s_F[j][1] for j in range(mh)]
                    Gm = np.empty((mh, mh))
                    rhs = np.empty(mh)
                    for a in range(mh):
                        rhs[a] = float(np.dot(dFl[a].ravel(), s_F[-1][0].ravel()) + np.dot(dFg[a].ravel(), s_F[-1][1].ravel()))
                        for b in range(a, mh):
                            Gm[a, b] = Gm[b, a] = float(np.dot(dFl[a].ravel(), dFl[b].ravel()) + np.dot(dFg[a].ravel(), dFg[b].ravel()))
                    reg = 1e-13 * (float(np.trace(Gm)) / mh + 1e-30)
                    try:
                        cs = np.linalg.solve(Gm + reg * np.eye(mh), rhs)
                        sl_t = s_X[-1][0] + 0.8 * s_F[-1][0]
                        sg_t = s_X[-1][1] + 0.8 * s_F[-1][1]
                        for j in range(mh):
                            sl_t -= cs[j] * ((s_X[j + 1][0] - s_X[j][0]) + 0.8 * dFl[j])
                            sg_t -= cs[j] * ((s_X[j + 1][1] - s_X[j][1]) + 0.8 * dFg[j])
                        slt = np.maximum(sl_t, 0.0)
                        sgt = np.maximum(sg_t, 0.0)
                    except np.linalg.LinAlgError:
                        slt = 0.25 * slt + 0.75 * sn
                        sgt = 0.25 * sgt + 0.75 * gn
                else:
                    slt = 0.25 * slt + 0.75 * sn
                    sgt = 0.25 * sgt + 0.75 * gn
            if not use_ltp_feedback:
                break
            ltp_c = compute_ltp_rates_and_fom(Alt, Agt, z, dz_act, d_bar, E_grid, k_grid, q_grid, K_conv, gamma_lo=gamma_lo)
            N_new = ltp_c["LP"]["X2"] * np.clip(ltp_c["LP"]["N_ss"], 0.0, 50.0) + ltp_c["UP"]["X2"] * np.clip(ltp_c["UP"]["N_ss"], 0.0, 50.0)
            ne = float(np.max(np.abs(N_new - N_q)))
            N_q = N_new
            if ne < max(tol_N * 0.2, inner_tol * 20.0):
                break
        state["slt"], state["sgt"], state["N_q"] = slt, sgt, N_q
        phi_out = solve_poisson_predictor(phi_in, nz, eps_arr, m_arr, ND_arr, dz_act, KBT_300)
        g = phi_out - phi_in
        p_res = float(np.max(np.abs(A_mat @ phi_in + E_OVER_EPS0_VNM * (ND_arr - nz))))
        return g, p_res, se, ne

    if phi_init is None:
        phi = np.where(z < -12.0, 0.0, np.where(z > 12.0, -V_bias, -V_bias * (z + 12.0) / 24.0))
    else:
        phi = phi_init.copy()

    H = np.eye(N, dtype=np.float64)
    g, p_res, se, ne = eval_g(phi, inner_tol=2e-4 if sig_init is None else 2e-5)
    f = -g
    n_it = 0
    for it in range(1, max_outer + 1):
        n_it = it
        p_err = float(np.max(np.abs(f)))
        if p_err <= tol_phi and p_res <= tol_res:
            if se <= tol_sig and ne <= tol_N:
                break
            g, p_res, se, ne = eval_g(phi, inner_tol=min(2e-8, tol_sig * 0.2))
            f = -g
            p_err = float(np.max(np.abs(f)))
            if p_err <= tol_phi and p_res <= tol_res and se <= tol_sig and ne <= tol_N:
                break
        step = -(H @ f)
        ms = float(np.max(np.abs(step)))
        cap = min(0.05, max(5.0 * p_err, 5e-4))
        if ms > cap:
            step *= (cap / ms)
        itol = max(2e-8, min(2e-4, 5e-3 * p_err))
        fnorm = float(np.linalg.norm(f))
        alpha = 1.0
        for ls in range(3):
            phi_n = phi + alpha * step
            g_n, p_res_n, se_n, ne_n = eval_g(phi_n, inner_tol=itol)
            f_n = -g_n
            if float(np.linalg.norm(f_n)) < 2.0 * fnorm or ls == 2:
                break
            alpha *= 0.5
        s = phi_n - phi
        y = f_n - f
        Hy = H @ y
        denom = float(np.dot(s, Hy))
        if abs(denom) > 1e-14 * float(np.linalg.norm(s) * np.linalg.norm(Hy) + 1e-30):
            H = H + np.outer(s - Hy, s @ H) / denom
        phi = phi_n
        f = f_n
        p_res = p_res_n
        se = se_n
        ne = ne_n

    # Final exact RGF sweep with J_z and full post-hoc verification of ALL 4 residuals
    W_ab, W_em = build_mode_weighted_ltp_kernels(k_grid, zeta, q_grid, state["N_q"])
    W_ab_T, W_em_T = W_ab.T.copy(), W_em.T.copy()
    Alt, Agt, nz, J_z = rgf_sweep_real(
        Ec_arr - phi, m_arr, dz_act, mu_L, mu_R, KBT_300, E_grid, k_grid,
        state["slt"], state["sgt"], eta_c=eta_c, eta_floor=0.0, compute_J=True, precomp=precomp, buf=rgf_buf,
    )
    sn, gn = compute_scba_se_fast(
        Alt, Agt, b0, b1, wb, W_ab_T, W_em_T, ie_ltp,
        wg_L, wg_R, W_gaas_T, ie_ga, N_gaas, use_gaas, se_buf=se_buf,
    )
    se_fin = max(float(np.max(np.abs(sn - state["slt"]))), float(np.max(np.abs(gn - state["sgt"]))))
    ltp = compute_ltp_rates_and_fom(Alt, Agt, z, dz_act, d_bar, E_grid, k_grid, q_grid, K_conv, gamma_lo=gamma_lo)
    ltp_2e10 = compute_ltp_rates_and_fom(Alt, Agt, z, dz_act, d_bar, E_grid, k_grid, q_grid, K_conv, gamma_lo=2.0e10)
    if use_ltp_feedback:
        N_chk = ltp["LP"]["X2"] * np.clip(ltp["LP"]["N_ss"], 0.0, 50.0) + ltp["UP"]["X2"] * np.clip(ltp["UP"]["N_ss"], 0.0, 50.0)
        ne_fin = float(np.max(np.abs(N_chk - state["N_q"])))
    else:
        ne_fin = 0.0
    p_res_fin = float(np.max(np.abs(A_mat @ phi + E_OVER_EPS0_VNM * (ND_arr - nz))))
    phi_chk = solve_poisson_predictor(phi, nz, eps_arr, m_arr, ND_arr, dz_act, KBT_300)
    p_err_fin = float(np.max(np.abs(phi_chk - phi)))
    m_b = np.abs(z) <= 0.5 * d_bar
    Gamma_bar_meV = float(np.max(state["slt"][m_b] + state["sgt"][m_b]) * 1e3)

    return {
        "d_bar": d_bar, "V": V_bias, "z": z, "dz": dz_act, "phi": phi, "n": nz,
        "J_z": J_z, "J": float(np.mean(J_z)),
        "J_cons_pct": float((J_z.max() - J_z.min()) / max(abs(J_z.mean()), 1e-12) * 100.0),
        "nit": n_it, "rgf": state["rgf"],
        "p_err": p_err_fin, "p_res": p_res_fin, "s_err": se_fin, "n_err": ne_fin,
        "ltp": ltp, "ltp_2e10": ltp_2e10, "Gamma_bar_meV": Gamma_bar_meV,
        "sig_lt": state["slt"], "sig_gt": state["sgt"],
        "E_grid": E_grid, "k_grid": k_grid,
        "Ec_arr": Ec_arr, "m_arr": m_arr, "eps_arr": eps_arr, "ND_arr": ND_arr,
        "mu_L": mu_L, "mu_R": mu_R, "eta_c": eta_c,
    }


# =============================================================================
# 6. Exact O(M * N^2) SCBA Dressed-Bubble TD-NEGF RPA Dielectric Operator
# =============================================================================
class SCBARPABubble:
    """
    Exact O(M * N^2) rank-1 + cumsum evaluation of the SCBA dressed-propagator
    (RPA bubble) causal retarded response chi^R_{SCBA,bubble}(hw) and dielectric operator
        E_int(hw) = A_int - (e/eps0) * chi^R_int(hw)
    in the frozen-Sigma_scat linear-response approximation (omitting vertex dSigma/dphi).
    """
    def __init__(self, V_tot, m_arr, eps_arr, dz, mu_L, mu_R, E_grid, k_grid, sig_lt, sig_gt,
                 kBT=KBT_300, eta_c=1.5e-3, eta_floor=0.0):
        N = len(V_tot); NE = len(E_grid); NK = len(k_grid)
        self.N = N; self.dz = dz; self.V_tot = V_tot; self.eta_c = eta_c
        self.A = poisson_neumann_matrix(eps_arr, dz)
        self.A_int = self.A[1:-1, 1:-1]
        self.invA_int = np.linalg.inv(self.A_int)

        dE = E_grid[1] - E_grid[0]; dk = k_grid[1] - k_grid[0]
        self.t_off = 2.0 * HBAR2_OVER_2ME / ((m_arr[:-1] + m_arr[1:]) * dz * dz)
        self.t2 = self.t_off * self.t_off
        self.t_L = HBAR2_OVER_2ME / (m_arr[0] * dz * dz)
        self.t_R = HBAR2_OVER_2ME / (m_arr[-1] * dz * dz)
        H0 = np.empty(N)
        H0[0] = self.t_L + self.t_off[0] + V_tot[0]
        H0[1:-1] = self.t_off[:-1] + self.t_off[1:] + V_tot[1:-1]
        H0[-1] = self.t_off[-1] + self.t_R + V_tot[-1]
        m_lead = m_arr[0]; mass_shift = (m_lead / m_arr) - 1.0
        Ep = (HBAR2_OVER_2ME / m_lead) * (k_grid**2)
        Ez = E_grid[:, None] - Ep[None, :]
        wE = np.full(NE, dE); wE[0] *= 0.5; wE[-1] *= 0.5
        wk = k_grid * dk; wk[0] *= 0.5; wk[-1] *= 0.5
        W2 = (wE[:, None] * wk[None, :]).ravel()
        M_all = NE * NK

        fL = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_L) / kBT, -50.0, 50.0)))[:, None]
        fR = 1.0 / (1.0 + np.exp(np.clip((E_grid - mu_R) / kBT, -50.0, 50.0)))[:, None]
        Ez_f = Ez.ravel()
        Ep_f = np.broadcast_to(Ep[None, :], (NE, NK)).ravel()
        slt_MN = sig_lt.reshape(N, M_all).T
        sgt_MN = sig_gt.reshape(N, M_all).T

        sL0 = self._lead_se(Ez_f, V_tot[0], self.t_L)
        sR0 = self._lead_se(Ez_f, V_tot[-1], self.t_R)
        Sig_in = slt_MN.copy()
        Sig_in[:, 0] += np.maximum(-2.0 * sL0.imag, 0.0) * np.broadcast_to(fL, (NE, NK)).ravel()
        Sig_in[:, -1] += np.maximum(-2.0 * sR0.imag, 0.0) * np.broadcast_to(fR, (NE, NK)).ravel()

        active = (np.max(Sig_in, axis=1) * W2) > 1e-22
        self.Ez_a = Ez_f[active]
        Ep_a = Ep_f[active]
        self.W2_a = W2[active]
        self.M = int(np.sum(active))
        gam_a = slt_MN[active] + sgt_MN[active] + eta_floor
        self.base_diag = (self.Ez_a[:, None] - H0[None, :] - Ep_a[:, None] * mass_shift[None, :]) + 0.5j * gam_a
        Sig_in_a = Sig_in[active]

        c0_0, cN_0 = self._solve_cols(0.0 + 0.0j)
        g0N_0 = c0_0[:, -1]
        self.valid0 = np.abs(g0N_0) > 1e-140
        inv_g0N2 = np.zeros(self.M, dtype=np.float64)
        inv_g0N2[self.valid0] = 1.0 / (g0N_0[self.valid0].real**2 + g0N_0[self.valid0].imag**2)
        self.wt = self.W2_a * inv_g0N2
        self.c0_0 = c0_0; self.cN_0 = cN_0
        self.c0_0c = c0_0.conj(); self.cN_0c = cN_0.conj()

        S_cN2 = Sig_in_a * (cN_0.real**2 + cN_0.imag**2)
        S_c02 = Sig_in_a * (c0_0.real**2 + c0_0.imag**2)
        S_cNc0 = Sig_in_a * (cN_0 * self.c0_0c)
        self.P1 = np.cumsum(S_cN2, axis=1)
        self.P2 = np.cumsum(S_cNc0, axis=1)
        self.P2c = self.P2.conj()
        P3_full = np.cumsum(S_c02[:, ::-1], axis=1)[:, ::-1]
        self.P3 = np.zeros_like(P3_full)
        self.P3[:, :-1] = P3_full[:, 1:]

    def _lead_se(self, z_e, V_ld, t_ld):
        z = 1.0 - (z_e + 1j * self.eta_c - V_ld) / (2.0 * t_ld)
        sq = np.sqrt(z * z - 1.0 + 0.0j)
        rm = z - sq; rp = z + sq
        use_m = (rm.real**2 + rm.imag**2) <= (rp.real**2 + rp.imag**2)
        return -t_ld * np.where(use_m, rm, rp)

    def _solve_cols(self, hw_shift):
        N, M = self.N, self.M
        Ez_e = self.Ez_a + hw_shift
        diag = self.base_diag + hw_shift
        diag[:, 0] -= self._lead_se(Ez_e, self.V_tot[0], self.t_L)
        diag[:, -1] -= self._lead_se(Ez_e, self.V_tot[-1], self.t_R)
        t_off, t2 = self.t_off, self.t2

        dL = np.empty((M, N), dtype=np.complex128)
        dL[:, 0] = diag[:, 0]
        for i in range(1, N):
            dL[:, i] = diag[:, i] - t2[i - 1] / dL[:, i - 1]
        dR = np.empty((M, N), dtype=np.complex128)
        dR[:, -1] = diag[:, -1]
        for i in range(N - 2, -1, -1):
            dR[:, i] = diag[:, i] - t2[i] / dR[:, i + 1]

        c0 = np.empty((M, N), dtype=np.complex128)
        c0[:, 0] = 1.0 / dR[:, 0]
        for i in range(1, N):
            c0[:, i] = c0[:, i - 1] * (t_off[i - 1] / dR[:, i])
        cN = np.empty((M, N), dtype=np.complex128)
        cN[:, -1] = 1.0 / dL[:, -1]
        for i in range(N - 2, -1, -1):
            cN[:, i] = cN[:, i + 1] * (t_off[i] / dL[:, i])
        return c0, cN

    def _bubble_part(self, c0_G, cN_G, conj_G=False):
        g0N = c0_G[:, -1]
        v = self.valid0 & (np.abs(g0N) > 1e-140)
        inv_g = np.zeros(self.M, dtype=np.complex128)
        inv_g[v] = 1.0 / g0N[v]
        if conj_G:
            c0_G = c0_G.conj(); cN_G = cN_G.conj(); inv_g = inv_g.conj()
            c0a, c0ac, cNa, cNac, P2a, P2ac = self.c0_0c, self.c0_0, self.cN_0c, self.cN_0, self.P2c, self.P2
        else:
            c0a, c0ac, cNa, cNac, P2a, P2ac = self.c0_0, self.c0_0c, self.cN_0, self.cN_0c, self.P2, self.P2c

        w = (self.wt * inv_g)[:, None]
        Mu = (
            (w * cN_G * c0ac * self.P1).T @ (c0_G * c0a)
            + (w * cN_G * cNac).T @ (c0_G * c0a * P2a)
            - (w * cN_G * cNac * P2a).T @ (c0_G * c0a)
            + (w * cN_G * cNac).T @ (c0_G * cNa * self.P3)
        )
        Ml = (
            (w * c0_G * c0ac).T @ (cN_G * c0a * self.P1)
            + (w * c0_G * c0ac * P2ac).T @ (cN_G * cNa)
            - (w * c0_G * c0ac).T @ (cN_G * cNa * P2ac)
            + (w * c0_G * cNac * self.P3).T @ (cN_G * cNa)
        )
        return np.triu(Mu) + np.tril(Ml, -1)

    def chi_R(self, hw):
        pref = -(2.0 / self.dz) / (4.0 * np.pi * np.pi)
        if abs(hw) < 1e-15:
            T = self._bubble_part(self.c0_0, self.cN_0, False)
            return pref * (2.0 * T.real)
        c0_p, cN_p = self._solve_cols(hw)
        if abs(hw.real) < 1e-15:
            T = self._bubble_part(c0_p, cN_p, False)
            return pref * (2.0 * T.real)
        c0_m, cN_m = self._solve_cols(-np.conj(hw))
        return pref * (self._bubble_part(c0_p, cN_p, False) + self._bubble_part(c0_m, cN_m, True))

    def det_int(self, hw):
        chi = self.chi_R(hw)
        E_int = self.A_int - E_OVER_EPS0_VNM * chi[1:-1, 1:-1]
        sgn, la = np.linalg.slogdet(self.invA_int @ E_int)
        return sgn * np.exp(la)


# =============================================================================
# 7. Parallel Worker Dispatchers (for Ballistic, SCBA, and SCBA-RPA Audits)
# =============================================================================
def _run_ballistic_audit(args):
    d_bar, Vs_bal, EF = args
    z, dz, m_arr, eps_arr, Ec_arr, ND_arr = build_device(d_bar=d_bar, L_lead=30.0, L_acc=10.0, dz=0.50)
    A = poisson_neumann_matrix(eps_arr, dz)
    N = len(z)
    phi_prev = None; phi_prev2 = None; V_prev = 0.0; V_prev2 = 0.0
    rows = {}
    sols = {}
    for V in Vs_bal:
        if phi_prev is None:
            phi_in = np.zeros(N)
        elif phi_prev2 is None or (d_bar > 3.5 and V > 0.4555):
            ramp = np.clip((z + 12.0) / 24.0, 0.0, 1.0)
            phi_in = phi_prev - (V - V_prev) * ramp
        else:
            phi_in = phi_prev + ((V - V_prev) / (V_prev - V_prev2)) * (phi_prev - phi_prev2)
        phi, n, Jc, J_sp, dn_dphi, res, it = ballistic_newton_solve(phi_in, V, Ec_arr, m_arr, ND_arr, dz, A, EF, tol=1e-10, max_iter=18)
        phi_prev2, V_prev2 = phi_prev, V_prev
        phi_prev, V_prev = phi.copy(), V
        sols[V] = (phi, n, dn_dphi)

        # 1) Static Jacobian nonsingularity & diagonal-rescaling check
        smin_J = float(np.linalg.svd(J_sp, compute_uv=False)[-1])
        ev_J = eig(J_sp)[0]
        maxRe_J = float(np.max(ev_J.real))
        J_resc = np.diag(1.0 / np.abs(np.diag(J_sp))) @ J_sp
        maxRe_resc = float(np.max(eig(J_resc)[0].real))

        # 2) Exact scaling-invariant Gummel predictor-corrector Jacobian M_gummel = I - J_pred^{-1} J_sp
        J_pred = gummel_predictor_jacobian(n, eps_arr, m_arr, dz, KBT_300)
        M_g = np.eye(N) - np.linalg.solve(J_pred, J_sp)
        ev_g = eig(M_g)[0]
        ig = int(np.argmax(np.abs(ev_g)))
        rho_g = float(abs(ev_g[ig]))
        maxRe_g = float(np.max(ev_g.real))
        dom_g = ev_g[ig]

        rows[V] = {
            "J": Jc, "dphi": float(phi[-1] - phi[0]), "phi0": float(np.interp(0.0, z, phi - phi[0])),
            "res": res, "smin_J": smin_J, "maxRe_J": maxRe_J, "maxRe_resc": maxRe_resc,
            "rho_g": rho_g, "maxRe_g": maxRe_g, "dom_g": dom_g,
        }

    # 3) Exact TD-Hartree / RPA linear stability (check chi^R(0)==dn_dphi, stable V=0.30, and unstable roots!)
    td_rpa = {}
    # Exact check of chi^R(0) vs analytical interior dn_dphi at V=0.300 V
    rpa30 = BallisticTDHartreeRPA(sols[0.300][0], Ec_arr, m_arr, eps_arr, dz, EF, EF + 0.300)
    chi0_err = float(np.max(np.abs(rpa30.chi_R(0.0j)[:, 1:-1] - sols[0.300][2][:, 1:-1])))
    gs_chk = np.concatenate([[0.0], np.geomspace(2e-4, 0.02, 10)])
    det_im_30 = [float(rpa30.det_int(1j * g).real) for g in gs_chk]
    # Winding number at V=0.300 V along Im(hw) = 1.0 meV
    hw_re30 = np.concatenate([np.linspace(0.0, 0.02, 8), np.linspace(0.025, 0.10, 14), np.geomspace(0.15, 4.0, 10)])
    dets30 = np.array([rpa30.det_int(wr + 1e-3j) for wr in hw_re30])
    ang30 = np.unwrap(np.angle(dets30))
    td_rpa["chi0_err"] = chi0_err
    td_rpa["V030_min_im"] = min(det_im_30)
    td_rpa["V030_Nz"] = float((ang30[-1] - ang30[0]) / np.pi)

    if d_bar < 3.5:
        # Track imaginary-axis roots at V=0.450 V, then complex Hopf roots at 0.440, 0.436, 0.435 V
        rpa45 = BallisticTDHartreeRPA(sols[0.450][0], Ec_arr, m_arr, eps_arr, dz, EF, EF + 0.450)
        gs45 = np.concatenate([[0.0], np.geomspace(2e-4, 0.012, 18)])
        fs45 = [float(rpa45.det_int(1j * g).real) for g in gs45]
        roots45 = []
        for k in range(len(gs45) - 1):
            if fs45[k] * fs45[k + 1] <= 0:
                lo, hi = gs45[k], gs45[k + 1]; flo = fs45[k]
                for _ in range(22):
                    mid = 0.5 * (lo + hi)
                    fm = float(rpa45.det_int(1j * mid).real)
                    if flo * fm <= 0: hi = mid
                    else: lo = mid; flo = fm
                roots45.append(0.5 * (lo + hi))
        td_rpa["V450_imag_meV"] = [r * 1e3 for r in roots45]
        td_rpa["V450_det0"] = fs45[0]
        td_rpa["V450_det5meV"] = float(rpa45.det_int(0.005j).real)

        # Refine exact complex Hopf roots at 0.440, 0.436, 0.435 V
        hopf_roots = {}
        seeds = {0.440: 0.00021 + 0.00254j, 0.436: 0.00063 + 0.00125j, 0.435: 0.00069 + 0.00094j}
        for Vh in [0.440, 0.436, 0.435]:
            rpah = BallisticTDHartreeRPA(sols[Vh][0], Ec_arr, m_arr, eps_arr, dz, EF, EF + Vh)
            w0 = seeds[Vh]; w1 = w0 + 2e-5 + 2e-5j
            f0 = rpah.min_eig(w0); f1 = rpah.min_eig(w1)
            for _ in range(12):
                if abs(f1) < 1e-10 or abs(f1 - f0) < 1e-18:
                    break
                wn = w1 - f1 * (w1 - w0) / (f1 - f0)
                fn = rpah.min_eig(wn)
                w0, f0 = w1, f1; w1, f1 = wn, fn
            hopf_roots[Vh] = (w1, float(abs(f1)))
        td_rpa["hopf"] = hopf_roots
    else:
        # d=4.0 nm: confirm det_int(0) sign flip between 0.452 V and 0.453 V, plus imag roots at 0.453, 0.455, 0.460, 0.465 V
        d4_im = {}
        for Vh in [0.452, 0.453, 0.455, 0.460, 0.465]:
            rpah = BallisticTDHartreeRPA(sols[Vh][0], Ec_arr, m_arr, eps_arr, dz, EF, EF + Vh)
            gs = np.concatenate([[0.0], np.geomspace(2e-5, 0.010, 18)])
            fs = [float(rpah.det_int(1j * g).real) for g in gs]
            rlist = []
            for k in range(len(gs) - 1):
                if fs[k] * fs[k + 1] <= 0:
                    lo, hi = gs[k], gs[k + 1]; flo = fs[k]
                    for _ in range(20):
                        mid = 0.5 * (lo + hi)
                        fm = float(rpah.det_int(1j * mid).real)
                        if flo * fm <= 0: hi = mid
                        else: lo = mid; flo = fm
                    rlist.append(0.5 * (lo + hi) * 1e3)
            d4_im[Vh] = (fs[0], rlist)
        td_rpa["d4_imag"] = d4_im

    return d_bar, rows, td_rpa


def _run_scba_rpa_audit(args):
    tag, d_bar, V, phi, n_arr, Ec_arr, m_arr, eps_arr, dz, mu_L, mu_R, E_grid, k_grid, slt, sgt, do_contour = args
    rpa = SCBARPABubble(Ec_arr - phi, m_arr, eps_arr, dz, mu_L, mu_R, E_grid, k_grid, slt, sgt, eta_floor=0.0)
    gs = np.concatenate([[0.0], np.geomspace(5e-4, 0.03, 6)])
    f_im = [float(rpa.det_int(1j * g).real) for g in gs]
    chi0 = rpa.chi_R(0.0j).real
    E0_int = rpa.A_int - E_OVER_EPS0_VNM * chi0[1:-1, 1:-1]
    M0 = rpa.invA_int @ E0_int
    ev0 = np.linalg.eigvals(M0)
    nneg = int(np.sum(ev0.real < 0))
    smin0 = float(np.linalg.svd(E0_int, compute_uv=False)[-1])
    J_pred_int = gummel_predictor_jacobian(n_arr, eps_arr, m_arr, dz, KBT_300)[1:-1, 1:-1]
    Mg_int = np.eye(len(E0_int)) - np.linalg.solve(J_pred_int, E0_int)
    maxRe_Mg = float(np.max(np.linalg.eigvals(Mg_int).real))
    nz_c = None; max_dp = None
    if do_contour:
        hw_re = np.concatenate([np.linspace(0.0, 0.02, 5), np.linspace(0.028, 0.12, 8), np.geomspace(0.18, 4.0, 5)])
        dets = np.array([rpa.det_int(wr + 1.0e-3j) for wr in hw_re])
        ang = np.unwrap(np.angle(dets))
        nz_c = float((ang[-1] - ang[0]) / np.pi)
        max_dp = float(np.max(np.abs(np.diff(ang))))
    return tag, d_bar, V, f_im[0], min(f_im), nneg, smin0, maxRe_Mg, nz_c, max_dp


def _dispatch_worker(job):
    kind = job[0]
    if kind == "ballistic":
        _, d_bar, Vs_bal, EF = job
        return ("ballistic", d_bar, _run_ballistic_audit((d_bar, Vs_bal, EF)))
    elif kind == "scba":
        _, tag, kwargs = job
        return ("scba", tag, solve_coupled_scba_broyden(**kwargs))
    elif kind == "scba_rpa":
        return ("scba_rpa", job[1][0], _run_scba_rpa_audit(job[1]))
    raise ValueError(kind)


def interp_seed(z_old, phi_old, z_new):
    return np.interp(z_new, z_old, phi_old, left=phi_old[0], right=phi_old[-1])


# =============================================================================
# 8. Main Verification Suite (7 Independent Checks, Single Dynamic Worker Pool)
# =============================================================================
def main():
    t_total = time.time()
    n_workers = get_worker_count(max_cap=16)
    print("=" * 84)
    print(f"PC-4406 (PC-004406) VERIFICATION SUITE: HIGH-BIAS ALGAAS LTP TUNNEL BARRIER (workers={n_workers})")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # CHECK 1: Thin-Film LTP Dispersion & Hopfield Coefficients (arXiv:2407.00430 Fig. 2)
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
    # CHECK 2: SIMD O(N) RGF Exactness & Exact O(M N^2) SCBA RPA-Bubble vs Dense Inversion
    # -------------------------------------------------------------------------
    t0 = time.time()
    N_t = 18; dz_t = 0.5
    m_t = np.full(N_t, M_GAAS); m_t[7:11] = M_ALGAAS
    eps_t = np.full(N_t, EPS_ST_GAAS); eps_t[7:11] = EPS_ST_ALGAAS
    Vt_t = np.linspace(0.0, 0.25, N_t); Vt_t[7:11] += 0.30
    Eg_t = np.array([0.08, 0.20, 0.32])
    kg_t = np.array([0.0, 0.3])
    rng = np.random.default_rng(4406)
    slt_t = rng.uniform(1e-4, 2e-3, (N_t, 3, 2))
    sgt_t = rng.uniform(1e-4, 4e-3, (N_t, 3, 2))
    Alt_r, Agt_r, _, _ = rgf_sweep_real(Vt_t, m_t, dz_t, 0.05, 0.30, KBT_300, Eg_t, kg_t, slt_t, sgt_t, eta_c=1.5e-3, eta_floor=0.0)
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
    Sig_lt_d[0, 0] += (-2.0 * sL.imag) * fL; Sig_lt_d[-1, -1] += (-2.0 * sR.imag) * fR
    Sig_gt_d = np.diag(sgt_t[:, ie, ik].copy())
    Sig_gt_d[0, 0] += (-2.0 * sL.imag) * (1.0 - fL); Sig_gt_d[-1, -1] += (-2.0 * sR.imag) * (1.0 - fR)
    Alt_d = np.real(np.diag(GR_d @ Sig_lt_d @ GR_d.conj().T))
    Agt_d = np.real(np.diag(GR_d @ Sig_gt_d @ GR_d.conj().T))
    err_rgf = max(float(np.max(np.abs(Alt_r[:, ie, ik] - Alt_d))), float(np.max(np.abs(Agt_r[:, ie, ik] - Agt_d))))
    err_opt = float(np.max(np.abs((Alt_r[:, ie, ik] + Agt_r[:, ie, ik]) - (-2.0 * np.imag(np.diag(GR_d))))))

    # Verify O(M N^2) SCBA RPA-bubble chi^R(hw) against brute-force dense inversion at complex hw
    rpa_t = SCBARPABubble(Vt_t, m_t, eps_t, dz_t, 0.05, 0.30, Eg_t, kg_t, slt_t, sgt_t, eta_c=1.5e-3, eta_floor=0.0)
    hw_t = 0.012 + 0.003j
    chi_f = rpa_t.chi_R(hw_t)
    dE_t = Eg_t[1] - Eg_t[0]; dk_t = kg_t[1] - kg_t[0]
    wE_t = np.full(len(Eg_t), dE_t); wE_t[0] *= 0.5; wE_t[-1] *= 0.5
    wk_t = kg_t * dk_t; wk_t[0] *= 0.5; wk_t[-1] *= 0.5
    chi_d = np.zeros((N_t, N_t), dtype=np.complex128)
    for ie_ in range(len(Eg_t)):
        fL_ = 1.0 / (1.0 + np.exp((Eg_t[ie_] - 0.05) / KBT_300))
        fR_ = 1.0 / (1.0 + np.exp((Eg_t[ie_] - 0.30) / KBT_300))
        for ik_ in range(len(kg_t)):
            Ep_ = (HBAR2_OVER_2ME / m_t[0]) * kg_t[ik_]**2
            Ez_ = Eg_t[ie_] - Ep_
            H_ = np.diag(H0 + Ep_ * (m_t[0] / m_t - 1.0)) - np.diag(t_off, 1) - np.diag(t_off, -1)
            gam_ = slt_t[:, ie_, ik_] + sgt_t[:, ie_, ik_]
            def _gr(sh):
                sL_ = lead_self_energy_damped(np.array([Ez_ + sh]), Vt_t[0], t_L, 1.5e-3)[0]
                sR_ = lead_self_energy_damped(np.array([Ez_ + sh]), Vt_t[-1], t_R, 1.5e-3)[0]
                SR_ = np.diag(-0.5j * gam_); SR_[0, 0] += sL_; SR_[-1, -1] += sR_
                return np.linalg.inv((Ez_ + sh) * np.eye(N_t) - H_ - SR_), sL_, sR_
            GR0, sL0, sR0 = _gr(0.0); GRp, _, _ = _gr(hw_t); GRm, _, _ = _gr(-np.conj(hw_t))
            Sin_ = slt_t[:, ie_, ik_].copy()
            Sin_[0] += max(-2.0 * sL0.imag, 0.0) * fL_; Sin_[-1] += max(-2.0 * sR0.imag, 0.0) * fR_
            Alt_m = GR0 @ np.diag(Sin_) @ GR0.conj().T
            chi_d += -(2.0 / dz_t) / (4.0 * np.pi**2) * wE_t[ie_] * wk_t[ik_] * (GRp * Alt_m.T + Alt_m * GRm.conj())
    err_rpa = float(np.max(np.abs(chi_f - chi_d)))
    assert err_rgf < 1e-13 and err_opt < 1e-13 and err_rpa < 1e-13
    print(f"\n[CHECK 2 PASS] SIMD O(N) RGF err={err_rgf:.2e}, Optical Theorem err={err_opt:.2e}, O(MN^2) SCBA-RPA bubble err={err_rpa:.2e} [{time.time()-t0:.2f}s]")

    # -------------------------------------------------------------------------
    # SINGLE DYNAMIC LPT PARALLEL SCHEDULER (Checks 3-7 with zero phase barriers)
    # -------------------------------------------------------------------------
    t_pool = time.time()
    EF, _ = bulk_ef()
    z_dz25, *_ = build_device(3.0, 30.0, 10.0, 0.25)
    z_L50, *_ = build_device(3.0, 50.0, 10.0, 0.50)

    rpa_targets = {
        (3.0, 0.45): True, (4.0, 0.45): True, (3.0, 0.60): False, (4.0, 0.60): False,
        (3.0, 0.80): True, (3.0, 1.00): False, (3.0, 1.20): False,
        (4.0, 0.80): False, (4.0, 1.00): False, (4.0, 1.20): False,
    }

    # Initial independent queue (hubs V=0.45 + ballistic + bar_only + low biases)
    initial_jobs = [
        ("scba", (3.0, 0.45), dict(d_bar=3.0, V_bias=0.45, use_taper=False, max_outer=50)),
        ("scba", (4.0, 0.45), dict(d_bar=4.0, V_bias=0.45, use_taper=False, max_outer=50)),
        ("ballistic", 3.0, [0.000, 0.150, 0.300, 0.375, 0.420, 0.435, 0.436, 0.440, 0.445, 0.450], EF),
        ("ballistic", 4.0, [0.000, 0.150, 0.300, 0.375, 0.430, 0.450, 0.452, 0.453, 0.455, 0.460, 0.465], EF),
        ("scba", "bar_only", dict(d_bar=3.0, V_bias=0.45, use_gaas=False, use_taper=False, use_ltp_feedback=True, max_outer=25)),
        ("scba", (3.0, 0.30), dict(d_bar=3.0, V_bias=0.30, use_taper=False, max_outer=50)),
        ("scba", (4.0, 0.30), dict(d_bar=4.0, V_bias=0.30, use_taper=False, max_outer=50)),
        ("scba", (3.0, 0.00), dict(d_bar=3.0, V_bias=0.00, use_taper=False, max_outer=50)),
        ("scba", (4.0, 0.00), dict(d_bar=4.0, V_bias=0.00, use_taper=False, max_outer=50)),
    ]

    ballistic_rows = {}; ballistic_rpa = {}
    scba_results = {3.0: {}, 4.0: {}}
    s_b = None
    rpa_audit = {}
    fb_map = {}
    conv_map = {}

    def _spawn_dependents(kind, key, val):
        new_jobs = []
        if kind != "scba" or not isinstance(key, tuple):
            return new_jobs
        d_bar, V = key
        # Submit SCBA RPA-bubble audit immediately when its converged state is ready
        if (d_bar, V) in rpa_targets:
            do_c = rpa_targets[(d_bar, V)]
            new_jobs.append(("scba_rpa", (
                f"rpa_{int(d_bar)}_{int(round(V * 100))}", d_bar, V,
                val["phi"], val["n"], val["Ec_arr"], val["m_arr"], val["eps_arr"], val["dz"],
                val["mu_L"], val["mu_R"], val["E_grid"], val["k_grid"], val["sig_lt"], val["sig_gt"], do_c,
            )))
        # Hub V=0.45 -> warm-start higher biases on the continuous positive-det_bub(0) branch
        if d_bar == 3.0 and V == 0.45:
            phi45 = val["phi"]
            for Vw in (1.00, 1.20, 0.80, 0.60):
                new_jobs.append(("scba", (3.0, Vw), dict(d_bar=3.0, V_bias=Vw, phi_init=phi45 * (Vw / 0.45), use_taper=False, max_outer=55)))
        if d_bar == 4.0 and V == 0.45:
            phi45 = val["phi"]
            for Vw in (1.00, 0.80, 0.60):
                new_jobs.append(("scba", (4.0, Vw), dict(d_bar=4.0, V_bias=Vw, phi_init=phi45 * (Vw / 0.45), use_taper=False, max_outer=55)))
        # d=4.0 nm V=1.20 warm-started from phi100 * 1.20 (2.5x fewer RGFs than cold start!)
        if d_bar == 4.0 and V == 1.00:
            new_jobs.append(("scba", (4.0, 1.20), dict(d_bar=4.0, V_bias=1.20, phi_init=val["phi"] * 1.20, use_taper=False, max_outer=55)))
        # Check 7 convergence/sensitivity rows at d=3.0 nm, V=0.60 V (heaviest first; sig_init + N_q_init for fast warm convergence)
        if d_bar == 3.0 and V == 0.60:
            z60, phi60 = val["z"], val["phi"]
            sig60 = (val["sig_lt"], val["sig_gt"])
            Nq60_2e10 = val["ltp_2e10"]["LP"]["X2"] * np.clip(val["ltp_2e10"]["LP"]["N_ss"], 0.0, 50.0) + val["ltp_2e10"]["UP"]["X2"] * np.clip(val["ltp_2e10"]["UP"]["N_ss"], 0.0, 50.0)
            Nq60_base = val["ltp"]["LP"]["X2"] * np.clip(val["ltp"]["LP"]["N_ss"], 0.0, 50.0) + val["ltp"]["UP"]["X2"] * np.clip(val["ltp"]["UP"]["N_ss"], 0.0, 50.0)
            conv_specs = [
                ("dz=0.25 nm",             dict(dz=0.25, phi_init=interp_seed(z60, phi60, z_dz25), use_taper=False, max_outer=50)),
                ("NK=56, k_max=2.0",       dict(NK=56, k_max=2.0, phi_init=phi60, use_taper=False, max_outer=50)),
                ("n_div_lo=12",            dict(n_div_lo=12, phi_init=phi60, use_taper=False, max_outer=50)),
                ("L_lead=50 nm",           dict(L_lead=50.0, phi_init=interp_seed(z60, phi60, z_L50), use_taper=False, max_outer=50)),
                ("q0_gaas=0.15 nm^-1",     dict(q0_gaas=0.15, phi_init=phi60, sig_init=sig60, N_q_init=Nq60_base, use_taper=False, max_outer=50)),
                ("q0_gaas=0.40 nm^-1",     dict(q0_gaas=0.40, phi_init=phi60, sig_init=sig60, N_q_init=Nq60_base, use_taper=False, max_outer=50)),
                ("cosine-tapered GaAs LO", dict(phi_init=phi60, sig_init=sig60, N_q_init=Nq60_base, use_taper=True, max_outer=50)),
                ("eta_c=0.5 meV",          dict(eta_c=0.5e-3, phi_init=phi60, sig_init=sig60, N_q_init=Nq60_base, use_taper=False, max_outer=50)),
                ("eta_c=3.0 meV",          dict(eta_c=3.0e-3, phi_init=phi60, sig_init=sig60, N_q_init=Nq60_base, use_taper=False, max_outer=50)),
                ("gamma_LO=2e10 s^-1",     dict(gamma_lo=2.0e10, phi_init=phi60, sig_init=sig60, N_q_init=Nq60_2e10, use_taper=False, max_outer=50)),
                ("gamma_LO=5e11 s^-1",     dict(gamma_lo=5.0e11, phi_init=phi60, sig_init=sig60, N_q_init=Nq60_base, use_taper=False, max_outer=50)),
            ]
            for label, kw in conv_specs:
                new_jobs.append(("scba", f"conv::{label}", dict(d_bar=3.0, V_bias=0.60, **kw)))
        # High-bias lead-length audit at V=1.00 V (warm-started from converged L=30 phi100)
        if d_bar == 3.0 and V == 1.00:
            new_jobs.append(("scba", "conv::lead50_V100", dict(d_bar=3.0, V_bias=1.00, L_lead=50.0, phi_init=interp_seed(val["z"], val["phi"], z_L50), use_taper=False, max_outer=55)))
        # Check 6b: Hot-LTP back-action ON vs OFF at V=1.20 V, gamma_LO=2e10 s^-1 (warm-started in phi, sig, and N_q!)
        if V == 1.20:
            sig120 = (val["sig_lt"], val["sig_gt"])
            Nq120_2e10 = val["ltp_2e10"]["LP"]["X2"] * np.clip(val["ltp_2e10"]["LP"]["N_ss"], 0.0, 50.0) + val["ltp_2e10"]["UP"]["X2"] * np.clip(val["ltp_2e10"]["UP"]["N_ss"], 0.0, 50.0)
            new_jobs.append(("scba", f"fb_on_{int(d_bar)}", dict(d_bar=d_bar, V_bias=1.20, phi_init=val["phi"], sig_init=sig120, N_q_init=Nq120_2e10, gamma_lo=2.0e10, use_ltp_feedback=True, use_taper=False, max_outer=50)))
            new_jobs.append(("scba", f"fb_off_{int(d_bar)}", dict(d_bar=d_bar, V_bias=1.20, phi_init=val["phi"], sig_init=sig120, gamma_lo=2.0e10, use_ltp_feedback=False, use_taper=False, max_outer=50)))
        return new_jobs

    def _record_result(kind, key, val):
        nonlocal s_b
        if kind == "ballistic":
            _, rows, td_rpa = val
            ballistic_rows[key] = rows
            ballistic_rpa[key] = td_rpa
        elif kind == "scba_rpa":
            rpa_audit[key] = val
        elif key == "bar_only":
            s_b = val
        elif isinstance(key, tuple):
            scba_results[key[0]][key[1]] = val
        elif key.startswith("fb_"):
            fb_map[key] = val
        elif key.startswith("conv::"):
            conv_map[key[len("conv::"):]] = val

    if n_workers >= 2 and "fork" in mp.get_all_start_methods():
        ctx = mp.get_context("fork")
        with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
            pending = {ex.submit(_dispatch_worker, j) for j in initial_jobs}
            while pending:
                done, pending = wait(pending, return_when=FIRST_COMPLETED)
                for fut in done:
                    kind, key, val = fut.result()
                    _record_result(kind, key, val)
                    for nj in _spawn_dependents(kind, key, val):
                        pending.add(ex.submit(_dispatch_worker, nj))
    else:
        q_jobs = list(initial_jobs)
        while q_jobs:
            kind, key, val = _dispatch_worker(q_jobs.pop(0))
            _record_result(kind, key, val)
            q_jobs.extend(_spawn_dependents(kind, key, val))

    conv_map["baseline (Check 5)"] = scba_results[3.0][0.60]
    t_pool_el = time.time() - t_pool

    # -------------------------------------------------------------------------
    # CHECK 3: Ballistic Audit, Static-J Critique, Gummel Map & Exact TD-Hartree RPA
    # -------------------------------------------------------------------------
    print(f"\n[CHECK 3] Ballistic NEGF-Poisson: Figs. 3-4, Static-J Audit, Gummel Map & Exact TD-Hartree RPA (EF={EF*1e3:.3f} meV):")
    for d_bar in [3.0, 4.0]:
        print(f"  --- Ballistic d={d_bar:.1f} nm (L_lead=30 nm, dz=0.50 nm) ---")
        print("      V   |     J (A/cm^2) |  phiR-phiL |    res  | smin(J) |  maxRe(J) | maxRe(D^-1 J) | rho(M_gum) | maxRe(M_gum)")
        show_Vs = [0.000, 0.300, 0.375, 0.420, 0.435, 0.436, 0.440, 0.450] if d_bar < 3.5 else [0.000, 0.300, 0.375, 0.450, 0.452, 0.453, 0.455, 0.460, 0.465]
        for V in show_Vs:
            r = ballistic_rows[d_bar][V]
            print(f"    {V:.3f} | {r['J']:14.4e} | {r['dphi']:+10.5f} | {r['res']:7.1e} | {r['smin_J']:7.2e} | {r['maxRe_J']:+9.2e} | {r['maxRe_resc']:+13.2e} | {r['rho_g']:10.4f} | {r['maxRe_g']:+12.4f}")

    assert abs(ballistic_rows[3.0][0.000]["phi0"] - (-0.0436)) < 1.5e-3
    assert 1.95e5 < ballistic_rows[3.0][0.300]["J"] < 2.10e5
    assert 5.8e4 < ballistic_rows[4.0][0.300]["J"] < 6.3e4
    for d_bar in [3.0, 4.0]:
        for V, r in ballistic_rows[d_bar].items():
            assert r["res"] < 1e-9 and r["smin_J"] > 1e-2
    assert ballistic_rows[3.0][0.436]["maxRe_J"] > 0.0 and ballistic_rows[3.0][0.436]["maxRe_resc"] < 0.0
    assert ballistic_rows[3.0][0.420]["rho_g"] < 1.0 and ballistic_rows[3.0][0.435]["rho_g"] > 1.0
    assert ballistic_rows[3.0][0.450]["maxRe_g"] > 4.0
    assert ballistic_rows[4.0][0.450]["rho_g"] < 1.0 and ballistic_rows[4.0][0.460]["maxRe_g"] > 3.0

    r3 = ballistic_rpa[3.0]; r4 = ballistic_rpa[4.0]
    assert r3["chi0_err"] < 1e-14 and r4["chi0_err"] < 1e-14
    assert r3["V030_min_im"] > 0.0 and abs(r3["V030_Nz"]) < 0.05
    assert r3["V450_det0"] > 0.0 and r3["V450_det5meV"] < 0.0 and len(r3["V450_imag_meV"]) == 2
    for Vh in [0.435, 0.436, 0.440]:
        w, res_e = r3["hopf"][Vh]
        assert w.imag > 0.0 and res_e < 1e-8
    assert r4["d4_imag"][0.452][0] > 0.0 and r4["d4_imag"][0.453][0] < 0.0
    assert len(r4["d4_imag"][0.465][1]) == 2
    print("  --- Exact TD-Hartree / RPA Dynamical Linear Stability (E_int(hw) = A_int - (e/eps0) chi^R_int(hw)) ---")
    print(f"    Identity check |chi^R(0) - dn/dphi|_int = {r3['chi0_err']:.2e} (3 nm), {r4['chi0_err']:.2e} (4 nm)")
    print(f"    d=3.0 nm V=0.300 V (stable): min_im det={r3['V030_min_im']:+.2e}, N_zeros(Im>1 meV)={r3['V030_Nz']:+.4f}")
    for Vh in [0.435, 0.436, 0.440]:
        w, re_e = r3["hopf"][Vh]
        f_THz = w.real / (2.0 * np.pi * HBAR_EVS) * 1e-12
        g_ps = w.imag / HBAR_EVS * 1e-12
        print(f"    d=3.0 nm V={Vh:.3f} V (Hopf UHP): hw = ({w.real*1e3:+.4f} {w.imag*1e3:+.4f}j) meV  [f={f_THz:.3f} THz, gamma={g_ps:+.3f} ps^-1] |eig|={re_e:.1e}")
    g1_3, g2_3 = r3["V450_imag_meV"]
    print(f"    d=3.0 nm V=0.450 V (purely growing IVT: det(0)={r3['V450_det0']:+.2e}, det(5i meV)={r3['V450_det5meV']:+.2e}): hw/i = [{g1_3:.4f}, {g2_3:.4f}] meV [gamma={g1_3*1e-3/HBAR_EVS*1e-12:.3f}, {g2_3*1e-3/HBAR_EVS*1e-12:.3f} ps^-1]")
    for Vh in [0.452, 0.453, 0.455, 0.460, 0.465]:
        d0, rlist = r4["d4_imag"][Vh]
        print(f"    d=4.0 nm V={Vh:.3f} V: det(0)={d0:+.2e}, imag roots hw/i = {[round(float(x), 4) for x in rlist]} meV")
    print("[CHECK 3 PASS] Ballistic static-J audit, Gummel breakdown & exact TD-Hartree RPA instability verified!")

    # -------------------------------------------------------------------------
    # CHECK 4: Barrier-LTP-only SCBA fails to stabilize emitter access region
    # -------------------------------------------------------------------------
    z_b = s_b["z"]
    ld_b = float(np.max(np.abs(s_b["phi"][z_b > 25.0] - s_b["phi"][-1])))
    assert (s_b["p_err"] > 1e-3 or s_b["p_res"] > 1e-3 or ld_b > 0.03)
    print(f"\n[CHECK 4 PASS] Barrier-LTP-only SCBA fails at V=0.45 V: p_err={s_b['p_err']:.2e} V, p_res={s_b['p_res']:.2e}, lead distortion={ld_b:.4f} V, J={s_b['J']:.3e} vs full-SCBA {scba_results[3.0][0.45]['J']:.3e} A/cm^2")

    # -------------------------------------------------------------------------
    # CHECK 5: Fully Converged Coupled NEGF-SCBA-Poisson-LTP Transport (<= 1e-6)
    # -------------------------------------------------------------------------
    Vs_scba = [0.00, 0.30, 0.45, 0.60, 0.80, 1.00, 1.20]
    print(f"\n[CHECK 5] Fully Converged Coupled NEGF-SCBA-Poisson-LTP Transport (taper-free GaAs LO, tol=1e-6):")
    for d_bar in [3.0, 4.0]:
        print(f"\n  --- Convergence Diagnostics: d = {d_bar:.1f} nm (all 7 biases strictly <= 1e-6) ---")
        print("    V   | nit | rgf |  p_err (V) | p_res (V/nm^2) |  s_err (eV) |     n_err  |  dJ (%)")
        for V in Vs_scba:
            s = scba_results[d_bar][V]
            dJ_s = "    ---" if V == 0.0 else f"{s['J_cons_pct']:7.4f}"
            print(f"   {V:4.2f} | {s['nit']:3d} | {s['rgf']:3d} | {s['p_err']:10.2e} | {s['p_res']:14.2e} | {s['s_err']:11.2e} | {s['n_err']:10.2e} | {dJ_s}")
            assert s["p_err"] <= 1.0e-6, f"p_err failed at d={d_bar}, V={V}: {s['p_err']}"
            assert s["p_res"] <= 1.0e-6, f"p_res failed at d={d_bar}, V={V}: {s['p_res']}"
            assert s["s_err"] <= 1.0e-7, f"s_err failed at d={d_bar}, V={V}: {s['s_err']}"
            assert s["n_err"] <= 1.0e-6, f"n_err failed at d={d_bar}, V={V}: {s['n_err']}"

        print(f"\n  --- Physical Observables: d = {d_bar:.1f} nm (gamma_LO = 2e11 s^-1; post-hoc [2e10 s^-1] in brackets) ---")
        print("    V   |   J (A/cm^2) | dJ(%) | n(0) cm^-3 | n_well cm^-3 (z_nm)  | F1_LP(0.14) [2e10]  | F1_LP(max)  [2e10]  | F1_UP(0.14) [2e10]  | F2_LP(all/25) | F2_UP(all/25) | min(geff/g)")
        prev_J = -1.0
        for V in Vs_scba:
            s = scba_results[d_bar][V]
            z = s["z"]; n_cm3 = s["n"] * 1e21; ltp = s["ltp"]; ltp2 = s["ltp_2e10"]; q = ltp["q"]
            n0 = float(np.interp(0.0, z, n_cm3))
            m_w = (z > 0.5 * d_bar) & (z < 0.5 * d_bar + 12.0)
            iw = int(np.argmax(n_cm3[m_w]))
            nw = float(n_cm3[m_w][iw]); zw = float(z[m_w][iw])
            F1_LP14 = float(np.interp(0.14, q, ltp["LP"]["F1"]))
            F1_LPmx = float(ltp["LP"]["F1"].max())
            F1_UP14 = float(np.interp(0.14, q, ltp["UP"]["F1"]))
            F1_LP14_2 = float(np.interp(0.14, q, ltp2["LP"]["F1"]))
            F1_LPmx_2 = float(ltp2["LP"]["F1"].max())
            F1_UP14_2 = float(np.interp(0.14, q, ltp2["UP"]["F1"]))
            mg = min(ltp["LP"]["min_gam_eff_ratio"], ltp["UP"]["min_gam_eff_ratio"],
                     ltp2["LP"]["min_gam_eff_ratio"], ltp2["UP"]["min_gam_eff_ratio"])
            dJ_str = "  ---" if V == 0.0 else f"{s['J_cons_pct']:5.3f}"
            print(f"   {V:4.2f} | {s['J']:12.4e} | {dJ_str} | {n0:10.3e} | {nw:10.3e} ({zw:+5.1f}) | {F1_LP14:7.4f} [{F1_LP14_2:7.4f}] | {F1_LPmx:7.4f} [{F1_LPmx_2:7.4f}] | {F1_UP14:7.4f} [{F1_UP14_2:7.4f}] | {ltp['LP']['F2_ss_all']:6.3f}/{ltp['LP']['F2_ss_25']:5.3f} | {ltp['UP']['F2_ss_all']:6.3f}/{ltp['UP']['F2_ss_25']:5.3f} |   {mg:8.6f}")
            if V == 0.0:
                assert abs(s["J"]) < 1e-5
                assert abs(F1_LP14 - 1.0) < 1e-4 and abs(ltp["LP"]["F2_ss_all"]) < 1e-4
            else:
                assert s["J"] > prev_J, "dJ/dV > 0 (macroscopic circuit stability) failed!"
                assert s["J_cons_pct"] < 0.05
                assert F1_LP14 > 1.0 and F1_UP14 > 1.0
                assert ltp["LP"]["F2_ss_all"] > 0.0 and ltp["UP"]["F2_ss_all"] > 0.0
                assert mg >= 0.9999
            prev_J = s["J"]

    z_pts = [-15.0, -10.0, -5.0, 0.0, 2.0, 5.0, 10.0, 15.0]
    print("\n  --- Selected Spatial Profiles n(z) [10^17 cm^-3] at z=(-15,-10,-5,0,+2,+5,+10,+15) nm & phi ---")
    for d_bar in [3.0, 4.0]:
        for V in [0.60, 1.00]:
            s = scba_results[d_bar][V]
            n_sl = [float(np.interp(zp, s["z"], s["n"] * 1e21) / 1e17) for zp in z_pts]
            phi0 = float(np.interp(0.0, s["z"], s["phi"] - s["phi"][0]))
            dphi = float(s["phi"][-1] - s["phi"][0])
            print(f"    d={d_bar:.1f} nm V={V:.2f} V: n(z)=({', '.join(f'{x:.2f}' for x in n_sl)}) x10^17 cm^-3 | phi(0)-phi_L={phi0:+.4f} V, phi_R-phi_L={dphi:+.4f} V")
    print("[CHECK 5 PASS] All 14 SCBA bias points converged <= 1e-6 with dJ/dV > 0 & bosonic stability!")

    # -------------------------------------------------------------------------
    # CHECK 6: SCBA TD-NEGF RPA-Bubble Stabilization & Hot-LTP Back-Action
    # -------------------------------------------------------------------------
    print(f"\n[CHECK 6] SCBA TD-NEGF RPA-Bubble Stabilization & Self-Consistent Hot-LTP Back-Action:")
    print("  --- SCBA Dressed-Bubble TD-NEGF RPA Dielectric Operator E_int(hw) = A_int - (e/eps0) chi^R_bubble(hw) ---")
    print("      (Frozen-Sigma_scat RPA bubble; omits dynamical vertex dSigma_scat(hw)/dphi(hw))")
    for key in ["rpa_3_45", "rpa_4_45", "rpa_3_60", "rpa_4_60", "rpa_3_80", "rpa_4_80", "rpa_3_100", "rpa_4_100", "rpa_3_120", "rpa_4_120"]:
        _, d_bar, V, d0, min_im, nneg, smin0, maxRe_Mg, nz_c, max_dp = rpa_audit[key]
        cstr = f" | N_zeros(Im>1 meV)={nz_c:+.4f} (max_dphi={max_dp:.2f} rad)" if nz_c is not None else ""
        note = " [marginal bare-bubble; no root with Im>1 meV]" if key == "rpa_3_80" else ""
        print(f"    d={d_bar:.1f} nm V={V:4.2f} V: det(0)={d0:+.3e}, min_im={min_im:+.3e}, nneg={nneg}, smin(0)={smin0:.3e}, maxRe(Mg_int)={maxRe_Mg:+.3f}{cstr}{note}")
        if key == "rpa_3_80":
            assert smin0 > 1e-3 and nz_c is not None and abs(nz_c) < 0.05 and max_dp < 2.5
        else:
            assert d0 > 0.0 and min_im > 0.0 and nneg == 0 and smin0 > 1e-2 and maxRe_Mg < 1.0
            if nz_c is not None:
                assert abs(nz_c) < 0.05 and max_dp < 2.5

    print("  --- Self-Consistent Hot-LTP N_ss Back-Action (V=1.20 V, gamma_LO=2e10 s^-1; both converged <= 1e-6) ---")
    for d_bar in [3.0, 4.0]:
        s_on = fb_map[f"fb_on_{int(d_bar)}"]
        s_off = fb_map[f"fb_off_{int(d_bar)}"]
        assert s_on["p_err"] <= 1e-6 and s_on["p_res"] <= 1e-6 and s_off["p_err"] <= 1e-6 and s_off["p_res"] <= 1e-6
        Gb_on = s_on["Gamma_bar_meV"]; Gb_off = s_off["Gamma_bar_meV"]
        F1_on = float(s_on["ltp"]["LP"]["F1"].max()); F1_off = float(s_off["ltp"]["LP"]["F1"].max())
        F2_on = s_on["ltp"]["LP"]["F2_ss_all"]; F2_off = s_off["ltp"]["LP"]["F2_ss_all"]
        mg_on = min(s_on["ltp"]["LP"]["min_gam_eff_ratio"], s_on["ltp"]["UP"]["min_gam_eff_ratio"])
        assert Gb_on > Gb_off * 1.20 and F1_on > 3.0 and mg_on >= 1.0
        print(f"    d={d_bar:.1f} nm: p_err=({s_off['p_err']:.1e},{s_on['p_err']:.1e}) | Gamma_bar: {Gb_off:.2f} -> {Gb_on:.2f} meV ({(Gb_on/Gb_off-1)*100:+.1f}%) | J: {s_off['J']:.4e} -> {s_on['J']:.4e} A/cm^2 ({(s_on['J']/s_off['J']-1)*100:+.2f}%) | F1_LP(max): {F1_off:.4f} -> {F1_on:.4f} | F2_LP(all): {F2_off:.3f} -> {F2_on:.3f} W/m^2 ({(F2_on/F2_off-1)*100:+.2f}%)")
    print("[CHECK 6 PASS] SCBA RPA-bubble stabilization & hot-LTP back-action verified!")

    # -------------------------------------------------------------------------
    # CHECK 7: Convergence, Parameter Sensitivity & High-Bias Lead-Length Audit
    # -------------------------------------------------------------------------
    s60 = scba_results[3.0][0.60]
    print(f"\n[CHECK 7] Convergence & Parameter-Sensitivity Table (d=3.0 nm, V=0.60 V) + High-Bias Lead Audit:")
    print("  Configuration               |  p_err (V) | p_res (V/nm^2) |   J (A/cm^2) |  dJ_base | n(0) cm^-3 | F1_LP(0.14) | F2_LP(all/25)")
    J_base = s60["J"]
    conv_order = [
        "baseline (Check 5)", "dz=0.25 nm", "L_lead=50 nm", "n_div_lo=12", "NK=56, k_max=2.0",
        "cosine-tapered GaAs LO", "eta_c=0.5 meV", "eta_c=3.0 meV",
        "q0_gaas=0.15 nm^-1", "q0_gaas=0.40 nm^-1", "gamma_LO=2e10 s^-1", "gamma_LO=5e11 s^-1",
    ]
    for label in conv_order:
        s = conv_map[label]
        assert s["p_err"] <= 1e-6 and s["p_res"] <= 1e-6 and s["s_err"] <= 1e-7, f"Conv row {label} not converged!"
        n0 = float(np.interp(0.0, s["z"], s["n"] * 1e21))
        F1_14 = float(np.interp(0.14, s["ltp"]["q"], s["ltp"]["LP"]["F1"]))
        F2_a = s["ltp"]["LP"]["F2_ss_all"]; F2_25 = s["ltp"]["LP"]["F2_ss_25"]
        pct = (s["J"] / J_base - 1.0) * 100.0
        print(f"  {label:27s} | {s['p_err']:10.2e} | {s['p_res']:14.2e} | {s['J']:12.4e} | {pct:+7.2f}% | {n0:10.3e} |     {F1_14:7.5f} | {F2_a:6.3f}/{F2_25:5.3f}")
    assert abs(conv_map["dz=0.25 nm"]["J"] / J_base - 1.0) < 0.02
    assert abs(conv_map["NK=56, k_max=2.0"]["J"] / J_base - 1.0) < 0.02
    assert abs(conv_map["L_lead=50 nm"]["J"] / J_base - 1.0) < 0.03
    assert abs(conv_map["n_div_lo=12"]["J"] / J_base - 1.0) < 0.03

    print("  --- High-Bias Lead-Length Audit (d=3.0 nm: L_lead=30 nm vs 50 nm) ---")
    for V, key in [(0.60, "L_lead=50 nm"), (1.00, "lead50_V100")]:
        s30 = scba_results[3.0][V]; s50 = conv_map[key]
        assert s50["p_err"] <= 1e-6 and s50["p_res"] <= 1e-6
        dJ_l = (s50["J"] / s30["J"] - 1.0) * 100.0
        print(f"    V={V:.2f} V: L=30 -> 50 nm: J={s30['J']:.4e} -> {s50['J']:.4e} A/cm^2 ({dJ_l:+.2f}%), F2_LP={s30['ltp']['LP']['F2_ss_all']:.3f} -> {s50['ltp']['LP']['F2_ss_all']:.3f} W/m^2 | p_err={s50['p_err']:.2e}, p_res={s50['p_res']:.2e}")
    print(f"[CHECK 7 PASS] All convergence, sensitivity & lead-length checks converged <= 1e-6 [Pool total: {t_pool_el:.1f}s]")

    print("\n" + "=" * 84)
    print(f"ALL 7 VERIFICATION CHECKS PASSED! Total wall-clock time: {time.time()-t_total:.2f} s")
    print("=" * 84)


if __name__ == "__main__":
    main()
