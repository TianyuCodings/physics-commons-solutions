#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-001713 (PC-1713):
Spiral versus stripe free energy at low temperature in a renormalized Hubbard model.

Uses ONLY Python 3 stdlib, numpy, and scipy (no network, no external files).
Reproduces and verifies:
  1. Exact equivalence (to <1e-12) between the literal 4N x 4N real-space BdG
     Hamiltonian (Scholle et al., PRB 114, 185107 (2026), Eq. 9) and the
     SU(2)-gauge-transformed minimal-cell 4P0 x 4P0 Bloch BdG reduction for
     general coplanar magnetic + spatially modulated singlet pairing states
     (both periodic alpha=0 and anti-periodic alpha=1), plus Hellmann-Feynman
     variational gradient checks and exact half-ky symmetry.
  2. Published benchmark reproduction:
     (a) Scholle et al. (2026) Sec. III.D on exact 40x40 PBC (t'=0, n=7/8, T=0,
         Um=2.159t, Up=0.864t): pure SC and stripe+modulated-SC free energies,
         magnetization m, pairing gap Delta, and incommensurability eta=1/20.
     (b) Vilardi & Bonetti (arXiv:2511.03436) Fig. 2 Neel gap at n=1.00 and
         coexisting spiral+SC gaps at n=0.86 (p=0.14), T=0.001t.
  3. Exact finite-size PBC diagnosis of 28x28 (eta=3/28) and 40x40 (eta=4/40)
     at n=0.86, explaining the apparent spiral reemergence at T=0.02t, 0.03t
     on 40x40 (Scholle et al. Fig. 7) vs persistent stripe on 28x28 (Fig. 2).
  4. Thermodynamic-limit (TDL) free-energy comparison of planar spiral+SC vs
     collinear stripe+modulated-SC across 0.001t <= T <= 0.080t, including
     explicit L_eff = 120 -> 160 -> 240 convergence checks (to <2e-8 t).
  5. Non-collinear perturbation stability of the winning collinear stripe,
     internal-energy vs entropy decomposition at T=0.010t, and SC-to-charge
     modulation ratio.
  6. Coupling-uncertainty robustness across the full digitization box
     (Um, Up) in [2.3255, 2.3335]t x [0.9653, 0.9733]t at T=0.010t and 0.020t,
     plus identification of the distant coupling boundary where spiral wins.
"""

import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import time
import numpy as np
from scipy.optimize import root, minimize_scalar, brentq


def fermi(x, T):
    if T <= 1e-12:
        return np.where(x < 0.0, 1.0, np.where(x > 0.0, 0.0, 0.5))
    y = np.clip(x / T, -60.0, 60.0)
    return 1.0 / (np.exp(y) + 1.0)


def log1pexp_neg(x, T):
    if T <= 1e-12:
        return np.where(x < 0.0, x, 0.0)
    y = x / T
    return np.where(
        y > 40.0,
        -T * np.exp(-np.clip(y, 0.0, 100.0)),
        np.where(y < -40.0, x, -T * np.log1p(np.exp(-np.clip(y, -40.0, 40.0)))),
    )


def build_realspace_coplanar_H(Lx, Ly, t, tp, mu, Um, rho_x, sx_x, sy_x, dx_x, dy_x, alpha=0):
    """Literal 4N x 4N real-space BdG Hamiltonian (Eq. 9 of Scholle et al. 2026)."""
    P0 = len(rho_x)
    N = Lx * Ly

    def idx(x, y, s, a):
        site = (x % Lx) + Lx * (y % Ly)
        return 4 * site + 2 * s + a

    H = np.zeros((4 * N, 4 * N), dtype=np.complex128)
    for x in range(Lx):
        r = x % P0
        sign_x = (-1) ** (alpha * (x // P0))
        for y in range(Ly):
            sign = sign_x * ((-1) ** y)
            Vc = 0.5 * Um * rho_x[r] - mu
            Sx = sign * sx_x[r]
            Sy = sign * sy_x[r]
            Am = -Um * (Sx - 1j * Sy)
            Ap = -Um * (Sx + 1j * Sy)
            for s in (0, 1):
                H[idx(x, y, s, 0), idx(x, y, s, 0)] += Vc
                H[idx(x, y, s, 1), idx(x, y, s, 1)] -= Vc
            H[idx(x, y, 0, 0), idx(x, y, 1, 0)] += Am
            H[idx(x, y, 1, 0), idx(x, y, 0, 0)] += Ap
            H[idx(x, y, 0, 1), idx(x, y, 1, 1)] -= Ap
            H[idx(x, y, 1, 1), idx(x, y, 0, 1)] -= Am

            for dx, dy, amp in [
                (1, 0, -t), (-1, 0, -t), (0, 1, -t), (0, -1, -t),
                (1, 1, -tp), (1, -1, -tp), (-1, 1, -tp), (-1, -1, -tp),
            ]:
                for s in (0, 1):
                    H[idx(x, y, s, 0), idx(x + dx, y + dy, s, 0)] += amp
                    H[idx(x, y, s, 1), idx(x + dx, y + dy, s, 1)] -= amp

            for nx, ny, Dval in [(x + 1, y, dx_x[r]), (x, y + 1, dy_x[r])]:
                H[idx(x, y, 0, 0), idx(nx, ny, 1, 1)] += Dval
                H[idx(nx, ny, 1, 0), idx(x, y, 0, 1)] -= Dval
                H[idx(nx, ny, 1, 1), idx(x, y, 0, 0)] += np.conj(Dval)
                H[idx(x, y, 0, 1), idx(nx, ny, 1, 0)] -= np.conj(Dval)

                H[idx(nx, ny, 0, 0), idx(x, y, 1, 1)] += Dval
                H[idx(x, y, 1, 0), idx(nx, ny, 0, 1)] -= Dval
                H[idx(x, y, 1, 1), idx(nx, ny, 0, 0)] += np.conj(Dval)
                H[idx(nx, ny, 0, 1), idx(x, y, 1, 0)] -= np.conj(Dval)
    return H


def build_minimal_H(kx, ky, t, tp, mu, Um, rho_x, sx_x, sy_x, dx_x, dy_x, alpha=0):
    """Exact SU(2)-gauge-transformed 4P0 x 4P0 minimal-cell Bloch BdG matrix."""
    P0 = len(rho_x)
    shape = kx.shape
    H = np.zeros(shape + (4 * P0, 4 * P0), dtype=np.complex128)
    dtx = alpha * np.pi / (2.0 * P0)
    kxp = kx - dtx
    kxm = kx + dtx
    sy_k = np.sin(ky)

    idx = np.arange(P0)
    idxp = (idx + 1) % P0
    Vc = 0.5 * Um * rho_x - mu
    gphase = np.exp(1j * alpha * np.pi * idx / P0)
    Am_eff = -Um * (sx_x - 1j * sy_x) * gphase
    Ap_eff = np.conj(Am_eff)

    H[..., idx, idx] = -2 * t * sy_k[..., None] + Vc
    H[..., P0 + idx, P0 + idx] = +2 * t * sy_k[..., None] + Vc
    H[..., idx, P0 + idx] = Am_eff
    H[..., P0 + idx, idx] = Ap_eff

    hop_up = (-t - 2 * tp * sy_k) * np.exp(1j * kxp)
    hop_dn = (-t + 2 * tp * sy_k) * np.exp(1j * kxm)
    H[..., idx, idxp] += hop_up[..., None]
    H[..., idxp, idx] += np.conj(hop_up[..., None])
    H[..., P0 + idx, P0 + idxp] += hop_dn[..., None]
    H[..., P0 + idxp, P0 + idx] += np.conj(hop_dn[..., None])

    H[..., 2 * P0 + idx, 2 * P0 + idx] = -2 * t * sy_k[..., None] - Vc
    H[..., 3 * P0 + idx, 3 * P0 + idx] = +2 * t * sy_k[..., None] - Vc
    H[..., 2 * P0 + idx, 3 * P0 + idx] = -Ap_eff
    H[..., 3 * P0 + idx, 2 * P0 + idx] = -Am_eff

    H[..., 2 * P0 + idx, 2 * P0 + idxp] -= hop_dn[..., None]
    H[..., 2 * P0 + idxp, 2 * P0 + idx] -= np.conj(hop_dn[..., None])
    H[..., 3 * P0 + idx, 3 * P0 + idxp] -= hop_up[..., None]
    H[..., 3 * P0 + idxp, 3 * P0 + idx] -= np.conj(hop_up[..., None])

    py_up = 2.0 * sy_k[..., None] * dy_x
    H[..., idx, 3 * P0 + idx] += py_up
    H[..., 3 * P0 + idx, idx] += np.conj(py_up)
    px_up_f = dx_x * np.exp(1j * kxp)[..., None]
    px_up_b = dx_x * np.exp(-1j * kxp)[..., None]
    H[..., idx, 3 * P0 + idxp] += px_up_f
    H[..., 3 * P0 + idxp, idx] += np.conj(px_up_f)
    H[..., idxp, 3 * P0 + idx] += px_up_b
    H[..., 3 * P0 + idx, idxp] += np.conj(px_up_b)

    H[..., P0 + idx, 2 * P0 + idx] += py_up
    H[..., 2 * P0 + idx, P0 + idx] += np.conj(py_up)
    px_dn_f = -dx_x * np.exp(1j * kxm)[..., None]
    px_dn_b = -dx_x * np.exp(-1j * kxm)[..., None]
    H[..., P0 + idx, 2 * P0 + idxp] += px_dn_f
    H[..., 2 * P0 + idxp, P0 + idx] += np.conj(px_dn_f)
    H[..., P0 + idxp, 2 * P0 + idx] += px_dn_b
    H[..., 2 * P0 + idx, P0 + idxp] += np.conj(px_dn_b)
    return H


def eval_minimal_step(KX, KY, W, t, tp, Um, Up, T, rho_x, sx_x, sy_x, dx_x, dy_x, mu, alpha=0):
    P0 = len(rho_x)
    idx = np.arange(P0)
    idxp = (idx + 1) % P0
    dtx = alpha * np.pi / (2.0 * P0)
    kxp = KX - dtx
    kxm = KX + dtx
    sy_k = np.sin(KY)
    gphase_conj = np.exp(-1j * alpha * np.pi * idx / P0)

    H = build_minimal_H(KX, KY, t, tp, mu, Um, rho_x, sx_x, sy_x, dx_x, dy_x, alpha=alpha)
    w, v = np.linalg.eigh(H)
    fw = fermi(w, T)
    vf = v * fw[..., None, :]
    W3 = W[..., None]

    G_diag = np.real(np.sum(vf * np.conj(v), axis=-1))
    rho_new = 1.0 + 0.5 * np.sum(
        W3 * (G_diag[..., :P0] + G_diag[..., P0:2 * P0] - G_diag[..., 2 * P0:3 * P0] - G_diag[..., 3 * P0:4 * P0]),
        axis=(0, 1),
    )
    n_cur = float(np.mean(rho_new))

    G_01 = np.sum(vf[..., :P0, :] * np.conj(v[..., P0:2 * P0, :]), axis=-1)
    G_32 = np.sum(vf[..., 3 * P0:4 * P0, :] * np.conj(v[..., 2 * P0:3 * P0, :]), axis=-1)
    Sm = 0.5 * gphase_conj * np.sum(W3 * (G_01 - G_32), axis=(0, 1))
    sx_new = np.real(Sm)
    sy_new = -np.imag(Sm)

    G_03 = np.sum(vf[..., :P0, :] * np.conj(v[..., 3 * P0:4 * P0, :]), axis=-1)
    G_12 = np.sum(vf[..., P0:2 * P0, :] * np.conj(v[..., 2 * P0:3 * P0, :]), axis=-1)
    dy_new = -0.5 * Up * np.real(np.sum(W3 * sy_k[..., None] * (G_03 + G_12), axis=(0, 1)))

    epxp = np.exp(1j * kxp)[..., None]
    emxp = np.exp(-1j * kxp)[..., None]
    epxm = np.exp(1j * kxm)[..., None]
    emxm = np.exp(-1j * kxm)[..., None]
    G_03_rp = np.sum(vf[..., idx, :] * np.conj(v[..., 3 * P0 + idxp, :]), axis=-1)
    G_03_rm = np.sum(vf[..., idxp, :] * np.conj(v[..., 3 * P0 + idx, :]), axis=-1)
    G_12_rp = np.sum(vf[..., P0 + idx, :] * np.conj(v[..., 2 * P0 + idxp, :]), axis=-1)
    G_12_rm = np.sum(vf[..., P0 + idxp, :] * np.conj(v[..., 2 * P0 + idx, :]), axis=-1)
    dx_new = -0.25 * Up * np.real(
        np.sum(W3 * (emxp * G_03_rp + epxp * G_03_rm - emxm * G_12_rp - epxm * G_12_rm), axis=(0, 1))
    )

    F_kin = float(np.sum(W * np.sum(log1pexp_neg(w, T), axis=-1)) / (2.0 * P0))
    F = (
        F_kin
        + (mu + 0.5 * Um) * n_cur
        - mu
        - Um * float(np.mean(0.25 * rho_x**2 - sx_x**2 - sy_x**2))
        + (2.0 / Up) * float(np.mean(dx_x**2 + dy_x**2))
    )
    return rho_new, sx_new, sy_new, dx_new, dy_new, n_cur, F, w


def solve_spiral_4x4(Qx, T, Um, Up, n_target=0.86, tp=-0.2, Nk=200, init=(0.15, 0.14, -0.75), exact_pbc=False):
    if exact_pbc:
        kxs = 2.0 * np.pi * np.arange(Nk) / Nk
        kys = 2.0 * np.pi * np.arange(Nk) / Nk
    else:
        kxs = (np.arange(Nk) + 0.5) * (2.0 * np.pi / Nk)
        kys = (np.arange(Nk // 2) + 0.5) * (2.0 * np.pi / Nk)
    kx, ky = np.meshgrid(kxs, kys, indexing="ij")
    eps1 = -2 * (np.cos(kx) + np.cos(ky)) - 4 * tp * np.cos(kx) * np.cos(ky)
    eps2 = -2 * (np.cos(kx + Qx) + np.cos(ky + np.pi)) - 4 * tp * np.cos(kx + Qx) * np.cos(ky + np.pi)
    dk1 = np.cos(kx) - np.cos(ky)
    dk2 = np.cos(kx + Qx) - np.cos(ky + np.pi)

    def build4(mt, A, D):
        xi1, xi2 = eps1 - mt, eps2 - mt
        d1, d2 = D * dk1, D * dk2
        H = np.zeros(kx.shape + (4, 4), dtype=np.float64)
        H[..., 0, 0] = xi1
        H[..., 1, 1] = xi2
        H[..., 2, 2] = -xi2
        H[..., 3, 3] = -xi1
        H[..., 0, 1] = A
        H[..., 1, 0] = A
        H[..., 2, 3] = -A
        H[..., 3, 2] = -A
        H[..., 0, 3] = d1
        H[..., 3, 0] = d1
        H[..., 1, 2] = -d2
        H[..., 2, 1] = -d2
        return H

    def res_log(u):
        A = np.exp(np.clip(u[0], -20, 2))
        D = np.exp(np.clip(u[1], -20, 2))
        mt = u[2]
        w, v = np.linalg.eigh(build4(mt, A, D))
        fw = fermi(w, T)
        occ = np.sum((v[..., 0, :] ** 2 + v[..., 1, :] ** 2 - v[..., 2, :] ** 2 - v[..., 3, :] ** 2) * fw, axis=-1)
        n_val = 1.0 + 0.5 * np.mean(occ)
        m_exp = np.mean(np.sum((v[..., 0, :] * v[..., 1, :] - v[..., 2, :] * v[..., 3, :]) * fw, axis=-1))
        p_exp = np.mean(
            np.sum((dk1[..., None] * v[..., 0, :] * v[..., 3, :] - dk2[..., None] * v[..., 1, :] * v[..., 2, :]) * fw, axis=-1)
        )
        return np.array([1.0 + 0.5 * Um * m_exp / A, 1.0 + 0.5 * Up * p_exp / D, n_val - n_target])

    sol = root(res_log, [np.log(max(init[0], 1e-3)), np.log(max(init[1], 1e-3)), init[2]], method="hybr", tol=1e-12)
    A, D, mt = float(np.exp(sol.x[0])), float(np.exp(sol.x[1])), float(sol.x[2])
    if (not sol.success) or np.max(np.abs(res_log(sol.x))) > 1e-7:
        return 1e9, 0.0, 0.0, mt, False, None
    w = np.linalg.eigvalsh(build4(mt, A, D))
    F = float(
        0.5 * np.mean(np.sum(log1pexp_neg(w, T), axis=-1))
        + mt * (n_target - 1.0)
        + 0.25 * Um * n_target**2
        + A**2 / Um
        + D**2 / Up
    )
    return F, A, D, mt, True, w


def opt_spiral_4x4(T, Um, Up, n_target=0.86, tp=-0.2, Nk=240, Nk_opt=200, init=(0.15, 0.14, -0.75), eta_bounds=(0.080, 0.112)):
    kxs = (np.arange(Nk) + 0.5) * (2.0 * np.pi / Nk)
    kys = (np.arange(Nk // 2) + 0.5) * (2.0 * np.pi / Nk)
    kx, ky = np.meshgrid(kxs, kys, indexing="ij")
    eps = -2 * (np.cos(kx) + np.cos(ky)) - 4 * tp * np.cos(kx) * np.cos(ky)
    dk = np.cos(kx) - np.cos(ky)

    def res_sc(u):
        D = np.exp(np.clip(u[0], -20, 2))
        mt = u[1]
        xi = eps - mt
        E = np.sqrt(xi**2 + (D * dk) ** 2)
        th = np.tanh(np.clip(E / (2 * T), 0, 50)) if T > 1e-12 else 1.0
        n_v = np.mean(1.0 - (xi / E) * th)
        p_v = 0.5 * Up * np.mean((dk**2 / E) * th)
        return np.array([p_v - 1.0, n_v - n_target])

    sol_sc = root(res_sc, [np.log(0.14), -0.75], method="hybr", tol=1e-12)
    D_sc, mt_sc = float(np.exp(sol_sc.x[0])), float(sol_sc.x[1])
    xi = eps - mt_sc
    E = np.sqrt(xi**2 + (D_sc * dk) ** 2)
    F_sc = float(np.mean(log1pexp_neg(E, T) + log1pexp_neg(-E, T)) + mt_sc * (n_target - 1.0) + 0.25 * Um * n_target**2 + D_sc**2 / Up)

    last = [init]

    def obj(e):
        F, A, D, mt, ok, _ = solve_spiral_4x4(np.pi - 2 * np.pi * e, T, Um, Up, n_target=n_target, tp=tp, Nk=Nk_opt, init=last[0])
        if ok:
            last[0] = (A, D, mt)
            return F
        return 1e9

    res = minimize_scalar(obj, bounds=eta_bounds, method="bounded", options={"xatol": 1e-4})
    e_opt = float(res.x)
    F, A, D, mt, ok, w = solve_spiral_4x4(np.pi - 2 * np.pi * e_opt, T, Um, Up, n_target=n_target, tp=tp, Nk=Nk, init=last[0])
    if not ok:
        return 0.0, F_sc, 0.0, D_sc, mt_sc, F_sc, None
    return e_opt, F, A, D, mt, F_sc, w


def solve_minimal_diis(
    P0, alpha, mult, L_eff, T, Um, Up, n_target=0.86, tp=-0.2,
    init_type="stripe_bond", collinear=True, max_iter=150, tol=1e-7,
    exact_pbc=False, init_state=None, seed=0
):
    if exact_pbc:
        nkx = L_eff // P0
        kxs = (2.0 * np.pi * np.arange(nkx) + alpha * np.pi * nkx / 2.0) / L_eff
        kys = 2.0 * np.pi * np.arange(L_eff) / L_eff + np.pi / 2.0
        KX, KY = np.meshgrid(kxs, kys, indexing="ij")
        W = np.full(KX.shape, 1.0 / KX.size)
        Lx_eff, Ly_eff = L_eff, L_eff
    else:
        nkx = max(4, int(round(L_eff / P0)))
        nky = L_eff // 4
        kxs = -np.pi / P0 + (np.arange(nkx) + 0.5) * (2.0 * np.pi / (P0 * nkx))
        kys = (np.arange(nky) + 0.5) * (np.pi / (2.0 * nky))
        KX, KY = np.meshgrid(kxs, kys, indexing="ij")
        W = np.full(KX.shape, 1.0 / KX.size)
        Lx_eff, Ly_eff = P0 * nkx, 4 * nky

    if init_state is not None:
        rho_x, sx_x, sy_x, dx_x, dy_x, mu = [a.copy() if isinstance(a, np.ndarray) else float(a) for a in init_state]
    else:
        x = np.arange(P0)
        eta = mult / (2.0 * P0)
        Qx = np.pi - 2.0 * np.pi * eta
        rng = np.random.default_rng(seed)
        if init_type == "stripe_bond":
            sx_x = 0.12 * np.cos(Qx * (x + 0.5))
            sy_x = np.zeros(P0)
        elif init_type == "stripe_site":
            sx_x = 0.12 * np.cos(Qx * x)
            sy_x = np.zeros(P0)
        else:
            sx_x = 0.12 * np.cos(Qx * (x + 0.5))
            sy_x = 0.02 * np.sin(Qx * (x + 0.5)) + 0.01 * rng.standard_normal(P0)
        rho_x = np.full(P0, n_target) + 0.015 * (sx_x**2 + sy_x**2 - np.mean(sx_x**2 + sy_x**2))
        dx_x = np.full(P0, 0.07)
        dy_x = np.full(P0, -0.07)
        mu = 0.5 * Um * n_target - (0.75 if tp < -0.1 else 0.30)

    def pack(r, sx, sy, dx, dy, m):
        return np.concatenate([r, sx, dx, dy, [m]]) if collinear else np.concatenate([r, sx, sy, dx, dy, [m]])

    def unpack(X):
        if collinear:
            return X[:P0], X[P0:2 * P0], np.zeros(P0), X[2 * P0:3 * P0], X[3 * P0:4 * P0], float(X[4 * P0])
        return X[:P0], X[P0:2 * P0], X[2 * P0:3 * P0], X[3 * P0:4 * P0], X[4 * P0:5 * P0], float(X[5 * P0])

    X = pack(rho_x, sx_x, sy_x, dx_x, dy_x, mu)
    X_hist, R_hist = [], []
    beta_mix, alpha_mu = 0.5, 1.2

    for it in range(max_iter):
        rho_x, sx_x, sy_x, dx_x, dy_x, mu = unpack(X)
        rn, sxn, syn, dxn, dyn, nc, F, w = eval_minimal_step(
            KX, KY, W, 1.0, tp, Um, Up, T, rho_x, sx_x, sy_x, dx_x, dy_x, mu, alpha=alpha
        )
        if collinear:
            syn = np.zeros(P0)
        X_out = pack(rn, sxn, syn, dxn, dyn, mu - alpha_mu * (nc - n_target))
        R = X_out - X
        err = max(float(np.max(np.abs(R))), abs(nc - n_target))
        if err < tol:
            X = X_out
            break
        X_hist.append(X.copy())
        R_hist.append(R.copy())
        if len(X_hist) > 8:
            X_hist.pop(0)
            R_hist.pop(0)
        if len(X_hist) >= 2 and it >= 2:
            k = len(R_hist)
            Rm = np.column_stack(R_hist)
            B = np.zeros((k + 1, k + 1))
            B[:k, :k] = Rm.T @ Rm + 1e-14 * np.eye(k)
            B[:k, k] = 1.0
            B[k, :k] = 1.0
            rhs = np.zeros(k + 1)
            rhs[k] = 1.0
            try:
                c = np.linalg.solve(B, rhs)[:k]
                Xn = sum(c[i] * (X_hist[i] + beta_mix * R_hist[i]) for i in range(k))
                if np.max(np.abs(Xn - X)) > 0.4:
                    X = X + beta_mix * R
                    X_hist.clear()
                    R_hist.clear()
                else:
                    X = Xn
            except np.linalg.LinAlgError:
                X = X + beta_mix * R
        else:
            X = X + beta_mix * R

    rho_x, sx_x, sy_x, dx_x, dy_x, mu = unpack(X)
    rn, sxn, syn, dxn, dyn, nc, F, w = eval_minimal_step(
        KX, KY, W, 1.0, tp, Um, Up, T, rho_x, sx_x, sy_x, dx_x, dy_x, mu, alpha=alpha
    )
    if collinear:
        syn = np.zeros(P0)
    err_final = max(
        float(np.max(np.abs(rn - rho_x))),
        float(np.max(np.abs(sxn - sx_x))),
        float(np.max(np.abs(syn - sy_x))),
        float(np.max(np.abs(dxn - dx_x))),
        float(np.max(np.abs(dyn - dy_x))),
        abs(nc - n_target),
    )
    return F, rho_x, sx_x, sy_x, dx_x, dy_x, mu, it + 1, err_final, Lx_eff, Ly_eff, w


def solve_minimal_multigrid(P0, alpha, mult, L_eff, T, Um, Up, n_target=0.86, tp=-0.2, collinear=True, tol=1e-7, init_state=None):
    if init_state is not None:
        return solve_minimal_diis(
            P0, alpha, mult, L_eff, T, Um, Up, n_target=n_target, tp=tp,
            collinear=collinear, max_iter=80, tol=tol, init_state=init_state,
        )
    L_coarse = 48 if P0 >= 12 else 60
    if L_coarse < L_eff:
        _, r0, sx0, sy0, dx0, dy0, m0, _, _, _, _, _ = solve_minimal_diis(
            P0, alpha, mult, L_coarse, T, Um, Up, n_target=n_target, tp=tp,
            collinear=collinear, max_iter=80, tol=1e-5,
        )
        return solve_minimal_diis(
            P0, alpha, mult, L_eff, T, Um, Up, n_target=n_target, tp=tp,
            collinear=collinear, max_iter=60, tol=tol, init_state=(r0, sx0, sy0, dx0, dy0, m0),
        )
    return solve_minimal_diis(
        P0, alpha, mult, L_eff, T, Um, Up, n_target=n_target, tp=tp,
        collinear=collinear, max_iter=100, tol=tol,
    )


def entropy_from_w(w, T, norm_div):
    y = np.clip(w / T, -60, 60)
    f = 1.0 / (np.exp(y) + 1.0)
    s = np.where(
        (f > 1e-15) & (f < 1.0 - 1e-15),
        -f * np.log(np.maximum(f, 1e-300)) - (1.0 - f) * np.log(np.maximum(1.0 - f, 1e-300)),
        0.0,
    )
    return float(np.mean(np.sum(s, axis=-1)) / norm_div)


def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-001713 VERIFICATION SUITE: Spiral vs Stripe RMFT Free Energy at n=0.86")
    print("=" * 78)

    # ------------------------------------------------------------------
    # CHECK 1: Exact Real-Space vs Minimal-Cell Bloch Identity & Gradients
    # ------------------------------------------------------------------
    print("\n[CHECK 1] Exact Real-Space 4N x 4N vs Minimal-Cell 4P0 x 4P0 Bloch Reduction", flush=True)
    rng = np.random.default_rng(123)
    for alpha, P0, Lx, Ly in [(0, 5, 10, 4), (1, 5, 10, 6)]:
        rho_x = 0.86 + 0.05 * rng.standard_normal(P0)
        sx_x = 0.2 * rng.standard_normal(P0)
        sy_x = 0.2 * rng.standard_normal(P0)
        dx_x = 0.06 + 0.01 * rng.standard_normal(P0)
        dy_x = -0.06 + 0.01 * rng.standard_normal(P0)
        H_rs = build_realspace_coplanar_H(Lx, Ly, 1.0, -0.2, 0.45, 2.33, rho_x, sx_x, sy_x, dx_x, dy_x, alpha=alpha)
        ev_rs = np.sort(np.linalg.eigvalsh(H_rs))
        M = Lx // P0
        kxs = (2 * np.pi * np.arange(M) + alpha * np.pi * M / 2.0) / Lx
        kys = 2 * np.pi * np.arange(Ly) / Ly + np.pi / 2.0
        KX, KY = np.meshgrid(kxs, kys, indexing="ij")
        H_bl = build_minimal_H(KX, KY, 1.0, -0.2, 0.45, 2.33, rho_x, sx_x, sy_x, dx_x, dy_x, alpha=alpha)
        ev_bl = np.sort(np.linalg.eigvalsh(H_bl).ravel())
        diff = float(np.max(np.abs(ev_rs - ev_bl)))
        print(f"  alpha={alpha}, P0={P0}, lattice={Lx}x{Ly}: max |eval_RS - eval_Bloch| = {diff:.3e}", flush=True)
        assert diff < 1e-12

    for alpha in [0, 1]:
        P0, nkx, nky = 4, 4, 4
        kxs = -np.pi / P0 + (np.arange(nkx) + 0.5) * (2 * np.pi / (P0 * nkx))
        kys_full = -np.pi / 2 + (np.arange(2 * nky) + 0.5) * (np.pi / (2 * nky))
        kys_half = (np.arange(nky) + 0.5) * (np.pi / (2 * nky))
        KX1, KY1 = np.meshgrid(kxs, kys_full, indexing="ij")
        KX2, KY2 = np.meshgrid(kxs, kys_half, indexing="ij")
        W1 = np.full(KX1.shape, 1.0 / KX1.size)
        W2 = np.full(KX2.shape, 1.0 / KX2.size)
        rho = 0.86 + 0.05 * rng.standard_normal(P0)
        sx = 0.15 * rng.standard_normal(P0)
        sy = 0.15 * rng.standard_normal(P0)
        dx = 0.06 + 0.01 * rng.standard_normal(P0)
        dy = -0.06 + 0.01 * rng.standard_normal(P0)
        mu, Um_t, Up_t, T_t = 0.4, 2.33, 0.97, 0.04
        out1 = eval_minimal_step(KX1, KY1, W1, 1.0, -0.2, Um_t, Up_t, T_t, rho, sx, sy, dx, dy, mu, alpha=alpha)
        out2 = eval_minimal_step(KX2, KY2, W2, 1.0, -0.2, Um_t, Up_t, T_t, rho, sx, sy, dx, dy, mu, alpha=alpha)
        sym_err = max(float(np.max(np.abs(a - b))) for a, b in zip(out1[:7], out2[:7]))
        eps = 1e-6
        max_hf = 0.0
        for idx_arg, arr, an, fac in [
            (0, rho, out2[0], -0.5 * Um_t / P0),
            (1, sx, out2[1], 2.0 * Um_t / P0),
            (2, sy, out2[2], 2.0 * Um_t / P0),
            (3, dx, out2[3], 4.0 / (Up_t * P0)),
            (4, dy, out2[4], 4.0 / (Up_t * P0)),
        ]:
            for r in range(P0):
                ap, am = arr.copy(), arr.copy()
                ap[r] += eps
                am[r] -= eps
                a_p = [rho, sx, sy, dx, dy]; a_p[idx_arg] = ap
                a_m = [rho, sx, sy, dx, dy]; a_m[idx_arg] = am
                op = eval_minimal_step(KX2, KY2, W2, 1.0, -0.2, Um_t, Up_t, T_t, *a_p, mu, alpha=alpha)
                om = eval_minimal_step(KX2, KY2, W2, 1.0, -0.2, Um_t, Up_t, T_t, *a_m, mu, alpha=alpha)
                Om_p = op[6] - mu * op[5] - 0.5 * Um_t * op[5] + 0.5 * Um_t * float(np.mean(a_p[0]))
                Om_m = om[6] - mu * om[5] - 0.5 * Um_t * om[5] + 0.5 * Um_t * float(np.mean(a_m[0]))
                max_hf = max(max_hf, abs((Om_p - Om_m) / (2 * eps) - fac * (arr[r] - an[r])))
        print(f"  alpha={alpha}: half-ky exact symmetry diff = {sym_err:.2e}, max Hellmann-Feynman grad err = {max_hf:.2e}", flush=True)
        assert sym_err < 1e-14 and max_hf < 1e-8

    # ------------------------------------------------------------------
    # CHECK 2: Published Benchmarks (Scholle2026 Sec. III.D & Vilardi2025 Fig. 2)
    # ------------------------------------------------------------------
    print("\n[CHECK 2] Published Benchmark Reproduction", flush=True)
    N40 = 40
    ks40 = 2 * np.pi * np.arange(N40) / N40
    kx40, ky40 = np.meshgrid(ks40, ks40, indexing="ij")
    eps40 = -2 * (np.cos(kx40) + np.cos(ky40))
    dk40 = np.cos(kx40) - np.cos(ky40)
    D40 = 0.095
    for _ in range(200):
        mt40 = brentq(
            lambda mt: float(np.mean(1.0 - np.divide(eps40 - mt, np.sqrt((eps40 - mt) ** 2 + (D40 * dk40) ** 2),
                                                     out=np.zeros_like(eps40), where=np.sqrt((eps40 - mt) ** 2 + (D40 * dk40) ** 2) > 1e-15))) - 7.0 / 8.0,
            -3.0, 3.0,
        )
        E40 = np.sqrt((eps40 - mt40) ** 2 + (D40 * dk40) ** 2)
        D40_new = 0.5 * 0.864 * float(np.mean(np.divide(dk40**2 * D40, E40, out=np.zeros_like(eps40), where=E40 > 1e-15)))
        if abs(D40_new - D40) < 1e-12:
            D40 = D40_new
            break
        D40 = 0.5 * D40 + 0.5 * D40_new
    E40 = np.sqrt((eps40 - mt40) ** 2 + (D40 * dk40) ** 2)
    F_sc_78 = float(-np.mean(E40) + mt40 * (7.0 / 8.0 - 1.0) + 0.25 * 2.159 * (7.0 / 8.0) ** 2 + D40**2 / 0.864)
    init_78 = (
        np.full(10, 7.0 / 8.0),
        0.1 * np.cos(9 * np.pi * (np.arange(10) + 0.5) / 10),
        np.zeros(10),
        np.full(10, 0.045),
        np.full(10, -0.045),
        0.65,
    )
    F_st_78, _, sx_78, _, dx_78, dy_78, _, _, _, _, _, _ = solve_minimal_diis(
        10, 1, 1, 40, 0.0, 2.159, 0.864, n_target=7.0 / 8.0, tp=0.0,
        collinear=True, exact_pbc=True, tol=1e-8, max_iter=200, init_state=init_78,
    )
    m_78 = float(np.mean(np.abs(sx_78)))
    D_tot_78 = float(np.mean(np.sqrt(dx_78**2 + dy_78**2)))
    print("  Scholle2026 40x40 (t'=0, n=7/8, T=0, Um=2.159, Up=0.864):")
    print(f"    F_only_SC/N = {F_sc_78:.6f}t  (published: -1.19648t)")
    print(f"    F_stripe/N  = {F_st_78:.6f}t  (published: -1.19671t)")
    print(f"    dF          = {F_st_78 - F_sc_78:+.6f}t (published: -0.00023t)")
    print(f"    m = {m_78:.4f} (published: 0.06), Delta_tot = {D_tot_78:.4f}t (published: 0.061t), eta = 1/20", flush=True)
    assert abs(F_sc_78 - (-1.19648)) < 3e-5
    assert abs(F_st_78 - (-1.19671)) < 3e-5
    assert abs(m_78 - 0.06) < 0.003 and abs(D_tot_78 - 0.061) < 0.002

    Um0, Up0 = 2.3295, 0.9693
    e_sp001, F_sp001, A_sp001, D_sp001, mt_sp001, F_sc001, _ = opt_spiral_4x4(
        0.001, Um0, Up0, Nk=240, Nk_opt=180, eta_bounds=(0.095, 0.110)
    )
    print(f"  Vilardi2025 Fig.2 (n=0.86, T=0.001t, Um={Um0}, Up={Up0}):")
    print(f"    Delta_m = {A_sp001:.5f}t (Fig.2: ~0.155t), Delta_p = 2*Dk = {2*D_sp001:.5f}t (Fig.2: ~0.274t), eta_sp = {e_sp001:.5f}", flush=True)
    assert abs(A_sp001 - 0.1546) < 0.005 and abs(2 * D_sp001 - 0.2739) < 0.005

    # ------------------------------------------------------------------
    # CHECK 3: Exact Finite-Size PBC Diagnosis (28x28 vs 40x40)
    # ------------------------------------------------------------------
    print("\n[CHECK 3] Exact Finite-Size PBC Reproduction: 28x28 (eta=3/28) vs 40x40 (eta=4/40=1/10)", flush=True)
    print(f"  {'T/t':>5} | {'28x28 dF (st-sp)':>18} {'winner':>7} | {'40x40 dF (st-sp)':>18} {'winner':>7}")
    pbc40_winners = {}
    pbc28_winners = {}
    for T in [0.02, 0.03, 0.04, 0.05]:
        Fsp28, _, _, _, _, _ = solve_spiral_4x4(np.pi - 2 * np.pi * (3 / 28), T, Um0, Up0, Nk=28, exact_pbc=True)
        Fst28, _, _, _, _, _, _, _, _, _, _, _ = solve_minimal_diis(14, 1, 3, 28, T, Um0, Up0, collinear=True, exact_pbc=True, tol=1e-8)
        Fsp40, _, _, _, _, _ = solve_spiral_4x4(np.pi - 2 * np.pi * (4 / 40), T, Um0, Up0, Nk=40, exact_pbc=True)
        Fst40, _, _, _, _, _, _, _, _, _, _, _ = solve_minimal_diis(5, 0, 1, 40, T, Um0, Up0, collinear=True, exact_pbc=True, tol=1e-8)
        w28 = "STRIPE" if Fst28 < Fsp28 else "SPIRAL"
        w40 = "STRIPE" if Fst40 < Fsp40 else "SPIRAL"
        pbc28_winners[T] = w28
        pbc40_winners[T] = w40
        print(f"  {T:5.2f} | {Fst28 - Fsp28:+18.4e} {w28:>7} | {Fst40 - Fsp40:+18.4e} {w40:>7}", flush=True)
    assert all(v == "STRIPE" for v in pbc28_winners.values())
    assert pbc40_winners[0.02] == "SPIRAL" and pbc40_winners[0.03] == "SPIRAL"
    assert pbc40_winners[0.04] == "STRIPE" and pbc40_winners[0.05] == "STRIPE"

    # ------------------------------------------------------------------
    # CHECK 4A: TDL Convergence Check (L_eff = 120, 160, 240)
    # ------------------------------------------------------------------
    print("\n[CHECK 4A] Thermodynamic-Limit Convergence Check (Midpoint Bloch Grid)", flush=True)
    warm_cache = {}
    conv_spiral_cache = {}
    for T_c, P0_c, a_c, m_c in [(0.010, 19, 1, 4), (0.020, 14, 1, 3)]:
        nk_o = 180 if T_c <= 0.010 else 120
        e_c, Fsp240, A_c, D_c, mt_c, Fsc_c, w_c = opt_spiral_4x4(
            T_c, Um0, Up0, Nk=240, Nk_opt=nk_o, eta_bounds=(0.095, 0.110)
        )
        conv_spiral_cache[T_c] = (e_c, Fsp240, A_c, D_c, mt_c, Fsc_c, w_c)
        Fsp320, _, _, _, _, _ = solve_spiral_4x4(np.pi - 2 * np.pi * e_c, T_c, Um0, Up0, Nk=320, init=(A_c, D_c, mt_c))
        vals = []
        prev_st = None
        for Leff in [120, 160, 240]:
            Fst, r_, sx_, sy_, dx_, dy_, mu_, _, _, Lx, Ly, _ = solve_minimal_multigrid(
                P0_c, a_c, m_c, Leff, T_c, Um0, Up0, tol=1e-7, init_state=prev_st
            )
            prev_st = (r_, sx_, sy_, dx_, dy_, mu_)
            vals.append((Lx, Ly, Fst, Fst - Fsp320))
        warm_cache[(P0_c, a_c, m_c)] = prev_st
        drift = abs(vals[-1][2] - vals[-2][2])
        print(
            f"  T={T_c:.3f}, P0={P0_c} (eta={m_c/(2*P0_c):.5f}) | Spiral(320-240)={Fsp320 - Fsp240:+.2e} | "
            f"dF(120)={vals[0][3]:+.4e}, dF(160)={vals[1][3]:+.4e}, dF(240)={vals[2][3]:+.4e} (|F240-F160|={drift:.2e})",
            flush=True,
        )
        assert drift < 5e-8 and vals[-1][3] < -3e-6

    # ------------------------------------------------------------------
    # CHECK 4B: Full TDL Comparison (0.001t <= T <= 0.080t)
    # ------------------------------------------------------------------
    print("\n[CHECK 4B] Thermodynamic-Limit Spiral+SC vs Optimal Stripe+Modulated-SC (T = 0.001t .. 0.080t)", flush=True)
    print(f"  {'T/t':>5} | {'F_spiral/N':>12} {'eta_sp':>7} | {'eta_st':>7} {'P0':>3} | {'F_stripe/N':>12} | {'dF (st-sp)':>11} {'winner':>6} | {'m_st':>6} {'drho':>6} {'dD/D':>6}")
    T_scan = [
        (0.001, [(5, 0, 1), (19, 1, 4)]),
        (0.005, [(5, 0, 1), (19, 1, 4)]),
        (0.010, [(5, 0, 1), (19, 1, 4), (14, 1, 3)]),
        (0.015, [(5, 0, 1), (19, 1, 4)]),
        (0.020, [(5, 0, 1), (24, 1, 5), (19, 1, 4)]),
        (0.025, [(5, 0, 1), (24, 1, 5), (19, 1, 4)]),
        (0.030, [(5, 0, 1), (24, 1, 5), (19, 1, 4)]),
        (0.040, [(16, 1, 3), (5, 0, 1)]),
        (0.050, [(16, 1, 3), (5, 0, 1)]),
        (0.060, [(11, 1, 2), (16, 1, 3), (5, 0, 1)]),
        (0.070, [(6, 0, 1), (11, 1, 2), (16, 1, 3)]),
        (0.080, [(6, 0, 1), (11, 1, 2)]),
    ]
    sp_init = (A_sp001, D_sp001, mt_sp001)
    prev_e_sp = e_sp001
    tdl_dF = {}
    saved_T010 = None
    for T, periods in T_scan:
        if abs(T - 0.001) < 1e-9:
            e_sp, F_sp, A_sp, D_sp, mt_sp, F_sc, w_sp = e_sp001, F_sp001, A_sp001, D_sp001, mt_sp001, F_sc001, None
        elif T in conv_spiral_cache:
            e_sp, F_sp, A_sp, D_sp, mt_sp, F_sc, w_sp = conv_spiral_cache[T]
        else:
            nk_o = 180 if T <= 0.010 else 120
            eb = (max(0.070, prev_e_sp - 0.012), min(0.112, prev_e_sp + 0.008))
            e_sp, F_sp, A_sp, D_sp, mt_sp, F_sc, w_sp = opt_spiral_4x4(
                T, Um0, Up0, Nk=240, Nk_opt=nk_o, init=sp_init, eta_bounds=eb
            )
        sp_init = (A_sp, D_sp, mt_sp)
        prev_e_sp = e_sp
        best = (1e9, None)
        for P0, a, m in periods:
            Leff = 120 if P0 >= 14 else 160
            key = (P0, a, m)
            Fst, rho, sx, sy, dx, dy, mu_s, _, err_s, _, _, w_st = solve_minimal_multigrid(
                P0, a, m, Leff, T, Um0, Up0, tol=1e-7, init_state=warm_cache.get(key)
            )
            assert err_s < 1e-6, f"Unconverged stripe at T={T}, P0={P0}: err={err_s}"
            warm_cache[key] = (rho, sx, sy, dx, dy, mu_s)
            if Fst < best[0]:
                m_avg = float(np.mean(np.abs(sx)))
                dr = float(np.ptp(rho))
                Da = float(np.mean(np.sqrt((dx**2 + dy**2) / 2.0)))
                dD = float(np.ptp(np.sqrt((dx**2 + dy**2) / 2.0)) / Da) if Da > 1e-6 else 0.0
                best = (Fst, (P0, a, m, m / (2.0 * P0), m_avg, dr, dD, rho, sx, dx, dy, mu_s, w_st))
        b = best[1]
        dF = best[0] - F_sp
        tdl_dF[T] = dF
        win = "STRIPE" if dF < 0 else "SPIRAL"
        print(
            f"  {T:5.3f} | {F_sp:12.8f} {e_sp:7.5f} | {b[3]:7.5f} {b[0]:3d} | {best[0]:12.8f} | {dF:+11.3e} {win:>6} | {b[4]:6.4f} {b[5]:6.4f} {b[6]:6.4f}",
            flush=True,
        )
        if abs(T - 0.010) < 1e-9:
            saved_T010 = (F_sp, e_sp, A_sp, D_sp, w_sp, best[0], b)
    for T_low in [0.001, 0.005, 0.010, 0.015, 0.020, 0.025, 0.030]:
        assert tdl_dF[T_low] < -5.0e-6, f"Expected stripe lower at T={T_low}, got dF={tdl_dF[T_low]}"

    # ------------------------------------------------------------------
    # CHECK 5: Non-Collinear Perturbation Stability & Energy/Entropy Split at T=0.010
    # ------------------------------------------------------------------
    print("\n[CHECK 5] Non-Collinear Perturbation Stability & Thermodynamic Decomposition (T=0.010t)", flush=True)
    F_sp10, e_sp10, A_sp10, D_sp10, w_sp10, F_st10, b10 = saved_T010
    P0_10, a_10, m_10, _, m_st10, dr10, dD10, rho10, sx10, dx10, dy10, mu10, w_st10 = b10
    rng2 = np.random.default_rng(42)
    x10 = np.arange(P0_10)
    Qx10 = np.pi - 2 * np.pi * (m_10 / (2.0 * P0_10))
    sy_pert = 0.02 * np.sin(Qx10 * (x10 + 0.5)) + 0.01 * rng2.standard_normal(P0_10)
    F_nc10, _, sx_nc, sy_nc, _, _, _, _, _, _, _, _ = solve_minimal_diis(
        P0_10, a_10, m_10, 120, 0.010, Um0, Up0, collinear=False, tol=1e-7, max_iter=150,
        init_state=(rho10, sx10, sy_pert, dx10, dy10, mu10),
    )
    sv = np.linalg.svd(np.column_stack([sx_nc, sy_nc]), compute_uv=False)
    noncol = float(sv[1] / sv[0])
    S_sp10 = entropy_from_w(w_sp10, 0.010, 2.0)
    S_st10 = entropy_from_w(w_st10, 0.010, 2.0 * P0_10)
    E_sp10 = F_sp10 + 0.010 * S_sp10
    E_st10 = F_st10 + 0.010 * S_st10
    ratio_sc_chg = dD10 / (dr10 / 0.86)
    print(f"  Non-collinear perturbation (P0={P0_10}): F_nc - F_col = {F_nc10 - F_st10:+.2e}, singular-value ratio s2/s1 = {noncol:.2e}")
    print(f"  Decomposition at T=0.010t: dF = {F_st10 - F_sp10:+.3e}t, dE = {E_st10 - E_sp10:+.3e}t ({100*(E_st10-E_sp10)/(F_st10-F_sp10):.1f}%), -T*dS = {-0.010*(S_st10 - S_sp10):+.3e}t")
    print(f"  Modulation ratio (dDelta/Delta_avg) / (drho/n) = {dD10:.4f} / {dr10/0.86:.4f} = {ratio_sc_chg:.2f} (Scholle2026 Fig.6: ~5)", flush=True)
    assert noncol < 1e-3 and abs(F_nc10 - F_st10) < 1e-7
    assert (E_st10 - E_sp10) < -8e-6

    # ------------------------------------------------------------------
    # CHECK 6: Coupling-Uncertainty Sensitivity Box
    # ------------------------------------------------------------------
    print("\n[CHECK 6] Coupling-Uncertainty Robustness Box around (Um, Up) = (2.3295, 0.9693)t", flush=True)
    box = [
        (2.3295, 0.9693, "center (cross-digitized)", "STRIPE"),
        (2.3255, 0.9733, "tight worst-case spiral corner (Um-0.004, Up+0.004)", "STRIPE"),
        (2.3335, 0.9653, "tight worst-case stripe corner (Um+0.004, Up-0.004)", "STRIPE"),
        (2.3302, 0.9685, "Vilardi2025 Fig.2 gap-matched (Um, Up)", "STRIPE"),
        (2.3150, 0.9693, "distant boundary test (Um-0.0145 -> spiral wins)", "SPIRAL"),
        (2.3295, 0.9850, "distant boundary test (Up+0.0157 -> spiral wins)", "SPIRAL"),
    ]
    for T_s in [0.010, 0.020]:
        print(f"  --- T = {T_s:.3f}t ---", flush=True)
        for Um_s, Up_s, lbl, expected in box:
            nk_o = 160 if T_s <= 0.010 else 120
            e_s, F_sp_s, A_s, _, _, F_sc_s, _ = opt_spiral_4x4(
                T_s, Um_s, Up_s, Nk=200, Nk_opt=nk_o, eta_bounds=(0.095, 0.112)
            )
            init_s = warm_cache.get((19, 1, 4)) if expected == "STRIPE" else None
            Fs, _, sx_s, _, _, _, _, _, err_s, _, _, _ = solve_minimal_multigrid(
                19, 1, 4, 120, T_s, Um_s, Up_s, tol=1e-7, init_state=init_s
            )
            assert err_s < 1e-6, f"Unconverged Check 6 stripe at T={T_s}, Um={Um_s}, Up={Up_s}: err={err_s}"
            dFs = Fs - F_sp_s
            ws = "STRIPE" if dFs < 0 else "SPIRAL"
            m_st_s = float(np.mean(np.abs(sx_s)))
            print(
                f"    Um={Um_s:.4f}, Up={Up_s:.4f} [{lbl:51s}]: dF={dFs:+.3e} [{ws}] (m_st={m_st_s:.4f}, m_sp={A_s/Um_s:.4f})",
                flush=True,
            )
            if expected == "STRIPE":
                assert dFs < -1e-6, f"Expected STRIPE across digitization box, got {dFs}"
            else:
                assert dFs > 0 and m_st_s > 0.04, f"Expected magnetic SPIRAL win at distant boundary, got dF={dFs}, m_st={m_st_s}"

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {elapsed:.2f}s (exit 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
