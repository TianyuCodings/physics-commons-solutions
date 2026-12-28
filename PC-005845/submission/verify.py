#!/usr/bin/env python3
"""
Verification suite for PC-005845:
Existence of rotating charged multi-black-hole equilibria in four-dimensional electrovacuum.

Uses Python standard library, numpy, and scipy only; no network access.
Verifies all analytical identities, closed-form formulas, algebraic positivity proofs,
and 3D/2D field equations underlying Theorems 1-5 in SOLUTION.md.
"""

from fractions import Fraction
import sys
import time
import numpy as np
from scipy.integrate import quad


def header(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# TEST 1: Theorem 1 — Lifted R^3, R^5, R^7 axis PDEs on dyonic Kerr-Newman
# ==============================================================================
def verify_theorem_1():
    header("TEST 1 (Theorem 1): Staggered R^3 -> R^5 -> R^7 Lifted Axis PDEs (Dyonic KN)")
    Q, P, a = 1.1, 0.6, 0.7
    M = np.sqrt(Q**2 + P**2 + a**2)

    def eval_UHKw(rho, z):
        r = np.sqrt(rho**2 + z**2)
        ct = z / r
        st2 = rho**2 / r**2
        rBL = r + M
        Sig = rBL**2 + a**2 * ct**2
        e_m2U = ((rBL**2 + a**2)**2 - a**2 * r**2 * st2) / (r**2 * Sig)
        U = -0.5 * np.log(e_m2U)
        # Shifted by Heisenberg translation so chi = psi = 0 on the North axis (ct = +1)
        # Algebraically factored to avoid cancellation at small rho:
        #   (rBL^2 + a^2)*ct - Sig = rho^2 * [-(rBL^2 + a^2)/(r*(r+z)) + a^2/r^2]
        f_axis = -(rBL**2 + a**2) / (r * (r + z)) + a**2 / r**2
        H = (Q * f_axis + P * a * rBL / r**2) / Sig
        K = (Q * a * rBL / r**2 - P * f_axis) / Sig
        w = -a * (2.0 * M * rBL - Q**2 - P**2) / ((rBL**2 + a**2)**2 - a**2 * r**2 * st2)
        return U, H, K, w

    rho, z, h = 0.4, 1.4, 1e-5

    def d12(idx, rh, zz, hh=1e-5):
        f0 = eval_UHKw(rh, zz)[idx]
        fr = (eval_UHKw(rh + hh, zz)[idx] - eval_UHKw(rh - hh, zz)[idx]) / (2 * hh)
        fz = (eval_UHKw(rh, zz + hh)[idx] - eval_UHKw(rh, zz - hh)[idx]) / (2 * hh)
        frr = (eval_UHKw(rh + hh, zz)[idx] - 2 * f0 + eval_UHKw(rh - hh, zz)[idx]) / hh**2
        fzz = (eval_UHKw(rh, zz + hh)[idx] - 2 * f0 + eval_UHKw(rh, zz - hh)[idx]) / hh**2
        return f0, fr, fz, frr, fzz

    U, Ur, Uz, Urr, Uzz = d12(0, rho, z, h)
    H, Hr, Hz, Hrr, Hzz = d12(1, rho, z, h)
    K, Kr, Kz, Krr, Kzz = d12(2, rho, z, h)
    w, wr, wz, _, _ = d12(3, rho, z, h)

    c = -0.25 * np.exp(-4 * U) * wz
    d = 0.5 * np.exp(-4 * U) * (wr / rho)
    a_v = H + 0.5 * rho * Hr
    b_v = K + 0.5 * rho * Kr

    lhs_U = Urr + Ur / rho + Uzz
    rhs_U = (2 * np.exp(4 * U) * (4 * rho**2 * c**2 + rho**4 * d**2)
             + np.exp(2 * U) * (4 * (a_v**2 + b_v**2) + rho**2 * (Hz**2 + Kz**2)))
    err_U = abs(lhs_U - rhs_U)

    lhs_H = Hrr + (3 / rho) * Hr + Hzz + 2 * (Ur * Hr + Uz * Hz) + 4 * (Ur / rho) * H
    rhs_H = 2 * np.exp(2 * U) * (4 * c * b_v + rho**2 * d * Kz)
    err_H = abs(lhs_H - rhs_H)

    lhs_K = Krr + (3 / rho) * Kr + Kzz + 2 * (Ur * Kr + Uz * Kz) + 4 * (Ur / rho) * K
    rhs_K = -2 * np.exp(2 * U) * (4 * c * a_v + rho**2 * d * Hz)
    err_K = abs(lhs_K - rhs_K)

    # Reconstruct G = v / rho^4 by Gauss-Legendre integration of v_rho from 0 to rho
    t_gl, w_gl = np.polynomial.legendre.leggauss(32)

    def eval_G(rh, zz):
        val = 0.0
        for tg, wg in zip(t_gl, w_gl):
            r = 0.5 * (tg + 1.0) * rh
            dr = 0.5 * rh * wg
            hr = 1e-6
            U_, H_, K_, _ = eval_UHKw(r, zz)
            wz_ = (eval_UHKw(r, zz + hr)[3] - eval_UHKw(r, zz - hr)[3]) / (2 * hr)
            Hr_ = (eval_UHKw(r + hr, zz)[1] - eval_UHKw(r - hr, zz)[1]) / (2 * hr)
            Kr_ = (eval_UHKw(r + hr, zz)[2] - eval_UHKw(r - hr, zz)[2]) / (2 * hr)
            c_ = -0.25 * np.exp(-4 * U_) * wz_
            val += (2 * r**3 * c_ + r**4 * (K_ * Hr_ - H_ * Kr_)) * dr
        return val / rh**4

    hG = 1e-3
    G0 = eval_G(rho, z)
    Gr = (eval_G(rho + hG, z) - eval_G(rho - hG, z)) / (2 * hG)
    Gz = (eval_G(rho, z + hG) - eval_G(rho, z - hG)) / (2 * hG)
    Grr = (eval_G(rho + hG, z) - 2 * G0 + eval_G(rho - hG, z)) / hG**2
    Gzz = (eval_G(rho, z + hG) - 2 * G0 + eval_G(rho, z - hG)) / hG**2

    err_c = abs(c - (2 * G0 + 0.5 * rho * (Gr + H * Kr - K * Hr)))
    err_d = abs(d - (Gz + H * Kz - K * Hz))
    lhs_G = Grr + (5 / rho) * Gr + Gzz + 4 * (Ur * Gr + Uz * Gz) + 16 * (Ur / rho) * G0
    rhs_G = -(H * (Krr + Kr / rho + Kzz) - K * (Hrr + Hr / rho + Hzz)
              + 4 * (Ur * (H * Kr - K * Hr) + Uz * (H * Kz - K * Hz)))
    err_G = abs(lhs_G - rhs_G)

    print(f"Point (rho={rho}, z={z}), dyonic KN (Q={Q}, P={P}, a={a}):")
    print(f"  R^3 PDE for U residual          : {err_U:.3e}")
    print(f"  R^5 PDE for H=chi/rho^2 residual: {err_H:.3e}")
    print(f"  R^5 PDE for K=psi/rho^2 residual: {err_K:.3e}")
    print(f"  R^7 PDE for G=v/rho^4 residual  : {err_G:.3e}")
    print(f"  Theta_rho = 2 rho^3 c residual  : {err_c:.3e}")
    print(f"  Theta_z   = rho^4 d   residual  : {err_d:.3e}")
    assert err_U < 1e-4 and err_H < 1e-4 and err_K < 1e-4 and err_G < 2e-4
    assert err_c < 1e-6 and err_d < 1e-6


# ==============================================================================
# TEST 2: Theorem 2 — 3D Decoupling, 3D Ernst-Einstein, Topological G^(1) Flux,
#                     Non-Extremal W_2, and 3D Non-Collinear N=3 Zero-NUT Force
# ==============================================================================
def verify_theorem_2():
    header("TEST 2 (Theorem 2): 3D Non-Axisymmetric Decoupling, Topological Bianchi & N=3 3D Virial")

    # 2a. Pairwise 3D Green's kernel identity Delta G_ij = f_i (grad f_i . grad f_j) - f_j |grad f_i|^2
    pi = np.array([0.3, -0.7, 1.2])
    pj = np.array([-1.1, 0.9, -0.4])
    Rij = np.linalg.norm(pi - pj)
    x0 = np.array([0.8, 0.5, -0.2])

    def Gij(x):
        ri = np.linalg.norm(x - pi)
        rj = np.linalg.norm(x - pj)
        return 0.25 / Rij**2 * (Rij**2 / (ri**2 * rj) - 3.0 * rj / ri**2 + 3.0 / rj)

    h = 1e-5
    lap_Gij = sum((Gij(x0 + h * np.eye(3)[k]) - 2 * Gij(x0) + Gij(x0 - h * np.eye(3)[k])) / h**2
                  for k in range(3))
    ri_v, rj_v = x0 - pi, x0 - pj
    ri, rj = np.linalg.norm(ri_v), np.linalg.norm(rj_v)
    fi, fj = 1.0 / ri, 1.0 / rj
    gfi, gfj = -ri_v / ri**3, -rj_v / rj**3
    rhs_Gij = fi * np.dot(gfi, gfj) - fj * np.dot(gfi, gfi)
    err_Gij = abs(lap_Gij - rhs_Gij)
    print(f"2a. 3D Green's identity Delta G_ij residual             : {err_Gij:.3e}")
    assert err_Gij < 1e-6

    # 2b. Exact non-perturbative 3D Ernst-Einstein equation on extremal KN (Q=1.3, a=0.7)
    Q, a = 1.3, 0.7
    M = np.sqrt(Q**2 + a**2)

    def eval_KN_3D(x):
        r = np.linalg.norm(x)
        rho = np.sqrt(x[0]**2 + x[1]**2)
        ct = x[2] / r
        st2 = rho**2 / r**2
        rBL = r + M
        Sig = rBL**2 + a**2 * ct**2
        f = (r**2 - a**2 * st2) / Sig
        phi_hat = np.array([-x[1] / rho, x[0] / rho, 0.0])
        gam = (1.0 - a**2 * st2 / r**2) * np.eye(3) + (a**2 * st2 / r**2) * np.outer(phi_hat, phi_hat)
        E_E = 1.0 - 2.0 * M / (rBL - 1j * a * ct)
        Phi_E = Q / (rBL - 1j * a * ct)
        return gam, f, E_E, Phi_E

    def get_Gam(y, eps=1e-4):
        gy = eval_KN_3D(y)[0]
        gyi = np.linalg.inv(gy)
        dgy = np.zeros((3, 3, 3))
        for k in range(3):
            ek = np.zeros(3)
            ek[k] = eps
            dgy[k] = (eval_KN_3D(y + ek)[0] - eval_KN_3D(y - ek)[0]) / (2 * eps)
        Gam = np.zeros((3, 3, 3))
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    Gam[i, j, k] = 0.5 * np.sum(gyi[i, :] * (dgy[j, :, k] + dgy[k, :, j] - dgy[:, j, k]))
        return Gam

    xk = np.array([1.1, 0.7, 0.9])
    eps = 1e-4
    Gam0 = get_Gam(xk, eps)
    dGam = np.zeros((3, 3, 3, 3))
    for p in range(3):
        ep = np.zeros(3)
        ep[p] = eps
        dGam[p] = (get_Gam(xk + ep, eps) - get_Gam(xk - ep, eps)) / (2 * eps)
    Ric = np.zeros((3, 3))
    for ai in range(3):
        for bi in range(3):
            val = 0.0
            for ci in range(3):
                val += dGam[ci, ci, ai, bi] - dGam[bi, ci, ai, ci]
                for di in range(3):
                    val += Gam0[ci, ci, di] * Gam0[di, ai, bi] - Gam0[ci, bi, di] * Gam0[di, ai, ci]
            Ric[ai, bi] = val
    _, f0, E0, Phi0 = eval_KN_3D(xk)
    dE = np.zeros(3, dtype=complex)
    dPhi = np.zeros(3, dtype=complex)
    for k in range(3):
        ek = np.zeros(3)
        ek[k] = eps
        _, _, Ep, Pp = eval_KN_3D(xk + ek)
        _, _, Em, Pm = eval_KN_3D(xk - ek)
        dE[k] = (Ep - Em) / (2 * eps)
        dPhi[k] = (Pp - Pm) / (2 * eps)
    V = dE + 2.0 * np.conj(Phi0) * dPhi
    RHS_3D = np.zeros((3, 3))
    for ai in range(3):
        for bi in range(3):
            RHS_3D[ai, bi] = ((0.5 / f0**2) * np.real(V[ai] * np.conj(V[bi]))
                              - (2.0 / f0) * np.real(dPhi[ai] * np.conj(dPhi[bi])))
    err_3DE = np.max(np.abs(Ric - RHS_3D))
    print(f"2b. Non-perturbative 3D Ernst-Einstein |R_ab - S_ab|    : {err_3DE:.3e}")
    assert err_3DE < 1e-7

    # 2c. Topological vanishing of \oint_{S^2} G^{(1)}_{ab}[h] n^b dS = 0 on singular non-axisymmetric h_ab
    def h_sing(x):
        r = np.linalg.norm(x)
        hh = np.zeros((3, 3))
        hh[0, 0] = 1.3 / r + 0.7 * x[0] / r**3 + 0.2 * x[1] * x[2] / r**5
        hh[1, 1] = -0.9 / r**2 + 1.1 * x[2] / r**3
        hh[2, 2] = 0.5 / r + 0.4 * (x[0]**2 - x[1]**2) / r**4
        hh[0, 1] = hh[1, 0] = 0.8 * x[2] / r**3 - 0.3 * x[0] * x[1] / r**4
        hh[0, 2] = hh[2, 0] = -0.6 / r**2 + 0.9 * x[1] / r**3
        hh[1, 2] = hh[2, 1] = 0.4 * x[0] / r**2 + 0.5 * x[2]**2 / r**5
        return hh

    def G1_of_h(x, step=1e-4):
        h0 = h_sing(x)
        ddh = np.zeros((3, 3, 3, 3))
        for c in range(3):
            ec = np.zeros(3)
            ec[c] = step
            ddh[c, c] = (h_sing(x + ec) - 2 * h0 + h_sing(x - ec)) / step**2
            for d in range(c + 1, 3):
                ed = np.zeros(3)
                ed[d] = step
                v = (h_sing(x + ec + ed) - h_sing(x + ec - ed)
                     - h_sing(x - ec + ed) + h_sing(x - ec - ed)) / (4 * step**2)
                ddh[c, d] = ddh[d, c] = v
        R1 = np.zeros((3, 3))
        for ai in range(3):
            for bi in range(3):
                R1[ai, bi] = 0.5 * sum(ddh[ci, ai, bi, ci] + ddh[ci, bi, ai, ci]
                                       - ddh[ci, ci, ai, bi] - ddh[ai, bi, ci, ci] for ci in range(3))
        return R1 - 0.5 * np.eye(3) * np.trace(R1)

    rho_s = 1.5
    mu_gl, w_mu = np.polynomial.legendre.leggauss(16)
    phis = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    w_ph = 2 * np.pi / 16
    flux_G1 = np.zeros(3)
    for m, wm in zip(mu_gl, w_mu):
        st = np.sqrt(1 - m**2)
        for ph in phis:
            n = np.array([st * np.cos(ph), st * np.sin(ph), m])
            flux_G1 += (G1_of_h(rho_s * n) @ n) * rho_s**2 * wm * w_ph
    err_G1 = np.linalg.norm(flux_G1)
    print(f"2c. Topological flux ||oint G^(1)[h] n dS||             : {err_G1:.3e}")
    assert err_G1 < 1e-7

    # 2d. Non-extremal KN W2_tilde = -(a^2 + sigma^2)/(2 Q r)
    sig = 0.5
    r_xk = np.linalg.norm(xk)
    ct_xk = xk[2] / r_xk
    st2_xk = (xk[0]**2 + xk[1]**2) / r_xk**2

    def nonext_KN_W(eps_v):
        av, sv = eps_v * a, eps_v * sig
        Mv = np.sqrt(Q**2 + av**2 + sv**2)
        rBL = r_xk + Mv + sv**2 / (4 * r_xk)
        Delta = (r_xk - sv**2 / (4 * r_xk))**2
        Sig = rBL**2 + av**2 * ct_xk**2
        f = (Delta - av**2 * st2_xk) / Sig
        phi_e = Q * rBL / Sig - 1.0
        phi_m = Q * av * ct_xk / Sig
        return np.sqrt(f) + phi_e, phi_m

    Wp, pm = nonext_KN_W(1e-4)
    Wm, _ = nonext_KN_W(-1e-4)
    W2_ne = (Wp + Wm) / (2e-8)
    phi1_ne = pm / 1e-4
    W2_tilde_ne = W2_ne - 0.5 * (1.0 + Q / r_xk) * phi1_ne**2
    pred_ne = -(a**2 + sig**2) / (2.0 * Q * r_xk)
    err_ne = abs(W2_tilde_ne - pred_ne)
    print(f"2d. Non-extremal KN W2_tilde = -(a^2+sig^2)/(2Qr) err   : {err_ne:.3e}")
    assert err_ne < 1e-6

    # 2e. Completely non-axisymmetric scalene 3D N=3 triangle in zero-NUT sector (spins normal to xy-plane + mixed nondeg!)
    pos = [np.array([0.0, 0.0, 0.0]), np.array([2.4, 0.0, 0.0]), np.array([0.8, 2.1, 0.0])]
    Qs = [1.0, 1.6, 2.2]
    ds = [np.array([0.0, 0.0, 0.9]), np.array([0.0, 0.0, -0.7]), np.array([0.0, 0.0, 1.3])]
    sigs = [0.0, 0.4, 0.0]  # mixed degenerate + nondegenerate!
    cs = [np.dot(ds[i], ds[i]) / (2 * Qs[i]**3) + sigs[i]**2 / (2 * Qs[i]) for i in range(3)]

    def eval_T2_3D(x, step=1e-6):
        def HZW(y):
            Hv = 1.0
            Zv = 0.0
            H2h = 0.0
            for i in range(3):
                rv = y - pos[i]
                rr = np.linalg.norm(rv)
                Hv += Qs[i] / rr
                Zv += np.dot(ds[i], rv) / rr**3
                H2h -= cs[i] / rr
            p1 = Zv / Hv**2
            return Hv, Zv, p1, 0.5 * Hv * p1**2 + H2h

        Hv, Zv, p1, W2v = HZW(x)
        gH = np.zeros(3)
        gZ = np.zeros(3)
        gp1 = np.zeros(3)
        gW2 = np.zeros(3)
        for k in range(3):
            ek = np.zeros(3)
            ek[k] = step
            Hp, Zp, pp, Wp_ = HZW(x + ek)
            Hm, Zm, pm_, Wm_ = HZW(x - ek)
            gH[k] = (Hp - Hm) / (2 * step)
            gZ[k] = (Zp - Zm) / (2 * step)
            gp1[k] = (pp - pm_) / (2 * step)
            gW2[k] = (Wp_ - Wm_) / (2 * step)
        V1 = -2.0 / Hv**4 * (Hv * gZ - Zv * gH)
        S2 = (0.5 * Hv**4 * np.outer(V1, V1) - 2.0 * Hv**2 * np.outer(gp1, gp1)
              - 2.0 * (np.outer(gH, gW2) + np.outer(gW2, gH)))
        return S2 - 0.5 * np.eye(3) * np.trace(S2)

    # Check exact cancellation of S^{(2,u)} = 0 pointwise!
    x_pt = np.array([1.1, 0.9, 0.7])
    T2_full = eval_T2_3D(x_pt)
    # Compare against pure harmonic stress tensor -2(d_a H d_b H2_harm + ...)
    gH = sum(-Qs[i] * (x_pt - pos[i]) / np.linalg.norm(x_pt - pos[i])**3 for i in range(3))
    gH2 = sum(+cs[i] * (x_pt - pos[i]) / np.linalg.norm(x_pt - pos[i])**3 for i in range(3))
    S2_harm = -2.0 * (np.outer(gH, gH2) + np.outer(gH2, gH))
    T2_harm = S2_harm - 0.5 * np.eye(3) * np.trace(S2_harm)
    err_cancel = np.max(np.abs(T2_full - T2_harm))

    # Compute 3D force vector F_i = (1/(8pi)) \oint_{S(p_i)} T2 n dS on all 3 vertices!
    F_num = []
    F_pred = []
    rho_i = 0.5
    for idx in range(3):
        F = np.zeros(3)
        for m, wm in zip(mu_gl, w_mu):
            st = np.sqrt(1 - m**2)
            for ph in phis:
                n = np.array([st * np.cos(ph), st * np.sin(ph), m])
                F += (eval_T2_3D(pos[idx] + rho_i * n, step=1e-6 * rho_i) @ n) * rho_i**2 * wm * w_ph
        F_num.append(F / (8.0 * np.pi))
        Fp = sum((Qs[k] * cs[idx] + Qs[idx] * cs[k]) * (pos[idx] - pos[k])
                 / np.linalg.norm(pos[idx] - pos[k])**3 for k in range(3) if k != idx)
        F_pred.append(Fp)
    max_F_err = max(np.linalg.norm(F_num[i] - F_pred[i]) for i in range(3))
    virial_num = sum(np.dot(pos[i], F_num[i]) for i in range(3))
    virial_pred = sum((Qs[k] * cs[i] + Qs[i] * cs[k]) / np.linalg.norm(pos[i] - pos[k])
                      for i in range(3) for k in range(i + 1, 3))
    print(f"2e. Scalene 3D N=3 zero-NUT pointwise cancellation err  : {err_cancel:.3e}")
    print(f"    Max |F_i(surface integral) - F_i(exact)| (i=1,2,3)  : {max_F_err:.3e}")
    print(f"    3D Virial sum(p_i . F_i): num={virial_num:.10f}, exact={virial_pred:.10f} (> 0)")
    assert err_cancel < 1e-9 and max_F_err < 1e-8 and abs(virial_num - virial_pred) < 1e-8
    assert virial_pred > 0


# ==============================================================================
# TEST 3: Theorem 3 — Collinear O(eps^2) Div-Curl, ddot_alpha Inequality & ADM Mass
# ==============================================================================
def verify_theorem_3():
    header("TEST 3 (Theorem 3): Collinear Variational Q_H, Div-Curl System, ddot_alpha & ADM Mass")
    Q, J = 1.3, 1.0

    # 3a. Exact isolated extremal KN linearized Weyl-Papapetrou Q_H = J^2 / Q^3
    val_QH, _ = quad(lambda r: ((2.0 / 3.0) * ((3 * r + Q)**2 + r**2) / (r + Q)**6
                                + (4.0 / 3.0) / (r + Q)**4) * J**2, 0.0, np.inf)
    err_QH = abs(val_QH - J**2 / Q**3)

    # 3b. Exact O(eps^2) div-curl system for V = H^{-1} ddot_B & ddot_alpha quadrature on KN
    def ddU_an(rho, z):
        r = np.sqrt(rho**2 + z**2)
        st2 = rho**2 / r**2
        return -(J**2 / Q**2) * (1.0 / (Q * (r + Q)) + (1.0 + st2) / (r + Q)**2 - r**2 * st2 / (r + Q)**4)

    def ddc_an(rho, z):
        r = np.sqrt(rho**2 + z**2)
        return (2.0 * J**2 / Q) * (z / r) * (rho**2 / r**2) / (r + Q)**2

    def eval_B(rh, zz, h=1e-5):
        r = np.sqrt(rh**2 + zz**2)
        H = 1.0 + Q / r
        ddU = ddU_an(rh, zz)
        ddU_r = (ddU_an(rh + h, zz) - ddU_an(rh - h, zz)) / (2 * h)
        ddU_z = (ddU_an(rh, zz + h) - ddU_an(rh, zz - h)) / (2 * h)
        ddc_r = (ddc_an(rh + h, zz) - ddc_an(rh - h, zz)) / (2 * h)
        ddc_z = (ddc_an(rh, zz + h) - ddc_an(rh, zz - h)) / (2 * h)
        U0_r, U0_z = (Q * rh / r**3) / H, (Q * zz / r**3) / H
        Br = ddU_r - ddU * U0_r - (ddc_z / rh) / H
        Bz = ddU_z - ddU * U0_z - (-ddc_r / rh) / H
        return Br, Bz, H

    rho, z, h = 0.9, 1.1, 1e-4
    r = np.sqrt(rho**2 + z**2)
    th = np.arctan2(rho, z)
    Br0, Bz0, H0 = eval_B(rho, z)
    Br_rp, Bz_rp, H_rp = eval_B(rho + h, z)
    Br_rm, Bz_rm, H_rm = eval_B(rho - h, z)
    Br_zp, Bz_zp, H_zp = eval_B(rho, z + h)
    Br_zm, Bz_zm, H_zm = eval_B(rho, z - h)
    divV = ((rho + h) * Br_rp / H_rp - (rho - h) * Br_rm / H_rm) / (2 * h * rho) + (Bz_zp / H_zp - Bz_zm / H_zm) / (2 * h)
    curlV = (Br_zp / H_zp - Br_zm / H_zm) / (2 * h) - (Bz_rp / H_rp - Bz_rm / H_rm) / (2 * h)

    e4u_Th2 = J**2 * (3 * r + Q)**2 * np.sin(th)**2 / (r**2 * (r + Q)**6)
    e2u_psi2 = J**2 * (np.sin(th)**2 / (r + Q)**6 + 4 * np.cos(th)**2 / (r**2 * (r + Q)**4))
    e4u_Th_psi = (1.0 / ((r + Q)**4 * np.sin(th)**4)) * (-2 * J**2 * (3 * r + Q) * np.sin(th)**4 * np.cos(th) / (r**2 * (r + Q)**2))
    err_divV = abs(divV - (4 * e4u_Th2 + 2 * e2u_psi2) / H0)
    err_curlV = abs(curlV - (-4 * rho * e4u_Th_psi))

    # 3c. Differential inequality Delta_2D(ddot_alpha) + |grad ddot_alpha|/rho >= 4 e^{4u_0} |dot_Theta|^2
    def dd_alpha_KN(rh, zz):
        r2 = rh**2 + zz**2
        rr = np.sqrt(r2)
        return -J**2 * rh**2 * (r2 + 4 * Q * rr + 2 * Q**2) / (Q**2 * r2 * (rr + Q)**4)

    min_margin = 1e99
    for rt in [0.1, 0.5, 1.5, 5.0]:
        for tht in [0.1, 0.4, 0.8, 1.2, 1.5]:
            rh, zz = rt * np.sin(tht), rt * np.cos(tht)
            hh = 1e-5 * min(rh, rt)
            ar = (dd_alpha_KN(rh + hh, zz) - dd_alpha_KN(rh - hh, zz)) / (2 * hh)
            az = (dd_alpha_KN(rh, zz + hh) - dd_alpha_KN(rh, zz - hh)) / (2 * hh)
            arr = (dd_alpha_KN(rh + hh, zz) - 2 * dd_alpha_KN(rh, zz) + dd_alpha_KN(rh - hh, zz)) / hh**2
            azz = (dd_alpha_KN(rh, zz + hh) - 2 * dd_alpha_KN(rh, zz) + dd_alpha_KN(rh, zz - hh)) / hh**2
            lhs = arr + azz + np.sqrt(ar**2 + az**2) / rh
            rhs = 4 * J**2 * (3 * rt + Q)**2 * np.sin(tht)**2 / (rt**2 * (rt + Q)**6)
            min_margin = min(min_margin, lhs - rhs)

    # 3d. Zero puncture source of V & exact ADM mass integral (1/(4pi)) \int sigma d^3x = J^2 / Q^3
    int_sigma, _ = quad(lambda rr: (rr / (rr + Q)) * (
        4 * (8 * np.pi / 3.0) * (3 * rr + Q)**2 / (rr + Q)**6
        + 2 * ((8 * np.pi / 3.0) * rr**2 / (rr + Q)**6 + (16 * np.pi / 3.0) / (rr + Q)**4)
    ) * J**2, 0.0, np.inf)
    err_adm_int = abs(int_sigma / (4 * np.pi) - J**2 / Q**3)

    mu_gl, w_mu = np.polynomial.legendre.leggauss(20)
    r_small = 1e-4
    flux_small = 0.0
    for m, wm in zip(mu_gl, w_mu):
        tht = np.arccos(m)
        rh, zz = r_small * np.sin(tht), r_small * np.cos(tht)
        Br, Bz, Hv = eval_B(rh, zz, h=1e-6 * r_small)
        Vr = (Br * np.sin(tht) + Bz * np.cos(tht)) / Hv
        flux_small += 2 * np.pi * r_small**2 * Vr * wm

    print(f"3a. Isolated KN Q_H = J^2/Q^3 error                     : {err_QH:.3e}")
    print(f"3b. div(H^-1 ddot_B) = sigma residual                   : {err_divV:.3e}")
    print(f"    curl(H^-1 ddot_B)_phi = tau_phi residual            : {err_curlV:.3e}")
    print(f"3c. min(Delta_2D ddot_alpha + |grad|/rho - 4e4u|Th|^2)  : {min_margin:.3e} (>= 0)")
    print(f"3d. Puncture flux of V at r=1e-4 (vanishes as O(r^2))   : {flux_small:.3e}")
    print(f"    ADM mass integral |(1/4pi) int sigma - J^2/Q^3|     : {err_adm_int:.3e}")
    assert err_QH < 1e-12 and err_divV < 1e-6 and err_curlV < 1e-6
    assert min_margin >= -1e-7 and abs(flux_small) < 1e-6 and err_adm_int < 1e-12


# ==============================================================================
# TEST 4: Theorem 4 — Exact 3D N=2 8x8 Rotating+Dyonic Hessian, Algebraic Proofs,
#                     and Full 3D Tilted-Spin Force + Transverse Torque Check
# ==============================================================================
def verify_theorem_4():
    header("TEST 4 (Theorem 4): Exact 3D N=2 8x8 Hessian, Algebraic Proofs & Tilted-Spin Torque")

    # 4a. Exact multivariate polynomial proof of M_iso - M3 > 0 (Matrix Determinant Lemma!)
    def p_add(p, q):
        r = dict(p)
        for k, v in q.items():
            r[k] = r.get(k, Fraction(0)) + v
            if r[k] == 0:
                del r[k]
        return r

    def p_sub(p, q):
        return p_add(p, {k: -v for k, v in q.items()})

    def p_mul(p, q):
        r = {}
        for (a1, b1, c1), v1 in p.items():
            for (a2, b2, c2), v2 in q.items():
                k = (a1 + a2, b1 + b2, c1 + c2)
                r[k] = r.get(k, Fraction(0)) + v1 * v2
        return {k: v for k, v in r.items() if v != 0}

    R_p = {(1, 0, 0): Fraction(1)}
    Q1_p = {(0, 1, 0): Fraction(1)}
    Q2_p = {(0, 0, 1): Fraction(1)}
    Q_p = p_add(Q1_p, Q2_p)
    RQ = p_add(R_p, Q_p)
    RQ1 = p_add(R_p, Q1_p)
    RQ2 = p_add(R_p, Q2_p)
    P_p = p_add(p_mul(RQ, p_mul(RQ, RQ)), p_mul(Q1_p, p_mul(Q2_p, R_p)))
    Q1_2, Q2_2 = p_mul(Q1_p, Q1_p), p_mul(Q2_p, Q2_p)

    # Numerator of 1 - coeff * w^T Delta_iso^{-1} w:
    num_iso = p_sub(
        p_mul(RQ, P_p),
        p_add(p_add(p_mul(Q1_2, p_mul(Q_p, RQ1)), p_mul(Q2_2, p_mul(Q_p, RQ2))),
              p_mul(p_mul(RQ, RQ), p_mul(RQ1, RQ2)))
    )
    # Compare with exact factored form Q * [R^3 + 3 Q R^2 + (2 Q^2 + Q1 Q2) R + 2 Q1 Q2 Q]
    R2 = p_mul(R_p, R_p)
    R3 = p_mul(R2, R_p)
    Q2p = p_mul(Q_p, Q_p)
    Q1Q2 = p_mul(Q1_p, Q2_p)
    factored_iso = p_mul(Q_p, p_add(
        p_add(R3, p_mul({(0, 0, 0): Fraction(3)}, p_mul(Q_p, R2))),
        p_add(p_mul(p_add(p_mul({(0, 0, 0): Fraction(2)}, Q2p), Q1Q2), R_p),
              p_mul({(0, 0, 0): Fraction(2)}, p_mul(Q1Q2, Q_p)))
    ))
    assert num_iso == factored_iso
    assert all(v > 0 for v in num_iso.values())
    print(f"4a. Exact polynomial proof of M_iso - M_3 > 0           : PASSED ({len(num_iso)}/12 terms > 0)")

    # Exact polynomial proof of Schur(-d(M_3^{-1})/dR) = Q1*Q2*(R^2 + 4*Q*R + 2*Q^2 + 2*Q1*Q2) / (R+Q)^4 > 0!
    # Numerator of [1 - 2*Q1*Q2*(3*R+Q)/(R+Q)^3 - (Q1^2+Q2^2)*(2*R+Q)^2/(R+Q)^4] * (R+Q)^4:
    c2 = {(0, 0, 0): Fraction(2)}
    c3 = {(0, 0, 0): Fraction(3)}
    c4 = {(0, 0, 0): Fraction(4)}
    RQ4 = p_mul(p_mul(RQ, RQ), p_mul(RQ, RQ))
    threeR_Q = p_add(p_mul(c3, R_p), Q_p)
    twoR_Q = p_add(p_mul(c2, R_p), Q_p)
    schur_num = p_sub(
        p_sub(RQ4, p_mul(c2, p_mul(Q1Q2, p_mul(threeR_Q, RQ)))),
        p_mul(p_add(Q1_2, Q2_2), p_mul(twoR_Q, twoR_Q))
    )
    schur_factored = p_mul(R2, p_add(
        p_add(R2, p_mul(c4, p_mul(Q_p, R_p))),
        p_add(p_mul(c2, Q2p), p_mul(c2, Q1Q2))
    ))
    assert schur_num == schur_factored
    assert all(v > 0 for v in schur_num.values())
    print(f"    Exact polynomial proof of Schur(-d(M_3^-1)/dR) > 0  : PASSED (all {len(schur_num)} terms > 0)")

    # 4b. Exact algebraic check of M_3 * M_3^{-1} = I_3 + 2000-point random parameter sweep
    def M3_and_Minv(Q1, Q2, R):
        Q = Q1 + Q2
        w = np.array([1.0 / (Q1 * (R + Q2)), 1.0 / (Q2 * (R + Q1)), (R + Q) / (Q1 * Q2)])
        D = np.diag([R / (Q1**3 * (R + Q2)), R / (Q2**3 * (R + Q1)), 0.0])
        coeff = Q1 * Q2 * Q * (R + Q1) * (R + Q2) / ((R + Q) * ((R + Q)**3 + Q1 * Q2 * R))
        M3 = D + coeff * np.outer(w, w)
        Minv = np.array([
            [Q1**3 * (1 + Q2 / R), 0.0, -Q1**3 * Q2 / (R * (R + Q))],
            [0.0, Q2**3 * (1 + Q1 / R), -Q1 * Q2**3 / (R * (R + Q))],
            [-Q1**3 * Q2 / (R * (R + Q)), -Q1 * Q2**3 / (R * (R + Q)),
             Q1 * Q2 * ((R + Q)**3 - 2 * Q1 * Q2 * Q) / (Q * R * (R + Q)**2)]
        ])
        dMinv_neg = np.array([
            [Q1**3 * Q2 / R**2, 0.0, -Q1**3 * Q2 * (2 * R + Q) / (R**2 * (R + Q)**2)],
            [0.0, Q1 * Q2**3 / R**2, -Q1 * Q2**3 * (2 * R + Q) / (R**2 * (R + Q)**2)],
            [-Q1**3 * Q2 * (2 * R + Q) / (R**2 * (R + Q)**2),
             -Q1 * Q2**3 * (2 * R + Q) / (R**2 * (R + Q)**2),
             (Q1 * Q2 / R**2) * (1.0 - 2 * Q1 * Q2 * (3 * R + Q) / (R + Q)**3)]
        ])
        return M3, Minv, dMinv_neg

    rng = np.random.default_rng(2026)
    max_inv_err = 0.0
    max_schur_err = 0.0
    min_eig_M3 = min_eig_dM3 = min_eig_iso = min_eig_adm = 1e99
    for _ in range(2000):
        Q1, Q2, R = 10.0**rng.uniform(-1.0, 1.0, 3)
        Q = Q1 + Q2
        M3, Minv, dMinv_neg = M3_and_Minv(Q1, Q2, R)
        max_inv_err = max(max_inv_err, np.max(np.abs(M3 @ Minv - np.eye(3))))
        schur = (dMinv_neg[2, 2] - dMinv_neg[0, 2]**2 / dMinv_neg[0, 0]
                 - dMinv_neg[1, 2]**2 / dMinv_neg[1, 1])
        schur_pred = Q1 * Q2 * (R**2 + 4 * Q * R + 2 * Q**2 + 2 * Q1 * Q2) / (R + Q)**4
        max_schur_err = max(max_schur_err, abs(schur - schur_pred) / max(1.0, abs(schur_pred)))

        dM3 = M3 @ dMinv_neg @ M3  # exact derivative dM3/dR = -M3 (dMinv/dR) M3!
        M_iso = np.diag([1.0 / Q1**3, 1.0 / Q2**3, 1.0 / Q1 + 1.0 / Q2])
        min_eig_M3 = min(min_eig_M3, np.linalg.eigvalsh(M3)[0])
        min_eig_dM3 = min(min_eig_dM3, np.linalg.eigvalsh(dM3)[0])
        min_eig_iso = min(min_eig_iso, np.linalg.eigvalsh(M_iso - M3)[0])
        min_eig_adm = min(min_eig_adm, np.linalg.eigvalsh(M3 - R * dM3)[0])

    print(f"4b. Exact M_3 * M_3^-1 = I_3 max error (2000 pts)       : {max_inv_err:.3e}")
    print(f"    Exact Schur(-d(M_3^-1)/dR) relative error (2000 pts): {max_schur_err:.3e}")
    print(f"    Sweep min eig: M_3={min_eig_M3:.3e}, dM_3/dR={min_eig_dM3:.3e}, "
          f"M_iso-M_3={min_eig_iso:.3e}, M_ADM={min_eig_adm:.3e}")
    assert max_inv_err < 1e-12 and max_schur_err < 1e-11
    assert min_eig_M3 > 0 and min_eig_dM3 > 0 and min_eig_iso > 0 and min_eig_adm > 0

    # 4c. Cross-check against Cabrera-Munguia (arXiv:2110.04879) exact unequal extreme KN binary!
    from scipy.optimize import root
    Q1, Q2, R = 1.0, 2.0, 3.0
    Q = Q1 + Q2
    M3, Minv, dMinv_neg = M3_and_Minv(Q1, Q2, R)
    dM3 = M3 @ dMinv_neg @ M3
    H_par = M3[:2, :2]
    dH_par = dM3[:2, :2]

    eps_cm = 1e-3
    j_vec = np.array([0.8, 0.5])
    J1_cm, J2_cm = eps_cm * j_vec[0], eps_cm * j_vec[1]

    def cm_equations(u):
        # Solve sigma_1^2 = 0, sigma_2^2 = 0, and q*P0_cal - J1*P2 - J2*P1 = 0 (2110.04879 Eqs. 15, 16)
        M1 = Q1 + eps_cm**2 * u[0]
        M2 = Q2 + eps_cm**2 * u[1]
        q = eps_cm * u[2]
        M_tot = M1 + M2
        Delta = M_tot**2 - Q**2 - q**2
        P0 = (R + M_tot)**2 + q**2
        C1 = P0**2 - 2 * M1 * (R + M_tot) * P0 + 2 * q**2 * Q1 * Q2
        C2 = P0**2 - 2 * M2 * (R + M_tot) * P0 + 2 * q**2 * Q1 * Q2
        H1p = M1 * P0 + Q1 * Q2 * (R + M_tot)
        H1m = M1 * P0 - Q1 * Q2 * (R + M_tot)
        H2p = M2 * P0 + Q1 * Q2 * (R + M_tot)
        H2m = M2 * P0 - Q1 * Q2 * (R + M_tot)
        P1 = H1m * C1 + (M1 - M2) * Q1**2 * P0**2
        P2 = H2m * C2 - (M1 - M2) * Q2**2 * P0**2
        P0_cal = M_tot * P1 - (R**2 - Delta) * H1p * H1m
        A1 = P1 - (R**2 - Delta) * H1p * P0
        A2 = P2 - (R**2 - Delta) * H2p * P0
        H1 = M1 * P0 - Q1 * Q * (R + M_tot)
        H2 = M2 * P0 - Q2 * Q * (R + M_tot)
        B1 = Q1**2 * P0 * (R**2 - Delta) * C1 - 2 * H1 * P1
        B2 = Q2**2 * P0 * (R**2 - Delta) * C2 - 2 * H2 * P2
        G1 = (2 * (R + M_tot) * P1 + P0 * (R**2 - Delta) * C1)**2 - 4 * P0 * P1 * P2
        G2 = (2 * (R + M_tot) * P2 + P0 * (R**2 - Delta) * C2)**2 - 4 * P0 * P1 * P2
        F0 = ((M2 * Q1 - M1 * Q2) / (R + M_tot)) * (1.0 - q**2 / P0**2)
        F1 = 1.0 - (Q1**2 * q**2 / P0**2) * (1.0 - A1**2 / P1**2) + Q**2 * q**2 / P0**2
        F2 = 1.0 - (Q2**2 * q**2 / P0**2) * (1.0 - A2**2 / P2**2) + Q**2 * q**2 / P0**2
        D1 = M1**2 - Q1**2 * F1 + 2 * Q1 * F0
        D2 = M2**2 - Q2**2 * F2 - 2 * Q2 * F0
        sig1_sq = D1 - J1_cm * (J1_cm * G1 - 2 * q * A1 * B1) / (P0**2 * P1**2)
        sig2_sq = D2 - J2_cm * (J2_cm * G2 - 2 * q * A2 * B2) / (P0**2 * P2**2)
        dyn = q * P0_cal - J1_cm * P2 - J2_cm * P1
        return [sig1_sq / eps_cm**2, sig2_sq / eps_cm**2, dyn / (eps_cm * P0**3)]

    sol_cm = root(cm_equations, [0.5, 0.2, 0.5], tol=1e-10)
    assert np.linalg.norm(cm_equations(sol_cm.x)) < 1e-8
    u1, u2, uq = sol_cm.x
    M1, M2, q = Q1 + eps_cm**2 * u1, Q2 + eps_cm**2 * u2, eps_cm * uq
    M_tot = M1 + M2
    Delta = M_tot**2 - Q**2 - q**2
    P0 = (R + M_tot)**2 + q**2
    C1 = P0**2 - 2 * M1 * (R + M_tot) * P0 + 2 * q**2 * Q1 * Q2
    C2 = P0**2 - 2 * M2 * (R + M_tot) * P0 + 2 * q**2 * Q1 * Q2
    H1p, H1m = M1 * P0 + Q1 * Q2 * (R + M_tot), M1 * P0 - Q1 * Q2 * (R + M_tot)
    H2p, H2m = M2 * P0 + Q1 * Q2 * (R + M_tot), M2 * P0 - Q1 * Q2 * (R + M_tot)
    P1 = H1m * C1 + (M1 - M2) * Q1**2 * P0**2
    P2 = H2m * C2 - (M1 - M2) * Q2**2 * P0**2
    A1 = P1 - (R**2 - Delta) * H1p * P0
    A2 = P2 - (R**2 - Delta) * H2p * P0
    N1 = M1 * P0 - 2 * q * J1_cm - Q1 * Q * (R + M_tot)
    N2 = M2 * P0 - 2 * q * J2_cm - Q2 * Q * (R + M_tot)
    M1_cal = J1_cm * C1 + q * Q1**2 * H1p
    M2_cal = J2_cm * C2 + q * Q2**2 * H2p
    # Cabrera-Munguia Eq. (24) & (25):
    Om1_cm = q * A1 / (P0 * P1) + J1_cm * P0**3 * P1 * R**2 * (R**2 - Delta) / (P1**2 * N1**2 + P0**2 * (R**2 - Delta)**2 * M1_cal**2)
    Om2_cm = q * A2 / (P0 * P2) + J2_cm * P0**3 * P2 * R**2 * (R**2 - Delta) / (P2**2 * N2**2 + P0**2 * (R**2 - Delta)**2 * M2_cal**2)
    F0 = ((M2 * Q1 - M1 * Q2) / (R + M_tot)) * (1.0 - q**2 / P0**2)
    N0_cm = ((M1 * M2 * P0**2 - q**2 * Q1**2 * Q2**2) * ((R + M_tot)**2 - q**2)
             - (Q1 - F0) * (Q2 + F0) * P0**3
             + q**2 * ((M1 * Q2 - M2 * Q1)**2 * P0
                       + Q1 * Q2 * (2 * (R**2 + M_tot * R + q**2) * P0 + (P0 + Q1 * Q2) * Q**2)))
    F_cm = N0_cm / (P0**3 * (R**2 - M_tot**2 + Q**2 + q**2))

    Om_pred = H_par @ j_vec
    mu_pred = 0.5 * j_vec @ dH_par @ j_vec
    err_Om_cm = np.linalg.norm(np.array([Om1_cm, Om2_cm]) / eps_cm - Om_pred)
    err_F_cm = abs(F_cm / eps_cm**2 - mu_pred)
    err_adm_cm = abs((u1 + u2) - 0.5 * j_vec @ (H_par - R * dH_par) @ j_vec)

    # Pure dyonic non-spinning case (J1=J2=0, P1=-P2=1): induced Omega_i != 0!
    v_dyon = np.array([0.0, 0.0, 1.0])
    resp_dyon = M3 @ v_dyon
    O1_pred = Q * (R + Q1) / (Q1 * ((R + Q)**3 + Q1 * Q2 * R))
    O2_pred = Q * (R + Q2) / (Q2 * ((R + Q)**3 + Q1 * Q2 * R))
    assert abs(resp_dyon[0] - O1_pred) < 1e-15 and abs(resp_dyon[1] - O2_pred) < 1e-15
    print(f"4c. Cross-check vs Cabrera-Munguia (2110.04879, eps=1e-3):")
    print(f"    |Omega_CM/eps - H_par J|={err_Om_cm:.3e}, |F_CM/eps^2 - mu|={err_F_cm:.3e}, |dM_ADM - pred|={err_adm_cm:.3e}")
    print(f"    Non-spinning dyon (J1=J2=0, P1=-P2=1) induced Omega : "
          f"Omega_1={resp_dyon[0]:.8f}, Omega_2={resp_dyon[1]:.8f} (> 0)")
    assert err_Om_cm < 1e-5 and err_F_cm < 1e-5 and err_adm_cm < 1e-5

    # 4d. Full 3D non-axisymmetric tilted-spin + dyonic stress-tensor force & transverse torque check!
    d1 = np.array([0.9, -0.4, 1.1])
    d2 = np.array([-0.5, 0.7, 0.6])
    Pt = 0.4
    p1 = np.array([0.0, 0.0, R / 2.0])
    p2 = np.array([0.0, 0.0, -R / 2.0])
    G1_tot = ((R + Q)**3 - 2 * Q1 * Q2 * Q) / R**3
    G1_n = 2.0 * (1.0 + Q / R)
    alpha = (G1_n * Pt + 2.0 * (Q2 * d1[2] + Q1 * d2[2]) / R**2) / G1_tot
    nu = (1.0 + 1.5 * Q / R) * alpha - Pt
    Psi1 = 0.5 * (1.0 + Q / R) / Q1 * alpha
    Psi2 = -0.5 * (1.0 + Q / R) / Q2 * alpha
    c1 = np.dot(d1, d1) / (2 * Q1**3) + 0.5 * Q1 * Psi1**2
    c2 = np.dot(d2, d2) / (2 * Q2**3) + 0.5 * Q2 * Psi2**2

    h1, h2 = 1.0 + Q2 / R, 1.0 + Q1 / R
    J1z = h1 * d1[2] - 0.5 * Q1**2 * Q / R**2 * alpha
    J2z = h2 * d2[2] - 0.5 * Q2**2 * Q / R**2 * alpha
    J1p, J2p = h1 * d1[:2], h2 * d2[:2]

    # Exact analytical prediction F_pred = grad_{p1} E^{(2)}:
    dM3 = M3 @ dMinv_neg @ M3
    v_par = np.array([J1z, J2z, Pt])
    dE_dR = (0.5 * v_par @ dM3 @ v_par
             + 0.5 * (np.dot(J1p, J1p) * Q2 / (Q1**3 * (R + Q2)**2)
                      + np.dot(J2p, J2p) * Q1 / (Q2**3 * (R + Q1)**2)))
    w_vec = np.array([1.0 / (Q1 * (R + Q2)), 1.0 / (Q2 * (R + Q1)), (R + Q) / (Q1 * Q2)])
    coeff = Q1 * Q2 * Q * (R + Q1) * (R + Q2) / ((R + Q) * ((R + Q)**3 + Q1 * Q2 * R))
    F_perp_pred = (coeff / R) * (w_vec[0] * J1z + w_vec[1] * J2z + w_vec[2] * Pt) * (w_vec[0] * J1p + w_vec[1] * J2p)
    F_pred = np.array([F_perp_pred[0], F_perp_pred[1], dE_dR])

    def eval_fields_grads(x):
        r1v, r2v = x - p1, x - p2
        r1, r2 = np.linalg.norm(r1v), np.linalg.norm(r2v)
        n1, n2 = r1v / r1, r2v / r2
        H = 1.0 + Q1 / r1 + Q2 / r2
        gH = -Q1 * n1 / r1**2 - Q2 * n2 / r2**2
        gH1 = -Q1 * n1 / r1**2
        Y = alpha * (1.0 / r1 - 1.0 / r2)
        gY = alpha * (-n1 / r1**2 + n2 / r2**2)

        def get_Z(y):
            rv1, rv2 = y - p1, y - p2
            rr1, rr2 = np.linalg.norm(rv1), np.linalg.norm(rv2)
            Hy = 1.0 + Q1 / rr1 + Q2 / rr2
            Yy = alpha * (1.0 / rr1 - 1.0 / rr2)
            G12 = 0.25 / R**2 * (R**2 / (rr1**2 * rr2) - 3 * rr2 / rr1**2 + 3 / rr2)
            G21 = 0.25 / R**2 * (R**2 / (rr2**2 * rr1) - 3 * rr1 / rr2**2 + 3 / rr1)
            return (0.5 * (Hy - 1) * Yy - alpha * Q1 * Q * G12 + alpha * Q2 * Q * G21
                    + nu * (1.0 / rr1 - 1.0 / rr2) + np.dot(d1, rv1) / rr1**3 + np.dot(d2, rv2) / rr2**3)

        Z = get_Z(x)
        hh = 1e-6 * min(r1, r2)
        gZ = np.array([(get_Z(x + hh * np.eye(3)[k]) - get_Z(x - hh * np.eye(3)[k])) / (2 * hh) for k in range(3)])
        u = (H * gY - Y * gH) / H**2
        gZH = (H * gZ - Z * gH) / H**2
        rho_W = H * np.dot(u, gZH) - 0.5 * H**3 * np.dot(u, u)
        T2u = (0.5 * H**4 * (np.outer(u, u) - 0.5 * np.eye(3) * np.dot(u, u))
               - H**2 * (np.outer(u, gZH) + np.outer(gZH, u) - np.eye(3) * np.dot(u, gZH)))
        return T2u, gH1, rho_W

    # 4 azimuthal points are exact for m=0,1 modes; Richardson extrapolate delta/R = 0.04 and 0.02
    phis4 = np.array([0.0, 0.5 * np.pi, np.pi, 1.5 * np.pi])
    w_ph4 = 0.5 * np.pi
    mu_s, w_mus = np.polynomial.legendre.leggauss(14)
    t_gl, w_gl = np.polynomial.legendre.leggauss(20)
    mu_gl, w_mu = np.polynomial.legendre.leggauss(10)

    def eval_F_at_delta(delta_frac):
        delta = delta_frac * R
        F_surf = np.zeros(3)
        for m, wm in zip(mu_s, w_mus):
            st = np.sqrt(1 - m**2)
            for ph in phis4:
                n = np.array([st * np.cos(ph), st * np.sin(ph), m])
                T2u, _, _ = eval_fields_grads(p1 + delta * n)
                F_surf += (T2u @ n) * delta**2 * wm * w_ph4
        F_vol = np.zeros(3)
        for rsign, pc in [(+1, p1), (-1, p2)]:
            for m0, wm0 in zip(mu_gl, w_mu):
                m = rsign * 0.5 * (m0 + 1.0)
                wm = 0.5 * wm0
                st = np.sqrt(max(0.0, 1.0 - m**2))
                lr = np.log(R / delta)
                for t, wt in zip(t_gl, w_gl):
                    rr = delta * np.exp(0.5 * (t + 1.0) * lr)
                    dr = rr * 0.5 * lr * wt
                    for ph in phis4:
                        n = np.array([st * np.cos(ph), st * np.sin(ph), m])
                        _, gH1, rhoW = eval_fields_grads(pc + rr * n)
                        F_vol += 2.0 * gH1 * rhoW * (rr**2 * dr * wm * w_ph4)
                for t, wt in zip(t_gl, w_gl):
                    s = 0.5 * (t + 1.0)
                    rr = R / s
                    dr = (R / s**2) * 0.5 * wt
                    for ph in phis4:
                        n = np.array([st * np.cos(ph), st * np.sin(ph), m])
                        _, gH1, rhoW = eval_fields_grads(pc + rr * n)
                        F_vol += 2.0 * gH1 * rhoW * (rr**2 * dr * wm * w_ph4)
            for m0, wm0 in zip(mu_gl, w_mu):
                m = -rsign * 0.5 * (m0 + 1.0)
                wm = 0.5 * wm0
                st = np.sqrt(max(0.0, 1.0 - m**2))
                r_max = (0.5 * R) / abs(m)
                r_mid = min(R, r_max)
                lr = np.log(r_mid / delta)
                for t, wt in zip(t_gl, w_gl):
                    rr = delta * np.exp(0.5 * (t + 1.0) * lr)
                    dr = rr * 0.5 * lr * wt
                    for ph in phis4:
                        n = np.array([st * np.cos(ph), st * np.sin(ph), m])
                        _, gH1, rhoW = eval_fields_grads(pc + rr * n)
                        F_vol += 2.0 * gH1 * rhoW * (rr**2 * dr * wm * w_ph4)
                if r_max > r_mid:
                    s_min = R / r_max
                    for t, wt in zip(t_gl, w_gl):
                        s = s_min + 0.5 * (t + 1.0) * (1.0 - s_min)
                        rr = R / s
                        dr = (R / s**2) * 0.5 * (1.0 - s_min) * wt
                        for ph in phis4:
                            n = np.array([st * np.cos(ph), st * np.sin(ph), m])
                            _, gH1, rhoW = eval_fields_grads(pc + rr * n)
                            F_vol += 2.0 * gH1 * rhoW * (rr**2 * dr * wm * w_ph4)
        F_bare = np.array([0.0, 0.0, 8 * np.pi * (Q2 * c1 + Q1 * c2) / R**2])
        return (F_bare + F_surf + F_vol) / (8 * np.pi)

    F_04 = eval_F_at_delta(0.04)
    F_02 = eval_F_at_delta(0.02)
    F_rich = 2.0 * F_02 - F_04  # O(delta) Richardson extrapolation
    err_F_rich = np.linalg.norm(F_rich - F_pred)
    print(f"4d. 3D tilted-spin + dyonic force & transverse torque (N=2):")
    print(f"    F(delta=0.04R) = {np.round(F_04, 6)}")
    print(f"    F(delta=0.02R) = {np.round(F_02, 6)}")
    print(f"    F(Richardson)  = {np.round(F_rich, 6)}")
    print(f"    F(exact gradE) = {np.round(F_pred, 6)}  (err = {err_F_rich:.3e})")
    assert err_F_rich < 5e-4


# ==============================================================================
# TEST 5: Theorem 5 — Exact Closed-Form Collinear N=3 6x6 Dyonic+Rotating Hessian
#                     & Telescoping Legendre Evaluation of U_{i;km}(p_a)
# ==============================================================================
def verify_theorem_5():
    header("TEST 5 (Theorem 5): Exact Closed-Form Collinear N=3 6x6 Dyonic+Rotating Hessian")

    # 5a. Verify telescoping Legendre formulas for U_{i;km}(p_k)
    max_leg_err = 0.0
    for a_d, b_d, s in [(1.5, 4.0, +1), (4.0, 1.5, +1), (1.5, 2.5, -1), (2.5, 1.5, -1)]:
        S = 0.0
        c, d = min(a_d, b_d), max(a_d, b_d)
        rr = c / d
        for l in range(120):
            if a_d < b_d:
                tA = (l / (2 * l - 1) if l >= 1 else 0.0) * (rr**l) / (a_d**2 * b_d)
                tC = 0.5 * l * (rr**l) * (1.0 / (a_d**2 * b_d) - 1.0 / b_d**3)
                tB = -(l + 1) / (2 * l + 3) * (rr**l) / b_d**3
            else:
                tA = (l / (2 * l - 1) if l >= 1 else 0.0) * (rr**l) / (b_d**2 * a_d)
                tC = -0.5 * (l + 1) * (rr**l) * (1.0 / (b_d**2 * a_d) - 1.0 / a_d**3)
                tB = -(l + 1) / (2 * l + 3) * (rr**l) / a_d**3
            S += -3.0 * (s**l / (2 * l + 1)) * (tA + tC + tB)
        s_ikm = -1.0 if (a_d < b_d and s > 0) else +1.0
        pred = 1.5 * s_ikm / (a_d * b_d**2)
        max_leg_err = max(max_leg_err, abs(S - pred))
    print(f"5a. Telescoping Legendre proof U_{{i;km}}(p_k) max error  : {max_leg_err:.3e}")
    assert max_leg_err < 1e-14

    # 5b. Exact closed-form rational 6x6 inverse response matrix M_6^{-1}(L_2, L_3; Q_1, Q_2, Q_3)
    def build_N_collinear_M_inv_exact(zs, Qs):
        zs = np.array(zs, dtype=float)
        Qs = np.array(Qs, dtype=float)
        N = len(Qs)
        R = np.zeros((N, N))
        sgn = np.zeros((N, N))
        for i in range(N):
            for j in range(N):
                if i != j:
                    R[i, j] = abs(zs[i] - zs[j])
                    sgn[i, j] = 1.0 if zs[i] > zs[j] else -1.0
        h = np.array([1.0 + sum(Qs[k] / R[a, k] for k in range(N) if k != a) for a in range(N)])
        A_Psi = np.zeros((N, N))
        for a in range(N):
            A_Psi[a, a] = h[a] / (2.0 * Qs[a])
            for j in range(N):
                if j != a:
                    A_Psi[a, j] = -0.5 / R[a, j]
        C_Ja = np.zeros((N, N))
        G_d = np.zeros((N, N))
        for a in range(N):
            for i in range(N):
                if i != a:
                    C_Ja[a, a] += -0.5 * Qs[a]**2 * Qs[i] * sgn[a, i] / R[a, i]**2
                    C_Ja[a, i] += +0.5 * Qs[a]**3 * sgn[a, i] / R[a, i]**2
                    G_d[a, a] += -2.0 * Qs[i] * sgn[a, i] / R[a, i]**2
                    G_d[a, i] += -2.0 * Qs[a] * sgn[a, i] / R[a, i]**2
        G_nu = 4.0 * np.diag(Qs) @ A_Psi
        Zm1 = np.zeros((N, N))
        for a in range(N):
            Zm1[a, a] += 0.5 * (h[a] - 1.0)
            for i in range(N):
                if i != a:
                    Zm1[a, i] += 0.5 * Qs[a] / R[a, i]
                    Zm1[a, a] += +Qs[i]**2 / R[i, a]**2
                    Zm1[a, i] += -Qs[i] * Qs[a] / R[i, a]**2
            for k in range(N):
                if k == a:
                    continue
                for m in range(k + 1, N):
                    if m == a:
                        continue
                    Zm1[a, a] += 0.5 * Qs[k] * Qs[m] / (R[a, k] * R[a, m])
            for i in range(N):
                if i == a:
                    continue
                for m in range(N):
                    if m == a or m == i:
                        continue
                    Zm1[a, i] += 0.5 * Qs[a] * Qs[m] / (R[a, i] * R[a, m])
        W_alpha = (2.0 * np.diag(Qs * h) @ A_Psi) - Zm1
        Z0 = np.zeros((N, N))
        for a in range(N):
            for j in range(N):
                if j != a:
                    Z0[a, j] += 0.5 * (h[a] - 1.0) / R[a, j]
            for k in range(N):
                for i in range(N):
                    if k == i:
                        continue
                    if k == a:
                        val = 0.5 / R[a, i]**3
                    elif i == a:
                        val = 0.0
                    else:
                        Rki, rk, ri = R[k, i], R[a, k], R[a, i]
                        val = 0.25 / Rki**2 * (Rki**2 / (rk**2 * ri) - 3.0 * ri / rk**2 + 3.0 / ri)
                    Z0[a, i] += Qs[k]**2 * val
                    Z0[a, k] -= Qs[k] * Qs[i] * val
            for j in range(N):
                for k in range(N):
                    if k == j:
                        continue
                    for m in range(k + 1, N):
                        if m == j:
                            continue
                        s_jkm = sgn[k, j] * sgn[m, j]
                        if a == j:
                            U_val = 3.0 * s_jkm / (R[j, k] * R[j, m] * R[k, m])
                        elif a == k:
                            U_val = 1.5 * s_jkm / (R[j, k] * R[k, m]**2)
                        elif a == m:
                            U_val = 1.5 * s_jkm / (R[j, m] * R[k, m]**2)
                        else:
                            U_val = 0.0
                        Z0[a, j] += Qs[k] * Qs[m] * U_val
        G_alpha = -(2.0 * np.diag(Qs * h**2) @ A_Psi) + 2.0 * np.diag(h) @ Zm1 - 2.0 * np.diag(Qs) @ Z0
        G_tot_alpha = G_alpha + G_nu @ W_alpha
        A_Psi_inv = np.linalg.inv(A_Psi)
        return np.block([
            [np.diag(Qs**3 * h), C_Ja @ A_Psi_inv],
            [np.linalg.solve(G_nu, G_d @ np.diag(Qs**3)), np.linalg.solve(G_nu, G_tot_alpha @ A_Psi_inv)]
        ])

    zs3 = [0.0, 1.5, 4.0]
    Qs3 = [1.0, 1.7, 2.3]
    M6_inv = build_N_collinear_M_inv_exact(zs3, Qs3)
    M6 = np.linalg.inv(M6_inv)
    M6_iso = np.diag([1.0 / q**3 for q in Qs3] + [1.0 / q for q in Qs3])
    dual_v = np.array([0.0, 0.0, 0.0] + Qs3)

    sym_err = np.max(np.abs(M6_inv - M6_inv.T))
    dual_err = np.linalg.norm((M6_iso - M6) @ dual_v)
    eps = 1e-6
    dM_dL2 = (np.linalg.inv(build_N_collinear_M_inv_exact([0.0, 1.5 + eps, 4.0 + eps], Qs3))
              - np.linalg.inv(build_N_collinear_M_inv_exact([0.0, 1.5 - eps, 4.0 - eps], Qs3))) / (2 * eps)
    dM_dL3 = (np.linalg.inv(build_N_collinear_M_inv_exact([0.0, 1.5, 4.0 + eps], Qs3))
              - np.linalg.inv(build_N_collinear_M_inv_exact([0.0, 1.5, 4.0 - eps], Qs3))) / (2 * eps)
    M6_ADM = M6 - (1.5 * dM_dL2 + 2.5 * dM_dL3)

    eigs_M6 = np.linalg.eigvalsh(M6)
    eigs_dL2 = np.linalg.eigvalsh(dM_dL2)
    eigs_dL3 = np.linalg.eigvalsh(dM_dL3)
    eigs_iso = np.linalg.eigvalsh(M6_iso - M6)
    eigs_ADM = np.linalg.eigvalsh(M6_ADM)

    print(f"5b. N=3 collinear (z={zs3}, Q={Qs3}):")
    print(f"    6x6 symmetry error |M_6^-1 - (M_6^-1)^T|            : {sym_err:.3e}")
    print(f"    Duality eigenvector error |(M_iso - M_6)(0,Q)|      : {dual_err:.3e}")
    print(f"    eigs(M_6)        = {np.round(eigs_M6, 7)}")
    print(f"    eigs(dM_6/dL_2)  = {np.round(eigs_dL2, 7)}")
    print(f"    eigs(dM_6/dL_3)  = {np.round(eigs_dL3, 7)}")
    print(f"    eigs(M_iso - M_6)= {np.round(eigs_iso, 7)}")
    print(f"    eigs(M_6,ADM)    = {np.round(eigs_ADM, 7)}")
    assert sym_err < 1e-13 and dual_err < 1e-13
    assert eigs_M6[0] > 0 and eigs_ADM[0] > 0
    assert abs(eigs_dL2[0]) < 1e-8 and eigs_dL2[1] > 0
    assert abs(eigs_dL3[0]) < 1e-8 and eigs_dL3[1] > 0
    assert abs(eigs_iso[0]) < 1e-12 and eigs_iso[1] > 0

    # 5c. Triple-merger limit (L -> 0) and pairwise cluster limit (L_2 -> 0, L_3 = 3)
    Qtot = sum(Qs3)
    M_merge = np.linalg.inv(build_N_collinear_M_inv_exact([0.0, 1e-4, 3e-4], Qs3))
    v_J = np.array([1.0, 1.0, 1.0, -(Qs3[1] + Qs3[2]), -(Qs3[2] - Qs3[0]), (Qs3[0] + Qs3[1])])
    v_P = np.array([0.0, 0.0, 0.0, 1.0, 1.0, 1.0])
    M_merge_pred = np.outer(v_J, v_J) / Qtot**3 + np.outer(v_P, v_P) / Qtot
    err_merge = np.max(np.abs(M_merge - M_merge_pred))

    M_cl = np.linalg.inv(build_N_collinear_M_inv_exact([0.0, 1e-3, 3.0], Qs3))
    M2_ref = np.linalg.inv(build_N_collinear_M_inv_exact([0.0, 3.0], [Qs3[0] + Qs3[1], Qs3[2]]))
    Proj = np.array([
        [1.0, 1.0, 0.0, -Qs3[1], +Qs3[0], 0.0],
        [0.0, 0.0, 1.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, 1.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
    ])
    err_cluster = np.max(np.abs(M_cl - Proj.T @ M2_ref @ Proj))
    print(f"5c. Triple-merger limit (L~1e-4) max error              : {err_merge:.3e}")
    print(f"    Pairwise cluster limit (L_2=1e-3, L_3=3) max error  : {err_cluster:.3e}")
    assert err_merge < 1e-4 and err_cluster < 1e-3

    # 5d. 200-point random sweep of collinear N=3 configurations
    rng = np.random.default_rng(5845)
    min_eig_dL = 1e99
    min_eig_iso_3 = 1e99
    max_sym_3 = 0.0
    for _ in range(200):
        Q_r = 10.0**rng.uniform(-0.5, 0.5, 3)
        L_r = 10.0**rng.uniform(-0.5, 0.5, 2)
        z_r = [0.0, L_r[0], L_r[0] + L_r[1]]
        Mi = build_N_collinear_M_inv_exact(z_r, Q_r)
        max_sym_3 = max(max_sym_3, np.max(np.abs(Mi - Mi.T)))
        M_r = np.linalg.inv(Mi)
        M_i = np.diag([1.0 / q**3 for q in Q_r] + [1.0 / q for q in Q_r])
        min_eig_iso_3 = min(min_eig_iso_3, np.linalg.eigvalsh(M_i - M_r)[1])
        e_l = 1e-5 * min(L_r)
        for j in (1, 2):
            zp, zm = list(z_r), list(z_r)
            for k in range(j, 3):
                zp[k] += e_l
                zm[k] -= e_l
            dM = (np.linalg.inv(build_N_collinear_M_inv_exact(zp, Q_r))
                  - np.linalg.inv(build_N_collinear_M_inv_exact(zm, Q_r))) / (2 * e_l)
            min_eig_dL = min(min_eig_dL, np.linalg.eigvalsh(dM)[1])
    print(f"5d. 200 random N=3 sweep: max sym err={max_sym_3:.3e}, "
          f"min 2nd eig(dM/dL_j)={min_eig_dL:.3e}, min 2nd eig(M_iso-M)={min_eig_iso_3:.3e}")
    assert max_sym_3 < 1e-11 and min_eig_dL > 0 and min_eig_iso_3 > 0


def main():
    t0 = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    verify_theorem_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
