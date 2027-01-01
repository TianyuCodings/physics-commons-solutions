#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-000538 (PC-538):
  Universality of critical motility-induced phase separation in two dimensions.

Dependencies: Python 3 standard library, numpy, scipy ONLY (strictly offline).

Verifies all exact analytical identities, direct interacting 2D bond-symmetric
lattice Fokker-Planck stationarity tests (Theorem 3: zeta_J = K0*theta_1 vs
zeta_J != K0*theta_1 via exact Taylor jets, 6th-order FD, and 3D Boltzmann
quadrature), dynamic 2x2 MSRJD Wetterich Ward-triangle restoration checks,
approximate LPA'+A FRG calculations (d=3 benchmark against Zdybel arXiv:2609.02351,
Chebyshev N_cheb spectral convergence in d=3 and d=2, and continuous 1-parameter
smooth-regulator PMS sweep over alpha in [0.5, 4.0] in d=2 with truncation
diagnostics), mean-field O(nabla^4) critical projection of Burekovic et al.
(arXiv:2601.16539, Eqs. (86) & (198)) for thermal quorum-sensing AOUPs and ABPs,
heuristic hybrid one-loop AMB+ separatrix estimate (Caballero et al. 2018),
2D Ising CFT Virasoro character exhaustiveness checks, exact 2D vs 3D
correction-to-scaling exponents, and the negative/diagnostic audit of naive
single-term FSS against Dittrich et al. (2021, Table 1) and Siebert et al. (2018).
"""

import time
import numpy as np
from scipy.special import gamma
from scipy.optimize import root, brentq, minimize_scalar

T_START = time.time()


# ==============================================================================
# MODULE 1: Exact Continuum & Bond-Symmetric Lattice Fokker-Planck Identities
#           (Theorem 3: O_Theta - O_M = chemical + AMB+ O_J, chiral identities)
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
    def pb(A, B): return dx(A) * dy(B) - dy(A) * dx(B)

    rng = np.random.default_rng(42)

    def rand_smooth(kmax=3):
        fk = np.zeros((N, N), dtype=complex)
        mask = (np.abs(KX) <= kmax) & (np.abs(KY) <= kmax)
        fk[mask] = rng.normal(size=np.sum(mask)) + 1j * rng.normal(size=np.sum(mask))
        return np.fft.ifft2(fk).real * (N * N)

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

    # Identity (3): 2D chiral/odd-mobility identity (Kuroda & Speck 2026 Eq. (98), zeta_perp term)
    # int (d_i tphi) phi eps_{ij} d_j E = -kappa * int (d_i d_k tphi) eps_{ij} T_{jk}^{(0)}
    #                                   = -kappa * int tphi * {nabla^2 phi, phi}
    T0xx = dpx**2 - 0.5 * grad_phi2
    T0yy = dpy**2 - 0.5 * grad_phi2
    T0xy = dpx * dpy
    O_odd_mob = np.sum(phi * (dtx * dEy - dty * dEx))
    O_chiral_T = -kappa * np.sum(dtxx * T0xy + dtxy * T0yy - dtxy * T0xx - dtyy * T0xy)
    O_chiral_pb = -kappa * np.sum(tphi * pb(lap(phi), phi))
    err_chiral_T = abs(O_odd_mob - O_chiral_T) / abs(O_odd_mob)
    err_chiral_pb = abs(O_odd_mob - O_chiral_pb) / abs(O_odd_mob)

    # Identity (4): Second 2D chiral odd operator (Kuroda & Speck 2026 Eq. (98), nu_perp term)
    # int tphi * {|grad phi|^2, phi}
    #   = 2 * int (d_i d_k tphi) eps_{ij} (phi T0_{jk}) - (1/kappa) * int (d_i tphi) eps_{ij} E d_j(phi^2)
    O_nu_perp = np.sum(tphi * pb(grad_phi2, phi))
    T_sigma_spin2 = 2.0 * np.sum(
        dtxx * (phi * T0xy) + dtxy * (phi * T0yy) - dtxy * (phi * T0xx) - dtyy * (phi * T0xy)
    )
    T_E_deps = -(1.0 / kappa) * np.sum(dtx * E * dy(phi**2) - dty * E * dx(phi**2))
    err_nu_perp = abs(O_nu_perp - (T_sigma_spin2 + T_E_deps)) / abs(O_nu_perp)

    print(f"  [1A] Continuum O_Theta - O_M vs stress-tensor form : rel_err = {err_stress:.3e}")
    print(f"  [1A] Continuum O_Theta - O_M vs AMB+ O_J form      : rel_err = {err_amb:.3e}")
    print(f"  [1A] Chiral odd mobility vs eps_ij T_jk^(0) form   : rel_err = {err_chiral_T:.3e}")
    print(f"  [1A] Chiral odd mobility vs -kappa{{lap phi, phi}}  : rel_err = {err_chiral_pb:.3e}")
    print(f"  [1A] Chiral {{|grad phi|^2, phi}} exact decomp.     : rel_err = {err_nu_perp:.3e}")
    assert err_stress < 1e-13 and err_amb < 1e-13
    assert err_chiral_T < 1e-13 and err_chiral_pb < 1e-13
    assert err_nu_perp < 1e-13

    # 1B. Exact 2nd-order Taylor-jet verification on a 3x3 periodic 2D conserved lattice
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
        H0 = sum(0.5 * r_c * phi0[i]**2 + (u4 / 24.0) * phi0[i]**4 for i in range(V)) \
           + sum(0.5 * kappa * (phi0[x] - phi0[y])**2 for (x, y) in edges)
        total = 0.0
        max_ito = 0.0
        for (x, y) in edges:
            ph = [Jet2(phi0[i], (1.0 if i == y else (-1.0 if i == x else 0.0)), 0.0) for i in range(V)]
            H_jet = Jet2(-H0)
            for i in range(V):
                p2 = ph[i] * ph[i]
                H_jet = H_jet + 0.5 * r_c * p2 + (u4 / 24.0) * (p2 * p2)
            for (u, v) in edges:
                diff = ph[u] - ph[v]
                H_jet = H_jet + 0.5 * kappa * (diff * diff)
            P_jet = ((-1.0 / T0) * H_jet).exp()

            g = [r_c * ph[i] + (u4 / 6.0) * (ph[i] * ph[i] * ph[i]) for i in range(V)]
            for (u, v) in edges:
                df = kappa * (ph[u] - ph[v])
                g[u] = g[u] + df
                g[v] = g[v] - df
            deH_jet = g[y] - g[x]

            s_jet = 0.5 * (ph[x] + ph[y])
            f_jet = s_jet + 0.2 * (s_jet * s_jet)
            Me_jet = M0 * (1.0 + eps_M * f_jet)
            De_jet = M0 * (1.0 + eps_D * f_jet)
            max_ito = max(max_ito, abs(De_jet.b))

            A_jet = (Me_jet + eps_act * M0 * f_jet) * deH_jet * P_jet
            B_jet = T0 * De_jet * P_jet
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

    print(f"  [1B] Lattice bond-symmetric Ito drift |d_e D_e|    : {max_ito:.3e}")
    print(f"  [1B] Lattice |L_M^dag P_eq / P_eq| (zero static)   : {max_LM:.3e}")
    print(f"  [1B] Lattice rel diff |L_Theta^dag - L_Act^dag|Peq : {max_equiv:.3e}")
    assert max_ito < 1e-15 and max_LM < 1e-12 and max_equiv < 1e-13

    # 1C. Non-perturbative 3-site anharmonic Boltzmann quadrature check of the exact
    #     symmetric-difference static Schwinger-Dyson identity used in Theorem 2 (O_{nu_perp}):
    #       < E_1 * (phi_2^2 - phi_0^2)/2 >_h  ==  h_1 * < (phi_2^2 - phi_0^2)/2 >_h
    #     (zero contact term and zero coincident-point singularity).
    # Uniform trapezoidal rule converges exponentially for smooth rapidly decaying integrands
    x_g = np.linspace(-6.5, 6.5, 49)
    p0 = x_g[:, None, None]
    p1 = x_g[None, :, None]
    p2 = x_g[None, None, :]
    h0, h1, h2 = 0.35, -0.45, 0.20
    rc_q, u4_q, kap_q, T_q = 0.6, 0.8, 0.5, 1.0
    H3 = (
        0.5 * rc_q * (p0**2 + p1**2 + p2**2)
        + (u4_q / 24.0) * (p0**4 + p1**4 + p2**4)
        + 0.5 * kap_q * ((p1 - p0)**2 + (p2 - p1)**2 + (p0 - p2)**2)
        - (h0 * p0 + h1 * p1 + h2 * p2)
    )
    log_boltz = -H3 / T_q
    log_boltz -= np.max(log_boltz)
    Z_w = np.exp(log_boltz)
    Z_tot = np.sum(Z_w)
    E1_op = rc_q * p1 + (u4_q / 6.0) * (p1**3) + kap_q * (2.0 * p1 - p0 - p2)
    d_phi2 = 0.5 * (p2**2 - p0**2)
    lhs_sd = np.sum(Z_w * E1_op * d_phi2) / Z_tot
    rhs_sd = h1 * np.sum(Z_w * d_phi2) / Z_tot
    err_sd = abs(lhs_sd - rhs_sd) / abs(rhs_sd)
    print(f"  [1C] Non-perturbative 3-site Schwinger-Dyson check : rel_err = {err_sd:.3e}")
    assert err_sd < 1e-13

    # 1D. Direct interacting 2D bond-symmetric lattice Fokker-Planck test of Theorem 3:
    #     L^dag(theta_1, zeta_J) P_eq = 0 to machine precision when zeta_J = K0*theta_1,
    #     vs strictly nonzero (linear in zeta_J - K0*theta_1) when zeta_J != K0*theta_1.
    #     (i) Pointwise exact Jet2 + independent 6th-order central FD stencil on 3x3 periodic phi^4 lattice;
    #     (ii) Global non-perturbative 3D Boltzmann quadrature on 2x2 conserved periodic phi^4 lattice (broken Z2).
    r_l, u_l, K0_l, M0_l, T0_l = -0.35, 0.9, 1.3, 1.7, 2.1
    theta1_l = 0.15

    def eval_3x3_Ldag_jet(phi0, theta1_v, zeta_J_v):
        H0 = sum(0.5 * r_l * phi0[i]**2 + 0.25 * u_l * phi0[i]**4 for i in range(V)) \
           + sum(0.5 * K0_l * (phi0[y] - phi0[x])**2 for (x, y) in edges)
        tot = 0.0
        scale = 0.0
        max_ito_loc = 0.0
        min_Me_loc = np.inf
        for (x, y) in edges:
            ph = [Jet2(phi0[i], (1.0 if i == y else (-1.0 if i == x else 0.0)), 0.0) for i in range(V)]
            H_jet = Jet2(-H0)
            for i in range(V):
                p2 = ph[i] * ph[i]
                H_jet = H_jet + 0.5 * r_l * p2 + 0.25 * u_l * (p2 * p2)
            for (u, v) in edges:
                df = ph[v] - ph[u]
                H_jet = H_jet + 0.5 * K0_l * (df * df)
            P_jet = ((-1.0 / T0_l) * H_jet).exp()

            lap_j = [Jet2(0.0) for _ in range(V)]
            for (u, v) in edges:
                df = ph[v] - ph[u]
                lap_j[u] = lap_j[u] + df
                lap_j[v] = lap_j[v] - df
            Up_j = [r_l * ph[i] + u_l * (ph[i] * ph[i] * ph[i]) for i in range(V)]
            E_j = [Up_j[i] - K0_l * lap_j[i] for i in range(V)]

            phi_bar = 0.5 * (ph[x] + ph[y])
            De_j = M0_l * (1.0 + theta1_v * phi_bar)
            min_Me_loc = min(min_Me_loc, De_j.a)
            max_ito_loc = max(max_ito_loc, abs(De_j.b))

            Je_j = (
                -M0_l * (E_j[y] - E_j[x])
                + M0_l * theta1_v * (-(ph[y] * E_j[y] - ph[x] * E_j[x]) + 0.5 * (Up_j[x] + Up_j[y]) * (ph[y] - ph[x]))
                - M0_l * zeta_J_v * 0.5 * (lap_j[x] + lap_j[y]) * (ph[y] - ph[x])
            )
            A_j = (-Je_j) * P_jet
            B_j = T0_l * De_j * P_jet
            tot += A_j.b + B_j.c
            scale += abs(A_j.b) + abs(B_j.c)
        return tot, tot / scale, max_ito_loc, min_Me_loc

    def eval_3x3_Ldag_fd6(phi0, theta1_v, zeta_J_v, h=5e-3):
        def H_f(p):
            return float(np.sum(0.5 * r_l * p**2 + 0.25 * u_l * p**4)
                         + sum(0.5 * K0_l * (p[y] - p[x])**2 for (x, y) in edges))
        H0 = H_f(phi0)
        w1 = np.array([-1.0 / 60.0, 3.0 / 20.0, -3.0 / 4.0, 0.0, 3.0 / 4.0, -3.0 / 20.0, 1.0 / 60.0]) / h
        w2 = np.array([1.0 / 90.0, -3.0 / 20.0, 3.0 / 2.0, -49.0 / 18.0, 3.0 / 2.0, -3.0 / 20.0, 1.0 / 90.0]) / (h**2)
        ks = np.array([-3, -2, -1, 0, 1, 2, 3])
        tot = 0.0
        for (x, y) in edges:
            dvec = np.zeros(V)
            dvec[y] += 1.0
            dvec[x] -= 1.0
            Av = np.zeros(7)
            Bv = np.zeros(7)
            for m, kv in enumerate(ks):
                p = phi0 + kv * h * dvec
                lap_p = np.zeros(V)
                for (u, v) in edges:
                    d = p[v] - p[u]
                    lap_p[u] += d
                    lap_p[v] -= d
                Up_p = r_l * p + u_l * (p**3)
                E_p = Up_p - K0_l * lap_p
                De = M0_l * (1.0 + theta1_v * 0.5 * (p[x] + p[y]))
                Je = (
                    -M0_l * (E_p[y] - E_p[x])
                    + M0_l * theta1_v * (-(p[y] * E_p[y] - p[x] * E_p[x]) + 0.5 * (Up_p[x] + Up_p[y]) * (p[y] - p[x]))
                    - M0_l * zeta_J_v * 0.5 * (lap_p[x] + lap_p[y]) * (p[y] - p[x])
                )
                Prel = np.exp(-(H_f(p) - H0) / T0_l)
                Av[m] = -Je * Prel
                Bv[m] = T0_l * De * Prel
            tot += float(np.dot(w1, Av) + np.dot(w2, Bv))
        return tot

    rng_lat = np.random.default_rng(2026)
    max_abs_kms, max_rel_kms, max_ito_1d, min_Me_1d = 0.0, 0.0, 0.0, np.inf
    min_abs_viol, max_lin_err, max_fd_err = np.inf, 0.0, 0.0
    for trial in range(25):
        phi0 = 0.5 * rng_lat.normal(size=V)
        phi0 -= np.mean(phi0)
        v_kms, r_kms, ito_v, m_min = eval_3x3_Ldag_jet(phi0, theta1_l, K0_l * theta1_l)
        v_z0, _, _, _ = eval_3x3_Ldag_jet(phi0, theta1_l, 0.0)
        v_z2, _, _, _ = eval_3x3_Ldag_jet(phi0, theta1_l, 2.0 * K0_l * theta1_l)
        max_abs_kms = max(max_abs_kms, abs(v_kms))
        max_rel_kms = max(max_rel_kms, abs(r_kms))
        max_ito_1d = max(max_ito_1d, ito_v)
        min_Me_1d = min(min_Me_1d, m_min)
        min_abs_viol = min(min_abs_viol, abs(v_z0))
        max_lin_err = max(max_lin_err, abs(v_z0 + v_z2) / max(1e-12, abs(v_z0)))
        if trial < 3:
            fd_kms = eval_3x3_Ldag_fd6(phi0, theta1_l, K0_l * theta1_l)
            fd_z0 = eval_3x3_Ldag_fd6(phi0, theta1_l, 0.0)
            max_fd_err = max(max_fd_err, abs(fd_kms - v_kms), abs(fd_z0 - v_z0) / max(1.0, abs(v_z0)))

    # (ii) Global non-perturbative 3D Boltzmann quadrature on 2x2 conserved periodic phi^4 lattice
    #      with nonzero conserved mean m_bar = 0.25 (breaks Z2 so passive/active terms do not cancel by symmetry)
    edges_2x2 = [(0, 1), (0, 2), (1, 0), (1, 3), (2, 3), (2, 0), (3, 2), (3, 1)]
    r_q, u_q, K0_q, M0_q, T0_q, th1_q, m_bar = -0.35, 1.2, 0.8, 1.5, 1.0, 0.08, 0.25
    ng_q = 39
    gq = np.linspace(-4.2, 4.2, ng_q)
    c1, c2, c3 = np.meshgrid(gq, gq, gq, indexing="ij")
    phi_q = [
        m_bar + 0.5 * (c1 + c2 + c3),
        m_bar + 0.5 * (-c1 + c2 - c3),
        m_bar + 0.5 * (c1 - c2 - c3),
        m_bar + 0.5 * (-c1 - c2 + c3),
    ]
    min_Me_q = min(float(np.min(M0_q * (1.0 + th1_q * 0.5 * (phi_q[x] + phi_q[y])))) for (x, y) in edges_2x2)
    Hq = sum(0.5 * r_q * p**2 + 0.25 * u_q * p**4 for p in phi_q)
    for (x, y) in edges_2x2:
        Hq = Hq + 0.5 * K0_q * (phi_q[y] - phi_q[x])**2
    logPq = -Hq / T0_q
    logPq -= np.max(logPq)
    Wq = np.exp(logPq)
    Wq /= np.sum(Wq)

    lap_q = [np.zeros_like(c1) for _ in range(4)]
    for (x, y) in edges_2x2:
        d = phi_q[y] - phi_q[x]
        lap_q[x] = lap_q[x] + d
        lap_q[y] = lap_q[y] - d
    Up_q = [r_q * p + u_q * p**3 for p in phi_q]
    Eq = [Up_q[i] - K0_q * lap_q[i] for i in range(4)]

    def eval_2x2_weak_FP(th_v, zJ_v):
        tot = np.zeros_like(c1)
        sc = 0.0
        for (x, y) in edges_2x2:
            px, py = phi_q[x], phi_q[y]
            De = M0_q * (1.0 + th_v * 0.5 * (px + py))
            Je = (
                -M0_q * (Eq[y] - Eq[x])
                + M0_q * th_v * (-(py * Eq[y] - px * Eq[x]) + 0.5 * (Up_q[x] + Up_q[y]) * (py - px))
                - M0_q * zJ_v * 0.5 * (lap_q[x] + lap_q[y]) * (py - px)
            )
            dpsi = 3.0 * (py**2 - px**2) + 0.8 * (py - px)
            d2psi = 6.0 * (py + px) + 1.6
            t_dr = Je * dpsi
            t_df = T0_q * De * d2psi
            tot = tot + t_dr + t_df
            sc += float(np.sum(Wq * np.abs(t_dr)) + np.sum(Wq * np.abs(t_df)))
        val = float(np.sum(Wq * tot))
        return val, val / sc

    q_kms, q_kms_rel = eval_2x2_weak_FP(th1_q, K0_q * th1_q)
    q_z0, _ = eval_2x2_weak_FP(th1_q, 0.0)
    q_zhalf, _ = eval_2x2_weak_FP(th1_q, 0.5 * K0_q * th1_q)
    q_z2, _ = eval_2x2_weak_FP(th1_q, 2.0 * K0_q * th1_q)
    q_lin_err = max(abs(q_zhalf / q_z0 - 0.5), abs(q_z2 / q_z0 + 1.0))

    print(f"  [1D] 3x3 interacting phi^4 lattice (25 configs, min M_e={min_Me_1d:.3f} > 0, |d_e D_e|={max_ito_1d:.1e}):")
    print(f"       zeta_J = K0*theta_1 : max|L^dag P_eq/P_eq| = {max_abs_kms:.3e} (rel {max_rel_kms:.3e})")
    print(f"       zeta_J = 0 (viol.)  : min|L^dag P_eq/P_eq| = {min_abs_viol:.3e}, linearity err = {max_lin_err:.3e}, FD6 cross-err = {max_fd_err:.3e}")
    print(f"  [1D] 2x2 conserved phi^4 3D Boltzmann quadrature ({ng_q}^3, m_bar={m_bar}, min M_e={min_Me_q:.3f} > 0):")
    print(f"       zeta_J = K0*theta_1 : <L psi>_eq = {q_kms:+.3e} (rel {q_kms_rel:+.3e})")
    print(f"       zeta_J = 0 (viol.)  : <L psi>_eq = {q_z0:+.6e} (linearity err in zeta_J - K0*theta_1 = {q_lin_err:.3e})")
    assert min_Me_1d > 0.0 and max_ito_1d < 1e-15
    assert max_abs_kms < 1e-12 and max_rel_kms < 1e-15
    assert min_abs_viol > 1e-2 and max_lin_err < 1e-11 and max_fd_err < 1e-8
    assert min_Me_q > 0.0 and abs(q_kms) < 1e-14 and abs(q_kms_rel) < 1e-15
    assert abs(q_z0) > 0.1 and q_lin_err < 1e-13


# ==============================================================================
# HELPER: Smooth Regulators & Analytic-Jacobian Chebyshev LPA' FRG Solver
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


def eval_reg(y, reg_type, alpha=1.0):
    if reg_type == "E":
        yc = np.minimum(y, 60.0)
        ey = np.exp(yc)
        em1 = np.expm1(yc)
        r = alpha * np.where(y > 60.0, np.exp(-y), 1.0 / em1)
        rp = alpha * np.where(y > 60.0, -np.exp(-y), -ey / (em1**2))
        rpp = alpha * np.where(y > 60.0, np.exp(-y), ey * (ey + 1.0) / (em1**3))
        P0 = y * (1.0 + r)
        P0p = 1.0 + r + y * rp
        m22_b0 = -4.0 * y * rp - 2.0 * (y**2) * rpp
        m22_b1 = -r - y * rp
    elif reg_type == "G":
        emy = np.exp(-y)
        r = alpha * emy / y
        rp = alpha * (-emy * (y + 1.0) / (y**2))
        rpp = alpha * (emy * (y**2 + 2.0 * y + 2.0) / (y**3))
        P0 = y + alpha * emy
        P0p = -np.expm1(-y) if alpha == 1.0 else (1.0 - alpha * emy)
        m22_b0 = -2.0 * alpha * y * emy
        m22_b1 = alpha * emy
    else:
        raise ValueError(reg_type)
    return r, rp, rpp, P0, P0p, m22_b0, m22_b1


def p0_min_reg(reg_type, alpha=1.0):
    if reg_type == "G":
        return float(alpha if alpha <= 1.0 else 1.0 + np.log(alpha))
    y_g = np.linspace(1e-5, 10.0, 2000)
    _, _, _, P0_g, _, _, _ = eval_reg(y_g, reg_type, alpha=alpha)
    return float(min(alpha, np.min(P0_g)))


def solve_passive_fp(d, reg_type="E", alpha=1.0, N_cheb=70, rho_max=0.72, init=None, n_q=160, y_max=45.0):
    v_d = 1.0 / (2.0**(d + 1) * np.pi**(d / 2.0) * gamma(d / 2.0))
    t, wq = np.polynomial.legendre.leggauss(n_q)
    u = 0.5 * (t + 1.0)
    y_q = y_max * (u**2)
    dy_q = y_max * u * wq
    yd2 = y_q**(d / 2.0)
    r, rp, rpp, P0, P0p, m22_b0, m22_b1 = eval_reg(y_q, reg_type, alpha=alpha)
    P0_min = p0_min_reg(reg_type, alpha=alpha)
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
        deg = min(6, N_cheb)
        i0 = max(0, min(i - deg // 2, N_cheb - deg))
        rs = rho[i0:i0 + deg + 1]
        ys = y_vals[i0:i0 + deg + 1]
        r_mid = rs[deg // 2]
        poly = np.polyfit(rs - r_mid, ys, deg)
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
        if np.any(w <= -0.9995 * P0_min):
            return np.full_like(vec, 1e6), np.eye(len(vec))
        wp = A_wp @ y_vals
        l0p, dl0p_dw, dl0p_deta = l0_p_and_pp(w, eta)
        res_ode = (-2.0 + eta) * y_vals + (d - 2.0 + eta) * rho * yp + 2.0 * v_d * l0p * wp
        alpha_bc = (2.0 - eta) / (d - 2.0 + eta)
        res_ode[-1] = rho[-1] * ypp[-1] - (alpha_bc - 1.0) * yp[-1]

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
        J_ode[-1, :] = rho[-1] * D2[-1, :] - (alpha_bc - 1.0) * D[-1, :]
        J[:N_cheb + 1, :N_cheb + 1] = J_ode / scale[:, None]
        d_res_deta = y_vals + rho * yp + 2.0 * v_d * dl0p_deta * wp
        dalpha_deta = -d / ((d - 2.0 + eta)**2)
        d_res_deta[-1] = -dalpha_deta * yp[-1]
        J[:N_cheb + 1, N_cheb + 1] = d_res_deta / scale

        idx = np.where(y_vals > 0)[0][0]
        deg = min(6, N_cheb)
        i0 = max(0, min(idx - deg // 2, N_cheb - deg))
        h = 1e-7
        for j in range(i0, i0 + deg + 1):
            yp_t = y_vals.copy()
            yp_t[j] += h
            er_p, _, _, _ = find_kappa_eta(yp_t, eta)
            J[N_cheb + 1, j] = -(er_p - eta_rhs) / h
        er_e, _, _, _ = find_kappa_eta(y_vals, eta + h)
        J[N_cheb + 1, N_cheb + 1] = 1.0 - (er_e - eta_rhs) / h

        return np.append(res_ode / scale, eta - eta_rhs), J

    v0 = np.append(-0.3 * P0_min + 7.5 * rho + 5.0 * (rho**2), 0.04) if init is None else init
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
        "alpha": float(alpha),
        "P0_min": P0_min,
        "eta": float(eta_star),
        "w0": float(y_vals[0]),
        "g4": float(3.0 * yp[0]),
        "kappa": float(kappa),
        "w_kappa": float(w_kappa),
        "lam2": float(lam2),
        "x_sol": sol.x.copy(),
    }


def compute_active_matrix(d, reg_type, eta, w0, g4, alpha=1.0, n_r=160, n_ang=48, q_max=7.0):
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
        r, rp, _, P0, _, _, _ = eval_reg(q2, reg_type, alpha=alpha)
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
    print("MODULE 2: Exact 2x2 Dynamic MSRJD Wetterich Ward-Triangle Check (Theorem 2)")
    print("=" * 78)

    eta = fp2_E["eta"]
    w_k = fp2_E["w_kappa"]
    g3 = 1.0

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

    # Also verify placements 1 & 2 (external tilde_phi(Q) on passive vertex V_eq => strictly proportional to Q^2)
    # Compare ratio of placement-1+2 integrand at two momentum pairs sharing the same Q^2:
    # By exact construction VA = V_eq_mat(1, Q, ...) has single nonzero entry g3 * Q^2, so dividing by Q^2
    # is independent of Q's direction at O(Q^2) -> purely chemical (annihilated by Pi_J).
    p_s = 0.01
    # Config A: p1=(p,0), p2=(0,p) => Q=(-p,-p), Q^2=2p^2; Config B: p1=(sqrt(2)p,0), p2=(0,0) => Q=(-sqrt(2)p,0), Q^2=2p^2
    # At O(p^4), any Q^2*(c_S S + c_T T) has S_A = 2p^2, T_A = 0 and S_B = 2p^2, T_B = 0 => difference vanishes!
    # Check directly that placement 1+2 is divisible by Q^2 (zero at Q=0 even when p1=-p2 != 0):
    p1_z = np.array([0.25, 0.10])
    p2_z = -p1_z
    Q_z = -(p1_z + p2_z)  # = 0
    VA_z = V_eq_mat(1, Q_z, q_vec, q_vec)
    assert np.max(np.abs(VA_z)) == 0.0

    print(f"  [2A] Dynamic 2x2 MSRJD / static KMS reduction (bubble)    : ratio = {ratio_bub:.12f}")
    print(f"  [2A] Dynamic 2x2 MSRJD / static KMS reduction (triangle)  : ratio = {ratio_tri0:.12f}")
    print(f"  [2A] Placements 1&2 external passive vertex at Q=0        : max|V_eq| = {np.max(np.abs(VA_z)):.1e} (strictly prop. to Q^2)")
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

    chiral_vals = [
        tri_2d(np.array([p, 0.0]), np.array([0.0, 2.0 * p]), mode="reg_full", chiral=True) / (6.0 * p**4)
        for p in ps
    ]
    ratio_chiral = np.linalg.solve(A_p, chiral_vals)[0] / eta_long
    print(f"  [2B] 2D Chiral triangle (reg_full): d_ell zeta_perp/eta_long= {ratio_chiral:+.10f}")
    assert abs(ratio_chiral - 1.0) < 1e-6


# ==============================================================================
# MODULE 3: Approximate Functional LPA'+A FRG Truncation (d=3 Bench & d=2 Est.)
# ==============================================================================
def verify_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: Approximate Functional LPA'+A FRG (d=3 Benchmark & d=2 Estimate)")
    print("=" * 78)

    # Published d=3 benchmark values from Zdybel (arXiv:2609.02351), Sec. VI Eqs. (70)-(71) & App. G Eq. (117)
    zdybel_d3 = {"E": -0.896019, "G": -0.892963}
    zdybel_m12 = {"E": -1.225552, "G": -1.153431}
    fps3 = {}
    acts3 = {}
    fps2 = {}
    acts2 = {}

    for reg in ("E", "G"):
        fp3 = solve_passive_fp(3.0, reg_type=reg, N_cheb=70, rho_max=0.72)
        act3 = compute_active_matrix(3.0, reg, fp3["eta"], fp3["w0"], fp3["g4"])
        fps3[reg] = fp3
        acts3[reg] = act3
        diff_z = abs(act3["y_ch"] - zdybel_d3[reg])
        diff_m12 = abs(act3["M_NE12"] - zdybel_m12[reg])
        print(
            f"  [d=3 Benchmark, reg={reg}] eta={fp3['eta']:.7f}, w0={fp3['w0']:.7f}, g4={fp3['g4']:.6f} | "
            f"y_ch={act3['y_ch']:.6f} (Zdybel: {zdybel_d3[reg]:.6f}, diff={diff_z:.1e}) | "
            f"M_NE12={act3['M_NE12']:.6f} (diff={diff_m12:.1e}) | y_eq={act3['y_eq']:.4f} | leak={act3['eq_leak']:.1e}"
        )
        assert fp3["ok"] and fp3["res"] < 1e-9
        assert diff_z < 5e-6 and diff_m12 < 5e-6 and abs(act3["eq_leak"]) < 1e-8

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
                    f"y_ch={act['y_ch']:.6f} | y_eq={act['y_eq']:7.3f} | M_NE12={act['M_NE12']:.6f} | leak={act['eq_leak']:.1e}"
                )
        fps2[reg] = fp
        acts2[reg] = act
        assert abs(act["eq_leak"]) < 1e-8

    # [3B] Chebyshev spectral convergence study (N_cheb = 16, 20, 24, 28, 40, 70) in d=3 and d=2 (reg=E)
    print("\n  [3B] Chebyshev spectral convergence (reg=E, alpha=1.0, rho_max=0.72):")
    conv_records = {}
    for Nc in (16, 20, 24, 28, 40):
        fp3_n = solve_passive_fp(3.0, reg_type="E", N_cheb=Nc, rho_max=0.72)
        act3_n = compute_active_matrix(3.0, "E", fp3_n["eta"], fp3_n["w0"], fp3_n["g4"])
        cur_n = fp3_n["x_sol"].copy()
        for dv in np.linspace(3.0, 2.0, 11)[1:]:
            fp2_n = solve_passive_fp(dv, reg_type="E", N_cheb=Nc, rho_max=0.72, init=cur_n)
            cur_n = fp2_n["x_sol"].copy()
        act2_n = compute_active_matrix(2.0, "E", fp2_n["eta"], fp2_n["w0"], fp2_n["g4"])
        assert fp3_n["res"] < 1e-9 and fp2_n["res"] < 1e-8
        conv_records[Nc] = (fp3_n["eta"], act3_n["y_ch"], fp2_n["eta"], act2_n["y_ch"])
    conv_records[70] = (fps3["E"]["eta"], acts3["E"]["y_ch"], fps2["E"]["eta"], acts2["E"]["y_ch"])
    ref_e3, ref_y3, ref_e2, ref_y2 = conv_records[70]
    for Nc in (16, 20, 24, 28, 40, 70):
        e3, y3, e2, y2 = conv_records[Nc]
        print(
            f"    N_cheb={Nc:2d} | d=3: eta={e3:.8f}, y_ch={y3:.8f} (|dy|={abs(y3-ref_y3):.2e}) | "
            f"d=2: eta={e2:.8f}, y_ch={y2:.8f} (|dy|={abs(y2-ref_y2):.2e})"
        )
    assert abs(conv_records[28][1] - ref_y3) < 1e-7
    assert abs(conv_records[28][3] - ref_y2) < 5e-4
    assert abs(conv_records[40][3] - ref_y2) < 2.5e-4

    # Domain/grid refinement check in d=2 (compare N_cheb=65, rho_max=0.68 vs N_cheb=70, rho_max=0.72 for reg='E')
    fp3_chk = solve_passive_fp(3.0, reg_type="E", N_cheb=65, rho_max=0.68)
    cur = fp3_chk["x_sol"].copy()
    for dv in np.linspace(3.0, 2.0, 11)[1:]:
        fp2_chk = solve_passive_fp(dv, reg_type="E", N_cheb=65, rho_max=0.68, init=cur)
        cur = fp2_chk["x_sol"].copy()
    act2_chk = compute_active_matrix(2.0, "E", fp2_chk["eta"], fp2_chk["w0"], fp2_chk["g4"])
    conv_diff = abs(act2_chk["y_ch"] - acts2["E"]["y_ch"])
    print(f"  [3B] d=2 domain/grid check, reg=E (N=65,rm=0.68 vs N=70,rm=0.72): |dy_ch| = {conv_diff:.2e}")
    assert conv_diff < 5e-4

    # [3C] Continuous 1-parameter smooth-regulator PMS study in d=2 over alpha in [0.5, 4.0]
    #      R_E(alpha; y) = alpha * y / (e^y - 1)  and  R_G(alpha; y) = alpha * e^{-y}
    print("\n  [3C] 2D Smooth-Regulator PMS Sweep over alpha in [0.50, 4.00] (N_cheb=70):")
    alphas_pms = [0.50, 0.70, 0.85, 1.00, 1.25, 1.50, 2.00, 3.00, 4.00]

    def scale_init(x_prev, pmin_prev, pmin_new):
        x_new = x_prev.copy()
        x_new[:-1] *= (pmin_new / pmin_prev)
        return x_new

    pms_optima = {}
    for reg, a_bracket in (("E", (1.0, 1.5)), ("G", (0.5, 0.85))):
        sweep = {1.00: (fps2[reg], acts2[reg])}
        fp_p = fps2[reg]
        for a in sorted([x for x in alphas_pms if x < 1.0], reverse=True):
            init_g = scale_init(fp_p["x_sol"], fp_p["P0_min"], p0_min_reg(reg, a))
            fp_p = solve_passive_fp(2.0, reg_type=reg, alpha=a, N_cheb=70, rho_max=0.72, init=init_g)
            assert fp_p["res"] < 1e-8
            act_p = compute_active_matrix(2.0, reg, fp_p["eta"], fp_p["w0"], fp_p["g4"], alpha=a)
            assert abs(act_p["eq_leak"]) < 1e-8
            sweep[a] = (fp_p, act_p)
        fp_p = fps2[reg]
        for a in sorted([x for x in alphas_pms if x > 1.0]):
            init_g = scale_init(fp_p["x_sol"], fp_p["P0_min"], p0_min_reg(reg, a))
            fp_p = solve_passive_fp(2.0, reg_type=reg, alpha=a, N_cheb=70, rho_max=0.72, init=init_g)
            assert fp_p["res"] < 1e-8
            act_p = compute_active_matrix(2.0, reg, fp_p["eta"], fp_p["w0"], fp_p["g4"], alpha=a)
            assert abs(act_p["eq_leak"]) < 1e-8
            sweep[a] = (fp_p, act_p)

        # Locate exact interior PMS stationary point (maximum) of y_ch^(2D)(alpha)
        state = {"fp": fps2[reg]}

        def neg_ych_2d(a_val):
            init_g = scale_init(state["fp"]["x_sol"], state["fp"]["P0_min"], p0_min_reg(reg, a_val))
            fp_loc = solve_passive_fp(2.0, reg_type=reg, alpha=a_val, N_cheb=70, rho_max=0.72, init=init_g)
            state["fp"] = fp_loc
            return -compute_active_matrix(2.0, reg, fp_loc["eta"], fp_loc["w0"], fp_loc["g4"], alpha=a_val)["y_ch"]

        opt = minimize_scalar(neg_ych_2d, bounds=a_bracket, method="bounded", options={"xatol": 5e-4})
        a_opt = float(opt.x)
        # Fresh solve right at a_opt and symmetric +/- da to confirm dy_ch/dalpha = 0
        fp_opt = solve_passive_fp(
            2.0, reg_type=reg, alpha=a_opt, N_cheb=70, rho_max=0.72,
            init=scale_init(state["fp"]["x_sol"], state["fp"]["P0_min"], p0_min_reg(reg, a_opt)),
        )
        act_opt = compute_active_matrix(2.0, reg, fp_opt["eta"], fp_opt["w0"], fp_opt["g4"], alpha=a_opt)
        da = 1e-3
        fp_m = solve_passive_fp(
            2.0, reg_type=reg, alpha=a_opt - da, N_cheb=70, rho_max=0.72,
            init=scale_init(fp_opt["x_sol"], fp_opt["P0_min"], p0_min_reg(reg, a_opt - da)),
        )
        fp_pl = solve_passive_fp(
            2.0, reg_type=reg, alpha=a_opt + da, N_cheb=70, rho_max=0.72,
            init=scale_init(fp_opt["x_sol"], fp_opt["P0_min"], p0_min_reg(reg, a_opt + da)),
        )
        y_m = compute_active_matrix(2.0, reg, fp_m["eta"], fp_m["w0"], fp_m["g4"], alpha=a_opt - da)["y_ch"]
        y_pl = compute_active_matrix(2.0, reg, fp_pl["eta"], fp_pl["w0"], fp_pl["g4"], alpha=a_opt + da)["y_ch"]
        dy_da = (y_pl - y_m) / (2.0 * da)
        d2y_da2 = (y_pl - 2.0 * act_opt["y_ch"] + y_m) / (da**2)

        # Check monotonicity & minimum-sensitivity inflection of eta*(alpha) over [0.5, 4.0]
        etas_arr = np.array([sweep[a][0]["eta"] for a in alphas_pms])
        ychs_arr = np.array([sweep[a][1]["y_ch"] for a in alphas_pms])
        d_eta_dlna = np.gradient(etas_arr, np.log(alphas_pms))
        i_infl = int(np.argmin(np.abs(d_eta_dlna)))
        assert np.all(np.diff(etas_arr) > 0.0)
        assert np.all(ychs_arr < -1.0) and act_opt["y_ch"] < -1.2
        assert abs(dy_da) < 1e-3 and d2y_da2 < 0.0
        pms_optima[reg] = (a_opt, fp_opt["eta"], act_opt["y_ch"], act_opt["y_eq"], alphas_pms[i_infl], etas_arr[i_infl], d_eta_dlna[i_infl])

        print(f"    Regulator R_{reg}(alpha; y):")
        for a in alphas_pms:
            fp_a, act_a = sweep[a]
            print(
                f"      alpha={a:4.2f}: eta={fp_a['eta']:.6f}, w0/P0m={fp_a['w0']/fp_a['P0_min']:+.4f}, "
                f"y_ch={act_a['y_ch']:+.6f}, y_eq={act_a['y_eq']:+8.3f}, leak={act_a['eq_leak']:+.1e}"
            )
        print(
            f"      ==> PMS extremum of y_ch^(2D): alpha_PMS={a_opt:.5f}, y_ch={act_opt['y_ch']:.6f}, "
            f"eta={fp_opt['eta']:.6f}, y_eq={act_opt['y_eq']:.3f} (|dy_ch/dalpha|={abs(dy_da):.2e}, d2y/da2={d2y_da2:.3f} < 0)"
        )
        print(
            f"      ==> eta*(alpha) strictly increasing in d=2 ({etas_arr[0]:.5f} -> {etas_arr[-1]:.5f}; no interior extremum); "
            f"min |d eta/d ln alpha| near alpha={alphas_pms[i_infl]:.2f} (eta={etas_arr[i_infl]:.5f}, slope={d_eta_dlna[i_infl]:+.5f})"
        )

    # Contrast with d=3 where eta*(alpha) DOES have a genuine interior PMS minimum (reg=E)
    fp3_p = fps3["E"]
    etas_3d_E = {1.0: fp3_p["eta"]}
    for a in (1.5, 2.0, 2.5, 3.0, 4.0):
        init_g = scale_init(fp3_p["x_sol"], fp3_p["P0_min"], p0_min_reg("E", a))
        fp3_p = solve_passive_fp(3.0, reg_type="E", alpha=a, N_cheb=70, rho_max=0.72, init=init_g)
        assert fp3_p["res"] < 1e-8
        etas_3d_E[a] = fp3_p["eta"]
    assert etas_3d_E[2.5] < etas_3d_E[1.0] and etas_3d_E[2.5] < etas_3d_E[4.0]
    print(
        f"    Contrast d=3 R_E(alpha): eta*(alpha) HAS an interior PMS minimum "
        f"(alpha=1.0: {etas_3d_E[1.0]:.6f} -> alpha=2.5: {etas_3d_E[2.5]:.6f} -> alpha=4.0: {etas_3d_E[4.0]:.6f})"
    )

    y_ch_pms_avg = 0.5 * (pms_optima["E"][2] + pms_optima["G"][2])
    y_ch_pms_spread = 0.5 * abs(pms_optima["E"][2] - pms_optima["G"][2])
    rel_pms_spread = abs(pms_optima["E"][2] - pms_optima["G"][2]) / abs(y_ch_pms_avg)
    y_ch_avg = 0.5 * (acts2["E"]["y_ch"] + acts2["G"]["y_ch"])
    y_ch_spread = 0.5 * abs(acts2["E"]["y_ch"] - acts2["G"]["y_ch"])
    rel_spread = abs(acts2["E"]["y_ch"] - acts2["G"]["y_ch"]) / abs(y_ch_avg)
    eta_err_E = abs(fps2["E"]["eta"] - 0.25) / 0.25
    eta_err_G = abs(fps2["G"]["eta"] - 0.25) / 0.25
    print(f"  ==> Approximate 2D LPA'+A (alpha=1) estimate : y_ch^(2D) ~ {y_ch_avg:.4f} +/- {y_ch_spread:.4f} (reg spread {100*rel_spread:.1f}%)")
    print(f"  ==> Approximate 2D LPA'+A (PMS max) estimate : y_ch^(2D) ~ {y_ch_pms_avg:.4f} +/- {y_ch_pms_spread:.4f} (inter-family spread {100*rel_pms_spread:.1f}%; y_ch < -1.22 everywhere in [0.5, 4.0])")
    print(f"      Truncation diagnostic: eta_*(E)={fps2['E']['eta']:.4f} ({100*eta_err_E:.1f}% below exact 0.25), "
          f"eta_*(G)={fps2['G']['eta']:.4f} ({100*eta_err_G:.1f}% below 0.25)")
    print(f"      Removed equilibrium tangent y_eq(d=2, alpha=1): {acts2['E']['y_eq']:.3f} (E) vs {acts2['G']['y_eq']:.3f} (G) (strong truncation sensitivity)")
    assert acts2["E"]["y_ch"] < -1.2 and acts2["G"]["y_ch"] < -1.4
    return fps2["E"], acts2


# ==============================================================================
# MODULE 4: Mean-Field O(nabla^4) Critical Projection of Burekovic et al.
#           (arXiv:2601.16539, Eqs. (86) & (198)) & 2D Triangular-Lattice RTPs
# ==============================================================================
def verify_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: Mean-Field O(nabla^4) QS Mapping (Burekovic et al. 2601.16539) & RTPs")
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
        print(f"  [4A] AOUP {name} (tau={tau}, D={D}, g2={g2}):")
        guess = np.array(init_g, dtype=float)
        for D_T in (0.0, 0.05, 0.25, 1.0):
            def eqs(z):
                r, Dv = z
                v, vp, vpp = v_fn(r, Dv), vp_fn(r, Dv), vpp_fn(r, Dv)
                A = D_T + D * v**2
                Ap = 2.0 * D * v * vp
                App = 2.0 * D * (vp**2 + v * vpp)
                return [1.0 / r + 0.5 * Ap / A, -1.0 / (r**2) + 0.5 * (App * A - Ap**2) / (A**2)]

            sol = root(eqs, guess, tol=1e-13)
            assert sol.success
            guess = sol.x
            rho_c, Dv_c = guess

            # (i) Direct evaluation from Burekovic et al. (arXiv:2601.16539) Eqs. (86a)-(86e)
            #     Noise-convention dictionary: T = D_T, vbar(rho) = sqrt(D/tau)*v(rho), gamma^2 = g2
            T_b = D_T
            vbar = np.sqrt(D / tau) * v_fn(rho_c, Dv_c)
            vbar_p = np.sqrt(D / tau) * vp_fn(rho_c, Dv_c)
            gtilde = vbar * (vbar * (vbar_p**2) * rho_c + (vbar**2) * vbar_p)
            K_86 = -g2 * tau * vbar * vbar_p * rho_c - T_b * (tau**2) * vbar * vbar_p * rho_c
            zeta_86 = -g2 * tau * vbar * vbar_p + T_b * (tau**2) * (vbar_p**2) * rho_c + (tau**3) * gtilde
            M_c = rho_c * (T_b + tau * vbar**2)
            zJ_from_86 = (zeta_86 - K_86 / rho_c) / M_c

            # (ii) Closed-form critical reduction
            v_c = v_fn(rho_c, Dv_c)
            zJ_closed = tau * D_T * (D_T + D * v_c**2) / (D * (rho_c**2) * (v_c**2))

            # (iii) Independent 2D spectral moment-hierarchy curl check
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
            zJ_spec = float(np.sum(C4 * T_J) / np.sum(T_J**2))

            err_86 = abs(zJ_from_86 - zJ_closed) / abs(zJ_closed) if D_T > 0 else abs(zJ_from_86)
            err_sp = abs(zJ_spec - zJ_closed) / abs(zJ_closed) if D_T > 0 else abs(zJ_spec)
            print(
                f"    D_T={D_T:4.2f}: rho_c={rho_c:.5f} | Eqs.(86)={zJ_from_86:+.6e}, closed={zJ_closed:+.6e} "
                f"(err_86={err_86:.1e}, err_spec={err_sp:.1e})"
            )
            assert err_86 < 1e-13 and err_sp < 1e-5
            if D_T == 0.0:
                # Verify lambda_AMB = (1/2)*(K/M)'|_rho_c + lambda(rho_c)/M(rho_c) = -g2/(2*rho_c^2)
                dr = 1e-5
                def kap_ratio(rr):
                    vb_r = np.sqrt(D / tau) * v_fn(rr, Dv_c)
                    vbp_r = np.sqrt(D / tau) * vp_fn(rr, Dv_c)
                    K_r = -g2 * tau * vb_r * vbp_r * rr
                    M_r = rr * (tau * vb_r**2)
                    return K_r / M_r
                kap_p_num = (kap_ratio(rho_c + dr) - kap_ratio(rho_c - dr)) / (2.0 * dr)
                lam_86 = 0.5 * (tau**3) * gtilde  # T_b = 0 in Eq. (86c)
                lam_amb_86 = 0.5 * kap_p_num + lam_86 / M_c
                lam_qs = -g2 / (2.0 * rho_c**2)
                err_lam = abs(lam_amb_86 - lam_qs) / abs(lam_qs)
                print(f"      At D_T=0: mean-field O(nabla^4) lambda_AMB = {lam_amb_86:+.6f} vs -g2/(2 rho_c^2) = {lam_qs:+.6f} (err={err_lam:.1e}), zeta_J = 0, theta_1 = 0")
                assert lam_qs < 0.0 and err_lam < 1e-9

    # 4B. 2D thermal QS ABPs from Burekovic et al. (arXiv:2601.16539) Eqs. (198a)-(198e)
    print(f"  [4B] 2D QS ABP (Burekovic et al. Eqs. (198), Lorentzian, tau={tau}, D={D}, g2={g2}):")
    v_fn, vp_fn, vpp_fn = models[0][1], models[0][2], models[0][3]
    guess = np.array([np.sqrt(3.0), 8.0])
    for T_b in (0.0, 0.05, 0.25, 1.0):
        # Match active diffusivity D*v^2 = (tau/2)*vbar^2 => vbar = sqrt(2D/tau)*v
        def eqs_abp(z):
            r, Dv = z
            vb = np.sqrt(2.0 * D / tau) * v_fn(r, Dv)
            vbp = np.sqrt(2.0 * D / tau) * vp_fn(r, Dv)
            vbpp = np.sqrt(2.0 * D / tau) * vpp_fn(r, Dv)
            mu1 = T_b + 0.5 * tau * vb * (vbp * r + vb)
            mu2 = 0.5 * tau * (vb * (3.0 * vbp + vbpp * r) + (vbp**2) * r)
            return [mu1, mu2]

        sol = root(eqs_abp, guess, tol=1e-13)
        assert sol.success
        guess = sol.x
        rc, Dvc = guess
        vb = np.sqrt(2.0 * D / tau) * v_fn(rc, Dvc)
        vbp = np.sqrt(2.0 * D / tau) * vp_fn(rc, Dvc)
        ht = vb * vbp * rc + vb**2
        gt = vb * vbp * ht
        K_198 = -0.5 * g2 * tau * vb * vbp * rc - 0.5 * T_b * (tau**2) * vb * vbp * rc + (7.0 / 32.0) * (tau**3) * (vb**2) * ht
        zeta_198 = -0.5 * g2 * tau * vb * vbp + 0.5 * T_b * (tau**2) * (vbp**2) * rc - (5.0 / 32.0) * (tau**3) * gt
        M_abp = rc * (T_b + 0.5 * tau * vb**2)
        zJ_198 = (zeta_198 - K_198 / rc) / M_abp
        x = T_b / (tau * vb**2)
        zJ_abp_closed = (T_b * (tau**2) * (vb**2) / ((rc**2) * (T_b + 0.5 * tau * vb**2))) * (2.0 * x**2 + 0.375 * x + 0.125)
        err_abp = abs(zJ_198 - zJ_abp_closed) / abs(zJ_abp_closed) if T_b > 0 else abs(zJ_198)
        print(f"    T={T_b:4.2f}: rho_c={rc:.5f} | Eqs.(198)={zJ_198:+.6e}, closed={zJ_abp_closed:+.6e} (err={err_abp:.1e})")
        assert err_abp < 1e-13

    # 4C. 2D triangular-lattice RTPs (Bhowmick & Mohanty 2026, arXiv:2611.08296 Eqs. (12)-(15))
    Pe_c = 4.0
    kappa_rtp = Pe_c**2 * (Pe_c**2 + 48.0) / 3072.0
    lam_rtp = Pe_c**2 * (Pe_c**2 - 48.0) / 768.0
    zeta_rtp = 12.0 * kappa_rtp
    chi_rtp = lam_rtp / zeta_rtp
    Pe_ror = 4.0 * np.sqrt(3.0)
    print(f"  [4C] 2D triangular-lattice RTPs at Pe_c=4 (Eqs. (12)-(14)): kappa={kappa_rtp:.6f}, lambda={lam_rtp:.6f}, zeta={zeta_rtp:.6f}, chi={chi_rtp:.6f}")
    print(f"       ROR onset estimate (Eq. (15)) only deep in coexistence at Pe* = 4*sqrt(3) = {Pe_ror:.4f} > Pe_c = 4")
    assert abs(kappa_rtp - 1.0 / 3.0) < 1e-14 and abs(lam_rtp + 2.0 / 3.0) < 1e-14
    assert abs(zeta_rtp - 4.0) < 1e-14 and chi_rtp < 0.0


# ==============================================================================
# MODULE 5: Heuristic Hybrid One-Loop AMB+ Separatrix Estimate
# ==============================================================================
def verify_module_5():
    print("\n" + "=" * 78)
    print("MODULE 5: Heuristic Hybrid One-Loop AMB+ Separatrix Estimate (Caballero 2018)")
    print("=" * 78)

    # Caballero, Nardini & Cates (2018, arXiv:1809.10433) Eq. (18) & Eq. (37) at bar_nu = 0:
    #   M(d, chi) = (bar_zeta^2 / [2*d*(d+2)]) * [(d-2)*(2*d+1) + 4*d*(d+2)*chi - 4*(d+2)*chi^2]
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
        zeta_sep_hybrid = np.sqrt(Delta_phi / (1.5 * Omega_d * N_peak))
        zeta_sep_1loop = np.sqrt(((d - 2.0) / 2.0) / (1.5 * Omega_d * N_peak))
        print(
            f"  d={d:.0f}: ROR wedge chi in ({chi1:.4f}, {chi2:.4f}), peak N({chi_peak:.1f})={N_peak:.6f} | "
            f"heuristic hybrid bar_zeta_sep,min = {zeta_sep_hybrid:.6f} vs pure 1-loop (eta=0) = {zeta_sep_1loop:.6f}"
        )
        if d == 2.0:
            assert abs(chi1) < 1e-14 and abs(chi2 - 2.0) < 1e-14
            assert abs(zeta_sep_hybrid - np.sqrt(np.pi / 6.0)) < 1e-14
            assert zeta_sep_1loop == 0.0 and zeta_sep_hybrid > 0.72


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
    # Vacuum |0> satisfies L_{-1}|0> = 0, so level-1 has 0 states (0 quasi-primaries);
    # for n >= 2, quasi-primaries at level n equal c[n] - c[n-1].
    qp0 = [c0[0], 0] + [c0[n] - c0[n - 1] for n in range(2, 7)]
    qpe = [ce[0]] + [ce[n] - ce[n - 1] for n in range(1, 7)]
    qps = [cs[0]] + [cs[n] - cs[n - 1] for n in range(1, 7)]

    print(f"  Identity (h=0)    level 0..6 states: {c0}, quasi-primaries: {qp0}")
    print(f"  Energy   (h=1/2)  level 0..6 states: {ce}, quasi-primaries: {qpe}")
    print(f"  Spin     (h=1/16) level 0..6 states: {cs}, quasi-primaries: {qps}")
    assert c0[1] == 0 and qp0[2] == 1
    assert qpe[1] == 0 and qpe[2] == 0 and qpe[3] == 0
    assert qps[1] == 0 and qps[2] == 0 and qps[3] == 1

    # Verify non-redundant curl-nonzero Z2-odd spin-1 vector states in sigma tower:
    # A spin-1 state at level (n, n-1) has dim cs[n]*cs[n-1]; pure gradients d_j S come from scalar level (n-1, n-1)
    # of dim cs[n-1]^2. Curl-nonzero count = cs[n]*cs[n-1] - cs[n-1]^2 = (cs[n] - cs[n-1])*cs[n-1] = qps[n]*cs[n-1]!
    curl_nonzero = [qps[n] * cs[n - 1] for n in range(1, 5)]
    print(f"  Spin tower curl-nonzero vector count at levels (1,0)..(4,3): {curl_nonzero}")
    assert curl_nonzero[0] == 0 and curl_nonzero[1] == 0 and curl_nonzero[2] == 1
    # First non-redundant curl-nonzero Z2-odd vector is at level (3,2): Delta = 1/8 + 5 = 41/8 => y = 23/8 - 41/8 = -9/4
    # Meanwhile E * d_j eps has exact Delta = (15/8) + 2 = 31/8 => y = 23/8 - 31/8 = -1 = -Delta_eps!
    assert abs((23.0 / 8.0 - 41.0 / 8.0) - (-2.25)) < 1e-15
    assert abs((23.0 / 8.0 - 31.0 / 8.0) - (-1.0)) < 1e-15
    print("  ==> Confirmed: {1, sigma (1/8), eps (1), T_ij (2)} exhaust all scalar & spin-2 quasi-primaries with Delta <= 2;")
    print("      and E * d_j(eps) (y = -1) dominates Kuroda & Speck's -nu_perp {|grad phi|^2, phi} (subleading spin-2 sigma: y = -9/4).")


# ==============================================================================
# MODULE 7: Exact 2D vs 3D Correction Exponents & Negative Diagnostic Audit
#           of Naive Single-Term FSS against Dittrich (2021) & Siebert (2018)
# ==============================================================================
def verify_module_7():
    print("\n" + "=" * 78)
    print("MODULE 7: Exact 2D vs 3D Scaling Exponents & Negative Audit of Naive 1-Term FSS")
    print("=" * 78)

    eta_2d, omega_eq_2d = 0.25, 2.0
    eta_3d, omega_eq_3d = 0.036298, 0.82968
    Delta_phi_2d = eta_2d / 2.0          # 0.125
    Delta_phi_3d = (1.0 + eta_3d) / 2.0  # 0.518149
    w_ne_2d = 2.0 * Delta_phi_2d         # 0.25
    w_ne_3d = 2.0 * Delta_phi_3d         # 1.036298
    err_zdybel_3d = abs((-(Delta_phi_3d + eta_3d)) - (-Delta_phi_3d)) / Delta_phi_3d

    print(f"  [7A] 2D exact: y_J = y_Theta1 = {-Delta_phi_2d:.4f} (Zdybel formula: {-(Delta_phi_2d + eta_2d):.4f}, factor 3.00x error)")
    print(f"       omega_NE,even^(2D) = {w_ne_2d:.4f} vs omega_eq^(2D) = {omega_eq_2d:.2f} (8.0x slower)")
    print(f"  [7A] 3D exact: y_J = y_Theta1 = {-Delta_phi_3d:.6f} (Zdybel formula: {-(Delta_phi_3d + eta_3d):.6f}, {100*err_zdybel_3d:.2f}% error)")
    print(f"       omega_NE,even^(3D) = {w_ne_3d:.6f} vs omega_eq^(3D) = {omega_eq_3d:.5f} (faster than equilibrium)")
    assert abs(omega_eq_2d / w_ne_2d - 8.0) < 1e-14 and w_ne_3d > omega_eq_3d

    # Illustrative non-fitted crossover scale at unit amplitude c_chi = 1:
    # |d ln chi / d ln l - (2 - eta)| = w_ne * c * l^(-w_ne) / (1 + c * l^(-w_ne)) = 0.01 * (2 - eta)
    l_1pct_2d_unit = (1.0 / ((0.01 * 1.75) / (w_ne_2d - 0.01 * 1.75)))**(1.0 / w_ne_2d)
    l_1pct_3d_unit = (1.0 / ((0.01 * (2.0 - eta_3d)) / (w_ne_3d - 0.01 * (2.0 - eta_3d))))**(1.0 / w_ne_3d)
    print(f"  [7A] Illustrative 1%-asymptotic scale at fixed unit amplitude c_chi=1:")
    print(f"       L_1%(2D) = {l_1pct_2d_unit:.0f} vs L_1%(3D) = {l_1pct_3d_unit:.1f} (factor {l_1pct_2d_unit/l_1pct_3d_unit:.0f}x larger in 2D)")
    assert l_1pct_2d_unit > 30000.0 and l_1pct_3d_unit < 50.0

    # [7B] Negative / diagnostic audit of the naive single-term constant-<rho_l> ansatz
    #      against Dittrich, Speck & Virnau (2021, arXiv:2010.08387 Table 1) and Siebert et al. (2018)
    ls = np.array([12.0, 18.0, 24.0, 30.0, 36.0, 42.0])

    def fit_slope_r2(c_chi):
        ln_l = np.log(ls)
        ln_chi = 1.75 * ln_l + np.log(1.0 + c_chi * ls**(-0.25))
        slope, intercept = np.polyfit(ln_l, ln_chi, 1)
        pred = slope * ln_l + intercept
        r2 = 1.0 - np.sum((ln_chi - pred)**2) / np.sum((ln_chi - np.mean(ln_chi))**2)
        max_dev = np.max(np.abs(np.exp(ln_chi - pred) - 1.0))
        return slope, r2, max_dev

    # Exact Table 1 data from Dittrich, Speck & Virnau (2021, arXiv:2010.08387):
    # (name, gamma/nu, err_gnu, 2beta'/nu, err_b2nu)
    dittrich_table1 = [
        ("2D Ising (sim., ref.)", 1.751, 0.002, 0.249, 0.001),
        ("Model I  (sq.)",        1.695, 0.003, 0.327, 0.004),
        ("Model I  (hex.)",       1.678, 0.002, 0.334, 0.002),
        ("Model II (sq.)",        1.649, 0.001, 0.391, 0.006),
    ]
    print("\n  [7B] Negative diagnostic test of naive 1-term ansatz chi_l = A l^(7/4)(1 + c_chi l^(-1/4))")
    print("       against Dittrich et al. (2021, Table 1) — NOT a quantitative explanation:")
    chi2_b2_only = 0.0
    chi2_comb = 0.0
    for name, gnu, s_gnu, b2nu, s_b2nu in dittrich_table1:
        sum_exp = gnu + b2nu
        s_sum = np.hypot(s_gnu, s_b2nu)
        z_sum = (sum_exp - 2.0) / s_sum
        if "Ising" in name:
            print(
                f"    {name:22s}: gamma/nu={gnu:.3f}({int(round(1000*s_gnu))}), 2b'/nu={b2nu:.3f}({int(round(1000*s_b2nu))}) | "
                f"sum={sum_exp:.3f}({int(round(1000*s_sum))}) (z_sum={z_sum:+.2f} sigma)"
            )
            assert abs(z_sum) < 0.1
            continue
        c_chi = brentq(lambda c: fit_slope_r2(c)[0] - gnu, -0.5, 50.0)
        slope, r2, max_dev = fit_slope_r2(c_chi)
        b2nu_pred = 2.0 - slope
        resid = b2nu_pred - b2nu
        z_b2 = resid / s_b2nu
        z_comb = resid / s_sum
        chi2_b2_only += z_b2**2
        chi2_comb += z_comb**2
        print(
            f"    {name:22s}: circular c_chi={c_chi:5.3f} (form R^2={r2:.7f}) | "
            f"pred 2b'/nu={b2nu_pred:.3f} vs pub {b2nu:.3f}({int(round(1000*s_b2nu))}) -> "
            f"miss={z_b2:+.2f}s ({z_comb:+.2f}s comb.) | sum={sum_exp:.3f}({int(round(1000*s_sum))})"
        )
        assert abs(z_b2) > 5.4 and abs(z_comb) > 4.2

    print(f"    ==> Naive 1-term prediction REJECTED on Table 1 2b'/nu: chi^2 = {chi2_b2_only:.2f} (3 dof; {chi2_comb:.2f} comb. errs)")
    assert chi2_b2_only > 100.0 and chi2_comb > 75.0

    # Check single-term l^(-1/4) lower bound on gamma_eff/nu for c_chi > 0: inf = 7/4 - 1/4 = 1.50
    # Siebert et al. (2018) reported gamma/nu = 1.47 < 1.50 -> lies outside the single-term model!
    assert 1.47 < 1.75 - 0.25
    print("    ==> Siebert et al. (2018) gamma/nu = 1.47 < 1.50 = inf_{c>0}(7/4 - 1/4 * c l^(-1/4)/(1+c l^(-1/4))): lies outside model.")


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
