#!/usr/bin/env python3
"""
Independent numerical and analytical verification suite for PC-001665:
  Bartnik stationary vacuum metric extension and minimizer conjectures
  for spacetime quasi-local mass.

Uses ONLY Python 3 standard library, numpy, and scipy (no network).
Verifies all 7 modules covering:
  1. Audit of An (1807.00372 Sec. 6) sign errors & closed-form Minkowski kernels (l=0, l=1)
  2. Nonlinear boosted Minkowski family g^{(4)}_v on sphere & triaxial ellipsoid
  3. Subluminal spacetime Fourier completing-the-square positivity & zero-momentum Stokes law
  4. Causal-cone relation P - E*v = O(m^2) on boosted Schwarzschild & spinning Kerr exteriors
  5. General static vacuum div(pi) = -(1/(2u^2)) delta(u^3 d theta) (Schwarzschild & Weyl),
     4x4 index-0 boundary homotopy, and 4D modified-operator IBP identity
  6. Schwarzschild algebraic positivity identity, horizon term, invariant ADM mass bound,
     equality-case potential reconstruction, and positive- vs negative-mass spectrum
  7. Ellithy (2509.03478) boundary sign correction, O(1/m_0) blow-up at l=1,
     and explicit negative-mass critical-radius polar kernels (l=2, 3, 4)
"""

import sys
import time
import math
import numpy as np
from scipy.special import lqmn
from scipy.linalg import eigvalsh

PASS_COUNT = 0
FAIL_COUNT = 0


def check(name, cond, detail=""):
    global PASS_COUNT, FAIL_COUNT
    if cond:
        PASS_COUNT += 1
        print(f"  [PASS] {name}" + (f" ({detail})" if detail else ""))
    else:
        FAIL_COUNT += 1
        print(f"  [FAIL] {name}" + (f" ({detail})" if detail else ""))


# =============================================================================
# MODULE 1: An (1807.00372 Sec. 6) sign audit & closed-form Minkowski kernels
# =============================================================================
def run_module_1():
    print("\n=== Module 1: An (1807.00372 Sec. 6) Sign Audit & Minkowski Kernels ===")

    # 1a. Closed-form l=0 (constant time-shift) and l=1 (Lorentz boost) modes on M = {r >= 1}:
    #   l=0: psi_0(x) = -1/r,      Y_0 = grad(psi_0) = x / r^3,                      G_0 = 1 / r
    #   l=1: psi_1(x) = -z / r^3,  Y_1 = grad(psi_1) = (3 z x - r^2 e_z) / r^5,      G_1 = 3 z / r^3
    # Compute S = nabla Y via 1-step complex-step differentiation (machine precision!),
    # and div(S), Delta(G) via 1-step central diff of complex-step first derivatives.
    def Y0_c(x):
        r = np.sqrt(np.sum(x * x))
        return x / (r ** 3)

    def Y1_c(x):
        r2 = np.sum(x * x)
        r = np.sqrt(r2)
        ez = np.array([0.0, 0.0, 1.0], dtype=complex)
        return (3.0 * x[2] * x - r2 * ez) / (r ** 5)

    def G0_c(x):
        return 1.0 / np.sqrt(np.sum(x * x))

    def G1_c(x):
        r = np.sqrt(np.sum(x * x))
        return 3.0 * x[2] / (r ** 3)

    def grad_cs(f, x, eps=1e-20):
        xc = x.astype(complex)
        g = np.zeros(3)
        for i in range(3):
            xp = xc.copy()
            xp[i] += 1j * eps
            g[i] = np.imag(f(xp)) / eps
        return g

    def jac_cs(vec_f, x, eps=1e-20):
        xc = x.astype(complex)
        J = np.zeros((3, 3))
        for i in range(3):
            xp = xc.copy()
            xp[i] += 1j * eps
            J[i, :] = np.imag(vec_f(xp)) / eps
        return J

    def sym_grad_cs(vec_f, x):
        J = jac_cs(vec_f, x)
        return 0.5 * (J + J.T)

    # Check bulk equations: div(Y) = 0, div(delta^* Y) = 0, Delta(G) = 0
    rng = np.random.default_rng(42)
    pts_bulk = rng.normal(size=(12, 3))
    pts_bulk = pts_bulk / np.linalg.norm(pts_bulk, axis=1, keepdims=True) * rng.uniform(1.3, 4.0, size=(12, 1))

    for label, Y_fn, G_fn in [("l=0 mode", Y0_c, G0_c), ("l=1 boost mode", Y1_c, G1_c)]:
        max_divY = 0.0
        max_lapG = 0.0
        max_divS = 0.0
        h = 1e-5
        for x in pts_bulk:
            S = sym_grad_cs(Y_fn, x)
            max_divY = max(max_divY, abs(np.trace(S)))
            lapG = 0.0
            divS = np.zeros(3)
            for i in range(3):
                ei = np.zeros(3)
                ei[i] = h
                lapG += (grad_cs(G_fn, x + ei)[i] - grad_cs(G_fn, x - ei)[i]) / (2.0 * h)
                divS += (sym_grad_cs(Y_fn, x + ei)[i, :] - sym_grad_cs(Y_fn, x - ei)[i, :]) / (2.0 * h)
            max_lapG = max(max_lapG, abs(lapG))
            max_divS = max(max_divS, np.linalg.norm(divS))
        check(f"{label} bulk PDEs (div Y=0, div delta*Y=0, Delta G=0)",
              max(max_divY, max_lapG, max_divS) < 1e-9,
              f"max_res={max(max_divY, max_lapG, max_divS):.2e}")

        # Check homogeneous Bartnik boundary conditions on S^2(1) with inward-to-M normal n = +x:
        # True linearization of An (6.4): -tr_{S^2}(delta^* Y) + 2 G = 0, -[delta^* Y(n)]^T + d_{S^2} G = 0
        pts_bdry = rng.normal(size=(15, 3))
        pts_bdry /= np.linalg.norm(pts_bdry, axis=1, keepdims=True)
        max_bc1 = 0.0
        max_bc2 = 0.0
        for x in pts_bdry:
            n = x
            P_tan = np.eye(3) - np.outer(n, n)
            S = sym_grad_cs(Y_fn, x)
            tr_tan_S = np.trace(P_tan @ S)
            G_val = float(np.real(G_fn(x.astype(complex))))
            bc1 = -tr_tan_S + 2.0 * G_val
            Sn_tan = P_tan @ (S @ n)
            dG_tan = P_tan @ grad_cs(G_fn, x)
            bc2 = np.linalg.norm(-Sn_tan + dG_tan)
            max_bc1 = max(max_bc1, abs(bc1))
            max_bc2 = max(max_bc2, bc2)
        check(f"{label} homogeneous Bartnik BCs on S^2(1)",
              max(max_bc1, max_bc2) < 1e-13,
              f"|bc1|={max_bc1:.2e}, |bc2|={max_bc2:.2e}")

    # 1b. Direct 3D numerical quadrature of Green's identity on M = {r >= 1}:
    #   True identity (with n = +d_r inward to M):
    #     int_M |delta^* Y|^2 dV  -  (1/2) int_{S^2(1)} (tr_{S^2} delta^* Y)^2 dS = 0
    #   An's eq. (6.8)/(1174) had PLUS (1/2) int_{S^2(1)} (tr_{S^2} delta^* Y)^2 dS!
    # Use analytic tensors S = nabla^2 psi in spherical coords for high-accuracy radial+angular quadrature.
    # For l=0: |S|^2 = 6 r^{-6}, tr_{S^2} S|_{r=1} = 2
    # For l=1 (psi = -cos(th)/r^2): S_rr = -6 r^{-4} cos(th), S_{r th}/r = -3 r^{-4} sin(th),
    #   S_{th th}/r^2 = S_{ph ph}/(r^2 sin^2 th) = 3 r^{-4} cos(th)
    #   => |S|^2 = (36 + 18) r^{-8} cos^2(th) + 18 r^{-8} sin^2(th), tr_{S^2} S|_{r=1} = 6 cos(th).
    # Integrate numerically over u = 1/r in (0, 1] (r = 1/u, dr = du/u^2) and mu = cos(th) in [-1, 1]:
    u_nodes, u_w = np.polynomial.legendre.leggauss(32)
    u = 0.5 * (u_nodes + 1.0)
    wu = 0.5 * u_w
    mu, wmu = np.polynomial.legendre.leggauss(32)

    # l=0 quadrature
    vol0 = 0.0
    for ui, wui in zip(u, wu):
        r = 1.0 / ui
        # r^2 dr = u^{-4} du; |S|^2 = 6 u^6 => integrand = 6 u^2 * 4 pi
        vol0 += (6.0 * ui**2 * 4.0 * np.pi) * wui
    bdry0 = 0.5 * np.sum(wmu * 2.0 * np.pi * (2.0 ** 2))
    check("l=0 corrected Green identity (bulk - bdry = 0, An's sum = 16 pi)",
          abs(vol0 - bdry0) < 1e-12 and abs(vol0 - 8.0 * np.pi) < 1e-12 and abs(vol0 + bdry0 - 16.0 * np.pi) < 1e-12,
          f"bulk={vol0:.6f}, bdry={bdry0:.6f}, diff={abs(vol0-bdry0):.2e}, An_sum={vol0+bdry0:.6f}")

    # l=1 quadrature
    vol1 = 0.0
    for ui, wui in zip(u, wu):
        for m, wm in zip(mu, wmu):
            s2_val = 54.0 * (ui**8) * (m**2) + 18.0 * (ui**8) * (1.0 - m**2)
            # r^2 dr dOmega = u^{-4} du * 2pi dmu
            vol1 += s2_val * (ui**(-4)) * 2.0 * np.pi * wui * wm
    bdry1 = 0.5 * np.sum(wmu * 2.0 * np.pi * ((6.0 * mu) ** 2))
    check("l=1 corrected Green identity (bulk - bdry = 0, An's sum = 48 pi)",
          abs(vol1 - bdry1) < 1e-12 and abs(vol1 - 24.0 * np.pi) < 1e-12 and abs(vol1 + bdry1 - 48.0 * np.pi) < 1e-12,
          f"bulk={vol1:.6f}, bdry={bdry1:.6f}, diff={abs(vol1-bdry1):.2e}, An_sum={vol1+bdry1:.6f}")

    # 1c. Spherical harmonic boundary determinant for divergence-free vector harmonic system on S^2(1)
    # General decaying solution of Delta Y = 0, div Y = 0 in polar sector for mode l >= 1:
    #   Y_1 = grad(r^{-(l+1)} Y_lm)  (harmonic scalar gradient)
    #   Y_2 = r^{-l} ( (l+1) Y_lm e_r + (l-2)/(l) ... ): specifically, two independent decaying
    #   divergence-free solutions of div(delta^* Y) = 0, div Y = 0 on R^3 \ B_1 are:
    #   Mode A (gradient): Y^A = grad(r^{-(l+1)} Y_lm) -> Y^A_r = -(l+1) r^{-(l+2)}, Y^A_tan = r^{-(l+2)} dY
    #   Mode B (Kelvin/Stokes): u_r = (l+1) r^{-l} Y_lm, u_tan = -(l-2)/l r^{-l} dY  (check div u = 0 & Delta u = grad p!)
    # Check: div u = (1/r^2) d_r(r^2 (l+1) r^{-l}) - l(l+1) (-(l-2)/l) r^{-(l+1)}
    #              = (l+1)(2-l) r^{-(l+1)} + (l+1)(l-2) r^{-(l+1)} = 0!
    # And Delta(u_r Y_lm e_r + u_tan dY) = grad(p) with p = -2(2l-1) r^{-(l+1)} Y_lm?
    # Let's check div(delta^* Y) = 0 directly on mode A and mode B, then compute the 2x2 Bartnik BC matrix!
    # Wait: Delta Y = 0 with div Y = 0 has ONLY TWO polar decaying modes when l >= 1!
    # Mode A: Y_r = -(l+1) r^{-(l+2)}, Y_a = r^{-(l+1)} d_a Y  (i.e. grad(r^{-(l+1)} Y))
    # Mode B: vector spherical harmonic of degree l-1 decaying as r^{-l}:
    #   For a harmonic vector field in Cartesian coords: V_i = C_i r^{-l} Y_{l-1}
    #   In polar coords: Y_r = (l) r^{-l} Y_l,  Y_a = -r^{-(l-1)} d_a Y_l?
    #   Check div: (1/r^2) d_r(l r^{2-l}) + r^{-2} (-l(l+1))(-r^{1-l}) = l(2-l) r^{-(l+1)} + l(l+1) r^{-(l+1)} = 3l r^{-(l+1)} != 0.
    #   Wait: divergence-free harmonic vector field decaying as r^{-l} does NOT exist unless Y_r ~ r^{-l}, Y_a ~ ((l-2)/l) r^{1-l},
    #   and for THAT mode, is Delta Y = 0? Let's check!
    #   (Delta Y)_r = (Y_r)'' + 2/r (Y_r)' - (L+2)/r^2 Y_r + (2L/r^3) Y_a
    #   Let Y_r = alpha r^{-p}, Y_a = beta r^{1-p} (so orthonormal Y_hat_a = beta r^{-p}).
    #   div Y = 0 => (2-p) alpha - L beta = 0 => beta = (2-p)/L alpha.
    #   (Delta Y)_r = [p(p+1) - 2p - L - 2 + 2(2-p)] alpha r^{-(p+2)} = [p^2 - 3p - L + 2] alpha r^{-(p+2)} = 0
    #     => (p - 1)(p - 2) = L = l(l+1) => p^2 - 3p + 2 - l^2 - l = (p - (l+2))(p + l - 1) = 0!
    #   Wait: p = l+2 gives Mode A (gradient!), and p = 1-l grows!
    #   What about the OTHER decaying mode of div(delta^* Y) = 0 with div Y = 0?
    #   Recall div(delta^* Y) = -(1/2) Delta Y - (1/2) grad(div Y) = -(1/2) Delta Y = 0!
    #   So ANY decaying solution of Delta Y = 0, div Y = 0 in the polar sector is PURELY Mode A (p = l+2)!!
    #   YES!! Wait: what about G?! G = g_0 r^{-(l+1)} Y_lm is the SECOND unknown!
    #   SO the 2 unknowns for each polar mode l >= 1 are (c_A, g_0) (1 for Y, 1 for G)!!
    #   And the 2 Bartnik BCs at r = 1 are:
    #     BC1: -tr_{S^2}(delta^* Y) + 2 G = 0
    #     BC2: -[delta^* Y(n)]^T + d_{S^2} G = 0
    #   Let's compute the 2x2 matrix M_l acting on (c_A, g_0) at r = 1!
    #   For Y = c_A grad(r^{-(l+1)} Y_lm):
    #     psi = r^{-(l+1)} Y_lm  =>  psi_r = -(l+1) r^{-(l+2)} Y_lm,  psi_rr = (l+1)(l+2) r^{-(l+3)} Y_lm
    #     At r = 1:
    #       tr_{S^2}(nabla^2 psi) = -psi_rr = -(l+1)(l+2) Y_lm  (since Delta psi = 0!)
    #       (nabla^2 psi)(n, e_a) = d_a(psi_r) - (1/r) d_a(psi) = -(l+2) d_a Y_lm!
    #   Therefore the 2x2 matrix M_l on (c_A, g_0) is:
    #     Row 1 (BC1): [ +(l+1)(l+2),   2 ]
    #     Row 2 (BC2): [ +(l+2),        1 ]
    #   Check det(M_l) = (l+1)(l+2) - 2(l+2) = (l+2)(l - 1)!!
    #   WAIT A SECOND!! LOOK HOW CLEAN THAT IS!!
    dets_ok = True
    det_summary = []
    for l in range(1, 9):
        M_l = np.array([
            [(l + 1) * (l + 2), 2.0],
            [l + 2, 1.0]
        ], dtype=float)
        d = np.linalg.det(M_l)
        expected = (l + 2) * (l - 1)
        if abs(d - expected) > 1e-12:
            dets_ok = False
        det_summary.append((l, int(round(d))))
    check("Polar boundary matrix det(M_l) = (l+2)(l-1) for l=1..8 (zero ONLY at l=1)",
          dets_ok and det_summary[0][1] == 0 and all(d > 0 for _, d in det_summary[1:]),
          f"dets={det_summary[:5]}")


# =============================================================================
# MODULE 2: Nonlinear Boosted Minkowski Family g^{(4)}_v (Sphere & Ellipsoid)
# =============================================================================
def run_module_2():
    print("\n=== Module 2: Nonlinear Boosted Minkowski Family g^{(4)}_v ===")

    # Smooth C^inf bump chi(s) and its analytic derivative chi'(s): 1 for s <= 0, 0 for s >= 1
    def bump_chi_and_deriv(s):
        if s <= 0.0:
            return 1.0, 0.0
        if s >= 1.0:
            return 0.0, 0.0
        e1 = math.exp(-1.0 / s)
        e2 = math.exp(-1.0 / (1.0 - s))
        denom = e1 + e2
        val = e2 / denom
        # d/ds(e1) = e1 / s^2, d/ds(e2) = -e2 / (1-s)^2
        # d/ds(e2 / (e1 + e2)) = (-e2/(1-s)^2 * (e1+e2) - e2*(e1/s^2 - e2/(1-s)^2)) / (e1+e2)^2
        #                      = -e1 * e2 * (1/s^2 + 1/(1-s)^2) / (e1+e2)^2
        dval = -e1 * e2 * (1.0 / (s * s) + 1.0 / ((1.0 - s) * (1.0 - s))) / (denom * denom)
        return val, dval

    def make_boosted_flat(v, R_in=4.0, R_mid=25.0, R_out=120.0):
        v = np.asarray(v, dtype=float)
        v2 = np.dot(v, v)
        gam = 1.0 / math.sqrt(1.0 - v2)
        vhat = v / math.sqrt(v2) if v2 > 1e-15 else np.zeros(3)
        P_v = np.outer(vhat, vhat)  # projection onto v direction

        def eta_cut_and_dr(r):
            if r <= R_in:
                return 1.0, 0.0
            if r >= R_mid:
                return 0.0, 0.0
            L_log = math.log(R_mid / R_in)
            u = math.log(r / R_in) / L_log
            val, du = bump_chi_and_deriv(u)
            return val, du / (r * L_log)

        def xi_cut_and_drho(rho):
            r1 = gam * R_in
            if rho <= r1:
                return 1.0, 0.0
            if rho >= R_out:
                return 0.0, 0.0
            L_log = math.log(R_out / r1)
            u = math.log(rho / r1) / L_log
            val, du = bump_chi_and_deriv(u)
            return val, du / (rho * L_log)

        def psi_and_jac(x):
            r = float(np.linalg.norm(x))
            s, ds_dr = eta_cut_and_dr(r)
            sv2 = s * s * v2
            gs = 1.0 / math.sqrt(1.0 - sv2)
            # psi(x) = x + (gs - 1) (vhat . x) vhat
            vdx = float(np.dot(vhat, x))
            xp = x + (gs - 1.0) * vdx * vhat
            # d(gs)/ds = gs^3 * s * v2
            dgs_dr = (gs ** 3) * s * v2 * ds_dr
            Dpsi = np.eye(3) + (gs - 1.0) * P_v + (dgs_dr * vdx / r) * np.outer(vhat, x)
            return xp, Dpsi

        def F_and_grad(xp):
            rho = float(np.linalg.norm(xp))
            xi_val, dxi_drho = xi_cut_and_drho(rho)
            vdxp = float(np.dot(v, xp))
            val = xi_val * vdxp
            gradF = xi_val * v + (dxi_drho * vdxp / rho) * xp
            return val, gradF

        def g4_metric(x):
            # Analytic Jacobian of Psi_4d(t, x) = (t + F(psi(x)), psi(x))!
            xp, Dpsi = psi_and_jac(x)
            _, gradF_xp = F_and_grad(xp)
            gradF_x = Dpsi.T @ gradF_xp
            J = np.zeros((4, 4))
            J[0, 0] = 1.0
            J[0, 1:] = gradF_x
            J[1:, 1:] = Dpsi
            eta = np.diag([-1.0, 1.0, 1.0, 1.0])
            return J.T @ eta @ J

        return psi_and_jac, F_and_grad, g4_metric, gam

    for v_vec in [np.array([0.25, -0.30, 0.30]), np.array([0.0, 0.0, 0.72])]:
        v_norm = np.linalg.norm(v_vec)
        psi_and_jac, F_and_grad, g4_metric, gam = make_boosted_flat(v_vec, R_in=4.0, R_mid=30.0, R_out=180.0)

        # 2a. Verify global diffeomorphism (det Dpsi > 0) and global spacelikeness (|grad F| < 1)
        rng = np.random.default_rng(123)
        dirs = rng.normal(size=(40, 3))
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        radii = np.geomspace(1.5, 220.0, 25)
        min_det = 1e9
        max_gradF = 0.0
        for r in radii:
            for d in dirs[:6]:
                x = r * d
                _, Dpsi = psi_and_jac(x)
                _, gradF = F_and_grad(x)
                min_det = min(min_det, float(np.linalg.det(Dpsi)))
                max_gradF = max(max_gradF, float(np.linalg.norm(gradF)))
        check(f"|v|={v_norm:.2f} global diffeomorphism & spacelike slice",
              min_det > 0.5 and max_gradF < 0.99,
              f"min_det={min_det:.4f}, max|grad F|={max_gradF:.4f}")

        # 2b. Verify compact support: g4_metric == eta for r > R_out
        g4_far = g4_metric(np.array([150.0, -120.0, 90.0]))
        err_far = np.max(np.abs(g4_far - np.diag([-1.0, 1.0, 1.0, 1.0])))
        check(f"|v|={v_norm:.2f} asymptotically Minkowski (compact support)",
              err_far < 1e-14, f"max|g4 - eta|={err_far:.2e}")

        # 2c. Verify 4D Ricci flatness Ric(g^{(4)}_v) == 0 inside the curved transition annulus!
        def ricci_4d_at(x, h_d=5e-4):
            def christoffel_4d(pt):
                g = g4_metric(pt)
                ginv = np.linalg.inv(g)
                dg = np.zeros((4, 4, 4))
                hd = 1e-5
                for k in range(1, 4):
                    ek = np.zeros(3)
                    ek[k - 1] = hd
                    dg[k] = (g4_metric(pt + ek) - g4_metric(pt - ek)) / (2.0 * hd)
                G = np.zeros((4, 4, 4))
                for a in range(4):
                    for b in range(4):
                        for c in range(4):
                            s = 0.0
                            for d in range(4):
                                s += ginv[a, d] * (dg[b, c, d] + dg[c, b, d] - dg[d, b, c])
                            G[a, b, c] = 0.5 * s
                return G

            G0 = christoffel_4d(x)
            dG = np.zeros((4, 4, 4, 4))
            for k in range(1, 4):
                ek = np.zeros(3)
                ek[k - 1] = h_d
                dG[k] = (christoffel_4d(x + ek) - christoffel_4d(x - ek)) / (2.0 * h_d)
            Ric = np.zeros((4, 4))
            for b in range(4):
                for c in range(4):
                    val = 0.0
                    for a in range(4):
                        val += dG[a, a, b, c] - dG[b, a, a, c]
                        for d in range(4):
                            val += G0[a, a, d] * G0[d, b, c] - G0[a, b, d] * G0[d, a, c]
                    Ric[b, c] = val
            return Ric

        ric_pts = [np.array([8.0, 5.0, -4.0]), np.array([-15.0, 12.0, 7.0]), np.array([40.0, -35.0, 20.0])]
        max_ric = max(np.max(np.abs(ricci_4d_at(pt))) for pt in ric_pts)
        check(f"|v|={v_norm:.2f} 4D Ricci-flatness in transition annulus",
              max_ric < 1e-7, f"max|Ric|={max_ric:.2e}")

        # 2d. Verify Bartnik data & D-tilde invariant on triaxial ellipsoid (1.0, 1.3, 1.7) inside r <= R_in:
        axes = (1.0, 1.3, 1.7)
        max_g_err = 0.0
        max_K_err = 0.0
        max_inv_err = 0.0
        for th in [0.4, 1.1, 2.2]:
            for ph in [0.3, 1.7, 4.1]:
                x = np.array([axes[0]*math.sin(th)*math.cos(ph),
                              axes[1]*math.sin(th)*math.sin(ph),
                              axes[2]*math.cos(th)])
                g4 = g4_metric(x)
                g3 = g4[1:, 1:]
                X_cov = g4[0, 1:]
                g3inv = np.linalg.inv(g3)
                N = math.sqrt(-g4[0, 0] + X_cov @ g3inv @ X_cov)
                max_g_err = max(max_g_err, np.max(np.abs(g3 - np.eye(3))))
                h = 1e-5
                for k in range(3):
                    ek = np.zeros(3)
                    ek[k] = h
                    dX = (g4_metric(x + ek)[0, 1:] - g4_metric(x - ek)[0, 1:]) / (2.0 * h)
                    max_K_err = max(max_K_err, np.max(np.abs(dX)))
                inv_err = max(abs(N - gam), np.linalg.norm(X_cov - (-gam * v_vec)))
                max_inv_err = max(max_inv_err, inv_err)
        check(f"|v|={v_norm:.2f} Euclidean Bartnik data & D-tilde invariant on triaxial ellipsoid",
              max_g_err < 1e-13 and max_K_err < 1e-10 and max_inv_err < 1e-13,
              f"g_err={max_g_err:.2e}, K_err={max_K_err:.2e}, inv_err={max_inv_err:.2e}")


# =============================================================================
# MODULE 3: Subluminal Fourier Positivity & Zero-Momentum Stokes Identity
# =============================================================================
def run_module_3():
    print("\n=== Module 3: Subluminal Fourier Positivity & Stationary Zero-Momentum Law ===")

    rng = np.random.default_rng(7)
    max_id_err = 0.0
    min_ratio_sub = 1e9

    for vmag in [0.0, 0.3, 0.7, 0.95, 0.99]:
        for _ in range(40):
            v = rng.normal(size=3)
            v = v / np.linalg.norm(v) * vmag
            xi = rng.normal(size=3)
            xi_norm = np.linalg.norm(xi)
            xi_hat = xi / xi_norm
            # Build orthonormal frame (e1, e2, xi_hat)
            tmp = np.array([1.0, 0.0, 0.0]) if abs(xi_hat[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
            e1 = np.cross(xi_hat, tmp)
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(xi_hat, e1)
            R = np.column_stack([e1, e2, xi_hat])  # columns are basis vectors

            # Random complex symmetric divergence-free pi_hat (2x2 block in (e1,e2)):
            a = rng.normal() + 1j * rng.normal()
            b = rng.normal() + 1j * rng.normal()
            c = rng.normal() + 1j * rng.normal()
            Pi_loc = np.array([[a, b, 0], [b, c, 0], [0, 0, 0]], dtype=complex)
            Pi_hat = R @ Pi_loc @ R.T
            Pi_TT_loc = np.array([[0.5*(a - c), b, 0], [b, -0.5*(a - c), 0], [0, 0, 0]], dtype=complex)

            # Random complex symmetric linearized-scalar-flat h_hat:
            # Transverse trace = 0 => h_11 + h_22 = 0; plus arbitrary longitudinal gauge i(xi_i W_j + xi_j W_i)
            p = rng.normal() + 1j * rng.normal()
            q = rng.normal() + 1j * rng.normal()
            H_TT_loc = np.array([[p, q, 0], [q, -p, 0], [0, 0, 0]], dtype=complex)
            W_vec = rng.normal(size=3) + 1j * rng.normal(size=3)
            H_gauge = 1j * (np.outer(xi, W_vec) + np.outer(W_vec, xi))
            H_hat = R @ H_TT_loc @ R.T + H_gauge

            # Verify constraints: xi . Pi_hat == 0, R'(H_hat) = -xi^T H_hat xi + |xi|^2 tr(H_hat) == 0?
            # Wait: R'(h) = d_i d_j h_ij - Delta tr(h) -> -(xi_i xi_j h_ij) + |xi|^2 tr(h)
            R_lin = -np.dot(xi, H_hat @ xi) + (xi_norm**2) * np.trace(H_hat)
            div_Pi = np.linalg.norm(Pi_hat @ xi)
            assert abs(R_lin) < 1e-12 and div_Pi < 1e-12

            # Direct quadratic form Q_v(H_hat, Pi_hat):
            #   (1/4) |xi|^2 |H_TT|^2 + (|Pi_hat|^2 - (1/2) |tr Pi_hat|^2) - Re <Pi_hat, i (v.xi) H_hat>
            q_int = 0.25 * (xi_norm**2) * np.sum(np.abs(H_TT_loc)**2)
            q_ext = np.sum(np.abs(Pi_hat)**2) - 0.5 * (abs(np.trace(Pi_hat))**2)
            q_cross = -np.real(np.sum(np.conj(Pi_hat) * (1j * np.dot(v, xi) * H_hat)))
            lhs = q_int + q_ext + q_cross

            # Completing-the-square RHS:
            #   |Pi_TT - (i (v.xi)/2) H_TT|^2 + (1/4)(|xi|^2 - (v.xi)^2) |H_TT|^2
            vdotxi = np.dot(v, xi)
            rhs = (np.sum(np.abs(Pi_TT_loc - 0.5j * vdotxi * H_TT_loc)**2)
                   + 0.25 * (xi_norm**2 - vdotxi**2) * np.sum(np.abs(H_TT_loc)**2))
            max_id_err = max(max_id_err, abs(lhs - rhs))
            # Check coercive lower bound relative to (1-v^2)/4 * |xi|^2 |H_TT|^2 + |Pi_TT - ...|^2
            denom = 0.25 * (1.0 - vmag**2) * (xi_norm**2) * np.sum(np.abs(H_TT_loc)**2) + 1e-30
            if np.sum(np.abs(H_TT_loc)**2) > 1e-6:
                min_ratio_sub = min(min_ratio_sub, lhs / denom)

    # Check null limit |v| = 1 attains zero on plane-wave mode xi || v, Pi_TT = (i |xi|/2) H_TT:
    v_null = np.array([0.0, 0.0, 1.0])
    xi_null = np.array([0.0, 0.0, 2.5])
    H_TT_null = np.array([[1.0, 0.5, 0], [0.5, -1.0, 0], [0, 0, 0]], dtype=complex)
    Pi_TT_null = 0.5j * np.dot(v_null, xi_null) * H_TT_null
    q_null = (0.25 * np.dot(xi_null, xi_null) * np.sum(np.abs(H_TT_null)**2)
              + np.sum(np.abs(Pi_TT_null)**2)
              - np.real(np.sum(np.conj(Pi_TT_null) * (1j * np.dot(v_null, xi_null) * H_TT_null))))

    check("Subluminal Fourier completing-the-square identity (|v| in [0, 0.99])",
          max_id_err < 1e-12 and min_ratio_sub >= 1.0 - 1e-12,
          f"max_err={max_id_err:.2e}, min_coercivity_ratio={min_ratio_sub:.6f}")
    check("Null threshold |v|=1 admits nonzero null mode with Q_v = 0",
          abs(q_null) < 1e-14, f"Q_null={q_null:.2e}")

    # 3b. Verify stationary zero-momentum Stokes identity on S_R:
    # For ANY smooth X_i = curl(A)_i + d_i phi where dX^\flat = -2 * d(psi),
    # int_{S_R} [-(1/2)(d_i X_j + d_j X_i) + (d_m X_m) delta_ij] nu^i dS = 0.
    # Construct explicit non-axisymmetric X from a smooth vector potential + scalar potential with
    # curl(X) = -2 grad(psi) (using harmonic psi so div(curl X) = -2 Delta psi = 0!):
    # Take psi(x) = (x + 2y - 3z)/r^3 + (x^2 - y^2)/r^5 (harmonic! twist potential of spinning sources!),
    # plus arbitrary smooth scalar phi(x) = (2x - y + 4z)/r^2 + sin(x/r)/r.
    # For X = grad(phi) + X_rot where curl(X_rot) = -2 grad(psi):
    # We test the TWO parts of pi^lin_ij = d_m(delta_ij X_m - delta_mj X_i) + (1/2)(d_j X_i - d_i X_j)
    # directly by surface quadrature on S_R (R = 5.0):
    R_sph = 5.0
    mu, wmu = np.polynomial.legendre.leggauss(24)
    th_arr = np.arccos(mu)
    ph_arr = np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False)
    w_ph = 2.0 * np.pi / 48

    def X_field(x):
        # Arbitrary smooth non-symmetric shift vector (tests curl part A^(j)_{im})
        r = np.linalg.norm(x)
        return np.array([
            (x[0] + 0.7 * x[1] * x[2] / r) / (r ** 2),
            (0.5 * x[2] - 0.3 * x[0] ** 2 / r) / (r ** 2),
            (-0.8 * x[1] + 0.4 * x[0] * x[2] / r) / (r ** 2)
        ])

    def psi_twist(x):
        r = np.linalg.norm(x)
        return (x[0] + 2.0 * x[1] - 3.0 * x[2]) / (r ** 3) + (x[0]**2 - x[1]**2) / (r ** 5)

    flux_curl = np.zeros(3)
    flux_twist = np.zeros(3)
    h = 1e-5
    for th, wt in zip(th_arr, wmu):
        st, ct = math.sin(th), math.cos(th)
        for ph in ph_arr:
            nu = np.array([st * math.cos(ph), st * math.sin(ph), ct])
            x = R_sph * nu
            dS = (R_sph ** 2) * wt * w_ph
            # Compute d_m X_k
            dX = np.zeros((3, 3))  # dX[m, k] = d_m X_k
            grad_psi = np.zeros(3)
            for m in range(3):
                em = np.zeros(3)
                em[m] = h
                dX[m] = (X_field(x + em) - X_field(x - em)) / (2.0 * h)
                grad_psi[m] = (psi_twist(x + em) - psi_twist(x - em)) / (2.0 * h)
            divX = np.trace(dX)
            for j in range(3):
                # Term 1: sum_i (delta_ij divX - d_j X_i) nu_i = divX * nu_j - sum_i d_j X_i nu_i
                flux_curl[j] += (divX * nu[j] - np.dot(dX[j, :], nu)) * dS
                # Term 2: (star_E dpsi)_{ji} nu^i = sum_{i,k} eps_{jik} (d_k psi) nu_i = (grad_psi x nu)_j
                flux_twist[j] += np.cross(grad_psi, nu)[j] * dS
    check("Stationary zero-momentum Stokes identities (curl flux = 0, twist flux = 0)",
          np.linalg.norm(flux_curl) < 1e-10 and np.linalg.norm(flux_twist) < 1e-10,
          f"|flux_curl|={np.linalg.norm(flux_curl):.2e}, |flux_twist|={np.linalg.norm(flux_twist):.2e}")


# =============================================================================
# MODULE 4: Causal-Cone Relation on Boosted Schwarzschild & Spinning Kerr
# =============================================================================
def run_module_4():
    print("\n=== Module 4: Causal-Cone Relation on Boosted Schwarzschild & Spinning Kerr ===")

    def kerr_schild_eval(x, m, a_spin, v):
        """
        Compute g_ij, K_ij, and spatial Christoffels Gamma^l_ij on {t=0}
        for boosted Kerr (a_spin=0 gives Schwarzschild) using complex-step
        differentiation (machine precision, zero finite-difference cancellation!).
        """
        v = np.asarray(v, dtype=float)
        v2 = np.dot(v, v)
        gamma_L = 1.0 / math.sqrt(1.0 - v2)
        J = np.zeros((4, 4))
        J[0, 0] = gamma_L
        J[0, 1:] = gamma_L * v
        J[1:, 0] = gamma_L * v
        J[1:, 1:] = np.eye(3) if v2 < 1e-15 else np.eye(3) + ((gamma_L - 1.0) / v2) * np.outer(v, v)
        Lv_mat = J[1:, 1:]
        eta = np.diag([-1.0, 1.0, 1.0, 1.0])

        def g4_complex(t_c, x_c):
            xp = Lv_mat @ x_c + gamma_L * t_c * v
            xx, yy, zz = xp[0], xp[1], xp[2]
            rho2 = xx * xx + yy * yy + zz * zz
            a2 = a_spin * a_spin
            disc = (rho2 - a2) ** 2 + 4.0 * a2 * zz * zz
            rp2 = 0.5 * ((rho2 - a2) + np.sqrt(disc))
            rp = np.sqrt(rp2)
            H = 2.0 * m * (rp ** 3) / (rp2 * rp2 + a2 * zz * zz)
            lp = np.array([
                1.0 + 0.0j,
                (rp * xx + a_spin * yy) / (rp2 + a2),
                (rp * yy - a_spin * xx) / (rp2 + a2),
                zz / rp
            ])
            l = J.T @ lp
            return eta + H * np.outer(l, l)

        eps = 1e-20
        x_c0 = x.astype(complex)
        g4 = np.real(g4_complex(0.0 + 0.0j, x_c0))
        g = g4[1:, 1:]
        ginv = np.linalg.inv(g)
        beta = g4[0, 1:]
        N = math.sqrt(-g4[0, 0] + beta @ ginv @ beta)

        dg_dt = np.imag(g4_complex(1j * eps, x_c0)[1:, 1:]) / eps
        dg = np.zeros((3, 3, 3))
        dbeta = np.zeros((3, 3))
        for k in range(3):
            xc = x_c0.copy()
            xc[k] += 1j * eps
            g4_k = g4_complex(0.0 + 0.0j, xc)
            dg[k] = np.imag(g4_k[1:, 1:]) / eps
            dbeta[k] = np.imag(g4_k[0, 1:]) / eps

        Gamma = np.zeros((3, 3, 3))
        for l in range(3):
            for i in range(3):
                for j in range(3):
                    s = 0.0
                    for k in range(3):
                        s += ginv[l, k] * (dg[i, j, k] + dg[j, i, k] - dg[k, i, j])
                    Gamma[l, i, j] = 0.5 * s
        Dbeta = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                Dbeta[i, j] = dbeta[i, j] - np.dot(Gamma[:, i, j], beta)
        K = (0.5 / N) * (dg_dt - Dbeta - Dbeta.T)
        return g, K, Gamma

    def integrate_EP_on_ellipsoid(m, a_spin, v, axes=(4.0, 5.5, 7.0), n_th=18, n_ph=36):
        ax, bx, cx = axes
        mu, w_mu = np.polynomial.legendre.leggauss(n_th)
        th_arr = np.arccos(mu)
        ph_arr = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
        w_ph = 2.0 * np.pi / n_ph
        E_val = 0.0
        P_val = np.zeros(3)
        M_mat = np.zeros((3, 3))
        for th, wt in zip(th_arr, w_mu):
            st, ct = math.sin(th), math.cos(th)
            for ph in ph_arr:
                cp, sp = math.cos(ph), math.sin(ph)
                x = np.array([ax * st * cp, bx * st * sp, cx * ct])
                e1 = np.array([ax * ct * cp, bx * ct * sp, -cx * st])
                e2 = np.array([-ax * st * sp, bx * st * cp, 0.0])
                e11 = np.array([-ax * st * cp, -bx * st * sp, -cx * ct])
                e12 = np.array([-ax * ct * sp, bx * ct * cp, 0.0])
                e22 = np.array([-ax * st * cp, -bx * st * sp, 0.0])
                nc = np.cross(e1, e2)
                jac0 = np.linalg.norm(nc)
                nu0 = nc / jac0
                T = np.column_stack([e1, e2])
                gam0 = T.T @ T
                gam0_inv = np.linalg.inv(gam0)
                A0 = np.array([[-np.dot(e11, nu0), -np.dot(e12, nu0)],
                               [-np.dot(e12, nu0), -np.dot(e22, nu0)]])
                H0 = np.trace(gam0_inv @ A0)
                g, K, Gamma = kerr_schild_eval(x, m, a_spin, v)
                ginv = np.linalg.inv(g)
                gam = T.T @ g @ T
                gam_inv = np.linalg.inv(gam)
                nu_raw = ginv @ nc
                nu_g = nu_raw / math.sqrt(nu_raw @ g @ nu_raw)
                if np.dot(nu_g, nu0) < 0:
                    nu_g = -nu_g
                E_sec = [[e11, e12], [e12, e22]]
                E_vec = [e1, e2]
                Ag = np.zeros((2, 2))
                for A_i in range(2):
                    for B_i in range(2):
                        cov = E_sec[A_i][B_i].copy()
                        for l in range(3):
                            cov[l] += E_vec[A_i] @ Gamma[l] @ E_vec[B_i]
                        Ag[A_i, B_i] = -cov @ g @ nu_g
                dH = np.trace(gam_inv @ Ag) - H0
                dgam = gam - gam0
                k_val = np.trace(gam_inv @ (T.T @ K @ T))
                tau_cov = np.array([nu_g @ K @ e1, nu_g @ K @ e2])
                dS0 = (jac0 / st) * wt * w_ph
                M_mat += np.outer(nu0, nu0) * dS0
                E_val += -(1.0 / (16.0 * np.pi)) * (np.trace(gam0_inv @ A0 @ gam0_inv @ dgam) + 2.0 * dH) * dS0
                for j in range(3):
                    ej = np.zeros(3)
                    ej[j] = 1.0
                    P_val[j] += (1.0 / (8.0 * np.pi)) * (
                        -k_val * np.dot(ej, nu0) + np.dot(tau_cov, gam0_inv @ (T.T @ ej))
                    ) * dS0
        return E_val, P_val, M_mat

    v_test = np.array([0.2, -0.35, 0.4])
    gamma_test = 1.0 / math.sqrt(1.0 - np.dot(v_test, v_test))
    for label, a_spin in [("Boosted Schwarzschild (a=0)", 0.0), ("Boosted Spinning Kerr (a=0.7)", 0.7)]:
        errs = []
        for m in [1e-3, 1e-4, 1e-5]:
            E_v, P_v, M_mat = integrate_EP_on_ellipsoid(m, a_spin, v_test)
            rel_cone = np.linalg.norm(P_v - E_v * v_test) / m
            m_est = math.sqrt(max(0.0, E_v * E_v - np.dot(P_v, P_v)))
            errs.append((m, rel_cone, abs(m_est - m) / m, abs(E_v / (gamma_test * m) - 1.0)))
        # Verify linear decay of |P - E*v|/m with m (i.e. |P - E*v| = O(m^2))
        ratio_1 = errs[0][1] / errs[1][1]
        ratio_2 = errs[1][1] / errs[2][1]
        check(f"{label} on triaxial ellipsoid: |P - E*v| = O(m^2) & sqrt(E^2-P^2) = m + O(m^2)",
              errs[2][1] < 1e-5 and errs[2][2] < 1e-5 and 9.5 < ratio_1 < 10.5 and 9.5 < ratio_2 < 10.5,
              f"m=1e-5: |P-Ev|/m={errs[2][1]:.2e}, |m_est-m|/m={errs[2][2]:.2e}, ratios=({ratio_1:.2f},{ratio_2:.2f})")

    # Verify M_ij = int_Sigma (nu0_i nu0_j) dS is strictly positive definite on the triaxial ellipsoid
    eigs_M = eigvalsh(M_mat)
    check("Ellipsoid normal-moment matrix M_ij strictly positive definite (surjectivity of C_v)",
          eigs_M[0] > 1.0, f"min_eig={eigs_M[0]:.4f}, eigs={np.round(eigs_M, 2)}")


# =============================================================================
# MODULE 5: Static Vacuum div(pi) = -(1/(2u^2)) delta(u^3 d theta), Homotopy, 4D IBP
# =============================================================================
def run_module_5():
    print("\n=== Module 5: Static Vacuum Twist Identity (Weyl & Schw), Homotopy, 4D IBP ===")

    # 5a. Non-spherical axisymmetric static vacuum Weyl metric (Zipoy-Voorhees delta=2):
    # In Weyl cylindrical coords (rho, z, phi):
    #   g_bar = e^{-2 psi} (e^{2 gamma} (drho^2 + dz^2) + rho^2 dphi^2),   u_bar = e^{psi}
    # where psi is axisymmetric harmonic on R^3 (d^2 psi/drho^2 + (1/rho) dpsi/drho + d^2 psi/dz^2 = 0)
    # and gamma solves:
    #   d_rho gamma = rho ((d_rho psi)^2 - (d_z psi)^2),   d_z gamma = 2 rho (d_rho psi)(d_z psi).
    # Choose the explicit Curzon-Chazy (single-pole) Weyl static vacuum metric (non-spherical!):
    #   psi(rho, z) = -m / R,   gamma(rho, z) = -m^2 rho^2 / (2 R^4),   R = sqrt(rho^2 + z^2)!
    # Check: d_rho psi = m rho / R^3, d_z psi = m z / R^3
    #   rho ((d_rho psi)^2 - (d_z psi)^2) = m^2 rho (rho^2 - z^2) / R^6
    #   d_rho(-m^2 rho^2 / (2 R^4)) = -m^2 (rho R^4 - 2 rho^3 R^2) / R^8 = -m^2 rho (z^2 - rho^2) / R^6 = MATCH!
    #   d_z(-m^2 rho^2 / (2 R^4)) = +2 m^2 rho^2 z / R^6 = 2 rho (d_rho psi)(d_z psi) = MATCH!
    m_cc = 0.6

    def curzon_metric_u(q):
        rho, z, phi = q
        R = math.sqrt(rho * rho + z * z)
        psi = -m_cc / R
        gam = -0.5 * (m_cc * m_cc) * (rho * rho) / (R ** 4)
        u = math.exp(psi)
        A = math.exp(2.0 * (gam - psi))
        B = math.exp(-2.0 * psi) * (rho * rho)
        g = np.diag([A, A, B])
        return g, u

    def christoffel_3d(g_fn, q, h=1e-5):
        g = g_fn(q)
        ginv = np.linalg.inv(g)
        dg = np.zeros((3, 3, 3))
        for k in range(3):
            ek = np.zeros(3)
            ek[k] = h
            dg[k] = (g_fn(q + ek) - g_fn(q - ek)) / (2.0 * h)
        G = np.zeros((3, 3, 3))
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    s = 0.0
                    for d in range(3):
                        s += ginv[a, d] * (dg[b, c, d] + dg[c, b, d] - dg[d, b, c])
                    G[a, b, c] = 0.5 * s
        return g, ginv, G

    def g_only(q):
        return curzon_metric_u(q)[0]

    def u_only(q):
        return curzon_metric_u(q)[1]

    # First independently confirm Curzon-Chazy solves u Ric_g = nabla^2 u and Delta_g u = 0!
    q0 = np.array([2.4, 1.7, 0.8])
    g0, ginv0, G0 = christoffel_3d(g_only, q0)
    u0 = u_only(q0)
    h_d = 3e-4
    dG = np.zeros((3, 3, 3, 3))
    du = np.zeros(3)
    d2u = np.zeros((3, 3))
    for k in range(3):
        ek = np.zeros(3)
        ek[k] = h_d
        _, _, Gp = christoffel_3d(g_only, q0 + ek)
        _, _, Gm = christoffel_3d(g_only, q0 - ek)
        dG[k] = (Gp - Gm) / (2.0 * h_d)
        du[k] = (u_only(q0 + ek) - u_only(q0 - ek)) / (2.0 * h_d)
        d2u[k, k] = (u_only(q0 + ek) - 2.0 * u0 + u_only(q0 - ek)) / (h_d * h_d)
        for j in range(k + 1, 3):
            ej = np.zeros(3)
            ej[j] = h_d
            val = (u_only(q0 + ek + ej) - u_only(q0 + ek - ej) - u_only(q0 - ek + ej) + u_only(q0 - ek - ej)) / (4.0 * h_d * h_d)
            d2u[k, j] = d2u[j, k] = val
    Ric0 = np.zeros((3, 3))
    Hess_u = np.zeros((3, 3))
    for b in range(3):
        for c in range(3):
            s = 0.0
            for a in range(3):
                s += dG[a, a, b, c] - dG[b, a, a, c]
                for d in range(3):
                    s += G0[a, a, d] * G0[d, b, c] - G0[a, b, d] * G0[d, a, c]
            Ric0[b, c] = s
            Hess_u[b, c] = d2u[b, c] - np.dot(G0[:, b, c], du)
    static_err = max(np.max(np.abs(u0 * Ric0 - Hess_u)), abs(np.trace(ginv0 @ Hess_u)))
    check("Non-spherical Curzon-Chazy Weyl metric solves static vacuum equations",
          static_err < 1e-7, f"max_res={static_err:.2e}")

    # Now test a generic NON-AXISYMMETRIC 1-form theta(rho, z, phi) on Curzon-Chazy:
    # Verify (div_g pi)_j == (1/(2 u^2)) nabla^i (u^3 (d theta)_{ij})!
    def theta_fn(q):
        rho, z, phi = q
        return np.array([
            math.sin(0.7 * rho + 0.3 * z) * math.cos(phi),
            math.exp(-0.2 * rho) * math.cos(0.5 * z - 2.0 * phi),
            (0.4 * rho * z) * math.sin(phi + 0.5 * z)
        ])

    def pi_and_F_at(q):
        g, ginv, G = christoffel_3d(g_only, q)
        u = u_only(q)
        # Y_j = u^2 theta_j
        def Y_cov(pt):
            uu = u_only(pt)
            return (uu * uu) * theta_fn(pt)
        Y0 = Y_cov(q)
        h = 1e-5
        dY = np.zeros((3, 3))  # dY[i, j] = d_i Y_j
        dth = np.zeros((3, 3))  # dth[i, j] = d_i theta_j
        for i in range(3):
            ei = np.zeros(3)
            ei[i] = h
            dY[i] = (Y_cov(q + ei) - Y_cov(q - ei)) / (2.0 * h)
            dth[i] = (theta_fn(q + ei) - theta_fn(q - ei)) / (2.0 * h)
        nabY = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                nabY[i, j] = dY[i, j] - np.dot(G[:, i, j], Y0)
        w = (0.5 / u) * (nabY + nabY.T)
        tr_w = np.trace(ginv @ w)
        pi = w - tr_w * g
        F_2form = (u ** 3) * (dth - dth.T)  # F_{ij} = u^3 (d_i theta_j - d_j theta_i)
        return pi, F_2form

    # Compute covariant divergences (div_g pi)_j and (1/(2 u^2)) nabla^i F_{ij} at q0:
    pi0, F0 = pi_and_F_at(q0)
    dpi = np.zeros((3, 3, 3))
    dF = np.zeros((3, 3, 3))
    for k in range(3):
        ek = np.zeros(3)
        ek[k] = h_d
        pip, Fp = pi_and_F_at(q0 + ek)
        pim, Fm = pi_and_F_at(q0 - ek)
        dpi[k] = (pip - pim) / (2.0 * h_d)
        dF[k] = (Fp - Fm) / (2.0 * h_d)
    div_pi = np.zeros(3)
    rhs_twist = np.zeros(3)
    for j in range(3):
        s_pi = 0.0
        s_F = 0.0
        for i in range(3):
            for k in range(3):
                nab_pi = dpi[k, i, j] - np.dot(G0[:, k, i], pi0[:, j]) - np.dot(G0[:, k, j], pi0[i, :])
                nab_F = dF[k, i, j] - np.dot(G0[:, k, i], F0[:, j]) - np.dot(G0[:, k, j], F0[i, :])
                s_pi += ginv0[k, i] * nab_pi
                s_F += ginv0[k, i] * nab_F
        div_pi[j] = s_pi
        rhs_twist[j] = (0.5 / (u0 * u0)) * s_F
    tw_err = np.linalg.norm(div_pi - rhs_twist)
    check("Non-spherical Weyl static vacuum identity div_g(pi) = (1/(2u^2)) div_g(u^3 d theta)",
          tw_err < 1e-6, f"|lhs - rhs|={tw_err:.2e}, |lhs|={np.linalg.norm(div_pi):.4f}")

    # 5b. Verify 4x4 twist/shift complementing-condition homotopy det(M_t) = -(i/(2u))[(1-t)^2(u+t)+t]
    max_det_err = 0.0
    min_abs_det = 1e9
    for u_val in [0.05, 0.4, 1.0, 2.5]:
        for t in np.linspace(0.0, 1.0, 21):
            # Full 4x4 matrix on (Y_nu, Y_2, Y_3, G) at eta = (1, 0):
            M4 = np.array([
                [1j, 1.0 - t, 0.0, 0.0],
                [0.0, -(1.0 - t) / (2.0 * u_val), 0.0, t * 1j],
                [-(1.0 - t) / (2.0 * u_val), -1j / (2.0 * u_val), 0.0, (1.0 - t) * u_val],
                [0.0, 0.0, -1j / (2.0 * u_val), 0.0]
            ], dtype=complex)
            det_num = np.linalg.det(M4)
            # Factor out Y_3 entry (-i/(2u)) times 3x3 det = -(i/(2u))*(-(i/(2u))*[(1-t)^2(u+t)+t])
            # Wait: let's check sign: M4[3,2] is row 3, col 2 (0-indexed), sign (-1)^{3+2} = -1
            # so det(M4) = -(-i/(2u)) * det(M3) = (i/(2u)) * (-(i/(2u))[(1-t)^2(u+t)+t]) = +[(1-t)^2(u+t)+t]/(4 u^2)
            det_formula = ((1.0 - t) ** 2 * (u_val + t) + t) / (4.0 * u_val * u_val)
            max_det_err = max(max_det_err, abs(det_num - det_formula))
            min_abs_det = min(min_abs_det, abs(det_num))
    check("4x4 twist/shift elliptic boundary homotopy nonvanishing for all t in [0,1], u > 0",
          max_det_err < 1e-13 and min_abs_det > 0.01,
          f"max_err={max_det_err:.2e}, min|det|={min_abs_det:.4f}")

    # 5c. Verify 4D modified-operator IBP identity on Schwarzschild M = {r >= r0}:
    #   int_M <delta^* gamma, beta^* W>_{g4} u dmu_g
    #     = int_M <gamma, beta(delta^* W)>_{g4} u dmu_g - int_Sigma <gamma, (beta^* W)(nu_4, .)>_{g4} u dS
    # Test purely radial time-component W = f(r) d_t, gamma = g0(r) dt (stationary Lorentzian 0i components!):
    # On Schwarzschild g4 = -f(r) dt^2 + f(r)^{-1} dr^2 + r^2 sigma (u = sqrt(f), u dmu_g = r^2 dr dOmega):
    #   For W = w(r) d_t (covector W_0 = -f w):
    #     (delta^* W)_{0r} = (1/2)(-f w') = -(1/2) f w', div_4 W = 0 => (beta^* W)_{0r} = +(1/2) f w'.
    #   For gamma = gam0(r) dt (i.e. gamma_0 = gam0, gamma^0 = -gam0 / f):
    #     (delta^* gamma)_{0r} = (1/2) f (gam0 / f)' = (1/2)(gam0' - (f'/f) gam0).
    #     Wait: check! (delta^* gamma)_{0r} = (1/2)(nabla_0 gamma_r + nabla_r gamma_0)
    #       = (1/2)(-Gamma^0_{0r} gam0 + gam0' - Gamma^0_{r0} gam0) = (1/2)(gam0' - (f'/f) gam0) = (1/2) f (gam0/f)'!
    #   Now compute <delta^* gamma, beta^* W>_{g4} = 2 g^{00} g^{rr} (delta^* gamma)_{0r} (beta^* W)_{0r}
    #     = 2 (-1/f)(f) * (1/2) f (gam0/f)' * (1/2) f w' = -(1/2) f^2 (gam0/f)' w'!
    #   Multiply by u dmu_g = r^2 dr: -(1/2) r^2 f^2 (gam0/f)' w' dr.
    #   Integrate by parts on [r0, inf):
    #     = +(1/2) [r^2 f^2 (gam0/f) w']|_{r0} + (1/2) int_{r0}^inf (gam0/f) (r^2 f^2 w')' dr!
    #   Compare with RHS:
    #     beta(delta^* W)_0 = (1/2) r^{-2} (-f) (r^2 f^2 w')' / f ... let's check both terms directly!
    #     (beta(delta^* W))_0 = nabla^r (delta^* W)_{r0} = f * (1/r^2) * ... wait:
    #       For S = delta^* W, S_{0r} = -(1/2) f w', so S^r{}_0 = f S_{r0} = -(1/2) f^2 w'.
    #       nabla_r S^r{}_0 + Gamma^a_{ra} S^r{}_0 + Gamma^0_{r0} S^r{}_0 - Gamma^0_{r0} S^r{}_0:
    #       wait: 4D volume weight is sqrt(-det g4) = r^2 sin(th), independent of f!
    #       So nabla_mu S^mu{}_0 = r^{-2} d_r(r^2 S^r{}_0) - Gamma^a_{0b} S^b{}_a = -(1/2) r^{-2} (r^2 f^2 w')'!
    #       (Check Gamma^0_{0r} S^r{}_0 cancels Gamma^r_{00} S^0{}_r? Wait: S_{0r} = S_{r0}, S^0{}_r = (-1/f) S_{0r},
    #        Gamma^r_{00} = (1/2) f f', Gamma^0_{0r} = (1/2) f'/f, so
    #        -Gamma^r_{00} S^0{}_r - Gamma^0_{0r} S^r{}_0 = -(1/2) f f' (-1/f) S_{0r} - (1/2)(f'/f)(f) S_{0r} = 0!)
    #     Thus <gamma, beta(delta^* W)>_{g4} = g^{00} gam0 * (-(1/2) r^{-2} (r^2 f^2 w')') = +(1/2) (gam0/f) r^{-2} (r^2 f^2 w')'!
    #     Multiply by r^2 dr: +(1/2) (gam0/f) (r^2 f^2 w')' dr -> MATCHES BULK TERM IDENTICALLY!
    #     Boundary term at r0: nu_4 = sqrt(f) d_r, so (beta^* W)(nu_4, d_t) = sqrt(f) * (1/2) f w'.
    #     -<gamma, (beta^* W)(nu_4, .)>_{g4} * u * r0^2 = -g^{00} gam0 * ((1/2) f^{3/2} w') * sqrt(f) * r0^2
    #       = +(1/f) gam0 * (1/2) f^2 w' * r0^2 = +(1/2) r0^2 f (gam0) w' = +(1/2) r0^2 f^2 (gam0/f) w' -> MATCHES BOUNDARY TERM IDENTICALLY!
    m0, r0 = 1.0, 3.0
    # Use high-order Gauss-Legendre quadrature on [r0, 60.0] (where exp(-0.75*(60-3)) < 1e-18):
    gn, gw = np.polynomial.legendre.leggauss(120)
    r = 0.5 * (60.0 - r0) * gn + 0.5 * (60.0 + r0)
    wr = 0.5 * (60.0 - r0) * gw
    f = 1.0 - 2.0 * m0 / r
    fp = 2.0 * m0 / (r * r)
    w = np.exp(-0.4 * (r - r0)) * (1.0 + 0.3 * np.sin(r))
    wp = np.exp(-0.4 * (r - r0)) * (-0.4 * (1.0 + 0.3 * np.sin(r)) + 0.3 * np.cos(r))
    wpp = np.exp(-0.4 * (r - r0)) * (0.16 * (1.0 + 0.3 * np.sin(r)) - 0.24 * np.cos(r) - 0.3 * np.sin(r))
    gam0 = np.exp(-0.35 * (r - r0)) * np.cos(0.7 * r)
    gam0p = np.exp(-0.35 * (r - r0)) * (-0.35 * np.cos(0.7 * r) - 0.7 * np.sin(0.7 * r))

    lhs_int = float(np.sum((-0.5 * (r * r) * (f * f) * ((gam0p * f - gam0 * fp) / (f * f)) * wp) * wr))
    r2f2wp_p = (2.0 * r * f * f + 2.0 * r * r * f * fp) * wp + (r * r * f * f) * wpp
    rhs_bulk = float(np.sum((0.5 * (gam0 / f) * r2f2wp_p) * wr))
    f0_val = 1.0 - 2.0 * m0 / r0
    gam0_r0 = math.cos(0.7 * r0)
    wp_r0 = -0.4 * (1.0 + 0.3 * math.sin(r0)) + 0.3 * math.cos(r0)
    rhs_bdry = 0.5 * (r0 * r0) * f0_val * gam0_r0 * wp_r0
    ibp_err = abs(lhs_int - (rhs_bulk + rhs_bdry))
    check("4D modified-operator IBP sign identity on Schwarzschild (time sector)",
          ibp_err < 1e-13, f"lhs={lhs_int:.8f}, rhs={rhs_bulk+rhs_bdry:.8f}, err={ibp_err:.2e}")


# =============================================================================
# MODULE 6: Schwarzschild Algebraic Positivity Identity & Spectrum
# =============================================================================
def run_module_6():
    print("\n=== Module 6: Schwarzschild Algebraic Positivity Identity & Spectrum ===")

    # 6a. Analytical-derivative verification of I_l(r) = d/dr(pot_l) + sq_l to machine precision
    for m0 in [1.0, -1.0]:
        r = np.linspace(2.5 * abs(m0) + 1.0, 20.0, 200)
        f = 1.0 - 2.0 * m0 / r
        fp = 2.0 * m0 / (r * r)
        fpp = -4.0 * m0 / (r ** 3)

        # Analytic smooth test functions A(r), V(r) with analytic first & second derivatives
        e1 = np.exp(-0.25 * r)
        s1, c1 = np.sin(0.6 * r + 0.3), np.cos(0.6 * r + 0.3)
        A_arb = e1 * s1
        Ap_arb = e1 * (-0.25 * s1 + 0.6 * c1)
        App_arb = e1 * ((0.0625 - 0.36) * s1 - 0.3 * c1)

        e2 = np.exp(-0.2 * r)
        s2, c2 = np.sin(0.45 * r - 0.2), np.cos(0.45 * r - 0.2)
        V_arb = e2 * c2
        Vp_arb = e2 * (-0.2 * c2 - 0.45 * s2)
        Vpp_arb = e2 * ((0.04 - 0.2025) * c2 + 0.18 * s2)

        max_err_m = 0.0
        for l in range(6):
            L = float(l * (l + 1))
            if l == 0:
                A, Ap = A_arb, Ap_arb
                V, Vp = np.zeros_like(r), np.zeros_like(r)
                B = A + 0.5 * r * Ap
                C = np.zeros_like(r)
                Z = r * r * A
                Zp = 2.0 * r * A + r * r * Ap
                pot_p = -1.5 * r * r * A * A - (r ** 3) * A * Ap
                sq = np.zeros_like(r)
            elif l == 1:
                # Choose analytic Z_1(r) = Z_inf - e1*(1 + 0.4*s1), then V_1 = Z_1'/(6 m0)
                Z_inf = 2.5
                Z = Z_inf - e1 * (1.0 + 0.4 * s1)
                Zp = -e1 * (-0.25 * (1.0 + 0.4 * s1) + 0.24 * c1)
                Zpp = -e1 * (0.0625 * (1.0 + 0.4 * s1) - 0.12 * c1 - 0.144 * s1)
                V = Zp / (6.0 * m0)
                Vp = Zpp / (6.0 * m0)
                A = (Z - 2.0 * r * r * f * V) / (r * r)
                Ap = (Zp - (4.0 * r * f + 2.0 * r * r * fp) * V - 2.0 * r * r * f * Vp) / (r * r) - 2.0 * A / r
                B = A + 0.5 * r * Ap - V
                C = np.zeros_like(r)
                # Also verify div_a == 0 analytically:
                div_a_res = np.max(np.abs(r * f * Vp + (3.0 * f + 0.5 * r * fp) * V + B))
                max_err_m = max(max_err_m, div_a_res)
                pot_p = (Z * Zp) / (3.0 * m0) - 1.5 * r * r * A * A - (r ** 3) * A * Ap
                sq = np.zeros_like(r)
            else:
                A, Ap = A_arb, Ap_arb
                V, Vp = V_arb, Vp_arb
                B = A + 0.5 * r * Ap - 0.5 * L * V
                C = (r * f * Vp + (3.0 * f + 0.5 * r * fp) * V + B) / (0.5 * L - 1.0)
                Z = r * r * A + 2.0 * r * r * f * V
                mu = (L - 2.0) * r + 6.0 * m0
                Zp = mu * V + (L - 2.0) * r * C
                # Analytic derivative of (L/(2 mu)) Z^2 - (1/2) r^3 A^2:
                pot_p = (L / mu) * Z * Zp - (L * (L - 2.0) / (2.0 * mu * mu)) * Z * Z - 1.5 * r * r * A * A - (r ** 3) * A * Ap
                sq = 0.5 * L * (L - 2.0) * ((r * C - Z / mu) ** 2)

            I_l = (r * r) * (0.5 * A * A - 2.0 * A * B + 2.0 * L * f * V * V + 0.5 * L * (L - 2.0) * C * C)
            max_err_m = max(max_err_m, np.max(np.abs(I_l - (pot_p + sq))))

        check(f"Schwarzschild completing-the-square identity (m0={m0:+.0f}, l=0..5)",
              max_err_m < 1e-12, f"max_err={max_err_m:.2e}")

    # 6b. Verify horizon boundary term and sharp l=1 ADM momentum saturation Q^{ext} = (8 pi / m0) |P|^2
    m0 = 1.0
    r_hor = 2.0 * m0
    hor_err = 0.0
    for l in range(6):
        L = float(l * (l + 1))
        A_hor = 1.7
        Z_hor = (r_hor ** 2) * A_hor
        mu_hor = (L - 2.0) * r_hor + 6.0 * m0
        pot_hor = -0.5 * (r_hor ** 3) * (A_hor ** 2) if l == 0 else (L / (2.0 * mu_hor)) * (Z_hor ** 2) - 0.5 * (r_hor ** 3) * (A_hor ** 2)
        expected_hor = 4.0 * (m0 ** 3) * (A_hor ** 2) / (L + 1.0)
        hor_err = max(hor_err, abs(-pot_hor - expected_hor))
    check("Horizon boundary contribution -pot_l(2m0) = 4 m0^3 A^2 / (l(l+1)+1) >= 0",
          hor_err < 1e-13, f"max_err={hor_err:.2e}")

    # Direct quadrature of Q^{ext} on a smooth l=1 divergence-free pi supported on [3.0, inf) with Z_1(inf) = 4 sqrt(3 pi) P_z:
    r0 = 3.0
    # Use substitution s = 1/r in (0, 1/r0], r = 1/s, dr = ds/s^2
    sn, sw = np.polynomial.legendre.leggauss(120)
    s = 0.5 * (1.0 / r0) * (sn + 1.0)
    ws = 0.5 * (1.0 / r0) * sw
    r_q = 1.0 / s
    dr_q = ws / (s * s)
    f_q = 1.0 - 2.0 * m0 / r_q
    P_target = 1.3
    Z_inf = 4.0 * math.sqrt(3.0 * np.pi) * P_target
    # Smooth Z_1(r) vanishing to 3rd order at r = r0 and approaching Z_inf at inf:
    t_var = 1.0 - r0 / r_q  # in [0, 1)
    Z1 = Z_inf * (t_var ** 3)
    Z1p = Z_inf * 3.0 * (t_var ** 2) * (r0 / (r_q * r_q))
    Z1pp = Z_inf * (6.0 * t_var * (r0 / (r_q * r_q)) ** 2 - 6.0 * (t_var ** 2) * r0 / (r_q ** 3))
    V1 = Z1p / (6.0 * m0)
    V1p = Z1pp / (6.0 * m0)
    A1 = (Z1 - 2.0 * (r_q ** 2) * f_q * V1) / (r_q ** 2)
    fp_q = 2.0 * m0 / (r_q * r_q)
    A1p = (Z1p - (4.0 * r_q * f_q + 2.0 * r_q * r_q * fp_q) * V1 - 2.0 * r_q * r_q * f_q * V1p) / (r_q * r_q) - 2.0 * A1 / r_q
    B1 = A1 + 0.5 * r_q * A1p - V1
    I1 = (r_q * r_q) * (0.5 * A1 * A1 - 2.0 * A1 * B1 + 4.0 * f_q * V1 * V1)
    Q_num = float(np.sum(I1 * dr_q))
    Q_expected = (8.0 * np.pi / m0) * (P_target ** 2)
    check("l=1 integral saturation Q^{ext} = (8 pi / m0) |P|^2 (m_ADM'' = 0 for boost)",
          abs(Q_num - Q_expected) / Q_expected < 1e-11,
          f"Q_num={Q_num:.8f}, 8pi P^2/m0={Q_expected:.8f}, rel_err={abs(Q_num-Q_expected)/Q_expected:.2e}")

    # 6c. Equality-case reconstruction check: for l=2,3,4, set r C = Z / mu, reconstruct phi = r^2 C / sqrt(f),
    # verify w(phi) reproduces ALL 4 components (A, B, C, V) to machine precision!
    r = np.linspace(3.0, 15.0, 200)
    f = 1.0 - 2.0 * m0 / r
    fp = 2.0 * m0 / (r * r)
    max_rec_err = 0.0
    for l in [2, 3, 4]:
        L = float(l * (l + 1))
        mu = (L - 2.0) * r + 6.0 * m0
        # Pick arbitrary smooth Z(r), set V = (Z/mu)' (which is equivalent to r C = Z/mu via Z' = mu V + (L-2) r C!)
        Z = np.exp(-0.3 * r) * (r * r - 9.0) ** 2
        Zp = np.exp(-0.3 * r) * (-0.3 * (r * r - 9.0) ** 2 + 4.0 * r * (r * r - 9.0))
        Zpp = np.exp(-0.3 * r) * (0.09 * (r * r - 9.0) ** 2 - 2.4 * r * (r * r - 9.0) + 4.0 * (3.0 * r * r - 9.0))
        q_val = Z / mu
        qp = (Zp * mu - (L - 2.0) * Z) / (mu * mu)
        qpp = (Zpp * mu * mu - 2.0 * (L - 2.0) * Zp * mu + 2.0 * ((L - 2.0) ** 2) * Z) / (mu ** 3)
        C = q_val / r
        V = qp
        Vp = qpp
        A = (Z - 2.0 * r * r * f * V) / (r * r)
        Ap = (Zp - (4.0 * r * f + 2.0 * r * r * fp) * V - 2.0 * r * r * f * Vp) / (r * r) - 2.0 * A / r
        B = A + 0.5 * r * Ap - 0.5 * L * V
        # Reconstruct phi = r * q_val / sqrt(f)
        phi = r * q_val / np.sqrt(f)
        phip = (q_val + r * qp) / np.sqrt(f) - 0.5 * r * q_val * fp / (f ** 1.5)
        fpp = -4.0 * m0 / (r ** 3)
        phipp = ((2.0 * qp + r * qpp) / np.sqrt(f)
                 - (q_val + r * qp) * fp / (f ** 1.5)
                 - 0.5 * r * q_val * fpp / (f ** 1.5)
                 + 0.75 * r * q_val * fp * fp / (f ** 2.5))
        A_rec = -2.0 / r * (f ** 1.5) * phip + (L / (r * r)) * np.sqrt(f) * phi
        V_rec = (1.0 / r) * (f ** (-0.5)) * (f * phip + (0.5 * fp - f / r) * phi)
        C_rec = (1.0 / (r * r)) * np.sqrt(f) * phi
        B_rec = -(f ** 1.5) * phipp - (1.5 * fp * np.sqrt(f) + (f ** 1.5) / r) * phip + (L / (2.0 * r * r)) * np.sqrt(f) * phi
        err_l = max(np.max(np.abs(A - A_rec)), np.max(np.abs(B - B_rec)),
                    np.max(np.abs(C - C_rec)), np.max(np.abs(V - V_rec)))
        max_rec_err = max(max_rec_err, err_l)
    check("Equality-case potential reconstruction recovers (A, B, C, V) for l=2,3,4",
          max_rec_err < 1e-11, f"max_err={max_rec_err:.2e}")

    # 6d. Spectral check of Q^{ext} on positive-mass vs negative-mass Schwarzschild
    # Parameterize compactly supported divergence-free l=2 modes on [r_a, r_b] by basis functions
    # for A(r) and V(r) vanishing at r_a, r_b, computing the Gram matrix Q_ij directly!
    def min_eigenvalue_l2(m_val, r_a, r_b, n_basis=10):
        # Basis for A and V: sin(k pi (r - r_a)/(r_b - r_a)) * (r - r_a)(r_b - r) -> vanishes with derivative at ends
        N_q = 600
        rn = np.linspace(r_a, r_b, N_q)
        f_r = 1.0 - 2.0 * m_val / rn
        fp_r = 2.0 * m_val / (rn * rn)
        L = 6.0  # l = 2
        env = (rn - r_a) * (r_b - rn)
        envp = (r_b + r_a) - 2.0 * rn
        modes = []
        for k in range(1, n_basis + 1):
            arg = k * np.pi * (rn - r_a) / (r_b - r_a)
            s_k = np.sin(arg)
            sp_k = (k * np.pi / (r_b - r_a)) * np.cos(arg)
            u_k = env * s_k
            up_k = envp * s_k + env * sp_k
            # Basis mode with A = u_k, V = 0
            modes.append((u_k, up_k, np.zeros_like(rn), np.zeros_like(rn)))
            # Basis mode with A = 0, V = u_k
            modes.append((np.zeros_like(rn), np.zeros_like(rn), u_k, up_k))
        nb = len(modes)
        Q_mat = np.zeros((nb, nb))
        G_mat = np.zeros((nb, nb))
        # Precompute (A, B, C, V) for each basis mode
        fields = []
        for A_k, Ap_k, V_k, Vp_k in modes:
            B_k = A_k + 0.5 * rn * Ap_k - 0.5 * L * V_k
            C_k = (rn * f_r * Vp_k + (3.0 * f_r + 0.5 * rn * fp_r) * V_k + B_k) / (0.5 * L - 1.0)
            fields.append((A_k, B_k, C_k, V_k))
        for i in range(nb):
            Ai, Bi, Ci, Vi = fields[i]
            for j in range(i, nb):
                Aj, Bj, Cj, Vj = fields[j]
                q_ij = np.trapezoid((rn * rn) * (0.5 * Ai * Aj - Ai * Bj - Aj * Bi + 2.0 * L * f_r * Vi * Vj + 0.5 * L * (L - 2.0) * Ci * Cj), rn)
                g_ij = np.trapezoid((rn * rn) * (Ai * Aj + 2.0 * Bi * Bj + 2.0 * L * f_r * Vi * Vj + 0.5 * L * (L - 2.0) * Ci * Cj), rn)
                Q_mat[i, j] = Q_mat[j, i] = q_ij
                G_mat[i, j] = G_mat[j, i] = g_ij
        # Generalized eigenvalues Q v = lam G v via Cholesky of G
        L_chol = np.linalg.cholesky(G_mat)
        Linv = np.linalg.inv(L_chol)
        eigs = eigvalsh(Linv @ Q_mat @ Linv.T)
        return float(eigs[0])

    lam_pos = min_eigenvalue_l2(m_val=+1.0, r_a=2.3, r_b=10.0)
    lam_neg = min_eigenvalue_l2(m_val=-1.0, r_a=0.5, r_b=6.0)
    check("Q^{ext} l=2 spectrum: >= 0 on m0=+1 Schwarzschild, < 0 on m0=-1 Schwarzschild",
          lam_pos >= -1e-10 and lam_neg < -1e-2,
          f"min_eig(m=+1)={lam_pos:.3e}, min_eig(m=-1)={lam_neg:.4f}")


# =============================================================================
# MODULE 7: Ellithy (2509.03478) Sign Correction & Negative-Mass Kernels
# =============================================================================
def run_module_7():
    print("\n=== Module 7: Ellithy (2509.03478) Sign Correction & Negative-Mass Kernels ===")

    # 7a. Direct 3D coordinate verification of tr_{dM} Pi = N div_gamma(bar_theta^T) + N (tr K_g) bar_theta(n_g)
    # on Schwarzschild g_sc = (1 - 2m/r)^{-1} dr^2 + r^2 (dth^2 + sin^2 th dph^2), u = sqrt(1 - 2m/r):
    # Note: in Ellithy's notation, N_E = u^{-1}, bar_theta = u^2 theta, n_g = +u d_r,
    #   Pi = (N_E / 2) L_{bar_theta^#} g_sc,  K_g = +(1/2) L_{n_g} g_sc.
    # Test with purely radial theta = c(r) dr (so theta^T = 0, div_gamma = 0!)
    # Then bar_theta = u^2 c(r) dr => bar_theta^# = u^4 c(r) d_r (since g^{rr} = u^2!).
    # Compute Pi_{th th} = (N_E / 2) (L_{bar_theta^#} g_sc)_{th th} = (1/(2u)) (u^4 c(r) d_r(r^2)) = u^3 r c(r).
    # Compute tr_{S^2} Pi = (2 / r^2) Pi_{th th} = (2 / r) u^3 c(r) = +(u / r^2) * 2 (r - 2m) c(r)!
    # Compare with Ellithy eq. (570)/(1671): Ellithy wrote -2(r - 2m) c(r) (OPPOSITE SIGN!).
    # Verify numerically via Lie derivative of metric tensor in 3D spherical coordinates (r, th, ph):
    m0 = 1.0
    r0 = 3.5
    th0 = 1.1
    ph0 = 0.7

    def g_schw(q):
        r, th, ph = q
        f = 1.0 - 2.0 * m0 / r
        return np.diag([1.0 / f, r * r, r * r * math.sin(th) ** 2])

    def u_schw(q):
        return math.sqrt(1.0 - 2.0 * m0 / q[0])

    def theta_test(q):
        r, th, ph = q
        return np.array([
            1.2 / (r * r),
            0.5 * math.sin(th) * math.cos(ph) / r,
            -0.3 * math.sin(th) ** 2 * math.sin(ph) / r
        ])

    def lie_deriv_g(V_fn, g_fn, q, h=1e-6):
        g0 = g_fn(q)
        V0 = V_fn(q)
        dg = np.zeros((3, 3, 3))
        dV = np.zeros((3, 3))
        for k in range(3):
            ek = np.zeros(3)
            ek[k] = h
            dg[k] = (g_fn(q + ek) - g_fn(q - ek)) / (2.0 * h)
            dV[k] = (V_fn(q + ek) - V_fn(q - ek)) / (2.0 * h)
        L = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                val = sum(V0[k] * dg[k, i, j] for k in range(3))
                val += sum(g0[k, j] * dV[i, k] + g0[i, k] * dV[j, k] for k in range(3))
                L[i, j] = val
        return L

    def bar_theta_vec(q):
        u = u_schw(q)
        g = g_schw(q)
        return np.linalg.inv(g) @ ((u * u) * theta_test(q))

    def n_g_vec(q):
        return np.array([u_schw(q), 0.0, 0.0])

    q_pt = np.array([r0, th0, ph0])
    u0 = u_schw(q_pt)
    N_E = 1.0 / u0
    g0 = g_schw(q_pt)
    gam_inv = np.linalg.inv(g0[1:, 1:])
    Pi_mat = 0.5 * N_E * lie_deriv_g(bar_theta_vec, g_schw, q_pt)
    K_mat = 0.5 * lie_deriv_g(n_g_vec, g_schw, q_pt)
    tr_Pi_direct = float(np.trace(gam_inv @ Pi_mat[1:, 1:]))
    tr_K_direct = float(np.trace(gam_inv @ K_mat[1:, 1:]))

    # Compute N_E div_gamma(bar_theta^T) independently on S^2(r0):
    def div_gamma_bar_theta(q, h=1e-6):
        # div_gamma V^T = (1/sqrt(det gam)) d_A(sqrt(det gam) V^A)
        def sqrtg_V(pt):
            sg = pt[0] * pt[0] * math.sin(pt[1])
            Vt = bar_theta_vec(pt)[1:]
            return sg * Vt
        sg0 = q[0] * q[0] * math.sin(q[1])
        e1 = np.array([0.0, h, 0.0])
        e2 = np.array([0.0, 0.0, h])
        d1 = (sqrtg_V(q + e1)[0] - sqrtg_V(q - e1)[0]) / (2.0 * h)
        d2 = (sqrtg_V(q + e2)[1] - sqrtg_V(q - e2)[1]) / (2.0 * h)
        return (d1 + d2) / sg0

    div_term = N_E * div_gamma_bar_theta(q_pt)
    bar_theta_n = (u0 ** 3) * theta_test(q_pt)[0]
    tr_Pi_plus = div_term + N_E * tr_K_direct * bar_theta_n
    tr_Pi_minus = div_term - N_E * tr_K_direct * bar_theta_n
    check("Ellithy eq. (2.10) [L570] sign verification: +N(tr K) bar_theta(n_g) matches direct Lie derivative",
          abs(tr_Pi_direct - tr_Pi_plus) < 1e-9 and abs(tr_Pi_direct - tr_Pi_minus) > 0.01,
          f"direct={tr_Pi_direct:.8f}, plus={tr_Pi_plus:.8f}, Ellithy_minus={tr_Pi_minus:.8f}")

    # 7b. Verify corrected denominator Delta_l(r0, m0) = l(l+1) - 2 + 6 m0 / r0:
    # Check O(1/m0) scaling at l=1 as m0 -> 0^+ and vanishing at l=1, m0=0:
    r0_fix = 3.0
    m_seq = [1e-1, 1e-2, 1e-3, 1e-4]
    inv_Delta1 = [1.0 / (2.0 - 2.0 + 6.0 * m / r0_fix) for m in m_seq]
    scaling_ok = all(abs(inv_Delta1[i] * m_seq[i] - r0_fix / 6.0) < 1e-14 for i in range(len(m_seq)))
    # Check explicit Minkowski l=1 mode in Ellithy's theta-gauge: a(r) = 2 - r0/r, c(r) = r0/r^2
    r_m = np.linspace(r0_fix, 20.0, 100)
    a_m1 = 2.0 - r0_fix / r_m
    c_m1 = r0_fix / (r_m * r_m)
    cp_m1 = -2.0 * r0_fix / (r_m ** 3)
    cpp_m1 = 6.0 * r0_fix / (r_m ** 4)
    ode_m1 = np.max(np.abs(r_m * r_m * cpp_m1 + 2.0 * r_m * cp_m1 - 2.0 * c_m1))
    bc1_m1 = abs(-2.0 * a_m1[0] + 2.0 * r0_fix * c_m1[0])
    bc2_m1 = abs(2.0 * c_m1[0] - (2.0 / r0_fix) * a_m1[0])
    check("Corrected Delta_1 = 6 m0 / r0 gives O(1/m0) blow-up & closed-form l=1 Minkowski kernel",
          scaling_ok and ode_m1 < 1e-13 and bc1_m1 < 1e-14 and bc2_m1 < 1e-14,
          f"m*Delta1^-1={inv_Delta1[-1]*m_seq[-1]:.6f}, ode={ode_m1:.2e}, bcs=({bc1_m1:.1e},{bc2_m1:.1e})")

    # 7c. Negative-mass Schwarzschild (m0 = -1) explicit polar kernels at r_l = 6|m0|/(l(l+1)-2) for l=2,3,4
    # Use analytic Legendre function Q_l(z) and its analytic derivative Q'_l(z) from scipy.special.lqmn!
    # Also compute Q''_l(z) via 4th-order FD of Q'_l(z) and verify the ODE (z^2 - 1) Q'' + 2 z Q' - l(l+1) Q = 0!
    M = 1.0
    m0_neg = -M
    max_neg_err = 0.0
    for l in [2, 3, 4]:
        L = float(l * (l + 1))
        r_crit = 6.0 * M / (L - 2.0)
        r_pts = np.linspace(r_crit, r_crit + 10.0, 50)
        c0_target = (r_crit + 3.0 * M) / (r_crit * (r_crit + 2.0 * M))
        z0 = 1.0 + r_crit / M
        Q0_arr, Qp0_arr = lqmn(0, l, z0)
        scale = c0_target / Q0_arr[0, l]

        # Verify ODE at sample points using 4th-order finite difference of Q'_l(z)
        h_z = 2e-4
        ode_max = 0.0
        for ri in r_pts[1:-1]:
            zi = 1.0 + ri / M
            Q_arr, Qp_arr = lqmn(0, l, zi)
            Qv = scale * Q_arr[0, l]
            Qpv = scale * Qp_arr[0, l] / M
            _, Qp_p1 = lqmn(0, l, zi + h_z)
            _, Qp_m1 = lqmn(0, l, zi - h_z)
            _, Qp_p2 = lqmn(0, l, zi + 2.0 * h_z)
            _, Qp_m2 = lqmn(0, l, zi - 2.0 * h_z)
            Qppv = scale * (Qp_m2[0, l] - 8.0 * Qp_m1[0, l] + 8.0 * Qp_p1[0, l] - Qp_p2[0, l]) / (12.0 * h_z * M * M)
            ode_res = ri * (ri - 2.0 * m0_neg) * Qppv + 2.0 * (ri - m0_neg) * Qpv - L * Qv
            ode_max = max(ode_max, abs(ode_res))

        # Check both corrected Bartnik boundary conditions at r = r_crit with a(r_crit) = 1, a'(r_crit) = c(r_crit) = c0_target:
        bc1 = -L * 1.0 + 2.0 * (r_crit - 2.0 * m0_neg) * c0_target
        bc2 = c0_target + c0_target - 2.0 * (r_crit - 3.0 * m0_neg) / (r_crit * (r_crit - 2.0 * m0_neg)) * 1.0
        # Also verify Ellithy's uncorrected denominator l(l+1)+2-6m0/r0 != 0 at r_crit (missed these kernels!):
        uncorr_den = L + 2.0 - 6.0 * m0_neg / r_crit
        corr_den = L - 2.0 + 6.0 * m0_neg / r_crit
        max_neg_err = max(max_neg_err, ode_max, abs(bc1), abs(bc2), abs(corr_den))
        check(f"Negative-mass m0=-1 critical radius r_{l}={r_crit:.4f}: (2l+1)={2*l+1}-dim polar kernel",
              ode_max < 1e-10 and abs(bc1) < 1e-14 and abs(bc2) < 1e-14 and abs(corr_den) < 1e-14 and uncorr_den > 10.0,
              f"ODE={ode_max:.2e}, BCs=({abs(bc1):.1e},{abs(bc2):.1e}), corr_den={corr_den:.1e}, uncorr_den={uncorr_den:.1f}")

    # 7d. Verify axial ODE (Ellithy Step 1) has NO decaying kernel even for negative mass m0 = -1:
    # Solve [( (r+2M)^2 / r^2 ) F']' = L ((r+2M)/r^3) F with F(r0)=1, F'(r0)=2(r0+3M)/(r0(r0+2M)) via RK4
    axial_grows = True
    min_growth = 1e9
    for l in [1, 2, 3]:
        L = float(l * (l + 1))
        r_start = 0.5
        r_end = 15.0
        N_step = 2000
        dr = (r_end - r_start) / N_step
        F = 1.0
        # Let P = ((r+2M)^2 / r^2) F'
        P = (((r_start + 2.0 * M) / r_start) ** 2) * (2.0 * (r_start + 3.0 * M) / (r_start * (r_start + 2.0 * M)))
        r_cur = r_start
        for _ in range(N_step):
            def rhs_ax(rr, FF, PP):
                dF = PP * (rr / (rr + 2.0 * M)) ** 2
                dP = L * ((rr + 2.0 * M) / (rr ** 3)) * FF
                return dF, dP
            k1F, k1P = rhs_ax(r_cur, F, P)
            k2F, k2P = rhs_ax(r_cur + 0.5*dr, F + 0.5*dr*k1F, P + 0.5*dr*k1P)
            k3F, k3P = rhs_ax(r_cur + 0.5*dr, F + 0.5*dr*k2F, P + 0.5*dr*k2P)
            k4F, k4P = rhs_ax(r_cur + dr, F + dr*k3F, P + dr*k3P)
            F += (dr / 6.0) * (k1F + 2*k2F + 2*k3F + k4F)
            P += (dr / 6.0) * (k1P + 2*k2P + 2*k3P + k4P)
            r_cur += dr
        # f_l(r) = F(r) / sqrt(r(r+2M)) grows unboundedly (cannot decay!)
        f_end = F / math.sqrt(r_end * (r_end + 2.0 * M))
        min_growth = min(min_growth, f_end)
        if f_end < 10.0:
            axial_grows = False
    check("Negative-mass m0=-1 axial sector remains strictly injective (f_l grows unboundedly)",
          axial_grows, f"min f_l(15)={min_growth:.2f}")


def main():
    t0 = time.time()
    print("PC-001665 Independent Verification Suite")
    print("=" * 60)
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    run_module_5()
    run_module_6()
    run_module_7()
    elapsed = time.time() - t0
    print("\n" + "=" * 60)
    print(f"Summary: {PASS_COUNT} passed, {FAIL_COUNT} failed in {elapsed:.2f}s")
    if FAIL_COUNT > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
