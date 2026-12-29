#!/usr/bin/env python3
"""
Standalone verification script for PC-005335 (PC-5335):
Joint finite-size and chiral-limit scaling of the disconnected chiral
susceptibility in the Roberge-Weiss plane.

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
Reproduces all analytical identities, RG exponents, crossover rays,
staggered-ChPT taste-splitting checks, two-scale-factor universality
predictions, and quantitative fits to the published HISQ data of
Cuteri et al., Phys. Rev. D 106, 014510 (2022) [arXiv:2205.12707].
"""

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import math
import sys
import numpy as np
from scipy.special import iv
from scipy.optimize import minimize

# =============================================================================
# 0. PUBLISHED INPUT DATA FROM CITED SOURCES
# =============================================================================
# Scale setting from arXiv:2205.12707 Sec. II: f_K = 155.7(2)/sqrt(2) MeV, Nt = 4
F_K = 155.7 / math.sqrt(2.0)  # 110.0965258... MeV
N_TAU = 4

# Table II of arXiv:2205.12707 (3D Z(2) joint FSS fits to M and chi_M, Ns >= 24)
TABLE_II = {
    "m27":  {"H": 1.0 / 27.0,  "T_RW": 202.4, "T_RW_err": 0.1, "zf0": -1.22, "zf0_err": 0.03, "AM": 0.106},
    "m160": {"H": 1.0 / 160.0, "T_RW": 197.3, "T_RW_err": 0.1, "zf0": -1.09, "zf0_err": 0.03, "AM": 0.0962},
    "m320": {"H": 1.0 / 320.0, "T_RW": 196.4, "T_RW_err": 0.1, "zf0": -1.04, "zf0_err": 0.01, "AM": 0.0938},
}

# Table III of arXiv:2205.12707 (Ns = 32 chiral pseudocritical temperatures, MeV)
TABLE_III = {
    "m27":  {"T_infl": 203.9, "T_peak": 203.5, "T_peak_err": 0.2},
    "m160": {"T_infl": 198.1, "T_peak": 198.5, "T_peak_err": 0.2},
    "m320": {"T_infl": 197.2, "T_peak": 195.9, "T_peak_err": 0.6},
}

# Appendix B Table V of arXiv:2205.12707: polynomial coefficients of f_{chi,L}(z_f)
A_CHI_MINUS = [
    0.1865488600, -0.0104687427, -0.0100293663, 0.0028114078,
    0.0014778888,  0.0002217242,  0.0000145429, 0.0000003601,
]
A_CHI_PLUS = [
    0.1865488600, -0.0104687427, -0.0100293663,  0.0031707877,
   -0.0004630978,  0.0000374132, -0.0000015983,  0.0000000280,
]

# Vector-extracted published data from Fig. 6 (pbp_m*.pdf & chidisc_m*.pdf) of arXiv:2205.12707.
# Every temperature T matches Appendix A Table IV to <= 0.01 MeV.
# Format: list of (T_MeV, value, stat_err)
CHIDISC_DATA = {
    "m27": {
        16: [
            (178.29, 35.764, 1.011), (187.79, 46.209, 1.877), (192.75, 57.425, 1.252),
            (197.85, 77.329, 1.276), (203.09, 90.542, 1.155), (208.48, 67.172, 2.816),
            (214.01, 21.877, 1.757), (216.95, 15.355, 1.588),
        ],
        24: [
            (187.79, 34.440, 0.794), (192.75, 39.639, 0.698), (197.85, 59.013, 3.995),
            (199.92, 87.629, 4.067), (202.03, 126.859, 4.356), (203.09, 143.706, 2.960),
            (204.16, 131.889, 4.573), (206.30, 110.036, 5.439), (208.48, 76.173, 4.741),
            (214.01, 26.330, 1.107),
        ],
        32: [
            (178.29, 29.410, 0.626), (187.79, 32.900, 0.361), (192.75, 37.858, 0.794),
            (197.85, 48.424, 1.300), (199.92, 71.023, 6.330), (202.03, 139.085, 4.886),
            (203.09, 175.259, 5.872), (204.16, 178.508, 6.619), (206.30, 114.176, 7.846),
            (208.48, 82.912, 7.485), (214.01, 23.442, 1.155),
        ],
    },
    "m160": {
        16: [
            (178.29, 219.350, 9.386), (182.98, 231.288, 6.306), (187.79, 211.745, 4.477),
            (192.75, 162.984, 5.872), (195.79, 137.665, 4.910), (197.85, 99.783, 4.862),
            (199.93, 79.278, 4.573), (202.03, 63.971, 2.840), (203.09, 52.082, 2.214),
        ],
        24: [
            (178.29, 96.125, 3.610), (182.98, 129.338, 2.070), (187.79, 155.572, 4.332),
            (192.75, 207.605, 6.402), (195.79, 266.715, 6.113), (197.85, 279.278, 7.509),
            (199.93, 196.871, 16.077), (202.03, 111.865, 7.894), (203.09, 78.652, 6.354),
        ],
        32: [
            (178.29, 82.214, 2.118), (182.98, 88.809, 2.455), (187.79, 103.008, 2.214),
            (192.75, 161.974, 8.905), (194.17, 179.783, 10.542), (195.79, 205.776, 13.237),
            (196.82, 304.404, 18.195), (197.85, 355.620, 8.953), (198.88, 350.566, 18.339),
            (199.93, 268.929, 22.286), (202.03, 146.859, 12.659), (203.09, 71.576, 4.380),
        ],
    },
    "m320": {
        24: [
            (178.29, 300.361, 3.008), (182.98, 351.324, 8.724), (187.80, 384.898, 4.392),
            (192.75, 402.708, 4.874), (195.79, 375.692, 7.461), (197.85, 306.197, 12.936),
            (199.93, 198.436, 16.968), (202.03, 88.207, 9.025), (203.09, 58.965, 6.378),
            (206.30, 22.262, 2.888),
        ],
        32: [
            (178.29, 154.753, 3.249), (182.98, 177.978, 3.129), (187.80, 217.509, 5.235),
            (192.75, 315.764, 24.789), (195.79, 454.753, 24.067), (197.85, 420.878, 30.505),
            (199.93, 222.262, 13.718), (202.03, 94.224, 8.183), (203.09, 52.708, 2.647),
            (206.30, 19.615, 1.083),
        ],
    },
}

PBP_DATA = {
    "m27": {
        16: [
            (178.29, 16.530, 0.069), (187.79, 15.085, 0.102), (192.75, 14.017, 0.106),
            (197.85, 12.193, 0.095), (203.09, 9.623, 0.128), (208.48, 6.212, 0.171),
            (214.01, 3.550, 0.102), (216.95, 2.944, 0.087),
        ],
        24: [
            (187.79, 15.787, 0.019), (192.75, 15.046, 0.035), (197.85, 13.909, 0.082),
            (199.92, 12.919, 0.145), (202.03, 11.246, 0.141), (203.09, 10.502, 0.123),
            (204.16, 9.444, 0.141), (206.30, 7.272, 0.115), (208.48, 5.844, 0.093),
            (214.01, 3.609, 0.050),
        ],
        32: [
            (178.29, 16.894, 0.017), (187.79, 15.794, 0.013), (192.75, 15.124, 0.024),
            (197.85, 14.136, 0.022), (199.92, 13.445, 0.074), (202.03, 11.864, 0.093),
            (203.09, 10.812, 0.093), (204.16, 9.520, 0.115), (206.30, 7.235, 0.147),
            (208.48, 5.803, 0.076), (214.01, 3.570, 0.043),
        ],
    },
    "m160": {
        16: [
            (178.29, 10.855, 0.147), (182.98, 9.408, 0.131), (187.79, 8.040, 0.082),
            (192.75, 6.315, 0.092), (195.79, 5.134, 0.139), (197.85, 4.041, 0.143),
            (199.93, 3.368, 0.094), (202.03, 2.838, 0.068), (203.09, 2.382, 0.049),
        ],
        24: [
            (178.29, 13.987, 0.088), (182.98, 13.142, 0.072), (187.79, 11.974, 0.076),
            (192.75, 10.417, 0.115), (195.79, 8.532, 0.168), (197.85, 6.439, 0.190),
            (199.93, 4.374, 0.192), (202.03, 2.976, 0.119), (203.09, 2.456, 0.098),
        ],
        32: [
            (178.29, 14.408, 0.023), (182.98, 13.575, 0.031), (187.79, 12.706, 0.039),
            (192.75, 11.280, 0.070), (194.17, 10.834, 0.074), (195.79, 10.022, 0.155),
            (196.82, 8.910, 0.219), (197.85, 7.433, 0.157), (198.88, 6.008, 0.184),
            (199.93, 4.849, 0.196), (202.03, 3.095, 0.123), (203.09, 2.272, 0.059),
        ],
    },
    "m320": {
        24: [
            (178.29, 12.731, 0.031), (182.98, 11.505, 0.074), (187.80, 10.135, 0.070),
            (192.75, 8.091, 0.123), (195.79, 5.951, 0.207), (197.85, 4.374, 0.207),
            (199.93, 2.956, 0.137), (202.03, 1.744, 0.084), (203.09, 1.404, 0.068),
            (206.30, 0.892, 0.035),
        ],
        32: [
            (178.29, 13.700, 0.031), (182.98, 12.712, 0.043), (187.80, 11.603, 0.061),
            (192.75, 9.944, 0.139), (195.79, 8.111, 0.194), (197.85, 4.722, 0.286),
            (199.93, 2.882, 0.141), (202.03, 1.693, 0.078), (203.09, 1.351, 0.043),
            (206.30, 0.859, 0.018),
        ],
    },
}


# =============================================================================
# CHECK 1: RG EXPONENTS, STABILITY FLIP y_w, AND CROSSOVER RAY IDENTITIES
# =============================================================================
def check_1_rg_and_rays():
    print("=" * 76)
    print("CHECK 1: 3D RG EXPONENTS, STABILITY FLIP y_w, AND CROSSOVER RAY IDENTITIES")
    print("=" * 76)

    # 3D Ising Z(2): Ferrenberg-Xu-Landau [1806.03558] Table VII (quoting Kos et al. 2016: nu=0.629971(4), gamma=1.237075(8))
    nu_I = 0.629971
    gamma_I = 1.237075
    eta_I = 2.0 - gamma_I / nu_I
    alpha_I = 2.0 - 3.0 * nu_I
    alpha_over_nu_I = alpha_I / nu_I

    # 3D O(2): Hasenbusch-Vicari [1108.0491] Table I (nu=0.6717(1), eta=0.0381(2))
    nu_2, eta_2 = 0.6717, 0.0381
    alpha_2 = 2.0 - 3.0 * nu_2
    beta_2 = nu_2 * (1.0 + eta_2) / 2.0
    delta_2 = (5.0 - eta_2) / (1.0 + eta_2)
    Delta_2 = beta_2 * delta_2
    nuc_2 = nu_2 / Delta_2

    # 3D O(4): Hasenbusch-Vicari [1108.0491] Table I (quoting Deng 2006: nu=0.7477(8), eta=0.0360(4))
    nu_4, eta_4 = 0.7477, 0.0360
    alpha_4 = 2.0 - 3.0 * nu_4
    beta_4 = nu_4 * (1.0 + eta_4) / 2.0
    gamma_4 = nu_4 * (2.0 - eta_4)
    delta_4 = (5.0 - eta_4) / (1.0 + eta_4)
    Delta_4 = beta_4 * delta_4
    nuc_4 = nu_4 / Delta_4

    # Also check Engels-Karsch (2014) [arXiv:1402.5302] O(4) set: nu=0.7377, beta=0.380, delta=4.824
    nu_4_EK = 0.7377
    yw_O4_EK = 1.0 / nu_4_EK + 1.0 / nu_I - 3.0

    # 3D O(2)+Z(2) Biconical FP: Calabrese-Pelissetto-Vicari (2003) [cond-mat/0209580]
    nu_bi, eta_bi, phi_bi = 0.7112, 0.0375, 1.250
    yH_bi = (5.0 - eta_bi) / 2.0
    delta_bi = (5.0 - eta_bi) / (1.0 + eta_bi)
    beta_bi = nu_bi * (1.0 + eta_bi) / 2.0
    Delta_bi = beta_bi * delta_bi

    # Stability eigenvalue of energy-energy coupling w phi_1^2 phi_2^2 at Decoupled FP
    yw_O2_Z2 = 1.0 / nu_2 + 1.0 / nu_I - 3.0
    yw_O4_Z2 = 1.0 / nu_4 + 1.0 / nu_I - 3.0
    assert yw_O2_Z2 > 0.07 and yw_O4_Z2 < -0.07 and yw_O4_EK < -0.05

    # Exact hyperscaling identity for Scenario C (Decoupled O(4)+Z(2) FP):
    # [2(beta_4 - 1)/Delta_4 - (alpha_I/nu_I)*nu_{c,4}] - (1/delta_4 - 1) == -2 * y_w * nu_{c,4}
    exp_H_RW_C = 2.0 * (beta_4 - 1.0) / Delta_4
    lhs_C = (exp_H_RW_C - alpha_over_nu_I * nuc_4) - (1.0 / delta_4 - 1.0)
    rhs_C = -2.0 * yw_O4_Z2 * nuc_4
    assert abs(lhs_C - rhs_C) < 1e-12, f"Scenario C identity failed: {lhs_C} vs {rhs_C}"

    theta_C_1 = nuc_4 * (1.0 + 2.0 * abs(yw_O4_Z2) * nu_I / alpha_I)
    theta_C_2 = ((1.0 - 1.0 / delta_4) + exp_H_RW_C) / alpha_over_nu_I
    assert abs(theta_C_1 - theta_C_2) < 1e-12, f"theta_C mismatch: {theta_C_1} vs {theta_C_2}"

    # Continuity of ray exponent along L = kappa * H^(-theta) in Scenario C:
    # 0 < theta < nuc_4: (gamma_4/nu_4)*theta; at theta = nuc_4 equals 1 - 1/delta_4
    assert abs((gamma_4 / nu_4) * nuc_4 - (1.0 - 1.0 / delta_4)) < 1e-12
    # theta > theta_C: -exp_H_RW_C + (alpha_I/nu_I)*theta; at theta = theta_C equals 1 - 1/delta_4
    assert abs((-exp_H_RW_C + alpha_over_nu_I * theta_C_1) - (1.0 - 1.0 / delta_4)) < 1e-12

    # Exact hyperscaling identity for Scenario D (Coupled Biconical O(2)+Z(2) or beyond-Landau CFT):
    # (2/(nu_I * y_H) - 2) == (1/delta - 1) + (alpha_I/nu_I)/y_H
    exp_H_RW_D_1 = 2.0 / (nu_I * yH_bi) - 2.0
    exp_H_RW_D_2 = (1.0 / delta_bi - 1.0) + alpha_over_nu_I / yH_bi
    assert abs(exp_H_RW_D_1 - exp_H_RW_D_2) < 1e-12
    theta_D = 1.0 / yH_bi

    # Scenarios A and B crossover exponents
    theta_A = nu_I / (2.0 * alpha_I)
    theta_B = 2.0 * nu_I / alpha_I

    # Staggered spin-2 taste-breaking crossover (Hasenbusch-Vicari 1108.0491 Table II: Y_2^(O(4)) = 1.813(6))
    Y2_O4 = 1.813
    taste_exp_a_crit = Y2_O4 * nuc_4 / 2.0
    taste_exp_L_crit = Y2_O4 / 2.0

    print(f"  3D Ising Z(2): nu={nu_I:.6f}, alpha={alpha_I:.6f}, alpha/nu={alpha_over_nu_I:.6f}")
    print(f"  3D O(2):       nu={nu_2:.5f}, alpha={alpha_2:.5f}, 1/Delta={1/Delta_2:.5f}, nu_c={nuc_2:.5f}")
    print(f"  3D O(4):       nu={nu_4:.4f}, alpha={alpha_4:.4f}, beta={beta_4:.4f}, delta={delta_4:.4f}, "
          f"1/delta-1={1/delta_4-1:.5f}, nu_c={nuc_4:.5f}")
    print(f"  Stability flip: y_w[O(2)+Z(2)] = {yw_O2_Z2:+.5f} (UNSTABLE -> BFP)")
    print(f"                  y_w[O(4)+Z(2)] = {yw_O4_Z2:+.5f} (STABLE in LGW; EK14 set: {yw_O4_EK:+.5f})")
    print(f"  Scenario A (T_RW < T_chi): theta_eps=1/3, theta_p=1/2, theta_X = {theta_A:.4f}")
    print(f"  Scenario B (T_RW > T_chi): theta_X = {theta_B:.4f}")
    print(f"  Scenario C (DFP O(4)+Z(2)): T_RW-Tc ~ H^{(1-alpha_4)/Delta_4:.4f}, "
          f"A_RW ~ H^{exp_H_RW_C:.4f}, xi_chi ~ H^{-nuc_4:.4f}, L_X ~ H^{-theta_C_1:.4f}")
    print(f"    Identity check |LHS - RHS| = {abs(lhs_C - rhs_C):.2e} (PASS)")
    print(f"  Scenario D (BFP O(2)+Z(2)): T_RW-Tc ~ H^{phi_bi/Delta_bi:.4f}, "
          f"A_RW ~ H^{exp_H_RW_D_1:.4f}, L_X ~ xi_bi ~ H^{-theta_D:.4f}")
    print(f"    BFP spin-2 thermal specific-heat exponent 2*phi_bi/nu_bi - 3 = {2*phi_bi/nu_bi - 3:+.4f}")
    print(f"    Identity check |exp1 - exp2| = {abs(exp_H_RW_D_1 - exp_H_RW_D_2):.2e} (PASS)")
    print(f"  Taste-breaking crossover (Y_2^(O(4))={Y2_O4}):")
    print(f"    Critical T=Tc: a << H^{taste_exp_a_crit:.4f} (a^2 << H^{2*taste_exp_a_crit:.4f}), "
          f"at H=0: a << L^{-taste_exp_L_crit:.4f}")
    print(f"    Broken T<Tc:   a << H^0.5000 (a^2 << H^1.0000)")
    print()


# =============================================================================
# CHECK 2: 3D POISSON SUMMATION & LEUTWYLER-SMILGA SU(2) EPSILON-REGIME
# =============================================================================
def check_2_poisson_and_leutwyler_smilga():
    print("=" * 76)
    print("CHECK 2: 3D POISSON SUMMATION & LEUTWYLER-SMILGA SU(2) EPSILON-REGIME")
    print("=" * 76)

    # 2a. Exact 3D Poisson summation identity with spherical momentum cutoff + analytic UV tail
    m, L = 1.73, 2.41
    N_cut = 42
    K_cut = (2.0 * math.pi / L) * (N_cut + 0.5)
    grid = np.arange(-N_cut, N_cut + 1)
    gx, gy, gz = np.meshgrid(grid, grid, grid, indexing="ij")
    k2 = (2.0 * math.pi / L) ** 2 * (gx**2 + gy**2 + gz**2)
    mask = k2 <= K_cut**2
    S_mom_sphere = np.sum(1.0 / (k2[mask] + m**2) ** 2) / (L**3)
    # Exact UV integral for |k| > K_cut: int_{K_cut}^inf 4 pi k^2 dk / ((2 pi)^3 (k^2 + m^2)^2)
    # = (1/(2 pi^2)) * [ (pi/2 - atan(K_cut/m))/(2 m) + K_cut / (2 (K_cut^2 + m^2)) ]
    uv_tail = (1.0 / (2.0 * math.pi**2)) * (
        (0.5 * math.pi - math.atan(K_cut / m)) / (2.0 * m)
        + K_cut / (2.0 * (K_cut**2 + m**2))
    )
    S_mom_total = S_mom_sphere + uv_tail

    ns = np.array([
        math.sqrt(nx*nx + ny*ny + nz*nz)
        for nx in range(-10, 11) for ny in range(-10, 11) for nz in range(-10, 11)
        if (nx, ny, nz) != (0, 0, 0)
    ])
    S_poisson = (1.0 / (8.0 * math.pi * m)) * (1.0 + np.sum(np.exp(-m * L * ns)))
    rel_err = abs(S_mom_total - S_poisson) / S_poisson
    assert rel_err < 1e-4, f"Poisson identity check failed: rel_err={rel_err}"
    print(f"  3D Poisson sum (m={m}, L={L}): spherical k-sum+tail={S_mom_total:.8f}, "
          f"Poisson={S_poisson:.8f}, rel_err={rel_err:.2e} (PASS)")

    # 2b. Exact Leutwyler-Smilga SU(2) epsilon-regime topological sum
    def Z_nu_U2(nu, u1, u2):
        n = abs(nu)
        return 2.0 * (u2 * iv(n, u1) * iv(n + 1, u2) - u1 * iv(n + 1, u1) * iv(n, u2)) / (u2**2 - u1**2)

    u1, u2 = 0.37, 0.61
    Z_sum = sum(Z_nu_U2(nu, u1, u2) for nu in range(-15, 16))
    Z_su2 = 2.0 * iv(1, u1 + u2) / (u1 + u2)
    assert abs(Z_sum - Z_su2) < 1e-14

    # Verify d^2 ln Z_{SU(2)} / du_1 du_2 == d^2 ln Z_{SU(2)} / du_1^2 => chi_con == 0
    # and d^2 ln Z_{SU(2)} / du^2 |_{u=0} == 1/4, with 100% from |nu| = 1!
    eps = 1e-4
    # Finite-difference mixed derivative at (0, 0) using Z_0 only vs Z_0 + 2*Z_1
    def lnZ_full(x, y):
        u = x + y
        return math.log(2.0 * iv(1, u) / u) if abs(u) > 1e-12 else 0.0

    # Mixed partial d^2 ln Z / (dx dy) at x=y=0:
    d2_mixed = (lnZ_full(eps, eps) - lnZ_full(eps, -eps) - lnZ_full(-eps, eps) + lnZ_full(-eps, -eps)) / (4 * eps**2)
    d2_diag = (lnZ_full(2 * eps, 0) - 2 * lnZ_full(0, 0) + lnZ_full(-2 * eps, 0)) / (4 * eps**2)
    assert abs(d2_mixed - 0.25) < 1e-7
    assert abs(d2_diag - d2_mixed) < 1e-7  # chi_con = d2_diag - d2_mixed == 0!

    # Check nu = 0 alone has zero mixed derivative (Z_0 = 1 + (u1^2 + u2^2)/8 + O(u^4))
    z0_val = Z_nu_U2(0, eps, 1.3 * eps)
    z1_val = Z_nu_U2(1, eps, 1.3 * eps)
    assert abs((z0_val - 1.0) - (eps**2 + (1.3 * eps)**2) / 8.0) < 1e-13
    assert abs(z1_val - (eps * 1.3 * eps) / 8.0) < 1e-15

    print(f"  Leutwyler-Smilga SU(2): |sum_nu Z_nu - 2*I1(u1+u2)/(u1+u2)| = {abs(Z_sum - Z_su2):.2e} (PASS)")
    print(f"  Small-u limits: d2(ln Z)/du1du2|_0 = {d2_mixed:.6f} (exact 1/4), "
          f"chi_con_eps = {d2_diag - d2_mixed:.2e} (exact 0)")
    print(f"  Topology origin: Z_0 - 1 = (u1^2+u2^2)/8 (0 mixed term); "
          f"Z_+1 + Z_-1 = u1*u2/4 (100% of chi_dis(L, H->0)) (PASS)")
    print()


# =============================================================================
# CHECK 3: ROOTED STAGGERED sChPT TASTE WEIGHTS & LOW-T HISQ FIT (T=178.29 MeV)
# =============================================================================
def check_3_staggered_lowT():
    print("=" * 76)
    print("CHECK 3: ROOTED STAGGERED sChPT WEIGHTS & LOW-T HISQ DATA (T = 178.29 MeV)")
    print("=" * 76)

    # 3a. Exact 1-loop rooted sChPT bubble weights (Bernard-DeTar-Fu-Prelovsek 0707.2402, n_r = 1/4)
    n_r = 0.25
    W_con_per_taste = 2.0 * n_r**2          # 1/8
    W_dis_per_taste = 2.0 * n_r**2          # 1/8
    W_con_singlet_hairpin = -2.0            # -4 n_r * (1/(3 n_r)) * (3/2)
    W_dis_singlet_hairpin = +1.0            # +4 n_r^2 * (1/(3 n_r) * 3/2)^2
    W_con_cont = 16.0 * W_con_per_taste + W_con_singlet_hairpin
    W_dis_cont = 16.0 * W_dis_per_taste + W_dis_singlet_hairpin
    assert abs(W_con_cont - 0.0) < 1e-15
    assert abs(W_dis_cont - 3.0) < 1e-15
    assert abs(W_dis_per_taste - 0.125) < 1e-15
    assert abs(W_dis_cont / W_dis_per_taste - 24.0) < 1e-15
    print(f"  sChPT bubble weights (n_r=1/4): Continuum (W_con={W_con_cont:.0f}, W_dis={W_dis_cont:.0f}); "
          f"Finite-a taste xi_5 (W_con={W_con_per_taste:.3f}, W_dis={W_dis_per_taste:.3f})")
    print(f"  Suppression factor W_dis^cont / W_dis^stag = {W_dis_cont/W_dis_per_taste:.0f}x; "
          f"finite-a split chi_dis/chi_tot = {W_dis_per_taste/(W_dis_per_taste+W_con_per_taste):.2f}")

    # 3b. Direct test of 50%/50% split chi_dis / (dDelta_ls / dH) at Ns = 32
    print("\n  Direct check of finite-a 50%/50% split on Ns=32 HISQ data (H in [1/320, 1/160]):")
    for T_t in [178.29, 187.79, 192.75]:
        p160 = [p[1] for p in PBP_DATA["m160"][32] if abs(p[0] - T_t) < 0.05][0]
        p320 = [p[1] for p in PBP_DATA["m320"][32] if abs(p[0] - T_t) < 0.05][0]
        c160 = [p[1] for p in CHIDISC_DATA["m160"][32] if abs(p[0] - T_t) < 0.05][0]
        c320 = [p[1] for p in CHIDISC_DATA["m320"][32] if abs(p[0] - T_t) < 0.05][0]
        dDdH = (p160 - p320) / (1.0 / 160.0 - 1.0 / 320.0)
        c_mid = 0.5 * (c160 + c320)
        print(f"    T={T_t:6.2f} MeV: dDelta/dH={dDdH:5.1f}, mid chi_dis={c_mid:5.1f} -> ratio={c_mid/dDdH:.2f} (sChPT: 0.50)")

    # 3c. Parameter-free measurement of W_dis from finite-volume jumps at T = 178.29 MeV
    T = 178.29
    print(f"\n  Parameter-free W_dis from finite-volume zero-mode jump at T={T} MeV:")
    for Hn, H, N1, N2 in [("m160", 1/160, 16, 32), ("m320", 1/320, 24, 32), ("m27", 1/27, 16, 32), ("m160", 1/160, 24, 32)]:
        c1, e1 = [(p[1], p[2]) for p in CHIDISC_DATA[Hn][N1] if abs(p[0] - T) < 0.05][0]
        c2, e2 = [(p[1], p[2]) for p in CHIDISC_DATA[Hn][N2] if abs(p[0] - T) < 0.05][0]
        Vf1 = (N1 / 4.0) ** 3 * (F_K / T) ** 4
        Vf2 = (N2 / 4.0) ** 3 * (F_K / T) ** 4
        unit_jump = 0.5 * (1.0 / Vf1 - 1.0 / Vf2) / (H ** 2)
        W_eff = (c1 - c2) / unit_jump
        W_err = math.hypot(e1, e2) / unit_jump
        print(f"    {Hn:4s} Ns={N1}->{N2}: obs_diff={c1-c2:6.2f}+/-{math.hypot(e1,e2):4.2f} -> W_dis_eff = {W_eff:.4f} +/- {W_err:.4f}")

    # 3d. Simultaneous 14-point fit (Delta_ls + chi_dis) AND pure 1-loop 6-point p-regime fit at T=178.29 MeV
    # Exact Ewald-Schwinger evaluation of I3(m, L) and I1_fin(m, L) to ~1e-15 for ALL m*L in (0, inf)
    gl_x, gl_w = np.polynomial.legendre.leggauss(32)
    u_gl = 0.5 * (gl_x + 1.0)
    w_gl = 0.5 * gl_w
    lg_t, lg_w = np.polynomial.laguerre.laggauss(24)
    s0 = 1.0 / (4.0 * math.pi)
    n_th = np.arange(1, 6, dtype=float)

    def th3_m1_div_q(q):
        d = 2.0 * np.sum(q[:, None] ** (n_th[None, :] ** 2 - 1.0), axis=1)
        dq = d * q
        return d * (3.0 + 3.0 * dq + dq * dq)

    def I3_full(m, L):
        x = m * L
        x2 = x * x
        k0 = (1.0 + x2 * s0) / (x2 * x2) * math.exp(-x2 * s0)
        rate = 4.0 * math.pi**2 + x2
        s1 = s0 + lg_t / rate
        q1 = np.exp(-4.0 * math.pi**2 * s1)
        part1 = k0 + (math.exp(-rate * s0) / rate) * float(np.sum(lg_w * s1 * th3_m1_div_q(q1)))
        s2 = s0 * u_gl * u_gl
        q2 = np.exp(-1.0 / (4.0 * s2))
        th2 = 1.0 + 2.0 * np.sum(q2[:, None] ** (n_th[None, :] ** 2), axis=1)
        part2 = float(np.sum(w_gl * (2.0 * math.sqrt(s0) / ((4.0 * math.pi) ** 1.5)) * np.exp(-x2 * s2) * (th2**3)))
        return L * (part1 + part2)

    def I3_nz(m, L):
        return I3_full(m, L) - 1.0 / (L**3 * m**4)

    def I1_fin_nz(m, L):
        x = m * L
        x2 = x * x
        k0 = math.exp(-x2 * s0) / x2
        rate = 4.0 * math.pi**2 + x2
        s1 = s0 + lg_t / rate
        q1 = np.exp(-4.0 * math.pi**2 * s1)
        part1 = k0 + (math.exp(-rate * s0) / rate) * float(np.sum(lg_w * th3_m1_div_q(q1)))
        s2 = s0 * u_gl * u_gl
        q2 = np.exp(-1.0 / (4.0 * s2))
        th2 = 1.0 + 2.0 * np.sum(q2[:, None] ** (n_th[None, :] ** 2), axis=1)
        f2 = np.expm1(-x2 * s2) * (th2**3) + (th2**3 - 1.0)
        part2 = float(np.sum(w_gl * (2.0 / (math.sqrt(s0) * ((4.0 * math.pi) ** 1.5))) * (f2 / (u_gl * u_gl))))
        part2 -= 2.0 / (math.sqrt(s0) * ((4.0 * math.pi) ** 1.5))
        return (part1 + part2) / L - 1.0 / (L**3 * m**2)

    # Sanity check: Ewald-Schwinger agrees with direct Poisson sum to <1e-13
    ns_chk = np.array([
        math.sqrt(i*i + j*j + k*k)
        for i in range(-10, 11) for j in range(-10, 11) for k in range(-10, 11)
        if (i, j, k) != (0, 0, 0)
    ])
    ref_I3 = (1.0 / (8.0 * math.pi * 1.73)) * (1.0 + float(np.sum(np.exp(-1.73 * 2.41 * ns_chk))))
    ref_I1_nz = -1.73 / (4.0 * math.pi) + float(np.sum(np.exp(-1.73 * 2.41 * ns_chk) / (4.0 * math.pi * 2.41 * ns_chk))) - 1.0 / (2.41**3 * 1.73**2)
    assert abs(I3_full(1.73, 2.41) - ref_I3) / ref_I3 < 1e-13
    assert abs(I1_fin_nz(1.73, 2.41) - ref_I1_nz) / abs(ref_I1_nz) < 1e-13
    def R_O2(u): return iv(1, u) / iv(0, u)
    def dR_O2(u):
        r = R_O2(u)
        return 1.0 - r / u - r * r

    pts178 = []
    for Hn, H in [("m27", 1/27), ("m160", 1/160), ("m320", 1/320)]:
        for Ns in [32, 24, 16]:
            if Ns not in CHIDISC_DATA[Hn]: continue
            pp = [p for p in PBP_DATA[Hn][Ns] if abs(p[0] - T) < 0.05]
            pc = [p for p in CHIDISC_DATA[Hn][Ns] if abs(p[0] - T) < 0.05]
            if pp and pc:
                pts178.append((Hn, H, Ns, pp[0][1], pp[0][2], pc[0][1], pc[0][2]))

    def fit_simultaneous(Wt, Wd):
        def loss(params):
            D0, fpi, c_lin, bg = params
            if D0 < 0.5 or D0 > 40 or fpi < 5 or fpi > 500 or abs(bg) > 500 or abs(c_lin) > 500:
                return 1e12
            s = 0.0
            for Hn, H, Ns, dv, de, cv, ce in pts178:
                L = (Ns / 4.0) / T
                Vf4 = (Ns / 4.0) ** 3 * (F_K / T) ** 4
                mpi = math.sqrt(H * D0 * F_K**4) / fpi
                u_tot = Vf4 * H * D0
                if Wt == 3.0:
                    r = iv(2, u_tot) / iv(1, u_tot)
                    dR = 1.0 - 3.0 * r / u_tot - r * r
                    Dz, Cz = D0 * r, Vf4 * (D0**2) * dR
                else:
                    u_eff = u_tot / Wt
                    Dz = D0 * R_O2(u_eff)
                    Cz = (Wd / Wt) * (Vf4 * (D0**2) / Wt) * dR_O2(u_eff)
                Dnz = -D0 * (Wt / 2.0) * (T / fpi**2) * I1_fin_nz(mpi, L)
                Cnz = (T * (D0**2) * (F_K**4) / (2.0 * fpi**4)) * Wd * I3_nz(mpi, L)
                Dp = Dz + Dnz + c_lin * H
                Cp = Cz + Cnz + bg
                s += ((Dp - dv) / math.hypot(de, 0.02 * dv)) ** 2
                s += ((Cp - cv) / math.hypot(ce, 0.03 * cv)) ** 2
            return s
        res = minimize(loss, [12.5, 36.0, 25.0, 5.0], method="Nelder-Mead", options={"maxiter": 20000})
        return res

    print("\n  Simultaneous 14-point fit (Delta_ls + chi_dis) at T=178.29 MeV (10 dof):")
    chi2_map = {}
    for lbl, Wt, Wd in [
        ("Rooted sChPT (W_tot=1/4, W_dis=1/8)", 0.25, 0.125),
        ("Unrooted O(2)/2 (W_tot=1, W_dis=1/2)", 1.0, 0.5),
        ("Pure O(2) (W_tot=1, W_dis=1)", 1.0, 1.0),
        ("Continuum O(4) (W_tot=3, W_dis=3)", 3.0, 3.0),
    ]:
        res = fit_simultaneous(Wt, Wd)
        chi2_map[Wd] = res.fun
        print(f"    {lbl:38s}: D0={res.x[0]:5.2f}, f_pi_s={res.x[1]:6.2f} MeV, chi2={res.fun:8.1f}")
    assert chi2_map[0.125] < 100.0
    assert chi2_map[0.5] > 20.0 * chi2_map[0.125]
    assert chi2_map[3.0] > 50.0 * chi2_map[0.125]

    # Direct u_eff = 4 * u_tot check on m160 Ns=16 (T=178.29 and 183.00 MeV)
    print("\n  Direct u_eff = u_tot / W_tot = 4 * u_tot check on m160 Ns=16:")
    for T_u in (178.29, 183.00):
        d16 = [p[1] for p in PBP_DATA["m160"][16] if abs(p[0] - T_u) < 0.05][0]
        d32 = [p[1] for p in PBP_DATA["m160"][32] if abs(p[0] - T_u) < 0.05][0]
        r_obs = d16 / d32
        u_grid = np.linspace(0.05, 20.0, 20000)
        u_O2_val = float(u_grid[np.argmin(np.abs(iv(1, u_grid) / iv(0, u_grid) - r_obs))])
        Vf16 = (16.0 / 4.0) ** 3 * (F_K / T_u) ** 4
        u_naive = Vf16 * (1.0 / 160.0) * d32
        print(f"    T={T_u:6.2f} MeV: Delta(16)/Delta(32)={r_obs:.4f} -> u_O2={u_O2_val:.2f}, u_naive={u_naive:.3f}, ratio={u_O2_val/u_naive:.2f} (sChPT: 4.00)")

    # Pure 1-loop p-regime fit (6 points, excluding only m160 Ns=16 where u_tot=0.63; fixed D0=12.18)
    p_pts = [p for p in pts178 if not (p[0] == "m160" and p[2] == 16)]
    D0_fix = 12.18
    print("\n  Pure 1-loop p-regime chi_dis fit (6 pts, NO Bessel regulator, D0=12.18, 4 dof):")
    chi2_p = {}
    for lbl, Wd in [
        ("Rooted sChPT (W_dis=1/8)", 0.125),
        ("Unrooted O(2)/2 (W_dis=1/2)", 0.5),
        ("Pure O(2) (W_dis=1)", 1.0),
        ("Continuum O(4) (W_dis=3)", 3.0),
    ]:
        def loss_p(params):
            fpi, bg = params
            if fpi < 5 or fpi > 5000 or abs(bg) > 5000: return 1e12
            s = 0.0
            for Hn, H, Ns, dv, de, cv, ce in p_pts:
                L = (Ns / 4.0) / T
                mpi = math.sqrt(H * D0_fix * F_K**4) / fpi
                pref = T * (D0_fix**2) * (F_K**4) / (2.0 * fpi**4)
                pred = bg + pref * Wd * I3_full(mpi, L)
                s += ((pred - cv) / ce) ** 2
            return s
        res = minimize(loss_p, [34.0, 0.0], method="Nelder-Mead", options={"maxiter": 20000})
        chi2_p[Wd] = res.fun
        print(f"    {lbl:30s}: f_pi_s={res.x[0]:7.2f} MeV, bg={res.x[1]:+7.2f}, chi2_stat={res.fun:10.1f}")
    assert chi2_p[0.5] > 40.0 * chi2_p[0.125]
    assert chi2_p[3.0] > 5000.0 * chi2_p[0.125]

    # 3e. HISQ taste-splitting threshold Nt_star at T_RW = 200 MeV from HotQCD 1903.04801 M_RMS
    print("\n  HISQ taste-splitting threshold N_tau^* at T_RW ~ 200 MeV (from HotQCD 1903.04801):")
    Nt_anc = 12.0 * 155.0 / 200.0  # Nt=9.3 at T=200 MeV matches a at Nt=12, T=155 MeV
    sp12 = math.sqrt(200.0**2 - 135.0**2)  # 147.6 MeV
    for Hn, mpi in [("1/27", 135.0), ("1/160", 55.0), ("1/320", 40.0)]:
        nt_a1 = Nt_anc * (sp12 / mpi)
        nt_a15 = Nt_anc * (sp12 / mpi) ** (1.0 / 1.5)
        nt_a2 = Nt_anc * (sp12 / mpi) ** 0.5
        print(f"    H={Hn:5s} (m_pi={mpi:3.0f} MeV): N_tau^* = {nt_a2:4.1f} (a^2) / {nt_a15:4.1f} (a^1.5) / {nt_a1:4.1f} (a^1)")
    print()


# =============================================================================
# CHECK 4: PEAK REGION — T_RW(H), CLAUSIUS-CLAPEYRON, TSFU, AND BOTH PUZZLES
# =============================================================================
def check_4_peak_region():
    print("=" * 76)
    print("CHECK 4: PEAK REGION — T_RW(H), CLAUSIUS-CLAPEYRON, TSFU & BOTH PUZZLES")
    print("=" * 76)

    # 4a. Peak of 3D Ising chi_M scaling function f_{chi,L}(z_f) from Appendix B Table V
    def f_chi_L(z):
        cs = A_CHI_MINUS if z <= 0.0 else A_CHI_PLUS
        return sum(c * (z**n) for n, c in enumerate(cs))

    zs = np.linspace(-5.0, 5.0, 20001)
    z_pk_chiM = zs[np.argmax([f_chi_L(z) for z in zs])]
    nu_I_paper = 0.6304  # exact value used in arXiv:2205.12707 Appendix B
    zf_27 = TABLE_II["m27"]["zf0"] * (32 ** (1.0 / nu_I_paper)) * (TABLE_III["m27"]["T_peak"] - TABLE_II["m27"]["T_RW"]) / TABLE_II["m27"]["T_RW"]
    zf_160 = TABLE_II["m160"]["zf0"] * (32 ** (1.0 / nu_I_paper)) * (TABLE_III["m160"]["T_peak"] - TABLE_II["m160"]["T_RW"]) / TABLE_II["m160"]["T_RW"]
    zf_320 = TABLE_II["m320"]["zf0"] * (32 ** (1.0 / nu_I_paper)) * (TABLE_III["m320"]["T_peak"] - TABLE_II["m320"]["T_RW"]) / TABLE_II["m320"]["T_RW"]
    assert abs(zf_27 - zf_160) < 0.01
    print(f"  3D Ising f_{{chi,L}}(z_f) peak: z_f(chi_M) = {z_pk_chiM:.4f}")
    print(f"  Ns=32 chi_dis peaks in Table II+III: z_f(1/27) = {zf_27:.3f}, z_f(1/160) = {zf_160:.3f}, z_f(1/320) = {zf_320:+.3f}")

    # 4b. Power-law fits T_RW(H) = T_0 + a * H^p to Table II
    Hs = np.array([TABLE_II[k]["H"] for k in ("m27", "m160", "m320")])
    TRWs = np.array([TABLE_II[k]["T_RW"] for k in ("m27", "m160", "m320")])
    errs = np.array([TABLE_II[k]["T_RW_err"] for k in ("m27", "m160", "m320")])
    zf0s = np.array([TABLE_II[k]["zf0"] for k in ("m27", "m160", "m320")])

    print("\n  Fits T_RW(H) = T_0 + a * H^p to Table II (1 dof):")
    fit_results = {}
    for lbl, p in [
        ("O(4) 1/Delta = 0.539",           0.5388),
        ("BFP 1/Delta_bi = 0.567",         0.5666),
        ("O(2) 1/Delta_O2 = 0.600",        0.6000),
        ("Z(2) 1/Delta_Z2 = 0.639",        0.6390),
        ("DFP O(4)+Z(2) (1-a4)/D4 = 0.670", 0.6698),
        ("BFP O(2)+Z(2) phi/D = 0.708",    0.7083),
        ("MF tricritical 4/5 = 0.800",     0.8000),
        ("Linear H^1 (T_RW < T_chi)",      1.0000),
        ("Quadratic H^2 (T_RW > T_chi)",   2.0000),
    ]:
        X = np.vstack([np.ones(3), Hs**p]).T
        W_trw = np.diag(1.0 / errs**2)
        beta = np.linalg.solve(X.T @ W_trw @ X, X.T @ W_trw @ TRWs)
        chi2 = float(np.sum(((TRWs - X @ beta) / errs) ** 2))
        dTdH = beta[1] * p * Hs ** (p - 1.0)
        fit_results[p] = (beta[0], beta[1], chi2, dTdH)
        print(f"    {lbl:33s}: T0={beta[0]:7.3f}, a={beta[1]:7.2f}, chi2={chi2:6.2f} | dT/dH={np.round(dTdH, 1)}")
    assert fit_results[2.0][2] > 25.0   # T_RW > T_chi ruled out at >5 sigma
    assert fit_results[1.0][2] > 6.0    # T_RW < T_chi disfavored
    assert fit_results[0.6698][2] < 1.0 and fit_results[0.7083][2] < 1.0

    # 4c. Zero-parameter Clausius-Clapeyron ratio chi_dis^peak / max(-dDelta_ls/dT)
    print("\n  Clausius-Clapeyron check: chi_dis^peak / max(-dDelta_ls/dT) [MeV] vs dT_RW/dH:")
    for Hn in ("m27", "m160", "m320"):
        TRW = TABLE_II[Hn]["T_RW"]
        for Ns in (16, 24, 32):
            if Ns not in CHIDISC_DATA[Hn]: continue
            pc, pp = CHIDISC_DATA[Hn][Ns], PBP_DATA[Hn][Ns]
            cys = np.array([x[1] for x in pc])
            pTs = np.array([x[0] for x in pp]); pys = np.array([x[1] for x in pp]); pes = np.array([x[2] for x in pp])
            slopes = -(pys[1:] - pys[:-1]) / (pTs[1:] - pTs[:-1])
            sl_err = np.hypot(pes[1:], pes[:-1]) / (pTs[1:] - pTs[:-1])
            Tmids = 0.5 * (pTs[1:] + pTs[:-1])
            mask = np.abs(Tmids - TRW) < 4.5
            isl = np.where(mask)[0][np.argmax(slopes[mask])]
            rat_raw = float(np.max(cys) / slopes[isl])
            sl_low = -(pys[1] - pys[0]) / (pTs[1] - pTs[0])
            rat_sub = float((np.max(cys) - cys[0]) / (slopes[isl] - sl_low))
            print(f"    {Hn:4s} Ns={Ns:2d}: chi_pk={np.max(cys):6.1f}, -dD/dT={slopes[isl]:5.3f}+/-{sl_err[isl]:.3f} -> raw={rat_raw:5.1f}, bg-sub={rat_sub:5.1f} MeV")

    # 4d. Zero-free-parameter Two-Scale-Factor Universality (TSFU) from Hasenbusch-Pinn (9706003) + Engels-Fromme-Seniuch (0209492)
    nu_I = 0.629971
    alpha_over_nu_I = (2.0 - 3.0 * nu_I) / nu_I  # 0.174749
    beta_c_I = 0.2216544
    const_C_HP = 14.58       # Hasenbusch & Pinn Table 2 (L>=20)
    xi_plus_I = 0.501        # 3D cubic Ising (Caselle-Hasenbusch / HP Table 5: 0.499-0.501)
    xi_plus_phi4 = 0.415     # Engels-Fromme-Seniuch 0209492 line 1215
    t0_phi4 = 0.8044 / 2.665980  # 0.301728 (0209492 line 659)

    Q_C_univ = (xi_plus_I ** (2.0 / nu_I_paper)) * 3.0 * (beta_c_I ** 2) * const_C_HP
    neg_Phi_dd_0 = (t0_phi4 ** 2) * ((xi_plus_I / xi_plus_phi4) ** (2.0 / nu_I_paper)) * 3.0 * (beta_c_I ** 2) * const_C_HP
    print(f"\n  Zero-parameter 3D Ising TSFU amplitude: Q_C^univ = {Q_C_univ:.4f}, -Phi_I''(0) = {neg_Phi_dd_0:.4f}")

    # Observed interpolated jumps chi_dis(T_RW, Ns=32) - chi_dis(T_RW, Ns=24)
    obs_jumps = []
    for Hn in ("m27", "m160", "m320"):
        TRW = TABLE_II[Hn]["T_RW"]
        v24 = float(np.interp(TRW, [x[0] for x in CHIDISC_DATA[Hn][24]], [x[1] for x in CHIDISC_DATA[Hn][24]]))
        v32 = float(np.interp(TRW, [x[0] for x in CHIDISC_DATA[Hn][32]], [x[1] for x in CHIDISC_DATA[Hn][32]]))
        obs_jumps.append(v32 - v24)
    dL_24_32 = 32.0 ** alpha_over_nu_I - 24.0 ** alpha_over_nu_I
    print(f"  Observed jump at T_RW (Ns=24->32): {np.round(obs_jumps, 1)}")
    for lbl, p in [("O(2) 0.600", 0.6000), ("DFP 0.670", 0.6698), ("BFP 0.708", 0.7083)]:
        dTdH = fit_results[p][3]
        A_TRW = (N_TAU ** 3) * ((TRWs / F_K) ** 4) * ((zf0s * dTdH / TRWs) ** 2) * neg_Phi_dd_0
        pred_jumps = A_TRW * dL_24_32
        c12 = math.log(A_TRW[1] / A_TRW[0]) / math.log(160.0 / 27.0)
        c23 = math.log(A_TRW[2] / A_TRW[1]) / math.log(320.0 / 160.0)
        print(f"    {lbl:10s}: A_RW(T_RW)={np.round(A_TRW, 1)} -> TSFU jump={np.round(pred_jumps, 1)} | c_RW = ({c12:.3f}, {c23:.3f})")

    # 4e. Resolution of Puzzle #1: Negative-offset 3D Ising specific-heat fit at H=1/27
    p16, e16 = 90.542, 1.155
    p24, e24 = 143.706, 2.960
    p32, e32 = 178.508, 6.619
    X_bg = np.array([[1.0, 16.0 ** alpha_over_nu_I], [1.0, 24.0 ** alpha_over_nu_I], [1.0, 32.0 ** alpha_over_nu_I]])
    y_bg = np.array([p16, p24, p32])
    W_bg = np.diag([1.0 / e16**2, 1.0 / e24**2, 1.0 / e32**2])
    C_bg, A_pk = np.linalg.solve(X_bg.T @ W_bg @ X_bg, X_bg.T @ W_bg @ y_bg)
    pred_bg = X_bg @ np.array([C_bg, A_pk])
    chi2_bg = float(np.sum(((y_bg - pred_bg) / np.array([e16, e24, e32])) ** 2))
    L0 = (-C_bg / A_pk) ** (1.0 / alpha_over_nu_I)
    assert C_bg < -500.0 and chi2_bg < 1.0
    print(f"\n  Puzzle #1 (H=1/27 peaks): C_bg + A*Ns^(alpha/nu) fit -> C_bg={C_bg:.2f}, A={A_pk:.2f}, "
          f"C_bg/A={C_bg/A_pk:.3f}, L0={L0:.2f} a ({L0/4:.2f}/T), chi2(1 dof)={chi2_bg:.3f}")
    print(f"    Observed peaks: {np.round(y_bg, 2)}, Predicted: {np.round(pred_bg, 2)}")
    print("    Effective volume exponent gamma_eff(Ns) = d ln(chi_peak) / d ln(Ns):")
    for Ns in (16, 24, 32, 64, 256, 1024, 16384):
        val = C_bg + A_pk * (Ns ** alpha_over_nu_I)
        geff = alpha_over_nu_I * A_pk * (Ns ** alpha_over_nu_I) / val
        print(f"      Ns={Ns:5d} (LT={Ns/4:6.1f}): chi_peak={val:7.1f}, gamma_eff={geff:.3f} ({geff/alpha_over_nu_I:.2f}x alpha/nu)")

    # 4f. Resolution of Puzzle #2: Observed Ns=32 mass exponents vs c_RW
    c_obs_12 = math.log(355.620 / 178.508) / math.log(160.0 / 27.0)
    c_obs_23 = math.log(454.753 / 355.620) / math.log(320.0 / 160.0)
    print(f"\n  Puzzle #2 (Ns=32 peak mass exponent): obs data pts c = ({c_obs_12:.3f}, {c_obs_23:.3f}); "
          f"paper spline c = (0.40, 0.22)")
    print(f"    Pure Table-II RW prediction (BFP p=0.708): c_RW = 0.428 (already < 1/2 before FV rounding!)")
    print()


def main():
    check_1_rg_and_rays()
    check_2_poisson_and_leutwyler_smilga()
    check_3_staggered_lowT()
    check_4_peak_region()
    print("ALL CHECKS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
