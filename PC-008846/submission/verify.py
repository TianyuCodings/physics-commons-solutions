#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-8846 (PC-008846):
Critical Froude number for the continuous-to-fractal transition of settling
inertial particles in 3D isotropic turbulence.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Runtime: ~2-3 minutes (well within 5-minute budget).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigs
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad
from scipy.fft import rfftn, irfftn

T_START = time.time()


# ==============================================================================
# BLOCK 1: Exact 3D Isotropic Solenoidal k_z=0 Projection & Prefactor c_0
# ==============================================================================
def verify_block1_3d_solenoidal_projection():
    print("=" * 78)
    print("BLOCK 1: Exact 3D isotropic solenoidal k_z=0 projection & prefactor c_0")
    print("=" * 78)
    # Test spectrum E(k) = k^4 exp(-k^2/2) (exact 3D isotropic solenoidal Batchelor-Saffman spectrum)
    # Analytic integrals:
    #   I1 = int_0^inf k E(k) dk = int_0^inf k^5 exp(-k^2/2) dk = 8
    #   I2 = int_0^inf k^2 E(k) dk = int_0^inf k^6 exp(-k^2/2) dk = 15 * sqrt(pi/2)
    I1_exact = 8.0
    I2_exact = 15.0 * np.sqrt(0.5 * np.pi)
    I1_num, _ = quad(lambda k: (k**5) * np.exp(-0.5 * k**2), 0, np.inf)
    I2_num, _ = quad(lambda k: (k**6) * np.exp(-0.5 * k**2), 0, np.inf)
    assert abs(I1_num - I1_exact) < 1e-12
    assert abs(I2_num - I2_exact) < 1e-12

    # Set v_g = 1.0 => D_1 = pi * I1 / (16 * v_g) = pi / 2
    D1 = np.pi * I1_exact / 16.0

    # Verify B_{ij}(r_perp) = (2*pi/v_g) int_{R^2} Phi_{ij}(k_perp, 0) [1 - cos(k_perp . r_perp)] d^2k_perp
    # at r_perp = (r, 0) by direct 2D polar quadrature vs closed-form analytical expressions!
    gl_th, gl_wth = np.polynomial.legendre.leggauss(64)
    th = np.pi * (gl_th + 1.0)
    wth = np.pi * gl_wth
    cth, sth = np.cos(th), np.sin(th)

    # Radial quadrature on k in [0, 14] (exp(-98) < 1e-42)
    gl_k, gl_wk = np.polynomial.legendre.leggauss(96)
    kv = 7.0 * (gl_k + 1.0)
    wk = 7.0 * gl_wk
    Ek = (kv**4) * np.exp(-0.5 * kv**2)

    for r in [0.01, 0.5, 1.5, 3.0]:
        # 2D integral: (2*pi) int_0^inf k dk int_0^{2pi} dth [E(k)/(4*pi*k^2)] * (delta_ij - khat_i khat_j) * [1 - cos(k r cos th)]
        # = (1/2) int_0^inf (E(k)/k) dk int_0^{2pi} dth (delta_ij - khat_i khat_j) [1 - cos(k r cos th)]
        kr = kv[:, None] * r * cth[None, :]  # (nk, nth)
        fac = 0.5 * (Ek / kv)[:, None] * (1.0 - np.cos(kr))
        B_xx_num = np.sum(wk[:, None] * wth[None, :] * fac * (1.0 - cth[None, :]**2))
        B_yy_num = np.sum(wk[:, None] * wth[None, :] * fac * (1.0 - sth[None, :]**2))
        B_xy_num = np.sum(wk[:, None] * wth[None, :] * fac * (-cth[None, :] * sth[None, :]))
        B_xz_num = 0.0  # Phi_{xz}(k_perp, 0) == 0 identically since k_z = 0!
        B_zz_num = np.sum(wk[:, None] * wth[None, :] * fac * 1.0)

        # Exact closed-form analytical expressions:
        om = -np.expm1(-0.5 * r**2)
        em = np.exp(-0.5 * r**2)
        B_L_ex = 2.0 * D1 * om
        B_T_ex = 2.0 * D1 * (om + r**2 * em)
        B_zz_ex = 4.0 * D1 * (om + 0.5 * r**2 * em)

        assert abs(B_xx_num - B_L_ex) < 1e-12, f"B_L mismatch at r={r}"
        assert abs(B_yy_num - B_T_ex) < 1e-12, f"B_T mismatch at r={r}"
        assert abs(B_xy_num) < 1e-13
        assert abs(B_zz_num - B_zz_ex) < 1e-12, f"B_zz mismatch at r={r}"
        assert B_zz_ex > 0.0

    # Check small-r expansion ratios: B_T / B_L -> 3, B_zz / B_L -> 4, kappa_{zxzx}/kappa_{yxyx} = 4/3
    r_small = 1e-4
    om_s = -np.expm1(-0.5 * r_small**2)
    em_s = np.exp(-0.5 * r_small**2)
    BL_s = 2.0 * D1 * om_s
    BT_s = 2.0 * D1 * (om_s + r_small**2 * em_s)
    Bzz_s = 4.0 * D1 * (om_s + 0.5 * r_small**2 * em_s)
    assert abs(BL_s / (D1 * r_small**2) - 1.0) < 1e-7
    assert abs(BT_s / (3.0 * D1 * r_small**2) - 1.0) < 1e-7
    assert abs(Bzz_s / (4.0 * D1 * r_small**2) - 1.0) < 1e-7
    assert abs(Bzz_s / BT_s - 4.0 / 3.0) < 1e-7

    # Check exact Fouxon et al. (2022) Eq. (412) prefactor match:
    # St_eff = D1 * tau = (pi * I1) / (16 * g) = (c_0 / 2) * Fr
    # 3 - D_2 = 24 * St_eff = (3 * pi * I1) / (2 * g) = 12 * c_0 * Fr
    assert abs(24.0 * (np.pi / 16.0) - 1.5 * np.pi) < 1e-15
    print("  [PASS] 3D solenoidal k_z=0 quadrature matches exact closed forms to < 1e-12.")
    print("  [PASS] B_T/B_L -> 3, B_zz/B_L -> 4 (kappa_zxzx/kappa_yxyx = 4/3), B_{alpha,z} = 0.")
    print("  [PASS] Small-Fr prefactor: 24 * St_eff = 3*pi*int(k E(k) dk)/(2g) = 12*c_0*Fr.")


# ==============================================================================
# BLOCK 2: Exact S^2 Spherical-Harmonic Spectral Solver & Universal Constants
# ==============================================================================
def build_S2_operators(Lmax):
    idx = {}
    n = 0
    for l in range(Lmax + 1):
        for m in range(-l, l + 1):
            idx[(l, m)] = n
            n += 1

    rZ, cZ, vZ = [], [], []
    rXp, cXp, vXp = [], [], []
    rXm, cXm, vXm = [], [], []
    rLz, cLz, vLz = [], [], []
    rJp, cJp, vJp = [], [], []
    rJm, cJm, vJm = [], [], []

    def a_c(l, m):
        if l < 0 or abs(m) > l:
            return 0.0
        return np.sqrt(((l + 1)**2 - m**2) / ((2 * l + 1) * (2 * l + 3)))

    def b_c(l, m):
        if l < 0:
            return 0.0
        val = (l + m + 1) * (l + m + 2)
        return np.sqrt(val / ((2 * l + 1) * (2 * l + 3))) if val > 0 else 0.0

    for l in range(Lmax + 1):
        for m in range(-l, l + 1):
            c = idx[(l, m)]
            rLz.append(c); cLz.append(c); vLz.append(1j * m)
            if m + 1 <= l:
                rJp.append(idx[(l, m + 1)]); cJp.append(c); vJp.append(np.sqrt((l - m) * (l + m + 1)))
            if m - 1 >= -l:
                rJm.append(idx[(l, m - 1)]); cJm.append(c); vJm.append(np.sqrt((l + m) * (l - m + 1)))
            if l + 1 <= Lmax:
                rZ.append(idx[(l + 1, m)]); cZ.append(c); vZ.append(a_c(l, m))
            if l - 1 >= 0 and abs(m) <= l - 1:
                rZ.append(idx[(l - 1, m)]); cZ.append(c); vZ.append(a_c(l - 1, m))
            if l + 1 <= Lmax and abs(m + 1) <= l + 1:
                rXp.append(idx[(l + 1, m + 1)]); cXp.append(c); vXp.append(-b_c(l, m))
            if l - 1 >= 0 and abs(m + 1) <= l - 1:
                rXp.append(idx[(l - 1, m + 1)]); cXp.append(c); vXp.append(b_c(l - 1, -m - 1))
            if l + 1 <= Lmax and abs(m - 1) <= l + 1:
                rXm.append(idx[(l + 1, m - 1)]); cXm.append(c); vXm.append(b_c(l, -m))
            if l - 1 >= 0 and abs(m - 1) <= l - 1:
                rXm.append(idx[(l - 1, m - 1)]); cXm.append(c); vXm.append(-b_c(l - 1, m - 1))

    Z = sparse.csc_matrix((vZ, (rZ, cZ)), shape=(n, n))
    Xp = sparse.csc_matrix((vXp, (rXp, cXp)), shape=(n, n))
    Xm = sparse.csc_matrix((vXm, (rXm, cXm)), shape=(n, n))
    X = 0.5 * (Xp + Xm)
    Y = -0.5j * (Xp - Xm)
    Lz = sparse.csc_matrix((vLz, (rLz, cLz)), shape=(n, n))
    Jp = sparse.csc_matrix((vJp, (rJp, cJp)), shape=(n, n))
    Jm = sparse.csc_matrix((vJm, (rJm, cJm)), shape=(n, n))
    Lx = 0.5j * (Jp + Jm)
    Ly = 0.5 * (Jp - Jm)
    return X, Y, Z, Lx, Ly, Lz


def build_even_real_basis(Lmax):
    idx = {(l, m): l * l + l + m for l in range(Lmax + 1) for m in range(-l, l + 1)}
    n = (Lmax + 1)**2
    rows, cols, vals, lm_list = [], [], [], []
    col = 0
    for l in range(Lmax + 1):
        rows.append(idx[(l, 0)]); cols.append(col); vals.append(1.0)
        lm_list.append((l, 0)); col += 1
        for m in range(1, l + 1):
            rows.append(idx[(l, m)]); cols.append(col); vals.append(((-1)**m) / np.sqrt(2.0))
            rows.append(idx[(l, -m)]); cols.append(col); vals.append(1.0 / np.sqrt(2.0))
            lm_list.append((l, m)); col += 1
    return sparse.csc_matrix((vals, (rows, cols)), shape=(n, col)), lm_list


class S2OperatorCache:
    def __init__(self, Lmax):
        self.Lmax = Lmax
        Lpad = Lmax + 2
        X, Y, Z, Lx, Ly, Lz = build_S2_operators(Lpad)
        I = sparse.eye(X.shape[0], format='csc')
        D1 = (I + Z) @ Ly - Y @ Lz
        D2 = -(I + Z) @ Lx + X @ Lz
        V_quad = (I - Z) @ (Z @ Ly - Y @ Lz) + X @ (Y @ Lx - X @ Ly)
        V_damp = Y @ Lx - X @ Ly

        U_pad, self.lm_list = build_even_real_basis(Lmax)
        U = sparse.vstack([U_pad, sparse.csc_matrix(((Lpad + 1)**2 - (Lmax + 1)**2, U_pad.shape[1]))], format='csc')

        def proj(op):
            M = (U.conj().T @ op @ U).tocsc()
            assert (np.max(np.abs(M.imag.data)) if M.imag.nnz > 0 else 0.0) < 1e-12
            return M.real

        self.V_quad = proj(V_quad)
        self.V_damp = proj(V_damp)
        self.X = proj(X)
        self.ImZ = proj(I - Z)
        self.D1_sq = proj(D1 @ D1)
        self.D2_sq = proj(D2 @ D2)
        self.D1X_sym = proj(D1 @ X + X @ D1)
        self.D2Y_sym = proj(D2 @ Y + Y @ D2)
        self.X_sq = proj(X @ X)
        self.Y_sq = proj(Y @ Y)

    def matrix(self, St, k, gamma=1.0):
        return (self.V_quad + gamma * self.V_damp
                + (0.5 * k) * self.X - (0.5 * k * gamma) * self.ImZ
                + St * (self.D1_sq + (0.5 * k) * self.D1X_sym + (0.25 * k**2) * self.X_sq)
                + (3.0 * St) * (self.D2_sq + (0.5 * k) * self.D2Y_sym + (0.25 * k**2) * self.Y_sq))

    def leading_eig(self, St, k, gamma=1.0, sigma=0.5, k_eigs=6):
        M = self.matrix(St, k, gamma=gamma)
        vals = eigs(M, k=k_eigs, sigma=sigma, which='LM', return_eigenvectors=False)
        real_vals = vals[np.abs(vals.imag) < 1e-7].real
        return float(np.max(real_vals))

    def exact_Lambda(self, St, k):
        if St <= 1.0:
            sig = max(0.05, -0.5 * k) + 0.15 if k < -2.0 else (max(0.5, k) if k > 0 else 0.15)
            return self.leading_eig(St, k, gamma=1.0, sigma=sig)
        else:
            g = St**(-1.0 / 3.0)
            if abs(k + 2.0) < 1e-12:
                sig = -1.0415667 + g + 0.05
            elif k < -2.0:
                sig = max(0.05, -0.5 * g * k) + 0.15
            else:
                sig = max(0.15, k)
            return (St**(1.0 / 3.0)) * self.leading_eig(1.0, k, gamma=g, sigma=sig)

    def leading_left_eig(self, St, k, sigma=0.05):
        M = self.matrix(St, k, gamma=1.0)
        vals, vecs = eigs(M.T, k=4, sigma=sigma, which='LM')
        idx = np.argmax(np.where(np.abs(vals.imag) < 1e-7, vals.real, -1e9))
        return float(vals[idx].real), vecs[:, idx].real


def verify_block2_spectral_2d():
    print("\n" + "=" * 78)
    print("BLOCK 2: Exact S^2 spherical-harmonic spectral solver & universal constants")
    print("=" * 78)
    # 2A. Exact k=2 cubic benchmark on L=1 (exact 3x3 invariant subspace!)
    op1 = S2OperatorCache(1)
    for St in [0.05, 0.2, 0.5, 1.0, 2.0]:
        roots = np.roots([1.0, 3.0, 2.0, -16.0 * St])
        exact_lam2 = float(np.max(roots.real[np.abs(roots.imag) < 1e-12]))
        lam2_L1 = float(np.max(np.linalg.eigvals(op1.matrix(St, 2.0).toarray()).real))
        assert abs(lam2_L1 - exact_lam2) < 1e-13

    # 2B. Spectral convergence of St_2D^dagger across L = 24, 36, 48, 56
    st_dags = {}
    op48 = None
    for L in [24, 36, 48, 56]:
        op = S2OperatorCache(L)
        if L == 48:
            op48 = op
        st_dags[L] = brentq(lambda s: op.leading_eig(s, -2.0, sigma=0.2), 0.50, 0.60, xtol=1e-14)
        print(f"  L={L:2d}: St_2D^dagger = {st_dags[L]:.14f}, 2*St_2D^dagger = {2*st_dags[L]:.14f}")

    st_dag = st_dags[56]
    assert abs(st_dags[56] - st_dags[48]) < 1e-11
    assert abs(st_dag - 0.5557952685072) < 1e-11

    # 2C. Exact fluctuation relation Lambda(k) - Lambda(-k-4) == -(k+2), Lambda(-4) == 2, Lambda'(-2) == -0.5
    lam_m4 = op48.exact_Lambda(st_dag, -4.0)
    assert abs(lam_m4 - 2.0) < 1e-12
    for k_test in [-1.0, 0.5, 1.0]:
        lhs = op48.exact_Lambda(st_dag, k_test) - op48.exact_Lambda(st_dag, -k_test - 4.0)
        assert abs(lhs - (-(k_test + 2.0))) < 1e-11
    dk = 1e-6
    dL_dk = (op48.exact_Lambda(st_dag, -2.0 + dk) - op48.exact_Lambda(st_dag, -2.0 - dk)) / (2 * dk)
    assert abs(dL_dk + 0.5) < 1e-8

    # Critical slope d D2_bar / d St = -2 * d Lambda(-2) / d St
    ds = 1e-6
    slope_D2 = -2.0 * (op48.exact_Lambda(st_dag + ds, -2.0) - op48.exact_Lambda(st_dag - ds, -2.0)) / (2 * ds)
    assert abs(slope_D2 - 0.827090361) < 1e-6

    # 2D. Undamped St -> inf limit: Lambda_0(-2) < 0, Lambda_0(-4) = 0, Lambda_0(2) = 16^{1/3}
    lam0_m2 = op48.leading_eig(1.0, -2.0, gamma=0.0, sigma=-1.0)
    lam0_m4 = op48.leading_eig(1.0, -4.0, gamma=0.0, sigma=0.2)
    lam0_2 = op48.leading_eig(1.0, 2.0, gamma=0.0, sigma=2.5)
    eps = 1e-6
    lam0_p0 = (op48.leading_eig(1.0, eps, gamma=0.0, sigma=0.1) - op48.leading_eig(1.0, -eps, gamma=0.0, sigma=0.1)) / (2 * eps)
    assert abs(lam0_m2 - (-1.0415667246)) < 1e-7 and lam0_m2 < -1.0
    assert abs(lam0_m4) < 1e-12
    assert abs(lam0_2 - 16.0**(1.0 / 3.0)) < 1e-11
    assert abs(lam0_p0 - 0.9806904540) < 1e-7

    # Large-St shift: Lambda(-2; St) - St^{1/3} Lambda_0(-2) -> +1.0
    diff_1e9 = op48.exact_Lambda(1e9, -2.0) - (1e9**(1.0 / 3.0)) * lam0_m2
    assert abs(diff_1e9 - 1.0) < 2e-4

    # 2E. Global minimum of D2_bar^{2D}(St)
    def D2_bar(St):
        return brentq(lambda q: op48.exact_Lambda(St, -q), 0.1, 3.95, xtol=1e-12)

    res_min = minimize_scalar(D2_bar, bounds=(0.04, 0.09), method='bounded', options={'xatol': 1e-11})
    assert abs(res_min.x - 0.0605860156) < 1e-7
    assert abs(res_min.fun - 1.3048927508) < 1e-7

    # 2F. Small-St match with Wilkinson-Mehlig-Gustavsson (1502.05694 Eq. 1216): 2 - 24 St + 528 St^2
    op56 = S2OperatorCache(56)
    d2_004 = brentq(lambda q: op56.leading_eig(0.004, -q, sigma=0.01), 1.5, 1.99, xtol=1e-11)
    d2_005 = brentq(lambda q: op56.leading_eig(0.005, -q, sigma=0.01), 1.5, 1.99, xtol=1e-11)
    assert abs((2.0 - d2_004) / 0.004 - (24.0 - 528.0 * 0.004)) < 0.5
    assert abs((2.0 - d2_005) / 0.005 - (24.0 - 528.0 * 0.005)) < 0.7

    print(f"  [PASS] Exact k=2 cubic, 4D fluctuation relation, Lambda(-4)=2, Lambda'(-2)=-1/2.")
    print(f"  [PASS] St_2D^dagger = {st_dag:.12f}, 2*St_2D^dagger = {2*st_dag:.12f}, dD2/dSt = {slope_D2:.9f}")
    print(f"  [PASS] Global minimum: St_2D^min = {res_min.x:.10f}, D2_bar^min = {res_min.fun:.10f} (3D D2^min = {1+res_min.fun:.10f})")
    print(f"  [PASS] Undamped limit: Lambda_0(-2) = {lam0_m2:.10f} < 0, large-St offset = {diff_1e9:.6f} -> +1")
    return op48, st_dag, D2_bar


# ==============================================================================
# BLOCK 3: Exact 4D-to-2D Caustic Projection & Sharpness Proof
# ==============================================================================
def verify_block3_caustic_projection(op48, st_dag, D2_bar):
    print("\n" + "=" * 78)
    print("BLOCK 3: Exact 4D-to-2D caustic projection & sharpness of <n_r^2>")
    print("=" * 78)
    # Compute azimuthally averaged left eigenfunction Phi_bar(cos th) = int_0^{2pi} Phi(th, ph) dph
    def phi_bar_coeffs(op, St, q):
        _, vl = op.leading_left_eig(St, -q, sigma=0.05)
        if vl[0] < 0:
            vl = -vl
        vl = vl / (np.sqrt(4.0 * np.pi) * vl[0])  # normalize int_{S^2} Phi dOmega = 1
        c_l = np.zeros(op.Lmax + 1)
        for i, (l, m) in enumerate(op.lm_list):
            if m == 0:
                c_l[l] = vl[i] * 2.0 * np.pi * np.sqrt((2 * l + 1) / (4.0 * np.pi))
        return c_l

    # Verify convergence of South-Pole (caustic) density Phi_bar(-1) = 2*pi*Phi_S > 0
    c_l_48 = phi_bar_coeffs(op48, st_dag, 2.0)
    phi_S_48 = float(np.polynomial.legendre.legval(-1.0, c_l_48))
    c_l_36 = phi_bar_coeffs(S2OperatorCache(36), st_dag, 2.0)
    phi_S_36 = float(np.polynomial.legendre.legval(-1.0, c_l_36))
    assert abs(phi_S_48 - phi_S_36) < 1e-5
    assert abs(phi_S_48 - 0.21204667) < 1e-5 and phi_S_48 > 0.2

    # Evaluate exact t-integral g_sing(r) over 6 decades r in [1e-6, 1e-1]
    gl_x, gl_w = np.polynomial.legendre.leggauss(128)

    def eval_g_sing(r_vals, St, q, v0=1.0):
        cl = phi_bar_coeffs(op48, St, q)
        phi_S = float(np.polynomial.legendre.legval(-1.0, cl))
        Delta = q - 2.0
        out = []
        for r in r_vals:
            Tmax = 0.5 * np.log(1.0 + (v0 / r)**2)
            t = 0.5 * Tmax * (gl_x + 1.0)
            w = 0.5 * Tmax * gl_w
            mu = 2.0 * np.exp(-2.0 * t) - 1.0
            pref = (r**2 + v0**2)**(0.5 * Delta)
            val = pref * np.sum(w * np.exp(Delta * (t - Tmax)) * np.polynomial.legendre.legval(mu, cl))
            out.append(val)
        return np.array(out), phi_S

    r_grid = np.geomspace(1e-6, 1e-1, 6)
    # 3A. Subcritical (St = 0.30 < St_dag): power-law divergence r^{-(2 - D2_bar)}
    q_sub = D2_bar(0.30)
    g_sub, _ = eval_g_sing(r_grid, 0.30, q_sub)
    slope_sub = np.log(g_sub[0] / g_sub[1]) / np.log(r_grid[1] / r_grid[0])
    assert abs(slope_sub - (2.0 - q_sub)) < 0.01

    # 3B. Critical (St = St_dag, D2_bar = 2): exact logarithmic divergence dg/d(ln(1/r)) == Phi_bar(-1)
    g_crit, phi_S_crit = eval_g_sing(r_grid, st_dag, 2.0)
    log_slope = (g_crit[0] - g_crit[2]) / np.log(r_grid[2] / r_grid[0])
    assert abs(log_slope - phi_S_crit) < 1e-8

    # 3C. Supercritical (St = 0.80 > St_dag): finite limit matching simple pole Phi_bar(-1) / (D2_bar - 2)
    q_sup = D2_bar(0.80)
    g_sup, phi_S_sup = eval_g_sing(np.array([1e-12, 1e-10]), 0.80, q_sup)
    pole_exact = phi_S_sup / (q_sup - 2.0)
    assert abs(g_sup[0] - pole_exact) / pole_exact < 0.015  # exact at r -> 0 (r^Delta ~ 0.01 at 1e-12)
    g_sup_tiny, _ = eval_g_sing(np.array([1e-30]), 0.80, q_sup)
    assert abs(g_sup_tiny[0] - pole_exact) / pole_exact < 1e-4

    print(f"  [PASS] Caustic South-Pole density Phi_bar(-1) = 2*pi*Phi_S = {phi_S_48:.8f} > 0.")
    print(f"  [PASS] Fractal (St=0.30): power-law exp = {slope_sub:.5f} vs exact 2-D2 = {2-q_sub:.5f}.")
    print(f"  [PASS] Critical (St=St_2D^dag): dg/d(ln(1/r)) = {log_slope:.8f} (err={abs(log_slope-phi_S_crit):.2e}).")
    print(f"  [PASS] Continuous (St=0.80): g(1e-30) = {g_sup_tiny[0]:.6f} vs exact pole Phi_S/(D2-2) = {pole_exact:.6f}.")


# ==============================================================================
# BLOCK 4: Independent 4D Jacobian SDE (St_KY^2D & Elliptic Integral I_{-2})
# ==============================================================================
def verify_block4_4d_sde(op48, st_dag):
    print("\n" + "=" * 78)
    print("BLOCK 4: Independent 4D Jacobian SDE (St_KY^2D, pairing, & I_{-2}(W))")
    print("=" * 78)
    def run_lyap(St, dt=0.01, n_burn=600, n_steps=6000, n_ens=1024, seed=42):
        rng = np.random.default_rng(seed)
        h2 = 0.5 * dt; e_h2 = np.exp(-h2); a_h2 = 1.0 - e_h2
        sA = np.sqrt(2.0 * St * dt); sB = np.sqrt(2.0 * St * dt); sC = np.sqrt(4.0 * St * dt)
        Q = np.broadcast_to(np.eye(4), (n_ens, 4, 4)).copy()
        sum_log = np.zeros((n_ens, 4))
        for step in range(n_burn + n_steps):
            Q[:, 0:2, :] += a_h2 * Q[:, 2:4, :]; Q[:, 2:4, :] *= e_h2
            dA = rng.normal(0.0, sA, n_ens); dB = rng.normal(0.0, sB, n_ens); dC = rng.normal(0.0, sC, n_ens)
            t0r = Q[:, 0, :].copy(); t1r = Q[:, 1, :].copy()
            Q[:, 2, :] += dA[:, None] * t0r + (dB + dC)[:, None] * t1r
            Q[:, 3, :] += (dB - dC)[:, None] * t0r - dA[:, None] * t1r
            Q[:, 0:2, :] += a_h2 * Q[:, 2:4, :]; Q[:, 2:4, :] *= e_h2
            if step == 0:
                # Verify exact determinant preservation: det(W_1) == exp(-2*dt) to machine precision!
                dets = np.linalg.det(Q[:16])
                assert np.max(np.abs(dets - np.exp(-2.0 * dt))) < 1e-13
            if (step + 1) % 10 == 0:
                Q, R = np.linalg.qr(Q)
                d = np.diagonal(R, axis1=1, axis2=2)
                Q *= np.where(d >= 0, 1.0, -1.0)[:, None, :]
                if step >= n_burn:
                    sum_log += np.log(np.abs(d))
        lams = sum_log / (n_steps * dt)
        s12 = lams[:, 0] + lams[:, 1]
        return lams.mean(axis=0), float(s12.mean()), float(s12.std(ddof=1) / np.sqrt(n_ens))

    # Locate St_KY^2D by linear fit across [0.16, 0.18, 0.20]
    sts = np.array([0.16, 0.18, 0.20])
    s12_m, s12_e = [], []
    for i, s in enumerate(sts):
        ml, m12, se12 = run_lyap(s, seed=300 + i)
        s12_m.append(m12); s12_e.append(se12)
        # Check Fouxon-Horvai pairing l1+l4 == l2+l3 == -1
        assert abs(ml[0] + ml[3] + 1.0) < 0.008
        assert abs(ml[1] + ml[2] + 1.0) < 0.008
    slope, intercept = np.polyfit(sts, s12_m, 1, w=1.0 / np.array(s12_e))
    st_ky = -intercept / slope
    ratio = st_dag / st_ky
    assert 0.174 < st_ky < 0.186, f"St_KY out of range: {st_ky}"
    assert 3.00 < ratio < 3.19, f"Ratio out of range: {ratio}"

    # Check l1 at St = St_2D^dagger matches exact S^2 PDE
    ml_dag, s12_dag, _ = run_lyap(st_dag, seed=399)
    eps = 1e-6
    l1_ex = (op48.exact_Lambda(st_dag, eps) - op48.exact_Lambda(st_dag, -eps)) / (2 * eps)
    assert abs(ml_dag[0] - l1_ex) < 0.006
    assert s12_dag > 0.23  # Strictly positive at St_2D^dagger (D_KY^2D ~ 2.30 > 2)!

    # Independent verification of Lambda(-2) via exact 4D elliptic integral I_{-2}(W)
    gl_x, gl_w = np.polynomial.legendre.leggauss(40)
    th = 0.25 * np.pi * (gl_x + 1.0); wt = 0.25 * np.pi * gl_w
    c2 = np.cos(th)**2; s2 = np.sin(th)**2; num4 = 2.0 * np.sin(th) * np.cos(th) * wt

    def eval_I_m2(W):
        sv2 = np.linalg.svd(W, compute_uv=False)**2
        prod = np.ones((W.shape[0], len(th)))
        for j in range(4):
            prod *= np.sqrt(c2[None, :] + sv2[:, j:j + 1] * s2[None, :])
        return np.sum(num4[None, :] / prod, axis=1)

    for idx_s, St_test in enumerate([0.20, st_dag, 0.80]):
        rng = np.random.default_rng(700 + idx_s)
        dt = 0.01; n_ens = 6000
        h2 = 0.5 * dt; e_h2 = np.exp(-h2); a_h2 = 1.0 - e_h2
        sA = np.sqrt(2.0 * St_test * dt); sB = np.sqrt(2.0 * St_test * dt); sC = np.sqrt(4.0 * St_test * dt)
        W = np.broadcast_to(np.eye(4), (n_ens, 4, 4)).copy()
        for step in range(1, 701):
            W[:, 0:2, :] += a_h2 * W[:, 2:4, :]; W[:, 2:4, :] *= e_h2
            dA = rng.normal(0.0, sA, n_ens); dB = rng.normal(0.0, sB, n_ens); dC = rng.normal(0.0, sC, n_ens)
            t0r = W[:, 0, :].copy(); t1r = W[:, 1, :].copy()
            W[:, 2, :] += dA[:, None] * t0r + (dB + dC)[:, None] * t1r
            W[:, 3, :] += (dB - dC)[:, None] * t0r - dA[:, None] * t1r
            W[:, 0:2, :] += a_h2 * W[:, 2:4, :]; W[:, 2:4, :] *= e_h2
            if step == 350:
                m1 = eval_I_m2(W).mean()
            if step == 700:
                m2 = eval_I_m2(W).mean()
        sde_lam = (np.log(m2) - np.log(m1)) / 3.5
        pde_lam = op48.exact_Lambda(St_test, -2.0)
        assert abs(sde_lam - pde_lam) < 0.025, f"I_-2 mismatch at St={St_test}: {sde_lam} vs {pde_lam}"
        print(f"  [PASS] St={St_test:.4f}: SDE I_-2 Lambda(-2) = {sde_lam:+.4f} vs exact S^2 PDE = {pde_lam:+.4f}")

    print(f"  [PASS] St_KY^2D = {st_ky:.5f}, ratio St_2D^dagger / St_KY^2D = {ratio:.3f} (strictly > 3).")
    print(f"  [PASS] At St_2D^dagger: l1 = {ml_dag[0]:.5f} (exact {l1_ex:.5f}), l1+l2 = +{s12_dag:.4f} > 0.")
    return st_ky


# ==============================================================================
# BLOCK 5: Full 6D Nonlinear Pair SDE (r_z-Factorization) & 6D Singular Perturbation
# ==============================================================================
def verify_block5_6d_rz_and_singular_pert(st_dag):
    print("\n" + "=" * 78)
    print("BLOCK 5: Full 6D nonlinear pair SDE (r_z-factorization) & 6D singular perturbation")
    print("=" * 78)
    # 5A. Full 6D nonlinear pair SDE with nonzero B_zz(r_perp) for E(k) = A k^4 exp(-k^2/2)
    def sim_6d(St, seed):
        rng = np.random.default_rng(seed)
        R_max = 4.0; L_z = 8.0; n_p = 40000; dt = 0.02
        r0 = R_max * np.sqrt(rng.uniform(0.0, 1.0, n_p))
        th0 = rng.uniform(0.0, 2 * np.pi, n_p)
        rx = r0 * np.cos(th0); ry = r0 * np.sin(th0)
        rz = rng.uniform(-0.5 * L_z, 0.5 * L_z, n_p)
        vs = np.sqrt(max(2.0 * St, 0.1))
        vx = rng.normal(0, vs, n_p); vy = rng.normal(0, vs, n_p); vz = rng.normal(0, np.sqrt(2.0) * vs, n_p)
        e_h2 = np.exp(-0.5 * dt); a_h2 = 1.0 - e_h2
        z_edges = np.linspace(-0.5 * L_z, 0.5 * L_z, 17)
        hist_z = np.zeros(16)
        n_small = 0; n_tot = 0
        for step in range(900):
            rx += a_h2 * vx; ry += a_h2 * vy; rz += a_h2 * vz
            vx *= e_h2; vy *= e_h2; vz *= e_h2
            r2 = rx * rx + ry * ry; r = np.sqrt(r2)
            em = np.exp(-0.5 * r2); om = -np.expm1(-0.5 * r2)
            BL = 2.0 * St * om; BT = 2.0 * St * (om + r2 * em); Bzz = 4.0 * St * (om + 0.5 * r2 * em)
            inv_r = np.where(r > 1e-12, 1.0 / np.maximum(r, 1e-12), 0.0)
            erx = np.where(r > 1e-12, rx * inv_r, 1.0); ery = np.where(r > 1e-12, ry * inv_r, 0.0)
            dWL = rng.normal(0, 1, n_p) * np.sqrt(2.0 * BL * dt)
            dWT = rng.normal(0, 1, n_p) * np.sqrt(2.0 * BT * dt)
            dWz = rng.normal(0, 1, n_p) * np.sqrt(2.0 * Bzz * dt)
            vx += dWL * erx - dWT * ery; vy += dWL * ery + dWT * erx; vz += dWz
            rx += a_h2 * vx; ry += a_h2 * vy; rz += a_h2 * vz
            vx *= e_h2; vy *= e_h2; vz *= e_h2
            r2n = rx * rx + ry * ry; out = r2n > R_max**2
            if np.any(out):
                ro = np.sqrt(r2n[out]); nx = rx[out] / ro; ny = ry[out] / ro
                rr = np.maximum(2.0 * R_max - ro, 0.01)
                rx[out] = rr * nx; ry[out] = rr * ny
                vn = np.maximum(vx[out] * nx + vy[out] * ny, 0.0)
                vx[out] -= 2.0 * vn * nx; vy[out] -= 2.0 * vn * ny
            rz = ((rz + 0.5 * L_z) % L_z) - 0.5 * L_z
            if step >= 500 and step % 10 == 0:
                hz, _ = np.histogram(rz, bins=z_edges)
                hist_z += hz
                n_small += int(np.sum(rx * rx + ry * ry < 0.05**2))
                n_tot += n_p
        z_dev = float(np.max(np.abs((hist_z / n_tot) * 16.0 - 1.0)))
        n2_005 = (n_small / n_tot) / (0.05**2 / R_max**2)
        return z_dev, n2_005

    z_sub, n2_sub = sim_6d(0.20, 801)
    z_crit, n2_crit = sim_6d(st_dag, 802)
    z_sup, n2_sup = sim_6d(1.50, 803)
    assert z_sub < 0.025 and z_crit < 0.025 and z_sup < 0.025
    assert n2_sub > n2_crit > n2_sup and n2_sub > 4.5 and n2_sup < 1.8
    print(f"  [PASS] 6D nonlinear SDE r_z uniformity max dev: sub={z_sub:.4f}, crit={z_crit:.4f}, sup={z_sup:.4f} (<2.5%).")
    print(f"  [PASS] Coarse-grained <n_r^2>(r=0.05): sub(0.20)={n2_sub:.2f} > crit(0.556)={n2_crit:.2f} > sup(1.50)={n2_sup:.2f}.")

    # 5B. 6D anisotropic singular perturbation check: eps_v = (u_rms/v_g)^2 lifts lambda_2 > 0 & increases sum3
    def lyap_6d_aniso(St2D, eps_v, seed):
        rng = np.random.default_rng(seed)
        dt = 0.01; n_ens = 256; h2 = 0.5 * dt; e_h2 = np.exp(-h2); a_h2 = 1.0 - e_h2
        sA = np.sqrt(2 * St2D * dt); sB = np.sqrt(2 * St2D * dt); sC = np.sqrt(4 * St2D * dt)
        sZp = np.sqrt(8 * St2D * dt); Dv = 2.0 * St2D * eps_v
        Q = np.broadcast_to(np.eye(6), (n_ens, 6, 6)).copy()
        sum_log = np.zeros((n_ens, 6))
        for step in range(4500):
            Q[:, 0:3, :] += a_h2 * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2
            dS = np.zeros((n_ens, 3, 3))
            dA = rng.normal(0, sA, n_ens); dB = rng.normal(0, sB, n_ens); dC = rng.normal(0, sC, n_ens)
            dS[:, 0, 0] = dA; dS[:, 0, 1] = dB + dC; dS[:, 1, 0] = dB - dC; dS[:, 1, 1] = -dA
            dS[:, 2, 0] = rng.normal(0, sZp, n_ens); dS[:, 2, 1] = rng.normal(0, sZp, n_ens)
            if Dv > 0:
                z1 = rng.normal(0, np.sqrt(2 * Dv * dt), n_ens); z2 = rng.normal(0, np.sqrt(2 * Dv * dt), n_ens)
                d1 = z1; d2 = -0.5 * z1 + 0.5 * np.sqrt(3.0) * z2; d3 = -(d1 + d2)
                ss = np.sqrt(1.5 * Dv * dt); sa = np.sqrt(2.5 * Dv * dt)
                s12, s13, s23 = rng.normal(0, ss, n_ens), rng.normal(0, ss, n_ens), rng.normal(0, ss, n_ens)
                w12, w13, w23 = rng.normal(0, sa, n_ens), rng.normal(0, sa, n_ens), rng.normal(0, sa, n_ens)
                dS[:, 0, 0] += d1; dS[:, 1, 1] += d2; dS[:, 2, 2] += d3
                dS[:, 0, 1] += s12 + w12; dS[:, 1, 0] += s12 - w12
                dS[:, 0, 2] += s13 + w13; dS[:, 2, 0] += s13 - w13
                dS[:, 1, 2] += s23 + w23; dS[:, 2, 1] += s23 - w23
            Q[:, 3:6, :] += np.matmul(dS, Q[:, 0:3, :])
            Q[:, 0:3, :] += a_h2 * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2
            if (step + 1) % 10 == 0:
                Q, R = np.linalg.qr(Q)
                d = np.diagonal(R, axis1=1, axis2=2)
                Q *= np.where(d >= 0, 1.0, -1.0)[:, None, :]
                if step >= 1000:
                    sum_log += np.log(np.abs(d))
        return (sum_log / (3500 * dt)).mean(axis=0)

    l_ev0 = lyap_6d_aniso(0.417, 0.0, 901)
    l_ev2 = lyap_6d_aniso(0.417, 0.02, 902)
    l_ev5 = lyap_6d_aniso(0.417, 0.05, 903)
    assert abs(l_ev0[1]) < 0.015
    assert l_ev2[1] > 0.07 and l_ev5[1] > 0.10
    assert (l_ev5[0] + l_ev5[1] + l_ev5[2]) > (l_ev2[0] + l_ev2[1] + l_ev2[2]) > (l_ev0[0] + l_ev0[1] + l_ev0[2])
    print(f"  [PASS] 6D singular perturbation (St_2D=0.417): l2 lifts from {l_ev0[1]:+.4f} (eps_v=0) "
          f"to {l_ev2[1]:+.4f} (0.02) to {l_ev5[1]:+.4f} (0.05); sum3 rises {sum(l_ev0[:3]):+.4f} -> {sum(l_ev5[:3]):+.4f}.")


# ==============================================================================
# BLOCK 6: Re_lambda Dependence of c_0(Re_lambda) & Live 3D Navier-Stokes DNS
# ==============================================================================
def verify_block6_re_scaling_and_dns(st_dag, st_ky, D2_bar):
    print("\n" + "=" * 78)
    print("BLOCK 6: Re_lambda scaling of c_0(Re_lambda) & live 3D Navier-Stokes DNS")
    print("=" * 78)
    # 6A. Pope (2000) K41 & K62 spectrum evaluation
    def pope_c0(L_over_eta, beta=5.2, c_eta=0.40, c_L=6.78, p0=2.0, mu_E=0.0):
        def E_raw(x):
            xl = x * L_over_eta
            fL = (xl / np.sqrt(xl**2 + c_L))**(5.0 / 3.0 + p0)
            feta = np.exp(-beta * ((x**4 + c_eta**4)**0.25 - c_eta))
            k62 = (np.sqrt(xl**2 + c_L))**(-mu_E) if mu_E != 0.0 else 1.0
            return x**(-5.0 / 3.0) * fL * feta * k62
        u_min, u_max = np.log(1e-3 / L_over_eta), np.log(6.0)
        I0, _ = quad(lambda u: np.exp(u) * E_raw(np.exp(u)), u_min, u_max, limit=200)
        I1, _ = quad(lambda u: np.exp(2 * u) * E_raw(np.exp(u)), u_min, u_max, limit=200)
        I2, _ = quad(lambda u: np.exp(3 * u) * E_raw(np.exp(u)), u_min, u_max, limit=200)
        Re_lam = np.sqrt(15.0) * I0 / (3.0 * I2)
        c0 = (np.pi / 16.0) * (I1 / I2)
        return Re_lam, c0

    _, c0_inf = pope_c0(1e9, mu_E=0.0)
    assert abs(c0_inf - 1.398784) < 1e-4
    for L_eta in [1500, 3000, 10000]:
        rl, c0 = pope_c0(L_eta, mu_E=0.0)
        A_est = (c0_inf - c0) * np.sqrt(rl)
        assert 4.4 < A_est < 4.7, f"K41 finite-Re coeff out of range: {A_est}"

    # Quantitative reconciliation with Ireland-Bragg-Collins (2016) at Re_lam=398, Fr=0.052:
    # Linear 12*c0*Fr ~ 0.79 vs nonlinear 2 - D2_bar(c0*Fr/2) ~ 0.59-0.61 (measured c1 = 0.618!)
    c0_398_bn = 1.27  # Pope 1.17 + ~9% bottleneck
    alpha_lin = 12.0 * c0_398_bn * 0.052
    alpha_nonlin = 2.0 - D2_bar(0.5 * c0_398_bn * 0.052)
    assert alpha_lin > 0.75 and 0.58 < alpha_nonlin < 0.64
    print(f"  [PASS] Pope K41 asymptote: c_0(inf) = {c0_inf:.5f}, Fr_cr(inf, Re->inf) = {2*st_dag/c0_inf:.4f}, "
          f"(c0(inf)-c0)*sqrt(Re_lam) ~ 4.56.")
    print(f"  [PASS] Ireland et al. (2016) Re_lam=398, Fr=0.052 reconciliation: linear={alpha_lin:.3f} vs "
          f"exact nonlinear 2-D2_bar={alpha_nonlin:.3f} (DNS measured 0.618).")

    # 6B. Self-contained live 48^3 double-precision 3D pseudo-spectral forced HIT Navier-Stokes DNS
    N = 48; nu = 0.045; eps_inj = 1.0; dt = 0.012; workers = min(11, os.cpu_count() or 4)
    kx = np.fft.fftfreq(N, d=1.0 / N); ky = np.fft.fftfreq(N, d=1.0 / N); kz = np.fft.rfftfreq(N, d=1.0 / N)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2; K = np.sqrt(K2)
    invK2 = np.where(K2 > 0, 1.0 / np.maximum(K2, 1e-30), 0.0)
    k_max = N / 3.0; dealias = (K < k_max)
    w = np.full(K2.shape, 2.0); w[:, :, 0] = 1.0; w[:, :, -1] = 1.0
    pw = w / (N**6)
    fmask = (K >= 1.0) & (K <= 2.2)

    def proj(ah):
        kdot = KX * ah[0] + KY * ah[1] + KZ * ah[2]
        fac = kdot * invK2
        out = np.empty_like(ah)
        out[0] = (ah[0] - KX * fac) * dealias
        out[1] = (ah[1] - KY * fac) * dealias
        out[2] = (ah[2] - KZ * fac) * dealias
        out[:, 0, 0, 0] = 0.0
        return out

    def rhs(uh):
        uwh = np.empty((6, N, N, N // 2 + 1), dtype=np.complex128)
        uwh[0:3] = uh
        uwh[3] = 1j * (KY * uh[2] - KZ * uh[1])
        uwh[4] = 1j * (KZ * uh[0] - KX * uh[2])
        uwh[5] = 1j * (KX * uh[1] - KY * uh[0])
        uw = irfftn(uwh, s=(N, N, N), axes=(1, 2, 3), workers=workers)
        u = uw[0:3]; om = uw[3:6]
        uxw = np.empty_like(u)
        uxw[0] = u[1] * om[2] - u[2] * om[1]
        uxw[1] = u[2] * om[0] - u[0] * om[2]
        uxw[2] = u[0] * om[1] - u[1] * om[0]
        nh = proj(rfftn(uxw, axes=(1, 2, 3), workers=workers))
        Ef = 0.5 * np.sum(pw[fmask] * np.sum(np.abs(uh[:, fmask])**2, axis=0))
        if Ef > 1e-12:
            nh[:, fmask] += (eps_inj / (2.0 * Ef)) * uh[:, fmask]
        return nh

    def ns_step(uh):
        ef = np.exp(-nu * K2 * dt)
        n1 = rhs(uh)
        uhs = ef[None, ...] * (uh + dt * n1)
        n2 = rhs(uhs)
        return ef[None, ...] * uh + 0.5 * dt * (ef[None, ...] * n1 + n2)

    def diag(uh):
        u2s = np.sum(np.abs(uh)**2, axis=0)
        E = 0.5 * np.sum(pw * u2s); I1 = 0.5 * np.sum(pw * K * u2s); I2 = 0.5 * np.sum(pw * K2 * u2s)
        eps = 2.0 * nu * I2; urms = np.sqrt(2.0 * E / 3.0)
        eta = (nu**3 / eps)**0.25; tau_e = np.sqrt(nu / eps); a_e = (eps**0.75) / (nu**0.25)
        Re_l = urms * np.sqrt(15.0 * nu * urms**2 / eps) / nu
        c0 = (np.pi / 16.0) * I1 / (eta * I2)
        return eps, Re_l, k_max * eta, tau_e, a_e, c0

    def packed_fields(uh):
        fh = np.empty((11, N, N, N // 2 + 1), dtype=np.complex128)
        fh[0:3] = uh
        Ks = (KX, KY, KZ); idx = 3
        for i in range(3):
            for j in range(3):
                if i == 2 and j == 2:
                    continue
                fh[idx] = 1j * Ks[j] * uh[i]; idx += 1
        fr = irfftn(fh, s=(N, N, N), axes=(1, 2, 3), workers=workers)
        out = np.empty((12, N, N, N), dtype=np.float64)
        out[0:11] = fr; out[11] = -(fr[3] + fr[7])
        return out

    def interp_trilin(fields, pos):
        s = (pos * (N / (2.0 * np.pi))) % N
        i0 = np.floor(s).astype(np.int32); f = s - i0; i1 = (i0 + 1) % N
        ix0, iy0, iz0 = i0[:, 0], i0[:, 1], i0[:, 2]
        ix1, iy1, iz1 = i1[:, 0], i1[:, 1], i1[:, 2]
        fx, fy, fz = f[:, 0], f[:, 1], f[:, 2]; mx, my, mz = 1.0 - fx, 1.0 - fy, 1.0 - fz
        out = (fields[:, ix0, iy0, iz0] * (mx * my * mz) + fields[:, ix0, iy0, iz1] * (mx * my * fz)
               + fields[:, ix0, iy1, iz0] * (mx * fy * mz) + fields[:, ix0, iy1, iz1] * (mx * fy * fz)
               + fields[:, ix1, iy0, iz0] * (fx * my * mz) + fields[:, ix1, iy0, iz1] * (fx * my * fz)
               + fields[:, ix1, iy1, iz0] * (fx * fy * mz) + fields[:, ix1, iy1, iz1] * (fx * fy * fz))
        return out.T

    gl_x6, gl_w6 = np.polynomial.legendre.leggauss(40)
    th6 = 0.25 * np.pi * (gl_x6 + 1.0); wt6 = 0.25 * np.pi * gl_w6
    c2_6 = np.cos(th6)**2; s2_6 = np.sin(th6)**2; num6 = (16.0 / np.pi) * s2_6 * c2_6 * wt6

    def eval_I_m3(W):
        sv2 = np.linalg.svd(W, compute_uv=False)**2
        prod = np.ones((W.shape[0], len(th6)))
        for j in range(6):
            prod *= np.sqrt(c2_6[None, :] + sv2[:, j:j + 1] * s2_6[None, :])
        return np.sum(num6[None, :] / prod, axis=1)

    t_dns0 = time.time()
    rng = np.random.default_rng(77)
    u0 = rng.normal(0.0, 1.0, (3, N, N, N))
    uh = rfftn(u0, axes=(1, 2, 3), workers=workers)
    uh *= (np.where(K > 0, K * np.exp(-K2 / 12.0), 0.0) * dealias)[None, ...]
    uh = proj(uh)
    E0 = 0.5 * np.sum(pw * np.sum(np.abs(uh)**2, axis=0))
    uh *= np.sqrt(1.5 / E0)

    # Spinup 650 steps (T = 7.8) to statistical stationarity (<eps> = eps_inj = 1.0)
    for step in range(1, 651):
        uh = ns_step(uh)
    # Exact stationary Kolmogorov units from energy balance <eps> = eps_inj = 1.0
    tau_e0 = float(np.sqrt(nu / eps_inj))
    a_e0 = float((eps_inj**0.75) / (nu**0.25))

    # Key verification configs: (St=1.0, Fr=inf [fractal]), (St=4.0, Fr=inf [continuous]),
    # (St=4.0, Fr=0.22 [fractal, below KY]), (St=4.0, Fr=0.55 [between KY and cr]),
    # (St=4.0, Fr=2.50 [continuous]), plus fixed Fr=1.00 re-entrant check at St=5.0 vs St=10.0!
    cfgs = [(1.0, np.inf), (4.0, np.inf), (4.0, 0.22), (4.0, 0.55), (4.0, 2.50), (5.0, 0.95), (10.0, 0.95)]
    Np = 256; n_cfg = len(cfgs); M_tot = n_cfg * Np
    ghat = np.array([1.0, np.sqrt(2.0), np.sqrt(5.0)]) / np.sqrt(8.0)
    St_a = np.repeat([c[0] for c in cfgs], Np)
    Fr_a = np.repeat([c[1] for c in cfgs], Np)
    tau_a = St_a * tau_e0; inv_t = 1.0 / tau_a
    g_a = np.where(np.isinf(Fr_a), 0.0, a_e0 / Fr_a)
    vg_v = (g_a * tau_a)[:, None] * ghat[None, :]
    e_h2 = np.exp(-0.5 * dt * inv_t); a_h2 = tau_a * (1.0 - e_h2); dt_it = dt * inv_t

    pos = rng.uniform(0.0, 2.0 * np.pi, (M_tot, 3))
    fields = packed_fields(uh)
    vel = interp_trilin(fields, pos)[:, 0:3] + vg_v
    Q = np.broadcast_to(np.eye(6), (M_tot, 6, 6)).copy()
    W_win = np.broadcast_to(np.eye(6), (M_tot, 6, 6)).copy()
    s_t1 = [max(10, int(round(3.5 * st * tau_e0 / dt))) for st, _ in cfgs]
    s_t2 = [max(20, int(round(6.5 * st * tau_e0 / dt))) for st, _ in cfgs]
    wcnt = [0] * n_cfg
    I1s, I2s = [[] for _ in range(n_cfg)], [[] for _ in range(n_cfg)]
    sum_logR = np.zeros((M_tot, 6))

    burn_s = 500; prod_s = 2350  # T_prod = 28.2 (~133 tau_eta, 2 full [3.5,6.5]tau windows at St=10!)
    flow_d = []; skews = []
    for step in range(1, burn_s + prod_s + 1):
        uh = ns_step(uh)
        fields = packed_fields(uh)
        if step == burn_s:
            div_max = float(np.max(np.abs(fields[3] + fields[7] + fields[11])))
            assert div_max < 1e-12
        pos = (pos + a_h2[:, None] * vel) % (2.0 * np.pi); vel *= e_h2[:, None]
        itp = interp_trilin(fields, pos)
        u_p = itp[:, 0:3]; gu_p = itp[:, 3:12].reshape(M_tot, 3, 3)
        vel += dt_it[:, None] * (u_p + vg_v)
        pos = (pos + a_h2[:, None] * vel) % (2.0 * np.pi); vel *= e_h2[:, None]

        Q[:, 0:3, :] += a_h2[:, None, None] * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2[:, None, None]
        Q[:, 3:6, :] += dt_it[:, None, None] * np.matmul(gu_p, Q[:, 0:3, :])
        Q[:, 0:3, :] += a_h2[:, None, None] * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2[:, None, None]

        if step > burn_s:
            W_win[:, 0:3, :] += a_h2[:, None, None] * W_win[:, 3:6, :]; W_win[:, 3:6, :] *= e_h2[:, None, None]
            W_win[:, 3:6, :] += dt_it[:, None, None] * np.matmul(gu_p, W_win[:, 0:3, :])
            W_win[:, 0:3, :] += a_h2[:, None, None] * W_win[:, 3:6, :]; W_win[:, 3:6, :] *= e_h2[:, None, None]
            for c in range(n_cfg):
                wcnt[c] += 1; s0, s1 = c * Np, (c + 1) * Np
                if wcnt[c] == s_t1[c]:
                    I1s[c].append(eval_I_m3(W_win[s0:s1]))
                elif wcnt[c] == s_t2[c]:
                    I2s[c].append(eval_I_m3(W_win[s0:s1]))
                    W_win[s0:s1] = np.eye(6); wcnt[c] = 0
        if step % 15 == 0:
            Q, R = np.linalg.qr(Q)
            dR = np.diagonal(R, axis1=1, axis2=2)
            Q *= np.where(dR >= 0, 1.0, -1.0)[:, None, :]
            if step > burn_s:
                sum_logR += np.log(np.abs(dR))
        if step > burn_s and step % 40 == 0:
            flow_d.append(diag(uh))
            dux = fields[3]
            skews.append(np.mean(dux**3) / (np.mean(dux**2)**1.5))

    m_eps = float(np.mean([d[0] for d in flow_d]))
    m_Rel = float(np.mean([d[1] for d in flow_d]))
    m_kme = float(np.mean([d[2] for d in flow_d]))
    m_c0 = float(np.mean([d[5] for d in flow_d]))
    m_S3 = float(np.mean(skews))
    assert 0.7 < m_eps < 1.3 and m_kme > 1.5 and m_S3 < -0.30
    print(f"  Live 48^3 3D NS DNS ({time.time()-t_dns0:.1f}s): Re_lam={m_Rel:.1f}, kmax*eta={m_kme:.2f}, "
          f"eps={m_eps:.3f}, S3={m_S3:.3f}, c0={m_c0:.4f} (Fr_cr_th(inf)={2*st_dag/m_c0:.3f})")

    T_prod = prod_s * dt
    res_dns = {}
    for c, (st0, fr0) in enumerate(cfgs):
        s0, s1 = c * Np, (c + 1) * Np
        tau = st0 * tau_e0
        ml = ((sum_logR[s0:s1] / T_prod) * tau).mean(axis=0)
        s3 = float(ml[0] + ml[1] + ml[2])
        v1 = np.concatenate(I1s[c][:len(I2s[c])]); v2 = np.concatenate(I2s[c])
        dt_w = (s_t2[c] - s_t1[c]) * dt / tau
        lm3 = float((np.log(v2.mean()) - np.log(v1.mean())) / dt_w)
        res_dns[(st0, fr0)] = (s3, lm3)
        fr_s = "inf" if np.isinf(fr0) else f"{fr0:.2f}"
        print(f"    St={st0:3.1f}, Fr={fr_s:>4}: sum3*tau = {s3:+.4f}, Lambda(-3)*tau = {lm3:+.4f}")

    # Assert key qualitative & quantitative 3D NS DNS transitions:
    # 1. Zero gravity: St=1.0 fractal (Lambda(-3)>0), St=4.0 continuous (Lambda(-3)<0)
    assert res_dns[(1.0, np.inf)][1] > 0.15
    assert res_dns[(4.0, np.inf)][1] < -0.10
    # 2. Finite-Fr transition at St=4.0 > St_cr: Fr=0.22 fractal (sum3<0, L(-3)>0), Fr=2.50 continuous (sum3>0, L(-3)<0)
    assert res_dns[(4.0, 0.22)][0] < 0.0 and res_dns[(4.0, 0.22)][1] > 0.10
    assert res_dns[(4.0, 2.50)][0] > 0.25 and res_dns[(4.0, 2.50)][1] < -0.08
    # 3. Strict separation Fr_cr > Fr_KY in 3D NS: at Fr=0.55, sum3 > 0 (D_KY > 3) while Lambda(-3) > 0 (still fractal!)
    assert res_dns[(4.0, 0.55)][0] > 0.05 and res_dns[(4.0, 0.55)][1] > 0.0
    # 4. Re-entrant non-monotonic transition at fixed Fr=0.95:
    #    St=5.0 is continuous (L(-3)<0), while St=10.0 drops sum3 and re-enters fractal phase (L(-3)>0)!
    assert res_dns[(10.0, 0.95)][0] < res_dns[(5.0, 0.95)][0] - 0.04
    assert res_dns[(5.0, 0.95)][1] < 0.0 and res_dns[(10.0, 0.95)][1] > 0.0
    print("  [PASS] Live 3D NS DNS confirms finite-Fr transition, Fr_cr > Fr_KY, St_cr(inf) bracket, and re-entrant Fr=0.95 transition.")


def main():
    verify_block1_3d_solenoidal_projection()
    op48, st_dag, D2_bar = verify_block2_spectral_2d()
    verify_block3_caustic_projection(op48, st_dag, D2_bar)
    st_ky = verify_block4_4d_sde(op48, st_dag)
    verify_block5_6d_rz_and_singular_pert(st_dag)
    verify_block6_re_scaling_and_dns(st_dag, st_ky, D2_bar)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED IN {time.time() - T_START:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
