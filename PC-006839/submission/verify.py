#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-6839 (PC-006839):
"Direct atomistic determination of oblate-spheroidal shear transformation zone
parameters and row disregistry" (posed from Linda & Padmanabhan 2026, arXiv:2606.29061v2).

Dependencies: Python 3 standard library + numpy + scipy ONLY (NO numba, NO network,
NO external files). Runs end-to-end from scratch in ~1.5-2.5 minutes.
Companion script verify_large_cells.py reproduces all larger-cell (8x5x3, 8x10x3,
6x10x3) and pristine zero-defect Sigma11(332) (6x5x4) shear & CI-NEB cross-checks.

Potential: Official Mishin et al. (2001) Cu EAM1 (Phys. Rev. B 63, 224106; NIST IPR
Cu01.eam.alloy / OpenKIM MO_346334655118_006), embedded verbatim as 250-knot uniform
cubic splines for F(rho), rho(r), and phi(r).

Verification suites executed from scratch:
  Suite 1: Mishin (2001) Cu EAM1 bulk cohesive/elastic benchmarks, FD gradient check,
           {111} GSFE curve, and isotropic Eshelby oblate-spheroid factors of 2606.29061.
  Suite 2: Four Cu symmetric tilt GB ground-state energies vs OpenKIM MO_346334655118_006
           (Sigma11(113), Sigma11(332), Sigma9(221), Sigma5(310)).
  Suite 3: Athermal quasistatic shear (sigma_zz = 0, L-BFGS-B) of emitting Cu
           Sigma9(221)[1-10] (6x5x2, N=2159) through precursor sliding (EV1-EV2) and
           pure-edge [11-2] Shockley partial emission (EV3-EV4), plus fine-step
           (dg=0.0005) precursor check and pristine zero-defect Sigma9(221) (N=2160);
           P2 localization audit (a_x / a_unif and circular resultant R) and P3 threshold.
  Suite 4: Converged fixed-cell CI-NEB pathways (9 images) across multiple stresses for
           EV1 (pure-GB sliding) and EV3 (Shockley partial emission), normal-stress
           thermodynamic dilatation volume dV_dil^dagger, Eshelby eigenstrains (gamma_0, eps_0),
           power-law barrier fits, and bin-integrated single-edge (one-lobe) P1 audit
           reporting fitted widths against bin size dx and testing fixed W = W_canon, a_x.
  Suite 5: 2x y-doubled (Ly = 25.56 A = 4W, N = 4318) straight-line and 3D-bowed loop
           CI-NEB test proving quasi-2D ribbon scaling (dE_2y / dE_1y = 2.00) rather than
           a 3D equiaxed oblate spheroid (W, W, W/2).
"""

import os

# Prevent BLAS/OpenMP thread oversubscription inside ProcessPoolExecutor workers
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import base64
import math
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import curve_fit, minimize, minimize_scalar
from scipy.spatial import cKDTree
from scipy.special import erf

# =============================================================================
# Physical constants & Cu FCC benchmarks
# =============================================================================
A0 = 3.615
EC_BULK = -3.5400000
OMEGA0 = A0 ** 3 / 4.0                  # 11.810409 A^3/atom
BFULL = A0 / math.sqrt(2.0)             # 2.556191 A (full a/2<110>)
BP = A0 / math.sqrt(6.0)                # 1.475818 A (Shockley partial a/6<112>)
B3 = BFULL ** 3                         # 16.702418 A^3
W_CANON = 2.5 * BFULL                   # 6.390478 A (canonical OSTZ radius W = 2.5 b)
EV_A3_TO_GPA = 160.2176634
EV_A2_TO_MJ_M2 = 16021.76634
G2H = math.sqrt(2.0 * math.log(2.0))    # Gaussian sigma -> HWHM factor (~1.17741)

# =============================================================================
# Embedded Mishin et al. (2001) Cu EAM1 potential (k_F=250, k_r=250 uniform knots)
# Extracted verbatim from NIST IPR Cu01.eam.alloy (rcut = 5.506786 A,
# r_min = 1.2 A, rho_max = 3.0). Zlib-compressed little-endian float64 array
# of length 750 = [F(rho_k) (250), rho(r_k) (250), phi(r_k) (250)].
# =============================================================================
MISHIN_CU_K250U_B64 = (
    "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"
    "dZtznt+njt8SdC3tkaf+/33+P6+zwko="
)


def detect_max_workers(cap=10):
    """Respect Linux cgroup CPU quota (if present) and cap worker processes."""
    n = os.cpu_count() or 4
    try:
        if os.path.exists("/sys/fs/cgroup/cpu.max"):
            with open("/sys/fs/cgroup/cpu.max", "r", encoding="utf-8") as fh:
                parts = fh.read().strip().split()
            if parts[0] != "max":
                n = min(n, max(1, int(float(parts[0]) / float(parts[1]))))
    except Exception:
        pass
    return max(1, min(n, cap))


def _spline_to_uniform_ppoly(cs, x0, x1, n_seg):
    xs = np.linspace(x0, x1, n_seg + 1)
    dx = (x1 - x0) / n_seg
    y = cs(xs)
    d1 = cs(xs, 1) * dx
    c0 = y[:-1]
    c1 = d1[:-1]
    dy = y[1:] - y[:-1]
    c2 = 3.0 * dy - 2.0 * d1[:-1] - d1[1:]
    c3 = -2.0 * dy + d1[:-1] + d1[1:]
    return x0, dx, 1.0 / dx, n_seg, c0, c1, c2, c3


class MishinCuEAM:
    """Pure-NumPy + SciPy Mishin et al. (2001) Cu EAM1 evaluator with Verlet neighbor list."""

    def __init__(self, n_seg=2500, _shared_tables=None):
        if _shared_tables is not None:
            for k, v in _shared_tables.items():
                setattr(self, k, v)
        else:
            raw = np.frombuffer(zlib.decompress(base64.b64decode(MISHIN_CU_K250U_B64)), dtype="<f8")
            k_f = k_r = 250
            F_k = raw[:k_f]
            rho_k = raw[k_f:k_f + k_r]
            phi_k = raw[k_f + k_r:k_f + 2 * k_r]
            r_min, rcut, rho_max = 1.2, 5.506786, 3.0
            rho_knots = np.linspace(0.0, rho_max, k_f)
            r_knots = np.linspace(r_min, rcut, k_r)
            cs_F = CubicSpline(rho_knots, F_k)
            cs_rho = CubicSpline(r_knots, rho_k, bc_type=((2, 0.0), (1, 0.0)))
            cs_phi = CubicSpline(r_knots, phi_k, bc_type=((2, 0.0), (1, 0.0)))

            self.rcut = float(rcut)
            self.rcut2 = self.rcut ** 2
            self.f0, self.df, self.inv_df, self.nf_seg, self.fc0, self.fc1, self.fc2, self.fc3 = (
                _spline_to_uniform_ppoly(cs_F, 0.0, rho_max, n_seg)
            )
            self.r0, self.dr, self.inv_dr, self.nr_seg, self.rc0, self.rc1, self.rc2, self.rc3 = (
                _spline_to_uniform_ppoly(cs_rho, r_min, rcut, n_seg)
            )
            _, _, _, _, self.pc0, self.pc1, self.pc2, self.pc3 = (
                _spline_to_uniform_ppoly(cs_phi, r_min, rcut, n_seg)
            )
        self._nl_pos = None
        self._nl_box = None
        self._pairs_i = None
        self._pairs_j = None
        self._skin = 0.9

    def clone_nl(self):
        keys = [
            "rcut", "rcut2", "f0", "df", "inv_df", "nf_seg", "fc0", "fc1", "fc2", "fc3",
            "r0", "dr", "inv_dr", "nr_seg", "rc0", "rc1", "rc2", "rc3", "pc0", "pc1", "pc2", "pc3",
        ]
        return MishinCuEAM(_shared_tables={k: getattr(self, k) for k in keys})

    def build_neighbor_list(self, pos, Lx, Ly, skin=0.9):
        p = pos.copy()
        p[:, 0] = np.mod(p[:, 0], Lx)
        p[p[:, 0] >= Lx, 0] = 0.0
        p[:, 1] = np.mod(p[:, 1], Ly)
        p[p[:, 1] >= Ly, 1] = 0.0
        p[:, 2] -= p[:, 2].min() - 10.0
        Lz_big = max(float(p[:, 2].max()) + 20.0, 200.0)
        tree = cKDTree(p, boxsize=[Lx, Ly, Lz_big])
        pairs = tree.query_pairs(r=self.rcut + skin, output_type="ndarray")
        if len(pairs) == 0:
            self._pairs_i = np.empty(0, dtype=np.intp)
            self._pairs_j = np.empty(0, dtype=np.intp)
        else:
            self._pairs_i = pairs[:, 0].astype(np.intp)
            self._pairs_j = pairs[:, 1].astype(np.intp)
        self._nl_pos = pos.copy()
        self._nl_box = (Lx, Ly)
        self._skin = skin

    def _ensure_nl(self, pos, Lx, Ly, skin=0.9):
        if self._nl_pos is None or self._nl_box != (Lx, Ly) or len(self._nl_pos) != len(pos):
            self.build_neighbor_list(pos, Lx, Ly, skin=skin)
            return
        d = pos - self._nl_pos
        d[:, 0] -= Lx * np.round(d[:, 0] / Lx)
        d[:, 1] -= Ly * np.round(d[:, 1] / Ly)
        if float(np.max(np.einsum("ij,ij->i", d, d))) > (0.45 * self._skin) ** 2:
            self.build_neighbor_list(pos, Lx, Ly, skin=skin)

    def energy_forces(self, pos, Lx, Ly, need_extras=False, skin=0.9):
        self._ensure_nl(pos, Lx, Ly, skin=skin)
        N = len(pos)
        pi, pj = self._pairs_i, self._pairs_j
        diff = pos[pi] - pos[pj]
        diff[:, 0] -= Lx * np.round(diff[:, 0] / Lx)
        diff[:, 1] -= Ly * np.round(diff[:, 1] / Ly)
        r2 = np.einsum("ij,ij->i", diff, diff)
        m = (r2 < self.rcut2) & (r2 > 1e-12)
        pi, pj = pi[m], pj[m]
        diff = diff[m]
        r = np.sqrt(r2[m])
        inv_r = 1.0 / r

        u = (r - self.r0) * self.inv_dr
        idx = np.clip(u.astype(np.intp), 0, self.nr_seg - 1)
        t = np.clip(u - idx, 0.0, 1.0)
        rc0, rc1, rc2, rc3 = self.rc0[idx], self.rc1[idx], self.rc2[idx], self.rc3[idx]
        pc0, pc1, pc2, pc3 = self.pc0[idx], self.pc1[idx], self.pc2[idx], self.pc3[idx]

        rho_v = ((rc3 * t + rc2) * t + rc1) * t + rc0
        drho_v = ((3.0 * rc3 * t + 2.0 * rc2) * t + rc1) * self.inv_dr
        phi_v = ((pc3 * t + pc2) * t + pc1) * t + pc0
        dphi_v = ((3.0 * pc3 * t + 2.0 * pc2) * t + pc1) * self.inv_dr

        if np.any(u < 0.0):
            low_r = u < 0.0
            dr_neg = r[low_r] - self.r0
            sr = self.rc1[0] * self.inv_dr
            rv_low = self.rc0[0] + sr * dr_neg
            rho_v[low_r] = np.maximum(rv_low, 0.0)
            drho_v[low_r] = np.where(rv_low > 0.0, sr, 0.0)
            sp = self.pc1[0] * self.inv_dr
            phi_v[low_r] = self.pc0[0] + sp * dr_neg + 50.0 * dr_neg * dr_neg
            dphi_v[low_r] = sp + 100.0 * dr_neg

        rho_i = np.bincount(pi, weights=rho_v, minlength=N) + np.bincount(pj, weights=rho_v, minlength=N)
        uf = (rho_i - self.f0) * self.inv_df
        idxf = np.clip(uf.astype(np.intp), 0, self.nf_seg - 1)
        tf = np.clip(uf - idxf, 0.0, 1.0)
        fc0, fc1, fc2, fc3 = self.fc0[idxf], self.fc1[idxf], self.fc2[idxf], self.fc3[idxf]
        F_i = ((fc3 * tf + fc2) * tf + fc1) * tf + fc0
        dF_i = ((3.0 * fc3 * tf + 2.0 * fc2) * tf + fc1) * self.inv_df

        if np.any(uf < 0.0):
            low_f = uf < 0.0
            df0 = self.fc1[0] * self.inv_df
            F_i[low_f] = self.fc0[0] + df0 * (rho_i[low_f] - self.f0)
            dF_i[low_f] = df0
        if np.any(uf >= self.nf_seg):
            hi_f = uf >= self.nf_seg
            j = self.nf_seg - 1
            f_end = self.fc3[j] + self.fc2[j] + self.fc1[j] + self.fc0[j]
            df_end = (3.0 * self.fc3[j] + 2.0 * self.fc2[j] + self.fc1[j]) * self.inv_df
            F_i[hi_f] = f_end + df_end * (rho_i[hi_f] - (self.f0 + self.nf_seg / self.inv_df))
            dF_i[hi_f] = df_end

        E_tot = float(np.sum(F_i) + np.sum(phi_v))
        f_mag = -(dphi_v + (dF_i[pi] + dF_i[pj]) * drho_v) * inv_r

        forces = np.empty((N, 3), dtype=np.float64)
        for c in range(3):
            fc = diff[:, c] * f_mag
            forces[:, c] = np.bincount(pi, weights=fc, minlength=N) - np.bincount(pj, weights=fc, minlength=N)

        if not need_extras:
            return E_tot, forces, None, None
        e_pair_atom = 0.5 * (
            np.bincount(pi, weights=phi_v, minlength=N) + np.bincount(pj, weights=phi_v, minlength=N)
        )
        return E_tot, forces, F_i + e_pair_atom, None


def lbfgs_minimize(eam, pos0, Lx, Ly, fixed_mask, rigid_top_mask,
                   allow_top_z=True, gtol=4e-4, maxiter=600):
    """Quasi-Newton L-BFGS-B energy minimizer with optional rigid-top z relaxation (sigma_zz=0)."""
    free_mask = (~fixed_mask) & (~rigid_top_mask)
    idx_free = np.where(free_mask)[0]
    n_free = len(idx_free)
    pos_work = pos0.copy()
    z_top0 = pos0[rigid_top_mask, 2].copy()
    x0 = pos0[idx_free].ravel()
    if allow_top_z:
        x0 = np.concatenate([x0, [0.0]])
    nfev = [0]

    def fun_grad(x):
        nfev[0] += 1
        pos_work[idx_free] = x[:3 * n_free].reshape(n_free, 3)
        if allow_top_z:
            pos_work[rigid_top_mask, 2] = z_top0 + x[-1]
        E, F, _, _ = eam.energy_forces(pos_work, Lx, Ly, need_extras=False)
        g_free = -F[idx_free].ravel()
        if allow_top_z:
            g_z = -float(np.sum(F[rigid_top_mask, 2]))
            return E, np.concatenate([g_free, [g_z]])
        return E, g_free

    res = minimize(
        fun_grad, x0, method="L-BFGS-B", jac=True,
        options={"gtol": gtol, "ftol": 0.0, "maxiter": maxiter, "maxcor": 20},
    )
    pos_work[idx_free] = res.x[:3 * n_free].reshape(n_free, 3)
    if allow_top_z:
        pos_work[rigid_top_mask, 2] = z_top0 + res.x[-1]
    E, F, ea, _ = eam.energy_forces(pos_work, Lx, Ly, need_extras=True)
    fmax = float(np.sqrt(np.max(np.einsum("ij,ij->i", F[idx_free], F[idx_free]))))
    return pos_work, E, F, ea, nfev[0], fmax


# =============================================================================
# Bicrystal builder & geometry helpers
# =============================================================================
def wrap_pbc_xy(pos, Lx, Ly):
    p = pos.copy()
    p[:, 0] = np.mod(p[:, 0], Lx)
    p[p[:, 0] >= Lx, 0] = 0.0
    p[:, 1] = np.mod(p[:, 1], Ly)
    p[p[:, 1] >= Ly, 1] = 0.0
    return p


def min_image_vec(d, Lx, Ly):
    out = d.copy()
    out[..., 0] -= Lx * np.round(out[..., 0] / Lx)
    out[..., 1] -= Ly * np.round(out[..., 1] / Ly)
    return out


def make_fcc_grain(x_dir, y_dir, z_dir, nx, ny, nz_low, nz_high, a0=A0):
    def min_fcc_vec(v):
        v = np.array(v, dtype=int)
        v = v // np.gcd.reduce(np.abs(v))
        if int(np.sum(np.abs(v) % 2)) == 2:
            return v * 0.5
        return v.astype(float)

    vx, vy, vz = min_fcc_vec(x_dir), min_fcc_vec(y_dir), min_fcc_vec(z_dir)
    Lx_u, Ly_u, Lz_u = np.linalg.norm(vx) * a0, np.linalg.norm(vy) * a0, np.linalg.norm(vz) * a0
    R = np.vstack([vx / np.linalg.norm(vx), vy / np.linalg.norm(vy), vz / np.linalg.norm(vz)])

    corners = np.array([[ix, iy, iz] for ix in (0, 1) for iy in (0, 1) for iz in (0, 1)])
    cub_c = corners[:, 0:1] * vx + corners[:, 1:2] * vy + corners[:, 2:3] * vz
    cmin = np.floor(cub_c.min(axis=0)).astype(int) - 1
    cmax = np.ceil(cub_c.max(axis=0)).astype(int) + 1
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])

    unit_pts = []
    eps = 1e-7
    for i in range(cmin[0], cmax[0] + 1):
        for j in range(cmin[1], cmax[1] + 1):
            for k in range(cmin[2], cmax[2] + 1):
                for b in basis:
                    p_rot = (R @ (np.array([i, j, k], dtype=float) + b)) * a0
                    fx, fy, fz = p_rot[0] / Lx_u, p_rot[1] / Ly_u, p_rot[2] / Lz_u
                    if (-eps <= fx < 1.0 - eps) and (-eps <= fy < 1.0 - eps) and (-eps <= fz < 1.0 - eps):
                        unit_pts.append(np.array([p_rot[0] % Lx_u, p_rot[1] % Ly_u, p_rot[2] % Lz_u]))
    keep = []
    for p in unit_pts:
        dup = False
        for q in keep:
            d = p - q
            d[0] -= Lx_u * np.round(d[0] / Lx_u)
            d[1] -= Ly_u * np.round(d[1] / Ly_u)
            d[2] -= Lz_u * np.round(d[2] / Lz_u)
            if np.linalg.norm(d) < 1e-3:
                dup = True
                break
        if not dup:
            keep.append(p)
    unit_pts = np.array(keep)
    all_pts = [
        unit_pts + np.array([ix * Lx_u, iy * Ly_u, iz * Lz_u])
        for ix in range(nx) for iy in range(ny) for iz in range(nz_low, nz_high)
    ]
    return np.vstack(all_pts), Lx_u, Ly_u, Lz_u


def build_stgb_slab(x1, y1, z1, nx, ny, nz_half, shift_x=0.0, shift_y=0.0, del_cutoff=1.0, a0=A0):
    pos_top, Lx_u, Ly_u, Lz_u = make_fcc_grain(x1, y1, z1, nx, ny, 0, nz_half, a0=a0)
    pos_bot = pos_top.copy()
    pos_bot[:, 2] = -pos_bot[:, 2]
    Lx, Ly = nx * Lx_u, ny * Ly_u
    pos_top[:, 0] = (pos_top[:, 0] + shift_x * Lx_u) % Lx
    pos_top[:, 1] = (pos_top[:, 1] + shift_y * Ly_u) % Ly

    keep_top = np.ones(len(pos_top), dtype=bool)
    near_t = np.where(pos_top[:, 2] < del_cutoff + 1.0)[0]
    near_b = np.where(pos_bot[:, 2] > -del_cutoff - 1.0)[0]
    for it in near_t:
        d = pos_bot[near_b] - pos_top[it]
        d[:, 0] -= Lx * np.round(d[:, 0] / Lx)
        d[:, 1] -= Ly * np.round(d[:, 1] / Ly)
        if np.any(np.linalg.norm(d, axis=1) < del_cutoff):
            keep_top[it] = False
    return np.vstack([pos_bot, pos_top[keep_top]]), Lx, Ly, Lx_u, Ly_u, Lz_u


# =============================================================================
# Atomistic structural & continuum analysis tools
# =============================================================================
def eshelby_oblate_factors(alpha, nu=1.0 / 3.0):
    """Exact isotropic Eshelby S_1313, beta_1, beta_2, S_dil for oblate spheroid (1, 1, alpha)."""
    if abs(alpha - 1.0) < 1e-10:
        S1313 = (4.0 - 5.0 * nu) / (15.0 * (1.0 - nu))
    elif alpha < 1.0:
        I1 = (2.0 * math.pi * alpha / (1.0 - alpha ** 2) ** 1.5) * (
            math.acos(alpha) - alpha * math.sqrt(1.0 - alpha ** 2)
        )
        I3 = 4.0 * math.pi - 2.0 * I1
        I13 = (I3 - I1) / (1.0 - alpha ** 2)
        S1313 = ((1.0 + alpha ** 2) * I13 + (1.0 - 2.0 * nu) * (I1 + I3)) / (16.0 * math.pi * (1.0 - nu))
    else:
        I1 = (2.0 * math.pi * alpha / (alpha ** 2 - 1.0) ** 1.5) * (
            alpha * math.sqrt(alpha ** 2 - 1.0) - math.acosh(alpha)
        )
        I3 = 4.0 * math.pi - 2.0 * I1
        I13 = (I3 - I1) / (1.0 - alpha ** 2)
        S1313 = ((1.0 + alpha ** 2) * I13 + (1.0 - 2.0 * nu) * (I1 + I3)) / (16.0 * math.pi * (1.0 - nu))
    beta1 = 1.0 - 2.0 * S1313
    beta2 = 4.0 * (1.0 + nu) / (9.0 * (1.0 - nu))
    S_dil = (1.0 + nu) / (3.0 * (1.0 - nu))
    return S1313, beta1, beta2, S_dil


def compute_cna(pos, Lx, Ly, r_cna=3.087):
    """Honeycutt-Andersen Common Neighbor Analysis: 1=FCC, 2=HCP, 0=other."""
    N = len(pos)
    p = wrap_pbc_xy(pos, Lx, Ly)
    p[:, 2] -= p[:, 2].min() - 10.0
    Lz_big = max(float(p[:, 2].max()) + 20.0, 200.0)
    tree = cKDTree(p, boxsize=[Lx, Ly, Lz_big])
    nbrs = tree.query_ball_point(p, r=r_cna)
    nset = [set(nl) - {i} for i, nl in enumerate(nbrs)]
    cna = np.zeros(N, dtype=np.int32)
    for i in range(N):
        ni = nset[i]
        if len(ni) != 12:
            continue
        n421 = n422 = 0
        ok = True
        for j in ni:
            common = list(ni & nset[j])
            if len(common) != 4:
                ok = False
                break
            nbonds = 0
            adj = {c: [] for c in common}
            for a_idx in range(4):
                ca = common[a_idx]
                for b_idx in range(a_idx + 1, 4):
                    cb = common[b_idx]
                    if cb in nset[ca]:
                        nbonds += 1
                        adj[ca].append(cb)
                        adj[cb].append(ca)
            if nbonds != 2:
                ok = False
                break
            degs = sorted(len(v) for v in adj.values())
            if degs == [1, 1, 1, 1]:
                n421 += 1
            elif degs == [0, 1, 1, 2]:
                n422 += 1
            else:
                ok = False
                break
        if ok:
            if n421 == 12:
                cna[i] = 1
            elif n421 == 6 and n422 == 6:
                cna[i] = 2
    return cna


def compute_slip_vectors(pos_ref, pos_cur, Lx, Ly, r_nn=3.087, slip_thresh=0.4):
    """Zimmerman et al. (2001) atomic slip vector."""
    N = len(pos_ref)
    p = wrap_pbc_xy(pos_ref, Lx, Ly)
    p[:, 2] -= p[:, 2].min() - 10.0
    Lz_big = max(float(p[:, 2].max()) + 20.0, 200.0)
    tree = cKDTree(p, boxsize=[Lx, Ly, Lz_big])
    nbrs = tree.query_ball_point(p, r=r_nn)
    svec = np.zeros((N, 3), dtype=np.float64)
    for i in range(N):
        nl = [j for j in nbrs[i] if j != i]
        if not nl:
            continue
        nl = np.array(nl, dtype=np.int64)
        dr0 = min_image_vec(pos_ref[nl] - pos_ref[i], Lx, Ly)
        dr1 = min_image_vec(pos_cur[nl] - pos_cur[i], Lx, Ly)
        dd = dr1 - dr0
        m = np.linalg.norm(dd, axis=1) > slip_thresh
        ns = int(np.sum(m))
        if ns > 0:
            svec[i] = -np.sum(dd[m], axis=0) / ns
    return svec


def falk_langer_strain(pos_ref, pos_cur, Lx, Ly, r_cut=3.2):
    """Falk & Langer (1998) best-fit local deformation gradient J_i, D2_min, gamma_xz, eps_vol."""
    N = len(pos_ref)
    p = wrap_pbc_xy(pos_ref, Lx, Ly)
    p[:, 2] -= p[:, 2].min() - 10.0
    Lz_big = max(float(p[:, 2].max()) + 20.0, 200.0)
    tree = cKDTree(p, boxsize=[Lx, Ly, Lz_big])
    nbrs = tree.query_ball_point(p, r=r_cut)
    D2_min = np.zeros(N)
    gamma_xz = np.zeros(N)
    eps_vol = np.zeros(N)
    for i in range(N):
        nl = [j for j in nbrs[i] if j != i]
        if len(nl) < 4:
            continue
        nl = np.array(nl, dtype=np.int64)
        dr0 = min_image_vec(pos_ref[nl] - pos_ref[i], Lx, Ly)
        dr1 = min_image_vec(pos_cur[nl] - pos_cur[i], Lx, Ly)
        Y = dr0.T @ dr0
        if np.linalg.cond(Y) > 1e8:
            continue
        J = (dr1.T @ dr0) @ np.linalg.inv(Y)
        res = dr1 - (dr0 @ J.T)
        D2_min[i] = float(np.sum(res * res))
        eps = 0.5 * (J + J.T) - np.eye(3)
        gamma_xz[i] = 2.0 * eps[0, 2]
        eps_vol[i] = float(np.trace(eps))
    return {"D2_min": D2_min, "gamma_xz": gamma_xz, "eps_vol": eps_vol}


def circular_mean_resultant(vals, weights, L):
    """Periodic circular mean and resultant length R in [0, 1] (0=uniform, 1=localized)."""
    ang = 2.0 * math.pi * vals / L
    w_sum = float(np.sum(weights))
    if w_sum <= 0.0:
        return 0.0, 0.0
    s = float(np.sum(weights * np.sin(ang)))
    c = float(np.sum(weights * np.cos(ang)))
    mean = (math.atan2(s, c) * L / (2.0 * math.pi)) % L
    R = math.hypot(s, c) / w_sum
    return mean, R


def analyze_rearranging_unit(pos_ref, pos_cur, Lx, Ly, mask_interior, nu=1.0 / 3.0, G_GPa=24.0):
    fl = falk_langer_strain(pos_ref, pos_cur, Lx, Ly)
    w = np.where(mask_interior, fl["D2_min"], 0.0)
    w_sum = float(np.sum(w))
    xc, R_x = circular_mean_resultant(pos_ref[:, 0], w, Lx)
    yc, R_y = circular_mean_resultant(pos_ref[:, 1], w, Ly)
    zc = float(np.sum(w * pos_ref[:, 2]) / w_sum)

    wg = np.where(mask_interior & (np.abs(pos_ref[:, 2]) <= 10.0), np.abs(fl["gamma_xz"]), 0.0)
    _, R_gam_x = circular_mean_resultant(pos_ref[:, 0], wg, Lx)

    rel = pos_ref - np.array([xc, yc, zc])
    rel[:, 0] -= Lx * np.round(rel[:, 0] / Lx)
    rel[:, 1] -= Ly * np.round(rel[:, 1] / Ly)
    ax = math.sqrt(5.0 * float(np.sum(w * rel[:, 0] ** 2) / w_sum))
    ay = math.sqrt(5.0 * float(np.sum(w * rel[:, 1] ** 2) / w_sum))
    az = math.sqrt(5.0 * float(np.sum(w * rel[:, 2] ** 2) / w_sum))

    d2_max = float(np.max(w))
    core_mask = mask_interior & (fl["D2_min"] >= 0.10 * d2_max)
    n_core = int(np.sum(core_mask))
    V_core = n_core * OMEGA0
    wc = w[core_mask]
    gamma_in = float(np.sum(wc * fl["gamma_xz"][core_mask]) / np.sum(wc))
    eps_vol_in = float(np.sum(wc * fl["eps_vol"][core_mask]) / np.sum(wc))

    S13_c, b1_c, b2_c, Sdil = eshelby_oblate_factors(0.5, nu=nu)
    gamma0 = gamma_in / (2.0 * S13_c)
    eps0 = eps_vol_in / Sdil
    E_el = 0.5 * (b1_c * gamma0 ** 2 + b2_c * eps0 ** 2) * (G_GPa / EV_A3_TO_GPA) * V_core
    dil_pct = (b2_c * eps0 ** 2) / max(b1_c * gamma0 ** 2 + b2_c * eps0 ** 2, 1e-30) * 100.0
    return {
        "center": (xc, yc, zc), "R_x": R_x, "R_y": R_y, "R_gam_x": R_gam_x,
        "ax_ay_az": (ax, ay, az), "alpha_xz": az / max(ax, 1e-6),
        "x_unif": ax / (math.sqrt(5.0 / 12.0) * Lx),
        "y_unif": ay / (math.sqrt(5.0 / 12.0) * Ly),
        "n_core": n_core, "V_core": V_core, "gamma_in": gamma_in, "eps_vol_in": eps_vol_in,
        "gamma0": gamma0, "eps0": eps0, "dV_FL": eps_vol_in * V_core,
        "E_el_eV": E_el, "dil_pct": dil_pct, "fl": fl,
    }


def compute_gb_disregistry(pos_ref, pos_cur, Lx, Ly, z_band=(9.0, 13.0), n_bins=24, free_mask=None):
    """Compute binned relative slip du(x) across the GB after subtracting elastic bulk shear
    fitted strictly over interior free-grain atoms (excluding rigid boundary slabs)."""
    disp = min_image_vec(pos_cur - pos_ref, Lx, Ly)
    z0, z1 = z_band
    top_m = (pos_ref[:, 2] >= z0) & (pos_ref[:, 2] <= z1)
    bot_m = (pos_ref[:, 2] <= -z0) & (pos_ref[:, 2] >= -z1)
    if free_mask is not None:
        top_m &= free_mask
        bot_m &= free_mask
    edges = np.linspace(0.0, Lx, n_bins + 1)
    xc = 0.5 * (edges[:-1] + edges[1:])
    x_ref = np.mod(pos_ref[:, 0], Lx)
    x_ref[x_ref >= Lx] = 0.0
    u_top, u_bot, z_top, z_bot = np.zeros(n_bins), np.zeros(n_bins), np.zeros(n_bins), np.zeros(n_bins)
    for b in range(n_bins):
        mt = top_m & (x_ref >= edges[b]) & (x_ref < edges[b + 1])
        mb = bot_m & (x_ref >= edges[b]) & (x_ref < edges[b + 1])
        u_top[b] = np.mean(disp[mt, 0]) if np.any(mt) else np.nan
        u_bot[b] = np.mean(disp[mb, 0]) if np.any(mb) else np.nan
        z_top[b] = np.mean(pos_ref[mt, 2]) if np.any(mt) else np.nan
        z_bot[b] = np.mean(pos_ref[mb, 2]) if np.any(mb) else np.nan
    for arr in (u_top, u_bot, z_top, z_bot):
        bad = np.isnan(arr)
        if np.any(bad):
            arr[bad] = np.interp(xc[bad], xc[~bad], arr[~bad], period=Lx)
    du = u_top - u_bot
    z_hi_cap = 16.0
    if free_mask is not None:
        z_hi_cap = min(z_hi_cap, float(pos_ref[free_mask, 2].max()) - 0.5)
    hi1 = (pos_ref[:, 2] >= 10.0) & (pos_ref[:, 2] <= z_hi_cap)
    if free_mask is not None:
        hi1 &= free_mask
    if np.sum(hi1) > 10 and np.std(pos_ref[hi1, 2]) > 0.5:
        gamma_el = float(np.polyfit(pos_ref[hi1, 2], disp[hi1, 0], 1)[0])
        du = du - gamma_el * (z_top - z_bot)
    return xc, du


def run_cineb(eam_base, pos_init, pos_final, Lx, Ly, fixed_mask, rigid_top_mask,
              n_images=9, k_spring=1.0, climb_start=60, max_steps=550,
              fmax_tol=0.008, init_path=None):
    """Climbing-Image NEB (Henkelman, Uberuaga & Jonsson 2000) with per-image neighbor lists."""
    free_mask = (~fixed_mask) & (~rigid_top_mask)
    N = len(pos_init)
    if init_path is not None:
        images = [p.copy() for p in init_path]
        n_images = len(images)
    else:
        d_tot = min_image_vec(pos_final - pos_init, Lx, Ly)
        images = [pos_init + (m / (n_images - 1)) * d_tot for m in range(n_images)]

    eam_imgs = [eam_base.clone_nl() for _ in range(n_images)]
    energies = np.zeros(n_images)
    energies[0], _, _, _ = eam_imgs[0].energy_forces(images[0], Lx, Ly, need_extras=False)
    energies[-1], _, _, _ = eam_imgs[-1].energy_forces(images[-1], Lx, Ly, need_extras=False)

    n_int = n_images - 2
    vel = np.zeros((n_int, N, 3), dtype=np.float64)
    dt, dt_max, dt_min = 0.05, 0.25, 0.005
    alpha, N_pos = 0.1, 0
    f_inc, f_dec, f_alpha, N_min = 1.1, 0.5, 0.99, 5
    raw_forces = [None] * n_images

    for step in range(max_steps):
        for m in range(1, n_images - 1):
            Em, Fm, _, _ = eam_imgs[m].energy_forces(images[m], Lx, Ly, need_extras=False)
            energies[m] = Em
            raw_forces[m] = Fm

        i_max = 1 + int(np.argmax(energies[1:-1]))
        do_climb = step >= climb_start
        neb_forces = np.zeros((n_int, N, 3), dtype=np.float64)

        for m in range(1, n_images - 1):
            tau_plus = min_image_vec(images[m + 1] - images[m], Lx, Ly)
            tau_minus = min_image_vec(images[m] - images[m - 1], Lx, Ly)
            tau_plus[~free_mask] = 0.0
            tau_minus[~free_mask] = 0.0
            dE_plus = energies[m + 1] - energies[m]
            dE_minus = energies[m] - energies[m - 1]
            if dE_plus > 0.0 and dE_minus > 0.0:
                tau = tau_plus
            elif dE_plus < 0.0 and dE_minus < 0.0:
                tau = tau_minus
            else:
                dE_max, dE_min = max(abs(dE_plus), abs(dE_minus)), min(abs(dE_plus), abs(dE_minus))
                tau = (tau_plus * dE_max + tau_minus * dE_min) if energies[m + 1] > energies[m - 1] else (tau_plus * dE_min + tau_minus * dE_max)
            tnorm = math.sqrt(float(np.sum(tau * tau)))
            if tnorm > 1e-14:
                tau = tau / tnorm

            F_true = raw_forces[m].copy()
            F_true[~free_mask] = 0.0
            F_par_dot = float(np.sum(F_true * tau))
            if do_climb and m == i_max:
                F_neb = F_true - 2.0 * F_par_dot * tau
            else:
                F_perp = F_true - F_par_dot * tau
                d_plus = math.sqrt(float(np.sum(tau_plus * tau_plus)))
                d_minus = math.sqrt(float(np.sum(tau_minus * tau_minus)))
                F_neb = F_perp + k_spring * (d_plus - d_minus) * tau
            neb_forces[m - 1] = F_neb

        fmax = float(np.sqrt(np.max(np.einsum("ijk,ijk->ij", neb_forces, neb_forces))))
        if do_climb and step >= climb_start + 30 and fmax < fmax_tol:
            break

        P = float(np.sum(neb_forces * vel))
        if P > 0.0:
            N_pos += 1
            v_norm = math.sqrt(float(np.sum(vel * vel)))
            f_norm = math.sqrt(float(np.sum(neb_forces * neb_forces)))
            if f_norm > 0.0:
                vel = (1.0 - alpha) * vel + alpha * (v_norm / f_norm) * neb_forces
            if N_pos > N_min:
                dt = min(dt * f_inc, dt_max)
                alpha *= f_alpha
        else:
            N_pos = 0
            vel[:] = 0.0
            dt = max(dt * f_dec, dt_min)
            alpha = 0.1

        vel += dt * neb_forces
        disp = dt * vel
        dmax = float(np.sqrt(np.max(np.einsum("ijk,ijk->ij", disp, disp))))
        if dmax > 0.08:
            disp *= 0.08 / dmax
        for m in range(1, n_images - 1):
            images[m][free_mask] += disp[m - 1][free_mask]

    i_s = int(np.argmax(energies))
    return {
        "images": images, "energies": energies, "i_saddle": i_s,
        "barrier_fwd_eV": float(energies[i_s] - energies[0]),
        "barrier_rev_eV": float(energies[i_s] - energies[-1]),
        "steps": step + 1, "fmax": fmax,
    }


def _shift_cell_shear(pos, bot, top, H_free, delta_u_x, delta_u_z=0.0):
    p = pos.copy()
    free = (~bot) & (~top)
    z_bt = float(pos[bot, 2].max())
    frac = np.clip((pos[:, 2] - z_bt) / H_free, 0.0, 1.0)
    p[free, 0] += delta_u_x * frac[free]
    p[top, 0] += delta_u_x
    if delta_u_z != 0.0:
        p[free, 2] += delta_u_z * frac[free]
        p[top, 2] += delta_u_z
    return p


# =============================================================================
# Parallel worker entry points
# =============================================================================
def _worker_stgb_benchmark(cfg):
    name, x1, y1, z1, sx, sy, dcut, okim_ref = cfg
    eam = MishinCuEAM()
    slab_thick = 12.0
    _, Lx_u, Ly_u, Lz_u = make_fcc_grain(x1, y1, z1, 1, 1, 0, 1)
    nx = max(1, int(math.ceil(11.5 / Lx_u)))
    ny = max(1, int(math.ceil(11.5 / Ly_u)))
    nz_h = max(3, int(math.ceil((slab_thick + 14.0) / Lz_u)))
    pos, Lx, Ly, _, _, _ = build_stgb_slab(x1, y1, z1, nx, ny, nz_h, shift_x=sx, shift_y=sy, del_cutoff=dcut)
    zmin, zmax = pos[:, 2].min(), pos[:, 2].max()
    bot = pos[:, 2] < (zmin + slab_thick)
    top = pos[:, 2] > (zmax - slab_thick)
    pos_r, _, _, e_atom, nfev, fmax = lbfgs_minimize(
        eam, pos, Lx, Ly, fixed_mask=bot, rigid_top_mask=top, allow_top_z=True, gtol=5e-4, maxiter=400
    )
    interior = (pos_r[:, 2] > zmin + slab_thick + 1.0) & (pos_r[:, 2] < zmax - slab_thick - 1.0)
    gamma = float(np.sum(e_atom[interior] - EC_BULK)) / (Lx * Ly) * EV_A2_TO_MJ_M2
    return name, gamma, okim_ref, len(pos_r), fmax, nfev


def _worker_aqs_s9_6x5x2(mode="primary"):
    """Run from-scratch AQS shear (L-BFGS-B) on Cu Sigma9(221)[1-10] 6x5x2."""
    eam = MishinCuEAM()
    slab_thick = 6.2
    pos, Lx, Ly, _, _, _ = build_stgb_slab(
        [1, 1, -4], [1, -1, 0], [2, 2, 1], 6, 5, 2, shift_x=0.50, shift_y=0.50, del_cutoff=1.0
    )
    if mode != "pristine":
        d_c = np.sqrt((pos[:, 0] - 0.5 * Lx) ** 2 + (pos[:, 1] - 0.5 * Ly) ** 2 + (2.0 * pos[:, 2]) ** 2)
        pos = np.delete(pos, int(np.argmin(d_c)), axis=0)
    rng = np.random.default_rng(2026)
    zmin, zmax = pos[:, 2].min(), pos[:, 2].max()
    bot = pos[:, 2] < (zmin + slab_thick)
    top = pos[:, 2] > (zmax - slab_thick)
    free = (~bot) & (~top)
    pos[free] += rng.normal(0.0, 2e-4, (int(np.sum(free)), 3))

    pos, _, _, ea0, _, _ = lbfgs_minimize(eam, pos, Lx, Ly, bot, top, allow_top_z=True, gtol=2e-4)
    inter = (pos[:, 2] > zmin + slab_thick + 0.5) & (pos[:, 2] < zmax - slab_thick - 0.5)
    gamma_gb = float(np.sum(ea0[inter] - EC_BULK)) / (Lx * Ly) * EV_A2_TO_MJ_M2
    H_free = float(pos[top, 2].min() - pos[bot, 2].max())

    pos_ref = pos.copy()
    pos_prev = pos.copy()
    tau_prev = 0.0
    gam_prev = 0.0
    if mode == "primary":
        sched = [round(0.0425 + 0.0025 * k, 4) for k in range(26)]
        drop_thresh = -0.05
    elif mode == "fine":
        sched = [0.0425] + [round(0.0430 + 0.0005 * k, 5) for k in range(25)]
        drop_thresh = -0.02
    else:  # pristine
        sched = [0.0300] + [round(0.0350 + 0.0025 * k, 4) for k in range(15)]
        drop_thresh = -0.05

    events = {}
    ev_count = 0
    for gam in sched:
        dg = gam - gam_prev
        z_bt = float(pos[bot, 2].max())
        frac = np.clip((pos[:, 2] - z_bt) / H_free, 0.0, 1.0)
        pos[free, 0] += dg * H_free * frac[free]
        pos[top, 0] += dg * H_free
        pos, _, F, _, _, _ = lbfgs_minimize(eam, pos, Lx, Ly, bot, top, allow_top_z=True, gtol=5e-4)
        tau = -float(np.sum(F[top, 0])) / (Lx * Ly) * EV_A3_TO_GPA
        if tau - tau_prev < drop_thresh:
            ev_count += 1
            events[ev_count] = {
                "gamma": gam, "dg_step": dg, "tau_pre": tau_prev, "tau_post": tau,
                "pre": pos_prev.copy(), "post": pos.copy(),
            }
        tau_prev = tau
        pos_prev = pos.copy()
        gam_prev = gam

    return {
        "mode": mode, "Lx": Lx, "Ly": Ly, "H_free": H_free, "gamma_gb": gamma_gb,
        "bot": bot, "top": top, "inter": inter, "pos_ref": pos_ref, "events": events,
    }


def _worker_cineb_job(job):
    tag, ev_num, back_dg, eps_zz, double_y, bowed, aqs = job
    eam = MishinCuEAM()
    Lx, Ly, H_free = aqs["Lx"], aqs["Ly"], aqs["H_free"]
    sign = aqs.get("sign", 1.0)
    bot, top, inter = aqs["bot"].copy(), aqs["top"].copy(), aqs["inter"].copy()
    ev = aqs["events"][ev_num]
    dgamma = abs(ev["dg_step"])
    p_pre = ev["pre"].copy()
    p_post = ev["post"].copy()

    p_i0 = _shift_cell_shear(p_pre, bot, top, H_free, (-sign * back_dg) * H_free)
    p_i, _, _, _, _, _ = lbfgs_minimize(eam, p_i0, Lx, Ly, bot, top, allow_top_z=True, gtol=2e-4)
    if eps_zz != 0.0:
        p_i = _shift_cell_shear(p_i, bot, top, H_free, 0.0, delta_u_z=eps_zz * H_free)
        p_i, _, _, _, _, _ = lbfgs_minimize(eam, p_i, Lx, Ly, bot, top, allow_top_z=False, gtol=2e-4)

    p_f0 = _shift_cell_shear(p_post, bot, top, H_free, (-sign * (dgamma + back_dg)) * H_free)
    dz_align = float(p_i[top, 2].mean() - p_f0[top, 2].mean())
    p_f0 = _shift_cell_shear(p_f0, bot, top, H_free, 0.0, delta_u_z=dz_align)
    p_f0[top] = p_i[top]
    p_f0[bot] = p_i[bot]
    p_f, _, _, _, _, _ = lbfgs_minimize(eam, p_f0, Lx, Ly, bot, top, allow_top_z=False, gtol=2e-4)

    if double_y:
        def tile2(a):
            b = a.copy()
            b[:, 1] += Ly
            return np.vstack([a, b])
        p_i, p_f = tile2(p_i), tile2(p_f)
        bot = np.concatenate([bot, bot])
        top = np.concatenate([top, top])
        inter = np.concatenate([inter, inter])
        Ly *= 2.0

    free = (~bot) & (~top)
    _, F_i, _, _ = eam.energy_forces(p_i, Lx, Ly, need_extras=False)
    tau_i = -sign * float(np.sum(F_i[top, 0])) / (Lx * Ly) * EV_A3_TO_GPA
    sig_zz = -float(np.sum(F_i[top, 2])) / (Lx * Ly) * EV_A3_TO_GPA

    n_images = 9
    init_path = None
    if bowed:
        d_tot = min_image_vec(p_f - p_i, Lx, Ly)
        y_rel = np.mod(p_i[:, 1], Ly) - 0.5 * Ly
        w_y = np.exp(-0.5 * (y_rel / 5.0) ** 2)
        init_path = []
        for m in range(n_images):
            s = m / (n_images - 1)
            s_loc = np.clip(s + 0.65 * math.sin(math.pi * s) * (w_y - 0.35), 0.0, 1.0)
            img = p_i.copy()
            img[free] = p_i[free] + s_loc[free, None] * d_tot[free]
            init_path.append(img)

    neb = run_cineb(
        eam, p_i, p_f, Lx, Ly, bot, top, n_images=n_images, k_spring=1.0,
        climb_start=120 if bowed else 60, max_steps=600,
        fmax_tol=0.002 if bowed else 0.008, init_path=init_path
    )
    i_s = neb["i_saddle"]
    p_sad = neb["images"][i_s]
    Es, Fs, _, _ = eam.energy_forces(p_sad, Lx, Ly, need_extras=False)
    ftrue = float(np.sqrt(np.max(np.einsum("ij,ij->i", Fs[free], Fs[free]))))
    tvec = min_image_vec(neb["images"][min(i_s + 1, n_images - 1)] - neb["images"][max(i_s - 1, 0)], Lx, Ly)
    tvec[~free] = 0.0
    tvec /= np.linalg.norm(tvec)
    Ep, _, _, _ = eam.energy_forces(p_sad + 1e-3 * tvec, Lx, Ly, need_extras=False)
    Em, _, _, _ = eam.energy_forces(p_sad - 1e-3 * tvec, Lx, Ly, need_extras=False)
    curv = float((Ep + Em - 2.0 * Es) / 1e-6)

    u_sad = analyze_rearranging_unit(p_i, p_sad, Lx, Ly, mask_interior=inter)
    u_fin = analyze_rearranging_unit(p_i, p_f, Lx, Ly, mask_interior=inter)

    keep_imgs = tag in ("ev3_dg0.004", "ev1_dg0.0010")
    return {
        "tag": tag, "ev": ev_num, "dg": back_dg, "ez": eps_zz, "double_y": double_y, "bowed": bowed,
        "Lx": Lx, "Ly": Ly, "tau_i": tau_i, "sig_zz": sig_zz,
        "dE_fwd": neb["barrier_fwd_eV"], "dE_rev": neb["barrier_rev_eV"],
        "ftrue": ftrue, "curv": curv, "steps": neb["steps"], "i_sad": i_s, "y_unif": u_sad["y_unif"],
        "u_sad": {k: v for k, v in u_sad.items() if k != "fl"},
        "u_fin": {k: v for k, v in u_fin.items() if k != "fl"},
        "p0": p_i if keep_imgs else None,
        "ps": p_sad if keep_imgs else None,
        "pf": p_f if keep_imgs else None,
        "inter": inter if keep_imgs else None,
    }


# =============================================================================
# Suite 1: Bulk, FD Gradient, {111} GSFE, and Eshelby Analytic Factors
# =============================================================================
def run_suite1_bulk_and_eshelby():
    print("=" * 78)
    print("SUITE 1: MISHIN (2001) Cu EAM1 BULK, GSFE & ESHELBY FACTORS")
    print("=" * 78)
    eam = MishinCuEAM()
    basis = np.array([[0, 0, 0], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]])

    def bulk_e_3d(H):
        pos0 = basis @ H.T
        N = len(pos0)
        e_pair_i = np.zeros(N)
        rho_i = np.zeros(N)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    shift = H @ np.array([dx, dy, dz], dtype=float)
                    diff = pos0[:, None, :] - (pos0[None, :, :] + shift[None, None, :])
                    r2 = np.sum(diff * diff, axis=-1)
                    m = (r2 < eam.rcut2) & (r2 > 1e-12)
                    ii, jj = np.where(m)
                    if len(ii) == 0:
                        continue
                    r = np.sqrt(r2[ii, jj])
                    u = (r - eam.r0) * eam.inv_dr
                    idx = np.clip(u.astype(np.intp), 0, eam.nr_seg - 1)
                    t = np.clip(u - idx, 0.0, 1.0)
                    rv = ((eam.rc3[idx] * t + eam.rc2[idx]) * t + eam.rc1[idx]) * t + eam.rc0[idx]
                    pv = ((eam.pc3[idx] * t + eam.pc2[idx]) * t + eam.pc1[idx]) * t + eam.pc0[idx]
                    rho_i += np.bincount(ii, weights=rv, minlength=N)
                    e_pair_i += 0.5 * np.bincount(ii, weights=pv, minlength=N)
        uf = (rho_i - eam.f0) * eam.inv_df
        idxf = np.clip(uf.astype(np.intp), 0, eam.nf_seg - 1)
        tf = np.clip(uf - idxf, 0.0, 1.0)
        Fi = ((eam.fc3[idxf] * tf + eam.fc2[idxf]) * tf + eam.fc1[idxf]) * tf + eam.fc0[idxf]
        return float(np.mean(Fi + e_pair_i))

    res_a = minimize_scalar(lambda a: bulk_e_3d(np.eye(3) * a), bounds=(3.55, 3.68), method="bounded", options={"xatol": 1e-8})
    a0_fit, Ec_fit = float(res_a.x), float(res_a.fun)

    eps = 5e-4
    H0 = np.eye(3) * a0_fit
    e0 = bulk_e_3d(H0)
    B_gpa = ((bulk_e_3d(H0 * (1.0 + eps)) + bulk_e_3d(H0 * (1.0 - eps)) - 2.0 * e0) / (9.0 * eps ** 2)) / OMEGA0 * EV_A3_TO_GPA
    F_tet = lambda s: np.diag([1.0 + s, 1.0 - s, 1.0 / (1.0 - s * s)])
    Cprime = ((bulk_e_3d(F_tet(eps) @ H0) + bulk_e_3d(F_tet(-eps) @ H0) - 2.0 * e0) / (4.0 * eps ** 2)) / OMEGA0 * EV_A3_TO_GPA
    F_sh = lambda s: np.array([[1.0, 0.5 * s, 0.0], [0.5 * s, 1.0, 0.0], [0.0, 0.0, 1.0 / (1.0 - 0.25 * s * s)]])
    C44 = ((bulk_e_3d(F_sh(eps) @ H0) + bulk_e_3d(F_sh(-eps) @ H0) - 2.0 * e0) / (eps ** 2)) / OMEGA0 * EV_A3_TO_GPA
    C11 = B_gpa + (4.0 / 3.0) * Cprime
    C12 = B_gpa - (2.0 / 3.0) * Cprime

    rng = np.random.default_rng(42)
    pts_fd = np.vstack([basis + np.array([ix, iy, iz]) for ix in range(4) for iy in range(4) for iz in range(6)]) * A0
    pts_fd += rng.normal(0.0, 0.06, pts_fd.shape)
    _, F_an, _, _ = eam.energy_forces(pts_fd, 4 * A0, 4 * A0, need_extras=False)
    max_fd_err = 0.0
    h = 1e-6
    for i in range(0, 30, 5):
        for c in range(3):
            pts_fd[i, c] += h
            Ep, _, _, _ = eam.energy_forces(pts_fd, 4 * A0, 4 * A0, need_extras=False)
            pts_fd[i, c] -= 2.0 * h
            Em, _, _, _ = eam.energy_forces(pts_fd, 4 * A0, 4 * A0, need_extras=False)
            pts_fd[i, c] += h
            max_fd_err = max(max_fd_err, abs(-(Ep - Em) / (2.0 * h) - F_an[i, c]))

    pos_sf, Lx_u, Ly_u, _ = make_fcc_grain([1, 1, -2], [-1, 1, 0], [1, 1, 1], 2, 3, 0, 8, a0=A0)
    Lx_sf, Ly_sf = 2 * Lx_u, 3 * Ly_u
    zv = np.unique(np.round(pos_sf[:, 2], 4))
    top_sf = pos_sf[:, 2] > 0.5 * (zv[11] + zv[12])

    def gsfe_at(dx, dy):
        p = pos_sf.copy()
        p[top_sf, 0] += dx
        p[top_sf, 1] += dy
        def fg(z):
            p[:, 2] = z
            E, F, _, _ = eam.energy_forces(p, Lx_sf, Ly_sf, need_extras=False)
            return E, -F[:, 2]
        res = minimize(fg, p[:, 2].copy(), method="L-BFGS-B", jac=True, options={"gtol": 1e-6, "ftol": 0.0})
        return float(res.fun)

    E_sf0 = gsfe_at(0.0, 0.0)
    A_sf = Lx_sf * Ly_sf
    gamma_isf = (gsfe_at(BP, 0.0) - E_sf0) / A_sf * EV_A2_TO_MJ_M2
    res_usfp = minimize_scalar(lambda f: -gsfe_at(f * BP, 0.0), bounds=(0.45, 0.65), method="bounded", options={"xatol": 1e-3})
    gamma_usf_p = (-res_usfp.fun - E_sf0) / A_sf * EV_A2_TO_MJ_M2
    gamma_usf_f = (gsfe_at(0.0, 0.5 * BFULL) - E_sf0) / A_sf * EV_A2_TO_MJ_M2

    S1313, beta1, beta2, Sdil = eshelby_oblate_factors(0.5, nu=1.0 / 3.0)
    V0_075 = (2.0 * math.pi / 3.0) * (7.5 ** 3)
    E_el_2606 = 0.5 * (beta1 * 0.10 ** 2 + beta2 * 0.05 ** 2) * (22.0 / EV_A3_TO_GPA) * V0_075
    dil_2606 = (beta2 * 0.05 ** 2) / (beta1 * 0.10 ** 2 + beta2 * 0.05 ** 2) * 100.0
    V0_canon = (2.0 * math.pi / 3.0) * (W_CANON ** 3)
    E_el_canon = 0.5 * (beta1 * 0.10 ** 2 + beta2 * 0.05 ** 2) * (24.0 / EV_A3_TO_GPA) * V0_canon

    print(f"  a0 = {a0_fit:.6f} A (ref 3.615000), Ec = {Ec_fit:.6f} eV/atom (ref -3.540000)")
    print(f"  C11 = {C11:.3f}, C12 = {C12:.3f}, C44 = {C44:.3f}, B = {B_gpa:.3f} GPa (OpenKIM: 169.93, 122.65, 76.20, 138.41)")
    print(f"  Analytic vs FD force max error: {max_fd_err:.3e} eV/A")
    print(f"  {{111}} GSFE (sigma_zz=0): gamma_ISF = {gamma_isf:.3f}, gamma_USF[11-2] = {gamma_usf_p:.3f}, gamma_USF[-110] = {gamma_usf_f:.3f} mJ/m^2")
    print(f"  Eshelby (alpha=0.5, nu=1/3): S1313={S1313:.8f}, beta1={beta1:.8f}, beta2={beta2:.8f}, S_dil={Sdil:.6f}")
    print(f"  2606.29061 self-energy: E_el(W=0.75nm,G=22GPa)={E_el_2606:.5f} eV (dil={dil_2606:.2f}%), "
          f"E_el(W=2.5b,G=24GPa)={E_el_canon:.4f} eV, V0={V0_canon:.2f} A^3")

    assert abs(a0_fit - 3.615) < 5e-4
    assert abs(Ec_fit - (-3.540)) < 1e-4
    assert abs(C11 - 169.93) < 0.2 and abs(C12 - 122.65) < 0.2 and abs(C44 - 76.20) < 0.2
    assert max_fd_err < 5e-6
    assert abs(gamma_isf - 44.45) < 0.2 and abs(gamma_usf_p - 161.18) < 0.3 and abs(gamma_usf_f - 467.63) < 0.5
    assert abs(S1313 - 0.27720028) < 1e-7 and abs(beta1 - 0.44559943) < 1e-7 and abs(E_el_2606 - 0.40512) < 1e-4


# =============================================================================
# Revised P1 Single-Edge (One-Lobe) Bin-Integrated Audit
# =============================================================================
def _F_atan(t, W):
    return t * np.arctan(t / W) - 0.5 * W * np.log(t * t + W * W)


def _F_erf(t, sig):
    s2 = math.sqrt(2.0) * sig
    return t * erf(t / s2) + math.sqrt(2.0 / math.pi) * sig * np.exp(-0.5 * (t / sig) ** 2)


def _bin_u_atan(x, A, W, x0, c, dx):
    return c + (A / (math.pi * dx)) * (_F_atan((x + 0.5 * dx) - x0, W) - _F_atan((x - 0.5 * dx) - x0, W))


def _bin_u_erf(x, A, sig, x0, c, dx):
    return c + (0.5 * A / dx) * (_F_erf((x + 0.5 * dx) - x0, sig) - _F_erf((x - 0.5 * dx) - x0, sig))


def _tri_rho_lor(x, A, W, x0, c, dx):
    """Exact half-bin first difference [u_bin(x+dx/2) - u_bin(x-dx/2)] / dx of bin-averaged
    arctan slip (equivalently, Lorentzian rho convolved with the width-2*dx triangular kernel)."""
    t = x - x0
    return c + (A / (math.pi * dx * dx)) * (_F_atan(t + dx, W) - 2.0 * _F_atan(t, W) + _F_atan(t - dx, W))


def _tri_rho_gau(x, A, sig, x0, c, dx):
    """Exact half-bin first difference [u_bin(x+dx/2) - u_bin(x-dx/2)] / dx of bin-averaged
    erf slip (equivalently, Gaussian rho convolved with the width-2*dx triangular kernel)."""
    t = x - x0
    return c + (0.5 * A / (dx * dx)) * (_F_erf(t + dx, sig) - 2.0 * _F_erf(t, sig) + _F_erf(t - dx, sig))


def _edge_w25_75(xs, ys, rising=True):
    """Model-independent 25%-75% transition half-width on a single monotonic edge.
    Equals exact Lorentzian HWHM W for an arctan edge, and 0.5729 * HWHM_G for an erf edge."""
    lo = float(np.percentile(ys, 20))
    hi = float(np.max(ys))
    amp = hi - lo
    if amp <= 1e-6:
        return float("nan")
    xf = np.linspace(xs[0], xs[-1], 4000)
    yf = np.interp(xf, xs, ys)
    i75 = np.where(yf <= lo + 0.75 * amp)[0]
    i25 = np.where(yf <= lo + 0.25 * amp)[0]
    if len(i75) == 0 or len(i25) == 0:
        return float("nan")
    if rising:
        return 0.5 * abs(xf[i75[-1]] - xf[i25[-1]])
    return 0.5 * abs(xf[i25[0]] - xf[i75[0]])


def run_p1_single_edge_audit(p0, ps, pf, Lx, Ly, inter, label, n_csl=6, states=("SADDLE", "FINAL")):
    """Single-edge (one-lobe) bin-integrated P1 audit without periodic zero-sum artefacts."""
    print(f"\n--- P1 SINGLE-EDGE (ONE-LOBE) BIN-INTEGRATED AUDIT: {label} (Lx={Lx:.2f} A, {n_csl} CSL) ---")
    W_LB = 0.02

    def fit_m(fn, x, y, p0g, bnds):
        popt, _ = curve_fit(fn, x, y, p0=p0g, bounds=bnds, maxfev=30000)
        pred = fn(x, *popt)
        rss = float(np.sum((y - pred) ** 2))
        tss = float(np.sum((y - np.mean(y)) ** 2))
        return 1.0 - rss / max(tss, 1e-30), popt

    saddle_records = []
    st_map = {"SADDLE": ps, "FINAL": pf}
    for st_name in states:
        p_cur = st_map[st_name]
        u = analyze_rearranging_unit(p0, p_cur, Lx, Ly, mask_interior=inter)
        fl = u["fl"]
        ax_m = u["ax_ay_az"][0]
        x0 = np.mod(p0[:, 0], Lx)
        x0[x0 >= Lx] = 0.0
        z0 = p0[:, 2]
        print(f"  [{st_name}] measured unit a_x={ax_m:.2f} A, a_z={u['ax_ay_az'][2]:.2f} A, n_core={u['n_core']} (W_canon={W_CANON:.2f} A, b={BFULL:.2f} A)")
        for mult in (2, 3, 4, 6):
            nb = n_csl * mult
            assert nb % 2 == 0
            edges = np.linspace(0.0, Lx, nb + 1)
            dx = Lx / nb
            du_gam = np.array([
                float(np.sum(fl["gamma_xz"][inter & (x0 >= edges[b]) & (x0 < edges[b + 1]) & (np.abs(z0) <= 10.0)])) * OMEGA0 / (Ly * dx)
                for b in range(nb)
            ])
            # Exact half-bin first difference of bin-averaged du_gam (= triangular-kernel convolution of rho)
            rho_h = (np.roll(du_gam, -1) - du_gam) / dx

            ip = int(np.argmax(du_gam))
            half = nb // 2
            # Symmetric periodic split around peak x=0: L covers [-Lx/2, 0], R covers [0, +Lx/2]
            xs_L = np.arange(-half, 1, dtype=float) * dx
            yu_L = du_gam[(ip + np.arange(-half, 1)) % nb]
            xs_R = np.arange(0, half + 1, dtype=float) * dx
            yu_R = du_gam[(ip + np.arange(0, half + 1)) % nb]

            xsh_L = (np.arange(-half, 0, dtype=float) + 0.5) * dx
            yrh_L = rho_h[(ip + np.arange(-half, 0)) % nb]
            xsh_R = (np.arange(0, half, dtype=float) + 0.5) * dx
            yrh_R = -rho_h[(ip + np.arange(0, half)) % nb]

            assert np.allclose(yrh_L, np.diff(yu_L) / dx, atol=1e-13)
            assert np.allclose(yrh_R, -np.diff(yu_R) / dx, atol=1e-13)
            assert np.allclose(
                _tri_rho_lor(xsh_L, 1.0, 1.5, -2.0, 0.0, dx),
                (_bin_u_atan(xsh_L + 0.5 * dx, 1.0, 1.5, -2.0, 0.0, dx) - _bin_u_atan(xsh_L - 0.5 * dx, 1.0, 1.5, -2.0, 0.0, dx)) / dx,
                atol=1e-12,
            )
            assert np.allclose(
                _tri_rho_gau(xsh_L, 1.0, 1.5, -2.0, 0.0, dx),
                (_bin_u_erf(xsh_L + 0.5 * dx, 1.0, 1.5, -2.0, 0.0, dx) - _bin_u_erf(xsh_L - 0.5 * dx, 1.0, 1.5, -2.0, 0.0, dx)) / dx,
                atol=1e-12,
            )

            A0 = max(float(np.ptp(du_gam)), 0.05)

            w25_L = _edge_w25_75(xs_L, yu_L, rising=True)
            w25_R = _edge_w25_75(xs_R, yu_R, rising=False)

            r2_La, pLa = fit_m(lambda x, A, W, x0c, c: _bin_u_atan(x, A, W, x0c, c, dx), xs_L, yu_L, [A0, 1.5, -2.0, 0.0], ([0, W_LB, -Lx / 2, -2], [10, 20, 0.0, 2]))
            r2_Le, pLe = fit_m(lambda x, A, s, x0c, c: _bin_u_erf(x, A, s, x0c, c, dx),  xs_L, yu_L, [A0, 1.5, -2.0, 0.0], ([0, W_LB, -Lx / 2, -2], [10, 20, 0.0, 2]))
            r2_Ra, pRa = fit_m(lambda x, A, W, x0c, c: _bin_u_atan(x, A, W, x0c, c, dx), xs_R, yu_R, [-A0, 1.5, 2.0, 0.0], ([-10, W_LB, 0.0, -2], [0, 20, Lx / 2, 2]))
            r2_Re, pRe = fit_m(lambda x, A, s, x0c, c: _bin_u_erf(x, A, s, x0c, c, dx),  xs_R, yu_R, [-A0, 1.5, 2.0, 0.0], ([-10, W_LB, 0.0, -2], [0, 20, Lx / 2, 2]))

            # Constrained-width P1 test on each single edge: W = W_canon (6.39 A) and W = a_x
            r2_La_W, _ = fit_m(lambda x, A, x0c, c: _bin_u_atan(x, A, W_CANON, x0c, c, dx), xs_L, yu_L, [A0, -2.0, 0.0], ([0, -Lx / 2, -2], [10, 0.0, 2]))
            r2_Ra_W, _ = fit_m(lambda x, A, x0c, c: _bin_u_atan(x, A, W_CANON, x0c, c, dx), xs_R, yu_R, [-A0, 2.0, 0.0], ([-10, 0.0, -2], [0, Lx / 2, 2]))
            r2_La_ax, _ = fit_m(lambda x, A, x0c, c: _bin_u_atan(x, A, ax_m, x0c, c, dx), xs_L, yu_L, [A0, -2.0, 0.0], ([0, -Lx / 2, -2], [10, 0.0, 2]))
            r2_Ra_ax, _ = fit_m(lambda x, A, x0c, c: _bin_u_atan(x, A, ax_m, x0c, c, dx), xs_R, yu_R, [-A0, 2.0, 0.0], ([-10, 0.0, -2], [0, Lx / 2, 2]))

            # Single-lobe fits on half-bin density rho_h using exact triangular-kernel convolution
            r2_rLl, prLl = fit_m(lambda x, A, W, x0c, c: _tri_rho_lor(x, A, W, x0c, c, dx), xsh_L, yrh_L, [A0, 1.5, -2.0, 0.0], ([0, W_LB, -Lx / 2, -1], [10, 20, 0.0, 1]))
            r2_rLg, prLg = fit_m(lambda x, A, s, x0c, c: _tri_rho_gau(x, A, s, x0c, c, dx), xsh_L, yrh_L, [A0, 1.5, -2.0, 0.0], ([0, W_LB, -Lx / 2, -1], [10, 20, 0.0, 1]))
            r2_rRl, prRl = fit_m(lambda x, A, W, x0c, c: _tri_rho_lor(x, A, W, x0c, c, dx), xsh_R, yrh_R, [A0, 1.5, 2.0, 0.0], ([0, W_LB, 0.0, -1], [10, 20, Lx / 2, 1]))
            r2_rRg, prRg = fit_m(lambda x, A, s, x0c, c: _tri_rho_gau(x, A, s, x0c, c, dx), xsh_R, yrh_R, [A0, 1.5, 2.0, 0.0], ([0, W_LB, 0.0, -1], [10, 20, Lx / 2, 1]))
            r2_rLl_W, _ = fit_m(lambda x, A, x0c, c: _tri_rho_lor(x, A, W_CANON, x0c, c, dx), xsh_L, yrh_L, [A0, -2.0, 0.0], ([0, -Lx / 2, -1], [10, 0.0, 1]))
            r2_rRl_W, _ = fit_m(lambda x, A, x0c, c: _tri_rho_lor(x, A, W_CANON, x0c, c, dx), xsh_R, yrh_R, [A0, 2.0, 0.0], ([0, 0.0, -1], [10, Lx / 2, 1]))

            def fb(w):
                return "*" if w <= W_LB + 0.005 else " "

            hLe, hRe = pLe[1] * G2H, pRe[1] * G2H
            hrLg, hrRg = prLg[1] * G2H, prRg[1] * G2H
            print(f"    nb={nb:2d} (dx={dx:.2f} A, du_max={du_gam.max():.3f} A): W_25-75 L={w25_L:.2f} A ({w25_L/dx:.2f}dx), R={w25_R:.2f} A ({w25_R/dx:.2f}dx)")
            print(f"      du L-edge : atan R2={r2_La:.4f} (W_L={pLa[1]:.2f}{fb(pLa[1])}={pLa[1]/dx:.2f}dx) | erf R2={r2_Le:.4f} (H_G={hLe:.2f}{fb(pLe[1])}={hLe/dx:.2f}dx) | fixed W=6.39 R2={r2_La_W:.4f}, W=ax R2={r2_La_ax:.4f}")
            print(f"      du R-edge : atan R2={r2_Ra:.4f} (W_L={pRa[1]:.2f}{fb(pRa[1])}={pRa[1]/dx:.2f}dx) | erf R2={r2_Re:.4f} (H_G={hRe:.2f}{fb(pRe[1])}={hRe/dx:.2f}dx) | fixed W=6.39 R2={r2_Ra_W:.4f}, W=ax R2={r2_Ra_ax:.4f}")
            print(f"      rho L-lobe: Lor  R2={r2_rLl:.4f} (W_L={prLl[1]:.2f}{fb(prLl[1])}={prLl[1]/dx:.2f}dx) | Gau R2={r2_rLg:.4f} (H_G={hrLg:.2f}{fb(prLg[1])}={hrLg/dx:.2f}dx) | fixed W=6.39 R2={r2_rLl_W:.4f}")
            print(f"      rho R-lobe: Lor  R2={r2_rRl:.4f} (W_L={prRl[1]:.2f}{fb(prRl[1])}={prRl[1]/dx:.2f}dx) | Gau R2={r2_rRg:.4f} (H_G={hrRg:.2f}{fb(prRg[1])}={hrRg/dx:.2f}dx) | fixed W=6.39 R2={r2_rRl_W:.4f}")
            if st_name == "SADDLE":
                saddle_records.append({
                    "nb": nb, "dx": dx, "w25_L": w25_L, "w25_R": w25_R,
                    "r2_La": r2_La, "r2_Le": r2_Le, "r2_Ra": r2_Ra, "r2_Re": r2_Re,
                    "W_La": pLa[1], "W_Ra": pRa[1], "H_Le": hLe, "H_Re": hRe,
                    "r2_La_W": r2_La_W, "r2_Ra_W": r2_Ra_W, "r2_La_ax": r2_La_ax, "r2_Ra_ax": r2_Ra_ax,
                    "r2_rLl": r2_rLl, "r2_rLg": r2_rLg, "r2_rRl": r2_rRl, "r2_rRg": r2_rRg,
                    "W_rLl": prLl[1], "W_rRl": prRl[1], "H_rLg": hrLg, "H_rRg": hrRg,
                    "r2_rLl_W": r2_rLl_W, "r2_rRl_W": r2_rRl_W, "ax_m": ax_m,
                })
    print("  (* denotes width parameter at lower bound 0.02 A; erf/Gau objective is flat below ~0.25*dx, so widths < dx are unresolved)")
    return saddle_records


# =============================================================================
# Main driver
# =============================================================================
def main():
    t_start = time.perf_counter()
    n_workers = detect_max_workers(cap=10)
    print(f"PC-6839 Primary Self-Contained Verification (Python {sys.version.split()[0]}, workers={n_workers}, pure NumPy+SciPy)\n")

    stgb_cfgs = [
        ("Sigma11(113)[1-10]", [3, 3, -2], [1, -1, 0], [1, 1, 3], 0.70, 0.50, 1.9, 313.72),
        ("Sigma11(332)[1-10]", [1, 1, -3], [1, -1, 0], [3, 3, 2], 0.50, 0.00, 1.0, 708.14),
        ("Sigma9(221)[1-10]",  [1, 1, -4], [1, -1, 0], [2, 2, 1], 0.50, 0.50, 1.0, 836.96),
        ("Sigma5(310)[001]",   [1, -3, 0], [0, 0, 1],  [3, 1, 0], 0.50, 0.50, 2.2, 910.65),
    ]

    run_suite1_bulk_and_eshelby()

    with ProcessPoolExecutor(max_workers=min(7, n_workers)) as ex:
        fut_aqs = ex.submit(_worker_aqs_s9_6x5x2, "primary")
        fut_fine = ex.submit(_worker_aqs_s9_6x5x2, "fine")
        fut_prist = ex.submit(_worker_aqs_s9_6x5x2, "pristine")
        futs_gb = [ex.submit(_worker_stgb_benchmark, c) for c in stgb_cfgs]

        print("\n" + "=" * 78)
        print("SUITE 2: BENCHMARK Cu STGB ENERGIES VS OPENKIM MO_346334655118_006")
        print("=" * 78)
        for fut in futs_gb:
            name, gamma, ref, nat, fmax, nfev = fut.result()
            rel_err = (gamma - ref) / ref * 100.0
            print(f"  {name:20s}: gamma_GB = {gamma:7.2f} mJ/m^2 (OpenKIM {ref:6.2f}, diff {rel_err:+.2f}%) | N={nat:4d}, nfev={nfev:3d}, fmax={fmax:.2e}")
            assert abs(rel_err) < 1.5, f"{name} gamma_GB mismatch: {gamma} vs {ref}"

        aqs = fut_aqs.result()
        aqs_fine = fut_fine.result()
        aqs_prist = fut_prist.result()

    print("\n" + "=" * 78)
    print(f"SUITE 3: AQS SHEAR & P2 LOCALIZATION / P3 THRESHOLD AUDIT (t={time.perf_counter()-t_start:.1f}s)")
    print("=" * 78)
    Lx, Ly, H_free = aqs["Lx"], aqs["Ly"], aqs["H_free"]
    inter, pos_ref = aqs["inter"], aqs["pos_ref"]
    ax_unif = math.sqrt(5.0 / 12.0) * Lx
    print(f"  Primary Cell (6x5x2): N={len(pos_ref)}, Lx={Lx:.3f} A (a_x,unif={ax_unif:.2f} A), Ly={Ly:.3f} A, H_free={H_free:.3f} A, gamma_GB={aqs['gamma_gb']:.2f} mJ/m^2")
    assert abs(aqs["gamma_gb"] - 849.3) < 1.5
    assert len(aqs["events"]) >= 4, f"Expected >=4 AQS events, got {len(aqs['events'])}"

    e112_p = np.array([10.0 / math.sqrt(108.0), 0.0, 2.0 / (3.0 * math.sqrt(6.0))])
    e112_p /= np.linalg.norm(e112_p)
    e112_m = np.array([e112_p[0], 0.0, -e112_p[2]])

    free_aqs = (~aqs["bot"]) & (~aqs["top"])
    ev_summary = {}
    for evn in sorted(aqs["events"].keys()):
        ev = aqs["events"][evn]
        p_pre, p_post = ev["pre"], ev["post"]
        cna = compute_cna(p_post, Lx, Ly)
        hcp_g = inter & (cna == 2) & (np.abs(p_post[:, 2]) > 4.0)
        n_hcp = int(np.sum(hcp_g))
        u = analyze_rearranging_unit(p_pre, p_post, Lx, Ly, mask_interior=inter)
        _, du_pre = compute_gb_disregistry(pos_ref, p_pre, Lx, Ly, z_band=(9.0, 13.0), n_bins=24, free_mask=free_aqs)
        _, du_post = compute_gb_disregistry(pos_ref, p_post, Lx, Ly, z_band=(9.0, 13.0), n_bins=24, free_mask=free_aqs)
        s_med = cos_med = edge_med = zmax_h = 0.0
        sv_txt = ""
        if n_hcp >= 10:
            sv = compute_slip_vectors(pos_ref, p_post, Lx, Ly)
            sm = np.linalg.norm(sv[hcp_g], axis=1)
            s_med = float(np.median(sm))
            cos_med = float(np.median(np.maximum(np.abs(sv[hcp_g] @ e112_p), np.abs(sv[hcp_g] @ e112_m)) / np.maximum(sm, 1e-12)))
            edge_med = float(np.median(np.sqrt(sv[hcp_g, 0] ** 2 + sv[hcp_g, 2] ** 2) / np.maximum(sm, 1e-12)))
            zmax_h = float(np.max(np.abs(p_post[hcp_g, 2])))
            sv_txt = f" | |s|={s_med:.3f} A ({s_med/BP:.3f} bp), edge={edge_med:.4f}, |cos[11-2]|={cos_med:.4f}, max|z|={zmax_h:.2f} A"
        ddu_b = du_post - du_pre
        ev_summary[evn] = dict(
            n_hcp=n_hcp, ctr_x=u["center"][0], a_x=u["ax_ay_az"][0], x_unif=u["x_unif"],
            R_x=u["R_x"], R_gam_x=u["R_gam_x"], du_pre=float(du_pre.mean()), du_post=float(du_post.mean()),
            ddu_min=float(ddu_b.min()), ddu_max=float(ddu_b.max()),
            s_med=s_med, cos_med=cos_med, edge_med=edge_med,
        )
        print(f"  EV{evn} (gam={ev['gamma']:.4f}): tau={ev['tau_pre']:.4f}->{ev['tau_post']:.4f} GPa, hcp_g={n_hcp:3d} | "
              f"a_x={u['ax_ay_az'][0]:5.2f} A ({u['x_unif']:.2f}*unif), xc={u['center'][0]:5.2f} A (R_D2={u['R_x']:.3f}, R_gam={u['R_gam_x']:.3f}) | "
              f"du_tot={du_pre.mean():+.4f}->{du_post.mean():+.4f} A ({du_pre.mean()/BP:+.3f}->{du_post.mean()/BP:+.3f} bp, bins=[{ddu_b.min():+.2f}..{ddu_b.max():+.2f}]){sv_txt}")

    assert ev_summary[1]["n_hcp"] == 0 and ev_summary[2]["n_hcp"] == 0
    assert ev_summary[3]["n_hcp"] >= 20 and ev_summary[3]["cos_med"] > 0.99 and ev_summary[3]["edge_med"] > 0.99
    assert len(ev_summary) >= 5 and ev_summary[4]["n_hcp"] >= 50 and ev_summary[5]["n_hcp"] >= 60 and 1.35 <= ev_summary[5]["s_med"] <= 1.65
    # Verify EV2 is cell-spanning (poorly defined center) -> P2 cannot be tested on EV1-EV2-EV3 as localized units
    assert ev_summary[2]["a_x"] > 25.0 and ev_summary[2]["R_x"] < 0.25, "Expected cell-spanning EV2 avalanche"
    assert ev_summary[3]["R_x"] > 0.70 and ev_summary[5]["R_x"] > 0.80, "Expected localized EV3/EV5 emission"
    assert 0.85 * BP <= ev_summary[3]["du_pre"] <= 1.15 * BP, "P3 emission threshold check failed"

    print("\n  Fine-step (dg=0.0005) precursor audit (gam=0.0430..0.0550):")
    free_fine = (~aqs_fine["bot"]) & (~aqs_fine["top"])
    max_drop_R = None
    max_drop = 0.0
    for evn in sorted(aqs_fine["events"].keys()):
        ev = aqs_fine["events"][evn]
        u = analyze_rearranging_unit(ev["pre"], ev["post"], Lx, Ly, mask_interior=inter)
        _, du_pre = compute_gb_disregistry(aqs_fine["pos_ref"], ev["pre"], Lx, Ly, z_band=(9.0, 13.0), n_bins=24, free_mask=free_fine)
        _, du_post = compute_gb_disregistry(aqs_fine["pos_ref"], ev["post"], Lx, Ly, z_band=(9.0, 13.0), n_bins=24, free_mask=free_fine)
        dtau = ev["tau_post"] - ev["tau_pre"]
        if abs(dtau) > max_drop:
            max_drop = abs(dtau)
            max_drop_R = u["R_x"]
        print(f"    fine-EV{evn} (gam={ev['gamma']:.4f}): tau={ev['tau_pre']:.4f}->{ev['tau_post']:.4f} GPa | "
              f"a_x={u['ax_ay_az'][0]:5.2f} A ({u['x_unif']:.2f}*unif), xc={u['center'][0]:5.2f} A (R_D2={u['R_x']:.3f}) | "
              f"d(du)={du_post.mean()-du_pre.mean():+.4f} A (cum={du_post.mean()/BP:.3f} bp)")
    assert len(aqs_fine["events"]) >= 5 and max_drop_R < 0.45

    print(f"\n  Pristine zero-defect Sigma9(221) 6x5x2 (N={len(aqs_prist['pos_ref'])}, gamma_GB={aqs_prist['gamma_gb']:.2f} mJ/m^2):")
    free_prist = (~aqs_prist["bot"]) & (~aqs_prist["top"])
    for evn in sorted(aqs_prist["events"].keys()):
        ev = aqs_prist["events"][evn]
        u = analyze_rearranging_unit(ev["pre"], ev["post"], aqs_prist["Lx"], aqs_prist["Ly"], mask_interior=aqs_prist["inter"])
        _, du_pre = compute_gb_disregistry(aqs_prist["pos_ref"], ev["pre"], aqs_prist["Lx"], aqs_prist["Ly"], z_band=(9.0, 13.0), n_bins=24, free_mask=free_prist)
        _, du_post = compute_gb_disregistry(aqs_prist["pos_ref"], ev["post"], aqs_prist["Lx"], aqs_prist["Ly"], z_band=(9.0, 13.0), n_bins=24, free_mask=free_prist)
        print(f"    prist-EV{evn} (gam={ev['gamma']:.4f}): tau={ev['tau_pre']:.4f}->{ev['tau_post']:.4f} GPa | "
              f"a_x={u['ax_ay_az'][0]:5.2f} A ({u['x_unif']:.2f}*unif), R_D2={u['R_x']:.4f} | du={du_pre.mean()/BP:.3f}->{du_post.mean()/BP:.3f} bp (uniform SCM)")
        assert u["R_x"] < 0.05 and u["x_unif"] > 0.95

    print("\n" + "=" * 78)
    print(f"SUITES 4 & 5: PARALLEL CI-NEB SWEEP (14 JOBS, INCLUDING 2x y-DOUBLED 3D TEST)")
    print("=" * 78)
    neb_jobs = [
        ("ev1_dg0.0005",     1, 0.0005,  0.000, False, False, aqs),
        ("ev1_dg0.0010",     1, 0.0010,  0.000, False, False, aqs),
        ("ev1_dg0.0015",     1, 0.0015,  0.000, False, False, aqs),
        ("ev3_dg0.001",      3, 0.0010,  0.000, False, False, aqs),
        ("ev3_dg0.002",      3, 0.0020,  0.000, False, False, aqs),
        ("ev3_dg0.003",      3, 0.0030,  0.000, False, False, aqs),
        ("ev3_dg0.004",      3, 0.0040,  0.000, False, False, aqs),
        ("ev3_dg0.005",      3, 0.0050,  0.000, False, False, aqs),
        ("ev3_dg0.007",      3, 0.0070,  0.000, False, False, aqs),
        ("ev3_dg0.009",      3, 0.0090,  0.000, False, False, aqs),
        ("ev3_dg0.004_ez+",  3, 0.0040, +0.001, False, False, aqs),
        ("ev3_dg0.004_ez-",  3, 0.0040, -0.001, False, False, aqs),
        ("ev3_dg0.004_2y",   3, 0.0040,  0.000, True,  False, aqs),
        ("ev3_dg0.004_2y_b", 3, 0.0040,  0.000, True,  True,  aqs),
    ]
    # Schedule the two slowest 2x y-doubled jobs first for balanced wall-clock load
    neb_exec = [neb_jobs[-1], neb_jobs[-2]] + neb_jobs[:-2]
    with ProcessPoolExecutor(max_workers=min(len(neb_jobs), n_workers)) as ex:
        neb_map = {r["tag"]: r for r in ex.map(_worker_cineb_job, neb_exec)}
    neb_res_list = [neb_map[j[0]] for j in neb_jobs]

    for r in neb_res_list:
        us = r["u_sad"]
        a_s = [round(v, 2) for v in us["ax_ay_az"]]
        print(f"  [{r['tag']:16s}] tau={r['tau_i']:.4f} sz={r['sig_zz']:+.4f} | dE_f={r['dE_fwd']:.5f} dE_r={r['dE_rev']:.5f} eV "
              f"| |F|={r['ftrue']:.4f} k={r['curv']:+.3f} (st={r['steps']:3d}) | a={a_s} y/u={r['y_unif']:.3f} "
              f"n={us['n_core']:3d} g0={us['gamma0']:.4f} e0={us['eps0']:+.4f} (dil={us['dil_pct']:4.1f}%) dV={us['dV_FL']:+.2f}")
        assert r["ftrue"] < 0.005, f"Saddle force not converged for {r['tag']}: {r['ftrue']}"
        assert r["curv"] < -0.005, f"No negative tangent curvature at saddle for {r['tag']}: curv={r['curv']}"

    ev3_tags = ["ev3_dg0.009", "ev3_dg0.007", "ev3_dg0.005", "ev3_dg0.004", "ev3_dg0.003", "ev3_dg0.002", "ev3_dg0.001"]
    ts = np.array([neb_map[t]["tau_i"] for t in ev3_tags])
    es = np.array([neb_map[t]["dE_fwd"] for t in ev3_tags])
    oi = np.argsort(ts)
    ts, es = ts[oi], es[oi]
    V_fd = -np.diff(es) / np.diff(ts) * EV_A3_TO_GPA
    p3, _ = curve_fit(lambda t, E0, tc, al: E0 * np.maximum(1.0 - t / tc, 0.0) ** al, ts, es, p0=[0.4, ts.max() + 0.05, 1.5], maxfev=10000)
    rmse3 = float(np.sqrt(np.mean((es - p3[0] * np.maximum(1.0 - ts / p3[1], 0.0) ** p3[2]) ** 2)))
    p2, _ = curve_fit(lambda t, E0, tc: E0 * np.maximum(1.0 - t / tc, 0.0) ** 1.5, ts, es, p0=[0.4, ts.max() + 0.05], maxfev=10000)
    rmse2 = float(np.sqrt(np.mean((es - p2[0] * np.maximum(1.0 - ts / p2[1], 0.0) ** 1.5) ** 2)))
    print(f"\n  EV3 barrier power-law fit: E0={p3[0]:.4f} eV, tau_c={p3[1]:.4f} GPa, alpha={p3[2]:.3f}, RMSE={rmse3*1e3:.3f} meV")
    print(f"  EV3 fixed alpha=3/2 fit : E0={p2[0]:.4f} eV, tau_c={p2[1]:.4f} GPa, RMSE={rmse2*1e3:.3f} meV")
    print(f"  EV3 local V*: {[round(float(v), 2) for v in V_fd]} A^3 = {[round(float(v/B3), 2) for v in V_fd]} b^3")
    assert 0.20 <= p3[0] <= 0.70 and 0.95 <= p3[1] <= 1.25 and 1.1 <= p3[2] <= 2.2 and rmse3 < 1.5e-3

    ev1_t = [neb_map[t]["tau_i"] for t in ("ev1_dg0.0015", "ev1_dg0.0010", "ev1_dg0.0005")]
    ev1_e = [neb_map[t]["dE_fwd"] for t in ("ev1_dg0.0015", "ev1_dg0.0010", "ev1_dg0.0005")]
    V_ev1 = -np.diff(ev1_e) / np.diff(ev1_t) * EV_A3_TO_GPA
    print(f"  EV1 pure-GB sliding V*: {[round(float(v), 2) for v in V_ev1]} A^3 = {[round(float(v/B3), 2) for v in V_ev1]} b^3")
    assert neb_map["ev1_dg0.0010"]["u_sad"]["eps0"] / neb_map["ev1_dg0.0010"]["u_sad"]["gamma0"] > 0.30
    assert abs(neb_map["ev1_dg0.0010"]["u_sad"]["eps0"]) < 0.015
    assert abs(neb_map["ev3_dg0.004"]["u_sad"]["eps0"]) < 0.010 and neb_map["ev3_dg0.004"]["u_sad"]["dil_pct"] < 2.0

    rp, r0, rm = neb_map["ev3_dg0.004_ez+"], neb_map["ev3_dg0.004"], neb_map["ev3_dg0.004_ez-"]
    rlo, rhi = neb_map["ev3_dg0.005"], neb_map["ev3_dg0.003"]
    dE_dtau = (rhi["dE_fwd"] - rlo["dE_fwd"]) / (rhi["tau_i"] - rlo["tau_i"])
    dsz = rp["sig_zz"] - rm["sig_zz"]
    dtau = rp["tau_i"] - rm["tau_i"]
    # Fixed-(Lx,Ly) uniaxial-strain hydrostatic coupling factor in Sigma9(221) frame (exact cubic Cu stiffness rotation):
    # C'_33=232.24, C'_13=107.08, C'_23=75.93 GPa => (sig_xx+sig_yy+sig_zz)/(3*sig_zz) = 0.5960 (isotropic S_dil = 2/3)
    f_uni_aniso = (1.0 + 107.08 / 232.24 + 75.93 / 232.24) / 3.0
    f_uni_iso = 2.0 / 3.0
    dV_dil_corr = -((rp["dE_fwd"] - rm["dE_fwd"]) - dE_dtau * dtau) / dsz * EV_A3_TO_GPA
    e0V0_aniso, e0V0_iso = dV_dil_corr / f_uni_aniso, dV_dil_corr / f_uni_iso
    print(f"\n  Thermodynamic dilatation volume (EV3 dg=0.004, d_sig_zz={dsz:.4f} GPa):")
    print(f"    Constrained dV_dil^dagger (tau-corrected) = {dV_dil_corr:+.2f} A^3 ({dV_dil_corr/OMEGA0:+.3f} Om0) "
          f"vs Falk-Langer dV_FL = {r0['u_sad']['dV_FL']:+.2f} A^3")
    print(f"    Unconstrained eps0*V0 (dividing by f_uni={f_uni_aniso:.4f} aniso / {f_uni_iso:.4f} iso) = "
          f"{e0V0_aniso:+.2f} / {e0V0_iso:+.2f} A^3 (vs 2606.29061 eps0*V0 = 27.3-44.2 A^3 -> {27.3/e0V0_aniso:.1f}x-{44.2/e0V0_iso:.1f}x smaller)")
    assert 0.5 <= dV_dil_corr <= 5.0, f"Unexpected thermodynamic dilatation volume: {dV_dil_corr}"

    r1, r2s, r2b = neb_map["ev3_dg0.004"], neb_map["ev3_dg0.004_2y"], neb_map["ev3_dg0.004_2y_b"]
    rat_s, rat_b = r2s["dE_fwd"] / r1["dE_fwd"], r2b["dE_fwd"] / r1["dE_fwd"]
    print(f"\n  SUITE 5 QUASI-2D RIBBON SCALING (Ly = 12.78 -> 25.56 A = 4W, N = 2159 -> 4318):")
    print(f"    1y (Ly=12.78 A):         dE = {r1['dE_fwd']:.5f} eV, a_y = {r1['u_sad']['ax_ay_az'][1]:.2f} A (y/unif={r1['y_unif']:.3f}), n_core={r1['u_sad']['n_core']}")
    print(f"    2y straight (Ly=25.56):  dE = {r2s['dE_fwd']:.5f} eV (ratio={rat_s:.4f}), a_y = {r2s['u_sad']['ax_ay_az'][1]:.2f} A (y/unif={r2s['y_unif']:.3f}), n_core={r2s['u_sad']['n_core']}")
    print(f"    2y 3D-bowed (Ly=25.56):  dE = {r2b['dE_fwd']:.5f} eV (ratio={rat_b:.4f}), a_y = {r2b['u_sad']['ax_ay_az'][1]:.2f} A (y/unif={r2b['y_unif']:.3f}), n_core={r2b['u_sad']['n_core']}")
    assert 1.99 <= rat_s <= 2.02 and 1.99 <= rat_b <= 2.02
    assert 0.98 <= r2s["y_unif"] <= 1.02 and 0.98 <= r2b["y_unif"] <= 1.02

    p1_ev3 = run_p1_single_edge_audit(r0["p0"], r0["ps"], r0["pf"], r0["Lx"], r0["Ly"], r0["inter"], f"S9_6x5x2 EV3 emission (tau={r0['tau_i']:.3f} GPa)", n_csl=6)
    r_ev1 = neb_map["ev1_dg0.0010"]
    p1_ev1 = run_p1_single_edge_audit(r_ev1["p0"], r_ev1["ps"], r_ev1["pf"], r_ev1["Lx"], r_ev1["Ly"], r_ev1["inter"], f"S9_6x5x2 EV1 pure-GB sliding (tau={r_ev1['tau_i']:.3f} GPa)", n_csl=6, states=("SADDLE",))

    # Assertions matching narrowed, resolution-aware P1 verdict:
    # 1) Single-edge atan vs erf R2 are nearly indistinguishable (shape unresolved at bin resolution)
    # 2) Single-edge half-widths are far narrower than W_canon=6.39 A and a_x^dagger, and fixed W=W_canon/a_x degrades R2 severely
    for rec in p1_ev3:
        assert abs(rec["r2_La"] - rec["r2_Le"]) < 0.02 and abs(rec["r2_Ra"] - rec["r2_Re"]) < 0.02
        assert max(rec["w25_L"], rec["w25_R"]) < 0.25 * W_CANON
        assert max(rec["W_La"], rec["W_Ra"], rec["H_Le"], rec["H_Re"]) < 0.40 * W_CANON
        assert rec["r2_La"] - rec["r2_La_W"] > 0.20 and rec["r2_Ra"] - rec["r2_Ra_W"] > 0.30
        assert rec["r2_La"] - rec["r2_La_ax"] > 0.25 and rec["r2_Ra"] - rec["r2_Ra_ax"] > 0.35

    for rec in p1_ev1:
        assert abs(rec["r2_La"] - rec["r2_Le"]) < 0.02 and abs(rec["r2_Ra"] - rec["r2_Re"]) < 0.02
        assert max(rec["w25_L"], rec["w25_R"]) < 0.25 * W_CANON
        assert rec["r2_La"] - rec["r2_La_W"] > 0.25 and rec["r2_Ra"] - rec["r2_Ra_W"] > 0.25

    dt_tot = time.perf_counter() - t_start
    print("\n" + "=" * 78)
    print(f"ALL PRIMARY VERIFICATION SUITES PASSED IN {dt_tot:.1f} s!")
    print("VERDICT ON arXiv:2606.29061 PROPOSALS:")
    print("  P1: PARTIALLY FALSIFIED (width W_edge = W falsified; Lorentzian vs Gaussian tail shape unresolved)")
    print("  P2: UNDETERMINED (0 K AQS precursor sliding is cell-spanning, R_D2=0.18; EV3/EV4 are distinct events)")
    print("  P3: PARTIALLY SUPPORTED (boundary-averaged du_tot crosses b_p before pure-edge partial emission)")
    print("=" * 78)


if __name__ == "__main__":
    main()
