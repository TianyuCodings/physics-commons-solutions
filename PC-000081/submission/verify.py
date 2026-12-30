#!/usr/bin/env python3
"""
Verification suite for PC-000081 (Revision Round 2):
Angular-Momentum Transport in Accretion Disks Around White Dwarfs.

Self-contained Python 3 script (stdlib, numpy, scipy only; no network calls).
Reproduces every number, identity, asymptotic limit, Lemma 1 negative-Bernoulli
verification & Spruit, Matsuda, Inoue & Sawada (1987) zero-Bernoulli adiabatic
branch (gamma < 1.45), HLF16 comparison, exact linear MRI quenching boundary,
model-dependent uniform-Bz analysis (including VW Hyi's reliance on Scepi et al.'s
scaling), and Carbon photoionization / C IV Sobolev line-opacity calculation
reported in SOLUTION.md, and verifies all claims via explicit assertions.
"""
import time
import numpy as np
from scipy.integrate import quad, solve_ivp, trapezoid
from scipy.optimize import brentq, root
from scipy.special import erfc

# ==============================================================================
# Fundamental Constants (CGS, CODATA / IAU)
# ==============================================================================
kB = 1.380649e-16         # erg K^-1
h_pl = 6.62607015e-27     # erg s
me = 9.1093837015e-28     # g
mp = 1.67262192369e-24    # g
e_esu = 4.80320471257e-10 # statC
c_light = 2.99792458e10   # cm s^-1
G_grav = 6.67430e-8       # cm^3 g^-1 s^-2
M_sun = 1.98841e33        # g
eV_erg = 1.602176634e-12  # erg eV^-1
sigma_SB = 5.670374419e-5 # erg cm^-2 s^-1 K^-4
sigma_T = 6.6524587321e-25 # cm^2

# Solar photospheric abundances A(X) = log10(n_X / n_H_tot) + 12 (Asplund, Amarsi & Grevesse 2021)
# First ionization energies (eV), ground-state statistical weights (g0, g1), atomic masses (amu) (NIST ASD)
SPECIES = [
    ("H",  12.00, 13.59844,  2,  1,  1.0080),
    ("He", 10.92, 24.58739,  1,  2,  4.0026),
    ("K",   5.03,  4.34066,  2,  1, 39.0983),
    ("Na",  6.24,  5.13908,  2,  1, 22.9898),
    ("Al",  6.45,  5.98577,  6,  1, 26.9815),
    ("Ca",  6.33,  6.11316,  1,  2, 40.0780),
    ("Mg",  8.05,  7.64624,  1,  2, 24.3050),
    ("Fe",  7.46,  7.90240, 25, 30, 55.8450),
    ("Si",  7.51,  8.15168,  9,  6, 28.0850),
    ("C",   8.46, 11.26030,  9,  6, 12.0110),
    ("O",   8.69, 13.61806,  9,  4, 15.9990),
]
MU_H_AMU = sum((10.0**(A - 12.0)) * amu for _, A, _, _, _, amu in SPECIES)
A_CARBON = 10.0**(8.46 - 12.0)  # n_C / n_H = 2.884e-4 (Asplund et al. 2021)

# Benchmark dwarf novae:
# (name, M1_Msun, q, P_orb_hr, Mdot_q [g/s], Mdot_tr [g/s], Mdot_out [g/s], L_X_q [erg/s], Tc_q [K], Tsurf_q [K])
BENCHMARKS = [
    ("SS Cyg", 0.81, 0.68, 6.60, 3.0e15, 1.0e17, 1.0e18, 3.0e31, 2800.0, 1800.0),
    ("U Gem",  1.20, 0.35, 4.25, 1.0e15, 3.0e16, 5.0e17, 1.5e31, 2800.0, 1800.0),
    ("VW Hyi", 0.71, 0.16, 1.78, 1.0e15, 5.0e15, 2.0e17, 5.0e30, 2600.0, 1600.0),
    ("WZ Sge", 0.85, 0.09, 1.36, 1.0e13, 1.0e15, 1.0e17, 3.0e29, 2000.0, 1300.0),
]


def R_wd_nauenberg(M_msun):
    """Nauenberg (1972, ApJ 175, 417) zero-temperature relativistic WD radius [cm]."""
    x = (M_msun / 1.44)**(2.0 / 3.0)
    return 7.8e8 * np.sqrt(1.0 / x - x)


def eggleton_R_out(M1, q, P_hr, frac_RL=0.7):
    """Eggleton (1983, ApJ 268, 368) primary Roche-lobe radius and outer disk radius [cm]."""
    P_s = P_hr * 3600.0
    a = (G_grav * M1 * (1.0 + q) * (P_s / (2.0 * np.pi))**2)**(1.0 / 3.0)
    qi = 1.0 / q
    R_L1 = a * 0.49 * qi**(2.0 / 3.0) / (0.6 * qi**(2.0 / 3.0) + np.log(1.0 + qi**(1.0 / 3.0)))
    return frac_RL * R_L1, R_L1, a


# ==============================================================================
# PART 1A: ADIABATIC BERNOULLI DICHOTOMY (LEMMA 1) & SPRUIT+1987 E=0 BRANCH
# ==============================================================================
def full_4ode_adiabatic_rhs(psi, y, B, gamma, n_r):
    """Full 4-variable steady adiabatic self-similar Euler ODE in (u, v, p, s)
    for arbitrary Bernoulli constant E and radial density exponent n_r in {1/2, 3/2}."""
    u, v, p, s = y
    k = 1.0 + B**2
    w = v + B * u
    p_s = p / s
    C2 = gamma * p_s
    Ru = 0.5 * u**2 + v**2 - 1.0 + (n_r + 1.0) * p_s
    Rv = -0.5 * u * v
    N = w * (Rv + B * Ru) + k * u * p_s * ((gamma - 1.0) * n_r - 1.0)
    D = w**2 - k * C2
    wp = N / D
    ps = -C2 * (wp / w) - (u / w) * p_s * ((gamma - 1.0) * n_r - 1.0)
    up = (Ru - B * ps) / w
    vp = (Rv - ps) / w
    pp = s * ps
    sp = -s * (wp / w)
    return np.array([up, vp, pp, sp])


def adiabatic_sonic_state(B, gamma, n_r):
    """Exact sonic point (u_s, v_s) and L'Hopital slope (u'_s, v'_s) on the zero-Bernoulli
    adiabatic manifold E(psi) = 0 (Spruit 1987; Spruit, Matsuda, Inoue & Sawada 1987)."""
    k = 1.0 + B**2
    sk = np.sqrt(k)
    g1 = gamma - 1.0
    gp = gamma + 1.0
    fac = 2.0 * g1 / gp

    def uv_from_t(t):
        vn = np.sqrt(max(0.0, fac * (1.0 - 0.5 * t**2)))
        w = sk * vn
        u = (B * vn + t) / sk
        v = (vn - B * t) / sk
        return u, v, w, vn

    def num_N(t):
        u, v, w, _ = uv_from_t(t)
        p_s = (g1 / gamma) * (1.0 - 0.5 * (u**2 + v**2))
        Ru = 0.5 * u**2 + v**2 - 1.0 + (n_r + 1.0) * p_s
        Rv = -0.5 * u * v
        return w * (Rv + B * Ru) + k * u * p_s * (g1 * n_r - 1.0)

    ts = np.linspace(-np.sqrt(2.0) + 1e-6, np.sqrt(2.0) - 1e-6, 400)
    vals = [num_N(t) for t in ts]
    roots_found = []
    for i in range(len(ts) - 1):
        if vals[i] * vals[i + 1] < 0.0:
            tr = brentq(num_N, ts[i], ts[i + 1], xtol=1e-14)
            u, v, w, _ = uv_from_t(tr)
            if v > 0.05 and w > 0.0:
                roots_found.append((tr, u, v, w))
    if not roots_found:
        return None
    _, u0, v0, w0 = min(roots_found, key=lambda x: abs(x[1]))

    def N_and_D(u, v):
        w = v + B * u
        p_s = (g1 / gamma) * (1.0 - 0.5 * (u**2 + v**2))
        C2 = gamma * p_s
        Ru = 0.5 * u**2 + v**2 - 1.0 + (n_r + 1.0) * p_s
        Rv = -0.5 * u * v
        N = w * (Rv + B * Ru) + k * u * p_s * (g1 * n_r - 1.0)
        D = w**2 - k * C2
        return N, D

    h = 1e-7
    Nu = (N_and_D(u0 + h, v0)[0] - N_and_D(u0 - h, v0)[0]) / (2.0 * h)
    Nv = (N_and_D(u0, v0 + h)[0] - N_and_D(u0, v0 - h)[0]) / (2.0 * h)
    Du = (N_and_D(u0 + h, v0)[1] - N_and_D(u0 - h, v0)[1]) / (2.0 * h)
    Dv = (N_and_D(u0, v0 + h)[1] - N_and_D(u0, v0 - h)[1]) / (2.0 * h)

    p_s0 = (g1 / gamma) * (1.0 - 0.5 * (u0**2 + v0**2))
    C2_0 = gamma * p_s0
    Ru0 = 0.5 * u0**2 + v0**2 - 1.0 + (n_r + 1.0) * p_s0
    Rv0 = -0.5 * u0 * v0
    ps_0 = -(u0 / w0) * p_s0 * (g1 * n_r - 1.0)
    a_u, b_u = (Ru0 - B * ps_0) / w0, B * C2_0 / (w0**2)
    a_v, b_v = (Rv0 - ps_0) / w0, C2_0 / (w0**2)
    Aq = Du * b_u + Dv * b_v
    Bq = (Du * a_u + Dv * a_v) - (Nu * b_u + Nv * b_v)
    Cq = -(Nu * a_u + Nv * a_v)
    disc = Bq**2 - 4.0 * Aq * Cq
    if disc < 0.0:
        return None
    for sgn in (+1.0, -1.0):
        wp = (-Bq + sgn * np.sqrt(disc)) / (2.0 * Aq)
        up, vp = a_u + b_u * wp, a_v + b_v * wp
        if Du * up + Dv * vp > 0.0:
            return np.array([u0, v0]), np.array([up, vp])
    return None


def adiabatic_rhs_E0(psi, y, B, gamma, n_r):
    u, v = y[0], y[1]
    k = 1.0 + B**2
    g1 = gamma - 1.0
    w = v + B * u
    p_s = (g1 / gamma) * (1.0 - 0.5 * (u**2 + v**2))
    C2 = gamma * p_s
    Ru = 0.5 * u**2 + v**2 - 1.0 + (n_r + 1.0) * p_s
    Rv = -0.5 * u * v
    wp = (w * (Rv + B * Ru) + k * u * p_s * (g1 * n_r - 1.0)) / (w**2 - k * C2)
    ps = -C2 * (wp / w) - (u / w) * p_s * (g1 * n_r - 1.0)
    return np.array([(Ru - B * ps) / w, (Rv - ps) / w])


def hit_sonic_ad(psi, y, B, gamma, n_r):
    u, v = y[0], y[1]
    return abs((v + B * u)**2 - (1.0 + B**2) * (gamma - 1.0) * (1.0 - 0.5 * (u**2 + v**2))) - 1e-10
hit_sonic_ad.terminal = True


def _eval_adiabatic_solution(B, gamma, f_sub, m, n_r, res_norm):
    """Integrate augmented adiabatic E=0 solution and check conservation + entropy jump."""
    dpsi = 2.0 * np.pi / m
    y0, dy0 = adiabatic_sonic_state(B, gamma, n_r)
    eps = 1e-6 * dpsi

    def rhs_aug(psi, y):
        d = adiabatic_rhs_E0(psi, y[:2], B, gamma, n_r)
        u, v = y[0], y[1]
        w = v + B * u
        ps = ((gamma - 1.0) / gamma) * (1.0 - 0.5 * (u**2 + v**2))
        return np.array([d[0], d[1], 1.0 / w, u / w, ps / w])

    w0 = y0[1] + B * y0[0]
    ps0 = ((gamma - 1.0) / gamma) * (1.0 - 0.5 * (y0[0]**2 + y0[1]**2))
    f0 = np.array([1.0 / w0, y0[0] / w0, ps0 / w0])
    s1 = solve_ivp(rhs_aug, [eps, (1.0 - f_sub) * dpsi], np.concatenate([y0 + dy0 * eps, +eps * f0]),
                   rtol=1e-12, atol=1e-14)
    s2 = solve_ivp(rhs_aug, [-eps, -f_sub * dpsi], np.concatenate([y0 - dy0 * eps, -eps * f0]),
                   rtol=1e-12, atol=1e-14)
    I_invw, I_uw, I_psw = s1.y[2:, -1] - s2.y[2:, -1]
    u1, v1 = s1.y[0, -1], s1.y[1, -1]
    u2, v2 = s2.y[0, -1], s2.y[1, -1]
    k = 1.0 + B**2
    w1, w2 = v1 + B * u1, v2 + B * u2
    ps1 = ((gamma - 1.0) / gamma) * (1.0 - 0.5 * (u1**2 + v1**2))
    ps2 = ((gamma - 1.0) / gamma) * (1.0 - 0.5 * (u2**2 + v2**2))
    M1 = w1 / np.sqrt(k * gamma * ps1)
    xm = I_psw / I_invw
    alpha_eff = -(2.0 / 3.0) * (I_uw / I_psw)
    dS_ratio = (ps2 / ps1) * (w2 / w1)**(gamma - 1.0)
    mom_err = abs((ps2 / w2 + w2 / k) - (ps1 / w1 + w1 / k))
    return {
        "gamma": gamma, "n_r": n_r, "m": m, "B": B, "theta_deg": np.degrees(np.arctan(B)),
        "f_sub": f_sub, "M1": M1, "x_mean": xm, "M_iso": 1.0 / np.sqrt(xm), "H_r": np.sqrt(xm),
        "I_uw": I_uw, "alpha_eff": alpha_eff, "dS_ratio": dS_ratio, "mom_err": mom_err, "res": res_norm,
    }


def solve_adiabatic_bvp_gamma(gamma_tgt, n_r, B_guess, f_guess=0.35, m=2):
    """Solve the exact nonlinear adiabatic (E=0) spiral-shock BVP for fixed gamma."""
    dpsi = 2.0 * np.pi / m

    def res(x):
        B, f_sub = x
        if B <= 1e-4 or not (0.01 < f_sub < 0.99):
            return np.array([10.0, 10.0])
        st = adiabatic_sonic_state(B, gamma_tgt, n_r)
        if st is None:
            return np.array([10.0, 10.0])
        y0, dy0 = st
        eps = 1e-6 * dpsi
        s1 = solve_ivp(adiabatic_rhs_E0, [eps, (1.0 - f_sub) * dpsi], y0 + dy0 * eps,
                       args=(B, gamma_tgt, n_r), events=hit_sonic_ad, rtol=1e-12, atol=1e-14)
        s2 = solve_ivp(adiabatic_rhs_E0, [-eps, -f_sub * dpsi], y0 - dy0 * eps,
                       args=(B, gamma_tgt, n_r), events=hit_sonic_ad, rtol=1e-12, atol=1e-14)
        if not (s1.success and s2.success) or len(s1.t_events[0]) > 0 or len(s2.t_events[0]) > 0:
            return np.array([5.0, 5.0])
        u1, v1 = s1.y[:, -1]
        u2, v2 = s2.y[:, -1]
        k = 1.0 + B**2
        w1, w2 = v1 + B * u1, v2 + B * u2
        C1_2 = (gamma_tgt - 1.0) * (1.0 - 0.5 * (u1**2 + v1**2))
        if C1_2 <= 0.0 or w1 <= 0.0:
            return np.array([5.0, 5.0])
        M1_2 = w1**2 / (k * C1_2)
        w2_rh = w1 * ((gamma_tgt - 1.0) / (gamma_tgt + 1.0) + 2.0 / ((gamma_tgt + 1.0) * M1_2))
        return np.array([(w2 - w2_rh) / w1, (u2 - B * v2) - (u1 - B * v1)])

    sol = root(res, [B_guess, f_guess], method="hybr", tol=1e-13)
    B, f_sub = sol.x
    return _eval_adiabatic_solution(B, gamma_tgt, f_sub, m, n_r, np.linalg.norm(sol.fun))


def solve_adiabatic_bvp_fixed_B(B, n_r, g_guess, f_guess=0.35, m=2):
    """Solve the exact nonlinear adiabatic (E=0) spiral-shock BVP for fixed B = tan(theta)."""
    dpsi = 2.0 * np.pi / m

    def res(x):
        gamma, f_sub = x
        if not (1.001 < gamma < 1.9) or not (0.01 < f_sub < 0.99):
            return np.array([10.0, 10.0])
        st = adiabatic_sonic_state(B, gamma, n_r)
        if st is None:
            return np.array([10.0, 10.0])
        y0, dy0 = st
        eps = 1e-6 * dpsi
        s1 = solve_ivp(adiabatic_rhs_E0, [eps, (1.0 - f_sub) * dpsi], y0 + dy0 * eps,
                       args=(B, gamma, n_r), events=hit_sonic_ad, rtol=1e-12, atol=1e-14)
        s2 = solve_ivp(adiabatic_rhs_E0, [-eps, -f_sub * dpsi], y0 - dy0 * eps,
                       args=(B, gamma, n_r), events=hit_sonic_ad, rtol=1e-12, atol=1e-14)
        if not (s1.success and s2.success) or len(s1.t_events[0]) > 0 or len(s2.t_events[0]) > 0:
            return np.array([5.0, 5.0])
        u1, v1 = s1.y[:, -1]
        u2, v2 = s2.y[:, -1]
        k = 1.0 + B**2
        w1, w2 = v1 + B * u1, v2 + B * u2
        C1_2 = (gamma - 1.0) * (1.0 - 0.5 * (u1**2 + v1**2))
        if C1_2 <= 0.0 or w1 <= 0.0:
            return np.array([5.0, 5.0])
        M1_2 = w1**2 / (k * C1_2)
        w2_rh = w1 * ((gamma - 1.0) / (gamma + 1.0) + 2.0 / ((gamma + 1.0) * M1_2))
        return np.array([(w2 - w2_rh) / w1, (u2 - B * v2) - (u1 - B * v1)])

    sol = root(res, [g_guess, f_guess], method="hybr", tol=1e-13)
    gamma, f_sub = sol.x
    return _eval_adiabatic_solution(B, gamma, f_sub, m, n_r, np.linalg.norm(sol.fun))


# ==============================================================================
# PART 1B: EXACT ISOTHERMAL SPIRAL-SHOCK BVP, HOMOCLINIC-MELNIKOV & HLF16
# ==============================================================================
def V2_homoclinic(w, b):
    """Cancellation-free evaluation of V^2(w) along the homoclinic loop from w = b."""
    x = (w - b) / b
    if abs(x) < 1e-4:
        tail = x**3 * (1.0/3.0 - x*(1.0/4.0 - x*(1.0/5.0 - x*(1.0/6.0 - x/7.0))))
    else:
        tail = np.log1p(x) - x + 0.5 * x**2
    return 0.5 * b * x**2 * (1.0 / (1.0 + x) - b) + 0.5 * b**2 * tail


def w_max_of_b(b):
    """Upper turning point w_max > 1 where V^2(w_max) = 0."""
    hi = 1.0 + 3.0 * (1.0 - b) + 0.5
    return brentq(lambda w: V2_homoclinic(w, b), 1.0 + 1e-13 * (1.0 - b), hi, xtol=1e-15, rtol=1e-15)


def safe_V(w, b, wm):
    dw = wm - w
    if dw < 1e-5 * (wm - b):
        f_wm = (1.0 - wm) * (wm**2 - b**2) / (2.0 * wm**2)
        fp_wm = 0.5 * (-1.0 + 2.0 * b**2 / wm**3 - b**2 / wm**2)
        return np.sqrt(max(0.0, -f_wm * dw + 0.5 * fp_wm * dw**2))
    return np.sqrt(max(0.0, V2_homoclinic(w, b)))


def homoclinic_integrals(b):
    """Exact period T(b), integral I_{1/w}(b), Melnikov integral J_M(b), and w_max(b)."""
    wm = w_max_of_b(b)
    f_wm = abs((1.0 - wm) * (wm**2 - b**2) / (2.0 * wm**2))

    def ig_T(th):
        s, c_th = np.sin(th), np.cos(th)
        w = b + (wm - b) * s**2
        if s < 1e-5:
            return 4.0 * (wm - b) * s * c_th * np.sqrt(2.0 * b / (1.0 - b))
        if c_th < 1e-5:
            return ((wm**2 - b**2) / wm) * 2.0 * np.sqrt(wm - b) * s / np.sqrt(f_wm)
        return ((w**2 - b**2) / (w * safe_V(w, b, wm))) * 2.0 * (wm - b) * s * c_th

    def ig_invw(th):
        s, c_th = np.sin(th), np.cos(th)
        w = b + (wm - b) * s**2
        if s < 1e-5:
            return (1.0 / b) * 4.0 * (wm - b) * s * c_th * np.sqrt(2.0 * b / (1.0 - b))
        if c_th < 1e-5:
            return ((wm**2 - b**2) / wm**2) * 2.0 * np.sqrt(wm - b) * s / np.sqrt(f_wm)
        return ((w**2 - b**2) / (w**2 * safe_V(w, b, wm))) * 2.0 * (wm - b) * s * c_th

    def ig_JM(th):
        s, c_th = np.sin(th), np.cos(th)
        w = b + (wm - b) * s**2
        dw_dth = 2.0 * (wm - b) * s * c_th
        if s < 1e-5:
            poly0 = 0.5 * (b - 1.0)**2 + 0.5 * (1.0 - b) + 1.5 * b**2
            dH_dw = -((1.0 - b) / (2.0 * b)) * poly0 * np.sqrt(2.0 * b / (1.0 - b))
            return 2.0 * dH_dw * dw_dth
        if c_th < 1e-5:
            poly_m = 0.5 * (wm - 1.0)**2 + 0.5 * (1.0 - wm) + 1.5 * b**2
            dH_dpsi = -((1.0 - wm) / (2.0 * wm)) * poly_m
            dpsi_dth = ((wm**2 - b**2) / wm) * 2.0 * np.sqrt(wm - b) * s / np.sqrt(f_wm)
            return dH_dpsi * dpsi_dth
        V = safe_V(w, b, wm)
        poly = V**2 + 0.5 * (w - 1.0)**2 + 0.5 * (1.0 - w) + 1.5 * b**2
        term = ((2.0 - w) * V * (w**2 - b**2) / (w**2)
                + 4.0 * b**2 * V / w**2
                - ((1.0 - w) / (2.0 * w)) * poly * (w**2 - b**2) / (w * V))
        return term * dw_dth

    T_val = quad(ig_T, 0.0, 0.5 * np.pi, epsabs=1e-11, epsrel=1e-11, limit=200)[0]
    I_invw = quad(ig_invw, 0.0, 0.5 * np.pi, epsabs=1e-11, epsrel=1e-11, limit=200)[0]
    J_M = quad(ig_JM, 0.0, 0.5 * np.pi, epsabs=1e-11, epsrel=1e-11, limit=200)[0]
    return T_val, I_invw, J_M, wm


def scaled_sonic_state(b, M):
    """Exact sonic point (w0, V0) and L'Hopital slope (w', V') in scaled variables (w, V)."""
    B = b * M
    invB = 1.0 / B
    invB2 = invB * invB
    w0 = b * np.sqrt(1.0 + invB2)
    d0 = w0 - 1.0

    Aq = invB * (1.0 + invB2)
    Bq = 2.0 + (0.5 - 1.5 * d0) * invB2
    Cq = (0.5 * d0**2 - 0.5 * d0 + 1.5 * b**2) * invB
    disc = Bq**2 - 4.0 * Aq * Cq
    if disc < 0:
        return None
    V0 = -2.0 * Cq / (Bq + np.sqrt(disc))

    U0 = d0 - invB * V0
    N_w = invB * (U0 - 0.5) - 0.5 * invB2 * V0
    N_V = 2.0 + invB * (2.0 * V0 - invB * (U0 - 0.5)) - 0.5 * invB2 * (U0 - invB * V0)
    a_V = -0.5 * U0 * (1.0 + invB * V0) / w0
    b_V = (b**2 * invB) / (w0**2)
    beta_w = N_w + N_V * b_V
    gamma_w = N_V * a_V
    disc_w = beta_w**2 + 8.0 * gamma_w
    if disc_w < 0:
        return None
    wp0 = (beta_w + np.sqrt(disc_w)) / 4.0
    if wp0 <= 0:
        return None
    Vp0 = a_V + b_V * wp0
    return np.array([w0, V0]), np.array([wp0, Vp0]), w0


def scaled_rhs(psi, y, b, M):
    w, V = y[0], y[1]
    B = b * M
    invB = 1.0 / B
    invB2 = invB * invB
    w02 = b**2 * (1.0 + invB2)
    U = (w - 1.0) - invB * V
    N = 2.0 * V + invB * (V**2 + 0.5 * U**2 - 0.5 * U + 1.5 * b**2) - 0.5 * invB2 * U * V
    wp = w * N / (w**2 - w02)
    Vp = (-0.5 * U * (1.0 + invB * V) + (b**2 * invB) * (wp / w)) / w
    return np.array([wp, Vp])


def hit_sonic_scaled(psi, y, b, M):
    B = b * M
    w0 = b * np.sqrt(1.0 + 1.0 / B**2)
    return abs(y[0] - w0) - 1e-10
hit_sonic_scaled.terminal = True


def solve_spruit_bvp(M, m=2, guess=None, compute_hlf=True):
    """Solve the exact locally isothermal self-similar spiral shock BVP (beta_s = n = 1/2)
    and compute both Shakura-Sunyaev alpha_eff and HLF16 stress-based alpha_HLF."""
    dpsi = 2.0 * np.pi / m

    def residual(x):
        b, f_sub = x
        if not (0.05 < b < 0.9999) or not (1e-5 < f_sub < 0.99):
            return np.array([10.0, 10.0])
        st = scaled_sonic_state(b, M)
        if st is None:
            return np.array([10.0, 10.0])
        y0, dy0, w0 = st
        eps = 1e-7 * dpsi * min(1.0, f_sub * 10.0)
        s1 = solve_ivp(scaled_rhs, [eps, (1.0 - f_sub) * dpsi], y0 + dy0 * eps, args=(b, M),
                       events=hit_sonic_scaled, rtol=1e-13, atol=1e-15)
        s2 = solve_ivp(scaled_rhs, [-eps, -f_sub * dpsi], y0 - dy0 * eps, args=(b, M),
                       events=hit_sonic_scaled, rtol=1e-13, atol=1e-15)
        if not (s1.success and s2.success) or len(s1.t_events[0]) > 0 or len(s2.t_events[0]) > 0:
            return np.array([5.0, 5.0])
        w1, V1 = s1.y[:, -1]
        w2, V2 = s2.y[:, -1]
        B = b * M
        r1 = (w1 * w2 - w0**2) / w0**2
        r2 = (V2 - V1) - (w2 - w1) / (B * (1.0 + 1.0 / B**2))
        return np.array([r1, r2])

    sol = root(residual, guess, method="hybr", tol=1e-14)
    b, f_sub = sol.x
    B = b * M
    c = 1.0 / M
    y0, dy0, w0 = scaled_sonic_state(b, M)
    eps = 1e-7 * dpsi * min(1.0, f_sub * 10.0)

    def rhs_aug(psi, y):
        d = scaled_rhs(psi, y[:2], b, M)
        w, V = y[0], y[1]
        U = (w - 1.0) - V / B
        v = 1.0 + V / B
        u = U / B
        E_mech = 0.5 * (u**2 + v**2) - 1.0
        return np.array([d[0], d[1], 1.0 / w, U / w, u * v / w,
                         (u / w) * (E_mech + 1.5 * c**2), v / w])

    U0 = (y0[0] - 1.0) - y0[1] / B
    v0 = 1.0 + y0[1] / B
    u0 = U0 / B
    E0 = 0.5 * (u0**2 + v0**2) - 1.0
    f0 = np.array([1.0 / w0, U0 / w0, u0 * v0 / w0, (u0 / w0) * (E0 + 1.5 * c**2), v0 / w0])
    s1 = solve_ivp(rhs_aug, [eps, (1.0 - f_sub) * dpsi], np.concatenate([y0 + dy0 * eps, +eps * f0]),
                   rtol=1e-13, atol=1e-15)
    s2 = solve_ivp(rhs_aug, [-eps, -f_sub * dpsi], np.concatenate([y0 - dy0 * eps, -eps * f0]),
                   rtol=1e-13, atol=1e-15)
    I_invw, I_Uw, I_uvw, I_Euw, I_vw = s1.y[2:, -1] - s2.y[2:, -1]
    v_mean = I_vw / I_invw
    w1 = s1.y[0, -1]
    M1 = w1 / w0
    Delta_shock = c**2 * (0.5 * (M1**2 - 1.0 / M1**2) - 2.0 * np.log(M1))
    alpha_dir = -(2.0 / 3.0) * (M / b) * (I_Uw / I_invw)
    alpha_shk3 = (4.0 / 9.0) * (M**2) * (Delta_shock / I_invw)

    alpha_hlf_dir = 1.5 * v_mean * alpha_dir
    if compute_hlf:
        def rhs_stress(psi, y):
            d = scaled_rhs(psi, y[:2], b, M)
            w, V = y[0], y[1]
            U = (w - 1.0) - V / B
            v = 1.0 + V / B
            u = U / B
            return np.array([d[0], d[1], u * (v - v_mean) / w])
        fs0 = np.array([u0 * (v0 - v_mean) / w0])
        ss1 = solve_ivp(rhs_stress, [eps, (1.0 - f_sub) * dpsi], np.concatenate([y0 + dy0 * eps, +eps * fs0]),
                        rtol=1e-13, atol=1e-15)
        ss2 = solve_ivp(rhs_stress, [-eps, -f_sub * dpsi], np.concatenate([y0 - dy0 * eps, -eps * fs0]),
                        rtol=1e-13, atol=1e-15)
        I_stress = ss1.y[2, -1] - ss2.y[2, -1]
        alpha_hlf_dir = (M**2) * (I_stress / I_invw)

    return {
        "M": M, "T0": 1.0 / M**2, "m": m, "b": b, "B": B, "f_sub": f_sub, "M1": M1,
        "v_mean": v_mean, "I_invw": I_invw, "I_uvw": I_uvw, "I_Euw": I_Euw,
        "Delta_shock": Delta_shock, "alpha_dir": alpha_dir, "alpha_shk3": alpha_shk3,
        "alpha_hlf_dir": alpha_hlf_dir, "alpha_hlf_shk": 1.5 * v_mean * alpha_shk3,
        "res": np.linalg.norm(sol.fun),
    }


# ==============================================================================
# PART 2: MULTI-SPECIES SAHA + NON-IDEAL MHD + EXACT QUENCHING BOUNDARY + X-RAYS
# ==============================================================================
def saha_K(T, chi_eV, g0, g1):
    lam_e_inv3 = (2.0 * np.pi * me * kB * T / h_pl**2)**1.5
    return 2.0 * (g1 / g0) * lam_e_inv3 * np.exp(-chi_eV * eV_erg / (kB * T))


def H2_dissociation_K(T):
    D0 = 4.4781 * eV_erg
    theta_r, theta_v = 85.4, 5987.0
    mH = 1.0080 * mp
    Z_trans = (np.pi * mH * kB * T / h_pl**2)**1.5
    Z_rot = T / (2.0 * theta_r)
    Z_vib = 1.0 / (1.0 - np.exp(-theta_v / T))
    return (4.0 * Z_trans / (Z_rot * Z_vib)) * np.exp(-D0 / (kB * T))


def solve_ionization(rho, T):
    """Exact coupled H2 <-> 2H, H- <-> H + e-, and 11-element Saha charge neutrality."""
    n_H_tot = rho / (MU_H_AMU * mp)
    n_He = n_H_tot * 10.0**(10.92 - 12.0)
    K_H2 = H2_dissociation_K(T)
    K_Hm = saha_K(T, 0.7542, 1, 2)
    K_list = [(sym, n_H_tot * 10.0**(A - 12.0), saha_K(T, chi, g0, g1), amu)
              for sym, A, chi, g0, g1, amu in SPECIES]

    def charge_residual(log_ne):
        ne = 10.0**log_ne
        K_H = K_list[0][2]
        a_q = 2.0 / K_H2
        b_q = 1.0 + K_H / ne + ne / K_Hm
        n_H = 2.0 * n_H_tot / (b_q + np.sqrt(b_q**2 + 4.0 * a_q * n_H_tot))
        n_Hp = (K_H / ne) * n_H
        n_Hm = (ne / K_Hm) * n_H
        pos = n_Hp + sum(n_tot * Kv / (Kv + ne) for _, n_tot, Kv, _ in K_list[1:])
        return np.log10(pos + 1e-300) - np.log10(ne + n_Hm + 1e-300)

    log_ne = brentq(charge_residual, -20.0, np.log10(2.0 * n_H_tot) + 1.0, xtol=1e-12, rtol=1e-12)
    ne = 10.0**log_ne
    K_H = K_list[0][2]
    a_q = 2.0 / K_H2
    b_q = 1.0 + K_H / ne + ne / K_Hm
    n_H = 2.0 * n_H_tot / (b_q + np.sqrt(b_q**2 + 4.0 * a_q * n_H_tot))
    n_H2 = n_H**2 / K_H2
    n_Hp = (K_H / ne) * n_H
    n_Hm = (ne / K_Hm) * n_H
    ions = [("H+", n_Hp, 1.0080)] + [(sym + "+", n_tot * Kv / (Kv + ne), amu)
                                    for sym, n_tot, Kv, amu in K_list[1:]]
    n_n_tot = n_H + n_H2 + n_He
    n_tot_p = n_n_tot + sum(ni for _, ni, _ in ions) + ne + n_Hm
    mu_gas = rho / (n_tot_p * mp)
    m_n_eff = (n_H * 1.0080 + n_H2 * 2.0160 + n_He * 4.0026) / n_n_tot * mp
    return {
        "ne": ne, "x_e": ne / n_H_tot, "n_H_tot": n_H_tot, "n_H": n_H, "n_H2": n_H2,
        "n_He": n_He, "n_Hm": n_Hm, "n_n_tot": n_n_tot, "m_n_eff": m_n_eff,
        "mu_gas": mu_gas, "ions": ions,
    }


def self_consistent_midplane(r_cm, M1, Sigma, T):
    """Iterate (rho0, mu_gas) to self-consistency for a hydrostatic isothermal midplane."""
    Om = np.sqrt(G_grav * M1 / r_cm**3)
    rho0 = 1e-6
    for _ in range(3):
        st = solve_ionization(rho0, T)
        cs = np.sqrt(kB * T / (st["mu_gas"] * mp))
        H = cs / Om
        rho0 = Sigma / (np.sqrt(2.0 * np.pi) * H)
    P0 = rho0 * cs**2
    return Om, cs, H, rho0, P0


def compute_diffusivities(rho, T, B, xe_floor=0.0, sv_en_mult=1.0):
    """Exact multi-species conductivity tensor -> Ohmic, Hall, Ambipolar diffusivities [cm^2/s]."""
    st = solve_ionization(rho, T)
    n_n = st["n_n_tot"]
    m_n = st["m_n_eff"]
    sv_en = sv_en_mult * 8.28e-10 * np.sqrt(T)  # Draine, Roberge & Dalgarno (1983)
    sv_in = 1.9e-9                              # Draine, Roberge & Dalgarno (1983)

    if xe_floor > st["x_e"]:
        ne = xe_floor * st["n_H_tot"]
        n_Hm = 0.0
        m_i_rep = 24.0 if xe_floor < 1.5e-4 else 1.0080
        ions = [("X+", ne, m_i_rep)]
    else:
        ne = st["ne"]
        n_Hm = st["n_Hm"]
        ions = st["ions"]

    n_i_tot = sum(ni for _, ni, _ in ions)
    nu_en = n_n * sv_en
    lam_D = np.sqrt(kB * T / (4.0 * np.pi * (ne + 1e-30) * e_esu**2))
    b_min = max(e_esu**2 / (3.0 * kB * T), h_pl / np.sqrt(12.0 * me * kB * T))
    lnLam = max(2.0, np.log(lam_D / b_min))
    nu_ei = (4.0 * np.sqrt(2.0 * np.pi) / 3.0) * n_i_tot * e_esu**4 * lnLam / (np.sqrt(me) * (kB * T)**1.5)
    nu_e = nu_en + nu_ei
    beta_e = (e_esu * abs(B) / (me * c_light)) / nu_e

    c_e = ne * e_esu**2 / (me * nu_e)
    sig_O = c_e
    sig_P = c_e / (1.0 + beta_e**2)
    sig_H = -c_e * beta_e / (1.0 + beta_e**2)

    if n_Hm > 0.0:
        m_Hm = 1.0080 * mp
        nu_Hm = (m_n / (m_Hm + m_n)) * n_n * sv_in
        b_Hm = (e_esu * abs(B) / (m_Hm * c_light)) / nu_Hm
        c_Hm = n_Hm * e_esu**2 / (m_Hm * nu_Hm)
        sig_O += c_Hm
        sig_P += c_Hm / (1.0 + b_Hm**2)
        sig_H += -c_Hm * b_Hm / (1.0 + b_Hm**2)

    for _, ni, amu in ions:
        m_i = amu * mp
        nu_in = (m_n / (m_i + m_n)) * n_n * sv_in
        bi = (e_esu * abs(B) / (m_i * c_light)) / nu_in
        ci = ni * e_esu**2 / (m_i * nu_in)
        sig_O += ci
        sig_P += ci / (1.0 + bi**2)
        sig_H += +ci * bi / (1.0 + bi**2)

    sig_perp2 = sig_P**2 + sig_H**2
    eta_O = c_light**2 / (4.0 * np.pi * sig_O)
    eta_P = c_light**2 / (4.0 * np.pi) * (sig_P / sig_perp2)
    eta_H = c_light**2 / (4.0 * np.pi) * (-sig_H / sig_perp2)
    eta_A = max(0.0, eta_P - eta_O)
    return {
        "eta_O": eta_O, "eta_H": eta_H, "eta_A": eta_A, "eta_P": eta_P,
        "beta_e": beta_e, "x_e_eff": ne / st["n_H_tot"], "state": st,
    }


def mri_marginal_margin(LamO, LamH_signed, LamA, K_min):
    """Exact analytic Wardle & Salmeron (2012) marginal stability margin K_crit^2 - K_min^2.
    Linearly unstable for modes with K >= K_min iff margin > 0."""
    chi_P = (1.0 / LamO if LamO > 0 else 0.0) + (1.0 / LamA if LamA > 0 else 0.0)
    chi_H = 1.0 / LamH_signed if (np.isfinite(LamH_signed) and LamH_signed != 0.0) else 0.0
    if 2.0 + chi_H <= 0.0:
        return -1.0
    denom = chi_P**2 + (2.0 + chi_H) * (0.5 + chi_H)
    if denom <= 0.0:
        return 1e10
    K_crit2 = 1.5 * (2.0 + chi_H) / denom
    return K_crit2 - K_min**2


def mri_growth_exact(LamO, LamH_signed, LamA, K_min=0.0, q_shear=1.5):
    """Exact 4x4 Wardle & Salmeron (2012) linear vertical-mode MRI/HSI dispersion relation."""
    chi_P = (1.0 / LamO if LamO > 0 else 0.0) + (1.0 / LamA if LamA > 0 else 0.0)
    chi_H = 1.0 / LamH_signed if (np.isfinite(LamH_signed) and LamH_signed != 0.0) else 0.0

    def max_re(K):
        M = np.array([
            [0.0, 2.0, 1j * K, 0.0],
            [-(2.0 - q_shear), 0.0, 0.0, 1j * K],
            [1j * K, 0.0, -chi_P * K**2, -chi_H * K**2],
            [0.0, 1j * K, -q_shear + chi_H * K**2, -chi_P * K**2],
        ], dtype=complex)
        return np.max(np.real(np.linalg.eigvals(M)))

    Ks = np.logspace(max(-4.0, np.log10(max(K_min, 1e-4))), 4.0, 601)
    if K_min > 0.0:
        Ks = np.unique(np.concatenate([[K_min], Ks[Ks >= K_min]]))
    gs = np.array([max_re(K) for K in Ks])
    idx = np.argmax(gs)
    return gs[idx], Ks[idx]


def find_T_quench(r_cm, M1, Sigma, beta0, mode="O", kmin_mult=np.pi):
    """Exact linear quenching temperature T_quench [K] where K_crit(T) = K_min = kmin_mult * vA/cs."""
    def f(T):
        Om, cs, H, rho0, P0 = self_consistent_midplane(r_cm, M1, Sigma, T)
        Bz = np.sqrt(8.0 * np.pi * P0 / beta0)
        vA = Bz / np.sqrt(4.0 * np.pi * rho0)
        d = compute_diffusivities(rho0, T, Bz)
        LO = vA**2 / (d["eta_O"] * Om)
        LH = vA**2 / (abs(d["eta_H"]) * Om)
        LA = vA**2 / (d["eta_A"] * Om + 1e-300)
        LH_s = 1e30 if mode == "O" else (+LH if mode == "H+" else -LH)
        return mri_marginal_margin(LO, LH_s, LA, kmin_mult * (vA / cs))
    return brentq(f, 1000.0, 6000.0, xtol=0.05)


def xray_ionization_rate(r, Sigma_above, L_X, kT_X_keV=8.0, H_over_r=0.005):
    """Boundary-layer X-ray ionization rate zeta_X [s^-1/H] (Morrison & McCammon 1983; Glassgold+1997)."""
    if L_X <= 0.0:
        return 0.0
    W_ion = 37.0 * eV_erg
    sigma_pe = 2.27e-22 * (kT_X_keV)**(-2.485)
    Sigma_pe = MU_H_AMU * mp / sigma_pe
    sigma_T_H = 1.17 * sigma_T
    Sigma_T = MU_H_AMU * mp / sigma_T_H
    albedo = sigma_T_H / (sigma_T_H + sigma_pe)
    zeta_0 = H_over_r * (L_X / (4.0 * np.pi * r**2 * W_ion)) * sigma_pe
    z_dir = zeta_0 * np.exp(-Sigma_above / (Sigma_pe * H_over_r))
    z_sct = zeta_0 * (0.5 * albedo) * np.exp(-Sigma_above / (Sigma_pe + Sigma_T))
    return z_dir + z_sct


def vertical_profile_and_conductance(r, M1, Sigma, T_mid, T_surf, Bz, L_X=0.0, kT_X=8.0, sv_en_mult=1.0):
    """Vertical stratification z/H = 0..5, Elsasser numbers at wind base beta_loc=1, and Ohmic conductance."""
    Om, cs_m, H, rho0, P0 = self_consistent_midplane(r, M1, Sigma, T_mid)

    zH_grid = np.linspace(0.0, 5.0, 201)
    inv_O = np.zeros_like(zH_grid)
    inv_P = np.zeros_like(zH_grid)
    LO = np.zeros_like(zH_grid)
    LH = np.zeros_like(zH_grid)
    LA = np.zeros_like(zH_grid)
    beta_v = np.zeros_like(zH_grid)

    for i, zH in enumerate(zH_grid):
        Sig_ab = 0.5 * Sigma * erfc(zH / np.sqrt(2.0))
        T_loc = min(T_mid, T_surf * (1.0 + 0.75 * 0.05 * Sig_ab)**0.25)
        rho = rho0 * np.exp(-0.5 * zH**2)
        n_H_tot = rho / (MU_H_AMU * mp)
        if L_X > 0.0:
            zeta_X = xray_ionization_rate(r, Sig_ab, L_X, kT_X_keV=kT_X, H_over_r=H / r)
            alpha_rec = 3.0e-12 * (T_loc / 1000.0)**(-0.7)
            xe_X = min(1.0, np.sqrt(zeta_X / (alpha_rec * n_H_tot)))
        else:
            xe_X = 0.0
        d = compute_diffusivities(rho, T_loc, Bz, xe_floor=xe_X, sv_en_mult=sv_en_mult)
        vA2 = Bz**2 / (4.0 * np.pi * rho)
        LO[i] = vA2 / (d["eta_O"] * Om)
        LH[i] = vA2 / (abs(d["eta_H"]) * Om + 1e-300)
        LA[i] = vA2 / (d["eta_A"] * Om + 1e-300)
        beta_v[i] = 8.0 * np.pi * rho * kB * T_loc / (d["state"]["mu_gas"] * mp * Bz**2)
        inv_O[i] = 1.0 / d["eta_O"]
        inv_P[i] = 1.0 / d["eta_P"]

    idx_w = np.where(beta_v <= 1.0)[0]
    iw = max(10, idx_w[0] if len(idx_w) > 0 else len(zH_grid) - 1)
    I_inv_O = 2.0 * trapezoid(inv_O[:iw + 1], zH_grid[:iw + 1] * H)
    I_inv_P = 2.0 * trapezoid(inv_P[:iw + 1], zH_grid[:iw + 1] * H)
    return {
        "I_inv_O": I_inv_O, "I_inv_P": I_inv_P, "z_w_H": zH_grid[iw], "H": H, "P0": P0, "Om": Om,
        "LO_0": LO[0], "LH_0": LH[0], "LA_0": LA[0], "beta_0": beta_v[0],
        "LO_w": LO[iw], "LH_w": LH[iw], "LA_w": LA[iw],
    }


def upsilon_lesur_scepi(beta0, C_ups=40.0):
    """Two-face dimensionless wind torque parameter Upsilon = (T_yz|_top - T_yz|_bot)/P_0
    from Lesur (2021, Eq. 5.3; C_ups = 40 +- 30) and Scepi et al. (2018b; 2*q_surf ~ 75.5):
    Mdot_dw = 4 * pi * r * P_0 * Upsilon / Omega."""
    return (C_ups / beta0) * ((beta0 / 4.7e4)**2 + 1.0)**0.3


# ==============================================================================
# PART 4: CARBON PHOTOIONIZATION EQUILIBRIUM & C IV 1548/1551 SOBOLEV OPACITY
# ==============================================================================
VFKY_H_HE = {
    "HI":   (13.60, 50000., 0.4298, 5.475e4, 32.88, 2.963, 0.0,   0.0,    0.0),
    "HeII": (54.42, 50000., 1.720,  1.369e4, 32.88, 2.963, 0.0,   0.0,    0.0),
}
VFKY_C = [
    (11.26, 291.0,  2.144,   502.7,   62.16,  5.101, 0.09157, 1.133,    1.607),   # C I
    (24.38, 307.6,  0.4058,  8.709,  126.1,   8.578, 2.093,  49.29,     3.234),   # C II
    (47.89, 328.9,  4.614, 15390.0,    1.737, 15.93, 5.922,   0.004378, 0.02528), # C III
    (64.49, 352.2,  3.506,   106.8,   14.36,  7.457, 0.0,     0.0,      0.0),     # C IV
    (392.1, 50000., 46.24,   234.4,   21.83,  2.581, 0.0,     0.0,      0.0),     # C V
    (490.0, 50000., 15.48,  1521.0,   32.88,  2.963, 0.0,     0.0,      0.0),     # C VI
]
BADNELL_RR_H_HE = {
    "HI":   (8.318e-11, 0.7472, 2.965e0, 7.001e5, 0.0, 0.0),
    "HeII": (1.818e-10, 0.7492, 1.017e1, 2.786e6, 0.0, 0.0),
}
BADNELL_RR_C = {
    6: (5.337e-10, 0.7485, 9.502e1,  2.517e7, 0.0,    0.0),     # C VII -> C VI
    5: (2.044e-10, 0.6742, 2.647e2,  2.773e7, 0.0,    0.0),     # C VI  -> C V
    4: (4.798e-11, 0.4834, 1.355e3,  1.872e7, 0.0,    0.0),     # C V   -> C IV
    3: (1.120e-10, 0.6737, 1.115e2,  5.938e6, 0.0,    0.0),     # C IV  -> C III
    2: (2.067e-09, 0.8012, 1.643e-1, 2.172e6, 0.0427, 6.341e4), # C III -> C II
    1: (2.995e-09, 0.7849, 6.670e-3, 1.943e6, 0.1597, 4.955e4), # C II  -> C I
}
VF96_RR_C = {
    6: (6.556e-10, 0.7567, 6.523e1, 2.446e7),
    5: (2.765e-10, 0.6858, 1.535e2, 2.556e7),
    4: (8.540e-11, 0.5247, 5.014e2, 1.479e7),
}
MAZZOTTA_DR_C = {
    1: [(1.0422e-9, 12.57), (5.8484e-10, 162.90), (5.6306e-11, 6.30)],
    2: [(4.6178e-12, 0.49), (2.8234e-9, 11.78)],
    3: [(5.3858e-10, 185.96), (1.5056e-9, 17.99), (6.0332e-10, 2.41)],
    4: [(1.4008e-8, 287.34)],
    5: [(3.0424e-8, 297.44)],
    6: [],
}

K_CIV_1548 = (np.pi * e_esu**2 / (me * c_light)) * 0.190 * 1.548204e-5
K_CIV_DBL = (np.pi * e_esu**2 / (me * c_light)) * (0.190 * 1.548204e-5 + 0.0952 * 1.550784e-5)


def sigma_vfky_eval(E_eV, params):
    Eth, _, E0, sig0, ya, P, yw, y0, y1 = params
    E = np.asarray(E_eV, dtype=float)
    out = np.zeros_like(E)
    m = E >= Eth
    if np.any(m):
        x = E[m] / E0 - y0
        y = np.sqrt(x**2 + y1**2)
        out[m] = sig0 * 1e-18 * ((x - 1.0)**2 + yw**2) * y**(0.5 * P - 5.5) * (1.0 + np.sqrt(y / ya))**(-P)
    return out


def sigma_pi_C(i, E_eV, include_Kshell=True):
    out = sigma_vfky_eval(E_eV, VFKY_C[i])
    if include_Kshell and i <= 3:
        Emax = VFKY_C[i][1]
        E = np.asarray(E_eV, dtype=float)
        mk = E >= Emax
        if np.any(mk):
            _, _, E0k, sig0k, yak, Pk, _, _, _ = VFKY_C[4]
            Ek = E[mk] * (392.1 / Emax)
            xk = Ek / E0k
            Fyk = (xk - 1.0)**2 * xk**(0.5 * Pk - 5.5) * (1.0 + np.sqrt(xk / yak))**(-Pk)
            out[mk] += sig0k * 1e-18 * Fyk
    return out


def alpha_rr_badnell(params, T_K):
    A, B, T0, T1, C, T2 = params
    Beff = B + (C * np.exp(-T2 / T_K) if C != 0.0 else 0.0)
    s0, s1 = np.sqrt(T_K / T0), np.sqrt(T_K / T1)
    return A / (s0 * (1.0 + s0)**(1.0 - Beff) * (1.0 + s1)**(1.0 + Beff))


def alpha_tot_C(j, T_K):
    T_eV = kB * T_K / eV_erg
    rr = alpha_rr_badnell(BADNELL_RR_C[j], T_K)
    dr = sum(ck * np.exp(-Ek / T_eV) for ck, Ek in MAZZOTTA_DR_C[j]) / (T_eV**1.5)
    return rr + dr


def sed_bremss(E_eV, L_X, kT_keV=8.0, E_min=13.6, E_max=50000.0):
    kT_eV = kT_keV * 1000.0
    norm = kT_eV * (np.exp(-E_min / kT_eV) - np.exp(-E_max / kT_eV))
    return (L_X / norm) * np.exp(-E_eV / kT_eV)


def sed_blackbody(E_eV, L_bb, kT_eV):
    x = np.asarray(E_eV, dtype=float) / kT_eV
    norm = kT_eV * (np.pi**4 / 15.0)
    with np.errstate(over="ignore"):
        ex = np.where(x < 500.0, np.exp(x) - 1.0, np.inf)
    return (L_bb / norm) * (x**3 / ex)


def evaluate_wind_civ(M1_ms, R_wd, r_w, Mdot_in, lam, sed_fn, T_e=3e4, f_cl=1.0,
                      include_Kshell=True, eta_v_override=None):
    """Solve 7-stage Carbon photoionization equilibrium and C IV 1548/1551 A Sobolev optical depth
    across [R_wd, r_w] in the self-similar Blandford-Payne MHD wind."""
    M1 = M1_ms * M_sun
    xi_w = 1.0 / (2.0 * (lam - 1.0))
    vK0 = np.sqrt(G_grav * M1 / R_wd)
    eta_v = np.sqrt(2.0 * lam - 3.0) if eta_v_override is None else eta_v_override

    E_grid = np.geomspace(11.0, 50000.0, 1200)
    lnE = np.log(E_grid)
    L_E = sed_fn(E_grid)
    m_ion = (E_grid >= 13.6) & (E_grid <= 13600.0)
    L_ion = trapezoid(L_E[m_ion] * E_grid[m_ion], lnE[m_ion])

    phot1_lnE = (L_E * E_grid) / (4.0 * np.pi * E_grid * eV_erg)
    G1_C = np.array([trapezoid(phot1_lnE * sigma_pi_C(i, E_grid, include_Kshell), lnE) for i in range(6)])
    G1_HI = trapezoid(phot1_lnE * sigma_vfky_eval(E_grid, VFKY_H_HE["HI"]), lnE)
    G1_HeII = trapezoid(phot1_lnE * sigma_vfky_eval(E_grid, VFKY_H_HE["HeII"]), lnE)
    a_C = np.array([alpha_tot_C(i + 1, T_e) for i in range(6)])
    a_HI = alpha_rr_badnell(BADNELL_RR_H_HE["HI"], T_e)
    a_HeII = alpha_rr_badnell(BADNELL_RR_H_HE["HeII"], T_e)

    r_grid = np.geomspace(R_wd, r_w, 160)
    nH_a = np.zeros_like(r_grid)
    fCIV_a = np.zeros_like(r_grid)
    xi_a = np.zeros_like(r_grid)
    tau_sob_a = np.zeros_like(r_grid)
    tau_f1_a = np.zeros_like(r_grid)
    nHI_a = np.zeros_like(r_grid)
    nHeII_a = np.zeros_like(r_grid)
    vw_a = np.zeros_like(r_grid)

    for k, r in enumerate(r_grid):
        Mdot_r = Mdot_in * (r / R_wd)**xi_w
        vw = eta_v * vK0 * (r / R_wd)**(-0.5)
        nH = xi_w * Mdot_r / (4.0 * np.pi * MU_H_AMU * mp * r**2 * vw)
        nH_loc = nH / f_cl
        ne = 1.17 * nH_loc
        ratios = (G1_C / r**2) / (ne * a_C)
        lp = np.zeros(7)
        for i in range(6):
            lp[i + 1] = lp[i] + np.log(max(ratios[i], 1e-300))
        lp -= np.max(lp)
        pops = np.exp(lp)
        pops /= np.sum(pops)

        fHI = (ne * a_HI) / (G1_HI / r**2 + ne * a_HI)
        fHeII = (ne * a_HeII) / (G1_HeII / r**2 + ne * a_HeII)

        nH_a[k] = nH
        fCIV_a[k] = pops[3]
        xi_a[k] = L_ion / (nH_loc * r**2)
        vw_a[k] = vw
        tau_sob_a[k] = K_CIV_1548 * (A_CARBON * nH * pops[3]) * (r / vw)
        tau_f1_a[k] = K_CIV_1548 * (A_CARBON * nH) * (r / vw)
        nHI_a[k] = nH * fHI
        nHeII_a[k] = 0.0832 * nH * fHeII

    N_H = trapezoid(nH_a, r_grid)
    N_CIV = trapezoid(A_CARBON * nH_a * fCIV_a, r_grid)
    N_HI = trapezoid(nHI_a, r_grid)
    N_HeII = trapezoid(nHeII_a, r_grid)
    tau_cont_136 = N_HI * sigma_vfky_eval(13.61, VFKY_H_HE["HI"])
    tau_cont_645 = (N_HI * sigma_vfky_eval(64.5, VFKY_H_HE["HI"])
                    + N_HeII * sigma_vfky_eval(64.5, VFKY_H_HE["HeII"]))
    return {
        "N_H": N_H, "N_CIV": N_CIV, "fCIV_col": N_CIV / (A_CARBON * N_H),
        "xi_in": xi_a[0], "xi_out": xi_a[-1],
        "tau_f1_col": K_CIV_1548 * (A_CARBON * N_H) / vw_a[0],
        "tau_f1_max": np.max(tau_f1_a),
        "tau_sob_max": np.max(tau_sob_a),
        "tau_dbl_2r": (K_CIV_DBL / K_CIV_1548) * 2.0 * np.max(tau_sob_a),
        "tau_col": K_CIV_1548 * N_CIV / vw_a[0],
        "tau_cont_136": float(tau_cont_136), "tau_cont_645": float(tau_cont_645),
        "tau_T": 1.17 * N_H * sigma_T,
    }


# ==============================================================================
# MAIN VERIFICATION EXECUTION
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 96)
    print("PC-000081 VERIFICATION SUITE (REV 2): ANGULAR-MOMENTUM TRANSPORT IN WHITE DWARF DISKS")
    print("=" * 96)

    # --------------------------------------------------------------------------
    # SECTION 1A: LEMMA 1 (NEGATIVE-BERNOULLI NO-GO) VS SPRUIT+1987 E=0 BRANCH
    # --------------------------------------------------------------------------
    print("\n[PART 1A] LEMMA 1 BERNOULLI DICHOTOMY & SPRUIT, MATSUDA, INOUE & SAWADA (1987) ADIABATIC BRANCH")
    print("  1. Direct 4-ODE verification of w*E' = u*E => E_fin = E_init * exp(int (u/w) dpsi):")
    bernoulli_tests = [
        ("Cold thin DN (E < 0, M=100, g=5/3, n_r=1/2)", 80.0, 5.0 / 3.0, 0.5, -1e-4, 0.9999, 1e-4, 1.0),
        ("Cold thin DN (E < 0, M=200, g=1.4, n_r=3/2)", 150.0, 1.4, 1.5, -2e-5, 0.9999, 2.5e-5, 1.0),
        ("Hot unbound  (E > 0, g=1.4, n_r=3/2)       ", 2.0, 1.4, 1.5, -0.05, 0.85, 0.30, 1.0),
        ("Zero-Bernoulli (E = 0, g=1.35, n_r=3/2)    ", 0.577, 1.35, 1.5, -0.02, 0.80,
         ((1.35 - 1.0) / 1.35) * (1.0 - 0.5 * (0.02**2 + 0.80**2)), 1.0),
    ]
    for lbl, B, gam, n_r, u0, v0, p0, s0 in bernoulli_tests:
        def aug4(psi, y):
            d = full_4ode_adiabatic_rhs(psi, y[:4], B, gam, n_r)
            return np.array([d[0], d[1], d[2], d[3], y[0] / (y[1] + B * y[0])])
        E0 = 0.5 * (u0**2 + v0**2) + (gam / (gam - 1.0)) * (p0 / s0) - 1.0
        sol = solve_ivp(aug4, [0.0, 0.05], np.array([u0, v0, p0, s0, 0.0]), rtol=1e-13, atol=1e-15)
        uf, vf, pf, sf, I_uw = sol.y[:, -1]
        Ef = 0.5 * (uf**2 + vf**2) + (gam / (gam - 1.0)) * (pf / sf) - 1.0
        sw_err = abs((sf * (vf + B * uf)) / (s0 * (v0 + B * u0)) - 1.0)
        assert sw_err < 1e-12
        if abs(E0) > 1e-12:
            rel_err = abs(Ef - E0 * np.exp(I_uw)) / abs(E0)
            assert rel_err < 1e-12
            print(f"    {lbl}: E0={E0:+.6f}, I_uw={I_uw:+.3e}, |Ef-E0*exp(I_uw)|/|E0|={rel_err:.2e}")
        else:
            E_max = np.max(np.abs(0.5 * (sol.y[0]**2 + sol.y[1]**2)
                                  + (gam / (gam - 1.0)) * (sol.y[2] / sol.y[3]) - 1.0))
            assert E_max < 1e-12
            print(f"    {lbl}: E0={E0:+.2e}, I_uw={I_uw:+.3e}, max|E(psi)|={E_max:.2e}")

    # Large-m analytic gamma_max from E = 0 + sonic condition B^2 = 2/(g-1) - 2*(n_r+1)/g - 1 > 0
    gmax_inf_nr15 = np.sqrt(6.0) - 1.0
    gmax_inf_nr05 = np.sqrt(3.0)
    print(f"\n  2. Exact Zero-Bernoulli (E = 0) Adiabatic Spiral-Shock Branch (Spruit 1987; SMIS87):")
    print(f"     Large-m analytic cutoffs: n_r=3/2 (H ~ r): gamma_max = sqrt(6)-1 = {gmax_inf_nr15:.6f} (~1.45); "
          f"n_r=1/2 (const h): gamma_max = sqrt(3) = {gmax_inf_nr05:.6f}")

    # Nonlinear m = 2 adiabatic BVP (n_r = 3/2: SMIS87 Fig. 3 / Spruit 1987 Fig. 2)
    print("     Exact nonlinear m = 2 adiabatic BVP (n_r = 3/2, constant H/r; SMIS87 Fig. 3 / Spruit87 Fig. 2):")
    ad_nr15 = {}
    for g_val, Bg in [(1.10, 3.05), (1.20, 1.67), (1.35, 0.57), (1.40, 0.14)]:
        r = solve_adiabatic_bvp_gamma(g_val, 1.5, Bg, 0.35, m=2)
        assert r["res"] < 1e-12 and r["mom_err"] < 1e-12 and r["I_uw"] < 0.0 and r["dS_ratio"] > 1.0
        ad_nr15[g_val] = r
        print(f"       gamma={r['gamma']:.3f}: B={r['B']:.5f} (theta={r['theta_deg']:5.2f} deg), M1={r['M1']:.4f}, "
              f"x=<c_iso^2/vK^2>={r['x_mean']:.4f} (M_iso={r['M_iso']:.2f}, H/r={r['H_r']:.3f}), "
              f"alpha_eff={r['alpha_eff']:.4e}, dS>1:{r['dS_ratio']:.4f}")
    r_cut15 = solve_adiabatic_bvp_fixed_B(np.tan(np.radians(0.2)), 1.5, 1.409, 0.35, m=2)
    assert r_cut15["res"] < 1e-12 and 1.409 < r_cut15["gamma"] < gmax_inf_nr15
    print(f"       m=2 cutoff (theta=0.2 deg): gamma_max(m=2, n_r=3/2) = {r_cut15['gamma']:.5f} < sqrt(6)-1 = {gmax_inf_nr15:.5f}")

    # Nonlinear m = 2 adiabatic BVP (n_r = 1/2: SMIS87 Fig. 1 / Spruit 1987 Fig. 3 & p. 179)
    print("     Exact nonlinear m = 2 adiabatic BVP (n_r = 1/2, 2D const-h; SMIS87 Fig. 1 / Spruit87 p. 179):")
    for g_val, Bg in [(1.10, 3.25), (1.37, 0.95), (1.50, 0.45)]:
        r = solve_adiabatic_bvp_gamma(g_val, 0.5, Bg, 0.35, m=2)
        assert r["res"] < 1e-12 and r["mom_err"] < 1e-12 and r["I_uw"] < 0.0 and r["dS_ratio"] > 1.0
        if abs(g_val - 1.37) < 1e-6:
            assert abs(r["M1"] - 1.3838) < 5e-4 and abs(r["theta_deg"] - 43.52) < 0.1
        print(f"       gamma={r['gamma']:.3f}: B={r['B']:.5f} (theta={r['theta_deg']:5.2f} deg), M1={r['M1']:.4f}, "
              f"x=<c_iso^2/vK^2>={r['x_mean']:.4f} (M_iso={r['M_iso']:.2f}, H/r={r['H_r']:.3f}), "
              f"alpha_eff={r['alpha_eff']:.4e}, dS>1:{r['dS_ratio']:.4f}")
    r_cut05_1 = solve_adiabatic_bvp_fixed_B(np.tan(np.radians(1.0)), 0.5, 1.594, 0.35, m=2)
    r_cut05_02 = solve_adiabatic_bvp_fixed_B(np.tan(np.radians(0.2)), 0.5, 1.597, 0.35, m=2)
    assert r_cut05_1["res"] < 1e-12 and r_cut05_02["res"] < 1e-12
    assert 1.593 < r_cut05_1["gamma"] < 1.597 and 1.596 < r_cut05_02["gamma"] < 1.601
    print(f"       m=2 cutoff: theta=1.0 deg -> gamma={r_cut05_1['gamma']:.5f}, theta=0.2 deg -> gamma={r_cut05_02['gamma']:.5f} "
          f"(SMIS87 p. 519: 1.595; m->inf: sqrt(3)={gmax_inf_nr05:.5f})")

    # Dwarf nova thin-disk Bernoulli constant & SMIS87 Eq. (2b) adiabatic trapping rate K vs Mdot_E
    print("\n  3. Why Real Dwarf Nova Disks Lie Strictly in Lemma 1's Cold, Negative-Bernoulli (E < 0) Regime:")
    for state, M_lo, M_hi, gam in [
        ("Outburst   (M= 36.6.. 80.2, gamma=5/3)", 36.6, 80.2, 5.0 / 3.0),
        ("Quiescence (M=156.4..553.1, gamma=7/5)", 156.4, 553.1, 1.4),
        ("Quiescence (M=156.4..553.1, gamma=1.1)", 156.4, 553.1, 1.1),
    ]:
        c_nr = gam / (gam - 1.0) - 1.25  # n_r = 3/2 hydrostatic disk
        E_lo, E_hi = -0.5 + c_nr / M_hi**2, -0.5 + c_nr / M_lo**2
        g_req_lo = 1.0 + 1.0 / (0.5 * M_hi**2 + 0.25)
        g_req_hi = 1.0 + 1.0 / (0.5 * M_lo**2 + 0.25)
        assert E_lo < -0.499 and E_hi < -0.499
        print(f"     {state}: E in [{E_lo:.6f}, {E_hi:.6f}] < 0; gamma_req(E=0) in [{g_req_lo:.7f}, {g_req_hi:.7f}]")

    M1_ss_chk = 0.81 * M_sun
    R_wd_ss_chk = R_wd_nauenberg(0.81)
    r0_chk = 1.0e10
    K_005 = 4.0 * np.sqrt(np.pi * sigma_SB * (1.4 - 1.0)) * (1.5 * mp / kB)**2 * (G_grav * M1_ss_chk)**1.75 * 0.05**(-0.5) * r0_chk**(-0.25)
    K_100 = 4.0 * np.sqrt(np.pi * sigma_SB * (1.4 - 1.0)) * (1.5 * mp / kB)**2 * (G_grav * M1_ss_chk)**1.75 * 1.0**(-0.5) * r0_chk**(-0.25)
    Mdot_E_005 = 4.0 * np.pi * R_wd_ss_chk * c_light / 0.05
    Mdot_E_100 = 4.0 * np.pi * R_wd_ss_chk * c_light / 1.0
    assert K_005 / Mdot_E_005 > 1e5 and K_100 / Mdot_E_100 > 1e5
    print(f"     SMIS87 Eq. (2b) adiabatic threshold K (SS Cyg, r0=1e10 cm, gamma=1.4, mu=1.5):")
    print(f"       kappa=0.05 cm^2/g: K={K_005:.2e} g/s, Mdot_E={Mdot_E_005:.2e} g/s, K/Mdot_E={K_005/Mdot_E_005:.2e}, Mdot_q/K={3e15/K_005:.2e}")
    print(f"       kappa=1.00 cm^2/g: K={K_100:.2e} g/s, Mdot_E={Mdot_E_100:.2e} g/s, K/Mdot_E={K_100/Mdot_E_100:.2e}, Mdot_q/K={3e15/K_100:.2e}")

    # --------------------------------------------------------------------------
    # SECTION 1B: ISOTHERMAL SPIRAL-SHOCK ASYMPTOTICS & HLF16 COMPARISON
    # --------------------------------------------------------------------------
    print("\n[PART 1B] EXACT ISOTHERMAL SPIRAL-SHOCK ASYMPTOTICS & HENNEBELLE, LESUR & FROMANG (2016)")
    asymp = {}
    for m in [2, 3, 4]:
        b_inf = brentq(lambda b: homoclinic_integrals(b)[0] - 2.0 * np.pi / m, 0.5, 0.98, xtol=1e-13)
        T_v, I_invw, J_M, wm = homoclinic_integrals(b_inf)
        assert abs(I_invw - 2.0 * np.pi / m) < 1e-10
        eps3_M = 1.5 * J_M / (b_inf**3)
        C_1 = eps3_M**(1.0 / 3.0)
        C_f = (m / (2.0 * np.pi)) * b_inf * np.sqrt(2.0 * b_inf / (1.0 - b_inf)) * C_1
        C_a = (4.0 * m / (9.0 * np.pi)) * J_M / (b_inf**3)
        asymp[m] = (b_inf, wm, J_M, C_1, C_f, C_a)
        print(f"  m={m}: b_inf={b_inf:.10f}, w_max={wm:.8f}, J_M={J_M:.10f}, "
              f"C_1={C_1:.8f}, C_f={C_f:.8f}, C_alpha(SS)={C_a:.8e}, C_alpha(HLF)={1.5*C_a:.8e}")

    b_inf2, _, _, C1_2, Cf_2, Ca_2 = asymp[2]

    r5 = solve_spruit_bvp(5.0, m=2, guess=[0.735, 0.149])
    g_down = [r5["b"], r5["f_sub"]]
    T0_hlf_list = [0.012, 0.024, 0.04, 0.06, 0.10, 0.15, 0.17, 0.18]
    M_down = sorted([1.0 / np.sqrt(t) for t in T0_hlf_list if 1.0 / np.sqrt(t) < 5.0], reverse=True)
    M_up = sorted([1.0 / np.sqrt(t) for t in T0_hlf_list if 1.0 / np.sqrt(t) >= 5.0]
                  + [10.0, 20.0, 50.0, 100.0, 300.0, 1000.0, 1e4, 1e5, 1e6])

    bvp_all = {}
    cur_M = 5.0
    for M_t in M_down:
        for Ms in np.linspace(cur_M, M_t, 5)[1:]:
            rs = solve_spruit_bvp(Ms, m=2, guess=g_down, compute_hlf=(abs(Ms - M_t) < 1e-9))
            assert rs["res"] < 1e-11
            g_down = [rs["b"], rs["f_sub"]]
        bvp_all[M_t] = rs
        cur_M = M_t

    prev_st = (r5["b"], r5["f_sub"], 5.0)
    bvp_all[5.0] = r5
    for M_t in M_up:
        if abs(M_t - 5.0) < 1e-9:
            continue
        bp, fp, Mp = prev_st
        g = [b_inf2 - (b_inf2 - bp) * (Mp / M_t)**(1.0 / 3.0), fp * (Mp / M_t)**(1.0 / 3.0)]
        rs = solve_spruit_bvp(M_t, m=2, guess=g, compute_hlf=True)
        assert rs["res"] < 1e-12
        assert abs(rs["I_uvw"]) < 1e-11
        if M_t <= 1000.0:
            rel_E = abs(rs["I_Euw"] - rs["Delta_shock"]) / rs["Delta_shock"]
            assert rel_E < 5e-4
            assert abs(rs["alpha_hlf_dir"] / (1.5 * rs["v_mean"] * rs["alpha_dir"]) - 1.0) < 1e-6
        prev_st = (rs["b"], rs["f_sub"], M_t)
        bvp_all[M_t] = rs

    r_hlf17 = bvp_all[1.0 / np.sqrt(0.17)]
    r_hlf18 = bvp_all[1.0 / np.sqrt(0.18)]
    assert abs(r_hlf17["B"] - 1.0) < 1e-3, f"HLF16 T0=0.17 check failed: B={r_hlf17['B']}"

    M_sorted = sorted(bvp_all.keys())
    rows = [bvp_all[M] for M in M_sorted]
    def a_hlf_best(r):
        return r["alpha_hlf_shk"] if r["M"] >= 1e4 else r["alpha_hlf_dir"]

    print("\n  Unified m = 2 BVP: HLF16 Thick-Disc Regime (T0=0.18..0.012, M=2.36..9.13) -> Thin-Disc Limit (M=1e6):")
    print(f"  {'T0':>9s} | {'M':>8s} | {'B':>9s} | {'B/M':>8s} | {'M1-1':>8s} | {'a_eff(SS)':>10s} | "
          f"{'a_HLF':>10s} | {'HLF/SS':>6s} | {'-dln(aH)/dlnM':>13s} | {'dln(aH)/dlnT0':>13s}")
    for i, r in enumerate(rows):
        if i == 0:
            slM = -(np.log(a_hlf_best(rows[1])) - np.log(a_hlf_best(rows[0]))) / (np.log(rows[1]["M"]) - np.log(rows[0]["M"]))
        elif i == len(rows) - 1:
            slM = -(np.log(a_hlf_best(rows[-1])) - np.log(a_hlf_best(rows[-2]))) / (np.log(rows[-1]["M"]) - np.log(rows[-2]["M"]))
        else:
            slM = -(np.log(a_hlf_best(rows[i+1])) - np.log(a_hlf_best(rows[i-1]))) / (np.log(rows[i+1]["M"]) - np.log(rows[i-1]["M"]))
        ratio_exact = 1.5 * r["v_mean"]
        a_ss_disp = r["alpha_shk3"] if r["M"] >= 1e4 else r["alpha_dir"]
        print(f"  {r['T0']:9.2e} | {r['M']:8.2f} | {r['B']:9.4f} | {r['b']:8.5f} | {r['M1']-1:8.5f} | "
              f"{a_ss_disp:10.3e} | {a_hlf_best(r):10.3e} | {ratio_exact:6.4f} | {slM:13.3f} | {0.5*slM:13.3f}")

    r1e6 = bvp_all[1e6]
    assert abs(r1e6["b"] - b_inf2) < 2e-5
    assert abs((r1e6["M1"] - 1.0) * 1e6**(1.0 / 3.0) / C1_2 - 1.0) < 2e-3
    assert abs(r1e6["alpha_shk3"] * 1e6 / Ca_2 - 1.0) < 1e-3
    print(f"  HLF16 Fig. 4 benchmark (T0=0.17, M={r_hlf17['M']:.4f}): B={r_hlf17['B']:.5f} (theta={np.degrees(np.arctan(r_hlf17['B'])):.2f} deg), "
          f"alpha_HLF(Eq.40)={r_hlf17['alpha_hlf_dir']:.4f}, 1.5*a_eff(Keplerian stress)={1.5*r_hlf17['alpha_dir']:.4f} (HLF16 Fig.3/4: B=1.0, theta~45 deg, log10(a)~-0.88 at T0=0.18 -> {np.log10(1.5*r_hlf18['alpha_dir']):.3f}).")
    print(f"  High-M convergence (m=2, M=1e6): B/M={r1e6['b']:.8f} (limit {b_inf2:.8f}), "
          f"(M1-1)M^1/3={(r1e6['M1']-1)*1e6**(1/3):.6f} (limit {C1_2:.6f}), "
          f"a_shk*M={r1e6['alpha_shk3']*1e6:.5e} (limit {Ca_2:.5e}, err={(r1e6['alpha_shk3']*1e6/Ca_2-1)*100:+.3f}%).")

    print("\n  HLF16 Thick-Disc Interval Slopes (T0 = 0.012..0.15, M = 2.58..9.13) & Thin-Disc Verification (m = 3, 4):")
    for m_arm in [2, 3, 4]:
        bi, _, _, c1i, cfi, cai = asymp[m_arm]
        if m_arm == 2:
            r_lo, r_hi = bvp_all[1.0 / np.sqrt(0.012)], bvp_all[1.0 / np.sqrt(0.15)]
        else:
            rm_hi = solve_spruit_bvp(1e5, m=m_arm, guess=[bi - 5e-5, cfi * (1e5)**(-1.0 / 3.0)], compute_hlf=False)
            assert rm_hi["res"] < 1e-12 and abs(rm_hi["b"] - bi) < 5e-5 and abs(rm_hi["alpha_shk3"] * 1e5 / cai - 1.0) < 5e-3
            print(f"    m={m_arm} at M=100,000: B/M={rm_hi['b']:.8f} (limit {bi:.8f}), "
                  f"a_shk*M={rm_hi['alpha_shk3']*1e5:.6e} (limit {cai:.6e}, err={(rm_hi['alpha_shk3']*1e5/cai-1)*100:+.3f}%)")
            rc = solve_spruit_bvp(50.0, m=m_arm, guess=[bi - 0.02, cfi * 50.0**(-1.0 / 3.0)], compute_hlf=False)
            gc = [rc["b"], rc["f_sub"]]
            pts = {}
            for Mt in [20.0, 1.0 / np.sqrt(0.012), 1.0 / np.sqrt(0.05), 1.0 / np.sqrt(0.15)]:
                for Ms in np.linspace(rc["M"], Mt, 5)[1:]:
                    rc = solve_spruit_bvp(Ms, m=m_arm, guess=gc, compute_hlf=(abs(Ms - Mt) < 1e-9))
                    assert rc["res"] < 1e-11
                    gc = [rc["b"], rc["f_sub"]]
                pts[Mt] = rc
            r_lo, r_hi = pts[1.0 / np.sqrt(0.012)], pts[1.0 / np.sqrt(0.15)]
        pT = np.log(r_hi["alpha_hlf_dir"] / r_lo["alpha_hlf_dir"]) / np.log(0.15 / 0.012)
        assert 1.25 < pT < 1.40
        print(f"    m={m_arm} thick-disc range: alpha_HLF(T0=0.012)={r_lo['alpha_hlf_dir']:.3e} -> "
              f"alpha_HLF(T0=0.15)={r_hi['alpha_hlf_dir']:.3e} (slope T0^{pT:.2f} = M^{-2*pT:.2f})")

    a_hlf_913 = bvp_all[1.0 / np.sqrt(0.012)]["alpha_hlf_dir"]
    M_913 = 1.0 / np.sqrt(0.012)
    print("\n  Nonlinear Spiral-Shock Transport Across Benchmark Dwarf Novae (m = 2; SS alpha_eff & HLF16 alpha_HLF):")
    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        r_mid = 0.3 * R_out
        st_q = solve_ionization(1e-6, Tc_q)
        cs_q = np.sqrt(kB * Tc_q / (st_q["mu_gas"] * mp))
        vK_mid = np.sqrt(G_grav * M1 / r_mid)
        vK_out = np.sqrt(G_grav * M1 / R_out)
        M_qm, M_qo = vK_mid / cs_q, vK_out / cs_q
        M_om = vK_mid / np.sqrt(kB * 25000.0 / (0.61 * mp))
        M_oo = vK_out / np.sqrt(kB * 15000.0 / (0.61 * mp))
        def get_pair(Mv):
            res = solve_spruit_bvp(Mv, m=2, guess=[b_inf2 - 0.15 * Mv**(-0.45), Cf_2 * Mv**(-1.0 / 3.0)], compute_hlf=True)
            assert res["res"] < 1e-12
            return res["alpha_dir"], res["alpha_hlf_dir"]
        (aqm, hqm), (aqo, hqo), (aom, hom), (aoo, hoo) = [get_pair(Mv) for Mv in (M_qm, M_qo, M_om, M_oo)]
        extrap_qm = a_hlf_913 * (M_913 / M_qm)**3
        assert hqm < 5e-5 and hqo < 6e-5 and hom < 4e-4 and hoo < 4e-4
        print(f"  {name:6s}: Quiesc M_mid={M_qm:5.1f} (a_SS={aqm:.2e}, a_HLF={hqm:.2e}, {hqm/extrap_qm:4.0f}x > M^-3 extrap), "
              f"M_out={M_qo:5.1f} (a_SS={aqo:.2e}, a_HLF={hqo:.2e})")
        print(f"          Outb   M_mid={M_om:5.1f} (a_SS={aom:.2e}, a_HLF={hom:.2e}), "
              f"M_out={M_oo:5.1f} (a_SS={aoo:.2e}, a_HLF={hoo:.2e})")

    # --------------------------------------------------------------------------
    # SECTION 2: NON-IDEAL MHD, EXACT LINEAR QUENCHING BOUNDARY & X-RAY COUPLING
    # --------------------------------------------------------------------------
    print("\n[PART 2] NON-IDEAL MHD, EXACT LINEAR MRI QUENCHING BOUNDARY & BOUNDARY-LAYER X-RAYS")
    g_id, K_id = mri_growth_exact(1e12, 1e12, 1e12)
    assert abs(g_id - 0.75) < 1e-4 and abs(K_id - np.sqrt(15.0) / 4.0) < 0.02
    g_sup, _ = mri_growth_exact(1e12, -1.0 / 2.01, 1e12)
    g_uns, _ = mri_growth_exact(1e12, -1.0 / 1.99, 1e12)
    assert g_sup <= 1e-6 and g_uns > 0.05
    g_hsi, _ = mri_growth_exact(0.1, +0.1, 1e12)
    assert g_hsi > 0.01
    print(f"  Wardle & Salmeron (2012) dispersion checks: Ideal s_max/Om={g_id:.5f}; "
          f"chi_H=-2.01 -> {g_sup:.2e}, chi_H=-1.99 -> {g_uns:.5f}; aligned HSI (LO=0.1, LH=+0.1) -> {g_hsi:.5f}")

    print("\n  Exact Pure-Ohmic Linear Stability Thresholds (K_crit = K_min; Lambda_O < 1 slows, Lambda_O <= LO_crit quenches):")
    for beta0 in [1e3, 1e4, 1e5, 1e6]:
        LO_pi = 1.0 / np.sqrt(3.0 * beta0 / (2.0 * np.pi**2) - 1.0)
        Rm_pi = 0.5 * beta0 * LO_pi
        LO_2pi = 1.0 / np.sqrt(3.0 * beta0 / (8.0 * np.pi**2) - 1.0)
        Rm_2pi = 0.5 * beta0 * LO_2pi
        print(f"    beta0={beta0:7.0e}: [k_z H >= pi]  LO_crit={LO_pi:.5f}, Rm_crit={Rm_pi:7.2f} | "
              f"[k_z H >= 2pi, Jin96/Scepi18b] LO_crit={LO_2pi:.5f}, Rm_crit={Rm_2pi:7.2f}")

    M1_ss = 0.81 * M_sun
    print("\n  Exact Linear Quenching Temperature T_quench [K] in SS Cyg Midplane (Sigma = 100*(r/1e10)^1.1 g/cm^2):")
    for beta0 in [1e3, 1e4, 1e5]:
        print(f"    beta0 = {beta0:.0e}:")
        for r_cm in [1.38e9, 3e9, 1e10, 3e10]:
            Sig = 100.0 * (r_cm / 1e10)**1.1
            Tq_O1 = find_T_quench(r_cm, M1_ss, Sig, beta0, "O", np.pi)
            Tq_P1 = find_T_quench(r_cm, M1_ss, Sig, beta0, "H+", np.pi)
            Tq_M1 = find_T_quench(r_cm, M1_ss, Sig, beta0, "H-", np.pi)
            Tq_O2 = find_T_quench(r_cm, M1_ss, Sig, beta0, "O", 2.0 * np.pi)
            print(f"      r={r_cm:8.2e} cm: [k_z H >= pi] O={Tq_O1:4.0f}K, H(+)={Tq_P1:4.0f}K, H(-)={Tq_M1:4.0f}K | "
                  f"[k_z H >= 2pi] O={Tq_O2:4.0f}K")

    print("\n  SS Cyg Midplane Non-Ideal MHD Profile (beta0 = 1e4, k_z H >= pi, self-consistent rho0/mu_gas):")
    sscyg_3000 = {}
    for r_cm, T_list in [(3e9, [2000.0, 2700.0, 2800.0, 3000.0]), (1e10, [2000.0, 2300.0, 2800.0, 3000.0, 3500.0]), (3e10, [2000.0, 3000.0])]:
        Sig = 100.0 * (r_cm / 1e10)**1.1
        for T in T_list:
            Om, cs, H, rho0, P0 = self_consistent_midplane(r_cm, M1_ss, Sig, T)
            Bz = np.sqrt(8.0 * np.pi * P0 / 1e4)
            vA = Bz / np.sqrt(4.0 * np.pi * rho0)
            d = compute_diffusivities(rho0, T, Bz)
            Rm = cs * H / d["eta_O"]
            LO = vA**2 / (d["eta_O"] * Om)
            LH = vA**2 / (abs(d["eta_H"]) * Om)
            LA = vA**2 / (d["eta_A"] * Om + 1e-300)
            Kmin = np.pi * (vA / cs)
            g_ohm, _ = mri_growth_exact(LO, 1e30, LA, K_min=Kmin)
            g_pos, _ = mri_growth_exact(LO, +LH, LA, K_min=Kmin)
            g_neg, _ = mri_growth_exact(LO, -LH, LA, K_min=Kmin)
            top_ion = max(d["state"]["ions"], key=lambda x: x[1])[0]
            assert d["eta_O"] > 30.0 * abs(d["eta_H"]) and d["eta_O"] > 1e5 * d["eta_A"]
            regime = "QUENCHED" if g_ohm <= 0.0 else ("SLOWED (LO<1)" if LO < 1.0 else "ACTIVE (LO>=1)")
            if T == 3000.0:
                sscyg_3000[r_cm] = (LO, g_ohm)
            print(f"    r={r_cm:.0e} T={T:4.0f}K: xe={d['state']['x_e']:.2e} ({top_ion:3s}), Rm={Rm:8.2e}, "
                  f"LO={LO:8.2e}, LH={LH:8.2e}, etaH/etaO={d['eta_H']/d['eta_O']:.2e} | "
                  f"s/Om: O={g_ohm:+.4f}, H(+)={g_pos:+.4f}, H(-)={g_neg:+.4f} [{regime}]")

    assert sscyg_3000[3e9][0] < 1.0 and sscyg_3000[3e9][1] > 0.035
    assert sscyg_3000[1e10][0] < 1.0 and sscyg_3000[1e10][1] > 0.240

    print("\n  Benchmark Quiescent Midplane Linear MRI Stability (beta0 = 1e4; inner 2 R_wd vs mid-disk 0.3 R_out):")
    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_wd = R_wd_nauenberg(M1_ms)
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        for lbl, r_cm, Sig in [("2 R_wd", 2.0 * R_wd, 20.0), ("0.3 R_out", 0.3 * R_out, 100.0)]:
            Om, cs, H, rho0, P0 = self_consistent_midplane(r_cm, M1, Sig, Tc_q)
            Bz = np.sqrt(8.0 * np.pi * P0 / 1e4)
            vA = Bz / np.sqrt(4.0 * np.pi * rho0)
            d = compute_diffusivities(rho0, Tc_q, Bz)
            Rm = cs * H / d["eta_O"]
            LO = vA**2 / (d["eta_O"] * Om)
            LA = vA**2 / (d["eta_A"] * Om + 1e-300)
            s_pi, _ = mri_growth_exact(LO, 1e30, LA, K_min=np.pi * vA / cs)
            s_2pi, _ = mri_growth_exact(LO, 1e30, LA, K_min=2.0 * np.pi * vA / cs)
            status = "DEAD (linearly quenched)" if s_pi <= 0.0 else ("MARGINAL (pi:+ / 2pi:-)" if s_2pi <= 0.0 else "LINEARLY GROWING (resistively slowed, Rm < Rm_cool)")
            if lbl == "2 R_wd":
                assert s_pi <= 0.0
            print(f"    {name:6s} {lbl:9s} (r={r_cm:.2e}, Tc={Tc_q:.0f}K): Rm={Rm:8.2e}, LO={LO:8.2e} | "
                  f"s(pi)={s_pi:+.4f}, s(2pi)={s_2pi:+.4f} -> {status}")

    M1_wz = 0.85 * M_sun
    vp_wz_noX = vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=0.0)
    vp_wz_X = vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=3e29)
    Om_wz, cs_wz, H_wz, rho_wz, P0_wz = self_consistent_midplane(5e9, M1_wz, 100.0, 2000.0)
    beta_wz_mid = 8.0 * np.pi * P0_wz / 28.0**2
    vA_wz = 28.0 / np.sqrt(4.0 * np.pi * rho_wz)
    d_wz_mid = compute_diffusivities(rho_wz, 2000.0, 28.0)
    Rm_wz_mid = cs_wz * H_wz / d_wz_mid["eta_O"]
    LO_wz_mid = vA_wz**2 / (d_wz_mid["eta_O"] * Om_wz)
    LA_wz_mid = vA_wz**2 / (d_wz_mid["eta_A"] * Om_wz + 1e-300)
    s_wz_mid, _ = mri_growth_exact(LO_wz_mid, 1e30, LA_wz_mid, K_min=np.pi * vA_wz / cs_wz)
    assert s_wz_mid < 0.0
    Lx_crit_A = 10.0**brentq(lambda lg: np.log10(vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=10.0**lg)["LA_w"]), 22.0, 30.0, xtol=1e-4)
    Lx_crit_H = 10.0**brentq(lambda lg: np.log10(vertical_profile_and_conductance(5e9, M1_wz, 100.0, 2000.0, 1300.0, 28.0, L_X=10.0**lg)["LH_w"]), 22.0, 30.0, xtol=1e-4)
    assert vp_wz_noX["LA_w"] < 0.05 and vp_wz_noX["LH_w"] < 0.02
    assert vp_wz_X["LA_w"] > 50.0 and vp_wz_X["LH_w"] > 20.0 and vp_wz_X["LO_w"] > 1e3
    print(f"\n  WZ Sge Wind-Base Coupling (r=5e9 cm, Tc=2000K, Tsurf=1300K, Bz=28G, z_w={vp_wz_noX['z_w_H']:.2f}H):")
    print(f"    Midplane (Tc=2000K):      beta0={beta_wz_mid:.0f}, Rm={Rm_wz_mid:.2f}, LO={LO_wz_mid:.2e}, s_mid/Om={s_wz_mid:+.4f} (LINEARLY DEAD)")
    print(f"    Pure thermal (L_X=0):     LO_w={vp_wz_noX['LO_w']:.2e}, LH_w={vp_wz_noX['LH_w']:.2e}, LA_w={vp_wz_noX['LA_w']:.2e} (DECOUPLED)")
    print(f"    With X-rays (L_X=3e29):   LO_w={vp_wz_X['LO_w']:.2e}, LH_w={vp_wz_X['LH_w']:.2e}, LA_w={vp_wz_X['LA_w']:.2e} (COUPLED)")
    print(f"    Critical X-ray luminosity: L_X,crit(LA_w=1) = {Lx_crit_A:.2e} erg/s, L_X,crit(LH_w=1) = {Lx_crit_H:.2e} erg/s")

    sigma_pe_8 = 2.27e-22 * 8.0**(-2.485)
    Sig_act_max = 2.0 * (MU_H_AMU * mp / sigma_pe_8 + MU_H_AMU * mp / (1.17 * sigma_T))
    print(f"\n  Layered X-Ray MRI Upper Bound (Sigma_active <= {Sig_act_max:.2f} g/cm^2, alpha_active = 0.05):")
    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_wd = R_wd_nauenberg(M1_ms)
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        st_s = solve_ionization(1e-8, Tsurf_q)
        cs_s = np.sqrt(kB * Tsurf_q / (st_s["mu_gas"] * mp))
        r2, rm = 2.0 * R_wd, 0.3 * R_out
        Mdot_l2 = 3.0 * np.pi * 0.05 * (cs_s**2 / np.sqrt(G_grav * M1 / r2**3)) * Sig_act_max
        Mdot_lm = 3.0 * np.pi * 0.05 * (cs_s**2 / np.sqrt(G_grav * M1 / rm**3)) * Sig_act_max
        if name != "WZ Sge":
            assert Mdot_l2 / Mdot_q < 3e-3 and Mdot_lm / Mdot_q < 0.05
        print(f"    {name:6s}: at 2 R_wd -> {Mdot_l2:.2e} g/s ({Mdot_l2/Mdot_q:.2e}*Mdot_q) | "
              f"at 0.3 R_out -> {Mdot_lm:.2e} g/s ({Mdot_lm/Mdot_q:.2e}*Mdot_q)")

    # --------------------------------------------------------------------------
    # SECTION 3: HYBRID WIND BOUNDS, CAUCHY-SCHWARZ JOULE BOUND & MODEL-DEPENDENT UNIFORM-Bz
    # --------------------------------------------------------------------------
    print("\n[PART 3] HYBRID WIND CONSERVATION BOUNDS, CAUCHY-SCHWARZ JOULE BOUND & MODEL-DEPENDENT UNIFORM-Bz")
    T_eff_max = 5800.0
    Q_max = 2.0 * sigma_SB * T_eff_max**4

    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_wd = R_wd_nauenberg(M1_ms)
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        r_in = 2.0 * R_wd
        Om_in = np.sqrt(G_grav * M1 / r_in**3)
        Om_out = np.sqrt(G_grav * M1 / R_out**3)

        r_viol = ((3.0 * G_grav * M1 * Mdot_q) / (8.0 * np.pi * sigma_SB * T_eff_max**4))**(1.0 / 3.0)
        f_in = 1.0 - np.sqrt(R_wd / r_in)
        Mdot_crit_2 = (8.0 * np.pi * sigma_SB * T_eff_max**4 * r_in**3) / (3.0 * G_grav * M1 * f_in)
        fw_min = max(0.0, 1.0 - Mdot_crit_2 / Mdot_q)
        epsJ_max = min(1.0, (8.0 * np.pi * sigma_SB * T_eff_max**4 * r_in**3) / (G_grav * M1 * Mdot_q))
        fw_lo = max(0.0, 1.0 - (8.0 * np.pi * sigma_SB * 6500.0**4 * r_in**3) / (3.0 * G_grav * M1 * f_in * Mdot_q))
        fw_hi = max(0.0, 1.0 - (8.0 * np.pi * sigma_SB * 5000.0**4 * r_in**3) / (3.0 * G_grav * M1 * f_in * Mdot_q))

        Sig_in = 20.0
        _, cs_in, H_in, rho0_in, P0_in = self_consistent_midplane(r_in, M1, Sig_in, Tc_q)
        Bz_press = Om_in * Mdot_q / (2.0 * r_in * np.sqrt(8.0 * np.pi * P0_in))
        _, _, _, _, P0_in_10 = self_consistent_midplane(r_in, M1, 10.0, Tc_q)
        _, _, _, _, P0_in_50 = self_consistent_midplane(r_in, M1, 50.0, Tc_q)
        Bz_press_10 = Om_in * Mdot_q / (2.0 * r_in * np.sqrt(8.0 * np.pi * P0_in_10))
        Bz_press_50 = Om_in * Mdot_q / (2.0 * r_in * np.sqrt(8.0 * np.pi * P0_in_50))

        def solve_Bz_Joule(L_X_val, sv_mult=1.0):
            def fJ(lgB):
                Bz = 10.0**lgB
                vp = vertical_profile_and_conductance(r_in, M1, Sig_in, Tc_q, Tsurf_q, Bz, L_X=L_X_val, sv_en_mult=sv_mult)
                Bphi = Om_in * Mdot_q / (2.0 * r_in * Bz)
                QJ = Bphi**2 / (np.pi * vp["I_inv_O"])
                return np.log10(QJ / Q_max)
            if fJ(-1.0) < 0.0:
                return 0.0
            return 10.0**brentq(fJ, -1.0, 5.0, xtol=1e-4)

        Bz_J_noX = solve_Bz_Joule(0.0)
        Bz_J_X = solve_Bz_Joule(L_X)
        Bz_J_noX_2x = solve_Bz_Joule(0.0, sv_mult=2.0)

        Bz_max_g1 = np.sqrt(Om_out * Mdot_tr / (2.0 * R_out))
        gamma_B_crit = (Bz_max_g1 / Bz_press)**2

        _, cs_out, H_out, _, P0_out = self_consistent_midplane(R_out, M1, 200.0, 2500.0)
        def solve_Bz_upsilon(r_eval, Om_eval, P0_eval, Mdot_tgt, C_ups):
            return 10.0**brentq(
                lambda lgB: np.log10(4.0 * np.pi * r_eval * P0_eval
                                     * upsilon_lesur_scepi(8.0 * np.pi * P0_eval / 10.0**(2.0 * lgB), C_ups=C_ups)
                                     / (Om_eval * Mdot_tgt)),
                -3.0, 5.0, xtol=1e-5)

        Bz_max_L10 = solve_Bz_upsilon(R_out, Om_out, P0_out, Mdot_tr, 10.0)
        Bz_max_Sc = solve_Bz_upsilon(R_out, Om_out, P0_out, Mdot_tr, 40.0)
        Bz_max_L70 = solve_Bz_upsilon(R_out, Om_out, P0_out, Mdot_tr, 70.0)
        Bz_max_S75 = solve_Bz_upsilon(R_out, Om_out, P0_out, Mdot_tr, 75.5)
        Bz_req_Sc = solve_Bz_upsilon(r_in, Om_in, P0_in, Mdot_q, 40.0)

        p_min_press_Sc = np.log(Bz_press / Bz_max_Sc) / np.log(R_out / r_in) if Bz_press > Bz_max_Sc else 0.0
        p_min_Sc = np.log(Bz_req_Sc / Bz_max_Sc) / np.log(R_out / r_in) if Bz_req_Sc > Bz_max_Sc else 0.0
        mu_min_press = Bz_press * r_in**3
        mu_max_WD = (2.0 * G_grav * M1 * Mdot_out**2 * R_wd**7)**0.25
        Bsurf_min = 2.0 * mu_min_press / R_wd**3
        Bsurf_max = 2.0 * mu_max_WD / R_wd**3

        if name in ("SS Cyg", "U Gem"):
            assert fw_min > 0.98 and epsJ_max < 0.015
            assert gamma_B_crit < 0.5
            assert Bz_J_noX / max(Bz_J_X, 1e-6) > 30.0
        if name == "VW Hyi":
            assert fw_min > 0.92
            assert Bz_press < Bz_max_g1 and gamma_B_crit > 1.5
            assert Bz_press > Bz_max_Sc
        assert mu_min_press < mu_max_WD

        print(f"\n  {name} (R_wd={R_wd/1e8:.2f}e8 cm, r_in=2R_wd={r_in/1e9:.2f}e9 cm, R_out={R_out/1e10:.2f}e10 cm):")
        print(f"    Thermal dichotomy: r_viol={r_viol/1e9:.2f}e9 cm ({r_viol/R_wd:.1f} R_wd), "
              f"f_w,min(2R_wd)={fw_min:.5f} [5000-6500K: {fw_hi:.5f}..{fw_lo:.5f}], eps_J,max={epsJ_max:.4f}")
        print(f"    Inner Bz bounds:   Bz_min^press={Bz_press:5.1f} G [Sig_in=10..50: {Bz_press_10:.1f}..{Bz_press_50:.1f} G] | "
              f"Bz_min^Joule(noX)={Bz_J_noX:5.1f} G (2x_sv:{Bz_J_noX_2x:5.1f}G) -> w/X={Bz_J_X:4.1f} G | Bz_Scepi={Bz_req_Sc:5.1f} G")
        print(f"    Outer Bz (model-dep): Bz_max(|Bphi/Bz|=1)={Bz_max_g1:5.1f} G => |Bphi/Bz|_crit={gamma_B_crit:6.3f} | "
              f"Lesur/Scepi(C=10/40/70/75.5)={Bz_max_L10:.2f}/{Bz_max_Sc:.2f}/{Bz_max_L70:.2f}/{Bz_max_S75:.2f} G")
        print(f"    Flux gradient & dipole: p_min(press/Sc40)={p_min_press_Sc:.2f}, p_min(Sc40/Sc40)={p_min_Sc:.2f} | "
              f"mu in [{mu_min_press:.2e}, {mu_max_WD:.2e}] G cm^3 (B_surf in [{Bsurf_min/1e3:.2f}, {Bsurf_max/1e3:.1f}] kG)")

    R_wd_ss = R_wd_nauenberg(0.81)
    R_out_ss, _, _ = eggleton_R_out(M1_ss, 0.68, 6.60)
    r_mid_ss = 0.3 * R_out_ss
    Om_mid_ss = np.sqrt(G_grav * M1_ss / r_mid_ss**3)
    cs_outb = np.sqrt(kB * 25000.0 / (0.61 * mp))
    H_outb = cs_outb / Om_mid_ss
    rho_outb = 100.0 / (np.sqrt(2.0 * np.pi) * H_outb)
    P0_outb = rho_outb * cs_outb**2
    d_outb = compute_diffusivities(rho_outb, 25000.0, 10.0)
    Rm_outb = cs_outb * H_outb / d_outb["eta_O"]
    Bz_dip_mid = 1.0e30 / r_mid_ss**3
    beta_outb_dip = 8.0 * np.pi * P0_outb / Bz_dip_mid**2
    assert Rm_outb > 1e8 and beta_outb_dip > 1e6
    print(f"\n  Outburst Consistency (SS Cyg, r_mid={r_mid_ss:.2e} cm, Tc=25,000K, Sigma=100 g/cm^2):")
    print(f"    Spitzer ideal-MHD check: x_e={d_outb['state']['x_e']:.4f}, Rm_outb={Rm_outb:.2e} >> 1e4 | "
          f"Pure dipole (mu=1e30) Bz={Bz_dip_mid:.2f} G -> beta_outb={beta_outb_dip:.2e}")

    # --------------------------------------------------------------------------
    # SECTION 4: WIND COLUMN DENSITY + CARBON PHOTOIONIZATION & C IV SOBOLEV OPACITY
    # --------------------------------------------------------------------------
    print("\n[PART 4] MHD WIND COLUMN DENSITY, CARBON PHOTOIONIZATION & C IV 1548/1551 A LINE OPACITY")
    for j in [4, 5, 6]:
        r_bad = alpha_rr_badnell(BADNELL_RR_C[j], 3e4)
        a, b, t0_v, t1_v = VF96_RR_C[j]
        r_vf = a / (np.sqrt(3e4 / t0_v) * (1.0 + np.sqrt(3e4 / t0_v))**(1.0 - b) * (1.0 + np.sqrt(3e4 / t1_v))**(1.0 + b))
        assert abs(r_bad / r_vf - 1.0) < 0.08, f"RR mismatch for j={j}"

    r_w_ss = 3.0e10
    vK_in = np.sqrt(G_grav * M1_ss / R_wd_ss)
    lam_mass = 1.0 + np.log(r_w_ss / R_wd_ss) / (2.0 * np.log(2.0))
    assert abs(lam_mass - 3.719) < 0.01

    sed_q_ss = lambda E: sed_bremss(E, 3.0e31, 8.0)
    sed_o_ss = lambda E: sed_blackbody(E, 5.0e34, 20.0) + sed_bremss(E, 5.0e30, 8.0)

    print(f"  SS Cyg (R_wd={R_wd_ss:.2e} cm, r_w={r_w_ss:.1e} cm, r_w/R_wd={r_w_ss/R_wd_ss:.1f}; mass bound lambda >= {lam_mass:.3f}):")
    print(f"  {'lam':>5s} | {'Mdot_w/Min':>10s} | {'v_w(Rwd)':>9s} | {'N_H(q)':>9s} | {'tau_f1(q)':>9s} | "
          f"{'xi_q(Rin..Rout)':>15s} | {'<f_CIV>_q':>9s} | {'tau_Sob_q':>9s} | {'N_H(outb)':>9s} | {'tau_Sob_o':>9s}")
    civ_q_map, civ_o_map = {}, {}
    for lam in [2.0, 3.0, 5.0, 10.0, 20.0, 50.0]:
        xi_w = 1.0 / (2.0 * (lam - 1.0))
        ratio_m = (r_w_ss / R_wd_ss)**xi_w - 1.0
        vw = np.sqrt(2.0 * lam - 3.0) * vK_in
        rq = evaluate_wind_civ(0.81, R_wd_ss, r_w_ss, 3.0e15, lam, sed_q_ss, T_e=3e4, f_cl=1.0)
        ro = evaluate_wind_civ(0.81, R_wd_ss, r_w_ss, 1.0e18, lam, sed_o_ss, T_e=3e4, f_cl=1.0)
        civ_q_map[lam], civ_o_map[lam] = rq, ro
        print(f"  {lam:5.1f} | {ratio_m:10.4f} | {vw/1e5:6.0f} km/s | {rq['N_H']:9.2e} | {rq['tau_f1_max']:9.2e} | "
              f"{rq['xi_in']:7.1e}..{rq['xi_out']:6.1e} | {rq['fCIV_col']:9.2e} | {rq['tau_sob_max']:9.2e} | "
              f"{ro['N_H']:9.2e} | {ro['tau_sob_max']:9.2e}")

    rq5 = civ_q_map[5.0]
    assert 0.5 < rq5["tau_f1_col"] < 1.0 and 0.5 < rq5["tau_f1_max"] < 1.0
    assert rq5["tau_cont_136"] < 0.01 and rq5["tau_cont_645"] < 0.01
    assert rq5["tau_sob_max"] < 1e-4 and civ_q_map[2.0]["tau_sob_max"] > 1.0
    print(f"  Quiescent SS Cyg (lambda=5, N_H={rq5['N_H']:.2e} cm^-2) continuum check: "
          f"tau(13.6eV)={rq5['tau_cont_136']:.2e}, tau(64.5eV)={rq5['tau_cont_645']:.2e}, tau_T={rq5['tau_T']:.2e} (optically thin).")
    print(f"  If f_CIV=1: tau_col(1548)={rq5['tau_f1_col']:.3f}, tau_Sob_max(1548)={rq5['tau_f1_max']:.3f} "
          f"(doublet w/ |dv/dr|=0.5 v_w/r: {rq5['tau_f1_max']*3.0:.2f}) -> O(1), proving N_H alone is insufficient.")

    print("\n  C IV 1548 A Sensitivity in Quiescent SS Cyg (lambda = 5, N_H = 3.68e19 cm^-2) & Outburst Clumping:")
    sens_cases = [
        ("Quiesc fiducial (L_X=3e31, 8keV, Te=3e4, f_cl=1)",       3e15, sed_q_ss,                               3e4, 1.0,  True,  None),
        ("Quiesc no K-shell (outer shell only, Te=3e4, f_cl=1)",   3e15, sed_q_ss,                               3e4, 1.0,  False, None),
        ("Quiesc cooler gas (L_X=3e31, 8keV, Te=1e4, f_cl=1)",     3e15, sed_q_ss,                               1e4, 1.0,  True,  None),
        ("Quiesc hotter gas (L_X=3e31, 8keV, Te=1e5, f_cl=1)",     3e15, sed_q_ss,                               1e5, 1.0,  True,  None),
        ("Quiesc bolometric BL (L_BL=1.7e32, 8keV, Te=3e4)",       3e15, lambda E: sed_bremss(E, 1.7e32, 8.0),   3e4, 1.0,  True,  None),
        ("Quiesc 100x X-ray shielded (3e29, 8keV, Te=3e4)",        3e15, lambda E: sed_bremss(E, 3.0e29, 8.0),   3e4, 1.0,  True,  None),
        ("Quiesc clumped f_cl=0.1 (L_X=3e31, Te=3e4)",             3e15, sed_q_ss,                               3e4, 0.1,  True,  None),
        ("Quiesc clumped f_cl=0.01 (L_X=3e31, Te=3e4)",            3e15, sed_q_ss,                               3e4, 0.01, True,  None),
        ("Quiesc clumped f_cl=0.01 + cool Te=1e4 (L_X=3e31)",      3e15, sed_q_ss,                               1e4, 0.01, True,  None),
        ("Quiesc slow launching base (v_w=0.5 v_K, f_cl=1)",       3e15, sed_q_ss,                               3e4, 1.0,  True,  0.5),
        ("Quiesc slow launching base (v_w=0.2 v_K, f_cl=1)",       3e15, sed_q_ss,                               3e4, 1.0,  True,  0.2),
        ("Outburst clumped f_cl=0.01 (L_EUV=5e34@20eV, Te=3e4)",   1e18, sed_o_ss,                               3e4, 0.01, True,  None),
    ]
    for lbl, Md, sfn, Te, fcl, ksh, ev in sens_cases:
        rs = evaluate_wind_civ(0.81, R_wd_ss, r_w_ss, Md, 5.0, sfn, T_e=Te, f_cl=fcl, include_Kshell=ksh, eta_v_override=ev)
        print(f"    {lbl:55s}: xi={rs['xi_in']:7.1e}..{rs['xi_out']:6.1e}, <f_CIV>={rs['fCIV_col']:.2e}, "
              f"tau_Sob(1548)={rs['tau_sob_max']:.2e}, tau_dbl(2r/vw)={rs['tau_dbl_2r']:.2e}")

    print("\n  All 4 Benchmark DNe in Quiescence (lambda = 5, r_w = 0.75 R_out, T_e = 3e4 K):")
    for name, M1_ms, q, P_hr, Mdot_q, Mdot_tr, Mdot_out, L_X, Tc_q, Tsurf_q in BENCHMARKS:
        M1 = M1_ms * M_sun
        R_wd = R_wd_nauenberg(M1_ms)
        R_out, _, _ = eggleton_R_out(M1, q, P_hr)
        r_w = 0.75 * R_out
        sfn = lambda E, lx=L_X: sed_bremss(E, lx, 8.0)
        r1 = evaluate_wind_civ(M1_ms, R_wd, r_w, Mdot_q, 5.0, sfn, T_e=3e4, f_cl=1.0)
        rc = evaluate_wind_civ(M1_ms, R_wd, r_w, Mdot_q, 5.0, sfn, T_e=3e4, f_cl=0.01)
        assert r1["tau_sob_max"] < 1e-4
        print(f"    {name:6s}: N_H={r1['N_H']:.2e} | smooth(f_cl=1): xi={r1['xi_in']:.1e}..{r1['xi_out']:.1e}, "
              f"<f_CIV>={r1['fCIV_col']:.2e}, tau_Sob={r1['tau_sob_max']:.2e} | "
              f"clumped(f_cl=0.01): <f_CIV>={rc['fCIV_col']:.2e}, tau_Sob={rc['tau_sob_max']:.2e}")

    elapsed = time.time() - t0
    print("\n" + "=" * 96)
    print(f"ALL ASSERTIONS PASSED ({elapsed:.2f} s).")
    print("=" * 96)


if __name__ == "__main__":
    main()
