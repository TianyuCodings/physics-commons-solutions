#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-7869 (PC-007869):
"Symmetric-matter pressure at three to five times saturation from gold collision flows"

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
Runtime: ~5-10 seconds.

Verifies all five pillars of SOLUTION.md:
  1. First-principles cold (T=0) symmetric nuclear matter (SNM) reconstruction of
     E/A(n), eps(n), P(n), and c_s^2(n) across 8 transport-code families (IBUU,
     SMASH-Bayes, SMASH+MD, JAM2 RQMDv, JAM RQMD.RMF+MD, PHQMD, UrQMD-Bayes,
     Danielewicz pBUU, FOPI-IQMD), including saturation self-checks and exact
     relativistic causality-violation densities n_acausal.
  2. Exact Vlasov-Landau stress-tensor theorem T_{ab}^{MD}[f] for momentum-dependent
     Lorentzian interactions (verified against thermodynamic P_MD(T=0) to <1e-7),
     Rankine-Hugoniot fixed-excitation-energy thermal excess Delta P_th^{MD},
     non-equilibrium two-stream transverse excess Delta P_perp^{MD}, optical-potential
     U_opt(p, n0) / U_opt(inf) structural degeneracy, and exact HRG Gruneisen
     softening (N-only vs IBUU 44 states vs SMASH-like 347 states).
  3. Exact SMASH Eq.(22) linear-response GLS & 2D Wald tension tests (E895 v1 vs v2,
     E895 vs STAR), conditional anticorrelation bias slope dc^2_{[3,4]}/dc^2_{[2,3]},
     and forensic audit of IBUU MDI-230 (arXiv:2607.23195) vs E895 (nucl-ex/0005005).
  4. Exact Fisher information matrix & marginalized information-gain attribution
     across (2,3)n0, (3,4)n0, and (4,5)n0.
  5. Strict published-band intersection failure test (zero assumed error bars),
     DerSimonian-Laird heterogeneity (Q, I^2, tau), unweighted inter-code dispersion,
     and exact first-law + analytical relativistic causality propagation (0 <= c_s^2 <= 1)
     from 4.0 n0 to 4.5 and 5.0 n0.
"""
import math
import time
import numpy as np
from scipy import integrate, optimize, stats

t_start = time.perf_counter()

HBARC = 197.3269804  # MeV fm
MN_938 = 938.0       # SMASH / JAM / PHQMD nucleon mass [MeV]
MN_939 = 938.918     # Average nucleon mass (IBUU) [MeV]

# ==============================================================================
# HELPER FUNCTIONS: EXACT LORENTZIAN INTEGRALS & COLD THERMODYNAMICS
# ==============================================================================
def J_lorentz_closed(x):
    """
    Exact closed-form dimensionless double Fermi-sphere Lorentzian integral:
      J(x) = [1 / (4 pi kF^3 / 3)^2] * int_{|p|<kF} d^3p int_{|p'|<kF} d^3p'
             [ 1 / (1 + (p - p')^2 / Lam^2) ],   x = kF / Lam.
    Algebraically exact (Das et al. PRC 67, 034611 (2003); verified below to <1e-12
    against direct Gauss-Kronrod quadrature).
    """
    if x < 0.15:
        s = 0.0
        for k in range(12):
            ck = ((-1)**k) * (3.0 / 32.0) * (4.0**(k + 3)) * (4.0 / (2*k + 3) - 3.0 / (k + 2) + 1.0 / (k + 3))
            s += ck * (x**(2 * k))
        return s
    return (3.0 / (32.0 * x**6)) * (
        24.0 * x**4
        - 4.0 * x**2
        - 32.0 * x**3 * np.arctan(2.0 * x)
        + (12.0 * x**2 + 1.0) * np.log(1.0 + 4.0 * x**2)
    )

def lorentz_single_S(p, kF, Lam):
    """Exact single Fermi-sphere average S(p; kF, Lam) = (3/(4pi kF^3)) int_{|p'|<kF} d^3p'/(1+(p-p')^2/Lam^2)."""
    if kF <= 0.0:
        return 1.0
    if p < 1e-12 * Lam:
        inner = 4.0 * np.pi * Lam**3 * (kF / Lam - np.arctan(kF / Lam))
    else:
        t1 = ((Lam**2 + kF**2 - p**2) / (2.0 * p * Lam)) * np.log(
            ((p + kF)**2 + Lam**2) / ((p - kF)**2 + Lam**2)
        )
        t2 = 2.0 * kF / Lam - 2.0 * (np.arctan((p + kF) / Lam) - np.arctan((p - kF) / Lam))
        inner = np.pi * Lam**3 * (t1 + t2)
    return inner / ((4.0 / 3.0) * np.pi * kF**3)

def J_lorentz_quad(x):
    """Independent 1D quadrature verification of J(x)."""
    val, _ = integrate.quad(
        lambda y: 3.0 * y**2 * lorentz_single_S(y * x, x, 1.0),
        0.0, 1.0, epsabs=1e-13, epsrel=1e-13
    )
    return val

def ekin_nonrel(n, m=MN_939):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    return 0.6 * kF**2 / (2.0 * m)

def ekin_rel(n, m=MN_938):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    EF = np.sqrt(kF**2 + m**2)
    eps = 4.0 / (16.0 * np.pi**2 * HBARC**3) * (
        kF * EF * (2.0 * kF**2 + m**2) - m**4 * np.arcsinh(kF / m)
    )
    return eps / n - m

def Pkin_rel(n, m=MN_938):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    EF = np.sqrt(kF**2 + m**2)
    return 4.0 / (48.0 * np.pi**2 * HBARC**3) * (
        kF * EF * (2.0 * kF**2 - 3.0 * m**2) + 3.0 * m**4 * np.arcsinh(kF / m)
    )

def thermo_from_EA(EA_fn, u_grid, n0, m=MN_939):
    """Exact T=0 SNM thermodynamics from energy per nucleon E/A(n) = eps/n - m."""
    dn = 1e-4 * n0
    def P_of_n(n):
        return n**2 * (EA_fn(n + dn) - EA_fn(n - dn)) / (2.0 * dn)
    def eps_of_n(n):
        return n * (m + EA_fn(n))
    def cs2_of_n(n):
        dP = (P_of_n(n + dn) - P_of_n(n - dn)) / (2.0 * dn)
        deps = (eps_of_n(n + dn) - eps_of_n(n - dn)) / (2.0 * dn)
        return dP / deps
    EA0 = EA_fn(n0)
    P0 = P_of_n(n0)
    K0 = 9.0 * n0**2 * (EA_fn(n0 + dn) - 2.0 * EA_fn(n0) + EA_fn(n0 - dn)) / (dn**2)
    out = {}
    for u in u_grid:
        n = u * n0
        out[u] = dict(EA=EA_fn(n), eps=eps_of_n(n), P=P_of_n(n), cs2=cs2_of_n(n))
    # Find causality-violation density n_acausal in [1.1, 5.5] n0 if any
    us_coarse = np.linspace(1.5, 5.5, 17)
    cs2_coarse = np.array([cs2_of_n(u * n0) for u in us_coarse])
    idx_ac = np.where(cs2_coarse > 1.0)[0]
    u_ac = None
    if len(idx_ac) > 0:
        i0 = idx_ac[0]
        u_ac = optimize.brentq(lambda u: cs2_of_n(u * n0) - 1.0, us_coarse[max(0, i0 - 1)], us_coarse[i0])
    return dict(EA0=EA0, P0=P0, K0=K0, grid=out, u_acausal=u_ac, P_fn=P_of_n, eps_fn=eps_of_n, cs2_fn=cs2_of_n)

# Verify J_lorentz_closed against quadrature
max_J_err = max(abs(J_lorentz_closed(x) - J_lorentz_quad(x)) for x in [0.1, 0.4, 1.0, 2.0, 3.5])
assert max_J_err < 1e-12, f"J_lorentz closed form mismatch: {max_J_err}"
print(f"[CHECK 0] Closed-form Lorentzian double integral J(x) verified to {max_J_err:.2e}")

# ==============================================================================
# PILLAR 1: FIRST-PRINCIPLES COLD SNM RECONSTRUCTION & CAUSALITY AUDIT
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 1: EXACT COLD SNM P(n), eps(n), c_s^2(n) & CAUSALITY AUDIT ACROSS TRANSPORT CODES")
print("=" * 96)

u_grid = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]

# 1a. IBUU MDI-230 (arXiv:2607.23195 & arXiv:2604.27678 Eq.(IMDIU))
# Parameters: rho0=0.16 fm^-3, A_l0=A_u0=-66.963 MeV, B=141.963 MeV, sigma=1.2652,
# C_l0=-60.486 MeV, C_u0=-99.702 MeV, Lambda=2.424 p_f0.
n0_ibuu = 0.16
pF0_ibuu = (1.5 * np.pi**2 * n0_ibuu)**(1.0 / 3.0) * HBARC
Lam_ibuu = 2.424 * pF0_ibuu
C_ibuu = -60.486 - 99.702  # -160.188 MeV

def EA_ibuu_mdi230(n):
    u = n / n0_ibuu
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    return (ekin_nonrel(n, MN_939)
            + (-66.963 / 2.0) * u
            + (141.963 / (1.2652 + 1.0)) * (u**1.2652)
            + 0.5 * C_ibuu * u * J_lorentz_closed(kF / Lam_ibuu))

def make_mid(alpha, beta, xi, n0=0.16, m=MN_939):
    return lambda n: ekin_nonrel(n, m) + 0.5 * alpha * (n / n0) + (beta / (xi + 1.0)) * ((n / n0)**xi)

# 1b. SMASH+MD (arXiv:2405.09889 Table 1: SM, MM, HM)
def make_smash_md(A, B, tau, C, Lam_invfm, n0=0.168, m=MN_938):
    Lam = Lam_invfm * HBARC
    def EA(n):
        u = n / n0
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        return ekin_rel(n, m) + 0.5 * A * u + (B / (tau + 1.0)) * (u**tau) + C * u * J_lorentz_closed(kF / Lam)
    return EA

# 1c. JAM2 RQMDv Vector (arXiv:2109.07594 Table 1: MS2, MH2, MS1, MH1)
def make_jam2_vec(alpha, beta, gamma, C1, C2, mu1, mu2, n0=0.168, m=MN_938):
    def EA(n):
        u = n / n0
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        md = 0.5 * C1 * u * J_lorentz_closed(kF / (mu1 * HBARC))
        if C2 != 0.0:
            md += 0.5 * C2 * u * J_lorentz_closed(kF / (mu2 * HBARC))
        return ekin_rel(n, m) + 0.5 * alpha * u + (beta / (gamma + 1.0)) * (u**gamma) + md
    return EA

# 1d. JAM RQMD.RMF+MD (arXiv:2004.05550 Table 1: MD2 bestfit, MD4, NS1, NS2)
def make_jam_rmf(gs, gv, g2, g3, bgs, bgv, Lams, Lamv, n0=0.168, m=MN_938, ms=550.0, mv=783.0):
    Lams_MeV = Lams * 1000.0 if Lams is not None else None
    Lamv_MeV = Lamv * 1000.0 if Lamv is not None else None
    g2_MeV = g2 * HBARC
    Cs_loc = (gs / ms)**2
    Cv_loc = (gv / mv)**2
    Cs_md = (bgs / ms)**2 if bgs is not None else 0.0
    Cv_md = (bgv / mv)**2 if bgv is not None else 0.0
    gx, gw = np.polynomial.legendre.leggauss(24)
    xi = 0.5 * (gx + 1.0); wi = 0.5 * gw

    def k_ang(p, pp, Lam):
        if p < 1e-12 or pp < 1e-12:
            return 1.0 / (1.0 + (p**2 + pp**2) / Lam**2)
        return (Lam**2 / (4.0 * p * pp)) * np.log(((p + pp)**2 + Lam**2) / ((p - pp)**2 + Lam**2))

    def solve_n(n):
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        p = xi * kF
        dp_w = (2.0 / np.pi**2) * (p**2) * (kF * wi)
        rho_v = np.sum(dp_w)
        Ks = np.array([[k_ang(pi, pj, Lams_MeV) for pj in p] for pi in p]) if Cs_md > 0 else None
        Kv = np.array([[k_ang(pi, pj, Lamv_MeV) for pj in p] for pi in p]) if Cv_md > 0 else None
        mstar = np.full_like(p, 0.7 * m)
        sigma = 0.0
        for _ in range(80):
            Estar = np.sqrt(mstar**2 + p**2)
            fac = mstar / Estar
            rho_s = np.sum(dp_w * fac)
            for _s in range(15):
                f_sig = ms**2 * sigma + g2_MeV * sigma**2 + g3 * sigma**3 - gs * rho_s
                df_sig = ms**2 + 2.0 * g2_MeV * sigma + 3.0 * g3 * sigma**2
                sigma -= f_sig / df_sig
            Vs_md = Cs_md * (Ks @ (dp_w * fac)) if Cs_md > 0 else np.zeros_like(p)
            mstar_new = m - gs * sigma - Vs_md
            if np.max(np.abs(mstar_new - mstar)) < 1e-10:
                mstar = mstar_new
                break
            mstar = 0.5 * mstar + 0.5 * mstar_new
        Estar = np.sqrt(mstar**2 + p**2)
        fac = mstar / Estar
        Vs_md = Cs_md * (Ks @ (dp_w * fac)) if Cs_md > 0 else np.zeros_like(p)
        V0_md = Cv_md * (Kv @ dp_w) if Cv_md > 0 else np.zeros_like(p)
        V0_loc = Cv_loc * rho_v
        U_sig = 0.5 * ms**2 * sigma**2 + (g2_MeV / 3.0) * sigma**3 + (g3 / 4.0) * sigma**4
        e_MeV4 = np.sum(dp_w * (Estar + 0.5 * V0_loc + 0.5 * V0_md + 0.5 * fac * Vs_md)) + U_sig
        return e_MeV4 / rho_v - m, mstar[-1] / m

    return (lambda n: solve_n(n)[0]), solve_n

# 1e. SMASH-Bayes non-MD MAP (arXiv:2208.11996 Eqs.(221)-(266), Fig. 12 MAP: K0=285, c23=0.49, c34=-0.03, c45=0.30)
def build_smash_bayes_map(K0_target=285.0, c2_23=0.49, c2_34=-0.03, c2_45=0.30):
    n0 = 0.166; m = MN_938; E_bin = -15.65
    kF0 = (1.5 * np.pi**2 * n0)**(1.0 / 3.0) * HBARC
    EF0 = np.sqrt(kF0**2 + m**2)
    Pkin0 = Pkin_rel(n0, m)
    Ekin0 = ekin_rel(n0, m)
    R1 = -Pkin0 / n0 - (E_bin - Ekin0)
    R2 = (K0_target / 9.0 - kF0**2 / (3.0 * EF0)) + 2.0 * Pkin0 / n0
    gamma = R2 / R1
    B = R1 * (gamma + 1.0) / (gamma - 1.0)
    A = 2.0 * (-Pkin0 / n0 - B * gamma / (gamma + 1.0))

    def dPkin_dn(n):
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        return kF**2 / (3.0 * np.sqrt(kF**2 + m**2))
    def EF_of_n(n):
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        return np.sqrt(kF**2 + m**2)

    u2 = 2.0
    y_cur = [A * u2 + B * (u2**gamma), n0 * (0.5 * A * u2**2 + (B / (gamma + 1.0)) * (u2**(gamma + 1.0)))]
    segs = []
    for (ua, ub), c2 in zip([(2.0, 3.0), (3.0, 4.0), (4.0, 5.2)], [c2_23, c2_34, c2_45]):
        sol = integrate.solve_ivp(
            lambda n, y, c2=c2: [(c2 * (EF_of_n(n) + y[0]) - dPkin_dn(n)) / n, y[0]],
            [ua * n0, ub * n0], y_cur, dense_output=True, rtol=1e-11, atol=1e-13
        )
        segs.append((ua * n0, ub * n0, c2, sol))
        y_cur = sol.y[:, -1].tolist()

    out = {}
    for u in u_grid:
        n = u * n0
        if u <= 2.0:
            U = A * u + B * (u**gamma)
            Vint = n0 * (0.5 * A * u**2 + (B / (gamma + 1.0)) * (u**(gamma + 1.0)))
            dU = (A + B * gamma * u**(gamma - 1.0)) / n0
            cs2 = (dPkin_dn(n) + n * dU) / (EF_of_n(n) + U)
        else:
            for na, nb, c2, sol in segs:
                if na - 1e-12 <= n <= nb + 1e-12:
                    U, Vint = sol.sol(n)
                    cs2 = c2
                    break
        eps = n * (m + ekin_rel(n, m)) + Vint
        P = Pkin_rel(n, m) + n * U - Vint
        out[u] = dict(EA=eps / n - m, eps=eps, P=P, cs2=cs2)
    return out, (A, B, gamma)

# Evaluate all analytical models
analytic_list = [
    ("IBUU MDI-230 (2607.23195)",        0.160, MN_939, EA_ibuu_mdi230, -16.0, 230.0),
    ("IBUU MID-soft K210 (2607.23195)",  0.160, MN_939, make_mid(-303.32, 250.06, 1.21, 0.16, MN_939), -16.4, 214.5),
    ("IBUU MID-stiff K380 (2607.23195)", 0.160, MN_939, make_mid(-123.03, 69.77, 2.01, 0.16, MN_939), -16.2, 379.3),
    ("SMASH+MD SM K215 (2405.09889)",    0.168, MN_938, make_smash_md(-108.6, 136.8, 1.26, -63.6, 2.13), -15.9, 218.8),
    ("SMASH+MD MM K290 (2405.09889)",    0.168, MN_938, make_smash_md(-29.3, 57.2, 1.76, -63.6, 2.13), -16.1, 289.8),
    ("SMASH+MD HM K380 (2405.09889)",    0.168, MN_938, make_smash_md(-11.13, 38.28, 2.40, -63.12, 2.12), -16.0, 380.3),
    ("JAM2 RQMDv MS2 K210 (2109.07594)", 0.168, MN_938, make_jam2_vec(-515.7, 590.6, 1.071, -399.0, 367.3, 2.02, 1.0), -15.3, 233.2),
    ("JAM2 RQMDv MH2 K380 (2109.07594)", 0.168, MN_938, make_jam2_vec(-13.12, 88.85, 1.674, -399.0, 367.3, 2.02, 1.0), -16.0, 375.5),
    ("JAM2 RQMDv MS1 K210 (2109.07594)", 0.168, MN_938, make_jam2_vec(-233.1, 313.7, 1.109, -169.8, 0.0, 3.23, 1.0), -16.2, 206.4),
    ("JAM2 RQMDv MH1 K380 (2109.07594)", 0.168, MN_938, make_jam2_vec(38.95, 41.71, 2.273, -169.8, 0.0, 3.23, 1.0), -16.2, 376.4),
    ("PHQMD S K200 (2507.14255)",        0.168, MN_938, make_mid(-383.5, 329.5, 1.15, 0.168, MN_938), -15.6, 192.2),
    ("PHQMD H K380 (2507.14255)",        0.168, MN_938, make_mid(-125.3, 71.0, 2.00, 0.168, MN_938), -16.1, 380.3),
]
ea_md2, sol_md2 = make_jam_rmf(9.233, 3.888, 4.012, 5.520, 2.502, 10.43, 0.4897, 2.489)
ea_md4, sol_md4 = make_jam_rmf(4.059, 5.632, -160.3, 2684.0, 5.544, 3.926, 0.704, 4.252)
ea_ns1, sol_ns1 = make_jam_rmf(6.448, 6.859, -38.0, 339.6, None, None, None, None)
ea_ns2, sol_ns2 = make_jam_rmf(7.902, 6.859, 44.31, 21.99, None, None, None, None)
analytic_list += [
    ("JAM RMF MD2 bestfit (2004.05550)", 0.168, MN_938, ea_md2, -16.0, 383.7),
    ("JAM RMF MD4 soft (2004.05550)",    0.168, MN_938, ea_md4, -16.0, 210.1),
    ("JAM RMF NS1 K380 (2004.05550)",    0.168, MN_938, ea_ns1, -16.0, 380.0),
    ("JAM RMF NS2 K210 (2004.05550)",    0.168, MN_938, ea_ns2, -16.0, 210.0),
]

res_models = {}
for name, n0, m, fn, ea_exp, k0_exp in analytic_list:
    r = thermo_from_EA(fn, u_grid, n0, m)
    res_models[name] = r
    assert abs(r["P0"]) < 0.35, f"Saturation pressure failed for {name}: {r['P0']}"
    assert abs(r["EA0"] - ea_exp) < 0.15, f"EA0 mismatch for {name}: {r['EA0']} vs {ea_exp}"
    assert abs(r["K0"] - k0_exp) < 1.0, f"K0 mismatch for {name}: {r['K0']} vs {k0_exp}"
    ac_str = f"acausal>{r['u_acausal']:.2f}n0" if r["u_acausal"] is not None else "causal<=5.5n0"
    print(f"  {name:36s} | EA0={r['EA0']:+6.2f} P0={r['P0']:+5.2f} K0={r['K0']:5.1f} | "
          f"P(2,3,4,5)={r['grid'][2.0]['P']:5.1f},{r['grid'][3.0]['P']:5.1f},{r['grid'][4.0]['P']:5.1f},{r['grid'][5.0]['P']:6.1f} | {ac_str}")

# Verify exact m*/m of JAM RMF MD2 and MD4
_, ms_md2 = sol_md2(0.168)
_, ms_md4 = sol_md4(0.168)
assert abs(ms_md2 - 0.65) < 0.01 and abs(ms_md4 - 0.83) < 0.01

# SMASH-Bayes MAP check
sb_map, (A_sb, B_sb, g_sb) = build_smash_bayes_map()
assert abs(sb_map[2.0]["P"] - 18.7) < 0.2 and abs(sb_map[3.0]["P"] - 108.7) < 0.2
assert abs(sb_map[4.0]["P"] - 102.7) < 0.2 and abs(sb_map[5.0]["P"] - 164.7) < 0.2
print(f"  {'SMASH-Bayes MAP (2208.11996)':36s} | A={A_sb:.1f} B={B_sb:.1f} g={g_sb:.3f} | "
      f"P(2,3,4,5)={sb_map[2.0]['P']:5.1f},{sb_map[3.0]['P']:5.1f},{sb_map[4.0]['P']:5.1f},{sb_map[5.0]['P']:6.1f} | spinodal (3,4)n0")

# 1f. Exact causality check of SMASH+MD HADES-Bayes (arXiv:2409.16927 anc/EOS_comparison.txt)
# Verbatim grid points sampled from anc/EOS_comparison.txt (rho/rho0, P_mean [MeV/fm^3], 1-sigma half-width):
smash_md_hades_table = np.array([
    [1.006,   0.04, 0.01],
    [1.253,   2.48, 0.04],
    [1.500,   7.47, 0.13],
    [1.747,  15.46, 0.30],
    [1.994,  26.70, 0.59],
    [2.241,  42.61, 1.01],
    [2.488,  63.13, 1.63],
    [2.735,  89.42, 2.47],
    [2.982, 122.40, 3.59],
    [3.265, 169.92, 5.29],
    [3.512, 217.82, 7.11],
    [3.759, 275.04, 9.35],
    [4.006, 342.98, 12.15],
    [4.253, 421.15, 15.50],
    [4.500, 509.22, 19.32],
])
def first_law_eps_cs2(u_arr, P_arr, n0=0.168, m=MN_938, E_sat=-16.0):
    n = u_arr * n0
    integ = P_arr / (n**2)
    I = np.zeros_like(u_arr)
    for i in range(1, len(u_arr)):
        I[i] = I[i - 1] + 0.5 * (integ[i - 1] + integ[i]) * (n[i] - n[i - 1])
    eps = n * (m + E_sat + I)
    cs2 = np.gradient(P_arr, eps)
    return eps, cs2

eps_2409, cs2_2409 = first_law_eps_cs2(smash_md_hades_table[:, 0], smash_md_hades_table[:, 1], n0=0.168)
idx_ac_2409 = np.where(cs2_2409 > 1.0)[0][0]
u_ac_2409 = np.interp(1.0, cs2_2409[idx_ac_2409-1:idx_ac_2409+1], smash_md_hades_table[idx_ac_2409-1:idx_ac_2409+1, 0])
assert 3.70 <= u_ac_2409 <= 3.85, f"Unexpected 2409.16927 causality crossing: {u_ac_2409}"
print(f"  {'SMASH+MD HADES-Bayes (2409.16927)':36s} | K0=348.2 | P(2,3,4,4.5)=26.7,122.4,343.0,509.2 | acausal>{u_ac_2409:.2f}n0 (cs2@4n0={np.interp(4.0, smash_md_hades_table[:,0], cs2_2409):.3f})")

# Verify key causality crossings of parametric stiff EOSs
assert abs(res_models["SMASH+MD HM K380 (2405.09889)"]["u_acausal"] - 3.25) < 0.05
assert abs(res_models["JAM2 RQMDv MH1 K380 (2109.07594)"]["u_acausal"] - 3.45) < 0.05
assert abs(res_models["IBUU MID-stiff K380 (2607.23195)"]["u_acausal"] - 3.68) < 0.05
assert abs(res_models["PHQMD H K380 (2507.14255)"]["u_acausal"] - 3.70) < 0.05
assert res_models["IBUU MDI-230 (2607.23195)"]["u_acausal"] is None
assert res_models["JAM RMF MD2 bestfit (2004.05550)"]["u_acausal"] is None
assert res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["u_acausal"] is None

# ==============================================================================
# PILLAR 2: VLASOV-LANDAU MD STRESS THEOREM, OPTICAL POTENTIAL DEGENERACY & HRG
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 2: VLASOV-LANDAU MD STRESS TENSOR, U_opt(inf) DEGENERACY & HRG GRUNEISEN SOFTENING")
print("=" * 96)

def K_iso_ang(p, pp, Lam):
    s_min = (p - pp)**2 / Lam**2
    s_max = (p + pp)**2 / Lam**2
    if s_max - s_min < 1e-12:
        s = 0.5 * (s_min + s_max)
        return (1.0 / 3.0) / (1.0 + s) + (2.0 / 3.0) / (1.0 + s)**2
    ant = lambda s: (1.0 / 3.0) * np.log(1.0 + s) - (2.0 / 3.0) / (1.0 + s)
    return (ant(s_max) - ant(s_min)) / (s_max - s_min)

def K_E_ang(p, pp, Lam):
    s_min = (p - pp)**2 / Lam**2
    s_max = (p + pp)**2 / Lam**2
    if s_max - s_min < 1e-12:
        return 1.0 / (1.0 + 0.5 * (s_min + s_max))
    return (np.log(1.0 + s_max) - np.log(1.0 + s_min)) / (s_max - s_min)

def P_MD_T0_thermo(n, n0, C_eff, Lam):
    dn = 1e-5 * n0
    def emd(nn):
        kF = (1.5 * np.pi**2 * nn)**(1.0 / 3.0) * HBARC
        return 0.5 * C_eff * (nn / n0) * J_lorentz_closed(kF / Lam)
    return n**2 * (emd(n + dn) - emd(n - dn)) / (2.0 * dn)

# 2a. Verify exact Vlasov-Landau stress-tensor identity at T=0
gx40, gw40 = np.polynomial.legendre.leggauss(40)
xi40 = 0.5 * (gx40 + 1.0); wi40 = 0.5 * gw40
max_vlasov_err = 0.0
for u in [1.0, 2.0, 3.0, 4.0]:
    n = u * n0_ibuu
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    p = xi40 * kF
    w_n = (2.0 / (np.pi**2 * HBARC**3)) * (p**2) * (kF * wi40)
    Kmat = np.array([[K_iso_ang(pi, pj, Lam_ibuu) for pj in p] for pi in p])
    P_vl = (C_ibuu / (2.0 * n0_ibuu)) * (w_n @ Kmat @ w_n)
    P_th = P_MD_T0_thermo(n, n0_ibuu, C_ibuu, Lam_ibuu)
    max_vlasov_err = max(max_vlasov_err, abs(P_vl - P_th))
assert max_vlasov_err < 1e-7, f"Vlasov-Landau identity error: {max_vlasov_err}"
print(f"[CHECK 2a] Vlasov-Landau MD stress-tensor identity verified at T=0 (1-4 n0) to {max_vlasov_err:.2e} MeV/fm^3")

# 2b. Exact Rankine-Hugoniot (fixed excitation energy e_th) excess thermal pressure
def solve_fixed_eth_md(n, eth, n0, C_list, Lam_list, m=MN_939, rel_kin=False):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    if rel_kin:
        ekin0 = ekin_rel(n, m)
        Pkin0 = Pkin_rel(n, m)
    else:
        ekin0 = 0.6 * kF**2 / (2.0 * m)
        Pkin0 = (2.0 / 5.0) * (kF**2 / (2.0 * m)) * n
    emd0 = sum(0.5 * C * (n / n0) * J_lorentz_closed(kF / Lam) for C, Lam in zip(C_list, Lam_list))
    Pmd0 = sum(P_MD_T0_thermo(n, n0, C, Lam) for C, Lam in zip(C_list, Lam_list))
    p_max = max(kF * 3.5, 4500.0)
    gx, gw = np.polynomial.legendre.leggauss(64)
    p = 0.5 * (gx + 1.0) * p_max; dp = 0.5 * gw * p_max
    g_w = (2.0 / (np.pi**2 * HBARC**3)) * (p**2) * dp
    ekin_p = (np.sqrt(p**2 + m**2) - m) if rel_kin else (p**2 / (2.0 * m))
    v_p = (p / np.sqrt(p**2 + m**2)) if rel_kin else (p / m)
    KE_list = [np.array([[K_E_ang(pi, pj, Lam) for pj in p] for pi in p]) for Lam in Lam_list]
    KP_list = [np.array([[K_iso_ang(pi, pj, Lam) for pj in p] for pi in p]) for Lam in Lam_list]

    def state_T(T, use_md):
        def solve_mu(U_p):
            et = ekin_p + U_p
            return optimize.brentq(
                lambda mu: np.sum(g_w / (np.exp(np.clip((et - mu) / T, -500.0, 500.0)) + 1.0)) - n,
                np.min(et) - 35.0 * T, np.max(et) + 25.0 * T, xtol=1e-10
            )
        if not use_md:
            mu = solve_mu(np.zeros_like(p))
            w = g_w / (np.exp(np.clip((ekin_p - mu) / T, -500.0, 500.0)) + 1.0)
            return np.sum(w * ekin_p) / n - ekin0, (1.0 / 3.0) * np.sum(w * p * v_p) - Pkin0
        U_p = np.zeros_like(p)
        for _ in range(60):
            mu = solve_mu(U_p)
            w = g_w / (np.exp(np.clip((ekin_p + U_p - mu) / T, -500.0, 500.0)) + 1.0)
            U_new = sum((C / n0) * (KE @ w) for C, KE in zip(C_list, KE_list))
            if np.max(np.abs(U_new - U_p)) < 1e-8:
                U_p = U_new; break
            U_p = 0.5 * U_p + 0.5 * U_new
        w = g_w / (np.exp(np.clip((ekin_p + U_p - mu) / T, -500.0, 500.0)) + 1.0)
        ek = np.sum(w * ekin_p) / n
        emd = sum((C / (2.0 * n0)) * (w @ KE @ w) for C, KE in zip(C_list, KE_list)) / n
        Pk = (1.0 / 3.0) * np.sum(w * p * v_p)
        Pmd = sum((C / (2.0 * n0)) * (w @ KP @ w) for C, KP in zip(C_list, KP_list))
        return (ek + emd) - (ekin0 + emd0), (Pk + Pmd) - (Pkin0 + Pmd0)

    T_st = optimize.brentq(lambda T: state_T(T, False)[0] - eth, 5.0, 320.0, xtol=1e-5)
    _, Pth_st = state_T(T_st, False)
    T_md = optimize.brentq(lambda T: state_T(T, True)[0] - eth, 5.0, 320.0, xtol=1e-5)
    _, Pth_md = state_T(T_md, True)
    return Pth_md - Pth_st, Pth_st / (n * eth), Pth_md / (n * eth)

for lbl, n0, Cs, Lams, m, rk, u, eth in [
    ("IBUU MDI-230", 0.160, [C_ibuu], [Lam_ibuu], MN_939, False, 3.0, 200.0),
    ("IBUU MDI-230", 0.160, [C_ibuu], [Lam_ibuu], MN_939, False, 3.0, 350.0),
    ("IBUU MDI-230", 0.160, [C_ibuu], [Lam_ibuu], MN_939, False, 4.0, 350.0),
    ("SMASH+MD SM",  0.168, [-127.2], [2.13 * HBARC], MN_938, True, 3.0, 200.0),
    ("JAM2 RQMDv",   0.168, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC], MN_938, True, 3.0, 200.0),
    ("JAM2 RQMDv",   0.168, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC], MN_938, True, 3.0, 350.0),
]:
    dP, g_st, g_md = solve_fixed_eth_md(u * n0, eth, n0, Cs, Lams, m, rk)
    assert dP > 0.0 and g_md > g_st
    print(f"  [Fixed e_th={eth:3.0f} MeV/A, {u:.0f}n0] {lbl:14s}: dP_ex={dP:+5.1f} MeV/fm^3 (Gamma_th: {g_st:.3f} -> {g_md:.3f})")

# 2c. Exact non-equilibrium two-stream transverse pressure excess Delta P_perp^{MD}
def two_stream_dP_perp(n, sqrt_sNN, n0, C_list, Lam_list, m=MN_939):
    p_cm = np.sqrt(max((0.5 * sqrt_sNN * 1000.0)**2 - m**2, 0.0))
    kF_s = (1.5 * np.pi**2 * (0.5 * n))**(1.0 / 3.0) * HBARC
    P_intra = 2.0 * sum(P_MD_T0_thermo(0.5 * n, n0, C, Lam) for C, Lam in zip(C_list, Lam_list))
    rng = np.random.default_rng(2026)
    u1 = rng.uniform(-1.0, 1.0, (50000, 3)); u1 = u1[np.sum(u1**2, axis=1) <= 1.0][:25000] * kF_s
    u2 = rng.uniform(-1.0, 1.0, (50000, 3)); u2 = u2[np.sum(u2**2, axis=1) <= 1.0][:25000] * kF_s
    dqx = u1[:, 0] - u2[:, 0]; dqy = u1[:, 1] - u2[:, 1]; dqz = u1[:, 2] - u2[:, 2] + 2.0 * p_cm
    q2 = dqx**2 + dqy**2 + dqz**2
    P_inter = 0.0
    for C, Lam in zip(C_list, Lam_list):
        s = q2 / Lam**2; sx = dqx**2 / Lam**2
        P_inter += (C / (2.0 * n0)) * (0.5 * n**2) * np.mean(1.0 / (1.0 + s) - 2.0 * sx / (1.0 + s)**2)
    P_cold = sum(P_MD_T0_thermo(n, n0, C, Lam) for C, Lam in zip(C_list, Lam_list))
    return (P_intra + P_inter) - P_cold

dP_ts_ibuu_3 = two_stream_dP_perp(3.0 * 0.160, 3.8, 0.160, [C_ibuu], [Lam_ibuu], MN_939)
dP_ts_smash_3 = two_stream_dP_perp(3.0 * 0.168, 3.8, 0.168, [-127.2], [2.13 * HBARC], MN_938)
dP_ts_jam2_3 = two_stream_dP_perp(3.0 * 0.168, 3.8, 0.168, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC], MN_938)
assert 25.0 < dP_ts_ibuu_3 < 29.0 and 12.0 < dP_ts_smash_3 < 16.0 and 27.0 < dP_ts_jam2_3 < 31.0
print(f"  [Two-stream sNN=3.8 GeV, 3n0] dP_perp^MD: IBUU={dP_ts_ibuu_3:+.1f}, JAM2={dP_ts_jam2_3:+.1f}, SMASH+MD={dP_ts_smash_3:+.1f} MeV/fm^3 (ratio IBUU/SMASH={dP_ts_ibuu_3/dP_ts_smash_3:.2f}x)")

# 2d. Optical potential U_opt(p, n0) & U_opt(inf) structural degeneracy check
def uopt(p, n0, Uloc, Cs, Lams):
    kF0 = (1.5 * np.pi**2 * n0)**(1.0 / 3.0) * HBARC
    return Uloc + sum(C * lorentz_single_S(p, kF0, Lam) for C, Lam in zip(Cs, Lams))

u_ibuu_1 = uopt(1000.0, 0.160, 75.0, [C_ibuu], [Lam_ibuu])
u_smash_1 = uopt(1000.0, 0.168, 28.2, [-127.2], [2.13 * HBARC])
u_jam2_17 = uopt(1700.0, 0.168, 75.73, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC])
assert abs(u_jam2_17 - 60.0) < 0.5, f"JAM2 MH2 U_opt(1.7 GeV) expected ~60 MeV, got {u_jam2_17}"
print(f"  [Optical potential] U(1 GeV): IBUU={u_ibuu_1:+.1f}, SMASH+MD={u_smash_1:+.1f} MeV | JAM2 MH2 U(1.7 GeV)={u_jam2_17:+.1f} MeV (paper: 60 MeV)")

# 2e. Exact HRG Gruneisen softening (N-only vs IBUU 44 states vs SMASH-like 347 states)
def hrg_thermo(T, mu_B, species_list):
    nB = 0.0; nN = 0.0; eps = 0.0; P = 0.0
    gx, gw = np.polynomial.legendre.leggauss(48)
    for name, m, g, B, stat in species_list:
        mu = B * mu_B
        E_max = max(m + 35.0 * T, mu + 35.0 * T)
        p_max = np.sqrt(max(E_max**2 - m**2, 1.0))
        p = 0.5 * (gx + 1.0) * p_max; dp = 0.5 * gw * p_max
        E = np.sqrt(p**2 + m**2)
        arg = np.clip((E - mu) / T, -500.0, 500.0)
        f = (1.0 / np.expm1(np.maximum(arg, 1e-12))) if stat == -1 else (1.0 / (np.exp(arg) + 1.0))
        pref = (g / (2.0 * np.pi**2 * HBARC**3)) * p**2 * dp
        n_s = np.sum(pref * f)
        nB += B * n_s
        if name == "N": nN += n_s
        eps += np.sum(pref * E * f)
        P += np.sum(pref * (p**2 / (3.0 * E)) * f)
    eps_ex = eps - MN_939 * nB
    return nB, eps_ex, P, P / max(eps_ex, 1e-12), 1.0 - nN / max(nB, 1e-12)

sp_N = [("N", 938.918, 4, 1, +1)]
sp_IBUU = [
    ("N", 938.918, 4, 1, +1), ("Delta(1232)", 1232.0, 16, 1, +1),
    ("N*(1440)", 1440.0, 4, 1, +1), ("N*(1535)", 1535.0, 4, 1, +1),
    ("pi", 138.0, 3, 0, -1), ("eta", 547.9, 1, 0, -1), ("rho", 775.3, 9, 0, -1), ("omega", 782.7, 3, 0, -1),
]
sp_SMASH = sp_IBUU + [
    ("N*(1520)", 1520.0, 8, 1, +1), ("Delta(1600)", 1600.0, 16, 1, +1), ("Delta(1620)", 1620.0, 8, 1, +1),
    ("N*(1650)", 1650.0, 4, 1, +1), ("N*(1675)", 1675.0, 12, 1, +1), ("N*(1680)", 1680.0, 12, 1, +1),
    ("Delta(1700)", 1700.0, 16, 1, +1), ("N*(1700)", 1700.0, 8, 1, +1), ("N*(1710)", 1710.0, 4, 1, +1),
    ("N*(1720)", 1720.0, 8, 1, +1), ("Delta(1900)", 1900.0, 8, 1, +1), ("Delta(1905)", 1905.0, 24, 1, +1),
    ("Delta(1910)", 1910.0, 8, 1, +1), ("Delta(1920)", 1920.0, 16, 1, +1), ("Delta(1930)", 1930.0, 24, 1, +1),
    ("Delta(1950)", 1950.0, 32, 1, +1), ("N*(1900)", 1900.0, 8, 1, +1), ("N*(1990)", 1990.0, 16, 1, +1),
    ("K", 495.0, 4, 0, -1), ("K*", 892.0, 12, 0, -1), ("eta'", 957.8, 1, 0, -1),
    ("phi", 1019.5, 3, 0, -1), ("f0/a0", 980.0, 4, 0, -1), ("b1/a1", 1230.0, 27, 0, -1), ("f2/a2", 1300.0, 20, 0, -1),
]
assert sum(g for _, _, g, _, _ in sp_IBUU) == 44 and sum(g for _, _, g, _, _ in sp_SMASH) == 347

for n_u, e_star, cond in [(2.0, 150.0, "HADES 2.4 GeV (2n0, e*=150)"),
                          (3.0, 300.0, "STAR 3.0 GeV  (3n0, e*=300)"),
                          (3.5, 500.0, "AGS/STAR 4 GeV (3.5n0, e*=500)")]:
    nt = n_u * 0.160
    vals_P = {}
    for nm, sp in [("N", sp_N), ("IBUU", sp_IBUU), ("SMASH", sp_SMASH)]:
        mu_of_T = lambda T, sp=sp: optimize.brentq(lambda mu: hrg_thermo(T, mu, sp)[0] - nt, -2000.0, 1400.0, xtol=1e-5)
        T_sol = optimize.brentq(lambda T, sp=sp: hrg_thermo(T, mu_of_T(T, sp), sp)[1] / nt - e_star, 25.0, 350.0, xtol=1e-4)
        _, _, P_th, Gam, f_res = hrg_thermo(T_sol, mu_of_T(T_sol, sp), sp)
        vals_P[nm] = (T_sol, P_th, Gam, f_res)
    print(f"  [HRG {cond:30s}] P_th(N/IBUU/SMASH) = {vals_P['N'][1]:.1f}/{vals_P['IBUU'][1]:.1f}/{vals_P['SMASH'][1]:.1f} MeV/fm^3 "
          f"(dP_IBUU->SMASH={vals_P['SMASH'][1]-vals_P['IBUU'][1]:+.1f}, Gamma={vals_P['IBUU'][2]:.3f}->{vals_P['SMASH'][2]:.3f})")
    if n_u == 2.0:
        assert abs(vals_P["SMASH"][1] - vals_P["IBUU"][1]) < 0.5
    if n_u == 3.5:
        assert vals_P["SMASH"][1] - vals_P["IBUU"][1] < -10.0

# ==============================================================================
# PILLAR 3: SMASH EQ.(22) GLS/WALD TENSION & FORENSIC AUDIT OF arXiv:2607.23195
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 3: SMASH EQ.(22) E895/STAR TENSION, ANTICORRELATION SLOPE & 2607.23195 AUDIT")
print("=" * 96)

# Exact SMASH Eq.(22) linear response matrix (arXiv:2208.11996, Au+Au b=6 fm, protons)
y0_sm = np.array([0.40, 0.04, -0.04, 0.00, 0.04, 0.04])
A_sm = np.array([
    [ 0.35,  0.00],  # dv1/dy' at 2 AGeV
    [ 0.50,  0.14],  # dv1/dy' at 4 AGeV
    [ 0.36,  0.24],  # dv1/dy' at 8 AGeV
    [-0.06,  0.00],  # v2      at 2 AGeV
    [-0.06, -0.03],  # v2      at 4 AGeV
    [-0.03, -0.02],  # v2      at 8 AGeV
])

# Exact E895 experimental values extracted from arXiv:2208.11996 expdata_flow_ElabA.pdf
# (independently verified against original E895 EPS nucl-ex/0005005 Fig.3 & nucl-ex/9903010 Fig.3)
y_E895 = np.array([0.3013, 0.1925, 0.0561, -0.0510, -0.0051, +0.0143])
s_E895 = np.array([0.0300, 0.0190, 0.0056,  0.0034,  0.0030,  0.0046])
s_E895_sys = np.sqrt(s_E895**2 + np.array([0.05, 0.05, 0.03, 0.005, 0.005, 0.005])**2)

def gls(A, y0, y, s):
    W = np.diag(1.0 / s**2)
    cov = np.linalg.inv(A.T @ W @ A)
    th = cov @ (A.T @ W @ (y - y0))
    chi2 = float((y - (y0 + A @ th)).T @ W @ (y - (y0 + A @ th)))
    return th, cov, chi2

th_v1, C_v1, chi2_v1 = gls(A_sm[:3], y0_sm[:3], y_E895[:3], s_E895[:3])
th_v2, C_v2, chi2_v2 = gls(A_sm[3:], y0_sm[3:], y_E895[3:], s_E895[3:])
th_jt, C_jt, chi2_jt = gls(A_sm, y0_sm, y_E895, s_E895)
chi2_wald_stat = float((th_v1 - th_v2).T @ np.linalg.inv(C_v1 + C_v2) @ (th_v1 - th_v2))

th_v1s, C_v1s, _ = gls(A_sm[:3], y0_sm[:3], y_E895[:3], s_E895_sys[:3])
th_v2s, C_v2s, _ = gls(A_sm[3:], y0_sm[3:], y_E895[3:], s_E895_sys[3:])
th_jts, C_jts, chi2_jts = gls(A_sm, y0_sm, y_E895, s_E895_sys)
chi2_wald_sys = float((th_v1s - th_v2s).T @ np.linalg.inv(C_v1s + C_v2s) @ (th_v1s - th_v2s))

assert chi2_wald_stat > 170.0 and chi2_wald_sys > 45.0
print(f"  [E895 v1 vs v2 2D Wald] stat-only: chi2={chi2_wald_stat:.1f} ({np.sqrt(chi2_wald_stat):.1f} sigma); "
      f"+b/pT sys: chi2={chi2_wald_sys:.1f} (p={1-stats.chi2.cdf(chi2_wald_sys,2):.2e}, {np.sqrt(chi2_wald_sys):.1f} sigma)")
print(f"    dv1-only (+sys): c23={th_v1s[0]:+.2f}+/-{np.sqrt(C_v1s[0,0]):.2f}, c34={th_v1s[1]:+.2f}+/-{np.sqrt(C_v1s[1,1]):.2f}")
print(f"    v2-only  (+sys): c23={th_v2s[0]:+.2f}+/-{np.sqrt(C_v2s[0,0]):.2f}, c34={th_v2s[1]:+.2f}+/-{np.sqrt(C_v2s[1,1]):.2f}")

# STAR interpolated Eq.(22) conditional bias slope dc34/dc23
logE = np.log([2.0, 4.0, 8.0])
d0_3 = np.interp(np.log(2.91), logE, y0_sm[:3]); v0_3 = np.interp(np.log(2.91), logE, y0_sm[3:])
Ad_3 = np.array([np.interp(np.log(2.91), logE, A_sm[:3, j]) for j in range(2)])
Av_3 = np.array([np.interp(np.log(2.91), logE, A_sm[3:, j]) for j in range(2)])
A_STAR = np.vstack([Ad_3, A_sm[2], Av_3, A_sm[5]])
y0_STAR = np.array([d0_3, y0_sm[2], v0_3, y0_sm[5]])
y_STAR = np.array([0.3964, 0.1217, -0.0188, +0.0283])
s_STAR = np.array([0.0076, 0.0152, 0.0020, 0.0060])
th_st, C_st, _ = gls(A_STAR, y0_STAR, y_STAR, s_STAR)
slope_34_23 = C_st[0, 1] / C_st[0, 0]
corr_st = C_st[0, 1] / np.sqrt(C_st[0, 0] * C_st[1, 1])
assert slope_34_23 < -2.5 and corr_st < -0.80
print(f"  [STAR Eq.(22) Anticorrelation] corr(c23,c34)={corr_st:+.3f}, conditional slope dc34/dc23={slope_34_23:+.3f}")
print(f"    => Delta c23=-0.20 (MD or 0.6x sigma_NN) shifts c34 by {slope_34_23*(-0.20):+.2f} (-0.03 -> {-0.03 + slope_34_23*(-0.20):+.2f})")

# Forensic audit of IBUU MDI-230 (arXiv:2607.23195 Fig.2 & Fig.4 vs E895 nucl-ex/0005005)
# E895 effective beam energies (nucl-ex/0005005 p.2): 1.85, 3.9, 5.9, 7.9 AGeV -> y_mid = (1/2) arccosh(1 + Elab/m_p)
Elab_e895 = np.array([1.85, 3.9, 5.9, 7.9])
ymid_e895 = 0.5 * np.arccosh(1.0 + Elab_e895 / 0.938272)
# Exact values from nucl-ex/0005005 Fig.1 (F = dpx/dy') & Fig.3 EPS cubic fit (dv1/dy'):
e895_F_dyp = np.array([0.238, 0.205, 0.183, 0.164])
e895_F_err = np.array([0.015, 0.019, 0.016, 0.020])
e895_eps_dv1_dyp = np.array([0.2966, 0.1887, 0.1132, 0.0562])
# Exact values extracted from arXiv:2607.23195 fig2-slope.pdf (axes labeled dv1/dy and dpx/dy):
ibuu_fig2_e895_dv1 = np.array([0.3034, 0.1891, 0.1200, 0.0633])
ibuu_fig2_mdi_dv1  = np.array([0.3370, 0.2589, 0.1779, 0.1165])
ibuu_fig2_mdi_dpx  = np.array([0.2414, 0.2222, 0.1634, 0.1494])
e895_err_dyp_10pct = np.array([0.0300, 0.0190, 0.0110, 0.0056])

rel_over_dyp = (ibuu_fig2_mdi_dv1 - ibuu_fig2_e895_dv1) / ibuu_fig2_e895_dv1 * 100.0
chi2_ibuu_dv1_dyp = float(np.sum(((ibuu_fig2_mdi_dv1 - ibuu_fig2_e895_dv1) / e895_err_dyp_10pct)**2))
chi2_ibuu_dv1_dy  = float(np.sum(((ibuu_fig2_mdi_dv1 - e895_eps_dv1_dyp / ymid_e895) / (e895_err_dyp_10pct / ymid_e895))**2))
chi2_ibuu_F_dyp   = float(np.sum(((ibuu_fig2_mdi_dpx - e895_F_dyp) / e895_F_err)**2))
chi2_ibuu_F_dy    = float(np.sum(((ibuu_fig2_mdi_dpx - e895_F_dyp / ymid_e895) / (e895_F_err / ymid_e895))**2))
assert chi2_ibuu_dv1_dyp / 4.0 > 30.0 and chi2_ibuu_F_dyp / 4.0 < 1.0
print(f"  [Audit 2607.23195] E895 y_mid = {np.round(ymid_e895, 3)}")
print(f"    MDI-230 vs plotted E895 dv1/dy': rel = {np.round(rel_over_dyp, 1)}%, chi2/dof = {chi2_ibuu_dv1_dyp:.1f}/4 ({chi2_ibuu_dv1_dyp/4:.1f})")
print(f"    MDI-230 vs unscaled E895 dv1/dy: chi2/dof = {chi2_ibuu_dv1_dy:.1f}/4 ({chi2_ibuu_dv1_dy/4:.1f})")
print(f"    MDI-230 Fig.2b vs E895 F(y'): chi2/dof = {chi2_ibuu_F_dyp:.2f}/4; vs Fy(y): chi2/dof = {chi2_ibuu_F_dy:.2f}/4")

# ==============================================================================
# PILLAR 4: FISHER INFORMATION & DENSITY-SENSITIVITY ATTRIBUTION (2-5 n0)
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 4: FISHER INFORMATION & MARGINALIZED INFORMATION GAIN ACROSS (2,3), (3,4), (4,5) n0")
print("=" * 96)
# Upper-bound (4,5)n0 Jacobian column from arXiv:2208.11996 Fig.4(c2)-(c3) (|Delta dv1|<=0.03, |Delta v2|<=0.004 over Delta c^2=0.8)
A_3bin = np.array([
    [ 0.35,  0.00,  0.000],
    [ 0.50,  0.14,  0.010],
    [ 0.36,  0.24,  0.038],
    [-0.06,  0.00,  0.000],
    [-0.06, -0.03,  0.000],
    [-0.03, -0.02, -0.005],
])
sig_prior = np.sqrt(1.0 / 12.0)  # Uniform causal prior c_s^2 in [0, 1]
for lbl, sig in [("STAR-like exp precision", np.array([0.015, 0.015, 0.015, 0.005, 0.005, 0.005])),
                 ("With transport sys floor", np.array([0.050, 0.050, 0.050, 0.010, 0.010, 0.010]))]:
    F = A_3bin.T @ np.diag(1.0 / sig**2) @ A_3bin
    cov_post = np.linalg.inv(F + 12.0 * np.eye(3))
    sp = np.sqrt(np.diag(cov_post))
    ig = (1.0 - sp / sig_prior) * 100.0
    fd = np.diag(F)
    print(f"  {lbl:26s}: rel F_kk = ({fd[0]/fd[0]*100:5.1f}%, {fd[1]/fd[0]*100:4.1f}%, {fd[2]/fd[0]*100:4.2f}%) | "
          f"info gain = ({ig[0]:4.1f}%, {ig[1]:4.1f}%, {ig[2]:4.1f}%)")
    assert fd[2] / fd[0] < 0.005
    if "sys" in lbl:
        assert ig[2] < 2.0

# ==============================================================================
# PILLAR 5: PUBLISHED-BAND INTERSECTION, INTER-CODE HETEROGENEITY & CAUSALITY BOUNDS
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 5: STRICT INTERSECTION FAILURE, DERSIMONIAN-LAIRD HETEROGENEITY & CAUSALITY TO 5 n0")
print("=" * 96)

# Exact published bands (ZERO assumed error bars!):
# - FOPI-IQMD (1501.05246 / 2301.13253 vector polygon)
# - Danielewicz pBUU (0208016 / 2301.13253 vector polygon)
# - JAM2 RQMDv [MS2, MH2] intra-code Gaussian-width L=0.5-2.0 fm^2 bracket (2109.07594 Table 1)
# - SMASH-Bayes non-MD (2208.11996 / 2301.13253 vector polygon)
# - UrQMD-Bayes 15-pt & 13-pt 68% envelopes (reconstructed from 2211.11670 csqband.pdf)
# - SMASH+MD HADES-Bayes 1-sigma (2409.16927 anc/EOS_comparison.txt, restricted to sensitive <=2.5 n0)
pub_bands_15 = {
    2.0: [("FOPI-IQMD", 7.55, 13.33), ("DLL-pBUU", 7.44, 13.62), ("JAM2-RQMDv", 12.6, 25.5),
          ("SMASH-Bayes", 4.80, 33.41), ("UrQMD-15pt", 25.9, 28.8), ("SMASH+MD-HADES", 26.12, 27.29)],
    2.5: [("FOPI-IQMD", 14.39, 28.57), ("DLL-pBUU", 16.00, 36.96), ("JAM2-RQMDv", 27.4, 57.3),
          ("SMASH-Bayes", 50.95, 72.77), ("UrQMD-15pt", 45.9, 79.4), ("SMASH+MD-HADES", 61.54, 64.80)],
    3.0: [("DLL-pBUU", 26.10, 74.54), ("JAM2-RQMDv", 48.8, 105.9), ("SMASH-Bayes", 72.66, 146.37),
          ("UrQMD-15pt", 91.3, 171.5)],
    3.5: [("DLL-pBUU", 41.55, 117.39), ("JAM2-RQMDv", 77.5, 174.0), ("SMASH-Bayes", 84.78, 128.84),
          ("UrQMD-15pt", 150.7, 279.1)],
    4.0: [("DLL-pBUU", 56.13, 159.89), ("JAM2-RQMDv", 114.0, 264.2), ("SMASH-Bayes", 54.57, 154.92),
          ("UrQMD-15pt", 188.1, 390.4)],
}

def dl_meta(items):
    vals = np.array([0.5 * (lo + hi) for _, lo, hi in items])
    sigs = np.array([0.5 * (hi - lo) for _, lo, hi in items])
    w = 1.0 / sigs**2
    mu_fe = np.sum(w * vals) / np.sum(w)
    Q = float(np.sum(w * (vals - mu_fe)**2))
    df = len(vals) - 1
    p_Q = float(1.0 - stats.chi2.cdf(Q, df))
    I2 = max(0.0, (Q - df) / Q) * 100.0
    C = np.sum(w) - np.sum(w**2) / np.sum(w)
    tau2 = max(0.0, (Q - df) / C)
    w_re = 1.0 / (sigs**2 + tau2)
    mu_re = float(np.sum(w_re * vals) / np.sum(w_re))
    se_re = float(np.sqrt(1.0 / np.sum(w_re)))
    pred = float(np.sqrt(se_re**2 + tau2))
    inter_lo = max(lo for _, lo, hi in items)
    inter_hi = min(hi for _, lo, hi in items)
    union_lo = min(lo for _, lo, hi in items)
    union_hi = max(hi for _, lo, hi in items)
    return dict(k=len(vals), Q=Q, df=df, p_Q=p_Q, I2=I2, tau=math.sqrt(tau2),
                mu_re=mu_re, se_re=se_re, pred=pred,
                gap=inter_lo - inter_hi, union=(union_lo, union_hi))

print("--- Published-Bands-Only Meta-Analysis (UrQMD-15pt; zero assumed error bars) ---")
re_summary = {}
for u in [2.0, 2.5, 3.0, 3.5, 4.0]:
    r = dl_meta(pub_bands_15[u])
    re_summary[u] = r
    assert r["gap"] > 10.0, f"Expected empty strict intersection at {u}n0, got gap={r['gap']}"
    print(f"  n={u:.1f}n0 (k={r['k']}): Q={r['Q']:5.1f} (p={r['p_Q']:.1e}), I2={r['I2']:4.1f}%, tau={r['tau']:4.1f} | "
          f"RE 68%-pred=[{r['mu_re']-r['pred']:5.1f},{r['mu_re']+r['pred']:5.1f}] | EMPTY inter (gap={r['gap']:4.1f}) | "
          f"union=[{r['union'][0]:5.1f},{r['union'][1]:5.1f}]")

# Also verify UrQMD-13pt alternative (dropping the 2 lowest <m_T>-m_0 points in 2211.11670)
pub_bands_13 = {
    u: [x if x[0] != "UrQMD-15pt" else ("UrQMD-13pt", {2.0: 27.3, 2.5: 40.1, 3.0: 20.9, 3.5: -17.9, 4.0: -75.4}[u],
                                                      {2.0: 30.2, 2.5: 56.5, 3.0: 78.2, 3.5:  83.9, 4.0: 111.5}[u])
        for x in lst]
    for u, lst in pub_bands_15.items()
}
print("--- Alternative Published-Bands Check (replacing UrQMD-15pt with UrQMD-13pt) ---")
for u in [2.0, 2.5, 3.0, 3.5, 4.0]:
    r13 = dl_meta(pub_bands_13[u])
    inter_str = f"EMPTY (gap={r13['gap']:.1f})" if r13["gap"] > 0 else f"[{max(lo for _,lo,hi in pub_bands_13[u]):.1f},{min(hi for _,lo,hi in pub_bands_13[u]):.1f}]"
    print(f"  n={u:.1f}n0 (k={r13['k']}): Q={r13['Q']:5.1f} (p={r13['p_Q']:.1e}), RE 68%-pred=[{r13['mu_re']-r13['pred']:5.1f},{r13['mu_re']+r13['pred']:5.1f}] | inter={inter_str}")
assert dl_meta(pub_bands_13[3.5])["gap"] > 0.5 and dl_meta(pub_bands_13[4.0])["gap"] > 2.0

# Unweighted inter-code dispersion across all 7 independent high-energy best-fit curves:
# [DLL-mid, IBUU-MDI230, JAM2-MS2, JAM2-MH2, JAM-RMF-MD2, SMASH-Bayes-MAP, UrQMD-15pt-MEAN]
pts_7 = {
    2.0: [10.53, res_models["IBUU MDI-230 (2607.23195)"]["grid"][2.0]["P"],
          res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["grid"][2.0]["P"],
          res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][2.0]["P"],
          res_models["JAM RMF MD2 bestfit (2004.05550)"]["grid"][2.0]["P"],
          sb_map[2.0]["P"], 27.6],
    2.5: [26.48, res_models["IBUU MDI-230 (2607.23195)"]["grid"][2.5]["P"],
          res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["grid"][2.5]["P"],
          res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][2.5]["P"],
          res_models["JAM RMF MD2 bestfit (2004.05550)"]["grid"][2.5]["P"],
          sb_map[2.5]["P"], 63.8],
    3.0: [50.32, res_models["IBUU MDI-230 (2607.23195)"]["grid"][3.0]["P"],
          res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["grid"][3.0]["P"],
          res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][3.0]["P"],
          res_models["JAM RMF MD2 bestfit (2004.05550)"]["grid"][3.0]["P"],
          sb_map[3.0]["P"], 128.7],
    3.5: [79.47, res_models["IBUU MDI-230 (2607.23195)"]["grid"][3.5]["P"],
          res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["grid"][3.5]["P"],
          res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][3.5]["P"],
          res_models["JAM RMF MD2 bestfit (2004.05550)"]["grid"][3.5]["P"],
          sb_map[3.5]["P"], 204.2],
    4.0: [108.01, res_models["IBUU MDI-230 (2607.23195)"]["grid"][4.0]["P"],
          res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["grid"][4.0]["P"],
          res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][4.0]["P"],
          res_models["JAM RMF MD2 bestfit (2004.05550)"]["grid"][4.0]["P"],
          sb_map[4.0]["P"], 266.4],
}
print("\n--- Unweighted Inter-Code Dispersion (7 Independent High-Energy Best-Fit Curves) ---")
for u, arr in pts_7.items():
    a = np.array(arr)
    ratio = a.max() / a.min()
    assert 2.4 < ratio < 3.0
    print(f"  n={u:.1f}n0: mean={a.mean():5.1f}, SD={a.std(ddof=1):4.1f}, median={np.median(a):5.1f}, "
          f"min-max=[{a.min():5.1f},{a.max():5.1f}] ({ratio:.2f}x)")

# Exact First-Law Energy Density eps_4 + Analytical Causality Propagation (0 <= c_s^2 <= 1) from 4.0 n0 -> 4.5, 5.0 n0!
# Exact relativistic identity for constant c_s^2 = c2:
#   P(n) = P_4 + [c2 / (1 + c2)] * (eps_4 + P_4) * [ (n / n_4)^(1 + c2) - 1 ]
# First verify this closed form against numerical ODE integration of dP/dn = c2*(eps+P)/n, deps/dn = (eps+P)/n!
def verify_causality_ode(P4, eps4, c2, u_target=5.0):
    sol = integrate.solve_ivp(
        lambda u, y: [c2 * (y[1] + y[0]) / u, (y[1] + y[0]) / u],
        [4.0, u_target], [P4, eps4], rtol=1e-12, atol=1e-14
    )
    P_ode = sol.y[0, -1]
    P_ana = P4 + (c2 / (1.0 + c2)) * (eps4 + P4) * ((u_target / 4.0)**(1.0 + c2) - 1.0)
    assert abs(P_ode - P_ana) < 1e-9, f"Causality ODE mismatch: {P_ode} vs {P_ana}"
    return P_ana

# Compute exact first-law eps_4 directly from each anchor curve / envelope!
# 1) Causal MD envelope at 4.0 n0: lower = DLL lower curve (P4=56.13), upper = JAM2 MH2 (P4=264.2, exact eps_4 from model!)
#    DLL lower curve vertices (u, P): (1.0, 0), (1.5, 2.75), (2.0, 7.44), (2.5, 16.00), (3.0, 26.10), (3.5, 41.55), (4.0, 56.13)
eps_dll_lo, _ = first_law_eps_cs2(np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]),
                                  np.array([0.0, 2.75, 7.44, 16.00, 26.10, 41.55, 56.13]), n0=0.160, m=MN_939)
eps4_dll_lo = eps_dll_lo[-1]
eps4_mh2 = res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][4.0]["eps"]
eps4_md2 = res_models["JAM RMF MD2 bestfit (2004.05550)"]["grid"][4.0]["eps"]
eps4_ibuu = res_models["IBUU MDI-230 (2607.23195)"]["grid"][4.0]["eps"]
# UrQMD 15pt 68% upper envelope at 4.0 n0: P4 = 390.4, compute exact first-law eps_4 from (1.0..4.0)
eps_u15_hi, _ = first_law_eps_cs2(np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]),
                                  np.array([0.0, 9.7, 28.8, 79.4, 171.5, 279.1, 390.4]), n0=0.160, m=MN_938)
eps4_u15_hi = eps_u15_hi[-1]
# RE 68% predictive upper curve (u=1..4): P = [0, 7.5, 26.6, 69.8, 106.4, 137.3, 183.5]
eps_re_hi, _ = first_law_eps_cs2(np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]),
                                 np.array([0.0, 7.5, 26.6, 69.8, 106.4, 137.3, 183.5]), n0=0.160, m=MN_938)
eps4_re_hi = eps_re_hi[-1]

print("\n--- Exact First-Law eps_4 & Relativistic Causality Bounds (0 <= c_s^2 <= 1) at 4.5 and 5.0 n0 ---")
for lbl, P4_lo, P4_hi, eps4_hi in [
    ("RE 68% predictive (4 pub bands)",     re_summary[4.0]["mu_re"] - re_summary[4.0]["pred"],
                                            re_summary[4.0]["mu_re"] + re_summary[4.0]["pred"], eps4_re_hi),
    ("Causal MD envelope (DLL..JAM2-MH2)",  56.13, res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][4.0]["P"], eps4_mh2),
    ("Full systematic union (incl UrQMD15)", 54.57, 390.4, eps4_u15_hi),
]:
    P45_hi = verify_causality_ode(P4_hi, eps4_hi, 1.0, 4.5)
    P50_hi = verify_causality_ode(P4_hi, eps4_hi, 1.0, 5.0)
    P50_conf = verify_causality_ode(P4_hi, eps4_hi, 1.0 / 3.0, 5.0)
    print(f"  {lbl:38s} | eps4_hi={eps4_hi:5.1f} | 4.0n0:[{P4_lo:5.1f},{P4_hi:5.1f}] "
          f"=> 4.5n0:[{P4_lo:5.1f},{P45_hi:5.1f}], 5.0n0:[{P4_lo:5.1f},{P50_hi:5.1f}] (c2=1/3 hi:{P50_conf:5.1f})")

print(f"\nALL ASSERTIONS PASSED in {time.perf_counter() - t_start:.2f} s.")
