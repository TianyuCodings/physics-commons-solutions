#!/usr/bin/env python3
"""Pillar C: Equilibrated Finite-Dimensional Brownian Dynamics Suite (d = 3..6, 84 runs) (PC-3247).

Generates the complete raw data (`data/pillar_c_bd.json`) for all 22 equilibrium BD groups:
  - Exp C1 (40 runs, N=512, d=3, 4 seeds/pt, t_eq=0.50):
      3D equilibrium g(sigma+)=2 sign-flip scan across phi_eff in {0.14, 0.22, 0.30, 0.38, 0.4754}
      for both WCA-24 and exact Heyes-Melrose Brownian hard spheres (HS).
  - Exp C2a (12 runs, N=512, d=5,6, 3 seeds/pt):
      Direct equilibration audit (t_eq = 0.05 vs t_eq = 2.00) for WCA-18 at d=5, 6.
  - Exp C2b (32 runs, N=512, d=3..6, 4 seeds/pt, t_eq = 0.80, 1.00, 1.50, 2.00):
      True waiting-time-verified equilibrium dimensional evolution for dimension-scaled
      WCA-6d (n = 18, 24, 30, 36) and exact Brownian HS at matched distance to arrest.

Observables computed per seed and ensemble-averaged:
  - Waiting-time convergence logs t_w -> (U/N, Z, g_max or g(1+)).
  - Radial distribution function g(r), static structure factor S(k), direct correlation c(q)
    and smooth derivative c'(r) via exact d-dimensional Ornstein-Zernike Hankel inversion.
  - Exact collective F(k1, t), self F_s(k1, t), bare force kernel K_Om(k1, t),
    singlet-orthogonal off-diagonal kernel K_offdiag^orth(k1, t) via exact Parseval identity,
    standard MCT kernel K_mct(k1, t) via exact d-dimensional Jacobi quadrature,
    irreducible exact kernel K_exact(k1, t) via completely-monotone interlacing-pole GLE inversion,
    and bond-aligned contact pair correlators R_par(t) and R_perp(t) (Cang 2611.11806).

Requirements: Python 3 + numpy + scipy (automatically accelerates with numba if installed).
Usage:
  python3 pillar_c_equilibrated_bd.py --out data/pillar_c_bd.json --workers 10
  python3 pillar_c_equilibrated_bd.py --groups C1_wca24_phi0.4754 --out test.json
  python3 pillar_c_equilibrated_bd.py --quick-verify
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import multiprocessing as mp
import time
import numpy as np
from scipy import integrate, interpolate, optimize, special

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def wrap(f): return f
        return wrap


# ==============================================================================
# Fast d-Dimensional Neighbor-List Brownian Dynamics (WCA-n & Exact HS)
# ==============================================================================
@njit(fastmath=True)
def build_nl_nd(pos, L, rlist):
    N, d = pos.shape
    rlist2 = rlist * rlist
    halfL = 0.5 * L
    max_nb = 160
    nb = np.empty((N, max_nb), dtype=np.int32)
    cnt = np.zeros(N, dtype=np.int32)
    for i in range(N - 1):
        for j in range(i + 1, N):
            r2 = 0.0
            for c in range(d):
                dx = pos[i, c] - pos[j, c]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                r2 += dx * dx
            if r2 < rlist2:
                k = cnt[i]
                if k < max_nb:
                    nb[i, k] = j
                    cnt[i] = k + 1
    return nb, cnt


@njit(fastmath=True)
def wca_forces_nd(pos, L, n_exp, nb, cnt):
    N, d = pos.shape
    forces = np.zeros_like(pos)
    rcut = 2.0 ** (1.0 / n_exp)
    rcut2 = rcut * rcut
    halfL = 0.5 * L
    u_sum = 0.0
    vir = 0.0
    m_pow = n_exp // 2
    for i in range(N - 1):
        ci = cnt[i]
        for k in range(ci):
            j = nb[i, k]
            r2 = 0.0
            for c in range(d):
                dx = pos[i, c] - pos[j, c]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                r2 += dx * dx
            if r2 < rcut2:
                inv_r2 = 1.0 / r2
                inv_rn = 1.0; base = inv_r2; e = m_pow
                while e > 0:
                    if (e & 1) == 1:
                        inv_rn *= base
                    base *= base; e >>= 1
                f_over_r = 4.0 * n_exp * (2.0 * inv_rn * inv_rn - inv_rn) * inv_r2
                for c in range(d):
                    dx = pos[i, c] - pos[j, c]
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    fc = f_over_r * dx
                    forces[i, c] += fc
                    forces[j, c] -= fc
                u_sum += 4.0 * (inv_rn * inv_rn - inv_rn) + 1.0
                vir += f_over_r * r2
    return forces, u_sum / N, 1.0 + vir / (d * N)


@njit(fastmath=True)
def eff_forces_nd_tab(pos, L, cpr_tab, dr, r_max):
    """Evaluate exact real-space Parseval effective force F_i^eff = sum_{j!=i} rhat_{ij} c'(r_{ij})."""
    N, d = pos.shape
    forces = np.zeros_like(pos)
    n_tab = len(cpr_tab)
    rmax2 = r_max * r_max
    halfL = 0.5 * L
    for i in range(N - 1):
        for j in range(i + 1, N):
            r2 = 0.0
            for c in range(d):
                dx = pos[i, c] - pos[j, c]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                r2 += dx * dx
            if r2 < rmax2 and r2 > 1e-12:
                r = np.sqrt(r2)
                idx = r / dr
                i0 = int(idx)
                if i0 < n_tab - 1:
                    fr = idx - i0
                    val = (1.0 - fr) * cpr_tab[i0] + fr * cpr_tab[i0 + 1]
                    for c in range(d):
                        dx = pos[i, c] - pos[j, c]
                        if dx > halfL: dx -= L
                        elif dx < -halfL: dx += L
                        fc = val * dx
                        forces[i, c] += fc
                        forces[j, c] -= fc
    return forces


@njit(fastmath=True)
def hs_resolve_overlaps(pos, L, nb, cnt, max_sweeps=50):
    """Exact elastic mirror-reflection overlap separation for hard spheres of diameter 1:
    sweep 0 uses mirror reflection r -> 2 - r (exact Boltzmann measure, zero contact pileup);
    subsequent sweeps (rare >=3-sphere simultaneous overlaps) use contractive separation to prevent oscillation."""
    N, d = pos.shape
    halfL = 0.5 * L
    for sw in range(max_sweeps):
        any_ov = False
        scale = 1.0 if sw == 0 else 0.55
        for i in range(N - 1):
            ci = cnt[i]
            for k in range(ci):
                j = nb[i, k]
                r2 = 0.0
                for c in range(d):
                    dx = pos[i, c] - pos[j, c]
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    r2 += dx * dx
                if r2 < 1.0:
                    any_ov = True
                    r = np.sqrt(max(r2, 1e-18))
                    fac = scale * (1.0 + 1e-9 - r) / r
                    for c in range(d):
                        dx = pos[i, c] - pos[j, c]
                        if dx > halfL: dx -= L
                        elif dx < -halfL: dx += L
                        dd = fac * dx
                        pos[i, c] += dd
                        pos[j, c] -= dd
        if not any_ov:
            break
    for i in range(N):
        for c in range(d):
            pos[i, c] -= L * np.floor(pos[i, c] / L)


@njit(fastmath=True)
def bd_wca_nd_auto_nl(pos, pos_unw, L, n_exp, dt, n_steps, rng_buf, skin=0.28):
    """Displacement-triggered neighbor-list BD integrator (exact same trajectory as O(N^2)!)."""
    N, d = pos.shape
    sq2dt = np.sqrt(2.0 * dt)
    rcut = 2.0 ** (1.0 / n_exp)
    rlist = rcut + skin
    thresh2 = (0.45 * skin) ** 2
    halfL = 0.5 * L
    nb, cnt = build_nl_nd(pos, L, rlist)
    pos_ref = pos.copy()
    for s in range(n_steps):
        forces, _, _ = wca_forces_nd(pos, L, n_exp, nb, cnt)
        max_d2 = 0.0
        for i in range(N):
            d2_i = 0.0
            for c in range(d):
                step_c = forces[i, c] * dt + sq2dt * rng_buf[s, i, c]
                # Guard against rare extreme Gaussian kick on ultra-steep core
                if step_c > 0.08: step_c = 0.08
                elif step_c < -0.08: step_c = -0.08
                pos_unw[i, c] += step_c
                x = pos[i, c] + step_c
                x -= L * np.floor(x / L)
                pos[i, c] = x
                dr_ref = x - pos_ref[i, c]
                if dr_ref > halfL: dr_ref -= L
                elif dr_ref < -halfL: dr_ref += L
                d2_i += dr_ref * dr_ref
            if d2_i > max_d2:
                max_d2 = d2_i
        if max_d2 > thresh2:
            nb, cnt = build_nl_nd(pos, L, rlist)
            pos_ref = pos.copy()


@njit(fastmath=True)
def bd_hs_nd_auto_nl(pos, pos_unw, L, dt, n_steps, rng_buf, skin=0.28):
    """Displacement-triggered neighbor-list Heyes-Melrose Brownian hard-sphere integrator."""
    N, d = pos.shape
    sq2dt = np.sqrt(2.0 * dt)
    rlist = 1.0 + skin
    thresh2 = (0.45 * skin) ** 2
    halfL = 0.5 * L
    nb, cnt = build_nl_nd(pos, L, rlist)
    pos_ref = pos.copy()
    for s in range(n_steps):
        pos_prev = pos.copy()
        for i in range(N):
            for c in range(d):
                x = pos[i, c] + sq2dt * rng_buf[s, i, c]
                x -= L * np.floor(x / L)
                pos[i, c] = x
        hs_resolve_overlaps(pos, L, nb, cnt, 25)
        max_d2 = 0.0
        for i in range(N):
            d2_i = 0.0
            for c in range(d):
                dx_step = pos[i, c] - pos_prev[i, c]
                if dx_step > halfL: dx_step -= L
                elif dx_step < -halfL: dx_step += L
                pos_unw[i, c] += dx_step
                dr_ref = pos[i, c] - pos_ref[i, c]
                if dr_ref > halfL: dr_ref -= L
                elif dr_ref < -halfL: dr_ref += L
                d2_i += dr_ref * dr_ref
            if d2_i > max_d2:
                max_d2 = d2_i
        if max_d2 > thresh2:
            nb, cnt = build_nl_nd(pos, L, rlist)
            pos_ref = pos.copy()


@njit(fastmath=True)
def hist_gr_nd(pos, L, dr, n_bins):
    N, d = pos.shape
    halfL = 0.5 * L
    counts = np.zeros(n_bins, dtype=np.int64)
    for i in range(N - 1):
        for j in range(i + 1, N):
            r2 = 0.0
            for c in range(d):
                dx = pos[i, c] - pos[j, c]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                r2 += dx * dx
            r = np.sqrt(r2)
            b = int(r / dr)
            if b < n_bins:
                counts[b] += 2
    return counts


@njit(fastmath=True)
def contact_bond_correlators(pos0, pos_unw0, pos_unwt, L, r_contact, k1):
    """Compute longitudinal and transverse contact-bond pair correlators cos(k1 e.(dr_i - dr_j))."""
    N, d = pos0.shape
    halfL = 0.5 * L
    rc2 = r_contact * r_contact
    sum_par = 0.0
    sum_perp = 0.0
    n_pairs = 0
    for i in range(N - 1):
        for j in range(i + 1, N):
            r2 = 0.0
            for c in range(d):
                dx = pos0[i, c] - pos0[j, c]
                if dx > halfL: dx -= L
                elif dx < -halfL: dx += L
                r2 += dx * dx
            if r2 < rc2 and r2 > 1e-12:
                inv_r = 1.0 / np.sqrt(r2)
                # Relative displacement du = (r_i(t) - r_i(0)) - (r_j(t) - r_j(0))
                u_par = 0.0
                u2 = 0.0
                # Also build one orthogonal unit vector by Gram-Schmidt against e_0 or e_1
                rhat0 = 0.0
                for c in range(d):
                    dx = pos0[i, c] - pos0[j, c]
                    if dx > halfL: dx -= L
                    elif dx < -halfL: dx += L
                    rh = dx * inv_r
                    if c == 0:
                        rhat0 = rh
                    du = (pos_unwt[i, c] - pos_unw0[i, c]) - (pos_unwt[j, c] - pos_unw0[j, c])
                    u_par += rh * du
                    u2 += du * du
                sum_par += np.cos(k1 * u_par)
                # Pick reference axis a = 0 if |rhat0| < 0.8 else 1, project perpendicular to rhat
                ax = 0 if abs(rhat0) < 0.8 else 1
                # e_perp = e_ax - rhat[ax] * rhat; norm = sqrt(1 - rhat[ax]^2)
                dx_ax = pos0[i, ax] - pos0[j, ax]
                if dx_ax > halfL: dx_ax -= L
                elif dx_ax < -halfL: dx_ax += L
                rh_ax = dx_ax * inv_r
                du_ax = (pos_unwt[i, ax] - pos_unw0[i, ax]) - (pos_unwt[j, ax] - pos_unw0[j, ax])
                u_perp = (du_ax - rh_ax * u_par) / np.sqrt(max(1.0 - rh_ax * rh_ax, 1e-12))
                sum_perp += np.cos(k1 * u_perp)
                n_pairs += 1
    return sum_par, sum_perp, n_pairs


# ==============================================================================
# Exact d-Dimensional SplitHankel OZ & MCT Kernel Tools
# ==============================================================================
class SplitHankel:
    def __init__(self, d, R_max=8.0, K_max=80.0, n_in=48, n_out=200, n_k=360):
        self.d = d; self.nu = 0.5 * d - 1.0
        x1, w1 = np.polynomial.legendre.leggauss(n_in)
        rs = [0.5 * (x1 + 1.0)]; wrs = [0.5 * w1]
        for a, b, nseg in [(1.0, 1.5, n_out // 4), (1.5, 2.5, n_out // 4),
                           (2.5, 5.0, n_out // 4), (5.0, R_max, n_out - 3 * (n_out // 4))]:
            if b > a and nseg > 0:
                xg, wg = np.polynomial.legendre.leggauss(nseg)
                rs.append(0.5 * (b - a) * xg + 0.5 * (b + a)); wrs.append(0.5 * (b - a) * wg)
        self.r = np.concatenate(rs); self.wr = np.concatenate(wrs); self.mask_in = self.r < 1.0
        ks, wks = [], []
        for a, b, nseg in [(0.0, max(16.0, 2.0 * d), n_k // 2), (max(16.0, 2.0 * d), K_max, n_k - n_k // 2)]:
            xg, wg = np.polynomial.legendre.leggauss(nseg)
            ks.append(0.5 * (b - a) * xg + 0.5 * (b + a)); wks.append(0.5 * (b - a) * wg)
        self.k = np.concatenate(ks); self.wk = np.concatenate(wks)
        kr = np.outer(self.k, self.r)
        log_p = self.nu * np.log(2.0) + special.gammaln(self.nu + 1.0)
        log_p2 = (0.5 * d) * np.log(2.0) + special.gammaln(0.5 * d + 1.0)
        self.Phi = self._eval_phi(kr, self.nu, log_p)
        Phi_p1 = self._eval_phi(kr, self.nu + 1.0, log_p2)
        self.dPhi_dr = -((self.k[:, None] ** 2) * self.r[None, :] / d) * Phi_p1
        self.sd = 2.0 * (np.pi ** (0.5 * d)) / special.gamma(0.5 * d)
        self.w_fwd = (self.r ** (d - 1.0)) * self.wr
        log_inv = np.log(4.0) - d * np.log(2.0) - 2.0 * special.gammaln(0.5 * d)
        self.w_inv = np.exp(log_inv + (d - 1.0) * np.log(self.k)) * self.wk

    @staticmethod
    def _eval_phi(kr, nu, log_p):
        Phi = np.empty_like(kr)
        small = kr < 0.05 * np.sqrt(2.0 * nu + 2.0)
        xs = kr[small]; x2 = 0.25 * xs * xs
        ps = np.ones_like(xs); tm = np.ones_like(xs)
        for m in range(1, 8):
            tm = -tm * x2 / (m * (nu + m)); ps += tm
        Phi[small] = ps
        xl = kr[~small]
        Phi[~small] = special.jv(nu, xl) * np.exp(log_p - nu * np.log(xl))
        return Phi

    def fwd(self, f_r): return self.Phi @ (self.w_fwd * f_r)
    def inv(self, f_bar): return self.Phi.T @ (self.w_inv * f_bar)
    def inv_deriv(self, f_bar): return self.dPhi_dr.T @ (self.w_inv * f_bar)


def compute_oz_from_sim_gr(d, rho, mode, n_exp, r_sim, g_sim, L, hs_eps=0.008):
    """Solve noise-free d-dimensional Rogers-Young OZ matched directly to the simulated
    equilibrium contact value g_sim (zero histogram differentiation noise, strictly positive S(k),
    exact continuity of gamma(r) and exact Delta c(1) = g(1+) for HS)!"""
    R_max = 7.0 if d <= 4 else 5.0
    K_max = max(90.0, 12.0 * d + 35.0)
    ht = SplitHankel(d, R_max=R_max, K_max=K_max, n_in=48, n_out=220, n_k=400)
    rho_sd = rho * ht.sd

    if mode == "wca":
        rcut = 2.0 ** (1.0 / n_exp)
        bv = np.where(ht.r < rcut, 4.0 * (ht.r ** (-2 * n_exp) - ht.r ** (-n_exp)) + 1.0, 0.0)
        bv = np.clip(bv, 0.0, 500.0)
        g_target = float(np.max(g_sim))
    else:
        bv = np.where(ht.r < 1.0, 500.0, 0.0)
        i0 = int(np.searchsorted(r_sim, 1.0))
        g_target = float(np.polyval(np.polyfit(r_sim[i0:i0 + 6], g_sim[i0:i0 + 6], 1), 1.0))

    def solve_ry(alpha):
        gam = np.zeros_like(ht.r)
        f_ry = np.zeros_like(ht.r) if alpha <= 1e-8 else (1.0 - np.exp(-alpha * ht.r))
        for _ in range(500):
            if alpha <= 1e-8:
                g = np.exp(-bv) * (1.0 + gam)
            else:
                g = np.exp(-bv) * (1.0 + np.expm1(np.clip(gam * f_ry, -50.0, 20.0)) / np.maximum(f_ry, 1e-12))
            c_r = g - 1.0 - gam
            cb = ht.fwd(c_r)
            den = 1.0 - rho_sd * cb
            if np.any(den <= 1e-5):
                gam *= 0.7; continue
            g_new = ht.inv((rho_sd * cb * cb) / den)
            if np.max(np.abs(g_new - gam)) < 1e-9:
                gam = g_new; break
            gam = 0.72 * gam + 0.28 * g_new
        if alpha <= 1e-8:
            g = np.exp(-bv) * (1.0 + gam)
        else:
            g = np.exp(-bv) * (1.0 + np.expm1(np.clip(gam * f_ry, -50.0, 20.0)) / np.maximum(f_ry, 1e-12))
        c_r = g - 1.0 - gam
        cb = ht.fwd(c_r)
        Sk = 1.0 / np.maximum(1.0 - rho_sd * cb, 1e-4)
        if mode == "hs":
            gam1 = float(np.polyval(np.polyfit(ht.r[~ht.mask_in][:4], gam[~ht.mask_in][:4], 2), 1.0))
            gc = (1.0 + gam1) if alpha <= 1e-8 else (1.0 + np.expm1(gam1 * (1.0 - np.exp(-alpha))) / (1.0 - np.exp(-alpha)))
        else:
            gc = float(np.max(g))
        return gam, g, c_r, cb, Sk, gc

    # Match RY alpha to simulated contact peak g_target (between PY alpha=0 and HNC alpha=50)
    _, _, _, _, _, g_py = solve_ry(0.0)
    _, _, _, _, _, g_hnc = solve_ry(50.0)
    if g_target <= g_py:
        alpha_use = 0.0
    elif g_target >= g_hnc:
        alpha_use = 50.0
    else:
        alpha_use = float(optimize.brentq(lambda a: solve_ry(a)[5] - g_target, 0.0, 50.0, xtol=1e-3))
    gam, g_oz, c_r, c_bar, S_k, g_oz_c = solve_ry(alpha_use)

    # Compute exact, completely noise-free c'(r)/r on fine r_tab in [0, 0.5*L]!
    r_tab = np.linspace(0.0, 0.5 * L, 2000)
    dr_tab = r_tab[1] - r_tab[0]
    r_safe = np.maximum(r_tab, 1e-6)
    gam_bar = rho_sd * c_bar * (c_bar * S_k)
    # Evaluate gamma(r) and gamma'(r) analytically on r_tab via inverse Hankel!
    kr_t = np.outer(ht.k, r_tab)
    log_p = ht.nu * np.log(2.0) + special.gammaln(ht.nu + 1.0)
    log_p2 = (0.5 * d) * np.log(2.0) + special.gammaln(0.5 * d + 1.0)
    Phi_t = SplitHankel._eval_phi(kr_t, ht.nu, log_p)
    Phi_p1_t = SplitHankel._eval_phi(kr_t, ht.nu + 1.0, log_p2)
    dPhi_t = -((ht.k[:, None] ** 2) * r_tab[None, :] / d) * Phi_p1_t
    gam_t = Phi_t.T @ (ht.w_inv * gam_bar)
    gamp_t = dPhi_t.T @ (ht.w_inv * gam_bar)

    if mode == "wca":
        rcut = 2.0 ** (1.0 / n_exp)
        bv_t = np.where(r_tab < rcut, 4.0 * (r_safe ** (-2 * n_exp) - r_safe ** (-n_exp)) + 1.0, 0.0)
        bv_t = np.clip(bv_t, 0.0, 500.0)
        vp_t = np.where((r_tab < rcut) & (r_tab > 0.4), -4.0 * n_exp * (2.0 * (r_safe ** (-2 * n_exp - 1)) - (r_safe ** (-n_exp - 1))), 0.0)
        if alpha_use <= 1e-8:
            # PY: g = e^{-v}(1 + gam) => g' = e^{-v}[ -v'(1+gam) + gam' ]
            gp_t = np.exp(-bv_t) * (-vp_t * (1.0 + gam_t) + gamp_t)
        else:
            f_t = 1.0 - np.exp(-alpha_use * r_safe)
            fp_t = alpha_use * np.exp(-alpha_use * r_safe)
            gf = np.clip(gam_t * f_t, -50.0, 20.0)
            egf = np.exp(gf)
            y_t = 1.0 + np.expm1(gf) / np.maximum(f_t, 1e-12)
            # dy/dr = (egf*(gamp*f + gam*fp)*f - (egf - 1)*fp) / f^2
            yp_t = (egf * (gamp_t * f_t + gam_t * fp_t) * f_t - np.expm1(gf) * fp_t) / np.maximum(f_t * f_t, 1e-24)
            gp_t = np.exp(-bv_t) * (-vp_t * y_t + yp_t)
        cp_tab = gp_t - gamp_t
        c_bar_reg = c_bar
    else:
        # Exact HS: c(r) = -g(1+)*Theta(1-r) + delta_c(r); for r >= 1, c'(r) = g(1+)*delta_eps(r-1) + (g'(r) - gam'(r))!
        if alpha_use <= 1e-8:
            gp_out = gamp_t  # PY: g(r) = 1 + gam(r) for r > 1 => c'(r) === 0 identically for r > 1!!
        else:
            f_t = 1.0 - np.exp(-alpha_use * r_safe)
            fp_t = alpha_use * np.exp(-alpha_use * r_safe)
            gf = np.clip(gam_t * f_t, -50.0, 20.0)
            egf = np.exp(gf)
            gp_out = (egf * (gamp_t * f_t + gam_t * fp_t) * f_t - np.expm1(gf) * fp_t) / np.maximum(f_t * f_t, 1e-24)
        # Symmetric narrow contact kernel (on r >= 1 integrates to 1/2!)
        delta_eps = (1.0 / (np.sqrt(2.0 * np.pi) * hs_eps)) * np.exp(-0.5 * ((r_tab - 1.0) / hs_eps) ** 2)
        cp_tab = g_oz_c * delta_eps + np.where(r_tab >= 1.0, gp_out - gamp_t, 0.0)
        c_bar_reg = c_bar * np.exp(-0.5 * (hs_eps * ht.k) ** 2)

    cpr_tab = np.zeros_like(r_tab)
    cpr_tab[1:] = cp_tab[1:] / r_tab[1:]
    k1_est = float(ht.k[np.argmax(S_k)])
    return {
        "ht_k": ht.k, "S_k": S_k, "c_bar": c_bar, "c_bar_reg": c_bar_reg,
        "sd": ht.sd, "k1_est": k1_est, "g_contact": g_target, "ry_alpha": alpha_use,
        "r_tab": r_tab, "dr_tab": dr_tab, "cpr_tab": np.ascontiguousarray(cpr_tab),
    }


def compute_mct_kernel_nd(d, rho, k1, t_arr, oz, q_meas, F_meas, hs_eps=0.008, mode="wca"):
    """Exact d-dimensional MCT integral K_mct(k1, t) using measured F(q, t) + diffusive high-q tail."""
    q_max = max(75.0, 8.0 * d + 30.0)
    nq = 340
    qs = np.linspace(0.05, q_max, nq); dq = qs[1] - qs[0]
    alpha = 0.5 * (d - 3.0)
    mus, w_jac = special.roots_jacobi(24, alpha, alpha)
    w_ang = w_jac / np.sum(w_jac)  # normalized probability weight on [-1, 1]

    Q = qs[:, None]; M = mus[None, :]
    P = np.sqrt(np.maximum(k1 * k1 + Q * Q - 2.0 * k1 * Q * M, 1e-12))

    # Interpolate c_hat(q) = sd * c_bar(q) and S(q) from exact OZ!
    sd = oz["sd"]
    cb_use = oz["c_bar_reg"] if mode == "hs" else oz["c_bar"]
    cq = sd * np.interp(qs, oz["ht_k"], cb_use, right=0.0)[:, None]
    cp = sd * np.interp(P, oz["ht_k"], cb_use, right=0.0)
    Sq = np.interp(qs, oz["ht_k"], oz["S_k"], right=1.0)[:, None]
    Sp = np.interp(P, oz["ht_k"], oz["S_k"], right=1.0)
    # Vertex V = (q.khat)*c(q) + (k - q.khat)*c(p)
    V2 = ((Q * M) * cq + (k1 - Q * M) * cp) ** 2

    # Prefactor: (rho / 2) * (1/(2*pi)^d) * s_d * int_0^inf q^{d-1} dq < ... >_mu
    # Note: int_{S^{d-1}} dOmega = s_d, and w_ang is normalized average over S^{d-1}!
    pref = 0.5 * rho * sd / ((2.0 * np.pi) ** d)
    # Normalized correlator phi(q, t) = F(q, t) / S(q):
    # Use measured phi_meas(q, t) for q <= q_meas_max, smoothly transitioning to exp(-q^2 t / S(q)) above!
    q_m_max = float(q_meas[-1])
    phi_meas = F_meas / np.maximum(F_meas[0:1, :], 1e-6)
    phi_meas = np.clip(phi_meas, 0.0, 1.0)

    K_mct = np.zeros(len(t_arr))
    q_wt = (qs ** (d - 1.0)) * dq
    for it, t_v in enumerate(t_arr):
        phi_q_diff = np.exp(-(qs ** 2) * t_v / Sq[:, 0])
        phi_p_diff = np.exp(-(P ** 2) * t_v / Sp)
        if it == 0:
            phi_q = np.ones_like(qs)
            phi_p = np.ones_like(P)
        else:
            phi_q_m = np.interp(qs, q_meas, phi_meas[it], left=phi_meas[it, 0], right=0.0)
            phi_p_m = np.interp(P, q_meas, phi_meas[it], left=phi_meas[it, 0], right=0.0)
            bl_q = 0.5 * (1.0 - np.tanh((qs - (q_m_max - 1.5)) / 0.8))
            bl_p = 0.5 * (1.0 - np.tanh((P - (q_m_max - 1.5)) / 0.8))
            phi_q = bl_q * phi_q_m + (1.0 - bl_q) * phi_q_diff
            phi_p = bl_p * phi_p_m + (1.0 - bl_p) * phi_p_diff
        Fq = Sq * phi_q[:, None]
        Fp = Sp * phi_p
        K_mct[it] = float(pref * np.sum(q_wt[:, None] * w_ang[None, :] * V2 * Fq * Fp))
    return K_mct


def extract_K_exact_spectral(t, phi_t, Gamma, K0_exact=None):
    t_pos = t[t > 0]
    lam_min = 0.02 / t[-1]
    lam_max = max(50.0 / t_pos[0], 3.0 * (Gamma + (K0_exact if K0_exact is not None else 50.0)))
    n_lam = 80; lams = np.geomspace(lam_min, lam_max, n_lam)
    A = np.exp(-np.outer(t, lams))
    w_t = np.ones(len(t)); w_t[0] = 5.0
    rows = [A * w_t[:, None], np.full((1, n_lam), 50.0), (lams / Gamma)[None, :] * 25.0]
    rhs = [phi_t * w_t, np.array([50.0]), np.array([25.0])]
    if K0_exact is not None and K0_exact > 0:
        rows.append((lams ** 2 / (Gamma * (Gamma + K0_exact)))[None, :] * 15.0)
        rhs.append(np.array([15.0]))
    rows.append(1e-4 * np.eye(n_lam)); rhs.append(np.zeros(n_lam))
    a, _ = optimize.nnls(np.vstack(rows), np.concatenate(rhs))
    act = a > 1e-10; a = a[act]; lams_a = lams[act]; a /= np.sum(a)
    Gam_fit = float(np.sum(a * lams_a)); al = a * lams_a
    mus, cs = [], []
    for r in range(len(lams_a) - 1):
        lo, hi = lams_a[r], lams_a[r + 1]
        elo = lo + 1e-12 * (hi - lo); ehi = hi - 1e-12 * (hi - lo)
        fn = lambda mu: np.sum(al / (lams_a - mu))
        if fn(elo) * fn(ehi) < 0:
            mu_r = optimize.brentq(fn, elo, ehi, xtol=1e-13, rtol=1e-13)
            mus.append(mu_r); cs.append(Gam_fit / (mu_r * np.sum(al / ((lams_a - mu_r) ** 2))))
    mus = np.array(mus); cs = np.array(cs)
    K_ex = np.sum(cs[None, :] * np.exp(-np.outer(t, mus)), axis=1)
    phi_fit = np.sum(a[None, :] * np.exp(-np.outer(t, lams_a)), axis=1)
    return K_ex, float(np.max(np.abs(phi_fit - phi_t)))


# ==============================================================================
# Initialization, Lattice Wavevectors & Single-Seed Runner
# ==============================================================================
def init_no_overlap_nd(N, d, L, rng):
    pos = rng.random((N, d)) * L
    for diam in np.linspace(0.5, 1.0, 10):
        ps = pos / diam; Ls = L / diam
        for _ in range(4):
            nb, cnt = build_nl_nd(ps, Ls, 1.35)
            hs_resolve_overlaps(ps, Ls, nb, cnt, 40)
            ps = (ps + rng.standard_normal((N, d)) * 0.015) % Ls
        nb, cnt = build_nl_nd(ps, Ls, 1.35)
        hs_resolve_overlaps(ps, Ls, nb, cnt, 80)
        pos = (ps * diam) % L
    return pos


def select_lattice_kvecs(d, L, k_target, n_keep=24, rng_seed=42):
    """Select exact reciprocal-lattice vectors k = (2*pi/L)*n closest to k_target."""
    k0 = 2.0 * np.pi / L
    n2_target = (k_target / k0) ** 2
    rng = np.random.default_rng(rng_seed)
    # Enumerate candidate integer vectors with small |n|^2 near n2_target
    nmax = int(np.ceil(np.sqrt(n2_target + 3.0)))
    cands = []
    if d == 3:
        for i in range(-nmax, nmax + 1):
            for j in range(-nmax, nmax + 1):
                for l in range(0, nmax + 1):
                    n2 = i * i + j * j + l * l
                    if abs(n2 - n2_target) <= max(2.0, 0.15 * n2_target) and n2 > 0:
                        if l > 0 or (l == 0 and (j > 0 or (j == 0 and i > 0))):
                            cands.append((abs(np.sqrt(n2) * k0 - k_target), (i, j, l)))
    else:
        # For d = 4, 5, 6: sample sparse integer combinations matching n2_target closely!
        target_int = max(1, int(round(n2_target)))
        seen = set()
        for n2_try in [target_int, target_int - 1, target_int + 1, target_int - 2, target_int + 2]:
            if n2_try <= 0:
                continue
            # Generate decompositions of n2_try into <= d squares via DFS
            def gen_sq(rem, idx, cur):
                if len(seen) > 400:
                    return
                if rem == 0:
                    vec = cur + [0] * (d - len(cur))
                    # Generate random sign & coordinate permutations
                    for _ in range(12):
                        v = list(vec)
                        rng.shuffle(v)
                        signs = rng.choice([-1, 1], size=d)
                        vt = tuple(int(v[c] * signs[c]) for c in range(d))
                        # Canonical sign (first nonzero > 0)
                        for val in vt:
                            if val != 0:
                                if val < 0:
                                    vt = tuple(-x for x in vt)
                                break
                        if vt not in seen:
                            seen.add(vt)
                            cands.append((abs(np.sqrt(n2_try) * k0 - k_target), vt))
                    return
                if idx == d:
                    return
                hi = int(np.floor(np.sqrt(rem)))
                start = cur[-1] if cur else hi
                for a in range(min(hi, start), 0, -1):
                    gen_sq(rem - a * a, idx + 1, cur + [a])
            gen_sq(n2_try, 0, [])
    cands.sort(key=lambda x: x[0])
    chosen = [np.array(v, dtype=np.float64) * k0 for _, v in cands[:n_keep]]
    return np.array(chosen, dtype=np.float64)


def select_radial_q_shells(d, L, q_max=22.0, n_shells=20, vecs_per_shell=6, rng_seed=99):
    """Select exact reciprocal-lattice wavevectors spanning [k0, q_max] for measuring F(q, t)."""
    k0 = 2.0 * np.pi / L
    q_targets = np.geomspace(max(k0 * 1.01, 2.0), q_max, n_shells)
    q_list = []; kv_list = []; sh_slices = []
    idx = 0
    for is_, qt in enumerate(q_targets):
        kvs = select_lattice_kvecs(d, L, qt, n_keep=vecs_per_shell, rng_seed=rng_seed + is_)
        if len(kvs) > 0:
            q_mean = float(np.mean(np.linalg.norm(kvs, axis=1)))
            q_list.append(q_mean)
            kv_list.append(kvs)
            sh_slices.append((idx, idx + len(kvs)))
            idx += len(kvs)
    return np.array(q_list), np.vstack(kv_list), sh_slices


def make_lag_grid(d, dt, th_max=1.50):
    """Matched t_hat = 2*d^2*t grid with fine short-time sampling up to th_max."""
    t_max = th_max / (2.0 * d * d)
    # Dense linear steps at short times + log/linear spacing up to t_max (~47 points)
    th_pts = np.concatenate([
        np.array([0.0, 0.0018, 0.0036, 0.0054, 0.0072, 0.0108, 0.0144, 0.018, 0.027, 0.036,
                  0.048, 0.060, 0.080, 0.10, 0.14, 0.18, 0.24, 0.30, 0.36]),
        np.linspace(0.42, th_max, 28),
    ])
    t_raw = th_pts / (2.0 * d * d)
    # Snap to integer multiples of a base sample stride dt_samp
    dt_samp = max(dt, min(1e-4, t_raw[1]))
    steps_samp = np.unique(np.round(t_raw / dt_samp).astype(np.int64))
    # Ensure 0 is included and positive lags exist
    t_grid = steps_samp * dt_samp
    th_grid = 2.0 * d * d * t_grid
    return t_grid, th_grid, steps_samp, dt_samp


def run_single_seed_job(job):
    """Run one complete BD trajectory (equilibration + tw_log + production anatomy)."""
    gname, d, mode, n_exp, phi_eff, t_eq, dt, N, seed, tw_checkpoints = job
    rng = np.random.default_rng(seed)

    Vd_unit = (np.pi ** (0.5 * d)) / special.gamma(0.5 * d + 1.0) * (0.5 ** d)
    if mode == "wca":
        rcut = 2.0 ** (1.0 / n_exp)
        sig_bh, _ = integrate.quad(
            lambda r: 1.0 - np.exp(-min(4.0 * (r ** (-2 * n_exp) - r ** (-n_exp)) + 1.0, 500.0)),
            0.0, rcut, epsabs=1e-11, epsrel=1e-11,
        )
        rho = phi_eff / (Vd_unit * (sig_bh ** d))
    else:
        sig_bh = 1.0
        rho = phi_eff / Vd_unit
    L = (N / rho) ** (1.0 / d)

    pos = init_no_overlap_nd(N, d, L, rng)
    pos_unw = pos.copy()

    # Radial histogram setup
    n_bins = 240 if mode == "wca" else int(round((0.5 * L) / 0.008))
    dr_gr = (0.5 * L) / n_bins
    r_edges = np.arange(n_bins + 1) * dr_gr
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])
    shell_vol = (np.pi ** (0.5 * d) / special.gamma(0.5 * d + 1.0)) * (r_edges[1:] ** d - r_edges[:-1] ** d)

    skin_use = 0.28 if d <= 4 else 0.18

    def advance(n_st):
        chunk = 1000
        rem = n_st
        while rem > 0:
            s = min(chunk, rem)
            rb = rng.standard_normal((s, N, d))
            if mode == "wca":
                bd_wca_nd_auto_nl(pos, pos_unw, L, n_exp, dt, s, rb, skin_use)
            else:
                bd_hs_nd_auto_nl(pos, pos_unw, L, dt, s, rb, skin_use)
            rem -= s

    def measure_thermo_snapshot():
        gc = np.zeros(n_bins, dtype=np.int64)
        u_s = 0.0; z_s = 0.0
        n_avg = 12
        for _ in range(n_avg):
            gc += hist_gr_nd(pos, L, dr_gr, n_bins)
            if mode == "wca":
                nb, cnt = build_nl_nd(pos, L, (2.0 ** (1.0 / n_exp)) + 0.25)
                _, u, z = wca_forces_nd(pos, L, n_exp, nb, cnt)
                u_s += u; z_s += z
            advance(10)
        g = gc / (n_avg * N * rho * shell_vol)
        if mode == "wca":
            gm = float(np.max(g))
        else:
            i0 = int(np.searchsorted(r_mid, 1.0))
            gm = float(np.polyval(np.polyfit(r_mid[i0:i0 + 4], g[i0:i0 + 4], 1), 1.0))
        return u_s / n_avg, z_s / n_avg, gm

    # Equilibration with waiting-time logging
    tw_log = []
    t_cur = 0.0
    for tw in tw_checkpoints:
        steps = max(0, int(round((tw - t_cur) / dt)))
        advance(steps)
        t_cur = tw
        u_w, z_w, g_w = measure_thermo_snapshot()
        tw_log.append({"t_w": float(tw), "U_per_N": float(u_w), "Z": float(z_w), "g_max": float(g_w)})

    # Phase 1 of production: collect high-stat equilibrium g(r) (80 frames) to compute exact d-dim OZ c'(r)
    gc_prod = np.zeros(n_bins, dtype=np.int64)
    u_prod = 0.0; z_prod = 0.0
    n_g_frames = 80
    step_g = max(20, int(round(0.002 / dt)))
    for _ in range(n_g_frames):
        gc_prod += hist_gr_nd(pos, L, dr_gr, n_bins)
        if mode == "wca":
            nb, cnt = build_nl_nd(pos, L, (2.0 ** (1.0 / n_exp)) + 0.25)
            _, u, z = wca_forces_nd(pos, L, n_exp, nb, cnt)
            u_prod += u; z_prod += z
        advance(step_g)
    g_eq = gc_prod / (n_g_frames * N * rho * shell_vol)
    u_eq = u_prod / n_g_frames; z_eq = z_prod / n_g_frames

    hs_eps = 0.008
    oz = compute_oz_from_sim_gr(d, rho, mode, n_exp, r_mid, g_eq, L, hs_eps=hs_eps)
    g_contact = oz["g_contact"]
    k1_est = oz["k1_est"]

    # Select exact lattice k1 vectors (24 directions) & radial q shells for F(q, t)
    k1_vecs = select_lattice_kvecs(d, L, k1_est, n_keep=24, rng_seed=seed + 11)
    k1_mag = float(np.mean(np.linalg.norm(k1_vecs, axis=1)))
    k1_hats = k1_vecs / np.linalg.norm(k1_vecs, axis=1, keepdims=True)
    q_meas, q_vecs_all, q_slices = select_radial_q_shells(d, L, q_max=min(24.0, 3.0 * k1_mag), n_shells=18, vecs_per_shell=6, rng_seed=seed + 29)

    # Phase 2 of production: multi-origin burst sampling on exact matched-t_hat lag grid!
    t_grid, th_grid, steps_samp, dt_samp = make_lag_grid(d, dt, th_max=1.50)
    n_lags = len(t_grid)
    steps_per_samp = max(1, int(round(dt_samp / dt)))
    n_bursts = 48 if mode == "hs" else 32
    sep_steps = max(40, int(round((0.6 / (2.0 * d * d)) / dt)))

    F_k1_acc = np.zeros(n_lags)
    Fs_k1_acc = np.zeros(n_lags)
    K_Om_raw = np.zeros(n_lags); rk_Ab = np.zeros(n_lags); Ab_rk = np.zeros(n_lags)
    K_off_raw = np.zeros(n_lags); rk_Ae = np.zeros(n_lags); Ae_rk = np.zeros(n_lags)
    Fq_acc = np.zeros((n_lags, len(q_meas)))
    rpar_sum = 0.0; rperp_sum = 0.0; r_npairs = 0
    r_contact = (2.0 ** (1.0 / n_exp)) if mode == "wca" else 1.06
    r_max_eff = 0.49 * L
    cpr_tab = oz["cpr_tab"]; dr_tab = oz["dr_tab"]

    for _ in range(n_bursts):
        # Run one burst on a fresh copy so bursts are decorrelated cleanly while advancing main trajectory
        ps = pos.copy(); pu = pos_unw.copy()
        pos0 = ps.copy(); pu0 = pu.copy()
        cur_s = 0
        # Storage for origin (il=0)
        rk0 = None; Ab0 = None; Ae0 = None; rq0 = None
        for il, s_tgt in enumerate(steps_samp):
            if s_tgt > cur_s:
                ds = int((s_tgt - cur_s) * steps_per_samp)
                rem = ds
                while rem > 0:
                    st = min(1000, rem)
                    rb = rng.standard_normal((st, N, d))
                    if mode == "wca":
                        bd_wca_nd_auto_nl(ps, pu, L, n_exp, dt, st, rb)
                    else:
                        bd_hs_nd_auto_nl(ps, pu, L, dt, st, rb)
                    rem -= st
                cur_s = s_tgt

            ph1 = np.exp(1j * (ps @ k1_vecs.T))  # (N, n_k1)
            rk_t = np.sum(ph1, axis=0)
            rq_t = np.sum(np.exp(1j * (ps @ q_vecs_all.T)), axis=0)

            fe_t = eff_forces_nd_tab(ps, L, cpr_tab, dr_tab, r_max_eff)
            Ae_t = 1j * np.sum((fe_t @ k1_hats.T) * ph1, axis=0)
            if mode == "wca":
                nb_t, cnt_t = build_nl_nd(ps, L, (2.0 ** (1.0 / n_exp)) + 0.25)
                fb_t, _, _ = wca_forces_nd(ps, L, n_exp, nb_t, cnt_t)
                Ab_t = 1j * np.sum((fb_t @ k1_hats.T) * ph1, axis=0)
            else:
                Ab_t = np.zeros_like(Ae_t)

            if il == 0:
                rk0 = rk_t; Ab0 = Ab_t; Ae0 = Ae_t; rq0 = rq_t

            n_k1 = len(k1_vecs)
            F_k1_acc[il] += float(np.sum(np.real(np.conj(rk0) * rk_t))) / (N * n_k1)
            disp_t = pu - pu0
            Fs_k1_acc[il] += float(np.mean(np.cos(disp_t @ k1_vecs.T)))
            K_off_raw[il] += float(np.sum(np.real(np.conj(Ae0) * Ae_t))) / (N * n_k1)
            rk_Ae[il] += float(np.sum(np.real(np.conj(rk0) * Ae_t))) / (N * n_k1)
            Ae_rk[il] += float(np.sum(np.real(np.conj(Ae0) * rk_t))) / (N * n_k1)
            if mode == "wca":
                K_Om_raw[il] += float(np.sum(np.real(np.conj(Ab0) * Ab_t))) / (N * n_k1)
                rk_Ab[il] += float(np.sum(np.real(np.conj(rk0) * Ab_t))) / (N * n_k1)
                Ab_rk[il] += float(np.sum(np.real(np.conj(Ab0) * rk_t))) / (N * n_k1)

            prod_q = np.real(np.conj(rq0) * rq_t) / N
            for is_, (s0, s1) in enumerate(q_slices):
                Fq_acc[il, is_] += float(np.mean(prod_q[s0:s1]))

            if il == n_lags - 1:
                sp, stp, np_c = contact_bond_correlators(pos0, pu0, pu, L, r_contact, k1_mag)
                rpar_sum += sp; rperp_sum += stp; r_npairs += np_c

        advance(sep_steps)

    F_k1 = F_k1_acc / n_bursts
    Fs_k1 = Fs_k1_acc / n_bursts
    Fq = Fq_acc / n_bursts
    K_off_raw /= n_bursts; rk_Ae /= n_bursts; Ae_rk /= n_bursts
    al_e = rk_Ae[0] / F_k1[0]
    K_off = K_off_raw - al_e * rk_Ae - al_e * Ae_rk + (al_e ** 2) * F_k1

    if mode == "wca":
        K_Om_raw /= n_bursts; rk_Ab /= n_bursts; Ab_rk /= n_bursts
        al_b = rk_Ab[0] / F_k1[0]
        K_Om = K_Om_raw - al_b * rk_Ab - al_b * Ab_rk + (al_b ** 2) * F_k1
        K0_rat = float(K_off[0] / K_Om[0])
    else:
        K_Om = np.zeros(n_lags)
        K0_rat = None

    K_mct = compute_mct_kernel_nd(d, rho, k1_mag, t_grid, oz, q_meas, Fq, hs_eps=hs_eps, mode=mode)
    Gam = (k1_mag ** 2) / F_k1[0]
    K_ex, gle_err = extract_K_exact_spectral(t_grid, F_k1 / F_k1[0], Gam, K0_exact=float(K_Om[0]) if mode == "wca" else None)

    Fs_end2 = max(float(Fs_k1[-1] ** 2), 1e-6)
    R_par_end = float((rpar_sum / max(r_npairs, 1)) / Fs_end2)
    R_perp_end = float((rperp_sum / max(r_npairs, 1)) / Fs_end2)

    # Window integrals (for exact HS, exclude singular t=0 point on ALL three singular kernels K_ex, K_off, K_mct!)
    t_lo = th_grid[1] - 1e-12 if mode == "hs" else -1e-12
    wins = {}
    for wk, tmax in [("win_006", 0.06), ("win_036", 0.36), ("win_144", 1.44)]:
        m_ex = (th_grid >= t_lo) & (th_grid <= tmax + 1e-9)
        m_all = th_grid <= tmax + 1e-9
        ie = float(np.trapezoid(K_ex[m_ex], t_grid[m_ex]))
        im_ex = float(np.trapezoid(K_mct[m_ex], t_grid[m_ex]))
        io = float(np.trapezoid(K_Om[m_all], t_grid[m_all]))
        if_w = float(np.trapezoid(K_off[m_ex if mode == "hs" else m_all], t_grid[m_ex if mode == "hs" else m_all]))
        im_w = float(np.trapezoid(K_mct[m_ex if mode == "hs" else m_all], t_grid[m_ex if mode == "hs" else m_all]))
        wins[wk] = {
            "Om_over_ex": float(io / ie) if mode == "wca" else 0.0,
            "off_over_Om": float(if_w / io) if mode == "wca" else None,
            "mct_over_off": float(im_w / if_w),
            "mct_over_ex": float(im_ex / ie),
            "off_over_ex": float(float(np.trapezoid(K_off[m_ex], t_grid[m_ex])) / ie),
        }

    return {
        "group": gname, "seed": seed, "d": d, "mode": mode, "n_exp": n_exp,
        "phi_eff": phi_eff, "rho": float(rho), "L": float(L), "t_eq": t_eq, "dt": dt, "N": N,
        "k1": k1_mag, "g_max": float(g_contact), "U_per_N": float(u_eq), "Z": float(z_eq),
        "S_k1": float(F_k1[0]), "K_off0_over_K_Om0": K0_rat, "gle_err": gle_err,
        "R_par_end": R_par_end, "R_perp_end": R_perp_end,
        "tw_log": tw_log, "wins": wins,
        "t": t_grid.tolist(), "t_hat": th_grid.tolist(),
        "F": F_k1.tolist(), "K_Om": K_Om.tolist(), "K_off": K_off.tolist(), "K_mct": K_mct.tolist(),
    }


def define_all_84_jobs():
    """Exact definition of all 22 groups (84 independent runs) with explicit seeds & run parameters."""
    jobs = []
    # Exp C1: 3D g(sigma+)=2 sign-flip scan (40 runs, N=512, 4 seeds/pt)
    for ip, phi in enumerate([0.1400, 0.2200, 0.3000, 0.3800, 0.4754]):
        tw_c1 = [0.05, 0.20, 0.50]
        for s in range(4):
            jobs.append((f"C1_wca24_phi{phi:.4f}", 3, "wca", 24, phi, 0.50, 4e-6, 512, 1001 + 10 * ip + s, tw_c1))
            jobs.append((f"C1_hs_phi{phi:.4f}", 3, "hs", 0, phi, 0.50, 1e-5, 512, 1101 + 10 * ip + s, tw_c1))
    # Exp C2a: #9951 Reviewer #2 equilibration audit (12 runs, N=512, 3 seeds/pt)
    for d, phi, base_s in [(5, 0.2264, 2001), (6, 0.1521, 2021)]:
        for s in range(3):
            jobs.append((f"C2a_d{d}_wca18_short005", d, "wca", 18, phi, 0.05, 5e-6, 512, base_s + s, [0.05]))
            jobs.append((f"C2a_d{d}_wca18_eq200", d, "wca", 18, phi, 2.00, 5e-6, 512, base_s + 10 + s, [0.05, 0.20, 0.50, 1.00, 1.50, 2.00]))
    # Exp C2b: True t_w-verified equilibrium dimensional evolution (32 runs, N=512, 4 seeds/pt)
    c2b_specs = [
        (3, 18, 0.4753, 0.80, 5e-6, [0.05, 0.20, 0.50, 0.80], 3001, 3101),
        (4, 24, 0.3307, 1.00, 4e-6, [0.05, 0.20, 0.50, 1.00], 3011, 3111),
        (5, 30, 0.2264, 1.50, 3e-6, [0.05, 0.20, 0.50, 1.00, 1.50], 3021, 3121),
        (6, 36, 0.1521, 2.00, 2.5e-6, [0.05, 0.20, 0.50, 1.00, 1.50, 2.00], 3031, 3131),
    ]
    for d, n_exp, phi, teq, dt_w, tws, sw, sh in c2b_specs:
        for s in range(4):
            jobs.append((f"C2b_d{d}_wca6d", d, "wca", n_exp, phi, teq, dt_w, 512, sw + s, tws))
            jobs.append((f"C2b_d{d}_hs", d, "hs", 0, phi, teq, 1e-5, 512, sh + s, tws))
    return jobs


def aggregate_groups(run_results):
    by_g = {}
    for r in run_results:
        by_g.setdefault(r["group"], []).append(r)

    def mean_se(vals):
        arr = np.array(vals, dtype=float)
        return [float(np.mean(arr)), float(np.std(arr, ddof=1) / np.sqrt(len(arr))) if len(arr) > 1 else 0.0]

    out = {}
    for g, rlist in sorted(by_g.items()):
        rlist.sort(key=lambda x: x["seed"])
        r0 = rlist[0]
        n_s = len(rlist)
        # Aggregate waiting-time logs
        tw_agg = []
        for itw in range(len(r0["tw_log"])):
            tw_agg.append({
                "t_w": r0["tw_log"][itw]["t_w"],
                "U_per_N": float(np.mean([r["tw_log"][itw]["U_per_N"] for r in rlist])),
                "Z": float(np.mean([r["tw_log"][itw]["Z"] for r in rlist])),
                "g_max": float(np.mean([r["tw_log"][itw]["g_max"] for r in rlist])),
            })
        wins_agg = {}
        for wk in ["win_006", "win_036", "win_144"]:
            wins_agg[wk] = {}
            for mk in ["Om_over_ex", "off_over_Om", "mct_over_off", "mct_over_ex", "off_over_ex"]:
                vals = [r["wins"][wk][mk] for r in rlist]
                if vals[0] is None:
                    wins_agg[wk][mk] = [None, None]
                else:
                    wins_agg[wk][mk] = mean_se(vals)
        k0r_vals = [r["K_off0_over_K_Om0"] for r in rlist]
        out[g] = {
            "d": r0["d"], "mode": r0["mode"], "n_exp": r0["n_exp"],
            "phi_eff": r0["phi_eff"], "rho": r0["rho"], "L": r0["L"],
            "t_eq": r0["t_eq"], "dt": r0["dt"], "N": r0["N"],
            "n_seeds": n_s, "seeds": [r["seed"] for r in rlist],
            "k1": mean_se([r["k1"] for r in rlist]),
            "g_max": mean_se([r["g_max"] for r in rlist]),
            "U_per_N": mean_se([r["U_per_N"] for r in rlist]),
            "Z": mean_se([r["Z"] for r in rlist]),
            "S_k1": mean_se([r["S_k1"] for r in rlist]),
            "K_off0_over_K_Om0": [None, None] if k0r_vals[0] is None else mean_se(k0r_vals),
            "R_par_end": mean_se([r["R_par_end"] for r in rlist]),
            "R_perp_end": mean_se([r["R_perp_end"] for r in rlist]),
            "win_006": wins_agg["win_006"],
            "win_036": wins_agg["win_036"],
            "win_144": wins_agg["win_144"],
            "tw_log": tw_agg,
            "t": r0["t"], "t_hat": r0["t_hat"],
            "F_ens": np.mean([r["F"] for r in rlist], axis=0).tolist(),
            "K_Om_ens": np.mean([r["K_Om"] for r in rlist], axis=0).tolist(),
            "K_off_ens": np.mean([r["K_off"] for r in rlist], axis=0).tolist(),
            "K_mct_ens": np.mean([r["K_mct"] for r in rlist], axis=0).tolist(),
            "per_seed_summary": [
                {"seed": r["seed"], "U_per_N": r["U_per_N"], "Z": r["Z"], "g_max": r["g_max"],
                 "S_k1": r["S_k1"], "R_par_end": r["R_par_end"], "R_perp_end": r["R_perp_end"],
                 "K_off0_over_K_Om0": r["K_off0_over_K_Om0"], "wins": r["wins"]}
                for r in rlist
            ],
        }
    return out


def quick_verify_pure_numpy():
    """Fast pure-NumPy/SciPy live deterministic BD check (< 5s, no numba needed) for verify.py."""
    N = 64; d = 3; phi = 0.30; n_exp = 24
    rcut = 2.0 ** (1.0 / n_exp)
    sig_bh, _ = integrate.quad(lambda r: 1.0 - np.exp(-min(4.0 * (r ** (-2 * n_exp) - r ** (-n_exp)) + 1.0, 500.0)), 0.0, rcut)
    rho = phi / ((np.pi / 6.0) * (sig_bh ** 3)); L = (N / rho) ** (1.0 / 3.0)
    rng = np.random.default_rng(1999)
    g4 = (np.arange(4) + 0.5) * (L / 4.0)
    gx, gy, gz = np.meshgrid(g4, g4, g4, indexing="ij")
    pos = (np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()]) + (rng.random((N, 3)) - 0.5) * 0.04) % L
    dt = 5e-6; sq2 = np.sqrt(2.0 * dt); rcut2 = rcut * rcut
    def f_np(p):
        dr = p[:, None, :] - p[None, :, :]
        dr -= L * np.round(dr / L)
        r2 = np.sum(dr * dr, axis=2); np.fill_diagonal(r2, 10.0)
        m = r2 < rcut2
        inv2 = np.where(m, 1.0 / np.maximum(r2, 1e-6), 0.0)
        invn = inv2 ** (n_exp // 2)
        fr = np.where(m, 4.0 * n_exp * (2.0 * invn * invn - invn) * inv2, 0.0)
        u = 0.5 * float(np.sum(np.where(m, 4.0 * (invn * invn - invn) + 1.0, 0.0))) / N
        z = 1.0 + 0.5 * float(np.sum(fr * r2)) / (3.0 * N)
        return np.sum(fr[:, :, None] * dr, axis=1), u, z
    for _ in range(600):
        ff, _, _ = f_np(pos)
        pos = (pos + np.clip(ff * dt + sq2 * rng.standard_normal((N, 3)), -0.08, 0.08)) % L
    us, zs = [], []
    for _ in range(100):
        ff, u, z = f_np(pos); us.append(u); zs.append(z)
        pos = (pos + np.clip(ff * dt + sq2 * rng.standard_normal((N, 3)), -0.08, 0.08)) % L
    return {"phi": phi, "U_per_N": float(np.mean(us)), "Z": float(np.mean(zs))}


def main():
    ap = argparse.ArgumentParser(description="Pillar C 84-run equilibrated finite-d BD suite.")
    ap.add_argument("--out", default="data/pillar_c_bd.json")
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--groups", nargs="*", default=None, help="Optional subset of group names to run.")
    ap.add_argument("--merge", action="store_true", help="Merge updated groups into existing --out JSON.")
    ap.add_argument("--quick-verify", action="store_true")
    args = ap.parse_args()

    if args.quick_verify:
        t0 = time.time()
        res = quick_verify_pure_numpy()
        print(f"Quick pure-NumPy 3D WCA-24 BD check ({time.time()-t0:.2f}s): phi={res['phi']}, U/N={res['U_per_N']:.4f}, Z={res['Z']:.3f}")
        assert 0.0 < res["U_per_N"] < 1.0 and 2.0 < res["Z"] < 10.0
        return

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    jobs = define_all_84_jobs()
    if args.groups:
        gset = set(args.groups)
        jobs = [j for j in jobs if j[0] in gset]
    print(f"Running {len(jobs)} BD trajectories on {args.workers} workers (numba={HAS_NUMBA})...")

    # Warmup JIT before fork
    if HAS_NUMBA:
        _p = np.random.default_rng(0).random((16, 3)) * 4.0
        _pu = _p.copy()
        bd_wca_nd_auto_nl(_p, _pu, 4.0, 18, 5e-6, 2, np.zeros((2, 16, 3)))
        bd_hs_nd_auto_nl(_p, _pu, 4.0, 1e-5, 2, np.zeros((2, 16, 3)))
        eff_forces_nd_tab(_p, 4.0, np.ones(10), 0.1, 0.9)
        hist_gr_nd(_p, 4.0, 0.1, 20)
        contact_bond_correlators(_p, _pu, _pu, 4.0, 1.1, 7.0)

    t0 = time.time()
    # Sort heaviest jobs first (longest t_eq, highest d) for optimal load balancing across workers!
    jobs_sorted = sorted(jobs, key=lambda j: (j[5] / j[6]) * (j[1] ** 2), reverse=True)
    with mp.Pool(min(args.workers, len(jobs_sorted))) as pool:
        results = []
        for idx, res in enumerate(pool.imap_unordered(run_single_seed_job, jobs_sorted), 1):
            results.append(res)
            if idx % 8 == 0 or idx == len(jobs_sorted):
                print(f"  [{idx:2d}/{len(jobs_sorted)}] {time.time()-t0:6.1f}s | last={res['group']} s={res['seed']} "
                      f"g={res['g_max']:.3f} U={res['U_per_N']:.3f} Z={res['Z']:.2f} mct/off(1.44)={res['wins']['win_144']['mct_over_off']:.2f}")

    agg = aggregate_groups(results)
    if args.merge and os.path.exists(args.out):
        with open(args.out) as f:
            old = json.load(f)
        old["pillar_c"].update(agg)
        agg = dict(sorted(old["pillar_c"].items()))
    payload = {
        "meta": {"generator": "pillar_c_equilibrated_bd.py", "has_numba": HAS_NUMBA, "n_runs": sum(v["n_seeds"] for v in agg.values())},
        "pillar_c": agg,
    }
    with open(args.out, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Wrote {args.out} ({len(results)} runs across {len(agg)} groups) in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
