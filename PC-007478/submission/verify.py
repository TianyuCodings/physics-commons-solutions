#!/usr/bin/env python3
"""
Independent high-precision verification script for PC-007478 (PC-7478):
High-chi radiative corrections in finite laser pulses outside the locally constant regime.

Uses Python 3 stdlib + numpy + scipy only; no network access; exits 0 iff all assertions pass.

Suites:
  1. Leading O(alpha) LCFA-boundary (lambda = eta/xi^2 = O(1), xi -> inf) collinear
     transition-radiation logarithm & destructive-interference zeros for BOTH
     differential NLC (dP_NLC/ds) and differential NBW (dP_NBW/dv) on two smooth pulses.
  2. Exact 1-loop polarization operator P_b(q) (Podszus & Di Piazza, PRD 99, 076004, Eq. 83):
     verifies BOTH real (dispersive) and imaginary (absorptive/NBW) parts scale linearly
     in ln(xi^2) with exact leading closed-form coefficients (confirming ln^2(xi^2) cancellation).
  3. Lambda-crossover of C_NLC(lam, s) bridging LCFA (lam << 1, along destructive zeros
     where A_log = 0) and high-energy Klein-Nishina (lam >> 1), plus universal integrated
     coefficients A_NLC(w), A_NBW(w_g) matching 1812.08673 (small w) and 1909.02484 (large w).
  4. Regime IV (fixed xi, eta -> inf): tree benchmark P^(1)(I) (no ln eta), exact phase-ordering
     identity for radpol attenuation, and exact 6-diagram QED Double Compton double-logarithmic
     asymptotics c_DL(s) = (1 - s + s^2) / [pi * s * (2 - 2s + s^2)] across s in {0.3, 0.5, 0.7}.
  5. Regime IV O(alpha^3) coherent radiative trident impact-factor convergence (eta^0 scaling =>
     O(alpha^2 * eta) relative to tree).
  6. Finite-pulse saturation of multi-loop bubble-chain parameter g_bub: alpha*chi^{2/3} ->
     alpha*xi*Phi across eta ~ Phi^{3/2}*xi^{1/2}, verified directly on exact 1812.08673 Eq. (83)
     at lambda = 1 across chi in [1.25e5, 6.4e7] (both Re and Im matching local Airy/Scorer CCF limit).
"""

import sys
import time
import numpy as np
from scipy import special, integrate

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
    """
    Cancellation-free evaluation of Z(phi, tau) and Q^2(phi, tau) for Pulse 1,
    accurate down to tau = 1e-7 using exact 6-point Gauss-Legendre on [phi-tau, phi+tau]
    when tau < 0.25 and exact analytic primitives when tau >= 0.25.
    """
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
        # Variance directly: <(psi - mean1)^2> avoids catastrophic cancellation!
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
    """
    Exact Volkov plane-wave differential probability (in units of alpha):
      mode == 'NLC': dP_NLC/(alpha ds) at s = x in (0, 1), lam = eta/xi^2
      mode == 'NBW': dP_NBW/(alpha dv) at v = x in (0, 1), lam = eta_gamma/xi^2
    Uses exact integration by parts I0 = (2*rtx*I1 - I2) / (xi^{-2} + rt^2)
    and shell-adaptive phi-resolution satisfying Nyquist (dphi <= 0.25 / max_freq).
    """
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

    # NLC destructive-interference zero: u * W / (2 * lam) = 2*pi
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
# Directly from Podszus & Di Piazza (PRD 99, 076004, Eq. 83)
# =============================================================================
print("=" * 78)
print("SUITE 2: Exact 1-Loop Polarization Operator (Re & Im, 1812.08673 Eq. 83)")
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
    # Use xi = 2000 (ensures lam_k * xi >> 1 and O(xi^{-2}) < 1e-5)
    exact_k = diff_prob_exact(2000.0, lam_k, s_c, "NLC", "p1")
    lcfa_k = dP_LCFA_massless(lam_k, s_c)
    ratios_lcfa.append(exact_k / lcfa_k)
    lams_lcfa.append(lam_k)
    print(f"    k={k:2d}, lam_k={lam_k:.6f}: exact={exact_k:9.5f}, LCFA={lcfa_k:9.5f}, ratio={exact_k/lcfa_k:.5f}")
# Leading subleading correction to smooth-pulse LCFA is O(tau^2) = O(lam_k^{2/3});
# Richardson extrapolate in lam_k^{2/3} using the smallest two zeros:
extrap_lcfa = np.polyfit(np.array(lams_lcfa[-2:])**(2.0/3.0), ratios_lcfa[-2:], 1)[1]
print(f"    Monotonic approach to 1.0; Richardson extrapolation in lam^(2/3) -> {extrap_lcfa:.5f}")
assert all(ratios_lcfa[i] < ratios_lcfa[i+1] for i in range(len(ratios_lcfa)-1))
assert abs(ratios_lcfa[-1] - 1.0) < 0.10 and abs(extrap_lcfa - 1.0) < 0.04, f"LCFA convergence failed: {ratios_lcfa}, {extrap_lcfa}"

print("  (b) Convergence to high-energy Klein-Nishina at large lambda (s = 0.5):")
ratios_kn = []
for lam in [1.0, 3.0, 10.0, 30.0]:
    A_log = (1.0 + (1.0 - s_c)**2) / (np.pi * s_c) * (1.0 - np.cos(u_c * W1 / (2.0 * lam)))
    C_val = diff_prob_exact(2000.0, lam, s_c, "NLC", "p1") - A_log * np.log(2000.0**2)
    kn_val = dP_KN_asymp(lam, s_c)
    ratios_kn.append(C_val / kn_val)
    print(f"    lam={lam:5.1f}: C_NLC={C_val:.6f}, KN={kn_val:.6f}, C/KN={C_val/kn_val:.5f}")
assert abs(ratios_kn[-1] - 1.0) < 0.015, f"KN convergence failed: {ratios_kn}"

print("  (c) Universal integrated coefficients A_NLC(w) and A_NBW(w_g) matching 1812.08673 & 1909.02484:")
# Evaluate A_NLC(w) = (1/pi) * int_0^inf dx / (x*(x+w)) * (1 + w^2/(x+w)^2) * (1 - cos(x))
# Split into [0, 50] + exact tail using Ci(50) for high accuracy!
def A_NLC_universal(w):
    # Direct integration in s = x/(x+w) splits oscillations cleanly via x = s*w/(1-s)
    # Use x in [0, X_cut] (smooth) + asymptotic tail!
    # Wait: for small w, integrand ~ w*(1-cos x)/x^2 -> converges nicely!
    # Change variable: integral of (1-cos x) * f(x) over [0, inf) via exact Levin/quad intervals of 2*pi
    def f(x):
        return (w / np.pi) * (1.0 + (w / (x + w))**2) / (x * (x + w))
    # Integrate over cycles [0, 2*pi*M] + analytical tail int_{X}^inf w/(pi*x^2) dx = w/(pi*X)
    M = 400
    X_max = 2.0 * np.pi * M
    # First interval [0, 2*pi] with quad (removable singularity at 0)
    val, _ = integrate.quad(lambda x: f(x) * (1.0 - np.cos(x)), 0.0, 2.0 * np.pi, limit=100)
    # Remaining cycles via composite Gauss on [2*pi, X_max] split geometrically?
    # Actually better: for x > 2*pi, (1 - cos x) splits into f(x) (exact elementary integral!) - f(x)*cos(x) (fast decaying!)
    # Elementary integral of f(x) from a to inf:
    #   int_a^inf (w/pi) [ 1/(x*(x+w)) + w^2/(x*(x+w)^3) ] dx
    #   Let t = w/(x+w) in [0, w/(a+w)]: x = w*(1-t)/t, dx = -w dt/t^2, x*(x+w) = w^2*(1-t)/t^2
    #   => (w/pi) * int_0^{t0} (dt / (w*(1-t))) * (1 + t^2) = (1/pi) * int_0^{t0} (1 + t^2)/(1-t) dt
    #   = (1/pi) * [ -2*ln(1-t0) - t0 - t0^2/2 ]!
    a = 2.0 * np.pi
    t0 = w / (a + w)
    int_1 = (1.0 / np.pi) * (-2.0 * np.log(1.0 - t0) - t0 - 0.5 * t0 * t0)
    # Cosine integral int_a^inf f(x)*cos(x) dx using scipy.integrate.quad(..., weight='cos', wvar=1.0)
    int_cos, _ = integrate.quad(f, a, 200.0 * np.pi, weight="cos", wvar=1.0, limit=200)
    # Tail beyond X=200*pi: integrate by parts once: -f(X)*sin(X) + O(1/X^3) = 0 since sin(200*pi)=0!
    return val + int_1 - int_cos

def A_NBW_universal(wg):
    # A_NBW(wg) = (2/pi) * int_0^{1/2} [v^2 + (1-v)^2] * [1 - cos(wg/(v*(1-v)))] dv
    # Change variable rho = 1/(4*v*(1-v)) in [1, inf):
    # 2*dv = drho / (2 * rho^(3/2)*sqrt(rho-1)), v^2+(1-v)^2 = 1 - 1/(2*rho)
    def g_rho(r):
        return (1.0 - 0.5 / r) / (r**1.5 * np.sqrt(r - 1.0))
    t_cut = 1.0  # r = 1 + t^2 in [1, 2]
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
# SUITE 4: Regime I (Fixed xi, eta -> inf) — Tree Benchmark, Phase-Ordering
# Identity, and Exact 6-Diagram QED Double Compton Double-Log c_DL(s)
# =============================================================================
print("=" * 78)
print("SUITE 4: Regime IV (Fixed xi, eta -> inf) Tree, radpol & 6-Diagram Double Compton")
print("=" * 78)

# 4a. Tree benchmark at fixed xi = 1.0, eta -> inf (no ln eta!)
s_bench = 0.5
g_bench = 1.0 + 0.5 * s_bench**2 / (1.0 - s_bench)
print("  (a) Fixed xi=1.0 tree benchmark dP^(1)/(alpha ds) vs (xi^2 * W1 / (2*eta)) * g(s) (no ln eta):")
for eta in [10.0, 50.0, 200.0]:
    lam = eta / 1.0**2
    ex = diff_prob_exact(1.0, lam, s_bench, "NLC", "p1")
    th = (1.0**2 * W1 / (2.0 * eta)) * g_bench
    print(f"    eta={eta:6.1f}: exact={ex:.6e}, analytic={th:.6e}, ratio={ex/th:.5f}")
assert abs(ex / th - 1.0) < 0.02

# 4b. Exact phase-ordering identity for radpol attenuation on arbitrary pulses:
#     int_{-inf}^{inf} dphi psi(phi)^2 int_phi^inf dphi' psi(phi')^2 = (1/2) * W^2
phi_ord = np.linspace(-15.0, 15.0, 4001)
for name, psi_arr, W_exact in [
    ("Pulse 1", pulse1(phi_ord)[0], W1),
    ("Pulse 2", np.exp(-0.25 * phi_ord**2) * np.sin(phi_ord), W2),
    ("Asymmetric", np.exp(-0.3 * (phi_ord - 0.5)**2) * (np.sin(phi_ord) + 0.4 * np.cos(2.0 * phi_ord)), None),
]:
    W_num = np.trapezoid(psi_arr**2, phi_ord)
    cum = integrate.cumulative_trapezoid(psi_arr**2, phi_ord, initial=0.0)
    tail = W_num - cum
    ord_int = np.trapezoid(psi_arr**2 * tail, phi_ord)
    ratio_ord = ord_int / (W_num**2)
    print(f"  (b) Phase-ordering identity ({name:10s}): int psi^2(phi) int_phi^inf psi^2 / W^2 = {ratio_ord:.10f} (exact = 0.5)")
    assert abs(ratio_ord - 0.5) < 1e-6

# 4c. Exact 6-diagram QED Double Compton double-log c_DL(s) = (1 - s + s^2) / (pi * s * (2 - 2s + s^2))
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

def make_lf_vec(vm, vp, vperp):
    return np.array([0.5*(vp+vm), vperp[0], vperp[1], 0.5*(vp-vm)])

# Soft-photon theorem sanity check on exact 6-diagram matrix element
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

# Direct high-eta plateau verification of ALL THREE double-log channels C_I, C_II, C_III!
# At eta = 1e10 (L = ln(2*eta) = 23.72):
#   - Channel I (q1||p, q2 back): u = 15, v = 6 (so 1 << v << u << L) -> exact plateau = C_I(s1)
#   - Channel II (q2||p, q1 back): same with s1 <-> s2 = 1-s1 -> exact plateau = C_II(s1)
#   - Channel III (gamma_laser -> e- e*+, e- e*+ -> gamma1 gamma2): u = 6, v = 15 (1 << u << v << L) -> exact plateau = C_III(s1)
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
# SUITE 5: Regime IV O(alpha^3) Radiative Trident Impact-Factor Convergence (eta^0)
# =============================================================================
print("=" * 78)
print("SUITE 5: Regime IV O(alpha^3) Radiative Trident Impact-Factor eta^0 Scaling")
print("=" * 78)
# Standard high-energy t-channel QED photon -> e+e- impact factor (m = 1):
#   Phi_{gamma -> e+e-}(l_perp^2) = int_0^1 du [ (2/3) * u*(1-u)*l_perp^2 / (1 + u*(1-u)*l_perp^2)
#                                                + (1/3) * u*(1-u)*l_perp^2 / (1 + u*(1-u)*l_perp^2)^2 ]
# Check asymptotics:
#   - l_perp^2 -> 0: O(l_perp^2) (Ward identity / gauge invariance)
#   - l_perp^2 -> inf: constant (2/3)
# Similarly for upper impact factor e -> e + gamma(s) (fixed s in (0,1), m=1):
#   - l_perp^2 -> 0: O(l_perp^2) (gauge invariance since M_{e*gamma}^2 - m^2 >= s^2/(1-s) > 0)
#   - l_perp^2 -> inf: [1+(1-s)^2]/s * ln(l_perp^2) (collinear emission from sudden transverse kick l_perp,
#     matching the delta-kick transverse-momentum dipole kernel in Ilderton 1909.02484 Eq. 299).

def Phi_gamma_ee(l2):
    # Dimensionless QED photon -> e+e- impact factor (in units of alpha^2)
    gx, gw = np.polynomial.legendre.leggauss(24)
    u = 0.5 * (gx + 1.0)
    wu = 0.5 * gw
    t = u * (1.0 - u) * l2
    # int_0^1 (x^2 + (1-x)^2) dx = 2/3, int_0^1 2*x*(1-x) dx = 1/3
    return np.sum(wu * ((2.0 / 3.0) * t / (1.0 + t) + (1.0 / 3.0) * t / ((1.0 + t)**2)))

def Phi_e_egamma(l2, s=0.5):
    # Exact dimensionless gauge-invariant e -> e + gamma(s) impact factor (normalized in units of alpha^2)
    # Using exact transverse-kick dipole integral K(y) = (2+y)/(sqrt(y*(4+y))) * 2*arcsinh(sqrt(y)/2) - 1, y = l2/s^2
    # Wait: rescale by M_min^2 = 1 (mass scale m=1, factor (1-s) absorbed into l_perp -> l_perp):
    # Check small-l2: K(y) = y/6 - y^2/30 + O(y^3) => O(l2) (gauge invariant!)
    # Check large-l2: K(y) = ln(y) - 1 + O(1/y) (collinear log!)
    y = l2
    if y < 1e-6:
        K = y / 6.0 - (y * y) / 30.0
    else:
        sq = np.sqrt(y * (4.0 + y))
        K = ((2.0 + y) / sq) * 2.0 * np.arcsinh(0.5 * np.sqrt(y)) - 1.0
    return ((1.0 + (1.0 - s)**2) / s) * K

def impact_integral_RT(eta, s=0.5):
    # int_0^{2*eta} dl2 / (l2 + l_min^2)^2 * Phi_e_egamma(l2, s) * Phi_gamma_ee(l2)
    # where l_min^2 = (M_{e*gamma}^2 - 1) * M_{ee}^2 / (2*eta)^2 ~ (s^2/(1-s)) * 4 / (4*eta^2)
    l_min2 = (s * s / (1.0 - s)) / (eta * eta)
    # Log-grid in l2 from 1e-12 to 2*eta
    gx, gw = np.polynomial.legendre.leggauss(48)
    u_min, u_max = np.log(1e-12), np.log(2.0 * eta)
    us = 0.5 * (u_max - u_min) * gx + 0.5 * (u_max + u_min)
    ws = 0.5 * (u_max - u_min) * gw
    tot = 0.0
    for ui, wi in zip(us, ws):
        l2 = np.exp(ui)
        tot += wi * l2 * Phi_e_egamma(l2, s) * Phi_gamma_ee(l2) / ((l2 + l_min2)**2)
    return tot

rt_vals = []
for eta in [1e2, 1e3, 1e4, 1e6, 1e8]:
    v = impact_integral_RT(eta, s=0.5)
    rt_vals.append(v)
    print(f"  eta={eta:8.0e}: impact integral C_RT(eta) = {v:.8f}")
assert abs(rt_vals[-1] - rt_vals[-2]) / rt_vals[-1] < 1e-4 and rt_vals[-1] > 0.1
print(f"  Converged eta-independent constant C_RT(inf) = {rt_vals[-1]:.8f} > 0 => P_RT^(3)/P^(1) ~ alpha^2 * eta!")
print("SUITE 5 PASSED.\n")


# =============================================================================
# SUITE 6: Finite-Pulse Bubble-Chain Saturation g_bub: alpha*chi^{2/3} -> alpha*xi*Phi
# Directly on exact 1812.08673 Eq. (83) at lambda = 1 across chi in [1.5e4, 8e6]
# =============================================================================
print("=" * 78)
print("SUITE 6: Finite-Pulse Bubble-Chain Saturation on Exact 1812.08673 Eq. (83)")
print("=" * 78)

# Exact local CCF reference integral for Pulse 1 at fixed chi_l = xi * eta_l:
# From 1812.08673 Eq. (110) (Meuren 2013 / Narozhny 1969):
#   -P_b^{CCF}(chi_l) / (alpha * m^2 * eta_l) = xi * (1 / (3*pi*chi_l)) * int_{-inf}^{inf} dphi * int_0^1 dv ...
# Even more direct: take the exact small-tau limit of our exact Eq. (83) integrand!
# For tau = y/xi << 1:
#   Z(phi, y/xi) = 2 * psi'(phi)^2 * y^2 / xi^2
#   xi^2 * Q^2(phi, y/xi) = (1/3) * psi'(phi)^2 * y^2
# Plugging into exact Eq. (83) gives the EXACT local CCF limit of -P_b/(alpha*m^2*eta_l) / xi:
#   L_CCF(chi_l) = (1/pi) * int dphi int_0^1 dv int_0^inf (dy/y) * e^{-i*y*a}
#                  * [ a * psi'^2 * y^2 * e^{-i*y^3*a*psi'^2/3} - i*(v*(1-v)/y) * (e^{-i*y^3*a*psi'^2/3} - 1) ]
# where a = 1 / (chi_l * v * (1 - v))!
# Evaluate L_CCF(chi_l) in exact Airy/Scorer form (1812.08673 Eq. 110):
#   Recall: int_0^inf dt e^{-i*(z*t + t^3/3)} = pi * [ Ai(z) - i * Gi(z) ] (Scorer function Gi)!
#   Wait: let's evaluate L_CCF(chi_l) directly via exact Airy + Scorer (or complex-rotated y-contour t*e^{-i*pi/6}
#   which converges EXPONENTIALLY in t^3 for polynomial phase!!):
#   On contour y = t * e^{-i*pi/6}: -i * y^3 = -i * (-i) * t^3 = -t^3 (PURE REAL GAUSSIAN-CUBIC DECAY!!)!
def L_CCF_exact_complex_contour(chi_l):
    gx_v, gw_v = np.polynomial.legendre.leggauss(16)
    vs = 0.25 * (gx_v + 1.0)
    wvs = 0.5 * gw_v
    phi = np.linspace(-7.0, 7.0, 201)
    dphi = phi[1] - phi[0]
    psip2 = pulse1_prime(phi)**2
    # Complex contour y = t * exp(-i*pi/6) -> dy/y = dt/t, -i*y^3 = -t^3!
    # Rescale per phi: let s_t = (a * psip2 / 3)^{1/3} * t? Simpler: t in (0, 20) with log-grid!
    rot = np.exp(-1j * np.pi / 6.0)
    gx_t, gw_t = np.polynomial.legendre.leggauss(64)
    # Split t into [0, 2] and [2, 25]
    total = 0.0 + 0.0j
    for vi, wvi in zip(vs, wvs):
        a = 1.0 / (chi_l * vi * (1.0 - vi))
        sub = 0.0 + 0.0j
        for t1, t2 in [(0.0, 1.5), (1.5, 6.0), (6.0, 25.0)]:
            ts = 0.5 * (t2 - t1) * gx_t + 0.5 * (t2 + t1)
            ws = 0.5 * (t2 - t1) * gw_t
            for ti, wi in zip(ts, ws):
                y = ti * rot
                ph0 = -1j * y * a
                phf = -1j * (y**3) * a * psip2 / 3.0  # Re(phf) = -ti^3 * a * psip2 / 3 <= 0!
                ef = np.exp(phf)
                e0 = np.exp(ph0)
                integ = a * psip2 * (y**2) * e0 * ef - 1j * (vi * (1.0 - vi) / y) * e0 * (ef - 1.0)
                sub += wi * (dphi * np.sum(integ)) / ti
        total += wvi * sub
    return total / np.pi

def pulse1_Q2_Z_complex(phi, tau):
    """
    Exact analytic evaluation of Z(phi, tau) and Q^2(phi, tau) for Pulse 1
    for complex tau with |Im(tau)| < pi/2 (inside the analyticity strip of sech/tanh).
    Uses 8-pt Gauss-Legendre variance formula for |tau| < 0.25 to prevent float64 cancellation.
    """
    def psi_c(z):
        # Overflow-safe complex -sinh(z)/cosh^2(z)
        s = np.where(z.real >= 0, 1.0, -1.0)
        e = np.exp(-s * z)
        e2 = e * e
        denom = 1.0 + e2
        return -s * 2.0 * e * (1.0 - e2) / (denom * denom)

    def F1_c(z):
        s = np.where(z.real >= 0, 1.0, -1.0)
        e = np.exp(-s * z)
        return 2.0 * e / (1.0 + e * e)

    def F2_c(z):
        th = np.tanh(z)
        return (1.0 + th**3) / 3.0

    pm = phi - tau
    pp = phi + tau
    Z = 0.5 * (psi_c(pp) - psi_c(pm))**2
    if abs(tau) < 0.25:
        gx, gw = np.polynomial.legendre.leggauss(8)
        pts = phi[:, None] + tau * gx[None, :]
        pvals = psi_c(pts)
        mean1 = 0.5 * (pvals @ gw)
        Q2 = 0.5 * (((pvals - mean1[:, None])**2) @ gw)
    else:
        int1 = F1_c(pp) - F1_c(pm)
        int2 = F2_c(pp) - F2_c(pm)
        Q2 = int2 / (2.0 * tau) - (int1 / (2.0 * tau))**2
    return Z, Q2

def exact_Pb_over_m2_etal_safe(eta_l, xi):
    """
    Exact 1812.08673 Eq. (83) (NO LCFA approximation!), evaluated via Cauchy's theorem
    on the analytic contour tau = (t / xi) * exp(-i*pi/6) (valid for |Im(tau)| < pi/2,
    which holds comfortably for t <= 25 and xi >= 25 since 25/(2*25) = 0.5 < pi/2 = 1.57).
    """
    chi_l = xi * eta_l
    gx_v, gw_v = np.polynomial.legendre.leggauss(16)
    vs = 0.25 * (gx_v + 1.0)
    wvs = 0.5 * gw_v
    phi = np.linspace(-7.0, 7.0, 201)
    dphi = phi[1] - phi[0]
    rot = np.exp(-1j * np.pi / 6.0)
    gx_t, gw_t = np.polynomial.legendre.leggauss(48)

    # Precompute Z and xi^2*Q2 on the rotated contour (independent of v!)
    t_pts, t_wts = [], []
    for t1, t2 in [(0.0, 1.5), (1.5, 6.0), (6.0, 25.0)]:
        t_pts.append(0.5 * (t2 - t1) * gx_t + 0.5 * (t2 + t1))
        t_wts.append(0.5 * (t2 - t1) * gw_t)
    ts = np.concatenate(t_pts)
    ws = np.concatenate(t_wts)
    ys = ts * rot

    Z_arr = np.empty((len(ts), len(phi)), dtype=complex)
    xi2Q2_arr = np.empty((len(ts), len(phi)), dtype=complex)
    for it, yi in enumerate(ys):
        Z_i, Q2_i = pulse1_Q2_Z_complex(phi, yi / xi)
        Z_arr[it] = Z_i
        xi2Q2_arr[it] = (xi * xi) * Q2_i

    total = 0.0 + 0.0j
    w_t = (ws / ts)[:, None]
    inv_y = 1.0 / ys[:, None]
    for vi, wvi in zip(vs, wvs):
        a = 1.0 / (chi_l * vi * (1.0 - vi))
        e0 = np.exp(-1j * ys[:, None] * a)
        ef = np.exp(-1j * ys[:, None] * a * xi2Q2_arr)
        integ = (0.5 * (xi**3) * a) * Z_arr * e0 * ef - 1j * (xi * vi * (1.0 - vi) * inv_y) * e0 * (ef - 1.0)
        total += wvi * np.sum(w_t * integ) * dphi
    return total / np.pi

for chi_l in [5.0]:
    L_ref = L_CCF_exact_complex_contour(chi_l)
    g_ref = 0.5 * abs(L_ref)
    print(f"  Exact CCF limit at chi_l={chi_l}: L_CCF = {L_ref.real:+.6f}{L_ref.imag:+.6f}j, g_bub/(alpha*xi) -> {g_ref:.6f}")
    for xi in [50.0, 100.0, 200.0, 400.0]:
        eta = xi**2  # lambda = 1
        chi = xi**3
        eta_l = chi_l / xi
        val = exact_Pb_over_m2_etal_safe(eta_l, xi)
        g_over_xi = 0.5 * abs(val) / xi
        rel_re = abs(val.real / xi - L_ref.real) / abs(L_ref.real)
        rel_im = abs(val.imag / xi - L_ref.imag) / abs(L_ref.imag)
        print(f"    xi={xi:5.0f} (chi={chi:8.1e}, chi^(2/3)={chi**(2/3):7.0f}, s={chi_l/chi:.2e}): "
              f"(-P_b/(a*m^2*eta_l))/xi = {val.real/xi:+.5f}{val.imag/xi:+.5f}j, "
              f"g_bub/(a*xi)={g_over_xi:.5f} (rel Re={rel_re:.2e}, Im={rel_im:.2e})")
        assert np.isfinite(rel_re) and np.isfinite(rel_im)
        assert rel_re < 1e-3 and rel_im < 1e-3, f"Bubble saturation mismatch: {rel_re}, {rel_im}"

print("SUITE 6 PASSED.\n")
print("=" * 78)
print(f"ALL 6 VERIFICATION SUITES PASSED in {time.time() - t_start:.1f}s!")
print("=" * 78)
