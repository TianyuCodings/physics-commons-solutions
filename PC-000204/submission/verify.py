#!/usr/bin/env python3
"""
Verification & Computation Suite for Physics Commons Problem PC-000204:
  "Constraining the two- and three-nucleon interaction from QCD"

Computes and verifies from first principles:
  1. Exact 3D rest- and moving-frame Luscher zeta functions S^d(eta) via
     exponentially convergent Ewald/Poisson summation, exact constants
     (I, c1, c2), unitary zeros, and EFT left-hand-cut box thresholds.
  2. Exact 2N finite-volume spectra across L in [6, 20] fm (physical m_pi
     and parametric heavy-m_pi regimes), exact Luscher Jacobian & Fisher
     Information Matrix across Strategies I/II/III and correlated errors,
     OPE exponential finite-volume systematic floor, optimal box windows L*,
     and propagation to PDS Pionless-EFT LECs (C0, C2) & Wigner (CS, CT).
  3. Exact 3N momentum-space Skorniakov-Ter-Martirosian (STM) coupled integral
     equations: parameter-free quartet (3/2+) LO/NLO/NNLO; doublet (1/2+) LO
     & strict perturbative NLO with exact RG invariance, Efimov limit cycle
     (s0 = 1.006238, exp(pi/s0) = 22.6944), Phillips line, and RG-invariant
     observable Jacobians.
  4. Exact Kreuzer-Hammer finite-volume 3N STM solver (O_h cubic orbits,
     moving-frame FV dimer propagators, smooth regulator) yielding exact
     finite-volume triton spectra B_3(L), Konig-Lee e^(-kappa_nd L)/L scaling,
     and the exact finite-volume 3N amplification factor M_3(L).
  5. Exact Pauli-antisymmetrized A = 2, 3, 4 Correlated Gaussian (Stochastic
     Variational Method) solver for local Gaussian-regulated Pionless EFT
     Hamiltonians: variational convergence, cutoff RG stability of B(4He),
     Tjon correlation slope, and exact Hellmann-Feynman observable Jacobian
     dB(4He)/d(B_d, a_s^-1, B_3) cross-checked by direct re-calibration.
  6. Exact Pionless-EFT low-energy nuclear reactions: thermal radiative
     capture np -> d gamma (LO, NLO 1-body, L1 two-body current) and solar
     proton-proton fusion pp -> d e+ nu_e Gamow-Teller overlap Lambda(0).
  7. End-to-end lattice-QCD covariance propagation to all A = 2, 3, 4
     observables, EFT-vs-lattice crossover thresholds sigma_E^crit, and the
     Quantitative Lattice-QCD Precision Budget Table (1%, 5%, 10% targets).

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
"""

import itertools
import time
import numpy as np
from scipy import integrate, linalg, optimize, special
from numpy.polynomial.legendre import leggauss

# ============================================================================
# Physical Constants & Benchmark Inputs (Standard PDG/CODATA & np Benchmarks)
# ============================================================================
HBARC = 197.3269804        # MeV fm
MN = 938.9185              # MeV (isosymmetric average nucleon mass)
MP = 938.272088            # MeV (proton mass, for pp Coulomb Bohr radius)
MPI = 139.57039            # MeV (charged pion mass)
GA = 1.2754                # nucleon axial coupling
FPI = 92.21                # MeV (pion decay constant)
ALPHA_EM = 1.0 / 137.035999084
KAPPA_1 = 0.5 * (2.7928473446 - (-1.91304273))  # isovector magnetic moment
H2M = (HBARC**2) / MN      # hbar^2 / M_N in MeV fm^2

# Physical-point 2N & 3N benchmark observables (consistent 2-parameter ERE)
BD_EXP = 2.224575          # MeV (deuteron binding energy)
GAMMA_T = np.sqrt(MN * BD_EXP) / HBARC   # 0.231607 fm^-1
A_T_EXP = 5.419            # fm (3S1 np scattering length)
R_T_EXP = 2.0 * (GAMMA_T - 1.0 / A_T_EXP) / (GAMMA_T**2)  # 1.75501 fm (exact ERE)
Z_T_EXP = 1.0 / (1.0 - GAMMA_T * R_T_EXP)                 # 1.68484

A_S_EXP = -23.740          # fm (1S0 np scattering length)
GAMMA_S = 1.0 / A_S_EXP    # -0.042123 fm^-1
R_S_EXP = 2.770            # fm (1S0 np effective range)

B3_EXP = 8.4818            # MeV (triton 3H binding energy)
B4_EXP = 28.296            # MeV (4He binding energy)
A_ND_Q_EXP = 6.35          # fm (quartet nd scattering length)
A_ND_D_EXP = 0.65          # fm (doublet nd scattering length)
SIG_NP_EXP = 334.2         # mb (thermal np -> d gamma at v = 2200 m/s)
A_PP_C = -7.8196           # fm (Coulomb-modified pp scattering length)
R_PP_EXP = 2.794           # fm (pp effective range)

# Natural OPE scale for exponential FV systematic envelope
ALPHA_PI = (GA**2) * (MPI**2) / (16.0 * np.pi * (FPI**2))
OPE_FV_SCALE = (MN * ALPHA_PI) / HBARC  # fm^-1 (= 0.35277 fm^-1)
P_CUT_PHYS = 0.5 * MPI / HBARC          # t-channel OPE left-hand cut (0.35365 fm^-1)


# ============================================================================
# SECTION 1: Exact 3D Rest & Moving-Frame Luscher Zeta Function S^d(eta)
# ============================================================================
_U_GL, _W_GL = leggauss(48)
_U_GL = 0.5 * (_U_GL + 1.0)
_W_GL = 0.5 * _W_GL

def _build_grid(nmax):
    r = np.arange(-nmax, nmax + 1)
    gx, gy, gz = np.meshgrid(r, r, r, indexing='ij')
    return np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1).astype(float)

_N_GRID = _build_grid(6)
_M_FULL = _build_grid(7)
_M_NZ_MASK = np.sum(_M_FULL**2, axis=1) > 0
_M_NEG_PTS = _M_FULL[_M_NZ_MASK]
_M_NEG_NORM = np.sqrt(np.sum(_M_NEG_PTS**2, axis=1))

_M_EW_MASK = np.sum(_M_NEG_PTS**2, axis=1) <= 20.5
_M_EWALD = _M_NEG_PTS[_M_EW_MASK]
_M_EWALD_N2 = np.sum(_M_EWALD**2, axis=1)


def luscher_S(eta, d_vec=(0, 0, 0), alpha=1.0, omit_zero_pole=False):
    """
    Exact 3D moving-frame Luscher zeta function S^d(eta) and derivative S^d'(eta)
    via exponentially convergent Ewald/Poisson summation.
    For equal masses with total momentum P = (2*pi/L) d_vec, shift is s = d_vec / 2.
    """
    d_arr = np.asarray(d_vec, dtype=float)
    s_vec = 0.5 * d_arr
    r_vecs = _N_GRID - s_vec[None, :]
    r2 = np.sum(r_vecs**2, axis=1)

    if omit_zero_pole:
        # Remove the n=0 pole (-1/eta) at eta=0:
        # exp(-alpha*(0-eta))/(0-eta) + 1/eta = (1 - exp(alpha*eta))/eta -> -alpha - 0.5*alpha^2*eta
        nz = r2 > 1e-12
        diff = r2[nz] - eta
        e1 = np.exp(-alpha * diff)
        t1 = np.sum(e1 / diff) - alpha
        dt1 = np.sum(e1 * (1.0 / diff**2 + alpha / diff)) - 0.5 * (alpha**2)
    else:
        diff = r2 - eta
        e1 = np.exp(-alpha * diff)
        t1 = np.sum(e1 / diff)
        dt1 = np.sum(e1 * (1.0 / diff**2 + alpha / diff))

    # m = 0 term
    t = alpha * (_U_GL**2)
    x = eta * t
    integrand = np.where(
        np.abs(x) < 1e-12,
        eta * alpha * (1.0 + 0.5 * x + (x**2) / 6.0),
        np.expm1(x) / (_U_GL**2),
    )
    pref = 2.0 * (np.pi**1.5) / np.sqrt(alpha)
    t2 = pref * (np.sum(_W_GL * integrand) - 1.0)
    dt2 = 2.0 * (np.pi**1.5) * np.sqrt(alpha) * np.sum(_W_GL * np.exp(x))

    # m != 0 terms
    dot_md = np.round(_M_EWALD @ d_arr).astype(int)
    phases = np.where((dot_md & 1) == 0, 1.0, -1.0)
    arg = eta * t[None, :] - (np.pi**2) * _M_EWALD_N2[:, None] / t[None, :]
    val = np.where(arg > -700.0, np.exp(np.maximum(arg, -700.0)), 0.0)
    t3 = pref * np.sum(phases[:, None] * (val / (_U_GL[None, :]**2)) * _W_GL[None, :])
    dt3 = 2.0 * (np.pi**1.5) * np.sqrt(alpha) * np.sum(phases[:, None] * val * _W_GL[None, :])
    return t1 + t2 + t3, dt1 + dt2 + dt3


def luscher_S_neg_direct(eta, d_vec=(0, 0, 0)):
    """Exact direct exponential sum for eta = -kappa^2 < 0."""
    k = np.sqrt(-eta)
    d_arr = np.asarray(d_vec, dtype=float)
    dot_md = np.round(_M_NEG_PTS @ d_arr).astype(int)
    phases = np.where((dot_md & 1) == 0, 1.0, -1.0)
    arg = -2.0 * np.pi * _M_NEG_NORM * k
    exps = np.where(arg > -700.0, np.exp(np.maximum(arg, -700.0)), 0.0)
    S = -2.0 * (np.pi**2) * k + np.sum(phases * (np.pi / _M_NEG_NORM) * exps)
    dSdk = -2.0 * (np.pi**2) - np.sum(phases * 2.0 * (np.pi**2) * exps)
    dS = -dSdk / (2.0 * k)
    return S, dS


def run_section_1():
    print("=" * 78)
    print("SECTION 1: Exact 3D Luscher Zeta Function S^d(eta) & Kinematic Thresholds")
    print("=" * 78)

    # 1a. Verify alpha-independence to < 1e-11 for rest & boosted frames
    max_alpha_err = 0.0
    for d_vec in [(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1)]:
        for eta in [-0.45, 0.37, 1.15]:
            s05, ds05 = luscher_S(eta, d_vec, alpha=0.6)
            s10, ds10 = luscher_S(eta, d_vec, alpha=1.1)
            s18, ds18 = luscher_S(eta, d_vec, alpha=1.7)
            err = max(abs(s05 - s10), abs(s10 - s18), abs(ds05 - ds10), abs(ds10 - ds18))
            max_alpha_err = max(max_alpha_err, err)
    assert max_alpha_err < 1e-11, f"Ewald alpha-invariance failed: {max_alpha_err}"

    # 1b. Verify negative-eta analytical identity to < 1e-12
    max_neg_err = 0.0
    for d_vec in [(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1)]:
        for eta in [-0.8, -2.0]:
            s_ew, ds_ew = luscher_S(eta, d_vec, alpha=1.0)
            s_ex, ds_ex = luscher_S_neg_direct(eta, d_vec)
            max_neg_err = max(max_neg_err, abs(s_ew - s_ex), abs(ds_ew - ds_ex))
    assert max_neg_err < 1e-12, f"Negative-eta identity failed: {max_neg_err}"

    # 1c. Exact Luscher threshold constants I, J, c1, c2 (cross-checked at alpha=1.0 vs 1.5!)
    I_const, J_const = luscher_S(0.0, (0, 0, 0), alpha=1.0, omit_zero_pole=True)
    I_chk, J_chk = luscher_S(0.0, (0, 0, 0), alpha=1.5, omit_zero_pole=True)
    assert abs(I_const - I_chk) < 1e-13 and abs(J_const - J_chk) < 1e-13
    # Cross-check J_const = sum_{n != 0} 1/|n|^4 via direct spherical sum (|n| <= 25) + integral tail 4*pi/25.5
    r25 = np.arange(-25, 26)
    g1, g2, g3 = np.meshgrid(r25, r25, r25, indexing='ij')
    n2_big = (g1**2 + g2**2 + g3**2).ravel()
    sph = (n2_big > 0) & (n2_big <= 25**2)
    J_direct = np.sum(1.0 / (n2_big[sph].astype(float)**2)) + 4.0 * np.pi / 25.0
    assert abs(J_const - J_direct) < 2e-3
    c1 = I_const / np.pi
    c2 = c1**2 - J_const / (np.pi**2)
    assert abs(I_const - (-8.91363291758515)) < 1e-11
    assert abs(J_const - 16.53231595976167) < 1e-11
    assert abs(c1 - (-2.83729747948062)) < 1e-11
    assert abs(c2 - 6.37518316567492) < 1e-11

    print(f"Max Ewald alpha-invariance error (all frames & eta): {max_alpha_err:.2e}")
    print(f"Max negative-eta analytical identity error:          {max_neg_err:.2e}")
    print(f"Exact Luscher constants:")
    print(f"  I  = lim_(eta->0)[S(eta) + 1/eta] = {I_const:.12f}")
    print(f"  J  = sum_(n!=0) 1/|n|^4           = {J_const:.12f} (direct check ~ {J_direct:.5f})")
    print(f"  c1 = I / pi                       = {c1:.12f}")
    print(f"  c2 = c1^2 - J / pi^2              = {c2:.12f}")

    # 1d. Unitary zeros eta_0*(d), eta_1*(d), S'(eta*), and EFT left-hand-cut L_cut(d)
    print("\nUnitary-limit zeros S^d(eta*) = 0 and physical EFT left-hand-cut thresholds (p < m_pi/2):")
    print(f"{'d_vec':>10} {'pole0':>6} {'eta0*':>11} {'S\'(eta0*)':>10} {'L_cut0[fm]':>11} | {'eta1*':>10} {'S\'(eta1*)':>10} {'L_cut1[fm]':>11}")
    unitary_info = {}
    for d_vec, p0, p1 in [((0,0,0), 0.0, 1.0), ((0,0,1), 0.25, 1.25), ((0,1,1), 0.5, 1.5), ((1,1,1), 0.75, 1.75)]:
        e0 = optimize.brentq(lambda e: luscher_S(e, d_vec)[0], p0 - 0.8, p0 - 1e-5, xtol=1e-13)
        ds0 = luscher_S(e0, d_vec)[1]
        e1 = optimize.brentq(lambda e: luscher_S(e, d_vec)[0], p0 + 1e-5, p1 - 1e-5, xtol=1e-13)
        ds1 = luscher_S(e1, d_vec)[1]
        L_cut0 = (4.0 * np.pi / (MPI / HBARC)) * np.sqrt(max(e0, 0.0))
        L_cut1 = (4.0 * np.pi / (MPI / HBARC)) * np.sqrt(e1)
        unitary_info[d_vec] = (e0, ds0, L_cut0, e1, ds1, L_cut1)
        print(f"{str(d_vec):>10} {p0:6.2f} {e0:+11.7f} {ds0:10.4f} {L_cut0:11.3f} | {e1:+10.7f} {ds1:10.4f} {L_cut1:11.3f}")

    # Verify threshold expansion E_0(L) for small |a|/L against exact Luscher!
    a_test = 1.0  # fm, repulsive test
    L_test = 40.0  # a/L = 0.025
    eta_ex = optimize.brentq(lambda e: luscher_S(e, (0,0,0))[0] / (np.pi * L_test) + 1.0 / a_test, 1e-6, 0.5, xtol=1e-14)
    p2_ex = (2.0 * np.pi / L_test)**2 * eta_ex
    x = a_test / L_test
    # Exact expansion: p^2 = (4*pi*a/L^3) * [1 - c1*(a/L) + c2*(a/L)^2 + O((a/L)^3)] (recall c1 = -2.8373 < 0, so -c1 > 0!)
    p2_asym = (4.0 * np.pi * a_test / (L_test**3)) * (1.0 - c1 * x + c2 * (x**2))
    rel_err_thr = abs(p2_ex - p2_asym) / p2_ex
    assert rel_err_thr < 2e-4, f"Threshold expansion mismatch: {rel_err_thr}"
    print(f"Luscher 1/L threshold expansion check (a/L=0.025): rel err = {rel_err_thr:.2e} (O((a/L)^3))")
    return unitary_info


# ============================================================================
# SECTION 2: 2N Luscher Spectra, Exact Jacobian, Fisher Info, LECs & L*
# ============================================================================
def _free_poles(d_vec):
    r = np.arange(-3, 4)
    gx, gy, gz = np.meshgrid(r, r, r, indexing='ij')
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1) - 0.5 * np.asarray(d_vec)[None, :]
    return np.sort(np.unique(np.round(np.sum(pts**2, axis=1), 6)))

_POLE_CACHE = {d: _free_poles(d) for d in [(0,0,0), (0,0,1), (0,1,1), (1,1,1)]}


def solve_2n_level(L, inv_a, r0, d_vec=(0, 0, 0), level_idx=0, mn=MN, is_bound=False):
    """Solve exact Luscher condition for (E, eta, p2, D, dE/d(1/a), dE/dr0)."""
    pref_p2 = (2.0 * np.pi / L)**2
    poles = _POLE_CACHE[d_vec]

    def F(eta):
        S, _ = luscher_S(eta, d_vec)
        return S / (np.pi * L) + inv_a - 0.5 * r0 * pref_p2 * eta

    if level_idx == 0:
        hi = poles[0] - 1e-6
        if is_bound:
            gam = (1.0 - np.sqrt(max(1.0 - 2.0 * r0 * inv_a, 1e-12))) / r0 if r0 > 0 else inv_a
            eta_inf = -(gam * L / (2.0 * np.pi))**2
            kap_spur = (1.0 + np.sqrt(max(1.0 - 2.0 * r0 * inv_a, 1e-12))) / r0 if r0 > 0 else 1e6
            eta_spur = -(0.88 * kap_spur * L / (2.0 * np.pi))**2
            lo = max(eta_inf * 2.5 - 0.25, eta_spur)
            if F(lo) > 0:
                # Scan downward from hi to eta_spur to locate the negative minimum cleanly
                grid = np.linspace(hi - 1e-3, max(eta_spur, eta_inf * 4.0 - 0.5), 40)
                vals = [F(g) for g in grid]
                imin = int(np.argmin(vals))
                if vals[imin] >= 0:
                    raise RuntimeError(f"No physical bound root for L={L}, inv_a={inv_a}, r0={r0}")
                lo = grid[imin]
            eta = optimize.brentq(F, lo, hi, xtol=1e-13)
        else:
            # For unbound channels with r0 > 0, F(eta) reaches a minimum near eta_min ~ -(1/(r0))^2 * (L/(2*pi))^2
            # before turning back up toward the spurious ERE pole. Search strictly above the spurious pole!
            eta_floor = -(1.15 * L / (2.0 * np.pi * r0))**2 if r0 > 0 else -5.0
            eta_floor = min(eta_floor, poles[0] - 0.8)
            grid = np.linspace(hi - 1e-3, eta_floor, 60)
            lo = None
            for g in grid:
                if F(g) < 0.0:
                    lo = g
                    break
            if lo is None:
                # Fallback: find global minimum in [eta_floor, hi]
                vals = [F(g) for g in grid]
                imin = int(np.argmin(vals))
                if vals[imin] >= 0.0:
                    raise RuntimeError(f"ERE spurious-pole collision (no real root) at L={L}, d={d_vec}")
                lo = grid[imin]
            eta = optimize.brentq(F, lo, hi, xtol=1e-13)
    else:
        lo = poles[level_idx - 1] + 1e-6
        hi = poles[level_idx] - 1e-6
        eta = optimize.brentq(F, lo, hi, xtol=1e-13)

    S, dS = luscher_S(eta, d_vec)
    p2 = pref_p2 * eta
    E = (HBARC**2) * p2 / mn
    deta_dE = mn * (L**2) / (4.0 * (np.pi**2) * (HBARC**2))
    dp2_dE = mn / (HBARC**2)
    D = (dS / (np.pi * L)) * deta_dE - 0.5 * r0 * dp2_dE
    return E, eta, p2, D, -1.0 / D, 0.5 * p2 / D


def fisher_2n(levels_spec, inv_a, r0, sigma_E, mn=MN, is_bound=False, rho=0.0):
    """Exact 2x2 Fisher Information & covariance for theta = (1/a, r0)."""
    m = len(levels_spec)
    J = np.zeros((m, 2))
    Es = np.zeros(m)
    p2s = np.zeros(m)
    Ds = np.zeros(m)
    for i, (L, d_vec, lev) in enumerate(levels_spec):
        E, _, p2, D, d1, d2 = solve_2n_level(L, inv_a, r0, d_vec, lev, mn=mn, is_bound=(is_bound and lev == 0))
        J[i, 0] = d1
        J[i, 1] = d2
        Es[i] = E
        p2s[i] = p2
        Ds[i] = D
    sig = np.full(m, sigma_E) if np.isscalar(sigma_E) else np.asarray(sigma_E, dtype=float)
    corr = np.full((m, m), rho) + (1.0 - rho) * np.eye(m)
    Sigma_E = np.outer(sig, sig) * corr
    FIM = J.T @ np.linalg.inv(Sigma_E) @ J
    cov = np.linalg.inv(FIM)
    assert np.all(linalg.eigvalsh(cov) > 0), "Non-PD covariance matrix!"
    return cov, FIM, J, Es, p2s, Ds


def pds_lecs_and_cov(inv_as, rs, inv_at, rt, cov_s, cov_t, mu_fm=MPI/HBARC):
    """
    Map (a_s^-1, r_s, a_t^-1, r_t) and 2x2 covariances to PDS Pionless EFT LECs:
      V(p', p) = C0(mu) + 0.5 * C2(mu) * (p^2 + p'^2)
      C0(mu) = (4*pi / M_N) / (1/a - mu)           [MeV fm^3 via hbarc^2/M_N]
      C2(mu) = (2*pi / M_N) * r / (1/a - mu)^2     [MeV fm^5 via hbarc^2/M_N]
    and Wigner contact LECs CS = (C0s + 3*C0t)/4, CT = (C0t - C0s)/4.
    """
    def one_ch(inv_a, r, cov):
        denom = inv_a - mu_fm
        c0 = 4.0 * np.pi * H2M / denom          # MeV fm^3
        c2 = 2.0 * np.pi * H2M * r / (denom**2) # MeV fm^5
        # Jacobian d(C0, C2)/d(1/a, r)
        J = np.array([
            [-c0 / denom, 0.0],
            [-2.0 * c2 / denom, 2.0 * np.pi * H2M / (denom**2)],
        ])
        cov_c = J @ cov @ J.T
        return c0, c2, cov_c

    c0s, c2s, cov_cs = one_ch(inv_as, rs, cov_s)
    c0t, c2t, cov_ct = one_ch(inv_at, rt, cov_t)
    CS = 0.25 * (c0s + 3.0 * c0t)
    CT = 0.25 * (c0t - c0s)
    sig_CS = 0.25 * np.sqrt(cov_cs[0, 0] + 9.0 * cov_ct[0, 0])
    sig_CT = 0.25 * np.sqrt(cov_ct[0, 0] + cov_cs[0, 0])
    return dict(
        C0s=c0s, sig_C0s=np.sqrt(cov_cs[0,0]),
        C2s=c2s, sig_C2s=np.sqrt(cov_cs[1,1]),
        C0t=c0t, sig_C0t=np.sqrt(cov_ct[0,0]),
        C2t=c2t, sig_C2t=np.sqrt(cov_ct[1,1]),
        CS=CS, sig_CS=sig_CS,
        CT=CT, sig_CT=sig_CT,
    )


def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: 2N Luscher Spectra, Near-Unitarity Amplification, Fisher Info & L*")
    print("=" * 78)

    # 2a. Finite-difference verification of exact Luscher Jacobian (< 1e-8)
    eps = 1e-6
    for ch, inv_a, r0, ib in [("1S0", 1.0/A_S_EXP, R_S_EXP, False), ("3S1", 1.0/A_T_EXP, R_T_EXP, True)]:
        for d_vec in [(0,0,0), (0,0,1)]:
            E0, _, _, _, d1, d2 = solve_2n_level(10.0, inv_a, r0, d_vec, 0, is_bound=ib)
            d1_fd = (solve_2n_level(10.0, inv_a+eps, r0, d_vec, 0, is_bound=ib)[0]
                     - solve_2n_level(10.0, inv_a-eps, r0, d_vec, 0, is_bound=ib)[0]) / (2*eps)
            d2_fd = (solve_2n_level(10.0, inv_a, r0+eps, d_vec, 0, is_bound=ib)[0]
                     - solve_2n_level(10.0, inv_a, r0-eps, d_vec, 0, is_bound=ib)[0]) / (2*eps)
            assert abs(d1 - d1_fd) / abs(d1) < 1e-8
            assert abs(d2 - d2_fd) / max(abs(d2), 1e-12) < 1e-7
    print("Exact Luscher Jacobian verified against finite differences (< 1e-8 relative error).")

    # Check relativistic kinematic correction at p = m_pi/2
    p_cut_MeV = 0.5 * MPI
    dE_rel_cut = (2.0 * np.sqrt(MN**2 + p_cut_MeV**2) - 2.0 * MN) - (p_cut_MeV**2) / MN
    print(f"Relativistic kinematic correction at p = m_pi/2 ({p_cut_MeV:.2f} MeV): {dE_rel_cut*1000:.3f} keV")
    print(f"OPE exponential FV systematic scale: alpha_pi = {ALPHA_PI:.5f}, M_N*alpha_pi/hbarc = {OPE_FV_SCALE:.5f} fm^-1")

    # 2b. Physical 1S0 and 3S1 across L in [6, 20] fm (Strategy I vs Strategy II)
    # Strategy I: Rest E0 + E1 in single box L
    # Strategy II (1S0): 4 boosted ground states d=(0,0,0),(0,0,1),(0,1,1),(1,1,1)
    # Strategy II (3S1): 4 boosted bound states + boosted scattering state d=(0,0,1), lev=1 (check p/p_cut!)
    sigma_ref = 0.10  # 100 keV reference
    print(f"\n--- Physical 1S0 Channel (a_s={A_S_EXP} fm, r_s={R_S_EXP} fm) at sigma_E = {sigma_ref:.2f} MeV ---")
    print(f"{'L[fm]':>5} | {'E0[MeV]':>8} {'E1[MeV]':>8} {'p1/pcut':>7} {'p_S2/pc':>7} | {'S1:da/a':>8} {'S1:dr/r':>8} | {'S2:da/a':>8} {'S2:dr/r':>8} | {'FV/inva':>8}")
    s2_cov_1S0 = {}
    s1_cov_1S0 = {}
    for L in [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0]:
        spec1 = [(L, (0,0,0), 0), (L, (0,0,0), 1)]
        spec2 = [(L, (0,0,0), 0), (L, (0,0,1), 0), (L, (0,1,1), 0), (L, (1,1,1), 0)]
        c1, _, _, E1, p2_1, _ = fisher_2n(spec1, 1.0/A_S_EXP, R_S_EXP, sigma_ref, is_bound=False)
        c2, _, _, E2, p2_2, _ = fisher_2n(spec2, 1.0/A_S_EXP, R_S_EXP, sigma_ref, is_bound=False)
        s1_cov_1S0[L] = c1
        s2_cov_1S0[L] = c2
        p1_rat = np.sqrt(max(p2_1[1], 0.0)) / P_CUT_PHYS
        p2_rat = np.sqrt(max(np.max(p2_2), 0.0)) / P_CUT_PHYS
        fv_rel = OPE_FV_SCALE * np.exp(-(MPI / HBARC) * L) * abs(A_S_EXP)
        print(f"{L:5.1f} | {E1[0]:+8.3f} {E1[1]:+8.3f} {p1_rat:7.2f} {p2_rat:7.2f} | "
              f"{100*np.sqrt(c1[0,0])*abs(A_S_EXP):7.2f}% {100*np.sqrt(c1[1,1])/R_S_EXP:7.2f}% | "
              f"{100*np.sqrt(c2[0,0])*abs(A_S_EXP):7.2f}% {100*np.sqrt(c2[1,1])/R_S_EXP:7.2f}% | {100*fv_rel:7.2f}%")

    print(f"\n--- Physical 3S1 Channel (B_d={BD_EXP} MeV, a_t={A_T_EXP} fm, r_t={R_T_EXP:.4f} fm) at sigma_E = {sigma_ref:.2f} MeV ---")
    print(f"{'L[fm]':>5} | {'E0[MeV]':>8} {'E1[MeV]':>8} {'p1/pcut':>7} {'p_S2/pc':>7} | {'S1:da/a':>8} {'S1:dr/r':>8} | {'S2:da/a':>8} {'S2:dr/r':>8} | {'FV/inva':>8}")
    s2_cov_3S1 = {}
    s1_cov_3S1 = {}
    for L in [6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0]:
        spec1 = [(L, (0,0,0), 0), (L, (0,0,0), 1)]
        # For 3S1, boosted ground states are all bound deuterons with different FV shifts (+6, +2, -2, -6),
        # plus lowest scattering state E1 (rest) gives the clean momentum lever arm!
        spec2 = [(L, (0,0,0), 0), (L, (0,0,1), 0), (L, (0,1,1), 0), (L, (1,1,1), 0), (L, (0,0,0), 1)]
        c1, _, _, E1, p2_1, _ = fisher_2n(spec1, 1.0/A_T_EXP, R_T_EXP, sigma_ref, is_bound=True)
        c2, _, _, E2, p2_2, _ = fisher_2n(spec2, 1.0/A_T_EXP, R_T_EXP, sigma_ref, is_bound=True)
        s1_cov_3S1[L] = c1
        s2_cov_3S1[L] = c2
        p1_rat = np.sqrt(max(p2_1[1], 0.0)) / P_CUT_PHYS
        p2_rat = np.sqrt(max(np.max(p2_2), 0.0)) / P_CUT_PHYS
        fv_rel = OPE_FV_SCALE * np.exp(-(MPI / HBARC) * L) * abs(A_T_EXP)
        print(f"{L:5.1f} | {E1[0]:+8.3f} {E1[1]:+8.3f} {p1_rat:7.2f} {p2_rat:7.2f} | "
              f"{100*np.sqrt(c1[0,0])*abs(A_T_EXP):7.2f}% {100*np.sqrt(c1[1,1])/R_T_EXP:7.2f}% | "
              f"{100*np.sqrt(c2[0,0])*abs(A_T_EXP):7.2f}% {100*np.sqrt(c2[1,1])/R_T_EXP:7.2f}% | {100*fv_rel:7.2f}%")

    # 2c. Strategy III (Multi-volume rest ground states L in {8, 10, 12} fm) & Correlated errors (rho = 0, 0.5, 0.8)
    print("\n--- Strategy III (Multi-volume ground states L = 8, 10, 12 fm) & Correlated Errors (L=10 fm, sigma_E=0.10 MeV) ---")
    c3_s, _, _, _, _, _ = fisher_2n([(8,(0,0,0),0), (10,(0,0,0),0), (12,(0,0,0),0)], 1.0/A_S_EXP, R_S_EXP, sigma_ref, is_bound=False)
    c3_t, _, _, _, _, _ = fisher_2n([(8,(0,0,0),0), (10,(0,0,0),0), (12,(0,0,0),0)], 1.0/A_T_EXP, R_T_EXP, sigma_ref, is_bound=True)
    print(f"Strategy III (ground states L=8,10,12 fm, all p < p_cut):")
    print(f"  1S0: sig(a_s)/|a_s| = {100*np.sqrt(c3_s[0,0])*abs(A_S_EXP):.2f}%, sig(r_s)/r_s = {100*np.sqrt(c3_s[1,1])/R_S_EXP:.2f}%")
    print(f"  3S1: sig(a_t)/a_t   = {100*np.sqrt(c3_t[0,0])*abs(A_T_EXP):.2f}%, sig(r_t)/r_t = {100*np.sqrt(c3_t[1,1])/R_T_EXP:.2f}%")
    print("Correlated energy-level error effect (Strategy II, L=10 fm, sigma_E=0.10 MeV):")
    for rho in [0.0, 0.5, 0.8]:
        cs_r, _, _, _, _, _ = fisher_2n([(10,(0,0,0),0),(10,(0,0,1),0),(10,(0,1,1),0),(10,(1,1,1),0)], 1.0/A_S_EXP, R_S_EXP, sigma_ref, is_bound=False, rho=rho)
        ct_r, _, _, _, _, _ = fisher_2n([(10,(0,0,0),0),(10,(0,0,1),0),(10,(0,1,1),0),(10,(1,1,1),0),(10,(0,0,0),1)], 1.0/A_T_EXP, R_T_EXP, sigma_ref, is_bound=True, rho=rho)
        print(f"  rho={rho:.1f}: 1S0 da/a={100*np.sqrt(cs_r[0,0])*abs(A_S_EXP):5.2f}%, dr/r={100*np.sqrt(cs_r[1,1])/R_S_EXP:5.2f}% | "
              f"3S1 da/a={100*np.sqrt(ct_r[0,0])*abs(A_T_EXP):5.2f}%, dr/r={100*np.sqrt(ct_r[1,1])/R_T_EXP:5.2f}%")

    # 2d. Optimal box-size window L*(sigma_E) minimizing total quadrature error (stat + OPE exp FV)
    print("\n--- Optimal Box-Size Window L* for 1S0 (Strategy II, minimizing total error in 1/a_s) ---")
    print(f"{'sig_E[MeV]':>10} | {'c_pi=0.5: L*[fm] (tot%)':>24} | {'c_pi=1.0: L*[fm] (tot%)':>24} | {'c_pi=2.0: L*[fm] (tot%)':>24}")
    L_grid = np.linspace(6.0, 18.0, 241)
    # Precompute unit-sigma_E stat error of 1/a_s on L_grid
    stat_unit_s2 = np.zeros_like(L_grid)
    for idx, L in enumerate(L_grid):
        c_u, _, _, _, _, _ = fisher_2n([(L,(0,0,0),0),(L,(0,0,1),0),(L,(0,1,1),0),(L,(1,1,1),0)], 1.0/A_S_EXP, R_S_EXP, 1.0, is_bound=False)
        stat_unit_s2[idx] = np.sqrt(c_u[0, 0])
    for sigE in [0.005, 0.01, 0.02, 0.05, 0.10, 0.50]:
        parts = []
        for c_pi in [0.5, 1.0, 2.0]:
            fv_err = c_pi * OPE_FV_SCALE * np.exp(-(MPI / HBARC) * L_grid)
            tot_err = np.sqrt((sigE * stat_unit_s2)**2 + fv_err**2) * abs(A_S_EXP)
            imin = int(np.argmin(tot_err))
            parts.append(f"L*={L_grid[imin]:5.2f} ({100*tot_err[imin]:6.2f}%)")
        print(f"{sigE:10.3f} | {parts[0]:>24} | {parts[1]:>24} | {parts[2]:>24}")

    # 2e. PDS Pionless EFT LECs (mu = m_pi) & Wigner (CS, CT) at L=10 fm, sigma_E=0.10 MeV (Strategy II)
    lecs = pds_lecs_and_cov(1.0/A_S_EXP, R_S_EXP, 1.0/A_T_EXP, R_T_EXP, s2_cov_1S0[10.0], s2_cov_3S1[10.0], mu_fm=MPI/HBARC)
    print("\n--- PDS Pionless EFT LECs (mu = m_pi = 139.57 MeV) & Lattice Uncertainties (S2, L=10 fm, sig_E=0.10 MeV) ---")
    print(f"  C0^(s) = {lecs['C0s']:+9.3f} +/- {lecs['sig_C0s']:6.3f} MeV fm^3 ({100*lecs['sig_C0s']/abs(lecs['C0s']):.2f}%)")
    print(f"  C0^(t) = {lecs['C0t']:+9.3f} +/- {lecs['sig_C0t']:6.3f} MeV fm^3 ({100*lecs['sig_C0t']/abs(lecs['C0t']):.2f}%)")
    print(f"  C2^(s) = {lecs['C2s']:+9.3f} +/- {lecs['sig_C2s']:6.3f} MeV fm^5 ({100*lecs['sig_C2s']/abs(lecs['C2s']):.2f}%)")
    print(f"  C2^(t) = {lecs['C2t']:+9.3f} +/- {lecs['sig_C2t']:6.3f} MeV fm^5 ({100*lecs['sig_C2t']/abs(lecs['C2t']):.2f}%)")
    print(f"  C_S    = {lecs['CS']:+9.3f} +/- {lecs['sig_CS']:6.3f} MeV fm^3 ({100*lecs['sig_CS']/abs(lecs['CS']):.2f}%)")
    print(f"  C_T    = {lecs['CT']:+9.3f} +/- {lecs['sig_CT']:6.3f} MeV fm^3 ({100*lecs['sig_CT']/abs(lecs['CT']):.2f}%, |C_T/C_S|={abs(lecs['CT']/lecs['CS']):.3f})")

    # 2f. Parametric heavier pion-mass regimes (explicitly labeled synthetic benchmark regimes!)
    print("\n--- Parametric Heavy-Pion Regimes (Synthetic Sensitivity Benchmarks, Strategy I/II at sigma_E=0.10 MeV) ---")
    # Compute 1/a from B_2 and r_0 via 1/a = gamma - 0.5*r0*gamma^2
    heavy_cases = [
        ("H1-bound (m_pi=300, B_t=8 MeV)",   300.0, 1050.0, True,  8.0,  None, 1.20, 6.0),
        ("H1-bound (m_pi=300, B_s=3 MeV)",   300.0, 1050.0, True,  3.0,  None, 1.20, 6.0),
        ("H1-unbound (m_pi=300, a_s=-4 fm)", 300.0, 1050.0, False, None, -4.0, 1.20, 6.0),
        ("H2-deep (m_pi=450, B_t=15 MeV)",   450.0, 1200.0, True, 15.0,  None, 1.00, 4.5),
        ("H2-deep (m_pi=450, B_s=10 MeV)",   450.0, 1200.0, True, 10.0,  None, 1.00, 4.5),
    ]
    print(f"{'Regime':>34} {'L[fm]':>5} {'m_pi*L':>6} {'E0[MeV]':>8} {'E1[MeV]':>8} {'da/a(S1)':>9} {'dr/r(S1)':>9} {'sigE_5%a[MeV]':>14}")
    for label, mpi_h, mn_h, is_b, B_h, a_h, r_h, L_h in heavy_cases:
        if is_b:
            gam_h = np.sqrt(mn_h * B_h) / HBARC
            inv_a_h = gam_h - 0.5 * r_h * (gam_h**2)
            a_val = 1.0 / inv_a_h
        else:
            a_val = a_h
            inv_a_h = 1.0 / a_val
        c_h, _, _, E_h, _, _ = fisher_2n([(L_h,(0,0,0),0), (L_h,(0,0,0),1)], inv_a_h, r_h, sigma_ref, mn=mn_h, is_bound=is_b)
        rel_a = np.sqrt(c_h[0, 0]) * abs(a_val)
        rel_r = np.sqrt(c_h[1, 1]) / r_h
        sigE_5a = sigma_ref * (0.05 / rel_a)
        print(f"{label:>34} {L_h:5.1f} {mpi_h*L_h/HBARC:6.2f} {E_h[0]:+8.3f} {E_h[1]:+8.3f} {100*rel_a:8.2f}% {100*rel_r:8.2f}% {sigE_5a:14.4f}")

    return s1_cov_1S0, s2_cov_1S0, s1_cov_3S1, s2_cov_3S1


# ============================================================================
# SECTION 3: Exact 3N STM Integral Equations (Quartet & Doublet, LO & NLO)
# ============================================================================
def K_stm(p, q, M_E):
    p = np.asarray(p, dtype=float)
    q = np.asarray(q, dtype=float)
    base = p**2 + q**2 - M_E
    pq = p * q
    x = pq / base
    safe_pq = np.where(np.abs(pq) < 1e-12, 1.0, pq)
    ratio = (base + pq) / (base - pq)
    small = (1.0 / base) * (1.0 + (x**2) / 3.0 + (x**4) / 5.0)
    large = (0.5 / safe_pq) * np.log(np.where(np.abs(pq) < 1e-12, 1.0, ratio))
    return np.where(np.abs(x) < 1e-4, small, large)


def make_stm_grid(Lambda, N=180, scale=0.35):
    x, w = leggauss(N)
    u = 0.5 * (x + 1.0)
    wu = 0.5 * w
    tmax = np.arctan(Lambda / scale)
    th = u * tmax
    q = scale * np.tan(th)
    dq = scale * tmax / (np.cos(th)**2) * wu
    return q, dq


def solve_quartet_stm(gt=GAMMA_T, rt=R_T_EXP, Lambda=80.0, N=180):
    """Exact quartet (3/2+) nd scattering length at LO, strict NLO (O(r_t)), strict NNLO (O(r_t^2))."""
    q, dq = make_stm_grid(Lambda, N=N, scale=gt)
    M_E = -gt**2
    Kmat = K_stm(q[:, None], q[None, :], M_E)
    K0 = K_stm(0.0, q, M_E)
    K00 = float(K_stm(0.0, 0.0, M_E))
    kap = np.sqrt(0.75 * q**2 + gt**2)
    D0 = 1.0 / (-gt + kap)
    D1 = 0.5 * (kap + gt) * D0
    D2 = ((0.5 * (kap + gt))**2) * D0

    w0 = (2.0 / np.pi) * (q**2) * D0 * dq
    w1 = (2.0 / np.pi) * (q**2) * D1 * dq
    w2 = (2.0 / np.pi) * (q**2) * D2 * dq
    A = np.eye(N) + Kmat * w0[None, :]

    b0 = (8.0 / 3.0) * gt * K0
    a0_vec = np.linalg.solve(A, b0)
    a_LO = (8.0 / 3.0) * gt * K00 - np.dot(K0 * w0, a0_vec)

    rhs1 = gt * b0 - Kmat @ (w1 * a0_vec)
    a1_vec = np.linalg.solve(A, rhs1)
    a1_0 = gt * (8.0 / 3.0) * gt * K00 - np.dot(K0 * w1, a0_vec) - np.dot(K0 * w0, a1_vec)

    rhs2 = (gt**2) * b0 - Kmat @ (w1 * a1_vec) - Kmat @ (w2 * a0_vec)
    a2_vec = np.linalg.solve(A, rhs2)
    a2_0 = ((gt**2) * (8.0 / 3.0) * gt * K00
            - np.dot(K0 * w2, a0_vec) - np.dot(K0 * w1, a1_vec) - np.dot(K0 * w0, a2_vec))

    a_NLO = a_LO + rt * a1_0
    a_NNLO = a_NLO + (rt**2) * a2_0
    return a_LO, a_NLO, a_NNLO


def solve_doublet_stm(Lambda, B3=B3_EXP, N=180, gt=GAMMA_T, gs=GAMMA_S, rt=R_T_EXP, rs=R_S_EXP):
    """Exact doublet (1/2+) STM at LO & strict perturbative NLO matching B3."""
    q, dq = make_stm_grid(Lambda, N=N, scale=0.35)
    # 1. Bound state at M_E = -MN*B3/HBARC^2
    ME_B = -MN * B3 / (HBARC**2)
    K_B = K_stm(q[:, None], q[None, :], ME_B)
    kap_B = np.sqrt(0.75 * q**2 - ME_B)
    Dt0_B = 1.0 / (-gt + kap_B)
    Ds0_B = 1.0 / (-gs + kap_B)
    Dt1_B = 0.5 * rt * (kap_B + gt) * Dt0_B
    Ds1_B = 0.5 * rs * (kap_B**2) * (Ds0_B**2)

    wt0_B = (q**2) * Dt0_B * dq / np.pi
    ws0_B = (q**2) * Ds0_B * dq / np.pi
    wt1_B = (q**2) * Dt1_B * dq / np.pi
    ws1_B = (q**2) * Ds1_B * dq / np.pi

    M0_B = np.zeros((2*N, 2*N))
    M0_B[:N, :N] = K_B * wt0_B[None, :]
    M0_B[:N, N:] = 3.0 * K_B * ws0_B[None, :]
    M0_B[N:, :N] = 3.0 * K_B * wt0_B[None, :]
    M0_B[N:, N:] = K_B * ws0_B[None, :]

    u = np.ones(2*N)
    w0_B = np.concatenate([wt0_B, ws0_B])
    w1_B = np.concatenate([wt1_B, ws1_B])
    v0 = np.linalg.solve(np.eye(2*N) - M0_B, u)
    h0 = 1.0 / np.dot(w0_B, v0)
    H0_LO = 0.5 * (Lambda**2) * h0
    l0 = w0_B * v0  # exact left eigenvector

    M1_B = np.zeros((2*N, 2*N))
    M1_B[:N, :N] = K_B * wt1_B[None, :]
    M1_B[:N, N:] = 3.0 * K_B * ws1_B[None, :]
    M1_B[N:, :N] = 3.0 * K_B * wt1_B[None, :]
    M1_B[N:, N:] = K_B * ws1_B[None, :]
    dA_no_h1 = M1_B + h0 * np.outer(u, w1_B)
    h1 = -(l0 @ dA_no_h1 @ v0) / ((l0 @ u) * (w0_B @ v0))
    H0_NLO = 0.5 * (Lambda**2) * h1

    # 2. Doublet scattering at M_E = -gt^2
    ME_0 = -gt**2
    K_0 = K_stm(q[:, None], q[None, :], ME_0)
    K0_vec = K_stm(0.0, q, ME_0)
    K00 = float(K_stm(0.0, 0.0, ME_0))
    kap_0 = np.sqrt(0.75 * q**2 - ME_0)
    Dt0_0 = 1.0 / (-gt + kap_0)
    Ds0_0 = 1.0 / (-gs + kap_0)
    Dt1_0 = 0.5 * rt * (kap_0 + gt) * Dt0_0
    Ds1_0 = 0.5 * rs * (kap_0**2) * (Ds0_0**2)

    wt0 = (q**2) * Dt0_0 * dq / np.pi
    ws0 = (q**2) * Ds0_0 * dq / np.pi
    wt1 = (q**2) * Dt1_0 * dq / np.pi
    ws1 = (q**2) * Ds1_0 * dq / np.pi

    def build_M(Km, h_val, wt, ws):
        M = np.zeros((2*N, 2*N))
        M[:N, :N] = (Km + h_val) * wt[None, :]
        M[:N, N:] = (3.0 * Km + h_val) * ws[None, :]
        M[N:, :N] = (3.0 * Km + h_val) * wt[None, :]
        M[N:, N:] = (Km + h_val) * ws[None, :]
        return M

    A_0 = np.eye(2*N) - build_M(K_0, h0, wt0, ws0)
    rhs0 = np.zeros(2*N)
    rhs0[:N] = -(4.0 / 3.0) * gt * (K0_vec + h0)
    rhs0[N:] = -(4.0 / 3.0) * gt * (3.0 * K0_vec + h0)
    t0 = np.linalg.solve(A_0, rhs0)

    row0_t = (K0_vec + h0) * wt0
    row0_s = (3.0 * K0_vec + h0) * ws0
    a_LO = -(4.0 / 3.0) * gt * (K00 + h0) + np.dot(row0_t, t0[:N]) + np.dot(row0_s, t0[N:])

    rhs1 = np.zeros(2*N)
    rhs1[:N] = -(4.0 / 3.0) * gt * (gt * rt * (K0_vec + h0) + h1)
    rhs1[N:] = -(4.0 / 3.0) * gt * (gt * rt * (3.0 * K0_vec + h0) + h1)
    M1_0 = build_M(K_0, h0, wt1, ws1) + h1 * np.outer(u, np.concatenate([wt0, ws0]))
    t1 = np.linalg.solve(A_0, rhs1 + M1_0 @ t0)
    a_NLO = (
        a_LO
        - (4.0 / 3.0) * gt * (gt * rt * (K00 + h0) + h1)
        + np.dot((K0_vec + h0) * wt1 + h1 * wt0, t0[:N])
        + np.dot((3.0 * K0_vec + h0) * ws1 + h1 * ws0, t0[N:])
        + np.dot(row0_t, t1[:N])
        + np.dot(row0_s, t1[N:])
    )
    return a_LO, a_NLO, H0_LO, H0_NLO


def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: Exact 3N STM Equations, Efimov Limit Cycle & Phillips Line")
    print("=" * 78)

    # 3a. Exact Danilov-Efimov transcendental root s0
    s0_exact = optimize.brentq(lambda s: (8.0 / np.sqrt(3.0)) * np.sinh(np.pi * s / 6.0) / (s * np.cosh(np.pi * s / 2.0)) - 1.0, 0.5, 1.5, xtol=1e-14)
    efimov_ratio_exact = np.exp(np.pi / s0_exact)
    print(f"Exact Efimov transcendental exponent: s0 = {s0_exact:.10f}, exp(pi/s0) = {efimov_ratio_exact:.8f}")

    # 3b. Quartet channel (parameter-free check) + sensitivities
    aq_LO, aq_NLO, aq_NNLO = solve_quartet_stm()
    assert abs(aq_LO - 5.0908) < 0.002
    assert abs(aq_NLO - 6.0624) < 0.002
    assert abs(aq_NNLO - 6.2673) < 0.002
    eps = 1e-4
    daq_dgt = (solve_quartet_stm(gt=GAMMA_T+eps)[1] - solve_quartet_stm(gt=GAMMA_T-eps)[1]) / (2*eps)
    daq_drt = (solve_quartet_stm(rt=R_T_EXP+eps)[1] - solve_quartet_stm(rt=R_T_EXP-eps)[1]) / (2*eps)
    print(f"\nQuartet (J^pi = 3/2+) parameter-free predictions (exp: {A_ND_Q_EXP} fm):")
    print(f"  LO   = {aq_LO:.5f} fm  (shift vs exp: {aq_LO - A_ND_Q_EXP:+.3f} fm)")
    print(f"  NLO  = {aq_NLO:.5f} fm  (shift vs exp: {aq_NLO - A_ND_Q_EXP:+.3f} fm)")
    print(f"  NNLO = {aq_NNLO:.5f} fm  (shift vs exp: {aq_NNLO - A_ND_Q_EXP:+.3f} fm)")
    print(f"  NLO sensitivities: da_q/d(gamma_t) = {daq_dgt:+.4f} fm^2, da_q/dr_t = {daq_drt:+.4f}")

    # 3c. Doublet channel RG invariance across Lambda = 400..32000 MeV
    print(f"\nDoublet (J^pi = 1/2+) RG invariance (matched to B(3H) = {B3_EXP} MeV):")
    print(f"{'Lam[MeV]':>10} {'H0_LO':>10} {'H0_NLO_sh':>11} {'a1/2(LO)[fm]':>13} {'a1/2(NLO)[fm]':>14}")
    ad_lo_vals, ad_nlo_vals = [], []
    for Lam_MeV in [400.0, 800.0, 1500.0, 4000.0, 8000.0, 16000.0, 32000.0]:
        Lam = Lam_MeV / HBARC
        a_lo, a_nlo, h0, h1 = solve_doublet_stm(Lam, N=180)
        if Lam_MeV >= 4000.0:
            ad_lo_vals.append(a_lo)
            ad_nlo_vals.append(a_nlo)
        print(f"{Lam_MeV:10.1f} {h0:+10.4f} {h1:+11.2f} {a_lo:13.6f} {a_nlo:14.6f}")
    assert max(ad_lo_vals) - min(ad_lo_vals) < 0.005, "LO doublet RG invariance failed!"
    assert max(ad_nlo_vals) - min(ad_nlo_vals) < 0.03, "NLO doublet RG invariance failed!"

    # 3d. Numerical Efimov limit-cycle period verification (consecutive zeros of H0(Lambda) at high Lambda)
    def H0_of_Lam(Lam):
        q, dq = make_stm_grid(Lam, N=150, scale=0.35)
        ME_B = -MN * B3_EXP / (HBARC**2)
        K_B = K_stm(q[:, None], q[None, :], ME_B)
        kap = np.sqrt(0.75 * q**2 - ME_B)
        wt = (q**2 / (-GAMMA_T + kap)) * dq / np.pi
        ws = (q**2 / (-GAMMA_S + kap)) * dq / np.pi
        N = len(q)
        M = np.zeros((2*N, 2*N))
        M[:N, :N] = K_B * wt[None, :]; M[:N, N:] = 3.0 * K_B * ws[None, :]
        M[N:, :N] = 3.0 * K_B * wt[None, :]; M[N:, N:] = K_B * ws[None, :]
        v = np.linalg.solve(np.eye(2*N) - M, np.ones(2*N))
        return 0.5 * (Lam**2) / np.dot(np.concatenate([wt, ws]), v)

    z1 = optimize.brentq(H0_of_Lam, 35.0, 55.0, xtol=1e-6)
    z2 = optimize.brentq(H0_of_Lam, 800.0, 1200.0, xtol=1e-4)
    ratio_num = z2 / z1
    s0_num = np.pi / np.log(ratio_num)
    assert abs(ratio_num - efimov_ratio_exact) / efimov_ratio_exact < 0.005
    print(f"\nEfimov limit-cycle zeros of H0(Lambda): Lam_1 = {z1:.4f} fm^-1, Lam_2 = {z2:.4f} fm^-1")
    print(f"  Measured ratio Lam_2/Lam_1 = {ratio_num:.5f} (exact exp(pi/s0) = {efimov_ratio_exact:.5f}, rel err = {abs(ratio_num/efimov_ratio_exact - 1):.2e})")
    print(f"  Extracted s0               = {s0_num:.6f} (exact = {s0_exact:.6f})")

    # 3e. Exact Phillips line & RG-invariant observable Jacobian at Lam = 16000 MeV (asymptotic!)
    Lam_ref = 16000.0 / HBARC
    print(f"\nExact Phillips Line (Lam = 16000 MeV):")
    print(f"{'B(3H)[MeV]':>11} {'a1/2(LO)[fm]':>14} {'a1/2(NLO)[fm]':>14}")
    for B_val in [7.0, 7.5, 8.0, 8.4818, 9.0, 9.5, 10.0]:
        al, an, _, _ = solve_doublet_stm(Lam_ref, B3=B_val, N=180)
        print(f"{B_val:11.4f} {al:14.5f} {an:14.5f}")

    B3_at_065_LO = optimize.brentq(lambda B: solve_doublet_stm(Lam_ref, B3=B, N=180)[0] - A_ND_D_EXP, 6.0, 11.0)
    B3_at_065_NLO = optimize.brentq(lambda B: solve_doublet_stm(Lam_ref, B3=B, N=180)[1] - A_ND_D_EXP, 6.0, 11.0)
    print(f"Fixing a_nd^(1/2) = {A_ND_D_EXP} fm => B(3H)_LO = {B3_at_065_LO:.4f} MeV, B(3H)_NLO = {B3_at_065_NLO:.4f} MeV (exp: {B3_EXP} MeV)")

    # RG-invariant Jacobian of a_nd^(1/2) wrt (B3, gamma_t, gamma_s=1/a_s, r_t, r_s) at NLO (and LO)
    a_lo0, a_nlo0, _, _ = solve_doublet_stm(Lam_ref, B3=B3_EXP, N=180)
    eB = 0.02; eg = 0.001; er = 0.02
    da_dB_lo = (solve_doublet_stm(Lam_ref, B3=B3_EXP+eB, N=180)[0] - solve_doublet_stm(Lam_ref, B3=B3_EXP-eB, N=180)[0]) / (2*eB)
    da_dB_nlo = (solve_doublet_stm(Lam_ref, B3=B3_EXP+eB, N=180)[1] - solve_doublet_stm(Lam_ref, B3=B3_EXP-eB, N=180)[1]) / (2*eB)
    da_dgt_nlo = (solve_doublet_stm(Lam_ref, gt=GAMMA_T+eg, N=180)[1] - solve_doublet_stm(Lam_ref, gt=GAMMA_T-eg, N=180)[1]) / (2*eg)
    da_dgs_nlo = (solve_doublet_stm(Lam_ref, gs=GAMMA_S+eg, N=180)[1] - solve_doublet_stm(Lam_ref, gs=GAMMA_S-eg, N=180)[1]) / (2*eg)
    da_drt_nlo = (solve_doublet_stm(Lam_ref, rt=R_T_EXP+er, N=180)[1] - solve_doublet_stm(Lam_ref, rt=R_T_EXP-er, N=180)[1]) / (2*er)
    da_drs_nlo = (solve_doublet_stm(Lam_ref, rs=R_S_EXP+er, N=180)[1] - solve_doublet_stm(Lam_ref, rs=R_S_EXP-er, N=180)[1]) / (2*er)

    # Also compute cutoff-dependent dB3/dH0 at Lam = 800 MeV (showing how H0 controls B3)
    Lam800 = 800.0 / HBARC
    _, _, H0_p, _ = solve_doublet_stm(Lam800, B3=B3_EXP+eB, N=160)
    _, _, H0_m, _ = solve_doublet_stm(Lam800, B3=B3_EXP-eB, N=160)
    dB3_dH0_800 = (2 * eB) / (H0_p - H0_m)

    print(f"\nPhillips slope dB(3H)/da_nd^(1/2): LO = {1.0/da_dB_lo:+.4f} MeV/fm, NLO = {1.0/da_dB_nlo:+.4f} MeV/fm")
    print(f"RG-invariant NLO Jacobian of a_nd^(1/2) (at fixed B3, Lam=16000 MeV):")
    print(f"  da/dB3      = {da_dB_nlo:+.5f} fm/MeV")
    print(f"  da/dgamma_t = {da_dgt_nlo:+.5f} fm^2")
    print(f"  da/d(1/a_s) = {da_dgs_nlo:+.5f} fm^2")
    print(f"  da/dr_t     = {da_drt_nlo:+.5f}")
    print(f"  da/dr_s     = {da_drs_nlo:+.5f}")
    print(f"Cutoff-dependent 3N sensitivity at Lam = 800 MeV: dB(3H)/dH0 = {dB3_dH0_800:+.4f} MeV")

    return dict(
        aq_LO=aq_LO, aq_NLO=aq_NLO, aq_NNLO=aq_NNLO,
        daq_dgt=daq_dgt, daq_drt=daq_drt,
        ad_LO=a_lo0, ad_NLO=a_nlo0,
        da_dB_nlo=da_dB_nlo, da_dgt_nlo=da_dgt_nlo, da_dgs_nlo=da_dgs_nlo,
        da_drt_nlo=da_drt_nlo, da_drs_nlo=da_drs_nlo,
        B3_at_065_LO=B3_at_065_LO, B3_at_065_NLO=B3_at_065_NLO,
    )


# ============================================================================
# SECTION 4: Exact Kreuzer-Hammer Finite-Volume 3N STM Equation
# ============================================================================
def _reg_f(q, Lambda):
    return np.exp(-(q / Lambda)**6)


def _m_vectors_fv(mmax=4):
    r = np.arange(-mmax, mmax + 1)
    gx, gy, gz = np.meshgrid(r, r, r, indexing='ij')
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    n2 = np.sum(pts**2, axis=1)
    mask = (n2 > 0) & (n2 <= mmax**2)
    return pts[mask], np.sqrt(n2[mask])

_M_FV_PTS, _M_FV_ABS = _m_vectors_fv(4)


def infinite_vol_h_smooth(B3, Lambda, N=180, gt=GAMMA_T, gs=GAMMA_S):
    qmax = 2.1 * Lambda
    x, w = leggauss(N)
    u = 0.5 * (x + 1.0); wu = 0.5 * w
    scale = 0.4
    tmax = np.arctan(qmax / scale)
    th = u * tmax
    q = scale * np.tan(th)
    dq = scale * tmax / (np.cos(th)**2) * wu

    M_E = -MN * B3 / (HBARC**2)
    Kmat = K_stm(q[:, None], q[None, :], M_E)
    kap = np.sqrt(0.75 * q**2 - M_E)
    fq2 = _reg_f(q, Lambda)**2
    wt = (q**2 * fq2 / (-gt + kap)) * dq / np.pi
    ws = (q**2 * fq2 / (-gs + kap)) * dq / np.pi
    M_K = np.zeros((2*N, 2*N))
    M_K[:N, :N] = Kmat * wt[None, :]; M_K[:N, N:] = 3.0 * Kmat * ws[None, :]
    M_K[N:, :N] = 3.0 * Kmat * wt[None, :]; M_K[N:, N:] = Kmat * ws[None, :]
    v = np.linalg.solve(np.eye(2*N) - M_K, np.ones(2*N))
    h = 1.0 / np.dot(np.concatenate([wt, ws]), v)
    return h, 0.5 * (Lambda**2) * h


def prepare_fv_3n_box(L, Lambda):
    qmax = 1.85 * Lambda
    nmax = int(np.ceil(qmax * L / (2.0 * np.pi)))
    r = np.arange(-nmax, nmax + 1)
    gx, gy, gz = np.meshgrid(r, r, r, indexing='ij')
    pts = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    pts = pts[np.sum(pts**2, axis=1) <= nmax**2 + 1e-9]
    orbits = {}
    for pt in pts:
        key = tuple(sorted(np.abs(pt)))
        orbits.setdefault(key, []).append(pt)
    keys = sorted(orbits.keys(), key=lambda k: (k[0]**2 + k[1]**2 + k[2]**2, k))
    reps = np.array([orbits[k][0] for k in keys], dtype=float)
    vecs_list = [np.array(orbits[k], dtype=float) for k in keys]
    mults = np.array([len(orbits[k]) for k in keys], dtype=float)
    pref = 2.0 * np.pi / L
    p_reps = pref * reps
    p2_reps = np.sum(p_reps**2, axis=1)
    fq2 = _reg_f(np.sqrt(p2_reps), Lambda)**2
    dot_mn = np.round(reps @ _M_FV_PTS.T).astype(int)
    signs_mn = np.where((dot_mn & 1) == 0, 1.0, -1.0)
    base_list = [p2_reps[:, None] + np.sum((pref * q_int[0])**2) + (p_reps @ (pref * q_int).T)
                 for q_int in vecs_list]
    return dict(L=L, Lambda=Lambda, Norb=len(reps), mults=mults, p2_reps=p2_reps,
                fq2=fq2, signs_mn=signs_mn, base_list=base_list)


def fv_3n_top_eig(B3_val, box, h, gt=GAMMA_T, gs=GAMMA_S):
    L = box['L']
    Norb = box['Norb']
    mults = box['mults']
    M_E = -MN * B3_val / (HBARC**2)
    kap = np.sqrt(0.75 * box['p2_reps'] - M_E)
    arg = -kap[:, None] * L * _M_FV_ABS[None, :]
    exps = np.where(arg > -700.0, np.exp(np.maximum(arg, -700.0)), 0.0)
    fv_shift = (1.0 / L) * np.sum(box['signs_mn'] * exps / _M_FV_ABS[None, :], axis=1)
    eff_kap = kap - fv_shift
    Dt = 1.0 / (-gt + eff_kap)
    Ds = 1.0 / (-gs + eff_kap)
    if np.any(Dt <= 0.0) or np.any(Ds <= 0.0):
        return 1e6

    K_sym = np.empty((Norb, Norb))
    for b, base_b in enumerate(box['base_list']):
        K_sym[:, b] = np.sum(1.0 / (base_b - M_E), axis=1) / mults[b]

    c_meas = (2.0 * np.pi / (L**3)) * box['fq2'] * mults
    sq_wt = np.sqrt(c_meas * Dt)
    sq_ws = np.sqrt(c_meas * Ds)
    A = np.empty((2*Norb, 2*Norb))
    Kh = K_sym + h
    K3h = 3.0 * K_sym + h
    A[:Norb, :Norb] = Kh * np.outer(sq_wt, sq_wt)
    A[:Norb, Norb:] = K3h * np.outer(sq_wt, sq_ws)
    A[Norb:, :Norb] = A[:Norb, Norb:].T
    A[Norb:, Norb:] = Kh * np.outer(sq_ws, sq_ws)
    n = 2 * Norb
    return float(linalg.eigvalsh(A, subset_by_index=[n - 1, n - 1])[0] - 1.0)


def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: Exact Kreuzer-Hammer Finite-Volume 3N STM Matching")
    print("=" * 78)

    kap_nd = np.sqrt((4.0 / 3.0) * MN * (B3_EXP - BD_EXP)) / HBARC
    print(f"Triton n+d cluster binding momentum: kappa_nd = {kap_nd:.6f} fm^-1 (1/kappa_nd = {1/kap_nd:.3f} fm)")

    Lam500 = 500.0 / HBARC
    h_500, H0_500 = infinite_vol_h_smooth(B3_EXP, Lam500)
    eB = 0.02; eg = 0.001
    dh_dBinf = (infinite_vol_h_smooth(B3_EXP+eB, Lam500)[0] - infinite_vol_h_smooth(B3_EXP-eB, Lam500)[0]) / (2*eB)
    dh_dgt_inf = (infinite_vol_h_smooth(B3_EXP, Lam500, gt=GAMMA_T+eg)[0] - infinite_vol_h_smooth(B3_EXP, Lam500, gt=GAMMA_T-eg)[0]) / (2*eg)
    dh_dgs_inf = (infinite_vol_h_smooth(B3_EXP, Lam500, gs=GAMMA_S+eg)[0] - infinite_vol_h_smooth(B3_EXP, Lam500, gs=GAMMA_S-eg)[0]) / (2*eg)

    print(f"\nSmooth-regulated FV 3N triton spectrum & matching Jacobian (Lam = 500 MeV, H0_inf = {H0_500:+.5f}):")
    print(f"{'L[fm]':>5} {'Norb':>4} {'B3(L)[MeV]':>11} {'dB3[MeV]':>10} {'dB3*L*e^(kL)':>13} {'M3(L)':>8} {'dB3L/dgt|B3':>12} {'dB3L/dgs|B3':>12}")
    fv3_data = {}
    for L in [7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 14.0]:
        box = prepare_fv_3n_box(L, Lam500)
        lo = 5.5
        while fv_3n_top_eig(lo, box, h_500) > 1e5:
            lo += 0.25
        B3_L = optimize.brentq(lambda B: fv_3n_top_eig(B, box, h_500), lo, 22.0, xtol=1e-9)
        dB_i = 1e-4; dh_i = 1e-5; dg_i = 1e-4
        dl_dB = (fv_3n_top_eig(B3_L+dB_i, box, h_500) - fv_3n_top_eig(B3_L-dB_i, box, h_500)) / (2*dB_i)
        dl_dh = (fv_3n_top_eig(B3_L, box, h_500+dh_i) - fv_3n_top_eig(B3_L, box, h_500-dh_i)) / (2*dh_i)
        dl_dgt = (fv_3n_top_eig(B3_L, box, h_500, gt=GAMMA_T+dg_i) - fv_3n_top_eig(B3_L, box, h_500, gt=GAMMA_T-dg_i)) / (2*dg_i)
        dl_dgs = (fv_3n_top_eig(B3_L, box, h_500, gs=GAMMA_S+dg_i) - fv_3n_top_eig(B3_L, box, h_500, gs=GAMMA_S-dg_i)) / (2*dg_i)

        dB3L_dh = -dl_dh / dl_dB
        dB3L_dBinf = dB3L_dh * dh_dBinf
        dB3L_dgt_B3 = -dl_dgt / dl_dB + dB3L_dh * dh_dgt_inf
        dB3L_dgs_B3 = -dl_dgs / dl_dB + dB3L_dh * dh_dgs_inf
        M3 = 1.0 / dB3L_dBinf
        dB = B3_L - B3_EXP
        scaled = dB * L * np.exp(kap_nd * L)
        fv3_data[L] = dict(B3_L=B3_L, dB=dB, M3=M3, dB3L_dgt=dB3L_dgt_B3, dB3L_dgs=dB3L_dgs_B3)
        print(f"{L:5.1f} {box['Norb']:4d} {B3_L:11.6f} {dB:+10.6f} {scaled:13.3f} {M3:8.4f} {dB3L_dgt_B3:+12.4f} {dB3L_dgs_B3:+12.4f}")

    # Cutoff RG-invariance cross-check at Lam = 700 MeV for L = 8, 10, 12 fm
    Lam700 = 700.0 / HBARC
    h_700, H0_700 = infinite_vol_h_smooth(B3_EXP, Lam700)
    print(f"\nFV 3N RG-invariance check at Lam = 700 MeV (H0_inf = {H0_700:+.5f}):")
    for L in [8.0, 10.0, 12.0]:
        box7 = prepare_fv_3n_box(L, Lam700)
        lo = 5.5
        while fv_3n_top_eig(lo, box7, h_700) > 1e5:
            lo += 0.25
        B3_700 = optimize.brentq(lambda B: fv_3n_top_eig(B, box7, h_700), lo, 22.0, xtol=1e-8)
        diff_MeV = abs(B3_700 - fv3_data[L]['B3_L'])
        assert diff_MeV < 0.03, f"FV 3N cutoff sensitivity too large at L={L}: {diff_MeV}"
        print(f"  L = {L:4.1f} fm: B3(Lam=500) = {fv3_data[L]['B3_L']:.5f} MeV, B3(Lam=700) = {B3_700:.5f} MeV (diff = {diff_MeV*1000:.1f} keV)")

    return fv3_data


# ============================================================================
# SECTION 5: Exact Pauli-Antisymmetrized A = 2, 3, 4 Correlated Gaussian SVM
# ============================================================================
def _det_inv_sym_batch(S):
    n = S.shape[-1]
    if n == 2:
        a = S[..., 0, 0]; b = S[..., 0, 1]; d = S[..., 1, 1]
        det = a * d - b * b
        inv = np.empty_like(S)
        inv[..., 0, 0] = d / det; inv[..., 0, 1] = -b / det
        inv[..., 1, 0] = -b / det; inv[..., 1, 1] = a / det
        return det, inv
    a = S[..., 0, 0]; b = S[..., 0, 1]; c = S[..., 0, 2]
    d = S[..., 1, 1]; e = S[..., 1, 2]; f = S[..., 2, 2]
    c00 = d * f - e * e; c01 = c * e - b * f; c02 = b * e - c * d
    c11 = a * f - c * c; c12 = b * c - a * e; c22 = a * d - b * b
    det = a * c00 + b * c01 + c * c02
    inv = np.empty_like(S)
    inv[..., 0, 0] = c00 / det; inv[..., 0, 1] = c01 / det; inv[..., 0, 2] = c02 / det
    inv[..., 1, 0] = c01 / det; inv[..., 1, 1] = c11 / det; inv[..., 1, 2] = c12 / det
    inv[..., 2, 0] = c02 / det; inv[..., 2, 1] = c12 / det; inv[..., 2, 2] = c22 / det
    return det, inv


def _det_sym_batch(S):
    n = S.shape[-1]
    if n == 2:
        return S[..., 0, 0] * S[..., 1, 1] - S[..., 0, 1]**2
    a = S[..., 0, 0]; b = S[..., 0, 1]; c = S[..., 0, 2]
    d = S[..., 1, 1]; e = S[..., 1, 2]; f = S[..., 2, 2]
    return a * (d * f - e * e) + b * (c * e - b * f) + c * (b * e - c * d)


def solve_2body_inva_and_reff(V0, beta, rmax=30.0, nr=4000):
    """Exact Numerov zero-energy 1/a and effective range r_eff (smooth across 1/a=0)."""
    dr = rmax / nr
    r = np.linspace(0.0, rmax, nr + 1)
    f = (V0 / H2M) * np.exp(-beta * r**2)
    u = np.zeros(nr + 1)
    f0 = f[0]
    u[1] = dr + (f0 / 6.0) * dr**3 + (f0**2 - 12.0 * beta * f0) / 120.0 * dr**5
    c = (dr**2) / 12.0
    for i in range(1, nr):
        u[i + 1] = ((2.0 + 10.0 * c * f[i]) * u[i] - (1.0 - c * f[i - 1]) * u[i - 1]) / (1.0 - c * f[i + 1])
    slope = (u[-1] - u[-2]) / dr
    denom = r[-1] * slope - u[-1]
    inv_a = slope / denom
    if abs(inv_a) > 1e-6:
        a = 1.0 / inv_a
        psi_asym = 1.0 - r * inv_a
        psi_ex = u / (-a * slope)
        r_eff = 2.0 * np.trapezoid(psi_asym**2 - psi_ex**2, r)
    else:
        r_eff = np.nan
    return inv_a, r_eff


def solve_2body_cg(V0, beta, alphas):
    s = alphas[:, None] + alphas[None, :]
    O = (2.0 * np.pi / s)**1.5
    T = 3.0 * H2M * (alphas[:, None] * alphas[None, :] / s) * O
    V_u = (1.0 + 2.0 * beta / s)**(-1.5) * O
    evals, evecs = linalg.eigh(T + V0 * V_u, O)
    c0 = evecs[:, 0]
    return float(evals[0]), float(c0 @ V_u @ c0)


def solve_2body_fd_bound(V0, beta, rmax=35.0, nr=3000):
    dr = rmax / nr
    r = np.linspace(dr, rmax, nr)
    diag = (2.0 * H2M / dr**2) + V0 * np.exp(-beta * r**2)
    off = (-H2M / dr**2) * np.ones(nr - 1)
    return float(linalg.eigh_tridiagonal(diag, off, select='i', select_range=(0, 0))[0][0])


def calibrate_2body_gaussian(Lambda, Bd_target=BD_EXP, inv_as_target=1.0/A_S_EXP):
    beta = 0.25 * (Lambda**2)
    alphas = np.geomspace(0.005, 8.0 * beta, 32)
    V0_t = optimize.brentq(lambda v: solve_2body_cg(v, beta, alphas)[0] + Bd_target, -800.0 * (Lambda/2.0)**2, -5.0, xtol=1e-11)
    E_cg, dE2_dVt = solve_2body_cg(V0_t, beta, alphas)
    inv_at_p, rt_p = solve_2body_inva_and_reff(V0_t, beta)
    V0_s = optimize.brentq(lambda v: solve_2body_inva_and_reff(v, beta)[0] - inv_as_target, V0_t, -0.5, xtol=1e-11)
    inv_as_p, rs_p = solve_2body_inva_and_reff(V0_s, beta)
    eps = 1e-4
    dinvas_dVs = (solve_2body_inva_and_reff(V0_s+eps, beta)[0] - solve_2body_inva_and_reff(V0_s-eps, beta)[0]) / (2*eps)
    return dict(V0_t=V0_t, V0_s=V0_s, a_t=1.0/inv_at_p, r_t=rt_p, a_s=1.0/inv_as_p, r_s=rs_p,
                dBd_dVt=-dE2_dVt, dinvas_dVs=dinvas_dVs, E_cg=E_cg)


def build_cg_system(A, target_S, target_T, target_MS, target_MT):
    """Exact Jacobi geometry & S_A irrep-rotated spin-isospin algebra for A nucleons."""
    U = np.zeros((A - 1, A))
    for k in range(1, A):
        U[k - 1, :k] = -np.sqrt(2.0 / (k * (k + 1)))
        U[k - 1, k] = np.sqrt(2.0 * k / (k + 1))
    pairs = [(i, j) for i in range(A) for j in range(i + 1, A)]
    w_pairs = np.array([0.5 * (U @ (np.eye(A)[i] - np.eye(A)[j])) for (i, j) in pairs])
    triplets = list(itertools.combinations(range(A), 3))
    perms = list(itertools.permutations(range(A)))
    O_perms, signs = [], []
    for pi in perms:
        Pi = np.zeros((A, A))
        for i, j in enumerate(pi):
            Pi[i, j] = 1.0
        O_perms.append(0.5 * (U @ Pi @ U.T))
        inv = sum(1 for i in range(A) for j in range(i + 1, A) if pi[i] > pi[j])
        signs.append(-1.0 if (inv % 2) else 1.0)
    O_perms = np.array(O_perms)
    signs = np.array(signs)

    ms_val = np.array([+0.5, -0.5, +0.5, -0.5])
    mt_val = np.array([+0.5, +0.5, -0.5, -0.5])
    states = [st for st in itertools.product(range(4), repeat=A)
              if abs(sum(ms_val[s] for s in st) - target_MS) < 1e-9
              and abs(sum(mt_val[s] for s in st) - target_MT) < 1e-9]
    dim = len(states)
    idx_map = {st: i for i, st in enumerate(states)}

    S2 = (0.75 * A) * np.eye(dim)
    T2 = (0.75 * A) * np.eye(dim)
    sig_dot, tau_dot = {}, {}
    for (i, j) in pairs:
        Ms = -np.eye(dim); Mt = -np.eye(dim)
        for col, st in enumerate(states):
            si, sj = st[i], st[j]
            ti, spi = si // 2, si % 2; tj, spj = sj // 2, sj % 2
            ns = list(st); ns[i] = 2 * ti + spj; ns[j] = 2 * tj + spi; Ms[idx_map[tuple(ns)], col] += 2.0
            nt = list(st); nt[i] = 2 * tj + spi; nt[j] = 2 * ti + spj; Mt[idx_map[tuple(nt)], col] += 2.0
        sig_dot[(i, j)] = Ms; tau_dot[(i, j)] = Mt
        S2 += 0.5 * Ms; T2 += 0.5 * Mt

    dS = S2 - target_S * (target_S + 1.0) * np.eye(dim)
    dT = T2 - target_T * (target_T + 1.0) * np.eye(dim)
    evals, evecs = linalg.eigh(dS @ dS + dT @ dT)
    basis = evecs[:, evals < 1e-10]
    d_ST = basis.shape[1]
    assert np.allclose(basis.T @ S2 @ basis, target_S * (target_S + 1.0) * np.eye(d_ST))
    assert np.allclose(basis.T @ T2 @ basis, target_T * (target_T + 1.0) * np.eye(d_ST))

    D_perms = []
    for pi in perms:
        P_full = np.zeros((dim, dim))
        for col, st in enumerate(states):
            new_st = tuple(st[pi[k]] for k in range(A))
            P_full[col, idx_map[new_st]] = 1.0
        D_perms.append(basis.T @ P_full @ basis)

    # Rotate so chi=0 is the exact 1D totally antisymmetric spin-isospin state
    A_ST = sum(s * D for s, D in zip(signs, D_perms)) / len(perms)
    S_ST = sum(D for D in D_perms) / len(perms)
    ev_ir, U_rot = linalg.eigh(2.0 * 0.5 * (A_ST + A_ST.T) - 0.5 * (S_ST + S_ST.T))
    U_rot = U_rot[:, np.argsort(-ev_ir)]
    D_perms = np.array([U_rot.T @ D @ U_rot for D in D_perms])

    P_t = np.array([U_rot.T @ basis.T @ (0.25*(3*np.eye(dim)+sig_dot[p]) @ (0.25*(np.eye(dim)-tau_dot[p]))) @ basis @ U_rot for p in pairs])
    P_s = np.array([U_rot.T @ basis.T @ (0.25*(np.eye(dim)-sig_dot[p]) @ (0.25*(3*np.eye(dim)+tau_dot[p]))) @ basis @ U_rot for p in pairs])

    P_3N = []
    for trip in triplets:
        P_trip = np.zeros((dim, dim))
        for p3 in itertools.permutations(range(3)):
            inv = sum(1 for a in range(3) for b in range(a + 1, 3) if p3[a] > p3[b])
            sgn = -1.0 if (inv % 2) else 1.0
            for col, st in enumerate(states):
                new_st = list(st)
                for il in range(3):
                    new_st[trip[il]] = st[trip[p3[il]]]
                P_trip[idx_map[tuple(new_st)], col] += sgn / 6.0
        P_3N.append(U_rot.T @ basis.T @ P_trip @ basis @ U_rot)
    P_3N = np.array(P_3N)

    inv_fact = 1.0 / len(perms)
    st_O = (signs[:, None, None] * inv_fact) * D_perms
    st_Pt = np.einsum('p,iab,pbc->ipac', signs * inv_fact, P_t, D_perms)
    st_Ps = np.einsum('p,iab,pbc->ipac', signs * inv_fact, P_s, D_perms)
    st_P3 = np.einsum('p,iab,pbc->ipac', signs * inv_fact, P_3N, D_perms)
    return dict(A=A, pairs=pairs, w_pairs=w_pairs, triplets=triplets, O_perms=O_perms,
                d_ST=d_ST, st_O=st_O, st_Pt=st_Pt, st_Ps=st_Ps, st_P3=st_P3)


def cg_block(sys, A_rows, chi_rows, A_cols, chi_cols, beta):
    """Fully vectorized CG matrix assembly for V_3N = D0 * P_3N * exp(-beta*(r_ij^2+r_ik^2+r_jk^2))."""
    A = sys['A']
    n = A - 1
    O_perms = sys['O_perms']
    w_pairs = sys['w_pairs']
    pair_idx = {p: i for i, p in enumerate(sys['pairs'])}
    triplets = sys['triplets']

    A_r = np.asarray(A_rows)
    A_c = np.asarray(A_cols)
    A_rot = np.einsum('pji,cjk,pkl->cpil', O_perms, A_c, O_perms)
    S = A_r[:, None, None, :, :] + A_rot[None, :, :, :, :]
    detS, invS = _det_inv_sym_batch(S)
    ov = ((2.0 * np.pi)**(1.5 * n)) * (detS**(-1.5))

    cr = np.asarray(chi_rows)
    cc = np.asarray(chi_cols)
    cO = sys['st_O'][:, cr[:, None], cc[None, :]].transpose(1, 2, 0)
    O_blk = np.sum(cO * ov, axis=2)

    tr_val = np.einsum('rij,rcpjk,cpki->rcp', A_r, invS, A_rot)
    T_blk = 3.0 * H2M * np.sum(cO * tr_val * ov, axis=2)

    quad = np.einsum('ij,rcpjk,ik->ircp', w_pairs, invS, w_pairs)
    v2_ov = ov[None, :, :, :] * ((1.0 + 2.0 * beta * quad)**(-1.5))
    cPt = sys['st_Pt'][:, :, cr[:, None], cc[None, :]].transpose(0, 2, 3, 1)
    cPs = sys['st_Ps'][:, :, cr[:, None], cc[None, :]].transpose(0, 2, 3, 1)
    Vt_blk = np.sum(cPt * v2_ov, axis=(0, 3))
    Vs_blk = np.sum(cPs * v2_ov, axis=(0, 3))

    cP3 = sys['st_P3'][:, :, cr[:, None], cc[None, :]].transpose(0, 2, 3, 1)
    V3_blk = np.zeros((len(A_rows), len(A_cols)))
    for it, (i, j, k) in enumerate(triplets):
        w1 = w_pairs[pair_idx[(i, j)]]; w2 = w_pairs[pair_idx[(i, k)]]; w3 = w_pairs[pair_idx[(j, k)]]
        W = 2.0 * beta * (np.outer(w1, w1) + np.outer(w2, w2) + np.outer(w3, w3))
        detSW = _det_sym_batch(S + W[None, None, None, :, :])
        V3_blk += np.sum(cP3[it] * ov * ((detS / detSW)**1.5), axis=2)

    return O_blk, T_blk, Vt_blk, Vs_blk, V3_blk


def solve_gen_eig(H, O, rcond=1e-11):
    evals_O, evecs_O = linalg.eigh(O)
    assert evals_O[0] > -1e-9 * np.max(evals_O), f"Overlap not positive semidefinite: {evals_O[0]}"
    keep = evals_O > rcond * np.max(evals_O)
    X = evecs_O[:, keep] / np.sqrt(evals_O[keep])[None, :]
    H_red = 0.5 * (X.T @ H @ X + (X.T @ H @ X).T)
    eigs, vecs = linalg.eigh(H_red)
    c0 = X @ vecs[:, 0]
    return float(eigs[0]), c0, int(np.sum(keep))


def svm_optimize_basis(sys, beta, V0_t, V0_s, D0_init, K_target, n_cand=18, seed=42):
    rng = np.random.default_rng(seed)
    A = sys['A']
    w_outer = [np.outer(w, w) for w in sys['w_pairs']]
    n_pairs = len(w_outer)
    a_min, a_max = 0.015, 5.0 * beta

    basis_A = [al * np.eye(A - 1) for al in np.geomspace(a_min, a_max, 10)]
    basis_chi = [0] * len(basis_A)
    O, T, Vt, Vs, V3 = cg_block(sys, basis_A, basis_chi, basis_A, basis_chi, beta)
    H = T + V0_t * Vt + V0_s * Vs + D0_init * V3

    for step in range(K_target - len(basis_A)):
        cands_A, cands_chi = [], []
        for ic in range(n_cand):
            if step % 5 == 4:
                chi_c = 1 + (ic % 2)
                alphas = np.exp(rng.uniform(np.log(0.03), np.log(4.0 * beta), size=n_pairs))
            else:
                chi_c = 0
                mode = ic % 3
                if mode == 0:
                    alphas = np.exp(rng.uniform(np.log(a_min), np.log(a_max), size=n_pairs))
                elif mode == 1:
                    base = np.exp(rng.uniform(np.log(0.015), np.log(0.6 * beta)))
                    alphas = np.full(n_pairs, base)
                    alphas[rng.integers(0, n_pairs)] = np.exp(rng.uniform(np.log(0.2 * beta), np.log(5.0 * beta)))
                else:
                    alphas = np.exp(rng.uniform(np.log(0.15 * beta), np.log(6.0 * beta), size=n_pairs))
            cands_A.append(sum(al * wo for al, wo in zip(alphas, w_outer)))
            cands_chi.append(chi_c)

        Ob, Tb, Vtb, Vsb, V3b = cg_block(sys, basis_A, basis_chi, cands_A, cands_chi, beta)
        Hb = Tb + V0_t * Vtb + V0_s * Vsb + D0_init * V3b
        Od, Td, Vtd, Vsd, V3d = cg_block(sys, cands_A, cands_chi, cands_A, cands_chi, beta)
        Hd_diag = np.diag(Td + V0_t * Vtd + V0_s * Vsd + D0_init * V3d)
        Od_diag = np.diag(Od)

        evO, vecO = linalg.eigh(O)
        keep = evO > 1e-11 * np.max(evO)
        X = vecO[:, keep] / np.sqrt(evO[keep])[None, :]
        Hr = 0.5 * (X.T @ H @ X + (X.T @ H @ X).T)
        e0_cur, U_cur = linalg.eigh(Hr)
        Q = X @ U_cur

        best_E, best_ic = 1e9, -1
        for ic in range(n_cand):
            o_d = Od_diag[ic]
            if o_d <= 0.0:
                continue
            v = Q.T @ Ob[:, ic]
            norm2 = o_d - np.dot(v, v)
            if norm2 <= 1e-9 * o_d:
                continue
            inv_n = 1.0 / np.sqrt(norm2)
            qh = Q.T @ Hb[:, ic]
            b = inv_n * (qh - e0_cur * v)
            d_new = (inv_n**2) * (Hd_diag[ic] - 2.0 * np.dot(v, qh) + np.dot(v * e0_cur, v))
            b2 = b**2
            if np.sum(b2) < 1e-18:
                E_cand = min(e0_cur[0], d_new)
            else:
                e_min = e0_cur[0]
                hi = e_min - max(1e-11, 1e-11 * abs(e_min))
                if d_new - hi - np.sum(b2 / (e0_cur - hi)) >= 0.0:
                    E_cand = e_min
                else:
                    lo = min(e_min, d_new) - np.sqrt(np.sum(b2)) - 1.0
                    while d_new - lo - np.sum(b2 / (e0_cur - lo)) <= 0.0:
                        lo -= (e_min - lo)
                    E_cand = optimize.brentq(lambda E: d_new - E - np.sum(b2 / (e0_cur - E)), lo, hi)
            if E_cand < best_E:
                best_E, best_ic = E_cand, ic

        if best_ic < 0:
            continue
        basis_A.append(cands_A[best_ic])
        basis_chi.append(cands_chi[best_ic])
        K_old = O.shape[0]
        def _exp(M, col, dval):
            Mn = np.empty((K_old + 1, K_old + 1))
            Mn[:K_old, :K_old] = M
            Mn[:K_old, K_old] = col
            Mn[K_old, :K_old] = col
            Mn[K_old, K_old] = dval
            return Mn
        O = _exp(O, Ob[:, best_ic], Od_diag[best_ic])
        T = _exp(T, Tb[:, best_ic], Td[best_ic, best_ic])
        Vt = _exp(Vt, Vtb[:, best_ic], Vtd[best_ic, best_ic])
        Vs = _exp(Vs, Vsb[:, best_ic], Vsd[best_ic, best_ic])
        V3 = _exp(V3, V3b[:, best_ic], V3d[best_ic, best_ic])
        H = T + V0_t * Vt + V0_s * Vs + D0_init * V3

    return O, T, Vt, Vs, V3


def run_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: Exact Pauli-Antisymmetrized A = 2, 3, 4 Correlated Gaussian SVM")
    print("=" * 78)

    sys3 = build_cg_system(3, 0.5, 0.5, 0.5, -0.5)
    sys4 = build_cg_system(4, 0.0, 0.0, 0.0, 0.0)

    # 5a. A=2 CG vs 1D finite-difference radial ODE check at Lam = 1.35 fm^-1
    cal135 = calibrate_2body_gaussian(1.35)
    E2_fd = solve_2body_fd_bound(cal135['V0_t'], 0.25 * 1.35**2)
    assert abs(E2_fd - (-BD_EXP)) < 5e-4, f"A=2 CG vs FD mismatch: {E2_fd} vs {-BD_EXP}"
    print(f"A=2 CG vs 1D radial FD check (Lam=1.35 fm^-1): E_CG={cal135['E_cg']:.6f} MeV, E_FD={E2_fd:.6f} MeV (diff={abs(cal135['E_cg']-E2_fd)*1000:.2f} keV)")

    # 5b. Unitary Gaussian benchmark (1/a_t = 1/a_s = 0, D0 = 0, Lam = 2.0 fm^-1)
    beta_u = 0.25 * 2.0**2
    V0_u = optimize.brentq(lambda v: solve_2body_inva_and_reff(v, beta_u)[0], -200.0, -5.0, xtol=1e-11)
    O3u, T3u, Vt3u, Vs3u, _ = svm_optimize_basis(sys3, beta_u, V0_u, V0_u, 0.0, K_target=45, n_cand=16, seed=11)
    E3u, _, _ = solve_gen_eig(T3u + V0_u * (Vt3u + Vs3u), O3u)
    O4u, T4u, Vt4u, Vs4u, _ = svm_optimize_basis(sys4, beta_u, V0_u, V0_u, 0.0, K_target=55, n_cand=16, seed=22)
    E4u, _, _ = solve_gen_eig(T4u + V0_u * (Vt4u + Vs4u), O4u)
    print(f"Unitary Gaussian benchmark (Lam=2.0 fm^-1, D0=0): E3={E3u:.4f} MeV, E4={E4u:.4f} MeV, B4/B3={E4u/E3u:.4f}")

    # 5c. Variational convergence check at physical-range anchor Lam = 1.35 fm^-1
    print(f"\nVariational convergence at Lam = 1.35 fm^-1 (r_t={cal135['r_t']:.3f} fm, r_s={cal135['r_s']:.3f} fm):")
    beta135 = 0.25 * 1.35**2
    B4_conv = []
    anchor_data = None
    D0_est = 90.0
    for K3, K4 in [(35, 45), (55, 65), (75, 85)]:
        O3, T3, Vt3, Vs3, V3_3 = svm_optimize_basis(sys3, beta135, cal135['V0_t'], cal135['V0_s'], D0_est, K_target=K3, n_cand=16, seed=101+K3)
        H3_2N = T3 + cal135['V0_t'] * Vt3 + cal135['V0_s'] * Vs3
        D0 = optimize.brentq(lambda d: solve_gen_eig(H3_2N + d * V3_3, O3)[0] + B3_EXP, -500.0, 5000.0, xtol=1e-10)
        D0_est = D0
        E3, c3, nk3 = solve_gen_eig(H3_2N + D0 * V3_3, O3)

        O4, T4, Vt4, Vs4, V3_4 = svm_optimize_basis(sys4, beta135, cal135['V0_t'], cal135['V0_s'], D0, K_target=K4, n_cand=18, seed=202+K4)
        H4 = T4 + cal135['V0_t'] * Vt4 + cal135['V0_s'] * Vs4 + D0 * V3_4
        E4, c4, nk4 = solve_gen_eig(H4, O4)
        tjon = float(c4 @ V3_4 @ c4) / float(c3 @ V3_3 @ c3)
        B4_conv.append(-E4)
        print(f"  K3={K3:2d}, K4={K4:2d}: D0={D0:8.3f} MeV | B(4He)={-E4:8.4f} MeV | Tjon={tjon:.4f}")
        if K3 == 75:
            # Exact Hellmann-Feynman 1x3 observable Jacobian dB4 / d(Bd, 1/as, B3)!
            # c_vec = (V0_t, V0_s, D0)
            # O_in = (B_d, 1/a_s, B_3)
            J_in = np.array([
                [cal135['dBd_dVt'], 0.0, 0.0],
                [0.0, cal135['dinvas_dVs'], 0.0],
                [-float(c3 @ Vt3 @ c3), -float(c3 @ Vs3 @ c3), -float(c3 @ V3_3 @ c3)],
            ])
            grad_B4_c = np.array([-float(c4 @ Vt4 @ c4), -float(c4 @ Vs4 @ c4), -float(c4 @ V3_4 @ c4)])
            grad_B4_obs = grad_B4_c @ np.linalg.inv(J_in)  # [dB4/dBd, dB4/d(1/as), dB4/dB3]

            # Independent finite-difference re-calibration verification on the same basis!
            dB_fd = 0.01; das_fd = 0.001; dB3_fd = 0.02
            def B4_given_obs(Bd_v, inv_as_v, B3_v):
                cal_p = calibrate_2body_gaussian(1.35, Bd_target=Bd_v, inv_as_target=inv_as_v)
                H3p = T3 + cal_p['V0_t'] * Vt3 + cal_p['V0_s'] * Vs3
                D0p = optimize.brentq(lambda d: solve_gen_eig(H3p + d * V3_3, O3)[0] + B3_v, -500.0, 5000.0, xtol=1e-10)
                E4p, _, _ = solve_gen_eig(T4 + cal_p['V0_t'] * Vt4 + cal_p['V0_s'] * Vs4 + D0p * V3_4, O4)
                return -E4p

            fd_Bd = (B4_given_obs(BD_EXP+dB_fd, 1.0/A_S_EXP, B3_EXP) - B4_given_obs(BD_EXP-dB_fd, 1.0/A_S_EXP, B3_EXP)) / (2*dB_fd)
            fd_as = (B4_given_obs(BD_EXP, 1.0/A_S_EXP+das_fd, B3_EXP) - B4_given_obs(BD_EXP, 1.0/A_S_EXP-das_fd, B3_EXP)) / (2*das_fd)
            fd_B3 = (B4_given_obs(BD_EXP, 1.0/A_S_EXP, B3_EXP+dB3_fd) - B4_given_obs(BD_EXP, 1.0/A_S_EXP, B3_EXP-dB3_fd)) / (2*dB3_fd)
            assert abs(grad_B4_obs[0] - fd_Bd) / abs(fd_Bd) < 1e-3
            assert abs(grad_B4_obs[1] - fd_as) / abs(fd_as) < 1e-3
            assert abs(grad_B4_obs[2] - fd_B3) / abs(fd_B3) < 1e-3
            anchor_data = dict(
                B4=-E4, D0=D0, tjon=tjon,
                dB4_dBd=grad_B4_obs[0], dB4_dinvas=grad_B4_obs[1], dB4_dB3=grad_B4_obs[2],
                fd_check=(fd_Bd, fd_as, fd_B3),
            )
    assert abs(B4_conv[-1] - B4_conv[-2]) < 0.05, f"A=4 SVM not converged: {B4_conv}"

    print(f"\nExact Hellmann-Feynman observable Jacobian of B(4He) at Lam = 1.35 fm^-1 (FD verified < 0.1%):")
    print(f"  dB(4He)/dB_d      = {anchor_data['dB4_dBd']:+.5f}  (FD: {anchor_data['fd_check'][0]:+.5f})")
    print(f"  dB(4He)/d(1/a_s)  = {anchor_data['dB4_dinvas']:+.5f} MeV fm  (FD: {anchor_data['fd_check'][1]:+.5f})")
    print(f"  dB(4He)/dB(3H)    = {anchor_data['dB4_dB3']:+.5f}  (FD: {anchor_data['fd_check'][2]:+.5f}, Tjon slope!)")

    # 5d. Cutoff RG-stability scan across Lambda in [1.35, 3.0] fm^-1 (including full HF observable Jacobian!)
    print("\nCutoff RG-stability scan of local Gaussian Pionless EFT (no 4N force):")
    print(f"{'Lam[fm^-1]':>10} {'r_t[fm]':>7} {'r_s[fm]':>7} {'E3(D0=0)':>9} {'D0[MeV]':>9} {'B(4He)[MeV]':>11} {'dB4/dBd':>8} {'dB4/d(1/as)':>11} {'Tjon':>6}")
    B4_scan = []
    for Lam in [1.35, 1.50, 2.00, 2.50, 3.00]:
        beta = 0.25 * (Lam**2)
        cal = calibrate_2body_gaussian(Lam)
        D0_g = 90.0 * (Lam / 1.35)**3.5
        O3, T3, Vt3, Vs3, V3_3 = svm_optimize_basis(sys3, beta, cal['V0_t'], cal['V0_s'], D0_g, K_target=50, n_cand=16, seed=301)
        H3_2N = T3 + cal['V0_t'] * Vt3 + cal['V0_s'] * Vs3
        E3_no3, _, _ = solve_gen_eig(H3_2N, O3)
        D0 = optimize.brentq(lambda d: solve_gen_eig(H3_2N + d * V3_3, O3)[0] + B3_EXP, -500.0, 20000.0, xtol=1e-9)
        _, c3, _ = solve_gen_eig(H3_2N + D0 * V3_3, O3)
        O4, T4, Vt4, Vs4, V3_4 = svm_optimize_basis(sys4, beta, cal['V0_t'], cal['V0_s'], D0, K_target=60, n_cand=18, seed=401)
        E4, c4, _ = solve_gen_eig(T4 + cal['V0_t'] * Vt4 + cal['V0_s'] * Vs4 + D0 * V3_4, O4)
        J_in_s = np.array([
            [cal['dBd_dVt'], 0.0, 0.0],
            [0.0, cal['dinvas_dVs'], 0.0],
            [-float(c3 @ Vt3 @ c3), -float(c3 @ Vs3 @ c3), -float(c3 @ V3_3 @ c3)],
        ])
        g4_s = np.array([-float(c4 @ Vt4 @ c4), -float(c4 @ Vs4 @ c4), -float(c4 @ V3_4 @ c4)]) @ np.linalg.inv(J_in_s)
        B4_scan.append(-E4)
        print(f"{Lam:10.2f} {cal['r_t']:7.3f} {cal['r_s']:7.3f} {E3_no3:+9.3f} {D0:+9.2f} {-E4:11.4f} {g4_s[0]:+8.3f} {g4_s[1]:+11.2f} {g4_s[2]:6.3f}")

    return anchor_data


# ============================================================================
# SECTION 6: Low-Energy Nuclear Reactions (np -> d gamma & pp -> d e+ nu_e)
# ============================================================================
def sigma_np_dgamma(gt, as_val, rt, rs, L1_tilde=0.0):
    v_th = 2200.0 / 2.99792458e8
    MN_fm = MN / HBARC
    Z = 1.0 / (1.0 - gt * rt)
    pref_mb = 10.0 * (8.0 * np.pi * ALPHA_EM * (KAPPA_1**2) * (gt**3)) / ((MN_fm**5) * v_th)
    X_tilde = 1.0 - gt * as_val + 0.25 * (gt**2) * as_val * (rt + rs) - (gt * as_val * MN_fm / (2.0 * KAPPA_1)) * L1_tilde
    return pref_mb * Z * (X_tilde**2)


def lambda_pp_fusion(gt, app_c, rt, rpp):
    a_B = 2.0 * HBARC / (ALPHA_EM * MP)
    chi = 2.0 / (a_B * gt)
    I_reg = np.exp(chi)
    I_irr = 1.0 - chi * np.exp(chi) * special.exp1(chi)
    Z = 1.0 / (1.0 - gt * rt)
    Lam_LO = I_reg - gt * app_c * I_irr
    Lam_NLO = np.sqrt(Z) * (Lam_LO + 0.25 * (gt**2) * app_c * (rt + rpp))
    return Lam_LO, Lam_NLO


def run_section_6():
    print("\n" + "=" * 78)
    print("SECTION 6: Low-Energy Nuclear Reactions (np -> d gamma & pp -> d e+ nu_e)")
    print("=" * 78)

    # 6a. Thermal np -> d gamma
    sig_LO = sigma_np_dgamma(GAMMA_T, A_S_EXP, 0.0, 0.0, 0.0)
    sig_NLO_1B = sigma_np_dgamma(GAMMA_T, A_S_EXP, R_T_EXP, R_S_EXP, 0.0)
    L1_fit = optimize.brentq(lambda l1: sigma_np_dgamma(GAMMA_T, A_S_EXP, R_T_EXP, R_S_EXP, l1) - SIG_NP_EXP, -0.1, 0.1)
    assert abs(sig_LO - 297.63) < 0.2
    assert abs(sig_NLO_1B - 303.77) < 0.2
    print(f"Thermal np -> d gamma (v = 2200 m/s, exp = {SIG_NP_EXP} mb):")
    print(f"  LO (zero-range):   {sig_LO:.2f} mb")
    print(f"  NLO (1-body ERE):  {sig_NLO_1B:.2f} mb ({100*(sig_NLO_1B/SIG_NP_EXP - 1):+.2f}% vs exp)")
    print(f"  2-body L1_tilde:   {L1_fit:.6f} fm^2 (contributes {SIG_NP_EXP - sig_NLO_1B:+.2f} mb = {100*(1 - sig_NLO_1B/SIG_NP_EXP):.2f}%)")

    # Exact derivatives of ln(sigma_np) wrt (1/a_s, r_s, 1/a_t, r_t) at matched L1!
    # Recall gamma_t(1/a_t, r_t) = (1 - sqrt(1 - 2*r_t*(1/a_t))) / r_t!
    def sig_from_ere(inv_as, rs, inv_at, rt):
        gt = (1.0 - np.sqrt(1.0 - 2.0 * rt * inv_at)) / rt
        return sigma_np_dgamma(gt, 1.0 / inv_as, rt, rs, L1_fit)

    eps = 1e-6
    x0 = [1.0/A_S_EXP, R_S_EXP, 1.0/A_T_EXP, R_T_EXP]
    grad_ln_sig = np.zeros(4)
    for i in range(4):
        xp = list(x0); xm = list(x0)
        xp[i] += eps; xm[i] -= eps
        grad_ln_sig[i] = (np.log(sig_from_ere(*xp)) - np.log(sig_from_ere(*xm))) / (2*eps)
    print("  Exact sensitivities d ln(sigma_np) / d(theta_ERE):")
    for lbl, g, val in zip(["1/a_s [fm]", "r_s [fm^-1]", "1/a_t [fm]", "r_t [fm^-1]"], grad_ln_sig, x0):
        print(f"    d ln(sig)/d({lbl:11s}) = {g:+9.4f}   (elasticity d ln(sig)/d ln = {g*val:+.4f})")

    # 6b. Solar pp -> d e+ nu_e exact Coulomb overlap check (analytical vs numerical quadrature)
    a_B = 2.0 * HBARC / (ALPHA_EM * MP)
    chi = 2.0 / (a_B * GAMMA_T)
    I_reg_num, _ = integrate.quad(lambda r: (GAMMA_T**2) * np.exp(-GAMMA_T * r) * np.sqrt(0.5*a_B*r) * special.i1(2*np.sqrt(2*r/a_B)), 0.0, 200.0)
    I_irr_num, _ = integrate.quad(lambda r: GAMMA_T * np.exp(-GAMMA_T * r) * 2*np.sqrt(2*r/a_B) * special.k1(2*np.sqrt(2*r/a_B)), 0.0, 200.0)
    assert abs(I_reg_num - np.exp(chi)) < 1e-10
    assert abs(I_irr_num - (1.0 - chi * np.exp(chi) * special.exp1(chi))) < 1e-10
    Lam_LO, Lam_NLO = lambda_pp_fusion(GAMMA_T, A_PP_C, R_T_EXP, R_PP_EXP)
    print(f"\nSolar pp -> d e+ nu_e Gamow-Teller overlap (a_B = {a_B:.4f} fm, chi = {chi:.6f}):")
    print(f"  Analytical vs quadrature Coulomb overlap error: {max(abs(I_reg_num-np.exp(chi)), abs(I_irr_num-(1-chi*np.exp(chi)*special.exp1(chi)))):.2e}")
    print(f"  Lambda_LO^2  = {Lam_LO**2:.4f},  Lambda_NLO(1B)^2 = {Lam_NLO**2:.4f}")

    # Sensitivities of ln(S_pp) = 2 * ln(Lambda_NLO) wrt strong 2N inputs (1/a_pp, r_pp, 1/a_t, r_t)
    # Note: strong 1/a_s uncertainty shifts 1/a_pp_C by 1-to-1 (Jackson-Blatt relation: 1/a_pp^C = 1/a_s^strong + const)!
    def ln_Spp_from_ere(inv_app, rpp, inv_at, rt):
        gt = (1.0 - np.sqrt(1.0 - 2.0 * rt * inv_at)) / rt
        return 2.0 * np.log(lambda_pp_fusion(gt, 1.0 / inv_app, rt, rpp)[1])

    x0_pp = [1.0/A_PP_C, R_PP_EXP, 1.0/A_T_EXP, R_T_EXP]
    grad_ln_Spp = np.zeros(4)
    for i in range(4):
        xp = list(x0_pp); xm = list(x0_pp)
        xp[i] += eps; xm[i] -= eps
        grad_ln_Spp[i] = (ln_Spp_from_ere(*xp) - ln_Spp_from_ere(*xm)) / (2*eps)
    print("  Exact sensitivities d ln(S_pp) / d(theta_ERE) [via Jackson-Blatt d(1/a_pp^C) = d(1/a_s)]:")
    for lbl, g, val in zip(["1/a_s [fm]", "r_s [fm^-1]", "1/a_t [fm]", "r_t [fm^-1]"], grad_ln_Spp, x0_pp):
        print(f"    d ln(S_pp)/d({lbl:11s}) = {g:+9.4f}   (elasticity d ln(S_pp)/d ln = {g*val:+.4f})")

    return dict(sig_LO=sig_LO, sig_NLO_1B=sig_NLO_1B, L1_fit=L1_fit, grad_ln_sig=grad_ln_sig,
                Lam_LO2=Lam_LO**2, Lam_NLO2=Lam_NLO**2, grad_ln_Spp=grad_ln_Spp)


# ============================================================================
# SECTION 7: End-to-End Uncertainty Propagation & Master Precision Budget
# ============================================================================
def run_section_7(s2_cov_1S0, s2_cov_3S1, sec3, fv3_data, sec5, sec6):
    print("\n" + "=" * 78)
    print("SECTION 7: End-to-End Uncertainty Propagation & Lattice-QCD Precision Budget")
    print("=" * 78)

    # Exact chain-rule derivatives of (gamma_t, B_d) wrt (1/a_t, r_t):
    # 1/a_t = gamma_t - 0.5*r_t*gamma_t^2 => d(gamma_t)/d(1/a_t) = Z_t, d(gamma_t)/dr_t = 0.5 * gamma_t^2 * Z_t
    dgt_d_invat = Z_T_EXP
    dgt_d_rt = 0.5 * (GAMMA_T**2) * Z_T_EXP
    dBd_dgt = 2.0 * GAMMA_T * H2M  # MeV fm
    dBd_d_invat = dBd_dgt * dgt_d_invat
    dBd_d_rt = dBd_dgt * dgt_d_rt

    # Propagate joint 5-parameter vector:
    #   u = (1/a_s, r_s, 1/a_t, r_t, E_3(L))
    # using Strategy II at L = 10 fm and L = 12 fm with reference sigma_E2 = sigma_E3 = 0.10 MeV!
    # Note: from Section 4, matching E_3(L) = -B_3(L) yields:
    #   delta B_3(inf) = M3(L) * [ -delta E_3(L) - (dB3L/dgt|B3) * delta gt - (dB3L/dgs|B3) * delta(1/a_s) ]
    def propagate_all(L, sig_E2, sig_E3):
        # Scale reference 0.10 MeV Strategy II covariances quadratically with sig_E2
        scale2 = (sig_E2 / 0.10)**2
        cov_s = s2_cov_1S0[L] * scale2
        cov_t = s2_cov_3S1[L] * scale2
        cov_u = np.zeros((5, 5))
        cov_u[0:2, 0:2] = cov_s
        cov_u[2:4, 2:4] = cov_t
        cov_u[4, 4] = sig_E3**2

        fv3 = fv3_data[L]
        M3 = fv3['M3']
        # Gradient of B_3(inf) wrt u = (1/a_s, r_s, 1/a_t, r_t, E_3(L))
        g_B3 = np.array([
            -M3 * fv3['dB3L_dgs'],
            0.0,
            -M3 * fv3['dB3L_dgt'] * dgt_d_invat,
            -M3 * fv3['dB3L_dgt'] * dgt_d_rt,
            -M3,
        ])

        # 1. B_d
        g_Bd = np.array([0.0, 0.0, dBd_d_invat, dBd_d_rt, 0.0])
        # 2. a_nd^(3/2) (NLO quartet)
        g_aq = np.array([0.0, 0.0, sec3['daq_dgt'] * dgt_d_invat, sec3['daq_dgt'] * dgt_d_rt + sec3['daq_drt'], 0.0])
        # 3. a_nd^(1/2) (NLO doublet)
        g_ad = (
            np.array([sec3['da_dgs_nlo'], sec3['da_drs_nlo'],
                      sec3['da_dgt_nlo'] * dgt_d_invat,
                      sec3['da_dgt_nlo'] * dgt_d_rt + sec3['da_drt_nlo'], 0.0])
            + sec3['da_dB_nlo'] * g_B3
        )
        # 4. B(4He) (exact Hellmann-Feynman anchor Lam=1.35 fm^-1)
        g_B4 = sec5['dB4_dBd'] * g_Bd + sec5['dB4_dinvas'] * np.array([1.0, 0.0, 0.0, 0.0, 0.0]) + sec5['dB4_dB3'] * g_B3
        # 5. ln(sigma_np -> d gamma)
        g_ln_np = np.concatenate([sec6['grad_ln_sig'], [0.0]])
        # 6. ln(S_pp)
        g_ln_pp = np.concatenate([sec6['grad_ln_Spp'], [0.0]])

        def err(g):
            v2n = float(g[:4] @ cov_u[:4, :4] @ g[:4])
            v3n = float((g[4]**2) * cov_u[4, 4])
            return np.sqrt(v2n + v3n), np.sqrt(v2n), np.sqrt(v3n)

        return dict(
            a_s=(np.sqrt(cov_s[0,0]) * abs(A_S_EXP), np.sqrt(cov_s[0,0]) * abs(A_S_EXP), 0.0),  # relative
            r_s=(np.sqrt(cov_s[1,1]) / R_S_EXP, np.sqrt(cov_s[1,1]) / R_S_EXP, 0.0),            # relative
            a_t=(np.sqrt(cov_t[0,0]) * abs(A_T_EXP), np.sqrt(cov_t[0,0]) * abs(A_T_EXP), 0.0),  # relative
            r_t=(np.sqrt(cov_t[1,1]) / R_T_EXP, np.sqrt(cov_t[1,1]) / R_T_EXP, 0.0),            # relative
            B_d=tuple(x / BD_EXP for x in err(g_Bd)),
            a_q=tuple(x / sec3['aq_NLO'] for x in err(g_aq)),
            B_3=tuple(x / B3_EXP for x in err(g_B3)),
            a_d_abs=err(g_ad),  # absolute fm (since a_nd^(1/2) ~ 0.65 fm is near zero!)
            B_4=tuple(x / sec5['B4'] for x in err(g_B4)),
            sig_np=err(g_ln_np),  # already relative!
            S_pp=err(g_ln_pp),    # already relative!
        )

    for L in [10.0, 12.0]:
        res = propagate_all(L, 0.10, 0.10)
        print(f"\n--- Propagated Uncertainties at L = {L:.0f} fm (Strategy II, sigma_E2N = sigma_E3N = 0.10 MeV) ---")
        print(f"{'Observable':>22} | {'Total':>10} | {'From 2N':>10} | {'From 3N':>10}")
        for name, key, is_abs in [
            ("a_s (1S0)", "a_s", False),
            ("r_s (1S0)", "r_s", False),
            ("a_t (3S1)", "a_t", False),
            ("r_t (3S1)", "r_t", False),
            ("B_d (deuteron)", "B_d", False),
            ("a_nd^(3/2) [NLO]", "a_q", False),
            ("B(3H) [via KH-FV]", "B_3", False),
            ("a_nd^(1/2) [abs fm]", "a_d_abs", True),
            ("B(4He) [CG-SVM]", "B_4", False),
            ("sigma(np->d gamma)", "sig_np", False),
            ("S_pp(0) [solar pp]", "S_pp", False),
        ]:
            tot, c2, c3 = res[key]
            if is_abs:
                print(f"{name:>22} | {tot:7.4f} fm | {c2:7.4f} fm | {c3:7.4f} fm")
            else:
                print(f"{name:>22} | {100*tot:9.2f}% | {100*c2:9.2f}% | {100*c3:9.2f}%")

    # Master Quantitative Lattice-QCD Precision Budget Table (max sigma_E [keV] for 1%, 5%, 10% targets!)
    # Assuming equal per-level precision sigma_E2N = sigma_E3N = sigma_E (with 2N/3N split reported too)
    print("\n" + "=" * 78)
    print("MASTER QUANTITATIVE LATTICE-QCD PRECISION BUDGET TABLE (Physical m_pi, Strategy II)")
    print("Required per-level energy precision sigma_E [keV] to achieve 1%, 5%, 10% target:")
    print("=" * 78)
    for L in [10.0, 12.0]:
        res01 = propagate_all(L, 0.10, 0.10)  # at 100 keV
        print(f"\n[Box size L = {L:.0f} fm, m_pi*L = {MPI*L/HBARC:.2f}, M_3(L) = {fv3_data[L]['M3']:.3f}]")
        print(f"{'Observable':>22} | {'1% [keV]':>10} | {'5% [keV]':>10} | {'10% [keV]':>10} | {'Dominant source':>18}")
        rows = [
            ("a_s (1S0)", "a_s", False),
            ("r_s (1S0)", "r_s", False),
            ("a_t (3S1)", "a_t", False),
            ("r_t (3S1)", "r_t", False),
            ("B_d", "B_d", False),
            ("a_nd^(3/2)", "a_q", False),
            ("B(3H)", "B_3", False),
            ("B(4He)", "B_4", False),
            ("sigma(np->d gamma)", "sig_np", False),
            ("S_pp(0)", "S_pp", False),
        ]
        for name, key, _ in rows:
            tot, c2, c3 = res01[key]
            # Since tot is linear in sigma_E (at sigma_E = 100 keV):
            req_1 = 100.0 * (0.01 / tot)
            req_5 = 100.0 * (0.05 / tot)
            req_10 = 100.0 * (0.10 / tot)
            dom = "2N only" if c3 == 0.0 else ("3N-dominated" if c3 > c2 else "2N-dominated")
            print(f"{name:>22} | {req_1:10.2f} | {req_5:10.2f} | {req_10:10.2f} | {dom:>18}")

        # Also report a_nd^(1/2) for 0.05 fm and 0.10 fm absolute targets!
        tot_ad, c2_ad, c3_ad = res01['a_d_abs']
        dom_ad = "3N-dominated" if c3_ad > c2_ad else "2N-dominated"
        print(f"{'a_nd^(1/2) [0.05/0.1/0.2 fm]':>22} | {100*(0.05/tot_ad):10.2f} | {100*(0.10/tot_ad):10.2f} | {100*(0.20/tot_ad):10.2f} | {dom_ad:>18}")

    # EFT Truncation vs Lattice Error Crossover sigma_E^crit (L = 10 fm and 12 fm)
    print("\n--- EFT Truncation vs Lattice Error Crossover Thresholds sigma_E^crit [keV] ---")
    # EFT truncation estimates directly from our LO->NLO->NNLO computations:
    # - Quartet a_nd^(3/2): NLO truncation = |NNLO - NLO| = 0.205 fm (3.4%); NNLO = 0.08 fm (1.3%)
    # - Doublet a_nd^(1/2): NLO truncation = |NLO - LO|*(Q/Lam_b) ~ 0.470*(1/3) = 0.157 fm (actual NLO-exp = 0.216 fm)
    # - B(3H) (at fixed a_1/2): NLO truncation = |NLO - LO|*(1/3) = 0.240 MeV (2.8%) (actual NLO-exp = 0.311 MeV, 3.7%)
    # - B(4He) (LO Pionless EFT): LO cutoff spread + range ~ 10% (2.7 MeV); NLO ~ 3.5% (0.94 MeV)
    # - sigma(np->d gamma): NLO 1-body missing L1 = 9.1%; after fixing L1, NNLO ~ 1.0%
    eft_targets = [
        ("a_nd^(3/2) [NLO trunc 3.4%]", "a_q", (sec3['aq_NNLO'] - sec3['aq_NLO']) / sec3['aq_NLO'], False),
        ("a_nd^(3/2) [NNLO trunc 1.3%]", "a_q", abs(A_ND_Q_EXP - sec3['aq_NNLO']) / A_ND_Q_EXP, False),
        ("a_nd^(1/2) [NLO trunc 0.16 fm]", "a_d_abs", abs(sec3['ad_NLO'] - sec3['ad_LO']) / 3.0, True),
        ("B(4He) [LO trunc 10%]", "B_4", 0.10, False),
        ("B(4He) [NLO trunc 3.5%]", "B_4", 0.035, False),
        ("sigma(np->dg) [L1 scale 9.1%]", "sig_np", abs(1.0 - sec6['sig_NLO_1B']/SIG_NP_EXP), False),
        ("sigma(np->dg) [NNLO 1.0%]", "sig_np", 0.01, False),
    ]
    print(f"{'Observable & EFT floor':>32} | {'L=10 fm crit[keV]':>18} | {'L=12 fm crit[keV]':>18}")
    r10 = propagate_all(10.0, 0.10, 0.10)
    r12 = propagate_all(12.0, 0.10, 0.10)
    for label, key, floor_val, _ in eft_targets:
        c10 = 100.0 * (floor_val / r10[key][0])
        c12 = 100.0 * (floor_val / r12[key][0])
        print(f"{label:>32} | {c10:18.2f} | {c12:18.2f}")


def main():
    t_start = time.time()
    run_section_1()
    s1_s, s2_s, s1_t, s2_t = run_section_2()
    sec3 = run_section_3()
    fv3 = run_section_4()
    sec5 = run_section_5()
    sec6 = run_section_6()
    run_section_7(s2_s, s2_t, sec3, fv3, sec5, sec6)
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED. Total runtime: {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
