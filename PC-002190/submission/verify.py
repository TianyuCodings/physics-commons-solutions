#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-002190 (revised):
"Polar motion driven by equatorial torques from outer-core waves"

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no warnings).
Reproduces every theorem, numerical benchmark, scaling validation, converged
|m|=1 MHD eigenmode calculation, common-amplitude comparison against Seuren et al.
(2025/2026), and quantitative polar-motion detectability bound in SOLUTION.md.

Modules verified:
  1. Exact reflection-symmetry selection rule & 2D surface-quadrature torque audit
     (proving Gamma_nu,perp === Gamma_eta,perp === 0 for ES |m|=1 modes under pure
     Luo_S2 or Luo_S1, and auditing Seuren et al. 2025/2026 Kore utils.py indexing).
  2. Independent BC-recombined Galerkin 2D spherical spectral MHD eigensolver
     (verified against Greenspan spin-over benchmark, exact angular momentum
     conservation resid_L < 1e-8 across all 5 MHD configurations, and reproduction
     of Seuren et al.'s ~10^15 N m misindexed proxy on genuine underdamped QG-MC
     and QG-I modes at Seuren et al.'s Le = 10^-3).
  3. Cross-validation of coupled Ekman-Hartmann + thin-wall CMB boundary-layer
     torque theory against the full no-slip 2D MHD solver (<1% on mixed-parity QG-I,
     3-7% on spin-over FCN), plus exact dimensionless conductance-diffusivity scaling
     C_EM = mu_0*G*v_A = c1 / (Em/Le) against Seuren et al. Table 1 (Em/Le = 10^-4).
  4. Coupled 2-layer elastic-mantle + fluid-core SOS / MHB2000 transfer function
     for terrestrial polar motion & celestial pole offsets (verified against CW/FCN
     poles, Dumberry & Bloxham 2002 Markowitz benchmark, Gross 2000/2015 CW scale,
     exact two-Lorentzian finite-Q convolution, and Rekier et al. 2025 FCN power).
  5. Earth-core 5-band detectability synthesis using COMPUTED eigenmodes throughout
     (NO prescribed toroidal flows):
       - 5a. Analytic Wick-theorem ensemble-RMS vs 200-run Monte Carlo cross-check
             evaluated directly on a computed QG-MC eigenmode.
       - 5b. Inviscid prograde columnar QG-I (Rossby) eigenmode ladder (l_cut = 2..30,
             T = 5.65-494.31 d, including Chandler-resonant l_cut = 28 at 433.48 d).
       - 5c. Computed, two-resolution-converged |m|=1 retrograde MHD eigenmodes at
             Earth's Le = 1.406e-4, Lu = 10^5 (Em = 1.406e-9):
               (i)  Pure-ES columnar QG-MC modes in Seuren's Luo_S2 (72x44 vs 88x50),
               (ii) Natively mixed-parity columnar QG-MC modes in 0.8 Luo_S1 + 0.6 Luo_S2
                    (symm=0, 40x32 vs 48x36),
               (iii) 3D non-columnar EA slow MC modes in Luo_S1 (52x40 vs 64x48)
                     and Luo_S2 (44x34 vs 56x42),
             evaluated under BOTH kinematic normalization (u_surf = 0.22 mm/s) AND
             Seuren et al.'s common magnetic normalization (b_{r,rms}^{CMB} = 60 nT,
             using both eigenmode b_r and IGRF-14 frozen-flux b_r), plus centennial
             1,000 nT normalization for slow MC modes, finite-Q Lorentzian PM,
             Ek = 10^-15 viscous torque, and toroidal magnetic skin-layer EMF check.
       - 5d. Converged retrograde near-diurnal 3D EA inertial modes around FCN.
       - 5e. Thick-mantle finite skin-depth attenuation & CMB topography raw scale.
"""
import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
from math import factorial
import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.special import lpmv

# =============================================================================
# Physical & Geodetic Constants (anchored to Seuren et al. 2025/2026 Table 1,
# Rekier et al. 2025 arXiv:2507.01671, MHB2000, Gross 2015, Gillet et al. 2022)
# =============================================================================
R_CORE = 3.48e6                                # m
RHO_CORE = 1.0e4                               # kg m^-3
OMEGA_E = 7.292115e-5                          # rad s^-1
MU0 = 4.0e-7 * np.pi                           # H m^-1
NU_CORE = 1.0e-6                               # m^2 s^-1 (Ek = 1.13e-15)
ETA_CORE = 1.24                                # m^2 s^-1 (sigma_f = 6.42e5 S/m, Em = 1.40e-9)
SIGMA_F = 1.0 / (MU0 * ETA_CORE)               # 6.418e5 S m^-1
B0_REF = 4.0e-3                                # T (4 mT)
V_ALFVEN = B0_REF / np.sqrt(RHO_CORE * MU0)    # 0.035682 m s^-1
TAU_ALFVEN = R_CORE / V_ALFVEN                 # 9.7527e7 s = 3.090 yr
LE_EARTH = V_ALFVEN / (OMEGA_E * R_CORE)       # 1.4061e-4
LU_EARTH = 1.0e5                               # R*v_A/eta = 1.001e5 (Em/Le = 1.0e-5)
EM_EARTH = LE_EARTH / LU_EARTH                 # 1.4061e-9
TORQUE_UNIT = (B0_REF**2 * R_CORE**3) / MU0    # 5.3666e20 N m
BR_SEUREN_DIMLESS = 60.0e-9 / B0_REF           # 1.5e-5 (60 nT / 4 mT)
U_GILLET_MS = 0.22e-3                          # 0.22 mm/s (~7 km/yr upper-bound ref; ~2.3x Gillet et al. 2022 ~3 km/yr QG-MC wave amp)
U_GILLET_DIMLESS = U_GILLET_MS / V_ALFVEN

SID_DAY_S = 2.0 * np.pi / OMEGA_E              # 86164.0905 s
SOL_DAY_S = 86400.0                            # s
YEAR_S = 365.25 * SOL_DAY_S                    # 3.15576e7 s
RAD_TO_MAS = (180.0 / np.pi) * 3600.0 * 1000.0
RAD_TO_UAS = RAD_TO_MAS * 1000.0

A_M = 7.0996e37                                # kg m^2 (Rekier et al. 2025)
A_F = 9.0583e36                                # kg m^2 (Rekier et al. 2025)
E_WHOLE = 3.2845479e-3                         # MHB2000
E_FLUID = 2.668e-3                             # MHB2000 non-hydrostatic
GAMMA_COMP = 1.965e-3                          # MHB2000
BETA_COMP = 6.16e-4                            # MHB2000
T_CW_SOL_D = 433.0                             # Gross 2015
S_CW_REAL = 1.0 / (T_CW_SOL_D * SOL_DAY_S / SID_DAY_S)
T_FCN_CRF_SID_D = -430.21                      # MHB2000 / Rekier et al. 2025
S_FCN_REAL = -1.0 + 1.0 / T_FCN_CRF_SID_D
Q_FCN_TRF = 20000.0                            # Rekier et al. 2025
IM_K_CMB_OBS = -1.87e-5                        # Rekier et al. 2025

# IGRF-14 CMB radial magnetic field RMS values (Rekier et al. 2025, arXiv:2507.01671)
BR_DIP_IGRF14 = 0.261e-3                       # T (dipole rms at CMB)
BR_ND_IGRF14 = 0.334e-3                        # T (non-dipole l=2..13 rms at CMB)
BR_ND_WHITE30 = 0.520e-3                       # T (white spectrum extrapolated to l=30)
BR_ND_WHITE50 = 0.680e-3                       # T (white spectrum extrapolated to l=50)


# =============================================================================
# Core Spectral Primitives: Parity-Folded Chebyshev & Kore Semi-Norm Harmonics
# =============================================================================
def cheb_lobatto_full(M):
    j = np.arange(M)
    x = np.cos(np.pi * j / (M - 1))
    c = np.ones(M)
    c[0] = 2.0
    c[-1] = 2.0
    c = c * ((-1.0) ** j)
    X = np.tile(x, (M, 1))
    dX = X.T - X
    D = np.outer(c, 1.0 / c) / (dX + np.eye(M))
    D = D - np.diag(np.sum(D, axis=1))
    return x, D


def folded_cheb_ops(N1):
    M = 2 * N1
    x, D = cheb_lobatto_full(M)
    r = x[:N1].copy()
    D2 = D @ D
    ops = {}
    for p in (+1, -1):
        def fold(A):
            return A[:N1, :N1] + p * A[:N1, M - 1 : N1 - 1 : -1]
        ops[p] = {'D1': fold(D), 'D2': fold(D2)}
    n = M - 1
    theta = np.pi * np.arange(M) / n
    w_full = np.zeros(M)
    ii = np.arange(1, M - 1)
    v = np.ones(M - 2)
    w_full[0] = 1.0 / (n**2)
    w_full[-1] = w_full[0]
    for k in range(1, (n - 1) // 2 + 1):
        v -= 2.0 * np.cos(2 * k * theta[ii]) / (4 * k**2 - 1)
    w_full[ii] = 2.0 * v / n
    return r, ops, w_full[:N1].copy()


def bg_profile_luo_s2(r):
    """Seuren et al. (2025/2026) eq. (14) quadrupolar background field (n=2), unit int |B0|^2 dV."""
    cnorm = (1.0 / 32.0) * np.sqrt(15.0 / (182.0 * np.pi))
    h0 = cnorm * r**2 * (157.0 - 296.0 * r**2 + 143.0 * r**4)
    h1 = cnorm * 2.0 * r * (157.0 - 592.0 * r**2 + 429.0 * r**4)
    h2 = cnorm * 2.0 * (157.0 - 1776.0 * r**2 + 2145.0 * r**4)
    return h0, h1, h2


def bg_profile_luo_s1(r):
    """Luo & Jackson (2022) dipolar background field (n=1), unit int |B0|^2 dV."""
    cnorm = np.sqrt(21.0 / (736.0 * np.pi))
    h0 = cnorm * r * (5.0 - 3.0 * r**2)
    h1 = cnorm * (5.0 - 9.0 * r**2)
    h2 = cnorm * (-18.0 * r)
    return h0, h1, h2


def kore_Y_dY(l, m, cost):
    """Kore semi-normalized Y_l^m(theta) (int |Y|^2 dOmega = 4pi/(2l+1)) and dY/dtheta."""
    sint = np.sqrt(1.0 - cost**2)
    c = np.sqrt(factorial(l - m) / factorial(l + m))
    Plm = lpmv(m, l, cost)
    Plm1 = lpmv(m, l - 1, cost) if l - 1 >= m else np.zeros_like(cost)
    Y = c * Plm
    dY = c * (l * cost * Plm - (l + m) * Plm1) / sint
    return Y, dY


# =============================================================================
# MODULE 1: Exact Symmetry Theorem & 2D Surface-Quadrature Torque Audit
# =============================================================================
def verify_module1_symmetry_and_audit():
    print("=" * 96)
    print("MODULE 1: EXACT REFLECTION-SYMMETRY THEOREM & 2D SURFACE-QUADRATURE TORQUE AUDIT")
    print("=" * 96)

    # 1a. Verify exact Luo_S2 & Luo_S1 volume normalization & CMB radial field ratio
    r, _, w_r = folded_cheb_ops(32)
    for name, n_bg, prof in [('Luo_S2 (quadrupole)', 2, bg_profile_luo_s2),
                             ('Luo_S1 (dipole)',     1, bg_profile_luo_s1)]:
        h0, h1, _ = prof(r)
        L = n_bg * (n_bg + 1)
        Q = L * h0 / r
        S = h1 + h0 / r
        vol_int = (4.0 * np.pi / (2 * n_bg + 1)) * np.sum(w_r * r**2 * (Q**2 + L * S**2))
        B_rms_vol = np.sqrt(vol_int / (4.0 * np.pi / 3.0))
        Br_rms_cmb = abs(L * h0[0]) / np.sqrt(2 * n_bg + 1)
        ratio = Br_rms_cmb / B_rms_vol
        assert abs(vol_int - 1.0) < 1e-12, f"{name} norm failed: {vol_int}"
        assert abs(h1[0] + (n_bg + 1) * h0[0]) < 1e-12, f"{name} insulating BC failed"
        print(f"  {name:20s}: int|B0|^2 dV = {vol_int:.12f}, w_{n_bg}(1) = {h0[0]:.8f}, "
              f"w'_{n_bg}(1)/w_{n_bg}(1) = {h1[0]/h0[0]:.6f}, Br_rms^CMB/B_rms^vol = {ratio:.6f}")

    # 1b. Direct 2D surface quadrature for equatorial torques (m=1) of ES vs EA modes
    nt = 64
    cost, wt = np.polynomial.legendre.leggauss(nt)
    sint = np.sqrt(1.0 - cost**2)

    def quad_viscous_m1(l):
        """Equatorial viscous torque G_- = int (rhat x d(u_h)/dr)_- dOmega for V_{l,1}'(1) = 1."""
        Y, dY = kore_Y_dY(l, 1, cost)
        du_th = 1j * Y / sint
        du_ph = -dY
        return 2.0 * np.pi * np.sum(wt * (-1j * du_th - cost * du_ph))

    def quad_em_m1(n_bg, kind, l, val=1.0, dval=0.0):
        """Equatorial Maxwell torque G_- = int (rhat x (B0_r b_h + b_r B0_h))_- dOmega for unit w_n(1)=1, w'_n(1)=-(n+1)."""
        w_n = 1.0
        dw_n = -(n_bg + 1.0)
        Yn, dYn = kore_Y_dY(n_bg, 0, cost)
        B0_r = n_bg * (n_bg + 1) * w_n * Yn
        B0_th = (dw_n + w_n) * dYn
        Y, dY = kore_Y_dY(l, 1, cost)
        L = l * (l + 1)
        if kind == 'F':
            b_r = L * val * Y
            S = dval + val
            b_th = S * dY
            b_ph = S * (1j * Y / sint)
        else:
            b_r = np.zeros_like(cost)
            b_th = val * (1j * Y / sint)
            b_ph = -val * dY
        tau_th = B0_r * b_th + b_r * B0_th
        tau_ph = B0_r * b_ph
        return 2.0 * np.pi * np.sum(wt * (-1j * tau_th - cost * tau_ph))

    es_visc_max = max(abs(quad_viscous_m1(l)) for l in [2, 4, 6])
    es_quad_max = max(
        max(abs(quad_em_m1(2, 'F', l, 1.0, 0.0)) for l in [1, 3, 5]),
        max(abs(quad_em_m1(2, 'F', l, 0.0, 1.0)) for l in [1, 3, 5]),
        max(abs(quad_em_m1(2, 'G', l, 1.0, 0.0)) for l in [2, 4, 6]),
    )
    es_dip_max = max(
        max(abs(quad_em_m1(1, 'F', l, 1.0, 0.0)) for l in [2, 4, 6]),
        max(abs(quad_em_m1(1, 'F', l, 0.0, 1.0)) for l in [2, 4, 6]),
        max(abs(quad_em_m1(1, 'G', l, 1.0, 0.0)) for l in [1, 3, 5]),
    )
    assert es_visc_max < 1e-14 and es_quad_max < 1e-14 and es_dip_max < 1e-14

    c_V1 = quad_viscous_m1(1)
    c_G1_q = quad_em_m1(2, 'G', 1, 1.0, 0.0)
    c_G3_q = quad_em_m1(2, 'G', 3, 1.0, 0.0)
    c_F2_q = quad_em_m1(2, 'F', 2, 1.0, 0.0)
    c_dF2_q = quad_em_m1(2, 'F', 2, 0.0, 1.0)
    c_G2_d = quad_em_m1(1, 'G', 2, 1.0, 0.0)
    c_F1_d = quad_em_m1(1, 'F', 1, 1.0, 0.0)
    c_dF1_d = quad_em_m1(1, 'F', 1, 0.0, 1.0)

    assert abs(c_V1 - (-8.0 * np.sqrt(2.0) * np.pi / 3.0)) < 1e-12
    assert abs(c_G1_q - (-8.0 * np.sqrt(2.0) * np.pi / 5.0)) < 1e-12
    assert abs(c_G3_q - (-96.0 * np.sqrt(12.0) * np.pi / 35.0)) < 1e-12
    assert abs(c_F2_q - (72j * np.sqrt(6.0) * np.pi / 5.0)) < 1e-12
    assert abs(c_dF2_q - (24j * np.sqrt(6.0) * np.pi / 5.0)) < 1e-12
    assert abs(c_G2_d - (-8.0 * np.sqrt(6.0) * np.pi / 5.0)) < 1e-12
    assert abs(c_F1_d - (16j * np.sqrt(2.0) * np.pi / 3.0)) < 1e-12
    assert abs(c_dF1_d - (8j * np.sqrt(2.0) * np.pi / 3.0)) < 1e-12

    assert abs(c_F2_q - 3.0 * c_dF2_q) < 1e-12
    assert abs(c_F1_d - 2.0 * c_dF1_d) < 1e-12

    ellip_es_max = max(abs(2.0 * np.pi * np.sum(wt * (3.0 * sint * cost) * kore_Y_dY(l, 1, cost)[0])) for l in [1, 3, 5])
    ellip_ea_l2 = abs(2.0 * np.pi * np.sum(wt * (3.0 * sint * cost) * kore_Y_dY(2, 1, cost)[0]))
    assert ellip_es_max < 1e-14 and ellip_ea_l2 > 1.0

    print(f"  ES (|m|=1) max equatorial torque (visc / quad EM / dip EM): {es_visc_max:.1e} / {es_quad_max:.1e} / {es_dip_max:.1e}  [EXACT ZERO]")
    print(f"  ES (|m|=1) hydrostatic P_2 ellipticity pressure torque    : {ellip_es_max:.1e}  (vs EA l=2: {ellip_ea_l2:.4f})")
    print(f"  EA exact coeffs verified to <1e-12: V1={c_V1.real:.6f}, G1(q)={c_G1_q.real:.6f}, G3(q)={c_G3_q.real:.6f}, G2(d)={c_G2_d.real:.6f}")
    print("  [PASS] Module 1 all assertions passed!\n")


# =============================================================================
# MODULE 2: Independent BC-Recombined Galerkin 2D Spherical MHD Eigensolver
# =============================================================================
def build_mhd_matrices(
    m=1, lmax=24, N1=28, symm=1,
    Ek=1e-5, Em=1e-4, Le=1e-2,
    c_cmb=5e-5, c1_cmb=5e-5,
    amp_dip=0.0, amp_quad=1.0,
    bco=1, mantle='TWA',
):
    r, ops, w_r = folded_cheb_ops(N1)
    inv_r = 1.0 / r
    inv_r2 = 1.0 / (r**2)
    invR = np.diag(inv_r)
    invR2 = np.diag(inv_r2)

    all_l = list(range(max(m, 1), lmax + 1))
    if symm == 0:
        lp_u = lt_u = lp_b = lt_b = list(all_l)
    else:
        if symm == 1:
            lp_u = [l for l in all_l if (l - m) % 2 == 0]
            lt_u = [l for l in all_l if (l - m) % 2 == 1]
        else:
            lp_u = [l for l in all_l if (l - m) % 2 == 1]
            lt_u = [l for l in all_l if (l - m) % 2 == 0]
        bsymm = symm * (+1 if amp_quad != 0.0 else -1)
        if bsymm == 1:
            lp_b = [l for l in all_l if (l - m) % 2 == 0]
            lt_b = [l for l in all_l if (l - m) % 2 == 1]
        else:
            lp_b = [l for l in all_l if (l - m) % 2 == 1]
            lt_b = [l for l in all_l if (l - m) % 2 == 0]

    idx_U = {l: i for i, l in enumerate(lp_u)}
    idx_V = {l: i for i, l in enumerate(lt_u)}
    idx_F = {l: i for i, l in enumerate(lp_b)}
    idx_G = {l: i for i, l in enumerate(lt_b)}
    nU, nV, nF, nG = len(lp_u), len(lt_u), len(lp_b), len(lt_b)
    off_U, off_V, off_F, off_G = 0, nU * N1, (nU + nV) * N1, (nU + nV + nF) * N1
    ndof = (nU + nV + nF + nG) * N1

    def D_lap(l):
        p = +1 if (l % 2 == 0) else -1
        return ops[p]['D2'] + (2.0 * inv_r[:, None]) * ops[p]['D1'] - np.diag(l * (l + 1) * inv_r2)

    def get_QST(l):
        p = +1 if (l % 2 == 0) else -1
        D1, D2 = ops[p]['D1'], ops[p]['D2']
        L = l * (l + 1)
        return (
            np.diag(L * inv_r),
            (L * inv_r[:, None]) * D1 - np.diag(L * inv_r2),
            D1 + invR,
            D2 + (inv_r[:, None]) * D1 - invR2,
            np.eye(N1),
            D1,
        )

    def P_proj_op(l, Q_op, S_op):
        p_vec = -1 if (l % 2 == 0) else +1
        return (inv_r[:, None]) * Q_op - (ops[p_vec]['D1'] @ S_op) - (inv_r[:, None]) * S_op

    A_blocks, B_blocks = {}, {}

    def add_blk(store, ro, co, mat):
        k = (ro, co)
        store[k] = store[k] + mat if k in store else mat.copy()

    for l in lp_u:
        ro = off_U + idx_U[l] * N1
        Dl = D_lap(l)
        add_blk(B_blocks, ro, ro, -Dl)
        if Ek != 0.0:
            add_blk(A_blocks, ro, ro, -(Ek / Le) * (Dl @ Dl))
    for l in lt_u:
        ro = off_V + idx_V[l] * N1
        add_blk(B_blocks, ro, ro, np.eye(N1))
        if Ek != 0.0:
            add_blk(A_blocks, ro, ro, (Ek / Le) * D_lap(l))
    for l in lp_b:
        ro = off_F + idx_F[l] * N1
        add_blk(B_blocks, ro, ro, np.eye(N1))
        if Em != 0.0:
            add_blk(A_blocks, ro, ro, (Em / Le) * D_lap(l))
    for l in lt_b:
        ro = off_G + idx_G[l] * N1
        add_blk(B_blocks, ro, ro, np.eye(N1))
        if Em != 0.0:
            add_blk(A_blocks, ro, ro, (Em / Le) * D_lap(l))

    # Coriolis
    for l in lt_u:
        ro = off_V + idx_V[l] * N1
        L = l * (l + 1)
        add_blk(A_blocks, ro, ro, (2j * m / (Le * L)) * np.eye(N1))
        if (l - 1) in idx_U:
            co = off_U + idx_U[l - 1] * N1
            p_s = +1 if ((l - 1) % 2 == 0) else -1
            c_m = np.sqrt(l**2 - m**2) / (2 * l - 1)
            add_blk(A_blocks, ro, co, (2.0 / Le) * ((l - 1) / l) * c_m * (ops[p_s]['D1'] - np.diag((l - 1) * inv_r)))
        if (l + 1) in idx_U:
            co = off_U + idx_U[l + 1] * N1
            p_s = +1 if ((l + 1) % 2 == 0) else -1
            c_p = np.sqrt((l + 1)**2 - m**2) / (2 * l + 3)
            add_blk(A_blocks, ro, co, (2.0 / Le) * ((l + 2) / (l + 1)) * c_p * (ops[p_s]['D1'] + np.diag((l + 2) * inv_r)))

    for l in lp_u:
        ro = off_U + idx_U[l] * N1
        L = l * (l + 1)
        add_blk(A_blocks, ro, ro, -(2j * m / (Le * L)) * D_lap(l))
        if (l - 1) in idx_V:
            co = off_V + idx_V[l - 1] * N1
            p_s = +1 if ((l - 1) % 2 == 0) else -1
            c_m = np.sqrt(l**2 - m**2) / (2 * l - 1)
            add_blk(A_blocks, ro, co, (2.0 / Le) * ((l - 1) / l) * c_m * (ops[p_s]['D1'] - np.diag((l - 1) * inv_r)))
        if (l + 1) in idx_V:
            co = off_V + idx_V[l + 1] * N1
            p_s = +1 if ((l + 1) % 2 == 0) else -1
            c_p = np.sqrt((l + 1)**2 - m**2) / (2 * l + 3)
            add_blk(A_blocks, ro, co, (2.0 / Le) * ((l + 2) / (l + 1)) * c_p * (ops[p_s]['D1'] + np.diag((l + 2) * inv_r)))

    # Lorentz & Induction (exact Kore semi-norm operators)
    QST = {l: get_QST(l) for l in all_l}

    if amp_dip != 0.0:
        h0, h1, h2 = bg_profile_luo_s1(r)
        for l in lp_u:
            ro = off_U + idx_U[l] * N1
            if (l - 1) in idx_F:
                co = off_F + idx_F[l - 1] * N1
                Q0, _, S0, S1, _, _ = QST[l - 1]
                C_r = (-1 + l) * np.sqrt(l**2 - m**2) / (-1 + 2 * l)
                Q_op = C_r * (-h0[:, None] * (invR2 @ Q0 + invR2 @ S0 - invR @ S1) + h2[:, None] * S0 + h1[:, None] * (-invR @ Q0 + 3.0 * invR @ S0 + S1))
                C_c = np.sqrt(l**2 - m**2) / (l * (-1 + 2 * l))
                S_op = C_c * ((-2.0 * h0 * l * inv_r2 + 2.0 * h1 * inv_r + h2)[:, None] * Q0 + (2.0 * h0 * (-1 + l))[:, None] * (invR2 @ S0 + invR @ S1))
                add_blk(A_blocks, ro, co, amp_dip * P_proj_op(l, Q_op, S_op))
            if l in idx_G:
                co = off_G + idx_G[l] * N1
                _, _, _, _, T0, T1 = QST[l]
                Q_op = 1j * m * (h0[:, None] * (-invR2 @ T0 + invR @ T1) + (3.0 * h1 * inv_r + h2)[:, None] * T0 + h1[:, None] * T1)
                S_op = (1j * m / (l * (1 + l))) * ((h0 * (2 + l + l**2) * inv_r2 + h1 * l * (1 + l) * inv_r)[:, None] * T0 + (2.0 * h0 * inv_r)[:, None] * T1)
                add_blk(A_blocks, ro, co, amp_dip * P_proj_op(l, Q_op, S_op))
            if (l + 1) in idx_F:
                co = off_F + idx_F[l + 1] * N1
                Q0, _, S0, S1, _, _ = QST[l + 1]
                C_r = (2 + l) * np.sqrt((1 + l - m) * (1 + l + m)) / (3 + 2 * l)
                Q_op = C_r * (h0[:, None] * (invR2 @ Q0 + invR2 @ S0 - invR @ S1) - h2[:, None] * S0 - h1[:, None] * (-invR @ Q0 + 3.0 * invR @ S0 + S1))
                C_c = np.sqrt((1 + l - m) * (1 + l + m)) / ((1 + l) * (3 + 2 * l))
                S_op = C_c * ((-2.0 * h0 * (1 + l) * inv_r2 - 2.0 * h1 * inv_r - h2)[:, None] * Q0 + (2.0 * h0 * (2 + l))[:, None] * (invR2 @ S0 + invR @ S1))
                add_blk(A_blocks, ro, co, amp_dip * P_proj_op(l, Q_op, S_op))
        for l in lt_u:
            ro = off_V + idx_V[l] * N1
            if (l - 1) in idx_G:
                co = off_G + idx_G[l - 1] * N1
                _, _, _, _, T0, T1 = QST[l - 1]
                C_t = -(-1 + l) * np.sqrt(l**2 - m**2) / (l * (-1 + 2 * l))
                add_blk(A_blocks, ro, co, amp_dip * C_t * ((h0 * (-2 + l) * inv_r2 + h1 * l * inv_r)[:, None] * T0 - (2.0 * h0 * inv_r)[:, None] * T1))
            if l in idx_F:
                co = off_F + idx_F[l] * N1
                Q0, _, S0, S1, _, _ = QST[l]
                add_blk(A_blocks, ro, co, amp_dip * (1j * m / (l * (1 + l))) * ((2.0 * h1 * inv_r + h2)[:, None] * Q0 - (2.0 * h0)[:, None] * (invR2 @ S0 + invR @ S1)))
            if (l + 1) in idx_G:
                co = off_G + idx_G[l + 1] * N1
                _, _, _, _, T0, T1 = QST[l + 1]
                C_t = (2 + l) * np.sqrt((1 + l - m) * (1 + l + m)) / ((1 + l) * (3 + 2 * l))
                add_blk(A_blocks, ro, co, amp_dip * C_t * ((h0 * (3 + l) * inv_r2 + h1 * (1 + l) * inv_r)[:, None] * T0 + (2.0 * h0 * inv_r)[:, None] * T1))
        for l in lp_b:
            ro = off_F + idx_F[l] * N1
            sc = (amp_dip * r / (l * (l + 1)))[:, None]
            if (l - 1) in idx_U:
                co = off_U + idx_U[l - 1] * N1
                Q0, _, S0, _, _, _ = QST[l - 1]
                cf = -(1 + l) * np.sqrt(l**2 - m**2) / (-1 + 2 * l)
                add_blk(A_blocks, ro, co, sc * cf * (((h1 * r + h0) * inv_r2)[:, None] * Q0 + (-2.0 * (-1 + l) * h0 * inv_r2)[:, None] * S0))
            if l in idx_V:
                co = off_V + idx_V[l] * N1
                add_blk(A_blocks, ro, co, sc * (2j * m * h0 * inv_r2)[:, None] * QST[l][4])
            if (l + 1) in idx_U:
                co = off_U + idx_U[l + 1] * N1
                Q0, _, S0, _, _, _ = QST[l + 1]
                cf = l * np.sqrt((1 + l - m) * (1 + l + m)) / (3 + 2 * l)
                add_blk(A_blocks, ro, co, sc * cf * (((h1 * r + h0) * inv_r2)[:, None] * Q0 + (2.0 * (2 + l) * h0 * inv_r2)[:, None] * S0))
        for l in lt_b:
            ro = off_G + idx_G[l] * N1
            if (l - 1) in idx_V:
                co = off_V + idx_V[l - 1] * N1
                _, _, _, _, T0, T1 = QST[l - 1]
                fA = np.sqrt((l * (-1 + l**2)) / (-1 + 4 * l**2))
                fB = np.sqrt((l**2 - 1) / (4 * l**3 - l))
                den = np.sqrt((l * (1 + l) * (-1 + 4 * l**2)) / ((-1 + l) * (l**2 - m**2)))
                c_all = -(1 + 2 * l) / den
                add_blk(A_blocks, ro, co, amp_dip * c_all * ((h1 * (fA - 2.0 * fB) * inv_r + h0 * fA * inv_r2)[:, None] * T0 + (-2.0 * fB * h0 * inv_r)[:, None] * T1))
            if l in idx_U:
                co = off_U + idx_U[l] * N1
                Q0, Q1, S0, S1, _, _ = QST[l]
                add_blk(A_blocks, ro, co, amp_dip * (-1j * m / (l * (1 + l))) * ((h2 + 2.0 * h1 * inv_r)[:, None] * Q0 + (h1 + h0 * inv_r)[:, None] * Q1 + (-h0 * l * (1 + l) * inv_r2 - h1 * (-2 + l + l**2) * inv_r)[:, None] * S0 + (2.0 * h0 * inv_r)[:, None] * S1))
            if (l + 1) in idx_V:
                co = off_V + idx_V[l + 1] * N1
                _, _, _, _, T0, T1 = QST[l + 1]
                fA = np.sqrt((l * (1 + l) * (2 + l)) / (3 + 4 * l * (2 + l)))
                fB = np.sqrt((l * (2 + l)) / (3 + 11 * l + 12 * l**2 + 4 * l**3))
                c_all = (1 + 2 * l) * np.sqrt(((2 + l) * (1 + l - m) * (1 + l + m)) / (3 + 4 * l * (2 + l))) / np.sqrt(l * (1 + l))
                add_blk(A_blocks, ro, co, amp_dip * c_all * ((h1 * (2.0 * fB + fA) * inv_r + h0 * fA * inv_r2)[:, None] * T0 + (2.0 * fB * h0 * inv_r)[:, None] * T1))

    if amp_quad != 0.0:
        h0, h1, h2 = bg_profile_luo_s2(r)
        for l in lp_u:
            ro = off_U + idx_U[l] * N1
            if (l - 2) in idx_F:
                co = off_F + idx_F[l - 2] * N1
                Q0, _, S0, S1, _, _ = QST[l - 2]
                sq = np.sqrt((-1 + l - m) * (l - m) * (-1 + l + m) * (l + m))
                C_r = 3.0 * (-2 + l) * sq / (3 + 4 * (-2 + l) * l)
                Q_op = C_r * (-h0[:, None] * (invR2 @ Q0 + 5.0 * invR2 @ S0 - invR @ S1) + h2[:, None] * S0 + h1[:, None] * (-invR @ Q0 + 3.0 * invR @ S0 + S1))
                C_c = 3.0 * sq / (3 * l + 4 * (-2 + l) * l**2)
                S_op = C_c * ((-3.0 * h0 * l * inv_r2 + 2.0 * h1 * inv_r + h2)[:, None] * Q0 + (3.0 * h0 * (-2 + l))[:, None] * (invR2 @ S0 + invR @ S1))
                add_blk(A_blocks, ro, co, amp_quad * P_proj_op(l, Q_op, S_op))
            if (l - 1) in idx_G:
                co = off_G + idx_G[l - 1] * N1
                _, _, _, _, T0, T1 = QST[l - 1]
                sq = np.sqrt(l**2 - m**2)
                Q_op = (3j * m * sq / (2 * l - 1)) * ((-5.0 * h0 * inv_r2 + 3.0 * h1 * inv_r + h2)[:, None] * T0 + (h0 * inv_r + h1)[:, None] * T1)
                S_op = (3j * m * sq / (l * (1 + l) * (-1 + 2 * l))) * ((h0 * (6 + (-1 + l) * l) * inv_r2 + h1 * (-1 + l) * l * inv_r)[:, None] * T0 + (6.0 * h0 * inv_r)[:, None] * T1)
                add_blk(A_blocks, ro, co, amp_quad * P_proj_op(l, Q_op, S_op))
            if l in idx_F:
                co = off_F + idx_F[l] * N1
                Q0, _, S0, S1, _, _ = QST[l]
                num = l + l**2 - 3 * m**2
                den = -3 + 4 * l * (l + 1)
                Q_op = (-3.0 * num / den) * (-h0[:, None] * (invR2 @ Q0 + 5.0 * invR2 @ S0 - invR @ S1) + h2[:, None] * S0 + h1[:, None] * (-invR @ Q0 + 3.0 * invR @ S0 + S1))
                S_op = (3.0 * num / (l * (1 + l) * den)) * ((-2.0 * h0 * l * (1 + l) * inv_r2 + 2.0 * h1 * inv_r + h2)[:, None] * Q0 + (2.0 * h0 * (-3 + l + l**2))[:, None] * (invR2 @ S0 + invR @ S1))
                add_blk(A_blocks, ro, co, amp_quad * P_proj_op(l, Q_op, S_op))
            if (l + 1) in idx_G:
                co = off_G + idx_G[l + 1] * N1
                _, _, _, _, T0, T1 = QST[l + 1]
                sq = np.sqrt((l + 1 - m) * (l + 1 + m))
                Q_op = (3j * m * sq / (2 * l + 3)) * ((-5.0 * h0 * inv_r2 + 3.0 * h1 * inv_r + h2)[:, None] * T0 + (h0 * inv_r + h1)[:, None] * T1)
                S_op = (3j * m * sq / (l * (1 + l) * (3 + 2 * l))) * ((h0 * (8 + l * (3 + l)) * inv_r2 + h1 * (1 + l) * (2 + l) * inv_r)[:, None] * T0 + (6.0 * h0 * inv_r)[:, None] * T1)
                add_blk(A_blocks, ro, co, amp_quad * P_proj_op(l, Q_op, S_op))
            if (l + 2) in idx_F:
                co = off_F + idx_F[l + 2] * N1
                Q0, _, S0, S1, _, _ = QST[l + 2]
                sq = np.sqrt((1 + l - m) * (2 + l - m) * (1 + l + m) * (2 + l + m))
                Q_op = (-3.0 * (l + 3) * sq / ((2 * l + 3) * (2 * l + 5))) * (-h0[:, None] * (invR2 @ Q0 + 5.0 * invR2 @ S0 - invR @ S1) + h2[:, None] * S0 + h1[:, None] * (-invR @ Q0 + 3.0 * invR @ S0 + S1))
                S_op = (-3.0 * sq / ((1 + l) * (3 + 2 * l) * (5 + 2 * l))) * ((3.0 * h0 * (1 + l) * inv_r2 + 2.0 * h1 * inv_r + h2)[:, None] * Q0 - (3.0 * h0 * (3 + l))[:, None] * (invR2 @ S0 + invR @ S1))
                add_blk(A_blocks, ro, co, amp_quad * P_proj_op(l, Q_op, S_op))
        for l in lt_u:
            ro = off_V + idx_V[l] * N1
            if (l - 2) in idx_G:
                co = off_G + idx_G[l - 2] * N1
                _, _, _, _, T0, T1 = QST[l - 2]
                sq = np.sqrt((-1 + l - m) * (l - m) * (-1 + l + m) * (l + m))
                C_t = -3.0 * (-2 + l) * sq / (l * (3 + 4 * (-2 + l) * l))
                add_blk(A_blocks, ro, co, amp_quad * C_t * ((h0 * (-4 + l) * inv_r2 + h1 * (-1 + l) * inv_r)[:, None] * T0 - (3.0 * h0 * inv_r)[:, None] * T1))
            if (l - 1) in idx_F:
                co = off_F + idx_F[l - 1] * N1
                Q0, _, S0, S1, _, _ = QST[l - 1]
                C_t = 3j * m * np.sqrt(l**2 - m**2) / (l * (1 + l) * (-1 + 2 * l))
                add_blk(A_blocks, ro, co, amp_quad * C_t * ((2.0 * h1 * inv_r + h2)[:, None] * Q0 - (6.0 * h0)[:, None] * (invR2 @ S0 + invR @ S1)))
            if l in idx_G:
                co = off_G + idx_G[l] * N1
                _, _, _, _, T0, T1 = QST[l]
                C_t = 3.0 * (l + l**2 - 3 * m**2) / (l * (1 + l) * (-3 + 4 * l * (1 + l)))
                add_blk(A_blocks, ro, co, amp_quad * C_t * ((h0 * (-6 + l + l**2) * inv_r2 - h1 * l * (1 + l) * inv_r)[:, None] * T0 + (2.0 * h0 * (-3 + l + l**2) * inv_r)[:, None] * T1))
            if (l + 1) in idx_F:
                co = off_F + idx_F[l + 1] * N1
                Q0, _, S0, S1, _, _ = QST[l + 1]
                C_t = 3j * m * np.sqrt((1 + l - m) * (1 + l + m)) / (l * (1 + l) * (3 + 2 * l))
                add_blk(A_blocks, ro, co, amp_quad * C_t * ((2.0 * h1 * inv_r + h2)[:, None] * Q0 - (6.0 * h0)[:, None] * (invR2 @ S0 + invR @ S1)))
            if (l + 2) in idx_G:
                co = off_G + idx_G[l + 2] * N1
                _, _, _, _, T0, T1 = QST[l + 2]
                sq = np.sqrt((1 + l - m) * (2 + l - m) * (1 + l + m) * (2 + l + m))
                C_t = 3.0 * (l + 3) * sq / ((1 + l) * (3 + 2 * l) * (5 + 2 * l))
                add_blk(A_blocks, ro, co, amp_quad * C_t * ((h0 * (l + 5) * inv_r2 + h1 * (l + 2) * inv_r)[:, None] * T0 + (3.0 * h0 * inv_r)[:, None] * T1))
        for l in lp_b:
            ro = off_F + idx_F[l] * N1
            sc = (amp_quad * r / (l * (l + 1)))[:, None]
            if (l - 2) in idx_U:
                co = off_U + idx_U[l - 2] * N1
                Q0, _, S0, _, _, _ = QST[l - 2]
                sq = np.sqrt((-1 + l - m) * (l - m) * (-1 + l + m) * (l + m))
                cf = 3.0 * (1 + l) * sq / (3 + 4 * (-2 + l) * l)
                add_blk(A_blocks, ro, co, sc * cf * (((-h0 - h1 * r) * inv_r2)[:, None] * Q0 + (3.0 * h0 * (-2 + l) * inv_r2)[:, None] * S0))
            if (l - 1) in idx_V:
                co = off_V + idx_V[l - 1] * N1
                add_blk(A_blocks, ro, co, sc * (18j * m * np.sqrt(l**2 - m**2) * h0 * inv_r2 / (-1 + 2 * l))[:, None] * QST[l - 1][4])
            if l in idx_U:
                co = off_U + idx_U[l] * N1
                Q0, _, S0, _, _, _ = QST[l]
                cf = -3.0 * (l + l**2 - 3 * m**2) / (-3 + 4 * l * (1 + l))
                add_blk(A_blocks, ro, co, sc * cf * (((h1 * r + h0) * inv_r2)[:, None] * Q0 + (-2.0 * (-3 + l + l**2) * h0 * inv_r2)[:, None] * S0))
            if (l + 1) in idx_V:
                co = off_V + idx_V[l + 1] * N1
                add_blk(A_blocks, ro, co, sc * (18j * m * np.sqrt((1 + l - m) * (1 + l + m)) * h0 * inv_r2 / (3 + 2 * l))[:, None] * QST[l + 1][4])
            if (l + 2) in idx_U:
                co = off_U + idx_U[l + 2] * N1
                Q0, _, S0, _, _, _ = QST[l + 2]
                sq = np.sqrt((1 + l - m) * (2 + l - m) * (1 + l + m) * (2 + l + m))
                cf = 3.0 * l * sq / ((3 + 2 * l) * (5 + 2 * l))
                add_blk(A_blocks, ro, co, sc * cf * (((h1 * r + h0) * inv_r2)[:, None] * Q0 + (3.0 * (3 + l) * h0 * inv_r2)[:, None] * S0))
        for l in lt_b:
            ro = off_G + idx_G[l] * N1
            if (l - 2) in idx_V:
                co = off_V + idx_V[l - 2] * N1
                _, _, _, _, T0, T1 = QST[l - 2]
                sq = np.sqrt((-1 + l - m) * (l - m) * (-1 + l + m) * (l + m))
                cf = -3.0 * (-2 + l) * sq / (l * (3 + 4 * (-2 + l) * l))
                add_blk(A_blocks, ro, co, amp_quad * cf * (((h0 * l + h1 * (-3 + l) * r) * inv_r2)[:, None] * T0 + (-3.0 * h0 * inv_r)[:, None] * T1))
            if (l - 1) in idx_U:
                co = off_U + idx_U[l - 1] * N1
                Q0, Q1, S0, S1, _, _ = QST[l - 1]
                cf = 3j * m * np.sqrt(l**2 - m**2) / (l * (1 + l) * (-1 + 2 * l))
                add_blk(A_blocks, ro, co, amp_quad * cf * ((-(2.0 * h1 * inv_r + h2))[:, None] * Q0 + (-(h1 + h0 * inv_r))[:, None] * Q1 + (h0 * l * (1 + l) * inv_r2 + h1 * (-6 + l + l**2) * inv_r)[:, None] * S0 + (-6.0 * h0 * inv_r)[:, None] * S1))
            if l in idx_V:
                co = off_V + idx_V[l] * N1
                _, _, _, _, T0, T1 = QST[l]
                cf = 3.0 * (l + l**2 - 3 * m**2) / (l * (1 + l) * (-3 + 4 * l * (1 + l)))
                add_blk(A_blocks, ro, co, amp_quad * cf * ((h0 * l * (1 + l) * inv_r2 + 3.0 * h1 * (-2 + l + l**2) * inv_r)[:, None] * T0 + (2.0 * h0 * (-3 + l + l**2) * inv_r)[:, None] * T1))
            if (l + 1) in idx_U:
                co = off_U + idx_U[l + 1] * N1
                Q0, Q1, S0, S1, _, _ = QST[l + 1]
                cf = 3j * m * np.sqrt((1 + l - m) * (1 + l + m)) / (l * (1 + l) * (3 + 2 * l))
                add_blk(A_blocks, ro, co, amp_quad * cf * ((-(2.0 * h1 * inv_r + h2))[:, None] * Q0 + (-(h1 + h0 * inv_r))[:, None] * Q1 + (h0 * l * (1 + l) * inv_r2 + h1 * (-6 + l + l**2) * inv_r)[:, None] * S0 + (-6.0 * h0 * inv_r)[:, None] * S1))
            if (l + 2) in idx_V:
                co = off_V + idx_V[l + 2] * N1
                _, _, _, _, T0, T1 = QST[l + 2]
                sq = np.sqrt((1 + l - m) * (2 + l - m) * (1 + l + m) * (2 + l + m))
                cf = 3.0 * (3 + l) * sq / ((1 + l) * (3 + 2 * l) * (5 + 2 * l))
                add_blk(A_blocks, ro, co, amp_quad * cf * ((h1 * (4 + l) * inv_r + h0 * (1 + l) * inv_r2)[:, None] * T0 + (3.0 * h0 * inv_r)[:, None] * T1))

    # BC-recombined energy-weighted Galerkin projection
    V_cheb = {p: np.cos(np.outer(np.arccos(r), np.array([2 * kk + (0 if p == +1 else 1) for kk in range(N1)]))) for p in (+1, -1)}

    def make_basis(p, bc_rows):
        if bc_rows is None:
            return np.eye(N1)
        Z = la.null_space(np.atleast_2d(bc_rows) @ V_cheb[p])
        return V_cheb[p] @ Z

    e0 = np.zeros((1, N1)); e0[0, 0] = 1.0
    blk_info = {}
    red_cursor = 0

    def reg(orig_off, l, bc_rows):
        nonlocal red_cursor
        p = +1 if (l % 2 == 0) else -1
        P = make_basis(p, bc_rows)
        mb = P.shape[1]
        W = (4.0 * np.pi * l * (l + 1) / (2 * l + 1)) * w_r * (r**2)
        blk_info[orig_off] = (P, W, red_cursor, mb)
        red_cursor += mb

    for l in lp_u:
        p = +1 if (l % 2 == 0) else -1
        bcs = np.vstack([e0, ops[p]['D1'][0:1, :] if bco == 1 else ops[p]['D2'][0:1, :]]) if Ek != 0.0 else e0
        reg(off_U + idx_U[l] * N1, l, bcs)
    for l in lt_u:
        p = +1 if (l % 2 == 0) else -1
        bcs = (e0 if bco == 1 else (ops[p]['D1'][0:1, :] - e0)) if Ek != 0.0 else None
        reg(off_V + idx_V[l] * N1, l, bcs)
    for l in lp_b:
        p = +1 if (l % 2 == 0) else -1
        if Em != 0.0:
            f0, f1, f2 = e0, ops[p]['D1'][0:1, :], ops[p]['D2'][0:1, :]
            F1_bc, F2_bc = f1 + f0, 2.0 * f1 + f2
            bcs = (F1_bc + l * f0) if mantle == 'insulator' else ((1.0 + l * c_cmb) * F1_bc + l * f0 + c1_cmb * (1.0 + 0.5 * l * c_cmb) * (F2_bc - l * (l + 1) * f0))
        else:
            bcs = None
        reg(off_F + idx_F[l] * N1, l, bcs)
    for l in lt_b:
        p = +1 if (l % 2 == 0) else -1
        if Em != 0.0:
            bcs = e0 if mantle == 'insulator' else ((1.0 + c1_cmb) * e0 + c1_cmb * ops[p]['D1'][0:1, :])
        else:
            bcs = None
        reg(off_G + idx_G[l] * N1, l, bcs)

    def proj_all(blocks):
        rows, cols, vals = [], [], []
        for (ro, co), mat in blocks.items():
            Pr, Wr, rr, mr = blk_info[ro]
            Pc, _,  cc, mc = blk_info[co]
            pr = (Pr.T * Wr[None, :]) @ (mat @ Pc)
            ii, jj = np.meshgrid(np.arange(mr), np.arange(mc), indexing='ij')
            rows.append(rr + ii.ravel()); cols.append(cc + jj.ravel()); vals.append(pr.ravel())
        return sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                             shape=(red_cursor, red_cursor), dtype=np.complex128).tocsc()

    p_rows, p_cols, p_vals = [], [], []
    for orig_off, (P, _, rr, mb) in blk_info.items():
        ii, jj = np.meshgrid(np.arange(N1), np.arange(mb), indexing='ij')
        p_rows.append(orig_off + ii.ravel()); p_cols.append(rr + jj.ravel()); p_vals.append(P.ravel())
    P_expand = sp.coo_matrix((np.concatenate(p_vals), (np.concatenate(p_rows), np.concatenate(p_cols))),
                             shape=(ndof, red_cursor), dtype=np.float64).tocsc()

    nh_red = sum(blk_info[off_U + idx_U[l] * N1][3] for l in lp_u) + sum(blk_info[off_V + idx_V[l] * N1][3] for l in lt_u)
    meta = dict(m=m, lmax=lmax, N1=N1, symm=symm, Ek=Ek, Em=Em, Le=Le, c1_cmb=c1_cmb,
                amp_dip=amp_dip, amp_quad=amp_quad, bco=bco, r=r, ops=ops, w_r=w_r,
                lp_u=lp_u, lt_u=lt_u, lp_b=lp_b, lt_b=lt_b,
                idx_U=idx_U, idx_V=idx_V, idx_F=idx_F, idx_G=idx_G,
                off_U=off_U, off_V=off_V, off_F=off_F, off_G=off_G,
                ndof=ndof, ndof_red=red_cursor, nh_red=nh_red, P_expand=P_expand)
    return proj_all(A_blocks), proj_all(B_blocks), meta


def diagnose_mode(lam, vec, meta):
    r, ops, w_r, N1, m, Ek, Le = meta['r'], meta['ops'], meta['w_r'], meta['N1'], meta['m'], meta['Ek'], meta['Le']

    def gs(off, imap, l):
        return vec[off + imap[l] * N1 : off + (imap[l] + 1) * N1] if l in imap else None

    E_kp = E_kt = E_mp = E_mt = br_sq = 0.0
    for l in meta['lp_u']:
        U = gs(meta['off_U'], meta['idx_U'], l); p = +1 if l % 2 == 0 else -1
        L = l * (l + 1); Q = L * U / r; S = (ops[p]['D1'] @ U) + U / r
        E_kp += (4 * np.pi / (2 * l + 1)) * np.sum(w_r * r**2 * (np.abs(Q)**2 + L * np.abs(S)**2))
    for l in meta['lt_u']:
        V = gs(meta['off_V'], meta['idx_V'], l); L = l * (l + 1)
        E_kt += (4 * np.pi / (2 * l + 1)) * np.sum(w_r * r**2 * L * np.abs(V)**2)
    for l in meta['lp_b']:
        F = gs(meta['off_F'], meta['idx_F'], l); p = +1 if l % 2 == 0 else -1
        L = l * (l + 1); Q = L * F / r; S = (ops[p]['D1'] @ F) + F / r
        E_mp += (4 * np.pi / (2 * l + 1)) * np.sum(w_r * r**2 * (np.abs(Q)**2 + L * np.abs(S)**2))
        br_sq += (1.0 / (2 * l + 1)) * np.abs(Q[0])**2
    for l in meta['lt_b']:
        G = gs(meta['off_G'], meta['idx_G'], l); L = l * (l + 1)
        E_mt += (4 * np.pi / (2 * l + 1)) * np.sum(w_r * r**2 * L * np.abs(G)**2)

    E_kin, E_mag = float(E_kp + E_kt), float(E_mp + E_mt)
    u_rms_vol = float(np.sqrt(2.0 * E_kin / (4.0 * np.pi / 3.0)))
    br_rms_cmb = float(np.sqrt(2.0 * br_sq))

    r1 = np.array([1.0])
    w1, dw1, _ = bg_profile_luo_s1(r1); w1, dw1 = meta['amp_dip'] * w1[0], meta['amp_dip'] * dw1[0]
    w2, dw2, _ = bg_profile_luo_s2(r1); w2, dw2 = meta['amp_quad'] * w2[0], meta['amp_quad'] * dw2[0]

    G_proxy = 0.0
    if m == 0:
        V1 = gs(meta['off_V'], meta['idx_V'], 1)
        L_ang = (8 * np.pi / 3) * np.sum(w_r * r**3 * V1) if V1 is not None else 0j
        G_nu = (Ek / Le) * (8 * np.pi / 3) * ((ops[-1]['D1'] @ V1)[0] - V1[0]) if V1 is not None else 0j
        G_eta = 0j
        G1, G2, G3 = gs(meta['off_G'], meta['idx_G'], 1), gs(meta['off_G'], meta['idx_G'], 2), gs(meta['off_G'], meta['idx_G'], 3)
        if G2 is not None and w1 != 0: G_eta += (16 * np.pi / 5) * w1 * G2[0]
        if G1 is not None and w2 != 0: G_eta += -(16 * np.pi / 5) * w2 * G1[0]
        if G3 is not None and w2 != 0: G_eta += (288 * np.pi / 35) * w2 * G3[0]
        lhs = lam * L_ang
        G_nu_p, G_eta_p = 2.0 * abs(G_nu), 2.0 * abs(G_eta)
    else:
        V1 = gs(meta['off_V'], meta['idx_V'], 1)
        L_ang = -(8 * np.sqrt(2) * np.pi / 3) * np.sum(w_r * r**3 * V1) if V1 is not None else 0j
        G_nu = -(Ek / Le) * (8 * np.sqrt(2) * np.pi / 3) * ((ops[-1]['D1'] @ V1)[0] - V1[0]) if V1 is not None else 0j
        G_eta = 0j
        if w1 != 0:
            F1, G2 = gs(meta['off_F'], meta['idx_F'], 1), gs(meta['off_G'], meta['idx_G'], 2)
            if F1 is not None: G_eta += (-8j * np.sqrt(2) * np.pi / 3) * (dw1 * F1[0] - w1 * (ops[-1]['D1'] @ F1)[0])
            if G2 is not None: G_eta += -(8 * np.sqrt(6) * np.pi / 5) * w1 * G2[0]
        if w2 != 0:
            F2, G1, G3 = gs(meta['off_F'], meta['idx_F'], 2), gs(meta['off_G'], meta['idx_G'], 1), gs(meta['off_G'], meta['idx_G'], 3)
            if F2 is not None: G_eta += (-24j * np.sqrt(6) * np.pi / 5) * (dw2 * F2[0] - w2 * (ops[+1]['D1'] @ F2)[0])
            if G1 is not None: G_eta += -(8 * np.sqrt(2) * np.pi / 5) * w2 * G1[0]
            if G3 is not None: G_eta += -(96 * np.sqrt(12) * np.pi / 35) * w2 * G3[0]
        lhs = (lam - 1j / Le) * L_ang
        G_nu_p, G_eta_p = abs(G_nu), abs(G_eta)
        if w2 != 0 and meta['symm'] == 1:
            Ff, Gf, Gs = gs(meta['off_F'], meta['idx_F'], 1), gs(meta['off_G'], meta['idx_G'], 2), gs(meta['off_G'], meta['idx_G'], 4)
            if Ff is not None and Gf is not None and Gs is not None:
                par = np.sign(np.imag(lam)) if np.imag(lam) != 0 else 1.0
                G_proxy = abs((8 * np.pi / 5) * w2 * Gf[0] + (96 * np.sqrt(6) * np.pi / 35) * w2 * Gs[0]
                              + par * (24j * np.sqrt(3) * np.pi / 5) * (dw2 * Ff[0] - w2 * (ops[-1]['D1'] @ Ff)[0]))

    denom = max(abs(lhs), abs(G_nu), abs(G_eta), 1e-30)
    resid_L = float(abs(lhs - (G_nu + G_eta)) / denom) if denom > 1e-25 else 0.0
    return dict(lam=lam, sigma=float(np.real(lam)), omega=float(np.imag(lam)),
                E_kin=E_kin, E_mag=E_mag, TP=float(E_kt / max(E_kp, 1e-30)),
                u_rms_vol=u_rms_vol, br_rms_cmb=br_rms_cmb, L_ang=L_ang,
                G_nu_fluid=G_nu, G_eta_fluid=G_eta, G_nu_phys=float(G_nu_p), G_eta_phys=float(G_eta_p),
                G_proxy=float(G_proxy), resid_L=resid_L)


def verify_module2_2d_mhd_solver():
    print("=" * 96)
    print("MODULE 2: 2D SPHERICAL MHD EIGENSOLVER — BENCHMARKS, L-CONSERVATION & SEUREN AUDIT")
    print("=" * 96)
    # 2a. Hydrodynamic Spin-over benchmark
    A, B, meta = build_mhd_matrices(m=1, lmax=20, N1=48, symm=-1, Ek=1e-6, Em=0.0, Le=1.0, amp_dip=0.0, amp_quad=0.0)
    nh = meta['nh_red']
    ev, vec = spla.eigs(A[:nh, :nh], k=4, M=B[:nh, :nh], sigma=1.0j, which='LM')
    j = np.argmin(np.abs(ev - 1.0j))
    vr = np.zeros(meta['ndof_red'], dtype=np.complex128); vr[:nh] = vec[:, j]
    d_so = diagnose_mode(ev[j], meta['P_expand'] @ vr, meta)
    corr = (ev[j] - 1.0j) / np.sqrt(1e-6)
    assert abs(corr.real - (-2.620)) < 0.15 and d_so['resid_L'] < 5e-3
    print(f"  Hydro Spin-over (Ek=1e-6): (lam-i)/sqrt(Ek) = {corr.real:+.4f}{corr.imag:+.4f}i (Greenspan: -2.620+0.258i), resid_L = {d_so['resid_L']:.2e}")

    # 2b. Exact angular momentum conservation across all 5 MHD configurations
    max_resid = 0.0
    for lbl, kw in [
        ('m=0 ES pure Quad', dict(m=0, lmax=14, N1=30, symm=+1, amp_dip=0.0, amp_quad=1.0)),
        ('m=0 ES pure Dip ', dict(m=0, lmax=14, N1=30, symm=+1, amp_dip=1.0, amp_quad=0.0)),
        ('m=1 EA pure Quad', dict(m=1, lmax=14, N1=30, symm=-1, amp_dip=0.0, amp_quad=1.0)),
        ('m=1 EA pure Dip ', dict(m=1, lmax=14, N1=30, symm=-1, amp_dip=1.0, amp_quad=0.0)),
        ('m=1 MIX Dip+Quad', dict(m=1, lmax=12, N1=28, symm=0,  amp_dip=0.8, amp_quad=0.6)),
    ]:
        A, B, meta = build_mhd_matrices(Ek=1e-3, Em=1e-2, Le=1e-1, c_cmb=0.0, c1_cmb=0.2, **kw)
        ev, vec = spla.eigs(A, k=3, M=B, sigma=1.0j, which='LM')
        d = diagnose_mode(ev[0], meta['P_expand'] @ vec[:, 0], meta)
        max_resid = max(max_resid, d['resid_L'])
        assert d['resid_L'] < 1e-8 and d['sigma'] < 0.0
        print(f"  L-balance {lbl}: lam = {d['sigma']:+.4f}{d['omega']:+.4f}i, |G_nu|={d['G_nu_phys']:.3e}, |G_eta|={d['G_eta_phys']:.3e}, resid_L = {d['resid_L']:.2e}")

    # 2c. Seuren et al. audit at Seuren's Le=1e-3 (Luo_S2, m=1 ES, no-slip, Em=1e-6, Ek=2e-8, c=c1=5e-5)
    #     Reproduces genuine underdamped (Q>1) columnar QG-MC and QG-I modes, verifying true G=0.0
    #     while the misindexed utils.py proxy gives ~10^15 N m at b_{r,rms}^{CMB}=60 nT (Seuren eq. 53).
    A1, B1, meta1 = build_mhd_matrices(
        m=1, lmax=32, N1=44, symm=+1,
        Ek=2e-8, Em=1e-6, Le=1e-3, c_cmb=5e-5, c1_cmb=5e-5,
        amp_dip=0.0, amp_quad=1.0, bco=1, mantle='TWA'
    )
    ev_mc, vec_mc = spla.eigs(A1, k=6, M=B1, sigma=2.5j, which='LM')
    qgmc_list = []
    for j in range(len(ev_mc)):
        if ev_mc[j].imag > 1.0 and ev_mc[j].real < 0.0:
            dm = diagnose_mode(ev_mc[j], meta1['P_expand'] @ vec_mc[:, j], meta1)
            Q_m = dm['omega'] / (2.0 * abs(dm['sigma']))
            if Q_m > 1.0 and dm['TP'] > 5.0:
                qgmc_list.append((dm['omega'], Q_m, dm))
    qgmc_list.sort(key=lambda x: x[0])
    assert len(qgmc_list) >= 2
    for om_m, Q_m, d_mc in qgmc_list[:3]:
        proxy_mc_60 = d_mc['G_proxy'] * (BR_SEUREN_DIMLESS / d_mc['br_rms_cmb']) * TORQUE_UNIT
        uvol_60 = d_mc['u_rms_vol'] * (BR_SEUREN_DIMLESS / d_mc['br_rms_cmb']) * V_ALFVEN * 1e3
        assert d_mc['G_nu_phys'] == 0.0 and d_mc['G_eta_phys'] == 0.0
        assert 3e14 < proxy_mc_60 < 1e16
        print(f"  Seuren audit QG-MC (Le=1e-3, Em=1e-6, Ek=2e-8): lam={d_mc['sigma']:+.4f}{d_mc['omega']:+.4f}i, Q={Q_m:.2f}, T/P={d_mc['TP']:.1f}, "
              f"true G=0.0, proxy@60nT={proxy_mc_60:.2e} Nm (u_vol@60nT={uvol_60:.4f} mm/s)")

    ev_qi, vec_qi = spla.eigs(A1, k=6, M=B1, sigma=-15.2j, which='LM')
    qgi_cands = []
    for j in range(len(ev_qi)):
        if ev_qi[j].imag < -5.0 and ev_qi[j].real < 0.0:
            dq = diagnose_mode(ev_qi[j], meta1['P_expand'] @ vec_qi[:, j], meta1)
            if dq['E_kin'] / max(dq['E_mag'], 1e-30) > 5.0:
                qgi_cands.append((abs(dq['omega'] + 16.0), dq))
    qgi_cands.sort(key=lambda x: x[0])
    assert len(qgi_cands) >= 1
    d_qi = qgi_cands[0][1]
    Q_qi = abs(d_qi['omega']) / (2.0 * abs(d_qi['sigma']))
    proxy_qi_60 = d_qi['G_proxy'] * (BR_SEUREN_DIMLESS / d_qi['br_rms_cmb']) * TORQUE_UNIT
    assert d_qi['G_nu_phys'] == 0.0 and d_qi['G_eta_phys'] == 0.0
    assert 1e15 < proxy_qi_60 < 5e16
    print(f"  Seuren audit QG-I  (Le=1e-3, Em=1e-6, Ek=2e-8): lam={d_qi['sigma']:+.4f}{d_qi['omega']:+.4f}i, Q={Q_qi:.1f}, Ek/Em={d_qi['E_kin']/d_qi['E_mag']:.1f}, "
          f"true G=0.0, proxy@60nT={proxy_qi_60:.2e} Nm (pub eq.53: ~1e15 Nm)")
    print(f"  [PASS] Module 2 all assertions passed (max resid_L = {max_resid:.2e})!\n")


# =============================================================================
# MODULE 3: Coupled Ekman-Hartmann + Thin-Wall BL Validation Against 2D Solver
# =============================================================================
def solve_local_eh_1d(Br, cost, lam, Ek, Em, Le, c1):
    nu_d, eta_d = Ek / Le, Em / Le
    zem, znu = {}, {}
    for s_pol in (+1, -1):
        lam_s = lam + s_pol * (2j / Le) * cost
        qa = nu_d * eta_d
        qb = -(nu_d * lam + eta_d * lam_s + Br**2)
        qc = lam * lam_s
        disc = np.sqrt(qb**2 - 4.0 * qa * qc)
        q1 = np.sqrt((-qb + disc) / (2.0 * qa)); q1 = q1 if np.real(q1) >= 0 else -q1
        q2 = np.sqrt((-qb - disc) / (2.0 * qa)); q2 = q2 if np.real(q2) >= 0 else -q2
        if abs(Br) < 1e-15:
            q_ek = np.sqrt(lam_s / nu_d); q_ek = q_ek if np.real(q_ek) >= 0 else -q_ek
            zem[s_pol] = 0.0j
            znu[s_pol] = -nu_d * q_ek
            continue
        def rk(q):
            dm, dv = lam - eta_d * q**2, lam_s - nu_d * q**2
            return (Br * q) / dm if abs(dm) >= abs(dv) else dv / (Br * q)
        r1, r2 = rk(q1), rk(q2)
        w1, w2 = (1.0 + c1 + c1 * q1) * r1, (1.0 + c1 + c1 * q2) * r2
        A1, A2 = -w2 / (w2 - w1), +w1 / (w2 - w1)
        zem[s_pol] = Br * (r1 * A1 + r2 * A2)
        znu[s_pol] = nu_d * (q1 * A1 + q2 * A2)
    return zem[+1], zem[-1], znu[+1], znu[-1]


def integrate_eh_torque_m1(lam, uth_fn, uph_fn, Br_fn, Ek, Em, Le, c1, nt=96):
    cost, wt = np.polynomial.legendre.leggauss(nt)
    Br, uth, uph = Br_fn(cost), uth_fn(cost), uph_fn(cost)
    up, um = uth + 1j * uph, uth - 1j * uph
    te_th = np.zeros(nt, dtype=np.complex128); te_ph = np.zeros(nt, dtype=np.complex128)
    tn_th = np.zeros(nt, dtype=np.complex128); tn_ph = np.zeros(nt, dtype=np.complex128)
    for k in range(nt):
        zep, zem, znp, znm = solve_local_eh_1d(Br[k], cost[k], lam, Ek, Em, Le, c1)
        te_th[k] = 0.5 * (zep * up[k] + zem * um[k]); te_ph[k] = -0.5j * (zep * up[k] - zem * um[k])
        tn_th[k] = 0.5 * (znp * up[k] + znm * um[k]); tn_ph[k] = -0.5j * (znp * up[k] - znm * um[k])
    return (2 * np.pi * np.sum(wt * (-1j * te_th - cost * te_ph)),
            2 * np.pi * np.sum(wt * (-1j * tn_th - cost * tn_ph)))


def verify_module3_eh_bl_validation():
    print("=" * 96)
    print("MODULE 3: COUPLED EKMAN-HARTMANN + THIN-WALL BL THEORY vs FULL NO-SLIP 2D MHD SOLVER")
    print("=" * 96)
    r1 = np.array([1.0])
    w1_0, w2_0 = bg_profile_luo_s1(r1)[0][0], bg_profile_luo_s2(r1)[0][0]
    L_so = -(8.0 * np.sqrt(2.0) * np.pi / 15.0)
    u_th_so = lambda c: (-1j / np.sqrt(2.0)) * np.ones_like(c)
    u_ph_so = lambda c: (c / np.sqrt(2.0))

    # 3a. EA Spin-over (FCN) mode under Luo_S1 & Luo_S2 (no-slip)
    for name, ad, aq in [('Pure Luo_S1 (dipole)    ', 1.0, 0.0), ('Pure Luo_S2 (quadrupole)', 0.0, 1.0)]:
        Ek, Em, Le, c1 = 5e-6, 5e-5, 1e-2, 5e-3
        A, B, meta = build_mhd_matrices(m=1, lmax=20, N1=40, symm=-1, Ek=Ek, Em=Em, Le=Le, c_cmb=0.0, c1_cmb=c1, amp_dip=ad, amp_quad=aq, bco=1)
        ev, vec = spla.eigs(A, k=4, M=B, sigma=100.0j, which='LM')
        j = np.argmin(np.abs(ev - 100.0j))
        d = diagnose_mode(ev[j], meta['P_expand'] @ vec[:, j], meta)
        sc = d['L_ang'] / L_so
        Br_fn = lambda c: ad * (2.0 * w1_0) * c + aq * (6.0 * w2_0) * 0.5 * (3.0 * c**2 - 1.0)
        Ge_th, Gn_th = integrate_eh_torque_m1(d['lam'], u_th_so, u_ph_so, Br_fn, Ek, Em, Le, c1)
        r_em = abs(Ge_th * sc) / abs(d['G_eta_fluid'])
        r_nu = abs(Gn_th * sc) / abs(d['G_nu_fluid'])
        assert d['resid_L'] < 5e-3 and 0.90 < r_em < 1.05 and 0.93 < r_nu < 1.05
        print(f"  Spin-over {name}: resid_L={d['resid_L']:.2e}, |G_eta_BL/2D| = {r_em:.4f}, |G_nu_BL/2D| = {r_nu:.4f}")

    # 3b. Mixed-parity (0.8 Dip + 0.6 Quad) columnar QG-I Rossby l_cut=2 (no-slip)
    for c1 in [5e-4, 5e-5]:
        Ek, Em, Le, N1 = 2e-6, 2e-5, 1e-2, 44
        A, B, meta = build_mhd_matrices(m=1, lmax=18, N1=N1, symm=0, Ek=Ek, Em=Em, Le=Le, c_cmb=0.0, c1_cmb=c1, amp_dip=0.8, amp_quad=0.6, bco=1)
        ev, vec = spla.eigs(A, k=4, M=B, sigma=-17.66j, which='LM')
        j = np.argmin(np.abs(ev + 17.66j))
        v = meta['P_expand'] @ vec[:, j]
        d = diagnose_mode(ev[j], v, meta)
        r, ops = meta['r'], meta['ops']
        i_s = int(np.argmin(np.abs(r - (1.0 - 6.0 * np.sqrt(Ek)))))
        r_s = r[i_s]

        def eval_uh(c_arr):
            st = np.sqrt(1.0 - c_arr**2)
            uth = np.zeros_like(c_arr, dtype=np.complex128); uph = np.zeros_like(c_arr, dtype=np.complex128)
            for l in meta['lp_u']:
                U = v[meta['off_U'] + meta['idx_U'][l] * N1 : meta['off_U'] + (meta['idx_U'][l] + 1) * N1]
                S = (ops[+1 if l % 2 == 0 else -1]['D1'] @ U)[i_s] + U[i_s] / r_s
                Y, dY = kore_Y_dY(l, 1, c_arr)
                uth += S * dY; uph += S * (1j * Y / st)
            for l in meta['lt_u']:
                V = v[meta['off_V'] + meta['idx_V'][l] * N1 : meta['off_V'] + (meta['idx_V'][l] + 1) * N1]
                Y, dY = kore_Y_dY(l, 1, c_arr)
                uth += V[i_s] * (1j * Y / st); uph += -V[i_s] * dY
            return uth, uph

        Br_fn = lambda c: 0.8 * (2.0 * w1_0) * c + 0.6 * (6.0 * w2_0) * 0.5 * (3.0 * c**2 - 1.0)
        Ge_th, _ = integrate_eh_torque_m1(d['lam'], lambda c: eval_uh(c)[0], lambda c: eval_uh(c)[1], Br_fn, Ek, Em, Le, c1)
        r_em = abs(Ge_th) / abs(d['G_eta_fluid'])
        assert 0.95 < r_em < 1.05
        print(f"  Mixed QG-I(l=2, c1={c1:.0e}, Ek=2e-6, Em=2e-5): |G_eta_2D|={abs(d['G_eta_fluid']):.4e}, |G_eta_BL|={abs(Ge_th):.4e}, Ratio = {r_em:.4f}")

    # 3c. Dimensionless thin-wall coupling C_EM = mu_0 * G * v_A = c1 / (Em / Le)
    #     Corrected to Seuren et al. Table 1 exact values: Le=1e-3, Em=1e-7 -> Em/Le = 1e-4, c1 = 5e-5!
    C_em_earth_g8 = MU0 * 1.0e8 * V_ALFVEN        # 4.484 (c1 = 4.48e-5 at Em/Le = 1e-5)
    C_em_earth_g9 = MU0 * 1.0e9 * V_ALFVEN        # 44.84
    C_em_seuren_tab1 = 5.0e-5 / (1.0e-7 / 1.0e-3) # 0.500 (Seuren Table 1: Le=1e-3, Em=1e-7, c1=5e-5)
    assert abs(C_em_seuren_tab1 - 0.5) < 1e-12
    print(f"  Nondimensional coupling C_EM = mu_0*G*v_A = c1/(Em/Le):")
    print(f"    Seuren Table 1 (Le=1e-3, Em=1e-7 -> Em/Le=1e-4, c1=5e-5): {C_em_seuren_tab1:.3f}")
    print(f"    Earth (Em/Le=1e-5, G=1e8 S): {C_em_earth_g8:.3f} ({C_em_earth_g8/C_em_seuren_tab1:.2f}x Seuren Table 1)")
    print(f"    Earth (Em/Le=1e-5, G=1e9 S): {C_em_earth_g9:.2f} ({C_em_earth_g9/C_em_seuren_tab1:.1f}x Seuren Table 1)")
    print("  [PASS] Module 3 all assertions passed!\n")


# =============================================================================
# MODULE 4: Coupled 2-Layer SOS / MHB2000 Transfer Function & Benchmarks
# =============================================================================
def build_sos_params(Q_cw=100.0, Q_fcn=Q_FCN_TRF):
    s_cw_tgt = S_CW_REAL * (1.0 + 1j / (2.0 * Q_cw))
    s_fcn_tgt = S_FCN_REAL + 1j / (2.0 * Q_fcn)
    A = A_M + A_F
    kappa = E_WHOLE - (A_M / A) * s_cw_tgt
    K_eff = -(A_M / A) * (1.0 + s_fcn_tgt) - (E_FLUID - BETA_COMP)
    for _ in range(10):
        m12 = A_F * (1.0 + s_cw_tgt) * (1.0 + GAMMA_COMP)
        m21 = A_F * s_cw_tgt * (1.0 + GAMMA_COMP)
        m22 = A_F * (1.0 + s_cw_tgt + E_FLUID + s_cw_tgt * BETA_COMP + K_eff)
        kappa = (((m12 * m21) / m22) / A - (s_cw_tgt - E_WHOLE)) / (1.0 + s_cw_tgt)

        m11 = A * (s_fcn_tgt - E_WHOLE + (1.0 + s_fcn_tgt) * kappa)
        m12 = A_F * (1.0 + s_fcn_tgt) * (1.0 + GAMMA_COMP)
        m21 = A_F * s_fcn_tgt * (1.0 + GAMMA_COMP)
        K_eff = (((m12 * m21) / m11) / A_F) - (1.0 + s_fcn_tgt + E_FLUID + s_fcn_tgt * BETA_COMP)
    return dict(A=A, A_m=A_M, A_f=A_F, e=E_WHOLE, e_f=E_FLUID, gamma=GAMMA_COMP, beta=BETA_COMP,
                kappa=kappa, K_eff=K_eff, s_cw=s_cw_tgt, s_fcn=s_fcn_tgt, Q_cw=Q_cw, Q_fcn=Q_fcn)


def sos_transfer(s_cpsd, p):
    s = np.asarray(s_cpsd, dtype=np.complex128)
    m11 = p['A'] * (s - p['e'] + (1.0 + s) * p['kappa'])
    m12 = p['A_f'] * (1.0 + s) * (1.0 + p['gamma'])
    m21 = p['A_f'] * s * (1.0 + p['gamma'])
    m22 = p['A_f'] * (1.0 + s + p['e_f'] + s * p['beta'] + p['K_eff'])
    det = m11 * m22 - m12 * m21
    rhs1 = -1j / (OMEGA_E**2)
    H_m = (m22 * rhs1) / det
    H_mf = (-m21 * rhs1) / det
    H_n = -H_m / (1.0 + s)
    H_chi = (1.0 - s / p['s_cw']) * H_m
    return H_m, H_mf, H_n, H_chi


def resonant_rms_mas(Gamma_rms, s_mode, Q_mode, p, mode='PM'):
    H_m0, _, H_n0, _ = sos_transfer(s_mode, p)
    amp_mono = abs(H_m0 if mode == 'PM' else H_n0) * Gamma_rms * RAD_TO_MAS
    if Q_mode > 1e7:
        return amp_mono, amp_mono
    a = abs(s_mode) / (2.0 * Q_mode)
    u_pts = [-0.5 * np.pi + 1e-9, 0.5 * np.pi - 1e-9]
    for sp_r, sp_i in [(np.real(p['s_cw']), np.imag(p['s_cw'])), (np.real(p['s_fcn']), np.imag(p['s_fcn']))]:
        for mult in [-100, -20, -5, -1, 0, 1, 5, 20, 100]:
            u_k = np.arctan((sp_r + mult * sp_i - s_mode) / a)
            if -0.5 * np.pi + 1e-8 < u_k < 0.5 * np.pi - 1e-8:
                u_pts.append(u_k)
    for mult in [-50, -10, -2, 0, 2, 10, 50]:
        u_pts.append(np.arctan(mult))
    u_pts = np.sort(np.unique(u_pts))
    xi, wi = np.polynomial.legendre.leggauss(24)
    integ = 0.0
    for k in range(len(u_pts) - 1):
        u0, u1 = u_pts[k], u_pts[k + 1]
        if u1 - u0 < 1e-13:
            continue
        u = 0.5 * (u0 + u1) + 0.5 * (u1 - u0) * xi
        w = 0.5 * (u1 - u0) * wi
        Hm, _, Hn, _ = sos_transfer(s_mode + a * np.tan(u), p)
        integ += np.sum(w * np.abs(Hm if mode == 'PM' else Hn)**2) / np.pi
    return amp_mono, np.sqrt(integ) * Gamma_rms * RAD_TO_MAS


def verify_module4_sos_transfer():
    print("=" * 96)
    print("MODULE 4: COUPLED ELASTIC-MANTLE + FLUID-CORE SOS / MHB2000 TRANSFER FUNCTION")
    print("=" * 96)
    p = build_sos_params(Q_cw=100.0, Q_fcn=Q_FCN_TRF)
    def det_norm(s):
        m11 = p['A'] * (s - p['e'] + (1 + s) * p['kappa'])
        m12 = p['A_f'] * (1 + s) * (1 + p['gamma'])
        m21 = p['A_f'] * s * (1 + p['gamma'])
        m22 = p['A_f'] * (1 + s + p['e_f'] + s * p['beta'] + p['K_eff'])
        return abs(m11 * m22 - m12 * m21) / (p['A'] * p['A_f'])
    d_cw, d_fcn = det_norm(p['s_cw']), det_norm(p['s_fcn'])
    assert d_cw < 1e-15 and d_fcn < 1e-15

    s30 = SID_DAY_S / (30.0 * YEAR_S)
    m30_p = abs(sos_transfer(+s30, p)[0]) * 1e20 * RAD_TO_MAS
    m30_r = abs(sos_transfer(-s30, p)[0]) * 1e20 * RAD_TO_MAS
    assert 24.0 < m30_p < 25.5 and 22.0 < m30_r < 23.5

    Hm_cw, _, _, Hchi_cw = sos_transfer(S_CW_REAL, p)
    G_1mas_chi = 1.0 / (abs(Hchi_cw) * RAD_TO_MAS)
    gain_cw = abs(Hm_cw / Hchi_cw)
    assert abs(gain_cw - 200.0) < 0.2

    m_mono, m_q100 = resonant_rms_mas(1e16, S_CW_REAL, 100.0, p, mode='PM')
    assert abs(m_q100 / m_mono - 1.0 / np.sqrt(2.0)) < 1e-5

    Hm_f, _, Hn_f, _ = sos_transfer(S_FCN_REAL, p)
    ratio_fcn = abs(Hn_f / Hm_f)
    P_cmb_MW = -A_F * (1.0 + A_F / A_M) * OMEGA_E * (2.4e-11)**2 * IM_K_CMB_OBS / 1e6
    assert abs(ratio_fcn - 430.21) < 0.1 and 7.5 < P_cmb_MW < 8.5

    print(f"  Free poles: T_CW = {1.0/S_CW_REAL * SID_DAY_S/SOL_DAY_S:.3f} sol d (det={d_cw:.1e}), T_FCN^CRF = {1.0/(1+S_FCN_REAL):.2f} sid d (det={d_fcn:.1e})")
    print(f"  Dumberry & Bloxham (30 yr, 1e20 Nm): prograde = {m30_p:.2f} mas, retrograde = {m30_r:.2f} mas")
    print(f"  Chandler wobble (Q=100): 1 mas |chi| = {G_1mas_chi:.3e} Nm, resonant gain = {gain_cw:.1f}x, Lor-conv ratio = {m_q100/m_mono:.6f}")
    print(f"  FCN peak (Q_TRF=20,000): |n/Gamma| = {abs(Hn_f)*RAD_TO_UAS:.3e} uas/(Nm), |n/m| = {ratio_fcn:.2f}, P_CMB = {P_cmb_MW:.2f} MW")
    print("  [PASS] Module 4 all assertions passed!\n")
    return p


# =============================================================================
# MODULE 5: Exact Analytic Wick-Theorem RMS, Computed Eigenmodes & 5-Band Synthesis
# =============================================================================
def cmb_admittance_unit(sigma_rad_s, G_cmb=1.0e8, delta_w=None):
    """Complex CMB EM stress admittance per T^2: Z_1 = Y_w / (1 + (Y_w/sigma_f)*gamma_f)."""
    lam = 1j * sigma_rad_s
    gamma_f = np.sqrt(lam / ETA_CORE)
    if np.real(gamma_f) < 0:
        gamma_f = -gamma_f
    if delta_w is None:
        Y_w = G_cmb
    else:
        sigma_w = G_cmb / delta_w
        gamma_w = np.sqrt(lam * MU0 * sigma_w)
        if np.real(gamma_w) < 0:
            gamma_w = -gamma_w
        arg = gamma_w * delta_w
        Y_w = (sigma_w / gamma_w) * np.tanh(arg) if abs(arg) < 50 else (sigma_w / gamma_w)
    return Y_w / (1.0 + (Y_w / SIGMA_F) * gamma_f)


def build_unit_legendre_cache(lB_max, cost):
    """Normalized P_{l,m}(cos t) with int_{-1}^1 P_{l,m}^2 d(cos t) = 2 (sphere mean 1)."""
    P = {}
    for l in range(1, lB_max + 1):
        for m in range(0, l + 1):
            c = np.sqrt((2 * l + 1) * factorial(l - m) / factorial(l + m))
            P[(l, m)] = c * lpmv(m, l, cost)
    return P


def analytic_wick_rms_torque(uth, uph, cost, wt, sigma_rad, lB_max, Br_nd_rms, P_cache,
                             G_cmb=1.0e8, delta_w=None, parity='ES'):
    """
    Exact deterministic analytical Wick-theorem ensemble-RMS equatorial EM torque (N m)
    for a wave with CMB surface flow (uth, uph) e^{i phi} (m/s) under Earth's dipole
    B_r^dip = 0.261 mT plus an isotropic white-spectrum non-dipole field l = 2..lB_max
    with total RMS Br_nd_rms (IGRF-14 / Rekier et al. 2025).
    Supports parity = 'ES', 'EA', or 'MIX' (orthogonal ES + EA sum in quadrature).
    """
    if parity == 'MIX':
        # Reflection theta -> pi - theta (cost -> -cost):
        #   ES: u_th(-c) = -u_th(c), u_ph(-c) = +u_ph(c)
        #   EA: u_th(-c) = +u_th(c), u_ph(-c) = -u_ph(c)
        # ES and EA torque kernels K_odd and K_even couple to orthogonal (odd vs even)
        # parity sectors of <B_r^2>_phi, whose Gaussian Wick cross-covariance vanishes identically!
        uth_es = 0.5 * (uth - uth[::-1]); uph_es = 0.5 * (uph + uph[::-1])
        uth_ea = 0.5 * (uth + uth[::-1]); uph_ea = 0.5 * (uph - uph[::-1])
        g_es = analytic_wick_rms_torque(uth_es, uph_es, cost, wt, sigma_rad, lB_max, Br_nd_rms, P_cache, G_cmb, delta_w, 'ES')
        g_ea = analytic_wick_rms_torque(uth_ea, uph_ea, cost, wt, sigma_rad, lB_max, Br_nd_rms, P_cache, G_cmb, delta_w, 'EA')
        return float(np.hypot(g_es, g_ea))

    Z1 = cmb_admittance_unit(sigma_rad, G_cmb=G_cmb, delta_w=delta_w)
    K = -1j * uth - cost * uph
    B1 = np.sqrt(3.0) * BR_DIP_IGRF14
    per_deg_var = (Br_nd_rms**2) / (lB_max - 1)
    sig2 = {l: per_deg_var / (2 * l + 1) for l in range(2, lB_max + 1)}

    def proj(f):
        return 2.0 * np.pi * np.sum(wt * f * K)

    if parity == 'ES':
        var_I = 0.0
        for l in range(2, lB_max + 1, 2):
            var_I += 4.0 * (B1**2) * sig2[l] * (abs(proj(cost * P_cache[(l, 0)]))**2)
        for m in range(0, lB_max):
            n_pol = 1.0 if m == 0 else 2.0
            l_start = max(2, m)
            evens = [l for l in range(l_start, lB_max + 1) if l % 2 == 0]
            odds = [l for l in range(l_start, lB_max + 1) if l % 2 == 1]
            if not evens or not odds:
                continue
            Pe = np.array([P_cache[(l, m)] for l in evens])
            Po = np.array([P_cache[(l, m)] for l in odds])
            I_eo = 2.0 * np.pi * ((Pe * (wt * K)[None, :]) @ Po.T)
            se = np.array([sig2[l] for l in evens])
            so = np.array([sig2[l] for l in odds])
            var_I += 4.0 * n_pol * float(np.sum((se[:, None] * so[None, :]) * (np.abs(I_eo)**2)))
        rms_I = np.sqrt(var_I)
    else:
        mean_I = proj((B1 * cost)**2 + (Br_nd_rms**2))
        var_I = 0.0
        for l in range(3, lB_max + 1, 2):
            var_I += 4.0 * (B1**2) * sig2[l] * (abs(proj(cost * P_cache[(l, 0)]))**2)
        for m in range(0, lB_max + 1):
            n_pol = 1.0 if m == 0 else 2.0
            l_start = max(2, m)
            for grp in ([l for l in range(l_start, lB_max + 1) if l % 2 == 0],
                        [l for l in range(l_start, lB_max + 1) if l % 2 == 1]):
                if not grp:
                    continue
                Pg = np.array([P_cache[(l, m)] for l in grp])
                I_gg = 2.0 * np.pi * ((Pg * (wt * K)[None, :]) @ Pg.T)
                sg = np.array([sig2[l] for l in grp])
                W_mat = 2.0 * np.outer(sg, sg)
                var_I += n_pol * float(np.sum(W_mat * (np.abs(I_gg)**2)))
        rms_I = np.sqrt(abs(mean_I)**2 + var_I)

    return (R_CORE**3) * abs(Z1) * rms_I


def viscous_torque_earth(uth, uph, cost, wt, sigma_rad, prograde=True):
    sgn_w = -1.0 if prograde else +1.0
    up, um = uth + 1j * uph, uth - 1j * uph
    lp = 1j * (sgn_w * sigma_rad + 2.0 * OMEGA_E * cost)
    lm = 1j * (sgn_w * sigma_rad - 2.0 * OMEGA_E * cost)
    qp = np.sqrt(lp / NU_CORE); qp = np.where(np.real(qp) >= 0, qp, -qp)
    qm = np.sqrt(lm / NU_CORE); qm = np.where(np.real(qm) >= 0, qm, -qm)
    tp, tm = -RHO_CORE * NU_CORE * qp * up, -RHO_CORE * NU_CORE * qm * um
    return (R_CORE**3) * abs(2.0 * np.pi * np.sum(wt * (-1j * 0.5 * (tp + tm) - cost * (-0.5j * (tp - tm)))))


def eval_eigenmode_surface(vec, meta, cost, wt, Y1, dY1):
    """Evaluate CMB horizontal flow (uth, uph), horizontal divergence R*div_H(u_h), and eigenmode b_r at r=1."""
    ops, N1 = meta['ops'], meta['N1']
    sint = np.sqrt(1.0 - cost**2)
    nt = len(cost)
    uth = np.zeros(nt, dtype=np.complex128)
    uph = np.zeros(nt, dtype=np.complex128)
    divh = np.zeros(nt, dtype=np.complex128)
    br = np.zeros(nt, dtype=np.complex128)
    for l in meta['lp_u']:
        U = vec[meta['off_U'] + meta['idx_U'][l] * N1 : meta['off_U'] + (meta['idx_U'][l] + 1) * N1]
        p = +1 if l % 2 == 0 else -1
        S = (ops[p]['D1'] @ U)[0] + U[0]
        uth += S * dY1[l]; uph += S * (1j * Y1[l] / sint)
        divh += -l * (l + 1) * S * Y1[l]
    for l in meta['lt_u']:
        V = vec[meta['off_V'] + meta['idx_V'][l] * N1 : meta['off_V'] + (meta['idx_V'][l] + 1) * N1]
        uth += V[0] * (1j * Y1[l] / sint); uph += -V[0] * dY1[l]
    for l in meta['lp_b']:
        F = vec[meta['off_F'] + meta['idx_F'][l] * N1 : meta['off_F'] + (meta['idx_F'][l] + 1) * N1]
        br += l * (l + 1) * F[0] * Y1[l]
    u_surf = float(np.sqrt(np.sum(wt * (np.abs(uth)**2 + np.abs(uph)**2))))
    br_surf = float(np.sqrt(np.sum(wt * np.abs(br)**2)))
    return uth, uph, divh, br, u_surf, br_surf


def spectral_tail_u_b(vec, meta):
    """Return spectral tail-to-peak energy ratios at l_max for velocity and magnetic field."""
    r, ops, w_r, N1 = meta['r'], meta['ops'], meta['w_r'], meta['N1']
    El_u, El_b = {}, {}
    for l in meta['lp_u']:
        U = vec[meta['off_U'] + meta['idx_U'][l] * N1 : meta['off_U'] + (meta['idx_U'][l] + 1) * N1]
        p = +1 if l % 2 == 0 else -1; L = l * (l + 1); Q = L * U / r; S = (ops[p]['D1'] @ U) + U / r
        El_u[l] = El_u.get(l, 0.0) + float((4 * np.pi / (2 * l + 1)) * np.sum(w_r * r**2 * (np.abs(Q)**2 + L * np.abs(S)**2)))
    for l in meta['lt_u']:
        V = vec[meta['off_V'] + meta['idx_V'][l] * N1 : meta['off_V'] + (meta['idx_V'][l] + 1) * N1]
        El_u[l] = El_u.get(l, 0.0) + float((4 * np.pi * l * (l + 1) / (2 * l + 1)) * np.sum(w_r * r**2 * np.abs(V)**2))
    for l in meta['lp_b']:
        F = vec[meta['off_F'] + meta['idx_F'][l] * N1 : meta['off_F'] + (meta['idx_F'][l] + 1) * N1]
        p = +1 if l % 2 == 0 else -1; L = l * (l + 1); Q = L * F / r; S = (ops[p]['D1'] @ F) + F / r
        El_b[l] = El_b.get(l, 0.0) + float((4 * np.pi / (2 * l + 1)) * np.sum(w_r * r**2 * (np.abs(Q)**2 + L * np.abs(S)**2)))
    for l in meta['lt_b']:
        G = vec[meta['off_G'] + meta['idx_G'][l] * N1 : meta['off_G'] + (meta['idx_G'][l] + 1) * N1]
        El_b[l] = El_b.get(l, 0.0) + float((4 * np.pi * l * (l + 1) / (2 * l + 1)) * np.sum(w_r * r**2 * np.abs(G)**2))
    tu = El_u[max(El_u)] / max(max(El_u.values()), 1e-30)
    tb = El_b[max(El_b)] / max(max(El_b.values()), 1e-30)
    return tu, tb


def induced_br_igrf_rms_nT(uth, uph, divh, cost, wt, sigma_rad, lB_max, Br_nd_rms):
    """
    Exact analytic ensemble-RMS frozen-flux induced CMB radial magnetic field b_{r,rms}^{CMB} (nT)
    from i*sigma*b_r = -div_H(u_h * B_{0r}) for a wave (uth, uph) e^{i phi} (m/s) with
    R*div_H(u_h) = divh (m/s) over Earth's dipole + isotropic white l=2..lB_max CMB field.
    """
    sint = np.sqrt(1.0 - cost**2)
    B1 = np.sqrt(3.0) * BR_DIP_IGRF14
    per_deg_var = (Br_nd_rms**2) / (lB_max - 1)
    grad_nd_var_each = 0.5 * per_deg_var * sum(l * (l + 1) for l in range(2, lB_max + 1))
    dip_term = np.abs(divh * (B1 * cost) + uth * (-B1 * sint))**2
    nd_term = (np.abs(divh)**2) * (Br_nd_rms**2) + (np.abs(uth)**2 + np.abs(uph)**2) * grad_nd_var_each
    ms_R_div = float(np.sum(wt * (dip_term + nd_term)))
    return (np.sqrt(ms_R_div) / (R_CORE * sigma_rad)) * 1e9


def toroidal_skin_torque_rms(vec, meta, u_surf, cost, wt, Y1, dY1, P_cache, sigma_rad, lB_max, Br_nd_rms, G_cmb=1e8):
    """RMS equatorial EM torque from the toroidal magnetic skin-layer gradient eta*(rhat x curl b_tor)_h at r=1."""
    sint = np.sqrt(1.0 - cost**2)
    nt = len(cost)
    ops, N1 = meta['ops'], meta['N1']
    rxcbG_th = np.zeros(nt, dtype=np.complex128); rxcbG_ph = np.zeros(nt, dtype=np.complex128)
    for l in meta['lt_b']:
        G = vec[meta['off_G'] + meta['idx_G'][l] * N1 : meta['off_G'] + (meta['idx_G'][l] + 1) * N1]
        p = +1 if l % 2 == 0 else -1
        S_G = (ops[p]['D1'] @ G)[0] + G[0]
        rxcbG_th += -(S_G * 1j * Y1[l] / sint)
        rxcbG_ph += +(S_G * dY1[l])
    b_sc = B0_REF * (U_GILLET_DIMLESS / u_surf)
    eG_th = (ETA_CORE / R_CORE) * b_sc * rxcbG_th
    eG_ph = (ETA_CORE / R_CORE) * b_sc * rxcbG_ph
    K_G = -1j * eG_th - cost * eG_ph
    B1 = np.sqrt(3.0) * BR_DIP_IGRF14
    Z1 = cmb_admittance_unit(sigma_rad, G_cmb=G_cmb)
    mean_I = 2.0 * np.pi * np.sum(wt * (B1 * cost) * K_G)
    per_deg = (Br_nd_rms**2) / (lB_max - 1)
    var_I = sum((per_deg / (2 * l + 1)) * abs(2.0 * np.pi * np.sum(wt * P_cache[(l, 0)] * K_G))**2 for l in range(2, lB_max + 1))
    return (R_CORE**3) * abs(Z1) * np.sqrt(abs(mean_I)**2 + var_I)


def solve_earth_mc_family(symm, ad, aq, lmax, N1, targets, cost, wt, Y1, dY1,
                          Lu=LU_EARTH, k_each=4, Q_min=0.7, TP_min=0.0, TP_max=500.0):
    A, B, meta = build_mhd_matrices(
        m=1, lmax=lmax, N1=N1, symm=symm,
        Ek=0.0, Em=LE_EARTH / Lu, Le=LE_EARTH,
        amp_dip=ad, amp_quad=aq, mantle='insulator'
    )
    modes = []
    L_so_unit = (8.0 * np.sqrt(2.0) * np.pi / 15.0) / np.sqrt(4.0 / 5.0)
    for w_tgt in targets:
        ev, vec = spla.eigs(A, k=k_each, M=B, sigma=1j * w_tgt, which='LM')
        for j in range(len(ev)):
            lam = ev[j]
            om, sig = float(lam.imag), float(lam.real)
            if om <= 0.01 or sig >= 0.0:
                continue
            if any(abs(lam - m0['lam']) / abs(lam) < 1e-3 for m0 in modes):
                continue
            vf = meta['P_expand'] @ vec[:, j]
            d = diagnose_mode(lam, vf, meta)
            Q = om / (2.0 * abs(sig))
            if Q < Q_min or d['TP'] < TP_min or d['TP'] > TP_max:
                continue
            tu, tb = spectral_tail_u_b(vf, meta)
            uth, uph, divh, br, us, brs = eval_eigenmode_surface(vf, meta, cost, wt, Y1, dY1)
            K = -1j * uth - cost * uph
            K_even = 0.5 * (K + K[::-1])
            ea_frac = float(np.sum(wt * np.abs(K_even)**2) / max(np.sum(wt * np.abs(K)**2), 1e-30))
            L_frac = abs(d['L_ang']) / (L_so_unit * max(d['u_rms_vol'], 1e-30))
            v1_s = 0.0
            if 1 in meta['idx_V']:
                V1 = vf[meta['off_V'] + meta['idx_V'][1] * N1 : meta['off_V'] + (meta['idx_V'][1] + 1) * N1]
                # int_{-1}^1 |nabla_H Y_1^1|^2 d(cos theta) = l(l+1)*2/(2l+1) = 4/3 (matching u_surf norm)
                v1_s = float(np.sqrt((4.0 / 3.0) * abs(V1[0])**2) / max(us, 1e-30))
            modes.append(dict(lam=lam, om=om, sig=sig, Q=Q,
                              T_yr=(2.0 * np.pi * TAU_ALFVEN / YEAR_S) / om,
                              d=d, vf=vf, meta=meta, tu=tu, tb=tb,
                              uth=uth, uph=uph, divh=divh, us=us, brs=brs,
                              ea_frac=ea_frac, L_frac=L_frac, v1_s=v1_s))
    return modes


def surf_flow_corr(u1_th, u1_ph, u2_th, u2_ph, wt):
    num = abs(np.sum(wt * (np.conj(u1_th) * u2_th + np.conj(u1_ph) * u2_ph)))
    d1 = np.sqrt(np.sum(wt * (np.abs(u1_th)**2 + np.abs(u1_ph)**2)))
    d2 = np.sqrt(np.sum(wt * (np.abs(u2_th)**2 + np.abs(u2_ph)**2)))
    return float(num / max(d1 * d2, 1e-30))


def verify_module5_earth_detectability(sos_nom):
    print("=" * 96)
    print("MODULE 5: EARTH-CORE EQUATORIAL TORQUES & 5-BAND POLAR MOTION SYNTHESIS (COMPUTED EIGENMODES)")
    print("=" * 96)
    sos_hiQ = build_sos_params(Q_cw=179.0, Q_fcn=Q_FCN_TRF)
    nt = 160
    cost, wt = np.polynomial.legendre.leggauss(nt)
    sint = np.sqrt(1.0 - cost**2)
    P_cache = build_unit_legendre_cache(50, cost)

    Y1, dY1 = {}, {}
    for l in range(1, 95):
        Y1[l], dY1[l] = kore_Y_dY(l, 1, cost)

    # 5b. Inviscid |m|=1 ES Columnar QG-I (Rossby) ladder across Intraseasonal & Chandler bands
    A, B, meta = build_mhd_matrices(m=1, lmax=64, N1=42, symm=+1, Ek=0.0, Em=0.0, Le=1.0, amp_dip=0.0, amp_quad=0.0)
    nh = meta['nh_red']
    r, ops, N1 = meta['r'], meta['ops'], meta['N1']
    all_es = []
    for sig_val, k_req in [(-0.18, 4), (-0.05, 8), (-0.012, 10), (-0.0028, 12)]:
        ev, vec = spla.eigs(A[:nh, :nh], k=k_req, M=B[:nh, :nh], sigma=1j * sig_val, which='LM')
        for j in range(len(ev)):
            w = float(np.imag(ev[j]))
            if -0.25 < w < -0.0018 and abs(np.real(ev[j])) < 1e-6:
                if any(abs(w - m0['w']) < 1e-5 for m0 in all_es):
                    continue
                vr = np.zeros(meta['ndof_red'], dtype=np.complex128); vr[:nh] = vec[:, j]
                vf = meta['P_expand'] @ vr
                d = diagnose_mode(ev[j], vf, meta)
                E_l = {l: (4 * np.pi * l * (l + 1) / (2 * l + 1)) * np.sum(meta['w_r'] * r**2 * np.abs(vf[meta['off_V'] + meta['idx_V'][l] * N1 : meta['off_V'] + (meta['idx_V'][l] + 1) * N1])**2) for l in meta['lt_u']}
                Et = sum(E_l.values()) + 1e-30
                lcut = max([l for l, e in E_l.items() if e / Et > 1e-4], default=0)
                w_est = 2.0 / (lcut * (lcut + 1)) if lcut >= 2 else 999.0
                if lcut >= 2 and 0.5 * w_est <= abs(w) <= 1.8 * w_est:
                    all_es.append(dict(lcut=lcut, w=w, vf=vf, d=d))

    rmap = {}
    for it in all_es:
        lc = it['lcut']
        if lc not in rmap or abs(it['w']) < abs(rmap[lc]['w']):
            rmap[lc] = it

    assert 2 in rmap and 28 in rmap
    print("\n  --- Band 1 & 2: Inviscid Prograde Columnar QG-I (Rossby) Ladder (u_surf = 0.22 mm/s) ---")
    print(f"  {'l_cut':>5} {'T_sol(d)':>8} {'u_s/u_v':>7} {'Q_g8':>6} {'Q_g9':>6} {'G13_g8(Nm)':>11} {'G30_g8(Nm)':>11} {'G30_g9(Nm)':>11} {'m13_g8(uas)':>12} {'m30_g8(uas)':>12} {'m30_g9(uas)':>12}")
    Br_tot_13 = np.sqrt(BR_DIP_IGRF14**2 + BR_ND_IGRF14**2)
    f_cw_cpy = 365.25 / T_CW_SOL_D
    _, _, _, Hchi_cw = sos_transfer(S_CW_REAL, sos_nom)

    for lcut in [2, 4, 6, 10, 14, 20, 26, 28, 30]:
        it = rmap[lcut]
        w_Om = abs(it['w']); sigma_r = w_Om * OMEGA_E
        T_sol = (1.0 / w_Om) * (SID_DAY_S / SOL_DAY_S)
        vf = it['vf']
        uth_r, uph_r, _, _, u_surf_r, _ = eval_eigenmode_surface(vf, meta, cost, wt, Y1, dY1)
        s2v = u_surf_r / it['d']['u_rms_vol']
        sc = U_GILLET_MS / u_surf_r
        uth, uph = uth_r * sc, uph_r * sc

        # Physical energy E_kin_J = (1/2)*rho * int |u_phys|^2 dV = rho * int |u_c|^2 dV (for m=1 u_phys = u_c e^{i psi} + c.c.)
        # Physical Ekman & CMB Ohmic power: P_phys = 2 * Re int tau_c . u_c^* dS, so amplitude decay rate gamma = P_phys / (2*E_kin_J)
        E_kin_J = RHO_CORE * (R_CORE**3) * it['d']['E_kin'] * (sc**2)
        u_p, u_m = uth + 1j * uph, uth - 1j * uph
        P_Ek = RHO_CORE * (R_CORE**2) * (2 * np.pi) * np.sqrt(NU_CORE / 2.0) * np.sum(
            wt * (np.sqrt(np.abs(-sigma_r + 2 * OMEGA_E * cost)) * np.abs(u_p)**2 + np.sqrt(np.abs(-sigma_r - 2 * OMEGA_E * cost)) * np.abs(u_m)**2))
        f_mag = min(1.0, (0.5 * lcut / (TAU_ALFVEN * sigma_r))**2)
        g_int = (ETA_CORE / R_CORE**2) * (lcut**2) * f_mag
        g_ek = P_Ek / (2.0 * E_kin_J)
        u2_int = np.sum(wt * (np.abs(uth)**2 + np.abs(uph)**2))
        P_em8 = 2.0 * R_CORE**2 * 2 * np.pi * np.real(cmb_admittance_unit(sigma_r, 1e8)) * Br_tot_13**2 * u2_int
        P_em9 = 2.0 * R_CORE**2 * 2 * np.pi * np.real(cmb_admittance_unit(sigma_r, 1e9)) * Br_tot_13**2 * u2_int
        Q8 = sigma_r / (2.0 * (g_ek + g_int + P_em8 / (2.0 * E_kin_J)))
        Q9 = sigma_r / (2.0 * (g_ek + g_int + P_em9 / (2.0 * E_kin_J)))

        G13_8 = analytic_wick_rms_torque(uth, uph, cost, wt, sigma_r, 13, BR_ND_IGRF14, P_cache, G_cmb=1e8, parity='ES')
        G30_8 = analytic_wick_rms_torque(uth, uph, cost, wt, sigma_r, 30, BR_ND_WHITE30, P_cache, G_cmb=1e8, parity='ES')
        G30_9 = analytic_wick_rms_torque(uth, uph, cost, wt, sigma_r, 30, BR_ND_WHITE30, P_cache, G_cmb=1e9, parity='ES')
        _, m13_8 = resonant_rms_mas(G13_8, +w_Om, Q8, sos_nom, mode='PM')
        _, m30_8 = resonant_rms_mas(G30_8, +w_Om, Q8, sos_nom, mode='PM')
        _, m30_9 = resonant_rms_mas(G30_9, +w_Om, Q9, sos_nom, mode='PM')
        print(f"  {lcut:5d} {T_sol:8.2f} {s2v:7.2f} {Q8:6.1f} {Q9:6.1f} {G13_8:11.3e} {G30_8:11.3e} {G30_9:11.3e} {m13_8*1e3:12.2f} {m30_8*1e3:12.2f} {m30_9*1e3:12.2f}")
        if lcut == 28:
            assert abs(T_sol - 433.48) < 0.2 and m30_9 * 1e3 < 500.0
            chi_30_9 = abs(Hchi_cw) * G30_9 * RAD_TO_MAS
            S_chi_30_9 = (2.0 * Q9 / (np.pi * f_cw_cpy)) * (chi_30_9**2)
            _, m30_9_hiQ = resonant_rms_mas(G30_9, +w_Om, Q9, sos_hiQ, mode='PM')
            G50_9 = analytic_wick_rms_torque(uth, uph, cost, wt, sigma_r, 50, BR_ND_WHITE50, P_cache, G_cmb=1e9, parity='ES')
            _, m50_9 = resonant_rms_mas(G50_9, +w_Om, Q9, sos_nom, mode='PM')
            print(f"    -> Chandler l=28 (T={T_sol:.2f} d): G30_g9={G30_9:.3e} Nm, S_chi(G=1e9,l<=30) = {S_chi_30_9:.2e} mas^2/cpy (obs CW req: 15-25); "
                  f"m_rms(Q_CW=179) = {m30_9_hiQ*1e3:.1f} uas; white l<=50 (G=1e9): {m50_9*1e3:.1f} uas")

    # 5c. Band 3 & 4: COMPUTED, CONVERGED |m|=1 QG-MC & Slow-MC Eigenmodes at Earth Le=1.406e-4, Lu=1e5!
    print("\n  --- Band 3 & 4: Computed & Converged |m|=1 QG-MC and Slow-MC Eigenmodes (Le=1.406e-4, Lu=10^5) ---")
    ratio_v1_g8 = (1.0e8 * Br_tot_13**2 * R_CORE**4) / (A_F * OMEGA_E)
    print(f"  Angular-momentum volume-moment bound for slow modes (|sigma|<<Omega): |L_perp|/L_so ~ G*Br^2*R^4/(A_f*Omega) = {ratio_v1_g8:.2e} (G=1e8 S), {10*ratio_v1_g8:.2e} (G=1e9 S)")
    print("  (Note: constrains volume integral int r^3 V_{1,1} dr ~ 0, while non-rigid radial shear allows finite surface V_{1,1}(1) in EA slow MC modes.)")
    assert ratio_v1_g8 < 1e-5

    def evaluate_converged_family(fam_label, symm, ad, aq, res_lo, res_hi, targets, parity_str,
                                  Lu=LU_EARTH, k_each=4, Q_min=0.7, TP_min=0.0, TP_max=500.0,
                                  dom_max_pct=3.5, corr_min=0.90, max_modes=6):
        m_lo = solve_earth_mc_family(symm, ad, aq, res_lo[0], res_lo[1], targets, cost, wt, Y1, dY1,
                                     Lu=Lu, k_each=k_each, Q_min=Q_min, TP_min=TP_min, TP_max=TP_max)
        m_hi = solve_earth_mc_family(symm, ad, aq, res_hi[0], res_hi[1], targets, cost, wt, Y1, dY1,
                                     Lu=Lu, k_each=k_each, Q_min=Q_min, TP_min=TP_min, TP_max=TP_max)
        print(f"\n  [{fam_label} | res {res_lo[0]}x{res_lo[1]} -> {res_hi[0]}x{res_hi[1]} | Lu={Lu:.0e}]")
        print(f"  {'T(yr)':>6} {'om':>7} {'dom%':>5} {'corr':>6} {'Q':>5} {'Ek/Em':>8} {'T/P':>5} {'tailU':>7} {'|L|/Lso':>8} {'ea%':>4} {'v1s/u':>5} "
              f"{'G13_8(u)':>9} {'G30_9(u)':>9} {'m8_mo/lo':>11} {'m9_mo/lo':>11} {'brEig':>6} {'brIGRF':>7} {'G8@60e':>8} {'G8@60i':>8} {'G9@60e':>8} {'G9@60i':>8}")
        converged = []
        for mh in sorted(m_hi, key=lambda x: x['T_yr']):
            ml = min(m_lo, key=lambda x: abs(x['lam'] - mh['lam']))
            dom_pct = 100.0 * abs(mh['om'] - ml['om']) / mh['om']
            c_u = surf_flow_corr(ml['uth'], ml['uph'], mh['uth'], mh['uph'], wt)
            if dom_pct <= dom_max_pct and c_u >= corr_min:
                sig_r = mh['om'] / TAU_ALFVEN
                s_m = -sig_r / OMEGA_E
                sc_u = U_GILLET_MS / mh['us']
                uth_u, uph_u, divh_u = mh['uth'] * sc_u, mh['uph'] * sc_u, mh['divh'] * sc_u

                G13_8 = analytic_wick_rms_torque(uth_u, uph_u, cost, wt, sig_r, 13, BR_ND_IGRF14, P_cache, 1e8, parity=parity_str)
                G30_8 = analytic_wick_rms_torque(uth_u, uph_u, cost, wt, sig_r, 30, BR_ND_WHITE30, P_cache, 1e8, parity=parity_str)
                G30_9 = analytic_wick_rms_torque(uth_u, uph_u, cost, wt, sig_r, 30, BR_ND_WHITE30, P_cache, 1e9, parity=parity_str)
                G_nu = viscous_torque_earth(uth_u, uph_u, cost, wt, sig_r, prograde=False)

                m8_mo, m8_lo = resonant_rms_mas(G13_8, s_m, mh['Q'], sos_nom, mode='PM')
                m9_mo, m9_lo = resonant_rms_mas(G30_9, s_m, mh['Q'], sos_nom, mode='PM')
                m8_mo *= 1e3; m8_lo *= 1e3; m9_mo *= 1e3; m9_lo *= 1e3

                br_eig_nT = mh['brs'] * (U_GILLET_DIMLESS / mh['us']) * B0_REF * 1e9
                br_igrf_nT = induced_br_igrf_rms_nT(uth_u, uph_u, divh_u, cost, wt, sig_r, 13, BR_ND_IGRF14)

                G8_60e = G13_8 * (60.0 / br_eig_nT)
                G8_60i = G13_8 * (60.0 / br_igrf_nT)
                G9_60e = G30_9 * (60.0 / br_eig_nT)
                G9_60i = G30_9 * (60.0 / br_igrf_nT)

                print(f"  {mh['T_yr']:6.2f} {mh['om']:7.4f} {dom_pct:5.2f} {c_u:6.4f} {mh['Q']:5.1f} {mh['d']['E_kin']/mh['d']['E_mag']:8.2e} {mh['d']['TP']:5.1f} {mh['tu']:7.1e} {mh['L_frac']:8.1e} {100*mh['ea_frac']:4.0f} {mh['v1_s']:5.2f} "
                      f"{G13_8:9.2e} {G30_9:9.2e} {m8_mo:5.1f}/{m8_lo:<5.1f} {m9_mo:5.1f}/{m9_lo:<5.1f} {br_eig_nT:6.0f} {br_igrf_nT:7.0f} {G8_60e:8.2e} {G8_60i:8.2e} {G9_60e:8.2e} {G9_60i:8.2e}")
                converged.append(dict(mh=mh, dom_pct=dom_pct, corr=c_u,
                                      G13_8=G13_8, G30_8=G30_8, G30_9=G30_9, G_nu=G_nu,
                                      m8_mo=m8_mo, m8_lo=m8_lo, m9_mo=m9_mo, m9_lo=m9_lo,
                                      br_eig_nT=br_eig_nT, br_igrf_nT=br_igrf_nT,
                                      G8_60e=G8_60e, G8_60i=G8_60i, G9_60e=G9_60e, G9_60i=G9_60i))
        assert len(converged) >= 2, f"Expected >=2 converged modes in {fam_label}, got {len(converged)}"
        return converged[:max_modes]

    # (i) Pure-ES Columnar QG-MC eigenmodes in Seuren's reference Luo_S2 (Lu=1e5, 72x44 -> 88x50)
    conv_s2_es = evaluate_converged_family(
        "Luo_S2 ES Columnar QG-MC", symm=+1, ad=0.0, aq=1.0,
        res_lo=(72, 44), res_hi=(88, 50), targets=(0.36, 0.57, 1.22, 2.62, 4.70),
        parity_str='ES', Lu=LU_EARTH, k_each=4, Q_min=3.0, TP_min=5.0, dom_max_pct=3.0, corr_min=0.97, max_modes=8
    )

    # (ii) Natively Mixed-Parity Columnar QG-MC eigenmodes in 0.8 Luo_S1 + 0.6 Luo_S2 (symm=0, Lu=1e5, 40x32 -> 48x36)
    conv_mix = evaluate_converged_family(
        "Mixed 0.8 Dip + 0.6 Quad (symm=0) QG-MC", symm=0, ad=0.8, aq=0.6,
        res_lo=(40, 32), res_hi=(48, 36), targets=(0.55, 1.30, 2.35, 3.60),
        parity_str='MIX', Lu=LU_EARTH, k_each=4, Q_min=3.0, TP_min=5.0, dom_max_pct=3.0, corr_min=0.93, max_modes=6
    )

    # (iii) Converged 3D Non-Columnar EA Slow MC eigenmodes in Luo_S1 (Lu=1e5, 52x40 -> 64x48) & Luo_S2 (44x34 -> 56x42)
    conv_s1_ea = evaluate_converged_family(
        "Luo_S1 3D EA Slow MC", symm=-1, ad=1.0, aq=0.0,
        res_lo=(52, 40), res_hi=(64, 48), targets=(0.08, 0.16, 0.175),
        parity_str='EA', Lu=LU_EARTH, k_each=4, Q_min=1.0, TP_min=0.2, TP_max=5.0, dom_max_pct=0.5, corr_min=0.98, max_modes=10
    )
    conv_s2_ea = evaluate_converged_family(
        "Luo_S2 3D EA Slow MC", symm=-1, ad=0.0, aq=1.0,
        res_lo=(44, 34), res_hi=(56, 42), targets=(0.03, 0.045),
        parity_str='EA', Lu=LU_EARTH, k_each=5, Q_min=0.7, TP_min=0.2, TP_max=5.0, dom_max_pct=2.0, corr_min=0.90, max_modes=4
    )

    # Verify all computed QG-MC and Slow-MC polar-motion amplitudes stay well below AAM+OAM+HAM residuals!
    for c in conv_s2_es:
        assert c['G_nu'] < 1.0  # ES viscous torque vanishes identically!
        assert c['m9_lo'] < 200.0  # << 2,000-5,000 uas residual floor
    for c in conv_mix:
        assert c['m9_lo'] < 1200.0  # well below 2,000-10,000 uas residual floor
    for c in conv_s1_ea + conv_s2_ea:
        assert c['mh']['L_frac'] < 1e-6  # angular momentum volume integral suppressed!
        assert c['G_nu'] < 3e15          # viscous torque at Ek=1e-15 <= ~10^15 N m even at extreme u=0.22 mm/s!
        # At realistic centennial geomagnetic amplitude b_r = 1,000 nT (1 uT), PM is tiny (<10 uas even at G=1e9 S)!
        m9_1uT_eig = c['m9_lo'] * (1000.0 / c['br_eig_nT'])
        m9_1uT_igrf = c['m9_lo'] * (1000.0 / c['br_igrf_nT'])
        assert m9_1uT_eig < 12.0 and m9_1uT_igrf < 12.0

    # Print explicit common-amplitude 60 nT comparison summary for QG-MC & EA Slow MC
    print("\n  --- Common-Amplitude 60 nT Comparison vs Seuren et al.'s 1e15 N m (Eigenmode b_r & Frozen-Flux IGRF-14 b_r) ---")
    for fam_name, lst in [("Luo_S2 ES QG-MC (interannual 3-10 yr)", [c for c in conv_s2_es if c['mh']['T_yr'] < 10.0]),
                          ("Luo_S2 ES QG-MC (decadal 10-60 yr)   ", [c for c in conv_s2_es if c['mh']['T_yr'] >= 10.0]),
                          ("Mixed QG-MC     (interannual 3-10 yr)", [c for c in conv_mix if c['mh']['T_yr'] < 10.0]),
                          ("Mixed QG-MC     (decadal 10-60 yr)   ", [c for c in conv_mix if c['mh']['T_yr'] >= 10.0])]:
        u60e = [U_GILLET_MS * 1e3 * (60.0 / c['br_eig_nT']) for c in lst]
        u60i = [U_GILLET_MS * 1e3 * (60.0 / c['br_igrf_nT']) for c in lst]
        g8e = [c['G8_60e'] for c in lst]; g8i = [c['G8_60i'] for c in lst]
        g9e = [c['G9_60e'] for c in lst]; g9i = [c['G9_60i'] for c in lst]
        m8e = [c['m8_lo'] * (60.0 / c['br_eig_nT']) for c in lst]
        m9e = [c['m9_lo'] * (60.0 / c['br_eig_nT']) for c in lst]
        m8i = [c['m8_lo'] * (60.0 / c['br_igrf_nT']) for c in lst]
        m9i = [c['m9_lo'] * (60.0 / c['br_igrf_nT']) for c in lst]
        print(f"  {fam_name}:")
        print(f"    @60nT(eig) : u_s={min(u60e):.4f}-{max(u60e):.4f} mm/s | G8={min(g8e):.2e}-{max(g8e):.2e} ({min(g8e)/1e15:.2f}-{max(g8e)/1e15:.2f}x 1e15) | G9={min(g9e):.2e}-{max(g9e):.2e} ({min(g9e)/1e15:.1f}-{max(g9e)/1e15:.1f}x) | PM(Lor)={min(m8e):.2f}-{max(m8e):.2f} / {min(m9e):.1f}-{max(m9e):.1f} uas")
        print(f"    @60nT(IGRF): u_s={min(u60i):.4f}-{max(u60i):.4f} mm/s | G8={min(g8i):.2e}-{max(g8i):.2e} ({min(g8i)/1e15:.3f}-{max(g8i)/1e15:.3f}x 1e15) | G9={min(g9i):.2e}-{max(g9i):.2e} ({min(g9i)/1e15:.2f}-{max(g9i)/1e15:.2f}x) | PM(Lor)={min(m8i):.3f}-{max(m8i):.3f} / {min(m9i):.2f}-{max(m9i):.2f} uas")

    # Print explicit EA slow MC centennial geomagnetic (60 nT and 1,000 nT) & viscous-torque summary
    print("\n  --- Computed EA Slow MC at Realistic Geomagnetic Amplitudes (60 nT & 1,000 nT) & Ek=1e-15 Viscous Torque ---")
    for lbl, lst in [("Luo_S1 EA", conv_s1_ea), ("Luo_S2 EA", conv_s2_ea)]:
        g_nu_all = [c['G_nu'] for c in lst]
        g_nu_60 = [c['G_nu'] * (60.0 / c['br_eig_nT']) for c in lst] + [c['G_nu'] * (60.0 / c['br_igrf_nT']) for c in lst]
        g_nu_1k = [c['G_nu'] * (1000.0 / c['br_eig_nT']) for c in lst] + [c['G_nu'] * (1000.0 / c['br_igrf_nT']) for c in lst]
        g8_60_all = [c['G8_60e'] for c in lst] + [c['G8_60i'] for c in lst]
        g9_60_all = [c['G9_60e'] for c in lst] + [c['G9_60i'] for c in lst]
        g8_1k_all = [c['G13_8'] * (1000.0 / c['br_eig_nT']) for c in lst] + [c['G13_8'] * (1000.0 / c['br_igrf_nT']) for c in lst]
        g9_1k_all = [c['G30_9'] * (1000.0 / c['br_eig_nT']) for c in lst] + [c['G30_9'] * (1000.0 / c['br_igrf_nT']) for c in lst]
        m8_60_all = [c['m8_lo'] * (60.0 / c['br_eig_nT']) for c in lst] + [c['m8_lo'] * (60.0 / c['br_igrf_nT']) for c in lst]
        m9_60_all = [c['m9_lo'] * (60.0 / c['br_eig_nT']) for c in lst] + [c['m9_lo'] * (60.0 / c['br_igrf_nT']) for c in lst]
        m8_1k_all = [c['m8_lo'] * (1000.0 / c['br_eig_nT']) for c in lst] + [c['m8_lo'] * (1000.0 / c['br_igrf_nT']) for c in lst]
        m9_1k_all = [c['m9_lo'] * (1000.0 / c['br_eig_nT']) for c in lst] + [c['m9_lo'] * (1000.0 / c['br_igrf_nT']) for c in lst]
        print(f"  {lbl} (all {len(lst)} modes): G_nu(Ek-15, u=0.22)={min(g_nu_all):.2e}-{max(g_nu_all):.2e} Nm | @60nT<={max(g_nu_60):.2e}, @1000nT<={max(g_nu_1k):.2e} Nm")
        print(f"    @60nT  (e/i): G8={min(g8_60_all):.2e}-{max(g8_60_all):.2e}, G9={min(g9_60_all):.2e}-{max(g9_60_all):.2e} Nm | m8={min(m8_60_all):.4f}-{max(m8_60_all):.4f}, m9={min(m9_60_all):.4f}-{max(m9_60_all):.4f} uas")
        print(f"    @1000nT(e/i): G8={min(g8_1k_all):.2e}-{max(g8_1k_all):.2e}, G9={min(g9_1k_all):.2e}-{max(g9_1k_all):.2e} Nm | m8={min(m8_1k_all):.3f}-{max(m8_1k_all):.3f}, m9={min(m9_1k_all):.2f}-{max(m9_1k_all):.2f} uas")

    # Toroidal magnetic skin-layer EMF check on computed 7.44 yr & 33.95 yr Luo_S2 ES QG-MC modes
    print("\n  --- Toroidal Magnetic Skin-Layer Diffusive EMF Check (eta * rhat x curl b_tor at r=1, G=1e8 S) ---")
    for c in conv_s2_es:
        if 7.0 < c['mh']['T_yr'] < 8.0 or 32.0 < c['mh']['T_yr'] < 36.0:
            sig_r = c['mh']['om'] / TAU_ALFVEN
            G_tor = toroidal_skin_torque_rms(c['mh']['vf'], c['mh']['meta'], c['mh']['us'], cost, wt, Y1, dY1, P_cache, sig_r, 13, BR_ND_IGRF14, G_cmb=1e8)
            print(f"  Luo_S2 ES QG-MC T={c['mh']['T_yr']:.2f} yr: motional G13_8={c['G13_8']:.2e} Nm, toroidal skin-layer G_tor={G_tor:.2e} Nm (O(1) factor, leaves verdict unchanged)")

    # 5a. Cross-check analytic Wick-theorem RMS against 200-realization Monte Carlo directly on computed 7.44 yr QG-MC mode!
    c7 = min(conv_s2_es, key=lambda x: abs(x['mh']['T_yr'] - 7.44))
    sc7 = U_GILLET_MS / c7['mh']['us']
    uth7, uph7 = c7['mh']['uth'] * sc7, c7['mh']['uph'] * sc7
    sig7 = c7['mh']['om'] / TAU_ALFVEN
    G_wick_7 = c7['G13_8']
    rng = np.random.default_rng(12345)
    B1 = np.sqrt(3.0) * BR_DIP_IGRF14
    K7 = -1j * uth7 - cost * uph7
    Z1_7 = cmb_admittance_unit(sig7, G_cmb=1e8)
    mc_sq = []
    for _ in range(200):
        B0 = (B1 * cost).copy()
        Am = {mm: np.zeros(nt) for mm in range(1, 14)}
        Bm = {mm: np.zeros(nt) for mm in range(1, 14)}
        for l in range(2, 14):
            sc_g = np.sqrt((BR_ND_IGRF14**2 / 12.0) / (2 * l + 1))
            B0 += rng.normal(0.0, sc_g) * P_cache[(l, 0)]
            for mm in range(1, l + 1):
                Am[mm] += rng.normal(0.0, sc_g) * P_cache[(l, mm)]
                Bm[mm] += rng.normal(0.0, sc_g) * P_cache[(l, mm)]
        b2 = B0**2 + sum(Am[mm]**2 + Bm[mm]**2 for mm in range(1, 14))
        mc_sq.append(((R_CORE**3) * abs(Z1_7) * abs(2.0 * np.pi * np.sum(wt * b2 * K7)))**2)
    G_mc_7 = np.sqrt(np.mean(mc_sq))
    rel_wick = abs(G_wick_7 - G_mc_7) / G_wick_7
    assert rel_wick < 0.15, f"Wick vs MC mismatch: {rel_wick}"
    print(f"\n  Wick-theorem RMS vs 200-run MC cross-check (computed QG-MC T={c7['mh']['T_yr']:.2f} yr, IGRF-14): "
          f"Wick={G_wick_7:.3e} Nm, MC={G_mc_7:.3e} Nm (diff={100*rel_wick:.1f}%)")

    # 5d. Band 5: Converged retrograde near-diurnal 3D EA inertial modes around FCN (s_FCN = -1.002324)
    print("\n  --- Band 5: Converged Retrograde Near-Diurnal 3D EA Inertial Modes (u_surf = 0.22 mm/s) ---")
    A_ea, B_ea, meta_ea = build_mhd_matrices(m=1, lmax=36, N1=28, symm=-1, Ek=0.0, Em=0.0, Le=1.0, amp_dip=0.0, amp_quad=0.0)
    nh_ea = meta_ea['nh_red']
    ev_ea, vec_ea = spla.eigs(A_ea[:nh_ea, :nh_ea], k=14, M=B_ea[:nh_ea, :nh_ea], sigma=1.015j, which='LM')
    L_so_unit = (8 * np.sqrt(2) * np.pi / 15) / np.sqrt(4 / 5)
    ea_conv = []
    for j in range(len(ev_ea)):
        ws = float(np.imag(ev_ea[j]))
        if abs(np.real(ev_ea[j])) < 1e-5 and 1.005 < ws < 1.04:
            vr = np.zeros(meta_ea['ndof_red'], dtype=np.complex128); vr[:nh_ea] = vec_ea[:, j]
            vf = meta_ea['P_expand'] @ vr
            d = diagnose_mode(ev_ea[j], vf, meta_ea)
            L_frac = abs(d['L_ang']) / (L_so_unit * d['u_rms_vol'])
            if L_frac < 1e-9:
                ea_conv.append((ws, vf, L_frac))
    ea_conv.sort(key=lambda x: x[0])
    print(f"  {'s_PM (cpsd)':>11} {'|s-s_FCN|':>10} {'|L|/L_so':>10} {'G13_g8(Nm)':>11} {'G13_g9(Nm)':>11} {'PM_g8(uas)':>11} {'PM_g9(uas)':>11} {'CPO_g8(uas)':>12} {'CPO_g9(uas)':>12}")
    for ws, vf, lf in ea_conv[:4]:
        uth_r, uph_r, _, _, us_r, _ = eval_eigenmode_surface(vf, meta_ea, cost, wt, Y1, dY1)
        sc = U_GILLET_MS / us_r
        uth, uph = uth_r * sc, uph_r * sc
        G13_8 = analytic_wick_rms_torque(uth, uph, cost, wt, ws * OMEGA_E, 13, BR_ND_IGRF14, P_cache, G_cmb=1e8, parity='EA')
        G13_9 = analytic_wick_rms_torque(uth, uph, cost, wt, ws * OMEGA_E, 13, BR_ND_IGRF14, P_cache, G_cmb=1e9, parity='EA')
        Hm, _, Hn, _ = sos_transfer(-ws, sos_nom)
        pm8 = abs(Hm) * G13_8 * RAD_TO_UAS
        pm9 = abs(Hm) * G13_9 * RAD_TO_UAS
        cpo8 = abs(Hn) * G13_8 * RAD_TO_UAS
        cpo9 = abs(Hn) * G13_9 * RAD_TO_UAS
        assert pm8 < 1.0 and pm9 < 1.0 and cpo9 < 25.0
        print(f"  {-ws:11.6f} {abs(-ws - S_FCN_REAL):10.5f} {lf:10.2e} {G13_8:11.3e} {G13_9:11.3e} {pm8:11.4f} {pm9:11.4f} {cpo8:12.2f} {cpo9:12.2f}")

    # 5e. Thick-mantle finite skin-depth attenuation factors & topographic scale check
    print("\n  --- Thick-Mantle Finite Skin-Depth Factors (relative to thin-wall G = Delta * sigma_W) ---")
    for flbl, Ts in [('7 yr (QG-MC)', 7.0 * YEAR_S), ('433 d (CW)  ', 433.0 * SOL_DAY_S), ('1 d (FCN)   ', SID_DAY_S)]:
        sr = 2.0 * np.pi / Ts
        z8_t = abs(cmb_admittance_unit(sr, 1e8, None))
        z8_10 = abs(cmb_admittance_unit(sr, 1e8, 1e4))
        z9_t = abs(cmb_admittance_unit(sr, 1e9, None))
        z9_10 = abs(cmb_admittance_unit(sr, 1e9, 1e4))
        z9_100 = abs(cmb_admittance_unit(sr, 1e9, 1e5))
        print(f"  {flbl}: G=1e8 (10km/thin={z8_10/z8_t:.2f}x) | G=1e9 (thin/1e8={z9_t/z8_t:.2f}x, 10km/thin={z9_10/z9_t:.2f}x, 100km/thin={z9_100/z9_t:.2f}x)")

    G_topo_raw = 2.0 * RHO_CORE * OMEGA_E * (R_CORE**3) * U_GILLET_MS * 1.0e3 / 2.0
    print(f"  Non-hydrostatic CMB topography raw geostrophic scale (h=1 km, l=2, u=0.22mm/s, pre-cancellation): {G_topo_raw:.2e} N m")
    print("  [PASS] Module 5 all assertions passed!\n")


def main():
    t0 = time.time()
    verify_module1_symmetry_and_audit()
    verify_module2_2d_mhd_solver()
    verify_module3_eh_bl_validation()
    sos_nom = verify_module4_sos_transfer()
    verify_module5_earth_detectability(sos_nom)
    print("=" * 96)
    print(f"ALL 5 VERIFICATION MODULES PASSED CLEANLY in {time.time() - t0:.1f}s!")
    print("=" * 96)


if __name__ == '__main__':
    main()
