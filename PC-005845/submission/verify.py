#!/usr/bin/env python3
"""
Verification suite for PC-005845 (revision round 2 for issue #11952):
Existence of rotating charged multi-black-hole equilibria in four-dimensional electrovacuum.

Uses Python standard library, numpy, and scipy only; no network access.
Verifies all analytical identities, closed-form formulas for the linearized variational
response matrices M (and M_4N), algebraic positivity proofs, Hypothesis (H_KN) consistency
checks, and 3D/2D field equations underlying Theorems 1-5 in SOLUTION.md.
"""

from fractions import Fraction
import sys
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import root


def header(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ==============================================================================
# TEST 1: Theorem 1 — Self-Contained Derivation from (A1a) & Lifted Axis PDEs
# ==============================================================================
def verify_theorem_1():
    header("TEST 1 (Theorem 1): Self-Contained (A1a) -> (A1b) Identities & Lifted Axis PDEs")

    # 1a. Lifted R^3 -> R^5 -> R^7 PDEs on exact dyonic Kerr-Newman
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

    # 1b. Self-contained Step 1.1-1.4 identities on 100 generic 2-jets of arXiv:2609.11140 Eq. (2.1):
    #     subharmonicity of ln(sigma_0), sigma_c, W; exact divergence identity; sharp eigenvalues
    rng = np.random.default_rng(2026)
    min_lap_h = min_lap_sc = min_lap_W = 1e99
    max_div_err = 0.0
    for _ in range(100):
        rho0 = rng.uniform(0.3, 2.0)
        U0 = rng.uniform(-1.5, 1.5)
        v0, chi0, psi0 = rng.normal(size=3)
        Ur0, Uz0 = rng.normal(size=2)
        vr0, vz0 = rng.normal(size=2)
        chir0, chiz0 = rng.normal(size=2)
        psir0, psiz0 = rng.normal(size=2)
        e2u = np.exp(2 * U0) / rho0**2
        e4u = e2u**2
        ur0, uz0 = Ur0 - 1.0 / rho0, Uz0
        Thr0 = vr0 - psi0 * chir0 + chi0 * psir0
        Thz0 = vz0 - psi0 * chiz0 + chi0 * psiz0
        lap3_U = 2 * e4u * (Thr0**2 + Thz0**2) + e2u * (chir0**2 + chiz0**2 + psir0**2 + psiz0**2)
        lap3_chi = 2 * e2u * (Thr0 * psir0 + Thz0 * psiz0) - 2 * (ur0 * chir0 + uz0 * chiz0)
        lap3_psi = -2 * e2u * (Thr0 * chir0 + Thz0 * chiz0) - 2 * (ur0 * psir0 + uz0 * psiz0)
        lap3_v = psi0 * lap3_chi - chi0 * lap3_psi - 4 * (ur0 * Thr0 + uz0 * Thz0)

        def split2(lap3, fr):
            fzz = rng.normal()
            return lap3 - fr / rho0 - fzz, rng.normal(), fzz

        Urr0, Urz0, Uzz0 = split2(lap3_U, Ur0)
        vrr0, vrz0, vzz0 = split2(lap3_v, vr0)
        chrr0, chrz0, chzz0 = split2(lap3_chi, chir0)
        psrr0, psrz0, pszz0 = split2(lap3_psi, psir0)

        def eval_jet(dr, dz):
            r = rho0 + dr
            Uv = U0 + Ur0 * dr + Uz0 * dz + 0.5 * (Urr0 * dr**2 + 2 * Urz0 * dr * dz + Uzz0 * dz**2)
            vv = v0 + vr0 * dr + vz0 * dz + 0.5 * (vrr0 * dr**2 + 2 * vrz0 * dr * dz + vzz0 * dz**2)
            ch = chi0 + chir0 * dr + chiz0 * dz + 0.5 * (chrr0 * dr**2 + 2 * chrz0 * dr * dz + chzz0 * dz**2)
            ps = psi0 + psir0 * dr + psiz0 * dz + 0.5 * (psrr0 * dr**2 + 2 * psrz0 * dr * dz + pszz0 * dz**2)
            sc0 = np.sqrt((np.cosh(Uv) + 0.5 * np.exp(Uv) * (ch**2 + ps**2) / r**2)**2
                          + np.exp(2 * Uv) * vv**2 / r**4)
            sc1 = np.sqrt((np.cosh(Uv - 1.2) + 0.5 * np.exp(Uv + 1.2) * (ch**2 + ps**2) / r**2)**2
                          + np.exp(2 * (Uv + 1.2)) * vv**2 / r**4)
            Wv = np.sqrt((np.exp(-Uv) + np.exp(Uv) * (ch**2 + ps**2) / r**2)**2
                         + 4 * np.exp(2 * Uv) * vv**2 / r**4)
            # Vector field for exact divergence identity: J = 2 e^{4u} v Theta + e^{2u} (chi grad chi + psi grad psi)
            dvr = vr0 + vrr0 * dr + vrz0 * dz
            dvz = vz0 + vrz0 * dr + vzz0 * dz
            dcr = chir0 + chrr0 * dr + chrz0 * dz
            dcz = chiz0 + chrz0 * dr + chzz0 * dz
            dpr = psir0 + psrr0 * dr + psrz0 * dz
            dpz = psiz0 + psrz0 * dr + pszz0 * dz
            e2 = np.exp(2 * Uv) / r**2
            e4 = e2**2
            Jr = 2 * e4 * vv * (dvr - ps * dcr + ch * dpr) + e2 * (ch * dcr + ps * dpr)
            Jz = 2 * e4 * vv * (dvz - ps * dcz + ch * dpz) + e2 * (ch * dcz + ps * dpz)
            return np.array([np.log(sc0), sc1, Wv, r * Jr, Jz])

        ej = 1e-5
        f0 = eval_jet(0.0, 0.0)
        fpr, fmr = eval_jet(ej, 0.0), eval_jet(-ej, 0.0)
        fpz, fmz = eval_jet(0.0, ej), eval_jet(0.0, -ej)
        lap3 = (fpr[:3] - 2 * f0[:3] + fmr[:3]) / ej**2 + (fpr[:3] - fmr[:3]) / (2 * ej * rho0) + (fpz[:3] - 2 * f0[:3] + fmz[:3]) / ej**2
        min_lap_h = min(min_lap_h, lap3[0])
        min_lap_sc = min(min_lap_sc, lap3[1])
        min_lap_W = min(min_lap_W, lap3[2])
        ec = 1e-30
        divJ = np.imag(eval_jet(1j * ec, 0.0)[3]) / (ec * rho0) + np.imag(eval_jet(0.0, 1j * ec)[4]) / ec
        max_div_err = max(max_div_err, abs(divJ - lap3_U) / max(1.0, abs(lap3_U)))

    # Sharp spherical Hardy-Poincare identities:
    #   int_0^pi ((f')^2 - 2 f^2)/sin(th) dth = int_0^pi sin^3(th) ((f/sin^2 th)')^2 dth
    #   int_0^pi ((g')^2 - 4 g^2)/sin^3(th) dth = int_0^pi sin^5(th) ((g/sin^4 th)')^2 dth
    f_chi = lambda th: np.sin(th)**2 * (1.0 + 0.7 * np.cos(th) - 0.3 * np.sin(th)**2)
    fp_chi = lambda th: (2 * np.sin(th) * np.cos(th) * (1.0 + 0.7 * np.cos(th) - 0.3 * np.sin(th)**2)
                         + np.sin(th)**2 * (-0.7 * np.sin(th) - 0.6 * np.sin(th) * np.cos(th)))
    q_chi = lambda th: -0.7 * np.sin(th) - 0.6 * np.sin(th) * np.cos(th)
    lhs_e2, _ = quad(lambda th: (fp_chi(th)**2 - 2 * f_chi(th)**2) / np.sin(th), 0.0, np.pi)
    rhs_e2, _ = quad(lambda th: np.sin(th)**3 * q_chi(th)**2, 0.0, np.pi)

    g_v = lambda th: np.sin(th)**4 * (0.8 - 0.5 * np.cos(th) + 0.4 * np.cos(th)**2)
    gp_v = lambda th: (4 * np.sin(th)**3 * np.cos(th) * (0.8 - 0.5 * np.cos(th) + 0.4 * np.cos(th)**2)
                       + np.sin(th)**4 * (0.5 * np.sin(th) - 0.8 * np.cos(th) * np.sin(th)))
    q_v = lambda th: 0.5 * np.sin(th) - 0.8 * np.cos(th) * np.sin(th)
    lhs_e4, _ = quad(lambda th: (gp_v(th)**2 - 4 * g_v(th)**2) / np.sin(th)**3, 0.0, np.pi)
    rhs_e4, _ = quad(lambda th: np.sin(th)**5 * q_v(th)**2, 0.0, np.pi)

    print(f"1a. Dyonic KN (Q={Q}, P={P}, a={a}) at (rho={rho}, z={z}):")
    print(f"    R^3 PDE for U residual          : {err_U:.3e}")
    print(f"    R^5 PDE for H=chi/rho^2 residual: {err_H:.3e}")
    print(f"    R^5 PDE for K=psi/rho^2 residual: {err_K:.3e}")
    print(f"    R^7 PDE for G=v/rho^4 residual  : {err_G:.3e}")
    print(f"    Theta_rho = 2 rho^3 c residual  : {err_c:.3e}")
    print(f"    Theta_z   = rho^4 d   residual  : {err_d:.3e}")
    print(f"1b. Self-contained (A1a) -> C^{{1,gamma}} identities (100 random Eq. (2.1) 2-jets):")
    print(f"    min Delta_3(ln sigma_0)={min_lap_h:.3e}, min Delta_3(sigma_1.2)={min_lap_sc:.3e}, min Delta_3(W)={min_lap_W:.3e}")
    print(f"    Exact divergence identity div(2e^4u v Th + e^2u(chi dchi + psi dpsi)) = f_U rel err: {max_div_err:.3e}")
    print(f"    Sharp spherical eigenvalue identities err: lambda_1^(chi)=2 ({abs(lhs_e2-rhs_e2):.3e}), lambda_1^(v)=4 ({abs(lhs_e4-rhs_e4):.3e})")
    assert err_U < 1e-4 and err_H < 1e-4 and err_K < 1e-4 and err_G < 2e-4
    assert err_c < 1e-6 and err_d < 1e-6
    assert min_lap_h >= 0 and min_lap_sc >= 0 and min_lap_W >= 0
    assert max_div_err < 1e-6 and abs(lhs_e2 - rhs_e2) < 1e-13 and abs(lhs_e4 - rhs_e4) < 1e-13


# ==============================================================================
# TEST 2: Theorem 2 — 3D Decoupling, Maximal-Slice Variational & Superpotential
#                     Identities, Topological G^(1) Flux, and 3D Zero-NUT Virial
# ==============================================================================
def verify_theorem_2():
    header("TEST 2 (Theorem 2): 3D Decoupling, 3D Variational-to-Force Identity & Zero-NUT Virial")

    # 2a. Pairwise 3D Green's kernel identity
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

    # 2c. Topological vanishing of \oint_{S^2} G^{(1)}_{ab}[h] n^b dS = 0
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

    # 2e. Scalene 3D N=3 in Y=0, P_i=0 zero-NUT subspace (spins normal to xy-plane + mixed nondeg)
    pos = [np.array([0.0, 0.0, 0.0]), np.array([2.4, 0.0, 0.0]), np.array([0.8, 2.1, 0.0])]
    Qs = [1.0, 1.6, 2.2]
    ds = [np.array([0.0, 0.0, 0.9]), np.array([0.0, 0.0, -0.7]), np.array([0.0, 0.0, 1.3])]
    sigs = [0.0, 0.4, 0.0]
    cs = [np.dot(ds[i], ds[i]) / (2 * Qs[i]**3) + sigs[i]**2 / (2 * Qs[i]) for i in range(3)]

    def eval_T2_3D(x, step=1e-6):
        def HZW(y):
            Hv, Zv, H2h = 1.0, 0.0, 0.0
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

    x_pt = np.array([1.1, 0.9, 0.7])
    T2_full = eval_T2_3D(x_pt)
    gH = sum(-Qs[i] * (x_pt - pos[i]) / np.linalg.norm(x_pt - pos[i])**3 for i in range(3))
    gH2 = sum(+cs[i] * (x_pt - pos[i]) / np.linalg.norm(x_pt - pos[i])**3 for i in range(3))
    S2_harm = -2.0 * (np.outer(gH, gH2) + np.outer(gH2, gH))
    T2_harm = S2_harm - 0.5 * np.eye(3) * np.trace(S2_harm)
    err_cancel = np.max(np.abs(T2_full - T2_harm))

    F_num, F_pred = [], []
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

    # 2f. Exact unconstrained 3D maximal-slice equivalence identity + 3D ADM div(V)
    #     + 3D stress-Eshelby-superpotential identity T^(2) + Sigma[H] + E = div(B^{tot})
    rng = np.random.default_rng(2026)
    max_unconst_err = 0.0
    max_divV_3D_err = 0.0
    max_superpot_err = 0.0
    ej = 1e-6
    for _ in range(20):
        H0 = rng.uniform(1.2, 3.0)
        gH0 = rng.normal(size=3)
        A = rng.normal(size=(3, 3))
        HH = 0.5 * (A + A.T)
        HH -= np.trace(HH) / 3.0 * np.eye(3)
        b0 = rng.normal(size=3)
        Jb = rng.normal(size=(3, 3))
        Hb_u = rng.normal(size=(3, 3, 3))
        Hb_u = 0.5 * (Hb_u + np.swapaxes(Hb_u, 1, 2))
        gphi1 = rng.normal(size=3)

        # Unconstrained test (div(H^3 beta) != 0):
        def ef_u(x):
            Hv = H0 + np.dot(gH0, x) + 0.5 * x @ HH @ x
            bv = b0 + Jb @ x + 0.5 * np.einsum('ajk,j,k->a', Hb_u, x, x)
            gHx = gH0 + HH @ x
            db = Jb + np.einsum('bak,k->ba', Hb_u, x)
            divb = np.trace(db)
            Khat = 0.5 * Hv**4 * (db + db.T - (2.0 / 3.0) * np.eye(3) * divb)
            B = -Hv**2 * (gphi1 + np.cross(bv, gHx))
            curlb = np.array([db[2, 1] - db[1, 2], db[0, 2] - db[2, 0], db[1, 0] - db[0, 1]])
            V1 = -curlb - 4.0 / Hv * np.cross(gHx, bv)
            divH3b = Hv**3 * divb + 3 * Hv**2 * np.dot(gHx, bv)
            return Hv, bv, gHx, Khat, B, V1, divH3b

        divK = np.zeros(3)
        JV1 = np.zeros((3, 3))
        g_divH3b = np.zeros(3)
        for a_i in range(3):
            e = np.zeros(3)
            e[a_i] = ej
            fp, fm = ef_u(e), ef_u(-e)
            divK += (fp[3][:, a_i] - fm[3][:, a_i]) / (2 * ej)
            JV1[:, a_i] = (fp[5] - fm[5]) / (2 * ej)
            g_divH3b[a_i] = (fp[6] - fm[6]) / (2 * ej)
        curlV1 = np.array([JV1[2, 1] - JV1[1, 2], JV1[0, 2] - JV1[2, 0], JV1[1, 0] - JV1[0, 1]])
        Hv, bv, gHx, Khat, B, V1, divH3b = ef_u(np.zeros(3))
        lhs_u = divK + 2 * np.cross(gHx, B)
        rhs_u = (0.5 * Hv**4 * (curlV1 - 4 * Hv**(-2) * np.cross(gHx, gphi1))
                 + (2.0 / 3.0) * Hv * g_divH3b - (4.0 / 3.0) * divH3b * gHx)
        max_unconst_err = max(max_unconst_err, np.max(np.abs(lhs_u - rhs_u)))

        # On-shell constrained 3D jet (div(H^3 beta) = 0, div(B) = 0, div(Khat) + 2 gH x B = 0):
        Jb_c = Jb - (np.trace(Jb) + 3.0 * np.dot(gH0, b0) / H0) / 3.0 * np.eye(3)
        B0 = -H0**2 * (gphi1 + np.cross(b0, gH0))
        rhs_K = -2.0 * np.cross(gH0, B0)
        idx18 = [(a_i, j, k) for a_i in range(3) for j in range(3) for k in range(j, 3)]
        Mc = np.zeros((6, 18))
        rhsc = np.zeros(6)
        for k in range(3):
            rhsc[k] = -3.0 * ((np.dot(HH[k], b0) + np.dot(gH0, Jb_c[:, k])) / H0 - np.dot(gH0, b0) * gH0[k] / H0**2)
        S0 = Jb_c + Jb_c.T - (2.0 / 3.0) * np.eye(3) * np.trace(Jb_c)
        for a2 in range(3):
            rhsc[3 + a2] = rhs_K[a2] - 2.0 * H0**3 * np.dot(S0[a2], gH0)
        for col, (a_i, j, l) in enumerate(idx18):
            T = np.zeros((3, 3, 3))
            T[a_i, j, l] = 1.0
            T[a_i, l, j] = 1.0
            for k in range(3):
                Mc[k, col] = sum(T[ci, ci, k] for ci in range(3))
            for a2 in range(3):
                Mc[3 + a2, col] = 0.5 * H0**4 * (sum(T[bi, a2, bi] for bi in range(3))
                                                 + sum(T[a2, bi, bi] for bi in range(3))
                                                 - (2.0 / 3.0) * sum(T[ci, ci, a2] for ci in range(3)))
        v0 = rng.normal(size=18)
        v_sol = v0 + np.linalg.lstsq(Mc, rhsc - Mc @ v0, rcond=None)[0]
        Hb_c = np.zeros((3, 3, 3))
        for col, (a_i, j, l) in enumerate(idx18):
            Hb_c[a_i, j, l] = Hb_c[a_i, l, j] = v_sol[col]
        curlb0 = np.array([Jb_c[2, 1] - Jb_c[1, 2], Jb_c[0, 2] - Jb_c[2, 0], Jb_c[1, 0] - Jb_c[0, 1]])
        lap_p1 = -(2.0 / H0) * np.dot(gH0, gphi1 + np.cross(b0, gH0)) - np.dot(curlb0, gH0)
        Ap = rng.normal(size=(3, 3))
        Hphi = 0.5 * (Ap + Ap.T)
        Hphi += (lap_p1 - np.trace(Hphi)) / 3.0 * np.eye(3)
        phi10 = rng.normal()
        gW2 = rng.normal(size=3)

        def ef_c(x):
            Hv = H0 + np.dot(gH0, x) + 0.5 * x @ HH @ x
            bv = b0 + Jb_c @ x + 0.5 * np.einsum('ajk,j,k->a', Hb_c, x, x)
            p1 = phi10 + np.dot(gphi1, x) + 0.5 * x @ Hphi @ x
            gp = gphi1 + Hphi @ x
            gHx = gH0 + HH @ x
            db = Jb_c + np.einsum('bak,k->ba', Hb_c, x)
            divb = np.trace(db)
            Khat = 0.5 * Hv**4 * (db + db.T - (2.0 / 3.0) * np.eye(3) * divb)
            B = -Hv**2 * (gp + np.cross(bv, gHx))
            curlb = np.array([db[2, 1] - db[1, 2], db[0, 2] - db[2, 0], db[1, 0] - db[0, 1]])
            V1 = -curlb - 4.0 / Hv * np.cross(gHx, bv)
            gH3b2 = 3 * Hv**2 * np.dot(bv, bv) * gHx + 2 * Hv**3 * (db.T @ bv)
            return Hv, bv, p1, gp, gHx, db, Khat, B, V1, gH3b2

        def B_tot(x):
            Hv, bv, p1, gp, gHx, db, Khat, B, V1, _ = ef_c(x)
            I3 = np.eye(3)
            res = np.zeros((3, 3, 3))
            divb = np.trace(db)
            bdb = db @ bv
            Kb = Khat @ bv
            for a_i in range(3):
                for bi in range(3):
                    for ci in range(3):
                        res[a_i, bi, ci] = (
                            0.5 * Hv**4 * (bv[bi] * db[ci, a_i] - bv[ci] * db[bi, a_i])
                            + 0.5 * bv[a_i] * (Hv**4 * (db[ci, bi] - db[bi, ci]) + 4 * Hv**3 * (gHx[bi] * bv[ci] - gHx[ci] * bv[bi]))
                            - 0.5 * Hv**4 * (I3[a_i, bi] * (bdb[ci] - divb * bv[ci]) - I3[a_i, ci] * (bdb[bi] - divb * bv[bi]))
                            + 2 * p1 * (I3[a_i, ci] * B[bi] - I3[a_i, bi] * B[ci])
                            - (I3[a_i, ci] * Kb[bi] - I3[a_i, bi] * Kb[ci])
                        )
            return res

        div_H3b2 = 0.0
        div_bxB = 0.0
        div_Btot = np.zeros((3, 3))
        dKhat = np.zeros((3, 3, 3))
        dB = np.zeros((3, 3))
        for ci in range(3):
            e = np.zeros(3)
            e[ci] = ej
            fp, fm = ef_c(e), ef_c(-e)
            div_H3b2 += (fp[9][ci] - fm[9][ci]) / (2 * ej)
            div_bxB += (np.cross(fp[1], fp[7])[ci] - np.cross(fm[1], fm[7])[ci]) / (2 * ej)
            div_Btot += (B_tot(e)[:, :, ci] - B_tot(-e)[:, :, ci]) / (2 * ej)
            dKhat[ci] = (fp[6] - fm[6]) / (2 * ej)
            dB[ci] = (fp[7] - fm[7]) / (2 * ej)

        Hv, bv, p1, gp, gHx, db, Khat, B, V1, gH3b2 = ef_c(np.zeros(3))
        two_DW2 = 2 * Hv * (np.dot(gp, gp) - Hv * np.dot(V1, gp) - 0.5 * Hv**2 * np.dot(V1, V1))
        divV_target = 2 * Hv**(-5) * np.sum(Khat**2) + 2 * Hv**(-3) * np.dot(B, B)
        max_divV_3D_err = max(max_divV_3D_err, abs(two_DW2 + div_H3b2 + 2 * div_bxB - divV_target))

        T2 = (0.5 * Hv**4 * np.outer(V1, V1) - 2 * Hv**2 * np.outer(gp, gp)
              - 0.5 * np.eye(3) * (0.5 * Hv**4 * np.dot(V1, V1) - 2 * Hv**2 * np.dot(gp, gp))
              - 2 * (np.outer(gHx, gW2) + np.outer(gW2, gHx) - np.eye(3) * np.dot(gHx, gW2)))
        gWsc = 2 * gW2 + gH3b2
        U_v = 2 * np.cross(bv, B)
        Sig = np.outer(gHx, gWsc + U_v) + np.outer(gWsc, gHx) - np.eye(3) * np.dot(gHx, gWsc)
        E_ab = (np.eye(3) * (0.5 * Hv**(-4) * np.sum(Khat**2) + Hv**(-2) * np.dot(B, B))
                - np.einsum('d,adb->ab', bv, dKhat) + 2 * p1 * dB)
        max_superpot_err = max(max_superpot_err, np.max(np.abs(T2 + Sig + E_ab - div_Btot)))

    # 2g. Exact 3D horizon flux formula for J_i and P_i on dyonic KN
    Q_kn, P_kn = 1.3, 0.7
    d_kn = np.array([0.3, -0.4, 0.8])

    def eval_kn_3d(x):
        r = np.linalg.norm(x)
        Hv = 1.0 + Q_kn / r
        Zv = np.dot(d_kn, x) / r**3 + P_kn * Hv / r
        om = (2.0 / r**3 + Q_kn / r**4) * np.cross(d_kn, x)
        return Hv, Zv / Hv**2, -om / Hv**4

    delta_kn = 1e-2
    P_fl = 0.0
    J_fl = np.zeros(3)
    for m, wm in zip(mu_gl, w_mu):
        st = np.sqrt(1 - m**2)
        for ph in phis:
            n = np.array([st * np.cos(ph), st * np.sin(ph), m])
            x = delta_kn * n
            dS = delta_kn**2 * wm * w_ph
            hk = delta_kn * 1e-5
            Hv, p1, bv = eval_kn_3d(x)
            gHx, gp, db = np.zeros(3), np.zeros(3), np.zeros((3, 3))
            for a_i in range(3):
                e = np.zeros(3)
                e[a_i] = hk
                Hp, pp, bp = eval_kn_3d(x + e)
                Hm, pm, bm = eval_kn_3d(x - e)
                gHx[a_i] = (Hp - Hm) / (2 * hk)
                gp[a_i] = (pp - pm) / (2 * hk)
                db[:, a_i] = (bp - bm) / (2 * hk)
            Khat = 0.5 * Hv**4 * (db + db.T - (2.0 / 3.0) * np.eye(3) * np.trace(db))
            B = -Hv**2 * (gp + np.cross(bv, gHx))
            Bn = np.dot(B, n)
            P_fl += Bn * dS / (4 * np.pi)
            J_fl += (0.5 * np.cross(x, Khat @ n) + Q_kn * Bn * n) * dS / (4 * np.pi)
    err_P_fl = abs(P_fl - P_kn)
    err_J_fl = np.linalg.norm(J_fl - d_kn)

    print(f"2a. 3D Green's identity Delta G_ij residual             : {err_Gij:.3e}")
    print(f"2b. Non-perturbative 3D Ernst-Einstein |R_ab - S_ab|    : {err_3DE:.3e}")
    print(f"2c. Topological flux ||oint G^(1)[h] n dS||             : {err_G1:.3e}")
    print(f"2d. Hypothesis (H_KN) check on isolated non-ext KN err  : {err_ne:.3e}")
    print(f"2e. Scalene 3D N=3 (Y=0, P_i=0) pointwise cancel err    : {err_cancel:.3e}")
    print(f"    Max |F_i(surface integral) - F_i(exact)| (i=1,2,3)  : {max_F_err:.3e}")
    print(f"    3D Virial sum(p_i . F_i): num={virial_num:.10f}, exact={virial_pred:.10f} (> 0)")
    print(f"2f. 3D maximal-slice unconstrained identity (20 jets)   : {max_unconst_err:.3e}")
    print(f"    3D ADM divergence identity div(V_3D) (20 jets)      : {max_divV_3D_err:.3e}")
    print(f"    3D superpotential |T^(2)+Sigma[H]+E - div B^tot|    : {max_superpot_err:.3e}")
    print(f"2g. 3D horizon flux err on dyonic KN: |dP|={err_P_fl:.3e}, |dJ|={err_J_fl:.3e}")
    assert err_Gij < 1e-6 and err_3DE < 1e-7 and err_G1 < 1e-7 and err_ne < 1e-6
    assert err_cancel < 1e-9 and max_F_err < 1e-8 and abs(virial_num - virial_pred) < 1e-8 and virial_pred > 0
    assert max_unconst_err < 1e-6 and max_divV_3D_err < 1e-6 and max_superpot_err < 1e-6
    assert err_P_fl < 1e-8 and err_J_fl < 1e-7


# ==============================================================================
# TEST 3: Theorem 3 — Collinear O(eps^2) Div-Curl, ddot_alpha Inequality & ADM Mass
# ==============================================================================
def verify_theorem_3():
    header("TEST 3 (Theorem 3): Collinear Variational Q_H, Div-Curl System, ddot_alpha & ADM Mass")
    Q, J = 1.3, 1.0

    val_QH, _ = quad(lambda r: ((2.0 / 3.0) * ((3 * r + Q)**2 + r**2) / (r + Q)**6
                                + (4.0 / 3.0) / (r + Q)**4) * J**2, 0.0, np.inf)
    err_QH = abs(val_QH - J**2 / Q**3)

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
# TEST 4: Theorem 4 — Exact 3D N=2 8x8 Rotating+Dyonic Response Matrix M_8,
#                     Algebraic Proofs & Full 3D Tilted-Spin Torque Check
# ==============================================================================
def verify_theorem_4():
    header("TEST 4 (Theorem 4): Exact 3D N=2 8x8 Response Matrix M_8, Algebraic Proofs & Torque")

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

    num_iso = p_sub(
        p_mul(RQ, P_p),
        p_add(p_add(p_mul(Q1_2, p_mul(Q_p, RQ1)), p_mul(Q2_2, p_mul(Q_p, RQ2))),
              p_mul(p_mul(RQ, RQ), p_mul(RQ1, RQ2)))
    )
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
    print(f"4a. Exact polynomial proof of M_iso - M_3 > 0           : PASSED ({len(num_iso)}/12 terms > 0)")
    print(f"    Exact polynomial proof of Schur(-d(M_3^-1)/dR) > 0  : PASSED (all {len(schur_num)} terms > 0)")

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
    max_inv_err = max_schur_err = 0.0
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
        dM3 = M3 @ dMinv_neg @ M3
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

    # 4c. Cross-check of M_par and Hypothesis (H_KN) vs Cabrera-Munguia (arXiv:2110.04879, Eqs. (13)-(16), (31)-(32))
    Q1, Q2, R = 1.0, 2.0, 3.0
    Q = Q1 + Q2
    M3, Minv, dMinv_neg = M3_and_Minv(Q1, Q2, R)
    dM3 = M3 @ dMinv_neg @ M3
    M_par, dM_par = M3[:2, :2], dM3[:2, :2]

    eps_cm = 1e-3
    j_vec = np.array([0.8, 0.5])
    J1_cm, J2_cm = eps_cm * j_vec[0], eps_cm * j_vec[1]

    def solve_cm(s1_val, s2_val, guess):
        def cm_equations(u):
            M1 = Q1 + eps_cm**2 * u[0]
            M2 = Q2 + eps_cm**2 * u[1]
            q = eps_cm * u[2]
            M_tot = M1 + M2
            Delta = M_tot**2 - Q**2 - q**2
            P0 = (R + M_tot)**2 + q**2
            C1 = P0**2 - 2 * M1 * (R + M_tot) * P0 + 2 * q**2 * Q1 * Q2
            C2 = P0**2 - 2 * M2 * (R + M_tot) * P0 + 2 * q**2 * Q1 * Q2
            H1p, H1m = M1 * P0 + Q1 * Q2 * (R + M_tot), M1 * P0 - Q1 * Q2 * (R + M_tot)
            H2p, H2m = M2 * P0 + Q1 * Q2 * (R + M_tot), M2 * P0 - Q1 * Q2 * (R + M_tot)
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
            return [sig1_sq / eps_cm**2 - s1_val**2, sig2_sq / eps_cm**2 - s2_val**2, dyn / (eps_cm * P0**3)]

        sol = root(cm_equations, guess, tol=1e-11)
        assert np.linalg.norm(cm_equations(sol.x)) < 1e-8
        u1, u2, uq = sol.x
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
        Om1 = q * A1 / (P0 * P1) + J1_cm * P0**3 * P1 * R**2 * (R**2 - Delta) / (P1**2 * N1**2 + P0**2 * (R**2 - Delta)**2 * M1_cal**2)
        Om2 = q * A2 / (P0 * P2) + J2_cm * P0**3 * P2 * R**2 * (R**2 - Delta) / (P2**2 * N2**2 + P0**2 * (R**2 - Delta)**2 * M2_cal**2)
        F0 = ((M2 * Q1 - M1 * Q2) / (R + M_tot)) * (1.0 - q**2 / P0**2)
        N0 = ((M1 * M2 * P0**2 - q**2 * Q1**2 * Q2**2) * ((R + M_tot)**2 - q**2)
              - (Q1 - F0) * (Q2 + F0) * P0**3
              + q**2 * ((M1 * Q2 - M2 * Q1)**2 * P0
                        + Q1 * Q2 * (2 * (R**2 + M_tot * R + q**2) * P0 + (P0 + Q1 * Q2) * Q**2)))
        F_val = N0 / (P0**3 * (R**2 - M_tot**2 + Q**2 + q**2))
        return u1, u2, Om1, Om2, F_val

    u1, u2, Om1_cm, Om2_cm, F_cm = solve_cm(0.0, 0.0, [0.5, 0.2, 0.5])
    Om_pred = M_par @ j_vec
    mu_pred = 0.5 * j_vec @ dM_par @ j_vec
    err_Om_cm = np.linalg.norm(np.array([Om1_cm, Om2_cm]) / eps_cm - Om_pred)
    err_F_cm = abs(F_cm / eps_cm**2 - mu_pred)
    err_adm_cm = abs((u1 + u2) - 0.5 * j_vec @ (M_par - R * dM_par) @ j_vec)
    # Check exact Hadamard normalization -ddot_b_2 / 4 = d_R(J^T M_par J) using alpha_2 = -ln(1 + 4 F_cm):
    ddot_b2_cm = 2.0 * (-np.log(1.0 + 4.0 * F_cm)) / eps_cm**2
    err_had_cm = abs(-0.25 * ddot_b2_cm - (j_vec @ dM_par @ j_vec))

    # Also check interacting rotating nondegenerate binary (sigma_1=0.7 eps, sigma_2=1.1 eps) for (H_KN) consistency:
    s1_ne, s2_ne = 0.7, 1.1
    u1_ne, u2_ne, _, _, F_cm_ne = solve_cm(s1_ne, s2_ne, [0.8, 0.5, 0.5])
    F_pred_ne = mu_pred + (Q2 * s1_ne**2 / (2.0 * Q1) + Q1 * s2_ne**2 / (2.0 * Q2)) / R**2
    M_adm_pred_ne = 0.5 * j_vec @ (M_par - R * dM_par) @ j_vec + s1_ne**2 / (2.0 * Q1) + s2_ne**2 / (2.0 * Q2)
    err_F_cm_ne = abs(F_cm_ne / eps_cm**2 - F_pred_ne)
    err_adm_cm_ne = abs((u1_ne + u2_ne) - M_adm_pred_ne)

    v_dyon = np.array([0.0, 0.0, 1.0])
    resp_dyon = M3 @ v_dyon
    O1_pred = Q * (R + Q1) / (Q1 * ((R + Q)**3 + Q1 * Q2 * R))
    O2_pred = Q * (R + Q2) / (Q2 * ((R + Q)**3 + Q1 * Q2 * R))
    assert abs(resp_dyon[0] - O1_pred) < 1e-15 and abs(resp_dyon[1] - O2_pred) < 1e-15
    print(f"4c. Cross-check vs Cabrera-Munguia (2110.04879 Eqs. (13)-(16),(31)-(32), eps=1e-3):")
    print(f"    Extremal: |Omega_CM/eps - M_par J|={err_Om_cm:.3e}, |F_CM/eps^2 - mu^(2)|={err_F_cm:.3e},")
    print(f"              |dM_ADM - pred|={err_adm_cm:.3e}, |-ddot_b2/4 - d_R(J^T M_par J)|={err_had_cm:.3e}")
    print(f"    Non-ext (sig=(0.7,1.1)eps): |F_CM/eps^2 - F_pred|={err_F_cm_ne:.3e}, |dM_ADM - pred|={err_adm_cm_ne:.3e}")
    print(f"    Non-spinning dyon (J1=J2=0, P1=-P2=1) induced Omega : "
          f"Omega_1={resp_dyon[0]:.8f}, Omega_2={resp_dyon[1]:.8f} (> 0)")
    assert err_Om_cm < 1e-5 and err_F_cm < 1e-5 and err_adm_cm < 1e-5 and err_had_cm < 1e-5
    assert err_F_cm_ne < 1e-5 and err_adm_cm_ne < 1e-5

    # 4d. Full 3D non-axisymmetric tilted-spin + dyonic force & transverse torque check (Y != 0, P_i != 0!)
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
    F_rich = 2.0 * F_02 - F_04
    err_F_rich = np.linalg.norm(F_rich - F_pred)
    print(f"4d. 3D tilted-spin + dyonic force & transverse torque (N=2):")
    print(f"    F(delta=0.04R) = {np.round(F_04, 6)}")
    print(f"    F(delta=0.02R) = {np.round(F_02, 6)}")
    print(f"    F(Richardson)  = {np.round(F_rich, 6)}")
    print(f"    F(exact gradE) = {np.round(F_pred, 6)}  (err = {err_F_rich:.3e})")
    assert err_F_rich < 5e-4


# ==============================================================================
# TEST 5: Theorem 5 — Exact Closed-Form 3D Non-Collinear N=3 12x12 Response Matrix M_12,
#                     Exact Ravi SOS Proof of R_3 >= 0 & Non-Commutative Schur
# ==============================================================================
def verify_theorem_5():
    header("TEST 5 (Theorem 5): Exact 3D Non-Collinear N=3 12x12 Response Matrix M_12 & Ravi SOS")

    # 5a. Verify 3D non-collinear Kelvin/Legendre point potentials U_{i;km}(p_i) and U_{i;km}(p_k)
    from scipy.special import eval_legendre
    max_U3D_err = 0.0
    test_triangles = [
        (1.5, 2.3, 0.35),   # acute scalene
        (1.2, 2.8, -0.62),  # obtuse scalene
        (2.7, 1.4, 0.0),    # right triangle
        (1.5, 4.0, 1.0),    # collinear same side
        (1.5, 2.5, -1.0),   # collinear opposite sides
    ]
    for Rik, Rim, cos_g in test_triangles:
        Rkm = np.sqrt(Rik**2 + Rim**2 - 2 * Rik * Rim * cos_g)
        # U_{i;km}(p_i) via Legendre expansion at p_i = 0:
        a_s, b_s = min(Rik, Rim), max(Rik, Rim)
        t = a_s / b_s
        S_i = 0.0
        for l in range(250):
            Pl = eval_legendre(l, cos_g)
            t1 = (l / (2 * l - 1) if l >= 1 else 0.0) * (t**l)
            t2 = ((l + 1) / (2 * l + 3)) * (t**(l + 2))
            S_i += (3.0 / (a_s**2 * b_s)) * (t1 + t2) * Pl
        pred_i = 3.0 * cos_g / (Rik * Rim * Rkm)
        max_U3D_err = max(max_U3D_err, abs(S_i - pred_i))

        # U_{i;km}(p_k) via Legendre expansion at p_k = 0:
        cos_k = (Rik - Rim * cos_g) / Rkm
        c_s, d_s = min(Rik, Rkm), max(Rik, Rkm)
        rr = c_s / d_s
        S_k = 0.0
        for l in range(250):
            Pl = eval_legendre(l, cos_k)
            if Rik < Rkm:
                tA = (l / (2 * l - 1) if l >= 1 else 0.0) * (rr**l) / (Rik**2 * Rkm)
                tC = 0.5 * l * (rr**l) * (1.0 / (Rik**2 * Rkm) - 1.0 / Rkm**3)
                tB = -(l + 1) / (2 * l + 3) * (rr**l) / Rkm**3
            else:
                tA = (l / (2 * l - 1) if l >= 1 else 0.0) * (rr**l) / (Rkm**2 * Rik)
                tC = -0.5 * (l + 1) * (rr**l) * (1.0 / (Rkm**2 * Rik) - 1.0 / Rik**3)
                tB = -(l + 1) / (2 * l + 3) * (rr**l) / Rik**3
            S_k += -3.0 * (Pl / (2 * l + 1)) * (tA + tC + tB)
        pred_k = 1.5 * cos_g / (Rik * Rkm**2)
        max_U3D_err = max(max_U3D_err, abs(S_k - pred_k))
    print(f"5a. 3D non-collinear U_{{i;km}}(p_i,p_k) Legendre err     : {max_U3D_err:.3e}")
    assert max_U3D_err < 1e-10

    # 5b. Exact symbolic multivariate polynomial proof over Q[x, y, z, Q_1, Q_2, Q_3]
    #     that 4 Q_i (abc)^3 R_3[i,j] === 2 Q_i (L^T M_sos(x,y,z) L)[i,j] identically for ALL
    #     3D triangles (a=y+z, b=x+z, c=x+y) and ALL charges (Q_1, Q_2, Q_3), plus det(M_sos) > 0!
    def pm_add(p, q):
        r = dict(p)
        for k, v in q.items():
            nv = r.get(k, Fraction(0)) + v
            if nv == 0:
                r.pop(k, None)
            else:
                r[k] = nv
        return r

    def pm_sub(p, q):
        return pm_add(p, {k: -v for k, v in q.items()})

    def pm_mul(p, q):
        r = {}
        for k1, v1 in p.items():
            for k2, v2 in q.items():
                k = tuple(a + b for a, b in zip(k1, k2))
                r[k] = r.get(k, Fraction(0)) + v1 * v2
        return {k: v for k, v in r.items() if v != 0}

    def pm_scale(p, c):
        return {k: v * c for k, v in p.items()} if c != 0 else {}

    def pmat(X, Y):
        return [[pm_add(pm_add(pm_mul(X[i][0], Y[0][j]), pm_mul(X[i][1], Y[1][j])),
                        pm_mul(X[i][2], Y[2][j])) for j in range(3)] for i in range(3)]

    xp = {(1, 0, 0, 0, 0, 0): Fraction(1)}
    yp = {(0, 1, 0, 0, 0, 0): Fraction(1)}
    zp = {(0, 0, 1, 0, 0, 0): Fraction(1)}
    Qp = [{(0, 0, 0, 1, 0, 0): Fraction(1)},
          {(0, 0, 0, 0, 1, 0): Fraction(1)},
          {(0, 0, 0, 0, 0, 1): Fraction(1)}]
    ap, bp, cp = pm_add(yp, zp), pm_add(xp, zp), pm_add(xp, yp)
    R_poly = [[None, ap, bp], [ap, None, cp], [bp, cp, None]]
    invR = [[None, pm_mul(bp, cp), pm_mul(ap, cp)],
            [pm_mul(bp, cp), None, pm_mul(ap, bp)],
            [pm_mul(ap, cp), pm_mul(ap, bp), None]]

    # A1h[i][j] = 2 Q_i (abc) A_1[i,j]
    A1h = [[{} for _ in range(3)] for _ in range(3)]
    for i in range(3):
        s_acc = {}
        for k in range(3):
            if k != i:
                s_acc = pm_add(s_acc, pm_mul(Qp[k], invR[i][k]))
        A1h[i][i] = s_acc
        for j in range(3):
            if j != i:
                A1h[i][j] = pm_scale(pm_mul(Qp[i], invR[i][j]), Fraction(-1))
    P2_scaled = pmat(A1h, pmat(A1h, A1h))
    h1h = [A1h[i][i] for i in range(3)]

    Zm1h = [[{} for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            if j != i:
                invR2 = pm_mul(invR[i][j], invR[i][j])
                Zm1h[i][i] = pm_add(Zm1h[i][i], pm_mul(pm_mul(Qp[j], Qp[j]), invR2))
                Zm1h[i][j] = pm_sub(Zm1h[i][j], pm_mul(pm_mul(Qp[j], Qp[i]), invR2))
        k, m = [t for t in range(3) if t != i]
        Zm1h[i][i] = pm_add(Zm1h[i][i], pm_scale(pm_mul(pm_mul(Qp[k], Qp[m]), pm_mul(invR[i][k], invR[i][m])), Fraction(1, 2)))
        for j in range(3):
            if j == i:
                continue
            mo = [t for t in range(3) if t != i and t != j][0]
            Zm1h[i][j] = pm_add(Zm1h[i][j], pm_scale(pm_mul(pm_mul(Qp[i], Qp[mo]), pm_mul(invR[i][j], invR[i][mo])), Fraction(1, 2)))

    Z0h = [[{} for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for k in range(3):
            for j in range(3):
                if k == j:
                    continue
                if k == i:
                    val = pm_scale(pm_mul(invR[i][j], pm_mul(invR[i][j], invR[i][j])), Fraction(1, 2))
                elif j == i:
                    val = {}
                else:
                    Rkj, rk, rj = R_poly[k][j], R_poly[i][k], R_poly[i][j]
                    t1 = pm_mul(pm_mul(Rkj, pm_mul(Rkj, Rkj)), pm_mul(rk, pm_mul(rj, rj)))
                    t2 = pm_scale(pm_mul(Rkj, pm_mul(rk, pm_mul(pm_mul(rj, rj), pm_mul(rj, rj)))), Fraction(-3))
                    t3 = pm_scale(pm_mul(Rkj, pm_mul(pm_mul(rk, pm_mul(rk, rk)), pm_mul(rj, rj))), Fraction(3))
                    val = pm_scale(pm_add(t1, pm_add(t2, t3)), Fraction(1, 4))
                Z0h[i][j] = pm_add(Z0h[i][j], pm_mul(pm_mul(Qp[k], Qp[k]), val))
                Z0h[i][k] = pm_sub(Z0h[i][k], pm_mul(pm_mul(Qp[k], Qp[j]), val))
        for j in range(3):
            k, m = [t for t in range(3) if t != j]
            Rjk, Rjm, Rkm = R_poly[j][k], R_poly[j][m], R_poly[k][m]
            num_c = pm_sub(pm_add(pm_mul(Rjk, Rjk), pm_mul(Rjm, Rjm)), pm_mul(Rkm, Rkm))
            if i == j:
                Uv = pm_scale(pm_mul(num_c, pm_mul(Rjk, pm_mul(Rjm, pm_mul(Rkm, Rkm)))), Fraction(3, 2))
            elif i == k:
                Uv = pm_scale(pm_mul(num_c, pm_mul(Rjk, pm_mul(pm_mul(Rjm, Rjm), Rkm))), Fraction(3, 4))
            else:
                Uv = pm_scale(pm_mul(num_c, pm_mul(pm_mul(Rjk, Rjk), pm_mul(Rjm, Rkm))), Fraction(3, 4))
            Z0h[i][j] = pm_add(Z0h[i][j], pm_mul(pm_mul(Qp[k], Qp[m]), Uv))

    g_tot_h = [[{} for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            t1 = pm_scale(pm_mul(pm_mul(h1h[i], h1h[i]), A1h[i][j]), Fraction(-1))
            t2 = pm_scale(pm_mul(h1h[i], Zm1h[i][j]), Fraction(2))
            t3 = pm_scale(pm_mul(Qp[i], Z0h[i][j]), Fraction(-2))
            t4 = {}
            for k in range(3):
                t4 = pm_add(t4, pm_scale(pm_mul(A1h[i][k], pm_mul(h1h[k], A1h[k][j])), Fraction(2)))
                t4 = pm_add(t4, pm_scale(pm_mul(A1h[i][k], Zm1h[k][j]), Fraction(-2)))
            g_tot_h[i][j] = pm_add(pm_add(t1, t2), pm_add(t3, t4))
    R3_scaled = [[pm_sub(P2_scaled[i][j], g_tot_h[i][j]) for j in range(3)] for i in range(3)]

    xy, xz, yz = pm_mul(xp, yp), pm_mul(xp, zp), pm_mul(yp, zp)
    M_sos = [
        [pm_add(pm_mul(xp, xp), pm_add(xy, pm_add(xz, yz))), pm_add(pm_sub(xz, xy), yz), pm_sub(pm_sub(xz, xy), yz)],
        [pm_add(pm_sub(xz, xy), yz), pm_add(pm_mul(yp, yp), pm_add(xy, pm_add(xz, yz))), pm_sub(pm_add(xy, xz), yz)],
        [pm_sub(pm_sub(xz, xy), yz), pm_sub(pm_add(xy, xz), yz), pm_add(pm_mul(zp, zp), pm_add(xy, pm_add(xz, yz)))],
    ]
    L_mat = [
        [pm_mul(invR[0][1], Qp[1]), pm_scale(pm_mul(invR[0][1], Qp[0]), Fraction(-1)), {}],
        [pm_mul(invR[0][2], Qp[2]), {}, pm_scale(pm_mul(invR[0][2], Qp[0]), Fraction(-1))],
        [{}, pm_mul(invR[1][2], Qp[2]), pm_scale(pm_mul(invR[1][2], Qp[1]), Fraction(-1))],
    ]
    LT_mat = [[L_mat[j][i] for j in range(3)] for i in range(3)]
    R3_ravi_num = pmat(LT_mat, pmat(M_sos, L_mat))
    R3_ravi_scaled = [[pm_scale(pm_mul(Qp[i], R3_ravi_num[i][j]), Fraction(2)) for j in range(3)] for i in range(3)]
    assert all(len(pm_sub(R3_scaled[i][j], R3_ravi_scaled[i][j])) == 0 for i in range(3) for j in range(3))

    det_M = pm_add(
        pm_mul(M_sos[0][0], pm_sub(pm_mul(M_sos[1][1], M_sos[2][2]), pm_mul(M_sos[1][2], M_sos[2][1]))),
        pm_add(
            pm_mul(pm_sub({}, M_sos[0][1]), pm_sub(pm_mul(M_sos[1][0], M_sos[2][2]), pm_mul(M_sos[1][2], M_sos[2][0]))),
            pm_mul(M_sos[0][2], pm_sub(pm_mul(M_sos[1][0], M_sos[2][1]), pm_mul(M_sos[1][1], M_sos[2][0])))
        )
    )
    assert len(det_M) == 10 and all(v > 0 for v in det_M.values())
    assert det_M[(3, 3, 0, 0, 0, 0)] == Fraction(1) and det_M[(3, 2, 1, 0, 0, 0)] == Fraction(5) and det_M[(2, 2, 2, 0, 0, 0)] == Fraction(17)
    print(f"5b. Exact Q[x,y,z,Q1,Q2,Q3] symbolic proof of R_3 == R_3^(Ravi) & det(M_red) > 0: PASSED (0/9 nonzero diffs, 10/10 det terms > 0)")

    # 5c. Exact closed-form 3D non-collinear N=3 12x12 M_12^{-1}, non-commutative Schur identity,
    #     and 500-point 3D random triangle sweep (using exact complex-step scaling derivative!)
    def build_3D_N3_M12_inv(pts, Qs, s=1.0):
        pts = np.asarray(pts, dtype=float)
        Qs = np.asarray(Qs, dtype=float)
        N = 3
        R = np.zeros((N, N), dtype=type(s))
        uvec = np.zeros((N, N, 3), dtype=float)
        for i in range(N):
            for j in range(N):
                if i != j:
                    dij = np.linalg.norm(pts[i] - pts[j])
                    R[i, j] = dij / s
                    uvec[i, j] = (pts[i] - pts[j]) / dij
        h = np.array([1.0 + sum(Qs[k] / R[a, k] for k in range(N) if k != a) for a in range(N)], dtype=type(s))
        A_Psi = np.zeros((N, N), dtype=type(s))
        for a in range(N):
            A_Psi[a, a] = h[a] / (2.0 * Qs[a])
            for j in range(N):
                if j != a:
                    A_Psi[a, j] = -0.5 / R[a, j]
        C_Ja = np.zeros((3 * N, N), dtype=type(s))
        G_d = np.zeros((N, 3 * N), dtype=type(s))
        for a in range(N):
            for i in range(N):
                if i != a:
                    C_Ja[3 * a:3 * a + 3, a] += -0.5 * Qs[a]**2 * Qs[i] * uvec[a, i] / R[a, i]**2
                    C_Ja[3 * a:3 * a + 3, i] += +0.5 * Qs[a]**3 * uvec[a, i] / R[a, i]**2
                    G_d[a, 3 * a:3 * a + 3] += -2.0 * Qs[i] * uvec[a, i] / R[a, i]**2
                    G_d[a, 3 * i:3 * i + 3] += -2.0 * Qs[a] * uvec[a, i] / R[a, i]**2
        G_nu = 4.0 * np.diag(Qs) @ A_Psi
        Zm1 = np.zeros((N, N), dtype=type(s))
        for a in range(N):
            Zm1[a, a] += 0.5 * (h[a] - 1.0)
            for i in range(N):
                if i != a:
                    Zm1[a, i] += 0.5 * Qs[a] / R[a, i]
                    Zm1[a, a] += +Qs[i]**2 / R[i, a]**2
                    Zm1[a, i] += -Qs[i] * Qs[a] / R[i, a]**2
            k, m = [t for t in range(N) if t != a]
            Zm1[a, a] += 0.5 * Qs[k] * Qs[m] / (R[a, k] * R[a, m])
            for i in range(N):
                if i == a:
                    continue
                m_o = [t for t in range(N) if t != a and t != i][0]
                Zm1[a, i] += 0.5 * Qs[a] * Qs[m_o] / (R[a, i] * R[a, m_o])
        W_alpha = (2.0 * np.diag(Qs * h) @ A_Psi) - Zm1
        Z0 = np.zeros((N, N), dtype=type(s))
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
                k, m = [t for t in range(N) if t != j]
                cos_g = np.dot(uvec[k, j], uvec[m, j])
                if a == j:
                    Uv = 3.0 * cos_g / (R[j, k] * R[j, m] * R[k, m])
                elif a == k:
                    Uv = 1.5 * cos_g / (R[j, k] * R[k, m]**2)
                else:
                    Uv = 1.5 * cos_g / (R[j, m] * R[k, m]**2)
                Z0[a, j] += Qs[k] * Qs[m] * Uv
        G_alpha = -(2.0 * np.diag(Qs * h**2) @ A_Psi) + 2.0 * np.diag(h) @ Zm1 - 2.0 * np.diag(Qs) @ Z0
        G_tot_alpha = G_alpha + G_nu @ W_alpha
        S_alpha = np.diag(0.25 / Qs) @ G_tot_alpha
        A_Psi_inv = np.linalg.inv(A_Psi)
        D_JJ = np.diag(np.repeat(Qs**3 * h, 3))
        M12_inv = np.block([
            [D_JJ, C_Ja @ A_Psi_inv],
            [np.linalg.solve(G_nu, G_d @ np.diag(np.repeat(Qs**3, 3))), A_Psi_inv @ S_alpha @ A_Psi_inv]
        ])
        return M12_inv, A_Psi, C_Ja, S_alpha

    pts_ref = np.array([[0.0, 0.0, 0.0], [1.7, 0.2, -0.3], [0.5, 1.4, 0.9]])
    Qs_ref = np.array([1.0, 1.7, 2.3])
    M12_inv, A_Psi, C_Ja, S_alpha = build_3D_N3_M12_inv(pts_ref, Qs_ref, s=1.0)
    M12 = np.linalg.inv(M12_inv)
    M12_iso = np.diag(np.concatenate([np.repeat(1.0 / Qs_ref**3, 3), 1.0 / Qs_ref]))
    dual_12 = np.concatenate([np.zeros(9), Qs_ref])
    sym12_err = np.max(np.abs(M12_inv - M12_inv.T))
    dual12_err = np.linalg.norm((M12_iso - M12) @ dual_12)

    eps_c = 1e-30
    M12_inv_c, _, _, _ = build_3D_N3_M12_inv(pts_ref, Qs_ref, s=1.0 + 1j * eps_c)
    neg_dMinv = np.imag(M12_inv_c) / eps_c
    dM12_dlam = M12 @ neg_dMinv @ M12
    M12_ADM = M12 - dM12_dlam

    # Check non-commutative Schur identity!
    A0 = np.diag(0.5 / Qs_ref)
    A1 = A_Psi - A0
    Q_mat = np.diag(Qs_ref)
    R3_ref = A_Psi @ (Q_mat + 2.0 * Q_mat @ A1 @ Q_mat) @ A_Psi - S_alpha
    Q_half = np.diag(np.sqrt(Qs_ref))
    P_mat = 2.0 * Q_half @ A1 @ Q_half
    R3_tilde = 4.0 * Q_half @ R3_ref @ Q_half
    D1 = neg_dMinv[:9, :9]
    M_tilde = 4.0 * Q_half @ (C_Ja.T @ np.linalg.inv(D1) @ C_Ja) @ Q_half
    Schur_ref = neg_dMinv[9:, 9:] - neg_dMinv[9:, :9] @ np.linalg.inv(D1) @ neg_dMinv[:9, 9:]
    S_tilde = 4.0 * Q_half @ A_Psi @ Schur_ref @ A_Psi @ Q_half
    I3 = np.eye(3)
    nc_err = np.max(np.abs((I3 + P_mat) @ S_tilde @ (I3 + P_mat)
                           - ((2 * P_mat @ P_mat @ P_mat + 4 * P_mat @ P_mat + P_mat)
                              + R3_tilde
                              + (2 * I3 + P_mat) @ (P_mat @ P_mat @ P_mat - R3_tilde - M_tilde) @ (2 * I3 + P_mat))))

    # 500-point random 3D non-collinear N=3 sweep (including extreme separations scale in [0.1, 10]!)
    rng = np.random.default_rng(5845)
    max_sym12_rel = max_nc12 = max_kern_P3RM_rel = 0.0
    min_eig_dlam12 = min_eig_iso12 = min_eig_adm12 = min_eig_R3 = min_eig2_P3RM = 1e99
    for trial in range(500):
        Q_r = 10.0**rng.uniform(-0.5, 0.5, 3)
        scale = 10.0**rng.uniform(-1.0, 1.0)
        p0 = np.zeros(3)
        p1 = scale * np.array([rng.uniform(0.3, 2.5), 0.0, 0.0])
        ang = rng.uniform(0.05, np.pi - 0.05)
        r2 = scale * rng.uniform(0.3, 2.5)
        p2 = np.array([r2 * np.cos(ang), r2 * np.sin(ang), rng.uniform(-0.5, 0.5) * scale])
        pts_r = np.array([p0, p1, p2])
        Mi, Ap, CJ, Sa = build_3D_N3_M12_inv(pts_r, Q_r, s=1.0)
        max_sym12_rel = max(max_sym12_rel, np.max(np.abs(Mi - Mi.T)) / np.max(np.abs(Mi)))
        Mr = np.linalg.inv(Mi)
        Mi_c, _, _, _ = build_3D_N3_M12_inv(pts_r, Q_r, s=1.0 + 1j * eps_c)
        ndMi = np.imag(Mi_c) / eps_c
        dMr = Mr @ ndMi @ Mr
        M_i = np.diag(np.concatenate([np.repeat(1.0 / Q_r**3, 3), 1.0 / Q_r]))
        min_eig_dlam12 = min(min_eig_dlam12, np.linalg.eigvalsh(dMr)[1])
        min_eig_iso12 = min(min_eig_iso12, np.linalg.eigvalsh(M_i - Mr)[1])
        min_eig_adm12 = min(min_eig_adm12, np.linalg.eigvalsh(Mr - dMr)[0])

        A1r = Ap - np.diag(0.5 / Q_r)
        Qr = np.diag(Q_r)
        R3r = Ap @ (Qr + 2.0 * Qr @ A1r @ Qr) @ Ap - Sa
        Qh = np.diag(np.sqrt(Q_r))
        Pr = 2.0 * Qh @ A1r @ Qh
        R3t = 4.0 * Qh @ R3r @ Qh
        D1r = ndMi[:9, :9]
        Mt = 4.0 * Qh @ (CJ.T @ np.linalg.inv(D1r) @ CJ) @ Qh
        Schr = ndMi[9:, 9:] - ndMi[9:, :9] @ np.linalg.inv(D1r) @ ndMi[:9, 9:]
        St = 4.0 * Qh @ Ap @ Schr @ Ap @ Qh
        P3_mat = Pr @ Pr @ Pr
        lhs_nc_r = (I3 + Pr) @ St @ (I3 + Pr)
        rhs_nc_r = (2 * P3_mat + 4 * Pr @ Pr + Pr) + R3t + (2 * I3 + Pr) @ (P3_mat - R3t - Mt) @ (2 * I3 + Pr)
        nc_e = np.max(np.abs(lhs_nc_r - rhs_nc_r)) / max(1.0, np.max(np.abs(lhs_nc_r)))
        max_nc12 = max(max_nc12, nc_e)
        min_eig_R3 = min(min_eig_R3, np.linalg.eigvalsh(R3t)[1])
        eigs_p3rm = np.linalg.eigvalsh(P3_mat - R3t - Mt)
        max_kern_P3RM_rel = max(max_kern_P3RM_rel, abs(eigs_p3rm[0]) / max(1.0, np.max(np.abs(P3_mat))))
        min_eig2_P3RM = min(min_eig2_P3RM, eigs_p3rm[1])

    print(f"5c. Exact 3D non-collinear N=3 12x12 Response Matrix M_12 (scalene ref triangle):")
    print(f"    12x12 symmetry error |M_12^-1 - (M_12^-1)^T|        : {sym12_err:.3e}")
    print(f"    Duality kernel error |(M_iso - M_12)(0,Q)|          : {dual12_err:.3e}")
    print(f"    Non-commutative Schur identity error                : {nc_err:.3e}")
    print(f"    eigs(dM_12/dlam)[:4]  = {np.round(np.linalg.eigvalsh(dM12_dlam)[:4], 7)}")
    print(f"    eigs(M_iso-M_12)[:4]  = {np.round(np.linalg.eigvalsh(M12_iso - M12)[:4], 7)}")
    print(f"    eigs(M_12,ADM)[:4]    = {np.round(np.linalg.eigvalsh(M12_ADM)[:4], 7)}")
    print(f"    500 random 3D triangles: max rel sym={max_sym12_rel:.3e}, max rel NC-Schur={max_nc12:.3e},")
    print(f"      min 2nd eig(dM_12/dlam)={min_eig_dlam12:.3e}, min 2nd eig(M_iso-M_12)={min_eig_iso12:.3e},")
    print(f"      min eig(M_12,ADM)={min_eig_adm12:.3e}, min 2nd eig(R3_t)={min_eig_R3:.3e},")
    print(f"      min 2nd eig(P^3-R3-M)={min_eig2_P3RM:.3e} (max rel kernel err={max_kern_P3RM_rel:.3e})")
    assert sym12_err < 1e-13 and dual12_err < 1e-13 and nc_err < 1e-11
    assert max_sym12_rel < 1e-13 and max_nc12 < 1e-12 and max_kern_P3RM_rel < 1e-12
    assert min_eig_dlam12 > 0 and min_eig_iso12 > 0 and min_eig_adm12 > 0 and min_eig_R3 > 0 and min_eig2_P3RM > 0

    # 5d. Collinear N=3 6x6 restriction: gap monotonicity, triple-merger & pairwise cluster limits
    idx6 = [2, 5, 8, 9, 10, 11]  # (J_1z, J_2z, J_3z, P_1, P_2, P_3)
    def build_col_M6(zs, Qs):
        pts_c = np.array([[0.0, 0.0, z] for z in zs])
        M12i = build_3D_N3_M12_inv(pts_c, Qs, s=1.0)[0]
        return np.linalg.inv(M12i[np.ix_(idx6, idx6)])

    Qs3 = [1.0, 1.7, 2.3]
    Qtot = sum(Qs3)
    M_merge = build_col_M6([0.0, 1e-4, 3e-4], Qs3)
    v_J = np.array([1.0, 1.0, 1.0, -(Qs3[1] + Qs3[2]), -(Qs3[2] - Qs3[0]), (Qs3[0] + Qs3[1])])
    v_P = np.array([0.0, 0.0, 0.0, 1.0, 1.0, 1.0])
    M_merge_pred = np.outer(v_J, v_J) / Qtot**3 + np.outer(v_P, v_P) / Qtot
    err_merge = np.max(np.abs(M_merge - M_merge_pred))

    M_cl = build_col_M6([0.0, 1e-3, 3.0], Qs3)
    # Compare with exact N=2 response matrix for (Q1+Q2, Q3) at R=3.0:
    Q12, Q3, R3 = Qs3[0] + Qs3[1], Qs3[2], 3.0
    A2 = np.array([[0.5 * (1 + Q3 / R3) / Q12, -0.5 / R3], [-0.5 / R3, 0.5 * (1 + Q12 / R3) / Q3]])
    # Build exact 4x4 N=2 M_4 via Theorem 4:
    M3_n2 = np.linalg.inv(np.array([
        [Q12**3 * (1 + Q3 / R3), 0.0, -Q12**3 * Q3 / (R3 * (R3 + Qtot))],
        [0.0, Q3**3 * (1 + Q12 / R3), -Q12 * Q3**3 / (R3 * (R3 + Qtot))],
        [-Q12**3 * Q3 / (R3 * (R3 + Qtot)), -Q12 * Q3**3 / (R3 * (R3 + Qtot)),
         Q12 * Q3 * ((R3 + Qtot)**3 - 2 * Q12 * Q3 * Qtot) / (Qtot * R3 * (R3 + Qtot)**2)]
    ]))
    # Theorem 4 places center 1 at +R/2 and center 2 at -R/2, whereas here z_{12}=0 < z_3=3.0 (opposite z-orientation),
    # so the relative dyonic charge is P_tilde = (Q12*P_3 - Q3*P_{12}) / Qtot:
    T_n2 = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, -Q3 / Qtot, +Q12 / Qtot],
        [0.0, 0.0, 1.0, 1.0]
    ])
    M2_ref = T_n2.T @ np.block([[M3_n2, np.zeros((3, 1))], [np.zeros((1, 3)), np.array([[1.0 / Qtot]])]]) @ T_n2
    Proj = np.array([
        [1.0, 1.0, 0.0, -Qs3[1], +Qs3[0], 0.0],
        [0.0, 0.0, 1.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, 1.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
    ])
    err_cluster = np.max(np.abs(M_cl - Proj.T @ M2_ref @ Proj))
    print(f"5d. Collinear N=3 restriction: triple-merger err={err_merge:.3e}, pairwise-cluster err={err_cluster:.3e}")
    assert err_merge < 1e-4 and err_cluster < 1e-3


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
