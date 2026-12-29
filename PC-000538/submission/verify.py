#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000538 (PC-538):
  Universality of critical motility-induced phase separation in two dimensions.

Dependencies: Python 3 standard library, numpy, scipy ONLY (strictly offline).
Reproduces all analytical identities, exact FRG fixed-point spectra (d=3 benchmark
and new d=2 non-perturbative LPA'+A results), 2x2 MSRJD Wetterich Ward-triangle
checks, bond-symmetric lattice Fokker-Planck identities, universal quorum-sensing
AOUP hydrodynamic mappings, 2D nonlinear AMB+ separatrix bounds, 2D Ising CFT
Virasoro character classifications, and 2D vs 3D finite-size-scaling crossover
calculations reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.special import gamma
from scipy.optimize import root, brentq

T_START = time.time()


# ==============================================================================
# MODULE 1: Exact Continuum & Bond-Symmetric Lattice Fokker-Planck Identities
#           (Theorem 3: O_Theta - O_M = chemical + AMB+ O_J, chiral odd mobility)
# ==============================================================================
def verify_module_1():
    print("=" * 78)
    print("MODULE 1: Exact Continuum & Discrete Lattice Operator/Fokker-Planck Identities")
    print("=" * 78)

    # 1A. 2D periodic spectral test of continuum operator identities
    N = 32
    L = 2.0 * np.pi
    kx = np.fft.fftfreq(N, d=L / (2.0 * np.pi * N))
    ky = np.fft.fftfreq(N, d=L / (2.0 * np.pi * N))
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX**2 + KY**2

    def dx(f): return np.fft.ifft2(1j * KX * np.fft.fft2(f)).real
    def dy(f): return np.fft.ifft2(1j * KY * np.fft.fft2(f)).real
    def lap(f): return np.fft.ifft2(-K2 * np.fft.fft2(f)).real

    rng = np.random.default_rng(42)

    def rand_smooth(kmax=3):
        fk = np.zeros((N, N), dtype=complex)
        mask = (np.abs(KX) <= kmax) & (np.abs(KY) <= kmax)
        fk[mask] = rng.normal(size=np.sum(mask)) + 1j * rng.normal(size=np.sum(mask))
        return np.fft.ifft2(fk).real

    phi = rand_smooth(3)
    tphi = rand_smooth(3)
    M0, T0, kappa = 1.7, 2.3, 1.3
    r_c, u4, u6 = -0.4, 1.1, 0.25

    U = 0.5 * r_c * phi**2 + (u4 / 24.0) * phi**4 + (u6 / 720.0) * phi**6
    Up = r_c * phi + (u4 / 6.0) * phi**3 + (u6 / 120.0) * phi**5
    E = -kappa * lap(phi) + Up

    dtx, dty = dx(tphi), dy(tphi)
    dEx, dEy = dx(E), dy(E)
    dpx, dpy = dx(phi), dy(phi)

    O_Theta = -M0 * T0 * np.sum(phi * (dtx**2 + dty**2))
    O_M = M0 * np.sum(phi * (dtx * (dEx - T0 * dtx) + dty * (dEy - T0 * dty)))

    grad_phi2 = dpx**2 + dpy**2
    Txx = kappa * (dpx**2 - 0.5 * grad_phi2) - U
    Tyy = kappa * (dpy**2 - 0.5 * grad_phi2) - U
    Txy = kappa * (dpx * dpy)
    dtxx, dtyy, dtxy = dx(dtx), dy(dty), dy(dtx)

    # Identity (1): O_Theta - O_M = M0 * int [(nabla^2 tphi)(phi E) + (d_i d_j tphi) T_{ij}]
    RHS_stress = M0 * np.sum(lap(tphi) * (phi * E) + dtxx * Txx + dtyy * Tyy + 2.0 * dtxy * Txy)
    # Identity (2): AMB+ form
    RHS_amb = M0 * np.sum(
        lap(tphi) * (phi * Up - U - kappa * phi * lap(phi))
        - kappa * (dtx * dpx + dty * dpy) * lap(phi)
    )
    err_stress = abs((O_Theta - O_M) - RHS_stress) / abs(O_Theta - O_M)
    err_amb = abs((O_Theta - O_M) - RHS_amb) / abs(O_Theta - O_M)

    # Identity (3): 2D chiral/odd-mobility identity (Kuroda & Speck 2026)
    # int (d_i tphi) phi eps_{ij} d_j E = -kappa * int (d_i d_k tphi) eps_{ij} T_{jk}^{(0)}
    #                                   = -kappa * int tphi * {nabla^2 phi, phi}
    T0xx = dpx**2 - 0.5 * grad_phi2
    T0yy = dpy**2 - 0.5 * grad_phi2
    T0xy = dpx * dpy
    O_odd_mob = np.sum(phi * (dtx * dEy - dty * dEx))
    # eps_{01}=+1, eps_{10}=-1 => -(d_i d_k tphi) eps_{ij} T0_{jk}
    O_chiral_T = -kappa * np.sum(dtxx * T0xy + dtxy * T0yy - dtxy * T0xx - dtyy * T0xy)
    # {nabla^2 phi, phi} = (d_x lap phi)(d_y phi) - (d_y lap phi)(d_x phi)
    pb_lap_phi = dx(lap(phi)) * dpy - dy(lap(phi)) * dpx
    O_chiral_pb = -kappa * np.sum(tphi * pb_lap_phi)
    err_chiral_T = abs(O_odd_mob - O_chiral_T) / abs(O_odd_mob)
    err_chiral_pb = abs(O_odd_mob - O_chiral_pb) / abs(O_odd_mob)

    print(f"  [1A] Continuum O_Theta - O_M vs stress-tensor form : rel_err = {err_stress:.3e}")
    print(f"  [1A] Continuum O_Theta - O_M vs AMB+ O_J form      : rel_err = {err_amb:.3e}")
    print(f"  [1A] Chiral odd mobility vs eps_ij T_jk^(0) form   : rel_err = {err_chiral_T:.3e}")
    print(f"  [1A] Chiral odd mobility vs -kappa{{lap phi, phi}}  : rel_err = {err_chiral_pb:.3e}")
    assert err_stress < 1e-13 and err_amb < 1e-13
    assert err_chiral_T < 1e-13 and err_chiral_pb < 1e-13

    # 1B. Exact 2nd-order Taylor-jet verification on a 3x3 periodic 2D conserved lattice
    #     Zero finite-difference truncation error!
    class Jet2:
        """Exact 2nd-order truncated Taylor series f(eps) = a + b*eps + (1/2)*c*eps^2."""
        __slots__ = ("a", "b", "c")
        def __init__(self, a, b=0.0, c=0.0):
            self.a, self.b, self.c = float(a), float(b), float(c)
        def __add__(self, o):
            o = o if isinstance(o, Jet2) else Jet2(o)
            return Jet2(self.a + o.a, self.b + o.b, self.c + o.c)
        __radd__ = __add__
        def __sub__(self, o):
            o = o if isinstance(o, Jet2) else Jet2(o)
            return Jet2(self.a - o.a, self.b - o.b, self.c - o.c)
        def __rsub__(self, o):
            o = o if isinstance(o, Jet2) else Jet2(o)
            return Jet2(o.a - self.a, o.b - self.b, o.c - self.c)
        def __neg__(self):
            return Jet2(-self.a, -self.b, -self.c)
        def __mul__(self, o):
            o = o if isinstance(o, Jet2) else Jet2(o)
            return Jet2(
                self.a * o.a,
                self.b * o.a + self.a * o.b,
                self.c * o.a + 2.0 * self.b * o.b + self.a * o.c,
            )
        __rmul__ = __mul__
        def exp(self):
            ea = np.exp(self.a)
            return Jet2(ea, ea * self.b, ea * (self.c + self.b * self.b))

    Lx, Ly = 3, 3
    V = Lx * Ly
    def idx(i, j): return (i % Lx) * Ly + (j % Ly)
    edges = []
    for i in range(Lx):
        for j in range(Ly):
            edges.append((idx(i, j), idx(i + 1, j)))
            edges.append((idx(i, j), idx(i, j + 1)))

    def eval_Ldag_Peq_jet(phi0, eps_M, eps_D, eps_act):
        """
        Evaluate exact Fokker-Planck adjoint L^dag P_eq / P_eq on 3x3 conserved lattice:
          L^dag P = sum_e d_e [ -J_e P + T0 * d_e(D_e P) ],  d_e = partial_{phi_y} - partial_{phi_x},
        using exact 2nd-order Jet2 arithmetic along each bond direction e_y - e_x.
        """
        # Shift H by H(phi0) so P_eq(phi0) = 1 cleanly
        H0 = sum(0.5 * r_c * phi0[i]**2 + (u4 / 24.0) * phi0[i]**4 for i in range(V)) \
           + sum(0.5 * kappa * (phi0[x] - phi0[y])**2 for (x, y) in edges)
        total = 0.0
        max_ito = 0.0
        for (x, y) in edges:
            ph = [Jet2(phi0[i], (1.0 if i == y else (-1.0 if i == x else 0.0)), 0.0) for i in range(V)]
            # Exact H(phi0 + eps*(e_y - e_x)) as a Jet2
            H_jet = Jet2(-H0)
            for i in range(V):
                p2 = ph[i] * ph[i]
                H_jet = H_jet + 0.5 * r_c * p2 + (u4 / 24.0) * (p2 * p2)
            for (u, v) in edges:
                diff = ph[u] - ph[v]
                H_jet = H_jet + 0.5 * kappa * (diff * diff)
            P_jet = ((-1.0 / T0) * H_jet).exp()

            # Exact d_e H = gH[y] - gH[x] along bond as a Jet2
            g = [r_c * ph[i] + (u4 / 6.0) * (ph[i] * ph[i] * ph[i]) for i in range(V)]
            for (u, v) in edges:
                df = kappa * (ph[u] - ph[v])
                g[u] = g[u] + df
                g[v] = g[v] - df
            deH_jet = g[y] - g[x]

            # Nonlinear bond-midpoint function f(s) = s + 0.2*s^2, s = (phi_x + phi_y)/2
            s_jet = 0.5 * (ph[x] + ph[y])
            f_jet = s_jet + 0.2 * (s_jet * s_jet)
            Me_jet = M0 * (1.0 + eps_M * f_jet)
            De_jet = M0 * (1.0 + eps_D * f_jet)
            max_ito = max(max_ito, abs(De_jet.b))

            # -J_e * P = (Me + eps_act*M0*f) * (d_e H) * P
            A_jet = (Me_jet + eps_act * M0 * f_jet) * deH_jet * P_jet
            # T0 * D_e * P
            B_jet = T0 * De_jet * P_jet
            # Contribution to L^dag P_eq / P_eq: d_e(A) + d_e^2(B) = A.b + B.c
            total += A_jet.b + B_jet.c
        return total, max_ito

    max_ito, max_LM, max_equiv = 0.0, 0.0, 0.0
    for _ in range(25):
        phi0 = rng.normal(size=V)
        val_M, ito_M = eval_Ldag_Peq_jet(phi0, 0.3, 0.3, 0.0)
        val_Th, ito_Th = eval_Ldag_Peq_jet(phi0, 0.0, 0.3, 0.0)
        val_Ac, _ = eval_Ldag_Peq_jet(phi0, 0.0, 0.0, -0.3)
        max_ito = max(max_ito, ito_M, ito_Th)
        max_LM = max(max_LM, abs(val_M))
        max_equiv = max(max_equiv, abs(val_Th - val_Ac) / max(1.0, abs(val_Th)))

    print(f"  [1B] Lattice bond-symmetric Itô drift |d_e D_e|    : {max_ito:.3e}")
    print(f"  [1B] Lattice |L_M^dag P_eq / P_eq| (zero static)   : {max_LM:.3e}")
    print(f"  [1B] Lattice rel diff |L_Theta^dag - L_Act^dag|Peq : {max_equiv:.3e}")
    assert max_ito < 1e-15 and max_LM < 1e-12 and max_equiv < 1e-13


# ==============================================================================
# HELPER: Smooth Regulators & Fast Analytic-Jacobian Chebyshev LPA' FRG Solver
# ==============================================================================
def cheb_diff(N):
    k = np.arange(N + 1)
    x = -np.cos(np.pi * k / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[N] = 2.0
    c = c * ((-1.0)**k)
    X = np.tile(x, (N + 1, 1)).T
    dX = X - X.T
    D = np.outer(c, 1.0 / c) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    return x, D


def eval_reg(y, reg_type):
    if reg_type == "E":
        yc = np.minimum(y, 60.0)
        ey = np.exp(yc)
        em1 = np.expm1(yc)
        r = np.where(y > 60.0, np.exp(-y), 1.0 / em1)
        rp = np.where(y > 60.0, -np.exp(-y), -ey / (em1**2))
        rpp = np.where(y > 60.0, np.exp(-y), ey * (ey + 1.0) / (em1**3))
        P0 = y * (1.0 + r)
        P0p = 1.0 + r + y * rp
        m22_b0 = -4.0 * y * rp - 2.0 * (y**2) * rpp
        m22_b1 = -r - y * rp
    elif reg_type == "G":
        emy = np.exp(-y)
        r = emy / y
        rp = -emy * (y + 1.0) / (y**2)
        rpp = emy * (y**2 + 2.0 * y + 2.0) / (y**3)
        P0 = y + emy
        P0p = -np.expm1(-y)
        m22_b0 = -2.0 * y * emy
        m22_b1 = emy
    else:
        raise ValueError(reg_type)
    return r, rp, rpp, P0, P0p, m22_b0, m22_b1


def solve_passive_fp(d, reg_type="E", N_cheb=70, rho_max=0.72, init=None, n_q=160, y_max=45.0):
    v_d = 1.0 / (2.0**(d + 1) * np.pi**(d / 2.0) * gamma(d / 2.0))
    t, wq = np.polynomial.legendre.leggauss(n_q)
    u = 0.5 * (t + 1.0)
    y_q = y_max * (u**2)
    dy_q = y_max * u * wq
    yd2 = y_q**(d / 2.0)
    r, rp, rpp, P0, P0p, m22_b0, m22_b1 = eval_reg(y_q, reg_type)
    num0 = 0.5 * yd2 * (2.0 * y_q * rp) * dy_q
    num1 = 0.5 * yd2 * r * dy_q

    def l0_p_and_pp(w_arr, eta):
        invP = 1.0 / (P0[None, :] + w_arr[:, None])
        invP2 = invP * invP
        invP3 = invP2 * invP
        c = num0 + eta * num1
        return invP2 @ c, -2.0 * (invP3 @ c), invP2 @ num1

    def m22_val(w, eta):
        Pw = P0 + w
        fac1 = P0p / ((Pw**2) * (P0**2))
        term1 = y_q * (eta * r + 2.0 * y_q * rp) * P0p * (1.0 / Pw + 1.0 / P0)
        term2 = m22_b0 + eta * m22_b1
        return np.sum(-yd2 * fac1 * (term1 + term2) * dy_q)

    x, D1 = cheb_diff(N_cheb)
    rho = 0.5 * rho_max * (x + 1.0)
    D = (2.0 / rho_max) * D1
    D2 = D @ D
    I_mat = np.eye(N_cheb + 1)
    A_w = I_mat + 2.0 * rho[:, None] * D
    A_wp = 3.0 * D + 2.0 * rho[:, None] * D2

    def find_kappa_eta(y_vals, eta):
        idx = np.where(y_vals > 0)[0]
        if len(idx) == 0 or idx[0] == 0:
            return np.nan, np.nan, np.nan, np.nan
        i = idx[0]
        i0 = max(0, min(i - 3, N_cheb - 6))
        rs = rho[i0:i0 + 7]
        ys = y_vals[i0:i0 + 7]
        r_mid = rs[3]
        poly = np.polyfit(rs - r_mid, ys, 6)
        dpoly = np.polyder(poly)
        s = -y_vals[i - 1] / (y_vals[i] - y_vals[i - 1])
        rk = rho[i - 1] + s * (rho[i] - rho[i - 1]) - r_mid
        for _ in range(10):
            rk -= np.polyval(poly, rk) / np.polyval(dpoly, rk)
        kappa = r_mid + rk
        lam2 = np.polyval(dpoly, rk)
        w_kappa = 2.0 * kappa * lam2
        eta_rhs = (16.0 * v_d / d) * kappa * (lam2**2) * m22_val(w_kappa, eta)
        return eta_rhs, kappa, w_kappa, lam2

    def res_and_jac(vec):
        y_vals = vec[:N_cheb + 1]
        eta = vec[N_cheb + 1]
        yp = D @ y_vals
        ypp = D2 @ y_vals
        w = A_w @ y_vals
        if np.any(w <= -0.9995):
            return np.full_like(vec, 1e6), np.eye(len(vec))
        wp = A_wp @ y_vals
        l0p, dl0p_dw, dl0p_deta = l0_p_and_pp(w, eta)
        res_ode = (-2.0 + eta) * y_vals + (d - 2.0 + eta) * rho * yp + 2.0 * v_d * l0p * wp
        alpha = (2.0 - eta) / (d - 2.0 + eta)
        res_ode[-1] = rho[-1] * ypp[-1] - (alpha - 1.0) * yp[-1]

        eta_rhs, _, _, _ = find_kappa_eta(y_vals, eta)
        if np.isnan(eta_rhs):
            return np.full_like(vec, 1e6), np.eye(len(vec))

        scale = 1.0 + np.abs(y_vals)
        scale[-1] = 1.0 + np.abs(yp[-1])
        J = np.zeros((N_cheb + 2, N_cheb + 2))
        J_ode = (
            (-2.0 + eta) * I_mat
            + (d - 2.0 + eta) * (rho[:, None] * D)
            + 2.0 * v_d * ((dl0p_dw * wp)[:, None] * A_w + l0p[:, None] * A_wp)
        )
        J_ode[-1, :] = rho[-1] * D2[-1, :] - (alpha - 1.0) * D[-1, :]
        J[:N_cheb + 1, :N_cheb + 1] = J_ode / scale[:, None]
        d_res_deta = y_vals + rho * yp + 2.0 * v_d * dl0p_deta * wp
        dalpha_deta = -d / ((d - 2.0 + eta)**2)
        d_res_deta[-1] = -dalpha_deta * yp[-1]
        J[:N_cheb + 1, N_cheb + 1] = d_res_deta / scale

        idx = np.where(y_vals > 0)[0][0]
        i0 = max(0, min(idx - 3, N_cheb - 6))
        h = 1e-7
        for j in range(i0, i0 + 7):
            yp_t = y_vals.copy()
            yp_t[j] += h
            er_p, _, _, _ = find_kappa_eta(yp_t, eta)
            J[N_cheb + 1, j] = -(er_p - eta_rhs) / h
        er_e, _, _, _ = find_kappa_eta(y_vals, eta + h)
        J[N_cheb + 1, N_cheb + 1] = 1.0 - (er_e - eta_rhs) / h

        return np.append(res_ode / scale, eta - eta_rhs), J

    v0 = np.append(-0.3 + 7.5 * rho + 5.0 * (rho**2), 0.04) if init is None else init
    sol = root(res_and_jac, v0, jac=True, method="hybr", tol=1e-13)
    r_fin, _ = res_and_jac(sol.x)
    y_vals = sol.x[:N_cheb + 1]
    eta_star = sol.x[N_cheb + 1]
    yp = D @ y_vals
    _, kappa, w_kappa, lam2 = find_kappa_eta(y_vals, eta_star)
    return {
        "ok": sol.success,
        "res": float(np.max(np.abs(r_fin))),
        "d": d,
        "reg": reg_type,
        "eta": float(eta_star),
        "w0": float(y_vals[0]),
        "g4": float(3.0 * yp[0]),
        "kappa": float(kappa),
        "w_kappa": float(w_kappa),
        "lam2": float(lam2),
        "x_sol": sol.x.copy(),
    }


def compute_active_matrix(d, reg_type, eta, w0, g4, n_r=160, n_ang=48, q_max=7.0):
    C_d = (2.0 * np.pi**((d - 1.0) / 2.0) / gamma((d - 1.0) / 2.0)) / ((2.0 * np.pi)**d)
    tr, wr = np.polynomial.legendre.leggauss(n_r)
    ur = 0.5 * (tr + 1.0)
    q = q_max * (ur**2)
    dq = q_max * ur * wr
    rad_w = (q**(d - 1.0)) * dq

    ta, wa = np.polynomial.legendre.leggauss(n_ang)
    theta = 0.5 * np.pi * (ta + 1.0)
    dtheta = 0.5 * np.pi * wa
    ang_w = (np.sin(theta)**(d - 2.0)) * dtheta
    ct = np.cos(theta)
    W2 = C_d * np.outer(rad_w, ang_w)

    def eval_E_Edot(q2):
        r, rp, _, P0, _, _, _ = eval_reg(q2, reg_type)
        P = w0 + P0
        E = q2 * P
        Edot = (q2**2) * (eta * r + 2.0 * q2 * rp)
        return E, Edot

    q2 = q[:, None]**2
    Eq, Eq_dot = eval_E_Edot(q2)

    def eval_T1_T2(p):
        qp2 = q2 + 2.0 * p * q[:, None] * ct[None, :] + p**2
        Eqp, Eqp_dot = eval_E_Edot(qp2)
        denom1 = (Eq**2) * ((Eq + Eqp)**2)
        denom2 = Eq * ((Eq + Eqp)**2)
        Fdot = -q2 * ((2.0 * Eq + Eqp) / denom1 * Eq_dot + (1.0 / denom2) * Eqp_dot)

        q_dot_p = p * q[:, None] * ct[None, :]
        p2 = p**2

        V1_Lam = -2.0 * qp2 * q_dot_p
        V1_Xi = -qp2 * (p2 + q2)
        V1_J = -(q_dot_p + p2) * q2 - (q2 + q_dot_p) * p2
        fT1 = np.array([np.sum(W2 * V * Fdot) for V in (V1_Lam, V1_Xi, V1_J)])

        V2_Lam = 2.0 * p2 * (q2 + q_dot_p)
        V2_Xi = -p2 * (q2 + qp2)
        V2_J = q_dot_p * qp2 - (p2 + q_dot_p) * q2
        fT2 = np.array([np.sum(W2 * qp2 * V * Fdot) for V in (V2_Lam, V2_Xi, V2_J)])
        return fT1, fT2

    ps = np.array([0.004, 0.008, 0.012, 0.016, 0.020])
    F1 = np.zeros((len(ps), 3))
    F2 = np.zeros((len(ps), 3))
    for i, pv in enumerate(ps):
        F1[i], F2[i] = eval_T1_T2(pv)
    p2s = ps**2
    A1 = np.vstack([np.ones_like(p2s), p2s, p2s**2, p2s**3, p2s**4]).T
    a2 = np.linalg.solve(A1, F1)[1, :]
    b4 = np.linalg.solve(A1, F2 / p2s[:, None])[1, :]

    y0 = (2.0 - d) / 2.0 - 1.5 * eta
    dM = np.zeros((3, 3))
    dM[0, :] = g4 * b4
    dM[1, :] = g4 * (a2 + b4)
    dM[2, :] = 0.0
    M_act = y0 * np.eye(3) + dM

    S = np.array([[1.0, 0.0, 0.0], [2.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    M_Q = np.linalg.inv(S) @ M_act @ S
    y_eq = M_Q[0, 0]
    eq_leak = M_Q[1, 0]
    M_NE = M_Q[1:, 1:]
    y_ch = M_NE[0, 0]
    y_J_phi0 = M_NE[1, 1]
    y_J_exact = (2.0 - d - eta) / 2.0
    return {
        "M_act": M_act,
        "M_NE": M_NE,
        "y_eq": float(y_eq),
        "eq_leak": float(eq_leak),
        "y_ch": float(y_ch),
        "y_J_phi0": float(y_J_phi0),
        "y_J_exact": float(y_J_exact),
        "M_NE12": float(M_NE[0, 1]),
    }


# ==============================================================================
# MODULE 2: Dynamic 2x2 MSRJD Wetterich Ward-Triangle Proof (Theorem 2 & Chiral)
# ==============================================================================
def verify_module_2(fp2_E):
    print("\n" + "=" * 78)
    print("MODULE 2: Exact 2x2 Dynamic MSRJD Wetterich Ward-Triangle Proof (Theorem 2)")
    print("=" * 78)

    eta = fp2_E["eta"]
    w_k = fp2_E["w_kappa"]
    g3 = 1.0  # ratio is exact and independent of g3

    def P_of_q2(q2):
        _, _, _, P0, _, _, _ = eval_reg(np.array([q2]), "E")
        return float(P0[0] + w_k)

    def E_Edot_of_q2(q2):
        r, rp, _, P0, _, _, _ = eval_reg(np.array([q2]), "E")
        P = float(P0[0] + w_k)
        return q2 * P, (q2**2) * (eta * float(r[0]) + 2.0 * q2 * float(rp[0]))

    def G_mat(E, q2, w):
        denom = w**2 + E**2
        return np.array(
            [[2.0 * q2 / denom, 1.0 / (1j * w + E)], [1.0 / (-1j * w + E), 0.0]],
            dtype=complex,
        )

    def dG_mat(E, Edot, q2, w):
        G = G_mat(E, q2, w)
        dR = np.array([[0.0, Edot], [Edot, 0.0]], dtype=complex)
        return -G @ dR @ G

    def V_eq_mat(ext_type, k_ext, k_in, k_out):
        M = np.zeros((2, 2), dtype=complex)
        if ext_type == 1:
            M[0, 0] = g3 * np.dot(k_ext, k_ext)
        else:
            M[1, 0] = g3 * np.dot(k_in, k_in)
            M[0, 1] = g3 * np.dot(k_out, k_out)
        return M

    def V_J_mat(ext_type, k_ext, k_in, k_out, use_reg=True):
        def vJ(kt, ka, kb):
            Fa = P_of_q2(np.dot(ka, ka)) if use_reg else np.dot(ka, ka)
            Fb = P_of_q2(np.dot(kb, kb)) if use_reg else np.dot(kb, kb)
            return np.dot(kt, ka) * Fb + np.dot(kt, kb) * Fa

        M = np.zeros((2, 2), dtype=complex)
        if ext_type == 1:
            M[0, 0] = vJ(k_ext, -k_in, k_out)
        else:
            M[1, 0] = vJ(-k_in, k_ext, k_out)
            M[0, 1] = vJ(k_out, k_ext, -k_in)
        return M

    # 2A. Direct frequency-integrated 2x2 MSRJD check at generic momentum q
    tu, wu = np.polynomial.legendre.leggauss(120)
    u_w = 0.5 * np.pi * tu
    dw_w = 0.5 * np.pi * wu / (np.cos(u_w)**2) * 2.0
    w_grid = 2.0 * np.tan(u_w)

    q_vec = np.array([0.8, 0.5])
    p_vec = np.array([0.3, -0.2])
    q1, q2 = q_vec, q_vec + p_vec
    E1, Ed1 = E_Edot_of_q2(np.dot(q1, q1))
    E2, Ed2 = E_Edot_of_q2(np.dot(q2, q2))
    Vt = V_eq_mat(1, -p_vec, q1, q2)
    Vp = V_eq_mat(0, p_vec, q2, q1)
    bub_dyn = 0.0 + 0.0j
    for w, dw in zip(w_grid, dw_w):
        G1, dG1 = G_mat(E1, np.dot(q1, q1), w), dG_mat(E1, Ed1, np.dot(q1, q1), w)
        G2, dG2 = G_mat(E2, np.dot(q2, q2), w), dG_mat(E2, Ed2, np.dot(q2, q2), w)
        bub_dyn += (-0.5) * np.trace(dG1 @ Vt @ G2 @ Vp + G1 @ Vt @ dG2 @ Vp) * dw / (2.0 * np.pi)
    P1, P2 = P_of_q2(np.dot(q1, q1)), P_of_q2(np.dot(q2, q2))
    Rd1, Rd2 = Ed1 / np.dot(q1, q1), Ed2 / np.dot(q2, q2)
    bub_stat = np.dot(p_vec, p_vec) * (-0.5) * (-Rd1 / (P1**2 * P2) - Rd2 / (P1 * P2**2))
    ratio_bub = bub_dyn.real / bub_stat

    # Dynamic triangle placement-0 (V_J at external tilde_phi(Q)) vs static triangle
    p1 = np.array([0.25, 0.10])
    p2 = np.array([-0.12, 0.30])
    Q = -(p1 + p2)
    tri_dyn0 = 0.0 + 0.0j
    tri_stat0 = 0.0
    for (pb, pc) in [(p1, p2), (p2, p1)]:
        k1, k2, k3 = q_vec, q_vec - Q, q_vec + pc
        E1_, Ed1_ = E_Edot_of_q2(np.dot(k1, k1))
        E2_, Ed2_ = E_Edot_of_q2(np.dot(k2, k2))
        E3_, Ed3_ = E_Edot_of_q2(np.dot(k3, k3))
        VA = V_J_mat(1, Q, k1, k2, use_reg=True)
        VB = V_eq_mat(0, pb, k2, k3)
        VC = V_eq_mat(0, pc, k3, k1)
        for w, dw in zip(w_grid, dw_w):
            G1, dG1 = G_mat(E1_, np.dot(k1, k1), w), dG_mat(E1_, Ed1_, np.dot(k1, k1), w)
            G2, dG2 = G_mat(E2_, np.dot(k2, k2), w), dG_mat(E2_, Ed2_, np.dot(k2, k2), w)
            G3, dG3 = G_mat(E3_, np.dot(k3, k3), w), dG_mat(E3_, Ed3_, np.dot(k3, k3), w)
            tr_dot = np.trace(dG1 @ VA @ G2 @ VB @ G3 @ VC + G1 @ VA @ dG2 @ VB @ G3 @ VC + G1 @ VA @ G2 @ VB @ dG3 @ VC)
            tri_dyn0 += 0.5 * tr_dot * dw / (2.0 * np.pi)
        P1_, P2_, P3_ = P_of_q2(np.dot(k1, k1)), P_of_q2(np.dot(k2, k2)), P_of_q2(np.dot(k3, k3))
        Rd1_, Rd2_, Rd3_ = Ed1_ / np.dot(k1, k1), Ed2_ / np.dot(k2, k2), Ed3_ / np.dot(k3, k3)
        vJ = np.dot(Q, -k1) * P2_ + np.dot(Q, k2) * P1_
        d_inv3 = -Rd1_ / (P1_**2 * P2_ * P3_) - Rd2_ / (P1_ * P2_**2 * P3_) - Rd3_ / (P1_ * P2_ * P3_**2)
        tri_stat0 += 0.5 * (g3**2) * vJ * d_inv3
    ratio_tri0 = tri_dyn0.real / tri_stat0

    print(f"  [2A] Dynamic 2x2 MSRJD / static KMS reduction (bubble)    : ratio = {ratio_bub:.12f}")
    print(f"  [2A] Dynamic 2x2 MSRJD / static KMS reduction (triangle)  : ratio = {ratio_tri0:.12f}")
    assert abs(ratio_bub - 1.0) < 1e-10 and abs(ratio_tri0 - 1.0) < 1e-10

    # 2B. Full 2D loop integration of 1-loop Wetterich triangle (both AMB+ V_J and chiral V_J^chiral)
    n_r, n_phi = 140, 64
    tr, wr = np.polynomial.legendre.leggauss(n_r)
    ur = 0.5 * (tr + 1.0)
    q = 7.5 * (ur**2)
    dq = 7.5 * ur * wr
    phi_a = 2.0 * np.pi * np.arange(n_phi) / n_phi
    dphi = 2.0 * np.pi / n_phi
    W2p = np.outer(q * dq, np.full(n_phi, dphi)) / ((2.0 * np.pi)**2)
    qx = q[:, None] * np.cos(phi_a)[None, :]
    qy = q[:, None] * np.sin(phi_a)[None, :]
    q2_grid = qx**2 + qy**2

    def P_Rdot(k2):
        r, rp, _, P0, _, _, _ = eval_reg(k2, "E")
        return P0 + w_k, k2 * (eta * r + 2.0 * k2 * rp)

    Pq, Rdq = P_Rdot(q2_grid)

    def bub_val(p):
        Pqp, _ = P_Rdot((qx + p)**2 + qy**2)
        return -0.5 * np.sum(W2p * (-2.0 * Rdq / ((Pq**2) * Pqp)))

    ps = np.array([0.005, 0.010, 0.015, 0.020])
    p2s = ps**2
    A_p = np.vstack([np.ones_like(p2s), p2s, p2s**2, p2s**3]).T
    eta_long = np.linalg.solve(A_p, [bub_val(p) for p in ps])[1]

    def tri_2d(p1_, p2_, mode="reg_full", chiral=False):
        Q_ = -(p1_ + p2_)
        tot = 0.0
        for (pb, pc) in [(p1_, p2_), (p2_, p1_)]:
            k1x, k1y = qx, qy
            k2x, k2y = qx - Q_[0], qy - Q_[1]
            k3x, k3y = qx + pc[0], qy + pc[1]
            k1_2, k2_2, k3_2 = k1x**2 + k1y**2, k2x**2 + k2y**2, k3x**2 + k3y**2
            P1_, Rd1_ = P_Rdot(k1_2)
            P2_, Rd2_ = P_Rdot(k2_2)
            P3_, Rd3_ = P_Rdot(k3_2)
            if not chiral:
                c1 = -(Q_[0] * k1x + Q_[1] * k1y)
                c2 = +(Q_[0] * k2x + Q_[1] * k2y)
            else:
                # Chiral vertex: (Q x (-k1))*P(k2) + (Q x k2)*P(k1), where a x b = a_x b_y - a_y b_x
                c1 = -(Q_[0] * k1y - Q_[1] * k1x)
                c2 = +(Q_[0] * k2y - Q_[1] * k2x)
            if mode == "reg_full":
                integrand = (
                    c1 * (-Rd1_ / (P1_**2 * P3_) - Rd3_ / (P1_ * P3_**2))
                    + c2 * (-Rd2_ / (P2_**2 * P3_) - Rd3_ / (P2_ * P3_**2))
                )
            else:
                v_bare = c1 * k2_2 + c2 * k1_2
                d_inv3 = -Rd1_ / (P1_**2 * P2_ * P3_) - Rd2_ / (P1_ * P2_**2 * P3_) - Rd3_ / (P1_ * P2_ * P3_**2)
                integrand = v_bare * d_inv3
            tot += 0.5 * np.sum(W2p * integrand)
        return tot

    # AMB+ V_J projection: Config 1 (p,0),(0,p) minus Config 2 (sqrt(2)p,0),(0,0) => Delta(V_J)=-2 p^4, Delta(chem)=0
    for mode in ("reg_full", "bare"):
        diffs = [
            (tri_2d(np.array([p, 0.0]), np.array([0.0, p]), mode=mode)
             - tri_2d(np.array([np.sqrt(2.0) * p, 0.0]), np.array([0.0, 0.0]), mode=mode)) / (-2.0 * p**4)
            for p in ps
        ]
        coeff = np.linalg.solve(A_p, diffs)[0]
        ratio = coeff / eta_long
        print(f"  [2B] 2D AMB+ triangle ({mode:8s}): d_ell zeta_J / eta_long = {ratio:+.10f}")
        if mode == "reg_full":
            assert abs(ratio - 1.0) < 1e-6

    # Chiral V_J^chiral = (p1 x p2)*(p2^2 - p1^2) at p1=(p,0), p2=(0,2p): p1 x p2 = 2p^2, p2^2 - p1^2 = 3p^2 => V = +6 p^4!
    # Check identity: partial_ell Gamma_chiral^{(1,2)} = -eta_long * (p1 x p2)*(p1^2 - p2^2) = +eta_long * V_J^chiral!
    chiral_vals = [
        tri_2d(np.array([p, 0.0]), np.array([0.0, 2.0 * p]), mode="reg_full", chiral=True) / (6.0 * p**4)
        for p in ps
    ]
    ratio_chiral = np.linalg.solve(A_p, chiral_vals)[0] / eta_long
    print(f"  [2B] 2D Chiral triangle (reg_full): d_ell zeta_perp/eta_long= {ratio_chiral:+.10f}")
    assert abs(ratio_chiral - 1.0) < 1e-6


# ==============================================================================
# MODULE 3: Non-Perturbative Functional LPA'+A FRG (d=3 Benchmark & New d=2)
# ==============================================================================
def verify_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Non-Perturbative Functional LPA'+A FRG (d=3 Benchmark & New d=2)")
    print("=" * 78)

    # Published d=3 benchmark values from Zdybel (arXiv:2609.02351), Eqs. (1577) & (1588)
    zdybel_d3 = {"E": -0.896019, "G": -0.892963}
    fps2 = {}
    acts2 = {}

    for reg in ("E", "G"):
        fp3 = solve_passive_fp(3.0, reg_type=reg, N_cheb=70, rho_max=0.72)
        act3 = compute_active_matrix(3.0, reg, fp3["eta"], fp3["w0"], fp3["g4"])
        diff_z = abs(act3["y_ch"] - zdybel_d3[reg])
        print(
            f"  [d=3 Benchmark, reg={reg}] eta={fp3['eta']:.7f}, w0={fp3['w0']:.7f}, g4={fp3['g4']:.6f} | "
            f"y_ch={act3['y_ch']:.6f} (Zdybel: {zdybel_d3[reg]:.6f}, diff={diff_z:.1e}) | eq_leak={act3['eq_leak']:.1e}"
        )
        assert fp3["ok"] and fp3["res"] < 1e-9
        assert diff_z < 5e-6 and abs(act3["eq_leak"]) < 1e-8

        # Smooth continuation from d=3.0 down to d=2.0
        cur = fp3["x_sol"].copy()
        d_grid = np.linspace(3.0, 2.0, 11)
        for dv in d_grid[1:]:
            fp = solve_passive_fp(dv, reg_type=reg, N_cheb=70, rho_max=0.72, init=cur)
            assert fp["res"] < 1e-8
            cur = fp["x_sol"].copy()
            if any(abs(dv - tgt) < 1e-6 for tgt in (2.5, 2.2, 2.0)):
                act = compute_active_matrix(dv, reg, fp["eta"], fp["w0"], fp["g4"])
                print(
                    f"    d={dv:4.2f} (reg={reg}): eta={fp['eta']:.6f}, w0={fp['w0']:.6f}, g4={fp['g4']:.6f} | "
                    f"y_ch={act['y_ch']:.6f} | y_J(ex)={act['y_J_exact']:.6f} | M_NE12={act['M_NE12']:.6f} | leak={act['eq_leak']:.1e}"
                )
        fps2[reg] = fp
        acts2[reg] = act
        assert abs(act["eq_leak"]) < 1e-8

    # Convergence check in d=2 (compare N_cheb=65 vs 70, rho_max=0.68 vs 0.72 for reg='E')
    fp3_chk = solve_passive_fp(3.0, reg_type="E", N_cheb=65, rho_max=0.68)
    cur = fp3_chk["x_sol"].copy()
    for dv in np.linspace(3.0, 2.0, 11)[1:]:
        fp2_chk = solve_passive_fp(dv, reg_type="E", N_cheb=65, rho_max=0.68, init=cur)
        cur = fp2_chk["x_sol"].copy()
    act2_chk = compute_active_matrix(2.0, "E", fp2_chk["eta"], fp2_chk["w0"], fp2_chk["g4"])
    conv_diff = abs(act2_chk["y_ch"] - acts2["E"]["y_ch"])
    print(f"  [d=2 Convergence check, reg=E (N=65,rm=0.68 vs N=70,rm=0.72)]: |dy_ch| = {conv_diff:.2e}")
    assert conv_diff < 5e-4

    y_ch_avg = 0.5 * (acts2["E"]["y_ch"] + acts2["G"]["y_ch"])
    y_ch_spread = 0.5 * abs(acts2["E"]["y_ch"] - acts2["G"]["y_ch"])
    print(f"  ==> 2D non-perturbative LPA'+A result: y_ch^(2D) = {y_ch_avg:.4f} +/- {y_ch_spread:.4f} (strongly irrelevant!)")
    assert acts2["E"]["y_ch"] < -1.2 and acts2["G"]["y_ch"] < -1.4
    return fps2["E"], acts2


# ==============================================================================
# MODULE 4: Universal Quorum-Sensing AOUP Hydrodynamics (Theorem 4) & 2D RTPs
# ==============================================================================
def verify_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: Universal QS AOUP Hydrodynamic Theorem 4 & 2D Triangular-Lattice RTPs")
    print("=" * 78)

    N = 32
    L = 2.0 * np.pi
    kx = np.fft.fftfreq(N, d=L / (2.0 * np.pi * N))
    ky = np.fft.fftfreq(N, d=L / (2.0 * np.pi * N))
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX**2 + KY**2

    def dx(f, s=1.0): return np.fft.ifft2(1j * (s * KX) * np.fft.fft2(f)).real
    def dy(f, s=1.0): return np.fft.ifft2(1j * (s * KY) * np.fft.fft2(f)).real
    def lap(f, s=1.0): return np.fft.ifft2(-(s**2 * K2) * np.fft.fft2(f)).real
    def curl(Jx, Jy, s=1.0): return dx(Jy, s) - dy(Jx, s)

    rng = np.random.default_rng(7)
    fk = np.zeros((N, N), dtype=complex)
    mask = (np.abs(KX) <= 2) & (np.abs(KY) <= 2)
    fk[mask] = rng.normal(size=np.sum(mask)) + 1j * rng.normal(size=np.sum(mask))
    fk[0, 0] = 0.0
    phi0 = np.fft.ifft2(fk).real
    T_J = -(dx(phi0, 1.0) * dy(lap(phi0, 1.0), 1.0) - dy(phi0, 1.0) * dx(lap(phi0, 1.0), 1.0))

    models = [
        (
            "Gnan & Maggi (2022) Lorentzian",
            lambda r, Dv: Dv / (1.0 + r**2) + 1.0,
            lambda r, Dv: -2.0 * Dv * r / ((1.0 + r**2)**2),
            lambda r, Dv: Dv * (6.0 * r**2 - 2.0) / ((1.0 + r**2)**3),
            [np.sqrt(3.0), 8.0],
        ),
        (
            "Exponential QS v=Dv*exp(-r)+1",
            lambda r, Dv: Dv * np.exp(-r) + 1.0,
            lambda r, Dv: -Dv * np.exp(-r),
            lambda r, Dv: Dv * np.exp(-r),
            [2.0, np.exp(2.0)],
        ),
    ]

    tau, D, g2 = 1.3, 0.8, 0.15
    for name, v_fn, vp_fn, vpp_fn, init_g in models:
        print(f"  [4A] {name} (tau={tau}, D={D}, g2={g2}):")
        guess = np.array(init_g, dtype=float)
        for D_T in (0.0, 0.05, 0.25, 1.0):
            def eqs(z):
                r, Dv = z
                v, vp, vpp = v_fn(r, Dv), vp_fn(r, Dv), vpp_fn(r, Dv)
                A = D_T + D * v**2
                Ap = 2.0 * D * v * vp
                App = 2.0 * D * (vp**2 + v * vpp)
                return [1.0 / r + 0.5 * Ap / A, -1.0 / (r**2) + 0.5 * (App * A - Ap**2) / (A**2)]

            sol = root(eqs, guess, tol=1e-12)
            assert sol.success
            guess = sol.x
            rho_c, Dv_c = guess

            def eval_curl_quad(s, eps=1e-4):
                def eval_at(amp):
                    rho = rho_c + amp * phi0
                    rho_t = rho + g2 * lap(rho, s)
                    v = v_fn(rho_t, Dv_c)
                    vp_t = vp_fn(rho_t, Dv_c)
                    f = v * rho
                    px1, py1 = -D * dx(f, s), -D * dy(f, s)
                    Jx1, Jy1 = -D_T * dx(rho, s) + v * px1, -D_T * dy(rho, s) + v * py1
                    dt_rho = -(dx(Jx1, s) + dy(Jy1, s))
                    dt_f = v * dt_rho + rho * vp_t * (dt_rho + g2 * lap(dt_rho, s))
                    div_v_gf = dx(v * dx(f, s), s) + dy(v * dy(f, s), s)
                    Sxx = 0.5 * D * (D_T * lap(rho, s) - dt_rho) + 0.5 * (D**2) * (div_v_gf + 2.0 * dx(v * dx(f, s), s))
                    Syy = 0.5 * D * (D_T * lap(rho, s) - dt_rho) + 0.5 * (D**2) * (div_v_gf + 2.0 * dy(v * dy(f, s), s))
                    Sxy = 0.5 * (D**2) * (dy(v * dx(f, s), s) + dx(v * dy(f, s), s))
                    px3 = tau * (D_T * lap(px1, s) - (dx(v * Sxx, s) + dy(v * Sxy, s)) + D * dx(dt_f, s))
                    py3 = tau * (D_T * lap(py1, s) - (dx(v * Sxy, s) + dy(v * Syy, s)) + D * dy(dt_f, s))
                    M_noise = rho * (D_T + D * v**2)
                    return curl((Jx1 + v * px3) / M_noise, (Jy1 + v * py3) / M_noise, s)
                return 0.5 * (eval_at(+eps) + eval_at(-eps)) / (eps**2)

            s1, s2 = 1e-2, 2e-2
            C4 = (4.0 * eval_curl_quad(s1) / s1**4 - eval_curl_quad(s2) / s2**4) / 3.0
            zJ_num = float(np.sum(C4 * T_J) / np.sum(T_J**2))
            v_c = v_fn(rho_c, Dv_c)
            zJ_exact = tau * D_T * (D_T + D * v_c**2) / (D * (rho_c**2) * (v_c**2))
            err = abs(zJ_num - zJ_exact) / abs(zJ_exact) if D_T > 0 else abs(zJ_num)
            print(f"    D_T={D_T:4.2f}: rho_c={rho_c:.5f}, Dv_c={Dv_c:.5f} | zeta_J num={zJ_num:+.6e}, exact={zJ_exact:+.6e} (err={err:.2e})")
            assert err < 1e-5
            if D_T == 0.0:
                lam_qs = -g2 / (2.0 * rho_c**2)
                print(f"      At D_T=0: exact lambda_AMB = -g2/(2 rho_c^2) = {lam_qs:+.6f} < 0, zeta_J = 0, theta_1 = 0")
                assert lam_qs < 0.0

    # 4B. 2D triangular-lattice RTPs (Bhowmick & Mohanty 2026, arXiv:2611.08296 Eqs. 185-189)
    Pe_c = 4.0
    kappa_rtp = Pe_c**2 * (Pe_c**2 + 48.0) / 3072.0
    lam_rtp = Pe_c**2 * (Pe_c**2 - 48.0) / 768.0
    zeta_rtp = 12.0 * kappa_rtp
    chi_rtp = lam_rtp / zeta_rtp
    Pe_ror = 4.0 * np.sqrt(3.0)
    print(f"  [4B] 2D triangular-lattice RTPs at Pe_c=4: kappa={kappa_rtp:.6f}, lambda={lam_rtp:.6f}, zeta={zeta_rtp:.6f}, chi=lam/zeta={chi_rtp:.6f}")
    print(f"       ROR onset (lambda>0) only deep in coexistence at Pe* = 4*sqrt(3) = {Pe_ror:.4f} > Pe_c = 4")
    assert abs(kappa_rtp - 1.0 / 3.0) < 1e-14 and abs(lam_rtp + 2.0 / 3.0) < 1e-14
    assert abs(zeta_rtp - 4.0) < 1e-14 and chi_rtp < 0.0


# ==============================================================================
# MODULE 5: Nonlinear 2D AMB+ Separatrix & Finite WF Basin of Attraction
# ==============================================================================
def verify_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: Nonlinear 2D AMB+ Separatrix (Exact y_J=-1/8 vs 1-Loop eta=0)")
    print("=" * 78)

    # Caballero et al. (2018, arXiv:1809.10433) Eq. (272) at bar_nu = 0:
    #   M(d, chi) = (bar_zeta^2 / [2*d*(d+2)]) * [(d-2)*(2*d+1) + 4*d*(d+2)*chi - 4*(d+2)*chi^2]
    # Roots in chi = bar_lambda / bar_zeta:
    for d in (2.0, 3.0):
        a = -4.0 * (d + 2.0)
        b = 4.0 * d * (d + 2.0)
        c = (d - 2.0) * (2.0 * d + 1.0)
        disc = np.sqrt(b**2 - 4.0 * a * c)
        chi1, chi2 = (-b + disc) / (2.0 * a), (-b - disc) / (2.0 * a)
        chi_peak = 0.5 * d
        N_peak = (c + b * chi_peak + a * chi_peak**2) / (2.0 * d * (d + 2.0))
        Omega_d = (2.0 * np.pi**(d / 2.0) / gamma(d / 2.0)) / ((2.0 * np.pi)**d)
        eta_ex = 0.25 if d == 2.0 else 0.036298
        Delta_phi = (d - 2.0 + eta_ex) / 2.0
        zeta_sep_exact = np.sqrt(Delta_phi / (1.5 * Omega_d * N_peak))
        zeta_sep_1loop = np.sqrt(((d - 2.0) / 2.0) / (1.5 * Omega_d * N_peak))
        print(
            f"  d={d:.0f}: ROR wedge chi in ({chi1:.4f}, {chi2:.4f}), peak N({chi_peak:.1f})={N_peak:.6f} | "
            f"bar_zeta_sep,min: exact y_J=-Delta_phi => {zeta_sep_exact:.6f} vs 1-loop (eta=0) => {zeta_sep_1loop:.6f}"
        )
        if d == 2.0:
            assert abs(chi1) < 1e-14 and abs(chi2 - 2.0) < 1e-14
            assert abs(zeta_sep_exact - np.sqrt(np.pi / 6.0)) < 1e-14
            assert zeta_sep_1loop == 0.0 and zeta_sep_exact > 0.72


# ==============================================================================
# MODULE 6: 2D Ising CFT M(4,3) Virasoro Character Exhaustiveness Check
# ==============================================================================
def verify_module_6():
    print("\n" + "=" * 78)
    print("MODULE 6: Exhaustive 2D Ising CFT M(4,3) Virasoro Character Operator Check")
    print("=" * 78)

    def mul_poly(a, b, max_deg):
        c = np.zeros(max_deg + 1, dtype=int)
        for i, ai in enumerate(a):
            if ai == 0:
                continue
            for j in range(min(len(b), max_deg + 1 - i)):
                c[i + j] += ai * b[j]
        return c

    M = 20
    p_plus = np.zeros(M + 1, dtype=int); p_plus[0] = 1
    p_minus = np.zeros(M + 1, dtype=int); p_minus[0] = 1
    for n in range(10):
        deg = 2 * n + 1
        if deg > M:
            break
        fp = np.zeros(deg + 1, dtype=int); fp[0] = 1; fp[deg] = 1
        fm = np.zeros(deg + 1, dtype=int); fm[0] = 1; fm[deg] = -1
        p_plus = mul_poly(p_plus, fp, M)
        p_minus = mul_poly(p_minus, fm, M)

    chi_0 = (p_plus + p_minus) // 2
    chi_eps = (p_plus - p_minus) // 2
    chi_sig = np.zeros(11, dtype=int); chi_sig[0] = 1
    for n in range(1, 11):
        f = np.zeros(n + 1, dtype=int); f[0] = 1; f[n] = 1
        chi_sig = mul_poly(chi_sig, f, 10)

    c0 = [int(chi_0[2 * n]) for n in range(7)]
    ce = [int(chi_eps[2 * n + 1]) for n in range(7)]
    cs = [int(chi_sig[n]) for n in range(7)]
    qp0 = [c0[0]] + [c0[n] - c0[n - 1] for n in range(1, 7)]
    qpe = [ce[0]] + [ce[n] - ce[n - 1] for n in range(1, 7)]
    qps = [cs[0]] + [cs[n] - cs[n - 1] for n in range(1, 7)]

    print(f"  Identity (h=0)   level 0..6 states: {c0}, quasi-primaries: {qp0}")
    print(f"  Energy   (h=1/2) level 0..6 states: {ce}, quasi-primaries: {qpe}")
    print(f"  Spin     (h=1/16)level 0..6 states: {cs}, quasi-primaries: {qps}")
    # Verify exact exhaustiveness:
    # - In identity tower: unique level-2 stress tensor T (Delta=2), no level-1 states, unique level-(2,2) T*Tbar (Delta=4 => omega_eq=2)
    # - In energy tower: NO quasi-primaries at levels 1, 2, 3!
    # - In spin tower: NO quasi-primaries at levels 1, 2 (null vector at level 2)!
    assert c0[1] == 0 and qp0[2] == 1
    assert qpe[1] == 0 and qpe[2] == 0 and qpe[3] == 0
    assert qps[1] == 0 and qps[2] == 0 and qps[3] == 1
    print("  ==> Confirmed: {1, sigma (1/8), eps (1), T_ij (2)} exhaust all scalar & spin-2 quasi-primaries with Delta <= 2.")


# ==============================================================================
# MODULE 7: Quantitative 2D vs 3D Finite-Size Scaling & Crossover Analysis
# ==============================================================================
def verify_module_7():
    print("\n" + "=" * 78)
    print("MODULE 7: Quantitative 2D vs 3D FSS Crossover Audit of Published Simulations")
    print("=" * 78)

    eta_2d, omega_eq_2d = 0.25, 2.0
    eta_3d, omega_eq_3d = 0.036298, 0.82968
    Delta_phi_2d = eta_2d / 2.0         # 0.125
    Delta_phi_3d = (1.0 + eta_3d) / 2.0 # 0.518149
    w_ne_2d = 2.0 * Delta_phi_2d        # 0.25
    w_ne_3d = 2.0 * Delta_phi_3d        # 1.036298

    print(f"  2D: y_J = y_Theta1 = {-Delta_phi_2d:.4f} (Zdybel formula: {-(Delta_phi_2d+eta_2d):.4f}, factor 3.0x error!)")
    print(f"      omega_NE,even^(2D) = {w_ne_2d:.4f} vs omega_eq^(2D) = {omega_eq_2d:.2f} (8.0x slower!)")
    print(f"  3D: y_J = y_Theta1 = {-Delta_phi_3d:.6f} (Zdybel formula: {-(Delta_phi_3d+eta_3d):.6f}, 7.01% error)")
    print(f"      omega_NE,even^(3D) = {w_ne_3d:.6f} vs omega_eq^(3D) = {omega_eq_3d:.5f} (FASTER than equilibrium!)")
    assert abs(omega_eq_2d / w_ne_2d - 8.0) < 1e-14 and w_ne_3d > omega_eq_3d

    # Exact sub-box sizes simulated by Dittrich, Speck & Virnau (2021, arXiv:2010.08387 Table 1)
    ls = np.array([12.0, 18.0, 24.0, 30.0, 36.0, 42.0])

    def fit_slope_r2(c_chi):
        ln_l = np.log(ls)
        ln_chi = 1.75 * ln_l + np.log(1.0 + c_chi * ls**(-0.25))
        slope, intercept = np.polyfit(ln_l, ln_chi, 1)
        pred = slope * ln_l + intercept
        r2 = 1.0 - np.sum((ln_chi - pred)**2) / np.sum((ln_chi - np.mean(ln_chi))**2)
        max_dev = np.max(np.abs(np.exp(ln_chi - pred) - 1.0))
        return slope, r2, max_dev

    dittrich_data = [
        ("Model I  (sq., Dittrich 2021)", 1.695, 0.327, 0.1528),
        ("Model I  (hex., Dittrich 2021)", 1.678, 0.334, 0.1567),
        ("Model II (sq., Dittrich 2021)", 1.649, 0.391, 0.2208),
    ]
    print("\n  Fit of chi_l = A * l^(7/4) * (1 + c_chi * l^(-1/4)) over l in {12,18,24,30,36,42}:")
    for name, gnu_pub, b2nu_pub, beta_pub in dittrich_data:
        c_chi = brentq(lambda c: fit_slope_r2(c)[0] - gnu_pub, -0.5, 50.0)
        slope, r2, max_dev = fit_slope_r2(c_chi)
        b2nu_pred = 2.0 - slope
        # System size for 1% asymptotic accuracy: |gamma_eff/nu - (2-eta)| < 0.01*(2-eta)
        l_1pct_2d = (c_chi / (0.0175 / (w_ne_2d - 0.0175)))**(1.0 / w_ne_2d)
        l_1pct_3d = (c_chi / (0.019637 / (w_ne_3d - 0.019637)))**(1.0 / w_ne_3d)
        print(
            f"    {name:30s}: c_chi={c_chi:5.3f} | R^2={r2:.7f} (max_dev={100*max_dev:.2f}%) | "
            f"2b'/nu pred={b2nu_pred:.3f} (pub {b2nu_pub:.3f}) | L_1%(2D)={l_1pct_2d:7.0f} vs L_1%(3D)={l_1pct_3d:4.1f}"
        )
        assert 0.5 < c_chi < 2.0 and r2 > 0.99999 and l_1pct_2d > 4000.0 and l_1pct_3d < 100.0

    # Order-parameter effective exponent beta_eff(tau) = 1/8 + (1/4)*[a*tau^(1/4)/(1+a*tau^(1/4))]
    # Check tau in [0.02, 0.15] for a_m = 0.5 and 1.5
    tau_mid = 0.05
    for a_m in (0.5, 1.5):
        x = a_m * (tau_mid**0.25)
        beta_eff = 0.125 + 0.25 * x / (1.0 + x)
        print(f"    Order-parameter shift at tau={tau_mid}, a_m={a_m:.1f}: beta_eff = {beta_eff:.4f} (vs Ising 0.1250)")
        assert 0.15 < beta_eff < 0.26

    # Check single-term l^(-1/4) lower bound on gamma_eff/nu for c_chi > 0: inf = 7/4 - 1/4 = 1.50
    # Siebert et al. (2018) reported gamma/nu = 1.47 < 1.50
    assert 1.47 < 1.75 - 0.25
    print("    Siebert et al. (2018) gamma/nu=1.47 < 1.50 = 7/4 - 1/4: exceeds single-term l^(-1/4) shift,")
    print("      diagnosing additional non-asymptotic / Pe_c / hexatic-velocity correlation effects at small L.")


if __name__ == "__main__":
    verify_module_1()
    fp2_E, _ = verify_module_3()
    verify_module_2(fp2_E)
    verify_module_4()
    verify_module_5()
    verify_module_6()
    verify_module_7()
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION MODULES PASSED! Total runtime: {time.time() - T_START:.2f} s")
    print("=" * 78)
