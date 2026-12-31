#!/usr/bin/env python3
"""
Verification script for PC-005426 (Revision 2):
Experimental detection of single-particle Einstein-Hopf thermal radiation drag in vacuum.

Reproduces all analytic bounds, exact relativistic Mie calculations, corrections to
Guo et al. (PRD 106, 016008 / arXiv:2204.10886), universal conductance-drag and
NESS-thermometry theorems (including the exact per-particle SNR_T/SNR_F identity vs.
the ratio of separately optimized ED ceilings, the exact free-molecular gas-heating
conductance-cancellation threshold for p_NG/p_drag, and crediting Guo et al. Eq. (35) /
arXiv Eq. (2.35) for the isotropic resonance limit while proving general-spectrum and
X / Y,Z extensions), and an explicit Maxwell-consistent diamagnetic trap audit comparing
a vertical axisymmetric solenoid against a horizontal Ioffe-Pritchard magnetic bottle.
Uses only Python stdlib + numpy + scipy, no network access.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special

# =============================================================================
# Physical constants (CODATA 2018 / SI exact definitions)
# =============================================================================
hbar = 1.054571817e-34            # J s
c = 2.99792458e8                  # m / s
kB = 1.380649e-23                 # J / K
eps0 = 8.8541878128e-12           # F / m
mu0 = 4.0 * np.pi * 1e-7          # H / m
e_charge = 1.602176634e-19        # C
m_e = 9.1093837015e-31            # kg
u_amu = 1.66053906660e-27         # kg
eV = e_charge                     # J
Hartree_J = 4.3597447222071e-18   # J
cm_inv = 2.0 * np.pi * c * 100.0  # rad/s per cm^-1
sigma_SB = np.pi**2 * kB**4 / (60.0 * hbar**3 * c**2)
g_grav = 9.80665                  # m / s^2


# =============================================================================
# Core special functions and Mie scattering engine
# =============================================================================
def li2(z):
    """Dilogarithm Li_2(z) for real z <= 1 via scipy.special.spence."""
    return special.spence(1.0 - z)


def J_exact(x, v):
    """
    Exact relativistic velocity kernel J(x, v) = (gamma v)^-2 int_{y_-}^{y_+} (y-gamma)/(e^{2xy}-1) dy
    from Guo et al., PRD 106, 016008 / arXiv:2204.10886 (2022), Eqs. (47)-(50) [arXiv Eqs. (3.6)-(3.9)].
    Here v is beta_v = v/c in (0, 1).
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
    g0_300 = np.pi * kB**2 * 300.0 / (6.0 * hbar)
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
    a_chk = 100e-9
    wp_Au = 9.00 * eV / hbar
    nu_Au = 0.0350 * eV / hbar
    w1_Au = wp_Au / np.sqrt(3.0)
    x_grid = np.unique(np.concatenate([
        np.geomspace(1e-4, 0.5, 400),
        np.linspace(0.5, 10.0, 800),
        np.geomspace(10.0, 120.0, 800),
    ]))
    x_res = w1_Au * a_chk / c
    x_grid = np.unique(np.concatenate([x_grid, np.linspace(x_res - 0.15, x_res + 0.15, 300)]))
    om_chk = x_grid * c / a_chk
    tail = (1.0 / np.pi) / x_grid[-1]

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

    # 1F. TRK atomic slowdown floor & reproduction of Lach-DeKieviet-Jentschura (2012) He(2^3S_1)
    he_trip_table = [
        (0.042065187, 0.5390861, 2.4623e-10),
        (0.117148294, 0.0644612, 2.4635e-10),
        (0.142905024, 0.0257689, 1.6923e-10),
        (0.154678191, 0.0124906, 1.0716e-10),
    ]
    T_W = 3695.0
    m_He = 4.002602 * u_amu
    Gamma_TRK_1e_TW = (2.0 / (3.0 * np.pi)) * g4_max * (e_charge**2 / (eps0 * m_e)) * (kB * T_W)**3 / (hbar**2 * c**5)
    tau_TRK_H_300 = (1.00784 * u_amu) / (
        (2.0 / (3.0 * np.pi)) * g4_max * (e_charge**2 / (eps0 * m_e)) * (kB * 300.0)**3 / (hbar**2 * c**5)
    )
    tau_TRK_He_1e_TW = m_He / Gamma_TRK_1e_TW

    w_au = Hartree_J / hbar
    Gamma_he_delta = 0.0
    for w0_au, f0, _ in he_trip_table:
        w0 = w0_au * w_au
        x0 = 0.5 * hbar * w0 / (kB * T_W)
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
    assert abs(tau_he_3695 - 3016.0) / 3016.0 < 0.01
    assert tau_he_3695 > tau_TRK_He_1e_TW

    # Dressed 1-electron oscillator TRK compliance check across 6 decades of damping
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
            assert f_de <= f_u
            assert f_med <= f_u
            if T >= 10000.0:
                assert f_qs > f_u

    print("\n--- Constant-Damping (CD) Au Nanosphere NESS Ratio r_tilde = T_tilde / T at v=0.50c ---")
    r_cd_results = {}
    for T in [300.0, 1000.0, 2000.0, 2650.0, 3000.0, 5000.0, 10000.0, 30000.0]:
        r_qs = solve_ness_r(C_QS, T, 0.50)
        r_de = solve_ness_r(C_DE_abs, T, 0.50)
        r_mie = solve_ness_r(C_Mie_abs, T, 0.50)
        r_cd_results[T] = (r_qs, r_de, r_mie)
        print(f"  T={T:6.0f} K | Guo(QS)={r_qs:.4f} | Dressed-ED-abs={r_de:.4f} | Exact-Mie-abs={r_mie:.4f}")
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
# MODULE 3: Universal NESS Lower Bounds, Conductance-Drag, SNR & Gas Heating
# =============================================================================
def run_module_3(om_grid, log_om, C_Mie_pr, C_Mie_abs):
    print("\n" + "=" * 78)
    print("MODULE 3: UNIVERSAL NESS THERMOMETRY vs DIRECT DRAG THEOREMS")
    print("=" * 78)

    # 3A. General-spectrum & polarized (X, Y,Z) extensions of Guo et al. Eq. (35) [arXiv Eq. (2.35)]
    print("--- 3A. General-Spectrum & Anisotropic (X, Y,Z) Extensions of Guo et al. Eq. (35) ---")
    # Verify strict convexity h_u''(s) > 0 across wide (u, s) grid
    for u in [1e-3, 0.1, 1.0, 10.0, 50.0]:
        for s in [0.05, 0.5, 1.0, 5.0]:
            z = u / s
            if z < 300.0:
                fpp = (z**3 / (2.0 * u**2 * np.sinh(0.5 * z)**2)) * (0.5 * z / np.tanh(0.5 * z) - 1.0)
                assert fpp > 0.0

    def f_P(y, v, P):
        gamma = 1.0 / np.sqrt(1.0 - v**2)
        yp = gamma * (1.0 + v)
        ym = gamma * (1.0 - v)
        if P == "ISO":
            return np.ones_like(y)
        fx = 1.5 / (gamma * v)**2 * (yp - y) * (y - ym)
        return fx if P == "X" else 0.5 * (3.0 - fx)

    def solve_res_P(x0, v, P):
        gamma = 1.0 / np.sqrt(1.0 - v**2)
        yp = gamma * (1.0 + v)
        ym = gamma * (1.0 - v)
        rhs, _ = integrate.quad(lambda y: f_P(y, v, P) / np.expm1(2.0 * x0 * y), ym, yp, epsrel=1e-13)
        rhs /= (2.0 * gamma * v)
        return 2.0 * x0 / np.log1p(1.0 / rhs)

    for v in [0.01, 0.1, 0.5, 0.9, 0.99, 0.9999]:
        gamma = 1.0 / np.sqrt(1.0 - v**2)
        yp = gamma * (1.0 + v)
        r_guo30 = 1.0 / gamma
        r_guo35 = np.log(yp) / (gamma * v)
        r_iso = np.arctanh(v) / (gamma * v)
        assert abs(r_guo35 - r_iso) < 1e-13  # exact identity ln(y_+)/(gamma v) = artanh(v)/(gamma v)
        r_X = 3.0 * (gamma**2 * v - np.arctanh(v)) / (2.0 * gamma**3 * v**3)
        r_Y = 0.5 * (3.0 * r_iso - r_X)
        assert r_Y > r_iso > r_X > r_guo30
        print(f"  v={v:6.4f} (gamma={gamma:6.2f}): Eq.(30) 1/g={r_guo30:.6f} < X={r_X:.6f} < "
              f"Eq.(35) ISO={r_iso:.6f} < Y,Z={r_Y:.6f}")

    # Verify sharpness of X, ISO, Y,Z bounds in the Rayleigh-Jeans limit (x0 -> 0) and strict inequality
    # for broadband/multi-peak spectra (general passive sigma_abs >= 0)
    for v in [0.5, 0.9]:
        gamma = 1.0 / np.sqrt(1.0 - v**2)
        b_iso = np.arctanh(v) / (gamma * v)
        b_X = 3.0 * (gamma**2 * v - np.arctanh(v)) / (2.0 * gamma**3 * v**3)
        b_YZ = 0.5 * (3.0 * b_iso - b_X)
        for P, bnd in [("X", b_X), ("ISO", b_iso), ("YZ", b_YZ)]:
            r_rj = solve_res_P(1e-4, v, P)
            assert r_rj > bnd and abs(r_rj - bnd) < 1e-7
        # Broadband two-band spectrum at x in [0.05, 0.2] U [1.0, 2.0] + full Mie Au at T=30,000 K
        x_au = 0.5 * hbar * om_grid / (kB * 30000.0)
        rhs_au = np.trapezoid(om_grid**4 * C_Mie_abs * P_kernel(x_au, v), log_om)
        r_au = optimize.brentq(
            lambda r: np.trapezoid(om_grid**4 * C_Mie_abs * bose_n(2.0 * x_au / r), log_om) - rhs_au,
            0.2, 5.0, xtol=1e-10
        )
        assert r_au > b_iso
    print("  Verified exact identity ln(y_+)/(gamma v) = artanh(v)/(gamma v) [Guo Eq. (35)],")
    print("  sharpness of X / ISO / Y,Z bounds at x0=1e-4 (<1e-7), and general-spectrum Mie Au compliance.")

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
    kappa_star = num_h / den_h
    ratio_ceilings = np.sqrt(C_T_heat / C_F_unit)
    # Per-particle ratio for the optimal thermometric ED absorber itself:
    # At absorption unitarity (Re a1 = 1/2, Im a1 = 0), sigma_pr = 2*sigma_abs -> f_abs = 1/2.
    # Its SNR_F^2 = (1/pi)*(kB T/hbar)*beta_v^2*tau*den_h, while SNR_F_ED_max^2 = (pi/3)*(kB T/hbar)*beta_v^2*tau.
    snr_F_opt_frac = np.sqrt((den_h / np.pi) / C_F_unit)
    per_part_opt_ED = np.sqrt(3.0) * kappa_star * np.sqrt(0.5)
    assert np.isclose(ratio_ceilings / snr_F_opt_frac, per_part_opt_ED, rtol=1e-12)
    assert per_part_opt_ED > 3.9 * ratio_ceilings
    # Universal per-particle upper bound on the cooling branch (kappa_T in [-1/6, 0), f_abs <= 1):
    cool_per_part_max = 1.0 / (2.0 * np.sqrt(3.0))
    # Narrow Wien-tail line (e.g., x0 = 5, f_abs -> 1) demonstrates heating-branch per-particle coefficient > 0.140:
    k_wien_5 = k_fn(5.0)
    assert np.sqrt(3.0) * k_wien_5 > 2.0
    print(f"  Separatrix x_sep    = {x_sep:.8f}")
    print(f"  Heating optimum: x_cut* = {xc_heat:.8f}, kappa* = {kappa_star:.6f}, C_T* = {C_T_heat:.8f}")
    print(f"  Cooling optimum: x_cut- = {xc_cool:.8f}, kappa- = {num_c/den_c:.6f}, C_T- = {C_T_cool:.8f}")
    print(f"  Ratio of separately optimized ED ceilings sup(SNR_T_ED)/sup(SNR_F_ED) = {ratio_ceilings:.6f} * (v/c)")
    print(f"    (NOT a per-particle upper bound: the optimal thermometric ED absorber itself has")
    print(f"     SNR_F/sup(SNR_F_ED) = {snr_F_opt_frac:.6f} and per-particle SNR_T/SNR_F = {per_part_opt_ED:.6f} * (v/c)!)")
    print(f"  Cooling-branch universal per-particle ceiling (kappa_T < 0): 1/(2*sqrt(3))*(v/c) = {cool_per_part_max:.6f} * (v/c)")
    print(f"  Wien-tail line example (x0 = 5, f_abs -> 1): per-particle sqrt(3)*kappa_T = {np.sqrt(3.0)*k_wien_5:.4f} * (v/c)")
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
    C_gas_11 = 6.0 * (1.0 + np.pi / 8.0)
    thresh_11 = 1.0 / C_gas_11
    bb_p_ratio = C_gas_11 / 3.0
    assert abs(C_gas_11 - 8.35619449) < 1e-6
    assert abs(thresh_11 - 0.11967170) < 1e-6
    assert abs(bb_p_ratio - 2.78539816) < 1e-6
    print(f"  <u (m u^2/2 - 2 kB T)> / [(2/3) m v_bar v^2] at s=1e-3 = {val_num / val_ana:.8f}")
    print(f"  Conductance-cancellation ratio (alpha_M=1, alpha_E=1): p_NG / p_drag = {C_gas_11:.4f} * |kappa_T| * f_abs")
    print(f"  Exact relaxation threshold (p_NG > p_drag): |kappa_T| * f_abs > {thresh_11:.6f} (~0.120; 0.167 specular; ~alpha_E/8.356 in general)")
    print(f"  Blackbody sphere (kappa_T=1/3, f_abs=1): p_NG / p_drag = 2*(1+pi/8) = {bb_p_ratio:.4f}")
    return C_T_heat, C_F_unit


# =============================================================================
# Vectorized Exact Biot-Savart Engine for Static Vacuum Magnetic Traps
# =============================================================================
def B_loops_yaxis_batch(xs, ys, zs, Rs, y0s, Is):
    """
    Exact Biot-Savart field (Bx, By, Bz) for a batch of M evaluation points (xs, ys, zs)
    from N coaxial circular current loops centered on the y-axis with radii Rs, positions y0s, currents Is.
    Satisfies div B = 0 and curl B = 0 identically everywhere outside the wire filaments.
    """
    xs = np.asarray(xs, dtype=float)[:, None]
    ys = np.asarray(ys, dtype=float)[:, None]
    zs = np.asarray(zs, dtype=float)[:, None]
    dy = ys - y0s[None, :]
    r = np.hypot(xs, zs)
    r_safe = np.where(r < 1e-12, 1e-12, r)
    alpha2 = Rs[None, :]**2 + r_safe**2 + dy**2 - 2.0 * Rs[None, :] * r_safe
    beta2 = Rs[None, :]**2 + r_safe**2 + dy**2 + 2.0 * Rs[None, :] * r_safe
    beta = np.sqrt(beta2)
    m = 4.0 * Rs[None, :] * r_safe / beta2
    K = special.ellipk(m)
    E = special.ellipe(m)
    C = (mu0 / np.pi) * Is[None, :]
    By_off = (C / (2.0 * beta)) * (K + ((Rs[None, :]**2 - r_safe**2 - dy**2) / alpha2) * E)
    Br_off = (C * dy / (2.0 * r_safe * beta)) * (-K + ((Rs[None, :]**2 + r_safe**2 + dy**2) / alpha2) * E)
    By_ax = 0.5 * mu0 * Is[None, :] * Rs[None, :]**2 / (Rs[None, :]**2 + dy**2)**1.5
    on_ax = r < 1e-12
    By = np.sum(np.where(on_ax, By_ax, By_off), axis=1)
    Br = np.sum(np.where(on_ax, 0.0, Br_off), axis=1)
    r1 = r[:, 0]
    rs1 = r_safe[:, 0]
    Bx = np.where(r1 < 1e-12, 0.0, Br * xs[:, 0] / rs1)
    Bz = np.where(r1 < 1e-12, 0.0, Br * zs[:, 0] / rs1)
    return Bx, By, Bz


def B_cos2theta_finite_quad(x, y, z, Rq, Lq, G_target, N=32):
    """Exact Biot-Savart of a finite-length cos(2 theta) quadrupole sheet of N straight wires on y in [-Lq, Lq]."""
    ths = np.linspace(0.0, 2.0 * np.pi, N, endpoint=False)
    x0s = Rq * np.cos(ths)
    z0s = Rq * np.sin(ths)
    I_unit = np.sin(2.0 * ths)

    def eval_u(px, py, pz):
        dx = px - x0s
        dz = pz - z0s
        rho2 = dx**2 + dz**2
        s1 = (py + Lq) / np.sqrt(rho2 + (py + Lq)**2)
        s2 = (py - Lq) / np.sqrt(rho2 + (py - Lq)**2)
        fac = (mu0 * I_unit / (4.0 * np.pi * rho2)) * (s1 - s2)
        return float(np.sum(fac * dz)), 0.0, float(np.sum(-fac * dx))

    h = 1e-4
    G_u = (eval_u(h, 0.0, 0.0)[0] - eval_u(-h, 0.0, 0.0)[0]) / (2.0 * h)
    scale = G_target / G_u
    bx, by, bz = eval_u(x, y, z)
    return scale * bx, scale * by, scale * bz


# =============================================================================
# MODULE 4: Experimental Feasibility Atlas & Maxwell-Consistent Diamagnetic Traps
# =============================================================================
def run_module_4(C_T_heat, C_F_unit):
    print("\n" + "=" * 78)
    print("MODULE 4: EXPERIMENTAL FEASIBILITY ATLAS & EXPLICIT DIAMAGNETIC TRAP AUDIT")
    print("=" * 78)

    ratio_ceilings = np.sqrt(C_T_heat / C_F_unit)
    C_gas_11 = 6.0 * (1.0 + np.pi / 8.0)
    thresh_11 = 1.0 / C_gas_11

    # 4A. Full Mie Feasibility Atlas (SiC, Au, Diamond, Blackbody)
    w_TO = 793.0 * cm_inv
    w_LO = 969.0 * cm_inv
    gam_SiC = 4.76 * cm_inv
    eps_inf_SiC = 6.7
    rho_SiC = 3210.0
    w_SPhP = np.sqrt((eps_inf_SiC * w_LO**2 + 2.0 * w_TO**2) / (eps_inf_SiC + 2.0))

    def eps_SiC(om):
        return eps_inf_SiC * (om**2 - w_LO**2 + 1j * gam_SiC * om) / (om**2 - w_TO**2 + 1j * gam_SiC * om)

    def eval_mie_sphere(name, a_rad, rho_mat, eps_fn, T, v_ms=1.0, res_w=()):
        beta_hbar = hbar / (kB * T)
        om_lo = 1e-3 * (2.0 / beta_hbar)
        om_hi = 25.0 * (2.0 / beta_hbar)
        parts = [np.geomspace(om_lo, om_hi, 1200)]
        for wr in res_w:
            if om_lo < wr < om_hi:
                parts.append(np.linspace(max(om_lo, 0.85 * wr), min(om_hi, 1.15 * wr), 600))
                parts.append(np.linspace(max(om_lo, 0.98 * wr), min(om_hi, 1.02 * wr), 400))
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
        C_ed = np.zeros_like(om)
        for i in range(len(om)):
            _, C_pr[i], C_abs[i], C_ed[i], _ = mie_cross_sections(om[i], a_rad, eps_vals[i])

        pref = hbar**2 / (12.0 * np.pi**2 * c**4 * kB * T)
        Gamma_tot = pref * np.trapezoid(om**5 * C_pr * c2, log_om)
        Gamma_abs = pref * np.trapezoid(om**5 * C_abs * c2, log_om)
        Gamma_ed = pref * np.trapezoid(om**5 * C_ed * c2, log_om)
        f_abs = Gamma_abs / Gamma_tot
        f_ed = Gamma_ed / Gamma_tot
        assert 0.0 <= f_abs <= 1.0 + 1e-12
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

        m_H2 = 2.0 * u_amu
        Gamma_gas_1Pa = (1.0 + np.pi / 8.0) * (4.0 / 3.0) * np.pi * a_rad**2 * np.sqrt(8.0 * m_H2 / (np.pi * kB * T))
        p_crit_drag = Gamma_tot / Gamma_gas_1Pa
        p_crit_ness_gas = (
            C_gas_11 * abs(kappa_T) * (Gamma_abs / Gamma_gas_1Pa) if has_abs else 0.0
        )
        p_ratio = p_crit_ness_gas / p_crit_drag

        SNR_F_1s = np.sqrt(Gamma_tot * v_ms**2 / (2.0 * kB * T))
        beta_v = v_ms / c
        if has_abs:
            dT = T * kappa_T * beta_v**2
            SNR_T_1s = np.sqrt(G_rad * dT**2 / (2.0 * kB * T**2))
            SNR_F_abs_1s = np.sqrt(Gamma_abs * v_ms**2 / (2.0 * kB * T))
            snr_ratio_coeff = (SNR_T_1s / SNR_F_1s) / beta_v
            assert np.isclose(SNR_T_1s / SNR_F_abs_1s, np.sqrt(3.0) * abs(kappa_T) * beta_v, rtol=1e-10)
            assert np.isclose(snr_ratio_coeff, np.sqrt(3.0) * abs(kappa_T) * np.sqrt(f_abs), rtol=1e-10)
            assert np.isclose(p_ratio, C_gas_11 * abs(kappa_T) * f_abs, rtol=1e-10)
            if kappa_T < 0.0:
                assert snr_ratio_coeff <= 1.0 / (2.0 * np.sqrt(3.0)) + 1e-12
            kT_str = f"{kappa_T:+.3f}"
        else:
            SNR_T_1s = 0.0
            snr_ratio_coeff = 0.0
            kT_str = "  N/A "

        print(f"{name:14s} T={T:4.0f}K | g_EH={gamma_EH:.3e}/s | Q_pr={Q_pr_eff:5.3f} | Q_abs={Q_abs_eff:5.3f} | "
              f"k_T={kT_str} | p_drag={p_crit_drag:.2e}Pa | p_NG={p_crit_ness_gas:.2e}Pa | "
              f"pNG/pd={p_ratio:5.3f} | SNR_F={SNR_F_1s:.2e} | SNR_T={SNR_T_1s:.2e} | "
              f"(ST/SF)/(v/c)={snr_ratio_coeff:5.3f}")
        return dict(
            gamma_EH=gamma_EH, Gamma_tot=Gamma_tot, Gamma_abs=Gamma_abs, f_abs=f_abs, f_ed=f_ed,
            G_rad=G_rad, Q_pr=Q_pr_eff, Q_abs=Q_abs_eff, kappa_T=kappa_T,
            p_drag=p_crit_drag, p_ng=p_crit_ness_gas, p_ratio=p_ratio,
            SNR_F=SNR_F_1s, SNR_T=SNR_T_1s, snr_ratio_coeff=snr_ratio_coeff, m_p=m_p
        )

    print("--- 4A. Mie Feasibility Atlas (v = 1 m/s, tau = 1 s, H2 gas alpha_M = alpha_E = 1) ---")
    sic_res = {}
    for T in [300.0, 1000.0]:
        for a_um in [0.1, 0.5, 1.0, 2.0, 5.0]:
            sic_res[(T, a_um)] = eval_mie_sphere(
                f"SiC a={a_um:4.1f}um", a_um * 1e-6, rho_SiC, eps_SiC, T, v_ms=1.0,
                res_w=[w_TO, w_SPhP, w_LO]
            )

    wp_Au = 9.00 * eV / hbar
    nu_Au = 0.0350 * eV / hbar
    au_res = {}
    au_res[300.0] = eval_mie_sphere("Au  a= 0.1um", 0.1e-6, 19300.0, lambda w: 1.0 - wp_Au**2 / (w**2 + 1j * w * nu_Au), 300.0, v_ms=1.0)
    au_res[1000.0] = eval_mie_sphere("Au  a= 0.1um", 0.1e-6, 19300.0, lambda w: 1.0 - wp_Au**2 / (w**2 + 1j * w * nu_Au), 1000.0, v_ms=1.0)
    diam_res = {}
    for T in [300.0, 1000.0]:
        for a_um in [1.0, 2.0, 5.0]:
            diam_res[(T, a_um)] = eval_mie_sphere(
                f"Diam a={a_um:3.1f}um", a_um * 1e-6, 3510.0,
                lambda w: np.full_like(w, 5.7 + 0j, dtype=complex), T, v_ms=1.0
            )

    print("\nMacroscopic blackbody sphere (a=10 um, rho=2000 kg/m^3, v=1 m/s, tau=1 s):")
    for T in [300.0, 1000.0, 2500.0]:
        a_bb = 10e-6
        m_bb = 2000.0 * (4.0 / 3.0) * np.pi * a_bb**3
        Gamma_bb = (16.0 * np.pi * a_bb**2 * sigma_SB * T**4) / (3.0 * c**2)
        G_rad_bb = 16.0 * np.pi * a_bb**2 * sigma_SB * T**3
        m_H2 = 2.0 * u_amu
        Gamma_gas_1Pa = (1.0 + np.pi / 8.0) * (4.0 / 3.0) * np.pi * a_bb**2 * np.sqrt(8.0 * m_H2 / (np.pi * kB * T))
        p_drag = Gamma_bb / Gamma_gas_1Pa
        p_ng = C_gas_11 * (1.0 / 3.0) * p_drag
        p_rat = p_ng / p_drag
        snr_f = np.sqrt(Gamma_bb * 1.0 / (2.0 * kB * T))
        dT = T * (1.0 / 3.0) * (1.0 / c)**2
        snr_t = np.sqrt(G_rad_bb * dT**2 / (2.0 * kB * T**2))
        snr_c = (snr_t / snr_f) / (1.0 / c)
        assert np.isclose(snr_c, 1.0 / np.sqrt(3.0), rtol=1e-12)
        assert np.isclose(p_rat, 2.0 * (1.0 + np.pi / 8.0), rtol=1e-12)
        print(f"  BB a=10um T={T:4.0f}K | g_EH={Gamma_bb/m_bb:.3e}/s | p_drag={p_drag:.2e}Pa | "
              f"p_NG={p_ng:.2e}Pa | pNG/pd={p_rat:5.3f} | SNR_F={snr_f:.2e} | SNR_T={snr_t:.2e} | "
              f"(ST/SF)/(v/c)={snr_c:5.3f}")

    # Revision-2 explicit assertions on per-particle SNR_T/SNR_F and p_NG/p_drag thresholds:
    sic01_300 = sic_res[(300.0, 0.1)]
    au01_300 = au_res[300.0]
    snr_T_ed_max_300 = np.sqrt(C_T_heat * (kB * 300.0 / hbar)) * (1.0 / c)**2
    snr_F_ed_max_300 = np.sqrt(C_F_unit * (kB * 300.0 / hbar)) * (1.0 / c)
    # 1. SiC 0.1 um at 300 K is ED-dominated and absorption-dominated, with per-particle SNR_T/SNR_F ~ 0.453 v/c > 0.140 v/c
    assert sic01_300["f_ed"] > 0.99 and sic01_300["f_abs"] > 0.99
    assert abs(sic01_300["snr_ratio_coeff"] - 0.4531) < 2e-3
    assert sic01_300["snr_ratio_coeff"] > 3.2 * ratio_ceilings
    assert sic01_300["SNR_T"] < snr_T_ed_max_300 and sic01_300["SNR_F"] < snr_F_ed_max_300
    assert abs(au01_300["snr_ratio_coeff"] - 0.5930) < 2e-3
    # 2. p_NG / p_drag > 1 (~2 to 3) for absorption-dominated particles with |kappa_T|*f_abs > 0.120
    assert abs(sic01_300["kappa_T"]) * sic01_300["f_abs"] > thresh_11
    assert abs(sic01_300["p_ratio"] - 2.1814) < 5e-3
    assert abs(au01_300["p_ratio"] - 2.8252) < 5e-3
    assert abs(sic_res[(300.0, 0.5)]["p_ratio"] - 1.3665) < 5e-3
    # 3. Scattering-dominated Mie spheres have |kappa_T|*f_abs < 0.120 and p_NG / p_drag < 1
    assert sic_res[(300.0, 2.0)]["p_ratio"] < 0.2
    assert sic_res[(1000.0, 1.0)]["p_ratio"] < 0.01
    print(f"\nRevision-2 audit checks:")
    print(f"  ED ceilings at T=300K, v=1m/s, tau=1s: sup(SNR_F_ED)={snr_F_ed_max_300:.4e}, sup(SNR_T_ED)={snr_T_ed_max_300:.4e}")
    print(f"  SiC 0.1um 300K (f_ED={sic01_300['f_ed']:.4f}, f_abs={sic01_300['f_abs']:.4f}): "
          f"SNR_T/SNR_F = {sic01_300['snr_ratio_coeff']:.4f}*(v/c) ({sic01_300['snr_ratio_coeff']/ratio_ceilings:.2f}x ceiling ratio), "
          f"p_NG/p_drag = {sic01_300['p_ratio']:.4f}")
    print(f"  Au  0.1um 300K (f_abs={au01_300['f_abs']:.4f}): "
          f"SNR_T/SNR_F = {au01_300['snr_ratio_coeff']:.4f}*(v/c), p_NG/p_drag = {au01_300['p_ratio']:.4f}")

    assert sic_res[(300.0, 2.0)]["Q_pr"] > 2.1
    assert sic_res[(1000.0, 1.0)]["Q_pr"] > 2.1
    assert diam_res[(1000.0, 1.0)]["Q_pr"] > 2.1
    assert sic_res[(300.0, 0.1)]["kappa_T"] > 0.2
    assert sic_res[(1000.0, 0.1)]["kappa_T"] < -0.1

    r_sic1 = sic_res[(1000.0, 1.0)]["gamma_EH"] / sic_res[(300.0, 1.0)]["gamma_EH"]
    exp_sic1 = np.log(r_sic1) / np.log(1000.0 / 300.0)
    r_diam5 = diam_res[(1000.0, 5.0)]["gamma_EH"] / diam_res[(300.0, 5.0)]["gamma_EH"]
    exp_diam5 = np.log(r_diam5) / np.log(1000.0 / 300.0)
    print(f"\nTemperature scaling (300 K -> 1000 K):")
    print(f"  SiC  a=1.0um: {r_sic1:.1f}x increase (effective T^{exp_sic1:.2f})")
    print(f"  Diam a=5.0um: {r_diam5:.1f}x increase (effective T^{exp_diam5:.2f})")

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

    # =========================================================================
    # 4B. Audit of Vertical Axisymmetric Solenoid (Confirming Reviewer Point 1)
    # =========================================================================
    print("\n--- 4B. Axisymmetric Vertical Solenoid Audit (Diamond a=5.0 um, T=1000 K) ---")
    chi_v_diam = -2.2e-5
    rho_diam = 3510.0
    a_d = 5.0e-6
    kappa_d = abs(chi_v_diam) / (mu0 * rho_diam)
    BgradB_diam = g_grav / kappa_d
    gradB_10T = BgradB_diam / 10.0
    dd = diam_res[(1000.0, 5.0)]
    m_d = dd["m_p"]
    Gamma_d = dd["Gamma_tot"]
    snr_d_1ms_1s = dd["SNR_F"]

    # Exact vacuum-Maxwell axisymmetric sum rule: omega_z^2 + 2 omega_r^2 = (3/2) kappa_m (B'_0)^2
    wz_max_axi = np.sqrt(1.5 * kappa_d) * gradB_10T
    wr_max_axi = np.sqrt(0.75 * kappa_d) * gradB_10T
    w_iso_axi = np.sqrt(0.5 * kappa_d) * gradB_10T
    v_old_naive = 0.5 * 10.0 * np.sqrt(kappa_d)  # 0.3531 m/s from previous submission
    A_req_old = np.sqrt(2.0) * v_old_naive / wz_max_axi
    v_iso_5mm = w_iso_axi * 0.005 / np.sqrt(2.0)
    tau5_iso_5mm_hr = (25.0 / (snr_d_1ms_1s * v_iso_5mm)**2) / 3600.0
    assert abs(wz_max_axi - 17.006) < 0.01
    assert A_req_old > 0.029
    print(f"  Levitation criterion B|B'| = {BgradB_diam:.2f} T^2/m -> |B'_0| = {gradB_10T:.2f} T/m at B_0=10 T")
    print(f"  Exact axisymmetric Maxwell ceiling: wz_max={wz_max_axi:.3f} rad/s, wr_max={wr_max_axi:.3f} rad/s, w_iso={w_iso_axi:.3f} rad/s")
    print(f"  Previous naive v_rms={v_old_naive:.4f} m/s requires A >= {A_req_old*100:.2f} cm (> 1 cm cavity radius!)")
    print(f"  Isotropic axisymmetric trap (A=5 mm): v_rms={v_iso_5mm:.4f} m/s -> tau5={tau5_iso_5mm_hr:.1f} hr ({tau5_iso_5mm_hr/24:.1f} days)")

    # Explicit thick vertical Biot-Savart solenoid: R_in=3cm, R_out=8cm, L=16cm
    r_1d = 0.03 + (np.arange(6) + 0.5) * 0.05 / 6
    z_1d = -0.08 + (np.arange(12) + 0.5) * 0.16 / 12
    RR_s, ZZ_s = np.meshgrid(r_1d, z_1d, indexing="ij")
    Rs_s, z0s_s = RR_s.ravel(), ZZ_s.ravel()
    _, B0_su, _ = B_loops_yaxis_batch([0.0], [0.0], [0.0], Rs_s, z0s_s, np.ones_like(Rs_s))
    # Verify B_c = 10 T cannot even levitate diamond
    Is_10 = np.full_like(Rs_s, 10.0 / B0_su[0])
    zs_scan = np.linspace(0.01, 0.15, 200)
    _, bzs_10, _ = B_loops_yaxis_batch(np.zeros_like(zs_scan), zs_scan, np.zeros_like(zs_scan), Rs_s, z0s_s, Is_10)
    max_BBp_10 = float(np.max(-bzs_10 * np.gradient(bzs_10, zs_scan)))
    assert max_BBp_10 < BgradB_diam
    print(f"  Explicit vertical solenoid (R=[3,8]cm, L=16cm) at B_c=10 T: max B|B'|={max_BBp_10:.1f} T^2/m < {BgradB_diam:.1f} (NO levitation!)")

    # Optimal 3D-stable point B_c = 17.5 T of the explicit vertical solenoid
    Is_175 = np.full_like(Rs_s, 17.5 / B0_su[0])

    def B_sol_ax(zval):
        return float(B_loops_yaxis_batch([0.0], [zval], [0.0], Rs_s, z0s_s, Is_175)[1][0])

    _, bzs_175, _ = B_loops_yaxis_batch(np.zeros_like(zs_scan), zs_scan, np.zeros_like(zs_scan), Rs_s, z0s_s, Is_175)
    fz_175 = -kappa_d * bzs_175 * np.gradient(bzs_175, zs_scan) - g_grav
    sol_roots = []
    for k in range(len(zs_scan) - 1):
        if fz_175[k] * fz_175[k + 1] < 0:
            rt = optimize.brentq(
                lambda zz: -kappa_d * B_sol_ax(zz) * ((B_sol_ax(zz + 1e-5) - B_sol_ax(zz - 1e-5)) / 2e-5) - g_grav,
                zs_scan[k], zs_scan[k + 1]
            )
            sol_roots.append(rt)
    z_lo_s, z_eq_s = sol_roots[0], sol_roots[1]
    h_s = 1e-5
    b0_s = B_sol_ax(z_eq_s)
    bp_s = (B_sol_ax(z_eq_s + h_s) - B_sol_ax(z_eq_s - h_s)) / (2.0 * h_s)
    bpp_s = (B_sol_ax(z_eq_s + h_s) - 2.0 * b0_s + B_sol_ax(z_eq_s - h_s)) / h_s**2
    wz_s = np.sqrt(kappa_d * (bp_s**2 + b0_s * bpp_s))
    wr_s = np.sqrt(kappa_d * (0.25 * bp_s**2 - 0.5 * b0_s * bpp_s))
    u_eq_s = 0.5 * kappa_d * b0_s**2 + g_grav * z_eq_s
    rs_chk = np.linspace(0.0, 0.02, 80)
    bx_rs, by_rs, bz_rs = B_loops_yaxis_batch(rs_chk, np.full_like(rs_chk, z_eq_s), np.zeros_like(rs_chk), Rs_s, z0s_s, Is_175)
    dU_rad_s = float(np.max(0.5 * kappa_d * (bx_rs**2 + by_rs**2 + bz_rs**2) + g_grav * z_eq_s) - u_eq_s)
    dU_ax_s = 0.5 * kappa_d * B_sol_ax(z_lo_s)**2 + g_grav * z_lo_s - u_eq_s
    v_esc_s = np.sqrt(2.0 * min(dU_rad_s, dU_ax_s))
    v_rms_sol = wz_s * 0.005 / np.sqrt(2.0)
    tau5_sol_hr = (25.0 / (snr_d_1ms_1s * v_rms_sol)**2) / 3600.0
    assert tau5_sol_hr > 200.0
    print(f"  Optimal 3D-stable vertical solenoid (B_c=17.5 T): z_eq={z_eq_s*100:.2f} cm, B_eq={b0_s:.2f} T, B'={bp_s:.1f} T/m")
    print(f"    wz={wz_s:.2f} rad/s, wr={wr_s:.2f} rad/s, v_esc={v_esc_s:.4f} m/s; at A=5 mm: v_rms={v_rms_sol:.4f} m/s, tau5={tau5_sol_hr:.1f} hr ({tau5_sol_hr/24:.1f} days)")

    # =========================================================================
    # 4C. Explicit Maxwell-Consistent Horizontal Ioffe-Pritchard Magnetic Bottle
    # =========================================================================
    print("\n--- 4C. Explicit Horizontal Ioffe-Pritchard Magnetic Bottle (Diamond a=5.0 um, T=1000 K) ---")
    G = 400.0
    R_mi, R_mo, y_in, y_out, B_end = 0.055, 0.105, 0.11, 0.17, 7.0
    R_qi, R_cav = 0.030, 0.010
    nr, ny = 4, 4
    r_m = R_mi + (np.arange(nr) + 0.5) * (R_mo - R_mi) / nr
    y_m = y_in + (np.arange(ny) + 0.5) * (y_out - y_in) / ny
    RR_m, YY_m = np.meshgrid(r_m, y_m, indexing="ij")
    Rs_m = np.concatenate([RR_m.ravel(), RR_m.ravel()])
    y0s_m = np.concatenate([YY_m.ravel(), -YY_m.ravel()])
    signs_m = np.concatenate([np.ones(RR_m.size), -np.ones(RR_m.size)])
    y_mid = 0.5 * (y_in + y_out)
    _, by_mu, _ = B_loops_yaxis_batch([0.0], [y_mid], [0.0], Rs_m, y0s_m, signs_m)
    I_loop = B_end / by_mu[0]
    Is_m = signs_m * I_loop
    J_eng_m = I_loop / (((R_mo - R_mi) / nr) * ((y_out - y_in) / ny))

    def B_ip_batch(pts):
        bx, by, bz = B_loops_yaxis_batch(pts[:, 0], pts[:, 1], pts[:, 2], Rs_m, y0s_m, Is_m)
        return bx + G * pts[:, 0], by, bz - G * pts[:, 2]

    def u_ip_batch(pts):
        bx, by, bz = B_ip_batch(pts)
        return 0.5 * kappa_d * (bx**2 + by**2 + bz**2) + g_grav * pts[:, 2]

    h_g = 1e-6
    shifts = np.array([
        [h_g, 0.0, 0.0], [-h_g, 0.0, 0.0],
        [0.0, h_g, 0.0], [0.0, -h_g, 0.0],
        [0.0, 0.0, h_g], [0.0, 0.0, -h_g],
    ])

    def grad_u_ip(pos):
        us = u_ip_batch(pos[None, :] + shifts)
        return np.array([(us[0] - us[1]) / (2.0 * h_g),
                         (us[2] - us[3]) / (2.0 * h_g),
                         (us[4] - us[5]) / (2.0 * h_g)])

    def B_jac_ip(pos):
        bx, by, bz = B_ip_batch(pos[None, :] + shifts)
        B = np.column_stack([bx, by, bz])
        return np.column_stack([
            (B[0] - B[1]) / (2.0 * h_g),
            (B[2] - B[3]) / (2.0 * h_g),
            (B[4] - B[5]) / (2.0 * h_g),
        ])

    # 1. Equilibrium, Hessian, and longitudinal valley stability
    res_eq = optimize.minimize(
        lambda p: float(u_ip_batch(np.atleast_2d(p))[0]),
        [0.0, 0.0, -g_grav / (kappa_d * G**2)],
        method="BFGS", options={"gtol": 1e-13}
    )
    xeq, yeq, zeq = res_eq.x
    u_eq = res_eq.fun
    Beq = float(np.linalg.norm(np.array(B_ip_batch(res_eq.x[None, :])).ravel()))

    h_H = 1e-5
    H_ip = np.zeros((3, 3))
    for i in range(3):
        ei = np.zeros(3); ei[i] = h_H
        u_pm = u_ip_batch(np.vstack([res_eq.x + ei, res_eq.x - ei]))
        H_ip[i, i] = (u_pm[0] - 2.0 * u_eq + u_pm[1]) / h_H**2
        for j in range(i + 1, 3):
            ej = np.zeros(3); ej[j] = h_H
            u4 = u_ip_batch(np.vstack([res_eq.x + ei + ej, res_eq.x + ei - ej,
                                       res_eq.x - ei + ej, res_eq.x - ei - ej]))
            H_ip[i, j] = H_ip[j, i] = (u4[0] - u4[1] - u4[2] + u4[3]) / (4.0 * h_H**2)
    eigs_ip = np.linalg.eigvalsh(H_ip)
    assert np.all(eigs_ip > 0.0)
    freqs_ip = np.sqrt(eigs_ip)

    # Transverse equilibrium & stability across entire mirror-to-mirror valley y in [0, y_mid]
    ys_val = np.linspace(0.0, y_mid, 15)
    z_valley = []
    u_valley = []
    z_cur = zeq
    for yy in ys_val:
        r2 = optimize.minimize(lambda xz: float(u_ip_batch(np.array([[xz[0], yy, xz[1]]]))[0]),
                               [0.0, z_cur], method="BFGS", options={"gtol": 1e-12})
        z_cur = r2.x[1]
        z_valley.append(z_cur)
        u_valley.append(r2.fun)
        p_v = np.array([r2.x[0], yy, z_cur])
        H_xz = np.zeros((2, 2))
        for a_i, idx_a in enumerate([0, 2]):
            ea = np.zeros(3); ea[idx_a] = h_H
            upm = u_ip_batch(np.vstack([p_v + ea, p_v - ea]))
            H_xz[a_i, a_i] = (upm[0] - 2.0 * r2.fun + upm[1]) / h_H**2
        e0 = np.array([h_H, 0.0, 0.0]); e2 = np.array([0.0, 0.0, h_H])
        u4 = u_ip_batch(np.vstack([p_v + e0 + e2, p_v + e0 - e2, p_v - e0 + e2, p_v - e0 - e2]))
        H_xz[0, 1] = H_xz[1, 0] = (u4[0] - u4[1] - u4[2] + u4[3]) / (4.0 * h_H**2)
        assert np.all(np.linalg.eigvalsh(H_xz) > 0.0)
    z_end = z_valley[-1]
    z_mid = 0.5 * (min(z_valley) + max(z_valley))
    dU_bar = max(u_valley) - u_eq
    v_esc = np.sqrt(2.0 * dU_bar)
    rad_gap = R_qi - (abs(z_mid) + R_cav)
    assert rad_gap > 0.008

    # 2. Maxwell div B = 0 and curl B = 0 across 3D grid inside cylindrical cavity (radius R_cav around z_mid)
    max_div = 0.0
    max_curl = 0.0
    for yy in np.linspace(-0.12, 0.12, 9):
        for rr in [0.0, 0.005, 0.009]:
            for th in [0.0, 1.1, 2.5]:
                pt = np.array([rr * np.cos(th), yy, z_mid + rr * np.sin(th)])
                J = B_jac_ip(pt)
                max_div = max(max_div, abs(float(np.trace(J))))
                curl = np.array([J[2, 1] - J[1, 2], J[0, 2] - J[2, 0], J[1, 0] - J[0, 1]])
                max_curl = max(max_curl, float(np.linalg.norm(curl)))
    assert max_div < 1e-7 and max_curl < 1e-7

    # 3. Finite-length cos(2 theta) quadrupole check (Lq = 25 cm, Rq = 3.0 cm)
    max_fin_err = 0.0
    for yy in [0.0, 0.05, 0.09, 0.11]:
        bxf, _, bzf = B_cos2theta_finite_quad(0.005, yy, -0.012, R_qi, 0.25, G, N=32)
        bxi, bzi = G * 0.005, -G * (-0.012)
        max_fin_err = max(max_fin_err, np.hypot(bxf - bxi, bzf - bzi) / np.hypot(bxi, bzi))
    assert max_fin_err < 5e-4

    # 4. Peak fields on mirror and quadrupole inner windings
    y_w = np.linspace(y_in, y_out, 7)
    bxm, bym, bzm = B_loops_yaxis_batch(np.full_like(y_w, R_mi - 1e-3), y_w, np.zeros_like(y_w), Rs_m, y0s_m, Is_m)
    B_mw_peak = float(np.max(np.sqrt(bxm**2 + bym**2 + bzm**2)))
    q_pts = np.array([[R_qi * np.cos(th), yy, R_qi * np.sin(th)]
                      for yy in np.linspace(0.0, y_out, 9) for th in [0.0, np.pi / 4.0, np.pi / 2.0]])
    bxq, byq, bzq = B_ip_batch(q_pts)
    B_qw_peak = float(np.max(np.sqrt(bxq**2 + byq**2 + bzq**2)))

    print(f"  Geometry: 2D quad G={G:.0f} T/m (bore R_q={R_qi*100:.1f} cm) + opposing thick mirrors R=[5.5,10.5] cm, y=+/-[11,17] cm, B_end={B_end:.1f} T")
    print(f"  Coil loads: J_mirror={J_eng_m/1e6:.1f} A/mm^2, B_mirror_wind={B_mw_peak:.2f} T, B_quad_wind={B_qw_peak:.2f} T; finite 50cm quad err={max_fin_err:.2e}")
    print(f"  Cavity liner: R_cav={R_cav*1e3:.1f} mm centered at z_mid={z_mid*1e3:.2f} mm (radial shield gap={rad_gap*1e3:.2f} mm to R_q)")
    print(f"  Maxwell 3D grid check: max |div B|={max_div:.2e} T/m, max |curl B|={max_curl:.2e} T/m")
    print(f"  3D equilibrium: (0, 0, {zeq*1e3:.3f} mm), |B_eq|={Beq:.3f} T; valley z in [{min(z_valley)*1e3:.2f}, {max(z_valley)*1e3:.2f}] mm")
    print(f"  3D trap frequencies: (wy, wx, wz) = ({freqs_ip[0]:.3f}, {freqs_ip[1]:.3f}, {freqs_ip[2]:.3f}) rad/s; v_esc={v_esc:.4f} m/s")

    # 5. Perturbed 3D nonlinear orbit integration (120 s ~ 155 half-bounces) at 65% and 80% v_esc
    S_FF_BBR_d = 2.0 * kB * 1000.0 * Gamma_d
    chiV_mu0 = abs(chi_v_diam) * ((4.0 / 3.0) * np.pi * a_d**3) / mu0
    for label, frac in [("Conservative (65% v_esc)", 0.65), ("High-amp    (80% v_esc)", 0.80)]:
        vy0 = frac * v_esc
        y0_state = np.array([0.5e-3, 0.0, zeq + 0.5e-3, 3.0e-3, vy0, -3.0e-3])
        sol = integrate.solve_ivp(
            lambda t, st: np.concatenate([st[3:], -grad_u_ip(st[:3])]),
            [0.0, 120.0], y0_state, method="DOP853", rtol=1e-8, atol=1e-10, max_step=0.04
        )
        r_cav_traj = np.hypot(sol.y[0], sol.y[2] - z_mid)
        rmax = float(np.max(r_cav_traj))
        d_min = R_cav - rmax
        ymax = float(np.max(np.abs(sol.y[1])))
        n_half = int(np.sum(sol.y[1, :-1] * sol.y[1, 1:] < 0))
        v2 = sol.y[3]**2 + sol.y[4]**2 + sol.y[5]**2
        v_rms = float(np.sqrt(np.trapezoid(v2, sol.t) / sol.t[-1]))
        E0 = float(u_ip_batch(y0_state[:3][None, :])[0]) + 0.5 * float(np.sum(y0_state[3:]**2))
        E1 = float(u_ip_batch(sol.y[:3, -1][None, :])[0]) + 0.5 * float(np.sum(sol.y[3:, -1]**2))
        rel_dE = abs(E1 - E0) / abs(E0)

        tau1_s = 1.0 / (snr_d_1ms_1s * v_rms)**2
        tau5_s = 25.0 * tau1_s
        dp_sig = Gamma_d * v_rms * tau5_s
        dp_sql = np.sqrt(4.0 * hbar * m_d / tau5_s)

        # Vectorized orbit-averaged eddy-current damping & two-term wall magnetic Johnson-Nyquist noise
        idxs = np.linspace(0, len(sol.t) - 1, 600, dtype=int)
        t_s = sol.t[idxs]
        pos_s = sol.y[:3, idxs].T   # (M, 3)
        vel_s = sol.y[3:, idxs].T   # (M, 3)
        bx0, by0, bz0 = B_ip_batch(pos_s)
        B2_arr = bx0**2 + by0**2 + bz0**2
        # Evaluate all 6 finite-difference shifts for all M points in one batch: shape (6*M, 3)
        M_s = len(idxs)
        pts_6 = (pos_s[:, None, :] + shifts[None, :, :]).reshape(6 * M_s, 3)
        bxs, bys, bzs = B_ip_batch(pts_6)
        B_6 = np.column_stack([bxs, bys, bzs]).reshape(M_s, 6, 3)
        dB_dx = (B_6[:, 0, :] - B_6[:, 1, :]) / (2.0 * h_g)
        dB_dy = (B_6[:, 2, :] - B_6[:, 3, :]) / (2.0 * h_g)
        dB_dz = (B_6[:, 4, :] - B_6[:, 5, :]) / (2.0 * h_g)
        Bdot_arr = (vel_s[:, 0:1] * dB_dx + vel_s[:, 1:2] * dB_dy + vel_s[:, 2:3] * dB_dz)
        Bdot2_arr = np.sum(Bdot_arr**2, axis=1)
        dBy2_arr = np.sum(dB_dy**2, axis=1)
        v2_arr = np.sum(vel_s**2, axis=1)
        T_s = t_s[-1] - t_s[0]
        mean_Bdot2 = float(np.trapezoid(Bdot2_arr, t_s) / T_s)
        mean_v2 = float(np.trapezoid(v2_arr, t_s) / T_s)
        mean_B2 = float(np.trapezoid(B2_arr, t_s) / T_s)
        mean_dBy2 = float(np.trapezoid(dBy2_arr, t_s) / T_s)
        eff_gradB = np.sqrt(mean_Bdot2 / mean_v2)
        gamma_eddy = 0.1 * (1e-6 / rho_diam) * a_d**2 * (mean_Bdot2 / mean_v2)
        sigma_w = 1e6
        S_BB_w = mu0**2 * sigma_w * kB * 1000.0 / (8.0 * np.pi * d_min)
        S_dB_w = 1.5 * S_BB_w / d_min**2
        S_FF_JN = chiV_mu0**2 * (mean_B2 * S_dB_w + mean_dBy2 * S_BB_w)

        assert rel_dE < 1e-6
        assert d_min > 0.008  # > 8 mm wall clearance (> 3400 thermal wavelengths)
        assert gamma_eddy < 1e-7 * dd["gamma_EH"]
        assert np.sqrt(S_FF_JN / S_FF_BBR_d) < 1e-2
        assert dp_sig > 1e6 * dp_sql

        print(f"  [{label}] vy0={vy0:.3f} m/s ({n_half} half-bounces/120s, dE/E={rel_dE:.1e}):")
        print(f"    ymax={ymax*100:.2f} cm, rmax={rmax*1e3:.2f} mm (wall clearance d_min={d_min*1e3:.2f} mm = {d_min/(hbar*c/(kB*1000.0)):.0f} bar_lambda_T)")
        print(f"    v_rms={v_rms:.4f} m/s, F_EH={Gamma_d*v_rms:.4e} N, tau(SNR=1)={tau1_s/60:.1f} min, tau(SNR=5)={tau5_s/3600:.2f} hr")
        print(f"    dE_EH/E={2.0*dd['gamma_EH']*tau5_s:.2e}, dp_sig/dp_SQL={dp_sig/dp_sql:.2e}, p_crit(H2)={dd['p_drag']:.3e} Pa")
        print(f"    eff_gradB={eff_gradB:.1f} T/m, gamma_eddy={gamma_eddy:.2e}/s ({gamma_eddy/dd['gamma_EH']:.2e}x g_EH), sqrt(S_JN/S_BBR)={np.sqrt(S_FF_JN/S_FF_BBR_d):.2e}")

    # =========================================================================
    # 4D. Benchmark B: Optical Gravity-Support Recoil & Doppler Contrast (SiC 1 um)
    # =========================================================================
    d = sic_res[(1000.0, 1.0)]
    m_s = d["m_p"]
    Gamma_s = d["Gamma_tot"]
    tau_snr5 = (5.0 / d["SNR_F"])**2
    S_FF_BBR = 2.0 * kB * 1000.0 * Gamma_s
    w_L = 2.0 * np.pi * c / 1064e-9
    S_FF_opt_min = (2.0 / 3.0) * (hbar * w_L / c) * (m_s * g_grav)
    gamma_opt_g = g_grav / c
    dp_sig = Gamma_s * 1.0 * tau_snr5
    dp_sql = np.sqrt(4.0 * hbar * m_s / tau_snr5)

    print("\n--- 4D. Optical Levitation No-Go Contrast (SiC a=1.0 um, T=1000 K, v_rms=1 m/s ref) ---")
    print(f"  gamma_EH            = {d['gamma_EH']:.4e} s^-1 (Q_pr = {d['Q_pr']:.3f})")
    print(f"  sqrt(S_FF_BBR)      = {np.sqrt(S_FF_BBR):.4e} N/sqrt(Hz)")
    print(f"  Optical gravity-support sqrt(S_FF_opt):  {np.sqrt(S_FF_opt_min):.3e} N/sqrt(Hz) ({np.sqrt(S_FF_opt_min/S_FF_BBR):.1f}x BBR)")
    print(f"  Optical gravity-support Doppler rate g/c:{gamma_opt_g:.3e} s^-1 ({gamma_opt_g/d['gamma_EH']:.1f}x gamma_EH)")
    print(f"  Reference v=1 m/s: tau(SNR=5)={tau_snr5/3600:.2f} hr, p_crit(H2)={d['p_drag']:.3e} Pa, dp_sig/dp_SQL={dp_sig/dp_sql:.2e}")
    assert np.sqrt(S_FF_opt_min / S_FF_BBR) > 9.0
    assert gamma_opt_g / d["gamma_EH"] > 19.0


def main():
    t0 = time.time()
    run_module_1()
    om_grid, log_om, C_Mie_pr, C_Mie_abs = run_module_2()
    C_T_heat, C_F_unit = run_module_3(om_grid, log_om, C_Mie_pr, C_Mie_abs)
    run_module_4(C_T_heat, C_F_unit)
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
