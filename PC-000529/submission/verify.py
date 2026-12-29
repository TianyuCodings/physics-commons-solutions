#!/usr/bin/env python3
"""
Verification script for PC-000529: Liquid-liquid critical point of bulk supercooled water.

Strictly offline, Python 3 stdlib + numpy + scipy only.
Reproduces and asserts every numerical result, theorem, and bound in SOLUTION.md:
  Part 1: Official IAPWS R10-06(2009) Ice Ih EoS & IAPWS G12-15 (Holten-Sengers-Anisimov 2014)
          supercooled water EoS verification, exact First-Law (Hess's Law) calorimetric ceiling,
          thermoelastic stress & acoustic release time, and LDA isochore trajectories
          (IAPWS G12-15 & TIP4P/2005 TSEOS of Singh et al. 2016).
  Part 2: Exact 3D-Ising critical-scaling integrability (critical isochore alpha=0.1101,
          critical isobar 1-1/delta=0.7912, Widom line alpha=0.1101), two-scale-factor
          universality amplitude ceiling (Kos et al. 2016; Pelissetto & Vicari 2002), and
          explicit Schofield linear-model parametric 3D-Ising EoS centered at (208 K, 100.2 MPa).
  Part 3: Exact TNM Secant-Ceiling Theorem (C_bar_V^TNM <= C_V^liq, zero overshoot) and
          quantitative audit of Pabst & Hassanali (arXiv:2609.26442) vs You et al. (Science 2026).
  Part 4: Dynamical accessibility window, Model H & Model A critical slowing down vs
          Mussa-Caupin (arXiv:2307.14479) experimental high-pressure viscosity, Espinosa-Vega-Sanz
          CNT nucleation rates (arXiv:2501.07122, 2003.02755) calibrated to exact experimental
          T_H(P) (arXiv:1403.6777), KJMA bulk ceiling xi_bulk, and parameter-free fundamental
          metastability ceiling xi_fund across all 5 published LLCP candidates.
"""

import time
import numpy as np
from scipy.optimize import brentq, curve_fit

t_start = time.time()

# Physical constants (SI)
KB = 1.380649e-23        # J/K
NA = 6.02214076e23       # mol^-1
M_H2O = 0.018015268      # kg/mol (IAPWS-95 / Holten et al. 2014)
R_MOLAR = 8.314462618    # J/(mol K)
R_SP = 461.523087        # J/(kg K) (Holten et al. 2014 Table II)

# =============================================================================
# MODULE 1: OFFICIAL IAPWS R10-06(2009) ICE Ih & IAPWS G12-15 SUPERCOOLED WATER
# =============================================================================
print("=" * 80)
print("PART 1: IAPWS R10-06(2009) ICE Ih, IAPWS G12-15, TIP4P/2005 TSEOS & HESS'S LAW")
print("=" * 80)

def iapws_ice_ih(T, p_Pa):
    """
    Official IAPWS R10-06(2009) Equation of State 2006 for H2O Ice Ih (Feistel & Wagner 2006).
    Uses the IAPWS-95 reference state s0 (u^L(Tt, pt^num)=0, s^L(Tt, pt^num)=0).
    Returns dict with g, h, u, s, cp, rho, alpha, beta, kappa_T, kappa_s (all SI).
    """
    Tt = 273.16
    pt = 611.657
    p0 = 101325.0
    tau = T / Tt
    pi = p_Pa / pt
    pi0 = p0 / pt
    dpi = pi - pi0

    g0k = [-0.632020233335886e6, 0.655022213658955, -0.189369929326131e-7,
            0.339746123271053e-14, -0.556464869058991e-21]
    s0 = -0.332733756492168e4
    t1 = complex(0.368017112855051e-1, 0.510878114959572e-1)
    r1 = complex(0.447050716285388e2, 0.656876847463481e2)
    t2 = complex(0.337315741065416, 0.335449415919309)
    r20 = complex(-0.725974574329220e2, -0.781008427112870e2)
    r21 = complex(-0.557107698030123e-4, 0.464578634580806e-4)
    r22 = complex(0.234801409215913e-10, -0.285651142904972e-10)

    g0 = sum(g0k[k] * (dpi**k) for k in range(5))
    g0_p = sum(g0k[k] * k * (dpi**(k - 1)) / pt for k in range(1, 5))
    g0_pp = sum(g0k[k] * k * (k - 1) * (dpi**(k - 2)) / (pt**2) for k in range(2, 5))

    r2 = r20 + r21 * dpi + r22 * (dpi**2)
    r2_p = (r21 + 2.0 * r22 * dpi) / pt
    r2_pp = 2.0 * r22 / (pt**2)

    def phi_f(tk):
        return (tk - tau)*np.log(tk - tau) + (tk + tau)*np.log(tk + tau) - 2.0*tk*np.log(tk) - (tau**2)/tk

    def phi_t(tk):
        return -np.log(tk - tau) + np.log(tk + tau) - 2.0*tau/tk

    def phi_tt(tk):
        return 1.0/(tk - tau) + 1.0/(tk + tau) - 2.0/tk

    g = g0 - s0 * Tt * tau + Tt * np.real(r1 * phi_f(t1) + r2 * phi_f(t2))
    g_T = -s0 + np.real(r1 * phi_t(t1) + r2 * phi_t(t2))
    g_p = g0_p + Tt * np.real(r2_p * phi_f(t2))
    g_TT = np.real(r1 * phi_tt(t1) + r2 * phi_tt(t2)) / Tt
    g_Tp = np.real(r2_p * phi_t(t2))
    g_pp = g0_pp + Tt * np.real(r2_pp * phi_f(t2))

    rho = 1.0 / g_p
    s = -g_T
    cp = -T * g_TT
    h = g - T * g_T
    u = g - T * g_T - p_Pa * g_p
    alpha = g_Tp / g_p
    beta = -g_Tp / g_pp
    kappa_T = -g_pp / g_p
    kappa_s = (g_Tp**2 - g_TT * g_pp) / (g_p * g_TT)
    cv = cp - T * (alpha**2) / (rho * kappa_T)
    w_sound = 1.0 / np.sqrt(rho * kappa_s)
    return dict(g=g, h=h, u=u, s=s, cp=cp, cv=cv, rho=rho, alpha=alpha,
                beta=beta, kappa_T=kappa_T, kappa_s=kappa_s, w=w_sound)

# Verify IAPWS R10-06(2009) against Table 6 of IAPWS_R10_06_Ice.pdf
ice_checks = [
    (273.16, 611.657, 0.611784135, -0.333444253966e6, -0.333444921197e6, 0.209678431622e4, 916.709492200),
    (273.152519, 101325.0, 0.10134274069e3, -0.333354873637e6, -0.333465403393e6, 0.209671391024e4, 916.721463419),
    (100.0, 100.0e6, -0.222296513088e6, -0.483491635676e6, -0.589685024936e6, 0.866333195517e3, 941.678203297),
]
max_ice_err = 0.0
for T, p, g_ref, h_ref, u_ref, cp_ref, rho_ref in ice_checks:
    r = iapws_ice_ih(T, p)
    errs = [abs(r['g']-g_ref)/abs(g_ref), abs(r['h']-h_ref)/abs(h_ref),
            abs(r['u']-u_ref)/abs(u_ref), abs(r['cp']-cp_ref)/cp_ref,
            abs(r['rho']-rho_ref)/rho_ref]
    max_ice_err = max(max_ice_err, max(errs))
print(f"[PASS] IAPWS R10-06(2009) Ice Ih verified vs Table 6 (3 states): max rel err = {max_ice_err:.2e}")
assert max_ice_err < 1e-8

# Key Ice Ih values at 135 K and 210 K, normal pressure p0 = 101325 Pa
ice_135 = iapws_ice_ih(135.0, 101325.0)
ice_175 = iapws_ice_ih(175.0, 101325.0)
ice_205 = iapws_ice_ih(204.587, 101325.0)
ice_210 = iapws_ice_ih(210.0, 101325.0)
ice_273 = iapws_ice_ih(273.152519, 101325.0)
print(f"  Ice Ih (135 K, 0.1 MPa): u = {ice_135['u']/1e3:.3f} J/g, cp = {ice_135['cp']/1e3:.4f}, cv = {ice_135['cv']/1e3:.4f} J/(g K), w = {ice_135['w']:.1f} m/s")
print(f"  Ice Ih (210 K, 0.1 MPa): u = {ice_210['u']/1e3:.3f} J/g, cp = {ice_210['cp']/1e3:.4f}, cv = {ice_210['cv']/1e3:.4f} J/(g K), w = {ice_210['w']:.1f} m/s")
print(f"  Ice Ih (135->204.6 K) secant C_bar_v = {(ice_205['u']-ice_135['u'])/(1e3*(204.587-135.0)):.4f} J/(g K), Δu = {(ice_205['u']-ice_135['u'])/1e3:.2f} J/g")
print(f"  Ice Ih (135->273.15 K) heating Δu = {(ice_273['u']-ice_135['u'])/1e3:.2f} J/g; + fusion = {-ice_135['u']/1e3:.2f} J/g (u^L(Tt)=0)")

# Exact thermoelastic pressure jump in frozen Ice Ih heated isochorically from 135 K to 210 K:
T_grid_th = np.linspace(135.0, 210.0, 301)
beta_grid = np.array([iapws_ice_ih(T, 101325.0)['beta'] for T in T_grid_th])
dP_thermoelastic_MPa = np.trapezoid(beta_grid, T_grid_th) * 1e-6
print(f"  Exact frozen Ice Ih isochoric thermoelastic ΔP(135->210 K) = +{dP_thermoelastic_MPa:.2f} MPa (+{dP_thermoelastic_MPa*10:.0f} bar)")
assert 60.0 < dP_thermoelastic_MPa < 100.0

# --- Official IAPWS G12-15 (Holten, Sengers & Anisimov 2014, arXiv:1403.6777) ---
Tc_H, Pc_H, rho0_H, P0_H = 228.2, 0.0, 1081.6482, -300.0
w0_H, L0_H, k0_H, k1_H, k2_H = 0.5212269, 0.76317954, 0.072158686, -0.31569232, 5.2992608
BG_H = np.array([
    [-8.1570681381655,  0.0,     0.0,     0.0],
    [ 1.2875032,        0.0,     1.0,     0.0],
    [ 7.0901673598012,  1.0,     0.0,     0.0],
    [-3.2779161e-2,    -0.2555,  2.1051, -0.0016],
    [ 7.3703949e-1,     1.5762,  1.1422,  0.6894],
    [-2.1628622e-1,     1.6400,  0.9510,  0.0130],
    [-5.1782479,        3.6385,  0.0,     0.0002],
    [ 4.2293517e-4,    -0.3828,  3.6402,  0.0435],
    [ 2.3592109e-2,     1.6219,  2.0760,  0.0500],
    [ 4.3773754,        4.3287, -0.0016,  0.0004],
    [-2.9967770e-3,     3.4763,  2.2769,  0.0528],
    [-9.6558018e-1,     5.1556,  0.0008,  0.0147],
    [ 3.7595286,       -0.3593,  0.3706,  0.8584],
    [ 1.2632441,        5.0361, -0.3975,  0.9924],
    [ 2.8542697e-1,     2.9786,  2.9730,  1.0041],
    [-8.5994947e-1,     6.2373, -0.3180,  1.0961],
    [-3.2916153e-1,     4.0460,  2.9805,  1.0228],
    [ 9.0019616e-2,     5.3558,  2.9265,  1.0303],
    [ 8.1149726e-2,     9.0157,  0.4456,  1.6180],
    [-3.2788213,        1.2194,  0.1298,  0.5213],
])

def iapws_g12_15(T, P_MPa):
    """Exact Holten-Sengers-Anisimov 2014 (IAPWS G12-15) EoS at (T [K], P [MPa])."""
    Th = T / Tc_H
    t = (T - Tc_H) / Tc_H
    P_scale = rho0_H * R_SP * Tc_H * 1e-6
    p = (P_MPa - Pc_H) / P_scale
    tau, pi = Th, (P_MPa - P0_H) / P_scale

    K2 = np.sqrt(1.0 + k2_H**2)
    K1 = np.sqrt((1.0 + k0_H*k2_H + k1_H*(p - k2_H*t))**2 - 4.0*k0_H*k1_H*k2_H*(p - k2_H*t))
    L = L0_H * K2 / (2.0*k1_H*k2_H) * (1.0 + k0_H*k2_H + k1_H*(p + k2_H*t) - K1)
    Lt = L0_H * K2 / 2.0 * (1.0 + (1.0 - k0_H*k2_H + k1_H*(p - k2_H*t)) / K1)
    Lp = L0_H * K2 * (K1 + k0_H*k2_H - k1_H*p + k1_H*k2_H*t - 1.0) / (2.0*k2_H*K1)
    Ltt = -2.0 * L0_H * K2 * k0_H * k1_H * k2_H**2 / K1**3
    Ltp =  2.0 * L0_H * K2 * k0_H * k1_H * k2_H / K1**3
    Lpp = -2.0 * L0_H * K2 * k0_H * k1_H / K1**3
    w = 2.0 + w0_H * p

    def f_eq(x): return L + np.log(x / (1.0 - x)) + w * (1.0 - 2.0 * x)
    if w <= 2.0:
        xe = brentq(f_eq, 1e-15, 1.0 - 1e-15, xtol=1e-14, rtol=1e-14)
    else:
        disc = np.sqrt(max(0.0, 1.0 - 2.0 / w))
        xl, xh = 0.5*(1.0 - disc), 0.5*(1.0 + disc)
        cands = []
        if f_eq(1e-15) * f_eq(xl - 1e-12) <= 0:
            cands.append(brentq(f_eq, 1e-15, xl - 1e-12, xtol=1e-14))
        if f_eq(xh + 1e-12) * f_eq(1.0 - 1e-15) <= 0:
            cands.append(brentq(f_eq, xh + 1e-12, 1.0 - 1e-15, xtol=1e-14))
        gm = lambda x: x*L + x*np.log(x) + (1-x)*np.log(1-x) + w*x*(1-x)
        xe = min(cands, key=gm) if cands else brentq(f_eq, 1e-15, 1.0 - 1e-15, xtol=1e-14)

    phi = 2.0*xe - 1.0
    chi = 1.0 / (2.0/(1.0 - phi**2) - w)
    c, a, b, d = BG_H[:,0], BG_H[:,1], BG_H[:,2], BG_H[:,3]
    edp = np.exp(-d * pi)
    ta = np.where(a == 0, 1.0, tau**a)
    pb = np.where(b == 0, 1.0, pi**b)
    GA = np.sum(c * ta * pb * edp)
    Bt = np.sum(np.where(a == 0, 0.0, c * a * tau**(a-1) * pb * edp))
    Bp = np.sum(c * ta * (np.where(b == 0, 0.0, b * pi**(b-1)) - d * pb) * edp)
    Btt = np.sum(np.where((a == 0) | (a == 1), 0.0, c * a*(a-1) * tau**(a-2) * pb * edp))
    Btp = np.sum(np.where(a == 0, 0.0, c * a * tau**(a-1) * (np.where(b == 0, 0.0, b * pi**(b-1)) - d * pb) * edp))
    Bpp = np.sum(c * ta * (
        np.where((b == 0) | (b == 1), 0.0, b*(b-1) * pi**(b-2))
        - np.where(b == 0, 0.0, 2.0*b*d * pi**(b-1)) + d**2 * pb) * edp)

    Gh_mix = Th * (xe*L + xe*np.log(xe) + (1-xe)*np.log(1-xe) + w*xe*(1-xe))
    Gh = GA + Gh_mix
    Vh = 0.5*Th*(0.5*w0_H*(1-phi**2) + Lp*(phi+1)) + Bp
    Sh = -0.5*Th*Lt*(phi+1) - Gh_mix/Th - Bt
    kap = (0.5*Th*(chi*(Lp - w0_H*phi)**2 - (phi+1)*Lpp) - Bpp) / Vh
    alp = (0.5*Ltp*Th*(phi+1) + 0.5*(0.5*w0_H*(1-phi**2) + Lp*(phi+1)) - 0.5*Th*Lt*chi*(Lp - w0_H*phi) + Btp) / Vh
    Cph = -Lt*Th*(phi+1) + 0.5*Th**2*(Lt**2*chi - Ltt*(phi+1)) - Th*Btt

    rho = rho0_H / Vh
    kappa_T = kap / P_scale
    alpha_P = alp / Tc_H
    cP = R_SP * Cph
    cV = cP - T * alpha_P**2 / (rho * kappa_T * 1e-6)
    g = R_SP * Tc_H * Gh
    s = R_SP * Sh
    h = g + T * s
    u = h - P_MPa * 1e6 / rho
    w_s = 1.0 / np.sqrt(max(rho * kappa_T * 1e-6 * cV / cP, 1e-30))
    return dict(rho=rho, alpha_P=alpha_P, kappa_T=kappa_T, cP=cP, cV=cV, w=w_s, xe=xe, L=L, g=g, s=s, h=h, u=u)

# Verify IAPWS G12-15 against Table VI of arXiv:1403.6777
g12_checks = [
    (273.15, 0.101325, 999.84229, -0.683042e-4, 5.088499e-4, 4218.3002, 1402.3886, 0.09665472, 0.62120474),
    (235.15, 0.101325, 968.09999, -29.633816e-4, 11.580785e-4, 5997.5632, 1134.5855, 0.25510286, 0.091763676),
    (250.0,  200.0,   1090.45677,  3.267768e-4, 3.361311e-4, 3708.3902, 1668.2020, 0.03042927, 0.72377081),
    (200.0,  400.0,   1185.02800,  6.716009e-4, 2.567237e-4, 3338.525,  1899.3294, 0.00717008, 1.1553965),
    (250.0,  400.0,   1151.71517,  4.929927e-4, 2.277029e-4, 3757.2144, 2015.8782, 0.00535884, 1.4345145),
]
max_g12_err = 0.0
for T, P, rho_r, a_r, k_r, cp_r, w_r, xe_r, L_r in g12_checks:
    r = iapws_g12_15(T, P)
    errs = [abs(r['rho']-rho_r)/rho_r, abs(r['alpha_P']-a_r)/abs(a_r),
            abs(r['kappa_T']-k_r)/k_r, abs(r['cP']-cp_r)/cp_r,
            abs(r['w']-w_r)/w_r, abs(r['xe']-xe_r)/xe_r, abs(r['L']-L_r)/L_r]
    max_g12_err = max(max_g12_err, max(errs))
print(f"[PASS] IAPWS G12-15 (Holten et al. 2014) verified vs Table VI (5 states): max rel err = {max_g12_err:.2e}")
assert max_g12_err < 1e-6

# Verify common IAPWS-95 triple-point alignment between IAPWS R10-06 and IAPWS G12-15
r_liq_tp = iapws_g12_15(273.16, 611.654771007894e-6)
r_ice_tp = iapws_ice_ih(273.16, 611.654771007894)
dg_tp = abs(r_liq_tp['g'] - r_ice_tp['g'])
print(f"  Triple point consistency check: |g^L - g^Ih| = {dg_tp:.4f} J/kg, u^L(Tt) = {r_liq_tp['u']:.4f} J/kg, s^L(Tt) = {r_liq_tp['s']:.5f} J/(kg K)")
assert dg_tp < 5.0 and abs(r_liq_tp['s']) < 1e-2

# Exact First-Law (Hess's Law) Strict Upper Bound on Delta u(LDA 135 K -> equilibrium liquid T, P)
# Since Ice Ih is the globally stable phase at (135 K, 0.1 MPa) and LDA crystallizes exothermically,
# u_LDA(135 K) > u_Ih(135 K), so Delta u(LDA 135 K -> liq T, P) < u_liq(T, P) - u_Ih(135 K, 0.1 MPa).
print("\n  Exact First-Law Upper Bound: Δu_max = u_liq(T, P) - u_Ih(135 K, 0.1 MPa) [ZERO free parameters]:")
u_ih_135 = ice_135['u'] # J/kg
hess_results = {}
for label, T, P in [
    ("LDL-rich eq. (210 K, 0.1 MPa)",  210.0, 0.101325),
    ("HDL eq. (210 K, 100 MPa)",       210.0, 100.0),
    ("HDL eq. (210 K, 150 MPa)",       210.0, 150.0),
    ("HDL eq. (210 K, 200 MPa)",       210.0, 200.0),
    ("Supercooled (235.15 K, 0.1 MPa)", 235.15, 0.101325),
    ("Normal liquid (273.15 K, 0.1 MPa)", 273.15, 0.101325),
]:
    rl = iapws_g12_15(T, P)
    du_max_Jg = (rl['u'] - u_ih_135) / 1e3
    dh_max_Jg = (rl['h'] - ice_135['h']) / 1e3
    cbar_u = du_max_Jg / (T - 135.0)
    cbar_h = dh_max_Jg / (T - 135.0)
    hess_results[label] = (du_max_Jg, cbar_u, dh_max_Jg, cbar_h, rl['cV']/1e3, rl['cP']/1e3, rl['rho'])
    print(f"    {label:35s}: Δu_max={du_max_Jg:6.1f} J/g (C̄_V_max={cbar_u:4.2f} J/gK), Δh_max={dh_max_Jg:6.1f} J/g (C̄_P_max={cbar_h:4.2f} J/gK), cV={rl['cV']/1e3:.2f}, ρ={rl['rho']:.1f}")

# Check acoustic release time across You et al. film (d_eff = 35.3 um / cos(20 deg) = 37.5655 um)
d_eff_m = 35.3e-6 / np.cos(np.deg2rad(20.0))
t_ac_ice = d_eff_m / ice_210['w']
t_ac_liq = d_eff_m / iapws_g12_15(235.15, 0.101325)['w']
print(f"  Acoustic transit time d_eff={d_eff_m*1e6:.2f} um: frozen Ice Ih {t_ac_ice*1e9:.2f} ns (w={ice_210['w']:.0f} m/s), supercooled water {t_ac_liq*1e9:.2f} ns (w=1135 m/s)")

# --- TIP4P/2005 TSEOS (Singh et al. 2016, arXiv:1602.04242 Table I) ---
Tc_T, Pc_T, rhoc_T = 182.0, 170.0, 1017.0
Pscale_T = rhoc_T * R_SP * Tc_T * 1e-6
lam_T, a_T, b_T, w0_T = 1.407, 0.171, -0.100, 0.0717
C_T = {(0,1):0.8617, (0,2):-0.003412, (1,1):0.01351, (2,0):-5.3481, (1,2):0.000493,
       (2,1):0.1094, (3,0):1.3293, (2,2):-0.02129, (3,1):-0.02446, (4,0):-0.13173,
       (2,3):0.003687, (3,2):0.01229, (3,3):-0.003513}

def tip4p_rho(T, P_MPa):
    dT, Th, dP = (T - Tc_T)/Tc_T, T/Tc_T, (P_MPa - Pc_T)/Pscale_T
    L = lam_T*(dT + a_T*dP + b_T*dT*dP)
    w = (2.0 + w0_T*dP)/Th
    fe = lambda x: L + np.log(x/(1-x)) + w*(1-2*x)
    if w <= 2.0:
        xe = brentq(fe, 1e-15, 1-1e-15, xtol=1e-14)
    else:
        disc = np.sqrt(max(0.0, 1-2.0/w))
        xl, xh = 0.5*(1-disc), 0.5*(1+disc)
        cs = []
        if fe(1e-15)*fe(xl-1e-12) <= 0: cs.append(brentq(fe, 1e-15, xl-1e-12))
        if fe(xh+1e-12)*fe(1-1e-15) <= 0: cs.append(brentq(fe, xh+1e-12, 1-1e-15))
        xe = min(cs, key=lambda x: x*L+x*np.log(x)+(1-x)*np.log(1-x)+w*x*(1-x)) if cs else brentq(fe, 1e-15, 1-1e-15)
    # Analytical dGh/d(dP) = dGA/d(dP) + Th * (xe * dL/d(dP) + xe*(1-xe) * dw/d(dP))
    Bp = sum(v * n * (dT**m) * (dP**(n-1)) for (m,n), v in C_T.items() if n >= 1)
    Lp = lam_T*(a_T + b_T*dT)
    wp = w0_T / Th
    Vh = Bp + Th*(xe*Lp + xe*(1-xe)*wp)
    return rhoc_T / Vh

P_lda_185 = brentq(lambda P: tip4p_rho(185.0, P) - 940.0, -250.0, 400.0)
P_lda_210 = brentq(lambda P: tip4p_rho(210.0, P) - 940.0, -250.0, 400.0)
P_lda_260 = brentq(lambda P: tip4p_rho(260.0, P) - 940.0, -250.0, 400.0)
print(f"  TIP4P/2005 LDA isochore (ρ=940 kg/m³): P(185 K)={P_lda_185:.1f} MPa, P(210 K)={P_lda_210:.1f} MPa, P(260 K)={P_lda_260:.1f} MPa (Pc=170 MPa)")
assert P_lda_185 < 50.0 and P_lda_210 < 0.0 and P_lda_260 < P_lda_210

# =============================================================================
# MODULE 2: 3D-ISING INTEGRABILITY, TWO-SCALE-FACTOR UNIVERSALITY & LINEAR MODEL
# =============================================================================
print("\n" + "=" * 80)
print("PART 2: 3D-ISING INTEGRABILITY, TWO-SCALE-FACTOR UNIVERSALITY & LINEAR MODEL")
print("=" * 80)

# Exact conformal-bootstrap 3D-Ising critical exponents (Kos et al. 2016, arXiv:1603.04436)
ETA_3D = 0.0362978
NU_3D = 0.629971
ALPHA_3D = 2.0 - 3.0 * NU_3D               # 0.110087
BETA_3D = 0.5 * NU_3D * (1.0 + ETA_3D)     # 0.326419
GAMMA_3D = NU_3D * (2.0 - ETA_3D)          # 1.237075
DELTA_3D = (5.0 - ETA_3D) / (1.0 + ETA_3D) # 4.78984
EXP_ISOBAR = 1.0 - 1.0 / DELTA_3D          # 0.791225 < 1 (strictly integrable!)
# Exact Pelissetto & Vicari (2002, cond-mat/0012164 Table 16) universal invariants
Q_PLUS = 0.01880   # Q^+ = alpha * A^+ * (xi_0^+)^3 (IHT-PR: 0.01880(8))
R_XI_PLUS = Q_PLUS**(1.0/3.0) # 0.26590
U0_RATIO = 0.532   # U_0 = A^+ / A^- (IHT-PR: 0.532(3))

print(f"  3D Ising exponents (Kos et al. 2016): α={ALPHA_3D:.6f}, β={BETA_3D:.6f}, γ={GAMMA_3D:.6f}, δ={DELTA_3D:.5f}, ν={NU_3D:.6f}")
print(f"  Critical isobar divergence exponent 1 - 1/δ = {EXP_ISOBAR:.6f} < 1 (strictly integrable; NOT γ={GAMMA_3D:.4f})")
print(f"  Two-scale-factor universal invariants (Pelissetto & Vicari 2002): Q^+={Q_PLUS:.5f} (R_ξ^+={R_XI_PLUS:.5f}), A^+/A^-={U0_RATIO:.3f}")
assert ALPHA_3D < 1.0 and EXP_ISOBAR < 1.0

# Quantitative two-scale-factor amplitude ceiling on isochoric C_V at rho_c = 1010 kg/m^3, Tc = 208 K
rhoc_llcp = 1010.0
Tc_you = 208.0
T0_lda = 135.0
t0_lda = (Tc_you - T0_lda) / Tc_you
print(f"\n  Two-Scale-Factor Universality Bounds on Isochoric C_V (ρ_c={rhoc_llcp:.0f} kg/m³, T_c={Tc_you:.0f} K, T_0={T0_lda:.0f} K):")
tsf_bounds = {}
for xi0_nm in [0.13, 0.15, 0.20, 0.30]:
    xi0 = xi0_nm * 1e-9
    # C_V^sing / (kB * V) = A^+ * |t|^{-alpha} with alpha * A^+ * xi_0^3 = Q^+
    # => specific heat amplitude A_C^+ [J/(g K)] = (kB / (rhoc * xi0^3)) * (Q^+ / alpha) / 1000
    AC_p = (KB / (rhoc_llcp * xi0**3)) * (Q_PLUS / ALPHA_3D) / 1000.0
    AC_m = AC_p / U0_RATIO
    dCV_1K_p = AC_p * ((1.0 / Tc_you)**(-ALPHA_3D) - 1.0)
    dCV_1K_m = AC_m * ((1.0 / Tc_you)**(-ALPHA_3D) - 1.0)
    # Exact secant integral of A_C * (t^{-alpha} - 1) over [0, t0]:
    sec_fac = t0_lda**(-ALPHA_3D) / (1.0 - ALPHA_3D) - 1.0
    dCV_sec_p = AC_p * sec_fac
    dCV_sec_m = AC_m * sec_fac
    tsf_bounds[xi0_nm] = (AC_p, AC_m, dCV_1K_p, dCV_1K_m, dCV_sec_p, dCV_sec_m)
    print(f"    ξ_0={xi0_nm:.2f} nm: A_C^+={AC_p:.3f}, A_C^-={AC_m:.3f} J/(gK) | ΔC_V^diff(1K)=+{dCV_1K_p:.2f}/+{dCV_1K_m:.2f} | ΔC̄_V^sec(135→208K)=+{dCV_sec_p:.3f}/+{dCV_sec_m:.3f} J/(gK)")

# Exact Schofield Linear-Model Parametric 3D-Ising EoS centered at (Tc=208 K, Pc=100.2 MPa)
# Linear model: r_field = R*(1 - b^2 * theta^2), h_field = a_lm * R^(beta*delta) * theta * (1 - theta^2)
# Order parameter: M = k_lm * R^beta * theta
# Singular Gibbs potential density f_sing(r, h) = -a_lm * k_lm * R^(2-alpha) * f_0(theta)
# where b^2 = (delta - 3) / ((delta - 1)*(1 - 2*beta))
b2_lm = (DELTA_3D - 3.0) / ((DELTA_3D - 1.0) * (1.0 - 2.0 * BETA_3D))
# Exact linear-model scaling function f0(theta) = f_00 + f_02*theta^2 + f_04*theta^4 determined by
# (df_sing/dh)_r = -M and homogeneity:
# Wait: exact Schofield-Litster-Ho (1969) / Anisimov-Sengers coefficients:
# f_0(theta) satisfies: 2*(2-alpha)*b2*theta*(1-theta^2)*... -> exact closed form:
# Let s0 = -b2*(1 - 2*beta)*(2 - alpha), ... let's derive directly from exact ODE:
# dh = a_lm * R^(beta*delta) * [beta*delta * theta*(1-theta^2) dR/R + (1 - 3*theta^2) dtheta]
# dr = R * [(1 - b2*theta^2) dR/R - 2*b2*theta dtheta]
# At dr = 0: dR/R = 2*b2*theta / (1 - b2*theta^2) dtheta
# Since df_sing = -M dh (at dr=0) and f_sing = -a_lm*k_lm * R^(2-alpha) * p(theta):
# (2-alpha)*p(theta)*(2*b2*theta/(1-b2*theta^2)) + p'(theta) = theta * [beta*delta*theta*(1-theta^2)*2*b2*theta/(1-b2*theta^2) + (1 - 3*theta^2)]
# Substitute p(theta) = p0 + p2*theta^2 + p4*theta^4 and match powers of theta after multiplying by (1 - b2*theta^2):
#   theta^1: 2*p2 + 2*(2-alpha)*b2*p0 = 1
#   theta^3: 4*p4 - 2*b2*p2 + 2*(2-alpha)*b2*p2 = -3 - b2 + 2*b2*beta*delta
#   theta^5: -4*b2*p4 + 2*(2-alpha)*b2*p4 = 3*b2 - 2*b2*beta*delta
# Note 2-alpha = beta*(delta+1), so let's solve these 3 linear equations exactly!
p4_lm = (3.0 - 2.0*BETA_3D*DELTA_3D) / (2.0*(2.0 - ALPHA_3D) - 4.0)
p2_lm = (-3.0 - b2_lm + 2.0*b2_lm*BETA_3D*DELTA_3D - 4.0*p4_lm) / (2.0*b2_lm*(1.0 - ALPHA_3D))
p0_lm = (1.0 - 2.0*p2_lm) / (2.0*(2.0 - ALPHA_3D)*b2_lm)

# Verify exact Schofield ODE residual to machine precision!
for th_test in [0.0, 0.3, 0.7, 1.0, 1.1]:
    p_val = p0_lm + p2_lm*th_test**2 + p4_lm*th_test**4
    dp_val = 2.0*p2_lm*th_test + 4.0*p4_lm*th_test**3
    lhs = (2.0 - ALPHA_3D)*2.0*b2_lm*th_test*p_val + (1.0 - b2_lm*th_test**2)*dp_val
    rhs = th_test*(2.0*b2_lm*BETA_3D*DELTA_3D*(th_test**2)*(1.0 - th_test**2) + (1.0 - b2_lm*th_test**2)*(1.0 - 3.0*th_test**2))
    assert abs(lhs - rhs) < 1e-13, f"Schofield ODE mismatch: {abs(lhs-rhs)}"

def linear_model_solve(r_val, h_val):
    """Solve Schofield linear model for (R, theta) given (r_val, h_val) in 1-phase region."""
    # r = R*(1 - b2*theta^2), h = a_lm * R^(beta*delta) * theta * (1 - theta^2)
    # Using a_lm = 1.0 (scaling absorbed into h_val):
    if abs(h_val) < 1e-30:
        if r_val >= 0:
            return r_val, 0.0
        else:
            # Coexistence boundary |theta| = 1
            return -r_val / (b2_lm - 1.0), 1.0
    sgn = 1.0 if h_val >= 0 else -1.0
    ha = abs(h_val)
    # Equation for u = theta in (0, 1):
    # If r > 0: theta in (0, 1/sqrt(b2)); if r = 0: theta = 1/sqrt(b2); if r < 0: theta in (1/sqrt(b2), 1)
    th_iso = 1.0 / np.sqrt(b2_lm)
    if abs(r_val) < 1e-30:
        th = th_iso
        R = (ha / (th * (1.0 - th**2)))**(1.0 / (BETA_3D * DELTA_3D))
        return R, sgn * th
    elif r_val > 0:
        # R = r / (1 - b2*th^2) => f(th) = (r/(1-b2*th^2))^(beta*delta)*th*(1-th^2) - ha = 0 on (0, th_iso)
        def eq_pos(th):
            return (r_val / (1.0 - b2_lm*th**2))**(BETA_3D*DELTA_3D) * th * (1.0 - th**2) - ha
        th = brentq(eq_pos, 0.0, th_iso - 1e-14, xtol=1e-14, rtol=1e-14)
        R = r_val / (1.0 - b2_lm*th**2)
        return R, sgn * th
    else:
        # r < 0: R = (-r)/(b2*th^2 - 1) on (th_iso, 1)
        def eq_neg(th):
            return ((-r_val) / (b2_lm*th**2 - 1.0))**(BETA_3D*DELTA_3D) * th * (1.0 - th**2) - ha
        th = brentq(eq_neg, th_iso + 1e-14, 1.0 - 1e-14, xtol=1e-14, rtol=1e-14)
        R = (-r_val) / (b2_lm*th**2 - 1.0)
        return R, sgn * th

def lm_free_energy_and_derivs(r_val, h_val):
    """Exact singular potential f_sing = -R^(2-alpha)*p(theta) and derivatives (-df/dr, -df/dh, d2f)."""
    R, th = linear_model_solve(r_val, h_val)
    p = p0_lm + p2_lm*th**2 + p4_lm*th**4
    f_sing = -(R**(2.0 - ALPHA_3D)) * p
    # Exact analytical first & second derivatives via Jacobian of (r, h) -> (R, th):
    # dr/dR = 1 - b2*th^2, dr/dth = -2*b2*R*th
    # dh/dR = beta*delta * R^(beta*delta-1) * th*(1-th^2), dh/dth = R^(beta*delta) * (1 - 3*th^2)
    M = (R**BETA_3D) * th  # = -df_sing/dh
    # Chi = (dM/dh)_r:
    J = (1.0 - b2_lm*th**2)*(1.0 - 3.0*th**2) + 2.0*b2_lm*BETA_3D*DELTA_3D*(th**2)*(1.0 - th**2)
    dR_dh = (2.0*b2_lm*R*th) / (R**(BETA_3D*DELTA_3D) * J)
    dth_dh = (1.0 - b2_lm*th**2) / (R**(BETA_3D*DELTA_3D) * J)
    chi = BETA_3D*(R**(BETA_3D - 1.0))*th*dR_dh + (R**BETA_3D)*dth_dh
    # Specific-heat-like second derivative -d^2 f_sing / dr^2 at fixed h:
    # First get entropy-like s_sing = -df_sing/dr:
    dp = 2.0*p2_lm*th + 4.0*p4_lm*th**3
    dR_dr = (1.0 - 3.0*th**2) / J
    dth_dr = -(BETA_3D*DELTA_3D * th * (1.0 - th**2)) / (R * J)
    s_sing = (2.0 - ALPHA_3D)*(R**(1.0 - ALPHA_3D))*p*dR_dr + (R**(2.0 - ALPHA_3D))*dp*dth_dr
    return f_sing, M, s_sing, chi, R, th

# Verify exact 3D-Ising scaling exponents numerically along BOTH Widom line (h=0) and Critical Isobar (P=Pc -> h = c1*t, r = c2*t)!
# Field mixing at LLCP (Tc=208 K, Pc=100.2 MPa): LLT slope (dP/dT)_c = -10 MPa/K
# Dimensionless ordering field h = lam*(dT + a*dP), thermal field r = w0*dP (athermal) or r = -dT + w0'*dP (regular)
# Along Widom line (h=0, r = t > 0):
rs_w = np.array([1e-5, 1e-4, 1e-3, 1e-2])
chis_w = np.array([lm_free_energy_and_derivs(rv, 0.0)[3] for rv in rs_w])
s_w = np.array([lm_free_energy_and_derivs(rv, 0.0)[2] for rv in rs_w])
# Numerical ds_sing/dr = -d2f/dr2 ~ r^(-alpha)
cv_w = []
for rv in rs_w:
    eps = 1e-4 * rv
    cv_w.append((lm_free_energy_and_derivs(rv+eps, 0.0)[2] - lm_free_energy_and_derivs(rv-eps, 0.0)[2])/(2*eps))
cv_w = np.array(cv_w)
slope_gamma = -np.polyfit(np.log(rs_w), np.log(chis_w), 1)[0]
slope_alpha = -np.polyfit(np.log(rs_w), np.log(cv_w), 1)[0]

# Along Critical Isobar (P = Pc => dP = 0, so h = lam*t, r = -t, with |h| >> |r|^(beta*delta) as t -> 0!):
# Subleading correction scales as t^(1 - 1/(beta*delta)) = t^0.3605, so test deep asymptotic range [1e-10, 1e-7]:
ts_iso = np.array([1e-10, 1e-9, 1e-8, 1e-7])
chis_iso = np.array([lm_free_energy_and_derivs(-tv, 1.5*tv)[3] for tv in ts_iso])
slope_isobar = -np.polyfit(np.log(ts_iso), np.log(chis_iso), 1)[0]
print(f"\n[PASS] Schofield 3D-Ising Linear Model verified numerically:")
print(f"    Widom line (h=0):        chi ~ r^(-{slope_gamma:.5f}) [exact γ={GAMMA_3D:.5f}], C_V^sing ~ r^(-{slope_alpha:.5f}) [exact α={ALPHA_3D:.5f}]")
print(f"    Critical isobar (P=Pc):  C_P^sing ~ |t|^(-{slope_isobar:.5f}) [exact 1-1/δ={EXP_ISOBAR:.5f}]")
assert abs(slope_gamma - GAMMA_3D) < 1e-4
assert abs(slope_alpha - ALPHA_3D) < 1e-3
assert abs(slope_isobar - EXP_ISOBAR) < 1e-3

# Verify strict finiteness of integrated singular enthalpy along critical isobar P=Pc from t0=0.351 down to t_min -> 0!
# Exact scaling of the tail is \int_0^eps t^{-(1-1/delta)} dt \propto eps^(1/delta) -> 0 (1/delta = 0.20878 > 0).
# Calibrate k_lm*a_lm to physical two-scale-factor amplitude at xi_0 = 0.20 nm (A_C^+ = 0.292 J/(g K))
lm_amp_cv = (2.0 - ALPHA_3D) * (1.0 - ALPHA_3D) * p0_lm
scale_phys = tsf_bounds[0.20][0] / lm_amp_cv  # scales f_sing to J/(g K) * Tc units
ts_int = np.geomspace(1e-12, t0_lda, 6000)
cp_sing_iso = np.array([scale_phys * (1.5**2) * lm_free_energy_and_derivs(-tv, -1.5*tv)[3] for tv in ts_int])
dh_sing_iso = Tc_you * np.trapezoid(cp_sing_iso, ts_int) # J/g
# Also compare exact analytical order-parameter endpoint delta_H = Tc * scale_phys * 1.5 * |M(-t0, -1.5*t0)| (for fixed r=0 isotherm)
mask_1e8 = ts_int >= 1e-8
dh_sing_1e8 = Tc_you * np.trapezoid(cp_sing_iso[mask_1e8], ts_int[mask_1e8])
tail_1e12_to_1e8 = dh_sing_iso - dh_sing_1e8
# Expected tail decay ratio between [1e-12, 1e-8] and [1e-8, 1e-4] is 10^(-4/delta) = 0.1462
mask_1e4 = ts_int >= 1e-4
tail_1e8_to_1e4 = dh_sing_1e8 - Tc_you * np.trapezoid(cp_sing_iso[mask_1e4], ts_int[mask_1e4])
tail_ratio = tail_1e12_to_1e8 / tail_1e8_to_1e4
expected_tail_ratio = 10.0**(-4.0 / DELTA_3D)
cbar_p_sing = dh_sing_iso / (Tc_you - T0_lda)
print(f"    Critical isobar integrated singular ΔH^sing(135→208 K, ξ_0=0.20 nm): {dh_sing_iso:.2f} J/g -> ΔC̄_P^sing = +{cbar_p_sing:.3f} J/(g K) (FINITE!)")
print(f"    Tail convergence ratio [1e-12,1e-8]/[1e-8,1e-4] = {tail_ratio:.5f} [exact 10^(-4/δ) = {expected_tail_ratio:.5f}]")
assert abs(tail_ratio - expected_tail_ratio) < 5e-3

# =============================================================================
# MODULE 3: EXACT TNM SECANT-CEILING THEOREM & AUDIT OF PABST-HASSANALI (2609.26442)
# =============================================================================
print("\n" + "=" * 80)
print("PART 3: EXACT TNM SECANT-CEILING THEOREM & AUDIT OF arXiv:2609.26442")
print("=" * 80)

# Exact 7 experimental points of You et al. (Science 2026) as plotted in arXiv:2609.26442 Fig. 1
# Extracted directly from PDF vector stream of 10runs_heatCapacity-trMSD-dipole.pdf (T [K], ±dT, C_bar_V [J/(g K)], ±dC)
YOU_EXP_2026 = np.array([
    [174.832, 15.66,  3.7283, 0.3339],
    [196.545,  9.61,  3.3687, 0.1646],
    [204.587,  5.96,  3.5820, 0.1044],
    [205.436,  6.84,  4.9610, 0.1651],
    [208.429,  2.86,  7.3920, 0.1014],
    [205.034,  4.74,  9.0975, 0.2101],
    [210.082,  2.57, 10.0371, 0.1227],
])
# Parameters from arXiv:2609.26442 lines 71-73:
alpha_ir = 50.0 # cm^-1
d_eff_cm = 35.3e-4 / np.cos(np.deg2rad(20.0))
A_abs = 1.0 - np.exp(-alpha_ir * d_eff_cm)
rho_lda = 0.94 # g/cm^3
du_exp = YOU_EXP_2026[:,2] * (YOU_EXP_2026[:,0] - 135.0) # J/g
I0_exp = du_exp * (d_eff_cm * rho_lda / A_abs)           # J/cm^2

# Scale-invariant ratios between Pt 3 (204.59 K) and Pt 7 (210.08 K):
ratio_I0 = I0_exp[6] / I0_exp[2]
ratio_Cbar = YOU_EXP_2026[6, 2] / YOU_EXP_2026[2, 2]
dCbar_exp = YOU_EXP_2026[6, 2] - YOU_EXP_2026[2, 2]
Cv_diff_fd = (du_exp[6] - du_exp[2]) / (YOU_EXP_2026[6, 0] - YOU_EXP_2026[2, 0])
# Calibration factor normalizing Pt 3 (135 -> 204.6 K) to exact Ice Ih calorimetry (1.443 J/(g K))
cbar_ih_205 = (ice_205['u'] - ice_135['u']) / (1e3 * (204.587 - 135.0))
f_cal_lda = cbar_ih_205 / YOU_EXP_2026[2, 2]
du_pt7_rescaled = du_exp[6] * f_cal_lda
Cv_diff_rescaled = Cv_diff_fd * f_cal_lda
# Compare Pt 7 nominal deposited energy against First-Law ceiling at 210 K & 273.15 K
du_hess_210_100 = hess_results["HDL eq. (210 K, 100 MPa)"][0]
du_hess_273 = hess_results["Normal liquid (273.15 K, 0.1 MPa)"][0]
T_eq_at_754 = 273.15 + (du_exp[6] - du_hess_273) / 4.184 # equilibrium T if 753.6 J/g went into Ice Ih at 135 K

print(f"  You et al. (2026) Pt 3 (204.59 K): C̄_V={YOU_EXP_2026[2,2]:.3f} J/(gK), Δu={du_exp[2]:.1f} J/g, I0={I0_exp[2]:.2f} J/cm²")
print(f"  You et al. (2026) Pt 7 (210.08 K): C̄_V={YOU_EXP_2026[6,2]:.3f} J/(gK), Δu={du_exp[6]:.1f} J/g, I0={I0_exp[6]:.2f} J/cm²")
print(f"  Observed jump (Pt 3 → Pt 7): ΔC̄_V = +{dCbar_exp:.3f} J/(gK), scale-invariant ratios I0(7)/I0(3)={ratio_I0:.3f}, C̄_V(7)/C̄_V(3)={ratio_Cbar:.3f}")
print(f"  Implied finite-difference C_V^diff(204.6→210.1 K) = {Cv_diff_fd:.1f} J/(gK) (rescaled to Ice Ih baseline f_cal={f_cal_lda:.3f}: {Cv_diff_rescaled:.1f} J/(gK))")
print(f"  Nominal Pt 7 energy {du_exp[6]:.1f} J/g exceeds 210 K/100 MPa Ice-Ih→HDL ceiling ({du_hess_210_100:.1f} J/g) by {du_exp[6]/du_hess_210_100:.2f}x")
print(f"  and exceeds 273.15 K liquid ceiling ({du_hess_273:.1f} J/g) -> would heat Ice Ih(135 K) to T_eq ≈ {T_eq_at_754:.1f} K (+{T_eq_at_754-273.15:.1f} °C)!")
du_step_rescaled = du_pt7_rescaled - cbar_ih_205 * (YOU_EXP_2026[2, 0] - 135.0)
print(f"  Even after linear rescaling (f_cal={f_cal_lda:.3f}), Δu_rescaled(Pt 7)={du_pt7_rescaled:.1f} J/g (step +{du_step_rescaled:.1f} J/g over 5.5 K -> C_V^diff={Cv_diff_rescaled:.1f} J/(gK)),")
print(f"  which already consumes {100.0*du_pt7_rescaled/du_hess_210_100:.1f}% of the Ice-Ih→HDL ceiling (violated for any LDA excess energy Δu_LDA-Ih > {du_hess_210_100 - du_pt7_rescaled:.1f} J/g = {(du_hess_210_100 - du_pt7_rescaled)*M_H2O:.2f} kJ/mol)!")
assert du_exp[6] > du_hess_273 and ratio_I0 > 3.0 and (du_hess_210_100 - du_pt7_rescaled) < 35.0

# Exact VFT data points from arXiv:2609.26442 Fig. 3 inset (MB-pol isochore)
VFT_PABST = np.array([
    [370.0, 1.4544e-12], [350.0, 2.0502e-12], [330.0, 2.9403e-12],
    [310.0, 4.8536e-12], [290.0, 9.2719e-12], [270.0, 2.2720e-11],
    [250.0, 9.7919e-11], [240.0, 2.5833e-10], [230.0, 7.3029e-10],
    [220.0, 4.8497e-09],
])
popt_vft, _ = curve_fit(lambda T, lt0, D, T0: lt0 + (D/np.log(10.0))/(T - T0),
                        VFT_PABST[:,0], np.log10(VFT_PABST[:,1]), p0=[-13.5, 600.0, 165.0])
tau0_p, D_p, T0_p = 10.0**popt_vft[0], popt_vft[1], popt_vft[2]
Tg_pabst = T0_p + D_p / np.log(100.0 / tau0_p)
tau_210_pabst = tau0_p * np.exp(D_p / (210.0 - T0_p))
print(f"\n  VFT fit to arXiv:2609.26442 Fig. 3 inset: τ0={tau0_p:.3e} s, D={D_p:.2f} K, T0={T0_p:.2f} K -> Tg={Tg_pabst:.2f} K, τ(210 K)={tau_210_pabst*1e9:.1f} ns")

def solve_tnm_exact(q_heat, q_cool=75.0, T_start=220.0, T_anneal=210.0, t_anneal_ns=20.0,
                    T_init=135.0, T_end=300.0, Cg=4.56, dC=2.72, x_nl=0.85, beta=0.77, dT_step=0.5):
    """Exact Boltzmann-superposition TNM solver (correct inner sum k=j..n)."""
    T_hist = [T_start]
    dt_hist = [0.0]
    for T in np.arange(T_start - dT_step, T_anneal - 1e-9, -dT_step):
        T_hist.append(T); dt_hist.append((dT_step / q_cool) * 1e-9)
    if t_anneal_ns > 0:
        for _ in range(40):
            T_hist.append(T_anneal); dt_hist.append((t_anneal_ns / 40.0) * 1e-9)
    for T in np.arange(T_anneal - dT_step, T_init - 1e-9, -dT_step):
        T_hist.append(T); dt_hist.append((dT_step / q_cool) * 1e-9)
    i_heat = len(T_hist) - 1
    for T in np.arange(T_init + dT_step, T_end + 1e-9, dT_step):
        T_hist.append(T); dt_hist.append((dT_step / q_heat) * 1e-9)
    T_hist = np.array(T_hist); dt_hist = np.array(dt_hist)
    dT = np.diff(T_hist)
    N = len(T_hist)
    Tf = np.zeros(N); Tf[0] = T_hist[0]
    xi = np.zeros(N)
    for n in range(1, N):
        exp_arg = x_nl*D_p/max(T_hist[n]-T0_p, 1.0) + (1.0-x_nl)*D_p/max(Tf[n-1]-T0_p, 1.0)
        tau_k = tau0_p * np.exp(min(exp_arg, 500.0))
        xi[n] = xi[n-1] + dt_hist[n] / tau_k
        dxi = xi[n] - xi[:n]
        Tf[n] = T_hist[0] + np.sum(dT[:n] * (1.0 - np.exp(-(dxi**beta))))
    Th = T_hist[i_heat:]; Tfh = Tf[i_heat:]
    # Exact differential C_V on step midpoints & exact trapezoidal integral vs analytical identity:
    Cv_step = Cg + dC * np.diff(Tfh) / np.diff(Th)
    U_num = np.concatenate([[0.0], np.cumsum(Cv_step * np.diff(Th))])
    U_ana = Cg*(Th - T_init) + dC*(Tfh - Tfh[0])
    Csec_ana = np.concatenate([[Cg], U_ana[1:] / (Th[1:] - T_init)])
    Cdiff = Cg + dC * np.gradient(Tfh, Th)
    return Th, Tfh, Cdiff, Csec_ana, np.max(np.abs(U_num - U_ana))

# Verify Theorem 1 across wide TNM parameter sweep (x, beta, q_heat, t_anneal)
max_id_err = 0.0
max_sec_excess_over_Cliq = -1e9
for x_nl in [0.3, 0.6, 0.85, 1.0]:
    for beta in [0.4, 0.77, 1.0]:
        for q_h in [0.5, 4.16, 13.0, 50.0]:
            Th, Tfh, Cdiff, Csec, id_err = solve_tnm_exact(q_h, x_nl=x_nl, beta=beta, dT_step=1.0)
            max_id_err = max(max_id_err, id_err)
            max_sec_excess_over_Cliq = max(max_sec_excess_over_Cliq, np.max(Csec) - (4.56 + 2.72))

print(f"\n[PASS] Exact TNM Secant-Ceiling Theorem verified over 48 parameter combinations:")
print(f"    Max |U_num - U_exact_analytical| = {max_id_err:.2e} J/g")
print(f"    Max (C̄_V^TNM - C_V^liq) across ALL runs = {max_sec_excess_over_Cliq:.4f} J/(gK) <= 0 (STRICT ZERO-OVERSHOOT CEILING!)")
assert max_id_err < 1e-11
assert max_sec_excess_over_Cliq <= 1e-12

# Run exact protocol of 2609.26442 (x=0.85, beta=0.77, q=4.16 & 13 K/ns) on BOTH classical MB-pol & quantum water baselines
for label, Cg_v, dC_v in [("Classical DNN@MB-pol baseline", 4.56, 2.72),
                          ("Real quantum water baseline",   1.40, 2.73)]:
    Th4, Tfh4, Cd4, Cs4, _ = solve_tnm_exact(4.16, Cg=Cg_v, dC=dC_v, t_anneal_ns=25.0)
    Th13, Tfh13, Cd13, Cs13, _ = solve_tnm_exact(13.0, Cg=Cg_v, dC=dC_v, t_anneal_ns=25.0)
    ip4, ip13 = np.argmax(Cd4), np.argmax(Cd13)
    print(f"  TNM [{label}, Cg={Cg_v:.2f}, Cliq={Cg_v+dC_v:.2f} J/(gK)]:")
    print(f"    q= 4.16 K/ns: diff peak={Cd4[ip4]:.2f} J/(gK) at {Th4[ip4]:.1f} K | secant at peak={Cs4[ip4]:.2f}, at 300 K={Cs4[-1]:.2f} J/(gK) (max rise +{Cs4[-1]-Cg_v:.2f})")
    print(f"    q=13.00 K/ns: diff peak={Cd13[ip13]:.2f} J/(gK) at {Th13[ip13]:.1f} K | secant at peak={Cs13[ip13]:.2f}, at 300 K={Cs13[-1]:.2f} J/(gK) (max rise +{Cs13[-1]-Cg_v:.2f})")
    assert np.max(Cs4) < Cg_v + dC_v and np.max(Cs13) < Cg_v + dC_v

# Exact MD 4 K/ns curve from arXiv:2609.26442 Fig. 1 (sampled at 15 key anchor nodes from PDF vector extraction,
# reproducing exact integral): T_start=175 K (flat Cg=4.544 below 175 K), peak 8.813 at 230.56 K, 7.276 at 300 K
MD4_ANCHORS = np.array([
    [135.0, 4.544], [175.0, 4.544], [190.0, 4.550], [200.0, 4.598], [210.0, 4.809],
    [220.0, 5.557], [225.0, 6.800], [230.56, 8.813], [235.0, 8.250], [240.0, 7.875],
    [250.0, 7.577], [260.0, 7.420], [270.0, 7.349], [285.0, 7.300], [300.0, 7.276],
])
U_md4 = np.concatenate([[0.0], np.cumsum(0.5*(MD4_ANCHORS[1:,1]+MD4_ANCHORS[:-1,1])*np.diff(MD4_ANCHORS[:,0]))])
Csec_md4 = U_md4[1:] / (MD4_ANCHORS[1:,0] - 135.0)
csec_at_230 = np.interp(230.56, MD4_ANCHORS[1:,0], Csec_md4)
csec_at_300 = Csec_md4[-1]
ratio_md_vs_exp = dCbar_exp / (csec_at_230 - 4.544)
print(f"  Direct secant integration of Pabst-Hassanali MD 4 K/ns curve:")
print(f"    Differential peak = 8.813 J/(gK) at 230.6 K -> SECANT at 230.6 K = {csec_at_230:.3f} J/(gK) (rise +{csec_at_230-4.544:.3f} J/(gK))")
print(f"    SECANT at 300.0 K = {csec_at_300:.3f} J/(gK) (max rise +{csec_at_300-4.544:.3f} J/(gK))")
print(f"    Ratio of You et al. secant jump (+{dCbar_exp:.2f}) to MD 4 K/ns secant rise at peak (+{csec_at_230-4.544:.2f}): {ratio_md_vs_exp:.1f}x")
assert ratio_md_vs_exp > 15.0

# =============================================================================
# MODULE 4: DYNAMICAL ACCESSIBILITY WINDOW & CRITICAL EXCLUSION ZONE
# =============================================================================
print("\n" + "=" * 80)
print("PART 4: DYNAMICAL ACCESSIBILITY, MODEL H/A SLOWING DOWN & CRITICAL EXCLUSION ZONE")
print("=" * 80)

# Mussa-Berthelard-Caupin-Issenmann (2023, arXiv:2307.14479 Table III) experimental high-P viscosity VFT fits
MUSSA_P = np.array([0.1, 20.0, 30.0, 50.0, 80.0, 90.0, 100.0, 125.0, 150.0, 200.0, 250.0, 297.5])
MUSSA_ETA0 = np.array([43.3, 26.27, 28.20, 28.77, 30.87, 31.69, 32.4, 32.8, 33.93, 38.0, 42.8, 46.6]) * 1e-6 # Pa*s
MUSSA_B = np.array([394.0, 553.0, 531.0, 538.0, 533.0, 529.0, 518.0, 533.0, 520.0, 514.0, 487.0, 472.0])
MUSSA_T0 = np.array([167.6, 141.4, 144.6, 141.7, 139.8, 139.8, 141.9, 137.5, 140.2, 137.3, 141.3, 143.2])

def eta_exp_mussa(T, P_MPa):
    """Log-linear pressure interpolation of experimental VFT shear viscosity [Pa*s]."""
    if P_MPa <= MUSSA_P[0]:
        return MUSSA_ETA0[0] * np.exp(MUSSA_B[0] / (T - MUSSA_T0[0]))
    if P_MPa >= MUSSA_P[-1]:
        return MUSSA_ETA0[-1] * np.exp(MUSSA_B[-1] / (T - MUSSA_T0[-1]))
    i = np.searchsorted(MUSSA_P, P_MPa) - 1
    w = (P_MPa - MUSSA_P[i]) / (MUSSA_P[i+1] - MUSSA_P[i])
    ln1 = np.log(MUSSA_ETA0[i]) + MUSSA_B[i] / (T - MUSSA_T0[i])
    ln2 = np.log(MUSSA_ETA0[i+1]) + MUSSA_B[i+1] / (T - MUSSA_T0[i+1])
    return np.exp((1.0 - w)*ln1 + w*ln2)

eta_210_01 = eta_exp_mussa(210.0, 0.1)
eta_210_100 = eta_exp_mussa(210.0, 100.0)
eta_210_200 = eta_exp_mussa(210.0, 200.0)
Tg_01 = MUSSA_T0[0] + MUSSA_B[0] / np.log(1e12 / MUSSA_ETA0[0])
Tg_100 = MUSSA_T0[6] + MUSSA_B[6] / np.log(1e12 / MUSSA_ETA0[6])
print(f"  Experimental viscosity pressure-acceleration (Mussa et al. 2023):")
print(f"    η(210 K, 0.1 MPa) = {eta_210_01*1e3:.1f} mPa·s (Tg={Tg_01:.1f} K) vs η(210 K, 100 MPa) = {eta_210_100*1e3:.1f} mPa·s (Tg={Tg_100:.1f} K) -> {eta_210_01/eta_210_100:.2f}x faster!")
print(f"    η(210 K, 200 MPa) = {eta_210_200*1e3:.1f} mPa·s -> {eta_210_01/eta_210_200:.2f}x faster than 0.1 MPa!")
assert eta_210_01 / eta_210_100 > 7.0

# Exact experimental homogeneous nucleation curve T_H(P) (Holten et al. 2014 Eq. A1) and Ice Ih melting curve T_M(P)
def Tm_Ih(P_MPa):
    return 273.15 - 0.0743 * P_MPa - 1.45e-4 * (P_MPa**2)

def TH_exp(P_MPa):
    if P_MPa <= 0.1:
        return 235.15
    f = lambda T: 0.1*(1.0 + 2282.7*(1.0 - (T/235.15)**6.243) + 157.24*(1.0 - (T/235.15)**79.81)) - P_MPa
    return brentq(f, 170.0, 236.0)

def cnt_J_calibrated(T, P_MPa):
    """
    CNT nucleation rate J_hom(T, P) [m^-3 s^-1] following Espinosa-Vega-Sanz (arXiv:2501.07122, 2003.02755),
    with interfacial free energy offset gamma_0(P) calibrated to exact experimental HNL T_H(P) at J_HNL = 10^15 m^-3 s^-1.
    """
    Tm = Tm_Ih(P_MPa)
    dT = Tm - T
    if dT <= 0.1:
        return 0.0
    lnA = lambda dt: 91.656 - 0.11729*dt - 0.00081401*(dt**2)
    rho_n = lambda dt: ((0.906 + 0.14e-3*dt) * 1e3 / M_H2O) * NA
    dmu_J = lambda dt: max(0.0012522 + 0.0044213*dt - 1.6401e-5*dt**2 - 1.259e-7*dt**3, 1e-6) * 4184.0 / NA
    s_int = 0.27 + 0.03 * (P_MPa / 200.0) # mJ/(m^2 K) from Espinosa et al. PRL 2016 p. 4
    TH = TH_exp(P_MPa)
    dTH = Tm - TH
    barrier_H = lnA(dTH) - np.log(1e15)
    gamma_H_mJ = ((3.0*barrier_H*(rho_n(dTH)**2)*(dmu_J(dTH)**2)*KB*TH)/(16.0*np.pi))**(1.0/3.0) * 1e3
    gamma0 = gamma_H_mJ + s_int * dTH
    gamma = max(gamma0 - s_int * dT, 5.0) * 1e-3
    dGc_kBT = (16.0*np.pi*(gamma**3)) / (3.0*(rho_n(dT)**2)*(dmu_J(dT)**2)*KB*T)
    return np.exp(max(min(lnA(dT) - dGc_kBT, 300.0), -700.0))

# Verify HNL calibration exactness
for P_chk in [0.1, 50.0, 100.0, 150.0, 200.0]:
    J_hnl = cnt_J_calibrated(TH_exp(P_chk), P_chk)
    assert abs(np.log10(J_hnl) - 15.0) < 1e-8

# Model H (Kawasaki-Ferrell) & Model A critical slowing down + KJMA bulk vs optimal mesoscopic droplet window
X_ETA = 0.065
Z_H = 3.0 + X_ETA   # 3.065 (conserved fluid hydrodynamic Rayleigh mode)
Z_A = 2.024         # non-conserved relaxation lower bound
R_D = 1.05          # universal Kawasaki amplitude
XI_0 = 0.20e-9      # m (bare correlation length; sensitivity checked over 0.15-0.30 nm)
LAM_FS = 5.0        # minimum L / xi to avoid finite-size rounding
T_PROBE_YOU = 12.6e-9 # s (first X-ray probe delay in You et al. 2026)

candidates = [
    ("Holten-Anisimov (2012)",  227.4,  13.5),
    ("Caupin-Anisimov (2019)",  218.1,  71.9),
    ("You et al. (2026)",       208.0, 100.2),
    ("Mishima-Sumita (2023)",   207.0, 105.0),
    ("Shi-Tanaka (2020)",       184.0, 173.0),
]

print(f"\n  Critical Slowing Down & Metastability Bounds (Model H: z_H={Z_H:.3f}, R_D={R_D}, ξ_0=0.20 nm, Λ={LAM_FS:.0f}):")
print(f"  {'Candidate':24s} {'Tc':>5s} {'Pc':>5s} {'η(mPas)':>8s} {'log10J':>6s} {'ξ_12.6ns':>9s} {'τ_KJMA':>9s} {'ξ_bulk':>8s} {'ξ_fund':>8s} {'R_opt':>7s} {'t_opt':>9s} {'ΔT_W':>7s}")
cand_summary = {}
for name, Tc, Pc in candidates:
    eta_c = eta_exp_mussa(Tc, Pc)
    J_cnt = cnt_J_calibrated(Tc, Pc)
    # 1. Max xi equilibrated within You et al.'s t_obs = 12.6 ns (Model H):
    xi_you_H = (R_D * KB * Tc * T_PROBE_YOU * (XI_0**X_ETA) / (6.0*np.pi*eta_c))**(1.0 / Z_H)
    # 2. Model A bound within 12.6 ns (using dielectric tau_D = 9.3e-9 * eta_c):
    tau_D_c = 9.3e-9 * eta_c
    xi_you_A = XI_0 * (T_PROBE_YOU / tau_D_c)**(1.0 / Z_A)
    # 3. KJMA bulk crystallization time (X_c = 0.05) with Wilson-Frenkel crystal growth velocity:
    #    D_s ~ kB*T / (4*pi*eta*R_h) with 2*R_h = 0.32 nm (Mussa et al. 2023 line 292) * SE violation factor ~ 2
    D_s = 2.0 * KB * Tc / (4.0 * np.pi * eta_c * 0.16e-9)
    a_mol = 0.30e-9
    dT_c = Tm_Ih(Pc) - Tc
    dmu_c = (0.0012522 + 0.0044213*dT_c - 1.6401e-5*dT_c**2 - 1.259e-7*dT_c**3) * 4184.0 / NA
    v_g = (D_s / a_mol) * (1.0 - np.exp(-dmu_c / (KB * Tc)))
    tau_kjma = (3.0 * (-np.log(1.0 - 0.05)) / (np.pi * J_cnt * (v_g**3)))**(0.25)
    xi_bulk = (R_D * KB * Tc * tau_kjma * (XI_0**X_ETA) / (6.0*np.pi*eta_c))**(1.0 / Z_H)
    # 4. Fundamental 6th-root metastability ceiling (isolated optimal volume V_opt = (Lam*xi_fund)^3):
    xi_fund = (R_D * KB * Tc * (XI_0**X_ETA) / (6.0*np.pi*(LAM_FS**3)*eta_c*J_cnt))**(1.0 / (6.0 + X_ETA))
    V_opt = (LAM_FS * xi_fund)**3
    R_opt = (3.0 * V_opt / (4.0 * np.pi))**(1.0/3.0)
    t_opt = (6.0*np.pi*eta_c*(xi_fund**3)/(R_D*KB*Tc)) * (xi_fund/XI_0)**X_ETA
    dT_min_W = Tc * (XI_0 / xi_fund)**(1.0 / NU_3D)
    cand_summary[name] = dict(eta_c=eta_c, J_cnt=J_cnt, xi_you_H=xi_you_H, xi_you_A=xi_you_A,
                              tau_kjma=tau_kjma, xi_bulk=xi_bulk, xi_fund=xi_fund, R_opt=R_opt,
                              t_opt=t_opt, dT_min_W=dT_min_W, tau_D_c=tau_D_c, v_g=v_g)
    print(f"  {name:24s} {Tc:5.1f} {Pc:5.1f} {eta_c*1e3:8.1f} {np.log10(J_cnt):6.2f} "
          f"{xi_you_H*1e9:7.2f}nm {tau_kjma*1e6:7.2f}us {xi_bulk*1e9:6.2f}nm "
          f"{xi_fund*1e9:6.2f}nm {R_opt*1e9:5.1f}nm {t_opt*1e3:7.2f}ms {dT_min_W:6.3f}K")

# Sensitivity check at You et al. (208 K, 100.2 MPa):
# (a) Koop-Murray/Laksmono capped J = 10^21 m^-3 s^-1; (b) 10x higher viscosity (glassy crossover); (c) Model A vs Model H
s_you = cand_summary["You et al. (2026)"]
eta_y, J_y, Tc_y = s_you['eta_c'], s_you['J_cnt'], 208.0
xi_fund_KM = (R_D * KB * Tc_y * (XI_0**X_ETA) / (6.0*np.pi*(LAM_FS**3)*eta_y*1e21))**(1.0 / (6.0 + X_ETA))
xi_fund_10eta = (R_D * KB * Tc_y * (XI_0**X_ETA) / (6.0*np.pi*(LAM_FS**3)*(10.0*eta_y)*J_y))**(1.0 / (6.0 + X_ETA))
xi_12ns_10eta = (R_D * KB * Tc_y * T_PROBE_YOU * (XI_0**X_ETA) / (6.0*np.pi*(10.0*eta_y)))**(1.0 / Z_H)
tau_1nm_H = (6.0*np.pi*eta_y*(1e-9**3)/(R_D*KB*Tc_y)) * (1e-9/XI_0)**X_ETA
# Laplace pressure inside optimal droplet of radius R_opt (gamma_lv ~ 80 mN/m for supercooled water)
dP_lap_MPa = 2.0 * 0.080 / s_you['R_opt'] * 1e-6

print(f"\n  Sensitivity & Physical Checks at You et al. (208 K, 100.2 MPa):")
print(f"    Model H relaxation time for ξ = 1.0 nm: τ_ξ^(H)(1 nm) = {tau_1nm_H*1e9:.1f} ns (>> 12.6 ns probe!)")
print(f"    Model H max ξ in 12.6 ns: {s_you['xi_you_H']*1e9:.2f} nm (10x higher η: {xi_12ns_10eta*1e9:.2f} nm); Model A (τ_D={s_you['tau_D_c']*1e9:.2f} ns): {s_you['xi_you_A']*1e9:.2f} nm")
print(f"    Fundamental ceiling ξ_fund: {s_you['xi_fund']*1e9:.2f} nm (CNT J={J_y:.2e}), {xi_fund_KM*1e9:.2f} nm (Koop-Murray cap J=1e21), {xi_fund_10eta*1e9:.2f} nm (10x higher η)")
print(f"    Optimal droplet radius R_opt = {s_you['R_opt']*1e9:.1f} nm -> Laplace ΔP = {dP_lap_MPa:.2f} MPa (<< Pc=100.2 MPa), t_opt/τ_D = {s_you['t_opt']/s_you['tau_D_c']:.2e} (zero glass arrest!)")

assert s_you['xi_you_H'] < 0.35e-9    # < 0.35 nm (sub-hydration-shell) in 12.6 ns under Model H!
assert s_you['xi_you_A'] < 1.0e-9     # < 1.0 nm even under non-conserved Model A (dielectric tau_D)!
assert s_you['xi_fund'] > 10e-9       # > 10 nm accessible in optimal mesoscopic pressurized droplet!
assert xi_fund_10eta > 9e-9           # > 9 nm even under 10x viscosity enhancement!
assert dP_lap_MPa < 5.0               # Laplace pressure negligible vs Pc ~ 100 MPa!
assert s_you['t_opt'] / s_you['tau_D_c'] > 1e5 # >5 decades separation from structural glass arrest!

print("\n" + "=" * 80)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
print("=" * 80)
