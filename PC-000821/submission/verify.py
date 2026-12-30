#!/usr/bin/env python3
"""
Verification script for PC-000821:
Forcing Conditions and Early-Warning Indicators for AMOC Collapse.

Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network).
Reproduces every analytical identity, bifurcation threshold, exact-IC adiabatic
and non-adiabatic Cramér-Rao lower bound (with Loewner ordering verification),
nested nuisance-parameter FIM decomposition, R_mean sensitivity curve, oblique
MVDR deflation filter, 4-hypothesis Neyman-Pearson ROC-AUC / T_min, monostable
Monte Carlo false-alarm rate, rate-induced F_ovS^min lead-time reversal, and
threshold-calibrated forcing-budget monitoring diagnostics in SOLUTION.md,
README.md, and CHANGES.md.
"""

import time
import numpy as np
from scipy.linalg import solve_continuous_lyapunov, expm, cho_factor, cho_solve
from scipy.optimize import fsolve, brentq, minimize_scalar
from scipy.integrate import solve_ivp
from scipy.stats import kendalltau

t_start_all = time.perf_counter()

# ============================================================================
# 0. EXACT PUBLISHED MODEL PARAMETERS
#    Sources: Wood et al. (2019) Clim. Dyn. 53, 6815-6834 (FAMOUS_B, 1xCO2);
#             Soons et al. (2024) JPO 54, 2537-2552 (Table 2);
#             Zimmerman et al. (2025) GRL 52, e2024GL112415;
#             Li et al. (2021) Nat. Commun. 12, 3002 (OSNAP);
#             Cessi (1994) JPO 24, 1911-1920;
#             Ditlevsen & Ditlevsen (2023) Nat. Commun. 14, 4254.
# ============================================================================
YRS = 365.25 * 86400.0
SV = 1.0e6

# Wood et al. (2019) FAMOUS_B (1xCO2) volumes (m^3)
V_N = 3.261e16
V_T = 7.777e16
V_S = 8.897e16
V_IP = 22.020e16
V_B = 86.490e16

# Gyre and mixing coefficients (m^3/s)
K_N_BI = 5.456 * SV
K_S_BI = 5.447 * SV
K_IP = 96.817 * SV
ETA = 74.492 * SV
K_MONO_ZIM = 27.0 * SV  # Strictly monostable parameterization (K > K_cusp)

# Baseline freshwater fluxes (m^3/s) and hosing fractions
F_N0 = 0.384 * SV
F_T0 = -0.723 * SV
F_S0 = 1.078 * SV
F_IP0 = -0.739 * SV
A_N = 0.070
A_T = 0.752
A_S = -0.257
A_IP = -0.565

# Thermohaline constants
LAM = 2.79e7
GAMMA = 0.39
MU = 5.5e-8
T_S = 4.773
T_0 = 2.650
ALPHA_T = 0.12
BETA_S = 790.0
S_0 = 0.035

S_INIT5 = np.array([0.034912, 0.035435, 0.034427, 0.034668, 0.034538])
C_SALT = (V_N * S_INIT5[0] + V_T * S_INIT5[1] + V_S * S_INIT5[2]
          + V_IP * S_INIT5[3] + V_B * S_INIT5[4])
DENOM_T = 1.0 + LAM * ALPHA_T * MU
G_S = LAM * BETA_S / DENOM_T

# OSNAP observational transport partition (Li et al. 2021, Nat. Commun. 12, 3002):
# OSNAP West (Labrador) = 2.6 +/- 0.3 Sv, OSNAP East (Irminger-Iceland-Nordic) = 16.8 +/- 0.6 Sv
W_W = 2.6 / (2.6 + 16.8)
W_E = 1.0 - W_W
V_W = W_W * V_N
V_E = W_E * V_N
K_W_BI = W_W * K_N_BI
K_E_BI = W_E * K_N_BI
F_W0 = W_W * F_N0
F_E0 = W_E * F_N0
LAM_W = W_W * LAM
LAM_E = W_E * LAM

assert abs(C_SALT / 1e16 - 4.4463040260) < 1e-10, "Salt content mismatch!"
assert abs(F_N0 + F_T0 + F_S0 + F_IP0) < 1e-12
assert abs(A_N + A_T + A_S + A_IP) < 1e-12


# ============================================================================
# CORE 5-BOX AND OSNAP-PARTITIONED 6-BOX DYNAMICAL OPERATORS
# ============================================================================
def q_5box(S_N, S_S, dT_PA=0.0):
    return LAM * (ALPHA_T * (T_S - T_0 - dT_PA) + BETA_S * (S_N - S_S)) / DENOM_T


def rhs_5box(x, H_sv, K_N=K_N_BI, K_S=K_S_BI, dT_PA=0.0):
    S_N, S_T, S_S, S_IP = x
    S_B = (C_SALT - (V_N * S_N + V_T * S_T + V_S * S_S + V_IP * S_IP)) / V_B
    q = q_5box(S_N, S_S, dT_PA)
    H = H_sv * SV
    F_N = F_N0 + A_N * H
    F_T = F_T0 + A_T * H
    F_S = F_S0 + A_S * H
    F_IP = F_IP0 + A_IP * H
    if q >= 0.0:
        dN = ((q + K_N) * (S_T - S_N) - F_N * S_0) / V_N
        dT = (q * (GAMMA * S_S + (1.0 - GAMMA) * S_IP - S_T)
              + K_S * (S_S - S_T) + K_N * (S_N - S_T) - F_T * S_0) / V_T
        dS = ((GAMMA * q + ETA) * (S_B - S_S)
              + K_IP * (S_IP - S_S) + K_S * (S_T - S_S) - F_S * S_0) / V_S
        dIP = ((1.0 - GAMMA) * q * (S_B - S_IP)
               + K_IP * (S_S - S_IP) - F_IP * S_0) / V_IP
    else:
        qm = -q
        dN = (qm * (S_B - S_N) + K_N * (S_T - S_N) - F_N * S_0) / V_N
        dT = (qm * (S_N - S_T) + K_S * (S_S - S_T) + K_N * (S_N - S_T) - F_T * S_0) / V_T
        dS = (GAMMA * qm * (S_T - S_S) + ETA * (S_B - S_S)
              + K_IP * (S_IP - S_S) + K_S * (S_T - S_S) - F_S * S_0) / V_S
        dIP = ((1.0 - GAMMA) * qm * (S_T - S_IP)
               + K_IP * (S_S - S_IP) - F_IP * S_0) / V_IP
    return np.array([dN, dT, dS, dIP]) * YRS


def rhs_5box_vec(X, H_sv, K_val):
    S_N, S_T, S_S, S_IP = X
    S_B = (C_SALT - (V_N * S_N + V_T * S_T + V_S * S_S + V_IP * S_IP)) / V_B
    q = q_5box(S_N, S_S, 0.0)
    H = H_sv * SV
    F_N = F_N0 + A_N * H
    F_T = F_T0 + A_T * H
    F_S = F_S0 + A_S * H
    F_IP = F_IP0 + A_IP * H
    pos = q >= 0.0
    qp = np.maximum(q, 0.0)
    qm = np.maximum(-q, 0.0)
    dN = (np.where(pos, qp * (S_T - S_N), qm * (S_B - S_N))
          + K_val * (S_T - S_N) - F_N * S_0) / V_N
    dT = (np.where(pos, qp * (GAMMA * S_S + (1.0 - GAMMA) * S_IP - S_T), qm * (S_N - S_T))
          + K_val * (S_S - S_T) + K_val * (S_N - S_T) - F_T * S_0) / V_T
    dS = (np.where(pos, (GAMMA * qp + ETA) * (S_B - S_S),
                   GAMMA * qm * (S_T - S_S) + ETA * (S_B - S_S))
          + K_IP * (S_IP - S_S) + K_val * (S_T - S_S) - F_S * S_0) / V_S
    dIP = (np.where(pos, (1.0 - GAMMA) * qp * (S_B - S_IP),
                    (1.0 - GAMMA) * qm * (S_T - S_IP))
           + K_IP * (S_S - S_IP) - F_IP * S_0) / V_IP
    return np.vstack([dN, dT, dS, dIP]) * YRS


def solve_eq_given_q5(q_sv, K_N=K_N_BI, K_S=K_S_BI):
    """Exact linear solution of 5-box steady state (S_N, S_T, S_S, S_IP, H) for fixed q >= 0."""
    q = q_sv * SV
    M = np.zeros((5, 5))
    rhs = np.zeros(5)
    M[0, 0] = -(q + K_N); M[0, 1] = q + K_N; M[0, 4] = -A_N * S_0 * SV
    rhs[0] = F_N0 * S_0
    M[1, 0] = K_N; M[1, 1] = -(q + K_S + K_N); M[1, 2] = GAMMA * q + K_S
    M[1, 3] = (1.0 - GAMMA) * q; M[1, 4] = -A_T * S_0 * SV
    rhs[1] = F_T0 * S_0
    aS = GAMMA * q + ETA
    M[2, 0] = -aS * V_N / V_B; M[2, 1] = K_S - aS * V_T / V_B
    M[2, 2] = -aS * (1.0 + V_S / V_B) - K_IP - K_S; M[2, 3] = K_IP - aS * V_IP / V_B
    M[2, 4] = -A_S * S_0 * SV
    rhs[2] = F_S0 * S_0 - aS * C_SALT / V_B
    aIP = (1.0 - GAMMA) * q
    M[3, 0] = -aIP * V_N / V_B; M[3, 1] = -aIP * V_T / V_B
    M[3, 2] = K_IP - aIP * V_S / V_B; M[3, 3] = -aIP * (1.0 + V_IP / V_B) - K_IP
    M[3, 4] = -A_IP * S_0 * SV
    rhs[3] = F_IP0 * S_0 - aIP * C_SALT / V_B
    M[4, 0] = 1.0; M[4, 2] = -1.0
    rhs[4] = (q * DENOM_T / LAM - ALPHA_T * (T_S - T_0)) / BETA_S
    sol = np.linalg.solve(M, rhs)
    return sol[:4], float(sol[4])


def jac_5box(x, H_sv, K_N=K_N_BI, K_S=K_S_BI, dT_PA=0.0, eps=1e-9):
    J = np.zeros((4, 4))
    for i in range(4):
        xp = x.copy(); xp[i] += eps
        xm = x.copy(); xm[i] -= eps
        J[:, i] = (rhs_5box(xp, H_sv, K_N, K_S, dT_PA)
                   - rhs_5box(xm, H_sv, K_N, K_S, dT_PA)) / (2.0 * eps)
    return J


def FovS_5box(x, dT_PA=0.0):
    S_N, S_T, S_S, S_IP = x
    S_B = (C_SALT - (V_N * S_N + V_T * S_T + V_S * S_S + V_IP * S_IP)) / V_B
    q_sv = q_5box(S_N, S_S, dT_PA) / SV
    return -(q_sv / S_0) * (GAMMA * (S_S - S_B) + (1.0 - GAMMA) * (S_IP - S_B))


def flows_6box(x, dT_PA=0.0):
    S_W, S_E, S_T, S_S, S_IP = x
    qW = LAM_W * (ALPHA_T * (T_S - T_0 - dT_PA) + BETA_S * (S_W - S_S)) / DENOM_T
    qE = LAM_E * (ALPHA_T * (T_S - T_0 - dT_PA) + BETA_S * (S_E - S_S)) / DENOM_T
    return qW, qE


def rhs_6box(x, H_W_sv, H_b_sv, K_WE_sv=1.5, K_mono_sv=None, dT_PA=0.0):
    S_W, S_E, S_T, S_S, S_IP = x
    S_B = (C_SALT - (V_W * S_W + V_E * S_E + V_T * S_T + V_S * S_S + V_IP * S_IP)) / V_B
    qW, qE = flows_6box(x, dT_PA)
    H_W = H_W_sv * SV
    H_b = H_b_sv * SV
    K_WE = K_WE_sv * SV
    if K_mono_sv is None:
        KW, KE, KS = K_W_BI, K_E_BI, K_S_BI
    else:
        KW, KE, KS = W_W * K_mono_sv * SV, W_E * K_mono_sv * SV, K_mono_sv * SV
    c_S = A_S / (A_S + A_IP)
    c_IP = A_IP / (A_S + A_IP)
    F_W = F_W0 + W_W * A_N * H_b + H_W
    F_E = F_E0 + W_E * A_N * H_b
    F_T = F_T0 + A_T * H_b
    F_S = F_S0 + A_S * H_b - c_S * H_W
    F_IP = F_IP0 + A_IP * H_b - c_IP * H_W

    adv_W = qW * (S_T - S_W) if np.real(qW) >= 0.0 else (-qW) * (S_B - S_W)
    adv_E = qE * (S_T - S_E) if np.real(qE) >= 0.0 else (-qE) * (S_B - S_E)
    dW = (adv_W + KW * (S_T - S_W) + K_WE * (S_E - S_W) - F_W * S_0) / V_W
    dE = (adv_E + KE * (S_T - S_E) + K_WE * (S_W - S_E) - F_E * S_0) / V_E
    q_tot = qW + qE
    S_in_S = GAMMA * S_S + (1.0 - GAMMA) * S_IP
    flux_T = 0.0
    if np.real(qW) < 0.0:
        flux_T = flux_T + (-qW) * (S_W - S_T)
    if np.real(qE) < 0.0:
        flux_T = flux_T + (-qE) * (S_E - S_T)
    if np.real(q_tot) >= 0.0:
        flux_T = flux_T + q_tot * (S_in_S - S_T)
    dT = (flux_T + KS * (S_S - S_T) + KW * (S_W - S_T) + KE * (S_E - S_T) - F_T * S_0) / V_T
    if np.real(q_tot) >= 0.0:
        dS = ((GAMMA * q_tot + ETA) * (S_B - S_S)
              + K_IP * (S_IP - S_S) + KS * (S_T - S_S) - F_S * S_0) / V_S
        dIP = ((1.0 - GAMMA) * q_tot * (S_B - S_IP)
               + K_IP * (S_S - S_IP) - F_IP * S_0) / V_IP
    else:
        qm = -q_tot
        dS = (GAMMA * qm * (S_T - S_S) + ETA * (S_B - S_S)
              + K_IP * (S_IP - S_S) + KS * (S_T - S_S) - F_S * S_0) / V_S
        dIP = ((1.0 - GAMMA) * qm * (S_T - S_IP)
               + K_IP * (S_S - S_IP) - F_IP * S_0) / V_IP
    return np.array([dW, dE, dT, dS, dIP]) * YRS


def obs_6box(x):
    """Returns [q_W (Sv), q_E (Sv), q_tot (Sv), F_ovS (Sv), T_W (degC), T_E (degC)]."""
    S_W, S_E, S_T, S_S, S_IP = x
    S_B = (C_SALT - (V_W * S_W + V_E * S_E + V_T * S_T + V_S * S_S + V_IP * S_IP)) / V_B
    qW, qE = flows_6box(x)
    qW_s, qE_s = qW / SV, qE / SV
    qt_s = qW_s + qE_s
    fovs = -(qt_s / S_0) * (GAMMA * (S_S - S_B) + (1.0 - GAMMA) * (S_IP - S_B))
    T_W = T_0 + (MU / W_W) * qW
    T_E = T_0 + (MU / W_E) * qE
    return np.array([qW_s, qE_s, qt_s, fovs, T_W, T_E])


def jac_6box(x, HW, Hb, KWE=1.5, K_mono=None, h=1e-20):
    """Exact machine-precision complex-step Jacobian."""
    J = np.zeros((5, 5))
    xc = x.astype(np.complex128)
    for i in range(5):
        xp = xc.copy(); xp[i] += 1j * h
        J[:, i] = np.imag(rhs_6box(xp, HW, Hb, KWE, K_mono)) / h
    return J


def C_6box(x, h=1e-20):
    """Exact machine-precision complex-step observation Jacobian."""
    C = np.zeros((6, 5))
    xc = x.astype(np.complex128)
    for i in range(5):
        xp = xc.copy(); xp[i] += 1j * h
        C[:, i] = np.imag(obs_6box(xp)) / h
    return C


print("=" * 78)
print("PC-000821 VERIFICATION: FORCING CONDITIONS & EARLY-WARNING INDICATORS FOR AMOC")
print("=" * 78)

# Compute exact baseline FAMOUS_B landmarks dynamically (zero hardcoded thresholds)
x0_5 = fsolve(rhs_5box, S_INIT5[:4], args=(0.0, K_N_BI, K_S_BI, 0.0), xtol=1e-13)
Q0_BI = q_5box(x0_5[0], x0_5[2]) / SV
res_fold = minimize_scalar(lambda qv: -solve_eq_given_q5(qv)[1], bounds=(3.0, 11.0),
                           method='bounded', options={'xatol': 1e-11})
H_FOLD = float(-res_fold.fun)
Q_FOLD = float(res_fold.x)

def max_re_bi_at_q(qv):
    xq, hq = solve_eq_given_q5(qv)
    return float(np.max(np.linalg.eigvals(jac_5box(xq, hq)).real))

Q_HOPF = brentq(max_re_bi_at_q, Q_FOLD + 0.05, Q0_BI, xtol=1e-10)
x_hopf5, H_HOPF = solve_eq_given_q5(Q_HOPF)
assert abs(Q0_BI - 15.544529) < 1e-4
assert abs(H_HOPF - 0.218995) < 1e-5
assert abs(H_FOLD - 0.221408) < 1e-5
print(f"\n[BASELINE] FAMOUS_B (1xCO2): q0={Q0_BI:.4f} Sv, H_Hopf={H_HOPF:.5f} Sv (q={Q_HOPF:.3f} Sv), "
      f"H_fold={H_FOLD:.5f} Sv (q={Q_FOLD:.3f} Sv)")

# ============================================================================
# PART 1: THEOREM 1 — ADVECTIVE SLOWING DOWN & MONOSTABLE FALSE ALARMS
# ============================================================================
print("\n[PART 1] THEOREM 1: ADVECTIVE SLOWING DOWN & MONOSTABLE FALSE ALARMS")
print("  1A. Cessi (1994) analytic monostable slowing (mu^2 < 3, peak at y* = 2/3):")
for mu2 in [1.0, 2.0, 2.5, 2.8]:
    lam0 = -(1.0 + mu2)
    lam_max = -(1.0 - mu2 / 3.0)
    F_star = (2.0 / 3.0) * (1.0 + mu2 / 9.0)
    vrat = lam0 / lam_max
    y_star = 2.0 / 3.0
    dlam_dy = mu2 * (4.0 - 6.0 * y_star)
    assert abs(dlam_dy) < 1e-14
    print(f"    mu^2={mu2:4.2f}: F*={F_star:.4f}, lam(0)={lam0:.4f}, lam_max={lam_max:.4f}, Var_max/Var_0={vrat:6.2f}x")

print("\n  1B. Wood et al. (2019) FAMOUS_B Bistable vs Monostable Benchmark (K=27 Sv):")
B_n5 = np.array([A_N / V_N, A_T / V_T, A_S / V_S, A_IP / V_IP]) * SV * S_0 * YRS * 0.05
Q_n5 = np.outer(B_n5, B_n5)
c_q5 = np.array([G_S / SV, 0.0, -G_S / SV, 0.0])

x_m = S_INIT5[:4].copy()
Hs_m = np.linspace(0.0, 0.30, 121)
lams_m, vars_m, ar1s_m, fovs_m, qs_m = [], [], [], [], []
for H in Hs_m:
    x_m = fsolve(rhs_5box, x_m, args=(H, K_MONO_ZIM, K_MONO_ZIM), xtol=1e-13)
    J = jac_5box(x_m, H, K_MONO_ZIM, K_MONO_ZIM)
    ev = np.linalg.eigvals(J)
    l1 = ev[np.argmax(ev.real)]
    Sig = solve_continuous_lyapunov(J, -Q_n5)
    vq = float(c_q5 @ Sig @ c_q5)
    ar1 = float(c_q5 @ expm(J * 1.0) @ Sig @ c_q5) / vq
    lams_m.append(l1.real); vars_m.append(vq); ar1s_m.append(ar1)
    fovs_m.append(FovS_5box(x_m)); qs_m.append(q_5box(x_m[0], x_m[2]) / SV)
lams_m = np.array(lams_m); vars_m = np.array(vars_m)
ar1s_m = np.array(ar1s_m); fovs_m = np.array(fovs_m); qs_m = np.array(qs_m)
i_pk = np.argmax(lams_m)
assert np.all(np.diff(fovs_m) > 0), "Monostable K=27 Sv FovS must be strictly increasing on H>=0!"
assert lams_m[i_pk] < 0.0, "Monostable K=27 Sv must have strictly negative ceiling!"
print(f"    Monostable K=27 Sv: H=0 -> lam1={lams_m[0]:.6f}/yr (tau={-1/lams_m[0]:.1f} yr), FovS={fovs_m[0]:.5f} Sv")
print(f"    Monostable peak:    H={Hs_m[i_pk]:.4f} Sv (q={qs_m[i_pk]:.3f} Sv) -> lam_max={lams_m[i_pk]:.6f}/yr "
      f"(tau={-1/lams_m[i_pk]:.1f} yr), Var/Var0={vars_m[i_pk]/vars_m[0]:.3f}x, AR1={ar1s_m[0]:.5f}->{ar1s_m[i_pk]:.5f}")
x_qp_m, H_qp_m = solve_eq_given_q5(1e-5, K_MONO_ZIM, K_MONO_ZIM)
lam_qp_m = float(np.max(np.linalg.eigvals(jac_5box(x_qp_m, H_qp_m, K_MONO_ZIM, K_MONO_ZIM, eps=1e-10)).real))
assert lam_qp_m < 0.0, "Continuous q->0+ limit must remain strictly negative!"
print(f"    Continuous q->0+ limit: H={H_qp_m:.5f} Sv -> lam1={lam_qp_m:.6f}/yr (tau={-1/lam_qp_m:.1f} yr, strictly negative)")
print(f"    FovS strictly increasing on [0, 0.30] Sv (ZERO interior min): {bool(np.all(np.diff(fovs_m) > 0))}")

# Exact structural thresholds K_FovS < K_cusp < K_osc dynamically computed via root-finding
def dFovS_dH0(K_sv):
    K = K_sv * SV
    x0 = fsolve(rhs_5box, S_INIT5[:4], args=(0.0, K, K), xtol=1e-13)
    xp = fsolve(rhs_5box, x0, args=(1e-4, K, K), xtol=1e-13)
    xm = fsolve(rhs_5box, x0, args=(-1e-4, K, K), xtol=1e-13)
    return (FovS_5box(xp) - FovS_5box(xm)) / 2e-4

def dH_dq0_plus(K_sv):
    K = K_sv * SV
    return (solve_eq_given_q5(1e-6, K, K)[1] - solve_eq_given_q5(0.0, K, K)[1]) / 1e-6

K_FOVS = brentq(dFovS_dH0, 10.0, 20.0, xtol=1e-7)
K_CUSP = brentq(dH_dq0_plus, 18.0, 24.0, xtol=1e-9)
lo, hi = 21.0, 26.0
for _ in range(45):
    mid = 0.5 * (lo + hi)
    K = mid * SV
    x0 = fsolve(rhs_5box, S_INIT5[:4], args=(0.0, K, K), xtol=1e-13)
    ev = np.linalg.eigvals(jac_5box(x0, 0.0, K, K))
    if abs(ev[np.argmax(ev.real)].imag) > 1e-10:
        lo = mid
    else:
        hi = mid
K_OSC = 0.5 * (lo + hi)
assert K_FOVS < K_CUSP < K_OSC < 27.0
print(f"    Exact structural thresholds: K_FovS={K_FOVS:.4f} Sv < K_cusp={K_CUSP:.4f} Sv < K_osc={K_OSC:.4f} Sv < K_Zim=27.0 Sv")

# Monte Carlo false-alarm rates (exact ensemble-mean detrending)
rng1 = np.random.default_rng(202601)
M_c = 500; dt_c = 0.05; T_c = 100; mu2 = 2.0; sig_c = 0.02
y = np.zeros(M_c)
for _ in range(200):
    y += (0.0 - y * (1.0 + mu2 * (1.0 - y) ** 2)) * dt_c + sig_c * np.sqrt(dt_c) * rng1.standard_normal(M_c)
y_hist = np.zeros((T_c, M_c))
for k in range(T_c):
    for sub in range(int(1.0 / dt_c)):
        F_cur = (2.0 / 3.0) * (1.0 + mu2 / 9.0) * ((k + sub * dt_c) / T_c)
        y += (F_cur - y * (1.0 + mu2 * (1.0 - y) ** 2)) * dt_c + sig_c * np.sqrt(dt_c) * rng1.standard_normal(M_c)
    y_hist[k] = y
y_res = y_hist - np.mean(y_hist, axis=1, keepdims=True)
Wc = 20; st_c = np.arange(0, T_c - Wc + 1, 4)
tv_c, tl_c = np.zeros(M_c), np.zeros(M_c)
for m in range(M_c):
    vs, ls = [], []
    for st in st_c:
        seg = y_res[st:st + Wc, m]; seg -= np.mean(seg)
        vs.append(np.var(seg))
        r1 = np.dot(seg[:-1], seg[1:]) / np.dot(seg[:-1], seg[:-1])
        ls.append(np.log(max(r1, 1e-6)))
    tv_c[m] = kendalltau(st_c, vs).statistic
    tl_c[m] = kendalltau(st_c, ls).statistic
print(f"    MC Cessi monostable (mu^2=2.0, M={M_c}, exact detrend): "
      f"Var FA(tau>0)={100*np.mean(tv_c>0):.1f}% (tau>0.3: {100*np.mean(tv_c>0.3):.1f}%, mean={np.mean(tv_c):+.3f}), "
      f"AR1/lam FA(tau>0)={100*np.mean(tl_c>0):.1f}% (tau>0.3: {100*np.mean(tl_c>0.3):.1f}%, mean={np.mean(tl_c):+.3f})")

M_w = 300; T_w = 4000; dt_w = 1.0
x0_m = fsolve(rhs_5box, S_INIT5[:4], args=(0.0, K_MONO_ZIM, K_MONO_ZIM), xtol=1e-13)
b_w = np.array([A_N / V_N, A_T / V_T, A_S / V_S, A_IP / V_IP]) * SV * S_0 * YRS * 0.08
Xw = np.tile(x0_m[:, None], (1, M_w))
for _ in range(500):
    Xw += rhs_5box_vec(Xw, 0.0, K_MONO_ZIM) * dt_w + b_w[:, None] * rng1.standard_normal(M_w)
q_hw = np.zeros((T_w, M_w)); fov_hw = np.zeros((T_w, M_w))
for yr in range(T_w):
    Xw += rhs_5box_vec(Xw, 0.22 * yr / T_w, K_MONO_ZIM) * dt_w + b_w[:, None] * rng1.standard_normal(M_w)
    S_B = (C_SALT - (V_N * Xw[0] + V_T * Xw[1] + V_S * Xw[2] + V_IP * Xw[3])) / V_B
    q_sv = q_5box(Xw[0], Xw[2]) / SV
    q_hw[yr] = q_sv
    fov_hw[yr] = -(q_sv / S_0) * (GAMMA * (Xw[2] - S_B) + (1.0 - GAMMA) * (Xw[3] - S_B))
q_rw = q_hw - np.mean(q_hw, axis=1, keepdims=True)
Ww = 800; st_w = np.arange(0, T_w - Ww + 1, 80)
tv_w, tl_w, tf_w = np.zeros(M_w), np.zeros(M_w), np.zeros(M_w)
for m in range(M_w):
    vs, ls = [], []
    for st in st_w:
        seg = q_rw[st:st + Ww, m]; seg -= np.mean(seg)
        vs.append(np.var(seg))
        r10 = np.dot(seg[:-10], seg[10:]) / np.dot(seg[:-10], seg[:-10])
        ls.append(np.log(max(r10, 1e-6)) / 10.0)
    tv_w[m] = kendalltau(st_w, vs).statistic
    tl_w[m] = kendalltau(st_w, ls).statistic
    tf_w[m] = kendalltau(np.arange(0, T_w, 20), fov_hw[::20, m]).statistic
print(f"    MC Wood monostable (K=27 Sv, T=4000yr, W=800yr, M={M_w}, exact detrend): "
      f"Var FA(tau>0)={100*np.mean(tv_w>0):.1f}%, AR10/lam FA(tau>0)={100*np.mean(tl_w>0):.1f}%, "
      f"FovS rising={100*np.mean(tf_w>0):.1f}% (mean tau={np.mean(tf_w):+.3f})")

# ============================================================================
# PART 2: THEOREM 2 — GIRSANOV CRLB, EXACT DECOMPOSITION & R_mean SENSITIVITY
# ============================================================================
print("\n[PART 2] THEOREM 2: CLOSED-FORM GIRSANOV CRLB, FIM LADDER & R_mean SENSITIVITY")
def G_f(u): return 2.0 / np.sqrt(1.0 - u) + 4.0 * np.sqrt(1.0 - u) - (2.0 / 3.0) * (1.0 - u) ** 1.5 - 16.0 / 3.0
def H_f(u): return 4.0 / 3.0 - 2.0 * np.sqrt(1.0 - u) + (2.0 / 3.0) * (1.0 - u) ** 1.5
def K_f(u): return (2.0 / 3.0) * (1.0 - (1.0 - u) ** 1.5)

u_chk = 96.0 / 133.0  # Ditlevsen & Ditlevsen (2023) horizon: 1924-2020 (T=96 yr), Dtc=133 yr
s_g = np.linspace(0.0, u_chk, 20001)
assert abs(np.trapezoid(s_g ** 2 / (1.0 - s_g) ** 1.5, s_g) - G_f(u_chk)) < 1e-7
assert abs(np.trapezoid(s_g / np.sqrt(1.0 - s_g), s_g) - H_f(u_chk)) < 1e-7
assert abs(np.trapezoid(np.sqrt(1.0 - s_g), s_g) - K_f(u_chk)) < 1e-7
schur_u = G_f(u_chk) - H_f(u_chk) ** 2 / K_f(u_chk)
schur_pen = np.sqrt(G_f(u_chk) / schur_u)
# Verify small-u leading coefficient: (G - H^2/K) / u^3 -> 1/12
u_sm = 1e-3
assert abs((G_f(u_sm) - H_f(u_sm) ** 2 / K_f(u_sm)) / u_sm ** 3 - 1.0 / 12.0) < 1e-3
print(f"  2A. Closed-form Girsanov integrals at u=96/133={u_chk:.6f}: "
      f"G={G_f(u_chk):.6f}, H={H_f(u_chk):.6f}, K={K_f(u_chk):.6f}, "
      f"Schur={schur_u:.6f}, sqrt(G/Schur)={schur_pen:.3f}x")

T_DIT = 96.0
DTC_DIT = 133.0


def crlb_ad_exact_ic(u_val, Dtc_val, tau0_val):
    """Exact closed-form adiabatic CRLB including stationary IC term 1/(2*alpha0^2)."""
    N0 = Dtc_val / tau0_val
    return Dtc_val * 2.0 * np.sqrt(2.0) / np.sqrt(N0 * (G_f(u_val) - H_f(u_val) ** 2 / (K_f(u_val) + 1.0 / N0)))


def crlb_ad_dropped_ic_approx(u_val, Dtc_val, tau0_val):
    """Large-(alpha0*Dtc) asymptotic approximation omitting 1/(2*alpha0^2) (NOT a lower bound)."""
    N0 = Dtc_val / tau0_val
    return Dtc_val * 2.0 * np.sqrt(2.0) / np.sqrt(N0 * (G_f(u_val) - H_f(u_val) ** 2 / K_f(u_val)))


print("  2B. Exact-IC Adiabatic Lower Bound vs Exact Non-Adiabatic ODE CRLB (T=96 yr, Dtc=133 yr):")
for tau0 in [0.25, 0.50, 1.0, 2.0, 5.0, 10.0]:
    a0 = 1.0 / tau0
    I11 = (a0 / (8.0 * DTC_DIT)) * G_f(u_chk)
    I12 = 0.25 * H_f(u_chk)
    I22 = (DTC_DIT / (2.0 * a0)) * K_f(u_chk) + 0.5 / (a0 ** 2)
    sd1 = 1.0 / np.sqrt(I11)
    sd2 = 1.0 / np.sqrt(I11 - I12 ** 2 / I22)
    sd2_cf = crlb_ad_exact_ic(u_chk, DTC_DIT, tau0)
    assert abs(sd2 - sd2_cf) < 1e-12, "Closed-form exact-IC formula must match matrix Schur complement!"
    sd2_no_ic = crlb_ad_dropped_ic_approx(u_chk, DTC_DIT, tau0)

    # Exact non-adiabatic variance ODE + Fisher integrals via DOP853 (cross-checked with exponential midpoint)
    def _ode_na(t, y):
        at = a0 * np.sqrt(1.0 - t / DTC_DIT)
        vt = y[0]
        d1 = 0.5 * a0 * (t / DTC_DIT ** 2) / np.sqrt(1.0 - t / DTC_DIT)
        d2 = np.sqrt(1.0 - t / DTC_DIT)
        return [-2.0 * at * vt + 1.0, d1 * d1 * vt, d1 * d2 * vt, d2 * d2 * vt]

    sol_na = solve_ivp(_ode_na, [0.0, T_DIT], [1.0 / (2.0 * a0), 0.0, 0.0, 0.0],
                       method='DOP853', rtol=1e-12, atol=1e-14)
    J11, J12, J22 = sol_na.y[1, -1], sol_na.y[2, -1], sol_na.y[3, -1] + 0.5 / (a0 ** 2)
    sd1_na = 1.0 / np.sqrt(J11)
    sd2_na = 1.0 / np.sqrt(J11 - J12 ** 2 / J22)

    # Independent exponential-midpoint quadrature cross-check
    ts_od = np.linspace(0.0, T_DIT, 4001)
    dt_od = ts_od[1] - ts_od[0]
    a_od = a0 * np.sqrt(1.0 - ts_od / DTC_DIT)
    v_od = np.zeros_like(ts_od); v_od[0] = 1.0 / (2.0 * a0)
    for k in range(len(ts_od) - 1):
        am = 0.5 * (a_od[k] + a_od[k + 1])
        e = np.exp(-2.0 * am * dt_od)
        v_od[k + 1] = v_od[k] * e + (1.0 - e) / (2.0 * am)
    da1 = 0.5 * a0 * (ts_od / DTC_DIT ** 2) / np.sqrt(1.0 - ts_od / DTC_DIT)
    da2 = np.sqrt(1.0 - ts_od / DTC_DIT)
    sd2_na_trap = 1.0 / np.sqrt(
        np.trapezoid(da1 ** 2 * v_od, ts_od)
        - np.trapezoid(da1 * da2 * v_od, ts_od) ** 2 / (np.trapezoid(da2 ** 2 * v_od, ts_od) + 0.5 / (a0 ** 2))
    )
    assert abs(sd2_na - sd2_na_trap) < 1e-3, "DOP853 vs exponential-midpoint mismatch!"

    # Verify strict Loewner ordering 0 < I_exact < I_ad and strict lower-bound inequalities
    I_ad_mat = np.array([[I11, I12], [I12, I22]])
    I_na_mat = np.array([[J11, J12], [J12, J22]])
    assert np.linalg.eigvalsh(I_ad_mat - I_na_mat)[0] > 0.0, "Loewner ordering I_exact < I_ad failed!"
    assert sd1_na > sd1 and sd2_na > sd2, "Exact-IC adiabatic lower bound failed!"
    # Also confirm that omitting 1/(2*alpha0^2) overshoots the exact non-adiabatic CRLB at u=96/133
    assert sd2_no_ic > sd2_na, "Dropped-IC asymptotic formula exceeds exact non-adiabatic CRLB here!"
    if abs(tau0 - 10.0) < 1e-12:
        assert abs(sd2 - 206.03) < 0.05, f"Expected 206.0 yr exact-IC adiabatic, got {sd2:.2f}"
        assert abs(sd2_na - 211.82) < 0.05, f"Expected 211.8 yr exact non-adiabatic, got {sd2_na:.2f}"
        assert abs(sd2_no_ic - 219.12) < 0.05, f"Expected 219.1 yr dropped-IC diagnostic, got {sd2_no_ic:.2f}"
    rel_gap = 100.0 * (sd2_na - sd2) / sd2_na
    print(f"    tau0={tau0:5.2f}yr: Adiab-IC 1p={sd1:5.1f}yr, 2p={sd2:5.1f}yr | "
          f"Non-Adiab 1p={sd1_na:5.1f}yr, 2p={sd2_na:5.1f}yr (gap={rel_gap:4.2f}%) | "
          f"dropped-IC approx={sd2_no_ic:5.1f}yr [invalid as LB]")

# Global parameter-space check of Loewner theorem: 0 < I_exact < I_ad => SD_exact > SD_ad(exact-IC)
n_loewner = 0
min_sd_ratio = np.inf
for u_v in [0.05, 0.10, 0.25, 0.50, u_chk, 0.90, 0.98]:
    for N0_v in [0.5, 1.0, 2.0, 5.0, 13.3, 50.0, 266.0, 1000.0]:
        def _ode_nd(s, y):
            as_ = N0_v * np.sqrt(1.0 - s)
            vt = y[0]
            d1 = 0.5 * N0_v * s / np.sqrt(1.0 - s)
            d2 = np.sqrt(1.0 - s)
            return [-2.0 * as_ * vt + 1.0, d1 * d1 * vt, d1 * d2 * vt, d2 * d2 * vt]

        sol_nd = solve_ivp(_ode_nd, [0.0, u_v], [1.0 / (2.0 * N0_v), 0.0, 0.0, 0.0],
                           method='DOP853', rtol=1e-11, atol=1e-13)
        J_nd = np.array([[sol_nd.y[1, -1], sol_nd.y[2, -1]],
                         [sol_nd.y[2, -1], sol_nd.y[3, -1] + 0.5 / (N0_v ** 2)]])
        I_nd = np.array([[(N0_v / 8.0) * G_f(u_v), 0.25 * H_f(u_v)],
                         [0.25 * H_f(u_v), (1.0 / (2.0 * N0_v)) * K_f(u_v) + 0.5 / (N0_v ** 2)]])
        assert np.linalg.eigvalsh(I_nd - J_nd)[0] > 0.0
        sd_na_nd = 1.0 / np.sqrt(J_nd[0, 0] - J_nd[0, 1] ** 2 / J_nd[1, 1])
        sd_ad_nd = 1.0 / np.sqrt(I_nd[0, 0] - I_nd[0, 1] ** 2 / I_nd[1, 1])
        assert sd_na_nd > sd_ad_nd
        min_sd_ratio = min(min_sd_ratio, sd_na_nd / sd_ad_nd)
        n_loewner += 1
print(f"    Global Loewner theorem check (u in [0.05,0.98], alpha0*Dtc in [0.5,1000]): "
      f"{n_loewner}/{n_loewner} strict I_exact < I_ad & SD_exact > SD_ad(exact-IC) (min ratio={min_sd_ratio:.6f})")

# 2C. Exact Nested Nuisance-Parameter FIM Decomposition (Reviewer Request #1)
dt_f = 0.25; N_f = int(round(T_DIT / dt_f)); ts_f = np.arange(N_f) * dt_f
s_t = ts_f / DTC_DIT

def cov_time_ou(Dtc, al0, sg, v_amv, v_obs, kap=1.0 / 15.0):
    a_t = al0 * np.sqrt(np.maximum(1.0 - ts_f / Dtc, 1e-8))
    C = np.zeros((N_f, N_f))
    v = sg ** 2 / (2.0 * a_t[0])
    C[0, 0] = v
    for k in range(1, N_f):
        phi = np.exp(-0.5 * (a_t[k - 1] + a_t[k]) * dt_f)
        q = (sg ** 2 / (2.0 * a_t[k])) * (1.0 - phi ** 2)
        v = phi ** 2 * v + q
        C[k, k] = v; C[k, :k] = phi * C[k - 1, :k]; C[:k, k] = C[k, :k]
    if v_amv > 0.0:
        C += v_amv * np.exp(-kap * np.abs(ts_f[:, None] - ts_f[None, :]))
    if v_obs > 0.0:
        C += v_obs * np.eye(N_f)
    return C

def build_fim_blocks(tau0_f, famv, fobs):
    a0_f = 1.0 / tau0_f; sig_f = 1.0; vx0 = sig_f ** 2 / (2.0 * a0_f)
    vamv = famv * vx0; vobs = fobs * vx0
    S0 = cov_time_ou(DTC_DIT, a0_f, sig_f, vamv, vobs)
    Si = np.linalg.inv(S0)
    dS1 = (cov_time_ou(DTC_DIT + 0.1, a0_f, sig_f, vamv, vobs) - cov_time_ou(DTC_DIT - 0.1, a0_f, sig_f, vamv, vobs)) / 0.2
    dS2 = (cov_time_ou(DTC_DIT, a0_f * 1.001, sig_f, vamv, vobs) - cov_time_ou(DTC_DIT, a0_f * 0.999, sig_f, vamv, vobs)) / (0.002 * a0_f)
    dS3 = (cov_time_ou(DTC_DIT, a0_f, sig_f * 1.001, vamv, vobs) - cov_time_ou(DTC_DIT, a0_f, sig_f * 0.999, vamv, vobs)) / (0.002 * sig_f)
    Ms = [Si @ dS for dS in (dS1, dS2, dS3)]
    I_csd = np.array([[0.5 * np.sum(Ms[i] * Ms[j].T) for j in range(3)] for i in range(3)])
    return vx0, Si, I_csd

def fim_ladder_from_blocks(vx0, Si, I_csd, R_mean):
    """Parameter order: [0: Dtc, 1: alpha0, 2: sigma, 3: m, 4: Dmu, 5: beta1]."""
    Dmu = R_mean * np.sqrt(vx0)
    dmu_dtc = Dmu * 0.5 * s_t / (DTC_DIT * np.sqrt(1.0 - s_t))
    dmu_m = np.ones(N_f); dmu_Dmu = np.sqrt(1.0 - s_t); dmu_b1 = ts_f
    F6 = np.zeros((6, 6))
    F6[:3, :3] = I_csd
    Jm6 = np.column_stack([dmu_dtc, np.zeros(N_f), np.zeros(N_f), dmu_m, dmu_Dmu, dmu_b1])
    F6 += Jm6.T @ Si @ Jm6
    def sd(idx):
        return float(np.sqrt(np.linalg.inv(F6[np.ix_(idx, idx)])[0, 0]))
    im_pin = float(dmu_dtc @ Si @ dmu_dtc)
    Jm_md = np.column_stack([dmu_m, dmu_Dmu])
    M_md = Jm_md.T @ Si @ Jm_md
    c_md = Jm_md.T @ Si @ dmu_dtc
    im_free = im_pin - float(c_md @ np.linalg.solve(M_md, c_md))
    frac_lost = 1.0 - (im_free / im_pin) if im_pin > 0.0 else 0.0
    return {
        'pin': sd([0]),
        'free_a0': sd([0, 1]),
        'free_m_Dmu': sd([0, 3, 4]),
        'free_m_Dmu_a0': sd([0, 1, 3, 4]),
        'free_all5': sd([0, 1, 2, 3, 4]),
        'free_lin6': sd([0, 1, 2, 3, 4, 5]),
        'csd3': float(np.sqrt(np.linalg.inv(I_csd)[0, 0])),
        'frac_mean_lost': frac_lost,
    }

print("\n  2C. Exact Nested Nuisance-Parameter FIM Decomposition (T=96 yr, Dtc=133 yr, dt=0.25 yr, illustrative R_mean=3.0):")
blocks_cache = {}
for tau0_f in [0.5, 2.0]:
    print(f"    [tau0 = {tau0_f:.1f} yr, R_mean = 3.0]:")
    for lbl, famv, fobs in [("Clean (no AMV, no obs err)", 0.0, 0.0),
                            ("HadISST obs err (0.3 v_x0)", 0.0, 0.3),
                            ("AMV red noise (0.5 v_x0, 15yr)", 0.5, 0.0),
                            ("AMV+obs (0.8 v_x0, 0.3 v_x0)", 0.8, 0.3)]:
        vx0, Si, I_csd = build_fim_blocks(tau0_f, famv, fobs)
        blocks_cache[(tau0_f, lbl)] = (vx0, Si, I_csd)
        r = fim_ladder_from_blocks(vx0, Si, I_csd, 3.0)
        if tau0_f == 0.5 and famv == 0.0 and fobs == 0.0:
            assert abs(r['pin'] - 18.2) < 0.1
            assert abs(r['free_a0'] - 19.8) < 0.1
            assert abs(r['free_m_Dmu'] - 34.1) < 0.1
            assert abs(r['free_m_Dmu_a0'] - 49.4) < 0.1
            assert abs(r['free_all5'] - 49.4) < 0.1
            assert abs(r['free_lin6'] - 50.1) < 0.1
            assert r['frac_mean_lost'] > 0.99
        print(f"      {lbl:30s}: pin={r['pin']:5.1f} | +a0={r['free_a0']:5.1f} | "
              f"+(m,Dm)={r['free_m_Dmu']:5.1f} ({r['free_m_Dmu']/r['pin']:.2f}x) | "
              f"+(m,Dm,a0)={r['free_m_Dmu_a0']:5.1f} | +(m,Dm,a0,sig)={r['free_all5']:5.1f} ({r['free_all5']/r['pin']:.2f}x) | "
              f"+lin={r['free_lin6']:5.1f} | CSD3={r['csd3']:5.1f} yr [mean lost={100*r['frac_mean_lost']:.1f}%]")

# 2D. Exact Saddle-Node Derivation of R_mean, Sensitivity over R_mean in [0, 6], & DD23 Parameter Check (Reviewer Request #2)
print("\n  2D. Derivation of R_mean & Sensitivity Across R_mean in {0, 1, 2, 3, 4, 5, 6}:")
# Verify exact identity R_mean = Dmu/sig_stat = sqrt(4*|lam0|^(3/2)/(A^(1/2)*sig^2)) = sqrt(3*Delta(lam0)/sig^2)
A_dd = 2.34 / 2.7  # From DD23: -A*lam0 = 2.34 yr^-2, lam0 = -2.7 (Fig. 4a), sig^2 = 0.3
lam0_dd = -2.7; sig2_dd = 0.3
a0_dd = 2.0 * np.sqrt(A_dd * abs(lam0_dd))
tau0_dd = 1.0 / a0_dd
Dmu_dd = np.sqrt(abs(lam0_dd) / A_dd)
sig_stat_dd = np.sqrt(sig2_dd / (2.0 * a0_dd))
R_dd = Dmu_dd / sig_stat_dd
Delta_bar_dd = 4.0 * abs(lam0_dd) ** 1.5 / (3.0 * np.sqrt(A_dd))
assert abs(R_dd - np.sqrt(3.0 * Delta_bar_dd / sig2_dd)) < 1e-12
tn_m04 = (np.pi / np.sqrt(A_dd * 0.4)) * np.exp(8.0 * 0.4 ** 1.5 / (3.0 * np.sqrt(A_dd) * sig2_dd))
print(f"    Saddle-node identity verified: R_mean = Dmu/sig_stat = sqrt(3*Delta(lam0)/sig^2)")
print(f"    DD23 published HadISST params (-A*lam0=2.34 yr^-2, lam0=-2.7, sig^2=0.3 -> A={A_dd:.4f}):")
print(f"      alpha0={a0_dd:.3f}/yr (tau0={tau0_dd:.3f} yr), Dmu={Dmu_dd:.3f}, sig_stat={sig_stat_dd:.4f}, "
      f"R_mean={R_dd:.2f}, tau_n(lam=-0.4)={tn_m04:.1f} yr")

vx_dd, Si_dd, Icsd_dd = build_fim_blocks(tau0_dd, 0.0, 0.0)
r_dd = fim_ladder_from_blocks(vx_dd, Si_dd, Icsd_dd, R_dd)
# Exact discrete-time 54-yr pre-1924 stationary OU FIM on (alpha0, sigma, mu0=m+Dmu)
a0_d = 1.0 / tau0_dd; sig_d = 1.0
Dmu_lin = R_dd * np.sqrt(vx_dd)
dmu_dtc_d = Dmu_lin * 0.5 * s_t / (DTC_DIT * np.sqrt(1.0 - s_t))
Jm_pre = np.column_stack([dmu_dtc_d, np.zeros(N_f), np.zeros(N_f), np.ones(N_f), -(1.0 - np.sqrt(1.0 - s_t))])
F_dd_pre = np.zeros((5, 5)); F_dd_pre[:3, :3] = Icsd_dd; F_dd_pre += Jm_pre.T @ Si_dd @ Jm_pre
T_pre = 54.0; N_pre = int(round(T_pre / dt_f)); ts_pre = np.arange(N_pre) * dt_f
def stat_ou_cov(al, sg):
    return (sg ** 2 / (2.0 * al)) * np.exp(-al * np.abs(ts_pre[:, None] - ts_pre[None, :]))
S_pre = stat_ou_cov(a0_d, sig_d); Si_pre = np.linalg.inv(S_pre)
dSa_p = (stat_ou_cov(a0_d * 1.001, sig_d) - stat_ou_cov(a0_d * 0.999, sig_d)) / (0.002 * a0_d)
dSs_p = (stat_ou_cov(a0_d, sig_d * 1.001) - stat_ou_cov(a0_d, sig_d * 0.999)) / (0.002 * sig_d)
Ms_p = [Si_pre @ dSa_p, Si_pre @ dSs_p]
I_pre = np.zeros((3, 3))
for i_p in range(2):
    for j_p in range(2):
        I_pre[i_p, j_p] = 0.5 * np.sum(Ms_p[i_p] * Ms_p[j_p].T)
I_pre[2, 2] = float(np.ones(N_pre) @ Si_pre @ np.ones(N_pre))
F_dd_pre[np.ix_([1, 2, 3], [1, 2, 3])] += I_pre
sd_dd_pre5 = float(np.sqrt(np.linalg.inv(F_dd_pre)[0, 0]))
print(f"      Linearized FIM at DD23 (tau0={tau0_dd:.3f}yr, R={R_dd:.2f}, clean): "
      f"pin={r_dd['pin']:4.1f} | +(m,Dm)={r_dd['free_m_Dmu']:4.1f} | +(m,Dm,a0,sig)={r_dd['free_all5']:4.1f} "
      f"| +54yr-baseline={sd_dd_pre5:4.1f} | CSD3={r_dd['csd3']:4.1f} yr")

for lbl_s, tau0_s, key_lbl in [
    ("tau0=0.5 yr, Clean",   0.5, "Clean (no AMV, no obs err)"),
    ("tau0=0.5 yr, AMV+obs", 0.5, "AMV+obs (0.8 v_x0, 0.3 v_x0)"),
    ("tau0=2.0 yr, Clean",   2.0, "Clean (no AMV, no obs err)"),
]:
    vx0, Si, I_csd = blocks_cache[(tau0_s, key_lbl)]
    print(f"    Sensitivity [{lbl_s}]:")
    for R_val in [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0]:
        r = fim_ladder_from_blocks(vx0, Si, I_csd, R_val)
        print(f"      R_mean={R_val:3.1f}: pin={r['pin']:5.1f} | +(m,Dm)={r['free_m_Dmu']:5.1f} ({r['free_m_Dmu']/r['pin']:.2f}x) | "
              f"+(m,Dm,a0)={r['free_m_Dmu_a0']:5.1f} ({r['free_m_Dmu_a0']/r['pin']:.2f}x) | +lin={r['free_lin6']:5.1f} yr")

# 2E. Non-Stationary Observation-Error False Alarm Formula (v_eta = 0 illustration)
print("\n  2E. Non-Stationary Observation-Error False Alarm (Stationary AMOC alpha=0.50/yr, v_eta=0, dt=1 yr):")
a_st = 0.50
for vr in [1.0, 0.4, 0.1]:
    rho_e = np.exp(-a_st) / (1.0 + vr)
    a_app = -np.log(rho_e)
    drho_dv = -rho_e / (1.0 + vr)
    assert drho_dv < 0.0
    print(f"    v_eps/v_x={vr:4.2f}: rho_eff={rho_e:.4f}, alpha_app={a_app:.4f}/yr, Var_tot/v_x={1+vr:.2f}, d(rho)/d(v_eps)={drho_dv:.4f} < 0")

# ============================================================================
# PART 3: THEOREM 3 — TWO-SITE PARTIAL SPG SYMMETRY-BREAKING & EIGENSTRUCTURE
# ============================================================================
print("\n[PART 3] THEOREM 3: OSNAP 6-BOX PARTIAL SPG vs FULL AMOC EIGENSTRUCTURE")
x0_6 = fsolve(rhs_6box, np.array([S_INIT5[0], S_INIT5[0], S_INIT5[1], S_INIT5[2], S_INIT5[3]]),
              args=(0.0, 0.0, 1.5), xtol=1e-13)
qW0, qE0 = flows_6box(x0_6)
assert abs((qW0 + qE0) / SV - Q0_BI) < 1e-4
assert abs(x0_6[0] - x0_6[1]) < 1e-14

def lam_diff_analytic(H_sv, KWE_sv=0.0):
    x5 = fsolve(rhs_5box, S_INIT5[:4], args=(H_sv, K_N_BI, K_S_BI), xtol=1e-13)
    q5 = q_5box(x5[0], x5[2])
    return ((G_S * (x5[1] - x5[0]) - (q5 + K_N_BI)) / V_N - (KWE_sv * SV) / (W_W * W_E * V_N)) * YRS

x_chk6 = fsolve(rhs_6box, x0_6, args=(0.0, 0.10, 0.5), xtol=1e-13)
ev_chk6, vec_chk6 = np.linalg.eig(jac_6box(x_chk6, 0.0, 0.10, 0.5))
ld_an = lam_diff_analytic(0.10, 0.5)
i_match = np.argmin(np.abs(ev_chk6 - ld_an))
assert abs(ev_chk6[i_match] - ld_an) < 1e-9, "Analytic differential eigenvalue mismatch!"
v_diff = vec_chk6[:, i_match].real; v_diff /= np.linalg.norm(v_diff)
proj_diff = C_6box(x_chk6) @ v_diff
assert abs(proj_diff[2]) / abs(proj_diff[0]) < 1e-9, "q_tot must vanish on differential mode!"
assert abs(proj_diff[3]) / abs(proj_diff[0]) < 1e-9, "F_ovS must vanish on differential mode!"
amp_TW_TE = abs(proj_diff[4] / proj_diff[5])
assert abs(amp_TW_TE - W_E / W_W) < 1e-6, "T_W/T_E amplification must equal w_E/w_W!"

H_DIFF_0 = brentq(lam_diff_analytic, 0.0, H_HOPF - 1e-3, args=(0.0,))
K_WE_CRIT = W_W * W_E * (G_S * (x_hopf5[1] - x_hopf5[0]) - (q_5box(x_hopf5[0], x_hopf5[2]) + K_N_BI)) / SV
print(f"  3A. Exact differential eigenvalue verified to {abs(ev_chk6[i_match]-ld_an):.2e}/yr against 5x5 Jacobian.")
print(f"      Exact projection blindness on v_diff: |dq_tot/dq_W|={abs(proj_diff[2]/proj_diff[0]):.2e}, "
      f"|dF_ovS/dq_W|={abs(proj_diff[3]/proj_diff[0]):.2e}, |dT_W/dT_E|={amp_TW_TE:.4f} == w_E/w_W={W_E/W_W:.4f}")
print(f"      Symmetric partial instability H_diff(K_WE=0) = {H_DIFF_0:.6f} Sv (precedes H_Hopf={H_HOPF:.5f} Sv by {H_HOPF-H_DIFF_0:.5f} Sv)")
print(f"      Exact critical lateral exchange K_WE^crit    = {K_WE_CRIT:.4f} Sv")

def find_partial_fold(KWE):
    xc = x0_6.copy()
    lo, hi = 0.0, 0.0
    for HW in np.linspace(0.0, 0.08, 161):
        s, _, ier, _ = fsolve(rhs_6box, xc, args=(HW, 0.0, KWE), xtol=1e-13, full_output=True)
        if ier != 1: hi = HW; break
        qW, _ = flows_6box(s)
        if qW <= 0.0 or np.max(np.linalg.eigvals(jac_6box(s, HW, 0.0, KWE)).real) >= 0.0:
            hi = HW; break
        xc = s; lo = HW
    xl = xc.copy()
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        s, _, ier, _ = fsolve(rhs_6box, xl, args=(mid, 0.0, KWE), xtol=1e-13, full_output=True)
        ok = False
        if ier == 1:
            qW, _ = flows_6box(s)
            if qW > 0.0 and np.max(np.linalg.eigvals(jac_6box(s, mid, 0.0, KWE)).real) < 0.0:
                ok = True
        if ok: lo = mid; xl = s
        else: hi = mid
    return lo, xl

print("  3B. Partial SPG collapse fold H_W^fold & post-collapse active q_E across lateral mixing K_WE:")
for KWE in [0.0, 0.5, 1.0, 1.5, 2.0, 4.0]:
    hwf, xp = find_partial_fold(KWE)
    sol_p = solve_ivp(lambda t, y: rhs_6box(y, hwf + 0.004, 0.0, KWE), [0, 2500], xp, method='Radau', rtol=1e-9, atol=1e-12)
    op = obs_6box(xp); oa = obs_6box(sol_p.y[:, -1])
    print(f"    K_WE={KWE:4.1f} Sv: H_W^fold={hwf:.5f} Sv | Pre(qW,qE)=({op[0]:5.2f},{op[1]:5.2f}) -> "
          f"Post(qW,qE)=({oa[0]:+5.2f},{oa[1]:5.2f}), dFovS={oa[3]-op[3]:+.5f} Sv")

# ============================================================================
# PART 4: THEOREM 4 — OBLIQUE MVDR FILTER & 4-HYPOTHESIS MATCHED ROC-AUC / T_min
# ============================================================================
print("\n[PART 4] THEOREM 4: OBLIQUE MVDR FILTER & MATCHED-lambda1 4-HYPOTHESIS ROC-AUC")
KWE_C = 1.5
LAM_TARGET = -0.0025  # exact matched CSD restoring rate (tau = 400 yr)

def max_re_lam6(HW, Hb, K_mono=None, x_g=None):
    xg = x0_6 if x_g is None else x_g
    x = fsolve(rhs_6box, xg, args=(HW, Hb, KWE_C, K_mono), xtol=1e-13)
    ev = np.linalg.eigvals(jac_6box(x, HW, Hb, KWE_C, K_mono))
    return float(np.max(ev.real)), x

hw_fold15, _ = find_partial_fold(KWE_C)
Hb_H1 = brentq(lambda h: max_re_lam6(0.0, h, 27.0)[0] - LAM_TARGET, 0.15, 0.225, xtol=1e-6)
_, x_H1 = max_re_lam6(0.0, Hb_H1, 27.0)
HW_H2 = brentq(lambda hw: max_re_lam6(hw, 0.0)[0] - LAM_TARGET, 0.0, hw_fold15, xtol=1e-7)
_, x_H2 = max_re_lam6(HW_H2, 0.0)
Hb_H3a = brentq(lambda hb: max_re_lam6(0.0, hb)[0] - LAM_TARGET, 0.15, 0.218, xtol=1e-6)
_, x_H3a = max_re_lam6(0.0, Hb_H3a)

# Asymmetric Greenland-weighted full collapse (H_W = 0.003 Sv), exact brentq match
xg = fsolve(rhs_6box, x0_6, args=(0.003, 0.0, KWE_C), xtol=1e-13)
hb_lo_3b = 0.0
for hb in np.linspace(0.0, 0.215, 216):
    s = fsolve(rhs_6box, xg, args=(0.003, hb, KWE_C), xtol=1e-13)
    if np.max(np.linalg.eigvals(jac_6box(s, 0.003, hb, KWE_C)).real) >= LAM_TARGET:
        hb_hi_3b = hb; x_seed_3b = xg.copy(); break
    hb_lo_3b = hb; xg = s
Hb_H3b = brentq(lambda hb: max_re_lam6(0.003, hb, None, x_seed_3b)[0] - LAM_TARGET, hb_lo_3b, hb_hi_3b, xtol=1e-7)
_, x_H3b = max_re_lam6(0.003, Hb_H3b, None, x_seed_3b)

# Post-SPG Stage-2 sequential full collapse (H_W = 0.025 Sv, q_W < 0 already collapsed), exact brentq match
sol_st2 = solve_ivp(lambda t, y: rhs_6box(y, 0.025, 0.0, KWE_C), [0, 2000], x0_6, method='Radau', rtol=1e-9, atol=1e-12)
xg = sol_st2.y[:, -1]
hb_lo_3c = 0.0
for hb in np.linspace(0.0, 0.22, 221):
    s = fsolve(rhs_6box, xg, args=(0.025, hb, KWE_C), xtol=1e-13)
    if np.max(np.linalg.eigvals(jac_6box(s, 0.025, hb, KWE_C)).real) >= LAM_TARGET:
        hb_hi_3c = hb; x_seed_3c = xg.copy(); break
    hb_lo_3c = hb; xg = s
Hb_H3c = brentq(lambda hb: max_re_lam6(0.025, hb, None, x_seed_3c)[0] - LAM_TARGET, hb_lo_3c, hb_hi_3c, xtol=1e-7)
_, x_H3c = max_re_lam6(0.025, Hb_H3c, None, x_seed_3c)

# Calibrate stochastic forcing so H0 internal annual RAPID SD = 1.00 Sv
B_reg6 = np.diag([SV * S_0 / V_W, SV * S_0 / V_E, SV * S_0 / V_T, SV * S_0 / V_S, SV * S_0 / V_IP]) * YRS * 0.05
b_bas6 = np.array([W_W * A_N / V_W, W_E * A_N / V_E, A_T / V_T, A_S / V_S, A_IP / V_IP]) * SV * S_0 * YRS * 0.15
Q_raw6 = B_reg6 @ B_reg6.T + np.outer(b_bas6, b_bas6)
J0_6 = jac_6box(x0_6, 0.0, 0.0, KWE_C); C0_6 = C_6box(x0_6)
Sx0_6 = solve_continuous_lyapunov(J0_6, -Q_raw6)
Q_CAL = Q_raw6 / float(C0_6[2] @ Sx0_6 @ C0_6[2])

reg_specs = [
    ('H0',  0.0,   0.0,    None, x0_6),
    ('H1',  0.0,   Hb_H1,  27.0, x_H1),
    ('H2',  HW_H2, 0.0,    None, x_H2),
    ('H3a', 0.0,   Hb_H3a, None, x_H3a),
    ('H3b', 0.003, Hb_H3b, None, x_H3b),
    ('H3c', 0.025, Hb_H3c, None, x_H3c),
]
reg_d = {}
for name, hw, hb, km, x in reg_specs:
    J = jac_6box(x, hw, hb, KWE_C, km)
    ev, vec = np.linalg.eig(J)
    idx = np.argmax(ev.real)
    C = C_6box(x)
    Sx = solve_continuous_lyapunov(J, -Q_CAL)
    Co = C @ Sx @ C.T
    reg_d[name] = (x, J, C, Sx, Co, ev[idx], vec[:, idx])
    if name != 'H0':
        assert abs(ev[idx].real - LAM_TARGET) < 1e-5, f"{name} eigenvalue match failed!"

idx3 = [0, 1, 3]
v_W = reg_d['H2'][6].real; v_W /= np.linalg.norm(v_W)
a_W = reg_d['H2'][2][idx3, :] @ v_W
Co3a = reg_d['H3a'][4][np.ix_(idx3, idx3)]
_, ec3a = np.linalg.eigh(Co3a)
a_E = ec3a[:, -1]
OSD3 = np.array([0.4, 0.8, 0.015])
AMV3 = np.array([0.5, 0.5, 0.0])
Sig_n_inv = np.diag(1.0 / OSD3 ** 2)
A_con = np.column_stack([a_E, a_W])
w_mvdr = Sig_n_inv @ A_con @ np.linalg.inv(A_con.T @ Sig_n_inv @ A_con) @ np.array([1.0, 0.0])
leakage = abs(np.dot(w_mvdr, a_W)) / (np.linalg.norm(w_mvdr) * np.linalg.norm(a_W))
assert leakage < 1e-14, "MVDR leakage must vanish to machine precision!"

print(f"  4A. Oblique MVDR Filter exact null-space leakage |w^T a_W|/(||w||||a_W||) = {leakage:.2e}")
print("  4B. Matched Re(lam1) = -0.00250/yr Variance Amplification (relative to H0):")
v0_W = reg_d['H0'][4][0, 0]; v0_R = reg_d['H0'][4][2, 2]
v0_M = float(w_mvdr @ reg_d['H0'][4][np.ix_(idx3, idx3)] @ w_mvdr)
for nm in ['H0', 'H1', 'H2', 'H3a', 'H3b', 'H3c']:
    Co = reg_d[nm][4]; l1 = reg_d[nm][5]
    vW = Co[0, 0] / v0_W; vR = Co[2, 2] / v0_R
    vM = float(w_mvdr @ Co[np.ix_(idx3, idx3)] @ w_mvdr) / v0_M
    cWE = Co[0, 1] / np.sqrt(Co[0, 0] * Co[1, 1])
    print(f"    {nm:4s} (lam1={l1.real:+.5f}{l1.imag:+.5f}j): Var(qW)={vW:6.2f}x | Var(RAPID)={vR:5.2f}x | "
          f"Var(MVDR)={vM:5.2f}x | Corr(qW,qE)={cWE:+.3f}")

rng4 = np.random.default_rng(202604)

def build_mv_cov(J, C, N_yr, osd, avec, amv_tau=15.0):
    m = C.shape[0]
    Sx = solve_continuous_lyapunov(J, -Q_CAL)
    Phi = expm(J * 1.0)
    blocks = []
    P = np.eye(5)
    for k in range(N_yr):
        G_k = C @ P @ Sx @ C.T + np.exp(-k / amv_tau) * np.outer(avec, avec)
        if k == 0:
            G_k = G_k + np.diag(osd ** 2)
        blocks.append(G_k)
        P = P @ Phi
    Big = np.zeros((m * N_yr, m * N_yr))
    for i in range(N_yr):
        for j in range(i, N_yr):
            Big[j * m:(j + 1) * m, i * m:(i + 1) * m] = blocks[j - i]
            if j > i:
                Big[i * m:(i + 1) * m, j * m:(j + 1) * m] = blocks[j - i].T
    return Big

def mc_auc_suite(muA, SigA, muB, SigB, m_ch, M=1200):
    cA = cho_factor(SigA); cB = cho_factor(SigB)
    ldA = 2.0 * np.sum(np.log(np.diag(cA[0])))
    ldB = 2.0 * np.sum(np.log(np.diag(cB[0])))
    d = len(muA)
    YA = muA[:, None] + np.linalg.cholesky(SigA) @ rng4.standard_normal((d, M))
    YB = muB[:, None] + np.linalg.cholesky(SigB) @ rng4.standard_normal((d, M))
    def llr(Y):
        dA = Y - muA[:, None]; dB = Y - muB[:, None]
        return 0.5 * (ldA - ldB + np.sum(dA * cho_solve(cA, dA), axis=0) - np.sum(dB * cho_solve(cB, dB), axis=0))
    def auc_pwr(sA, sB):
        all_s = np.concatenate([sA, sB])
        ranks = np.argsort(np.argsort(all_s)) + 1
        return (np.sum(ranks[M:]) - M * (M + 1) / 2.0) / (M * M), float(np.mean(sB > np.quantile(sA, 0.95)))
    anp, pnp = auc_pwr(llr(YA), llr(YB))
    if m_ch == 1:
        avar, _ = auc_pwr(np.var(YA, axis=0), np.var(YB, axis=0))
        YcA = YA - np.mean(YA, axis=0, keepdims=True)
        YcB = YB - np.mean(YB, axis=0, keepdims=True)
        ar1A = np.sum(YcA[:-1] * YcA[1:], axis=0) / np.sum(YcA[:-1] ** 2, axis=0)
        ar1B = np.sum(YcB[:-1] * YcB[1:], axis=0) / np.sum(YcB[:-1] ** 2, axis=0)
        aar1, _ = auc_pwr(ar1A, ar1B)
        return anp, pnp, avar, aar1
    return anp, pnp, np.nan, np.nan

print("\n  4C. Matched-lambda1 Fluctuation-Only ROC-AUC at T=40 yr (H3a Full vs H0, H1, H2; AMV+Array Noise):")
T_cmp = 40
for lbl, ch, osd, av in [
    ("Univar OSNAP-W/SPG", [0],     np.array([0.4]),   np.array([0.5])),
    ("Univar RAPID 26.5N", [2],     np.array([0.9]),   np.array([1.0])),
    ("Univar SAMBA FovS",  [3],     np.array([0.015]), np.array([0.0])),
    ("Oblique MVDR (1D)",  'MVDR',  OSD3,              AMV3),
    ("Joint [qW,qE,FovS]", idx3,    OSD3,              AMV3),
]:
    Sigs = {}
    for k in ['H0', 'H1', 'H2', 'H3a']:
        if ch == 'MVDR':
            Cm = (w_mvdr @ reg_d[k][2][idx3, :])[None, :]
            Sigs[k] = build_mv_cov(reg_d[k][1], Cm, T_cmp,
                                   np.array([np.sqrt(w_mvdr @ np.diag(osd ** 2) @ w_mvdr)]),
                                   np.array([float(np.dot(w_mvdr, av))]))
            m_ch = 1
        else:
            Sigs[k] = build_mv_cov(reg_d[k][1], reg_d[k][2][ch, :], T_cmp, osd, av)
            m_ch = len(ch)
    z0 = np.zeros(m_ch * T_cmp)
    a0, p0, v0, r0 = mc_auc_suite(z0, Sigs['H0'], z0, Sigs['H3a'], m_ch)
    a1, p1, v1, r1 = mc_auc_suite(z0, Sigs['H1'], z0, Sigs['H3a'], m_ch)
    a2, p2, v2, r2 = mc_auc_suite(z0, Sigs['H2'], z0, Sigs['H3a'], m_ch)
    if m_ch == 1:
        print(f"    {lbl:20s}: NP-AUC=({a0:.3f},{a1:.3f},{a2:.3f}) | Var-AUC=({v0:.3f},{v1:.3f},{v2:.3f}) | AR1-AUC=({r0:.3f},{r1:.3f},{r2:.3f})")
    else:
        print(f"    {lbl:20s}: NP-AUC=({a0:.3f},{a1:.3f},{a2:.3f}) | Power@5%=({p0:.2f},{p1:.2f},{p2:.2f})")

def eq_trend6(HW, Hb, rW, rB, K_mono=None):
    x = fsolve(rhs_6box, x0_6, args=(HW, Hb, KWE_C, K_mono), xtol=1e-13)
    eps = 1e-4
    xp = fsolve(rhs_6box, x, args=(HW + rW * eps, Hb + rB * eps, KWE_C, K_mono), xtol=1e-13)
    xm = fsolve(rhs_6box, x, args=(HW - rW * eps, Hb - rB * eps, KWE_C, K_mono), xtol=1e-13)
    return x, (obs_6box(xp) - obs_6box(xm)) / (2.0 * eps)

x_H1m, tr_H1m = eq_trend6(0.0, 0.15, 0.0, 0.5e-3, 27.0)
_, tr_H2 = eq_trend6(HW_H2, 0.0, 0.15e-3, 0.0, None)
_, tr_H3a = eq_trend6(0.0, Hb_H3a, 0.0, 0.5e-3, None)
Js_t = {'H0': reg_d['H0'][1], 'H1': jac_6box(x_H1m, 0.0, 0.15, KWE_C, 27.0), 'H2': reg_d['H2'][1], 'H3a': reg_d['H3a'][1]}
Cs_t = {'H0': reg_d['H0'][2][idx3, :], 'H1': C_6box(x_H1m)[idx3, :], 'H2': reg_d['H2'][2][idx3, :], 'H3a': reg_d['H3a'][2][idx3, :]}
Tr_t = {'H0': np.zeros(3), 'H1': tr_H1m[idx3], 'H2': tr_H2[idx3], 'H3a': tr_H3a[idx3]}

print("\n  4D. Joint [q_W, q_E, F_ovS] Demeaned-Trend + Fluctuation Horizon T_min (AUC & Power@5%):")
for T_yr in [15, 20, 30, 50, 65, 80]:
    Sigs = {k: build_mv_cov(Js_t[k], Cs_t[k], T_yr, OSD3, AMV3) for k in Js_t}
    tc = np.arange(T_yr) - 0.5 * (T_yr - 1)
    mus = {k: np.outer(tc, Tr_t[k]).ravel() for k in Js_t}
    a0, p0, _, _ = mc_auc_suite(mus['H0'], Sigs['H0'], mus['H3a'], Sigs['H3a'], 3)
    a1, p1, _, _ = mc_auc_suite(mus['H1'], Sigs['H1'], mus['H3a'], Sigs['H3a'], 3)
    a2, p2, _, _ = mc_auc_suite(mus['H2'], Sigs['H2'], mus['H3a'], Sigs['H3a'], 3)
    print(f"    T={T_yr:2d} yr: AUC(vs H0, H1, H2)=({a0:.3f}, {a1:.3f}, {a2:.3f}) | Power@5%=({p0:.2f}, {p1:.2f}, {p2:.2f})")

# ============================================================================
# PART 5: THEOREM 5 — RATE-INDUCED F_ovS^min BREAKDOWN & KNOWN-THRESHOLD
#         STORAGE-COMPENSATED FORCING MONITORING
# ============================================================================
print("\n[PART 5] THEOREM 5: RATE-INDUCED F_ovS^min BREAKDOWN & KNOWN-THRESHOLD FORCING MONITORING")

def dFovS_dT_eq(chi):
    eps = 1e-3
    xp = fsolve(rhs_5box, x0_5, args=(chi * eps, K_N_BI, K_S_BI, eps), xtol=1e-13)
    xm = fsolve(rhs_5box, x0_5, args=(-chi * eps, K_N_BI, K_S_BI, -eps), xtol=1e-13)
    return (FovS_5box(xp, eps) - FovS_5box(xm, -eps)) / (2.0 * eps)

CHI_STAR = brentq(dFovS_dT_eq, 0.0, 0.05, xtol=1e-8)

res_fov_eq = minimize_scalar(lambda qv: FovS_5box(solve_eq_given_q5(qv)[0], 0.0),
                             bounds=(7.0, 15.0), method='bounded', options={'xatol': 1e-10})
_, H_FOVS_EQ = solve_eq_given_q5(float(res_fov_eq.x))
F_FOVS_EQ = float(res_fov_eq.fun)

def step_collapses(H_sv, dT_PA):
    s = solve_ivp(lambda t, y: rhs_5box(y, H_sv, K_N_BI, K_S_BI, dT_PA), [0, 3000], x0_5,
                  method='Radau', rtol=1e-9, atol=1e-12, max_step=10.0)
    return q_5box(s.y[0, -1], s.y[2, -1], dT_PA) / SV < 1.0

lo, hi = 0.18, 0.22
for _ in range(26):
    m = 0.5 * (lo + hi)
    if step_collapses(m, 0.0): hi = m
    else: lo = m
H_STEP = 0.5 * (lo + hi)

lo, hi = 1.8, 2.5
for _ in range(26):
    m = 0.5 * (lo + hi)
    if step_collapses(0.0, m): hi = m
    else: lo = m
DT_STEP = 0.5 * (lo + hi)

def fw_ramp_lead(r_msv, H_max=0.35):
    r = r_msv * 1e-3
    sol = solve_ivp(lambda t, y: rhs_5box(y, min(r * t, H_max)), [0, 2500], x0_5,
                    method='Radau', rtol=1e-10, atol=1e-12, max_step=2.0, dense_output=True)
    ts = sol.t
    qs = q_5box(sol.y[0], sol.y[2]) / SV
    t_q0 = float(ts[np.argmax(qs < 0.0)])
    res_fm = minimize_scalar(lambda t: FovS_5box(sol.sol(t)), bounds=(10.0, t_q0),
                             method='bounded', options={'xatol': 1e-5})
    t_fmin = float(res_fm.x)
    def coll_hold(th):
        s = solve_ivp(lambda t, y: rhs_5box(y, min(r * th, H_max)), [th, th + 3000], sol.sol(th),
                      method='Radau', rtol=1e-9, atol=1e-12, max_step=15.0)
        return q_5box(s.y[0, -1], s.y[2, -1]) / SV < 1.0
    lo_t, hi_t = 0.0, t_q0
    for _ in range(28):
        mid_t = 0.5 * (lo_t + hi_t)
        if coll_hold(mid_t): hi_t = mid_t
        else: lo_t = mid_t
    return 0.5 * (lo_t + hi_t) - t_fmin

R_FOVS_STAR = brentq(fw_ramp_lead, 0.30, 0.60, xtol=1e-5)

f0_base = FovS_5box(x0_5, 0.0)
def cc_fmin_depth(r_T_dec):
    rT = r_T_dec / 10.0; rH = 0.03 * rT
    T_e = min(6000.0, 5.0 / rT + 500.0)
    s = solve_ivp(lambda t, y: rhs_5box(y, min(rH * t, 0.35), K_N_BI, K_S_BI, min(rT * t, 5.0)),
                  [0.0, T_e], x0_5, method='Radau', rtol=1e-9, atol=1e-12, max_step=max(1.0, 0.05 / rT))
    dTs = np.minimum(rT * s.t, 5.0)
    qs = q_5box(s.y[0], s.y[2], dTs) / SV
    i0 = np.argmax(qs < 0.0)
    fovs = np.array([FovS_5box(s.y[:, i], dTs[i]) for i in range(i0 + 1)])
    return float(np.min(fovs) - f0_base)

lo_r, hi_r = 0.010, 0.025
for _ in range(20):
    mid_r = 0.5 * (lo_r + hi_r)
    if cc_fmin_depth(mid_r) < -1e-7:
        lo_r = mid_r
    else:
        hi_r = mid_r
R_T_NOMIN_CC = 0.5 * (lo_r + hi_r)

print(f"  5A. Equilibrium F_ovS min: H_FovS_eq={H_FOVS_EQ:.5f} Sv (F_ovS={F_FOVS_EQ:.5f} Sv); "
      f"Model step thresholds: H_step={H_STEP:.5f} Sv, dT_step={DT_STEP:.4f} C")
print(f"  5B. Critical Clausius-Clapeyron ratio for F_ovS min existence: chi* = {CHI_STAR:.5f} Sv/C")
print(f"      Transient C-C (chi=0.03) F_ovS-min disappearance rate:     r_T^no-min = {R_T_NOMIN_CC:.4f} C/dec")
print(f"      EXACT Freshwater F_ovS-min Lead-Time Reversal Rate:        r_FovS* = {R_FOVS_STAR:.4f} mSv/yr")

print("  5B-ii. Stabilization commitment t_comm(hold) vs Active-reversal rescue t_comm(H->0):")
for r_msv in [0.3, 1.0, 5.0]:
    r = r_msv * 1e-3
    sol_r = solve_ivp(lambda t, y: rhs_5box(y, min(r * t, 0.35)), [0.0, 2000.0], x0_5,
                      method='Radau', rtol=1e-10, atol=1e-12, max_step=2.0, dense_output=True)
    ts_r = sol_r.t
    qs_r = q_5box(sol_r.y[0], sol_r.y[2]) / SV
    i0_r = np.argmax(qs_r < 0.0)
    t_q0_r = float(ts_r[i0_r])
    t_fm_r = float(minimize_scalar(lambda t: FovS_5box(sol_r.sol(t)), bounds=(10.0, t_q0_r),
                                   method='bounded', options={'xatol': 1e-5}).x)
    def coll_rev(th):
        s = solve_ivp(lambda t, y: rhs_5box(y, 0.0), [th, th + 3000.0], sol_r.sol(th),
                      method='Radau', rtol=1e-9, atol=1e-12, max_step=15.0)
        return q_5box(s.y[0, -1], s.y[2, -1]) / SV < 1.0
    lo_t, hi_t = 0.0, t_q0_r
    for _ in range(28):
        mid_t = 0.5 * (lo_t + hi_t)
        if coll_rev(mid_t): hi_t = mid_t
        else: lo_t = mid_t
    t_rev = 0.5 * (lo_t + hi_t)
    print(f"      r_H={r_msv:4.1f} mSv/yr: t_q0={t_q0_r:6.1f}yr, t_Fmin={t_fm_r:5.1f}yr, "
          f"t_comm(H->0)={t_rev:5.1f}yr -> active-reversal rescue lead = {t_rev-t_fm_r:+6.1f} yr")

# 5C. F_ovS^min (threshold-free) vs Known-Threshold Storage-Compensated Forcing Monitoring B_step(t)
print("\n  5C. F_ovS^min (threshold-free) vs Known-Threshold Forcing Monitoring B_step(t) (alarm=0.80):")
print("      [Note: t_ramp80 = 0.80/(rH/H_step + rT/dT_step); exact-derivative t_B80 == ceil(t_ramp80)]")
print(f"      {'Pathway':>26} {'t_comm':>7} {'t_Fmin':>7} {'lead_F':>8} {'t_r80':>6} {'t_B80':>6} {'lead_B':>7} {'t_B10y':>7} {'lead_10y':>9} {'B@comm':>7} {'lead10(+30%)':>13}")

pathways = [
    ("FW r=0.3 mSv/yr (quasi-eq)", 0.3e-3, 0.35,  0.0,   0.0),
    ("FW r=0.5 mSv/yr",            0.5e-3, 0.35,  0.0,   0.0),
    ("FW r=1.0 mSv/yr",            1.0e-3, 0.35,  0.0,   0.0),
    ("FW r=2.0 mSv/yr",            2.0e-3, 0.35,  0.0,   0.0),
    ("FW r=5.0 mSv/yr",            5.0e-3, 0.35,  0.0,   0.0),
    ("FW R-tip r=2.0 Hm=0.215",    2.0e-3, 0.215, 0.0,   0.0),
    ("Thermal rT=0.10 C/dec",      0.0,    0.0,   0.010, 5.0),
    ("Thermal rT=0.30 C/dec",      0.0,    0.0,   0.030, 5.0),
    ("Comb C-C chi=0.03 rT=0.10",  0.3e-3, 0.35,  0.010, 5.0),
    ("Comb C-C chi=0.03 rT=0.30",  0.9e-3, 0.35,  0.030, 5.0),
]

W_sm = 10
tt_w = np.arange(W_sm) - 0.5 * (W_sm - 1)
den_w = np.sum(tt_w ** 2)
n_late_30 = 0

for label, rH, Hmax, rT, dTmax in pathways:
    ts = np.arange(0.0, 1500.0, 1.0)
    sol = solve_ivp(lambda t, y: rhs_5box(y, min(rH * t, Hmax), K_N_BI, K_S_BI, min(rT * t, dTmax)),
                    [0.0, ts[-1]], x0_5, t_eval=ts, method='Radau', rtol=1e-9, atol=1e-12)
    S_N, S_T, S_S, S_IP = sol.y
    H_tr = np.minimum(rH * ts, Hmax)
    dT_tr = np.minimum(rT * ts, dTmax)
    q = q_5box(S_N, S_S, dT_tr)
    fovs = np.array([FovS_5box(sol.y[:, i], dT_tr[i]) for i in range(len(ts))])
    i0 = np.argmax(q < 0.0)
    t_q0 = ts[i0]
    mask = ts <= t_q0
    i_fm = np.argmin(fovs[mask])
    t_fmin = ts[mask][i_fm] if i_fm > 0 else np.nan

    # Exact inverse conservation recovery (verifying B_ex == B_true identically up to 1-yr gradient error)
    dSN_ex = np.gradient(S_N, ts) / YRS
    dST_ex = np.gradient(S_T, ts) / YRS
    F_ex = (q * (GAMMA * S_S + (1.0 - GAMMA) * S_IP - S_N) + K_S_BI * (S_S - S_T) - (V_N * dSN_ex + V_T * dST_ex)) / S_0
    H_ex = (F_ex - (F_N0 + F_T0)) / ((A_N + A_T) * SV)
    dT_ex = (T_S - T_0) + (BETA_S / ALPHA_T) * (S_N - S_S) - (DENOM_T / (LAM * ALPHA_T)) * q
    B_ex = H_ex / H_STEP + dT_ex / DT_STEP
    B_true = H_tr / H_STEP + dT_tr / DT_STEP
    assert np.max(np.abs(B_ex[2:i0 - 2] - B_true[2:i0 - 2])) < 1e-2, "Exact inverse recovery error too large!"
    t_r80 = 0.80 / (rH / H_STEP + rT / DT_STEP)
    t_b80 = ts[mask][np.argmax(B_ex[mask] >= 0.80)]
    assert abs(t_b80 - np.ceil(t_r80)) <= 1.0, "Exact-derivative alarm must match known-threshold ramp 80% crossing!"

    # Causal 10-year smoothed Argo filter (zero lookahead)
    B_sm = np.full(len(ts), -1.0)
    for k in range(W_sm, len(ts)):
        slN = np.dot(tt_w, S_N[k - W_sm + 1:k + 1]) / den_w / YRS
        slT = np.dot(tt_w, S_T[k - W_sm + 1:k + 1]) / den_w / YRS
        qm = np.mean(q[k - W_sm + 1:k + 1])
        SNm = np.mean(S_N[k - W_sm + 1:k + 1]); STm = np.mean(S_T[k - W_sm + 1:k + 1])
        SSm = np.mean(S_S[k - W_sm + 1:k + 1]); SIPm = np.mean(S_IP[k - W_sm + 1:k + 1])
        F_sm = (qm * (GAMMA * SSm + (1.0 - GAMMA) * SIPm - SNm) + K_S_BI * (SSm - STm) - (V_N * slN + V_T * slT)) / S_0
        H_sm = (F_sm - (F_N0 + F_T0)) / ((A_N + A_T) * SV)
        dT_sm = (T_S - T_0) + (BETA_S / ALPHA_T) * (SNm - SSm) - (DENOM_T / (LAM * ALPHA_T)) * qm
        B_sm[k] = H_sm / H_STEP + dT_sm / DT_STEP
    t_b10 = ts[mask][np.argmax(B_sm[mask] >= 0.80)]
    # Sensitivity when assumed model thresholds overestimate true thresholds by +30% (alarm at B_sm >= 0.80*1.30 = 1.04)
    hit_30 = np.any(B_sm[mask] >= 1.04)
    t_b10_30 = ts[mask][np.argmax(B_sm[mask] >= 1.04)] if hit_30 else np.nan

    # Stabilization commitment t_comm(hold)
    def coll_hold_p(th):
        s = solve_ivp(lambda t, y: rhs_5box(y, min(rH * min(t, th), Hmax), K_N_BI, K_S_BI, min(rT * min(t, th), dTmax)),
                      [0.0, th + 3000.0], x0_5, method='Radau', rtol=1e-8, atol=1e-11, max_step=10.0)
        return q_5box(s.y[0, -1], s.y[2, -1], min(rT * th, dTmax)) / SV < 1.0
    lo_t, hi_t = 0.0, t_q0
    for _ in range(24):
        mid_t = 0.5 * (lo_t + hi_t)
        if coll_hold_p(mid_t): hi_t = mid_t
        else: lo_t = mid_t
    t_ch = 0.5 * (lo_t + hi_t)
    B_comm = min(rH * t_ch, Hmax) / H_STEP + min(rT * t_ch, dTmax) / DT_STEP
    assert B_comm > 1.0, "Linear step-threshold simplex must bound commitment conservatively!"
    assert t_ch - t_b10 > 0.0, f"Known-threshold causal 10-yr monitor must retain positive margin on {label}!"
    l30_str = f"{t_ch - t_b10_30:+13.1f}" if not np.isnan(t_b10_30) else "    NO-ALARM*"
    if np.isnan(t_b10_30) or (t_ch - t_b10_30) < 0.0:
        n_late_30 += 1
    fm_s = f"{t_fmin:7.1f}" if not np.isnan(t_fmin) else "   NONE"
    lf_s = f"{t_ch - t_fmin:+8.1f}" if not np.isnan(t_fmin) else "    NONE"
    print(f"      {label:>26s} {t_ch:7.1f} {fm_s} {lf_s} {t_r80:6.1f} {t_b80:6.1f} {t_ch - t_b80:+7.1f} "
          f"{t_b10:7.1f} {t_ch - t_b10:+9.1f} {B_comm:7.4f} {l30_str}")
print(f"      [Threshold-overestimation fragility: +30% threshold bias turns alarm LATE or missed on {n_late_30}/10 pathways]")

# 5D. Leading-order Argo salinity storage-tendency & RAPID noise propagation on causal smoothed B_step(t)
print("\n  5D. Argo + RAPID Noise Propagation on Causal Smoothed B_step(t):")
c_qT = DENOM_T / (LAM * ALPHA_T) * SV
for W_n in [10, 15, 20]:
    fac = np.sqrt(12.0 / (W_n * (W_n ** 2 - 1.0)))
    sd_dT = c_qT * (0.9 / np.sqrt(W_n))
    vals = []
    for s_psu in [0.002, 0.005, 0.010]:
        sd_F = np.sqrt(V_N ** 2 + V_T ** 2) / (S_0 * YRS * SV) * fac * (s_psu * 1e-3)
        sd_H = sd_F / (A_N + A_T)
        sd_B = np.sqrt((sd_H / H_STEP) ** 2 + (sd_dT / DT_STEP) ** 2)
        vals.append(f"sig_S={s_psu:.3f}psu->SD(B)={sd_B:.3f}")
    print(f"      W={W_n:2d} yr: " + " | ".join(vals))

elapsed = time.perf_counter() - t_start_all
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s.")
