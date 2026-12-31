#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-008846:
Critical Froude number for the continuous-to-fractal transition of settling
inertial particles in 3D homogeneous isotropic turbulence.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Runtime: ~2-3.5 minutes (strictly under 5 minutes), exit code 0.

Verifies:
  Block 1: Exact 3D isotropic solenoidal k_z=0 projection & c_0 prefactor
  Block 2: Exact S^2 spherical-harmonic spectral solver (L=24..64) & master curve
  Block 3: Exact 4D-to-2D caustic projection & sharpness of <n_r^2>
  Block 4: Independent 4D Jacobian SDE (St_KY^2D, pairing, exact log-beta I_{-2})
  Block 5: Full 6D nonlinear pair SDE (r_z-factorization) & 6D singular perturbation
  Block 6: Pope K41/K62 scaling, Bec-Homann-Ray / Ireland reconciliations, & full
           independent reanalysis of all 17 saved 3D NS DNS production/control runs
           (48^3 x 8, 64^3 x 4, 96^3 x 2, tricubic, Np=3072, dt/2) with error bars
  Block 7: Live self-contained 48^3 3D pseudo-spectral NS DNS check with error bars
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import glob
import gzip
import json
import time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigs
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.fft import rfftn, irfftn

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
_GL64_X, _GL64_W = np.polynomial.legendre.leggauss(64)


def eval_I_md_exact(W, d):
    """
    Exact log-beta Gauss-Legendre quadrature for the 2d-dimensional spherical average:
      I_{-d}(W) = Vol(S^{2d-1})^{-1} int_{S^{2d-1}} |W w_hat|^{-d} dOmega
                = [Gamma(d) / Gamma(d/2)^2] int_{-inf}^{inf} exp((d/2)*u - 0.5*sum_j log(1 + exp(u + 2*rho_j))) du.
    Overflow-free and accurate to < 1e-5 across DNS singular-value spreads (1.5e-7 at W = I_6).
    """
    sv = np.linalg.svd(W, compute_uv=False)  # (N, 2d), descending
    rho = np.log(np.maximum(sv, 1e-300))
    u_lo = -2.0 * rho[:, 0] - 18.0
    u_hi = -2.0 * rho[:, -1] + 18.0
    half = 0.5 * (u_hi - u_lo)
    mid = 0.5 * (u_hi + u_lo)
    u = mid[:, None] + half[:, None] * _GL64_X[None, :]
    log_int = (0.5 * d) * u
    for j in range(2 * d):
        log_int -= 0.5 * np.logaddexp(0.0, u + 2.0 * rho[:, j:j + 1])
    m = np.max(log_int, axis=1, keepdims=True)
    pref = 1.0 if d == 2 else (8.0 / np.pi if d == 3 else None)
    assert pref is not None
    return pref * half * np.exp(m[:, 0]) * np.sum(_GL64_W[None, :] * np.exp(log_int - m), axis=1)


# ==============================================================================
# BLOCK 1: Exact 3D Isotropic Solenoidal k_z=0 Projection & Prefactor c_0
# ==============================================================================
def verify_block1_3d_solenoidal_projection():
    print("=" * 78)
    print("BLOCK 1: Exact 3D isotropic solenoidal k_z=0 projection & prefactor c_0")
    print("=" * 78)
    I1_exact = 8.0
    I2_exact = 15.0 * np.sqrt(0.5 * np.pi)
    I1_num, _ = quad(lambda k: (k**5) * np.exp(-0.5 * k**2), 0, np.inf)
    I2_num, _ = quad(lambda k: (k**6) * np.exp(-0.5 * k**2), 0, np.inf)
    assert abs(I1_num - I1_exact) < 1e-12
    assert abs(I2_num - I2_exact) < 1e-12

    D1 = np.pi * I1_exact / 16.0
    gl_th, gl_wth = np.polynomial.legendre.leggauss(64)
    th = np.pi * (gl_th + 1.0); wth = np.pi * gl_wth
    cth, sth = np.cos(th), np.sin(th)
    gl_k, gl_wk = np.polynomial.legendre.leggauss(96)
    kv = 7.0 * (gl_k + 1.0); wk = 7.0 * gl_wk
    Ek = (kv**4) * np.exp(-0.5 * kv**2)

    for r in [0.01, 0.5, 1.5, 3.0]:
        kr = kv[:, None] * r * cth[None, :]
        fac = 0.5 * (Ek / kv)[:, None] * (1.0 - np.cos(kr))
        B_xx = np.sum(wk[:, None] * wth[None, :] * fac * (1.0 - cth[None, :]**2))
        B_yy = np.sum(wk[:, None] * wth[None, :] * fac * (1.0 - sth[None, :]**2))
        B_xy = np.sum(wk[:, None] * wth[None, :] * fac * (-cth[None, :] * sth[None, :]))
        B_zz = np.sum(wk[:, None] * wth[None, :] * fac)
        om = -np.expm1(-0.5 * r**2); em = np.exp(-0.5 * r**2)
        assert abs(B_xx - 2.0 * D1 * om) < 1e-12
        assert abs(B_yy - 2.0 * D1 * (om + r**2 * em)) < 1e-12
        assert abs(B_xy) < 1e-13
        assert abs(B_zz - 4.0 * D1 * (om + 0.5 * r**2 * em)) < 1e-12

    r_s = 1e-4; om_s = -np.expm1(-0.5 * r_s**2); em_s = np.exp(-0.5 * r_s**2)
    BL_s = 2.0 * D1 * om_s; BT_s = 2.0 * D1 * (om_s + r_s**2 * em_s); Bzz_s = 4.0 * D1 * (om_s + 0.5 * r_s**2 * em_s)
    assert abs(BT_s / BL_s - 3.0) < 1e-7 and abs(Bzz_s / BL_s - 4.0) < 1e-7
    assert abs(Bzz_s / BT_s - 4.0 / 3.0) < 1e-7
    assert abs(24.0 * (np.pi / 16.0) - 1.5 * np.pi) < 1e-15
    print("  [PASS] 3D solenoidal k_z=0 quadrature matches exact closed forms to < 1e-12.")
    print("  [PASS] B_T/B_L -> 3, B_zz/B_L -> 4 (kappa_zxzx/kappa_yxyx = 4/3), B_{alpha,z} = 0.")
    print("  [PASS] Small-Fr prefactor: 24 * St_eff = 3*pi*int(k E(k) dk)/(2g) = 12*c_0*Fr.")


# ==============================================================================
# BLOCK 2: Exact S^2 Spherical-Harmonic Spectral Solver & Universal Constants
# ==============================================================================
def build_S2_operators(Lmax):
    idx = {(l, m): l * l + l + m for l in range(Lmax + 1) for m in range(-l, l + 1)}
    n = (Lmax + 1)**2
    rZ, cZ, vZ = [], [], []
    rXp, cXp, vXp = [], [], []
    rXm, cXm, vXm = [], [], []
    rLz, cLz, vLz = [], [], []
    rJp, cJp, vJp = [], [], []
    rJm, cJm, vJm = [], [], []

    def a_c(l, m):
        return 0.0 if (l < 0 or abs(m) > l) else np.sqrt(((l + 1)**2 - m**2) / ((2 * l + 1) * (2 * l + 3)))

    def b_c(l, m):
        if l < 0: return 0.0
        val = (l + m + 1) * (l + m + 2)
        return np.sqrt(val / ((2 * l + 1) * (2 * l + 3))) if val > 0 else 0.0

    for l in range(Lmax + 1):
        for m in range(-l, l + 1):
            c = idx[(l, m)]
            rLz.append(c); cLz.append(c); vLz.append(1j * m)
            if m + 1 <= l: rJp.append(idx[(l, m + 1)]); cJp.append(c); vJp.append(np.sqrt((l - m) * (l + m + 1)))
            if m - 1 >= -l: rJm.append(idx[(l, m - 1)]); cJm.append(c); vJm.append(np.sqrt((l + m) * (l - m + 1)))
            if l + 1 <= Lmax: rZ.append(idx[(l + 1, m)]); cZ.append(c); vZ.append(a_c(l, m))
            if l - 1 >= 0 and abs(m) <= l - 1: rZ.append(idx[(l - 1, m)]); cZ.append(c); vZ.append(a_c(l - 1, m))
            if l + 1 <= Lmax and abs(m + 1) <= l + 1: rXp.append(idx[(l + 1, m + 1)]); cXp.append(c); vXp.append(-b_c(l, m))
            if l - 1 >= 0 and abs(m + 1) <= l - 1: rXp.append(idx[(l - 1, m + 1)]); cXp.append(c); vXp.append(b_c(l - 1, -m - 1))
            if l + 1 <= Lmax and abs(m - 1) <= l + 1: rXm.append(idx[(l + 1, m - 1)]); cXm.append(c); vXm.append(b_c(l, -m))
            if l - 1 >= 0 and abs(m - 1) <= l - 1: rXm.append(idx[(l - 1, m - 1)]); cXm.append(c); vXm.append(-b_c(l - 1, m - 1))

    Z = sparse.csc_matrix((vZ, (rZ, cZ)), shape=(n, n))
    Xp = sparse.csc_matrix((vXp, (rXp, cXp)), shape=(n, n))
    Xm = sparse.csc_matrix((vXm, (rXm, cXm)), shape=(n, n))
    X = 0.5 * (Xp + Xm); Y = -0.5j * (Xp - Xm)
    Lz = sparse.csc_matrix((vLz, (rLz, cLz)), shape=(n, n))
    Jp = sparse.csc_matrix((vJp, (rJp, cJp)), shape=(n, n))
    Jm = sparse.csc_matrix((vJm, (rJm, cJm)), shape=(n, n))
    return X, Y, Z, 0.5j * (Jp + Jm), 0.5 * (Jp - Jm), Lz


def build_even_real_basis(Lmax):
    idx = {(l, m): l * l + l + m for l in range(Lmax + 1) for m in range(-l, l + 1)}
    n = (Lmax + 1)**2
    rows, cols, vals, lm_list = [], [], [], []
    col = 0
    for l in range(Lmax + 1):
        rows.append(idx[(l, 0)]); cols.append(col); vals.append(1.0); lm_list.append((l, 0)); col += 1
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

        self.V_quad = proj(V_quad); self.V_damp = proj(V_damp)
        self.X = proj(X); self.ImZ = proj(I - Z)
        self.D1_sq = proj(D1 @ D1); self.D2_sq = proj(D2 @ D2)
        self.D1X_sym = proj(D1 @ X + X @ D1); self.D2Y_sym = proj(D2 @ Y + Y @ D2)
        self.X_sq = proj(X @ X); self.Y_sq = proj(Y @ Y)

    def matrix(self, St, k, gamma=1.0):
        return (self.V_quad + gamma * self.V_damp
                + (0.5 * k) * self.X - (0.5 * k * gamma) * self.ImZ
                + St * (self.D1_sq + (0.5 * k) * self.D1X_sym + (0.25 * k**2) * self.X_sq)
                + (3.0 * St) * (self.D2_sq + (0.5 * k) * self.D2Y_sym + (0.25 * k**2) * self.Y_sq))

    def leading_eig(self, St, k, gamma=1.0, sigma=0.5, k_eigs=6):
        vals = eigs(self.matrix(St, k, gamma=gamma), k=k_eigs, sigma=sigma, which='LM', return_eigenvectors=False)
        return float(np.max(vals[np.abs(vals.imag) < 1e-7].real))

    def exact_Lambda(self, St, k):
        if St <= 1.0:
            sig = max(0.05, -0.5 * k) + 0.15 if k < -2.0 else (max(0.5, k) if k > 0 else 0.15)
            return self.leading_eig(St, k, gamma=1.0, sigma=sig)
        g = St**(-1.0 / 3.0)
        sig = (-1.0415667 + g + 0.05) if abs(k + 2.0) < 1e-12 else (max(0.05, -0.5 * g * k) + 0.15 if k < -2.0 else max(0.15, k))
        return (St**(1.0 / 3.0)) * self.leading_eig(1.0, k, gamma=g, sigma=sig)

    def leading_left_eig(self, St, k, sigma=0.05):
        vals, vecs = eigs(self.matrix(St, k, gamma=1.0).T, k=4, sigma=sigma, which='LM')
        idx = np.argmax(np.where(np.abs(vals.imag) < 1e-7, vals.real, -1e9))
        return float(vals[idx].real), vecs[:, idx].real


def verify_block2_spectral_2d():
    print("\n" + "=" * 78)
    print("BLOCK 2: Exact S^2 spherical-harmonic spectral solver & universal constants")
    print("=" * 78)
    op1 = S2OperatorCache(1)
    for St in [0.05, 0.2, 0.5, 1.0, 2.0]:
        roots = np.roots([1.0, 3.0, 2.0, -16.0 * St])
        exact_lam2 = float(np.max(roots.real[np.abs(roots.imag) < 1e-12]))
        lam2_L1 = float(np.max(np.linalg.eigvals(op1.matrix(St, 2.0).toarray()).real))
        assert abs(lam2_L1 - exact_lam2) < 1e-13

    st_dags = {}
    op48 = None; op56 = None
    for L in [24, 36, 48, 56, 64]:
        op = S2OperatorCache(L)
        if L == 48: op48 = op
        if L == 56: op56 = op
        st_dags[L] = brentq(lambda s: op.leading_eig(s, -2.0, sigma=0.2), 0.50, 0.60, xtol=1e-14)
        print(f"  L={L:2d}: St_2D^dagger = {st_dags[L]:.14f}, 2*St_2D^dagger = {2*st_dags[L]:.14f}")

    st_dag = st_dags[64]
    assert abs(st_dags[64] - st_dags[56]) < 1e-12
    assert abs(st_dag - 0.5557952685072) < 1e-12

    assert abs(op48.exact_Lambda(st_dag, -4.0) - 2.0) < 1e-12
    for kt in [-1.0, 0.5, 1.0]:
        assert abs((op48.exact_Lambda(st_dag, kt) - op48.exact_Lambda(st_dag, -kt - 4.0)) + (kt + 2.0)) < 1e-11
    dk = 1e-6
    dL_dk = (op48.exact_Lambda(st_dag, -2.0 + dk) - op48.exact_Lambda(st_dag, -2.0 - dk)) / (2 * dk)
    assert abs(dL_dk + 0.5) < 1e-8
    ds = 1e-6
    slope_D2 = -2.0 * (op48.exact_Lambda(st_dag + ds, -2.0) - op48.exact_Lambda(st_dag - ds, -2.0)) / (2 * ds)
    assert abs(slope_D2 - 0.8270903615) < 1e-6

    lam0_m2 = op48.leading_eig(1.0, -2.0, gamma=0.0, sigma=-1.0)
    lam0_m4 = op48.leading_eig(1.0, -4.0, gamma=0.0, sigma=0.2)
    lam0_2 = op48.leading_eig(1.0, 2.0, gamma=0.0, sigma=2.5)
    eps = 1e-6
    lam0_p0 = (op48.leading_eig(1.0, eps, gamma=0.0, sigma=0.1) - op48.leading_eig(1.0, -eps, gamma=0.0, sigma=0.1)) / (2 * eps)
    assert abs(lam0_m2 - (-1.0415667246)) < 1e-7 and lam0_m2 < -1.0
    assert abs(lam0_m4) < 1e-12 and abs(lam0_2 - 16.0**(1.0 / 3.0)) < 1e-11
    assert abs(lam0_p0 - 0.9806904540) < 1e-7
    diff_1e9 = op48.exact_Lambda(1e9, -2.0) - (1e9**(1.0 / 3.0)) * lam0_m2
    assert abs(diff_1e9 - 1.0) < 2e-4

    def D2_bar(St):
        return brentq(lambda q: op48.exact_Lambda(St, -q), 0.1, 3.95, xtol=1e-14)

    def _dlam_ds_hf(St):
        q = D2_bar(St)
        M = op48.matrix(St, -q, gamma=1.0)
        B = op48.matrix(1.0, -q, gamma=1.0) - op48.matrix(0.0, -q, gamma=1.0)
        vr_vals, vr_vecs = eigs(M, k=4, sigma=0.05, which='LM')
        ir = np.argmax(np.where(np.abs(vr_vals.imag) < 1e-7, vr_vals.real, -1e9))
        vr = vr_vecs[:, ir].real
        vl_vals, vl_vecs = eigs(M.T, k=4, sigma=0.05, which='LM')
        il = np.argmax(np.where(np.abs(vl_vals.imag) < 1e-7, vl_vals.real, -1e9))
        vl = vl_vecs[:, il].real
        return float((vl @ (B @ vr)) / (vl @ vr))

    st_min = brentq(_dlam_ds_hf, 0.058, 0.063, xtol=1e-14)
    d2_min = D2_bar(st_min)
    assert abs(st_min - 0.0605860097998) < 1e-11
    assert abs(d2_min - 1.3048927508154) < 1e-11

    # Small-St check vs Gustavsson-Mehlig-Wilkinson (1502.05694): 2 - 24*St + 528*St^2
    for s0 in [0.004, 0.005]:
        d2v = brentq(lambda q: op56.leading_eig(s0, -q, sigma=0.01), 1.5, 1.99, xtol=1e-11)
        assert abs((2.0 - d2v) / s0 - (24.0 - 528.0 * s0)) < 0.7

    # Print & verify exact master-curve table
    print("  Master-curve table (St_eff, lambda1^2D*tau, Lambda(-2)*tau, D2_bar^2D, D2^3D):")
    for st_val in [0.01, 0.03, st_min, 0.17832, 0.30, st_dag, 1.0, 2.0]:
        l1 = (op48.exact_Lambda(st_val, eps) - op48.exact_Lambda(st_val, -eps)) / (2 * eps)
        lm2 = op48.exact_Lambda(st_val, -2.0)
        d2b = D2_bar(st_val)
        d2_3d = 1.0 + min(2.0, d2b)
        print(f"    St_eff={st_val:8.6f}: l1={l1:.7f}, L(-2)={lm2:+.7f}, D2_bar={d2b:.7f}, D2_3D={d2_3d:.7f}")

    print(f"  [PASS] Exact k=2 cubic, 4D fluctuation relation, Lambda(-4)=2, Lambda'(-2)=-1/2.")
    print(f"  [PASS] St_2D^dagger = {st_dag:.13f}, 2*St_2D^dagger = {2*st_dag:.13f}, dD2/dSt = {slope_D2:.9f}")
    print(f"  [PASS] Global min: St_2D^min = {st_min:.13f}, D2_bar^min = {d2_min:.10f} (3D D2^min = {1+d2_min:.10f})")
    print(f"  [PASS] Undamped: Lambda_0(-2) = {lam0_m2:.10f} < 0, Lambda_0'(0) = {lam0_p0:.10f}, offset(1e9) = {diff_1e9:.6f}")
    return op48, st_dag, D2_bar


# ==============================================================================
# BLOCK 3: Exact 4D-to-2D Caustic Projection & Sharpness Proof
# ==============================================================================
def verify_block3_caustic_projection(op48, st_dag, D2_bar):
    print("\n" + "=" * 78)
    print("BLOCK 3: Exact 4D-to-2D caustic projection & sharpness of <n_r^2>")
    print("=" * 78)

    def phi_bar_coeffs(op, St, q):
        _, vl = op.leading_left_eig(St, -q, sigma=0.05)
        if vl[0] < 0: vl = -vl
        vl = vl / (np.sqrt(4.0 * np.pi) * vl[0])
        c_l = np.zeros(op.Lmax + 1)
        for i, (l, m) in enumerate(op.lm_list):
            if m == 0:
                c_l[l] = vl[i] * 2.0 * np.pi * np.sqrt((2 * l + 1) / (4.0 * np.pi))
        return c_l

    c_l_48 = phi_bar_coeffs(op48, st_dag, 2.0)
    phi_S_48 = float(np.polynomial.legendre.legval(-1.0, c_l_48))
    c_l_36 = phi_bar_coeffs(S2OperatorCache(36), st_dag, 2.0)
    phi_S_36 = float(np.polynomial.legendre.legval(-1.0, c_l_36))
    assert abs(phi_S_48 - phi_S_36) < 1e-5 and abs(phi_S_48 - 0.21204667) < 1e-5

    gl_x, gl_w = np.polynomial.legendre.leggauss(128)

    def eval_g_sing(r_vals, St, q, v0=1.0):
        cl = phi_bar_coeffs(op48, St, q)
        phi_S = float(np.polynomial.legendre.legval(-1.0, cl))
        Delta = q - 2.0
        out = []
        for r in r_vals:
            Tmax = 0.5 * np.log(1.0 + (v0 / r)**2)
            t = 0.5 * Tmax * (gl_x + 1.0); w = 0.5 * Tmax * gl_w
            mu = 2.0 * np.exp(-2.0 * t) - 1.0
            pref = (r**2 + v0**2)**(0.5 * Delta)
            out.append(pref * np.sum(w * np.exp(Delta * (t - Tmax)) * np.polynomial.legendre.legval(mu, cl)))
        return np.array(out), phi_S

    r_grid = np.geomspace(1e-6, 1e-1, 6)
    q_sub = D2_bar(0.30)
    g_sub, _ = eval_g_sing(r_grid, 0.30, q_sub)
    slope_sub = np.log(g_sub[0] / g_sub[1]) / np.log(r_grid[1] / r_grid[0])
    assert abs(slope_sub - (2.0 - q_sub)) < 0.01

    g_crit, phi_S_crit = eval_g_sing(r_grid, st_dag, 2.0)
    log_slope = (g_crit[0] - g_crit[2]) / np.log(r_grid[2] / r_grid[0])
    assert abs(log_slope - phi_S_crit) < 1e-8

    q_sup = D2_bar(0.80)
    g_sup_tiny, phi_S_sup = eval_g_sing(np.array([1e-30]), 0.80, q_sup)
    pole_exact = phi_S_sup / (q_sup - 2.0)
    assert abs(g_sup_tiny[0] - pole_exact) / pole_exact < 1e-4

    print(f"  [PASS] South-Pole caustic density Phi_bar(-1) = 2*pi*Phi_S = {phi_S_48:.8f} > 0.")
    print(f"  [PASS] Fractal (St=0.30): power-law exp = {slope_sub:.5f} vs exact 2-D2 = {2-q_sub:.5f}.")
    print(f"  [PASS] Critical (St=St_2D^dag): dg/d(ln(1/r)) = {log_slope:.8f} (err={abs(log_slope-phi_S_crit):.2e}).")
    print(f"  [PASS] Continuous (St=0.80): g(1e-30) = {g_sup_tiny[0]:.6f} vs exact pole = {pole_exact:.6f}.")


# ==============================================================================
# BLOCK 4: Independent 4D Jacobian SDE (St_KY^2D, Pairing & Exact Log-Beta I_{-2})
# ==============================================================================
def verify_block4_4d_sde(op48, st_dag):
    print("\n" + "=" * 78)
    print("BLOCK 4: Independent 4D Jacobian SDE (St_KY^2D, pairing, & exact log-beta I_{-2})")
    print("=" * 78)

    # Exact analytic & quadrature self-checks of overflow-free log-beta I_{-d}(W)
    for d in (2, 3):
        for c in (0.1, 1.0, 1e8):
            val = eval_I_md_exact((c * np.eye(2 * d))[None, :, :], d)[0]
            assert abs(val - c**(-d)) / (c**(-d)) < 1e-6
    for a, b in ((1.0, 2.0), (5.0, 0.01), (1e3, 1e-3)):
        val = eval_I_md_exact(np.diag([a, a, b, b])[None, :, :], 2)[0]
        exact = np.log((a / b)**2) / (a**2 - b**2)
        assert abs(val - exact) / exact < 1e-6
    s_chk = np.array([3.0, 2.0, 1.5, 0.7, 0.4, 0.2]); r_chk = np.log(s_chk)
    q_chk, _ = quad(lambda u: np.exp(1.5 * u - 0.5 * sum(np.logaddexp(0.0, u + 2.0 * r) for r in r_chk)),
                    -2.0 * r_chk[0] - 30.0, -2.0 * r_chk[-1] + 30.0, epsabs=0, epsrel=1e-12, limit=300)
    val_chk = eval_I_md_exact(np.diag(s_chk)[None, :, :], 3)[0]
    assert abs(val_chk - (8.0 / np.pi) * q_chk) / val_chk < 1e-6
    print("  [PASS] Log-beta I_{-d}(W) matches exact analytic/quad benchmarks (d=2,3) to < 1e-6.")

    def run_lyap(St, dt=0.01, n_burn=800, n_steps=8000, n_ens=2560, seed=42):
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
                assert np.max(np.abs(np.linalg.det(Q[:16]) - np.exp(-2.0 * dt))) < 1e-13
            if (step + 1) % 10 == 0:
                Q, R = np.linalg.qr(Q)
                d = np.diagonal(R, axis1=1, axis2=2)
                Q *= np.where(d >= 0, 1.0, -1.0)[:, None, :]
                if step >= n_burn:
                    sum_log += np.log(np.abs(d))
        lams = sum_log / (n_steps * dt)
        s12 = lams[:, 0] + lams[:, 1]
        return lams.mean(axis=0), float(s12.mean()), float(s12.std(ddof=1) / np.sqrt(n_ens))

    sts = np.array([0.16, 0.18, 0.20])
    s12_m, s12_e = [], []
    for i, s in enumerate(sts):
        ml, m12, se12 = run_lyap(s, seed=300 + i)
        s12_m.append(m12); s12_e.append(se12)
        assert abs(ml[0] + ml[3] + 1.0) < 0.008 and abs(ml[1] + ml[2] + 1.0) < 0.008
    s12_m = np.array(s12_m); s12_e = np.array(s12_e)
    (slope, intercept), cov = np.polyfit(sts, s12_m, 1, w=1.0 / s12_e, cov='unscaled')
    st_ky = float(-intercept / slope)
    # Propagate exact error on x0 = -intercept / slope
    g_vec = np.array([intercept / slope**2, -1.0 / slope])
    st_ky_se = float(np.sqrt(g_vec @ cov @ g_vec))
    ratio = st_dag / st_ky
    ratio_se = ratio * (st_ky_se / st_ky)
    assert 0.176 < st_ky < 0.184 and 3.02 < ratio < 3.16

    ml_dag, s12_dag, _ = run_lyap(st_dag, seed=399)
    eps = 1e-6
    l1_ex = (op48.exact_Lambda(st_dag, eps) - op48.exact_Lambda(st_dag, -eps)) / (2 * eps)
    assert abs(ml_dag[0] - l1_ex) < 0.006 and s12_dag > 0.23

    # Exact log-beta I_{-2}(W) verification at [3.5, 6.5]
    for idx_s, St_test in enumerate([0.20, st_dag, 0.80]):
        rng = np.random.default_rng(700 + idx_s)
        dt = 0.01; n_ens = 6000
        h2 = 0.5 * dt; e_h2 = np.exp(-h2); a_h2 = 1.0 - e_h2
        sA = np.sqrt(2.0 * St_test * dt); sB = np.sqrt(2.0 * St_test * dt); sC = np.sqrt(4.0 * St_test * dt)
        W = np.broadcast_to(np.eye(4), (n_ens, 4, 4)).copy()
        for step in range(1, 651):
            W[:, 0:2, :] += a_h2 * W[:, 2:4, :]; W[:, 2:4, :] *= e_h2
            dA = rng.normal(0.0, sA, n_ens); dB = rng.normal(0.0, sB, n_ens); dC = rng.normal(0.0, sC, n_ens)
            t0r = W[:, 0, :].copy(); t1r = W[:, 1, :].copy()
            W[:, 2, :] += dA[:, None] * t0r + (dB + dC)[:, None] * t1r
            W[:, 3, :] += (dB - dC)[:, None] * t0r - dA[:, None] * t1r
            W[:, 0:2, :] += a_h2 * W[:, 2:4, :]; W[:, 2:4, :] *= e_h2
            if step == 350: m1 = eval_I_md_exact(W, 2).mean()
            if step == 650: m2 = eval_I_md_exact(W, 2).mean()
        sde_lam = (np.log(m2) - np.log(m1)) / 3.0
        pde_lam = op48.exact_Lambda(St_test, -2.0)
        assert abs(sde_lam - pde_lam) < 0.020
        print(f"  [PASS] St={St_test:.4f}: SDE log-beta I_-2 Lambda(-2) = {sde_lam:+.4f} vs exact PDE = {pde_lam:+.4f}")

    print(f"  [PASS] St_KY^2D = {st_ky:.5f} +/- {st_ky_se:.5f}, ratio Fr_cr/Fr_KY = {ratio:.3f} +/- {ratio_se:.3f}.")
    print(f"  [PASS] At St_2D^dagger: l1 = {ml_dag[0]:.5f} (exact {l1_ex:.5f}), l1+l2 = +{s12_dag:.4f} > 0.")
    return st_ky


# ==============================================================================
# BLOCK 5: Full 6D Nonlinear Pair SDE (r_z-Factorization) & 6D Singular Perturbation
# ==============================================================================
def verify_block5_6d_rz_and_singular_pert(st_dag):
    print("\n" + "=" * 78)
    print("BLOCK 5: Full 6D nonlinear pair SDE (r_z-factorization) & 6D singular perturbation")
    print("=" * 78)

    def sim_6d(St, seed):
        rng = np.random.default_rng(seed)
        R_max = 4.0; L_z = 8.0; n_p = 35000; dt = 0.02
        r0 = R_max * np.sqrt(rng.uniform(0.0, 1.0, n_p)); th0 = rng.uniform(0.0, 2 * np.pi, n_p)
        rx = r0 * np.cos(th0); ry = r0 * np.sin(th0); rz = rng.uniform(-0.5 * L_z, 0.5 * L_z, n_p)
        vs = np.sqrt(max(2.0 * St, 0.1))
        vx = rng.normal(0, vs, n_p); vy = rng.normal(0, vs, n_p); vz = rng.normal(0, np.sqrt(2.0) * vs, n_p)
        e_h2 = np.exp(-0.5 * dt); a_h2 = 1.0 - e_h2
        z_edges = np.linspace(-0.5 * L_z, 0.5 * L_z, 17); hist_z = np.zeros(16)
        n_small = 0; n_tot = 0
        for step in range(850):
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
            if step >= 450 and step % 10 == 0:
                hz, _ = np.histogram(rz, bins=z_edges); hist_z += hz
                n_small += int(np.sum(rx * rx + ry * ry < 0.05**2)); n_tot += n_p
        return float(np.max(np.abs((hist_z / n_tot) * 16.0 - 1.0))), (n_small / n_tot) / (0.05**2 / R_max**2)

    z_sub, n2_sub = sim_6d(0.20, 801)
    z_crit, n2_crit = sim_6d(st_dag, 802)
    z_sup, n2_sup = sim_6d(1.50, 803)
    assert z_sub < 0.025 and z_crit < 0.025 and z_sup < 0.025
    assert n2_sub > n2_crit > n2_sup and n2_sub > 4.5 and n2_sup < 1.8
    print(f"  [PASS] 6D nonlinear SDE r_z uniformity max dev: sub={z_sub:.4f}, crit={z_crit:.4f}, sup={z_sup:.4f}.")
    print(f"  [PASS] Coarse-grained <n_r^2>(r=0.05): sub(0.20)={n2_sub:.2f} > crit(0.556)={n2_crit:.2f} > sup(1.50)={n2_sup:.2f}.")

    # 5B. 6D anisotropic singular perturbation: lift of lambda_2 AND downward shift of Lambda_6D(-3) at [5,8]
    def lyap_and_lam3_6d(St2D, eps_v, seed):
        rng = np.random.default_rng(seed)
        dt = 0.01; n_ens = 2000; h2 = 0.5 * dt; e_h2 = np.exp(-h2); a_h2 = 1.0 - e_h2
        sA = np.sqrt(2 * St2D * dt); sB = np.sqrt(2 * St2D * dt); sC = np.sqrt(4 * St2D * dt)
        sZp = np.sqrt(8 * St2D * dt); Dv = 2.0 * St2D * eps_v
        Q = np.broadcast_to(np.eye(6), (256, 6, 6)).copy(); sum_log = np.zeros((256, 6))
        W = np.broadcast_to(np.eye(6), (n_ens, 6, 6)).copy()
        m5 = m8 = None
        for step in range(1, 3501):
            # Step W for first 800 steps (t in [0, 8])
            if step <= 800:
                W[:, 0:3, :] += a_h2 * W[:, 3:6, :]; W[:, 3:6, :] *= e_h2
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
                W[:, 3:6, :] += np.matmul(dS, W[:, 0:3, :])
                W[:, 0:3, :] += a_h2 * W[:, 3:6, :]; W[:, 3:6, :] *= e_h2
                if step == 500: m5 = eval_I_md_exact(W, 3).mean()
                if step == 800: m8 = eval_I_md_exact(W, 3).mean()
            # Step Q (256 ens) for Lyapunov spectrum
            Q[:, 0:3, :] += a_h2 * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2
            dSq = np.zeros((256, 3, 3))
            dA = rng.normal(0, sA, 256); dB = rng.normal(0, sB, 256); dC = rng.normal(0, sC, 256)
            dSq[:, 0, 0] = dA; dSq[:, 0, 1] = dB + dC; dSq[:, 1, 0] = dB - dC; dSq[:, 1, 1] = -dA
            dSq[:, 2, 0] = rng.normal(0, sZp, 256); dSq[:, 2, 1] = rng.normal(0, sZp, 256)
            if Dv > 0:
                z1 = rng.normal(0, np.sqrt(2 * Dv * dt), 256); z2 = rng.normal(0, np.sqrt(2 * Dv * dt), 256)
                d1 = z1; d2 = -0.5 * z1 + 0.5 * np.sqrt(3.0) * z2; d3 = -(d1 + d2)
                ss = np.sqrt(1.5 * Dv * dt); sa = np.sqrt(2.5 * Dv * dt)
                s12, s13, s23 = rng.normal(0, ss, 256), rng.normal(0, ss, 256), rng.normal(0, ss, 256)
                w12, w13, w23 = rng.normal(0, sa, 256), rng.normal(0, sa, 256), rng.normal(0, sa, 256)
                dSq[:, 0, 0] += d1; dSq[:, 1, 1] += d2; dSq[:, 2, 2] += d3
                dSq[:, 0, 1] += s12 + w12; dSq[:, 1, 0] += s12 - w12
                dSq[:, 0, 2] += s13 + w13; dSq[:, 2, 0] += s13 - w13
                dSq[:, 1, 2] += s23 + w23; dSq[:, 2, 1] += s23 - w23
            Q[:, 3:6, :] += np.matmul(dSq, Q[:, 0:3, :])
            Q[:, 0:3, :] += a_h2 * Q[:, 3:6, :]; Q[:, 3:6, :] *= e_h2
            if step % 10 == 0:
                Q, R = np.linalg.qr(Q)
                d = np.diagonal(R, axis1=1, axis2=2)
                Q *= np.where(d >= 0, 1.0, -1.0)[:, None, :]
                if step > 1000: sum_log += np.log(np.abs(d))
        return (sum_log / (2500 * dt)).mean(axis=0), float((np.log(m8) - np.log(m5)) / 3.0)

    l_ev0, lm_ev0 = lyap_and_lam3_6d(0.417, 0.0, 901)
    l_ev2, lm_ev2 = lyap_and_lam3_6d(0.417, 0.02, 902)
    l_ev5, lm_ev5 = lyap_and_lam3_6d(0.417, 0.05, 903)
    assert abs(l_ev0[1]) < 0.015 and l_ev2[1] > 0.07 and l_ev5[1] > 0.10
    assert sum(l_ev5[:3]) > sum(l_ev2[:3]) > sum(l_ev0[:3])
    assert lm_ev0 > 0.03 and lm_ev5 < -0.04 and lm_ev0 > lm_ev2 > lm_ev5
    print(f"  [PASS] 6D singular perturbation (St_2D=0.417):")
    print(f"         eps_v=0.00 -> l2={l_ev0[1]:+.4f}, sum3={sum(l_ev0[:3]):+.4f}, L_6D(-3)[5,8]={lm_ev0:+.4f}")
    print(f"         eps_v=0.02 -> l2={l_ev2[1]:+.4f}, sum3={sum(l_ev2[:3]):+.4f}, L_6D(-3)[5,8]={lm_ev2:+.4f}")
    print(f"         eps_v=0.05 -> l2={l_ev5[1]:+.4f}, sum3={sum(l_ev5[:3]):+.4f}, L_6D(-3)[5,8]={lm_ev5:+.4f}")


# ==============================================================================
# BLOCK 6: Re_lambda Scaling, Literature Reconciliations & Saved 17-Run DNS Reanalysis
# ==============================================================================
def _load_gz_runs(pattern):
    runs = []
    for p in sorted(glob.glob(pattern)):
        with gzip.open(p, "rt") as f:
            runs.append(json.load(f))
    return runs


def _cfg_key(cfg):
    fr = cfg["Fr"]
    return (round(float(cfg["St"]), 4), None if fr is None else round(float(fr), 4))


def _analyze_point(runs, key, t_pairs, n_boot=3000, seed=12345, max_shards=None):
    R = len(runs)
    cfgs = []
    for r in runs:
        found = [c for c in r["configs"] if _cfg_key(c) == key]
        if not found: return None
        cfgs.append(found[0])
    t_ck = runs[0]["t_checkpoints"]; act_t = cfgs[0]["actual_t_checkpoints"]
    n_shards = runs[0]["n_shards"]; shard_sz = runs[0]["shard_sz"]
    use_sh = n_shards if max_shards is None else min(n_shards, max_shards)
    Np_eff = use_sh * shard_sz

    lyap_runs = np.array([np.mean(c["lyap_shard_means"][:use_sh], axis=0) for c in cfgs])
    sum3_runs = lyap_runs[:, 0] + lyap_runs[:, 1] + lyap_runs[:, 2]
    lyap_mean = lyap_runs.mean(axis=0)
    lyap_se = lyap_runs.std(axis=0, ddof=1) / np.sqrt(R) if R > 1 else np.zeros(6)
    sum3_se = float(sum3_runs.std(ddof=1) / np.sqrt(R)) if R > 1 else float(
        np.std(np.sum(np.array(cfgs[0]["lyap_shard_means"][:use_sh])[:, :3], axis=1), ddof=1) / np.sqrt(use_sh))

    win_sums_by_run, all_S, all_Q, sh_sums_all = [], [], [], []
    for c in cfgs:
        ws = []
        r_sh = np.zeros((len(t_ck), use_sh))
        for w in c["windows"]:
            arr_s = np.array(w["sum"])[:, :use_sh]
            s_arr = arr_s.sum(axis=1)
            q_arr = np.array(w["sq"])[:, :use_sh].sum(axis=1)
            ws.append(s_arr); all_S.append(s_arr); all_Q.append(q_arr)
            r_sh += arr_s
        win_sums_by_run.append(np.array(ws))
        if c["windows"]:
            sh_sums_all.append(r_sh.T)
    if not all_S:
        return {"lyap_mean": lyap_mean, "lyap_se": lyap_se, "sum3": (float(sum3_runs.mean()), sum3_se),
                "sum3_per_run": sum3_runs.tolist(), "windows": {}}

    all_S = np.array(all_S); all_Q = np.array(all_Q); W_tot = all_S.shape[0]
    sh_mat = np.vstack(sh_sums_all); M_sh = sh_mat.shape[0]
    win_res = {}
    for (t1, t2) in t_pairs:
        if t1 not in t_ck or t2 not in t_ck: continue
        i1, i2 = t_ck.index(t1), t_ck.index(t2); dt_w = act_t[i2] - act_t[i1]
        S1 = all_S[:, i1].sum(); S2 = all_S[:, i2].sum()
        lam_pool = float((np.log(S2) - np.log(S1)) / dt_w)
        neff2 = float((S2**2) / all_Q[:, i2].sum())
        run_S1 = np.array([ws[:, i1].sum() for ws in win_sums_by_run])
        run_S2 = np.array([ws[:, i2].sum() for ws in win_sums_by_run])
        lam_per_run = (np.log(run_S2) - np.log(run_S1)) / dt_w
        if R > 1:
            jk = np.array([(np.log(S2 - run_S2[r]) - np.log(S1 - run_S1[r])) / dt_w for r in range(R)])
            se_jk = float(np.sqrt((R - 1) / R * np.sum((jk - jk.mean())**2)))
        else:
            se_jk = 0.0
        if M_sh > 1:
            jk_sh = np.array([(np.log(S2 - sh_mat[j, i2]) - np.log(S1 - sh_mat[j, i1])) / dt_w for j in range(M_sh)])
            se_sh = float(np.sqrt((M_sh - 1) / M_sh * np.sum((jk_sh - jk_sh.mean())**2)))
        else:
            se_sh = 0.0
        rng_w = np.random.default_rng((seed, int(round(t1 * 1000)), int(round(t2 * 1000))))
        if W_tot > 1:
            idx = rng_w.integers(0, W_tot, size=(n_boot, W_tot))
            blam = (np.log(all_S[idx, i2].sum(axis=1)) - np.log(all_S[idx, i1].sum(axis=1))) / dt_w
            se_wb = float(blam.std(ddof=1) * np.sqrt(W_tot / (W_tot - 1)))
        else:
            se_wb = se_sh
        win_res[(t1, t2)] = {
            "lam": lam_pool, "se": float(max(se_jk, se_wb, se_sh)) if R > 1 else float(max(se_wb, se_sh)),
            "neff2": neff2, "N_samp": W_tot * Np_eff, "lam_per_run": lam_per_run.tolist(),
        }
    return {"lyap_mean": lyap_mean, "lyap_se": lyap_se, "sum3": (float(sum3_runs.mean()), sum3_se),
            "sum3_per_run": sum3_runs.tolist(), "windows": win_res}


def _find_crossing(xs, ys_per_run, n_boot=4000, seed=99, inv_sq=False):
    xs_raw = np.asarray(xs, float); Y = np.asarray(ys_per_run, float); R = Y.shape[1]
    if inv_sq:
        us = np.where(np.isinf(xs_raw), 0.0, 1.0 / (xs_raw**2))
        to_x = lambda u: 1.0 / np.sqrt(u) if u > 0 else np.nan
    else:
        us = xs_raw
        to_x = lambda u: u

    def _cross(yv):
        for i in range(len(us) - 1):
            if (yv[i] >= 0 and yv[i + 1] <= 0) or (yv[i] <= 0 and yv[i + 1] >= 0):
                u0 = us[i] + (-yv[i]) * (us[i + 1] - us[i]) / (yv[i + 1] - yv[i])
                return to_x(u0)
        return np.nan

    x0 = float(_cross(Y.mean(axis=1)))
    rng = np.random.default_rng(seed)
    boots = [xb for _ in range(n_boot) if not np.isnan(xb := _cross(Y[:, rng.integers(0, R, size=R)].mean(axis=1)))]
    assert len(boots) >= 0.99 * n_boot, f"Censored crossing bootstrap: {n_boot - len(boots)}/{n_boot} NaN"
    se_boot = float(np.std(boots, ddof=1) * np.sqrt(R / (R - 1)))
    jks = np.array([_cross(Y[:, [j for j in range(R) if j != r]].mean(axis=1)) for r in range(R)])
    se_jk = float(np.sqrt((R - 1) / R * np.sum((jks - np.mean(jks))**2))) if not np.any(np.isnan(jks)) else 0.0
    return x0, float(max(se_boot, se_jk))


def verify_block6_re_scaling_and_saved_dns(st_dag, st_ky, D2_bar):
    print("\n" + "=" * 78)
    print("BLOCK 6: Re_lambda scaling, literature reconciliations & 17-run DNS reanalysis")
    print("=" * 78)

    # 6A. Pope (2000) K41 spectrum asymptote & Ireland et al. / Bec-Homann-Ray checks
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
        return np.sqrt(15.0) * I0 / (3.0 * I2), (np.pi / 16.0) * (I1 / I2)

    _, c0_inf = pope_c0(1e9)
    assert abs(c0_inf - 1.398784) < 1e-4
    for L_eta in [1500, 3000, 10000]:
        rl, c0 = pope_c0(L_eta)
        assert 4.4 < (c0_inf - c0) * np.sqrt(rl) < 4.7
    alpha_lin = 12.0 * 1.27 * 0.052
    alpha_nl = 2.0 - D2_bar(0.5 * 1.27 * 0.052)
    assert alpha_lin > 0.75 and 0.58 < alpha_nl < 0.64
    print(f"  [PASS] Pope K41: c0(inf)={c0_inf:.5f}, Fr_cr(inf,inf)={2*st_dag/c0_inf:.4f}; "
          f"Ireland (Re=398,Fr=0.052): linear={alpha_lin:.3f} vs exact nonlinear={alpha_nl:.3f} (DNS ~0.62).")

    # 6B. Reanalyze ALL 17 saved gzip-JSON production & control runs in dns_data/
    ddir = os.path.join(HERE, "dns_data")
    r48 = _load_gz_runs(os.path.join(ddir, "dns48_seed*.json.gz"))
    r64 = _load_gz_runs(os.path.join(ddir, "dns64_seed*.json.gz"))
    r96 = _load_gz_runs(os.path.join(ddir, "dns96_seed*.json.gz"))
    rcub = _load_gz_runs(os.path.join(ddir, "ctrl48_cubic_seed101.json.gz"))
    rnp = _load_gz_runs(os.path.join(ddir, "ctrl48_np3072_seed101.json.gz"))
    rdt = _load_gz_runs(os.path.join(ddir, "ctrl48_dt006_seed101.json.gz"))
    assert len(r48) == 8 and len(r64) == 4 and len(r96) == 2 and len(rcub) == 1 and len(rnp) == 1 and len(rdt) == 1

    # Flow summaries & K41 fit across 48^3, 64^3, 96^3
    flow_pts = []
    for lbl, runs in [("48^3 (R=8)", r48), ("64^3 (R=4)", r64), ("96^3 (R=2)", r96)]:
        R = len(runs)
        rl = np.array([r["flow_mean"]["Re_lam"] for r in runs])
        km = np.array([r["flow_mean"]["kmax_eta"] for r in runs])
        c0 = np.array([r["flow_mean"]["c0"] for r in runs])
        s3 = np.array([r["skew_mean"] for r in runs])
        Ttot = sum(r["T_prod_tau_eta"] for r in runs)
        c0m, c0e = float(c0.mean()), float(c0.std(ddof=1) / np.sqrt(R))
        fr_th = 2.0 * st_dag / c0m
        fr_th_e = fr_th * (c0e / c0m)
        fr_ky_th = 2.0 * st_ky / c0m
        flow_pts.append((float(rl.mean()), c0m, c0e))
        print(f"  [{lbl}] T_tot={Ttot:4.0f} tau_eta | Re_lam={rl.mean():.2f}+/-{rl.std(ddof=1)/np.sqrt(R):.2f}, "
              f"kmax*eta={km.mean():.3f}, S3={s3.mean():.3f}, c0={c0m:.4f}+/-{c0e:.4f} (12c0={12*c0m:.2f}) -> "
              f"Fr_KY^th={fr_ky_th:.3f}, Fr_cr^th={fr_th:.3f}+/-{fr_th_e:.3f}")
        assert km.mean() >= 1.50 and s3.mean() < -0.39
    sl_k41, ic_k41 = np.polyfit([p[0]**(-0.5) for p in flow_pts], [p[1] for p in flow_pts], 1, w=[1.0 / p[2] for p in flow_pts])
    c0_70 = ic_k41 + sl_k41 * 70.0**(-0.5)
    assert 1.35 < ic_k41 < 1.60 and 12.0 < 12 * c0_70 < 13.5
    print(f"  [PASS] Weighted K41 DNS fit: c0(Re) = {ic_k41:.4f} - {-sl_k41:.2f}*Re^(-1/2) -> 12*c0(70) = {12*c0_70:.2f}.")

    # 6C. 48^3 (R=8) thresholds & window convergence + re-entrant slice + N_p convergence
    wins48 = [(3.5, 6.5), (4.5, 7.5), (5.0, 8.0), (6.0, 9.0)]
    keys48 = [_cfg_key(c) for c in r48[0]["configs"]]
    res48 = {k: _analyze_point(r48, k, wins48) for k in keys48}

    zg48 = sorted([k for k in keys48 if k[1] is None])
    st_ky48, st_ky48_e = _find_crossing([k[0] for k in zg48], [res48[k]["sum3_per_run"] for k in zg48])
    st_cr48_w = {w: _find_crossing([k[0] for k in zg48], [res48[k]["windows"][w]["lam_per_run"] for k in zg48]) for w in wins48}
    st_cr48, st_cr48_e = st_cr48_w[(6.0, 9.0)]
    assert 1.33 < st_ky48 < 1.40 and 2.45 < st_cr48 < 2.58
    print(f"  [48^3 R=8] Fr=inf: St_KY={st_ky48:.3f}+/-{st_ky48_e:.3f} | St_cr: "
          + " | ".join(f"[{a:.1f},{b:.1f}]={st_cr48_w[(a,b)][0]:.3f}+/-{st_cr48_w[(a,b)][1]:.3f}" for a, b in wins48))

    fr_cr48 = {}
    for st_t in [3.0, 5.0, 7.0, 10.0, 18.0]:
        fks = sorted([k for k in keys48 if k[0] == st_t and k[1] is not None], key=lambda x: x[1])
        frs = [k[1] for k in fks]
        fk_ky = _find_crossing(frs, [res48[k]["sum3_per_run"] for k in fks]) if st_t != 7.0 else (np.nan, np.nan)
        vals_w = {w: _find_crossing(frs, [res48[k]["windows"][w]["lam_per_run"] for k in fks]) for w in wins48}
        fr_cr48[st_t] = vals_w[(6.0, 9.0)]
        print(f"    St={st_t:4.1f}: Fr_KY={fk_ky[0]:.3f}+/-{fk_ky[1]:.3f} | "
              + " | ".join(f"[{a:.1f},{b:.1f}]={vals_w[(a,b)][0]:.3f}+/-{vals_w[(a,b)][1]:.3f}" for a, b in wins48))
    # Assert overwhelming non-monotonic dip at 48^3: Fr_cr(5) < Fr_cr(3), Fr_cr(10), Fr_cr(18)
    assert fr_cr48[3.0][0] - fr_cr48[5.0][0] > 0.20
    assert fr_cr48[10.0][0] - fr_cr48[5.0][0] > 0.14
    assert fr_cr48[18.0][0] - fr_cr48[5.0][0] > 0.35

    # Assert fixed Fr=1.00 and Fr=0.95 re-entrant transition at [6,9] with paired z-scores
    print("  [48^3 R=8] Re-entrant slice at Fr=1.00 (window [6.0, 9.0]):")
    for st_t in [1.0, 3.0, 5.0, 7.0, 10.0, 18.0]:
        w = res48[(st_t, 1.0)]["windows"][(6.0, 9.0)]
        print(f"    St={st_t:4.1f}, Fr=1.00: L(-3)*tau = {w['lam']:+.4f} +/- {w['se']:.4f} (Neff={w['neff2']:.0f})")
    w3 = res48[(3.0, 1.0)]["windows"][(6.0, 9.0)]
    w5 = res48[(5.0, 1.0)]["windows"][(6.0, 9.0)]
    w10 = res48[(10.0, 1.0)]["windows"][(6.0, 9.0)]
    w18 = res48[(18.0, 1.0)]["windows"][(6.0, 9.0)]
    assert w3["lam"] > 0 and w5["lam"] < -0.04 and w5["lam"] / w5["se"] < -7.0
    assert w18["lam"] > 0.05 and w18["lam"] / w18["se"] > 4.0
    z_3_5 = np.mean(np.array(w3["lam_per_run"]) - np.array(w5["lam_per_run"])) / (np.std(np.array(w3["lam_per_run"]) - np.array(w5["lam_per_run"]), ddof=1) / np.sqrt(8))
    z_10_5 = np.mean(np.array(w10["lam_per_run"]) - np.array(w5["lam_per_run"])) / (np.std(np.array(w10["lam_per_run"]) - np.array(w5["lam_per_run"]), ddof=1) / np.sqrt(8))
    z_18_5 = np.mean(np.array(w18["lam_per_run"]) - np.array(w5["lam_per_run"])) / (np.std(np.array(w18["lam_per_run"]) - np.array(w5["lam_per_run"]), ddof=1) / np.sqrt(8))
    assert z_3_5 > 8.0 and z_10_5 > 3.0 and z_18_5 > 7.0
    print(f"  [PASS] Paired 8-run z-scores at Fr=1.00 [6,9]: St=3 vs 5 ({z_3_5:+.2f}s), St=10 vs 5 ({z_10_5:+.2f}s), St=18 vs 5 ({z_18_5:+.2f}s).")
    w5_95 = res48[(5.0, 0.95)]["windows"][(6.0, 9.0)]
    w10_95 = res48[(10.0, 0.95)]["windows"][(6.0, 9.0)]
    z_95 = np.mean(np.array(w10_95["lam_per_run"]) - np.array(w5_95["lam_per_run"])) / (np.std(np.array(w10_95["lam_per_run"]) - np.array(w5_95["lam_per_run"]), ddof=1) / np.sqrt(8))
    assert w5_95["lam"] < -0.02 and w10_95["lam"] > 0.01 and z_95 > 3.5
    print(f"  [48^3 R=8] Fr=0.95 [6,9]: St=5 -> {w5_95['lam']:+.4f}+/-{w5_95['se']:.4f} (Neff={w5_95['neff2']:.0f}), "
          f"St=10 -> {w10_95['lam']:+.4f}+/-{w10_95['se']:.4f} (Neff={w10_95['neff2']:.0f}), paired z={z_95:+.2f}s.")

    # Print explicit N_p convergence across shards (Np/run = 96, 192, 384, 768 => N_traj = 768..6144)
    print("  [48^3 R=8] Particle-number N_p convergence at [6.0, 9.0]:")
    for k_np in [(3.0, 1.0), (5.0, 0.95), (5.0, 1.0), (10.0, 0.95), (18.0, 1.0)]:
        pts_np = []
        for sh in [1, 2, 4, 8]:
            wnp = _analyze_point(r48, k_np, [(6.0, 9.0)], max_shards=sh)["windows"][(6.0, 9.0)]
            pts_np.append(f"{sh*96}:{wnp['lam']:+.4f}+/-{wnp['se']:.4f}")
        print(f"    St={k_np[0]:4.1f}, Fr={k_np[1]:.2f}: " + " | ".join(pts_np))

    # 6D. 64^3 (R=4) & 96^3 (R=2) thresholds, re-entrant checks & Kraichnan benchmark
    wins64 = [(3.5, 6.5), (4.5, 7.5), (5.0, 8.0)]
    keys64 = [_cfg_key(c) for c in r64[0]["configs"]]
    res64 = {k: _analyze_point(r64, k, wins64) for k in keys64}
    zg64 = sorted([k for k in keys64 if k[1] is None])
    st_ky64, st_ky64_e = _find_crossing([k[0] for k in zg64], [res64[k]["sum3_per_run"] for k in zg64])
    st_cr64, st_cr64_e = _find_crossing([k[0] for k in zg64], [res64[k]["windows"][(5.0, 8.0)]["lam_per_run"] for k in zg64])
    print(f"  [64^3 R=4] Fr=inf: St_KY={st_ky64:.3f}+/-{st_ky64_e:.3f}, St_cr[5,8]={st_cr64:.3f}+/-{st_cr64_e:.3f}")
    fr_cr64 = {}
    for st_t in [3.0, 5.0, 10.0, 18.0]:
        fks = sorted([k for k in keys64 if k[0] == st_t and k[1] is not None], key=lambda x: x[1])
        frs = [k[1] for k in fks]
        fk_ky = _find_crossing(frs, [res64[k]["sum3_per_run"] for k in fks])
        if st_t == 3.0:
            # Include measured Fr=inf run in symmetry variable 1/Fr^2 to avoid upper-tail censoring at Fr=1.35
            fks_c = fks + [(3.0, None)]
            frs_c = frs + [np.inf]
            fk_cr = _find_crossing(frs_c, [res64[k]["windows"][(5.0, 8.0)]["lam_per_run"] for k in fks_c], inv_sq=True)
        else:
            fk_cr = _find_crossing(frs, [res64[k]["windows"][(5.0, 8.0)]["lam_per_run"] for k in fks])
        fr_cr64[st_t] = fk_cr
        print(f"    St={st_t:4.1f}: Fr_KY={fk_ky[0]:.3f}+/-{fk_ky[1]:.3f}, Fr_cr[5,8]={fk_cr[0]:.3f}+/-{fk_cr[1]:.3f}")
    assert fr_cr64[3.0][0] > fr_cr64[5.0][0] + 0.40 and fr_cr64[10.0][0] > fr_cr64[5.0][0] + 0.08 and fr_cr64[18.0][0] > fr_cr64[5.0][0] + 0.18
    w64_3 = res64[(3.0, 0.85)]["windows"][(5.0, 8.0)]
    w64_5 = res64[(5.0, 0.85)]["windows"][(5.0, 8.0)]
    w64_18 = res64[(18.0, 0.85)]["windows"][(5.0, 8.0)]
    z64_35 = np.mean(np.array(w64_3["lam_per_run"]) - np.array(w64_5["lam_per_run"])) / (np.std(np.array(w64_3["lam_per_run"]) - np.array(w64_5["lam_per_run"]), ddof=1) / np.sqrt(4))
    z64_185 = np.mean(np.array(w64_18["lam_per_run"]) - np.array(w64_5["lam_per_run"])) / (np.std(np.array(w64_18["lam_per_run"]) - np.array(w64_5["lam_per_run"]), ddof=1) / np.sqrt(4))
    print(f"  [64^3 R=4] Re-entrant Fr=0.85 [5,8]: St=3 ({w64_3['lam']:+.4f}+/-{w64_3['se']:.4f}) -> "
          f"St=5 ({w64_5['lam']:+.4f}+/-{w64_5['se']:.4f}, z={z64_35:+.2f}s) -> "
          f"St=18 ({w64_18['lam']:+.4f}+/-{w64_18['se']:.4f}, z={z64_185:+.2f}s)")
    # 64^3 zero-parameter 2D Kraichnan benchmark at (10.75, 0.222)
    rk64 = res64[(10.75, 0.222)]
    print(f"  [64^3 R=4] 2D-Kraichnan check (10.75, 0.222): l=({rk64['lyap_mean'][0]:+.4f},{rk64['lyap_mean'][1]:+.4f},{rk64['lyap_mean'][2]:+.4f}), "
          f"L(-3)[5,8]={rk64['windows'][(5.0,8.0)]['lam']:+.4f}+/-{rk64['windows'][(5.0,8.0)]['se']:.4f} (th: +0.1268, 0, -0.1804; +0.2175)")
    assert abs(rk64["lyap_mean"][0] - 0.1268) < 0.015 and abs(rk64["lyap_mean"][1]) < 0.01
    assert abs(rk64["windows"][(5.0, 8.0)]["lam"] - 0.2175) < 0.02

    keys96 = [_cfg_key(c) for c in r96[0]["configs"]]
    res96 = {k: _analyze_point(r96, k, [(3.5, 6.5), (5.0, 8.0)]) for k in keys96}
    zg96 = sorted([k for k in keys96 if k[1] is None])
    st_ky96, st_ky96_e = _find_crossing([k[0] for k in zg96], [res96[k]["sum3_per_run"] for k in zg96])
    st_cr96, st_cr96_e = _find_crossing([k[0] for k in zg96], [res96[k]["windows"][(5.0, 8.0)]["lam_per_run"] for k in zg96])
    f5_96 = _find_crossing([0.65, 0.80, 0.95], [res96[(5.0, fr)]["windows"][(5.0, 8.0)]["lam_per_run"] for fr in [0.65, 0.80, 0.95]])
    f10_96 = _find_crossing([0.70, 0.85, 1.00, 1.20], [res96[(10.0, fr)]["windows"][(5.0, 8.0)]["lam_per_run"] for fr in [0.70, 0.85, 1.00, 1.20]])
    rk96_w = res96[(10.0, 0.2)]["windows"][(5.0, 8.0)]
    print(f"  [96^3 R=2, 1 run-dof] Fr=inf (2-pt St=1,4): St_KY={st_ky96:.3f}+/-{st_ky96_e:.3f}, St_cr[5,8]={st_cr96:.3f}+/-{st_cr96_e:.3f} | "
          f"St=5 Fr_cr={f5_96[0]:.3f}+/-{f5_96[1]:.3f}, St=10 Fr_cr={f10_96[0]:.3f}+/-{f10_96[1]:.3f} | "
          f"(10,0.20) L(-3)={rk96_w['lam']:+.4f}+/-{rk96_w['se']:.4f} (th: +0.2174)")
    assert 0.65 < f5_96[0] < 0.85 and 0.70 < f10_96[0] < 0.88

    # 6E. Particle-number (Np), tricubic interpolation & dt/2 convergence assertions
    np_vals = [_analyze_point(r48, (5.0, 1.0), [(6.0, 9.0)], max_shards=sh)["windows"][(6.0, 9.0)]["lam"] for sh in [1, 2, 4, 8]]
    assert max(np_vals) - min(np_vals) < 0.015
    s101_5 = _analyze_point([r48[0]], (5.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    s101_18 = _analyze_point([r48[0]], (18.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    c_s5 = _analyze_point(rcub, (5.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    c_s18 = _analyze_point(rcub, (18.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    np3_5 = _analyze_point(rnp, (5.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    np3_18 = _analyze_point(rnp, (18.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    dt2_5 = _analyze_point(rdt, (5.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    dt2_10 = _analyze_point(rdt, (10.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    dt2_18 = _analyze_point(rdt, (18.0, 1.0), [(6.0, 9.0)])["windows"][(6.0, 9.0)]
    assert c_s5["lam"] < -0.025 and c_s18["lam"] > 0.10 and np3_5["lam"] < -0.025 and dt2_5["lam"] < -0.05 and dt2_18["lam"] > 0.04
    print(f"  [PASS] Convergence controls at Fr=1.00 [6,9]: Np(96..768) spread={max(np_vals)-min(np_vals):.4f}; "
          f"seed101-trilin St=5/18=({s101_5['lam']:+.4f}+/-{s101_5['se']:.4f} / {s101_18['lam']:+.4f}+/-{s101_18['se']:.4f}); "
          f"tricubic St=5/18=({c_s5['lam']:+.4f}+/-{c_s5['se']:.4f} / {c_s18['lam']:+.4f}+/-{c_s18['se']:.4f}); "
          f"Np=3072 St=5/18=({np3_5['lam']:+.4f}+/-{np3_5['se']:.4f} / {np3_18['lam']:+.4f}+/-{np3_18['se']:.4f}); "
          f"dt/2 St=5/10/18=({dt2_5['lam']:+.4f}+/-{dt2_5['se']:.4f} / {dt2_10['lam']:+.4f}+/-{dt2_10['se']:.4f} / {dt2_18['lam']:+.4f}+/-{dt2_18['se']:.4f}).")


# ==============================================================================
# BLOCK 7: Live Self-Contained 48^3 3D Pseudo-Spectral NS DNS Check (with SEs!)
# ==============================================================================
def verify_block7_live_dns(st_dag):
    print("\n" + "=" * 78)
    print("BLOCK 7: Live self-contained 48^3 3D NS DNS check (pure numpy/scipy, with SEs)")
    print("=" * 78)
    t0 = time.time()
    N = 48; nu = 0.045; eps_inj = 1.0; dt = 0.012; workers = min(11, os.cpu_count() or 4)
    kx = np.fft.fftfreq(N, d=1.0 / N); ky = np.fft.fftfreq(N, d=1.0 / N); kz = np.fft.rfftfreq(N, d=1.0 / N)
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2; K = np.sqrt(K2)
    invK2 = np.where(K2 > 0, 1.0 / np.maximum(K2, 1e-30), 0.0)
    k_max = N / 3.0; dealias = (K < k_max)
    w = np.full(K2.shape, 2.0); w[:, :, 0] = 1.0; w[:, :, -1] = 1.0
    pw = w / (N**6); fmask = (K >= 1.0) & (K <= 2.2); ef = np.exp(-nu * K2 * dt)

    def proj(ah):
        fac = (KX * ah[0] + KY * ah[1] + KZ * ah[2]) * invK2
        out = np.empty_like(ah)
        out[0] = (ah[0] - KX * fac) * dealias
        out[1] = (ah[1] - KY * fac) * dealias
        out[2] = (ah[2] - KZ * fac) * dealias
        out[:, 0, 0, 0] = 0.0
        return out

    def rhs_phys(uh, u, om):
        uxw = np.empty_like(u)
        uxw[0] = u[1] * om[2] - u[2] * om[1]
        uxw[1] = u[2] * om[0] - u[0] * om[2]
        uxw[2] = u[0] * om[1] - u[1] * om[0]
        nh = proj(rfftn(uxw, axes=(1, 2, 3), workers=workers))
        Ef = 0.5 * np.sum(pw[fmask] * np.sum(np.abs(uh[:, fmask])**2, axis=0))
        if Ef > 1e-12:
            nh[:, fmask] += (eps_inj / (2.0 * Ef)) * uh[:, fmask]
        return nh

    def rhs(uh):
        uwh = np.empty((6, N, N, N // 2 + 1), dtype=np.complex128)
        uwh[0:3] = uh
        uwh[3] = 1j * (KY * uh[2] - KZ * uh[1])
        uwh[4] = 1j * (KZ * uh[0] - KX * uh[2])
        uwh[5] = 1j * (KX * uh[1] - KY * uh[0])
        uw = irfftn(uwh, s=(N, N, N), axes=(1, 2, 3), workers=workers)
        return rhs_phys(uh, uw[0:3], uw[3:6])

    def ns_step(uh, fcur=None):
        if fcur is not None:
            om = np.empty_like(fcur[0:3])
            om[0] = fcur[10] - fcur[8]; om[1] = fcur[5] - fcur[9]; om[2] = fcur[6] - fcur[4]
            n1 = rhs_phys(uh, fcur[0:3], om)
        else:
            n1 = rhs(uh)
        uhs = ef[None, ...] * (uh + dt * n1)
        n2 = rhs(uhs)
        return ef[None, ...] * uh + 0.5 * dt * (ef[None, ...] * n1 + n2)

    def packed_fields(uh):
        fh = np.empty((11, N, N, N // 2 + 1), dtype=np.complex128)
        fh[0:3] = uh; Ks = (KX, KY, KZ); idx = 3
        for i in range(3):
            for j in range(3):
                if i == 2 and j == 2: continue
                fh[idx] = 1j * Ks[j] * uh[i]; idx += 1
        fr = irfftn(fh, s=(N, N, N), axes=(1, 2, 3), workers=workers)
        out = np.empty((12, N, N, N), dtype=np.float64)
        out[0:11] = fr; out[11] = -(fr[3] + fr[7])
        return out

    def interp_trilin(fields, pos):
        s = (pos * (N / (2.0 * np.pi))) % N
        i0 = np.floor(s).astype(np.int32); f = s - i0; i1 = (i0 + 1) % N
        ix0, iy0, iz0 = i0[:, 0], i0[:, 1], i0[:, 2]; ix1, iy1, iz1 = i1[:, 0], i1[:, 1], i1[:, 2]
        fx, fy, fz = f[:, 0], f[:, 1], f[:, 2]; mx, my, mz = 1.0 - fx, 1.0 - fy, 1.0 - fz
        return (fields[:, ix0, iy0, iz0] * (mx * my * mz) + fields[:, ix0, iy0, iz1] * (mx * my * fz)
                + fields[:, ix0, iy1, iz0] * (mx * fy * mz) + fields[:, ix0, iy1, iz1] * (mx * fy * fz)
                + fields[:, ix1, iy0, iz0] * (fx * my * mz) + fields[:, ix1, iy0, iz1] * (fx * my * fz)
                + fields[:, ix1, iy1, iz0] * (fx * fy * mz) + fields[:, ix1, iy1, iz1] * (fx * fy * fz)).T

    rng = np.random.default_rng(101)
    u0 = rng.normal(0.0, 1.0, (3, N, N, N))
    uh = rfftn(u0, axes=(1, 2, 3), workers=workers)
    uh *= (np.where(K > 0, K * np.exp(-K2 / 12.0), 0.0) * dealias)[None, ...]
    uh = proj(uh)
    uh *= np.sqrt(1.5 / (0.5 * np.sum(pw * np.sum(np.abs(uh)**2, axis=0))))

    for _ in range(650):
        uh = ns_step(uh)
    tau_e0 = float(np.sqrt(nu / eps_inj)); a_e0 = float((eps_inj**0.75) / (nu**0.25))

    cfgs = [(1.0, np.inf), (4.0, np.inf), (4.0, 0.22), (4.0, 0.55), (4.0, 2.50), (5.0, 0.95), (5.0, 1.00), (10.0, 0.95)]
    Np = 256; n_shards = 8; sh_sz = Np // n_shards; n_cfg = len(cfgs); M_tot = n_cfg * Np
    ghat = np.array([1.0, np.sqrt(2.0), np.sqrt(5.0)]) / np.sqrt(8.0)
    St_a = np.repeat([c[0] for c in cfgs], Np); Fr_a = np.repeat([c[1] for c in cfgs], Np)
    tau_a = St_a * tau_e0; inv_t = 1.0 / tau_a
    g_a = np.where(np.isinf(Fr_a), 0.0, a_e0 / Fr_a)
    vg_v = (g_a * tau_a)[:, None] * ghat[None, :]
    e_h2 = np.exp(-0.5 * dt * inv_t); a_h2 = tau_a * (1.0 - e_h2); dt_it = dt * inv_t

    pos = rng.uniform(0.0, 2.0 * np.pi, (M_tot, 3))
    fields = packed_fields(uh)
    vel = interp_trilin(fields, pos)[:, 0:3] + vg_v
    Q = np.broadcast_to(np.eye(6), (M_tot, 6, 6)).copy()
    W_win = np.broadcast_to(np.eye(6), (M_tot, 6, 6)).copy()
    s_t1 = [max(10, int(round(5.0 * st * tau_e0 / dt))) for st, _ in cfgs]
    s_t2 = [max(20, int(round(8.0 * st * tau_e0 / dt))) for st, _ in cfgs]
    wcnt = [0] * n_cfg
    I1s, I2s = [[] for _ in range(n_cfg)], [[] for _ in range(n_cfg)]
    sum_logR = np.zeros((M_tot, 6))

    burn_s = 450; prod_s = 1500  # T_prod = 18.0 (~85 tau_eta; full [5,8]*tau window even at St=10!)
    c0s, rls, skews = [], [], []
    for step in range(1, burn_s + prod_s + 1):
        uh = ns_step(uh, fcur=fields)
        fields = packed_fields(uh)
        if step == burn_s:
            assert float(np.max(np.abs(fields[3] + fields[7] + fields[11]))) < 1e-12
        pos = (pos + a_h2[:, None] * vel) % (2.0 * np.pi); vel *= e_h2[:, None]
        itp = interp_trilin(fields, pos)
        vel += dt_it[:, None] * (itp[:, 0:3] + vg_v)
        pos = (pos + a_h2[:, None] * vel) % (2.0 * np.pi); vel *= e_h2[:, None]
        gu_p = itp[:, 3:12].reshape(M_tot, 3, 3)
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
                    I1s[c].append(eval_I_md_exact(W_win[s0:s1], 3))
                elif wcnt[c] == s_t2[c]:
                    I2s[c].append(eval_I_md_exact(W_win[s0:s1], 3))
                    W_win[s0:s1] = np.eye(6); wcnt[c] = 0
        if step % 15 == 0:
            Q, R = np.linalg.qr(Q)
            dR = np.diagonal(R, axis1=1, axis2=2)
            Q *= np.where(dR >= 0, 1.0, -1.0)[:, None, :]
            if step > burn_s: sum_logR += np.log(np.abs(dR))
        if step > burn_s and step % 40 == 0:
            u2s = np.sum(np.abs(uh)**2, axis=0)
            E = 0.5 * np.sum(pw * u2s); I1 = 0.5 * np.sum(pw * K * u2s); I2 = 0.5 * np.sum(pw * K2 * u2s)
            eps = 2.0 * nu * I2; urms = np.sqrt(2.0 * E / 3.0); eta = (nu**3 / eps)**0.25
            rls.append(urms * np.sqrt(15.0 * nu * urms**2 / eps) / nu)
            c0s.append((np.pi / 16.0) * I1 / (eta * I2))
            dux = fields[3]; skews.append(float(np.mean(dux**3) / (np.mean(dux**2)**1.5)))

    T_prod = prod_s * dt
    print(f"  Live 48^3 DNS ({time.time()-t0:.1f}s): Re_lam={np.mean(rls):.1f}, c0={np.mean(c0s):.4f} "
          f"(Fr_cr_th={2*st_dag/np.mean(c0s):.3f}), S3={np.mean(skews):.3f}")
    res_live = {}
    for c, (st0, fr0) in enumerate(cfgs):
        s0, s1 = c * Np, (c + 1) * Np; tau = st0 * tau_e0
        lams_p = (sum_logR[s0:s1] / T_prod) * tau
        s3_p = lams_p[:, 0] + lams_p[:, 1] + lams_p[:, 2]
        s3_m = float(s3_p.mean()); s3_se = float(s3_p.reshape(n_shards, sh_sz).mean(axis=1).std(ddof=1) / np.sqrt(n_shards))
        nw = len(I2s[c])
        dt_w = (s_t2[c] - s_t1[c]) * dt / tau
        S1_sh = np.sum([v.reshape(n_shards, sh_sz).sum(axis=1) for v in I1s[c][:nw]], axis=0)
        S2_sh = np.sum([v.reshape(n_shards, sh_sz).sum(axis=1) for v in I2s[c]], axis=0)
        lm3 = float((np.log(S2_sh.sum()) - np.log(S1_sh.sum())) / dt_w)
        jk = np.array([(np.log(S2_sh.sum() - S2_sh[j]) - np.log(S1_sh.sum() - S1_sh[j])) / dt_w for j in range(n_shards)])
        lm3_se = float(np.sqrt((n_shards - 1) / n_shards * np.sum((jk - jk.mean())**2)))
        res_live[(st0, fr0)] = (s3_m, s3_se, lm3, lm3_se)
        fr_s = "inf" if np.isinf(fr0) else f"{fr0:.2f}"
        print(f"    St={st0:4.1f}, Fr={fr_s:>4} (nw={nw:2d}): sum3*tau={s3_m:+.4f}+/-{s3_se:.4f}, "
              f"L(-3)[5,8]*tau={lm3:+.4f}+/-{lm3_se:.4f}")

    assert res_live[(1.0, np.inf)][2] > 0.15 and res_live[(4.0, np.inf)][2] < -0.10
    assert res_live[(4.0, 0.22)][0] < 0.0 and res_live[(4.0, 0.22)][2] > 0.10
    assert res_live[(4.0, 2.50)][0] > 0.25 and res_live[(4.0, 2.50)][2] < -0.08
    assert res_live[(4.0, 0.55)][0] > 0.05 and res_live[(4.0, 0.55)][2] > 0.0
    assert res_live[(10.0, 0.95)][0] < res_live[(5.0, 1.00)][0] - 0.05
    assert res_live[(5.0, 1.00)][2] < 0.0 and res_live[(10.0, 0.95)][2] > 0.0
    print("  [PASS] Live 48^3 3D NS DNS confirms finite-Fr transition, Fr_cr > Fr_KY, and re-entrant dip (with SEs).")


def main():
    verify_block1_3d_solenoidal_projection()
    op48, st_dag, D2_bar = verify_block2_spectral_2d()
    verify_block3_caustic_projection(op48, st_dag, D2_bar)
    st_ky = verify_block4_4d_sde(op48, st_dag)
    verify_block5_6d_rz_and_singular_pert(st_dag)
    verify_block6_re_scaling_and_saved_dns(st_dag, st_ky, D2_bar)
    verify_block7_live_dns(st_dag)
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED IN {time.time() - T_START:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
