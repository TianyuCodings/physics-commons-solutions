#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-004645:
"Glass close packing density of a finite-dimensional hard-sphere glass"
Model: 3D frictionless hard spheres with fixed diameters P(D) ~ D^{-3} on [D_min, D_min / 0.45].

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces every analytical identity, benchmark check, continuous-polydispersity 1RSB
replica & Franz-Parisi state-following model estimate, unrestricted-model crystal geometry
check, and direct small-N 3D simulation consistency check reported in SOLUTION.md.
"""

import math
import os
import time

# Prevent BLAS/OpenMP thread-pool thrashing on high-core-count hosts for small matrices
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy import integrate, optimize, special


# =============================================================================
# Helper special functions (numerically stable for all real z)
# =============================================================================
def Phi(x):
    return 0.5 * special.erfc(-np.asarray(x, dtype=float) / np.sqrt(2.0))


def phi_pdf(x):
    x = np.asarray(x, dtype=float)
    return np.exp(-0.5 * x * x) / np.sqrt(2.0 * np.pi)


def inv_mills(z):
    """Numerically stable inverse Mills ratio f(z) = phi(z) / Phi(z) for all real z."""
    z = np.asarray(z, dtype=float)
    z_pos = np.maximum(z, 0.0)
    z_neg = np.minimum(z, 0.0)
    return np.where(
        z >= 0.0,
        phi_pdf(z_pos) / Phi(z_pos),
        np.sqrt(2.0 / np.pi) / special.erfcx(-z_neg / np.sqrt(2.0)),
    )


def J_fp(a):
    return ((a**3 + 3.0 * a) * Phi(a) + (a**2 + 2.0) * phi_pdf(a)) / 3.0


def K_fp(a):
    return a * Phi(a) + phi_pdf(a)


def h_mod_bmcsl(phi):
    """Empirical swap-MC correction factor from Berthier et al. (PNAS 2016, arXiv:1511.04201;
    PNAS 2017, arXiv:1704.08257): Z_modBMCSL(phi) = 1 + h(phi)*(Z_BMCSL(phi) - 1).
    Valid on the fluid/supercooled regime phi <= 0.72 (turns negative above 0.79).
    """
    return 0.005 - math.tanh(14.0 * (phi - 0.79))


# =============================================================================
# Section 1: Exact moments, continuous EOS hierarchy, and small-cage 1RSB solver
# =============================================================================
class PolydisperseHSModel:
    """3D hard spheres with P(D) = C D^{-3} on [D_min, D_min/alpha], normalized so <D> = 1."""

    def __init__(self, alpha=0.45, Nq=48):
        self.alpha = float(alpha)
        self.Nq = int(Nq)
        if abs(self.alpha - 1.0) < 1e-12:
            self.D_min = 1.0
            self.D_max = 1.0
            self.C = 1.0
            self.M1 = 1.0
            self.M2 = 1.0
            self.M3 = 1.0
            self.O1 = 1.0
            self.O2 = 1.0
            self.Delta = 0.0
            self.D = np.array([1.0])
            self.W = np.array([1.0])
        else:
            a = self.alpha
            self.D_min = 0.5 * (1.0 + a)
            self.D_max = self.D_min / a
            self.C = 2.0 * self.D_min**2 / (1.0 - a**2)
            self.M1 = 1.0
            self.M2 = (1.0 + a) * math.log(1.0 / a) / (2.0 * (1.0 - a))
            self.M3 = (1.0 + a) ** 2 / (4.0 * a)
            self.O1 = self.M1 * self.M2 / self.M3
            self.O2 = self.M2**3 / self.M3**2
            self.Delta = math.sqrt(self.M2 - 1.0)
            xq, wq = np.polynomial.legendre.leggauss(self.Nq)
            self.D = 0.5 * (self.D_max - self.D_min) * xq + 0.5 * (self.D_max + self.D_min)
            P_D = self.C * self.D ** (-3)
            self.W = 0.5 * (self.D_max - self.D_min) * wq * P_D
            self.W /= np.sum(self.W)
        self.D12 = 0.5 * (self.D[:, None] + self.D[None, :])
        self.H12 = 2.0 * self.D[:, None] * self.D[None, :] / (self.D[:, None] + self.D[None, :])
        self._s_ex_mod_cache = {}

    def inv_cdf(self, u):
        if abs(self.alpha - 1.0) < 1e-12:
            return np.ones_like(u, dtype=float)
        return self.D_min / np.sqrt(1.0 - np.asarray(u, dtype=float) * (1.0 - self.alpha**2))

    def g_contact(self, phi, eos="BMCSL"):
        """Continuous-polydispersity contact pair-correlation closures:
        'PY-virial' (c3=0.00), 'BMCSL' (c3=0.50), 'PY-comp' (c3=0.75), or
        'modBMCSL' (empirical swap-MC scaling h_mod_bmcsl(phi) * g_BMCSL).
        """
        if eos == "modBMCSL":
            h = h_mod_bmcsl(phi)
            assert h > 0.0, f"modBMCSL factor non-positive at phi={phi}"
            return h * self.g_contact(phi, "BMCSL")
        c3_map = {"PY-virial": 0.0, "BMCSL": 0.5, "PY-comp": 0.75}
        c3 = c3_map[eos] if isinstance(eos, str) else float(eos)
        xi2 = phi * self.M2 / self.M3
        om = 1.0 - phi
        return 1.0 / om + 1.5 * self.H12 * xi2 / om**2 + c3 * (self.H12 * xi2) ** 2 / om**3

    def Z(self, phi, eos="BMCSL"):
        if eos == "modBMCSL":
            return 1.0 + h_mod_bmcsl(phi) * (self.Z(phi, "BMCSL") - 1.0)
        c3_map = {"PY-virial": 0.0, "BMCSL": 0.5, "PY-comp": 0.75}
        c3 = c3_map[eos] if isinstance(eos, str) else float(eos)
        om = 1.0 - phi
        return (
            1.0
            + (phi / om) * (1.0 + 3.0 * self.O1)
            + 3.0 * (phi / om) ** 2 * (self.O1 + self.O2)
            + 4.0 * c3 * (phi / om) ** 3 * self.O2
        )

    def Z_virial_quad(self, phi, eos="BMCSL"):
        g = self.g_contact(phi, eos)
        return 1.0 + 4.0 * phi * float(np.sum((self.W[:, None] * self.W[None, :]) * (self.D12**3 / self.M3) * g))

    def s_ex(self, phi, eos="BMCSL"):
        if eos == "modBMCSL":
            key = round(float(phi), 13)
            if key not in self._s_ex_mod_cache:
                val, _ = integrate.quad(
                    lambda p: -(self.Z(p, "modBMCSL") - 1.0) / p, 0.0, phi, epsabs=1e-13, epsrel=1e-13
                )
                self._s_ex_mod_cache[key] = float(val)
            return self._s_ex_mod_cache[key]
        c3_map = {"PY-virial": 0.0, "BMCSL": 0.5, "PY-comp": 0.75}
        c3 = c3_map[eos] if isinstance(eos, str) else float(eos)
        om = 1.0 - phi
        I1 = -math.log(om)
        I2 = phi / om + math.log(om)
        I3 = -math.log(om) + (-2.0 * phi + 3.0 * phi**2) / (2.0 * om**2)
        return -((1.0 + 3.0 * self.O1) * I1 + 3.0 * (self.O1 + self.O2) * I2 + 4.0 * c3 * self.O2 * I3)

    def s_liq_no_mix(self, phi, eos="BMCSL"):
        rho = 6.0 * phi / (math.pi * self.M3)
        return 1.0 - math.log(rho) + self.s_ex(phi, eos)

    # --- Continuous small-cage 1RSB species-dependent solver ---
    def solve_b_species(self, phi, eos="BMCSL"):
        """Solve (d/2)/b(D) = int P(D') K(D, D'; phi) / sqrt(b(D) + b(D')) dD'."""
        K = (12.0 * phi / self.M3) * (self.D12**2) * self.g_contact(phi, eos)
        Z_val = self.Z(phi, eos)
        b = np.full(len(self.D), 1.0 / (2.0 * (Z_val - 1.0) ** 2))
        for _ in range(200):
            S = np.sqrt(b[:, None] + b[None, :])
            b_new = 1.5 / ((K / S) @ self.W)
            if np.max(np.abs(b_new - b) / b) < 1e-13:
                b = b_new
                break
            b = 0.5 * b + 0.5 * b_new
        S = np.sqrt(b[:, None] + b[None, :])
        z_i = 2.0 * ((K * S) @ self.W)
        z_avg = float(np.sum(self.W * z_i))
        return b, z_i, z_avg

    def Sigma1_sp(self, phi, c_eq, eos="BMCSL"):
        b, _, _ = self.solve_b_species(phi, eos)
        return self.s_liq_no_mix(phi, eos) - 1.5 * float(np.sum(self.W * np.log(2.0 * math.pi * b / c_eq**2)))

    def Sigma0_sp(self, phi, eos="BMCSL"):
        b, _, _ = self.solve_b_species(phi, eos)
        return self.s_liq_no_mix(phi, eos) - 1.5 * float(np.sum(self.W * np.log(4.0 * b / math.e)))

    def s_mix_res_kl(self, phi, c_eq, eos="BMCSL", coeff_D=4.0 / 3.0):
        """Zero-parameter prior-constrained KL intra-basin diameter-permutation entropy:
        q(D'|D) proportional to P(D') exp(-(D'-D)^2 / (2 * coeff_D * A(D))),
        where A(D) = b(D) / c_eq^2 is the equilibrium 1D positional cage variance.
        Returns (s_KL = <D_KL(q||P)>, M_eff = exp(s_KL), active_dof f_D).
        """
        if abs(self.alpha - 1.0) < 1e-12:
            return 0.0, 1.0, 0.0
        b, _, _ = self.solve_b_species(phi, eos)
        sig2 = coeff_D * (b / c_eq**2)
        diff2 = (self.D[None, :] - self.D[:, None]) ** 2
        E = np.exp(-0.5 * diff2 / sig2[:, None])
        Zq = E @ self.W
        q_mat = (E * self.W[None, :]) / Zq[:, None]
        E_quad = np.sum(q_mat * (0.5 * diff2 / sig2[:, None]), axis=1)
        kl_i = -np.log(Zq) - E_quad
        s_kl = float(np.sum(self.W * kl_i))
        f_D = float(np.sum(self.W * (2.0 * E_quad)))
        return s_kl, math.exp(s_kl), f_D


# =============================================================================
# Section 2: Binary benchmark check against Biazzo et al. (PRL 2009, Appendix)
# =============================================================================
def verify_biazzo_binary_benchmark(r_bin=1.4, x_bin=1.0, phi_bin=0.65):
    """Compare continuous small-cage 1RSB solver specialized to 2 discrete species
    against closed-form binary equations in Biazzo et al. (arXiv:0903.5099, Appendix).
    """
    DA, DB = r_bin, 1.0
    xA, xB = x_bin / (1.0 + x_bin), 1.0 / (1.0 + x_bin)
    D_vec = np.array([DA, DB])
    W_vec = np.array([xA, xB])
    M2 = float(np.sum(W_vec * D_vec**2))
    M3 = float(np.sum(W_vec * D_vec**3))
    D12 = 0.5 * (D_vec[:, None] + D_vec[None, :])
    H12 = 2.0 * D_vec[:, None] * D_vec[None, :] / (D_vec[:, None] + D_vec[None, :])
    xi2 = phi_bin * M2 / M3
    om = 1.0 - phi_bin
    g_mat = 1.0 / om + 1.5 * H12 * xi2 / om**2 + 0.5 * (H12 * xi2) ** 2 / om**3
    gAA, gAB, gBB = g_mat[0, 0], g_mat[0, 1], g_mat[1, 1]

    def biazzo_eq(delta):
        return (
            x_bin * (r_bin**2) * gAA
            - math.sqrt(delta) * gBB
            + math.sqrt(2.0) * (1.0 - x_bin * delta) / math.sqrt(1.0 + delta) * ((1.0 + r_bin) / 2.0) ** 2 * gAB
        )

    delta_b = optimize.brentq(biazzo_eq, 0.1, 10.0, xtol=1e-14)
    Gamma_b = 0.5 * x_bin * gAA * (DA**2) + gAB * (((DA + DB) / 2.0) ** 2) / math.sqrt(2.0 * (1.0 + delta_b))
    z_b = np.array(
        [
            [x_bin * (DA**2) * gAA * 3.0 / Gamma_b, (((DA + DB) / 2.0) ** 2) * gAB * math.sqrt((1.0 + delta_b) / 2.0) * 3.0 / Gamma_b],
            [x_bin * (((DA + DB) / 2.0) ** 2) * gAB * math.sqrt((1.0 + delta_b) / 2.0) * 3.0 / Gamma_b, (DB**2) * gBB * math.sqrt(delta_b) * 3.0 / Gamma_b],
        ]
    )

    K_mat = (12.0 * phi_bin / M3) * (D12**2) * g_mat
    b = np.array([1e-3, 1e-3])
    for _ in range(200):
        S = np.sqrt(b[:, None] + b[None, :])
        b_new = 1.5 / ((K_mat / S) @ W_vec)
        if np.max(np.abs(b_new - b) / b) < 1e-14:
            b = b_new
            break
        b = 0.5 * b + 0.5 * b_new
    delta_ours = float(b[1] / b[0])
    S = np.sqrt(b[:, None] + b[None, :])
    z_ours = 2.0 * K_mat * S * W_vec[None, :]
    z_avg = float(np.sum(W_vec[:, None] * z_ours))
    max_z_err = float(np.max(np.abs(z_b - z_ours)))
    return delta_b, abs(delta_b - delta_ours), max_z_err, z_avg


# =============================================================================
# Section 3: Mixing-entropy-free 3D continuous Franz-Parisi state following
# =============================================================================
def solve_FP_jamming(model, phi_eq, a_star, ja_min, eos="BMCSL"):
    """Solve scalar, equal-cage, and full 2*Nq species-dependent 1RSB Franz-Parisi jamming equations."""
    d = 3.0
    K = (12.0 * phi_eq / model.M3) * (model.D12**2) * model.g_contact(phi_eq, eos)
    W = model.W
    D12 = model.D12
    Nq = len(W)
    Z_eq = model.Z(phi_eq, eos)

    # (a) Scalar equal-cage closed form
    eta_sc = 1.0 / ((Z_eq - 1.0) * ja_min)
    phi_j_sc = phi_eq / (1.0 - eta_sc) ** 3

    # (b) Species-weighted equal-cage (Ac, eta)
    def res_eqc(v):
        Ac, eta = math.exp(v[0]), math.exp(v[1])
        sc = math.sqrt(2.0 * Ac)
        u = eta * D12 / sc
        r1 = d * Ac - 0.5 * sc**3 * float(np.sum((W[:, None] * W[None, :]) * K * J_fp(u)))
        r2 = d - sc * float(np.sum((W[:, None] * W[None, :]) * K * K_fp(u)))
        return [r1, r2]

    sc0 = 1.0 / ((Z_eq - 1.0) * K_fp(a_star))
    sol_eqc = optimize.root(res_eqc, [math.log(0.5 * sc0**2), math.log(eta_sc)], tol=1e-13)
    assert sol_eqc.success
    Ac_eqc, eta_eqc = math.exp(sol_eqc.x[0]), math.exp(sol_eqc.x[1])
    phi_j_eqc = phi_eq / (1.0 - eta_eqc) ** 3

    if Nq == 1:
        return phi_j_sc, phi_j_eqc, phi_j_eqc, np.array([6.0]), 6.0

    # (c) Full 2*Nq species-dependent coupled integral equations
    def res_sp(v):
        Ac = np.exp(v[:Nq])
        a = np.ones(Nq)
        a[1:] = np.exp(v[Nq : 2 * Nq - 1])
        eta = math.exp(v[2 * Nq - 1])
        sc = np.sqrt(Ac[:, None] + Ac[None, :])
        asum = a[:, None] + a[None, :]
        u = eta * D12 / sc
        r_a = 0.5 * d - a * ((K * sc * K_fp(u) / asum) @ W)
        r_Ac = 0.5 * d - (a**2 / Ac) * ((K * (sc**3) * J_fp(u) / (asum**2)) @ W)
        return np.concatenate([r_a, r_Ac])

    v0 = np.concatenate([np.full(Nq, math.log(Ac_eqc)), np.zeros(Nq - 1), [math.log(eta_eqc)]])
    sol_sp = optimize.root(res_sp, v0, method="hybr", tol=1e-12)
    assert sol_sp.success
    Ac_sp = np.exp(sol_sp.x[:Nq])
    eta_sp = math.exp(sol_sp.x[2 * Nq - 1])
    phi_j_sp = phi_eq / (1.0 - eta_sp) ** 3
    sc = np.sqrt(Ac_sp[:, None] + Ac_sp[None, :])
    u = eta_sp * D12 / sc
    z_i = 2.0 * ((K * sc * K_fp(u)) @ W)
    z_avg = float(np.sum(W * z_i))
    return phi_j_sc, phi_j_eqc, phi_j_sp, z_i, z_avg


def solve_finite_pressure_FP_EOS(phi_eq, Z_eq, c_eq, ja_min):
    """Solve finite-pressure scalar 3D 1RSB Franz-Parisi glass EOS Z_glass(phi; phi_eq)
    from phi_eq to jamming, checking pressure continuity and the Salsburg-Wood tangent
    inequality numerically within this approximate glass EOS.
    """
    xgl, wgl = np.polynomial.legendre.leggauss(64)

    def fp_ints(Dg, Dc, eta):
        sg, sc = math.sqrt(Dg), math.sqrt(Dc)
        pts = np.unique(np.sort([min(-10.0 * sc, eta - 10.0 * sg), 0.0, eta, max(10.0 * sc, eta + 10.0 * sg)]))
        h_all, w_all = [], []
        for a, b in zip(pts[:-1], pts[1:]):
            if b - a > 1e-14:
                h_all.append(0.5 * (b - a) * xgl + 0.5 * (a + b))
                w_all.append(0.5 * (b - a) * wgl)
        h = np.concatenate(h_all)
        w = np.concatenate(w_all)
        Pc = Phi(h / sc)
        zg = (h - eta) / sg
        f = inv_mills(zg)
        psi = f * (zg + f)
        return (
            float(np.sum(w * Pc * psi)),
            float(np.sum(w * Pc * zg * f)),
            float(np.sum(w * Pc * f)),
            float(np.sum(w * Pc * psi * psi)),
        )

    eta_j = 1.0 / ((Z_eq - 1.0) * ja_min)
    phi_j = phi_eq / (1.0 - eta_j) ** 3
    fracs = np.concatenate([np.linspace(0.0, 0.90, 19), np.array([0.93, 0.96, 0.98, 0.99, 0.995, 0.998])])
    etas = fracs * eta_j
    phis = phi_eq / (1.0 - etas) ** 3
    Zgs, R_ans = [], []
    guess = [math.log((1.0 / ((Z_eq - 1.0) * c_eq)) ** 2)] * 2
    for eta in etas:
        def res(v):
            Dg, Dc = math.exp(v[0]), math.exp(v[1])
            ip, izf, _, _ = fp_ints(Dg, Dc, eta)
            return [1.0 - (Z_eq - 1.0) * ip, 1.0 - Dc / Dg - (Z_eq - 1.0) * izf]

        sol = optimize.root(res, guess, tol=1e-12)
        assert sol.success
        guess = sol.x
        Dg, Dc = math.exp(sol.x[0]), math.exp(sol.x[1])
        _, _, int_f, int_psi2 = fp_ints(Dg, Dc, eta)
        Zg = 1.0 + (Z_eq - 1.0) * (1.0 - eta) * int_f / math.sqrt(Dg)
        Zgs.append(Zg)
        R_ans.append((Z_eq - 1.0) * int_psi2)
    Zgs = np.array(Zgs)
    R_ans = np.array(R_ans)
    d_eff_curve = Zgs * (1.0 - phis / phi_j)
    invZ = 1.0 / Zgs
    tan_line = (1.0 - phis / phi_j) / 3.0
    d1 = np.diff(invZ) / np.diff(phis)
    d2 = np.diff(d1) / (0.5 * (phis[2:] - phis[:-2]))
    return phi_j, phis, Zgs, d_eff_curve, invZ - tan_line, d2, R_ans


# =============================================================================
# Section 4: Side remark on unrestricted model (AlB2 / FCC bulk geometry & simplex)
# =============================================================================
def phi_alb2_vec(gam):
    gam = np.asarray(gam, dtype=float)
    a0 = np.maximum(1.0, np.sqrt(3.0) * gam)
    R = (1.0 + gam) ** 2
    inactive = (a0**2 / 3.0 + 0.25) >= (R / 4.0)
    c_a0 = np.sqrt(np.maximum(0.0, R - (4.0 / 3.0) * a0**2))
    a_max = np.sqrt(np.maximum(0.0, 0.75 * (R - 1.0)))
    Vmin = (np.sqrt(3.0) / 2.0) * np.where(inactive, a0**2, np.minimum(a0**2 * c_a0, a_max**2))
    return (math.pi / 6.0) * (1.0 + 2.0 * gam**3) / Vmin


def verify_periodic_cell_all_pairs(fracs, diams, H):
    """Exact verification of ALL N*(N-1)/2 pairs across all 27 periodic image shifts in one box H."""
    df = fracs[:, None, :] - fracs[None, :, :]
    df -= np.round(df)
    shifts = np.array(
        [[sx, sy, sz] for sx in (-1, 0, 1) for sy in (-1, 0, 1) for sz in (-1, 0, 1)], dtype=float
    )
    min_r2 = np.full((len(diams), len(diams)), np.inf)
    for sh in shifts:
        cart = (df + sh[None, None, :]) @ H.T
        min_r2 = np.minimum(min_r2, np.einsum("ijk,ijk->ij", cart, cart))
    np.fill_diagonal(min_r2, np.inf)
    Dsum = 0.5 * (diams[:, None] + diams[None, :])
    min_ratio = float(np.sqrt(np.min(min_r2 / Dsum**2)))
    V_box = abs(float(np.linalg.det(H)))
    V_sph = (math.pi / 6.0) * float(np.sum(diams**3))
    return min_ratio, V_sph / V_box


def build_alb2_3x3x3_cell(DL, DS):
    """Single periodic 3x3x3 AlB2 supercell (N=81 spheres) in 60-degree hexagonal basis."""
    gam = DS / DL
    a0 = max(1.0, math.sqrt(3.0) * gam)
    R = (1.0 + gam) ** 2
    if a0**2 / 3.0 + 0.25 >= R / 4.0:
        a, c = a0 * DL, 1.0 * DL
    else:
        c_a0 = math.sqrt(R - (4.0 / 3.0) * a0**2)
        a_max = math.sqrt(0.75 * (R - 1.0))
        if a0**2 * c_a0 <= a_max**2:
            a, c = a0 * DL, c_a0 * DL
        else:
            a, c = a_max * DL, 1.0 * DL
    H = np.array([[3.0 * a, 1.5 * a, 0.0], [0.0, 1.5 * math.sqrt(3.0) * a, 0.0], [0.0, 0.0, 3.0 * c]])
    fracs, diams = [], []
    for ix in range(3):
        for iy in range(3):
            for iz in range(3):
                fracs.append([ix / 3.0, iy / 3.0, iz / 3.0])
                diams.append(DL)
                fracs.append([(ix + 1.0 / 3.0) / 3.0, (iy + 1.0 / 3.0) / 3.0, (iz + 0.5) / 3.0])
                diams.append(DS)
                fracs.append([(ix + 2.0 / 3.0) / 3.0, (iy + 2.0 / 3.0) / 3.0, (iz + 0.5) / 3.0])
                diams.append(DS)
    return verify_periodic_cell_all_pairs(np.array(fracs), np.array(diams), H)


def build_fcc_3x3x3_cell(D=1.0):
    """Single periodic 3x3x3 FCC supercell (N=108 spheres)."""
    a = math.sqrt(2.0) * D
    H = np.diag([3.0 * a, 3.0 * a, 3.0 * a])
    basis = [[0.0, 0.0, 0.0], [0.5, 0.5, 0.0], [0.5, 0.0, 0.5], [0.0, 0.5, 0.5]]
    fracs = [
        [(ix + bx) / 3.0, (iy + by) / 3.0, (iz + bz) / 3.0]
        for ix in range(3)
        for iy in range(3)
        for iz in range(3)
        for (bx, by, bz) in basis
    ]
    diams = np.full(len(fracs), float(D))
    return verify_periodic_cell_all_pairs(np.array(fracs), diams, H)


def four_sphere_simplex_density(radii):
    """Local packing fraction of 4 mutually tangent spheres inside the tetrahedron of their centers
    (van Oosterom-Strackee solid angle formula).
    """
    r = np.asarray(radii, dtype=float)
    d01, d02, d03 = r[0] + r[1], r[0] + r[2], r[0] + r[3]
    d12, d13, d23 = r[1] + r[2], r[1] + r[3], r[2] + r[3]
    p0 = np.array([0.0, 0.0, 0.0])
    p1 = np.array([d01, 0.0, 0.0])
    x2 = (d01**2 + d02**2 - d12**2) / (2.0 * d01)
    y2 = math.sqrt(max(0.0, d02**2 - x2**2))
    p2 = np.array([x2, y2, 0.0])
    x3 = (d01**2 + d03**2 - d13**2) / (2.0 * d01)
    y3 = (d02**2 + d03**2 - d23**2 - 2.0 * x2 * x3) / (2.0 * y2)
    z3 = math.sqrt(max(0.0, d03**2 - x3**2 - y3**2))
    p3 = np.array([x3, y3, z3])
    pts = [p0, p1, p2, p3]
    V_tet = abs(float(np.dot(p1, np.cross(p2, p3)))) / 6.0
    V_in = 0.0
    for i in range(4):
        vecs = [pts[j] - pts[i] for j in range(4) if j != i]
        a, b, c = [v / np.linalg.norm(v) for v in vecs]
        num = abs(float(np.dot(a, np.cross(b, c))))
        den = 1.0 + float(np.dot(a, b) + np.dot(b, c) + np.dot(c, a))
        omega = 2.0 * math.atan2(num, den)
        V_in += (omega / 3.0) * (r[i] ** 3)
    return V_in / V_tet


# =============================================================================
# Section 5: Direct pure-numpy/scipy 3D Swap-MC EOS & isotropic jamming check
# =============================================================================
def harmonic_min_lbfgs(pos, D, L, maxiter=3000, gtol=1e-12):
    N = len(D)
    invL = 1.0 / L
    Dsum = 0.5 * (D[:, None] + D[None, :])
    invDsum = 1.0 / Dsum
    Dsum2 = Dsum * Dsum

    def fun_jac(x):
        p = x.reshape(N, 3)
        diff = p[:, None, :] - p[None, :, :]
        diff -= L * np.round(diff * invL)
        r2 = np.einsum("ijk,ijk->ij", diff, diff)
        np.fill_diagonal(r2, 1e30)
        mask = r2 < Dsum2
        if not np.any(mask):
            return 0.0, np.zeros_like(x)
        r = np.sqrt(np.where(mask, r2, 1.0))
        ov = np.where(mask, 1.0 - r * invDsum, 0.0)
        U = 0.25 * np.sum(ov * ov)
        coeff = np.where(mask, -ov * invDsum / r, 0.0)
        grad = np.einsum("ij,ijk->ik", coeff, diff)
        return float(U), grad.ravel()

    res = optimize.minimize(
        fun_jac,
        pos.ravel(),
        method="L-BFGS-B",
        jac=True,
        options={"ftol": 0.0, "gtol": gtol, "maxiter": maxiter, "maxcor": 20},
    )
    return (res.x.reshape(N, 3) % L), float(res.fun)


def swap_mc_3d(pos, D, L, n_sweeps, step, p_swap, rng):
    N = len(D)
    invL = 1.0 / L
    for _ in range(n_sweeps):
        is_swap = rng.random(N) < p_swap
        idx_i = rng.integers(0, N, size=N)
        idx_j = rng.integers(0, N, size=N)
        dr = rng.uniform(-step, step, size=(N, 3))
        for m in range(N):
            i = idx_i[m]
            if is_swap[m]:
                j = idx_j[m]
                if i == j or abs(D[i] - D[j]) > 0.25:
                    continue
                Di, Dj = D[i], D[j]
                dx = pos - pos[i]
                dx -= L * np.round(dx * invL)
                r2 = dx[:, 0] ** 2 + dx[:, 1] ** 2 + dx[:, 2] ** 2
                r2[i] = 1e30
                Ds = 0.5 * (D + Dj)
                Ds[j] = 0.5 * (Di + Dj)
                if np.any(r2 < Ds * Ds):
                    continue
                dx = pos - pos[j]
                dx -= L * np.round(dx * invL)
                r2 = dx[:, 0] ** 2 + dx[:, 1] ** 2 + dx[:, 2] ** 2
                r2[j] = 1e30
                Ds = 0.5 * (D + Di)
                Ds[i] = 0.5 * (Di + Dj)
                if np.any(r2 < Ds * Ds):
                    continue
                D[i], D[j] = Dj, Di
            else:
                np_i = (pos[i] + dr[m]) % L
                dx = pos - np_i
                dx -= L * np.round(dx * invL)
                r2 = dx[:, 0] ** 2 + dx[:, 1] ** 2 + dx[:, 2] ** 2
                r2[i] = 1e30
                Ds = 0.5 * (D + D[i])
                if not np.any(r2 < Ds * Ds):
                    pos[i] = np_i


def measure_Z_gap(pos, D, L, eps=0.015):
    N = len(D)
    df = pos[:, None, :] - pos[None, :, :]
    df -= L * np.round(df / L)
    dist = np.sqrt(np.einsum("ijk,ijk->ij", df, df))
    Ds = 0.5 * (D[:, None] + D[None, :])
    iu = np.triu_indices(N, 1)
    rat = dist[iu] / Ds[iu]
    assert np.min(rat) >= 1.0 - 1e-12
    v1 = ((1.0 + eps) ** 3 - 1.0) / 3.0
    v2 = ((1.0 + 2.0 * eps) ** 3 - (1.0 + eps) ** 3) / 3.0
    c1 = np.sum((rat >= 1.0) & (rat < 1.0 + eps))
    c2 = np.sum((rat >= 1.0 + eps) & (rat < 1.0 + 2.0 * eps))
    Z1 = 1.0 + c1 / (3.0 * N * v1)
    Z2 = 1.0 + c2 / (3.0 * N * v2)
    return 1.5 * Z1 - 0.5 * Z2


def jam_3d_config(pos0, D0, phi0):
    N = len(D0)
    V_sph = (math.pi / 6.0) * float(np.sum(D0**3))
    phi_lo, pos_lo = phi0, pos0.copy()
    while True:
        step_phi = 0.040 if phi_lo < 0.56 else 0.015
        phi_try = phi_lo + step_phi
        L_try = (V_sph / phi_try) ** (1.0 / 3.0)
        pos_try = pos_lo * (L_try / (V_sph / phi_lo) ** (1.0 / 3.0))
        pos_min, U = harmonic_min_lbfgs(pos_try, D0, L_try)
        if U / N > 1e-8:
            phi_hi, pos_hi = phi_try, pos_min
            break
        phi_lo, pos_lo = phi_try, pos_min
    for _ in range(10):
        phi_mid = 0.5 * (phi_lo + phi_hi)
        L_mid = (V_sph / phi_mid) ** (1.0 / 3.0)
        pos_init = pos_hi * (L_mid / (V_sph / phi_hi) ** (1.0 / 3.0))
        pos_min, U = harmonic_min_lbfgs(pos_init, D0, L_mid)
        if U / N > 1e-12:
            phi_hi, pos_hi = phi_mid, pos_min
        else:
            phi_lo, pos_lo = phi_mid, pos_min
    L_hi = (V_sph / phi_hi) ** (1.0 / 3.0)
    df = pos_hi[:, None, :] - pos_hi[None, :, :]
    df -= L_hi * np.round(df / L_hi)
    dist = np.sqrt(np.einsum("ijk,ijk->ij", df, df))
    np.fill_diagonal(dist, 1e30)
    Ds = 0.5 * (D0[:, None] + D0[None, :])
    adj = dist < Ds
    active = np.ones(N, dtype=bool)
    while True:
        deg = np.sum(adj[np.ix_(active, active)], axis=1)
        bad = deg < 4
        if not np.any(bad):
            break
        active[np.where(active)[0][bad]] = False
    z_all = np.sum(adj, axis=1)
    N_nr = int(np.sum(active))
    z_nr = float(np.mean(np.sum(adj[np.ix_(active, active)], axis=1)))
    return 0.5 * (phi_lo + phi_hi), z_nr, 6.0 - 4.0 / N_nr, 1.0 - N_nr / N, z_all, active


# =============================================================================
# Main verification driver
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-004645 VERIFICATION: 3D Hard Spheres, P(D) ~ D^{-3} on [D_min, D_min/0.45]")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # [1] Moments & Continuous EOS Hierarchy vs Published Swap-MC EOS
    # -------------------------------------------------------------------------
    model = PolydisperseHSModel(alpha=0.45, Nq=48)
    model_4492 = PolydisperseHSModel(alpha=0.4492, Nq=48)
    mono = PolydisperseHSModel(alpha=1.0, Nq=1)
    phi_fcc = math.pi / (3.0 * math.sqrt(2.0))

    print("\n[1] Model Moments & Continuous Liquid EOS Closures (alpha = 0.45, <D> = 1)")
    print(f"  D_min = {model.D_min:.10f}, D_max = {model.D_max:.10f} (exact 29/18)")
    print(f"  <D^2> = {model.M2:.10f}, polydispersity Delta = {model.Delta:.10f} (alpha=0.4492 -> {model_4492.Delta:.6f})")
    print(f"  <D^3> = {model.M3:.10f} (exact 841/720)")
    print(f"  BMCSL ratios: O1 = {model.O1:.10f}, O2 = {model.O2:.10f}")
    assert abs(model.D_min - 0.725) < 1e-15
    assert abs(model.D_max - 29.0 / 18.0) < 1e-15
    assert abs(model.M3 - 841.0 / 720.0) < 1e-15

    for label, eos in [("PY-virial (c3=0.00)", "PY-virial"), ("modBMCSL (emp fit)", "modBMCSL"), ("BMCSL     (c3=0.50)", "BMCSL"), ("PY-comp   (c3=0.75)", "PY-comp")]:
        Z_cl = model.Z(0.655, eos)
        Z_q = model.Z_virial_quad(0.655, eos)
        s_cl = model.s_ex(0.655, eos)
        s_num, _ = integrate.quad(lambda p: -(model.Z(p, eos) - 1.0) / p, 0.0, 0.655, epsabs=1e-13, epsrel=1e-13)
        assert abs(Z_cl - Z_q) < 1e-12
        assert abs(s_cl - s_num) < 1e-12
        print(
            f"  {label}: Z(0.643)={model.Z(0.643,eos):.4f}, Z(0.655)={Z_cl:.4f}, Z(0.680)={model.Z(0.680,eos):.4f}, |Z_cl-Z_q|={abs(Z_cl-Z_q):.1e}, |s_cl-s_num|={abs(s_cl-s_num):.1e}"
        )

    # Check against Berthier et al. (PNAS 2017, arXiv:1704.08257, Table S2, N=1000)
    tab_S2 = [(0.598, 23.7), (0.602, 24.6), (0.609, 25.8), (0.619, 28.3), (0.630, 30.7), (0.635, 32.0), (0.643, 34.0), (0.655, 37.6)]
    max_mod_err = max(abs(model.Z(p, "modBMCSL") - z) for p, z in tab_S2)
    max_bm_err = max(abs(model.Z(p, "BMCSL") - z) for p, z in tab_S2)
    assert max_mod_err < 0.45
    assert all(z < model.Z(p, "BMCSL") for p, z in tab_S2 if p >= 0.630)
    print(f"  vs BCCNOY17 Table S2 (N=1000, phi in [0.598, 0.655]): max|Z_modBMCSL - Z_sim| = {max_mod_err:.2f}, max|Z_BMCSL - Z_sim| = {max_bm_err:.2f} (Z_sim < Z_BMCSL for phi >= 0.630)")

    # -------------------------------------------------------------------------
    # [2] Universal 1RSB Constants, Monodisperse & Binary Benchmarks
    # -------------------------------------------------------------------------
    xgl128, wgl128 = np.polynomial.legendre.leggauss(128)
    z_grid = 20.0 * xgl128
    w_grid = 20.0 * wgl128
    c_eq = float(np.sum(w_grid * phi_pdf(z_grid) * inv_mills(z_grid)))
    c_eq_ibp = -float(np.sum(w_grid * Phi(z_grid) * special.log_ndtr(z_grid)))
    assert abs(c_eq - c_eq_ibp) < 1e-13
    a_star = optimize.brentq(lambda a: J_fp(a) - K_fp(a), 0.1, 2.0, xtol=1e-14)
    ja_min = float(J_fp(a_star) / a_star)
    d_eff_FP = 3.0 / ja_min
    Delta_Sigma = 1.5 * (math.log(math.pi / 2.0) + 1.0 - 2.0 * math.log(c_eq))

    phi_K_mono = optimize.brentq(lambda p: mono.Sigma1_sp(p, c_eq, "BMCSL"), 0.5, 0.75, xtol=1e-12)
    phi_GCP_mono = optimize.brentq(lambda p: mono.Sigma0_sp(p, "BMCSL"), 0.5, 0.75, xtol=1e-12)
    assert abs(phi_K_mono - 0.61761704) < 1e-6
    assert abs(phi_GCP_mono - 0.68365796) < 1e-6

    delta_bin, delta_bin_err, z_bin_err, z_bin_avg = verify_biazzo_binary_benchmark()
    assert delta_bin_err < 1e-13 and z_bin_err < 1e-13 and abs(z_bin_avg - 6.0) < 1e-13

    print("\n[2] Universal 1RSB Constants, Monodisperse & Binary Benchmarks")
    print(f"  c_eq = int phi^2/Phi = -int Phi ln Phi = {c_eq:.12f} (IBP diff={abs(c_eq-c_eq_ibp):.1e})")
    print(f"  a* (unique root J(a)=K(a))             = {a_star:.12f}")
    print(f"  min_{{a>0}} [J(a)/a]                    = {ja_min:.12f}")
    print(f"  d_eff^(1RSB-FP) = 3 / min[J(a)/a]      = {d_eff_FP:.12f}")
    print(f"  Universal shift Sigma_0 - Sigma_1      = {Delta_Sigma:.12f}")
    print(f"  Monodisperse CS recovery (PZ10): phi_K = {phi_K_mono:.8f}, phi_GCP = {phi_GCP_mono:.8f}")
    print(f"  Binary r=1.4, x=1 recovery (BCPZ09): delta = {delta_bin:.10f} (diff={delta_bin_err:.1e}), max|dz|={z_bin_err:.1e}, <z>={z_bin_avg:.12f}")

    # -------------------------------------------------------------------------
    # [3] Continuous-Polydispersity Small-Cage 1RSB & KL Mixing Regularization
    # -------------------------------------------------------------------------
    print("\n[3] Continuous-Polydispersity Small-Cage 1RSB & KL Mixing Regularization")
    b70, z70, zavg70 = model.solve_b_species(0.70, "BMCSL")
    diff_bm = model.Sigma0_sp(0.65, "BMCSL") - model.Sigma1_sp(0.65, c_eq, "BMCSL")
    diff_mod = model.Sigma0_sp(0.65, "modBMCSL") - model.Sigma1_sp(0.65, c_eq, "modBMCSL")
    assert abs(zavg70 - 6.0) < 1e-11
    assert abs(diff_bm - Delta_Sigma) < 1e-11
    assert abs(diff_mod - Delta_Sigma) < 1e-11
    print(f"  BMCSL species profile at phi=0.70: <z> = {zavg70:.12f}, z(D_min)={z70[0]:.4f}, z(D_max)={z70[-1]:.4f}, sqrt(b_min/b_max)={math.sqrt(b70[0]/b70[-1]):.4f}")
    print(f"  Polydispersity-invariant shift check: BMCSL diff={abs(diff_bm-Delta_Sigma):.1e}, modBMCSL diff={abs(diff_mod-Delta_Sigma):.1e}")

    phi_K_table = {}
    for eos, hi_kl in [("modBMCSL", 0.74), ("BMCSL", 0.80), ("PY-comp", 0.80), ("PY-virial", 0.82)]:
        hi0 = 0.73 if eos == "modBMCSL" else 0.82
        pK0 = optimize.brentq(lambda p: model.Sigma1_sp(p, c_eq, eos), 0.55, hi0, xtol=1e-11)
        pGCP0 = optimize.brentq(lambda p: model.Sigma0_sp(p, eos), 0.55, 0.76 if eos == "modBMCSL" else 0.85, xtol=1e-11)
        pK_4 = optimize.brentq(lambda p: model.Sigma1_sp(p, c_eq, eos) + model.s_mix_res_kl(p, c_eq, eos, 4.0)[0], 0.55, hi_kl, xtol=1e-11)
        pK_43 = optimize.brentq(lambda p: model.Sigma1_sp(p, c_eq, eos) + model.s_mix_res_kl(p, c_eq, eos, 4.0 / 3.0)[0], 0.55, hi_kl, xtol=1e-11)
        _, M_d_4, _ = model.s_mix_res_kl(0.594, c_eq, eos, 4.0)
        _, M_K_4, _ = model.s_mix_res_kl(pK_4, c_eq, eos, 4.0)
        _, M_d_43, _ = model.s_mix_res_kl(0.594, c_eq, eos, 4.0 / 3.0)
        _, M_K_43, _ = model.s_mix_res_kl(pK_43, c_eq, eos, 4.0 / 3.0)
        phi_K_table[eos] = (pK0, pGCP0, pK_4, pK_43)
        print(
            f"  {eos:9s}: naive phi_K^(0)={pK0:.6f}, phi_GCP^(0)={pGCP0:.6f} | KL(4A) phi_K={pK_4:.6f} (M_d={M_d_4:.2f}, M_K={M_K_4:.2f}) | KL(4A/3) phi_K={pK_43:.6f} (M_d={M_d_43:.2f}, M_K={M_K_43:.2f})"
        )

    assert phi_K_table["modBMCSL"][0] < 0.655
    assert phi_K_table["BMCSL"][0] < 0.655
    assert phi_K_table["PY-comp"][0] < 0.655

    # Published Z_K mappings under modBMCSL and BMCSL
    phiK_OPB18_mod = optimize.brentq(lambda p: model.Z(p, "modBMCSL") - 41.45, 0.60, 0.72, xtol=1e-12)
    phiK_BCC17_mod = optimize.brentq(lambda p: model.Z(p, "modBMCSL") - 45.0, 0.60, 0.72, xtol=1e-12)
    print(f"  Published Z_K -> phi_K (modBMCSL): OPB18 (Z_K=41.45) -> {phiK_OPB18_mod:.5f}; BCCNOY17 (Z_K=45.0) -> {phiK_BCC17_mod:.5f}")

    # -------------------------------------------------------------------------
    # [4] Mixing-Entropy-Free 3D Franz-Parisi J-Line & Model-Dependent Estimates
    # -------------------------------------------------------------------------
    print("\n[4] Model-Dependent 3D Franz-Parisi J-Line, Iso-Complexity & Free-Volume Estimates")
    for eos in ["modBMCSL", "BMCSL", "PY-comp"]:
        _, _, pK_4, pK_43 = phi_K_table[eos]
        print(f"  --- {eos} ---")
        rows = [
            ("BCJPSZ16=0.598", 0.598, "sim 0.670(1)"),
            ("BCJPSZ16=0.609", 0.609, "sim 0.672(1)"),
            ("BCJPSZ16=0.619", 0.619, "sim 0.677(1)"),
            ("BCJPSZ16=0.630", 0.630, "sim 0.682(1)"),
            ("OBC17_FSS=.635", 0.635, "FSS 0.68548(2)"),
            ("JY21_FSS=0.643", 0.643, "FSS 0.690(1)"),
            ("max_sim=0.655", 0.655, "sim 0.697(1)/0.695"),
        ]
        if eos == "modBMCSL":
            rows.append(("OPB18_ZK=41.45", phiK_OPB18_mod, "OPB18 extrap"))
        rows.extend(
            [
                ("BCC17_phiK=.68", 0.680, "BCCNOY17 extrap"),
                ("KL4_phiK", pK_4, "KL(4A) self-cons"),
                ("KL43_phiK", pK_43, "KL(4A/3) self-cons"),
            ]
        )
        hi_iso = 0.76 if eos == "modBMCSL" else 0.90
        fp_sp_by_phi = {}
        for tag, p_eq, note in rows:
            fj_sc, fj_eqc, fj_sp, zi_fp, zavg_fp = solve_FP_jamming(model, p_eq, a_star, ja_min, eos)
            assert abs(zavg_fp - 6.0) < 1e-10
            s1_eq = model.Sigma1_sp(p_eq, c_eq, eos)
            fj_iso = optimize.brentq(lambda p: model.Sigma0_sp(p, eos) - s1_eq, p_eq, hi_iso, xtol=1e-11)
            Z_eq = model.Z(p_eq, eos)
            fj_fv10 = p_eq / (1.0 - 2.70 / Z_eq)
            fj_fv5 = p_eq / (1.0 - 2.85 / Z_eq)
            fj_fv0 = p_eq / (1.0 - 3.0 / Z_eq)
            assert fj_sp < fj_eqc < fj_sc < fj_fv0
            fp_sp_by_phi[tag] = fj_sp
            print(
                f"    {tag:14s} ({p_eq:.5f}, Z={Z_eq:5.2f}): FP_sp={fj_sp:.5f} | FP_eqc={fj_eqc:.5f} | Iso={fj_iso:.5f} | FV(0.10)={fj_fv10:.5f} | FV(0.05)={fj_fv5:.5f} | FV(0)={fj_fv0:.5f} | {note}"
            )
            if eos in ("modBMCSL", "BMCSL") and tag == "BCC17_phiK=.68":
                print(f"      [Species FP z(D) at phi_eq=0.680 ({eos}): z(D_min)={zi_fp[0]:.4f}, z(D_max)={zi_fp[-1]:.4f}, <z>={zavg_fp:.6f}]")
        if eos == "modBMCSL":
            slope_fp = (fp_sp_by_phi["max_sim=0.655"] - fp_sp_by_phi["BCJPSZ16=0.609"]) / (0.655 - 0.609)
            slope_sim = (0.697 - 0.672) / (0.655 - 0.609)
            print(f"    [Slope check on [0.609, 0.655]: d(phi_j)/d(phi_eq) 1RSB FP_sp = {slope_fp:.3f} vs BCJPSZ16 sim = {slope_sim:.3f}, JY21 fit = 0.510]")

    print(
        f"  Empirical linear J-line extrapolation (JY21: 0.51*phi_eq + 0.36): at 0.66879 -> {0.51*phiK_OPB18_mod+0.36:.5f}, at 0.680 -> {0.51*0.680+0.36:.5f}, at 0.69139 -> {0.51*phi_K_table['modBMCSL'][3]+0.36:.5f}"
    )

    # -------------------------------------------------------------------------
    # [5] Finite-Pressure Scalar 1RSB Glass EOS & Numerical Tangent Check
    # -------------------------------------------------------------------------
    print("\n[5] Finite-Pressure Scalar 1RSB Glass EOS & Numerical SW Tangent Check")
    for eos in ["modBMCSL", "BMCSL"]:
        for p_eq in [0.598, 0.643, 0.655, 0.680]:
            Z_eq = model.Z(p_eq, eos)
            phi_j, phis, Zgs, d_eff_c, tan_gap, d2_invZ, R_ans = solve_finite_pressure_FP_EOS(p_eq, Z_eq, c_eq, ja_min)
            assert abs(Zgs[0] - Z_eq) < 1e-10
            assert np.all(tan_gap > 0.0)
            assert np.all(np.diff(d_eff_c) > 0.0)
            assert np.all(R_ans < 1.0) and abs(R_ans[0] - 0.5) < 1e-10
            assert np.min(d2_invZ) < 0.0 and np.max(d2_invZ) > 30.0
            print(
                f"  {eos:8s} phi_eq={p_eq:.3f} -> phi_j={phi_j:.6f}: Z_g(0)={Zgs[0]:.4f}==Z_eq, d_eff: {d_eff_c[0]:.4f}->{d_eff_c[-1]:.4f}, min(1/Z-tan)={np.min(tan_gap):.2e}>0, R_an: {R_ans[0]:.4f}->{R_ans[-1]:.4f}<1"
            )

    # -------------------------------------------------------------------------
    # [6] Side Remark on Unrestricted Equilibrium Model: Crystal Geometry & Simplex
    # -------------------------------------------------------------------------
    print("\n[6] Side Remark (Unrestricted Model): AlB2/FCC Bulk Geometry & Local Simplex Ceiling")
    gamma_star = math.sqrt(7.0 / 3.0) - 1.0
    phi_alb2_star = math.pi * (1.0 + 2.0 * gamma_star**3) / (3.0 * math.sqrt(3.0))
    g_low = optimize.brentq(lambda g: float(phi_alb2_vec(g)) - phi_fcc, 0.45, gamma_star, xtol=1e-12)
    g_high = optimize.brentq(lambda g: float(phi_alb2_vec(g)) - phi_fcc, gamma_star, 0.70, xtol=1e-12)
    stoich_ratio = gamma_star ** (-2)

    min_r_alb2, phi_alb2_cert = build_alb2_3x3x3_cell(1.0, gamma_star)
    min_r_fcc, phi_fcc_cert = build_fcc_3x3x3_cell(1.0)
    assert abs(min_r_alb2 - 1.0) < 1e-13 and abs(phi_alb2_cert - phi_alb2_star) < 1e-13
    assert abs(min_r_fcc - 1.0) < 1e-13 and abs(phi_fcc_cert - phi_fcc) < 1e-13
    assert phi_alb2_star > phi_fcc and stoich_ratio > 2.0

    # Continuum thermodynamic-limit (N -> infinity) co-monotone fixed-P(D) AlB2 + FCC coexistence
    xs200, ws200 = np.polynomial.legendre.leggauss(200)

    def eval_coex(f_L):
        ts = 0.5 * f_L * (xs200 + 1.0)
        wts = 0.5 * f_L * ws200
        DL = model.inv_cdf((1.0 - f_L) + ts)
        DS = model.inv_cdf(2.0 * ts)
        gam = DS / DL
        phi_loc = phi_alb2_vec(gam)
        dV_sph = (math.pi / 6.0) * (DL**3 + 2.0 * DS**3)
        V_sph_alb2 = float(np.sum(wts * dV_sph))
        V_box_alb2 = float(np.sum(wts * dV_sph / phi_loc))
        V_sph_tot = (math.pi / 6.0) * model.M3
        V_box_rem = (V_sph_tot - V_sph_alb2) / phi_fcc
        return V_sph_tot / (V_box_alb2 + V_box_rem), float(gam.min()), float(gam.max()), V_sph_alb2 / V_sph_tot

    opt_fL = optimize.minimize_scalar(lambda f: -eval_coex(f)[0], bounds=(0.05, 1.0 / 3.0 - 1e-9), method="bounded", options={"xatol": 1e-12})
    fL_opt = float(opt_fL.x)
    phi_coex_opt, g_coex_min, g_coex_max, vol_share_alb2 = eval_coex(fL_opt)
    assert phi_coex_opt > phi_fcc

    # Avoided-Kauzmann analytic BMCSL free-volume crossings
    phi_eq_hit_fcc = optimize.brentq(lambda p: p / (1.0 - 3.0 / model.Z(p, "BMCSL")) - phi_fcc, 0.65, 0.74, xtol=1e-11)
    phi_eq_hit_alb2 = optimize.brentq(lambda p: p / (1.0 - 3.0 / model.Z(p, "BMCSL")) - phi_coex_opt, 0.68, 0.76, xtol=1e-11)

    # Local 4-sphere tangent simplex density ceiling on [0.45, 1]^4
    rogers_mono = math.sqrt(18.0) * (math.acos(1.0 / 3.0) - math.pi / 3.0)
    assert abs(four_sphere_simplex_density([1.0, 1.0, 1.0, 1.0]) - rogers_mono) < 1e-14
    best_simp, best_r = 0.0, None
    for r1 in [0.45, 0.55, 0.65, 0.75, 0.85, 1.0]:
        for r2 in [0.45, 0.55, 0.65, 0.75, 0.85, 1.0]:
            for r3 in [0.45, 0.55, 0.65, 0.75, 0.85, 1.0]:
                val = four_sphere_simplex_density([1.0, r1, r2, r3])
                if val > best_simp:
                    best_simp, best_r = val, (1.0, r1, r2, r3)
    res_simp = optimize.minimize(
        lambda x: -four_sphere_simplex_density([1.0, x[0], x[1], x[2]]),
        x0=list(best_r[1:]),
        bounds=[(0.45, 1.0)] * 3,
        method="L-BFGS-B",
    )
    delta_simp_45 = -float(res_simp.fun)
    assert abs(delta_simp_45 - four_sphere_simplex_density([1.0, 1.0, 0.45, 0.45])) < 1e-12

    print(f"  Single 3x3x3 FCC cell (N=108)          = {phi_fcc_cert:.10f}, min(r/D) = {min_r_fcc:.15f}")
    print(f"  gamma* = sqrt(7/3) - 1                 = {gamma_star:.10f} (> alpha = 0.45)")
    print(f"  Single 3x3x3 AlB2* cell (N=81)         = {phi_alb2_cert:.10f}, min(r/D) = {min_r_alb2:.15f}")
    print(f"  AlB2 beats FCC on gamma in [{g_low:.8f}, {g_high:.8f}]; (gamma*)^-2 = {stoich_ratio:.6f} > 2")
    print(f"  N->inf fixed-P(D) AlB2+FCC coexistence = {phi_coex_opt:.10f} > phi_FCC")
    print(f"    f_L = {fL_opt:.8f}, D_S in [{model.inv_cdf(0.0):.6f}, {model.inv_cdf(2*fL_opt):.6f}], D_L in [{model.inv_cdf(1-fL_opt):.6f}, {model.D_max:.6f}]")
    print(f"    gamma in [{g_coex_min:.6f}, {g_coex_max:.6f}], AlB2 sphere-volume share = {vol_share_alb2:.6f}")
    print(f"  Avoided-Kauzmann BMCSL FV(0) crossings: phi_FCC at phi_eq={phi_eq_hit_fcc:.5f}, phi_AlB2+FCC at phi_eq={phi_eq_hit_alb2:.5f}")
    print(f"  4-sphere tangent simplex (mono Rogers) = {rogers_mono:.10f}")
    print(f"  4-sphere tangent simplex (alpha=0.45)  = {delta_simp_45:.10f} at (1, 1, 0.45, 0.45)")

    # -------------------------------------------------------------------------
    # [7] Direct Pure-NumPy/SciPy 3D Microscopic Consistency Check (N = 64)
    # -------------------------------------------------------------------------
    print("\n[7] Direct Pure-NumPy/SciPy 3D Microscopic Check (N = 64, exact P(D) ~ D^{-3}, alpha = 0.45)")
    t_sim = time.time()
    rng = np.random.default_rng(202604)
    N = 64
    D_base = model.inv_cdf((np.arange(N) + 0.5) / N)
    V_sph = (math.pi / 6.0) * float(np.sum(D_base**3))
    q_edges = np.quantile(D_base, [0.0, 0.25, 0.50, 0.75, 1.0])

    D = D_base.copy()
    rng.shuffle(D)
    phi_cur = 0.450
    L = (V_sph / phi_cur) ** (1.0 / 3.0)
    pos = rng.uniform(0.0, L, size=(N, 3))
    pos, U = harmonic_min_lbfgs(pos, D, L)
    assert U < 1e-15

    for phi_tgt, n_eq, n_sep, step, eps_g in [
        (0.450, 600, 150, 0.14, 0.020),
        (0.550, 1000, 250, 0.08, 0.015),
    ]:
        while phi_cur < phi_tgt - 1e-9:
            phi_next = min(phi_tgt, phi_cur + 0.035)
            L_next = (V_sph / phi_next) ** (1.0 / 3.0)
            pos = pos * (L_next / L)
            pos, U = harmonic_min_lbfgs(pos, D, L_next)
            assert U < 1e-15
            L = L_next
            phi_cur = phi_next
            swap_mc_3d(pos, D, L, 250, max(0.04, 0.22 * (1.0 - phi_cur / 0.68)), 0.50, rng)
        swap_mc_3d(pos, D, L, n_eq, step, 0.50, rng)
        Zs, pjs, znrs, zmaxs, frs = [], [], [], [], []
        zq_acc = np.zeros(4)
        frq_acc = np.zeros(4)
        n_rep = 3
        for _ in range(n_rep):
            for _ in range(8):
                swap_mc_3d(pos, D, L, n_sep // 6, step, 0.50, rng)
                Zs.append(measure_Z_gap(pos, D, L, eps=eps_g))
            pj, znr, zmax, fr, zall, act = jam_3d_config(pos, D, phi_cur)
            assert abs(znr - zmax) <= 0.15, f"Isostaticity mismatch: {znr} vs {zmax}"
            pjs.append(pj)
            znrs.append(znr)
            zmaxs.append(zmax)
            frs.append(fr)
            for b in range(4):
                m = (D >= q_edges[b]) & (D <= q_edges[b + 1] + (1e-9 if b == 3 else -1e-9))
                zq_acc[b] += float(np.mean(zall[m]))
                frq_acc[b] += 1.0 - float(np.mean(act[m]))
        zq_acc /= n_rep
        frq_acc /= n_rep
        Z_mean = float(np.mean(Zs))
        Z_se = float(np.std(Zs, ddof=1) / math.sqrt(len(Zs)))
        Z_bm = model.Z(phi_cur, "BMCSL")
        max_zdiff = float(np.max(np.abs(np.array(znrs) - np.array(zmaxs))))
        assert abs(Z_mean - Z_bm) < 2.5 * Z_se + 0.5
        assert np.all(np.diff(zq_acc) > 0.0), f"Non-monotonic z(D): {zq_acc}"
        assert frq_acc[0] > frq_acc[-1]
        print(
            f"  phi_eq={phi_cur:.3f}: Z_MC={Z_mean:.2f}+/-{Z_se:.2f} (BMCSL={Z_bm:.2f}) | phi_j(N=64)={np.mean(pjs):.5f}+/-{np.std(pjs,ddof=1)/math.sqrt(n_rep):.5f} | max|z_nr-z_Max|={max_zdiff:.4f} | fr={np.mean(frs):.3f}"
        )
        print(f"    z(D) quartiles = {[round(float(x), 2) for x in zq_acc]} (strictly increasing), fr(D) quartiles = {[round(float(x), 3) for x in frq_acc]}")

    print(f"  Direct 3D microscopic check completed in {time.time() - t_sim:.2f}s.")

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
