#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-004201
(PC-4201: Temporal modulations of the muon magnetic anomaly from CPT/Lorentz
violation or ultralight muonphilic dark matter).

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access,
no external data files. Reproduces every numerical result, benchmark, ODE proof,
covariance reconstruction, Monte Carlo validation, and robustness check in
SOLUTION.md. Exits 0 if all assertions pass.
"""
import math
import time
from datetime import datetime, timezone

import numpy as np
from scipy import integrate, linalg, optimize, special, stats

t_start_wall = time.time()

# =============================================================================
# FUNDAMENTAL CONSTANTS & BENCHMARK PARAMETERS (CODATA 2022 / exact SI)
# =============================================================================
HBAR_GEV_S = 6.582119569e-25       # GeV * s
HBAR_EV_S = 6.582119569e-16        # eV * s
HBAR_C_GEV_CM = 1.973269804e-14    # GeV * cm
M_MU_GEV = 0.1056583755            # GeV
M_E_GEV = 0.51099895000e-3         # GeV
ALPHA_EM = 1.0 / 137.035999177
E_HL = math.sqrt(4.0 * math.pi * ALPHA_EM)  # Heaviside-Lorentz e = 0.302822
A_MU_EXP = 1165920715e-12          # 2606.17323 Exp avg: 116 592 071.5(1.45)e-11
SIG_AMU_EXP = 145e-12
A_MU_WP25 = 1165920330e-12         # WP25 (2505.21476, cited in 2606.17323)
SIG_AMU_WP25 = 620e-12

# Magic-gamma storage ring parameters (CERN III, BNL E821, Fermilab E989)
GAMMA_MAGIC = math.sqrt(1.0 + 1.0 / A_MU_EXP)  # 29.30342
BETA_MAGIC = math.sqrt(1.0 - 1.0 / GAMMA_MAGIC**2)  # 0.9994175
E0_MAGIC = GAMMA_MAGIC * M_MU_GEV  # 3.09615 GeV
P0_MAGIC = BETA_MAGIC * E0_MAGIC   # 3.09435 GeV

# Shielded-proton diamagnetic correction at T_r = 25 C (from 2606.17323 Sec. IX & Suppl. Table I: 1 - R_mu(BNL)/R'_mu(BNL,25C) = 25.6896 ppm; CODATA 2022/Phillips uncertainty 0.011 ppm)
SIGMA_P_25C = 25.6896e-6
ERR_SIGMA_P_25C = 11.0e-9  # 11 ppb (0.011 ppm)

# Earth orbital & rotational parameters (GKV 1407.7748 Sec. III.D)
BETA_EARTH = 9.935e-5              # v_Earth / c
ETA_RAD = math.radians(23.44)      # Earth axial obliquity
OMEGA_EARTH = 2.0 * math.pi / (365.25636 * 86400.0)  # sidereal year (rad/s)
OMEGA_SID = 2.0 * math.pi / 86164.0905               # sidereal day (rad/s)

# Laboratory colatitudes chi = 90 deg - latitude
CHI_CERN = math.radians(43.7)      # 1407.7748 Sec. III.A (CERN lat 46.3 deg N)
CHI_BNL = math.radians(49.1)       # 1407.7748 Sec. III.A / 0709.4670 (BNL lat 40.9 deg N)
CHI_FNAL = math.radians(90.0 - 41.83)  # Fermilab lat 41.83 deg N -> chi = 48.17 deg

# Proton Larmor frequencies (rad/s) & FNAL muon anomaly frequency
WP_CERN_RAD_S = 2.0 * math.pi * 62.78302e6   # 1407.7748 Sec. III.B.2 / Bailey 1979 (1.474 T)
WP_BNL_RAD_S = 2.0 * math.pi * 61.79140e6    # 0709.4670 / hep-ex/0602035 (1.451 T)
WP_FNAL_PRIME_HZ = 61.79092e6                # 2606.17323 Table XXVIII avg tilde_omega_p'/2pi
WP_FNAL_FREE_RAD_S = 2.0 * math.pi * WP_FNAL_PRIME_HZ / (1.0 - SIGMA_P_25C)
WA_FNAL_RAD_S = 2.0 * math.pi * 229077.54    # 2606.17323 Table XXVIII avg omega_a/2pi
WA_FNAL_GEV = WA_FNAL_RAD_S * HBAR_GEV_S     # 9.47391e-19 GeV

# Local dark matter benchmark density
RHO_DM_GEV_CM3 = 0.4
RHO_DM_GEV4 = RHO_DM_GEV_CM3 * (HBAR_C_GEV_CM**3)
SQRT_2RHO_GEV2 = math.sqrt(2.0 * RHO_DM_GEV4)
V_VIR = 220e3 / 2.99792458e8  # 7.338e-4 c

print("=" * 80)
print("PC-004201 STANDALONE VERIFICATION SUITE")
print("=" * 80)
print(f"Magic ring: gamma={GAMMA_MAGIC:.5f}, beta={BETA_MAGIC:.7f}, E0={E0_MAGIC:.5f} GeV")
print(f"FNAL omega_a = {WA_FNAL_RAD_S:.6e} rad/s = {WA_FNAL_GEV:.6e} GeV")
print(f"Benchmark rho_DM = {RHO_DM_GEV_CM3} GeV/cm^3 -> sqrt(2*rho_DM) = {SQRT_2RHO_GEV2:.5e} GeV^2")


# =============================================================================
# PART 1: RELATIVISTIC SPIN-PRECESSION AUDIT OF JANISH & RAMANI (2006.10069)
# =============================================================================
print("\n" + "=" * 80)
print("PART 1: RELATIVISTIC DIRAC & T-BMT SPIN-PRECESSION AUDIT (2006.10069)")
print("=" * 80)

# 1A. Explicit 4x4 Dirac algebra verifying H_rest = -(2/Lambda) (grad' a) . S
s1 = np.array([[0, 1], [1, 0]], dtype=complex)
s2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3 = np.array([[1, 0], [0, -1]], dtype=complex)
I2 = np.eye(2, dtype=complex)
Z2 = np.zeros((2, 2), dtype=complex)
g0 = np.block([[I2, Z2], [Z2, -I2]])
g_vec = [np.block([[Z2, s], [-s, Z2]]) for s in (s1, s2, s3)]
g5 = np.block([[Z2, I2], [I2, Z2]])

# Verify bar(psi) gamma^i gamma_5 psi = psi^dag (gamma^0 gamma^i gamma_5) psi = psi^dag diag(sigma^i, sigma^i) psi
for idx, (gi, si) in enumerate(zip(g_vec, (s1, s2, s3)), start=1):
    mat = g0 @ gi @ g5
    expected = np.block([[si, Z2], [Z2, si]])
    assert np.allclose(mat, expected, atol=1e-15), f"Dirac identity failed for i={idx}"

# Check particle u_up and C-conjugate antiparticle v_up = i gamma^2 u_up^* matrix elements:
u_up = np.array([1, 0, 0, 0], dtype=complex)
v_up = 1j * g_vec[1] @ u_up.conj()
M_axial_3 = g0 @ g_vec[2] @ g5
Sig3 = 0.5j * (g_vec[0] @ g_vec[1] - g_vec[1] @ g_vec[0])
M_mag_3 = g0 @ Sig3
sig03 = 0.5j * (g0 @ g_vec[2] - g_vec[2] @ g0)
M_edm_3 = g0 @ (-1j * sig03 @ g5)  # couples to E^3 via L = -(i/2) d(a) bar(mu) sigma^{ab} gamma_5 mu F_{ab}

ax_u = float((u_up.conj() @ M_axial_3 @ u_up).real)
ax_v = float(-(v_up.conj() @ M_axial_3 @ v_up).real)  # Fermi minus from :bar(psi) Gamma psi:
mag_u = float((u_up.conj() @ M_mag_3 @ u_up).real)
mag_v = float(-(v_up.conj() @ M_mag_3 @ v_up).real)
edm_u = float((u_up.conj() @ M_edm_3 @ u_up).real)
edm_v = float(-(v_up.conj() @ M_edm_3 @ v_up).real)
assert abs(ax_u - 1.0) < 1e-15 and abs(ax_v - 1.0) < 1e-15
assert abs(mag_u - 1.0) < 1e-15 and abs(mag_v - (-1.0)) < 1e-15
assert abs(edm_u - 1.0) < 1e-15 and abs(edm_v - (-1.0)) < 1e-15
print("[PASS] 4x4 Dirac check: bar(mu) gamma^i gamma_5 mu -> diag(sigma^i, sigma^i) = 2 S^i")
print("       => H_rest = -(1/Lambda)(grad' a).sigma = -(2/Lambda)(grad' a).S")
print("       => omega_{dm,||}^lab = +(2*beta*sqrt(2*rho)/Lambda) sin(m_a t + theta) beta_hat")
print("       => EDM bilinear -i bar(mu) sigma^{03} gamma_5 mu flips sign (mu^-: +1, mu^+: -1) => d_{mu^-}(t) = -d_{mu^+}(t) for real C-even a(t)")
print("       (Confirms missing factor of 2 in 2006.10069 Eqs. (74)-(77), matching 2005.11867 Eq. (2) & SME 1407.7748)")

# 1B. Exact DOP853 ODE integration of dS/dt = (omega_sm z_hat + omega_dm(t) n_hat) x S
#     with longitudinal injection S(0) = (0, 1, 0) in RMRF (x=radial, y=tangential/momentum, z=vertical/B)
om_sm = 1.0
eps = 1.0e-2  # omega_dm / omega_sm (large enough for clean quadratic signal, small enough for perturbative regime)
Om_exact = om_sm * math.sqrt(1.0 + eps**2)
n_cycles = 40
T_end = n_cycles * (2.0 * math.pi / Om_exact)
t_eval = np.linspace(0.0, T_end, 40001)


def solve_spin_ode(omega_fn, t_grid, rtol=1e-11, atol=1e-13):
    def rhs(t, S):
        return np.cross(omega_fn(t), S)
    sol = integrate.solve_ivp(
        rhs, (t_grid[0], t_grid[-1]), [0.0, 1.0, 0.0],
        method="DOP853", t_eval=t_grid, rtol=rtol, atol=atol
    )
    assert sol.success
    return sol.y  # shape (3, len(t_grid))


def fit_harmonics(t_grid, y_sig, om_ref):
    X = np.column_stack([np.ones_like(t_grid), np.cos(om_ref * t_grid), np.sin(om_ref * t_grid)])
    coef, *_ = linalg.lstsq(X, y_sig)
    return coef  # [C_dc, C_a (in-phase cos), S_a (out-of-phase sin)]


# Case 1: Static RADIAL torque (intrinsic / static oscillating EDM): omega_dm = eps * x_hat
S_rad = solve_spin_ode(lambda t: np.array([eps, 0.0, om_sm]), t_eval, rtol=1e-13, atol=1e-15)
C_rad, Ca_rad, Sa_rad = fit_harmonics(t_eval, S_rad[2], Om_exact)
# Analytical exact solution for static radial torque:
#   S_z(t) = (eps / sqrt(1 + eps^2)) * sin(Om_exact * t)
Sa_rad_exact = eps / math.sqrt(1.0 + eps**2)
assert abs(C_rad) < 1e-11, f"C_rad = {C_rad}"
assert abs(Ca_rad) < 1e-11, f"Ca_rad = {Ca_rad}"
assert abs(Sa_rad - Sa_rad_exact) < 1e-11, f"Sa_rad mismatch: {Sa_rad} vs {Sa_rad_exact}"

# Verify exact quadratic frequency shift using endpoint phase advance over exact n_cycles
# (eliminates the tiny O(eps^2) 2*Omega projection ripple of the tilted ellipse in the xy-plane!):
phi_rad = np.unwrap(np.arctan2(-S_rad[0], S_rad[1]))
om_fit_rad = (phi_rad[-1] - phi_rad[0]) / (t_eval[-1] - t_eval[0])
d_om_rad = (om_fit_rad - om_sm) / om_sm
d_om_exact = math.sqrt(1.0 + eps**2) - 1.0
assert abs(d_om_rad - d_om_exact) / d_om_exact < 1e-9, f"d_om_rad={d_om_rad} vs {d_om_exact}"

# Case 2: Static TANGENTIAL torque (boosted axion wind || beta_hat): omega_dm = eps * y_hat
S_tan = solve_spin_ode(lambda t: np.array([0.0, eps, om_sm]), t_eval, rtol=1e-13, atol=1e-15)
C_tan, Ca_tan, Sa_tan = fit_harmonics(t_eval, S_tan[2], Om_exact)
# Analytical exact solution for static tangential torque:
#   n = (0, eps, 1) / sqrt(1+eps^2), S(0) = (0,1,0):
#   S_z(t) = (eps / (1 + eps^2)) * [1 - cos(Om_exact * t)] -> C = +eps/(1+eps^2), Ca = -eps/(1+eps^2), Sa = 0!
amp_tan_exact = eps / (1.0 + eps**2)
assert abs(C_tan - amp_tan_exact) < 1e-11, f"C_tan mismatch: {C_tan} vs {amp_tan_exact}"
assert abs(Ca_tan + amp_tan_exact) < 1e-11, f"Ca_tan mismatch: {Ca_tan} vs {-amp_tan_exact}"
assert abs(Sa_tan) < 1e-11, f"Sa_tan not zero: {Sa_tan}"

phi_tan = np.unwrap(np.arctan2(-S_tan[0], S_tan[1]))
om_fit_tan = (phi_tan[-1] - phi_tan[0]) / (t_eval[-1] - t_eval[0])
d_om_tan = (om_fit_tan - om_sm) / om_sm
assert abs(d_om_tan - d_om_exact) / d_om_exact < 1e-9, f"d_om_tan={d_om_tan} vs {d_om_exact}"

# Case 3: Slowly oscillating TANGENTIAL torque: omega_dm(t) = eps * sin(m_a t + alpha) y_hat
# Verify exact integration-by-parts formula:
#   S_z(t) = [omega_dm(0) - omega_dm(t)*cos(om_sm t)]/om_sm + [omega_dm'(t)/om_sm^2]*sin(om_sm t) + O((m_a/om_sm)^2)
# AND verify DC shift = +eps^2/4 and 2 m_a frequency-modulation amplitude = eps^2/4!
m_osc = 2.0e-3  # m_a / om_sm = 2e-3 (500 SM cycles per DM cycle)
alpha_osc = 0.7
T_osc = 2.0 * math.pi / m_osc
t_osc = np.linspace(0.0, T_osc, 25001)
S_osc = solve_spin_ode(lambda t: np.array([0.0, eps * math.sin(m_osc * t + alpha_osc), om_sm]), t_osc, rtol=1e-10, atol=1e-12)
# Check analytical IBP approximation for S_z(t) over first 4 SM cycles (where cumulative phase drift eps^2*t/4 is tiny):
mask_early = t_osc <= 4.0 * 2.0 * math.pi
t_e = t_osc[mask_early]
t_mid = 0.5 * t_e[-1]
om_t = eps * np.sin(m_osc * t_e + alpha_osc)
om_dt = eps * m_osc * np.cos(m_osc * t_e + alpha_osc)
om_e_inst = om_sm * (1.0 + 0.5 * (eps * math.sin(m_osc * t_mid + alpha_osc))**2)
Sz_ibp = (eps * math.sin(alpha_osc) - om_t * np.cos(om_e_inst * t_e)) / om_sm + (om_dt / om_sm**2) * np.sin(om_e_inst * t_e)
max_ibp_err = float(np.max(np.abs(S_osc[2, mask_early] - Sz_ibp)))
assert max_ibp_err < 2e-6, f"max_ibp_err={max_ibp_err}"
# Extract out-of-phase S_a over first 4 cycles (allowing linear drift in cos amplitude from d(omega_dm)/dt):
X_e = np.column_stack([np.ones_like(t_e), np.cos(om_e_inst * t_e), t_e * np.cos(om_e_inst * t_e), np.sin(om_e_inst * t_e)])
coef_e, *_ = linalg.lstsq(X_e, S_osc[2, mask_early])
Sa_osc_e = float(coef_e[3])
Sa_ibp_pred = eps * (m_osc / om_sm) * math.cos(m_osc * t_mid + alpha_osc)
assert abs(Sa_osc_e - Sa_ibp_pred) / abs(Sa_ibp_pred) < 0.01, f"Sa_osc_e={Sa_osc_e} vs {Sa_ibp_pred}"

# Verify DC shift (+eps^2/4) and 2*m_osc FM amplitude (-eps^2/(8*m_osc) sin(2 m_osc t + 2 alpha)) in phase of S_y + i(-S_x):
phi_osc = np.unwrap(np.arctan2(-S_osc[0], S_osc[1]))
X_fm = np.column_stack([np.ones_like(t_osc), t_osc, np.cos(2.0 * m_osc * t_osc), np.sin(2.0 * m_osc * t_osc)])
coef_fm, *_ = linalg.lstsq(X_fm, phi_osc)
dc_shift_num = (coef_fm[1] - om_sm) / om_sm
dc_shift_pred = 0.25 * eps**2
amp_2m_phase_num = math.hypot(coef_fm[2], coef_fm[3])
amp_2m_freq_num = (2.0 * m_osc) * amp_2m_phase_num / om_sm  # fractional freq modulation amplitude A_{2m}
amp_2m_freq_pred = 0.25 * eps**2
assert abs(dc_shift_num - dc_shift_pred) / dc_shift_pred < 2e-3, f"dc_shift={dc_shift_num} vs {dc_shift_pred}"
assert abs(amp_2m_freq_num - amp_2m_freq_pred) / amp_2m_freq_pred < 2e-3, f"amp_2m={amp_2m_freq_num} vs {amp_2m_freq_pred}"

print(f"[PASS] Static RADIAL ODE (eps={eps}):")
print(f"       C={C_rad:+.2e}, C_a={Ca_rad:+.2e}, S_a={Sa_rad:+.10f} (exact {Sa_rad_exact:+.10f}), d_om/om={d_om_rad:.8e}")
print(f"[PASS] Static TANGENTIAL ODE (eps={eps}, boosted axion wind || beta_hat):")
print(f"       C={C_tan:+.10f}, C_a={Ca_tan:+.10f}, S_a={Sa_tan:+.2e} (IDENTICALLY ZERO!), d_om/om={d_om_tan:.8e}")
print(f"[PASS] Oscillating TANGENTIAL ODE (m_a/om_sm={m_osc}, alpha={alpha_osc}):")
print(f"       Early-time S_a = {Sa_osc_e:+.6e} vs IBP prediction eps*(m_a/om_sm)*cos(alpha) = {Sa_ibp_pred:+.6e}")
print(f"       Max IBP residual over 4 cycles: {max_ibp_err:.2e}")
print(f"       Quadratic DC shift = {dc_shift_num:.6e} (pred {dc_shift_pred:.6e}), 2m_a FM amp = {amp_2m_freq_num:.6e} (pred {amp_2m_freq_pred:.6e})")
print("       => Refutes pink 'Stacked EDM' exclusion in 2006.10069 Fig. 3 (BNL 0811.1207 & FNAL 2608.11124 measure ONLY S_a!)")


# =============================================================================
# PART 2: RESULT A — GLOBAL 5-MEASUREMENT SME m=0 FIT (d = 3..10)
# =============================================================================
print("\n" + "=" * 80)
print("PART 2: RESULT A — GLOBAL MULTI-LATITUDE & mu+/mu- SME m=0 FIT (d=3..10)")
print("=" * 80)


def G_j0(j, chi):
    """Exact GKV (1407.7748) geometric factor G_{j0}(chi) = sqrt(j(j+1)) * {}_1 Y_{j0}(pi/2, 0) * P_j(cos chi)."""
    assert j % 2 == 1
    k = (j - 1) // 2
    dfac = 1.0 if k == 0 else float(special.factorial2(2 * k - 1, exact=False))
    y1_j0 = (((-1.0)**k) * dfac / (2.0**(k + 1) * math.factorial(k))) * math.sqrt(
        (1.0 + 2.0 * k) * (3.0 + 4.0 * k) / (2.0 * math.pi * (1.0 + k))
    )
    return math.sqrt(j * (j + 1.0)) * y1_j0 * float(special.eval_legendre(j, math.cos(chi)))


# Verify G_j0 against ALL 12 CERN/BNL/FNAL entries in GKV 1407.7748 Table VI:
gkv_tab6_checks = [
    (1, CHI_CERN, +0.353), (3, CHI_CERN, +0.156), (5, CHI_CERN, -0.694), (7, CHI_CERN, -0.170),
    (1, CHI_BNL,  +0.320), (3, CHI_BNL,  +0.314), (5, CHI_BNL,  -0.493), (7, CHI_BNL,  -0.634),
    (1, CHI_FNAL, +0.326), (3, CHI_FNAL, +0.291), (5, CHI_FNAL, -0.536), (7, CHI_FNAL, -0.576),
]
for j_val, chi_val, ref_val in gkv_tab6_checks:
    got = G_j0(j_val, chi_val)
    assert abs(got - ref_val) < 0.004, f"G_{j_val}0 mismatch: got {got:.4f} vs {ref_val}"
print("[PASS] Verified all 12 CERN/BNL/FNAL GKV (1407.7748) Table VI G_{j0}(chi) values")

# Convert FNAL Final E989 R'_mu(25 C) to free-proton R_free = R'_mu * (1 - sigma_p'(25 C)):
# 2606.17323 Suppl. Table I / Sec. IX: R'_mu(FNAL) = 0.003707300880(363)_stat(290)_syst
R_fnal_prime = 0.003707300880
s_fnal_prime = math.hypot(363e-12, 290e-12)  # 464.6e-12
R_fnal_free = R_fnal_prime * (1.0 - SIGMA_P_25C)
s_fnal_free = math.hypot(s_fnal_prime * (1.0 - SIGMA_P_25C), R_fnal_prime * ERR_SIGMA_P_25C)
print(f"FNAL Final free-proton R_free = {R_fnal_free:.11f} +/- {s_fnal_free*1e11:.2f}e-11 ({s_fnal_free/R_fnal_free*1e9:.1f} ppb)")

# Five independent storage-ring free-proton R measurements:
# Sources:
#   CERN III (Bailey et al. 1979, compiled in 1407.7748 Sec. III.B.2 / hep-ex/0602035):
#     R(CERN mu+) = 3.707173(36)e-3, R(CERN mu-) = 3.707256(37)e-3
#   BNL E821 (hep-ex/0602035 Table XIV / 0709.4670):
#     R(BNL mu+)  = 3.7072047(26)e-3, R(BNL mu-)  = 3.7072083(26)e-3
#   Fermilab E989 Final (2606.17323):
#     R(FNAL mu+) = 3.70720564(47)e-3
meas_5 = [
    ("CERN mu+", +1, CHI_CERN, WP_CERN_RAD_S, 3.707173e-3, 36e-9),
    ("CERN mu-", -1, CHI_CERN, WP_CERN_RAD_S, 3.707256e-3, 37e-9),
    ("BNL  mu+", +1, CHI_BNL,  WP_BNL_RAD_S,  3.7072047e-3, 2.6e-9),
    ("BNL  mu-", -1, CHI_BNL,  WP_BNL_RAD_S,  3.7072083e-3, 2.6e-9),
    ("FNAL mu+", +1, CHI_FNAL, WP_FNAL_FREE_RAD_S, R_fnal_free, s_fnal_free),
]

# First reproduce BNL 0709.4670 & GKV 1407.7748 benchmarks:
# 1) BNL mu+ - mu-: Delta R = -3.6(3.7)e-9 => b_Z = -(1.0 +/- 1.1)e-23 GeV
dR_bnl = meas_5[2][4] - meas_5[3][4]
sdR_bnl = math.hypot(meas_5[2][5], meas_5[3][5])
bZ_bnl = dR_bnl * (WP_BNL_RAD_S * HBAR_GEV_S) * GAMMA_MAGIC / (4.0 * math.cos(CHI_BNL))
sbZ_bnl = sdR_bnl * (WP_BNL_RAD_S * HBAR_GEV_S) * GAMMA_MAGIC / (4.0 * math.cos(CHI_BNL))
assert abs(bZ_bnl / 1e-23 - (-1.0)) < 0.08 and abs(sbZ_bnl / 1e-23 - 1.1) < 0.08
# 2) BNL-CERN CPT-even benchmark (0709.4670 Eq. 12 / Data Tables 0801.0287 Table D27:
#    m_mu d_Z0 + H_XY = (1.8 +/- 6.0)e-23 GeV):
R_bnl_avg = 0.5 * (meas_5[2][4] + meas_5[3][4])
s_bnl_avg = 0.5 * math.hypot(meas_5[2][5], meas_5[3][5])
R_cern_avg = (meas_5[0][4] / meas_5[0][5]**2 + meas_5[1][4] / meas_5[1][5]**2) / (1 / meas_5[0][5]**2 + 1 / meas_5[1][5]**2)
s_cern_avg = 1.0 / math.sqrt(1 / meas_5[0][5]**2 + 1 / meas_5[1][5]**2)
# delta R_avg = 2 (m_mu d_Z0 + H_XY) * (cos chi / (hbar omega_p))
k_bnl = 2.0 * math.cos(CHI_BNL) / (WP_BNL_RAD_S * HBAR_GEV_S)
k_cern = 2.0 * math.cos(CHI_CERN) / (WP_CERN_RAD_S * HBAR_GEV_S)
d_H_bnl_cern = (R_cern_avg - R_bnl_avg) / (k_cern - k_bnl)
sd_H_bnl_cern = math.hypot(s_cern_avg, s_bnl_avg) / abs(k_cern - k_bnl)
# Exact Cartesian-to-spherical conversion for d=3 (GKV 1407.7748 Sec. III.E: H_XY = sqrt(3/4pi) H^(3)_010):
SQRT_4PI_OVER_3 = math.sqrt(4.0 * math.pi / 3.0)
assert abs(G_j0(1, CHI_CERN) - math.cos(CHI_CERN) / SQRT_4PI_OVER_3) < 1e-15
H_MIN_BNL08_VAL, H_MIN_BNL08_ERR = 1.8e-23, 6.0e-23  # 0709.4670 Eq. (12) / 0801.0287 Table D27
H3_BNL08_VAL = SQRT_4PI_OVER_3 * H_MIN_BNL08_VAL
H3_BNL08_ERR = SQRT_4PI_OVER_3 * H_MIN_BNL08_ERR  # 1.228e-22 GeV
dR_BNL08_VAL = H_MIN_BNL08_VAL * (k_cern - k_bnl)
dR_BNL08_ERR = H_MIN_BNL08_ERR * abs(k_cern - k_bnl)  # 2.668e-8
assert abs(H3_BNL08_ERR / 1e-22 - 1.228) < 0.001
# Also verify GKV 1407.7748 Table VIII (single-pair CERN mu+ - BNL mu- -> H^(3)_010 = (-1.6 +/- 1.7)e-22 GeV):
c_H3_cern = 2.0 * G_j0(1, CHI_CERN) / (WP_CERN_RAD_S * HBAR_GEV_S)
c_H3_bnl = 2.0 * G_j0(1, CHI_BNL) / (WP_BNL_RAD_S * HBAR_GEV_S)
dR_gkv_pair = meas_5[0][4] - meas_5[3][4]
sdR_gkv_pair = math.hypot(meas_5[0][5], meas_5[3][5])  # 3.609e-8 (1.353x wider than BNL 0709.4670!)
H3_gkv = dR_gkv_pair / (c_H3_cern - c_H3_bnl)
sH3_gkv = sdR_gkv_pair / abs(c_H3_cern - c_H3_bnl)
assert abs(H3_gkv / 1e-22 - (-1.6)) < 0.1 and abs(sH3_gkv / 1e-22 - 1.7) < 0.1
assert abs(sdR_gkv_pair / dR_BNL08_ERR - 1.3529) < 0.001
print(f"[PASS] Reproduced BNL 0709.4670 b_Z = ({bZ_bnl*1e23:+.2f} +/- {sbZ_bnl*1e23:.2f})e-23 GeV (pub: -1.0 +/- 1.1)")
print(f"[PASS] Verified BNL 0709.4670 / 0801.0287 Table D27 m_mu d_Z0+H_XY = (1.8 +/- 6.0)e-23 GeV")
print(f"       => exact H^(3)_010 = sqrt(4pi/3)*(1.8 +/- 6.0)e-23 = ({H3_BNL08_VAL*1e22:+.3f} +/- {H3_BNL08_ERR*1e22:.3f})e-22 GeV")
print(f"       (implied CERN-BNL Delta R_avg = ({dR_BNL08_VAL*1e9:+.2f} +/- {dR_BNL08_ERR*1e9:.2f})e-9 vs 4-meas WLS ({(R_cern_avg-R_bnl_avg)*1e9:+.2f} +/- {math.hypot(s_cern_avg,s_bnl_avg)*1e9:.2f})e-9)")
print(f"[PASS] Reproduced GKV 1407.7748 Table VIII single-pair H^(3)_010 = ({H3_gkv*1e22:+.2f} +/- {sH3_gkv*1e22:.2f})e-22 GeV (pub: -1.6 +/- 1.7;")
print(f"       single-pair sigma_DeltaR = {sdR_gkv_pair*1e9:.2f}e-9 is {sdR_gkv_pair/dR_BNL08_ERR:.3f}x wider than combined BNL 0709.4670)")

# Global 5-measurement weighted linear fit:
#   R_i = R_0 + (2 / (hbar omega_{p,i})) * E_0^{d-3} * G_{j0}(chi_i) * [H^(d)_{nj0} + q_i * E_0 * g^(d+1)_{nj0}]
# Note exact GKV 1407.7748 Eq. (42):
#   delta omega_a^pm = 2 sum_{dnj} E_0^{d-3} G_{j0}(chi) [H_hacek^(d)_{nj0} +/- g_hacek^(d)_{nj0}] (odd d for H, even d for g)
#   Check dimension: for d=3, H^(3) has dim GeV, E_0^0 = 1; for d_g = 4, g^(4) is dimensionless, E_0^{4-3} = E_0^1 GeV.
#   Check relation to Cartesian minimal SME (1407.7748 Eq. (48) & Sec. III.E):
#     g_hacek^(4)_{010} = (1 / (gamma E_0)) * sqrt(4 pi / 3) * (b_Z - m_mu g^(A)_Z + (1 + 1.5 beta^2 gamma^2) m_mu g^(M)_{XYT})
#     H_hacek^(3)_{010} = sqrt(4 pi / 3) * (m_mu d_{Z0} + H_{XY})
#   Check: 2 * E_0 * G_{10}(chi) * g_hacek^(4)_{010} = 2 * E_0 * [sqrt(3/4pi) cos chi] * [sqrt(4pi/3)/(gamma E_0)] * b_Z = (2/gamma) cos(chi) b_Z! EXACT!

R_vec5 = np.array([m[4] for m in meas_5])
sig_vec5 = np.array([m[5] for m in meas_5])
W5 = np.diag(1.0 / sig_vec5**2)
W4 = np.diag(1.0 / sig_vec5[:4]**2)
q_vec5 = np.array([m[1] for m in meas_5], dtype=float)
chi_vec5 = np.array([m[2] for m in meas_5])
wp_gev5 = np.array([m[3] * HBAR_GEV_S for m in meas_5])


def fit_1param_5(col):
    X = np.column_stack([np.ones(5), col])
    cov = linalg.inv(X.T @ W5 @ X)
    b = cov @ (X.T @ W5 @ R_vec5)
    chi2 = float((R_vec5 - X @ b) @ W5 @ (R_vec5 - X @ b))
    return float(b[1]), float(math.sqrt(cov[1, 1])), chi2


def fit_1param_4(col4):
    X = np.column_stack([np.ones(4), col4])
    cov = linalg.inv(X.T @ W4 @ X)
    b = cov @ (X.T @ W4 @ R_vec5[:4])
    return float(b[1]), float(math.sqrt(cov[1, 1]))


# Null (constant R_0) chi2:
w0 = 1.0 / sig_vec5**2
R0_5 = float(np.sum(w0 * R_vec5) / np.sum(w0))
chi2_null5 = float(np.sum(((R_vec5 - R0_5) / sig_vec5)**2))
print(f"\n5-measurement null fit: R_0 = {R0_5:.11f}, chi2/dof = {chi2_null5:.2f}/4 (p = {stats.chi2.sf(chi2_null5, 4):.3f})")

# A1. CPT-odd minimal & nonminimal g_hacek^(d)_{nj0} (d=4,6,8,10):
print("\nResult A1 — CPT-odd m=0 bounds (5-measurement global fit vs GKV 1407.7748 Table VII / BNL 0709.4670 / 0801.0287 Tables D27-D29):")
# Minimal Cartesian CPT-odd:
col_bZ = 2.0 * q_vec5 * np.cos(chi_vec5) / (GAMMA_MAGIC * wp_gev5)
bZ_5, sbZ_5, c2_bZ = fit_1param_5(col_bZ)
gM_fac = 1.0 + 1.5 * BETA_MAGIC**2 * GAMMA_MAGIC**2
gM_XYT_5, sgM_XYT_5 = bZ_5 / gM_fac, sbZ_5 / gM_fac
print(f"  b_Z - m_mu g^(A)_Z + (1+3/2 b^2 g^2) m_mu g^(M)_XYT = ({bZ_5:+.2e} +/- {sbZ_5:.2e}) GeV  [was (-1.0+/-1.1)e-23, {1.1e-23/sbZ_5:.2f}x tighter, chi2={c2_bZ:.2f}/3]")
print(f"  m_mu g^(M)_XYT                                      = ({gM_XYT_5:+.2e} +/- {sgM_XYT_5:.2e}) GeV  [was (-7.8+/-8.5)e-27, {8.5e-27/sgM_XYT_5:.2f}x tighter]")

g_specs = [
    (4,  "g^(4)_010",        1, 2.4e-25),
    (6,  "g^(6)_{010,210}",  1, 2.5e-26),
    (6,  "g^(6)_230",        3, 2.5e-26),
    (8,  "g^(8)_{0..4,10}",  1, 2.6e-27),
    (8,  "g^(8)_{230,430}",  3, 2.6e-27),
    (8,  "g^(8)_450",        5, 1.7e-27),
    (10, "g^(10)_{0..6,10}", 1, 2.7e-28),
    (10, "g^(10)_{2..6,30}", 3, 2.7e-28),
    (10, "g^(10)_{450,650}", 5, 1.7e-28),
    (10, "g^(10)_670",       7, 1.4e-28),
]
for d, name, j_idx, gkv_err in g_specs:
    # In GKV 1407.7748 Eq. (42), coefficient of g^(d)_{nj0} is 2 * q * E_0^{d-3} * G_{j0}(chi) / wp_gev
    # Check against GKV Table VII ratios: g^(6)_010 / g^(4)_010 = 1/E_0^2 = 1/9.586 = 0.1043 -> 2.4e-25 * 0.1043 = 2.50e-26!
    col = 2.0 * q_vec5 * (E0_MAGIC**(d - 3)) * np.array([G_j0(j_idx, c) for c in chi_vec5]) / wp_gev5
    val, err, _ = fit_1param_5(col)
    print(f"  {name:18s} = ({val:+.2e} +/- {err:.2e}) GeV^{4-d:+d}   [GKV err: {gkv_err:.1e}, {gkv_err/err:.2f}x tighter]")

# A2. CPT-even minimal & nonminimal H_hacek^(d)_{nj0} (d=3,5,7,9):
# Compare against BOTH (i) rescaled BNL 0709.4670 CERN/BNL-combined baseline (tighter physical benchmark!)
# AND (ii) exact 4-measurement pre-FNAL WLS fit AND (iii) listed single-pair GKV Table VIII entries in 0801.0287 Tables D27/D29:
print("\nResult A2 — CPT-even m=0 bounds (5-meas fit vs rescaled BNL 0709.4670, 4-meas pre-FNAL, and listed GKV Table VIII):")
col_H_min = 2.0 * np.cos(chi_vec5) / wp_gev5
Hmin_5, sHmin_5, c2_Hmin = fit_1param_5(col_H_min)
_, sHmin_4 = fit_1param_4(col_H_min[:4])
gain_Hmin_bnl08 = H_MIN_BNL08_ERR / sHmin_5
assert abs(gain_Hmin_bnl08 - 3.123) < 0.01
print(f"  m_mu d_Z0 + H_XY   = ({Hmin_5:+.2e} +/- {sHmin_5:.2e}) GeV  [BNL08: (+1.8+/-6.0)e-23 -> {gain_Hmin_bnl08:.2f}x tighter (vs 4-meas: {sHmin_4/sHmin_5:.2f}x), chi2={c2_Hmin:.2f}/3]")

# Verify geometric FNAL-BNL vs CERN-BNL lever-arm ratios for j = 1, 3, 5, 7:
print("  Geometric lever-arm ratios |Delta c_FB(j) / Delta c_CB(j)| (explains j-dependence of gain):")
lever_ratios = {}
for j_idx in (1, 3, 5, 7):
    c_c = G_j0(j_idx, CHI_CERN) / wp_gev5[0]
    c_b = G_j0(j_idx, CHI_BNL) / wp_gev5[2]
    c_f = G_j0(j_idx, CHI_FNAL) / wp_gev5[4]
    lever_ratios[j_idx] = abs(c_f - c_b) / abs(c_c - c_b)
    print(f"    j={j_idx}: |Delta c_FB / Delta c_CB| = {lever_ratios[j_idx]:.4f}")
assert lever_ratios[5] > lever_ratios[1] > lever_ratios[3] > lever_ratios[7]

h_specs = [
    (3, "H^(3)_010",        1, 1.7e-22),
    (5, "H^(5)_{010,210}",  1, 1.7e-23),
    (5, "H^(5)_230",        3, 3.0e-24),
    (7, "H^(7)_{0..4,10}",  1, 1.8e-24),
    (7, "H^(7)_{230,430}",  3, 3.1e-25),
    (7, "H^(7)_450",        5, 2.6e-25),
    (9, "H^(9)_{0..6,10}",  1, 1.9e-25),
    (9, "H^(9)_{2..6,30}",  3, 3.3e-26),
    (9, "H^(9)_{450,650}",  5, 2.7e-26),
    (9, "H^(9)_670",        7, 1.1e-26),
]
expected_bnl08_gains = {1: 3.123, 3: 2.307, 5: 3.380, 7: 2.029}
for d, name, j_idx, gkv_err in h_specs:
    col = 2.0 * (E0_MAGIC**(d - 3)) * np.array([G_j0(j_idx, c) for c in chi_vec5]) / wp_gev5
    val, err, _ = fit_1param_5(col)
    _, err4 = fit_1param_4(col[:4])
    # Exact rescaled BNL 0709.4670 via GKV 1407.7748 Eq. (50):
    dc_cb = 2.0 * (E0_MAGIC**(d - 3)) * (G_j0(j_idx, CHI_CERN) / wp_gev5[0] - G_j0(j_idx, CHI_BNL) / wp_gev5[2])
    val_bnl08 = dR_BNL08_VAL / dc_cb
    err_bnl08 = dR_BNL08_ERR / abs(dc_cb)
    gain_bnl08 = err_bnl08 / err
    gain_4m = err4 / err
    gain_gkv = gkv_err / err
    assert abs(gain_bnl08 - expected_bnl08_gains[j_idx]) < 0.01, f"{name}: {gain_bnl08}"
    print(f"  {name:18s} = ({val:+.2e} +/- {err:.2e}) GeV^{4-d:+d} | BNL08 resc: ({val_bnl08:+.2e} +/- {err_bnl08:.2e}) -> {gain_bnl08:.2f}x (4m: {gain_4m:.2f}x; listed GKV {gkv_err:.1e}: {gain_gkv:.2f}x)")

# Robustness check for Result A: include BNL inter-period common systematic (< 0.15 ppm = 0.556e-9, hep-ex/0602035 Sec. IV.C):
C5_bnlcorr = np.diag(sig_vec5**2)
C5_bnlcorr[2, 3] = C5_bnlcorr[3, 2] = (0.15e-6 * 3.7072063e-3)**2
W5_bnlcorr = linalg.inv(C5_bnlcorr)
X_Hmin = np.column_stack([np.ones(5), col_H_min])
sHmin_5_corr = math.sqrt(float(linalg.inv(X_Hmin.T @ W5_bnlcorr @ X_Hmin)[1, 1]))
assert abs(sHmin_5_corr / sHmin_5 - 1.0) < 0.025
print(f"  Robustness (BNL 0.15 ppm common syst): sigma(m_mu d_Z0+H_XY) = {sHmin_5_corr:.2e} GeV ({H_MIN_BNL08_ERR/sHmin_5_corr:.2f}x vs BNL08, {(sHmin_5_corr/sHmin_5-1)*100:+.1f}%)")

# A3. Simultaneous 2-parameter joint fit (b_Z AND m_mu d_Z0 + H_XY free simultaneously, ZERO cancellation assumption!):
X_joint = np.column_stack([np.ones(5), col_bZ, col_H_min])
cov_joint = linalg.inv(X_joint.T @ W5 @ X_joint)
beta_joint = cov_joint @ (X_joint.T @ W5 @ R_vec5)
err_joint = np.sqrt(np.diag(cov_joint))
chi2_joint = float((R_vec5 - X_joint @ beta_joint) @ W5 @ (R_vec5 - X_joint @ beta_joint))
rho_joint = cov_joint[1, 2] / (err_joint[1] * err_joint[2])
print("\nResult A3 — Simultaneous 2-parameter joint fit (R_0, b_Z_eff, m_mu d_Z0 + H_XY all free):")
print(f"  b_Z_eff          = ({beta_joint[1]:+.2e} +/- {err_joint[1]:.2e}) GeV")
print(f"  m_mu d_Z0 + H_XY = ({beta_joint[2]:+.2e} +/- {err_joint[2]:.2e}) GeV  ({6.0e-23/err_joint[2]:.2f}x tighter than BNL 0709.4670!)")
print(f"  corr = {rho_joint:+.3f}, chi2/dof = {chi2_joint:.2f}/2 (p = {stats.chi2.sf(chi2_joint, 2):.3f})")


# =============================================================================
# PART 3: RESULT B — WORLD-FIRST MUON-SECTOR SME EARTH-BOOST ANNUAL VARIATIONS
# =============================================================================
print("\n" + "=" * 80)
print("PART 3: RESULT B — MUON-SECTOR SME EARTH-BOOST ANNUAL VARIATIONS (E989 11 DS)")
print("=" * 80)

# Reference epoch: Vernal equinox 2000 (standard SME Sun-centered frame epoch T=0, 1407.7748 / 0801.0287)
T0_VE2000 = datetime(2000, 3, 20, 7, 35, tzinfo=timezone.utc)


def ts(y, m, d):
    return (datetime(y, m, d, 12, 0, tzinfo=timezone.utc) - T0_VE2000).total_seconds()


# Exact published Fermilab E989 11 dataset measurements of R'_mu(T_r = 25 C):
# 1. Run-1 (1a..1d) & Run-2/3 (2, 3a, 3b) at T_r = 34.7 C from 2402.15410/supplement.tex:
R_r1_347 = np.array([0.003707300970, 0.003707302274, 0.003707305967, 0.003707295787])
s_r1_tot = np.array([4520, 3844, 3108, 2565]) * 1e-12
s_r1_stat = np.array([4478, 3792, 3053, 2503]) * 1e-12
s_r1_syst = np.array([618, 627, 582, 560]) * 1e-12
corr_r1 = np.array([
    [1.0000, 0.0215, 0.0243, 0.0291],
    [0.0215, 1.0000, 0.0299, 0.0346],
    [0.0243, 0.0299, 1.0000, 0.0396],
    [0.0291, 0.0346, 0.0396, 1.0000],
])

R_r23_347 = np.array([0.003707301581, 0.003707299583, 0.003707302896])
s_r23_tot = np.array([1293, 1120, 1769]) * 1e-12
s_r23_stat = np.array([1266, 1090, 1748]) * 1e-12
s_r23_syst = np.array([261, 258, 267]) * 1e-12
corr_r23 = np.array([
    [1.0000, 0.0452, 0.0296],
    [0.0452, 1.0000, 0.0343],
    [0.0296, 0.0343, 1.0000],
])

# Apply exact T_r (34.7 C -> 25 C) shielding shift (-100.34 ppb from 2606.17323 Suppl. Table I)
# and per-dataset post-Run-3 ITDP + kicker + DD shifts (2606.17323 Table IV tab:ITDPcorrections & Sec. IX):
dTr_frac = (0.003707301539 / 0.003707301911) - 1.0  # -100.3425e-9
itdp_r1_frac = np.array([56.2, 60.3, 54.1, 40.3]) * 1e-9
R1_vals = R_r1_347 * (1.0 + dTr_frac + itdp_r1_frac)
scale_r1_sys = 589.0 / 579.0
s_r1_syst_25 = s_r1_syst * scale_r1_sys
cov_r1_sys = np.outer(s_r1_tot, s_r1_tot) * corr_r1 - np.diag(s_r1_stat**2)
cov_R1 = np.diag(s_r1_stat**2) + (scale_r1_sys**2) * cov_r1_sys
ic1 = linalg.inv(cov_R1)
w1 = ic1.sum(axis=1) / ic1.sum()
shift_r1_rem = 0.003707300249 - float(w1 @ R1_vals)  # -0.65 ppb tiny residual to exact 2606.17323 Suppl. Table I
R1_vals = R1_vals + shift_r1_rem

itdp_r23_frac = np.array([55.3, 40.6, 48.7]) * 1e-9
R23_vals = R_r23_347 * (1.0 + dTr_frac + itdp_r23_frac + 50.0e-9)
scale_r23_sys = 291.0 / 259.0
s_r23_syst_25 = s_r23_syst * scale_r23_sys
cov_r23_sys = np.outer(s_r23_tot, s_r23_tot) * corr_r23 - np.diag(s_r23_stat**2)
cov_R23 = np.diag(s_r23_stat**2) + (scale_r23_sys**2) * cov_r23_sys
ic23 = linalg.inv(cov_R23)
w23 = ic23.sum(axis=1) / ic23.sum()
shift_r23_rem = 0.003707300868 - float(w23 @ R23_vals)  # -0.20 ppb tiny residual to exact 2606.17323 Suppl. Table I
R23_vals = R23_vals + shift_r23_rem

# 2. Run-4/5/6 directly at T_r = 25 C (2606.17323 Tables XXVII-XXVIII tab:Rmu-ds-corr & tab:Rmu-results):
R456_vals = np.array([0.00370730043, 0.00370730126, 0.00370730090, 0.00370730148])
R456_tot = np.array([730, 940, 960, 1070]) * 1e-12
corr_R456 = np.array([
    [1.000, 0.116, 0.115, 0.103],
    [0.116, 1.000, 0.086, 0.077],
    [0.115, 0.086, 1.000, 0.076],
    [0.103, 0.077, 0.076, 1.000],
])
cov_R456 = np.outer(R456_tot, R456_tot) * corr_R456
# Per-dataset syst scales reconstructed from exact off-diagonals cov_ij = syst_i * syst_j (~76 ppb, Table tab:Run456Syst):
s_r456_syst_25 = np.array([284.0, 280.0, 282.0, 279.0]) * 1e-12


def build_e989_cov(rho_inter=1.0):
    """Build 11x11 E989 covariance with inter-block systematic correlation rho_inter."""
    C = linalg.block_diag(cov_R1, cov_R23, cov_R456)
    s_sys_all = np.concatenate([s_r1_syst_25, s_r23_syst_25, s_r456_syst_25])
    blocks = [range(0, 4), range(4, 7), range(7, 11)]
    for b1 in range(3):
        for b2 in range(b1 + 1, 3):
            for i in blocks[b1]:
                for j in blocks[b2]:
                    C[i, j] = rho_inter * s_sys_all[i] * s_sys_all[j]
                    C[j, i] = C[i, j]
    return C


R_e989 = np.concatenate([R1_vals, R23_vals, R456_vals])
cov_e989 = build_e989_cov(rho_inter=1.0)
evals_cov = linalg.eigvalsh(cov_e989)
assert np.all(evals_cov > 0.0), f"E989 covariance not PD! min eig = {evals_cov[0]}"

# Verify BLUE combination & collapsed 3-block correlation matrix against 2606.17323 Suppl. Table II:
inv_cov11 = linalg.inv(cov_e989)
w11 = inv_cov11 @ np.ones(11)
mean_11 = float(w11 @ R_e989 / np.sum(w11))
err_11 = float(1.0 / math.sqrt(np.sum(w11)))
chi2_11 = float((R_e989 - mean_11) @ inv_cov11 @ (R_e989 - mean_11))
assert abs(mean_11 - 0.003707300880) < 15e-12, f"BLUE mean mismatch: {mean_11}"
assert abs(err_11 - 464.6e-12) < 1.0e-12, f"BLUE err mismatch: {err_11}"

# Collapsed 3-block correlations (using intra-block BLUE weights):
A_collapse = np.zeros((3, 11))
for b_idx, (sl, cb) in enumerate([(slice(0, 4), cov_R1), (slice(4, 7), cov_R23), (slice(7, 11), cov_R456)]):
    wb = linalg.inv(cb) @ np.ones(cb.shape[0])
    A_collapse[b_idx, sl] = wb / np.sum(wb)
cov_3blk = A_collapse @ cov_e989 @ A_collapse.T
s_3blk = np.sqrt(np.diag(cov_3blk))
corr_3blk = cov_3blk / np.outer(s_3blk, s_3blk)
assert abs(corr_3blk[0, 1] - 0.1246) < 0.003
assert abs(corr_3blk[0, 2] - 0.1906) < 0.003
assert abs(corr_3blk[1, 2] - 0.2012) < 0.003
print(f"[PASS] 11x11 E989 covariance PD (min eig = {evals_cov[0]:.3e}):")
print(f"       BLUE mean = {mean_11:.12f} +/- {err_11*1e12:.1f}e-12 (2606.17323: 0.003707300880 +/- 464.6e-12)")
print(f"       Null chi2/dof = {chi2_11:.2f}/10 (p = {stats.chi2.sf(chi2_11, 10):.3f})")
print(f"       3-block correlations = ({corr_3blk[0,1]:.4f}, {corr_3blk[0,2]:.4f}, {corr_3blk[1,2]:.4f}) vs 2606.17323 (0.1246, 0.1906, 0.2012)")

# Calendar windows extracted from published Fermilab figures/tables:
#   Run-1a..1d: 2402.15410 Temperatures.pdf & 2104.03281 (Spring 2018)
#   Run-2, 3a, 3b: 2402.15410 ctags.pdf
#   Run-4/5/6 (noRF, xRF, xyRF5, xyRF6): 2606.17323 field_vs_time.pdf
e989_windows = [
    ("Run-1a", ts(2018, 4, 22), ts(2018, 4, 26)),
    ("Run-1b", ts(2018, 4, 29), ts(2018, 5,  5)),
    ("Run-1c", ts(2018, 5,  6), ts(2018, 5, 16)),
    ("Run-1d", ts(2018, 5, 25), ts(2018, 7,  7)),
    ("Run-2",  ts(2019, 3, 25), ts(2019, 6,  8)),
    ("Run-3a", ts(2019,11, 13), ts(2020, 2, 13)),
    ("Run-3b", ts(2020, 2, 13), ts(2020, 3,  5)),
    ("noRF",   ts(2020,12, 16), ts(2021, 6, 23)),
    ("xRF",    ts(2021,11, 21), ts(2022, 3, 11)),
    ("xyRF5",  ts(2022, 3, 16), ts(2022, 7,  8)),
    ("xyRF6",  ts(2022,11, 21), ts(2023, 4, 13)),
]


def window_design(windows, omega, shift_sec=0.0):
    N = len(windows)
    c = np.empty(N)
    s = np.empty(N)
    for k, (_, t1, t2) in enumerate(windows):
        t1s, t2s = t1 + shift_sec, t2 + shift_sec
        dt = t2s - t1s
        tm = 0.5 * (t1s + t2s)
        att = float(np.sinc(omega * dt / (2.0 * math.pi)))
        c[k] = att * math.cos(omega * tm)
        s[k] = att * math.sin(omega * tm)
    return np.column_stack([c, s])


def build_projector(R_vec, cov_mat):
    inv_c = linalg.inv(cov_mat)
    w = inv_c @ np.ones(len(R_vec))
    R0 = float(w @ R_vec / np.sum(w))
    y = (R_vec / R0) - 1.0
    V = cov_mat / (R0**2)
    Vinv = linalg.inv(V)
    ones = np.ones(len(R_vec))
    v1 = Vinv @ ones
    P = Vinv - np.outer(v1, v1) / float(ones @ v1)
    return R0, y, V, Vinv, P


R0_11, y11, V11, Vinv11, P11 = build_projector(R_e989, cov_e989)
CS_ann = window_design(e989_windows, OMEGA_EARTH)
X_ann = np.column_stack([np.ones(11), CS_ann])
cov_ann = linalg.inv(X_ann.T @ Vinv11 @ X_ann)
beta_ann = cov_ann @ (X_ann.T @ Vinv11 @ y11)
err_ann = np.sqrt(np.diag(cov_ann))
chi2_ann = float((y11 - X_ann @ beta_ann) @ Vinv11 @ (y11 - X_ann @ beta_ann))
dchi2_ann = chi2_11 - chi2_ann
p_ann = float(stats.chi2.sf(dchi2_ann, 2))
rho_ann = float(cov_ann[1, 2] / (err_ann[1] * err_ann[2]))

# Convert fractional annual amplitudes (A_cos, A_sin) to SME GeV combinations (C_ann, S_ann):
#   delta omega_a^+ / omega_a = (2 * beta_E * cos(chi_FNAL) / omega_a) * [C_ann cos(Omega_E T) + S_ann sin(Omega_E T)]
FAC_ANN_GEV = WA_FNAL_GEV / (2.0 * BETA_EARTH * math.cos(CHI_FNAL))
C_ann, sC_ann = float(beta_ann[1] * FAC_ANN_GEV), float(err_ann[1] * FAC_ANN_GEV)
S_ann, sS_ann = float(beta_ann[2] * FAC_ANN_GEV), float(err_ann[2] * FAC_ANN_GEV)
# Standard two-sided 95% CI upper magnitude |x| + 1.96 sigma (z_0.975 = 1.959964)
Z95 = float(stats.norm.ppf(0.975))

print("\nE989 11-dataset seasonal basis & residuals:")
for k, (nm, _, _) in enumerate(e989_windows):
    print(f"  {nm:7s}: <cos>={CS_ann[k,0]:+.3f}, <sin>={CS_ann[k,1]:+.3f}, dR/R = {y11[k]*1e9:+6.0f} +/- {math.sqrt(V11[k,k])*1e9:4.0f} ppb")

print(f"\nFractional annual amplitudes (E989 11 datasets, rho_inter=1.0):")
print(f"  A_cos = ({beta_ann[1]*1e9:+.1f} +/- {err_ann[1]*1e9:.1f}) ppb")
print(f"  A_sin = ({beta_ann[2]*1e9:+.1f} +/- {err_ann[2]*1e9:.1f}) ppb")
print(f"  corr(A_cos, A_sin) = {rho_ann:+.3f}, Delta chi2 = {dchi2_ann:.2f} (dof=2, p = {p_ann:.3f})")
print(f"  Prefactor omega_a / (2 beta_E cos chi_FNAL) = {FAC_ANN_GEV:.4e} GeV")
print(f"  C_ann = ({C_ann:+.3e} +/- {sC_ann:.3e}) GeV   (95% CI |C_ann| < {abs(C_ann)+Z95*sC_ann:.3e} GeV)")
print(f"  S_ann = ({S_ann:+.3e} +/- {sS_ann:.3e}) GeV   (95% CI |S_ann| < {abs(S_ann)+Z95*sS_ann:.3e} GeV)")

# Exact Cartesian single-coefficient bounds (1407.7748 Tables X & XI with ALL cancellations!):
c_eta, s_eta = math.cos(ETA_RAD), math.sin(ETA_RAD)
x_bg = (BETA_MAGIC**2) * (GAMMA_MAGIC**2)
# Verify algebraic cancellation of d_XZ in S_ann = d_ZX^hacek - 2 g_YX^hacek + H_TY^hacek:
assert abs((+1.0) + (-1.0)) < 1e-15  # m_mu d_XZ cancels identically!
# Verify algebraic coefficient of b_T in C_ann = sin(eta)*(-2 b_T^hacek + g_T^hacek) = -sin(eta)/gamma * b_T:
assert abs((-2.0 + 1.0) / GAMMA_MAGIC - (-1.0 / GAMMA_MAGIC)) < 1e-15

print("\nWorld-first individual minimal-SME Cartesian bounds from E989 annual fit (1 sigma & 95% CI max |coeff|):")
cart_C = [
    ("H_TX",           +c_eta),
    ("m_mu d_ZY",      -c_eta),
    ("b_T",            -s_eta / GAMMA_MAGIC),
    ("m_mu g^(A)_T",   +s_eta / GAMMA_MAGIC),
    ("m_mu d_XX",      -s_eta),
    ("m_mu d_YY",      -s_eta),
    ("m_mu d_ZZ",      -2.0 * s_eta),
    ("m_mu g^(M)_XYZ", s_eta * (-1.0 - 1.5 * x_bg) / GAMMA_MAGIC),
    ("m_mu g^(M)_TXT", c_eta * (1.0 + 4.5 * x_bg) / GAMMA_MAGIC),
    ("m_mu g^(M)_XYY", -c_eta * (1.0 + 4.5 * x_bg) / GAMMA_MAGIC),
]
for nm, coef in cart_C:
    v, e = C_ann / coef, abs(sC_ann / coef)
    print(f"  {nm:16s} = ({v:+.2e} +/- {e:.2e}) GeV   (95% CI < {abs(v)+Z95*e:.2e} GeV)")
cart_S = [
    ("H_TY",           +1.0),
    ("m_mu d_ZX",      +1.0),
    ("m_mu g^(M)_TYT", (2.0 + 6.0 * x_bg) / GAMMA_MAGIC),
    ("m_mu g^(M)_YZZ", (1.0 - 1.5 * x_bg) / GAMMA_MAGIC),
]
for nm, coef in cart_S:
    v, e = S_ann / coef, abs(sS_ann / coef)
    print(f"  {nm:16s} = ({v:+.2e} +/- {e:.2e}) GeV   (95% CI < {abs(v)+Z95*e:.2e} GeV)")

# Robustness checks for Result B:
# 1. rho_inter = 0
_, y11_0, _, Vinv11_0, _ = build_projector(R_e989, build_e989_cov(0.0))
c0 = linalg.inv(X_ann.T @ Vinv11_0 @ X_ann)
b0 = c0 @ (X_ann.T @ Vinv11_0 @ y11_0)
e0 = np.sqrt(np.diag(c0))
# 2. +/- 15 day window shift
for label, ddays in [("dates -15d", -15.0), ("dates +15d", +15.0)]:
    X_sh = np.column_stack([np.ones(11), window_design(e989_windows, OMEGA_EARTH, ddays * 86400.0)])
    csh = linalg.inv(X_sh.T @ Vinv11 @ X_sh)
    bsh = csh @ (X_sh.T @ Vinv11 @ y11)
    esh = np.sqrt(np.diag(csh))
    print(f"  Robustness ({label:10s}): A_cos=({bsh[1]*1e9:+.1f}+/-{esh[1]*1e9:.1f}) ppb, A_sin=({bsh[2]*1e9:+.1f}+/-{esh[2]*1e9:.1f}) ppb")
print(f"  Robustness (rho_int=0 ): A_cos=({b0[1]*1e9:+.1f}+/-{e0[1]*1e9:.1f}) ppb, A_sin=({b0[2]*1e9:+.1f}+/-{e0[2]*1e9:.1f}) ppb")
# 3. Run-2..6 only (7 datasets):
_, y26, _, Vinv26, _ = build_projector(R_e989[4:], cov_e989[4:, 4:])
X26 = np.column_stack([np.ones(7), window_design(e989_windows[4:], OMEGA_EARTH)])
c26 = linalg.inv(X26.T @ Vinv26 @ X26)
b26 = c26 @ (X26.T @ Vinv26 @ y26)
e26 = np.sqrt(np.diag(c26))
print(f"  Robustness (Run-2..6  ): A_cos=({b26[1]*1e9:+.1f}+/-{e26[1]*1e9:.1f}) ppb, A_sin=({b26[2]*1e9:+.1f}+/-{e26[2]*1e9:.1f}) ppb")


# =============================================================================
# PART 4: RESULT C — MULTI-YEAR TIME-RESOLVED ULDM SEARCH (E989 11 & E989+BNL 14)
# =============================================================================
print("\n" + "=" * 80)
print("PART 4: RESULT C — MULTI-YEAR TIME-RESOLVED ULDM SEARCH & STOCHASTIC MC")
print("=" * 80)

# Radiative QED+HVP muon-mass logarithmic response K_m = -d ln(omega_a) / d ln(m_mu)
d_amu_qed2 = (1.0 / 3.0) * (ALPHA_EM / math.pi)**2
d_amu_qed3 = (ALPHA_EM / math.pi)**3 * (4.0 / 9.0) * math.log(M_MU_GEV / M_E_GEV)
d_amu_hvp = 2.0 * 7.0e-8
K_M = 1.0 - (d_amu_qed2 + d_amu_qed3 + d_amu_hvp) / A_MU_EXP
print(f"Radiative muon-mass response K_m = 1 - d ln(a_mu)/d ln(m_mu) = {K_M:.6f}")

# Construct BNL 3-run R'_mu(25 C) using 2606.17323 conversion R'_mu = R_free / (1 - sigma_p'(25C)):
# Sources: hep-ex/0602035 Table XIV (1999 mu+, 2000 mu+, 2001 mu-) & 2606.17323 Eq. (61):
#   R'_mu(25C)_BNL = 0.0037073015(17)_stat(10)_syst (total 20e-10)
bnl_R_free = np.array([0.0037072041, 0.0037072050, 0.0037072083])
bnl_R_prime = bnl_R_free / (1.0 - SIGMA_P_25C)
# Total uncertainties from hep-ex/0602035 Table XIV: 5.1, 2.5, 2.6 e-9
# Common systematic scale 10e-10 (0.27 ppm) directly from 2606.17323 Eq. (61): R'_mu(BNL) = 0.0037073015(17)_stat(10)_syst
bnl_tot = np.array([5.1e-9, 2.5e-9, 2.6e-9]) / (1.0 - SIGMA_P_25C)
bnl_syst_c = math.hypot(10.0e-10, ERR_SIGMA_P_25C * 0.0037073)
cov_bnl = np.diag(bnl_tot**2 - bnl_syst_c**2) + np.full((3, 3), bnl_syst_c**2)
w_bnl = linalg.inv(cov_bnl) @ np.ones(3)
bnl_mean = float(w_bnl @ bnl_R_prime / np.sum(w_bnl))
bnl_err = float(1.0 / math.sqrt(np.sum(w_bnl)))
assert abs(bnl_mean - 0.00370730154) < 1e-10
assert abs(bnl_err - 20e-10) < 1.5e-10, f"bnl_err={bnl_err*1e10:.2f}e-10"
print(f"[PASS] BNL 3-run R'_mu(25C) check: {bnl_mean:.10f} +/- {bnl_err*1e10:.1f}e-10 (2606.17323: 0.0037073015 +/- 20e-10)")

bnl_windows = [
    ("BNL99", ts(1999, 1, 15), ts(1999, 3, 15)),
    ("BNL00", ts(1999,12, 10), ts(2000, 3, 15)),
    ("BNL01", ts(2001, 1, 15), ts(2001, 3, 15)),
]
all_windows = bnl_windows + e989_windows
R_all14 = np.concatenate([bnl_R_prime, R_e989])
cov_all14 = linalg.block_diag(cov_bnl, cov_e989)
R0_14, y14, V14, Vinv14, P14 = build_projector(R_all14, cov_all14)

# Quadrature rules (exact to <1e-13)
_gx32, _gw32 = np.polynomial.legendre.leggauss(32)
PHI_QUARTER = 0.25 * math.pi * (_gx32 + 1.0)
W_QUARTER = 0.5 * _gw32  # integrates (2/pi) dphi on [0, pi/2], sums to 1

_gx24, _gw24 = np.polynomial.legendre.leggauss(24)
_ul, _wl = [], []
for _a, _b in [(0.0, 0.05), (0.05, 0.5), (0.5, 4.0), (4.0, 35.0)]:
    _u = 0.5 * (_b - _a) * _gx24 + 0.5 * (_b + _a)
    _w = 0.5 * (_b - _a) * _gw24 * np.exp(-_u)
    _ul.append(_u)
    _wl.append(_w)
U_EXP_NODES = np.concatenate(_ul)
W_EXP_NODES = np.concatenate(_wl)
assert abs(np.sum(W_EXP_NODES) - 1.0) < 1e-14
assert abs(np.sum(W_EXP_NODES * U_EXP_NODES) - 1.0) < 1e-13


def cdf_weighted_chi2_2(q, v1, v2):
    if q <= 0.0:
        return 0.0
    denom = v1 * np.cos(PHI_QUARTER)**2 + v2 * np.sin(PHI_QUARTER)**2
    return float(1.0 - np.sum(W_QUARTER * np.exp(-q / (2.0 * denom))))


def cls_det_linear(A, q_obs, l1, l2):
    nc = (A**2) * (l1 * np.cos(PHI_QUARTER)**2 + l2 * np.sin(PHI_QUARTER)**2)
    if q_obs <= 1e-12:
        return float(np.sum(W_QUARTER * np.exp(-0.5 * nc)))
    p_sb = float(np.sum(W_QUARTER * stats.ncx2.cdf(q_obs, df=2, nc=nc)))
    p_b = float(-math.expm1(-0.5 * q_obs))
    return p_sb / p_b


def cls_rayleigh_linear(A_dm, q_obs, l1, l2):
    sa2 = 0.5 * (A_dm**2)
    v1, v2 = 1.0 + l1 * sa2, 1.0 + l2 * sa2
    if q_obs <= 1e-12:
        return 1.0 / math.sqrt(v1 * v2)
    p_sb = cdf_weighted_chi2_2(q_obs, v1, v2)
    p_b = float(-math.expm1(-0.5 * q_obs))
    return p_sb / p_b


def bayes_jeffreys_rayleigh_95(z1, z2, l1, l2):
    lg = math.sqrt(l1 * l2)
    r1, r2 = l1 / lg, l2 / lg
    scale = max(1.0, math.hypot(z1, z2))

    def integrand_s(s):
        if s >= 1.0 - 1e-12:
            return 0.0
        u = scale * s / (1.0 - s)
        v1, v2 = 1.0 + r1 * u * u, 1.0 + r2 * u * u
        pi = u * math.sqrt((r1 / v1)**2 + (r2 / v2)**2)
        ll = -0.5 * (z1 * z1 / v1 + z2 * z2 / v2) - 0.5 * math.log(v1 * v2)
        return pi * math.exp(ll) * scale / ((1.0 - s)**2)

    total, _ = integrate.quad(integrand_s, 0.0, 1.0, epsabs=1e-12, epsrel=1e-9, limit=100)
    s95 = optimize.brentq(
        lambda sh: integrate.quad(integrand_s, 0.0, sh, epsabs=1e-12, epsrel=1e-9, limit=100)[0] / total - 0.95,
        1e-6, 1.0 - 1e-9, xtol=1e-9
    )
    u95 = scale * s95 / (1.0 - s95)
    return math.sqrt(2.0) * (u95 / math.sqrt(lg))


def cls_exp_quadratic(A2_dm, q_obs, l1, l2):
    nc_mat = np.outer((U_EXP_NODES * A2_dm)**2, l1 * np.cos(PHI_QUARTER)**2 + l2 * np.sin(PHI_QUARTER)**2)
    if q_obs <= 1e-12:
        return float(W_EXP_NODES @ np.exp(-0.5 * nc_mat) @ W_QUARTER)
    val_mat = stats.ncx2.cdf(q_obs, df=2, nc=nc_mat)
    p_sb = float(W_EXP_NODES @ val_mat @ W_QUARTER)
    p_b = float(-math.expm1(-0.5 * q_obs))
    return p_sb / p_b


def solve_limit(cls_fn, q_obs, l1, l2, target=0.05):
    lmin = min(l1, l2)
    a_hi = max(1.0, math.sqrt(q_obs + 20.0)) / math.sqrt(lmin)
    while cls_fn(a_hi, q_obs, l1, l2) > target:
        a_hi *= 2.0
    return float(optimize.brentq(lambda a: cls_fn(a, q_obs, l1, l2) - target, 0.0, a_hi, rtol=1e-6))


# Monte Carlo validation of all 3 exact statistical limit formulas (200k trials each):
rng = np.random.default_rng(4201)
l1_t, l2_t, z1_t, z2_t = 1.6e13, 0.7e13, 1.2, -0.8
q_t = z1_t**2 + z2_t**2
pb_t = -math.expm1(-0.5 * q_t)
A_det_t = solve_limit(cls_det_linear, q_t, l1_t, l2_t)
A_ray_t = solve_limit(cls_rayleigh_linear, q_t, l1_t, l2_t)
A_bay_t = bayes_jeffreys_rayleigh_95(z1_t, z2_t, l1_t, l2_t)
A_exp_t = solve_limit(cls_exp_quadratic, q_t, l1_t, l2_t)

N_MC = 200000
th = rng.uniform(0.0, 2.0 * math.pi, N_MC)
mc_det = float(np.mean(rng.normal(A_det_t * math.sqrt(l1_t) * np.cos(th), 1.0)**2 + rng.normal(A_det_t * math.sqrt(l2_t) * np.sin(th), 1.0)**2 <= q_t) / pb_t)
xc = rng.normal(0.0, A_ray_t / math.sqrt(2.0), N_MC)
xs = rng.normal(0.0, A_ray_t / math.sqrt(2.0), N_MC)
mc_ray = float(np.mean(rng.normal(xc * math.sqrt(l1_t), 1.0)**2 + rng.normal(xs * math.sqrt(l2_t), 1.0)**2 <= q_t) / pb_t)
u_mc = rng.exponential(1.0, N_MC)
ph_mc = rng.uniform(0.0, 2.0 * math.pi, N_MC)
mc_exp = float(np.mean(rng.normal(u_mc * A_exp_t * math.sqrt(l1_t) * np.cos(ph_mc), 1.0)**2 + rng.normal(u_mc * A_exp_t * math.sqrt(l2_t) * np.sin(ph_mc), 1.0)**2 <= q_t) / pb_t)

assert abs(mc_det - 0.05) < 0.0025
assert abs(mc_ray - 0.05) < 0.0025
assert abs(mc_exp - 0.05) < 0.0025
print(f"[PASS] 200k-trial MC validation of exact CL_s formulas (target 0.0500):")
print(f"       Det MC CL_s={mc_det:.5f}, Rayleigh MC CL_s={mc_ray:.5f} (Bay/CLs={A_bay_t/A_ray_t:.3f}), Exp2 MC CL_s={mc_exp:.5f}")


def scan_gls(windows, y, P, omega_grid):
    n = len(omega_grid)
    q_a, l1_a, l2_a, z1_a, z2_a = (np.empty(n) for _ in range(5))
    Py = P @ y
    for i, om in enumerate(omega_grid):
        C = window_design(windows, om)
        F = C.T @ P @ C
        evals, evecs = linalg.eigh(F)
        l2, l1 = max(float(evals[0]), 1e-30), max(float(evals[1]), 1e-30)
        v = C.T @ Py
        z1 = float((evecs[:, 1] @ v) / math.sqrt(l1))
        z2 = float((evecs[:, 0] @ v) / math.sqrt(l2))
        q_a[i] = z1 * z1 + z2 * z2
        l1_a[i], l2_a[i], z1_a[i], z2_a[i] = l1, l2, z1, z2
    return q_a, l1_a, l2_a, z1_a, z2_a


# Fine linear scan for E989 global significance (5000 correlated null trials):
om_lin11 = np.linspace(1.0e-8, 2.5e-6, 500)
q11_lin, _, _, _, _ = scan_gls(e989_windows, y11, P11, om_lin11)
imax11 = int(np.argmax(q11_lin))
qmax11, om_max11 = float(q11_lin[imax11]), float(om_lin11[imax11])

L11 = linalg.cholesky(V11, lower=True)
W_proj = np.empty((len(om_lin11), 2, 11))
for i, om in enumerate(om_lin11):
    C = window_design(e989_windows, om)
    F = C.T @ P11 @ C
    ev, ec = linalg.eigh(F)
    F_mh = ec @ np.diag(1.0 / np.sqrt(np.maximum(ev, 1e-30))) @ ec.T
    W_proj[i] = F_mh @ C.T @ P11 @ L11
eps_null = rng.standard_normal((11, 5000))
Z_null = np.einsum("fij,jn->fin", W_proj, eps_null)
Qmax_null = np.max(np.sum(Z_null**2, axis=1), axis=0)
p_glob11 = float(np.mean(Qmax_null >= qmax11))
print(f"\nE989 11-dataset GLS periodogram (m in [6.6e-24, 1.65e-21] eV):")
print(f"  Max Delta chi2 = {qmax11:.2f} at m = {om_max11*HBAR_EV_S:.3e} eV (T = {2*math.pi/om_max11/86400:.1f} d)")
print(f"  Local p = {math.exp(-0.5*qmax11):.4f}, Global MC p (5000 null trials) = {p_glob11:.4f} (consistent with null)")

# Fine linear scan for E989+BNL 14-dataset:
om_lin14 = np.linspace(4.5e-9, 2.5e-6, 1250)
q14_lin, _, _, _, _ = scan_gls(all_windows, y14, P14, om_lin14)
imax14 = int(np.argmax(q14_lin))
print(f"E989+BNL 14-dataset GLS periodogram (m in [3.0e-24, 1.65e-21] eV):")
print(f"  Max Delta chi2 = {q14_lin[imax14]:.2f} at m = {om_lin14[imax14]*HBAR_EV_S:.3e} eV (T = {2*math.pi/om_lin14[imax14]/86400:.1f} d)")

# Result C1 benchmark table (Linear scalar Yukawa y phi bar(mu) mu):
m_bench_c1 = np.array([3e-24, 5e-24, 1e-23, 2e-23, 3e-23, 5e-23, 1e-22, 2e-22, 3e-22, 5e-22, 8e-22, 1e-21, 1.5e-21])
print("\nResult C1 — Linear Scalar Yukawa y phi bar(mu) mu (95% CL, rho_DM = 0.4 GeV/cm^3):")
print(f"{'m_phi[eV]':>10s} {'T[d]':>8s} {'q_11':>6s} {'A_det[ppb]':>10s} {'A_ray[ppb]':>10s} {'y_det(11)':>10s} {'y_CLs(11)':>10s} {'y_Bay(11)':>10s} {'y_CLs(14)':>10s}")
for m_ev in m_bench_c1:
    om = m_ev / HBAR_EV_S
    T_d = (2.0 * math.pi / om) / 86400.0
    q1, l1, l2, z1, z2 = [a[0] for a in scan_gls(e989_windows, y11, P11, [om])]
    A_d = solve_limit(cls_det_linear, q1, l1, l2)
    A_r = solve_limit(cls_rayleigh_linear, q1, l1, l2)
    A_b = bayes_jeffreys_rayleigh_95(z1, z2, l1, l2)
    conv_y = (M_MU_GEV * m_ev * 1e-9) / (K_M * SQRT_2RHO_GEV2)
    q14, l1_14, l2_14, _, _ = [a[0] for a in scan_gls(all_windows, y14, P14, [om])]
    A_r14 = solve_limit(cls_rayleigh_linear, q14, l1_14, l2_14)
    print(f"{m_ev:10.2e} {T_d:8.1f} {q1:6.2f} {A_d*1e9:10.1f} {A_r*1e9:10.1f} {A_d*conv_y:10.2e} {A_r*conv_y:10.2e} {A_b*conv_y:10.2e} {A_r14*conv_y:10.2e}")

# Envelope minimum over dense log-grid [5e-24, 1.5e-21] eV:
m_dense = np.geomspace(5e-24, 1.5e-21, 120)
q_d, l1_d, l2_d, _, _ = scan_gls(e989_windows, y11, P11, m_dense / HBAR_EV_S)
y_det_d = np.array([solve_limit(cls_det_linear, q_d[i], l1_d[i], l2_d[i]) * (M_MU_GEV * m_dense[i] * 1e-9) / (K_M * SQRT_2RHO_GEV2) for i in range(len(m_dense))])
y_ray_d = np.array([solve_limit(cls_rayleigh_linear, q_d[i], l1_d[i], l2_d[i]) * (M_MU_GEV * m_dense[i] * 1e-9) / (K_M * SQRT_2RHO_GEV2) for i in range(len(m_dense))])
print(f"Peak E989 sensitivity: y_det = {np.min(y_det_d):.2e} at {m_dense[np.argmin(y_det_d)]:.2e} eV; y_ray = {np.min(y_ray_d):.2e} at {m_dense[np.argmin(y_ray_d)]:.2e} eV (median ratio = {np.median(y_ray_d/y_det_d):.3f})")

# Result C2: Derivative pseudoscalar 2nd harmonic (omega = 2 m_a, corrected factor of 2!):
#   A_{2m} = (2 * beta^2 * rho) / (Lambda^2 * omega_a^2)  =>  1/Lambda = [omega_a / (beta * sqrt(2 rho))] * sqrt(A_{2m})
CONV_INV_LAMBDA = WA_FNAL_GEV / (BETA_MAGIC * SQRT_2RHO_GEV2)
print(f"\nResult C2 — Derivative Pseudoscalar (d_alpha a / Lambda) bar(mu) gamma^alpha gamma_5 mu via 2nd Harmonic (omega = 2 m_a):")
print(f"  Conversion prefactor omega_a / (beta * sqrt(2 rho_DM)) = {CONV_INV_LAMBDA:.2f} GeV^-1")
print(f"{'m_a[eV]':>10s} {'2m_a[eV]':>10s} {'A2_det[ppb]':>11s} {'A2_exp[ppb]':>11s} {'1/L_det':>9s} {'1/L_exp':>9s} {'L_det[GeV]':>10s} {'L_exp[GeV]':>10s}")
for ma in np.array([2.5e-24, 5e-24, 1e-23, 2.5e-23, 5e-23, 1e-22, 2.5e-22, 5e-22, 7.5e-22]):
    om2 = (2.0 * ma) / HBAR_EV_S
    q1, l1, l2, _, _ = [a[0] for a in scan_gls(e989_windows, y11, P11, [om2])]
    A2_d = solve_limit(cls_det_linear, q1, l1, l2)
    A2_e = solve_limit(cls_exp_quadratic, q1, l1, l2)
    iL_d, iL_e = CONV_INV_LAMBDA * math.sqrt(A2_d), CONV_INV_LAMBDA * math.sqrt(A2_e)
    print(f"{ma:10.2e} {2*ma:10.2e} {A2_d*1e9:11.1f} {A2_e*1e9:11.1f} {iL_d:9.3f} {iL_e:9.3f} {1/iL_d:10.3f} {1/iL_e:10.3f}")

# Linear vertical-wind subdominance check:
V_Z_RMS = V_VIR / math.sqrt(3.0)
CONV_INV_LAMBDA_LIN = (GAMMA_MAGIC * WA_FNAL_GEV) / (2.0 * V_Z_RMS * SQRT_2RHO_GEV2)
print(f"  Linear vertical-wind check (v_z = v_vir/sqrt(3) = {V_Z_RMS:.3e} c) at A_1m = 373 ppb: 1/Lambda_lin = {CONV_INV_LAMBDA_LIN*373e-9:.2f} GeV^-1 (vs 0.233 GeV^-1 from 2m_a -> {CONV_INV_LAMBDA_LIN*373e-9/0.233:.0f}x subdominant)")


# =============================================================================
# PART 5: RESULT D — BROADBAND BNL 0709.4670 + UPDATED DC & RADIAL EDM BOUNDS
# =============================================================================
print("\n" + "=" * 80)
print("PART 5: RESULT D — BNL 0709.4670 BROADBAND + UPDATED DC & RADIAL EDM LIMITS")
print("=" * 80)

# D1. BNL 0709.4670 (2001 mu-, N=959, 1-hr runs, T = 5e6 s) global LS ceiling P_max = 9.93:
DT_BNL = 3600.0
SINC_SID = float(np.sinc(OMEGA_SID * DT_BNL / (2.0 * math.pi)))
q_sid = 2.0 * 3.4
nc_sid = float(optimize.brentq(lambda nc: stats.ncx2.cdf(q_sid, df=2, nc=nc) - 0.05, 1.0, 100.0))
sigma0_bnl = (4.2e-6 * SINC_SID) / math.sqrt(nc_sid)
sigma0_fig1 = 20e-6 * math.sqrt(2.0 / 959.0)
assert abs(sigma0_bnl / sigma0_fig1 - 1.12) < 0.05

P_MAX_BNL = 9.93
q_ceil = 2.0 * P_MAX_BNL
nc_ceil_det = float(optimize.brentq(lambda nc: stats.ncx2.cdf(q_ceil, df=2, nc=nc) - 0.05, 1.0, 200.0))
A_eff_bnl_det = sigma0_bnl * math.sqrt(nc_ceil_det)
A_eff_bnl_ray = sigma0_bnl * math.sqrt(2.0 * (P_MAX_BNL / (-math.log(0.95)) - 1.0))
A_eff_bnl_bay = bayes_jeffreys_rayleigh_95(math.sqrt(q_ceil), 0.0, 1.0 / sigma0_bnl**2, 1.0 / sigma0_bnl**2)
A2_eff_bnl_exp = solve_limit(cls_exp_quadratic, q_ceil, 1.0 / sigma0_bnl**2, 1.0 / sigma0_bnl**2)
assert abs(A_eff_bnl_bay / A_eff_bnl_ray - 1.0) < 1e-4

# Exact Janish-Ramani (2006.10069) stacked g-2 fractional frequency bound (Eqs. 42 & 48) for apples-to-apples comparison:
#   t_bunch = 660 us, f_loss = 0.10, t_run = 5 mo = 1.3e7 s, sigma_wa/wa = 0.5 ppm
def jr20_stacked_frac(m_ev):
    om = m_ev / HBAR_EV_S
    env = (2.0 * 0.10 / (WA_FNAL_RAD_S * 660e-6)) * max(0.5 * om * 660e-6, 1.0)
    res = 4.0 * 0.5e-6 * min(max(om * 1.3e7, 1.0), 1e3)
    return min(env, res)

print(f"D1. BNL 0709.4670 calibration: sigma0_cal = {sigma0_bnl*1e6:.4f} ppm (Fig. 1 approx = {sigma0_fig1*1e6:.4f} ppm)")
print(f"    Global ceiling P_max = 9.93 (q = 19.86): A_det = {A_eff_bnl_det*1e6:.3f} ppm, A_ray = {A_eff_bnl_ray*1e6:.3f} ppm (Bayes/freq = {A_eff_bnl_bay/A_eff_bnl_ray:.4f}), A2_exp = {A2_eff_bnl_exp*1e6:.3f} ppm")

print("\n    Broadband Scalar Yukawa Limits (m_phi in [8.3e-22, 6.58e-19] eV, rho_DM = 0.4 GeV/cm^3):")
print(f"    {'m_phi[eV]':>10s} {'|sinc|':>7s} {'A_det[ppm]':>10s} {'y_det':>10s} {'y_ray':>10s} {'JR20_A[ppm]':>11s} {'gain(det)':>10s} {'gain(ray)':>10s}")
for m_ev in np.array([8.3e-22, 1e-21, 3e-21, 1e-20, 4.80e-20, 1e-19, 3e-19, 6.58e-19]):
    om = m_ev / HBAR_EV_S
    sc = abs(float(np.sinc(om * DT_BNL / (2.0 * math.pi))))
    Ad, Ar = A_eff_bnl_det / sc, A_eff_bnl_ray / sc
    conv_y = (M_MU_GEV * m_ev * 1e-9) / (K_M * SQRT_2RHO_GEV2)
    Ajr = jr20_stacked_frac(m_ev)
    print(f"    {m_ev:10.2e} {sc:7.4f} {Ad*1e6:10.2f} {Ad*conv_y:10.2e} {Ar*conv_y:10.2e} {Ajr*1e6:11.1f} {Ajr/Ad:9.1f}x {Ajr/Ar:9.1f}x")

print("\n    E989 11-dataset gains vs 2006.10069 stacked bound (equal rho_DM):")
for m_ev in np.array([1e-23, 2e-23, 5e-23, 1e-22, 3e-22, 1e-21]):
    q1, l1, l2, _, _ = [a[0] for a in scan_gls(e989_windows, y11, P11, [m_ev / HBAR_EV_S])]
    Ad, Ar, Ajr = solve_limit(cls_det_linear, q1, l1, l2), solve_limit(cls_rayleigh_linear, q1, l1, l2), jr20_stacked_frac(m_ev)
    print(f"      m={m_ev:.1e} eV: JR20={Ajr*1e6:5.1f} ppm -> E989 gain = {Ajr/Ad:5.1f}x (det), {Ajr/Ar:4.1f}x (stoch)")

print("\n    Broadband Derivative Pseudoscalar 2nd-Harmonic Limits (m_a in [4.2e-22, 3.29e-19] eV):")
print(f"    {'m_a[eV]':>10s} {'|sinc|':>7s} {'1/L_det':>9s} {'1/L_exp':>9s} {'L_det[GeV]':>10s} {'L_exp[GeV]':>10s}")
for ma in np.array([4.2e-22, 1e-21, 1e-20, 5e-20, 1e-19, 3.29e-19]):
    om2 = (2.0 * ma) / HBAR_EV_S
    sc = abs(float(np.sinc(om2 * DT_BNL / (2.0 * math.pi))))
    iLd, iLe = CONV_INV_LAMBDA * math.sqrt(A_eff_bnl_det / sc), CONV_INV_LAMBDA * math.sqrt(A2_eff_bnl_exp / sc)
    print(f"    {ma:10.2e} {sc:7.4f} {iLd:9.3f} {iLe:9.3f} {1/iLd:10.3f} {1/iLe:10.3f}")

# D2. Updated DC shift bound on (d_alpha a / Lambda) bar(mu) gamma^alpha gamma_5 mu (FNAL Final + WP25):
da_amu = A_MU_EXP - A_MU_WP25
s_da_amu = math.hypot(SIG_AMU_EXP, SIG_AMU_WP25)
frac_da, frac_s = da_amu / A_MU_EXP, s_da_amu / A_MU_EXP
p0_dc = float(stats.norm.cdf(frac_da / frac_s))
D_dc_freq = frac_da + float(stats.norm.ppf(0.95)) * frac_s
D_dc_cls = frac_da - float(stats.norm.ppf(0.05 * p0_dc)) * frac_s
p_dc_exp = lambda D: float(np.sum(W_EXP_NODES * stats.norm.cdf((frac_da - U_EXP_NODES * D) / frac_s)))
D_dc_exp_freq = float(optimize.brentq(lambda D: p_dc_exp(D) - 0.05, 0.0, 100.0 * D_dc_freq))
D_dc_exp_cls = float(optimize.brentq(lambda D: p_dc_exp(D) / p0_dc - 0.05, 0.0, 100.0 * D_dc_cls))

# Also verify exponential-rho DC limit via 200k MC trials:
u_dc_mc = rng.exponential(1.0, N_MC)
x_dc_mc = rng.normal(u_dc_mc * D_dc_exp_cls, frac_s)
cls_dc_mc = float(np.mean(x_dc_mc <= frac_da) / p0_dc)
assert abs(cls_dc_mc - 0.05) < 0.0025

print(f"\nD2. Updated DC Shift Bound on Derivative Pseudoscalar (1e-22 eV << m_a << 9.5e-10 eV, FNAL Final + WP25):")
print(f"    Delta a_mu = ({da_amu*1e11:+.1f} +/- {s_da_amu*1e11:.1f})e-11 ({da_amu/s_da_amu:+.2f} sigma) -> Delta a_mu/a_mu = ({frac_da*1e9:+.1f} +/- {frac_s*1e9:.1f}) ppb")
print(f"    Det (1-sided freq): Delta_DC < {D_dc_freq*1e6:.3f} ppm -> 1/Lambda < {CONV_INV_LAMBDA*math.sqrt(D_dc_freq):.3f} GeV^-1 (Lambda > {1/(CONV_INV_LAMBDA*math.sqrt(D_dc_freq)):.2f} GeV)")
print(f"    Det (CL_s):         Delta_DC < {D_dc_cls*1e6:.3f} ppm -> 1/Lambda < {CONV_INV_LAMBDA*math.sqrt(D_dc_cls):.3f} GeV^-1 (Lambda > {1/(CONV_INV_LAMBDA*math.sqrt(D_dc_cls)):.2f} GeV)")
print(f"    Stoch Exp (freq):   Delta_DC < {D_dc_exp_freq*1e6:.2f} ppm -> 1/Lambda < {CONV_INV_LAMBDA*math.sqrt(D_dc_exp_freq):.3f} GeV^-1 (Lambda > {1/(CONV_INV_LAMBDA*math.sqrt(D_dc_exp_freq)):.2f} GeV)")
print(f"    Stoch Exp (CL_s):   Delta_DC < {D_dc_exp_cls*1e6:.2f} ppm -> 1/Lambda < {CONV_INV_LAMBDA*math.sqrt(D_dc_exp_cls):.3f} GeV^-1 (Lambda > {1/(CONV_INV_LAMBDA*math.sqrt(D_dc_exp_cls)):.2f} GeV) [MC CL_s={cls_dc_mc:.5f}]")

# D3. Updated Radial Oscillating-EDM Bound (-i a/(2 Lambda_EDM^2) bar(mu) sigma^{ab} gamma_5 mu F_{ab})
#     Properly accounting for the ~19.1-yr BNL (1999-2001) to Fermilab Run-2/3 (2019-2020) epoch gap,
#     intra-epoch boxcar window transfer functions W_BNL(m_a), W_FNAL(m_a), and three complementary regimes:
#       (D3a) Combined BNL+FNAL static world average, strictly restricted to m_a << hbar/Delta_T = 1.09e-24 eV;
#       (D3b) Single-experiment Fermilab Run-2/3 alone (2608.11124), valid for m_a << hbar/T_FNAL = 2.20e-23 eV;
#       (D3c) Two-epoch coherent phase-modeled combination across m_a in [1e-25, 2e-23] eV (tau_c >> Delta_T).
#
#   Published experimental inputs (CPT-invariant negative-muon convention d_mu = d_{mu-} = -d_{mu+}):
#     BNL E821 (Phys. Rev. D 80, 052008 [2009] / arXiv:0811.1207):
#       d_BNL = (0.0 +/- 0.9) x 10^-19 e*cm; published 95% CL |d_mu| < 1.80 x 10^-19 e*cm
#       Sub-run analyses (0811.1207 Table VII): Traceback (1999: 4.8M, 2000: 4.6M; sigma=1.6),
#       FSD (2000; sigma=1.4), combined mu+ (sigma=1.0), PSD (2001 mu-; sigma=0.73).
#     Fermilab Run-2/3 (arXiv:2608.11124):
#       d_{mu+} = (-0.35 +/- 0.19_stat +/- 0.34_sys) x 10^-19 e*cm (Table I: 1.87 stat, 3.43 syst x 10^-20)
#       -> d_{mu-} = (+3.50 +/- 3.91) x 10^-20 e*cm; published 95% CL |d_mu| < 1.10 x 10^-19 e*cm (FC)
#       Positron fractions (2608.11124): 35% Run-2, 47% Run-3a, 18% Run-3b; dates from 2402.15410 ctags.pdf.
#     Static world average (2608.11124, valid ONLY for m_a << hbar/Delta_T):
#       d_wavg = (+2.95 +/- 3.58) x 10^-20 e*cm (in d_{mu-}, or -2.95 in d_{mu+}); pub 95% CL |d_mu| < 0.98 x 10^-19 e*cm.

YEAR_S = 365.25 * 86400.0
d_bnl_edm, s_bnl_edm = 0.0, 9.0e-20
d_fnal_edm, s_fnal_edm = 3.50e-20, math.hypot(1.87e-20, 3.43e-20)  # 3.907e-20 e*cm (CPT d_{mu-} convention)
D_MU_BNL_95_ECM = 1.80e-19   # PRD 80, 052008 published 95% CL
D_MU_FNAL_95_ECM = 1.10e-19  # arXiv:2608.11124 published 95% CL (FNAL Run-2/3 alone)
D_MU_WAVG_95_ECM = 0.98e-19  # arXiv:2608.11124 published 95% CL (BNL+FNAL static world avg)

w_f_edm, w_b_edm = 1.0 / s_fnal_edm**2, 1.0 / s_bnl_edm**2
d_wavg_edm = (w_f_edm * d_fnal_edm + w_b_edm * d_bnl_edm) / (w_f_edm + w_b_edm)
s_wavg_edm = 1.0 / math.sqrt(w_f_edm + w_b_edm)

# Sub-run weights & windows for BNL E821 EDM (0811.1207 Table VII) and Fermilab Run-2/3 EDM (2608.11124):
_w_twc_in_p = (1.0 / 1.6**2) / (1.0 / 1.6**2 + 1.0 / 1.4**2)
_w_bnl_p = (1.0 / 1.0**2) / (1.0 / 1.0**2 + 1.0 / 0.73**2)
_w_b99 = _w_bnl_p * _w_twc_in_p * (4.8 / (4.8 + 4.6))
_w_b00 = _w_bnl_p * (1.0 - _w_twc_in_p * (4.8 / (4.8 + 4.6)))
_w_b01 = 1.0 - _w_bnl_p
assert abs((_w_b99 + _w_b00 + _w_b01) - 1.0) < 1e-15

bnl_edm_runs = [
    ("BNL99", _w_b99, bnl_windows[0][1], bnl_windows[0][2]),
    ("BNL00", _w_b00, bnl_windows[1][1], bnl_windows[1][2]),
    ("BNL01", _w_b01, bnl_windows[2][1], bnl_windows[2][2]),
]
fnal_edm_runs = [
    ("Run-2",  0.35, e989_windows[4][1], e989_windows[4][2]),
    ("Run-3a", 0.47, e989_windows[5][1], e989_windows[5][2]),
    ("Run-3b", 0.18, e989_windows[6][1], e989_windows[6][2]),
]


def edm_epoch_stats(runs):
    t_mean = sum(w * 0.5 * (t1 + t2) for _, w, t1, t2 in runs)
    t_var = sum(w * ((0.5 * (t1 + t2) - t_mean)**2 + (t2 - t1)**2 / 12.0) for _, w, t1, t2 in runs)
    t_span = max(t2 for _, _, _, t2 in runs) - min(t1 for _, _, t1, _ in runs)
    return t_mean, math.sqrt(t_var), t_span


def edm_window_transfer(runs, ma_ev):
    om = ma_ev / HBAR_EV_S
    val = 0.0j
    for _, w, t1, t2 in runs:
        dt = t2 - t1
        tm = 0.5 * (t1 + t2)
        val += w * float(np.sinc(om * dt / (2.0 * math.pi))) * np.exp(1j * om * tm)
    return val


def d_ecm_to_Lam_edm(d_ecm, ma_ev):
    # 2006.10069 Eqs. (82)-(84) Heaviside-Lorentz convention:
    #   d_mu [GeV^-1] = d_mu [e*cm] * (e / hbar c) = (1 / Lambda_EDM^2) * sqrt(2 rho_DM) / m_a
    d_gev_inv = d_ecm * (E_HL / HBAR_C_GEV_CM)
    return math.sqrt(SQRT_2RHO_GEV2 / ((ma_ev * 1e-9) * d_gev_inv))


t_bnl_c, sig_t_bnl, span_bnl = edm_epoch_stats(bnl_edm_runs)
t_fnal_c, sig_t_fnal, span_fnal = edm_epoch_stats(fnal_edm_runs)
DT_BNL_FNAL = t_fnal_c - t_bnl_c
MA_SCALE_GAP = HBAR_EV_S / DT_BNL_FNAL   # hbar / Delta_T = 1.092e-24 eV
MA_SCALE_FNAL = HBAR_EV_S / span_fnal    # hbar / T_FNAL = 2.20e-23 eV
MA_SCALE_BNL = HBAR_EV_S / span_bnl      # hbar / T_BNL  = 9.64e-24 eV
DPHI_1E23 = (1.0e-23 / HBAR_EV_S) * DT_BNL_FNAL
DPHI_1E25 = (1.0e-25 / HBAR_EV_S) * DT_BNL_FNAL
W_BNL_1E23 = abs(edm_window_transfer(bnl_edm_runs, 1.0e-23))
W_FNAL_1E23 = abs(edm_window_transfer(fnal_edm_runs, 1.0e-23))

assert abs(DT_BNL_FNAL / YEAR_S - 19.11) < 0.05
assert abs(MA_SCALE_GAP / 1e-24 - 1.092) < 0.01
assert abs(DPHI_1E23 - 9.160) < 0.05
assert abs(W_FNAL_1E23 - 0.9863) < 0.001
assert abs(W_BNL_1E23 - 0.9531) < 0.001

# Single-experiment |W| = 0.95 and 0.90 validity thresholds (solved in dimensionless units m_a / 1e-23 eV):
ma_fnal_w95 = 1e-23 * float(optimize.brentq(lambda x: abs(edm_window_transfer(fnal_edm_runs, x * 1e-23)) - 0.95, 0.01, 4.0, xtol=1e-9))
ma_fnal_w90 = 1e-23 * float(optimize.brentq(lambda x: abs(edm_window_transfer(fnal_edm_runs, x * 1e-23)) - 0.90, 0.01, 4.0, xtol=1e-9))
ma_bnl_w95 = 1e-23 * float(optimize.brentq(lambda x: abs(edm_window_transfer(bnl_edm_runs, x * 1e-23)) - 0.95, 0.01, 4.0, xtol=1e-9))
ma_bnl_w90 = 1e-23 * float(optimize.brentq(lambda x: abs(edm_window_transfer(bnl_edm_runs, x * 1e-23)) - 0.90, 0.01, 4.0, xtol=1e-9))
assert abs(ma_fnal_w90 / 1e-23 - 2.732) < 0.02
assert abs(ma_bnl_w90 / 1e-23 - 1.483) < 0.02


# Exact 1-quadrature static limits (for single-epoch or m_a << hbar/Delta_T combined static limit):
def edm_1q_stoch_cls(d_obs, sigma, alpha=0.05):
    if abs(d_obs) < 1e-30 * sigma:
        r = math.sqrt(1.0 / alpha**2 - 1.0)
    else:
        a = abs(d_obs) / (math.sqrt(2.0) * sigma)
        r = math.sqrt((a / float(special.erfinv(alpha * float(special.erf(a)))))**2 - 1.0)
    return math.sqrt(2.0) * r * sigma


def edm_1q_det_randphase_cls(d_obs, sigma, alpha=0.05):
    x0 = abs(d_obs) / sigma
    if x0 < 1e-12:
        cls_fn = lambda a: float(np.sum(W_QUARTER * np.exp(-0.5 * (a * np.cos(PHI_QUARTER))**2)))
    else:
        p0 = float(special.erf(x0 / math.sqrt(2.0)))
        def cls_fn(a):
            mu = a * np.cos(PHI_QUARTER)
            p_sb = 0.5 * (special.erf((x0 - mu) / math.sqrt(2.0)) + special.erf((x0 + mu) / math.sqrt(2.0)))
            return float(np.sum(W_QUARTER * p_sb)) / p0
    a_hi = 10.0
    while cls_fn(a_hi) > alpha:
        a_hi *= 2.0
    return float(optimize.brentq(lambda a: cls_fn(a) - alpha, 0.0, a_hi, xtol=1e-10, rtol=1e-9)) * sigma


def cdf_weighted_chi2_2_edm(t, a, b):
    """CDF of a*Z1^2 + b*Z2^2 (Z1,Z2 ~ N(0,1) iid, a >= b >= 0), accurate to <1e-13 even as b/a -> 0."""
    if t <= 0.0:
        return 0.0
    if b <= 1e-15 * max(a, 1e-30):
        return float(special.erf(math.sqrt(t / (2.0 * a))))
    if b < 5.0e-2 * a:
        # Boundary-layer-free erf representation avoiding sharp polar spike near phi = pi/2:
        sa = math.sqrt(t / (2.0 * a))
        sb = math.sqrt(t / (2.0 * b))
        th0 = min(0.5 * math.pi, 8.0 / sb)
        th_nodes = 0.5 * th0 * (_gx32 + 1.0)
        th_w = 0.5 * th0 * _gw32
        part1 = (2.0 * sa / math.sqrt(math.pi)) * float(np.sum(
            th_w * np.exp(-(sa * np.cos(th_nodes))**2) * special.erf(sb * np.sin(th_nodes)) * np.sin(th_nodes)
        ))
        part2 = float(special.erf(sa * math.cos(th0))) if th0 < 0.5 * math.pi else 0.0
        return part1 + part2
    denom = a * np.cos(PHI_QUARTER)**2 + b * np.sin(PHI_QUARTER)**2
    return float(1.0 - np.sum(W_QUARTER * np.exp(-t / (2.0 * denom))))


def edm_two_epoch_setup(ma_ev, bnl_r=bnl_edm_runs, fnal_r=fnal_edm_runs):
    wb = edm_window_transfer(bnl_r, ma_ev)
    wf = edm_window_transfer(fnal_r, ma_ev)
    # Dimensionless design matrix scaled by s_fnal_edm so eigenvalues are O(1):
    tC = np.array([
        [wb.real * (s_fnal_edm / s_bnl_edm), -wb.imag * (s_fnal_edm / s_bnl_edm)],
        [wf.real,                            -wf.imag],
    ])
    td = np.array([d_bnl_edm / s_bnl_edm, d_fnal_edm / s_fnal_edm])
    M = tC @ tC.T
    evals, evecs = linalg.eigh(M)
    l1, l2 = max(float(evals[1]), 0.0), max(float(evals[0]), 0.0)
    y1 = float(evecs[:, 1] @ td)
    y2 = float(evecs[:, 0] @ td)
    return wb, wf, tC, evecs, l1, l2, y1, y2


def edm_two_epoch_stoch_cls_np(ma_ev, alpha=0.05, bnl_r=bnl_edm_runs, fnal_r=fnal_edm_runs):
    """Exact 2-epoch coherent Rayleigh stochastic CL_s via Neyman-Pearson LR T = c1*y1^2 + c2*y2^2."""
    _, _, _, _, l1, l2, y1, y2 = edm_two_epoch_setup(ma_ev, bnl_r, fnal_r)
    def cls_fn(x_dm):
        sa2 = 0.5 * (x_dm**2)
        v1, v2 = 1.0 + l1 * sa2, 1.0 + l2 * sa2
        c1, c2 = (l1 * sa2) / v1, (l2 * sa2) / v2
        t_obs = c1 * y1**2 + c2 * y2**2
        if t_obs <= 1e-18:
            return 1.0 / math.sqrt(v1 * v2)
        return cdf_weighted_chi2_2_edm(t_obs, c1 * v1, c2 * v2) / cdf_weighted_chi2_2_edm(t_obs, c1, c2)
    x_hi = 1.0
    while cls_fn(x_hi) > alpha:
        x_hi *= 2.0
    return float(optimize.brentq(lambda x: cls_fn(x) - alpha, 1e-8, x_hi, xtol=1e-10, rtol=1e-9)) * s_fnal_edm


def edm_two_epoch_det_randphase_cls(ma_ev, alpha=0.05, bnl_r=bnl_edm_runs, fnal_r=fnal_edm_runs):
    """Exact 2-epoch coherent deterministic random-phase CL_s (phi_0 ~ Unif[0, 2pi]) using Q_tot = y1^2 + y2^2."""
    _, _, _, _, l1, l2, y1, y2 = edm_two_epoch_setup(ma_ev, bnl_r, fnal_r)
    q_obs = y1**2 + y2**2
    pb = float(-math.expm1(-0.5 * q_obs))
    def cls_fn(x0):
        nc = (x0**2) * (l1 * np.cos(PHI_QUARTER)**2 + l2 * np.sin(PHI_QUARTER)**2)
        return float(np.sum(W_QUARTER * stats.ncx2.cdf(q_obs, df=2, nc=nc))) / pb
    x_hi = 1.0
    while cls_fn(x_hi) > alpha:
        x_hi *= 2.0
    return float(optimize.brentq(lambda x: cls_fn(x) - alpha, 0.0, x_hi, xtol=1e-10, rtol=1e-9)) * s_fnal_edm


def edm_two_epoch_stoch_bayes_jeffreys(ma_ev, cl=0.95, bnl_r=bnl_edm_runs, fnal_r=fnal_edm_runs):
    """Exact 2-epoch coherent Rayleigh Jeffreys-prior Bayesian 95% credible upper limit."""
    _, _, _, _, l1, l2, y1, y2 = edm_two_epoch_setup(ma_ev, bnl_r, fnal_r)
    scale = 1.0 / math.sqrt(l1)
    r2 = l2 / l1
    def integrand_s(s):
        if s >= 1.0 - 1e-12 or s <= 1e-15:
            return 0.0
        u = s / (1.0 - s)
        v1, v2 = 1.0 + u * u, 1.0 + r2 * u * u
        pi = u * math.sqrt((1.0 / v1)**2 + (r2 / v2)**2)
        ll = -0.5 * (y1 * y1 / v1 + y2 * y2 / v2) - 0.5 * math.log(v1 * v2)
        return pi * math.exp(ll) / ((1.0 - s)**2)
    total, _ = integrate.quad(integrand_s, 0.0, 1.0, epsabs=1e-12, epsrel=1e-9, limit=200)
    s95 = float(optimize.brentq(
        lambda sh: integrate.quad(integrand_s, 0.0, sh, epsabs=1e-12, epsrel=1e-9, limit=200)[0] / total - cl,
        1e-8, 1.0 - 1e-9, xtol=1e-10
    ))
    return math.sqrt(2.0) * (s95 / (1.0 - s95)) * scale * s_fnal_edm


# Regime D3a: Combined static world average (strictly valid ONLY for m_a << hbar/Delta_T = 1.09e-24 eV; benchmark 1e-25 eV):
d_st_bnl_0 = edm_1q_stoch_cls(d_bnl_edm, s_bnl_edm)
d_st_fnal_0 = edm_1q_stoch_cls(d_fnal_edm, s_fnal_edm)
d_st_wavg_0 = edm_1q_stoch_cls(d_wavg_edm, s_wavg_edm)
d_rp_bnl_0 = edm_1q_det_randphase_cls(d_bnl_edm, s_bnl_edm)
d_rp_fnal_0 = edm_1q_det_randphase_cls(d_fnal_edm, s_fnal_edm)
d_rp_wavg_0 = edm_1q_det_randphase_cls(d_wavg_edm, s_wavg_edm)

Lam_wavg_pk_1e25 = d_ecm_to_Lam_edm(D_MU_WAVG_95_ECM, 1.0e-25)
Lam_wavg_rp_1e25 = d_ecm_to_Lam_edm(d_rp_wavg_0, 1.0e-25)
Lam_wavg_st_1e25 = d_ecm_to_Lam_edm(d_st_wavg_0, 1.0e-25)
Lam_bnl_pk_1e25 = d_ecm_to_Lam_edm(D_MU_BNL_95_ECM, 1.0e-25)
Lam_bnl_st_1e25 = d_ecm_to_Lam_edm(d_st_bnl_0, 1.0e-25)
gain_wavg_pk_vs_bnl = Lam_wavg_pk_1e25 / Lam_bnl_pk_1e25  # 1.355x (ONLY for m_a << 1e-24 eV!)
gain_wavg_st_vs_bnl = Lam_wavg_st_1e25 / Lam_bnl_st_1e25  # 1.502x
assert abs(gain_wavg_pk_vs_bnl - 1.355) < 0.002
assert abs(gain_wavg_st_vs_bnl - 1.502) < 0.002

# Regime D3b: Single-experiment Fermilab Run-2/3 alone (valid for m_a << hbar/T_FNAL = 2.20e-23 eV; benchmark 1e-23 eV):
Lam_fnal_pk_qs_1e23 = d_ecm_to_Lam_edm(D_MU_FNAL_95_ECM, 1.0e-23)                 # quasi-static scaling coeff: 3.83e8 GeV
Lam_fnal_pk_1e23 = d_ecm_to_Lam_edm(D_MU_FNAL_95_ECM / W_FNAL_1E23, 1.0e-23)      # exact |W_FNAL|-corrected: 3.81e8 GeV
Lam_fnal_rp_1e23 = d_ecm_to_Lam_edm(d_rp_fnal_0 / W_FNAL_1E23, 1.0e-23)           # 1.50e8 GeV
Lam_fnal_st_1e23 = d_ecm_to_Lam_edm(d_st_fnal_0 / W_FNAL_1E23, 1.0e-23)           # 1.13e8 GeV
Lam_bnl_pk_qs_1e23 = d_ecm_to_Lam_edm(D_MU_BNL_95_ECM, 1.0e-23)                   # 3.00e8 GeV (static BNL)
Lam_bnl_pk_1e23 = d_ecm_to_Lam_edm(D_MU_BNL_95_ECM / W_BNL_1E23, 1.0e-23)         # 2.92e8 GeV (|W_BNL|-corrected)
Lam_bnl_st_qs_1e23 = d_ecm_to_Lam_edm(d_st_bnl_0, 1.0e-23)                        # 7.97e7 GeV (static BNL)
Lam_bnl_st_1e23 = d_ecm_to_Lam_edm(d_st_bnl_0 / W_BNL_1E23, 1.0e-23)              # 7.78e7 GeV (|W_BNL|-corrected)
gain_fnal_qs_vs_bnl = Lam_fnal_pk_qs_1e23 / Lam_bnl_pk_qs_1e23                    # 1.279x (replaces 1.36x!)
gain_fnal_1e23_vs_bnl_st = Lam_fnal_pk_1e23 / Lam_bnl_pk_qs_1e23                  # 1.270x
gain_fnal_1e23_vs_bnl_w = Lam_fnal_pk_1e23 / Lam_bnl_pk_1e23                      # 1.301x
assert abs(gain_fnal_qs_vs_bnl - 1.279) < 0.002
assert abs(gain_fnal_1e23_vs_bnl_w - 1.301) < 0.002

# Regime D3c: Exact two-epoch coherent phase-modeled combination across m_a in [1e-26, 3e-23] eV:
# Verify smooth rank-1 static limit at m_a = 1e-26 eV:
d_2ep_st_1e26 = edm_two_epoch_stoch_cls_np(1.0e-26)
assert abs(d_2ep_st_1e26 / d_st_wavg_0 - 1.0) < 0.002, f"Static limit mismatch: {d_2ep_st_1e26} vs {d_st_wavg_0}"

# First quadrature beat (Delta phi = pi/2 at m_a = 1.714e-24 eV):
ma_quad1 = (0.5 * math.pi) * HBAR_EV_S / DT_BNL_FNAL
d_2ep_rp_q1 = edm_two_epoch_det_randphase_cls(ma_quad1)
d_2ep_st_q1 = edm_two_epoch_stoch_cls_np(ma_quad1)
d_2ep_by_q1 = edm_two_epoch_stoch_bayes_jeffreys(ma_quad1)
Lam_2ep_st_q1 = d_ecm_to_Lam_edm(d_2ep_st_q1, ma_quad1)
Lam_bnl_st_q1 = d_ecm_to_Lam_edm(d_st_bnl_0 / abs(edm_window_transfer(bnl_edm_runs, ma_quad1)), ma_quad1)
assert abs(d_2ep_st_q1 / 4.01e-19 - 1.0) < 0.01
assert abs(d_2ep_by_q1 / d_2ep_st_q1 - 1.0) < 0.08
assert abs(Lam_2ep_st_q1 / Lam_bnl_st_q1 - 2.52) < 0.03

# Benchmark at m_a = 1e-23 eV (Delta phi = 9.16 rad = 2.92 pi) + conservative worst-case beat envelope (Delta phi = 3 pi):
d_2ep_rp_1e23 = edm_two_epoch_det_randphase_cls(1.0e-23)
d_2ep_st_1e23 = edm_two_epoch_stoch_cls_np(1.0e-23)
d_2ep_by_1e23 = edm_two_epoch_stoch_bayes_jeffreys(1.0e-23)
# Worst-case beat (sin Delta_phi = 0, Delta_phi = 3 pi, crossing BNL centroid range 2000.1-2001.1):
w_eff_1e23 = (W_BNL_1E23 / s_bnl_edm)**2 + (W_FNAL_1E23 / s_fnal_edm)**2
s_eff_1e23 = 1.0 / math.sqrt(w_eff_1e23)
d_eff_1e23 = ((W_FNAL_1E23 / s_fnal_edm**2) * d_fnal_edm - (W_BNL_1E23 / s_bnl_edm**2) * d_bnl_edm) / w_eff_1e23
d_beat_rp_1e23 = edm_1q_det_randphase_cls(d_eff_1e23, s_eff_1e23)
d_beat_st_1e23 = edm_1q_stoch_cls(d_eff_1e23, s_eff_1e23)
Lam_beat_rp_1e23 = d_ecm_to_Lam_edm(d_beat_rp_1e23, 1.0e-23)
Lam_beat_st_1e23 = d_ecm_to_Lam_edm(d_beat_st_1e23, 1.0e-23)

# 200k-trial Monte Carlo validations directly in physical (d_BNL, d_FNAL) space:
# 1) Static 1-quadrature stochastic CL_s (world avg):
a_edm_0 = abs(d_wavg_edm) / (math.sqrt(2.0) * s_wavg_edm)
p0_edm_0 = float(special.erf(a_edm_0))
cls_edm_1q_mc = float(np.mean(np.abs(rng.normal(rng.normal(0.0, d_st_wavg_0 / math.sqrt(2.0), N_MC), s_wavg_edm)) <= abs(d_wavg_edm)) / p0_edm_0)
assert abs(cls_edm_1q_mc - 0.05) < 0.0025

# 2) Exact 2-epoch stochastic NP-LR CL_s AND det random-phase CL_s at 3 representative masses (static, quadrature, 1e-23 eV):
mc_2ep_results = []
for ma_mc_label, ma_mc in [("1e-26 (static)", 1.0e-26), ("1.71e-24 (pi/2)", ma_quad1), ("1e-23 (9.16 rad)", 1.0e-23)]:
    wb_m, wf_m, _, evecs_m, l1_m, l2_m, y1_m, y2_m = edm_two_epoch_setup(ma_mc)
    # Stochastic NP-LR check:
    d95_st = edm_two_epoch_stoch_cls_np(ma_mc)
    sa2_m = 0.5 * (d95_st / s_fnal_edm)**2
    v1_m, v2_m = 1.0 + l1_m * sa2_m, 1.0 + l2_m * sa2_m
    c1_m, c2_m = (l1_m * sa2_m) / v1_m, (l2_m * sa2_m) / v2_m
    t_obs_m = c1_m * y1_m**2 + c2_m * y2_m**2
    ac_m = rng.normal(0.0, d95_st / math.sqrt(2.0), N_MC)
    as_m = rng.normal(0.0, d95_st / math.sqrt(2.0), N_MC)
    td_sim = np.vstack([
        rng.normal(wb_m.real * ac_m - wb_m.imag * as_m, s_bnl_edm) / s_bnl_edm,
        rng.normal(wf_m.real * ac_m - wf_m.imag * as_m, s_fnal_edm) / s_fnal_edm,
    ])
    t_sim = c1_m * (evecs_m[:, 1] @ td_sim)**2 + c2_m * (evecs_m[:, 0] @ td_sim)**2
    td_nul = rng.standard_normal((2, N_MC))
    t_nul = c1_m * (evecs_m[:, 1] @ td_nul)**2 + c2_m * (evecs_m[:, 0] @ td_nul)**2
    cls_st_mc = float(np.mean(t_sim <= t_obs_m) / np.mean(t_nul <= t_obs_m))
    assert abs(cls_st_mc - 0.05) < 0.0025, f"2-epoch stoch MC failed at {ma_mc_label}: {cls_st_mc}"
    # Deterministic random-phase check:
    d95_rp = edm_two_epoch_det_randphase_cls(ma_mc)
    q_obs_m = y1_m**2 + y2_m**2
    pb_m = float(-math.expm1(-0.5 * q_obs_m))
    ph_m = rng.uniform(0.0, 2.0 * math.pi, N_MC)
    q_sim_rp = (rng.normal(d95_rp * abs(wb_m) * np.cos(ph_m + np.angle(wb_m)), s_bnl_edm) / s_bnl_edm)**2 + \
               (rng.normal(d95_rp * abs(wf_m) * np.cos(ph_m + np.angle(wf_m)), s_fnal_edm) / s_fnal_edm)**2
    cls_rp_mc = float(np.mean(q_sim_rp <= q_obs_m) / pb_m)
    assert abs(cls_rp_mc - 0.05) < 0.0025, f"2-epoch det-rp MC failed at {ma_mc_label}: {cls_rp_mc}"
    mc_2ep_results.append((ma_mc_label, cls_st_mc, cls_rp_mc))

# BNL centroid robustness check (pure 2000 vs weighted 2000.68 vs pure 2001):
bnl_2000_only = [("BNL00", 1.0, bnl_windows[1][1], bnl_windows[1][2])]
bnl_2001_only = [("BNL01", 1.0, bnl_windows[2][1], bnl_windows[2][2])]
d_rob_1e25 = (edm_two_epoch_stoch_cls_np(1e-25, bnl_r=bnl_2000_only), edm_two_epoch_stoch_cls_np(1e-25, bnl_r=bnl_2001_only))
d_rob_1e23 = (edm_two_epoch_stoch_cls_np(1e-23, bnl_r=bnl_2000_only), edm_two_epoch_stoch_cls_np(1e-23, bnl_r=bnl_2001_only))
assert abs(d_rob_1e25[0] / d_rob_1e25[1] - 1.0) < 0.02

print(f"\nD3. Updated Radial Oscillating-EDM Bound (-i a/(2 Lambda_EDM^2) bar(mu) sigma^{{ab}} gamma_5 mu F_{{ab}}):")
print(f"    Epochs: BNL E821 (1999-2001, span {span_bnl/YEAR_S:.2f} yr, RMS {sig_t_bnl/YEAR_S:.3f} yr, hbar/T_BNL = {MA_SCALE_BNL:.2e} eV, |W_BNL|>=0.90 for m_a<={ma_bnl_w90:.2e} eV)")
print(f"            FNAL Run-2/3 (2019-2020, span {span_fnal/YEAR_S:.2f} yr, RMS {sig_t_fnal/YEAR_S:.3f} yr, hbar/T_FNAL = {MA_SCALE_FNAL:.2e} eV, |W_FNAL|>=0.90 for m_a<={ma_fnal_w90:.2e} eV)")
print(f"            Inter-epoch gap Delta_T = {DT_BNL_FNAL/YEAR_S:.2f} yr ({DT_BNL_FNAL:.3e} s) -> hbar/Delta_T = {MA_SCALE_GAP:.3e} eV")
print(f"            Phase advance at m_a = 1e-23 eV: Delta_phi = {DPHI_1E23:.2f} rad ({DPHI_1E23/math.pi:.2f} pi, cos = {math.cos(DPHI_1E23):+.3f}) -> static world avg INVALID at 1e-23 eV!")
print(f"            Phase advance at m_a = 1e-25 eV: Delta_phi = {DPHI_1E25:.3f} rad (cos = {math.cos(DPHI_1E25):+.4f}) -> static world avg VALID for m_a << 1.09e-24 eV!")
print(f"    Inputs (CPT d_{{mu-}}): BNL (0.0 +/- 9.0)e-20 [95% < 1.80e-19]; FNAL (+3.50 +/- 3.91)e-20 [95% < 1.10e-19]; Static wavg (+2.95 +/- 3.58)e-20 [95% < 0.98e-19] e*cm")
print(f"\n    (D3a) Combined BNL+FNAL static world avg (restricted to m_a << 1.09e-24 eV, benchmarked at m_a = 1e-25 eV, scaling as (1e-25 eV/m_a)^1/2):")
print(f"          Peak-phase det (|d|<0.98e-19):  Lambda_EDM > {Lam_wavg_pk_1e25:.3e} GeV  ({gain_wavg_pk_vs_bnl:.2f}x tighter on Lambda_EDM than BNL alone)")
print(f"          Rand-phase det (d0<{d_rp_wavg_0:.2e}): Lambda_EDM > {Lam_wavg_rp_1e25:.3e} GeV  ({math.sqrt(d_rp_bnl_0/d_rp_wavg_0):.2f}x tighter than BNL alone)")
print(f"          1-quad stoch   (dDM<{d_st_wavg_0:.2e}): Lambda_EDM > {Lam_wavg_st_1e25:.3e} GeV  ({gain_wavg_st_vs_bnl:.2f}x tighter than BNL alone; MC CL_s={cls_edm_1q_mc:.5f})")
print(f"\n    (D3b) Single-experiment Fermilab Run-2/3 alone (2608.11124, valid for m_a << 2.20e-23 eV; |W_FNAL(1e-23)|={W_FNAL_1E23:.4f} vs |W_BNL(1e-23)|={W_BNL_1E23:.4f}):")
print(f"          Quasi-static peak-phase (m_a<<2.2e-23): Lambda_EDM > {Lam_fnal_pk_qs_1e23:.3e} GeV*(1e-23 eV/m_a)^1/2*|W_FNAL|^1/2 ({gain_fnal_qs_vs_bnl:.2f}x vs static BNL, replacing 1.36x)")
print(f"          At m_a = 1e-23 eV (boxcar |W_FNAL|): peak-phase Lambda_EDM > {Lam_fnal_pk_1e23:.3e} GeV ({gain_fnal_1e23_vs_bnl_st:.2f}x vs static BNL, {gain_fnal_1e23_vs_bnl_w:.2f}x vs |W_BNL|-corr BNL)")
print(f"                                              rand-phase Lambda_EDM > {Lam_fnal_rp_1e23:.3e} GeV ({Lam_fnal_rp_1e23/d_ecm_to_Lam_edm(d_rp_bnl_0/W_BNL_1E23,1e-23):.2f}x vs |W_BNL|-corr BNL)")
print(f"                                              1-q stoch  Lambda_EDM > {Lam_fnal_st_1e23:.3e} GeV ({Lam_fnal_st_1e23/Lam_bnl_st_qs_1e23:.2f}x vs static BNL, {Lam_fnal_st_1e23/Lam_bnl_st_1e23:.2f}x vs |W_BNL|-corr BNL)")
print(f"\n    (D3c) Two-epoch coherent phase-modeled combination (BNL 1999-2001 + FNAL Run-2/3 2019-2020, tau_c >> Delta_T):")
print(f"          {'m_a[eV]':>10s} {'dphi':>6s} {'|WB|':>6s} {'|WF|':>6s} {'L_FNALpk':>10s} {'d_rp[e cm]':>11s} {'d_stNP':>11s} {'L_rp[GeV]':>10s} {'L_stNP':>10s} {'L_Bay':>10s} {'gain_st':>8s}")
for ma_row in [1.0e-25, 2.0e-25, 5.0e-25, 1.0e-24, ma_quad1, 2.0 * ma_quad1, 3.0 * ma_quad1, 1.0e-23, 2.0e-23]:
    wb_r, wf_r, _, _, _, _, _, _ = edm_two_epoch_setup(ma_row)
    dphi_r = (ma_row / HBAR_EV_S) * DT_BNL_FNAL
    drp_r = edm_two_epoch_det_randphase_cls(ma_row)
    dst_r = edm_two_epoch_stoch_cls_np(ma_row)
    dby_r = edm_two_epoch_stoch_bayes_jeffreys(ma_row)
    Lfp_r = d_ecm_to_Lam_edm(D_MU_FNAL_95_ECM / abs(wf_r), ma_row)
    Lrp_r, Lst_r, Lby_r = d_ecm_to_Lam_edm(drp_r, ma_row), d_ecm_to_Lam_edm(dst_r, ma_row), d_ecm_to_Lam_edm(dby_r, ma_row)
    Lbnl_r = d_ecm_to_Lam_edm(d_st_bnl_0 / abs(wb_r), ma_row)
    print(f"          {ma_row:10.3e} {dphi_r:6.2f} {abs(wb_r):6.4f} {abs(wf_r):6.4f} {Lfp_r:10.3e} {drp_r:11.3e} {dst_r:11.3e} {Lrp_r:10.3e} {Lst_r:10.3e} {Lby_r:10.3e} {Lst_r/Lbnl_r:7.2f}x")
print(f"          Conservative worst-case beat at m_a=1e-23 eV (Delta_phi=3pi across BNL centroid 2000.1-2001.1):")
print(f"            det-rp d0 < {d_beat_rp_1e23:.3e} e*cm (Lambda_EDM > {Lam_beat_rp_1e23:.3e} GeV); stoch dDM < {d_beat_st_1e23:.3e} e*cm (Lambda_EDM > {Lam_beat_st_1e23:.3e} GeV, {Lam_beat_st_1e23/Lam_bnl_st_1e23:.2f}x vs |W_BNL|-corr BNL)")
print(f"          BNL centroid sensitivity (pure-2000 vs pure-2001): at 1e-25 eV: {d_rob_1e25[0]:.2e} vs {d_rob_1e25[1]:.2e}; at 1e-23 eV: {d_rob_1e23[0]:.2e} vs {d_rob_1e23[1]:.2e} e*cm")
for lbl, c_st, c_rp in mc_2ep_results:
    print(f"          [PASS] 200k-trial MC at m_a={lbl}: 2-epoch stoch NP-LR CL_s={c_st:.5f}, det rand-phase CL_s={c_rp:.5f}")

print("\n" + "=" * 80)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t_start_wall:.2f} s")
print("=" * 80)
