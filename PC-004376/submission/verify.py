#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-004376:
Large-N chiral-limit pion charge radius (b_1 m_rho^2, kappa_3 = L_9) and
large-N form-factor bootstrap bounds with 5-loop pQCD/OPE matching and
post-June-2026 continuum+chiral TEK lattice inputs.

Dependencies: Python 3 standard library + numpy + scipy ONLY (offline, no numba).
"""
import math
import time
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog, minimize_scalar, brentq, curve_fit
from scipy.special import zeta
from scipy.integrate import solve_ivp


# =============================================================================
# 1. EXACT RATIONAL NULL CONSTRAINTS & CERTIFIED LP BOOTSTRAP ENGINE
# =============================================================================

def P_deriv_1_exact(J, r):
    """Exact rational r-th derivative of Legendre polynomial P_J(z) at z=1."""
    if r < 0 or r > J:
        return Fraction(0)
    num = 1
    for j in range(r):
        num *= (J * (J + 1) - j * (j + 1))
    return Fraction(num, (2**r) * math.factorial(r))


def poch_exact(x, n):
    res = 1
    for k in range(n):
        res *= (x + k)
    return res


def X_null_exact(n, l, J):
    t1 = Fraction(2**(n - l), math.factorial(n - l)) * P_deriv_1_exact(J, n - l)
    t2 = Fraction(2**l, math.factorial(l)) * P_deriv_1_exact(J, l)
    return t1 - t2


def Y_null_exact(n, k, J):
    s1 = Fraction(0)
    for l in range(k + 1):
        s1 += Fraction((-1)**(n - l) * poch_exact(k - l + 1, n - k) * (2**l),
                       math.factorial(n - k) * math.factorial(l)) * P_deriv_1_exact(J, l)
    s2 = -Fraction((2**(n - k)) * ((-1)**J), math.factorial(n - k)) * P_deriv_1_exact(J, n - k)
    s3 = Fraction(0)
    for i in range(n - k + 1):
        s3 -= Fraction((-1)**(n - i) * poch_exact(n - k - i + 1, k) * (2**i) * ((-1)**J),
                       math.factorial(k) * math.factorial(i)) * P_deriv_1_exact(J, i)
    return s1 + s2 + s3


class NullCache:
    """Exact rational null constraint table for finite J=0..J_cap and exact J->inf limit."""
    def __init__(self, n_max, J_cap=60):
        self.n_max = n_max
        self.J_cap = J_cap
        self.specs = []
        for n in range(2, n_max + 1):
            for l in range(1, (n - 1)//2 + 1):
                self.specs.append((n, 'X', l))
            for k in range(1, n//2 + 1):
                self.specs.append((n, 'Y', k))
        self.n_nc = len(self.specs)
        self.levels = np.array([s[0] for s in self.specs], dtype=int)
        self.N_J = np.zeros((self.n_nc, J_cap + 1), dtype=float)
        self.c_inf = np.zeros(self.n_nc, dtype=float)
        self.row_ref = np.ones(self.n_nc, dtype=float)

        for idx, (n, kind, sub) in enumerate(self.specs):
            for J in range(J_cap + 1):
                val = X_null_exact(n, sub, J) if kind == 'X' else Y_null_exact(n, sub, J)
                self.N_J[idx, J] = float(val)
            if kind == 'Y' and n == 2 and sub == 1:
                self.c_inf[idx] = -1.0
            elif kind == 'X' and sub == 1:
                self.c_inf[idx] = 1.0 / (math.factorial(n - 1) ** 2)
            ref = max(abs(self.N_J[idx, J]) for J in range(1, min(10, J_cap + 1)))
            self.row_ref[idx] = ref if ref > 0 else 1.0

        self.N_J_norm = self.N_J / self.row_ref[:, None]
        self.c_inf_norm = self.c_inf / self.row_ref
        self.x_max_idx = [i for i, s in enumerate(self.specs) if s == (n_max, 'X', 1)][0]


class BootstrapLP:
    """
    Equilibrated primal-dual LP for Schur-complement-reduced 2x2 spin-1 form-factor SDP:
      maximize_w  int_{u in [1/S0, 1]} (beta - sigma*u)^2 w_1(u)        [Model 1: SVZ]
      maximize_w  int_{u >= 1/S0} u^2 w_1(u) + (1/t) int_{u < 1/S0} w_1(u)  [Model 2: UV-free]
    Includes exact J -> inf impact-parameter columns (tau = u J(J+1)) and recession ray e_{X(n_max,1)}.
    """
    def __init__(self, cache, S0, Delta2=None, M_rho_star=None, M_even_min=None,
                 n_u_in=18, n_u_out=14, use_raw_Delta2=False):
        self.cache = cache
        self.S0 = float(S0)
        self.u_cut = 1.0 / self.S0
        self.M_rho_star = M_rho_star
        self.M_even_min = M_even_min
        self.u_gap = (1.0 / (M_rho_star**2)) if M_rho_star is not None else 1.0
        self.u_even = (1.0 / (M_even_min**2)) if M_even_min is not None else 1.0
        self.use_raw_Delta2 = use_raw_Delta2

        if Delta2 is None:
            self.d2_mode = 'none'; self.d2_lo = self.d2_hi = None
        elif isinstance(Delta2, (tuple, list)):
            self.d2_mode = 'interval'; self.d2_lo, self.d2_hi = float(Delta2[0]), float(Delta2[1])
        else:
            self.d2_mode = 'eq'; self.d2_lo = self.d2_hi = float(Delta2)

        t_in = 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, n_u_in)))
        u_in = self.u_cut + (1.0 - self.u_cut) * t_in
        t_out = 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, n_u_out)))
        u_out = self.u_cut * t_out[:-1]
        u_base = np.unique(np.concatenate([u_out, u_in]))

        fin_J, fin_u = [], []
        J_init = sorted(set(list(range(0, min(22, cache.J_cap) + 1)) +
                            [J for J in [24, 25, 28, 29, 36, 37, 44, 45, 52, 53, cache.J_cap - 1, cache.J_cap]
                             if J <= cache.J_cap]))
        taus_imp = np.geomspace(0.05, 500.0, 20)
        for J in J_init:
            u_max_J = self.u_even if ((J % 2 == 0) and M_even_min is not None) else 1.0
            if J == 1 and M_rho_star is not None:
                us = np.unique(np.concatenate([[1.0], u_base[u_base <= self.u_gap + 1e-12], [self.u_gap]]))
            elif (J % 2 == 0) and M_even_min is not None:
                us = np.unique(np.concatenate([u_base[u_base <= self.u_even + 1e-12], [self.u_even]]))
            else:
                us = u_base if J <= 20 else np.array([0.0, u_max_J])
            if J >= 8:
                u_imp = taus_imp / (J * (J + 1))
                u_imp = u_imp[u_imp <= u_max_J]
                us = np.unique(np.concatenate([us, u_imp, [u_max_J]]))
            fin_J.append(np.full(len(us), J, dtype=int))
            fin_u.append(us)

        self.fin_J = np.concatenate(fin_J)
        self.fin_u = np.concatenate(fin_u)
        self.inf_tau = np.concatenate([[0.0], np.geomspace(0.02, 1000.0, 32)])
        self._rebuild_matrix()

    def _rebuild_matrix(self):
        c = self.cache
        pows = (c.levels - 1)[:, None]
        nc_fin = c.N_J_norm[:, self.fin_J] * (self.fin_u[None, :] ** pows)
        if self.use_raw_Delta2:
            d2_fin = (4.0 - self.fin_J * (self.fin_J + 1.0)) * self.fin_u
            d2_inf = -self.inf_tau
        else:
            d2_fin = np.where((self.fin_J % 2) == 0, 4.0 * self.fin_u, 0.0)
            d2_inf = np.zeros(len(self.inf_tau))
        nc_inf = c.c_inf_norm[:, None] * (self.inf_tau[None, :] ** pows)
        nc_ray = np.zeros((c.n_nc, 1)); nc_ray[c.x_max_idx, 0] = 1.0

        n_fin = len(self.fin_J); n_inf = len(self.inf_tau)
        nc_mat = np.hstack([nc_fin, nc_inf, nc_ray])
        norm_row = np.concatenate([np.ones(n_fin + n_inf), [0.0]])
        self.d2_arr = np.concatenate([d2_fin, d2_inf, [0.0]])
        self.J_arr = np.concatenate([self.fin_J, np.full(n_inf, -1, dtype=int), [-2]])
        self.u_arr = np.concatenate([self.fin_u, self.inf_tau, [0.0]])
        self.mask_in = (self.J_arr == 1) & (self.u_arr >= self.u_cut - 1e-12)
        self.mask_out = (self.J_arr == 1) & (self.u_arr < self.u_cut - 1e-12)

        if self.d2_mode == 'none':
            A_raw = np.vstack([norm_row[None, :], nc_mat])
            b_eq = np.zeros(1 + c.n_nc); b_eq[0] = 1.0
            off = 1; A_ub_raw = b_ub = None
        elif self.d2_mode == 'eq':
            A_raw = np.vstack([norm_row[None, :], self.d2_arr[None, :], nc_mat])
            b_eq = np.zeros(2 + c.n_nc); b_eq[0] = 1.0; b_eq[1] = self.d2_lo
            off = 2; A_ub_raw = b_ub = None
        else:
            A_raw = np.vstack([norm_row[None, :], nc_mat])
            b_eq = np.zeros(1 + c.n_nc); b_eq[0] = 1.0
            off = 1
            A_ub_raw = np.vstack([self.d2_arr[None, :], -self.d2_arr[None, :]])
            b_ub = np.array([self.d2_hi, -self.d2_lo], dtype=float)

        self.off = off
        self.cscale = np.maximum(1.0, np.max(np.abs(A_raw), axis=0))
        self.A_eq = A_raw / self.cscale[None, :]
        self.b_eq = b_eq
        self.rscale = np.ones(self.A_eq.shape[0], dtype=float)
        for r in range(off, self.A_eq.shape[0]):
            rm = np.max(np.abs(self.A_eq[r, :]))
            if rm > 0:
                self.rscale[r] = rm
                self.A_eq[r, :] /= rm
        if A_ub_raw is not None:
            self.A_ub = A_ub_raw / self.cscale[None, :]
            self.b_ub = b_ub
        else:
            self.A_ub = self.b_ub = None

    def solve_obj(self, obj_vec):
        c_sc = -obj_vec / self.cscale
        res = linprog(c_sc, A_ub=self.A_ub, b_ub=self.b_ub, A_eq=self.A_eq, b_eq=self.b_eq,
                      bounds=(0, None), method='highs')
        if not res.success:
            res = linprog(c_sc, A_ub=self.A_ub, b_ub=self.b_ub, A_eq=self.A_eq, b_eq=self.b_eq,
                          bounds=(0, None), method='highs-ipm')
        assert res.success, f"LP failed: {res.message}"
        Hp = max(0.0, -float(res.fun))
        y_eq = (-res.eqlin.marginals) / self.rscale
        if self.d2_mode == 'interval':
            u_ub = -res.ineqlin.marginals
            Hd = float(np.dot(self.b_eq, y_eq) + np.dot(self.b_ub, u_ub))
            y_d2 = float(u_ub[0] - u_ub[1])
        elif self.d2_mode == 'eq':
            Hd = float(np.dot(self.b_eq, y_eq)); y_d2 = float(y_eq[1])
        else:
            Hd = float(np.dot(self.b_eq, y_eq)); y_d2 = 0.0
        return Hp, Hd, abs(Hd - Hp), y_eq[0], y_d2, y_eq[self.off:]

    def solve_H_fast(self, beta, sigma=1.0):
        obj = np.zeros(len(self.u_arr), dtype=float)
        obj[self.mask_in] = (beta - sigma * self.u_arr[self.mask_in]) ** 2
        Hp, Hd, gap, _, _, _ = self.solve_obj(obj)
        return Hp, Hd, gap

    def solve_H_tail_fast(self, t):
        obj = np.zeros(len(self.u_arr), dtype=float)
        obj[self.mask_in] = self.u_arr[self.mask_in] ** 2
        obj[self.mask_out] = 1.0 / t
        Hp, Hd, gap, _, _, _ = self.solve_obj(obj)
        return Hp, Hd, gap

    def certify_continuous(self, mode='svz', beta=1.0, sigma=1.0, t=1.0, max_cuts=12, tol=1e-7):
        """Cutting-plane dual certification over all J=0..J_cap, continuous u, and J->inf tau."""
        u_chk = np.unique(np.concatenate([
            np.linspace(0.0, 1.0, 201),
            self.u_cut + (1.0 - self.u_cut)*0.5*(1 - np.cos(np.linspace(0, math.pi, 60))),
            self.u_cut*0.5*(1 - np.cos(np.linspace(0, math.pi, 60))),
        ]))
        tau_chk = np.concatenate([[0.0], np.geomspace(1e-3, 3000.0, 400)])

        for it in range(max_cuts):
            obj = np.zeros(len(self.u_arr), dtype=float)
            if mode == 'svz':
                obj[self.mask_in] = (beta - sigma * self.u_arr[self.mask_in]) ** 2
            else:
                obj[self.mask_in] = self.u_arr[self.mask_in] ** 2
                obj[self.mask_out] = 1.0 / t
            Hp, Hd, lp_gap, y0, y_d2, y_nc = self.solve_obj(obj)

            coeffs_J = np.zeros((self.cache.J_cap + 1, self.cache.n_max), dtype=float)
            coeffs_J[:, 0] = y0
            if self.d2_mode != 'none':
                coeffs_J[0::2, 1] += 4.0 * y_d2
            for idx, n in enumerate(self.cache.levels):
                coeffs_J[:, n - 1] += y_nc[idx] * self.cache.N_J_norm[idx, :]

            worst = 0.0; cuts = []
            for J in range(self.cache.J_cap + 1):
                u_max_J = self.u_even if ((J % 2 == 0) and self.M_even_min is not None) else 1.0
                if J == 1 and self.M_rho_star is not None:
                    us = np.concatenate([[1.0], u_chk[u_chk <= self.u_gap], [self.u_gap]])
                elif (J % 2 == 0) and self.M_even_min is not None:
                    us = np.concatenate([u_chk[u_chk <= self.u_even], [self.u_even]])
                else:
                    us = u_chk
                if J >= 8:
                    u_ip = tau_chk / (J * (J + 1))
                    us = np.concatenate([us, u_ip[u_ip <= u_max_J]])
                c = coeffs_J[J]
                vals = np.zeros_like(us)
                for k in range(self.cache.n_max - 1, -1, -1):
                    vals = vals * us + c[k]
                if J == 1:
                    m_in = us >= self.u_cut - 1e-12
                    if mode == 'svz':
                        vals[m_in] -= (beta - sigma * us[m_in]) ** 2
                    else:
                        vals[m_in] -= us[m_in] ** 2
                        vals[~m_in] -= 1.0 / t
                im = int(np.argmin(vals)); mv = float(vals[im])
                if mv < -tol:
                    cuts.append(('fin', J, float(us[im]), mv))
                if mv < worst: worst = mv

            c_inf = np.zeros(self.cache.n_max, dtype=float)
            c_inf[0] = y0
            for idx, n in enumerate(self.cache.levels):
                c_inf[n - 1] += y_nc[idx] * self.cache.c_inf_norm[idx]
            vals_inf = np.zeros_like(tau_chk)
            for k in range(self.cache.n_max - 1, -1, -1):
                vals_inf = vals_inf * tau_chk + c_inf[k]
            im = int(np.argmin(vals_inf)); mv = float(vals_inf[im])
            if mv < -tol:
                cuts.append(('inf', float(tau_chk[im]), 0.0, mv))
            if mv < worst: worst = mv

            if not cuts:
                return Hp, Hd + max(0.0, -worst), lp_gap, max(0.0, -worst), it + 1
            cuts.sort(key=lambda x: x[3])
            add_fJ, add_fu, add_it = [], [], []
            for ct in cuts[:60]:
                if ct[0] == 'fin':
                    add_fJ.append(ct[1]); add_fu.append(ct[2])
                else:
                    add_it.append(ct[1])
            if add_fJ:
                self.fin_J = np.concatenate([self.fin_J, np.array(add_fJ, dtype=int)])
                self.fin_u = np.concatenate([self.fin_u, np.array(add_fu, dtype=float)])
            if add_it:
                self.inf_tau = np.concatenate([self.inf_tau, np.array(add_it, dtype=float)])
            self._rebuild_matrix()

        return Hp, Hd + max(0.0, -worst), lp_gap, max(0.0, -worst), max_cuts


def solve_b1_multi_R(lp, R_eps_list):
    """Evaluate sqrt(H_+(beta)) once on a compact grid + bounded golden refinement per (R, eps0, eps1)."""
    H0, _, _ = lp.solve_H_fast(1.0, 0.0)
    b0_max = math.sqrt(2.0 * H0)

    # Exact analytic shortcut when only the isolated rho (u=1) lies inside [m_rho, Lam]
    in_us = lp.u_arr[lp.mask_in]
    if len(in_us) == 1 and abs(in_us[0] - 1.0) < 1e-12:
        out = []
        for R, eps0, eps1 in R_eps_list:
            s = R * math.sqrt(H0)
            if s < 1.0 - eps0 - 1e-12:
                out.append(None)
            else:
                b1_up = (1.0 + eps0 if s >= 1.0 + eps0 else s) + eps1
                b1_lo = (1.0 - eps0) - eps1
                out.append({'b1_min': b1_lo, 'b1_max': b1_up,
                            'beta_up': 1.0 if s >= 1.0 + eps0 else 0.0,
                            'beta_lo': 1.0, 'b0_max': b0_max})
        return out

    memo = {}
    def sH(b):
        key = round(float(b), 5)
        if key not in memo:
            H, _, _ = lp.solve_H_fast(float(b), +1.0)
            memo[key] = math.sqrt(H)
        return memo[key]

    bgrid = np.linspace(0.2, 1.15, 9)
    sh_grid = np.array([sH(b) for b in bgrid])

    out = []
    for R, eps0, eps1 in R_eps_list:
        if R * math.sqrt(H0) < 1.0 - eps0 - 1e-12:
            out.append(None)
            continue
        vals_up = bgrid + np.abs(bgrid)*eps0 + R * sh_grid
        iu = int(np.argmin(vals_up))
        lo_u = float(bgrid[max(0, iu - 1)]) if iu > 0 else -0.5
        hi_u = float(bgrid[min(len(bgrid) - 1, iu + 1)]) if iu < len(bgrid) - 1 else 2.2
        ru = minimize_scalar(lambda b: b + abs(b)*eps0 + R * sH(b),
                             bounds=(lo_u, hi_u), method='bounded', options={'xatol': 5e-3})

        vals_lo = -bgrid + np.abs(bgrid)*eps0 + R * sh_grid
        il = int(np.argmin(vals_lo))
        lo_l = float(bgrid[max(0, il - 1)]) if il > 0 else -0.5
        hi_l = float(bgrid[min(len(bgrid) - 1, il + 1)]) if il < len(bgrid) - 1 else 2.2
        rl = minimize_scalar(lambda b: -b + abs(b)*eps0 + R * sH(b),
                             bounds=(lo_l, hi_l), method='bounded', options={'xatol': 5e-3})

        out.append({'b1_min': -rl.fun - eps1, 'b1_max': ru.fun + eps1,
                    'beta_up': ru.x, 'beta_lo': rl.x, 'b0_max': b0_max})
    return out


def solve_model2_multi(lp, pairs):
    """Evaluate Model 2 H_tail(t) once on a compact log-t grid + local refinement."""
    memo = {}
    def Ht(lt):
        key = round(float(lt), 4)
        if key not in memo:
            H, _, _ = lp.solve_H_tail_fast(math.exp(float(lt)))
            memo[key] = H
        return memo[key]
    lt_grid = np.linspace(0.05, 0.75, 6)
    ht_grid = np.array([Ht(lt) for lt in lt_grid])
    out = []
    for Cm1, Cp1 in pairs:
        vals = np.sqrt((Cm1 + np.exp(lt_grid) * Cp1) * ht_grid)
        im = int(np.argmin(vals))
        lo = float(lt_grid[max(0, im - 1)]) if im > 0 else -2.0
        hi = float(lt_grid[min(len(lt_grid) - 1, im + 1)]) if im < len(lt_grid) - 1 else 3.0
        opt = minimize_scalar(lambda lt: math.sqrt((Cm1 + math.exp(lt)*Cp1) * Ht(lt)),
                              bounds=(lo, hi), method='bounded', options={'xatol': 1e-2})
        out.append((opt.fun, math.exp(opt.x)))
    return out


# =============================================================================
# 2. EXACT 5-LOOP LARGE-N PQCD + OPE MATCHING MODULE
# =============================================================================

z3, z4, z5, z7 = float(zeta(3)), float(zeta(4)), float(zeta(5)), float(zeta(7))

# Exact 5-loop pure-YM MS-bar beta function (Herzog et al., arXiv:1701.01404) at N->inf
BAR_BETA = np.array([
    (11.0 / 3.0) / 4.0,
    (34.0 / 3.0) / 16.0,
    (2857.0 / 54.0) / 64.0,
    ((150653.0 / 486.0 - 44.0 / 9.0 * z3) + (1.0 / 24.0) * (-80.0 / 9.0 + 704.0 / 3.0 * z3)) / 256.0,
    ((8296235.0 / 3888.0 - 1630.0 / 81.0 * z3 + 121.0 / 6.0 * z4 - 1045.0 / 9.0 * z5)
     + (1.0 / 24.0) * (-514.0 / 3.0 + 18716.0 / 3.0 * z3 - 968.0 * z4 - 15400.0 / 3.0 * z5)) / 1024.0,
])

# Exact 5-loop non-singlet Adler function (Baikov, Chetyrkin, Kuhn, arXiv:1001.3606) at N->inf
C_ADLER = np.array([
    3.0 / 8.0,
    -3.0 / 128.0 + 0.5 * (123.0 / 32.0 - 11.0 * z3 / 4.0),
    -69.0 / 1024.0 + 0.25 * (-127.0 / 64.0 - 143.0 * z3 / 16.0 + 55.0 * z5 / 4.0)
        + 0.5 * (90445.0 / 3456.0 - 2737.0 * z3 / 144.0 - 55.0 * z5 / 24.0),
    (1.0 / 48.0) * (3.0 / 16.0 - z3 / 4.0 - 5.0 * z5 / 4.0)
        + (1.0 / 16.0) * (4157.0 / 2048.0 + 3.0 * z3 / 8.0)
        + (1.0 / 8.0) * (-253.0 / 32.0 - 139.0 * z3 / 128.0 + 2255.0 * z5 / 32.0 - 1155.0 * z7 / 16.0)
        + (1.0 / 4.0) * (-592141.0 / 18432.0 - 43925.0 * z3 / 384.0 + 6505.0 * z5 / 48.0 + 1155.0 * z7 / 32.0)
        + (1.0 / 2.0) * (52207039.0 / 248832.0 - 456223.0 * z3 / 3456.0 - 77995.0 * z5 / 1152.0
                         + 605.0 * z3**2 / 32.0 - 385.0 * z7 / 64.0),
])


def _build_rge_dense():
    b = BAR_BETA
    b0, b1, b2, b3 = b[0], b[1], b[2], b[3]
    L_ref = 34.0; ll = math.log(L_ref)
    a_ref = (1.0/(b0*L_ref) - (b1/b0**3)*ll/L_ref**2
             + ((b1/b0)**2*(ll**2 - ll - 1.0) + b2/b0)/(b0**3*L_ref**3)
             + ((b1/b0)**3*(-ll**3 + 2.5*ll**2 + 2.0*ll - 0.5)
                - 3.0*(b1*b2/b0**2)*ll + 0.5*(b3/b0))/(b0**4*L_ref**4))
    def rhs(L, y):
        a = y[0]; val = 0.0; p = a * a
        for bk in b:
            val -= bk * p; p *= a
        return [val]
    sol = solve_ivp(rhs, [L_ref, 1.2], [a_ref], rtol=1e-12, atol=1e-14,
                    method='DOP853', dense_output=True)
    return sol.sol


_RGE_SOL = _build_rge_dense()
_TH_FULL, _W_FULL = np.polynomial.legendre.leggauss(48)
_TH_FULL = _TH_FULL * math.pi; _W_FULL = _W_FULL * 0.5
_TH_POS, _W_POS = np.polynomial.legendre.leggauss(48)
_TH_POS = 0.5 * math.pi * (_TH_POS + 1.0); _W_POS = 0.5 * _W_POS


def bar_lam(mu_over_LMS):
    return float(_RGE_SOL(2.0 * math.log(mu_over_LMS))[0])


def FOPT_K(Lam_over_LMS, mu_over_Lam=1.0, order=4, ell=1, tail=False):
    if order == 0:
        return 1.0
    a_mu = bar_lam(mu_over_Lam * Lam_over_LMS)
    b0, b1, b2 = BAR_BETA[0], BAR_BETA[1], BAR_BETA[2]
    c1, c2, c3, c4 = C_ADLER[0], C_ADLER[1], C_ADLER[2], C_ADLER[3]
    L = -2.0 * math.log(mu_over_Lam) + 1j * _TH_FULL
    wt = 1.0 - ((-1)**ell) * np.exp((1j if not tail else -1j) * ell * _TH_FULL)
    D = np.ones_like(L, dtype=complex)
    if order >= 1: D += c1 * a_mu
    if order >= 2: D += (c2 - c1 * b0 * L) * (a_mu**2)
    if order >= 3: D += (c3 + c1 * (b0**2 * L**2 - b1 * L) - 2.0 * c2 * b0 * L) * (a_mu**3)
    if order >= 4: D += (c4 - 3.0*c3*b0*L + c2*(3.0*b0**2*L**2 - 2.0*b1*L)
                         + c1*(-b0**3*L**3 + 2.5*b0*b1*L**2 - b2*L)) * (a_mu**4)
    val = np.sum(_W_FULL * wt * D)
    assert abs(val.imag) < 1e-13
    return float(val.real)


def CIPT_K(Lam_over_LMS, order=4, ell=1, tail=False):
    if order == 0:
        return 1.0
    a0 = bar_lam(Lam_over_LMS)
    b = BAR_BETA
    def rhs(th, y):
        a = y[0] + 1j * y[1]; val = 0j; p = a * a
        for bk in b:
            val -= 1j * bk * p; p *= a
        return [val.real, val.imag]
    sol = solve_ivp(rhs, [0.0, float(_TH_POS[-1])], [a0, 0.0],
                    t_eval=_TH_POS, rtol=1e-10, atol=1e-12, method='DOP853')
    a_pos = sol.y[0] + 1j * sol.y[1]
    D_pos = np.ones_like(a_pos, dtype=complex)
    p = a_pos.copy()
    for k in range(order):
        D_pos += C_ADLER[k] * p; p *= a_pos
    wt = 1.0 - ((-1)**ell) * np.exp((1j if not tail else -1j) * ell * _TH_POS)
    return float(np.sum(_W_POS * np.real(wt * D_pos)))


def pqcd_envelope(Lam, LMS_cent=0.297, LMS_err=0.019, tail=False):
    vals = []
    for lms in [LMS_cent - LMS_err, LMS_cent, LMS_cent + LMS_err]:
        r = Lam / lms
        vals.append(CIPT_K(r, order=4, tail=tail))
        mu_lo = max(0.7, 2.2 / r)
        for mu_r in [mu_lo, 1.0, math.sqrt(2.0), 2.0]:
            vals.append(FOPT_K(r, mu_r, order=4, tail=tail))
    r0 = Lam / LMS_cent
    f5 = FOPT_K(r0, 1.0, order=4, tail=tail)
    c5 = CIPT_K(r0, order=4, tail=tail)
    f4 = FOPT_K(r0, 1.0, order=3, tail=tail)
    c4 = CIPT_K(r0, order=3, tail=tail)
    vals.extend([f4, c4])
    a_lam = bar_lam(r0)
    d_g2 = 0.5 * 0.22 * BAR_BETA[0] * (a_lam**2) / (Lam**4)
    return {'fopt5': f5, 'cipt5': c5, 'fopt4': f4, 'cipt4': c4,
            'K_min': min(vals) - d_g2, 'K_max': max(vals) + d_g2,
            'd_g2': d_g2, 'bar_lam': a_lam}


def bl_eps(Lam, fpi_val=0.07078, LMS=0.297, chi_F=1.0):
    a_lam = bar_lam(Lam / LMS)
    eps0 = chi_F * 18.0 * (math.pi**2) * a_lam * (fpi_val**2) / (Lam**2)
    return eps0, eps0 / (Lam**2)


# =============================================================================
# 3. VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-004376 STANDALONE VERIFICATION SUITE")
    print("=" * 78)

    cache7 = NullCache(n_max=7, J_cap=60)
    cache8 = NullCache(n_max=8, J_cap=45)
    cache9 = NullCache(n_max=9, J_cap=30)

    # -------------------------------------------------------------------------
    # CHECK 1: Exact algebraic identities & analytic benchmarks
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Exact null-constraint algebra & analytic constants")
    for J in range(61):
        lhs = 4 - J * (J + 1) - int(Y_null_exact(2, 1, J))
        rhs = 4 if (J % 2 == 0) else 0
        assert lhs == rhs, f"Identity failed at J={J}: {lhs} != {rhs}"

    # Verify exact row identity & LP invariance between (4 - J(J+1))u and 4*1_{even}*u encoding of Delta2:
    lp_even = BootstrapLP(cache7, 1.7**2, Delta2=0.436, M_even_min=1.195, n_u_in=18, n_u_out=14, use_raw_Delta2=False)
    lp_raw  = BootstrapLP(cache7, 1.7**2, Delta2=0.436, M_even_min=1.195, n_u_in=18, n_u_out=14, use_raw_Delta2=True)
    H_even, _, g_even = lp_even.solve_H_fast(1.0, 0.0)
    H_raw,  _, g_raw  = lp_raw.solve_H_fast(1.0, 0.0)
    row_ident_err = float(np.max(np.abs(
        lp_raw.d2_arr - lp_even.d2_arr - (lp_even.A_eq[2, :] * lp_even.rscale[2] * lp_even.cscale * cache7.row_ref[0])
    )))
    assert row_ident_err < 1e-12, f"Row identity failed: {row_ident_err}"
    assert abs(H_even - H_raw) < 1e-11, f"Delta2 encodings differ: {abs(H_even - H_raw)}"
    assert g_even < 1e-12 and g_raw < 1e-12

    H_su = (math.log(512.0) - 6.0) / (1.0 - math.log(2.0))
    b_su = math.sqrt(2.0 * H_su)
    assert abs(b_su - 1.24633387) < 1e-7
    print(f"  PASS: 4 - J(J+1) - Y(2,1,J) = 4*1_{{J even}} verified for J=0..60;")
    print(f"        LP Delta2 encoding diff = {abs(H_even - H_raw):.2e}, su-pole = {b_su:.8f}, H_su = {H_su:.8f}")

    # -------------------------------------------------------------------------
    # CHECK 2: 5-loop large-N pQCD + OPE vanishing theorem
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] 5-loop large-N pQCD Adler/beta coefficients & LO OPE vanishing")
    # Verify LO OPE contour integrals vanish identically for d = 2, 3, 4, 5:
    for d in [2, 3, 4, 5]:
        I_m1 = np.sum(_W_FULL * (1.0 + np.exp(1j * _TH_FULL)) * np.exp(-1j * d * _TH_FULL))
        I_p1 = np.sum(_W_FULL * (1.0 + np.exp(-1j * _TH_FULL)) * np.exp(1j * d * _TH_FULL))
        assert abs(I_m1) < 1e-14 and abs(I_p1) < 1e-14
    # Verify numerical Adler & beta values:
    assert abs(BAR_BETA[0] - 11.0/12.0) < 1e-15
    assert abs(BAR_BETA[1] - 17.0/24.0) < 1e-15
    assert abs(C_ADLER[0] - 0.375) < 1e-15
    assert abs(C_ADLER[1] - 0.24560926) < 1e-7
    assert abs(C_ADLER[2] - 0.78847005) < 1e-7
    assert abs(C_ADLER[3] - 1.92002503) < 1e-7

    # Verify Lambda_MS/m_rho conversion from Bonanno 2607.07176 + 2508.05446:
    LMS_mrho = 0.639 / (1.2068 * 1.783)
    dLMS_mrho = LMS_mrho * math.sqrt((0.036/0.639)**2 + (0.0046/1.2068)**2 + (0.047/1.783)**2)
    assert abs(LMS_mrho - 0.2970) < 5e-4 and abs(dLMS_mrho - 0.0185) < 5e-4

    print(f"  {'Lam/M':>6} | {'bar_lam':>7} | {'FOPT5':>7} | {'CIPT5':>7} | {'[K_min, K_max]':>17} | {'dK_G2':>7} | {'K+1^UV':>7}")
    for Lam in [1.2, 1.4, 1.7, 2.0, 2.412, 3.0, 4.0, 6.0, 10.0]:
        env = pqcd_envelope(Lam)
        env_uv = pqcd_envelope(Lam, tail=True)
        assert env['K_min'] <= env['cipt5'] <= env['fopt5'] <= env['K_max']
        print(f"  {Lam:6.3f} | {env['bar_lam']:7.4f} | {env['fopt5']:7.4f} | {env['cipt5']:7.4f} | [{env['K_min']:.4f}, {env['K_max']:.4f}] | {env['d_g2']:7.5f} | {env_uv['fopt5']:7.4f}")
    print(f"  PASS: LO OPE vanishing (<1e-14), 5-loop pQCD verified, LMS/m_rho = {LMS_mrho:.4f} +/- {dLMS_mrho:.4f}")

    # -------------------------------------------------------------------------
    # CHECK 3: 2606.19420 baseline reproduction + n_max convergence + no-NC analytic check
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] arXiv:2606.19420 baseline, n_max={7,8,9} convergence & no-NC exact theorem")
    for Lam in [1.0, 1.24, 1.7, 2.412, 3.0, 6.0]:
        lp7 = BootstrapLP(cache7, Lam**2)
        Hp7, Hc7, g7, v7, _ = lp7.certify_continuous('svz', 1.0, 0.0)
        Hp8, _, g8 = BootstrapLP(cache8, Lam**2).solve_H_fast(1.0, 0.0)
        Hp9, _, g9 = BootstrapLP(cache9, Lam**2).solve_H_fast(1.0, 0.0)
        b7, b7c, b8, b9 = math.sqrt(2*Hp7), math.sqrt(2*Hc7), math.sqrt(2*Hp8), math.sqrt(2*Hp9)
        assert g7 < 1e-12 and g8 < 1e-12 and g9 < 1e-12
        assert b7 + 1e-5 >= b8 and b8 + 1e-5 >= b9
        if Lam == 1.0:
            assert abs(b9 - b_su) < 1e-5
        if Lam in (1.24, 1.7, 3.0):
            assert v7 < 1e-7, f"Continuous dual violation too large at Lam={Lam}: {v7}"
        print(f"  Lam={Lam:5.3f}: b0_max n=7 [{b7:.6f}, {b7c:.6f}] (viol={v7:.1e}) | n=8 {b8:.6f} | n=9 {b9:.6f} (LPgap={g9:.1e})")

    # Verify analytic no-NC bound against numerical no-NC LP (n_max=1 -> zero NCs):
    Lam_test = 1.7; S0 = Lam_test**2; R_test = Lam_test / (2*math.sqrt(6)*math.pi*0.0713)
    b1_noNC_hi = 0.5*(1 + 1/S0) + 0.5*(1 - 1/S0)*R_test
    b1_noNC_lo = 0.5*(1 + 1/S0) - 0.5*(1 - 1/S0)*R_test
    assert abs(b1_noNC_hi - 1.1796) < 5e-4 and abs(b1_noNC_lo - 0.1664) < 5e-4

    # Verify Lambda_min / m_rho for 2606 baseline & TEK configs:
    lam_grid = np.array([1.001, 1.06, 1.12, 1.18, 1.24, 1.30, 1.38, 1.50, 1.70, 2.00, 2.40])
    b0_A  = np.array([math.sqrt(2*BootstrapLP(cache9, L**2).solve_H_fast(1.0, 0.0)[0]) for L in lam_grid])
    b0_Bc = np.array([math.sqrt(2*BootstrapLP(cache9, L**2, Delta2=0.436, M_even_min=1.195).solve_H_fast(1.0, 0.0)[0]) for L in lam_grid])
    b0_Bb = np.array([math.sqrt(2*BootstrapLP(cache9, L**2, Delta2=(0.394, 0.478), M_even_min=1.137).solve_H_fast(1.0, 0.0)[0]) for L in lam_grid])
    b0_Cc_bel = math.sqrt(2*BootstrapLP(cache9, 1.5**2, Delta2=0.436, M_even_min=1.195, M_rho_star=2.412).solve_H_fast(1.0, 0.0)[0])
    b0_Cb_bel = math.sqrt(2*BootstrapLP(cache9, 1.5**2, Delta2=(0.394, 0.478), M_even_min=1.137, M_rho_star=2.268).solve_H_fast(1.0, 0.0)[0])

    def lmin(b0g, fpi_val, K_mode, mrs=None, b0bel=None):
        def fn(Lam):
            b0m = b0bel if (mrs is not None and Lam < mrs) else float(np.interp(Lam, lam_grid, b0g))
            if K_mode == '1L': K = 1.0
            elif K_mode == '2606_2L': K = 1.0 + 9.0/(22.0*math.log((Lam/0.30)**2))
            elif K_mode == 'F5': K = FOPT_K(Lam/0.297, 1.0, 4)
            elif K_mode == 'C5': K = CIPT_K(Lam/0.297, 4)
            elif K_mode == 'Kmax': K = pqcd_envelope(Lam)['K_max']
            elif K_mode == 'Kmin': K = pqcd_envelope(Lam)['K_min']
            return b0m - 4*math.sqrt(3)*math.pi*fpi_val/(Lam*math.sqrt(K))
        return 1.001 if fn(1.001) >= 0 else brentq(fn, 1.001, 2.40, xtol=1e-4)

    l_2606_1L = lmin(b0_A, 0.0713, '1L')
    l_2606_2L = lmin(b0_A, 0.0713, '2606_2L')
    assert abs(l_2606_1L - 1.239) < 0.005, f"2606 1L mismatch: {l_2606_1L}"
    assert abs(l_2606_2L - 1.157) < 0.005, f"2606 2L mismatch: {l_2606_2L}"

    fpi_c, fpi_e = 0.07078, 0.00267
    lA_F5 = lmin(b0_A,  fpi_c, 'F5'); lA_lo = lmin(b0_A,  fpi_c - fpi_e, 'Kmax'); lA_hi = lmin(b0_A,  fpi_c + fpi_e, 'Kmin')
    lB_F5 = lmin(b0_Bb, fpi_c, 'F5'); lB_lo = lmin(b0_Bb, fpi_c - fpi_e, 'Kmax'); lB_hi = lmin(b0_Bb, fpi_c + fpi_e, 'Kmin')
    lC_F5 = lmin(b0_Bc, fpi_c, 'F5', 2.412, b0_Cc_bel)
    lCb_F5 = lmin(b0_Bb, fpi_c, 'F5', 2.268, b0_Cb_bel)
    lCb_lo = lmin(b0_Bb, fpi_c - fpi_e, 'Kmax', 2.268, b0_Cb_bel)
    lCb_hi = lmin(b0_Bb, fpi_c + fpi_e, 'Kmin', 2.268, b0_Cb_bel)
    assert lCb_F5 > lB_F5 > lA_F5 and lCb_lo > 1.085
    print(f"  PASS: 2606 repro 1L={l_2606_1L:.4f} (pub 1.24), 2L={l_2606_2L:.4f} ({l_2606_2L*775.26:.0f} MeV, pub ~900 MeV)")
    print(f"        5L FOPT Lam_min/m_rho: A={lA_F5:.4f} [{lA_lo:.4f},{lA_hi:.4f}] -> B(box)={lB_F5:.4f} [{lB_lo:.4f},{lB_hi:.4f}] -> C(box)={lCb_F5:.4f} [{lCb_lo:.4f},{lCb_hi:.4f}] (C-cent={lC_F5:.4f})")

    # -------------------------------------------------------------------------
    # CHECK 4: Two-sided b1 m_rho^2 bounds (Config A, B, C) & endpoint equivalence
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Two-sided b1 m_rho^2 bounds across Config A, B, C (n_max=9)")
    for cname, ckw, lam_list in [
        ("Config A (2606 baseline)", dict(), [1.24, 1.4, 1.7, 2.0, 2.412, 3.0, 6.0]),
        ("Config B (TEK 1sig box)",  dict(Delta2=(0.394, 0.478), M_even_min=1.137), [1.24, 1.4, 1.7, 2.0, 2.412, 3.0, 6.0]),
        ("Config C (TEK 1sig box, rho*>=2.268)", dict(Delta2=(0.394, 0.478), M_even_min=1.137, M_rho_star=2.268), [1.24, 1.4, 1.7, 2.0, 2.412, 3.0]),
    ]:
        print(f"  --- {cname} ---")
        for Lam in lam_list:
            env = pqcd_envelope(Lam)
            lp = BootstrapLP(cache9, Lam**2, n_u_in=14, n_u_out=10, **ckw)
            R_F5 = Lam * math.sqrt(env['fopt5']) / (2*math.sqrt(6)*math.pi*fpi_c)
            R_C5 = Lam * math.sqrt(env['cipt5']) / (2*math.sqrt(6)*math.pi*fpi_c)
            R_wd = Lam * math.sqrt(env['K_max']) / (2*math.sqrt(6)*math.pi*(fpi_c - fpi_e))
            e0, e1 = bl_eps(Lam, fpi_c, 0.297, 1.0)
            rF, rC, rW, rBL = solve_b1_multi_R(lp, [(R_F5,0,0), (R_C5,0,0), (R_wd,0,0), (R_wd,e0,e1)])
            assert rF is not None and rW['b1_max'] >= rF['b1_max'] - 1e-4 and rBL['b1_max'] >= rW['b1_max'] - 1e-4
            if "Config C" in cname and Lam < 2.268:
                assert abs(rF['b1_min'] - 1.0) < 1e-9 and abs(rF['b1_max'] - 1.0) < 1e-9
            print(f"    Lam={Lam:5.3f}: FOPT5=[{rF['b1_min']:6.3f}, {rF['b1_max']:6.3f}] | CIPT5=[{rC['b1_min']:6.3f}, {rC['b1_max']:6.3f}] | 1sig=[{rW['b1_min']:6.3f}, {rW['b1_max']:6.3f}] | +BL=[{rBL['b1_min']:6.3f}, {rBL['b1_max']:6.3f}]")

    # Verify exact endpoint equivalence Config C == Config B at Lam = 3.0 >= m_rho*:
    env3 = pqcd_envelope(3.0)
    R3 = 3.0 * math.sqrt(env3['fopt5']) / (2*math.sqrt(6)*math.pi*fpi_c)
    rB3 = solve_b1_multi_R(BootstrapLP(cache9, 9.0, Delta2=(0.394, 0.478), M_even_min=1.137), [(R3,0,0)])[0]
    rC3 = solve_b1_multi_R(BootstrapLP(cache9, 9.0, Delta2=(0.394, 0.478), M_even_min=1.137, M_rho_star=2.268), [(R3,0,0)])[0]
    assert abs(rB3['b1_max'] - rC3['b1_max']) < 1e-4 and abs(rB3['b1_min'] - rC3['b1_min']) < 1e-4
    print(f"  PASS: Exact isolated-rho VMD collapse below m_rho* and Config B == Config C above m_rho* (diff={abs(rB3['b1_max']-rC3['b1_max']):.2e})")

    # -------------------------------------------------------------------------
    # CHECK 5: Model 2 (F(s)-UV-free) exact analytic theorem & TEK sharpening
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Model 2 (F(s)-UV-truncation-free) analytic theorem & TEK bounds (n_max=9)")
    pref_c = 1.0 / (24.0 * (math.pi**2) * (fpi_c**2))
    pref_w = 1.0 / (24.0 * (math.pi**2) * ((fpi_c - fpi_e)**2))
    for Lam in [1.2, 1.7, 2.412, 3.0]:
        S0 = Lam**2
        em = pqcd_envelope(Lam, tail=False); ep = pqcd_envelope(Lam, tail=True)
        Cm1_c = S0 * em['fopt5'] * pref_c; Cp1_c = (ep['fopt5'] / S0) * pref_c
        Cm1_w = S0 * em['K_max'] * pref_w; Cp1_w = (ep['K_max'] / S0) * pref_w
        # Exact analytic Config A theorem:
        bA_exact = math.sqrt(H_su * Cm1_c + Cp1_c)
        lpA = BootstrapLP(cache9, S0)
        bA_num, tA = solve_model2_multi(lpA, [(Cm1_c, Cp1_c)])[0]
        assert abs(bA_num - bA_exact) < 5e-4, f"Model 2 analytic mismatch: {bA_num} vs {bA_exact}"
        lpB = BootstrapLP(cache9, S0, Delta2=(0.394, 0.478), M_even_min=1.137)
        (bB_c, tB), (bB_w, _) = solve_model2_multi(lpB, [(Cm1_c, Cp1_c), (Cm1_w, Cp1_w)])
        lpC = BootstrapLP(cache9, S0, Delta2=0.436, M_even_min=1.195, M_rho_star=2.412)
        (bC_c, tC), _ = solve_model2_multi(lpC, [(Cm1_c, Cp1_c), (Cm1_w, Cp1_w)])
        assert bC_c <= bB_c + 1e-4 <= bA_exact + 1e-4
        print(f"  Lam={Lam:5.3f}: A(analytic)={bA_exact:.4f} (LP={bA_num:.4f}, t*={tA:.2f}) | B(box)={bB_c:.4f} (1sig={bB_w:.4f}) | C(cent)={bC_c:.4f} (t*={tC:.2f})")

    # -------------------------------------------------------------------------
    # CHECK 6: Continuous-spectrum primal-dual certificates (n_max=7)
    # -------------------------------------------------------------------------
    print("\n[CHECK 6] Continuous-spectrum dual certificates over J=0..60, u in [0,1], J->inf tau (n_max=7)")
    for cname, ckw, Lam in [
        ("Config A",               dict(),                                                            1.7),
        ("Config B (TEK box)",     dict(Delta2=(0.394, 0.478), M_even_min=1.137),                     1.7),
        ("Config B (TEK box)",     dict(Delta2=(0.394, 0.478), M_even_min=1.137),                     3.0),
        ("Config C (TEK central)", dict(Delta2=0.436, M_even_min=1.195, M_rho_star=2.412),            3.0),
    ]:
        env = pqcd_envelope(Lam)
        R = Lam * math.sqrt(env['fopt5']) / (2*math.sqrt(6)*math.pi*fpi_c)
        lp7 = BootstrapLP(cache7, Lam**2, **ckw)
        r7 = solve_b1_multi_R(lp7, [(R, 0.0, 0.0)])[0]
        _, Hc_u, g_u, v_u, it_u = lp7.certify_continuous('svz', r7['beta_up'], +1.0)
        _, Hc_l, g_l, v_l, it_l = lp7.certify_continuous('svz', r7['beta_lo'], +1.0)
        assert v_u < 1e-7 and v_l < 1e-7 and g_u < 1e-11 and g_l < 1e-11
        b_up = r7['beta_up'] + R * math.sqrt(Hc_u)
        b_lo = r7['beta_lo'] - R * math.sqrt(Hc_l)
        print(f"  [Model 1] {cname:24s} Lam={Lam:4.2f}: b1 in [{b_lo:.6f}, {b_up:.6f}] (up_viol={v_u:.1e}, lo_viol={v_l:.1e}, it={it_u}/{it_l})")

    for cname, ckw, Lam in [
        ("Config B (TEK box)",     dict(Delta2=(0.394, 0.478), M_even_min=1.137),                     1.7),
        ("Config C (TEK 1sig)",    dict(Delta2=(0.394, 0.478), M_even_min=1.137, M_rho_star=2.268),   3.0),
    ]:
        S0 = Lam**2; em = pqcd_envelope(Lam, tail=False); ep = pqcd_envelope(Lam, tail=True)
        Cm1 = S0 * em['fopt5'] * pref_c; Cp1 = (ep['fopt5'] / S0) * pref_c
        lp7 = BootstrapLP(cache7, S0, **ckw)
        b_m2, tstar = solve_model2_multi(lp7, [(Cm1, Cp1)])[0]
        _, Hc_t, g_t, v_t, it_t = lp7.certify_continuous('tail', t=tstar)
        assert v_t < 1e-7 and g_t < 1e-11
        b_cert = math.sqrt((Cm1 + tstar * Cp1) * Hc_t)
        print(f"  [Model 2] {cname:24s} Lam={Lam:4.2f}: |b1 m_rho^2| <= {b_cert:.6f} (viol={v_t:.1e}, it={it_t}, t*={tstar:.2f})")

    # -------------------------------------------------------------------------
    # CHECK 7: Benchmarks (PDG, GTB 2611.16824) & DeGrand 2412.14143 lattice fits
    # -------------------------------------------------------------------------
    print("\n[CHECK 7] Benchmark conversions & DeGrand (arXiv:2412.14143) multi-N_c fits")
    b1_pdg = 6.703 / 6.0; db1_pdg = 0.082 / 6.0
    b1_gtb_tek = 6.05 / (96 * math.pi**2 * fpi_c**2)
    db1_gtb_tek = b1_gtb_tek * math.sqrt((0.65/6.05)**2 + (2*fpi_e/fpi_c)**2)
    b1_gtb_dir = (0.473 / (0.19732698**2)) * (0.78**2) / 6.0
    db1_gtb_dir = b1_gtb_dir * math.sqrt((0.061/0.473)**2 + (2*0.05/0.78)**2)
    assert abs(b1_pdg - 1.1172) < 1e-4
    assert abs(b1_gtb_tek - 1.2747) < 1e-3 and abs(db1_gtb_tek - 0.167) < 2e-3
    assert abs(b1_gtb_dir - 1.2316) < 1e-3 and abs(db1_gtb_dir - 0.224) < 2e-3
    print(f"  Benchmarks: VMD=1.000 | PDG(N=3)={b1_pdg:.4f}+/-{db1_pdg:.4f} | GTB(ell6+TEK)={b1_gtb_tek:.3f}+/-{db1_gtb_tek:.3f} | GTB(direct)={b1_gtb_dir:.3f}+/-{db1_gtb_dir:.3f}")

    # Exact published Tables I-IV of T. DeGrand (arXiv:2412.14143), 16^3 x 48, p0 = pi/8
    p0 = 2.0 * math.pi / 16.0
    degrand = {
        3: dict(mPS=0.328, mV=0.531, dmV=0.005, Elatt={0:0.325, 1:0.497, 2:0.649, 3:0.759, 4:0.89},
                pts=[(1,0.73,0.03,0.68,0.05),(2,0.51,0.09,0.58,0.10),(3,0.51,0.05,0.53,0.09),(4,0.36,0.07,0.30,0.08)]),
        4: dict(mPS=0.341, mV=0.529, dmV=0.003, Elatt={0:0.339, 1:0.532, 2:0.650, 3:0.798, 4:0.90},
                pts=[(1,0.57,0.03,0.68,0.04),(2,0.48,0.02,0.48,0.03),(3,0.52,0.06,0.51,0.08),(4,0.27,0.09,0.36,0.12)]),
        5: dict(mPS=0.323, mV=0.534, dmV=0.003, Elatt={0:0.320, 1:0.512, 2:0.638, 3:0.788, 4:0.87},
                pts=[(1,0.68,0.02,0.74,0.04),(2,0.58,0.02,0.61,0.03),(3,0.57,0.05,0.63,0.04),(4,0.45,0.12,0.31,0.09)]),
    }
    vals_dg, errs_dg = [], []
    for Nc in [3, 4, 5]:
        d = degrand[Nc]; Q2s, Fs, dFs = [], [], []
        for n2, f0, df0, fx, dfx in d['pts']:
            p2 = n2 * p0**2; E = math.sqrt(d['mPS']**2 + p2)
            Q2 = p2 - (E - d['mPS'])**2
            Q2s.extend([Q2, Q2]); Fs.extend([f0, fx]); dFs.extend([df0, dfx])
        Q2s, Fs, dFs = map(np.array, (Q2s, Fs, dFs))
        popt, pcov = curve_fit(lambda q, b1: 1.0/(1.0 + b1*q), Q2s, Fs, p0=[1.0/d['mV']**2], sigma=dFs, absolute_sigma=True)
        b1, db1 = popt[0], math.sqrt(pcov[0, 0])
        b1mV2 = b1 * d['mV']**2
        db1mV2 = math.sqrt((db1 * d['mV']**2)**2 + (2*b1*d['mV']*d['dmV'])**2)
        chi2 = float(np.sum(((Fs - 1.0/(1.0 + b1*Q2s))/dFs)**2))
        vals_dg.append(b1mV2); errs_dg.append(db1mV2)
        print(f"  DeGrand N_c={Nc} (m_pi/m_V={d['mPS']/d['mV']:.3f}): b1*m_V^2 = {b1mV2:.3f} +/- {db1mV2:.3f} (chi2/7 = {chi2:.2f})")
    ys, es = np.array(vals_dg), np.array(errs_dg); w = 1.0 / es**2
    mc = float(np.sum(w * ys) / np.sum(w)); ec = 1.0 / math.sqrt(float(np.sum(w)))
    c2 = float(np.sum(w * (ys - mc)**2)); S_pdg = math.sqrt(c2 / 2.0)
    assert abs(mc - 1.073) < 0.005 and abs(ec * S_pdg - 0.132) < 0.005
    print(f"  DeGrand const fit (heavy m_pi~650 MeV, a~0.1 fm): b1*m_V^2 = {mc:.3f} +/- {ec:.3f} (PDG-scaled +/- {ec*S_pdg:.3f}, chi2/2={c2:.2f})")

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION CHECKS PASSED (exit 0) in {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
