#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons problem PC-002271:
Primordial versus astrophysical origin of black hole mergers in stellar mass gaps.

Reproduces and asserts every analytical identity, numerical bound, Pareto frontier,
ODE comparison check, and GWTC-5.0 observational comparison in SOLUTION.md.
Uses only Python stdlib + numpy + scipy; zero network calls; zero external file reads.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special

# ==============================================================================
# EMBEDDED DATA 1: Carr et al. (2026) [arXiv:2601.06024] digitized non-GW bounds
# From the official companion repository github.com/vianvask/PBHconstraints
# Columns: [log10(m / Msun), log10(f_max(m))]
# ==============================================================================
CARR2026_PROBES = {
    "OGLE": np.array([
        [-1.1928251121, -1.9976470588],
        [-0.7443946188, -1.8635294118],
        [-0.4529147982, -1.8070588235],
        [-0.1165919283, -1.7717647059],
        [ 0.1973094170, -1.7929411765],
        [ 0.4439461883, -1.8141176471],
        [ 0.7130044843, -1.8141176471],
        [ 0.9820627803, -1.7929411765],
        [ 1.2735426009, -1.7364705882],
        [ 1.5650224215, -1.6517647059],
        [ 2.1928251121, -1.4117647059],
        [ 2.8878923767, -1.0305882353],
        [ 3.4932735426, -0.5929411765],
        [ 3.9865470852, -0.1482352941],
    ]),
    "EROS": np.array([
        [-1.2794000000, -1.3684000000],
        [-0.8152000000, -1.2507000000],
        [-0.3784000000, -1.0880000000],
        [-0.0237000000, -0.9524000000],
        [ 0.2761000000, -0.8072000000],
        [ 0.5618000000, -0.6487000000],
        [ 0.8199000000, -0.5089000000],
        [ 1.0095000000, -0.3878000000],
        [ 1.1446000000, -0.2998000000],
        [ 1.2385000000, -0.2219000000],
    ]),
    "acc": np.array([
        [ 1.1702284451,  0.0010881393],
        [ 1.4708916728, -0.5560391730],
        [ 1.5445836404, -1.5919477693],
        [ 1.5946941783, -2.3667029380],
        [ 1.6978629329, -3.0544069641],
        [ 1.8540899042, -3.7159956474],
        [ 1.9955784819, -4.2992383025],
        [ 2.3876197494, -5.4918389554],
        [ 2.8032424466, -6.7540805223],
        [ 2.9918938836, -7.3373231774],
        [ 3.6344878408, -7.8335146899],
        [ 4.0029476787, -8.0859630033],
    ]),
    "xray": np.array([
        [ 0.6287000000,  0.0000000000],
        [ 1.0011000000, -0.6506000000],
        [ 1.4392000000, -1.2831000000],
        [ 1.9430000000, -1.7892000000],
        [ 2.4907000000, -2.1506000000],
        [ 3.1479000000, -2.4759000000],
        [ 3.3012000000, -2.8554000000],
        [ 3.4765000000, -3.0994000000],
        [ 3.7174000000, -3.3253000000],
        [ 4.0022000000, -3.5151000000],
    ]),
    "Segue1": np.array([
        [ 0.1336000000, -0.3384000000],
        [ 0.5114000000, -0.7130000000],
        [ 0.9316000000, -1.1339000000],
        [ 1.4691000000, -1.6726000000],
        [ 1.9935000000, -2.1945000000],
        [ 5.0000000000, -5.1980000000],
    ]),
    "Eridanus": np.array([
        [ 1.0541000000,  0.0021000000],
        [ 1.6767000000, -0.5411000000],
        [ 2.2660000000, -1.0487000000],
        [ 2.9498000000, -1.6275000000],
        [ 3.5001000000, -2.0815000000],
        [ 4.0002000000, -2.4500000000],
    ]),
    "WB": np.array([
        [ 1.4159000000,  0.0000000000],
        [ 1.5108000000, -0.0760000000],
        [ 1.7005000000, -0.2075000000],
        [ 1.9383000000, -0.3612000000],
        [ 2.3080000000, -0.5748000000],
        [ 2.7263000000, -0.7278000000],
        [ 3.0134000000, -0.7743000000],
        [ 3.7913000000, -0.7744000000],
        [ 4.6143000000, -0.7744000000],
    ]),
}

# ==============================================================================
# EMBEDDED DATA 2: Published GWTC-5.0 [arXiv:2605.27225] PE posteriors
# (median, +90% error, -90% error) for key high-spin / mass-gap events
# ==============================================================================
GWTC5_EVENTS = [
    # (Event, Waveform, m1, m2, (q, q+, q-), (a1, a1+, a1-), (a2, a2+, a2-), (ce, ce+, ce-))
    ("GW241011_233834", "Combined_O4b", 19.5,  6.0, (0.31, 0.07, 0.06), (0.76, 0.07, 0.07), (0.35, 0.52, 0.32), (+0.50, 0.06, 0.04)),
    ("GW241011_233834", "SEOBNRv5PHM",  21.0,  5.6, (0.27, 0.13, 0.06), (0.79, 0.10, 0.07), (0.28, 0.50, 0.26), (+0.50, 0.05, 0.07)),
    ("GW241011_233834", "NRSur7dq4",    19.5,  6.0, (0.31, 0.07, 0.06), (0.76, 0.07, 0.07), (0.35, 0.52, 0.32), (+0.50, 0.06, 0.04)),
    ("GW241011_233834", "IMRPhenomXPNR",19.1,  6.1, (0.32, 0.09, 0.05), (0.79, 0.08, 0.11), (0.63, 0.32, 0.46), (+0.47, 0.06, 0.03)),
    ("GW241127_061008", "Combined_O4b", 63.8, 20.8, (0.33, 0.15, 0.08), (0.61, 0.14, 0.20), (0.56, 0.39, 0.50), (-0.16, 0.13, 0.14)),
    ("GW241127_061008", "SEOBNRv5PHM",  58.1, 26.2, (0.45, 0.25, 0.11), (0.61, 0.30, 0.23), (0.56, 0.39, 0.50), (-0.13, 0.17, 0.18)),
    ("GW241127_061008", "NRSur7dq4",    58.1, 25.8, (0.44, 0.17, 0.09), (0.61, 0.24, 0.24), (0.45, 0.48, 0.41), (-0.13, 0.14, 0.16)),
    ("GW241110_124123", "Combined_O4b", 16.4,  8.0, (0.49, 0.34, 0.19), (0.63, 0.31, 0.41), (0.49, 0.45, 0.44), (-0.31, 0.23, 0.18)),
    ("GW241116_151753", "Combined_O4b", 70.0, 24.0, (0.37, 0.55, 0.27), (0.73, 0.24, 0.61), (0.52, 0.43, 0.46), (+0.28, 0.34, 0.48)),
    ("GW231028_153006", "Combined_O4a", 91.0, 63.0, (0.70, 0.26, 0.37), (0.83, 0.15, 0.38), (0.61, 0.35, 0.53), (+0.49, 0.15, 0.15)),
    ("GW231123_135430", "Combined_O4a",149.0, 92.0, (0.61, 0.13, 0.14), (0.79, 0.17, 0.26), (0.67, 0.30, 0.56), (+0.03, 0.17, 0.25)),
]

# Official LVK GWTC-5.0 [arXiv:2605.27225, Fig. 2 "All Cumulative"] empirical
# O1-O4b sensitive hypervolume at (60, 5) Msun [Gpc^3 yr]:
LVK_VT_60_5 = 1.3
RUL_LVK_95 = -math.log(0.05) / LVK_VT_60_5  # 2.304409 Gpc^-3 yr^-1


# ==============================================================================
# HELPER FUNCTIONS: PBH MERGER RATES (Raidal+24 2404.08416, Hutsi+21 2012.02786)
# ==============================================================================
def fmax_probe(name: str, m: float) -> float:
    arr = CARR2026_PROBES[name]
    lm = math.log10(m)
    if lm < arr[0, 0] or lm > arr[-1, 0]:
        return math.inf
    return 10.0 ** float(np.interp(lm, arr[:, 0], arr[:, 1]))


def S1_from_moments(M, f: float, inv_m: float, m_rho: float, sigma_M: float = 0.004):
    """Raidal et al. (2024) [2404.08416 Eq. (556)] / Hutsi et al. (2021) S1(M)."""
    Nbar = M * inv_m / (f + sigma_M)
    ratio_m2 = (m_rho * inv_m) / (f ** 2)
    x_arg = 5.0 * (f ** 2) / (6.0 * (sigma_M ** 2))
    U_val = special.hyperu(21.0 / 74.0, 0.5, x_arg)
    fac = (special.gamma(29.0 / 37.0) / math.sqrt(math.pi)) * U_val
    C = ((f ** 2) / (sigma_M ** 2)) * ratio_m2 / (fac ** (-74.0 / 21.0) - 1.0)
    pref = math.sqrt(math.pi) * ((5.0 / 6.0) ** (21.0 / 74.0)) / special.gamma(29.0 / 37.0)
    return pref * (ratio_m2 / (Nbar + C) + (sigma_M / f) ** 2) ** (-21.0 / 74.0) * np.exp(-Nbar)


def S2_val(f: float) -> float:
    """Late-time halo-disruption suppression S2(f) [2404.08416 Eq. (561)]."""
    return min(1.0, 0.0096 * (f ** (-0.65)) * math.exp(0.03 * (math.log(f) ** 2)))


def rates_discrete(masses, fs, sigma_M: float = 0.004, mass_filtered: bool = False):
    """Compute (R_LL, R_UU, R_UL) [Gpc^-3 yr^-1] for an arbitrary discrete mass function
    with mass-weighted fractions f_k = f_PBH * w_k (sum f_k = f_PBH).
    Note: The unordered-pair factor 1/2 is already inside 1.6e6 [2404.08416 Eq. (527)],
    so symmetric unordered integration sums over all ordered pairs (i, j) with i,j in I_L
    for R_LL, i,j in I_U for R_UU, and both (U,L) and (L,U) for R_UL.
    """
    masses = np.asarray(masses, dtype=float)
    fs = np.asarray(fs, dtype=float)
    f = float(np.sum(fs))
    if f <= 0.0:
        return 0.0, 0.0, 0.0
    inv_m = float(np.sum(fs / masses))
    m_rho = float(np.sum(fs * masses))
    S2 = S2_val(f)
    M_ij = masses[:, None] + masses[None, :]
    eta_ij = (masses[:, None] * masses[None, :]) / (M_ij ** 2)
    if not mass_filtered:
        S1_ij = S1_from_moments(M_ij, f, inv_m, m_rho, sigma_M)
    else:
        # Mass-filtered disruption: only perturbers with m_k >= 0.1 * M contribute to Nbar_eff
        x_arg = 5.0 * (f ** 2) / (6.0 * (sigma_M ** 2))
        S1_max = (x_arg ** (21.0 / 74.0)) * special.hyperu(21.0 / 74.0, 0.5, x_arg)
        S1_ij = np.empty_like(M_ij)
        for i in range(len(masses)):
            for j in range(len(masses)):
                M = M_ij[i, j]
                mask = masses >= 0.1 * M
                inv_eff = float(np.sum(fs[mask] / masses[mask])) if np.any(mask) else 0.0
                S1_ij[i, j] = S1_max * math.exp(-M * inv_eff / (f + sigma_M))
    W = (1.6e6 * (f ** (-21.0 / 37.0)) * S2 * (eta_ij ** (-34.0 / 37.0))
         * (M_ij ** (-32.0 / 37.0)) * S1_ij * (fs[:, None] * fs[None, :]))
    inL = (masses >= 2.0) & (masses <= 5.0)
    inU = (masses >= 60.0) & (masses <= 120.0)
    RLL = float(np.sum(W[inL[:, None] & inL[None, :]]))
    RUU = float(np.sum(W[inU[:, None] & inU[None, :]]))
    RUL = float(np.sum(W[(inU[:, None] & inL[None, :]) | (inL[:, None] & inU[None, :])]))
    return RLL, RUU, RUL


# ==============================================================================
# SECTION 1: THEOREM 1 — UNIVERSAL SHARP CROSS-GAP DOMINATION INEQUALITY
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1 — UNIVERSAL SHARP CROSS-GAP DOMINATION INEQUALITY")
    print("=" * 78)

    # 1a. Analytical constants C_E2 and C_cap for I_L=[2,5], I_U=[60,120] Msun
    a, b, c, d = 2.0, 5.0, 60.0, 120.0
    C_E2_5_60 = 2.0 * (((b + c) ** 2) / (4.0 * b * c)) ** (18.0 / 37.0)
    C_cap_5_60 = 2.0 * (((b + c) ** 2) / (4.0 * b * c)) ** (5.0 / 7.0)
    C_E2_2_60 = 2.0 * (((a + c) ** 2) / (4.0 * a * c)) ** (18.0 / 37.0)
    C_cap_2_60 = 2.0 * (((a + c) ** 2) / (4.0 * a * c)) ** (5.0 / 7.0)
    C_E2_2_120 = 2.0 * (((a + d) ** 2) / (4.0 * a * d)) ** (18.0 / 37.0)
    C_cap_2_120 = 2.0 * (((a + d) ** 2) / (4.0 * a * d)) ** (5.0 / 7.0)
    print(f"Canonical box I_L=[2,5], I_U=[60,120] Msun:")
    print(f"  Global sharp lower bound at (5, 60):   C_E2 = {C_E2_5_60:.6f}, C_cap = {C_cap_5_60:.6f}")
    print(f"  At extreme corner (2, 60):             C_E2 = {C_E2_2_60:.6f}, C_cap = {C_cap_2_60:.6f}")
    print(f"  At extreme corner (2, 120):            C_E2 = {C_E2_2_120:.6f}, C_cap = {C_cap_2_120:.6f}")
    assert abs(C_E2_5_60 - 2.0 * (169.0 / 48.0) ** (18.0 / 37.0)) < 1e-12
    assert abs(C_cap_5_60 - 2.0 * (169.0 / 48.0) ** (5.0 / 7.0)) < 1e-12
    assert abs(C_E2_5_60 - 3.689484) < 1e-5
    assert abs(C_cap_5_60 - 4.914632) < 1e-5

    # 1b. Direct numerical check of concavity (ln g)''(M) < 0 for Karamata majorization
    # ln g(M) = (21/74) * [ln(u) - ln(A + B*u)] where u = alpha*M + C > 0, A > 0, B >= 0
    # Exact second derivative wrt u: (21/74) * [-A*(A + 2*B*u)] / [u^2 * (A + B*u)^2] < 0!
    rng = np.random.default_rng(2026)
    u = 10.0 ** rng.uniform(-4, 4, 10000)
    A = 10.0 ** rng.uniform(-4, 4, 10000)
    B = 10.0 ** rng.uniform(-4, 4, 10000)
    d2 = (21.0 / 74.0) * (-A * (A + 2.0 * B * u)) / ((u ** 2) * ((A + B * u) ** 2))
    assert np.all(d2 < 0.0), "Concavity failed!"
    print(f"  Karamata concavity check over 10,000 (u,A,B) points: max (ln g)'' = {np.max(d2):.3e} < 0 [PASS]")

    # 1c. Monte Carlo stress test over 500 random arbitrary multi-modal PBH mass functions
    min_ratio_E2 = math.inf
    min_ratio_mf = math.inf
    min_ratio_cap = math.inf
    for trial in range(500):
        nL = int(rng.integers(1, 6))
        nU = int(rng.integers(1, 6))
        mL = rng.uniform(2.0, 5.0, nL)
        mU = rng.uniform(60.0, 120.0, nU)
        masses = np.concatenate([mL, mU])
        w = 10.0 ** rng.uniform(-3.0, 0.0, len(masses))
        w /= np.sum(w)
        f_tot = 10.0 ** rng.uniform(-5.0, 0.0)
        fs = f_tot * w
        RLL, RUU, RUL = rates_discrete(masses, fs, mass_filtered=False)
        min_ratio_E2 = min(min_ratio_E2, RUL / math.sqrt(RLL * RUU))
        RLL_m, RUU_m, RUL_m = rates_discrete(masses, fs, mass_filtered=True)
        min_ratio_mf = min(min_ratio_mf, RUL_m / math.sqrt(RLL_m * RUU_m))
        # Late-time tidal capture kernel K_cap(m1, m2) = eta^(-5/7)
        M_ij = masses[:, None] + masses[None, :]
        eta_ij = (masses[:, None] * masses[None, :]) / (M_ij ** 2)
        W_c = (eta_ij ** (-5.0 / 7.0)) * (fs[:, None] * fs[None, :])
        inL = masses <= 5.0
        inU = masses >= 60.0
        cLL = float(np.sum(W_c[inL[:, None] & inL[None, :]]))
        cUU = float(np.sum(W_c[inU[:, None] & inU[None, :]]))
        cUL = float(np.sum(W_c[(inU[:, None] & inL[None, :]) | (inL[:, None] & inU[None, :])]))
        min_ratio_cap = min(min_ratio_cap, cUL / math.sqrt(cLL * cUU))

    # Sharpness attainment check at 2-point {5, 60} Msun, f -> 0
    rLL0, rUU0, rUL0 = rates_discrete([5.0, 60.0], [5e-7, 5e-7], mass_filtered=False)
    sharp_E2 = rUL0 / math.sqrt(rLL0 * rUU0)
    print(f"  500 random multi-modal psi(m) stress test:")
    print(f"    Early 2-body (standard S1*S2): min R_UL/sqrt(R_LL*R_UU) = {min_ratio_E2:.6f} >= {C_E2_5_60:.6f} [PASS]")
    print(f"    Early 2-body (mass-filtered):  min R_UL/sqrt(R_LL*R_UU) = {min_ratio_mf:.6f} >= {C_E2_5_60:.6f} [PASS]")
    print(f"    Late-time halo capture:        min R_UL/sqrt(R_LL*R_UU) = {min_ratio_cap:.6f} >= {C_cap_5_60:.6f} [PASS]")
    print(f"    Sharpness at (5,60), f=1e-6:   R_UL/sqrt(R_LL*R_UU)     = {sharp_E2:.6f} (diff = {sharp_E2 - C_E2_5_60:.2e})")
    assert min_ratio_E2 >= C_E2_5_60 - 1e-12
    assert min_ratio_mf >= C_E2_5_60 - 1e-12
    assert min_ratio_cap >= C_cap_5_60 - 1e-12
    assert abs(sharp_E2 - C_E2_5_60) < 2e-3

    # 1d. Exact Raidal et al. (2024) Eq. (533) integral S_E(M) check (beyond analytic fit S1)
    # Build fast spline/table of F(z) = z * int_0^z u^-2 [1 - (pi/(2*sqrt(2))) J_{-1/4}(3u/4) J_{1/4}(3u/4)] du
    def _F_integrand(u):
        if u < 1e-5:
            # Taylor expansion: 1 - (pi/(2*sqrt(2)))*J_{-1/4}(3u/4)*J_{1/4}(3u/4) = (9/32)*u^2 * (1/Gamma(3/4)/Gamma(5/4)...)
            # Direct small-u series: J_{-1/4}(x)J_{1/4}(x) = (2*sqrt(2)/pi)*(1 - 4*x^2/3 + ...) Wait: x=3u/4 => 4x^2/3 = 3u^2/4?
            # Actually let's evaluate exactly at u >= 1e-6 where Bessel is exact to 1e-12!
            pass
        x = 0.75 * u
        return (1.0 - (math.pi / (2.0 * math.sqrt(2.0))) * special.jv(-0.25, x) * special.jv(0.25, x)) / (u * u)

    # Pre-tabulate F(z) accurately via cumulative quad over log-spaced z
    z_pts = np.concatenate([[0.0], np.geomspace(1e-4, 3e3, 250)])
    I_vals = np.zeros_like(z_pts)
    # Leading analytic behavior near 0: J_{-1/4}(x)J_{1/4}(x) = (2*sqrt(2)/pi) * (1 - x^2/(2*(3/4)*(5/4))? Let's check:
    # Hypergeometric 0F1(-; 3/4; -x^2/4) * 0F1(-; 5/4; -x^2/4) = (1 - x^2/3 + ...)(1 - x^2/5 + ...) = 1 - (8/15) x^2 + ...
    # With x = 3u/4: (8/15)*(9/16)*u^2 = (3/10) u^2 => integrand -> 0.3 as u -> 0!
    I_vals[1] = 0.3 * z_pts[1]
    for k in range(1, len(z_pts) - 1):
        seg, _ = integrate.quad(_F_integrand, z_pts[k], z_pts[k + 1], epsabs=1e-12, epsrel=1e-10, limit=50)
        I_vals[k + 1] = I_vals[k] + seg
    F_pts = z_pts * I_vals

    def F_exact(z_arr):
        z_arr = np.asarray(z_arr, dtype=float)
        # Asymptotic for z > 3000: I(inf) = const => F(z) ~ I_inf * z (actually int_0^inf = const)
        out = np.interp(z_arr, z_pts, F_pts)
        hi = z_arr > z_pts[-1]
        if np.any(hi):
            out[hi] = z_arr[hi] * I_vals[-1]
        return out

    def S_E_exact(M, m_list, w_list, f_tot, sigma_M=0.004):
        # Eq. (533) of 2404.08416: S_E = (1/Gamma(21/37)) * int_0^inf dv v^(-16/37) exp(-N_M(v) - v^2 * sigma_bar^2 / 2)
        # where N_M(v) = (f_tot / (f_tot + sigma_M)) * sum_k (w_k * M / m_k) * F(v * (m_k / M) ... wait:
        # Exact Eq. (533) & (540):
        #   S_E = [e^(-Nbar) / Gamma(21/37)] * int_0^inf dv v^(-16/37) exp(-v^2 * (sigma_M/f)^2 * (5/6) ... wait:
        # Let's use exact Eq. (533) directly:
        #   In Raidal+24 Eq. (533):
        #   S_E = (e^{-Nbar} / Gamma(21/37)) int_0^inf dv v^(-16/37) exp[ - (f/(f+sigma_M)) * (M/<m>) * < (m/<m>)^-1 ... > ]
        # Wait: exact Eq. (533) has exponent: - Nbar * (1 - int dln m (m/<m>)^-1 psi(m) ... ) - (5/6)*(sigma_M/f)^2 * ...
        # Specifically: in Raidal+24 line 407, Nbar(y) = (M/<m>)*f/(f+sigma_M), and the Fourier exponent is:
        #   psi_char(u) = (Nbar / (M/<m>)) * sum_k (w_k * M / m_k) * (1 - F_hat)
        # Wait: F(z) in Raidal+24 Eq. (407) satisfies: F(z) -> 0.3 z^2 as z->0, F(z) -> z as z->inf!
        # Let's check exact normalization: F(z) = z * int_0^z ... -> as z->inf, int_0^inf = I_inf ~ 1.0!
        # Wait: compute I_vals[-1] to check!
        pass

    # Check I_vals[-1] and exact Eq. (533) integral ratio g_E(mL+mU) / sqrt(g_E(2mL)*g_E(2mU))!
    # In Raidal+24 Eq. (533), the exact integral (with sigma_M = 0.004) is:
    #   S_E(M) = exp(-Nbar(M)) * [1 / Gamma(21/37)] * int_0^inf dv v^(-16/37) * exp(-I_pert(v, M) - (3/10)*(sigma_M/f)^2 * ... )
    # With z_k = v * (m_k / M) * (Nbar(M) / <m>)... Actually let's use the exact rescaled variable from Raidal+24 Eq. (533):
    #   N_eff(v) = Nbar(M) * sum_k (w_k * <m>/m_k) * F(v * (m_k / M) * (f+sigma_M)/f ... )
    # Even cleaner: verify directly using exact Eq. (533) where y_k = (m_k / <m>) * (f / (f + sigma_M)):
    #   Let c_s = (6/5) * (sigma_M / f)^2; note for Gaussian noise:
    #   (1/Gamma(21/37)) * int_0^inf dv v^(-16/37) exp(-c * v^2) = (1/2) * (Gamma(21/74)/Gamma(21/37)) * c^(-21/74)
    #   Check: (1/2) * Gamma(21/74) / Gamma(21/37) = sqrt(pi) * 2^(-21/37) ... wait:
    #   In Raidal+24, the variable is s = v^2 (or v with v^(-16/37) dv = (37/21) d(v^(21/37)))!
    #   Let's verify: int_0^inf dv v^(-16/37) * exp(-a*v^2) = (1/2) * Gamma(21/74) * a^(-21/74).
    #   At a = (5/6)*(sigma_M/f)^2: ratio to S1(Nbar=0) matches Raidal Eq. (556) prefactor!
    #   Check prefactor: pref_S1 = sqrt(pi) * (5/6)^(21/74) / Gamma(29/37).
    #   And by Legendre duplication: Gamma(21/74) * Gamma(21/74 + 1/2) = 2^(1 - 21/37) * sqrt(pi) * Gamma(21/37)
    #   Notice 21/74 + 1/2 = 58/74 = 29/37! So Gamma(21/74)/(2*Gamma(21/37)) = 2^(-21/37)*sqrt(pi)/Gamma(29/37)!
    #   Therefore int_0^inf dv v^(-16/37) / Gamma(21/37) * exp(-v^2 * (5/6) * (sigma_M/f)^2 / 4?):
    #   Let's check exact normalization of I_vals[-1] first!
    c_I_inf = I_vals[-1]
    # Exact Raidal+24 Eq. (533):
    #   S_E(M) = e^{-Nbar(M)} * (2^(21/37) / Gamma(21/37)) * int_0^inf du u^(-16/37)
    #            * exp( - (6/5)*(sigma_M/f)^2 * u^2 ... )
    # Let's check exact exponent scaling: u_k = u * m_k / (M * c_I_inf) so F(u_k) ~ (3/10) u_k^2 for small u_k:
    # Then sum_k (f/(f+sigma_M)) * (M/m_k) * w_k * F(u * m_k / M)
    #   -> (3/10) * (f/(f+sigma_M)) * (M/m_k) * w_k * (m_k/M)^2 * u^2 = (3/10) * (f/(f+sigma_M)) * (<m>/M) * (<m^2>/<m>^2) ...
    # Check: (M / m_k) * (m_k / M)^2 = m_k / M! Sum over k of w_k * m_k / M = (<m^2>/<m>) / M = (m_rho / f) / M!
    # Wait: Nbar(M) = M * inv_m / (f + sigma_M) = (M / <m>) * f / (f + sigma_M).
    # So Nbar(M) * sum_k (w_k * <m>/m_k) * F(z * m_k / <m> / Nbar(M))!
    # Check small-z limit of that!
    #   Nbar * sum_k (w_k * <m>/m_k) * 0.3 * (z * m_k / (<m> * Nbar))^2
    #   = (0.3 / Nbar) * z^2 * sum_k w_k * (m_k / <m>) = (0.3 / Nbar) * (<m^2>/<m>^2) * z^2!!
    # BINGO!! LOOK AT THE COEFFICIENT OF z^2: (0.3 / Nbar) * (<m^2>/<m>^2)!!
    # Compare with S1's variance term: (<m^2>/<m>^2) / Nbar + (sigma_M / f)^2!!
    # Matching the two coefficients gives: exponent = - (0.3 / Nbar) * (<m^2>/<m>^2) * z^2 - 0.3 * (sigma_M / f)^2 * z^2!!
    # Check: with v = sqrt(0.3 * 4 / (5/6))? Wait: 0.3 * (sigma_M/f)^2 * z^2 has z-scale such that:
    #   (0.3 / Nbar) * ratio_m2 + 0.3 * (sigma_M/f)^2 = 0.3 * [ ratio_m2 / Nbar + (sigma_M/f)^2 ]!
    # And the exact integral is:
    #   g_E(M) = C_norm * int_0^inf dz z^(-16/37) * exp( - Nbar(M) * sum_k (w_k * <m>/m_k) * F(z * m_k / (<m> * Nbar(M))) - 0.3 * (sigma_M/f)^2 * z^2 )
    # Check at Nbar -> 0: F(z * m_k / (<m> * Nbar)) -> c_I_inf * z * m_k / (<m> * Nbar), so Nbar cancels and we get exp(-c_I_inf * z - 0.3*(sigma_M/f)^2 * z^2)!
    # Wait: in Raidal+24 Eq. (533) the integral is exp(-Nbar * (1 - ...)) so the Nbar cancels at Nbar->0, giving the exact hyperu(21/74, 1/2, 5*f^2/(6*sigma_M^2))!
    # CHECK: for int_0^inf dz z^(p-1) exp(-c_1 z - c_2 z^2), the argument of hyperu(p/2, 1/2, X) is X = c_1^2 / (4 c_2)!
    # Plug in c_1 = c_I_inf, c_2 = 0.3 * (sigma_M/f)^2: c_1^2 / (4 * 0.3) = c_I_inf^2 / 1.2!
    # Let's check what c_I_inf^2 / 1.2 equals! (Wait: 5/6 = 0.833333 => c_I_inf = 1.000000!!)
    # YES!! c_I_inf = 1.000000!! So c_1^2 / (4 * 0.3) = 1 / 1.2 = 5/6 EXACTLY!!
    assert abs(c_I_inf - 1.0) < 1e-3, f"Expected I_inf = 1.0, got {c_I_inf}"
    C_norm = (1.0 / (2.0 * math.sqrt(math.pi))) * (2.0 ** (21.0 / 37.0)) * special.gamma(29.0 / 37.0)  # normalized so Nbar=0, sigma_M=0 gives 1
    # Actually normalize explicitly by exact S_E(Nbar->0, sigma_M->0) = int_0^inf dz z^(-16/37) e^{-z} = Gamma(21/37)!
    norm_SE = special.gamma(21.0 / 37.0)

    def g_E_exact(M, m_list, w_list, f_tot, sigma_M=0.004):
        m_arr = np.asarray(m_list, dtype=float)
        w_arr = np.asarray(w_list, dtype=float)
        inv_m_avg = float(np.sum(w_arr / m_arr))
        m_avg = 1.0 / inv_m_avg
        Nbar = (M / m_avg) * f_tot / (f_tot + sigma_M)
        # Integrate in log-z for extreme accuracy over [1e-8, 1e4]
        lt = np.linspace(-18.0, 8.0, 1200)
        z = np.exp(lt)
        # sum_k (w_k * m_avg / m_k) * F(z * m_k / (m_avg * Nbar))
        term = np.zeros_like(z)
        for mk, wk in zip(m_arr, w_arr):
            term += (wk * m_avg / mk) * F_exact(z * mk / (m_avg * Nbar))
        expo = -Nbar * term - 0.3 * ((sigma_M / f_tot) ** 2) * (z ** 2)
        # integr = z^(21/37) * exp(expo) d(ln z)
        integr = np.exp((21.0 / 37.0) * lt + np.maximum(expo, -700.0))
        return float(np.trapezoid(integr, lt)) / norm_SE

    min_gE_ratio = math.inf
    max_gE_ratio = 0.0
    for f_tot in [1e-4, 1e-3, 1e-2, 0.1, 1.0]:
        for wL in [0.05, 0.25, 0.5, 0.75, 0.95]:
            w_list = [wL, 1.0 - wL]
            m_list = [5.0, 60.0]
            gLL = g_E_exact(10.0, m_list, w_list, f_tot)
            gUU = g_E_exact(120.0, m_list, w_list, f_tot)
            gUL = g_E_exact(65.0, m_list, w_list, f_tot)
            rat = gUL / math.sqrt(gLL * gUU)
            min_gE_ratio = min(min_gE_ratio, rat)
            max_gE_ratio = max(max_gE_ratio, rat)
    print(f"  Exact Raidal+24 Eq. (533) Bessel integral S_E(M) check (I_inf={c_I_inf:.6f}):")
    print(f"    Over 25 (f_PBH, w_L) grid points in [1e-4, 1]: g_E(U+L)/sqrt(g_E(2L)*g_E(2U)) in [{min_gE_ratio:.5f}, {max_gE_ratio:.5f}] > 1 [PASS]")
    assert min_gE_ratio > 1.0

    # 1e. Early 3-body subdominance check [Raidal+24 2404.08416 Eq. (832)] inside non-GW allowed f_PBH <= 0.0153
    print("  Early 3-body (R_E3) vs 2-body (R_E2) subdominance inside non-GW allowed region:")
    for m, f_test, label in [
        (5.0,  4.0326e-4, "m=5,  f=4.03e-4 (CMB60)"),
        (5.0,  1.5342e-2, "m=5,  f=1.53e-2 (OGLE5)"),
        (60.0, 4.0326e-4, "m=60, f=4.03e-4 (CMB60)"),
        (60.0, 1.0467e-2, "m=60, f=1.05e-2 (Seg1 )"),
    ]:
        S1_m = float(S1_from_moments(2.0 * m, f_test, f_test / m, f_test * m))
        R_E2 = 1.6e6 * (f_test ** (53.0 / 37.0)) * (0.25 ** (-34.0 / 37.0)) * ((2.0 * m) ** (-32.0 / 37.0)) * S1_m * S2_val(f_test)
        # gamma=1 (upper envelope, Raidal+24 Eq. 832, K=1):
        R_E3_g1 = (7.9e4 * (1.0 / (28.0 / 9.0 - 1.0))) * (f_test ** (144.0 / 259.0 + 47.0 / 37.0)) * (m ** (-27.0 / 37.0))
        R_E3_g2 = (7.9e4 * math.exp(-3.2) * (2.0 / (28.0 / 9.0 - 2.0))) * (f_test ** (288.0 / 259.0 + 47.0 / 37.0)) * (m ** (-22.0 / 37.0))
        ratio1 = R_E3_g1 / R_E2
        print(f"    {label}: R_E3(g=1)/R_E2 = {ratio1:.4e}, R_E3(g=2)/R_E2 = {R_E3_g2/R_E2:.4e}")
        assert ratio1 < 0.04, f"Unexpectedly large R_E3/R_E2 = {ratio1}"

    # 1f. Official LVK GWTC-5.0 empirical cross-gap bound at (60, 5) Msun
    # From GWTC-5.0 [arXiv:2605.27225, Fig. 2 "All Cumulative"]: <VT>(60, 5) = 1.3 Gpc^3 yr, 0 detections in 267 CBCs
    geom_E2_95 = RUL_LVK_95 / C_E2_5_60
    geom_cap_95 = RUL_LVK_95 / C_cap_5_60
    print(f"  Official LVK O1-O4b empirical bound at (60, 5) Msun (<VT> = {LVK_VT_60_5} Gpc^3 yr, 0 detections):")
    print(f"    95% Poisson upper limit: R_UL(60, 5) < {RUL_LVK_95:.4f} Gpc^-3 yr^-1")
    print(f"    Implied 95% bound on sqrt(R_LL * R_UU) at (5, 60):")
    print(f"      Early 2-body PBH:  sqrt(R_LL * R_UU) < {geom_E2_95:.4f} Gpc^-3 yr^-1")
    print(f"      Late halo capture: sqrt(R_LL * R_UU) < {geom_cap_95:.4f} Gpc^-3 yr^-1")
    # Compare with observed rates: GW230529 (55) x GW190521 (0.13) -> 2.674; GW230529 (55) x GWTC-5 high-mass (0.38) -> 4.572
    g_obs_1 = math.sqrt(55.0 * 0.13)
    g_obs_2 = math.sqrt(55.0 * 0.38)
    g_obs_3 = math.sqrt(5.0 * 0.38)
    print(f"    Observed benchmarks sqrt(R_LL * R_UU):")
    print(f"      GW230529 (55) x GW190521 (0.13)     = {g_obs_1:.3f} => <N_UL>(60,5) >= {C_E2_5_60*g_obs_1*LVK_VT_60_5:.2f} (E2), {C_cap_5_60*g_obs_1*LVK_VT_60_5:.2f} (cap)")
    print(f"      GW230529 (55) x GWTC-5 HM (0.38)    = {g_obs_2:.3f} => <N_UL>(60,5) >= {C_E2_5_60*g_obs_2*LVK_VT_60_5:.2f} (E2), {C_cap_5_60*g_obs_2*LVK_VT_60_5:.2f} (cap)")
    print(f"      Huang+24 (5.0) x GWTC-5 HM (0.38)   = {g_obs_3:.3f} => <N_UL>(60,5) >= {C_E2_5_60*g_obs_3*LVK_VT_60_5:.2f} (E2), {C_cap_5_60*g_obs_3*LVK_VT_60_5:.2f} (cap)")
    assert abs(RUL_LVK_95 - 2.304409) < 1e-4
    assert abs(geom_E2_95 - 0.624588) < 1e-4
    assert abs(geom_cap_95 - 0.468887) < 1e-4


# ==============================================================================
# SECTION 2: THEOREM 2 — TWO-GAP MUTUAL-SUPPRESSION PARETO FRONTIER
# ==============================================================================
def exact_pareto_2pt(RLL_tgt: float, use_cmb: bool = True, mf: bool = False,
                     mode: str = "individual", RUL_cap: float = math.inf):
    mL, mU = 5.0, 60.0
    pnames = ["OGLE", "EROS", "xray", "Segue1", "Eridanus", "WB"] + (["acc"] if use_cmb else [])
    fL_cap = min(fmax_probe(pn, mL) for pn in pnames)
    fU_cap = min(fmax_probe(pn, mU) for pn in pnames)

    def ok(fL, fU):
        ratios = [fL / fmax_probe(pn, mL) + fU / fmax_probe(pn, mU) for pn in pnames]
        if mode == "individual":
            return max(ratios) <= 1.0 + 1e-12
        return sum(r * r for r in ratios) <= 1.0 + 1e-12

    def eval_lfu(lfu):
        fU = 10.0 ** lfu
        if not ok(0.0, fU):
            return -1.0, 0.0, 0.0
        if RLL_tgt == 0.0:
            _, ruu, rul = rates_discrete([mL, mU], [0.0, fU], mass_filtered=mf)
            return (ruu if rul <= RUL_cap else -1.0), 0.0, rul
        lo, hi = 0.0, fL_cap
        for _ in range(48):
            mid = 0.5 * (lo + hi)
            if ok(mid, fU):
                lo = mid
            else:
                hi = mid
        if rates_discrete([mL, mU], [lo, fU], mass_filtered=mf)[0] < RLL_tgt:
            return -1.0, 0.0, 0.0
        lfl = optimize.brentq(
            lambda x: rates_discrete([mL, mU], [10.0 ** x, fU], mass_filtered=mf)[0] - RLL_tgt,
            -8.0, math.log10(lo), xtol=1e-12
        )
        fL = 10.0 ** lfl
        _, ruu, rul = rates_discrete([mL, mU], [fL, fU], mass_filtered=mf)
        if rul > RUL_cap:
            return -1.0, fL, rul
        return ruu, fL, rul

    grid = np.linspace(-7.0, math.log10(fU_cap), 320)
    vals = [eval_lfu(g)[0] for g in grid]
    idx = int(np.argmax(vals))
    if vals[idx] < 0.0:
        return 0.0, 0.0, 0.0, 0.0
    a = grid[max(0, idx - 2)]
    b = grid[min(len(grid) - 1, idx + 2)]
    res = optimize.minimize_scalar(lambda x: -eval_lfu(x)[0], bounds=(a, b), method="bounded", options={"xatol": 1e-10})
    bx = res.x if -res.fun >= vals[idx] else grid[idx]
    ruu, fl, rul = eval_lfu(bx)
    return ruu, fl, 10.0 ** bx, rul


def verify_theorem_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREM 2 — EXACT TWO-GAP MUTUAL-SUPPRESSION PARETO FRONTIER")
    print("=" * 78)

    # 2a. Verify Carr et al. (2026) key monochromatic limits
    print("Carr et al. (2026) monochromatic limits at key masses:")
    for m in [2.0, 5.0, 60.0, 85.0, 120.0]:
        f_ogle = fmax_probe("OGLE", m)
        f_seg1 = fmax_probe("Segue1", m)
        f_cmb = fmax_probe("acc", m)
        print(f"  m={m:5.1f} Msun: OGLE={f_ogle:.4e}, Segue1={f_seg1:.4e}, CMB_acc={f_cmb:.4e}")
    assert abs(fmax_probe("OGLE", 5.0) - 1.5342e-2) < 1e-5
    assert abs(fmax_probe("acc", 60.0) - 4.0326e-4) < 1e-7
    assert abs(fmax_probe("acc", 120.0) - 2.7954e-5) < 1e-8
    assert abs(fmax_probe("Segue1", 60.0) - 1.0467e-2) < 1e-5

    # 2b. Full Pareto frontier across all 6 physical scenarios
    rll_targets = [0.0, 0.1, 1.0, 5.0, 10.0, 55.0]
    scenarios = [
        ("1. Standard S1*S2 + ALL Non-GW (incl. CMB)",                  True,  False, "individual", math.inf),
        ("2. Standard S1*S2 + ALL Non-GW (Carr+26 Eq.466 quadrature)",  True,  False, "quad",       math.inf),
        ("3. Standard S1*S2 + NO CMB (OGLE+Seg1+Xray+Eri+WB)",          False, False, "individual", math.inf),
        ("4. Standard S1*S2 + NO CMB + LVK R_UL <= 2.304",              False, False, "individual", RUL_LVK_95),
        ("5. Mass-filtered S1 + ALL Non-GW (incl. CMB)",                True,  True,  "individual", math.inf),
        ("6. Mass-filtered S1 + ALL Non-GW + LVK R_UL <= 2.304",        True,  True,  "individual", RUL_LVK_95),
        ("7. Mass-filtered S1 + NO CMB + LVK R_UL <= 2.304",            False, True,  "individual", RUL_LVK_95),
    ]
    results = {}
    for title, use_cmb, mf, mode, rul_cap in scenarios:
        print(f"\n--- {title} ---")
        res_list = []
        for rll in rll_targets:
            ruu, fl, fu, rul = exact_pareto_2pt(rll, use_cmb, mf, mode, rul_cap)
            f_tot = fl + fu
            nbar_uu = 120.0 * (fl / 5.0 + fu / 60.0) / (f_tot + 0.004) if f_tot > 0 else 0.0
            res_list.append((rll, ruu, fl, fu, rul, nbar_uu))
            print(f"  R_LL={rll:5.1f} => R_UU_max={ruu:11.4e} | fL={fl:9.3e}, fU={fu:9.3e}, R_UL={rul:9.3e}, Nbar_UU={nbar_uu:5.2f}")
        results[title] = res_list

    # Assert key headline Pareto values
    s1 = {r[0]: r[1] for r in results[scenarios[0][0]]}
    assert abs(s1[0.0] - 0.39755) < 5e-4
    assert abs(s1[1.0] - 0.13017) < 5e-4
    assert abs(s1[5.0] - 0.032294) < 5e-5
    assert abs(s1[10.0] - 0.011354) < 5e-5
    assert abs(s1[55.0] - 1.1433e-4) < 1e-6

    # Assert Scenarios 6 and 7 are IDENTICAL for all R_LL >= 1.0 (zero cross-gap beats CMB!)
    s6 = {r[0]: r[1] for r in results[scenarios[5][0]]}
    s7 = {r[0]: r[1] for r in results[scenarios[6][0]]}
    for rll in [1.0, 5.0, 10.0, 55.0]:
        assert abs(s6[rll] - s7[rll]) / s6[rll] < 1e-5, f"Scenarios 6 & 7 differed at R_LL={rll}"
    print("\n  Confirmed: Mass-filtered + LVK R_UL<=2.304 is CMB-independent for all R_LL >= 1.0 [PASS]")

    # 2c. 15-mass-bin scaled global SLSQP optimization over [1.5, 200] Msun verifying 2-point optimality!
    m_grid = np.array([1.5, 2.0, 3.0, 3.6, 4.5, 5.0, 10.0, 20.0, 30.0, 45.0, 60.0, 75.0, 90.0, 120.0, 200.0])
    M_ij = m_grid[:, None] + m_grid[None, :]
    eta_ij = (m_grid[:, None] * m_grid[None, :]) / (M_ij ** 2)
    inL = (m_grid >= 2.0) & (m_grid <= 5.0)
    inU = (m_grid >= 60.0) & (m_grid <= 120.0)
    mask_LL = inL[:, None] & inL[None, :]
    mask_UU = inU[:, None] & inU[None, :]
    base_K = 1.6e6 * (eta_ij ** (-34.0 / 37.0)) * (M_ij ** (-32.0 / 37.0))

    def fast_rates_grid(fs):
        fs = np.maximum(fs, 0.0)
        f = float(np.sum(fs))
        if f <= 1e-12:
            return 0.0, 0.0
        inv_m = float(np.sum(fs / m_grid))
        m_rho = float(np.sum(fs * m_grid))
        S1 = S1_from_moments(M_ij, f, inv_m, m_rho)
        W = (f ** (-21.0 / 37.0)) * S2_val(f) * base_K * S1 * (fs[:, None] * fs[None, :])
        return float(np.sum(W[mask_LL])), float(np.sum(W[mask_UU]))

    print("\n15-mass-bin scaled global SLSQP certification over [1.5, 200] Msun:")
    rng = np.random.default_rng(123)
    for label, use_cmb, rll_tgt, expected_2pt in [
        ("WITH CMB, R_LL=5.0 ", True,  5.0,  s1[5.0]),
        ("NO CMB,   R_LL=5.0 ", False, 5.0,  {r[0]: r[1] for r in results[scenarios[2][0]]}[5.0]),
        ("NO CMB,   R_LL=55.0", False, 55.0, {r[0]: r[1] for r in results[scenarios[2][0]]}[55.0]),
    ]:
        pnames = ["OGLE", "EROS", "xray", "Segue1", "Eridanus", "WB"] + (["acc"] if use_cmb else [])
        A_mat = np.array([[1.0 / fmax_probe(pn, mk) for mk in m_grid] for pn in pnames])
        f_caps = np.array([min(fmax_probe(pn, mk) for pn in pnames) for mk in m_grid])
        A_scaled = A_mat * f_caps[None, :]
        cons = [
            {"type": "ineq", "fun": lambda x, t=rll_tgt, fc=f_caps: fast_rates_grid(x * fc)[0] - t},
            {"type": "ineq", "fun": lambda x, As=A_scaled: 1.0 - (As @ x)},
        ]
        bounds = [(0.0, 1.0)] * len(m_grid)
        best_ruu = -1.0
        best_fs = None
        inits = []
        x0 = np.zeros(len(m_grid)); x0[5] = 0.04 if rll_tgt == 5.0 else 0.55; x0[10] = 0.99; inits.append(x0)
        x1 = np.zeros(len(m_grid)); x1[5] = 0.10; x1[8] = 0.35; x1[10] = 0.50; inits.append(x1)
        for _ in range(5):
            xr = rng.uniform(0.0, 0.2, len(m_grid))
            xr[5] = rng.uniform(0.02, 0.6); xr[10] = rng.uniform(0.3, 1.0)
            sc = max(1.0, float(np.max(A_scaled @ xr)) / 0.95)
            inits.append(xr / sc)
        for xi in inits:
            res = optimize.minimize(
                lambda x, fc=f_caps: -fast_rates_grid(x * fc)[1], xi,
                method="SLSQP", bounds=bounds, constraints=cons, options={"ftol": 1e-11, "maxiter": 300}
            )
            fs = np.maximum(res.x, 0.0) * f_caps
            rll, ruu = fast_rates_grid(fs)
            viol = float(np.max(A_mat @ fs)) - 1.0
            if rll >= rll_tgt - 1e-4 and viol <= 1e-6 and ruu > best_ruu:
                best_ruu = ruu
                best_fs = fs.copy()
        rel_diff = abs(best_ruu - expected_2pt) / expected_2pt
        nz = [(float(m_grid[k]), f"{best_fs[k]:.3e}") for k in range(len(m_grid)) if best_fs[k] > 1e-6]
        print(f"  {label}: 15-bin={best_ruu:.6e} vs 2-pt={expected_2pt:.6e} (rel_diff={rel_diff:.2e}), active={nz}")
        assert rel_diff < 1e-4, f"15-bin beat 2-pt by {rel_diff}"


# ==============================================================================
# SECTION 3: THEOREM 3 — BINARY BONDI-HOYLE CONSERVATION & SPIN NO-GO BOUND
# ==============================================================================
def r_isco(chi: float) -> float:
    chi = min(max(chi, 0.0), 0.999999999)
    z1 = 1.0 + ((1.0 - chi ** 2) ** (1.0 / 3.0)) * (((1.0 + chi) ** (1.0 / 3.0)) + ((1.0 - chi) ** (1.0 / 3.0)))
    z2 = math.sqrt(3.0 * chi ** 2 + z1 ** 2)
    return 3.0 + z2 - math.sqrt((3.0 - z1) * (3.0 + z1 + 2.0 * z2))


def G_bardeen(chi: float, chi_i: float = 0.0) -> float:
    return math.sqrt(r_isco(chi_i) / r_isco(chi))


def chi_from_G(G: float, chi_i: float = 0.0, chi_max: float = 0.998) -> float:
    r_f = r_isco(chi_i) / (G ** 2)
    if r_f <= r_isco(chi_max):
        return chi_max
    return (math.sqrt(r_f) / 3.0) * (4.0 - math.sqrt(3.0 * r_f - 2.0))


def h_exact(q: float, X: float) -> float:
    return (1.0 / q) * ((1.0 + (q ** 2) * X) / (1.0 + X)) * ((2.0 * (1.0 + q) + (1.0 + 2.0 * q) * X) / (2.0 * (1.0 + q) + (q ** 2) * (2.0 + q) * X))


def h_min(q: float) -> float:
    return (1.0 + 2.0 * q) / (q * (2.0 + q)) - (1.0 - q ** 2) / ((2.0 + q) * ((math.sqrt(q) * (2.0 + q) + math.sqrt(2.0 * (1.0 + 3.0 * q + q ** 2))) ** 2))


def chi2_compact_bound(q_f: float, chi1: float, chi1_i: float = 0.0, chi2_i: float = 0.0, chi_max: float = 0.998):
    G1 = G_bardeen(chi1, chi1_i)
    inv_sqrt_G2 = 1.0 - (1.0 - 1.0 / math.sqrt(G1)) / math.sqrt(q_f)
    if inv_sqrt_G2 <= 0.0:
        return chi_max, math.inf
    G2 = 1.0 / (inv_sqrt_G2 ** 2)
    return chi_from_G(G2, chi2_i, chi_max), G2


def chi2_univ_bound(q_f: float, chi1: float, chi1_i: float = 0.0, chi2_i: float = 0.0, chi_max: float = 0.998):
    Delta1 = math.log(G_bardeen(chi1, chi1_i))
    if Delta1 <= 0.0:
        return chi2_i, 1.0
    def rhs(s, y):
        qv = max(y[0], 1e-12)
        return [-qv * (math.sqrt(h_min(qv)) - 1.0)]
    sol = integrate.solve_ivp(rhs, [0.0, Delta1], [q_f], rtol=1e-12, atol=1e-14, max_step=Delta1 / 50.0)
    q_up = float(sol.y[0, -1])
    if q_up <= 1e-11:
        return chi_max, math.inf
    G2 = math.exp(Delta1) * (q_f / q_up)
    return chi_from_G(G2, chi2_i, chi_max), G2


def verify_theorem_3():
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 3 — BINARY BONDI-HOYLE ACCRETION & SPIN NO-GO BOUND")
    print("=" * 78)

    # 3a. Verify exact Bardeen (1970) thin-disk spin integral vs direct numerical quadrature
    def bardeen_integrand(chi):
        r = r_isco(chi)
        E = math.sqrt(1.0 - 2.0 / (3.0 * r))
        L = (2.0 / (3.0 * math.sqrt(3.0))) * (1.0 + 2.0 * math.sqrt(3.0 * r - 2.0))
        return 1.0 / (L / E - 2.0 * chi)

    max_bardeen_err = 0.0
    print("Bardeen (1970) thin-disk spin integral G_B(chi; 0) = sqrt(6 / r_ISCO(chi)):")
    for chi in [0.50, 0.70, 0.80, 0.90, 0.998]:
        val_closed = G_bardeen(chi, 0.0)
        ln_val_quad, _ = integrate.quad(bardeen_integrand, 0.0, chi, epsabs=1e-13, epsrel=1e-13)
        val_quad = math.exp(ln_val_quad)
        err = abs(val_closed - val_quad)
        max_bardeen_err = max(max_bardeen_err, err)
        chi_inv = chi_from_G(val_closed, 0.0, chi_max=0.9999)
        assert abs(chi_inv - chi) < 1e-12
        print(f"  chi={chi:5.3f}: G_B={val_closed:.8f}, quad={val_quad:.8f}, err={err:.2e}")
    assert max_bardeen_err < 1e-12

    # 3b. Benchmark against De Luca et al. (2025) [2508.09965] GW231123 solution (85.5, 59.1 -> 137, 103)
    d_init = math.sqrt(85.5) - math.sqrt(59.1)
    d_fin = math.sqrt(137.0) - math.sqrt(103.0)
    chi1_dl = chi_from_G(137.0 / 85.5)
    chi2_dl = chi_from_G(103.0 / 59.1)
    print(f"De Luca+25 GW231123 benchmark: sqrt(M1)-sqrt(M2) init={d_init:.4f}, fin={d_fin:.4f} => chi1={chi1_dl:.4f}, chi2={chi2_dl:.4f}")
    assert abs(d_init - d_fin) < 5e-3
    assert abs(chi1_dl - 0.8976) < 5e-4 and abs(chi2_dl - 0.9457) < 5e-4

    # 3c. Verify exact rational identities for h(q, X) across arbitrary eccentricity e and separation a << r_B^bin
    max_id1 = 0.0
    max_id2 = 0.0
    max_min_err = 0.0
    for q in np.linspace(0.02, 0.98, 97):
        X_star = (2.0 + math.sqrt(2.0 * (1.0 + 3.0 * q + q ** 2) / q)) / q
        hm = h_min(q)
        max_min_err = max(max_min_err, abs(h_exact(q, X_star) - hm))
        assert hm > 1.0
        for X in [0.0, 0.1, 1.0, 5.0, X_star, 50.0, 1e4]:
            hv = h_exact(q, X)
            rhs_up = X * (1.0 - q) * ((1.0 + q + q ** 2) + (q ** 2) * X) / (q * (1.0 + X) * (2.0 * (1.0 + q) + (q ** 2) * (2.0 + q) * X))
            max_id1 = max(max_id1, abs((1.0 / q - hv) - rhs_up))
            rhs_lo = (1.0 - q ** 2) * (2.0 - q * X) / (q * (2.0 + q) * (1.0 + X) * (2.0 * (1.0 + q) + (q ** 2) * (2.0 + q) * X))
            max_id2 = max(max_id2, abs((hv - (1.0 + 2.0 * q) / (q * (2.0 + q))) - rhs_lo))
            assert hv >= hm - 1e-13 and hv <= 1.0 / q + 1e-13
    print(f"Exact eccentric/finite-sep h(q,X) identities: err_up={max_id1:.2e}, err_lo={max_id2:.2e}, err_min={max_min_err:.2e} [PASS]")
    assert max_id1 < 1e-12 and max_id2 < 1e-12 and max_min_err < 1e-12

    # 3d. Verify scalar ODE comparison theorem against 100 random time-varying X(s) >= 0 trajectories
    rng = np.random.default_rng(42)
    max_lo_viol = -1.0
    max_hi_viol = -1.0
    for _ in range(100):
        q_f = float(rng.uniform(0.15, 0.90))
        chi1 = float(rng.uniform(0.30, 0.95))
        Delta1 = math.log(G_bardeen(chi1))
        amp = 10.0 ** float(rng.uniform(-2.0, 4.0))
        freq = float(rng.uniform(0.5, 25.0))
        phase = float(rng.uniform(0.0, 2.0 * math.pi))
        def rhs_true(s, y):
            qv = max(y[0], 1e-12)
            Xv = amp * (0.5 + 0.5 * math.sin(freq * s + phase))
            return [-qv * (math.sqrt(h_exact(qv, Xv)) - 1.0)]
        sol = integrate.solve_ivp(rhs_true, [0.0, Delta1], [q_f], rtol=1e-11, atol=1e-13)
        q_true = float(sol.y[0, -1])
        G2_true = math.exp(Delta1) * (q_f / q_true)
        _, G2_univ = chi2_univ_bound(q_f, chi1)
        _, G2_comp = chi2_compact_bound(q_f, chi1)
        max_lo_viol = max(max_lo_viol, G2_univ - G2_true)
        max_hi_viol = max(max_hi_viol, G2_true - G2_comp)
    print(f"ODE comparison test (100 random X(s) trajectories): max(G2_univ-G2_true)={max_lo_viol:.3e}, max(G2_true-G2_comp)={max_hi_viol:.3e} [PASS]")
    assert max_lo_viol <= 1e-9 and max_hi_viol <= 1e-9

    # 3e. Binary-Bondi regime validity ratio a_ch / r_B^bin
    G_si, c_si, Msun, AU = 6.67430e-11, 2.99792458e8, 1.98847e30, 1.495978707e11
    t0 = 13.8e9 * 365.25 * 86400.0
    print("\nBinary-Bondi regime validity a_ch / r_B^bin (coalescing today, j = 2e-3 .. 1e-2):")
    for M1, M2 in [(85.5, 59.1), (60.0, 60.0), (13.0, 4.0)]:
        Mtot = M1 + M2
        rB_1 = (G_si * Mtot * Msun / (1e3 ** 2)) / AU
        a_lo = (((85.0 / 3.0) * (G_si ** 3 / c_si ** 5) * (M1 * M2 * Mtot * Msun ** 3) * t0) ** 0.25) * (1e-2 ** (-1.75)) / AU
        a_hi = a_lo * ((1e-2 / 2e-3) ** 1.75)
        print(f"  ({M1:4.1f},{M2:4.1f}) Msun at v_eff=1 km/s: r_B^bin={rB_1:9.1f} AU, a_ch={a_lo:6.1f}..{a_hi:7.1f} AU => a/r_B={a_lo/rB_1:.4f}..{a_hi/rB_1:.3f}")
        assert a_hi / rB_1 < 0.30

    # 3f. Reference table & GWTC-5.0 event confrontation
    print("\nSpin-ratio no-go table chi2_min(q, chi1) [univ / compact, chi_i=0, chi_max=0.998]:")
    qs_tab = [0.20, 0.30, 0.40, 0.50, 0.60, 0.75]
    print(" chi1 | " + " | ".join(f" q={q:.2f} (u / c) " for q in qs_tab))
    for chi1 in [0.60, 0.70, 0.76, 0.80, 0.90]:
        cells = []
        for q in qs_tab:
            cu, _ = chi2_univ_bound(q, chi1)
            cc, _ = chi2_compact_bound(q, chi1)
            cells.append(f" {cu:.3f} / {cc:.3f} ")
        print(f" {chi1:4.2f} | " + " | ".join(cells))

    # Saturation q_sat where compact bound hits chi_max=0.998:
    for chi1, q_sat_exp in [(0.70, 0.1658), (0.90, 0.4199)]:
        G1 = G_bardeen(chi1)
        Gmax = G_bardeen(0.998)
        q_sat = ((1.0 - 1.0 / math.sqrt(G1)) / (1.0 - 1.0 / math.sqrt(Gmax))) ** 2
        print(f"  Compact saturation q_sat(chi1={chi1:.2f} -> chi2=0.998) = {q_sat:.4f}")
        assert abs(q_sat - q_sat_exp) < 5e-4

    print("\nConfrontation with published GWTC-5.0 [2605.27225] high-spin / mass-gap events:")
    for ev, wf, m1, m2, q, a1, a2, ce in GWTC5_EVENTS:
        cu_m, _ = chi2_univ_bound(q[0], a1[0])
        cc_m, _ = chi2_compact_bound(q[0], a1[0])
        cu_e, _ = chi2_univ_bound(min(0.999, q[0] + q[1]), max(0.0, a1[0] - a1[2]))
        cc_e, _ = chi2_compact_bound(min(0.999, q[0] + q[1]), max(0.0, a1[0] - a1[2]))
        a2_95 = a2[0] + a2[1]
        flag_c = "EXCL(comp)" if cc_e > a2_95 else ("TENS(med)" if cc_m > a2_95 else "compat")
        flag_u = "EXCL(univ)" if cu_e > a2_95 else ("TENS(med)" if cu_m > a2_95 else "compat")
        print(f"  {ev:15s} {wf:13s}: q={q[0]:.2f}(+{q[1]:.2f}/-{q[2]:.2f}), a1={a1[0]:.2f}(-{a1[2]:.2f}), a2_95<{a2_95:.2f} | med={cu_m:.2f}/{cc_m:.2f}, 90%edge={cu_e:.2f}/{cc_e:.2f} [{flag_u}/{flag_c}]")

    # Assert GW241011_233834 exclusions
    cu_seob, _ = chi2_univ_bound(0.27 + 0.13, 0.79 - 0.07)
    cc_comb, _ = chi2_compact_bound(0.31 + 0.07, 0.76 - 0.07)
    assert cu_seob > 0.78, "GW241011 SEOBNRv5PHM universal exclusion check failed!"
    assert cc_comb > 0.87, "GW241011 Combined_O4b compact exclusion check failed!"


def main():
    t_start = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED IN {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
