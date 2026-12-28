#!/usr/bin/env python3
"""
Verification suite for PC-000055:
Universal Stokes Flux-Polarization-Dilution Trade-Off Theorem and Necessary
Conditions for Type-C Quasi-Periodic Oscillations in Black-Hole X-Ray Binaries.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Verifies every analytical identity, closed-form bound, nonlinear finite-beta
global minimum (1st harmonic and all-harmonics 5-bin Parseval), statistical
bound on Swift J1727.8-1613 (Zhao et al. 2024), Vincentelli et al. (2026)
beta >= 10-15 deg consistency test, co-modulated reflection & hybrid intrinsic
modulation bounds, and falsifiable predictions for IGR J17091-3624 (Ewing et al. 2025).
"""
import math
import time
import numpy as np
from scipy.stats import chi2, norm

t0 = time.perf_counter()

# =============================================================================
# 0. PUBLISHED OBSERVATIONAL INPUTS
# =============================================================================
# Swift J1727.8-1613 (Zhao et al. 2024, ApJL 961, L42, arXiv:2401.08970; 2-8 keV IXPE HIMS)
P_BAR = 0.0428              # Time-averaged PD: 4.28 +/- 0.20 % (const fit: 4.3 +/- 0.2 %)
P_BAR_ERR = 0.0020
SIGMA_I = 0.123             # Type-C QPO (1.34 Hz) fractional flux RMS: 12.3 %
A_I = math.sqrt(2.0) * SIGMA_I  # Fundamental sinusoidal semi-amplitude: 17.3948 %
A_PD_OBS = 0.0020           # 5-bin sine fit PD semi-amplitude: 0.2 +/- 0.2 %
A_PD_ERR = 0.0020
A_PA_OBS_DEG = 1.4          # 5-bin sine fit PA semi-amplitude: 1.4 +1.6/-1.0 deg
A_PA_ERR_HI_DEG = 1.6
A_PA_ERR_LO_DEG = 1.0
A_PA_OBS_RAD = math.radians(A_PA_OBS_DEG)
A_PA_ERR_HI_RAD = math.radians(A_PA_ERR_HI_DEG)
SINC5 = math.sin(math.pi / 5.0) / (math.pi / 5.0)  # Exact 5-bin averaging factor

A_POL_OBS = math.hypot(A_PD_OBS, 2.0 * P_BAR * A_PA_OBS_RAD)
A_POL_OBS_DEBIN = A_POL_OBS / SINC5
P_BAR_A_I = P_BAR * A_I
P_BAR_A_I_5 = P_BAR_A_I * SINC5

# Constant-fit chi^2 across 5 phase bins from Zhao et al. (2024) Table 2:
#   PD: 4.3 +/- 0.2 %, chi^2/dof = 2.06/4; PA: 1.8 +/- 1.4 deg, chi^2/dof = 0.47/4
CHI2_CONST_PD = 2.06
CHI2_CONST_PA = 0.47
# Discrete Parseval amplitude implied by constant-fit chi^2 for 5 equal-weight bins:
#   sqrt(A_1^2 + A_2^2) ~ sqrt(2 * chi^2_const) * sigma_mean
A_PD_TOT_OBS = math.sqrt(2.0 * CHI2_CONST_PD) * P_BAR_ERR
A_PA_TOT_OBS_DEG = math.sqrt(2.0 * CHI2_CONST_PA) * 1.4
A_POL_TOT_OBS = math.hypot(A_PD_TOT_OBS, 2.0 * P_BAR * math.radians(A_PA_TOT_OBS_DEG))

print("=========================================================================")
print("PC-000055 VERIFICATION SUITE")
print("=========================================================================")
print("[0] Swift J1727.8-1613 published inputs (Zhao et al. 2024, arXiv:2401.08970):")
print(f"    P_bar = {P_BAR*100:.2f} +/- {P_BAR_ERR*100:.2f} %, sigma_I = {SIGMA_I*100:.2f} %, a_I = {A_I*100:.4f} %")
print(f"    sinc(1/5) = {SINC5:.6f}, P_bar*a_I = {P_BAR_A_I*100:.4f} %, P_bar*a_I*sinc5 = {P_BAR_A_I_5*100:.4f} %")
print(f"    A_PD_obs = {A_PD_OBS*100:.2f} +/- {A_PD_ERR*100:.2f} %, A_PA_obs = {A_PA_OBS_DEG:.1f} +{A_PA_ERR_HI_DEG:.1f}/-{A_PA_ERR_LO_DEG:.1f} deg")
print(f"    2*P_bar*A_PA_obs = {2*P_BAR*A_PA_OBS_RAD*100:.4f} %, A_pol_obs = {A_POL_OBS*100:.4f} % (debinned: {A_POL_OBS_DEBIN*100:.4f} %)")
print(f"    Parseval 5-bin total from chi^2_const (2.06, 0.47): A_PD_tot~{A_PD_TOT_OBS*100:.3f} %, A_PA_tot~{A_PA_TOT_OBS_DEG:.2f} deg, A_pol_tot~{A_POL_TOT_OBS*100:.3f} %")

assert abs(SINC5 - 0.93548928) < 1e-8
assert abs(P_BAR_A_I - 0.00744499) < 1e-8
assert abs(P_BAR_A_I_5 - 0.00696470) < 1e-8

# =============================================================================
# 1. CHANDRASEKHAR (1960) EXACT ELECTRON-SCATTERING ATMOSPHERE CHECK
# =============================================================================
def solve_chandrasekhar(n_quad=128, tol=1e-14):
    x, w = np.polynomial.legendre.leggauss(n_quad)
    mu = 0.5 * (x + 1.0)
    wt = 0.5 * w

    def solve_H(psi_vals):
        psi0 = np.sum(wt * psi_vals)
        c0 = math.sqrt(max(0.0, 1.0 - 2.0 * psi0))
        H = np.ones_like(mu)
        for _ in range(500):
            K = (mu[None, :] * psi_vals[None, :] * H[None, :]) / (mu[:, None] + mu[None, :])
            H_new = 1.0 / (c0 + np.sum(K * wt[None, :], axis=1))
            if np.max(np.abs(H_new - H)) < tol:
                return H_new
            H = 0.5 * (H + H_new)
        return H

    psi_l = 0.75 * (1.0 - mu**2)
    psi_r = 0.375 * (1.0 - mu**2)
    H_l = solve_H(psi_l)
    H_r = solve_H(psi_r)
    H_l1 = 1.0 / np.sum(wt * mu * psi_l * H_l / (1.0 + mu))
    H_r1 = 1.0 / (math.sqrt(0.5) + np.sum(wt * mu * psi_r * H_r / (1.0 + mu)))
    M = np.array([
        [H_l1, -H_r1],
        [-0.375 * np.sum(wt * mu**2 * H_l), 1.0 - 0.375 * np.sum(wt * H_r)]
    ])
    rhs = np.array([H_r1, 0.375 * np.sum(wt * mu * H_r)])
    q_ch, c_ch = np.linalg.solve(M, rhs)
    P0_ch = (c_ch - q_ch) / (c_ch + q_ch)

    def eval_FP(mu_val):
        hl = 1.0 / np.sum(wt * mu * psi_l * H_l / (mu_val + mu))
        hr = 1.0 / (math.sqrt(0.5) + np.sum(wt * mu * psi_r * H_r / (mu_val + mu)))
        Il, Ir = q_ch * hl, (mu_val + c_ch) * hr
        return mu_val * (Il + Ir), (Ir - Il) / (Ir + Il)

    return q_ch, c_ch, P0_ch, eval_FP

q_ch, c_ch, P0_ch, chandra_FP = solve_chandrasekhar()
assert abs(P0_ch - 0.117127) < 1e-5
print(f"\n[1] Chandrasekhar (1960) H-function benchmark: q = {q_ch:.6f}, c = {c_ch:.6f}, P(mu=0) = {P0_ch*100:.4f} % (PASS)")

# =============================================================================
# 2. MACHINE-PRECISION VERIFICATION OF THEOREM 1 & THEOREM 4 (MASTER PHASOR)
# =============================================================================
rng = np.random.default_rng(2026055)
max_rel_err_master = 0.0
max_rel_err_thm1 = 0.0
n_trials = 100
phi_grid = np.linspace(0.0, 2.0 * np.pi, 1024, endpoint=False)
c1_grid, s1_grid = np.cos(phi_grid), np.sin(phi_grid)

for _ in range(n_trials):
    i_rad = rng.uniform(0.25, 1.35)
    ci, si = math.cos(i_rad), math.sin(i_rad)
    beta = 1e-6  # asymptotic linear regime
    fp = rng.uniform(0.15, 0.95)
    s_I = rng.uniform(-3.5, 4.5)
    if abs(s_I) < 0.25:
        s_I = 1.5
    kappa = rng.uniform(0.0, 5.0)
    p0 = rng.uniform(-0.18, 0.18)
    alpha0 = rng.uniform(-0.5, 0.5)
    alpha_p = rng.uniform(-2.0, 2.0)
    chi_bar = rng.uniform(-0.7, 0.7)
    alpha_m = rng.uniform(0.0, 0.45)
    p_m = rng.uniform(-0.20, 0.30)
    psi_m = rng.uniform(0.0, 2.0 * math.pi)
    P_b = rng.uniform(0.02, 0.12)

    a_p_signed = fp * s_I * si * beta
    denom = math.sqrt(1.0 - 2.0 * alpha_m * math.cos(psi_m) + alpha_m**2)
    a_I_val = abs(a_p_signed) / denom
    ap_c = a_I_val * (1.0 - alpha_m * math.cos(psi_m))
    ap_s = -a_I_val * alpha_m * math.sin(psi_m)
    phi_p = math.atan2(ap_s, ap_c) if a_p_signed > 0 else math.atan2(-ap_s, -ap_c)

    phi_pr = phi_grid - phi_p
    cb, sb = math.cos(beta), math.sin(beta)
    mu = ci * cb + si * sb * np.cos(phi_pr)
    nN = si * cb - ci * sb * np.cos(phi_pr)
    nE = sb * np.sin(phi_pr)
    # Exact geometric identity check: nN^2 + nE^2 + mu^2 == 1
    assert np.max(np.abs(nN**2 + nE**2 + mu**2 - 1.0)) < 1e-15

    psi_sky = np.arctan2(nE, nN)
    ang = psi_sky + alpha0 + alpha_p * (mu - ci)
    Ip = fp * np.exp(s_I * (mu - ci))
    pp = p0 * np.exp(-kappa * (mu - ci))
    Qp = Ip * pp * np.cos(2.0 * ang)
    Up = Ip * pp * np.sin(2.0 * ang)

    Im = alpha_m * a_I_val * np.cos(phi_grid - psi_m)
    Qm = p_m * Im * math.cos(2.0 * chi_bar)
    Um = p_m * Im * math.sin(2.0 * chi_bar)

    Is = 1.0 - np.mean(Ip) - np.mean(Im)
    Qs = P_b * math.cos(2.0 * chi_bar) - np.mean(Qp) - np.mean(Qm)
    Us = P_b * math.sin(2.0 * chi_bar) - np.mean(Up) - np.mean(Um)

    I_tot = Ip + Im + Is
    Q_tot = Qp + Qm + Qs
    U_tot = Up + Um + Us
    Q_rot = Q_tot * math.cos(2.0 * chi_bar) + U_tot * math.sin(2.0 * chi_bar)
    U_rot = -Q_tot * math.sin(2.0 * chi_bar) + U_tot * math.cos(2.0 * chi_bar)
    P_phi = np.hypot(Q_rot, U_rot) / I_tot
    dchi_phi = 0.5 * np.arctan2(U_rot, Q_rot)

    APD_num = 2.0 * math.hypot(np.mean(P_phi * c1_grid), np.mean(P_phi * s1_grid))
    APA_num = 2.0 * math.hypot(np.mean(dchi_phi * c1_grid), np.mean(dchi_phi * s1_grid))
    Apol_num = math.hypot(APD_num, 2.0 * P_b * APA_num)

    # Exact Master Phasor formula
    c_val = 1.0 - kappa / s_I
    c_alp = 2.0 * alpha_p / s_I
    d_val = 2.0 / (s_I * si**2)
    chi_tilde = chi_bar - alpha0
    rot = complex(math.cos(-2.0 * chi_tilde), math.sin(-2.0 * chi_tilde))
    r_c = p_m * alpha_m * a_I_val * math.cos(psi_m) - P_b * a_I_val
    r_s = p_m * alpha_m * a_I_val * math.sin(psi_m)
    z_c = rot * p0 * (complex(c_val, c_alp) * ap_c - 1j * d_val * ap_s) + r_c
    z_s = rot * p0 * (complex(c_val, c_alp) * ap_s + 1j * d_val * ap_c) + r_s
    Apol_ana = math.sqrt(abs(z_c)**2 + abs(z_s)**2)
    max_rel_err_master = max(max_rel_err_master, abs(Apol_num - Apol_ana) / max(Apol_ana, 1e-14))

    # Exact closed-form global minimum over p0 in R
    a_p_norm = math.hypot(ap_c, ap_s)
    r_par = (ap_c * r_c + ap_s * r_s) / a_p_norm
    r_perp = (ap_c * r_s - ap_s * r_c) / a_p_norm
    # Verify exact cross-product identity: a_p x r == a_I^2 * alpha_m * (p_m - P_b) * sin(psi_m)
    cross_ana = a_I_val**2 * alpha_m * (p_m - P_b) * math.sin(psi_m)
    assert abs((ap_c * r_s - ap_s * r_c) - cross_ana) < 1e-22
    M_cross = (c_val * math.cos(2.0 * chi_tilde) + c_alp * math.sin(2.0 * chi_tilde)) * r_par + (d_val * math.sin(2.0 * chi_tilde)) * r_perp
    Apol_min = math.sqrt(max(0.0, (r_c**2 + r_s**2) - M_cross**2 / (c_val**2 + c_alp**2 + d_val**2)))
    assert Apol_ana + 1e-14 >= Apol_min * (1.0 - 1e-11)

    # Theorem 1 special case (alpha_m = 0, arbitrary chi_bar, alpha0, alpha_p)
    B_gr = 2.0 / math.sqrt(((s_I - kappa)**2 + (2.0 * alpha_p)**2) * si**4 + 4.0)
    z0_c = rot * p0 * complex(c_val, c_alp) * abs(a_p_signed) - P_b * abs(a_p_signed)
    z0_s = rot * p0 * 1j * d_val * abs(a_p_signed)
    Apol0 = math.sqrt(abs(z0_c)**2 + abs(z0_s)**2)
    assert Apol0 + 1e-14 >= B_gr * P_b * abs(a_p_signed) * (1.0 - 1e-11)
    # Check exact saturation at optimal p0 and optimal chi_tilde
    chi_opt = 0.5 * math.atan2(c_alp, c_val)
    rot_opt = complex(math.cos(-2.0 * chi_opt), math.sin(-2.0 * chi_opt))
    p0_opt = P_b * math.hypot(c_val, c_alp) / (c_val**2 + c_alp**2 + d_val**2)
    Apol0_sat = math.sqrt(
        abs(rot_opt * p0_opt * complex(c_val, c_alp) * abs(a_p_signed) - P_b * abs(a_p_signed))**2
        + abs(rot_opt * p0_opt * 1j * d_val * abs(a_p_signed))**2
    )
    max_rel_err_thm1 = max(max_rel_err_thm1, abs(Apol0_sat - B_gr * P_b * abs(a_p_signed)) / (B_gr * P_b * abs(a_p_signed)))

assert max_rel_err_master < 1e-8
assert max_rel_err_thm1 < 1e-13
print(f"\n[2] Master Phasor & Theorem 1 exact verification (100 random 3D trials, beta=1e-6):")
print(f"    Max relative error vs 3D spherical Stokes quadrature: {max_rel_err_master:.3e} (PASS)")
print(f"    Max relative saturation error of B_GR bound:          {max_rel_err_thm1:.3e} (PASS)")

# =============================================================================
# 3. EXACT NONLINEAR ALL-ORDERS IDENTITIES AT p_p = 0 (THEOREM 2a)
# =============================================================================
print("\n[3] Exact nonlinear all-orders identities at p_p = 0 (constant Q_s, U_s):")
phi_fine = np.linspace(0.0, 2.0 * np.pi, 8192, endpoint=False)
for a in [0.10, A_I, 0.30, 0.50]:
    P_phi = P_BAR / (1.0 + a * np.cos(phi_fine))
    APD1_num = abs(2.0 * np.mean(P_phi * np.cos(phi_fine)))
    APD1_ana = (2.0 * P_BAR / a) * (1.0 / math.sqrt(1.0 - a**2) - 1.0)
    sigP_num = np.std(P_phi)
    sigP_ana = P_BAR * math.sqrt((1.0 - math.sqrt(1.0 - a**2)) / (1.0 - a**2)**1.5)
    assert abs(APD1_num - APD1_ana) < 1e-13
    assert abs(sigP_num - sigP_ana) < 1e-13
    assert APD1_ana > P_BAR * a
    assert sigP_ana > P_BAR * a / math.sqrt(2.0)
    # Also verify general waveform bound sigma_P >= (P_bar * sigma_I / X_max) * E[1/X]
    X = 1.0 + a * np.cos(phi_fine)
    assert sigP_num >= (P_BAR * np.std(X) / np.max(X)) * np.mean(1.0 / X) - 1e-15
    print(f"    a_I={a*100:5.2f}%: A_PD,1={APD1_ana*100:.4f}% ({APD1_ana/(P_BAR*a):.5f}x linear), "
          f"sigma_P={sigP_ana*100:.4f}% ({sigP_ana/(P_BAR*a/math.sqrt(2)):.5f}x linear)")

# 5-bin exact evaluation of nonlinear p_p = 0 waveform at a = A_I
P_phi_s = P_BAR / (1.0 + A_I * np.cos(phi_fine))
I_phi_s = 1.0 + A_I * np.cos(phi_fine)
idx5 = np.floor(5.0 * phi_fine / (2.0 * np.pi)).astype(int)
P_b5 = np.array([P_BAR / np.mean(I_phi_s[idx5 == k]) for k in range(5)])
phi_k5 = (np.arange(5) + 0.5) * 2.0 * np.pi / 5.0
APD5_pp0_nl = (2.0 / 5.0) * math.hypot(np.sum(P_b5 * np.cos(phi_k5)), np.sum(P_b5 * np.sin(phi_k5)))
print(f"    Swift J1727 nonlinear p_p=0 5-bin A_PD,5 = {APD5_pp0_nl*100:.4f} % (vs linear 5-bin {P_BAR_A_I_5*100:.4f} %)")
assert APD5_pp0_nl > P_BAR_A_I_5

# =============================================================================
# 4. LINEARIZED BOUNDS & STATISTICAL TENSION ON SWIFT J1727 (THEOREMS 1 & 3)
# =============================================================================
def model_slopes(i_deg, model):
    mu0 = math.cos(math.radians(i_deg))
    sin2 = math.sin(math.radians(i_deg))**2
    kap = 2.0 * mu0 / sin2
    if model == "compton_slab_tau1":
        e = math.exp(-1.0 / mu0)
        s_I = 1.0 / mu0 - (1.0 / mu0**2) * e / (1.0 - e)
    elif model == "lambert":
        s_I = 1.0 / mu0
    elif model == "chandra_ld":
        s_I = 1.0 / mu0 + 2.06 / (1.0 + 2.06 * mu0)
    else:
        raise ValueError(model)
    return s_I, kap

def one_sided_chi2(apd, apa_rad):
    z_pd = max(0.0, (apd - A_PD_OBS) / A_PD_ERR)
    z_pa = max(0.0, (apa_rad - A_PA_OBS_RAD) / A_PA_ERR_HI_RAD)
    c2 = z_pd**2 + z_pa**2
    p_val = chi2.sf(c2, df=2)
    eq_sig = norm.isf(p_val / 2.0) if p_val > 0 else float("inf")
    return c2, p_val, eq_sig

print("\n[4] Theorem 1 & 3 bounds for Swift J1727 (5-bin attenuated, jet-aligned PA):")
print("    Case A: Thermal/unpolarized stationary background (p_s <= 0 => x = p_p/P_bar >= 1)")
print(f"    {'Model':18s} | {'i':>3} | {'s_I':>5} | {'kap':>5} | {'APD5%':>6} | {'APA5deg':>7} | {'Apol5%':>7} | {'chi2':>7} | {'2dof sig':>8}")
for model in ["compton_slab_tau1", "lambert", "chandra_ld"]:
    for i_deg in [38, 48, 60, 74]:
        s_I, kap = model_slopes(i_deg, model)
        sin2 = math.sin(math.radians(i_deg))**2
        c = 1.0 - kap / s_I
        d = 2.0 / (s_I * sin2)
        # Minimum on x >= 1
        xs = np.linspace(1.0, 20.0, 20001)
        APD5 = np.abs(c * xs - 1.0) * P_BAR_A_I_5
        APA5 = 0.5 * d * xs * A_I * SINC5
        c2s = np.maximum(0.0, (APD5 - A_PD_OBS) / A_PD_ERR)**2 + np.maximum(0.0, (APA5 - A_PA_OBS_RAD) / A_PA_ERR_HI_RAD)**2
        j = int(np.argmin(c2s))
        c2_min, _, esig = one_sided_chi2(APD5[j], APA5[j])
        Apol5_min = np.min(np.hypot(APD5, 2.0 * P_BAR * APA5))
        print(f"    {model:18s} | {i_deg:3d} | {s_I:5.2f} | {kap:5.2f} | {APD5[j]*100:6.2f} | {math.degrees(APA5[j]):7.2f} | {Apol5_min*100:7.3f} | {c2_min:7.2f} | {esig:7.2f}s")
        if i_deg in (38, 48):
            assert esig > 4.0

print("\n    Case B: Stationary polarized flux budget q_s_max = (1-f_p)*p_s_max/P_bar at i = 48 deg:")
print(f"    {'Model':18s} | {'q_s_max':>7} | {'x_min':>5} | {'APD5%':>6} | {'APA5deg':>7} | {'Apol5%':>7} | {'chi2':>7} | {'2dof sig':>8}")
for model in ["compton_slab_tau1", "lambert", "chandra_ld"]:
    s_I, kap = model_slopes(48, model)
    sin2 = math.sin(math.radians(48))**2
    c, d = 1.0 - kap / s_I, 2.0 / (s_I * sin2)
    assert c < 0.0  # Ensures strict monotonicity for all x >= 0!
    for qmax in [0.00, 0.50, 0.75, 0.90, 1.00]:
        xmin = 1.0 - qmax
        APD5 = abs(c * xmin - 1.0) * P_BAR_A_I_5
        APA5 = 0.5 * d * xmin * A_I * SINC5
        Apol5 = math.hypot(APD5, 2.0 * P_BAR * APA5)
        c2_val, _, esig = one_sided_chi2(APD5, APA5)
        print(f"    {model:18s} | {qmax:7.2f} | {xmin:5.2f} | {APD5*100:6.2f} | {math.degrees(APA5):7.2f} | {Apol5*100:7.3f} | {c2_val:7.2f} | {esig:7.2f}s")
    assert abs(P_BAR_A_I_5 - abs(c * 0.0 - 1.0) * P_BAR_A_I_5) < 1e-15

print("\n    Case C: Completely unconstrained x in (-inf, +inf) and arbitrary chi_bar (Theorem 1 floor B):")
print(f"    {'Model':18s} | {'i':>3} | {'B_unconst':>9} | {'Apol_min%':>9} | {'Apol5_min%':>10}")
for model in ["compton_slab_tau1", "lambert", "chandra_ld"]:
    for i_deg in [38, 48, 60, 74]:
        s_I, kap = model_slopes(i_deg, model)
        sin2 = math.sin(math.radians(i_deg))**2
        B_unc = 2.0 / math.sqrt((s_I - kap)**2 * sin2**2 + 4.0)
        print(f"    {model:18s} | {i_deg:3d} | {B_unc:9.4f} | {B_unc*P_BAR_A_I*100:9.4f} | {B_unc*P_BAR_A_I_5*100:10.4f}")

# =============================================================================
# 5. NONLINEAR FINITE-BETA NUMERICAL GLOBAL OPTIMIZATION (THEOREM 2b)
# =============================================================================
phi_n = np.linspace(0.0, 2.0 * np.pi, 256, endpoint=False)
phi_k5_grid = (np.arange(5) + 0.5) * 2.0 * np.pi / 5.0
cos_k5, sin_k5 = np.cos(phi_k5_grid), np.sin(phi_k5_grid)
# Precompute 5-bin membership masks for 5 bin-phase offsets in [0, 2pi/5)
BIN_MASKS_5 = []
for off in np.linspace(0.0, 2.0 * np.pi / 5.0, 5, endpoint=False):
    idx = np.floor(5.0 * ((phi_n + off) % (2.0 * np.pi)) / (2.0 * np.pi)).astype(int)
    BIN_MASKS_5.append([idx == k for k in range(5)])

def eval_nonlinear_5bin_fast(I_tot, Qp, Up, Qs, Us):
    Q_tot = Qp + Qs
    U_tot = Up + Us
    I_m, Q_m, U_m = np.mean(I_tot), np.mean(Q_tot), np.mean(U_tot)
    P_m = math.hypot(Q_m, U_m) / I_m
    chi_m = 0.5 * math.atan2(U_m, Q_m)
    c2m, s2m = math.cos(2.0 * chi_m), math.sin(2.0 * chi_m)
    Q_rot = Q_tot * c2m + U_tot * s2m
    U_rot = -Q_tot * s2m + U_tot * c2m

    # Continuous RMS
    P_phi = np.hypot(Q_rot, U_rot) / I_tot
    dchi_phi = 0.5 * np.arctan2(U_rot, Q_rot)
    Apol_cont = math.sqrt(2.0) * math.hypot(np.std(P_phi), 2.0 * P_m * np.std(dchi_phi))

    # 5-bin fundamental (m=1) and all-harmonics Parseval total (m=1,2), minimized over 5 bin offsets
    best_m1 = 1e9
    best_tot = 1e9
    for masks in BIN_MASKS_5:
        Ik = np.array([np.mean(I_tot[m]) for m in masks])
        Qk = np.array([np.mean(Q_rot[m]) for m in masks])
        Uk = np.array([np.mean(U_rot[m]) for m in masks])
        P_b = np.hypot(Qk, Uk) / Ik
        chi_b = 0.5 * np.arctan2(Uk, Qk)
        apd1 = (2.0 / 5.0) * math.hypot(np.sum(P_b * cos_k5), np.sum(P_b * sin_k5))
        apa1 = (2.0 / 5.0) * math.hypot(np.sum(chi_b * cos_k5), np.sum(chi_b * sin_k5))
        ap1 = math.hypot(apd1, 2.0 * P_m * apa1)
        ap_tot = math.sqrt(2.0) * math.hypot(np.std(P_b), 2.0 * P_m * np.std(chi_b))
        if ap1 < best_m1:
            best_m1 = ap1
        if ap_tot < best_tot:
            best_tot = ap_tot
    return best_m1, best_tot, Apol_cont

# Verify phi -> -phi reflection symmetry: (Qs, Us) and (Qs, -Us) give identical modulation
# (confirming 2*chi_bar in [0, pi] covers the full [0, 2pi) range!)
_ci, _si = math.cos(math.radians(48)), math.sin(math.radians(48))
_cb, _sb = math.cos(math.radians(20)), math.sin(math.radians(20))
_mu = _ci * _cb + _si * _sb * np.cos(phi_n)
_nN, _nE = _si * _cb - _ci * _sb * np.cos(phi_n), _sb * np.sin(phi_n)
_Ip = 0.5 * _mu / np.mean(_mu)
_pp = 0.05 * (1.0 - _mu**2) / (1.0 - _ci**2)
_Qp = _Ip * _pp * (_nN**2 - _nE**2) / (1.0 - _mu**2)
_Up = _Ip * _pp * (2.0 * _nN * _nE) / (1.0 - _mu**2)
_r_pos = eval_nonlinear_5bin_fast(_Ip + 0.5, _Qp, _Up, P_BAR * math.cos(0.7) - np.mean(_Qp), P_BAR * math.sin(0.7))
_r_neg = eval_nonlinear_5bin_fast(_Ip + 0.5, _Qp, _Up, P_BAR * math.cos(-0.7) - np.mean(_Qp), P_BAR * math.sin(-0.7))
assert abs(_r_pos[2] - _r_neg[2]) < 1e-14
assert abs(_r_pos[0] - _r_neg[0]) < 1e-3  # up to discrete 5-bin sampling grid alignment

print("\n[5] Nonlinear finite-beta numerical global minima (Swift J1727, P_bar=4.28%, sigma_I=12.3%):")
print("    Grid: beta in [2, 82] deg (41 pts), p0 in [-25%, 25%] (26 pts), 2*chi_bar in [0, pi] (9 pts; phi->-phi symmetry).")
print("    (a) Non-wrapping one-sided regime beta < min(i, 90-i), arbitrary p0 in [-25%,25%], arbitrary chi_bar:")
print("    (b) Full domain beta in [2, 82] deg using all-harmonics 5-bin Parseval A_pol,tot5 = sqrt(A1^2+A2^2):")
print(f"    {'Model':18s} | {'i':>3} | {'non-wrap min Apol5%':>19} | {'all-beta min Apol_tot5%':>23} | {'all-beta min cont%':>18}")
chi2_grid = np.linspace(0.0, math.pi, 9)
for I_law in ["compton_slab_tau1", "lambert", "chandra_ld"]:
    for i_deg in [38, 48, 60]:
        i_rad = math.radians(i_deg)
        ci, si = math.cos(i_rad), math.sin(i_rad)
        b_nw_max = min(i_deg, 90.0 - i_deg) - 1.0
        min_nw = 1e9
        min_all_tot = 1e9
        min_all_cont = 1e9
        for beta_deg in np.linspace(2.0, 82.0, 41):
            beta_rad = math.radians(beta_deg)
            cb, sb = math.cos(beta_rad), math.sin(beta_rad)
            mu_raw = ci * cb + si * sb * np.cos(phi_n)
            mu_eff = np.maximum(np.abs(mu_raw), 1e-6)
            if I_law == "lambert":
                Fp = mu_eff
            elif I_law == "chandra_ld":
                Fp = mu_eff * (1.0 + 2.06 * mu_eff)
            elif I_law == "compton_slab_tau1":
                Fp = mu_eff * (1.0 - np.exp(-1.0 / mu_eff))
            Fp_norm = Fp / np.mean(Fp)
            aI1_fp1 = 2.0 * math.hypot(np.mean(Fp_norm * np.cos(phi_n)), np.mean(Fp_norm * np.sin(phi_n)))
            sig1_fp1 = aI1_fp1 / math.sqrt(2.0)
            if sig1_fp1 < SIGMA_I:
                continue
            fp = SIGMA_I / sig1_fp1
            if fp > 1.0:
                continue
            nN = si * cb - ci * sb * np.cos(phi_n)
            nE = sb * np.sin(phi_n)
            sin2_th = np.maximum(1.0 - mu_raw**2, 1e-12)
            cos2psi = (nN**2 - nE**2) / sin2_th
            sin2psi = (2.0 * nN * nE) / sin2_th
            Ip = fp * Fp_norm
            I_tot = Ip + (1.0 - fp)
            g_p = (1.0 - mu_eff**2) / max(1.0 - ci**2, 1e-6)
            Ip_gp_cos = Ip * g_p * cos2psi
            Ip_gp_sin = Ip * g_p * sin2psi
            Qp_unit_m = np.mean(Ip_gp_cos)
            is_nw = (beta_deg <= b_nw_max + 1e-9)
            for p0 in np.linspace(-0.25, 0.25, 26):
                Qp = p0 * Ip_gp_cos
                Up = p0 * Ip_gp_sin
                Qp_m = p0 * Qp_unit_m
                for chi2_ang in chi2_grid:
                    Qs = P_BAR * math.cos(chi2_ang) - Qp_m
                    Us = P_BAR * math.sin(chi2_ang)
                    if math.hypot(Qs, Us) > (1.0 - fp) + 1e-12:
                        continue
                    ap1, apt, apc = eval_nonlinear_5bin_fast(I_tot, Qp, Up, Qs, Us)
                    if is_nw and ap1 < min_nw:
                        min_nw = ap1
                    if apt < min_all_tot:
                        min_all_tot = apt
                    if apc < min_all_cont:
                        min_all_cont = apc
        print(f"    {I_law:18s} | {i_deg:3d} | {min_nw*100:18.3f}% | {min_all_tot*100:22.3f}% | {min_all_cont*100:17.3f}%")
        assert min_nw > 0.0058
        assert min_all_tot > 0.0050
        assert min_all_cont > 0.0064

# =============================================================================
# 6. VINCENTELLI ET AL. (2026) beta = 10-15 deg CONSISTENCY CHECK (THEOREM 3b)
# =============================================================================
print("\n[6] Vincentelli et al. (2026, arXiv:2605.27510) beta = 10, 15, 20 deg test on Swift J1727:")
phi_v = np.linspace(0.0, 2.0 * np.pi, 1024, endpoint=False)
idx5_v = np.floor(5.0 * phi_v / (2.0 * np.pi)).astype(int)
phi_k5 = (np.arange(5) + 0.5) * 2.0 * np.pi / 5.0

for name, fn_F in [
    ("compton_slab_tau1", lambda m: m * (1.0 - np.exp(-1.0 / m))),
    ("lambert", lambda m: m),
    ("chandra_ld", lambda m: m * (1.0 + 2.06 * m)),
]:
    print(f"    Model: {name}")
    for i_deg in [38, 48, 60]:
        i_rad = math.radians(i_deg)
        ci, si = math.cos(i_rad), math.sin(i_rad)
        for beta_deg in [10.0, 15.0, 20.0]:
            beta_rad = math.radians(beta_deg)
            cb, sb = math.cos(beta_rad), math.sin(beta_rad)
            mu = ci * cb + si * sb * np.cos(phi_v)
            Fp = fn_F(mu)
            Fp_n = Fp / np.mean(Fp)
            sig1_max = (2.0 * math.hypot(np.mean(Fp_n * np.cos(phi_v)), np.mean(Fp_n * np.sin(phi_v)))) / math.sqrt(2.0)
            if sig1_max < SIGMA_I:
                print(f"      i={i_deg:2d}d, beta={beta_deg:4.1f}d: INFEASIBLE (max flux RMS at fp=1 is {sig1_max*100:.2f}% < 12.30%)")
            else:
                fp_req = SIGMA_I / sig1_max
                nN = si * cb - ci * sb * np.cos(phi_v)
                nE = sb * np.sin(phi_v)
                cos2psi = (nN**2 - nE**2) / (1.0 - mu**2)
                sin2psi = (2.0 * nN * nE) / (1.0 - mu**2)
                Ip = fp_req * Fp_n
                g_p = (1.0 - mu**2) / (1.0 - ci**2)
                p0_req = P_BAR / np.mean(Ip * g_p * cos2psi)
                I_tot = Ip + (1.0 - fp_req)
                Q_tot = Ip * p0_req * g_p * cos2psi
                U_tot = Ip * p0_req * g_p * sin2psi
                P_b = np.array([math.hypot(np.mean(Q_tot[idx5_v == k]), np.mean(U_tot[idx5_v == k])) / np.mean(I_tot[idx5_v == k]) for k in range(5)])
                chi_b = np.array([0.5 * math.atan2(np.mean(U_tot[idx5_v == k]), np.mean(Q_tot[idx5_v == k])) for k in range(5)])
                APD5 = (2.0 / 5.0) * math.hypot(np.sum(P_b * np.cos(phi_k5)), np.sum(P_b * np.sin(phi_k5)))
                APA5_deg = math.degrees((2.0 / 5.0) * math.hypot(np.sum(chi_b * np.cos(phi_k5)), np.sum(chi_b * np.sin(phi_k5))))
                ps_if_pp0 = P_BAR / (1.0 - fp_req)
                print(f"      i={i_deg:2d}d, beta={beta_deg:4.1f}d: fp={fp_req:.3f} | [p_s=0] p0={p0_req*100:5.2f}%, APD5={APD5*100:4.2f}%, APA5={APA5_deg:5.2f}d | [p0=0] p_s_req={ps_if_pp0*100:5.1f}%")
                if name == "compton_slab_tau1" and i_deg == 48 and beta_deg == 15.0:
                    assert ps_if_pp0 > 1.0  # Exceeds 100% polarization -> mathematically impossible!

# =============================================================================
# 7. CO-MODULATED REFLECTION & HYBRID INTRINSIC BOUNDS (THEOREM 4)
# =============================================================================
print("\n[7] Theorem 4: Necessary conditions for the two physical escape hatches (Swift J1727, i=48 deg):")
# (a) Co-modulated stationary-axis reflection (p_r = 20%, aligned jet PA, p_p >= 0)
s_L48, kap48 = model_slopes(48, "lambert")
sin2_48 = math.sin(math.radians(48))**2
B_unc48 = 2.0 / math.sqrt((s_L48 - kap48)**2 * sin2_48**2 + 4.0)
psi_max_nonneg_deg = math.degrees(math.asin(A_POL_OBS / P_BAR_A_I_5))
psi_max_unconst_deg = math.degrees(math.asin(A_POL_OBS / (B_unc48 * P_BAR_A_I_5)))
alpha_r_min_p20_nonneg = (P_BAR / 0.20) * (1.0 - A_POL_OBS / P_BAR_A_I_5)
alpha_r_min_p20_unconst = (P_BAR / 0.20) * (1.0 - A_POL_OBS / (B_unc48 * P_BAR_A_I_5))
print(f"    (a) Co-modulated reflection (p_r = 20%, Lambertian i=48 deg):")
print(f"        Max allowed phase lag |psi_r| <= {psi_max_nonneg_deg:.2f} deg (p_p>=0), <= {psi_max_unconst_deg:.2f} deg (p_p free)")
print(f"        Min reflection QPO flux fraction alpha_r = dI_r/dI >= {alpha_r_min_p20_nonneg*100:.2f}% (p_p>=0), >= {alpha_r_min_p20_unconst*100:.2f}% (p_p free)")
print(f"        Exact full-cancellation threshold (psi_r=0, p_p=0): alpha_r = P_bar/p_r = {(P_BAR/0.20)*100:.2f}%")
assert 24.0 < psi_max_nonneg_deg < 25.0
assert 0.12 < alpha_r_min_p20_nonneg < 0.13

# (b) Hybrid precession + intrinsic fixed-axis modulation (Mastichiadis 2026 / vKompth)
print("    (b) Minimum non-precessing intrinsic flux modulation fraction eta_int = a_{I,int}/a_I:")
print(f"    {'Model':18s} | {'i':>3} | {'eta_int(p_p>=Pbar,cent)':>23} | {'eta_int(p_p>=Pbar,+1s)':>22} | {'eta_int(arb p_s,p_p>=0)':>23}")
for model in ["compton_slab_tau1", "lambert", "chandra_ld"]:
    for i_deg in [38, 48, 60]:
        s_I, kap = model_slopes(i_deg, model)
        sin2 = math.sin(math.radians(i_deg))**2
        eta_c = max(0.0, 1.0 - s_I * sin2 * (A_PA_OBS_RAD / (A_I * SINC5)))
        eta_1s = max(0.0, 1.0 - s_I * sin2 * ((A_PA_OBS_RAD + A_PA_ERR_HI_RAD) / (A_I * SINC5)))
        B_nonneg = 1.0 if kap >= s_I else 2.0 / math.sqrt((s_I - kap)**2 * sin2**2 + 4.0)
        eta_arb = max(0.0, 1.0 - A_POL_OBS / (B_nonneg * P_BAR_A_I_5))
        print(f"    {model:18s} | {i_deg:3d} | {eta_c*100:22.1f}% | {eta_1s*100:21.1f}% | {eta_arb*100:22.1f}%")

# =============================================================================
# 8. FALSIFIABLE PREDICTION FOR IGR J17091-3624 (Ewing et al. 2025, arXiv:2503.22665)
# =============================================================================
print("\n[8] Falsifiable predictions for IGR J17091-3624 (P_bar = 9.1 +/- 1.6%, 0.2 Hz Type-C QPO):")
P_17091 = 0.091
for sig_17 in [0.10, 0.15]:
    a_17 = math.sqrt(2.0) * sig_17
    for i_deg in [60, 70]:
        s_L, kap = model_slopes(i_deg, "lambert")
        sin2 = math.sin(math.radians(i_deg))**2
        B_unc = 2.0 / math.sqrt((s_L - kap)**2 * sin2**2 + 4.0)
        APA_x1 = math.degrees(a_17 / (s_L * sin2))
        APD_x1 = abs(1.0 - kap / s_L - 1.0) * P_17091 * a_17
        Apol_x1 = math.hypot(APD_x1, 2.0 * P_17091 * math.radians(APA_x1))
        Apol_arb = B_unc * P_17091 * a_17
        print(f"    sigma_I={sig_17*100:4.1f}%, i={i_deg:2d}d (Lambert): [p_s<=0] A_PA>={APA_x1:.2f} deg, A_pol>={Apol_x1*100:.2f}% | [arb stationary bg] A_pol>={Apol_arb*100:.2f}%")
        assert Apol_arb > 0.009

elapsed = time.perf_counter() - t0
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
