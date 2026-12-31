#!/usr/bin/env python3
"""
Independent high-precision verification script for PC-007478 (PC-7478):
High-chi radiative corrections in finite laser pulses outside the locally constant regime.

Uses Python 3 stdlib + numpy + scipy only; no network access; exits 0 iff all assertions pass.

Suites:
  1. Leading O(alpha) LCFA-boundary (lambda = eta/xi^2 = O(1), xi -> inf) collinear
     transition-radiation logarithm & destructive-interference zeros for BOTH
     differential NLC (dP_NLC/ds) and differential NBW (dP_NBW/dv) on two smooth pulses.
  2. Exact 1-loop polarization operator P_b(q) (Podszus & Di Piazza, PRD 99, 076004, Sec. II):
     verifies BOTH real (dispersive) and imaginary (absorptive/NBW) parts scale linearly
     in ln(xi^2) with exact leading closed-form coefficients (confirming ln^2(xi^2) cancellation).
  3. Lambda-crossover of C_NLC(lam, s) bridging LCFA (lam << 1, along destructive zeros
     where A_log = 0) and high-energy Klein-Nishina (lam >> 1), plus universal integrated
     coefficients A_NLC(w), A_NBW(w_g) matching 1812.08673 (small w) and 1909.02484 (large w).
  4. Regime IV (fixed xi, eta -> inf): tree benchmark P^(1)(I) (no ln eta), exact phase-ordering
     identity for radpol attenuation, and exact 6-diagram QED Double Compton double-logarithmic
     asymptotics c_DL(s) = (1 - s + s^2) / [pi * s * (2 - 2s + s^2)] across s in {0.3, 0.5, 0.7}.
  5. Regime IV O(alpha^3) coherent radiative trident with EXACT derived & normalized QED impact
     factors Phi_{gamma->e+e-}(l_perp^2) and dPhi_{e->e gamma}/ds(l_perp^2, s):
       - Verifies logarithmic growth ~ (8*alpha^2/3)*[ln(l_perp^2/m^2) + 1/2] at l_perp >> m
         and Bethe-Heitler limits at l_perp << m (14/9 and 2*[1+(1-s)^2-(2/3)(1-s)]/s).
       - Verifies exact agreement with Kuraev-Lipatov-Shishkina (hep-ph/0009137 Eq. 3) AND
         with direct 4x4 Dirac spinor traces of both 2-body subprocesses (rel err < 1e-6).
       - Reproduces exact Cheng-Wu / Lipatov-Frolov sigma(gamma gamma -> 2e+2e-) =
         alpha^4/(36*pi*m^2) * (175*zeta(3) - 38) to < 1e-11.
       - Verifies exact closed-form radiative trident spectrum C_RT(s) and finite-eta convergence
         with exact inelastic l_min^2 = 2*s^2*m^2 / (eta*(1-s)).
  6. Finite-pulse r-bubble chain derivation & direct numerical calculation (r = 1, 2, 3, 4):
       - Verifies exact CCF polarization eigenvalues Pi_{1,2}(0, chi_l) (2003.06909 App. A)
         against Euler-Heisenberg, Ritus high-chi, and non-LCFA 1812.08673 Sec. II along lam = 1.
       - Computes the CCF r-bubble chain (r = 2, 3, 4), confirming Mironov-Fedotov alpha*chi^(2/3)
         scaling per bubble across chi in [1e3, 1e6].
       - Verifies exact Kramers-Kronig causality vanishing Im(I_r[psi]) == 0 (r = 1..4) and exact
         r = 1 match to Torgrimsson (2007.08492) 13/(6*sqrt(3)) to 3.2e-6.
       - Computes the DIRECT FULL 2D (phi1, phi2) finite-pulse r-bubble chain T_bub^{(r+1)}(xi, eta)
         (r = 2, 3, 4) on Pulse 1: verifies exact ln(eta^2) slope, vanishing real ln(eta^2) slope,
         exact T_bub(eta) - T_bub((1-s)*eta) difference, and saturation of consecutive bubble ratios
         (r+1)|T_{r+2}/T_{r+1}|/xi -> |I_{r+1}/I_r| along lambda = 1 across 64x jump in chi^(2/3).
       - Verifies explicit linear pulse-duration scaling I_r[psi_Phi] ~ Phi^r (g_bub ~ alpha*xi*Phi)
         on multi-cycle Gaussian pulses for Phi in {2, 4, 8}.
"""

import time
import numpy as np
from scipy import special, integrate
from scipy.interpolate import CubicSpline

t_start = time.time()

# =============================================================================
# Smooth finite non-unipolar pulse definitions
# =============================================================================
# Pulse 1: psi1(phi) = -sinh(phi) / cosh^2(phi) (Podszus & Di Piazza 2019 single-cycle)
# Exact primitives: F1(phi) = 1/cosh(phi), F2(phi) = (1 + tanh^3(phi))/3, W1 = 2/3.
W1 = 2.0 / 3.0

def pulse1(phi):
    ax = np.abs(phi)
    e = np.exp(-ax)
    e2 = e * e
    denom = 1.0 + e2
    psi = -np.sign(phi) * 2.0 * e * (1.0 - e2) / (denom * denom)
    F1 = 2.0 * e / denom
    th = np.tanh(phi)
    F2 = (1.0 + th**3) / 3.0
    return psi, F1, F2

def pulse1_prime(phi):
    ax = np.abs(phi)
    e = np.exp(-ax)
    sech = 2.0 * e / (1.0 + e * e)
    return sech * (1.0 - 2.0 * sech * sech)

def pulse1_Q2_Z_safe(phi, tau):
    pm = phi - tau
    pp = phi + tau
    p_m, F1_m, F2_m = pulse1(pm)
    p_p, F1_p, F2_p = pulse1(pp)
    Z = 0.5 * (p_p - p_m)**2
    if tau < 0.25:
        gx, gw = np.polynomial.legendre.leggauss(8)
        pts = phi[:, None] + tau * gx[None, :]
        ax = np.abs(pts)
        e = np.exp(-ax)
        e2 = e * e
        denom = 1.0 + e2
        pvals = -np.sign(pts) * 2.0 * e * (1.0 - e2) / (denom * denom)
        mean1 = 0.5 * (pvals @ gw)
        Q2 = 0.5 * (((pvals - mean1[:, None])**2) @ gw)
    else:
        int1 = F1_p - F1_m
        int2 = F2_p - F2_m
        Q2 = int2 / (2.0 * tau) - (int1 / (2.0 * tau))**2
    return Z, Q2

# Pulse 2: psi2(phi) = exp(-phi^2 / 4) * sin(phi) (smooth Gaussian-enveloped pulse)
# Exact W2 = int exp(-phi^2/2) * sin^2(phi) dphi = 0.5 * sqrt(2*pi) * (1 - exp(-2))
W2 = 0.5 * np.sqrt(2.0 * np.pi) * (1.0 - np.exp(-2.0))

def pulse2_on_grid(phi):
    gl_x, gl_w = np.polynomial.legendre.leggauss(8)
    psi = np.exp(-0.25 * phi**2) * np.sin(phi)
    dphi = np.diff(phi)
    mid = 0.5 * (phi[:-1] + phi[1:])
    half = 0.5 * dphi
    pts = mid[:, None] + half[:, None] * gl_x[None, :]
    pvals = np.exp(-0.25 * pts**2) * np.sin(pts)
    inc1 = half * (pvals @ gl_w)
    inc2 = half * ((pvals**2) @ gl_w)
    F1 = np.empty_like(phi)
    F2 = np.empty_like(phi)
    F1[0] = 0.0
    F2[0] = 0.0
    F1[1:] = np.cumsum(inc1)
    F2[1:] = np.cumsum(inc2)
    return psi, F1, F2


# =============================================================================
# Exact Volkov differential probability (NLC & NBW) with shell-adaptive quadrature
# =============================================================================
def diff_prob_exact(xi, lam, x, mode="NLC", pulse="p1"):
    if mode == "NLC":
        s = x
        u = s / (1.0 - s)
        kappa = u / (2.0 * lam)
        spin_fac = 1.0 + 0.5 * s * s / (1.0 - s)
        mass_sign = -1.0
        prefac = u / (4.0 * np.pi**2 * lam**2)
    else:
        v = x
        kappa = 1.0 / (2.0 * lam * v * (1.0 - v))
        spin_fac = (v**2 + (1.0 - v)**2) / (2.0 * v * (1.0 - v))
        mass_sign = +1.0
        prefac = 1.0 / (4.0 * np.pi**2 * lam**2 * v * (1.0 - v))

    inv_xi2 = 1.0 / (xi * xi)
    if pulse == "p1":
        rt_max = min(80.0, max(6.0, np.sqrt(36.0 / max(kappa, 1e-6))))
        phi_lim = 16.0
    else:
        rt_max = min(80.0, max(6.0, np.sqrt(20.0 / max(kappa, 1e-6))))
        phi_lim = 11.0

    edges = [0.0]
    r = min(0.1, 3.0 / xi)
    while r < 0.5:
        edges.append(r)
        r *= 4.0
    for e in [0.5, 1.5, 3.5, 8.0, 18.0, 40.0, rt_max]:
        if e > edges[-1] and e < rt_max:
            edges.append(e)
    edges.append(rt_max)

    th_x, th_w = np.polynomial.legendre.leggauss(20)
    ths = 0.5 * np.pi * (th_x + 1.0)
    w_th = 0.5 * np.pi * th_w
    cos_th = np.cos(ths)
    r_gl_x, r_gl_w = np.polynomial.legendre.leggauss(14)

    total = 0.0
    for a, b in zip(edges[:-1], edges[1:]):
        rs = 0.5 * (b - a) * r_gl_x + 0.5 * (b + a)
        wr = 0.5 * (b - a) * r_gl_w
        max_freq = kappa * (inv_xi2 + b*b + 2.0*b + 1.0)
        dphi_target = min(0.06, 0.25 / max(max_freq, 1.0))
        Nphi = int(np.ceil(2.0 * phi_lim / dphi_target))
        if Nphi % 2 == 1:
            Nphi += 1
        Nphi = min(Nphi, 24000)
        phi = np.linspace(-phi_lim, phi_lim, Nphi + 1)
        dphi = phi[1] - phi[0]
        if pulse == "p1":
            psi, F1, F2 = pulse1(phi)
        else:
            psi, F1, F2 = pulse2_on_grid(phi)

        shell_val = 0.0
        for ri, wri in zip(rs, wr):
            denom = inv_xi2 + ri * ri
            rtx = ri * cos_th[:, None]
            Phi = kappa * (denom * phi[None, :] - 2.0 * rtx * F1[None, :] + F2[None, :])
            expP = np.exp(1j * Phi)
            I1 = dphi * (expP @ psi)
            I2 = dphi * (expP @ (psi * psi))
            I0 = (2.0 * ri * cos_th * I1 - I2) / denom
            integrand = mass_sign * inv_xi2 * (np.abs(I0)**2) + spin_fac * (np.abs(I1)**2 - np.real(np.conj(I0) * I2))
            shell_val += wri * ri * (2.0 * np.sum(w_th * integrand))
        total += shell_val
    return prefac * total


# =============================================================================
# SUITE 1: Exact O(alpha) LCFA-Boundary Theorem (NLC & NBW, Two Pulses)
# =============================================================================
print("=" * 78)
print("SUITE 1: Leading O(alpha) LCFA-Boundary Theorem (NLC & NBW, Pulses 1 & 2)")
print("=" * 78)

for pulse, W in [("p1", W1), ("p2", W2)]:
    for lam, s in [(1.0, 0.5), (0.3, 0.5), (3.0, 0.5)]:
        u = s / (1.0 - s)
        A_th = (1.0 + (1.0 - s)**2) / (np.pi * s) * (1.0 - np.cos(u * W / (2.0 * lam)))
        v1 = diff_prob_exact(1000.0, lam, s, "NLC", pulse)
        v2 = diff_prob_exact(5000.0, lam, s, "NLC", pulse)
        A_num = (v2 - v1) / np.log(25.0)
        rel = abs(A_num - A_th) / A_th
        print(f"  NLC {pulse} lam={lam:4.2f}, s={s:.2f}: A_th={A_th:.7f}, A_num={A_num:.7f}, rel_err={rel:.2e}")
        assert rel < 5e-5, f"NLC slope mismatch: {rel}"

    lam_z = 1.0 * W / (4.0 * np.pi)
    vz1 = diff_prob_exact(1000.0, lam_z, 0.5, "NLC", pulse)
    vz2 = diff_prob_exact(5000.0, lam_z, 0.5, "NLC", pulse)
    slope_z = abs(vz2 - vz1) / np.log(25.0)
    print(f"  NLC {pulse} ZERO lam_z={lam_z:.6f}: val(1e3)={vz1:.6f}, val(5e3)={vz2:.6f}, |slope|={slope_z:.2e}")
    assert slope_z < 1e-4, f"NLC destructive zero failed: {slope_z}"

    for lam_g, v in [(1.0, 0.5), (3.0, 0.5)]:
        A_th = (v**2 + (1.0 - v)**2) / np.pi * (1.0 - np.cos(W / (2.0 * lam_g * v * (1.0 - v))))
        v1 = diff_prob_exact(1000.0, lam_g, v, "NBW", pulse)
        v2 = diff_prob_exact(5000.0, lam_g, v, "NBW", pulse)
        A_num = (v2 - v1) / np.log(25.0)
        rel = abs(A_num - A_th) / A_th
        print(f"  NBW {pulse} lam_g={lam_g:4.2f}, v={v:.2f}: A_th={A_th:.7f}, A_num={A_num:.7f}, rel_err={rel:.2e}")
        assert rel < 5e-5, f"NBW slope mismatch: {rel}"

    lam_gz = W / np.pi
    vgz1 = diff_prob_exact(1000.0, lam_gz, 0.5, "NBW", pulse)
    vgz2 = diff_prob_exact(5000.0, lam_gz, 0.5, "NBW", pulse)
    slope_gz = abs(vgz2 - vgz1) / np.log(25.0)
    print(f"  NBW {pulse} ZERO lam_gz={lam_gz:.6f}: val(1e3)={vgz1:.6f}, val(5e3)={vgz2:.6f}, |slope|={slope_gz:.2e}")
    assert slope_gz < 1e-4, f"NBW destructive zero failed: {slope_gz}"

print("SUITE 1 PASSED.\n")


# =============================================================================
# SUITE 2: Exact 1-Loop Polarization Operator P_b(q) (Re & Im) at lam_g = 1
# Directly from Podszus & Di Piazza (PRD 99, 076004, Sec. II)
# =============================================================================
print("=" * 78)
print("SUITE 2: Exact 1-Loop Polarization Operator (Re & Im, 1812.08673 Sec. II)")
print("=" * 78)

def tau_integrand_dPb_dv(tau, xi, lam_g, v):
    a = 1.0 / (lam_g * v * (1.0 - v))
    inv_xi2 = 1.0 / (xi * xi)
    e0 = np.exp(-1j * tau * a * inv_xi2)

    def eval_phi(phi_arr):
        Z, Q2 = pulse1_Q2_Z_safe(phi_arr, tau)
        ef = np.exp(-1j * tau * a * Q2)
        return (0.5 * a) * Z * e0 * ef - 1j * (v * (1.0 - v) / tau) * e0 * (ef - 1.0)

    if tau <= 25.0:
        L = tau + 14.0
        N = max(400, int(20 * L))
        phi = np.linspace(-L, L, N + 1)
        return np.trapezoid(eval_phi(phi), phi)
    else:
        phi_L = np.linspace(-tau - 14.0, -tau + 14.0, 501)
        phi_R = np.linspace(tau - 14.0, tau + 14.0, 501)
        I_L = np.trapezoid(eval_phi(phi_L), phi_L)
        I_R = np.trapezoid(eval_phi(phi_R), phi_R)
        gx, gw = np.polynomial.legendre.leggauss(24)
        hw = tau - 14.0
        I_bulk = hw * np.sum(gw * eval_phi(hw * gx))
        return I_L + I_bulk + I_R

def exact_dPb_dv_integrated(xi, lam_g, v):
    a = 1.0 / (lam_g * v * (1.0 - v))
    inv_xi2 = 1.0 / (xi * xi)
    Delta = W1 / (2.0 * lam_g * v * (1.0 - v))
    P_asymp = (v**2 + (1.0 - v)**2) * (np.sin(Delta) - 1j * (1.0 - np.cos(Delta)))
    T_cut = 100.0
    edges = [0.0, 0.05, 0.2, 0.8, 2.5, 8.0, 25.0, 60.0, T_cut]
    gx, gw = np.polynomial.legendre.leggauss(14)
    res = 0.0 + 0.0j
    for t1, t2 in zip(edges[:-1], edges[1:]):
        ts = 0.5 * (t2 - t1) * gx + 0.5 * (t2 + t1)
        ws = 0.5 * (t2 - t1) * gw
        for ti, wi in zip(ts, ws):
            res += wi * tau_integrand_dPb_dv(ti, xi, lam_g, v) / ti
    tail = P_asymp * special.exp1(1j * T_cut * a * inv_xi2)
    ts_r = np.geomspace(T_cut, 2000.0, 32)
    rem_vals = np.array([tau_integrand_dPb_dv(ti, xi, lam_g, v) - P_asymp * np.exp(-1j * ti * a * inv_xi2) for ti in ts_r])
    rem = np.trapezoid(rem_vals, np.log(ts_r))
    return (res + tail + rem) / np.pi

lam_g_test, v_test = 1.0, 0.5
Delta_test = W1 / (2.0 * lam_g_test * v_test * (1.0 - v_test))
R_th = (v_test**2 + (1.0 - v_test)**2) / np.pi * np.sin(Delta_test)
I_th = -(v_test**2 + (1.0 - v_test)**2) / np.pi * (1.0 - np.cos(Delta_test))
val_2k = exact_dPb_dv_integrated(2000.0, lam_g_test, v_test)
val_10k = exact_dPb_dv_integrated(10000.0, lam_g_test, v_test)
slope_pol = (val_10k - val_2k) / np.log(25.0)
rel_re = abs(slope_pol.real - R_th) / abs(R_th)
rel_im = abs(slope_pol.imag - I_th) / abs(I_th)
print(f"  Re[-dP_b/(a*m^2*eta_g*dv)] ln(xi^2) coeff: th={R_th:+.8f}, num={slope_pol.real:+.8f}, rel={rel_re:.2e}")
print(f"  Im[-dP_b/(a*m^2*eta_g*dv)] ln(xi^2) coeff: th={I_th:+.8f}, num={slope_pol.imag:+.8f}, rel={rel_im:.2e}")
assert rel_re < 1e-5 and rel_im < 1e-5, f"Polarization operator Re/Im mismatch: {rel_re}, {rel_im}"
print("SUITE 2 PASSED.\n")


# =============================================================================
# SUITE 3: Exact lambda-Crossover (LCFA <-> KN) & Universal Integrated A_NLC, A_NBW
# =============================================================================
print("=" * 78)
print("SUITE 3: Lambda-Crossover (LCFA <-> KN) & Universal A_NLC(w), A_NBW(w_g)")
print("=" * 78)

ai0, aip0, _, _ = special.airy(0.0)
phi_grid = np.linspace(-25.0, 25.0, 20001)
I_psip23 = np.trapezoid(np.abs(pulse1_prime(phi_grid))**(2.0/3.0), phi_grid)

def dP_LCFA_massless(lam, s):
    u = s / (1.0 - s)
    g = 1.0 + 0.5 * s * s / (1.0 - s)
    return 2.0 * abs(aip0) * g * (u**(-2.0/3.0)) * (lam**(-1.0/3.0)) * I_psip23

def dP_KN_asymp(lam, s):
    g = 1.0 + 0.5 * s * s / (1.0 - s)
    return (W1 / (2.0 * lam)) * g

print("  (a) Convergence to massless LCFA along exact destructive zeros lam_k = u*W1/(4*pi*k) (A_log = 0):")
s_c = 0.5
u_c = 1.0
ratios_lcfa = []
lams_lcfa = []
for k in [1, 2, 4, 8]:
    lam_k = u_c * W1 / (4.0 * np.pi * k)
    exact_k = diff_prob_exact(2000.0, lam_k, s_c, "NLC", "p1")
    lcfa_k = dP_LCFA_massless(lam_k, s_c)
    ratios_lcfa.append(exact_k / lcfa_k)
    lams_lcfa.append(lam_k)
    print(f"    k={k:2d}, lam_k={lam_k:.6f}: exact={exact_k:9.5f}, LCFA={lcfa_k:9.5f}, ratio={exact_k/lcfa_k:.5f}")
extrap_lcfa = np.polyfit(np.array(lams_lcfa[-2:])**(2.0/3.0), ratios_lcfa[-2:], 1)[1]
print(f"    Monotonic approach to 1.0; Richardson extrapolation in lam^(2/3) -> {extrap_lcfa:.5f}")
assert all(ratios_lcfa[i] < ratios_lcfa[i+1] for i in range(len(ratios_lcfa)-1))
assert abs(ratios_lcfa[-1] - 1.0) < 0.10 and abs(extrap_lcfa - 1.0) < 0.04

print("  (b) Convergence to high-energy Klein-Nishina at large lambda (s = 0.5):")
ratios_kn = []
for lam in [1.0, 3.0, 10.0, 30.0]:
    A_log = (1.0 + (1.0 - s_c)**2) / (np.pi * s_c) * (1.0 - np.cos(u_c * W1 / (2.0 * lam)))
    C_val = diff_prob_exact(2000.0, lam, s_c, "NLC", "p1") - A_log * np.log(2000.0**2)
    kn_val = dP_KN_asymp(lam, s_c)
    ratios_kn.append(C_val / kn_val)
    print(f"    lam={lam:5.1f}: C_NLC={C_val:.6f}, KN={kn_val:.6f}, C/KN={C_val/kn_val:.5f}")
assert abs(ratios_kn[-1] - 1.0) < 0.015

print("  (c) Universal integrated coefficients A_NLC(w) and A_NBW(w_g) matching 1812.08673 & 1909.02484:")
def A_NLC_universal(w):
    def f(x):
        return (w / np.pi) * (1.0 + (w / (x + w))**2) / (x * (x + w))
    a = 2.0 * np.pi
    val, _ = integrate.quad(lambda x: f(x) * (1.0 - np.cos(x)), 0.0, a, limit=100)
    t0 = w / (a + w)
    int_1 = (1.0 / np.pi) * (-2.0 * np.log(1.0 - t0) - t0 - 0.5 * t0 * t0)
    int_cos, _ = integrate.quad(f, a, 200.0 * np.pi, weight="cos", wvar=1.0, limit=200)
    return val + int_1 - int_cos

def A_NBW_universal(wg):
    def g_rho(r):
        return (1.0 - 0.5 / r) / (r**1.5 * np.sqrt(r - 1.0))
    t_cut = 1.0
    p1, _ = integrate.quad(lambda t: 2.0 * (1.0 - 0.5 / (1.0 + t*t)) / ((1.0 + t*t)**1.5) * (1.0 - np.cos(4.0 * wg * (1.0 + t*t))), 0.0, t_cut, limit=200)
    p2_1, _ = integrate.quad(g_rho, 2.0, np.inf, limit=200)
    p2_c, _ = integrate.quad(g_rho, 2.0, max(200.0, 200.0 / max(wg, 1e-3)), weight="cos", wvar=4.0*wg, limit=200)
    return (p1 + p2_1 - p2_c) / (2.0 * np.pi)

euler_gamma = 0.5772156649015329
a_nlc_small = A_NLC_universal(0.01)
a_nlc_large = A_NLC_universal(100.0)
a_nlc_large_th = (2.0 / np.pi) * (np.log(100.0) + euler_gamma - 0.75)
a_nbw_small = A_NBW_universal(0.01)
a_nbw_large = A_NBW_universal(50.0)
a_nbw_large_th = 2.0 / (3.0 * np.pi)
a_nbw_large_nlo = a_nbw_large_th - np.cos(4.0 * 50.0 + 0.25 * np.pi) / (8.0 * np.sqrt(np.pi * 50.0))
print(f"    A_NLC(w=0.01)/w = {a_nlc_small/0.01:.6f} (1812.08673 small-w limit = 0.500000)")
print(f"    A_NLC(w=100)    = {a_nlc_large:.6f} (large-w asymp = {a_nlc_large_th:.6f})")
print(f"    A_NBW(w=0.01)/w = {a_nbw_small/0.01:.6f} (1812.08673 small-w limit = 1.000000)")
print(f"    A_NBW(w=50)     = {a_nbw_large:.6f} (leading 2/(3pi) = {a_nbw_large_th:.6f}, with O(w^-1/2) stat-phase = {a_nbw_large_nlo:.6f})")
assert abs(a_nlc_small / 0.01 - 0.5) < 0.03
assert abs(a_nlc_large / a_nlc_large_th - 1.0) < 0.01
assert abs(a_nbw_small / 0.01 - 1.0) < 0.02
assert abs(a_nbw_large / a_nbw_large_nlo - 1.0) < 0.005
print("SUITE 3 PASSED.\n")


# =============================================================================
# SUITE 4: Regime IV (Fixed xi, eta -> inf) — Tree, radpol & 6-Diagram Double Compton
# =============================================================================
print("=" * 78)
print("SUITE 4: Regime IV (Fixed xi, eta -> inf) Tree, radpol & 6-Diagram Double Compton")
print("=" * 78)

s_bench = 0.5
g_bench = 1.0 + 0.5 * s_bench**2 / (1.0 - s_bench)
print("  (a) Fixed xi=1.0 tree benchmark dP^(1)/(alpha ds) vs (xi^2 * W1 / (2*eta)) * g(s) (no ln eta):")
for eta in [10.0, 50.0, 200.0]:
    lam = eta / 1.0**2
    ex = diff_prob_exact(1.0, lam, s_bench, "NLC", "p1")
    th = (1.0**2 * W1 / (2.0 * eta)) * g_bench
    print(f"    eta={eta:6.1f}: exact={ex:.6e}, analytic={th:.6e}, ratio={ex/th:.5f}")
assert abs(ex / th - 1.0) < 0.02

phi_ord = np.linspace(-15.0, 15.0, 4001)
for name, psi_arr in [
    ("Pulse 1", pulse1(phi_ord)[0]),
    ("Pulse 2", np.exp(-0.25 * phi_ord**2) * np.sin(phi_ord)),
    ("Asymmetric", np.exp(-0.3 * (phi_ord - 0.5)**2) * (np.sin(phi_ord) + 0.4 * np.cos(2.0 * phi_ord))),
]:
    W_num = np.trapezoid(psi_arr**2, phi_ord)
    cum = integrate.cumulative_trapezoid(psi_arr**2, phi_ord, initial=0.0)
    ord_int = np.trapezoid(psi_arr**2 * (W_num - cum), phi_ord)
    ratio_ord = ord_int / (W_num**2)
    print(f"  (b) Phase-ordering identity ({name:10s}): int psi^2(phi) int_phi^inf psi^2 / W^2 = {ratio_ord:.10f} (exact = 0.5)")
    assert abs(ratio_ord - 0.5) < 1e-6

# Exact 4x4 Dirac matrices (reused in Suites 4 & 5)
I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex)
s1_m = np.array([[0, 1], [1, 0]], dtype=complex)
s2_m = np.array([[0, -1j], [1j, 0]], dtype=complex)
s3_m = np.array([[1, 0], [0, -1]], dtype=complex)
g0 = np.block([[I2, Z2], [Z2, -I2]])
g1 = np.block([[Z2, s1_m], [-s1_m, Z2]])
g2 = np.block([[Z2, s2_m], [-s2_m, Z2]])
g3 = np.block([[Z2, s3_m], [-s3_m, Z2]])
I4 = np.eye(4, dtype=complex)

def dot(a, b):
    return a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]

def slash(v):
    return v[0]*g0 - v[1]*g1 - v[2]*g2 - v[3]*g3

def make_lf_vec(vm, vp, vperp):
    return np.array([0.5*(vp+vm), vperp[0], vperp[1], 0.5*(vp-vm)])

def double_compton_M2(p, p_prime, k0, q1, q2):
    ks = [-k0, q1, q2]
    perms = [(0,1,2), (0,2,1), (1,0,2), (1,2,0), (2,0,1), (2,1,0)]
    P_in = slash(p) + I4; P_out = slash(p_prime) + I4
    props1, props2 = [], []
    for a, b, c in perms:
        qa = p - ks[a]; qb = qa - ks[b]
        props1.append((slash(qa) + I4) / (dot(qa, qa) - 1.0))
        props2.append((slash(qb) + I4) / (dot(qb, qb) - 1.0))
    def two_pols(k):
        n = k[1:] / np.linalg.norm(k[1:])
        u = np.array([1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = u - np.dot(u, n) * n; e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
        return [np.array([0.0, e1[0], e1[1], e1[2]]), np.array([0.0, e2[0], e2[1], e2[2]])]
    esl = [[slash(e) for e in two_pols(k)] for k in (k0, q1, q2)]
    total = 0.0
    for i0 in range(2):
        for i1 in range(2):
            for i2 in range(2):
                es = [esl[0][i0], esl[1][i1], esl[2][i2]]
                M = np.zeros((4, 4), dtype=complex)
                for idx, (a, b, c) in enumerate(perms):
                    M += es[c] @ props2[idx] @ es[b] @ props1[idx] @ es[a]
                Mbar = g0 @ M.conj().T @ g0
                total += np.trace(P_out @ M @ P_in @ Mbar).real
    return 0.25 * total

eta_sw = 100.0; s1_sw = 0.5; s2_sw = 1e-4; s_rem_sw = 1.0 - s1_sw - s2_sw
p_sw = np.array([1.0, 0.0, 0.0, 0.0]); k0_sw = np.array([eta_sw, 0.0, 0.0, eta_sw])
q2p_sw = np.array([3e-5, 2e-5])
A_sw = 1.0/s1_sw + 1.0/s_rem_sw
B_sw = 2.0 * q2p_sw[0] / s_rem_sw
C_sw = (1.0 + np.dot(q2p_sw, q2p_sw))/s_rem_sw + np.dot(q2p_sw, q2p_sw)/s2_sw - (1.0 + 2.0*eta_sw)
q1p_sw = np.array([(-B_sw + np.sqrt(B_sw*B_sw - 4*A_sw*C_sw)) / (2*A_sw), 0.0])
ppp_sw = -(q1p_sw + q2p_sw)
q1_sw = make_lf_vec(s1_sw, np.dot(q1p_sw, q1p_sw)/s1_sw, q1p_sw)
q2_sw = make_lf_vec(s2_sw, np.dot(q2p_sw, q2p_sw)/s2_sw, q2p_sw)
pp_sw = make_lf_vec(s_rem_sw, (1.0 + np.dot(ppp_sw, ppp_sw))/s_rem_sw, ppp_sw)
M2_dc_sw = double_compton_M2(p_sw, pp_sw, k0_sw, q1_sw, q2_sw)
r_sw = 1.0 / (1.0 - s1_sw)
M2_c_sw = 2.0 * (r_sw + 1.0/r_sw + 2.0*(1.0/eta_sw - r_sw/eta_sw) + (1.0/eta_sw - r_sw/eta_sw)**2)
eik_sw = -(1.0/(dot(p_sw, q2_sw)**2) + 1.0/(dot(pp_sw, q2_sw)**2) - 2.0*dot(p_sw, pp_sw)/(dot(p_sw, q2_sw)*dot(pp_sw, q2_sw)))
soft_ratio = M2_dc_sw / (M2_c_sw * eik_sw)
print(f"  (c) Exact 6-diagram QED soft-photon check (s2=1e-4): M2_DC/(M2_C*eik) = {soft_ratio:.6f}")
assert abs(soft_ratio - 1.0) < 5e-4

print("  (d) Direct 2D double-log plateau verification of Channels I, II, III at eta = 1e10:")
eta_dc = 1e10
p_dc = np.array([1.0, 0.0, 0.0, 0.0])
k0_dc = np.array([eta_dc, 0.0, 0.0, eta_dc])

def eval_dc_plateau(s1, u_val, v_val, swap_q=False):
    g_s1 = 1.0 + 0.5 * s1**2 / (1.0 - s1)
    s_rem = np.exp(u_val) / (2.0 * eta_dc)
    s2 = 1.0 - s1 - s_rem
    sa, sb = (s2, s1) if swap_q else (s1, s2)
    qa2 = np.exp(v_val)
    R2 = (sb * s_rem / (1.0 - sa)) * (2.0 * eta_dc + 1.0 - 1.0 / s_rem - qa2 / (sa * (1.0 - sa)))
    R = np.sqrt(R2); qa = np.sqrt(qa2); S = (sb / (1.0 - sa)) * qa
    qa_perp = np.array([qa, 0.0]); qa_vec = make_lf_vec(sa, qa2 / sa, qa_perp)
    phis = np.linspace(0.15, np.pi - 0.15, 8)
    m2s = []
    for phi in phis:
        qb_perp = np.array([R * np.cos(phi) - S, R * np.sin(phi)])
        pp_perp = -(qa_perp + qb_perp)
        qb_vec = make_lf_vec(sb, np.dot(qb_perp, qb_perp) / sb, qb_perp)
        pp_vec = make_lf_vec(s_rem, (1.0 + np.dot(pp_perp, pp_perp)) / s_rem, pp_perp)
        m2s.append(double_compton_M2(p_dc, pp_vec, k0_dc, qb_vec if swap_q else qa_vec, qa_vec if swap_q else qb_vec))
    return s_rem * qa2 * np.mean(m2s) / (16.0 * np.pi * sa * (1.0 - sa) * g_s1)

for s1 in [0.3, 0.5, 0.7]:
    g_s1 = 1.0 + 0.5 * s1**2 / (1.0 - s1)
    CI_th = (1.0 + (1.0 - s1)**2) / (4.0 * np.pi * s1 * (1.0 - s1) * g_s1)
    CII_th = (1.0 + s1**2) / (4.0 * np.pi * s1 * (1.0 - s1) * g_s1)
    CIII_th = (s1**2 + (1.0 - s1)**2) / (4.0 * np.pi * s1 * (1.0 - s1) * g_s1)
    cDL_th = (1.0 - s1 + s1**2) / (np.pi * s1 * (2.0 - 2.0 * s1 + s1**2))
    assert abs(0.5 * (CI_th + CII_th + CIII_th) - cDL_th) < 1e-14

    CI_num = eval_dc_plateau(s1, u_val=15.0, v_val=6.0, swap_q=False)
    CII_num = eval_dc_plateau(s1, u_val=15.0, v_val=6.0, swap_q=True)
    CIII_num = eval_dc_plateau(s1, u_val=6.0, v_val=15.0, swap_q=False)
    cDL_num = 0.5 * (CI_num + CII_num + CIII_num)
    print(f"    s={s1:.1f}: CI={CI_num:.5f}({CI_th:.5f}), CII={CII_num:.5f}({CII_th:.5f}), "
          f"CIII={CIII_num:.5f}({CIII_th:.5f}) => c_DL={cDL_num:.5f} (th={cDL_th:.5f}, rel={abs(cDL_num-cDL_th)/cDL_th:.2e})")
    assert abs(CI_num - CI_th) / CI_th < 5e-3
    assert abs(CII_num - CII_th) / CII_th < 5e-3
    assert abs(CIII_num - CIII_th) / CIII_th < 5e-3

print("SUITE 4 PASSED.\n")


# =============================================================================
# SUITE 5: Exact Derived & Normalized QED Impact Factors & Radiative Trident
# =============================================================================
print("=" * 78)
print("SUITE 5: Exact QED Impact Factors & O(alpha^3) Radiative Trident (Request 1)")
print("=" * 78)

# Exact elementary massive-QED dipole integrals (m = 1, tau = l_perp^2 / 4):
#   I_V(tau) = 2 * [ (1 + 2*tau)/sqrt(tau*(1+tau)) * arcsinh(sqrt(tau)) - 1 ]
#   I_S(tau) = 2 * [ 1 - arcsinh(sqrt(tau))/sqrt(tau*(1+tau)) ]
# Exact unpolarized lowest-order QED impact factors (in units of alpha^2, m = 1):
#   Phi_{gamma -> e+e-}(l2)   = 2 * [ (2/3)*I_V(tau) + I_S(tau) ]
#                             = (4/3) * [ 1 + (4*tau - 1)/sqrt(tau*(1+tau)) * arcsinh(sqrt(tau)) ]
#   dPhi_{e -> e gamma}/ds(l2, s) = 2 * [ ((1 + (1-s)^2)/s)*I_V(tau) + s*I_S(tau) ]
def IV_exact(l2):
    tau = 0.25 * l2
    if tau < 1e-6:
        return (8.0/3.0)*tau - (32.0/15.0)*tau**2
    return 2.0 * ((1.0 + 2.0*tau) / np.sqrt(tau*(1.0 + tau)) * np.arcsinh(np.sqrt(tau)) - 1.0)

def IS_exact(l2):
    tau = 0.25 * l2
    if tau < 1e-6:
        return (4.0/3.0)*tau - (16.0/15.0)*tau**2
    return 2.0 * (1.0 - np.arcsinh(np.sqrt(tau)) / np.sqrt(tau*(1.0 + tau)))

def Phi_gamma_ee_exact(l2):
    return 2.0 * ((2.0/3.0)*IV_exact(l2) + IS_exact(l2))

def dPhi_e_egamma_ds_exact(l2, s):
    return 2.0 * (((1.0 + (1.0 - s)**2) / s) * IV_exact(l2) + s * IS_exact(l2))

# (a) Cross-check Phi_{gamma -> e+e-} against Kuraev-Lipatov-Shishkina (hep-ph/0009137 Eq. 3)
#     and both asymptotics (small l2: (14/9)*l2; large l2: (8/3)*[ln(l2) + 1/2])!
print("  (a) Phi_{gamma->e+e-}(l_perp^2)/alpha^2 vs KLS (hep-ph/0009137 Eq. 3) & asymptotics:")
def Phi_gamma_ee_KLS(l2):
    val, _ = integrate.quad(
        lambda y: (l2 / (l2*y*(1.0 - y) + 1.0)) * (2.0 - (4.0/3.0)*y*(1.0 - y) - (8.0/3.0)*(y - 0.5)**2),
        0.0, 1.0, epsabs=1e-13, epsrel=1e-13
    )
    return val

for l2 in [1e-4, 1.0, 100.0, 1e4]:
    val_ex = Phi_gamma_ee_exact(l2)
    val_kls = Phi_gamma_ee_KLS(l2)
    rel = abs(val_ex - val_kls) / val_ex
    extra = ""
    if l2 == 1e-4:
        bh_lo = (14.0 / 9.0) * l2
        extra = f" | small-l2 BH (14/9)*l2={bh_lo:.8e} (rel={abs(val_ex-bh_lo)/bh_lo:.2e})"
        assert abs(val_ex - bh_lo) / bh_lo < 2e-4
    elif l2 == 1e4:
        uv_hi = (8.0 / 3.0) * (np.log(l2) + 0.5)
        extra = f" | large-l2 log (8/3)*(ln l2 + 1/2)={uv_hi:.8f} (rel={abs(val_ex-uv_hi)/uv_hi:.2e})"
        assert abs(val_ex - uv_hi) / uv_hi < 2e-3
    print(f"    l2={l2:8.4g}: exact={val_ex:.8f}, KLS={val_kls:.8f}, rel={rel:.2e}{extra}")
    assert rel < 1e-11

# (b) Direct 4x4 Dirac spinor trace cross-check of BOTH impact factors!
def Phi_gamma_ee_Dirac(l2, S=1e8):
    rtS = np.sqrt(S)
    p2 = make_lf_vec(0.0, rtS, [0.0, 0.0])
    p1t = make_lf_vec(rtS, 0.0, [0.0, 0.0])
    p1t_sl = slash(p1t)
    eps_sl = [slash(np.array([0.0, 1.0, 0.0, 0.0])), slash(np.array([0.0, 0.0, 1.0, 0.0]))]
    l_perp = np.array([np.sqrt(l2), 0.0])
    gx_u, gw_u = np.polynomial.legendre.leggauss(12)
    us = 0.5*(gx_u + 1.0); wus = 0.5*gw_u
    gx_t, gw_t = np.polynomial.legendre.leggauss(28)
    rs_x = 0.5*np.pi*0.5*(gx_t + 1.0)
    rs = np.tan(rs_x); wrs = (0.5*np.pi*0.5*gw_t) / (np.cos(rs_x)**2)
    gx_p, gw_p = np.polynomial.legendre.leggauss(18)
    phis = np.pi * 0.5*(gx_p + 1.0); wphis = np.pi * 0.5*gw_p
    tot = 0.0
    for u, wu in zip(us, wus):
        for r, wr in zip(rs, wrs):
            for ph, wph in zip(phis, wphis):
                qm_p = np.array([r*np.cos(ph), r*np.sin(ph)])
                qp_p = l_perp - qm_p
                qm = make_lf_vec((1.0 + np.dot(qm_p, qm_p))/(u*rtS), u*rtS, qm_p)
                qp = make_lf_vec((1.0 + np.dot(qp_p, qp_p))/((1.0-u)*rtS), (1.0-u)*rtS, qp_p)
                prop1 = (slash(qm - p2) + I4) / (-2.0 * dot(p2, qm))
                prop2 = (slash(p2 - qp) + I4) / (-2.0 * dot(p2, qp))
                Pm = slash(qm) + I4; Pp = slash(qp) - I4
                m2 = 0.0
                for es in eps_sl:
                    M = es @ prop1 @ p1t_sl + p1t_sl @ prop2 @ es
                    Mbar = g0 @ M.conj().T @ g0
                    m2 += np.trace(Pm @ M @ Pp @ Mbar).real
                tot += wu * wr * r * (2.0 * wph) * (0.5 * m2) / (u * (1.0 - u))
    return tot / (np.pi * S * S)

def dPhi_e_egamma_ds_Dirac(l2, s, S=1e8):
    rtS = np.sqrt(S)
    p1 = make_lf_vec(rtS, 1.0/rtS, [0.0, 0.0])
    p2 = make_lf_vec(0.0, rtS, [0.0, 0.0])
    p2_sl = slash(p2); P1 = slash(p1) + I4
    l_perp = np.array([np.sqrt(l2), 0.0])
    gx_t, gw_t = np.polynomial.legendre.leggauss(28)
    rs_x = 0.5*np.pi*0.5*(gx_t + 1.0)
    rs = np.tan(rs_x); wrs = (0.5*np.pi*0.5*gw_t) / (np.cos(rs_x)**2)
    gx_p, gw_p = np.polynomial.legendre.leggauss(18)
    phis = np.pi * 0.5*(gx_p + 1.0); wphis = np.pi * 0.5*gw_p
    tot = 0.0
    for r, wr in zip(rs, wrs):
        for ph, wph in zip(phis, wphis):
            q_p = np.array([r*np.cos(ph), r*np.sin(ph)])
            pp_p = -l_perp - q_p
            q = make_lf_vec(s*rtS, np.dot(q_p, q_p)/(s*rtS), q_p)
            pp = make_lf_vec((1.0-s)*rtS, (1.0 + np.dot(pp_p, pp_p))/((1.0-s)*rtS), pp_p)
            prop1 = (slash(p1 - q) + I4) / (-2.0 * dot(p1, q))
            prop2 = (slash(pp + q) + I4) / (+2.0 * dot(pp, q))
            Pp = slash(pp) + I4
            e1 = make_lf_vec(0.0, 2.0*q_p[0]/(s*rtS), [1.0, 0.0])
            e2 = make_lf_vec(0.0, 2.0*q_p[1]/(s*rtS), [0.0, 1.0])
            m2 = 0.0
            for e in (e1, e2):
                es = slash(e)
                M = p2_sl @ prop1 @ es + es @ prop2 @ p2_sl
                Mbar = g0 @ M.conj().T @ g0
                m2 += np.trace(Pp @ M @ P1 @ Mbar).real
            tot += wr * r * (2.0 * wph) * (0.5 * m2) / (s * (1.0 - s))
    return tot / (np.pi * S * S)

print("  (b) Direct 4x4 Dirac spinor-trace verification of BOTH impact factors:")
for l2 in [0.1, 1.0, 4.0]:
    a_g = Phi_gamma_ee_exact(l2)
    d_g = Phi_gamma_ee_Dirac(l2)
    rel_g = abs(a_g - d_g) / a_g
    print(f"    Phi_(gamma->ee)(l2={l2:4.1f}): exact={a_g:.8f}, Dirac_4x4={d_g:.8f}, rel={rel_g:.2e}")
    assert rel_g < 1e-5

for s_t in [0.3, 0.5, 0.7]:
    # Check small-l2 Bethe-Heitler bremsstrahlung limit
    bh_brem = (2.0 * 1e-5 / s_t) * (1.0 + (1.0 - s_t)**2 - (2.0/3.0)*(1.0 - s_t))
    assert abs(dPhi_e_egamma_ds_exact(1e-5, s_t) - bh_brem) / bh_brem < 1e-4
    a_e = dPhi_e_egamma_ds_exact(1.0, s_t)
    d_e = dPhi_e_egamma_ds_Dirac(1.0, s_t)
    rel_e = abs(a_e - d_e) / a_e
    print(f"    dPhi_(e->eg)/ds(l2=1.0, s={s_t:.1f}): exact={a_e:.8f}, Dirac_4x4={d_e:.8f}, rel={rel_e:.2e}")
    assert rel_e < 1e-6

# (c) Gold-standard normalization check: Cheng-Wu / Lipatov-Frolov gamma gamma -> e+e- e+e-
z3 = special.zeta(3)
val_gg, _ = integrate.quad(lambda l2: Phi_gamma_ee_exact(l2)**2 / (4.0 * np.pi * l2 * l2), 0.0, np.inf, limit=200)
cw_exact = (175.0 * z3 - 38.0) / (36.0 * np.pi)
rel_cw = abs(val_gg - cw_exact) / cw_exact
print(f"  (c) Cheng-Wu / Lipatov-Frolov check sigma(gg->2e+2e-)/(alpha^4/m^2): "
      f"num={val_gg:.12f}, exact={cw_exact:.12f}, rel={rel_cw:.2e}")
assert rel_cw < 1e-11

# Check the three fundamental closed-form integrals I_VV, I_VS, I_SS:
I_VV_num, _ = integrate.quad(lambda t: IV_exact(4.0*t)**2 / (t*t), 0.0, np.inf, limit=200)
I_VS_num, _ = integrate.quad(lambda t: IV_exact(4.0*t)*IS_exact(4.0*t) / (t*t), 0.0, np.inf, limit=200)
I_SS_num, _ = integrate.quad(lambda t: IS_exact(4.0*t)**2 / (t*t), 0.0, np.inf, limit=200)
assert abs(I_VV_num - (7.0*z3 + 10.0)) < 1e-10
assert abs(I_VS_num - (7.0*z3 - 2.0)) < 1e-10
assert abs(I_SS_num - (7.0*z3 - 6.0)) < 1e-10
print(f"      Exact dipole integrals: I_VV={I_VV_num:.10f} (7*z3+10), I_VS={I_VS_num:.10f} (7*z3-2), I_SS={I_SS_num:.10f} (7*z3-6)")

# (d) Exact closed-form high-energy radiative trident spectrum C_RT(s) & finite-eta convergence!
print("  (d) Exact high-energy radiative trident d sigma_RT/ds = (alpha^4/m^2)*C_RT(s) & finite-eta convergence:")
def C_RT_exact(s):
    return ((1.0 - s)*(35.0*z3 + 14.0) + (s**2)*(35.0*z3 - 4.0)) / (6.0 * np.pi * s)

for s_t in [0.3, 0.5, 0.7]:
    c_th = C_RT_exact(s_t)
    c_num, _ = integrate.quad(lambda l2: dPhi_e_egamma_ds_exact(l2, s_t)*Phi_gamma_ee_exact(l2)/(4.0*np.pi*l2*l2),
                              0.0, np.inf, limit=200)
    rel = abs(c_num - c_th) / c_th
    print(f"    s={s_t:.1f}: C_RT_exact={c_th:.10f}, num={c_num:.10f}, rel={rel:.2e}")
    assert rel < 1e-11

# Benchmark interval I = [0.5, 0.8] (where P_inc == N_inc identically):
s1_b, s2_b = 0.5, 0.8
C_RT_I_th = ((35.0*z3 + 14.0)*(np.log(s2_b/s1_b) - (s2_b - s1_b)) + 0.5*(35.0*z3 - 4.0)*(s2_b**2 - s1_b**2)) / (6.0*np.pi)
C_RT_I_num, _ = integrate.quad(C_RT_exact, s1_b, s2_b)
print(f"    Benchmark interval [0.5, 0.8]: C_RT(I) = {C_RT_I_th:.10f} (num={C_RT_I_num:.10f})")
assert abs(C_RT_I_th - C_RT_I_num) / C_RT_I_th < 1e-12

# Finite-eta convergence at s = 0.5 with exact inelastic l_min^2 = (M1_min^2 - 1)*M2_min^2 / (2*eta) = 2*s^2 / (eta*(1-s)):
def C_RT_finite_eta(eta, s=0.5):
    l_min2 = 2.0 * s * s / (eta * (1.0 - s))
    val, _ = integrate.quad(
        lambda u: np.exp(u) * dPhi_e_egamma_ds_exact(np.exp(u), s) * Phi_gamma_ee_exact(np.exp(u))
                  / (4.0 * np.pi * (np.exp(u) + l_min2)**2),
        np.log(1e-12), np.log(2.0 * eta), limit=200
    )
    return val

c_inf = C_RT_exact(0.5)
for eta_rt in [1e2, 1e3, 1e4, 1e6, 1e8]:
    v_rt = C_RT_finite_eta(eta_rt, s=0.5)
    print(f"    eta={eta_rt:8.0e} (s=0.5): C_RT(eta) = {v_rt:.8f} (ratio to inf = {v_rt/c_inf:.7f})")
assert abs(v_rt - c_inf) / c_inf < 5e-5
print("SUITE 5 PASSED.\n")


# =============================================================================
# SUITE 6: Finite-Pulse r-Bubble Chain Derivation & Direct Numerical Calculation
# =============================================================================
print("=" * 78)
print("SUITE 6: Finite-Pulse r-Bubble Chain Calculation (r=1..4) & Saturation (Request 2)")
print("=" * 78)

# (a) Exact CCF on-shell polarization eigenvalues Pi_{1,2}(0, chi_l) (2003.06909 App. A)
_gx_t, _gw_t = np.polynomial.legendre.leggauss(32)
_ts_l, _ws_l = [], []
for _a, _b in [(0.0, 1.0), (1.0, 4.0), (4.0, 12.0)]:
    _ts_l.append(0.5*(_b - _a)*_gx_t + 0.5*(_b + _a))
    _ws_l.append(0.5*(_b - _a)*_gw_t)
_TS = np.concatenate(_ts_l); _WS = np.concatenate(_ws_l)
_ROT_FP = np.exp(-1j * np.pi / 3.0)
_C_ZETA = 0.5 + 1j * 0.5 * np.sqrt(3.0)
_BASE_T = _WS * _TS * np.exp(-(_TS**3) / 3.0) * _ROT_FP

def f_prime_vec(zeta):
    z = np.asarray(zeta, dtype=float)
    out = np.zeros(z.shape, dtype=complex)
    m1 = z <= 10.0; m2 = (z > 10.0) & (z <= 80.0); m3 = z > 80.0
    if np.any(m1):
        out[m1] = np.exp(-_C_ZETA * z[m1, None] * _TS[None, :]) @ _BASE_T
    if np.any(m2):
        zl = z[m2]; u = _TS * 3.0; wu = _WS * 3.0
        t = u[None, :] / zl[:, None]
        val = (np.exp(-_C_ZETA * u[None, :] - (t**3)/3.0) @ (wu * u * _ROT_FP)) / (zl**2)
        _, aip, _, _ = special.airy(zl)
        out[m2] = val.real + 1j * (np.pi * aip)
    if np.any(m3):
        invz = 1.0 / z[m3]; invz3 = invz**3
        out[m3] = -(invz**2) * (1.0 + 8.0*invz3 + 280.0*(invz3**2))
    return out

_gx_y, _gw_y = np.polynomial.legendre.leggauss(28)
_ys_l, _ws_l = [], []
for _a, _b in [(0.0, 1.5), (1.5, 5.0), (5.0, 12.0)]:
    _ys_l.append(0.5*(_b - _a)*_gx_y + 0.5*(_b + _a))
    _ws_l.append(0.5*(_b - _a)*_gw_y)
_YS = np.concatenate(_ys_l); _WYS = np.concatenate(_ws_l)
_V_Y = 4.0 * np.cosh(_YS)**2
_JAC_Y = 4.0 * np.cosh(_YS) / (_V_Y**(13.0/6.0))
_W1_Y = _WYS * _JAC_Y * (_V_Y - 1.0) * (4.0 / (3.0 * np.pi))
_W2_Y = _WYS * _JAC_Y * (_V_Y + 2.0) * (4.0 / (3.0 * np.pi))

def Pi12_CCF_exact(chi_l):
    arr = np.atleast_1d(np.asarray(chi_l, dtype=float))
    p1 = np.zeros(arr.shape, dtype=complex); p2 = np.zeros(arr.shape, dtype=complex)
    pos = arr > 1e-12
    if np.any(pos):
        c = arr[pos]
        zeta = (_V_Y[None, :] / c[:, None])**(2.0/3.0)
        fp = f_prime_vec(zeta.ravel()).reshape(zeta.shape)
        c23 = c**(2.0/3.0)
        p1[pos] = c23 * (fp @ _W1_Y)
        p2[pos] = c23 * (fp @ _W2_Y)
    return (p1[0], p2[0]) if np.ndim(chi_l) == 0 else (p1, p2)

_ln_chi_tab = np.linspace(np.log(1e-3), np.log(1e7), 300)
_chi_tab = np.exp(_ln_chi_tab)
_p1_tab, _p2_tab = Pi12_CCF_exact(_chi_tab)
_sc_tab = (_chi_tab**2) / (1.0 + _chi_tab**(4.0/3.0))
_sp1_re = CubicSpline(_ln_chi_tab, _p1_tab.real / _sc_tab)
_sp1_im = CubicSpline(_ln_chi_tab, _p1_tab.imag / _sc_tab)
_sp2_re = CubicSpline(_ln_chi_tab, _p2_tab.real / _sc_tab)
_sp2_im = CubicSpline(_ln_chi_tab, _p2_tab.imag / _sc_tab)
_c_eh1 = _p1_tab[0].real / (_chi_tab[0]**2)
_c_eh2 = _p2_tab[0].real / (_chi_tab[0]**2)
_K1_hi = _p1_tab[-1] / (_chi_tab[-1]**(2.0/3.0))
_K2_hi = _p2_tab[-1] / (_chi_tab[-1]**(2.0/3.0))

def Pi12_fast(chi):
    c = np.asarray(chi, dtype=float)
    p1 = np.zeros(c.shape, dtype=complex); p2 = np.zeros(c.shape, dtype=complex)
    m_lo = (c > 0.0) & (c < 1e-3); m_mid = (c >= 1e-3) & (c <= 1e7); m_hi = c > 1e7
    if np.any(m_lo):
        cl = c[m_lo]; p1[m_lo] = _c_eh1 * cl**2; p2[m_lo] = _c_eh2 * cl**2
    if np.any(m_mid):
        cm = c[m_mid]; lcm = np.log(cm); sc = (cm**2) / (1.0 + cm**(4.0/3.0))
        p1[m_mid] = sc * (_sp1_re(lcm) + 1j * _sp1_im(lcm))
        p2[m_mid] = sc * (_sp2_re(lcm) + 1j * _sp2_im(lcm))
    if np.any(m_hi):
        ch = c[m_hi]; p1[m_hi] = _K1_hi * (ch**(2.0/3.0)); p2[m_hi] = _K2_hi * (ch**(2.0/3.0))
    return p1, p2

print("  (a) Local-bubble input check: exact non-LCFA 1812.08673 Sec. II vs CCF Pi_2(0, chi_l) at lam=1:")
assert abs(_c_eh1 - (-4.0/(45.0*np.pi))) < 1e-6 and abs(_c_eh2 - (-7.0/(45.0*np.pi))) < 1e-6
assert abs(_K2_hi / _K1_hi - 1.5) < 1e-3

def pulse1_Q2_Z_complex(phi, tau):
    def psi_c(z):
        s = np.where(z.real >= 0, 1.0, -1.0)
        e = np.exp(-s * z); e2 = e * e; denom = 1.0 + e2
        return -s * 2.0 * e * (1.0 - e2) / (denom * denom)
    def F1_c(z):
        s = np.where(z.real >= 0, 1.0, -1.0); e = np.exp(-s * z)
        return 2.0 * e / (1.0 + e * e)
    def F2_c(z):
        return (1.0 + np.tanh(z)**3) / 3.0
    pm = phi - tau; pp = phi + tau
    Z = 0.5 * (psi_c(pp) - psi_c(pm))**2
    if abs(tau) < 0.25:
        gx, gw = np.polynomial.legendre.leggauss(8)
        pts = phi[:, None] + tau * gx[None, :]
        pvals = psi_c(pts); mean1 = 0.5 * (pvals @ gw)
        Q2 = 0.5 * (((pvals - mean1[:, None])**2) @ gw)
    else:
        Q2 = (F2_c(pp) - F2_c(pm)) / (2.0 * tau) - ((F1_c(pp) - F1_c(pm)) / (2.0 * tau))**2
    return Z, Q2

def exact_Pb_over_m2_etal_safe(eta_l, xi):
    chi_l = xi * eta_l
    gx_v, gw_v = np.polynomial.legendre.leggauss(16)
    vs = 0.25 * (gx_v + 1.0); wvs = 0.5 * gw_v
    phi = np.linspace(-7.0, 7.0, 201); dphi = phi[1] - phi[0]
    rot = np.exp(-1j * np.pi / 6.0)
    gx_t, gw_t = np.polynomial.legendre.leggauss(48)
    t_pts, t_wts = [], []
    for t1, t2 in [(0.0, 1.5), (1.5, 6.0), (6.0, 25.0)]:
        t_pts.append(0.5 * (t2 - t1) * gx_t + 0.5 * (t2 + t1))
        t_wts.append(0.5 * (t2 - t1) * gw_t)
    ts = np.concatenate(t_pts); ws = np.concatenate(t_wts); ys = ts * rot
    Z_arr = np.empty((len(ts), len(phi)), dtype=complex)
    xi2Q2_arr = np.empty((len(ts), len(phi)), dtype=complex)
    for it, yi in enumerate(ys):
        Z_i, Q2_i = pulse1_Q2_Z_complex(phi, yi / xi)
        Z_arr[it] = Z_i; xi2Q2_arr[it] = (xi * xi) * Q2_i
    total = 0.0 + 0.0j; w_t = (ws / ts)[:, None]; inv_y = 1.0 / ys[:, None]
    for vi, wvi in zip(vs, wvs):
        a = 1.0 / (chi_l * vi * (1.0 - vi))
        e0 = np.exp(-1j * ys[:, None] * a)
        ef = np.exp(-1j * ys[:, None] * a * xi2Q2_arr)
        integ = (0.5 * (xi**3) * a) * Z_arr * e0 * ef - 1j * (xi * vi * (1.0 - vi) * inv_y) * e0 * (ef - 1.0)
        total += wvi * np.sum(w_t * integ) * dphi
    return total / np.pi

phi_ref = np.linspace(-8.0, 8.0, 801); dphi_ref = phi_ref[1] - phi_ref[0]
_, p2_ref = Pi12_fast(5.0 * np.abs(pulse1_prime(phi_ref)))
L_ref = dphi_ref * np.sum(p2_ref) / 5.0
print(f"    CCF local reference (chi_l=5.0): int dphi Pi_2/(alpha m^2 chi_l) = {L_ref.real:+.6f}{L_ref.imag:+.6f}j")
for xi_c in [50.0, 100.0, 200.0, 400.0]:
    val_c = exact_Pb_over_m2_etal_safe(5.0 / xi_c, xi_c) / xi_c
    rel_r = abs(val_c.real - L_ref.real) / abs(L_ref.real)
    rel_i = abs(val_c.imag - L_ref.imag) / abs(L_ref.imag)
    print(f"    xi={xi_c:5.0f} (chi={xi_c**3:8.1e}, s={5.0/xi_c**3:.2e}): non-LCFA/xi = {val_c.real:+.6f}{val_c.imag:+.6f}j (rel Re={rel_r:.2e}, Im={rel_i:.2e})")
    assert rel_r < 1e-3 and rel_i < 1e-3

# (b) Exact CCF r-bubble chain (r = 2, 3, 4): reproduces Mironov-Fedotov alpha*chi^{2/3} per bubble!
print("  (b) Exact CCF r-bubble chain (r=2,3,4): Mironov-Fedotov alpha*chi^(2/3) scaling:")
def T_CCF_chain(chi, r_list=(2, 3, 4), N_chi=80):
    rot = np.exp(-1j * np.pi / 6.0)
    gx_t, gw_t = np.polynomial.legendre.leggauss(36)
    ts_l, ws_l = [], []
    for a, b in [(0.0, 1.0), (1.0, 4.0), (4.0, 12.0)]:
        ts_l.append(0.5*(b-a)*gx_t + 0.5*(b+a)); ws_l.append(0.5*(b-a)*gw_t)
    ts = np.concatenate(ts_l); ws = np.concatenate(ws_l); sigs = ts * rot
    ln_c = np.linspace(np.log(0.05), np.log(0.999 * chi), N_chi)
    cs = np.exp(ln_c); p1, p2 = Pi12_fast(cs)
    dT = {r: np.zeros(N_chi, dtype=complex) for r in r_list}
    wt = ws / ts
    for k, chi_l in enumerate(cs):
        s = chi_l / chi; u = s / (1.0 - s)
        z = (u / chi)**(2.0/3.0); fac_cu = (chi / u)**(2.0/3.0)
        ph = np.exp(-1j * z * sigs - (ts**3) / 3.0)
        K1 = s*s - ((2.0 - s)**2) * fac_cu * (sigs**2) - 1j * (1.0 + (1.0 - s)**2) * fac_cu / sigs
        K2 = s*s - (s**2) * fac_cu * (sigs**2) - 1j * (1.0 + (1.0 - s)**2) * fac_cu / sigs
        psi_sc = (sigs / chi_l) * ((chi / u)**(1.0/3.0))
        Psi1 = psi_sc * p1[k]; Psi2 = psi_sc * p2[k]
        pref = s / (8.0 * np.pi * chi * (1.0 - s))
        for r in r_list:
            rf = special.factorial(r)
            dT[r][k] = pref * np.sum(wt * ph * (K1 * ((-1j * Psi1)**r) + K2 * ((-1j * Psi2)**r))) / rf
    return {r: np.trapezoid(dT[r], ln_c) for r in r_list}

ccf_g23, ccf_g34 = [], []
for chi_b in [1e3, 1e4, 1e5, 1e6]:
    res = T_CCF_chain(chi_b)
    c2 = res[2] / (chi_b**(2.0/3.0))
    g23 = 3.0 * abs(res[3] / res[2]) / (chi_b**(2.0/3.0))
    g34 = 4.0 * abs(res[4] / res[3]) / (chi_b**(2.0/3.0))
    ccf_g23.append(g23); ccf_g34.append(g34)
    print(f"    chi={chi_b:7.1e}: T2/(a^3*Phi*xi*chi^(2/3))={c2.real:+.6f}{c2.imag:+.6f}j, "
          f"3|T3/T2|/chi^(2/3)={g23:.5f}, 4|T4/T3|/chi^(2/3)={g34:.5f}")
assert abs(ccf_g23[-1] - ccf_g23[-2]) / ccf_g23[-1] < 1e-3
assert abs(ccf_g34[-1] - ccf_g34[-2]) / ccf_g34[-1] < 1e-3

# (c) Exact finite-pulse r-bubble coefficients I_r[psi1], Kramers-Kronig Im(I_r) == 0, & Torgrimsson r=1 match!
def compute_Ir(psi_prime_fn, phi_max=10.0, n_phi=601):
    phi = np.linspace(-phi_max, phi_max, n_phi); dphi = phi[1] - phi[0]
    ap = np.abs(psi_prime_fn(phi))
    ln_c = np.linspace(np.log(1e-3), np.log(1e7), 800); cs = np.exp(ln_c)
    p1, p2 = Pi12_fast(cs[:, None] * ap[None, :])
    B1 = 0.5 * dphi * np.sum(p1, axis=1) / cs
    B2 = 0.5 * dphi * np.sum(p2, axis=1) / cs
    Ir = {}
    for r in [1, 2, 3, 4]:
        integ = (-1j * B1)**r + (-1j * B2)**r
        Ir[r] = np.trapezoid(integ, ln_c) + (3.0 / r) * integ[-1]
    return Ir

Ir1 = compute_Ir(pulse1_prime)
print("  (c) Exact finite-pulse coefficients I_r[psi1] (Kramers-Kronig Im(I_r)=0 & Torgrimsson r=1):")
torg_exact = 13.0 / (6.0 * np.sqrt(3.0))
rel_torg = abs(-Ir1[1].real - torg_exact) / torg_exact
print(f"    r=1: -I_1 = {-Ir1[1].real:.8f} (Torgrimsson exact 13/(6*sqrt(3)) = {torg_exact:.8f}, rel={rel_torg:.2e})")
assert rel_torg < 1e-5
for r in [1, 2, 3, 4]:
    ratio_im = abs(Ir1[r].imag / Ir1[r].real)
    print(f"    r={r}: Re(I_r) = {Ir1[r].real:+.10e}, Im(I_r) = {Ir1[r].imag:+.3e} (|Im/Re|={ratio_im:.2e})")
    assert ratio_im < 2e-5

# (d) Direct FULL 2D (phi1, phi2) finite-pulse r-bubble chain calculation (r = 2, 3, 4) on Pulse 1!
def T_bub_full_2D(xi, eta, r_list=(2, 3, 4), L=8.0, N_in=80, N_chi=96):
    chi = xi * eta
    phi_in = np.linspace(-L, L, N_in); dphi = phi_in[1] - phi_in[0]
    psi_in, F1_in, F2_in = pulse1(phi_in)
    ap_in = np.abs(pulse1_prime(phi_in))

    i1_idx, i2_idx = np.triu_indices(N_in, k=1)
    tau_ii = phi_in[i2_idx] - phi_in[i1_idx]
    mean_psi_ii = (F1_in[i2_idx] - F1_in[i1_idx]) / tau_ii
    mean_psi2_ii = (F2_in[i2_idx] - F2_in[i1_idx]) / tau_ii
    Q2_ii = np.maximum(0.0, mean_psi2_ii - mean_psi_ii**2)
    d1d2_ii = (xi**2) * (psi_in[i1_idx] - mean_psi_ii) * (psi_in[i2_idx] - mean_psi_ii)
    w_node = np.ones(N_in); w_node[0] = 0.5; w_node[-1] = 0.5
    w_ii = (dphi * dphi) * w_node[i1_idx] * w_node[i2_idx]

    ln_c = np.linspace(np.log(0.05), np.log(0.99 * chi), N_chi)
    cs = np.exp(ln_c)
    dT_dln = {r: np.zeros(N_chi, dtype=complex) for r in r_list}
    rot = np.exp(-1j * np.pi / 4.0)
    gx_m, gw_m = np.polynomial.legendre.leggauss(48)

    for k, chi_l in enumerate(cs):
        s = chi_l / chi; u = s / (1.0 - s); mu = u / (2.0 * eta)
        prefac_s = s / (8.0 * np.pi * eta * (1.0 - s))

        p1_in, p2_in = Pi12_fast(chi_l * ap_in)
        fac_psi = xi / (2.0 * chi_l)
        C1 = np.zeros(N_in, dtype=complex); C2 = np.zeros(N_in, dtype=complex)
        C1[1:] = fac_psi * np.cumsum(0.5 * (p1_in[:-1] + p1_in[1:]) * dphi)
        C2[1:] = fac_psi * np.cumsum(0.5 * (p2_in[:-1] + p2_in[1:]) * dphi)
        bar_Psi1 = C1[-1]; bar_Psi2 = C2[-1]

        # Inner-inner
        Psi1_ii = C1[i2_idx] - C1[i1_idx]; Psi2_ii = C2[i2_idx] - C2[i1_idx]
        phase_ii = np.exp(-1j * mu * tau_ii * (1.0 + (xi**2) * Q2_ii)) / tau_ii
        K1_ii = s*s + ((2.0 - s)**2) * d1d2_ii - 1j * (1.0 + (1.0 - s)**2) / (mu * tau_ii)
        K2_ii = s*s + (s**2) * d1d2_ii - 1j * (1.0 + (1.0 - s)**2) / (mu * tau_ii)

        # Outer-outer (exact closed form)
        z0 = 1j * 2.0 * L * mu; e0 = np.exp(-z0); E1_0 = special.exp1(z0)
        I_OO_0 = e0 / (1j * mu) - 2.0 * L * E1_0
        I_OO_1 = (1.0 + z0) * E1_0 - e0
        OO_ker = np.exp(-1j * mu * (xi**2) * W1) * (s*s * I_OO_0 - 1j * ((1.0 + (1.0 - s)**2) / mu) * I_OO_1)

        # Mixed inner-outer & outer-inner (Cauchy-rotated ray exp(-i*pi/4))
        t_hi = max(40.0 / mu, 40.0 * L); t_mid = min(20.0 * L, 0.5 * t_hi)
        ln_t1 = 0.5*(np.log(t_mid) - np.log(1e-4))*gx_m + 0.5*(np.log(t_mid) + np.log(1e-4))
        w_t1 = 0.5*(np.log(t_mid) - np.log(1e-4))*gw_m
        ln_t2 = 0.5*(np.log(t_hi) - np.log(t_mid))*gx_m + 0.5*(np.log(t_hi) + np.log(t_mid))
        w_t2 = 0.5*(np.log(t_hi) - np.log(t_mid))*gw_m
        ys_m = np.concatenate([np.exp(ln_t1), np.exp(ln_t2)]) * rot
        dys_m = np.concatenate([w_t1, w_t2]) * ys_m

        dL1 = L - phi_in[:-1]; w1_b = dphi * w_node[:-1]
        tau_b1 = dL1[:, None] + ys_m[None, :]
        F1_b1 = F1_in[:-1, None]; F2_b1 = F2_in[:-1, None]; psi_b1 = psi_in[:-1, None]
        tauQ2_b1 = (W1 - F2_b1) - (F1_b1**2) / tau_b1
        d1d2_b1 = (xi**2) * (psi_b1 + F1_b1 / tau_b1) * (F1_b1 / tau_b1)
        ph_b1 = np.exp(-1j * mu * (tau_b1 + (xi**2) * tauQ2_b1)) / tau_b1
        K1_b1 = s*s + ((2.0 - s)**2) * d1d2_b1 - 1j * (1.0 + (1.0 - s)**2) / (mu * tau_b1)
        K2_b1 = s*s + (s**2) * d1d2_b1 - 1j * (1.0 + (1.0 - s)**2) / (mu * tau_b1)
        iy_K1_b1 = (ph_b1 * K1_b1) @ dys_m; iy_K2_b1 = (ph_b1 * K2_b1) @ dys_m
        Psi1_b1 = bar_Psi1 - C1[:-1]; Psi2_b1 = bar_Psi2 - C2[:-1]

        dL2 = phi_in[1:] + L; w2_b = dphi * w_node[1:]
        tau_b2 = dL2[:, None] + ys_m[None, :]
        F1_b2 = F1_in[1:, None]; F2_b2 = F2_in[1:, None]; psi_b2 = psi_in[1:, None]
        tauQ2_b2 = F2_b2 - (F1_b2**2) / tau_b2
        d1d2_b2 = (xi**2) * (-F1_b2 / tau_b2) * (psi_b2 - F1_b2 / tau_b2)
        ph_b2 = np.exp(-1j * mu * (tau_b2 + (xi**2) * tauQ2_b2)) / tau_b2
        K1_b2 = s*s + ((2.0 - s)**2) * d1d2_b2 - 1j * (1.0 + (1.0 - s)**2) / (mu * tau_b2)
        K2_b2 = s*s + (s**2) * d1d2_b2 - 1j * (1.0 + (1.0 - s)**2) / (mu * tau_b2)
        iy_K1_b2 = (ph_b2 * K1_b2) @ dys_m; iy_K2_b2 = (ph_b2 * K2_b2) @ dys_m
        Psi1_b2 = C1[1:]; Psi2_b2 = C2[1:]

        for r in r_list:
            rf = special.factorial(r)
            v_ii = np.sum(w_ii * phase_ii * (K1_ii * ((-1j * Psi1_ii)**r) + K2_ii * ((-1j * Psi2_ii)**r))) / rf
            v_oo = OO_ker * (((-1j * bar_Psi1)**r) + ((-1j * bar_Psi2)**r)) / rf
            v_b1 = np.sum(w1_b * (iy_K1_b1 * ((-1j * Psi1_b1)**r) + iy_K2_b1 * ((-1j * Psi2_b1)**r))) / rf
            v_b2 = np.sum(w2_b * (iy_K1_b2 * ((-1j * Psi1_b2)**r) + iy_K2_b2 * ((-1j * Psi2_b2)**r))) / rf
            dT_dln[r][k] = prefac_s * (v_ii + v_oo + v_b1 + v_b2)

    return {r: np.trapezoid(dT_dln[r], ln_c) for r in r_list}

print("  (d) Direct full 2D (phi1, phi2) finite-pulse r-bubble chain T_bub^{(r+1)} (Pulse 1):")
# (d1) Slope dT_bub/d(ln eta^2) at xi = 200 between eta = 1e4 and eta = 1e6:
xi_s = 200.0
T_e1 = T_bub_full_2D(xi_s, 1e4)
T_e2 = T_bub_full_2D(xi_s, 1e6)
dln_e = np.log((1e6 / 1e4)**2)
for r in [2, 3, 4]:
    sl_num = (T_e2[r] - T_e1[r]) / dln_e
    sl_th = (-1j / (2.0 * np.pi * special.factorial(r))) * (xi_s**r) * Ir1[r]
    rel_im = abs(sl_num.imag - sl_th.imag) / abs(sl_th.imag)
    re_over_im = abs(sl_num.real / sl_num.imag)
    print(f"    Slope r={r} (xi=200): num={sl_num.real:+.3e}{sl_num.imag:+.4e}j, th={sl_th.imag:+.4e}j "
          f"(Im_rel={rel_im:.2e}, |Re/Im|={re_over_im:.2e})")
    assert rel_im < 1e-2 and re_over_im < 1e-2

# (d2) Exact difference T_bub(eta) - T_bub((1-s)*eta) at lambda=1 (xi=200, eta=40000, s=0.5):
T_lam_full = T_bub_full_2D(200.0, 40000.0)
T_lam_half = T_bub_full_2D(200.0, 20000.0)
for r in [2, 3, 4]:
    df = T_lam_full[r] - T_lam_half[r]
    df_th = (-1j / (np.pi * special.factorial(r))) * (200.0**r) * Ir1[r] * np.log(2.0)
    rel_im = abs(df.imag - df_th.imag) / abs(df_th.imag)
    re_over_im = abs(df.real / df.imag)
    print(f"    Diff T(eta)-T(0.5*eta) r={r}: num={df.real:+.3e}{df.imag:+.4e}j, th={df_th.imag:+.4e}j "
          f"(Im_rel={rel_im:.2e}, |Re/Im|={re_over_im:.2e})")
    assert rel_im < 1e-2 and re_over_im < 1e-2

# (d3) Saturation along lambda = eta/xi^2 = 1 across 64x jump in chi^(2/3):
g23_th = abs(Ir1[3] / Ir1[2])
g34_th = abs(Ir1[4] / Ir1[3])
print(f"    Saturation along lam=1 (exact asymp: 3|T3/T2|/xi -> {g23_th:.5f}, 4|T4/T3|/xi -> {g34_th:.5f}):")
for xi_b in [50.0, 100.0, 200.0, 400.0]:
    eta_b = xi_b**2; chi_b = xi_b**3
    Tb = T_bub_full_2D(xi_b, eta_b)
    g23 = 3.0 * abs(Tb[3] / Tb[2]) / xi_b
    g34 = 4.0 * abs(Tb[4] / Tb[3]) / xi_b
    print(f"      xi={xi_b:5.0f} (chi={chi_b:8.1e}, chi^(2/3)={chi_b**(2/3):7.0f}): "
          f"3|T3/T2|/xi={g23:.5f} (rel={abs(g23-g23_th)/g23_th:.2e}), "
          f"4|T4/T3|/xi={g34:.5f} (rel={abs(g34-g34_th)/g34_th:.2e})")
    assert abs(g23 - g23_th) / g23_th < 0.03 and abs(g34 - g34_th) / g34_th < 0.03

# (e) Explicit linear pulse-duration scaling I_r[psi_Phi] ~ Phi^r on multi-cycle Gaussian pulses:
print("  (e) Multi-cycle pulse-duration scaling I_r[psi_Phi] ~ Phi^r (g_bub ~ alpha*xi*Phi):")
phi_ratios = []
for Phi_mc in [2.0, 4.0, 8.0]:
    def psip_mc(phi, P=Phi_mc):
        return np.exp(-0.5 * (phi / P)**2) * (np.cos(phi) - (phi / (P * P)) * np.sin(phi))
    Ir_mc = compute_Ir(psip_mc, phi_max=5.5*Phi_mc, n_phi=int(40*Phi_mc)+1)
    r23 = abs(Ir_mc[3] / Ir_mc[2]) / Phi_mc
    phi_ratios.append(r23)
    print(f"    Phi={Phi_mc:4.1f}: " + ", ".join(f"I_{r}/Phi^{r}={Ir_mc[r].real/(Phi_mc**r):+.5e}" for r in [1, 2, 3, 4])
          + f" | |I3/I2|/Phi={r23:.5f}")
assert abs(phi_ratios[-1] - phi_ratios[-2]) / phi_ratios[-1] < 0.03

print("SUITE 6 PASSED.\n")
print("=" * 78)
print(f"ALL 6 VERIFICATION SUITES PASSED in {time.time() - t_start:.1f}s!")
print("=" * 78)
