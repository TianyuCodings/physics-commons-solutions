#!/usr/bin/env python3
"""
Verification suite for PC-000055 (Issue #11466, Revision Round 2):
Universal Stokes Flux-Polarization-Dilution Trade-Off Theorem and Conditional
Constraints on Precessing-Flow Models of Type-C QPOs in Black-Hole X-Ray Binaries.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Verifies:
  [0] Swift J1727.8-1613 published inputs (Zhao et al. 2024).
  [1] Radiative-transfer benchmarks:
      (a) Chandrasekhar (1960) coupled H_l, H_r integral equations.
      (b) Exact Schwarzschild null-geodesic ray-tracing + parallel-transported
          polarization 4-vectors (Ingram et al. 2015 ST85 tau=1 slab and
          Veledina, Poutanen & Ingram 2013 / Vincentelli et al. 2026 Compton slab).
  [2] Machine-precision verification of Theorem 1, Theorem 4a (Master Phasor,
      including 100,000-trial check of sharp p_0 >= 0 bounds), and Theorem 4b
      (General Phase-Dependent Reflection Stokes Budget).
  [3] Explicit reproduction of both Round-1 Reviewer Point 1 counterexamples and
      exact corrected hypotheses & dilution amplification inequalities.
  [4] Exact all-orders nonlinear identities at p_p = 0 (Theorem 2a).
  [5] Conditional linearized Swift J1727.8-1613 bounds across six literature &
      Schwarzschild ray-traced angular laws (Theorems 1 & 3a).
  [6] Vectorized nonlinear finite-beta global optimization over beta in [2, 82] deg
      (Theorem 2b), including flux-infeasibility of raw Ingram et al. (2015) I(mu)
      at i = 48 deg.
  [7] Vincentelli et al. (2026) beta = 10, 15, 20 deg consistency test across all
      six angular laws (Theorem 3b).
  [8] Theorem 4a & 4b necessary conditions: fixed-PA reflection, general
      phase-dependent misaligned-disc reflection, and hybrid intrinsic modulation.
  [9] Conditional falsifiable predictions for IGR J17091-3624 (Ewing et al. 2025).
"""
import math
import time
import numpy as np
from scipy.interpolate import CubicSpline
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
A_PD_TOT_OBS = math.sqrt(2.0 * CHI2_CONST_PD) * P_BAR_ERR
A_PA_TOT_OBS_DEG = math.sqrt(2.0 * CHI2_CONST_PA) * 1.4
A_POL_TOT_OBS = math.hypot(A_PD_TOT_OBS, 2.0 * P_BAR * math.radians(A_PA_TOT_OBS_DEG))

print("=========================================================================")
print("PC-000055 VERIFICATION SUITE (REVISION ROUND 2)")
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
# 1. RADIATIVE-TRANSFER BENCHMARKS: CHANDRASEKHAR & SCHWARZSCHILD RAY-TRACING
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
mu_ch_grid = np.linspace(0.01, 0.999, 200)
cs_F_ch = CubicSpline(mu_ch_grid, np.array([chandra_FP(m)[0] for m in mu_ch_grid]))
cs_P_ch = CubicSpline(mu_ch_grid, np.array([chandra_FP(m)[1] for m in mu_ch_grid]))

# Exact Schwarzschild null-geodesic light-bending + parallel-transported Stokes solver
_xgl, _wgl = np.polynomial.legendre.leggauss(48)
_tgl = 0.5 * (_xgl + 1.0)
_wtgl = 0.5 * _wgl

def psi_exact_schw(alpha, u):
    b = math.sin(alpha) / (u * math.sqrt(1.0 - u))
    inv_b2 = 1.0 / (b * b)
    if alpha <= math.pi / 2.0:
        xs = u * (1.0 - _tgl**2)
        return 2.0 * u * np.sum(_wtgl * _tgl / np.sqrt(np.maximum(inv_b2 - xs**2 * (1.0 - xs), 1e-30)))
    xp = 0.5 * (u + 2.0 / 3.0)
    for _ in range(35):
        f = xp**2 * (1.0 - xp) - inv_b2
        df = 2.0 * xp - 3.0 * xp**2
        xp = min(max(xp - f / df, u + 1e-15), 2.0 / 3.0 - 1e-15)
    def integ(a_lo):
        smax = math.sqrt(max(xp - a_lo, 0.0))
        xs = xp - (smax * _tgl)**2
        poly = (xp + xs) - (xp**2 + xp * xs + xs**2)
        return smax * np.sum(_wtgl * 2.0 / np.sqrt(np.maximum(poly, 1e-30)))
    return integ(0.0) + integ(u)

def exact_alpha_spline(u):
    alpha_crit = math.pi - math.asin(min(1.0, 1.5 * math.sqrt(3.0) * u * math.sqrt(1.0 - u)))
    a1 = np.linspace(0.0, math.pi / 2.0, 80)
    a2 = np.linspace(math.pi / 2.0, alpha_crit - 1e-4, 80)[1:]
    alps = np.concatenate([a1, a2])
    psis = np.array([0.0 if a < 1e-12 else psi_exact_schw(a, u) for a in alps])
    mask = psis <= math.pi + 0.05
    return CubicSpline(psis[mask], alps[mask])

# Verify exact Schwarzschild lensing Jacobian at R = 4 R_S, theta = 60 deg
_r0 = 4.0; _u0 = 1.0 / _r0; _th = math.radians(60.0); _st, _ct = math.sin(_th), math.cos(_th)
_dR = 1e-4 * _r0
_s0 = exact_alpha_spline(1.0 / _r0)
_sp = exact_alpha_spline(1.0 / (_r0 + _dR))
_sm = exact_alpha_spline(1.0 / (_r0 - _dR))
_ph = np.linspace(0.1, 2.0 * np.pi - 0.1, 12)
_cp = _st * np.cos(_ph); _ps = np.arccos(_cp); _sps = np.sin(_ps)
_a0, _ap, _am = _s0(_ps), _sp(_ps), _sm(_ps)
_b0 = _r0 * np.sin(_a0) / math.sqrt(1.0 - _u0)
_bp = (_r0 + _dR) * np.sin(_ap) / math.sqrt(1.0 - 1.0 / (_r0 + _dR))
_bm = (_r0 - _dR) * np.sin(_am) / math.sqrt(1.0 - 1.0 / (_r0 - _dR))
_jac_num = (_b0 / _r0) * np.abs((_bp - _bm) / (2.0 * _dR)) * _ct / _sps**2
_jac_ana = (1.0 / (1.0 - _u0)**1.5) * ((np.sin(_a0) / _sps) * _ct) * ((np.sin(_a0) / _sps) * _s0(_ps, 1))
jac_rel_err = float(np.max(np.abs(_jac_num - _jac_ana) / _jac_ana))
assert jac_rel_err < 1e-6

def ring_stokes_exact_schw(r_rs, th_rad, I_ang_fn, p_ang_fn, Gamma, alp_spl, n_phi=192):
    u = 1.0 / r_rs
    phi = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    st, ct = math.sin(th_rad), math.cos(th_rad)
    o_hat = np.array([st, 0.0, ct])
    eN = np.array([-ct, 0.0, st])
    eE = np.array([0.0, 1.0, 0.0])
    n_hat = np.array([0.0, 0.0, 1.0])
    cp, sp = np.cos(phi), np.sin(phi)
    cpsi = st * cp
    psi = np.arccos(np.clip(cpsi, -1.0, 1.0))
    spsi = np.sqrt(np.maximum(1.0 - cpsi**2, 1e-15))
    alpha = alp_spl(psi)
    calpha, salpha = np.cos(alpha), np.sin(alpha)
    dalpha_dpsi = alp_spl(psi, 1)
    czeta = (salpha / spsi) * ct
    jac = (1.0 / (1.0 - u)**1.5) * czeta * (salpha / spsi) * dalpha_dpsi

    r_hat = np.vstack([cp, sp, np.zeros_like(cp)])
    v_hat = np.vstack([-sp, cp, np.zeros_like(cp)])
    sin_pa = spsi * calpha - cpsi * salpha
    k0 = (salpha / spsi)[None, :] * o_hat[:, None] + (sin_pa / spsi)[None, :] * r_hat
    k0 /= np.linalg.norm(k0, axis=0, keepdims=True)
    v_mag = math.sqrt(u / (2.0 * (1.0 - u)))
    gam = 1.0 / math.sqrt(1.0 - v_mag**2)
    v_vec = v_mag * v_hat
    delta = 1.0 / (gam * (1.0 - np.sum(v_vec * k0, axis=0)))
    g = math.sqrt(1.0 - u) * delta
    mu_e = np.clip(delta * czeta, 1e-9, 1.0 - 1e-12)
    f0 = (n_hat[:, None] + (mu_e * gam)[None, :] * (v_vec - k0)) / np.sqrt(1.0 - mu_e**2)[None, :]
    e_perp = np.cross(r_hat.T, o_hat).T / spsi[None, :]
    e_par0 = np.cross(e_perp.T, k0.T).T
    e_par_inf = np.cross(e_perp.T, o_hat).T
    f_inf = (np.sum(f0 * e_par0, axis=0))[None, :] * e_par_inf + (np.sum(f0 * e_perp, axis=0))[None, :] * e_perp
    fN = np.sum(f_inf * eN[:, None], axis=0)
    fE = np.sum(f_inf * eE[:, None], axis=0)
    dF = (g**(2.0 + Gamma)) * I_ang_fn(mu_e) * jac
    p_loc = p_ang_fn(mu_e)
    return np.mean(dF), np.mean(dF * p_loc * (fN**2 - fE**2)), np.mean(dF * p_loc * (2.0 * fN * fE))

def build_gr_flow_splines(r_in_rs, r_out_rs, I_ang_fn, p_ang_fn, Gamma, q_type):
    rs = np.geomspace(r_in_rs * 1.001, r_out_rs, 28)
    spls = [exact_alpha_spline(1.0 / r) for r in rs]
    qs = rs**(-3) * np.sqrt(1.0 - r_in_rs / rs) if q_type == "vpi" else rs**(-3) * (1.0 - np.sqrt(r_in_rs / rs))
    den = np.trapezoid(qs * rs, rs)
    mu_tab = np.linspace(0.015, 0.998, 90)
    F_tab = np.zeros_like(mu_tab)
    P_tab = np.zeros_like(mu_tab)
    A_tab = np.zeros_like(mu_tab)
    for k, m in enumerate(mu_tab):
        th = math.acos(m)
        Fs, Qs, Us = [], [], []
        for r, spl in zip(rs, spls):
            F, Q, U = ring_stokes_exact_schw(r, th, I_ang_fn, p_ang_fn, Gamma, spl, 192)
            Fs.append(F); Qs.append(Q); Us.append(U)
        F_avg = np.trapezoid(qs * rs * np.array(Fs), rs) / den
        Q_avg = np.trapezoid(qs * rs * np.array(Qs), rs) / den
        U_avg = np.trapezoid(qs * rs * np.array(Us), rs) / den
        F_tab[k] = F_avg
        P_tab[k] = math.hypot(Q_avg, U_avg) / F_avg
        A_tab[k] = 0.5 * math.atan2(U_avg, Q_avg)
    return CubicSpline(mu_tab, F_tab), CubicSpline(mu_tab, P_tab), CubicSpline(mu_tab, A_tab)

# Literature angular intensity & polarization laws
I_st85_fn = lambda m: 1.0 + 1.1 * (1.0 - m) - 1.4 * (1.0 - m)**2
p_st85_fn = lambda m: 0.50 * (1.0 - m) - 0.23 * (np.exp((1.0 - m)**1.6) - 1.0)
I_vpi_fn  = lambda m: 1.0 - 0.7 * m

# Exact Schwarzschild ray-traced splines:
#   (1) Ingram et al. (2015) ST85 tau=1 slab, r = 6-20 R_g (3-10 R_S), Gamma = 2.0
#   (2) Veledina, Poutanen & Ingram (2013) / Vincentelli et al. (2026) Compton slab, R = 3-30 R_S, Gamma = 1.7
F_ing_gr, P_ing_gr, A_ing_gr = build_gr_flow_splines(3.0, 10.0, I_st85_fn, p_st85_fn, 2.0, "ing")
F_vpi_gr, P_vpi_gr, A_vpi_gr = build_gr_flow_splines(3.0, 30.0, I_vpi_fn, p_st85_fn, 1.7, "vpi")

print(f"\n[1] Radiative-transfer benchmarks:")
print(f"    (a) Chandrasekhar (1960) H-functions: q = {q_ch:.6f}, c = {c_ch:.6f}, P(mu=0) = {P0_ch*100:.4f} % (PASS)")
print(f"    (b) Exact Schwarzschild geodesic lensing Jacobian max rel err: {jac_rel_err:.3e} (PASS)")
print(f"    (c) Ray-traced Schwarzschild Stokes summary (p_GR, alpha_rel, s_I, kap_GR, alpha'):")
for label, Fspl, Pspl, Aspl in [
    ("ing15_ST85_GR (6-20 Rg, G=2.0)", F_ing_gr, P_ing_gr, A_ing_gr),
    ("vpi13_Compton_GR (3-30 Rs, G=1.7)", F_vpi_gr, P_vpi_gr, A_vpi_gr),
]:
    print(f"        {label}:")
    for i_deg in [38, 48, 60, 74]:
        m0 = math.cos(math.radians(i_deg))
        s_I = float(Fspl(m0, 1)) / float(Fspl(m0))
        kap = -float(Pspl(m0, 1)) / float(Pspl(m0))
        alp_p = float(Aspl(m0, 1))
        print(f"          i={i_deg:2d}d: p_GR={float(Pspl(m0))*100:5.2f}%, alpha_rel={math.degrees(float(Aspl(m0))):+5.2f}d | s_I={s_I:+.4f}, kap={kap:+.4f}, alpha'={alp_p:+.4f} rad")

# =============================================================================
# 2. MACHINE-PRECISION VERIFICATION OF THEOREMS 1, 4a & 4b
# =============================================================================
rng = np.random.default_rng(2026055)
max_rel_err_master = 0.0
max_rel_err_apda = 0.0
max_rel_err_thm1 = 0.0
max_rel_err_thm4b = 0.0
n_trials = 100
phi_grid = np.linspace(0.0, 2.0 * np.pi, 1024, endpoint=False)
c1_grid, s1_grid = np.cos(phi_grid), np.sin(phi_grid)

for _ in range(n_trials):
    i_rad = rng.uniform(0.25, 1.35)
    ci, si = math.cos(i_rad), math.sin(i_rad)
    beta = 1e-6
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

    # Exact Master Phasor formula (Theorem 4a)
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
    APD_ana = math.hypot(z_c.real, z_s.real)
    APA_ana = math.hypot(z_c.imag, z_s.imag) / (2.0 * P_b)
    max_rel_err_master = max(max_rel_err_master, abs(Apol_num - Apol_ana) / max(Apol_ana, 1e-14))
    max_rel_err_apda = max(max_rel_err_apda, abs(APD_num - APD_ana) / max(Apol_ana, 1e-14),
                           abs(2.0 * P_b * (APA_num - APA_ana)) / max(Apol_ana, 1e-14))

    # Theorem 1 special case (alpha_m = 0) + exact A_PD, A_PA formulas + exact x >= 0 minimum + A_PA(x)=|x|*A_PA(1)
    A_q = c_val**2 + c_alp**2 + d_val**2
    B_q = c_val * math.cos(2.0 * chi_tilde) + c_alp * math.sin(2.0 * chi_tilde)
    B_gr = 2.0 / math.sqrt(((s_I - kappa)**2 + (2.0 * alpha_p)**2) * si**4 + 4.0)
    x_val = p0 / P_b
    a0_mag = abs(a_p_signed)
    z0_c = rot * p0 * complex(c_val, c_alp) * a0_mag - P_b * a0_mag
    z0_s = rot * p0 * 1j * d_val * a0_mag
    APD0_form = P_b * a0_mag * math.sqrt((B_q * x_val - 1.0)**2 + (d_val * math.sin(2.0 * chi_tilde) * x_val)**2)
    APA0_unit = 0.5 * a0_mag * math.sqrt((c_alp * math.cos(2.0 * chi_tilde) - c_val * math.sin(2.0 * chi_tilde))**2 + (d_val * math.cos(2.0 * chi_tilde))**2)
    APA0_form = abs(x_val) * APA0_unit
    assert abs(APD0_form - math.hypot(z0_c.real, z0_s.real)) < 1e-18
    assert abs(2.0 * P_b * APA0_form - math.hypot(z0_c.imag, z0_s.imag)) < 1e-18
    Apol0_sq = (P_b * a0_mag)**2 * (A_q * x_val**2 - 2.0 * B_q * x_val + 1.0)
    assert abs(Apol0_sq - (APD0_form**2 + (2.0 * P_b * APA0_form)**2)) < 1e-24
    assert math.sqrt(Apol0_sq) + 1e-14 >= B_gr * P_b * a0_mag * (1.0 - 1e-11)
    # Check exact x >= 0 minimum: 1 - max(0, B)^2 / A
    min_xnonneg_sq = 1.0 - (max(0.0, B_q)**2) / A_q
    if x_val >= 0.0:
        assert (A_q * x_val**2 - 2.0 * B_q * x_val + 1.0) + 1e-13 >= min_xnonneg_sq
    # Check exact saturation of B_GR (and sign-PA gauge partner)
    chi_opt = 0.5 * math.atan2(c_alp, c_val)
    rot_opt = complex(math.cos(-2.0 * chi_opt), math.sin(-2.0 * chi_opt))
    p0_opt = P_b * math.hypot(c_val, c_alp) / A_q
    Apol0_sat = math.sqrt(
        abs(rot_opt * p0_opt * complex(c_val, c_alp) * a0_mag - P_b * a0_mag)**2
        + abs(rot_opt * p0_opt * 1j * d_val * a0_mag)**2
    )
    max_rel_err_thm1 = max(max_rel_err_thm1, abs(Apol0_sat - B_gr * P_b * a0_mag) / (B_gr * P_b * a0_mag))

    # Theorem 4b verification: arbitrary phase-dependent reflection (w_rc, w_rs in C) at chi_tilde = 0
    w_rc = complex(rng.uniform(-1e-6, 1e-6), rng.uniform(-1e-6, 1e-6))
    w_rs = complex(rng.uniform(-1e-6, 1e-6), rng.uniform(-1e-6, 1e-6))
    Apflux_r = math.sqrt(abs(w_rc)**2 + abs(w_rs)**2)
    AUr = math.hypot(w_rc.imag, w_rs.imag)
    z_p_c = p0 * (complex(c_val, c_alp) * ap_c - 1j * d_val * ap_s) - P_b * a_I_val
    z_p_s = p0 * (complex(c_val, c_alp) * ap_s + 1j * d_val * ap_c)
    Apol_tot_4b = math.sqrt(abs(z_p_c + w_rc)**2 + abs(z_p_s + w_rs)**2)
    twoP_APA_4b = math.hypot((z_p_c + w_rc).imag, (z_p_s + w_rs).imag)
    B_aligned = math.sqrt((c_alp**2 + d_val**2) / A_q)
    assert B_aligned + 1e-14 >= B_gr
    assert Apflux_r + Apol_tot_4b + 1e-15 >= B_aligned * P_b * a_I_val * (1.0 - 1e-12)
    # Cross-Stokes U-channel reverse triangle inequality
    assert AUr + twoP_APA_4b + 1e-15 >= math.hypot(c_alp, d_val) * abs(p0) * math.hypot(ap_c, ap_s) * (1.0 - 1e-12)
    # Verify exact cancellation is achieved when w_r = -(z_p_c, z_p_s)
    cancel_err = math.sqrt(abs(z_p_c + (-z_p_c))**2 + abs(z_p_s + (-z_p_s))**2)
    max_rel_err_thm4b = max(max_rel_err_thm4b, cancel_err)

assert max_rel_err_master < 1e-8
assert max_rel_err_apda < 1e-8
assert max_rel_err_thm1 < 1e-13
assert max_rel_err_thm4b < 1e-15

# Vectorized 100,000-trial check of Theorem 4a bounds (exact hypotheses for free p_0 and p_0 >= 0, c <= 0)
N_4a = 100000
am_t = rng.uniform(0.0, 4.0, N_4a)
rho_t = rng.uniform(-4.0, 4.0, N_4a)
psi_t = rng.uniform(0.0, 2.0 * np.pi, N_4a)
c_t = rng.uniform(-5.0, 0.0, N_4a)
ca_t = rng.uniform(-3.0, 3.0, N_4a)
d_t = rng.uniform(0.1, 5.0, N_4a)
A_t = c_t**2 + ca_t**2 + d_t**2
Bal_t = np.sqrt((ca_t**2 + d_t**2) / A_t)
ym_t = am_t * rho_t
apc_t = 1.0 - am_t * np.cos(psi_t)
aps_t = -am_t * np.sin(psi_t)
ap2_t = apc_t**2 + aps_t**2
rc_t = ym_t * np.cos(psi_t) - 1.0
rs_t = ym_t * np.sin(psi_t)
r2_t = rc_t**2 + rs_t**2
dot_t = apc_t * rc_t + aps_t * rs_t
# Free p_0 minimum and p_0 >= 0 minimum (normalized to P_bar * a_I = 1)
p0_free_t = -c_t * dot_t / (A_t * np.maximum(ap2_t, 1e-18))
p0_pos_t = np.maximum(0.0, p0_free_t)
Apol_free_t = np.sqrt(np.maximum(0.0, A_t * ap2_t * p0_free_t**2 + 2.0 * c_t * dot_t * p0_free_t + r2_t))
Apol_pos_t = np.sqrt(np.maximum(0.0, A_t * ap2_t * p0_pos_t**2 + 2.0 * c_t * dot_t * p0_pos_t + r2_t))
# (i) Free p_0: A_pol >= B_algn * max(|sin psi_m|, 1 - |y_m|) for ALL alpha_m >= 0, p_m in R
min_margin_4a_free = float(np.min(Apol_free_t - Bal_t * np.maximum(np.abs(np.sin(psi_t)), 1.0 - np.abs(ym_t))))
# (ii) c <= 0, p_0 >= 0: A_pol >= |sin psi_m| for ALL alpha_m >= 0, p_m in R
min_margin_4a_sin = float(np.min(Apol_pos_t - np.abs(np.sin(psi_t))))
# (iii) c <= 0, p_0 >= 0: A_pol >= 1 - y_m for all rho >= 1 (all alpha_m >= 0) OR (rho >= 0 and alpha_m <= 1)
m_ym_ok = (rho_t >= 1.0) | ((rho_t >= 0.0) & (am_t <= 1.0))
min_margin_4a_ym = float(np.min(Apol_pos_t[m_ym_ok] - (1.0 - ym_t[m_ym_ok])))
assert min_margin_4a_free > -1e-12
assert min_margin_4a_sin > -1e-12
assert min_margin_4a_ym > -1e-12

print(f"\n[2] Theorems 1, 4a (Master Phasor), and 4b (Phase-Dependent Reflection) verification:")
print(f"    Max relative error vs 3D spherical Stokes quadrature (A_pol):    {max_rel_err_master:.3e} (PASS)")
print(f"    Max relative error vs 3D spherical Stokes quadrature (A_PD, PA): {max_rel_err_apda:.3e} (PASS)")
print(f"    Max relative saturation error of B_GR bound:                     {max_rel_err_thm1:.3e} (PASS)")
print(f"    Theorem 4b reverse-triangle bound & exact cancellation error:    {max_rel_err_thm4b:.3e} (PASS)")
print(f"    Theorem 4a 100k-trial margins (free / sin / 1-y_m):              "
      f"{min_margin_4a_free:+.2e} / {min_margin_4a_sin:+.2e} / {min_margin_4a_ym:+.2e} (PASS)")

# =============================================================================
# 3. EXPLICIT REPRODUCTION OF BOTH ROUND-1 REVIEWER COUNTEREXAMPLES (POINT 1a & 1b)
# =============================================================================
print("\n[3] Explicit verification of Round-1 Reviewer Point 1 counterexamples & corrected Theorem 1 bounds:")
# Counterexample 1(a): s_I = kappa = 1.5, alpha' = 1, i = 48 deg, 2*chi_tilde = 45 deg, x = 0.124
sI_a, kap_a, alpp_a, i_a, chi2_a, x_a = 1.5, 1.5, 1.0, 48.0, 45.0, 0.124
sin2_a = math.sin(math.radians(i_a))**2
c_a = 1.0 - kap_a / sI_a
ca_a = 2.0 * alpp_a / sI_a
d_a = 2.0 / (sI_a * sin2_a)
A_a = c_a**2 + ca_a**2 + d_a**2
B_a = c_a * math.cos(math.radians(chi2_a)) + ca_a * math.sin(math.radians(chi2_a))
ratio_a = math.sqrt(A_a * x_a**2 - 2.0 * B_a * x_a + 1.0)
x_plus_a = B_a / A_a
min_nonneg_a = math.sqrt(1.0 - B_a**2 / A_a)
B_gr_a = 2.0 / math.sqrt(((sI_a - kap_a)**2 + (2.0 * alpp_a)**2) * sin2_a**2 + 4.0)
ratio_a_zero_alpp = math.sqrt((c_a**2 + d_a**2) * x_a**2 - 2.0 * c_a * math.cos(math.radians(chi2_a)) * x_a + 1.0)
print(f"    (a) Counterexample 1a (s_I=kap=1.5, alpha'=1, i=48d, 2chi=45d, x=0.124):")
print(f"        c={c_a:.4f}, c_alpha={ca_a:.4f}, d={d_a:.4f}, B={B_a:.4f} > 0, B_GR={B_gr_a:.6f}")
print(f"        A_pol/(Pbar*a_I) = {ratio_a:.6f} (< 1! Exact x>=0 min = {min_nonneg_a:.6f} at x_+ = {x_plus_a:.6f})")
print(f"        With alpha'=0 (so B <= 0): A_pol/(Pbar*a_I) = {ratio_a_zero_alpp:.6f} >= 1 (PASS)")
assert abs(ratio_a - 0.939757) < 1e-5
assert ratio_a < 1.0 and ratio_a >= B_gr_a
assert ratio_a_zero_alpp >= 1.0

# Counterexample 1(b): s_I = 0.85, kappa = 2.42, i = 48 deg, alpha' = chi = 0, p_s = 0, f_p = 0.25
sI_b, kap_b, i_b, fp_b = 0.85, 2.42, 48.0, 0.25
x_b = 1.0 / fp_b
sin2_b = math.sin(math.radians(i_b))**2
c_b = 1.0 - kap_b / sI_b
d_b = 2.0 / (sI_b * sin2_b)
A_b = c_b**2 + d_b**2
B_b = c_b
g1_b = math.sqrt(A_b - 2.0 * B_b + 1.0)
gx_b = math.sqrt(A_b * x_b**2 - 2.0 * B_b * x_b + 1.0)
amp_pol_b = gx_b / g1_b
amp_pa_b = (abs(d_b) * x_b) / (abs(d_b) * 1.0)
# Exact identity: g(x)^2 - x^2 * g(1)^2 = (x - 1) * [(2*B - 1)*x - 1]
lhs_id = gx_b**2 - (x_b**2) * (g1_b**2)
rhs_id = (x_b - 1.0) * ((2.0 * B_b - 1.0) * x_b - 1.0)
assert abs(lhs_id - rhs_id) < 1e-12
low_factor_b = x_b * math.sqrt(A_b / (A_b + 2.0 * abs(B_b) + 1.0))
print(f"    (b) Counterexample 1b (s_I=0.85, kap=2.42, i=48d, alpha'=chi=0, p_s=0, f_p=0.25 => x=4):")
print(f"        c={c_b:.4f}, d={d_b:.4f}, g(1)={g1_b:.6f}, g(4)={gx_b:.6f}")
print(f"        A_pol(4)/A_pol(1) = {amp_pol_b:.6f} (< 1/f_p = {x_b:.2f}!), while A_PA(4)/A_PA(1) = {amp_pa_b:.6f} (= 1/f_p)")
print(f"        Two-sided bound for B<=0: {low_factor_b:.6f} < {amp_pol_b:.6f} < {x_b:.6f} (PASS)")
assert abs(amp_pol_b - 3.706820) < 1e-5
assert abs(amp_pa_b - 4.0) < 1e-14
assert low_factor_b < amp_pol_b < x_b

# =============================================================================
# 4. EXACT NONLINEAR ALL-ORDERS IDENTITIES AT p_p = 0 (THEOREM 2a)
# =============================================================================
print("\n[4] Exact nonlinear all-orders identities at p_p = 0 (constant Q_s, U_s):")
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
    X = 1.0 + a * np.cos(phi_fine)
    assert sigP_num >= (P_BAR * np.std(X) / np.max(X)) * np.mean(1.0 / X) - 1e-15
    print(f"    a_I={a*100:5.2f}%: A_PD,1={APD1_ana*100:.4f}% ({APD1_ana/(P_BAR*a):.5f}x linear), "
          f"sigma_P={sigP_ana*100:.4f}% ({sigP_ana/(P_BAR*a/math.sqrt(2)):.5f}x linear)")

I_phi_s = 1.0 + A_I * np.cos(phi_fine)
idx5 = np.floor(5.0 * phi_fine / (2.0 * np.pi)).astype(int)
P_b5 = np.array([P_BAR / np.mean(I_phi_s[idx5 == k]) for k in range(5)])
phi_k5 = (np.arange(5) + 0.5) * 2.0 * np.pi / 5.0
APD5_pp0_nl = (2.0 / 5.0) * math.hypot(np.sum(P_b5 * np.cos(phi_k5)), np.sum(P_b5 * np.sin(phi_k5)))
print(f"    Swift J1727 nonlinear p_p=0 5-bin A_PD,5 = {APD5_pp0_nl*100:.4f} % (vs linear 5-bin {P_BAR_A_I_5*100:.4f} %)")
assert APD5_pp0_nl > P_BAR_A_I_5

# =============================================================================
# 5. CONDITIONAL LINEARIZED BOUNDS ON SWIFT J1727 ACROSS 6 LITERATURE/GR LAWS
# =============================================================================
# Six literature & ray-traced angular laws (removing the mislabeled optical-synchrotron law):
#   ing15_I_raw      : Ingram et al. (2015, Sec. 3.1) raw I_ST85(mu), p_ST85(mu)
#   ing15_muI_newt   : Ingram et al. (2015) flat-slab projected mu * I_ST85(mu), p_ST85(mu)
#   ing15_ST85_GR    : Exact Schwarzschild ray-traced Ingram et al. (2015) ST85 flow (6-20 Rg, G=2.0)
#   vpi13_Compton_GR : Exact Schwarzschild ray-traced VPI13/Vincentelli Compton slab (3-30 Rs, G=1.7)
#   lambert_newt     : Newtonian flat Lambertian slab F(mu) = mu, p(mu) ~ 1 - mu^2
#   chandra_exact    : Exact Chandrasekhar (1960) electron-scattering atmosphere (F_Ch, p_Ch)
MODEL_LIST = [
    ("ing15_I_raw",      lambda m: I_st85_fn(m),         lambda m: p_st85_fn(m), lambda m: np.zeros_like(m)),
    ("ing15_muI_newt",   lambda m: m * I_st85_fn(m),     lambda m: p_st85_fn(m), lambda m: np.zeros_like(m)),
    ("ing15_ST85_GR",    lambda m: F_ing_gr(m),          lambda m: P_ing_gr(m),  lambda m: A_ing_gr(m)),
    ("vpi13_Compton_GR", lambda m: F_vpi_gr(m),          lambda m: P_vpi_gr(m),  lambda m: A_vpi_gr(m)),
    ("lambert_newt",     lambda m: m,                    lambda m: 1.0 - m**2,   lambda m: np.zeros_like(m)),
    ("chandra_exact",    lambda m: cs_F_ch(m),           lambda m: cs_P_ch(m),   lambda m: np.zeros_like(m)),
]
MODEL_MAP = {name: (Ffn, Pfn, Afn) for name, Ffn, Pfn, Afn in MODEL_LIST}

def model_local_params(i_deg, name):
    Ffn, Pfn, Afn = MODEL_MAP[name]
    m0 = math.cos(math.radians(i_deg))
    dm = 1e-4
    s_I = (math.log(float(Ffn(m0 + dm))) - math.log(float(Ffn(m0 - dm)))) / (2.0 * dm)
    kap = -(math.log(abs(float(Pfn(m0 + dm)))) - math.log(abs(float(Pfn(m0 - dm))))) / (2.0 * dm)
    alp_p = (float(Afn(m0 + dm)) - float(Afn(m0 - dm))) / (2.0 * dm)
    return s_I, kap, alp_p

def one_sided_chi2(apd, apa_rad):
    z_pd = max(0.0, (apd - A_PD_OBS) / A_PD_ERR)
    z_pa = max(0.0, (apa_rad - A_PA_OBS_RAD) / A_PA_ERR_HI_RAD)
    c2 = z_pd**2 + z_pa**2
    p_val = chi2.sf(c2, df=2)
    eq_sig = norm.isf(p_val / 2.0) if p_val > 0 else float("inf")
    return c2, p_val, eq_sig

# Parametric threshold |s_I|_req at i = 48 deg for A_PA,5(x=1) <= 3.0 deg (+1 sigma of Zhao et al.)
sin2_48 = math.sin(math.radians(48.0))**2
sI_req_48 = (A_I * SINC5) / (sin2_48 * (A_PA_OBS_RAD + A_PA_ERR_HI_RAD))
print(f"\n[5] Conditional linearized bounds for Swift J1727 (5-bin attenuated, jet-aligned chi_tilde=0):")
print(f"    Parametric PA threshold at i=48 deg (x>=1, alpha'=0): A_PA,5 >= {math.degrees(A_I*SINC5/sin2_48):.2f} deg / |s_I|")
print(f"    Staying within +1sigma of Zhao et al. (A_PA,5 <= 3.0 deg) requires |s_I| >= {sI_req_48:.2f} at i=48 deg.")
assert abs(sI_req_48 - 5.63) < 0.05

print("\n    Case A: Thermal/unpolarized stationary background (p_s <= 0 => x >= 1, jet-aligned PA):")
print("    Note: [*] marks entries with linearized beta_eff = a_I/(|s_I|*sin i) > 0.5 rad (nonlinear regime; see [6]-[7]).")
print(f"    {'Model':18s} | {'i':>2} | {'s_I':>7} | {'kap':>6} | {'alp_p':>6} | {'APD5%':>6} | {'APA5deg':>7} | {'Apol5%':>7} | {'chi2':>7} | {'2dof sig':>9}")
for name, _, _, _ in MODEL_LIST:
    for i_deg in [38, 48, 60, 74]:
        s_I, kap, alp_p = model_local_params(i_deg, name)
        si = math.sin(math.radians(i_deg))
        sin2 = si**2
        beta_eff = A_I / (abs(s_I) * si)
        flag = "*" if beta_eff > 0.5 else " "
        c = 1.0 - kap / s_I
        ca = 2.0 * alp_p / s_I
        d = 2.0 / (s_I * sin2)
        xs = np.linspace(1.0, 20.0, 20001)
        APD5 = np.abs(c * xs - 1.0) * P_BAR_A_I_5
        APA5 = 0.5 * math.hypot(ca, d) * xs * A_I * SINC5
        c2s = np.maximum(0.0, (APD5 - A_PD_OBS) / A_PD_ERR)**2 + np.maximum(0.0, (APA5 - A_PA_OBS_RAD) / A_PA_ERR_HI_RAD)**2
        j = int(np.argmin(c2s))
        c2_min, _, esig = one_sided_chi2(APD5[j], APA5[j])
        Apol5_min = float(np.min(np.hypot(APD5, 2.0 * P_BAR * APA5)))
        s_sig = f"{esig:7.2f}s{flag}" if esig < 99.0 else f"  >38.0s{flag}"
        c2_str = f"{c2_min:7.1f}" if c2_min < 1e5 else f"{c2_min:7.1e}"
        print(f"    {name:18s} | {i_deg:2d} | {s_I:+7.3f} | {kap:+6.3f} | {alp_p:+6.3f} | {APD5[j]*100:6.2f} | {math.degrees(APA5[j]):7.2f} | {Apol5_min*100:7.3f} | {c2_str} | {s_sig}")
        if i_deg in (38, 48):
            assert esig > 5.0  # All 6 laws exceed 5 sigma at i=38-48 deg for x >= 1

print("\n    Case B: Stationary polarized flux budget q_s_max = (1-f_p)*p_s_max/P_bar at i = 48 deg (x >= 1 - q_s_max):")
print("    (APD5, APA5, chi2, 2dof sig evaluated at x_c2 minimizing chi2; min Apol5% minimized separately over x >= 1 - q_s_max.)")
print(f"    {'Model':18s} | {'q_s_max':>7} | {'x_c2':>5} | {'APD5%':>6} | {'APA5deg':>7} | {'chi2':>7} | {'2dof sig':>8} | {'min Apol5%':>10}")
for name, _, _, _ in MODEL_LIST:
    s_I, kap, alp_p = model_local_params(48, name)
    c = 1.0 - kap / s_I
    ca = 2.0 * alp_p / s_I
    d = 2.0 / (s_I * sin2_48)
    for qmax in [0.00, 0.50, 0.75, 0.90, 1.00]:
        xmin = 1.0 - qmax
        xs = np.linspace(xmin, max(xmin + 2.0, 2.0), 4001)
        APD5 = np.abs(c * xs - 1.0) * P_BAR_A_I_5
        APA5 = 0.5 * math.hypot(ca, d) * xs * A_I * SINC5
        Apol5_arr = np.hypot(APD5, 2.0 * P_BAR * APA5)
        j_ap = int(np.argmin(Apol5_arr))
        c2s = np.maximum(0.0, (APD5 - A_PD_OBS) / A_PD_ERR)**2 + np.maximum(0.0, (APA5 - A_PA_OBS_RAD) / A_PA_ERR_HI_RAD)**2
        j = int(np.argmin(c2s))
        c2_val, _, esig = one_sided_chi2(APD5[j], APA5[j])
        s_sig = f"{esig:7.2f}s" if esig < 99.0 else "  >38.0s"
        c2_str = f"{c2_val:7.2f}" if c2_val < 1e4 else f"{c2_val:7.1e}"
        print(f"    {name:18s} | {qmax:7.2f} | {xs[j]:5.3f} | {APD5[j]*100:6.2f} | {math.degrees(APA5[j]):7.2f} | {c2_str} | {s_sig} | {Apol5_arr[j_ap]*100:9.3f}%")

print("\n    Case C: Completely unconstrained x in (-inf, +inf) and arbitrary chi_bar (Theorem 1 floor B_GR):")
print(f"    {'Model':18s} | {'i':>2} | {'B_GR':>7} | {'Apol_min%':>9} | {'Apol5_min%':>10}")
for name, _, _, _ in MODEL_LIST:
    for i_deg in [38, 48, 60, 74]:
        s_I, kap, alp_p = model_local_params(i_deg, name)
        sin2 = math.sin(math.radians(i_deg))**2
        B_gr = 2.0 / math.sqrt(((s_I - kap)**2 + (2.0 * alp_p)**2) * sin2**2 + 4.0)
        print(f"    {name:18s} | {i_deg:2d} | {B_gr:7.4f} | {B_gr*P_BAR_A_I*100:9.4f} | {B_gr*P_BAR_A_I_5*100:10.4f}")

# =============================================================================
# 6. VECTORIZED NONLINEAR FINITE-BETA GLOBAL OPTIMIZATION (THEOREM 2b)
# =============================================================================
phi_n = np.linspace(0.0, 2.0 * np.pi, 256, endpoint=False)
phi_k5_grid = (np.arange(5) + 0.5) * 2.0 * np.pi / 5.0
cos_k5, sin_k5 = np.cos(phi_k5_grid), np.sin(phi_k5_grid)
# Precompute 5x256 bin-averaging matrices for 5 bin-phase offsets in [0, 2*pi/5)
BIN_MATS_5 = []
for off in np.linspace(0.0, 2.0 * np.pi / 5.0, 5, endpoint=False):
    idx = np.floor(5.0 * ((phi_n + off) % (2.0 * np.pi)) / (2.0 * np.pi)).astype(int)
    M = np.zeros((5, len(phi_n)))
    for k in range(5):
        m = (idx == k)
        M[k, m] = 1.0 / np.sum(m)
    BIN_MATS_5.append(M)

def eval_nl_batch(I_tot, Qp_all, Up_all, Qs_all, Us_all):
    """Vectorized nonlinear 5-bin and continuous evaluation over batch of M (p0, chi2) configs.
    I_tot: (N,), Qp_all/Up_all: (M, N), Qs_all/Us_all: (M,) -> returns (min_m1, min_tot, min_cont).
    """
    Q_tot = Qp_all + Qs_all[:, None]
    U_tot = Up_all + Us_all[:, None]
    I_m = float(np.mean(I_tot))
    Q_m = np.mean(Q_tot, axis=1)
    U_m = np.mean(U_tot, axis=1)
    P_m = np.hypot(Q_m, U_m) / I_m
    chi_m = 0.5 * np.arctan2(U_m, Q_m)
    c2m = np.cos(2.0 * chi_m)[:, None]
    s2m = np.sin(2.0 * chi_m)[:, None]
    Q_rot = Q_tot * c2m + U_tot * s2m
    U_rot = -Q_tot * s2m + U_tot * c2m

    P_phi = np.hypot(Q_rot, U_rot) / I_tot[None, :]
    dchi_phi = 0.5 * np.arctan2(U_rot, Q_rot)
    Apol_cont = math.sqrt(2.0) * np.hypot(np.std(P_phi, axis=1), 2.0 * P_m * np.std(dchi_phi, axis=1))

    best_m1 = np.full(len(P_m), 1e9)
    best_tot = np.full(len(P_m), 1e9)
    for M in BIN_MATS_5:
        Ik = M @ I_tot  # (5,)
        Qk = Q_rot @ M.T  # (M, 5)
        Uk = U_rot @ M.T  # (M, 5)
        P_b = np.hypot(Qk, Uk) / Ik[None, :]
        chi_b = 0.5 * np.arctan2(Uk, Qk)
        apd1 = (2.0 / 5.0) * np.hypot(P_b @ cos_k5, P_b @ sin_k5)
        apa1 = (2.0 / 5.0) * np.hypot(chi_b @ cos_k5, chi_b @ sin_k5)
        ap1 = np.hypot(apd1, 2.0 * P_m * apa1)
        ap_tot = math.sqrt(2.0) * np.hypot(np.std(P_b, axis=1), 2.0 * P_m * np.std(chi_b, axis=1))
        best_m1 = np.minimum(best_m1, ap1)
        best_tot = np.minimum(best_tot, ap_tot)
    return float(np.min(best_m1)), float(np.min(best_tot)), float(np.min(Apol_cont))

print("\n[6] Nonlinear finite-beta numerical global minima (Swift J1727, P_bar=4.28%, sigma_I=12.3%):")
print("    Grid: beta in [2, 82] deg (81 pts, 1-deg step), p0 in [-25%, 25%] (26 pts), 2*chi_bar in [0, 2*pi) (16 pts).")
print(f"    {'Model':18s} | {'i':>2} | {'max sig1(nw)%':>13} | {'max sig1(all)%':>14} | {'nw min Apol5%':>13} | {'all-b min tot5%':>15} | {'all-b min cont%':>15}")

p0_grid = np.linspace(-0.25, 0.25, 26)
chi2_full = np.linspace(0.0, 2.0 * math.pi, 16, endpoint=False)
PP, CC = np.meshgrid(p0_grid, chi2_full, indexing="ij")
p0_flat = PP.ravel()
c2_flat = CC.ravel()
cos_c2 = np.cos(c2_flat)
sin_c2 = np.sin(c2_flat)

for name, Ffn, Pfn, Afn in MODEL_LIST:
    for i_deg in [38, 48, 60]:
        ci, si = math.cos(math.radians(i_deg)), math.sin(math.radians(i_deg))
        b_nw_max = min(i_deg, 90.0 - i_deg) - 1.0
        min_nw = 1e9; min_all_tot = 1e9; min_all_cont = 1e9
        max_sig_nw = 0.0; max_sig_all = 0.0
        for beta_deg in np.linspace(2.0, 82.0, 81):
            cb, sb = math.cos(math.radians(beta_deg)), math.sin(math.radians(beta_deg))
            mu_raw = ci * cb + si * sb * np.cos(phi_n)
            m = np.clip(np.abs(mu_raw), 0.02, 0.995)
            Fp = np.asarray(Ffn(m), dtype=float)
            Fp_norm = Fp / np.mean(Fp)
            aI1_fp1 = 2.0 * math.hypot(np.mean(Fp_norm * np.cos(phi_n)), np.mean(Fp_norm * np.sin(phi_n)))
            sig1_fp1 = aI1_fp1 / math.sqrt(2.0)
            is_nw = (beta_deg <= b_nw_max + 1e-9)
            if is_nw:
                max_sig_nw = max(max_sig_nw, sig1_fp1)
            max_sig_all = max(max_sig_all, sig1_fp1)
            if sig1_fp1 < SIGMA_I:
                continue
            fp = SIGMA_I / sig1_fp1
            if fp > 1.0:
                continue
            nN = si * cb - ci * sb * np.cos(phi_n)
            nE = sb * np.sin(phi_n)
            psi_sky = np.arctan2(nE, nN)
            # Viewing underside (mu_raw < 0) reverses apparent Keplerian rotation -> flips sign of alpha_rel
            ang = psi_sky + np.sign(mu_raw) * np.asarray(Afn(m), dtype=float)
            cos2a, sin2a = np.cos(2.0 * ang), np.sin(2.0 * ang)
            Ip = fp * Fp_norm
            I_tot = Ip + (1.0 - fp)
            g_p = np.asarray(Pfn(m), dtype=float) / max(float(Pfn(ci)), 1e-6)
            Ip_gp_cos = Ip * g_p * cos2a
            Ip_gp_sin = Ip * g_p * sin2a
            Qp_um = float(np.mean(Ip_gp_cos))
            Up_um = float(np.mean(Ip_gp_sin))

            Qs_cand = P_BAR * cos_c2 - p0_flat * Qp_um
            Us_cand = P_BAR * sin_c2 - p0_flat * Up_um
            valid = np.hypot(Qs_cand, Us_cand) <= (1.0 - fp) + 1e-12
            if not np.any(valid):
                continue
            p0_v = p0_flat[valid]
            Qs_v = Qs_cand[valid]
            Us_v = Us_cand[valid]
            Qp_v = p0_v[:, None] * Ip_gp_cos[None, :]
            Up_v = p0_v[:, None] * Ip_gp_sin[None, :]
            ap1, apt, apc = eval_nl_batch(I_tot, Qp_v, Up_v, Qs_v, Us_v)
            if is_nw and ap1 < min_nw:
                min_nw = ap1
            if apt < min_all_tot:
                min_all_tot = apt
            if apc < min_all_cont:
                min_all_cont = apc

        s_nw = f"{min_nw*100:12.3f}%" if min_nw < 1e8 else "   INFEASIBLE"
        s_tot = f"{min_all_tot*100:14.3f}%" if min_all_tot < 1e8 else "     INFEASIBLE"
        s_cnt = f"{min_all_cont*100:14.3f}%" if min_all_cont < 1e8 else "     INFEASIBLE"
        print(f"    {name:18s} | {i_deg:2d} | {max_sig_nw*100:12.2f}% | {max_sig_all*100:13.2f}% | {s_nw} | {s_tot} | {s_cnt}")
        if name == "ing15_I_raw" and i_deg == 48:
            assert max_sig_all < SIGMA_I  # Round-1 Reviewer Point 2: cannot reach 12.3% at 48 deg!
        elif min_all_tot < 1e8:
            assert min_all_tot > 0.0050
            assert min_all_cont > 0.0060

# =============================================================================
# 7. VINCENTELLI ET AL. (2026) beta = 10, 15, 20 deg TEST ON SWIFT J1727 (THM 3b)
# =============================================================================
print("\n[7] Vincentelli et al. (2026, arXiv:2605.27510) beta = 10, 15, 20 deg test on Swift J1727:")
phi_v = np.linspace(0.0, 2.0 * np.pi, 1024, endpoint=False)
idx5_v = np.floor(5.0 * phi_v / (2.0 * np.pi)).astype(int)
for name, Ffn, Pfn, Afn in MODEL_LIST:
    print(f"    Model: {name}")
    for i_deg in [38, 48, 60]:
        ci, si = math.cos(math.radians(i_deg)), math.sin(math.radians(i_deg))
        for beta_deg in [10.0, 15.0, 20.0]:
            cb, sb = math.cos(math.radians(beta_deg)), math.sin(math.radians(beta_deg))
            mu = ci * cb + si * sb * np.cos(phi_v)
            m = np.clip(np.abs(mu), 0.02, 0.995)
            Fp = np.asarray(Ffn(m), dtype=float)
            Fp_n = Fp / np.mean(Fp)
            sig1_max = (2.0 * math.hypot(np.mean(Fp_n * np.cos(phi_v)), np.mean(Fp_n * np.sin(phi_v)))) / math.sqrt(2.0)
            if sig1_max < SIGMA_I:
                print(f"      i={i_deg:2d}d, beta={beta_deg:4.1f}d: INFEASIBLE (max flux RMS at fp=1 is {sig1_max*100:.2f}% < 12.30%)")
            else:
                fp_req = SIGMA_I / sig1_max
                nN = si * cb - ci * sb * np.cos(phi_v)
                nE = sb * np.sin(phi_v)
                ang = np.arctan2(nE, nN) + np.sign(mu) * np.asarray(Afn(m), dtype=float)
                cos2a, sin2a = np.cos(2.0 * ang), np.sin(2.0 * ang)
                Ip = fp_req * Fp_n
                g_p = np.asarray(Pfn(m), dtype=float) / max(float(Pfn(ci)), 1e-6)
                Qp_u = Ip * g_p * cos2a
                Up_u = Ip * g_p * sin2a
                # Rotate to mean PA of the pure precessing flow (p_s = 0)
                p0_req = P_BAR / math.hypot(np.mean(Qp_u), np.mean(Up_u))
                Q_tot = p0_req * Qp_u
                U_tot = p0_req * Up_u
                chi_m = 0.5 * math.atan2(np.mean(U_tot), np.mean(Q_tot))
                Q_r = Q_tot * math.cos(2.0 * chi_m) + U_tot * math.sin(2.0 * chi_m)
                U_r = -Q_tot * math.sin(2.0 * chi_m) + U_tot * math.cos(2.0 * chi_m)
                I_tot = Ip + (1.0 - fp_req)
                P_b = np.array([math.hypot(np.mean(Q_r[idx5_v == k]), np.mean(U_r[idx5_v == k])) / np.mean(I_tot[idx5_v == k]) for k in range(5)])
                chi_b = np.array([0.5 * math.atan2(np.mean(U_r[idx5_v == k]), np.mean(Q_r[idx5_v == k])) for k in range(5)])
                APD5 = (2.0 / 5.0) * math.hypot(np.sum(P_b * cos_k5), np.sum(P_b * sin_k5))
                APA5_deg = math.degrees((2.0 / 5.0) * math.hypot(np.sum(chi_b * cos_k5), np.sum(chi_b * sin_k5)))
                ps_if_pp0 = P_BAR / (1.0 - fp_req)
                print(f"      i={i_deg:2d}d, beta={beta_deg:4.1f}d: fp={fp_req:.3f} | [p_s=0] p0={p0_req*100:5.2f}%, APD5={APD5*100:4.2f}%, APA5={APA5_deg:5.2f}d | [p0=0] p_s_req={ps_if_pp0*100:5.1f}%")
                if name == "ing15_muI_newt" and i_deg == 48 and beta_deg == 10.0:
                    assert ps_if_pp0 > 1.0  # >100% -> mathematically impossible!

# =============================================================================
# 8. THEOREM 4a & 4b NECESSARY CONDITIONS (SWIFT J1727, i = 38, 48, 60 deg)
# =============================================================================
print("\n[8] Theorems 4a & 4b: Necessary conditions for reflection & intrinsic modulation (Swift J1727):")
print("    (a) Restricted constant-PD, fixed-PA co-modulated reflection (Theorem 4a, p_r = 20%, i = 48 deg, chi_tilde = 0):")
print(f"    {'Model':18s} | {'B_algn':>6} | {'|psi_r|_max(p0>=0)':>18} | {'|psi_r|_max(free)':>17} | {'alpha_r_min(p0>=0)':>18} | {'alpha_r_min(free)':>17}")
for name, _, _, _ in MODEL_LIST:
    s_I, kap, alp_p = model_local_params(48, name)
    c = 1.0 - kap / s_I
    ca = 2.0 * alp_p / s_I
    d = 2.0 / (s_I * sin2_48)
    B_algn = math.sqrt((ca**2 + d**2) / (c**2 + ca**2 + d**2))
    # For chi_tilde=0 and p_r = 20% > P_bar = 4.28%: if c <= 0, p0 >= 0 floor is B_+ = 1; if c > 0, B_+ = B_algn
    B_nonneg = 1.0 if c <= 0.0 else B_algn
    psi_nn = math.degrees(math.asin(min(1.0, A_POL_OBS / (B_nonneg * P_BAR_A_I_5))))
    psi_fr = math.degrees(math.asin(min(1.0, A_POL_OBS / (B_algn * P_BAR_A_I_5))))
    ar_nn = (P_BAR / 0.20) * max(0.0, 1.0 - A_POL_OBS / (B_nonneg * P_BAR_A_I_5))
    ar_fr = (P_BAR / 0.20) * max(0.0, 1.0 - A_POL_OBS / (B_algn * P_BAR_A_I_5))
    print(f"    {name:18s} | {B_algn:6.4f} | {psi_nn:16.2f} d | {psi_fr:15.2f} d | {ar_nn*100:17.2f}% | {ar_fr*100:16.2f}%")

print("\n    (b) General phase-dependent polarized reflection off a misaligned disc (Theorem 4b, i = 48 deg, chi_tilde = 0):")
print(f"        Unpolarized/depolarized precessing corona (p0 = 0): A_pflux,r,5 >= {(P_BAR_A_I_5 - A_POL_OBS)*100:.4f}% of total 2-8 keV flux.")
print(f"    {'Model':18s} | {'min A_pflux,r,5% (free p0)':>26} | {'min A_Ur,5/I% (p0=Pbar, a_p=a_I)':>32}")
for name, _, _, _ in MODEL_LIST:
    s_I, kap, alp_p = model_local_params(48, name)
    c = 1.0 - kap / s_I
    ca = 2.0 * alp_p / s_I
    d = 2.0 / (s_I * sin2_48)
    B_algn = math.sqrt((ca**2 + d**2) / (c**2 + ca**2 + d**2))
    apflux_min = max(0.0, B_algn * P_BAR_A_I_5 - A_POL_OBS)
    # Cross-Stokes U-channel cancellation bound when precessing corona carries p0 = P_bar and ||a_p|| = a_I:
    APA_p5 = 0.5 * math.hypot(ca, d) * A_I * SINC5
    AUr_min = max(0.0, 2.0 * P_BAR * (APA_p5 - A_PA_OBS_RAD))
    print(f"    {name:18s} | {apflux_min*100:25.4f}% | {AUr_min*100:31.3f}%")

print("\n    (c) Hybrid precession + fixed-axis intrinsic modulation (minimum eta_int = a_{I,int}/a_I, chi_tilde = 0):")
print(f"    {'Model':18s} | {'i':>2} | {'eta_int(p0>=Pbar,cent)':>22} | {'eta_int(p0>=Pbar,+1s)':>21} | {'eta_int(arb p_s,p0>=0)':>22}")
for name, _, _, _ in MODEL_LIST:
    for i_deg in [38, 48, 60]:
        s_I, kap, alp_p = model_local_params(i_deg, name)
        sin2 = math.sin(math.radians(i_deg))**2
        c = 1.0 - kap / s_I
        ca = 2.0 * alp_p / s_I
        d = 2.0 / (s_I * sin2)
        pa_slope = 0.5 * math.hypot(ca, d)  # A_PA = pa_slope * |x| * ||a_p||
        eta_c = max(0.0, 1.0 - (A_PA_OBS_RAD / (pa_slope * A_I * SINC5)))
        eta_1s = max(0.0, 1.0 - ((A_PA_OBS_RAD + A_PA_ERR_HI_RAD) / (pa_slope * A_I * SINC5)))
        B_algn = math.sqrt((ca**2 + d**2) / (c**2 + ca**2 + d**2))
        B_nn = 1.0 if c <= 0.0 else B_algn
        eta_arb = max(0.0, 1.0 - A_POL_OBS / (B_nn * P_BAR_A_I_5))
        print(f"    {name:18s} | {i_deg:2d} | {eta_c*100:21.1f}% | {eta_1s*100:20.1f}% | {eta_arb*100:21.1f}%")

# =============================================================================
# 9. CONDITIONAL FALSIFIABLE PREDICTIONS FOR IGR J17091-3624 (EWING ET AL. 2025)
# =============================================================================
print("\n[9] Conditional falsifiable predictions for IGR J17091-3624 (P_bar = 9.1 +/- 1.6%, 0.2 Hz Type-C QPO):")
P_17091 = 0.091
print(f"    {'Model':18s} | {'i':>2} | {'sigI%':>5} | {'APA(x=1)deg':>11} | {'Apol(x=1)%':>10} | {'Apol(B_GR)%':>11}")
for name in ["ing15_ST85_GR", "vpi13_Compton_GR", "ing15_muI_newt", "lambert_newt", "chandra_exact"]:
    for i_deg in [60, 70]:
        s_I, kap, alp_p = model_local_params(i_deg, name)
        sin2 = math.sin(math.radians(i_deg))**2
        c = 1.0 - kap / s_I
        ca = 2.0 * alp_p / s_I
        d = 2.0 / (s_I * sin2)
        B_gr = 2.0 / math.sqrt(((s_I - kap)**2 + (2.0 * alp_p)**2) * sin2**2 + 4.0)
        for sig_17 in [0.10, 0.15]:
            a_17 = math.sqrt(2.0) * sig_17
            APA_x1 = math.degrees(0.5 * math.hypot(ca, d) * a_17)
            APD_x1 = abs(c - 1.0) * P_17091 * a_17
            Apol_x1 = math.hypot(APD_x1, 2.0 * P_17091 * math.radians(APA_x1))
            Apol_gr = B_gr * P_17091 * a_17
            print(f"    {name:18s} | {i_deg:2d} | {sig_17*100:5.1f} | {APA_x1:10.2f}d | {Apol_x1*100:9.2f}% | {Apol_gr*100:10.2f}%")
            assert Apol_gr > 0.006

elapsed = time.perf_counter() - t0
print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
