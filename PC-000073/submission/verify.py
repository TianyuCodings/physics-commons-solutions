#!/usr/bin/env python3
"""
Verification script for PC-000073 (Revision 2):
Neutrino-Drag Cutoff of Peak II, Surviving Drag Plateau (and Its Scale-Degeneracy
Obstruction), Buoyancy-Diffusion Ceiling, and Saddle-Node Closure of the
Proto-Neutron-Star Tayler Instability and Tayler-Spruit Dynamo.

Dependencies: Python 3 stdlib, numpy, scipy (no network access).
Reproduces every quantitative result in SOLUTION.md and verifies all analytical
identities, asymptotics, 6x6 matrix eigenvalues, drag-plateau scale-degeneracy
obstructions, Peak I saddle-node thresholds and full 6x6 balance roots (including
global spectral dominance checks), and SNR bounds with assertions.
"""
import sys
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar

# ==============================================================================
# Fundamental Physical Constants (CGS, CODATA / PDG / Tubbs & Schramm 1975)
# ==============================================================================
c = 2.99792458e10          # speed of light [cm/s]
kB = 1.380649e-16          # Boltzmann constant [erg/K]
hbar = 1.054571817e-27     # reduced Planck constant [erg*s]
MeV_to_erg = 1.602176634e-6
MeV_to_K = MeV_to_erg / kB
m_n = 1.674927498e-24      # neutron mass [g]
m_e_erg = 0.51099895 * MeV_to_erg
sigma_0 = 1.76e-44         # weak cross-section scale [cm^2]
g_A = 1.27                 # nucleon axial-vector coupling constant

# Exact Fermi-Dirac integrals F_n(0) = int_0^inf u^n / (e^u + 1) du
F1_0 = np.pi**2 / 12.0
F3_0 = 7.0 * np.pi**4 / 120.0
F5_0 = 31.0 * np.pi**6 / 252.0
F7_0 = (127.0 / 128.0) * 5040.0 * (np.pi**8 / 9450.0)

# Weak transport cross-section coefficients (Tubbs & Schramm 1975)
C_nc = (1.0 + 5.0 * g_A**2) / 24.0   # neutral-current transport on nucleons
C_cc = (1.0 + 3.0 * g_A**2) / 4.0    # charged-current absorption (nu_e n, nubar_e p)
a_nc = (1.0 - g_A**2) / (1.0 + 3.0 * g_A**2)  # NC scattering P_1 anisotropy
PREF_FD = 1.0 / (2.0 * np.pi**2 * (hbar * c)**3)


# ==============================================================================
# 1. Closed-Form Radiation-MHD Transfer Functions
# ==============================================================================
def phi_v(x):
    """Boltzmann transverse-shear momentum damping transfer function:
       Phi_v(x) = 1 + 3/(2 x^2) - (3/2)(1 + 1/x^2) arctan(x)/x
                = (3/4) int_{-1}^1 (1 - mu^2) [x^2 mu^2 / (1 + x^2 mu^2)] dmu.
    """
    x = np.asarray(x, dtype=float)
    scalar = (x.ndim == 0)
    x = np.atleast_1d(x)
    out = np.empty_like(x)
    s = x < 1e-3
    xs = x[s]
    out[s] = xs**2 / 5.0 - 3.0 * xs**4 / 35.0 + xs**6 / 21.0
    xl = x[~s]
    out[~s] = 1.0 + 1.5 / xl**2 - 1.5 * (1.0 + 1.0 / xl**2) * (np.arctan(xl) / xl)
    return float(out[0]) if scalar else out


def phi_th(x, albedo=0.0):
    """Albedo-generalized Spiegel (1957) radiative buoyancy relaxation function:
       Phi_th(x, w) = (1 - w)(1 - arctan(x)/x) / (1 - w arctan(x)/x).
    """
    x = np.asarray(x, dtype=float)
    scalar = (x.ndim == 0)
    x = np.atleast_1d(x)
    out = np.empty_like(x)
    s = x < 1e-3
    xs = x[s]
    f0 = xs**2 / 3.0 - xs**4 / 5.0 + xs**6 / 7.0
    out[s] = (1.0 - albedo) * f0 / ((1.0 - albedo) + albedo * f0)
    xl = x[~s]
    ax = np.arctan(xl) / xl
    out[~s] = (1.0 - albedo) * (1.0 - ax) / (1.0 - albedo * ax)
    return float(out[0]) if scalar else out


# ==============================================================================
# 2. Six-Species Non-Grey Boltzmann PNS Transport + Microscopic Transport
# ==============================================================================
def build_pns_transport(T_MeV, rho, Ye=0.1, eta=1e-4, eta_nu=0.0, block_cc=False):
    """Build six-species non-grey Fermi-Dirac neutrino damping rates gamma_v(k),
    gamma_T(k), gamma_Y(k) from the Lorentz-covariant linearized Boltzmann
    equation (weight -E df_0/dE = u df_u), plus microscopic shear viscosity
    (Cutler & Lindblom 1987) and magnetic diffusivity (Thompson & Duncan 1993)."""
    T_K = T_MeV * MeV_to_K
    T_erg = T_MeV * MeV_to_erg
    n_b = rho / m_n

    cc_eff = 0.0 if block_cc else C_cc
    C_tot = [(1.0 - Ye) * cc_eff + C_nc, Ye * cc_eff + C_nc, C_nc, C_nc, C_nc, C_nc]
    C_abs = [(1.0 - Ye) * cc_eff, Ye * cc_eff, 1e-3 * C_nc, 1e-3 * C_nc, 1e-3 * C_nc, 1e-3 * C_nc]
    albs = [1.0 - ca / ct for ca, ct in zip(C_abs, C_tot)]
    etas = [eta_nu, -eta_nu, 0.0, 0.0, 0.0, 0.0]

    # Baryon heat capacity interpolating smoothly from non-degenerate to degenerate nucleons
    E_F_MeV = 60.0 * (rho / 2.8e14)**(2.0 / 3.0)
    c_V = n_b * kB * 1.5 / np.sqrt(1.0 + (3.0 * E_F_MeV / (np.pi**2 * T_MeV))**2)

    # Microscopic shear viscosity (Cutler & Lindblom 1987, ApJ 314, 234)
    eta_n_dyn = 347.0 * (rho**2.25) * (T_K**(-2))
    eta_e_dyn = 6.0e18 * (rho / 1e15)**2 * (T_K / 1e9)**(-2)
    nu_nn = eta_n_dyn / rho
    nu_ee = eta_e_dyn / rho
    nu_mic = nu_nn + nu_ee

    # Log-spaced quadrature grid for u = E / (k_B T) in [1e-3, 50]
    u = np.geomspace(1e-3, 50.0, 400)
    du = np.gradient(u)
    lam0 = [1.0 / (n_b * ct * sigma_0 * (T_erg / m_e_erg)**2) for ct in C_tot]

    w_v_list, w_T_list = [], []
    Gamma_drag = nu_nu = chi_T = Gamma_T = chi_Y = Gamma_Y = 0.0
    for idx in range(6):
        e_arg = np.clip(u - etas[idx], -500.0, 500.0)
        ex = np.exp(e_arg)
        df_u = ex / (ex + 1.0)**2
        wv = (1.0 / 3.0) / (rho * c) * PREF_FD * T_erg**4 * (u**4 * df_u * du)
        wT = (c / c_V) * PREF_FD * (T_erg**4 / T_K) * (u**4 * df_u * du)
        w_v_list.append(wv)
        w_T_list.append(wT)
        lu = lam0[idx] / u**2
        Gamma_drag += np.sum(wv / lu)
        nu_nu += np.sum(wv * lu / 5.0)
        chi_T += np.sum(wT * lu / 3.0)
        Gamma_T += np.sum((wT / lu) * (1.0 - albs[idx]))
        if idx in (0, 1):
            chi_Y += 0.5 * np.sum(wT * lu / 3.0)
            Gamma_Y += 0.5 * np.sum((wT / lu) * (1.0 - albs[idx]))

    # Exact asymptotic approach wavenumber k_1 = C_1 / Gamma_drag where
    # gamma_v^rad(k) = Gamma_drag * (1 - k_1/k + O(k^-2)) as k -> inf
    k1_drag = None
    if eta_nu == 0.0:
        Gd_exact = sum(2.0 / (m_n * c) * ct * sigma_0 / m_e_erg**2 * PREF_FD * T_erg**6 * F5_0 for ct in C_tot)
        nu_exact = sum((2.0 / 15.0) / (rho * c) * PREF_FD * m_e_erg**2 / (n_b * ct * sigma_0) * T_erg**2 * F1_0 for ct in C_tot)
        chiT_exact = sum((c / 3.0) * PREF_FD * m_e_erg**2 / (n_b * ct * sigma_0) * (T_erg**2 / T_K) * 2.0 * F1_0 for ct in C_tot) / c_V
        GT_exact = sum((c / c_V) * PREF_FD * n_b * ca * sigma_0 / m_e_erg**2 * (T_erg**6 / T_K) * 6.0 * F5_0 for ca in C_abs)
        assert abs(Gamma_drag / Gd_exact - 1.0) < 2e-4
        assert abs(nu_nu / nu_exact - 1.0) < 2e-4
        assert abs(chi_T / chiT_exact - 1.0) < 2e-4
        assert abs(Gamma_T / GT_exact - 1.0) < 2e-4
        k1_drag = ((3.0 * np.pi / 4.0) * (sum(ct**2 for ct in C_tot) / sum(C_tot))
                   * (8.0 * F7_0 / (6.0 * F5_0)) * n_b * sigma_0 * (T_erg / m_e_erg)**2)

    def gv_rad(k):
        return sum(np.sum((w_v_list[i] / (lam0[i] / u**2)) * phi_v(k * lam0[i] / u**2)) for i in range(6))

    def gv(k):
        return gv_rad(k) + nu_mic * k**2

    def gT(k):
        return sum(np.sum((w_T_list[i] / (lam0[i] / u**2)) * phi_th(k * lam0[i] / u**2, albs[i])) for i in range(6))

    def gY(k):
        return 0.5 * sum(np.sum((w_T_list[i] / (lam0[i] / u**2)) * phi_th(k * lam0[i] / u**2, albs[i])) for i in (0, 1))

    return {
        'Gamma_drag': Gamma_drag, 'nu_nu': nu_nu, 'chi_T': chi_T, 'Gamma_T': Gamma_T,
        'chi_Y': chi_Y, 'Gamma_Y': Gamma_Y, 'nu_nn': nu_nn, 'nu_ee': nu_ee, 'nu_mic': nu_mic,
        'eta': eta, 'Pm_nu': nu_nu / eta, 'Pm_mic': nu_mic / eta, 'Pr_nu': nu_nu / chi_T,
        'k1_drag': k1_drag, 'gv_rad': gv_rad, 'gv': gv, 'gT': gT, 'gY': gY,
    }


# ==============================================================================
# 3. 6x6 Linearized Boussinesq Radiation-MHD Eigenvalue Solver
# ==============================================================================
def ti_matrix_eigs(kz, kp, wA, Om, NT, NY, gv, gT, gY, geta, p=1.0, m=1):
    """6x6 state-space matrix eigenvalues for polar m=1 Tayler modes
    with dual thermal (NT, gT) and lepton (NY, gY) stratification."""
    rk = (kz**2 + kp**2) / kz**2
    rp = kp / kz
    M = np.zeros((6, 6), dtype=complex)
    M[0, 0] = -gv
    M[0, 1] = 2.0 * Om
    M[0, 2] = 1j * m * wA
    M[0, 3] = -2.0 * wA
    M[1, 0] = -2.0 * Om / rk
    M[1, 1] = -gv
    M[1, 2] = (1.0 + p) * wA / rk
    M[1, 3] = 1j * m * wA
    M[1, 4] = -(rp * NT) / rk
    M[1, 5] = -(rp * NY) / rk
    M[2, 0] = 1j * m * wA
    M[2, 2] = -geta
    M[3, 0] = (1.0 - p) * wA
    M[3, 1] = 1j * m * wA
    M[3, 3] = -geta
    M[4, 1] = rp * NT
    M[4, 4] = -gT
    M[5, 1] = rp * NY
    M[5, 5] = -gY
    return np.linalg.eigvals(M)


def max_growth_6x6(kz, kp, wA, Om, NT, NY, tr, p=1.0, with_visc=True):
    k = np.hypot(kz, kp)
    gv = tr['gv'](k) if with_visc else 0.0
    eigs = ti_matrix_eigs(kz, kp, wA, Om, NT, NY, gv, tr['gT'](k), tr['gY'](k), tr['eta'] * k**2, p=p)
    return float(np.max(np.real(eigs)))


def mag_quadratic_root(kz, kp, wA, Om, NT, NY, gv, gT, gY, geta, p=1.0):
    """Closed-form magnetostrophic quadratic root (diffusive-buoyancy regime gT,gY >> |sigma|)."""
    gB = (NT**2 / gT + NY**2 / gY) * (kp / kz)**2
    A_c = gv * (gv + gB) + 4.0 * Om**2
    B_c = ((4.0 - 2.0 * p) * gv + (3.0 - 2.0 * p) * gB - 8.0j * Om) * wA**2
    C_c = -(2.0 * p + 1.0) * wA**4
    disc = np.sqrt(B_c**2 - 4.0 * A_c * C_c)
    s1 = (-B_c + disc) / (2.0 * A_c) - geta
    s2 = (-B_c - disc) / (2.0 * A_c) - geta
    return s1 if s1.real >= s2.real else s2


def viscous_optimum(p):
    """Optimal u = gamma_v/(2*Om) and dimensionless peak growth rate for p in (-1/2, 3/2)."""
    def neg_rew(lu):
        u = 10.0**lu
        disc = ((2.0 - p) * u - 2.0j)**2 + (2.0 * p + 1.0) * (u**2 + 1.0)
        w = (-(2.0 - p) * u + 2.0j + np.sqrt(disc)) / (u**2 + 1.0)
        return -np.real(w)
    res = minimize_scalar(neg_rew, bounds=(-3.0, 2.0), method='bounded', options={'xatol': 1e-12})
    return 10.0**res.x, -res.fun


def analytic_buoyancy_optimum(p):
    """Exact cubic solution t^3 + 4 t^2 - 16 t - 16*(3 - 2p) = 0 for Peak I."""
    c_p = 3.0 - 2.0 * p
    t_star = brentq(lambda t: t**3 + 4.0 * t**2 - 16.0 * t - 16.0 * c_p, 1e-12, 100.0, xtol=1e-14)
    s_star = np.sqrt(t_star)
    b_star = s_star * np.sqrt((t_star + c_p) / (t_star + 4.0))
    y_star = s_star - b_star
    return t_star, 4.0 * b_star / c_p, 2.0 * y_star


def dimless_peak1_max_S(A, K, p=1.0):
    """Max real part of dimensionless growth rate S from the optically-thick
    single-stratification Peak I cubic:
      4 S^3 + (4 K^2 - 8i A^2) S^2 + (-8i A^2 K^2 - (2p+1) A^4 + (3-2p) A^2 / K^2) S - (2p+1) A^4 K^2 = 0.
    """
    coeffs = [
        4.0,
        4.0 * K**2 - 8.0j * A**2,
        -8.0j * A**2 * K**2 - (2.0 * p + 1.0) * A**4 + (3.0 - 2.0 * p) * A**2 / K**2,
        -(2.0 * p + 1.0) * A**4 * K**2,
    ]
    return float(np.max(np.real(np.roots(coeffs))))


def solve_peak1_6x6_closure(rho, r, T_MeV, NT, NY, q, P_ms, tr=None, k_half=None):
    """Full 6x6 Peak I balance solver: evaluates max_B [gamma_pk(B) / W(k_pk(B))]
    and locates the stable (low-B) saddle-node root where
    gamma_6x6(B_phi, k_z,pk) = q*Omega/(k_z,pk * r) holds to <1e-4."""
    if tr is None:
        tr = build_pns_transport(T_MeV, rho)
    if k_half is None:
        k_half = 10.0**brentq(lambda lk: tr['gv_rad'](10.0**lk) - 0.5 * tr['Gamma_drag'], -8.0, 4.0)
    Om = 2.0 * np.pi / (P_ms * 1e-3)
    kp = 1.0 / r
    _, b_star_1, g_b_rel_1 = analytic_buoyancy_optimum(1.0)
    inv_chi = NT**2 / tr['chi_T'] + NY**2 / tr['chi_Y']
    kz_I = (inv_chi * kp**2 / (b_star_1 * Om))**0.25
    g_ceil_thick = 0.25 * np.sqrt((NT**2 * tr['chi_T'] + NY**2 * tr['chi_Y']) / Om) * kp
    W_I = q * Om / (kz_I * r)
    D_asym = g_ceil_thick / W_I
    B_ad = r * np.sqrt(4.0 * np.pi * rho) * np.sqrt(g_ceil_thick * Om / (g_b_rel_1 / 4.0))

    def peak1_at_B(B):
        wA = B / (r * np.sqrt(4.0 * np.pi * rho))
        kz_res = np.sqrt(1.0 / 3.0) * np.hypot(NT, NY) * kp / max(wA, 1e-30)
        lk_lo = max(np.log10(kp), np.log10(min(kz_I, kz_res)) - 1.0)
        lk_hi = min(np.log10(k_half * 0.25), np.log10(max(kz_I, kz_res)) + 0.8)
        if lk_hi <= lk_lo + 0.15:
            lk_hi = lk_lo + 0.8
        lks = np.linspace(lk_lo, lk_hi, 36)
        gs = np.array([max_growth_6x6(10.0**lk, kp, wA, Om, NT, NY, tr, p=1.0, with_visc=True) for lk in lks])
        jp = int(np.argmax(gs))
        res = minimize_scalar(
            lambda lk: -max_growth_6x6(10.0**lk, kp, wA, Om, NT, NY, tr, p=1.0, with_visc=True),
            bounds=(lks[max(0, jp - 2)], lks[min(len(lks) - 1, jp + 2)]),
            method='bounded', options={'xatol': 1e-6},
        )
        kz_pk = 10.0**res.x
        g_pk = -res.fun
        W_pk = q * Om / (kz_pk * r)
        return kz_pk, g_pk, W_pk, g_pk / W_pk

    B_hi = min(4.0 * B_ad, 0.85 * Om * r * np.sqrt(4.0 * np.pi * rho))
    B_lo = min(0.04 * B_ad, 0.03 * B_hi)
    lBs = np.linspace(np.log10(B_lo), np.log10(B_hi), 22)
    vals = [(10.0**lb, *peak1_at_B(10.0**lb)) for lb in lBs]
    imax = int(np.argmax([v[4] for v in vals]))
    res_max = minimize_scalar(
        lambda lb: -peak1_at_B(10.0**lb)[3],
        bounds=(lBs[max(0, imax - 2)], lBs[min(len(lBs) - 1, imax + 2)]),
        method='bounded', options={'xatol': 1e-4},
    )
    B_best = 10.0**res_max.x
    best_tuple = (B_best, *peak1_at_B(B_best))

    roots = []
    if best_tuple[4] >= 1.0:
        lb_low = np.log10(B_lo)
        while peak1_at_B(10.0**lb_low)[3] >= 1.0:
            lb_low -= 0.5
        lb_s = brentq(lambda lb: peak1_at_B(10.0**lb)[3] - 1.0, lb_low, res_max.x, xtol=1e-6)
        B_s = 10.0**lb_s
        kz_s, g_s, W_s, rat_s = peak1_at_B(B_s)
        assert abs(rat_s - 1.0) < 1e-4
        wA_s = B_s / (r * np.sqrt(4.0 * np.pi * rho))
        roots.append({
            'branch': 'stable', 'B_phi': B_s, 'B_r': B_s / (kz_s * r),
            'ratio': 1.0 / (kz_s * r), 'kz': kz_s, 'l_r_km': 1.0 / (kz_s * 1e5),
            'gamma': g_s, 'W': W_s, 'wA_Om': wA_s / Om, 'tau_s': 1.0 / g_s,
        })
    return {
        'kz_I': kz_I, 'g_ceil_thick': g_ceil_thick, 'W_I': W_I,
        'D_asym': D_asym, 'B_ad': B_ad, 'best': best_tuple, 'roots': roots,
    }


def solve_6x6_closure_at_k(kz, kp, rho, r, Om, NT, NY, q, tr):
    """Solve gamma_6x6(B_phi, kz) = q*Omega/(kz * r) for B_phi at fixed kz."""
    W = q * Om / (kz * r)
    gv_k = tr['gv'](np.hypot(kz, kp))
    wA_an = np.sqrt(((gv_k**2 + 4.0 * Om**2) / max(gv_k, 1e-30)) * (W + tr['eta'] * (kz**2 + kp**2)))
    B_an = r * np.sqrt(4.0 * np.pi * rho) * wA_an

    def diff(lb):
        wA = (10.0**lb) / (r * np.sqrt(4.0 * np.pi * rho))
        return max_growth_6x6(kz, kp, wA, Om, NT, NY, tr, p=1.0, with_visc=True) - W

    lb0 = np.log10(B_an)
    f_lo, f_hi = diff(lb0 - 1.0), diff(lb0 + 0.5)
    if f_lo * f_hi <= 0.0:
        lB = brentq(diff, lb0 - 1.0, lb0 + 0.5, xtol=1e-7)
    else:
        lbs = np.linspace(11.5, 17.5, 80)
        fs = [diff(x) for x in lbs]
        idx = next(i for i in range(len(fs) - 1) if fs[i] * fs[i + 1] <= 0.0)
        lB = brentq(diff, lbs[idx], lbs[idx + 1], xtol=1e-7)
    B = 10.0**lB
    wA = B / (r * np.sqrt(4.0 * np.pi * rho))
    g6 = max_growth_6x6(kz, kp, wA, Om, NT, NY, tr, p=1.0, with_visc=True)
    assert abs(g6 / W - 1.0) < 1e-4
    return B, B / (kz * r), wA, W


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.time()
    print("========================================================================")
    print("PC-000073 VERIFICATION SUITE (REV. 2): RADIATION-MHD PNS TAYLER THEORY")
    print("========================================================================")

    # --- CHECK 1: Transfer Function Identities & Limits ---
    print("\n[CHECK 1] Radiation Transfer Function Identities & Asymptotics")
    for x in [1e-4, 0.1, 1.0, 3.0, 10.0, 50.0]:
        iv, _ = quad(lambda mu: 0.75 * (1.0 - mu**2) * (x**2 * mu**2) / (1.0 + x**2 * mu**2),
                     -1.0, 1.0, epsabs=1e-13, epsrel=1e-12)
        it, _ = quad(lambda mu: 0.5 * (x**2 * mu**2) / (1.0 + x**2 * mu**2),
                     -1.0, 1.0, epsabs=1e-13, epsrel=1e-12)
        assert abs(phi_v(x) - iv) < 1e-12
        assert abs(phi_th(x, 0.0) - it) < 1e-12
        assert 0.0 < phi_v(x) < 1.0 and 0.0 < phi_th(x, 0.0) < 1.0
    assert abs(phi_v(1e-5) / (1e-10 / 5.0) - 1.0) < 1e-9
    assert abs(phi_th(1e-5, 0.8) / (1e-10 / 3.0) - 1.0) < 1e-9
    assert abs(phi_th(1e6, 0.8) - 0.2) < 1e-5
    x_hi = 1e4
    assert abs((1.0 - phi_v(x_hi)) / (0.75 * np.pi / x_hi) - 1.0) < 2e-3
    x_01_v = brentq(lambda x: phi_v(x) - 0.1, 0.05, 5.0, xtol=1e-12)
    x_half_v = brentq(lambda x: phi_v(x) - 0.5, 0.1, 10.0, xtol=1e-12)
    x_09_v = brentq(lambda x: phi_v(x) - 0.9, 1.0, 100.0, xtol=1e-12)
    x_half_t = brentq(lambda x: phi_th(x, 0.0) - 0.5, 0.1, 10.0, xtol=1e-12)
    print("  Integral identities verified to <1e-12; low-k and high-k (1 - 3*pi/(4x)) limits verified.")
    print(f"  Weak coefficients (g_A={g_A:.2f}): C_nc={C_nc:.4f}, C_cc={C_cc:.4f}, a_nc={a_nc:.4f} (|a_nc|/3={abs(a_nc)/3:.3f})")
    print(f"  Half-maximum optical depths: x_1/2(Phi_v) = {x_half_v:.6f}, x_1/2(Phi_th, w=0) = {x_half_t:.6f}")
    print(f"  Grey Phi_v 10%-90% transition width: x_0.1={x_01_v:.6f}, x_0.9={x_09_v:.6f}, ratio x_0.9/x_0.1 = {x_09_v/x_01_v:.2f}x")

    # --- CHECK 2: Non-Grey Boltzmann PNS Viscosity, Drag & T_crit Bracket ---
    print("\n[CHECK 2] Non-Grey PNS Neutrino Viscosity, Drag Rate & T_crit(P, p=1)")
    Om5 = 2.0 * np.pi / 5e-3
    Om20 = 2.0 * np.pi / 20e-3
    tr_full_13 = build_pns_transport(10.0, 1e13, eta_nu=0.0, block_cc=False)
    tr_full = build_pns_transport(10.0, 1e14, eta_nu=0.0, block_cc=False)
    tr_nc = build_pns_transport(10.0, 1e14, eta_nu=0.0, block_cc=True)
    tr_deg2 = build_pns_transport(10.0, 1e14, eta_nu=2.0, block_cc=False)
    tr_deg3 = build_pns_transport(10.0, 1e14, eta_nu=3.0, block_cc=False)
    assert abs(tr_full['Gamma_drag'] / tr_full_13['Gamma_drag'] - 1.0) < 1e-12
    nu_gmj = 1.2e10
    nu_rel_diff = (tr_full_13['nu_nu'] - nu_gmj) / nu_gmj
    assert abs(nu_rel_diff) < 0.05
    k_big = 1e4 * tr_full['k1_drag']
    k1_num = k_big * (tr_full['Gamma_drag'] - tr_full['gv_rad'](k_big)) / tr_full['Gamma_drag']
    assert abs(k1_num / tr_full['k1_drag'] - 1.0) < 5e-4
    # Non-grey 10%-90% transition ratio k_0.9 / k_0.1 (rho,T-independent at fixed Ye, eta_nu=0)
    k01_ref = 10.0**brentq(lambda lk: tr_full['gv_rad'](10.0**lk) - 0.1 * tr_full['Gamma_drag'], -8.0, 4.0)
    k09_ref = 10.0**brentq(lambda lk: tr_full['gv_rad'](10.0**lk) - 0.9 * tr_full['Gamma_drag'], -8.0, 4.0)
    k01_13 = 10.0**brentq(lambda lk: tr_full_13['gv_rad'](10.0**lk) - 0.1 * tr_full_13['Gamma_drag'], -8.0, 4.0)
    k09_13 = 10.0**brentq(lambda lk: tr_full_13['gv_rad'](10.0**lk) - 0.9 * tr_full_13['Gamma_drag'], -8.0, 4.0)
    k01_nc = 10.0**brentq(lambda lk: tr_nc['gv_rad'](10.0**lk) - 0.1 * tr_nc['Gamma_drag'], -8.0, 4.0)
    k09_nc = 10.0**brentq(lambda lk: tr_nc['gv_rad'](10.0**lk) - 0.9 * tr_nc['Gamma_drag'], -8.0, 4.0)
    ratio_k09_k01 = k09_ref / k01_ref
    ratio_k09_k01_nc = k09_nc / k01_nc
    br_sens_an = np.sqrt(0.9 / 0.1) * (ratio_k09_k01**1.5)
    assert abs(ratio_k09_k01 / (k09_13 / k01_13) - 1.0) < 1e-9
    print("  Optically-thick shear viscosity at T=10 MeV, rho=1e13 g/cm^3:")
    print(f"    Non-grey Boltzmann nu_nu = {tr_full_13['nu_nu']:.3e} cm^2/s vs GMJ15 {nu_gmj:.3e} cm^2/s ({100*nu_rel_diff:+.1f}%)")
    print(f"    High-k drag-approach scale k_1 verified to {abs(k1_num/tr_full['k1_drag']-1):.2e} (8 F_7 / (6 F_5) = {8*F7_0/(6*F5_0):.4f})")
    print(f"    Non-grey 10%-90% drag-onset ratio (eta_nu=0, rho,T-independent): k_0.9/k_0.1 = {ratio_k09_k01:.2f}x (Ye=0.1 CC+NC; pure-NC={ratio_k09_k01_nc:.2f}x; small-u B_r limit={br_sens_an:.0f}x)")

    rows_tc = [
        ("Unblocked CC+NC (eta_nu=0)", tr_full['Gamma_drag']),
        ("Pure NC (complete CC block)", tr_nc['Gamma_drag']),
        ("Guilet, Muller & Janka (2015)", 6.0e3),
        ("Degenerate nu_e (eta_nu=2)", tr_deg2['Gamma_drag']),
        ("Degenerate nu_e (eta_nu=3)", tr_deg3['Gamma_drag']),
    ]
    for label, Gd10 in rows_tc:
        tc5 = 10.0 * (2.0 * Om5 / Gd10)**(1.0 / 6.0)
        tc20 = 10.0 * (2.0 * Om20 / Gd10)**(1.0 / 6.0)
        print(f"  {label:<30} | Gamma_drag(10MeV)={Gd10:9.3e} s^-1 | T_crit(5ms)={tc5:.3f} MeV | T_crit(20ms)={tc20:.3f} MeV")
    assert 5.3 < 10.0 * (2.0 * Om5 / tr_deg3['Gamma_drag'])**(1.0 / 6.0) < 8.7

    # --- CHECK 3: General-p Optima & 6x6 Matrix vs Magnetostrophic Quadratic ---
    print("\n[CHECK 3] General-p Optima (Peak II & Peak I) & 6x6 Matrix Agreement")
    print(f"  {'p':>5} | {'u_opt=gv/2Om':>12} {'g_visc/gref':>12} | {'t_star':>10} {'gB_opt/Om':>10} {'g_buoy/gref':>12} {'(u_opt)^(1/6)':>13}")
    u_min, u_max = 10.0, 0.0
    for p in [0.0, 0.5, 0.75, 1.0, 1.25, 1.4]:
        u_opt, rew = viscous_optimum(p)
        t_s, gB_Om, g_b_rel = analytic_buoyancy_optimum(p)
        u_min = min(u_min, u_opt)
        u_max = max(u_max, u_opt)
        print(f"  {p:5.2f} | {u_opt:12.6f} {2.0*rew:12.6f} | {t_s:10.6f} {gB_Om:10.6f} {g_b_rel:12.6f} {u_opt**(1/6):13.6f}")
        if p == 1.0:
            assert abs(u_opt - 1.0) < 1e-9
            assert abs(2.0 * rew - 1.0) < 1e-9
            assert abs(gB_Om - 5.269783) < 1e-5
            assert abs(g_b_rel - 0.845496) < 1e-5
            c_ad_1 = 1.0 / np.sqrt(g_b_rel)
            assert abs(c_ad_1 - 1.087537) < 1e-5
    max_tc_shift_pct = 100.0 * (1.0 - (u_min / u_max)**(1.0 / 6.0))
    print(f"  Max T_crit shift over p in [0, 1.4]: {max_tc_shift_pct:.3f}% (< 2.20%); adiabatic prefactor 1/sqrt(g_buoy/gref)|_(p=1) = {c_ad_1:.6f}")
    assert max_tc_shift_pct < 2.20

    r0 = 1e6; kp0 = 1.0 / r0; rho0 = 1e14
    wA_14 = 1e14 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    for T_chk in [10.0, 5.0]:
        tr = build_pns_transport(T_chk, rho0)
        max_rel = 0.0
        for lk in np.linspace(-5.0, 0.0, 26):
            kz = 10.0**lk; k = np.hypot(kz, kp0)
            gv, gT, gY, ge = tr['gv'](k), tr['gT'](k), tr['gY'](k), tr['eta'] * k**2
            eigs = ti_matrix_eigs(kz, kp0, wA_14, Om5, 1e3, 1e3, gv, gT, gY, ge, p=1.0)
            s_mat = eigs[np.argmax(np.real(eigs))]
            s_q = mag_quadratic_root(kz, kp0, wA_14, Om5, 1e3, 1e3, gv, gT, gY, ge, p=1.0)
            max_rel = max(max_rel, abs(s_mat - s_q) / abs(s_mat))
        print(f"  6x6 matrix vs magnetostrophic quadratic (T={T_chk:4.1f} MeV, B=1e14 G): max rel err = {max_rel:.3e}")
        assert max_rel < 3e-3

    # --- CHECK 4: Asymptotic High-B Buoyancy Ceiling, nu_x Decoupling & Universal Saddle-Node ---
    print("\n[CHECK 4] High-B Buoyancy Ceiling, nu_x Decoupling & Universal Peak I Saddle-Node D_crit(p)")
    Om_t = 1000.0; kp_t = 1e-6; NT_t = 1e4; NY_t = 1e4; cT_t = 1e5; cY_t = 1e4
    for p_chk, wA_t in [(1.0, 100.0), (1.0, 300.0), (0.5, 300.0), (1.25, 300.0)]:
        g_ceil_ex = 0.25 * np.sqrt(3.0 - 2.0 * p_chk) * np.sqrt((NT_t**2 * cT_t + NY_t**2 * cY_t) / Om_t) * kp_t
        kz_res = np.sqrt((3.0 - 2.0 * p_chk) / (2.0 * p_chk + 1.0)) * np.hypot(NT_t, NY_t) * kp_t / wA_t
        res = minimize_scalar(
            lambda lk: -np.max(np.real(ti_matrix_eigs(10**lk, kp_t, wA_t, Om_t, NT_t, NY_t,
                                                      0.0, cT_t*(10**(2*lk)+kp_t**2), cY_t*(10**(2*lk)+kp_t**2), 0.0, p=p_chk))),
            bounds=(np.log10(kz_res) - 0.1, np.log10(kz_res) + 0.1), method='bounded'
        )
        rel_err = abs(-res.fun - g_ceil_ex) / g_ceil_ex
        print(f"  Asymptotic check (p={p_chk:4.2f}, wA={wA_t:5.1f}): kz_num/kz_res={10**res.x/kz_res:.5f}, "
              f"g_num={-res.fun:.6f} vs g_ceil={g_ceil_ex:.6f} (err={rel_err:.3e})")
        if p_chk == 1.0 and wA_t == 300.0:
            assert rel_err < 1e-3 and abs(10**res.x / kz_res - 1.0) < 1e-3
        elif wA_t == 300.0:
            assert rel_err < 3e-3 and abs(10**res.x / kz_res - 1.0) < 1e-3

    wA_16 = 1e16 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    for T_chk in [5.0, 2.0, 1.0, 0.5]:
        tr = build_pns_transport(T_chk, rho0)
        g_thick = 0.25 * np.sqrt((1e6 * tr['chi_T'] + 1e6 * tr['chi_Y']) / Om5) * kp0
        lks = np.linspace(np.log10(kp0), -3.5, 140)
        gs = [max_growth_6x6(10**lk, kp0, wA_16, Om5, 1e3, 1e3, tr, p=1.0, with_visc=True) for lk in lks]
        g_ex = max(gs)
        print(f"  PNS high-B ceiling (rho=1e14, B=1e16 G, T={T_chk:3.1f} MeV): "
              f"g_FD={g_ex:.3f} s^-1 vs g_thick={g_thick:.3f} s^-1 (ratio={g_ex/g_thick:.3f})")
        assert g_ex <= g_thick * 1.01

    for p_chk in [0.5, 1.0, 1.25]:
        _, gB_Om, g_b_rel = analytic_buoyancy_optimum(p_chk)
        K_I = gB_Om**(-0.25)
        S_ceil = 0.25 * np.sqrt(3.0 - 2.0 * p_chk)
        A_ad = np.sqrt(S_ceil / (g_b_rel / 4.0))

        def peak_K_for_A(A):
            res_k = minimize_scalar(
                lambda lK: -dimless_peak1_max_S(A, 10.0**lK, p_chk),
                bounds=(-1.0, 0.3), method='bounded', options={'xatol': 1e-10},
            )
            K_pk = 10.0**res_k.x
            S_pk = -res_k.fun
            return K_pk, S_pk, S_pk * (K_pk / K_I) / S_ceil

        res_pk = minimize_scalar(
            lambda lA: -peak_K_for_A(10.0**lA)[2],
            bounds=(-0.3, 0.5), method='bounded', options={'xatol': 1e-8},
        )
        A_pk = 10.0**res_pk.x
        K_pk, S_pk, val_pk = peak_K_for_A(A_pk)
        D_crit_pk = 1.0 / val_pk

        def max_any_K_for_A(A):
            res_k = minimize_scalar(
                lambda lK: -(dimless_peak1_max_S(A, 10.0**lK, p_chk) * (10.0**lK / K_I) / S_ceil),
                bounds=(-1.0, 0.5), method='bounded', options={'xatol': 1e-10},
            )
            return -res_k.fun

        res_all = minimize_scalar(
            lambda lA: -max_any_K_for_A(10.0**lA),
            bounds=(-0.3, 0.5), method='bounded', options={'xatol': 1e-8},
        )
        D_crit_any = 1.0 / (-res_all.fun)
        print(f"  Universal Peak I saddle-node (p={p_chk:4.2f}): D_crit^pk = {D_crit_pk:.6f} "
              f"(at wA/wA_ad={A_pk/A_ad:.4f}, kz/kz_I={K_pk/K_I:.4f}, g/g_ceil={S_pk/S_ceil:.4f}); "
              f"D_crit^any = {D_crit_any:.6f}")
        if p_chk == 1.0:
            assert 1.95 < D_crit_pk < 1.98 and 1.54 < D_crit_any < 1.56

    # --- CHECK 5: Peak II Disappearance, Surviving Drag Plateau & Scale Bifurcation ---
    print("\n[CHECK 5] Peak II Disappearance, Surviving Drag Plateau & Scale Bifurcation")
    T_crit_5ms = 10.0 * (2.0 * Om5 / tr_full['Gamma_drag'])**(1.0 / 6.0)
    T_crit_20ms = 10.0 * (2.0 * Om20 / tr_full['Gamma_drag'])**(1.0 / 6.0)
    T_cone45_ratio = (1.0 / np.sqrt(2.0))**(1.0 / 6.0)
    T_cone60_ratio = (0.5)**(1.0 / 6.0)
    print(f"  Peak II vanishes over entire p=1 polar cone (|cos theta|>1/sqrt(2)) at T <= {T_cone45_ratio:.4f}*T_crit "
          f"({T_cone45_ratio*T_crit_5ms:.3f} MeV at 5ms; {T_cone45_ratio*T_crit_20ms:.3f} MeV at 20ms)")
    print(f"  Peak II vanishes over cylindrical cone (|cos theta|>1/2) at T <= {T_cone60_ratio:.4f}*T_crit "
          f"({T_cone60_ratio*T_crit_5ms:.3f} MeV at 5ms; {T_cone60_ratio*T_crit_20ms:.3f} MeV at 20ms)")
    for T_chk in [10.0, 7.0, 5.0, 3.0]:
        f_res = min(1.0, (T_chk / T_crit_5ms)**6)
        th_deg = np.degrees(np.arccos(f_res))
        f_cone45 = np.clip((f_res - 1.0 / np.sqrt(2.0)) / (1.0 - 1.0 / np.sqrt(2.0)), 0.0, 1.0)
        u_d = (T_chk / T_crit_5ms)**6
        f_drag_p = 2.0 * u_d / (u_d**2 + 1.0) if u_d < 1.0 else 1.0
        print(f"  P=5ms, T={T_chk:4.1f} MeV: Peak-II-absent cap 0<=theta<{th_deg:5.1f} deg | "
              f"f_res={100*f_res:6.2f}% | f_cone45={100*f_cone45:6.2f}% | polar drag plateau f_drag={100*f_drag_p:5.1f}%")

    print("  Drag-plateau linear instability verification below T_crit (rho=1e14, B=1e15 G, p=1):")
    for T_chk, P_ms, exp_pct in [(7.0, 5.0, 87.2), (5.0, 20.0, 56.7), (5.0, 5.0, 15.4)]:
        Om_p = 2.0 * np.pi / (P_ms * 1e-3)
        tr = build_pns_transport(T_chk, rho0)
        u_d = tr['Gamma_drag'] / (2.0 * Om_p)
        f_drag_an = 2.0 * u_d / (u_d**2 + 1.0)
        wA_15 = 1e15 / (r0 * np.sqrt(4.0 * np.pi * rho0))
        gref = wA_15**2 / (4.0 * Om_p)
        k_half = 10.0**brentq(lambda lk: tr['gv_rad'](10.0**lk) - 0.5 * tr['Gamma_drag'], -8.0, 4.0)
        k_mic = np.sqrt(tr['Gamma_drag'] / tr['nu_mic'])
        k_plat = np.sqrt(k_half * k_mic)
        k_tot = np.hypot(k_plat, kp0)
        g6_noeta = float(np.max(np.real(ti_matrix_eigs(k_plat, kp0, wA_15, Om_p, 1e3, 1e3,
                         tr['gv_rad'](k_tot), tr['gT'](k_tot), tr['gY'](k_tot), 0.0, p=1.0))))
        g6_full = max_growth_6x6(k_plat, kp0, wA_15, Om_p, 1e3, 1e3, tr, p=1.0, with_visc=True)
        print(f"    T={T_chk:4.1f} MeV, P={P_ms:4.1f} ms: u_drag={u_d:.4f} | analytic f_drag={100*f_drag_an:.2f}% | "
              f"6x6(no eta)={100*g6_noeta/gref:.2f}% | 6x6(full, k={k_plat:.2f} cm^-1)={100*g6_full/gref:.2f}%")
        assert abs(100.0 * f_drag_an - exp_pct) < 0.1
        assert g6_full > 0.0 and abs(g6_noeta / (f_drag_an * gref) - 1.0) < 0.05

    _, _, g_buoy_1 = analytic_buoyancy_optimum(1.0)
    u_jump = (1.0 - np.sqrt(1.0 - g_buoy_1**2)) / g_buoy_1
    T_jump_ratio = u_jump**(1.0 / 6.0)
    print(f"  Low-B drag-to-Peak-I crossover: u_jump = {u_jump:.6f}, T_jump / T_crit = {T_jump_ratio:.4f} "
          f"(T_jump(5ms) = {T_jump_ratio*T_crit_5ms:.3f} MeV, T_jump(20ms) = {T_jump_ratio*T_crit_20ms:.3f} MeV)")
    wA_15 = 1e15 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    gref_15 = wA_15**2 / (4.0 * Om5)
    lks_full = np.linspace(-6.0, 3.5, 320)
    lr_by_T = {}
    for T_chk in [15.0, 10.0, 7.0, 5.0, 3.0]:
        tr = build_pns_transport(T_chk, rho0)
        gs = np.array([max_growth_6x6(10**lk, kp0, wA_15, Om5, 1e3, 1e3, tr, p=1.0, with_visc=True) for lk in lks_full])
        imax = int(np.argmax(gs))
        kz_best = 10.0**lks_full[imax]
        lr_by_T[T_chk] = 1.0 / kz_best
        print(f"  Dominant 6x6 mode (rho=1e14, P=5ms, B=1e15 G, T={T_chk:4.1f} MeV): "
              f"l_r={1.0/kz_best:9.2e} cm, g/gref={gs[imax]/gref_15:.3f}")
    up_jump = lr_by_T[5.0] / lr_by_T[10.0]
    drag_to_I = lr_by_T[5.0] / lr_by_T[7.0]
    print(f"  Upward scale jump across T_crit -> T_jump (B=1e15 G): {up_jump:.0f}x (10->5 MeV), {drag_to_I:.1e}x (7->5 MeV)")
    assert lr_by_T[10.0] < 1.0e2 and lr_by_T[5.0] > 5.0e4 and up_jump > 800.0 and drag_to_I > 1e5

    wA_315 = 3e15 / (r0 * np.sqrt(4.0 * np.pi * rho0))
    gref_315 = wA_315**2 / (4.0 * Om5)
    lr_hiB = {}
    for T_chk in [10.0, 5.0]:
        tr = build_pns_transport(T_chk, rho0)
        gs = np.array([max_growth_6x6(10**lk, kp0, wA_315, Om5, 1e3, 1e3, tr, p=1.0, with_visc=True) for lk in lks_full])
        imax = int(np.argmax(gs))
        kz_best = 10.0**lks_full[imax]
        lr_hiB[T_chk] = 1.0 / kz_best
        print(f"  Dominant 6x6 mode (rho=1e14, P=5ms, B=3e15 G, T={T_chk:4.1f} MeV): "
              f"l_r={1.0/kz_best:9.2e} cm, g/gref={gs[imax]/gref_315:.3f}")
    dn_jump = lr_hiB[10.0] / lr_hiB[5.0]
    print(f"  Downward scale collapse across T_crit (B=3e15 G, T=10 -> 5 MeV): {dn_jump:.0f}x")
    assert dn_jump > 3000.0

    # --- CHECK 6: Strict Damping of Inertial-Wave (IW) Branch Across PNS Space ---
    print("\n[CHECK 6] Strict Stability of Inertial-Wave (IW) Branch Across PNS Space")
    max_iw = -1e99
    for rho_g in [1e12, 1e13, 1e14]:
        for T_g in [20.0, 10.0, 5.0, 2.0, 1.0, 0.5]:
            tr = build_pns_transport(T_g, rho_g)
            for P_g in [2.0, 5.0, 20.0]:
                Om_g = 2.0 * np.pi / (P_g * 1e-3)
                for B_g in [1e13, 1e14, 1e15, 5e15]:
                    wA_g = B_g / (1e6 * np.sqrt(4.0 * np.pi * rho_g))
                    if wA_g > 0.3 * Om_g:
                        continue
                    for lk in np.linspace(-6.0, 4.0, 31):
                        kz = 10.0**lk; k = np.hypot(kz, 1e-6)
                        eigs = ti_matrix_eigs(kz, 1e-6, wA_g, Om_g, 1e3, 1e3,
                                              tr['gv'](k), tr['gT'](k), tr['gY'](k), tr['eta'] * k**2, p=1.0)
                        for z in eigs:
                            if abs(z.imag) > 0.5 * Om_g:
                                max_iw = max(max_iw, z.real)
    print(f"  Max Re(sigma_IW) across entire PNS parameter grid = {max_iw:+.4e} s^-1 (< 0 everywhere)")
    assert max_iw < 0.0

    # --- CHECK 7: Microscopic-Viscosity (Peak III) Resistive Threshold & Dynamo No-Go ---
    print("\n[CHECK 7] Peak III (Microscopic Viscosity) Resistive Threshold & Dynamo No-Go")
    for P_ms in [5.0, 20.0]:
        Om_p = 2.0 * np.pi / (P_ms * 1e-3)
        nu_req = (2.0 * np.sqrt(2.0) * 1e6 * 1e-4 * np.sqrt(Om_p))**(2.0 / 3.0)
        print(f"  Required nu_mic for q_min^mic <= 1 (r=10km, eta=1e-4, P={P_ms:4.1f}ms): nu_mic >= {nu_req:.1f} cm^2/s")
        for rho_g in [1e13, 1e14]:
            for T_g in [5.0, 2.0, 1.0]:
                tr = build_pns_transport(T_g, rho_g)
                kz_m = np.sqrt(2.0 * Om_p / tr['nu_mic'])
                B_cr = 1e6 * np.sqrt(4.0 * np.pi * rho_g) * Om_p * np.sqrt(8.0 / tr['Pm_mic'])
                q_min = 2.0 * kz_m * 1e6 / tr['Pm_mic']
                print(f"    rho={rho_g:.0e}, T={T_g:3.1f}MeV, P={P_ms:4.1f}ms | nu_mic={tr['nu_mic']:.2e} cm^2/s | "
                      f"l_r={1e4/kz_m:6.1f} um | B_crit^mic={B_cr:.2e} G | q_min^mic={q_min:.2e}")
                assert q_min > 400.0 and tr['nu_mic'] < nu_req / 50.0

    # --- CHECK 8: Hot Peak II Closure & Scale-Degeneracy Obstruction on Cool Drag Plateau ---
    print("\n[CHECK 8] Hot Peak II Closure & Scale-Degeneracy Obstruction on Cool Drag Plateau")
    for label, rho_g, r_g in [
        ("Inner PNS (rho=1e14, r=10km)", 1e14, 1.0e6),
        ("Outer Mantle (rho=1e13, r=12km)", 1e13, 1.2e6),
    ]:
        print(f"  {label}:")
        kp_g = 1.0 / r_g

        # 8A. Hot Peak II at T=15 MeV, P=5 ms, q=1 + full 6x6 global dominance check
        Om_h = 2.0 * np.pi / 5e-3
        tr_h = build_pns_transport(15.0, rho_g)
        kz_II = brentq(lambda k: tr_h['gv_rad'](k) - 2.0 * Om_h, 1e-6, 1e1)
        wA_II = np.sqrt(4.0 * Om_h * (Om_h / (kz_II * r_g) + tr_h['eta'] * kz_II**2))
        B_phi_II = r_g * np.sqrt(4.0 * np.pi * rho_g) * wA_II
        B_r_II = B_phi_II / (kz_II * r_g)
        W_II = Om_h / (kz_II * r_g)
        g6_II = max_growth_6x6(kz_II, kp_g, wA_II, Om_h, 1e3, 1e3, tr_h, p=1.0, with_visc=True)
        k_III_h = np.sqrt(2.0 * Om_h / tr_h['nu_mic'])
        lks_h = np.linspace(np.log10(kp_g), max(4.0, np.log10(k_III_h * 2.0)), 350)
        gs_h = np.array([max_growth_6x6(10.0**lk, kp_g, wA_II, Om_h, 1e3, 1e3, tr_h, p=1.0, with_visc=True) for lk in lks_h])
        ih_max = int(np.argmax(gs_h))
        res_h = minimize_scalar(
            lambda lk: -max_growth_6x6(10.0**lk, kp_g, wA_II, Om_h, 1e3, 1e3, tr_h, p=1.0, with_visc=True),
            bounds=(lks_h[max(0, ih_max - 2)], lks_h[min(len(lks_h) - 1, ih_max + 2)]),
            method='bounded', options={'xatol': 1e-6},
        )
        k_h_max = 10.0**res_h.x
        g_h_max = -res_h.fun
        assert abs(g6_II / W_II - 1.0) < 1e-2
        assert abs(g_h_max / W_II - 1.0) < 5e-3 and 0.95 < k_h_max / kz_II < 1.05
        print(f"    Hot Peak II (T=15MeV, P=5ms, q=1): l_r={1/kz_II/1e2:5.2f} m, B_phi={B_phi_II:.2e} G, "
              f"B_r={B_r_II:.2e} G, B_r/B_phi={1/(kz_II*r_g):.2e}, tau={1/W_II:.2f}s, "
              f"g6x6/W={g6_II/W_II:.4f}, global_max/W={g_h_max/W_II:.4f} (k_max/kz_II={k_h_max/kz_II:.4f})")

        # 8B. Lower-T merger with Peak III at minimum-closure-field scale k_{z,min}
        for P_ms in [5.0, 20.0]:
            Om_p = 2.0 * np.pi / (P_ms * 1e-3)
            kz_min_B = (Om_p / (2.0 * 1e-4 * r_g))**(1.0 / 3.0)
            tau_min_B = (kz_min_B * r_g) / Om_p
            T_merge = brentq(
                lambda T: build_pns_transport(T, rho_g)['Gamma_drag'] - build_pns_transport(T, rho_g)['nu_mic'] * kz_min_B**2,
                0.5, 10.0, xtol=1e-4,
            )
            print(f"    Drag-plateau merger with Peak III (P={P_ms:4.1f}ms, q=1): "
                  f"k_z,min={kz_min_B:.2f} cm^-1 (l_r={1/kz_min_B:.2f} cm, tau_min={tau_min_B:.1f}s, N_e[40s]={40/tau_min_B:.3f}), "
                  f"T_merge={T_merge:.3f} MeV")
            assert tau_min_B > 1400.0

        # 8C. Quantitative proof of scale degeneracy & indeterminacy on the cool drag plateau
        for P_ms, T_MeV in [(5.0, 7.0), (5.0, 5.0), (20.0, 5.0), (20.0, 3.0)]:
            Om_p = 2.0 * np.pi / (P_ms * 1e-3)
            tr_d = build_pns_transport(T_MeV, rho_g)
            u_d = tr_d['Gamma_drag'] / (2.0 * Om_p)
            f_d = 2.0 * u_d / (u_d**2 + 1.0)
            k_mic = np.sqrt(tr_d['Gamma_drag'] / tr_d['nu_mic'])
            k_III = np.sqrt(2.0 * Om_p / tr_d['nu_mic'])
            k_min = (Om_p / (2.0 * tr_d['eta'] * r_g))**(1.0 / 3.0)

            # (i) Asymptotic coupled fastest-growing interior plateau mode k_{z,pk}^drag (Eq. 19)
            k_pk_an = (((1.0 - u_d**2) / (1.0 + u_d**2)) * Om_p * tr_d['k1_drag'] / (2.0 * tr_d['eta'] * r_g))**0.25
            k_half = 10.0**brentq(lambda lk: tr_d['gv_rad'](10.0**lk) - 0.5 * tr_d['Gamma_drag'], -8.0, 4.0)

            def pk_eval(lB):
                B = 10.0**lB
                wA = B / (r_g * np.sqrt(4.0 * np.pi * rho_g))
                res = minimize_scalar(
                    lambda lk: -(tr_d['gv'](10.0**lk) * wA**2 / (tr_d['gv'](10.0**lk)**2 + 4.0 * Om_p**2) - tr_d['eta'] * 10.0**(2.0 * lk)),
                    bounds=(np.log10(k_half * 0.5), np.log10(min(k_mic * 0.8, k_III * 0.3))),
                    method='bounded', options={'xatol': 1e-7},
                )
                kpk = 10.0**res.x
                gpk = -res.fun
                return kpk, gpk, gpk - Om_p / (kpk * r_g)

            lB_pk = brentq(lambda lb: pk_eval(lb)[2], 12.0, 16.0, xtol=1e-6)
            B_pk = 10.0**lB_pk
            k_pk, g_pk, _ = pk_eval(lB_pk)
            wA_pk = B_pk / (r_g * np.sqrt(4.0 * np.pi * rho_g))
            W_pk = Om_p / (k_pk * r_g)
            g6_pk = max_growth_6x6(k_pk, kp_g, wA_pk, Om_p, 1e3, 1e3, tr_d, p=1.0, with_visc=True)
            assert abs(g6_pk / W_pk - 1.0) < 5e-3
            if T_MeV >= 5.0:
                assert abs(k_pk_an / k_pk - 1.0) < 5e-3
            tau_pk = 1.0 / W_pk
            assert tau_pk > 250.0  # frozen out vs t_cool ~ 10-40 s

            # Minimum-field plateau closure B_min (analytic; matches 6x6 since gv ~ Gamma_drag)
            gv_min = tr_d['gv'](k_min)
            W_min = Om_p / (k_min * r_g)
            B_min = r_g * np.sqrt(4.0 * np.pi * rho_g) * np.sqrt(((gv_min**2 + 4.0 * Om_p**2) / gv_min) * (W_min + tr_d['eta'] * k_min**2))

            # (ii) Threshold-convention sensitivity (eps = 0.1, 0.5, 0.9 of Gamma_drag)
            k_eps, B_eps, Br_eps, wA_eps, W_eps = {}, {}, {}, {}, {}
            for eps in (0.1, 0.5, 0.9):
                ke = 10.0**brentq(lambda lk: tr_d['gv_rad'](10.0**lk) - eps * tr_d['Gamma_drag'], -8.0, 4.0)
                Be, Bre, wAe, We = solve_6x6_closure_at_k(ke, kp_g, rho_g, r_g, Om_p, 1e3, 1e3, 1.0, tr_d)
                k_eps[eps], B_eps[eps], Br_eps[eps], wA_eps[eps], W_eps[eps] = ke, Be, Bre, wAe, We
            assert abs((k_eps[0.9] / k_eps[0.1]) / ratio_k09_k01 - 1.0) < 1e-6

            # (iii) Faster-growing competing modes in full 6x6 spectrum at the k_1/2 formal closure field
            lks_scan = np.linspace(np.log10(kp_g), max(4.0, np.log10(k_III * 2.5)), 400)
            gs_scan = np.array([max_growth_6x6(10.0**lk, kp_g, wA_eps[0.5], Om_p, 1e3, 1e3, tr_d, p=1.0, with_visc=True) for lk in lks_scan])
            imax_all = int(np.argmax(gs_scan))
            res_all = minimize_scalar(
                lambda lk: -max_growth_6x6(10.0**lk, kp_g, wA_eps[0.5], Om_p, 1e3, 1e3, tr_d, p=1.0, with_visc=True),
                bounds=(lks_scan[max(0, imax_all - 2)], lks_scan[min(len(lks_scan) - 1, imax_all + 2)]),
                method='bounded', options={'xatol': 1e-6},
            )
            g_max_all = -res_all.fun
            k_max_all = 10.0**res_all.x

            # Pure radiative neutrino-drag plateau max (gv = gv_rad only, excluding microscopic Peak III wing)
            def g6_rad_only(lk):
                kz_v = 10.0**lk
                kt = np.hypot(kz_v, kp_g)
                eigs = ti_matrix_eigs(kz_v, kp_g, wA_eps[0.5], Om_p, 1e3, 1e3,
                                      tr_d['gv_rad'](kt), tr_d['gT'](kt), tr_d['gY'](kt), tr_d['eta'] * kt**2, p=1.0)
                return float(np.max(np.real(eigs)))

            lks_plat = np.linspace(np.log10(k_eps[0.5]), np.log10(max(k_III, k_min * 5.0)), 120)
            gs_plat = np.array([g6_rad_only(lk) for lk in lks_plat])
            ip_max = int(np.argmax(gs_plat))
            res_plat = minimize_scalar(
                lambda lk: -g6_rad_only(lk),
                bounds=(lks_plat[max(0, ip_max - 2)], lks_plat[min(len(lks_plat) - 1, ip_max + 2)]),
                method='bounded', options={'xatol': 1e-6},
            )
            g_max_plat = -res_plat.fun

            # Identify dominant faster branch at B(k_1/2)
            if k_max_all < k_eps[0.5] * 0.3:
                dom_tag = "Peak I"
            elif k_max_all <= k_mic:
                dom_tag = "Plateau"
            else:
                dom_tag = "Peak III"

            fast_all = g_max_all / W_eps[0.5]
            fast_plat = g_max_plat / W_eps[0.5]
            Bp_sens = B_eps[0.1] / B_eps[0.9]
            Br_sens = Br_eps[0.1] / Br_eps[0.9]
            tau_h = 1.0 / W_eps[0.5]
            Ne_10, Ne_40 = 10.0 / tau_h, 40.0 / tau_h
            # Wavenumber required for N_e >= 10 e-folds in t_cool = 40 s at closure: k_cool = q*Om*40/(10*r)
            k_cool_40 = Om_p * 40.0 / (10.0 * r_g)

            assert fast_all > 1.59 and 1.59 < fast_plat < 2.01
            assert Br_sens > 440.0
            assert B_eps[0.5] / B_min > 9.0 and B_eps[0.5] / B_pk > 5.9
            if rho_g == 1e14:
                assert Ne_40 < 4.3 and k_cool_40 < k_eps[0.5]

            # High-B linear crossover field where drag plateau overtakes Peak I buoyancy ceiling
            g_ceil_1 = 0.25 * np.sqrt((1e6 * tr_d['chi_T'] + 1e6 * tr_d['chi_Y']) / Om_p) * kp_g
            B_cross = r_g * np.sqrt(4.0 * np.pi * rho_g) * np.sqrt(4.0 * Om_p * g_ceil_1 / f_d)

            print(f"    Drag plateau (T={T_MeV:3.1f}MeV, P={P_ms:4.1f}ms, q=1, f_drag={100*f_d:4.1f}%): [SATURATED FIELD UNDETERMINED]")
            print(f"      Interior peak k_pk: l_r={1/k_pk:5.2f}cm (an:{1/k_pk_an:5.2f}cm), tau_pk={tau_pk:6.1f}s "
                  f"(N_e[40s]={40/tau_pk:.3f}), g6x6/W={g6_pk/W_pk:.4f} | B(k_1/2)/B(k_pk)={B_eps[0.5]/B_pk:4.1f}x, B(k_1/2)/B(k_min)={B_eps[0.5]/B_min:4.1f}x")
            print(f"      Onset k_1/2 check : l_r={1/k_eps[0.5]/1e2:5.2f}m, tau={tau_h:5.2f}s (N_e[10-40s]={Ne_10:.2f}-{Ne_40:.2f}, k_cool40/k_1/2={k_cool_40/k_eps[0.5]:.2f}) | "
                  f"faster 6x6 modes: {fast_all:5.2f}x ({dom_tag}), {fast_plat:.2f}x (pure drag plateau)")
            print(f"      0.1 vs 0.9 spread : B_phi ratio={Bp_sens:5.2f}x, B_r ratio={Br_sens:6.1f}x | linear B_cross(I->drag)={B_cross:.2e} G")

        # Also check q = 0.1 interior fastest-mode freeze-out at T=5 MeV, P=20 ms
        Om20_g = 2.0 * np.pi / 20e-3
        tr5_g = build_pns_transport(5.0, rho_g)
        u5_g = tr5_g['Gamma_drag'] / (2.0 * Om20_g)
        k_pk_q01 = (((1.0 - u5_g**2) / (1.0 + u5_g**2)) * 0.1 * Om20_g * tr5_g['k1_drag'] / (2.0 * tr5_g['eta'] * r_g))**0.25
        tau_pk_q01 = (k_pk_q01 * r_g) / (0.1 * Om20_g)
        print(f"    Drag plateau interior peak at q=0.1 (T=5.0MeV, P=20.0ms): l_r={1/k_pk_q01:.2f}cm, tau_pk={tau_pk_q01:.0f}s (frozen out)")
        assert tau_pk_q01 > 4000.0

    # --- CHECK 9: Full 6x6 Peak I Closure Map + Global Spectral Dominance Check ---
    print("\n[CHECK 9] Full 6x6 Peak I Magnetostrophic Closure Map (T = 5 MeV)")
    print("  1) Confirmation of NO Peak I closure at P = 5, 20 ms (q=1, N_T=N_Y=1e3 s^-1, T=5 MeV):")
    for label, rho_g, r_g in [("Inner (1e14, 10km)", 1e14, 1.0e6), ("Outer (1e13, 12km)", 1e13, 1.2e6)]:
        tr5 = build_pns_transport(5.0, rho_g)
        k_h = 10.0**brentq(lambda lk: tr5['gv_rad'](10.0**lk) - 0.5 * tr5['Gamma_drag'], -8.0, 4.0)
        for P_ms in [5.0, 20.0]:
            out = solve_peak1_6x6_closure(rho_g, r_g, 5.0, 1e3, 1e3, 1.0, P_ms, tr=tr5, k_half=k_h)
            assert out['D_asym'] < 1.0 and out['best'][4] < 0.2 and len(out['roots']) == 0
            print(f"    {label} P={P_ms:4.1f}ms: l_r,I={1/(out['kz_I']*1e5):.2f} km, g_ceil={out['g_ceil_thick']:5.2f} s^-1 vs W_I={out['W_I']:6.2f} s^-1 "
                  f"(D_buoy={out['D_asym']:.3f}; full 6x6 max g_pk/W_pk={out['best'][4]:.3f} < 1; B_ad={out['B_ad']:.2e} G -> NO SOLUTION)")

    print("  2) Peak I saddle-node thresholds P_min^I, verified 6x6 roots, & global spectral dominance (T=5 MeV):")
    tr_cache = {1e14: build_pns_transport(5.0, 1e14), 1e13: build_pns_transport(5.0, 1e13)}
    kh_cache = {rho_g: 10.0**brentq(lambda lk: tr_cache[rho_g]['gv_rad'](10.0**lk) - 0.5 * tr_cache[rho_g]['Gamma_drag'], -8.0, 4.0)
                for rho_g in [1e14, 1e13]}

    peak1_cases = [
        ("Inner fid (N=1.41e3, q=1.0)",  1e14, 1.0e6, 1e3,    1e3,    1.0,  [100.0, 130.0]),
        ("Outer fid (N=1.41e3, q=1.0)",  1e13, 1.2e6, 1e3,    1e3,    1.0,  [65.0, 100.0]),
        ("Inner B22 (N=4.0e3,  q=1.0)",  1e14, 1.0e6, 2828.4, 2828.4, 1.0,  [42.5, 60.0]),
        ("Outer B22 (N=4.0e3,  q=1.0)",  1e13, 1.2e6, 2828.4, 2828.4, 1.0,  [25.5, 40.0]),
        ("Inner fid (N=1.41e3, q=0.1)",  1e14, 1.0e6, 1e3,    1e3,    0.1,  [30.0, 40.0]),
        ("Outer fid (N=1.41e3, q=0.1)",  1e13, 1.2e6, 1e3,    1e3,    0.1,  [20.0, 30.0]),
        ("Inner B22 (N=4.0e3,  q=0.1)",  1e14, 1.0e6, 2828.4, 2828.4, 0.1,  [12.5, 20.0]),
        ("Outer B22 (N=4.0e3,  q=0.1)",  1e13, 1.2e6, 2828.4, 2828.4, 0.1,  [10.0, 20.0]),
        ("Outer B22 (N=4.0e3,  q=0.06)", 1e13, 1.2e6, 2828.4, 2828.4, 0.06, [6.0, 10.0, 20.0]),
    ]
    for lbl, rho_g, r_g, NT, NY, q_val, P_evals in peak1_cases:
        tr_c = tr_cache[rho_g]; kh_c = kh_cache[rho_g]
        kp_g = 1.0 / r_g
        P_min = brentq(
            lambda P: solve_peak1_6x6_closure(rho_g, r_g, 5.0, NT, NY, q_val, P, tr=tr_c, k_half=kh_c)['best'][4] - 1.0,
            4.0, 150.0, xtol=5e-3,
        )
        out_min = solve_peak1_6x6_closure(rho_g, r_g, 5.0, NT, NY, q_val, P_min, tr=tr_c, k_half=kh_c)
        assert 3.0 < out_min['D_asym'] < 4.0
        print(f"    {lbl:<30s}: P_min^I = {P_min:5.1f} ms (D_buoy@P_min = {out_min['D_asym']:.2f})")
        for Pe in P_evals:
            out_e = solve_peak1_6x6_closure(rho_g, r_g, 5.0, NT, NY, q_val, Pe, tr=tr_c, k_half=kh_c)
            assert len(out_e['roots']) >= 1
            rt = out_e['roots'][0]
            Om_e = 2.0 * np.pi / (Pe * 1e-3)
            wA_e = rt['B_phi'] / (r_g * np.sqrt(4.0 * np.pi * rho_g))
            u_de = tr_c['Gamma_drag'] / (2.0 * Om_e)
            k_III_e = np.sqrt(2.0 * Om_e / tr_c['nu_mic'])
            # Full-spectrum dominance scan across [kp_g, max(1e4, 2*k_III)]
            lks_all = np.linspace(np.log10(kp_g), max(4.0, np.log10(k_III_e * 2.0)), 320)
            gs_all = np.array([max_growth_6x6(10.0**lk, kp_g, wA_e, Om_e, NT, NY, tr_c, p=1.0, with_visc=True) for lk in lks_all])
            ks_all = 10.0**lks_all
            mask_in = (ks_all >= 0.2 * rt['kz']) & (ks_all <= 5.0 * rt['kz'])
            mask_out = ~mask_in
            assert float(np.max(gs_all[mask_in])) <= rt['gamma'] * 1.002
            g_comp = float(np.max(gs_all[mask_out]))
            comp_rat = g_comp / rt['gamma']
            gmax_str = "GLOBAL MAX" if comp_rat <= 1.0 else f"comp={comp_rat:.2f}x"
            if lbl.startswith("Outer B22") and q_val <= 0.1:
                assert comp_rat < 1.0 and rt['tau_s'] < 1.0
            print(f"      P={Pe:5.1f}ms [stable 6x6 root]: B_phi={rt['B_phi']:.2e} G, B_r={rt['B_r']:.2e} G "
                  f"(Br/Bp={rt['ratio']:.3f}, l_r={rt['l_r_km']:.2f} km, g=W={rt['gamma']:.2f} s^-1, tau={rt['tau_s']:.2f}s, "
                  f"wA/Om={rt['wA_Om']:.3f}, u_d={u_de:.2f}, {gmax_str})")

    print("  3) Cooling shutdown of Outer Peak I closure by optically-thin nu_x decoupling (N=1.41e3, q=0.1, P=20ms):")
    for T_c in [5.0, 3.0, 2.0, 1.0]:
        out_c = solve_peak1_6x6_closure(1e13, 1.2e6, T_c, 1e3, 1e3, 0.1, 20.0)
        if out_c['roots']:
            rt = out_c['roots'][0]
            print(f"    T={T_c:3.1f} MeV: D_buoy={out_c['D_asym']:.2f}, max(g/W)={out_c['best'][4]:.2f} -> "
                  f"B_phi={rt['B_phi']:.2e} G, B_r={rt['B_r']:.2e} G (Br/Bp={rt['ratio']:.3f})")
        else:
            print(f"    T={T_c:3.1f} MeV: D_buoy={out_c['D_asym']:.2f}, max(g/W)={out_c['best'][4]:.2f} -> NO CLOSURE SOLUTION")
        if T_c <= 2.0:
            assert len(out_c['roots']) == 0

    # --- CHECK 10: Corrected Observed Magnetar-Hosting SNR Rotational Bounds ---
    print("\n[CHECK 10] NS Rotational Energies & Verified Magnetar-Hosting SNR Bounds (I_NS = 1.4e45 g cm^2)")
    I_NS = 1.4e45
    for P_ms in [5.0, 10.0, 20.0, 30.0]:
        E_rot = 0.5 * I_NS * (2.0 * np.pi / (P_ms * 1e-3))**2
        print(f"  E_rot(P={P_ms:4.1f} ms) = {E_rot:.2e} erg")

    # Verified directly from primary papers:
    # - Zhou et al. (2019, A&A 629, A51, arXiv:1909.01922): Kes 73 (~5.4e50), RCW 103 (~1.0e50), N49 (~1.7e51)
    # - Borkowski & Reynolds (2017, ApJ 846, 13, arXiv:1708.01626): Kes 73 (1.9e51)
    # - Vink & Kuiper (2006, MNRAS 370, L14, astro-ph/0604187): CTB 109 (0.7e51, Sasaki+2004), N49 (1.3e51)
    # - Zhou et al. (2020, ApJ 905, 99, arXiv:2005.03517): G57.2+0.8 (<2.1e51 upper bound for n_0<=10 cm^-3)
    # - Magnetar B_dip from Kaspi & Beloborodov (2017, ARAA 55, 261, arXiv:1703.00068, Table 1)
    snrs = [
        ("Kes 73 (Zhou+2019)",      "1E 1841-045",    "7.0e14 G", 5.4e50),
        ("Kes 73 (B&R 2017)",       "1E 1841-045",    "7.0e14 G", 1.9e51),
        ("RCW 103 (Zhou+2019)",     "1E 161348-5055", "6.67h P ", 1.0e50),
        ("N49 (Zhou+2019)",         "SGR 0526-66",    "5.6e14 G", 1.7e51),
        ("N49 (Vink&Kuiper 2006)",  "SGR 0526-66",    "5.6e14 G", 1.3e51),
        ("CTB 109 (V&K 2006/S+04)", "1E 2259+586",    "5.9e13 G", 7.0e50),
        ("G57.2+0.8 (Zhou+2020*)",  "SGR 1935+2154",  "2.2e14 G", 2.1e51),
    ]
    for snr, mag, bstr, Esn in snrs:
        Om_max = np.sqrt(2.0 * Esn / I_NS)
        P_min_ms = (2.0 * np.pi / Om_max) * 1e3
        Tc_FD = 10.0 * (2.0 * Om_max / tr_full['Gamma_drag'])**(1.0 / 6.0)
        Tc_GMJ = 10.0 * (2.0 * Om_max / 6.0e3)**(1.0 / 6.0)
        print(f"  {snr:<25} ({mag:<14}, Bdip={bstr}, E_SN={Esn:.1e} erg): "
              f"P_min={P_min_ms:5.2f} ms, T_crit(FD/GMJ)={Tc_FD:.2f}/{Tc_GMJ:.2f} MeV")
        assert P_min_ms > 3.5 and 6.0 < Tc_FD < 8.5
    print("  (*Zhou et al. 2020 upper limit E_SN < 2.1e51 erg for ambient density n_0 <= 10 cm^-3.)")

    print(f"\nALL 10 CHECKS AND ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
