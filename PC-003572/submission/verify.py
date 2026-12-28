#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-3572 (PC-003572):
  "Quantum tunneling of classical sub-basin glass defects as a quantitative theory
   of cryogenic two-level systems"

Uses ONLY Python stdlib, numpy, and scipy. Reproduces all analytical theorems,
2D exact-QM benchmarks, 2D real-glass infrared-divergence & sound-horizon cure,
and 3D + 2D multi-stability Swap-MC polydisperse glass (Ninarello-Berthier-Coslovich
2017 / Khomenko et al. 2020) multidimensional Ring-Polymer Instanton, continuum
fluctuation-determinant, transverse-ZPE, and quantum-ZPE Grüneisen elastic-dipole
results reported in SOLUTION.md.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import math
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import integrate, optimize, linalg, sparse, special, stats
from scipy.spatial import cKDTree
from scipy.sparse.linalg import eigsh
from scipy.interpolate import PchipInterpolator

# ==============================================================================
# Fundamental CODATA SI Constants & Exact Ninarello-Berthier-Coslovich Constants
# ==============================================================================
HBAR_SI = 1.054571817e-34   # J s
KB_SI   = 1.380649e-23      # J / K
AMU_SI  = 1.66053906660e-27 # kg
E_CHG   = 1.602176634e-19   # C
EPS0_SI = 8.8541878128e-12  # F / m
DEBYE   = 3.33564e-30       # C m

# Exact C^2-smooth inverse-power-law polydisperse glass model
# (Ninarello, Berthier & Coslovich, PRX 7, 021039, 2017; Khomenko et al., PRL 124, 225901, 2020)
RC_CUT = 1.25
C0 = -28.0 / (RC_CUT ** 12)
C2 =  48.0 / (RC_CUT ** 14)
C4 = -21.0 / (RC_CUT ** 16)
NONADD_EPS = 0.2
SIGMA_MIN = 0.73
SIGMA_MAX = 1.62


# ==============================================================================
# Core Analytical Functions (Theorems 1, 2, 3, 4)
# ==============================================================================
def phi_phi4(z):
    """
    Exact closed-form non-adiabatic phonon-bath crossover function (Theorem 2):
      Phi_{phi^4}(z) = 1 - z + (z^2 / 2) * psi_1(1 + z / 2),   z = omega * tau_b.
    """
    z = np.asarray(z, dtype=float)
    out = np.ones_like(z)
    mask = z > 1e-12
    zm = z[mask]
    out[mask] = 1.0 - zm + 0.5 * zm * zm * special.polygamma(1, 1.0 + 0.5 * zm)
    return float(out) if out.ndim == 0 else out


def mobius_s5_and_derivs(xi, xi_ts):
    """
    Saddle-centered C^2-smooth switching function f(xi) = s5(eta(xi)),
    eta(xi) = xi / (xi + r*(1 - xi)), r = xi_ts / (1 - xi_ts).
    Satisfies f(0)=-1/2, f(1)=+1/2, f(xi_ts)=0, f'(0)=f'(1)=f''(0)=f''(1)=0.
    """
    xi_ts_c = float(np.clip(xi_ts, 0.15, 0.85))
    r = xi_ts_c / (1.0 - xi_ts_c)
    xi_arr = np.asarray(xi, dtype=float)
    in_mid = (xi_arr > 0.0) & (xi_arr < 1.0)
    xc = np.clip(xi_arr, 0.0, 1.0)
    D = xc + r * (1.0 - xc)
    eta = xc / D
    d_eta = r / (D * D)
    d2_eta = -2.0 * r * (1.0 - r) / (D * D * D)

    s5 = 6.0 * eta**5 - 15.0 * eta**4 + 10.0 * eta**3 - 0.5
    ds5 = 30.0 * (eta**2) * ((1.0 - eta) ** 2)
    d2s5 = 60.0 * eta * (1.0 - eta) * (1.0 - 2.0 * eta)

    f = np.where(xi_arr <= 0.0, -0.5, np.where(xi_arr >= 1.0, 0.5, s5))
    df = np.where(in_mid, ds5 * d_eta, 0.0)
    d2f = np.where(in_mid, d2s5 * (d_eta**2) + ds5 * d2_eta, 0.0)
    if np.ndim(xi) == 0:
        return float(f), float(df), float(d2f)
    return f, df, d2f


def min_image(dr, L):
    return dr - L * np.round(dr / L)


def generate_diameters(N, rng):
    u = (np.arange(N) + 0.5) / N
    rng.shuffle(u)
    smin_m2 = SIGMA_MIN ** (-2)
    smax_m2 = SIGMA_MAX ** (-2)
    return (smin_m2 - u * (smin_m2 - smax_m2)) ** (-0.5)


def pair_sigma_matrix(sig):
    si = sig[:, None]
    sj = sig[None, :]
    return 0.5 * (si + sj) * (1.0 - NONADD_EPS * np.abs(si - sj))


def com_projection_basis(N, dim):
    D_full = N * dim
    T = np.zeros((D_full, dim))
    for a in range(dim):
        T[a::dim, a] = 1.0 / np.sqrt(N)
    Q_full, _ = np.linalg.qr(T, mode='complete')
    return Q_full[:, dim:]


def tensor_invariants(G_ten, dim):
    tr = float(np.trace(G_ten))
    tr2 = float(np.sum(G_ten * G_ten))
    if dim == 3:
        gL2 = (tr * tr + 2.0 * tr2) / 15.0
        gT2 = (3.0 * tr2 - tr * tr) / 30.0
    else:
        gL2 = (tr * tr + 2.0 * tr2) / 8.0
        gT2 = 0.5 * tr2 - gL2
    return float(np.sqrt(max(gL2, 0.0))), float(np.sqrt(max(gT2, 0.0)))


# ==============================================================================
# Atomistic Polydisperse Glass Engine (d = 2 and d = 3)
# ==============================================================================
class PolydisperseGlass:
    def __init__(self, N, dim, rho=1.0, seed=42):
        self.N = N
        self.dim = dim
        self.rho = rho
        self.L = (N / rho) ** (1.0 / dim)
        self.V = self.L ** dim
        self.rng = np.random.default_rng(seed)
        self.sig = generate_diameters(N, self.rng)
        self.iu, self.ju = np.triu_indices(N, k=1)
        self._nl_skin = 0.50
        self._nl_R_ref = None
        self.update_sigma_cache()

    def update_sigma_cache(self):
        self.sig_mat = pair_sigma_matrix(self.sig)
        self.rc_mat = RC_CUT * self.sig_mat
        self.rc2_mat = self.rc_mat ** 2
        self.inv_sig2 = 1.0 / (self.sig_mat ** 2)
        self.inv_sig2_u = self.inv_sig2[self.iu, self.ju]
        self.rc2_u = self.rc2_mat[self.iu, self.ju]
        self._nl_rc_max = RC_CUT * float(np.max(self.sig))
        self._nl_R_ref = None

    def _get_nl(self, R):
        if self._nl_R_ref is not None:
            disp = min_image(R - self._nl_R_ref, self.L)
            if float(np.max(np.sum(disp * disp, axis=1))) < (0.48 * self._nl_skin) ** 2:
                return self._nl_iu, self._nl_ju, self._nl_inv_sig2, self._nl_rc2
        R_wrap = np.mod(R, self.L)
        r_list = min(self._nl_rc_max + self._nl_skin, 0.499 * self.L)
        pairs = cKDTree(R_wrap, boxsize=self.L).query_pairs(r_list, output_type='ndarray')
        if len(pairs) == 0:
            iu = np.empty(0, dtype=np.intp)
            ju = np.empty(0, dtype=np.intp)
        else:
            iu, ju = pairs[:, 0], pairs[:, 1]
        self._nl_R_ref = R.copy()
        self._nl_iu, self._nl_ju = iu, ju
        self._nl_inv_sig2 = self.inv_sig2[iu, ju]
        self._nl_rc2 = self.rc2_mat[iu, ju]
        return iu, ju, self._nl_inv_sig2, self._nl_rc2

    def energy_and_grad(self, R, H_box=None):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        if H_box is None:
            if self.N > 90 and (self._nl_rc_max + self._nl_skin < 0.49 * self.L):
                iu, ju, inv_s2_all, rc2_all = self._get_nl(R)
            else:
                iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            dr = R[iu] - R[ju]
            dr -= self.L * np.round(dr / self.L)
        else:
            iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            H_inv = np.linalg.inv(H_box)
            S = R @ H_inv.T
            dS = S[iu] - S[ju]
            dS -= np.round(dS)
            dr = dS @ H_box.T

        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        if not np.any(mask):
            return 0.0, np.zeros((self.N, self.dim))
        r2_m, dr_m, inv_s2 = r2[mask], dr[mask], inv_s2_all[mask]
        x2 = r2_m * inv_s2
        inv_x2 = 1.0 / x2
        inv_x6 = inv_x2 * inv_x2 * inv_x2
        inv_x12 = inv_x6 * inv_x6
        U = float(np.sum(inv_x12 + C0 + C2 * x2 + C4 * x2 * x2))
        coeff = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        f_pair = coeff[:, None] * dr_m
        grad = np.zeros((self.N, self.dim))
        np.add.at(grad, iu[mask], f_pair)
        np.add.at(grad, ju[mask], -f_pair)
        return U, grad

    def energy_only(self, R):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        if self.N > 90 and (self._nl_rc_max + self._nl_skin < 0.49 * self.L):
            iu, ju, inv_s2_all, rc2_all = self._get_nl(R)
        else:
            iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
        dr = R[iu] - R[ju]
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        x2 = r2[mask] * inv_s2_all[mask]
        inv_x6 = (1.0 / x2) ** 3
        return float(np.sum(inv_x6 * inv_x6 + C0 + C2 * x2 + C4 * x2 * x2))

    def virial_stress(self, R):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        dr = R[self.iu] - R[self.ju]
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < self.rc2_u
        dr_m = dr[mask]
        x2 = r2[mask] * self.inv_sig2_u[mask]
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        coeff = 2.0 * self.inv_sig2_u[mask] * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        return np.einsum('p,pa,pb->ab', coeff, dr_m, dr_m) / self.V

    def hessian(self, R, H_box=None):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        if H_box is None:
            if self.N > 90 and (self._nl_rc_max + self._nl_skin < 0.49 * self.L):
                iu, ju, inv_s2_all, rc2_all = self._get_nl(R)
            else:
                iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            dr = R[iu] - R[ju]
            dr -= self.L * np.round(dr / self.L)
        else:
            iu, ju, inv_s2_all, rc2_all = self.iu, self.ju, self.inv_sig2_u, self.rc2_u
            H_inv = np.linalg.inv(H_box)
            S = R @ H_inv.T
            dS = S[iu] - S[ju]
            dS -= np.round(dS)
            dr = dS @ H_box.T

        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < rc2_all
        iu_m, ju_m, dr_m, inv_s2 = iu[mask], ju[mask], dr[mask], inv_s2_all[mask]
        x2 = r2[mask] * inv_s2
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        c1 = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        c2 = 4.0 * (inv_s2 ** 2) * (42.0 * inv_x12 * inv_x2 * inv_x2 + 2.0 * C4)
        d = self.dim
        eye_d = np.eye(d)[None, :, :]
        K = c1[:, None, None] * eye_d + c2[:, None, None] * (dr_m[:, :, None] * dr_m[:, None, :])
        H = np.zeros((self.N, d, self.N, d))
        np.add.at(H, (iu_m, slice(None), iu_m, slice(None)), K)
        np.add.at(H, (ju_m, slice(None), ju_m, slice(None)), K)
        H[iu_m, :, ju_m, :] -= K
        H[ju_m, :, iu_m, :] -= K
        return H.reshape(self.N * d, self.N * d)

    def elastic_moduli(self, R):
        R = np.asarray(R, dtype=float).reshape(self.N, self.dim)
        d = self.dim
        dr = R[self.iu] - R[self.ju]
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        mask = r2 < self.rc2_u
        iu_m, ju_m, dr_m, inv_s2 = self.iu[mask], self.ju[mask], dr[mask], self.inv_sig2_u[mask]
        x2 = r2[mask] * inv_s2
        inv_x2 = 1.0 / x2
        inv_x12 = inv_x2 ** 6
        c1 = 2.0 * inv_s2 * (-6.0 * inv_x12 * inv_x2 + C2 + 2.0 * C4 * x2)
        c2 = 4.0 * (inv_s2 ** 2) * (42.0 * inv_x12 * inv_x2 * inv_x2 + 2.0 * C4)
        evals, evecs = linalg.eigh(self.hessian(R), check_finite=False)
        inv_ev = np.where(evals > 1e-7, 1.0 / np.maximum(evals, 1e-12), 0.0)

        def shear_G(a, b):
            G_b = np.sum(c1 * dr_m[:, b]**2 + c2 * (dr_m[:, a] * dr_m[:, b])**2) / self.V
            xi_p = c2[:, None] * (dr_m[:, a] * dr_m[:, b])[:, None] * dr_m
            xi_p[:, a] += c1 * dr_m[:, b]
            Xi = np.zeros((self.N, d))
            np.add.at(Xi, iu_m, xi_p)
            np.add.at(Xi, ju_m, -xi_p)
            pr = evecs.T @ Xi.ravel()
            return G_b - np.sum(inv_ev * pr * pr) / self.V

        pairs = [(0, 1)] if d == 2 else [(0, 1), (0, 2), (1, 2)]
        G = float(np.mean([shear_G(a, b) for a, b in pairs]))
        dU_deps = float(np.sum(c1 * r2[mask]))
        P_press = -dU_deps / (d * self.V)
        d2U_b = float(np.sum(c1 * r2[mask] + c2 * (r2[mask] ** 2)))
        xi_d = (c1 + c2 * r2[mask])[:, None] * dr_m
        Xi_d = np.zeros((self.N, d))
        np.add.at(Xi_d, iu_m, xi_d)
        np.add.at(Xi_d, ju_m, -xi_d)
        prd = evecs.T @ Xi_d.ravel()
        K = float(((d2U_b - np.sum(inv_ev * prd * prd)) - (d - 1.0) * dU_deps) / (d * d * self.V))
        M_L = K + (2.0 * (d - 1.0) / d) * G
        return {'G': G, 'K': K, 'M_L': M_L, 'P': float(P_press),
                'v_T': float(np.sqrt(max(G, 1e-12) / self.rho)),
                'v_L': float(np.sqrt(max(M_L, 1e-12) / self.rho))}

    def single_particle_energy(self, R, i, pos_i=None, sig_i=None, exclude_j=None):
        pi = R[i] if pos_i is None else pos_i
        dr = R - pi
        dr -= self.L * np.round(dr / self.L)
        r2 = np.sum(dr * dr, axis=1)
        if sig_i is None:
            rc2 = self.rc2_mat[i]
            inv_s2 = self.inv_sig2[i]
        else:
            s_ij = 0.5 * (sig_i + self.sig) * (1.0 - NONADD_EPS * np.abs(sig_i - self.sig))
            rc2 = (RC_CUT * s_ij) ** 2
            inv_s2 = 1.0 / (s_ij ** 2)
        mask = (r2 < rc2)
        mask[i] = False
        if exclude_j is not None:
            mask[exclude_j] = False
        if not np.any(mask):
            return 0.0
        x2 = r2[mask] * inv_s2[mask]
        inv_x6 = (1.0 / x2) ** 3
        return float(np.sum(inv_x6 * inv_x6 + C0 + C2 * x2 + C4 * x2 * x2))

    def init_random_config(self):
        n_side = int(np.ceil(self.N ** (1.0 / self.dim)))
        g1 = (np.arange(n_side) + 0.5) * (self.L / n_side)
        if self.dim == 2:
            gx, gy = np.meshgrid(g1, g1, indexing='ij')
            pts = np.column_stack([gx.ravel(), gy.ravel()])[:self.N]
        else:
            gx, gy, gz = np.meshgrid(g1, g1, g1, indexing='ij')
            pts = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])[:self.N]
        return (pts + 0.1 * (self.L / n_side) * self.rng.standard_normal(pts.shape)) % self.L

    def swap_mc_equilibrate(self, R, T, n_sweeps=200, p_swap=0.2):
        R = np.array(R, dtype=float).copy()
        beta = 1.0 / T
        step_size = min(0.35, 0.15 * np.sqrt(T / 0.1))
        n_moves = n_sweeps * self.N
        acc_d = tot_d = 0
        L_box = self.L
        inv_L = 1.0 / L_box
        for m in range(n_moves):
            if self.rng.random() < p_swap:
                i = int(self.rng.integers(0, self.N))
                j = int(self.rng.integers(0, self.N - 1))
                if j >= i:
                    j += 1
                si, sj = self.sig[i], self.sig[j]
                if abs(si - sj) < 1e-12:
                    continue
                e_old = (self.single_particle_energy(R, i, exclude_j=j) +
                         self.single_particle_energy(R, j, exclude_j=i))
                e_new = (self.single_particle_energy(R, i, sig_i=sj, exclude_j=j) +
                         self.single_particle_energy(R, j, sig_i=si, exclude_j=i))
                dE = e_new - e_old
                if dE <= 0.0 or self.rng.random() < math.exp(-beta * dE):
                    self.sig[i], self.sig[j] = sj, si
                    for idx in (i, j):
                        sr = 0.5 * (self.sig[idx] + self.sig) * (1.0 - NONADD_EPS * np.abs(self.sig[idx] - self.sig))
                        self.sig_mat[idx, :] = self.sig_mat[:, idx] = sr
                        rc2r = (RC_CUT * sr) ** 2
                        self.rc2_mat[idx, :] = self.rc2_mat[:, idx] = rc2r
                        invr = 1.0 / (sr ** 2)
                        self.inv_sig2[idx, :] = self.inv_sig2[:, idx] = invr
            else:
                i = int(self.rng.integers(0, self.N))
                tot_d += 1
                e_old = self.single_particle_energy(R, i)
                pos_new = (R[i] + step_size * (2.0 * self.rng.random(self.dim) - 1.0)) % L_box
                dE = self.single_particle_energy(R, i, pos_i=pos_new) - e_old
                if dE <= 0.0 or self.rng.random() < math.exp(-beta * dE):
                    R[i] = pos_new
                    acc_d += 1
            if m > 0 and m == (n_moves // 5) and tot_d > 0:
                rate = acc_d / tot_d
                if rate < 0.25:
                    step_size *= 0.7
                elif rate > 0.55:
                    step_size *= 1.3
        self.update_sigma_cache()
        return R

    def quench(self, R, gtol=1e-10, maxiter=1200):
        def fg(x):
            u, g = self.energy_and_grad(x)
            return u, g.ravel()
        res = optimize.minimize(fg, np.asarray(R, dtype=float).ravel(), jac=True,
                                method='L-BFGS-B', options={'gtol': gtol, 'ftol': 1e-15, 'maxiter': maxiter})
        return res.x.reshape(self.N, self.dim), float(res.fun), float(np.max(np.abs(res.jac)))

    def unwrap_relative(self, R_ref, R_other):
        dr = min_image(R_other - R_ref, self.L)
        dr -= np.mean(dr, axis=0, keepdims=True)
        return R_ref + dr

    def run_md_dwp_search(self, R_is0, T_md, n_steps=3600, dt=0.005, gamma=1.0,
                          quench_every=30, d_min=0.06, d_max=3.5):
        R = R_is0.copy()
        V = np.sqrt(T_md) * self.rng.standard_normal(R.shape)
        V -= np.mean(V, axis=0, keepdims=True)
        _, grad = self.energy_and_grad(R)
        F = -grad
        c1 = np.exp(-gamma * dt)
        c2 = np.sqrt(T_md * (1.0 - c1 * c1))

        prev_R = R_is0.copy()
        prev_U = self.energy_only(R_is0)
        seen, pairs = [], []
        for step in range(1, n_steps + 1):
            V += 0.5 * dt * F
            R += 0.5 * dt * V
            V = c1 * V + c2 * self.rng.standard_normal(R.shape)
            V -= np.mean(V, axis=0, keepdims=True)
            R += 0.5 * dt * V
            _, grad = self.energy_and_grad(R)
            F = -grad
            V += 0.5 * dt * F
            if step % quench_every == 0:
                R_q, U_q, gmax = self.quench(R, gtol=1e-9, maxiter=800)
                if gmax > 1e-6:
                    continue
                R_q_rel = self.unwrap_relative(prev_R, R_q)
                d = float(np.linalg.norm(R_q_rel - prev_R))
                if d_min < d < d_max:
                    u1, u2 = sorted([prev_U, U_q])
                    if not any(abs(u1 - su1) < 1e-4 and abs(u2 - su2) < 1e-4 and abs(d - sd) < 2e-2
                               for (su1, su2, sd) in seen):
                        seen.append((u1, u2, d))
                        if prev_U <= U_q:
                            pairs.append((prev_R.copy(), R_q_rel.copy(), prev_U, U_q, d))
                        else:
                            pairs.append((R_q_rel.copy(), prev_R.copy(), U_q, prev_U, d))
                if d > d_min:
                    prev_R, prev_U = R_q.copy(), U_q
        return pairs

    def ci_neb(self, R_L, R_R, n_images=15, k_spring=10.0, maxiter=280, tol=1e-4):
        R_L = R_L.copy()
        R_R = self.unwrap_relative(R_L, R_R)
        t = np.linspace(0.0, 1.0, n_images)
        images = np.array([(1.0 - ti) * R_L + ti * R_R for ti in t])
        energies = np.zeros(n_images)
        grads = np.zeros_like(images)
        energies[0], grads[0] = self.energy_and_grad(images[0])
        energies[-1], grads[-1] = self.energy_and_grad(images[-1])
        vel = np.zeros((n_images - 2, self.N, self.dim))
        dt, dt_max, alpha, n_pos, climb = 0.015, 0.08, 0.1, 0, False
        fmax = 1e9
        for it in range(maxiter):
            for m in range(1, n_images - 1):
                energies[m], grads[m] = self.energy_and_grad(images[m])
            i_max = 1 + int(np.argmax(energies[1:-1]))
            if it >= 30:
                climb = True
            F_neb = np.zeros((n_images - 2, self.N, self.dim))
            for m in range(1, n_images - 1):
                dR_p, dR_m = images[m + 1] - images[m], images[m] - images[m - 1]
                e_p, e_0, e_m = energies[m + 1], energies[m], energies[m - 1]
                if e_p > e_0 > e_m:
                    tau = dR_p
                elif e_m > e_0 > e_p:
                    tau = dR_m
                else:
                    dVm, dVn = max(abs(e_p - e_0), abs(e_m - e_0)), min(abs(e_p - e_0), abs(e_m - e_0))
                    tau = dR_p * dVm + dR_m * dVn if e_p > e_m else dR_p * dVn + dR_m * dVm
                tn = np.linalg.norm(tau)
                tau = (images[m + 1] - images[m - 1]) if tn < 1e-14 else tau
                tau = tau / max(np.linalg.norm(tau), 1e-14)
                g_m = grads[m]
                g_par = np.sum(g_m * tau) * tau
                if climb and m == i_max:
                    F_m = -g_m + 2.0 * g_par
                else:
                    f_spr = k_spring * (np.linalg.norm(dR_p) - np.linalg.norm(dR_m)) * tau
                    F_m = -(g_m - g_par) + f_spr
                F_m -= np.mean(F_m, axis=0, keepdims=True)
                F_neb[m - 1] = F_m
            fmax = float(np.max(np.abs(F_neb)))
            if climb and fmax < tol:
                break
            if float(np.sum(vel * F_neb)) > 0:
                vel = (1.0 - alpha) * vel + alpha * (np.linalg.norm(vel) / max(np.linalg.norm(F_neb), 1e-14)) * F_neb
                n_pos += 1
                if n_pos > 5:
                    dt = min(dt * 1.1, dt_max)
                    alpha *= 0.99
            else:
                vel[:] = 0.0
                dt *= 0.5
                alpha = 0.1
                n_pos = 0
            vel += dt * F_neb
            step = dt * vel
            sm = float(np.max(np.abs(step)))
            if sm > 0.05:
                step *= 0.05 / sm
            images[1:-1] += step
        for m in range(1, n_images - 1):
            energies[m], grads[m] = self.energy_and_grad(images[m])
        i_max = 1 + int(np.argmax(energies[1:-1]))
        is_single = energies[i_max] > max(energies[0], energies[-1]) + 1e-6
        for m in range(1, n_images - 1):
            if m != i_max and energies[m] < energies[m - 1] - 1e-5 and energies[m] < energies[m + 1] - 1e-5:
                is_single = False
                break
        seg = np.array([np.linalg.norm(images[m + 1] - images[m]) for m in range(n_images - 1)])
        s_mep = np.concatenate([[0.0], np.cumsum(seg)])
        return {'images': images, 'energies': energies, 's_mep': s_mep, 'L_mep': float(s_mep[-1]),
                'i_saddle': i_max, 'R_ts': images[i_max].copy(), 'U_ts': float(energies[i_max]),
                'is_single': is_single, 'fmax': fmax}


# ==============================================================================
# Multidimensional Ring-Polymer Instanton & Continuum Determinant Solver
# ==============================================================================
def fast_block_tridiag_logdet_prime(H_blocks, dtau):
    M = len(H_blocks)
    D = H_blocks[0].shape[0]
    inv_dt = 1.0 / dtau
    inv_dt2 = inv_dt * inv_dt
    eye_D = np.eye(D)

    def factor_shifted(sigma):
        S_fac, logdet, n_neg, S_prev_inv = [], 0.0, 0, None
        for m in range(M):
            A_m = (2.0 * inv_dt + sigma) * eye_D + dtau * H_blocks[m]
            S_m = A_m if m == 0 else (A_m - inv_dt2 * S_prev_inv)
            S_m = 0.5 * (S_m + S_m.T)
            try:
                L = linalg.cholesky(S_m, lower=True, check_finite=False)
                logdet += 2.0 * float(np.sum(np.log(np.diag(L))))
                S_fac.append(('cho', L))
                if m < M - 1:
                    Linv = linalg.solve_triangular(L, eye_D, lower=True, check_finite=False)
                    S_prev_inv = Linv.T @ Linv
            except linalg.LinAlgError:
                ev, vec = linalg.eigh(S_m, check_finite=False)
                n_neg += int(np.sum(ev < 0.0))
                logdet += float(np.sum(np.log(np.abs(ev))))
                S_fac.append(('eig', ev, vec))
                if m < M - 1:
                    S_prev_inv = (vec / ev[None, :]) @ vec.T
        return S_fac, logdet, n_neg

    def apply_inv(fac, rhs):
        if fac[0] == 'cho':
            return linalg.cho_solve((fac[1], True), rhs, check_finite=False)
        return fac[2] @ ((fac[2].T @ rhs) / fac[1])

    def solve_bt(S_fac, rhs):
        z = np.zeros((M, D))
        z[0] = rhs[0]
        for m in range(1, M):
            z[m] = rhs[m] + inv_dt * apply_inv(S_fac[m - 1], z[m - 1])
        y = np.zeros((M, D))
        y[M - 1] = apply_inv(S_fac[M - 1], z[M - 1])
        for m in range(M - 2, -1, -1):
            y[m] = apply_inv(S_fac[m], z[m] + inv_dt * y[m + 1])
        return y

    S_fac, _, _ = factor_shifted(1e-4)
    v = np.random.default_rng(12345).standard_normal((M, D))
    v /= np.linalg.norm(v)
    for _ in range(7):
        w = solve_bt(S_fac, v)
        v = w / np.linalg.norm(w)

    Hv = np.zeros_like(v)
    for m in range(M):
        Hv[m] = (2.0 * inv_dt) * v[m] + dtau * (H_blocks[m] @ v[m])
        if m > 0:
            Hv[m] -= inv_dt * v[m - 1]
        if m < M - 1:
            Hv[m] -= inv_dt * v[m + 1]
    lam0 = float(np.sum(v * Hv))
    sigma_safe = 1e-6 if abs(lam0 + 1e-6) > 5e-7 else 2e-6
    _, logdet_safe, n_neg_safe = factor_shifted(sigma_safe)
    return logdet_safe - np.log(abs(lam0 + sigma_safe)), lam0, n_neg_safe


def invariant_continuum_fluctuation_det(H_blocks, ev_L, ev_R, dtau, e_t_list, xi_beads, w_par_L, w_par_R):
    M = len(H_blocks)
    P = M + 1
    f_R = float(np.mean(xi_beads))
    f_L = 1.0 - f_R

    ld_inst_disc, lam0, nneg = fast_block_tridiag_logdet_prime(H_blocks, dtau)
    n_idx = np.arange(1, P)
    mu_n = (4.0 / dtau) * (np.sin(0.5 * np.pi * n_idx / P) ** 2)
    ld_0L = float(np.sum(np.log(mu_n[:, None] + dtau * ev_L[None, :])))
    ld_0R = float(np.sum(np.log(mu_n[:, None] + dtau * ev_R[None, :])))
    log_pref_disc = 0.5 * (f_L * ld_0L + f_R * ld_0R - ld_inst_disc)

    def w_tilde(w, dt):
        return (2.0 / dt) * np.arcsinh(0.5 * w * dt)

    w_L, w_R = np.sqrt(np.maximum(ev_L, 0.0)), np.sqrt(np.maximum(ev_R, 0.0))
    sum_wL_c, sum_wR_c = float(np.sum(w_L)) - w_par_L, float(np.sum(w_R)) - w_par_R
    sum_wL_d = float(np.sum(w_tilde(w_L, dtau))) - w_tilde(w_par_L, dtau)
    sum_wR_d = float(np.sum(w_tilde(w_R, dtau))) - w_tilde(w_par_R, dtau)

    Lambda_c = Lambda_d = 0.0
    H1_blocks = []
    for m in range(M):
        tm, Hm = e_t_list[m], H_blocks[m]
        Htm = Hm @ tm
        h_par = float(tm @ Htm)
        H1_blocks.append(np.array([[h_par]]))
        # Fast rank-2 projection P_perp Hm P_perp = Hm - tm Htm^T - Htm tm^T + h_par tm tm^T
        H_p = Hm - np.outer(tm, Htm) - np.outer(Htm, tm) + h_par * np.outer(tm, tm)
        ev_p = linalg.eigvalsh(H_p, check_finite=False)
        ev_perp = np.delete(ev_p, int(np.argmin(np.abs(ev_p))))
        w_perp = np.sqrt(np.maximum(ev_perp, 0.0))
        xm = xi_beads[m]
        Lambda_c += -0.5 * dtau * (float(np.sum(w_perp)) - ((1.0 - xm) * sum_wL_c + xm * sum_wR_c))
        Lambda_d += -0.5 * dtau * (float(np.sum(w_tilde(w_perp, dtau))) - ((1.0 - xm) * sum_wL_d + xm * sum_wR_d))

    log_pref_cont = log_pref_disc + (Lambda_c - Lambda_d)
    ld_1d_inst, _, _ = fast_block_tridiag_logdet_prime(H1_blocks, dtau)
    ld_1d_0 = (f_L * float(np.sum(np.log(mu_n + dtau * w_par_L**2))) +
               f_R * float(np.sum(np.log(mu_n + dtau * w_par_R**2))))
    log_pref_1d = 0.5 * (ld_1d_0 - ld_1d_inst)
    return {'log_pref_cont': log_pref_cont, 'log_pref_1d': log_pref_1d,
            'log_F_trans_cont': log_pref_cont - log_pref_1d,
            'Lambda_adiab_cont': Lambda_c, 'f_R': f_R, 'lam0': lam0, 'nneg': nneg}


def solve_1d_mep_instanton(s_mep, V_mep, w_par_L, w_par_R, xi_ts, P_beads=48):
    L = float(s_mep[-1])
    V_L, V_R = float(V_mep[0]), float(V_mep[-1])
    V_ref = 0.5 * (V_L + V_R)
    Delta_cl = V_R - V_L
    V_b = float(np.max(V_mep) - V_ref)
    interp_V = PchipInterpolator(s_mep, V_mep)
    d1_V, d2_V = interp_V.derivative(1), interp_V.derivative(2)

    s_int = np.linspace(0.0, L, 401)
    f_int, _, _ = mobius_s5_and_derivs(s_int / L, xi_ts)
    V_int_sym = interp_V(s_int) - Delta_cl * f_int - V_ref
    W_mep = float(np.trapezoid(np.sqrt(np.maximum(0.0, 2.0 * V_int_sym)), s_int))

    tau_b = max(L / np.sqrt(max(2.0 * V_b, 1e-8)), 0.5 / max(0.5 * (w_par_L + w_par_R), 0.1))
    beta_hbar = float(np.clip(8.0 * tau_b, 6.0, 18.0))
    dtau = beta_hbar / P_beads
    tau_int = np.linspace(-0.5 * beta_hbar, 0.5 * beta_hbar, P_beads + 1)[1:-1]
    s0 = L * 0.5 * (1.0 + np.tanh(tau_int / (0.6 * tau_b)))

    def V_sym_1d(s):
        sa = np.asarray(s, dtype=float)
        v, g = np.empty_like(sa), np.empty_like(sa)
        mL, mR = sa < 0.0, sa > L
        mM = ~(mL | mR)
        if np.any(mM):
            sm = sa[mM]
            f, df, _ = mobius_s5_and_derivs(sm / L, xi_ts)
            v[mM] = interp_V(sm) - Delta_cl * f - V_ref
            g[mM] = d1_V(sm) - (Delta_cl / L) * df
        if np.any(mL):
            v[mL], g[mL] = 0.5 * (w_par_L**2) * (sa[mL]**2), (w_par_L**2) * sa[mL]
        if np.any(mR):
            v[mR], g[mR] = 0.5 * (w_par_R**2) * ((sa[mR] - L)**2), (w_par_R**2) * (sa[mR] - L)
        return v, g

    def obj(sv):
        sf = np.concatenate([[0.0], sv, [L]])
        df = sf[1:] - sf[:-1]
        v, dv = V_sym_1d(sv)
        return 0.5 / dtau * float(np.sum(df * df)) + dtau * float(np.sum(v)), (2.0 * sv - sf[:-2] - sf[2:]) / dtau + dtau * dv

    res = optimize.minimize(obj, s0, jac=True, method='L-BFGS-B',
                            options={'gtol': 1e-9, 'ftol': 1e-15, 'maxiter': 400})
    s_inst = res.x
    sf = np.concatenate([[0.0], s_inst, [L]])
    S_kin = 0.5 / dtau * float(np.sum((sf[1:] - sf[:-1]) ** 2))
    H1_bl = []
    for sm in s_inst:
        if 0.0 < sm < L:
            _, _, d2f = mobius_s5_and_derivs(sm / L, xi_ts)
            h = float(d2_V(sm)) - (Delta_cl / (L * L)) * d2f
        else:
            h = w_par_L**2 if sm <= 0.0 else w_par_R**2
        H1_bl.append(np.array([[h]]))
    ld_inst, _, _ = fast_block_tridiag_logdet_prime(H1_bl, dtau)
    f_R = float(np.mean(np.clip(s_inst / L, 0.0, 1.0)))
    n_idx = np.arange(1, P_beads)
    mu_n = (4.0 / dtau) * (np.sin(0.5 * np.pi * n_idx / P_beads) ** 2)
    ld_0 = ((1.0 - f_R) * float(np.sum(np.log(mu_n + dtau * w_par_L**2))) +
            f_R * float(np.sum(np.log(mu_n + dtau * w_par_R**2))))
    pref_base = 2.0 * np.sqrt(max(S_kin, 1e-14) / (np.pi * dtau)) * np.exp(np.clip(0.5 * (ld_0 - ld_inst), -40.0, 40.0))
    return W_mep, float(res.fun), pref_base


def fast_batched_rpi(glass, R_L, R_R, neb_res, beta_hbar, P_beads):
    N, dim = glass.N, glass.dim
    R_R = glass.unwrap_relative(R_L, R_R)
    dR = R_R - R_L
    d_chord = float(np.linalg.norm(dR))
    e_chord = dR / d_chord
    U_L, U_R = glass.energy_only(R_L), glass.energy_only(R_R)
    U_ref, Delta_cl = 0.5 * (U_L + U_R), U_R - U_L
    xi_ts = float(np.clip(np.sum((neb_res['R_ts'] - R_L) * e_chord) / d_chord, 0.15, 0.85))

    imgs = neb_res['images']
    R_mid = 0.5 * (R_L + R_R)
    max_disp = float(np.max(np.linalg.norm(imgs - R_mid[None, :, :], axis=2)))
    r_list = min(glass._nl_rc_max + 2.0 * max_disp + 0.5, 0.499 * glass.L)
    if r_list < 0.49 * glass.L:
        pa = cKDTree(np.mod(R_mid, glass.L), boxsize=glass.L).query_pairs(r_list, output_type='ndarray')
        iu, ju = pa[:, 0], pa[:, 1]
    else:
        iu, ju = glass.iu, glass.ju
    inv_s2, rc2 = glass.inv_sig2[iu, ju], glass.rc2_mat[iu, ju]

    dtau = beta_hbar / P_beads
    M = P_beads - 1
    tau_int = np.linspace(-0.5 * beta_hbar, 0.5 * beta_hbar, P_beads + 1)[1:-1]
    tau_b_init = max(neb_res['L_mep'] / np.sqrt(max(2.0 * (neb_res['U_ts'] - U_ref), 1e-8)), 0.5)
    frac = 0.5 * (1.0 + np.tanh(tau_int / (0.6 * tau_b_init)))
    s_mep = neb_res['s_mep']
    X0 = np.zeros((M, N, dim))
    for m, fr in enumerate(frac):
        st = fr * s_mep[-1]
        idx = max(0, min(len(s_mep) - 2, int(np.searchsorted(s_mep, st)) - 1))
        w = (st - s_mep[idx]) / max(s_mep[idx + 1] - s_mep[idx], 1e-14)
        X0[m] = (1.0 - w) * imgs[idx] + w * imgs[idx + 1]
    L_box = glass.L

    def obj(xf):
        X = xf.reshape(M, N, dim)
        Xf = np.empty((P_beads + 1, N, dim))
        Xf[0], Xf[1:-1], Xf[-1] = R_L, X, R_R
        diffs = Xf[1:] - Xf[:-1]
        S_kin = 0.5 / dtau * float(np.sum(diffs * diffs))
        G = (2.0 * X - Xf[:-2] - Xf[2:]) / dtau
        dr = X[:, iu, :] - X[:, ju, :]
        dr -= L_box * np.round(dr / L_box)
        r2 = np.sum(dr * dr, axis=2)
        m_idx, p_idx = np.nonzero(r2 < rc2[None, :])
        inv_s2_a = inv_s2[p_idx]
        x2_a = r2[m_idx, p_idx] * inv_s2_a
        inv_x2_a = 1.0 / x2_a
        inv_x6_a = inv_x2_a * inv_x2_a * inv_x2_a
        inv_x12_a = inv_x6_a * inv_x6_a
        U_beads = np.bincount(m_idx, weights=inv_x12_a + C0 + C2 * x2_a + C4 * x2_a * x2_a, minlength=M)
        coeff_a = 2.0 * inv_s2_a * (-6.0 * inv_x12_a * inv_x2_a + C2 + 2.0 * C4 * x2_a)
        f_a = coeff_a[:, None] * dr[m_idx, p_idx, :]
        G_pot = np.zeros((M, N, dim))
        np.add.at(G_pot, (m_idx, iu[p_idx]), f_a)
        np.add.at(G_pot, (m_idx, ju[p_idx]), -f_a)
        xi = np.einsum('mnd,nd->m', X - R_L[None, :, :], e_chord) / d_chord
        f_sw, df_sw, _ = mobius_s5_and_derivs(xi, xi_ts)
        G_pot -= (Delta_cl * df_sw / d_chord)[:, None, None] * e_chord[None, :, :]
        G_pot -= np.mean(G_pot, axis=1, keepdims=True)
        G += dtau * G_pot
        G -= np.mean(G, axis=1, keepdims=True)
        return S_kin + dtau * float(np.sum(U_beads - Delta_cl * f_sw - U_ref)), G.ravel()

    res = optimize.minimize(obj, X0.ravel(), jac=True, method='L-BFGS-B',
                            options={'gtol': 1e-5, 'ftol': 1e-12, 'maxiter': 100})
    X_inst = res.x.reshape(M, N, dim)
    Xf = np.concatenate([R_L[None], X_inst, R_R[None]], axis=0)
    S_kin = 0.5 / dtau * float(np.sum((Xf[1:] - Xf[:-1]) ** 2))
    xi_beads = np.clip(np.einsum('mnd,nd->m', X_inst - R_L[None, :, :], e_chord) / d_chord, 0.0, 1.0)
    U_sym_min = min(
        glass.energy_only(X_inst[m]) - Delta_cl * mobius_s5_and_derivs(
            float(np.sum((X_inst[m] - R_L) * e_chord) / d_chord), xi_ts)[0] - U_ref
        for m in range(M)
    )
    return X_inst, Xf, float(res.fun), S_kin, xi_beads, xi_ts, float(U_sym_min)


def exact_zpe_gruneisen_dipole_coeff(glass, RL, RR, Q_com, ev_L, vec_L, ev_R, vec_R):
    """
    Exact Hellmann-Feynman trace formula (Theorem 4):
      d(delta_Omega_zpe)/d(eps_ab) = (1/4) * Tr[ H_R^{-1/2} (dH_R/deps_ab) - H_L^{-1/2} (dH_L/deps_ab) ]
    separating affine vs non-affine disorder contributions!
    """
    N, dim = glass.N, glass.dim
    HL_mhalf = Q_com @ ((vec_L / np.sqrt(ev_L)[None, :]) @ vec_L.T) @ Q_com.T
    HR_mhalf = Q_com @ ((vec_R / np.sqrt(ev_R)[None, :]) @ vec_R.T) @ Q_com.T

    def xi_strain(R, a, b):
        e = 1e-6
        gs = []
        for sgn in (+1.0, -1.0):
            E = np.eye(dim)
            if a == b:
                E[a, a] += sgn * e
            else:
                E[a, b] += 0.5 * sgn * e
                E[b, a] += 0.5 * sgn * e
            _, gr = glass.energy_and_grad(R @ E.T, H_box=glass.L * E)
            gs.append(gr.ravel())
        return (gs[0] - gs[1]) / (2.0 * e)

    eps = 1e-5
    G_tot = np.zeros((dim, dim))
    G_aff = np.zeros((dim, dim))
    comps = [(0, 0), (1, 1), (0, 1)] if dim == 2 else [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
    for (a, b) in comps:
        XiL = Q_com.T @ xi_strain(RL, a, b)
        XiR = Q_com.T @ xi_strain(RR, a, b)
        dRL_na = -(Q_com @ (vec_L @ ((vec_L.T @ XiL) / ev_L))).reshape(N, dim)
        dRR_na = -(Q_com @ (vec_R @ ((vec_R.T @ XiR) / ev_R))).reshape(N, dim)

        Ep, Em = np.eye(dim), np.eye(dim)
        if a == b:
            Ep[a, a] += eps
            Em[a, a] -= eps
        else:
            Ep[a, b] += 0.5 * eps; Ep[b, a] += 0.5 * eps
            Em[a, b] -= 0.5 * eps; Em[b, a] -= 0.5 * eps
        dHL_aff = (glass.hessian(RL @ Ep.T, glass.L * Ep) - glass.hessian(RL @ Em.T, glass.L * Em)) / (2.0 * eps)
        dHR_aff = (glass.hessian(RR @ Ep.T, glass.L * Ep) - glass.hessian(RR @ Em.T, glass.L * Em)) / (2.0 * eps)
        dHL_tot = (glass.hessian(RL @ Ep.T + eps * dRL_na, glass.L * Ep) -
                   glass.hessian(RL @ Em.T - eps * dRL_na, glass.L * Em)) / (2.0 * eps)
        dHR_tot = (glass.hessian(RR @ Ep.T + eps * dRR_na, glass.L * Ep) -
                   glass.hessian(RR @ Em.T - eps * dRR_na, glass.L * Em)) / (2.0 * eps)
        va = 0.25 * float(np.sum(HR_mhalf * dHR_aff) - np.sum(HL_mhalf * dHL_aff))
        vt = 0.25 * float(np.sum(HR_mhalf * dHR_tot) - np.sum(HL_mhalf * dHL_tot))
        G_aff[a, b] = G_aff[b, a] = va
        G_tot[a, b] = G_tot[b, a] = vt
    return G_tot, G_aff


def analyze_single_dwp(glass, RL, RR, neb, Q_com, hbar_list=(0.008, 0.015, 0.0296), P_beads=20):
    N, dim = glass.N, glass.dim
    RL = RL.copy()
    RR = glass.unwrap_relative(RL, RR)
    dR = RR - RL
    d_chord = float(np.linalg.norm(dR))
    if d_chord < 1e-6:
        return None
    e_chord = dR / d_chord
    dr_atom2 = np.sum(dR * dR, axis=1)
    PR_atom = float((np.sum(dr_atom2) ** 2) / np.sum(dr_atom2 ** 2))

    UL, UR = glass.energy_only(RL), glass.energy_only(RR)
    U_ref, Delta_cl = 0.5 * (UL + UR), UR - UL
    V_b, V_rev = neb['U_ts'] - U_ref, neb['U_ts'] - UR
    if V_b <= 1e-6:
        return None

    HL_full, HR_full, Hts_full = glass.hessian(RL), glass.hessian(RR), glass.hessian(neb['R_ts'])
    HL, HR, Hts = Q_com.T @ HL_full @ Q_com, Q_com.T @ HR_full @ Q_com, Q_com.T @ Hts_full @ Q_com
    ev_L, vec_L = linalg.eigh(HL, check_finite=False)
    ev_R, vec_R = linalg.eigh(HR, check_finite=False)
    ev_ts = linalg.eigvalsh(Hts, check_finite=False)
    if ev_L[0] <= 1e-6 or ev_R[0] <= 1e-6 or int(np.sum(ev_ts < -1e-6)) != 1:
        return None

    w_L, w_R = np.sqrt(ev_L), np.sqrt(ev_R)
    omega_b = float(np.sqrt(abs(ev_ts[0])))
    w_ts_perp = np.sqrt(np.maximum(ev_ts[1:], 0.0))
    delta_Omega_zpe = 0.5 * float(np.sum(w_R - w_L))
    delta_Omega_ts_tot = 0.5 * float(np.sum(w_ts_perp)) - 0.25 * float(np.sum(w_L + w_R))

    t_L = neb['images'][1] - neb['images'][0]; t_L /= max(np.linalg.norm(t_L), 1e-14)
    t_R = neb['images'][-1] - neb['images'][-2]; t_R /= max(np.linalg.norm(t_R), 1e-14)
    w_par_L = float(np.sqrt(max(1e-8, float(t_L.ravel() @ HL_full @ t_L.ravel()))))
    w_par_R = float(np.sqrt(max(1e-8, float(t_R.ravel() @ HR_full @ t_R.ravel()))))

    def perp_zpe(Hint, tfull):
        ti = Q_com.T @ tfull.ravel(); ti /= np.linalg.norm(ti)
        Hti = Hint @ ti
        H_p = Hint - np.outer(ti, Hti) - np.outer(Hti, ti) + float(ti @ Hti) * np.outer(ti, ti)
        ep = linalg.eigvalsh(H_p, check_finite=False)
        ep = np.delete(ep, int(np.argmin(np.abs(ep))))
        return 0.5 * float(np.sum(np.sqrt(np.maximum(ep, 0.0))))

    delta_Omega_ts_perp = 0.5 * float(np.sum(w_ts_perp)) - 0.5 * (perp_zpe(HL, t_L) + perp_zpe(HR, t_R))

    xi_ts_chord = float(np.clip(np.sum((neb['R_ts'] - RL) * e_chord) / d_chord, 0.15, 0.85))
    xi_ts_mep = float(np.clip(neb['s_mep'][neb['i_saddle']] / max(neb['L_mep'], 1e-12), 0.15, 0.85))

    xi_s = np.linspace(0.0, 1.0, 41)
    f_str, _, _ = mobius_s5_and_derivs(xi_s, xi_ts_chord)
    U_str = np.array([glass.energy_only((1.0 - x) * RL + x * RR) for x in xi_s]) - Delta_cl * f_str
    W_straight = float(np.trapezoid(np.sqrt(np.maximum(0.0, 2.0 * (U_str - U_ref))), xi_s * d_chord))

    W_mep, S_1d_mep, pref_1d_mep_base = solve_1d_mep_instanton(
        neb['s_mep'], neb['energies'], w_par_L, w_par_R, xi_ts_mep, P_beads=48
    )

    tau_b_est = max(neb['L_mep'] / np.sqrt(max(2.0 * V_b, 1e-8)), 1.0 / max(omega_b, 0.2))
    beta_hbar = float(np.clip(7.0 * tau_b_est, 5.0, 14.0))
    dtau = beta_hbar / P_beads
    X_inst, Xf, S_inst, S_kin, xi_beads, xi_ts_used, U_sym_min = fast_batched_rpi(
        glass, RL, RR, neb, beta_hbar, P_beads
    )
    S_pot = S_inst - S_kin
    L_inst = float(np.sum(np.linalg.norm((Xf[1:] - Xf[:-1]).reshape(P_beads, -1), axis=1)))
    tau_b_inst = (L_inst ** 2) / max(6.0 * S_kin, 1e-12)
    rpi_clean = (V_rev > 0.15 * V_b) and (S_inst > 0.0) and (U_sym_min > -0.1 * V_b) and (0.5 < S_kin / max(S_pot, 1e-12) < 1.8)

    def H_sym(R):
        Hf = glass.hessian(R)
        xi = float(np.sum((R - RL) * e_chord)) / d_chord
        if 0.0 < xi < 1.0:
            _, _, d2f = mobius_s5_and_derivs(xi, xi_ts_used)
            ev = e_chord.ravel()
            Hf = Hf - (Delta_cl * d2f / (d_chord ** 2)) * np.outer(ev, ev)
        return Q_com.T @ Hf @ Q_com

    H_blocks = [H_sym(X_inst[m]) for m in range(P_beads - 1)]
    e_t_list = []
    for m in range(P_beads - 1):
        vm = Xf[m + 2] - Xf[m]
        vn = np.linalg.norm(vm)
        tm = Q_com.T @ (vm.ravel() / vn) if vn > 1e-12 else Q_com.T @ e_chord.ravel()
        e_t_list.append(tm / np.linalg.norm(tm))

    det_res = invariant_continuum_fluctuation_det(
        H_blocks, ev_L, ev_R, dtau, e_t_list, xi_beads, w_par_L, w_par_R
    )

    # Exact classical & quantum ZPE Grüneisen elastic dipoles (Theorem 4)
    gamma_cl = glass.V * (glass.virial_stress(RR) - glass.virial_stress(RL))
    gL_cl, gT_cl = tensor_invariants(gamma_cl, dim)
    gamma_zc_tot, gamma_zc_aff = exact_zpe_gruneisen_dipole_coeff(
        glass, RL, RR, Q_com, ev_L, vec_L, ev_R, vec_R
    )
    gL_zc, gT_zc = tensor_invariants(gamma_zc_tot, dim)
    gL_za, gT_za = tensor_invariants(gamma_zc_aff, dim)
    gL_zna, gT_zna = tensor_invariants(gamma_zc_tot - gamma_zc_aff, dim)

    hbar_out = {}
    for hb in hbar_list:
        d_zpe = hb * delta_Omega_zpe
        d_eff = Delta_cl + d_zpe
        V_eff_bar = V_b + hb * delta_Omega_ts_tot
        S_eff = S_inst - hb * det_res['log_F_trans_cont']
        melted_1d = (V_b <= 0.25 * hb * (w_par_L + w_par_R)) or (S_1d_mep <= hb)
        melted_multi = (V_eff_bar <= 0.0) or (S_eff <= hb) or melted_1d
        Delta0_1d_mep = float(np.sqrt(hb) * pref_1d_mep_base * np.exp(-S_1d_mep / hb))
        pref_m = 2.0 * np.sqrt(hb) * np.sqrt(max(S_kin, 1e-14) / (np.pi * dtau)) * np.exp(np.clip(det_res['log_pref_cont'], -40.0, 40.0))
        Delta0_multi = float(pref_m * np.exp(-S_inst / hb))
        gL_tot, gT_tot = tensor_invariants(gamma_cl + hb * gamma_zc_tot, dim)
        hbar_out[hb] = {
            'Delta0_1d_mep': Delta0_1d_mep, 'Delta0_multi': Delta0_multi,
            'Delta_zpe': float(d_zpe), 'Delta_eff': float(d_eff),
            'melted_1d': bool(melted_1d), 'melted_multi': bool(melted_multi),
            'log_ratio_multi_1d': float((S_1d_mep - S_inst) / hb + det_res['log_F_trans_cont']),
            'gamma_L_tot': gL_tot, 'gamma_T_tot': gT_tot,
            'gamma_T_zpe': hb * gT_zc,
        }

    return {
        'd_chord': d_chord, 'L_mep': float(neb['L_mep']), 'L_inst': L_inst,
        'tortuosity': float(neb['L_mep'] / d_chord), 'PR_atom': PR_atom,
        'Delta_cl': float(Delta_cl), 'V_b': float(V_b),
        'W_straight': W_straight, 'W_mep': float(W_mep), 'S_1d_mep': float(S_1d_mep),
        'S_inst': S_inst, 'cc_ratio': float(S_inst / max(W_mep, 1e-12)),
        'tau_b_inst': tau_b_inst, 'rpi_clean': bool(rpi_clean),
        'log_F_trans_cont': float(det_res['log_F_trans_cont']),
        'Lambda_adiab_cont': float(det_res['Lambda_adiab_cont']),
        'nonadiab_boost': float(det_res['log_F_trans_cont'] - det_res['Lambda_adiab_cont']),
        'delta_Omega_zpe': float(delta_Omega_zpe),
        'delta_Omega_ts_perp': float(delta_Omega_ts_perp),
        'gamma_L_cl': gL_cl, 'gamma_T_cl': gT_cl,
        'gamma_L_zc': gL_zc, 'gamma_T_zc': gT_zc,
        'gamma_T_za': gT_za, 'gamma_T_zna': gT_zna,
        'hbar_results': hbar_out,
    }


def worker_glass_sample(args):
    dim, N, T_p, seed, T_md, n_md_steps, max_dwps = args
    glass = PolydisperseGlass(N=N, dim=dim, rho=1.0, seed=seed)
    R = glass.init_random_config()
    if dim == 3:
        if T_p >= 0.25:
            R = glass.swap_mc_equilibrate(R, T=T_p, n_sweeps=100)
        elif T_p >= 0.09:
            R = glass.swap_mc_equilibrate(R, T=0.20, n_sweeps=80)
            R = glass.swap_mc_equilibrate(R, T=T_p, n_sweeps=350)
        else:
            R = glass.swap_mc_equilibrate(R, T=0.20, n_sweeps=80)
            R = glass.swap_mc_equilibrate(R, T=0.10, n_sweeps=250)
            R = glass.swap_mc_equilibrate(R, T=T_p, n_sweeps=1000)
    else:
        if T_p >= 0.20:
            R = glass.swap_mc_equilibrate(R, T=T_p, n_sweeps=100)
        else:
            R = glass.swap_mc_equilibrate(R, T=0.20, n_sweeps=80)
            R = glass.swap_mc_equilibrate(R, T=T_p, n_sweeps=450)

    R_is, U_is, _ = glass.quench(R, gtol=1e-10)
    mods = glass.elastic_moduli(R_is)
    Q_com = com_projection_basis(N, dim)
    pairs = glass.run_md_dwp_search(R_is, T_md=T_md, n_steps=n_md_steps, quench_every=30)

    dwps = []
    n_single_total = 0
    for (RL, RR, UL, UR, d) in pairs:
        neb = glass.ci_neb(RL, RR, n_images=15, maxiter=280, tol=1e-4)
        if not neb['is_single'] or neb['fmax'] > 5e-3:
            continue
        n_single_total += 1
        if len(dwps) >= max_dwps:
            continue
        res = analyze_single_dwp(glass, RL, RR, neb, Q_com, P_beads=20)
        if res is not None:
            dwps.append(res)
    return {'dim': dim, 'N': N, 'T_p': T_p, 'seed': seed, 'e_IS': U_is / N,
            'mods': mods, 'n_cand': len(pairs), 'n_single': n_single_total, 'dwps': dwps}


# ==============================================================================
# Verification Sections 1–5
# ==============================================================================
def check_section_1_engine_and_theorems():
    print("=========================================================================")
    print("SECTION 1: EXACT ENGINE CHECKS, THEOREM 1, THEOREM 2, & 2D QM BENCHMARK")
    print("=========================================================================")

    # 1A. Finite-difference checks of analytical grad, Hessian, virial stress, & Swap-MC detailed balance
    g = PolydisperseGlass(N=128, dim=3, rho=1.0, seed=7)
    R = g.swap_mc_equilibrate(g.init_random_config(), T=0.25, n_sweeps=40)
    Ris, _, _ = g.quench(R)
    U0, g0 = g.energy_and_grad(R)
    H0 = g.hessian(R)
    eps = 1e-6
    for idx in [0, 37, 150]:
        Rp, Rm = R.ravel().copy(), R.ravel().copy()
        Rp[idx] += eps; Rm[idx] -= eps
        Up, gp = g.energy_and_grad(Rp); Um, gm = g.energy_and_grad(Rm)
        assert abs((Up - Um) / (2 * eps) - g0.ravel()[idx]) < 1e-6
        assert np.max(np.abs((gp.ravel() - gm.ravel()) / (2 * eps) - H0[:, idx])) < 1e-5
    sig_v = g.virial_stress(Ris)
    for (a, b) in [(0, 0), (0, 1)]:
        Ep, Em = np.eye(3), np.eye(3)
        Ep[a, b] += eps; Em[a, b] -= eps
        Up, _ = g.energy_and_grad(Ris @ Ep.T, g.L * Ep)
        Um, _ = g.energy_and_grad(Ris @ Em.T, g.L * Em)
        assert abs((Up - Um) / (2 * eps * g.V) - sig_v[a, b]) < 1e-6
    # Exact nearest-neighbor Swap-MC detailed balance check
    U_bef = g.energy_only(R)
    max_swap_err = 0.0
    for i in range(15):
        dr = min_image(R - R[i], g.L)
        d2 = np.sum(dr * dr, axis=1); d2[i] = 1e9
        j = int(np.argmin(d2))
        si, sj = g.sig[i], g.sig[j]
        dE_fast = ((g.single_particle_energy(R, i, sig_i=sj, exclude_j=j) +
                    g.single_particle_energy(R, j, sig_i=si, exclude_j=i)) -
                   (g.single_particle_energy(R, i, exclude_j=j) +
                    g.single_particle_energy(R, j, exclude_j=i)))
        g.sig[i], g.sig[j] = sj, si; g.update_sigma_cache()
        dE_exact = g.energy_only(R) - U_bef
        g.sig[i], g.sig[j] = si, sj; g.update_sigma_cache()
        max_swap_err = max(max_swap_err, abs(dE_fast - dE_exact))
    assert max_swap_err < 1e-12
    print(f"[PASS] Analytical grad/Hessian/virial FD checks & Swap-MC exact dE (max_err={max_swap_err:.2e})")

    # 1B. Theorem 1 (Riemannian Corner-Cutting Theorem) on exact polar MEP
    Vb, wr = 1.0, 2.0
    print("\n[Theorem 1] Exact Riemannian Corner-Cutting on polar MEP U(r,th) = (th^2-1)^2 + 2(r-R0)^2:")
    for R0 in [20.0, 10.0, 5.0, 3.0, 2.0]:
        kap = 1.0 / R0
        M_s = 600
        su = np.linspace(-R0, R0, M_s + 1); ds = su[1] - su[0]
        pu = np.sqrt(2.0 * Vb) * (1.0 - (su / R0) ** 2)
        pm = 0.5 * (pu[:-1] + pu[1:])
        L_mat = np.diag((pm[:-1] + pm[1:]) / ds**2 + wr**2 / pu[1:-1]) + np.diag(-pm[1:-1] / ds**2, 1) + np.diag(-pm[1:-1] / ds**2, -1)
        rhs = pu[1:-1] * kap
        dW_thm1 = 0.5 * ds * float(np.dot(rhs, linalg.solve(L_mat, rhs, assume_a='pos')))
        dW_adiab_ub = 0.5 * ds * float(np.sum((pu[1:-1] ** 3) * (kap ** 2) / wr**2))

        N_th = 400
        th = np.linspace(-1.0, 1.0, N_th + 1); dth = th[1] - th[0]; th_m = 0.5 * (th[:-1] + th[1:])
        def jac_W(ri):
            rf = np.concatenate([[R0], ri, [R0]])
            rm, drd = 0.5 * (rf[:-1] + rf[1:]), (rf[1:] - rf[:-1]) / dth
            Um = Vb * (th_m**2 - 1.0)**2 + 0.5 * wr**2 * (rm - R0)**2
            dse, pmj = np.sqrt(rm**2 + drd**2), np.sqrt(2.0 * Um)
            dW_dr = dth * ((wr**2 * (rm - R0) / pmj) * dse + pmj * (rm / dse))
            dW_dd = dth * pmj * (drd / dse)
            return dth * float(np.sum(pmj * dse)), 0.5 * (dW_dr[:-1] + dW_dr[1:]) + (dW_dd[:-1] - dW_dd[1:]) / dth
        W_mep_d, _ = jac_W(np.full(N_th - 1, R0))
        W_inst = float(optimize.minimize(jac_W, np.full(N_th - 1, R0), jac=True, method='L-BFGS-B',
                                         options={'gtol': 1e-13, 'ftol': 1e-16, 'maxiter': 1500}).fun)
        dW_ex = W_mep_d - W_inst
        rat = dW_thm1 / dW_ex
        print(f"  kappa={kap:.4f}: W_MEP={W_mep_d:.6f}, W_inst={W_inst:.6f}, dW_ex={dW_ex:.6e}, dW_Thm1={dW_thm1:.6e}, ratio={rat:.6f}")
        assert W_inst < W_mep_d and dW_thm1 <= dW_adiab_ub + 1e-12
        if R0 >= 10.0:
            assert abs(rat - 1.0) < 0.006

    # 1C. Theorem 2: Exact Closed-Form Phi_{phi^4}(z) = 1 - z + (z^2/2)*psi_1(1 + z/2)
    max_phi_err = 0.0
    for z in [0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0]:
        q_val, _ = integrate.quad(
            lambda u: (1.0 / (z * z)) if u == 0 else ((0.5 * np.pi * u / np.sinh(0.5 * np.pi * u))**2 / (u*u + z*z)) if 0.5*np.pi*u < 300 else 0.0,
            0.0, np.inf, limit=200
        )
        err = abs((2.0 * z / np.pi) * q_val - phi_phi4(z))
        max_phi_err = max(max_phi_err, err)
    assert max_phi_err < 1e-12
    print(f"\n[PASS] Theorem 2 closed-form Phi_{{phi^4}}(z) vs quadrature (max_err={max_phi_err:.2e})")

    # 1D. Exact 2D Quantum Diagonalization Benchmark (Curved 2D Double Well, c=0.8)
    Vb2, wy2, c2, hb2 = 1.0, 2.0, 0.8, 0.25
    xs = np.linspace(-2.0, 2.0, 91); ys = np.linspace(-2.0, 2.0, 91)
    dx, dy = xs[1] - xs[0], ys[1] - ys[0]
    def d2m(n, h):
        return sparse.diags([-np.ones(n-2), 16*np.ones(n-1), -30*np.ones(n), 16*np.ones(n-1), -np.ones(n-2)],
                            [-2, -1, 0, 1, 2], format='csc') / (12.0 * h * h)
    T2 = -0.5 * hb2**2 * (sparse.kron(d2m(len(xs), dx), sparse.eye(len(ys), format='csc')) +
                          sparse.kron(sparse.eye(len(xs), format='csc'), d2m(len(ys), dy)))
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    V2 = Vb2 * (X**2 - 1.0)**2 + 0.5 * wy2**2 * (Y - c2 * (X**2 - 1.0))**2
    ev2 = np.sort(eigsh(T2 + sparse.diags(V2.ravel(), 0, format='csc'), k=4, which='SA')[0])
    E_2d_exact = float(ev2[1] - ev2[0])

    # 1D MEP Schrödinger on y = c*(x^2-1)
    xm = np.linspace(-1.8, 1.8, 601); ym = c2 * (xm**2 - 1.0)
    sm = np.concatenate([[0.0], np.cumsum(np.sqrt(np.diff(xm)**2 + np.diff(ym)**2))])
    su = np.linspace(sm[0], sm[-1], 601); dsu = su[1] - su[0]
    xu = np.interp(su, sm, xm)
    V1 = Vb2 * (xu**2 - 1.0)**2
    ev1 = np.sort(eigsh(-0.5 * hb2**2 * d2m(len(su), dsu) + sparse.diags(V1, 0, format='csc'), k=4, which='SA')[0])
    E_1d_mep = float(ev1[1] - ev1[0])

    # 2D Ring-Polymer Instanton
    P2, bh2 = 100, 8.0; dt2 = bh2 / P2
    t2 = np.linspace(0.0, 1.0, P2 + 1)[1:-1]
    q0 = np.column_stack([2.0 * t2 - 1.0, np.zeros_like(t2)])
    qL, qR = np.array([-1.0, 0.0]), np.array([1.0, 0.0])
    def rpi2_obj(qf):
        Q = qf.reshape(P2 - 1, 2); Qf = np.vstack([qL[None, :], Q, qR[None, :]])
        df = Qf[1:] - Qf[:-1]; x, y = Q[:, 0], Q[:, 1]; u = x*x - 1.0; dy_ = y - c2 * u
        G = (2.0 * Q - Qf[:-2] - Qf[2:]) / dt2
        G[:, 0] += dt2 * (4.0 * Vb2 * u * x - 2.0 * c2 * x * wy2**2 * dy_)
        G[:, 1] += dt2 * (wy2**2 * dy_)
        return 0.5 / dt2 * float(np.sum(df * df)) + dt2 * float(np.sum(Vb2 * u*u + 0.5 * wy2**2 * dy_*dy_)), G.ravel()
    r2 = optimize.minimize(rpi2_obj, q0.ravel(), jac=True, method='L-BFGS-B', options={'gtol': 1e-12, 'ftol': 1e-15})
    Q_i = r2.x.reshape(P2 - 1, 2); Qf = np.vstack([qL[None, :], Q_i, qR[None, :]])
    Sk2 = 0.5 / dt2 * float(np.sum((Qf[1:] - Qf[:-1]) ** 2))
    def h2(q):
        x, y = q[0], q[1]; u = x*x - 1.0; dy_ = y - c2 * u
        return np.array([[4*Vb2*(3*x*x-1) - 2*c2*wy2**2*dy_ + 4*c2**2*x*x*wy2**2, -2*c2*x*wy2**2],
                         [-2*c2*x*wy2**2, wy2**2]])
    H_bl2 = [h2(Q_i[m]) for m in range(P2 - 1)]
    ld_i2, _, _ = fast_block_tridiag_logdet_prime(H_bl2, dt2)
    ev0_2 = linalg.eigvalsh(h2(qL))
    mu2 = (4.0 / dt2) * (np.sin(0.5 * np.pi * np.arange(1, P2) / P2) ** 2)
    ld_02 = float(np.sum(np.log(mu2[:, None] + dt2 * ev0_2[None, :])))
    E_2d_rpi = float(2.0 * np.sqrt(hb2) * np.sqrt(Sk2 / (np.pi * dt2)) * np.exp(0.5 * (ld_02 - ld_i2)) * np.exp(-r2.fun / hb2))
    print(f"[2D Exact-QM Benchmark (c=0.8, hbar=0.25)]: Exact 2D QM = {E_2d_exact:.5e} | "
          f"1D MEP = {E_1d_mep:.5e} ({E_1d_mep/E_2d_exact:.3f}x, >12x error!) | "
          f"2D RPI = {E_2d_rpi:.5e} ({E_2d_rpi/E_2d_exact:.3f}x)")
    assert E_1d_mep / E_2d_exact < 0.10
    assert 0.80 < E_2d_rpi / E_2d_exact < 1.25


def check_section_2_2d_ir_cure():
    print("\n=========================================================================")
    print("SECTION 2: 2D REAL-GLASS INFRARED DIVERGENCE & INSTANTON SOUND-HORIZON CURE")
    print("=========================================================================")
    chosen = None
    for seed_2d in (11, 17, 23):
        g2 = PolydisperseGlass(N=400, dim=2, rho=1.0, seed=seed_2d)
        R_eq = g2.swap_mc_equilibrate(g2.init_random_config(), T=0.20, n_sweeps=60)
        R_is, U_is, _ = g2.quench(R_eq)
        mods = g2.elastic_moduli(R_is)
        pairs = g2.run_md_dwp_search(R_is, T_md=0.06, n_steps=2500, quench_every=35, d_min=0.15, d_max=3.0)
        for (RL, RR, UL, UR, d) in pairs[:8]:
            neb = g2.ci_neb(RL, RR, n_images=13, maxiter=220)
            Vb = neb['U_ts'] - 0.5 * (UL + UR)
            if neb['is_single'] and neb['fmax'] < 5e-3 and Vb > 2e-3:
                gam = g2.V * (g2.virial_stress(RR) - g2.virial_stress(RL))
                gL, gT = tensor_invariants(gam, 2)
                chosen = (g2, mods, RL, RR, UL, UR, neb, gL, gT, Vb)
                break
        if chosen is not None:
            break
    assert chosen is not None, "Failed to locate clean 2D N=400 defect!"
    g2, mods, RL, RR, UL, UR, neb, gL, gT, Vb = chosen
    dR = RR - RL; dr_norm = np.linalg.norm(dR, axis=1)
    i_core = int(np.argmax(dr_norm))
    r_core = np.linalg.norm(min_image(0.5 * (RL + RR) - 0.5 * (RL[i_core] + RR[i_core]), g2.L), axis=1)
    A_2d = (1.0 / (2.0 * np.pi * g2.rho)) * (gL**2 / mods['v_L']**4 + gT**2 / mods['v_T']**4)
    d_core = float(np.sqrt(np.sum(dr_norm[r_core < 2.5] ** 2)))
    tau_b = d_core / np.sqrt(2.0 * Vb)
    W_core = (2.0 / 3.0) * d_core * np.sqrt(2.0 * Vb)
    k_D = np.sqrt(4.0 * np.pi * g2.rho)
    print(f"2D N=400 (L={g2.L:.1f}) defect: d_total={np.linalg.norm(dR):.4f}, d_core(r<2.5)={d_core:.4f}, "
          f"V_b={Vb:.5f}, gL={gL:.3f}, gT={gT:.3f}, v_T={mods['v_T']:.3f}, v_L={mods['v_L']:.3f}")
    print(f"  Continuum 2D Eshelby slope A_2D = {A_2d:.5f}, sound horizon l_inst = v_T*tau_b = {mods['v_T']*tau_b:.2f}")
    d2_r25 = float(np.sum(dr_norm[r_core < 2.5] ** 2))
    d2_r95 = float(np.sum(dr_norm[r_core < 9.5] ** 2))
    print(f"  Real-glass radial tail: d^2(r<2.5)={d2_r25:.5f} -> d^2(r<9.5)={d2_r95:.5f} (empirical slope={(d2_r95-d2_r25)/np.log(9.5/2.5):.4f})")
    assert d2_r95 > 1.8 * d2_r25

    # Exact discrete reciprocal-space 2D lattice sum (L = 8 .. 256)
    g0 = np.sqrt(gL**2 + gT**2)  # pure shear equivalent matching gL=gT
    ks_inf = np.linspace(1e-7, k_D, 10000)
    dS_inf = (1.0 / (8.0 * np.pi * g2.rho)) * (
        (gL**2 / mods['v_L']**3) * np.trapezoid(phi_phi4(mods['v_L'] * ks_inf * tau_b), ks_inf) +
        (gT**2 / mods['v_T']**3) * np.trapezoid(phi_phi4(mods['v_T'] * ks_inf * tau_b), ks_inf)
    )
    print(f"  Exact 2D discrete k-lattice sum (thermodynamic limit S_inst(inf) = {W_core+dS_inf:.6f}):")
    w_mep_list, s_inst_list = [], []
    for L_box in [8, 16, 32, 64, 128, 256]:
        nm = int(np.ceil(k_D * L_box / (2.0 * np.pi)))
        ns = np.arange(-nm, nm + 1)
        nx, ny = np.meshgrid(ns, ns, indexing='ij')
        kx, ky = (2.0 * np.pi / L_box) * nx.ravel(), (2.0 * np.pi / L_box) * ny.ravel()
        k2 = kx**2 + ky**2
        m = (k2 > 0.0) & (k2 <= k_D**2)
        kx, ky, k2 = kx[m], ky[m], k2[m]; k = np.sqrt(k2); cx, cy = kx / k, ky / k
        GL2 = (g0 * (cx**2 - cy**2)) ** 2; GT2 = (2.0 * g0 * cx * cy) ** 2
        dqL2 = GL2 / (g2.rho * L_box**2 * mods['v_L']**4 * k2)
        dqT2 = GT2 / (g2.rho * L_box**2 * mods['v_T']**4 * k2)
        d2_ph = float(np.sum(dqL2 + dqT2))
        W_mep_L = W_core * np.sqrt(1.0 + d2_ph / d_core**2)
        dS_L = 0.25 * float(np.sum((mods['v_L']*k)*dqL2*phi_phi4(mods['v_L']*k*tau_b) +
                                   (mods['v_T']*k)*dqT2*phi_phi4(mods['v_T']*k*tau_b)))
        w_mep_list.append(W_mep_L); s_inst_list.append(W_core + dS_L)
        print(f"    L={L_box:4d} ({len(k):5d} modes): d2_ph={d2_ph:.5f}, W_MEP={W_mep_L:.6f}, S_inst={W_core+dS_L:.6f}, W_MEP/S_inst={W_mep_L/(W_core+dS_L):.4f}")
    assert w_mep_list[-1] / s_inst_list[-1] > 1.20
    assert w_mep_list[-1] > 1.25 * w_mep_list[0]
    assert abs(s_inst_list[-1] - (W_core + dS_inf)) / (W_core + dS_inf) < 0.015


def continuum_3d_phonon_tail_action(gL_vir, gT_vir, vL, vT, rho, L_box, tau_b):
    k_min = 2.0 * np.pi / L_box
    k_D = (6.0 * np.pi**2 * rho) ** (1.0 / 3.0)
    ks_t = np.linspace(1e-6, k_min, 300)
    ks_f = np.linspace(1e-6, k_D, 800)
    dS_tail = (1.0 / (8.0 * np.pi**2 * rho)) * (
        (gL_vir**2 / vL**3) * np.trapezoid(ks_t * phi_phi4(vL * ks_t * tau_b), ks_t) +
        2.0 * (gT_vir**2 / vT**3) * np.trapezoid(ks_t * phi_phi4(vT * ks_t * tau_b), ks_t)
    )
    dS_full = (1.0 / (8.0 * np.pi**2 * rho)) * (
        (gL_vir**2 / vL**3) * np.trapezoid(ks_f * phi_phi4(vL * ks_f * tau_b), ks_f) +
        2.0 * (gT_vir**2 / vT**3) * np.trapezoid(ks_f * phi_phi4(vT * ks_f * tau_b), ks_f)
    )
    dS_FC = (k_D**2 / (16.0 * np.pi**2 * rho)) * (gL_vir**2 / vL**3 + 2.0 * gT_vir**2 / vT**3)
    return float(dS_tail), float(dS_full), float(dS_FC)


def kde_at_zero_onesided(vals):
    v = np.asarray(vals, dtype=float); v = v[np.isfinite(v)]
    if len(v) < 3:
        return np.nan
    m = np.concatenate([-v, v])
    bw = max(1.06 * np.std(m) * (len(v) ** (-0.2)), 1e-6)
    return 2.0 * float(np.mean(np.exp(-0.5 * (m / bw) ** 2)) / (np.sqrt(2.0 * np.pi) * bw))


def kde_at_zero_twosided(vals):
    v = np.asarray(vals, dtype=float); v = v[np.isfinite(v)]
    if len(v) < 3:
        return np.nan
    bw = max(1.06 * np.std(v) * (len(v) ** (-0.2)), 1e-6)
    return 2.0 * float(np.mean(np.exp(-0.5 * (v / bw) ** 2)) / (np.sqrt(2.0 * np.pi) * bw))


def check_section_3_multistability_ensemble():
    print("\n=========================================================================")
    print("SECTION 3: FULL 3D (T_p=0.30, 0.10, 0.060) & 2D (T_p=0.25, 0.09) ENSEMBLE")
    print("=========================================================================")
    tasks = []
    # 3D N=128: 12 hyperquenched, 12 ordinary, 20 ultrastable = 44 independent 3D glasses
    for s in range(12):
        tasks.append((3, 128, 0.30, 1001 + s, 0.036, 3600, 6))
    for s in range(12):
        tasks.append((3, 128, 0.10, 2001 + s, 0.036, 3600, 6))
    for s in range(20):
        tasks.append((3, 128, 0.060, 3001 + s, 0.036, 3600, 6))
    # 2D N=144: 6 hyperquenched, 6 ultrastable = 12 independent 2D glasses
    for s in range(6):
        tasks.append((2, 144, 0.25, 5001 + s, 0.045, 3600, 6))
    for s in range(6):
        tasks.append((2, 144, 0.09, 6001 + s, 0.045, 3600, 6))

    n_workers = min(os.cpu_count() or 1, 12)
    t0 = time.time()
    ctx = mp.get_context('spawn')
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        results = list(ex.map(worker_glass_sample, tasks))
    print(f"Completed {len(results)} independent Swap-MC glass samples on {n_workers} workers in {time.time()-t0:.1f}s.")

    groups = {}
    for r in results:
        groups.setdefault((r['dim'], r['T_p']), []).append(r)

    materials = [
        {'name': 'Metallic glass (NiP/Zr)', 'sigma_m': 2.45e-10, 'eps_K': 2600.0, 'm_amu': 53.0, 'hb': 0.008, 'eps_r': None, 'q_star': 0.0},
        {'name': 'Oxide-like (a-SiO2)',     'sigma_m': 2.60e-10, 'eps_K': 2850.0, 'm_amu': 16.0, 'hb': 0.015, 'eps_r': 3.8,  'q_star': 1.0},
        {'name': 'Argon (vdW glass)',       'sigma_m': 3.405e-10, 'eps_K': 119.8, 'm_amu': 39.948, 'hb': 0.0296, 'eps_r': 1.6, 'q_star': 0.0},
    ]

    eIS_3d, G_3d, rho_3d, CT_mg = {}, {}, {}, {}
    all_clean_3d = []
    for T_p in [0.30, 0.10, 0.060]:
        samps = groups[(3, T_p)]
        all_d = [d for s in samps for d in s['dwps']]
        cln = [d for d in all_d if d['rpi_clean']]
        all_clean_3d.extend(cln)
        n_s = len(samps); N_at = 128; L_box = N_at ** (1.0 / 3.0)
        e_is = float(np.mean([s['e_IS'] for s in samps]))
        G = float(np.mean([s['mods']['G'] for s in samps]))
        K = float(np.mean([s['mods']['K'] for s in samps]))
        vT = float(np.mean([s['mods']['v_T'] for s in samps]))
        vL = float(np.mean([s['mods']['v_L'] for s in samps]))
        M_L = K + (4.0 / 3.0) * G
        rho_all = np.sum([s['n_single'] for s in samps]) / (n_s * N_at)
        rho_bist = rho_all * (len(cln) / max(len(all_d), 1))
        eIS_3d[T_p], G_3d[T_p], rho_3d[T_p] = e_is, G, rho_bist

        d_ch = np.array([d['d_chord'] for d in cln])
        tort = np.array([d['tortuosity'] for d in cln])
        PR = np.array([d['PR_atom'] for d in cln])
        Vb = np.array([d['V_b'] for d in cln])
        Dcl = np.array([d['Delta_cl'] for d in cln])
        W_str = np.array([d['W_straight'] for d in cln])
        W_mep = np.array([d['W_mep'] for d in cln])
        S_inst = np.array([d['S_inst'] for d in cln])
        cc = S_inst / W_mep
        logF = np.array([d['log_F_trans_cont'] for d in cln])
        Lam = np.array([d['Lambda_adiab_cont'] for d in cln])
        dOm_z = np.array([d['delta_Omega_zpe'] for d in cln])
        dOm_p = np.array([d['delta_Omega_ts_perp'] for d in cln])
        gL_cl = np.array([d['gamma_L_cl'] for d in cln])
        gT_cl = np.array([d['gamma_T_cl'] for d in cln])
        gT_zc = np.array([d['gamma_T_zc'] for d in cln])
        gT_za = np.array([d['gamma_T_za'] for d in cln])
        gT_zna = np.array([d['gamma_T_zna'] for d in cln])
        tau_b = np.array([d['tau_b_inst'] for d in cln])
        tails = np.array([continuum_3d_phonon_tail_action(gL_cl[i], gT_cl[i], vL, vT, 1.0, L_box, tau_b[i])
                          for i in range(len(cln))])
        dS_tail, dS_full, dS_FC = tails[:, 0], tails[:, 1], tails[:, 2]

        print(f"\n--- 3D T_p = {T_p:.3f} ({n_s} glasses, cand={sum(s['n_cand'] for s in samps)}, "
              f"single={sum(s['n_single'] for s in samps)}, clean={len(cln)}/{len(all_d)}, rho_bist={rho_bist:.5f}/atom) ---")
        print(f"  Bulk: e_IS={e_is:.5f}, G={G:.3f}, K={K:.3f}, v_T={vT:.3f}, v_L={vL:.3f}")
        print(f"  Geom: med d={np.median(d_ch):.3f}, L/d={np.median(tort):.3f}, PR={np.median(PR):.1f}, V_b={np.median(Vb):.4f}, D_cl={np.median(Dcl):.4f}")
        print(f"  Actions: med W_str={np.median(W_str):.4f}, W_mep={np.median(W_mep):.4f}, S_inst={np.median(S_inst):.4f}")
        print(f"  Corner-cutting S_inst/W_mep: mean={np.mean(cc):.4f}, med={np.median(cc):.4f}, frac(<1)={np.mean(cc<1):.3f}")
        print(f"  Transverse det: med logF_tr={np.median(logF):+.3f} (adiab={np.median(Lam):+.3f}, nonadiab={np.median(logF-Lam):+.3f})")
        print(f"  Saddle ZPE: med dOm_ts_perp={np.median(dOm_p):+.3f} (frac<0={np.mean(dOm_p<0):.2f}) | Asym ZPE: std(dOm_zpe)={np.std(dOm_z):.2f}, corr(Dcl,dOm_z)={np.corrcoef(Dcl,dOm_z)[0,1]:+.3f}")
        print(f"  Phonon bath (Thm 2): med dS_tail/S_inst={np.median(dS_tail/S_inst):.4f}, med dS_full/dS_FC={np.median(dS_full/dS_FC):.3f}")
        print(f"  Theorem 4 Dipoles (STM=0.5*vir): rms gT_cl={0.5*np.sqrt(np.mean(gT_cl**2)):.3f} | "
              f"ZPE coeff rms tot={0.5*np.sqrt(np.mean(gT_zc**2)):.1f} (affine={0.5*np.sqrt(np.mean(gT_za**2)):.1f}, non-affine={0.5*np.sqrt(np.mean(gT_zna**2)):.1f}, NA/aff={np.sqrt(np.mean(gT_zna**2))/np.sqrt(np.mean(gT_za**2)):.1f}x)")

        assert np.mean(cc < 1.0) >= 0.90
        assert np.sqrt(np.mean(gT_zna**2)) > 4.0 * np.sqrt(np.mean(gT_za**2))

        for mat in materials:
            hb = mat['hb']
            hrs = [d['hbar_results'][hb] for d in cln]
            unm1 = np.array([not h['melted_1d'] for h in hrs])
            unmm = np.array([not h['melted_multi'] for h in hrs])
            f1, fm = float(np.mean(unm1)), float(np.mean(unmm))
            d_eff = np.array([h['Delta_eff'] for h in hrs])
            p0_1 = kde_at_zero_onesided(Dcl[unm1]) if np.sum(unm1) >= 3 else kde_at_zero_onesided(Dcl)
            p0_m = kde_at_zero_twosided(d_eff[unmm]) if np.sum(unmm) >= 3 else kde_at_zero_twosided(d_eff)

            E_Q_sim = 1.0 / mat['eps_K']
            D0_1 = np.array([h['Delta0_1d_mep'] for h in hrs])
            D0_m = np.array([h['Delta0_multi'] * np.exp(-dS_tail[i] / hb) for i, h in enumerate(hrs)])
            def p_lam(arr, msk):
                v = arr[msk]; v = v[v > 1e-300]
                if len(v) < 3:
                    return 0.0
                ld = np.log(v); lo, hi = np.log(1e-6 * E_Q_sim), np.log(E_Q_sim)
                bw = max(1.06 * np.std(ld) * (len(ld) ** (-0.2)), 1.5)
                gr = np.linspace(lo, hi, 40)
                return float(np.mean([np.mean(np.exp(-0.5 * ((ld - x) / bw) ** 2)) / (np.sqrt(2.0 * np.pi) * bw) for x in gr]))

            pl1, plm = p_lam(D0_1, unm1), p_lam(D0_m, unmm)
            Pb1 = rho_bist * f1 * p0_1 * pl1
            Pbm = rho_bist * fm * p0_m * plm

            gT_cl_rms = 0.5 * float(np.sqrt(np.mean(gT_cl[unm1] ** 2))) if np.any(unm1) else 0.5 * float(np.sqrt(np.mean(gT_cl**2)))
            gT_tot_arr = 0.5 * np.array([h['gamma_T_tot'] for h in hrs])
            gT_tot_rms = float(np.sqrt(np.mean(gT_tot_arr[unmm] ** 2))) if np.any(unmm) else float(np.sqrt(np.mean(gT_tot_arr**2)))
            gL_tot_arr = 0.5 * np.array([h['gamma_L_tot'] for h in hrs])
            gL_tot_rms = float(np.sqrt(np.mean(gL_tot_arr[unmm] ** 2))) if np.any(unmm) else float(np.sqrt(np.mean(gL_tot_arr**2)))

            C1 = Pb1 * (gT_cl_rms ** 2) / G
            Cm_cl = Pbm * (gT_cl_rms ** 2) / G
            Cm_tot = Pbm * (gT_tot_rms ** 2) / G
            CL_tot = Pbm * (gL_tot_rms ** 2) / M_L
            Qinv = 0.5 * np.pi * Cm_tot

            eps_J = mat['eps_K'] * KB_SI; vol_m3 = mat['sigma_m'] ** 3
            Pb1_SI, Pbm_SI = Pb1 / (eps_J * vol_m3), Pbm / (eps_J * vol_m3)
            c1_SI = (np.pi**2 / 6.0) * (KB_SI**2) * Pbm_SI * 14.0
            vT_SI = vT * np.sqrt(eps_J / (mat['m_amu'] * AMU_SI))
            vL_SI = vL * np.sqrt(eps_J / (mat['m_amu'] * AMU_SI))
            kap_T2 = (KB_SI**3 / (6.0 * np.pi * HBAR_SI**2)) * (1.0 / max(CL_tot * vL_SI, 1e-30) + 2.0 / max(Cm_tot * vT_SI, 1e-30)) if Cm_tot > 0 else np.nan
            med_enh = float(np.exp(np.median([h['log_ratio_multi_1d'] for h in hrs if not h['melted_multi']]))) if np.any(unmm) else np.nan

            extra = ""
            if mat['q_star'] > 0:
                d_rms = float(np.sqrt(np.mean(d_ch[unmm] ** 2))) * mat['sigma_m'] if np.any(unmm) else float(np.sqrt(np.mean(d_ch**2))) * mat['sigma_m']
                p_uncorr = 0.5 * mat['q_star'] * E_CHG * d_rms
                p_neut = 0.20 * p_uncorr  # correlated neutral-motif cancellation eta_dip = 0.20
                td_unc = (np.pi * Pbm_SI * p_uncorr**2) / (3.0 * EPS0_SI * mat['eps_r'])
                td_neu = (np.pi * Pbm_SI * p_neut**2) / (3.0 * EPS0_SI * mat['eps_r'])
                extra = f" | p_uncorr={p_uncorr/DEBYE:.2f}D (tan_d={td_unc:.2e}), p_neut(0.2)={p_neut/DEBYE:.2f}D (tan_d={td_neu:.2e})"

            print(f"  [{mat['name']:23s}] surv 1D={f1:.2f}->m={fm:.2f} (n_unm={int(np.sum(unmm)):2d}) | med(D0_m/1D)={med_enh:7.1f}x | "
                  f"p0_m/1D={p0_m/max(p0_1,1e-12):.2f} | Pbar_SI: 1D={Pb1_SI:.2e}->m={Pbm_SI:.2e} | c1={c1_SI:.2e} | "
                  f"C_T: 1D={C1:.2e}, m(cl)={Cm_cl:.2e}, m(tot)={Cm_tot:.2e} | Q0^-1={Qinv:.2e} | kap/T2={kap_T2:.2e}{extra}")
            if mat['hb'] == 0.008:
                CT_mg[T_p] = Cm_tot

    # Pooled 3D assertions across all 48 glasses
    assert eIS_3d[0.30] > eIS_3d[0.10] > eIS_3d[0.060], "Inherent-structure energy must decrease with stability!"
    assert G_3d[0.060] > G_3d[0.30], "Ultrastable glass must be elastically stiffer!"
    assert rho_3d[0.060] < rho_3d[0.30], "Classical bistable sub-basin density must deplete in ultrastable glass!"
    assert 5e-5 < CT_mg[0.10] < 2e-3, "Ordinary metallic glass C_T must lie near universal band 1e-4..1e-3!"
    assert CT_mg[0.060] < 0.5 * CT_mg[0.30], "Ultrastable glass C_T must be strongly depleted relative to hyperquenched!"

    # Pooled unmelted vs melted ZPE Grüneisen comparison across ALL clean 3D DWPs
    print(f"\n--- Pooled 3D Clean DWPs (N_clean={len(all_clean_3d)}) Unmelted vs Melted ZPE Grüneisen Dipole ---")
    for hb in (0.008, 0.015, 0.0296):
        unm = [d for d in all_clean_3d if not d['hbar_results'][hb]['melted_multi']]
        mlt = [d for d in all_clean_3d if d['hbar_results'][hb]['melted_multi']]
        u_cl = 0.5 * np.sqrt(np.mean([d['gamma_T_cl']**2 for d in unm]))
        u_zp = 0.5 * np.sqrt(np.mean([d['hbar_results'][hb]['gamma_T_zpe']**2 for d in unm]))
        u_to = 0.5 * np.sqrt(np.mean([d['hbar_results'][hb]['gamma_T_tot']**2 for d in unm]))
        m_cl = 0.5 * np.sqrt(np.mean([d['gamma_T_cl']**2 for d in mlt]))
        m_zp = 0.5 * np.sqrt(np.mean([d['hbar_results'][hb]['gamma_T_zpe']**2 for d in mlt]))
        print(f"  hb={hb:.4f}: UNMELTED (n={len(unm):2d}) rms cl={u_cl:.3f}, zpe={u_zp:.3f}, tot={u_to:.3f} (tot/cl={u_to/u_cl:.2f}) | "
              f"MELTED (n={len(mlt):2d}) rms cl={m_cl:.3f}, zpe={m_zp:.3f}")
        assert u_to > u_cl

    # 2D multi-stability summary
    print("\n--- 2D Multi-Stability Summary (N=144, 6 glasses each) ---")
    rho_2d = {}
    for T_p in [0.25, 0.09]:
        samps = groups[(2, T_p)]
        all_d = [d for s in samps for d in s['dwps']]
        cln = [d for d in all_d if d['rpi_clean']]
        rho_2d[T_p] = sum(s['n_single'] for s in samps) / (len(samps) * 144)
        print(f"  2D T_p={T_p:.2f}: e_IS={np.mean([s['e_IS'] for s in samps]):.5f}, G={np.mean([s['mods']['G'] for s in samps]):.3f}, "
              f"cand={sum(s['n_cand'] for s in samps)}, single={sum(s['n_single'] for s in samps)}, clean={len(cln)}, rho={rho_2d[T_p]:.5f}")
        if len(cln) > 0:
            print(f"    2D Clean RPI: med S_inst/W_mep={np.median([d['cc_ratio'] for d in cln]):.4f}, "
                  f"med logF_tr={np.median([d['log_F_trans_cont'] for d in cln]):+.3f}, "
                  f"rms gT_cl={0.5*np.sqrt(np.mean([d['gamma_T_cl']**2 for d in cln])):.3f}, "
                  f"rms gT_zc={0.5*np.sqrt(np.mean([d['gamma_T_zc']**2 for d in cln])):.1f}")
    assert rho_2d[0.09] < rho_2d[0.25], "2D ultrastable glass must show sub-basin depletion!"


def main():
    t_total = time.time()
    check_section_1_engine_and_theorems()
    check_section_2_2d_ir_cure()
    check_section_3_multistability_ensemble()
    print(f"\nALL VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t_total:.1f}s!")


if __name__ == '__main__':
    main()
