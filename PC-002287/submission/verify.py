#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-002287:
Short-delay (<1 Gyr) functional shape of the Type Ia supernova delay-time distribution.

Dependencies: Python 3 standard library + numpy + scipy only (zero network access).
Reproduces every analytical identity, synthetic Monte Carlo test, published baseline check,
multi-dataset hierarchical Bayesian inference, systematic error budget, quantification of
Zapartas et al. (2017)'s binary late-CCSN proposal for the Magellanic Clouds, and
progenitor-stratified analysis reported in SOLUTION.md, and asserts all core claims.
"""

import os

# Prevent OpenBLAS/OMP thread oversubscription on high-core hosts before importing NumPy/SciPy.
for _env_var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_env_var, "1")

import time
import numpy as np
from scipy.integrate import cumulative_trapezoid, quad
from scipy.optimize import minimize
from scipy.special import erf, erfinv, logsumexp

t0_start = time.time()
rng = np.random.default_rng(20261229)

print("=" * 80)
print("  PC-002287 VERIFICATION SUITE")
print("=" * 80)

# ==============================================================================
# PART 0: COSMOLOGY & CHILDRESS+2014 / WISEMAN+2021 MASS-ASSEMBLY ODE
# ==============================================================================
H0_Gyr = 70.0 / 977.79222168  # flat LCDM: H0 = 70 km/s/Mpc in Gyr^-1
Om, OL = 0.3, 0.7
z_grid = np.linspace(0.0, 20.0, 20001)
dt_dz = 1.0 / (H0_Gyr * (1.0 + z_grid) * np.sqrt(Om * (1.0 + z_grid) ** 3 + OL))
tlb_grid = np.concatenate([[0.0], cumulative_trapezoid(dt_dz, z_grid)])
t_univ = float(tlb_grid[-1])  # 13.462 Gyr
t_cos_grid = t_univ - tlb_grid


def t_of_z(z):
    return np.interp(z, z_grid, t_cos_grid)


def z_of_tcos(tc):
    return np.interp(tc, t_cos_grid[::-1], z_grid[::-1])


def build_c14_tracks(z_obs=0.50, sigma_Q=1.1, smz_gamma=0.70, dt_step=0.02):
    """Childress, Wolf & Zahid (2014, arXiv:1409.2951) / Wiseman et al. (2021, arXiv:2105.11954 Eqs. 7-13)."""
    t_z = t_of_z(z_obs)
    t_st = np.arange(0.0, t_z, dt_step)
    tlb_st = t_z - t_st
    z_st = z_of_tcos(t_st)
    tau_st = np.arange(len(t_st)) * dt_step * 1000.0  # Myr
    f_ml = 0.046 * np.log(tau_st / 0.276 + 1.0)
    df_ml = np.diff(f_ml, prepend=0.0)

    if z_obs < 0.1:
        tf_grid = np.concatenate([np.linspace(1.0, 10.0, 91), np.linspace(10.05, t_z - 0.1, 60)])
    else:
        tf_grid = np.concatenate([np.linspace(0.5, 6.0, 56), np.linspace(6.05, t_z - 0.1, 45)])

    sfhs, Ms = [], []
    for tf_lb in tf_grid:
        i0 = int(np.searchsorted(t_st, t_z - tf_lb))
        M = 1e6
        sfr_h = np.zeros(len(t_st))
        for i in range(i0, len(t_st)):
            zi = z_st[i]
            psi_mz = (
                (M / 1e10) ** smz_gamma
                * np.exp(1.9 * zi)
                / (np.exp(1.7 * (zi - 2.0)) + np.exp(0.2 * (zi - 2.0)))
            )
            logMq = 10.077 + 0.636 * zi
            pQ = 0.5 * (1.0 - erf((np.log10(max(M, 1e5)) - logMq) / sigma_Q))
            sfr = pQ * psi_mz
            sfr_h[i] = sfr
            dMf = sfr * (dt_step * 1e9)
            dMl = np.dot(sfr_h[i0:i] * (dt_step * 1e9), df_ml[i - i0 : 0 : -1]) if i > i0 else 0.0
            M = max(M + dMf - dMl, 1e5)
        if 8.0 <= np.log10(M) <= 11.5:
            sfhs.append(sfr_h)
            Ms.append(M)
    return np.array(sfhs), np.array(Ms), np.maximum(tlb_st - 0.5 * dt_step, 1e-3), dt_step


# ==============================================================================
# MODULE 1: CAALAM I (arXiv:2610.23340) MATHEMATICAL AUDIT & CONSISTENT REPAIR
# ==============================================================================
print("\n[MODULE 1] CAALAM I (arXiv:2610.23340) MATHEMATICAL AUDIT & CONSISTENT REPAIR")
caalam_edges = np.array([30.0, 100.0, 330.0, 1100.0, 3600.0, 11700.0, 13350.0])  # Myr
caalam_dt = np.diff(caalam_edges)
caalam_tgeom = np.sqrt(caalam_edges[:-1] * caalam_edges[1:])


def theil_L(x):
    x = np.asarray(x, dtype=float)
    return float(np.log(np.mean(x)) - np.mean(np.log(x)))


def fit_simplex_dtd(M_host, dt_bins, W_pop=None):
    """Maximize either CAALAM host-only likelihood (W_pop=None) or consistent CSFH-denominator likelihood."""
    def obj_and_grad(u):
        e = np.exp(u - np.max(u))
        w = e / np.sum(e)
        phi = w / dt_bins
        lam = np.maximum(M_host @ phi, 1e-300)
        if W_pop is None:
            S = np.sum(lam)
            val = -np.sum(np.log(lam) - np.log(S))
            g_phi = -np.sum(M_host / lam[:, None], axis=0) + len(lam) * np.sum(M_host, axis=0) / S
        else:
            S = float(np.dot(W_pop, phi))
            val = -np.sum(np.log(lam) - np.log(S))
            g_phi = -np.sum(M_host / lam[:, None], axis=0) + len(lam) * W_pop / S
        g_w = g_phi / dt_bins
        g_u = w * (g_w - np.dot(w, g_w))
        return float(val), g_u

    best_res = None
    inits = [
        np.zeros(len(dt_bins)),
        np.linspace(1.5, -1.5, len(dt_bins)),
        np.linspace(-1.5, 1.5, len(dt_bins)),
    ]
    for u0 in inits:
        res = minimize(obj_and_grad, u0, jac=True, method="BFGS", options={"gtol": 1e-10})
        if best_res is None or res.fun < best_res.fun:
            best_res = res
    e = np.exp(best_res.x - np.max(best_res.x))
    w = e / np.sum(e)
    phi = w / dt_bins
    return w, phi, float(-best_res.fun)


# --- Theorem 1: Theil-L dispersion identity and nonzero asymptotic score at phi* ---
M_t1 = rng.lognormal(0.0, 1.0, size=(500, 6))
phi_t1 = np.array([3.5, 1.0, 0.25, 0.07, 0.02, 0.01])
lam_t1 = M_t1 @ phi_t1
ell_dir = float(np.sum(np.log(lam_t1 / np.sum(lam_t1))))
ell_th = len(lam_t1) * (-np.log(len(lam_t1)) - theil_L(lam_t1))
err_theil = abs(ell_dir - ell_th)
assert err_theil < 1e-11
print(f"  Theorem 1a (Theil-L identity): |ell_CAALAM - K(-ln K - T_L)| = {err_theil:.2e}")

N_pop_t1 = 100000
z_m = rng.normal(0.0, 1.0, size=N_pop_t1)
M_pop_t1 = np.exp(
    2.0 * z_m[:, None] * np.array([0.4, 0.5, 0.6, 0.8, 1.0, 1.1])
    + rng.normal(0.0, 0.5, size=(N_pop_t1, 6))
)
r_pop_t1 = M_pop_t1 @ phi_t1
w_host_t1 = r_pop_t1 / np.sum(r_pop_t1)
grad_ana = (
    np.mean(M_pop_t1, axis=0) / np.mean(r_pop_t1)
    - np.mean(M_pop_t1 * r_pop_t1[:, None], axis=0) / np.mean(r_pop_t1 ** 2)
)


def ell_pop_caalam(phi):
    lam = M_pop_t1 @ phi
    return float(np.sum(w_host_t1 * np.log(lam)) - np.log(np.sum(w_host_t1 * lam)))


eps_fd = 1e-6
grad_num = np.array(
    [
        (ell_pop_caalam(phi_t1 + eps_fd * np.eye(6)[b]) - ell_pop_caalam(phi_t1 - eps_fd * np.eye(6)[b]))
        / (2.0 * eps_fd)
        for b in range(6)
    ]
)
grad_err = float(np.max(np.abs(grad_ana - grad_num)))
assert grad_err < 1e-8 and np.max(np.abs(grad_ana)) > 0.1
print(f"  Theorem 1b (Asymptotic score at phi*): max |analytic - FD| = {grad_err:.2e}")
print(f"             Score vector at phi* = {np.round(grad_ana, 4)} (nonzero => inconsistent)")

# --- Theorem 2: Blindness under M _|_ f (CAALAM Appendix A Table A.1) ---
archetypes = np.array([
    [0.15, 0.50, 0.25, 0.07, 0.02, 0.01],  # Young 10%
    [0.05, 0.15, 0.35, 0.30, 0.12, 0.03],  # Intermediate 10%
    [0.01, 0.02, 0.05, 0.15, 0.50, 0.27],  # Old 25%
    [0.02, 0.08, 0.55, 0.25, 0.08, 0.02],  # Burst 30%
    [0.01, 0.01, 0.03, 0.10, 0.40, 0.45],  # Quenched 5%
    [0.02, 0.08, 0.20, 0.35, 0.30, 0.05],  # Green Valley 20%
])
arch_p = np.array([0.10, 0.10, 0.25, 0.30, 0.05, 0.20])
N_a1 = 200000
arch_idx = rng.choice(6, size=N_a1, p=arch_p)
gam_draws = rng.gamma(archetypes[arch_idx] * 10.0, 1.0)
f_a1 = gam_draws / np.sum(gam_draws, axis=1, keepdims=True)
M_a1 = (10.0 ** rng.uniform(8.0, 11.5, size=N_a1))[:, None] * f_a1
W_a1 = M_a1.sum(axis=0)
phi_flat_yr = 1.0 / (caalam_dt.sum() * 1e6)  # 7.508e-11 yr^-1

print("\n  Theorem 2 (Blindness on CAALAM Table A.1, N_pop=200,000, K=20,000 hosts):")
for tname, w_true in [
    ("True t^-1.1 PL", np.abs(caalam_edges[1:] ** (-0.1) - caalam_edges[:-1] ** (-0.1))),
    ("True t^-1.5 PL", np.abs(caalam_edges[1:] ** (-0.5) - caalam_edges[:-1] ** (-0.5))),
    ("True 100-330 spike", np.array([0.02, 0.62, 0.05, 0.16, 0.13, 0.01])),
]:
    w_t = w_true / np.sum(w_true)
    phi_t = w_t / caalam_dt
    rates = M_a1 @ phi_t
    Mh = M_a1[rng.choice(N_a1, size=20000, replace=True, p=rates / rates.sum())]
    wc, phic, _ = fit_simplex_dtd(Mh, caalam_dt, W_pop=None)
    wp, _, _ = fit_simplex_dtd(Mh, caalam_dt, W_pop=W_a1)
    sl_c = float(np.polyfit(np.log10(caalam_tgeom), np.log10(np.maximum(phic, 1e-30)), 1)[0])
    l1_c = 0.5 * float(np.sum(np.abs(wc - w_t)))
    l1_p = 0.5 * float(np.sum(np.abs(wp - w_t)))
    max_flat_dev = float(np.max(np.abs(phic * 1e-6 / phi_flat_yr - 1.0)))
    print(
        f"    {tname:18s} | true w2={w_t[1]:.3f} (f<1.1={w_t[:3].sum():.3f}) | "
        f"CAALAM w2={wc[1]:.3f} (slope={sl_c:+.3f}, dev_flat={max_flat_dev:.3f}, TV={l1_c:.3f}) | "
        f"CSFH-FIX w2={wp[1]:.3f} (f<1.1={wp[:3].sum():.3f}, TV={l1_p:.3f})"
    )
    assert abs(sl_c) < 0.05 and max_flat_dev < 0.15 and l1_c > 0.50
    assert l1_p < 0.08 and abs(wp[1] - w_t[1]) < 0.05

# --- Theorem 3: Downsizing artifact, recent-SFR scatter peak shift, & SED pathology ---
sfhs_z0, Ms_z0, tlb_z0, dt_z0 = build_c14_tracks(z_obs=0.03, sigma_Q=1.1, smz_gamma=0.70, dt_step=0.01)
M_tr_z0 = np.zeros((len(Ms_z0), 6))
tlb_z0_Myr = tlb_z0 * 1000.0
for b in range(6):
    mask = (tlb_z0_Myr >= caalam_edges[b]) & (tlb_z0_Myr < caalam_edges[b + 1])
    M_tr_z0[:, b] = sfhs_z0[:, mask].sum(axis=1) * (dt_z0 * 1e9)
order = np.argsort(Ms_z0)
logM_tr = np.log10(Ms_z0[order])
M_tr_s = M_tr_z0[order]

# Baldry+2012 (arXiv:1111.5707; adopted in Wiseman+2021 Sec. 5.1.1) double-Schechter SMF on logM in [8.0, 11.5]
logM_grid = np.linspace(8.0, 11.5, 3501)
M_grid = 10.0 ** logM_grid
Ms_b12 = 10.0 ** 10.66
smf_b12 = (
    np.log(10.0)
    * np.exp(-M_grid / Ms_b12)
    * (3.96e-3 * (M_grid / Ms_b12) ** (1.0 - 0.35) + 0.79e-3 * (M_grid / Ms_b12) ** (1.0 - 1.47))
)
smf_b12 /= smf_b12.sum()

N_down = 120000
logM_d = rng.choice(logM_grid, size=N_down, p=smf_b12)
M_down = np.zeros((N_down, 6))
for b in range(6):
    M_down[:, b] = 10.0 ** np.interp(logM_d, logM_tr, np.log10(np.maximum(M_tr_s[:, b], 1.0)))
M_down *= 10.0 ** rng.normal(0.0, 0.25, size=M_down.shape)
W_down = M_down.sum(axis=0)

# Variant with stochastic recent-SFR / UV scatter (0.8 dex) in 30-100 Myr on Wiseman/Childress downsizing tracks
M_down_burst = M_down.copy()
M_down_burst[:, 0] *= 10.0 ** rng.normal(0.0, 0.80, size=N_down)
W_down_burst = M_down_burst.sum(axis=0)

print("\n  Theorem 3a (Synthetic Downsizing & Recent-SFR Scatter Mocks, K=10,000 hosts):")
w_t11_ca = np.abs(caalam_edges[1:] ** (-0.1) - caalam_edges[:-1] ** (-0.1))
w_t11_ca /= w_t11_ca.sum()
w_flat_ca = caalam_dt / caalam_dt.sum()
w_tardy_ca = np.array([0.0, 0.0, 0.0, caalam_dt[3], caalam_dt[4], caalam_dt[5]])
w_tardy_ca /= w_tardy_ca.sum()

for label, M_u, W_u, w_t, check_mode in [
    ("Downsizing + TRUE FLAT (alpha=0)", M_down, W_down, w_flat_ca, "spurious_prompt"),
    ("Downsizing + TRUE PURE TARDY (>1.1 Gyr)", M_down, W_down, w_tardy_ca, "spurious_prompt"),
    ("Downsizing + TRUE t^-1.1 PL", M_down, W_down, w_t11_ca, "spurious_prompt"),
    ("Downsizing + bursty 30-100Myr + TRUE FLAT", M_down_burst, W_down_burst, w_flat_ca, "bin2_spike"),
    ("Downsizing + bursty 30-100Myr + TRUE t^-1.1", M_down_burst, W_down_burst, w_t11_ca, "bin2_spike"),
]:
    phi_t = w_t / caalam_dt
    rates = M_u @ phi_t
    Mh = M_u[rng.choice(N_down, size=10000, replace=True, p=rates / rates.sum())]
    wc, phic, _ = fit_simplex_dtd(Mh, caalam_dt, W_pop=None)
    wp, _, _ = fit_simplex_dtd(Mh, caalam_dt, W_pop=W_u)
    t_L_bins = [theil_L(Mh[:, b]) for b in range(6)]
    phi2_over_phi3 = float(phic[1] / max(phic[2], 1e-30))
    print(f"    {label}:")
    print(f"      Host bin Theil-L = {np.round(t_L_bins, 2)}")
    print(f"      TRUE     w={np.round(w_t, 3)} | f(<1.1Gyr)={w_t[:3].sum():.3f}")
    print(
        f"      CAALAM   w={np.round(wc, 3)} | f(<1.1Gyr)={wc[:3].sum():.3f}  "
        f"[bin2 100-330 Myr = {wc[1]:.3f}, phi2/phi3 = {phi2_over_phi3:.2f}]"
    )
    print(f"      CSFH-FIX w={np.round(wp, 3)} | f(<1.1Gyr)={wp[:3].sum():.3f}")
    if check_mode == "spurious_prompt":
        assert wc[:3].sum() > 0.75 and abs(wp[:3].sum() - w_t[:3].sum()) < 0.05
    elif check_mode == "bin2_spike":
        assert wc[1] > 0.40 and wc[0] < 0.05 and wc[1] > 10.0 * wc[0] and abs(wp[1] - w_t[1]) < 0.06

# Theorem 3b: SED model-comparison invalidity (K=963 hosts, synthetic dispersion-compression test)
phi_t11_ca = w_t11_ca / caalam_dt
rates_q = M_down_burst @ phi_t11_ca
h963 = M_down_burst[rng.choice(N_down, size=963, replace=True, p=rates_q / rates_q.sum())]
_, _, ell_true_sed = fit_simplex_dtd(h963, caalam_dt, W_pop=None)
h963_bad = h963.copy()
gmean_b1 = np.exp(np.mean(np.log(h963_bad[:, 1])))
h963_bad[:, 1] = gmean_b1 * (h963_bad[:, 1] / gmean_b1) ** 0.5
_, _, ell_bad_sed = fit_simplex_dtd(h963_bad, caalam_dt, W_pop=None)
dlogL_sed = ell_bad_sed - ell_true_sed
assert dlogL_sed > 50.0
print(f"\n  Theorem 3b (SED Model-Comparison Pathology, K=963 synthetic hosts):")
print(f"    True SFH max log L_CAALAM      = {ell_true_sed:.2f}")
print(f"    Corrupted SFH max log L_CAALAM = {ell_bad_sed:.2f}")
print(f"    Delta log L (corrupted - true) = {dlogL_sed:+.2f} (corrupted SED wins via smaller T_L)")

# --- Theorem 4: Closed-form SFH-sensitivity Jacobian C * dln(phi_hat) = -M * dln(W_pop) ---
r_d = M_down @ phi_t11_ca
w_h_ex = r_d / np.sum(r_d)
p_mat = (M_down * phi_t11_ca[None, :]) / r_d[:, None]
q_vec = (W_down * phi_t11_ca) / np.dot(W_down, phi_t11_ca)
assert np.max(np.abs(w_h_ex @ p_mat - q_vec)) < 1e-12
C_mat = (p_mat.T * w_h_ex) @ p_mat - np.outer(q_vec, q_vec)
M_mat = np.diag(q_vec) - np.outer(q_vec, q_vec)
A_amp = np.linalg.pinv(C_mat, rcond=1e-10) @ M_mat
eigvals_amp = np.sort(np.real(np.linalg.eigvals(A_amp)))
assert np.all(eigvals_amp[1:] > 1.0)


def solve_pop_newton(W_vec):
    th = np.log(phi_t11_ca) - np.log(phi_t11_ca[0])
    for _ in range(30):
        phi = np.exp(th)
        lam = M_down @ phi
        P = (M_down * phi[None, :]) / lam[:, None]
        q = (W_vec * phi) / np.dot(W_vec, phi)
        g = (w_h_ex @ P) - q
        if np.max(np.abs(g)) < 1e-14:
            break
        Ep = w_h_ex @ P
        H = (np.diag(Ep) - (P.T * w_h_ex) @ P) - (np.diag(q) - np.outer(q, q))
        th[1:] += np.linalg.solve(H[1:, 1:], -g[1:])
    phi = np.exp(th)
    return phi / np.dot(phi, caalam_dt)


eps_w = 1e-5
W_pert = W_down.copy()
W_pert[1] *= np.exp(eps_w)
phi_0 = solve_pop_newton(W_down)
phi_1 = solve_pop_newton(W_pert)
dln_phi_num = (np.log(phi_1) - np.log(phi_0)) / eps_w
dln_phi_num -= np.mean(dln_phi_num)
dln_phi_ana = -A_amp[:, 1]
dln_phi_ana -= np.mean(dln_phi_ana)
jac_err = float(np.max(np.abs(dln_phi_num - dln_phi_ana)))
assert jac_err < 1e-3
print(f"\n  Theorem 4 (Closed-Form SFH-Sensitivity Jacobian C dln(phi) = -M dln(W_pop)):")
print(f"    Amplification eigenvalues (5 nontrivial modes): {np.round(eigvals_amp[1:], 2)}")
print(f"    Mean-centered diagonal d(ln phi_b)/d(ln W_b):   {np.round(-np.diag(A_amp), 2)}")
print(f"    Max |Newton FD - analytic| Jacobian error:      {jac_err:.2e}")

# ==============================================================================
# MODULE 2: PUBLISHED REPRODUCTIONS & DES SFH SYSTEMATIC CALIBRATION
# ==============================================================================
print("\n[MODULE 2] PUBLISHED REPRODUCTIONS & DES SFH SYSTEMATIC CALIBRATION")

# 7 Published CSFH parameterizations (Kroupa 2001 IMF; Salpeter->Kroupa = 0.66)
CSFH = {
    "MF17": (0.0100, 3.20, 2.60, 6.20),
    "MD14": (0.0150 * 0.66, 2.90, 2.70, 5.60),
    "MD14_S20": (0.0130 * 0.66, 2.60, 3.20, 6.10),
    "Driver18": (0.0140 * 0.66, 2.50, 3.30, 6.20),
    "Wu18_FIR": (0.0157 * 0.66, 2.51, 3.64, 5.46),
    "Finkelstein14": (0.0150 * 0.66, 2.90, 2.70, 7.00),
    "Combined_S20": (0.0134 * 0.66, 2.55, 3.30, 6.10),
}


def csfh_z(z, name="MF17"):
    A, B, C, D = CSFH[name]
    return A * (1.0 + z) ** C / (1.0 + ((1.0 + z) / B) ** D)


# Maoz & Graur (2017, arXiv:1703.04540) Table 1: 21 volumetric SN Ia rates
MG17_vol = np.array([
    [0.0000, 0.265, 0.034, 0.033, 0.043, 0.043],
    [0.0375, 0.278, 0.112, 0.083, 0.015, 0.000],
    [0.1000, 0.259, 0.052, 0.044, 0.018, 0.001],
    [0.1100, 0.247, 0.029, 0.026, 0.016, 0.031],
    [0.1500, 0.307, 0.038, 0.034, 0.035, 0.005],
    [0.2000, 0.348, 0.032, 0.030, 0.082, 0.007],
    [0.2600, 0.320, 0.080, 0.080, 0.070, 0.080],
    [0.3500, 0.410, 0.070, 0.070, 0.070, 0.070],
    [0.4500, 0.410, 0.070, 0.070, 0.050, 0.060],
    [0.5500, 0.550, 0.070, 0.070, 0.050, 0.060],
    [0.6500, 0.550, 0.060, 0.060, 0.050, 0.070],
    [0.7500, 0.670, 0.070, 0.070, 0.060, 0.080],
    [0.8500, 0.660, 0.060, 0.060, 0.070, 0.080],
    [0.9500, 0.890, 0.090, 0.090, 0.120, 0.140],
    [1.0500, 0.850, 0.140, 0.140, 0.120, 0.150],
    [1.2300, 0.840, 0.250, 0.280, 0.000, 0.000],
    [1.5900, 0.450, 0.340, 0.220, 0.050, 0.090],
    [1.6100, 0.420, 0.390, 0.230, 0.190, 0.140],
    [1.6900, 1.020, 0.540, 0.370, 0.000, 0.000],
    [1.7500, 0.710, 0.450, 0.290, 0.500, 0.300],
    [2.2500, 0.550, 0.970, 0.410, 0.530, 0.290],
])
vol_obs = MG17_vol[:, 1]
vol_sp = np.hypot(MG17_vol[:, 2], MG17_vol[:, 4])
vol_sm = np.hypot(MG17_vol[:, 3], MG17_vol[:, 5])

N_TAU = 700
u_tau = np.linspace(np.log(0.015), np.log(14.0), N_TAU)
tau_g = np.exp(u_tau)
du_tau = u_tau[1] - u_tau[0]
w_trap_tau = np.ones(N_TAU) * du_tau
w_trap_tau[0] *= 0.5
w_trap_tau[-1] *= 0.5
dtau_g = tau_g * w_trap_tau

K_vol_dict = {}
for cname in CSFH:
    K = np.zeros((len(MG17_vol), N_TAU))
    for i, z in enumerate(MG17_vol[:, 0]):
        tz = t_of_z(z)
        m = tau_g < tz
        K[i, m] = csfh_z(z_of_tcos(tz - tau_g[m]), cname) * dtau_g[m]
    K_vol_dict[cname] = K

# Binned field DTD datasets (Kroupa 2001 IMF, units 1e-13 yr^-1 Msun^-1)
SDSS2 = np.array([
    [0.00, 0.42, 14.0, 3.0, 3.0],
    [0.42, 2.40, 2.51, 0.63, 0.63],
    [2.40, 14.0, 0.183, 0.042, 0.042],
])
LOSS_clean = np.array([
    [0.00, 0.42, 13.6, 11.0, 5.6],
    [0.42, 2.40, 5.5, 4.0, 2.8],
    [2.40, 14.0, 0.30, 0.15, 0.06],
])
LOSS_1dust = np.array([
    [0.00, 0.42, 8.4, 5.4, 3.9],
    [0.42, 2.40, 3.7, 2.2, 1.4],
    [2.40, 14.0, 0.26, 0.08, 0.06],
])
LOSS_2dust = np.array([
    [0.00, 0.42, 2.6, 1.6, 2.0],
    [0.42, 2.40, 2.0, 2.4, 1.2],
    [2.40, 14.0, 0.33, 0.08, 0.05],
])
SDSS_DR7 = np.array([[2.40, 14.0, 0.45, np.hypot(0.06, 0.03), np.hypot(0.06, 0.05)]])

# Totani et al. (2008, arXiv:0804.0909) SXDS Table 2 & Table 4 (10 systematic variants -> Kroupa IMF)
tot_conv_chab = (10.0 / 1.4) * (0.63 / 0.67)
tot_conv_salp = (10.0 / 1.8) / 0.66
tot_conv_solZ = (10.0 / 2.0) / 0.66
tot_table4 = [
    (tot_conv_salp, [2.89, 1.98, 0.84, 0.49, 0.12]),
    (tot_conv_salp, [3.12, 2.87, 0.89, 0.52, 0.56]),
    (tot_conv_salp, [7.18, 2.81, 0.84, 0.45, 0.17]),
    (tot_conv_salp, [2.32, 1.70, 0.77, 0.46, 0.11]),
    (tot_conv_solZ, [1.64, 1.65, 0.74, 0.48, 0.30]),
    (tot_conv_chab, [3.00, 2.56, 0.93, 0.40, 0.30]),
    (tot_conv_salp, [6.43, 4.87, 0.87, 0.36, 0.38]),
    (tot_conv_salp, [3.27, 2.48, 1.00, 0.59, 0.00]),
    (tot_conv_salp, [3.21, 2.21, 0.94, 0.54, 0.14]),
    (tot_conv_salp, [2.58, 1.75, 0.75, 0.43, 0.11]),
]
tot_mat = np.array([c * np.array(v) for c, v in tot_table4])
tot_sys_std = np.append(np.std(tot_mat, axis=0, ddof=1), 0.0)
SXDS = np.array([
    [0.10, 0.25, 3.00 * tot_conv_chab, np.hypot(1.65 * tot_conv_chab, tot_sys_std[0]), np.hypot(1.23 * tot_conv_chab, tot_sys_std[0])],
    [0.25, 0.50, 2.56 * tot_conv_chab, np.hypot(1.15 * tot_conv_chab, tot_sys_std[1]), np.hypot(0.89 * tot_conv_chab, tot_sys_std[1])],
    [0.50, 1.00, 0.93 * tot_conv_chab, np.hypot(0.34 * tot_conv_chab, tot_sys_std[2]), np.hypot(0.27 * tot_conv_chab, tot_sys_std[2])],
    [1.00, 2.00, 0.40 * tot_conv_chab, np.hypot(0.17 * tot_conv_chab, tot_sys_std[3]), np.hypot(0.13 * tot_conv_chab, tot_sys_std[3])],
    [2.00, 4.00, 0.30 * tot_conv_chab, np.hypot(0.48 * tot_conv_chab, tot_sys_std[4]), np.hypot(0.23 * tot_conv_chab, tot_sys_std[4])],
    [4.00, 8.00, 0.00,                 0.84 * tot_conv_chab,                           0.84 * tot_conv_chab],
])

# Galaxy cluster DTD data (Maoz & Graur 2017 Table 2, Kroupa IMF, units 1e-13 yr^-1 Msun^-1)
MG17_clust = np.array([
    [3.1, 2.00, 1.80, 1.50],
    [4.1, 1.20, 1.30, 0.60],
    [5.7, 0.80, 0.72, 0.61],
    [6.6, 0.93, 0.72, 0.61],
    [8.4, 0.57, 0.83, 0.37],
    [8.7, 0.45, 0.13, 0.10],
    [9.5, 0.50, 0.34, 0.25],
    [10.3, 0.30, 0.15, 0.11],
    [11.1, 0.33, 0.14, 0.10],
])

# DES tracks at z=0.50 (baseline sigma_Q=1.1, gamma=0.70) + SFH systematic derivatives
des_sfhs, des_M, des_tlb, des_dt = build_c14_tracks(z_obs=0.50, sigma_Q=1.1, smz_gamma=0.70, dt_step=0.02)
des_logM = np.log10(des_M)
des_mask = (des_logM >= 8.75) & (des_logM <= 11.0)
des_x = des_logM[des_mask]
des_xc = des_x - np.mean(des_x)
des_slope_w = des_xc / np.sum(des_xc ** 2)
des_sfhs_m = des_sfhs[des_mask] * (des_dt * 1e9)


def asym_chi2(pred, obs, sp, sm):
    sig = np.where(pred >= obs, sp, sm)
    return np.sum(((pred - obs) / sig) ** 2, axis=-1)


# Reproduction 1: Maoz & Graur (2017) Volumetric-Only Fit
def repro_mg17_vol():
    def c2(p):
        A, b = p
        psi = np.where(tau_g >= 0.04, A * tau_g ** b, 0.0)
        return float(asym_chi2(K_vol_dict["MF17"] @ psi, vol_obs, vol_sp, vol_sm))
    res = minimize(c2, [1.8, -1.07], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-8})
    A, b = res.x
    m = (tau_g >= 0.04) & (tau_g <= 13.7)
    nm = float(np.sum((A * tau_g[m] ** b) * dtau_g[m]) * 1e-4)
    return float(A), float(b), nm * 1e3, float(res.fun)


A_mg, b_mg, nm_mg, c2_mg = repro_mg17_vol()
assert abs(b_mg - (-1.07)) < 0.05 and abs(nm_mg - 1.3) < 0.1 and c2_mg < 10.0
print(f"  Reproduction 1 (Maoz & Graur 2017 Vol): beta={b_mg:+.3f} (pub -1.07+0.09/-0.08), N/M={nm_mg:.2f}e-3 (pub 1.3+-0.1), chi2={c2_mg:.2f}/19 (pub 7/19)")

# Reproduction 2: Wiseman et al. (2021) DES slope & Childress+2014 SFH systematic calibration
def des_best_beta(sigma_Q, gamma):
    sfhs, Ms, tlb, dt_s = build_c14_tracks(z_obs=0.50, sigma_Q=sigma_Q, smz_gamma=gamma, dt_step=0.02)
    lM = np.log10(Ms)
    m = (lM >= 8.75) & (lM <= 11.0)
    x = lM[m] - np.mean(lM[m])
    sw = x / np.sum(x ** 2)
    sm_m = sfhs[m] * (dt_s * 1e9)

    def sl(b):
        psi = np.where(tlb >= 0.04, tlb ** b, 0.0)
        return float(np.dot(sw, np.log10(np.maximum(sm_m @ psi, 1e-300))))

    res = minimize(lambda p: (sl(p[0]) - 0.63) ** 2, [-1.13], method="Nelder-Mead")
    return float(res.x[0]), sl(-1.13)


b_nom, sl_nom = des_best_beta(1.1, 0.70)
b_sq15, sl_sq15 = des_best_beta(1.5, 0.70)
b_g065, sl_g065 = des_best_beta(1.1, 0.65)
b_g075, sl_g075 = des_best_beta(1.1, 0.75)
sig_des_sfh = float(np.hypot(sl_sq15 - sl_nom, 0.5 * (sl_g075 - sl_g065)))
sig_des_tot = float(np.hypot(0.020, sig_des_sfh))
assert abs(sl_nom - 0.63) < 0.015 and abs(b_g075 - b_nom) > 0.08
print(f"  Reproduction 2 (Wiseman+2021 DES z=0.50): dlog(R_G)/dlog(M*)={sl_nom:.3f} at beta=-1.13 (pub 0.63+-0.02), best beta={b_nom:+.3f}")
print(f"  DES Childress+2014 SFH Systematic Derivatives:")
print(f"    sigma_Q=1.5 (vs 1.1): beta={b_sq15:+.3f} (db={b_sq15-b_nom:+.3f}), slope(-1.13)={sl_sq15:.3f} (dsl={sl_sq15-sl_nom:+.3f})")
print(f"    gamma=0.65 (vs 0.70): beta={b_g065:+.3f} (db={b_g065-b_nom:+.3f}), slope(-1.13)={sl_g065:.3f} (dsl={sl_g065-sl_nom:+.3f})")
print(f"    gamma=0.75 (vs 0.70): beta={b_g075:+.3f} (db={b_g075-b_nom:+.3f}), slope(-1.13)={sl_g075:.3f} (dsl={sl_g075-sl_nom:+.3f})")
print(f"    Combined DES slope uncertainty (stat 0.020 (+) SFH sys {sig_des_sfh:.3f}) -> sig_DES = {sig_des_tot:.3f}")

# Reproduction 3: Maoz & Graur (2017) Cluster-Only Fit (3.1 - 11.1 Gyr)
def repro_mg17_clust():
    def c2(p):
        A, b = p
        pred = A * MG17_clust[:, 0] ** b
        return float(asym_chi2(pred, MG17_clust[:, 1], MG17_clust[:, 2], MG17_clust[:, 3]))
    res = minimize(c2, [8.0, -1.39], method="Nelder-Mead", options={"xatol": 1e-6, "fatol": 1e-8})
    A, b = res.x
    I_obs = float(quad(lambda t: A * t ** b, 3.1, 11.1)[0] * 1e-4)  # Msun^-1 in [3.1, 11.1] Gyr
    I_ext = float(quad(lambda t: A * t ** b, 0.04, 13.7)[0] * 1e-4)
    return float(A), float(b), I_obs * 1e3, I_ext * 1e3, float(res.fun)


A_cl, b_cl, nm_cl_obs, nm_cl_ext, c2_cl = repro_mg17_clust()
assert abs(b_cl - (-1.39)) < 0.15 and c2_cl < 2.0
print(f"  Reproduction 3 (MG17 Clusters, 3.1-11.1 Gyr): beta={b_cl:+.2f} (pub -1.39+0.32/-0.05), chi2={c2_cl:.2f}/7 (pub 0.6/7)")
print(f"    Direct [3.1,11.1] Gyr yield = {nm_cl_obs:.2f}e-3 Msun^-1; extrapolated [0.04,13.7] Gyr = {nm_cl_ext:.1f}e-3 (extreme beta sensitivity!)")

# ==============================================================================
# MODULE 3: VECTORIZED HIERARCHICAL BAYESIAN INFERENCE & MODEL COMPARISON
# ==============================================================================
print("\n[MODULE 3] JOINT MULTI-DATASET HIERARCHICAL BAYESIAN INFERENCE & MODEL COMPARISON")

# Unified amplitude parameter across ALL models:
#   eta = N_Ia / M_* (integrated from t_on to 13.7 Gyr) in units of 10^-3 Msun^-1
#   Log-uniform prior ln(eta) in [ln(0.2), ln(10.0)]
ln_eta_grid = np.linspace(np.log(0.2), np.log(10.0), 81)
eta_grid = np.exp(ln_eta_grid)
d_ln_eta = ln_eta_grid[1] - ln_eta_grid[0]
w_eta = np.ones_like(ln_eta_grid) * d_ln_eta / (ln_eta_grid[-1] - ln_eta_grid[0])
w_eta[0] *= 0.5
w_eta[-1] *= 0.5
log_w_eta = np.log(w_eta)

# 1D log-shift convolution on extended uniform ln(s) = ln(eta) + ln(nu) grid
# Eliminates Gauss-Hermite aliasing when likelihood width < prior width (achieves < 1e-6 accuracy)
K_PAD = 56
ln_s_grid = np.linspace(ln_eta_grid[0] - K_PAD * d_ln_eta, ln_eta_grid[-1] + K_PAD * d_ln_eta, len(ln_eta_grid) + 2 * K_PAD)
s_grid = np.exp(ln_s_grid)
_CONV_CACHE = {}
_LIK_CACHE = {}


def _get_conv_kernel(sig_nu):
    key = round(float(sig_nu), 6)
    if key not in _CONV_CACHE:
        k_use = min(K_PAD, int(np.ceil(5.5 * sig_nu / d_ln_eta)))
        shifts = np.arange(-k_use, k_use + 1)
        u = shifts * d_ln_eta / sig_nu
        log_k = -0.5 * u ** 2 - 0.5 * np.log(2.0 * np.pi) + np.log(d_ln_eta / sig_nu)
        log_k -= logsumexp(log_k)
        idx = np.arange(len(ln_eta_grid))[:, None] + (shifts + K_PAD)[None, :]
        _CONV_CACHE[key] = (idx, log_k)
    return _CONV_CACHE[key]


def marg_binned_batch(p1_batch, obs, sp, sm, sig_nu):
    if sig_nu <= 0.0:
        pred_A = p1_batch[:, None, :] * eta_grid[None, :, None]
        sig = np.where(pred_A >= obs[None, None, :], sp[None, None, :], sm[None, None, :])
        return -0.5 * np.sum(((pred_A - obs[None, None, :]) / sig) ** 2, axis=-1)
    pred = p1_batch[:, None, :] * s_grid[None, :, None]
    sig = np.where(pred >= obs[None, None, :], sp[None, None, :], sm[None, None, :])
    ell = -0.5 * np.sum(((pred - obs[None, None, :]) / sig) ** 2, axis=-1)  # (S, N_s)
    idx, log_k = _get_conv_kernel(sig_nu)
    return logsumexp(ell[:, idx] + log_k[None, None, :], axis=-1)


def _eval_vol_cached(model_name, psi_tau_u, csfh_name, chunk=128):
    key = ("vol", model_name, csfh_name)
    if key not in _LIK_CACHE:
        K_vol = K_vol_dict[csfh_name]
        N_s = psi_tau_u.shape[0]
        out = np.empty((N_s, len(eta_grid)))
        for s0 in range(0, N_s, chunk):
            s1 = min(s0 + chunk, N_s)
            pv1 = psi_tau_u[s0:s1] @ K_vol.T
            pv = pv1[:, None, :] * eta_grid[None, :, None]
            sig_v = np.where(pv >= vol_obs[None, None, :], vol_sp[None, None, :], vol_sm[None, None, :])
            out[s0:s1] = -0.5 * np.sum(((pv - vol_obs[None, None, :]) / sig_v) ** 2, axis=-1)
        _LIK_CACHE[key] = out
    return _LIK_CACHE[key]


def _eval_binned_cached(model_name, dset_key, p1_all, obs, sp, sm, sig_nu, chunk=128):
    key = ("bin", model_name, dset_key, round(float(sig_nu), 6))
    if key not in _LIK_CACHE:
        N_s = p1_all.shape[0]
        out = np.empty((N_s, len(eta_grid)))
        for s0 in range(0, N_s, chunk):
            s1 = min(s0 + chunk, N_s)
            out[s0:s1] = marg_binned_batch(p1_all[s0:s1], obs, sp, sm, sig_nu)
        _LIK_CACHE[key] = out
    return _LIK_CACHE[key]


def _test_conv_acc():
    p_test = np.array([[10.5, 1.9, 0.14]])
    obs, sp, sm = SDSS2[:, 2], SDSS2[:, 3], SDSS2[:, 4]
    max_e = 0.0
    for sn in (0.30, 0.46, 0.50):
        mc = marg_binned_batch(p_test, obs, sp, sm, sn)[0, 40]
        u = np.linspace(-6.0, 6.0, 601)
        du = u[1] - u[0]
        wt = np.ones(601) * du
        wt[0] *= 0.5
        wt[-1] *= 0.5
        lp = -0.5 * u ** 2 - 0.5 * np.log(2.0 * np.pi) + np.log(wt)
        p = p_test[0][None, :] * np.exp(ln_eta_grid[40] + sn * u)[:, None]
        sig = np.where(p >= obs[None, :], sp[None, :], sm[None, :])
        ref = float(logsumexp(lp - 0.5 * np.sum(((p - obs[None, :]) / sig) ** 2, axis=-1)))
        max_e = max(max_e, abs(float(mc) - ref))
    return max_e


conv_err = _test_conv_acc()
assert conv_err < 1e-6
print(f"  1D log-shift nuisance convolution check (sig_nu<=0.50): max |dlogL| = {conv_err:.2e}")


def make_bin_subgrid(t1, t2, t_min=0.04, n=120):
    a = max(t1, t_min)
    if a >= t2:
        return np.array([t2]), np.array([0.0])
    u = np.linspace(np.log(a), np.log(t2), n)
    t = np.exp(u)
    du = u[1] - u[0]
    wt = np.ones(n) * du
    wt[0] *= 0.5
    wt[-1] *= 0.5
    return t, (t * wt) / (t2 - t1)


BIN_SPECS = {"SDSS2": SDSS2, "LOSS": LOSS_clean, "DR7": SDSS_DR7, "SXDS": SXDS}
BIN_GRIDS_40 = {k: [make_bin_subgrid(r[0], r[1], t_min=0.04) for r in arr] for k, arr in BIN_SPECS.items()}
BIN_GRIDS_20 = {k: [make_bin_subgrid(r[0], r[1], t_min=0.02) for r in arr] for k, arr in BIN_SPECS.items()}
BIN_GRIDS_30 = {k: [make_bin_subgrid(r[0], r[1], t_min=0.03) for r in arr] for k, arr in BIN_SPECS.items()}


def pl_bin_avg_exact(t1, t2, beta_arr, ton_arr):
    """Analytic bin average (1/(t2-t1)) int_{max(t1, ton)}^{t2} t^beta dt."""
    a = np.maximum(t1, ton_arr)
    valid = a < t2
    bp1 = beta_arr + 1.0
    near_m1 = np.abs(bp1) < 1e-6
    safe_bp1 = np.where(near_m1, 1.0, bp1)
    val_gen = (t2 ** safe_bp1 - np.maximum(a, 1e-12) ** safe_bp1) / safe_bp1
    val_m1 = np.log(t2 / np.maximum(a, 1e-12))
    out = np.where(near_m1, val_m1, val_gen) / (t2 - t1)
    return np.where(valid, out, 0.0)


def eval_batch(model_name, psi_tau_u, bins_u, des_sl, ifs_t_arr, cfg, return_grid=False):
    N_s = psi_tau_u.shape[0]
    loss_arr = cfg.get("loss_arr", LOSS_clean)
    loss_tag = cfg.get("loss_tag", "clean")
    dust_b1 = cfg.get("dust_b1", 0.0)
    sig_nu = cfg["sig_nu"]
    include_des = cfg.get("include_des", True)
    sig_des = cfg.get("sig_des", sig_des_tot)
    include_sxds = cfg.get("include_sxds", False)
    sig_nu_sxds = cfg.get("sig_nu_sxds", 0.50)
    ifs_mode = cfg.get("ifs_mode", "castrillo")

    offset = np.zeros(N_s)
    if include_des:
        offset += -0.5 * ((des_sl - 0.63) / sig_des) ** 2
    if ifs_mode == "castrillo":
        offset += -0.5 * ((np.log10(ifs_t_arr * 1000.0) - np.log10(46.0)) / 0.74) ** 2
    elif ifs_mode == "chen":
        lt = np.log10(ifs_t_arr * 1000.0)
        s_lt = np.where(lt >= np.log10(120.0), 0.34, 0.51)
        offset += -0.5 * ((lt - np.log10(120.0)) / s_lt) ** 2

    sdss_sp = SDSS2[:, 3].copy()
    sdss_sm = SDSS2[:, 4].copy()
    loss_sp = loss_arr[:, 3].copy()
    loss_sm = loss_arr[:, 4].copy()
    if dust_b1 > 0.0:
        sdss_sp[0] = np.hypot(sdss_sp[0], dust_b1 * SDSS2[0, 2])
        sdss_sm[0] = np.hypot(sdss_sm[0], dust_b1 * SDSS2[0, 2])
        loss_sp[0] = np.hypot(loss_sp[0], dust_b1 * loss_arr[0, 2])
        loss_sm[0] = np.hypot(loss_sm[0], dust_b1 * loss_arr[0, 2])

    dust_tag = f"d{dust_b1:.3f}"
    logL = _eval_vol_cached(model_name, psi_tau_u, cfg["csfh"]).copy()
    logL += _eval_binned_cached(model_name, f"SDSS2_{dust_tag}", bins_u["SDSS2"], SDSS2[:, 2], sdss_sp, sdss_sm, sig_nu)
    logL += _eval_binned_cached(model_name, f"LOSS_{loss_tag}_{dust_tag}", bins_u["LOSS"], loss_arr[:, 2], loss_sp, loss_sm, sig_nu)
    logL += _eval_binned_cached(model_name, "DR7", bins_u["DR7"], SDSS_DR7[:, 2], SDSS_DR7[:, 3], SDSS_DR7[:, 4], sig_nu)
    if include_sxds:
        logL += _eval_binned_cached(model_name, "SXDS", bins_u["SXDS"], SXDS[:, 2], SXDS[:, 3], SXDS[:, 4], sig_nu_sxds)

    logL += offset[:, None]
    logL_marg = logsumexp(logL + log_w_eta[None, :], axis=1)
    chi2_min = -2.0 * np.max(logL, axis=1)
    return logL_marg, chi2_min, (logL if return_grid else None)


def trapz_prior_weights(arr):
    w = np.ones_like(arr, dtype=float)
    w[0] *= 0.5
    w[-1] *= 0.5
    return w / np.sum(w)


def weighted_quantiles(vals, logw, qs=(0.025, 0.16, 0.50, 0.84, 0.95, 0.975)):
    w = np.exp(logw - logsumexp(logw))
    v_u, inv = np.unique(vals, return_inverse=True)
    w_u = np.bincount(inv, weights=w)
    w_u /= np.sum(w_u)
    cdf = np.cumsum(w_u) - 0.5 * w_u
    return [float(np.interp(q, cdf, v_u)) for q in qs]


def build_shape_pack(psi_tau_raw, bins_raw, psi_des_raw, t_on_arr, ifs_t_arr):
    m_all = (tau_g[None, :] >= t_on_arr[:, None]) & (tau_g[None, :] <= 13.7)
    m_lt1 = (tau_g[None, :] >= t_on_arr[:, None]) & (tau_g[None, :] <= 1.0)
    m_lt42 = (tau_g[None, :] >= t_on_arr[:, None]) & (tau_g[None, :] <= 0.42)
    psi_tau_c = np.where(tau_g[None, :] >= t_on_arr[:, None], psi_tau_raw, 0.0)
    I_all = np.sum(psi_tau_c * (m_all * dtau_g[None, :]), axis=1)
    I_lt1 = np.sum(psi_tau_c * (m_lt1 * dtau_g[None, :]), axis=1)
    I_lt42 = np.sum(psi_tau_c * (m_lt42 * dtau_g[None, :]), axis=1)
    scale = 10.0 / np.maximum(I_all, 1e-30)
    psi_tau_u = psi_tau_c * scale[:, None]
    bins_u = {k: v * scale[:, None] for k, v in bins_raw.items()}
    psi_des_c = np.where(des_tlb[None, :] >= t_on_arr[:, None], psi_des_raw, 0.0)
    RG = np.maximum(psi_des_c @ des_sfhs_m.T, 1e-300)
    des_sl = np.log10(RG) @ des_slope_w
    return {
        "psi_tau_u": psi_tau_u,
        "bins_u": bins_u,
        "des_sl": des_sl,
        "ifs_t": ifs_t_arr,
        "f_lt1": I_lt1 / np.maximum(I_all, 1e-30),
        "f_lt042": I_lt42 / np.maximum(I_all, 1e-30),
        "scale_1Gyr": scale,
    }


def eval_bins_from_fn(fn_batch, bin_grids):
    return {k: np.column_stack([fn_batch(t) @ wt for t, wt in gl]) for k, gl in bin_grids.items()}


# Precompute shape libraries once
SHAPES = {}

# M1: Unbroken PL, t_on = 40 Myr, beta in [-2.5, -0.2]
b1_g = np.linspace(-2.5, -0.2, 231)
w_m1 = trapz_prior_weights(b1_g)
SHAPES["M1"] = build_shape_pack(
    tau_g[None, :] ** b1_g[:, None],
    eval_bins_from_fn(lambda t: t[None, :] ** b1_g[:, None], BIN_GRIDS_40),
    des_tlb[None, :] ** b1_g[:, None],
    np.full(len(b1_g), 0.04),
    np.full(len(b1_g), 0.04),
)
SHAPES["M1"].update({"log_prior": np.log(w_m1), "beta": b1_g, "k": 2})

# M1f: Unbroken PL, free t_on in [20, 500] Myr, beta in [-2.5, -0.2]
bf_g = np.linspace(-2.5, -0.2, 65)
lton_g = np.linspace(np.log10(0.02), np.log10(0.50), 65)
BB, LL = np.meshgrid(bf_g, lton_g, indexing="ij")
b_f, ton_f = BB.ravel(), (10.0 ** LL).ravel()
lp_f = np.log(np.outer(trapz_prior_weights(bf_g), trapz_prior_weights(lton_g)).ravel())
bins_m1f = {k: np.column_stack([pl_bin_avg_exact(r[0], r[1], b_f, ton_f) for r in arr]) for k, arr in BIN_SPECS.items()}
psi_tau_m1f = np.where(tau_g[None, :] >= ton_f[:, None], tau_g[None, :] ** b_f[:, None], 0.0)
psi_des_m1f = np.where(des_tlb[None, :] >= ton_f[:, None], des_tlb[None, :] ** b_f[:, None], 0.0)
I_all_f = pl_bin_avg_exact(0.0, 13.7, b_f, ton_f) * 13.7
I_lt1_f = pl_bin_avg_exact(0.0, 1.0, b_f, ton_f) * 1.0
I_lt42_f = pl_bin_avg_exact(0.0, 0.42, b_f, ton_f) * 0.42
sc_f = 10.0 / np.maximum(I_all_f, 1e-30)
SHAPES["M1f"] = {
    "psi_tau_u": psi_tau_m1f * sc_f[:, None],
    "bins_u": {k: v * sc_f[:, None] for k, v in bins_m1f.items()},
    "des_sl": np.log10(np.maximum(psi_des_m1f @ des_sfhs_m.T, 1e-300)) @ des_slope_w,
    "ifs_t": ton_f,
    "f_lt1": I_lt1_f / np.maximum(I_all_f, 1e-30),
    "f_lt042": I_lt42_f / np.maximum(I_all_f, 1e-30),
    "log_prior": lp_f,
    "beta": b_f,
    "t_on_Myr": ton_f * 1000.0,
    "k": 3,
}

# M2: Broken PL at t_b = 1.0 Gyr (t_on = 40 Myr), beta_<1 in [-2.5, 0.5], beta_>1 in [-2.5, -0.2]
be_g = np.linspace(-2.5, 0.5, 76)
bl_g = np.linspace(-2.5, -0.2, 59)
BE, BL = np.meshgrid(be_g, bl_g, indexing="ij")
be_f, bl_f = BE.ravel(), BL.ravel()
lp_m2 = np.log(np.outer(trapz_prior_weights(be_g), trapz_prior_weights(bl_g)).ravel())


def fn_m2(t):
    return np.where(t[None, :] < 1.0, t[None, :] ** be_f[:, None], t[None, :] ** bl_f[:, None])


SHAPES["M2"] = build_shape_pack(
    fn_m2(tau_g),
    eval_bins_from_fn(fn_m2, BIN_GRIDS_40),
    fn_m2(des_tlb),
    np.full(len(be_f), 0.04),
    np.full(len(be_f), 0.04),
)
SHAPES["M2"].update({"log_prior": lp_m2, "b_early": be_f, "b_late": bl_f, "delta_b": be_f - bl_f, "k": 3})

# M3: Early Plateau [40 Myr, W] then t^beta_late, log10(W) in [0.04, 2.0] Gyr, beta in [-2.5, -0.2]
lW_g = np.linspace(np.log10(0.04), np.log10(2.0), 65)
b3_g = np.linspace(-2.5, -0.2, 59)
LW, B3 = np.meshgrid(lW_g, b3_g, indexing="ij")
W_f, b3_f = (10.0 ** LW).ravel(), B3.ravel()
lp_m3 = np.log(np.outer(trapz_prior_weights(lW_g), trapz_prior_weights(b3_g)).ravel())


def fn_m3(t, W_arr=W_f, b_arr=b3_f):
    return np.where(t[None, :] <= W_arr[:, None], 1.0, (t[None, :] / W_arr[:, None]) ** b_arr[:, None])


SHAPES["M3"] = build_shape_pack(
    fn_m3(tau_g),
    eval_bins_from_fn(fn_m3, BIN_GRIDS_40),
    fn_m3(des_tlb),
    np.full(len(W_f), 0.04),
    np.full(len(W_f), 0.04),
)
SHAPES["M3"].update({"log_prior": lp_m3, "W_Myr": W_f * 1000.0, "b_late": b3_f, "k": 3})

for W_fix, tag in [(0.3, "M3_W03"), (1.0, "M3_W10")]:
    Wf_arr = np.full(len(b1_g), W_fix)
    SHAPES[tag] = build_shape_pack(
        fn_m3(tau_g, Wf_arr, b1_g),
        eval_bins_from_fn(lambda t, Wf=Wf_arr: fn_m3(t, Wf, b1_g), BIN_GRIDS_40),
        fn_m3(des_tlb, Wf_arr, b1_g),
        np.full(len(b1_g), 0.04),
        np.full(len(b1_g), 0.04),
    )
    SHAPES[tag].update({"log_prior": np.log(w_m1), "b_late": b1_g, "k": 2})

# M4: Smooth Turnover t^beta * exp(-t_cut/t) (t_on = 20 Myr)
ltc_g = np.linspace(np.log10(0.01), np.log10(1.5), 65)
b4_g = np.linspace(-2.5, -0.2, 59)
LTC, B4 = np.meshgrid(ltc_g, b4_g, indexing="ij")
tc_f, b4_f = (10.0 ** LTC).ravel(), B4.ravel()
tp_f = tc_f / np.abs(b4_f)
lp_m4 = np.log(np.outer(trapz_prior_weights(ltc_g), trapz_prior_weights(b4_g)).ravel())


def fn_m4(t):
    return (t[None, :] ** b4_f[:, None]) * np.exp(-tc_f[:, None] / t[None, :])


SHAPES["M4"] = build_shape_pack(
    fn_m4(tau_g),
    eval_bins_from_fn(fn_m4, BIN_GRIDS_20),
    fn_m4(des_tlb),
    np.full(len(tc_f), 0.02),
    np.clip(tp_f, 0.02, 1.0),
)
SHAPES["M4"].update({"log_prior": lp_m4, "t_peak_Myr": tp_f * 1000.0, "beta": b4_f, "k": 3})

# M5: Pure Exponential exp(-t/tau) (t_on = 40 Myr)
ltau_g = np.linspace(np.log10(0.2), np.log10(10.0), 121)
tau_e_f = 10.0 ** ltau_g
SHAPES["M5"] = build_shape_pack(
    np.exp(-tau_g[None, :] / tau_e_f[:, None]),
    eval_bins_from_fn(lambda t: np.exp(-t[None, :] / tau_e_f[:, None]), BIN_GRIDS_40),
    np.exp(-des_tlb[None, :] / tau_e_f[:, None]),
    np.full(len(tau_e_f), 0.04),
    np.full(len(tau_e_f), 0.04),
)
SHAPES["M5"].update({"log_prior": np.log(trapz_prior_weights(ltau_g)), "tau_Gyr": tau_e_f, "k": 2})

# M6: Two-Component (Prompt Log-Normal sigma=0.5 + Delayed PL t^beta_d, t_on=40 Myr)
fc_g = np.linspace(0.0, 0.85, 19)
ltp6_g = np.linspace(np.log10(0.06), np.log10(0.90), 19)
bd_g = np.linspace(-2.5, -0.2, 24)
FC, LTP6, BD = np.meshgrid(fc_g, ltp6_g, bd_g, indexing="ij")
fc_f, tp6_f, bd_f = FC.ravel(), (10.0 ** LTP6).ravel(), BD.ravel()
lp_m6 = np.log(
    (
        trapz_prior_weights(fc_g)[:, None, None]
        * trapz_prior_weights(ltp6_g)[None, :, None]
        * trapz_prior_weights(bd_g)[None, None, :]
    ).ravel()
)
sig_ln = 0.5
m40 = (tau_g >= 0.04) & (tau_g <= 13.7)
I_d_24 = np.sum((tau_g[None, m40] ** bd_g[:, None]) * dtau_g[None, m40], axis=1)
I_p_19 = np.sum(
    (
        np.exp(-0.5 * (np.log(tau_g[None, m40] / (10.0 ** ltp6_g)[:, None]) / sig_ln) ** 2)
        / (tau_g[None, m40] * sig_ln * np.sqrt(2.0 * np.pi))
    )
    * dtau_g[None, m40],
    axis=1,
)


def eval_m6_basis(t_1d):
    p_d = (t_1d[None, :] ** bd_g[:, None]) / I_d_24[:, None]
    p_p = (
        np.exp(-0.5 * (np.log(t_1d[None, :] / (10.0 ** ltp6_g)[:, None]) / sig_ln) ** 2)
        / (t_1d[None, :] * sig_ln * np.sqrt(2.0 * np.pi))
    ) / I_p_19[:, None]
    return p_d, p_p


pd_tau, pp_tau = eval_m6_basis(tau_g)
pd_des, pp_des = eval_m6_basis(des_tlb)
i_fc, i_tp, i_bd = np.meshgrid(np.arange(19), np.arange(19), np.arange(24), indexing="ij")
i_fc, i_tp, i_bd = i_fc.ravel(), i_tp.ravel(), i_bd.ravel()
psi_tau_m6 = np.where(tau_g[None, :] >= 0.04, 10.0 * ((1.0 - fc_f[:, None]) * pd_tau[i_bd] + fc_f[:, None] * pp_tau[i_tp]), 0.0)
psi_des_m6 = np.where(des_tlb[None, :] >= 0.04, 10.0 * ((1.0 - fc_f[:, None]) * pd_des[i_bd] + fc_f[:, None] * pp_des[i_tp]), 0.0)
bins_m6 = {}
for k, gl in BIN_GRIDS_40.items():
    cols = []
    for t_b, wt_b in gl:
        pd_b, pp_b = eval_m6_basis(t_b)
        cols.append(10.0 * ((1.0 - fc_f) * (pd_b @ wt_b)[i_bd] + fc_f * (pp_b @ wt_b)[i_tp]))
    bins_m6[k] = np.column_stack(cols)
m40_lt1 = (tau_g >= 0.04) & (tau_g <= 1.0)
SHAPES["M6"] = {
    "psi_tau_u": psi_tau_m6,
    "bins_u": bins_m6,
    "des_sl": np.log10(np.maximum(psi_des_m6 @ des_sfhs_m.T, 1e-300)) @ des_slope_w,
    "ifs_t": np.full(len(fc_f), 0.04),
    "f_lt1": np.sum(psi_tau_m6[:, m40_lt1] * dtau_g[None, m40_lt1], axis=1) / 10.0,
    "f_lt042": np.zeros(len(fc_f)),
    "log_prior": lp_m6,
    "f_prompt_comp": fc_f,
    "t_p_Myr": tp6_f * 1000.0,
    "k": 4,
}

# CAALAM I Table 2 fixed shape (arXiv:2610.23340 Table 2, k=1 amplitude only)
c_ed = np.array([0.03, 0.10, 0.33, 1.10, 3.60, 11.70, 13.35])
c_w = np.array([0.02, 0.62, 0.05, 0.16, 0.13, 0.01])
c_w /= c_w.sum()
c_phi = c_w / np.diff(c_ed)


def fn_caalam(t):
    idx = np.searchsorted(c_ed, t, side="right") - 1
    return np.where((idx >= 0) & (idx < 6), c_phi[np.clip(idx, 0, 5)], 0.0)[None, :]


SHAPES["CAALAM_I"] = build_shape_pack(
    fn_caalam(tau_g),
    eval_bins_from_fn(fn_caalam, BIN_GRIDS_30),
    fn_caalam(des_tlb),
    np.array([0.03]),
    np.array([0.108]),
)
SHAPES["CAALAM_I"].update({"log_prior": np.array([0.0]), "k": 1})


def run_suite(cfg, models=None, verbose=True):
    if models is None:
        models = ["M1", "M1f", "M2", "M3", "M3_W03", "M3_W10", "M4", "M5", "M6", "CAALAM_I"]
    res = {}
    for m in models:
        sh = SHAPES[m]
        want_grid = m == "M1"
        lm, c2, logL_2d = eval_batch(
            m, sh["psi_tau_u"], sh["bins_u"], sh["des_sl"], sh["ifs_t"], cfg, return_grid=want_grid
        )
        logw = lm + sh["log_prior"]
        entry = {
            "lnZ": float(logsumexp(logw)),
            "chi2_min": float(np.min(c2)),
            "k": sh["k"],
            "f_lt1": weighted_quantiles(sh["f_lt1"], logw) if len(sh["f_lt1"]) > 1 else [float(sh["f_lt1"][0])] * 6,
            "f_lt042": weighted_quantiles(sh["f_lt042"], logw) if len(sh["f_lt042"]) > 1 else [float(sh["f_lt042"][0])] * 6,
        }
        if want_grid:
            lw_2d = (logL_2d + sh["log_prior"][:, None] + log_w_eta[None, :]).ravel()
            eta_2d = np.broadcast_to(eta_grid[None, :], logL_2d.shape).ravel()
            A1_2d = (sh["scale_1Gyr"][:, None] * eta_grid[None, :]).ravel()
            entry["eta"] = weighted_quantiles(eta_2d, lw_2d)
            entry["A_1Gyr"] = weighted_quantiles(A1_2d, lw_2d)
        for key in ["beta", "t_on_Myr", "b_early", "b_late", "delta_b", "W_Myr", "t_peak_Myr", "tau_Gyr", "f_prompt_comp", "t_p_Myr"]:
            if key in sh:
                entry[key] = weighted_quantiles(sh[key], logw)
        res[m] = entry
    if verbose:
        z0 = res["M1"]["lnZ"]
        c0 = res["M1"]["chi2_min"]
        for m in models:
            r = res[m]
            print(
                f"    {m:9s} (k={r['k']}) | chi2_min={r['chi2_min']:6.2f} (d={r['chi2_min']-c0:+6.2f}) | "
                f"lnZ={r['lnZ']:7.2f} (dlnZ={r['lnZ']-z0:+6.2f})"
            )
    return res


regimes = [
    ("Regime A (Direct Field: Vol+SDSS2+LOSS+DR7+IFS, NO DES/SXDS)",
     {"csfh": "MF17", "sig_nu": 0.30, "include_des": False, "include_sxds": False, "ifs_mode": "castrillo"}),
    (f"Regime B (Baseline Joint Field: +DES SFH-propagated sig={sig_des_tot:.3f})",
     {"csfh": "MF17", "sig_nu": 0.30, "include_des": True, "sig_des": sig_des_tot, "include_sxds": False, "ifs_mode": "castrillo"}),
    ("Regime B_stat (Joint Field: +DES nominal stat sig=0.020)",
     {"csfh": "MF17", "sig_nu": 0.30, "include_des": True, "sig_des": 0.020, "include_sxds": False, "ifs_mode": "castrillo"}),
    (f"Regime C (Extended Field: +DES sig={sig_des_tot:.3f} + SXDS 10-var sys)",
     {"csfh": "MF17", "sig_nu": 0.30, "include_des": True, "sig_des": sig_des_tot, "include_sxds": True, "ifs_mode": "castrillo"}),
]

all_res = {}
for title, cfg in regimes:
    print(f"\n  === {title} ===")
    r = run_suite(cfg, verbose=True)
    all_res[title] = r
    b1, nm1, A1, f1, f42 = r["M1"]["beta"], r["M1"]["eta"], r["M1"]["A_1Gyr"], r["M1"]["f_lt1"], r["M1"]["f_lt042"]
    ton, bf = r["M1f"]["t_on_Myr"], r["M1f"]["beta"]
    be, bl, db, f2 = r["M2"]["b_early"], r["M2"]["b_late"], r["M2"]["delta_b"], r["M2"]["f_lt1"]
    W3, f3 = r["M3"]["W_Myr"], r["M3"]["f_lt1"]
    tp4, f4 = r["M4"]["t_peak_Myr"], r["M4"]["f_lt1"]
    te5 = r["M5"]["tau_Gyr"]
    fc6 = r["M6"]["f_prompt_comp"]
    print(f"    M1  beta={b1[2]:+.3f} [{b1[1]:+.3f},{b1[3]:+.3f}] (95% [{b1[0]:+.3f},{b1[5]:+.3f}]) | A1={A1[2]:.2f} [{A1[1]:.2f},{A1[3]:.2f}]e-13 | N/M={nm1[2]:.2f} [{nm1[1]:.2f},{nm1[3]:.2f}]e-3")
    print(f"        f(<1Gyr)={f1[2]:.3f} [{f1[1]:.3f},{f1[3]:.3f}] | f(<0.42Gyr)={f42[2]:.3f} [{f42[1]:.3f},{f42[3]:.3f}]")
    print(f"    M1f t_on={ton[2]:.0f} Myr (68% [{ton[1]:.0f},{ton[3]:.0f}], 95% [{ton[0]:.0f},{ton[5]:.0f}], 95%UL<{ton[4]:.0f} Myr) | beta={bf[2]:+.3f} [{bf[1]:+.3f},{bf[3]:+.3f}]")
    print(f"    M2  b_<1={be[2]:+.2f} [{be[1]:+.2f},{be[3]:+.2f}] (95% [{be[0]:+.2f},{be[5]:+.2f}]) | b_>1={bl[2]:+.2f} [{bl[1]:+.2f},{bl[3]:+.2f}] | db={db[2]:+.2f} [{db[1]:+.2f},{db[3]:+.2f}] | f(<1Gyr)={f2[2]:.3f} [{f2[1]:.3f},{f2[3]:.3f}]")
    print(f"    M3  W={W3[2]:.0f} Myr (68% [{W3[1]:.0f},{W3[3]:.0f}], 95%UL<{W3[4]:.0f} Myr, 97.5%<{W3[5]:.0f} Myr) | f(<1Gyr)={f3[2]:.3f} [{f3[1]:.3f},{f3[3]:.3f}]")
    print(f"    M4  t_peak={tp4[2]:.0f} Myr (68% [{tp4[1]:.0f},{tp4[3]:.0f}], 95%UL<{tp4[4]:.0f} Myr) | f(<1Gyr)={f4[2]:.3f} [{f4[1]:.3f},{f4[3]:.3f}]")
    print(f"    M5  tau={te5[2]:.2f} Gyr (68% [{te5[1]:.2f},{te5[3]:.2f}])")
    print(f"    M6  f_prompt_comp={fc6[2]:.2f} (68% [{fc6[1]:.2f},{fc6[3]:.2f}], 95%UL<{fc6[4]:.2f})")

rA = all_res[regimes[0][0]]
rB = all_res[regimes[1][0]]
rC = all_res[regimes[3][0]]
assert -1.20 < rB["M1"]["beta"][2] < -1.04
assert rB["M1f"]["t_on_Myr"][4] < 220.0
assert rB["M3"]["W_Myr"][4] < 500.0
assert rB["M4"]["t_peak_Myr"][4] < 200.0
assert abs(rB["M2"]["lnZ"] - rB["M1"]["lnZ"]) < 1.5
assert (rB["M3_W10"]["lnZ"] - rB["M1"]["lnZ"]) < -3.5
assert (rB["M5"]["lnZ"] - rB["M1"]["lnZ"]) < -7.0
assert (rB["CAALAM_I"]["lnZ"] - rB["M1"]["lnZ"]) < -2.0
assert (rC["CAALAM_I"]["lnZ"] - rC["M1"]["lnZ"]) < -5.0

rB_fixed = run_suite(dict(regimes[1][1], sig_nu=0.0), models=["M1", "CAALAM_I"], verbose=False)
rC_fixed = run_suite(dict(regimes[3][1], sig_nu=0.0, sig_nu_sxds=0.0), models=["M1", "CAALAM_I"], verbose=False)
print(
    f"\n  CAALAM I Table 2 without survey-norm slack (sig_nu=0): "
    f"Regime B dchi2={rB_fixed['CAALAM_I']['chi2_min']-rB_fixed['M1']['chi2_min']:+.2f} "
    f"(dlnZ={rB_fixed['CAALAM_I']['lnZ']-rB_fixed['M1']['lnZ']:+.2f}) | "
    f"Regime C dchi2={rC_fixed['CAALAM_I']['chi2_min']-rC_fixed['M1']['chi2_min']:+.2f} "
    f"(dlnZ={rC_fixed['CAALAM_I']['lnZ']-rC_fixed['M1']['lnZ']:+.2f})"
)

# ==============================================================================
# MODULE 4: SIX-AXIS SYSTEMATIC ERROR BUDGET
# ==============================================================================
print("\n[MODULE 4] SIX-AXIS SYSTEMATIC ERROR BUDGET (REGIME B PERTURBATIONS)")
base_cfg = dict(regimes[1][1])
sys_models = ["M1", "M1f", "M2", "M3", "M3_W10", "M5", "CAALAM_I"]
sys_runs = [
    ("CSFH: MD14", dict(base_cfg, csfh="MD14")),
    ("CSFH: MD14_S20", dict(base_cfg, csfh="MD14_S20")),
    ("CSFH: Driver18", dict(base_cfg, csfh="Driver18")),
    ("CSFH: Wu18_FIR", dict(base_cfg, csfh="Wu18_FIR")),
    ("CSFH: Finkelstein14", dict(base_cfg, csfh="Finkelstein14")),
    ("CSFH: Combined_S20", dict(base_cfg, csfh="Combined_S20")),
    ("LOSS: Full 1-dust", dict(base_cfg, loss_arr=LOSS_1dust, loss_tag="1dust")),
    ("LOSS: Full 2-dust", dict(base_cfg, loss_arr=LOSS_2dust, loss_tag="2dust")),
    ("Dust: +40% bin1 sys", dict(base_cfg, dust_b1=0.40)),
    ("Dust+NoDES (+40% b1)", dict(base_cfg, dust_b1=0.40, include_des=False)),
    ("Norm: fixed (sig=0)", dict(base_cfg, sig_nu=0.0)),
    ("Norm: wide (0.20 dex)", dict(base_cfg, sig_nu=0.46)),
    ("IFS: Chen+2021 (pPXF)", dict(base_cfg, ifs_mode="chen")),
    ("IFS: None (dropped)", dict(base_cfg, ifs_mode="none")),
]

csfh_betas = [rB["M1"]["beta"][2]]
csfh_w10 = [rB["M3_W10"]["lnZ"] - rB["M1"]["lnZ"]]
csfh_exp = [rB["M5"]["lnZ"] - rB["M1"]["lnZ"]]
sys_out = {}
for sname, scfg in sys_runs:
    rs = run_suite(scfg, models=sys_models, verbose=False)
    sys_out[sname] = rs
    d_w10 = rs["M3_W10"]["lnZ"] - rs["M1"]["lnZ"]
    d_exp = rs["M5"]["lnZ"] - rs["M1"]["lnZ"]
    d_caa = rs["CAALAM_I"]["lnZ"] - rs["M1"]["lnZ"]
    if sname.startswith("CSFH:"):
        csfh_betas.append(rs["M1"]["beta"][2])
        csfh_w10.append(d_w10)
        csfh_exp.append(d_exp)
    print(
        f"  {sname:22s} | M1 b={rs['M1']['beta'][2]:+.3f} | M1f t_on<95%={rs['M1f']['t_on_Myr'][4]:5.0f} | "
        f"M2 b<1={rs['M2']['b_early'][2]:+.2f} | M3 W<95%={rs['M3']['W_Myr'][4]:5.0f} | "
        f"dlnZ(W1.0)={d_w10:+5.2f} | dlnZ(Exp)={d_exp:+6.2f} | dlnZ(CAALAM)={d_caa:+6.2f}"
    )

assert max(csfh_w10) < -3.5 and max(csfh_exp) < -6.5
assert sys_out["Dust: +40% bin1 sys"]["M3"]["W_Myr"][4] > 700.0
assert (sys_out["Dust: +40% bin1 sys"]["M5"]["lnZ"] - sys_out["Dust: +40% bin1 sys"]["M1"]["lnZ"]) < -3.5
print(
    f"  CSFH envelope (7 models): beta in [{min(csfh_betas):+.3f}, {max(csfh_betas):+.3f}], "
    f"dlnZ(W=1Gyr) in [{min(csfh_w10):+.2f}, {max(csfh_w10):+.2f}], "
    f"dlnZ(Exp) in [{min(csfh_exp):+.2f}, {max(csfh_exp):+.2f}]"
)

# ==============================================================================
# MODULE 5: QUANTIFICATION OF ZAPARTAS+2017 MC PROPOSAL, STRETCH SPLIT & ENVIRONMENTS
# ==============================================================================
print("\n[MODULE 5] QUANTIFICATION OF ZAPARTAS+2017 MC PROPOSAL, STRETCH SPLIT & ENVIRONMENTS")

# 5A. Quantification of Zapartas et al. (2017, arXiv:1701.07032, Abstract, Sec. 6.2, Fig. 6, & Sec. 7) proposal
# for Maoz & Badenes (2010, arXiv:1003.3031) Magellanic Cloud SNRs using Appendix A Eq. (A.2).
# Note: Castrillo et al. (2021, arXiv:2012.11958) Eq. (5) misprints '+3.46' as '-3.46' in 48-200 Myr.
def zap_bin(t_myr):
    x = np.log10(t_myr)
    if t_myr < 3.0 or t_myr >= 200.0:
        return 0.0
    if t_myr < 25.0:
        return 1e-9 * (-2.65 + 7.51 * x - 0.98 * x ** 2) / t_myr
    if t_myr < 48.0:
        return 1e-8 * (-0.89 + 1.73 * x - 0.51 * x ** 2) / t_myr
    return 1e-8 * (3.46 - 2.98 * x + 0.65 * x ** 2) / t_myr


I_cc_0_35 = quad(lambda t: zap_bin(t) * 1e6, 3.0, 35.0)[0]
I_cc_35_48 = quad(lambda t: zap_bin(t) * 1e6, 35.0, 48.0)[0]
I_cc_48_200 = quad(lambda t: zap_bin(t) * 1e6, 48.0, 200.0)[0]
I_cc_tot = I_cc_0_35 + I_cc_35_48 + I_cc_48_200
frac_48_200 = I_cc_48_200 / I_cc_tot
frac_35_200 = (I_cc_35_48 + I_cc_48_200) / I_cc_tot
assert 0.12 < frac_48_200 < 0.17 and 0.25 < frac_35_200 < 0.31

k_conv = 0.70 / 0.76
Psi2_cc_35_48 = (0.01 * k_conv * (I_cc_35_48 / I_cc_0_35)) / 295e6 / 1e-13
Psi2_cc_48_200 = (0.01 * k_conv * (I_cc_48_200 / I_cc_0_35)) / 295e6 / 1e-13
Psi2_cc_leak = Psi2_cc_35_48 + Psi2_cc_48_200
Psi2_cc_late_15 = (0.01 * k_conv * (0.15 / 0.85)) / 295e6 / 1e-13
b_m1_B = rB["M1"]["beta"][2]
A_m1_B = rB["M1"]["A_1Gyr"][2]
pred_mc_field = quad(lambda t: A_m1_B * t ** b_m1_B, 0.04, 0.33)[0] / 0.295
assert Psi2_cc_leak > 5.0 * pred_mc_field

print(f"  Zapartas+2017 Eq. (A.2) binary CC integrals (Msun^-1): 3-35 Myr={I_cc_0_35:.5f}, 35-48 Myr={I_cc_35_48:.5f}, 48-200 Myr={I_cc_48_200:.5f}, Tot={I_cc_tot:.5f}")
print(f"  Binary CC fraction in 48-200 Myr = {frac_48_200*100:.1f}% (pub 15+9/-8%), in 35-200 Myr = {frac_35_200*100:.1f}%")
print(
    f"  Implied CC leakage in MC [35,330] Myr (Kroupa) = {Psi2_cc_leak:.1f}e-13 yr^-1 Msun^-1 "
    f"(35-48 Myr: {Psi2_cc_35_48:.1f}e-13 + 48-200 Myr: {Psi2_cc_48_200:.1f}e-13; "
    f"15%/85% abstract scaling: {Psi2_cc_late_15:.1f}e-13)"
)
print(f"  Baseline field M1 prediction in [35,330] Myr   = {pred_mc_field:.1f}e-13 yr^-1 Msun^-1 (ratio CC/Ia = {Psi2_cc_leak/pred_mc_field:.1f}x)")

for tname, val, err in [
    ("SFR (Schmidt)", 91.0, 57.0),
    ("HI+SFR", 165.0, 80.0),
    ("Ha (Schmidt)", 194.0, 86.0),
    ("HI+Ha", 260.0, 100.0),
    ("No Scaling", 316.0, 125.0),
    ("HI", 389.0, 131.0),
]:
    vk, ek = val * k_conv, err * k_conv
    print(f"    MC {tname:13s}: raw(Kroupa)={vk:5.1f}+-{ek:4.1f} -> CC-subtracted={vk-Psi2_cc_leak:+6.1f}+-{ek:4.1f} (1e-13 yr^-1 Msun^-1)")

# 5B. Progenitor Stretch-Split Joint Bayesian Analysis (SDSS-II Table 2 + DES Table 3)
print("\n  Stretch-Split Joint Bayesian Posteriors (SDSS-II + DES, t_on=40 Myr):")
b_st_g = np.linspace(-2.4, -0.2, 221)
lA_s = np.linspace(np.log(0.05), np.log(5.0), 101)
A_s = np.exp(lA_s)
m_all40 = (tau_g >= 0.04) & (tau_g <= 13.7)
m_lt140 = (tau_g >= 0.04) & (tau_g <= 1.0)
f1_st_g = np.array([
    np.sum((tau_g[m_lt140] ** b) * dtau_g[m_lt140]) / np.sum((tau_g[m_all40] ** b) * dtau_g[m_all40])
    for b in b_st_g
])

st_post_lw = {}
for key_s, label, y_s, e_s, des_b, des_ep, des_em in [
    ("hi", "High-stretch (high-s / x1>0)", np.array([8.7, 1.05, 0.078]), np.array([2.4, 0.42, 0.032]), -1.70, 0.19, 0.10),
    ("lo", "Low-stretch  (low-s  / x1<0)", np.array([2.4, 0.57, 0.096]), np.array([1.5, 0.36, 0.027]), -0.79, 0.08, 0.08),
]:
    lw_s, lw_j = [], []
    for b in b_st_g:
        p1 = np.array([
            pl_bin_avg_exact(0.0, 0.42, b, 0.04),
            pl_bin_avg_exact(0.42, 2.40, b, 0.04),
            pl_bin_avg_exact(2.40, 14.0, b, 0.04),
        ])
        c2 = np.sum(((A_s[:, None] * p1[None, :] - y_s[None, :]) / e_s[None, :]) ** 2, axis=1)
        l_sdss = float(logsumexp(-0.5 * c2))
        sd_d = des_ep if b >= des_b else des_em
        lw_s.append(l_sdss)
        lw_j.append(l_sdss - 0.5 * ((b - des_b) / sd_d) ** 2)
    lw_s, lw_j = np.array(lw_s), np.array(lw_j)
    st_post_lw[key_s] = lw_j
    qs_s = weighted_quantiles(b_st_g, lw_s)
    qs_j = weighted_quantiles(b_st_g, lw_j)
    qf_j = weighted_quantiles(f1_st_g, lw_j)
    print(f"    {label}:")
    print(f"      SDSS-II only:  beta={qs_s[2]:+.3f} (68% [{qs_s[1]:+.3f},{qs_s[3]:+.3f}])")
    print(f"      SDSS-II + DES: beta={qs_j[2]:+.3f} (68% [{qs_j[1]:+.3f},{qs_j[3]:+.3f}], 95% [{qs_j[0]:+.3f},{qs_j[5]:+.3f}]) | f(<1Gyr)={qf_j[2]:.3f} [{qf_j[1]:.3f},{qf_j[3]:.3f}]")

# Exact 2D posterior for Delta beta = beta_high - beta_low
p_hi = np.exp(st_post_lw["hi"] - logsumexp(st_post_lw["hi"]))
p_lo = np.exp(st_post_lw["lo"] - logsumexp(st_post_lw["lo"]))
W2d = np.outer(p_hi, p_lo)
DB2d = b_st_g[:, None] - b_st_g[None, :]
p_tail_st = float(np.sum(W2d[DB2d >= 0.0]))
z_equiv_st = float(np.sqrt(2.0) * erfinv(1.0 - 2.0 * p_tail_st))
q_db_st = weighted_quantiles(DB2d.ravel(), np.log(np.maximum(W2d.ravel(), 1e-300)))
assert p_tail_st < 1e-4 and z_equiv_st > 3.8
print(f"    2D posterior Delta beta (high - low) = {q_db_st[2]:+.3f} (68% [{q_db_st[1]:+.3f},{q_db_st[3]:+.3f}], 95% [{q_db_st[0]:+.3f},{q_db_st[5]:+.3f}])")
print(f"    Posterior tail P(beta_high >= beta_low) = {p_tail_st:.2e} ({z_equiv_st:.2f} sigma one-sided)")

# 5C. Environment Stratification (Direct [3.1, 11.1] Gyr comparison + published summaries)
I_field_31_111 = float(quad(lambda t: A_m1_B * t ** b_m1_B, 3.1, 11.1)[0] * 1e-4 * 1e3)
print("\n  Environment Stratification Summary (Kroupa 2001 IMF):")
print(f"    Field joint (Regime B M1):           beta={rB['M1']['beta'][2]:+.3f}, N/M={rB['M1']['eta'][2]:.2f} [{rB['M1']['eta'][1]:.2f},{rB['M1']['eta'][3]:.2f}]e-3; direct [3.1,11.1] Gyr yield = {I_field_31_111:.2f}e-3")
print(f"    Clusters (MG17 direct 3.1-11.1 Gyr): beta={b_cl:+.2f}, direct [3.1,11.1] Gyr yield = {nm_cl_obs:.2f}e-3 ({nm_cl_obs/I_field_31_111:.2f}x field in shared late window)")
print(f"    Clusters (Freundlich+2021 ext SFH):  beta=-1.09+0.15/-0.12, N/M=3.1+1.1/-1.0e-3 ({3.1/rB['M1']['eta'][2]:.2f}x field; directly constrains >1.5 Gyr only)")
print(f"    dSphs (Heiger+2026 Sculptor+Fornax): beta=-2.13+0.45/-0.61, t_min=120+60/-40 Myr (low-Z GCE; mock-recovery steepening caveat)")

elapsed = time.time() - t0_start
print("\n" + "=" * 80)
print(f"  ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.1f} s")
print("=" * 80)
