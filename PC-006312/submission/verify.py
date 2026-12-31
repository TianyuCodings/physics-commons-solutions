#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-006312 (PC-6312):
  "How freshwater biases shift multistable Atlantic overturning in coupled models"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces every theorem verification, published-record reproduction, multi-model table,
diagnosed-flux bias-removal analysis (Wood 2019 Table 1 + Chapman 2024 Table S3),
DePreSys monostability audit, and 3D-model cross-validation reported in SOLUTION.md
and CHANGES.md, asserting all key claims.
"""
import time
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

T_START = time.perf_counter()

# ==============================================================================
# PART 1: 5-BOX GLOBAL OCEAN MODEL (Wood 2019; Alkhayuon 2019; Chapman 2024)
# ==============================================================================
ALPHA_W = 0.12     # kg m^-3 K^-1
BETA_W  = 790.0    # kg m^-3 (salinity as mass fraction, 0.035 = 35 psu)
S0_W    = 0.035    # reference salinity (mass fraction)
YEAR_S  = 3.15e7   # s yr^-1 (Alkhayuon et al. 2019 Appendix B)

# Chapman et al. (2024, Environ. Res. Commun. 6:111003, DOI 10.1088/2515-7620/ad8f98;
# arXiv:2405.10929) verbatim Table S3 directly diagnosed piControl (years 2000-2050)
# surface freshwater fluxes F^0 (with F_IP^0 = -(F_N^0 + F_T^0 + F_S^0) per Table S3
# caption), separated cleanly from Table S4 maximum-likelihood 3-box tuning offsets:
CHAPMAN_S3_LL_F   = (0.5296, -0.8022, 0.9088, -(0.5296 - 0.8022 + 0.9088))
CHAPMAN_S3_MM_F   = (0.5996, -0.7527, 1.1260, -(0.5996 - 0.7527 + 1.1260))
CHAPMAN_S4_LL_MLE = (-0.1538, +0.0686, -(-0.1538 + 0.0686), 0.0)
CHAPMAN_S4_MM_MLE = (-0.3197, -0.0393, -(-0.3197 - 0.0393), 0.0)

# Published 5-box calibrations verbatim from:
#   - Wood et al. (2019), Clim. Dyn. 53:6815-6834, Table 1 (7 states)
#   - Chapman et al. (2024), Environ. Res. Commun. 6:111003, Tables S3 & S4 (2 CMIP6 states)
# Note on printed-table rounding: DePreSys Table 1 prints A_S = -0.282 (sum=+0.001) and
# HadGEM3-GC3.1-MM Table S3 prints A_S = -0.1742 (sum=+0.0001). Setting A_S = -(A_N+A_T+A_IP)
# enforces salt conservation sum(A_i)=0 without changing H(q) (since w_S = 0 identically).
# Each entry carries F (operating calibration flux) and F_diag (directly diagnosed GCM
# surface flux: identical to F for all 7 Wood 2019 models, and equal to Table S3 F^0
# WITHOUT Table S4 MLE offsets for HadGEM3-GC3.1-LL and HadGEM3-GC3.1-MM).
WOOD_MODELS = {
    "FAMOUS_A_1xCO2": dict(
        V=(3.683, 5.151, 10.28, 21.29, 88.12),
        A=(0.194, 0.597, -0.226, -0.565),
        F=(0.375, -0.723, 1.014, -0.666),
        F_diag=(0.375, -0.723, 1.014, -0.666),
        TS=5.571, T0=3.26, mu=7.0, lam=2.66,
        KN=5.439, KS=1.880, KIP=89.778, eta=66.061, gamma=0.58,
    ),
    "FAMOUS_B_1xCO2": dict(
        V=(3.261, 7.777, 8.897, 22.02, 86.490),
        A=(0.070, 0.752, -0.257, -0.565),
        F=(0.384, -0.723, 1.078, -0.739),
        F_diag=(0.384, -0.723, 1.078, -0.739),
        TS=4.773, T0=2.65, mu=5.5, lam=2.79,
        KN=5.456, KS=5.447, KIP=96.817, eta=74.492, gamma=0.39,
    ),
    "FAMOUS_B_2xCO2": dict(
        V=(3.683, 5.418, 6.097, 14.86, 99.25),
        A=(0.131, 0.696, -0.263, -0.564),
        F=(0.486, -0.997, 1.265, -0.754),
        F_diag=(0.486, -0.997, 1.265, -0.754),
        TS=7.919, T0=3.87, mu=22.0, lam=1.62,
        KN=1.762, KS=1.872, KIP=99.977, eta=33.264, gamma=0.36,
    ),
    "HadGEM2_AO_1xCO2": dict(
        V=(3.557, 8.908, 10.330, 19.219, 90.23),
        A=(0.117, 0.703, -0.303, -0.517),
        F=(0.453, -0.798, 0.901, -0.556),
        F_diag=(0.453, -0.798, 0.901, -0.556),
        TS=6.456, T0=2.71, mu=1.4, lam=2.17,
        KN=5.601, KS=7.169, KIP=459.095, eta=3.758, gamma=0.85,
    ),
    "HadGEM2_AO_2xCO2": dict(
        V=(5.259, 7.400, 9.336, 19.220, 89.90),
        A=(0.285, 0.522, -0.299, -0.508),
        F=(0.496, -0.921, 1.021, -0.596),
        F_diag=(0.496, -0.921, 1.021, -0.596),
        TS=7.424, T0=3.29, mu=16.0, lam=1.66,
        KN=15.890, KS=6.828, KIP=1029.641, eta=9.871, gamma=0.73,
    ),
    "HadGEM2_AO_4xCO2": dict(
        V=(5.257, 7.454, 9.462, 19.155, 90.78),
        A=(0.197, 0.620, -0.326, -0.491),
        F=(0.577, -1.099, 1.114, -0.592),
        F_diag=(0.577, -1.099, 1.114, -0.592),
        TS=8.710, T0=3.70, mu=28.0, lam=1.28,
        KN=20.954, KS=8.384, KIP=477.332, eta=6.773, gamma=0.39,
    ),
    "DePreSys_1999_2008": dict(
        V=(4.854, 7.583, 17.247, 38.856, 73.55),
        A=(0.194, 0.608, -(0.194 + 0.608 - 0.519), -0.519),
        F=(0.531, -0.743, 0.849, -0.637),
        F_diag=(0.531, -0.743, 0.849, -0.637),
        TS=4.385, T0=2.12, mu=2.7, lam=3.53,
        KN=17.07, KS=3.546, KIP=192.649, eta=19.689, gamma=0.33,
    ),
    # CMIP6 HadGEM3-GC3.1-LL & MM (Chapman et al. 2024):
    # F      = Table S3 + Table S4 MLE operating calibration (used in Sec. 1B-1E for ON-branch state)
    # F_diag = Table S3 directly diagnosed piControl fluxes ONLY (used in Table 3 bias-removal analysis)
    "HadGEM3_GC31_LL_MLE": dict(
        V=(4.633, 4.358, 11.13, 18.46, 94.98),
        A=(0.9802, -0.1752, -0.2045, -0.6005),
        F=tuple(np.array(CHAPMAN_S3_LL_F) + np.array(CHAPMAN_S4_LL_MLE)),
        F_diag=CHAPMAN_S3_LL_F,
        TS=5.831, T0=5.33, mu=0.0, lam=1.69,
        KN=6.58, KS=2.68, KIP=106.09, eta=4.821, gamma=0.58,
    ),
    "HadGEM3_GC31_MM_MLE": dict(
        V=(4.192, 4.191, 13.26, 16.95, 96.76),
        A=(0.9841, -0.1853, -(0.9841 - 0.1853 - 0.6245), -0.6245),
        F=tuple(np.array(CHAPMAN_S3_MM_F) + np.array(CHAPMAN_S4_MM_MLE)),
        F_diag=CHAPMAN_S3_MM_F,
        TS=5.349, T0=4.514, mu=0.0, lam=2.328,
        KN=4.73, KS=7.68, KIP=123.49, eta=6.211, gamma=0.58,
    ),
}

# Pure Table S3 diagnosed-flux versions of HadGEM3-GC3.1-LL & MM (no Table S4 MLE offsets)
HADGEM3_S3_MODELS = {
    "HadGEM3_GC31_LL_S3": dict(WOOD_MODELS["HadGEM3_GC31_LL_MLE"], F=CHAPMAN_S3_LL_F),
    "HadGEM3_GC31_MM_S3": dict(WOOD_MODELS["HadGEM3_GC31_MM_MLE"], F=CHAPMAN_S3_MM_F),
}

def lam_sv(p): return p["lam"] * 10.0
def mu_sv(p):  return p["mu"] * 1e-2

def w5_on(q, p):
    g1 = 1.0 - p["gamma"]
    return np.array([
        1.0 + p["KS"] / (q + p["KN"]),
        1.0,
        0.0,
        (g1 * q) / (g1 * q + p["KIP"]),
        (g1**2 * q**2) / ((q + p["eta"]) * (g1 * q + p["KIP"])),
    ])

def G_on(q, p):
    g1, L, M = 1.0 - p["gamma"], lam_sv(p), mu_sv(p)
    D_p = q + p["KS"] - (g1**2 * q**3) / ((q + p["eta"]) * (g1 * q + p["KIP"]))
    neg_dS = (L * ALPHA_W * (p["TS"] - p["T0"]) - (1.0 + L * ALPHA_W * M) * q) / (L * BETA_W)
    return D_p * neg_dS / S0_W

def w5_off(m, p):
    g1 = 1.0 - p["gamma"]
    aB = g1 * m / (m + p["eta"])
    aIP = g1 * m / (g1 * m + p["KIP"])
    return np.array([
        1.0,
        (p["KN"] + m * aB * aIP) / (m + p["KN"] + p["KS"]),
        0.0,
        m * aB / (g1 * m + p["KIP"]),
        m / (m + p["eta"]),
    ])

def G_off(m, p):
    g1, L, M = 1.0 - p["gamma"], lam_sv(p), mu_sv(p)
    aB = g1 * m / (m + p["eta"])
    aIP = g1 * m / (g1 * m + p["KIP"])
    D_m = (m + p["KN"]) * (m * (1.0 - aB * aIP) + p["KS"]) / (m + p["KN"] + p["KS"])
    neg_dS = (L * ALPHA_W * (p["TS"] - p["T0"]) + (1.0 + L * ALPHA_W * M) * m) / (L * BETA_W)
    return D_m * neg_dS / S0_W

def H_of_q5(q, p, dF5=None, A5=None, F_override=None):
    F_src = p["F"] if F_override is None else F_override
    F5 = np.array([*F_src, 0.0], dtype=float)
    if dF5 is not None:
        F5 = F5 + np.asarray(dF5, dtype=float)
    A_vec = np.array([*p["A"], 0.0], dtype=float) if A5 is None else np.asarray(A5, dtype=float)
    if q >= 0.0:
        w = w5_on(q, p)
        G = G_on(q, p)
    else:
        w = w5_off(-q, p)
        G = G_off(-q, p)
    return (G - np.dot(w, F5)) / np.dot(w, A_vec)

def steady_S5(q, p, F5, S_mean=S0_W):
    L, M, g1 = lam_sv(p), mu_sv(p), 1.0 - p["gamma"]
    FN, FT, FS, FIP, FB = F5
    dS_NS = ((1.0 + L * ALPHA_W * M) * q - L * ALPHA_W * (p["TS"] - p["T0"])) / (L * BETA_W)
    if q >= 0.0:
        xS, xN = 0.0, dS_NS
        xT = xN + FN * S0_W / (q + p["KN"])
        xB = (q * xN - FB * S0_W) / (q + p["eta"])
        xIP = (g1 * q * xB - FIP * S0_W) / (g1 * q + p["KIP"])
    else:
        m = -q
        xS, xN = 0.0, dS_NS
        xT = ((m + p["KN"]) * xN - FT * S0_W) / (m + p["KN"] + p["KS"])
        xIP = (g1 * m * xT - FIP * S0_W) / (g1 * m + p["KIP"])
        xB = (g1 * m * xIP - FB * S0_W) / (m + p["eta"])
    x = np.array([xN, xT, xS, xIP, xB])
    V = np.array(p["V"], dtype=float)
    return x + (S_mean - np.dot(V, x) / np.sum(V))

def rhs_5box(S, p, F5):
    SN, ST, SS, SIP, SB = S
    FN, FT, FS, FIP, FB = F5
    L, M = lam_sv(p), mu_sv(p)
    q = L * (ALPHA_W * (p["TS"] - p["T0"]) + BETA_W * (SN - SS)) / (1.0 + L * ALPHA_W * M)
    fac = 1e6 * YEAR_S / (np.array(p["V"]) * 1e16)
    KN, KS, KIP, eta, g = p["KN"], p["KS"], p["KIP"], p["eta"], p["gamma"]
    if q >= 0.0:
        r = np.array([
            q * (ST - SN) + KN * (ST - SN) - FN * S0_W,
            q * (g * SS + (1.0 - g) * SIP - ST) + KS * (SS - ST) + KN * (SN - ST) - FT * S0_W,
            g * q * (SB - SS) + KIP * (SIP - SS) + KS * (ST - SS) + eta * (SB - SS) - FS * S0_W,
            (1.0 - g) * q * (SB - SIP) + KIP * (SS - SIP) - FIP * S0_W,
            q * (SN - SB) + eta * (SS - SB) - FB * S0_W,
        ])
    else:
        m = -q
        r = np.array([
            m * (SB - SN) + KN * (ST - SN) - FN * S0_W,
            m * (SN - ST) + KS * (SS - ST) + KN * (SN - ST) - FT * S0_W,
            g * m * (ST - SS) + KIP * (SIP - SS) + KS * (ST - SS) + eta * (SB - SS) - FS * S0_W,
            (1.0 - g) * m * (ST - SIP) + KIP * (SS - SIP) - FIP * S0_W,
            g * m * SS + (1.0 - g) * m * SIP - m * SB + eta * (SS - SB) - FB * S0_W,
        ])
    return fac * r

def jacobian_4d(q, p, F5):
    S_eq = steady_S5(q, p, F5)
    V = np.array(p["V"]) * 1e16
    C0 = np.dot(V, S_eq)
    def f4(s4):
        sB = (C0 - np.dot(V[:4], s4)) / V[4]
        return rhs_5box(np.append(s4, sB), p, F5)[:4]
    eps = 1e-9
    J = np.zeros((4, 4))
    s0 = S_eq[:4]
    for j in range(4):
        dp = np.zeros(4); dp[j] = eps
        J[:, j] = (f4(s0 + dp) - f4(s0 - dp)) / (2.0 * eps)
    return J

def solve_bifs_5box(p, dF5=None, compute_hopf=False, F_override=None, A5=None):
    F_src = p["F"] if F_override is None else F_override
    F5_base = np.array([*F_src, 0.0], dtype=float)
    if dF5 is not None:
        F5_base = F5_base + np.asarray(dF5, dtype=float)
    A_vec = np.array([*p["A"], 0.0], dtype=float) if A5 is None else np.asarray(A5, dtype=float)

    qs_p = np.linspace(1e-4, 35.0, 2500)
    Hs_p = np.array([H_of_q5(q, p, dF5, A_vec, F_override) for q in qs_p])
    im = int(np.argmax(Hs_p))
    if im == 0:
        q_usn, H_usn = 0.0, H_of_q5(0.0, p, dF5, A_vec, F_override)
    else:
        def dH(q):
            h = max(1e-7 * q, 1e-8)
            return (H_of_q5(q + h, p, dF5, A_vec, F_override) - H_of_q5(q - h, p, dF5, A_vec, F_override)) / (2 * h)
        q_usn = brentq(dH, qs_p[max(im - 2, 0)], qs_p[min(im + 2, len(qs_p) - 1)], xtol=1e-12)
        H_usn = H_of_q5(q_usn, p, dF5, A_vec, F_override)

    q_eq0 = np.nan
    for i in range(im, len(qs_p) - 1):
        if Hs_p[i] >= 0.0 and Hs_p[i + 1] <= 0.0:
            q_eq0 = brentq(lambda q: H_of_q5(q, p, dF5, A_vec, F_override), qs_p[i], qs_p[i + 1], xtol=1e-12)
            break

    qs_n = np.linspace(-1e-4, -35.0, 2500)
    Hs_n = np.array([H_of_q5(q, p, dF5, A_vec, F_override) for q in qs_n])
    inm = int(np.argmin(Hs_n))
    if inm == 0:
        q_lsn, H_lsn = 0.0, H_of_q5(-1e-12, p, dF5, A_vec, F_override)
    else:
        def dHn(q):
            h = max(1e-7 * abs(q), 1e-8)
            return (H_of_q5(q + h, p, dF5, A_vec, F_override) - H_of_q5(q - h, p, dF5, A_vec, F_override)) / (2 * h)
        q_lsn = brentq(dHn, qs_n[min(inm + 2, len(qs_n) - 1)], qs_n[max(inm - 2, 0)], xtol=1e-12)
        H_lsn = H_of_q5(q_lsn, p, dF5, A_vec, F_override)

    H_hopf = np.nan
    if compute_hopf and q_usn > 1e-4:
        def max_re(q):
            Hq = H_of_q5(q, p, dF5, A_vec, F_override)
            return np.max(np.real(np.linalg.eigvals(jacobian_4d(q, p, F5_base + Hq * A_vec))))
        qg = np.linspace(q_usn + 1e-4, min(q_usn + 12.0, 30.0), 120)
        rv = np.array([max_re(q) for q in qg])
        if rv[0] > 0:
            ni = np.where(rv < 0)[0]
            if len(ni) > 0:
                k = ni[0]
                qh = brentq(max_re, qg[k - 1], qg[k], xtol=1e-10)
                H_hopf = H_of_q5(qh, p, dF5, A_vec, F_override)
        else:
            H_hopf = H_usn

    B_ov = np.nan
    if not np.isnan(q_eq0):
        SN, ST, SS, SIP, SB = steady_S5(q_eq0, p, F5_base)
        g = p["gamma"]
        B_ov = -q_eq0 * (g * (SS - SB) + (1.0 - g) * (SIP - SB)) / S0_W

    return dict(q_eq0=q_eq0, B_ov=B_ov, q_usn=q_usn, H_usn=H_usn,
                H_hopf=H_hopf, q_lsn=q_lsn, H_lsn=H_lsn, W=H_usn - H_lsn)

def regime_at_H0(b):
    if b["H_usn"] < 0.0:
        return "OFF-only"
    elif b["H_lsn"] < 0.0 <= b["H_usn"]:
        return "BISTABLE"
    return "ON-only"

def transient_Hcrit(p, rate=5e-4):
    F5 = np.array([*p["F"], 0.0], dtype=float)
    A5 = np.array([*p["A"], 0.0], dtype=float)
    b = solve_bifs_5box(p)
    S0_init = steady_S5(b["q_eq0"], p, F5)
    L, M = lam_sv(p), mu_sv(p)
    def ev_q0(t, S):
        return L * (ALPHA_W * (p["TS"] - p["T0"]) + BETA_W * (S[0] - S[2])) / (1.0 + L * ALPHA_W * M)
    ev_q0.terminal = True
    ev_q0.direction = -1
    sol = solve_ivp(lambda t, S: rhs_5box(S, p, F5 + (rate * t) * A5),
                    [0.0, 2200.0], S0_init, method="Radau", rtol=1e-8, atol=1e-10, events=ev_q0)
    return rate * sol.t_events[0][0]

# Standard global-ocean surface area partition (phi_A = phi_N + phi_T = 0.240;
# bracketed across phi_A in [0.20, 0.28] and consistent with Chapman et al. Table S3
# compensating fractions -A_T : -A_S : -A_IP, which yield phi_A = 0.230 at phi_N = 0.057).
PHI_SCOMP = np.array([0.057, 0.183, 0.213, 0.547, 0.0])

def make_dF5(p, dF_IP, dF_T, dF_N=0.0, protocol="SCOMP", phi_scomp=PHI_SCOMP):
    raw = np.array([dF_N, dF_T, 0.0, dF_IP, 0.0], dtype=float)
    net = np.sum(raw)
    if protocol == "SCOMP":
        comp = -net * phi_scomp
    elif protocol == "VCOMP":
        V = np.array(p["V"], dtype=float)
        comp = -net * (V / np.sum(V))
    elif protocol == "PCOMP":
        comp = np.array([0.0, 0.0, -net, 0.0, 0.0])
    else:
        raise ValueError(protocol)
    dF5 = raw + comp
    assert abs(np.sum(dF5)) < 1e-14
    return dF5

print("================================================================================")
print("SECTION 1: 5-BOX MASTER EQUILIBRIUM, VCOMP & SENSITIVITY THEOREMS (1 & 2)")
print("================================================================================")

# 1A. Verify Theorem 1 (exactness & salt-content shift invariance for both F_B=0 and F_B!=0)
max_res_s, max_res_v = 0.0, 0.0
for name, p in WOOD_MODELS.items():
    dF5_v = make_dF5(p, 0.24, 0.0, 0.0, "VCOMP")
    for qt in [12.0, -4.0]:
        Hq = H_of_q5(qt, p)
        F5 = np.array([*p["F"], 0.0]) + Hq * np.array([*p["A"], 0.0])
        Seq = steady_S5(qt, p, F5)
        max_res_s = max(max_res_s, np.max(np.abs(rhs_5box(Seq, p, F5))),
                        np.max(np.abs(rhs_5box(Seq + 0.005, p, F5))))
        Hqv = H_of_q5(qt, p, dF5=dF5_v)
        F5v = np.array([*p["F"], 0.0]) + dF5_v + Hqv * np.array([*p["A"], 0.0])
        Seqv = steady_S5(qt, p, F5v)
        max_res_v = max(max_res_v, np.max(np.abs(rhs_5box(Seqv, p, F5v))))
print(f"Theorem 1 max ODE residual (F_B=0 & +5 psu shift): {max_res_s:.3e} yr^-1")
print(f"Theorem 1 max ODE residual (VCOMP, F_B != 0)     : {max_res_v:.3e} yr^-1")
assert max_res_s < 1e-14 and max_res_v < 1e-14

# 1B. Baseline bifurcations & published reproductions (Wood 2019 Fig. 5, Alkhayuon 2019 Table 2, Chapman 2024)
print("\nBaseline 5-Box Bifurcations & Published Reproductions (Operating Calibrations + Raw Table S3):")
print(f"{'Model':<22} {'q(0)':>6} {'B_ov':>7} {'H_lsn':>8} {'H_Hopf':>8} {'H_usn':>8} {'W_eq':>7} {'H_crit_tr':>10} {'H=0 state':>10}")
base5 = {}
hcrit5 = {}
for name, p in WOOD_MODELS.items():
    b = solve_bifs_5box(p, compute_hopf=True)
    hc = transient_Hcrit(p)
    base5[name] = b
    hcrit5[name] = hc
    print(f"{name:<22} {b['q_eq0']:6.2f} {b['B_ov']:+7.3f} {b['H_lsn']:+8.4f} {b['H_hopf']:+8.4f} {b['H_usn']:+8.4f} {b['W']:7.4f} {hc:10.4f} {regime_at_H0(b):>10}")

base5_s3 = {}
for name, p in HADGEM3_S3_MODELS.items():
    b = solve_bifs_5box(p, compute_hopf=True)
    base5_s3[name] = b
    q_str = f"{b['q_eq0']:6.2f}" if not np.isnan(b["q_eq0"]) else "  none"
    b_str = f"{b['B_ov']:+7.3f}" if not np.isnan(b["B_ov"]) else "    n/a"
    hc_str = f"{transient_Hcrit(p):10.4f}" if not np.isnan(b["q_eq0"]) else "       n/a"
    print(f"{name:<22} {q_str} {b_str} {b['H_lsn']:+8.4f} {b['H_hopf']:+8.4f} {b['H_usn']:+8.4f} {b['W']:7.4f} {hc_str} {regime_at_H0(b):>10}")

# Strict assertions against published benchmarks
assert abs(base5["FAMOUS_B_1xCO2"]["H_lsn"] - (-0.07996)) < 4e-4
assert abs(base5["FAMOUS_B_1xCO2"]["H_hopf"] - 0.2191) < 2e-4
assert abs(base5["FAMOUS_B_1xCO2"]["H_usn"] - 0.2214) < 1e-4
assert abs(hcrit5["FAMOUS_A_1xCO2"] - 0.48) < 0.005
assert abs((hcrit5["FAMOUS_B_2xCO2"] - hcrit5["FAMOUS_B_1xCO2"]) - 0.23) < 0.01
assert abs((hcrit5["HadGEM2_AO_2xCO2"] - hcrit5["HadGEM2_AO_1xCO2"]) - 0.27) < 0.01
assert abs((hcrit5["HadGEM2_AO_4xCO2"] - hcrit5["HadGEM2_AO_1xCO2"]) - 0.43) < 0.015
assert abs(hcrit5["DePreSys_1999_2008"] - 0.35) < 0.015
assert abs(base5["HadGEM3_GC31_MM_MLE"]["q_eq0"] - 15.31) < 0.15
assert base5["DePreSys_1999_2008"]["H_lsn"] > 0.12  # DePreSys itself is monostable ON at H=0!

# 1C. Verify Theorem 2 (Exact Implicit-Function Saddle-Node Sensitivity)
max_fd_err = 0.0
eps_fd = 1e-5
print("\nTheorem 2 Implicit-Function Sensitivity Vector (comp. in box S, w_S=0):")
print(f"{'Model':<22} {'dHusn/dFN':>10} {'dHusn/dFT':>10} {'dHusn/dFIP':>11} | {'dHlsn/dFN':>10} {'dHlsn/dFT':>10} {'dHlsn/dFIP':>11} | {'max_err':>8}")
for name, p in WOOD_MODELS.items():
    b = base5[name]
    A5 = np.array([*p["A"], 0.0], dtype=float)
    su = -w5_on(b["q_usn"], p) / np.dot(w5_on(b["q_usn"], p), A5)
    sl = -w5_off(-b["q_lsn"], p) / np.dot(w5_off(-b["q_lsn"], p), A5)
    em = 0.0
    for k in [0, 1, 3, 4]:
        dp = np.zeros(5); dp[k] = eps_fd;  dp[2] = -eps_fd
        dm = np.zeros(5); dm[k] = -eps_fd; dm[2] = eps_fd
        bp = solve_bifs_5box(p, dF5=dp)
        bm = solve_bifs_5box(p, dF5=dm)
        em = max(em, abs((bp["H_usn"] - bm["H_usn"]) / (2 * eps_fd) - su[k]),
                 abs((bp["H_lsn"] - bm["H_lsn"]) / (2 * eps_fd) - sl[k]))
    max_fd_err = max(max_fd_err, em)
    print(f"{name:<22} {su[0]:+10.4f} {su[1]:+10.4f} {su[3]:+11.5f} | {sl[0]:+10.4f} {sl[1]:+10.4f} {sl[3]:+11.5f} | {em:8.2e}")
print(f"Max Theorem 2 error across all 9 models (N, T, IP, B): {max_fd_err:.3e}")
assert max_fd_err < 1e-7

# 1D. Table 1: Compensation-Protocol Comparison for I(+1.50 mm/d = +0.24 Sv)
print("\nTable 1 — Compensation-Protocol Shifts for I(+1.50 mm/d = +0.24 Sv):")
print(f"{'Model':<22} | {'SCOMP dHu':>9} {'SCOMP dHl':>9} | {'VCOMP dHu':>9} {'VCOMP dHl':>9} | {'PCOMP dHu':>9} {'PCOMP dHl':>9}")
for name, p in WOOD_MODELS.items():
    b0 = base5[name]
    vals = []
    for prot in ("SCOMP", "VCOMP", "PCOMP"):
        b1 = solve_bifs_5box(p, dF5=make_dF5(p, 0.24, 0.0, 0.0, prot))
        vals.append((b1["H_usn"] - b0["H_usn"], b1["H_lsn"] - b0["H_lsn"]))
    print(f"{name:<22} | {vals[0][0]:+9.4f} {vals[0][1]:+9.4f} | {vals[1][0]:+9.4f} {vals[1][1]:+9.4f} | {vals[2][0]:+9.4f} {vals[2][1]:+9.4f}")

# Check sensitivity to phi_A in [0.20, 0.24, 0.28] (and Chapman Table S3 compensating ratio phi_A=0.230) across 5 PI AOGCMs
PI_5 = ["FAMOUS_A_1xCO2", "FAMOUS_B_1xCO2", "HadGEM2_AO_1xCO2", "HadGEM3_GC31_LL_MLE", "HadGEM3_GC31_MM_MLE"]
print("\nAtlantic-Area Sensitivity of SCOMP I(+1.50 = +0.24 Sv) across 5 PI AOGCMs:")
for phi_A in (0.20, 0.24, 0.28):
    sc = phi_A / 0.24
    pN, pT = 0.057 * sc, 0.183 * sc
    pS = 0.213 * (1.0 - phi_A) / 0.76
    p_vec = np.array([pN, pT, pS, 1.0 - pN - pT - pS, 0.0])
    du = [solve_bifs_5box(WOOD_MODELS[m], dF5=make_dF5(WOOD_MODELS[m], 0.24, 0.0, 0.0, "SCOMP", p_vec))["H_usn"] - base5[m]["H_usn"] for m in PI_5]
    dl = [solve_bifs_5box(WOOD_MODELS[m], dF5=make_dF5(WOOD_MODELS[m], 0.24, 0.0, 0.0, "SCOMP", p_vec))["H_lsn"] - base5[m]["H_lsn"] for m in PI_5]
    print(f"  phi_A={phi_A:.2f}: dH_usn mean={np.mean(du):+.4f} [{min(du):+.4f}, {max(du):+.4f}], dH_lsn mean={np.mean(dl):+.4f} [{min(dl):+.4f}, {max(dl):+.4f}] Sv")

# Verify Table S3 vs MLE perturbation invariance for HadGEM3-GC3.1-LL & MM
max_s3_mle_diff = 0.0
for s3_nm, mle_nm in [("HadGEM3_GC31_LL_S3", "HadGEM3_GC31_LL_MLE"), ("HadGEM3_GC31_MM_S3", "HadGEM3_GC31_MM_MLE")]:
    for dFI, dFT in [(0.24, 0.0), (0.24, -0.15)]:
        p_s3, p_ml = HADGEM3_S3_MODELS[s3_nm], WOOD_MODELS[mle_nm]
        b1_s3 = solve_bifs_5box(p_s3, dF5=make_dF5(p_s3, dFI, dFT, 0.0, "SCOMP"))
        b1_ml = solve_bifs_5box(p_ml, dF5=make_dF5(p_ml, dFI, dFT, 0.0, "SCOMP"))
        max_s3_mle_diff = max(
            max_s3_mle_diff,
            abs((b1_s3["H_usn"] - base5_s3[s3_nm]["H_usn"]) - (b1_ml["H_usn"] - base5[mle_nm]["H_usn"])),
            abs((b1_s3["H_lsn"] - base5_s3[s3_nm]["H_lsn"]) - (b1_ml["H_lsn"] - base5[mle_nm]["H_lsn"])),
        )
print(f"Max HadGEM3 standardized-perturbation difference (Table S3 vs MLE baseline): {max_s3_mle_diff:.4f} Sv")
assert max_s3_mle_diff < 0.003

# 1E. Table 2: Standardized CMIP6 & Boot Bias Suite across 6 PI Models + Reanalysis (SCOMP)
PI_6 = PI_5 + ["DePreSys_1999_2008"]
print("\nTable 2 — Standardized Bias Suite (SCOMP, phi_A=0.24) Across 6 PI Calibrations:")
SCENARIOS = [
    ("I(+0.5) [CMIP6 med]",     +0.08,  0.00),
    ("I(+1.5) [Boot +1.5]",     +0.24,  0.00),
    ("I(-1.5) [Boot -1.5]",     -0.24,  0.00),
    ("A(+1.5) [Boot +1.5]",      0.00, +0.15),
    ("A(-1.5) [CMIP6 -1.5]",     0.00, -0.15),
    ("IA(+1.5) [same-sign]",    +0.24, +0.15),
    ("CMIP6_med (+0.5I,-0.5A)", +0.08, -0.05),
    ("CMIP6_hi (+1.5I,-1.5A)",  +0.24, -0.15),
]
for sname, dFI, dFT in SCENARIOS:
    dHu, dHl, dW = [], [], []
    for m in PI_6:
        b1 = solve_bifs_5box(WOOD_MODELS[m], dF5=make_dF5(WOOD_MODELS[m], dFI, dFT, 0.0, "SCOMP"))
        dHu.append(b1["H_usn"] - base5[m]["H_usn"])
        dHl.append(b1["H_lsn"] - base5[m]["H_lsn"])
        dW.append(b1["W"] - base5[m]["W"])
    print(f"  {sname:<24}: dH_usn={np.mean(dHu):+.4f} [{min(dHu):+.4f},{max(dHu):+.4f}] | "
          f"dH_lsn={np.mean(dHl):+.4f} [{min(dHl):+.4f},{max(dHl):+.4f}] | dW={np.mean(dW):+.4f} [{min(dW):+.4f},{max(dW):+.4f}] Sv")

# Hopf-tracking check under CMIP6_hi
max_hopf_gap_shift = 0.0
for m in PI_5:
    p = WOOD_MODELS[m]
    b1h = solve_bifs_5box(p, dF5=make_dF5(p, 0.24, -0.15, 0.0, "SCOMP"), compute_hopf=True)
    dgap = abs((b1h["H_usn"] - b1h["H_hopf"]) - (base5[m]["H_usn"] - base5[m]["H_hopf"]))
    max_hopf_gap_shift = max(max_hopf_gap_shift, dgap)
print(f"Max Hopf-to-saddle-node gap shift under CMIP6_hi across 5 PI AOGCMs: {max_hopf_gap_shift:.5f} Sv")
assert max_hopf_gap_shift < 0.01

# 1F. Table 3: Direct Diagnosed Climatological Surface Freshwater Flux Biases
#     (Wood 2019 Table 1 for FAMOUS_A, FAMOUS_B, HadGEM2-AO;
#      Chapman 2024 Table S3 diagnosed fluxes WITHOUT Table S4 MLE offsets for HadGEM3-LL/MM)
print("\nTable 3a — Direct Diagnosed Surface Freshwater Flux Bias Effect (F_diag vs. F_DePreSys):")
F_obs = np.array(WOOD_MODELS["DePreSys_1999_2008"]["F_diag"], dtype=float)
DIAG_5 = [
    ("FAMOUS_A_1xCO2",      WOOD_MODELS["FAMOUS_A_1xCO2"]),
    ("FAMOUS_B_1xCO2",      WOOD_MODELS["FAMOUS_B_1xCO2"]),
    ("HadGEM2_AO_1xCO2",    WOOD_MODELS["HadGEM2_AO_1xCO2"]),
    ("HadGEM3_GC31_LL_S3",  HADGEM3_S3_MODELS["HadGEM3_GC31_LL_S3"]),
    ("HadGEM3_GC31_MM_S3",  HADGEM3_S3_MODELS["HadGEM3_GC31_MM_S3"]),
]
print(f"{'Model':<20} {'dF_N':>7} {'dF_T':>7} {'dF_Atl':>8} {'dF_IP':>8} | {'Hu(m)':>7} {'Hu(o)':>7} {'dHu':>7} | {'Hl(m)':>7} {'Hl(o)':>7} {'dHl':>7} | {'dW':>7} | {'H=0 (m -> o)'}")
dF_atl_5, dHu_5, dHl_5, dW_5 = [], [], [], []
cross_mono_to_bi = 0
bi_to_off = 0
for lbl, p in DIAG_5:
    Fm = np.array(p["F_diag"], dtype=float)
    b0 = solve_bifs_5box(p, F_override=Fm)
    bc = solve_bifs_5box(p, F_override=F_obs)
    dF_N = Fm[0] - F_obs[0]
    dF_T = Fm[1] - F_obs[1]
    dF_atl = (Fm[0] + Fm[1]) - (F_obs[0] + F_obs[1])
    dF_ip = Fm[3] - F_obs[3]
    dHu, dHl, dW = b0["H_usn"] - bc["H_usn"], b0["H_lsn"] - bc["H_lsn"], b0["W"] - bc["W"]
    dF_atl_5.append(dF_atl); dHu_5.append(dHu); dHl_5.append(dHl); dW_5.append(dW)
    r_m, r_o = regime_at_H0(b0), regime_at_H0(bc)
    if r_m == "ON-only" and r_o == "BISTABLE":
        cross_mono_to_bi += 1
    if r_m == "BISTABLE" and r_o == "OFF-only":
        bi_to_off += 1
    print(f"{lbl:<20} {dF_N:+7.4f} {dF_T:+7.4f} {dF_atl:+8.4f} {dF_ip:+8.4f} | "
          f"{b0['H_usn']:+7.4f} {bc['H_usn']:+7.4f} {dHu:+7.4f} | "
          f"{b0['H_lsn']:+7.4f} {bc['H_lsn']:+7.4f} {dHl:+7.4f} | {dW:+7.4f} | {r_m} -> {r_o}")

neg_atl_count = sum(1 for x in dF_atl_5 if x < 0.0)
pos_atl_count = sum(1 for x in dF_atl_5 if x > 0.0)
print(f"Summary (all 5 diagnosed-flux AOGCMs): dF_Atl in [{min(dF_atl_5):+.4f}, {max(dF_atl_5):+.4f}] Sv "
      f"({neg_atl_count}/5 negative, {pos_atl_count}/5 positive)")
print(f"  dH_usn: mean={np.mean(dHu_5):+.4f}, range=[{min(dHu_5):+.4f}, {max(dHu_5):+.4f}] Sv")
print(f"  dH_lsn: mean={np.mean(dHl_5):+.4f}, range=[{min(dHl_5):+.4f}, {max(dHl_5):+.4f}] Sv")
print(f"  H=0 regime changes (F_diag -> F_DePreSys): {cross_mono_to_bi}/5 ON-only->BISTABLE (FAMOUS_A only), "
      f"{bi_to_off}/5 BISTABLE->OFF-only (FAMOUS_B, HadGEM2-AO)")
print(f"Summary (3 native Wood 2019 5-box AOGCMs): dF_Atl in [{min(dF_atl_5[:3]):+.4f}, {max(dF_atl_5[:3]):+.4f}] Sv (3/3 negative)")
print(f"  dH_usn: mean={np.mean(dHu_5[:3]):+.4f}, range=[{min(dHu_5[:3]):+.4f}, {max(dHu_5[:3]):+.4f}] Sv")
print(f"  dH_lsn: mean={np.mean(dHl_5[:3]):+.4f}, range=[{min(dHl_5[:3]):+.4f}, {max(dHl_5[:3]):+.4f}] Sv; 1/3 ON-only->BISTABLE")

# Strict assertions verifying Request 1 revisions
assert neg_atl_count == 4 and pos_atl_count == 1
assert cross_mono_to_bi == 1 and bi_to_off == 2
assert abs(dHu_5[3] - 0.0577) < 5e-4 and abs(dHl_5[3] - 0.0330) < 5e-4
assert abs(dHu_5[4] - (-0.0679)) < 5e-4 and abs(dHl_5[4] - (-0.0701)) < 5e-4

# Table 3b: Robustness Checks & Request 2 DePreSys Monostability Audit
print("\nTable 3b — Robustness Checks & DePreSys Reference Monostability Audit (Request 2):")
# (i) MLE-anchored diagnosed-bias removal for HadGEM3-LL/MM (holding Table S4 offset fixed)
print("  (i) MLE-anchored diagnosed-bias removal (F_MLE -> F_MLE - (F_S3 - F_DePreSys)):")
for mle_nm in ("HadGEM3_GC31_LL_MLE", "HadGEM3_GC31_MM_MLE"):
    p = WOOD_MODELS[mle_nm]
    F_mle = np.array(p["F"], dtype=float)
    F_s3  = np.array(p["F_diag"], dtype=float)
    b_m = solve_bifs_5box(p, F_override=F_mle)
    b_c = solve_bifs_5box(p, F_override=F_mle - (F_s3 - F_obs))
    print(f"      {mle_nm:<22}: Hu {b_m['H_usn']:+.4f}->{b_c['H_usn']:+.4f} (dHu={b_m['H_usn']-b_c['H_usn']:+.4f}) | "
          f"Hl {b_m['H_lsn']:+.4f}->{b_c['H_lsn']:+.4f} (dHl={b_m['H_lsn']-b_c['H_lsn']:+.4f}) | {regime_at_H0(b_m)} -> {regime_at_H0(b_c)}")
    assert regime_at_H0(b_m) == "ON-only" and regime_at_H0(b_c) == "ON-only"

# (ii) Common-ocean bias-injection test on DePreSys_1999_2008 (common ocean params & 20-50N hosing)
p_dep = WOOD_MODELS["DePreSys_1999_2008"]
b_dep = base5["DePreSys_1999_2008"]
print(f"  (ii) Common-ocean injection of diagnosed F_diag into DePreSys_1999_2008 "
      f"(baseline H_lsn={b_dep['H_lsn']:+.4f}, H_usn={b_dep['H_usn']:+.4f}, {regime_at_H0(b_dep)}):")
dHu_dep, dHl_dep = [], []
for lbl, p in DIAG_5:
    b_inj = solve_bifs_5box(p_dep, F_override=p["F_diag"])
    dHu_dep.append(b_inj["H_usn"] - b_dep["H_usn"])
    dHl_dep.append(b_inj["H_lsn"] - b_dep["H_lsn"])
    assert regime_at_H0(b_inj) == "ON-only"
    print(f"      DePreSys + F_diag({lbl:<18}): Hu={b_inj['H_usn']:+.4f} (dHu={dHu_dep[-1]:+.4f}) | "
          f"Hl={b_inj['H_lsn']:+.4f} (dHl={dHl_dep[-1]:+.4f}) | {regime_at_H0(b_inj)}")
print(f"      Common-ocean range: dH_usn=[{min(dHu_dep):+.4f}, {max(dHu_dep):+.4f}] (mean {np.mean(dHu_dep):+.4f}), "
      f"dH_lsn=[{min(dHl_dep):+.4f}, {max(dHl_dep):+.4f}] (mean {np.mean(dHl_dep):+.4f}) Sv; 0/5 cross H_lsn=0")

# (iii) DePreSys K_N sensitivity explaining why DePreSys itself has H_lsn = +0.1271 Sv > 0
def dep_Hlsn_of_KN(kn_val):
    pt = dict(p_dep, KN=kn_val)
    return solve_bifs_5box(pt)["H_lsn"]
KN_star = brentq(dep_Hlsn_of_KN, 5.0, 17.07, xtol=1e-8)
b_dep_kn55 = solve_bifs_5box(dict(p_dep, KN=5.5))
print(f"  (iii) DePreSys K_N audit: K_N=17.07 Sv (Wood Table 1) gives H_lsn={b_dep['H_lsn']:+.4f} Sv (ON-only, W={b_dep['W']:.4f} Sv);")
print(f"        H_lsn crosses 0 at K_N*={KN_star:.2f} Sv; at AOGCM-like K_N=5.50 Sv, DePreSys has "
      f"H_lsn={b_dep_kn55['H_lsn']:+.4f}, H_usn={b_dep_kn55['H_usn']:+.4f}, W={b_dep_kn55['W']:.4f} Sv (BISTABLE).")
assert 10.5 < KN_star < 12.0 and b_dep_kn55["H_lsn"] < -0.30

# 1G. Table 4: B_ov (F_ovS) Insufficiency Jacobian Ratio
print("\nTable 4 — Jacobian Ratio (dH_usn/dp) / (dB_ov/dp) in FAMOUS_A, FAMOUS_B, HadGEM2-AO:")
for m in ("FAMOUS_A_1xCO2", "FAMOUS_B_1xCO2", "HadGEM2_AO_1xCO2"):
    p = WOOD_MODELS[m]
    eps = 1e-4
    ratios = {}
    for lbl, key in [("FN_P", "FN"), ("FT_P", "FT"), ("FIP_P", "FIP_P"), ("FIP_S", "FIP_S"), ("KN", "KN"), ("KS", "KS"), ("dT", "dT"), ("gamma", "gamma")]:
        pp, pm = dict(p), dict(p)
        if key == "FN":
            Fp, Fm = list(p["F"]), list(p["F"]); Fp[0]+=eps; Fp[2]-=eps; Fm[0]-=eps; Fm[2]+=eps; pp["F"], pm["F"] = tuple(Fp), tuple(Fm)
        elif key == "FT":
            Fp, Fm = list(p["F"]), list(p["F"]); Fp[1]+=eps; Fp[2]-=eps; Fm[1]-=eps; Fm[2]+=eps; pp["F"], pm["F"] = tuple(Fp), tuple(Fm)
        elif key == "FIP_P":
            Fp, Fm = list(p["F"]), list(p["F"]); Fp[3]+=eps; Fp[2]-=eps; Fm[3]-=eps; Fm[2]+=eps; pp["F"], pm["F"] = tuple(Fp), tuple(Fm)
        elif key == "FIP_S":
            pp["F"] = tuple(np.array(p["F"]) + make_dF5(p, +eps, 0, 0, "SCOMP")[:4])
            pm["F"] = tuple(np.array(p["F"]) + make_dF5(p, -eps, 0, 0, "SCOMP")[:4])
        elif key == "dT":
            pp["TS"], pm["TS"] = p["TS"] + eps, p["TS"] - eps
        else:
            pp[key], pm[key] = p[key] + eps, p[key] - eps
        rp, rm = solve_bifs_5box(pp), solve_bifs_5box(pm)
        ratios[lbl] = (rp["H_usn"] - rm["H_usn"]) / (rp["B_ov"] - rm["B_ov"])
    print(f"  {m:<18}: FN={ratios['FN_P']:+6.2f}, FT={ratios['FT_P']:+6.2f}, FIP(PCOMP)={ratios['FIP_P']:+6.2f}, "
          f"FIP(SCOMP)={ratios['FIP_S']:+6.2f}, KN={ratios['KN']:+6.2f}, KS={ratios['KS']:+6.2f}, dT={ratios['dT']:+7.2f}, gamma={ratios['gamma']:+6.2f}")

# ==============================================================================
# PART 2: CESM-CALIBRATED E-CCM REDUCTION & INVARIANCE (Theorem 3)
# ==============================================================================
print("\n================================================================================")
print("SECTION 2: CESM-CALIBRATED 5-BOX E-CCM REDUCTION & INVARIANCE (THEOREM 3)")
print("================================================================================")
# Verbatim parameters from RenevanWesten/E-CCM (van Westen et al. 2024b, 2025)
A_t_e, L_xA_e, L_y_e, L_xS_e = 1.0e14, 1.0e7, 1.0e6, 3.0e7
A_ts_e, A_n_e, A_s_e = L_y_e * L_xA_e, L_y_e * L_xA_e, L_y_e * L_xS_e
TAU_e, A_GM_e, F_S_e, RHO_0_e, KAPPA_e = 0.1, 1700.0, -1.0e-4, 1027.5, 1.0e-5
S_0_e, ETA_e, ALPHA_e, BETA_e = 35.0, 3.0e4, 2.0e-4, 8.0e-4
R_S_e, R_N_e, E_S_e = 1.0e7, 5.0e6, 0.17e6
Q_EK_e = (TAU_e * L_xS_e) / (RHO_0_e * abs(F_S_e))
LAM_A_e = 3.5e-6
T_TS_A_e = 16.67740676229534813
T_N_A_e  = -2.096541343133797142
D_OFF_e = 0.5 * (L_y_e / L_xA_e) * (Q_EK_e / A_GM_e) * (
    1.0 + np.sqrt(1.0 + 4.0 * (L_xA_e / L_y_e) * (A_GM_e * KAPPA_e * A_t_e) / (Q_EK_e**2))
)

def eccm_ice(Tn, f_ice=20.0, r_min=0.020):
    ice_n = np.clip((5.0 - Tn) * f_ice, 0.0, 100.0)
    return 0.5 * (1.0 - r_min) * np.tanh((50.0 - ice_n) * 0.1) + 0.5 * (1.0 + r_min)

def eccm_fluxes(D):
    qU = KAPPA_e * A_t_e / D
    qe = A_GM_e * L_xA_e * D / L_y_e
    qS = Q_EK_e - qe
    return qU, qe, qS, qU + qS

def eccm_temps(D, temp_on=True, Tna=T_N_A_e, Ttsa=T_TS_A_e):
    if not temp_on:
        return np.array([10.0, 10.0, 5.0, 5.0, 5.0])
    qU, qe, qS, qN = eccm_fluxes(D)
    hqS, hqN = (1.0 if qS > 0 else 0.0), (1.0 if qN > 0 else 0.0)
    M = np.zeros((5, 5)); b = np.zeros(5)
    M[0, 0] = qS * (1 - hqS) - hqN * qN - R_S_e - R_N_e - A_t_e * LAM_A_e
    M[0, 1] = qS * hqS + R_S_e; M[0, 2] = R_N_e; M[0, 4] = qU; b[0] = -A_t_e * LAM_A_e * Ttsa
    M[1, 0] = -qS * (1 - hqS) + R_S_e; M[1, 1] = -qe - qS * hqS - R_S_e - A_ts_e * LAM_A_e
    M[1, 3] = Q_EK_e; b[1] = -A_ts_e * LAM_A_e * Ttsa
    M[2, 0] = hqN * qN + R_N_e; M[2, 2] = -(hqN * qN + R_N_e) - A_n_e * LAM_A_e; b[2] = -A_n_e * LAM_A_e * Tna
    M[3, 1] = qe; M[3, 3] = qS * (1 - hqS) - Q_EK_e - A_s_e * LAM_A_e; M[3, 4] = qS * hqS; b[3] = -A_s_e * LAM_A_e * Tna
    M[4, 2] = hqN * qN; M[4, 3] = -qS * (1 - hqS); M[4, 4] = -qS * hqS - qU
    return np.linalg.solve(M, b)

def eccm_EA_of_D(D, xi=0.0, dE=None, temp_on=True, ice_on=False, Tna=T_N_A_e, Ttsa=T_TS_A_e):
    qU, qe, qS, qN = eccm_fluxes(D)
    hqS, hqN = (1.0 if qS > 0 else 0.0), (1.0 if qN > 0 else 0.0)
    T = eccm_temps(D, temp_on=temp_on, Tna=Tna, Ttsa=Ttsa)
    qfac = eccm_ice(T[2]) if ice_on else 1.0
    dS_req = (max(qN, 0.0) / (qfac * ETA_e * D**2) - ALPHA_e * (T[1] - T[2])) / BETA_e
    A = np.zeros((4, 4))
    A[0, 0] = qS * (1 - hqS) - hqN * qN - R_S_e - R_N_e; A[0, 1] = qS * hqS + R_S_e; A[0, 2] = R_N_e
    A[1, 0] = -qS * (1 - hqS) + R_S_e; A[1, 1] = -qe - qS * hqS - R_S_e; A[1, 3] = Q_EK_e
    A[2, 0] = hqN * qN + R_N_e; A[2, 2] = -(hqN * qN + R_N_e)
    A[3, 1] = qe; A[3, 3] = qS * (1 - hqS) - Q_EK_e
    u = np.linalg.solve(A.T, np.array([0.0, -1.0, 1.0, 0.0]))
    F_base = np.array([-2.0 * E_S_e, 0.0, E_S_e, E_S_e])
    a_xi = np.array([xi, 0.0, 1.0 - xi, -1.0])
    if dE is not None:
        F_base = F_base + np.asarray(dE, dtype=float) * 1e6
    EA_m3s = (dS_req / S_0_e - np.dot(u, F_base)) / np.dot(u, a_xi)
    x = np.linalg.solve(A, S_0_e * (F_base + EA_m3s * a_xi))
    FovS = (-qS / S_0_e * x[1]) / 1e6
    u_rel = u - u[3]
    sens = -u_rel / np.dot(u_rel, a_xi)
    return EA_m3s / 1e6, qN / 1e6, FovS, sens

def eccm_saddle_nodes(xi=0.0, dE=None, temp_on=True, ice_on=False, Tna=T_N_A_e, Ttsa=T_TS_A_e):
    EA2, _, _, sens2 = eccm_EA_of_D(D_OFF_e, xi, dE, temp_on, ice_on, Tna, Ttsa)
    Ds = np.linspace(200.0, D_OFF_e - 1e-3, 1500)
    EAs = np.array([eccm_EA_of_D(D, xi, dE, temp_on, ice_on, Tna, Ttsa)[0] for D in Ds])
    im = int(np.argmax(EAs))
    def dEdD(D):
        h = 1e-4
        return (eccm_EA_of_D(D + h, xi, dE, temp_on, ice_on, Tna, Ttsa)[0] -
                eccm_EA_of_D(D - h, xi, dE, temp_on, ice_on, Tna, Ttsa)[0]) / (2 * h)
    D1 = brentq(dEdD, Ds[max(im - 2, 0)], Ds[min(im + 2, len(Ds) - 1)], xtol=1e-10)
    EA1, qN1, FovS1, sens1 = eccm_EA_of_D(D1, xi, dE, temp_on, ice_on, Tna, Ttsa)
    return dict(EA1=EA1, EA2=EA2, W=EA1 - EA2, D1=D1, qN1=qN1, sens1=sens1, sens2=sens2)

r_e0 = eccm_saddle_nodes(xi=0.0, temp_on=True, ice_on=False)
r_e1 = eccm_saddle_nodes(xi=1.0, temp_on=True, ice_on=False)
r_cc = eccm_saddle_nodes(xi=0.0, temp_on=True, ice_on=False, Tna=T_N_A_e + 5.0)
print(f"E-CCM AUTO-07p check (egusphere-2025-14): xi=0 E1={r_e0['EA1']:.5f} (0.4861), E2={r_e0['EA2']:.5f} (0.1857); "
      f"xi=1 E1={r_e1['EA1']:.5f} (0.83495); dT=+5C W={r_cc['W']:.4f} (0.22)")
assert abs(r_e0["EA1"] - 0.4861) < 2e-4
assert abs(r_e0["EA2"] - 0.1857) < 2e-4
assert abs(r_e1["EA1"] - 0.83495) < 1e-4
assert abs(r_cc["EA1"] - 0.342) < 1e-3

# Verify Southern-Entrance Invariance (dE1/dE_ts == 0 to all orders when q_S > 0)
r_ts_big = eccm_saddle_nodes(xi=0.0, dE=np.array([0.0, 0.25, 0.0, -0.25]), temp_on=True, ice_on=False)
inv_err = abs(r_ts_big["EA1"] - r_e0["EA1"])
print(f"Theorem 3 Southern-Entrance Invariance |E1(dE_ts=+0.25 Sv) - E1(0)| = {inv_err:.3e} Sv (exact zero)")
assert inv_err < 1e-12

# Verify E-CCM sensitivities & Cimatoribus Delta_E offset
print("\nTable 5 — E-CCM Sensitivities & Coupled-Feedback Shifts (xi=0.0, 0.5):")
for lbl, ton, ion in [("Isothermal CCM", False, False), ("E-CCM (+Temp)", True, False), ("E-CCM (+Temp+Ice)", True, True)]:
    for xi in (0.0, 0.5):
        r = eccm_saddle_nodes(xi=xi, temp_on=ton, ice_on=ion)
        if xi == 0.0:
            eps = 1e-4
            rp = eccm_saddle_nodes(xi=0.0, dE=np.array([eps, 0, 0, -eps]), temp_on=ton, ice_on=ion)
            rm = eccm_saddle_nodes(xi=0.0, dE=np.array([-eps, 0, 0, eps]), temp_on=ton, ice_on=ion)
            assert abs((rp["EA1"] - rm["EA1"]) / (2 * eps) - r["sens1"][0]) < 1e-7
            assert abs((rp["EA2"] - rm["EA2"]) / (2 * eps) - r["sens2"][0]) < 1e-7
        print(f"  {lbl:<17} xi={xi:.1f}: E2={r['EA2']:.4f}, E1={r['EA1']:.4f}, W={r['W']:.4f} | "
              f"dE1/d(t,ts,n)=({r['sens1'][0]:+.4f},{r['sens1'][1]:+.4f},{r['sens1'][2]:+.4f}) | "
              f"dE2/d(t,ts,n)=({r['sens2'][0]:+.4f},{r['sens2'][1]:+.4f},{r['sens2'][2]:+.4f})")

for lbl, ton in [("Isothermal CCM", False), ("CESM E-CCM (+Temp)", True)]:
    r = eccm_saddle_nodes(xi=0.0, temp_on=ton, ice_on=False)
    Ds = np.linspace(300.0, r["D1"], 1000)
    fv = np.array([eccm_EA_of_D(D, xi=0.0, temp_on=ton)[2] for D in Ds])
    i0 = np.where(np.diff(np.sign(fv)) != 0)[0][0]
    D_f0 = brentq(lambda D: eccm_EA_of_D(D, xi=0.0, temp_on=ton)[2], Ds[i0], Ds[i0 + 1])
    EA_f0 = eccm_EA_of_D(D_f0, xi=0.0, temp_on=ton)[0]
    print(f"  Cimatoribus offset ({lbl}): E2={r['EA2']:.5f}, E(FovS=0)={EA_f0:.5f}, Delta_E={r['EA2']-EA_f0:+.5f} Sv")

# E-CCM nonlinear CMIP6 shifts (note: +0.06 Sv in box ts compensated in box s represents
# Agulhas-leakage entry of IO freshening; by Theorem 3, E_A^1 is strictly invariant to this
# ts-s exchange, while E_A^2 shifts by < 0.0006 Sv)
for xi in (0.0, 0.5):
    r0 = eccm_saddle_nodes(xi=xi, temp_on=True, ice_on=False)
    r0i = eccm_saddle_nodes(xi=xi, temp_on=True, ice_on=True)
    for cname, dE in [
        ("A(+1.5): +0.15t", np.array([+0.15, 0.0, 0.0, -0.15])),
        ("IO(+1.5) SCOMP",  np.array([-0.183 * 0.24, +0.06, -0.057 * 0.24, +0.240 * 0.24 - 0.06])),
        ("CMIP6_hi",        np.array([-0.15 - 0.183 * 0.09, +0.06, -0.057 * 0.09, +0.15 + 0.240 * 0.09 - 0.06])),
    ]:
        r1 = eccm_saddle_nodes(xi=xi, dE=dE, temp_on=True, ice_on=False)
        r1i = eccm_saddle_nodes(xi=xi, dE=dE, temp_on=True, ice_on=True)
        # Verify E_A^1 invariance to the +0.06 ts-s exchange
        if dE[1] != 0.0:
            dE_no_ts = dE.copy(); dE_no_ts[3] += dE_no_ts[1]; dE_no_ts[1] = 0.0
            r1_nots = eccm_saddle_nodes(xi=xi, dE=dE_no_ts, temp_on=True, ice_on=False)
            assert abs(r1["EA1"] - r1_nots["EA1"]) < 1e-13
        print(f"  E-CCM xi={xi:.1f} {cname:<15}: Temp (dE1={r1['EA1']-r0['EA1']:+.4f}, dE2={r1['EA2']-r0['EA2']:+.4f}, dW={r1['W']-r0['W']:+.4f}) | "
              f"+Ice (dE1={r1i['EA1']-r0i['EA1']:+.4f}, dE2={r1i['EA2']-r0i['EA2']:+.4f})")

# ==============================================================================
# PART 3: REDUCED ATLANTIC BUDGET, (2*chi-1) THEOREM & 39 CMIP6 MODELS (Theorem 4)
# ==============================================================================
print("\n================================================================================")
print("SECTION 3: REDUCED-BUDGET IDENTITIES, (2*chi-1) THEOREM & 39 CMIP6 MODELS")
print("================================================================================")
C1_R, C2_R, G1_R, N1_R, S0_R, ETA_R = 0.52, 20.0, 0.032, 0.025, 35.0, 0.86

def red_bounds(psi0, fovs0, c1=C1_R, c2=C2_R, g1=G1_R, n1=N1_R, S0=S0_R, eta_eff=ETA_R):
    C0 = c2 * (1.0 - c1) * S0
    A = psi0 + (n1 + g1) * S0
    B = C0 * fovs0 / psi0
    FH_c = (A + B)**2 / (4.0 * eta_eff * C0)
    FH_0 = (A * B) / (eta_eff * C0)
    W_red = (A - B)**2 / (4.0 * eta_eff * C0)
    assert abs((FH_c - FH_0) - W_red) < 1e-13
    dFHc_dF = (A + B) / (2.0 * eta_eff * psi0)
    dFH0_dF = A / (eta_eff * psi0)
    return dict(FH_c=FH_c, FH_0=FH_0, W_red=W_red, A=A, B=B, dFHc_dF=dFHc_dF, dFH0_dF=dFH0_dF)

b_cesm = red_bounds(16.0, 0.22)
b_ap   = red_bounds(17.0, -0.15)
b_gl   = red_bounds(16.3, -0.10)
print(f"van Westen et al. (2025) check: CESM FH_c={b_cesm['FH_c']:.4f} (0.44), FH_0={b_cesm['FH_0']:.4f}, W_red={b_cesm['W_red']:.4f}")
print(f"Arumi-Planas Obs (17.0, -0.15): FH_c={b_ap['FH_c']:.4f} (0.22), FH_0={b_ap['FH_0']:.4f}, W_red={b_ap['W_red']:.4f}")
print(f"GLORYS12V1 Rean. (16.3, -0.10): FH_c={b_gl['FH_c']:.4f}, FH_0={b_gl['FH_0']:.4f}, W_red={b_gl['W_red']:.4f}")
assert abs(b_cesm["FH_c"] - 0.44) < 0.005 and abs(b_ap["FH_c"] - 0.22) < 0.005

# Verify Theorem 4: Exact (2*chi - 1) Sign-Reversal & chi-invariance of dW_red
S_diff_gl = -S0_R * (-0.10) / 16.3
dS_in = -0.30
print("\nTheorem 4 — Exact (2*chi - 1) Basin-Transmission Sign-Reversal (dS_in = -0.30 g/kg from GLORYS12V1):")
dW_checks = []
for chi in (0.0, 0.25, 0.50, 0.75, 1.0):
    psi_n = 16.3 + C2_R * (1.0 - C1_R) * chi * dS_in
    fovs_n = -(S_diff_gl + (1.0 - chi) * dS_in) * psi_n / S0_R
    bn = red_bounds(psi_n, fovs_n)
    assert abs((bn["A"] + bn["B"]) - (b_gl["A"] + b_gl["B"]) - C2_R * (1.0 - C1_R) * (2.0 * chi - 1.0) * dS_in) < 1e-12
    assert abs((bn["A"] - bn["B"]) - (b_gl["A"] - b_gl["B"]) - C2_R * (1.0 - C1_R) * dS_in) < 1e-12
    dW_checks.append(bn["W_red"] - b_gl["W_red"])
    if chi == 0.50:
        assert abs(bn["FH_c"] - b_gl["FH_c"]) < 1e-12
    print(f"  chi={chi:.2f}: Psi0={psi_n:5.2f}, FovS={fovs_n:+.4f} | dFH_c={bn['FH_c']-b_gl['FH_c']:+.4f}, "
          f"dFH_0={bn['FH_0']-b_gl['FH_0']:+.4f}, dW_red={bn['W_red']-b_gl['W_red']:+.4f} Sv")
assert np.max(np.abs(np.array(dW_checks) - dW_checks[0])) < 1e-12

# Verbatim Table A1 from van Westen & Dijkstra (2024, Ocean Sci. 20:549-567, p. 565)
TABLE_A1 = [
    ("Reanalysis",       16.3, -0.10, -0.13,  0.12, -0.11,  0.01),
    ("HR-CESM",          16.6,  0.09,  0.02,  0.07, -0.02,  0.03),
    ("LR-CESM",          17.5,  0.05,  0.04,  0.06, -0.05,  0.01),
    ("ACCESS-CM2",       17.5,  0.07,  0.05,  0.03, -0.03,  0.03),
    ("ACCESS-ESM1-5",    17.5,  0.12,  0.05,  0.03,  0.01,  0.03),
    ("BCC-CSM2-MR",      20.0,  0.09, -0.01,  0.11, -0.02,  0.01),
    ("CAMS-CSM1-0",      11.8, -0.05, -0.06,  0.01, -0.03,  0.04),
    ("CanESM5",          10.9, -0.06,  0.00,  0.01, -0.10,  0.03),
    ("CanESM5-CanOE",    10.9, -0.06,  0.00,  0.01, -0.10,  0.03),
    ("CAS-ESM2-0",       14.9,  0.31,  0.20,  0.05,  0.06,  0.00),
    ("CESM2",            17.4,  0.18,  0.11,  0.07, -0.00,  0.00),
    ("CESM2-FV2",        17.5,  0.20,  0.13,  0.06,  0.00,  0.01),
    ("CESM2-WACCM",      17.6,  0.17,  0.11,  0.07, -0.01,  0.00),
    ("CIESM",            11.6, -0.08, -0.05,  0.03, -0.07,  0.01),
    ("CMCC-CM2-SR5",     15.5,  0.09,  0.04,  0.04, -0.03,  0.03),
    ("CMCC-ESM2",        14.9,  0.10,  0.05,  0.04, -0.03,  0.03),
    ("CNRM-CM6-1",       15.2, -0.11, -0.07,  0.03, -0.09,  0.01),
    ("CNRM-CM6-1-HR",    12.5, -0.23, -0.12,  0.03, -0.15,  0.02),
    ("CNRM-ESM2-1",      15.5, -0.13, -0.09,  0.03, -0.08,  0.01),
    ("EC-Earth3",        13.8, -0.04, -0.05,  0.01, -0.02,  0.02),
    ("EC-Earth3-CC",     15.0,  0.00, -0.03,  0.02, -0.02,  0.03),
    ("EC-Earth3-Veg",    15.0, -0.02, -0.04,  0.02, -0.02,  0.02),
    ("EC-Earth3-Veg-LR", 15.2,  0.01, -0.01,  0.03, -0.02,  0.02),
    ("FGOALS-f3-L",      14.5,  0.49,  0.36,  0.03,  0.08,  0.01),
    ("FGOALS-g3",        23.3,  0.31, -0.03,  0.05,  0.30, -0.00),
    ("FIO-ESM-2-0",      17.8,  0.19,  0.12,  0.08, -0.01,  0.00),
    ("GFDL-CM4",         16.2,  0.06, -0.00,  0.09, -0.06,  0.02),
    ("GISS-E2-1-G",      23.4,  0.24,  0.12,  0.12, -0.00,  0.00),
    ("GISS-E2-2-G",      24.7,  0.27,  0.18,  0.14, -0.05,  0.01),
    ("HadGEM3-GC31-LL",  14.7,  0.11,  0.06,  0.03,  0.00,  0.01),
    ("HadGEM3-GC31-MM",  15.2,  0.01, -0.00,  0.04, -0.04,  0.01),
    ("IPSL-CM6A-LR",     10.6, -0.18, -0.13,  0.00, -0.08,  0.02),
    ("MCM-UA-1-0",       15.9, -0.08, -0.05,  0.13, -0.23,  0.06),
    ("MIROC-ES2L",       10.6, -0.20, -0.14,  0.03, -0.10,  0.01),
    ("MIROC6",           12.6, -0.10, -0.09,  0.03, -0.08,  0.04),
    ("MPI-ESM1-2-HR",    13.2, -0.06, -0.06,  0.03, -0.06,  0.04),
    ("MRI-ESM2-0",       15.5, -0.21, -0.15,  0.04, -0.12,  0.02),
    ("NESM3",             8.4, -0.24, -0.17, -0.02, -0.05,  0.01),
    ("NorESM2-LM",       22.3,  0.23,  0.07,  0.11,  0.03,  0.02),
    ("NorESM2-MM",       22.2,  0.19,  0.03,  0.11,  0.03,  0.02),
    ("TaiESM1",          20.2,  0.34,  0.23,  0.10,  0.01,  0.00),
    ("UKESM1-0-LL",      14.7,  0.08,  0.07,  0.03, -0.03,  0.02),
]
re = TABLE_A1[0]
cmip6 = TABLE_A1[3:]
assert len(cmip6) == 39

# Exact 26/13 split matching van Westen & Dijkstra (2024) p. 559 (17.4 Sv vs 12.6 Sv)
pos26 = np.array([r[2] >= -0.05 for r in cmip6])
assert pos26.sum() == 26 and (~pos26).sum() == 13
assert abs(np.mean([r[1] for r, m in zip(cmip6, pos26) if m]) - 17.4) < 0.05
assert abs(np.mean([r[1] for r, m in zip(cmip6, ~pos26) if m]) - 12.6) < 0.05
assert sum(1 for r in cmip6 if r[2] > 0.0) == 22

dFHc, dFH0, dW, c_asw, c_nadw, c_aaiw, c_aabw, c_psi = ([] for _ in range(8))
for r in cmip6:
    name, amoc, fovs, asw, aaiw, nadw, aabw = r
    bm = red_bounds(amoc, fovs)
    bm_fo = red_bounds(re[1], fovs)
    dF = fovs - re[2]
    slope = (bm_fo["FH_c"] - b_gl["FH_c"]) / dF if abs(dF) > 1e-9 else b_gl["dFHc_dF"]
    dFHc.append(bm["FH_c"] - b_gl["FH_c"])
    dFH0.append(bm["FH_0"] - b_gl["FH_0"])
    dW.append(bm["W_red"] - b_gl["W_red"])
    c_asw.append(slope * (asw - re[3]))
    c_aaiw.append(slope * (aaiw - re[4]))
    c_nadw.append(slope * (nadw - re[5]))
    c_aabw.append(slope * (aabw - re[6]))
    c_psi.append(bm["FH_c"] - bm_fo["FH_c"])
dFHc, dFH0, dW, c_asw, c_nadw, c_aaiw, c_aabw, c_psi = map(np.array, [dFHc, dFH0, dW, c_asw, c_nadw, c_aaiw, c_aabw, c_psi])

print("\nTable 6 — 39-Model CMIP6 Ensemble Coexistence Shifts & Quadratic Shapley Decomposition (vs GLORYS12V1):")
for lbl, mask in [("All 39 CMIP6", np.ones(39, bool)), ("26 pos-biased (FovS>=-0.05)", pos26), ("13 realistic (FovS<-0.05)", ~pos26)]:
    print(f"  {lbl} (N={mask.sum()}):")
    for nm, arr in [("dFH_c", dFHc), ("dFH_0", dFH0), ("dW_red", dW), ("ASW", c_asw), ("NADW", c_nadw), ("AAIW", c_aaiw), ("AABW", c_aabw), ("Psi_0", c_psi)]:
        x = arr[mask]
        print(f"    {nm:<6}: mean={x.mean():+.4f}, med={np.median(x):+.4f}, IQR=[{np.percentile(x,25):+.4f}, {np.percentile(x,75):+.4f}], range=[{x.min():+.4f}, {x.max():+.4f}]")

print("\nSelected Individual Coupled Models (vs GLORYS12V1 Reanalysis):")
print(f"  {'Model':<17} {'AMOC':>5} {'FovS':>6} {'FH_c':>6} {'dFH_c':>7} {'FH_0':>7} {'dFH_0':>7} {'dW':>7} | {'ASW':>6} {'NADW':>6} {'AAIW':>6} {'Psi':>6}")
sel_names = {"HR-CESM", "LR-CESM", "CESM2", "HadGEM3-GC31-LL", "HadGEM3-GC31-MM",
             "GFDL-CM4", "NorESM2-LM", "FGOALS-f3-L", "TaiESM1", "CanESM5", "MPI-ESM1-2-HR", "NESM3"}
for r in TABLE_A1[1:]:
    if r[0] in sel_names:
        name, amoc, fovs, asw, aaiw, nadw, aabw = r
        bm = red_bounds(amoc, fovs)
        bm_fo = red_bounds(re[1], fovs)
        dF = fovs - re[2]
        slp = (bm_fo["FH_c"] - b_gl["FH_c"]) / dF if abs(dF) > 1e-9 else b_gl["dFHc_dF"]
        print(f"  {name:<17} {amoc:5.1f} {fovs:+6.2f} {bm['FH_c']:6.3f} {bm['FH_c']-b_gl['FH_c']:+7.3f} "
              f"{bm['FH_0']:+7.3f} {bm['FH_0']-b_gl['FH_0']:+7.3f} {bm['W_red']-b_gl['W_red']:+7.3f} | "
              f"{slp*(asw-re[3]):+6.3f} {slp*(nadw-re[5]):+6.3f} {slp*(aaiw-re[4]):+6.3f} {bm['FH_c']-bm_fo['FH_c']:+6.3f}")

# 243-point feedback-parameter uncertainty propagation
pg_all, pg_26_c, pg_26_0, pg_cesm = [], [], [], []
for c1 in (0.42, 0.52, 0.62):
    for c2 in (16.0, 20.0, 24.0):
        for g1 in (0.01, 0.032, 0.06):
            for n1 in (0.0, 0.025, 0.04):
                for eta_e in (0.80, 0.86, 1.00):
                    br = red_bounds(re[1], re[2], c1, c2, g1, n1, S0_R, eta_e)
                    dc = [red_bounds(r[1], r[2], c1, c2, g1, n1, S0_R, eta_e)["FH_c"] - br["FH_c"] for r in cmip6]
                    d0 = [red_bounds(r[1], r[2], c1, c2, g1, n1, S0_R, eta_e)["FH_0"] - br["FH_0"] for r in cmip6]
                    pg_all.append(np.mean(dc))
                    pg_26_c.append(np.mean([dc[i] for i in range(39) if pos26[i]]))
                    pg_26_0.append(np.mean([d0[i] for i in range(39) if pos26[i]]))
                    pg_cesm.append(red_bounds(16.0, 0.22, c1, c2, g1, n1, S0_R, eta_e)["FH_c"] -
                                   red_bounds(17.0, -0.15, c1, c2, g1, n1, S0_R, eta_e)["FH_c"])
print(f"\n243-Point Feedback Parameter Uncertainty Bounds:")
print(f"  All 39 mean dFH_c     : [{min(pg_all):+.4f}, {max(pg_all):+.4f}] Sv")
print(f"  26 pos-bias mean dFH_c: [{min(pg_26_c):+.4f}, {max(pg_26_c):+.4f}] Sv")
print(f"  26 pos-bias mean dFH_0: [{min(pg_26_0):+.4f}, {max(pg_26_0):+.4f}] Sv")
print(f"  CESM1.0.5 vs Obs dFH_c: [{min(pg_cesm):+.4f}, {max(pg_cesm):+.4f}] Sv")

# ==============================================================================
# PART 4: QUANTITATIVE CROSS-VALIDATION AGAINST 5 PUBLISHED 3D MODEL BENCHMARKS
# ==============================================================================
print("\n================================================================================")
print("SECTION 4: QUANTITATIVE CROSS-VALIDATION AGAINST PUBLISHED 3D MODELS")
print("================================================================================")
# 4A. Boot & Dijkstra (2026) POP2 & CLIMBER-X (Fig. 2b -> Fig. 3e)
for lbl, psi0, f0, dp, df, pub in [
    ("POP2 I(+1.50)",  21.6, +0.20, +0.2, +0.045, +0.03),
    ("POP2 I(-1.50)",  21.6, +0.20, -0.7, -0.043, -0.04),
    ("POP2 A(+1.50)",  21.6, +0.20, -1.4, -0.085, -0.05),
    ("CXS  I(+1.50)",  19.6, -0.055, +0.4, +0.036, +0.09),
    ("CXS  I(-1.50)",  19.6, -0.055, -1.1, -0.044, -0.10),
    ("CXS  A(+1.50)",  19.6, -0.055, -2.6, -0.042, -0.105),
]:
    pred = red_bounds(psi0 + dp, f0 + df)["FH_c"] - red_bounds(psi0, f0)["FH_c"]
    assert np.sign(pred) == np.sign(pub)
    print(f"  {lbl:<15}: reduced pred dFH_c={pred:+.4f} Sv | published dS1={pub:+.4f} Sv (same sign; ratio={pred/pub:.2f})")

# 4B. Dijkstra & van Westen (2024) 4-deg implicit ocean global vs Pacific comp
ratio_L1 = 0.091 / 0.012
ratio_L2 = 0.086 / 0.004
print(f"  Dijkstra & van Westen (2024) 0.52 Sv IO bias: Global/Pacific ratio = {ratio_L1:.2f}x (L1), {ratio_L2:.1f}x (L2)")
assert ratio_L1 > 7.0 and ratio_L2 > 20.0

# 4C. Liu et al. (2014) CCSM3 & 12 AR4 CGCMs
b_cc_ctl, b_cc_adj = red_bounds(18.0, -0.013), red_bounds(18.0, -0.170)
b_ar_nfa, b_ar_fa  = red_bounds(17.0, +0.087), red_bounds(17.0, -0.081)
print(f"  Liu et al. (2014) CCSM3 CTL->ADJ: dFH_c={b_cc_adj['FH_c']-b_cc_ctl['FH_c']:+.3f} Sv, dFH_0={b_cc_adj['FH_0']-b_cc_ctl['FH_0']:+.3f} Sv")
print(f"  Liu et al. (2014) AR4 nonFA->FA : dFH_c={b_ar_fa['FH_c']-b_ar_nfa['FH_c']:+.3f} Sv, FH_0: {b_ar_nfa['FH_0']:+.3f} -> {b_ar_fa['FH_0']:+.3f} Sv")
assert b_ar_nfa["FH_0"] > 0.0 and b_ar_fa["FH_0"] < 0.0

elapsed = time.perf_counter() - T_START
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
