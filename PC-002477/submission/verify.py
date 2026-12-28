#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-002477:
Complete dynamical stabilization of the string dilaton and compact extra dimensions
compatible with Equivalence Principle bounds.

Uses only Python stdlib (decimal, math, sys), numpy, and scipy. No network access.
Reproduces and verifies:
  1. Exact 120-digit 4D N=1 SUGRA scalar potential V_F(S, T1, T6, T7) + winding 1-loop
     + higher-derivative F^4 + uplift on the explicit K3-fibred CY3 orientifold
     Polytope #1206 (h^{1,1}=4 -> 3 after D-term, h^{2,1}=98, chi=-188; arXiv:1709.01518,
     arXiv:2606.19440), including full 4x4 canonical mass-eigenstate diagonalization.
  2. Audit of the three published ADD/Dark Dimension benchmarks of arXiv:2606.19440
     (Table 4): Kähler-cone & divisor-positivity violations (tau7 < 2*tau1, tau2 < 0),
     exact Kähler-cone-repaired spectra, uplift robustness (anti-D3, F-term, T-brane),
     and confrontation with Eot-Wash 1/r^2 (arXiv:2002.11761), MICROSCOPE 2022
     (arXiv:2209.15487), Eot-Wash WEP (arXiv:1207.2442), Cassini PPN, and Filzinger-2023
     atomic clock bounds (arXiv:2301.03433, arXiv:2410.07281) across visible-sector
     embeddings (D7 on D2, D7 on D7, sequestered D3 at singularity with fixed v/M_P
     and universal Weyl v ~ M_s).
  3. Explicit controlled, tachyon-free, Kähler-cone-valid, EP-safe & BBN-safe vacua
     on Polytope #1206, plus sharp volume-scan viability boundaries V_crit.
  4. Quantitative EP/fifth-force audit of the 5 KKLT candidate dS vacua of
     arXiv:2406.13751.
  5. Full Standard-Model radiation + matter + Lambda cosmological integration of the
     Damour-Polyakov least-coupling attractor (arXiv:hep-th/9401069, arXiv:2601.20156),
     establishing the critical-damping window vs large-kappa WKB friction plateau and
     the 34-order-of-magnitude Geometric-Attractor Exclusion Gap when a stabilized
     geometric potential competes with least-coupling relaxation.
"""

import sys
import warnings
from decimal import Decimal, getcontext
import numpy as np
from scipy.optimize import root, brentq
from scipy.integrate import solve_ivp, quad

getcontext().prec = 120

# =============================================================================
# 1. Fundamental Constants and Published Experimental Bounds
# =============================================================================
M_P_GeV = 2.43536e18          # Reduced Planck mass (8 pi G)^(-1/2) [GeV]
hbar_c_eV_m = 1.973269804e-7  # hbar * c [eV * m]
eV_per_GeV = 1.0e9
alpha_em_0 = 1.0 / 137.035999084
alpha_s_MZ = 0.1180
M_Z_GeV = 91.1876
m_top_GeV = 172.7

# Cosmological parameters (Planck 2018 / Uzan 2025 arXiv:2410.07281)
h0 = 0.674
H0_yr = h0 / 9.78e9           # 6.8916e-11 yr^-1
H0_eV = 1.4378e-33            # H0 [eV]
Omega_m0 = 0.315
Omega_L0 = 0.685
Omega_r0 = 9.15e-5
T0_GeV = 2.3486e-13           # 2.7255 K [GeV]
Lambda_obs_Mp4 = 7.3e-121     # Observed dark energy density / M_P^4
rho_DM_eV4 = 3.072e-6         # 0.4 GeV/cm^3 in natural eV^4 units

# Experimental bounds (2-sigma / 95% CL from primary opened sources)
ETA_MIC_2SIG = 5.5e-15        # MICROSCOPE final (2209.15487): (-1.5 +- 2.75)e-15
ETA_EW_BeTi_2SIG = 3.9e-13    # Eot-Wash WEP (1207.2442): (0.3 +- 1.8)e-13
CASSINI_2SIG = 6.7e-5         # Cassini |gamma - 1| (2410.07281): (2.1 +- 2.3)e-5
CLOCK_ADOT_2SIG = 6.8e-19     # Filzinger 2023 (2301.03433): (1.8 +- 2.5)e-19 yr^-1
LEE2020_RMIN_M = 52.0e-6      # Eot-Wash minimum separation 52 um (2002.11761)
LEE2020_LAM_1 = 38.6e-6       # Eot-Wash 95% CL limit lam < 38.6 um at alpha = 1
F52_LEE2020_REF = (1.0 + LEE2020_RMIN_M / LEE2020_LAM_1) * np.exp(-LEE2020_RMIN_M / LEE2020_LAM_1)

# Earth / MICROSCOPE / Eot-Wash geometry (1712.00483, 1807.04512, 2209.15487)
R_E_m = 6.371e6
R_core_m = 3.480e6
h_MIC_m = 7.10e5
r_MIC_m = R_E_m + h_MIC_m
h_EW_lab_m = 1.0
r_EW_m = R_E_m + h_EW_lab_m
f_core = 0.32
f_mantle = 0.68

# Damour-Donoghue dilatonic charges Q'_i (2410.07281 Table tab-Qprimparameters, 1807.04512 Table I)
DD_CHARGES = {
    'PtRh':   (-7.83e-3,  3.92e-3, -5.30e-5, 3.28e-4),
    'TiAlV':  (-10.52e-3, 1.98e-3, -2.17e-5, 1.34e-4),
    'Be':     (-17.64e-3, 0.45e-3, -3.05e-5, 1.91e-4),
    'Ti':     (-10.42e-3, 2.01e-3, -2.24e-5, 1.38e-4),
    'Fe':     (-9.94e-3,  2.32e-3, -1.89e-5, 1.17e-4),
    'SiO2':   (-13.70e-3, 1.26e-3, -0.027e-5, 0.02e-4),
}

# Polytope #1206 exact topological invariants (1709.01518, 2606.19440)
PI = Decimal(
    '3.141592653589793238462643383279502884197169399375105820974944592307816406286208'
    '9986280348253421170679821480865132823066'
)
ZETA3 = Decimal(
    '1.202056903159594285399738161511449990764986292340498881792271555341838205786313'
    '09018645587360933525814619915779875647'
)
XI = Decimal('188') * ZETA3 / (Decimal('2') * (Decimal('2') * PI) ** 3)
SQRT2 = Decimal('2').sqrt()


# =============================================================================
# 2. Core Linear Algebra, Yukawa, and 120-digit 4D N=1 SUGRA Engine
# =============================================================================
def yukawa_earth_factor(m_eV, r_m):
    """Overflow-free two-layer Earth Yukawa shape factor (core R_c, mantle R_E)."""
    lam = hbar_c_eV_m / m_eV

    def psi(R):
        x = R / lam
        y = r_m / lam
        if x < 1e-4:
            return (1.0 + x**2 / 10.0 + x**4 / 280.0) * (1.0 + y) * np.exp(-y)
        if (y - x) > 700.0:
            return 0.0
        t1 = (x - 1.0) * np.exp(-(y - x))
        t2 = (x + 1.0) * np.exp(-(y + x)) if (y + x) < 700.0 else 0.0
        return 1.5 * (t1 + t2) / (x**3) * (1.0 + y)

    psi_c = psi(R_core_m)
    psi_E = psi(R_E_m)
    vr = (R_core_m / R_E_m) ** 3
    return psi_c, (psi_E - vr * psi_c) / (1.0 - vr)


def solve_linear_dec(A, b):
    """120-digit Gaussian elimination with partial pivoting."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for r in range(col + 1, n):
            fac = M[r][col] / diag
            for c in range(col, n + 1):
                M[r][c] -= fac * M[col][c]
    x = [Decimal(0)] * n
    for r in range(n - 1, -1, -1):
        s_val = M[r][n] - sum(M[r][c] * x[c] for c in range(r + 1, n))
        x[r] = s_val / M[r][r]
    return x


def eval_4field_sugra(s, tau1, xV, tau7, params, c_up, fix_cK3_sign=True):
    """
    120-digit evaluation of the 4-field (S, T1, T6, T7) 4D N=1 SUGRA scalar potential
    on Polytope #1206:
      K = -ln(S + Sbar) - 2 ln(Vol + (xi/2)((S+Sbar)/2)^(3/2))
      Vol = (1/sqrt(2)) sqrt(tau7) tau6 - (1/3) tau1^(3/2)
      W = W_flux(S) - A1 exp(-2 pi T1)
      V_tot = V_F^{exact}(K, W) + delta V_{gs}^W + delta V_{F^4} + c_up / Vol^{alpha_up}
    """
    W0 = Decimal(str(params['W0']))
    s0 = Decimal(str(params['s0']))
    kappa_S = Decimal(str(params['kappa_S']))
    A1 = Decimal(str(params['A1']))
    abs_lam = Decimal(str(params['abs_lam']))
    C24 = Decimal(str(params['C24']))
    C26 = Decimal(str(params['C26']))
    C28 = Decimal(str(params['C28']))
    alpha_up = Decimal(str(params['alpha_up']))

    a1 = Decimal('2') * PI
    Vol = xV.exp()
    Vol_big = Vol + (tau1 * tau1.sqrt()) / Decimal('3')
    tau6 = SQRT2 * Vol_big / tau7.sqrt()

    s_sqrt = s.sqrt()
    xi_hat = XI * s * s_sqrt / Decimal('2')
    Y = Vol + xi_hat

    dY = [
        Decimal('0.75') * XI * s_sqrt,
        -Decimal('0.5') * tau1.sqrt(),
        Vol_big / tau6,
        Decimal('0.5') * Vol_big / tau7,
    ]
    d2Y = [[Decimal(0)] * 4 for _ in range(4)]
    d2Y[0][0] = Decimal('0.375') * XI / s_sqrt
    d2Y[1][1] = -Decimal('0.25') / tau1.sqrt()
    d2Y[2][3] = d2Y[3][2] = Decimal('0.5') * Vol_big / (tau6 * tau7)
    d2Y[3][3] = -Decimal('0.25') * Vol_big / (tau7 * tau7)

    dK_dx = [-Decimal('2') * dY[i] / Y for i in range(4)]
    dK_dx[0] -= Decimal('1') / s
    K_I = [v / Decimal('2') for v in dK_dx]

    K_IJ = [[Decimal(0)] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            val = (Decimal('2') / (Y * Y)) * dY[i] * dY[j] - (Decimal('2') / Y) * d2Y[i][j]
            if i == 0 and j == 0:
                val += Decimal('1') / (s * s)
            K_IJ[i][j] = val / Decimal('4')

    W_S = W0 / (Decimal('2') * s0)
    W_SS = kappa_S * W0 / (s0 * s0)
    ds = s - s0
    W_flux = W0 + W_S * ds + Decimal('0.5') * W_SS * ds * ds
    dW_dS = W_S + W_SS * ds
    exp_a1t1 = (-a1 * tau1).exp()
    W_np = -A1 * exp_a1t1
    dW_dT1 = a1 * A1 * exp_a1t1

    W = W_flux + W_np
    dW = [dW_dS, dW_dT1, Decimal(0), Decimal(0)]
    D_W = [dW[i] + K_I[i] * W for i in range(4)]

    xs = [s, tau1, tau6, tau7]
    K_tilde = [[K_IJ[i][j] * xs[i] * xs[j] for j in range(4)] for i in range(4)]
    D_tilde = [D_W[i] * xs[i] for i in range(4)]
    sol = solve_linear_dec(K_tilde, D_tilde)
    bracket = sum(D_tilde[i] * sol[i] for i in range(4)) - Decimal('3') * W * W
    eK = Decimal('1') / (Decimal('2') * s * Y * Y)
    V_F = eK * bracket

    t1 = -tau1.sqrt()
    t6 = (tau7 / Decimal('2')).sqrt()
    t7 = tau6 / (Decimal('2') * tau7).sqrt()
    t24 = Decimal('2') * t6
    t26 = Decimal('2') * t6
    t28 = (
        Decimal('4') * (t1 + Decimal('2') * t6)
        if fix_cK3_sign
        else Decimal('4') * (tau1.sqrt() + Decimal('2') * t6)
    )
    gs = Decimal('1') / s
    dV_W = -Decimal('2') * gs * (W_flux * W_flux) / (Vol**3) * (C24 / t24 + C26 / t26 + C28 / t28)
    dV_F4 = (
        (abs_lam * gs.sqrt() / Decimal('4'))
        * (W_flux**4)
        / (Vol**4)
        * (Decimal('8') * t1 + Decimal('48') * t6 + Decimal('24') * t7)
    )
    V_up = c_up * (Vol ** (-alpha_up))
    return V_F + dV_W + dV_F4 + V_up, K_tilde, V_F, dV_W, dV_F4, V_up


def solve_4field_vacuum(params, fix_cK3_sign=True, enforce_kcone=True):
    """Find Minkowski/dS minimum (V=0, grad V=0) and diagonalize exact 4x4 canonical Hessian."""
    s0 = params['s0']
    gs0 = 1.0 / s0
    W0 = params['W0']
    A1 = params['A1']
    alpha_up = params['alpha_up']
    xi_f = float(XI)

    tau1_g = (1.5 * xi_f) ** (2.0 / 3.0) * s0
    xV_g = np.log(W0 * np.sqrt(tau1_g) / (8.0 * np.pi * A1)) + 2.0 * np.pi * tau1_g
    c_F4 = 6.0 * params['abs_lam']
    t7_scan = np.linspace(2.05 * tau1_g if enforce_kcone else 1.5, 120.0, 2000)
    best_t7 = 25.0
    best_v = 1e99
    for t7 in t7_scan:
        cK = np.sqrt(tau1_g / (2.0 * t7))
        denom = (1.0 - cK) if fix_cK3_sign else (1.0 + cK)
        if denom <= 0.05:
            continue
        cl = np.sqrt(2.0) * (params['C24'] + params['C26'] + params['C28'] / (4.0 * denom))
        vs = -gs0 * cl / np.sqrt(t7) + np.sqrt(gs0) * c_F4 * W0**2 / t7
        if vs < best_v:
            best_v = vs
            best_t7 = t7
    tau7_g = best_t7

    def unpack_t7(t1_d, u7_d):
        return (Decimal('2') * t1_d + u7_d.exp()) if enforce_kcone else u7_d.exp()

    u7_g = np.log(max(tau7_g - 2.0 * tau1_g, 0.5)) if enforce_kcone else np.log(tau7_g)

    def grad_3d(z3, c_up_d):
        t1_d, xV_d, u7_d = Decimal(str(z3[0])), Decimal(str(z3[1])), Decimal(str(z3[2]))
        s_d = Decimal(str(s0))
        Vsc = (Decimal(str(W0)) ** 2) / (xV_d.exp() ** 3)
        hs = [Decimal('1e-10')] * 3
        q3 = [t1_d, xV_d, u7_d]
        g = np.zeros(3)
        for i in range(3):
            qp = q3[:]
            qm = q3[:]
            qp[i] += hs[i]
            qm[i] -= hs[i]
            Vp = eval_4field_sugra(s_d, qp[0], qp[1], unpack_t7(qp[0], qp[2]), params, c_up_d, fix_cK3_sign)[0]
            Vm = eval_4field_sugra(s_d, qm[0], qm[1], unpack_t7(qm[0], qm[2]), params, c_up_d, fix_cK3_sign)[0]
            g[i] = float((Vp - Vm) / (Decimal('2') * hs[i]) / Vsc)
        return g

    # Step 1: AdS precursor at s = s0
    res3_ads = root(lambda z3: grad_3d(z3, Decimal('0')), [tau1_g, xV_g, u7_g], tol=1e-12)
    z3_a = res3_ads.x
    t1_a = Decimal(str(z3_a[0]))
    xV_a = Decimal(str(z3_a[1]))
    t7_a = unpack_t7(t1_a, Decimal(str(z3_a[2])))
    V_ads = eval_4field_sugra(Decimal(str(s0)), t1_a, xV_a, t7_a, params, Decimal('0'), fix_cK3_sign)[0]
    assert V_ads < 0, f"AdS precursor failed: V_ads={float(V_ads)}"

    # Analytical uplift shift initial guess: Delta_x = alpha_up / (3*(3 - alpha_up))
    dx_shift = alpha_up / (3.0 * (3.0 - alpha_up))
    dt1_shift = dx_shift / (2.0 * np.pi)
    z3_m0 = np.array([z3_a[0] + dt1_shift, z3_a[1] + dx_shift, z3_a[2]])
    t1_s = Decimal(str(z3_m0[0]))
    xV_s = Decimal(str(z3_m0[1]))
    t7_s = unpack_t7(t1_s, Decimal(str(z3_m0[2])))
    V0_s = eval_4field_sugra(Decimal(str(s0)), t1_s, xV_s, t7_s, params, Decimal('0'), fix_cK3_sign)[0]
    lcup_0 = float(((-V0_s) * (xV_s.exp() ** Decimal(str(alpha_up)))).ln())

    # Step 2: 3-modulus Minkowski minimum at s = s0
    def eqs_4m(z4):
        g3 = grad_3d(z4[:3], Decimal(str(z4[3])).exp())
        t1_d, xV_d = Decimal(str(z4[0])), Decimal(str(z4[1]))
        t7_d = unpack_t7(t1_d, Decimal(str(z4[2])))
        Vsc = (Decimal(str(W0)) ** 2) / (xV_d.exp() ** 3)
        v0 = float(eval_4field_sugra(Decimal(str(s0)), t1_d, xV_d, t7_d, params, Decimal(str(z4[3])).exp(), fix_cK3_sign)[0] / Vsc)
        return np.append(g3, v0)

    res4_m = root(eqs_4m, np.append(z3_m0, lcup_0), tol=1e-12)
    z4_m = res4_m.x
    Vol_ref = Decimal(str(z4_m[1])).exp()
    ln_s0 = Decimal(str(s0)).ln()

    # Step 3: Full 4-modulus coupled refinement [u_s = Vol_ref * ln(s/s0), tau1, xV, u7, ln c_up]
    def eqs_5full(z5):
        u_s = Decimal(str(z5[0]))
        s_d = (ln_s0 + u_s / Vol_ref).exp()
        t1_d, xV_d, u7_d = Decimal(str(z5[1])), Decimal(str(z5[2])), Decimal(str(z5[3]))
        t7_d = unpack_t7(t1_d, u7_d)
        c_up_d = Decimal(str(z5[4])).exp()
        Vsc = (Decimal(str(W0)) ** 2) / (xV_d.exp() ** 3)

        hs_lns = Decimal('1e-12') / Vol_ref
        Vp_s = eval_4field_sugra((ln_s0 + u_s / Vol_ref + hs_lns).exp(), t1_d, xV_d, t7_d, params, c_up_d, fix_cK3_sign)[0]
        Vm_s = eval_4field_sugra((ln_s0 + u_s / Vol_ref - hs_lns).exp(), t1_d, xV_d, t7_d, params, c_up_d, fix_cK3_sign)[0]
        g_s = float((Vp_s - Vm_s) / (Decimal('2') * hs_lns) / Vsc)

        hs = [Decimal('1e-10')] * 3
        q3 = [t1_d, xV_d, u7_d]
        g3 = np.zeros(3)
        for i in range(3):
            qp = q3[:]
            qm = q3[:]
            qp[i] += hs[i]
            qm[i] -= hs[i]
            Vp = eval_4field_sugra(s_d, qp[0], qp[1], unpack_t7(qp[0], qp[2]), params, c_up_d, fix_cK3_sign)[0]
            Vm = eval_4field_sugra(s_d, qm[0], qm[1], unpack_t7(qm[0], qm[2]), params, c_up_d, fix_cK3_sign)[0]
            g3[i] = float((Vp - Vm) / (Decimal('2') * hs[i]) / Vsc)
        v0 = float(eval_4field_sugra(s_d, t1_d, xV_d, t7_d, params, c_up_d, fix_cK3_sign)[0] / Vsc)
        return np.array([g_s, g3[0], g3[1], g3[2], v0])

    res5 = root(eqs_5full, np.concatenate(([0.0], z4_m)), tol=1e-12)
    z5 = res5.x
    max_res = float(np.max(np.abs(eqs_5full(z5))))
    assert max_res < 1e-10, f"Stationarity failed: max_res={max_res}"

    # Step 4: Exact 120-digit 4x4 Hessian in q = [ln s, tau1, xV, ln tau7]
    lns_m = ln_s0 + Decimal(str(z5[0])) / Vol_ref
    s_m = lns_m.exp()
    t1_m = Decimal(str(z5[1]))
    xV_m = Decimal(str(z5[2]))
    t7_m = unpack_t7(t1_m, Decimal(str(z5[3])))
    lt7_m = t7_m.ln()
    c_up_d = Decimal(str(z5[4])).exp()
    Vol_m = xV_m.exp()
    Vol_big = Vol_m + t1_m * t1_m.sqrt() / Decimal('3')
    Vtot_m, K_tilde_d, VF_m, dVW_m, dVF4_m, Vup_m = eval_4field_sugra(
        s_m, t1_m, xV_m, t7_m, params, c_up_d, fix_cK3_sign
    )

    q_d = [lns_m, t1_m, xV_m, lt7_m]
    hs = [Decimal('1e-15'), Decimal('1e-10'), Decimal('1e-10'), Decimal('1e-10')]
    H_q = np.zeros((4, 4))
    for i in range(4):
        for j in range(i, 4):
            if i == j:
                qp = q_d[:]
                qm = q_d[:]
                qp[i] += hs[i]
                qm[i] -= hs[i]
                Vp = eval_4field_sugra(qp[0].exp(), qp[1], qp[2], qp[3].exp(), params, c_up_d, fix_cK3_sign)[0]
                Vm = eval_4field_sugra(qm[0].exp(), qm[1], qm[2], qm[3].exp(), params, c_up_d, fix_cK3_sign)[0]
                H_q[i, i] = float((Vp - Decimal('2') * Vtot_m + Vm) / (hs[i] * hs[i]))
            else:
                qpp = q_d[:]; qpp[i] += hs[i]; qpp[j] += hs[j]
                qpm = q_d[:]; qpm[i] += hs[i]; qpm[j] -= hs[j]
                qmp = q_d[:]; qmp[i] -= hs[i]; qmp[j] += hs[j]
                qmm = q_d[:]; qmm[i] -= hs[i]; qmm[j] -= hs[j]
                Vpp = eval_4field_sugra(qpp[0].exp(), qpp[1], qpp[2], qpp[3].exp(), params, c_up_d, fix_cK3_sign)[0]
                Vpm = eval_4field_sugra(qpm[0].exp(), qpm[1], qpm[2], qpm[3].exp(), params, c_up_d, fix_cK3_sign)[0]
                Vmp = eval_4field_sugra(qmp[0].exp(), qmp[1], qmp[2], qmp[3].exp(), params, c_up_d, fix_cK3_sign)[0]
                Vmm = eval_4field_sugra(qmm[0].exp(), qmm[1], qmm[2], qmm[3].exp(), params, c_up_d, fix_cK3_sign)[0]
                H_q[i, j] = H_q[j, i] = float((Vpp - Vpm - Vmp + Vmm) / (Decimal('4') * hs[i] * hs[j]))

    # Canonical kinetic metric G_q = J^T (2 K_tilde) J
    G_u = np.array([[float(Decimal('2') * K_tilde_d[i][j]) for j in range(4)] for i in range(4)])
    J = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0 / float(t1_m), 0.0, 0.0],
        [0.0, float(Decimal('0.5') * t1_m.sqrt() / Vol_big), float(Vol_m / Vol_big), -0.5],
        [0.0, 0.0, 0.0, 1.0],
    ])
    G_q = J.T @ G_u @ J
    L_chol = np.linalg.cholesky(G_q)
    Linv = np.linalg.inv(L_chol)
    M_can = Linv @ H_q @ Linv.T
    evals, evecs_can = np.linalg.eigh(M_can)
    V_q_eig = Linv.T @ evecs_can
    V_u_eig = J @ V_q_eig

    # Fix deterministic sign convention: d(ln Vol)/d(Phi_k) >= 0 for k=1, d(ln tau7)/d(Phi_0) >= 0, d(ln s)/d(Phi_2) >= 0
    for k, row_idx, is_q in [(0, 3, False), (1, 2, True), (2, 0, False), (3, 1, False)]:
        val_ref = V_q_eig[row_idx, k] if is_q else V_u_eig[row_idx, k]
        if val_ref < 0:
            V_q_eig[:, k] *= -1.0
            V_u_eig[:, k] *= -1.0

    pos_def = bool(np.all(evals > 0.0))
    assert pos_def, f"Tachyonic eigenvalue encountered: {evals}"

    masses_eV = np.sqrt(evals) * M_P_GeV * eV_per_GeV
    lams_m = hbar_c_eV_m / masses_eV
    gs_m = 1.0 / float(s_m)
    t1_f, t7_f, Vol_f = float(t1_m), float(t7_m), float(Vol_m)
    t2_f = t7_f - t1_f
    M_s_GeV = (gs_m**0.25 / np.sqrt(4.0 * np.pi * Vol_f)) * M_P_GeV
    m32_eV = np.sqrt(gs_m / 2.0) * (W0 / Vol_f) * M_P_GeV * eV_per_GeV
    eps_ap = 0.5 * float(XI) / (gs_m**1.5 * Vol_f)
    eps_sub = abs(float(dVW_m + dVF4_m)) / (3.0 * W0**2 * float(XI) / (8.0 * np.sqrt(gs_m) * Vol_f**3))
    ds_rel = float((s_m - Decimal(str(s0))) / Decimal(str(s0)))

    # 1-loop SM QCD RG running to M_s
    inv_a3_Ms = (
        1.0 / alpha_s_MZ
        + (23.0 / (6.0 * np.pi)) * np.log(m_top_GeV / M_Z_GeV)
        + (7.0 / (2.0 * np.pi)) * np.log(max(M_s_GeV, m_top_GeV + 1.0) / m_top_GeV)
    )
    K_QCD = (2.0 * np.pi / 9.0) * inv_a3_Ms

    obs = {}
    for emb_key, emb_type in [
        ('D2', 'D7_D2'),
        ('D7', 'D7_K3'),
        ('D3_fixv', 'D3_fixed_v'),
        ('D3_scv', 'D3_scale_v'),
    ]:
        eta_mic = 0.0
        eta_ew = 0.0
        cas_limb = 0.0
        ew52_max = 0.0
        mode_info = []
        for k in range(4):
            dlns = V_u_eig[0, k]
            dlnt1 = V_u_eig[1, k]
            dlnt7 = V_u_eig[3, k]
            dlnV = V_q_eig[2, k]
            dlnMs = -0.5 * dlnV - 0.25 * dlns
            if emb_type == 'D7_D2':
                dlnt2 = (t7_f * dlnt7 - t1_f * dlnt1) / t2_f if t2_f > 0 else np.nan
                d_e = np.sqrt(2.0) * (-dlnt2 - (11.0 * alpha_em_0 / (6.0 * np.pi)) * dlnMs)
                d_g = np.sqrt(2.0) * ((7.0 / 9.0) * dlnMs - K_QCD * dlnt2)
                d_mhat = d_me = d_dm = 0.0
            elif emb_type == 'D7_K3':
                d_e = np.sqrt(2.0) * (-dlnt7 - (11.0 * alpha_em_0 / (6.0 * np.pi)) * dlnMs)
                d_g = np.sqrt(2.0) * ((7.0 / 9.0) * dlnMs - K_QCD * dlnt7)
                d_mhat = d_me = d_dm = 0.0
            elif emb_type == 'D3_fixed_v':
                d_e = np.sqrt(2.0) * (-dlns - (11.0 * alpha_em_0 / (6.0 * np.pi)) * dlnMs)
                d_g = np.sqrt(2.0) * ((7.0 / 9.0) * dlnMs - K_QCD * dlns)
                d_mhat = d_me = d_dm = 0.0
            else:
                d_e = np.sqrt(2.0) * (-dlns)
                d_g = np.sqrt(2.0) * (dlnMs - K_QCD * dlns)
                d_mhat = d_me = d_dm = np.sqrt(2.0) * dlnMs

            dg_star = d_g + 0.093 * (d_mhat - d_g) + 2.7e-4 * d_e

            def amat(mat):
                qm, qe, qme, qdm = DD_CHARGES[mat]
                return dg_star + (d_mhat - d_g) * qm + d_e * qe + (d_me - d_g) * qme + (d_dm - d_g) * qdm

            a_Ti, a_Pt = amat('TiAlV'), amat('PtRh')
            a_Be, a_Tip = amat('Be'), amat('Ti')
            a_Fe, a_Si = amat('Fe'), amat('SiO2')

            pc, pm = yukawa_earth_factor(masses_eV[k], r_MIC_m)
            eta_mic += (a_Ti - a_Pt) * (f_core * a_Fe * pc + f_mantle * a_Si * pm)
            pc0, pm0 = yukawa_earth_factor(masses_eV[k], r_EW_m)
            eta_ew += (a_Be - a_Tip) * (f_core * a_Fe * pc0 + f_mantle * a_Si * pm0)

            aN = a_Fe**2
            r_over_l = LEE2020_RMIN_M / lams_m[k]
            ew52 = aN * (1.0 + r_over_l) * np.exp(-r_over_l) if r_over_l < 700.0 else 0.0
            ew52_max = max(ew52_max, ew52)
            # Cassini solar-limb impact parameter b = 1.6 R_sun = 1.114e9 m
            b_cas = 1.114e9
            if b_cas / lams_m[k] < 700.0:
                cas_limb += 2.0 * aN * (1.0 + b_cas / lams_m[k]) * np.exp(-b_cas / lams_m[k])
            mode_info.append(dict(m_eV=masses_eV[k], lam_m=lams_m[k], aN=aN, d_g=d_g, d_e=d_e))

        obs[emb_key] = dict(
            eta_mic=eta_mic, eta_ew=eta_ew, cas_limb=cas_limb, ew52=ew52_max, modes=mode_info
        )

    return dict(
        gs=gs_m, ds_rel=ds_rel, tau1=t1_f, tau7=t7_f, tau2=t2_f, kcone=t7_f - 2.0 * t1_f,
        Vol=Vol_f, eps_ap=eps_ap, eps_sub=eps_sub, M_s_GeV=M_s_GeV, m32_eV=m32_eV,
        masses_eV=masses_eV, lams_m=lams_m, V_u_eig=V_u_eig, V_q_eig=V_q_eig,
        obs=obs, pos_def=pos_def, max_res=max_res,
    )


# =============================================================================
# 3. Damour-Polyakov Cosmological Attractor & Geometric-Attractor Competition
# =============================================================================
def run_damour_polyakov_verification():
    beta_s = 40.0

    def thermal_trace_ratio(z, is_fermion):
        if z > 40.0 or z < 1e-6:
            return 0.0
        sign = 1.0 if is_fermion else -1.0

        def integrand(t):
            u = z + t
            return np.sqrt(t * (t + 2.0 * z)) / (np.exp(u) + sign)

        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            val, _ = quad(integrand, 0.0, 50.0, epsabs=1e-10, epsrel=1e-8)
        return (15.0 / np.pi**4) * z**2 * val

    z_grid = np.logspace(-4, np.log10(40.0), 300)
    IB_grid = np.array([thermal_trace_ratio(z, False) for z in z_grid])
    IF_grid = np.array([thermal_trace_ratio(z, True) for z in z_grid])
    int_B = float(np.trapezoid(IB_grid / z_grid, z_grid))
    int_F = float(np.trapezoid(IF_grid / z_grid, z_grid))
    assert abs(int_B - 1.0 / 3.0) < 5e-4, f"Boson trace sum rule mismatch: {int_B}"
    assert abs(int_F - 7.0 / 24.0) < 5e-4, f"Fermion trace sum rule mismatch: {int_F}"

    def I_interp(z, is_fermion):
        if z <= 1e-4 or z >= 40.0:
            return 0.0
        return float(np.interp(z, z_grid, IF_grid if is_fermion else IB_grid))

    SM_HIGH = [
        (172.7, 12, True), (125.1, 1, False), (91.19, 3, False),
        (80.38, 6, False), (4.18, 12, True), (1.777, 4, True), (1.27, 12, True),
    ]
    SM_LOW = [(0.138, 3, False), (0.1057, 4, True), (0.000511, 4, True)]

    def g_star_T(T):
        g = 2.0 + (5.25 if T > 1e-3 else 5.25 * (4.0 / 11.0) ** (4.0 / 3.0))
        for m, gd, isf in [(0.000511, 4, True), (0.1057, 4, True)]:
            g += (0.875 if isf else 1.0) * gd / (1.0 + (m / (2.0 * T)) ** 2)
        s_qcd = 0.5 * (1.0 + np.tanh((np.log(T) - np.log(0.17)) / 0.25))
        g += s_qcd * 47.5 + (1.0 - s_qcd) * (3.0 / (1.0 + (0.138 / (2.0 * T)) ** 2))
        for m, gd, isf in SM_HIGH:
            g += (0.875 if isf else 1.0) * gd / (1.0 + (m / (2.0 * T)) ** 2)
        return g

    def trace_rad_SM(T):
        gs = g_star_T(T)
        tot = sum(gd * I_interp(m / T, isf) for m, gd, isf in SM_HIGH + SM_LOW)
        return tot / gs + 0.12 * np.exp(-((np.log(T / 0.17)) / 0.45) ** 2)

    p_grid = np.linspace(-36.0, 0.0, 4000)
    tr_grid = np.zeros_like(p_grid)
    for idx, p in enumerate(p_grid):
        T = T0_GeV * np.exp(-p)
        for _ in range(5):
            T = T0_GeV * np.exp(-p) * (3.91 / max(g_star_T(T), 3.36)) ** (1.0 / 3.0)
        tr_grid[idx] = trace_rad_SM(T)

    # Exact Damour-Donoghue Ti/Al/V vs Pt/Rh composition factor for DP universal coupling
    # d_g = 40 d_c, d_e = d_c, d_mhat = 0 (nuclear binding A^-1/3) vs d_mhat = d_g (conservative EM-only)
    dq_mhat = DD_CHARGES['TiAlV'][0] - DD_CHARGES['PtRh'][0]  # -2.69e-3
    dq_e = DD_CHARGES['TiAlV'][1] - DD_CHARGES['PtRh'][1]     # -1.94e-3
    dg_star_ratio = 40.0 * (1.0 - 0.093) + 2.7e-4             # 36.2803
    c_eta_DD = dg_star_ratio * (-40.0 * dq_mhat + dq_e)       # +3.8334
    c_eta_EM = 40.0 * abs(dq_e)                               # 0.0776

    def solve_dp_full_SM(kappa, include_rad=True):
        p_ini = -36.0 if include_rad else -13.8155

        def rhs(p, y):
            phi, dphi = y
            a = np.exp(p)
            rm = Omega_m0 * a**(-3)
            rr = Omega_r0 * a**(-4)
            rl = Omega_L0
            rtot = rm + rr + rl
            w_eff = (rr / 3.0 - rl) / rtot
            tr_r = float(np.interp(p, p_grid, tr_grid)) if include_rad else 0.0
            force = 1.5 * ((rm / rtot) + (rr / rtot) * tr_r) * beta_s * kappa
            return [dphi, -1.5 * (1.0 - w_eff) * dphi - force * phi]

        sol = solve_ivp(rhs, [p_ini, 0.0], [1.0, 0.0], method='DOP853', rtol=1e-10, atol=1e-13, max_step=0.05)
        return float(sol.y[0, -1]), float(sol.y[1, -1])

    # 5a. Pure Matter+Lambda era check (proves matter domination alone fails MICROSCOPE by >=10^5)
    print("\n--- 5A. Massless Damour-Polyakov: Pure Matter+Lambda Era (no rad thresholds) ---")
    for kap in [0.1, 1.0, 5.0]:
        phi0, dphi0 = solve_dp_full_SM(kap, include_rad=False)
        dc = kap * phi0
        eta_dd = c_eta_DD * dc**2
        assert eta_dd > 1e-9, f"Expected pure-MD DP to exceed 1e-9, got {eta_dd}"
        print(f"  kappa={kap:4.1f}: dphi0/dphi_i={phi0:+.3e} | eta_MIC(DD)={eta_dd:.3e} | |da/a|={abs(kap*phi0*dphi0*H0_yr):.2e} yr^-1")

    # 5b. Full SM radiation thresholds + Matter + Lambda (phase-averaged RMS envelope)
    print("\n--- 5B. Massless Damour-Polyakov: Full SM Radiation + Matter + Lambda (Phase-Averaged RMS) ---")
    rms_results = {}
    for kap in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0]:
        ks = np.linspace(kap * 0.85, kap * 1.15, 11)
        res_list = [solve_dp_full_SM(k, include_rad=True) for k in ks]
        rms_phi = float(np.sqrt(np.mean([r[0]**2 for r in res_list])))
        rms_dphi = float(np.sqrt(np.mean([r[1]**2 for r in res_list])))
        rms_dc = kap * rms_phi
        eta_dd = c_eta_DD * rms_dc**2
        eta_em = c_eta_EM * rms_dc**2
        gam = 2.0 * (dg_star_ratio * rms_dc) ** 2
        adot = kap * rms_phi * rms_dphi * H0_yr
        rms_results[kap] = (rms_phi, rms_dc, eta_dd, eta_em, gam, adot)
        print(
            f"  kappa={kap:4.1f}: RMS|dphi0|={rms_phi:.3e}, RMS_dc={rms_dc:.3e} | "
            f"eta_MIC(DD)={eta_dd:.2e}, eta_MIC(EM)={eta_em:.2e} | |gamma-1|={gam:.2e} | |da/a|={adot:.2e} yr^-1"
        )
    # Verify critical-damping dip at kappa=0.5 passes MICROSCOPE, while large-kappa WKB plateau
    # saturates above MICROSCOPE (RMS_dc ~ O(1e-7), no exponential suppression with kappa!)
    assert rms_results[0.5][2] < ETA_MIC_2SIG, "Critical-damping dip at kappa=0.5 should pass MICROSCOPE"
    for k_hi in [1.0, 2.0, 5.0, 10.0, 20.0]:
        assert rms_results[k_hi][2] > ETA_MIC_2SIG, f"Expected WKB plateau above MICROSCOPE at kappa={k_hi}"
    assert 3.0e-8 < rms_results[10.0][1] < 2.0e-7 and 3.0e-8 < rms_results[20.0][1] < 2.0e-7

    # 5c. Geometric-Attractor Competition (Pull-Away Exclusion Gap for delta_star = 0.5, kappa = 1.0)
    print("\n--- 5C. Geometric-Attractor Competition (kappa=1.0, delta_star=0.5) ---")
    kap_t = 1.0
    delta_star = 0.5
    coeff_m0 = 1.5 * beta_s * kap_t * Omega_m0
    gap_rows = []
    for logm in [-36, -35, -33, -31, -25, -18, -10, -5, -2, -1]:
        m_eV = 10.0**logm
        m_over_H0 = m_eV / H0_eV
        xeq_rat = (m_over_H0**2) / (m_over_H0**2 + coeff_m0)
        if logm <= -30:
            def rhs_m(p, y):
                x, dx = y
                a = np.exp(p)
                rm = Omega_m0 * a**(-3); rr = Omega_r0 * a**(-4); rl = Omega_L0
                rtot = rm + rr + rl
                w_eff = (rr / 3.0 - rl) / rtot
                ddx = -1.5 * (1.0 - w_eff) * dx - 1.5 * (rm / rtot) * beta_s * kap_t * x - (m_over_H0**2 / rtot) * (x - delta_star)
                return [dx, ddx]
            sol = solve_ivp(rhs_m, [-13.8155, 0.0], [0.0, 0.0], method='Radau', rtol=1e-10, atol=1e-12)
            xnum_rat = float(sol.y[0, -1] / delta_star)
        else:
            xnum_rat = xeq_rat

        dc_today = kap_t * xnum_rat * delta_star
        lam = hbar_c_eV_m / m_eV
        pc, pm = yukawa_earth_factor(m_eV, r_MIC_m)
        eta_mic = c_eta_DD * (dc_today**2) * (f_core * pc + f_mantle * pm)
        alpha_N = (dg_star_ratio * dc_today) ** 2
        r_over_l = LEE2020_RMIN_M / lam
        ew52 = alpha_N * (1.0 + r_over_l) * np.exp(-r_over_l) if r_over_l < 700.0 else 0.0
        excl = (eta_mic > ETA_MIC_2SIG) or (ew52 > F52_LEE2020_REF)
        status = "EXCLUDED(MIC)" if eta_mic > ETA_MIC_2SIG else ("EXCLUDED(EW)" if ew52 > F52_LEE2020_REF else "ALLOWED")
        gap_rows.append((logm, excl))
        print(f"  m={m_eV:8.1e} eV | x_eq/d*={xeq_rat:9.2e} | x_num/d*={xnum_rat:9.2e} | eta_MIC={eta_mic:9.2e} | F52um={ew52:9.2e} | {status}")

    # Verify exclusion across [-35, -2] (34 orders of magnitude) and allowed at -1 (0.1 eV)
    for lm, ex in gap_rows:
        if -35 <= lm <= -2:
            assert ex, f"Expected exclusion at 10^{lm} eV"
        if lm == -1:
            assert not ex, f"Expected allowed at 10^{lm} eV"


# =============================================================================
# 4. Main Verification Runner
# =============================================================================
def main():
    print("=============================================================================")
    print("PC-002477 VERIFICATION SUITE (120-DIGIT 4D N=1 SUGRA + EP/CLOCKS + DP)")
    print("=============================================================================")
    print(f"Polytope #1206: chi=-188, xi = {float(XI):.6f}, F52_Lee2020_ref = {F52_LEE2020_REF:.4f}")

    # 1. Exact SUGRA vs analytic LVS algebraic cross-check at Vol=1e5
    s_t, t1_t, xV_t, t7_t = Decimal('10'), Decimal('2.5'), Decimal(str(np.log(1e5))), Decimal('20')
    p_chk = dict(s0=10.0, W0=3.0, A1=1.0, kappa_S=2.0, abs_lam=0.0, C24=0.0, C26=0.0, C28=0.0, alpha_up=4.0 / 3.0)
    _, _, VF_ex, _, _, _ = eval_4field_sugra(s_t, t1_t, xV_t, t7_t, p_chk, Decimal('0'), True)
    Vol_t, gs_t, W0_t = xV_t.exp(), Decimal('0.1'), Decimal('3')
    VF_an = (
        Decimal('16') * PI * PI * gs_t * t1_t.sqrt() * (-Decimal('4') * PI * t1_t).exp() / Vol_t
        - Decimal('4') * PI * gs_t * W0_t * t1_t * (-Decimal('2') * PI * t1_t).exp() / (Vol_t**2)
        + Decimal('3') * W0_t * W0_t * XI / (Decimal('8') * gs_t.sqrt() * Vol_t**3)
    )
    rel_check = abs(float((VF_ex - VF_an) / VF_an))
    assert rel_check < 2e-6, f"SUGRA vs analytic LVS mismatch: {rel_check}"
    print(f"\n[CHECK 1] 120-digit 4-field SUGRA vs analytic LVS at Vol=1e5: rel_diff = {rel_check:.3e} (PASS)")

    # 2. Benchmarks on Polytope #1206
    print("\n--- 2. EXPLICIT 4-MODULUS POLYTOPE #1206 BENCHMARKS (alpha_up=4/3, kappa_S=2) ---")
    benches = [
        ("1a_DD_ext_pub",  dict(s0=10.0,    W0=3.0,  A1=1.0, kappa_S=2.0, abs_lam=2.0e-3,  C24=0.1,  C26=0.1,  C28=0.1,  alpha_up=4.0/3.0), False, False),
        ("1b_DD_ext_rep",  dict(s0=10.0,    W0=3.0,  A1=1.0, kappa_S=2.0, abs_lam=5.5e-3,  C24=0.1,  C26=0.1,  C28=0.1,  alpha_up=4.0/3.0), True,  True),
        ("2_DD_int_rep",   dict(s0=12.5,    W0=14.0, A1=1.0, kappa_S=2.0, abs_lam=9.5e-4,  C24=0.4,  C26=0.4,  C28=0.4,  alpha_up=4.0/3.0), True,  True),
        ("3_ADD_rep",      dict(s0=14.2857, W0=22.0, A1=1.0, kappa_S=2.0, abs_lam=1.05e-3, C24=1.1,  C26=1.1,  C28=1.1,  alpha_up=4.0/3.0), True,  True),
        ("4_VIABLE_BBN",   dict(s0=1.0/0.23,W0=3.0,  A1=1.0, kappa_S=2.0, abs_lam=7.3e-3,  C24=0.1,  C26=0.1,  C28=0.1,  alpha_up=4.0/3.0), True,  True),
        ("5_VIABLE_Weak",  dict(s0=1.0/0.18,W0=3.0,  A1=1.0, kappa_S=2.0, abs_lam=6.5e-3,  C24=0.1,  C26=0.1,  C28=0.1,  alpha_up=4.0/3.0), True,  True),
    ]
    res_map = {}
    for label, p, fsign, ekc in benches:
        r = solve_4field_vacuum(p, fix_cK3_sign=fsign, enforce_kcone=ekc)
        res_map[label] = r
        print(
            f"\n[{label}] res={r['max_res']:.1e} | gs={r['gs']:.5f} (ds/s0={r['ds_rel']:+.2e}) | "
            f"Vol={r['Vol']:.3e} | tau1={r['tau1']:.3f}, tau7={r['tau7']:.3f}, tau2={r['tau2']:+.3f}, Kcone={r['kcone']:+.3f}"
        )
        print(f"  eps_a'={r['eps_ap']:.2e}, |V_sub|/V_a'3={r['eps_sub']:.2e}, M_s={r['M_s_GeV']:.2e} GeV, m3/2={r['m32_eV']:.2e} eV, pos_def={r['pos_def']}")
        for k in range(4):
            print(
                f"  Mode {k}: m={r['masses_eV'][k]:.3e} eV (lam={r['lams_m'][k]:.2e} m) | "
                f"dlns={r['V_u_eig'][0,k]:+.2e}, dlnt1={r['V_u_eig'][1,k]:+.2e}, dlnt7={r['V_u_eig'][3,k]:+.2e}, dlnV={r['V_q_eig'][2,k]:+.2e}"
            )
        for ek in ['D2', 'D7', 'D3_fixv', 'D3_scv']:
            o = r['obs'][ek]
            m0, m1 = o['modes'][0], o['modes'][1]
            print(
                f"    {ek:7s}: eta_MIC={o['eta_mic']:+.2e} | eta_EW={o['eta_ew']:+.2e} | "
                f"Cas={o['cas_limb']:.2e} | F52={o['ew52']:.2e} | aN0={m0['aN']:.2e}, aN1={m1['aN']:.2e}"
            )

    # Assertions on benchmark physics
    assert res_map['1a_DD_ext_pub']['kcone'] < 0 and res_map['1a_DD_ext_pub']['tau2'] < 0
    assert res_map['1a_DD_ext_pub']['lams_m'][0] > 100.0 * LEE2020_LAM_1
    assert res_map['1b_DD_ext_rep']['kcone'] > 0 and res_map['1b_DD_ext_rep']['tau2'] > 0
    assert res_map['1b_DD_ext_rep']['lams_m'][0] > 300.0 * LEE2020_LAM_1
    assert res_map['1b_DD_ext_rep']['lams_m'][1] > 60.0 * LEE2020_LAM_1
    assert res_map['1b_DD_ext_rep']['obs']['D2']['ew52'] > 1000.0 * F52_LEE2020_REF
    assert res_map['1b_DD_ext_rep']['obs']['D3_scv']['ew52'] > F52_LEE2020_REF
    assert abs(res_map['2_DD_int_rep']['obs']['D3_fixv']['eta_mic']) > 1e9 * ETA_MIC_2SIG
    assert abs(res_map['3_ADD_rep']['obs']['D3_fixv']['eta_mic']) > 1e11 * ETA_MIC_2SIG
    assert res_map['3_ADD_rep']['obs']['D3_scv']['cas_limb'] > 1e4 * CASSINI_2SIG

    # Filzinger 2023 oscillating-clock amplitude for ADD Mode 0 (m0 = 1.87e-18 eV in [1e-24, 1e-17] eV!)
    m0_add = res_map['3_ADD_rep']['masses_eV'][0]
    de0_D2 = abs(res_map['3_ADD_rep']['obs']['D2']['modes'][0]['d_e'])
    phi_DM_amp = np.sqrt(rho_DM_eV4) / (M_P_GeV * eV_per_GeV * m0_add)
    dalpha_amp_D2 = de0_D2 * phi_DM_amp
    print(f"\n[ADD ULDM Clock Check] m0={m0_add:.3e} eV, |d_e^(0)(D2)|={de0_D2:.3f}, phi_DM={phi_DM_amp:.3e} => (da/a)_amp(f_DM=1)={dalpha_amp_D2:.3e}")
    assert dalpha_amp_D2 > 1e-13

    # Viable benchmarks pass ALL bounds + BBN > 50 TeV for 4_VIABLE_BBN
    vb = res_map['4_VIABLE_BBN']
    assert vb['kcone'] > 0 and vb['tau2'] > 15.0 and vb['masses_eV'][0] > 5.0e13
    for ek in ['D2', 'D7', 'D3_fixv', 'D3_scv']:
        assert vb['obs'][ek]['eta_mic'] == 0.0 and vb['obs'][ek]['ew52'] == 0.0 and vb['obs'][ek]['cas_limb'] == 0.0

    # 3. Uplift robustness check (anti-D3 4/3, F-term 2, T-brane 8/3) on 1b_DD_ext_rep
    print("\n--- 3. UPLIFT ROBUSTNESS ON K-CONE-REPAIRED DD_EXTREME ---")
    uplift_m0 = []
    for au_lbl, au in [("anti-D3 (4/3)", 4.0 / 3.0), ("F-term (2)", 2.0), ("T-brane (8/3)", 8.0 / 3.0)]:
        p_u = dict(s0=10.0, W0=3.0, A1=1.0, kappa_S=2.0, abs_lam=5.5e-3, C24=0.1, C26=0.1, C28=0.1, alpha_up=au)
        ru = solve_4field_vacuum(p_u, fix_cK3_sign=True, enforce_kcone=True)
        uplift_m0.append(ru['masses_eV'][0])
        print(
            f"  {au_lbl:14s}: res={ru['max_res']:.1e} | Vol={ru['Vol']:.3e} | "
            f"m0={ru['masses_eV'][0]:.3e} eV (lam0={ru['lams_m'][0]*1e3:.2f} mm) | "
            f"m1={ru['masses_eV'][1]:.3e} eV (lam1={ru['lams_m'][1]*1e3:.2f} mm)"
        )
    assert uplift_m0[0] > uplift_m0[1] > uplift_m0[2], "Uplift softening monotonicity check failed"

    # 4. Exact Critical Volume Viability Boundaries V_crit (W0=10, tau7~20-25, alpha_up=4/3)
    print("\n--- 4. EXACT VIABILITY BOUNDARIES V_crit ON POLYTOPE #1206 (W0=10, tau7~20-25) ---")
    def scan_pt(s0_v):
        gs_v = 1.0 / s0_v
        t1_est = (1.5 * float(XI)) ** (2.0 / 3.0) * s0_v
        t7_tgt = max(25.0, 2.5 * t1_est)
        cK = np.sqrt(t1_est / (2.0 * t7_tgt))
        cl_est = np.sqrt(2.0) * (0.35 + 0.35 + 0.35 / (4.0 * (1.0 - cK)))
        abs_lam_v = np.sqrt(t7_tgt * gs_v) * cl_est / (12.0 * 100.0)
        p_s = dict(s0=s0_v, W0=10.0, A1=1.0, kappa_S=2.0, abs_lam=abs_lam_v, C24=0.35, C26=0.35, C28=0.35, alpha_up=4.0 / 3.0)
        return solve_4field_vacuum(p_s, fix_cK3_sign=True, enforce_kcone=True)

    for ek, br in [('D2', (8.5, 9.6)), ('D7', (8.5, 9.6)), ('D3_scv', (9.2, 10.3))]:
        s_star = brentq(lambda s: np.log(max(scan_pt(s)['obs'][ek]['ew52'], 1e-300)) - np.log(F52_LEE2020_REF), br[0], br[1], xtol=2e-4)
        rc = scan_pt(s_star)
        print(
            f"  [Eot-Wash Lee2020 {ek:6s}] gs_c={rc['gs']:.5f} | V_crit={rc['Vol']:.3e} | "
            f"m0={rc['masses_eV'][0]*1e3:.3f} meV (lam0={rc['lams_m'][0]*1e6:.2f} um) | "
            f"m1={rc['masses_eV'][1]*1e3:.3f} meV (lam1={rc['lams_m'][1]*1e6:.2f} um)"
        )
        assert rc['Vol'] < 4.9e20, f"Expected V_crit < DD_extreme for {ek}"

    for ek in ['D2', 'D7', 'D3_fixv']:
        s_star = brentq(lambda s: np.log(max(abs(scan_pt(s)['obs'][ek]['eta_mic']), 1e-300)) - np.log(ETA_MIC_2SIG), 11.7, 12.6, xtol=2e-4)
        rc = scan_pt(s_star)
        print(
            f"  [MICROSCOPE-2022 {ek:7s}] gs_c={rc['gs']:.5f} | V_crit={rc['Vol']:.3e} | "
            f"m0={rc['masses_eV'][0]:.3e} eV (lam0={rc['lams_m'][0]/1e3:.2f} km) | eta_MIC={rc['obs'][ek]['eta_mic']:+.3e}"
        )

    # 5. KKLT 2406.13751 Examples 1-5 Audit
    print("\n--- 5. KKLT CANDIDATE dS VACUA AUDIT (arXiv:2406.13751, Examples 1-5) ---")
    kklt_data = [
        (1, 8, 150, 0.0657, 0.0115,  1.937e-19,  8.616),
        (2, 8, 150, 0.0571, 0.00490, 1.692e-20, 14.658),
        (3, 8, 150, 0.0442, 0.0222,  4.983e-19, 16.030),
        (4, 5,  93, 0.0404, 0.0539,  2.341e-15, 26.157),
        (5, 5,  93, 0.0466, 0.0304,  2.113e-15,  9.539),
    ]
    for idx, h21, h11, gs, W0, V0, rat in kklt_data:
        H_dS = np.sqrt(V0 / 3.0) * M_P_GeV
        m_min = rat * H_dS
        lam_max = hbar_c_eV_m / (m_min * eV_per_GeV)
        assert m_min > 1e9 and V0 / Lambda_obs_Mp4 > 1e100
        print(
            f"  Ex {idx} ({h21},{h11}): gs={gs:.4f}, V0/Lambda_obs={V0/Lambda_obs_Mp4:.2e} | "
            f"m_min={m_min:.3e} GeV | lam_max={lam_max:.3e} m | 52um/lam_max={LEE2020_RMIN_M/lam_max:.2e}"
        )

    # 6. Damour-Polyakov Least Coupling & Geometric-Attractor Competition
    run_damour_polyakov_verification()

    print("\n=============================================================================")
    print("ALL PC-002477 ASSERTIONS AND PRECISION CHECKS PASSED (EXIT 0).")
    print("=============================================================================")


if __name__ == '__main__':
    main()
