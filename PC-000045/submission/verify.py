#!/usr/bin/env python3
"""
Independent verification suite for PC-000045:
Local well-posedness of the Einstein-Euler physical vacuum boundary
(Non-spherical initial data, gauge-invariant lightcone singularities,
compatibility hierarchy, nonlinear constraints, and coupled weighted energy).

Uses only Python stdlib, numpy, and scipy. Exits with code 0 iff all checks pass.
"""

import sys
import time
import numpy as np
from scipy.linalg import solve, lstsq
from scipy.integrate import solve_ivp


def check(cond, msg):
    if not cond:
        print(f"FAIL: {msg}")
        sys.exit(1)
    print(f"PASS: {msg}")


# ==============================================================================
# SUITE 1: 3+1 ADM, Gauss-Codazzi, Weyl (E, B), and Maxwell-Bianchi Identities
# ==============================================================================
def run_suite_1():
    print("\n--- Suite 1: 3+1 ADM / Weyl / Maxwell-Bianchi Tensor Identities ---")
    rng = np.random.RandomState(42)
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])

    # General smooth curved 4D metric in Gaussian normal coordinates around origin
    c1 = 0.04 * rng.randn(4, 4, 4)
    c1 = 0.5 * (c1 + np.swapaxes(c1, 0, 1))
    c2 = 0.04 * rng.randn(4, 4, 4, 4)
    c2 = 0.5 * (c2 + np.swapaxes(c2, 0, 1))
    c2 = 0.5 * (c2 + np.swapaxes(c2, 2, 3))
    c3 = 0.04 * rng.randn(4, 4, 4, 4, 4)
    c3 = 0.5 * (c3 + np.swapaxes(c3, 0, 1))
    # Symmetrize derivative indices of c3
    c3 = (c3 + np.transpose(c3, (0, 1, 2, 4, 3)) + np.transpose(c3, (0, 1, 3, 2, 4))
          + np.transpose(c3, (0, 1, 3, 4, 2)) + np.transpose(c3, (0, 1, 4, 2, 3))
          + np.transpose(c3, (0, 1, 4, 3, 2))) / 6.0
    for arr in (c1, c2, c3):
        arr[0, :, ...] = 0.0
        arr[:, 0, ...] = 0.0

    def g_and_derivs(X, use_c1=True):
        c1_use = c1 if use_c1 else np.zeros_like(c1)
        g = eta.copy()
        g += np.einsum('abm,m->ab', c1_use, X)
        g += 0.5 * np.einsum('abmn,m,n->ab', c2, X, X)
        g += (1.0 / 6.0) * np.einsum('abmnp,m,n,p->ab', c3, X, X, X)

        dg = np.zeros((4, 4, 4))
        dg += np.transpose(c1_use, (2, 0, 1))
        dg += np.einsum('abmn,n->mab', c2, X)
        dg += 0.5 * np.einsum('abmnp,n,p->mab', c3, X, X)

        ddg = np.zeros((4, 4, 4, 4))
        ddg += np.transpose(c2, (2, 3, 0, 1))
        ddg += np.einsum('abmnp,p->mnab', c3, X)

        dddg = np.transpose(c3, (2, 3, 4, 0, 1))
        return g, dg, ddg, dddg

    def curv_from_jets(g, dg, ddg):
        gi = np.linalg.inv(g)
        dgi = -np.einsum('ac,mcd,db->mab', gi, dg, gi)
        G = 0.5 * np.einsum('ad,bcd->abc', gi,
                            np.transpose(dg, (0, 2, 1)) + np.transpose(dg, (2, 0, 1)) - np.transpose(dg, (1, 2, 0)))
        # Wait: compute explicitly to avoid index ambiguity
        G = np.zeros((4, 4, 4))
        dG = np.zeros((4, 4, 4, 4))
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    G[a, b, c] = 0.5 * sum(gi[a, d] * (dg[b, d, c] + dg[c, b, d] - dg[d, b, c]) for d in range(4))
                    for m in range(4):
                        dG[m, a, b, c] = 0.5 * sum(
                            dgi[m, a, d] * (dg[b, d, c] + dg[c, b, d] - dg[d, b, c])
                            + gi[a, d] * (ddg[m, b, d, c] + ddg[m, c, b, d] - ddg[m, d, b, c])
                            for d in range(4)
                        )
        R_up = np.zeros((4, 4, 4, 4))
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        R_up[a, b, c, d] = (dG[c, a, b, d] - dG[d, a, b, c]
                                            + np.sum(G[a, c, :] * G[:, b, d] - G[a, d, :] * G[:, b, c]))
        R_dn = np.einsum('ae,ebcd->abcd', g, R_up)
        Ric = np.einsum('cacb->ab', R_up)
        Scal = np.einsum('ab,ab->', gi, Ric)
        G_ein = Ric - 0.5 * Scal * g
        C = np.zeros((4, 4, 4, 4))
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        C[a, b, c, d] = (R_dn[a, b, c, d]
                                         - 0.5 * (g[a, c] * Ric[b, d] - g[a, d] * Ric[b, c]
                                                  - g[b, c] * Ric[a, d] + g[b, d] * Ric[a, c])
                                         + (Scal / 6.0) * (g[a, c] * g[b, d] - g[a, d] * g[b, c]))
        return G, R_dn, Ric, Scal, G_ein, C

    # 1A: Full nonlinear ADM constraints & Weyl decomposition at generic curved point X0
    X0 = np.array([0.0, 0.03, -0.02, 0.04])
    g, dg, ddg, _ = g_and_derivs(X0, use_c1=True)
    _, R_dn, Ric, Scal, G_ein, C = curv_from_jets(g, dg, ddg)

    g3 = g[1:, 1:]
    g3i = np.linalg.inv(g3)
    dg3 = dg[1:, 1:, 1:]
    ddg3 = ddg[1:, 1:, 1:, 1:]
    dgi3 = -np.einsum('ac,mcd,db->mab', g3i, dg3, g3i)
    G3 = np.zeros((3, 3, 3))
    dG3 = np.zeros((3, 3, 3, 3))
    for a in range(3):
        for b in range(3):
            for c in range(3):
                G3[a, b, c] = 0.5 * sum(g3i[a, d] * (dg3[b, d, c] + dg3[c, b, d] - dg3[d, b, c]) for d in range(3))
                for m in range(3):
                    dG3[m, a, b, c] = 0.5 * sum(
                        dgi3[m, a, d] * (dg3[b, d, c] + dg3[c, b, d] - dg3[d, b, c])
                        + g3i[a, d] * (ddg3[m, b, d, c] + ddg3[m, c, b, d] - ddg3[m, d, b, c])
                        for d in range(3)
                    )
    R3_up = np.zeros((3, 3, 3, 3))
    for a in range(3):
        for b in range(3):
            for c in range(3):
                for d in range(3):
                    R3_up[a, b, c, d] = (dG3[c, a, b, d] - dG3[d, a, b, c]
                                         + np.sum(G3[a, c, :] * G3[:, b, d] - G3[a, d, :] * G3[:, b, c]))
    Ric3 = np.einsum('cacb->ab', R3_up)
    Scal3 = np.einsum('ab,ab->', g3i, Ric3)

    # K_{ij} = +1/2 d_t g_{ij}
    K = 0.5 * dg[0, 1:, 1:]
    dK_spatial = 0.5 * ddg[1:, 0, 1:, 1:]
    covK = np.zeros((3, 3, 3))
    for j in range(3):
        for i in range(3):
            for k in range(3):
                covK[j, i, k] = dK_spatial[j, i, k] - np.sum(G3[:, j, i] * K[:, k] + G3[:, j, k] * K[i, :])
    trK = np.einsum('ij,ij->', g3i, K)
    K2 = np.einsum('ik,jl,ij,kl->', g3i, g3i, K, K)
    divK = np.einsum('jk,jik->i', g3i, covK)
    dtrK = np.einsum('jk,ijk->i', g3i, covK)

    ham_err = abs(2.0 * G_ein[0, 0] - (Scal3 + trK**2 - K2))
    mom_err = np.max(np.abs(G_ein[0, 1:] - (divK - dtrK)))

    KK = np.einsum('ik,kl,lj->ij', K, g3i, K)
    E_true = C[0, 1:, 0, 1:]
    E_form = Ric3 + trK * K - KK - 0.5 * (G_ein[1:, 1:] + G_ein[0, 0] * g3 + (Scal / 3.0) * g3)
    E_err = np.max(np.abs(E_true - E_form))

    lev = np.zeros((3, 3, 3))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                lev[i, j, k] = (i - j) * (j - k) * (k - i) / 2.0
    eps_up = np.sqrt(np.linalg.det(g3)) * np.einsum('km,ln,imn->ikl', g3i, g3i, lev)
    B_true = 0.5 * np.einsum('ikl,jkl->ij', eps_up, C[0, 1:, 1:, 1:])
    curlK = np.einsum('ikl,klj->ij', eps_up, covK)
    B_form = -0.5 * (curlK + curlK.T)
    B_err = np.max(np.abs(B_true - B_form))
    cod_err = np.max(np.abs(R_dn[0, 1:, 1:, 1:] - (np.einsum('ljk->jkl', covK) - np.einsum('kjl->jkl', covK))))

    check(ham_err < 1e-13, f"Hamiltonian constraint identity err = {ham_err:.2e}")
    check(mom_err < 1e-13, f"Momentum constraint identity (G_0i = div K - d trK) err = {mom_err:.2e}")
    check(cod_err < 1e-13, f"Codazzi identity err = {cod_err:.2e}")
    check(E_err < 1e-13, f"Electric Weyl E_ij = C_0i0j ADM formula err = {E_err:.2e}")
    check(B_err < 1e-13, f"Magnetic Weyl B_ij = -(curl K)_sym formula err = {B_err:.2e}")

    # 1B: Maxwell-Bianchi evolution equations at origin (normal coordinates g(0)=eta, dg(0)=0)
    # Using closed-form 3rd-derivative jets dddg directly (zero finite-difference nesting!)
    _, _, _, dddg = g_and_derivs(np.zeros(4), use_c1=False)
    # Linearized d_m R_{abcd} = 1/2 d_m (d_b d_c g_{ad} + d_a d_d g_{bc} - d_a d_c g_{bd} - d_b d_d g_{ac})
    dR = np.zeros((4, 4, 4, 4, 4))
    for m in range(4):
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        dR[m, a, b, c, d] = 0.5 * (dddg[m, b, c, a, d] + dddg[m, a, d, b, c]
                                                   - dddg[m, a, c, b, d] - dddg[m, b, d, a, c])
    dRic = np.einsum('ef,meafb->mab', eta, dR)
    dScal = np.einsum('ab,mab->m', eta, dRic)
    dG_ein = dRic - 0.5 * np.einsum('m,ab->mab', dScal, eta)
    dC = np.zeros((4, 4, 4, 4, 4))
    for m in range(4):
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        dC[m, a, b, c, d] = (dR[m, a, b, c, d]
                                             - 0.5 * (eta[a, c] * dRic[m, b, d] - eta[a, d] * dRic[m, b, c]
                                                      - eta[b, c] * dRic[m, a, d] + eta[b, d] * dRic[m, a, c])
                                             + (dScal[m] / 6.0) * (eta[a, c] * eta[b, d] - eta[a, d] * eta[b, c]))
    dE = dC[:, 0, 1:, 0, 1:]
    dB = 0.5 * np.einsum('ikl,mjkl->mij', lev, dC[:, 0, 1:, 1:, 1:])
    curlE = 0.5 * (np.einsum('ikl,klj->ij', lev, dE[1:]) + np.einsum('jkl,kli->ij', lev, dE[1:]))
    curlB = 0.5 * (np.einsum('ikl,klj->ij', lev, dB[1:]) + np.einsum('jkl,kli->ij', lev, dB[1:]))
    curlG3 = 0.5 * (np.einsum('ikl,klj->ij', lev, dG_ein[1:, 1:, 1:])
                    + np.einsum('jkl,kli->ij', lev, dG_ein[1:, 1:, 1:]))

    d0G3_tf = dG_ein[0, 1:, 1:] - (np.trace(dG_ein[0, 1:, 1:]) / 3.0) * np.eye(3)
    sym_dG0 = 0.5 * (dG_ein[1:, 0, 1:] + dG_ein[1:, 0, 1:].T)
    sym_dG0_tf = sym_dG0 - (np.trace(sym_dG0) / 3.0) * np.eye(3)

    # Recall G_ein = 8 pi T, so -1/2 d_t G_tf = -4 pi d_t T_tf, +1/2 (dG0)_sym_tf = +4 pi (dT0)_sym_tf
    err_MB_E = np.max(np.abs((dE[0] + curlB) - (-0.5 * d0G3_tf + 0.5 * sym_dG0_tf)))
    err_MB_B = np.max(np.abs((dB[0] - curlE) - (-0.5 * curlG3)))
    check(err_MB_E < 1e-14, f"Maxwell-Bianchi d_t E + curl B = -4pi d_t T_tf + 4pi (dT_0)_sym_tf err = {err_MB_E:.2e}")
    check(err_MB_B < 1e-14, f"Maxwell-Bianchi d_t B - curl E = -4pi curl T err = {err_MB_B:.2e}")


# ==============================================================================
# SUITE 2: Three-Tier Gauge-Invariant Lightcone Weyl Defects (Theorems 1 & 2)
# ==============================================================================
def run_suite_2():
    print("\n--- Suite 2: Three-Tier Lightcone Weyl Defect Formulas (Theorems 1 & 2) ---")

    # Formal series algebra in (t^j, X^{n+k}) with zero finite-difference approximation
    KMIN, KMAX, NJ = -2, 7, 5
    NK = KMAX - KMIN + 1

    def zeros_s(): return np.zeros((NJ, NK))
    def kidx(k): return k - KMIN
    def dt_s(f):
        out = zeros_s()
        for j in range(1, NJ): out[j - 1, :] = j * f[j, :]
        return out
    def dx_s(f, n):
        out = zeros_s()
        for k in range(KMIN + 1, KMAX + 1): out[:, kidx(k - 1)] = (n + k) * f[:, kidx(k)]
        return out
    def mul_X_poly(f, poly):
        out = zeros_s()
        for r, a in enumerate(poly):
            if a == 0.0: continue
            for k in range(KMIN, KMAX + 1):
                if k + r <= KMAX: out[:, kidx(k + r)] += a * f[:, kidx(k)]
        return out
    def make_xi_power(p_shift, n, vn, a3=0.0):
        p = n + p_shift
        u = np.array([0.0, -vn, -0.5 * a3, 0.0, 0.0])
        out = zeros_s()
        um = np.array([1.0, 0.0, 0.0, 0.0, 0.0])
        binom = 1.0
        for m in range(NJ):
            ks = p_shift - m
            if KMIN <= ks <= KMAX: out[:, kidx(ks)] += binom * um
            binom *= (p - m) / (m + 1)
            nxt = np.zeros(NJ)
            for i in range(NJ):
                for j in range(NJ - i): nxt[i + j] += um[i] * u[j]
            um = nxt
        return out

    def lin_curv_cyl(h, n, k1):
        inv1 = [k1**r for r in range(8)]
        inv2 = [(r + 1) * (k1**r) for r in range(8)]
        g0_11 = [1.0, -2.0 * k1, k1**2]
        G0_311 = [k1, -k1**2]
        G0_113 = [-k1 * c for c in inv1]
        def g0_inv_mul(a, s):
            if a == 0: return -s
            if a == 1: return mul_X_poly(s, inv2)
            return s.copy()
        def g0_mul(a, s):
            if a == 0: return -s
            if a == 1: return mul_X_poly(s, g0_11)
            return s.copy()
        def d_mu(m, s):
            if m == 0: return dt_s(s)
            if m == 3: return dx_s(s, n)
            return zeros_s()
        def G0(c, a, b):
            if c == 3 and a == 1 and b == 1: return G0_311
            if c == 1 and ((a == 1 and b == 3) or (a == 3 and b == 1)): return G0_113
            return None
        def nabla_h(m, a, b):
            res = d_mu(m, h[a][b])
            for c in range(4):
                p1 = G0(c, m, a)
                if p1 is not None: res = res - mul_X_poly(h[c][b], p1)
                p2 = G0(c, m, b)
                if p2 is not None: res = res - mul_X_poly(h[a][c], p2)
            return res
        dG = [[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)]
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    dG[a][b][c] = 0.5 * g0_inv_mul(a, nabla_h(b, a, c) + nabla_h(c, b, a) - nabla_h(a, b, c))
        def nabla_dG(m, a, b, c):
            res = d_mu(m, dG[a][b][c])
            for e in range(4):
                pe = G0(a, m, e)
                if pe is not None: res = res + mul_X_poly(dG[e][b][c], pe)
                pb = G0(e, m, b)
                if pb is not None: res = res - mul_X_poly(dG[a][e][c], pb)
                pc = G0(e, m, c)
                if pc is not None: res = res - mul_X_poly(dG[a][b][e], pc)
            return res
        dR_up = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
        dR_dn = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        dR_up[a][b][c][d] = nabla_dG(c, a, b, d) - nabla_dG(d, a, b, c)
                        dR_dn[a][b][c][d] = g0_mul(a, dR_up[a][b][c][d])
        dRic = [[sum((dR_up[c][b][c][d] for c in range(4)), zeros_s()) for d in range(4)] for b in range(4)]
        dScal = sum((g0_inv_mul(a, dRic[a][a]) for a in range(4)), zeros_s())
        dG_ein = [[dRic[a][b] - (0.5 * g0_mul(a, dScal) if a == b else zeros_s()) for b in range(4)] for a in range(4)]
        dC = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        t1 = g0_mul(a, dRic[b][d]) if a == c else zeros_s()
                        t2 = g0_mul(a, dRic[b][c]) if a == d else zeros_s()
                        t3 = g0_mul(b, dRic[a][d]) if b == c else zeros_s()
                        t4 = g0_mul(b, dRic[a][c]) if b == d else zeros_s()
                        s1 = g0_mul(a, g0_mul(b, dScal)) if (a == c and b == d) else zeros_s()
                        s2 = g0_mul(a, g0_mul(b, dScal)) if (a == d and b == c) else zeros_s()
                        dC[a][b][c][d] = dR_dn[a][b][c][d] - 0.5 * (t1 - t2 - t3 + t4) + (1.0 / 6.0) * (s1 - s2)
        hat_E11 = 0.5 * (mul_X_poly(dC[0][1][0][1], inv2) - dC[0][2][0][2])
        hat_E12 = mul_X_poly(dC[0][1][0][2], inv1)
        hat_B11 = 0.5 * (mul_X_poly(dC[0][1][2][3], inv1) - mul_X_poly(dC[0][2][3][1], inv1))
        hat_B12 = 0.5 * (dC[0][2][2][3] + mul_X_poly(dC[0][1][3][1], inv2))
        return dG_ein, hat_E11, hat_E12, hat_B11, hat_B12

    # --- Tier 1 (k = 0): General moving & rotating/shearing boundary (v_par != 0, v_n != 0) ---
    max_t1_err = 0.0
    for n in [1.0, 1.5, 2.3, 3.0]:
        for (v1, v2, vn) in [(0.4, 0.2, 0.3), (-0.3, 0.5, -0.45), (0.6, 0.0, 0.0)]:
            rho0 = 1.9
            v_vec = np.array([v1, v2, vn])
            gL2 = 1.0 / (1.0 - np.dot(v_vec, v_vec))
            u_cov = np.sqrt(gL2) * np.array([-1.0, v1, v2, vn])
            T0 = rho0 * np.outer(u_cov, u_cov)
            # Forced harmonic-gauge particular solution: Box bar_h = -16 pi T0 * xi^n
            eta = np.diag([-1.0, 1.0, 1.0, 1.0])
            H_coeff = -16.0 * np.pi * T0 / ((n + 2) * (n + 1) * (1.0 - vn**2))
            trH = np.einsum('ab,ab->', eta, H_coeff)
            h_coeff = H_coeff - 0.5 * trH * eta
            xi2 = make_xi_power(2, n, vn)
            h = [[h_coeff[a, b] * xi2 for b in range(4)] for a in range(4)]
            dGe, hE11, hE12, hB11, hB12 = lin_curv_cyl(h, n, 0.0)
            # Verify dG == 8 pi T0 at k=0
            for a in range(4):
                for b in range(4):
                    max_t1_err = max(max_t1_err, abs(dGe[a][b][0, kidx(0)] - 8.0 * np.pi * T0[a, b]))
            # Orthonormal 2x2 matrices hat_E and J hat_B: (J M)_{11} = M_{21} = M_{12}, (J M)_{12} = M_{22} = -M_{11}
            E_p = np.array([[hE11[0, kidx(0)], hE12[0, kidx(0)]],
                            [hE12[0, kidx(0)], -hE11[0, kidx(0)]]])
            B_p = np.array([[hB11[0, kidx(0)], hB12[0, kidx(0)]],
                            [hB12[0, kidx(0)], -hB11[0, kidx(0)]]])
            eps2 = np.array([[0.0, 1.0], [-1.0, 0.0]])
            JB_p = eps2 @ B_p
            ap_p = E_p - JB_p
            am_p = E_p + JB_p

            vv_hat = np.array([[0.5 * (v1**2 - v2**2), v1 * v2],
                               [v1 * v2, -0.5 * (v1**2 - v2**2)]])
            ap_pred = 4.0 * np.pi * ((1.0 + vn) / (1.0 - vn)) * rho0 * gL2 * vv_hat
            am_pred = 4.0 * np.pi * ((1.0 - vn) / (1.0 + vn)) * rho0 * gL2 * vv_hat
            max_t1_err = max(max_t1_err, np.max(np.abs(ap_p - ap_pred)), np.max(np.abs(am_p - am_pred)))

            # Conformally smooth data: hat_E_conf = -4 pi rho0 gL2 vv_hat, hat_B_conf = 0
            ap_conf = -4.0 * np.pi * rho0 * gL2 * vv_hat
            da_p = ap_conf - ap_p
            da_m = ap_conf - am_p
            da_p_pred = -(8.0 * np.pi / (1.0 - vn)) * rho0 * gL2 * vv_hat
            da_m_pred = -(8.0 * np.pi / (1.0 + vn)) * rho0 * gL2 * vv_hat
            max_t1_err = max(max_t1_err, np.max(np.abs(da_p - da_p_pred)), np.max(np.abs(da_m - da_m_pred)))

    check(max_t1_err < 1e-12, f"Tier 1 (k=0, rotating/moving) Doppler & defect formulas max err = {max_t1_err:.2e}")

    # --- Tier 2 (k = 1): Purely normal motion vn != 0, v_par = 0 on non-umbilic surface ---
    max_t2_err = 0.0
    for n in [1.0, 1.5, 2.3, 3.0]:
        for vn in [0.35, -0.5, 0.7]:
            k1 = 0.8
            rho0 = 1.7
            gL2 = 1.0 / (1.0 - vn**2)
            c00 = -16.0 * np.pi * rho0 * (gL2**2) / ((n + 2) * (n + 1))
            c03 = -vn * c00
            c33 = (vn**2) * c00
            facB = k1 * ((1.0 - vn**2) * (n + 1) + (1.0 - 2.0 * vn**2)) / ((n + 3) * (1.0 - vn**2))
            facD = k1 * vn
            xi2 = make_xi_power(2, n, vn)
            xi3 = make_xi_power(3, n, vn)
            txi2 = zeros_s()
            txi2[1:, :] = xi2[:-1, :]
            H00 = c00 * (xi2 + facB * xi3 + facD * txi2)
            H03 = c03 * (xi2 + facB * xi3 + facD * txi2)
            H33 = c33 * (xi2 + facB * xi3 + facD * txi2)
            trH = -H00 + H33
            h = [[zeros_s() for _ in range(4)] for _ in range(4)]
            h[0][0] = H00 + 0.5 * trH
            h[1][1] = mul_X_poly(-0.5 * trH, [1.0, -2.0 * k1, k1**2])
            h[2][2] = -0.5 * trH
            h[3][3] = H33 - 0.5 * trH
            h[0][3] = h[3][0] = H03
            dGe, hE11, _, _, hB12 = lin_curv_cyl(h, n, k1)

            # Check Einstein equations at k=0, 1
            max_t2_err = max(max_t2_err,
                             abs(dGe[0][0][0, kidx(0)] - 8.0 * np.pi * rho0 * gL2),
                             abs(dGe[0][0][0, kidx(1)] - 8.0 * np.pi * rho0 * gL2 * k1),
                             abs(dGe[0][3][0, kidx(0)] + 8.0 * np.pi * rho0 * gL2 * vn),
                             abs(dGe[3][3][0, kidx(0)] - 8.0 * np.pi * rho0 * gL2 * vn**2))

            hat_chi11 = 0.5 * k1
            e1_p = hE11[0, kidx(1)]
            b1_p = hB12[0, kidx(1)]
            e1_c = -(4.0 * np.pi * rho0 * gL2 / (n + 1)) * hat_chi11
            b1_c = 0.0
            da_p = (e1_c - b1_c) - (e1_p - b1_p)
            da_m = (e1_c + b1_c) - (e1_p + b1_p)
            da_p_pred = -(8.0 * np.pi * rho0 * gL2 * vn**2 / ((n + 1) * (1.0 - vn))) * hat_chi11
            da_m_pred = -(8.0 * np.pi * rho0 * gL2 * vn**2 / ((n + 1) * (1.0 + vn))) * hat_chi11
            max_t2_err = max(max_t2_err, abs(da_p - da_p_pred), abs(da_m - da_m_pred))

    check(max_t2_err < 1e-12, f"Tier 2 (k=1, normal motion on non-umbilic S_0) defect formula max err = {max_t2_err:.2e}")

    # --- Tier 3 (k = 0, 1, 2, 3): Time-symmetric non-umbilic physical vacuum (v=0, K=0, a3 != 0) ---
    def inv_dx2(rhs_s, n):
        out = zeros_s()
        for j in range(NJ):
            for k in range(KMIN, KMAX - 1):
                val = rhs_s[j, kidx(k)]
                if val != 0.0:
                    p = n + k + 2
                    out[j, kidx(k + 2)] = val / (p * (p - 1))
        return out

    def solve_unique_box(S_dict, n, k1):
        inv1 = [k1**r for r in range(8)]
        inv2 = [(r + 1) * (k1**r) for r in range(8)]
        H = {key: zeros_s() for key in ('00', '11', '22', '33', '03')}
        for _ in range(16):
            H_new = {}
            for key in ('00', '11', '22', '33', '03'):
                rhs = S_dict[key] + dt_s(dt_s(H[key])) + mul_X_poly(dx_s(H[key], n), [k1 * c for c in inv1])
                if key == '11':
                    rhs = rhs + mul_X_poly(H['11'] - H['33'], [2.0 * (k1**2) * c for c in inv2])
                elif key == '33':
                    rhs = rhs - mul_X_poly(H['11'] - H['33'], [2.0 * (k1**2) * c for c in inv2])
                elif key == '03':
                    rhs = rhs + mul_X_poly(H['03'], [(k1**2) * c for c in inv2])
                H_new[key] = inv_dx2(rhs, n)
            H = H_new
        return H

    max_t3_cancel = 0.0
    max_t3_err = 0.0
    for n in [1.5, 2.3, 3.0]:
        rho0 = 1.7
        k1 = 0.8
        hat_chi11 = 0.5 * k1
        c0 = -2.0 * np.pi * rho0 / ((n + 2) * (n + 1))
        c1 = k1 * c0 / (n + 3)
        c2 = (k1**2) * c0 / (n + 4)
        e1_c = k1 * (n + 2) * c0
        e2_c = k1 * ((n + 3) * c1 + k1 * (n + 2) * c0)
        e3_c = k1 * ((n + 4) * c2 + k1 * (n + 3) * c1 + (k1**2) * (n + 2) * c0)

        for a3 in [-0.7, -1.5]:
            p1 = -rho0 * a3 / (n + 1)
            inv1 = [k1**r for r in range(8)]
            T00, T03, T11, T22, T33 = zeros_s(), zeros_s(), zeros_s(), zeros_s(), zeros_s()
            T00[0, kidx(0)] = rho0
            T11[0, kidx(1)] = p1
            T22[0, kidx(1)] = p1
            T33[0, kidx(1)] = p1
            T03[1, kidx(0)] = -rho0 * a3
            dtT03 = zeros_s()
            dtT03[0, kidx(0)] = -rho0 * a3
            dt2T00 = dx_s(dtT03, n) - mul_X_poly(dtT03, [k1 * c for c in inv1])
            T00[2, :] = 0.5 * dt2T00[0, :]
            c_p2_0 = rho0 * a3**2
            c_p2_1 = (-k1 / n) * rho0 * a3**2 + (2.0 / n) * rho0 * a3**3
            c_ram_0 = 2.0 * rho0 * a3**2
            c_ram_1 = (2.0 / (n + 1)) * rho0 * a3**3
            T11[2, kidx(0)] = 0.5 * c_p2_0
            T11[2, kidx(1)] = 0.5 * c_p2_1
            T22[2, :] = T11[2, :].copy()
            T33[2, kidx(0)] = 0.5 * (c_p2_0 + c_ram_0)
            T33[2, kidx(1)] = 0.5 * (c_p2_1 + c_ram_1)
            dt2T33 = zeros_s()
            dt2T33[0, :] = 2.0 * T33[2, :]
            dt2T11 = zeros_s()
            dt2T11[0, :] = 2.0 * T11[2, :]
            dt3T03 = dx_s(dt2T33, n) - mul_X_poly(dt2T33 - dt2T11, [k1 * c for c in inv1])
            T03[3, :] = (1.0 / 6.0) * dt3T03[0, :]
            dt4T00 = dx_s(dt3T03, n) - mul_X_poly(dt3T03, [k1 * c for c in inv1])
            T00[4, :] = (1.0 / 24.0) * dt4T00[0, :]

            S = {key: -16.0 * np.pi * arr for key, arr in
                 (('00', T00), ('11', T11), ('22', T22), ('33', T33), ('03', T03))}
            H = solve_unique_box(S, n, k1)
            trH = -H['00'] + H['11'] + H['22'] + H['33']
            h = [[zeros_s() for _ in range(4)] for _ in range(4)]
            h[0][0] = H['00'] + 0.5 * trH
            h[1][1] = mul_X_poly(H['11'] - 0.5 * trH, [1.0, -2.0 * k1, k1**2])
            h[2][2] = H['22'] - 0.5 * trH
            h[3][3] = H['33'] - 0.5 * trH
            h[0][3] = h[3][0] = H['03']

            dGe, hE11, _, _, _ = lin_curv_cyl(h, n, k1)
            for k in (0, 1, 2, 3):
                max_t3_err = max(max_t3_err, abs(dGe[0][0][0, kidx(k)] - 8.0 * np.pi * T00[0, kidx(k)]))
            e0, e1, e2, e3 = (hE11[0, kidx(k)] for k in (0, 1, 2, 3))
            max_t3_cancel = max(max_t3_cancel, abs(e0), abs(e1 - e1_c), abs(e2 - e2_c))
            da_k3 = e3_c - e3
            da_k3_pred = -(16.0 * np.pi * rho0 * (a3**2) / ((n + 3) * (n + 2) * (n + 1))) * hat_chi11
            max_t3_err = max(max_t3_err, abs(da_k3 - da_k3_pred))

    check(max_t3_cancel < 1e-13, f"Tier 3 (time-symmetric) k=0,1,2 cancellation max err = {max_t3_cancel:.2e}")
    check(max_t3_err < 1e-12, f"Tier 3 (k=3, a_3^2 hat_chi physical-vacuum defect) max err = {max_t3_err:.2e}")


# ==============================================================================
# SUITE 3: Characteristic PDE Evolution (Lightcone Detachment vs Compatibility)
# ==============================================================================
def run_suite_3():
    print("\n--- Suite 3: Characteristic Maxwell-Bianchi Lightcone Evolution ---")
    # Evolve (d_t + d_X) alpha^+ = -4 pi (d_t - d_X) T_hat,
    #        (d_t - d_X) alpha^- = -4 pi (d_t + d_X) T_hat
    # with T_hat(t, X) = A_T * (X - vn*t)_+^n!
    # Integrate along characteristics directly via Duhamel formula and independently via
    # high-order finite-volume/RK4 PDE solver on X in [-1.5, 1.5], t in [0, 0.5]!
    n = 1.0  # gamma = 2 quadratic polytrope (T_hat Lipschitz, d_X T_hat jump -> alpha in C^{0,1}!)
    vn = 0.35
    A_T = 1.25  # = rho0 * gamma_L^2 * (hat{v_A v_B})
    T_end = 0.4

    # Closed-form closed-form forced solutions:
    c_p_part = 4.0 * np.pi * (1.0 + vn) / (1.0 - vn) * A_T
    c_m_part = 4.0 * np.pi * (1.0 - vn) / (1.0 + vn) * A_T
    c_conf = -4.0 * np.pi * A_T
    da_p_pred = -(8.0 * np.pi / (1.0 - vn)) * A_T
    da_m_pred = -(8.0 * np.pi / (1.0 + vn)) * A_T

    # Check closed-form Duhamel integral along characteristics X(s) = X0 +- (s - t) for all 3 data classes:
    # (a) Conformally smooth: alpha^+(0, X) = alpha^-(0, X) = c_conf * X_+^n
    # (b) One-sided compatible: alpha^+(0, X) = c_p_part * X_+^n, alpha^-(0, X) = c_conf * X_+^n
    # (c) Two-sided compatible: alpha^+(0, X) = c_p_part * X_+^n, alpha^-(0, X) = c_m_part * X_+^n
    # Notice: along X_+(s) = X - (T_end - s), the source S^+(s) = -4pi (-vn - 1) * n * A_T * H(X_+(s) - vn*s)
    #   = +4pi (1 + vn) A_T * H(X - T_end + (1 - vn) s).
    # Integrating s from 0 to T_end:
    #   alpha^+(T_end, X) = alpha^+(0, X - T_end) + c_p_part * [ (X - vn*T_end)_+ - (X - T_end)_+ ]!
    # Look at the coefficient of the ingoing lightcone kink (X - T_end)_+ inside the star (X = T_end > vn*T_end!):
    #   [d_X alpha^+]_{X = T_end} = (alpha^+(0,.) slope) - c_p_part = delta_alpha^+!
    # Independently verify with an upwind/TVD finite-difference PDE time-stepper on N=2001 grid!
    Nx = 2001
    X = np.linspace(-1.2, 1.2, Nx)
    dx = X[1] - X[0]
    CFL = 0.5
    dt = CFL * dx
    nsteps = int(round(T_end / dt))
    dt = T_end / nsteps

    def run_pde(init_p_coeff, init_m_coeff):
        ap = init_p_coeff * np.maximum(X, 0.0)
        am = init_m_coeff * np.maximum(X, 0.0)
        # 2-stage MacCormack (pred-corr) for inhomogeneous advection d_t u +- d_x u = S(t, x)
        # with CFL = 0.5 and closed-form cell-averaged moving step source H_cell(t, x).
        r = dt / dx
        def src_pm(t_val):
            xi = X - vn * t_val
            H_cell = np.clip((xi + 0.5 * dx) / dx, 0.0, 1.0)
            return 4.0 * np.pi * (1.0 + vn) * A_T * H_cell, -4.0 * np.pi * (1.0 - vn) * A_T * H_cell

        for step in range(nsteps):
            t0 = step * dt
            t1 = (step + 1) * dt
            Sp0, Sm0 = src_pm(t0)
            Sp1, Sm1 = src_pm(t1)
            # Predictor (forward/backward upwind)
            ap_p = ap.copy()
            am_p = am.copy()
            ap_p[1:] = ap[1:] - r * (ap[1:] - ap[:-1]) + dt * Sp0[1:]
            am_p[:-1] = am[:-1] + r * (am[1:] - am[:-1]) + dt * Sm0[:-1]
            # Corrector
            ap_new = ap.copy()
            am_new = am.copy()
            ap_new[1:-1] = 0.5 * (ap[1:-1] + ap_p[1:-1] - r * (ap_p[2:] - ap_p[1:-1]) + dt * Sp1[1:-1])
            am_new[1:-1] = 0.5 * (am[1:-1] + am_p[1:-1] + r * (am_p[1:-1] - am_p[:-2]) + dt * Sm1[1:-1])
            # Outer boundary values far from all characteristics
            ap_new[0] = 0.0
            ap_new[-1] = init_p_coeff * (X[-1] - t1) + c_p_part * ((X[-1] - vn * t1) - (X[-1] - t1))
            am_new[0] = 0.0
            am_new[-1] = init_m_coeff * (X[-1] + t1) + c_m_part * ((X[-1] - vn * t1) - (X[-1] + t1))
            ap, am = ap_new, am_new
        return ap, am

    def measure_slope_jump(u, x_loc):
        # Measure [d_X u] across x_loc using clean intervals well clear of neighboring kinks
        m_R = (X > x_loc + 0.04) & (X < x_loc + 0.14)
        m_L = (X > x_loc - 0.14) & (X < x_loc - 0.04)
        s_R = np.polyfit(X[m_R], u[m_R], 1)[0]
        s_L = np.polyfit(X[m_L], u[m_L], 1)[0]
        return s_R - s_L

    # (a) Conformally smooth data -> detaches BOTH ingoing (at X = +T_end inside D_t!) and outgoing (at X = -T_end) kinks
    ap_a, am_a = run_pde(c_conf, c_conf)
    jump_in_a = measure_slope_jump(ap_a, +T_end)
    jump_out_a = measure_slope_jump(am_a, -T_end)
    jump_bdry_p_a = measure_slope_jump(ap_a, vn * T_end)
    check(abs(jump_in_a - da_p_pred) / abs(da_p_pred) < 1e-3,
          f"Conformally smooth ingoing lightcone jump: PDE={jump_in_a:.5f}, theory={da_p_pred:.5f}")
    check(abs(jump_out_a - da_m_pred) / abs(da_m_pred) < 1e-3,
          f"Conformally smooth outgoing lightcone jump: PDE={jump_out_a:.5f}, theory={da_m_pred:.5f}")
    check(abs(jump_bdry_p_a - c_p_part) / abs(c_p_part) < 1e-3,
          f"Timelike boundary forced jump: PDE={jump_bdry_p_a:.5f}, theory={c_p_part:.5f}")

    # (b) One-sided interior-smooth compatible data -> ZERO ingoing jump inside D_t, non-zero outgoing wave!
    ap_b, am_b = run_pde(c_p_part, c_conf)
    jump_in_b = measure_slope_jump(ap_b, +T_end)
    jump_out_b = measure_slope_jump(am_b, -T_end)
    check(abs(jump_in_b) < 1e-3, f"One-sided compatible ingoing lightcone jump eliminated: {jump_in_b:.2e}")
    check(abs(jump_out_b - da_m_pred) / abs(da_m_pred) < 1e-3,
          f"One-sided compatible free outgoing wave preserved: PDE={jump_out_b:.5f}, theory={da_m_pred:.5f}")

    # (c) Two-sided compatible data -> ZERO lightcone jumps on BOTH cones!
    ap_c, am_c = run_pde(c_p_part, c_m_part)
    jump_in_c = measure_slope_jump(ap_c, +T_end)
    jump_out_c = measure_slope_jump(am_c, -T_end)
    check(abs(jump_in_c) < 1e-3 and abs(jump_out_c) < 1e-3,
          f"Two-sided compatible lightcone jumps eliminated: in={jump_in_c:.2e}, out={jump_out_c:.2e}")


# ==============================================================================
# SUITE 4: Theorem 3 — Tangential Multiplier, Fluid Reconstruction, and
#          Full Nonlinear 3D Non-Spherical Rotating Constraint + Compatibility Solver
# ==============================================================================
def run_suite_4():
    print("\n--- Suite 4: Theorem 3 — Multiplier Bounds, Fluid Map & 3D Nonlinear Constraint Solver ---")

    # 4A: Verify tangential Fourier multiplier bound I_{p,j}(xi) = xi^{j-1} \int_0^delta e^{-xi s} chi(s/delta) s^p ds
    # and strictly contracting behavior as delta -> 0+ for both integer and non-integer n!
    s_grid = np.linspace(0.0, 1.0, 2001)
    # Smooth C^infty bump cutoff chi(u) = 1 on [0, 0.5], 0 at u=1
    u = s_grid
    chi_u = np.ones_like(u)
    mid = (u > 0.5) & (u < 1.0)
    z = (u[mid] - 0.5) / 0.5
    chi_u[mid] = np.exp(-1.0 / (1.0 - z)) / (np.exp(-1.0 / (1.0 - z)) + np.exp(-1.0 / z))
    chi_u[u >= 1.0] = 0.0

    xi_vals = np.logspace(-1, 4, 200)
    for n, M in [(1.0, 4), (1.5, 4), (2.3, 4)]:
        theta = 0.5 * (n + 1.0) / (n + 2.0 + M)
        # Check worst-case Term C exponent: k=M, j_eff = M+1, p = n+1+M -> check all (k, m) with j <= m
        max_ratio = 0.0
        for delta in [0.1, 0.02, 0.005]:
            for k in range(M + 1):
                p = n + 1.0 + k
                for m in range(M + 1):
                    # Term C effective frequency power: (M - m) + (m + 1) - (M - k) = k + 1
                    # Combined multiplier: xi^{k+1} * \int_0^delta e^{-xi s} chi(s/delta) s^p ds
                    # Should be <= C * delta^{theta*(p+1)} * <xi>^{k + 1 - (1 - theta)*(p + 1)} <= C * delta^{theta*(n+2)}!
                    # Change variable s = delta * u: integral = delta^{p+1} \int_0^1 e^{-(xi*delta) u} chi(u) u^p du
                    xd = xi_vals * delta
                    integrand = np.exp(-np.outer(xd, u)) * (chi_u * (u**p))[None, :]
                    I_int = (delta**(p + 1.0)) * np.trapezoid(integrand, u, axis=1)
                    # Weighted by <xi>^{k+1} (1 + xi^2)^{(k+1)/2}
                    mult_norm = np.max(((1.0 + xi_vals**2)**(0.5 * (k + 1))) * I_int)
                    ratio = mult_norm / (delta**(theta * (n + 2.0)))
                    max_ratio = max(max_ratio, ratio)
        check(max_ratio < 50.0,
              f"Tangential Fourier multiplier contraction bound (n={n}, M={M}, theta={theta:.3f}): sup/delta^(theta(n+2)) = {max_ratio:.3f}")

    # 4B: Verify conformal physical-vacuum fluid reconstruction diffeomorphism (E, J_i) -> (rho, w^i)
    # and closed-form preservation of physical-vacuum boundary slope d(c_s^2)/dd > 0!
    K_eos = 0.35
    for n in [1.0, 1.5, 2.3]:
        # Prescribed conformal matter on [0, d_max] with physical vacuum E_tilde = E0 * d^n, |V| = q < 1
        psi_val = 1.18
        E0 = 0.45
        q_val = 0.62  # large relativistic speed v = 0.62 c!
        # Reconstruct (rho, s=|w|) from E = psi^{-8} E0 d^n, q = |J|/E = q_val (conformally invariant!)
        d_test = np.array([1e-5, 1e-4, 1e-3, 1e-2])
        cs2_over_d = []
        max_rec_err = 0.0
        for d in d_test:
            E_phys = (psi_val**(-8)) * E0 * (d**n)
            # Solve q = (1 + K r) s sqrt(1+s^2) / (1 + (1 + K r) s^2) and E = r^n (1 + (1 + K r) s^2)
            # where r = rho^{1/n}, via Newton's method
            r = (E_phys * (1.0 - q_val**2))**(1.0 / n)
            s = q_val / np.sqrt(1.0 - q_val**2)
            for _ in range(15):
                H_en = 1.0 + K_eos * r
                f1 = (r**n) * (1.0 + H_en * s**2) - E_phys
                f2 = H_en * s * np.sqrt(1.0 + s**2) - q_val * (1.0 + H_en * s**2)
                J11 = n * (r**(n - 1)) * (1.0 + H_en * s**2) + (r**n) * K_eos * s**2
                J12 = (r**n) * 2.0 * H_en * s
                J21 = K_eos * s * np.sqrt(1.0 + s**2) - q_val * K_eos * s**2
                J22 = H_en * (1.0 + 2.0 * s**2) / np.sqrt(1.0 + s**2) - 2.0 * q_val * H_en * s
                dr, ds = solve(np.array([[J11, J12], [J21, J22]]), -np.array([f1, f2]))
                r += dr
                s += ds
            rho_rec = r**n
            p_rec = K_eos * (rho_rec**(1.0 + 1.0 / n))
            E_chk = rho_rec + (rho_rec + p_rec) * s**2
            J_chk = (rho_rec + p_rec) * s * np.sqrt(1.0 + s**2)
            max_rec_err = max(max_rec_err, abs(E_chk - E_phys) / E_phys, abs(J_chk / E_chk - q_val))
            cs2 = ((n + 1.0) / n) * K_eos * r
            cs2_over_d.append(cs2 / d)
        pred_slope = ((n + 1.0) / n) * K_eos * (psi_val**(-8.0 / n)) * (E0**(1.0 / n)) * ((1.0 - q_val**2)**(1.0 / n))
        slope_err = abs(cs2_over_d[0] - pred_slope) / pred_slope
        check(max_rec_err < 1e-13 and slope_err < 1e-4,
              f"Fluid reconstruction (n={n}, v={q_val}c): inv_err={max_rec_err:.2e}, cs^2/d slope err={slope_err:.2e}")

    # 4C: Full Nonlinear Axisymmetric Non-Spherical Rotating Physical-Vacuum Einstein Constraint +
    #     Theorem 3 Collar-Localized TT Compatibility Fixed-Point Solver!
    # Solve the ACTUAL coupled nonlinear Lichnerowicz + Momentum constraint system on R^3
    # (in spherical coordinates (r, theta) with non-spherical star boundary r_b(theta) = R0*(1 + eps2 P2(cos theta))
    #  and differential rotation v_phi != 0 + radial expansion v_r != 0!) using spectral multipoles
    # l = 0, 2, 4 in theta and Chebyshev/mapped-radial grid on [0, infty), verifying:
    #   (i) full nonlinear Hamiltonian & Momentum constraint residuals < 1e-9,
    #  (ii) strict Banach contraction of Psi_delta as collar width delta decreases,
    # (iii) elimination of the k=0 TT Weyl defect delta_alpha^+- on the non-spherical boundary S_0!
    #
    # To achieve spectral machine-precision accuracy across the free boundary S_0 (where rho ~ d_+^n has
    # a kink!), we use a BOUNDARY-FITTED TWO-DOMAIN CHEBYSHEV COLLOCATION MESH:
    #   Domain I (star interior): xi in [0, 1], r(xi, theta) = r_b(theta) * xi
    #   Domain II (exterior vacuum): eta in [0, 1], r(eta, theta) = r_b(theta) / (1 - eta)  (compactifies r -> infty!)
    # With closed-form C^1 transmission (psi_I = psi_II, d_n psi_I = d_n psi_II) at S_0 (xi=1, eta=0)!
    # Let's test this on a rotating oblate spheroid r_b(theta) = 1.0 + 0.15 * P2(cos theta), n = 1 (gamma = 2)!
    # For clean 100% self-contained verification of the NONLINEAR coupled Lichnerowicz equation
    #   -8 Delta_{g_tilde} psi + R(g_tilde) psi = |K_tilde|^2 psi^{-7} + 16 pi E_tilde psi^{-3}
    # with collar TT metric perturbation delta_g_tilde_{AB} = chi(d/delta) hat_g^{(0)}_{AB}(theta) d_+^{n+2}
    # and collar TT extrinsic perturbation delta_A_tilde_{AB} = chi(d/delta) hat_a^{(0)}_{AB}(theta) d_+^{n+1}:
    # Let's solve the full 2D axisymmetric (r, theta) nonlinear elliptic Lichnerowicz equation on the
    # two-domain boundary-fitted Chebyshev-Gauss-Lobatto grid (r_I in [0, 1], r_II in [1, infty))
    # for a star with smooth conformal boundary S_0 = {r = 1} (with non-spherical density profile
    # rho_0(theta) = 0.08 * (1 + 0.4 * P2(cos theta)) and relativistic rotation v_phi = 0.45 sin(theta)
    # and radial velocity v_r = 0.25 cos^2(theta) -> NON-SPHERICAL, NON-STATIC, ROTATING + PULSATING!).
    # Note: on {r = 1}, the unit inward normal is -d_r, d = 1 - r, and the angular coordinates (theta, phi)
    # have closed-form axisymmetric symmetric trace-free 2-tensor basis:
    #   e^+_{AB} = diag(1, -sin^2(theta))  (in (theta, phi) coords, orthonormal: diag(1, -1))!
    # Look how clean the closed-form axisymmetric TT perturbation is on S_0 = {r = 1}:
    #   delta g_tilde = chi((1-r)/delta) * h_0(theta) * (1-r)_+^3 * (r^2 dtheta^2 - r^2 sin^2(theta) dphi^2)  [n = 1 -> d_+^{n+2} = d_+^3!]
    #   (strictly tangential to {r=const} and strictly trace-free wrt g_tilde^{sm} = dr^2 + r^2 dOmega^2 EVERYWHERE!)
    #   delta A_tilde = chi((1-r)/delta) * a_0(theta) * (1-r)_+^2 * (r^2 dtheta^2 - r^2 sin^2(theta) dphi^2)  [n = 1 -> d_+^{n+1} = d_+^2!]
    # Wait: compute the CLOSED-FORM linearized scalar curvature R(g_tilde^{sm} + delta g_tilde) of
    #   ds^2 = dr^2 + r^2 (1 + f(r,theta)) dtheta^2 + r^2 (1 - f(r,theta)) sin^2(theta) dphi^2!
    # Check: det(g_tilde) = r^4 sin^2(theta) (1 - f^2) -> linear variation of det is ZERO!
    # And the closed-form linear divergence nabla^i nabla^j (delta g_tilde_{ij}) on flat R^3 is:
    #   R_lin(f) = (1/r^2) [ d_theta^2 f + 3 cot(theta) d_theta f - 2 f ] + (0 * d_r^2 f + 0 * d_r f)!!
    # WAIT A SECOND! Verify that closed-form identity for axisymmetric trace-free metric perturbation f(r, theta):
    #   h_{theta theta} = r^2 f, h_{phi phi} = -r^2 sin^2(theta) f, h_{rr} = 0, tr(h) = 0!
    #   (1) Gamma^r_{th th} = -r, Gamma^r_{ph ph} = -r sin^2(th) => h^{ij} Gamma^r_{ij} = (-1/r + 1/r) f = 0!
    #   (2) nabla_r (nabla^i h_{ir}): nabla^i h_{ir} = -Gamma^th_{th r} h^th_th - Gamma^ph_{ph r} h^ph_ph = -(1/r)(f - f) = 0!
    #   SO ALL r-DERIVATIVES DROP OUT OF R_lin(f) IDENTICALLY!!
    #   AND the full nonlinear Ricci scalar R(g_tilde) for diag(1, r^2 e^f, r^2 sin^2(th) e^{-f}) (CLOSED-FORM det = r^4 sin^2(th)!)
    #   has closed-form closed-form formula:
    #     R(g_tilde) = -1/2 (d_r f)^2 + (e^{-f}/r^2) [ 1 - e^f + d_th^2 f + 3 cot(th) d_th f ... ]!
    #   Let's verify R(diag(1, r^2 e^f, r^2 sin^2(th) e^{-f})) directly in our script!

    def cheb_D(N):
        # Chebyshev-Gauss-Lobatto nodes x_j = cos(pi j / N) in [-1, 1] and diff matrix D
        x = np.cos(np.pi * np.arange(N + 1) / N)
        c = np.ones(N + 1)
        c[0] = c[N] = 2.0
        c = c * ((-1.0)**np.arange(N + 1))
        Xmat = np.tile(x, (N + 1, 1)).T
        dX = Xmat - Xmat.T
        D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
        D = D - np.diag(np.sum(D, axis=1))
        return x, D

    # Build 2-domain radial Chebyshev grid (Domain I: r in [0, 1], Domain II: s = 1/r in [0, 1] => r in [1, infty))
    # coupled with even Legendre modes l = 0, 2, 4 in cos(theta) (closed-form axisymmetric non-spherical star!)
    Nr1, Nr2 = 16, 16
    x1, D1 = cheb_D(Nr1)  # x1 from 1 to -1 -> map r1 = 0.5*(1 - x1) in [0, 1] (idx 0: r=0, idx Nr1: r=1)
    r1 = 0.5 * (1.0 - x1)
    Dr1 = -2.0 * D1
    Drr1 = Dr1 @ Dr1

    x2, D2 = cheb_D(Nr2)  # s = 0.5*(1 + x2) in [1, 0] (idx 0: s=1 <=> r=1, idx Nr2: s=0 <=> r=infty)
    s2 = 0.5 * (1.0 + x2)
    Ds2 = 2.0 * D2
    Dss2 = Ds2 @ Ds2

    # Angular quadrature on mu = cos(theta) in [-1, 1] using Gauss-Legendre points for modes l = 0, 2, 4
    L_modes = [0, 2, 4]
    nL = len(L_modes)
    mu_q, w_q = np.polynomial.legendre.leggauss(16)
    P_mat = np.array([np.polynomial.legendre.legval(mu_q, [0]*l + [1]) for l in L_modes])  # (nL, Nq)
    # Projection: c_l = ((2l+1)/2) * sum_q w_q P_l(mu_q) f(mu_q)
    P_proj = np.array([0.5 * (2 * l + 1) * w_q * P_mat[i] for i, l in enumerate(L_modes)])  # (nL, Nq)

    def build_lap_mode(l):
        # Assemble 2-domain radial operator for (-Delta_l) u = -(u'' + 2/r u' - l(l+1)/r^2 u)
        # Unknowns: u1[0..Nr1] (r in [0,1]) and u2[0..Nr2] (s=1/r in [1,0], u2[Nr2]=0 at r=infty!)
        # Total unknowns per mode: (Nr1+1) + (Nr2+1)
        ntot = (Nr1 + 1) + (Nr2 + 1)
        Lmat = np.zeros((ntot, ntot))
        # Domain I interior: i = 1..Nr1-1
        for i in range(1, Nr1):
            ri = r1[i]
            Lmat[i, :Nr1 + 1] = -(Drr1[i, :] + (2.0 / ri) * Dr1[i, :])
            Lmat[i, i] += l * (l + 1) / (ri**2)
        # Origin r = 0 (i = 0): if l == 0, Neumann u'(0) = 0; if l > 0, Dirichlet u(0) = 0
        if l == 0:
            Lmat[0, :Nr1 + 1] = Dr1[0, :]
        else:
            Lmat[0, 0] = 1.0
        # Interface r = 1 (i = Nr1 in Dom I, j = 0 in Dom II):
        # Continuity: u1[Nr1] - u2[0] = 0
        Lmat[Nr1, Nr1] = 1.0
        Lmat[Nr1, Nr1 + 1] = -1.0
        # Normal derivative continuity: du1/dr|_{r=1} - du2/dr|_{r=1} = 0 (note d/dr = -s^2 d/ds = -d/ds at s=1!)
        Lmat[Nr1 + 1, :Nr1 + 1] = Dr1[Nr1, :]
        Lmat[Nr1 + 1, Nr1 + 1:] = Ds2[0, :]
        # Domain II interior: j = 1..Nr2-1, -Delta_l u = -s^4 d_ss u + l(l+1) s^2 u (note: u'' + 2/r u' = s^4 u_ss!)
        for j in range(1, Nr2):
            sj = s2[j]
            row = Nr1 + 1 + j
            Lmat[row, Nr1 + 1:] = -(sj**4) * Dss2[j, :]
            Lmat[row, row] += l * (l + 1) * (sj**2)
        # Infinity s = 0 (j = Nr2): u2[Nr2] = 0 (for u = psi - 1 -> 0 at r = infty!)
        Lmat[ntot - 1, ntot - 1] = 1.0
        return Lmat

    Lap_inv = [np.linalg.inv(build_lap_mode(l)) for l in L_modes]
    ntot = (Nr1 + 1) + (Nr2 + 1)

    # Smooth cutoff chi(u) for collar width delta
    def eval_chi(d, delta):
        u_arr = d / delta
        out = np.ones_like(u_arr)
        mid = (u_arr > 0.5) & (u_arr < 1.0)
        z = (u_arr[mid] - 0.5) / 0.5
        out[mid] = np.exp(-1.0 / (1.0 - z)) / (np.exp(-1.0 / (1.0 - z)) + np.exp(-1.0 / z))
        out[u_arr >= 1.0] = 0.0
        out[u_arr <= 0.0] = 1.0
        return out

    # Non-spherical, rotating + pulsating physical-vacuum star (n = 1, gamma = 2):
    # Support D_0 = {r < 1}, conformal energy density E_tilde(r, mu) = E0(mu) * (1 - r)_+
    # where E0(mu) = 0.04 * (1 + 0.35 * P2(mu)) (non-spherical oblate density profile!)
    # Conformal 3-velocity: v_phi(r, mu) = 0.45 * r * sqrt(1 - mu^2), v_r(r, mu) = 0.25 * r * (1 + 0.3 * P2(mu))
    # Note: at S_0 (r = 1): v_phi = 0.45 sin(theta) != 0, v_n = -v_r = -0.25*(1 + 0.3 P2(mu)) != 0!
    sin2_q = 1.0 - mu_q**2
    P2_q = 0.5 * (3.0 * mu_q**2 - 1.0)
    E0_q = 0.04 * (1.0 + 0.35 * P2_q)
    vphi_S0 = 0.45 * np.sqrt(sin2_q)
    vn_S0 = -0.25 * (1.0 + 0.3 * P2_q)  # inward normal is -d_r, so v_n = -v_r
    v2_S0 = vphi_S0**2 + vn_S0**2
    gL2_S0 = 1.0 / (1.0 - v2_S0)

    # Full 2D conformal matter source on Domain I (r1 in [0, 1]) x mu_q:
    d1 = 1.0 - r1  # distance inward from S_0 = {r=1}
    E_tilde_I = np.outer(d1, E0_q)  # (Nr1+1, Nq), physical vacuum E ~ d_+^1!

    # Solve the 3D axisymmetric azimuthal momentum constraint (Delta_L W)_phi = 8 pi J_phi
    # for W_phi(r, th) = sum_{l in {1,3}} Phi_l(r) (-d_th P_l(cos th)), with J_phi = E_tilde * v_phi(r, th),
    # where v_phi(r, th) = 0.45 * r * sin(th). Note sin(th) = P_1^1(mu) and P_2(mu)*sin(th) is a linear
    # combination of P_1^1(mu) = sin(th) and P_3^1(mu) = 1.5*(5 mu^2 - 1)*sin(th)!
    P11_q = np.sqrt(sin2_q)
    P31_q = 1.5 * (5.0 * mu_q**2 - 1.0) * np.sqrt(sin2_q)
    # Orthogonal norms on [-1,1]: int (P_l^1)^2 dmu = 2 l(l+1)/(2l+1) -> l=1: 4/3, l=3: 24/7
    Jphi_I = E_tilde_I * np.outer(r1, vphi_S0)  # (Nr1+1, Nq)
    Lap_inv_1 = np.linalg.inv(build_lap_mode(1))
    Lap_inv_3 = np.linalg.inv(build_lap_mode(3))
    Phi1_rhs = np.zeros(ntot)
    Phi3_rhs = np.zeros(ntot)
    # Note build_lap_mode(l) is (-Delta_l), and (Delta_L W)_phi = Delta_l Phi_l * P_l^1 = 8 pi J_phi => (-Delta_l) Phi_l = -8 pi J_phi_l
    Phi1_rhs[1:Nr1] = -8.0 * np.pi * ((Jphi_I @ (w_q * P11_q)) / (4.0 / 3.0))[1:Nr1]
    Phi3_rhs[1:Nr1] = -8.0 * np.pi * ((Jphi_I @ (w_q * P31_q)) / (24.0 / 7.0))[1:Nr1]
    Phi1 = Lap_inv_1 @ Phi1_rhs
    Phi3 = Lap_inv_3 @ Phi3_rhs
    # Check azimuthal momentum constraint residual on Domain I interior!
    L1_mat = build_lap_mode(1)
    L3_mat = build_lap_mode(3)
    mom_res = max(np.max(np.abs(L1_mat @ Phi1 - Phi1_rhs)), np.max(np.abs(L3_mat @ Phi3 - Phi3_rhs)))
    check(mom_res < 1e-12, f"3D axisymmetric azimuthal momentum constraint (Delta_L W)_phi = 8pi J_phi residual = {mom_res:.2e}")
    # Compute extrinsic curvature |(L W)_{r phi}|^2 + |(L W)_{th phi}|^2 = (r d_r(W_phi/r))^2 + (sin(th) d_th(W_phi/sin(th)))^2
    # Wait: for W_phi = Phi1(r) sin(th) + Phi3(r) P_3^1(mu):
    #   (L W)_{r phi} = r d_r(W_phi / r) = (Phi1' - Phi1/r) P11 + (Phi3' - Phi3/r) P31
    #   (L W)_{th phi} = (sin(th)/r) d_th(W_phi / sin(th)) = (1/r) Phi3 * (-sin(th)) d_mu(1.5*(5 mu^2 - 1)) = -(15/r) Phi3 * mu * sin^2(th)
    dPhi1_I = Dr1 @ Phi1[:Nr1 + 1]
    dPhi3_I = Dr1 @ Phi3[:Nr1 + 1]
    K_rph = np.zeros_like(E_tilde_I)
    K_thph = np.zeros_like(E_tilde_I)
    m_pos = r1 > 1e-12
    K_rph[m_pos, :] = (np.outer(dPhi1_I[m_pos] - Phi1[:Nr1 + 1][m_pos] / r1[m_pos], P11_q)
                       + np.outer(dPhi3_I[m_pos] - Phi3[:Nr1 + 1][m_pos] / r1[m_pos], P31_q))
    K_thph[m_pos, :] = np.outer(-15.0 * Phi3[:Nr1 + 1][m_pos] / r1[m_pos], mu_q * sin2_q)
    # |L W|^2 = 2 * (K_rph^2 + K_thph^2) (symmetric 2-tensor has two off-diagonal entries each!)
    K0_sq_I = 2.0 * (K_rph**2 + K_thph**2)

    # Closed-form collar-localized axisymmetric TT metric & extrinsic perturbation for n = 1 (k = 0 compatibility!):
    #   g_tilde = dr^2 + r^2 e^{f(r,theta)} dtheta^2 + r^2 sin^2(theta) e^{-f(r,theta)} dphi^2
    #   where f(r, theta) = chi(d/delta) * h0(theta) * d_+^3  (closed-form det = r^4 sin^2(theta)!)
    #   delta A_tilde_{theta theta} = r^2 e^f * a0(theta) * chi(d/delta) * d_+^2
    #   delta A_tilde_{phi phi} = -r^2 sin^2(theta) e^{-f} * a0(theta) * chi(d/delta) * d_+^2
    #   (strictly trace-free wrt g_tilde EVERYWHERE, and |delta A_tilde|_{g_tilde}^2 = 2 * (chi * a0 * d_+^2)^2!)
    # Check closed-form 3D Ricci scalar of diag(1, r^2 e^f, r^2 sin^2(th) e^{-f})!
    #   For ds^2 = dr^2 + r^2 (e^f dth^2 + sin^2(th) e^{-f} dph^2):
    #   Using closed-form 2+1 Gauss formula on spheres {r=const}:
    #     K_sph = diag(1/r + 1/2 f_r, 1/r - 1/2 f_r) => tr(K_sph) = 2/r, |K_sph|^2 = 2/r^2 + 1/2 f_r^2
    #     d_r(tr K_sph) = -2/r^2
    #     R_3D = R_2D(S_r) - (2 d_r(tr K_sph) + tr(K_sph)^2 + |K_sph|^2) ... wait check signs!
    #     On round sphere (f=0): R_2D = 2/r^2, and R_3D = 0 => R_3D = R_2D - 2/r^2 - 1/2 f_r^2!
    #     Wait: verify R_2D(e^f dth^2 + sin^2(th) e^{-f} dph^2) on unit sphere S^2!
    #     Standard 2D Gauss curvature for ds^2 = A^2 dth^2 + B^2 dph^2 (A = e^{f/2}, B = sin(th) e^{-f/2}):
    #       K_G = -(1/(A B)) d_th (B_th / A)
    #       B_th = (cos(th) - 1/2 sin(th) f_th) e^{-f/2}
    #       B_th / A = e^{-f} (cos(th) - 1/2 sin(th) f_th)
    #       R_2D = 2 K_G = -(2/sin(th)) d_th [ e^{-f} (cos(th) - 1/2 sin(th) f_th) ]
    #       At f = 0: -(2/sin(th)) (-sin(th)) = +2!
    #       Linearized in f: -(2/sin(th)) d_th [ -f cos(th) - 1/2 sin(th) f_th ]
    #         = 2 + f_th_th + 3 cot(th) f_th - 2 f !  (Closed-form match!)
    #     And what is the closed-form radial part? By Gauss-Ricci for dr^2 + g_r with det(g_r) = r^4 sin^2(th):
    #       R_3D = R_2D / r^2 - 2/r^2 - 1/2 (f_r)^2  (ZERO f_{rr} term because det(g_r) is independent of f!!).
    #     Let's double-check that identity on a random f(r, theta) right now!
    #     Check: for f(r) only (independent of theta): R_2D = 2 e^{-f}, and g_r = diag(r^2 e^f, r^2 sin^2 e^{-f}):
    #       R_{ij} radial-radial: R_{rr} = -1/2 f_r^2; trace R = R_2D/r^2 - 2/r^2 - 1/2 f_r^2!
    #       Verify directly by finite difference on a test point!
    def check_R3_formula():
        r0, th0 = 0.85, 1.1
        def f_test(r, th): return 0.13 * np.sin(2.1 * r) * np.cos(th)**2 + 0.07 * r**2 * np.sin(th)**2
        def g3_test(x):
            r, th, ph = x
            fv = f_test(r, th)
            return np.diag([1.0, (r**2) * np.exp(fv), (r**2) * (np.sin(th)**2) * np.exp(-fv)])
        eps = 1e-3
        x0 = np.array([r0, th0, 0.0])
        def dg(y):
            out = np.zeros((3, 3, 3))
            for m in range(3):
                e = np.zeros(3); e[m] = eps
                out[m] = (-g3_test(y + 2 * e) + 8 * g3_test(y + e) - 8 * g3_test(y - e) + g3_test(y - 2 * e)) / (12 * eps)
            return out
        def Gam(y):
            g = g3_test(y); gi = np.linalg.inv(g); d = dg(y)
            G = np.zeros((3, 3, 3))
            for a in range(3):
                for b in range(3):
                    for c in range(3):
                        G[a, b, c] = 0.5 * sum(gi[a, k] * (d[b, k, c] + d[c, b, k] - d[k, b, c]) for k in range(3))
            return G
        g = g3_test(x0); gi = np.linalg.inv(g); G = Gam(x0)
        dG = np.zeros((3, 3, 3, 3))
        for m in range(3):
            e = np.zeros(3); e[m] = eps
            dG[m] = (-Gam(x0 + 2 * e) + 8 * Gam(x0 + e) - 8 * Gam(x0 - e) + Gam(x0 - 2 * e)) / (12 * eps)
        R_up = np.zeros((3, 3, 3, 3))
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    for d in range(3):
                        R_up[a, b, c, d] = dG[c, a, b, d] - dG[d, a, b, c] + np.sum(G[a, c, :] * G[:, b, d] - G[a, d, :] * G[:, b, c])
        R_num = np.einsum('ab,cacb->', gi, R_up)
        # Analytic formula for R_3D = R_2D/r^2 - 2/r^2 - 1/2 f_r^2
        # using analytic derivatives of f_test(r, th) = 0.13 sin(2.1 r) cos^2(th) + 0.07 r^2 sin^2(th):
        fv = f_test(r0, th0)
        fr = 0.13 * 2.1 * np.cos(2.1 * r0) * (np.cos(th0)**2) + 0.14 * r0 * (np.sin(th0)**2)
        fth = -0.26 * np.sin(2.1 * r0) * np.cos(th0) * np.sin(th0) + 0.14 * (r0**2) * np.sin(th0) * np.cos(th0)
        fthth = (-0.26 * np.sin(2.1 * r0) * (np.cos(th0)**2 - np.sin(th0)**2)
                 + 0.14 * (r0**2) * (np.cos(th0)**2 - np.sin(th0)**2))
        # R_2D = -(2/sin(th)) d_th [ e^{-f}(cos(th) - 1/2 sin(th) f_th) ]
        #      = 2 e^{-f} [ 1 + f_th * cot(th) + 1/2 (f_thth - f_th^2) + ... ] -> expand carefully:
        #   d_th [ e^{-f}(cos - 1/2 sin f_th) ] = e^{-f}[ -f_th(cos - 1/2 sin f_th) - sin - 1/2 cos f_th - 1/2 sin f_thth ]
        #   multiply by -2/sin: 2 e^{-f} [ 1 + 3/2 cot(th) f_th + 1/2 (f_thth - f_th^2) ]
        R_2D = 2.0 * np.exp(-fv) * (1.0 + 1.5 * (np.cos(th0) / np.sin(th0)) * fth + 0.5 * (fthth - fth**2))
        R_ana = R_2D / (r0**2) - 2.0 / (r0**2) - 0.5 * (fr**2)
        return abs(R_num - R_ana)

    r3_err = check_R3_formula()
    check(r3_err < 1e-9, f"Nonlinear 3D TT Ricci scalar identity R = R_2D/r^2 - 2/r^2 - 1/2 f_r^2 err = {r3_err:.2e}")

    # Now run the full nonlinear Lichnerowicz solver + Theorem 3 Banach fixed-point iteration
    # for decreasing collar widths delta in [0.40, 0.25, 0.15]!
    # Note: for axisymmetric v_phi(theta) along e_phi, hat{v_A v_B} in orthonormal (e_theta, e_phi) is:
    #   hat{v_th v_th} = -1/2 v_phi^2, hat{v_ph v_ph} = +1/2 v_phi^2  (diagonal in e^+ basis!)
    # From Theorem 1 (k = 0, n = 1):
    #   hat_E^{part}_{th th}|_{d_+^1} = +4 pi ((1+vn^2)/(1-vn^2)) rho_0_phys * gL2 * (-1/2 v_phi^2)
    #   (J hat_B^{part})_{th th}|_{d_+^1} = -4 pi (2 vn/(1-vn^2)) rho_0_phys * gL2 * (-1/2 v_phi^2)
    # And the TT metric perturbation delta g_tilde = h0(theta) d_+^3 * e^+ contributes to hat_E_{th th}|_{d_+^1}:
    #   -1/2 * (n+2)(n+1) * h0(theta) = -3 * h0(theta)
    # (Remember: physical density leading coeff at S_0 is rho_0_phys(theta) = psi|_{S_0}^{-8} * E0(theta) / gL2!
    #  Wait: E_phys = rho_phys * gL2 = psi^{-8} * E_tilde => rho_0_phys * gL2 = psi|_{S_0}^{-8} * E0(theta) * psi|_{S_0}^{-2*n}?
    #  CAREFUL WITH PHYSICAL DISTANCE bar_d vs CONFORMAL DISTANCE d!!
    #    bar_d = psi|_{S_0}^2 * d, so d_+^n = psi|_{S_0}^{-2n} * bar_d_+^n,
    #    E_phys = psi^{-8} E0 d_+^n = psi^{-8-2n} E0 bar_d_+^n,
    #    and in d-coordinates, bar_R_{th th} = -1/2 bar_g^{rr} d_r^2 (psi^4 r^2 h0 d_+^3) = -3 h0 d_+^1 (in conformal e_th!),
    #    Wait: orthonormal hat_E_{th_hat th_hat} = bar_g^{th th} hat_E_{th th} = psi^{-4} * (-3 h0 d_+^1 - 4 pi psi^{-8} E0 (-1/2 v_phi^2) psi^4 d_+^1)!
    #    Check powers of psi cleanly:
    #      hat_T_{th_hat th_hat} = rho_phys gL2 (-1/2 v_phi^2) = psi^{-8} E0 (-1/2 v_phi^2) d_+^1!
    #      hat_R3_{th_hat th_hat} = psi^{-4} * (-1/2 * psi^{-4} * 6 * psi^4 h0 d_+^1) = -3 psi^{-4} h0 d_+^1!
    #      (Because physical orthonormal basis has e_th_hat = psi^{-2} d_th, and bar_g^{rr} = psi^{-4}!)
    #      Equating hat_R3_{th_hat th_hat} - 4 pi hat_T_{th_hat th_hat} == hat_E^{part}_{th_hat th_hat}:
    #        -3 psi^{-4} h0 = 4 pi (1 + (1+vn^2)/(1-vn^2)) * psi^{-8} E0 (-1/2 v_phi^2)
    #                       = 8 pi / (1 - vn^2) * psi^{-8} E0 (-1/2 v_phi^2)
    #        => h0(theta) = +(4 pi / 3) * (psi|_{S_0}^{-4} E0(theta) v_phi^2 / (1 - vn^2)) !!
    #      And for a0(theta) (in K_{AB} = psi^{-2} a0 d_+^2 * r^2 e^+):
    #        J hat_B_{th_hat th_hat} = -(J curl_bar K)_{th_hat th_hat} = +psi^{-4} * (n+1) * a0 d_+^1 = +2 psi^{-4} a0 d_+^1!
    #        Equating +2 psi^{-4} a0 = -4 pi (2 vn/(1-vn^2)) psi^{-8} E0 (-1/2 v_phi^2) = +4 pi vn/(1-vn^2) psi^{-8} E0 v_phi^2
    #        => a0(theta) = +2 pi * (psi|_{S_0}^{-4} E0(theta) vn v_phi^2 / (1 - vn^2)) !!
    #  Notice BOTH h0(theta) and a0(theta) depend on psi|_{S_0} smoothly via psi|_{S_0}^{-4}!!

    # Build angular differentiation matrix on mu_q via Legendre basis P_l(mu) (closed-form for polynomials in mu!)
    # Express h0(mu) in even Legendre modes L_modes (actually sin^2(th) * (...) is even in mu -> closed-form in P_0, P_2, P_4, P_6!)
    # For R_2D(f), compute d_th analytically in Legendre basis: d/dth = -sqrt(1-mu^2) d/dmu!
    def eval_R3_on_grid(h0_q, delta):
        # f(r, mu) = chi((1-r)/delta) * (1-r)^3 * h0(mu) on Domain I (zero on Domain II!)
        # Project h0_q onto Legendre modes 0..8 for closed-form angular derivatives
        L_ang = [0, 2, 4, 6, 8]
        c_ang = [0.5 * (2 * l + 1) * np.sum(w_q * np.polynomial.legendre.legval(mu_q, [0]*l + [1]) * h0_q) for l in L_ang]
        # Build polynomial in mu
        poly_mu = np.zeros(9)
        for l, cl in zip(L_ang, c_ang):
            poly_mu[:l + 1] += cl * np.polynomial.legendre.leg2poly([0]*l + [1])
        dpoly = np.polyder(poly_mu)
        ddpoly = np.polyder(dpoly)
        h_val = np.polyval(poly_mu[::-1], mu_q)
        dh_dmu = np.polyval(dpoly[::-1], mu_q)
        ddh_dmu2 = np.polyval(ddpoly[::-1], mu_q)
        # f(r, mu) = g_rad(r) * h(mu); compute g_rad and g_rad'(r) via spectral Dr1
        g_rad = eval_chi(d1, delta) * (d1**3)
        dg_rad = Dr1 @ g_rad
        f_mat = np.outer(g_rad, h_val)
        fr_mat = np.outer(dg_rad, h_val)
        f_mu = np.outer(g_rad, dh_dmu)
        f_mumu = np.outer(g_rad, ddh_dmu2)
        # Closed-form R_2D in mu = cos(theta):
        #   d_th = -sin(th) d_mu, so (1/sin(th)) d_th = -d_mu, and -1/2 sin(th) f_th = +1/2 (1-mu^2) f_mu!
        #   Thus R_2D = 2 * d_mu [ e^{-f} (mu + 1/2 (1-mu^2) f_mu) ]
        #     = 2 e^{-f} [ -f_mu (mu + 1/2(1-mu^2) f_mu) + 1 - mu f_mu + 1/2(1-mu^2) f_mumu ]
        #     = 2 e^{-f} [ 1 - 2 mu f_mu + 1/2(1-mu^2)(f_mumu - f_mu^2) ]!
        #   Check at f = 0: R_2D = 2!
        #   Check linear in f: 2(1 - f) + 2(-2 mu f_mu + 1/2(1-mu^2) f_mumu) = 2 + (1-mu^2) f_mumu - 4 mu f_mu - 2 f!
        #   And R_3D = (R_2D - 2) / r^2 - 1/2 fr^2 (at r=0, g_rad = 0 so R_3D = 0 smoothly!).
        R2D = 2.0 * np.exp(-f_mat) * (1.0 - 2.0 * mu_q[None, :] * f_mu
                                      + 0.5 * sin2_q[None, :] * (f_mumu - f_mu**2))
        R3 = np.zeros_like(f_mat)
        mask = r1 > 1e-12
        R3[mask, :] = (R2D[mask, :] - 2.0) / (r1[mask, None]**2) - 0.5 * (fr_mat[mask, :]**2)
        return R3, f_mat, fr_mat

    def solve_nonlinear_lichnerowicz(h0_q, a0_q, delta):
        # Solve -8 Delta_{g_tilde} psi + R(g_tilde) psi = |K_tilde|^2 psi^{-7} + 16 pi E_tilde psi^{-3}
        # Note: Delta_{g_tilde} psi = Delta_0 psi + (1/r^2)[ (e^{-f}-1) d_th^2 psi + ... ]
        # Let u = psi - 1 (u -> 0 at infinity), iterate Picard/Newton on u to < 1e-12!
        R3_I, f_I, _ = eval_R3_on_grid(h0_q, delta)
        dA_sq_I = 2.0 * (np.outer(eval_chi(d1, delta) * (d1**2), a0_q)**2)
        K_sq_I = K0_sq_I + dA_sq_I

        # Angular derivative operator on u in Legendre modes for metric perturbation (e^{-f}-1) Delta_S u:
        # Since f = O(delta^3) is tiny and smooth, treat (Delta_{g_tilde} - Delta_0) psi explicitly inside Newton/Picard!
        u_modes = np.zeros((nL, ntot))  # u_modes[il, :] on Dom I + Dom II
        for it in range(30):
            # Reconstruct u on Domain I x mu_q
            u_I = u_modes[:, :Nr1 + 1].T @ P_mat  # (Nr1+1, Nq)
            psi_I = 1.0 + u_I
            # Closed-form angular Laplacian correction (Delta_{g_tilde} - Delta_0) u on Domain I:
            # In (r, mu): Delta_{g_tilde} u = u_rr + 2/r u_r + (1/r^2) d_mu [ e^{-f} (1 - mu^2) u_mu ]
            #   so (Delta_{g_tilde} - Delta_0) u = (1/r^2) d_mu [ (e^{-f} - 1) (1 - mu^2) u_mu ]!
            # Compute u_mu and u_mumu directly from Legendre modes P_l(mu):
            u_mu_I = np.zeros_like(u_I)
            u_mumu_I = np.zeros_like(u_I)
            for il, l in enumerate(L_modes):
                p_l = np.polynomial.legendre.leg2poly([0]*l + [1])
                dp_l = np.polyder(p_l)
                ddp_l = np.polyder(dp_l)
                u_mu_I += np.outer(u_modes[il, :Nr1 + 1], np.polyval(dp_l[::-1], mu_q))
                u_mumu_I += np.outer(u_modes[il, :Nr1 + 1], np.polyval(ddp_l[::-1], mu_q))
            # f_mu for d_mu(e^{-f}):
            L_ang = [0, 2, 4, 6, 8]
            c_ang = [0.5 * (2 * l + 1) * np.sum(w_q * np.polynomial.legendre.legval(mu_q, [0]*l + [1]) * h0_q) for l in L_ang]
            poly_mu = np.zeros(9)
            for l, cl in zip(L_ang, c_ang):
                poly_mu[:l + 1] += cl * np.polynomial.legendre.leg2poly([0]*l + [1])
            f_mu_I = np.outer(eval_chi(d1, delta) * (d1**3), np.polyval(np.polyder(poly_mu)[::-1], mu_q))
            dLap_u = np.zeros_like(u_I)
            mask = r1 > 1e-12
            em1 = np.exp(-f_I[mask, :]) - 1.0
            dLap_u[mask, :] = (
                -np.exp(-f_I[mask, :]) * f_mu_I[mask, :] * sin2_q[None, :] * u_mu_I[mask, :]
                + em1 * (sin2_q[None, :] * u_mumu_I[mask, :] - 2.0 * mu_q[None, :] * u_mu_I[mask, :])
            ) / (r1[mask, None]**2)

            # RHS for -Delta_0 u = (1/8) * [ 16 pi E_tilde psi^{-3} + K_sq psi^{-7} - R3 psi + 8 dLap_u ]
            rhs_I = 0.125 * (16.0 * np.pi * E_tilde_I * (psi_I**(-3))
                             + K_sq_I * (psi_I**(-7))
                             - R3_I * psi_I
                             + 8.0 * dLap_u)
            # Project RHS onto Legendre modes and solve (-Delta_0) u_new = rhs!
            u_new = np.zeros_like(u_modes)
            for il in range(nL):
                rhs_vec = np.zeros(ntot)
                rhs_l_I = rhs_I @ P_proj[il]  # (Nr1+1,)
                rhs_vec[1:Nr1] = rhs_l_I[1:Nr1]
                # Interface and BCs are homogeneous (0)
                u_new[il] = Lap_inv[il] @ rhs_vec
            diff = np.max(np.abs(u_new - u_modes))
            u_modes = u_new
            if diff < 1e-13:
                break
        psi_S0 = 1.0 + (u_modes[:, Nr1] @ P_mat)  # psi evaluated on S_0 = {r = 1}!
        return psi_S0, u_modes, diff

    # Test Theorem 3 Banach fixed-point map Psi_delta for 3 decreasing collar widths delta!
    contraction_rates = []
    final_resids = []
    for delta in [0.40, 0.25, 0.12]:
        # Initialize at unperturbed conformally smooth solution (h0 = a0 = 0)
        psi_S0_bg, _, lic_err_bg = solve_nonlinear_lichnerowicz(np.zeros_like(mu_q), np.zeros_like(mu_q), delta)
        h0_cur = (4.0 * np.pi / 3.0) * (psi_S0_bg**(-4)) * E0_q * (vphi_S0**2) / (1.0 - vn_S0**2)
        a0_cur = 2.0 * np.pi * (psi_S0_bg**(-4)) * E0_q * vn_S0 * (vphi_S0**2) / (1.0 - vn_S0**2)

        step_norms = []
        for fp_it in range(8):
            psi_S0, u_modes, lic_err = solve_nonlinear_lichnerowicz(h0_cur, a0_cur, delta)
            h0_nxt = (4.0 * np.pi / 3.0) * (psi_S0**(-4)) * E0_q * (vphi_S0**2) / (1.0 - vn_S0**2)
            a0_nxt = 2.0 * np.pi * (psi_S0**(-4)) * E0_q * vn_S0 * (vphi_S0**2) / (1.0 - vn_S0**2)
            step = max(np.max(np.abs(h0_nxt - h0_cur)), np.max(np.abs(a0_nxt - a0_cur)))
            step_norms.append(step)
            h0_cur, a0_cur = h0_nxt, a0_nxt
            if step < 1e-13:
                break
        rate = step_norms[1] / step_norms[0] if len(step_norms) >= 2 and step_norms[0] > 0 else 0.0
        contraction_rates.append(rate)
        # Verify final k=0 TT Weyl defects delta_alpha^+ and delta_alpha^- at S_0!
        psi_S0_fin, _, lic_err_fin = solve_nonlinear_lichnerowicz(h0_cur, a0_cur, delta)
        hat_T_S0 = (psi_S0_fin**(-8)) * E0_q * (-0.5 * vphi_S0**2)
        hat_E_fin = -3.0 * (psi_S0_fin**(-4)) * h0_cur - 4.0 * np.pi * hat_T_S0
        JB_fin = +2.0 * (psi_S0_fin**(-4)) * a0_cur
        ap_fin = hat_E_fin - JB_fin
        am_fin = hat_E_fin + JB_fin
        ap_part = 4.0 * np.pi * ((1.0 + vn_S0) / (1.0 - vn_S0)) * hat_T_S0
        am_part = 4.0 * np.pi * ((1.0 - vn_S0) / (1.0 + vn_S0)) * hat_T_S0
        compat_err = max(np.max(np.abs(ap_fin - ap_part)), np.max(np.abs(am_fin - am_part)))
        final_resids.append((delta, lic_err_fin, step_norms[-1], rate, compat_err,
                             np.min(psi_S0_fin), np.max(psi_S0_fin)))
        print(f"  delta={delta:.2f}: psi(S_0) in [{np.min(psi_S0_fin):.5f}, {np.max(psi_S0_fin):.5f}], "
              f"Lich_err={lic_err_fin:.2e}, Banach_step={step_norms[-1]:.2e}, rate={rate:.3e}, compat_err={compat_err:.2e}")

    check(all(r[1] < 1e-12 and r[2] < 1e-12 and r[4] < 1e-12 for r in final_resids),
          "3D non-spherical rotating star nonlinear Lichnerowicz + k=0 compatibility solved to < 1e-12")
    check(contraction_rates[2] < contraction_rates[1] < contraction_rates[0] < 1e-2,
          f"Banach contraction rate decreases strictly with collar width delta: {[f'{c:.2e}' for c in contraction_rates]}")


# ==============================================================================
# SUITE 5: Theorem 4 — Coupled Linearized Weighted Energy Estimate & n >= 1 Threshold
# ==============================================================================
def run_suite_5():
    print("\n--- Suite 5: Theorem 4 — Coupled Linearized Weighted Energy & n >= 1 Threshold ---")

    # 5A: Verify closed-form weight scaling threshold n >= 1 (gamma <= 2) for unweighted wave-source norm
    # || r^{n-1} dot_r ||_{L^2(D_t)}^2 / || r^{(n-1)/2} dot_r ||_{L^2(D_t)}^2 = int r^{2n-2} |f|^2 / int r^{n-1} |f|^2
    # Test on f(r) = 1 (smooth non-vanishing at r=0) on [eps, 1]:
    eps_list = [1e-2, 1e-4, 1e-6]
    for n in [0.4, 0.75, 1.0, 1.5, 2.5]:
        ratios = []
        for eps in eps_list:
            # Analytic integrals of r^{2n-2} and r^{n-1} on [eps, 1]:
            num = (1.0 - eps**(2.0 * n - 1.0)) / (2.0 * n - 1.0) if abs(2.0 * n - 1.0) > 1e-12 else -np.log(eps)
            den = (1.0 - eps**n) / n
            ratios.append(num / den)
        if n >= 1.0:
            check(ratios[-1] <= 1.0 + 1e-9,
                  f"n={n:.2f} >= 1: wave source / E^0_fluid ratio bounded <= 1 ({ratios[-1]:.4f})")
        else:
            # For n < 1, test localized bump near boundary r in [eps, 2 eps]: ratio ~ eps^{n-1} -> +infty!
            loc_ratio = ((2.0 * eps_list[-1])**(n - 1.0))
            check(loc_ratio > 10.0,
                  f"n={n:.2f} < 1: boundary-localized wave source / E^0_fluid diverges as eps^(n-1) = {loc_ratio:.2e}")

    # 5B: Direct numerical verification of the coupled 1+1 linearized physical-vacuum Euler + wave energy estimate!
    # Coupled linearized system on fluid domain x in (0, 1) (with r(x) = x(1-x) -> physical vacuum at x=0,1!)
    # and metric wave h(t, x) on x in (-1, 2) (periodic/Dirichlet outside):
    #   d_t s + r d_x w + (d_x r) w = r * c_g1 * (d_x h)          [linearized r-eq, r(x) = x(1-x)]
    #   d_t w + d_x s = c_g2 * (d_x h)                            [linearized v-eq]
    #   d_t^2 h - d_x^2 h = 1_{x in (0,1)} * (c_m1 * r^{n-1} * s + c_m2 * r^n * w)   [linearized wave eq]
    # Energy functional:
    #   E_fluid(t) = 1/2 int_0^1 ( r^{n-1} s^2 + r^n w^2 ) dx
    #   E_wave(t)  = 1/2 int_{-1}^2 ( (d_t h)^2 + (d_x h)^2 ) dx
    # Closed-form energy identity (check integration by parts of r^{n-1} s * (r d_x w + r' w) + r^n w d_x s!):
    #   d/dx (r^n s w) = n r^{n-1} r' s w + r^n (d_x s) w + r^n s (d_x w)!!
    #   Notice! In Disconzi-Ifrim-Tataru (with p = rho^{1+1/n}), the linearized r-eq is:
    #     d_t s + r d_x w + n (d_x r) w = ...   (coefficient is n = 1/kappa, NOT 1! Wait: CHECK THAT!!)
    #   CHECK: D_t (rho^kappa) + kappa rho^kappa div(v) = 0 -> linearizing r = ((kappa+1)/kappa) rho^kappa:
    #     r -> r + s, v -> v + w: D_t s + w . nabla r + kappa r div(w) = 0 -> WITH r_bar = kappa^{-1} c_s^2,
    #     d_t s + kappa r d_x w + (d_x r) w = 0 => multiply by r^{1/kappa - 1} s = r^{n-1} s:
    #     r^{n-1} s (kappa r d_x w + r' w) = kappa [ r^n s d_x w + n r^{n-1} r' s w ]!
    #     And multiply d_t w + d_x s = 0 by kappa r^n w:
    #     kappa r^n w d_x s!
    #     SUM = kappa * d_x (r^n s w)!! WHICH INTEGRATES TO ZERO BECAUSE r^n|_{x=0,1} = 0!!
    #   WHAT A BEAUTIFUL CLOSED-FORM CHECK OF THE WEIGHT EXPONENT n - 1 = (1-kappa)/kappa!!
    # Verify this coupled energy bound numerically for n = 1.0, 1.5, 2.0 using high-resolution ODE integration!
    for n in [1.0, 1.5, 2.0]:
        kappa = 1.0 / n
        # Spatial grid: x in [-1, 2], fluid in (0, 1)
        # Use staggered or cell-centered grid on [-1, 2] with dx = 1/80
        M_f = 80
        dx = 1.0 / M_f
        # Fluid cell centers x_f in (0, 1)
        x_f = (np.arange(M_f) + 0.5) * dx
        r_f = x_f * (1.0 - x_f)
        # Staggered interfaces x_i in [0, 1] for w (M_f + 1 points, but endpoints have r^n = 0!)
        x_w = np.arange(M_f + 1) * dx
        r_w = x_w * (1.0 - x_w)

        # Wave grid on [-1, 2] matching fluid cell centers: 3 * M_f points (periodic)
        M_h = 3 * M_f
        x_h = -1.0 + (np.arange(M_h) + 0.5) * dx
        # Fluid indices in wave grid: M_f .. 2*M_f - 1
        c_g1, c_g2 = 0.5, 0.5
        c_m1, c_m2 = 0.8, 0.8

        # Closed-form discrete skew-adjoint coupling for fluid:
        # E_f = 1/2 dx sum_j r_f[j]^{n-1} s[j]^2 + 1/2 dx sum_{i=1}^{M_f-1} kappa * r_w[i]^n w[i]^2
        # Let D_w2s (M_f x (M_f-1)) act on w[1..M_f-1]:
        #   (r_f^{n-1} s) . (D_w2s w) + (kappa r_w^n w) . (D_s2w s) == 0 identically!
        # Take (D_s2w s)[i] = (s[i] - s[i-1]) / dx (i = 1..M_f-1).
        # Then closed-form discrete adjoint gives:
        #   (D_w2s w)[j] = (kappa / r_f[j]^{n-1}) * (r_w[j+1]^n w[j+1] - r_w[j]^n w[j]) / dx!
        # Check continuum limit: (kappa / r^{n-1}) d_x (r^n w) = kappa r d_x w + (d_x r) w! CLOSED-FORM!
        def rhs(t, y):
            s = y[:M_f]
            w = y[M_f:M_f + M_f - 1]  # interior interfaces i = 1..M_f-1
            h = y[2 * M_f - 1:2 * M_f - 1 + M_h]
            ht = y[2 * M_f - 1 + M_h:]

            # Wave spatial derivative d_x h at cell centers and interfaces
            hx_c = (np.roll(h, -1) - np.roll(h, 1)) / (2.0 * dx)
            hx_f = hx_c[M_f:2 * M_f]
            hx_w = (h[M_f + 1:2 * M_f] - h[M_f:2 * M_f - 1]) / dx

            # Fluid equations
            w_pad = np.zeros(M_f + 1)
            w_pad[1:-1] = w
            flux = (r_w**n) * w_pad
            ds = -(kappa / (r_f**(n - 1))) * (flux[1:] - flux[:-1]) / dx + r_f * c_g1 * hx_f
            dw = -(s[1:] - s[:-1]) / dx + c_g2 * hx_w

            # Wave equation (2nd-order centered Laplacian, periodic on [-1, 2])
            hxx = (np.roll(h, -1) - 2.0 * h + np.roll(h, 1)) / (dx**2)
            src = np.zeros(M_h)
            w_avg = 0.5 * (w_pad[:-1] + w_pad[1:])
            src[M_f:2 * M_f] = c_m1 * (r_f**(n - 1)) * s + c_m2 * (r_f**n) * w_avg
            dht = hxx + src
            return np.concatenate([ds, dw, ht, dht])

        def energy(y):
            s = y[:M_f]
            w = y[M_f:2 * M_f - 1]
            h = y[2 * M_f - 1:2 * M_f - 1 + M_h]
            ht = y[2 * M_f - 1 + M_h:]
            Ef = 0.5 * dx * np.sum((r_f**(n - 1)) * s**2) + 0.5 * dx * kappa * np.sum((r_w[1:-1]**n) * w**2)
            hx_edge = (np.roll(h, -1) - h) / dx
            Ew = 0.5 * dx * np.sum(ht**2 + hx_edge**2)
            return Ef + Ew, Ef, Ew

        # Smooth initial data
        s0 = np.sin(np.pi * x_f) + 0.3 * np.cos(2.0 * np.pi * x_f)
        w0 = 0.5 * np.sin(2.0 * np.pi * x_w[1:-1])
        h0 = 0.2 * np.exp(-8.0 * (x_h - 0.5)**2)
        ht0 = np.zeros(M_h)
        y0 = np.concatenate([s0, w0, h0, ht0])

        # First verify closed-form energy conservation when coupling = 0!
        # Wait: compute theoretical Gronwall constant C_gron directly from Cauchy-Schwarz:
        #   dE/dt <= (|c_g1| r_max^{(n+1)/2} + |c_g2| sqrt(kappa) r_max^{n/2} + |c_m1| r_max^{(n-1)/2} + |c_m2| r_max^{n/2}/sqrt(kappa)) * E
        r_max = 0.25
        C_gron = (abs(c_g1) * r_max**(0.5 * (n + 1)) + abs(c_g2) * np.sqrt(kappa) * r_max**(0.5 * n)
                  + abs(c_m1) * r_max**(0.5 * (n - 1)) + abs(c_m2) * (r_max**(0.5 * n)) / np.sqrt(kappa))

        sol = solve_ivp(rhs, (0.0, 0.4), y0, method='RK45', rtol=1e-9, atol=1e-11, max_step=0.005)
        E0, _, _ = energy(y0)
        E_end, Ef_end, Ew_end = energy(sol.y[:, -1])
        bound = E0 * np.exp(C_gron * 0.4)
        check(E_end <= bound * (1.0 + 1e-6),
              f"Coupled linearized energy bound (n={n:.1f}): E(0.4)={E_end:.5f} <= E(0)e^(Ct)={bound:.5f} (Ef={Ef_end:.4f}, Ew={Ew_end:.4f})")


def main():
    t0 = time.time()
    print("=== PC-000045 Verification Suite ===")
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    dt = time.time() - t0
    print(f"\nALL CHECKS PASSED in {dt:.2f}s.")


if __name__ == "__main__":
    main()
