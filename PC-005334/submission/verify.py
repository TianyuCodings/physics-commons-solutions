#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-005334 (PC-5334):
"Order of the zero-density continuum QCD chiral transition at physical strange-quark mass"

Reproduces all analytical identities, universal 3D Z(2)/O(2)/O(4) scaling quantities,
joint multi-observable & infinite-volume order-parameter bounds on a putative first-order
critical mass H_c = m_{l,c}/m_s (and m_{pi,c}), finite-volume rounding diagnostics, and
symmetry-consistent staggered O(a^2) + RG-running continuum-extrapolation audits.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""

import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq, least_squares, minimize_scalar

T_START = time.perf_counter()

# ==============================================================================
# 1. EXACT WIDOM-GRIFFITHS (WG) SCALING FUNCTIONS & FINITE-SIZE SCALING (FSS)
#    Source: Karsch, Neumann, Sarkar, Phys. Rev. D 108, 014505 (2023), arXiv:2304.01710
#    Tables I, II, III, IV, V (Z2_params, O2_params).
# ==============================================================================

WG_PARAMS = {
    'Z2': dict(beta=0.3258, delta=4.805, h3=-0.6274, h5=0.05360, is_ON=False),
    'O2': dict(beta=0.34864, delta=4.7798, h3=0.162, h5=-0.0226, theta0=1.610, is_ON=True),
    'O4': dict(beta=0.380, delta=4.824, h3=0.306, h5=-0.00338, theta0=1.359, is_ON=True),
}
# Exact positive root theta0 of h(theta) = theta + h3*theta^3 + h5*theta^5 = 0 for Z(2)
WG_PARAMS['Z2']['theta0'] = brentq(
    lambda th: th + WG_PARAMS['Z2']['h3']*th**3 + WG_PARAMS['Z2']['h5']*th**5, 1.0, 2.0
)

def _h_poly(th, p):
    poly = th + p['h3']*th**3 + p['h5']*th**5
    return poly * (1.0 - (th/p['theta0'])**2)**2 if p['is_ON'] else poly

def _h_poly_d1(th, p):
    poly = th + p['h3']*th**3 + p['h5']*th**5
    dpoly = 1.0 + 3.0*p['h3']*th**2 + 5.0*p['h5']*th**4
    if p['is_ON']:
        fac = 1.0 - (th/p['theta0'])**2
        return dpoly*fac**2 + poly*2.0*fac*(-2.0*th/p['theta0']**2)
    return dpoly

def _h_poly_d2(th, p):
    # Analytic 2nd derivative for exact f_chi'(z) without finite-diff noise
    poly = th + p['h3']*th**3 + p['h5']*th**5
    dpoly = 1.0 + 3.0*p['h3']*th**2 + 5.0*p['h5']*th**4
    d2poly = 6.0*p['h3']*th + 20.0*p['h5']*th**3
    if not p['is_ON']:
        return d2poly
    inv = 1.0 / (p['theta0']**2)
    fac = 1.0 - th*th*inv
    g = fac**2
    dg = -4.0*th*inv*fac
    d2g = -4.0*inv*fac + 8.0*th*th*inv*inv
    return d2poly*g + 2.0*dpoly*dg + poly*d2g

def build_wg_model(name):
    """Build exact vectorized evaluator (and high-accuracy spline) for WG scaling functions."""
    p = WG_PARAMS[name]
    beta, delta, th0 = p['beta'], p['delta'], p['theta0']
    Delta = beta * delta
    gamma = beta * (delta - 1.0)
    h1 = _h_poly(1.0, p)
    m0 = (th0**2 - 1.0)**beta / th0
    h0 = m0**delta / h1
    c_z = th0**(1.0/beta) / (th0**2 - 1.0)

    def eval_theta(th):
        h = _h_poly(th, p)
        hp = _h_poly_d1(th, p)
        hpp = _h_poly_d2(th, p)
        hr = h / h1
        fG = th * hr**(-1.0/delta)
        z = c_z * (1.0 - th**2) * hr**(-1.0/Delta)
        u = hp / h
        du = (hpp*h - hp*hp) / (h*h)
        A_num = 1.0 - (th/delta)*u
        B_den = -2.0*th - ((1.0 - th**2)/Delta)*u
        dfG_dth = hr**(-1.0/delta) * A_num
        dz_dth = c_z * hr**(-1.0/Delta) * B_den
        fGp = dfG_dth / dz_dth
        fchi = (1.0/delta) * (fG - (z/beta)*fGp)
        # Exact dfGp/dth = (1/c_z)*d/dth[ hr^(1/Delta - 1/delta) * A_num / B_den ]
        q = 1.0/Delta - 1.0/delta
        dA = -(1.0/delta)*(u + th*du)
        dB = -2.0 + (2.0*th/Delta)*u - ((1.0 - th**2)/Delta)*du
        dfGp_dth = (1.0/c_z) * hr**q * (q*u*(A_num/B_den) + (dA*B_den - A_num*dB)/(B_den**2))
        fGpp = dfGp_dth / dz_dth
        fchip = (1.0/delta) * ((1.0 - 1.0/beta)*fGp - (z/beta)*fGpp)
        return z, fG, fGp, fchi, fchip

    # Dense grid in theta covering z in [-30, +400] with machine-precision spline
    # Note: z decreases strictly monotonically as theta goes from 0+ to theta0-
    th_grid = np.concatenate([
        np.geomspace(1e-4, 0.2, 400, endpoint=False),
        np.linspace(0.2, 1.0, 400, endpoint=False),
        np.linspace(1.0, th0 - 0.1, 400, endpoint=False),
        th0 - np.geomspace(0.1, 1e-4, 400),
    ])
    z_g, fG_g, fGp_g, fchi_g, fchip_g = eval_theta(th_grid)
    # Reverse so z is strictly increasing
    z_g = z_g[::-1]
    sp_fG = CubicSpline(z_g, fG_g[::-1])
    sp_fGp = CubicSpline(z_g, fGp_g[::-1])
    sp_fchi = CubicSpline(z_g, fchi_g[::-1])
    sp_fchip = CubicSpline(z_g, fchip_g[::-1])
    zmin, zmax = z_g[0], z_g[-1]

    # Asymptotic high-z (theta -> 0): z ~ c_z * (theta/h1)^(-1/Delta), fG ~ h1^(1/delta)*theta^(1-1/delta)
    # Exact leading amplitude: fG(z) ~ C_inf * z^(-gamma), where C_inf = (m0/h0) * (c_z^gamma / ...)?
    # Check directly: theta = (z / (c_z * h1^(1/Delta)))^(-Delta) =>
    # fG = h1^(1/delta) * theta^(1 - 1/delta) = h1^(1/delta) * (c_z * h1^(1/Delta))^(Delta - beta) * z^(-gamma)
    # Since Delta - beta = gamma and 1/delta + gamma/Delta = 1/delta + (delta-1)/delta = 1:
    C_inf = h1 * (c_z**gamma)
    # Check: C_inf == m0 / h0!
    assert abs(C_inf - m0/h0) < 1e-12, f"Asymptotic amplitude mismatch: {C_inf} vs {m0/h0}"

    def eval_z(z_val):
        zv = np.asarray(z_val, dtype=float)
        scalar = zv.ndim == 0
        zv = np.atleast_1d(zv)
        fG = np.empty_like(zv); fGp = np.empty_like(zv)
        fchi = np.empty_like(zv); fchip = np.empty_like(zv)
        in_rng = (zv >= zmin) & (zv <= zmax)
        hi = zv > zmax
        lo = zv < zmin
        if np.any(in_rng):
            zi = zv[in_rng]
            fG[in_rng] = sp_fG(zi)
            fGp[in_rng] = sp_fGp(zi)
            fchi[in_rng] = sp_fchi(zi)
            fchip[in_rng] = sp_fchip(zi)
        if np.any(hi):
            zh = zv[hi]
            fG[hi] = C_inf * zh**(-gamma)
            fGp[hi] = -gamma * C_inf * zh**(-gamma - 1.0)
            fchi[hi] = C_inf * zh**(-gamma)
            fchip[hi] = -gamma * C_inf * zh**(-gamma - 1.0)
        if np.any(lo):
            zl = zv[lo]
            fG[lo] = (-zl)**beta
            fGp[lo] = -beta * (-zl)**(beta - 1.0)
            fchi[lo] = (1.0/delta) * (1.0 - 1.0) * (-zl)**beta  # leading vanishes; subleading negligible here
            fchip[lo] = 0.0
        if scalar:
            return float(fG[0]), float(fGp[0]), float(fchi[0]), float(fchip[0])
        return fG, fGp, fchi, fchip

    return dict(p=p, beta=beta, delta=delta, Delta=Delta, gamma=gamma,
                th0=th0, m0=m0, h0=h0, h1=h1, c_z=c_z, C_inf=C_inf,
                eval_theta=eval_theta, eval_z=eval_z)

M_Z2 = build_wg_model('Z2')
M_O2 = build_wg_model('O2')
M_O4 = build_wg_model('O4')

# Exact FSS polynomial coefficients from arXiv:2304.01710 Tables IV (Z2_params) & V (O2_params)
A_Z2 = np.array([
    [0.0,       -0.948309,  0.717317, -0.162262,  0.077211],
    [-1.626176,  5.613893, -3.665684,  0.705625, -0.389709],
    [ 7.182912, -9.594472,  4.926683, -1.015233,  0.782710],
    [-7.151294,  0.244453,  0.803864,  0.708351, -0.624599],
    [-6.583527,  7.559574, -3.189855,  0.340024, -0.444347],
    [ 7.641469,  2.794132, -1.881236, -1.199165,  0.834052],
    [ 7.510637, -4.712291,  1.481824, -0.473266,  0.548429],
    [-9.932439, -4.460071,  2.132431,  2.098657, -1.309965],
    [ 2.658208,  3.544670, -1.293838, -1.003939,  0.524142],
])
A_O2 = np.array([
    [0.0,       -0.740936,  0.198298,  0.020480, -0.219484,  0.096802],
    [-0.735344,  4.506235, -0.871942, -0.015341,  1.377204, -0.676093],
    [ 4.031332, -9.950240,  0.340937, -0.456753, -3.161604,  1.800423],
    [-9.769988,  9.634183,  2.604256,  1.621876,  3.397707, -2.365422],
    [ 8.841449, -3.490053, -3.497933, -1.908686, -1.770614,  1.560082],
    [-2.670471,  0.113312,  1.259727,  0.735997,  0.371330, -0.414748],
])

def fss_eval(z, zL, model, A):
    fG0, _, fchi0, _ = model['eval_z'](z)
    beta, delta, Delta = model['beta'], model['delta'], model['Delta']
    nu = beta * (1.0 + delta) / 3.0
    dfG = 0.0
    dfchi = 0.0
    for im in range(A.shape[0]):
        m = im + 3
        for n in range(A.shape[1]):
            term = A[im, n] * (z**n) * (zL**m)
            dfG += term
            dfchi += (1.0/delta - (n + m*nu)/Delta) * term
    return fG0 + dfG, fchi0 + dfchi

# ==============================================================================
# SECTION 1: VERIFY UNIVERSAL SCALING CONSTANTS & EXACT SIGN-REVERSAL THEOREMS
# ==============================================================================
print("=" * 78)
print("SECTION 1: UNIVERSAL SCALING CONSTANTS & IMPROVED ORDER PARAMETER M = M_l - H*chi_l")
print("=" * 78)

for name, mod, zp_ref, zt_ref in [
    ('Z2', M_Z2, 1.9770, 0.8961),
    ('O2', M_O2, 1.6675, 0.7991),
    ('O4', M_O4, 1.347,  0.732),
]:
    zp = minimize_scalar(lambda z: -mod['eval_z'](z)[2], bounds=(0.5, 3.0), method='bounded').x
    zt = minimize_scalar(lambda z: mod['eval_z'](z)[1], bounds=(0.1, 2.0), method='bounded').x
    ztM = minimize_scalar(lambda z: -(mod['eval_z'](z)[3] - mod['eval_z'](z)[1]), bounds=(-0.5, 2.0), method='bounded').x
    # Verify f_{G chi}(z) = f_G(z) - f_chi(z) > 0 strictly on [-5, 50]
    zs_test = np.linspace(-5.0, 50.0, 2000)
    fG_t, fGp_t, fchi_t, fchip_t = mod['eval_z'](zs_test)
    assert np.all(fG_t - fchi_t > 0.0), f"fG - fchi failed positivity for {name}"
    assert np.all(fchip_t - fGp_t > 0.0), f"-fG' + fchi' failed positivity for {name}"
    assert abs(zp - zp_ref) < 0.002, f"z_p mismatch for {name}: {zp} vs {zp_ref}"
    assert abs(zt - zt_ref) < 0.002, f"z_t mismatch for {name}: {zt} vs {zt_ref}"
    print(f"  {name:2s}: beta={mod['beta']:.5f}, delta={mod['delta']:.4f}, 1/Delta={1/mod['Delta']:.4f}, "
          f"z_p={zp:.4f}, z_t={zt:.4f}, z_tM={ztM:.4f}, z_p/z_t={zp/zt:.4f}")

# Verify exact unmixed Z(2) negative-lobe & sign-reversal table for lambda = H/(H - H_c) > 1
print("\n  Unmixed 3D Z(2) diagnostic table for f_G(z) - lambda*f_chi(z) [lambda = H/(H-H_c)]:")
for frac in [0.0, 0.1, 0.2, 0.3, 0.5, 0.7]:
    lam = 1.0 / (1.0 - frac)
    ztM_l = minimize_scalar(lambda z: -(-M_Z2['eval_z'](z)[1] + lam*M_Z2['eval_z'](z)[3]),
                            bounds=(-2.0, 2.0), method='bounded').x
    pk_v = -M_Z2['eval_z'](ztM_l)[1] + lam*M_Z2['eval_z'](ztM_l)[3]
    r_min = minimize_scalar(lambda z: M_Z2['eval_z'](z)[0] - lam*M_Z2['eval_z'](z)[2],
                            bounds=(-1.0, 20.0), method='bounded')
    r_neg = minimize_scalar(lambda z: -M_Z2['eval_z'](z)[1] + lam*M_Z2['eval_z'](z)[3],
                            bounds=(ztM_l, 20.0), method='bounded')
    if frac > 0:
        assert r_min.fun < 0.0, "Expected strictly negative minimum for H_c > 0"
        assert r_neg.fun < 0.0, "Expected strictly negative lobe of chi^M_t for H_c > 0"
        z_zero = brentq(lambda z: M_Z2['eval_z'](z)[0] - lam*M_Z2['eval_z'](z)[2], -2.0, r_min.x)
    else:
        z_zero = np.nan
    print(f"    H_c/H={frac:4.2f} (lam={lam:5.3f}): z_tM={ztM_l:.4f}, z_zero={z_zero:6.3f}, "
          f"min(fG-lam*fchi)={r_min.fun:+.5f}, neg/pos lobe(chi^M_t)={r_neg.fun/pk_v:+.5f}")

# ==============================================================================
# SECTION 2: EXACT MIXED-Z(2) EOS & CLAUSIUS-CLAPEYRON WIDOM-LINE DIAGNOSTICS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: EXACT MIXED-Z(2) EOS (FINITE CLAUSIUS-CLAPEYRON SLOPE s_c > 0)")
print("=" * 78)

def eval_Z2_2d(t, h):
    """Exact (M_I, chi_hh, chi_th) at arbitrary (t, h) for 3D Z(2)."""
    beta, delta, Delta, gamma = M_Z2['beta'], M_Z2['delta'], M_Z2['Delta'], M_Z2['gamma']
    sgn = 1.0 if h >= 0 else -1.0
    ha = abs(h)
    if ha < 1e-13:
        if t > 0:
            return 0.0, M_Z2['C_inf'] * (t**(-gamma)), 0.0
        else:
            th0 = M_Z2['th0']
            R = (-t) / (th0**2 - 1.0)
            hp0 = _h_poly_d1(th0, M_Z2['p'])
            dM_dth = M_Z2['m0'] * (R**beta) * (1.0 + 2.0*beta*th0**2/(1.0 - th0**2))
            dh_dth = M_Z2['h0'] * (R**Delta) * hp0
            return sgn*((-t)**beta), dM_dth/dh_dth, -sgn*beta*((-t)**(beta - 1.0))
    z = t / (ha**(1.0/Delta))
    fG, fGp, fchi, _ = M_Z2['eval_z'](z)
    return sgn*(ha**(1.0/delta))*fG, (ha**(1.0/delta - 1.0))*fchi, sgn*(ha**((beta - 1.0)/Delta))*fGp

def mixed_Z2_obs(T, H, TE, Hc, s_c, a_eff, a_T, C0, ME):
    """Exact leading-singular M_l, chi_l, chi_t, M at (T, H) with gauge fixing b_H = 1."""
    dT = (T - TE) / TE
    dH = H - Hc
    a_H = a_eff - a_T * s_c
    t = a_eff * dH + a_T * (dT - s_c * dH)
    h = dH - dT / s_c if np.isfinite(s_c) else dH
    M_I, chh, cth = eval_Z2_2d(t, h)
    Ml = ME + C0 * M_I
    chil = C0 * (chh + a_H * cth)
    b_T = -1.0 / s_c if np.isfinite(s_c) else 0.0
    chit = -C0 * (b_T * chh + a_T * cth)
    M = Ml - H * chil
    return Ml, chil, chit, M

# Verify exact continuity across h=0 and demonstrate peak collapse + sign reversal
_, chh_0, _ = eval_Z2_2d(0.01, 0.0)
_, chh_eps, _ = eval_Z2_2d(0.01, 1e-8)
assert abs(chh_0 - chh_eps)/chh_0 < 1e-5, "Continuity across Widom line h=0 failed"

# Demo for TE=142 MeV, Hc=1/320, s_c=3.0 (realistic QCD coexistence slope)
TE_d, Hc_d, sc_d = 142.0, 1/320, 3.0
print(f"  Benchmark mixed Z(2) scan (TE={TE_d} MeV, H_c=1/320, s_c={sc_d}, a_eff=10, a_T=1, C0=15, ME=10):")
for H_val in [1/27, 1/80, 1/160, 1/240]:
    TW = TE_d * (1.0 + sc_d*(H_val - Hc_d))
    _, _, _, M_W = mixed_Z2_obs(TW, H_val, TE_d, Hc_d, sc_d, 10.0, 1.0, 15.0, 10.0)
    Ts = np.linspace(max(125.0, TW - 15.0), TW + 15.0, 401)
    vals = np.array([mixed_Z2_obs(Tv, H_val, TE_d, Hc_d, sc_d, 10.0, 1.0, 15.0, 10.0) for Tv in Ts])
    chiMt = -TE_d * np.gradient(vals[:,3], Ts)
    Tm_p, Tt_p, TM_p = Ts[np.argmax(vals[:,1])], Ts[np.argmax(vals[:,2])], Ts[np.argmax(chiMt)]
    print(f"    H=1/{int(round(1/H_val)):3d}: TW={TW:6.2f}, Tm={Tm_p:6.2f}, Tt={Tt_p:6.2f}, TM={TM_p:6.2f} | "
          f"M(TW)={M_W:+7.2f}, min/max(chi^M_t)={np.min(chiMt)/np.max(chiMt):+.3f}")
# Verify sign reversal at H=1/160 and H=1/240
assert mixed_Z2_obs(TE_d*(1+sc_d*(1/240-Hc_d)), 1/240, TE_d, Hc_d, sc_d, 10.0, 1.0, 15.0, 10.0)[3] < 0.0

# ==============================================================================
# SECTION 3: QUANTITATIVE BOUNDS ON H_c FROM PUBLISHED (2+1) & (2+1+1) LATTICE DATA
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3A: HotQCD N_tau=8 INFINITE-VOLUME M(T,H,inf) (arXiv:2602.23118 Table 1)")
print("=" * 78)

T_grid = np.array([142.8, 145.1, 147.4])
H_grid = np.array([1/27, 1/40, 1/80])
M_data = np.array([
    [15.46+1.21, 15.46, 15.46-1.32],
    [13.66+1.42, 13.66, 13.66-1.50],
    [11.40+1.68, 11.40, 11.40-1.96],
])
M_err = np.array([
    [np.hypot(0.07, 0.06), 0.07, np.hypot(0.07, 0.07)],
    [np.hypot(0.05, 0.06), 0.05, np.hypot(0.05, 0.08)],
    [np.hypot(0.04, 0.03), 0.04, np.hypot(0.04, 0.03)],
])

def fit_ON_M(mod, with_H3=True):
    def res(params):
        Tc, z0, A = params[:3]
        c3 = params[3] if with_H3 else 0.0
        out = []
        for i, H in enumerate(H_grid):
            z = z0 * ((T_grid - Tc)/Tc) * (H**(-1.0/mod['Delta']))
            fG, _, fchi, _ = mod['eval_z'](z)
            pred = A * (H**(1.0/mod['delta'])) * (fG - fchi) + c3*(H**3)
            out.append((pred - M_data[i])/M_err[i])
        return np.concatenate(out)
    x0 = [144.0, 1.4, 38.5, 14000.0] if with_H3 else [143.0, 1.3, 41.0]
    r = least_squares(res, x0)
    return float(np.sum(r.fun**2)), r.x

c2_O2_no, x_O2_no = fit_ON_M(M_O2, False)
c2_O2_h3, x_O2_h3 = fit_ON_M(M_O2, True)
c2_O4_h3, x_O4_h3 = fit_ON_M(M_O4, True)
print(f"  O(2) H_c=0 (3 params, 6 dof):      chi2={c2_O2_no:6.2f}, Tc={x_O2_no[0]:.3f}, z0={x_O2_no[1]:.3f}, A={x_O2_no[2]:.2f}")
print(f"  O(2)+H^3 H_c=0 (4 params, 5 dof):  chi2={c2_O2_h3:6.2f}, Tc={x_O2_h3[0]:.3f}, z0={x_O2_h3[1]:.3f}, A={x_O2_h3[2]:.2f}, c3={x_O2_h3[3]:.0f}")
print(f"  O(4)+H^3 H_c=0 (4 params, 5 dof):  chi2={c2_O4_h3:6.2f}, Tc={x_O4_h3[0]:.3f}, z0={x_O4_h3[1]:.3f}, A={x_O4_h3[2]:.2f}, c3={x_O4_h3[3]:.0f}")
assert c2_O2_h3 < 5.0 and c2_O4_h3 < 2.0

# Physically constrained Unmixed Z(2) + H^3 (M_E >= 0, T_E <= 145.85 MeV, 5 params -> 4 dof)
def profile_unmixed_Z2_M(Hc):
    def res(params):
        TE, z0, A, ME, c3 = params
        out = []
        for i, H in enumerate(H_grid):
            dH = H - Hc
            lam = H / dH
            z = z0 * ((T_grid - TE)/TE) * (dH**(-1.0/M_Z2['Delta']))
            fG, _, fchi, _ = M_Z2['eval_z'](z)
            pred = ME + A * (dH**(1.0/M_Z2['delta'])) * (fG - lam*fchi) + c3*(H**3)
            out.append((pred - M_data[i])/M_err[i])
        return np.concatenate(out)
    r = least_squares(res, [143.5, 1.4, 38.0, 0.1, 14000.0],
                      bounds=([120.0, 0.1, 0.1, 0.0, -1e6], [145.85, 20.0, 500.0, 50.0, 1e6]))
    return float(np.sum(r.fun**2)), r.x

c2_Z2_0, _ = profile_unmixed_Z2_M(0.0)
Hc_95_Z2 = brentq(lambda hc: profile_unmixed_Z2_M(hc)[0] - (c2_Z2_0 + 3.841), 0.0, 0.008)
Hc_3s_Z2 = brentq(lambda hc: profile_unmixed_Z2_M(hc)[0] - (c2_Z2_0 + 9.0), 0.0, 0.008)
Hc_3s_O2 = brentq(lambda hc: profile_unmixed_Z2_M(hc)[0] - (c2_O2_h3 + 9.0), 0.0, 0.008)
print(f"  Unmixed Z(2)+H^3 (M_E>=0, T_E<=145.85, 5 params, 4 dof): chi2(H_c=0)={c2_Z2_0:.2f}")
print(f"    Profile vs Z(2) H_c=0: 95% CL H_c < {Hc_95_Z2:.5f} (1/{1/Hc_95_Z2:.0f}, m_pi,c < {135*np.sqrt(27*Hc_95_Z2):.1f} MeV); "
      f"3sigma H_c < {Hc_3s_Z2:.5f} (1/{1/Hc_3s_Z2:.0f}, m_pi,c < {135*np.sqrt(27*Hc_3s_Z2):.1f} MeV)")
print(f"    Profile vs O(2) H_c=0: 3sigma H_c < {Hc_3s_O2:.5f} (1/{1/Hc_3s_O2:.0f}, m_pi,c < {135*np.sqrt(27*Hc_3s_O2):.1f} MeV)")
assert 24.0 < 135*np.sqrt(27*Hc_95_Z2) < 28.0
assert 32.0 < 135*np.sqrt(27*Hc_3s_Z2) < 36.0

# Exact Mixed Z(2) + H^3 (6 params: TE, a_eff, a_T, C0, ME, c3 -> 3 dof!) over finite s_c = 1, 3, 10, 30
def fit_mixed_Z2_M_reg(Hc, sc_val):
    def res(params):
        TE, a_eff, a_T, C0, ME, c3 = params
        out = []
        for i, H in enumerate(H_grid):
            for j, T in enumerate(T_grid):
                _, _, _, Mp = mixed_Z2_obs(T, H, TE, Hc, sc_val, a_eff, a_T, C0, ME)
                out.append((Mp + c3*(H**3) - M_data[i, j])/M_err[i, j])
        return np.array(out)
    best_c2, best_x = 1e18, None
    for x0 in [[143.0, 1.0, 1.5, 38.0, 0.5, 14000.0], [142.0, 5.0, 2.0, 25.0, 5.0, 0.0]]:
        r = least_squares(res, x0, bounds=([120.0, 1e-4, 1e-4, 0.1, 0.0, -1e6], [145.85, 500.0, 500.0, 500.0, 50.0, 1e6]))
        c2 = float(np.sum(r.fun**2))
        if c2 < best_c2:
            best_c2, best_x = c2, r.x
    return best_c2, best_x

print("  Exact Mixed Z(2)+H^3 (6 params, 3 dof; M_E>=0, T_E<=145.85) across finite Clausius-Clapeyron slopes s_c:")
for sc_val in [1.0, 3.0, 10.0, 30.0]:
    c2_320, x_320 = fit_mixed_Z2_M_reg(1/320, sc_val)
    c2_240, x_240 = fit_mixed_Z2_M_reg(1/240, sc_val)
    print(f"    s_c={sc_val:4.1f}: chi2(H_c=1/320)={c2_320:6.2f}, chi2(H_c=1/240)={c2_240:6.2f}")
    assert c2_240 > 20.0, f"Expected strong rejection at H_c=1/240 for s_c={sc_val}"

# ==============================================================================
# SECTION 3B: HotQCD N_tau=8 MULTI-OBSERVABLE T_pc(H) (arXiv:2403.09390 Table II)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3B: HotQCD N_tau=8 MULTI-OBSERVABLE T_pc(H) (arXiv:2403.09390 Table II, 23 pts)")
print("=" * 78)

H4 = np.array([1/27, 1/40, 1/80, 1/160])
obs_2403 = []
for i, H in enumerate(H4):
    obs_2403.append((0, H, [160.99, 157.89, 153.91, 150.93][i], [0.12, 0.27, 0.30, 0.34][i], i))
    obs_2403.append((1, H, [159.76, 155.66, 151.29, 147.92][i], [0.12, 0.09, 0.14, 0.14][i], i))
    obs_2403.append((1, H, [159.39, 156.38, 150.51, 148.48][i], [0.22, 0.25, 0.63, 0.74][i], i))
    obs_2403.append((1, H, [159.94, 156.07, 150.70, 148.70][i], [0.32, 0.33, 1.60, 1.20][i], i))
    obs_2403.append((2, H, [153.44, 150.70, 148.04, 145.85][i], [0.11, 0.06, 0.12, 0.17][i], i))
obs_2403 += [
    (0, 1/20, 164.63, 0.05, -1),
    (1, 1/20, 162.84, 0.28, -1),
    (2, 1/20, 156.40, 0.68, -1),
]

# 1. Direct power law on T_t - T_M (H <= 1/27, 4 pts; cancels T_c and any shared Widom line!)
diff_tM = np.array([159.76-153.44, 155.66-150.70, 151.29-148.04, 147.92-145.85])
err_tM = np.sqrt(np.array([0.12, 0.09, 0.14, 0.14])**2 + np.array([0.11, 0.06, 0.12, 0.17])**2)
r_pow = least_squares(lambda x: (x[0]*H4**x[1] - diff_tM)/err_tM, [45.0, 0.6])
cov_pow = np.linalg.inv(r_pow.jac.T @ r_pow.jac)
p_fit, p_err = r_pow.x[1], np.sqrt(cov_pow[1,1])
c2_pow = float(np.sum(r_pow.fun**2))
# Mixed Z(2) Widom prediction: T_t - T_M = A*(H - H_c)^Delta_I
r_wid_tM = least_squares(lambda x: (x[0]*np.maximum(H4 - x[1], 1e-9)**M_Z2['Delta'] - diff_tM)/err_tM,
                         [1000.0, 0.0], bounds=([0.0, 0.0], [1e8, H4[-1]*0.99]))
c2_wid_tM = float(np.sum(r_wid_tM.fun**2))
print(f"  Direct (T_t - T_M) scaling (H<=1/27, 4 pts): p = {p_fit:.3f} +/- {p_err:.3f} (chi2={c2_pow:.2f}/2 dof)")
print(f"    vs Mixed Z(2) Widom exponent Delta_I={M_Z2['Delta']:.4f}: chi2={c2_wid_tM:.2f}/2 dof (rejected at >16 sigma)")
assert abs(p_fit - 0.619) < 0.005 and c2_wid_tM > 250.0

# 2. Equal-dof (10 params, 13 dof) joint fit to all 23 points (with +0.25 MeV FV shift at H=1/160 per 2403.09390)
def fit_2403_equal_dof(beta, delta, om_nuc, zm, zt, ztM, vol_shift=0.25):
    Delta = beta * delta
    p1 = 1.0/Delta; pcts = p1 + om_nuc
    p2m, p3m = 1.0 + (2.0-beta)/Delta, 1.0 + (3.0-beta)/Delta
    p2t, p3t = 1.0 + (3.0-beta)/Delta, 1.0 + (4.0-beta)/Delta
    def res(params):
        Tc, z0, cm, r2m, r3m, ct, r2t, r3t, cM, r2M = params
        out = []
        for cls, H, T, e, ih in obs_2403:
            Tu = T + (vol_shift if ih == 3 else 0.0)
            if cls == 0:
                pr = Tc*(1.0 + (zm/z0)*H**p1 + cm*H**pcts + r2m*H**p2m + r3m*H**p3m)
            elif cls == 1:
                pr = Tc*(1.0 + (zt/z0)*H**p1 + ct*H**pcts + r2t*H**p2t + r3t*H**p3t)
            else:
                pr = Tc*(1.0 + (ztM/z0)*H**p1 + cM*H**pcts + r2M*H**p2t)
            out.append((pr - Tu)/e)
        return np.array(out)
    r = least_squares(res, [143.0, 1.2, -1.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.1, 0.0],
                      bounds=([110.0, 0.2, -50, -500, -5000, -50, -500, -5000, -50, -500],
                              [155.0, 10.0, 50, 500, 5000, 50, 500, 5000, 50, 500]))
    return float(np.sum(r.fun**2)), r.x

c2_t_O2, x_t_O2 = fit_2403_equal_dof(0.34864, 4.7798, 0.32, 1.6675, 0.7991, 0.6284, 0.25)
c2_t_O4, x_t_O4 = fit_2403_equal_dof(0.380,   4.824,  0.30, 1.3472, 0.7322, 0.5834, 0.25)
c2_t_U2, x_t_U2 = fit_2403_equal_dof(0.40,    4.36,   0.30, 1.3472, 0.7322, 0.5834, 0.25)
print(f"  Joint 23-pt (10 params, 13 dof, vol-corr +0.25 MeV at H=1/160):")
print(f"    O(2) H_c=0:      chi2/dof = {c2_t_O2:6.2f}/13 ({c2_t_O2/13:.2f}), Tc={x_t_O2[0]:.2f} MeV")
print(f"    O(4) H_c=0:      chi2/dof = {c2_t_O4:6.2f}/13 ({c2_t_O4/13:.2f}), Tc={x_t_O4[0]:.2f} MeV")
print(f"    U(2)xU(2) H_c=0: chi2/dof = {c2_t_U2:6.2f}/13 ({c2_t_U2/13:.2f}), Tc={x_t_U2[0]:.2f} MeV")

# Equal-dof (10 params, 13 dof) Mixed Z(2) Widom fit on all 23 points
def fit_2403_widom(Hc, vol_shift=0.25):
    DI = M_Z2['Delta']
    def res(p):
        TE, s1, s2, s3, dm1, dm2, dt1, dt2, dM1, dM2 = p
        out = []
        for cls, H, T, e, ih in obs_2403:
            Tu = T + (vol_shift if ih == 3 else 0.0)
            dH = H - Hc
            TW = TE + s1*dH + s2*dH**2 + s3*dH**3
            if cls == 0: pr = TW + dm1*dH**(2*DI - 1.0) + dm2*dH**(2*DI)
            elif cls == 1: pr = TW + dt1*dH**(2*DI - 1.0) + dt2*dH**(2*DI)
            else: pr = TW - dM1*dH**DI + dM2*dH**(DI + 1.0)
            out.append((pr - Tu)/e)
        return np.array(out)
    r = least_squares(res, [145.0, 400.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 100.0, 0.0])
    return float(np.sum(r.fun**2)), r.x

for Hc_t in [1e-6, 1/500, 1/240]:
    c2w, xw = fit_2403_widom(Hc_t, 0.25)
    print(f"    Mixed Z(2) Widom (10 params, 13 dof) H_c={Hc_t:.5f}: chi2/dof = {c2w:6.2f}/13 ({c2w/13:.2f}), TE={xw[0]:.2f}")
    assert c2w - c2_t_O2 > 140.0

# ==============================================================================
# SECTION 3C: N_f=2+1+1 WILSON TWISTED MASS (Kotov-Lombardo-Trunin arXiv:2105.09842 Table 3)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3C: N_f=2+1+1 WILSON TWISTED MASS (arXiv:2105.09842 Table 3) AUDIT")
print("=" * 78)

mpi_k = np.array([139.3, 225.0, 383.0, 376.0])
TD  = np.array([157.8, 172.0, 187.0, 197.0]); eD  = np.hypot([0.7,3.0,5.0,2.0], [1.0,1.0,1.0,0.0])
TD3 = np.array([146.2, 163.3, 178.0, 181.0]); eD3 = np.hypot([2.1,1.8,4.0,1.0], [0.1,0.8,0.0,4.0])
Tch = np.array([152.7, 171.0, 192.0, 197.0]); ech = np.hypot([1.3,6.0,3.0,2.0], [2.3,1.0,1.0,3.0])

def fit_klt(mode, mc=0.0):
    if mode == 'O4':
        x = mpi_k**(2.0/M_O4['Delta'])
        r = least_squares(lambda p: np.concatenate([(p[0]+p[1]*x-TD)/eD, (p[0]+p[2]*x-TD3)/eD3, (p[0]+p[3]*x-Tch)/ech]),
                          [134.0, 0.05, 0.04, 0.05])
    elif mode == 'unmixed_Z2':
        x = (mpi_k**2 - mc**2)**(1.0/M_Z2['Delta'])
        r = least_squares(lambda p: np.concatenate([(p[0]+p[1]*x-TD)/eD, (p[0]+p[2]*x-TD3)/eD3, (p[0]+p[3]*x-Tch)/ech]),
                          [138.0, 0.02, 0.015, 0.02])
    else:
        DI = M_Z2['Delta']
        dm2 = (mpi_k**2 - mc**2) / 1e6
        def res(p):
            TW = p[0] + p[1]*dm2
            return np.concatenate([(TW - TD)/eD, (TW - p[2]*dm2**DI - TD3)/eD3, (TW + p[3]*dm2**(2*DI-1) - Tch)/ech])
        r = least_squares(res, [150.0, 300.0, 200.0, 0.0])
    return float(np.sum(r.fun**2)), r.x

c2_ko4, x_ko4 = fit_klt('O4')
print(f"  O(4) H_c=0 (4 params, 8 dof): chi2/dof = {c2_ko4:.2f}/8 ({c2_ko4/8:.2f}), T0 = {x_ko4[0]:.2f} MeV")
for mc in [0.0, 50.0, 80.0, 100.0]:
    c2u, xu = fit_klt('unmixed_Z2', mc)
    c2m, xm = fit_klt('mixed_Z2', mc)
    print(f"  m_c={mc:5.1f} MeV: Unmixed Z(2) chi2/dof={c2u:5.2f}/8 (T0={xu[0]:.1f}) | Mixed Z(2) Widom chi2/dof={c2m:6.2f}/8 (TE={xm[0]:.1f})")

# ==============================================================================
# SECTION 4: FINITE-VOLUME ROUNDING VS CRITICALITY (2602.23118 + 2609.36010 + 2304.01710)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: FINITE-VOLUME SLOPE SIGN-REVERSAL & ROUNDING DISCRIMINATION")
print("=" * 78)

ac_vals = np.array([-0.95, -0.56, -0.23])
ac_errs = np.array([ 0.08,  0.08,  0.04])
z_scores = -ac_vals / ac_errs
comb_z = float(np.sqrt(np.sum(z_scores**2)))
print(f"  2602.23118 Table 1 finite-volume slope a_c < 0 (opposite to Widom-line Z(2) a_c > 0):")
print(f"    Individual significances (H=1/27, 1/40, 1/80): {z_scores.round(2)} sigma; combined = {comb_z:.2f} sigma")
assert comb_z > 14.0

setup_2609 = [(1/27, 52, 0.5808), (1/40, 52, 0.6805), (1/80, 56, 0.8356), (1/160, 80, 0.7734), (1/240, 92, 0.7919)]
print("  3D O(2) universal FSS fractional shift dM/M_inf at z=0 (zL = 0.39*zLb, arXiv:2609.36010 Table 1):")
for H, Ns, zLb in setup_2609:
    zL = 0.39 * zLb
    fG0, fchi0 = fss_eval(0.0, 0.0, M_O2, A_O2)
    fGL, fchiL = fss_eval(0.0, zL, M_O2, A_O2)
    rel = (fGL - fchiL)/(fG0 - fchi0) - 1.0
    print(f"    H=1/{int(round(1/H)):3d}, L={Ns/8:5.2f}, zL={zL:.4f}: dM/M_inf = {rel*100:+.3f}% (sign < 0 -> approaches M_inf from BELOW)")
    assert rel < 0.0 and abs(rel) < 0.02

# ==============================================================================
# SECTION 5: SYMMETRY-CONSISTENT STAGGERED O(a^2) + 1-LOOP Z_m(beta) CONTINUUM AUDIT
#            (arXiv:2107.12739 Table 1 at mu=0 & arXiv:2512.15418 Table 1 at mu_i=0.81piT/3)
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: STAGGERED O(a^2) + RG MASS-RUNNING AUDIT (2107.12739 & 2512.15418)")
print("=" * 78)

d_mu0 = {
    5.0: [(4, 0.0820, 0.0008, 4.9828), (6, 0.02614, 0.00028, 4.9931), (8, 0.00608, 0.00013, 4.9828)],
    6.0: [(4, 0.1078, 0.0006, 4.9234), (6, 0.04012, 0.00026, 4.9081), (8, 0.0125, 0.0025, 4.847)],
    7.0: [(4, 0.1308, 0.0008, 4.8692), (6, 0.05372, 0.00027, 4.8309), (8, 0.0175, 0.0025, 4.731)],
}
d_mui = {
    4.0: [(4, 0.0596, 0.0010, 5.0993), (6, 0.0107, 0.0003, 5.1010), (8, 0.00164, 0.00026, 5.1122)],
    4.5: [(4, 0.0731, 0.0011, 5.0635), (6, 0.0151, 0.0004, 5.0425), (8, 0.00309, 0.00018, 5.0367)],
    5.0: [(4, 0.0872, 0.0011, 5.0324), (6, 0.02082, 0.00025, 4.9913), (8, 0.00499, 0.00017, 4.9676)],
    6.0: [(4, 0.1119, 0.0012, 4.9732), (6, 0.0320, 0.0004, 4.8960), (8, 0.00879, 0.00019, 4.8359)],
}

for label, ds in [("mu=0 (arXiv:2107.12739)", d_mu0), ("mu_i=0.81*pi*T/3 (arXiv:2512.15418)", d_mui)]:
    print(f"\n  --- {label} ---")
    for nf, pts in ds.items():
        d0 = 4.0 / (11.0 - (2.0/3.0)*nf)
        aT = np.array([1.0/p[0] for p in pts])
        x = aT**2
        Zm_rel = np.array([(p[3]/pts[0][3])**d0 for p in pts])
        am_rgi = np.array([p[1] for p in pts]) * Zm_rel
        e_rgi  = np.array([p[2] for p in pts]) * Zm_rel
        mT = am_rgi / aT
        emT = e_rgi / aT
        # 1) Unconstrained O(a^2): am_rgi = F1*aT + F3*(aT)^3  (1 dof)
        X = np.column_stack([aT, aT**3])
        W = np.diag(1.0/e_rgi**2)
        cov = np.linalg.inv(X.T @ W @ X)
        par = cov @ (X.T @ W @ am_rgi)
        perr = np.sqrt(np.diag(cov))
        c2_unc = float(np.sum(((am_rgi - X @ par)/e_rgi)**2))
        # 2) Physical continuum first-order F1 >= 0 constrained O(a^2)
        r_pos = least_squares(lambda v: (v[0]*aT + v[1]*aT**3 - am_rgi)/e_rgi, [0.01, 5.0],
                              bounds=([0.0, -1e6], [1e6, 1e6]))
        c2_pos = float(np.sum(r_pos.fun**2))
        # 3) Finest pair (Nt=6, 8) linear-in-1/Nt^2 extrapolation of m_RGI/T
        slope68 = (mT[2] - mT[1]) / (x[2] - x[1])
        mT0_68 = mT[2] - slope68 * x[2]
        emT0_68 = np.hypot(x[1]*emT[2], x[2]*emT[1]) / (x[1] - x[2])
        # 4) Exact 3-point O(a^2)+O(a^4) interpolation: m_RGI/T = c0 + c2/Nt^2 + c4/Nt^4
        V = np.vander(x, increasing=True)
        c_q = np.linalg.solve(V, mT)
        Vinv = np.linalg.inv(V)
        ec0 = float(np.sqrt(np.sum((Vinv[0,:]*emT)**2)))
        print(f"    Nf={nf:.1f}: F1={par[0]:+.4f}({perr[0]:.4f}) [chi2={c2_unc:6.2f}; F1>=0 chi2={c2_pos:6.2f}] | "
              f"Nt=6,8 lin(1/Nt^2)->{mT0_68:+.4f}({emT0_68:.4f}) | 3-pt O(a^4)->c0={c_q[0]:+.4f}({ec0:.4f})")
        # Assert that EVERY finest-pair Nt=6,8 O(a^2) extrapolation and EVERY 3-pt O(a^4) extrapolation is negative!
        assert mT0_68 < 0.0, f"Expected negative Nt=6,8 continuum intercept for {label} Nf={nf}"
        assert c_q[0] < 0.0, f"Expected negative 3-pt O(a^4) continuum intercept for {label} Nf={nf}"
        if "2512.15418" in label or nf == 5.0:
            assert c2_pos > 500.0, f"Expected >22 sigma rejection of F1>=0 O(a^2) for {label} Nf={nf}"

ELAPSED = time.perf_counter() - T_START
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED in {ELAPSED:.2f}s.")
print("=" * 78)
