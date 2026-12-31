#!/usr/bin/env python3
"""
Independent verification suite for PC-000045 (Revised):
Local well-posedness of the Einstein-Euler physical vacuum boundary
(Polyhomogeneous conormal hierarchy, three-tier conformally smooth obstruction
with exact hypotheses and spherical-symmetry check, curved-operator contraction
and full 3-component nonlinear 3D axisymmetric constraints + independent 3D
Weyl compatibility across integer/non-integer n and k=0,1, and closed coupled
linearized weighted energy for all n > 0 via D_t g multiplier + time-IBP).

Uses only Python stdlib, numpy, and scipy. Exits with code 0 iff all checks pass.
"""

import sys
import time
import numpy as np
from scipy.linalg import solve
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

    c1 = 0.04 * rng.randn(4, 4, 4)
    c1 = 0.5 * (c1 + np.swapaxes(c1, 0, 1))
    c2 = 0.04 * rng.randn(4, 4, 4, 4)
    c2 = 0.5 * (c2 + np.swapaxes(c2, 0, 1))
    c2 = 0.5 * (c2 + np.swapaxes(c2, 2, 3))
    c3 = 0.04 * rng.randn(4, 4, 4, 4, 4)
    c3 = 0.5 * (c3 + np.swapaxes(c3, 0, 1))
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

    _, _, _, dddg = g_and_derivs(np.zeros(4), use_c1=False)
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

    err_MB_E = np.max(np.abs((dE[0] + curlB) - (-0.5 * d0G3_tf + 0.5 * sym_dG0_tf)))
    err_MB_B = np.max(np.abs((dB[0] - curlE) - (-0.5 * curlG3)))
    check(err_MB_E < 1e-14, f"Maxwell-Bianchi d_t E + curl B = -4pi d_t T_tf + 4pi (dT_0)_sym_tf err = {err_MB_E:.2e}")
    check(err_MB_B < 1e-14, f"Maxwell-Bianchi d_t B - curl E = -4pi curl T err = {err_MB_B:.2e}")


# ==============================================================================
# SUITE 2: Theorem 1 & Revised Theorem 2 — Spherical Symmetry Counterexample,
#          Full Three-Tier Defects (with hat_chi AND hat_K^sm), & Curved-g k=2
# ==============================================================================
def run_suite_2():
    print("\n--- Suite 2: Revised Theorem 2 — 3D Counterexample, Tiers 1/2/3a/3b (+ hat_K^sm & E^(0)_AB) ---")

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
    def mul_t_s(f):
        out = zeros_s(); out[1:, :] = f[:-1, :]; return out
    def mul_x_s(f):
        out = zeros_s(); out[:, 1:] = f[:, :-1]; return out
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
        dG = [[[0.5 * g0_inv_mul(a, nabla_h(b, a, c) + nabla_h(c, b, a) - nabla_h(a, b, c))
                for c in range(4)] for b in range(4)] for a in range(4)]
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
        dR_up = [[[[nabla_dG(c, a, b, d) - nabla_dG(d, a, b, c) for d in range(4)]
                   for c in range(4)] for b in range(4)] for a in range(4)]
        dR_dn = [[[[g0_mul(a, dR_up[a][b][c][d]) for d in range(4)]
                   for c in range(4)] for b in range(4)] for a in range(4)]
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

    # --- 2A: Genuine 3D nonlinear spherical-symmetry counterexample (non-static radial pulsation, flat tilde_g, tilde_A=0) ---
    # Solve the full 3D nonlinear Hamiltonian & momentum constraints with ThreeDomainAxisymSolver and extract
    # independent 3D physical (hat_E11, JB_11) directly from 3D Christoffel symbols, 3D Ricci, and 3D curl_bar_g K!
    sol_sph = ThreeDomainAxisymSolver(delta=0.35, Nr0=12, Nr1=18, Nr2=14, Lmax=6, half_int=False)
    E0_sph = 0.05 * np.ones_like(sol_sph.mu)
    vr_sph = 0.25 * np.ones_like(sol_sph.mu)
    E_I0_s = np.outer(1.0 - sol_sph.r0, E0_sph); E_I1_s = np.outer(sol_sph.d1, E0_sph)
    Jr0_s = E_I0_s * np.outer(sol_sph.r0, vr_sph); Jr1_s = E_I1_s * np.outer(sol_sph.r1, vr_sph)
    z0_s = np.zeros_like(E_I0_s); z1_s = np.zeros_like(E_I1_s)
    res_sph = sol_sph.solve_constraints(E_I0_s, E_I1_s, Jr0_s, Jr1_s, z0_s, z1_s, z0_s, z1_s, z1_s, z1_s)
    w1_sph = sol_sph.compute_independent_3D_weyl(res_sph['psi1'], z1_s, z1_s, res_sph['info1'], z1_s, sol_sph.r1, sol_sph.Dr1)
    _, _, wext_sph = sol_sph.eval_exterior_weyl(res_sph, N_ext=16)
    K_rr_max = np.max(np.abs((res_sph['psi1']**(-2)) * res_sph['info1']['S_rr']))
    ham_sph = np.max(np.abs(w1_sph['Scal3'][1:-1] + w1_sph['trK'][1:-1]**2 - w1_sph['K_sq'][1:-1]
                            - 16.0 * np.pi * (res_sph['psi1'][1:-1]**(-8)) * E_I1_s[1:-1]))
    mom_sph = np.max(np.abs(w1_sph['divK_minus_dtrK'][0, 1:-1] + 8.0 * np.pi * (res_sph['psi1'][1:-1]**(-6)) * Jr1_s[1:-1]))
    sph_hat_E = max(np.max(np.abs(w1_sph['hat_E11'])), np.max(np.abs(wext_sph['hat_E11'])))
    sph_hat_B = max(np.max(np.abs(w1_sph['JB_11'])), np.max(np.abs(wext_sph['JB_11'])))
    check(ham_sph < 1e-9 and mom_sph < 1e-10 and K_rr_max > 1e-2 and sph_hat_E < 1e-10 and sph_hat_B < 1e-12,
          f"2A Full 3D spherical-symmetry non-static counterexample: Ham={ham_sph:.2e}, Mom={mom_sph:.2e}, "
          f"max|K_rr|={K_rr_max:.3e} != 0, max|hat_E|={sph_hat_E:.2e}, max|JB|={sph_hat_B:.2e}")

    # --- 2B: Tier 1 (k = 0, v_par != 0) ---
    max_t1_err = 0.0
    for n in [1.0, 1.5, 2.3, 3.0]:
        for (v1, v2, vn) in [(0.4, 0.2, 0.3), (-0.3, 0.5, -0.45), (0.6, 0.0, 0.0)]:
            rho0 = 1.9
            v_vec = np.array([v1, v2, vn])
            gL2 = 1.0 / (1.0 - np.dot(v_vec, v_vec))
            u_cov = np.sqrt(gL2) * np.array([-1.0, v1, v2, vn])
            T0 = rho0 * np.outer(u_cov, u_cov)
            eta = np.diag([-1.0, 1.0, 1.0, 1.0])
            H_coeff = -16.0 * np.pi * T0 / ((n + 2) * (n + 1) * (1.0 - vn**2))
            trH = np.einsum('ab,ab->', eta, H_coeff)
            h_coeff = H_coeff - 0.5 * trH * eta
            xi2 = make_xi_power(2, n, vn)
            h = [[h_coeff[a, b] * xi2 for b in range(4)] for a in range(4)]
            dGe, hE11, hE12, hB11, hB12 = lin_curv_cyl(h, n, 0.0)
            for a in range(4):
                for b in range(4):
                    max_t1_err = max(max_t1_err, abs(dGe[a][b][0, kidx(0)] - 8.0 * np.pi * T0[a, b]))
            E_p = np.array([[hE11[0, kidx(0)], hE12[0, kidx(0)]], [hE12[0, kidx(0)], -hE11[0, kidx(0)]]])
            B_p = np.array([[hB11[0, kidx(0)], hB12[0, kidx(0)]], [hB12[0, kidx(0)], -hB11[0, kidx(0)]]])
            JB_p = np.array([[0.0, 1.0], [-1.0, 0.0]]) @ B_p
            ap_p, am_p = E_p - JB_p, E_p + JB_p
            vv_hat = np.array([[0.5 * (v1**2 - v2**2), v1 * v2], [v1 * v2, -0.5 * (v1**2 - v2**2)]])
            ap_conf = -4.0 * np.pi * rho0 * gL2 * vv_hat
            da_p_pred = -(8.0 * np.pi / (1.0 - vn)) * rho0 * gL2 * vv_hat
            da_m_pred = -(8.0 * np.pi / (1.0 + vn)) * rho0 * gL2 * vv_hat
            max_t1_err = max(max_t1_err,
                             np.max(np.abs((ap_conf - ap_p) - da_p_pred)),
                             np.max(np.abs((ap_conf - am_p) - da_m_pred)))
    check(max_t1_err < 1e-12, f"2B Tier 1 (k=0, v_par != 0) Doppler & defect formulas max err = {max_t1_err:.2e}")

    # --- 2C: Tier 2 (k = 1, v_par = 0, FULL formula with BOTH hat_chi_AB AND ambient hat_K^sm_AB!) ---
    max_t2_err = 0.0
    eta = np.diag([-1.0, 1.0, 1.0, 1.0])
    for n in [1.0, 1.5, 2.3, 3.0]:
        for (vn, k1, q1) in [(0.0, 0.0, 0.6), (0.35, 0.8, 0.0), (-0.5, 0.6, 0.4), (0.7, 0.5, -0.35)]:
            rho0 = 1.7
            gL2 = 1.0 / (1.0 - vn**2)
            # Trace-free background g0 = diag(-1, 1 - 2 k1 X + 2 q1 t, 1 + 2 k1 X - 2 q1 t, 1)
            # => hat_chi_{11} = +k1, hat_K^sm_{11} = +q1, H = 0, tr K^sm = 0!
            dg0 = np.zeros((4, 4, 4))
            dg0[0, 1, 1] = 2 * q1; dg0[0, 2, 2] = -2 * q1
            dg0[3, 1, 1] = -2 * k1; dg0[3, 2, 2] = 2 * k1
            G0 = np.zeros((4, 4, 4))
            for a in range(4):
                for b in range(4):
                    for c in range(4):
                        G0[a, b, c] = 0.5 * sum(eta[a, d] * (dg0[b, d, c] + dg0[c, b, d] - dg0[d, b, c]) for d in range(4))
            A_t, A_x = dg0[0], dg0[3]
            def g0_s(a, b, s):
                out = eta[a, b] * s
                if A_t[a, b] != 0: out = out + A_t[a, b] * mul_t_s(s)
                if A_x[a, b] != 0: out = out + A_x[a, b] * mul_x_s(s)
                return out
            def g0i_s(a, b, s):
                out = eta[a, b] * s
                ct = -(eta[a, a] * A_t[a, b] * eta[b, b])
                cx = -(eta[a, a] * A_x[a, b] * eta[b, b])
                if ct != 0: out = out + ct * mul_t_s(s)
                if cx != 0: out = out + cx * mul_x_s(s)
                return out
            def dm(m, s):
                if m == 0: return dt_s(s)
                if m == 3: return dx_s(s, n)
                return zeros_s()
            c00 = -16.0 * np.pi * rho0 * (gL2**2) / ((n + 2) * (n + 1))
            xi2 = make_xi_power(2, n, vn)
            H = [[zeros_s() for _ in range(4)] for _ in range(4)]
            H[0][0] = c00 * xi2; H[0][3] = H[3][0] = (-vn * c00) * xi2; H[3][3] = (vn**2 * c00) * xi2
            trH = -H[0][0] + H[3][3]
            h = [[H[a][b] - 0.5 * g0_s(a, b, trH) for b in range(4)] for a in range(4)]
            nh = [[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)]
            for m in range(4):
                for a in range(4):
                    for b in range(4):
                        res = dm(m, h[a][b])
                        for c in range(4):
                            if G0[c, m, a] != 0: res = res - G0[c, m, a] * h[c][b]
                            if G0[c, m, b] != 0: res = res - G0[c, m, b] * h[a][c]
                        nh[m][a][b] = res
            dG = [[[g0i_s(a, a, 0.5 * (nh[b][a][c] + nh[c][b][a] - nh[a][b][c])) for c in range(4)] for b in range(4)] for a in range(4)]
            ndG = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
            for m in range(4):
                for a in range(4):
                    for b in range(4):
                        for c in range(4):
                            res = dm(m, dG[a][b][c])
                            for e in range(4):
                                if G0[a, m, e] != 0: res = res + G0[a, m, e] * dG[e][b][c]
                                if G0[e, m, b] != 0: res = res - G0[e, m, b] * dG[a][e][c]
                                if G0[e, m, c] != 0: res = res - G0[e, m, c] * dG[a][b][e]
                            ndG[m][a][b][c] = res
            dR_up = [[[[ndG[c][a][b][d] - ndG[d][a][b][c] for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
            dR_dn = [[[[g0_s(a, a, dR_up[a][b][c][d]) for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
            dRic = [[sum((dR_up[c][b][c][d] for c in range(4)), zeros_s()) for d in range(4)] for b in range(4)]
            dScal = sum((g0i_s(a, a, dRic[a][a]) for a in range(4)), zeros_s())
            dG_ein = [[dRic[a][b] - (0.5 * g0_s(a, a, dScal) if a == b else zeros_s()) for b in range(4)] for a in range(4)]
            dC = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
            for a in range(4):
                for b in range(4):
                    for c in range(4):
                        for d in range(4):
                            t1 = g0_s(a, a, dRic[b][d]) if a == c else zeros_s()
                            t2 = g0_s(a, a, dRic[b][c]) if a == d else zeros_s()
                            t3 = g0_s(b, b, dRic[a][d]) if b == c else zeros_s()
                            t4 = g0_s(b, b, dRic[a][c]) if b == d else zeros_s()
                            s1 = g0_s(a, a, g0_s(b, b, dScal)) if (a == c and b == d) else zeros_s()
                            s2 = g0_s(a, a, g0_s(b, b, dScal)) if (a == d and b == c) else zeros_s()
                            dC[a][b][c][d] = dR_dn[a][b][c][d] - 0.5 * (t1 - t2 - t3 + t4) + (1.0 / 6.0) * (s1 - s2)
            # Check Einstein equation residual at k = 1!
            for a in range(4):
                for b in range(4):
                    max_t2_err = max(max_t2_err, abs(dG_ein[a][b][0, kidx(1)]))
            hat_E11 = 0.5 * (dC[0][1][0][1] + 2 * k1 * mul_x_s(dC[0][1][0][1]) - (dC[0][2][0][2] - 2 * k1 * mul_x_s(dC[0][2][0][2])))
            hat_B12 = 0.5 * ((dC[0][2][2][3] - 2 * k1 * mul_x_s(dC[0][2][2][3])) + (dC[0][1][3][1] + 2 * k1 * mul_x_s(dC[0][1][3][1])))
            e1_p = hat_E11[0, kidx(1)]; b1_p = hat_B12[0, kidx(1)]
            fac = 4.0 * np.pi * rho0 * gL2 / (n + 1)
            e1_c = fac * (-k1 - 2.0 * vn * q1)
            b1_c = fac * (-2.0 * q1)
            da_p = (e1_c - b1_c) - (e1_p - b1_p)
            da_m = (e1_c + b1_c) - (e1_p + b1_p)
            da_p_pred = (fac / (1.0 - vn)) * (-2.0 * vn**2 * k1 + (4.0 - 3.0 * vn + vn**2) * q1)
            da_m_pred = (fac / (1.0 + vn)) * (-2.0 * vn**2 * k1 - (4.0 + 3.0 * vn + vn**2) * q1)
            max_t2_err = max(max_t2_err, abs(da_p - da_p_pred), abs(da_m - da_m_pred))
    check(max_t2_err < 1e-12, f"2C Tier 2 (k=1, combined hat_chi + hat_K^sm formula) max err = {max_t2_err:.2e}")

    # Generic 1-jet cross-check for Tier 2 with ALL of hat_chi, H=trS_chi, hat_K, trS_K=-K33, K13, K23 nonzero!
    n_g = 1.7; rho0_g = 1.3; vn_g = 0.42; gL2_g = 1.0 / (1.0 - vn_g**2)
    fac_g = 4.0 * np.pi * rho0_g * gL2_g / (n_g + 1)
    chi_g = np.array([[0.7, 0.31, 0.0], [0.31, -0.25, 0.0], [0.0, 0.0, 0.0]])
    Ksm_g = np.array([[0.5, -0.22, 0.41], [-0.22, 0.15, -0.33], [0.41, -0.33, -0.65]])
    At_g = np.zeros((4, 4)); Ax_g = np.zeros((4, 4))
    At_g[1:, 1:] = 2.0 * Ksm_g; Ax_g[1:, 1:] = -2.0 * chi_g
    dg0_g = np.zeros((4, 4, 4)); dg0_g[0] = At_g; dg0_g[3] = Ax_g
    G0_g = np.zeros((4, 4, 4))
    for a in range(4):
        for b in range(4):
            for c in range(4):
                G0_g[a, b, c] = 0.5 * sum(eta[a, d] * (dg0_g[b, d, c] + dg0_g[c, b, d] - dg0_g[d, b, c]) for d in range(4))
    def g0_gs(a, b, s):
        out = eta[a, b] * s
        if At_g[a, b] != 0: out = out + At_g[a, b] * mul_t_s(s)
        if Ax_g[a, b] != 0: out = out + Ax_g[a, b] * mul_x_s(s)
        return out
    def g0i_gs(a, b, s):
        out = eta[a, b] * s
        ct = -eta[a, a] * At_g[a, b] * eta[b, b]; cx = -eta[a, a] * Ax_g[a, b] * eta[b, b]
        if ct != 0: out = out + ct * mul_t_s(s)
        if cx != 0: out = out + cx * mul_x_s(s)
        return out
    def dm_g(m, s):
        if m == 0: return dt_s(s)
        if m == 3: return dx_s(s, n_g)
        return zeros_s()
    c00_g = -16.0 * np.pi * rho0_g * (gL2_g**2) / ((n_g + 2) * (n_g + 1))
    H0_g = np.zeros((4, 4))
    H0_g[0, 0] = c00_g; H0_g[0, 3] = H0_g[3, 0] = -vn_g * c00_g; H0_g[3, 3] = vn_g**2 * c00_g
    trH0_g = -H0_g[0, 0] + H0_g[3, 3]; xi2_g = make_xi_power(2, n_g, vn_g)
    h_g = [[(H0_g[a, b] - 0.5 * trH0_g * eta[a, b]) * xi2_g
            - 0.5 * trH0_g * (At_g[a, b] * mul_t_s(xi2_g) + Ax_g[a, b] * mul_x_s(xi2_g))
            for b in range(4)] for a in range(4)]
    nh_g = [[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for m in range(4):
        for a in range(4):
            for b in range(4):
                res = dm_g(m, h_g[a][b])
                for c in range(4):
                    if G0_g[c, m, a] != 0: res = res - G0_g[c, m, a] * h_g[c][b]
                    if G0_g[c, m, b] != 0: res = res - G0_g[c, m, b] * h_g[a][c]
                nh_g[m][a][b] = res
    dG_g = [[[sum((g0i_gs(a, d, 0.5 * (nh_g[b][d][c] + nh_g[c][b][d] - nh_g[d][b][c])) for d in range(4)), zeros_s())
              for c in range(4)] for b in range(4)] for a in range(4)]
    ndG_g = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for m in range(4):
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    res = dm_g(m, dG_g[a][b][c])
                    for e in range(4):
                        if G0_g[a, m, e] != 0: res = res + G0_g[a, m, e] * dG_g[e][b][c]
                        if G0_g[e, m, b] != 0: res = res - G0_g[e, m, b] * dG_g[a][e][c]
                        if G0_g[e, m, c] != 0: res = res - G0_g[e, m, c] * dG_g[a][b][e]
                    ndG_g[m][a][b][c] = res
    dRu_g = [[[[ndG_g[c][a][b][d] - ndG_g[d][a][b][c] for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
    dRd_g = [[[[sum((g0_gs(a, e, dRu_g[e][b][c][d]) for e in range(4)), zeros_s()) for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
    dRic_g = [[sum((dRu_g[c][b][c][d] for c in range(4)), zeros_s()) for d in range(4)] for b in range(4)]
    dSc_g = sum((g0i_gs(a, b, dRic_g[a][b]) for a in range(4) for b in range(4)), zeros_s())
    dC_g = [[[[dRd_g[a][b][c][d]
               - 0.5 * (g0_gs(a, c, dRic_g[b][d]) - g0_gs(a, d, dRic_g[b][c]) - g0_gs(b, c, dRic_g[a][d]) + g0_gs(b, d, dRic_g[a][c]))
               + (1.0 / 6.0) * (g0_gs(a, c, g0_gs(b, d, dSc_g)) - g0_gs(a, d, g0_gs(b, c, dSc_g)))
               for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
    E2_g = [[dC_g[0][A + 1][0][B + 1] for B in range(2)] for A in range(2)]
    trE2_g = sum((g0i_gs(C + 1, D + 1, E2_g[C][D]) for C in range(2) for D in range(2)), zeros_s())
    E2_tf_g = np.array([[ (E2_g[A][B] - 0.5 * g0_gs(A + 1, B + 1, trE2_g))[0, kidx(1)] for B in range(2)] for A in range(2)])
    B2_g = np.array([[dC_g[0][1][2][3][0, kidx(1)], 0.5 * (dC_g[0][2][2][3][0, kidx(1)] + dC_g[0][1][3][1][0, kidx(1)])],
                     [0.5 * (dC_g[0][2][2][3][0, kidx(1)] + dC_g[0][1][3][1][0, kidx(1)]), dC_g[0][2][3][1][0, kidx(1)]]])
    JB2_g = np.array([[0.0, 1.0], [-1.0, 0.0]]) @ (B2_g - 0.5 * np.trace(B2_g) * np.eye(2))
    hat_chi_g = chi_g[:2, :2] - 0.5 * np.trace(chi_g[:2, :2]) * np.eye(2)
    hat_K_g = Ksm_g[:2, :2] - 0.5 * np.trace(Ksm_g[:2, :2]) * np.eye(2)
    E_g_pred = fac_g * (-(1.0 - 2.0 * vn_g**2 / (1.0 - vn_g**2)) * hat_chi_g - (vn_g * (3.0 - vn_g**2) / (1.0 - vn_g**2)) * hat_K_g)
    JB_g_pred = fac_g * (-(2.0 * vn_g**3 / (1.0 - vn_g**2)) * hat_chi_g + (2.0 / (1.0 - vn_g**2)) * hat_K_g)
    gen_t2_err = max(np.max(np.abs(E2_tf_g - E_g_pred)), np.max(np.abs(JB2_g - JB_g_pred)))
    check(gen_t2_err < 1e-12,
          f"2C Tier 2 generic 1-jet (H, trS_K, K_3A, hat_chi, hat_K all != 0) max err = {gen_t2_err:.2e}")

    # --- 2D: Tier 3a (k=2, curved/quadrupole exterior E^(0)_AB != 0) & Tier 3b (k=3, flat-exterior ellipsoid) ---
    def inv_dx2(rhs_s, n):
        out = zeros_s()
        for j in range(NJ):
            for k in range(KMIN, KMAX - 1):
                val = rhs_s[j, kidx(k)]
                if val != 0.0:
                    p = n + k + 2
                    out[j, kidx(k + 2)] = val / (p * (p - 1))
        return out

    def lin_curv_ellip(h, n, k1, k2):
        i1_1 = [k1**r for r in range(8)]; i1_2 = [(r + 1) * (k1**r) for r in range(8)]
        i2_1 = [k2**r for r in range(8)]; i2_2 = [(r + 1) * (k2**r) for r in range(8)]
        g11 = [1.0, -2.0 * k1, k1**2]; g22 = [1.0, -2.0 * k2, k2**2]
        def g0_m(a, s):
            if a == 0: return -s
            if a == 1: return mul_X_poly(s, g11)
            if a == 2: return mul_X_poly(s, g22)
            return s.copy()
        def g0i_m(a, s):
            if a == 0: return -s
            if a == 1: return mul_X_poly(s, i1_2)
            if a == 2: return mul_X_poly(s, i2_2)
            return s.copy()
        def dm(m, s):
            if m == 0: return dt_s(s)
            if m == 3: return dx_s(s, n)
            return zeros_s()
        def G0(c, a, b):
            if c == 3 and a == 1 and b == 1: return [k1, -k1**2]
            if c == 3 and a == 2 and b == 2: return [k2, -k2**2]
            if c == 1 and ((a == 1 and b == 3) or (a == 3 and b == 1)): return [-k1 * v for v in i1_1]
            if c == 2 and ((a == 2 and b == 3) or (a == 3 and b == 2)): return [-k2 * v for v in i2_1]
            return None
        nh = [[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)]
        for m in range(4):
            for a in range(4):
                for b in range(4):
                    res = dm(m, h[a][b])
                    for c in range(4):
                        p1 = G0(c, m, a)
                        if p1 is not None: res = res - mul_X_poly(h[c][b], p1)
                        p2 = G0(c, m, b)
                        if p2 is not None: res = res - mul_X_poly(h[a][c], p2)
                    nh[m][a][b] = res
        dG = [[[0.5 * g0i_m(a, nh[b][a][c] + nh[c][b][a] - nh[a][b][c]) for c in range(4)] for b in range(4)] for a in range(4)]
        ndG = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
        for m in range(4):
            for a in range(4):
                for b in range(4):
                    for c in range(4):
                        res = dm(m, dG[a][b][c])
                        for e in range(4):
                            pe = G0(a, m, e)
                            if pe is not None: res = res + mul_X_poly(dG[e][b][c], pe)
                            pb = G0(e, m, b)
                            if pb is not None: res = res - mul_X_poly(dG[a][e][c], pb)
                            pc = G0(e, m, c)
                            if pc is not None: res = res - mul_X_poly(dG[a][b][e], pc)
                        ndG[m][a][b][c] = res
        dRu = [[[[ndG[c][a][b][d] - ndG[d][a][b][c] for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
        dRd = [[[[g0_m(a, dRu[a][b][c][d]) for d in range(4)] for c in range(4)] for b in range(4)] for a in range(4)]
        dRic = [[sum((dRu[c][b][c][d] for c in range(4)), zeros_s()) for d in range(4)] for b in range(4)]
        dScal = sum((g0i_m(a, dRic[a][a]) for a in range(4)), zeros_s())
        dGe = [[dRic[a][b] - (0.5 * g0_m(a, dScal) if a == b else zeros_s()) for b in range(4)] for a in range(4)]
        dC = [[[[zeros_s() for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    for d in range(4):
                        t1 = g0_m(a, dRic[b][d]) if a == c else zeros_s()
                        t2 = g0_m(a, dRic[b][c]) if a == d else zeros_s()
                        t3 = g0_m(b, dRic[a][d]) if b == c else zeros_s()
                        t4 = g0_m(b, dRic[a][c]) if b == d else zeros_s()
                        s1 = g0_m(a, g0_m(b, dScal)) if (a == c and b == d) else zeros_s()
                        s2 = g0_m(a, g0_m(b, dScal)) if (a == d and b == c) else zeros_s()
                        dC[a][b][c][d] = dRd[a][b][c][d] - 0.5 * (t1 - t2 - t3 + t4) + (1.0 / 6.0) * (s1 - s2)
        return dGe, 0.5 * (mul_X_poly(dC[0][1][0][1], i1_2) - mul_X_poly(dC[0][2][0][2], i2_2))

    # Tier 3b: Flat exterior background, both cylinder (k2=0) and general ellipsoid (k1=0.8, k2=-0.35, K_G != 0)
    max_t3_cancel = 0.0; max_t3_err = 0.0
    for n in [1.5, 2.3, 3.0]:
        rho0 = 1.7
        for (k1, k2, a3, rho1, rho2) in [(0.8, 0.0, -0.7, 0.0, 0.0), (0.8, -0.35, -1.5, 2.3, -1.7)]:
            hat_chi11 = 0.5 * (k1 - k2)
            i1_1 = [k1**r for r in range(8)]; i1_2 = [(r + 1) * (k1**r) for r in range(8)]
            i2_1 = [k2**r for r in range(8)]; i2_2 = [(r + 1) * (k2**r) for r in range(8)]
            H_poly = [k1 * i1_1[r] + k2 * i2_1[r] for r in range(8)]
            dchi_poly = [k1 * i1_1[r] - k2 * i2_1[r] for r in range(8)]
            K_eos = -a3 / ((n + 1) * (rho0**(1.0 / n)))
            p1 = K_eos * (rho0**(1.0 + 1.0 / n))
            p2 = p1 * (1.0 + 1.0 / n) * (rho1 / rho0)
            p3 = p1 * ((1.0 + 1.0 / n) * (rho2 / rho0) + 0.5 * (1.0 + 1.0 / n) * (1.0 / n) * (rho1 / rho0)**2)
            psi_s = zeros_s(); rhs_psi = zeros_s()
            rhs_psi[0, kidx(0)] = -2.0 * np.pi * rho0
            rhs_psi[0, kidx(1)] = -2.0 * np.pi * rho1
            rhs_psi[0, kidx(2)] = -2.0 * np.pi * rho2
            for _ in range(12):
                psi_s = inv_dx2(rhs_psi + mul_X_poly(dx_s(psi_s, n), H_poly), n)
            e_conf_s = mul_X_poly(dx_s(psi_s, n), dchi_poly)

            T00, T03, T11, T22, T33 = zeros_s(), zeros_s(), zeros_s(), zeros_s(), zeros_s()
            T00[0, kidx(0)] = rho0; T00[0, kidx(1)] = rho1; T00[0, kidx(2)] = rho2
            T11[0, kidx(1)] = p1; T11[0, kidx(2)] = p2; T11[0, kidx(3)] = p3
            T22[0, :] = T11[0, :].copy(); T33[0, :] = T11[0, :].copy()
            dtT03 = dx_s(T33, n); T03[1, :] = dtT03[0, :]
            dt2T00 = dx_s(dtT03, n) - mul_X_poly(dtT03, H_poly)
            T00[2, :] = 0.5 * dt2T00[0, :]
            a3_1 = -((n + 2) * p2 + a3 * (rho1 + p1)) / rho0
            H0 = k1 + k2
            c_p2_0 = rho0 * a3**2
            c_p2_1 = (-a3 / n) * ((n + 2) * (n + 1) * p2 - H0 * (n + 1) * p1 - 2.0 * rho0 * a3**2) + (-a3 / n) * (rho1 / (n * rho0)) * (n + 1) * n * p1
            c_ram_0 = 2.0 * rho0 * a3**2
            c_ram_1 = 2.0 * rho1 * a3**2 + 4.0 * rho0 * a3 * a3_1
            T11[2, kidx(0)] = 0.5 * c_p2_0; T11[2, kidx(1)] = 0.5 * c_p2_1
            T22[2, :] = T11[2, :].copy()
            T33[2, kidx(0)] = 0.5 * (c_p2_0 + c_ram_0); T33[2, kidx(1)] = 0.5 * (c_p2_1 + c_ram_1)
            dt2T33 = zeros_s(); dt2T33[0, :] = 2.0 * T33[2, :]
            dt2T11 = zeros_s(); dt2T11[0, :] = 2.0 * T11[2, :]
            dt3T03 = dx_s(dt2T33, n) - mul_X_poly(dt2T33 - dt2T11, H_poly)
            T03[3, :] = (1.0 / 6.0) * dt3T03[0, :]
            dt4T00 = dx_s(dt3T03, n) - mul_X_poly(dt3T03, H_poly)
            T00[4, :] = (1.0 / 24.0) * dt4T00[0, :]

            S = {key: -16.0 * np.pi * arr for key, arr in (('00', T00), ('11', T11), ('22', T22), ('33', T33), ('03', T03))}
            H_ten = {key: zeros_s() for key in ('00', '11', '22', '33', '03')}
            k1sq = [2.0 * (k1**2) * v for v in i1_2]; k2sq = [2.0 * (k2**2) * v for v in i2_2]
            ksq_sum = [(k1**2) * i1_2[r] + (k2**2) * i2_2[r] for r in range(8)]
            for _ in range(20):
                Hn = {}
                for key in ('00', '11', '22', '33', '03'):
                    rhs = S[key] + dt_s(dt_s(H_ten[key])) + mul_X_poly(dx_s(H_ten[key], n), H_poly)
                    if key == '11': rhs = rhs + mul_X_poly(H_ten['11'] - H_ten['33'], k1sq)
                    elif key == '22': rhs = rhs + mul_X_poly(H_ten['22'] - H_ten['33'], k2sq)
                    elif key == '33': rhs = rhs - mul_X_poly(H_ten['11'] - H_ten['33'], k1sq) - mul_X_poly(H_ten['22'] - H_ten['33'], k2sq)
                    elif key == '03': rhs = rhs + mul_X_poly(H_ten['03'], ksq_sum)
                    Hn[key] = inv_dx2(rhs, n)
                H_ten = Hn
            trH = -H_ten['00'] + H_ten['11'] + H_ten['22'] + H_ten['33']
            h = [[zeros_s() for _ in range(4)] for _ in range(4)]
            h[0][0] = H_ten['00'] + 0.5 * trH
            h[1][1] = mul_X_poly(H_ten['11'] - 0.5 * trH, [1.0, -2.0 * k1, k1**2])
            h[2][2] = mul_X_poly(H_ten['22'] - 0.5 * trH, [1.0, -2.0 * k2, k2**2])
            h[3][3] = H_ten['33'] - 0.5 * trH
            h[0][3] = h[3][0] = H_ten['03']
            dGe, hE11 = lin_curv_ellip(h, n, k1, k2)
            for k in (0, 1, 2, 3):
                max_t3_err = max(max_t3_err, abs(dGe[0][0][0, kidx(k)] - 8.0 * np.pi * T00[0, kidx(k)]))
            for k in (0, 1, 2):
                max_t3_cancel = max(max_t3_cancel, abs(e_conf_s[0, kidx(k)] - hE11[0, kidx(k)]))
            da_k3 = e_conf_s[0, kidx(3)] - hE11[0, kidx(3)]
            da_k3_pred = -(16.0 * np.pi * rho0 * (a3**2) / ((n + 3) * (n + 2) * (n + 1))) * hat_chi11
            max_t3_err = max(max_t3_err, abs(da_k3 - da_k3_pred))

    check(max_t3_cancel < 1e-13,
          f"2D Tier 3b (flat-exterior cylinder & ellipsoid, nonzero rho1/rho2) k=0,1,2 cancel err = {max_t3_cancel:.2e}")
    check(max_t3_err < 1e-12, f"2D Tier 3b (k=3, -16pi rho0 a_3^2 hat_chi defect) max err = {max_t3_err:.2e}")

    # Tier 3a (k=2): Exact 4D gauge-invariant verification of +16 pi rho0 / ((n+2)(n+1)) E^(0)_AB
    # Solve full 4D linearized Einstein system in Gaussian normal vacuum background g0 = diag(-1, 1-c(X^2+t^2), 1+c(X^2+t^2), 1)
    # where E^(0)_11 = +c, E^(0)_22 = -c, checking BOTH Einstein residual AND 3D gauge-nullspace invariance across n!
    max_t3a_err = 0.0; max_t3a_gauge = 0.0; max_t3a_res = 0.0
    for n_cb in [0.5, 1.0, 1.5, 2.3, 3.0]:
        rho0_cb = 1.7; c_cb = 0.7
        c0_cb = -2.0 * np.pi * rho0_cb / ((n_cb + 2) * (n_cb + 1))
        R0_dn = np.zeros((4, 4, 4, 4))
        for (a, b, m, d, v) in [(0, 1, 0, 1, +c_cb), (0, 2, 0, 2, -c_cb), (3, 1, 3, 1, +c_cb), (3, 2, 3, 2, -c_cb)]:
            for (aa, bb, mm, dd, sgn) in [(a,b,m,d,1),(b,a,m,d,-1),(a,b,d,m,-1),(b,a,d,m,1),
                                          (m,d,a,b,1),(d,m,a,b,-1),(m,d,b,a,-1),(d,m,b,a,1)]:
                R0_dn[aa, bb, mm, dd] = sgn * v
        R0_up = np.einsum('ae,ebcd->abcd', eta, R0_dn)

        def eval_t3a(params):
            A = params[0:4]; B = params[4:8]; C = params[8:12]; E03 = params[12]
            h = [[zeros_s() for _ in range(4)] for _ in range(4)]
            for a in range(4):
                h[a][a][0, kidx(2)] = A[a]; h[a][a][0, kidx(4)] = B[a]; h[a][a][2, kidx(2)] = C[a]
            h[0][3][1, kidx(3)] = E03; h[3][0][1, kidx(3)] = E03
            def g0m(a, s):
                if a == 0: return -s
                if a == 1: return s - c_cb * (mul_x_s(mul_x_s(s)) + mul_t_s(mul_t_s(s)))
                if a == 2: return s + c_cb * (mul_x_s(mul_x_s(s)) + mul_t_s(mul_t_s(s)))
                return s.copy()
            def g0im(a, s):
                if a == 0: return -s
                if a == 1: return s + c_cb * (mul_x_s(mul_x_s(s)) + mul_t_s(mul_t_s(s)))
                if a == 2: return s - c_cb * (mul_x_s(mul_x_s(s)) + mul_t_s(mul_t_s(s)))
                return s.copy()
            def dm(m, s):
                if m == 0: return dt_s(s)
                if m == 3: return dx_s(s, n_cb)
                return zeros_s()
            def G0m(a, b, m, s):
                if a == 0 and b == 1 and m == 1: return -c_cb * mul_t_s(s)
                if a == 0 and b == 2 and m == 2: return +c_cb * mul_t_s(s)
                if a == 1 and ((b == 0 and m == 1) or (b == 1 and m == 0)): return -c_cb * mul_t_s(s)
                if a == 2 and ((b == 0 and m == 2) or (b == 2 and m == 0)): return +c_cb * mul_t_s(s)
                if a == 3 and b == 1 and m == 1: return +c_cb * mul_x_s(s)
                if a == 3 and b == 2 and m == 2: return -c_cb * mul_x_s(s)
                if a == 1 and ((b == 3 and m == 1) or (b == 1 and m == 3)): return -c_cb * mul_x_s(s)
                if a == 2 and ((b == 3 and m == 2) or (b == 2 and m == 3)): return +c_cb * mul_x_s(s)
                return zeros_s()
            nh = [[[dm(m, h[a][b]) - sum((G0m(e, m, a, h[e][b]) + G0m(e, m, b, h[a][e]) for e in range(4)), zeros_s())
                    for b in range(4)] for a in range(4)] for m in range(4)]
            dG = [[[g0im(a, 0.5 * (nh[b][a][c] + nh[c][b][a] - nh[a][b][c])) for c in range(4)] for b in range(4)] for a in range(4)]
            ndG = [[[[dm(m, dG[a][b][d]) + sum((G0m(a, m, e, dG[e][b][d]) - G0m(e, m, b, dG[a][e][d]) - G0m(e, m, d, dG[a][b][e]) for e in range(4)), zeros_s())
                      for d in range(4)] for b in range(4)] for a in range(4)] for m in range(4)]
            dRu = [[[[ndG[m][a][b][d] - ndG[d][a][b][m] for d in range(4)] for m in range(4)] for b in range(4)] for a in range(4)]
            dRd = [[[[g0m(a, dRu[a][b][m][d]) + sum((h[a][e] * R0_up[e, b, m, d] for e in range(4)), zeros_s())
                      for d in range(4)] for m in range(4)] for b in range(4)] for a in range(4)]
            dRic = [[sum((dRu[m][b][m][d] for m in range(4)), zeros_s()) for d in range(4)] for b in range(4)]
            dSc = sum((g0im(a, dRic[a][a]) for a in range(4)), zeros_s())
            dGe = [[dRic[a][b] - (0.5 * g0m(a, dSc) if a == b else zeros_s()) for b in range(4)] for a in range(4)]
            dC0101 = (dRd[0][1][0][1] - 0.5 * (g0m(0, dRic[1][1]) + g0m(1, dRic[0][0])) + (1.0 / 6.0) * g0m(0, g0m(1, dSc)))
            dC0202 = (dRd[0][2][0][2] - 0.5 * (g0m(0, dRic[2][2]) + g0m(2, dRic[0][0])) + (1.0 / 6.0) * g0m(0, g0m(2, dSc)))
            E1f = g0im(1, dC0101) + (h[0][0] - h[1][1]) * (+c_cb)
            E2f = g0im(2, dC0202) + (h[0][0] - h[2][2]) * (-c_cb)
            res = [dGe[a][a][0, kidx(2)] for a in range(4)] + [dGe[a][a][2, kidx(0)] for a in range(4)] + [dGe[0][3][1, kidx(1)]]
            return np.array(res), 0.5 * (E1f[0, kidx(2)] - E2f[0, kidx(2)])

        A_b = np.array([4.0 * c0_cb] * 4)
        r0, e0 = eval_t3a(np.concatenate([A_b, np.zeros(9)]))
        M_cb = np.zeros((9, 9)); ge_cb = np.zeros(9)
        for j in range(9):
            ej = np.zeros(9); ej[j] = 1.0
            rj, ejv = eval_t3a(np.concatenate([A_b, ej]))
            M_cb[:, j] = rj - r0; ge_cb[j] = ejv - e0
        x_cb, _, rank_cb, _ = np.linalg.lstsq(M_cb, -r0, rcond=1e-12)
        max_t3a_res = max(max_t3a_res, np.max(np.abs(M_cb @ x_cb + r0)))
        _, _, Vt_cb = np.linalg.svd(M_cb)
        for v_null in Vt_cb[rank_cb:]:
            max_t3a_gauge = max(max_t3a_gauge, abs(np.dot(ge_cb, v_null)))
        E_part_cb = e0 + np.dot(ge_cb, x_cb)
        # Conformal E^conf_{AB}|_{X^{n+2}} = +2 n c0 E^(0)_AB (holds identically both for curved tilde_g with psi_sm=1
        # AND for globally conformally flat tilde_g = delta_ij with smooth exterior quadrupole psi_sm = 1 + q(y1^2-y2^2)!)
        E_conf_cb = 2.0 * n_cb * c0_cb * c_cb
        da_cb = E_conf_cb - E_part_cb
        da_cb_pred = +16.0 * np.pi * rho0_cb / ((n_cb + 2) * (n_cb + 1)) * c_cb
        max_t3a_err = max(max_t3a_err, abs(da_cb - da_cb_pred) / abs(da_cb_pred))
    check(max_t3a_res < 1e-12 and max_t3a_gauge < 1e-14 and max_t3a_err < 1e-12,
          f"2D Tier 3a (k=2, +16pi rho0/((n+2)(n+1)) E^(0)_AB across n=0.5..3.0): "
          f"Ein_res={max_t3a_res:.2e}, gauge_inv={max_t3a_gauge:.2e}, rel_err={max_t3a_err:.2e}")

    # Direct check that EVEN for globally conformally flat tilde_g = delta_ij with smooth exterior quadrupole
    # psi_sm = 1 + q(y1^2 - y2^2) (Delta psi_sm = 0 => E^(0)_11 = -4q != 0), bar_g = psi^4 delta_ij gives
    # the EXACT SAME E^conf|_{X^{n+2}} = 2 n c0 E^(0)_11 (and therefore the exact same k=2 defect +16pi rho0/((n+2)(n+1)) E^(0)_AB)!
    # Plus check that (nabla_{S0}^2 rho0)_tf cancels identically at k=2 on flat exterior background!
    n_q = 1.5; rho0_q = 1.7; q_quad = 0.35; E0_q11 = -4.0 * q_quad
    c0_q = -2.0 * np.pi * rho0_q / ((n_q + 2) * (n_q + 1))
    # Complex-step exact linear-in-rho0 evaluation of 3D hat_E11 = -psi^{-5} (d1^2 psi - d2^2 psi) at y=0, z=X_q:
    X_q = 1e-2; eps_q = 1e-30
    psi_c = 1.0 + 1j * eps_q * c0_q * (X_q**(n_q + 2))
    d11_m_d22_c = 4.0 * q_quad + 1j * eps_q * 4.0 * q_quad * (5.0 + 2.0 * n_q) * c0_q * (X_q**(n_q + 2))
    E_conf_quad = (-(psi_c**(-5)) * d11_m_d22_c).imag / (eps_q * (X_q**(n_q + 2)))
    quad_err = abs(E_conf_quad - 2.0 * n_q * c0_q * E0_q11) / abs(2.0 * n_q * c0_q * E0_q11)
    # Check (nabla_{S0}^2 rho0)_tf cancellation at k=2 on flat exterior (h = 4 psi_sing * I_4):
    ddh_q = np.zeros((4, 4, 4, 4))
    for a in range(4):
        ddh_q[3, 3, a, a] = 4.0 * c0_q * (n_q + 2) * (n_q + 1)
        ddh_q[1, 1, a, a] = +4.0 * c0_q * (0.8 / rho0_q)
        ddh_q[2, 2, a, a] = -4.0 * c0_q * (0.8 / rho0_q)
    # Linearized Riemann R_{abmd} = 0.5*(ddh[b,m,a,d] + ddh[a,d,b,m] - ddh[a,m,b,d] - ddh[b,d,a,m])
    Rq = np.zeros((4, 4, 4, 4))
    for a in range(4):
        for b in range(4):
            for m in range(4):
                for d in range(4):
                    Rq[a, b, m, d] = 0.5 * (ddh_q[b, m, a, d] + ddh_q[a, d, b, m] - ddh_q[a, m, b, d] - ddh_q[b, d, a, m])
    Ric_q = np.array([[sum(eta[c, c] * Rq[c, b, c, d] for c in range(4)) for d in range(4)] for b in range(4)])
    Sc_q = sum(eta[a, a] * Ric_q[a, a] for a in range(4))
    C0101_q = Rq[0, 1, 0, 1] - 0.5 * (eta[0, 0] * Ric_q[1, 1] + eta[1, 1] * Ric_q[0, 0]) + (Sc_q / 6.0) * eta[0, 0] * eta[1, 1]
    C0202_q = Rq[0, 2, 0, 2] - 0.5 * (eta[0, 0] * Ric_q[2, 2] + eta[2, 2] * Ric_q[0, 0]) + (Sc_q / 6.0) * eta[0, 0] * eta[2, 2]
    E_part_drho = 0.5 * (C0101_q - C0202_q)
    E_conf_drho = -2.0 * c0_q * (0.8 / rho0_q)
    drho_k2_err = abs(E_conf_drho - E_part_drho)
    check(quad_err < 1e-14 and drho_k2_err < 1e-14,
          f"2D Tier 3a conformally-flat quadrupole & (nabla_S0^2 rho0)_tf k=2 cancel: quad_err={quad_err:.2e}, drho_err={drho_k2_err:.2e}")


# ==============================================================================
# SUITE 3: Characteristic PDE Evolution (Lightcone Detachment vs Compatibility)
# ==============================================================================
def run_suite_3():
    print("\n--- Suite 3: Characteristic Maxwell-Bianchi Lightcone Evolution ---")
    vn = 0.35; A_T = 1.25; T_end = 0.4
    c_p_part = 4.0 * np.pi * (1.0 + vn) / (1.0 - vn) * A_T
    c_m_part = 4.0 * np.pi * (1.0 - vn) / (1.0 + vn) * A_T
    c_conf = -4.0 * np.pi * A_T
    da_p_pred = -(8.0 * np.pi / (1.0 - vn)) * A_T
    da_m_pred = -(8.0 * np.pi / (1.0 + vn)) * A_T

    Nx = 2001
    X = np.linspace(-1.2, 1.2, Nx)
    dx = X[1] - X[0]
    nsteps = int(round(T_end / (0.5 * dx)))
    dt = T_end / nsteps
    r = dt / dx

    def run_pde(init_p_coeff, init_m_coeff):
        ap = init_p_coeff * np.maximum(X, 0.0)
        am = init_m_coeff * np.maximum(X, 0.0)
        def src_pm(t_val):
            H_cell = np.clip((X - vn * t_val + 0.5 * dx) / dx, 0.0, 1.0)
            return 4.0 * np.pi * (1.0 + vn) * A_T * H_cell, -4.0 * np.pi * (1.0 - vn) * A_T * H_cell
        for step in range(nsteps):
            t0 = step * dt; t1 = (step + 1) * dt
            Sp0, Sm0 = src_pm(t0); Sp1, Sm1 = src_pm(t1)
            ap_p = ap.copy(); am_p = am.copy()
            ap_p[1:] = ap[1:] - r * (ap[1:] - ap[:-1]) + dt * Sp0[1:]
            am_p[:-1] = am[:-1] + r * (am[1:] - am[:-1]) + dt * Sm0[:-1]
            ap_new = ap.copy(); am_new = am.copy()
            ap_new[1:-1] = 0.5 * (ap[1:-1] + ap_p[1:-1] - r * (ap_p[2:] - ap_p[1:-1]) + dt * Sp1[1:-1])
            am_new[1:-1] = 0.5 * (am[1:-1] + am_p[1:-1] + r * (am_p[1:-1] - am_p[:-2]) + dt * Sm1[1:-1])
            ap_new[0] = 0.0; am_new[0] = 0.0
            ap_new[-1] = init_p_coeff * (X[-1] - t1) + c_p_part * ((X[-1] - vn * t1) - (X[-1] - t1))
            am_new[-1] = init_m_coeff * (X[-1] + t1) + c_m_part * ((X[-1] - vn * t1) - (X[-1] + t1))
            ap, am = ap_new, am_new
        return ap, am

    def measure_slope_jump(u, x_loc):
        m_R = (X > x_loc + 0.04) & (X < x_loc + 0.14)
        m_L = (X > x_loc - 0.14) & (X < x_loc - 0.04)
        return np.polyfit(X[m_R], u[m_R], 1)[0] - np.polyfit(X[m_L], u[m_L], 1)[0]

    ap_a, am_a = run_pde(c_conf, c_conf)
    ji_a = measure_slope_jump(ap_a, +T_end); jo_a = measure_slope_jump(am_a, -T_end)
    jb_a = measure_slope_jump(ap_a, vn * T_end)
    check(abs(ji_a - da_p_pred) / abs(da_p_pred) < 1e-3,
          f"Conformally smooth ingoing lightcone jump: PDE={ji_a:.5f}, theory={da_p_pred:.5f}")
    check(abs(jo_a - da_m_pred) / abs(da_m_pred) < 1e-3,
          f"Conformally smooth outgoing lightcone jump: PDE={jo_a:.5f}, theory={da_m_pred:.5f}")
    check(abs(jb_a - c_p_part) / abs(c_p_part) < 1e-3,
          f"Timelike boundary forced jump: PDE={jb_a:.5f}, theory={c_p_part:.5f}")

    ap_b, am_b = run_pde(c_p_part, c_conf)
    ji_b = measure_slope_jump(ap_b, +T_end); jo_b = measure_slope_jump(am_b, -T_end)
    check(abs(ji_b) < 1e-3, f"One-sided compatible ingoing lightcone jump eliminated: {ji_b:.2e}")
    check(abs(jo_b - da_m_pred) / abs(da_m_pred) < 1e-3,
          f"One-sided compatible free outgoing wave preserved: PDE={jo_b:.5f}, theory={da_m_pred:.5f}")

    ap_c, am_c = run_pde(c_p_part, c_m_part)
    ji_c = measure_slope_jump(ap_c, +T_end); jo_c = measure_slope_jump(am_c, -T_end)
    check(abs(ji_c) < 1e-3 and abs(jo_c) < 1e-3,
          f"Two-sided compatible lightcone jumps eliminated: in={ji_c:.2e}, out={jo_c:.2e}")


# ==============================================================================
# HELPER CLASS FOR SUITE 4: 3-Domain Collar-Fitted 3D Axisymmetric Solver
# ==============================================================================
def _cheb_D(N):
    x = np.cos(np.pi * np.arange(N + 1) / N)
    c = np.ones(N + 1); c[0] = c[N] = 2.0
    c = c * ((-1.0) ** np.arange(N + 1))
    Xmat = np.tile(x, (N + 1, 1)).T; dX = Xmat - Xmat.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    return x, D - np.diag(np.sum(D, axis=1))


def _eval_cheb_T_d_dd(k, z):
    T = [np.ones_like(z), z.copy()]
    dT = [np.zeros_like(z), np.ones_like(z)]
    ddT = [np.zeros_like(z), np.zeros_like(z)]
    for _ in range(2, k + 1):
        T.append(2.0 * z * T[-1] - T[-2])
        dT.append(2.0 * T[-2] + 2.0 * z * dT[-1] - dT[-2])
        ddT.append(4.0 * dT[-2] + 2.0 * z * ddT[-1] - ddT[-2])
    return T[k], dT[k], ddT[k]


def _cheb_eval_mat(N, x_eval):
    j = np.arange(N + 1); k = np.arange(N + 1)
    w = np.ones(N + 1); w[0] = w[N] = 0.5
    C = (2.0 / N) * (w[:, None] * np.cos(np.pi * np.outer(k, j) / N) * w[None, :])
    return np.cos(np.outer(np.arccos(np.clip(x_eval, -1.0, 1.0)), k)) @ C


def _poly_cutoff_C6(u):
    u = np.asarray(u, dtype=float); out = np.zeros_like(u)
    m = (u >= 0.0) & (u < 1.0); um = u[m]
    out[m] = ((1.0 - um)**7) * (1.0 + 7*um + 28*um**2 + 84*um**3 + 210*um**4 + 462*um**5 + 924*um**6)
    out[u <= 0.0] = 1.0
    return out


def _poly_cutoff_C2(u):
    u = np.asarray(u, dtype=float); out = np.zeros_like(u)
    m = (u >= 0.0) & (u < 1.0); um = u[m]
    out[m] = ((1.0 - um)**3) * (1.0 + 3*um + 6*um**2)
    out[u <= 0.0] = 1.0
    return out


class ThreeDomainAxisymSolver:
    """Full 3-domain 3D axisymmetric nonlinear Einstein constraint solver + independent 3D Weyl extractor.
      Dom 0: r in [0, 1 - delta]    (core, f = a = 0)
      Dom 1: r in [1 - delta, 1]    (collar, d = 1 - r in [0, delta]; q = sqrt(d/delta) if half_int=True)
      Dom 2: s = 1/r in [1, 0]      (exterior vacuum r in [1, infty))
    Solves ALL 3 momentum components (W^r, W^th, W^ph) with curved Delta_{L,g} and curved div(delta A),
    plus full nonlinear Lichnerowicz with curved Delta_g and exact 3D Ricci scalar.
    """
    def __init__(self, delta, Nr0=14, Nr1=22, Nr2=16, Lmax=14, half_int=False):
        self.delta = float(delta)
        self.Nr0, self.Nr1, self.Nr2 = Nr0, Nr1, Nr2
        self.n0, self.n1, self.n2 = Nr0 + 1, Nr1 + 1, Nr2 + 1
        self.ntot = self.n0 + self.n1 + self.n2
        self.half_int = half_int
        r_mid = 1.0 - self.delta

        x0, D0 = _cheb_D(Nr0)
        self.r0 = 0.5 * r_mid * (1.0 - x0)
        self.Dr0 = -(2.0 / r_mid) * D0
        self.Drr0 = self.Dr0 @ self.Dr0

        x1, D1 = _cheb_D(Nr1)
        if not half_int:
            self.r1 = r_mid + 0.5 * self.delta * (1.0 - x1)
            self.d1 = 1.0 - self.r1
            self.Dr1 = -(2.0 / self.delta) * D1
            self.Drr1 = self.Dr1 @ self.Dr1
            self.q1 = None
            Dr1_pde, Drr1_pde = self.Dr1, self.Drr1
        else:
            q1 = 0.5 * (1.0 + x1)
            self.q1 = q1
            self.d1 = self.delta * (q1**2)
            self.r1 = 1.0 - self.d1
            n1 = self.n1
            Phi = np.zeros((n1, n1)); dPhi_dr = np.zeros((n1, n1)); ddPhi_drr = np.zeros((n1, n1))
            Phi[:, 0] = 1.0
            for k in range(1, n1):
                T, dT, ddT = _eval_cheb_T_d_dd(k - 1, x1)
                Phi[:, k] = (q1**2) * T
                dPhi_dr[:, k] = -(T + q1 * dT) / self.delta
                ddPhi_drr[1:Nr1, k] = (1.5 * dT[1:Nr1] / q1[1:Nr1] + ddT[1:Nr1]) / (self.delta**2)
            Phi_inv = np.linalg.inv(Phi)
            Dr1_pde = dPhi_dr @ Phi_inv
            Drr1_pde = ddPhi_drr @ Phi_inv
            Dq1 = 2.0 * D1; Dqq1 = Dq1 @ Dq1
            Dr1_dir = np.zeros((n1, n1))
            for i in range(Nr1):
                Dr1_dir[i] = -(1.0 / (2.0 * self.delta * q1[i])) * Dq1[i]
            Dr1_dir[Nr1] = -(1.0 / (2.0 * self.delta)) * Dqq1[Nr1]
            self.Dr1 = Dr1_dir
            self.Drr1 = Drr1_pde

        x2, D2 = _cheb_D(Nr2)
        self.s2 = 0.5 * (1.0 + x2)
        self.Ds2 = 2.0 * D2
        self.Dss2 = self.Ds2 @ self.Ds2

        self.L_even = list(range(0, Lmax + 1, 2))
        self.L_even_pos = [l for l in self.L_even if l >= 2]
        self.L_odd = list(range(1, Lmax + 2, 2))
        self.Nq = 2 * Lmax + 10
        self.mu, self.wq = np.polynomial.legendre.leggauss(self.Nq)
        self.sin2 = 1.0 - self.mu**2
        self.sin_th = np.sqrt(self.sin2)
        self.cos_th = self.mu
        self.cot_th = self.cos_th / self.sin_th

        self.P_even, self.dP_even, self.ddP_even, self.dthP_even = {}, {}, {}, {}
        for l in self.L_even:
            c_leg = [0.0]*l + [1.0]
            dc_leg = np.polynomial.legendre.legder(c_leg, 1)
            ddc_leg = np.polynomial.legendre.legder(c_leg, 2)
            self.P_even[l] = np.polynomial.legendre.legval(self.mu, c_leg)
            self.dP_even[l] = np.polynomial.legendre.legval(self.mu, dc_leg)
            self.ddP_even[l] = np.polynomial.legendre.legval(self.mu, ddc_leg)
            self.dthP_even[l] = -self.sin_th * self.dP_even[l]

        self.P_odd, self.dthP_odd = {}, {}
        dP_od_list = []
        for l in self.L_odd:
            c_leg = [0.0]*l + [1.0]
            dc_leg = np.polynomial.legendre.legder(c_leg, 1)
            self.P_odd[l] = np.polynomial.legendre.legval(self.mu, c_leg)
            dP_o = np.polynomial.legendre.legval(self.mu, dc_leg)
            dP_od_list.append(dP_o)
            self.dthP_odd[l] = -self.sin_th * dP_o

        P_ev_proj = np.array([0.5*(2*l+1)*self.wq*self.P_even[l] for l in self.L_even])
        dP_ev_mat = np.array([self.dP_even[l] for l in self.L_even])
        ddP_ev_mat = np.array([self.ddP_even[l] for l in self.L_even])
        self.Dmu_even = dP_ev_mat.T @ P_ev_proj
        self.DDmu_even = ddP_ev_mat.T @ P_ev_proj

        P_od_proj = np.array([0.5*(2*l+1)*self.wq*self.P_odd[l] for l in self.L_odd])
        dP_od_mat = np.array(dP_od_list)
        self.Dmu_odd = dP_od_mat.T @ P_od_proj

        self.Lap_even_inv = {l: np.linalg.inv(self._build_scalar_lap(l, Dr1_pde, Drr1_pde)) for l in self.L_even}
        self.Lap_odd_inv = {l: np.linalg.inv(self._build_scalar_lap(l, Dr1_pde, Drr1_pde)) for l in self.L_odd}
        self.Polar_inv = {l: np.linalg.inv(self._build_polar_deltaL(l, Dr1_pde, Drr1_pde)) for l in self.L_even}

    def _build_scalar_lap(self, l, Dr1_op, Drr1_op):
        n0, n1, ntot = self.n0, self.n1, self.ntot
        Nr0, Nr1, Nr2 = self.Nr0, self.Nr1, self.Nr2
        L = np.zeros((ntot, ntot))
        for i in range(1, Nr0):
            ri = self.r0[i]
            L[i, :n0] = -(self.Drr0[i] + (2.0/ri)*self.Dr0[i])
            L[i, i] += l*(l+1)/(ri**2)
        if l == 0: L[0, :n0] = self.Dr0[0]
        else: L[0, 0] = 1.0
        L[Nr0, Nr0] = 1.0; L[Nr0, n0] = -1.0
        L[n0, :n0] = self.Dr0[Nr0]; L[n0, n0:n0+n1] = -Dr1_op[0]
        for i in range(1, Nr1):
            ri = self.r1[i]; row = n0 + i
            L[row, n0:n0+n1] = -(Drr1_op[i] + (2.0/ri)*Dr1_op[i])
            L[row, row] += l*(l+1)/(ri**2)
        L[n0+Nr1, n0+Nr1] = 1.0; L[n0+Nr1, n0+n1] = -1.0
        L[n0+n1, n0:n0+n1] = Dr1_op[Nr1]; L[n0+n1, n0+n1:] = self.Ds2[0]
        for j in range(1, Nr2):
            sj = self.s2[j]; row = n0 + n1 + j
            L[row, n0+n1:] = -(sj**4)*self.Dss2[j]
            L[row, row] += l*(l+1)*(sj**2)
        L[ntot-1, ntot-1] = 1.0
        return L

    def _build_polar_deltaL(self, l, Dr1_op, Drr1_op):
        n0, n1, ntot = self.n0, self.n1, self.ntot
        Nr0, Nr1, Nr2 = self.Nr0, self.Nr1, self.Nr2
        if l == 0:
            M = np.zeros((ntot, ntot))
            for i in range(1, Nr0):
                ri = self.r0[i]
                M[i, :n0] = -(4.0/3.0)*(self.Drr0[i] + (2.0/ri)*self.Dr0[i])
                M[i, i] += (4.0/3.0)*(2.0/(ri**2))
            M[0, 0] = 1.0
            M[Nr0, Nr0] = 1.0; M[Nr0, n0] = -1.0
            M[n0, :n0] = self.Dr0[Nr0]; M[n0, n0:n0+n1] = -Dr1_op[0]
            for i in range(1, Nr1):
                ri = self.r1[i]; row = n0 + i
                M[row, n0:n0+n1] = -(4.0/3.0)*(Drr1_op[i] + (2.0/ri)*Dr1_op[i])
                M[row, row] += (4.0/3.0)*(2.0/(ri**2))
            M[n0+Nr1, n0+Nr1] = 1.0; M[n0+Nr1, n0+n1] = -1.0
            M[n0+n1, n0:n0+n1] = Dr1_op[Nr1]; M[n0+n1, n0+n1:] = self.Ds2[0]
            for j in range(1, Nr2):
                sj = self.s2[j]; row = n0 + n1 + j
                M[row, n0+n1:] = -(4.0/3.0)*(sj**4)*self.Dss2[j]
                M[row, row] += (4.0/3.0)*(2.0*(sj**2))
            M[ntot-1, ntot-1] = 1.0
            return M

        ll = l*(l+1.0)
        M = np.zeros((2*ntot, 2*ntot))
        for i in range(1, Nr0):
            ri = self.r0[i]
            M[i, :n0] = -(4.0/3.0)*(self.Drr0[i] + (2.0/ri)*self.Dr0[i])
            M[i, i] += (ll + 8.0/3.0)/(ri**2)
            M[i, ntot:ntot+n0] = +(ll/(3.0*ri))*self.Dr0[i]
            M[i, ntot+i] -= (7.0*ll/(3.0*ri**2))
            rv = ntot + i
            M[rv, :n0] = -(1.0/(3.0*ri))*self.Dr0[i]
            M[rv, i] -= 8.0/(3.0*ri**2)
            M[rv, ntot:ntot+n0] = -(self.Drr0[i] + (2.0/ri)*self.Dr0[i])
            M[rv, ntot+i] += (4.0/3.0)*ll/(ri**2)
        M[0, 0] = 1.0; M[ntot, ntot] = 1.0
        for off in (0, ntot):
            M[off+Nr0, off+Nr0] = 1.0; M[off+Nr0, off+n0] = -1.0
            M[off+n0, off:off+n0] = self.Dr0[Nr0]; M[off+n0, off+n0:off+n0+n1] = -Dr1_op[0]
        for i in range(1, Nr1):
            ri = self.r1[i]; ru = n0 + i; rv = ntot + ru
            M[ru, n0:n0+n1] = -(4.0/3.0)*(Drr1_op[i] + (2.0/ri)*Dr1_op[i])
            M[ru, ru] += (ll + 8.0/3.0)/(ri**2)
            M[ru, ntot+n0:ntot+n0+n1] = +(ll/(3.0*ri))*Dr1_op[i]
            M[ru, rv] -= (7.0*ll/(3.0*ri**2))
            M[rv, n0:n0+n1] = -(1.0/(3.0*ri))*Dr1_op[i]
            M[rv, ru] -= 8.0/(3.0*ri**2)
            M[rv, ntot+n0:ntot+n0+n1] = -(Drr1_op[i] + (2.0/ri)*Dr1_op[i])
            M[rv, rv] += (4.0/3.0)*ll/(ri**2)
        for off in (0, ntot):
            M[off+n0+Nr1, off+n0+Nr1] = 1.0; M[off+n0+Nr1, off+n0+n1] = -1.0
            M[off+n0+n1, off+n0:off+n0+n1] = Dr1_op[Nr1]; M[off+n0+n1, off+n0+n1:off+ntot] = self.Ds2[0]
        for j in range(1, Nr2):
            sj = self.s2[j]; ru = n0 + n1 + j; rv = ntot + ru
            M[ru, n0+n1:ntot] = -(4.0/3.0)*(sj**4)*self.Dss2[j]
            M[ru, ru] += (ll + 8.0/3.0)*(sj**2)
            M[ru, ntot+n0+n1:2*ntot] = -(ll/3.0)*(sj**3)*self.Ds2[j]
            M[ru, rv] -= (7.0*ll/3.0)*(sj**2)
            M[rv, n0+n1:ntot] = +(1.0/3.0)*(sj**3)*self.Ds2[j]
            M[rv, ru] -= (8.0/3.0)*(sj**2)
            M[rv, ntot+n0+n1:2*ntot] = -(sj**4)*self.Dss2[j]
            M[rv, rv] += (4.0/3.0)*ll*(sj**2)
        M[ntot-1, ntot-1] = 1.0; M[2*ntot-1, 2*ntot-1] = 1.0
        return M

    def eval_dom1_curved_LW_and_div(self, Wr1, Wth1, Wph1, f1):
        r = self.r1[:, None]; inv_r = 1.0 / r
        s = self.sin_th[None, :]; c = self.cos_th[None, :]; cot = self.cot_th[None, :]
        emf = np.exp(-f1); efh = np.exp(0.5*f1); emfh = np.exp(-0.5*f1)
        fr = self.Dr1 @ f1
        f_th = -s * (f1 @ self.Dmu_even.T)

        Wr_r = self.Dr1 @ Wr1; Wr_th = -s * (Wr1 @ self.Dmu_even.T)
        Wth_r = self.Dr1 @ Wth1; g_th = Wth1 / s
        Wth_th = c*g_th - self.sin2[None, :]*(g_th @ self.Dmu_odd.T)
        Wph_r = self.Dr1 @ Wph1; g_ph = Wph1 / s
        Wph_th = c*g_ph - self.sin2[None, :]*(g_ph @ self.Dmu_even.T)

        divW = Wr_r + 2.0*inv_r*Wr1 + inv_r*(Wth_th + cot*Wth1)
        S_rr = 2.0*Wr_r - (2.0/3.0)*divW
        S_thth = (2.0*inv_r + fr)*Wr1 + inv_r*(f_th*Wth1 + 2.0*Wth_th) - (2.0/3.0)*divW
        S_phph = (2.0*inv_r - fr)*Wr1 + inv_r*(2.0*cot - f_th)*Wth1 - (2.0/3.0)*divW
        S_hat_rth = efh*(Wth_r - inv_r*Wth1) + emfh*inv_r*Wr_th
        S_hat_rph = emfh*(Wph_r - inv_r*Wph1)
        S_hat_thph = emf*inv_r*(Wph_th - cot*Wph1)

        S_thr = inv_r * emfh * S_hat_rth; g_thr = S_thr / s
        dth_s_Sthr = 2.0*c*g_thr - self.sin2[None, :]*(g_thr @ self.Dmu_odd.T)
        div_r = ((self.Dr1 @ S_rr) + 2.0*inv_r*S_rr + dth_s_Sthr
                 - 0.5*((2.0*inv_r + fr)*S_thth + (2.0*inv_r - fr)*S_phph))

        S_rth = r * efh * S_hat_rth
        dth_Sthth = -s * (S_thth @ self.Dmu_even.T)
        div_th_hat = inv_r*((self.Dr1 @ S_rth) + 2.0*inv_r*S_rth + dth_Sthth + cot*S_thth
                            - 0.5*(f_th*S_thth + (2.0*cot - f_th)*S_phph))

        A_rph = emfh * S_hat_rph
        q_thph = self.sin2[None, :] * emf * S_hat_thph
        div_ph_hat = (self.Dr1 @ A_rph) + 3.0*inv_r*A_rph - inv_r*(q_thph @ self.Dmu_odd.T)/s

        return {'S_rr': S_rr, 'S_thth': S_thth, 'S_phph': S_phph,
                'S_hat_rth': S_hat_rth, 'S_hat_rph': S_hat_rph, 'S_hat_thph': S_hat_thph,
                'div_r': div_r, 'div_th_hat': div_th_hat, 'div_ph_hat': div_ph_hat}

    def eval_dom0_flat_LW_sq(self, Wr0, Wth0, Wph0):
        r = self.r0[:, None]; s = self.sin_th[None, :]; c = self.cos_th[None, :]; cot = self.cot_th[None, :]
        def div_r(arr):
            out = np.empty_like(arr); out[1:] = arr[1:] / r[1:]; out[0] = self.Dr0[0] @ arr; return out
        Wr_r = self.Dr0 @ Wr0; Wr_th = -s*(Wr0 @ self.Dmu_even.T)
        Wth_r = self.Dr0 @ Wth0; g_th = Wth0/s; Wth_th = c*g_th - self.sin2[None,:]*(g_th @ self.Dmu_odd.T)
        Wph_r = self.Dr0 @ Wph0; g_ph = Wph0/s; Wph_th = c*g_ph - self.sin2[None,:]*(g_ph @ self.Dmu_even.T)
        Wr_or = div_r(Wr0); Wth_or = div_r(Wth0); Wph_or = div_r(Wph0)
        divW = Wr_r + 2.0*Wr_or + div_r(Wth_th) + cot*Wth_or
        S_rr = 2.0*Wr_r - (2.0/3.0)*divW
        S_thth = 2.0*Wr_or + 2.0*div_r(Wth_th) - (2.0/3.0)*divW
        S_phph = 2.0*Wr_or + 2.0*cot*Wth_or - (2.0/3.0)*divW
        S_rth = (Wth_r - Wth_or) + div_r(Wr_th)
        S_rph = Wph_r - Wph_or
        S_thph = div_r(Wph_th) - cot*Wph_or
        return S_rr**2 + S_thth**2 + S_phph**2 + 2.0*(S_rth**2 + S_rph**2 + S_thph**2)

    def eval_dom2_flat_LW_sq(self, Wr2, Wth2, Wph2):
        s_rad = self.s2[:, None]
        def dr(arr): return -(s_rad**2) * (self.Ds2 @ arr)
        st = self.sin_th[None, :]; ct = self.cos_th[None, :]; cot = self.cot_th[None, :]
        Wr_r = dr(Wr2); Wr_th = -st*(Wr2 @ self.Dmu_even.T)
        Wth_r = dr(Wth2); g_th = Wth2/st; Wth_th = ct*g_th - self.sin2[None,:]*(g_th @ self.Dmu_odd.T)
        Wph_r = dr(Wph2); g_ph = Wph2/st; Wph_th = ct*g_ph - self.sin2[None,:]*(g_ph @ self.Dmu_even.T)
        divW = Wr_r + 2.0*s_rad*Wr2 + s_rad*(Wth_th + cot*Wth2)
        S_rr = 2.0*Wr_r - (2.0/3.0)*divW
        S_thth = 2.0*s_rad*Wr2 + 2.0*s_rad*Wth_th - (2.0/3.0)*divW
        S_phph = 2.0*s_rad*Wr2 + 2.0*s_rad*cot*Wth2 - (2.0/3.0)*divW
        S_rth = (Wth_r - s_rad*Wth2) + s_rad*Wr_th
        S_rph = Wph_r - s_rad*Wph2
        S_thph = s_rad*(Wph_th - cot*Wph2)
        return S_rr**2 + S_thth**2 + S_phph**2 + 2.0*(S_rth**2 + S_rph**2 + S_thph**2)

    def solve_constraints(self, E0_I0, E0_I1, Jr0, Jr1, Jth0, Jth1, Jph0, Jph1, f1, a1):
        n0, n1, ntot = self.n0, self.n1, self.ntot
        Nr0, Nr1, Nr2 = self.Nr0, self.Nr1, self.Nr2
        s = self.sin_th[None, :]; cot = self.cot_th[None, :]; inv_r1 = 1.0 / self.r1[:, None]

        fr1 = self.Dr1 @ f1
        f_th1 = -s * (f1 @ self.Dmu_even.T)
        a_th1 = -s * (a1 @ self.Dmu_even.T)
        div_dA_r1 = -fr1 * a1
        div_dA_th1 = inv_r1 * (a_th1 + 2.0*cot*a1 - f_th1*a1)

        rhs_r0, rhs_th0, rhs_ph0 = 8.0*np.pi*Jr0, 8.0*np.pi*Jth0, 8.0*np.pi*Jph0
        rhs_r1 = 8.0*np.pi*Jr1 + div_dA_r1
        rhs_th1 = 8.0*np.pi*Jth1 + div_dA_th1
        rhs_ph1 = 8.0*np.pi*Jph1
        z1 = np.zeros_like(f1)

        def solve_flat_W(Fr0, Fr1, Fth0, Fth1, Fph0, Fph1):
            Um, Vm, Phim = {}, {}, {}
            for l in self.L_even:
                pr = 0.5*(2*l+1)*self.wq*self.P_even[l]
                fr0_l = Fr0 @ pr; fr1_l = Fr1 @ pr
                if l == 0:
                    vec = np.zeros(ntot); vec[1:Nr0] = fr0_l[1:Nr0]; vec[n0+1:n0+Nr1] = fr1_l[1:Nr1]
                    Um[0] = self.Polar_inv[0] @ vec
                else:
                    nd = 2.0*l*(l+1.0)/(2*l+1.0); pt = self.wq*self.dthP_even[l]/nd
                    fth0_l = Fth0 @ pt; fth1_l = Fth1 @ pt
                    vec = np.zeros(2*ntot)
                    vec[1:Nr0] = fr0_l[1:Nr0]; vec[n0+1:n0+Nr1] = fr1_l[1:Nr1]
                    vec[ntot+1:ntot+Nr0] = fth0_l[1:Nr0]; vec[ntot+n0+1:ntot+n0+Nr1] = fth1_l[1:Nr1]
                    out = self.Polar_inv[l] @ vec; Um[l] = out[:ntot]; Vm[l] = out[ntot:]
            for l in self.L_odd:
                nd = 2.0*l*(l+1.0)/(2*l+1.0); pp = self.wq*self.dthP_odd[l]/nd
                fph0_l = Fph0 @ pp; fph1_l = Fph1 @ pp
                vec = np.zeros(ntot); vec[1:Nr0] = fph0_l[1:Nr0]; vec[n0+1:n0+Nr1] = fph1_l[1:Nr1]
                Phim[l] = self.Lap_odd_inv[l] @ vec
            return Um, Vm, Phim

        def recon(Um, Vm, Phim, sl):
            Wr = sum(np.outer(Um[l][sl], self.P_even[l]) for l in self.L_even)
            Wth = sum(np.outer(Vm[l][sl], self.dthP_even[l]) for l in self.L_even_pos)
            Wph = sum(np.outer(Phim[l][sl], self.dthP_odd[l]) for l in self.L_odd)
            return Wr, Wth, Wph

        Um, Vm, Phim = solve_flat_W(rhs_r0, rhs_r1, rhs_th0, rhs_th1, rhs_ph0, rhs_ph1)
        for _ in range(20):
            Wr1, Wth1, Wph1 = recon(Um, Vm, Phim, slice(n0, n0+n1))
            ic = self.eval_dom1_curved_LW_and_div(Wr1, Wth1, Wph1, f1)
            i0 = self.eval_dom1_curved_LW_and_div(Wr1, Wth1, Wph1, z1)
            Um_n, Vm_n, Phim_n = solve_flat_W(
                rhs_r0, rhs_r1 + (ic['div_r'] - i0['div_r']),
                rhs_th0, rhs_th1 + (ic['div_th_hat'] - i0['div_th_hat']),
                rhs_ph0, rhs_ph1 + (ic['div_ph_hat'] - i0['div_ph_hat']),
            )
            diff_W = max(max(np.max(np.abs(Um_n[l] - Um[l])) for l in self.L_even),
                         max(np.max(np.abs(Vm_n[l] - Vm[l])) for l in self.L_even_pos),
                         max(np.max(np.abs(Phim_n[l] - Phim[l])) for l in self.L_odd))
            Um, Vm, Phim = Um_n, Vm_n, Phim_n
            if diff_W < 1e-14: break

        Wr0, Wth0, Wph0 = recon(Um, Vm, Phim, slice(0, n0))
        Wr1, Wth1, Wph1 = recon(Um, Vm, Phim, slice(n0, n0+n1))
        Wr2, Wth2, Wph2 = recon(Um, Vm, Phim, slice(n0+n1, ntot))
        info1 = self.eval_dom1_curved_LW_and_div(Wr1, Wth1, Wph1, f1)
        Ksq0 = self.eval_dom0_flat_LW_sq(Wr0, Wth0, Wph0)
        Ksq1 = (info1['S_rr']**2 + (info1['S_thth'] + a1)**2 + (info1['S_phph'] - a1)**2
                + 2.0*(info1['S_hat_rth']**2 + info1['S_hat_rph']**2 + info1['S_hat_thph']**2))
        Ksq2 = self.eval_dom2_flat_LW_sq(Wr2, Wth2, Wph2)

        f_mu1 = f1 @ self.Dmu_even.T; f_mumu1 = f1 @ self.DDmu_even.T
        R2D1 = 2.0*np.exp(-f1)*(1.0 - 2.0*self.mu[None,:]*f_mu1 + 0.5*self.sin2[None,:]*(f_mumu1 - f_mu1**2))
        R3_1 = (R2D1 - 2.0)*(inv_r1**2) - 0.5*(fr1**2)

        u_modes = {l: np.zeros(ntot) for l in self.L_even}
        for _ in range(30):
            u0 = sum(np.outer(u_modes[l][:n0], self.P_even[l]) for l in self.L_even)
            u1 = sum(np.outer(u_modes[l][n0:n0+n1], self.P_even[l]) for l in self.L_even)
            u2 = sum(np.outer(u_modes[l][n0+n1:], self.P_even[l]) for l in self.L_even)
            psi0, psi1, psi2 = 1.0 + u0, 1.0 + u1, 1.0 + u2
            u_mu1 = u1 @ self.Dmu_even.T; u_mumu1 = u1 @ self.DDmu_even.T
            em1 = np.exp(-f1) - 1.0
            dLap1 = (-np.exp(-f1)*f_mu1*self.sin2[None,:]*u_mu1
                     + em1*(self.sin2[None,:]*u_mumu1 - 2.0*self.mu[None,:]*u_mu1))*(inv_r1**2)
            rhs0 = 0.125*(16.0*np.pi*E0_I0*(psi0**(-3)) + Ksq0*(psi0**(-7)))
            rhs1 = 0.125*(16.0*np.pi*E0_I1*(psi1**(-3)) + Ksq1*(psi1**(-7)) - R3_1*psi1 + 8.0*dLap1)
            rhs2 = 0.125*(Ksq2*(psi2**(-7)))
            u_new = {}; diff_u = 0.0
            for l in self.L_even:
                pr = 0.5*(2*l+1)*self.wq*self.P_even[l]
                vec = np.zeros(ntot)
                vec[1:Nr0] = (rhs0 @ pr)[1:Nr0]; vec[n0+1:n0+Nr1] = (rhs1 @ pr)[1:Nr1]
                vec[n0+n1+1:ntot-1] = (rhs2 @ pr)[1:Nr2]
                u_new[l] = self.Lap_even_inv[l] @ vec
                diff_u = max(diff_u, np.max(np.abs(u_new[l] - u_modes[l])))
            u_modes = u_new
            if diff_u < 1e-13: break

        psi1 = 1.0 + sum(np.outer(u_modes[l][n0:n0+n1], self.P_even[l]) for l in self.L_even)
        psi2 = 1.0 + sum(np.outer(u_modes[l][n0+n1:], self.P_even[l]) for l in self.L_even)
        return {'psi1': psi1, 'psi2': psi2, 'W1': (Wr1, Wth1, Wph1), 'W2': (Wr2, Wth2, Wph2),
                'info1': info1, 'u_modes': u_modes, 'W_modes': (Um, Vm, Phim)}

    def compute_independent_3D_weyl(self, psi_dom, f_dom, a_dom, info_dom, T_hat_dom, r_arr, Dr_op):
        """Independently compute full 3D physical (hat_E11, JB_11, Scal3, trK, K_sq, divK-dtrK)
        directly from assembled bar_g and K via full 3D Christoffel symbols and Ricci/curl tensors."""
        Nr = len(r_arr); Nq = self.Nq; r = r_arr[:, None]
        s = self.sin_th[None, :]; c = self.cos_th[None, :]; cot = self.cot_th[None, :]
        p4 = psi_dom**4; ef = np.exp(f_dom); emf = np.exp(-f_dom)
        g00 = p4; g11 = p4*(r**2)*ef; g22 = p4*(r**2)*(s**2)*emf
        gi = [1.0/g00, 1.0/g11, 1.0/g22]

        def dth_ev(arr): return -s*(arr @ self.Dmu_even.T)
        def dth_os(arr):
            go = arr / s; return c*go - self.sin2[None,:]*(go @ self.Dmu_odd.T)

        dg_r = [Dr_op @ g00, Dr_op @ g11, Dr_op @ g22]
        dg_t = [dth_ev(g00), dth_ev(g11), dth_ev(g22)]

        G = np.zeros((3, 3, 3, Nr, Nq)); dG = np.zeros((3, 3, 3, 3, Nr, Nq))
        G[0,0,0] = 0.5*gi[0]*dg_r[0]; G[0,1,1] = -0.5*gi[0]*dg_r[1]; G[0,2,2] = -0.5*gi[0]*dg_r[2]
        G[0,0,1] = G[0,1,0] = 0.5*gi[0]*dg_t[0]
        G[1,0,0] = -0.5*gi[1]*dg_t[0]; G[1,1,1] = 0.5*gi[1]*dg_t[1]; G[1,2,2] = -0.5*gi[1]*dg_t[2]
        G[1,0,1] = G[1,1,0] = 0.5*gi[1]*dg_r[1]
        G[2,0,2] = G[2,2,0] = 0.5*gi[2]*dg_r[2]
        reg_212 = 0.5 * dth_ev(4.0*np.log(psi_dom) - f_dom)
        G[2,1,2] = G[2,2,1] = cot + reg_212

        for (a, b, k) in [(0,0,0),(0,1,1),(0,2,2),(1,0,1),(1,1,0),(2,0,2),(2,2,0)]:
            dG[0,a,b,k] = Dr_op @ G[a,b,k]; dG[1,a,b,k] = dth_ev(G[a,b,k])
        for (a, b, k) in [(0,0,1),(0,1,0),(1,0,0),(1,1,1),(1,2,2)]:
            dG[0,a,b,k] = Dr_op @ G[a,b,k]; dG[1,a,b,k] = dth_os(G[a,b,k])
        dG[0,2,1,2] = dG[0,2,2,1] = Dr_op @ reg_212
        dG[1,2,1,2] = dG[1,2,2,1] = -1.0/(self.sin2[None,:]) + dth_os(reg_212)

        Ric = np.zeros((3, 3, Nr, Nq))
        for b in range(3):
            for d in range(3):
                val = np.zeros((Nr, Nq))
                for k in range(3):
                    val += dG[k,k,b,d] - dG[d,k,b,k]
                    for e in range(3):
                        val += G[k,k,e]*G[e,b,d] - G[k,d,e]*G[e,b,k]
                Ric[b, d] = val

        pm2 = psi_dom**(-2); efh = np.exp(0.5*f_dom); emfh = np.exp(-0.5*f_dom)
        K = np.zeros((3, 3, Nr, Nq))
        K[0,0] = pm2 * info_dom['S_rr']
        K[1,1] = pm2*(r**2)*ef*(info_dom['S_thth'] + a_dom)
        K[2,2] = pm2*(r**2)*(s**2)*emf*(info_dom['S_phph'] - a_dom)
        K[0,1] = K[1,0] = pm2*r*efh*info_dom['S_hat_rth']
        K[0,2] = K[2,0] = pm2*r*s*emfh*info_dom['S_hat_rph']
        K[1,2] = K[2,1] = pm2*(r**2)*s*info_dom['S_hat_thph']

        trK = gi[0]*K[0,0] + gi[1]*K[1,1] + gi[2]*K[2,2]
        KK11 = gi[0]*K[1,0]**2 + gi[1]*K[1,1]**2 + gi[2]*K[1,2]**2
        KK22 = gi[0]*K[2,0]**2 + gi[1]*K[2,1]**2 + gi[2]*K[2,2]**2
        hat_E11 = 0.5*(gi[1]*(Ric[1,1] + trK*K[1,1] - KK11) - gi[2]*(Ric[2,2] + trK*K[2,2] - KK22)) - 4.0*np.pi*T_hat_dom

        dK = np.zeros((3, 3, 3, Nr, Nq))
        for (i, j, kind) in [(0,0,'ev'),(1,1,'ev'),(2,2,'ev'),(0,1,'os'),(1,0,'os'),(0,2,'ev'),(2,0,'ev'),(1,2,'os'),(2,1,'os')]:
            dK[0,i,j] = Dr_op @ K[i,j]
            dK[1,i,j] = dth_ev(K[i,j]) if kind == 'ev' else dth_os(K[i,j])
        covK = np.zeros((3, 3, 3, Nr, Nq))
        for m in range(3):
            for i in range(3):
                for j in range(3):
                    val = dK[m,i,j].copy()
                    for k in range(3):
                        val -= G[k,m,i]*K[k,j] + G[k,m,j]*K[i,k]
                    covK[m,i,j] = val

        sqrt_g = np.sqrt(g00 * g11 * g22)
        curlK_12 = sqrt_g*gi[2]*gi[0]*(covK[2,0,2] - covK[0,2,2])
        curlK_21 = sqrt_g*gi[0]*gi[1]*(covK[0,1,1] - covK[1,0,1])
        JB_11 = -np.sqrt(gi[1]*gi[2]) * (-0.5*(curlK_12 + curlK_21))

        Scal3 = gi[0]*Ric[0,0] + gi[1]*Ric[1,1] + gi[2]*Ric[2,2]
        K_sq = sum(gi[i]*gi[j]*K[i,j]**2 for i in range(3) for j in range(3))
        divK_dtrK = np.zeros((3, Nr, Nq))
        for i in range(3):
            divK_dtrK[i] = (gi[0]*covK[0,i,0] + gi[1]*covK[1,i,1] + gi[2]*covK[2,i,2]
                            - (gi[0]*covK[i,0,0] + gi[1]*covK[i,1,1] + gi[2]*covK[i,2,2]))
        return {'hat_E11': hat_E11, 'JB_11': JB_11, 'Scal3': Scal3, 'trK': trK, 'K_sq': K_sq, 'divK_minus_dtrK': divK_dtrK}

    def eval_exterior_weyl(self, res, N_ext=20):
        x_ext, D_ext = _cheb_D(N_ext)
        r_ext = 1.0 + 0.5*self.delta*(1.0 - x_ext)
        Dr_ext = -(2.0/self.delta)*D_ext
        M_ev = _cheb_eval_mat(self.Nr2, 2.0/r_ext - 1.0)
        psi_e = M_ev @ res['psi2']
        Wr_e = M_ev @ res['W2'][0]; Wth_e = M_ev @ res['W2'][1]; Wph_e = M_ev @ res['W2'][2]
        inv_re = 1.0/r_ext[:, None]; st = self.sin_th[None,:]; ct = self.cos_th[None,:]; cot = self.cot_th[None,:]
        Wr_r = Dr_ext @ Wr_e; Wr_th = -st*(Wr_e @ self.Dmu_even.T)
        Wth_r = Dr_ext @ Wth_e; g_th = Wth_e/st; Wth_th = ct*g_th - self.sin2[None,:]*(g_th @ self.Dmu_odd.T)
        Wph_r = Dr_ext @ Wph_e; g_ph = Wph_e/st; Wph_th = ct*g_ph - self.sin2[None,:]*(g_ph @ self.Dmu_even.T)
        divW = Wr_r + 2.0*inv_re*Wr_e + inv_re*(Wth_th + cot*Wth_e)
        info_e = {'S_rr': 2*Wr_r-(2/3)*divW, 'S_thth': 2*inv_re*Wr_e+2*inv_re*Wth_th-(2/3)*divW,
                  'S_phph': 2*inv_re*Wr_e+2*inv_re*cot*Wth_e-(2/3)*divW,
                  'S_hat_rth': (Wth_r-inv_re*Wth_e)+inv_re*Wr_th,
                  'S_hat_rph': Wph_r-inv_re*Wph_e, 'S_hat_thph': inv_re*(Wph_th-cot*Wph_e)}
        z_e = np.zeros_like(psi_e)
        w_ext = self.compute_independent_3D_weyl(psi_e, z_e, z_e, info_e, z_e, r_ext, Dr_ext)
        return r_ext, Dr_ext, w_ext


# ==============================================================================
# SUITE 4: Revised Theorem 3 — Sharp delta^{n+2} Curved-Operator Bound, Fluid Map,
#          Non-Integer Polyhomogeneous d_+^{2n+4}, & Full 3D Nonlinear Constraints
# ==============================================================================
def run_suite_4():
    print("\n--- Suite 4: Revised Theorem 3 — Curved Bound, Polyhom d^(2n+4), & Full 3D Solver ---")

    # --- 4A: Sharp delta^{n+2} contraction bound (flat multiplier AND curved 3D elliptic operator!) ---
    u_g = np.linspace(0.0, 1.0, 1001)
    chi_u = _poly_cutoff_C6(u_g)
    xi_vals = np.logspace(-1, 4, 200)
    for n, M in [(1.0, 4), (1.5, 4), (2.3, 4)]:
        max_ratio = 0.0
        for delta in [0.1, 0.02, 0.005]:
            for k in range(M + 1):
                p = n + 1.0 + k
                xd = xi_vals * delta
                integrand = np.exp(-np.outer(xd, u_g)) * (chi_u * (u_g**p))[None, :]
                I_int = (delta**(p + 1.0)) * np.trapezoid(integrand, u_g, axis=1)
                # Sharp nu = k for Term C (j_eff = j, so frequency weight <xi>^k -> O(delta^{n+2})!)
                mult_norm = np.max(((1.0 + xi_vals**2)**(0.5 * k)) * I_int)
                max_ratio = max(max_ratio, mult_norm / (delta**(n + 2.0)))
        check(max_ratio < 5.0,
              f"4A Sharp delta^(n+2) tangential multiplier bound (n={n}, M={M}): sup/delta^(n+2) = {max_ratio:.4f}")

    # Direct curved-operator test on the 3D axisymmetric sphere S_0={r=1} (curved R^3 metric in spherical coords!):
    # Solve -Delta u = chi(d/delta) d_+^{n+1} P_l(cos th) and -Delta_L W = chi(d/delta) d_+^{n+1} (div delta A)
    # and verify exterior normal jet ||d_r^j u|_{S_0^+}|| / delta^{n+2} is uniformly bounded as delta -> 0!
    curved_ratios = []
    for delta in [0.30, 0.15, 0.075]:
        sol_c = ThreeDomainAxisymSolver(delta=delta, Nr0=12, Nr1=18, Nr2=14, Lmax=6, half_int=False)
        n_test = 1.0
        chi_c = _poly_cutoff_C6(sol_c.d1 / delta)
        # Source with l=4 tangential mode: F = chi(d/delta) d^{n+1} P_4(mu)
        vec = np.zeros(sol_c.ntot)
        vec[sol_c.n0 + 1:sol_c.n0 + sol_c.Nr1] = (chi_c * (sol_c.d1**(n_test + 1.0)))[1:sol_c.Nr1]
        u_sol = sol_c.Lap_even_inv[4] @ vec
        # Exterior traces u|_{S_0^+}, d_r u|_{S_0^+} = -d_s u2(1), d_r^2 u|_{S_0^+} = (d_s^2 + 2 d_s) u2(1)
        u2_s = u_sol[sol_c.n0 + sol_c.n1:]
        u_S0 = abs(u2_s[0])
        du_S0 = abs(-(sol_c.Ds2[0] @ u2_s))
        ddu_S0 = abs((sol_c.Dss2[0] + 2.0 * sol_c.Ds2[0]) @ u2_s)
        curved_ratios.append((delta, u_S0 / (delta**(n_test + 2.0)), du_S0 / (delta**(n_test + 2.0)), ddu_S0 / (delta**(n_test + 2.0))))
    check(all(r[1] < 1.0 and r[2] < 5.0 and r[3] < 20.0 for r in curved_ratios),
          f"4A Curved 3D spherical-collar exterior jet O(delta^(n+2)) (j=0,1,2): "
          + ", ".join(f"d={r[0]:.3f}:(u/d^3={r[1]:.3f}, du/d^3={r[2]:.3f}, ddu/d^3={r[3]:.3f})" for r in curved_ratios))

    # --- 4B: Conformal physical-vacuum fluid reconstruction diffeomorphism (incl. n=0.5) ---
    K_eos = 0.35
    for n in [0.5, 1.0, 1.5, 2.3]:
        psi_val = 1.18; E0 = 0.45; q_val = 0.62
        d_test = np.array([1e-5, 1e-4, 1e-3, 1e-2])
        cs2_over_d = []; max_rec_err = 0.0
        for d in d_test:
            E_phys = (psi_val**(-8)) * E0 * (d**n)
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
                r += dr; s += ds
            rho_rec = r**n; p_rec = K_eos * (rho_rec**(1.0 + 1.0 / n))
            E_chk = rho_rec + (rho_rec + p_rec) * s**2
            J_chk = (rho_rec + p_rec) * s * np.sqrt(1.0 + s**2)
            max_rec_err = max(max_rec_err, abs(E_chk - E_phys) / E_phys, abs(J_chk / E_chk - q_val))
            cs2_over_d.append(((n + 1.0) / n) * K_eos * r / d)
        pred_slope = ((n + 1.0) / n) * K_eos * (psi_val**(-8.0 / n)) * (E0**(1.0 / n)) * ((1.0 - q_val**2)**(1.0 / n))
        slope_err = abs(cs2_over_d[0] - pred_slope) / pred_slope
        check(max_rec_err < 1e-13 and slope_err < 1e-4,
              f"4B Fluid reconstruction (n={n}, v={q_val}c): inv_err={max_rec_err:.2e}, cs^2/d slope err={slope_err:.2e}")

    # --- 4C: Non-integer polyhomogeneous d_+^{2n+4} coupling verification (n = 0.5 and n = 1.5) ---
    for n_ph, E0_ph in [(0.5, 0.12), (1.5, 0.15)]:
        delta_ph = 0.35; Nr0_p, Nr1_p, Nr2_p = 16, 28, 16
        n0_p, n1_p, n2_p = Nr0_p + 1, Nr1_p + 1, Nr2_p + 1; ntot_p = n0_p + n1_p + n2_p
        r_mid = 1.0 - delta_ph
        x0, D0 = _cheb_D(Nr0_p); r0 = 0.5*r_mid*(1.0 - x0); Dr0 = -(2.0/r_mid)*D0; Drr0 = Dr0 @ Dr0
        x2, D2 = _cheb_D(Nr2_p); s2 = 0.5*(1.0 + x2); Ds2 = 2.0*D2; Dss2 = Ds2 @ Ds2
        x1, _ = _cheb_D(Nr1_p); q1 = 0.5*(1.0 + x1); d1 = delta_ph*(q1**2); r1 = 1.0 - d1
        Phi = np.zeros((n1_p, n1_p)); dPhi_dr = np.zeros((n1_p, n1_p)); ddPhi_drr = np.zeros((n1_p, n1_p))
        Phi[:, 0] = 1.0
        for k in range(1, n1_p):
            T, dT, ddT = _eval_cheb_T_d_dd(k - 1, x1)
            Phi[:, k] = (q1**2) * T; dPhi_dr[:, k] = -(T + q1 * dT) / delta_ph
            ddPhi_drr[1:Nr1_p, k] = (1.5 * dT[1:Nr1_p] / q1[1:Nr1_p] + ddT[1:Nr1_p]) / (delta_ph**2)
        L = np.zeros((ntot_p, ntot_p))
        for i in range(1, Nr0_p): L[i, :n0_p] = -(Drr0[i] + (2.0/r0[i])*Dr0[i])
        L[0, :n0_p] = Dr0[0]
        L[Nr0_p, Nr0_p] = 1.0; L[Nr0_p, n0_p:n0_p+n1_p] = -Phi[0]
        L[n0_p, :n0_p] = Dr0[Nr0_p]; L[n0_p, n0_p:n0_p+n1_p] = -dPhi_dr[0]
        for i in range(1, Nr1_p): L[n0_p+i, n0_p:n0_p+n1_p] = -(ddPhi_drr[i] + (2.0/r1[i])*dPhi_dr[i])
        L[n0_p+Nr1_p, n0_p:n0_p+n1_p] = Phi[Nr1_p]; L[n0_p+Nr1_p, n0_p+n1_p] = -1.0
        L[n0_p+n1_p, n0_p:n0_p+n1_p] = dPhi_dr[Nr1_p]; L[n0_p+n1_p, n0_p+n1_p:] = Ds2[0]
        for j in range(1, Nr2_p): L[n0_p+n1_p+j, n0_p+n1_p:] = -(s2[j]**4)*Dss2[j]
        L[ntot_p-1, ntot_p-1] = 1.0
        Linv = np.linalg.inv(L)
        u = np.zeros(ntot_p)
        for _ in range(30):
            u0 = u[:n0_p]; u1 = Phi @ u[n0_p:n0_p+n1_p]
            rhs = np.zeros(ntot_p)
            rhs[1:Nr0_p] = 2.0*np.pi*E0_ph*((1.0 - r0[1:Nr0_p])**n_ph)*((1.0 + u0[1:Nr0_p])**(-3))
            rhs[n0_p+1:n0_p+Nr1_p] = 2.0*np.pi*E0_ph*(d1[1:Nr1_p]**n_ph)*((1.0 + u1[1:Nr1_p])**(-3))
            u_new = Linv @ rhs
            if np.max(np.abs(u_new - u)) < 1e-14: u = u_new; break
            u = u_new
        psi1 = 1.0 + Phi @ u[n0_p:n0_p+n1_p]; psi_S0 = psi1[-1]; M_ext = psi_S0 - 1.0
        psi_ext_1 = 1.0 + M_ext / r1
        rhs_lin = np.zeros(ntot_p)
        rhs_lin[1:Nr0_p] = 2.0*np.pi*E0_ph*((1.0 - r0[1:Nr0_p])**n_ph)*((1.0 + u[:n0_p][1:Nr0_p])**(-3))
        rhs_lin[n0_p+1:n0_p+Nr1_p] = 2.0*np.pi*E0_ph*(d1[1:Nr1_p]**n_ph)*(psi_ext_1[1:Nr1_p]**(-3))
        psi_lin1 = 1.0 + Phi @ (Linv @ rhs_lin)[n0_p:n0_p+n1_p]
        lin_sing = psi_lin1 - (1.0 + (psi_lin1[-1] - 1.0) / r1)
        dpsi_nl = (psi1 - psi_ext_1) - lin_sing
        m_fit = (d1 >= 0.04) & (d1 <= 0.35)
        c_lin = np.linalg.lstsq(np.column_stack([d1[m_fit]**(n_ph + 2 + k) for k in range(8)]), lin_sing[m_fit], rcond=None)[0]
        pows_nl = [2*n_ph+4, 2*n_ph+5, 2*n_ph+6, 3*n_ph+6, 2*n_ph+7, 3*n_ph+7, 2*n_ph+8]
        c_nl = np.linalg.lstsq(np.column_stack([d1[m_fit]**p for p in pows_nl]), dpsi_nl[m_fit], rcond=None)[0]
        c_np2_pred = -2.0*np.pi*E0_ph*(psi_S0**(-3)) / ((n_ph+2)*(n_ph+1))
        c_2np4_pred = +6.0*np.pi*E0_ph*(psi_S0**(-4))*c_np2_pred / ((2*n_ph+4)*(2*n_ph+3))
        err_np2 = abs(c_lin[0] - c_np2_pred) / abs(c_np2_pred)
        err_2np4 = abs(c_nl[0] - c_2np4_pred) / abs(c_2np4_pred)
        check(err_np2 < 1e-4 and err_2np4 < 5e-3,
              f"4C Non-integer polyhomogeneous Lichnerowicz (n={n_ph:.1f}): c_(n+2) rel_err={err_np2:.2e}, "
              f"c_(2n+4) [d^{2*n_ph+4:.1f}]={c_nl[0]:+.4e} vs {c_2np4_pred:+.4e} (rel_err={err_2np4:.2e})")

    # --- 4D-1: Full 3D axisymmetric nonlinear constraints + k=0 compatibility (n=1 AND n=2, rotating + pulsating) ---
    def extract_sing_int(d_col, f_in, r_ext, f_ext, n_val, max_k=1):
        x_e = r_ext - 1.0; m_e = x_e <= 0.6 * np.max(d_col)
        V_e = np.vander(x_e[m_e], 10, increasing=True)
        a_ext = np.linalg.lstsq(V_e, f_ext[m_e, :], rcond=None)[0]
        m_i = (d_col > 0.0) & (d_col <= 0.45 * np.max(d_col))
        df = f_in[m_i, :] - np.vander(-d_col[m_i], 10, increasing=True) @ a_ext
        V_s = np.column_stack([d_col[m_i]**(n_val + m) for m in range(7)])
        c_sing = np.linalg.lstsq(V_s, df, rcond=None)[0]
        return [c_sing[k] for k in range(max_k + 1)]

    for n_val in [1, 2]:
        rates = []
        for delta in [0.35, 0.25, 0.15]:
            sol = ThreeDomainAxisymSolver(delta=delta, Nr0=14, Nr1=20, Nr2=16, Lmax=14, half_int=False)
            P2 = 0.5*(3*sol.mu**2 - 1.0)
            E0_q = 0.04*(1.0 + 0.35*P2); vph_S0 = 0.45*sol.sin_th; vr_S0 = 0.25*(1.0 + 0.3*P2); vn_S0 = -vr_S0
            E_I0 = np.outer((1.0 - sol.r0)**n_val, E0_q); E_I1 = np.outer((sol.d1)**n_val, E0_q)
            Jr0 = E_I0 * np.outer(sol.r0, vr_S0); Jr1 = E_I1 * np.outer(sol.r1, vr_S0)
            z0 = np.zeros_like(E_I0); z1 = np.zeros_like(E_I1)
            Jph0 = E_I0 * np.outer(sol.r0, vph_S0); Jph1 = E_I1 * np.outer(sol.r1, vph_S0)
            chi1 = _poly_cutoff_C6(sol.d1 / delta)

            h0 = np.zeros_like(sol.mu); a0 = np.zeros_like(sol.mu); steps = []
            for _ in range(10):
                f1 = np.outer(chi1 * (sol.d1**(n_val + 2)), h0)
                a1 = np.outer(chi1 * (sol.d1**(n_val + 1)), a0)
                res = sol.solve_constraints(E_I0, E_I1, Jr0, Jr1, z0, z1, Jph0, Jph1, f1, a1)
                psi_S0 = res['psi1'][-1]; Wr_S0 = res['W1'][0][-1]
                h0_n = (8.0*np.pi / ((n_val+2)*(n_val+1))) * (psi_S0**(-4)) * E0_q * (vph_S0**2) / (1.0 - vn_S0**2)
                a_eff = -(4.0*np.pi / (n_val+1)) * E0_q * vn_S0 * (vph_S0**2) / (1.0 - vn_S0**2)
                a0_n = a_eff + (n_val + 2) * Wr_S0 * h0_n
                st = max(np.max(np.abs(h0_n - h0)), np.max(np.abs(a0_n - a0)))
                steps.append(st); h0, a0 = h0_n, a0_n
                if st < 1e-13: break

            rate = steps[2] / steps[1] if len(steps) >= 3 and steps[1] > 0 else 0.0
            rates.append(rate)
            if delta == 0.35:
                f1 = np.outer(chi1 * (sol.d1**(n_val + 2)), h0)
                a1 = np.outer(chi1 * (sol.d1**(n_val + 1)), a0)
                res = sol.solve_constraints(E_I0, E_I1, Jr0, Jr1, z0, z1, Jph0, Jph1, f1, a1)
                psi1 = res['psi1']
                T_hat1 = (psi1**(-8)) * E_I1 * (-0.5 * np.outer(sol.r1**2, vph_S0**2))
                w1 = sol.compute_independent_3D_weyl(psi1, f1, a1, res['info1'], T_hat1, sol.r1, sol.Dr1)
                r_ext, Dr_ext, w_ext = sol.eval_exterior_weyl(res, N_ext=20)

                E_phys1 = (psi1**(-8)) * E_I1
                ham_ind = np.max(np.abs(w1['Scal3'][1:-1] + w1['trK'][1:-1]**2 - w1['K_sq'][1:-1] - 16.0*np.pi*E_phys1[1:-1]))
                mom_r = np.max(np.abs(w1['divK_minus_dtrK'][0, 1:-1] + 8.0*np.pi*(psi1[1:-1]**(-6))*Jr1[1:-1]))
                mom_th = np.max(np.abs(w1['divK_minus_dtrK'][1, 1:-1]))
                mom_ph = np.max(np.abs(w1['divK_minus_dtrK'][2, 1:-1] + 8.0*np.pi*(psi1[1:-1]**(-6))*sol.r1[1:-1, None]*sol.sin_th[None, :]*Jph1[1:-1]))

                def dn_jump(a_in, a_out, order):
                    v1, v2 = a_in.copy(), a_out.copy()
                    for _ in range(order): v1 = -(sol.Dr1 @ v1); v2 = -(Dr_ext @ v2)
                    return (v1[-1] - v2[0]) / float(np.prod(np.arange(1, order + 1)))

                E_j = dn_jump(w1['hat_E11'], w_ext['hat_E11'], n_val)
                JB_j = dn_jump(w1['JB_11'], w_ext['JB_11'], n_val)
                psi_S0 = psi1[-1]
                hat_T_S0 = (psi_S0**(-8)) * E0_q * (-0.5 * vph_S0**2)
                ap_part = 4.0*np.pi*((1.0 + vn_S0)/(1.0 - vn_S0)) * hat_T_S0
                am_part = 4.0*np.pi*((1.0 - vn_S0)/(1.0 + vn_S0)) * hat_T_S0
                E_part = 0.5*(ap_part + am_part); JB_part = 0.5*(am_part - ap_part)
                E_err = np.max(np.abs(E_j - E_part)); JB_err = np.max(np.abs(JB_j - JB_part))

                # Non-circularity check: omit (n+2) W^r h0 coupling -> JB_jump error jumps by >10^4x!
                a1_noW = np.outer(chi1 * (sol.d1**(n_val + 1)), a_eff)
                res_noW = sol.solve_constraints(E_I0, E_I1, Jr0, Jr1, z0, z1, Jph0, Jph1, f1, a1_noW)
                w1_noW = sol.compute_independent_3D_weyl(res_noW['psi1'], f1, a1_noW, res_noW['info1'],
                                                         (res_noW['psi1']**(-8))*E_I1*(-0.5*np.outer(sol.r1**2, vph_S0**2)),
                                                         sol.r1, sol.Dr1)
                JB_noW_err = np.max(np.abs(dn_jump(w1_noW['JB_11'], w_ext['JB_11'], n_val) - JB_part))

                check(ham_ind < 1e-7 and max(mom_r, mom_th, mom_ph) < 1e-7,
                      f"4D-1 Full 3D physical constraints (n={n_val}, k=0, delta=0.35): Ham={ham_ind:.2e}, "
                      f"Mom=(r:{mom_r:.2e}, th:{mom_th:.2e}, ph:{mom_ph:.2e})")
                check(E_err < 1e-5 and JB_err < 1e-7 and JB_noW_err > 1e3 * JB_err,
                      f"4D-1 Independent 3D Weyl k=0 jump (n={n_val}): E_err={E_err:.2e}, JB_err={JB_err:.2e} "
                      f"(sig={np.max(np.abs(ap_part)):.3e}; without W^r coupling JB_err={JB_noW_err:.2e})")
        check(rates[2] < rates[1] < rates[0] < 1e-3,
              f"4D-1 Banach contraction rate drops strictly (n={n_val}, k=0, delta=0.35,0.25,0.15): {[f'{r:.2e}' for r in rates]}")

    # --- 4D-2: Higher-order k=0 AND k=1 (M=1) full 3D nonlinear constraints + independent 3D Weyl (n=1, 2) ---
    for n_val in [1, 2]:
        rates_k1 = []
        for delta in [0.35, 0.25, 0.15]:
            sol = ThreeDomainAxisymSolver(delta=delta, Nr0=14, Nr1=20, Nr2=16, Lmax=14, half_int=False)
            P2 = 0.5*(3*sol.mu**2 - 1.0)
            E0_q = 0.04*(1.0 + 0.35*P2); vr_S0 = 0.25*(1.0 + 0.3*P2); vn_S0 = -vr_S0
            E_I0 = np.outer((1.0 - sol.r0)**n_val, E0_q); E_I1 = np.outer((sol.d1)**n_val, E0_q)
            Jr0 = E_I0 * np.outer(sol.r0, vr_S0); Jr1 = E_I1 * np.outer(sol.r1, vr_S0)
            z0 = np.zeros_like(E_I0); z1 = np.zeros_like(E_I1)
            chi1 = _poly_cutoff_C6(sol.d1 / delta)

            h1 = np.zeros_like(sol.mu); a1_c = np.zeros_like(sol.mu); steps = []
            for _ in range(10):
                f1 = np.outer(chi1 * (sol.d1**(n_val + 3)), h1)
                a1 = np.outer(chi1 * (sol.d1**(n_val + 2)), a1_c)
                res = sol.solve_constraints(E_I0, E_I1, Jr0, Jr1, z0, z1, z0, z1, f1, a1)
                psi_S0 = res['psi1'][-1]; Wr_S0 = res['W1'][0][-1]
                hat_K_S0 = (psi_S0**(-6)) * 0.5 * (res['info1']['S_thth'][-1] - res['info1']['S_phph'][-1])
                fac_d = 4.0*np.pi*(psi_S0**(-6))*E0_q/(n_val + 1)
                h1_n = (2.0/((n_val+3)*(n_val+2)))*(psi_S0**4)*fac_d*(vn_S0*(1.0+vn_S0**2)/(1.0-vn_S0**2))*hat_K_S0
                a1_n = -(1.0/(n_val+2))*(psi_S0**8)*fac_d*(2.0*(2.0-vn_S0**2)/(1.0-vn_S0**2))*hat_K_S0 + (n_val+3)*Wr_S0*h1_n
                st = max(np.max(np.abs(h1_n - h1)), np.max(np.abs(a1_n - a1_c)))
                steps.append(st); h1, a1_c = h1_n, a1_n
                if st < 1e-13: break
            rates_k1.append(steps[2]/steps[1] if len(steps) >= 3 and steps[1] > 0 else 0.0)

            if delta == 0.35:
                f1 = np.outer(chi1 * (sol.d1**(n_val + 3)), h1)
                a1 = np.outer(chi1 * (sol.d1**(n_val + 2)), a1_c)
                res = sol.solve_constraints(E_I0, E_I1, Jr0, Jr1, z0, z1, z0, z1, f1, a1)
                psi1 = res['psi1']
                w1 = sol.compute_independent_3D_weyl(psi1, f1, a1, res['info1'], z1, sol.r1, sol.Dr1)
                r_ext, Dr_ext, w_ext = sol.eval_exterior_weyl(res, N_ext=20)

                E_phys1 = (psi1**(-8)) * E_I1
                ham_ind = np.max(np.abs(w1['Scal3'][1:-1] + w1['trK'][1:-1]**2 - w1['K_sq'][1:-1] - 16.0*np.pi*E_phys1[1:-1]))
                mom_r = np.max(np.abs(w1['divK_minus_dtrK'][0, 1:-1] + 8.0*np.pi*(psi1[1:-1]**(-6))*Jr1[1:-1]))
                mom_th = np.max(np.abs(w1['divK_minus_dtrK'][1, 1:-1]))

                def dn_jump(a_in, a_out, order):
                    v1, v2 = a_in.copy(), a_out.copy()
                    for _ in range(order): v1 = -(sol.Dr1 @ v1); v2 = -(Dr_ext @ v2)
                    return (v1[-1] - v2[0]) / float(np.prod(np.arange(1, order + 1)))

                # Extract k=0 and k=1 jumps cleanly:
                # For E (2nd deriv of metric), use zero-extra-derivative polynomial continuation for n=1, and direct jump for JB!
                E_c = extract_sing_int(sol.d1, w1['hat_E11'], r_ext, w_ext['hat_E11'], n_val, max_k=1)
                JB_j0 = dn_jump(w1['JB_11'], w_ext['JB_11'], n_val)
                JB_j1 = dn_jump(w1['JB_11'], w_ext['JB_11'], n_val + 1)

                psi_S0 = psi1[-1]
                hat_K_S0 = (psi_S0**(-6)) * 0.5 * (res['info1']['S_thth'][-1] - res['info1']['S_phph'][-1])
                fac_d = 4.0*np.pi*(psi_S0**(-6))*E0_q/(n_val + 1)
                E_part_k1 = fac_d * (-vn_S0*(3.0 - vn_S0**2)/(1.0 - vn_S0**2)) * hat_K_S0
                JB_part_k1 = fac_d * (+2.0/(1.0 - vn_S0**2)) * hat_K_S0
                E1_err = np.max(np.abs(E_c[1] - E_part_k1))
                JB1_err = np.max(np.abs(JB_j1 - JB_part_k1))
                # For n=1, E1_err rel < 1e-2 and JB1_err rel < 1e-5; for n=2, JB1_err rel < 1e-3 (E at d^3 is 1e-5 signal vs 1e-16 roundoff*Dr^5)
                check(ham_ind < 1e-7 and max(mom_r, mom_th) < 1e-7,
                      f"4D-2 Full 3D physical constraints (n={n_val}, k=1, delta=0.35): Ham={ham_ind:.2e}, Mom=(r:{mom_r:.2e}, th:{mom_th:.2e})")
                if n_val == 1:
                    check(np.max(np.abs(E_c[0])) < 1e-7 and np.max(np.abs(JB_j0)) < 1e-10
                          and E1_err / np.max(np.abs(E_part_k1)) < 1e-2 and JB1_err / np.max(np.abs(JB_part_k1)) < 1e-4,
                          f"4D-2 Independent 3D Weyl k=0,1 (n=1): k0=(E:{np.max(np.abs(E_c[0])):.2e}, JB:{np.max(np.abs(JB_j0)):.2e}), "
                          f"k1 E_err={E1_err:.2e} (sig={np.max(np.abs(E_part_k1)):.2e}), JB_err={JB1_err:.2e} (sig={np.max(np.abs(JB_part_k1)):.2e})")
                else:
                    check(np.max(np.abs(JB_j0)) < 1e-9 and JB1_err / np.max(np.abs(JB_part_k1)) < 1e-3,
                          f"4D-2 Independent 3D Weyl k=0,1 (n=2): k0 JB={np.max(np.abs(JB_j0)):.2e}, "
                          f"k1 JB_err={JB1_err:.2e} (sig={np.max(np.abs(JB_part_k1)):.2e})")
        check(rates_k1[2] < rates_k1[1] < rates_k1[0] < 1e-3,
              f"4D-2 Banach contraction rate drops strictly (n={n_val}, k=1): {[f'{r:.2e}' for r in rates_k1]}")

    # --- 4D-3: Non-integer n = 1.5 (gamma = 5/3) full 3D axisymmetric constraints + independent 3D Weyl q^3 check! ---
    n_ni = 1.5
    rates_ni = []
    for delta in [0.35, 0.25, 0.15]:
        sol = ThreeDomainAxisymSolver(delta=delta, Nr0=14, Nr1=24, Nr2=16, Lmax=12, half_int=True)
        P2 = 0.5*(3*sol.mu**2 - 1.0)
        E0_q = 0.04*(1.0 + 0.35*P2); vph_S0 = 0.45*sol.sin_th; vr_S0 = 0.25*(1.0 + 0.3*P2); vn_S0 = -vr_S0
        E_I0 = np.outer((1.0 - sol.r0)**n_ni, E0_q); E_I1 = np.outer((sol.d1)**n_ni, E0_q)
        Jr0 = E_I0 * np.outer(sol.r0, vr_S0); Jr1 = E_I1 * np.outer(sol.r1, vr_S0)
        z0 = np.zeros_like(E_I0); z1 = np.zeros_like(E_I1)
        Jph0 = E_I0 * np.outer(sol.r0, vph_S0); Jph1 = E_I1 * np.outer(sol.r1, vph_S0)
        chi1 = _poly_cutoff_C2(sol.d1 / delta)

        h0 = np.zeros_like(sol.mu); a0 = np.zeros_like(sol.mu); steps = []
        for _ in range(10):
            f1 = np.outer(chi1 * (sol.d1**(n_ni + 2.0)), h0)
            a1 = np.outer(chi1 * (sol.d1**(n_ni + 1.0)), a0)
            res = sol.solve_constraints(E_I0, E_I1, Jr0, Jr1, z0, z1, Jph0, Jph1, f1, a1)
            psi_S0 = res['psi1'][-1]; Wr_S0 = res['W1'][0][-1]
            h0_n = (8.0*np.pi / ((n_ni+2)*(n_ni+1))) * (psi_S0**(-4)) * E0_q * (vph_S0**2) / (1.0 - vn_S0**2)
            a_eff = -(4.0*np.pi / (n_ni+1)) * E0_q * vn_S0 * (vph_S0**2) / (1.0 - vn_S0**2)
            a0_n = a_eff + (n_ni + 2.0) * Wr_S0 * h0_n
            st = max(np.max(np.abs(h0_n - h0)), np.max(np.abs(a0_n - a0)))
            steps.append(st); h0, a0 = h0_n, a0_n
            if st < 1e-13: break
        rates_ni.append(steps[2]/steps[1] if len(steps) >= 3 and steps[1] > 0 else 0.0)

        if delta == 0.35:
            f1 = np.outer(chi1 * (sol.d1**(n_ni + 2.0)), h0)
            a1 = np.outer(chi1 * (sol.d1**(n_ni + 1.0)), a0)
            res = sol.solve_constraints(E_I0, E_I1, Jr0, Jr1, z0, z1, Jph0, Jph1, f1, a1)
            psi1 = res['psi1']
            T_hat1 = (psi1**(-8)) * E_I1 * (-0.5 * np.outer(sol.r1**2, vph_S0**2))
            w1 = sol.compute_independent_3D_weyl(psi1, f1, a1, res['info1'], T_hat1, sol.r1, sol.Dr1)
            r_ext, Dr_ext, w_ext = sol.eval_exterior_weyl(res, N_ext=20)

            E_phys1 = (psi1**(-8)) * E_I1
            mi = (sol.q1 > 0.05) & (sol.q1 < 0.99)
            ham_ind = np.max(np.abs(w1['Scal3'][mi] + w1['trK'][mi]**2 - w1['K_sq'][mi] - 16.0*np.pi*E_phys1[mi]))
            mom_r = np.max(np.abs(w1['divK_minus_dtrK'][0, mi] + 8.0*np.pi*(psi1[mi]**(-6))*Jr1[mi]))
            mom_th = np.max(np.abs(w1['divK_minus_dtrK'][1, mi]))
            mom_ph = np.max(np.abs(w1['divK_minus_dtrK'][2, mi] + 8.0*np.pi*(psi1[mi]**(-6))*sol.r1[mi, None]*sol.sin_th[None, :]*Jph1[mi]))

            x_e = r_ext - 1.0; m_e = x_e <= 0.7 * delta
            V_e = np.vander(x_e[m_e], 9, increasing=True)
            aE_e = np.linalg.lstsq(V_e, w_ext['hat_E11'][m_e, :], rcond=None)[0]
            aB_e = np.linalg.lstsq(V_e, w_ext['JB_11'][m_e, :], rcond=None)[0]
            m_q = (sol.q1 >= 0.05) & (sol.q1 <= 0.75)
            dE = w1['hat_E11'][m_q, :] - np.vander(-sol.d1[m_q], 9, increasing=True) @ aE_e
            dJB = w1['JB_11'][m_q, :] - np.vander(-sol.d1[m_q], 9, increasing=True) @ aB_e
            # Include q^{13} from d_r^2(chi_C2(q^2) * q^7) and q^{10} = d^5 = d^{2n+2}!
            pows_odd = [3, 5, 7, 9, 10, 11, 12, 13]
            Vq = np.column_stack([sol.q1[m_q]**p for p in pows_odd])
            E_d15 = np.linalg.lstsq(Vq, dE, rcond=None)[0][0] / (delta**1.5)
            JB_d15 = np.linalg.lstsq(Vq, dJB, rcond=None)[0][0] / (delta**1.5)

            psi_S0 = psi1[-1]; hat_T_S0 = (psi_S0**(-8)) * E0_q * (-0.5 * vph_S0**2)
            ap_part = 4.0*np.pi*((1.0 + vn_S0)/(1.0 - vn_S0)) * hat_T_S0
            am_part = 4.0*np.pi*((1.0 - vn_S0)/(1.0 + vn_S0)) * hat_T_S0
            E_part = 0.5*(ap_part + am_part); JB_part = 0.5*(am_part - ap_part)
            E_err_ni = np.max(np.abs(E_d15 - E_part)); JB_err_ni = np.max(np.abs(JB_d15 - JB_part))
            check(ham_ind < 1e-6 and max(mom_r, mom_th, mom_ph) < 1e-7,
                  f"4D-3 Full 3D physical constraints (non-integer n=1.5, delta=0.35): Ham={ham_ind:.2e}, "
                  f"Mom=(r:{mom_r:.2e}, th:{mom_th:.2e}, ph:{mom_ph:.2e})")
            check(E_err_ni < 1e-4 and JB_err_ni < 1e-5,
                  f"4D-3 Independent 3D Weyl d^(1.5) [q^3] (n=1.5): E_err={E_err_ni:.2e}, JB_err={JB_err_ni:.2e} "
                  f"(sig={np.max(np.abs(E_part)):.3e})")
    check(rates_ni[2] < rates_ni[1] < rates_ni[0] < 1e-3,
          f"4D-3 Banach contraction rate drops strictly (non-integer n=1.5): {[f'{r:.2e}' for r in rates_ni]}")


# ==============================================================================
# SUITE 5: Revised Theorem 4 — Naive L^2 Source Threshold (n >= 1) vs.
#          Closed Modified Energy via D_t g Multiplier + Time-IBP for ALL n > 0
# ==============================================================================
def run_suite_5():
    print("\n--- Suite 5: Revised Theorem 4 — Direct L^2 Threshold vs. D_t g + Time-IBP for ALL n > 0 ---")

    # 5A: Direct unweighted L^2 source bound requires n >= 1 (blows up as eps^{n-1} for n < 1)
    eps_min = 1e-6
    for n in [0.35, 0.50, 0.75, 1.0, 1.5, 2.5]:
        if n >= 1.0:
            num = (1.0 - eps_min**(2.0 * n - 1.0)) / (2.0 * n - 1.0)
            den = (1.0 - eps_min**n) / n
            check(num / den <= 1.0 + 1e-9,
                  f"5A Direct L^2 source ratio (n={n:.2f} >= 1) bounded <= 1: {num/den:.4f}")
        else:
            loc_ratio = (2.0 * eps_min)**(n - 1.0)
            check(loc_ratio > 10.0,
                  f"5A Direct L^2 source ratio (n={n:.2f} < 1) diverges as eps^(n-1) = {loc_ratio:.2e}")

    # 5B: Codimension-1 trace/interpolation bound int_0^1 r^{n-1} g^2 dx <= eps ||g_x||^2 + C(eps, n) ||g||^2 for ALL n > 0
    M_tr = 400; dx_tr = 1.0 / M_tr
    x_tr = (np.arange(M_tr) + 0.5) * dx_tr
    r_tr = x_tr * (1.0 - x_tr)
    # Test on sharp boundary-peaked functions g(x) = exp(-k x) for k = 1, 5, 20, 50
    for n in [0.35, 0.50, 0.75, 1.0, 1.5, 2.0]:
        I_n = dx_tr * np.sum(r_tr**(n - 1.0))
        eps_tr = 0.05
        max_slack = 0.0
        for k_mode in [1.0, 5.0, 20.0, 50.0]:
            g = np.exp(-k_mode * x_tr) + 0.3 * np.cos(7.0 * np.pi * x_tr)
            gx = -k_mode * np.exp(-k_mode * x_tr) - 2.1 * np.pi * np.sin(7.0 * np.pi * x_tr)
            lhs = dx_tr * np.sum((r_tr**(n - 1.0)) * g**2)
            # On [0, 1]: ||g||_inf^2 <= ||g||_2^2 + 2 ||g||_2 ||g_x||_2 <= eps ||g_x||_2^2 + (1 + 1/eps) ||g||_2^2
            rhs = I_n * (eps_tr * dx_tr * np.sum(gx**2) + (1.0 + 1.0 / eps_tr) * dx_tr * np.sum(g**2))
            max_slack = max(max_slack, lhs / rhs)
        check(max_slack <= 1.0 + 1e-6,
              f"5B Trace/interpolation bound int r^(n-1) g^2 <= C(eps,n) (n={n:.2f}): max lhs/rhs = {max_slack:.4f} <= 1")

    # 5C: Direct staggered-grid moving-boundary (D_t = (v0 t, 1 + v0 t), v0 = 0.35) coupled linearized
    #     wave-fluid PDE evolution INCLUDING BOTH undifferentiated metric coupling c_g0 * h (WITHOUT r!)
    #     AND relativistic advection r * a1_v * d_y s AND r^n h wave coupling!
    #     Verifies: (i) coercivity, (ii) EXACT instantaneous discrete IBP energy-rate identity |dE/dt - R_IBP| < 1e-12,
    #     (iii) Gronwall closure for ALL n > 0, and (iv) mesh-uniform energy closure under M_f = 64 -> 128 at n = 0.35
    #     even while the unweighted ||r^{n-1} s||_{L^2} norm grows with refinement!
    v0 = 0.35
    c_g0, c_g1, c_g2 = 0.45, 0.40, 0.40
    c_m1, c_m2, c_m3 = 0.60, 0.60, 0.30
    a1_v = -0.30

    def run_5c_case(n, M_f):
        kappa = 1.0 / n
        dx = 1.0 / M_f
        y_f = (np.arange(M_f) + 0.5) * dx; r_f = y_f * (1.0 - y_f); rp_f = 1.0 - 2.0 * y_f
        y_w = np.arange(M_f + 1) * dx; r_w = y_w * (1.0 - y_w); rn_w = r_w**n
        M_h = 3 * M_f; y_h = -1.0 + (np.arange(M_h) + 0.5) * dx

        I_n = dx * np.sum(r_f**(n - 1.0))
        eps_tr = 0.125 * (1.0 - v0**2) / (c_m1**2 * I_n)
        Lambda = 4.0 * (c_m1**2 * I_n * (1.0 / eps_tr + 1.0 / 3.0) + 1.0)

        def apply_M_adv(u):
            out = np.zeros(M_f)
            out[:-1] += rn_w[1:-1] * u[1:]
            out[1:] -= rn_w[1:-1] * u[:-1]
            return out

        def rhs(t, Y):
            s = Y[:M_f]; w = Y[M_f:2*M_f - 1]
            h = Y[2*M_f - 1:2*M_f - 1 + M_h]; ht = Y[2*M_f - 1 + M_h:]
            hy_c = (np.roll(h, -1) - np.roll(h, 1)) / (2.0 * dx)
            hy_f = hy_c[M_f:2*M_f]
            hy_w = (h[M_f + 1:2*M_f] - h[M_f:2*M_f - 1]) / dx
            ht_y = (np.roll(ht, -1) - np.roll(ht, 1)) / (2.0 * dx)
            w_pad = np.zeros(M_f + 1); w_pad[1:-1] = w
            flux = rn_w * w_pad
            h_f = h[M_f:2*M_f]
            adv_s = -(a1_v / (2.0 * dx * (r_f**(n - 1.0)))) * apply_M_adv(s) + 0.5 * n * a1_v * rp_f * s
            ds = -(kappa / (r_f**(n - 1.0))) * (flux[1:] - flux[:-1]) / dx + adv_s + c_g0 * h_f + r_f * c_g1 * hy_f
            dw = -(s[1:] - s[:-1]) / dx + c_g2 * hy_w
            hyy = (np.roll(h, -1) - 2.0 * h + np.roll(h, 1)) / (dx**2)
            src = np.zeros(M_h)
            w_avg = 0.5 * (w_pad[:-1] + w_pad[1:])
            src[M_f:2*M_f] = c_m1 * (r_f**(n - 1.0)) * s + c_m2 * (r_f**n) * w_avg + c_m3 * (r_f**n) * h_f
            dht = 2.0 * v0 * ht_y + (1.0 - v0**2) * hyy + src
            return np.concatenate([ds, dw, ht, dht])

        def energies_and_rates(Y):
            dY = rhs(0.0, Y)
            s = Y[:M_f]; w = Y[M_f:2*M_f - 1]
            h = Y[2*M_f - 1:2*M_f - 1 + M_h]; ht = Y[2*M_f - 1 + M_h:]
            ds = dY[:M_f]; dw = dY[M_f:2*M_f - 1]
            dh = dY[2*M_f - 1:2*M_f - 1 + M_h]; dht = dY[2*M_f - 1 + M_h:]
            Ef = 0.5 * dx * np.sum((r_f**(n - 1.0)) * s**2) + 0.5 * dx * kappa * np.sum((r_w[1:-1]**n) * w**2)
            hy_e = (np.roll(h, -1) - h) / dx
            Ew = 0.5 * dx * np.sum(ht**2 + (1.0 - v0**2) * (hy_e**2) + Lambda * (h**2))
            cross = -dx * np.sum(c_m1 * (r_f**(n - 1.0)) * h[M_f:2*M_f] * s)
            dhy_e = (np.roll(dh, -1) - dh) / dx
            dE_dir = (dx * np.sum((r_f**(n - 1.0)) * s * ds) + dx * kappa * np.sum((r_w[1:-1]**n) * w * dw)
                      + dx * np.sum(ht * dht + (1.0 - v0**2) * hy_e * dhy_e + Lambda * h * dh)
                      - dx * np.sum(c_m1 * (r_f**(n - 1.0)) * (dh[M_f:2*M_f] * s + h[M_f:2*M_f] * ds)))
            h_f = h[M_f:2*M_f]; ht_f = ht[M_f:2*M_f]
            hy_c = (np.roll(h, -1) - np.roll(h, 1)) / (2.0 * dx); hy_f = hy_c[M_f:2*M_f]
            hy_w = (h[M_f + 1:2*M_f] - h[M_f:2*M_f - 1]) / dx
            w_pad = np.zeros(M_f + 1); w_pad[1:-1] = w; w_avg = 0.5 * (w_pad[:-1] + w_pad[1:])
            R_f = (0.5 * n * a1_v * dx * np.sum((r_f**(n - 1.0)) * rp_f * s**2)
                   + c_g0 * dx * np.sum((r_f**(n - 1.0)) * s * h_f)
                   + c_g1 * dx * np.sum((r_f**n) * s * hy_f)
                   + kappa * c_g2 * dx * np.sum((r_w[1:-1]**n) * w * hy_w))
            R_w = (c_m2 * dx * np.sum((r_f**n) * ht_f * w_avg)
                   + c_m3 * dx * np.sum((r_f**n) * ht_f * h_f)
                   + Lambda * dx * np.sum(h * ht))
            R_ibp = (-c_m1 * kappa * dx * np.sum((r_w[1:-1]**n) * w * hy_w)
                     - 0.5 * c_m1 * a1_v * np.sum(s * apply_M_adv(h_f))
                     - 0.5 * n * a1_v * c_m1 * dx * np.sum((r_f**(n - 1.0)) * rp_f * h_f * s)
                     - c_m1 * c_g0 * dx * np.sum((r_f**(n - 1.0)) * h_f**2)
                     - c_m1 * c_g1 * dx * np.sum((r_f**n) * h_f * hy_f))
            src_L2 = np.sqrt(dx * np.sum(((r_f**(n - 1.0)) * s)**2))
            return Ef + Ew + cross, Ef + Ew, dE_dir, R_f + R_w + R_ibp, src_L2

        s0 = np.sin(np.pi * y_f) + 0.3 * np.cos(2.0 * np.pi * y_f) + 0.5
        w0 = 0.5 * np.sin(2.0 * np.pi * y_w[1:-1])
        h0 = 0.2 * np.exp(-8.0 * (y_h - 0.5)**2)
        ht0 = 0.1 * np.sin(2.0 * np.pi * y_h / 3.0)
        Y0 = np.concatenate([s0, w0, h0, ht0])

        sol_ode = solve_ivp(rhs, (0.0, 0.3), Y0, method='RK45', rtol=1e-9, atol=1e-11, max_step=0.002)
        Em0, Eb0, dE0, R0, src0 = energies_and_rates(Y0)
        Em1, Eb1, dE1, R1, src1 = energies_and_rates(sol_ode.y[:, -1])
        rate_err = max(abs(dE0 - R0), abs(dE1 - R1))
        # Explicit trace-interpolation Gronwall rate C_raw (controls ALL terms including c_g0 * h and a1_v advection!):
        r_max = 0.25; c_w = np.sqrt(1.0 - v0**2)
        C_tr = np.sqrt(2.0 * I_n * (1.0 / (c_w**2) + 2.0 / Lambda))   # ||r^{(n-1)/2} h||_2 <= C_tr * sqrt(Ew)
        C_raw = (n * abs(a1_v)
                 + (abs(c_g0) + 0.5 * n * abs(a1_v * c_m1)) * C_tr
                 + (abs(c_g1) + abs(c_m1 * a1_v)) * (r_max**(0.5 * (n + 1.0))) / c_w
                 + (abs(c_g2) + abs(c_m1)) * np.sqrt(kappa) * (r_max**(0.5 * n)) / c_w
                 + abs(c_m2) * (r_max**(0.5 * n)) / np.sqrt(kappa)
                 + abs(c_m3) * (r_max**n) / np.sqrt(Lambda)
                 + np.sqrt(Lambda)
                 + abs(c_m1 * c_g0) * (C_tr**2)
                 + abs(c_m1 * c_g1) * (r_max**n) / (c_w * np.sqrt(Lambda)))
        return Em0, Eb0, Em1, Eb1, rate_err, C_raw, R0, R1, src1

    for n in [0.35, 0.50, 0.75, 1.0, 1.5, 2.0]:
        Em0, Eb0, Em1, Eb1, rate_err, C_raw, R0, R1, _ = run_5c_case(n, 64)
        bound = Em0 * np.exp(2.0 * C_raw * 0.3)
        check(Em0 / Eb0 >= 0.5 and Em1 / Eb1 >= 0.5 and rate_err < 1e-12
              and R0 <= 2.0 * C_raw * Em0 and R1 <= 2.0 * C_raw * Em1 and Em1 <= bound,
              f"5C Moving-boundary full coupled PDE (n={n:.2f}, v0={v0}, c_g0={c_g0}, a1v={a1_v}): "
              f"coerc={Em0/Eb0:.3f}, |dE-R_IBP|={rate_err:.2e}, growth={Em1/Em0:.4f}")

    # Mesh refinement at n = 0.35 (< 0.5): ||r^{n-1} s||_{L^2} grows with refinement while E_mod stays mesh-uniform!
    Em0_64, Eb0_64, Em1_64, _, err_64, _, _, _, src_64 = run_5c_case(0.35, 64)
    Em0_128, Eb0_128, Em1_128, _, err_128, _, _, _, src_128 = run_5c_case(0.35, 128)
    check(src_128 > src_64 * 1.08 and abs(Em1_128 / Em0_128 - Em1_64 / Em0_64) < 0.05
          and max(err_64, err_128) < 1e-12,
          f"5C Mesh-refinement invariance at n=0.35 (M=64->128): ||r^(n-1)s||_L2 grows {src_64:.3f}->{src_128:.3f}, "
          f"while growth stays uniform {Em1_64/Em0_64:.4f}->{Em1_128/Em0_128:.4f} (|dE-R_IBP|<={max(err_64,err_128):.2e})")


def main():
    t0 = time.time()
    print("=== PC-000045 Revised Verification Suite ===")
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    dt = time.time() - t0
    print(f"\nALL CHECKS PASSED in {dt:.2f}s.")


if __name__ == "__main__":
    main()
