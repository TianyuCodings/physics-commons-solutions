#!/usr/bin/env python3
"""
Self-contained numerical verification script for PC-1710 (PC-001710):
Landau-damped transition from a Landau Fermi liquid to a charge-density-wave
insulator with a neutral Fermi surface (FL -> CDW*).

Uses only Python standard library, numpy, and scipy. Runs in ~10 seconds.
Exits with code 0 iff all analytical identities, RG fixed points, stability
eigenvalues, 2-loop AL vanishing checks, dynamical polarization functions,
Ioffe-Larkin static structure factors, and bipartite charge-variance scalings
pass all assertions.
"""

import sys
import numpy as np
from scipy import integrate, optimize, special


# =============================================================================
# PART 1: Fundamental 3D Momentum-Shell Loop Integrals & Dressed Phi Propagator
# =============================================================================

def F0(k):
    """Exact integral int_0^1 (k*u)/(1 + k*u) du = 1 - ln(1+k)/k."""
    if k == 0.0:
        return 0.0
    if k < 1e-4:
        return sum(((-1) ** n) * (k ** (n + 1)) / (n + 2) for n in range(15))
    return 1.0 - np.log(1.0 + k) / k


def F2(k):
    """Exact integral int_0^1 u^2 * (k*u)/(1 + k*u) du."""
    if k == 0.0:
        return 0.0
    if k < 0.15:
        return sum(((-1) ** n) * (k ** (n + 1)) / (n + 4) for n in range(25))
    return 1.0 / 3.0 - 1.0 / (2.0 * k) + 1.0 / (k ** 2) - np.log(1.0 + k) / (k ** 3)


def dF0(k):
    """dF0/dk = int_0^1 u / (1 + k*u)^2 du."""
    if k < 0.05:
        return sum(((-1) ** n) * (n + 1) * (k ** n) / (n + 2) for n in range(25))
    return (np.log(1.0 + k) - k / (1.0 + k)) / (k ** 2)


def dF2(k):
    """dF2/dk = int_0^1 u^3 / (1 + k*u)^2 du."""
    if k < 0.2:
        return sum(((-1) ** n) * (n + 1) * (k ** n) / (n + 4) for n in range(30))
    return (
        1.0 / (2.0 * k ** 2)
        - 2.0 / (k ** 3)
        + 3.0 * np.log(1.0 + k) / (k ** 4)
        - 1.0 / (k ** 3 * (1.0 + k))
    )


def Z_func(k):
    """Universal dynamical-exponent shape function Z(k) = 3*F2(k) - F0(k)."""
    return 3.0 * F2(k) - F0(k)


def verify_loop_integrals():
    print("=" * 72)
    print("CHECK 1: 3D Loop Integrals, Dressed Propagator Functions, & Z_max")
    print("=" * 72)

    # Verify bare shell integrals (kappa -> 0 limit)
    c_om = integrate.dblquad(
        lambda ph, th: abs(np.cos(th)) * (4 * np.cos(th) ** 2 - 1) * np.sin(th) / (2 * np.pi) ** 3,
        0, np.pi, 0, 2 * np.pi
    )[0]
    c_k = integrate.dblquad(
        lambda ph, th: abs(np.cos(th)) * (4 * np.sin(th) ** 2 * np.cos(ph) ** 2 - 1) * np.sin(th) / (2 * np.pi) ** 3,
        0, np.pi, 0, 2 * np.pi
    )[0]
    c_v = integrate.dblquad(
        lambda ph, th: abs(np.cos(th)) * np.sin(th) / (2 * np.pi) ** 3,
        0, np.pi, 0, 2 * np.pi
    )[0]
    assert abs(c_om - 1.0 / (4 * np.pi ** 2)) < 1e-12
    assert abs(c_k) < 1e-12
    assert abs(c_v - 1.0 / (4 * np.pi ** 2)) < 1e-12
    print(f"  Bare self-energy omega^2 coeff : {c_om:.10f} == 1/(4 pi^2) = {1/(4*np.pi**2):.10f}")
    print(f"  Bare self-energy k^2     coeff : {c_k:.10e} == 0")
    print(f"  Bare vertex              coeff : {c_v:.10f} == 1/(4 pi^2) = {1/(4*np.pi**2):.10f}")

    # Verify closed-form F0, F2, dF0, dF2 against direct quadrature
    for kap in [0.01, 0.1, 0.5, 2.0, 10.0, 100.0]:
        f0_q = integrate.quad(lambda u: (kap * u) / (1.0 + kap * u), 0, 1, epsabs=1e-13, epsrel=1e-13)[0]
        f2_q = integrate.quad(lambda u: u ** 2 * (kap * u) / (1.0 + kap * u), 0, 1, epsabs=1e-13, epsrel=1e-13)[0]
        df0_q = integrate.quad(lambda u: u / (1.0 + kap * u) ** 2, 0, 1, epsabs=1e-13, epsrel=1e-13)[0]
        df2_q = integrate.quad(lambda u: u ** 3 / (1.0 + kap * u) ** 2, 0, 1, epsabs=1e-13, epsrel=1e-13)[0]
        assert abs(F0(kap) - f0_q) < 1e-12
        assert abs(F2(kap) - f2_q) < 1e-12
        assert abs(dF0(kap) - df0_q) < 1e-12
        assert abs(dF2(kap) - df2_q) < 1e-12

    # Verify exact global maximum of Z(kappa) at kappa = 3!
    res = optimize.minimize_scalar(lambda k: -Z_func(k), bounds=(0.5, 10.0), method="bounded", options={"xatol": 1e-10})
    k_zmax = optimize.brentq(lambda k: 3.0 * dF2(k) - dF0(k), 1.0, 5.0, xtol=1e-14)
    z_exact_max = (4.0 / 9.0) * np.log(2.0) - 1.0 / 6.0
    assert abs(res.x - 3.0) < 1e-6
    assert abs(k_zmax - 3.0) < 1e-13
    assert abs(Z_func(3.0) - z_exact_max) < 1e-14
    assert abs(3.0 * dF2(3.0) - dF0(3.0)) < 1e-14
    print(f"  Exact global max of Z(kappa)   : kappa = {k_zmax:.13f} (exact 3)")
    print(f"  Z(3) = (4/9)ln(2) - 1/6        : {Z_func(3.0):.12f} == {z_exact_max:.12f}")
    print("  [PASS] All Check 1 identities verified.\n")


# =============================================================================
# PART 2: Two-Loop Aslamazov-Larkin Vanishing Check at Finite kappa
# =============================================================================

def verify_al_vanishing():
    print("=" * 72)
    print("CHECK 2: 3D Triangle Identity & Vanishing UV Log Divergence of AL Diagrams")
    print("=" * 72)

    # 1. Verify exact 3D triangle integral T(Q, P) = 1/(8 |Q| |P| |Q - P|)
    Q = np.array([1.2, 0.3, -0.5])
    P = np.array([0.4, -0.8, 1.1])
    q2, p2, qp2 = np.dot(Q, Q), np.dot(P, P), np.dot(Q - P, Q - P)
    t_num = integrate.dblquad(
        lambda y, x: (x * (1 - x - y) * q2 + y * (1 - x - y) * p2 + x * y * qp2) ** (-1.5),
        0, 1, lambda x: 0, lambda x: 1 - x, epsabs=1e-11, epsrel=1e-11
    )[0] / (16.0 * np.pi)
    t_ex = 1.0 / (8.0 * np.linalg.norm(Q) * np.linalg.norm(P) * np.linalg.norm(Q - P))
    assert abs(t_num - t_ex) / t_ex < 1e-11
    print(f"  3D massless triangle T(Q,P)    : rel err = {abs(t_num - t_ex)/t_ex:.2e}")

    # 2. Verify UV radial integrand R(r) = c0 + 0/r + c2/r^2 + ... (zero 1/r log divergence!)
    th, wth = np.polynomial.legendre.leggauss(80)
    th = 0.5 * np.pi * (th + 1.0)
    wth = 0.5 * np.pi * wth
    ph, wph = np.polynomial.legendre.leggauss(40)
    ph = np.pi * (ph + 1.0)
    wph = np.pi * wph
    TH, PH = np.meshgrid(th, ph, indexing="ij")
    W = np.outer(wth, wph)
    sinTH = np.sin(TH)
    cosTH = np.cos(TH)
    sinTHcosPH = sinTH * np.cos(PH)
    sinTHsinPH = sinTH * np.sin(PH)

    def f_prop(kap, u):
        return 1.0 if np.isinf(kap) else (kap * u) / (1.0 + kap * u)

    def R_shell(r, Q0, q, k1, k2):
        P0 = r * cosTH
        Px = r * sinTHcosPH
        Py = r * sinTHsinPH
        QP = np.sqrt((Q0 - P0) ** 2 + (q - Px) ** 2 + Py ** 2)
        u1 = np.abs(cosTH)
        u2 = np.abs(Q0 - P0) / QP
        return np.sum(W * sinTH * r * f_prop(k1, u1) * f_prop(k2, u2) / QP) / (2 * np.pi) ** 3

    for label, k1, k2 in [("(lambda, Phi) kappa=2", np.inf, 2.0), ("(Phi, Phi) kappa=2", 2.0, 2.0)]:
        c0 = R_shell(1e6, 0.0, 0.0, k1, k2)
        for Q0, q in [(1.0, 0.0), (0.0, 1.0), (0.6, 0.8)]:
            r1, r2 = 100.0, 200.0
            d1 = r1 * (R_shell(r1, Q0, q, k1, k2) - c0)
            d2 = r2 * (R_shell(r2, Q0, q, k1, k2) - c0)
            # If R - c0 = c2/r^2, then r*(R-c0) halves when r doubles (ratio ~ 0.5),
            # and Richardson extrapolation c1 = 2*d2 - d1 vanishes!
            c1_extrap = 2.0 * d2 - d1
            assert abs(c1_extrap) < 1e-6, f"Unexpected 1/r term {c1_extrap} for {label} Q=({Q0},{q})"
        print(f"  AL UV log coeff c1 for {label:22s}: |c1| < 1e-6 (consistent with 0)")
    print("  [PASS] All Check 2 identities verified.\n")


# =============================================================================
# PART 3: Exact O(1/N) RG Phase Diagram & Multi-Coupling Stability Across Models
# =============================================================================

def su_generators(Nv):
    Ts = []
    for i in range(Nv):
        for j in range(i + 1, Nv):
            T1 = np.zeros((Nv, Nv), dtype=complex)
            T1[i, j] = T1[j, i] = 1.0
            T2 = np.zeros((Nv, Nv), dtype=complex)
            T2[i, j] = -1j
            T2[j, i] = 1j
            Ts.extend([T1, T2])
    for m in range(1, Nv):
        D = np.zeros((Nv, Nv), dtype=complex)
        for j in range(m):
            D[j, j] = 1.0
        D[m, m] = -m
        D *= np.sqrt(2.0 / (m * (m + 1)))
        Ts.append(D)
    return Ts


def offdiag_generators(Nv):
    Ts = []
    for i in range(Nv):
        for j in range(i + 1, Nv):
            T1 = np.zeros((Nv, Nv), dtype=complex)
            T1[i, j] = T1[j, i] = 1.0
            T2 = np.zeros((Nv, Nv), dtype=complex)
            T2[i, j] = -1j
            T2[j, i] = 1j
            Ts.extend([T1, T2])
    return Ts


def cyclic_ring_generators(Nv):
    """k=2 nearest-neighbor complex CDW ring phi_l^dag phi_{l+1} (l mod Nv)."""
    Ts = []
    for i in range(Nv):
        j = (i + 1) % Nv
        T1 = np.zeros((Nv, Nv), dtype=complex)
        T1[i, j] = T1[j, i] = 1.0
        T2 = np.zeros((Nv, Nv), dtype=complex)
        T2[i, j] = -1j
        T2[j, i] = 1j
        Ts.extend([T1, T2])
    return Ts


def analyze_rg_model(name, Ts, Nv, Delta0_N, nu0_inv_N):
    M = len(Ts)
    t = np.real(np.trace(Ts[0] @ Ts[0]))
    S = np.zeros((M, M))
    V = np.zeros((M, M))
    for a in range(M):
        Ta2 = Ts[a] @ Ts[a]
        for b in range(M):
            S[a, b] = np.real(np.trace(Ta2 @ (Ts[b] @ Ts[b]))) / t
            V[a, b] = np.real(np.trace(Ts[a] @ Ts[b] @ Ts[a] @ Ts[b])) / t
    c2 = np.sum(S[0, :])
    cV = np.sum(V[0, :])
    # Verify uniform row sums (symmetry)
    assert np.allclose(np.sum(S, axis=1), c2)
    assert np.allclose(np.sum(V, axis=1), cV)

    def NdD(k):
        return (4.0 / (np.pi ** 2 * t)) * (c2 * F2(k) + cV * F0(k))

    def Nz1(k):
        return (4.0 * c2 / (np.pi ** 2 * t)) * Z_func(k)

    NdD_inf = (4.0 / (3.0 * np.pi ** 2 * t)) * (c2 + 3.0 * cV)
    R_inf = NdD_inf / Delta0_N

    # Find finite-kappa root on (1e-6, 1e6)
    ks = np.logspace(-6, 6, 4000)
    vals = [Delta0_N - NdD(k) for k in ks]
    kstar = None
    for i in range(len(ks) - 1):
        if vals[i] * vals[i + 1] <= 0:
            kstar = optimize.brentq(lambda k: Delta0_N - NdD(k), ks[i], ks[i + 1], xtol=1e-12)
            break

    info = {
        "name": name, "Nv": Nv, "M": M, "t": t, "c2": c2, "cV": cV,
        "Delta0_N": Delta0_N, "NdD_inf": NdD_inf, "R_inf": R_inf, "kstar": kstar
    }
    if kstar is not None:
        NM = (8.0 * kstar / (np.pi ** 2 * t)) * (S * dF2(kstar) + V * dF0(kstar))
        eigs = np.linalg.eigvalsh(NM)
        n_pos = int(np.sum(eigs > 1e-9))
        n_zer = int(np.sum(np.abs(eigs) <= 1e-9))
        n_neg = int(np.sum(eigs < -1e-9))
        nu_inv_N = nu0_inv_N + (16.0 * c2 / (np.pi ** 2 * t)) * F2(kstar)
        info.update({
            "Nz1": Nz1(kstar), "nu_inv_N": nu_inv_N,
            "n_pos": n_pos, "n_zer": n_zer, "n_neg": n_neg,
            "min_eig": float(eigs[0]), "max_eig": float(eigs[-1])
        })
        print(
            f"  {name:34s} | R_inf={R_inf:6.3f} | FP k*={kstar:9.4f} | "
            f"N(z*-1)={info['Nz1']:.5f} | N(nu^-1-1)={nu_inv_N:.5f} | "
            f"eigs(+/0/-)={n_pos}/{n_zer}/{n_neg}"
        )
    else:
        d_inf_phi = Delta0_N - NdD_inf
        info["d_inf_phi"] = d_inf_phi
        print(
            f"  {name:34s} | R_inf={R_inf:6.3f} | NO finite FP -> k->inf | "
            f"N(Delta_inf[Phi]-2)={d_inf_phi:.5f}"
        )
    return info


def verify_rg_phase_diagram():
    print("=" * 72)
    print("CHECK 3: Exact O(1/N) RG Phase Diagram Across FL -> CDW* Models")
    print("=" * 72)

    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    I2 = np.eye(2, dtype=complex)
    G = [np.kron(sx, I2), np.kron(sy, I2), np.kron(sz, sx), np.kron(sz, sy), np.kron(sz, sz)]

    # Family A: SU(Nv) CP^{Nv*N - 1} models
    r_szs3 = analyze_rg_model("SZS Nv=2 SU(2) M=3", [sx, sy, sz], 2, 16.0 / (2 * np.pi ** 2), 48.0 / (2 * np.pi ** 2))
    r_szs1 = analyze_rg_model("SZS Nv=2 uniaxial M=1", [sz], 2, 16.0 / (2 * np.pi ** 2), 48.0 / (2 * np.pi ** 2))
    r_ep2  = analyze_rg_model("Easy-Plane Nv=2 M=2", [sx, sy], 2, 28.0 / (3 * np.pi ** 2), 80.0 / (3 * np.pi ** 2))
    r_su3  = analyze_rg_model("SU(3) CP^{3N-1} M=8", su_generators(3), 3, 16.0 / (3 * np.pi ** 2), 48.0 / (3 * np.pi ** 2))
    r_su4  = analyze_rg_model("SU(4) CP^{4N-1} M=15", su_generators(4), 4, 16.0 / (4 * np.pi ** 2), 48.0 / (4 * np.pi ** 2))
    r_su5  = analyze_rg_model("SU(5) CP^{5N-1} M=24", su_generators(5), 5, 16.0 / (5 * np.pi ** 2), 48.0 / (5 * np.pi ** 2))
    r_su6  = analyze_rg_model("SU(6) CP^{6N-1} M=35", su_generators(6), 6, 16.0 / (6 * np.pi ** 2), 48.0 / (6 * np.pi ** 2))
    r_su12 = analyze_rg_model("SU(12) CP^{12N-1} M=143", su_generators(12), 12, 16.0 / (12 * np.pi ** 2), 48.0 / (12 * np.pi ** 2))

    # Family B: Decoupled O(2N)^{Nv} + gauge field (Musser-Senthil-Chowdhury family)
    r_msc3  = analyze_rg_model("MSC Decoupled Nv=3 k=2 (M=6)", offdiag_generators(3), 3, 4*(16-3)/(3*3*np.pi**2), 16*(8+3)/(3*3*np.pi**2))
    r_dec4  = analyze_rg_model("Decoupled Nv=4 k=3 (M=12)", offdiag_generators(4), 4, 4*(16-4)/(3*4*np.pi**2), 16*(8+4)/(3*4*np.pi**2))
    r_dec5  = analyze_rg_model("Decoupled Nv=5 k=4 (M=20)", offdiag_generators(5), 5, 4*(16-5)/(3*5*np.pi**2), 16*(8+5)/(3*5*np.pi**2))
    r_dec6  = analyze_rg_model("Decoupled Nv=6 k=5 (M=30)", offdiag_generators(6), 6, 4*(16-6)/(3*6*np.pi**2), 16*(8+6)/(3*6*np.pi**2))
    r_dec6r = analyze_rg_model("Decoupled Nv=6 ring k=2 (M=12)", cyclic_ring_generators(6), 6, 4*(16-6)/(3*6*np.pi**2), 16*(8+6)/(3*6*np.pi**2))
    r_dec8  = analyze_rg_model("Decoupled Nv=8 k=7 (M=56)", offdiag_generators(8), 8, 4*(16-8)/(3*8*np.pi**2), 16*(8+8)/(3*8*np.pi**2))
    r_dec12 = analyze_rg_model("Decoupled Nv=12 k=11 (M=132)", offdiag_generators(12), 12, 4*(16-12)/(3*12*np.pi**2), 16*(8+12)/(3*12*np.pi**2))
    r_dec12r = analyze_rg_model("Decoupled Nv=12 ring k=2 (M=24)", cyclic_ring_generators(12), 12, 4*(16-12)/(3*12*np.pi**2), 16*(8+12)/(3*12*np.pi**2))

    # Family C: Anticommuting Clifford Gamma multiplets in Nv=4
    r_c4 = analyze_rg_model("Clifford Nv=4 M=4", G[:4], 4, 16.0 / (4 * np.pi ** 2), 48.0 / (4 * np.pi ** 2))
    r_c5 = analyze_rg_model("Clifford Nv=4 M=5 (SO(5))", G[:5], 4, 16.0 / (4 * np.pi ** 2), 48.0 / (4 * np.pi ** 2))

    # Assert exact analytical theorems!
    assert r_szs3["kstar"] is None and abs(r_szs3["R_inf"] - 0.0) < 1e-12
    assert r_szs1["kstar"] is None and abs(r_szs1["R_inf"] - 1.0 / 3.0) < 1e-12
    assert r_ep2["kstar"] is None and abs(r_ep2["R_inf"] - 1.0 / 7.0) < 1e-12
    # Both SZS M=3 and Easy-Plane M=2 flow to the EXACT SAME U(2) Stiefel CFT at kappa->inf!
    assert abs(r_szs3["d_inf_phi"] - r_ep2["d_inf_phi"]) < 1e-12
    assert abs(r_szs3["d_inf_phi"] - 8.0 / np.pi ** 2) < 1e-12
    # Uniaxial M=1 flows to easy-plane CP^{2N-1} with Delta[lambda^-] = 2 + 16/(3 pi^2 N)!
    assert abs(r_szs1["d_inf_phi"] - 16.0 / (3.0 * np.pi ** 2)) < 1e-12
    # MSC Nv=3 has no finite-kappa FP (R_inf = 6/13 < 1)
    assert r_msc3["kstar"] is None and abs(r_msc3["R_inf"] - 6.0 / 13.0) < 1e-12
    # Decoupled Nv=4 has R_inf = 1 exactly (marginal at kappa=inf)
    assert r_dec4["kstar"] is None and abs(r_dec4["R_inf"] - 1.0) < 1e-12
    # Exact SU(Nv) R_inf = (Nv^2 - 4)/12
    for res in [r_su3, r_su4, r_su5, r_su6, r_su12]:
        Nv = res["Nv"]
        assert abs(res["R_inf"] - (Nv ** 2 - 4.0) / 12.0) < 1e-12
    # Exact Decoupled R_inf = k*Nv/(16 - Nv) and universal k-independent nu^{-1} = 1 + 128/(pi^2 Nv N)!!
    for res, k_val in [(r_dec5, 4), (r_dec6, 5), (r_dec6r, 2), (r_dec8, 7), (r_dec12, 11), (r_dec12r, 2)]:
        Nv = res["Nv"]
        assert abs(res["R_inf"] - (k_val * Nv) / (16.0 - Nv)) < 1e-12
        assert res["kstar"] is not None
        assert res["n_neg"] == 0, f"Expected zero unstable directions in {res['name']}"
        assert abs(res["nu_inv_N"] - 128.0 / (np.pi ** 2 * Nv)) < 1e-10
    # Clifford M=4, 5 have negative R_inf (self-reinforcing runaway)
    assert r_c4["kstar"] is None and r_c4["R_inf"] < 0
    assert r_c5["kstar"] is None and r_c5["R_inf"] < 0
    # SU(Nv) has negative eigenvalues (unstable to diagonal/off-diagonal splitting)
    assert r_su5["n_neg"] > 0 and r_su6["n_neg"] > 0
    print("  [PASS] All Check 3 RG criteria, fixed points, & stability theorems verified.\n")


# =============================================================================
# PART 4: Exact 1-Loop Vortex Polarization Pi_v^{TT}(Omega, k) for General z
# =============================================================================

def sigma1_v_exact(z):
    """Exact 1-loop universal vortex conductivity per complex boson flavor."""
    def ig(L):
        x = L / z
        if L < 1e-4:
            return (np.cosh(L) / np.sinh(L) ** 2) * (x ** 2 / 3.0 - x ** 4 / 45.0 + 2.0 * x ** 6 / 945.0)
        if L > 25.0:
            return 2.0 * np.exp(-L) * (x - 1.0)
        return (np.cosh(L) / np.sinh(L) ** 2) * (x / np.tanh(x) - 1.0)
    val = integrate.quad(ig, 0.0, 25.0, epsabs=1e-14, epsrel=1e-13, limit=200)[0]
    tail = integrate.quad(ig, 25.0, np.inf, epsabs=1e-14, epsrel=1e-13, limit=100)[0]
    return (val + tail) / (2.0 * np.pi ** 2)


def chi1_v_exact(z):
    """Exact 1-loop diamagnetic coefficient chi_1^v(z) for 0 < z < 2."""
    return special.gamma(1.0 + z / 2.0) ** 2 / (2.0 * np.pi * np.sin(0.5 * np.pi * z) * special.gamma(2.0 + z))


def compute_Pi_v_1loop(Omega, k, z):
    """Exact 1-loop -Pi_v^{TT}(Omega, k) for N_f=1, 0<z<2 (valid also at k=0 for any z>0)."""
    xs, ws = np.polynomial.legendre.leggauss(32)
    xs = 0.5 * (xs + 1.0)
    ws = 0.5 * ws
    # Use scale S = max(Omega, k**z) so dimensionless u = nu / S is O(1)
    S = max(Omega, k ** z, 1.0)
    # After nu = S * u: A = S^{2/z} |u|^{2/z}, B = S^{2/z} |u + Omega/S|^{2/z}, k^2/S^{2/z} = (k/S^{1/z})^2
    w_hat = Omega / S
    k_hat2 = (k ** 2) / (S ** (2.0 / z))

    def inner(u):
        A = abs(u) ** (2.0 / z)
        B = abs(u + w_hat) ** (2.0 / z)
        if A < 1e-300 or B < 1e-300:
            return 0.0
        # Cancellation-free log(D / sqrt(A B)) for large u where w_hat/u << 1 and k_hat2/A << 1
        if u > 5.0 and w_hat / u < 0.05:
            eps_u = w_hat / u
            r = np.expm1((2.0 / z) * np.log1p(eps_u))
            delta = xs * r + xs * (1.0 - xs) * (k_hat2 / A)
            # Note: integral of (x - 1/2)*r vanishes identically by symmetry of Gauss-Legendre nodes!
            # Use exact series for log(1 + delta) - 0.5*log(1 + r) when |delta|,|r| < 1e-4 to avoid O(r) cancellation!
            if abs(r) < 1e-4 and (k_hat2 / A) < 1e-4:
                # log(1 + d) - 0.5*log(1 + r) = (d - 0.5*r) - 0.5*(d^2 - 0.5*r^2) + (1/3)*(d^3 - 0.5*r^3)
                # Drop (x - 0.5)*r whose integral is 0:
                d_k = xs * (1.0 - xs) * (k_hat2 / A)
                # Leading terms: d_k - 0.5*(d^2 - 0.5*r^2) + (1/3)*(d^3 - 0.5*r^3)
                val = d_k - 0.5 * (delta ** 2 - 0.5 * r ** 2) + (1.0 / 3.0) * (delta ** 3 - 0.5 * r ** 3)
                return np.sum(ws * val) / (2.0 * np.pi)
            return np.sum(ws * (np.log1p(delta) - 0.5 * np.log1p(r))) / (2.0 * np.pi)
        D = (1.0 - xs) * A + xs * B + xs * (1.0 - xs) * k_hat2
        return np.sum(ws * np.log(D / np.sqrt(A * B))) / (2.0 * np.pi)

    v1 = integrate.quad(inner, -0.5 * w_hat, 0.0, epsabs=1e-11, epsrel=1e-9, limit=200)[0] if w_hat > 0 else 0.0
    v2 = integrate.quad(inner, 0.0, 10.0, epsabs=1e-11, epsrel=1e-9, limit=200)[0]
    # Map u = 10 * exp(v) on [10, inf) -> v in [0, inf), du = u dv (exponentially decaying integrand for all z < 2!)
    v3 = integrate.quad(
        lambda v: inner(10.0 * np.exp(v)) * 10.0 * np.exp(v),
        0.0, 40.0, epsabs=1e-11, epsrel=1e-9, limit=200
    )[0]
    # Add exact asymptotic tail for u > 10*e^{40}: inner(u) ~ (k_hat2 / (12 pi)) u^{-2/z} (for k>0)
    if k_hat2 > 0:
        u_cut = 10.0 * np.exp(40.0)
        v3 += (k_hat2 / (12.0 * np.pi)) * (u_cut ** (1.0 - 2.0 / z)) / (2.0 / z - 1.0)
    return S * 2.0 * (v1 + v2 + v3) / (2.0 * np.pi)


def compute_Phi_v_1loop(y, z):
    """Exact 1-loop scaling function Phi_v(y) = -Pi_v^{TT}(y, k=1) for N_f=1, 0<z<2."""
    return compute_Pi_v_1loop(y, 1.0, z)


def verify_vortex_polarization():
    print("=" * 72)
    print("CHECK 4: Exact 1-Loop z-Scaling Vortex Polarization & Closed Forms")
    print("=" * 72)

    s1 = sigma1_v_exact(1.0)
    s2 = sigma1_v_exact(2.0)
    # Exact derivative at z = 1
    def ig_ds(L):
        if L < 1e-4:
            return -(np.cosh(L) / np.sinh(L) ** 2) * (2 * L ** 2 / 3.0 - 4 * L ** 4 / 45.0)
        if L > 25.0:
            return -2.0 * np.exp(-L) * L
        return -(np.cosh(L) / np.sinh(L) ** 2) * L * (1.0 / np.tanh(L) - L / np.sinh(L) ** 2)
    ds1 = (
        integrate.quad(ig_ds, 0.0, 25.0, epsabs=1e-14, epsrel=1e-13, limit=200)[0]
        + integrate.quad(ig_ds, 25.0, np.inf, epsabs=1e-14, epsrel=1e-13, limit=100)[0]
    ) / (2.0 * np.pi ** 2)

    assert abs(s1 - 1.0 / 16.0) < 1e-12
    assert abs(s2 - (1.0 / 32.0 - 1.0 / (8.0 * np.pi ** 2))) < 1e-12
    assert abs(ds1 - (-5.0 / 48.0)) < 1e-12
    assert abs(chi1_v_exact(1.0) - 1.0 / 16.0) < 1e-14
    print(f"  sigma_1^v(1) = {s1:.12f} == 1/16               (err={abs(s1-1/16):.2e})")
    print(f"  sigma_1^v(2) = {s2:.12f} == 1/32 - 1/(8 pi^2)  (err={abs(s2-(1/32-1/(8*np.pi**2))):.2e})")
    print(f"  d sigma_1^v/dz|_{{z=1}} = {ds1:.12f} == -5/48     (err={abs(ds1+5/48):.2e})")

    # Verify full 2D Feynman-parameter integral matches chi1_v_exact(z) at (0,1) and sigma1_v_exact(z) at (1,0)
    for z in [1.0, 1.25, 1.5, 1.75]:
        p0 = compute_Pi_v_1loop(0.0, 1.0, z)
        c1 = chi1_v_exact(z)
        po = compute_Pi_v_1loop(1.0, 0.0, z)
        sz = sigma1_v_exact(z)
        assert abs(p0 - c1) / c1 < 1e-4
        assert abs(po - sz) / sz < 1e-4
        print(f"  z={z:.2f}: chi_1^v={c1:.8f} (1-loop num={p0:.8f}), sigma_1^v={sz:.8f} (1-loop num={po:.8f})")
    print("  [PASS] All Check 4 vortex polarization identities verified.\n")


# =============================================================================
# PART 5: Ioffe-Larkin Static Structure Factor, min(z, 2) Law, & Hall Response
# =============================================================================

def verify_ioffe_larkin_and_bipartite():
    print("=" * 72)
    print("CHECK 5: Ioffe-Larkin Static Structure Factor min(z, 2) Law & Bipartite F_A(L)")
    print("=" * 72)

    k_F = np.sqrt(2.0 * np.pi)
    v_F = 0.25
    D_F = k_F / (2.0 * np.pi * v_F)

    def Pi_f_00(om, k):
        x = v_F * k
        sq = np.sqrt(om ** 2 + x ** 2)
        return D_F * (x ** 2) / (sq * (sq + om))

    def Pi_f_TT(om, k):
        x = v_F * k
        sq = np.sqrt(om ** 2 + x ** 2)
        return -D_F * (v_F ** 2 * om) / (sq + om)

    # 5A. Exact 1-loop Pi_v^{TT} plugged into TR-invariant Ioffe-Larkin for z = 1.0, 1.25, 1.5, 1.75
    print("  [5A] TR-invariant Ioffe-Larkin with exact 1-loop z-boson polarization:")
    for z in [1.0, 1.25, 1.5, 1.75]:
        sz = sigma1_v_exact(z)
        cz = chi1_v_exact(z)
        sigma_b = 1.0 / ((2.0 * np.pi) ** 2 * sz)
        ys = np.concatenate([[0.0], np.logspace(-4, 3.5, 55)])
        Phis = np.array([cz if y == 0.0 else compute_Phi_v_1loop(y, z) for y in ys])

        def Pi_b_00(om, k):
            y = om / (k ** z)
            piv = np.interp(y, ys, Phis) * (k ** z) if y <= ys[-1] else sz * om
            return k ** 2 / ((2.0 * np.pi) ** 2 * piv)

        ks = [1e-4, 1e-5]
        Ss = []
        for k in ks:
            pts = sorted(set([np.log(k ** z), np.log(v_F * k), np.log(0.5)]))
            val = integrate.quad(
                lambda u: np.exp(u) * (Pi_f_00(np.exp(u), k) * Pi_b_00(np.exp(u), k))
                / (Pi_f_00(np.exp(u), k) + Pi_b_00(np.exp(u), k)) / np.pi,
                np.log(1e-16), np.log(1e4), points=pts, epsabs=1e-12, epsrel=1e-10, limit=300
            )[0]
            Ss.append(val)
        slope = (Ss[1] / ks[1] ** 2 - Ss[0] / ks[0] ** 2) / np.log(ks[0] / ks[1])
        pred = min(z, 2.0) * sigma_b / np.pi
        ratio = slope / pred
        assert abs(ratio - 1.0) < 3e-3, f"Mismatch at z={z}: ratio={ratio}"
        print(f"       z={z:.2f}: slope={slope:.6f}, pred min(z,2)*sigma_b/pi={pred:.6f}, ratio={ratio:.6f}")

    # 5B. Full 2x2 Ioffe-Larkin WITH Hall conductivity (sigma_xy^b != 0) across z in [1.0, 3.0]
    print("  [5B] Full 2x2 Ioffe-Larkin with nonzero Hall response (sigma_xy^b != 0):")
    sxx = 1.0 / (8.0 * np.pi)
    sxy = -1.0 / (8.0 * np.pi)
    dr_xx = sxx / (sxx ** 2 + sxy ** 2)
    dr_xy = -sxy / (sxx ** 2 + sxy ** 2)
    for z in [1.0, 1.4, 1.8, 2.0, 2.5, 3.0]:
        ks = [1e-7, 1e-8] if z == 2.5 else [1e-5, 1e-6]
        Ss = []
        for k in ks:
            def ig(u):
                om = np.exp(u)
                pf00, pfTT = Pi_f_00(om, k), Pi_f_TT(om, k)
                sq = np.sqrt(om ** 2 + k ** (2.0 * z))
                pb00, pbTT, pb0T = sxx * k ** 2 / sq, -sxx * sq, sxy * k
                det_Pb = pb00 * pbTT - pb0T ** 2
                det_Pf = pf00 * pfTT
                det_sum = (pf00 + pb00) * (pfTT + pbTT) - pb0T ** 2
                return om * (pf00 * det_Pb + pb00 * det_Pf) / det_sum / np.pi

            pts = sorted(set([np.log(k ** z), np.log(v_F * k), np.log(sxx / D_F * k ** 2), np.log(0.5)]))
            val = integrate.quad(ig, np.log(1e-26), np.log(1e4), points=pts, epsabs=1e-14, epsrel=1e-11, limit=400)[0]
            Ss.append(val)
        slope = (Ss[1] / ks[1] ** 2 - Ss[0] / ks[0] ** 2) / np.log(ks[0] / ks[1])
        C_rho_num = (2.0 / np.pi) * slope
        C_rho_pred = min(z, 2.0) * (2.0 / np.pi ** 2) * dr_xx / (dr_xx ** 2 + dr_xy ** 2)
        ratio = C_rho_num / C_rho_pred
        assert abs(ratio - 1.0) < 1e-3, f"Hall mismatch at z={z}: ratio={ratio}"
        print(f"       z={z:.1f}: C_rho_num={C_rho_num:.8f}, pred={C_rho_pred:.8f}, ratio={ratio:.8f}")

    # 5C. Finite-xi localization tensor G(xi) = z * (sigma_b / pi) * ln(xi) for z = 2.5 > 2
    z_hi = 2.5
    s_b = 0.2
    xis = [100.0, 1000.0]
    Gs = []
    for xi in xis:
        def ig_xi(u):
            om = np.exp(u)
            pb_k2 = s_b / np.sqrt(om ** 2 + xi ** (-2.0 * z_hi))
            pf_k2 = (k_F * v_F / (4.0 * np.pi)) / (om ** 2)
            return om * (pb_k2 * pf_k2) / (pb_k2 + pf_k2) / np.pi
        val = integrate.quad(ig_xi, np.log(1e-12), np.log(1e4), epsabs=1e-12, epsrel=1e-10, limit=300)[0]
        Gs.append(val)
    slope_xi = (Gs[1] - Gs[0]) / np.log(xis[1] / xis[0])
    pred_xi = z_hi * s_b / np.pi
    assert abs(slope_xi / pred_xi - 1.0) < 1e-4
    print(f"  [5C] Finite-xi SWM G(xi) at z=2.5: dG/d(ln xi)={slope_xi:.6f}, pred z*s_b/pi={pred_xi:.6f} (ratio={slope_xi/pred_xi:.6f})")

    # 5D. Real-space square bipartite charge variance F_square(L) = #L - 2 C_rho ln(L) + const
    a_uv = 0.1
    Ls = np.array([20.0, 40.0, 80.0, 160.0])
    Fs = []
    for L in Ls:
        def inner_v(u):
            b2 = u ** 2 + a_uv ** 2
            b = np.sqrt(b2)
            t = L / b
            I1 = (np.arctan(t) + t / (1.0 + t ** 2)) / (2.0 * b ** 3)
            J1 = 0.5 * (1.0 / b2 - 1.0 / (L ** 2 + b2))
            I2 = (3.0 * np.arctan(t) + 3.0 * t / (1.0 + t ** 2) + 2.0 * t / (1.0 + t ** 2) ** 2) / (8.0 * b ** 5)
            J2 = 0.25 * (1.0 / b2 ** 2 - 1.0 / (L ** 2 + b2) ** 2)
            return 4.0 * (L - u) * (-(L * I1 - J1) + 2.0 * a_uv ** 2 * (L * I2 - J2))
        Fs.append(integrate.quad(inner_v, 0.0, L, epsabs=1e-11, epsrel=1e-11, limit=300)[0])
    X = np.column_stack([Ls, np.log(Ls), np.ones(len(Ls))])
    coef = np.linalg.lstsq(X, np.array(Fs), rcond=None)[0]
    assert abs(coef[1] - (-2.0)) < 1e-4
    print(f"  [5D] Real-space square F_square(L)/C_rho: {coef[0]:.4f}*L + ({coef[1]:.6f})*ln(L) + {coef[2]:.4f} (exact log coeff = -2)")

    # 5E. Finite-Q critical CDW edge-aligned subleading log term at Delta[O] = 1
    a_cdw = 0.2
    Ls_cdw = np.array([50.0, 100.0, 200.0, 500.0])
    # Exact analytical evaluation of (2/Q^2) * int (dpy/2pi) (pi/a) e^{-a|py|} * 4 sin^2(py L/2)/py^2
    # = (2/Q^2) * [ (2L/a) arctan(L/a) - ln(1 + L^2/a^2) ] = (2/Q^2) * [ (pi/a) L - 2 ln(L/a) - 2 + O(a^2/L^2) ]
    for L in Ls_cdw:
        val_ex = (2.0 * L / a_cdw) * np.arctan(L / a_cdw) - np.log(1.0 + (L / a_cdw) ** 2)
        asym = (np.pi / a_cdw) * L - 2.0 * np.log(L / a_cdw) - 2.0
        assert abs(val_ex - asym) < 1e-3
    # Verify 1D projection identity S_1D(py) = int (dpx/2pi) 2pi K_0(a sqrt(px^2+py^2)) = (pi/a) exp(-a|py|)
    s1d_num = integrate.quad(lambda px: 2.0 * special.k0(a_cdw * np.sqrt(px ** 2 + 0.5 ** 2)), 0, np.inf, epsabs=1e-11)[0]
    s1d_ex = (np.pi / a_cdw) * np.exp(-a_cdw * 0.5)
    assert abs(s1d_num - s1d_ex) < 1e-10
    print(f"  [5E] Finite-Q aligned-edge CDW log term (Delta=1): coeff = -4 A_CDW / Q^2 (square), verified to < 1e-3")
    print("  [PASS] All Check 5 Ioffe-Larkin & bipartite fluctuation predictions verified.\n")


if __name__ == "__main__":
    verify_loop_integrals()
    verify_al_vanishing()
    verify_rg_phase_diagram()
    verify_vortex_polarization()
    verify_ioffe_larkin_and_bipartite()
    print("ALL VERIFICATION CHECKS PASSED (EXIT 0).")
    sys.exit(0)
