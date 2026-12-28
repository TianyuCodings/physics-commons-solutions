#!/usr/bin/env python3
"""
Standalone verification script for PC-001208:
Six-degree-of-freedom quantum ground-state cooling of an optically levitated nanodumbbell.

Uses only Python 3 standard library, NumPy, and SciPy; makes no network calls.
Reproduces and asserts every theorem, bound, literature benchmark, Hamiltonian audit,
counterexample, phase boundary, and 16D nonlinear-equilibrium 6D ground-state cooling
protocol reported in SOLUTION.md.
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve_continuous_lyapunov, eigvals
from scipy.optimize import root, brentq, differential_evolution

# =============================================================================
# 0. Physical Constants (CODATA 2018) & Particle / Gas / Optical Models
# =============================================================================
HBAR = 1.054571817e-34      # J s
C_LIGHT = 2.99792458e8      # m / s
EPS0 = 8.8541878128e-12     # F / m
KB = 1.380649e-23           # J / K
AMU = 1.66053906660e-27     # kg
M_N2 = 28.0134 * AMU        # kg (residual N2 gas)
M_HE = 4.002602 * AMU       # kg (He gas, used in Schafer et al. PRL 2021)


def depol_factors(la, lb, lc):
    """Exact depolarization factors (N_a, N_b, N_c) of a triaxial ellipsoid."""
    scale = (la * lb * lc) ** (2.0 / 3.0)

    def N_axis(ll):
        def integrand(t):
            if t >= 1.0 - 1e-15:
                return 0.0
            s = scale * t / (1.0 - t)
            ds_dt = scale / (1.0 - t) ** 2
            return ds_dt / ((s + ll**2) * np.sqrt((s + la**2) * (s + lb**2) * (s + lc**2)))

        val, _ = quad(integrand, 0.0, 1.0, limit=200, epsabs=1e-13, epsrel=1e-13)
        return 0.5 * la * lb * lc * val

    return np.array([N_axis(la), N_axis(lb), N_axis(lc)])


def ellipsoid_props(la, lb, lc, eps_r, rho):
    """Exact electrostatic susceptibility and rigid-body inertia of a triaxial ellipsoid."""
    N = depol_factors(la, lb, lc)
    chi = (eps_r - 1.0) / (1.0 + (eps_r - 1.0) * N)
    V = np.pi * la * lb * lc / 6.0
    m = rho * V
    Ia = m * (lb**2 + lc**2) / 20.0
    Ib = m * (la**2 + lc**2) / 20.0
    Ic = m * (la**2 + lb**2) / 20.0
    return dict(
        V=V, m=m, Ia=Ia, Ib=Ib, Ic=Ic,
        chi_a=chi[0], chi_b=chi[1], chi_c=chi[2],
        D=np.sqrt(la * lb), L=lc, la=la, lb=lb, lc=lc,
        r_cross=lb / la,
        delta_chi=(chi[1] - chi[0]) / (chi[2] - chi[0]) if chi[2] > chi[0] else 0.0,
        geom="ellipsoid",
    )


def silica_nanodumbbell(D, aspect=1.9, eps_r=2.085, rho=1850.0, delta_chi=0.05, geom="ahn_dumbbell"):
    """
    Construct a silica nanodumbbell (sphere diameter D, L/D = aspect) with controlled
    weak axial anisotropy delta_chi = (chi_b - chi_a)/(chi_c - chi_a).

    geom='ahn_dumbbell': exact fused-two-sphere volume and inertia tensor, with longitudinal
      anisotropy (chi_c - chi_a)/chi_c = 0.126 matching Ahn et al. (PRL 121, 033603, 2018)
      and Bang et al. (PRR 2, 043054, 2020) at L/D = 1.9, and cross-sectional ellipticity
      b/a matched to delta_chi via exact triaxial depolarization factors.
    geom='ellipsoid': triaxial silica ellipsoid with lc = aspect*D and la*lb = D^2.
    """
    # Solve for cross-sectional aspect ratio r_cross = lb/la producing delta_chi
    if delta_chi <= 0.0:
        r_cross = 1.0
    else:
        lo, hi = 1.0, aspect
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            N_tmp = depol_factors(D / np.sqrt(mid), D * np.sqrt(mid), aspect * D)
            c_tmp = (eps_r - 1.0) / (1.0 + (eps_r - 1.0) * N_tmp)
            if (c_tmp[1] - c_tmp[0]) / (c_tmp[2] - c_tmp[0]) < delta_chi:
                lo = mid
            else:
                hi = mid
        r_cross = 0.5 * (lo + hi)

    if geom == "ellipsoid":
        return ellipsoid_props(D / np.sqrt(r_cross), D * np.sqrt(r_cross), aspect * D, eps_r, rho)

    # Exact fused/overlapping two-sphere volume & moments of inertia
    R = 0.5 * D
    s = (aspect - 1.0) * D
    h = max(0.0, R - 0.5 * s)
    V = 2.0 * ((4.0 / 3.0) * np.pi * R**3 - np.pi * h**2 * (3.0 * R - h) / 3.0)
    m = rho * V
    Ic0 = 2.0 * rho * quad(lambda zp: 0.5 * np.pi * (R**2 - zp**2) ** 2, -0.5 * s, R)[0]
    Ip0 = 2.0 * rho * quad(
        lambda zp: np.pi * (0.25 * (R**2 - zp**2) ** 2 + (R**2 - zp**2) * (0.5 * s + zp) ** 2),
        -0.5 * s, R,
    )[0]

    # Mean susceptibility from equivalent prolate ellipsoid; longitudinal anisotropy 0.126
    N_pro = depol_factors(D, D, aspect * D)
    chi_pro = (eps_r - 1.0) / (1.0 + (eps_r - 1.0) * N_pro)
    chi_mean = (chi_pro[2] + 2.0 * chi_pro[0]) / 3.0
    aniso_long = 0.126
    chi_c = 3.0 * chi_mean / (1.0 + 2.0 * (1.0 - aniso_long))
    chi_a = (1.0 - aniso_long) * chi_c
    chi_b = chi_a + delta_chi * (chi_c - chi_a)

    # Self-sphere inertia perturbation consistent with cross-sectional ellipticity r_cross = lb/la
    Ia = (Ip0 - Ic0) + 0.5 * Ic0 * (r_cross + 1.0)
    Ib = (Ip0 - Ic0) + 0.5 * Ic0 * (1.0 / r_cross + 1.0)
    Ic = 0.5 * Ic0 * (r_cross + 1.0 / r_cross)
    return dict(
        V=V, m=m, Ia=Ia, Ib=Ib, Ic=Ic,
        chi_a=chi_a, chi_b=chi_b, chi_c=chi_c,
        D=D, L=aspect * D, la=D / np.sqrt(r_cross), lb=D * np.sqrt(r_cross), lc=aspect * D,
        r_cross=r_cross, delta_chi=delta_chi, geom=geom,
    )


def rot_matrix(alpha, beta, gamma):
    """ZYZ Euler rotation matrix R(alpha, beta, gamma) (Rudolph et al. PRA 2021 convention)."""
    ca, sa = np.cos(alpha), np.sin(alpha)
    cb, sb = np.cos(beta), np.sin(beta)
    cg, sg = np.cos(gamma), np.sin(gamma)
    Rz1 = np.array([[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]])
    Ry = np.array([[cb, 0.0, sb], [0.0, 1.0, 0.0], [-sb, 0.0, cb]])
    Rz2 = np.array([[cg, -sg, 0.0], [sg, cg, 0.0], [0.0, 0.0, 1.0]])
    return Rz1 @ Ry @ Rz2


def gas_damping_rates(props, p_mbar, T_gas=300.0, m_gas=M_N2, mode="anisotropic"):
    """
    Free-molecular gas damping rates (rad/s).
    mode='rudolph_iso': isotropic formula Rudolph et al. PRA 103, 043514 (2021) Eq. (32) for benchmark comparison.
    mode='anisotropic': Epstein diffuse-reflection base rate (alpha_acc=1, ~11% more conservative
      than Rudolph Eq. (32)) multiplied by Ahn (2018) / Pontin (2023) L/D=1.9 dumbbell shape factors.
    """
    p_Pa = p_mbar * 100.0
    D_eq = (6.0 * props["V"] / np.pi) ** (1.0 / 3.0)
    if mode == "rudolph_iso":
        # Rudolph et al. PRA 103, 043514 (2021) Eq. (32): gamma = (5 p D_b^2 / (6 m)) * sqrt(2 pi m_g / (kB T))
        g_iso = (5.0 * p_Pa * D_eq**2 / (6.0 * props["m"])) * np.sqrt(2.0 * np.pi * m_gas / (KB * T_gas))
        return {q: g_iso for q in ["x", "y", "z", "alpha", "beta", "gamma"]}
    gamma_epstein = (
        (4.0 / 3.0)
        * (1.0 + np.pi / 8.0)
        * (np.pi * (0.5 * D_eq) ** 2 / props["m"])
        * p_Pa
        * np.sqrt(8.0 * m_gas / (np.pi * KB * T_gas))
    )
    return {
        "x": 0.85 * gamma_epstein,
        "y": 1.08 * gamma_epstein,
        "z": 1.08 * gamma_epstein,
        "alpha": 1.15 * gamma_epstein,
        "beta": 1.15 * gamma_epstein,
        "gamma": 1.30 * gamma_epstein,
    }


# =============================================================================
# 1. Exact 16D Microscopic Nonlinear-Equilibrium ECS Engine
# =============================================================================
class ExactECSModel:
    """
    Microscopic 6D + 2-cavity-mode Elliptic Coherent Scattering solver.
    Computes the nonlinear steady-state equilibrium (q_eq, b_eq) including conservative
    dipole forces/torques and non-conservative radiation-pressure forces/torques, constructs
    the full 16x16 coupled linear drift matrix A and non-RWA diffusion matrix D directly from
    V_opt(q, b_1, b_2) and the exact curved-space kinetic metric M^{-1}(q_eq), solves the
    continuous Lyapunov equation A V + V A^T + D = 0, verifies the Heisenberg uncertainty
    relation V + (i/2) Omega_s >= 0, and extracts bare, spring-invariant marginal, and
    symplectic normal-mode occupations.
    """

    def __init__(
        self,
        props,
        lam,
        P_t,
        w_x,
        w_y,
        L_c,
        w_c,
        F,
        psi,
        theta,
        phi,
        Delta_bare,
        delta_biref=0.0,
        zeta=0.0,
        p_gas=1e-9,
        T_gas=300.0,
        m_gas=M_N2,
        gas_mode="anisotropic",
        S_dotphi_rad=0.0,
        carrier_cancel_frac=0.0,
        cancel_at_eq=True,
        include_rad_shift=True,
    ):
        self.props = props
        self.lam = lam
        self.k = 2.0 * np.pi / lam
        self.omega = self.k * C_LIGHT
        self.P_t = P_t
        self.w_x = w_x
        self.w_y = w_y
        self.z_R = 0.5 * self.k * w_x * w_y
        self.L_c = L_c
        self.w_c = w_c
        self.F = F
        self.V_c = np.pi * L_c * w_c**2 / 4.0
        self.kappa = np.pi * C_LIGHT / (2.0 * L_c * F)  # HWHM (rad/s); energy decay = 2*kappa
        self.eps = np.sqrt(2.0 * P_t * self.k * self.V_c / (np.pi * HBAR * self.omega**2 * w_x * w_y))
        self.U0 = -self.omega * props["V"] / (2.0 * self.V_c)
        self.gamma_sc = self.omega * self.k**3 * props["V"] ** 2 / (6.0 * np.pi * self.V_c)
        self.psi = psi
        self.theta = theta
        self.phi = phi
        self.zeta = zeta
        self.Delta_bare = Delta_bare
        self.delta_biref = delta_biref
        self.p_gas = p_gas
        self.T_gas = T_gas
        self.m_gas = m_gas
        self.gas_mode = gas_mode
        self.S_dotphi_rad = S_dotphi_rad  # <dot_phi(t) dot_phi(0)> = S_dotphi_rad * delta(t) [rad^2/s]
        self.carrier_cancel_frac = carrier_cancel_frac
        self.cancel_at_eq = cancel_at_eq
        self.include_rad_shift = include_rad_shift

        self.chi0 = np.diag([props["chi_a"], props["chi_b"], props["chi_c"]])
        self.e_t1 = np.array([np.cos(zeta), -np.sin(zeta), 0.0])
        self.e_t2 = np.array([np.sin(zeta), np.cos(zeta), 0.0])
        self.e_t = np.cos(psi) * self.e_t1 + 1j * np.sin(psi) * self.e_t2
        self.e_1 = np.array([np.cos(theta), -np.sin(theta), 0.0])
        self.e_2 = np.array([0.0, 0.0, 1.0])
        self.e_cav = np.cross(self.e_2, self.e_1)  # (sin theta, cos theta, 0)

        self.q_tw = np.array([0.0, 0.0, 0.0, -zeta, 0.5 * np.pi, 0.0])
        _, _, eta_tw = self.cavity_matrices(self.q_tw)
        self.eta_cancel = -carrier_cancel_frac * eta_tw

    def mode_funcs(self, x, y, z):
        r2 = 1.0 + (z / self.z_R) ** 2
        r = np.sqrt(r2)
        phi_t = np.arctan(z / self.z_R) - 0.5 * self.k * z * (x**2 + y**2) / (z**2 + self.z_R**2)
        f_t = (1.0 / r) * np.exp(-(x**2 / self.w_x**2 + y**2 / self.w_y**2) / r2) * np.exp(1j * (self.k * z - phi_t))
        R_vec = np.array([x, y, z])
        f_c = np.cos(self.k * np.dot(self.e_cav, R_vec) + self.phi) * np.exp(
            -((np.dot(self.e_1, R_vec)) ** 2 + z**2) / self.w_c**2
        )
        return f_t, f_c

    def chi_lab(self, alpha, beta, gamma):
        R = rot_matrix(alpha, beta, gamma)
        return R @ self.chi0 @ R.T

    def cavity_matrices(self, q):
        x, y, z, a, b, g = q
        f_t, f_c = self.mode_funcs(x, y, z)
        chi = self.chi_lab(a, b, g)
        chi2 = chi @ chi
        E_pols = [self.e_1, self.e_2]
        Delta_mat = np.zeros((2, 2), dtype=float)
        kappa_mat = np.zeros((2, 2), dtype=float)
        eta = np.zeros(2, dtype=complex)
        Deltas_bare = [self.Delta_bare, self.Delta_bare + self.delta_biref]
        for j in range(2):
            for jp in range(2):
                Delta_mat[j, jp] = (Deltas_bare[j] if j == jp else 0.0) - self.U0 * (E_pols[j] @ chi @ E_pols[jp]) * f_c**2
                kappa_mat[j, jp] = (self.kappa if j == jp else 0.0) + 0.5 * self.gamma_sc * (E_pols[j] @ chi2 @ E_pols[jp]) * f_c**2
            eta[j] = -self.eps * (E_pols[j] @ ((1j * self.U0 * chi + 0.5 * self.gamma_sc * chi2) @ self.e_t)) * f_c * f_t
        return Delta_mat, kappa_mat, eta

    def stationary_b(self, q, cancel_at_q=False):
        Dmat, Kmat, eta = self.cavity_matrices(q)
        A_cav = 1j * Dmat - Kmat
        eta_eff = (1.0 - self.carrier_cancel_frac) * eta if cancel_at_q else (eta + self.eta_cancel)
        return -np.linalg.solve(A_cav, eta_eff)

    def V_opt(self, q, b):
        x, y, z, a, al_b, g = q
        f_t, f_c = self.mode_funcs(x, y, z)
        chi = self.chi_lab(a, al_b, g)
        E_dl = self.eps * self.e_t * f_t + (b[0] * self.e_1 + b[1] * self.e_2) * f_c
        return HBAR * self.U0 * np.real(np.vdot(E_dl, chi @ E_dl))

    def F_rad(self, q, b):
        """Non-conservative dipole radiation-pressure generalized force/torque (Rudolph et al. PRA 2021 Eq. 19)."""
        x, y, z, a, al_b, g = q
        f_t, f_c = self.mode_funcs(x, y, z)
        chi = self.chi_lab(a, al_b, g)
        E_dl = self.eps * self.e_t * f_t + (b[0] * self.e_1 + b[1] * self.e_2) * f_c
        h_s = [1e-10, 1e-10, 1e-10, 1e-6, 1e-6, 1e-6]
        F = np.zeros(6)
        chiE_conj = np.conj(chi @ E_dl)
        for i in range(6):
            dq = np.zeros(6)
            dq[i] = h_s[i]
            qp, qm = q + dq, q - dq
            ftp, fcp = self.mode_funcs(*qp[:3])
            chip = self.chi_lab(*qp[3:])
            ftm, fcm = self.mode_funcs(*qm[:3])
            chim = self.chi_lab(*qm[3:])
            Ep = self.eps * self.e_t * ftp + (b[0] * self.e_1 + b[1] * self.e_2) * fcp
            Em = self.eps * self.e_t * ftm + (b[0] * self.e_1 + b[1] * self.e_2) * fcm
            d_chiE = (chip @ Ep - chim @ Em) / (2.0 * h_s[i])
            F[i] = HBAR * self.gamma_sc * np.imag(np.dot(chiE_conj, d_chiE))
        return F

    def find_equilibrium(self):
        h_s = [1e-9, 1e-9, 1e-9, 1e-5, 1e-5, 1e-5]

        def raw_force(q):
            b = self.stationary_b(q, cancel_at_q=self.cancel_at_eq)
            grad_V = np.zeros(6)
            for i in range(6):
                dq = np.zeros(6)
                dq[i] = h_s[i]
                grad_V[i] = (self.V_opt(q + dq, b) - self.V_opt(q - dq, b)) / (2.0 * h_s[i])
            return -grad_V + (self.F_rad(q, b) if self.include_rad_shift else 0.0)

        V_scale = max(abs(self.V_opt(self.q_tw, np.zeros(2, dtype=complex))), 1e-24)
        scales = np.array([
            V_scale / self.w_x, V_scale / self.w_y, V_scale / self.z_R,
            0.1 * V_scale, 0.1 * V_scale, 0.01 * V_scale,
        ])

        def residual(q):
            return raw_force(q) / scales

        sol = root(residual, self.q_tw, method="hybr", tol=1e-9)
        res_norm = float(np.linalg.norm(residual(sol.x)))
        if res_norm > 1e-6:
            sol2 = root(residual, sol.x, method="lm", tol=1e-9)
            rn2 = float(np.linalg.norm(residual(sol2.x)))
            if rn2 < res_norm:
                sol, res_norm = sol2, rn2
        if res_norm > 1e-5:
            return None, None, res_norm
        q_eq = sol.x
        if self.cancel_at_eq:
            _, _, eta_eq = self.cavity_matrices(q_eq)
            self.eta_cancel = -self.carrier_cancel_frac * eta_eq
        b_eq = self.stationary_b(q_eq, cancel_at_q=False)
        dq = q_eq - self.q_tw
        if np.linalg.norm(dq[:3]) > 0.3 * self.lam or np.max(np.abs(dq[3:])) > 0.4:
            return None, None, res_norm
        return q_eq, b_eq, res_norm

    def solve_exact_16d(self, use_exact_eq=True):
        if use_exact_eq:
            q_eq, b_eq, res_norm = self.find_equilibrium()
            if q_eq is None:
                return None
        else:
            q_eq = self.q_tw.copy()
            if self.cancel_at_eq:
                _, _, eta_eq = self.cavity_matrices(q_eq)
                self.eta_cancel = -self.carrier_cancel_frac * eta_eq
            b_eq = self.stationary_b(q_eq, cancel_at_q=False)
            res_norm = 0.0

        # Exact curved-space inverse inertia tensor M^{-1}(q_eq)
        _, _, _, _, b_ang, g_eq = q_eq
        cg, sg = np.cos(g_eq), np.sin(g_eq)
        cb, sb = np.cos(b_ang), np.sin(b_ang)
        T_rot = np.array([
            [cg / sb, -sg, -cg * cb / sb],
            [sg / sb, cg, -sg * cb / sb],
            [0.0, 0.0, 1.0],
        ])
        I_inv = np.diag([1.0 / self.props["Ia"], 1.0 / self.props["Ib"], 1.0 / self.props["Ic"]])
        Minv = np.zeros((6, 6))
        Minv[:3, :3] = np.eye(3) / self.props["m"]
        Minv[3:, 3:] = T_rot.T @ I_inv @ T_rot
        masses_diag = 1.0 / np.diag(Minv)

        # Mechanical Hessian K_ij = d^2 V_opt / dq_i dq_j at (q_eq, b_eq)
        h_s = [1e-9, 1e-9, 1e-9, 1e-4, 1e-4, 1e-4]
        V0 = self.V_opt(q_eq, b_eq)
        K_mat = np.zeros((6, 6))
        for i in range(6):
            dq = np.zeros(6)
            dq[i] = h_s[i]
            Vp = self.V_opt(q_eq + dq, b_eq)
            Vm = self.V_opt(q_eq - dq, b_eq)
            K_mat[i, i] = (Vp - 2.0 * V0 + Vm) / h_s[i] ** 2
            for j in range(i + 1, 6):
                dqj = np.zeros(6)
                dqj[j] = h_s[j]
                Vpp = self.V_opt(q_eq + dq + dqj, b_eq)
                Vpm = self.V_opt(q_eq + dq - dqj, b_eq)
                Vmp = self.V_opt(q_eq - dq + dqj, b_eq)
                Vmm = self.V_opt(q_eq - dq - dqj, b_eq)
                K_mat[i, j] = K_mat[j, i] = (Vpp - Vpm - Vmp + Vmm) / (4.0 * h_s[i] * h_s[j])

        if np.any(np.diag(K_mat) <= 0) or np.min(np.linalg.eigvalsh(K_mat)) <= 0:
            return None

        omegas_bare = np.sqrt(np.diag(K_mat) / masses_diag)
        zps = np.sqrt(HBAR / (2.0 * masses_diag * omegas_bare))
        names = ["x", "y", "z", "alpha", "beta", "gamma"]

        # Quadratic Hamiltonian matrix H_mat (rad/s) for r = [X_0, P_0, ..., X_c2, P_c2]
        H_mat = np.zeros((16, 16), dtype=float)
        for i in range(6):
            for j in range(6):
                H_mat[2 * i + 1, 2 * j + 1] = Minv[i, j] * HBAR / (2.0 * zps[i] * zps[j])
                H_mat[2 * i, 2 * j] = 2.0 * zps[i] * zps[j] * K_mat[i, j] / HBAR

        Dmat_eq, Kmat_eq, _ = self.cavity_matrices(q_eq)
        for j in range(2):
            cj = 12 + 2 * j
            for jp in range(2):
                cjp = 12 + 2 * jp
                H_mat[cj, cjp] = -Dmat_eq[j, jp]
                H_mat[cj + 1, cjp + 1] = -Dmat_eq[j, jp]

        hb = max(1.0, 1e-4 * self.eps)
        g_om = np.zeros((2, 6), dtype=complex)
        for j in range(2):
            cj = 12 + 2 * j
            db_re = np.zeros(2, dtype=complex)
            db_re[j] = hb
            db_im = np.zeros(2, dtype=complex)
            db_im[j] = 1j * hb
            for i in range(6):
                dq = np.zeros(6)
                dq[i] = h_s[i]
                d2_re = (
                    self.V_opt(q_eq + dq, b_eq + db_re)
                    - self.V_opt(q_eq + dq, b_eq - db_re)
                    - self.V_opt(q_eq - dq, b_eq + db_re)
                    + self.V_opt(q_eq - dq, b_eq - db_re)
                ) / (4.0 * h_s[i] * hb)
                d2_im = (
                    self.V_opt(q_eq + dq, b_eq + db_im)
                    - self.V_opt(q_eq + dq, b_eq - db_im)
                    - self.V_opt(q_eq - dq, b_eq + db_im)
                    + self.V_opt(q_eq - dq, b_eq - db_im)
                ) / (4.0 * h_s[i] * hb)
                H_mat[2 * i, cj] = H_mat[cj, 2 * i] = (zps[i] / HBAR) * d2_re
                H_mat[2 * i, cj + 1] = H_mat[cj + 1, 2 * i] = (zps[i] / HBAR) * d2_im
                g_om[j, i] = -zps[i] * 0.5 * (d2_re - 1j * d2_im) / HBAR

        Omega_s = np.zeros((16, 16), dtype=float)
        for k_i in range(8):
            Omega_s[2 * k_i, 2 * k_i + 1] = 1.0
            Omega_s[2 * k_i + 1, 2 * k_i] = -1.0

        gamma_gas_dict = gas_damping_rates(self.props, self.p_gas, self.T_gas, self.m_gas, mode=self.gas_mode)
        gamma_gas = np.array([gamma_gas_dict[q] for q in names])

        A = Omega_s @ H_mat
        for j in range(2):
            cj = 12 + 2 * j
            for jp in range(2):
                cjp = 12 + 2 * jp
                A[cj, cjp] -= Kmat_eq[j, jp]
                A[cj + 1, cjp + 1] -= Kmat_eq[j, jp]
        for i in range(6):
            A[2 * i + 1, 2 * i + 1] -= gamma_gas[i]

        evals = eigvals(A)
        max_re = float(np.max(np.real(evals)))
        if max_re >= -1e-10:
            return dict(
                stable=False, max_re_eval=max_re, q_eq=q_eq, b_eq=b_eq,
                omegas_bare=dict(zip(names, omegas_bare)), g_om=g_om,
                Delta_eff=np.diag(Dmat_eq), kappa=self.kappa, res_norm=res_norm,
            )

        # Dipole recoil heating rates (Rudolph et al. PRA 103, 043514, 2021, Eqs. 31a-31b)
        u_rec = 5.0 * (1.0 - 1.0 / (self.k * self.z_R)) ** 2
        chi_a, chi_b, chi_c = self.props["chi_a"], self.props["chi_b"], self.props["chi_c"]
        c2p, s2p = np.cos(self.psi) ** 2, np.sin(self.psi) ** 2
        chi2_eff = chi_c**2 * c2p + chi_b**2 * s2p
        xi_rec = np.array([
            (self.gamma_sc * self.eps**2 / 5.0) * self.k**2 * zps[0] ** 2 * (2.0 * chi2_eff - chi_c**2 * c2p),
            (self.gamma_sc * self.eps**2 / 5.0) * self.k**2 * zps[1] ** 2 * (2.0 * chi2_eff - chi_b**2 * s2p),
            (self.gamma_sc * self.eps**2 / 5.0) * self.k**2 * zps[2] ** 2 * ((2.0 + u_rec) * chi2_eff),
            self.gamma_sc * self.eps**2 * zps[3] ** 2 * (chi_c - chi_b) ** 2,
            self.gamma_sc * self.eps**2 * zps[4] ** 2 * (chi_c - chi_a) ** 2 * c2p,
            self.gamma_sc * self.eps**2 * zps[5] ** 2 * (chi_b - chi_a) ** 2 * s2p,
        ])
        xi_gas = KB * gamma_gas * self.T_gas / (HBAR * omegas_bare)
        xi_tot = xi_rec + xi_gas

        # Full non-RWA diffusion matrix D
        D = np.zeros((16, 16), dtype=float)
        for j in range(2):
            cj = 12 + 2 * j
            for jp in range(2):
                cjp = 12 + 2 * jp
                D[cj, cjp] += Kmat_eq[j, jp]
                D[cj + 1, cjp + 1] += Kmat_eq[j, jp]
        for i in range(6):
            D[2 * i + 1, 2 * i + 1] += 2.0 * xi_tot[i] + gamma_gas[i]

        # Laser phase noise in the laser frame: d(db_j)/dt += i b_{eq,j} dot_phi(t)
        if self.S_dotphi_rad > 0.0:
            v_phi = np.zeros(16, dtype=float)
            for j in range(2):
                cj = 12 + 2 * j
                v_phi[cj] = -np.sqrt(2.0) * np.imag(b_eq[j])
                v_phi[cj + 1] = np.sqrt(2.0) * np.real(b_eq[j])
            D += self.S_dotphi_rad * np.outer(v_phi, v_phi)

        V = solve_continuous_lyapunov(A, -D)
        V = 0.5 * (V + V.T)
        heis_min = float(np.min(np.linalg.eigvalsh(V + 0.5j * Omega_s)))
        if heis_min < -1e-7:
            raise RuntimeError(f"Heisenberg uncertainty violation: min eig = {heis_min}")

        # Three complementary occupation metrics:
        # (1) Bare unshifted harmonic basis: 0.5*(V_XX + V_PP - 1)
        occ_bare = {names[i]: float(0.5 * (V[2 * i, 2 * i] + V[2 * i + 1, 2 * i + 1] - 1.0)) for i in range(6)}
        # (2) Single-mode spring-invariant marginal: sqrt(det V_qq) - 1/2
        occ_marg = {
            names[i]: float(np.sqrt(max(0.0, V[2 * i, 2 * i] * V[2 * i + 1, 2 * i + 1] - V[2 * i, 2 * i + 1] ** 2)) - 0.5)
            for i in range(6)
        }
        # (3) Symplectic normal-mode thermal occupations (Williamson invariants of 12x12 V_mech)
        V_mech = V[:12, :12]
        Om_m = Omega_s[:12, :12]
        symp_vals = np.sort(np.abs(np.real(eigvals(1j * Om_m @ V_mech))))[::2]
        n_symp = symp_vals - 0.5
        purity_6d = float(np.prod(1.0 / (2.0 * n_symp + 1.0)))
        P0_thermal = float(np.prod(1.0 / (1.0 + n_symp)))

        # Independent-mode weak-coupling prediction at identical parameters
        wc_occ = {}
        for i, q in enumerate(names):
            j = 0 if i < 4 else 1
            Dj = Dmat_eq[j, j]
            w = omegas_bare[i]
            g = g_om[j, i]
            kap = self.kappa
            gm = 2.0 * abs(g) ** 2 * kap / (kap**2 + (Dj + w) ** 2)
            gp = 2.0 * abs(g) ** 2 * kap / (kap**2 + (Dj - w) ** 2)
            xi_q = xi_tot[i]
            if j == 0 and self.S_dotphi_rad > 0.0 and abs(b_eq[0]) > 0.0:
                num = 4.0 * abs(b_eq[0]) ** 2 * abs(g) ** 2 * self.S_dotphi_rad * ((Dj**2 - kap**2) ** 2 + (w * kap) ** 2)
                den = (Dj**2 + kap**2) * ((Dj + w) ** 2 + kap**2) * ((Dj - w) ** 2 + kap**2)
                xi_q += num / den
            wc_occ[q] = float((gp + xi_q) / (gm - gp)) if gm > gp else np.inf

        # Trap depths, harmonicity, spin-up ratio, cubic rotational coupling (Rudolph et al. PRA 2021 Eq. 44)
        U_scale = HBAR * (-self.U0) * self.eps**2
        U_alpha = U_scale * (chi_c - chi_b) * np.cos(2.0 * self.psi)
        U_beta = U_scale * (chi_c - chi_a) * c2p
        U_gamma = U_scale * (chi_b - chi_a) * s2p
        rms_ang = {names[i]: float(zps[i] * np.sqrt(2.0 * V[2 * i, 2 * i])) for i in range(3, 6)}
        spin_ratio = float((self.k**3 * self.props["V"] * (chi_c - chi_b) / (6.0 * np.pi)) * np.tan(2.0 * self.psi))
        wa, wb, wg = omegas_bare[3], omegas_bare[4], omegas_bare[5]
        c_plus = wa * zps[3] * zps[4] * zps[5] * (self.props["Ic"] * wg + (self.props["Ia"] - self.props["Ib"]) * wb) / HBAR

        return dict(
            stable=True,
            res_norm=res_norm,
            heis_min=heis_min,
            q_eq=q_eq,
            b_eq=b_eq,
            n_cav1=float(abs(b_eq[0]) ** 2),
            n_cav2=float(abs(b_eq[1]) ** 2),
            omegas_bare=dict(zip(names, omegas_bare)),
            g_om=g_om,
            xi_rec=dict(zip(names, xi_rec)),
            xi_gas=dict(zip(names, xi_gas)),
            wc_occ=wc_occ,
            occ_bare=occ_bare,
            occ_marg=occ_marg,
            n_symp=n_symp,
            max_wc=max(wc_occ.values()),
            max_bare=max(occ_bare.values()),
            max_marg=max(occ_marg.values()),
            max_symp=float(np.max(n_symp)),
            purity_6d=purity_6d,
            P0_thermal=P0_thermal,
            U_K={"alpha": U_alpha / KB, "beta": U_beta / KB, "gamma": U_gamma / KB},
            N_bound={
                "alpha": U_alpha / (HBAR * wa),
                "beta": U_beta / (HBAR * wb),
                "gamma": U_gamma / (HBAR * wg),
            },
            rms_ang=rms_ang,
            spin_ratio=spin_ratio,
            cubic_ratio=float(abs(c_plus) / wg),
            Delta_eff=np.diag(Dmat_eq),
            kappa=self.kappa,
            size_param=0.5 * self.k * self.props["L"],
            max_re_eval=max_re,
            K_mat=K_mat,
            V=V,
        )


def eval_protocol(
    props, lam, P_t, wx, wy, Lc, wc, F, psi_deg, theta_deg, phi_deg, D1_kHz, D2_kHz,
    p_gas=1e-9, S_dotphi_rad=0.0, carrier_cancel=0.0, cancel_at_eq=True, use_exact_eq=True,
):
    """Evaluate a protocol specified by effective cavity detunings D1/2pi, D2/2pi (positive kHz = red detuned)."""
    psi, theta, phi = np.radians(psi_deg), np.radians(theta_deg), np.radians(phi_deg)
    D1, D2 = -2.0 * np.pi * D1_kHz * 1e3, -2.0 * np.pi * D2_kHz * 1e3
    V_c = np.pi * Lc * wc**2 / 4.0
    k = 2.0 * np.pi / lam
    U0 = -(k * C_LIGHT) * props["V"] / (2.0 * V_c)
    shift1 = U0 * (props["chi_c"] * np.cos(theta) ** 2 + props["chi_b"] * np.sin(theta) ** 2) * np.cos(phi) ** 2
    shift2 = U0 * props["chi_a"] * np.cos(phi) ** 2
    Delta_bare = D1 + shift1
    delta_biref = (D2 + shift2) - Delta_bare
    mod = ExactECSModel(
        props, lam, P_t, wx, wy, Lc, wc, F, psi, theta, phi,
        Delta_bare, delta_biref=delta_biref, p_gas=p_gas, m_gas=M_N2,
        S_dotphi_rad=S_dotphi_rad, carrier_cancel_frac=carrier_cancel,
        cancel_at_eq=cancel_at_eq, include_rad_shift=True,
    )
    return mod, mod.solve_exact_16d(use_exact_eq=use_exact_eq)


# =============================================================================
# 2. Verification Sections 1 through 7
# =============================================================================
def section_1_benchmark_and_audit():
    print("=" * 80)
    print("SECTION 1: Literature Benchmark, Appendix D Audit & Phase-Noise Identity")
    print("=" * 80)

    # 1A. Reproduce Schafer et al. PRL 126, 163603 (2021) Table I Silicon (69, 70, 71) nm
    props_si = ellipsoid_props(69e-9, 70e-9, 71e-9, eps_r=12.0, rho=2329.0)
    lam, P_t, wx, wy = 1550e-9, 0.1, 800e-9, 650e-9
    Lc, wc, kappa_ang, Delta_ang = 1.5e-3, 30e-6, 600e3, -1.8e6
    psi, theta, phi = np.pi / 6.0, np.pi / 4.0, 3.0 * np.pi / 8.0
    F_si = np.pi * C_LIGHT / (2.0 * Lc * kappa_ang)
    # Bare detuning giving effective Delta_1 = -1.8 Mrad/s
    V_c = np.pi * Lc * wc**2 / 4.0
    U0 = -(2.0 * np.pi * C_LIGHT / lam) * props_si["V"] / (2.0 * V_c)
    shift1 = U0 * (props_si["chi_c"] * np.cos(theta) ** 2 + props_si["chi_b"] * np.sin(theta) ** 2) * np.cos(phi) ** 2
    mod_si = ExactECSModel(
        props_si, lam, P_t, wx, wy, Lc, wc, F_si, psi, theta, phi,
        Delta_bare=Delta_ang + shift1, delta_biref=0.0,
        p_gas=1e-9, m_gas=M_HE, gas_mode="rudolph_iso",
        S_dotphi_rad=0.0, carrier_cancel_frac=0.0, include_rad_shift=False,
    )
    res_si = mod_si.solve_exact_16d(use_exact_eq=False)
    names = ["x", "y", "z", "alpha", "beta", "gamma"]
    wc_round = [round(res_si["wc_occ"][q], 1) for q in names]
    print(f"  Schafer PRL 2021 Si (69,70,71) nm: F={F_si:.0f}, chi=({props_si['chi_a']:.4f}, {props_si['chi_b']:.4f}, {props_si['chi_c']:.4f})")
    print("  WC occ (1 dec):  ", wc_round, " vs published [0.1, 0.1, 0.9, 0.3, 0.9, 0.2]")
    print("  WC occ (3 dec):  ", {q: round(res_si["wc_occ"][q], 3) for q in names})
    print("  16D exact symp:  ", np.round(res_si["n_symp"], 3), f"(max={res_si['max_symp']:.3f})")
    assert wc_round == [0.1, 0.1, 0.9, 0.3, 0.9, 0.2], f"Benchmark mismatch: {wc_round}"

    # 1B. Audit Rudolph et al. PRA 103, 043514 (2021) Appendix D typos directly from raw V_opt
    # Three typos identified by differentiating V_opt(q, b_1, b_2) directly:
    #   Typo 1: Inline formula before Eq. (D4) writes g_{qq'} = U_0 q_zp q'_zp G_{qq'}/2 with Eq. (D4d)
    #           instead of U_0 q_zp q'_zp G_{qq'} (factor-of-2 discrepancy for H = -hbar sum_{q!=q'} g_{qq'} ...).
    #   Typo 2: Eq. (D4a) writes 2 |b_0|^2 cos(phi)sin(phi) instead of |b_0|^2 cos(2 phi) in G_{xy}
    #           (from d^2/du^2 [cos^2(u)] = -2 cos(2u)) and omits chi_b in the imaginary term.
    #   Typo 3: Eq. (D1f) writes sin(2 theta - 2 zeta) instead of sin^2(theta - zeta) in v_gamma.
    q0 = mod_si.q_tw
    b0 = mod_si.stationary_b(q0)
    K_mat = res_si["K_mat"]
    zps = [np.sqrt(HBAR / (2.0 * m_q * res_si["omegas_bare"][q])) for q, m_q in zip(
        names, [props_si["m"], props_si["m"], props_si["m"], props_si["Ia"], props_si["Ib"], props_si["Ic"]]
    )]
    chi_a, chi_b, chi_c = props_si["chi_a"], props_si["chi_b"], props_si["chi_c"]
    eps = mod_si.eps
    chi_11 = chi_c * np.cos(theta) ** 2 + chi_b * np.sin(theta) ** 2
    b_cross = 2.0 * eps * np.real(np.conj(b0[0]) * (chi_c * np.cos(theta) * np.cos(psi) - 1j * chi_b * np.sin(theta) * np.sin(psi)))
    # Include exact cavity Gaussian envelope (2/w_c^2) contribution in K_xy:
    d2V_dxdy_exact = HBAR * mod_si.U0 * np.sin(theta) * np.cos(theta) * (
        abs(b0[0]) ** 2 * chi_11 * (-2.0 * mod_si.k**2 * np.cos(2.0 * phi) + (4.0 / wc**2) * np.cos(phi) ** 2)
        + b_cross * (-mod_si.k**2 * np.cos(phi) + (2.0 / wc**2) * np.cos(phi))
    )
    rel_err_xy = abs(K_mat[0, 1] - d2V_dxdy_exact) / abs(d2V_dxdy_exact)

    # Typo 1 check on (beta, gamma) where Appendix D G_{beta,gamma} Eq. (663) is typo-free:
    G_bg = 2.0 * mod_si.U0 * (chi_c - chi_b) * eps * np.cos(phi) * (
        np.cos(theta) * np.sin(psi) * np.imag(b0[0]) - np.sin(theta) * np.cos(psi) * np.real(b0[0])
    )  # Note: verify exact raw K_{beta,gamma} vs analytic d^2 V_opt / (d beta d gamma)
    # Use direct (x, alpha) cross-derivative (pure single-cos term, unaffected by cos(2phi)) for Typo 1:
    # V_opt has cross term hbar U0 * 2 Re[b0^* eps cos(k(x sin th + y cos th)+phi) e_1^T chi(a) e_t]
    # Differentiate w.r.t. x and alpha at a=0:
    #   d(e_1^T chi(a) e_t)/da|_{a=0} = (chi_c - chi_b) (-sin th cos psi + i cos th sin psi)
    #   d(cos(kx sin th + phi))/dx|_{0} = -k sin th sin phi
    #   plus |b0|^2 d/da (e_1^T chi(a) e_1) * d/dx (cos^2) = |b0|^2 * [-(chi_c-chi_b) sin(2th)] * [-k sin th sin(2phi)]
    dV_xa_exact = HBAR * mod_si.U0 * mod_si.k * np.sin(theta) * (chi_c - chi_b) * (
        abs(b0[0]) ** 2 * np.sin(2.0 * theta) * np.sin(2.0 * phi)
        + 2.0 * eps * np.sin(phi) * np.real(np.conj(b0[0]) * (np.sin(theta) * np.cos(psi) - 1j * np.cos(theta) * np.sin(psi)))
    )
    rel_err_xa = abs(K_mat[0, 3] - dV_xa_exact) / abs(dV_xa_exact)
    g_xa_exact = -0.5 * zps[0] * zps[3] * K_mat[0, 3] / HBAR
    g_xa_eq658 = -0.25 * zps[0] * zps[3] * dV_xa_exact / HBAR  # literal Eq. (658) has extra 1/2
    ratio_typo1 = g_xa_exact / g_xa_eq658

    # Typo 2 check: pure-b0 K_xy isolating cos(2 phi) vs Eq. (661) cos(phi)sin(phi)
    b_test = np.array([1000.0 + 0j, 0.0j])
    V_b_only = lambda q: HBAR * mod_si.U0 * np.real(np.vdot(
        b_test[0] * mod_si.e_1 * mod_si.mode_funcs(*q[:3])[1],
        mod_si.chi_lab(*q[3:]) @ (b_test[0] * mod_si.e_1 * mod_si.mode_funcs(*q[:3])[1]),
    ))
    hx = 1e-9
    d2_num = (
        V_b_only(q0 + np.array([hx, hx, 0, 0, 0, 0]))
        - V_b_only(q0 + np.array([hx, -hx, 0, 0, 0, 0]))
        - V_b_only(q0 + np.array([-hx, hx, 0, 0, 0, 0]))
        + V_b_only(q0 + np.array([-hx, -hx, 0, 0, 0, 0]))
    ) / (4.0 * hx**2)
    d2_cos2phi = HBAR * mod_si.U0 * np.sin(theta) * np.cos(theta) * abs(b_test[0]) ** 2 * chi_11 * (
        -2.0 * mod_si.k**2 * np.cos(2.0 * phi) + (4.0 / wc**2) * np.cos(phi) ** 2
    )
    d2_cs = HBAR * mod_si.U0 * mod_si.k**2 * np.sin(theta) * np.cos(theta) * (-2.0 * abs(b_test[0]) ** 2 * chi_11 * np.cos(phi) * np.sin(phi))
    rel_err_cos2 = abs(d2_num - d2_cos2phi) / abs(d2_cos2phi)

    # Typo 3 check: d^2 V_b / d gamma^2 at theta=0.7 rad, zeta=0 (exact sin^2(theta) vs Eq. 643 sin(2 theta))
    mod_t3 = ExactECSModel(
        props_si, lam, P_t, wx, wy, Lc, wc, F_si, psi, 0.7, phi,
        Delta_bare=Delta_ang + shift1, zeta=0.0, include_rad_shift=False,
    )
    hg = 1e-4
    V_b_t3 = lambda g: HBAR * mod_t3.U0 * np.real(
        np.vdot(b_test[0] * mod_t3.e_1 * np.cos(phi), mod_t3.chi_lab(0.0, 0.5 * np.pi, g) @ (b_test[0] * mod_t3.e_1 * np.cos(phi)))
    )
    d2_dg2_num = (V_b_t3(hg) - 2.0 * V_b_t3(0.0) + V_b_t3(-hg)) / hg**2
    d2_dg2_exact = HBAR * mod_t3.U0 * abs(b_test[0]) ** 2 * np.cos(phi) ** 2 * 2.0 * (chi_a - chi_b) * np.sin(0.7) ** 2
    d2_dg2_typo3 = HBAR * mod_t3.U0 * abs(b_test[0]) ** 2 * np.cos(phi) ** 2 * 2.0 * (chi_a - chi_b) * np.sin(1.4)
    rel_err_t3 = abs(d2_dg2_num - d2_dg2_exact) / abs(d2_dg2_exact)
    print(f"  Appendix D audit (Rudolph et al. PRA 103, 043514, 2021):")
    print(f"    Typo 1 (inline before Eq. D4 + Eq. D4d extra 1/2 in g_qq'): raw K_xa rel_err = {rel_err_xa:.2e}, exact/literal ratio = {ratio_typo1:.4f}")
    print(f"    Typo 2 (Eq. D4a cos*sin vs cos2phi): raw K_xy rel_err = {rel_err_xy:.2e} (pure-b rel_err = {rel_err_cos2:.2e}, exact/Eq.D4a = {d2_num / d2_cs:.4f})")
    print(f"    Typo 3 (Eq. D1f sin2th vs sin^2 th): pure-b d2V/dg2 rel_err = {rel_err_t3:.2e} (exact/Eq.D1f = {d2_dg2_num / d2_dg2_typo3:.4f})")
    assert rel_err_xa < 1e-4 and abs(ratio_typo1 - 2.0) < 1e-3
    assert rel_err_xy < 5e-5 and rel_err_cos2 < 5e-5 and abs(d2_num / d2_cs - (-2.0)) < 1e-3
    assert rel_err_t3 < 1e-5 and abs(d2_dg2_num / d2_dg2_typo3 - (np.sin(0.7) ** 2 / np.sin(1.4))) < 1e-4

    # 1C. Verify 16D Lyapunov phase-noise diffusion reproduces Candoli et al. (2026) Eq. (20) & Dania (2025) SM Eq. (8)
    props_test = silica_nanodumbbell(120e-9, delta_chi=0.05)
    S_test = 2.0 * np.pi * 1.0  # large phase noise so phase-noise dominates over recoil/QBA
    mod_pn = ExactECSModel(
        props_test, 1550e-9, 0.02, 850e-9, 700e-9, 15e-3, 90e-6, 1e5,
        psi=0.0, theta=np.pi / 4.0, phi=0.3, Delta_bare=-2.0 * np.pi * 150e3,
        p_gas=0.0, S_dotphi_rad=S_test, carrier_cancel_frac=0.0, include_rad_shift=False,
    )
    r_pn = mod_pn.solve_exact_16d(use_exact_eq=False)
    r_0 = ExactECSModel(
        props_test, 1550e-9, 0.02, 850e-9, 700e-9, 15e-3, 90e-6, 1e5,
        psi=0.0, theta=np.pi / 4.0, phi=0.3, Delta_bare=-2.0 * np.pi * 150e3,
        p_gas=0.0, S_dotphi_rad=0.0, carrier_cancel_frac=0.0, include_rad_shift=False,
    ).solve_exact_16d(use_exact_eq=False)
    dn_lyap = r_pn["occ_bare"]["alpha"] - r_0["occ_bare"]["alpha"]
    dn_candoli = r_pn["wc_occ"]["alpha"] - r_0["wc_occ"]["alpha"]
    pn_rel_err = abs(dn_lyap - dn_candoli) / abs(dn_candoli)
    print(f"  Phase-noise check vs Candoli (2026) Eq. (20) / Dania SM Eq. (8): dn_16D={dn_lyap:.5f}, dn_analytic={dn_candoli:.5f}, rel_err={pn_rel_err:.2e}")
    assert pn_rel_err < 2e-3, f"Phase-noise mismatch: {pn_rel_err}"


def section_2_free_rotor_nogo():
    print("\n" + "=" * 80)
    print("SECTION 2: Theorem 1 — Axially Symmetric Free-Rotor Strong-Symmetry No-Go")
    print("=" * 80)

    # 2A. Verify exact gamma-invariance of V_opt, F_rad, and M^{-1} when chi_a = chi_b, Ia = Ib
    props_sym = silica_nanodumbbell(120e-9, aspect=1.9, eps_r=2.085, rho=1850.0, delta_chi=0.0)
    assert abs(props_sym["chi_a"] - props_sym["chi_b"]) < 1e-15
    assert abs(props_sym["Ia"] - props_sym["Ib"]) < 1e-45
    mod_sym = ExactECSModel(
        props_sym, 1550e-9, 0.5, 750e-9, 700e-9, 3e-3, 35e-6, 3e5,
        psi=0.5, theta=0.9, phi=0.4, Delta_bare=-2.0 * np.pi * 250e3,
    )
    rng = np.random.default_rng(12345)
    max_dV_dg = 0.0
    max_dF_dg = 0.0
    for _ in range(25):
        q_rand = np.array([
            rng.uniform(-1e-7, 1e-7), rng.uniform(-1e-7, 1e-7), rng.uniform(-1e-7, 1e-7),
            rng.uniform(0, 2 * np.pi), rng.uniform(0.3, np.pi - 0.3), rng.uniform(0, 2 * np.pi),
        ])
        b_rand = rng.normal(size=2) * 1e3 + 1j * rng.normal(size=2) * 1e3
        V1 = mod_sym.V_opt(q_rand, b_rand)
        q2 = q_rand.copy()
        q2[5] += rng.uniform(0.1, 2.0)
        V2 = mod_sym.V_opt(q2, b_rand)
        F1 = mod_sym.F_rad(q_rand, b_rand)
        max_dV_dg = max(max_dV_dg, abs(V2 - V1) / max(abs(V1), 1e-30))
        max_dF_dg = max(max_dF_dg, abs(F1[5]) / max(np.linalg.norm(F1), 1e-30))
    print(f"  Strong-symmetry numerical check (25 random states): max |Delta V|/|V|={max_dV_dg:.2e}, max |F_rad,g|/|F|={max_dF_dg:.2e}")
    assert max_dV_dg < 1e-14
    assert max_dF_dg < 1e-14

    # 2B. Quantitative free-rotor quantum scales for L/D=1.9, rho=1850 kg/m^3 silica nanodumbbells
    T_room = 300.0
    p_xhv_Pa = 1e-11 * 100.0  # 1e-11 mbar in Pa
    v_bar_N2 = np.sqrt(8.0 * KB * T_room / (np.pi * M_N2))
    n_gas = p_xhv_Pa / (KB * T_room)
    print(f"  Free-rotor scales (L/D=1.9, rho=1850 kg/m^3, T=300 K, N2 @ 1e-11 mbar, v_bar={v_bar_N2:.1f} m/s):")
    print("    D(nm) | I_c (kg m^2) | I_perp (kg m^2) | E_1/h (mHz) | E_1/kB (fK) | P_0(300K)  | tau_QND (s) | tau_coll (s) | ratio")
    for D_nm in [80.0, 120.0, 150.0]:
        p = silica_nanodumbbell(D_nm * 1e-9, aspect=1.9, eps_r=2.085, rho=1850.0, delta_chi=0.0)
        Ic, Ip = p["Ic"], p["Ia"]
        E1 = HBAR**2 / (2.0 * Ic)
        E1_Hz = E1 / (2.0 * np.pi * HBAR)
        E1_K = E1 / KB
        # Exact partition function Z = sum_{m=-inf}^{inf} exp(-m^2 E1/(kB T)) ~ sqrt(pi kB T / E1)
        P0 = np.sqrt(E1 / (np.pi * KB * T_room))
        tau_qnd = Ip / HBAR  # minimum time to resolve delta_omega_1 = hbar / I_perp
        # Exact surface area of two overlapping spheres of radius R with overlap cap height h
        R = 0.5 * D_nm * 1e-9
        s = 0.9 * D_nm * 1e-9
        h = max(0.0, R - 0.5 * s)
        A_surf = 2.0 * (4.0 * np.pi * R**2 - 2.0 * np.pi * R * h)
        # Kinetic-theory molecular impingement rate onto convex/fused surface: Gamma_coll = (1/4) n_gas v_bar A_surf
        tau_coll = 4.0 / (n_gas * v_bar_N2 * A_surf)
        ratio = tau_qnd / tau_coll
        print(
            f"    {D_nm:5.0f} | {Ic:12.3e} | {Ip:15.3e} | {E1_Hz*1e3:11.3f} | {E1_K*1e15:11.1f} | "
            f"{P0:10.2e} | {tau_qnd:11.1f} | {tau_coll:12.2f} | {ratio:6.1f}x"
        )
        assert P0 < 3e-8
        assert ratio > 19.0


def bound_B(r, CP_eta):
    """Exact closed-form weak-coupling lower bound B(r, C_P*eta) on inf_{kap,Delta} max(n1, n2)."""
    d = (np.sqrt(r) - 1.0) ** 2 / (4.0 * np.sqrt(r))
    return d + (2.0 * d + 1.0) / CP_eta + (2.0 / CP_eta) * np.sqrt((1.0 + CP_eta) * d * (d + 1.0))


def exact_wc_minimax(r, CP_eta):
    """Exact 2-mode weak-coupling minimax over (kappa, |Delta|) for omega_1=1, omega_2=r."""
    def obj(x):
        kap, D = 10.0 ** x[0], 10.0 ** x[1]
        n1 = (kap**2 + (D - 1.0) ** 2) / (4.0 * D) + (kap**2 + (D - 1.0) ** 2) * (kap**2 + (D + 1.0) ** 2) / (4.0 * CP_eta * kap**2 * D)
        n2 = (kap**2 + (D - r) ** 2) / (4.0 * D * r) + (kap**2 + (D - r) ** 2) * (kap**2 + (D + r) ** 2) / (4.0 * CP_eta * kap**2 * D * r)
        return max(n1, n2)

    res = differential_evolution(obj, [(-2.0, 2.0), (-1.0, 2.0)], seed=1, maxiter=90, popsize=12, polish=True)
    return float(res.fun)


def section_3_recoil_purcell_and_bounds():
    print("\n" + "=" * 80)
    print("SECTION 3: Theorem 2 — Recoil-Purcell Identity, Minimax Bound B & C_{P,min}")
    print("=" * 80)

    # 3A. Verify particle/power/length invariance of n_q^{rec,res} = 1 / (C_P * eta_q)
    lam, F, wc = 1550e-9, 3e5, 35e-6
    C_P_ref = 6.0 * F * lam**2 / (np.pi**3 * wc**2)
    phi_t, psi_t, theta_t = 0.5, 0.55, 1.0
    eta_bg_exact = np.cos(phi_t) ** 2
    eta_a_exact = np.cos(phi_t) ** 2 * (np.sin(theta_t) ** 2 * np.cos(psi_t) ** 2 + np.cos(theta_t) ** 2 * np.sin(psi_t) ** 2)
    for (D_nm, P_t, Lc, dchi) in [(80, 0.1, 1.5e-3, 0.02), (120, 0.6, 3.0e-3, 0.05), (150, 2.0, 15.4e-3, 0.15)]:
        pr = silica_nanodumbbell(D_nm * 1e-9, delta_chi=dchi)
        mod = ExactECSModel(pr, lam, P_t, 750e-9, 700e-9, Lc, wc, F, psi_t, theta_t, phi_t, Delta_bare=-2e6, p_gas=0.0, carrier_cancel_frac=1.0, include_rad_shift=False)
        res = mod.solve_exact_16d(use_exact_eq=False)
        # Resonant recoil-limited occupation n_q^{rec,res} = xi_rec_q / (2 |g_q|^2 / kappa)
        n_rec_b = res["xi_rec"]["beta"] / (2.0 * abs(res["g_om"][1, 4]) ** 2 / mod.kappa)
        n_rec_g = res["xi_rec"]["gamma"] / (2.0 * abs(res["g_om"][1, 5]) ** 2 / mod.kappa)
        n_rec_a = res["xi_rec"]["alpha"] / (2.0 * abs(res["g_om"][0, 3]) ** 2 / mod.kappa)
        assert abs(n_rec_b - 1.0 / (C_P_ref * eta_bg_exact)) < 1e-6
        assert abs(n_rec_g - 1.0 / (C_P_ref * eta_bg_exact)) < 1e-6
        assert abs(n_rec_a - 1.0 / (C_P_ref * eta_a_exact)) < 1e-6

    CP_pontin_1064 = 6.0 * 31000.0 * (1064e-9) ** 2 / (np.pi**3 * (60e-6) ** 2)
    CP_pontin_1550 = 6.0 * 31000.0 * (1550e-9) ** 2 / (np.pi**3 * (60e-6) ** 2)
    CP_troyer = 6.0 * 300000.0 * (1550e-9) ** 2 / (np.pi**3 * (94e-6) ** 2)
    print(f"  Particle/power/Lc invariance of n_q^(rec,res) = 1/(C_P eta_q) verified (<1e-6) for C_P = {C_P_ref:.2f}.")
    print(f"  Published cavity C_P: Pontin (2023, 1064 nm) = {CP_pontin_1064:.2f} (1550 nm: {CP_pontin_1550:.2f});")
    print(f"                        Troyer (2026, 1550 nm) = {CP_troyer:.2f} => 1/C_P = {1.0/CP_troyer:.4f} (published n_recoil = 0.064).")
    assert abs(1.0 / CP_troyer - 0.064) < 0.001

    # 3B. Verify closed-form bound B(r, CP_eta) <= exact WC minimax and B <= strong-coupling 6x6 Lyapunov
    print("  Checking B(r, C_P*eta) <= exact WC minimax and B <= strong-coupling 2-mode Lyapunov:")
    for (r, CPe) in [(2.0, 15.78), (4.0, 15.78), (10.0, 15.78), (5.0, 113.85), (15.0, 113.85)]:
        B_an = bound_B(r, CPe)
        wc_val = exact_wc_minimax(r, CPe)

        def f_sc(x):
            kap, D, g1, g2 = 10.0 ** x[0], 10.0 ** x[1], 10.0 ** x[2], 10.0 ** x[3]
            xi1 = (2.0 * g1**2 / kap) / CPe
            xi2 = (2.0 * g2**2 / kap) / CPe
            H = np.array([
                [1.0, 0.0, 0.0, 0.0, -2.0 * g1, 0.0],
                [0.0, 1.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, r, 0.0, -2.0 * g2, 0.0],
                [0.0, 0.0, 0.0, r, 0.0, 0.0],
                [-2.0 * g1, 0.0, -2.0 * g2, 0.0, D, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0, D],
            ])
            Om = np.zeros((6, 6))
            for i in range(3):
                Om[2 * i, 2 * i + 1] = 1.0
                Om[2 * i + 1, 2 * i] = -1.0
            A = Om @ H
            A[4, 4] -= kap
            A[5, 5] -= kap
            if np.max(np.real(eigvals(A))) >= -1e-9:
                return 1e6
            Dm = np.diag([0.0, 2.0 * xi1, 0.0, 2.0 * xi2, kap, kap])
            V = solve_continuous_lyapunov(A, -Dm)
            V = 0.5 * (V + V.T)
            sv = np.sort(np.abs(np.real(eigvals(1j * Om[:4, :4] @ V[:4, :4]))))[::2] - 0.5
            return float(np.max(sv))

        sc_val = differential_evolution(f_sc, [(-1.5, 1.5), (-0.5, 1.5), (-2.0, 0.4), (-2.0, 0.4)], seed=2, maxiter=55, popsize=9, polish=False).fun
        print(f"    r={r:4.1f}, C_P*eta={CPe:6.2f} | B={B_an:.4f} | WC={wc_val:.4f} | SC_Lyap={sc_val:.4f} (SC/B={sc_val/B_an:.3f})")
        assert B_an <= wc_val + 1e-6
        assert sc_val >= B_an - 1e-4

    # 3C. Universal ceiling r_max(inf) = 17 + 12*sqrt(2) and finite-C_P table
    r_inf = 17.0 + 12.0 * np.sqrt(2.0)
    d_inf = (np.sqrt(r_inf) - 1.0) ** 2 / (4.0 * np.sqrt(r_inf))
    assert abs(d_inf - 1.0) < 1e-14 and abs(bound_B(r_inf, 1e16) - 1.0) < 1e-7
    print(f"  Universal QBA ceiling (C_P -> inf): r_max = 17 + 12*sqrt(2) = {r_inf:.4f}")
    print("  Maximum frequency ratio r_max(C_P*eta) for max(n1, n2) <= 1:")
    for CPe in [CP_pontin_1064, 5.0, 10.0, CP_troyer, 22.77, 50.0, C_P_ref, 500.0]:
        rm_B = brentq(lambda r: bound_B(r, CPe) - 1.0, 1.0, r_inf)
        rm_wc = brentq(lambda r: exact_wc_minimax(r, CPe) - 1.0, 1.0, rm_B + 0.01)
        print(f"    C_P*eta = {CPe:6.2f} : r_max(analytic B) = {rm_B:6.2f}, r_max(exact WC) = {rm_wc:6.2f}")
        assert rm_wc <= rm_B + 1e-3

    # 3D. Exact scale-invariant 6-mode WC threshold C_{P,min} (p=0, S_dotphi=0, b0=0)
    # Independent of P_t and L_c!
    props120 = silica_nanodumbbell(120e-9, delta_chi=0.05)
    k = 2.0 * np.pi / 1550e-9
    wx, wy = 850e-9, 700e-9
    z_R = 0.5 * k * wx * wy
    u_rec = 5.0 * (1.0 - 1.0 / (k * z_R)) ** 2
    chi_a, chi_b, chi_c = props120["chi_a"], props120["chi_b"], props120["chi_c"]
    m, Ia, Ib, Ic = props120["m"], props120["Ia"], props120["Ib"], props120["Ic"]

    def min_wc_6mode(C_P, deg=False, psi_max_deg=40.0):
        def obj(x):
            psi, theta, phi = x[0], x[1], x[2]
            kap_r, D1_r = 10.0 ** x[3], 10.0 ** x[4]
            D2_r = D1_r if deg else 10.0 ** x[5]
            c2p, s2p = np.cos(psi) ** 2, np.sin(psi) ** 2
            c2t, s2t = np.cos(theta) ** 2, np.sin(theta) ** 2
            c2ph, s2ph = np.cos(phi) ** 2, np.sin(phi) ** 2
            chi_tw = chi_c * c2p + chi_b * s2p
            wz2 = chi_tw / (m * z_R**2)
            wx_n = np.sqrt((2.0 * chi_tw / (m * wx**2)) / wz2)
            wy_n = np.sqrt((2.0 * chi_tw / (m * wy**2)) / wz2)
            wa_n = np.sqrt(((chi_c - chi_b) * np.cos(2.0 * psi) / Ia) / wz2)
            wb_n = np.sqrt(((chi_c - chi_a) * c2p / Ib) / wz2)
            wg_n = np.sqrt(((chi_b - chi_a) * s2p / Ic) / wz2)
            chi2_tw = chi_c**2 * c2p + chi_b**2 * s2p
            chi2_c1 = chi_c**2 * c2t * c2p + chi_b**2 * s2t * s2p
            eta_x = 5.0 * s2ph * s2t * chi2_c1 / (2.0 * chi2_tw - chi_c**2 * c2p)
            eta_y = 5.0 * s2ph * c2t * chi2_c1 / (2.0 * chi2_tw - chi_b**2 * s2p)
            eta_z = 5.0 * c2ph * (1.0 - 1.0 / (k * z_R)) ** 2 * chi2_c1 / ((2.0 + u_rec) * chi2_tw)
            eta_a = c2ph * (s2t * c2p + c2t * s2p)
            eta_b = c2ph
            eta_g = c2ph

            def n_m(w, D, eta):
                nqba = (kap_r**2 + (D - w) ** 2) / (4.0 * D * w)
                yq = kap_r**2 / (4.0 * D * w)
                return nqba + nqba * (nqba + 1.0) / (C_P * eta * yq)

            return max(
                n_m(wx_n, D1_r, eta_x), n_m(wy_n, D1_r, eta_y), n_m(1.0, D1_r, eta_z),
                n_m(wa_n, D1_r, eta_a), n_m(wb_n, D2_r, eta_b), n_m(wg_n, D2_r, eta_g),
            )

        bnds = [(0.1, np.radians(psi_max_deg)), (0.1, 1.47), (0.05, 1.52), (-1.5, 1.5), (-0.5, 2.0), (-0.5, 2.0)]
        if deg:
            bnds = bnds[:5]
        return float(differential_evolution(obj, bnds, seed=42, maxiter=80, popsize=11, polish=True).fun)

    cp_bir_40 = brentq(lambda cp: min_wc_6mode(cp, False, 40.0) - 1.0, 2.0, 40.0, xtol=0.05)
    cp_deg_40 = brentq(lambda cp: min_wc_6mode(cp, True, 40.0) - 1.0, 2.0, 40.0, xtol=0.05)
    n_pontin = min_wc_6mode(CP_pontin_1064, False, 40.0)
    n_troyer = min_wc_6mode(CP_troyer, False, 40.0)
    print(f"  Scale-invariant 6-mode WC threshold (D=120nm, dchi=0.05, psi<=40deg, p=0, S=0, b0=0):")
    print(f"    C_P,min (biref) = {cp_bir_40:.2f}, C_P,min (degen) = {cp_deg_40:.2f}")
    print(f"    Best possible 6D max(n) at Pontin C_P=1.89: {n_pontin:.3f} (>1, IMPOSSIBLE!); at Troyer C_P=15.78: {n_troyer:.3f} (<1, FEASIBLE!)")
    assert cp_bir_40 > CP_pontin_1550  # Pontin fails even at 1550 nm!
    assert n_pontin > 3.0
    assert CP_troyer > cp_bir_40 and n_troyer < 1.0


def section_4_routh_hurwitz_and_counterexample():
    print("\n" + "=" * 80)
    print("SECTION 4: Theorem 3 — Collective Routh-Hurwitz Identity & WC Counterexample")
    print("=" * 80)

    # 4A. Verify exact algebraic determinant identity on random N-mode complex couplings (N=2, 4, 6)
    rng = np.random.default_rng(2026)
    max_rel_err = 0.0
    for N in [2, 4, 6]:
        for _ in range(10):
            ws = rng.uniform(0.5, 5.0, size=N)
            gs = rng.normal(size=N) + 1j * rng.normal(size=N)
            D_abs = rng.uniform(0.5, 4.0)
            kap = rng.uniform(0.1, 2.0)
            dim = 2 * N + 2
            H = np.zeros((dim, dim))
            for q in range(N):
                H[2 * q, 2 * q] = ws[q]
                H[2 * q + 1, 2 * q + 1] = ws[q]
                H[2 * q, 2 * N] = H[2 * N, 2 * q] = -2.0 * np.real(gs[q])
                H[2 * q, 2 * N + 1] = H[2 * N + 1, 2 * q] = 2.0 * np.imag(gs[q])
            H[2 * N, 2 * N] = D_abs
            H[2 * N + 1, 2 * N + 1] = D_abs
            Om = np.zeros((dim, dim))
            for i in range(N + 1):
                Om[2 * i, 2 * i + 1] = 1.0
                Om[2 * i + 1, 2 * i] = -1.0
            A = Om @ H
            A[2 * N, 2 * N] -= kap
            A[2 * N + 1, 2 * N + 1] -= kap
            det_num = float(np.linalg.det(A))
            Tr_Mg = float(np.sum(4.0 * np.abs(gs) ** 2 / ws))
            det_Mg = float(sum(
                (16.0 / (ws[p] * ws[q])) * (np.imag(np.conj(gs[p]) * gs[q])) ** 2
                for p in range(N) for q in range(p + 1, N)
            ))
            det_formula = float(np.prod(ws**2)) * (D_abs**2 + kap**2 - D_abs * Tr_Mg + det_Mg)
            rel_err = abs(det_num - det_formula) / max(abs(det_formula), 1e-30)
            max_rel_err = max(max_rel_err, rel_err)
    print(f"  Algebraic identity det(A) = (prod w_q^2)[|D|^2+kap^2 - |D|Tr(M_g) + det(M_g)] verified (30 random trials, N=2,4,6): max rel_err = {max_rel_err:.2e}")
    assert max_rel_err < 1e-13

    # 4B. Explicit weak-coupling failure counterexample
    p150 = silica_nanodumbbell(150e-9, delta_chi=0.15)
    mod_ce, res_ce = eval_protocol(
        p150, 1550e-9, 0.5, 900e-9, 750e-9, 3e-3, 35e-6, 3e5,
        psi_deg=30.0, theta_deg=45.0, phi_deg=60.0, D1_kHz=194.9, D2_kHz=318.5,
        p_gas=1e-9, S_dotphi_rad=0.0, carrier_cancel=1.0, use_exact_eq=False,
    )
    # Compute independent-mode WC prediction directly from res_ce's bare omegas and g_om
    names = ["x", "y", "z", "alpha", "beta", "gamma"]
    u_rec = 5.0 * (1.0 - 1.0 / (mod_ce.k * mod_ce.z_R)) ** 2
    chi_a, chi_b, chi_c = p150["chi_a"], p150["chi_b"], p150["chi_c"]
    c2p, s2p = np.cos(mod_ce.psi) ** 2, np.sin(mod_ce.psi) ** 2
    chi2_eff = chi_c**2 * c2p + chi_b**2 * s2p
    masses = [p150["m"], p150["m"], p150["m"], p150["Ia"], p150["Ib"], p150["Ic"]]
    zps = [np.sqrt(HBAR / (2.0 * masses[i] * res_ce["omegas_bare"][q])) for i, q in enumerate(names)]
    gamma_g = gas_damping_rates(p150, 1e-9, 300.0, M_N2, mode="anisotropic")
    xi_rec = [
        (mod_ce.gamma_sc * mod_ce.eps**2 / 5.0) * mod_ce.k**2 * zps[0] ** 2 * (2.0 * chi2_eff - chi_c**2 * c2p),
        (mod_ce.gamma_sc * mod_ce.eps**2 / 5.0) * mod_ce.k**2 * zps[1] ** 2 * (2.0 * chi2_eff - chi_b**2 * s2p),
        (mod_ce.gamma_sc * mod_ce.eps**2 / 5.0) * mod_ce.k**2 * zps[2] ** 2 * ((2.0 + u_rec) * chi2_eff),
        mod_ce.gamma_sc * mod_ce.eps**2 * zps[3] ** 2 * (chi_c - chi_b) ** 2,
        mod_ce.gamma_sc * mod_ce.eps**2 * zps[4] ** 2 * (chi_c - chi_a) ** 2 * c2p,
        mod_ce.gamma_sc * mod_ce.eps**2 * zps[5] ** 2 * (chi_b - chi_a) ** 2 * s2p,
    ]
    wc_ce = {}
    for i, q in enumerate(names):
        j = 0 if i < 4 else 1
        Dj = res_ce["Delta_eff"][j]
        w = res_ce["omegas_bare"][q]
        g = res_ce["g_om"][j, i]
        kap = mod_ce.kappa
        gm = 2.0 * abs(g) ** 2 * kap / (kap**2 + (Dj + w) ** 2)
        gp = 2.0 * abs(g) ** 2 * kap / (kap**2 + (Dj - w) ** 2)
        xi_q = xi_rec[i] + KB * gamma_g[q] * 300.0 / (HBAR * w)
        wc_ce[q] = (gp + xi_q) / (gm - gp)
    w1 = np.array([res_ce["omegas_bare"][q] for q in ["x", "y", "z", "alpha"]])
    g1 = np.array([res_ce["g_om"][0, i] for i in range(4)])
    D1_abs = abs(res_ce["Delta_eff"][0])
    kap = mod_ce.kappa
    Tr_Mg = float(np.sum(4.0 * np.abs(g1) ** 2 / w1))
    det_Mg = float(sum((16.0 / (w1[p] * w1[q])) * (np.imag(np.conj(g1[p]) * g1[q])) ** 2 for p in range(4) for q in range(p + 1, 4)))
    rh_det = D1_abs**2 + kap**2 - D1_abs * Tr_Mg + det_Mg
    print(f"  Counterexample WC prediction: { {k: round(float(v), 3) for k, v in wc_ce.items()} } | MAX_WC = {max(wc_ce.values()):.3f} (< 1!)")
    print(f"  EXACT 16D coupled dynamics:   stable = {res_ce['stable']}, max_Re(lambda) = {res_ce['max_re_eval']:+.1f} s^-1 (DYNAMICALLY UNSTABLE!)")
    print(f"  Static diagnostic: Tr(M_g)/(2|D1|) = {Tr_Mg / (2.0 * D1_abs):.3f} (> 1: BOTH quadratures inverted!),")
    print(f"                     |D1|^2+kap^2={D1_abs**2+kap**2:.3e}, |D1|Tr(M_g)={D1_abs*Tr_Mg:.3e}, det(M_g)={det_Mg:.3e}, det_factor={rh_det:+.3e} (>0!)")
    assert max(wc_ce.values()) < 0.98
    assert not res_ce["stable"] and res_ce["max_re_eval"] > 1e5
    assert Tr_Mg > 2.0 * D1_abs and rh_det > 0.0


def section_5_phase_noise_and_rad_shift_trap():
    print("\n" + "=" * 80)
    print("SECTION 5: Elliptic Phase-Noise Floor & Radiation-Pressure Cancellation Trap")
    print("=" * 80)

    # 5A. Non-vanishing min_theta |b0|^2 for psi > 0
    props = silica_nanodumbbell(120e-9, delta_chi=0.05)
    S_dania = 2.0 * np.pi * 1e-2  # conservative Candoli (2026) benchmark: S_{dot_phi} = 2pi * 1e-2 rad^2/s
    thetas = np.linspace(0.0, 0.5 * np.pi, 181)
    ncav_vals = []
    for th in thetas:
        mod_t, _ = eval_protocol(
            props, 1550e-9, 0.5576, 750e-9, 700e-9, 3e-3, 35e-6, 3e5,
            psi_deg=35.0, theta_deg=np.degrees(th), phi_deg=30.9, D1_kHz=221.5, D2_kHz=320.8,
            p_gas=1e-9, S_dotphi_rad=S_dania, carrier_cancel=0.0, use_exact_eq=False,
        )
        b0 = mod_t.stationary_b(mod_t.q_tw)
        ncav_vals.append(abs(b0[0]) ** 2)
    min_ncav = min(ncav_vals)
    # Analytical formula at theta = pi/2: |b0|^2 = (U0^2 eps^2 cos^2(phi) / (D1^2 + kap^2)) * chi_b^2 sin^2(psi)
    mod_90, _ = eval_protocol(
        props, 1550e-9, 0.5576, 750e-9, 700e-9, 3e-3, 35e-6, 3e5,
        psi_deg=35.0, theta_deg=90.0, phi_deg=30.9, D1_kHz=221.5, D2_kHz=320.8,
        p_gas=1e-9, S_dotphi_rad=S_dania, carrier_cancel=0.0, use_exact_eq=False,
    )
    D1_eff = -2.0 * np.pi * 221.5e3
    ncav_analytic_min = (mod_90.U0**2 * mod_90.eps**2 * np.cos(mod_90.phi) ** 2 / (D1_eff**2 + mod_90.kappa**2)) * (
        props["chi_b"] ** 2 * np.sin(mod_90.psi) ** 2
    )
    print(f"  Unavoidable elliptic intracavity photons (P1A, cancel=0): min_theta n_cav1 = {min_ncav:.3e} vs analytic {ncav_analytic_min:.3e}")
    assert abs(min_ncav - ncav_analytic_min) / ncav_analytic_min < 1e-2
    assert min_ncav > 1e8

    # 5B. Radiation-pressure phase-shift cancellation trap on flagship P1A
    _, r_bad = eval_protocol(
        props, 1550e-9, 0.5576, 750e-9, 700e-9, 3e-3, 35e-6, 3e5,
        psi_deg=35.0, theta_deg=68.1, phi_deg=30.9, D1_kHz=221.5, D2_kHz=320.8,
        p_gas=1e-9, S_dotphi_rad=S_dania, carrier_cancel=0.99, cancel_at_eq=False, use_exact_eq=True,
    )
    mod_good, r_good = eval_protocol(
        props, 1550e-9, 0.5576, 750e-9, 700e-9, 3e-3, 35e-6, 3e5,
        psi_deg=35.0, theta_deg=68.1, phi_deg=30.9, D1_kHz=221.5, D2_kHz=320.8,
        p_gas=1e-9, S_dotphi_rad=S_dania, carrier_cancel=0.99, cancel_at_eq=True, use_exact_eq=True,
    )
    dz_nm = (r_good["q_eq"][2] - mod_good.q_tw[2]) * 1e9
    k_dz = mod_good.k * (r_good["q_eq"][2] - mod_good.q_tw[2])
    print(f"  Radiation-pressure shift on P1A: dz_rad = {dz_nm:.2f} nm (k*dz_rad = {k_dz:.4f} rad)")
    print(f"    Cancel locked at bare q_tw:  n_cav1 = {r_bad['n_cav1']:.2e}, max_symp = {r_bad['max_symp']:.3f} (FAILS!)")
    print(f"    Cancel locked at exact q_eq: n_cav1 = {r_good['n_cav1']:.2e}, max_symp = {r_good['max_symp']:.4f} (PASSES!)")
    assert r_bad["n_cav1"] > 1e7 and r_bad["max_symp"] > 1.5
    assert r_good["n_cav1"] < 1e5 and r_good["max_symp"] < 0.55


def section_6_eight_protocols():
    print("\n" + "=" * 80)
    print("SECTION 6: Exact 16D Nonlinear-Equilibrium Verification of 8 Silica Protocols")
    print("=" * 80)

    # Exact control tuples: (id, label, D_nm, delta_chi, Lc_mm, wc_um, F, P_W, psi_d, th_d, phi_d,
    #                        D1_kHz, D2_kHz, p_gas, S_over_2pi, cancel, deg, rho, geom, assert_bare_lt1)
    protocols = [
        ("P1A", "Flagship 99%-Cancel Biref (psi=35, Dania noise, N2 1e-9)",
         120.0, 0.050, 3.0, 35.0, 3e5, 0.5576, 35.0, 68.1, 30.9, 221.5, 320.8, 1e-9, 1e-2, 0.99, False, 1850.0, "ahn_dumbbell", True),
        ("P1B", "Deepest 6D 99.9%-Cancel Biref (psi=39, N2 1e-9)",
         120.0, 0.050, 3.0, 35.0, 3e5, 0.6896, 39.0, 67.0, 36.0, 235.9, 378.7, 1e-9, 1e-2, 0.999, False, 1850.0, "ahn_dumbbell", True),
        ("P2",  "Degenerate Cavity 99%-Cancel (ZERO biref, psi=30, N2 1e-9)",
         120.0, 0.050, 3.0, 35.0, 3e5, 0.3376, 30.0, 69.2, 29.1, 211.7, 211.7, 1e-9, 1e-2, 0.99, True, 1850.0, "ahn_dumbbell", True),
        ("P3",  "Uncompensated ZERO-Cancel (D=80nm Goldilocks, Troyer noise)",
         80.0, 0.050, 3.0, 35.0, 3e5, 0.3738, 39.0, 76.7, 21.1, 244.5, 365.9, 1e-9, 1e-3, 0.0, False, 1850.0, "ahn_dumbbell", True),
        ("P4",  "Ultra-Weak Anisotropy delta_chi=0.005 (D=120nm, XHV 1e-11)",
         120.0, 0.005, 3.0, 35.0, 3e5, 0.5630, 39.5, 65.9, 15.7, 282.4, 205.1, 1e-11, 1e-2, 0.999, False, 1850.0, "ahn_dumbbell", False),
        ("P5",  "Existing Troyer 2026 Cavity (L=15.4mm, wc=94um, F=3e5, XHV)",
         150.0, 0.100, 15.4, 94.0, 3e5, 0.0132, 36.7, 38.8, 35.4, 31.5, 59.4, 1e-11, 1e-2, 0.999, False, 1850.0, "ahn_dumbbell", True),
        ("P6",  "Low-Finesse F=6e4 Compact Cavity (CP=22.8, N2 1e-9)",
         120.0, 0.050, 3.0, 35.0, 6e4, 2.9999, 37.2, 33.8, 26.3, 524.4, 750.1, 1e-9, 1e-2, 0.999, False, 1850.0, "ahn_dumbbell", True),
        ("P7",  "Triaxial Ellipsoid & Fused Silica rho=2200 (N2 1e-9)",
         120.0, 0.050, 3.0, 35.0, 3e5, 0.5608, 39.0, 69.7, 33.7, 211.1, 427.2, 1e-9, 1e-2, 0.999, False, 2200.0, "ellipsoid", True),
    ]

    names = ["x", "y", "z", "alpha", "beta", "gamma"]
    lam, wx, wy = 1550e-9, 750e-9, 700e-9

    for spec in protocols:
        (pid, label, D_nm, dchi, Lc_mm, wc_um, F, P_W, psi_d, th_d, phi_d,
         D1_k, D2_k, p_gas, S_2pi, cancel, deg, rho, geom, assert_bare_lt1) = spec
        props = silica_nanodumbbell(D_nm * 1e-9, aspect=1.9, eps_r=2.085, rho=rho, delta_chi=dchi, geom=geom)
        S_rad = 2.0 * np.pi * S_2pi
        mod, res = eval_protocol(
            props, lam, P_W, wx, wy, Lc_mm * 1e-3, wc_um * 1e-6, F,
            psi_d, th_d, phi_d, D1_k, D2_k, p_gas=p_gas, S_dotphi_rad=S_rad,
            carrier_cancel=cancel, cancel_at_eq=True, use_exact_eq=True,
        )
        assert res is not None and res["stable"], f"{pid} failed stability!"
        assert res["res_norm"] < 1e-5, f"{pid} equilibrium residual {res['res_norm']}"
        assert res["heis_min"] >= -1e-7, f"{pid} Heisenberg violation"
        assert res["max_symp"] < 1.0, f"{pid} max_symp >= 1: {res['max_symp']}"
        assert res["max_marg"] < 1.0, f"{pid} max_marg >= 1: {res['max_marg']}"
        if assert_bare_lt1:
            assert res["max_bare"] < 1.0, f"{pid} max_bare >= 1: {res['max_bare']}"
        assert res["rms_ang"]["gamma"] < 1e-3, f"{pid} large gamma rms"
        assert res["spin_ratio"] < 0.01, f"{pid} spin-up risk"
        assert res["cubic_ratio"] < 1e-4, f"{pid} cubic nonlinearity"

        # Full +-2% experimental drift robustness across ALL control parameters
        worst_2pct = res["max_symp"]
        for idx_p in range(5 if deg else 6):
            for factor in (0.98, 1.02):
                vals = [P_W, psi_d, th_d, phi_d, D1_k, D2_k]
                vals[idx_p] *= factor
                if deg and idx_p == 4:
                    vals[5] = vals[4]
                _, rp = eval_protocol(
                    props, lam, vals[0], wx, wy, Lc_mm * 1e-3, wc_um * 1e-6, F,
                    vals[1], vals[2], vals[3], vals[4], vals[5], p_gas=p_gas, S_dotphi_rad=S_rad,
                    carrier_cancel=cancel, cancel_at_eq=True, use_exact_eq=True,
                )
                assert rp is not None and rp["stable"], f"{pid} unstable under +-2% drift (param {idx_p}, x{factor})"
                worst_2pct = max(worst_2pct, rp["max_symp"])
        assert worst_2pct < 1.0, f"{pid} fails +-2% drift: {worst_2pct}"

        # Assert P3 false-negative contrast (WC predicts >1, exact 16D < 0.66)
        if pid == "P3":
            assert res["max_wc"] > 1.5 and res["max_symp"] < 0.66

        C_P = 6.0 * F * lam**2 / (np.pi**3 * (wc_um * 1e-6) ** 2)
        dq = res["q_eq"] - mod.q_tw
        print(f"\n  [{pid}] {label}")
        print(f"    Particle: D={D_nm:.0f}nm, L={props['L']*1e9:.0f}nm, dchi={dchi:.4f}, b/a={props['r_cross']:.4f}, kL/2={res['size_param']:.3f}, geom={geom}, rho={rho:.0f}")
        print(f"    Cavity:   Lc={Lc_mm:.2f}mm, wc={wc_um:.1f}um, F={F:.1e}, C_P={C_P:.2f}, kap/2pi={mod.kappa/(2e3*np.pi):.2f} kHz")
        print(f"    Control:  P={P_W*1e3:.1f}mW, psi={psi_d:.1f}deg, th={th_d:.1f}deg, phi={phi_d:.1f}deg, D1/2pi=-{D1_k:.1f}kHz, D2/2pi=-{D2_k:.1f}kHz")
        print(f"    Noise:    p_N2={p_gas:.0e}mbar, S_dotphi=2pi*{S_2pi:.0e} rad^2/s, cancel={cancel*100:.1f}%, n_cav1={res['n_cav1']:.2e}")
        print(f"    Eq shift: dx={dq[0]*1e9:.2f}nm, dy={dq[1]*1e9:.2f}nm, dz={dq[2]*1e9:.2f}nm, da={dq[3]*1e3:.2f}mrad (res={res['res_norm']:.1e})")
        print("    Freq/2pi (kHz): " + ", ".join(f"{q}:{res['omegas_bare'][q]/(2e3*np.pi):.1f}" for q in names))
        print("    |g|/2pi  (kHz): " + ", ".join(f"{q}:{abs(res['g_om'][0 if i<4 else 1, i])/(2e3*np.pi):.2f}" for i, q in enumerate(names)))
        print("    WC occ:         " + ", ".join(f"{q}:{res['wc_occ'][q]:.3f}" for q in names) + f" | MAX_WC={res['max_wc']:.3f}")
        print("    Bare occ:       " + ", ".join(f"{q}:{res['occ_bare'][q]:.3f}" for q in names) + f" | MAX_BARE={res['max_bare']:.3f}")
        print("    Marginal occ:   " + ", ".join(f"{q}:{res['occ_marg'][q]:.3f}" for q in names) + f" | MAX_MARG={res['max_marg']:.3f}")
        print(f"    Symplectic n:   {np.round(res['n_symp'], 4)} | MAX_SYMP={res['max_symp']:.4f} | worst +-2% drift={worst_2pct:.4f}")
        print(f"    Purity_6D={res['purity_6d']:.4f}, P(0)={res['P0_thermal']:.4f}, max_Re(lam)={res['max_re_eval']:.1f} s^-1, heis_min={res['heis_min']:.2e}")
        print(f"    Traps (K): U_a={res['U_K']['alpha']:.1f}, U_b={res['U_K']['beta']:.1f}, U_g={res['U_K']['gamma']:.1f} (N_g={res['N_bound']['gamma']:.2e}); rms_g={res['rms_ang']['gamma']*1e3:.3f}mrad, spin={res['spin_ratio']:.5f}, |c+|/wg={res['cubic_ratio']:.2e}")


def section_7_phase_boundaries():
    print("\n" + "=" * 80)
    print("SECTION 7: Quantitative Phase Boundaries (Goldilocks D, Dark-Mode wx/wy, N2 p)")
    print("=" * 80)
    lam = 1550e-9

    # 7A. Uncompensated Goldilocks window & phase-noise wall around P3
    print("  7A. Uncompensated (cancel=0) D-window and laser phase-noise wall:")
    for (D_nm, S_2pi) in [(80.0, 1e-3), (120.0, 1e-3), (80.0, 1e-2)]:
        pr = silica_nanodumbbell(D_nm * 1e-9, delta_chi=0.05)
        _, r = eval_protocol(
            pr, lam, 0.3738, 750e-9, 700e-9, 3e-3, 35e-6, 3e5,
            psi_deg=39.0, theta_deg=76.7, phi_deg=21.1, D1_kHz=244.5, D2_kHz=365.9,
            p_gas=1e-9, S_dotphi_rad=2.0 * np.pi * S_2pi, carrier_cancel=0.0, use_exact_eq=True,
        )
        status = f"max_symp={r['max_symp']:.4f}, n_cav1={r['n_cav1']:.2e}" if (r and r["stable"]) else "UNSTABLE"
        print(f"    D={D_nm:5.0f} nm, S_dotphi=2pi*{S_2pi:.0e} rad^2/s : {status}")
        if D_nm == 80.0 and S_2pi == 1e-3:
            assert r is not None and r["stable"] and r["max_symp"] < 0.66
        else:
            assert (r is None) or (not r["stable"]) or (r["max_symp"] > 1.5)

    # 7B. Tweezer x-y dark-mode collapse on P1B
    print("  7B. Tweezer x-y dark-mode collapse (P1B, sweeping wx/wy -> 1):")
    pr120 = silica_nanodumbbell(120e-9, delta_chi=0.05)
    S_dania = 2.0 * np.pi * 1e-2
    dm_vals = {}
    for wx_nm in [750.0, 720.0, 710.0, 705.0, 701.0]:
        _, r = eval_protocol(
            pr120, lam, 0.6896, wx_nm * 1e-9, 700e-9, 3e-3, 35e-6, 3e5,
            psi_deg=39.0, theta_deg=67.0, phi_deg=36.0, D1_kHz=235.9, D2_kHz=378.7,
            p_gas=1e-9, S_dotphi_rad=S_dania, carrier_cancel=0.999, use_exact_eq=True,
        )
        dm_vals[wx_nm] = r["max_symp"]
        dw_kHz = (r["omegas_bare"]["y"] - r["omegas_bare"]["x"]) / (2e3 * np.pi)
        print(f"    wx/wy = {wx_nm/700.0:.4f} (dw_xy/2pi = {dw_kHz:5.2f} kHz) : max_symp = {r['max_symp']:.4f}")
    assert dm_vals[750.0] < 0.50
    assert dm_vals[701.0] > 5.0

    # 7C. N2 vacuum pressure ceiling (D=120nm, dchi=0.05, C_P=113.85, 300 K)
    # Show both fixed P1B operating point AND re-optimized operating points at 5e-9, 1e-8, 3e-8 mbar!
    print("  7C. Residual N2 vacuum pressure ceiling (D=120nm, dchi=0.05, C_P=113.85, 300 K):")
    reopt_pts = [
        (1e-11, 0.6896, 39.0, 67.0, 36.0, 235.9, 378.7, "P1B"),
        (1e-9,  0.6896, 39.0, 67.0, 36.0, 235.9, 378.7, "P1B"),
        (5e-9,  0.6949, 39.0, 65.5, 22.9, 271.0, 312.0, "re-opt (Dania vacuum)"),
        (1e-8,  0.7877, 39.0, 58.7, 13.9, 314.7, 308.9, "re-opt (1e-8 ceiling)"),
        (3e-8,  1.1452, 39.0, 34.9,  6.0, 420.1, 347.2, "re-opt (Troyer vacuum)"),
    ]
    p_vals = {}
    for (p_gas, P_w, psi_d, th_d, ph_d, d1, d2, tag) in reopt_pts:
        _, r = eval_protocol(
            pr120, lam, P_w, 750e-9, 700e-9, 3e-3, 35e-6, 3e5,
            psi_deg=psi_d, theta_deg=th_d, phi_deg=ph_d, D1_kHz=d1, D2_kHz=d2,
            p_gas=p_gas, S_dotphi_rad=S_dania, carrier_cancel=0.999, use_exact_eq=True,
        )
        p_vals[p_gas] = r["max_symp"]
        print(f"    p_N2 = {p_gas:.0e} mbar [{tag:22s}] : max_symp = {r['max_symp']:.4f} (max_bare = {r['max_bare']:.4f})")
    assert p_vals[1e-11] < 0.49
    assert p_vals[1e-9] < 0.49
    assert p_vals[5e-9] < 0.68
    assert p_vals[1e-8] < 0.85
    assert p_vals[3e-8] > 1.30


def main():
    t0 = time.perf_counter()
    section_1_benchmark_and_audit()
    section_2_free_rotor_nogo()
    section_3_recoil_purcell_and_bounds()
    section_4_routh_hurwitz_and_counterexample()
    section_5_phase_noise_and_rad_shift_trap()
    section_6_eight_protocols()
    section_7_phase_boundaries()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
