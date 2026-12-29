#!/usr/bin/env python3
"""
Verification Suite for Physics Commons Problem PC-006236 (PC-6236):
  "Scattering-amplitude formulation of dissipative energy absorption by
   black holes and neutron stars"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network).
Expected runtime: ~35-55 seconds. Exits 0 if and only if all assertions pass.

Verifies:
  PART A -- Weak-field Kerr Black Hole NLO O(G^7) Energy Absorption:
    A.1  Leading-order O(G^6) benchmark (2611.31377 Eq. (88) & 2411.03382v2 Eq. (83)).
    A.2  Closed-form generic-3D-spin F_{5,3}(gamma, chi, n_L, n_b, n_v):
         - vs. Schwarzschild-Marck geodesic + parallel-transported tetrad,
         - vs. independent isotropic-coordinate 3-way physical decomposition
           (1PM deflection + 1PM spin precession + 1PM boost / 2PM curvature).
    A.3  LO transverse absorptive impulse Delta p_{1,abs}^{(6)} . b_hat and
         kinematic Born cross-term separating -u_{1,in} . Delta p_{1,abs}^{(7)}
         from invariant mass change Delta M_1^{(7)}.
    A.4  Spin-even O(G^7 m_1^6 m_2^2 / |b|^7) coefficient F_{6,2}^{(even)} and
         full generic-spin comparison with arXiv:2411.03382v2 Eq. (86) (v1 Eq. (82)):
         - exact Eq. (28) (v1 Eq. (27)) values c_{5,1} = 64 i pi (3 chi^2+1)/(45 chi^4),
           c_{5,3} = 8 i pi (33 chi^2+16)/(45 chi^4),
         - exact algebraic proof that c_{5,1}, c_{5,3}, c_{5,5} encode (2 pi G m_1 omega)
           times the LO O(G^5) spin-odd amplitude via (w.a)^2 + xi z = |a|^2 omega^2,
         - generic-spin (non-aligned) numerical comparison of WEFT vs Eq. (86) with
           paper's c_{5,1}, c_{5,3} and with c_{5,1} = c_{5,3} = 0 (showing Eq. (86) with
           c_{5,1} = c_{5,3} = 0 reproduces WEFT to < 1e-13 across all generic spins),
         - closed-form parity-violating artifact Delta F_{c51,c53} and spatial-parity check.
    A.5  Spin-odd O(G^7 m_1^6 m_2^2 / |b|^7) coefficient F_{6,2}^{(odd)} via
         1PM Schwarzschild Teukolsky perturbation theory:
         - closed-form 1PM radial wave function R_1^up(x) ODE check,
         - exact +2*pi*M*|omega| - 2*pi*M*|omega| = 0 tail cancellation,
         - 0PM complex-contour match to 2602.05766 & 2611.31377,
         - contour-tilt invariance,
         - Newtonian Galilean invariance of all 5 generic-3D-spin structures,
         - 1PN Kerr BHPT shift (-1536/35, -21632/105, +12416/105, +19072/105, -135*pi/8),
         - relativistic table across gamma in [1.05, 2.5].

  PART B -- Viscous Nonrotating Neutron Star Near-f-Mode Matching & Hyperbolic Scattering:
    B.1  Analytical benchmarks: Newtonian uniform-density k_2^(1), M=0 spherical-Bessel
         proof of c_inc = 3/20, relativistic electric tidal spectrum Parseval check
         and Schwarzschild recovery.
    B.2  Four concrete 1.4 Msun relativistic neutron star EOSs (Poly_n1, SLy4, APR4, MPA1):
         TOV + static k_2^(0) + Savic-Vernizzi stratified k_2^(1), full GR polar
         Kruger-Ho-Andersson / Detweiler-Lindblom + Zerilli scattering phase,
         complex f-mode QNM vs 4PM Dyson-resummed EFT matching of gamma_{f,GW}.
    B.3  Optical-theorem GR shear (Cutler-Lindblom / Flowers-Itoh, 2611.30466 Eq. (76))
         and bulk (Sawyer 1989 modified-Urca) f-mode damping rates, barotropic vs
         stratified low-frequency shift k_{2,baro}^(1) / k_{2,strat}^(1), 4PM dissipative
         S-matrix inelasticity 1 - |S_tid|^2, and critical coupling T_crit^sh.
    B.4  Hyperbolic scattering deposited thermal energy Delta E_heat(b, gamma) and
         f-mode GW re-radiation Delta E_{GW,f}(b, gamma) WITH explicit straight-line
         validity range and quantified 1PM two-body orbital-deflection & self-field
         Sommerfeld error estimates:
         - [B.4a] Validated weak-deflection straight-line tables (chi_1PM <= 0.11 rad,
           1PM orbital error <= 23%) across cold shear, critical shear, and hot bulk
           regimes plus 4-EOS comparison at b/R = 30, gamma = 3.00.
         - [B.4b] Quarantined strong-deflection diagnostic table explaining why the
           previous submission's b/R = 5-20, gamma = 1.05-1.50 rows (including
           chi_1PM = 1.682 rad at b/R = 5, gamma = 1.05 and 0.841 rad at b/R = 10,
           gamma = 1.05) and its 40x-1127x headline lie outside straight-line validity.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq, root
from scipy.special import digamma, exp1, k1, kn, zeta as riemann_zeta

t_start_all = time.time()

# ============================================================================
# SHARED TENSOR / PHYSICAL CONSTANTS
# ============================================================================
ETA4 = np.diag([-1.0, 1.0, 1.0, 1.0])
EPS4 = np.zeros((4, 4, 4, 4))
for _a in range(4):
    for _b in range(4):
        for _c in range(4):
            for _d in range(4):
                if len({_a, _b, _c, _d}) == 4:
                    _arr = [_a, _b, _c, _d]
                    _inv = sum(_arr[i] > _arr[j] for i in range(4) for j in range(i + 1, 4))
                    EPS4[_a, _b, _c, _d] = 1.0 if _inv % 2 == 0 else -1.0
EPS4_UP = np.einsum('gmpq,pa,qb->gmab', EPS4, ETA4, ETA4)

EPS3 = np.zeros((3, 3, 3))
EPS3[0, 1, 2] = EPS3[1, 2, 0] = EPS3[2, 0, 1] = 1.0
EPS3[0, 2, 1] = EPS3[2, 1, 0] = EPS3[1, 0, 2] = -1.0

# Physical constants (CGS -> geometric km units with G = c = 1)
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
MSUN_G = 1.98847e33
MSUN_KM = G_CGS * MSUN_G / (C_CGS**2) / 1.0e5          # 1.476667... km
RHO_CGS_TO_KM2 = (G_CGS / C_CGS**2) * 1.0e10           # g/cm^3 -> km^-2
P_CGS_TO_KM2   = (G_CGS / C_CGS**4) * 1.0e10           # dyn/cm^2 -> km^-2
ETA_CGS_TO_KM1 = (G_CGS / C_CGS**3) * 1.0e5            # g/(cm s) -> km^-1
KM1_TO_RADS    = C_CGS / 1.0e5                         # km^-1 -> rad/s
KM1_TO_HZ      = KM1_TO_RADS / (2.0 * np.pi)           # km^-1 -> Hz


# ############################################################################
# PART A: KERR BLACK HOLE NLO O(G^7) DISSIPATIVE ENERGY ABSORPTION
# ############################################################################
print("=" * 78)
print("PART A: WEAK-FIELD KERR BLACK HOLE NLO O(G^7) ENERGY ABSORPTION")
print("=" * 78)

def phi_derivs_vec(x, y, z):
    """2nd, 3rd, and 4th spatial derivatives of 1/r for 1D arrays x, y, z."""
    rv = np.stack([x, y, z], axis=-1)
    r2 = np.sum(rv**2, axis=-1)
    r = np.sqrt(r2)
    d = np.eye(3)
    d2 = (3.0 * rv[:, :, None] * rv[:, None, :] - r2[:, None, None] * d[None, :, :]) / (r**5)[:, None, None]
    r3 = rv[:, :, None, None] * rv[:, None, :, None] * rv[:, None, None, :]
    sym1 = (
        rv[:, :, None, None] * d[None, None, :, :]
        + rv[:, None, :, None] * d[None, :, None, :]
        + rv[:, None, None, :] * d[None, :, :, None]
    )
    d3 = (-15.0 * r3 + 3.0 * r2[:, None, None, None] * sym1) / (r**7)[:, None, None, None]
    r4 = r3[:, :, :, :, None] * rv[:, None, None, None, :]
    sym2 = (
        rv[:, :, None, None, None] * rv[:, None, :, None, None] * d[None, None, None, :, :]
        + rv[:, :, None, None, None] * rv[:, None, None, :, None] * d[None, None, :, None, :]
        + rv[:, :, None, None, None] * rv[:, None, None, None, :] * d[None, None, :, :, None]
        + rv[:, None, :, None, None] * rv[:, None, None, :, None] * d[None, :, None, None, :]
        + rv[:, None, :, None, None] * rv[:, None, None, None, :] * d[None, :, None, :, None]
        + rv[:, None, None, :, None] * rv[:, None, None, None, :] * d[None, :, :, None, None]
    )
    sym0 = (
        d[None, :, :, None, None] * d[None, None, None, :, :]
        + d[None, :, None, :, None] * d[None, None, :, None, :]
        + d[None, :, None, None, :] * d[None, None, :, :, None]
    )
    d4 = (105.0 * r4 - 15.0 * r2[:, None, None, None, None] * sym2 + 3.0 * (r2**2)[:, None, None, None, None] * sym0) / (r**9)[:, None, None, None, None]
    return d2, d3, d4

def make_R_batch(D2):
    lead = D2.shape[:-2]
    R = np.zeros(lead + (4, 4, 4, 4))
    R[..., 0, 1:, 0, 1:] = -D2
    R[..., 1:, 0, 1:, 0] = -D2
    R[..., 0, 1:, 1:, 0] = D2
    R[..., 1:, 0, 0, 1:] = D2
    d = np.eye(3)
    R[..., 1:, 1:, 1:, 1:] = -(
        np.einsum('ik,...jl->...ijkl', d, D2)
        + np.einsum('jl,...ik->...ijkl', d, D2)
        - np.einsum('il,...jk->...ijkl', d, D2)
        - np.einsum('jk,...il->...ijkl', d, D2)
    )
    return R

def stf3_vec(T):
    S = (
        T + np.swapaxes(T, 2, 3) + np.swapaxes(T, 1, 2)
        + np.transpose(T, (0, 2, 3, 1)) + np.transpose(T, (0, 3, 1, 2)) + np.swapaxes(T, 1, 3)
    ) / 6.0
    tr = np.einsum('niik->nk', S)
    d = np.eye(3)
    return S - 0.2 * (
        d[None, :, :, None] * tr[:, None, None, :]
        + d[None, :, None, :] * tr[:, None, :, None]
        + d[None, None, :, :] * tr[:, :, None, None]
    )

def flat_tidal_tensors(tau_arr, gamma):
    p = np.sqrt(gamma**2 - 1.0)
    N = tau_arr.shape[0]
    x = np.ones(N); y = p * tau_arr; z = np.zeros(N)
    d2, d3, d4 = phi_derivs_vec(x, y, z)
    R = make_R_batch(d2)
    dR = np.zeros((N, 4, 4, 4, 4, 4))
    dR[:, 1:] = make_R_batch(d3)
    dotR = p * dR[:, 2]
    dot_dR = np.zeros((N, 4, 4, 4, 4, 4))
    dot_dR[:, 1:] = p * make_R_batch(d4[:, 1])
    u = np.array([gamma, 0.0, p, 0.0])
    e = np.array([[0.0, 1.0, 0.0, 0.0], [p, 0.0, gamma, 0.0], [0.0, 0.0, 0.0, 1.0]])
    E = np.einsum('ia,jb,c,d,zacbd->zij', e, e, u, u, R, optimize=True)
    dotE = np.einsum('ia,jb,c,d,zacbd->zij', e, e, u, u, dotR, optimize=True)
    B = 0.5 * np.einsum('im,jn,g,d,gmab,zabnd->zij', e, e, u, u, EPS4_UP, R, optimize=True)
    dotB = 0.5 * np.einsum('im,jn,g,d,gmab,zabnd->zij', e, e, u, u, EPS4_UP, dotR, optimize=True)
    E3 = stf3_vec(np.einsum('il,ja,kb,c,d,zlacbd->zijk', e, e, e, u, u, dR, optimize=True))
    dotE3 = stf3_vec(np.einsum('il,ja,kb,c,d,zlacbd->zijk', e, e, e, u, u, dot_dR, optimize=True))
    B3 = stf3_vec(0.5 * np.einsum('il,jm,kn,g,d,gmab,zlabnd->zijk', e, e, e, u, u, EPS4_UP, dR, optimize=True))
    dotB3 = stf3_vec(0.5 * np.einsum('il,jm,kn,g,d,gmab,zlabnd->zijk', e, e, e, u, u, EPS4_UP, dot_dR, optimize=True))
    return E, dotE, B, dotB, E3, dotE3, B3, dotB3, dR

def LO_dM1_formula(gamma, chi, nb, nv, nL):
    """LO O(G^6 m_1^5 m_2^2 / b^6) formula (2611.31377 Eq. (88); 2411.03382v2 Eq. (83))."""
    return (np.pi * chi * nL * gamma / 8.0) * (
        (3.0 - 7.0 * gamma**2)
        + (3.0 * chi**2 / 8.0) * (99.0 - 75.0 * nb**2 - 110.0 * nL**2 + 21.0 * (5.0 * nb**2 + 5.0 * nL**2 - 6.0) * gamma**2)
    )

def F53_analytic(gamma, chi, nb, nv, nL):
    """Closed-form generic-3D-spin F_{5,3}(gamma, chi, nb, nv, nL) at O(G^7 m_1^5 m_2^3 / b^7)."""
    g2 = gamma**2
    g4 = g2**2
    p2 = g2 - 1.0
    C1   = -(256.0 * gamma / (1575.0 * p2)) * (160.0 * g4 - 104.0 * g2 + 7.0)
    C30  = -(64.0  * gamma / (175.0  * p2)) * (480.0 * g4 - 452.0 * g2 + 41.0)
    C3L  =  (64.0  * gamma / (35.0   * p2)) * (80.0  * g4 - 92.0  * g2 + 9.0)
    C3b  =  (64.0  * gamma / (35.0   * p2)) * (80.0  * g4 - 72.0  * g2 + 7.0)
    C3bv = -(45.0 * np.pi * g2 / (32.0 * p2)) * (7.0 * g2 - 5.0)
    return chi * nL * C1 + (chi**3) * nL * (C30 + C3L * nL**2 + C3b * nb**2 + C3bv * nb * nv)

# --- A.1: LO benchmark check ---
print("\n[A.1] Leading-Order O(G^6) Kerr Absorption Benchmark (2611.31377 Eq. (88))")
_xi, _wi = np.polynomial.legendre.leggauss(140)
_th = 0.5 * np.pi * _xi; _wth = 0.5 * np.pi * _wi
max_err_lo = 0.0
for gamma, chi, raw in [(1.5, 0.7, [0, 0, 1]), (2.2, 0.85, [0.41, -0.57, 0.71])]:
    p = np.sqrt(gamma**2 - 1.0)
    tau = np.tan(_th) / p; dtau_w = _wth / (p * np.cos(_th)**2)
    E, dotE, B, dotB, _, _, _, _, _ = flat_tidal_tensors(tau, gamma)
    nb, nv, nL = np.array(raw) / np.linalg.norm(raw)
    s = np.array([-nb, nv, nL]); hS = np.einsum('ijk,k->ij', EPS3, s)
    f01 = (16.0 * chi / 45.0) * (1.0 + 3.0 * chi**2); f03 = -(4.0 * chi**3 / 3.0)
    def _rate_lo(T, dT):
        return 0.5 * (f01 * np.einsum('nij,nik,jk->n', dT, T, hS) + f03 * np.einsum('nik,njl,i,j,kl->n', dT, T, s, s, hS))
    val_num = np.sum(dtau_w * (_rate_lo(E, dotE) + _rate_lo(B, dotB)))
    val_ref = LO_dM1_formula(gamma, chi, nb, nv, nL)
    rel = abs(val_num - val_ref) / abs(val_ref)
    max_err_lo = max(max_err_lo, rel)
    print(f"  gamma={gamma:.1f}, chi={chi:.2f}, s=({nb:+.2f},{nv:+.2f},{nL:+.2f}): WEFT={val_num:+.10f}, ref={val_ref:+.10f}, rel={rel:.2e}")
assert max_err_lo < 1e-13
print("  -> PASS (max rel_err < 1e-13)")

# --- A.2: Schwarzschild-Marck geodesic & Isotropic 3-way verification of F_{5,3} ---
print("\n[A.2] Closed-Form Generic-3D-Spin F_{5,3} Verification (Marck + Isotropic Decomposition)")

def schw_marck_dM1(gamma, chi, nb, nv, nL, eps2):
    """Schwarzschild geodesic + Marck (1983) parallel-transported tidal tetrad integration."""
    p = np.sqrt(gamma**2 - 1.0)
    L = p
    u_max = brentq(lambda u: 2.0 * eps2 * u**3 - u**2 + (2.0 * eps2 / L**2) * u + 1.0, 0.5, 1.5, xtol=1e-15)
    def Q_poly(u):
        return (u_max + u) - 2.0 * eps2 * (u**2 + u_max * u + u_max**2 + 1.0 / L**2)

    xi_q, wi_q = np.polynomial.legendre.leggauss(120)
    a_grid = 0.25 * np.pi * (xi_q + 1.0)
    w_a = 0.25 * np.pi * wi_q
    u_g = u_max * np.sin(a_grid)**2
    sqQ = np.sqrt(Q_poly(u_g))
    Psi_0 = np.sum(w_a * (2.0 * np.sqrt(u_max) * np.sin(a_grid) * gamma) / ((1.0 + (L * u_g)**2) * sqQ))
    dPsi = Psi_0 - 0.5 * np.pi
    s1 = -nb * np.cos(dPsi) + nv * np.sin(dPsi)
    s2 =  nb * np.sin(dPsi) + nv * np.cos(dPsi)
    s3 = nL
    s = np.array([s1, s2, s3])
    hS = np.einsum('ijk,k->ij', EPS3, s)
    f01 = (16.0 * chi / 45.0) * (1.0 + 3.0 * chi**2)
    f03 = -(4.0 * chi**3 / 3.0)

    def dPsi_da(a, y):
        u = u_max * np.sin(a)**2
        return [-(2.0 * np.sqrt(u_max) * np.sin(a) * gamma) / ((1.0 + (L * u)**2) * np.sqrt(Q_poly(u)))]
    sol_psi = solve_ivp(dPsi_da, [0.5 * np.pi, 0.0], [0.0], method='DOP853', rtol=1e-13, atol=1e-15, dense_output=True)
    total = 0.0
    for a, wa in zip(a_grid, w_a):
        u = u_max * np.sin(a)**2
        if u < 1e-15:
            continue
        sqQ_v = np.sqrt(Q_poly(u))
        dPsi_dtau = gamma * L * (u**2) / (1.0 + (L * u)**2)
        du_dtau_mag = L * (u**2) * np.sqrt(u_max - u) * sqQ_v
        dtau_da = 2.0 * np.sqrt(u_max) * np.sin(a) / (L * (u**2) * sqQ_v)
        Psi_abs = sol_psi.sol(a)[0]

        for leg_sgn in (-1.0, +1.0):
            Psi = leg_sgn * Psi_abs
            du_dt = -leg_sgn * du_dtau_mag
            cP, sP = np.cos(Psi), np.sin(Psi)
            k2 = 1.0 + (L * u)**2
            sk = np.sqrt(k2)
            u3 = u**3
            E = np.array([
                [u3 * (1.0 - 3.0 * k2 * cP**2), -3.0 * u3 * k2 * sP * cP, 0.0],
                [-3.0 * u3 * k2 * sP * cP, u3 * (1.0 - 3.0 * k2 * sP**2), 0.0],
                [0.0, 0.0, u3 * (1.0 + 3.0 * (L * u)**2)]
            ])
            B = np.array([
                [0.0, 0.0, -3.0 * L * (u**4) * sk * cP],
                [0.0, 0.0, -3.0 * L * (u**4) * sk * sP],
                [-3.0 * L * (u**4) * sk * cP, -3.0 * L * (u**4) * sk * sP, 0.0]
            ])
            du3 = 3.0 * u**2
            dk2 = 2.0 * (L**2) * u
            d_u3k2 = du3 * k2 + u3 * dk2
            dE = np.array([
                [(du3 - 3.0 * d_u3k2 * cP**2) * du_dt + (6.0 * u3 * k2 * sP * cP) * dPsi_dtau,
                 (-3.0 * d_u3k2 * sP * cP) * du_dt + (-3.0 * u3 * k2 * (cP**2 - sP**2)) * dPsi_dtau, 0.0],
                [(-3.0 * d_u3k2 * sP * cP) * du_dt + (-3.0 * u3 * k2 * (cP**2 - sP**2)) * dPsi_dtau,
                 (du3 - 3.0 * d_u3k2 * sP**2) * du_dt + (-6.0 * u3 * k2 * sP * cP) * dPsi_dtau, 0.0],
                [0.0, 0.0, (du3 * (1.0 + 3.0 * (L * u)**2) + u3 * 6.0 * (L**2) * u) * du_dt]
            ])
            d_u4sk = (4.0 * u**3 * sk + (u**4) * (L**2 * u / sk))
            dB13 = -3.0 * L * (d_u4sk * cP * du_dt - (u**4) * sk * sP * dPsi_dtau)
            dB23 = -3.0 * L * (d_u4sk * sP * du_dt + (u**4) * sk * cP * dPsi_dtau)
            dB = np.array([[0.0, 0.0, dB13], [0.0, 0.0, dB23], [dB13, dB23, 0.0]])

            def _rate(T, dT):
                return 0.5 * (f01 * np.einsum('ij,ik,jk->', dT, T, hS) + f03 * np.einsum('ik,jl,i,j,kl->', dT, T, s, s, hS))
            total += wa * dtau_da * (_rate(E, dE) + _rate(B, dB))
    return total

def extract_F53_marck(gamma, chi, nb, nv, nL):
    h = 2e-4
    fp1 = schw_marck_dM1(gamma, chi, nb, nv, nL, +h)
    fm1 = schw_marck_dM1(gamma, chi, nb, nv, nL, -h)
    fp2 = schw_marck_dM1(gamma, chi, nb, nv, nL, +2.0 * h)
    fm2 = schw_marck_dM1(gamma, chi, nb, nv, nL, -2.0 * h)
    return (8.0 * (fp1 - fm1) - (fp2 - fm2)) / (12.0 * h)

max_err_f53 = 0.0
for gamma, chi, raw in [
    (1.2, 0.65, [0.0, 0.0, 1.0]),
    (1.5, 0.73, [0.41, -0.57, 0.71]),
    (2.2, 0.85, [0.5, 0.5, 1.0 / np.sqrt(2.0)]),
]:
    nb, nv, nL = np.array(raw) / np.linalg.norm(raw)
    v_num = extract_F53_marck(gamma, chi, nb, nv, nL)
    v_ana = F53_analytic(gamma, chi, nb, nv, nL)
    rel = abs(v_num - v_ana) / abs(v_ana)
    max_err_f53 = max(max_err_f53, rel)
    print(f"  [Marck] g={gamma:.1f}, chi={chi:.2f}, s=({nb:+.2f},{nv:+.2f},{nL:+.2f}): num={v_num:+.10f}, ana={v_ana:+.10f}, rel={rel:.2e}")
assert max_err_f53 < 1e-8

def iso_metric_riemann(pos, M):
    rho = np.linalg.norm(pos); n = pos / rho; m = M / (2.0 * rho)
    f = ((1.0 - m) / (1.0 + m))**2
    lnf_p = 4.0 * m / (rho * (1.0 - m**2))
    fp = f * lnf_p
    h = (1.0 + m)**4
    lnh_p = -4.0 * m / (rho * (1.0 + m))
    g = np.diag([-f, h, h, h]); ginv = np.diag([-1.0 / f, 1.0 / h, 1.0 / h, 1.0 / h])
    Gam = np.zeros((4, 4, 4)); d3 = np.eye(3)
    for i in range(3):
        Gam[0, 0, i + 1] = Gam[0, i + 1, 0] = 0.5 * lnf_p * n[i]
        Gam[i + 1, 0, 0] = 0.5 * (fp / h) * n[i]
        for j in range(3):
            for k in range(3):
                Gam[i + 1, j + 1, k + 1] = 0.5 * lnh_p * (d3[i, j] * n[k] + d3[i, k] * n[j] - d3[j, k] * n[i])
    r_schw = rho * np.sqrt(h); q = M / (r_schw**3)
    R = np.zeros((4, 4, 4, 4)); P = d3 - 3.0 * np.outer(n, n)
    R[0, 1:, 0, 1:] = R[1:, 0, 1:, 0] = f * h * q * P
    R[0, 1:, 1:, 0] = R[1:, 0, 0, 1:] = -f * h * q * P
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    val = 2.0 * (d3[i, k] * d3[j, l] - d3[i, l] * d3[j, k]) - 3.0 * (
                        d3[i, k] * n[j] * n[l] + d3[j, l] * n[i] * n[k] - d3[i, l] * n[j] * n[k] - d3[j, k] * n[i] * n[l]
                    )
                    R[i + 1, j + 1, k + 1, l + 1] = (h**2) * q * val
    return g, ginv, Gam, R

def iso_1PM_decomp(gamma, chi, nb, nv, nL, eps2=1e-5):
    p = np.sqrt(gamma**2 - 1.0)
    xi_i, wi_i = np.polynomial.legendre.leggauss(72)
    th_i = 0.5 * np.pi * xi_i; w_i = 0.5 * np.pi * wi_i
    def _eval(e, mode):
        lx = 1.0 if mode in ("full", "traj") else 0.0
        ls = 1.0 if mode in ("full", "spin") else 0.0
        lg = 1.0 if mode in ("full", "curv") else 0.0
        def _st(tv):
            r0 = np.sqrt(1.0 + (p * tv)**2)
            pos = np.array([1.0 + (e * lx) * (-(2.0 * gamma**2 - 1.0) / p**2) * (r0 + p * tv),
                            p * tv + (e * lx) * (1.0 / p**2) * np.arcsinh(p * tv), 0.0])
            if abs(e) > 0 and lg == 1.0:
                g, ginv, Gam, Rraw = iso_metric_riemann(pos, e); R = Rraw / e
            else:
                g = np.diag([-1.0, 1.0, 1.0, 1.0]); ginv = g; Gam = np.zeros((4, 4, 4))
                rho = np.linalg.norm(pos); nv3 = pos / rho; q = 1.0 / rho**3; d3 = np.eye(3)
                R = np.zeros((4, 4, 4, 4)); P = d3 - 3.0 * np.outer(nv3, nv3)
                R[0, 1:, 0, 1:] = R[1:, 0, 1:, 0] = q * P
                R[0, 1:, 1:, 0] = R[1:, 0, 0, 1:] = -q * P
                for i in range(3):
                    for j in range(3):
                        for k in range(3):
                            for l in range(3):
                                val = 2.0 * (d3[i, k] * d3[j, l] - d3[i, l] * d3[j, k]) - 3.0 * (
                                    d3[i, k] * nv3[j] * nv3[l] + d3[j, l] * nv3[i] * nv3[k]
                                    - d3[i, l] * nv3[j] * nv3[k] - d3[j, k] * nv3[i] * nv3[l]
                                )
                                R[i + 1, j + 1, k + 1, l + 1] = q * val
            u = np.array([gamma + (e * lg) * (2.0 * gamma / r0),
                          (e * lx) * (-(2.0 * gamma**2 - 1.0) / p) * (1.0 + p * tv / r0),
                          p + (e * lg) * (1.0 / (p * r0)), 0.0])
            s = np.array([p * nv + (e * ls) * ((gamma * nb / p) * (1.0 + p * tv / r0) + ((2.0 * gamma**2 - 1.0) * nv / p) / r0),
                          -nb + (e * ls) * (-2.0 * gamma * nv * (1.0 + p * tv / r0) + nb / r0),
                          gamma * nv + (e * ls) * (-nb * (1.0 + p * tv / r0)),
                          nL + (e * ls) * (-nL / r0)])
            return g, ginv, Gam, R, u, s
        def _EB(g, ginv, R, u):
            E = np.einsum('acbd,c,d->ab', R, u, u)
            B = 0.5 * np.einsum('caef,eg,fh,ghbd,c,d->ab', np.sqrt(-np.linalg.det(g)) * EPS4, ginv, ginv, R, u, u, optimize=True)
            return E, B
        tot = 0.0
        for th, w in zip(th_i, w_i):
            tv = np.tan(th) / p; r0 = np.sqrt(1.0 + (p * tv)**2); h = 1e-6 * r0 / p
            g, ginv, Gam, R, u, s = _st(tv)
            E, B = _EB(g, ginv, R, u)
            gp, ginvp, _, Rp, up, _ = _st(tv + h); Ep, Bp = _EB(gp, ginvp, Rp, up)
            gm, ginvm, _, Rm, um, _ = _st(tv - h); Em, Bm = _EB(gm, ginvm, Rm, um)
            Gu = np.einsum('cad,d->ca', Gam, u)
            DE = (Ep - Em) / (2.0 * h) - np.einsum('ca,cb->ab', Gu, E) - np.einsum('cb,ac->ab', Gu, E)
            DB = (Bp - Bm) / (2.0 * h) - np.einsum('ca,cb->ab', Gu, B) - np.einsum('cb,ac->ab', Gu, B)
            eps_c = -(1.0 / np.sqrt(-np.linalg.det(g))) * EPS4
            ul = g @ u; sl = g @ s
            def _c4(T, DT):
                t1 = np.einsum('abcd,a,bc,d->', eps_c, ul, T @ ginv @ DT, sl, optimize=True)
                t2 = np.einsum('abcd,a,b,c,d->', eps_c, ul, T @ s, DT @ s, sl, optimize=True)
                return (1.0 + 3.0 * chi**2) * t1 - 3.75 * chi**2 * t2
            tot += w * (1.0 / (p * np.cos(th)**2)) * (-(8.0 / 45.0) * chi * (_c4(E, DE) + _c4(B, DB)))
        return tot
    out = {}
    for m in ("full", "traj", "spin", "curv"):
        out[m] = (_eval(+eps2, m) - _eval(-eps2, m)) / (2.0 * eps2)
    return out

_nb, _nv, _nL = np.array([0.41, -0.57, 0.71]) / np.linalg.norm([0.41, -0.57, 0.71])
iso_res = iso_1PM_decomp(1.5, 0.7, _nb, _nv, _nL)
ana_iso = F53_analytic(1.5, 0.7, _nb, _nv, _nL)
sum_iso = iso_res["traj"] + iso_res["spin"] + iso_res["curv"]
print(f"  [Isotropic g=1.5, chi=0.7] traj={iso_res['traj']:+.6f}, spin={iso_res['spin']:+.6f}, curv+boost={iso_res['curv']:+.6f}")
print(f"    SUM={sum_iso:+.10f}, FULL={iso_res['full']:+.10f}, analytic={ana_iso:+.10f} (rel={abs(iso_res['full']-ana_iso)/abs(ana_iso):.2e})")
assert abs(iso_res["full"] - ana_iso) / abs(ana_iso) < 1e-6
assert abs(sum_iso - ana_iso) / abs(ana_iso) < 1e-6
print("  -> PASS (Marck rel_err < 1e-8, isotropic gauge-invariance & 3-way split rel_err < 1e-6)")

# --- A.3: LO Transverse Absorptive Impulse & Kinematic Born Cross-Term ---
print("\n[A.3] LO Transverse Absorptive Impulse Delta p_{1,abs}^{(6)} . b_hat")
max_err_imp = 0.0
for gamma, chi, raw in [(1.5, 0.7, [0.41, -0.57, 0.71]), (2.2, 0.85, [0.5, 0.5, 1.0 / np.sqrt(2.0)])]:
    p = np.sqrt(gamma**2 - 1.0)
    tau = np.tan(_th) / p; dtau_w = _wth / (p * np.cos(_th)**2)
    E, _, B, _, _, _, _, _, dR = flat_tidal_tensors(tau, gamma)
    u = np.array([gamma, 0.0, p, 0.0])
    e_tet = np.array([[gamma, 0, p, 0], [0, 1, 0, 0], [p, 0, gamma, 0], [0, 0, 0, 1]], dtype=float)
    e_sp = e_tet[1:]
    dE = np.einsum('Af,ia,jb,c,d,zfacbd->zAij', e_tet, e_sp, e_sp, u, u, dR, optimize=True)
    dB = 0.5 * np.einsum('Af,im,jn,g,d,gmab,zfabnd->zAij', e_tet, e_sp, e_sp, u, u, EPS4_UP, dR, optimize=True)
    nb, nv, nL = np.array(raw) / np.linalg.norm(raw)
    s = np.array([-nb, nv, nL]); hS = np.einsum('ijk,k->ij', EPS3, s)
    f01 = (16.0 * chi / 45.0) * (1.0 + 3.0 * chi**2); f03 = -(4.0 * chi**3 / 3.0)
    def _mkQ(T):
        Q = f01 * np.einsum('zak,bk->zab', T, hS) + f03 * np.einsum('a,zl,bl->zab', s, np.einsum('zjl,j->zl', T, s), hS)
        return 0.5 * (Q + np.swapaxes(Q, 1, 2))
    QE, QB = _mkQ(E), _mkQ(B)
    dp = np.array([np.sum(dtau_w * ((+0.5 if A == 0 else -0.5) * (np.einsum('zij,zij->z', QE, dE[:, A]) + np.einsum('zij,zij->z', QB, dB[:, A])))) for A in range(4)])
    dp_b_num = -dp[1]  # e_x = -b_hat
    dp_b_ana = (15.0 * np.pi / 32.0) * ((2.0 * gamma**2 - 1.0) / p) * (chi**3) * nL * nb * nv
    u2_dot_dp = -gamma * dp[0] - p * dp[2]
    rel_b = abs(dp_b_num - dp_b_ana) / abs(dp_b_ana)
    max_err_imp = max(max_err_imp, rel_b, abs(u2_dot_dp) / abs(dp[0]))
    print(f"  g={gamma:.1f}, chi={chi:.2f}: dp.b_hat num={dp_b_num:+.10f}, ana={dp_b_ana:+.10f} (rel={rel_b:.2e}) | u2.dp={u2_dot_dp:+.2e}, dp.L={dp[3]:+.2e}")
assert max_err_imp < 1e-12
print("  -> PASS (transverse impulse & u_2.Delta p_abs = 0 verified to < 1e-12)")

# --- A.4: Spin-Even F_{6,2}^{(even)} & Full Generic-Spin Comparison with 2411.03382v2 Eq. (86) ---
print("\n[A.4] Spin-Even F_{6,2}^{(even)} & Generic-Spin Comparison with arXiv:2411.03382v2 Eq. (86)")

def eval_F62_even_weft(gamma, chi, nb, nv, nL):
    """Independent WEFT evaluation using local O(omega) operators of 2212.13095 & 2307.10391 Eq. (4.11)."""
    p = np.sqrt(gamma**2 - 1.0)
    tau = np.tan(_th) / p; dtau_w = _wth / (p * np.cos(_th)**2)
    E, dotE, B, dotB, E3, dotE3, B3, dotB3, _ = flat_tidal_tensors(tau, gamma)
    kap = np.sqrt(1.0 - chi**2)
    B1 = np.imag(digamma(3.0 + 1j * chi / kap))
    B2 = np.imag(digamma(3.0 + 2j * chi / kap))
    f01 = (16.0 * chi / 45.0) * (1.0 + 3.0 * chi**2); f03 = -(4.0 * chi**3 / 3.0)
    f10 = (16.0 / 405.0) * (9 + 9 * kap + 97 * chi**2 + 117 * kap * chi**2 - 6 * chi**4 + 54 * kap * chi**4 + 36 * chi * B2 + 108 * chi**3 * B2)
    f12 = -(8.0 / 135.0) * (115 * chi**2 + 135 * kap * chi**2 + 5 * chi**4 + 90 * kap * chi**4 - 24 * chi * B1 + 18 * chi**3 * B1 + 48 * chi * B2 + 144 * chi**3 * B2)
    f14 = (8.0 / 135.0) * (20 * chi**4 + 45 * kap * chi**4 - 24 * chi * B1 + 18 * chi**3 * B1 + 12 * chi * B2 + 36 * chi**3 * B2)
    s = np.array([-nb, nv, nL]); hS = np.einsum('ijk,k->ij', EPS3, s)
    def _rq(dT):
        dTs = np.einsum('nij,j->ni', dT, s)
        return 0.5 * (f10 * np.einsum('nij,nij->n', dT, dT) + f12 * np.einsum('ni,ni->n', dTs, dTs) + f14 * (np.einsum('i,ni->n', s, dTs)**2))
    def _rm(T, dT, O, dO, sgn):
        m1 = np.einsum('zmrs,zar,m,as->z', O, dT, s, hS) - np.einsum('zmrs,zar,m,as->z', dO, T, s, hS)
        m3 = np.einsum('zarl,zms,m,a,r,sl->z', O, dT, s, s, s, hS) - np.einsum('zarl,zms,m,a,r,sl->z', dO, T, s, s, s, hS)
        return 0.5 * sgn * (2.0 / 3.0) * chi * (f01 * m1 + f03 * m3)
    return np.sum(dtau_w * (_rq(dotE) + _rq(dotB) + _rm(E, dotE, B3, dotB3, +1.0) + _rm(B, dotB, E3, dotE3, -1.0)))

def coeffs_2411_eqs27_32(chi, zero_tail=False):
    """Exact Compton coefficients c_{4,i}, c_{5,i} from arXiv:2411.03382v2 Eqs. (27)-(32) (v1 Eqs. (26)-(31))."""
    kap = np.sqrt(1.0 - chi**2)
    th = np.tanh(np.pi * chi / kap); ct = 1.0 / th
    c2th = 1.0 / np.tanh(2.0 * np.pi * chi / kap); csch2 = 1.0 / np.sinh(2.0 * np.pi * chi / kap)
    c41 = 4j * (9.0 * chi**2 + 8.0) / (45.0 * chi**3)
    c42 = 32j * (3.0 * chi**2 + 1.0) / (45.0 * chi**3)
    if zero_tail:
        c51 = 0.0j
        c53 = 0.0j
    else:
        # Exact Eq. (28) of arXiv:2411.03382v2 (and Eq. (27) of v1):
        c51 = 64j * np.pi * (3.0 * chi**2 + 1.0) / (45.0 * chi**4)
        c53 = 8j * np.pi * (33.0 * chi**2 + 16.0) / (45.0 * chi**4)
    c52 = (32j / (135.0 * chi**5)) * (3.0 * np.pi * (3.0 * chi**2 + 1.0) * chi * th * (ct**2 + 1.0) + 6.0 * chi**4 + 35.0 * chi**2 + 3.0)
    c54 = (8j / (135.0 * chi**5)) * (9.0 * np.pi * (7.0 * chi**2 + 4.0) * chi * c2th + 3.0 * np.pi * (4.0 - 3.0 * chi**2) * chi * csch2 + 9.0 * chi**4 + 157.0 * chi**2 + 24.0)
    c56 = (4j / (135.0 * chi**5)) * (3.0 * np.pi * chi * th * (5.0 * ct**2 + 3.0 * chi**2 + 1.0) + 34.0 * chi**2 + 24.0 + 9.0 * kap**5)
    c57 = -8j * (9.0 * chi**2 + 8.0) / (135.0 * chi**3)
    c58 = -64j * (3.0 * chi**2 + 1.0) / (135.0 * chi**3)
    return dict(c41=c41, c42=c42, c51=c51, c52=c52, c53=c53, c54=c54, c56=c56, c57=c57, c58=c58)

def F62_2411_eq86_generic(sigma, chi, nb, nv, nL, zero_tail=False):
    """
    Full generic-spin fifth-order mass change Eq. (86) of arXiv:2411.03382v2 (Eq. (82) of v1),
    using Table II coefficients {}_{-2}A_{5,1..9} and Eqs. (28)-(32), in units of G^7 m_1^6 m_2^2 / |b|^7.
    """
    c = coeffs_2411_eqs27_32(chi, zero_tail=zero_tail)
    c51, c52, c53, c54, c56, c57, c58 = c["c51"], c["c52"], c["c53"], c["c54"], c["c56"], c["c57"], c["c58"]
    s = sigma; s2 = s**2; s4 = s**4
    A = {}
    A[1] = -np.pi * (s2 - 1.0) * (21.0 * s4 * c56 - 28.0 * s2 * c56 - 14.0 * s2 * c57 + (7.0 * s2 - 6.0) * c54 + 5.0 * c52 + 8.0 * c56 + 4.0 * c57 - 2.0 * c58) / 1024.0
    A[2] =  7.0 * np.pi * s * (s2 - 1.0) * ((3.0 * s2 - 7.0) * c51 + (4.0 - 3.0 * s2) * c53) / 1024.0
    A[3] =  np.pi * ((46.0 - 42.0 * s2) * c52 - 7.0 * (3.0 * s4 - 10.0 * s2 + 7.0) * c54 + 2.0 * ((9.0 - 21.0 * s4) * c57 + (21.0 * s4 - 49.0 * s2 + 26.0) * c56 - 8.0 * c58)) / 1024.0
    A[4] = -7.0 * np.pi * s * (3.0 * s2 - 5.0) * (2.0 * c51 - c53) / 1024.0
    A[5] = -7.0 * np.pi * (3.0 * s2 * c56 - 6.0 * s2 * c57 + 6.0 * s2 * c58 + (3.0 * s2 - 7.0) * c52 + (7.0 - 3.0 * s2) * c54 - 7.0 * c56 - 2.0 * c57 + 2.0 * c58) / 1024.0
    A[6] =  np.pi * (s2 - 1.0) * ((7.0 * s2 - 11.0) * c54 - 2.0 * ((7.0 * s2 - 6.0) * c56 + (7.0 * s2 - 3.0) * c57 + 2.0 * c58) + 10.0 * c52) / 1024.0
    A[7] =  21.0 * np.pi * s * (s2 - 1.0) * (2.0 * c51 - c53) / 1024.0
    A[8] =  np.pi * (21.0 * s2 * c56 + (21.0 * s2 - 23.0) * c52 + (23.0 - 21.0 * s2) * c54 - 23.0 * c56 - 8.0 * c57 + 8.0 * c58) / 512.0
    A[9] = -np.pi * (s2 - 1.0) * (5.0 * c52 - 5.0 * c54 + 5.0 * c56 + 2.0 * c57 - 2.0 * c58) / 1024.0

    p = np.sqrt(s2 - 1.0)
    S_mag = chi
    E_pdotS = p * chi * nv
    bdotSp = chi * nb
    Sp2 = chi**2 * (nb**2 + nL**2)
    S2 = chi**2
    term1 = 7.0 * (bdotSp**2) * (A[8] * (E_pdotS**2) - S_mag * A[7] * E_pdotS - 2.0 * A[9] * Sp2 + S2 * A[6])
    term2 = (
        5.0 * A[5] * (E_pdotS**4)
        + S_mag * (A[7] * E_pdotS * Sp2 - 5.0 * A[4] * (E_pdotS**3))
        + S2 * (5.0 * A[3] * (E_pdotS**2) - A[6] * Sp2)
        - A[8] * (E_pdotS**2) * Sp2
        - 5.0 * (S_mag**3) * E_pdotS * A[2]
        + A[9] * (Sp2**2)
        + 5.0 * (S_mag**4) * A[1]
    )
    term3 = 21.0 * A[9] * (bdotSp**4)
    val = -(45.0 * S_mag / (1j * p)) * (term1 + term2 + term3)
    assert abs(val.imag) < 1e-12 * max(1.0, abs(val.real))
    return val.real

def delta_F_c51_c53_closed(sigma, chi, nb, nv, nL):
    """Exact closed-form parity-violating discrepancy Eq.(86)[paper] - Eq.(86)[c51=c53=0]."""
    s2 = sigma**2
    return -(35.0 * np.pi**2 / 128.0) * sigma * (s2 - 1.0) * chi * nv * (
        8.0 * (3.0 * s2 - 1.0)
        + 3.0 * (chi**2) * (9.0 * s2 + 15.0 + (15.0 * s2 - 28.0) * (nv**2) - 21.0 * (nb**2))
    )

# Verify exact structural origin of c_{5,1}, c_{5,3}, c_{5,5} from Eq. (22) & Eqs. (25)-(28):
for chi_t in [0.3, 0.7, 0.95]:
    kap_t = np.sqrt(1.0 - chi_t**2)
    for m_t in (-2, -1, 1, 2):
        b5 = (m_t * chi_t / 900.0) * ((m_t**2 - 4) * chi_t**2 + 4.0) * ((m_t**2 - 1) * chi_t**2 + 1.0)
        def _b6(mv):
            return (1.0 / 8100.0) * (
                45.0 * np.pi * kap_t**2 * mv**3 * chi_t**3 + 36.0 * kap_t**4 * (np.pi * mv * chi_t - 1.0)
                - 9.0 * np.pi * mv * chi_t * (4.0 * kap_t**4 + mv**4 * chi_t**4 + 5.0 * kap_t**2 * mv**2 * chi_t**2) / np.tanh(np.pi * mv * chi_t / kap_t)
                + (chi_t**2 * (9.0 * np.pi * mv**3 * chi_t - 20.0 * mv**2 + 5.0 * (mv**4 - 5.0 * mv**2 + 4.0) * chi_t**2 + 95.0) - 115.0) * mv**2 * chi_t**2
            )
        assert abs(0.5 * (_b6(m_t) - _b6(-m_t)) - np.pi * b5) < 1e-15
    c_t = coeffs_2411_eqs27_32(chi_t, zero_tail=False)
    assert abs(c_t["c51"] - (2.0 * np.pi / chi_t) * c_t["c42"]) < 1e-14 * abs(c_t["c51"])
    assert abs(c_t["c53"] - (2.0 * np.pi / chi_t) * (c_t["c41"] + c_t["c42"])) < 1e-14 * abs(c_t["c53"])
    assert abs((-c_t["c51"] + c_t["c53"]) - (2.0 * np.pi / chi_t) * c_t["c41"]) < 1e-14 * abs(c_t["c53"])
# Verify kinematic identity (w.a)^2 + xi z = (a omega)^2 in wave-scattering kinematics (Eq. (34)):
for g_ang, th_ang, ph_ang in [(0.4, 0.7, 0.5), (1.3, 1.9, 2.4)]:
    xi_w = -1.0 / (np.sin(0.5 * th_ang)**2)
    k2a = -np.cos(g_ang)
    k3a = np.sin(g_ang) * np.sin(th_ang) * np.cos(ph_ang) - np.cos(g_ang) * np.cos(th_ang)
    wa = -(np.cos(g_ang) - np.exp(1j * ph_ang) * np.sin(g_ang) * np.tan(0.5 * th_ang))
    assert abs((wa**2 + xi_w * (k2a - wa) * (k3a - wa)) - 1.0) < 1e-14
print("  Exact identities verified (< 1e-14): odd_m(beta^{(6)}) = pi*beta^{(5)},")
print("    c_{5,1} = (2pi/chi)*c_{4,2}, c_{5,3} = (2pi/chi)*(c_{4,1}+c_{4,2}), (w.a)^2 + xi*z = (a*om)^2.")

# Full generic-spin (aligned + non-aligned + Schwarzschild + spatial-parity pair) comparison table:
print(f"  {'gamma':>5s} {'chi':>6s} {'(nb, nv, nL)':>21s} | {'WEFT':>13s} {'Eq86(0,0)':>13s} {'rel(0,0)':>9s} | {'Eq86(paper)':>13s} {'paper-WEFT':>12s} {'rel_diff':>9s}")
gen_tests = [
    (1.5, 1e-4, [0.0, 0.0, 1.0]),          # Schwarzschild chi -> 0
    (1.5, 0.50, [0.0, 0.0, 1.0]),          # Aligned spin (c51, c53 vanish identically)
    (1.5, 0.70, [0.41, -0.57, 0.71]),      # Generic 3D spin
    (1.5, 0.70, [-0.41, +0.57, 0.71]),     # Spatial-parity partner P: (nb, nv, nL) -> (-nb, -nv, +nL)
    (2.2, 0.85, [0.50, 0.50, 1.0 / np.sqrt(2.0)]),  # Generic 3D spin, fast
    (1.2, 0.35, [0.20, 0.90, -np.sqrt(0.15)]),      # Generic 3D spin, large nv
    (2.5, 0.92, [-0.60, 0.30, np.sqrt(0.55)]),      # Generic 3D spin, high chi & gamma
]
parity_vals = []
for gamma, chi, raw in gen_tests:
    nb, nv, nL = np.array(raw) / np.linalg.norm(raw)
    v_w = eval_F62_even_weft(gamma, chi, nb, nv, nL)
    v_zero = F62_2411_eq86_generic(gamma, chi, nb, nv, nL, zero_tail=True)
    v_paper = F62_2411_eq86_generic(gamma, chi, nb, nv, nL, zero_tail=False)
    v_tail_ana = delta_F_c51_c53_closed(gamma, chi, nb, nv, nL)
    rel_z = abs(v_w - v_zero) / abs(v_w)
    diff_p = v_paper - v_w
    rel_p = abs(diff_p) / abs(v_w)
    assert rel_z < 1e-13, f"Eq86(0,0) vs WEFT mismatch: {rel_z}"
    assert abs((v_paper - v_zero) - v_tail_ana) < 1e-12 * max(1.0, abs(v_paper))
    if chi < 1e-3:
        v_schw = (5.0 * np.pi / 16.0) * np.sqrt(gamma**2 - 1.0) * (21.0 * gamma**4 - 14.0 * gamma**2 + 1.0)
        assert abs(v_w - v_schw) / v_schw < 1e-6
    if gamma == 1.5 and chi == 0.70:
        parity_vals.append((v_w, v_zero, v_paper))
    s_str = f"({nb:+.2f},{nv:+.2f},{nL:+.2f})"
    print(f"  {gamma:5.2f} {chi:6.4f} {s_str:>21s} | {v_w:+13.6f} {v_zero:+13.6f} {rel_z:9.2e} | {v_paper:+13.6f} {diff_p:+12.6f} {rel_p:9.3e}")

# Verify exact spatial-parity invariance P: (nb, nv, nL) -> (-nb, -nv, +nL) for WEFT and Eq86(0,0) vs violation for Eq86(paper):
assert abs(parity_vals[0][0] - parity_vals[1][0]) < 1e-12
assert abs(parity_vals[0][1] - parity_vals[1][1]) < 1e-12
assert abs((parity_vals[0][2] - parity_vals[1][2]) - 2.0 * (parity_vals[0][2] - parity_vals[0][1])) < 1e-11
c51_07 = coeffs_2411_eqs27_32(0.70, zero_tail=False)["c51"]
c53_07 = coeffs_2411_eqs27_32(0.70, zero_tail=False)["c53"]
print(f"  At chi=0.70 (Eq. (28)): c_{{5,1}} = {c51_07.imag:+.6f} i, c_{{5,3}} = {c53_07.imag:+.6f} i")
print(f"  Spatial-parity pair (g=1.5, chi=0.7): |WEFT(P)-WEFT|={abs(parity_vals[0][0]-parity_vals[1][0]):.2e},")
print(f"    Eq86(paper) flips by {parity_vals[0][2]-parity_vals[1][2]:+.6f} (i.e. +/-{abs(parity_vals[0][2]-parity_vals[0][0])/parity_vals[0][0]*100:.2f}% P-violation!).")
print("  -> PASS (Eq. (86) with c_{5,1}=c_{5,3}=0 reproduces WEFT to < 1e-13 at all generic spins)")

# --- A.5: 1PM Teukolsky Computation of F_{6,2}^{(odd)} ---
print("\n[A.5] Spin-Odd F_{6,2}^{(odd)} via 1PM Schwarzschild Teukolsky Perturbation Theory")

def _build_F_poly():
    P_d  = {3: 1.0, 2: 2.0j, 1: -3.0, 0: -3.0j, -1: 1.5}
    Q1_d = {4: -4.0, 3: -2.0j, 2: 14.0, 1: 18.0j, 0: -18.0, -1: -15.0j, -2: 9.0}
    PQ = {}
    for p1, v1 in P_d.items():
        for p2, v2 in Q1_d.items():
            PQ[p1 + p2 - 4] = PQ.get(p1 + p2 - 4, 0.0j) - (v1 * v2) / 2.0j
    work = dict(PQ); poly_out = {}
    for k in range(max(work.keys()), -1, -1):
        c = work.pop(k, 0.0j)
        if abs(c) == 0: continue
        poly_out[k] = poly_out.get(k, 0.0j) + c / 2.0j
        if k > 0: work[k - 1] = work.get(k - 1, 0.0j) - c * k / 2.0j
    for k in range(min(work.keys()), -1):
        c = work.pop(k, 0.0j)
        if abs(c) == 0: continue
        poly_out[k + 1] = poly_out.get(k + 1, 0.0j) + c / (k + 1.0)
        work[k + 1] = work.get(k + 1, 0.0j) - c * 2.0j / (k + 1.0)
    c_E1 = work.get(-1, 0.0j)
    c_up_rat = {-1: 1.0, -2: 3.5j, -3: -3.0, -4: -2.25j, -5: 1.5, -6: 0.75j}
    F_poly = {}
    for p1, v1 in c_up_rat.items():
        for p2, v2 in P_d.items():
            F_poly[p1 + p2] = F_poly.get(p1 + p2, 0.0j) + v1 * v2
    for p1, v1 in poly_out.items():
        F_poly[p1 - 1] = F_poly.get(p1 - 1, 0.0j) + v1
    return {k: v for k, v in F_poly.items() if abs(v) > 1e-12}, c_E1

F_POLY, C_E1 = _build_F_poly()

def exp1_scaled(z):
    """Overflow-safe e^z * E_1(z) via direct eval or DLMF 6.9.1 continued fraction."""
    z = np.asarray(z, dtype=complex)
    out = np.empty_like(z)
    md = (np.abs(z) < 25.0) & (np.real(z) < 200.0) & (np.real(z) > -200.0)
    if np.any(md):
        out[md] = np.exp(z[md]) * exp1(z[md])
    mc = ~md
    if np.any(mc):
        zc = z[mc]; val = np.zeros_like(zc)
        for k in range(55, 0, -1):
            val = (k * k) / (zc + (2 * k + 1) - val)
        out[mc] = 1.0 / (zc + 1.0 - val)
    return out

def R0_up_stripped(x):
    """e^{-ix} * (R_0^up, R_0^up', R_0^up'') — overflow-free for all complex x."""
    P   = x**3 + 2j * x**2 - 3.0 * x - 3j + 1.5 / x
    Pp  = 3.0 * x**2 + 4j * x - 3.0 - 1.5 / x**2
    Ppp = 6.0 * x + 4j + 3.0 / x**3
    return P, Pp + 1j * P, Ppp + 2j * Pp - P

def R1_up_stripped(x):
    """e^{-ix} * (R_1^up, R_1^up', R_1^up'') — overflow-free for all complex x."""
    R0, R0p, R0pp = R0_up_stripped(x)
    L = 2j * np.log(x); Lp = 2j / x; Lpp = -2j / x**2
    T1 = L * R0; T1p = Lp * R0 + L * R0p; T1pp = Lpp * R0 + 2.0 * Lp * R0p + L * R0pp
    Fp_v  = sum(v * (x**k) for k, v in F_POLY.items())
    Fp_d1 = sum(v * k * (x**(k - 1)) for k, v in F_POLY.items() if k != 0)
    Fp_d2 = sum(v * k * (k - 1) * (x**(k - 2)) for k, v in F_POLY.items() if k not in (0, 1))
    T2 = Fp_v; T2p = Fp_d1 + 1j * Fp_v; T2pp = Fp_d2 + 2j * Fp_d1 - Fp_v
    E_sc = -exp1_scaled(-2j * x)
    T3   = C_E1 * (E_sc / x)
    T3p  = C_E1 * (1.0 / x**2 + E_sc * (-1.0 / x**2 - 1j / x))
    T3pp = C_E1 * (-3.0 / x**3 + E_sc * (2.0 / x**3 + 2j / x**2 - 1.0 / x))
    return T1 + T2 + T3, T1p + T2p + T3p, T1pp + T2pp + T3pp

def R0_up_all(x):
    ex = np.exp(1j * x)
    a, b, c = R0_up_stripped(x)
    return ex * a, ex * b, ex * c

def R1_up_all_safe(x):
    ex = np.exp(1j * x)
    a, b, c = R1_up_stripped(x)
    return ex * a, ex * b, ex * c

max_ode_res = 0.0
for xt in [0.4 + 0.2j, 1.5 - 0.5j, 4.0 + 0.8j]:
    R0, R0p, R0pp = R0_up_all(np.array([xt]))
    R1, R1p, R1pp = R1_up_all_safe(np.array([xt]))
    lhs = xt**3 * R1pp[0] - 2.0 * xt**2 * R1p[0] + (xt**3 - 4j * xt**2 - 4.0 * xt) * R1[0]
    src = -4.0 * xt**2 * R0pp[0] + 6.0 * xt * R0p[0] + (12j * xt + 8.0) * R0[0]
    max_ode_res = max(max_ode_res, abs(lhs + src) / abs(src))
assert max_ode_res < 1e-14

x_sm = 1e-4
r0_s, _, _ = R0_up_all(np.array([x_sm]))
r1_s, _, _ = R1_up_all_safe(np.array([x_sm]))
tail_cancel = (2.0 * np.real(r1_s[0] / r0_s[0]) - 2.0 / x_sm) + 2.0 * np.pi
print(f"  R_1^up(x) ODE residual={max_ode_res:.2e} | tail cancel (2 Re[R1/R0]-2/x+2pi at x=1e-4)={tail_cancel:+.2e}")
assert abs(tail_cancel) < 1e-3

M_VALS = np.array([-2, -1, 0, 1, 2])
P_OP = np.zeros((5, 5), dtype=complex)
for _i, _m in enumerate(M_VALS):
    P_OP[_i, 4 - _i] = (-1.0)**_m
PAR_MASK = np.array([[1.0 if ((m1 + m2) % 2 == 0) else 0.0 for m2 in M_VALS] for m1 in M_VALS])
JZ = np.diag(M_VALS.astype(float))
JP = np.zeros((5, 5), dtype=complex)
for _i in range(4):
    JP[_i + 1, _i] = np.sqrt(6.0 - M_VALS[_i] * (M_VALS[_i] + 1.0))
JM = JP.T.conj(); JX = 0.5 * (JP + JM); JY = -0.5j * (JP - JM)

def spin_weight_op(nb, nv, nL, chi):
    Js = nb * JX - nv * JY + nL * JZ
    return -0.25 * chi * Js - (chi**3 / 16.0) * (Js @ (5.0 * (Js @ Js) - 8.0 * np.eye(5)))

def sYlm_equator(s, l, m):
    pref = ((-1.0)**m) * np.sqrt((2 * l + 1) / (4.0 * np.pi) * math.factorial(l + m) * math.factorial(l - m) / (math.factorial(l + s) * math.factorial(l - s)))
    val = sum(math.comb(l - s, r) * math.comb(l + s, r + s - m) * ((-1.0)**(l - r - s)) for r in range(l - s + 1) if 0 <= r + s - m <= l + s)
    return pref * (2.0**(-l)) * val

B_COEFFS = {int(m): (np.pi * np.sqrt(24.0) * sYlm_equator(0, 2, int(m)),
                     4.0 * np.pi * sYlm_equator(-1, 2, int(m)),
                     2.0 * np.pi * sYlm_equator(-2, 2, int(m))) for m in M_VALS}

def compute_M0_M1_incoming(sig, eta=0.35, N_tau=220):
    """0PM & 1PM 5x5 Teukolsky horizon-flux matrices in fixed incoming kinematics."""
    p = np.sqrt(sig**2 - 1.0)
    eps_d = 1e-6 * min(p**2, 1.0)
    u_pts, u_wts = [], []
    for a, b, n in [(0.0, 1.5, 20), (1.5, 6.0, 20), (6.0, 20.0, 16)]:
        xi, wi = np.polynomial.legendre.leggauss(n)
        u_pts.append(0.5 * (b - a) * xi + 0.5 * (b + a))
        u_wts.append(0.5 * (b - a) * wi)
    u_arr = np.concatenate(u_pts); w_arr = np.concatenate(u_wts)
    xi_t, wi_t = np.polynomial.legendre.leggauss(N_tau)
    phi_shift_in = (2.0 * sig**2 - 1.0) / (p**2)

    M0 = np.zeros((5, 5), dtype=complex)
    M1 = np.zeros((5, 5), dtype=complex)
    for u, wu in zip(u_arr, w_arr):
        om = p * u
        decay_rate = om * (sig - p) * eta
        s_end = max(36.0 / decay_rate, 24.0 / p)
        s0 = 1.0 / p; x_max = np.arcsinh(s_end / s0)
        x_grid = x_max * xi_t; w_grid = x_max * wi_t
        s = s0 * np.sinh(x_grid); ds_dx = s0 * np.cosh(x_grid)
        sq_s = np.sqrt(1.0 + (p * s)**2)
        tau = s + 1j * (eta / p) * sq_s
        dtau_w = w_grid * ds_dx * (1.0 + 1j * (eta * p) * s / sq_s)
        r0 = np.sqrt(1.0 + (p * tau)**2); r0_p = (p**2) * tau / r0
        asinh_pt = np.arcsinh(p * tau); t0 = sig * tau
        exp_m_iphi0 = (1.0 - 1j * p * tau) / r0
        r1 = -(sig**2 / p**2) + (tau / (p * r0)) * asinh_pt
        r1_p = (1.0 / (p * r0**3)) * asinh_pt + tau / (r0**2)
        t1 = (2.0 * sig / p) * asinh_pt
        phi1 = ((2.0 * sig**2 - 1.0) / p) * (tau / r0) + asinh_pt / (p**2 * r0**2) + phi_shift_in

        def _eval_vec(eps1):
            r = r0 + eps1 * r1; ur = r0_p + eps1 * r1_p; t = t0 + eps1 * t1
            f = 1.0 - 2.0 * eps1 / r; rdot = (f / sig) * ur
            x = om * r
            R0, R0p, R0pp = R0_up_stripped(x)
            if eps1 != 0.0:
                R1, R1p, R1pp = R1_up_stripped(x)
                R = (R0 + (eps1 * om) * R1) / (om**3)
                dR = (R0p + (eps1 * om) * R1p) / (om**2)
                d2R = (R0pp + (eps1 * om) * R1pp) / om
            else:
                R = R0 / (om**3); dR = R0p / (om**2); d2R = R0pp / om
            one_p = 1.0 + rdot / f
            L0 = (sig / (r**2 * f)) * (one_p**2) * R
            L1 = (1j * p / r**3) * one_p * ((2.0 + 1j * om * r / f) * R - r * dR)
            L2 = (p**2 * f / (sig * r**4)) * (
                (1.0 / f**2) * (1j * om * eps1 + 0.5 * (om * r)**2 - 1j * om * r) * R
                + (1.0 + 1j * om * r / f) * r * dR - 0.5 * (r**2) * d2R
            )
            base_ph = np.exp(1j * om * (t + r)) * (sig / f) * dtau_w
            v = np.empty(5, dtype=complex)
            for idx, m in enumerate(M_VALS):
                b0, b1, b2 = B_COEFFS[int(m)]
                ph_m = base_ph * (exp_m_iphi0 ** int(m)) * np.exp(-1j * int(m) * eps1 * phi1)
                v[idx] = np.sum(ph_m * (b0 * L0 + b1 * L1 + b2 * L2))
            return v

        v0 = _eval_vec(0.0)
        dv = (_eval_vec(+eps_d) - _eval_vec(-eps_d)) / (2.0 * eps_d)
        scale2 = (4.0 * (om**4) / 15.0)**2
        pref = (1.0 / np.pi**2) * (p**2) * u * (4.0 / 9.0) * wu * scale2
        O0 = np.outer(v0, np.conj(v0))
        O1 = np.outer(dv, np.conj(v0)) + np.outer(v0, np.conj(dv)) + (2.0 * np.pi * om) * O0
        M0 += pref * O0; M1 += pref * O1

    M0_sym = 0.5 * (M0 - P_OP @ M0.T @ P_OP) * PAR_MASK
    M1_sym = 0.5 * (M1 - P_OP @ M1.T @ P_OP) * PAR_MASK
    return M0_sym, M1_sym

def extract_5_D(M1):
    s2 = 1.0 / np.sqrt(2.0)
    def _A13(nb, nv, nL):
        f1 = np.real(np.trace(M1 @ spin_weight_op(nb, nv, nL, 0.2)))
        f2 = np.real(np.trace(M1 @ spin_weight_op(nb, nv, nL, 0.6)))
        A3 = (f2 / 0.6 - f1 / 0.2) / 0.32
        A1 = f1 / 0.2 - 0.04 * A3
        return A1 / nL, A3 / nL
    d1, a3_al = _A13(0, 0, 1)
    _, a3_b   = _A13(s2, 0, s2)
    _, a3_v   = _A13(0, s2, s2)
    _, a3_p   = _A13(0.5, 0.5, s2)
    _, a3_m   = _A13(0.5, -0.5, s2)
    D3b = 2.0 * (a3_b - a3_v); D3L = 2.0 * (a3_al - a3_v); D30 = a3_al - D3L; D3bv = 2.0 * (a3_p - a3_m)
    return d1, D30, D3L, D3b, D3bv

M0_a, M1_a = compute_M0_M1_incoming(1.5, eta=0.35)
M0_b, M1_b = compute_M0_M1_incoming(1.5, eta=0.45)
lo_teuk = np.real(np.trace(M0_a @ spin_weight_op(_nb, _nv, _nL, 0.73)))
lo_ref  = LO_dM1_formula(1.5, 0.73, _nb, _nv, _nL)
assert abs(lo_teuk - lo_ref) / abs(lo_ref) < 1e-10
D_a = extract_5_D(M1_a); D_b = extract_5_D(M1_b)
tilt_diff = max(abs(x - y) / abs(x) for x, y in zip(D_a, D_b))
print(f"  0PM generic-spin match rel_err={abs(lo_teuk-lo_ref)/abs(lo_ref):.2e} | contour-tilt invariance (eta=0.35 vs 0.45): max rel_diff={tilt_diff:.2e}")
assert tilt_diff < 1e-6

N_newt = (-256.0 / 25.0, -4416.0 / 175.0, -960.0 / 175.0, +4800.0 / 175.0, -45.0 * np.pi / 16.0)
D_1pn_exact = (-1536.0 / 35.0, -21632.0 / 105.0, +12416.0 / 105.0, +19072.0 / 105.0, -135.0 * np.pi / 8.0)
_, M1_v02 = compute_M0_M1_incoming(np.sqrt(1.0 + 0.02**2))
_, M1_v05 = compute_M0_M1_incoming(np.sqrt(1.0 + 0.05**2))
D02 = extract_5_D(M1_v02); D05 = extract_5_D(M1_v05)
rem02 = [d - n / 0.02**2 for d, n in zip(D02, N_newt)]
rem05 = [d - n / 0.05**2 for d, n in zip(D05, N_newt)]
D1pn_ext = [(25.0 * r2 - 4.0 * r5) / 21.0 for r2, r5 in zip(rem02, rem05)]
max_1pn_err = max(abs(a - b) / abs(b) for a, b in zip(D1pn_ext, D_1pn_exact))
print("  Newtonian/1PN check (all 5 spin structures: D1, D30, D3L, D3b, D3bv):")
print("    1PN extracted:", [f"{x:+.5f}" for x in D1pn_ext])
print("    1PN exact    :", [f"{x:+.5f}" for x in D_1pn_exact], f"(max rel_err={max_1pn_err:.2e})")
assert max_1pn_err < 1e-4

print("  Relativistic table of F_{6,2}^{(odd)} (D1, D30, D3L, D3b, D3bv) and aligned D3_al = D30+D3L:")
print(f"  {'gamma':>5s} | {'D1':>11s} {'D30':>11s} {'D3L':>11s} {'D3b':>11s} {'D3bv':>11s} | {'D3_al':>11s} {'C1(F53)':>11s} {'C3_al(F53)':>11s}")
for g in [1.05, 1.2, 1.5, 2.0, 2.5]:
    _, M1_g = (None, M1_a) if g == 1.5 else compute_M0_M1_incoming(g)
    D = extract_5_D(M1_g)
    p2 = g**2 - 1.0
    C1_53 = -(256.0 * g / (1575.0 * p2)) * (160.0 * g**4 - 104.0 * g**2 + 7.0)
    C3al_53 = -(256.0 * g / (175.0 * p2)) * (20.0 * g**4 + 2.0 * g**2 - 1.0)
    print(f"  {g:5.2f} | {D[0]:+11.4f} {D[1]:+11.4f} {D[2]:+11.4f} {D[3]:+11.4f} {D[4]:+11.4f} | {D[1]+D[2]:+11.4f} {C1_53:+11.4f} {C3al_53:+11.4f}")
print("  -> PASS (All Part A checks passed!)")


# ############################################################################
# PART B: VISCOUS NONROTATING NEUTRON STAR NEAR-f-MODE EFT & HYPERBOLIC ENERGY
# ############################################################################
print("\n" + "=" * 78)
print("PART B: VISCOUS NEUTRON STAR NEAR-f-MODE MATCHING & HYPERBOLIC ENERGY")
print("=" * 78)

# --- B.1: Analytical Benchmarks ---
print("\n[B.1] Analytical Benchmarks: Uniform-Density k_2^(1), c_inc = 3/20, Electric Spectrum Parseval")
_k2_unif_coeff = (8.0 / 15.0) * (1125.0 / 16.0) * (1.0 / 3.0)
assert abs(_k2_unif_coeff - 12.5) < 1e-14
C_INC_EXACT = (15.0 / 64.0) / (25.0 / 16.0)
assert abs(C_INC_EXACT - 0.15) < 1e-15

def S_E_norm(u, gamma):
    if u < 1e-12:
        return (2.0 * gamma**2 - 1.0)**2
    if u > 600.0:
        return 0.0
    k1v, k2v = k1(u), kn(2, u)
    return (u**2) * ((u**2) * (gamma**4 - gamma**2 + 1.0) * (k2v**2) - 3.0 * u * k1v * k2v + (3.0 + (gamma**2) * (u**2)) * (k1v**2))

for g_t in [1.05, 1.5, 2.5]:
    I_num, _ = quad(lambda u: (u**2) * S_E_norm(u, g_t), 0.0, 50.0, epsabs=1e-13, epsrel=1e-12, limit=200)
    I_ana = (225.0 * (np.pi**2) / 4096.0) * (21.0 * g_t**4 - 14.0 * g_t**2 + 9.0)
    assert abs(I_num - I_ana) / I_ana < 1e-12
_schw_coeff = (75.0 / 512.0) * 64.0 * (1.0 / 60.0) * 2.0
assert abs(_schw_coeff - 5.0 / 16.0) < 1e-15
print(f"  Uniform-density coeff={_k2_unif_coeff:.1f}*pi (exact 25*pi/2), c_inc={C_INC_EXACT:.6f} (exact 3/20),")
print(f"  Electric spectrum Parseval & Schwarzschild recovery (coeff={_schw_coeff:.6f}*pi = 5*pi/16) -> PASS")

# --- B.2: EOS definitions (Polytrope + Read et al. 2009 PRD 79, 124032 Tables II-III) ---
class PolytropeEOS:
    def __init__(self, K_km2, Gamma, name="Poly_n1"):
        self.K = K_km2; self.Gamma = Gamma; self.name = name
    def eps_of_p(self, p):
        if p <= 0.0: return 0.0
        return (p / self.K)**(1.0 / self.Gamma) + p / (self.Gamma - 1.0)
    def deps_dp(self, p):
        if p <= 0.0: return 0.0
        return (1.0 / (self.Gamma * self.K)) * (p / self.K)**(1.0 / self.Gamma - 1.0) + 1.0 / (self.Gamma - 1.0)

class PiecewisePolytropeEOS:
    """Read et al. (2009) arXiv:0812.2163 Table II (SLy crust) & Table III (core)."""
    CORE_PARAMS = {
        "SLy4": (34.384, 3.005, 2.988, 2.851),
        "APR4": (34.269, 2.830, 3.445, 3.348),
        "MPA1": (34.495, 3.446, 3.572, 2.887),
    }
    def __init__(self, name):
        self.name = name
        log10_p1, G1, G2, G3 = self.CORE_PARAMS[name]
        p1 = 10.0**log10_p1; rho1 = 10.0**14.7; rho2 = 10.0**15.0
        K1 = p1 / (rho1**G1); K2 = K1 * (rho1**(G1 - G2)); K3 = K2 * (rho2**(G2 - G3))
        crust = [
            (6.80110e-9,  1.58425, 0.0),
            (1.06186e-6,  1.28733, 2.44034e7),
            (5.32697e1,   0.62223, 3.78358e11),
            (3.99874e-8,  1.35692, 2.62780e12),
        ]
        segs_raw = [(K * C_CGS**2, G, rmin) for K, G, rmin in crust]
        Kc_last, Gc_last, _ = segs_raw[-1]
        rho0 = (K1 / Kc_last)**(1.0 / (Gc_last - G1))
        segs_raw += [(K1, G1, rho0), (K2, G2, rho1), (K3, G3, rho2)]
        self.segs = []
        for idx, (Ki, Gi, rmin) in enumerate(segs_raw):
            if idx == 0:
                a_i = 0.0; pmin_km2 = 0.0
            else:
                Kp, Gp, _, a_prev, _, _ = self.segs[-1]
                p_tr = Ki * (rmin**Gi)
                eps_prev = (1.0 + a_prev) * rmin + p_tr / ((Gp - 1.0) * C_CGS**2)
                a_i = eps_prev / rmin - 1.0 - p_tr / ((Gi - 1.0) * rmin * C_CGS**2)
                pmin_km2 = p_tr * P_CGS_TO_KM2
            self.segs.append((Ki, Gi, rmin, a_i, pmin_km2, idx))
    def _find_seg(self, p_km2):
        for seg in reversed(self.segs):
            if p_km2 >= seg[4]:
                return seg
        return self.segs[0]
    def eps_of_p(self, p_km2):
        if p_km2 <= 0.0: return 0.0
        Ki, Gi, _, a_i, _, _ = self._find_seg(p_km2)
        p_cgs = p_km2 / P_CGS_TO_KM2; rho_cgs = (p_cgs / Ki)**(1.0 / Gi)
        return ((1.0 + a_i) * rho_cgs + p_cgs / ((Gi - 1.0) * C_CGS**2)) * RHO_CGS_TO_KM2
    def deps_dp(self, p_km2):
        if p_km2 <= 0.0: return 0.0
        Ki, Gi, _, a_i, _, _ = self._find_seg(p_km2)
        p_cgs = p_km2 / P_CGS_TO_KM2; rho_cgs = (p_cgs / Ki)**(1.0 / Gi)
        return (1.0 + a_i) * (rho_cgs * C_CGS**2) / (Gi * p_cgs) + 1.0 / (Gi - 1.0)

def solve_tov_and_static_tide(eos, pc, r_min=1e-4):
    ec = eos.eps_of_p(pc)
    m0 = (4.0 * np.pi / 3.0) * ec * r_min**3
    p0 = pc - (2.0 * np.pi / 3.0) * (ec + pc) * (ec + 3.0 * pc) * r_min**2
    def rhs(r, Y):
        m, p, nu, H, dH = Y
        if p <= 0.0: return [0.0] * 5
        e = eos.eps_of_p(p); de_dp = eos.deps_dp(p)
        f = 1.0 - 2.0 * m / r; elam = 1.0 / f
        dnu = 2.0 * (m + 4.0 * np.pi * r**3 * p) / (r * (r - 2.0 * m))
        dm = 4.0 * np.pi * r**2 * e; dp = -0.5 * (e + p) * dnu
        C1 = 2.0 / r + elam * (2.0 * m / r**2 + 4.0 * np.pi * r * (p - e))
        C0 = elam * (-6.0 / r**2 + 4.0 * np.pi * (5.0 * e + 9.0 * p + (e + p) * de_dp)) - dnu**2
        return [dm, dp, dnu, dH, -C1 * dH - C0 * H]
    def surf(r, Y): return Y[1] - 1e-18 * pc
    surf.terminal = True; surf.direction = -1
    sol = solve_ivp(rhs, [r_min, 30.0], [m0, p0, 0.0, r_min**2, 2.0 * r_min],
                    method='DOP853', events=surf, rtol=1e-11, atol=1e-14, dense_output=True)
    R = sol.t[-1]; M, _, nu_end, H_R, dH_R = sol.y[:, -1]; C = M / R
    nu_shift = np.log(1.0 - 2.0 * C) - nu_end
    yR = R * dH_R / H_R
    num = (8.0 / 5.0) * (C**5) * ((1.0 - 2.0 * C)**2) * (2.0 + 2.0 * C * (yR - 1.0) - yR)
    den = (2.0 * C * (6.0 - 3.0 * yR + 3.0 * C * (5.0 * yR - 8.0))
           + 4.0 * (C**3) * (13.0 - 11.0 * yR + C * (3.0 * yR - 2.0) + 2.0 * (C**2) * (1.0 + yR))
           + 3.0 * ((1.0 - 2.0 * C)**2) * (2.0 - yR + 2.0 * C * (yR - 1.0)) * np.log(1.0 - 2.0 * C))
    k2_0 = num / den
    xR = 1.0 / C - 1.0
    Q22_R = 1.5 * (xR**2 - 1.0) * np.log((xR + 1.0) / (xR - 1.0)) - (3.0 * xR**3 - 5.0 * xR) / (xR**2 - 1.0)
    norm_SV = ((R**2) * (1.0 - 2.0 * C) + (1.25 * k2_0 * (R**2) / (C**3)) * Q22_R) / H_R

    def rhs_K(r, Y):
        m, p, _, H, dH = sol.sol(r)
        if p <= 0.0: return [0.0]
        return [dH + 2.0 * (m + 4.0 * np.pi * r**3 * p) / (r * (r - 2.0 * m)) * H]
    sol_K = solve_ivp(rhs_K, [r_min, R], [r_min**2], method='DOP853', rtol=1e-11, atol=1e-14, dense_output=True)

    r_start = max(1e-3 * R, 2.0 * r_min); r_end = R * (1.0 - 1e-5)
    r_knots = [r_start]
    if hasattr(eos, "segs"):
        p_hi = sol.sol(r_start)[1]; p_lo = sol.sol(r_end)[1]
        for pt in sorted([seg[4] for seg in eos.segs if p_lo < seg[4] < p_hi], reverse=True):
            try:
                rt = brentq(lambda rv: sol.sol(rv)[1] - pt, r_knots[-1], r_end, xtol=1e-10)
                if r_knots[-1] + 1e-8 < rt < r_end - 1e-8:
                    r_knots.append(rt)
            except ValueError:
                pass
    r_knots.append(r_end)

    # Savic-Vernizzi (2611.30466 Eqs. (70), (76)) stratified k_2^(1) at T_inf = 10^5 K
    def _V_sv(rv):
        mv, pv, _, Hv, dHv = sol.sol(rv); Kv = sol_K.sol(rv)[0]
        ev = eos.eps_of_p(pv); el = 1.0 / (1.0 - 2.0 * mv / rv); sel = np.sqrt(el)
        dnv = 2.0 * (mv + 4.0 * np.pi * rv**3 * pv) / (rv * (rv - 2.0 * mv))
        dlv = (1.0 - el + 8.0 * np.pi * rv**2 * el * ev) / rv
        dpv = -0.5 * (ev + pv) * dnv
        ddnv = (el * dlv + 16.0 * np.pi * rv * el * pv + 8.0 * np.pi * rv**2 * el * (dlv * pv + dpv) - dnv) / rv
        Hs = norm_SV * Hv; dHs = norm_SV * dHv; Ks = norm_SV * Kv
        Ws = -(rv * sel / dnv) * Hs
        dWs = Ws * (1.0 / rv + 0.5 * dlv - ddnv / dnv + dHs / Hs)
        return (rv**2 * (0.5 * Hs + Ks) - (1.0 / sel) * (rv * dWs + Ws)) / 6.0, Hs, Ks, Ws, dWs, ev, el, sel

    xi_k, wi_k = np.polynomial.legendre.leggauss(24)
    k2_1_strat = 0.0
    for ra, rb in zip(r_knots[:-1], r_knots[1:]):
        n_sub = max(2, int(np.ceil(6 * (rb - ra) / R)))
        edges = np.linspace(ra, rb, n_sub + 1)
        for a, b in zip(edges[:-1], edges[1:]):
            for r, wr in zip(0.5 * (b - a) * xi_k + 0.5 * (b + a), 0.5 * (b - a) * wi_k):
                Vs, Hs, Ks, Ws, dWs, e, el, sel = _V_sv(r)
                hr = min(1e-4 * r, 0.25 * (b - r), 0.25 * (r - a))
                dVs = (_V_sv(r + hr)[0] - _V_sv(r - hr)[0]) / (2.0 * hr)
                b1 = sel * (r**2) * (Hs - Ks) + 6.0 * sel * Vs - 2.0 * r * dWs + 4.0 * Ws
                b2 = r * dVs - 2.0 * Vs - sel * Ws
                b3 = sel * Vs
                B_r = b1**2 + 18.0 * b2**2 + 72.0 * b3**2
                Phi = sol.sol(r)[2] + nu_shift
                rho_15 = (e / RHO_CGS_TO_KM2) / 1e15
                eta_geom = (6.0e26 * (rho_15**2) * np.exp(Phi)) * ETA_CGS_TO_KM1
                k2_1_strat += wr * (8.0 * np.pi / (15.0 * R**6)) * eta_geom * (1.0 / sel) * B_r / (r**2)

    return {
        "M_km": M, "M_msun": M / MSUN_KM, "R_km": R, "C": C, "k2_0": k2_0,
        "k2_1_strat": k2_1_strat, "nu_shift": nu_shift, "sol_tov": sol,
        "pc": pc, "eos": eos, "r_knots": r_knots, "r_start": r_start, "r_end": r_end
    }

def V_zerilli(r, M):
    f = 1.0 - 2.0 * M / r
    return f * (24.0 * r**3 + 24.0 * M * r**2 + 36.0 * M**2 * r + 18.0 * M**3) / (r**3 * (2.0 * r + 3.0 * M)**2)

def zerilli_from_HK(r, M, H1_dl, K_dl):
    nr3M = 2.0 * r + 3.0 * M
    g = (6.0 * r**2 + 6.0 * M * r + 6.0 * M**2) / (r**2 * nr3M)
    k = (r**2) / (r - 2.0 * M)
    h = (2.0 * r**2 - 6.0 * M * r - 3.0 * M**2) / ((r - 2.0 * M) * nr3M)
    det = g * k - h
    return (k * K_dl - H1_dl) / det, (-h * K_dl + g * H1_dl) / det

def solve_interior_polar(star, om):
    eos = star["eos"]; sol_tov = star["sol_tov"]; M = star["M_km"]
    nu_shift = star["nu_shift"]; pc = star["pc"]; ec = eos.eps_of_p(pc)
    r_knots = star["r_knots"]; r_end = star["r_end"]

    def bg_at(r):
        m, p, nu_raw, _, _ = sol_tov.sol(r)
        if p <= 0.0: p = 1e-30
        e = eos.eps_of_p(p); de_dp = eos.deps_dp(p); nu = nu_raw + nu_shift
        f = 1.0 - 2.0 * m / r; elam = 1.0 / f; selam = np.sqrt(elam)
        dnu = 2.0 * (m + 4.0 * np.pi * r**3 * p) / (r * (r - 2.0 * m))
        dlam = (1.0 - elam + 8.0 * np.pi * r**2 * elam * e) / r
        dp = -0.5 * (e + p) * dnu; F = (e + p) / de_dp; Q = 0.5 * (r**2) * f * dnu
        return m, p, e, de_dp, nu, f, elam, selam, dnu, dlam, dp, F, Q

    def calc_H0(r, H1, K, W, V, m, p, e, nu, elam, selam, Q):
        enu_inv = np.exp(-nu)
        lhs = 3.0 * m - 4.0 * np.pi * (r**3) * e + 2.0 * r
        rhs = (-(3.0 * Q - (om**2) * (r**3) * (1.0 / elam) * enu_inv) * H1
               + (2.0 * r - (om**2) * (r**3) * enu_inv - (elam / r) * Q * (2.0 * m + Q - r)) * K
               + 8.0 * np.pi * selam * Q * (e + p) * W + 8.0 * np.pi * (r**3) * enu_inv * (om**2) * (e + p) * V)
        return rhs / lhs

    def rhs_ode(r, Y):
        H1, K, W, V = Y
        m, p, e, de_dp, nu, f, elam, selam, dnu, dlam, dp, F, Q = bg_at(r)
        H0 = calc_H0(r, H1, K, W, V, m, p, e, nu, elam, selam, Q)
        enu_inv = np.exp(-nu)
        dH1 = (0.5 * (dlam - dnu) - 3.0 / r) * H1 + (elam / r) * (H0 + K - 16.0 * np.pi * (e + p) * V)
        dK  = H0 / r + (3.0 / r) * H1 + (0.5 * dnu - 3.0 / r) * K - (8.0 * np.pi * (e + p) / r) * selam * W
        dW  = -(3.0 / r + dp / F) * W + r * selam * (((e + p) / F) * (enu_inv * (om**2) * V + 0.5 * H0) - (6.0 / r**2) * V + 0.5 * H0 + K)
        dV  = (dnu - 2.0 / r) * V + r * H1 - (selam / r) * W
        return np.array([dH1, dK, dW, dV], dtype=complex)

    class _PWSol:
        def __init__(self, segs, knots):
            self.segs = segs; self.knots = knots; self.y = segs[-1].y
        def sol(self, r):
            for i in range(len(self.segs)):
                if r <= self.knots[i + 1] or i == len(self.segs) - 1:
                    return self.segs[i].sol(r)
            return self.segs[-1].sol(r)

    sols = []
    for K0, W0 in [(1.0, 0.0), (0.0, 1.0)]:
        y_curr = np.array([(4.0 * K0 + 16.0 * np.pi * (ec + pc) * W0) / 6.0, K0, W0, -0.5 * W0], dtype=complex)
        segs = []
        for ra, rb in zip(r_knots[:-1], r_knots[1:]):
            s = solve_ivp(rhs_ode, [ra, rb], y_curr, method='RK45', rtol=1e-8, atol=1e-10, dense_output=True)
            segs.append(s); y_curr = s.y[:, -1]
        sols.append(_PWSol(segs, r_knots))

    m, p, e, de_dp, nu, f, elam, selam, dnu, dlam, dp, F, Q = bg_at(r_end)
    Xv = []
    for s in sols:
        H1, K, W, V = s.y[:, -1]
        H0 = calc_H0(r_end, H1, K, W, V, m, p, e, nu, elam, selam, Q)
        Xv.append((om**2) * V + (0.5 / r_end) * dnu * np.exp(nu) * (1.0 / selam) * W + 0.5 * np.exp(nu) * H0)
    c1, c2 = Xv[1], -Xv[0]
    norm = c1 * sols[0].y[1, -1] + c2 * sols[1].y[1, -1]
    c1 /= norm; c2 /= norm
    H1_R, K_R, W_R, V_R = c1 * sols[0].y[:, -1] + c2 * sols[1].y[:, -1]
    Z_R, dZ_drs_R = zerilli_from_HK(r_end, M, (r_end**3) * H1_R, (r_end**2) * K_R)
    return {"c1": c1, "c2": c2, "sols": sols, "Z_R": Z_R, "dZ_drs_R": dZ_drs_R, "r_end": r_end, "bg_at": bg_at, "calc_H0": calc_H0}

def exterior_zerilli_amplitudes(M, R, Z_R, dZ_drs_R, om):
    Kmax = 12
    v = np.zeros(Kmax + 4, dtype=complex)
    for k in range(Kmax + 2):
        ck = (k + 1.0) * ((-1.5 * M)**k)
        v[k + 2] += 6.0 * ck
        if k + 3 < len(v): v[k + 3] += 6.0 * M * ck
        if k + 4 < len(v): v[k + 4] += 9.0 * (M**2) * ck
        if k + 5 < len(v): v[k + 5] += 4.5 * (M**3) * ck
    def _asymp(sgn):
        a = np.zeros(Kmax + 1, dtype=complex); a[0] = 1.0
        for n in range(1, Kmax + 1):
            acc = (n - 1.0) * n * a[n - 1]
            if n >= 2: acc += -2.0 * M * (n - 1.0) * (n - 1.0) * a[n - 2]
            for j in range(2, n + 2):
                if n + 1 - j >= 0 and j < len(v):
                    acc -= v[j] * a[n + 1 - j]
            a[n] = acc / (2j * sgn * om * n)
        return a
    a_out = _asymp(+1.0); a_in = _asymp(-1.0)
    r_inf = max(32.0 / abs(om), 8.0 * R)
    def rhs_z(r, Y):
        Z, dZ = Y; f = 1.0 - 2.0 * M / r
        return [dZ, ((V_zerilli(r, M) - om**2) / (f**2)) * Z - (2.0 * M / (r**2 * f)) * dZ]
    fR = 1.0 - 2.0 * M / R
    sol = solve_ivp(rhs_z, [R, r_inf], [Z_R, dZ_drs_R / fR], method='DOP853', rtol=1e-11, atol=1e-13)
    re = sol.t[-1]; Ze, dZe = sol.y[:, -1]; fe = 1.0 - 2.0 * M / re
    rse = re + 2.0 * M * np.log(re / (2.0 * M) - 1.0)
    def _ev(a, sgn):
        S = sum(a[k] * re**(-k) for k in range(Kmax + 1))
        dS = sum(-k * a[k] * re**(-k - 1) for k in range(1, Kmax + 1))
        ph = np.exp(1j * sgn * om * rse)
        return ph * S, ph * (1j * sgn * om * S + fe * dS)
    Zo, dZo = _ev(a_out, +1.0); Zi, dZi = _ev(a_in, -1.0)
    dZe_rs = fe * dZe; det = Zi * dZo - Zo * dZi
    return (Ze * dZo - Zo * dZe_rs) / det, (Zi * dZe_rs - Ze * dZi) / det

def bh_zerilli_phase(M, om):
    y0 = 2.0 * M * 1e-10
    c1 = (27.0 / (56.0 * M**3)) / (1.0 / (16.0 * M**2) - 1j * om / (2.0 * M))
    Z0 = 1.0 + c1 * y0
    dZ0 = -1j * om * Z0 + c1 * (y0 / (2.0 * M + y0))
    def rhs_rs(rs, Y):
        Zr, Zi, dZr, dZi, y = Y
        r = 2.0 * M + y; f = y / r; k2 = om**2 - V_zerilli(r, M)
        return [dZr, dZi, -k2 * Zr, -k2 * Zi, f]
    def reach_4M(rs, Y): return Y[4] - 2.0 * M
    reach_4M.terminal = True; reach_4M.direction = 1
    sol_h = solve_ivp(rhs_rs, [0.0, 200.0 * M], [Z0.real, Z0.imag, dZ0.real, dZ0.imag, y0],
                      method='DOP853', events=reach_4M, rtol=1e-9, atol=1e-11)
    Zr, Zi, dZr, dZi, y_e = sol_h.y[:, -1]
    Ai, Ao = exterior_zerilli_amplitudes(M, 2.0 * M + y_e, Zr + 1j * Zi, dZr + 1j * dZi, om)
    return Ao / Ai

def Sigma_R_4PM(M, R, om, mu=None):
    """4PM renormalized Raman self-energy Sigma_R(omega; mu) (2611.14077 Eqs. (29), (35), (37))."""
    if mu is None: mu = 1.0 / R
    bw = M * om
    L = 2.0 * np.log(2.0 * om / mu) + 2.0 * np.euler_gamma - 1j * np.pi
    z2 = np.pi**2 / 6.0; z3 = riemann_zeta(3); z4 = np.pi**4 / 90.0
    S0 = 1j
    S1 = -2.0 * bw * (L - 41.0 / 30.0)
    S2 = -1j * (bw**2) * ((214.0 / 105.0) * L - 634913.0 / 44100.0 - 4.0 * np.pi**2 / 3.0)
    S3 = (bw**3) * ((214.0 / 105.0) * (L**2) - (634913.0 / 22050.0) * L + 1429650889.0 / 18522000.0 - 428.0 * np.pi**2 / 315.0 - 16.0 * z3)
    S4 = 1j * (bw**4) * (
        (22898.0 / 11025.0) * (L**2)
        - (8301847.0 / 257250.0 + (1712.0 / 105.0) * z2) * L
        + 275977249.0 / 1944810.0 + (1269826.0 / 11025.0) * z2 - (1712.0 / 105.0) * z3 - 32.0 * z4
    )
    return S0 + S1 + S2 + S3 + S4

def tidal_phase_and_invk2(star, om):
    M, R = star["M_km"], star["R_km"]
    si = solve_interior_polar(star, om)
    Ai, Ao = exterior_zerilli_amplitudes(M, si["r_end"], si["Z_R"], si["dZ_drs_R"], om)
    S_tid = (-Ao / Ai) / (-bh_zerilli_phase(M, om))
    SR = Sigma_R_4PM(M, R, om, mu=1.0 / R)
    cot_d = np.real(1j * (S_tid + 1.0) / (S_tid - 1.0))
    inv_k2 = (4.0 * ((R * om)**5) / 15.0) * (SR.imag * cot_d + SR.real)
    return S_tid, inv_k2, si, Ai, Ao

def driven_viscous_rates(star, om, T_sh_5=1.0, T_bk_9=1.0):
    M, R = star["M_km"], star["R_km"]
    S_tid, inv_k2, si, Ai, Ao = tidal_phase_and_invk2(star, om)
    c1, c2 = si["c1"], si["c2"]; s1, s2 = si["sols"]
    bg_at, calc_H0 = si["bg_at"], si["calc_H0"]; r_knots = star["r_knots"]
    xi, wi = np.polynomial.legendre.leggauss(24)
    P_sh = 0.0; P_bk = 0.0; E_fl = 0.0; om_rads = om * KM1_TO_RADS
    for ra, rb in zip(r_knots[:-1], r_knots[1:]):
        n_sub = max(2, int(np.ceil(6 * (rb - ra) / R)))
        edges = np.linspace(ra, rb, n_sub + 1)
        for a, b in zip(edges[:-1], edges[1:]):
            for r, wr in zip(0.5 * (b - a) * xi + 0.5 * (b + a), 0.5 * (b - a) * wi):
                H1, K, W, V = c1 * s1.sol(r) + c2 * s2.sol(r)
                m, p, e, de_dp, nu, f, elam, selam, dnu, dlam, dp, F, Q = bg_at(r)
                H0 = calc_H0(r, H1, K, W, V, m, p, e, nu, elam, selam, Q)
                enu_inv = np.exp(-nu)
                dW = -(3.0 / r + dp / F) * W + r * selam * (((e + p) / F) * (enu_inv * (om**2) * V + 0.5 * H0) - (6.0 / r**2) * V + 0.5 * H0 + K)
                dV = (dnu - 2.0 / r) * V + r * H1 - (selam / r) * W
                b1 = selam * (r**4) * (H0 - K) + 6.0 * selam * (r**2) * V - 2.0 * (r**3) * dW
                b2 = (r**3) * dV - selam * (r**2) * W
                b3 = selam * (r**2) * V
                B_r = abs(b1)**2 + 18.0 * abs(b2)**2 + 72.0 * abs(b3)**2
                Th_amp = (r**2 * (e + p) / F) * (enu_inv * (om**2) * V + 0.5 * H0 + (0.5 * dnu / (r * selam)) * W)
                rho_15 = (e / RHO_CGS_TO_KM2) / 1e15
                eta_g  = (6.0e26 * (rho_15**2) * np.exp(nu) / (T_sh_5**2)) * ETA_CGS_TO_KM1
                zeta_g = (6.0e25 * (rho_15**2) * (T_bk_9**6) * np.exp(-2.0 * nu) / (om_rads**2)) * ETA_CGS_TO_KM1
                P_sh += wr * (2.0 * np.pi / 15.0) * (om**2) * eta_g * (1.0 / selam) * B_r / (r**2)
                P_bk += wr * (2.0 * np.pi / 5.0)  * (om**2) * (r**2) * selam * zeta_g * (abs(Th_amp)**2)
                E_fl += wr * (2.0 * np.pi / 5.0)  * (om**2) * (r**4) * (e + p) * selam * np.exp(-0.5 * nu) * (abs(W)**2 + 6.0 * abs(V)**2)
    P_inc = C_INC_EXACT * (om**2) * (abs(Ai)**2)
    return {"S_tid": S_tid, "inv_k2": inv_k2, "P_inc": P_inc, "P_sh": P_sh, "P_bk": P_bk, "E_fl": E_fl}

print("\n[B.2-B.3] Four 1.4 Msun Neutron Stars: TOV, f-Mode QNM vs 4PM EFT, Shear/Bulk Damping & Barotropic Shift")
CACHED_MODELS = [
    ("Poly_n1", PolytropeEOS(K_km2=100.0 * MSUN_KM**2, Gamma=2.0, name="Poly_n1"), 7.5087872320e-05),
    ("SLy4",    PiecewisePolytropeEOS("SLy4"),                                     1.1290065977e-04),
    ("APR4",    PiecewisePolytropeEOS("APR4"),                                     1.2339413609e-04),
    ("MPA1",    PiecewisePolytropeEOS("MPA1"),                                     7.6428379840e-05),
]

def polish_pc_for_mass(eos, pc_guess, target_M=1.4):
    def _m_err(pc):
        r_min = 1e-4; ec = eos.eps_of_p(pc)
        m0 = (4.0 * np.pi / 3.0) * ec * r_min**3
        p0 = pc - (2.0 * np.pi / 3.0) * (ec + pc) * (ec + 3.0 * pc) * r_min**2
        def _rhs(r, Y):
            m, p = Y
            if p <= 0.0: return [0.0, 0.0]
            e = eos.eps_of_p(p); dnu = 2.0 * (m + 4.0 * np.pi * r**3 * p) / (r * (r - 2.0 * m))
            return [4.0 * np.pi * r**2 * e, -0.5 * (e + p) * dnu]
        def _sf(r, Y): return Y[1] - 1e-18 * pc
        _sf.terminal = True; _sf.direction = -1
        s = solve_ivp(_rhs, [r_min, 30.0], [m0, p0], method='DOP853', events=_sf, rtol=1e-11, atol=1e-14)
        return s.y[0, -1] / MSUN_KM - target_M
    return brentq(_m_err, pc_guess * 0.99, pc_guess * 1.01, xtol=1e-13)

star_results = {}
print(f"  {'EOS':7s} {'R(km)':>7s} {'C':>7s} {'k2^(0)':>7s} {'1e5*k2s':>7s} | {'f_f(Hz)':>7s} {'tauGW(s)':>8s} {'k_f':>7s} | {'4PM/QNM-1':>9s} {'0PM/QNM-1':>9s}")
for name, eos, pc_guess in CACHED_MODELS:
    pc = polish_pc_for_mass(eos, pc_guess, 1.4)
    st = solve_tov_and_static_tide(eos, pc)
    assert abs(st["M_msun"] - 1.4) < 1e-9
    M, R = st["M_km"], st["R_km"]

    S_lo, ik2_lo, _, _, _ = tidal_phase_and_invk2(st, 0.008)
    assert abs(abs(S_lo) - 1.0) < 1e-10
    grid = np.linspace(0.028, 0.050, 6)
    vals = [tidal_phase_and_invk2(st, w)[1] for w in grid]
    br = next((grid[i], grid[i + 1]) for i in range(len(grid) - 1) if vals[i] > 0.0 and vals[i + 1] < 0.0)
    om_f_eft = brentq(lambda w: tidal_phase_and_invk2(st, w)[1], br[0], br[1], xtol=1e-8)
    dw = 5e-4 * om_f_eft
    dik2 = (tidal_phase_and_invk2(st, om_f_eft + dw)[1] - tidal_phase_and_invk2(st, om_f_eft - dw)[1]) / (2.0 * dw)
    k_f = -2.0 / (om_f_eft * dik2); k2_bg = st["k2_0"] - k_f
    SR_f = Sigma_R_4PM(M, R, om_f_eft, mu=1.0 / R)
    gam_gw_4pm = (2.0 / 15.0) * k_f * (R**5) * (om_f_eft**6) * SR_f.imag
    gam_gw_0pm = (2.0 / 15.0) * k_f * (R**5) * (om_f_eft**6)

    def _eq_qnm(x):
        oc = x[0] + 1j * x[1]
        si = solve_interior_polar(st, oc)
        Ai, Ao = exterior_zerilli_amplitudes(M, si["r_end"], si["Z_R"], si["dZ_drs_R"], oc)
        r = Ai / Ao
        return [r.real, r.imag]
    rq = root(_eq_qnm, [om_f_eft, -gam_gw_4pm], method='hybr', tol=1e-8)
    om_qnm, gam_gw = rq.x[0], -rq.x[1]
    rel_4pm = (gam_gw_4pm - gam_gw) / gam_gw
    rel_0pm = (gam_gw_0pm - gam_gw) / gam_gw
    assert abs(rel_4pm) < 3e-3

    dv_f = driven_viscous_rates(st, om_f_eft)
    gam_sh = gam_gw_4pm * (dv_f["P_sh"] / (4.0 * dv_f["P_inc"]))
    gam_bk = gam_gw_4pm * (dv_f["P_bk"] / (4.0 * dv_f["P_inc"]))
    gam_sh_cow = dv_f["P_sh"] / (2.0 * dv_f["E_fl"])
    E_GR_over_E_fl = (2.0 * dv_f["P_inc"] / gam_gw_4pm) / dv_f["E_fl"]
    assert 0.80 < E_GR_over_E_fl < 0.95
    dv_lo = driven_viscous_rates(st, 0.008)
    SR_lo = Sigma_R_4PM(M, R, 0.008, mu=1.0 / R)
    k2_lo = 1.0 / dv_lo["inv_k2"]
    k2_1_baro = (dv_lo["P_sh"] / dv_lo["P_inc"]) / ((16.0 / 15.0) * ((R * 0.008)**6) * ((k2_lo / st["k2_0"])**2) * SR_lo.imag)
    k2_1_f = 2.0 * k_f * gam_sh / (R * (om_f_eft**2))
    T_crit_sh = 1e5 * np.sqrt(gam_sh / gam_gw_4pm)
    T_crit_bk_raw = 1e9 * (gam_gw_4pm / gam_bk)**(1.0 / 6.0)

    def _AB_crit(w):
        k2i = k2_bg + (k_f * om_f_eft**2) / ((om_f_eft**2 - w**2) - 2j * gam_gw_4pm * w)
        iF = 1.0 / ((4.0 / 3.0) * k2i)
        sr = Sigma_R_4PM(M, R, w, mu=1.0 / R)
        x5 = ((R * w)**5) / 5.0
        return iF.real - x5 * sr.real, -iF.imag, x5 * sr.imag
    om_peak = brentq(lambda w: _AB_crit(w)[0], om_f_eft * 0.995, om_f_eft * 1.005, xtol=1e-12)
    Ac, Bvc, Bgc = _AB_crit(om_peak)
    abs_crit = 4.0 * Bvc * Bgc / (Ac**2 + (Bvc + Bgc)**2)
    assert abs(abs_crit - 1.0) < 1e-6

    star_results[name] = {
        "st": st, "om_f": om_qnm, "om_f_eft": om_f_eft, "f_hz": om_qnm * KM1_TO_HZ,
        "gam_gw": gam_gw, "gam_gw_4pm": gam_gw_4pm, "tau_gw": 1.0 / (gam_gw * KM1_TO_RADS),
        "k_f": k_f, "k2_bg": k2_bg, "gam_sh": gam_sh, "gam_bk": gam_bk,
        "gam_sh_cow": gam_sh_cow, "E_ratio": E_GR_over_E_fl,
        "k2_1_baro": k2_1_baro, "k2_1_f": k2_1_f, "T_crit_sh": T_crit_sh, "T_crit_bk_raw": T_crit_bk_raw,
        "ImSig_f": SR_f.imag
    }
    print(f"  {name:7s} {R:7.4f} {st['C']:7.5f} {st['k2_0']:7.5f} {1e5*st['k2_1_strat']:7.4f} | {om_qnm*KM1_TO_HZ:7.2f} {1.0/(gam_gw*KM1_TO_RADS):8.4f} {k_f:7.5f} | {rel_4pm:+9.2e} {rel_0pm:+9.2e}")

print("\n  Viscous f-mode damping, barotropic-vs-stratified shift, and critical coupling:")
print(f"  {'EOS':7s} {'tau_sh(1e5K)':>12s} {'tau_bk(1e9K)':>12s} {'T_crit^sh(K)':>12s} {'k2_baro/strat':>13s} {'k2_f/k2_baro':>12s} {'E_GR/E_fl':>9s}")
for name in ["Poly_n1", "SLy4", "APR4", "MPA1"]:
    r = star_results[name]; st = r["st"]
    tau_sh = 1.0 / (r["gam_sh"] * KM1_TO_RADS); tau_bk = 1.0 / (r["gam_bk"] * KM1_TO_RADS)
    print(f"  {name:7s} {tau_sh:10.3f} s {tau_bk:10.2e} s {r['T_crit_sh']:12.3e} {r['k2_1_baro']/st['k2_1_strat']:13.4f} {r['k2_1_f']/r['k2_1_baro']:12.4f} {r['E_ratio']:9.4f}")
print("  -> PASS (All 4 EOSs matched to 4PM EFT within 0.25%; critical coupling 1-|S|^2=1 verified)")


# --- B.4: Hyperbolic Scattering Energy Deposition WITH 1PM Validity & Error Analysis ---
print("\n[B.4] Relativistic Hyperbolic Scattering Energy Deposition & Straight-Line Validity Analysis")

def alpha_E_m2_1pm(gamma, u, eta=0.65):
    """Exact 1PM companion-field (G m_2 / b) log-derivative d(ln |tilde E(om)|^2)/d(eps_2) via complex-tau contour."""
    p = np.sqrt(gamma**2 - 1.0); om = p * u
    ch_end = 1.0 + 42.0 / max(u * eta, 0.1)
    s_end = max(np.sqrt(ch_end**2 - 1.0) / p, 20.0 / p)
    s0 = 1.0 / p; x_max = np.arcsinh(s_end / s0)
    xi, wi = np.polynomial.legendre.leggauss(240)
    xg = x_max * xi; wg = x_max * wi
    s = s0 * np.sinh(xg); ds = s0 * np.cosh(xg); sq = np.sqrt(1.0 + (p * s)**2)
    tau = s + 1j * (eta / p) * sq; dtau_w = wg * ds * (1.0 + 1j * eta * p * s / sq)
    ph = np.exp(1j * om * s - u * eta * (sq - 1.0)) * dtau_w
    x = p * tau; r0 = np.sqrt(1.0 + x**2)
    r1 = -(gamma**2 / p**2) + (tau / (p * r0)) * np.arcsinh(x)
    Psi0 = np.arctan(x / gamma)
    Psi1 = (gamma / p**2) * (x * r0 + np.arcsinh(x)) / (gamma**2 + x**2)
    def _E_at(eps):
        r = r0 + eps * r1; uv = 1.0 / r; Psi = Psi0 + eps * Psi1
        u3 = uv**3; k2 = 1.0 + (p * uv)**2; cP = np.cos(Psi); sP = np.sin(Psi)
        return np.array([u3 * (1.0 - 3.0 * k2 * cP**2), u3 * (1.0 - 3.0 * k2 * sP**2),
                         u3 * (1.0 + 3.0 * (p * uv)**2), -3.0 * u3 * k2 * sP * cP])
    de = 1e-6 * min(1.0, p**2)
    E0 = _E_at(0.0); E1 = (_E_at(+de) - _E_at(-de)) / (2.0 * de)
    tE0 = E0 @ ph; tE1 = E1 @ ph; wts = np.array([1.0, 1.0, 1.0, 2.0])
    return 2.0 * np.sum(wts * np.real(np.conj(tE0) * tE1)) / np.sum(wts * (np.abs(tE0)**2))

def alpha_E_m1_1pm(sig, u, eta=0.35, N_tau=220):
    """
    Exact 1PM self-field (G m_1 / b) log-derivative of electric-parity (m=-2,0,+2) tidal spectrum
    using overflow-free stripped Teukolsky radial wave functions R_0^up, R_1^up.
    Returns (alpha_full, alpha_bare) where alpha_full = alpha_bare + 2*pi*om separates the
    wave-zone Sommerfeld focusing term (+2*pi*G*m_1*om) from orbital/propagation bending.
    """
    p = np.sqrt(sig**2 - 1.0); om = p * u
    decay_rate = om * (sig - p) * eta
    s_end = max(36.0 / max(decay_rate, 0.05), 24.0 / p)
    s0 = 1.0 / p; x_max = np.arcsinh(s_end / s0)
    xi_t, wi_t = np.polynomial.legendre.leggauss(N_tau)
    x_grid = x_max * xi_t; w_grid = x_max * wi_t
    s = s0 * np.sinh(x_grid); ds_dx = s0 * np.cosh(x_grid); sq_s = np.sqrt(1.0 + (p * s)**2)
    tau = s + 1j * (eta / p) * sq_s; dtau_w = w_grid * ds_dx * (1.0 + 1j * (eta * p) * s / sq_s)
    r0 = np.sqrt(1.0 + (p * tau)**2); r0_p = (p**2) * tau / r0
    asinh_pt = np.arcsinh(p * tau); t0 = sig * tau; exp_m_iphi0 = (1.0 - 1j * p * tau) / r0
    r1 = -(sig**2 / p**2) + (tau / (p * r0)) * asinh_pt
    r1_p = (1.0 / (p * r0**3)) * asinh_pt + tau / (r0**2)
    t1 = (2.0 * sig / p) * asinh_pt
    phi1 = ((2.0 * sig**2 - 1.0) / p) * (tau / r0) + asinh_pt / (p**2 * r0**2) + (2.0 * sig**2 - 1.0) / (p**2)
    eps_d = 1e-6 * min(p**2, 1.0)
    # Overflow/underflow-safe constant phase shift:
    re_max = np.max(np.real(1j * om * (t0 + r0)))

    def _eval_even(eps1):
        r = r0 + eps1 * r1; ur = r0_p + eps1 * r1_p; t = t0 + eps1 * t1
        f = 1.0 - 2.0 * eps1 / r; rdot = (f / sig) * ur; x = om * r
        R0, R0p, R0pp = R0_up_stripped(x)
        if eps1 != 0.0:
            R1, R1p, R1pp = R1_up_stripped(x)
            R = (R0 + (eps1 * om) * R1) / (om**3); dR = (R0p + (eps1 * om) * R1p) / (om**2); d2R = (R0pp + (eps1 * om) * R1pp) / om
        else:
            R = R0 / (om**3); dR = R0p / (om**2); d2R = R0pp / om
        one_p = 1.0 + rdot / f
        L0 = (sig / (r**2 * f)) * (one_p**2) * R
        L1 = (1j * p / r**3) * one_p * ((2.0 + 1j * om * r / f) * R - r * dR)
        L2 = (p**2 * f / (sig * r**4)) * (
            (1.0 / f**2) * (1j * om * eps1 + 0.5 * (om * r)**2 - 1j * om * r) * R
            + (1.0 + 1j * om * r / f) * r * dR - 0.5 * (r**2) * d2R
        )
        base_ph = np.exp(1j * om * (t + r) - re_max) * (sig / f) * dtau_w
        return np.array([np.sum(base_ph * (exp_m_iphi0**m) * np.exp(-1j * m * eps1 * phi1)
                                * (B_COEFFS[m][0] * L0 + B_COEFFS[m][1] * L1 + B_COEFFS[m][2] * L2)) for m in (-2, 0, 2)])

    v0 = _eval_even(0.0); dv = (_eval_even(+eps_d) - _eval_even(-eps_d)) / (2.0 * eps_d)
    s0 = np.sum(np.abs(v0)**2); ds = 2.0 * np.sum(np.real(np.conj(v0) * dv))
    a_bare = ds / s0
    return a_bare + 2.0 * np.pi * om, a_bare

def marck_low_omega_ratio(gamma, eps):
    """Exact nonlinear Schwarzschild-Marck ratio I_low(eps)/I_low(0) for int dtau |dot E|^2."""
    p = np.sqrt(gamma**2 - 1.0); L = p
    I0 = (225.0 * np.pi / 512.0) * p * (21.0 * gamma**4 - 14.0 * gamma**2 + 9.0)
    if eps == 0.0:
        return 1.0
    f_poly = lambda u: 2.0 * eps * u**3 - u**2 + (2.0 * eps / L**2) * u + 1.0
    if eps > 0:
        disc = 1.0 - 12.0 * eps**2 / (L**2)
        if disc <= 0: return np.nan
        u_min_loc = (1.0 + np.sqrt(disc)) / (6.0 * eps)
        if f_poly(u_min_loc) >= 0.0: return np.nan
        u_max = brentq(f_poly, 0.0, u_min_loc, xtol=1e-15)
    else:
        u_max = brentq(f_poly, 0.5, 1.5, xtol=1e-15)
    def Q_poly(u):
        return (u_max + u) - 2.0 * eps * (u**2 + u_max * u + u_max**2 + 1.0 / L**2)
    xi_q, wi_q = np.polynomial.legendre.leggauss(100)
    a_grid = 0.25 * np.pi * (xi_q + 1.0); w_a = 0.25 * np.pi * wi_q
    def dPsi_da(a, y):
        u = u_max * np.sin(a)**2
        return [-(2.0 * np.sqrt(u_max) * np.sin(a) * gamma) / ((1.0 + (L * u)**2) * np.sqrt(Q_poly(u)))]
    sol_psi = solve_ivp(dPsi_da, [0.5 * np.pi, 0.0], [0.0], method='DOP853', rtol=1e-12, atol=1e-14, dense_output=True)
    tot = 0.0
    for a, wa in zip(a_grid, w_a):
        u = u_max * np.sin(a)**2
        if u < 1e-15: continue
        sqQ = np.sqrt(Q_poly(u))
        dPsi_dt = gamma * L * u**2 / (1.0 + (L * u)**2)
        du_dt = -L * u**2 * np.sqrt(u_max - u) * sqQ
        dtau_da = 2.0 * np.sqrt(u_max) * np.sin(a) / (L * u**2 * sqQ)
        Psi = sol_psi.sol(a)[0]; cP, sP = np.cos(Psi), np.sin(Psi)
        u3 = u**3; k2 = 1.0 + (L * u)**2; du3 = 3.0 * u**2; d_u3k2 = du3 * k2 + u3 * 2.0 * L**2 * u
        dE11 = (du3 - 3.0 * d_u3k2 * cP**2) * du_dt + (6.0 * u3 * k2 * sP * cP) * dPsi_dt
        dE22 = (du3 - 3.0 * d_u3k2 * sP**2) * du_dt + (-6.0 * u3 * k2 * sP * cP) * dPsi_dt
        dE12 = (-3.0 * d_u3k2 * sP * cP) * du_dt + (-3.0 * u3 * k2 * (cP**2 - sP**2)) * dPsi_dt
        dE33 = (du3 * (1.0 + 3.0 * (L * u)**2) + 6.0 * u3 * L**2 * u) * du_dt
        tot += 2.0 * wa * dtau_da * (dE11**2 + dE22**2 + dE33**2 + 2.0 * dE12**2)
    return tot / I0

def marck_curved_fmode_ratio(gamma, u_f, eps_orb):
    """Nonlinear curved-orbit Marck ratio |tilde E(om_f; curved)|^2 / |tilde E(om_f; straight)|^2 for moderate u_f <= 12."""
    p = np.sqrt(gamma**2 - 1.0); L = p
    f_poly = lambda u: 2.0 * eps_orb * u**3 - u**2 + (2.0 * eps_orb / L**2) * u + 1.0
    disc = 1.0 - 12.0 * eps_orb**2 / (L**2)
    if disc <= 0: return np.nan
    u_min_loc = (1.0 + np.sqrt(disc)) / (6.0 * eps_orb)
    if f_poly(u_min_loc) >= 0.0: return np.nan
    u_max = brentq(f_poly, 0.0, u_min_loc, xtol=1e-15)
    r_p = 1.0 / u_max; tau_max = 50.0 / p
    def rhs(tau, Y):
        r, vr, Psi = Y
        return [vr, -eps_orb / r**2 + L**2 / r**3 - 3.0 * eps_orb * L**2 / r**4, gamma * L / (r**2 + L**2)]
    sol = solve_ivp(rhs, [0.0, tau_max], [r_p, 0.0, 0.0], method='DOP853', rtol=1e-12, atol=1e-14, dense_output=True)
    N = 4000; t_grid = np.linspace(0.0, tau_max, N + 1); dt = t_grid[1] - t_grid[0]
    r_g, _, Psi_g = sol.sol(t_grid); u_g = 1.0 / r_g
    u3 = u_g**3; k2 = 1.0 + (L * u_g)**2; cP = np.cos(Psi_g); sP = np.sin(Psi_g)
    w = np.full(N + 1, 2.0 * dt); w[0] = dt; w[-1] = dt
    om = p * u_f; cw = w * np.cos(om * t_grid); sw = w * np.sin(om * t_grid)
    t11 = np.dot(cw, u3 * (1.0 - 3.0 * k2 * cP**2))
    t22 = np.dot(cw, u3 * (1.0 - 3.0 * k2 * sP**2))
    t33 = np.dot(cw, u3 * (1.0 + 3.0 * (L * u_g)**2))
    t12 = np.dot(sw, -3.0 * u3 * k2 * sP * cP)
    S_curv = (p**2 / 8.0) * (t11**2 + t22**2 + t33**2 + 2.0 * t12**2)
    return S_curv / S_E_norm(u_f, gamma)

# Compute exact 1PM low-omega coefficients for shear (int u^2 S_E du, ~ b^-7) and bulk (int u^4 S_E du, ~ b^-9):
ALPHA_LOW_CACHE = {}
ALPHA_UF_CACHE = {}

def get_alpha_uf(gamma, u_f):
    key = (round(float(gamma), 8), round(float(u_f), 8))
    if key not in ALPHA_UF_CACHE:
        a2_r = alpha_E_m2_1pm(gamma, u_f)
        a1_r_tot, a1_r_bare = alpha_E_m1_1pm(gamma, u_f)
        ALPHA_UF_CACHE[key] = (a2_r, a1_r_tot, a1_r_bare)
    return ALPHA_UF_CACHE[key]

def get_alpha_low(gamma):
    if gamma in ALPHA_LOW_CACHE:
        return ALPHA_LOW_CACHE[gamma]
    h = 1e-4 * (gamma**2 - 1.0)
    a2_sh = (marck_low_omega_ratio(gamma, +h) - marck_low_omega_ratio(gamma, -h)) / (2.0 * h)
    xi_u, wi_u = np.polynomial.legendre.leggauss(16)
    num1_sh = 0.0; den_sh = 0.0
    num1_bk = 0.0; num2_bk = 0.0; den_bk = 0.0
    for a, b in [(0.0, 3.0), (3.0, 12.0)]:
        ug = 0.5 * (b - a) * xi_u + 0.5 * (b + a); wg = 0.5 * (b - a) * wi_u
        for u, w in zip(ug, wg):
            se = S_E_norm(u, gamma)
            af, _ = alpha_E_m1_1pm(gamma, u, N_tau=180)
            a2_u = alpha_E_m2_1pm(gamma, u)
            w2 = w * (u**2) * se; w4 = w * (u**4) * se
            den_sh += w2; num1_sh += w2 * af
            den_bk += w4; num1_bk += w4 * af; num2_bk += w4 * a2_u
    ALPHA_LOW_CACHE[gamma] = (a2_sh, num1_sh / den_sh, num2_bk / den_bk, num1_bk / den_bk)
    return ALPHA_LOW_CACHE[gamma]

# Verify Newtonian Galilean invariance of alpha_E^(m1) vs alpha_E^(m2) at gamma = 1.005:
_a2_n = alpha_E_m2_1pm(1.005, 5.0)
_a1_n, _ = alpha_E_m1_1pm(1.005, 5.0)
assert abs(_a1_n / _a2_n - 1.0) < 0.01
print(f"  1PM two-body spectrum error check (Newtonian g=1.005, u=5): alpha_m2={_a2_n:+.2f}, alpha_m1={_a1_n:+.2f} (ratio={_a1_n/_a2_n:.4f})")

def hyperbolic_energies_with_errors(res, b_over_R, gamma, T_inf_K, m2_msun=1.4, inc_shear=True, inc_bulk=False, use_baro=True):
    st = res["st"]; M, R = st["M_km"], st["R_km"]; m2 = m2_msun * MSUN_KM
    b = b_over_R * R; v_rel = np.sqrt(gamma**2 - 1.0)
    om_f = res["om_f_eft"]; k_f = res["k_f"]; k2_bg = res["k2_bg"]
    E_tot = np.sqrt(M**2 + m2**2 + 2.0 * M * m2 * gamma)
    chi_1pm = (2.0 * E_tot / b) * (2.0 * gamma**2 - 1.0) / (gamma**2 - 1.0)
    u_f = om_f * b / v_rel

    T5 = T_inf_K / 1e5; T9 = T_inf_K / 1e9
    gam_sh = (res["gam_sh"] / (T5**2)) if inc_shear else 0.0
    gam_bk_f = (res["gam_bk"] * (T9**6)) if inc_bulk else 0.0
    k2_1_base = res["k2_1_baro"] if use_baro else st["k2_1_strat"]
    k2_1_tot = (k2_1_base / (T5**2)) if inc_shear else 0.0
    k2_1_f = 2.0 * k_f * gam_sh / (R * (om_f**2))
    k2_1_bg = k2_1_tot - k2_1_f

    dE_low_km = (75.0 * np.pi / 512.0) * (m2**2) * (R**6) * k2_1_tot / (b**7) * v_rel * (21.0 * gamma**4 - 14.0 * gamma**2 + 9.0)

    def _ints(om):
        if om <= 0.0: return 0.0, 0.0
        SE = S_E_norm(om * b / v_rel, gamma)
        if SE == 0.0: return 0.0, 0.0
        E_sq = (8.0 * (m2**2) / ((gamma**2 - 1.0) * (b**4))) * SE
        gam_v = gam_sh + gam_bk_f * ((om / om_f)**2)
        k2_int = (k2_bg + 1j * R * om * k2_1_bg) + (k_f * om_f**2) / ((om_f**2 - om**2) - 2j * gam_v * om)
        inv_F = 1.0 / ((4.0 / 3.0) * k2_int)
        SR = Sigma_R_4PM(M, R, om, mu=1.0 / R)
        x5 = ((R * om)**5) / 5.0
        A = inv_F.real - x5 * SR.real; Bv = -inv_F.imag; Bg = x5 * SR.imag
        den = A**2 + (Bv + Bg)**2
        pref = (R**5) / (3.0 * np.pi)
        return pref * om * (0.75 * Bv / den) * E_sq, pref * om * (0.75 * Bg / den) * E_sq

    gam_tot = res["gam_gw_4pm"] + gam_sh + gam_bk_f
    om_cut = max(3.0 * om_f, 15.0 * v_rel / b)
    pts = sorted(set([0.0, om_f, om_cut] + [om_f + s * m * gam_tot for m in (1.0, 5.0, 25.0, 120.0) for s in (-1.0, 1.0) if 0.0 < om_f + s * m * gam_tot < om_cut]))
    dEh = sum(quad(lambda w: _ints(w)[0], a, c, epsabs=0.0, epsrel=1e-9, limit=100)[0] for a, c in zip(pts[:-1], pts[1:]))
    dEg = sum(quad(lambda w: _ints(w)[1], a, c, epsabs=0.0, epsrel=1e-9, limit=100)[0] for a, c in zip(pts[:-1], pts[1:]))

    E_sq_f = (8.0 * (m2**2) / ((gamma**2 - 1.0) * (b**4))) * S_E_norm(u_f, gamma)
    dE_res_tot = ((R**5) * k_f * (om_f**2) / 6.0) * E_sq_f
    gv_f = gam_sh + gam_bk_f
    br = gv_f / (gv_f + res["gam_gw_4pm"])
    dE_res_heat = br * dE_res_tot / MSUN_KM
    f_res = min(1.0, dE_res_heat / (dEh / MSUN_KM)) if dEh > 0 else 0.0

    # Exact 1PM error estimates (orbital-bending vs total including wave-zone Sommerfeld +2*pi*G*m_1*om_f):
    eps1 = M / b; eps2 = m2 / b
    a2_sh, a1_sh, a2_bk, a1_bk = get_alpha_low(gamma)
    d1_low = (eps2 * a2_sh + eps1 * a1_sh) if inc_shear else (eps2 * a2_bk + eps1 * a1_bk)
    if u_f < 30.0:
        a2_r, a1_r_tot, a1_r_bare = get_alpha_uf(gamma, u_f)
        d1_res_orb = eps2 * a2_r + eps1 * a1_r_bare
        d1_res_tot = eps2 * a2_r + eps1 * a1_r_tot
    else:
        d1_res_orb = 0.0; d1_res_tot = 0.0
    d1_orb = (1.0 - f_res) * d1_low + f_res * d1_res_orb
    d1_tot = (1.0 - f_res) * d1_low + f_res * d1_res_tot
    return {
        "dE_heat": dEh / MSUN_KM, "dE_gw": dEg / MSUN_KM, "dE_low": dE_low_km / MSUN_KM,
        "dE_res_heat": dE_res_heat, "br": br, "chi_1pm": chi_1pm, "u_f": u_f,
        "d1_low": d1_low, "d1_res_orb": d1_res_orb, "d1_res_tot": d1_res_tot,
        "d1_orb": d1_orb, "d1_tot": d1_tot, "somm_1pm": 2.0 * np.pi * M * om_f,
    }

r_sly = star_results["SLy4"]
print(f"  SLy4 1.4 Msun self-field Sommerfeld floor at f-mode: 2*pi*G*m1*om_f = {2.0*np.pi*r_sly['st']['M_km']*r_sly['om_f_eft']:+.4f} (4PM Im[Sigma_R]-1 = {r_sly['ImSig_f']-1.0:+.4f})")

# [B.4a] Validated weak-deflection straight-line rows (chi_1PM <= 0.11 rad, |d1_orb| <= 23%):
VALID_ROWS = [
    (500, 1.05), (200, 1.05), (50, 1.20), (50, 1.50), (50, 2.00),  # low-omega weak-deflection
    (50, 3.00), (30, 2.00), (30, 3.00), (20, 2.00), (20, 3.00),    # relativistic weak-deflection resonant
]
print("\n  [B.4a] VALIDATED Weak-Deflection Straight-Line Tables (SLy4, 1.4+1.4 Msun; chi_1PM <= 0.11 rad; d1_orb <= 23% shear, <= 29% bulk):")
for label, T_K, is_sh, is_bk in [
    ("SLy4 Cold Shear (T_inf = 1.0e5 K)",      1e5,                True,  False),
    ("SLy4 Critical Shear (T_inf = T_crit)",   r_sly["T_crit_sh"], True,  False),
    ("SLy4 Hot Mod-Urca Bulk (T_inf = 1e10K)", 1e10,               False, True),
]:
    _o0 = hyperbolic_energies_with_errors(r_sly, 500, 1.05, T_K, inc_shear=is_sh, inc_bulk=is_bk)
    _br_s = f"{_o0['br']:.5f}" if _o0["br"] >= 1e-4 else f"{_o0['br']:.2e}"
    print(f"\n  {label} [T_inf = {T_K:.3e} K, BR_heat = {_br_s}]:")
    print(f"  {'b/R':>5s} {'gam':>4s} {'chi1PM':>6s} {'u_f':>6s} | {'dE_heat(Msun)':>13s} {'dE_low(Msun)':>13s} {'heat/low':>8s} | {'dE_GW_f(Msun)':>13s} {'res/heat':>8s} | {'d1_orb':>7s} {'d1_tot':>7s}")
    for b_R, g in VALID_ROWS:
        o = hyperbolic_energies_with_errors(r_sly, b_R, g, T_K, inc_shear=is_sh, inc_bulk=is_bk)
        assert o["chi_1pm"] <= 0.11, f"Row ({b_R}, {g}) exceeds weak-deflection bound: chi={o['chi_1pm']}"
        assert abs(o["d1_orb"]) <= (0.25 if is_sh else 0.35), f"Row ({b_R}, {g}) exceeds 1PM orbital bound: d1_orb={o['d1_orb']}"
        r_lo = o["dE_heat"] / o["dE_low"] if o["dE_low"] > 0 else np.nan
        r_rs = o["dE_res_heat"] / o["dE_heat"] if o["dE_heat"] > 0 else np.nan
        print(f"  {b_R:5d} {g:4.2f} {o['chi_1pm']:6.4f} {o['u_f']:6.2f} | {o['dE_heat']:13.5e} {o['dE_low']:13.5e} {r_lo:8.3f} | {o['dE_gw']:13.5e} {r_rs:8.5f} | {o['d1_orb']:+7.3f} {o['d1_tot']:+7.3f}")
        if is_sh and b_R == 500 and g == 1.05:
            assert abs(r_lo - 1.0) < 1e-4, f"Low-omega recovery failed: {r_lo}"
        if b_R == 20 and g == 3.00:
            assert abs(r_rs - 1.0) < 3e-3, f"Resonant branching recovery failed: {r_rs}"
            if label.startswith("SLy4 Critical"):
                assert abs(o["br"] - 0.5) < 1e-6
                assert abs(o["dE_heat"] / o["dE_gw"] - 1.0) < 5e-3

# [B.4b] Quarantined strong-deflection diagnostic table (previous submission rows OUTSIDE straight-line validity):
print("\n  [B.4b] QUARANTINED Strong-Deflection / Marginal Diagnostic (SLy4, 1.4 + 1.4 Msun, Cold Shear T_inf = 1e5 K):")
print(f"  {'b/R':>5s} {'gam':>4s} {'chi1PM':>7s} {'u_f':>6s} | {'heat/low':>9s} {'res/heat':>8s} | {'d1_orb':>8s} {'d1_tot':>8s} {'nl_ratio':>10s} | {'Validity verdict'}")
QUAR_ROWS = [(100, 1.05), (20, 1.05), (10, 1.05), (5, 1.05), (10, 1.20), (10, 1.50), (5, 1.50)]
for b_R, g in QUAR_ROWS:
    o = hyperbolic_energies_with_errors(r_sly, b_R, g, 1e5, inc_shear=True, inc_bulk=False)
    st_s = r_sly["st"]; M = st_s["M_km"]; b = b_R * st_s["R_km"]
    E_tot = M * np.sqrt(2.0 * (1.0 + g))
    r_rs = o["dE_res_heat"] / o["dE_heat"]
    if r_rs > 0.5 and o["u_f"] <= 10.0:
        nl_rat = marck_curved_fmode_ratio(g, o["u_f"], E_tot / b)
        nl_str = f"{nl_rat:10.2f}x" if nl_rat < 1e5 else f"{nl_rat:9.2e}x"
    else:
        nl_rat = marck_low_omega_ratio(g, E_tot / b)
        nl_str = f"{nl_rat:10.3f}x"
    verdict = "MARGINAL (low-om +32% 1PM)" if o["chi_1pm"] < 0.10 else "INVALID (outside straight-line)"
    print(f"  {b_R:5d} {g:4.2f} {o['chi_1pm']:7.4f} {o['u_f']:6.2f} | {o['dE_heat']/o['dE_low']:9.4f} {r_rs:8.5f} | {o['d1_orb']:+8.3f} {o['d1_tot']:+8.3f} {nl_str:>10s} | {verdict}")

# Assert reviewer's exact benchmark deflections at b/R=5,10, gamma=1.05:
o_5 = hyperbolic_energies_with_errors(r_sly, 5, 1.05, 1e5)
o_10 = hyperbolic_energies_with_errors(r_sly, 10, 1.05, 1e5)
assert abs(o_5["chi_1pm"] - 1.6816) < 0.005
assert abs(o_10["chi_1pm"] - 0.8408) < 0.005

# Validated 4-EOS comparison at b/R = 30, gamma = 3.00 (weak deflection chi_1PM ~ 0.059-0.073 rad, d1_orb ~ +7-9%):
print("\n  4-EOS comparison in validated weak-deflection resonant regime (b/R = 30, gamma = 3.00, T_inf = 1e5 K, 1.4+1.4 Msun):")
print(f"  {'EOS':7s} {'chi1PM':>6s} {'u_f':>5s} {'d1_orb':>7s} {'2piMw':>6s} | {'dE_heat(Msun)':>13s} {'heat/low':>8s} {'dE_GW_f(Msun)':>13s} {'BR_heat':>7s}")
for name in ["Poly_n1", "SLy4", "APR4", "MPA1"]:
    o = hyperbolic_energies_with_errors(star_results[name], 30, 3.00, 1e5, inc_shear=True, inc_bulk=False)
    assert o["chi_1pm"] < 0.08 and abs(o["d1_orb"]) < 0.12
    print(f"  {name:7s} {o['chi_1pm']:6.4f} {o['u_f']:5.2f} {o['d1_orb']:+7.3f} {o['somm_1pm']:+6.3f} | {o['dE_heat']:13.5e} {o['dE_heat']/o['dE_low']:7.2f}x {o['dE_gw']:13.5e} {o['br']:7.4f}")

print(f"\nALL VERIFICATION CHECKS PASSED (elapsed: {time.time() - t_start_all:.1f}s)")
