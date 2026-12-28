#!/usr/bin/env python3
"""
Verification script for PC-005426:
Experimental detection of single-particle Einstein-Hopf thermal radiation drag in vacuum.

Reproduces all analytic bounds, exact relativistic Mie calculations, corrections to
Guo et al. (PRD 106, 016008 / arXiv:2204.10886), universal conductance-drag and
NESS-thermometry theorems, and experimental feasibility budgets reported in SOLUTION.md.
Uses only Python stdlib + numpy + scipy, no network access.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special

# =============================================================================
# Physical constants (CODATA 2018 / SI exact definitions)
# =============================================================================
hbar = 1.054571817e-34        # J s
c = 2.99792458e8              # m / s
kB = 1.380649e-23             # J / K
eps0 = 8.8541878128e-12       # F / m
e_charge = 1.602176634e-19    # C
m_e = 9.1093837015e-31        # kg
u_amu = 1.66053906660e-27     # kg
eV = e_charge                 # J
Hartree_J = 4.3597447222071e-18  # J
cm_inv = 2.0 * np.pi * c * 100.0 # rad/s per cm^-1
sigma_SB = np.pi**2 * kB**4 / (60.0 * hbar**3 * c**2)
g_grav = 9.80665              # m / s^2


# =============================================================================
# Core special functions and Mie scattering engine
# =============================================================================
def li2(z):
    """Dilogarithm Li_2(z) for real z <= 1 via scipy.special.spence."""
    return special.spence(1.0 - z)


def J_exact(x, v):
    """
    Exact relativistic velocity kernel J(x, v) = (gamma v)^-2 int_{y_-}^{y_+} (y-gamma)/(e^{2xy}-1) dy
    from Guo et al., PRD 106, 016008 / arXiv:2204.10886 (2022), Eqs. (3.6)-(3.9). Here v is v/c in (0, 1).
    """
    x = np.asarray(x, dtype=float)
    gamma = 1.0 / np.sqrt(1.0 - v**2)
    yp = gamma * (1.0 + v)
    ym = gamma * (1.0 - v)
    if v < 1e-3:
        out = np.zeros_like(x)
        mask = (x > 0.0) & (x < 300.0)
        xm = x[mask]
        sh = np.sinh(xm)
        ch2 = np.cosh(2.0 * xm)
        sh2 = np.sinh(2.0 * xm)
        t1 = -(v / 3.0) * xm / (sh**2)
        t3 = -(v**3 / 60.0) * xm / (sh**4) * (
            -5.0 + 8.0 * xm**2 + (5.0 + 4.0 * xm**2) * ch2 - 10.0 * xm * sh2
        )
        out[mask] = t1 + t3
        return out
    out = np.zeros_like(x)
    am = 2.0 * x * ym
    ap = 2.0 * x * yp
    mask = (x > 0.0) & (am < 650.0)
    xm = x[mask]
    am_m = am[mask]
    ap_m = ap[mask]
    em = np.exp(-am_m)
    lm = np.log(-np.expm1(-am_m))
    ep = np.zeros_like(ap_m)
    lp = np.zeros_like(ap_m)
    mp = ap_m < 650.0
    ep[mp] = np.exp(-ap_m[mp])
    lp[mp] = np.log(-np.expm1(-ap_m[mp]))
    out[mask] = (lm + lp) / (2.0 * gamma * v * xm) + (li2(em) - li2(ep)) / (
        4.0 * gamma**2 * v**2 * xm**2
    )
    return out


def P_kernel(x, v):
    """
    Exact rest-frame Doppler-averaged Bose occupation:
    (1/(2 gamma v)) int_{y_-}^{y_+} dy / (exp(2 x y) - 1)
    = (1/(4 gamma v x)) ln[(1 - exp(-2 x y_+)) / (1 - exp(-2 x y_-))].
    """
    x = np.asarray(x, dtype=float)
    gamma = 1.0 / np.sqrt(1.0 - v**2)
    yp = gamma * (1.0 + v)
    ym = gamma * (1.0 - v)
    out = np.zeros_like(x)
    am = 2.0 * x * ym
    ap = 2.0 * x * yp
    mask = (x > 0.0) & (am < 650.0)
    xm = x[mask]
    am_m = am[mask]
    ap_m = ap[mask]
    lm = np.log(-np.expm1(-am_m))
    lp = np.zeros_like(ap_m)
    mp = ap_m < 650.0
    lp[mp] = np.log(-np.expm1(-ap_m[mp]))
    out[mask] = (lp - lm) / (4.0 * gamma * v * xm)
    return out


def bose_n(arg):
    """Overflow-safe Bose occupation 1/(exp(arg) - 1)."""
    arg = np.asarray(arg, dtype=float)
    out = np.zeros_like(arg)
    m = (arg > 0.0) & (arg < 650.0)
    out[m] = 1.0 / np.expm1(arg[m])
    return out


def csch2(x):
    """Overflow-safe 1/sinh^2(x)."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    m = (x > 0.0) & (x < 300.0)
    out[m] = 1.0 / (np.sinh(x[m]) ** 2)
    return out


def coth_safe(x):
    """Overflow-safe coth(x)."""
    x = np.asarray(x, dtype=float)
    out = np.ones_like(x)
    m = (x > 0.0) & (x < 300.0)
    out[m] = 1.0 / np.tanh(x[m])
    return out


def mie_cross_sections(omega, a_rad, eps, is_pec=False):
    """
    Exact Mie scattering cross sections (C_ext, C_pr, C_abs, C_ext_ED, C_abs_MD)
    for a homogeneous non-magnetic sphere of radius a_rad and relative permittivity eps.
    Uses downward recurrence for logarithmic derivative D_n(m x) (Bohren & Huffman).
    """
    k = omega / c
    x = k * a_rad
    if x < 1e-13:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    n_max = max(5, int(math.ceil(x + 4.0 * x**(1.0 / 3.0) + 2.0)) + 4)
    n_arr = np.arange(0, n_max + 1)
    jn = special.spherical_jn(n_arr, x)
    yn = special.spherical_yn(n_arr, x)
    psi = x * jn
    xi = x * (jn + 1j * yn)
    an = np.zeros(n_max, dtype=complex)
    bn = np.zeros(n_max, dtype=complex)
    if is_pec:
        for n in range(1, n_max + 1):
            psi_p = psi[n - 1] - (n / x) * psi[n]
            xi_p = xi[n - 1] - (n / x) * xi[n]
            an[n - 1] = psi_p / xi_p
            bn[n - 1] = psi[n] / xi[n]
    else:
        m = np.sqrt(eps)
        if np.imag(m) < 0.0:
            m = -m
        mx = m * x
        n_start = max(n_max + 20, int(abs(mx)) + 25)
        D = np.zeros(n_start + 1, dtype=complex)
        for n in range(n_start, 0, -1):
            D[n - 1] = n / mx - 1.0 / (D[n] + n / mx)
        for n in range(1, n_max + 1):
            ta = D[n] / m + n / x
            an[n - 1] = (ta * psi[n] - psi[n - 1]) / (ta * xi[n] - xi[n - 1])
            tb = m * D[n] + n / x
            bn[n - 1] = (tb * psi[n] - psi[n - 1]) / (tb * xi[n] - xi[n - 1])

    ns = np.arange(1, n_max + 1, dtype=float)
    pref = 2.0 * np.pi / k**2
    C_ext = pref * np.sum((2.0 * ns + 1.0) * np.real(an + bn))
    C_sca = pref * np.sum((2.0 * ns + 1.0) * (np.abs(an)**2 + np.abs(bn)**2))
    if is_pec or (np.imag(eps) == 0.0):
        if C_ext > 1e-300:
            assert abs(C_ext - C_sca) / C_ext < 1e-10
        C_abs = 0.0
    else:
        C_abs = max(0.0, C_ext - C_sca)
    s1 = np.sum(
        (ns[:-1] * (ns[:-1] + 2.0) / (ns[:-1] + 1.0))
        * np.real(an[:-1] * np.conj(an[1:]) + bn[:-1] * np.conj(bn[1:]))
    )
    s2 = np.sum(((2.0 * ns + 1.0) / (ns * (ns + 1.0))) * np.real(an * np.conj(bn)))
    g_C_sca = (4.0 * np.pi / k**2) * (s1 + s2)
    C_pr = C_ext - g_C_sca
    C_ext_ED = (6.0 * np.pi / k**2) * np.real(an[0])
    C_abs_MD = (6.0 * np.pi / k**2) * max(0.0, np.real(bn[0]) - np.abs(bn[0])**2)
    return C_ext, C_pr, C_abs, C_ext_ED, C_abs_MD


def F_unitarity_ED(v, T):
    """Exact universal relativistic electric-dipole unitarity upper bound on |F_tilde|."""
    gamma = 1.0 / np.sqrt(1.0 - v**2)
    pref = np.pi * (kB * T)**2 / (2.0 * hbar * c)
    if v < 1e-4:
        fac = (4.0 / 3.0) * v + (4.0 / 15.0) * v**3
    else:
        fac = (2.0 * gamma**2 * v - np.log((1.0 + v) / (1.0 - v))) / (gamma**2 * v**2)
    return pref * fac


# =============================================================================
# MODULE 1: Universal Unitarity, Purcell-KK, Joint Bang-Bang, and TRK Bounds
# =============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: UNIVERSAL ELECTROMAGNETIC & QUANTUM SUM-RULE BOUNDS")
    print("=" * 78)

    # 1A. Universal ED Unitarity bound & connection to quantum of thermal conductance g_0
    g0_300 = np.pi * kB**2 * 300.0 / (6.0 * hbar)  # pi^2 kB^2 T / (3 h)
    G_rad_ED_max_300 = 3.0 * g0_300
    Gamma_ED_tot_300 = (2.0 * np.pi / 3.0) * (kB * 300.0)**2 / (hbar * c**2)
    Gamma_ED_abs_300 = (np.pi / 6.0) * (kB * 300.0)**2 / (hbar * c**2)
    assert np.isclose(G_rad_ED_max_300, (3.0 * c**2 / 300.0) * Gamma_ED_abs_300, rtol=1e-13)
    assert np.isclose(Gamma_ED_tot_300, 4.0 * Gamma_ED_abs_300, rtol=1e-13)
    print(f"Quantum of thermal conductance g_0(300 K)    = {g0_300:.6e} W/K")
    print(f"Max ED radiative conductance 3*g_0(300 K)    = {G_rad_ED_max_300:.6e} W/K")
    print(f"Max ED drag coeff Gamma_ED_tot(300 K)        = {Gamma_ED_tot_300:.6e} kg/s")
    print(f"Max ED abs drag coeff Gamma_ED_abs(300 K)    = {Gamma_ED_abs_300:.6e} kg/s")
    for T in [300.0, 1000.0, 3000.0, 10000.0, 30000.0]:
        print(
            f"  ED Unitarity |F| at T={T:6.0f} K: "
            f"v=0.01c -> {F_unitarity_ED(0.01, T):.4e} N, "
            f"v=0.50c -> {F_unitarity_ED(0.50, T):.4e} N, "
            f"v=0.99c -> {F_unitarity_ED(0.99, T):.4e} N"
        )

    # 1B. Exact ED+MD radiation pressure bound: max Re(a1 + b1 - a1 b1*) = 9/8
    def neg_ed_md(angles):
        p, q = angles
        a1 = 0.5 * (1.0 + np.exp(1j * p))
        b1 = 0.5 * (1.0 + np.exp(1j * q))
        return -float(np.real(a1 + b1 - a1 * np.conj(b1)))

    res_edmd = optimize.minimize(neg_ed_md, [np.pi / 3.0, -np.pi / 3.0], method="Nelder-Mead",
                                 options={"xatol": 1e-12, "fatol": 1e-12})
    max_edmd = -res_edmd.fun
    assert abs(max_edmd - 9.0 / 8.0) < 1e-11
    print(f"\nExact ED+MD radiation-pressure unitarity factor = {max_edmd:.10f} (exact 9/8 = 1.125)")

    # 1C. Purcell-Sohl-Gustafsson-Kristensson all-multipole extinction sum rule check
    # (2 c / pi) int_0^inf C_ext(w)/w^2 dw = alpha_E^HL(0) + alpha_M^HL(0)
    a_chk = 100e-9
    wp_Au = 9.00 * eV / hbar
    nu_Au = 0.0350 * eV / hbar
    w1_Au = wp_Au / np.sqrt(3.0)
    x_grid = np.unique(np.concatenate([
        np.geomspace(1e-4, 0.5, 400),
        np.linspace(0.5, 10.0, 800),
        np.geomspace(10.0, 120.0, 800),
    ]))
    # Add fine refinement near Au plasmon ka = w1*a/c = 2.633
    x_res = w1_Au * a_chk / c
    x_grid = np.unique(np.concatenate([x_grid, np.linspace(x_res - 0.15, x_res + 0.15, 300)]))
    om_chk = x_grid * c / a_chk
    tail = (1.0 / np.pi) / x_grid[-1]  # geometric optics Q_ext -> 2 => int_{x_max}^inf 2/(2pi x^2) dx

    for label, eps_fn, is_pec, expected in [
        ("Dielectric eps=4", lambda w: 4.0 + 0j, False, 0.5),
        ("PEC sphere", None, True, 0.5),
        ("Drude Au (a=100nm)", lambda w: 1.0 - wp_Au**2 / (w**2 + 1j * w * nu_Au), False, 1.0),
    ]:
        Q_ext = np.array([
            mie_cross_sections(om, a_chk, 1.0 if is_pec else eps_fn(om), is_pec=is_pec)[0]
            / (np.pi * a_chk**2)
            for om in om_chk
        ])
        val = (1.0 / (2.0 * np.pi)) * np.trapezoid(Q_ext / x_grid, np.log(x_grid)) + tail
        rel_err = abs(val - expected) / expected
        print(f"  Purcell sum rule [{label:19s}]: {val:.5f} vs exact {expected:.5f} (rel err {rel_err:.2e})")
        assert rel_err < 5e-3

    # 1D. Optimal constants x6*, g6*, x4*, g4*, and relativistic KK peaks
    x6_star = optimize.brentq(lambda x: x / np.tanh(x) - 3.0, 1.0, 5.0, xtol=1e-14)
    g6_max = x6_star**6 / np.sinh(x6_star)**2
    x4_star = optimize.brentq(lambda x: x / np.tanh(x) - 2.0, 0.5, 5.0, xtol=1e-14)
    g4_max = x4_star**4 / np.sinh(x4_star)**2
    kk_to_bb_coeff = (32.0 / 3.0) * g6_max / (4.0 * np.pi**3 / 45.0)
    print(f"\nKK/Purcell constant: x6* = {x6_star:.8f}, g6(x6*) = {g6_max:.8f}")
    print(f"  All-multipole Purcell-KK / Blackbody ratio = {kk_to_bb_coeff:.4f} * (a kB T / (hbar c))")
    print(f"TRK f-sum constant:  x4* = {x4_star:.8f}, g4(x4*) = {g4_max:.8f}")

    # Relativistic KK bound: sup_{x>0} [x^5 |J(x, v)|]
    print("  Relativistic KK spectral maximum M_KK(v) = sup_x [x^5 |J(x, v)|]:")
    for v in [0.01, 0.1, 0.5, 0.9, 0.99]:
        gamma = 1.0 / np.sqrt(1.0 - v**2)
        ym = gamma * (1.0 - v)
        xg = np.geomspace(0.2, 8.0 / ym, 2000)
        vals = xg**5 * np.abs(J_exact(xg, v))
        idx = int(np.argmax(vals))
        lo = xg[max(0, idx - 3)]
        hi = xg[min(len(xg) - 1, idx + 3)]
        res_rel = optimize.minimize_scalar(
            lambda x: -(x**5) * abs(float(J_exact(np.array([x]), v)[0])),
            bounds=(lo, hi),
            method="bounded",
            options={"xatol": 1e-12},
        )
        m_kk = -res_rel.fun
        nr_lin = v * g6_max / 3.0
        if v == 0.01:
            assert abs(m_kk / nr_lin - 1.0) < 1e-3
        assert m_kk >= nr_lin * (1.0 - 1e-6)
        print(f"    v={v:.2f}c: x_peak={res_rel.x:8.4f}, M_KK={m_kk:.6e} "
              f"(NR linear v*g6/3 = {nr_lin:.6e}, ratio={m_kk/nr_lin:.5f})")

    # 1E. Exact joint Unitarity + KK bang-bang bound
    print("\n  Exact joint Unitarity + KK bang-bang bound (F_joint / F_ED_unit):")
    for Lkk in [1e-4, 1e-2, 0.1, 0.3, 1.0, 3.0, 10.0]:
        target = (2.0 / 3.0) * Lkk

        def band(lam):
            xa = optimize.brentq(lambda x: x**6 / np.sinh(x)**2 - lam, 1e-9, x6_star, xtol=1e-13)
            xb = optimize.brentq(lambda x: x**6 / np.sinh(x)**2 - lam, x6_star, 60.0, xtol=1e-13)
            return (xa**(-3) - xb**(-3)) / 3.0, xa, xb

        lam_lo = 1e-14
        while band(lam_lo)[0] < target:
            lam_lo *= 0.1
        lam_s = optimize.brentq(lambda l: band(l)[0] - target, lam_lo, g6_max * (1.0 - 1e-12), xtol=1e-14)
        _, xa, xb = band(lam_s)
        obj, _ = integrate.quad(lambda x: x**2 / np.sinh(x)**2, xa, xb, epsrel=1e-12)
        f_joint = (6.0 / np.pi**2) * obj
        f_naive = min(1.0, (4.0 / np.pi**2) * g6_max * Lkk)
        assert f_joint <= f_naive + 1e-12
        print(f"    Lambda_KK={Lkk:7.1e}: Joint/Unit={f_joint:.6f}, min(1,KK)/Unit={f_naive:.6f}, "
              f"band=[{xa:.4f}, {xb:.4f}], tightening={f_naive / f_joint:.3f}x")

    # 1F. TRK atomic slowdown floor & exact reproduction of Lach-DeKieviet-Jentschura (2012) He(2^3S_1)
    # Table III of arXiv:1205.0316 (length gauge & velocity gauge)
    he_trip_table = [
        # (omega_0n [a.u.], f_0n [a.u.], Gamma_n [a.u.])
        (0.042065187, 0.5390861, 2.4623e-10),
        (0.117148294, 0.0644612, 2.4635e-10),
        (0.142905024, 0.0257689, 1.6923e-10),
        (0.154678191, 0.0124906, 1.0716e-10),
    ]
    T_W = 3695.0  # tungsten melting point used in arXiv:1205.0316
    m_He = 4.002602 * u_amu
    # 1-electron TRK slowdown time floor:
    Gamma_TRK_1e_TW = (2.0 / (3.0 * np.pi)) * g4_max * (e_charge**2 / (eps0 * m_e)) * (kB * T_W)**3 / (hbar**2 * c**5)
    tau_TRK_H_300 = (1.00784 * u_amu) / (
        (2.0 / (3.0 * np.pi)) * g4_max * (e_charge**2 / (eps0 * m_e)) * (kB * 300.0)**3 / (hbar**2 * c**5)
    )
    tau_TRK_He_1e_TW = m_He / Gamma_TRK_1e_TW

    # Evaluate exact length-gauge & Dirac-delta slowdown time for He(2^3S_1) at 3695 K
    # Note: in Table III, alpha_SI(w) = (e^2 / m_e) sum_n f_0n / (w_0n^2 - w^2 - i w_0n Gamma_n(w))
    # => Im alpha_HL(w) = (e^2 / (eps0 m_e)) sum_n f_0n w_0n Gamma_n(w) / ((w^2 - w_0n^2)^2 + w_0n^2 Gamma_n(w)^2)
    w_au = Hartree_J / hbar
    Gamma_he_delta = 0.0
    for w0_au, f0, gam_au in he_trip_table:
        w0 = w0_au * w_au
        x0 = 0.5 * hbar * w0 / (kB * T_W)
        # Delta limit: int w^5 Im_alpha_HL / sinh^2(x) dw = (pi/2)*(f0 e^2 / (eps0 m_e)) * w0^4 / sinh^2(x0)
        Gamma_he_delta += (hbar**2 / (12.0 * np.pi**2 * c**5 * kB * T_W)) * (
            0.5 * np.pi * f0 * (e_charge**2 / (eps0 * m_e)) * w0**4 / np.sinh(x0)**2
        )
    tau_he_3695 = m_He / Gamma_he_delta
    ratio_to_TRK = tau_he_3695 / tau_TRK_He_1e_TW
    Gamma_TRK_1e_300 = (2.0 / (3.0 * np.pi)) * g4_max * (e_charge**2 / (eps0 * m_e)) * (kB * 300.0)**3 / (hbar**2 * c**5)
    snr_1e_300_1kms_1s = np.sqrt(Gamma_TRK_1e_300 * 1000.0**2 / (2.0 * kB * 300.0))
    snr_1e_3695_1kms_1s = np.sqrt(Gamma_TRK_1e_TW * 1000.0**2 / (2.0 * kB * T_W))
    snr_1e_3695_1kms_1m = snr_1e_3695_1kms_1s / np.sqrt(1000.0)
    print(f"\nTRK Atomic Floor:")
    print(f"  Universal 1-electron H floor at 300 K         = {tau_TRK_H_300:.4e} s ({tau_TRK_H_300/86400:.2f} days)")
    print(f"  1-electron He floor at T=3695 K               = {tau_TRK_He_1e_TW:.2f} s")
    print(f"  He(2^3S_1) from Table III of 1205.0316 (3695K)= {tau_he_3695:.2f} s (paper quotes 3016 s)")
    print(f"  Ratio tau[He(2^3S_1)] / tau_TRK(1e)           = {ratio_to_TRK:.3f}x")
    print(f"  1-electron TRK SNR_F ceiling (v=1km/s, tau=1s): T=300K -> {snr_1e_300_1kms_1s:.3e}, T=3695K -> {snr_1e_3695_1kms_1s:.3e}")
    print(f"  1-electron TRK SNR_F ceiling (v=1km/s, L=1m):   T=3695K -> {snr_1e_3695_1kms_1m:.3e}")
    assert abs(tau_he_3695 - 3016.0) / 3016.0 < 0.01  # agrees with 3016 s within 1%
    assert tau_he_3695 > tau_TRK_He_1e_TW

    # Verify dressed 1-electron oscillator obeys TRK bound across 6 orders of damping
    # Split narrow Lorentzian core (in theta) from smooth wings (in omega) for machine-precision quadrature
    tau_e = e_charge**2 / (6.0 * np.pi * eps0 * m_e * c**3)
    T_chk = 300.0
    w0_opt = 2.0 * x4_star * kB * T_chk / hbar
    om_max_chk = 25.0 * (2.0 * kB * T_chk / hbar)
    Gamma_TRK_300 = Gamma_TRK_1e_300
    for gfac in [0.0, 1.0, 100.0, 1e6]:
        gam0 = gfac * tau_e * w0_opt**2
        gam_tot = gam0 + tau_e * w0_opt**2
        half_core = min(0.25 * w0_opt, 10.0 * gam_tot)

        def integ_delta(delta):
            om = w0_opt + delta
            if om <= 0.0:
                return 0.0
            x = 0.5 * hbar * om / (kB * T_chk)
            if x > 300.0:
                return 0.0
            diff_sq = -delta * (2.0 * w0_opt + delta)
            denom = diff_sq**2 + (gam0 * om + tau_e * om**3)**2
            im_a = (e_charge**2 / (eps0 * m_e)) * (gam0 * om + tau_e * om**3) / denom
            return om**5 * im_a / (math.sinh(x)**2)

        def integ_th(th):
            delta = 0.5 * gam_tot * math.tan(th)
            return integ_delta(delta) * (0.5 * gam_tot / (math.cos(th)**2))

        th_lim = math.atan(2.0 * half_core / gam_tot)
        I_left, _ = integrate.quad(
            lambda u: integ_delta(-math.exp(u)) * math.exp(u),
            math.log(half_core), math.log(w0_opt), epsrel=1e-9, limit=200
        )
        I_core, _ = integrate.quad(integ_th, -th_lim, th_lim, epsrel=1e-9, limit=200)
        I_right, _ = integrate.quad(
            lambda u: integ_delta(math.exp(u)) * math.exp(u),
            math.log(half_core), math.log(om_max_chk - w0_opt), epsrel=1e-9, limit=200
        )
        G_osc = (hbar**2 / (12.0 * np.pi**2 * c**5 * kB * T_chk)) * (I_left + I_core + I_right)
        assert G_osc <= Gamma_TRK_300 * (1.0 + 1e-8)
        assert G_osc > 0.99 * Gamma_TRK_300
    print("  Dressed 1-electron oscillator check: strictly <= Gamma_TRK (within 0.3% of saturation).")


# =============================================================================
# MODULE 2: Exact Mie & Dressed-Dipole Correction to Guo et al. (2204.10886)
# =============================================================================
def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: GOLD NANOSPHERE (a=100 nm) — GUO ET AL. (2204.10886) vs EXACT MIE")
    print("=" * 78)

    a = 100e-9
    V = (4.0 / 3.0) * np.pi * a**3
    wp = 9.00 * eV / hbar
    w1 = wp / np.sqrt(3.0)
    nu_CD = 0.0350 * eV / hbar
    theta_BG = 175.0
    nu0_BG = 0.0832 * eV / hbar

    ka_res = w1 * a / c
    Im_QS_res = V * wp**2 / (w1 * nu_CD)
    Im_unit_res = 6.0 * np.pi * (c / w1)**3
    viol_ratio = Im_QS_res / Im_unit_res
    pref_Guo = hbar * V * wp**2 * w1**3 / (2.0 * np.pi**2 * c**4)
    print(f"Plasmon size parameter w1*a/c            = {ka_res:.4f} (outside dipole regime!)")
    print(f"Im alpha_QS(w1) / [6 pi (c/w1)^3]        = {viol_ratio:.2f} (1807x unitarity violation!)")
    print(f"Guo et al. force prefactor               = {pref_Guo:.4e} N (paper: 2.57e-10 N)")
    assert viol_ratio > 1800.0

    # Resonance-refined omega grid
    om_grid = np.unique(np.concatenate([
        np.geomspace(1e11, 0.80 * w1, 600),
        np.linspace(0.80 * w1, 0.96 * w1, 200),
        np.linspace(0.96 * w1, 1.04 * w1, 500),
        np.linspace(1.04 * w1, 1.25 * w1, 200),
        np.geomspace(1.25 * w1, 2e17, 600),
    ]))
    k_grid = om_grid / c
    log_om = np.log(om_grid)

    def get_spectra(nu_val):
        eps = 1.0 - wp**2 / (om_grid**2 + 1j * om_grid * nu_val)
        alpha_QS = 4.0 * np.pi * a**3 * (eps - 1.0) / (eps + 2.0)
        C_QS = k_grid * np.imag(alpha_QS)
        alpha_hat = alpha_QS / (1.0 - 1j * (k_grid**3 / (6.0 * np.pi)) * alpha_QS)
        C_DE_ext = k_grid * np.imag(alpha_hat)
        C_DE_abs = np.maximum(0.0, C_DE_ext - (k_grid**4 / (6.0 * np.pi)) * np.abs(alpha_hat)**2)
        C_Mie_pr = np.zeros_like(om_grid)
        C_Mie_abs = np.zeros_like(om_grid)
        C_Mie_ED = np.zeros_like(om_grid)
        C_Mie_MD = np.zeros_like(om_grid)
        for i in range(len(om_grid)):
            _, cpr, cabs, ced, cmd = mie_cross_sections(om_grid[i], a, eps[i])
            C_Mie_pr[i] = cpr
            C_Mie_abs[i] = cabs
            C_Mie_ED[i] = ced
            C_Mie_MD[i] = cmd
        return C_QS, C_DE_ext, C_DE_abs, C_Mie_pr, C_Mie_abs, C_Mie_ED, C_Mie_MD

    C_QS, C_DE_ext, C_DE_abs, C_Mie_pr, C_Mie_abs, C_Mie_ED, C_Mie_MD = get_spectra(nu_CD)

    def calc_force(C_pr, T, v):
        x = 0.5 * hbar * om_grid / (kB * T)
        Jv = J_exact(x, v)
        return (hbar / (2.0 * np.pi**2 * c**3)) * np.trapezoid(om_grid**4 * C_pr * (-Jv), log_om)

    def solve_ness_r(C_abs, T, v):
        x = 0.5 * hbar * om_grid / (kB * T)
        rhs = np.trapezoid(om_grid**4 * C_abs * P_kernel(x, v), log_om)

        def resid(r):
            lhs = np.trapezoid(om_grid**4 * C_abs * bose_n(2.0 * x / r), log_om)
            return lhs - rhs

        return optimize.brentq(resid, 0.2, 5.0, xtol=1e-10)

    print("\n--- Constant-Damping (CD) Au Nanosphere Force |F_tilde| [N] ---")
    print(f"{'T [K]':>7s} {'v/c':>5s} | {'Guo(QS)':>10s} | {'Dressed-ED':>10s} | {'Mie-ED':>10s} | "
          f"{'Exact-Mie':>10s} | {'ED-Unit':>10s} | {'Mie/QS':>8s}")
    for T in [300.0, 1000.0, 2650.0, 3000.0, 10000.0, 30000.0]:
        for v in [0.01, 0.50]:
            f_qs = calc_force(C_QS, T, v)
            f_de = calc_force(C_DE_ext, T, v)
            f_med = calc_force(C_Mie_ED, T, v)
            f_mie = calc_force(C_Mie_pr, T, v)
            f_u = F_unitarity_ED(v, T)
            print(f"{T:7.0f} {v:5.2f} | {f_qs:10.3e} | {f_de:10.3e} | {f_med:10.3e} | "
                  f"{f_mie:10.3e} | {f_u:10.3e} | {f_mie / f_qs:8.3f}")
            # Dressed-ED and Mie-ED MUST strictly obey the ED unitarity bound!
            assert f_de <= f_u
            assert f_med <= f_u
            if T >= 10000.0:
                # Guo(QS) violates the ED unitarity bound at T >= 10,000 K!
                assert f_qs > f_u

    print("\n--- Constant-Damping (CD) Au Nanosphere NESS Ratio r_tilde = T_tilde / T at v=0.50c ---")
    r_cd_results = {}
    for T in [300.0, 1000.0, 2000.0, 2650.0, 3000.0, 5000.0, 10000.0, 30000.0]:
        r_qs = solve_ness_r(C_QS, T, 0.50)
        r_de = solve_ness_r(C_DE_abs, T, 0.50)
        r_mie = solve_ness_r(C_Mie_abs, T, 0.50)
        r_cd_results[T] = (r_qs, r_de, r_mie)
        print(f"  T={T:6.0f} K | Guo(QS)={r_qs:.4f} | Dressed-ED-abs={r_de:.4f} | Exact-Mie-abs={r_mie:.4f}")
    # Key assertions: Guo's 36% peak at 2650 K collapses to ~14%, and sign flips at 30,000 K
    assert abs(r_cd_results[2650.0][0] - 1.361) < 0.005
    assert r_cd_results[2650.0][2] < 1.15
    assert r_cd_results[30000.0][0] < 1.0 and r_cd_results[30000.0][2] > 1.0

    # Bloch-Gruneisen damping comparison
    def nu_BG(T_p):
        u_max = theta_BG / T_p
        val, _ = integrate.quad(
            lambda z: z**5 * np.exp(z) / np.expm1(z)**2 if z < 500.0 else 0.0,
            0.0, u_max, epsrel=1e-10
        )
        return nu0_BG * (T_p / theta_BG)**5 * val

    assert abs(nu_BG(300.0) * hbar / eV - 0.0350) < 1e-4

    print("\n--- Bloch-Gruneisen (BG) Au Nanosphere at v=0.50c ---")
    # Use a compact refined grid for BG root-finding
    om_bg = np.unique(np.concatenate([
        np.geomspace(1e11, 0.85 * w1, 350),
        np.linspace(0.85 * w1, 1.15 * w1, 250),
        np.geomspace(1.15 * w1, 2e17, 350),
    ]))
    k_bg = om_bg / c
    log_bg = np.log(om_bg)

    def solve_BG(T, v, mode):
        x = 0.5 * hbar * om_bg / (kB * T)
        pk = P_kernel(x, v)

        def resid(r):
            nv = nu_BG(r * T)
            eps = 1.0 - wp**2 / (om_bg**2 + 1j * om_bg * nv)
            if mode == "QS":
                c_abs = k_bg * np.imag(4.0 * np.pi * a**3 * (eps - 1.0) / (eps + 2.0))
            else:
                c_abs = np.array([mie_cross_sections(om_bg[i], a, eps[i])[2] for i in range(len(om_bg))])
            return np.trapezoid(om_bg**4 * c_abs * (bose_n(2.0 * x / r) - pk), log_bg)

        r_s = optimize.brentq(resid, 0.7, 2.0, xtol=1e-5)
        nv = nu_BG(r_s * T)
        eps = 1.0 - wp**2 / (om_bg**2 + 1j * om_bg * nv)
        if mode == "QS":
            c_pr = k_bg * np.imag(4.0 * np.pi * a**3 * (eps - 1.0) / (eps + 2.0))
        else:
            c_pr = np.array([mie_cross_sections(om_bg[i], a, eps[i])[1] for i in range(len(om_bg))])
        f_val = (hbar / (2.0 * np.pi**2 * c**3)) * np.trapezoid(om_bg**4 * c_pr * (-J_exact(x, v)), log_bg)
        return r_s, f_val

    for T in [300.0, 3000.0, 10000.0, 30000.0]:
        r_qs, f_qs = solve_BG(T, 0.50, "QS")
        r_mie, f_mie = solve_BG(T, 0.50, "Mie")
        f_u = F_unitarity_ED(0.50, T)
        print(f"  BG T={T:6.0f} K | Guo(QS-BG): r={r_qs:.4f}, F={f_qs:.3e} N | "
              f"Mie-BG: r={r_mie:.4f}, F={f_mie:.3e} N | Mie/QS={f_mie / f_qs:.3f}")
        if T >= 10000.0:
            assert f_qs > f_u

    return om_grid, log_om, C_Mie_pr, C_Mie_abs


# =============================================================================
# MODULE 3: Universal NESS Lower Bound, Conductance-Drag Identity, SNR & Gas Heating
# =============================================================================
def run_module_3(om_grid, log_om, C_Mie_pr, C_Mie_abs):
    print("\n" + "=" * 78)
    print("MODULE 3: UNIVERSAL NESS THERMOMETRY vs DIRECT DRAG THEOREMS")
    print("=" * 78)

    # 3A. Sharper universal NESS lower bound via Jensen's inequality on s = 1/y
    print("--- 3A. Sharper Universal NESS Lower Bound T_tilde / T > E_f[1/y] > 1/gamma ---")
    # Verify strict convexity f_u''(s) > 0 across wide (u, s) grid
    for u in [1e-3, 0.1, 1.0, 10.0, 50.0]:
        for s in [0.05, 0.5, 1.0, 5.0]:
            z = u / s
            if z < 300.0:
                fpp = (z**3 / (2.0 * u**2 * np.sinh(0.5 * z)**2)) * (0.5 * z / np.tanh(0.5 * z) - 1.0)
                assert fpp > 0.0

    for v in [0.01, 0.1, 0.5, 0.9, 0.99, 0.9999]:
        gamma = 1.0 / np.sqrt(1.0 - v**2)
        r_guo = 1.0 / gamma
        r_iso = np.arctanh(v) / (gamma * v)
        r_X = 3.0 * (gamma**2 * v - np.arctanh(v)) / (2.0 * gamma**3 * v**3)
        r_Y = 0.5 * (3.0 * r_iso - r_X)
        assert r_Y > r_iso > r_X > r_guo
        print(f"  v={v:6.4f} (gamma={gamma:6.2f}): 1/g={r_guo:.6f} < X={r_X:.6f} < "
              f"ISO={r_iso:.6f} < Y,Z={r_Y:.6f} (ISO/Guo={r_iso/r_guo:.3f}x)")

    # 3B. Exact Conductance-Drag Identity G_rad = (3 c^2 / T) Gamma_EH^abs and O(v^2/c^2) kappa_T
    print("\n--- 3B. Exact Conductance-Drag Identity & O(v^2/c^2) NESS Shift (Exact Mie Au) ---")
    for T in [300.0, 3000.0]:
        x = 0.5 * hbar * om_grid / (kB * T)
        w_abs = om_grid**5 * C_Mie_abs * csch2(x)
        w_tot = om_grid**5 * C_Mie_pr * csch2(x)
        Gamma_abs = (hbar**2 / (12.0 * np.pi**2 * c**4 * kB * T)) * np.trapezoid(w_abs, log_om)
        Gamma_tot = (hbar**2 / (12.0 * np.pi**2 * c**4 * kB * T)) * np.trapezoid(w_tot, log_om)
        G_rad = (hbar**2 / (4.0 * np.pi**2 * c**2 * kB * T**2)) * np.trapezoid(w_abs, log_om)
        id_ratio = G_rad / (Gamma_abs * 3.0 * c**2 / T)
        assert abs(id_ratio - 1.0) < 1e-12

        kappa_ana = np.trapezoid(w_abs * (x / 3.0 * coth_safe(x) - 0.5), log_om) / np.trapezoid(w_abs, log_om)
        v_s = 1e-3
        rhs = np.trapezoid(om_grid**4 * C_Mie_abs * P_kernel(x, v_s), log_om)
        r_num = optimize.brentq(
            lambda r: np.trapezoid(om_grid**4 * C_Mie_abs * bose_n(2.0 * x / r), log_om) - rhs,
            0.99, 1.01, xtol=1e-13
        )
        kappa_num = (r_num - 1.0) / (v_s**2)
        assert abs(kappa_ana - kappa_num) / abs(kappa_ana) < 1e-4
        print(f"  Mie Au T={T:5.0f} K: G_rad/(3c^2 Gamma_abs/T) = {id_ratio:.12f}, "
              f"Gamma_tot/Gamma_abs = {Gamma_tot/Gamma_abs:.3f}, "
              f"kappa_T = {kappa_ana:.6f} (num {kappa_num:.6f})")

    # 3C. Exact variational absorption-unitarity ceiling on SNR_T^2
    print("\n--- 3C. Exact Variational ED Absorption-Unitarity Ceiling on SNR_T^2 ---")
    x_sep = optimize.brentq(lambda x: x / (3.0 * np.tanh(x)) - 0.5, 0.1, 3.0, xtol=1e-14)

    def w_u(x):
        return (x / np.sinh(x))**2 if x < 300.0 else 0.0

    def k_fn(x):
        return x / (3.0 * np.tanh(x)) - 0.5

    xc_heat = optimize.brentq(
        lambda xc: 2.0 * k_fn(xc) - (
            integrate.quad(lambda x: w_u(x) * k_fn(x), xc, 60.0, epsrel=1e-12)[0]
            / integrate.quad(lambda x: w_u(x), xc, 60.0, epsrel=1e-12)[0]
        ),
        1.3, 4.0, xtol=1e-13
    )
    num_h, _ = integrate.quad(lambda x: w_u(x) * k_fn(x), xc_heat, 60.0, epsrel=1e-12)
    den_h, _ = integrate.quad(lambda x: w_u(x), xc_heat, 60.0, epsrel=1e-12)
    C_T_heat = (3.0 / (2.0 * np.pi)) * (num_h**2 / den_h)
    C_F_unit = np.pi / 3.0

    xc_cool = optimize.brentq(
        lambda xc: 2.0 * k_fn(xc) - (
            integrate.quad(lambda x: w_u(x) * k_fn(x), 1e-9, xc, epsrel=1e-12)[0]
            / integrate.quad(lambda x: w_u(x), 1e-9, xc, epsrel=1e-12)[0]
        ),
        0.1, 1.28, xtol=1e-13
    )
    num_c, _ = integrate.quad(lambda x: w_u(x) * k_fn(x), 1e-9, xc_cool, epsrel=1e-12)
    den_c, _ = integrate.quad(lambda x: w_u(x), 1e-9, xc_cool, epsrel=1e-12)
    C_T_cool = (3.0 / (2.0 * np.pi)) * (num_c**2 / den_c)

    v_min_300_1s = c * (C_T_heat * (kB * 300.0 / hbar))**(-0.25)
    print(f"  Separatrix x_sep    = {x_sep:.8f}")
    print(f"  Heating optimum: x_cut* = {xc_heat:.8f}, kappa* = {num_h/den_h:.6f}, C_T* = {C_T_heat:.8f}")
    print(f"  Cooling optimum: x_cut- = {xc_cool:.8f}, kappa- = {num_c/den_c:.6f}, C_T- = {C_T_cool:.8f}")
    print(f"  Max ratio SNR_T_ED / SNR_F_ED = {np.sqrt(C_T_heat / C_F_unit):.6f} * (v/c)")
    print(f"  Absolute minimum speed for SNR_T=1 (ED, T=300K, tau=1s): v >= {v_min_300_1s:.3e} m/s ({v_min_300_1s/c:.4e} c)")

    # 3D. Exact relativistic SNR_T vs SNR_F crossover for a blackbody sphere
    print("\n--- 3D. Exact Relativistic Blackbody SNR_T / SNR_F Crossover ---")
    def rel_bb_snr_ratio(v):
        gamma = 1.0 / np.sqrt(1.0 - v**2)
        yp = gamma * (1.0 + v)
        ym = gamma * (1.0 - v)
        r = gamma**0.5 * (1.0 + v**2 / 3.0)**0.25
        A_Q, _ = integrate.quad(lambda y: 1.0 / (2.0 * gamma * v * y**5), ym, yp, epsrel=1e-12)
        A_F, _ = integrate.quad(lambda y: ((y - gamma) / (gamma * v))**2 / (2.0 * gamma * v * y**5), ym, yp, epsrel=1e-12)
        nF2 = (1.0 / gamma) * (2.0 / 3.0) * (gamma**4 * v**2) / (1.5 * (A_F + r**5 / 3.0))
        nT2 = (1.0 / gamma) * 4.0 * r**6 * (r - 1.0)**2 / (A_Q + r**5)
        return np.sqrt(nT2 / nF2)

    v_cross = optimize.brentq(lambda v: rel_bb_snr_ratio(v) - 1.0, 0.5, 0.95, xtol=1e-10)
    g_cross = 1.0 / np.sqrt(1.0 - v_cross**2)
    assert abs(rel_bb_snr_ratio(1e-4) - 1e-4 / np.sqrt(3.0)) / (1e-4 / np.sqrt(3.0)) < 1e-6
    print(f"  Exact blackbody crossover SNR_T = SNR_F at v* = {v_cross:.6f}c (gamma* = {g_cross:.4f})")

    # 3E. Exact Free-Molecular Gas Aerodynamic Heating Cancellation Theorem
    print("\n--- 3E. Exact Free-Molecular Gas Aerodynamic Heating Verification ---")
    m_g = 2.0 * u_amu
    T_g = 300.0
    v_th = np.sqrt(2.0 * kB * T_g / m_g)
    v_bar = np.sqrt(8.0 * kB * T_g / (np.pi * m_g))
    s = 1e-3
    v_g = s * v_th

    def integ_w(w):
        u1 = abs(w - v_g)
        u2 = w + v_g
        ang = (0.5 * m_g * (u2**5 - u1**5) / 5.0 - 2.0 * kB * T_g * (u2**3 - u1**3) / 3.0) / (2.0 * w * v_g)
        return (4.0 / (np.sqrt(np.pi) * v_th**3)) * w**2 * np.exp(-(w / v_th)**2) * ang

    val_num, _ = integrate.quad(integ_w, 0.0, 10.0 * v_th, epsrel=1e-12)
    val_ana = (2.0 / 3.0) * m_g * v_bar * v_g**2
    assert abs(val_num / val_ana - 1.0) < 1e-5
    print(f"  <u (m u^2/2 - 2 kB T)> / [(2/3) m v_bar v^2] at s=1e-3 = {val_num / val_ana:.8f}")
    print(f"  Exact cancellation factor (alpha_M=1, alpha_E=1): p_NESS_gas / p_drag_abs = 6*(1+pi/8)*|kappa_T| = {6*(1+np.pi/8):.4f}*|kappa_T|")


# =============================================================================
# MODULE 4: Experimental Feasibility Atlas & Super-Planckian Mie Window
# =============================================================================
def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: EXPERIMENTAL FEASIBILITY ATLAS & OPTIMAL MIE WINDOW")
    print("=" * 78)

    # SiC dielectric function: Spitzer, Kleinman & Walsh, Phys. Rev. 113, 127 (1959)
    w_TO = 793.0 * cm_inv
    w_LO = 969.0 * cm_inv
    gam_SiC = 4.76 * cm_inv
    eps_inf_SiC = 6.7
    rho_SiC = 3210.0
    w_SPhP = np.sqrt((eps_inf_SiC * w_LO**2 + 2.0 * w_TO**2) / (eps_inf_SiC + 2.0))

    def eps_SiC(om):
        return eps_inf_SiC * (om**2 - w_LO**2 + 1j * gam_SiC * om) / (om**2 - w_TO**2 + 1j * gam_SiC * om)

    # Dense grid covering thermal range + fine sampling across Reststrahlen & Mie resonances
    def eval_mie_sphere(name, a_rad, rho_mat, eps_fn, T, v_ms=1.0, res_w=()):
        beta_hbar = hbar / (kB * T)
        om_lo = 1e-3 * (2.0 / beta_hbar)
        om_hi = 25.0 * (2.0 / beta_hbar)
        parts = [np.geomspace(om_lo, om_hi, 1200)]
        for wr in res_w:
            if om_lo < wr < om_hi:
                parts.append(np.linspace(max(om_lo, 0.85 * wr), min(om_hi, 1.15 * wr), 600))
                parts.append(np.linspace(max(om_lo, 0.98 * wr), min(om_hi, 1.02 * wr), 400))
        # Also refine optical/Mie resonance band ka in [0.4, 12]
        om_m1 = max(om_lo, 0.4 * c / a_rad)
        om_m2 = min(om_hi, 12.0 * c / a_rad)
        if om_m2 > om_m1:
            parts.append(np.linspace(om_m1, om_m2, 1600))
        om = np.unique(np.concatenate(parts))
        log_om = np.log(om)
        x = 0.5 * beta_hbar * om
        c2 = csch2(x)
        eps_vals = eps_fn(om)
        C_pr = np.zeros_like(om)
        C_abs = np.zeros_like(om)
        for i in range(len(om)):
            _, C_pr[i], C_abs[i], _, _ = mie_cross_sections(om[i], a_rad, eps_vals[i])

        pref = hbar**2 / (12.0 * np.pi**2 * c**4 * kB * T)
        Gamma_tot = pref * np.trapezoid(om**5 * C_pr * c2, log_om)
        Gamma_abs = pref * np.trapezoid(om**5 * C_abs * c2, log_om)
        G_rad = (3.0 * c**2 / T) * Gamma_abs
        w_abs = om**5 * C_abs * c2
        I_abs = np.trapezoid(w_abs, log_om)
        has_abs = I_abs > 0.0
        kappa_T = (np.trapezoid(w_abs * (x / 3.0 * coth_safe(x) - 0.5), log_om) / I_abs) if has_abs else float("nan")

        m_p = rho_mat * (4.0 / 3.0) * np.pi * a_rad**3
        gamma_EH = Gamma_tot / m_p
        Gamma_BB = (16.0 * np.pi * a_rad**2 * sigma_SB * T**4) / (3.0 * c**2)
        Q_pr_eff = Gamma_tot / Gamma_BB
        Q_abs_eff = Gamma_abs / Gamma_BB

        # Residual H2 gas drag (diffuse, alpha_M = 1)
        m_H2 = 2.0 * u_amu
        Gamma_gas_1Pa = (1.0 + np.pi / 8.0) * (4.0 / 3.0) * np.pi * a_rad**2 * np.sqrt(8.0 * m_H2 / (np.pi * kB * T))
        p_crit_drag = Gamma_tot / Gamma_gas_1Pa
        p_crit_ness_gas = (
            6.0 * abs(kappa_T) * (1.0 + np.pi / 8.0) * (Gamma_abs / Gamma_gas_1Pa) if has_abs else 0.0
        )

        # Photon-noise SNRs at speed v_ms in tau = 1 s
        SNR_F_1s = np.sqrt(Gamma_tot * v_ms**2 / (2.0 * kB * T))
        if has_abs:
            dT = T * kappa_T * (v_ms / c)**2
            SNR_T_1s = np.sqrt(G_rad * dT**2 / (2.0 * kB * T**2))
            SNR_F_abs_1s = np.sqrt(Gamma_abs * v_ms**2 / (2.0 * kB * T))
            assert np.isclose(SNR_T_1s / SNR_F_abs_1s, np.sqrt(3.0) * abs(kappa_T) * (v_ms / c), rtol=1e-10)
            kT_str = f"{kappa_T:+.3f}"
        else:
            SNR_T_1s = 0.0
            kT_str = "  N/A "

        print(f"{name:17s} T={T:4.0f}K | g_EH={gamma_EH:.3e}/s | Q_pr={Q_pr_eff:5.3f} | Q_abs={Q_abs_eff:5.3f} | "
              f"k_T={kT_str} | p_drag={p_crit_drag:.2e}Pa | p_NG={p_crit_ness_gas:.2e}Pa | "
              f"SNR_F={SNR_F_1s:.2e} | SNR_T={SNR_T_1s:.2e}")
        return dict(
            gamma_EH=gamma_EH, Gamma_tot=Gamma_tot, Gamma_abs=Gamma_abs, G_rad=G_rad,
            Q_pr=Q_pr_eff, Q_abs=Q_abs_eff, kappa_T=kappa_T,
            p_drag=p_crit_drag, p_ng=p_crit_ness_gas, SNR_F=SNR_F_1s, SNR_T=SNR_T_1s, m_p=m_p
        )

    print("Evaluation at v = 1 m/s, tau = 1 s (H2 residual gas, alpha_M = alpha_E = 1):")
    sic_res = {}
    for T in [300.0, 1000.0]:
        for a_um in [0.1, 0.5, 1.0, 2.0, 5.0]:
            sic_res[(T, a_um)] = eval_mie_sphere(
                f"SiC a={a_um:4.1f}um", a_um * 1e-6, rho_SiC, eps_SiC, T, v_ms=1.0,
                res_w=[w_TO, w_SPhP, w_LO]
            )

    # Also Au (a=100nm) and Diamond (eps=5.7, a=1,2,5um from arXiv:2602.21518)
    wp_Au = 9.00 * eV / hbar
    nu_Au = 0.0350 * eV / hbar
    eval_mie_sphere("Au  a= 0.1um", 0.1e-6, 19300.0, lambda w: 1.0 - wp_Au**2 / (w**2 + 1j * w * nu_Au), 300.0, v_ms=1.0)
    eval_mie_sphere("Au  a= 0.1um", 0.1e-6, 19300.0, lambda w: 1.0 - wp_Au**2 / (w**2 + 1j * w * nu_Au), 1000.0, v_ms=1.0)
    diam_res = {}
    for T in [300.0, 1000.0]:
        for a_um in [1.0, 2.0, 5.0]:
            diam_res[(T, a_um)] = eval_mie_sphere(
                f"Diam a={a_um:3.1f}um", a_um * 1e-6, 3510.0,
                lambda w: np.full_like(w, 5.7 + 0j, dtype=complex), T, v_ms=1.0
            )

    # Macroscopic blackbody a=10um, rho=2000 kg/m^3 at T=300, 1000, 2500 K
    print("\nMacroscopic blackbody sphere (a=10 um, rho=2000 kg/m^3, v=1 m/s, tau=1 s):")
    for T in [300.0, 1000.0, 2500.0]:
        a_bb = 10e-6
        m_bb = 2000.0 * (4.0 / 3.0) * np.pi * a_bb**3
        Gamma_bb = (16.0 * np.pi * a_bb**2 * sigma_SB * T**4) / (3.0 * c**2)
        G_rad_bb = 16.0 * np.pi * a_bb**2 * sigma_SB * T**3
        m_H2 = 2.0 * u_amu
        Gamma_gas_1Pa = (1.0 + np.pi / 8.0) * (4.0 / 3.0) * np.pi * a_bb**2 * np.sqrt(8.0 * m_H2 / (np.pi * kB * T))
        p_drag = Gamma_bb / Gamma_gas_1Pa
        p_ng = 6.0 * (1.0 / 3.0) * (1.0 + np.pi / 8.0) * p_drag
        snr_f = np.sqrt(Gamma_bb * 1.0 / (2.0 * kB * T))
        dT = T * (1.0 / 3.0) * (1.0 / c)**2
        snr_t = np.sqrt(G_rad_bb * dT**2 / (2.0 * kB * T**2))
        print(f"  BB a=10um T={T:4.0f}K | g_EH={Gamma_bb/m_bb:.3e}/s | p_drag={p_drag:.2e}Pa | "
              f"p_NG={p_ng:.2e}Pa | SNR_F={snr_f:.2e} | SNR_T={snr_t:.2e}")

    # Key assertions on super-Planckian Mie windows and sign flip of kappa_T
    assert sic_res[(300.0, 2.0)]["Q_pr"] > 2.1
    assert sic_res[(1000.0, 1.0)]["Q_pr"] > 2.1
    assert diam_res[(1000.0, 1.0)]["Q_pr"] > 2.1
    assert sic_res[(300.0, 0.1)]["kappa_T"] > 0.2
    assert sic_res[(1000.0, 0.1)]["kappa_T"] < -0.1

    # Temperature scaling between 300 K and 1000 K (distinguishing EH drag from residual gas)
    r_sic1 = sic_res[(1000.0, 1.0)]["gamma_EH"] / sic_res[(300.0, 1.0)]["gamma_EH"]
    exp_sic1 = np.log(r_sic1) / np.log(1000.0 / 300.0)
    r_diam5 = diam_res[(1000.0, 5.0)]["gamma_EH"] / diam_res[(300.0, 5.0)]["gamma_EH"]
    exp_diam5 = np.log(r_diam5) / np.log(1000.0 / 300.0)
    print(f"\nTemperature scaling (300 K -> 1000 K):")
    print(f"  SiC  a=1.0um: {r_sic1:.1f}x increase (effective T^{exp_sic1:.2f})")
    print(f"  Diam a=5.0um: {r_diam5:.1f}x increase (effective T^{exp_diam5:.2f})")

    # SiC kappa_T sign-flip temperature (heating -> cooling within single-phonon model)
    def kT_SiC(T_val):
        bh = hbar / (kB * T_val)
        om = np.unique(np.concatenate([
            np.geomspace(1e-3 * 2.0 / bh, 25.0 * 2.0 / bh, 1000),
            np.linspace(0.85 * w_TO, 1.15 * w_LO, 800),
        ]))
        x = 0.5 * bh * om
        ev = eps_SiC(om)
        C_abs = np.array([mie_cross_sections(om[i], 0.1e-6, ev[i])[2] for i in range(len(om))])
        w = om**5 * C_abs * csch2(x)
        return np.trapezoid(w * (x / 3.0 * coth_safe(x) - 0.5), np.log(om)) / np.trapezoid(w, np.log(om))

    T_flip_SiC = optimize.brentq(kT_SiC, 300.0, 1000.0, xtol=0.1)
    print(f"  SiC (a=0.1um) single-phonon NESS sign flip kappa_T = 0 at T_flip = {T_flip_SiC:.1f} K")
    assert 500.0 < T_flip_SiC < 550.0

    # Benchmark A: Diamagnetically levitated Diamond microsphere (a=5.0 um, T=1000 K, B_0=10 T bore)
    mu0 = 4.0 * np.pi * 1e-7
    chi_v_diam = -2.2e-5  # arXiv:2602.21518
    rho_diam = 3510.0
    BgradB_diam = mu0 * rho_diam * g_grav / abs(chi_v_diam)
    v_max_diam_10T = 10.0 * np.sqrt(abs(chi_v_diam) / (mu0 * rho_diam))
    v_rms_diam = 0.5 * v_max_diam_10T  # comfortably confined in 10 T magnetic potential
    dd = diam_res[(1000.0, 5.0)]
    m_d = dd["m_p"]
    Gamma_d = dd["Gamma_tot"]
    snr_d_1s = dd["SNR_F"] * v_rms_diam
    tau_d_1 = 1.0 / snr_d_1s**2
    tau_d_5 = 25.0 / snr_d_1s**2
    S_FF_BBR_d = 2.0 * kB * 1000.0 * Gamma_d
    # Wall magnetic Johnson-Nyquist force noise (d_wall = 1 cm, conducting wall sigma_w = 1e6 S/m):
    d_wall = 1.0e-2
    sigma_w = 1.0e6
    S_BB_wall = mu0**2 * sigma_w * kB * 1000.0 / (8.0 * np.pi * d_wall)
    mu_ind = abs(chi_v_diam) * ((4.0 / 3.0) * np.pi * (5.0e-6)**3) / mu0
    S_FF_JN_d = mu_ind**2 * (10.0**2 * (S_BB_wall / d_wall**2))
    # Eddy damping for diamond (wide-bandgap insulator, conservative upper bound sigma_DC <= 1e-6 S/m at 1000 K)
    gradB_lev = BgradB_diam / 10.0
    gamma_eddy_diam = 0.1 * (1e-6 / rho_diam) * (5.0e-6)**2 * gradB_lev**2
    dp_sig_d = Gamma_d * v_rms_diam * tau_d_5
    dp_sql_d = np.sqrt(4.0 * hbar * m_d / tau_d_5)

    print("\n--- Direct-Detection Benchmark A: Diamagnetic Diamond a=5.0 um, T=1000 K, B_0=10 T ---")
    print(f"  Levitation criterion B|grad B|          = {BgradB_diam:.1f} T^2/m (grad B = {gradB_lev:.1f} T/m at 10 T)")
    print(f"  Diamagnetic trap velocity ceiling v_max = {v_max_diam_10T:.3f} m/s (eval at v_rms = {v_rms_diam:.3f} m/s)")
    print(f"  gamma_EH                                = {dd['gamma_EH']:.4e} s^-1 (Q_pr = {dd['Q_pr']:.3f})")
    print(f"  F_EH (v_rms)                            = {Gamma_d * v_rms_diam:.4e} N")
    print(f"  sqrt(S_FF_BBR)                          = {np.sqrt(S_FF_BBR_d):.4e} N/sqrt(Hz)")
    print(f"  Integration time for SNR_BBR = 1        = {tau_d_1:.1f} s ({tau_d_1/60:.1f} min)")
    print(f"  Integration time for SNR_BBR = 5        = {tau_d_5:.1f} s ({tau_d_5/3600:.2f} hr)")
    print(f"  Fractional decay in tau(SNR=5)          = {dd['gamma_EH']*tau_d_5:.3e}")
    print(f"  Signal / SQL momentum ratio (tau=tau_5) = {dp_sig_d / dp_sql_d:.3e}")
    print(f"  Gas crossover pressure p_crit (H2)      = {dd['p_drag']:.3e} Pa ({dd['p_drag']*1e-2:.2e} mbar)")
    print(f"  Wall Johnson-Nyquist sqrt(S_FF_JN)      = {np.sqrt(S_FF_JN_d):.3e} N/sqrt(Hz) ({np.sqrt(S_FF_JN_d/S_FF_BBR_d):.2e}x BBR)")
    print(f"  Diamagnetic eddy damping (sigma=1e-6)   = {gamma_eddy_diam:.3e} s^-1 ({gamma_eddy_diam/dd['gamma_EH']:.2e}x gamma_EH)")
    assert np.sqrt(S_FF_JN_d / S_FF_BBR_d) < 1e-2
    assert gamma_eddy_diam < 1e-6 * dd["gamma_EH"]
    assert dp_sig_d > 1e6 * dp_sql_d

    # Benchmark B: Peak-Q_pr SiC microsphere (a=1.0 um, T=1000 K, v_rms = 1 m/s reference)
    d = sic_res[(1000.0, 1.0)]
    m_s = d["m_p"]
    Gamma_s = d["Gamma_tot"]
    tau_snr5 = (5.0 / d["SNR_F"])**2
    S_FF_BBR = 2.0 * kB * 1000.0 * Gamma_s
    w_L = 2.0 * np.pi * c / 1064e-9
    S_FF_opt_min = (2.0 / 3.0) * (hbar * w_L / c) * (m_s * g_grav)
    gamma_opt_g = g_grav / c
    gamma_eddy_1000K = 0.1 * (1e-2 / rho_SiC) * (1e-6)**2 * 300.0**2
    dp_sig = Gamma_s * 1.0 * tau_snr5
    dp_sql = np.sqrt(4.0 * hbar * m_s / tau_snr5)

    print("\n--- Direct-Detection Benchmark B: SiC a=1.0 um, T=1000 K, v_rms=1 m/s (Optical vs Diamagnetic Contrast) ---")
    print(f"  gamma_EH            = {d['gamma_EH']:.4e} s^-1 (Q_pr = {d['Q_pr']:.3f})")
    print(f"  F_EH (v=1 m/s)      = {Gamma_s:.4e} N")
    print(f"  sqrt(S_FF_BBR)      = {np.sqrt(S_FF_BBR):.4e} N/sqrt(Hz)")
    print(f"  Integration time for SNR_BBR = 1: {(1.0/d['SNR_F'])**2:.1f} s ({(1.0/d['SNR_F'])**2/60:.1f} min)")
    print(f"  Integration time for SNR_BBR = 5: {tau_snr5:.1f} s ({tau_snr5/3600:.2f} hr)")
    print(f"  Fractional velocity decay in tau(SNR=5): dv/v = {d['gamma_EH']*tau_snr5:.3e}")
    print(f"  Signal / SQL momentum ratio (tau=tau_5): {dp_sig / dp_sql:.3e}")
    print(f"  Gas crossover pressure p_crit (H2):      {d['p_drag']:.3e} Pa ({d['p_drag']*1e-2:.2e} mbar)")
    print(f"  Optical gravity-support sqrt(S_FF_opt):  {np.sqrt(S_FF_opt_min):.3e} N/sqrt(Hz) ({np.sqrt(S_FF_opt_min/S_FF_BBR):.1f}x BBR)")
    print(f"  Optical gravity-support Doppler rate g/c:{gamma_opt_g:.3e} s^-1 ({gamma_opt_g/d['gamma_EH']:.1f}x gamma_EH)")
    print(f"  Diamagnetic eddy damping (sigma=0.01S/m):{gamma_eddy_1000K:.3e} s^-1 ({gamma_eddy_1000K/d['gamma_EH']:.2e}x gamma_EH)")
    assert gamma_eddy_1000K < 1e-4 * d["gamma_EH"]
    assert dp_sig > 1e5 * dp_sql


def main():
    t0 = time.time()
    run_module_1()
    om_grid, log_om, C_Mie_pr, C_Mie_abs = run_module_2()
    run_module_3(om_grid, log_om, C_Mie_pr, C_Mie_abs)
    run_module_4()
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
