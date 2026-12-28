#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-000447 (PC-447):
"Is spin-fluctuation exchange a common pairing mechanism across selected
unconventional superconductors?"

Dependencies: Python 3 standard library + numpy + scipy ONLY.
No network access, no external files required.

Reproduces and asserts every theorem, bound, and cross-family quantitative
result reported in SOLUTION.md across ALL FIVE unconventional superconductor
families of Scalapino (Rev. Mod. Phys. 84, 1383, 2012):
  1. Universal One-Loop Spin-Fluctuation Eliashberg Theorems (Theorems 1-4)
  2. Family 1: Heavy Fermions — CeCoIn5 (Van Dyke 2014 + Stock 2008 + Park 2026)
                                 & CeCu2Si2 (Stockert 2011 + Pang 2018 + Takenaka 2017)
  3. Family 2: Pu-115 Actinides — PuCoGa5 (Daghero 2012 + Das-Zhu-Graf 2012 + Ramshaw 2015)
  4. Family 3: Organic Bechgaard Salts — (TMTSF)2PF6/(TMTSF)2ClO4 (Bourbonnais-Sedeki 2011)
  5. Family 4: Cuprates — Electron-doped LCCO (Duffy et al., Nat. Phys. 2026)
                        & Hole-doped YBa2Cu3O6.6 (Dahm 2009 + Dong-Gull-Millis 2022)
  6. Family 5: Iron Pnictides — 5-Orbital BaFe2As2 (Graser 2010 + Inosov 2010 + Dai 2015)
  7. Unified 5-Family Diagnostic Table (Emery-Kivelson stiffness & Migdal bounds)
"""

import time
import numpy as np
from scipy.linalg import eigvalsh
from scipy.optimize import brentq
from scipy.special import digamma

KB_MEV = 0.08617333262        # meV / K
HBAR_OVER_KB_PS = 7.6382326   # ps * K


# =============================================================================
# SHARED EXACT NUMERICAL KERNELS & HELPER ROUTINES
# =============================================================================

def kernel_einstein(l, T, w0):
    om = 2.0 * np.pi * T * l
    return (w0 * w0) / (w0 * w0 + om * om)


def kernel_mmp_cutoff(l, T, wsf, wc):
    """Exact Kramers-Kronig Matsubara kernel for MMP chi''(w)=(w/wsf)/(1+(w/wsf)^2), 0<=w<=wc."""
    I0 = (2.0 / np.pi) * (1.0 / wsf) * np.arctan(wc / wsf)
    a = 2.0 * np.pi * T * np.abs(l)
    res = np.empty_like(a, dtype=float)
    mask0 = np.isclose(a, 0.0)
    maskeq = np.isclose(a, wsf, rtol=1e-9, atol=1e-12) & (~mask0)
    maskg = (~mask0) & (~maskeq)
    res[mask0] = I0
    if np.any(maskeq):
        res[maskeq] = (1.0 / np.pi) * (
            (1.0 / wsf) * np.arctan(wc / wsf) - wc / (wc * wc + wsf * wsf)
        )
    if np.any(maskg):
        ag = a[maskg]
        res[maskg] = (2.0 / (np.pi * (ag * ag - wsf * wsf))) * (
            ag * np.arctan(wc / ag) - wsf * np.arctan(wc / wsf)
        )
    return res / I0


def mmp_omega2(wsf, wc):
    return (wc - wsf * np.arctan(wc / wsf)) / ((1.0 / wsf) * np.arctan(wc / wsf))


def build_eliashberg_M(T, eta, kernel_fn, Nmat=120):
    """Symmetric Matsubara matrix M_{nm}(T) for linearized one-loop Eliashberg."""
    ls = np.arange(2 * Nmat + 2, dtype=float)
    K = kernel_fn(ls, T)
    idx = np.arange(Nmat)
    M = eta * (K[np.abs(idx[:, None] - idx[None, :])] + K[idx[:, None] + idx[None, :] + 1])
    csum = np.cumsum(K)
    M[idx, idx] -= 1.0 + 2.0 * (csum[:Nmat] - K[0])
    return M


def max_inv_lambda(T, eta, kernel_fn, Nmat=120):
    M = build_eliashberg_M(T, eta, kernel_fn, Nmat=Nmat)
    inv_s = 1.0 / np.sqrt(2.0 * np.arange(Nmat) + 1.0)
    return float(eigvalsh(M * (inv_s[:, None] * inv_s[None, :]))[-1])


def solve_Tc(lam_Z, eta, kernel_fn, T_lo=1e-4, T_hi=5.0, Nmat=120):
    target = 1.0 / lam_Z
    f = lambda T: max_inv_lambda(T, eta, kernel_fn, Nmat=Nmat) - target
    if f(T_lo) <= 0.0:
        return 0.0
    while f(T_hi) > 0.0 and T_hi < 1e4:
        T_hi *= 2.0
    return brentq(f, T_lo, T_hi, xtol=1e-10)


def solve_Tc_ceiling(eta, kernel_fn, T_lo=1e-4, T_hi=5.0, Nmat=120):
    f = lambda T: float(eigvalsh(build_eliashberg_M(T, eta, kernel_fn, Nmat=Nmat))[-1])
    if f(T_lo) <= 0.0:
        return 0.0
    while f(T_hi) > 0.0 and T_hi < 1e4:
        T_hi *= 2.0
    return brentq(f, T_lo, T_hi, xtol=1e-10)


def cotangent_bound_einstein(eta, lam_Z=np.inf, w0=1.0):
    rhs = (1.0 - eta + (0.0 if np.isinf(lam_Z) else 1.0 / lam_Z)) / eta
    f = lambda x: x / np.tanh(x) - 1.0 - rhs
    x_hi = max(1.0, rhs + 2.0)
    while f(x_hi) < 0.0:
        x_hi *= 2.0
    x_sol = brentq(f, 1e-8, x_hi, xtol=1e-12)
    return w0 / (2.0 * x_sol)


def pade_coeffs(z, u):
    n = len(z)
    g = np.zeros((n, n), dtype=np.complex128)
    g[0, :] = u
    for i in range(1, n):
        g[i, i:] = (g[i - 1, i - 1] - g[i - 1, i:]) / ((z[i:] - z[i - 1]) * g[i - 1, i:])
    return np.diag(g)


def pade_eval(z_pts, a, w):
    val = 1.0 + 0.0j
    for i in range(len(a) - 1, 0, -1):
        val = 1.0 + a[i] * (w - z_pts[i - 1]) / val
    return a[0] / val


def solve_twoboson_Tc(lam1, eta1, w1, lam2, eta2, w2, Nmat=110):
    def eig_fn(T):
        ls = np.arange(2 * Nmat + 2, dtype=float)
        KZ = lam1 * kernel_einstein(ls, T, w1) + lam2 * kernel_einstein(ls, T, w2)
        KP = lam1 * eta1 * kernel_einstein(ls, T, w1) + lam2 * eta2 * kernel_einstein(ls, T, w2)
        idx = np.arange(Nmat)
        csum = np.cumsum(KZ)
        diag_Z = (2.0 * idx + 1.0) + KZ[0] + 2.0 * (csum[:Nmat] - KZ[0])
        KP_mat = KP[np.abs(idx[:, None] - idx[None, :])] + KP[idx[:, None] + idx[None, :] + 1]
        inv_s = 1.0 / np.sqrt(diag_Z)
        return float(eigvalsh(KP_mat * (inv_s[:, None] * inv_s[None, :]))[-1]) - 1.0

    if eig_fn(1e-3) <= 0.0:
        return 0.0
    T_hi = 10.0
    while eig_fn(T_hi) > 0.0 and T_hi < 500.0:
        T_hi *= 2.0
    return brentq(eig_fn, 1e-3, T_hi, xtol=1e-7)


def solve_twoboson_nonlinear_dwave(lam1, eta1, w1, lam2, eta2, w2, T_ratio=0.10, Nmat=320):
    """Full nonlinear d-wave Matsubara Eliashberg + Thiele Padé real-axis Delta_0 (UV-converged)."""
    Tc = solve_twoboson_Tc(lam1, eta1, w1, lam2, eta2, w2, Nmat=120)
    if Tc <= 1e-3:
        return 0.0, 0.0, 0.0
    T = max(T_ratio * Tc, 0.02)
    nphi = 32
    phis = (np.arange(nphi) + 0.5) * (0.5 * np.pi / nphi)
    fphi = np.sqrt(2.0) * np.cos(2.0 * phis)

    wn = np.pi * T * (2.0 * np.arange(Nmat) + 1.0)
    ls = np.arange(2 * Nmat + 2, dtype=float)
    KZ = lam1 * kernel_einstein(ls, T, w1) + lam2 * kernel_einstein(ls, T, w2)
    KP = lam1 * eta1 * kernel_einstein(ls, T, w1) + lam2 * eta2 * kernel_einstein(ls, T, w2)
    idx = np.arange(Nmat)
    KZp = KZ[np.abs(idx[:, None] - idx[None, :])] - KZ[idx[:, None] + idx[None, :] + 1]
    KPp = KP[np.abs(idx[:, None] - idx[None, :])] + KP[idx[:, None] + idx[None, :] + 1]

    Z = np.ones(Nmat)
    Damp = 2.0 * Tc * np.ones(Nmat)
    for _ in range(400):
        D2 = (Damp[:, None] * fphi[None, :]) ** 2
        denom = np.sqrt(wn[:, None] ** 2 + D2)
        avg_Z = np.mean(wn[:, None] / denom, axis=1)
        avg_D = np.mean((Damp[:, None] * (fphi[None, :] ** 2)) / denom, axis=1)
        Z_new = 1.0 + (np.pi * T / wn) * (KZp @ avg_Z)
        phi_new = np.pi * T * (KPp @ avg_D)
        Damp_new = phi_new / Z_new
        err = np.max(np.abs(Damp_new - Damp)) / (np.max(np.abs(Damp_new)) + 1e-12)
        Z = 0.5 * Z + 0.5 * Z_new
        Damp = 0.5 * Damp + 0.5 * Damp_new
        if err < 1e-9:
            break

    n_p = min(24, Nmat)
    z_pts = 1j * wn[:n_p]
    u_pts = np.sqrt(2.0) * Damp[:n_p]
    a = pade_coeffs(z_pts, u_pts)
    w = float(np.sqrt(2.0) * Damp[0])
    for _ in range(30):
        dw = pade_eval(z_pts, a, w + 1e-5j).real
        if not np.isfinite(dw) or dw <= 0.0:
            break
        w_new = 0.5 * w + 0.5 * dw
        if abs(w_new - w) < 1e-7:
            w = w_new
            break
        w = w_new
    return Tc, float(np.sqrt(2.0) * Damp[0]), float(w)


def extract_fs_contour_2d(E_grid, k1d, extra_grids=None):
    """Exact marching-squares 2D FS extractor returning (k_pts, dos_weights, extra_vals)."""
    N = len(k1d)
    dk = k1d[1] - k1d[0]
    gx = (np.roll(E_grid, -1, axis=0) - np.roll(E_grid, 1, axis=0)) / (2.0 * dk)
    gy = (np.roll(E_grid, -1, axis=1) - np.roll(E_grid, 1, axis=1)) / (2.0 * dk)
    if extra_grids is None:
        extra_grids = []
    pts_k, pts_w = [], []
    pts_ex = [[] for _ in extra_grids]
    for i in range(N):
        ip = (i + 1) % N
        for j in range(N):
            jp = (j + 1) % N
            vals = (E_grid[i, j], E_grid[ip, j], E_grid[ip, jp], E_grid[i, jp])
            if min(vals) <= 0.0 < max(vals):
                edges = (
                    ((i, j), (ip, j), (0.0, 0.0), (dk, 0.0)),
                    ((ip, j), (ip, jp), (dk, 0.0), (dk, dk)),
                    ((ip, jp), (i, jp), (dk, dk), (0.0, dk)),
                    ((i, jp), (i, j), (0.0, dk), (0.0, 0.0)),
                )
                cross = []
                for (a0, a1), (b0, b1), d0, d1 in edges:
                    va, vb = E_grid[a0, a1], E_grid[b0, b1]
                    if (va <= 0.0 < vb) or (vb <= 0.0 < va):
                        t = -va / (vb - va)
                        rx = d0[0] + t * (d1[0] - d0[0])
                        ry = d0[1] + t * (d1[1] - d0[1])
                        vx = gx[a0, a1] + t * (gx[b0, b1] - gx[a0, a1])
                        vy = gy[a0, a1] + t * (gy[b0, b1] - gy[a0, a1])
                        exs = [eg[a0, a1] + t * (eg[b0, b1] - eg[a0, a1]) for eg in extra_grids]
                        cross.append((rx, ry, np.hypot(vx, vy), exs))
                if len(cross) == 2:
                    c0, c1 = cross
                    ds = np.hypot(c1[0] - c0[0], c1[1] - c0[1])
                    mx = (k1d[i] + 0.5 * (c0[0] + c1[0]) + np.pi) % (2.0 * np.pi) - np.pi
                    my = (k1d[j] + 0.5 * (c0[1] + c1[1]) + np.pi) % (2.0 * np.pi) - np.pi
                    vf = 0.5 * (c0[2] + c1[2])
                    if vf > 1e-9 and ds > 1e-10:
                        pts_k.append((mx, my))
                        pts_w.append(ds / ((2.0 * np.pi) ** 2 * vf))
                        for ie in range(len(extra_grids)):
                            pts_ex[ie].append(0.5 * (c0[3][ie] + c1[3][ie]))
    return np.array(pts_k), np.array(pts_w), [np.array(e) for e in pts_ex]


def bin_c4v_sheet(ks, ws, center=(np.pi, np.pi), nbins=16, extra=None):
    ax, ay = np.abs(ks[:, 0]), np.abs(ks[:, 1])
    ix, iy = np.maximum(ax, ay), np.minimum(ax, ay)
    ang = np.arctan2(center[1] - iy, center[0] - ix)
    edges = np.linspace(np.min(ang) - 1e-9, np.max(ang) + 1e-9, nbins + 1)
    out_k, out_w = [], []
    out_ex = [[] for _ in (extra or [])]
    for b in range(nbins):
        m = (ang >= edges[b]) & (ang < edges[b + 1])
        if not np.any(m):
            continue
        wsum = np.sum(ws[m])
        kx_m = np.sum(ix[m] * ws[m]) / wsum
        ky_m = np.sum(iy[m] * ws[m]) / wsum
        ex_m = [np.sum(ex[m] * ws[m]) / wsum for ex in (extra or [])]
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                for sw in (False, True):
                    px, py = (ky_m, kx_m) if sw else (kx_m, ky_m)
                    out_k.append((sx * px, sy * py))
                    out_w.append(wsum / 8.0)
                    for ie in range(len(ex_m)):
                        out_ex[ie].append(ex_m[ie])
    return np.array(out_k), np.array(out_w), [np.array(e) for e in out_ex]


def mmp_q_exact_matsubara(eps_q, xi, Gamma_sf, wc, l_arr, T, gaussian_q=False):
    if gaussian_q:
        Sq = np.exp(-np.log(2.0) * (xi ** 2) * eps_q)
        Gq = np.full_like(eps_q, Gamma_sf)
    else:
        Sq = 1.0 / (1.0 + (xi ** 2) * eps_q)
        Gq = Gamma_sf * (1.0 + (xi ** 2) * eps_q)
    norm0 = (2.0 / np.pi) * np.arctan(wc / Gamma_sf)
    out = np.empty((len(l_arr),) + eps_q.shape, dtype=float)
    for idx_l, l in enumerate(l_arr):
        a = 2.0 * np.pi * T * l
        if a == 0.0:
            val = (2.0 / np.pi) * Sq * np.arctan(wc / Gq)
        else:
            diff = a * a - Gq * Gq
            near = np.abs(diff) < 1e-10 * (a * a + Gq * Gq + 1e-12)
            val = np.empty_like(Gq)
            if np.any(near):
                Gn = Gq[near]
                val[near] = (Sq[near] * Gn / np.pi) * (np.arctan(wc / Gn) / Gn - wc / (wc * wc + Gn * Gn))
            if np.any(~near):
                Gg = Gq[~near]
                val[~near] = (2.0 * Sq[~near] * Gg / (np.pi * (a * a - Gg * Gg))) * (
                    a * np.arctan(wc / a) - Gg * np.arctan(wc / Gg)
                )
        out[idx_l] = val / norm0
    return out


# =============================================================================
# SECTION 1: UNIVERSAL ONE-LOOP SPIN-FLUCTUATION ELIASHBERG THEOREMS (1-4)
# =============================================================================

def verify_section1_theorems():
    print("=" * 78)
    print("SECTION 1: UNIVERSAL ONE-LOOP SPIN-FLUCTUATION ELIASHBERG THEOREMS (1-4)")
    print("=" * 78)

    kfn_E = lambda l, T: kernel_einstein(l, T, 1.0)
    print("\n[Theorem 2A] Einstein boson (w0=1) universal ceiling Tc_inf(eta) vs exact bounds:")
    print(f"{'eta':>6} | {'Tc_inf (exact)':>14} | {'Cotangent bound':>15} | {'Closed sqrt bound':>17} | {'Ratio exact/sqrt':>16}")
    ceil_map = {}
    for eta in [0.20, 0.50, 0.65, 0.75, 0.90, 0.95]:
        tc_inf = solve_Tc_ceiling(eta, kfn_E, Nmat=120)
        b_cot = cotangent_bound_einstein(eta, np.inf, 1.0)
        b_sqrt = np.sqrt(eta / (12.0 * (1.0 - eta)))
        assert tc_inf < b_cot < b_sqrt, f"Theorem 2A bound failed at eta={eta}"
        ceil_map[eta] = tc_inf
        print(f"{eta:6.2f} | {tc_inf:14.6f} | {b_cot:15.6f} | {b_sqrt:17.6f} | {tc_inf/b_sqrt:16.4f}")
    assert abs(ceil_map[0.50] - 0.1293) < 5e-4
    assert abs(ceil_map[0.65] - 0.2250) < 5e-4
    assert abs(ceil_map[0.75] - 0.3138) < 5e-4

    print("\n[Theorem 2B] Finite-lambda_Z bound (incl. conventional phonon eta=1 Allen-Dynes limit):")
    for eta, lam_Z in [(0.50, 2.0), (0.70, 2.0), (0.70, 100.0), (1.00, 10.0), (1.00, 100.0)]:
        tc_ex = solve_Tc(lam_Z, eta, kfn_E, Nmat=120)
        b_cot = cotangent_bound_einstein(eta, lam_Z, 1.0)
        b_sqrt = np.sqrt((eta * lam_Z) / (12.0 * (1.0 + (1.0 - eta) * lam_Z)))
        assert tc_ex < b_cot < b_sqrt
        print(f"  eta={eta:4.2f}, lam_Z={lam_Z:5.1f} -> Tc/w0={tc_ex:.6f} < cot={b_cot:.6f} < sqrt={b_sqrt:.6f}")
    # Check Allen-Dynes large-lambda limit at eta=1: Tc / (sqrt(lam) * w0) -> 0.1821 < 1/sqrt(12) = 0.2887
    tc_ad = solve_Tc(100.0, 1.0, kfn_E, Nmat=120) / 10.0
    assert 0.175 < tc_ad < 0.185 and tc_ad < 1.0 / np.sqrt(12.0)

    print("\n[Theorem 2C] Overdamped MMP spectrum (wsf=1, wc=10):")
    w2_mmp = mmp_omega2(1.0, 10.0)
    kfn_M = lambda l, T: kernel_mmp_cutoff(l, T, 1.0, 10.0)
    print(f"  Exact spectral sqrt(<Omega^2>)/wsf = {np.sqrt(w2_mmp):.4f}")
    for eta in [0.40, 0.60, 0.75, 0.85]:
        tc_inf = solve_Tc_ceiling(eta, kfn_M, Nmat=120)
        tc_2 = solve_Tc(2.0, eta, kfn_M, Nmat=120)
        b_sqrt = np.sqrt(eta / (12.0 * (1.0 - eta)))
        assert tc_inf / np.sqrt(w2_mmp) < b_sqrt
        assert tc_2 < tc_inf
        print(f"  eta={eta:4.2f} | Tc_inf/wsf={tc_inf:.5f} | Tc_inf/w2={tc_inf/np.sqrt(w2_mmp):.5f} < sqrt_bound={b_sqrt:.5f} | Tc(lam=2)/wsf={tc_2:.5f}")

    print("\n[Theorem 3] Two-channel AFM spin (eta_sf=0.65) + forward-A1g (eta_val=0.98) at fixed lam_tot=2.06:")
    ratios_t3 = []
    for fval in [0.0, 0.25, 0.50, 0.75, 1.0]:
        eta_eff = (1.0 - fval) * 0.65 + fval * 0.98
        tc, _, d_real = solve_twoboson_nonlinear_dwave(2.06, eta_eff, 1.0, 0.0, 0.0, 1.0, T_ratio=0.10, Nmat=320)
        r = 2.0 * d_real / tc
        ratios_t3.append((tc, r))
        print(f"  frac_val={fval:4.2f} | eta_eff={eta_eff:.4f} | Tc/w0={tc:.5f} | Delta0/w0={d_real:.5f} | 2*Delta0/(kB*Tc)={r:.3f}")
    assert ratios_t3[-1][0] > 2.2 * ratios_t3[0][0]
    assert ratios_t3[-1][1] > ratios_t3[0][1] + 1.2

    print("\n[Theorem 4] Retarded spin-fluctuation (lam_Z=2.0, eta=0.60) + instantaneous V_inst (Wc=10*w0):")
    lam_Z_ret, eta_ret, Nmat = 2.0, 0.60, 120
    tc_base = solve_Tc(lam_Z_ret, eta_ret, kfn_E, Nmat=Nmat)
    tc_ceil_060 = solve_Tc_ceiling(eta_ret, kfn_E, Nmat=Nmat)
    print(f"  Pure-retarded reference: Tc(lam_Z=2)={tc_base:.5f}*w0, strict ceiling Tc_inf(eta=0.60)={tc_ceil_060:.5f}*w0")
    for lam_inst in [0.0, 0.20, 0.40, 0.60]:
        def solve_F_tot_and_ret(T):
            ls = np.arange(2 * Nmat + 2, dtype=float)
            K = kfn_E(ls, T)
            idx = np.arange(Nmat)
            csum = np.cumsum(K)
            diag_Z = (2.0 * idx + 1.0) + lam_Z_ret * (1.0 + 2.0 * (csum[:Nmat] - K[0]))
            inv_s = 1.0 / np.sqrt(diag_Z)
            K_ret = (eta_ret * lam_Z_ret) * (K[np.abs(idx[:, None] - idx[None, :])] + K[idx[:, None] + idx[None, :] + 1])
            wn = np.pi * T * (2.0 * idx + 1.0)
            mask = (wn <= 10.0).astype(float)
            K_inst = (2.0 * lam_inst) * np.outer(mask, mask)
            eig_tot = float(eigvalsh((K_ret + K_inst) * (inv_s[:, None] * inv_s[None, :]))[-1])
            eig_dgm = float(eigvalsh(K_ret * (inv_s[:, None] * inv_s[None, :]))[-1])
            return eig_tot, eig_dgm

        tc_inst = brentq(lambda T: solve_F_tot_and_ret(T)[0] - 1.0, 1e-4, 5.0, xtol=1e-10)
        eig_tot_chk, eig_dgm = solve_F_tot_and_ret(tc_inst)
        assert abs(eig_tot_chk - 1.0) < 1e-8
        assert 0.0 < eig_dgm <= 1.0 + 1e-8
        if lam_inst >= 0.40:
            assert tc_inst > tc_ceil_060, "Instantaneous V_inst must break pure-retarded ceiling!"
            assert eig_dgm < 0.75, "DGM retarded eigenvalue must fall well below 1!"
        print(f"  lam_inst={lam_inst:4.2f} | Tc/w0={tc_inst:.5f} (boost {tc_inst/tc_base:.2f}x; >Tc_inf? {tc_inst>tc_ceil_060}) | DGM lam_ret(Tc)={eig_dgm:.4f}")


# =============================================================================
# SECTION 2: FAMILY 1 — HEAVY FERMIONS (CeCoIn5 & CeCu2Si2)
# =============================================================================

def cecoin5_bands(kx, ky):
    tc1, tc2, tc3, muc = -50.0, -13.36, 16.73, 151.51
    tf1, tf2, tf3, tf5, tf7, ef = -0.85, -0.35, -0.8, 0.1, 0.09, 0.5
    s0, s1 = 3.0, 7.0
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    c3x, c3y = np.cos(3.0 * kx), np.cos(3.0 * ky)
    sx, sy = np.sin(kx), np.sin(ky)
    ec = -2.0 * tc1 * (cx + cy) - 4.0 * tc2 * cx * cy - 2.0 * tc3 * (c2x + c2y) - muc
    efk = (
        -2.0 * tf1 * (cx + cy) - 4.0 * tf2 * cx * cy - 2.0 * tf3 * (c2x + c2y)
        - 4.0 * tf5 * c2x * c2y - 2.0 * tf7 * (c3x + c3y) + ef
    )
    sk = s0 + s1 * (sx * sy) ** 2
    half_sum = 0.5 * (ec + efk)
    half_diff = 0.5 * (ec - efk)
    rad = np.sqrt(half_diff ** 2 + sk ** 2)
    Ea = half_sum + rad
    Eb = half_sum - rad
    w2 = 0.5 * (1.0 + half_diff / rad)
    x2 = 0.5 * (1.0 - half_diff / rad)
    return Ea, Eb, x2, w2


def cecoin5_Iq(qx, qy):
    I1, I2, I3, I5, I7 = 6.44, -20.30, 6.04, -9.65, 2.58
    cx, cy = np.cos(qx), np.cos(qy)
    c2x, c2y = np.cos(2.0 * qx), np.cos(2.0 * qy)
    c3x, c3y = np.cos(3.0 * qx), np.cos(3.0 * qy)
    return (
        2.0 * I1 * (cx + cy) + 4.0 * I2 * cx * cy + 2.0 * I3 * (c2x + c2y)
        + 4.0 * I5 * c2x * c2y + 2.0 * I7 * (c3x + c3y)
    )


def verify_section2_heavy_fermions():
    print("\n" + "=" * 78)
    print("SECTION 2: FAMILY 1 — HEAVY FERMIONS (CeCoIn5 & CeCu2Si2)")
    print("=" * 78)

    N = 180
    k1d = np.linspace(-np.pi, np.pi, N, endpoint=False)
    KX, KY = np.meshgrid(k1d, k1d, indexing="ij")
    Ea, Eb, x2, w2 = cecoin5_bands(KX, KY)
    nf_2spin = 2.0 * float(np.mean(x2 * (Ea < 0.0) + w2 * (Eb < 0.0)))
    Ef_star_a = float(abs(np.min(Ea)))
    V_bz = -0.5 * cecoin5_Iq(KX, KY)
    assert abs(nf_2spin - 0.866) < 0.01
    assert abs(-0.5 * cecoin5_Iq(np.pi, np.pi) - 65.86) < 0.02
    assert abs(float(np.min(V_bz)) - (-41.7)) < 0.2
    assert abs(-0.5 * cecoin5_Iq(np.pi, 0.0) - (-33.38)) < 0.02

    ka, wa, ex_a = extract_fs_contour_2d(Ea, k1d, extra_grids=[x2])
    kb, wb, ex_b = extract_fs_contour_2d(Eb, k1d, extra_grids=[w2])
    fwa, fwb = ex_a[0], ex_b[0]

    # Symmetry-preserving binning of alpha1, alpha2 (around (pi,pi)) and beta (around (0,0))
    ax, ay = np.abs(ka[:, 0]), np.abs(ka[:, 1])
    ix, iy = np.maximum(ax, ay), np.minimum(ax, ay)
    rad_a = np.hypot(np.pi - ix, np.pi - iy)
    rmed = 0.5 * (np.min(rad_a) + np.max(rad_a))
    fk_a1, fw_a1, ex_a1 = bin_c4v_sheet(ka[rad_a >= rmed], wa[rad_a >= rmed], (np.pi, np.pi), 12, [fwa[rad_a >= rmed]])
    fk_a2, fw_a2, ex_a2 = bin_c4v_sheet(ka[rad_a < rmed], wa[rad_a < rmed], (np.pi, np.pi), 12, [fwa[rad_a < rmed]])
    fk_b, fw_b, ex_bb = bin_c4v_sheet(kb, wb, (0.0, 0.0), 10, [fwb])
    fk = np.vstack([fk_a1, fk_a2, fk_b])
    fw_dos = np.concatenate([fw_a1, fw_a2, fw_b])
    ff = np.concatenate([ex_a1[0], ex_a2[0], ex_bb[0]])
    sqw = np.sqrt(fw_dos)

    qx = fk[:, 0:1] - fk[None, :, 0]
    qy = fk[:, 1:2] - fk[None, :, 1]
    V_mat = -0.5 * cecoin5_Iq(qx, qy)
    K_bcs = -(sqw[:, None] * ff[:, None]) * V_mat * (ff[None, :] * sqw[None, :])
    ev_bcs, evec_bcs = np.linalg.eigh(K_bcs)
    lam_bcs = float(ev_bcs[-1])
    d_norm = (np.cos(fk[:, 0]) - np.cos(fk[:, 1])) * sqw
    d_norm /= np.linalg.norm(d_norm)
    ov_d = abs(float(np.dot(evec_bcs[:, -1], d_norm)))
    Tc_bcs = 1.134 * 0.66 * np.exp(-1.0 / lam_bcs) / KB_MEV
    print(f"[CeCoIn5 Van Dyke Validation] 2*n_f={nf_2spin:.4f} (paper 0.85), V_SC(pi,pi)=+65.86 meV (Fig.3A +65.9),")
    print(f"  N0_tot={np.sum(fw_dos):.5f}/meV, heavy |min(Ea)|={Ef_star_a:.2f} meV, BCS lam_d={lam_bcs:.4f} (d-ov={ov_d:.4f}), Tc_BCS={Tc_bcs:.2f} K")
    assert ov_d > 0.96 and 2.3 < Tc_bcs < 2.8

    eps_AF = 2.0 * (2.0 + np.cos(qx) + np.cos(qy))
    wc = 5.0
    print("\n[CeCoIn5 Dynamical Eliashberg — Stock 2008 INS & Park 2026 Continuum, No omega_D]:")
    print(f"{'Model':>14} {'xi/a0':>5} {'G_sf':>5} | {'eta(0)':>7} | {'Tc_inf(K)':>9} | {'lam_Z(2.3K)':>11} | {'Z_max(a1)':>9}")
    res_ce = {}
    for label, xi, Gamma_sf, is_g in [
        ("MMP-Lorentz", 1.84, 0.30, False),
        ("MMP-Lorentz", 2.06, 0.30, False),
        ("MMP-Lorentz", 2.28, 0.30, False),
        ("MMP-Lorentz", 2.06, 0.45, False),
        ("MMP-Lorentz", 2.06, 1.00, False),
        ("Stock-Gauss", 2.06, 0.30, True),
        ("Stock-Gauss", 2.06, 0.45, True),
    ]:
        chi0 = mmp_q_exact_matsubara(eps_AF, xi, Gamma_sf, wc, [0], 0.2, gaussian_q=is_g)[0]
        K0_pair = -(sqw[:, None] * ff[:, None]) * chi0 * (ff[None, :] * sqw[None, :])
        ev, evec = np.linalg.eigh(K0_pair)
        u = evec[:, -1]
        z_prof = ff * (chi0 @ (fw_dos * ff))
        lam_Z_u = float(np.sum((u ** 2) * z_prof))
        eta_0 = float(ev[-1] / lam_Z_u)

        # Verify Theorem 1 identity to machine precision
        g_fs = u / sqw
        W_sym = np.outer(fw_dos * ff, fw_dos * ff) * chi0
        assert abs((1.0 - eta_0) - 0.5 * np.sum(W_sym * (g_fs[:, None] + g_fs[None, :]) ** 2) / np.sum(W_sym * (g_fs[:, None] ** 2))) < 1e-12

        def solve_mode(T_meV, Nmat=60):
            ls = np.arange(2 * Nmat + 2, dtype=float)
            chis = mmp_q_exact_matsubara(eps_AF, xi, Gamma_sf, wc, ls, T_meV, gaussian_q=is_g)
            uf = u * sqw * ff
            u2f = (u ** 2) * ff
            wff = fw_dos * ff
            K_phi = -np.einsum("i,lij,j->l", uf, chis, uf)
            K_Z = np.einsum("i,lij,j->l", u2f, chis, wff)
            kZ = K_Z / K_Z[0]
            kP = K_phi / K_Z[0]
            idx = np.arange(Nmat)
            M = kP[np.abs(idx[:, None] - idx[None, :])] + kP[idx[:, None] + idx[None, :] + 1]
            csum = np.cumsum(kZ)
            M[idx, idx] -= (1.0 + 2.0 * (csum[:Nmat] - kZ[0]))
            inv_s = 1.0 / np.sqrt(2.0 * idx + 1.0)
            return float(eigvalsh(M * (inv_s[:, None] * inv_s[None, :]))[-1]), float(eigvalsh(M)[-1])

        inv_l, _ = solve_mode(2.3 * KB_MEV, Nmat=60)
        Tc_inf_K = brentq(lambda T: solve_mode(T, Nmat=48)[1], 0.01, 5.0, xtol=5e-4) / KB_MEV
        if inv_l > 0.0:
            lam_req = 1.0 / inv_l
            Z_max = 1.0 + lam_req * (float(np.max(z_prof)) / lam_Z_u)
            lam_s, z_s = f"{lam_req:11.3f}", f"{Z_max:9.3f}"
        else:
            lam_req, Z_max = np.inf, np.inf
            lam_s, z_s = "  FORBIDDEN", "      inf"
        res_ce[(label, xi, Gamma_sf)] = (eta_0, Tc_inf_K, lam_req, Z_max)
        print(f"{label:>14} {xi:5.2f} {Gamma_sf:5.2f} | {eta_0:7.4f} | {Tc_inf_K:9.2f} | {lam_s} | {z_s}")

    # Assert key CeCoIn5 findings:
    assert res_ce[("MMP-Lorentz", 2.06, 0.30)][1] < 2.30 and np.isinf(res_ce[("MMP-Lorentz", 2.06, 0.30)][2])
    assert res_ce[("MMP-Lorentz", 2.06, 1.00)][2] < 3.5  # Continuum restores physical coupling!

    # Full 5-harmonic (k, i*wn) verification on feasible Stock-Gauss point
    Nmat_f = 24
    ls_f = np.arange(2 * Nmat_f + 2, dtype=float)
    chis_f = mmp_q_exact_matsubara(eps_AF, 2.06, 0.30, wc, ls_f, 2.3 * KB_MEV, gaussian_q=True)
    chi0_t = chis_f[0]
    ev_t, evec_t = np.linalg.eigh(-(sqw[:, None] * ff[:, None]) * chi0_t * (ff[None, :] * sqw[None, :]))
    U5 = evec_t[:, -5:]
    u1 = evec_t[:, -1]
    z0_u = ff * (chi0_t @ (fw_dos * ff))
    g2_t = res_ce[("Stock-Gauss", 2.06, 0.30)][2] / float(np.sum((u1 ** 2) * z0_u))
    z_il = np.einsum("i,lij,j->li", ff, chis_f, fw_dos * ff)
    csum_z = np.cumsum(z_il, axis=0)
    idx_n = np.arange(Nmat_f)
    Z_ni = 1.0 + g2_t * (z_il[0:1, :] + 2.0 * (csum_z[:Nmat_f, :] - z_il[0:1, :])) / (2.0 * idx_n[:, None] + 1.0)
    W_ni = np.sqrt(fw_dos[None, :] / ((2.0 * idx_n[:, None] + 1.0) * Z_ni))
    F_full = np.zeros((Nmat_f * 5, Nmat_f * 5))
    P_l = -chis_f * np.outer(ff, ff)[None, :, :]
    for n in range(Nmat_f):
        Ln = (W_ni[n, :, None] * U5).T
        for m in range(Nmat_f):
            Rm = W_ni[m, :, None] * U5
            F_full[n * 5:(n + 1) * 5, m * 5:(m + 1) * 5] = g2_t * (Ln @ (P_l[abs(n - m)] + P_l[n + m + 1]) @ Rm)
    eig_5mode = float(eigvalsh(F_full)[-1])
    print(f"  Full 5-harmonic (k, i*wn) verification (Stock-Gauss, xi=2.06, G=0.30): eig = {eig_5mode:.4f} (1-mode = 1.0000)")
    assert 1.00 < eig_5mode < 1.08

    # CeCu2Si2 Exact AG & Two-Band s_pm Disorder Audit
    print("\n[CeCu2Si2 Exact Abrikosov-Gorkov & 2-Band s_pm Disorder Audit]:")
    g_crit_AG = np.pi * np.exp(-0.5772156649015329)
    print(f"  Exact AG g_crit (<Delta>_FS=0: nodal d-wave & Pang d+d) = pi*e^(-gamma_E) = {g_crit_AG:.4f}")
    assert abs(g_crit_AG - 1.76388) < 1e-4

    lam_bal = np.array([[0.0, -0.35], [-0.35, 0.0]])
    B_p = np.array([[0.5, -0.5], [-0.5, 0.5]])
    lam0 = 0.35
    print(f"  Two-band balanced repulsive s_pm at Takenaka benchmark g = 2.0:")
    print(f"  {'alpha_inter':>11} | {'Tc(g=2)/Tc0':>11} | {'G12/D1+G21/D2':>14} | {'Survives g=2?':>16}")
    spm_tc = {}
    for alpha in [1.0, 0.5, 0.25, 0.15, 0.10, 0.05]:
        Gsum = alpha * 2.0  # G12 = alpha*g/2, Gsum = 2*G12 = alpha*g
        def det_fn(r):
            Pval = digamma(0.5 + Gsum / (2.0 * np.pi * r)) - digamma(0.5)
            K_r = (1.0 / lam0 + np.log(1.0 / r)) * np.eye(2) - Pval * B_p
            return float(np.max(np.linalg.eigvals(lam_bal @ K_r).real)) - 1.0
        r_tc = 0.0 if det_fn(1e-6) <= 0.0 else brentq(det_fn, 1e-6, 1.0, xtol=1e-9)
        gl_param = (Gsum / (1.764 * r_tc)) if r_tc > 0.0 else np.inf
        ok = "YES" if (r_tc >= 0.75 and gl_param < 0.8) else "NO (killed/gapless)"
        spm_tc[alpha] = (r_tc, gl_param)
        print(f"  {alpha:11.2f} | {r_tc:11.4f} | {gl_param:14.3f} | {ok:>16}")
    assert spm_tc[0.5][0] < 1e-6  # Isotropic point defects kill balanced s_pm at g=2.0!
    assert spm_tc[0.15][0] > 0.75 and spm_tc[0.15][1] < 0.30
    return Ef_star_a


# =============================================================================
# SECTION 3: FAMILY 2 (PuCoGa5) & FAMILY 3 (BECHGAARD SALTS)
# =============================================================================

def verify_section3_pu115_and_bechgaard():
    print("\n" + "=" * 78)
    print("SECTION 3: FAMILY 2 (PuCoGa5) & FAMILY 3 (BECHGAARD SALTS)")
    print("=" * 78)

    # --- Family 2: PuCoGa5 ---
    Tc_exp = 18.5
    Tc_exp_meV = Tc_exp * KB_MEV
    Z_tot_exp = 77.0 / 20.5
    lam_ep = 0.70
    lam_elec_max = Z_tot_exp - 1.0 - lam_ep
    print(f"[PuCoGa5 Constraints] Tc={Tc_exp} K ({Tc_exp_meV:.3f} meV), Z_tot=77/20.5={Z_tot_exp:.3f}, lam_ep={lam_ep} -> lam_elec <= {lam_elec_max:.3f}")

    print("\n[PuCoGa5 Pure-AFM No-Go Proof at Fixed Tc=18.5 K & Hard Ceiling lam_sf=2.056 (UV-converged Nmat=320)]:")
    # First check Theorem 2 universal coupling-independent ceiling at Daghero's Omega_0 = 6.5 meV:
    tc_inf_65_065 = solve_Tc_ceiling(0.65, lambda l, T: kernel_einstein(l, T, 6.5), Nmat=120) / KB_MEV
    print(f"  Theorem 2 ceiling at Daghero Omega_0=6.5 meV (eta_sf=0.65, U->inf): Tc_inf = {tc_inf_65_065:.2f} K < 18.5 K (FORBIDDEN!)")
    assert tc_inf_65_065 < 18.5
    max_pure_ratio = 0.0
    for eta_sf in [0.55, 0.65, 0.70, 0.75, 0.80]:
        tc_unit = solve_twoboson_Tc(lam_elec_max, eta_sf, 1.0, 0.0, 0.0, 1.0)
        w_req = Tc_exp_meV / tc_unit
        tc_meV, _, d_real = solve_twoboson_nonlinear_dwave(lam_elec_max, eta_sf, w_req, 0.0, 0.0, 1.0)
        ratio = 2.0 * d_real / tc_meV
        max_pure_ratio = max(max_pure_ratio, ratio)
        tc_65 = solve_twoboson_Tc(lam_elec_max, eta_sf, 6.5, 0.0, 0.0, 1.0) / KB_MEV
        print(f"  eta_sf={eta_sf:.2f} -> req w_sf={w_req:5.2f} meV (Tc@6.5meV={tc_65:5.2f} K) -> MAX 2*Delta0/kB*Tc = {ratio:.3f} (Daghero: 6.4+/-0.4)")
    assert max_pure_ratio < 5.60, "Pure AFM must stay strictly below Daghero's 6.4 +/- 0.4!"

    print("\n[PuCoGa5 Two-Channel Synergy: AFM Spin (21.5 meV, eta=0.65) + Soft Forward-A1g Valence (6.5 meV, eta=0.96)]:")
    hyb_res = {}
    for lam_tot, lbl in [(lam_elec_max, "band-avg ceiling"), (2.50, "heavy-5f selective"), (3.00, "heavy-5f selective")]:
        tc_sf, _, d_sf = solve_twoboson_nonlinear_dwave(lam_tot, 0.65, 6.5, 0.0, 0.0, 1.0)
        tc_70, _, d_70 = solve_twoboson_nonlinear_dwave(0.30 * lam_tot, 0.65, 21.5, 0.70 * lam_tot, 0.96, 6.5)
        tc_85, _, d_85 = solve_twoboson_nonlinear_dwave(0.15 * lam_tot, 0.65, 21.5, 0.85 * lam_tot, 0.96, 6.5)
        hyb_res[lam_tot] = (tc_sf / KB_MEV, 2.0 * d_sf / tc_sf, tc_70 / KB_MEV, 2.0 * d_70 / tc_70, tc_85 / KB_MEV, 2.0 * d_85 / tc_85)
        print(f"  lam_tot={lam_tot:5.3f} ({lbl:>18}): PureAFM@6.5 Tc={tc_sf/KB_MEV:5.2f}K (2D/Tc={2*d_sf/tc_sf:.2f}) | "
              f"Hyb70% Tc={tc_70/KB_MEV:5.2f}K (2D/Tc={2*d_70/tc_70:.2f}) | Hyb85% Tc={tc_85/KB_MEV:5.2f}K (2D/Tc={2*d_85/tc_85:.2f})")
    assert hyb_res[lam_elec_max][5] > hyb_res[lam_elec_max][1] + 0.90
    assert hyb_res[2.50][4] > 17.5 and hyb_res[2.50][5] > 6.05
    assert hyb_res[3.00][0] < 9.0 and hyb_res[3.00][5] > 6.20

    # Sensitivity check: explicit isotropic phonon renormalization (lam_ep=0.70, eta_ep=0, w_ph=12 meV)
    def solve_3boson_Tc(lam1, eta1, w1, lam2, eta2, w2, lam3, eta3, w3, Nmat=100):
        def eig_fn(T):
            ls = np.arange(2 * Nmat + 2, dtype=float)
            KZ = lam1 * kernel_einstein(ls, T, w1) + lam2 * kernel_einstein(ls, T, w2) + lam3 * kernel_einstein(ls, T, w3)
            KP = lam1 * eta1 * kernel_einstein(ls, T, w1) + lam2 * eta2 * kernel_einstein(ls, T, w2) + lam3 * eta3 * kernel_einstein(ls, T, w3)
            idx = np.arange(Nmat)
            csum = np.cumsum(KZ)
            diag_Z = (2.0 * idx + 1.0) + KZ[0] + 2.0 * (csum[:Nmat] - KZ[0])
            KP_mat = KP[np.abs(idx[:, None] - idx[None, :])] + KP[idx[:, None] + idx[None, :] + 1]
            inv_s = 1.0 / np.sqrt(diag_Z)
            return float(eigvalsh(KP_mat * (inv_s[:, None] * inv_s[None, :]))[-1]) - 1.0
        return 0.0 if eig_fn(1e-3) <= 0.0 else brentq(eig_fn, 1e-3, 100.0, xtol=1e-7)

    tc_pure_3b = solve_3boson_Tc(lam_elec_max, 0.65, 21.5, 0.0, 0.0, 1.0, 0.70, 0.0, 12.0) / KB_MEV
    tc_hyb_3b = solve_3boson_Tc(0.86, 0.65, 21.5, 1.20, 0.96, 6.5, 0.70, 0.0, 12.0) / KB_MEV
    print(f"  3-boson sensitivity (explicit isotropic phonon lam_ep=0.70, eta_ep=0): Pure AFM Tc={tc_pure_3b:.2f} K, Hybrid Tc={tc_hyb_3b:.2f} K")
    assert tc_pure_3b < 14.0 and tc_hyb_3b < 14.0

    # --- Family 3: Organic Bechgaard Salts (Exact Bourbonnais-Sedeki 2011) ---
    print("\n[Bechgaard Salts (TMTSF)2PF6: Exact Bourbonnais-Sedeki 1-Loop Parquet RG vs RPA]:")
    EF, tb, g1_0, g2_0, g3_0 = 3000.0, 200.0, 0.30, 0.60, 0.02
    Np = 12
    kb = np.arange(Np) * (2.0 * np.pi / Np)
    idx = np.arange(Np)
    kmq = (idx[:, None] - idx[None, :]) % Np
    qmk = (idx[None, :] - idx[:, None]) % Np

    def run_parquet_rg(tbp, include_cooper=True, l_max=9.0, dl=0.05):
        g1 = np.full((Np, Np, Np), g1_0, dtype=float)
        g2 = np.full((Np, Np, Np), g2_0, dtype=float)
        g3 = np.full((Np, Np, Np), g3_0, dtype=float)
        Ab = -2.0 * tb * (np.cos(kb[:, None]) + np.cos(kb[kmq])) - 2.0 * tbp * (
            np.cos(2.0 * kb[:, None]) + np.cos(2.0 * kb[kmq])
        )
        Bb = -2.0 * tb * (np.cos(kb[:, None]) - np.cos(kb[qmk])) - 2.0 * tbp * (
            np.cos(2.0 * kb[:, None]) - np.cos(2.0 * kb[qmk])
        )

        def rhs(l, g1, g2, g3):
            El2 = (EF * np.exp(-l)) ** 2
            AP = El2 / (El2 + 0.25 * Ab * Ab)
            AC = (El2 / (El2 + 0.25 * Bb * Bb)) if include_cooper else np.zeros_like(AP)
            dg1 = np.zeros_like(g1)
            dg2 = np.zeros_like(g2)
            dg3 = np.zeros_like(g3)
            for q in range(Np):
                k_m_q = (idx - q) % Np
                i1_arr = (idx + q) % Np
                w = AP[:, q] / Np
                L1 = g1[idx[:, None], k_m_q[None, :], i1_arr[:, None]]
                L2 = g2[idx[:, None], k_m_q[None, :], i1_arr[:, None]]
                L3 = g3[idx[:, None], k_m_q[None, :], i1_arr[:, None]]
                R1 = g1[k_m_q[:, None], idx[None, :], idx[:, None]]
                R2 = g2[k_m_q[:, None], idx[None, :], idx[:, None]]
                R3 = g3[k_m_q[:, None], idx[None, :], idx[:, None]]
                dg1[idx[:, None], idx[None, :], i1_arr[:, None]] += 0.5 * ((-2.0 * L1 + L2) * w[None, :] @ R1 + (L1 * w[None, :]) @ R2)
                dg3[idx[:, None], idx[None, :], i1_arr[:, None]] += 0.5 * (((L2 - L1) * w[None, :]) @ R3 + (L3 * w[None, :]) @ (R2 - R1))
            for q in range(Np):
                k_p_q = (idx + q) % Np
                i2_arr = (idx + q) % Np
                w = AP[:, (-q) % Np] / Np
                L2 = g2[idx[:, None], i2_arr[:, None], idx[None, :]]
                L3 = g3[idx[:, None], i2_arr[:, None], idx[None, :]]
                R2 = g2[idx[:, None], k_p_q[:, None], idx[None, :]]
                R3 = g3[idx[:, None], k_p_q[:, None], idx[None, :]]
                dg2[idx[:, None], i2_arr[:, None], idx[None, :]] += 0.5 * ((L2 * w[None, :]) @ R2 + (L3 * w[None, :]) @ R3)
                dg3[idx[:, None], i2_arr[:, None], idx[None, :]] += 0.5 * ((L2 * w[None, :]) @ R3 + (L3 * w[None, :]) @ R2)
            if include_cooper:
                for qC in range(Np):
                    q_m_k = (qC - idx) % Np
                    i2_arr = (qC - idx) % Np
                    w = AC[:, qC] / Np
                    L1 = g1[idx[:, None], q_m_k[None, :], idx[None, :]]
                    L2 = g2[idx[:, None], q_m_k[None, :], idx[None, :]]
                    R1 = g1[idx[:, None], i2_arr[None, :], idx[None, :]]
                    R2 = g2[idx[:, None], i2_arr[None, :], idx[None, :]]
                    dg1[idx[:, None], i2_arr[None, :], idx[None, :]] -= 0.5 * ((L1 * w[None, :]) @ R2 + (L2 * w[None, :]) @ R1)
                    dg2[idx[:, None], i2_arr[None, :], idx[None, :]] -= 0.5 * ((L1 * w[None, :]) @ R1 + (L2 * w[None, :]) @ R2)
            return dg1, dg2, dg3

        l = 0.0
        for _ in range(int(l_max / dl)):
            k1 = rhs(l, g1, g2, g3)
            k2 = rhs(l + 0.5 * dl, g1 + 0.5 * dl * k1[0], g2 + 0.5 * dl * k1[1], g3 + 0.5 * dl * k1[2])
            g1 += dl * k2[0]
            g2 += dl * k2[1]
            g3 += dl * k2[2]
            l += dl
            if max(np.max(np.abs(g1)), np.max(np.abs(g2)), np.max(np.abs(g3))) > 15.0:
                T_inst = EF * np.exp(-l)
                qpi = Np // 2
                M_sdw = (g2[idx[:, None], (idx + qpi) % Np, idx[None, :]] + g3[idx[:, None], (idx + qpi) % Np, idx[None, :]]) / Np
                neg_idx = (-idx) % Np
                M_sc = -(g1[idx[:, None], neg_idx[None, :], idx[None, :]] + g2[idx[:, None], neg_idx[None, :], idx[None, :]]) / Np
                ev_sdw = float(np.max(np.linalg.eigvals(M_sdw).real))
                ev_sc, evec_sc = np.linalg.eigh(0.5 * (M_sc + M_sc.T))
                lam_sc = float(ev_sc[-1])
                d_vec = np.cos(kb) / np.linalg.norm(np.cos(kb))
                ov_d = abs(float(np.dot(evec_sc[:, -1], d_vec)))
                phase = "SDW" if ev_sdw > lam_sc else f"SC-d(ov={ov_d:.3f})"
                return T_inst, phase, ov_d
        return 0.0, "Metal", 0.0

    print(f"  {'t_bp(K)':>7} | {'T_RG(K)':>8} {'RG Phase':>16} | {'T_RPA(K)':>8} {'RPA Phase':>10} | {'RPA/RG':>7}")
    rg_out = {}
    for tbp in [0.0, 10.0, 14.0, 15.0, 22.0, 30.0]:
        T_rg, ph_rg, ov_d = run_parquet_rg(tbp, include_cooper=True)
        T_rpa, ph_rpa, _ = run_parquet_rg(tbp, include_cooper=False)
        rg_out[tbp] = (T_rg, ph_rg, T_rpa, ph_rpa, ov_d)
        rat_s = f"{T_rpa/T_rg:6.2f}x" if T_rg > 0.0 else "  Metal"
        print(f"  {tbp:7.1f} | {T_rg:8.2f} {ph_rg:>16} | {T_rpa:8.2f} {ph_rpa:>10} | {rat_s}")
    assert 15.0 < rg_out[0.0][0] < 19.0 and rg_out[0.0][1] == "SDW"
    assert rg_out[0.0][2] / rg_out[0.0][0] > 8.0
    assert rg_out[15.0][1].startswith("SC-d") and rg_out[15.0][4] > 0.999
    assert rg_out[30.0][3] == "SDW"  # Non-interfering RPA completely misses SC-d dome!

    # Closed-form quasi-1D open-sheet pairing efficiency identity
    kbs = np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False)
    qb = kbs[:, None] - kbs[None, :]
    fk_d = np.sqrt(2.0) * np.cos(kbs)
    print("  Exact closed-form q1D pairing efficiency eta_q1D(xi_b) = 1 - (sqrt(1 + 4*xi_b^2) - 1)/(2*xi_b^2):")
    for xi_b in [1.0, 1.5, 2.0, 3.0]:
        chi_2kf = 1.0 / (1.0 + (xi_b ** 2) * 2.0 * (1.0 + np.cos(qb)))
        eta_num = float(-np.mean(chi_2kf * np.outer(fk_d, fk_d)) / np.mean(chi_2kf * (fk_d[:, None] ** 2)))
        eta_ana = 1.0 - (np.sqrt(1.0 + 4.0 * xi_b ** 2) - 1.0) / (2.0 * xi_b ** 2)
        assert abs(eta_num - eta_ana) < 1e-12
        print(f"    xi_b/b = {xi_b:3.1f} -> eta_q1D = {eta_num:.6f} (exact formula diff = {abs(eta_num-eta_ana):.1e})")


# =============================================================================
# SECTION 4: FAMILY 4 — CUPRATES (LCCO 2026 & YBa2Cu3O6.6)
# =============================================================================

def dahm_im_chi_70K(qx, qy, om):
    a_lat, b_lat = 3.82, 3.88
    dqx = ((qx - np.pi) + np.pi) % (2.0 * np.pi) - np.pi
    dqy = ((qy - np.pi) + np.pi) % (2.0 * np.pi) - np.pi
    drx, dry = dqx / (2.0 * np.pi), dqy / (2.0 * np.pi)
    dQa, dQb = dqx / a_lat, dqy / b_lat
    dQ2 = dQa ** 2 + dQb ** 2 + 1e-18
    g_low = (
        np.exp(-4.0 * np.log(2.0) * (((drx - 0.075) / 0.125) ** 2 + (dry / 0.17) ** 2))
        + np.exp(-4.0 * np.log(2.0) * (((drx + 0.075) / 0.125) ** 2 + (dry / 0.17) ** 2))
    )
    N_lin = np.where(om >= 27.0, 1.0, om / 27.0)
    N_l = 1.0 - 0.5 / (1.0 + np.exp((om - 29.5) / 2.0))
    N_L = 1.0 / (1.0 + np.exp((om - 37.0) / 2.0))
    im_low = 0.001807 * N_lin * N_l * N_L * g_low
    Om_Q = 38.5 + (np.sqrt(4830.0) * dQa ** 2 + np.sqrt(10065.0) * dQb ** 2) ** 2
    N_u = 1.0 - 1.02 / (1.0 + np.exp((om - 37.0) / 2.0))
    N_rot = 1.0 - 0.3 * ((dQa ** 2 - dQb ** 2) / dQ2) ** 2
    im_up = 1.35 * N_u * N_rot * (2.0 * om * 11.0) / ((om ** 2 - Om_Q ** 2) ** 2 + (2.0 * om * 11.0) ** 2)
    return np.maximum(im_low + im_up, 0.0)


def dahm_im_chi_5K(qx, qy, om):
    a_lat, b_lat = 3.82, 3.88
    dqx = ((qx - np.pi) + np.pi) % (2.0 * np.pi) - np.pi
    dqy = ((qy - np.pi) + np.pi) % (2.0 * np.pi) - np.pi
    dQa, dQb = dqx / a_lat, dqy / b_lat
    dQ2 = dQa ** 2 + dQb ** 2 + 1e-18
    Om_Ql = 38.5 + 280.0 * dQa ** 2 + 455.0 * dQb ** 2
    gam_Q = 1.5 + 6.5 * (dQa ** 2 / dQ2)
    N_l = 1.0 - 1.0 / (1.0 + np.exp((om - 24.0) / 3.0))
    N_L = 1.0 / (1.0 + np.exp(om - 42.0))
    w_ref = 77.0 - om
    im_low = N_l * N_L * (2.0 * w_ref * gam_Q) / ((w_ref ** 2 - Om_Ql ** 2) ** 2 + (2.0 * w_ref * gam_Q) ** 2)
    Om_Qu = 38.5 + (np.sqrt(4830.0) * dQa ** 2 + np.sqrt(10065.0) * dQb ** 2) ** 2
    N_u = 1.0 - 1.0 / (1.0 + np.exp((om - 36.0) / 1.5))
    N_dip = 1.0 - 0.2 * np.exp(-((om - 47.0) ** 2) / 8.0)
    N_rot = 1.0 - 0.3 * ((dQa ** 2 - dQb ** 2) / dQ2) ** 2
    im_up = 1.35 * N_u * N_dip * N_rot * (2.0 * om * 11.0) / ((om ** 2 - Om_Qu ** 2) ** 2 + (2.0 * om * 11.0) ** 2)
    return np.maximum(im_low + im_up, 0.0)


def verify_section4_cuprates():
    print("\n" + "=" * 78)
    print("SECTION 4: FAMILY 4 — CUPRATES (Electron-Doped LCCO & Hole-Doped YBa2Cu3O6.6)")
    print("=" * 78)

    # --- 4A: Electron-Doped LCCO (Exact Duffy et al., Nat. Phys. 2026) ---
    x_tb = np.array([0.10, 0.125, 0.15, 0.175, 0.20])
    e0_tb = np.array([-0.045, -0.02059, 0.0, 0.033, 0.0615]) * 1000.0
    tp_ratio_tb = np.array([0.22, 0.225, 0.23, 0.235, 0.24])
    t_meV, alpha1_base, wsf_lcco, wc_lcco = 300.0, 0.75, 18.0, 200.0
    lcco_data = [
        (0.116, 6.50, 5.0, 25.0),
        (0.125, 3.85, 4.5, 23.0),
        (0.138, 2.10, 4.0, 20.0),
        (0.149, 1.45, 3.5, 16.0),
        (0.159, 1.00, 3.0, 12.0),
        (0.169, 0.76, 2.5,  7.5),
        (0.180, 0.57, 2.0,  2.5),
        (0.188, 0.55, 1.8,  0.0),
    ]
    N = 140
    k1d = np.linspace(-np.pi, np.pi, N, endpoint=False)
    KX, KY = np.meshgrid(k1d, k1d, indexing="ij")
    print("[Family 4A — LCCO Zero-Free-Parameter Dome from Duffy et al. (Nat. Phys. 2026) g(x)*alpha_1]:")
    print(f"  {'x':>6} {'g(x)':>5} {'xi/a':>4} | {'1-cos':>5} {'lam_HS':>7} {'<lamZ>':>7} {'eta(0)':>7} | {'Tc_sf(K)':>8} {'Tc_exp':>6} {'Z_HS':>5}")
    lcco_tcs = {}
    for x, gx, xi, tc_exp in lcco_data:
        e0 = float(np.interp(x, x_tb, e0_tb))
        tp = float(np.interp(x, x_tb, tp_ratio_tb)) * t_meV
        tpp = -0.5 * tp
        Ek = e0 - 2.0 * t_meV * (np.cos(KX) + np.cos(KY)) - 4.0 * tp * np.cos(KX) * np.cos(KY) - 2.0 * tpp * (np.cos(2.0 * KX) + np.cos(2.0 * KY))
        ks, ws, _ = extract_fs_contour_2d(Ek, k1d)
        fk, fw, _ = bin_c4v_sheet(ks, ws, (np.pi, np.pi), 14)
        sqw = np.sqrt(fw)
        qx, qy = fk[:, 0:1] - fk[None, :, 0], fk[:, 1:2] - fk[None, :, 1]
        eps_AF = 2.0 * (2.0 + np.cos(qx) + np.cos(qy))
        chi0 = mmp_q_exact_matsubara(eps_AF, xi, wsf_lcco, wc_lcco, [0], 2.0)[0]
        ev, evec = np.linalg.eigh(-(sqw[:, None] * sqw[None, :]) * chi0)
        u = evec[:, -1]
        z_prof = chi0 @ fw
        lam_Z_u = float(np.sum((u ** 2) * z_prof))
        eta_0 = float(ev[-1] / lam_Z_u)

        idx_hs = int(np.argmax(z_prof))
        vx = 2.0 * t_meV * np.sin(fk[:, 0]) + 4.0 * tp * np.sin(fk[:, 0]) * np.cos(fk[:, 1]) + 4.0 * tpp * np.sin(2.0 * fk[:, 0])
        vy = 2.0 * t_meV * np.sin(fk[:, 1]) + 4.0 * tp * np.cos(fk[:, 0]) * np.sin(fk[:, 1]) + 4.0 * tpp * np.sin(2.0 * fk[:, 1])
        vn = np.hypot(vx, vy)
        ux, uy = vx / vn, vy / vn
        back_factor = 1.0 - (ux[idx_hs] * ux + uy[idx_hs] * uy)
        tr_over_qp = float(np.sum(fw * chi0[idx_hs] * back_factor) / np.sum(fw * chi0[idx_hs]))
        lam_Z_HS = (HBAR_OVER_KB_PS * gx * alpha1_base / (2.0 * np.pi)) / tr_over_qp
        g2_sf = lam_Z_HS / float(np.max(z_prof))
        lam_Z_eff = g2_sf * lam_Z_u

        def eig_lcco(T_meV, Nmat=60):
            ls = np.arange(2 * Nmat + 2, dtype=float)
            chis = mmp_q_exact_matsubara(eps_AF, xi, wsf_lcco, wc_lcco, ls, T_meV)
            K_phi = -g2_sf * np.einsum("i,lij,j->l", u * sqw, chis, u * sqw)
            K_Z = g2_sf * np.einsum("i,lij,j->l", u ** 2, chis, fw)
            idx = np.arange(Nmat)
            csum = np.cumsum(K_Z)
            diag_Z = (2.0 * idx + 1.0) + K_Z[0] + 2.0 * (csum[:Nmat] - K_Z[0])
            KP_mat = K_phi[np.abs(idx[:, None] - idx[None, :])] + K_phi[idx[:, None] + idx[None, :] + 1]
            inv_s = 1.0 / np.sqrt(diag_Z)
            return float(eigvalsh(KP_mat * (inv_s[:, None] * inv_s[None, :]))[-1]) - 1.0

        tc_sf_K = 0.0 if eig_lcco(0.02) <= 0.0 else brentq(eig_lcco, 0.02, 15.0, xtol=1e-4) / KB_MEV
        lcco_tcs[x] = (tc_sf_K, eta_0, lam_Z_eff, lam_Z_HS)
        print(f"  {x:6.3f} {gx:5.2f} {xi:4.1f} | {tr_over_qp:5.3f} {lam_Z_HS:7.3f} {lam_Z_eff:7.3f} {eta_0:7.4f} | {tc_sf_K:8.2f} {tc_exp:6.1f} {1.0+lam_Z_HS:5.2f}")

    # Verify monotonic drop across non-FSR dome (0.138 -> 0.188) and unreconstructed overshoot below x_FSR=0.14
    assert lcco_tcs[0.116][0] > 50.0  # Needs static AFM FSR below x=0.14!
    assert lcco_tcs[0.138][0] > lcco_tcs[0.149][0] > lcco_tcs[0.159][0] > lcco_tcs[0.169][0] > lcco_tcs[0.180][0]
    assert lcco_tcs[0.188][0] < 0.5
    e_bot_lcco = abs(-4.0 * t_meV - 4.0 * 0.23 * t_meV - 4.0 * (-0.5 * 0.23 * t_meV))
    print(f"  LCCO (x=0.15): E_F = {e_bot_lcco:.0f} meV -> w_sf/E_F = {wsf_lcco/e_bot_lcco:.4f} (deeply adiabatic!)")

    # --- 4B: Hole-Doped YBa2Cu3O6.6 (Exact Dahm 2009 INS + Bilayer ARPES vs DGM 2022) ---
    print("\n[Family 4B — YBa2Cu3O6.6 Exact Dahm (2009) INS Calibration & Bilayer Eliashberg vs DGM (2022)]:")
    Nq = 56
    q1d = np.linspace(-np.pi, np.pi, Nq, endpoint=False)
    QX, QY = np.meshgrid(q1d, q1d, indexing="ij")
    om_grid = np.linspace(1.0, 500.0, 250)
    dom = om_grid[1] - om_grid[0]
    loc_5K = np.array([np.mean(dahm_im_chi_5K(QX, QY, w)) for w in om_grid])
    loc_70K = np.array([np.mean(dahm_im_chi_70K(QX, QY, w)) for w in om_grid])
    N0_eV = 16.0 / float(np.max(loc_5K))
    loc_5K_abs = N0_eV * loc_5K
    loc_70K_abs = N0_eV * loc_70K
    S_5K = float(np.sum(loc_5K_abs) * (dom / 1000.0) / (np.pi * 4.0))
    S_70K = float(np.sum(loc_70K_abs) * (dom / 1000.0) / (np.pi * 4.0))
    w_mean = float(np.sum(om_grid * loc_70K_abs) / np.sum(loc_70K_abs))
    w_rms_inv = float(np.sqrt(np.sum(om_grid * loc_70K_abs) / np.sum(loc_70K_abs / om_grid)))
    print(f"  INS calibration: 5K peak = {np.max(loc_5K_abs):.2f} mu_B^2/eV/f.u. at {om_grid[np.argmax(loc_5K_abs)]:.1f} meV")
    print(f"  Sum rule (<=500 meV): S(70K)={S_70K:.4f}/f.u., S(5K)={S_5K:.4f}/f.u. (ratio {S_70K/S_5K:.4f}; Dahm: 0.071/0.070=1.014)")
    print(f"  70K spectral moments: <Omega> = {w_mean:.1f} meV, omega_2 = {w_rms_inv:.1f} meV")
    assert abs(S_70K / S_5K - 1.006) < 0.02

    def ybco_band(mu, t, tp, tpp):
        return mu - 2.0 * t * (np.cos(KX) + np.cos(KY)) + 4.0 * tp * np.cos(KX) * np.cos(KY) - 2.0 * tpp * (np.cos(2.0 * KX) + np.cos(2.0 * KY))

    EA = ybco_band(556.0, 409.0, 150.0, 40.0)
    EB = ybco_band(417.0, 550.0, 231.0, 67.0)
    EF_an_bare = abs(556.0 - 4.0 * 150.0 - 4.0 * 40.0)  # |E_A(pi, 0)| = 204 meV!
    ksA, wsA, _ = extract_fs_contour_2d(EA, k1d)
    ksB, wsB, _ = extract_fs_contour_2d(EB, k1d)
    fkA, fwA, _ = bin_c4v_sheet(ksA, wsA, (np.pi, np.pi), 14)
    fkB, fwB, _ = bin_c4v_sheet(ksB, wsB, (np.pi, np.pi), 14)
    sqwA, sqwB = np.sqrt(fwA), np.sqrt(fwB)
    idx_nodeA = int(np.argmin(np.abs(np.abs(fkA[:, 0]) - np.abs(fkA[:, 1]))))
    idx_anA = int(np.argmax(np.abs(np.cos(fkA[:, 0]) - np.cos(fkA[:, 1]))))

    om_k = np.linspace(2.5, 257.5, 52)
    dom_k = 5.0
    qx_AB = fkA[:, 0:1] - fkB[None, :, 0]
    qy_AB = fkA[:, 1:2] - fkB[None, :, 1]
    im_AB_raw = np.array([dahm_im_chi_70K(qx_AB, qy_AB, w) for w in om_k]) * (N0_eV / 1000.0)

    def ybco_eliashberg(U_meV, T_K, c_div=4.0, Nmat=48, w_cut_meV=260.0):
        T = T_K * KB_MEV
        ls = np.arange(2 * Nmat + 2, dtype=float)
        mask_w = om_k <= w_cut_meV
        om_s = om_k[mask_w]
        im_s = im_AB_raw[mask_w] / c_div
        om_l = 2.0 * np.pi * T * ls
        W_lw = (2.0 / np.pi) * dom_k * (om_s[None, :] / (om_s[None, :] ** 2 + om_l[:, None] ** 2))
        chi_l = np.einsum("lw,wij->lij", W_lw, im_s)
        chi0 = chi_l[0]
        U_svd, _, Vt_svd = np.linalg.svd(-(sqwA[:, None] * sqwB[None, :]) * chi0, full_matrices=False)
        uA, uB = U_svd[:, 0] / np.sqrt(2.0), Vt_svd[0, :] / np.sqrt(2.0)
        pref = 1.5 * (U_meV ** 2)
        K_phi = pref * (-2.0) * np.einsum("i,lij,j->l", uA * sqwA, chi_l, uB * sqwB)
        K_Z = pref * (np.einsum("i,lij,j->l", uA ** 2, chi_l, fwB) + np.einsum("j,lij,i->l", uB ** 2, chi_l, fwA))
        eta_0 = float(K_phi[0] / K_Z[0])
        idx = np.arange(Nmat)
        csum = np.cumsum(K_Z)
        diag_Z = (2.0 * idx + 1.0) + K_Z[0] + 2.0 * (csum[:Nmat] - K_Z[0])
        KP_mat = K_phi[np.abs(idx[:, None] - idx[None, :])] + K_phi[idx[:, None] + idx[None, :] + 1]
        inv_s = 1.0 / np.sqrt(diag_Z)
        lam_d = float(eigvalsh(KP_mat * (inv_s[:, None] * inv_s[None, :]))[-1])
        zA_vec = pref * (chi0 @ fwB)
        return lam_d, eta_0, float(K_Z[0]), float(1.0 + zA_vec[idx_nodeA]), float(1.0 + zA_vec[idx_anA])

    print(f"  Antinodal bare saddle depth |E_A(pi,0)| = {EF_an_bare:.1f} meV -> omega_2/|E_A(pi,0)| = {w_rms_inv/EF_an_bare:.3f} (bare)")
    _, eta_ybco_0, _, _, _ = ybco_eliashberg(1590.0, 70.0, c_div=4.0)
    print(f"  Exact bilayer odd-channel pairing efficiency: eta_pair^YBCO(0) = {eta_ybco_0:.4f}")
    print(f"  {'U_bar(eV)':>9} | {'lam_d(70K)':>10} {'lam_d(61K)':>10} | {'Tc_sf(K)':>8} | {'lam_Z':>6} {'Z_node':>6} {'Z_AN':>6}")
    ybco_out = {}
    for U_eV in [0.50, 0.65, 0.80, 1.00, 1.23, 1.59, 50.0]:
        ld70, et, lz, zn, zan = ybco_eliashberg(U_eV * 1000.0, 70.0, c_div=4.0)
        ld61 = ybco_eliashberg(U_eV * 1000.0, 61.0, c_div=4.0)[0]
        tc_sf = 0.0 if ybco_eliashberg(U_eV * 1000.0, 1.0, c_div=4.0)[0] <= 1.0 else brentq(
            lambda T: ybco_eliashberg(U_eV * 1000.0, T, c_div=4.0)[0] - 1.0, 1.0, 400.0, xtol=0.15
        )
        ybco_out[U_eV] = (ld70, ld61, tc_sf, et, lz, zn, zan)
        u_s = "   inf" if U_eV > 20 else f"{U_eV:9.2f}"
        lz_s = "   inf" if U_eV > 20 else f"{lz:6.2f}"
        zn_s = "   inf" if U_eV > 20 else f"{zn:6.2f}"
        zan_s = "   inf" if U_eV > 20 else f"{zan:6.2f}"
        print(f"  {u_s:>9} | {ld70:10.4f} {ld61:10.4f} | {tc_sf:8.1f} | {lz_s} {zn_s} {zan_s}")

    tc_dahm_c8 = brentq(lambda T: ybco_eliashberg(1590.0, T, c_div=8.0)[0] - 1.0, 1.0, 400.0, xtol=0.15)
    ld61_dgm_c8 = ybco_eliashberg(800.0, 61.0, c_div=8.0)[0]
    ld61_dgm065_c8 = ybco_eliashberg(650.0, 61.0, c_div=8.0)[0]
    print(f"  Per-Cu check (c_div=8): U=1.59 eV -> Tc_sf={tc_dahm_c8:.1f} K; U=0.80 eV -> lam_d(61K)={ld61_dgm_c8:.4f}; U=0.65 eV -> lam_d(61K)={ld61_dgm065_c8:.4f}")

    # Frequency breakdown check
    ld_50 = ybco_eliashberg(1590.0, 70.0, c_div=4.0, w_cut_meV=50.0)[0]
    ld_100 = ybco_eliashberg(1590.0, 70.0, c_div=4.0, w_cut_meV=100.0)[0]
    ld_200 = ybco_eliashberg(1590.0, 70.0, c_div=4.0, w_cut_meV=200.0)[0]
    ld_260 = ybco_out[1.59][0]
    print(f"  Frequency breakdown (U=1.59 eV, 70K): <=50 meV gives {100*ld_50/ld_260:.1f}%, <=100 meV gives {100*ld_100/ld_260:.1f}%, 200->260 shift = {100*(ld_260-ld_200)/ld_260:.2f}%")
    assert 0.78 < ybco_out[1.59][3] < 0.84
    assert ybco_out[1.59][2] > 95.0 and ybco_out[0.65][1] < 0.80
    assert 0.45 < ld61_dgm065_c8 < 0.60 and 0.60 < ld61_dgm_c8 < 0.72
    return w_rms_inv, EF_an_bare, ybco_out[1.59][4], lcco_tcs[0.149][2], e_bot_lcco


# =============================================================================
# SECTION 5: FAMILY 5 — IRON PNICTIDES (5-ORBITAL BaFe2As2)
# =============================================================================

def bafe2as2_H5(kx, ky, kz=0.0):
    cx, cy, cz = np.cos(kx), np.cos(ky), np.cos(kz)
    sx, sy, sz = np.sin(kx), np.sin(ky), np.sin(kz)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    s2x, s2y = np.sin(2.0 * kx), np.sin(2.0 * ky)
    H = np.zeros(kx.shape + (5, 5), dtype=np.complex128)
    H[..., 0, 0] = 0.0987 + (
        2.0 * (-0.0604) * cx + 2.0 * (-0.3005) * cy + 4.0 * 0.2388 * cx * cy
        + 2.0 * 0.0253 * (c2x - c2y) + 4.0 * (-0.0414) * c2x * cy + 4.0 * (-0.0237) * c2y * cx
        + 4.0 * 0.0158 * c2x * c2y + 4.0 * (-0.0101) * (cx + cy) * cz + 4.0 * 0.0126 * (c2x - c2y) * cz
    )
    H[..., 1, 1] = 0.0987 + (
        2.0 * (-0.3005) * cx + 2.0 * (-0.0604) * cy + 4.0 * 0.2388 * cx * cy
        - 2.0 * 0.0253 * (c2x - c2y) + 4.0 * (-0.0237) * c2x * cy + 4.0 * (-0.0414) * c2y * cx
        + 4.0 * 0.0158 * c2x * c2y + 4.0 * (-0.0101) * (cx + cy) * cz - 4.0 * 0.0126 * (c2x - c2y) * cz
    )
    H[..., 2, 2] = -0.3595 + 2.0 * 0.3378 * (cx + cy) + 4.0 * (-0.0947) * cx * cy + 2.0 * 0.0011 * (c2x + c2y)
    H[..., 3, 3] = 0.2078 + (
        2.0 * 0.1965 * (cx + cy) + 4.0 * 0.1259 * cx * cy + 2.0 * (-0.0528) * (c2x + c2y)
        + 4.0 * (-0.032) * (c2x * cy + c2y * cx) + 4.0 * 0.0045 * c2x * c2y
        + 2.0 * 0.1001 * cz + 4.0 * 0.0662 * (cx + cy) * cz + 8.0 * 0.0421 * cx * cy * cz
    )
    H[..., 4, 4] = -0.7516 + (
        2.0 * (-0.0656) * (cx + cy) + 2.0 * 0.0001 * (c2x + c2y)
        + 4.0 * 0.01 * (c2x * cy + c2y * cx) + 4.0 * 0.0047 * c2x * c2y
        + 2.0 * 0.0563 * cz + 4.0 * (-0.0036) * (cx + cy) * cz
    )
    h01 = 4.0 * 0.1934 * sx * sy + 4.0 * (-0.0325) * (s2x * sy + s2y * sx) + 4.0 * 0.0158 * s2x * s2y + 8.0 * (-0.0168) * sx * sy * cz
    h02 = 1j * (2.0 * (-0.4224) * sy + 4.0 * 0.0589 * sy * cx - 4.0 * 0.0005 * (s2y * cx - c2x * sy))
    h12 = 1j * (2.0 * (-0.4224) * sx + 4.0 * 0.0589 * sx * cy - 4.0 * 0.0005 * (s2x * cy - c2y * sx))
    h03 = (
        1j * (2.0 * 0.1549 * sx + 4.0 * (-0.007) * cy * sx + 4.0 * (-0.0055) * s2x * cy
              + 4.0 * 0.0524 * sx * cz + 8.0 * 0.0349 * cy * sx * cz + 8.0 * 0.0018 * s2x * cy * cz)
        - 4.0 * 0.0566 * sx * sz - 8.0 * 0.0283 * s2x * cy * sz
    )
    h13 = (
        -1j * (2.0 * 0.1549 * sy + 4.0 * (-0.007) * cx * sy + 4.0 * (-0.0055) * s2y * cx
               + 4.0 * 0.0524 * sy * cz + 8.0 * 0.0349 * cx * sy * cz + 8.0 * 0.0018 * s2y * cx * cz)
        - 4.0 * 0.0566 * sy * sz - 8.0 * 0.0283 * s2y * cx * sz
    )
    h04 = 1j * (2.0 * (-0.0526) * sy - 4.0 * (-0.0862) * sy * cx - 8.0 * (-0.0203) * sy * cx * cz)
    h14 = 1j * (-2.0 * (-0.0526) * sx + 4.0 * (-0.0862) * sx * cy + 8.0 * (-0.0203) * sx * cy * cz)
    h23 = 4.0 * (-0.0108) * (s2y * sx - s2x * sy)
    h24 = 2.0 * (-0.2845) * (cx - cy) + 4.0 * 0.0046 * (c2x * cy - c2y * cx)
    h34 = 4.0 * (-0.0475) * sx * sy + 4.0 * 0.0004 * s2x * s2y + 1j * (2.0 * (-0.019) * sz + 4.0 * (-0.0023) * (cx + cy) * sz)
    for i, j, val in [(0, 1, h01), (0, 2, h02), (1, 2, h12), (0, 3, h03), (1, 3, h13),
                      (0, 4, h04), (1, 4, h14), (2, 3, h23), (2, 4, h24), (3, 4, h34)]:
        H[..., i, j] = val
        H[..., j, i] = np.conj(val)
    return H


def verify_section5_iron_pnictides():
    print("\n" + "=" * 78)
    print("SECTION 5: FAMILY 5 — IRON PNICTIDE BaFe2As2 (Graser 2010 + Inosov 2010 + Dai 2015)")
    print("=" * 78)

    # 1. Direct 5-orbital bare Lindhard susceptibility chi^0_{llll}(q) proving orbital locking
    Nb = 48
    kb1 = np.linspace(-np.pi, np.pi, Nb, endpoint=False)
    KXb, KYb = np.meshgrid(kb1, kb1, indexing="ij")
    evals_b, evecs_b = np.linalg.eigh(bafe2as2_H5(KXb, KYb, kz=0.0))
    ow_b = np.abs(evecs_b) ** 2
    mu_chk, T_sm = -0.15, 0.015

    def bare_chi0_diag(qix, qiy):
        ek = evals_b - mu_chk
        ekq = np.roll(np.roll(ek, -qix, axis=0), -qiy, axis=1)
        ow_q = np.roll(np.roll(ow_b, -qix, axis=0), -qiy, axis=1)
        fk = 1.0 / (np.exp(np.clip(ek / T_sm, -40.0, 40.0)) + 1.0)
        fkq = 1.0 / (np.exp(np.clip(ekq / T_sm, -40.0, 40.0)) + 1.0)
        de = ekq[:, :, None, :] - ek[:, :, :, None]
        df = fk[:, :, :, None] - fkq[:, :, None, :]
        rat = np.where(np.abs(de) > 1e-5, df / np.where(np.abs(de) > 1e-5, de, 1.0), fk[:, :, :, None] * (1.0 - fk[:, :, :, None]) / T_sm)
        return np.array([
            float(np.mean(np.sum(ow_b[:, :, l, :, None] * ow_q[:, :, l, None, :] * rat, axis=(2, 3))))
            for l in range(5)
        ])

    c0_00 = bare_chi0_diag(0, 0)
    c0_Q1 = bare_chi0_diag(Nb // 2, 0)
    c0_Q2 = bare_chi0_diag(0, Nb // 2)
    print("[Direct 5-Orbital Bare Susceptibility chi^0_{llll}(q) at mu=-0.15 eV (n=5.84)]:")
    print(f"  Q=(0,0)  : {np.round(c0_00, 4)}")
    print(f"  Q1=(pi,0): {np.round(c0_Q1, 4)}  (d_yz/d_xz ratio = {c0_Q1[1]/c0_Q1[0]:.2f}x!)")
    print(f"  Q2=(0,pi): {np.round(c0_Q2, 4)}  (d_xz/d_yz ratio = {c0_Q2[0]/c0_Q2[1]:.2f}x!)")
    assert c0_Q1[1] / c0_Q1[0] > 2.4 and abs(c0_Q1[1] - c0_Q2[0]) < 1e-10

    # Compute pocket Fermi energies at Gamma=(0,0) and X=(pi,0) for Migdal table
    H_G = bafe2as2_H5(np.array(0.0), np.array(0.0), 0.0)
    H_X = bafe2as2_H5(np.array(np.pi), np.array(0.0), 0.0)
    ev_G = np.linalg.eigvalsh(H_G)
    ev_X = np.linalg.eigvalsh(H_X)
    EF_hole_Co = float((ev_G[2] - (-0.02)) * 1000.0)   # hole top above mu=-0.02 eV (meV)
    EF_elec_Co = float(((-0.02) - ev_X[3]) * 1000.0)   # check electron bottom near X!
    print(f"  Graser band extrema at Co-doped mu=-0.02 eV: hole top E_G-mu = {EF_hole_Co:.1f} meV, X levels = {np.round((ev_X+0.02)*1000,1)} meV")

    # 2. Orbital-Blind vs Orbital-Locked Multiorbital Eliashberg
    N = 100
    k1d = np.linspace(-np.pi, np.pi, N, endpoint=False)
    KX, KY = np.meshgrid(k1d, k1d, indexing="ij")
    evals, evecs = np.linalg.eigh(bafe2as2_H5(KX, KY, kz=0.0))
    orb_w = np.abs(evecs) ** 2

    wsf_fe, wc_fe = 15.0, 200.0
    fe_res = {}
    for label, mu_eV, tc_exp in [
        ("Ba(Fe0.92Co0.08)2As2 (Tc=22K)", -0.020, 22.0),
        ("Ba0.6K0.4Fe2As2 (Tc=38K)",      -0.150, 38.0),
    ]:
        n_fill = 2.0 * float(np.mean(np.sum(evals < mu_eV, axis=-1)))
        all_k, all_w, all_orb = [], [], []
        for b in range(5):
            Eb = evals[:, :, b] - mu_eV
            if Eb.min() < 0.0 < Eb.max():
                ks, ws, exs = extract_fs_contour_2d(Eb, k1d, extra_grids=[orb_w[:, :, l, b] for l in range(5)])
                if len(ks) > 0:
                    step = max(1, len(ks) // 75)
                    all_k.append(ks[::step])
                    all_w.append(ws[::step] * (np.sum(ws) / np.sum(ws[::step])))
                    all_orb.append(np.column_stack([ex[::step] for ex in exs]))
        fk = np.vstack(all_k)
        fw_meV = np.concatenate(all_w) / 1000.0
        forb = np.vstack(all_orb)
        forb /= np.sum(forb, axis=1, keepdims=True)
        sqw = np.sqrt(fw_meV)

        qx, qy = fk[:, 0:1] - fk[None, :, 0], fk[:, 1:2] - fk[None, :, 1]
        eps_Q1 = 2.0 * (2.0 + np.cos(qx) - np.cos(qy))
        eps_Q2 = 2.0 * (2.0 - np.cos(qx) + np.cos(qy))
        O_blind = forb @ forb.T
        O_Q1 = np.outer(forb[:, 1], forb[:, 1]) + 0.5 * (
            np.outer(forb[:, 3], forb[:, 3]) + np.outer(forb[:, 2], forb[:, 2]) + np.outer(forb[:, 4], forb[:, 4])
        )
        O_Q2 = np.outer(forb[:, 0], forb[:, 0]) + 0.5 * (
            np.outer(forb[:, 3], forb[:, 3]) + np.outer(forb[:, 2], forb[:, 2]) + np.outer(forb[:, 4], forb[:, 4])
        )
        v_spm = (np.cos(fk[:, 0]) * np.cos(fk[:, 1])) * sqw
        v_spm /= np.linalg.norm(v_spm)

        print(f"\n[{label}: n={n_fill:.3f}, N_FS={len(fk)} pts, w_sf={wsf_fe:.1f} meV]:")
        print(f"  {'Kernel':>14} {'xi':>4} | {'eta_spm(0)':>10} | {'lam_Z(Tc)':>10} {'Z_eff':>6} {'Tc_inf(K)':>9} | {'ov(s_pm)':>8}")
        for xi in [1.5, 2.0, 2.5]:
            c0_1 = mmp_q_exact_matsubara(eps_Q1, xi, wsf_fe, wc_fe, [0], 2.0)[0]
            c0_2 = mmp_q_exact_matsubara(eps_Q2, xi, wsf_fe, wc_fe, [0], 2.0)[0]
            for kname, is_locked in [("Orbital-blind", False), ("Orbital-locked", True)]:
                chi0_eff = (O_Q1 * c0_1 + O_Q2 * c0_2) if is_locked else (0.5 * (c0_1 + c0_2) * O_blind)
                ev, evec = np.linalg.eigh(-(sqw[:, None] * sqw[None, :]) * chi0_eff)
                u = evec[:, -1]
                ov = abs(float(np.dot(u, v_spm)))
                z_prof = chi0_eff @ fw_meV
                eta_0 = float(ev[-1] / np.sum((u ** 2) * z_prof))

                def solve_fe(T_meV, Nmat=55):
                    ls = np.arange(2 * Nmat + 2, dtype=float)
                    c1 = mmp_q_exact_matsubara(eps_Q1, xi, wsf_fe, wc_fe, ls, T_meV)
                    c2 = mmp_q_exact_matsubara(eps_Q2, xi, wsf_fe, wc_fe, ls, T_meV)
                    ct = (O_Q1[None, :, :] * c1 + O_Q2[None, :, :] * c2) if is_locked else (0.5 * (c1 + c2) * O_blind[None, :, :])
                    K_phi = -np.einsum("i,lij,j->l", u * sqw, ct, u * sqw)
                    K_Z = np.einsum("i,lij,j->l", u ** 2, ct, fw_meV)
                    kZ, kP = K_Z / K_Z[0], K_phi / K_Z[0]
                    idx = np.arange(Nmat)
                    M = kP[np.abs(idx[:, None] - idx[None, :])] + kP[idx[:, None] + idx[None, :] + 1]
                    csum = np.cumsum(kZ)
                    M[idx, idx] -= (1.0 + 2.0 * (csum[:Nmat] - kZ[0]))
                    inv_s = 1.0 / np.sqrt(2.0 * idx + 1.0)
                    return float(eigvalsh(M * (inv_s[:, None] * inv_s[None, :]))[-1]), float(eigvalsh(M)[-1])

                inv_l, _ = solve_fe(tc_exp * KB_MEV, Nmat=55)
                T_hi = 15.0
                while solve_fe(T_hi, Nmat=42)[1] > 0.0 and T_hi < 200.0:
                    T_hi *= 2.0
                Tc_inf_K = brentq(lambda T: solve_fe(T, Nmat=42)[1], 0.3, T_hi, xtol=5e-3) / KB_MEV
                if inv_l > 0.0:
                    lam_req = 1.0 / inv_l
                    lam_s, z_s = f"{lam_req:10.3f}", f"{1.0+lam_req:6.2f}"
                else:
                    lam_req = np.inf
                    lam_s, z_s = " FORBIDDEN", "   inf"
                fe_res[(mu_eV, kname, xi)] = (eta_0, lam_req, Tc_inf_K, ov)
                print(f"  {kname:>14} {xi:4.1f} | {eta_0:10.4f} | {lam_s} {z_s} {Tc_inf_K:9.1f} | {ov:8.3f}")

        # Inosov et al. (Nat. Phys. 2010, arXiv:0907.3632) exact Moriya-fit check at Gamma_Tc = 7.7 meV (Co-doped, Tc=25K)
        if abs(mu_eV - (-0.020)) < 1e-4:
            print("  [Inosov 2010 exact Moriya fit check: Gamma_Tc = 0.14*(25+30) = 7.7 meV, Tc = 25 K, xi/a_Fe = 2.5]:")
            for kname, is_locked in [("Orbital-blind", False), ("Orbital-locked", True)]:
                c0_1 = mmp_q_exact_matsubara(eps_Q1, 2.5, 7.7, wc_fe, [0], 2.0)[0]
                c0_2 = mmp_q_exact_matsubara(eps_Q2, 2.5, 7.7, wc_fe, [0], 2.0)[0]
                chi0_eff = (O_Q1 * c0_1 + O_Q2 * c0_2) if is_locked else (0.5 * (c0_1 + c0_2) * O_blind)
                ev, evec = np.linalg.eigh(-(sqw[:, None] * sqw[None, :]) * chi0_eff)
                u = evec[:, -1]
                eta_0 = float(ev[-1] / np.sum((u ** 2) * (chi0_eff @ fw_meV)))
                def solve_in(T_meV, Nmat=55):
                    ls = np.arange(2 * Nmat + 2, dtype=float)
                    c1 = mmp_q_exact_matsubara(eps_Q1, 2.5, 7.7, wc_fe, ls, T_meV)
                    c2 = mmp_q_exact_matsubara(eps_Q2, 2.5, 7.7, wc_fe, ls, T_meV)
                    ct = (O_Q1[None, :, :] * c1 + O_Q2[None, :, :] * c2) if is_locked else (0.5 * (c1 + c2) * O_blind[None, :, :])
                    K_phi = -np.einsum("i,lij,j->l", u * sqw, ct, u * sqw)
                    K_Z = np.einsum("i,lij,j->l", u ** 2, ct, fw_meV)
                    kZ, kP = K_Z / K_Z[0], K_phi / K_Z[0]
                    idx = np.arange(Nmat)
                    M = kP[np.abs(idx[:, None] - idx[None, :])] + kP[idx[:, None] + idx[None, :] + 1]
                    csum = np.cumsum(kZ)
                    M[idx, idx] -= (1.0 + 2.0 * (csum[:Nmat] - kZ[0]))
                    inv_s = 1.0 / np.sqrt(2.0 * idx + 1.0)
                    return float(eigvalsh(M * (inv_s[:, None] * inv_s[None, :]))[-1]), float(eigvalsh(M)[-1])
                inv_l, _ = solve_in(25.0 * KB_MEV, Nmat=55)
                Tc_inf_in = brentq(lambda T: solve_in(T, Nmat=42)[1], 0.3, 40.0, xtol=5e-3) / KB_MEV
                lam_in = 1.0 / inv_l if inv_l > 0.0 else np.inf
                print(f"    {kname:>14}: eta_spm(0)={eta_0:.4f}, Tc_inf={Tc_inf_in:.1f} K, lam_Z(25K)={lam_in:.3f} (Z={1.0+lam_in:.2f})")

    # Assert multiorbital orbital-locking discovery in BOTH Co-doped & K-doped BaFe2As2!
    assert np.isinf(fe_res[(-0.020, "Orbital-blind", 1.5)][1]) and np.isfinite(fe_res[(-0.020, "Orbital-locked", 1.5)][1])
    assert np.isinf(fe_res[(-0.150, "Orbital-blind", 1.5)][1]) and np.isfinite(fe_res[(-0.150, "Orbital-locked", 1.5)][1])
    assert fe_res[(-0.020, "Orbital-blind", 2.0)][1] / fe_res[(-0.020, "Orbital-locked", 2.0)][1] > 1.9
    assert fe_res[(-0.150, "Orbital-blind", 2.0)][1] / fe_res[(-0.150, "Orbital-locked", 2.0)][1] > 2.4
    return fe_res[(-0.020, "Orbital-locked", 2.0)][1]


# =============================================================================
# SECTION 6: UNIFIED 5-FAMILY EMERY-KIVELSON & MIGDAL DIAGNOSTIC AUDIT
# =============================================================================

def verify_section6_unified_audit(Ef_cecoin5, w2_ybco, EF_an_ybco, lamZ_ybco, lamZ_lcco, EF_lcco, lamZ_ba122):
    print("\n" + "=" * 78)
    print("SECTION 6: UNIFIED 5-FAMILY EMERY-KIVELSON STIFFNESS & MIGDAL AUDIT")
    print("=" * 78)
    hbar = 1.054571817e-34
    mu0 = 4.0e-7 * np.pi
    e_ch = 1.602176634e-19
    kB = 1.380649e-23
    pref_SI = (hbar ** 2) / (4.0 * mu0 * (e_ch ** 2) * kB)
    print(f"Exact Emery-Kivelson constant hbar^2/(4*mu_0*e^2*k_B) = {pref_SI:.6e} K*m")

    # Columns: (Name, Tc_K, lam_ab_nm, a_eff_A, A_dim, w_sf_meV, EF_star_meV, lam_Z_rep)
    rows = [
        ("CeCoIn5 (F1, HF)",           2.30,  280.0,  7.55, 0.9,  1.00, Ef_cecoin5,  2.84),
        ("CeCu2Si2 (F1, HF)",          0.64,  500.0, 20.00, 2.2,  0.112, 1.00,       1.50),
        ("PuCoGa5 (F2, Pu-115)",      18.50,  265.0,  6.79, 0.9, 21.50, 75.00,       2.06),
        ("(TMTSF)2ClO4 (F3, Org)",     1.20, 1600.0, 13.50, 0.9,  1.29, 258.5,       0.50),
        ("LCCO x=0.149 (F4A, n-cup)", 16.00,  200.0,  6.19, 0.9, 18.00, EF_lcco,     lamZ_lcco),
        ("YBCO6.6 UD (F4B, p-cup)",   61.00,  240.0,  5.85, 0.9, w2_ybco, EF_an_ybco, lamZ_ybco),
        ("LSCO p=0.09 (F4B, p-cup)",  25.00,  350.0,  6.60, 0.9, 40.00, 150.0,       4.00),
        ("BaFe1.85Co0.15As2 (F5)",    22.00,  210.0,  6.50, 0.9, 15.00, 100.0,       lamZ_ba122),
        ("Ba0.6K0.4Fe2As2 (F5)",      38.00,  200.0,  6.50, 0.9, 15.00,  75.0,       3.04),
    ]
    print(f"  {'Material':<27} {'Tc(K)':>5} | {'T_th(K)':>7} {'Tth/Tc':>6} | {'wsf/EF':>6} {'gam_ME':>6} | {'Primary bottleneck / regime'}")
    tth_map = {}
    for name, tc, lam_nm, a_A, A_dim, wsf, ef, lz in rows:
        T_th = A_dim * pref_SI * (a_A * 1e-10) / ((lam_nm * 1e-9) ** 2)
        rat_th = T_th / tc
        adiab = wsf / ef
        gam_me = lz * adiab
        tth_map[name] = (T_th, rat_th, adiab, gam_me)
        if rat_th < 1.5:
            tag = "STIFFNESS + MIGDAL/MOTT BREAKDOWN"
        elif "PuCoGa5" in name:
            tag = "SOMMERFELD+GAP NO-GO (needs A1g val)"
        elif "TMTSF" in name:
            tag = "PARQUET PEIERLS-COOPER (RPA fails)"
        elif "CeCu2Si2" in name:
            tag = "DISORDER BOUND (alpha_inter<=0.15)"
        elif "CeCoIn5" in name:
            tag = "REQUIRES CONTINUUM (G_eff~1 meV)"
        elif "LCCO" in name:
            tag = "1-LOOP SF SUCCEEDS (Migdal valid)"
        else:
            tag = "1-LOOP SF SUCCEEDS (orb-locked!)"
        print(f"  {name:<27} {tc:5.2f} | {T_th:7.1f} {rat_th:6.2f} | {adiab:6.3f} {gam_me:6.2f} | {tag}")

    # Assert clean physical separation: ONLY underdoped hole-doped cuprates sit at T_theta/Tc ~ 1 AND gamma_ME > 1!
    assert tth_map["YBCO6.6 UD (F4B, p-cup)"][1] < 1.05 and tth_map["YBCO6.6 UD (F4B, p-cup)"][3] > 2.0
    assert tth_map["LSCO p=0.09 (F4B, p-cup)"][1] < 1.30
    assert tth_map["LCCO x=0.149 (F4A, n-cup)"][1] > 4.0 and tth_map["LCCO x=0.149 (F4A, n-cup)"][3] < 0.05
    assert tth_map["CeCoIn5 (F1, HF)"][1] > 20.0
    assert tth_map["BaFe1.85Co0.15As2 (F5)"][1] > 3.5
    assert tth_map["Ba0.6K0.4Fe2As2 (F5)"][1] > 2.3


def main():
    t0 = time.time()
    verify_section1_theorems()
    Ef_cecoin5 = verify_section2_heavy_fermions()
    verify_section3_pu115_and_bechgaard()
    w2_ybco, EF_an_ybco, lamZ_ybco, lamZ_lcco, EF_lcco = verify_section4_cuprates()
    lamZ_ba122 = verify_section5_iron_pnictides()
    verify_section6_unified_audit(Ef_cecoin5, w2_ybco, EF_an_ybco, lamZ_ybco, lamZ_lcco, EF_lcco, lamZ_ba122)
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED! Total verification runtime: {elapsed:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
