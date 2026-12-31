#!/usr/bin/env python3
"""
Verification script for PC-000529: Liquid-liquid critical point of bulk supercooled water.

Strictly offline, Python 3 stdlib + numpy + scipy only.
Reproduces and asserts every numerical result, theorem, parameter sweep, and bound in SOLUTION.md:
  Part 1: Official IAPWS R10-06(2009) Ice Ih EoS & IAPWS G12-15 (Holten-Sengers-Anisimov 2014)
          supercooled water EoS verification (restricted strictly to thermodynamically stable
          kappa_T > 0 states), exact First-Law (Hess's Law) constant-volume and constant-pressure
          calorimetric ceilings, thermoelastic stress & acoustic release time, and TIP4P/2005
          LDA isochore trajectory (Singh et al. 2016).
  Part 2: Exact 3D-Ising critical-scaling integrability (critical isochore/Widom line alpha=0.1101,
          critical isobar 1-1/delta=0.7912), path- and xi_0-dependent two-scale-factor & Schofield
          linear-model amplitude tables across xi_0 in [0.10, 0.30] nm and field-mixing slopes
          c_h in [0.5, 2.5], explicitly contrasting the critical-isochore cap (0.34 J/(g K) for
          xi_0 >= 0.15 nm) with the critical-isobar excess (1.12 J/(g K) at 0.20 nm; 2.66 J/(g K)
          at 0.15 nm, exceeding the rescaled rise of 2.45 J/(g K)).
  Part 3: Exact Two-Part TNM Secant-Ceiling Theorem (universal zero-overshoot ceiling C_V^liq and
          equilibrated-preparation fictive-temperature ceiling), audit of nominal vs energy-bound-
          rescaled You et al. data (f_cal = 0.380 -> Pt 7 = 3.813 J/(g K) < 4.13 J/(g K), ratio
          2.802 < 2.950), audit of Pabst & Hassanali's specific hyperquenched fit (arXiv:2609.26442)
          on a common secant & rescaled footing, and multi-parameter TNM sweep separating admissible
          parameter/calibration regimes (which CAN reproduce the rescaled rise) from excluded regimes.
  Part 4: Dynamical accessibility window, Model H & Model A critical slowing down vs
          Mussa-Caupin (arXiv:2307.14479) experimental high-pressure viscosity, Espinosa-Vega-Sanz
          CNT nucleation rates (arXiv:2501.07122, 2003.02755) calibrated to exact experimental
          T_H(P) (arXiv:1403.6777), KJMA bulk ceiling xi_bulk, and protocol-independent fundamental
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
print("=" * 84)
print("PART 1: IAPWS R10-06(2009) ICE Ih, IAPWS G12-15, TIP4P/2005 TSEOS & FIRST-LAW BOUNDS")
print("=" * 84)

def iapws_ice_ih(T, p_Pa):
    """
    Official IAPWS R10-06(2009) Equation of State 2006 for H2O Ice Ih (Feistel & Wagner 2006).
    Uses the IAPWS-95 reference state s0 (u^L(Tt, pt^num)=0, s^L(Tt, pt^num)=0).
    Returns dict with g, h, u, s, cp, cv, rho, alpha, beta, kappa_T, kappa_s, w (all SI).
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

# Verify IAPWS R10-06(2009) against Table 6 of IAPWS Ice-2009 release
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
ice_205 = iapws_ice_ih(204.587, 101325.0)
ice_210 = iapws_ice_ih(210.0, 101325.0)
ice_273 = iapws_ice_ih(273.152519, 101325.0)
cbar_ih_205 = (ice_205['u'] - ice_135['u']) / (1e3 * (204.587 - 135.0))
print(f"  Ice Ih (135 K, 0.1 MPa): u = {ice_135['u']/1e3:.3f} J/g, cp = {ice_135['cp']/1e3:.4f}, cv = {ice_135['cv']/1e3:.4f} J/(g K), w = {ice_135['w']:.1f} m/s")
print(f"  Ice Ih (210 K, 0.1 MPa): u = {ice_210['u']/1e3:.3f} J/g, cp = {ice_210['cp']/1e3:.4f}, cv = {ice_210['cv']/1e3:.4f} J/(g K), w = {ice_210['w']:.1f} m/s")
print(f"  Ice Ih (135->204.59 K) secant C_bar_v = {cbar_ih_205:.4f} J/(g K), Δu = {(ice_205['u']-ice_135['u'])/1e3:.2f} J/g")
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
print(f"  Triple point alignment: |g^L - g^Ih| = {dg_tp:.5f} J/kg, u^L(Tt) = {r_liq_tp['u']:.5f} J/kg, s^L(Tt) = {r_liq_tp['s']:.5f} J/(kg K)")
assert dg_tp < 1e-2 and abs(r_liq_tp['s']) < 1e-3

# Exact First-Law (Hess's Law) Ceilings on strictly thermodynamically stable G12-15 states (kappa_T > 0, cP >= cV > 0).
# Note: (210 K, 0.1 MPa) lies below G12-15's critical temperature (228.2 K) where G12-15 extrapolates to kappa_T < 0,
# so we strictly restrict First-Law bounds to verified stable G12-15 states!
r_210_01_chk = iapws_g12_15(210.0, 0.101325)
assert r_210_01_chk['kappa_T'] < 0.0  # confirm G12-15 instability at (210 K, 0.1 MPa) -> omitted from bounds

print("\n  Exact First-Law Ceilings on verified thermodynamically stable IAPWS G12-15 states (κ_T > 0, c_P >= c_V > 0):")
print("    Δu_max(135 K,p0 -> T,P) = u_liq(T,P) - u_Ih(135 K,p0)  [constant-V / zero-work bound]")
print("    Δh_max(135 K,P  -> T,P) = h_liq(T,P) - h_Ih(135 K,P)   [constant-P isobaric bound]")
u_ih_135 = ice_135['u']
hess_results = {}
for label, T, P in [
    ("HDL eq. (210 K, 100 MPa)",          210.0,  100.0),
    ("HDL eq. (210 K, 150 MPa)",          210.0,  150.0),
    ("HDL eq. (210 K, 200 MPa)",          210.0,  200.0),
    ("Supercooled (235.15 K, 0.1 MPa)",   235.15, 0.101325),
    ("Normal liquid (273.15 K, 0.1 MPa)", 273.15, 0.101325),
]:
    rl = iapws_g12_15(T, P)
    assert rl['kappa_T'] > 0.0 and rl['cP'] >= rl['cV'] > 0.0
    ice_at_P = iapws_ice_ih(135.0, P * 1e6)
    du_max_Jg = (rl['u'] - u_ih_135) / 1e3
    dh_max_Jg = (rl['h'] - ice_at_P['h']) / 1e3
    cbar_u = du_max_Jg / (T - 135.0)
    cbar_h = dh_max_Jg / (T - 135.0)
    hess_results[label] = (du_max_Jg, cbar_u, dh_max_Jg, cbar_h, rl['cV']/1e3, rl['cP']/1e3, rl['rho'])
    print(f"    {label:35s}: Δu_max={du_max_Jg:6.2f} J/g (C̄_V={cbar_u:4.2f}), Δh_max(P)={dh_max_Jg:6.2f} J/g (C̄_P={cbar_h:4.2f}), cV={rl['cV']/1e3:.2f}, cP={rl['cP']/1e3:.2f}, ρ={rl['rho']:.1f}")

# Experimental LDA crystallization enthalpy (Handa, Mishima & Whalley 1986, J. Chem. Phys. 84, 2766):
# heat evolved in reported Tian-Calvet run = 1425 J/mol (LDA -> Ice Ic) + 35.5 J/mol (Ice Ic -> Ih) = 1460.5 J/mol
du_lda_ih_exp = 1460.5 / (M_H2O * 1e3)  # J/g (~81.1 J/g)
print(f"  Experimental LDA excess internal energy above Ice Ih (Handa, Mishima & Whalley 1986: 1425+35.5 = 1460.5 J/mol = {du_lda_ih_exp:.1f} J/g):")
print(f"    Implied Δu(LDA 135 K -> HDL 210 K, 100 MPa) ≈ {hess_results['HDL eq. (210 K, 100 MPa)'][0] - du_lda_ih_exp:.1f} J/g (C̄_V ≈ {(hess_results['HDL eq. (210 K, 100 MPa)'][0] - du_lda_ih_exp)/75.082:.2f} J/(g K))")

# Acoustic release time across You et al. film (d_eff = 35.3 um / cos(20 deg) = 37.5655 um)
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
# MODULE 2: 3D-ISING INTEGRABILITY, ISOCHORE VS ISOBAR SENSITIVITY & LINEAR MODEL
# =============================================================================
print("\n" + "=" * 84)
print("PART 2: 3D-ISING INTEGRABILITY & PATH-/xi_0-DEPENDENT ISOCHORE VS ISOBAR BOUNDS")
print("=" * 84)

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

# Exact Schofield Linear-Model Parametric 3D-Ising EoS centered at (Tc=208 K, Pc=100.2 MPa)
b2_lm = (DELTA_3D - 3.0) / ((DELTA_3D - 1.0) * (1.0 - 2.0 * BETA_3D))
p4_lm = (3.0 - 2.0*BETA_3D*DELTA_3D) / (2.0*(2.0 - ALPHA_3D) - 4.0)
p2_lm = (-3.0 - b2_lm + 2.0*b2_lm*BETA_3D*DELTA_3D - 4.0*p4_lm) / (2.0*b2_lm*(1.0 - ALPHA_3D))
p0_lm = (1.0 - 2.0*p2_lm) / (2.0*(2.0 - ALPHA_3D)*b2_lm)
lm_amp_cv = (2.0 - ALPHA_3D) * (1.0 - ALPHA_3D) * p0_lm

for th_test in [0.0, 0.3, 0.7, 1.0, 1.1]:
    p_val = p0_lm + p2_lm*th_test**2 + p4_lm*th_test**4
    dp_val = 2.0*p2_lm*th_test + 4.0*p4_lm*th_test**3
    lhs = (2.0 - ALPHA_3D)*2.0*b2_lm*th_test*p_val + (1.0 - b2_lm*th_test**2)*dp_val
    rhs = th_test*(2.0*b2_lm*BETA_3D*DELTA_3D*(th_test**2)*(1.0 - th_test**2) + (1.0 - b2_lm*th_test**2)*(1.0 - 3.0*th_test**2))
    assert abs(lhs - rhs) < 1e-13

def linear_model_solve(r_val, h_val):
    """Solve Schofield linear model for (R, theta) given (r_val, h_val) in 1-phase region."""
    if abs(h_val) < 1e-30:
        return (r_val, 0.0) if r_val >= 0 else (-r_val / (b2_lm - 1.0), 1.0)
    sgn = 1.0 if h_val >= 0 else -1.0
    ha = abs(h_val)
    th_iso = 1.0 / np.sqrt(b2_lm)
    if abs(r_val) < 1e-30:
        th = th_iso
        R = (ha / (th * (1.0 - th**2)))**(1.0 / (BETA_3D * DELTA_3D))
        return R, sgn * th
    elif r_val > 0:
        th = brentq(lambda th: (r_val / (1.0 - b2_lm*th**2))**(BETA_3D*DELTA_3D) * th * (1.0 - th**2) - ha,
                    0.0, th_iso - 1e-14, xtol=1e-14, rtol=1e-14)
        return r_val / (1.0 - b2_lm*th**2), sgn * th
    else:
        th = brentq(lambda th: ((-r_val) / (b2_lm*th**2 - 1.0))**(BETA_3D*DELTA_3D) * th * (1.0 - th**2) - ha,
                    th_iso + 1e-14, 1.0 - 1e-14, xtol=1e-14, rtol=1e-14)
        return (-r_val) / (b2_lm*th**2 - 1.0), sgn * th

def lm_free_energy_and_derivs(r_val, h_val):
    """Exact singular potential f_sing = -R^(2-alpha)*p(theta) and derivatives (-df/dr, -df/dh, chi)."""
    R, th = linear_model_solve(r_val, h_val)
    p = p0_lm + p2_lm*th**2 + p4_lm*th**4
    f_sing = -(R**(2.0 - ALPHA_3D)) * p
    M = (R**BETA_3D) * th
    J = (1.0 - b2_lm*th**2)*(1.0 - 3.0*th**2) + 2.0*b2_lm*BETA_3D*DELTA_3D*(th**2)*(1.0 - th**2)
    dR_dh = (2.0*b2_lm*R*th) / (R**(BETA_3D*DELTA_3D) * J)
    dth_dh = (1.0 - b2_lm*th**2) / (R**(BETA_3D*DELTA_3D) * J)
    chi = BETA_3D*(R**(BETA_3D - 1.0))*th*dR_dh + (R**BETA_3D)*dth_dh
    dp = 2.0*p2_lm*th + 4.0*p4_lm*th**3
    dR_dr = (1.0 - 3.0*th**2) / J
    dth_dr = -(BETA_3D*DELTA_3D * th * (1.0 - th**2)) / (R * J)
    s_sing = (2.0 - ALPHA_3D)*(R**(1.0 - ALPHA_3D))*p*dR_dr + (R**(2.0 - ALPHA_3D))*dp*dth_dr
    return f_sing, M, s_sing, chi, R, th

# Verify exact 3D-Ising scaling exponents numerically along BOTH Widom line (h=0) and Critical Isobar (P=Pc)
rs_w = np.array([1e-5, 1e-4, 1e-3, 1e-2])
chis_w = np.array([lm_free_energy_and_derivs(rv, 0.0)[3] for rv in rs_w])
cv_w = np.array([(lm_free_energy_and_derivs(rv*(1+1e-4), 0.0)[2] - lm_free_energy_and_derivs(rv*(1-1e-4), 0.0)[2])/(2e-4*rv) for rv in rs_w])
slope_gamma = -np.polyfit(np.log(rs_w), np.log(chis_w), 1)[0]
slope_alpha = -np.polyfit(np.log(rs_w), np.log(cv_w), 1)[0]

ts_iso = np.array([1e-10, 1e-9, 1e-8, 1e-7])
chis_iso = np.array([lm_free_energy_and_derivs(-tv, 1.5*tv)[3] for tv in ts_iso])
slope_isobar = -np.polyfit(np.log(ts_iso), np.log(chis_iso), 1)[0]
print(f"\n[PASS] Schofield 3D-Ising Linear Model verified numerically (ODE residual < 1e-13):")
print(f"    Widom line (h=0):        chi ~ r^(-{slope_gamma:.5f}) [exact γ={GAMMA_3D:.5f}], C_V^sing ~ r^(-{slope_alpha:.5f}) [exact α={ALPHA_3D:.5f}]")
print(f"    Critical isobar (P=Pc):  C_P^sing ~ |t|^(-{slope_isobar:.5f}) [exact 1-1/δ={EXP_ISOBAR:.5f}]")
assert abs(slope_gamma - GAMMA_3D) < 1e-4 and abs(slope_alpha - ALPHA_3D) < 1e-3 and abs(slope_isobar - EXP_ISOBAR) < 1e-3

# Full xi_0 sensitivity table: Critical Isochore (two-scale-factor universal) vs Critical Isobar (Schofield, c_h=1.5)
rhoc_llcp = 1010.0
Tc_you = 208.0
T0_lda = 135.0
t0_lda = (Tc_you - T0_lda) / Tc_you
ts_int = np.geomspace(1e-12, t0_lda, 4000)
chi_isobar_c15 = np.array([lm_free_energy_and_derivs(-tv, -1.5*tv)[3] for tv in ts_int])
int_isobar_c15 = Tc_you * np.trapezoid((1.5**2) * chi_isobar_c15, ts_int)
# Tail convergence check on critical isobar:
mask_1e8 = ts_int >= 1e-8
mask_1e4 = ts_int >= 1e-4
dh_1e8 = Tc_you * np.trapezoid((1.5**2) * chi_isobar_c15[mask_1e8], ts_int[mask_1e8])
dh_1e4 = Tc_you * np.trapezoid((1.5**2) * chi_isobar_c15[mask_1e4], ts_int[mask_1e4])
tail_ratio = (int_isobar_c15 - dh_1e8) / (dh_1e8 - dh_1e4)
expected_tail_ratio = 10.0**(-4.0 / DELTA_3D)
print(f"    Critical-isobar tail ratio [1e-12,1e-8]/[1e-8,1e-4] = {tail_ratio:.5f} [exact 10^(-4/δ) = {expected_tail_ratio:.5f}]")
assert abs(tail_ratio - expected_tail_ratio) < 5e-3

# Incremental critical-isobar secant jump from Pt 3 (204.587 K) to Tc (208.0 K)
t3_you = (Tc_you - 204.587) / Tc_you
mask_t3 = ts_int >= t3_you
int_isobar_135_2046 = Tc_you * np.trapezoid((1.5**2) * chi_isobar_c15[mask_t3], ts_int[mask_t3])

# Exact full thermodynamic Schofield enthalpy identity H_sing(t)/G0 = f_sing(t) + (1-t)*df/dt
# along critical isobar (r = -t, h = -c_h*t), retaining ALL 3 chain-rule terms (C_rr + 2*c_h*dM/dr + c_h^2*chi)
# AND exact T/Tc = (1-t) prefactor, where H_sing(Tc) = 0 identically:
def lm_H_sing_full(t_pos, c_h):
    f_s, M_s, s_s, _, _, _ = lm_free_energy_and_derivs(-t_pos, -c_h * t_pos)
    # Note s_s = -df/dr and M_s = -df/dh, so df/dt = -(df/dr) - c_h*(df/dh) = s_s + c_h*M_s
    df_dt = s_s + c_h * M_s
    return f_s + (1.0 - t_pos) * df_dt

# Cross-check exact FTC enthalpy identity on [t_min, t0] against direct numerical integration of (1-t)*(-d^2f/dt^2)
H_t0_c15 = lm_H_sing_full(t0_lda, 1.5)
H_t3_c15 = lm_H_sing_full(t3_you, 1.5)
t_min_chk = 1e-8
H_tmin_c15 = lm_H_sing_full(t_min_chk, 1.5)
ts_chk = np.geomspace(t_min_chk, t0_lda, 1500)
d2f_neg_chk = []
for tv in ts_chk:
    eps = 1e-5 * tv
    _, Mp, sp, _, _, _ = lm_free_energy_and_derivs(-(tv+eps), -1.5*(tv+eps))
    _, Mm, sm, _, _, _ = lm_free_energy_and_derivs(-(tv-eps), -1.5*(tv-eps))
    d2f_neg_chk.append(-((sp + 1.5*Mp) - (sm + 1.5*Mm)) / (2.0 * eps))
ftc_quad_err = abs(np.trapezoid((1.0 - ts_chk) * np.array(d2f_neg_chk), ts_chk) - (H_tmin_c15 - H_t0_c15)) / abs(H_t0_c15)
assert ftc_quad_err < 1e-4, f"Schofield FTC check failed: rel err = {ftc_quad_err}"

# Critical-isochore factors:
#  (a) t=1-subtracted critical excess C_V^ex(t) = A_C^± (|t|^-alpha - 1): sec_fac = t0^-alpha/(1-alpha) - 1
#  (b) strictly background-constant-independent excess above C_V(135 K): t0^-alpha * alpha/(1-alpha)
#  (c) strictly background-constant-independent Pt 3 (204.59 K) -> Tc (208 K) secant rise
sec_fac_iso = t0_lda**(-ALPHA_3D) / (1.0 - ALPHA_3D) - 1.0
sec_fac_above_T0 = (t0_lda**(-ALPHA_3D)) * ALPHA_3D / (1.0 - ALPHA_3D)
sec_fac_pt3_Tc = t3_you * (t3_you**(-ALPHA_3D) - t0_lda**(-ALPHA_3D)) / ((1.0 - ALPHA_3D) * (t0_lda - t3_you))
print(f"    Schofield exact full-enthalpy FTC vs quadrature rel err = {ftc_quad_err:.2e}")
print(f"\n  Path- & ξ_0-Specific 3D-Ising Singular Secant Bounds (ρ_c={rhoc_llcp:.0f} kg/m³, T_c={Tc_you:.0f} K, 135→208 K):")
print(f"  {'ξ_0(nm)':>7s} | {'A_C^+':>6s} | {'Isoch ΔC̄_V^+/^-':>15s} | {'Isoch Pt3→Tc':>12s} | {'Isobar χ-only (jmp)':>19s} | {'Isobar FULL (jmp)':>19s} | {'ΔH_χ / ΔH_full':>15s}")
tsf_table = {}
for xi0_nm in [0.10, 0.13, 0.15, 0.17, 0.20, 0.25, 0.30]:
    xi0 = xi0_nm * 1e-9
    AC_p = (KB / (rhoc_llcp * xi0**3)) * (Q_PLUS / ALPHA_3D) / 1000.0
    AC_m = AC_p / U0_RATIO
    dCV_sec_p = AC_p * sec_fac_iso
    dCV_sec_m = AC_m * sec_fac_iso
    dCV_above_T0_m = AC_m * sec_fac_above_T0
    dCV_pt3_Tc_m = AC_m * sec_fac_pt3_Tc
    scale_phys = AC_p / lm_amp_cv
    G0_phys = scale_phys * Tc_you
    # Leading ordering-susceptibility (c_h^2 * chi) critical-isobar integral at T=Tc:
    dh_iso = scale_phys * int_isobar_c15
    cbar_p_iso = dh_iso / (Tc_you - T0_lda)
    cbar_p_2046 = scale_phys * int_isobar_135_2046 / (204.587 - T0_lda)
    jump_p_iso = cbar_p_iso - cbar_p_2046
    # Exact full thermodynamic critical-isobar enthalpy (all 3 chain-rule terms + T/Tc):
    dh_full = -G0_phys * H_t0_c15
    cbar_p_full = dh_full / (Tc_you - T0_lda)
    cbar_p_full_2046 = G0_phys * (H_t3_c15 - H_t0_c15) / (204.587 - T0_lda)
    jump_p_full = cbar_p_full - cbar_p_full_2046
    tsf_table[xi0_nm] = (AC_p, AC_m, dCV_sec_p, dCV_sec_m, cbar_p_iso, dh_iso, jump_p_iso,
                         cbar_p_full, dh_full, jump_p_full, dCV_above_T0_m, dCV_pt3_Tc_m)
    print(f"  {xi0_nm:7.2f} | {AC_p:6.3f} | {dCV_sec_p:+6.3f}/{dCV_sec_m:+6.3f} | {dCV_pt3_Tc_m:+12.3f} | {cbar_p_iso:+7.3f} ({jump_p_iso:+7.3f}) | {cbar_p_full:+7.3f} ({jump_p_full:+7.3f}) | {dh_iso:6.1f} / {dh_full:6.1f}")
print(f"    (Background-indep. critical-isochore excess above C_V(135K): +{tsf_table[0.15][10]:.3f} at ξ_0=0.15 nm, +{tsf_table[0.20][10]:.3f} at 0.20 nm; unsubtracted A_C^- t0^-α/(1-α) = +{tsf_table[0.15][1]*(sec_fac_iso+1.0):.3f} at 0.15 nm)")

# Explicitly assert the key numbers from Reviewer Point 2 + exact full-enthalpy values!
assert abs(tsf_table[0.15][3] - 0.339) < 0.002   # Critical isochore cap at xi_0 = 0.15 nm (~0.34 J/(g K))
assert abs(tsf_table[0.15][11] - 0.032) < 0.002  # Background-indep critical-isochore Pt3->Tc jump at xi_0 = 0.15 nm
assert abs(tsf_table[0.20][4] - 1.122) < 0.005   # Critical isobar (chi-only) at xi_0 = 0.20 nm (~1.12 J/(g K))
assert abs(tsf_table[0.15][4] - 2.661) < 0.010   # Critical isobar (chi-only) at xi_0 = 0.15 nm (~2.66 J/(g K) > 2.45 J/(g K))
assert abs(tsf_table[0.20][7] - 2.273) < 0.010   # Critical isobar (exact full thermo) at xi_0 = 0.20 nm
assert abs(tsf_table[0.15][7] - 5.389) < 0.015   # Critical isobar (exact full thermo) at xi_0 = 0.15 nm

# Also print sensitivity of critical-isobar ΔC̄_P^sing (both χ-only and exact full thermo) to field-mixing slope c_h
print("\n  Sensitivity of Critical-Isobar ΔC̄_P^sing(135→208 K) to field-mixing slope c_h (h = -c_h t, r = -t):")
for c_h in [0.5, 1.0, 1.5, 2.0, 2.5]:
    chi_ch = np.array([lm_free_energy_and_derivs(-tv, -c_h*tv)[3] for tv in ts_int])
    int_ch = Tc_you * np.trapezoid((c_h**2) * chi_ch, ts_int) / (Tc_you - T0_lda)
    v20 = (tsf_table[0.20][0] / lm_amp_cv) * int_ch
    v15 = (tsf_table[0.15][0] / lm_amp_cv) * int_ch
    H0_ch = lm_H_sing_full(t0_lda, c_h)
    H3_ch = lm_H_sing_full(t3_you, c_h)
    f20 = -(tsf_table[0.20][0] / lm_amp_cv) * Tc_you * H0_ch / (Tc_you - T0_lda)
    f15 = -(tsf_table[0.15][0] / lm_amp_cv) * Tc_you * H0_ch / (Tc_you - T0_lda)
    j15 = f15 - (tsf_table[0.15][0] / lm_amp_cv) * Tc_you * (H3_ch - H0_ch) / (204.587 - T0_lda)
    print(f"    c_h = {c_h:3.1f}: ξ_0=0.20 nm -> χ-only +{v20:5.3f}, full +{f20:5.3f} | ξ_0=0.15 nm -> χ-only +{v15:5.3f}, full +{f15:5.3f} (Pt3→Tc +{j15:5.3f})")

# =============================================================================
# MODULE 3: TWO-PART TNM SECANT-CEILING THEOREM & MULTI-PARAMETER TNM AUDIT
# =============================================================================
print("\n" + "=" * 84)
print("PART 3: TWO-PART TNM SECANT-CEILING THEOREM, RESCALED AUDIT & PARAMETER SWEEP")
print("=" * 84)

# Exact 7 experimental points of You et al. (Science 2026) as plotted in arXiv:2609.26442 Fig. 1
# Verified directly from PDF vector stream of 10runs_heatCapacity-trMSD-dipole.pdf (T [K], ±dT, C_bar_V [J/(g K)], ±dC)
YOU_EXP_2026 = np.array([
    [174.832, 15.66,  3.7283, 0.3339],
    [196.545,  9.61,  3.3687, 0.1646],
    [204.587,  5.96,  3.5820, 0.1044],
    [205.436,  6.84,  4.9610, 0.1651],
    [208.429,  2.86,  7.3920, 0.1014],
    [205.034,  4.74,  9.0975, 0.2101],
    [210.082,  2.57, 10.0371, 0.1227],
])
alpha_ir = 50.0 # cm^-1
d_eff_cm = 35.3e-4 / np.cos(np.deg2rad(20.0))
A_abs = 1.0 - np.exp(-alpha_ir * d_eff_cm)
rho_lda = 0.94 # g/cm^3
du_exp = YOU_EXP_2026[:,2] * (YOU_EXP_2026[:,0] - 135.0)
I0_exp = du_exp * (d_eff_cm * rho_lda / A_abs)

ratio_I0 = I0_exp[6] / I0_exp[2]
ratio_Cbar = YOU_EXP_2026[6, 2] / YOU_EXP_2026[2, 2]
dCbar_nom = YOU_EXP_2026[6, 2] - YOU_EXP_2026[2, 2]
Cv_diff_fd = (du_exp[6] - du_exp[2]) / (YOU_EXP_2026[6, 0] - YOU_EXP_2026[2, 0])

# Linear fluence rescaling normalizing Pt 3 (135 -> 204.59 K) to Ice Ih baseline (1.3609 J/(g K))
f_cal_lda = cbar_ih_205 / YOU_EXP_2026[2, 2]
Cbar_res = YOU_EXP_2026[:, 2] * f_cal_lda
du_res = du_exp * f_cal_lda
dCbar_res = Cbar_res[6] - Cbar_res[2]
Cv_diff_res = Cv_diff_fd * f_cal_lda
du_hess_210_100 = hess_results["HDL eq. (210 K, 100 MPa)"][0]
dh_hess_210_100 = hess_results["HDL eq. (210 K, 100 MPa)"][2]
du_hess_273 = hess_results["Normal liquid (273.15 K, 0.1 MPa)"][0]
T_eq_at_754 = 273.15 + (du_exp[6] - du_hess_273) / 4.184

print("  You et al. (2026) nominal vs energy-bound-rescaled (f_cal = {:.5f} ≈ 0.380):".format(f_cal_lda))
for i in range(7):
    print(f"    Pt {i+1}: T={YOU_EXP_2026[i,0]:7.3f} ± {YOU_EXP_2026[i,1]:5.2f} K | C̄_nom={YOU_EXP_2026[i,2]:6.3f} (Δu={du_exp[i]:5.1f} J/g) | C̄_res={Cbar_res[i]:5.3f} J/(g K) (Δu_res={du_res[i]:5.1f} J/g)")
print(f"  Pt 3 -> Pt 7 nominal jump:  +{dCbar_nom:.3f} J/(g K) [ENERGETICALLY IMPOSSIBLE: {du_exp[6]:.1f} J/g exceeds 210 K/100 MPa Δu_max={du_hess_210_100:.1f} J/g by {du_exp[6]/du_hess_210_100:.2f}x, Δh_max={dh_hess_210_100:.1f} J/g by {du_exp[6]/dh_hess_210_100:.2f}x, 273 K Δu_max={du_hess_273:.1f} J/g by {du_exp[6]/du_hess_273:.2f}x -> T_eq≈{T_eq_at_754:.1f} K]")
print(f"  Pt 3 -> Pt 7 rescaled jump: +{dCbar_res:.3f} J/(g K) (Pt 3 = {Cbar_res[2]:.3f} -> Pt 7 = {Cbar_res[6]:.3f} J/(g K), ratio = {ratio_Cbar:.3f}, I0 ratio = {ratio_I0:.3f})")
print(f"  Implied finite-difference C_V^diff(204.6->210.1 K): {Cv_diff_fd:.1f} J/(g K) nominal; {Cv_diff_res:.1f} J/(g K) rescaled")
print(f"  Rescaled Pt 7 energy {du_res[6]:.1f} J/g consumes {100.0*du_res[6]/du_hess_210_100:.1f}% of Ice-Ih->HDL(100 MPa) ceiling (margin {du_hess_210_100-du_res[6]:.1f} J/g = {(du_hess_210_100-du_res[6])*M_H2O:.2f} kJ/mol vs exp. Δu_LDA-Ih ≈ {du_lda_ih_exp:.1f} J/g = 1.46 kJ/mol)")
print(f"  KEY CHECK vs Quantum TNM ceiling (4.13 J/(g K)): Pt 7_res = {Cbar_res[6]:.3f} < 4.13 AND ratio = {ratio_Cbar:.3f} < 4.13/1.40 = {4.13/1.40:.3f} (< 4.13/1.361 = {4.13/Cbar_res[2]:.3f})")
print(f"  KEY CHECK vs Critical-Isobar (ξ_0=0.15 nm, c_h=1.5): ΔC̄_P^sing = +{tsf_table[0.15][4]:.3f} J/(g K) > rescaled rise +{dCbar_res:.3f} J/(g K)!")
assert du_exp[6] > du_hess_273 and Cbar_res[6] < 4.13 and ratio_Cbar < 4.13/1.40
assert tsf_table[0.15][4] > dCbar_res  # Reviewer Point 2 key verification!

# --- Exact VFT fit to arXiv:2609.26442 Fig. 3 inset (MB-pol isochore) ---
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

def solve_tnm_full(q_heat, q_cool=75.0, T_start=220.0, T_anneal=210.0, t_anneal_ns=20.0,
                   T_init=135.0, T_end=300.0, Cg=4.56, dC=2.72, x_nl=0.85, beta=0.77,
                   tau0=tau0_p, D=D_p, T0_vft=T0_p, dT_step=0.5):
    """Exact Boltzmann-superposition TNM solver (correct inner sum k=j..n) for full cool+anneal+heat."""
    T_hist = [T_start]; dt_hist = [0.0]
    if T_start > T_anneal + 1e-9:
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
    dT = np.diff(T_hist); N = len(T_hist)
    Tf = np.zeros(N); Tf[0] = T_hist[0]
    xi = np.zeros(N)
    for n in range(1, N):
        exp_arg = x_nl*D/max(T_hist[n]-T0_vft, 0.5) + (1.0-x_nl)*D/max(Tf[n-1]-T0_vft, 0.5)
        tau_k = tau0 * np.exp(min(exp_arg, 500.0))
        xi[n] = xi[n-1] + dt_hist[n] / tau_k
        dxi = xi[n] - xi[:n]
        Tf[n] = T_hist[0] + np.sum(dT[:n] * (1.0 - np.exp(-(dxi**beta))))
    Th = T_hist[i_heat:]; Tfh = Tf[i_heat:]
    Cv_step = Cg + dC * np.diff(Tfh) / np.diff(Th)
    U_num = np.concatenate([[0.0], np.cumsum(Cv_step * np.diff(Th))])
    U_ana = Cg*(Th - T_init) + dC*(Tfh - Tfh[0])
    Csec_ana = np.concatenate([[Cg], U_ana[1:] / (Th[1:] - T_init)])
    Cdiff = Cg + dC * np.gradient(Tfh, Th)
    return Th, Tfh, Cdiff, Csec_ana, np.max(np.abs(U_num - U_ana))

# Verify Theorem 1A (universal zero-overshoot ceiling <= C_V^liq) across 48 parameter combinations
max_id_err = 0.0
max_sec_excess = -1e9
for x_nl in [0.3, 0.6, 0.85, 1.0]:
    for beta in [0.4, 0.77, 1.0]:
        for q_h in [0.5, 4.16, 13.0, 50.0]:
            Th, Tfh, Cdiff, Csec, id_err = solve_tnm_full(q_h, x_nl=x_nl, beta=beta, dT_step=1.0)
            max_id_err = max(max_id_err, id_err)
            max_sec_excess = max(max_sec_excess, np.max(Csec) - (4.56 + 2.72))

# Verify Theorem 1B (Abel-convexity ceiling Tf_n <= T_n when T_0 <= T_n, AND exact remainder bound when T_0 > T_n)
rng = np.random.default_rng(2026)
max_abel_viol = -1e9
for _ in range(2000):
    m = rng.integers(1, 15); nh = rng.integers(1, 15)
    Tend = rng.uniform(160.0, 300.0)
    T0 = rng.uniform(136.0, Tend)
    Tinit = 135.0
    Tc = np.sort(rng.uniform(Tinit, T0, m-1))[::-1]
    Th_r = np.sort(rng.uniform(Tinit, Tend, nh-1))
    T_all = np.concatenate([[T0], Tc, [Tinit], Th_r, [Tend]])
    dT_r = np.diff(T_all)
    dxi_r = 10.0**rng.uniform(-4, 1, len(dT_r))
    xi_r = np.concatenate([[0.0], np.cumsum(dxi_r)])
    beta_r = rng.uniform(0.3, 1.0)
    w_n = 1.0 - np.exp(-((xi_r[-1] - xi_r[:-1])**beta_r))
    Tf_n = T0 + np.sum(dT_r * w_n)
    max_abel_viol = max(max_abel_viol, Tf_n - Tend)

max_abel_rem_viol = -1e9
for _ in range(2000):
    m = rng.integers(2, 15); nh = rng.integers(1, 15)
    Tend = rng.uniform(160.0, 260.0)
    T0 = rng.uniform(Tend + 1.0, 340.0)
    Tinit = 135.0
    Tc = np.sort(rng.uniform(Tinit, T0, m-1))[::-1]
    Th_r = np.sort(rng.uniform(Tinit, Tend, nh-1))
    T_all = np.concatenate([[T0], Tc, [Tinit], Th_r, [Tend]])
    dT_r = np.diff(T_all)
    dxi_r = 10.0**rng.uniform(-4, 1, len(dT_r))
    xi_r = np.concatenate([[0.0], np.cumsum(dxi_r)])
    beta_r = rng.uniform(0.3, 1.0)
    w_n = 1.0 - np.exp(-((xi_r[-1] - xi_r[:-1])**beta_r))
    Tf_n = T0 + np.sum(dT_r * w_n)
    p_idx = int(np.max(np.where(T_all[:m] > Tend)[0]))
    rem_bound = (T0 - Tend) * np.exp(-((xi_r[-1] - xi_r[p_idx])**beta_r))
    max_abel_rem_viol = max(max_abel_rem_viol, Tf_n - (Tend + rem_bound))

print(f"\n[PASS] Exact Two-Part TNM Secant-Ceiling Theorem verified:")
print(f"    Theorem 1A (Universal):      max |U_num - U_ana| = {max_id_err:.2e} J/g; max (C̄_V^TNM - C_V^liq) = {max_sec_excess:.4f} <= 0 across 48 runs")
print(f"    Theorem 1B (Abel T0<=T):     max (Tf(T) - T) = {max_abel_viol:.4e} <= 0 across 2000 random monotonic cool+heat histories")
print(f"    Theorem 1B (Abel T0>T rem):  max [Tf(T) - (T + (T0-T)exp(-(ξ_n-ξ_p)^β))] = {max_abel_rem_viol:.4e} <= 0 across 2000 random histories")
assert max_id_err < 1e-11 and max_sec_excess <= 1e-12 and max_abel_viol <= 1e-12 and max_abel_rem_viol <= 1e-12

# Audit Pabst & Hassanali's specific MD & TNM protocol (arXiv:2609.26442, Tf0 ≈ 210 K) on a COMMON SECANT & RESCALED FOOTING
print("\n  Audit of Pabst & Hassanali's specific hyperquenched protocol (arXiv:2609.26442, Tf0 ≈ 210 K):")
pabst_t_peaks = {}
for label, Cg_v, dC_v in [("Classical DNN@MB-pol baseline", 4.56, 2.72),
                          ("Quantum-recalibrated baseline", 1.40, 2.73)]:
    Th4, Tfh4, Cd4, Cs4, _ = solve_tnm_full(4.16, Cg=Cg_v, dC=dC_v, t_anneal_ns=25.0)
    Th13, Tfh13, Cd13, Cs13, _ = solve_tnm_full(13.0, Cg=Cg_v, dC=dC_v, t_anneal_ns=25.0)
    ip4, ip13 = np.argmax(Cd4), np.argmax(Cd13)
    pabst_t_peaks[label] = (Cs4[ip4] - Cg_v, Cs4[-1] - Cg_v, Tfh4[0])
    print(f"    [{label}, Cg={Cg_v:.2f}, Cliq={Cg_v+dC_v:.2f}, Tf0={Tfh4[0]:.2f} K]:")
    print(f"      q= 4.16 K/ns: diff peak={Cd4[ip4]:.2f} at {Th4[ip4]:.1f} K | secant at peak={Cs4[ip4]:.2f} (rise +{Cs4[ip4]-Cg_v:.3f}), at 300 K={Cs4[-1]:.2f} (rise +{Cs4[-1]-Cg_v:.2f})")
    print(f"      q=13.00 K/ns: diff peak={Cd13[ip13]:.2f} at {Th13[ip13]:.1f} K | secant at peak={Cs13[ip13]:.2f} (rise +{Cs13[ip13]-Cg_v:.3f}), at 300 K={Cs13[-1]:.2f} (rise +{Cs13[-1]-Cg_v:.2f})")

# Exact MD 4 K/ns curve from arXiv:2609.26442 Fig. 1 (15 anchor nodes from PDF vector stream)
MD4_ANCHORS = np.array([
    [135.0, 4.544], [175.0, 4.544], [190.0, 4.550], [200.0, 4.598], [210.0, 4.809],
    [220.0, 5.557], [225.0, 6.800], [230.56, 8.813], [235.0, 8.250], [240.0, 7.875],
    [250.0, 7.577], [260.0, 7.420], [270.0, 7.349], [285.0, 7.300], [300.0, 7.276],
])
U_md4 = np.concatenate([[0.0], np.cumsum(0.5*(MD4_ANCHORS[1:,1]+MD4_ANCHORS[:-1,1])*np.diff(MD4_ANCHORS[:,0]))])
Csec_md4 = U_md4[1:] / (MD4_ANCHORS[1:,0] - 135.0)
csec_md4_peak = np.interp(230.56, MD4_ANCHORS[1:,0], Csec_md4)
rise_md4_peak = csec_md4_peak - 4.544
rise_tnm_q_peak = pabst_t_peaks["Quantum-recalibrated baseline"][0]
ratio_res_vs_md4 = dCbar_res / rise_md4_peak
ratio_res_vs_tnm_q = dCbar_res / rise_tnm_q_peak
print(f"    Secant-integrated MD 4 K/ns curve: peak 8.813 at 230.6 K -> secant {csec_md4_peak:.3f} (rise +{rise_md4_peak:.3f} J/(g K)), at 300 K = {Csec_md4[-1]:.3f} (rise +{Csec_md4[-1]-4.544:.3f})")
print(f"    Honest comparison against RESCALED You et al. jump (+{dCbar_res:.3f} J/(g K)):")
print(f"      Rescaled jump / MD 4 K/ns peak secant rise = {ratio_res_vs_md4:.2f}x;  Rescaled jump / Quantum-TNM peak rise = {ratio_res_vs_tnm_q:.2f}x")
assert 6.0 < ratio_res_vs_md4 < 7.0 and 5.5 < ratio_res_vs_tnm_q < 6.5

# Analytical Fictive-Temperature Ceiling Table across Calibrations & Tf0 (Theorem 1B)
print("\n  Analytical Fictive-Temperature Ceiling C̄_V^TNM(135→210.08 K) <= Cg + (Cliq-Cg)*(210.08-Tf0)/75.08:")
T7 = YOU_EXP_2026[6, 0]
for cal_name, Cg_c, Cliq_c in [
    ("Quantum liquid (Cg=1.361, Cliq=4.13)",          cbar_ih_205, 4.13),
    ("Quantum liquid (Cg=1.400, Cliq=4.13)",          1.400,       4.13),
    ("IAPWS G12-15 HDL c_V (210K,100MPa: 3.37)",      cbar_ih_205, 3.375),
    ("IAPWS First-Law HDL eff. (210K,100MPa: 4.24)",  cbar_ih_205, 4.243),
]:
    if Cliq_c >= Cbar_res[6]:
        Tf0_max_mag = T7 - (T7 - 135.0) * (Cbar_res[6] - Cg_c) / (Cliq_c - Cg_c)
        C7_rat_target = Cg_c * ratio_Cbar
        Tf0_max_rat = T7 - (T7 - 135.0) * (C7_rat_target - Cg_c) / (Cliq_c - Cg_c)
        c_pabst_t0 = Cg_c + (Cliq_c - Cg_c) * (T7 - T0_p) / (T7 - 135.0)
        print(f"    {cal_name:46s}: mag {Cbar_res[6]:.3f} iff Tf0<={Tf0_max_mag:5.1f} K | ratio {ratio_Cbar:.3f} iff Tf0<={Tf0_max_rat:5.1f} K | at Pabst T0=166.4 K: cap={c_pabst_t0:.3f}")
    else:
        print(f"    {cal_name:46s}: CANNOT reach {Cbar_res[6]:.3f} for ANY Tf0 (universal ceiling {Cliq_c:.3f} < {Cbar_res[6]:.3f})")

# --- Multi-parameter TNM sweep on rescaled data: explicit admissible witness trajectories + feasibility boundary ---
def tnm_equilibrated_heat(Tf0, q_heat_Kns, tau0, D, T0_vft, x_nl, beta,
                          Cg=cbar_ih_205, Cliq=4.13, T_init=135.0, T_end=225.0, dT=0.1):
    """Exact Boltzmann-superposition TNM heating from a glass equilibrated at Tf0 and quenched to T_init."""
    dC = Cliq - Cg
    Th = np.arange(T_init, T_end + 1e-9, dT)
    N = len(Th); dt = (dT / q_heat_Kns) * 1e-9
    Tf = np.zeros(N); Tf[0] = Tf0
    xi = np.zeros(N)
    dT_cool = T_init - Tf0
    for n in range(1, N):
        arg = x_nl * D / max(Th[n] - T0_vft, 0.5) + (1.0 - x_nl) * D / max(Tf[n-1] - T0_vft, 0.5)
        tau_n = tau0 * np.exp(min(arg, 500.0))
        xi[n] = xi[n-1] + dt / tau_n
        dxi_h = xi[n] - xi[:n]
        Tf[n] = Tf0 + dT_cool * (1.0 - np.exp(-(xi[n]**beta))) + dT * np.sum(1.0 - np.exp(-(dxi_h**beta)))
    U = Cg * (Th - T_init) + dC * (Tf - Tf[0])
    Csec = np.concatenate([[Cg], U[1:] / (Th[1:] - T_init)])
    Cdiff = Cg + dC * np.gradient(Tf, Th)
    return Th, Tf, Cdiff, Csec

print("\n  Multi-Parameter VFT-TNM Feasibility Map on Rescaled You et al. Data (Cg=1.361, Cliq=4.13, τ0=1e-14 s, q=4.16 K/ns):")
print("    [Key invariant: TNM reduced time dξ = dT / (q τ) depends on kinetics solely via De_eq(210 K) = q * τ_eq(210 K)]")
witnesses = [
    ("Admissible fast-HDL witness (τ_eq=20 ps)",    138.0, 4.16, 1e-14,  600.47, 131.0, 0.88, 0.85),
    ("Admissible moderate witness (τ_eq=100 ps)",   136.0, 4.16, 1e-14,  801.30, 123.0, 0.88, 0.85),
    ("Mussa-100MPa kinetics (τ_eq=610 ps)",         135.5, 4.16, 1e-14, 1147.00, 105.9, 0.90, 0.85),
    ("Pabst-VFT best low-Tf0 (T0=166.4, Tf0=170)",  170.0, 4.16, tau0_p,    D_p,  T0_p, 0.85, 0.77),
]
witness_out = {}
for wname, Tf0, q_h, t0_s, D_v, T0_v, x_v, b_v in witnesses:
    Th, Tf, Cd, Cs = tnm_equilibrated_heat(Tf0, q_h, t0_s, D_v, T0_v, x_v, b_v, dT=0.1)
    tau_eq_210 = t0_s * np.exp(D_v / (210.0 - T0_v))
    De_210 = q_h * tau_eq_210 * 1e9  # K
    Tg_100 = T0_v + D_v / np.log(100.0 / t0_s)
    c_1986 = np.interp(198.63, Th, Cs)
    c_2046 = np.interp(204.587, Th, Cs)
    c_2101 = np.interp(210.082, Th, Cs)
    c_2127 = np.interp(212.65, Th, Cs)
    witness_out[wname] = (c_2046, c_2101, c_2101 - c_2046, c_2127 - c_1986, De_210, c_1986, c_2127)
    print(f"    {wname}:")
    print(f"      Tf0={Tf0:.1f}K, T0={T0_v:.1f}K, D={D_v:.1f}K (Tg={Tg_100:.1f}K), x={x_v:.2f}, β={b_v:.2f}, q={q_h:.2f} K/ns | q·τ_eq(210K)={De_210:.3f} K")
    print(f"      Nominal 5.5 K (204.6→210.1 K): {c_2046:.3f} → {c_2101:.3f} (Δ=+{c_2101-c_2046:.3f}, ratio {c_2101/c_2046:.3f}) | 1σ 14 K (198.6→212.7 K): {c_1986:.3f} → {c_2127:.3f} (Δ=+{c_2127-c_1986:.3f}, ratio {c_2127/c_1986:.3f})")

# Verify numerical step convergence (dT=0.1 vs dT=0.05) on the primary admissible witness:
Th_f2, _, _, Cs_f2 = tnm_equilibrated_heat(138.0, 4.16, 1e-14, 600.47, 131.0, 0.88, 0.85, dT=0.05)
w_fast = witness_out["Admissible fast-HDL witness (τ_eq=20 ps)"]
conv_err = max(abs(np.interp(204.587, Th_f2, Cs_f2) - w_fast[0]), abs(np.interp(210.082, Th_f2, Cs_f2) - w_fast[1]))
print(f"  [PASS] Primary admissible witness grid convergence (dT=0.10 vs 0.05 K): max diff = {conv_err:.4f} J/(g K)")
assert conv_err < 5e-3
# Assert that admissible deeply-annealed VFT-TNM DOES reproduce/exceed rescaled Pt 7 (3.813), jump (+2.452), and ratio (2.802)!
assert w_fast[1] > Cbar_res[6] and w_fast[2] > dCbar_res and (w_fast[1]/w_fast[0]) > ratio_Cbar
# Assert that Pabst VFT kinetics (T0=166.4 K) CANNOT reach rescaled Pt 7 even at low Tf0=170 K!
w_pabst = witness_out["Pabst-VFT best low-Tf0 (T0=166.4, Tf0=170)"]
assert w_pabst[1] < 2.97 and w_pabst[2] < 1.61

# Deterministic grid sweep over Pabst VFT kinetics (T0=166.4 K) confirming ZERO runs reach rescaled Pt 7 (3.813)
max_pabst_vft_c7 = 0.0
for Tf0_g in [170.0, 180.0, 195.0, 210.0]:
    for x_g in [0.3, 0.6, 0.85, 1.0]:
        for b_g in [0.5, 0.77, 1.0]:
            for q_g in [0.5, 4.16, 13.0]:
                Th_g, _, _, Cs_g = tnm_equilibrated_heat(Tf0_g, q_g, tau0_p, D_p, T0_p, x_g, b_g, dT=1.0)
                max_pabst_vft_c7 = max(max_pabst_vft_c7, float(np.interp(210.082, Th_g, Cs_g)))
print(f"  [PASS] Full 144-run sweep over Pabst-Hassanali VFT kinetics (T0=166.4 K, Tf0 in [170,210] K, q in [0.5,13] K/ns):")
print(f"         Max achievable C̄_V^TNM(210.1 K) = {max_pabst_vft_c7:.3f} J/(g K) << rescaled Pt 7 ({Cbar_res[6]:.3f} J/(g K))")
assert max_pabst_vft_c7 < 2.97

# =============================================================================
# MODULE 4: DYNAMICAL ACCESSIBILITY WINDOW & CRITICAL EXCLUSION ZONE
# =============================================================================
print("\n" + "=" * 84)
print("PART 4: DYNAMICAL ACCESSIBILITY, MODEL H/A SLOWING DOWN & METASTABILITY CEILING")
print("=" * 84)

# Mussa-Berthelard-Caupin-Issenmann (2023, arXiv:2307.14479 Table III) — all 13 experimental high-P viscosity VFT fits
MUSSA_P = np.array([0.1, 20.0, 30.0, 50.0, 80.0, 90.0, 100.0, 125.0, 150.0, 160.0, 200.0, 250.0, 297.5])
MUSSA_ETA0 = np.array([43.3, 26.27, 28.20, 28.77, 30.87, 31.69, 32.4, 32.8, 33.93, 33.7, 38.0, 42.8, 46.6]) * 1e-6 # Pa*s
MUSSA_B = np.array([394.0, 553.0, 531.0, 538.0, 533.0, 529.0, 518.0, 533.0, 520.0, 544.0, 514.0, 487.0, 472.0])
MUSSA_T0 = np.array([167.6, 141.4, 144.6, 141.7, 139.8, 139.8, 141.9, 137.5, 140.2, 133.4, 137.3, 141.3, 143.2])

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

def Tm_Ih(P_MPa):
    return 273.15 - 0.0743 * P_MPa - 1.45e-4 * (P_MPa**2)

def TH_exp(P_MPa):
    if P_MPa <= 0.1:
        return 235.15
    f = lambda T: 0.1*(1.0 + 2282.7*(1.0 - (T/235.15)**6.243) + 157.24*(1.0 - (T/235.15)**79.81)) - P_MPa
    return brentq(f, 170.0, 236.0)

def cnt_J_calibrated(T, P_MPa):
    """CNT nucleation rate J_hom(T, P) [m^-3 s^-1] calibrated to exact experimental T_H(P) at J_HNL = 10^15 m^-3 s^-1."""
    Tm = Tm_Ih(P_MPa)
    dT = Tm - T
    if dT <= 0.1:
        return 0.0
    lnA = lambda dt: 91.656 - 0.11729*dt - 0.00081401*(dt**2)
    rho_n = lambda dt: ((0.906 + 0.14e-3*dt) * 1e3 / M_H2O) * NA
    dmu_J = lambda dt: max(0.0012522 + 0.0044213*dt - 1.6401e-5*dt**2 - 1.259e-7*dt**3, 1e-6) * 4184.0 / NA
    s_int = 0.27 + 0.03 * (P_MPa / 200.0)
    TH = TH_exp(P_MPa)
    dTH = Tm - TH
    barrier_H = lnA(dTH) - np.log(1e15)
    gamma_H_mJ = ((3.0*barrier_H*(rho_n(dTH)**2)*(dmu_J(dTH)**2)*KB*TH)/(16.0*np.pi))**(1.0/3.0) * 1e3
    gamma0 = gamma_H_mJ + s_int * dTH
    gamma = max(gamma0 - s_int * dT, 5.0) * 1e-3
    dGc_kBT = (16.0*np.pi*(gamma**3)) / (3.0*(rho_n(dT)**2)*(dmu_J(dT)**2)*KB*T)
    return np.exp(max(min(lnA(dT) - dGc_kBT, 300.0), -700.0))

for P_chk in [0.1, 50.0, 100.0, 150.0, 200.0]:
    assert abs(np.log10(cnt_J_calibrated(TH_exp(P_chk), P_chk)) - 15.0) < 1e-8

X_ETA = 0.065
Z_H = 3.0 + X_ETA
Z_A = 2.024
R_D = 1.05
XI_0 = 0.20e-9
LAM_FS = 5.0
T_PROBE_YOU = 12.6e-9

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
    xi_you_H = (R_D * KB * Tc * T_PROBE_YOU * (XI_0**X_ETA) / (6.0*np.pi*eta_c))**(1.0 / Z_H)
    tau_D_c = 9.3e-9 * eta_c
    xi_you_A = XI_0 * (T_PROBE_YOU / tau_D_c)**(1.0 / Z_A)
    # Self-diffusion: slip Stokes-Einstein (2*R_h = 0.32 nm, Mussa et al. 2023) with 2x supercooled SE enhancement
    D_s = 2.0 * KB * Tc / (4.0 * np.pi * eta_c * 0.16e-9)
    a_mol = 0.30e-9
    dT_c = Tm_Ih(Pc) - Tc
    dmu_c = (0.0012522 + 0.0044213*dT_c - 1.6401e-5*dT_c**2 - 1.259e-7*dT_c**3) * 4184.0 / NA
    v_g = (D_s / a_mol) * (1.0 - np.exp(-dmu_c / (KB * Tc)))
    tau_kjma = (3.0 * (-np.log(1.0 - 0.05)) / (np.pi * J_cnt * (v_g**3)))**(0.25)
    xi_bulk = (R_D * KB * Tc * tau_kjma * (XI_0**X_ETA) / (6.0*np.pi*eta_c))**(1.0 / Z_H)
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

s_you = cand_summary["You et al. (2026)"]
eta_y, J_y, Tc_y = s_you['eta_c'], s_you['J_cnt'], 208.0
xi_fund_KM = (R_D * KB * Tc_y * (XI_0**X_ETA) / (6.0*np.pi*(LAM_FS**3)*eta_y*1e21))**(1.0 / (6.0 + X_ETA))
xi_fund_10eta = (R_D * KB * Tc_y * (XI_0**X_ETA) / (6.0*np.pi*(LAM_FS**3)*(10.0*eta_y)*J_y))**(1.0 / (6.0 + X_ETA))
xi_12ns_10eta = (R_D * KB * Tc_y * T_PROBE_YOU * (XI_0**X_ETA) / (6.0*np.pi*(10.0*eta_y)))**(1.0 / Z_H)
tau_1nm_H = (6.0*np.pi*eta_y*(1e-9**3)/(R_D*KB*Tc_y)) * (1e-9/XI_0)**X_ETA
dP_lap_MPa = 2.0 * 0.080 / s_you['R_opt'] * 1e-6

print(f"\n  Sensitivity & Physical Checks at You et al. (208 K, 100.2 MPa):")
print(f"    Model H relaxation time for ξ = 1.0 nm: τ_ξ^(H)(1 nm) = {tau_1nm_H*1e9:.1f} ns (>> 12.6 ns probe)")
print(f"    Model H max ξ in 12.6 ns: {s_you['xi_you_H']*1e9:.2f} nm (10x higher η: {xi_12ns_10eta*1e9:.2f} nm); Model A (τ_D={s_you['tau_D_c']*1e9:.2f} ns): {s_you['xi_you_A']*1e9:.2f} nm")
print(f"    Fundamental ceiling ξ_fund: {s_you['xi_fund']*1e9:.2f} nm (CNT J={J_y:.2e}), {xi_fund_KM*1e9:.2f} nm (Koop-Murray cap J=1e21), {xi_fund_10eta*1e9:.2f} nm (10x higher η)")
print(f"    Optimal droplet radius R_opt = {s_you['R_opt']*1e9:.1f} nm -> Laplace ΔP = {dP_lap_MPa:.2f} MPa (<< Pc=100.2 MPa), t_opt/τ_D = {s_you['t_opt']/s_you['tau_D_c']:.2e}")
tau_kjma_slip = s_you['tau_kjma'] * (2.0**0.75)
xi_bulk_slip = s_you['xi_bulk'] * (2.0**(0.75 / Z_H))
print(f"    Pure slip-SE check (no 2x SE enhancement) at You et al.: τ_KJMA = {tau_kjma_slip*1e6:.2f} us, ξ_bulk = {xi_bulk_slip*1e9:.2f} nm (ξ_fund strictly unchanged)")

assert s_you['xi_you_H'] < 0.35e-9 and s_you['xi_you_A'] < 1.0e-9
assert s_you['xi_fund'] > 10e-9 and xi_fund_10eta > 9e-9
assert dP_lap_MPa < 5.0 and s_you['t_opt'] / s_you['tau_D_c'] > 1e5

print("\n" + "=" * 84)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f} s.")
