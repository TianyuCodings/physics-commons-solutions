#!/usr/bin/env python3
"""
Verification and computation script for Physics Commons problem PC-6841 (PC-006841):
"Elastic energies and interactions of misoriented oblate transformation zones in a bicrystal"

Self-contained Python 3 implementation using only standard library, numpy, and scipy.
Implements:
  1. 3D anisotropic tri-material elasticity solver (two bonded semi-infinite misoriented
     anisotropic grains separated by a finite-thickness planar grain-boundary layer,
     isotropic or anisotropic) via 2D horizontal Fourier transform + dimensionless
     6x6 Stroh-Schur/Sylvester block diagonalization + unconditionally stable interface
     reflection/scattering matrices + exact confluent divided-difference 3x3 upper-triangular
     matrix functions (avoiding scipy.linalg.expm Jordan-block inaccuracies).
  2. Exact Mura (1987) unit-sphere full-space anisotropic self-energy and exact
     Radon-Parseval disjoint ellipsoid interaction energy.
  3. Alias-free Jacobi-Anger azimuthal-FFT + composite Gauss-Legendre radial quadrature
     for arbitrary separation r_par, plus the closed-form Generalized Bimaterial Far-Field
     Impedance Theorem for arbitrary anisotropic grains, layer, and shear+dilatational
     eigenstrains.
  4. Multi-orientation transition-state theory (TST) sliding-velocity and 2x2 mobility
     tensor evaluation compared quantitatively against three published benchmarks:
       - Cu Sigma7 [111](12-3) MD (Chen, Han, Pan, Srolovitz, PNAS 2020),
       - Ni Sigma15 (211) twist MD (Song, Yang, Deng, arXiv:2212.11462),
       - Ni [344]/[324] HAGB micropillars (Bandla, Lee, Kirchlechner, arXiv:2604.16026).

Exits with status 0 iff all mathematical, physical, and numerical assertions pass.
"""

import itertools
import math
import os
import time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from scipy.linalg import schur, solve_sylvester
from scipy.special import j1, jv, roots_legendre

# CODATA 2018 physical constants
kB = 1.380649e-23        # J / K
h_P = 6.62607015e-34     # J s
eV = 1.602176634e-19     # J


# =============================================================================
# 1. Elastic Stiffness Tensors, Rotations & Eigenstrains
# =============================================================================
def isotropic_C(G, nu):
    lam = 2.0 * G * nu / (1.0 - 2.0 * nu)
    C = np.zeros((3, 3, 3, 3), dtype=float)
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for l in range(3):
                    C[i, j, k, l] = (
                        lam * (i == j) * (k == l)
                        + G * ((i == k) * (j == l) + (i == l) * (j == k))
                    )
    return C


def cubic_C(C11, C12, C44):
    C = np.zeros((3, 3, 3, 3), dtype=float)
    for i in range(3):
        C[i, i, i, i] = C11
    for i in range(3):
        for j in range(3):
            if i != j:
                C[i, i, j, j] = C12
                C[i, j, i, j] = C44
                C[i, j, j, i] = C44
    return C


def rotate_C(C, Q):
    """Rotate 4th-rank tensor: C'_ijkl = Q_ip Q_jq Q_kr Q_ls C_pqrs."""
    return np.einsum('ip,jq,kr,ls,pqrs->ijkl', Q, Q, Q, Q, C, optimize=True)


def make_eigenstrain(gamma0, eps0, theta_s):
    """Uniform shear (engineering gamma0 at angle theta_s in x1-x2 plane) + dilatation eps0."""
    eps = np.zeros((3, 3), dtype=float)
    eps[0, 0] = eps[1, 1] = eps[2, 2] = eps0 / 3.0
    g13 = 0.5 * gamma0 * np.cos(theta_s)
    g23 = 0.5 * gamma0 * np.sin(theta_s)
    eps[0, 2] = eps[2, 0] = g13
    eps[1, 2] = eps[2, 1] = g23
    return eps


def make_orthonormal_Q(v1, v2, v3):
    e1 = np.asarray(v1, dtype=float); e1 /= np.linalg.norm(e1)
    e2 = np.asarray(v2, dtype=float); e2 /= np.linalg.norm(e2)
    e3 = np.asarray(v3, dtype=float); e3 /= np.linalg.norm(e3)
    assert abs(np.dot(e1, e2)) < 1e-12 and abs(np.dot(e2, e3)) < 1e-12 and abs(np.dot(e3, e1)) < 1e-12
    Q = np.vstack([e1, e2, e3])
    if np.linalg.det(Q) < 0:
        Q[0] = -Q[0]
    assert abs(np.linalg.det(Q) - 1.0) < 1e-12
    return Q


def _cubic_sym_ops():
    ops = []
    for perm in itertools.permutations(range(3)):
        for signs in itertools.product([-1, 1], repeat=3):
            M = np.zeros((3, 3))
            for i in range(3):
                M[i, perm[i]] = signs[i]
            if np.linalg.det(M) > 0.5:
                ops.append(M)
    return ops


CUBIC_OPS = _cubic_sym_ops()


def min_cubic_disorientation(R_mis):
    best = 180.0
    for g in CUBIC_OPS:
        tr = np.trace(g @ R_mis)
        ang = np.degrees(np.arccos(np.clip(0.5 * (tr - 1.0), -1.0, 1.0)))
        if ang < best:
            best = ang
    return best


def hill_shear_modulus(C11, C12, C44):
    Gv = (C11 - C12 + 3.0 * C44) / 5.0
    Gr = 5.0 * (C11 - C12) * C44 / (4.0 * C44 + 3.0 * (C11 - C12))
    return 0.5 * (Gv + Gr)


# =============================================================================
# 2. Exact Vectorized 3x3 Upper-Triangular Matrix Functions (Degeneracy-Free)
# =============================================================================
_TRI_A, _TRI_B = 0.059715871789770, 0.470142064105115
_TRI_C, _TRI_D = 0.797426985353087, 0.101286507323456
_TRI_PTS = [
    (1.0 / 3.0, 1.0 / 3.0),
    (_TRI_A, _TRI_B), (_TRI_B, _TRI_A), (_TRI_B, _TRI_B),
    (_TRI_C, _TRI_D), (_TRI_D, _TRI_C), (_TRI_D, _TRI_D),
]
_TRI_W = [
    0.1125,
    0.066197076394253, 0.066197076394253, 0.066197076394253,
    0.062969590272414, 0.062969590272414, 0.062969590272414,
]

_PHI_C = np.array([
    3.0 * ((-1.0) ** n) / ((2 * n + 3) * float(math.factorial(2 * n + 1)))
    for n in range(16)
], dtype=float)
_PHI_C1 = np.array([_PHI_C[n] * n for n in range(1, 16)], dtype=float)
_PHI_C2 = np.array([_PHI_C[n] * n * (n - 1) for n in range(2, 16)], dtype=float)
_X4_GL, _W4_GL = roots_legendre(4)
_T4_GL = 0.5 * (_X4_GL + 1.0)
_WT4_GL = 0.5 * _W4_GL


def eval_exp_upper3_vec(S, alpha_vec):
    """Exact vectorized exp(alpha * S) for 3x3 upper-triangular S and 1D complex alpha_vec."""
    alpha = np.asarray(alpha_vec, dtype=complex)
    nk = alpha.shape[0]
    s1, s2, s3 = S[0, 0], S[1, 1], S[2, 2]
    t12, t13, t23 = S[0, 1], S[0, 2], S[1, 2]

    e1 = np.exp(alpha * s1)
    e2 = np.exp(alpha * s2)
    e3 = np.exp(alpha * s3)

    def dd1_exp(sa, sb, ea, eb):
        out = np.empty(nk, dtype=complex)
        z = alpha * (sb - sa)
        far = np.abs(z) > 1e-3
        if np.any(far):
            out[far] = (eb[far] - ea[far]) / (sb - sa)
        if np.any(~far):
            zc = 0.5 * z[~far]
            zc2 = zc * zc
            sinhc = 1.0 + zc2 * (1.0 / 6.0 + zc2 * (1.0 / 120.0 + zc2 / 5040.0))
            out[~far] = alpha[~far] * np.exp(alpha[~far] * 0.5 * (sa + sb)) * sinhc
        return out

    d12 = dd1_exp(s1, s2, e1, e2)
    d23 = dd1_exp(s2, s3, e2, e3)
    d13 = dd1_exp(s1, s3, e1, e3)

    d123 = np.empty(nk, dtype=complex)
    z13 = alpha * (s3 - s1)
    far = np.abs(z13) > 1e-2
    if np.any(far):
        d123[far] = (d23[far] - d12[far]) / (s3 - s1)
    if np.any(~far):
        a_cl = alpha[~far]
        val = np.zeros_like(a_cl)
        for (u, v), w in zip(_TRI_PTS, _TRI_W):
            s_pt = (1.0 - u - v) * s1 + u * s2 + v * s3
            val += w * (a_cl * a_cl) * np.exp(a_cl * s_pt)
        d123[~far] = val

    G = np.zeros((nk, 3, 3), dtype=complex)
    G[:, 0, 0] = e1
    G[:, 1, 1] = e2
    G[:, 2, 2] = e3
    G[:, 0, 1] = t12 * d12
    G[:, 1, 2] = t23 * d23
    G[:, 0, 2] = t13 * d13 + (t12 * t23) * d123
    return G


def _g_scalar_vec(s, sign, k_vec, dz, R, a3):
    """Overflow-free g(s), g'(s), g''(s) for g(s) = exp(i*sign*k*dz*s)*Phi(k^2*(R^2+a3^2*s^2))."""
    k = np.asarray(k_vec, dtype=float)
    w = (k * R) ** 2 + (k * a3 * s) ** 2
    wp = 2.0 * (k * a3) ** 2 * s
    wpp = 2.0 * (k * a3) ** 2
    alpha = 1j * sign * k * dz

    g0 = np.empty(k.shape, dtype=complex)
    g1 = np.empty(k.shape, dtype=complex)
    g2 = np.empty(k.shape, dtype=complex)

    small = np.abs(w) < 0.25
    if np.any(small):
        ws, wps, wpps, als = w[small], wp[small], wpp[small], alpha[small]
        P0 = np.zeros_like(ws)
        for c in reversed(_PHI_C):
            P0 = P0 * ws + c
        P1 = np.zeros_like(ws)
        for c in reversed(_PHI_C1):
            P1 = P1 * ws + c
        P2 = np.zeros_like(ws)
        for c in reversed(_PHI_C2):
            P2 = P2 * ws + c
        E = np.exp(als * s)
        Ps = P1 * wps
        Pss = P2 * (wps * wps) + P1 * wpps
        g0[small] = E * P0
        g1[small] = E * (als * P0 + Ps)
        g2[small] = E * ((als * als) * P0 + 2.0 * als * Ps + Pss)

    if np.any(~small):
        wl, kl, all_ = w[~small], k[~small], alpha[~small]
        kap = np.sqrt(wl)
        kp = (kl * a3) ** 2 * s / kap
        kpp = (kl * a3) ** 2 * (kl * R) ** 2 / (kap ** 3)
        invk = 1.0 / kap
        invk2 = invk * invk
        invk3 = invk2 * invk
        invk4 = invk2 * invk2
        invk5 = invk4 * invk

        def term(sig):
            A0 = invk3 - 1j * sig * invk2
            Ak = -3.0 * invk4 + 2j * sig * invk3
            Akk = 12.0 * invk5 - 6j * sig * invk4
            As = Ak * kp
            Ass = Akk * (kp * kp) + Ak * kpp
            ps = all_ + 1j * sig * kp
            pss = 1j * sig * kpp
            E = np.exp(all_ * s + 1j * sig * kap)
            t0 = E * A0
            t1 = E * (As + ps * A0)
            t2 = E * (Ass + 2.0 * ps * As + (pss + ps * ps) * A0)
            return t0, t1, t2

        p0, p1, p2 = term(+1.0)
        m0, m1, m2 = term(-1.0)
        fac = 1.5 / 1j
        g0[~small] = fac * (p0 - m0)
        g1[~small] = fac * (p1 - m1)
        g2[~small] = fac * (p2 - m2)

    return g0, g1, g2


def eval_F_upper3_vec(S, sign, k_vec, dz, R, a3):
    """Exact vectorized F(S) = exp(i*sign*k*dz*S) * Phi(k^2*(R^2 I + a3^2 S^2)) for 3x3 upper S."""
    k = np.asarray(k_vec, dtype=float)
    nk = k.shape[0]
    s1, s2, s3 = S[0, 0], S[1, 1], S[2, 2]
    t12, t13, t23 = S[0, 1], S[0, 2], S[1, 2]

    g1, g1p, _ = _g_scalar_vec(s1, sign, k, dz, R, a3)
    g2, g2p, _ = _g_scalar_vec(s2, sign, k, dz, R, a3)
    g3, _, _ = _g_scalar_vec(s3, sign, k, dz, R, a3)

    def dd1(sa, sb, ga, gb, gap):
        d = sb - sa
        if abs(d) < 1e-13:
            return gap.copy()
        if abs(d) > 1e-3:
            return (gb - ga) / d
        val = np.zeros(nk, dtype=complex)
        for ti, wi in zip(_T4_GL, _WT4_GL):
            _, gp, _ = _g_scalar_vec(sa + ti * d, sign, k, dz, R, a3)
            val += wi * gp
        return val

    d12 = dd1(s1, s2, g1, g2, g1p)
    d23 = dd1(s2, s3, g2, g3, g2p)
    d13 = dd1(s1, s3, g1, g3, g1p)

    if abs(s3 - s1) > 1e-2:
        d123 = (d23 - d12) / (s3 - s1)
    else:
        d123 = np.zeros(nk, dtype=complex)
        for (u, v), w in zip(_TRI_PTS, _TRI_W):
            s_pt = (1.0 - u - v) * s1 + u * s2 + v * s3
            _, _, gpp = _g_scalar_vec(s_pt, sign, k, dz, R, a3)
            d123 += w * gpp

    G = np.zeros((nk, 3, 3), dtype=complex)
    G[:, 0, 0] = g1
    G[:, 1, 1] = g2
    G[:, 2, 2] = g3
    G[:, 0, 1] = t12 * d12
    G[:, 1, 2] = t23 * d23
    G[:, 0, 2] = t13 * d13 + (t12 * t23) * d123
    return G


# =============================================================================
# 3. Dimensionless 3D Stroh Formalism, Half-Space Impedances & Layer Scattering
# =============================================================================
def stroh_blocks(C_dimless, phi):
    n = np.array([np.cos(phi), np.sin(phi)])
    Q = np.einsum('iakb,a,b->ik', C_dimless[:, :2, :, :2], n, n)
    R = np.einsum('iak,a->ik', C_dimless[:, :2, :, 2], n)
    T = C_dimless[:, 2, :, 2]
    Tinv = np.linalg.inv(T)
    N1 = -Tinv @ R.T
    N2 = Tinv
    N3 = R @ Tinv @ R.T - Q
    N = np.block([[N1, N2], [N3, N1.T]])
    return Q, R, T, N1, N2, N3, N


def halfspace_impedance(C, phi, side):
    """Hermitian positive-definite surface impedance Z_+(phi) or Z_-(phi) in Pa."""
    C_ref = float(np.mean([C[0, 0, 0, 0], C[1, 1, 1, 1], C[2, 2, 2, 2]]))
    _, _, _, _, _, _, N = stroh_blocks(C / C_ref, phi)
    if side == '+':
        _, U, sdim = schur(N, output='complex', sort=lambda lam: lam.imag > 0)
        assert sdim == 3
        Z_dim = -1j * (U[3:, :3] @ np.linalg.inv(U[:3, :3]))
    else:
        _, U, sdim = schur(N, output='complex', sort=lambda lam: lam.imag < 0)
        assert sdim == 3
        Z_dim = +1j * (U[3:, :3] @ np.linalg.inv(U[:3, :3]))
    return C_ref * Z_dim


def layer_stroh_decomp(C0, C_plus, C_minus, phi):
    """Schur + Sylvester block diagonalization of N^{(0)} and interface reflection matrices."""
    C_ref = float(np.mean([C0[0, 0, 0, 0], C0[1, 1, 1, 1], C0[2, 2, 2, 2]]))
    C0_d = C0 / C_ref
    _, _, _, N1, N2, N3, N0 = stroh_blocks(C0_d, phi)
    S_schur, U_schur, sdim = schur(N0, output='complex', sort=lambda lam: lam.imag > 0)
    assert sdim == 3
    S_p = S_schur[:3, :3]
    S_m = S_schur[3:, 3:]
    S_12 = S_schur[:3, 3:]
    X = solve_sylvester(S_p, -S_m, -S_12)

    U_p = U_schur[:, :3]
    U_m = U_schur[:, :3] @ X + U_schur[:, 3:]
    Uh = U_schur.conj().T
    W_p = Uh[:3, :] - X @ Uh[3:, :]
    W_m = Uh[3:, :]

    A_p, B_p = U_p[:3, :], U_p[3:, :]
    A_m, B_m = U_m[:3, :], U_m[3:, :]

    Z_p = halfspace_impedance(C_plus, phi, '+') / C_ref
    Z_m = halfspace_impedance(C_minus, phi, '-') / C_ref

    R_p = -np.linalg.solve(B_m - 1j * Z_p @ A_m, B_p - 1j * Z_p @ A_p)
    R_m = -np.linalg.solve(B_p + 1j * Z_m @ A_p, B_m + 1j * Z_m @ A_m)

    return {
        'phi': phi, 'C_ref': C_ref, 'N1': N1, 'N2': N2, 'N3': N3, 'N0': N0,
        'S_p': S_p, 'S_m': S_m, 'U_p': U_p, 'U_m': U_m, 'W_p': W_p, 'W_m': W_m,
        'Z_p': Z_p, 'Z_m': Z_m, 'R_p': R_p, 'R_m': R_m,
    }


def source_vectors(C0, eps_star, dec):
    phi = dec['phi']
    sig_star_d = np.einsum('ijkl,kl->ij', C0 / dec['C_ref'], eps_star)
    n = np.array([np.cos(phi), np.sin(phi)])
    s3 = sig_star_d[:, 2]
    sn = sig_star_d[:, :2] @ n
    f_top = dec['N2'] @ s3
    f_bot = sn + dec['N1'].T @ s3
    f = np.concatenate([f_top, f_bot])
    g = np.concatenate([f_bot, f_top])
    return f, g


# =============================================================================
# 4. Full-Space Self-Energy (Mura 1987) & Disjoint Interaction (Radon-Parseval)
# =============================================================================
def fullspace_self_energy(C0, eps_star, semiaxes, nu_pts=32, nphi_pts=64):
    a1, a2, a3 = semiaxes
    V0 = (4.0 * np.pi / 3.0) * a1 * a2 * a3
    sig_star = np.einsum('ijkl,kl->ij', C0, eps_star)

    u_nodes, u_weights = roots_legendre(nu_pts)
    u = 0.5 * (u_nodes + 1.0)
    wu = 0.5 * u_weights
    phi = np.linspace(0.0, 2.0 * np.pi, nphi_pts, endpoint=False)
    wphi = 2.0 * np.pi / nphi_pts

    U, PHI = np.meshgrid(u, phi, indexing='ij')
    st = np.sqrt(1.0 - U * U)
    zeta = np.stack([st * np.cos(PHI) / a1, st * np.sin(PHI) / a2, U / a3], axis=-1)

    K = np.einsum('kjmn,...j,...n->...km', C0, zeta, zeta)
    v = np.einsum('kl,...l->...k', sig_star, zeta)
    x = np.linalg.solve(K, v[..., None])[..., 0]
    F = np.einsum('...k,...k->...', v, x)

    avg_F = np.sum(F * wu[:, None]) * wphi / (2.0 * np.pi)
    return float(0.5 * V0 * (np.einsum('ij,ij->', sig_star, eps_star) - avg_F))


def fullspace_interaction_energy(C0, eps1, eps2, semiaxes, r_vec, ns=24, nphi=64):
    """Exact Radon-Parseval elastic interaction of two disjoint identical ellipsoids."""
    a1, a2, a3 = semiaxes
    V0 = (4.0 * np.pi / 3.0) * a1 * a2 * a3
    sig1 = np.einsum('ijkl,kl->ij', C0, eps1)
    sig2 = np.einsum('ijkl,kl->ij', C0, eps2)

    r_tilde = np.array([r_vec[0] / a1, r_vec[1] / a2, r_vec[2] / a3], dtype=float)
    rt = float(np.linalg.norm(r_tilde))
    assert rt >= 2.0 - 1e-12, f"Ellipsoids overlap: |r_tilde| = {rt} < 2"
    e3_hat = r_tilde / rt
    tmp = np.array([1.0, 0.0, 0.0]) if abs(e3_hat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1_hat = np.cross(e3_hat, tmp); e1_hat /= np.linalg.norm(e1_hat)
    e2_hat = np.cross(e3_hat, e1_hat)

    s_nodes, s_weights = roots_legendre(ns)
    s = s_nodes + 1.0  # [0, 2]
    ws = s_weights
    W_s = (3.0 / 160.0) * (2.0 - s) ** 3 * (s * s + 6.0 * s + 4.0)
    u0 = s / rt
    hu = 1e-3
    u_all = np.stack([u0 - 2.0 * hu, u0 - hu, u0, u0 + hu, u0 + 2.0 * hu], axis=-1)
    u_all = np.clip(u_all, -1.0 + 1e-12, 1.0 - 1e-12)

    phi = np.linspace(0.0, 2.0 * np.pi, nphi, endpoint=False)
    wphi = 2.0 * np.pi / nphi

    def eval_H(u_arr):
        st = np.sqrt(np.maximum(1.0 - u_arr * u_arr, 0.0))
        cphi = np.cos(phi)[None, None, :]
        sphi = np.sin(phi)[None, None, :]
        n_tilde = (
            st[:, :, None, None] * (
                cphi[:, :, :, None] * e1_hat[None, None, None, :]
                + sphi[:, :, :, None] * e2_hat[None, None, None, :]
            )
            + u_arr[:, :, None, None] * e3_hat[None, None, None, :]
        )
        zeta = np.stack([
            n_tilde[..., 0] / a1, n_tilde[..., 1] / a2, n_tilde[..., 2] / a3
        ], axis=-1)
        K = np.einsum('kjmn,...j,...n->...km', C0, zeta, zeta)
        v1 = np.einsum('kl,...l->...k', sig1, zeta)
        v2 = np.einsum('kl,...l->...k', sig2, zeta)
        x1 = np.linalg.solve(K, v1[..., None])[..., 0]
        F = np.einsum('...k,...k->...', v2, x1)
        return np.sum(F, axis=-1) * wphi

    H_vals = eval_H(u_all)
    H_pp = (
        -H_vals[:, 4] + 16.0 * H_vals[:, 3] - 30.0 * H_vals[:, 2]
        + 16.0 * H_vals[:, 1] - H_vals[:, 0]
    ) / (12.0 * hu * hu)
    integral = 2.0 * np.sum(ws * W_s * H_pp)
    return float((V0 / (6.0 * np.pi * rt ** 3)) * integral)


# =============================================================================
# 5. Tri-Material Bicrystal Solver (With Alias-Free Jacobi-Anger Option)
# =============================================================================
class TriMaterialBicrystal:
    """
    Bonded tri-material bicrystal:
      Grain + (C_plus, z > +h/2) | GB layer (C0, |z| < h/2) | Grain - (C_minus, z < -h/2)
    Oblate spheroidal transformation zone (R, R, R/2) centered at (x, y, z0) with |z0|+R/2 <= h/2.
    """

    def __init__(self, C0, C_plus, C_minus, h, R, nphi=40, nk=64):
        assert h >= R - 1e-15, f"Oblate spheroid (height R) does not fit in layer h={h} < R={R}"
        self.C0 = np.asarray(C0, dtype=float)
        self.C_plus = np.asarray(C_plus, dtype=float)
        self.C_minus = np.asarray(C_minus, dtype=float)
        self.h = float(h)
        self.R = float(R)
        self.a3 = 0.5 * self.R
        self.V0 = (2.0 * np.pi / 3.0) * self.R ** 3
        self.C_ref = float(np.mean([C0[0, 0, 0, 0], C0[1, 1, 1, 1], C0[2, 2, 2, 2]]))

        self.nphi = nphi
        self.phis = np.linspace(0.0, 2.0 * np.pi, nphi, endpoint=False)
        self.wphi = 2.0 * np.pi / nphi
        self.ms = np.fft.fftfreq(nphi, d=1.0 / nphi).astype(int)

        # Adaptive multi-panel radial GL grid: resolves e^{-k*h} for h >> R,
        # intermediate off-midplane modes in [12/h, 12/R], and algebraic tail k > 12/R.
        k_hi = 12.0 / self.R
        k_lo = 16.0 / self.h
        if self.h > 6.0 * self.R:
            nk1 = nk // 3
            nk2 = nk // 3
            nk3 = nk - nk1 - nk2
            x1, w1 = roots_legendre(nk1)
            ks1, wks1 = 0.5 * k_lo * (x1 + 1.0), 0.5 * k_lo * w1
            x2, w2 = roots_legendre(nk2)
            ks2 = 0.5 * (k_hi - k_lo) * x2 + 0.5 * (k_hi + k_lo)
            wks2 = 0.5 * (k_hi - k_lo) * w2
            x3, w3 = roots_legendre(nk3)
            t3, wt3 = 0.5 * (x3 + 1.0), 0.5 * w3
            k_s = 6.0 / self.R
            ks3 = k_hi + k_s * t3 / (1.0 - t3)
            wks3 = k_s * wt3 / (1.0 - t3) ** 2
            self.ks = np.concatenate([ks1, ks2, ks3])
            self.wks = np.concatenate([wks1, wks2, wks3])
        else:
            nk1 = nk // 2
            nk2 = nk - nk1
            x1, w1 = roots_legendre(nk1)
            ks1, wks1 = 0.5 * k_hi * (x1 + 1.0), 0.5 * k_hi * w1
            x2, w2 = roots_legendre(nk2)
            t2, wt2 = 0.5 * (x2 + 1.0), 0.5 * w2
            k_s = 6.0 / self.R
            ks2 = k_hi + k_s * t2 / (1.0 - t2)
            wks2 = k_s * wt2 / (1.0 - t2) ** 2
            self.ks = np.concatenate([ks1, ks2])
            self.wks = np.concatenate([wks1, wks2])
        self.nk = nk

        I3 = np.eye(3, dtype=complex)[None, :, :]
        self.decomps = []
        for phi in self.phis:
            dec = layer_stroh_decomp(self.C0, self.C_plus, self.C_minus, phi)
            E_p = eval_exp_upper3_vec(dec['S_p'], 1j * self.ks * self.h)
            E_m = eval_exp_upper3_vec(dec['S_m'], -1j * self.ks * self.h)
            RpEp = dec['R_p'][None, :, :] @ E_p
            M_sys = I3 - (dec['R_m'][None, :, :] @ E_m) @ RpEp
            dec['E_p'] = E_p
            dec['E_m'] = E_m
            dec['RpEp'] = RpEp
            dec['M_sys'] = M_sys
            self.decomps.append(dec)

    def _check_fit(self, z0):
        assert abs(z0) + self.a3 <= 0.5 * self.h + 1e-14 * self.R, (
            f"Zone at z0={z0} crosses interface +-h/2 = +-{0.5*self.h}"
        )

    def _image_energy_direct(self, eps_a, z_a, eps_b, z_b, dr_par=(0.0, 0.0)):
        self._check_fit(z_a)
        self._check_fit(z_b)
        dx, dy = dr_par
        ks, wks = self.ks, self.wks
        total = 0.0 + 0.0j
        for dec in self.decomps:
            phi = dec['phi']
            fa, _ = source_vectors(self.C0, eps_a, dec)
            _, gb = source_vectors(self.C0, eps_b, dec)
            Fap = eval_F_upper3_vec(dec['S_p'], +1.0, ks, 0.5 * self.h - z_a, self.R, self.a3)
            Fam = eval_F_upper3_vec(dec['S_m'], -1.0, ks, 0.5 * self.h + z_a, self.R, self.a3)
            Fbp = eval_F_upper3_vec(dec['S_p'], +1.0, ks, 0.5 * self.h + z_b, self.R, self.a3)
            Fbm = eval_F_upper3_vec(dec['S_m'], -1.0, ks, 0.5 * self.h - z_b, self.R, self.a3)

            dp = Fap @ (dec['W_p'] @ fa)
            dm = -(Fam @ (dec['W_m'] @ fa))
            Rp_dp = dp @ dec['R_p'].T
            rhs_p = (dm + np.einsum('nij,nj->ni', dec['E_m'], Rp_dp)) @ dec['R_m'].T
            qp = np.linalg.solve(dec['M_sys'], rhs_p[..., None])[..., 0]
            qm = Rp_dp + np.einsum('nij,nj->ni', dec['RpEp'], qp)

            val = (
                np.einsum('i,nij,nj->n', gb @ dec['U_p'], Fbp, qp)
                + np.einsum('i,nij,nj->n', gb @ dec['U_m'], Fbm, qm)
            )
            phase = np.exp(1j * ks * (dx * np.cos(phi) + dy * np.sin(phi))) if (dx != 0.0 or dy != 0.0) else 1.0
            total += self.wphi * np.sum((1j * ks * ks) * wks * phase * val)

        E_img = -(self.C_ref * self.V0 ** 2 / (2.0 * np.pi) ** 2) * total
        return E_img

    def _image_energy_jacobi_anger(self, eps_a, z_a, eps_b, z_b, r_par, phi_r):
        """Alias-free Jacobi-Anger azimuthal FFT + composite radial GL panels for arbitrary r_par."""
        self._check_fit(z_a)
        self._check_fit(z_b)
        k_max = (14.0 / self.h) if r_par >= 20.0 * self.R else max(18.0 / self.h, 14.0 / self.R)
        n_panels = max(4, int(math.ceil(k_max * r_par / (2.0 * np.pi))))
        edges = np.linspace(0.0, k_max, n_panels + 1)
        x8, w8 = roots_legendre(8)
        ks = np.concatenate([0.5 * (b - a) * x8 + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
        wks = np.concatenate([0.5 * (b - a) * w8 for a, b in zip(edges[:-1], edges[1:])])
        I3 = np.eye(3, dtype=complex)[None, :, :]
        val_mat = np.zeros((self.nphi, len(ks)), dtype=complex)
        for j, dec in enumerate(self.decomps):
            fa, _ = source_vectors(self.C0, eps_a, dec)
            _, gb = source_vectors(self.C0, eps_b, dec)
            E_p = eval_exp_upper3_vec(dec['S_p'], 1j * ks * self.h)
            E_m = eval_exp_upper3_vec(dec['S_m'], -1j * ks * self.h)
            Rp, Rm = dec['R_p'], dec['R_m']
            RpEp = Rp[None, :, :] @ E_p
            M_sys = I3 - (Rm[None, :, :] @ E_m) @ RpEp
            Fap = eval_F_upper3_vec(dec['S_p'], +1.0, ks, 0.5 * self.h - z_a, self.R, self.a3)
            Fam = eval_F_upper3_vec(dec['S_m'], -1.0, ks, 0.5 * self.h + z_a, self.R, self.a3)
            Fbp = eval_F_upper3_vec(dec['S_p'], +1.0, ks, 0.5 * self.h + z_b, self.R, self.a3)
            Fbm = eval_F_upper3_vec(dec['S_m'], -1.0, ks, 0.5 * self.h - z_b, self.R, self.a3)
            dp = Fap @ (dec['W_p'] @ fa)
            dm = -(Fam @ (dec['W_m'] @ fa))
            Rp_dp = dp @ Rp.T
            rhs_p = (dm + np.einsum('nij,nj->ni', E_m, Rp_dp)) @ Rm.T
            qp = np.linalg.solve(M_sys, rhs_p[..., None])[..., 0]
            qm = Rp_dp + np.einsum('nij,nj->ni', RpEp, qp)
            val_mat[j, :] = (
                np.einsum('i,nij,nj->n', gb @ dec['U_p'], Fbp, qp)
                + np.einsum('i,nij,nj->n', gb @ dec['U_m'], Fbm, qm)
            )
        c_m = np.fft.fft(val_mat, axis=0) / self.nphi
        az_int = np.zeros(len(ks), dtype=complex)
        for idx_m, m in enumerate(self.ms):
            if np.max(np.abs(c_m[idx_m])) < 1e-16:
                continue
            az_int += c_m[idx_m] * ((1j) ** m) * jv(m, ks * r_par) * np.exp(1j * m * phi_r)
        az_int *= 2.0 * np.pi
        return -(self.C_ref * self.V0 ** 2 / (2.0 * np.pi) ** 2) * np.sum((1j * ks * ks) * wks * az_int)

    def interaction_energies_batch_ja(self, eps_a, z_a, eps_b, z_b, dr_list):
        """Alias-free Jacobi-Anger batch evaluation for fixed (eps_a, z_a, eps_b, z_b) over many (dx, dy)."""
        self._check_fit(z_a)
        self._check_fit(z_b)
        r_max = max(math.hypot(dx, dy) for dx, dy in dr_list)
        k_max = (14.0 / self.h) if r_max >= 20.0 * self.R else max(18.0 / self.h, 14.0 / self.R)
        n_panels = max(4, int(math.ceil(k_max * r_max / (2.0 * np.pi))))
        edges = np.linspace(0.0, k_max, n_panels + 1)
        x8, w8 = roots_legendre(8)
        ks = np.concatenate([0.5 * (b - a) * x8 + 0.5 * (a + b) for a, b in zip(edges[:-1], edges[1:])])
        wks = np.concatenate([0.5 * (b - a) * w8 for a, b in zip(edges[:-1], edges[1:])])
        I3 = np.eye(3, dtype=complex)[None, :, :]
        val_mat = np.zeros((self.nphi, len(ks)), dtype=complex)
        for j, dec in enumerate(self.decomps):
            fa, _ = source_vectors(self.C0, eps_a, dec)
            _, gb = source_vectors(self.C0, eps_b, dec)
            E_p = eval_exp_upper3_vec(dec['S_p'], 1j * ks * self.h)
            E_m = eval_exp_upper3_vec(dec['S_m'], -1j * ks * self.h)
            Rp, Rm = dec['R_p'], dec['R_m']
            RpEp = Rp[None, :, :] @ E_p
            M_sys = I3 - (Rm[None, :, :] @ E_m) @ RpEp
            Fap = eval_F_upper3_vec(dec['S_p'], +1.0, ks, 0.5 * self.h - z_a, self.R, self.a3)
            Fam = eval_F_upper3_vec(dec['S_m'], -1.0, ks, 0.5 * self.h + z_a, self.R, self.a3)
            Fbp = eval_F_upper3_vec(dec['S_p'], +1.0, ks, 0.5 * self.h + z_b, self.R, self.a3)
            Fbm = eval_F_upper3_vec(dec['S_m'], -1.0, ks, 0.5 * self.h - z_b, self.R, self.a3)
            dp = Fap @ (dec['W_p'] @ fa)
            dm = -(Fam @ (dec['W_m'] @ fa))
            Rp_dp = dp @ Rp.T
            rhs_p = (dm + np.einsum('nij,nj->ni', E_m, Rp_dp)) @ Rm.T
            qp = np.linalg.solve(M_sys, rhs_p[..., None])[..., 0]
            qm = Rp_dp + np.einsum('nij,nj->ni', RpEp, qp)
            val_mat[j, :] = (
                np.einsum('i,nij,nj->n', gb @ dec['U_p'], Fbp, qp)
                + np.einsum('i,nij,nj->n', gb @ dec['U_m'], Fbm, qm)
            )
        c_m = np.fft.fft(val_mat, axis=0) / self.nphi
        out = []
        for dx, dy in dr_list:
            r_par = float(math.hypot(dx, dy))
            phi_r = float(math.atan2(dy, dx))
            az_int = np.zeros(len(ks), dtype=complex)
            for idx_m, m in enumerate(self.ms):
                if np.max(np.abs(c_m[idx_m])) < 1e-16:
                    continue
                az_int += c_m[idx_m] * ((1j) ** m) * jv(m, ks * r_par) * np.exp(1j * m * phi_r)
            az_int *= 2.0 * np.pi
            E_img_c = -(self.C_ref * self.V0 ** 2 / (2.0 * np.pi) ** 2) * np.sum((1j * ks * ks) * wks * az_int)
            E_inf = fullspace_interaction_energy(
                self.C0, eps_a, eps_b, (self.R, self.R, self.a3), [dx, dy, z_b - z_a]
            )
            assert abs(E_img_c.imag) <= 1e-11 * max(abs(E_inf), abs(E_img_c.real), 1e-30)
            out.append((float(E_inf + E_img_c.real), float(E_inf), float(E_img_c.real)))
        return out

    def self_energy(self, eps_star, z0=0.0):
        E_inf = fullspace_self_energy(self.C0, eps_star, (self.R, self.R, self.a3))
        E_img_c = 0.5 * self._image_energy_direct(eps_star, z0, eps_star, z0, (0.0, 0.0))
        assert abs(E_img_c.imag) <= 1e-12 * max(abs(E_inf), abs(E_img_c.real), 1e-30)
        return float(E_inf + E_img_c.real), float(E_inf), float(E_img_c.real)

    def interaction_energy(self, eps_a, z_a, eps_b, z_b, dr_par, force_ja=False):
        r_par = float(math.hypot(dr_par[0], dr_par[1]))
        E_inf = fullspace_interaction_energy(
            self.C0, eps_a, eps_b, (self.R, self.R, self.a3),
            [dr_par[0], dr_par[1], z_b - z_a],
        )
        if force_ja or r_par > 3.5 * self.R:
            phi_r = float(math.atan2(dr_par[1], dr_par[0]))
            E_img_c = self._image_energy_jacobi_anger(eps_a, z_a, eps_b, z_b, r_par, phi_r)
        else:
            E_img_c = self._image_energy_direct(eps_a, z_a, eps_b, z_b, dr_par)
        assert abs(E_img_c.imag) <= 1e-11 * max(abs(E_inf), abs(E_img_c.real), 1e-30)
        return float(E_inf + E_img_c.real), float(E_inf), float(E_img_c.real)


# =============================================================================
# 6. Generalized Bimaterial Far-Field Impedance Theorem (h << r_par)
# =============================================================================
def generalized_bimaterial_far_field_kernel(C0, Cp, Cm, eps_a, eps_b, phi):
    """
    Exact thin-layer (kh -> 0) kernel K_far(phi) for arbitrary anisotropic grains (Cp, Cm),
    arbitrary layer stiffness C0, and arbitrary eigenstrains (eps_a, eps_b):
      K_far(phi) = f1_b^T Z_eff f1_a - f2_b^T (Z_+ + Z_-)^{-1} f2_a
                 + (i/2) * [ f2_b^T (Z_+ + Z_-)^{-1} (Z_+ - Z_-) f1_a
                           - f1_b^T (Z_+ - Z_-) (Z_+ + Z_-)^{-1} f2_a ]
    """
    Zp = halfspace_impedance(Cp, phi, '+')
    Zm = halfspace_impedance(Cm, phi, '-')
    m = np.array([np.cos(phi), np.sin(phi)])
    T = C0[:, 2, :, 2]
    R_mat = np.einsum('iak,a->ik', C0[:, :2, :, 2], m)
    Tinv = np.linalg.inv(T)

    def get_f12(eps):
        sig = np.einsum('ijkl,kl->ij', C0, eps)
        s3 = sig[:, 2]
        sn = sig[:, :2] @ m
        f1 = Tinv @ s3
        f2 = sn - R_mat @ f1
        return f1, f2

    f1a, f2a = get_f12(eps_a)
    f1b, f2b = get_f12(eps_b)
    Zsum_inv = np.linalg.inv(Zp + Zm)
    Zeff = Zp @ Zsum_inv @ Zm
    Zdiff = Zp - Zm
    return (
        (f1b @ Zeff @ f1a)
        - (f2b @ Zsum_inv @ f2a)
        + 0.5j * (f2b @ Zsum_inv @ Zdiff @ f1a - f1b @ Zdiff @ Zsum_inv @ f2a)
    )


def far_field_bimaterial_interaction(C0, Cp, Cm, V0, eps_a, eps_b, r_par, phi_r, nphi=64):
    phis = np.linspace(0.0, 2.0 * np.pi, nphi, endpoint=False)
    fvals = np.array([
        generalized_bimaterial_far_field_kernel(C0, Cp, Cm, eps_a, eps_b, ph) for ph in phis
    ], dtype=complex)
    c_m = np.fft.fft(fvals) / nphi
    ms = np.fft.fftfreq(nphi, d=1.0 / nphi).astype(int)
    s = np.sum(c_m * ((1j) ** np.abs(ms)) * (np.abs(ms) ** 2 - 1) * np.exp(1j * ms * phi_r))
    return float(np.real((V0 ** 2 / (2.0 * np.pi * r_par ** 3)) * s))


# =============================================================================
# 7. Transition-State Theory Sliding Rate Law
# =============================================================================
def tst_sliding_velocity(E_self_J, tau_Pa, T_K, R_m, gamma0, eta=1.0, nu0=None, p_orient=1.0):
    V0 = (2.0 * np.pi / 3.0) * R_m ** 3
    if nu0 is None:
        nu0 = kB * T_K / h_P
    x = tau_Pa * gamma0 * V0 / (2.0 * kB * T_K)
    return 2.0 * eta * p_orient * R_m * gamma0 * nu0 * np.exp(-E_self_J / (kB * T_K)) * np.sinh(x)


# =============================================================================
# MAIN VERIFICATION & COMPUTATION SUITES
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-6841 VERIFICATION SUITE: ANISOTROPIC TRI-MATERIAL OSTZ ELASTICITY & GBS")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # SUITE 1: Exact Bulk Isotropic Recovery (arXiv:2606.29061)
    # -------------------------------------------------------------------------
    print("\n[SUITE 1] Bulk Isotropic Oblate-Spheroid (R, R, R/2) Limit (arXiv:2606.29061)")
    alpha = 0.5
    I1 = (2.0 * np.pi * alpha / (1.0 - alpha ** 2) ** 1.5) * (math.acos(alpha) - alpha * math.sqrt(1.0 - alpha ** 2))
    I3 = 4.0 * np.pi - 2.0 * I1
    I13 = (I3 - I1) / (1.0 - alpha ** 2)
    assert abs(I1 - 2.97068824) < 1e-8 and abs(I3 - 6.62499414) < 1e-8 and abs(I13 - 4.87240787) < 1e-8

    print("  Table 1 (arXiv:2606.29061) bulk isotropic Eshelby check (alpha=1/2):")
    for nu_t, ref_s13, ref_b1 in [(0.30, 0.2822, 0.4356), (1.0 / 3.0, 0.27720028, 0.44559943),
                                  (0.35, 0.2745, 0.4510), (0.40, 0.2656, 0.4688)]:
        S1313 = ((1.0 + alpha ** 2) * I13 + (1.0 - 2.0 * nu_t) * (I1 + I3)) / (16.0 * np.pi * (1.0 - nu_t))
        b1_ana = 1.0 - 2.0 * S1313
        b2_ana = 4.0 * (1.0 + nu_t) / (9.0 * (1.0 - nu_t))
        C_t = isotropic_C(22.0e9, nu_t)
        R_t = 0.75e-9
        V_t = (2.0 * np.pi / 3.0) * R_t ** 3
        E_sh = fullspace_self_energy(C_t, make_eigenstrain(1.0, 0.0, 0.0), (R_t, R_t, 0.5 * R_t))
        E_dl = fullspace_self_energy(C_t, make_eigenstrain(0.0, 1.0, 0.0), (R_t, R_t, 0.5 * R_t))
        b1_num = 2.0 * E_sh / (22.0e9 * V_t)
        b2_num = 2.0 * E_dl / (22.0e9 * V_t)
        assert abs(b1_num - b1_ana) < 1e-12 and abs(b2_num - b2_ana) < 1e-12
        assert abs(b1_num - ref_b1) < 1e-4 and abs(S1313 - ref_s13) < 1e-4
        print(f"    nu={nu_t:.4f}: S1313={S1313:.8f}, beta1={b1_num:.8f} (ref {ref_b1}), beta2={b2_num:.8f}")

    # Sec. 2.4.3 illustrative Cu HAGB benchmark: W=0.75 nm, G=22 GPa, nu=1/3, gamma0=0.10, eps0=0.05
    C_iso22 = isotropic_C(22.0e9, 1.0 / 3.0)
    R_src = 0.75e-9
    eps_src = make_eigenstrain(0.10, 0.05, 0.0)
    sol_homo = TriMaterialBicrystal(C_iso22, C_iso22, C_iso22, h=1.5 * R_src, R=R_src, nphi=24, nk=48)
    E_tot_src, E_inf_src, E_img_src = sol_homo.self_energy(eps_src, z0=0.15 * R_src)
    assert abs(E_tot_src / eV - 0.40512141) < 1e-8
    assert abs(E_img_src / eV) < 1e-15
    # Verify Eq. (34)-(36) & Eq. (58) far-field dipole interaction on glide plane (z=0) and inclined (x1-x3)
    eps_sh_src = make_eigenstrain(0.10, 0.0, 0.0)
    r_far = 50.0 * R_src
    V_src = (2.0 * np.pi / 3.0) * R_src ** 3
    for label, r_vec in [("glide x1", [r_far, 0.0, 0.0]), ("glide x2", [0.0, r_far, 0.0]),
                         ("inclined 45deg", [r_far / math.sqrt(2), 0.0, r_far / math.sqrt(2)])]:
        rv = np.array(r_vec)
        rhat = rv / np.linalg.norm(rv)
        nu = 1.0 / 3.0
        T13 = 0.5 - nu + 1.5 * nu * (rhat[0] ** 2 + rhat[2] ** 2) - 7.5 * (rhat[0] ** 2) * (rhat[2] ** 2)
        E_dip = -(22.0e9 * 0.10 ** 2 * V_src ** 2 / (2.0 * np.pi * (1.0 - nu) * np.linalg.norm(rv) ** 3)) * T13
        E_num = fullspace_interaction_energy(C_iso22, eps_sh_src, eps_sh_src, (R_src, R_src, 0.5 * R_src), rv)
        rel_dip = abs(E_num - E_dip) / abs(E_dip)
        assert rel_dip < 3e-3, f"Dipole check failed for {label}: rel={rel_dip}"
    # Exact far-field theorem equals Eq. (36) on glide plane to machine precision
    E_ff_iso = far_field_bimaterial_interaction(C_iso22, C_iso22, C_iso22, V_src, eps_sh_src, eps_sh_src, r_far, 0.37)
    T13_gl = 0.5 * ((1.0 + 1.0 / 3.0) * math.cos(0.37) ** 2 + (1.0 - 2.0 / 3.0) * math.sin(0.37) ** 2)
    E_eq36 = -(22.0e9 * 0.10 ** 2 * V_src ** 2 / (2.0 * np.pi * (2.0 / 3.0) * r_far ** 3)) * T13_gl
    assert abs(E_ff_iso - E_eq36) / abs(E_eq36) < 1e-12
    print(f"  Sec. 2.4.3 Cu check: E_tot = {E_tot_src/eV:.8f} eV (ref 0.40512141), E_img = {E_img_src/eV:.2e} eV")
    print(f"  Eq. (36) glide-plane far-field theorem rel_err = {abs(E_ff_iso-E_eq36)/abs(E_eq36):.2e}  [PASS]")

    # -------------------------------------------------------------------------
    # SUITE 2: Matrix Function, Surface Impedance & Real-Space Continuity
    # -------------------------------------------------------------------------
    print("\n[SUITE 2] Matrix Function F(S), Surface Impedance & Real-Space Interface Continuity")
    Q_cu_p = make_orthonormal_Q([-5, 4, 1], [1, 1, 1], [1, 2, -3])
    Q_cu_m = make_orthonormal_Q([-5, 1, 4], [1, 1, 1], [-1, 3, -2])
    C_cu_0K = cubic_C(169.928e9, 122.651e9, 76.197e9)
    C_cu_p = rotate_C(C_cu_0K, Q_cu_p)
    C_cu_m = rotate_C(C_cu_0K, Q_cu_m)
    C_gb_cu = isotropic_C(24.0e9, 1.0 / 3.0)
    a0_cu = 0.36150e-9
    b_cu = a0_cu / math.sqrt(2.0)
    R_cu = 2.5 * b_cu
    V0_cu = (2.0 * np.pi / 3.0) * R_cu ** 3

    # Verify eval_F_upper3_vec vs direct 1D J1 slice quadrature (both isotropic Jordan block & anisotropic Cu)
    xg, wg = roots_legendre(48)
    for lbl_F, C_F in [("isotropic Jordan block", C_gb_cu), ("anisotropic Cu", C_cu_p)]:
        dec_F = layer_stroh_decomp(C_F, C_cu_p, C_cu_m, 0.41)
        k_test = np.array([1.5 / R_cu])
        dz_test = 0.65 * R_cu
        F_an = eval_F_upper3_vec(dec_F['S_p'], +1.0, k_test, dz_test, R_cu, 0.5 * R_cu)[0]
        zp = 0.5 * R_cu * xg
        rh = R_cu * np.sqrt(1.0 - xg ** 2)
        kr = k_test[0] * rh
        w_slice = (3.0 / 4.0) * wg * (1.0 - xg ** 2) * np.where(kr < 1e-12, 1.0, 2.0 * j1(kr) / np.where(kr < 1e-12, 1.0, kr))
        E_z = eval_exp_upper3_vec(dec_F['S_p'], 1j * k_test[0] * (dz_test - zp))
        F_num = np.tensordot(w_slice, E_z, axes=(0, 0))
        err_F = np.linalg.norm(F_an - F_num) / np.linalg.norm(F_num)
        assert err_F < 1e-12, f"F(S) error {err_F}"
        print(f"  F(S) vs direct J1 slice integral ({lbl_F}): rel_err = {err_F:.3e}")

    # Verify Hermitian positive-definiteness of Z_+ and Z_-
    for ph in [0.0, 0.37, 1.23, 2.51]:
        Zp = halfspace_impedance(C_cu_p, ph, '+')
        Zm = halfspace_impedance(C_cu_m, ph, '-')
        assert np.linalg.norm(Zp - Zp.conj().T) / np.linalg.norm(Zp) < 1e-13
        assert np.linalg.norm(Zm - Zm.conj().T) / np.linalg.norm(Zm) < 1e-13
        assert np.min(np.linalg.eigvalsh(0.5 * (Zp + Zp.conj().T))) > 0.0
        assert np.min(np.linalg.eigvalsh(0.5 * (Zm + Zm.conj().T))) > 0.0

    # Asymmetric Cu HAGB real-space displacement & traction continuity at off-axis (0.7R, -0.4R, +-h/2)
    th_a = math.radians(25.0)
    Rx_a = np.array([[1.0, 0.0, 0.0], [0.0, math.cos(th_a), -math.sin(th_a)], [0.0, math.sin(th_a), math.cos(th_a)]])
    C_cu_asym_m = rotate_C(C_cu_0K, Rx_a @ Q_cu_m)
    sol_rs = TriMaterialBicrystal(C_gb_cu, C_cu_p, C_cu_asym_m, h=1.5 * R_cu, R=R_cu, nphi=32, nk=64)
    eps_rs = make_eigenstrain(0.10, 0.05, 0.35)
    z_a_rs = 0.15 * R_cu
    x_pt, y_pt = 0.7 * R_cu, -0.4 * R_cu
    u_top_L = np.zeros(3, dtype=complex); t_top_L = np.zeros(3, dtype=complex); t_top_G = np.zeros(3, dtype=complex)
    u_bot_L = np.zeros(3, dtype=complex); t_bot_L = np.zeros(3, dtype=complex); t_bot_G = np.zeros(3, dtype=complex)
    ks_rs, wks_rs = sol_rs.ks, sol_rs.wks
    pref_ft = sol_rs.V0 / (2.0 * np.pi) ** 2
    for dec in sol_rs.decomps:
        phi = dec['phi']
        fa, _ = source_vectors(C_gb_cu, eps_rs, dec)
        Fap = eval_F_upper3_vec(dec['S_p'], +1.0, ks_rs, 0.5 * sol_rs.h - z_a_rs, R_cu, 0.5 * R_cu)
        Fam = eval_F_upper3_vec(dec['S_m'], -1.0, ks_rs, 0.5 * sol_rs.h + z_a_rs, R_cu, 0.5 * R_cu)
        dp = Fap @ (dec['W_p'] @ fa)
        dm = -(Fam @ (dec['W_m'] @ fa))
        Rp_dp = dp @ dec['R_p'].T
        rhs_p = (dm + np.einsum('nij,nj->ni', dec['E_m'], Rp_dp)) @ dec['R_m'].T
        qp = np.linalg.solve(dec['M_sys'], rhs_p[..., None])[..., 0]
        qm = Rp_dp + np.einsum('nij,nj->ni', dec['RpEp'], qp)
        xi_top = np.einsum('ij,nj->ni', dec['U_p'], dp + np.einsum('nij,nj->ni', dec['E_p'], qp)) + np.einsum('ij,nj->ni', dec['U_m'], qm)
        xi_bot = np.einsum('ij,nj->ni', dec['U_p'], qp) + np.einsum('ij,nj->ni', dec['U_m'], dm + np.einsum('nij,nj->ni', dec['E_m'], qm))
        u_t = xi_top[:, :3]; t_tL = (1j * ks_rs[:, None]) * sol_rs.C_ref * xi_top[:, 3:]; t_tG = (-ks_rs[:, None]) * sol_rs.C_ref * (u_t @ dec['Z_p'].T)
        u_b = xi_bot[:, :3]; t_bL = (1j * ks_rs[:, None]) * sol_rs.C_ref * xi_bot[:, 3:]; t_bG = (+ks_rs[:, None]) * sol_rs.C_ref * (u_b @ dec['Z_m'].T)
        phase = np.exp(1j * ks_rs * (x_pt * math.cos(phi) + y_pt * math.sin(phi))) * (ks_rs * wks_rs) * sol_rs.wphi * pref_ft
        u_top_L += np.sum(phase[:, None] * u_t, axis=0)
        t_top_L += np.sum(phase[:, None] * t_tL, axis=0)
        t_top_G += np.sum(phase[:, None] * t_tG, axis=0)
        u_bot_L += np.sum(phase[:, None] * u_b, axis=0)
        t_bot_L += np.sum(phase[:, None] * t_bL, axis=0)
        t_bot_G += np.sum(phase[:, None] * t_bG, axis=0)
    res_top = np.linalg.norm(t_top_L - t_top_G) / np.linalg.norm(t_top_L)
    res_bot = np.linalg.norm(t_bot_L - t_bot_G) / np.linalg.norm(t_bot_L)
    assert res_top < 1e-14 and res_bot < 1e-14
    assert np.linalg.norm(u_top_L.imag) / np.linalg.norm(u_top_L.real) < 1e-14
    assert np.linalg.norm(u_bot_L.imag) / np.linalg.norm(u_bot_L.real) < 1e-14
    print(f"  Real-space interface continuity at (0.7R,-0.4R,+-h/2): top={res_top:.3e}, bot={res_bot:.3e}  [PASS]")

    # -------------------------------------------------------------------------
    # SUITE 3: Independent Analytical Benchmarks (Hellmann-Feynman, Mindlin,
    #          Bitter-Crum, Dummy Interface, Betti Reciprocity, Convergence)
    # -------------------------------------------------------------------------
    print("\n[SUITE 3] Independent Analytical & Structural Benchmarks")
    # 3a. Hellmann-Feynman arbitrary anisotropic perturbation vs 3D Kelvin dipole volume integral
    d_hf = 20.0 * R_cu
    delta_C = C_cu_p - C_gb_cu
    eps_hf = 1e-4
    sol_hfp = TriMaterialBicrystal(C_gb_cu, C_gb_cu + eps_hf * delta_C, C_gb_cu, h=2.0 * d_hf, R=R_cu, nphi=32, nk=56)
    sol_hfm = TriMaterialBicrystal(C_gb_cu, C_gb_cu - eps_hf * delta_C, C_gb_cu, h=2.0 * d_hf, R=R_cu, nphi=32, nk=56)
    # 3D real-space Kelvin dipole strain integral over z > d_hf
    G0, nu0 = 24.0e9, 1.0 / 3.0
    fac_k = 1.0 / (16.0 * np.pi * G0 * (1.0 - nu0))
    # Integrate in spherical coordinates (theta in [0, pi/2), phi in [0, 2pi), r in [d/cos(th), inf))
    # Integral_d/cos(th)^inf r^{-6} r^2 dr = cos^3(th) / (3 d^3)
    mu_n, mu_w = roots_legendre(24)
    ct = 0.5 * (mu_n + 1.0); wct = 0.5 * mu_w
    ph_n = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False); wph = 2.0 * np.pi / 48.0
    CT, PH = np.meshgrid(ct, ph_n, indexing='ij')
    ST = np.sqrt(1.0 - CT * CT)
    n_vec = np.stack([ST * np.cos(PH), ST * np.sin(PH), CT], axis=-1)  # unit r_hat
    # Third derivative of Kelvin G_ij(r) at r=1: u_i = -M_kl d_l G_ik, e_ij = -0.5 M_kl (d_j d_l G_ik + d_i d_l G_jk)
    # Direct analytical d_j d_l G_ik on unit sphere (r=1)
    eye3 = np.eye(3)
    nn = n_vec[..., :, None] * n_vec[..., None, :]
    # G_ik = fac_k * [(3-4nu) d_ik / r + x_i x_k / r^3]
    # d_j d_l (1/r) = (3 n_j n_l - d_jl) / r^3
    # d_j d_l (x_i x_k / r^3) = (d_ij d_kl + d_il d_kj - 3(d_ij n_k n_l + d_il n_k n_j + d_kj n_i n_l + d_kl n_i n_j + d_jl n_i n_k) + 15 n_i n_j n_k n_l) / r^3
    d2_invr = 3.0 * nn - eye3[None, None, :, :]
    # Build G_ik,jl at r=1: shape (..., 3, 3, 3, 3) for (i, k, j, l)
    dd_term = (
        np.einsum('ij,kl->ikjl', eye3, eye3)[None, None]
        + np.einsum('il,kj->ikjl', eye3, eye3)[None, None]
        - 3.0 * (
            np.einsum('ij,...kl->...ikjl', eye3, nn)
            + np.einsum('il,...kj->...ikjl', eye3, nn)
            + np.einsum('kj,...il->...ikjl', eye3, nn)
            + np.einsum('kl,...ij->...ikjl', eye3, nn)
            + np.einsum('jl,...ik->...ikjl', eye3, nn)
        )
        + 15.0 * np.einsum('...i,...k,...j,...l->...ikjl', n_vec, n_vec, n_vec, n_vec)
    )
    G_ikjl = fac_k * ((3.0 - 4.0 * nu0) * np.einsum('ik,...jl->...ikjl', eye3, d2_invr) + dd_term)
    for lbl_hf, eps_t in [("pure shear 0deg", make_eigenstrain(0.10, 0.0, 0.0)),
                          ("pure dil", make_eigenstrain(0.0, 0.05, 0.0)),
                          ("mixed sh+dil 35deg", make_eigenstrain(0.10, 0.05, 0.61))]:
        ep_hf = sol_hfp.self_energy(eps_t, z0=0.0)[0]
        em_hf = sol_hfm.self_energy(eps_t, z0=0.0)[0]
        dE_solver = (ep_hf - em_hf) / (2.0 * eps_hf)
        M_ten = V0_cu * np.einsum('ijkl,kl->ij', C_gb_cu, eps_t)
        grad_u = -np.einsum('...ikjl,kl->...ij', G_ikjl, M_ten)
        e_dip = 0.5 * (grad_u + np.swapaxes(grad_u, -1, -2))
        dens = 0.5 * np.einsum('...ij,ijkl,...kl->...', e_dip, delta_C, e_dip)
        dE_kelvin = float(np.sum(dens * (CT ** 3) * wct[:, None]) * wph / (3.0 * d_hf ** 3))
        rel_hf = abs(dE_solver - dE_kelvin) / abs(dE_kelvin)
        assert rel_hf < 0.005, f"Hellmann-Feynman mismatch {rel_hf}"
        print(f"  Hellmann-Feynman ({lbl_hf:18s}): solver={dE_solver/eV*1e6:+.4f}, Kelvin={dE_kelvin/eV*1e6:+.4f} ueV (diff={100*rel_hf:.2f}%)")

    # 3b. Mindlin free-surface and rigid-wall half-space dilatation limits (d = 20R, nu = 1/3)
    eps_dl_m = make_eigenstrain(0.0, 0.05, 0.0)
    sol_free = TriMaterialBicrystal(C_gb_cu, isotropic_C(1e-8 * G0, nu0), C_gb_cu, h=2.0 * d_hf, R=R_cu, nphi=16, nk=48)
    sol_rig = TriMaterialBicrystal(C_gb_cu, isotropic_C(1e8 * G0, nu0), C_gb_cu, h=2.0 * d_hf, R=R_cu, nphi=16, nk=48)
    _, _, E_free = sol_free.self_energy(eps_dl_m, z0=0.0)
    _, _, E_rig = sol_rig.self_energy(eps_dl_m, z0=0.0)
    scale_m = G0 * (0.05 ** 2) * (V0_cu ** 2) / (np.pi * d_hf ** 3)
    c_free_num = E_free / scale_m
    c_rig_num = E_rig / scale_m
    c_free_ref = -((1.0 + nu0) ** 2) / (36.0 * (1.0 - nu0))
    c_rig_ref = +((1.0 + nu0) ** 2) / (36.0 * (1.0 - nu0) * (3.0 - 4.0 * nu0))
    ratio_fr = c_free_num / c_rig_num
    assert abs(c_free_num - c_free_ref) / abs(c_free_ref) < 2e-3
    assert abs(c_rig_num - c_rig_ref) / abs(c_rig_ref) < 2e-3
    assert abs(ratio_fr - (-(3.0 - 4.0 * nu0))) < 1e-6
    print(f"  Mindlin dilatation (d=20R): c_free={c_free_num:.6f} (ref {c_free_ref:.6f}), c_rigid={c_rig_num:+.6f} (ref {c_rig_ref:+.6f}), ratio={ratio_fr:.8f}")

    # 3c. Dummy-interface invariance (C0 = C_+, fixed distance to lower grain, h=1.2R vs h=3.0R)
    sol_d1 = TriMaterialBicrystal(C_cu_p, C_cu_p, C_cu_asym_m, h=1.2 * R_cu, R=R_cu, nphi=32, nk=56)
    sol_d2 = TriMaterialBicrystal(C_cu_p, C_cu_p, C_cu_asym_m, h=3.0 * R_cu, R=R_cu, nphi=32, nk=56)
    # Distance to bottom interface = 0.6*R in both: z0_1 = 0.0, z0_2 = -0.9*R
    e_d1 = sol_d1.self_energy(eps_rs, z0=0.0)[0]
    e_d2 = sol_d2.self_energy(eps_rs, z0=-0.9 * R_cu)[0]
    rel_dum = abs(e_d1 - e_d2) / abs(e_d1)
    assert rel_dum < 1e-13
    print(f"  Dummy-interface invariance (h=1.2R vs 3.0R): rel_diff = {rel_dum:.3e}")

    # 3d. Betti reciprocity (asymmetric Cu bicrystal with isotropic GB AND fully anisotropic GB)
    ea_b = make_eigenstrain(0.10, 0.05, 0.25)
    eb_b = make_eigenstrain(0.10, 0.05, 1.15)
    t1, _, im1 = sol_rs.interaction_energy(ea_b, 0.15 * R_cu, eb_b, -0.10 * R_cu, (2.4 * R_cu, 1.1 * R_cu))
    t2, _, im2 = sol_rs.interaction_energy(eb_b, -0.10 * R_cu, ea_b, 0.15 * R_cu, (-2.4 * R_cu, -1.1 * R_cu))
    assert abs(im1 - im2) / abs(im1) < 1e-13 and abs(t1 - t2) / abs(t1) < 1e-7
    C_gb_aniso = 0.25 * (C_cu_p + C_cu_m)  # 50% softened anisotropic monoclinic GB layer
    sol_an_gb = TriMaterialBicrystal(C_gb_aniso, C_cu_p, C_cu_m, h=1.0 * R_cu, R=R_cu, nphi=36, nk=56)
    ta1, _, ima1 = sol_an_gb.interaction_energy(ea_b, 0.0, eb_b, 0.0, (2.5 * R_cu, 1.1 * R_cu))
    ta2, _, ima2 = sol_an_gb.interaction_energy(eb_b, 0.0, ea_b, 0.0, (-2.5 * R_cu, -1.1 * R_cu))
    assert abs(ima1 - ima2) / abs(ima1) < 1e-13 and abs(ta1 - ta2) / abs(ta1) < 1e-7
    print(f"  Betti reciprocity (iso GB, z1!=z2): img={abs(im1-im2)/abs(im1):.3e}, tot={abs(t1-t2)/abs(t1):.3e}")
    print(f"  Betti reciprocity (aniso GB layer): img={abs(ima1-ima2)/abs(ima1):.3e}, tot={abs(ta1-ta2)/abs(ta1):.3e}")

    # 3e. Quadrature convergence at tangent contact h = R, z0 = 0 & Bitter-Crum theorem
    sol_q1 = TriMaterialBicrystal(C_gb_cu, C_cu_p, C_cu_m, h=1.0 * R_cu, R=R_cu, nphi=36, nk=56)
    sol_q2 = TriMaterialBicrystal(C_gb_cu, C_cu_p, C_cu_m, h=1.0 * R_cu, R=R_cu, nphi=56, nk=84)
    eq1 = sol_q1.self_energy(make_eigenstrain(0.10, 0.05, 0.0), z0=0.0)[0]
    eq2 = sol_q2.self_energy(make_eigenstrain(0.10, 0.05, 0.0), z0=0.0)[0]
    rel_q = abs(eq1 - eq2) / abs(eq2)
    assert rel_q < 1e-9
    E_bc = far_field_bimaterial_interaction(C_gb_cu, C_gb_cu, C_gb_cu, V0_cu, eps_dl_m, eps_dl_m, 10.0 * R_cu, 0.37)
    assert abs(E_bc / eV) < 1e-15
    print(f"  Quadrature convergence at h=R: rel_diff = {rel_q:.3e}; Bitter-Crum check: {E_bc/eV:.2e} eV  [PASS]")

    # -------------------------------------------------------------------------
    # SUITE 4: Generalized Bimaterial Far-Field Impedance Theorem & Sign-Flip
    # -------------------------------------------------------------------------
    print("\n[SUITE 4] Generalized Bimaterial Far-Field Theorem, Bitter-Crum Breakdown & Repulsive Sign-Flip")
    C_iso_gr = isotropic_C(47.78e9, 0.345)
    sol_iso_gr = TriMaterialBicrystal(C_gb_cu, C_iso_gr, C_iso_gr, h=1.2 * R_cu, R=R_cu, nphi=36, nk=48)
    sol_cu_12 = TriMaterialBicrystal(C_gb_cu, C_cu_p, C_cu_m, h=1.2 * R_cu, R=R_cu, nphi=48, nk=64)
    eps_sh90 = make_eigenstrain(0.10, 0.0, 0.5 * np.pi)
    eps_all90 = make_eigenstrain(0.10, 0.05, 0.5 * np.pi)
    eps_all0 = make_eigenstrain(0.10, 0.05, 0.0)

    # Pure dilatation in stiffer isotropic grains (attractive Bitter-Crum breakdown)
    et_di, _, _ = sol_iso_gr.interaction_energy(eps_dl_m, 0.0, eps_dl_m, 0.0, (40.0 * R_cu, 0.0), force_ja=True)
    ef_di = far_field_bimaterial_interaction(C_gb_cu, C_iso_gr, C_iso_gr, V0_cu, eps_dl_m, eps_dl_m, 40.0 * R_cu, 0.0)
    assert abs(et_di / ef_di - 1.0) < 0.005 and et_di < 0.0
    print(f"  Pure dil (iso grains G=47.78, r=40R): E_tot={et_di/eV*1e6:+.4f} ueV, E_far={ef_di/eV*1e6:+.4f} ueV (ratio={et_di/ef_di:.4f})")

    # Pure dilatation in Cu Sigma7: repulsive along phi_r=0, attractive along phi_r=90
    et_dc0, _, _ = sol_cu_12.interaction_energy(eps_dl_m, 0.0, eps_dl_m, 0.0, (40.0 * R_cu, 0.0), force_ja=True)
    ef_dc0 = far_field_bimaterial_interaction(C_gb_cu, C_cu_p, C_cu_m, V0_cu, eps_dl_m, eps_dl_m, 40.0 * R_cu, 0.0)
    et_dc90, _, _ = sol_cu_12.interaction_energy(eps_dl_m, 0.0, eps_dl_m, 0.0, (0.0, 40.0 * R_cu), force_ja=True)
    ef_dc90 = far_field_bimaterial_interaction(C_gb_cu, C_cu_p, C_cu_m, V0_cu, eps_dl_m, eps_dl_m, 40.0 * R_cu, 0.5 * np.pi)
    assert et_dc0 > 0.0 and ef_dc0 > 0.0 and et_dc90 < 0.0 and ef_dc90 < 0.0
    print(f"  Pure dil (Cu Sigma7, phi= 0, r=40R):  E_tot={et_dc0/eV*1e6:+.4f} ueV, E_far={ef_dc0/eV*1e6:+.4f} ueV (REPULSIVE)")
    print(f"  Pure dil (Cu Sigma7, phi=90, r=40R):  E_tot={et_dc90/eV*1e6:+.4f} ueV, E_far={ef_dc90/eV*1e6:+.4f} ueV (ATTRACTIVE)")

    # Pure shear crossover to E_far at r = 20R, 40R (th1=th2=90, phi_r=90)
    et_s40, _, _ = sol_cu_12.interaction_energy(eps_sh90, 0.0, eps_sh90, 0.0, (0.0, 40.0 * R_cu), force_ja=True)
    ef_s40 = far_field_bimaterial_interaction(C_gb_cu, C_cu_p, C_cu_m, V0_cu, eps_sh90, eps_sh90, 40.0 * R_cu, 0.5 * np.pi)
    assert abs(et_s40 / ef_s40 - 1.0) < 0.08
    print(f"  Pure shear 90deg (Cu Sigma7, phi=90, r=40R): E_tot={et_s40/eV*1e6:+.4f} ueV, E_far={ef_s40/eV*1e6:+.4f} ueV (ratio={et_s40/ef_s40:.4f})")

    # Genuine in-plane attractive -> repulsive sign flip for aligned shear+dilatation (th1=th2=90, phi_r=0)
    print("  In-plane attractive -> repulsive sign-flip (Cu Sigma7, h=1.2R, th1=th2=90 deg, phi_r=0, Set A):")
    sf_vals = {}
    for rm in [10.0, 20.0, 25.0, 30.0, 40.0, 80.0]:
        et_sf, _, _ = sol_cu_12.interaction_energy(eps_all90, 0.0, eps_all90, 0.0, (rm * R_cu, 0.0), force_ja=True)
        ef_sf = far_field_bimaterial_interaction(C_gb_cu, C_cu_p, C_cu_m, V0_cu, eps_all90, eps_all90, rm * R_cu, 0.0)
        sf_vals[rm] = et_sf
        print(f"    r/R={rm:4.0f}: E_tot={et_sf/eV*1e6:+10.4f} ueV, E_far={ef_sf/eV*1e6:+10.4f} ueV, ratio={et_sf/ef_sf:+.4f}")
    assert sf_vals[10.0] < 0.0 and sf_vals[20.0] < 0.0 and sf_vals[30.0] > 0.0 and sf_vals[40.0] > 0.0 and sf_vals[80.0] > 0.0
    print("  [PASS]")

    # -------------------------------------------------------------------------
    # SUITE 5: Cu Sigma7 [111](12-3) Self-Energy Tables (h/R, theta, z0, G_GB)
    # -------------------------------------------------------------------------
    print("\n[SUITE 5] Cu Sigma7 [111](12-3) Crystallography & Self-Energy Tables")
    dis_cu = min_cubic_disorientation(Q_cu_m.T @ Q_cu_p)
    assert abs(dis_cu - math.degrees(math.acos(11.0 / 14.0))) < 1e-10
    Mz = np.diag([1.0, 1.0, -1.0])
    mirror_err = np.linalg.norm(C_cu_m - rotate_C(C_cu_p, Mz)) / np.linalg.norm(C_cu_p)
    assert mirror_err < 1e-14
    print(f"  Cu Sigma7 disorientation = {dis_cu:.4f} deg, z-mirror residual = {mirror_err:.2e}")
    print(f"  Grain + lab stiffness: C1313={C_cu_p[0,2,0,2]/1e9:.3f}, C2323={C_cu_p[1,2,1,2]/1e9:.3f}, C1323={C_cu_p[0,2,1,2]/1e9:.3f} GPa")

    g0_A, e0_A = 0.10, 0.05
    g0_B, e0_B = 0.290, 0.145 / math.sqrt(3.0)
    E_inf_A = fullspace_self_energy(C_gb_cu, eps_all0, (R_cu, R_cu, 0.5 * R_cu))
    E_inf_Ash = fullspace_self_energy(C_gb_cu, make_eigenstrain(g0_A, 0.0, 0.0), (R_cu, R_cu, 0.5 * R_cu))
    E_inf_Adl = fullspace_self_energy(C_gb_cu, make_eigenstrain(0.0, e0_A, 0.0), (R_cu, R_cu, 0.5 * R_cu))
    E_cryst_0 = fullspace_self_energy(C_cu_p, eps_all0, (R_cu, R_cu, 0.5 * R_cu))
    E_cryst_90 = fullspace_self_energy(C_cu_p, eps_all90, (R_cu, R_cu, 0.5 * R_cu))
    print(f"  R = 2.5b = {R_cu*1e9:.4f} nm, V0 = {V0_cu*1e27:.5f} nm^3")
    print(f"  Bulk soft GB (G=24 GPa): E_inf = {E_inf_A/eV:.6f} eV (sh={E_inf_Ash/eV:.6f}, dl={E_inf_Adl/eV:.6f})")
    print(f"  Bulk Cu single crystal:  E(0) = {E_cryst_0/eV:.6f} eV, E(90) = {E_cryst_90/eV:.6f} eV ({100*(E_cryst_90-E_cryst_0)/E_cryst_0:+.2f}%)")

    print("  5a. Thickness dependence h/R (z0 = 0, Set A):")
    print(f"    {'h/R':>5s} | {'E(0) eV':>10s} | {'E(90) eV':>10s} | {'E(0)/Einf':>9s} | {'Aniso %':>8s}")
    prev_E = 1e9
    for hr in [1.0, 1.15, 1.3, 1.5, 2.0, 3.0, 5.0]:
        sol_h = sol_q1 if hr == 1.0 else TriMaterialBicrystal(C_gb_cu, C_cu_p, C_cu_m, h=hr * R_cu, R=R_cu, nphi=32, nk=48)
        e0_t, _, _ = sol_h.self_energy(eps_all0, z0=0.0)
        e90_t, _, _ = sol_h.self_energy(eps_all90, z0=0.0)
        assert e0_t < prev_E  # monotonic stiffening with confinement
        prev_E = e0_t
        print(f"    {hr:5.2f} | {e0_t/eV:10.6f} | {e90_t/eV:10.6f} | {e0_t/E_inf_A:9.4f} | {100*(e90_t-e0_t)/e0_t:+7.3f}%")

    print("  5b. Orientation sweep at h/R = 1.0 (z0 = 0, Set A):")
    th_es = []
    for th_deg in [0, 30, 60, 62, 90, 120, 150, 152]:
        th = math.radians(th_deg)
        et = sol_q1.self_energy(make_eigenstrain(g0_A, e0_A, th), z0=0.0)[0]
        es = sol_q1.self_energy(make_eigenstrain(g0_A, 0.0, th), z0=0.0)[0]
        ed = sol_q1.self_energy(make_eigenstrain(0.0, e0_A, th), z0=0.0)[0]
        assert abs(et - es - ed) < 1e-14 * et  # exact zero cross term at z0=0 by z-mirror symmetry!
        th_es.append((th_deg, et))
        print(f"    theta={th_deg:3d} deg: E_tot={et/eV:.6f} eV (E_sh={es/eV:.6f}, E_dl={ed/eV:.6f}, E_cross={(et-es-ed)/eV:+.2e})")

    print("  5c. Vertical location z0/R at h/R = 1.5 (showing odd shear-dilatation cross energy):")
    sol_h15 = TriMaterialBicrystal(C_gb_cu, C_cu_p, C_cu_m, h=1.5 * R_cu, R=R_cu, nphi=32, nk=48)
    ec_list = {}
    for zf in [-0.25, -0.15, 0.0, 0.15, 0.25]:
        z0 = zf * R_cu
        et0 = sol_h15.self_energy(eps_all0, z0=z0)[0]
        es0 = sol_h15.self_energy(make_eigenstrain(g0_A, 0.0, 0.0), z0=z0)[0]
        ed0 = sol_h15.self_energy(make_eigenstrain(0.0, e0_A, 0.0), z0=z0)[0]
        et90 = sol_h15.self_energy(eps_all90, z0=z0)[0]
        es90 = sol_h15.self_energy(make_eigenstrain(g0_A, 0.0, 0.5 * np.pi), z0=z0)[0]
        ec_list[zf] = (et0 - es0 - ed0, et90 - es90 - ed0)
        print(f"    z0/R={zf:+5.2f}: E(0)={et0/eV:.6f} eV (cross={(et0-es0-ed0)/eV*1e3:+.4f} meV), E(90)={et90/eV:.6f} eV (cross={(et90-es90-ed0)/eV*1e3:+.4f} meV)")
    assert abs(ec_list[0.25][1] + ec_list[-0.25][1]) < 1e-13 * eV  # strictly odd in z0!

    print("  5d. Stiffness contrast & anisotropic GB-layer check at h/R = 1.0:")
    C_cu_300K = cubic_C(161.61e9, 117.14e9, 71.15e9)
    C_cu_p_300 = rotate_C(C_cu_300K, Q_cu_p)
    C_cu_m_300 = rotate_C(C_cu_300K, Q_cu_m)
    for lbl_s, C_l, C_gp, C_gm in [
        ("Iso GB G=12 GPa, Cu 0K", isotropic_C(12e9, 1.0 / 3.0), C_cu_p, C_cu_m),
        ("Iso GB G=24 GPa, Cu 0K", C_gb_cu, C_cu_p, C_cu_m),
        ("Iso GB G=36 GPa, Cu 0K", isotropic_C(36e9, 1.0 / 3.0), C_cu_p, C_cu_m),
        ("Iso GB G=24 GPa, Cu 300K", C_gb_cu, C_cu_p_300, C_cu_m_300),
        ("Iso GB G=24, iso VRH grains", C_gb_cu, C_iso_gr, C_iso_gr),
        ("Aniso GB 0.25(C++C-), Cu 0K", C_gb_aniso, C_cu_p, C_cu_m),
    ]:
        ss = sol_an_gb if "Aniso GB" in lbl_s else TriMaterialBicrystal(C_l, C_gp, C_gm, h=1.0 * R_cu, R=R_cu, nphi=32, nk=48)
        e0s, ei0s, _ = ss.self_energy(eps_all0, z0=0.0)
        e90s, ei90s, _ = ss.self_energy(eps_all90, z0=0.0)
        print(f"    {lbl_s:29s}: E_inf={ei0s/eV:.5f}, E(0)={e0s/eV:.5f} (x{e0s/ei0s:.3f}), E(90)={e90s/eV:.5f} ({100*(e90s-e0s)/e0s:+.2f}%)")

    # -------------------------------------------------------------------------
    # SUITE 6: Two-Zone Interaction, Chiral Asymmetry, Asymmetric HAGB & Lattice Sum
    # -------------------------------------------------------------------------
    print("\n[SUITE 6] Two-Zone Interaction, Chiral Asymmetry, Asymmetric HAGB & 2D Lattice Sum")
    # 6a. Alias-free aligned pair interactions in Cu Sigma7 (h=1.2R, Set A)
    print("  6a. Alias-free aligned pair interactions in Cu Sigma7 (h=1.2R, Set A):")
    print(f"    {'r/R':>5s} {'phi':>4s} | {'E(0,0) meV':>11s} {'Einf':>9s} {'ratio':>6s} | {'E(90,90) meV':>12s} {'Einf':>9s} {'ratio':>6s}")
    grid_6a = [(rm, pd) for rm in [2.2, 3.0, 5.0, 10.0] for pd in [0, 45, 90]]
    dr_6a = [(rm * R_cu * math.cos(math.radians(pd)), rm * R_cu * math.sin(math.radians(pd))) for rm, pd in grid_6a]
    res_6a_0 = sol_cu_12.interaction_energies_batch_ja(eps_all0, 0.0, eps_all0, 0.0, dr_6a)
    res_6a_90 = sol_cu_12.interaction_energies_batch_ja(eps_all90, 0.0, eps_all90, 0.0, dr_6a)
    for (rm, pd), (et0, ei0, _), (et90, ei90, _) in zip(grid_6a, res_6a_0, res_6a_90):
        print(f"    {rm:5.1f} {pd:4d} | {et0/eV*1e3:+11.5f} {ei0/eV*1e3:+9.5f} {et0/ei0:6.3f} | {et90/eV*1e3:+12.5f} {ei90/eV*1e3:+9.5f} {et90/ei90:6.3f}")

    # 6b. Chiral directional asymmetry & Asymmetric HAGB midplane polarity
    sol_asy12 = TriMaterialBicrystal(C_gb_cu, C_cu_p, C_cu_asym_m, h=1.2 * R_cu, R=R_cu, nphi=40, nk=64)
    ep_s = sol_cu_12.self_energy(make_eigenstrain(+0.10, 0.05, 0.5 * np.pi), z0=0.0)[0]
    em_s = sol_cu_12.self_energy(make_eigenstrain(-0.10, 0.05, 0.5 * np.pi), z0=0.0)[0]
    ep_a = sol_asy12.self_energy(make_eigenstrain(+0.10, 0.05, 0.5 * np.pi), z0=0.0)[0]
    em_a = sol_asy12.self_energy(make_eigenstrain(-0.10, 0.05, 0.5 * np.pi), z0=0.0)[0]
    assert abs(ep_s - em_s) < 1e-14 * ep_s and abs(ep_a - em_a) > 5e-4 * eV
    dr45 = (3.0 * R_cu / math.sqrt(2.0), 3.0 * R_cu / math.sqrt(2.0))
    eps0_sh = make_eigenstrain(0.10, 0.0, 0.0)
    ec_p, _, _ = sol_cu_12.interaction_energy(eps0_sh, 0.0, eps_sh90, 0.0, dr45)
    ec_m, _, _ = sol_cu_12.interaction_energy(eps0_sh, 0.0, eps_sh90, 0.0, (-dr45[0], -dr45[1]))
    ec_rec, _, _ = sol_cu_12.interaction_energy(eps_sh90, 0.0, eps0_sh, 0.0, (-dr45[0], -dr45[1]))
    assert abs(ec_p - ec_m) > 1e-3 * eV  # genuine chiral directional asymmetry
    assert abs(ec_p - ec_rec) / abs(ec_p) < 1e-7  # while Betti reciprocity holds strictly!
    print(f"  6b. Symmetric Cu Sigma7 midplane polarity: E(+g0)-E(-g0) = {(ep_s-em_s)/eV*1e3:+.2e} meV")
    print(f"      Asymmetric Cu HAGB midplane polarity:  E(+g0)-E(-g0) = {(ep_a-em_a)/eV*1e3:+.4f} meV")
    print(f"      Pure-shear chiral asymmetry (th1=0,th2=90,r=3R@45deg): E(+r)={ec_p/eV*1e3:+.5f}, E(-r)={ec_m/eV*1e3:+.5f}, diff={(ec_p-ec_m)/eV*1e3:+.5f} meV")

    # 6c. 2D hexagonal lattice sum J_Sigma (L_lat = 2.5 R, 18 neighbors within 5.5 R)
    L_lat = 2.5 * R_cu
    shells = []
    for n1 in range(-3, 4):
        for n2 in range(-3, 4):
            if n1 == 0 and n2 == 0:
                continue
            x = L_lat * (n1 + 0.5 * n2)
            y = L_lat * (0.5 * math.sqrt(3.0) * n2)
            if math.hypot(x, y) <= 5.5 * R_cu:
                shells.append((x, y))
    assert len(shells) == 18
    for th_deg, ea_l in [(0, eps_all0), (90, eps_all90)]:
        res_lat = sol_cu_12.interaction_energies_batch_ja(ea_l, 0.0, ea_l, 0.0, shells)
        J_tri = sum(-et for et, _, _ in res_lat)
        J_iso = sum(-ei for _, ei, _ in res_lat)
        print(f"  6c. 2D hex lattice sum (18 nbrs, th={th_deg:2d} deg): J_tri={J_tri/eV*1e3:+.3f} meV ({J_tri/(g0_A*V0_cu)/1e6:.1f} MPa) vs J_iso={J_iso/eV*1e3:+.3f} meV (x{J_tri/J_iso:.3f})")

    # -------------------------------------------------------------------------
    # SUITE 7: Ni Sigma15 (211) Twist & Experimental Ni [344]/[324] HAGB
    # -------------------------------------------------------------------------
    print("\n[SUITE 7] Ni Sigma15 (211) Twist & Experimental Ni [344]/[324] 20-deg HAGB")
    e3_ni = np.array([2, 1, 1], float) / math.sqrt(6.0)
    e1_ni_p = np.array([2, 1, -5], float) / math.sqrt(30.0)
    Q_ni_p = np.vstack([e1_ni_p, np.cross(e3_ni, e1_ni_p), e3_ni])
    e1_ni_m = np.array([-2, 5, -1], float) / math.sqrt(30.0)
    Q_ni_m = np.vstack([e1_ni_m, np.cross(e3_ni, e1_ni_m), e3_ni])
    dis_ni = min_cubic_disorientation(Q_ni_m.T @ Q_ni_p)
    assert abs(dis_ni - math.degrees(math.acos(2.0 / 3.0))) < 1e-10
    C_ni_0K = cubic_C(240.835e9, 150.492e9, 119.354e9)
    C_ni_p = rotate_C(C_ni_0K, Q_ni_p)
    C_ni_m = rotate_C(C_ni_0K, Q_ni_m)
    a0_ni = 0.35200e-9
    b_ni = a0_ni / math.sqrt(2.0)
    R_ni = 2.5 * b_ni
    V0_ni = (2.0 * np.pi / 3.0) * R_ni ** 3
    G_gb_ni = 40.6e9  # 0.5 * G_H(Ni EAM) = 0.5 * 81.27 GPa
    C_gb_ni = isotropic_C(G_gb_ni, 1.0 / 3.0)
    sol_ni = TriMaterialBicrystal(C_gb_ni, C_ni_p, C_ni_m, h=1.0 * R_ni, R=R_ni, nphi=36, nk=56)
    E_ni_0, E_ni_inf, _ = sol_ni.self_energy(eps_all0, z0=0.0)
    E_ni_90, _, _ = sol_ni.self_energy(eps_all90, z0=0.0)
    print(f"  Ni Sigma15 (211) disorientation = {dis_ni:.4f} deg (arccos(2/3))")
    print(f"    E_inf={E_ni_inf/eV:.6f} eV, E(active z, 0deg)={E_ni_0/eV:.6f} eV (x{E_ni_0/E_ni_inf:.4f}), E(inactive y, 90deg)={E_ni_90/eV:.6f} eV ({100*(E_ni_90-E_ni_0)/E_ni_0:+.3f}%)")

    # Experimental Ni [344]/[324] 20-deg random HAGB (Bandla et al. 2026; Ledbetter & Reed 1973 300 K Ni)
    C_ni_exp = cubic_C(253.0e9, 152.0e9, 124.0e9)
    G_H_ni_exp = hill_shear_modulus(253.0e9, 152.0e9, 124.0e9)
    # Build explicit asymmetric HAGB: Grain 1 normal [3,4,4], Grain 2 normal [3,2,4] with in-plane twist giving exact 20.0 deg misorientation
    n1_e = np.array([3, 4, 4], float); n1_e /= np.linalg.norm(n1_e)
    n2_e = np.array([3, 2, 4], float); n2_e /= np.linalg.norm(n2_e)
    u1_e = np.cross(n1_e, n2_e); u1_e /= np.linalg.norm(u1_e)
    Q_exp1 = np.vstack([u1_e, np.cross(n1_e, u1_e), n1_e])
    # Angle between n1_e and n2_e is 16.86 deg; add twist beta about n2_e so total misorientation = 20.00 deg
    c12 = float(np.dot(n1_e, n2_e))
    # tr(R_twist(beta) R_tilt(alpha)) = cos(beta)*(1 + cos(alpha)) + cos(alpha) = 1 + 2*cos(20 deg)
    cos_beta = (1.0 + 2.0 * math.cos(math.radians(20.0)) - c12) / (1.0 + c12)
    beta_tw = math.acos(cos_beta)
    Rz_tw = np.array([[math.cos(beta_tw), -math.sin(beta_tw), 0.0], [math.sin(beta_tw), math.cos(beta_tw), 0.0], [0.0, 0.0, 1.0]])
    Q_exp2 = Rz_tw @ np.vstack([u1_e, np.cross(n2_e, u1_e), n2_e])
    dis_exp = min_cubic_disorientation(Q_exp2.T @ Q_exp1)
    assert abs(dis_exp - 20.0) < 1e-10
    C_gb_ni_exp = isotropic_C(0.5 * G_H_ni_exp, 1.0 / 3.0)
    sol_ni_exp = TriMaterialBicrystal(C_gb_ni_exp, rotate_C(C_ni_exp, Q_exp1), rotate_C(C_ni_exp, Q_exp2), h=1.0 * R_ni, R=R_ni, nphi=32, nk=48)
    E_exp_A_p, _, _ = sol_ni_exp.self_energy(make_eigenstrain(+g0_A, e0_A, 0.0), z0=0.0)
    E_exp_A_m, _, _ = sol_ni_exp.self_energy(make_eigenstrain(-g0_A, e0_A, 0.0), z0=0.0)
    E_exp_B, _, _ = sol_ni_exp.self_energy(make_eigenstrain(g0_B, e0_B, 0.0), z0=0.0)
    print(f"  Exp Ni [344]/[324] HAGB (dis={dis_exp:.2f} deg, G_H={G_H_ni_exp/1e9:.2f} GPa, G_GB={0.5*G_H_ni_exp/1e9:.2f} GPa):")
    print(f"    Set A: E(+g0)={E_exp_A_p/eV:.6f} eV, E(-g0)={E_exp_A_m/eV:.6f} eV (midplane polarity={(E_exp_A_p-E_exp_A_m)/eV*1e3:+.3f} meV); Set B: E={E_exp_B/eV:.4f} eV")

    # -------------------------------------------------------------------------
    # SUITE 8: Multi-Orientation TST Sliding Rates vs All 3 Published Benchmarks
    # -------------------------------------------------------------------------
    print("\n[SUITE 8] Transition-State Rate Predictions vs 3 Published Bicrystal Benchmarks")

    # 8a. Cu Sigma7 (Chen et al. PNAS 2020) — single-orientation AND K=12 multi-orientation 2x2 mobility tensor with C_ij(T) softening!
    E_cu_0_A = sol_q1.self_energy(eps_all0, z0=0.0)[0]
    E_cu_90_A = sol_q1.self_energy(eps_all90, z0=0.0)[0]
    E_cu_0_B = sol_q1.self_energy(make_eigenstrain(g0_B, e0_B, 0.0), z0=0.0)[0]
    E_cu_90_B = sol_q1.self_energy(make_eigenstrain(g0_B, e0_B, 0.5 * np.pi), z0=0.0)[0]
    print(f"  8a. Cu Sigma7 (h=R, G_GB=24 GPa, tau=200 MPa) vs Chen et al. PNAS 2020:")
    print(f"      Set A: E(perp)={E_cu_0_A/eV:.4f} eV, E(par)={E_cu_90_A/eV:.4f} eV (Delta E={(E_cu_90_A-E_cu_0_A)/eV:+.4f} eV)")
    print(f"      Set B: E(perp)={E_cu_0_B/eV:.4f} eV, E(par)={E_cu_90_B/eV:.4f} eV (Delta E={(E_cu_90_B-E_cu_0_B)/eV:+.4f} eV)")
    # Direct Fig. 2B MD data points for M22 (perp [111]) and Table 1 single-mode fit (matches Fig. 2C & 2F) for M33, M23
    md_fig2B_M22 = {600: 0.190, 800: 0.110, 1000: 0.086, 1200: 0.055}  # m s^-1 MPa^-1 (Fig. 2B)
    tau_cu = 200.0e6
    print(f"      Single-orientation (eta=1, 0K moduli) velocity v (m/s) at tau = 200 MPa:")
    print(f"      {'T(K)':>5s} | {'v_MD_perp':>10s} {'v_MD_par':>10s} | {'v_A(0)':>10s} {'v_A(90)':>10s} | {'v_B(90)':>10s} | {'A/MD(0)':>9s} {'B/MD(90)':>10s}")
    for T in [600, 800, 1000, 1200]:
        v_md_p = md_fig2B_M22[T] * 200.0
        M33_fit = (math.exp(25.0) * math.exp(-2.1 * eV / (kB * T))) / T
        v_md_par = M33_fit * 200.0
        vA0 = tst_sliding_velocity(E_cu_0_A, tau_cu, T, R_cu, g0_A, eta=1.0)
        vA90 = tst_sliding_velocity(E_cu_90_A, tau_cu, T, R_cu, g0_A, eta=1.0)
        vB90 = tst_sliding_velocity(E_cu_90_B, tau_cu, T, R_cu, g0_B, eta=1.0)
        print(f"      {T:5d} | {v_md_p:10.3e} {v_md_par:10.3e} | {vA0:10.3e} {vA90:10.3e} | {vB90:10.3e} | {vA0/v_md_p:9.3e} {vB90/v_md_par:10.3e}")

    # Multi-orientation K=12 linear 2x2 mobility tensor M_ab(T) with linear thermal elastic softening from 0K -> 300K Mishin Cu
    def cu_stiff_T(T_K):
        c11 = (169.928 + (161.61 - 169.928) * (T_K / 300.0)) * 1e9
        c12 = (122.651 + (117.14 - 122.651) * (T_K / 300.0)) * 1e9
        c44 = (76.197 + (71.15 - 76.197) * (T_K / 300.0)) * 1e9
        rG = hill_shear_modulus(c11, c12, c44) / hill_shear_modulus(169.928e9, 122.651e9, 76.197e9)
        C_cr = cubic_C(c11, c12, c44)
        return isotropic_C(24.0e9 * rG, 1.0 / 3.0), rotate_C(C_cr, Q_cu_p), rotate_C(C_cr, Q_cu_m), rG

    print("      Multi-orientation (K=12) 2x2 TST mobility tensor M_ab (m s^-1 MPa^-1) with C_ij(T) softening (Set A, eta=1):")
    print(f"      {'T(K)':>5s} {'G/G0':>6s} | {'M11(perp)':>10s} {'M22(par)':>10s} {'M12(off)':>10s} | {'MD_M22(2B)':>10s} {'MD_M33':>10s} {'MD_M23':>10s}")
    K_or = 12
    thetas = np.linspace(0.0, np.pi, K_or, endpoint=False)
    M11_prev = 0.0
    for T in [600, 800, 1000, 1200]:
        Cgb_T, Cp_T, Cm_T, rG = cu_stiff_T(T)
        sol_T = TriMaterialBicrystal(Cgb_T, Cp_T, Cm_T, h=1.0 * R_cu, R=R_cu, nphi=32, nk=48)
        M_ten = np.zeros((2, 2))
        pref_M = (R_cu * g0_A ** 2 * V0_cu / h_P) * 1e6  # exact kB*T cancellation with nu0 = kB*T/h_P!
        for th in thetas:
            Ek = sol_T.self_energy(make_eigenstrain(g0_A, e0_A, th), z0=0.0)[0]
            sv = np.array([math.cos(th), math.sin(th)])
            M_ten += (1.0 / K_or) * pref_M * math.exp(-Ek / (kB * T)) * np.outer(sv, sv)
        assert M_ten[0, 0] > M11_prev  # strictly monotonic increasing in T (cannot be anti-thermal!)
        assert M_ten[1, 1] > M_ten[0, 0]  # wrong anisotropy sign vs MD!
        M11_prev = M_ten[0, 0]
        M33_md = (math.exp(25.0) * math.exp(-2.1 * eV / (kB * T))) / T
        M23_md = (math.exp(15.0) * math.exp(-1.2 * eV / (kB * T))) / T
        print(f"      {T:5d} {rG:6.3f} | {M_ten[0,0]:10.3e} {M_ten[1,1]:10.3e} {M_ten[0,1]:+10.3e} | {md_fig2B_M22[T]:10.3e} {M33_md:10.3e} {M23_md:10.3e}")

    # 8b. Ni Sigma15 (211) twist MD (Song, Yang, Deng arXiv:2212.11462)
    print("\n  8b. Ni Sigma15 (211) twist MD (Song et al. arXiv:2212.11462, tau=7.39 MPa, Set A, eta=1):")
    for T, M_md in [(200, 0.19), (600, 0.055), (800, 0.045), (1000, 0.040)]:
        v_md = M_md * 7.39
        v_tst = tst_sliding_velocity(E_ni_0, 7.39e6, T, R_ni, g0_A, eta=1.0)
        print(f"      T={T:4d} K: v_MD={v_md:.3e} m/s, v_TST={v_tst:.3e} m/s, ratio={v_tst/v_md:.3e}")
    # Stress linearity check at 800 K (tau = 7.39 vs 118.25 MPa)
    M_ni_7 = tst_sliding_velocity(E_ni_0, 7.39e6, 800.0, R_ni, g0_A, eta=1.0) / 7.39
    M_ni_118 = tst_sliding_velocity(E_ni_0, 118.25e6, 800.0, R_ni, g0_A, eta=1.0) / 118.25
    assert M_ni_118 > M_ni_7  # sinh(x)/x strictly increasing in tau
    print(f"      Stress nonlinearity at 800 K: M_TST(118.25 MPa)/M_TST(7.39 MPa) = {M_ni_118/M_ni_7:.3f} (MD ~ 1.0)")

    # 8c. Experimental Ni [344]/[324] 20-deg HAGB micropillars (Bandla et al. arXiv:2604.16026)
    print("\n  8c. Experimental Ni [344]/[324] HAGB micropillars (Bandla et al. arXiv:2604.16026, T=573.15 K):")
    # d=1 um SRS at 300 C (Fig. 2c, sigma ~ 650 MPa -> tau ~ 305 MPa); d=3 um Q_GBS (Fig. 4a/5, sigma ~ 450 MPa -> tau ~ 211 MPa)
    T_exp = 573.15
    for d_lbl, tau_e in [("d=1 um (tau=305 MPa)", 305.0e6), ("d=3 um (tau=211 MPa)", 211.0e6)]:
        Vstar_exp_b3 = (kB * T_exp / (tau_e * 0.034)) / (b_ni ** 3)
        print(f"      {d_lbl}: V*_expt = {Vstar_exp_b3:.1f} b^3 (SRS_expt = 0.034 +- 0.017, Q_GBS = 2.94 +- 0.49 eV)")
        for s_lbl, g0_t, E_t in [("Set A", g0_A, E_exp_A_p), ("Set B", g0_B, E_exp_B)]:
            x_e = tau_e * g0_t * V0_ni / (2.0 * kB * T_exp)
            srs_e = math.tanh(x_e) / x_e
            v_e = tst_sliding_velocity(E_t, tau_e, T_exp, R_ni, g0_t, eta=1.0)
            v_work_b3 = 0.5 * g0_t * V0_ni / (b_ni ** 3)
            assert srs_e > 10.0 * 0.034  # SRS is >10x larger than measured 0.034
            print(f"        {s_lbl}: E_self={E_t/eV:.3f} eV, v/2={v_work_b3:.2f} b^3, x={x_e:.3f}, SRS_TST={srs_e:.3f}, v_TST={v_e:.3e} m/s")

    print("\n" + "=" * 78)
    print(f"ALL 8 VERIFICATION SUITES PASSED IN {time.time() - t0:.2f} s  (EXIT 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
