#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-003722:
"Favored crystal structure and pairing gap of crystalline color superconductors
beyond the Ginzburg-Landau expansion"

Dependencies: Python 3 standard library + numpy + scipy ONLY (zero network).
Expected wall-clock runtime: ~60-110 s on 10 CPU cores.

Verifies from scratch:
  1. Two-flavor Pauli-Villars HDE/NJL benchmarks (arXiv:0811.2400, arXiv:1502.03392):
     - Exact FF-N critical mismatch delta_mu_2/Delta_0 & BCS-N delta_mu_1/Delta_0.
     - Exact 1D LO double-minimum benchmark (1502.03392 Fig. 6b).
     - Machine-precision equivalence of FCC primitive BCC reciprocal lattice + 96-fold IBZ
       vs conventional simple-cubic reciprocal lattice (1502.03392 Eq. (39)).
  2. Two-flavor beyond-GL 3D Bloch comparison (1D LO vs 3D BCC vs 3D FCC):
     - Rigorous (p_cut, M) convergence at delta_mu = 75 MeV (1502.03392 Fig. 7b point).
     - FCC strictly beats BCC & LO at delta_mu = delta_mu_2 (Delta_0 = 100 and 80 MeV)
       and remains condensed at delta_mu = 81.2 MeV where BCC has already melted.
  3. Weak-coupling HDET 1D-ray Riccati solver validation (0204079, 0605316, 0412449):
     - Exact analytical GL coefficients (beta_FF, beta_32 for 2PW, CubeX, 2Cube45z).
     - Small-Delta Riccati recovery of 2f BCC beta_bar and 3f CubeX beta_32.
     - Strict weak-coupling (Delta_0/mu -> 0) 2f BCC vs FCC comparison showing BCC
       narrowly wins at Delta_0/mu -> 0 (explaining the finite-mu inversion to FCC).
  4. Three-flavor beyond-GL CubeX & 2Cube45z with exact beta-equilibrium and electric
     + color neutrality (mu_e, mu_3, mu_8) + independent 3D Bloch cross-check:
     - Exact homogeneous neutral CFL and neutral 2SC benchmarks (verified vs 6x6 BdG).
     - Self-consistent color neutrality residual |3*chi + 2*dn_g| < 5e-4 with nonzero
       mu_3 = -(2/3) mu_8 and tiny free-energy neutrality penalty (< 1%).
     - Massive beyond-GL collapse of alpha_* vs sextic GL (CubeX & 2Cube45z),
       CubeX dominance at intermediate x = M_s^2/(mu*Delta_0) = 5.5, 6.5, and
       2Cube45z overtaking CubeX near x = 7.4 - 7.604.
     - QMC torus-phase convergence check on 2Cube45z (< 3% relative shift).
     - Independent finite-mu 3D Bloch-space exact diagonalization of 3-flavor CubeX
       confirming D2=0 identity (< 1e-12) and anti-phase dz = sqrt(3)*pi/(4q) stabilization.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.linalg import eigvalsh
from scipy import integrate, optimize
from scipy.interpolate import PchipInterpolator

# Detect cgroup v2 CPU quota so ProcessPoolExecutor never thrashes on constrained containers
def _detect_workers(cap=10):
    n = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as f:
            parts = f.read().strip().split()
            if parts[0] != "max":
                q = max(1, int(round(int(parts[0]) / int(parts[1]))))
                n = min(n, q)
    except OSError:
        pass
    return max(1, min(n, cap))

N_WORKERS = _detect_workers(10)

# ==============================================================================
# PART A: Exact 3D Bloch-Space Solver (Pauli-Villars HDE/NJL Model)
# ==============================================================================
MU = 400.0
LAM = 400.0
OMEGA0 = 2.5e6

def _f1_pv(u2, lam=LAM):
    l2 = lam * lam
    s0 = np.sqrt(u2)
    s1 = np.sqrt(u2 + l2)
    s2 = np.sqrt(u2 + 2.0 * l2)
    return -2.0 * (l2 * l2) / ((s2 + s0) * (s2 + s1) * (s0 + s1))

def g_pv(x, dmu, lam=LAM):
    return _f1_pv((x - dmu) ** 2, lam) + _f1_pv((-x - dmu) ** 2, lam)

def g_pv_diff(x, y, dmu, lam=LAM):
    l2 = lam * lam
    def df1(u2, v2):
        s0u, s1u, s2u = np.sqrt(u2), np.sqrt(u2 + l2), np.sqrt(u2 + 2.0 * l2)
        s0v, s1v, s2v = np.sqrt(v2), np.sqrt(v2 + l2), np.sqrt(v2 + 2.0 * l2)
        Au, Bu, Cu = s2u + s0u, s2u + s1u, s0u + s1u
        Av, Bv, Cv = s2v + s0v, s2v + s1v, s0v + s1v
        du = Au * Bu * Cu
        dv = Av * Bv * Cv
        d = v2 - u2
        d0 = np.where((s0v + s0u) > 0.0, d / (s0v + s0u + 1e-300), 0.0)
        d1 = d / (s1v + s1u)
        d2 = d / (s2v + s2u)
        dv_minus_du = (d2 + d0) * Bv * Cv + Au * (d2 + d1) * Cv + Au * Bu * (d0 + d1)
        return -2.0 * (l2 * l2) * dv_minus_du / (du * dv)
    return df1((x - dmu) ** 2, (y - dmu) ** 2) + df1((-x - dmu) ** 2, (-y - dmu) ** 2)

def inv_4H_from_Delta0(Delta0, mu=MU, lam=LAM):
    l2 = lam * lam
    D2 = Delta0 * Delta0
    def integrand(p):
        u2 = (p - mu) ** 2 + D2
        s0 = np.sqrt(u2); s1 = np.sqrt(u2 + l2); s2 = np.sqrt(u2 + 2.0 * l2)
        num = 2.0 * l2 * l2 * (1.0 + s1 / (s2 + s0))
        den = s0 * s1 * s2 * (s0 + s1) * (s1 + s2)
        return (p * p / (np.pi ** 2)) * num / den
    v1, _ = integrate.quad(integrand, 0.0, mu, limit=200, epsabs=1e-12, epsrel=1e-12)
    v2, _ = integrate.quad(integrand, mu, mu + 5000.0, limit=200, epsabs=1e-12, epsrel=1e-12)
    v3, _ = integrate.quad(integrand, mu + 5000.0, np.inf, limit=200, epsabs=1e-12, epsrel=1e-12)
    return v1 + v2 + v3

def dOmega_BCS_exact(Delta, dmu, inv4H, mu=MU, lam=LAM):
    if Delta == 0.0:
        return 0.0
    def f(p):
        xi = p - mu
        E = np.sqrt(xi * xi + Delta * Delta)
        return (p * p / (np.pi ** 2)) * g_pv_diff(E, xi, dmu, lam)
    pts = [0.0]
    for p0 in [mu - dmu, mu, mu + dmu]:
        if 0.0 < p0 < mu + 350.0:
            pts.append(p0)
    if dmu > Delta:
        s = np.sqrt(dmu * dmu - Delta * Delta)
        for p0 in [mu - s, mu + s]:
            if 0.0 < p0 < mu + 350.0:
                pts.append(p0)
    pts.extend([mu + 350.0, 2000.0])
    pts = sorted(set(pts))
    tot = 0.0
    t32, w32 = np.polynomial.legendre.leggauss(32)
    for a, c in zip(pts[:-1], pts[1:]):
        ps = 0.5 * (c - a) * t32 + 0.5 * (c + a)
        ws = 0.5 * (c - a) * w32
        tot += np.dot(ws, f(ps))
    t24, w24 = np.polynomial.legendre.leggauss(24)
    ss = 0.5 * (t24 + 1.0); ws = 0.5 * w24
    ps = 2000.0 / ss
    tot += np.dot(ws, (2000.0 / (ss * ss)) * f(ps))
    return inv4H * Delta * Delta - tot

def dOmega_FF_exact(Delta, q, dmu, inv4H, mu=MU, lam=LAM, n_u=64):
    if Delta == 0.0:
        return 0.0
    if q == 0.0:
        return dOmega_BCS_exact(Delta, dmu, inv4H, mu=mu, lam=lam)
    u_breaks = [0.0, 1.0]
    for uc in [(dmu - Delta) / q, dmu / q, (dmu + Delta) / q]:
        if 0.0 < uc < 1.0:
            u_breaks.append(uc)
    u_breaks = sorted(set(u_breaks))
    u_list = []; wu_list = []
    n_per = max(12, n_u // max(1, len(u_breaks) - 1))
    tu, wu_base = np.polynomial.legendre.leggauss(n_per)
    for a, c in zip(u_breaks[:-1], u_breaks[1:]):
        u_list.append(0.5 * (c - a) * tu + 0.5 * (c + a))
        wu_list.append(0.5 * (c - a) * wu_base * 2.0)
    u_arr = np.concatenate(u_list); wu_arr = np.concatenate(wu_list)
    t16, w16 = np.polynomial.legendre.leggauss(16)
    t24, w24 = np.polynomial.legendre.leggauss(24)
    ss_tail = 0.5 * (t24 + 1.0); ws_tail = 0.5 * w24
    ps_tail = 2000.0 / ss_tail; jac_tail = 2000.0 / (ss_tail * ss_tail)
    tot = 0.0
    for ui, wui in zip(u_arr, wu_arr):
        p_mid = mu + 350.0
        breaks = [0.0, p_mid, 2000.0]
        for sgn_q in (-1.0, 1.0):
            for R in (mu - dmu, mu + dmu):
                disc = (q * ui) ** 2 - (q * q - R * R)
                if disc >= 0.0:
                    p0 = -sgn_q * q * ui + np.sqrt(disc)
                    if 0.0 < p0 < p_mid:
                        breaks.append(p0)
        p_lo = max(0.0, mu - dmu - q - 2.0 * Delta - 20.0)
        p_hi = min(p_mid, mu + dmu + q + 2.0 * Delta + 20.0)
        pg = np.linspace(p_lo, p_hi, 128)
        xpg = np.sqrt(pg * pg + q * q + 2.0 * pg * q * ui) - mu
        xmg = np.sqrt(pg * pg + q * q - 2.0 * pg * q * ui) - mu
        avgg = 0.5 * (xpg - xmg); difg = 0.5 * (xpg + xmg); radg = np.sqrt(difg * difg + Delta * Delta)
        for vals in (avgg + radg - dmu, avgg + radg + dmu, avgg - radg - dmu, avgg - radg + dmu):
            idx = np.where(vals[:-1] * vals[1:] <= 0.0)[0]
            for k in idx:
                a0, c0 = pg[k], pg[k + 1]; fa, fc = vals[k], vals[k + 1]
                pr = 0.5 * (a0 + c0) if fa == fc else a0 - fa * (c0 - a0) / (fc - fa)
                if 0.0 < pr < p_mid:
                    breaks.append(pr)
        breaks = sorted(breaks)
        clean = [breaks[0]]
        for x in breaks[1:]:
            if x - clean[-1] > 1e-6:
                clean.append(x)
        val_u = 0.0
        for a, c in zip(clean[:-1], clean[1:]):
            tn, wn = (t16, w16) if (c - a) < 60.0 else (t24, w24)
            ps = 0.5 * (c - a) * tn + 0.5 * (c + a)
            ws = 0.5 * (c - a) * wn
            xp = np.sqrt(ps * ps + q * q + 2.0 * ps * q * ui) - mu
            xm = np.sqrt(ps * ps + q * q - 2.0 * ps * q * ui) - mu
            avg = 0.5 * (xp - xm); dif = 0.5 * (xp + xm); rad = np.sqrt(dif * dif + Delta * Delta)
            pos = dif >= 0.0
            y1 = np.where(pos, xp, -xm); y2 = np.where(pos, -xm, xp)
            term = g_pv_diff(avg + rad, y1, dmu, lam) + g_pv_diff(avg - rad, y2, dmu, lam)
            val_u += np.dot(ws, ps * ps * term)
        xp = np.sqrt(ps_tail * ps_tail + q * q + 2.0 * ps_tail * q * ui) - mu
        xm = np.sqrt(ps_tail * ps_tail + q * q - 2.0 * ps_tail * q * ui) - mu
        avg = 0.5 * (xp - xm); dif = 0.5 * (xp + xm); rad = np.sqrt(dif * dif + Delta * Delta)
        term = g_pv_diff(avg + rad, xp, dmu, lam) + g_pv_diff(avg - rad, -xm, dmu, lam)
        val_u += np.dot(ws_tail, jac_tail * ps_tail * ps_tail * term)
        tot += -wui * val_u / (4.0 * np.pi ** 2)
    return inv4H * Delta * Delta + tot

def find_dmu2_FF(Delta0, mu=MU, lam=LAM):
    inv4H = inv_4H_from_Delta0(Delta0, mu=mu, lam=lam)
    D_probe = 0.005 * Delta0
    def min_over_q(dmu):
        res = optimize.minimize_scalar(
            lambda qr: dOmega_FF_exact(D_probe, qr * dmu, dmu, inv4H, mu=mu, lam=lam, n_u=64),
            bounds=(1.10, 1.30), method="bounded", options={"xatol": 1e-5}
        )
        return res.fun, res.x
    dmu2 = optimize.brentq(lambda dm: min_over_q(dm)[0], 0.72 * Delta0, 0.85 * Delta0, xtol=1e-4)
    _, qr2 = min_over_q(dmu2)
    return dmu2, qr2, inv4H

def dOmega_LO_FFsub(Delta, q, dmu, inv4H, p_cut=1400.0, nk_z=12, mu=MU, lam=LAM):
    """Exact 1D Bloch-space LO free energy with mode-by-mode FF UV subtraction."""
    if Delta == 0.0:
        return 0.0
    base = 2.0 * dOmega_FF_exact(Delta, q, dmu, inv4H, mu=mu, lam=lam, n_u=64)
    kz_n, kz_w = np.polynomial.legendre.leggauss(nk_z)
    kzs = 0.5 * q * (kz_n + 1.0); wkzs = q * kz_w
    breaks = [0.0, 220.0, 340.0, 460.0, 650.0, p_cut]
    kps = []; wkps = []
    for a, c in zip(breaks[:-1], breaks[1:]):
        n = 20 if c <= 650.0 else 16
        tn, wn = np.polynomial.legendre.leggauss(n)
        kps.append(0.5 * (c - a) * tn + 0.5 * (c + a))
        wkps.append(0.5 * (c - a) * wn)
    kps = np.concatenate(kps); wkps = np.concatenate(wkps)
    Gstep = 2.0 * q
    corr = 0.0
    for kz, wkz in zip(kzs, wkzs):
        for kp, wkp in zip(kps, wkps):
            if kp >= p_cut:
                continue
            pz_max = np.sqrt(p_cut * p_cut - kp * kp)
            n_lo = int(np.ceil((-pz_max - kz) / Gstep))
            n_hi = int(np.floor((pz_max - kz) / Gstep))
            if n_hi <= n_lo:
                continue
            ns = np.arange(n_lo, n_hi + 1)
            xi = np.sqrt(kp * kp + (kz + Gstep * ns) ** 2) - mu
            par = np.where(ns % 2 == 0, 1.0, -1.0)
            H = np.diag(par * xi) + np.diag(np.full(len(ns) - 1, Delta), 1) + np.diag(np.full(len(ns) - 1, Delta), -1)
            ev = eigvalsh(H)
            full_s = np.sum(g_pv(ev, dmu, lam) - g_pv(xi, dmu, lam))
            a = par[:-1] * xi[:-1]; c = par[1:] * xi[1:]
            avg = 0.5 * (a + c); rad = np.sqrt((0.5 * (a - c)) ** 2 + Delta * Delta)
            edge_s = np.sum(g_pv(avg + rad, dmu, lam) + g_pv(avg - rad, dmu, lam)
                            - g_pv(xi[:-1], dmu, lam) - g_pv(xi[1:], dmu, lam))
            corr += -2.0 * (kp * wkp / (2.0 * np.pi)) * (wkz / (2.0 * np.pi)) * (full_s - edge_s)
    return base + corr

def generate_ibz_grid(M, structure):
    pts_1d = (np.arange(M) + 0.5) / M
    k_list = []; w_list = []
    for iz in range(M):
        for iy in range(iz + 1):
            for ix in range(iy + 1):
                mult = 1.0 if ix == iy == iz else (3.0 if (ix == iy or iy == iz) else 6.0)
                k_list.append((pts_1d[ix], pts_1d[iy], pts_1d[iz]))
                w_list.append(mult)
    k_arr = np.array(k_list); w_arr = np.array(w_list)
    if structure == "BCC":
        w_arr = w_arr * (8.0 / np.sum(w_arr))
    elif structure == "FCC":
        folded = {}
        for (ix, iy, iz), mult in zip(
            [(int(round(a * M - 0.5)), int(round(b * M - 0.5)), int(round(c * M - 0.5))) for a, b, c in k_list],
            w_list
        ):
            s = ix + iy + iz; s_max = 3 * (M - 1)
            key = (M - 1 - iz, M - 1 - iy, M - 1 - ix) if 2 * s > s_max else (ix, iy, iz)
            folded[key] = folded.get(key, 0.0) + mult
        k_arr = np.array([((ix + 0.5) / M, (iy + 0.5) / M, (iz + 0.5) / M) for ix, iy, iz in folded.keys()])
        w_arr = np.array(list(folded.values()))
        w_arr = w_arr * (4.0 / np.sum(w_arr))
    else:
        raise ValueError(structure)
    return k_arr, w_arr

def _eval_kpoint_3d(args):
    kvec, wk, Delta, q, dmu, p_cut, structure, mu, lam = args
    if structure == "BCC":
        Gstep = 2.0 * q
        Dmax = int(np.ceil((p_cut + np.linalg.norm(kvec)) / Gstep)) + 1
        r = np.arange(-Dmax, Dmax + 1)
        ll, mm, nn = np.meshgrid(r, r, r, indexing="ij")
        ll = ll.ravel(); mm = mm.ravel(); nn = nn.ravel()
        pmag = np.sqrt((kvec[0] + Gstep * ll) ** 2 + (kvec[1] + Gstep * mm) ** 2 + (kvec[2] + Gstep * nn) ** 2)
        mask = pmag <= p_cut
        ll, mm, nn = ll[mask], mm[mask], nn[mask]
        xi = pmag[mask] - mu
        N = len(xi)
        if N <= 1:
            return 0.0, N
        parity = np.where((ll + mm + nn) % 2 == 0, 1.0, -1.0)
        idx_map = {(int(l), int(m), int(n)): i for i, (l, m, n) in enumerate(zip(ll, mm, nn))}
        shifts = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    elif structure in ("FCC", "FCC_conv"):
        Gstep = 2.0 * q / np.sqrt(3.0)
        Dmax = int(np.ceil((p_cut + np.linalg.norm(kvec)) / Gstep)) + 1
        r = np.arange(-Dmax, Dmax + 1)
        ll, mm, nn = np.meshgrid(r, r, r, indexing="ij")
        ll = ll.ravel(); mm = mm.ravel(); nn = nn.ravel()
        if structure == "FCC":
            bcc_mask = ((ll & 1) == (mm & 1)) & ((mm & 1) == (nn & 1))
            ll, mm, nn = ll[bcc_mask], mm[bcc_mask], nn[bcc_mask]
        pmag = np.sqrt((kvec[0] + Gstep * ll) ** 2 + (kvec[1] + Gstep * mm) ** 2 + (kvec[2] + Gstep * nn) ** 2)
        mask = pmag <= p_cut
        ll, mm, nn = ll[mask], mm[mask], nn[mask]
        xi = pmag[mask] - mu
        N = len(xi)
        if N <= 1:
            return 0.0, N
        parity = np.where((ll & 1) == 0, 1.0, -1.0)
        idx_map = {(int(l), int(m), int(n)): i for i, (l, m, n) in enumerate(zip(ll, mm, nn))}
        shifts = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]
    else:
        raise ValueError(structure)

    H = np.diag(parity * xi)
    edges_i = []; edges_j = []
    for i, (l, m, n) in enumerate(zip(ll, mm, nn)):
        li, mi, ni = int(l), int(m), int(n)
        for dl, dm, dn in shifts:
            j = idx_map.get((li + dl, mi + dm, ni + dn))
            if j is not None:
                H[i, j] = Delta; H[j, i] = Delta
                edges_i.append(i); edges_j.append(j)

    evals = eigvalsh(H)
    full_sum = np.sum(g_pv(evals, dmu, lam) - g_pv(xi, dmu, lam))
    if edges_i:
        ei = np.array(edges_i); ej = np.array(edges_j)
        a = parity[ei] * xi[ei]; c = parity[ej] * xi[ej]
        avg = 0.5 * (a + c); rad = np.sqrt((0.5 * (a - c)) ** 2 + Delta * Delta)
        edge_sum = np.sum(g_pv(avg + rad, dmu, lam) + g_pv(avg - rad, dmu, lam)
                          - g_pv(xi[ei], dmu, lam) - g_pv(xi[ej], dmu, lam))
    else:
        edge_sum = 0.0
    return -2.0 * wk * (full_sum - edge_sum) / ((2.0 * np.pi) ** 3), N

def dOmega_3D_FFsub(Delta, q, dmu, inv4H, structure="BCC", p_cut=1100.0, M=6,
                    mu=MU, lam=LAM, executor=None):
    if Delta == 0.0:
        return 0.0, 0.0
    P = 6 if structure == "BCC" else 8
    base = P * dOmega_FF_exact(Delta, q, dmu, inv4H, mu=mu, lam=lam, n_u=64)
    if structure == "FCC_conv":
        # Conventional cubic BZ [0, G]^3 with weight sum 1.0 (vol = G^3, 4x smaller BZ, 4x larger matrix)
        k_dimless, w_dimless = generate_ibz_grid(M, "BCC")
        w_dimless = w_dimless * (1.0 / 8.0)  # sum = 1.0 over [0, G]^3 = 1/8 of [-G, G]^3 -> factor 8 for octants?
        # Wait: [-G/2, G/2]^3 has vol G^3, so [0, G/2]^3 has vol G^3/8 and 8 octants => scale = G/2, sum(w) = 8!
        k_scale = q / np.sqrt(3.0)
        k_dimless, w_dimless = generate_ibz_grid(M, "BCC")
    else:
        k_dimless, w_dimless = generate_ibz_grid(M, structure)
        k_scale = q if structure == "BCC" else (2.0 * q / np.sqrt(3.0))
    tasks = [(kv * k_scale, wv * (k_scale ** 3), Delta, q, dmu, p_cut, structure, mu, lam)
             for kv, wv in zip(k_dimless, w_dimless)]
    res = list(executor.map(_eval_kpoint_3d, tasks)) if executor else [_eval_kpoint_3d(t) for t in tasks]
    return base + sum(r[0] for r in res), float(np.mean([r[1] for r in res]))

# --- Independent 3-Flavor CubeX 3D Bloch Diagonalization ---
def _generate_cubex_bz(M):
    pts = (np.arange(M) + 0.5) / M
    k_list = []; w_list = []
    for iz in range(M):
        for iy in range(M):
            for ix in range(iy + 1):
                k_list.append((pts[ix], pts[iy], pts[iz]))
                w_list.append(1.0 if ix == iy else 2.0)
    k_arr = np.array(k_list); w_arr = np.array(w_list)
    w_arr *= 4.0 / np.sum(w_arr)
    return k_arr, w_arr

def _eval_kpoint_cubex_3f(args):
    kvec, wk, D2, D3, q, dmu_B1, dmu_43, dmu_42, dz, p_cut, mu, lam = args
    Gstep = 2.0 * q / np.sqrt(3.0)
    Dmax = int(np.ceil((p_cut + np.linalg.norm(kvec)) / Gstep)) + 1
    r = np.arange(-Dmax, Dmax + 1)
    ll, mm, nn = np.meshgrid(r, r, r, indexing="ij")
    ll = ll.ravel(); mm = mm.ravel(); nn = nn.ravel()
    bcc = ((ll & 1) == (mm & 1)) & ((mm & 1) == (nn & 1))
    ll, mm, nn = ll[bcc], mm[bcc], nn[bcc]
    pmag = np.sqrt((kvec[0] + Gstep * ll) ** 2 + (kvec[1] + Gstep * mm) ** 2 + (kvec[2] + Gstep * nn) ** 2)
    mask = pmag <= p_cut
    ll, mm, nn = ll[mask], mm[mask], nn[mask]
    xi = pmag[mask] - mu
    N = len(xi)
    if N <= 1:
        return 0.0, 0.0, N
    idx_map = {(int(l), int(m), int(n)): i for i, (l, m, n) in enumerate(zip(ll, mm, nn))}
    parity = np.where((ll & 1) == 0, 1.0, -1.0)
    shifts3 = [(-1, 1, 1), (1, -1, 1)]
    H1 = np.diag(parity * xi); e1i = []; e1j = []
    for i, (l, m, n) in enumerate(zip(ll, mm, nn)):
        li, mi, ni = int(l), int(m), int(n)
        for dl, dm, dn in shifts3:
            j = idx_map.get((li + dl, mi + dm, ni + dn))
            if j is not None:
                H1[i, j] = D3; H1[j, i] = D3
                e1i.append(i); e1j.append(j)
    ev1 = eigvalsh(H1)
    full1 = np.sum(g_pv(ev1, dmu_B1, lam) - g_pv(xi, dmu_B1, lam))
    if e1i:
        ei = np.array(e1i); ej = np.array(e1j)
        aa = parity[ei] * xi[ei]; bb = parity[ej] * xi[ej]
        avg = 0.5 * (aa + bb); rad = np.sqrt((0.5 * (aa - bb)) ** 2 + D3 * D3)
        edge1 = np.sum(g_pv(avg + rad, dmu_B1, lam) + g_pv(avg - rad, dmu_B1, lam)
                       - g_pv(xi[ei], dmu_B1, lam) - g_pv(xi[ej], dmu_B1, lam))
    else:
        edge1 = 0.0
    corr_B12 = -2.0 * wk * (full1 - edge1) / ((2.0 * np.pi) ** 3)

    even_idx = np.where((ll & 1) == 0)[0]; odd_idx = np.where((ll & 1) != 0)[0]
    ev_pos = {int(g): idx for idx, g in enumerate(even_idx)}
    od_pos = {int(g): idx for idx, g in enumerate(odd_idx)}
    waves3 = [(-1, 1, 1), (1, -1, -1), (1, -1, 1), (-1, 1, -1)]
    waves2 = [(1, 1, 1), (-1, -1, -1), (-1, -1, 1), (1, 1, -1)]

    def eval_B4_sector(u_idx, h_idx, h_pos):
        nu = len(u_idx); nh = len(h_idx)
        diag = np.empty(nu + 2 * nh)
        diag[:nu] = xi[u_idx]
        diag[nu:nu + nh] = -xi[h_idx] + 2.0 * dmu_43
        diag[nu + nh:] = -xi[h_idx] + 2.0 * dmu_42
        H4 = np.diag(diag).astype(np.complex128)
        edge_f = 0.0
        for iu, gu in enumerate(u_idx):
            lu, mu_, nu_ = int(ll[gu]), int(mm[gu]), int(nn[gu])
            xu = xi[gu]
            for dl, dm, dn in waves3:
                gh = idx_map.get((lu + dl, mu_ + dm, nu_ + dn))
                if gh is not None:
                    ih = h_pos[gh]
                    val = D3 * np.exp(1j * Gstep * dn * dz)
                    H4[iu, nu + ih] = val; H4[nu + ih, iu] = np.conj(val)
                    a_e = xu; b_e = -xi[gh] + 2.0 * dmu_43
                    avg_e = 0.5 * (a_e + b_e); rad_e = np.sqrt((0.5 * (a_e - b_e)) ** 2 + D3 * D3)
                    edge_f += (_f1_pv((avg_e + rad_e) ** 2, lam) + _f1_pv((avg_e - rad_e) ** 2, lam)
                               - _f1_pv(a_e ** 2, lam) - _f1_pv(b_e ** 2, lam))
            if D2 != 0.0:
                for dl, dm, dn in waves2:
                    gh = idx_map.get((lu + dl, mu_ + dm, nu_ + dn))
                    if gh is not None:
                        ih = h_pos[gh]
                        H4[iu, nu + nh + ih] = D2; H4[nu + nh + ih, iu] = D2
                        a_e = xu; b_e = -xi[gh] + 2.0 * dmu_42
                        avg_e = 0.5 * (a_e + b_e); rad_e = np.sqrt((0.5 * (a_e - b_e)) ** 2 + D2 * D2)
                        edge_f += (_f1_pv((avg_e + rad_e) ** 2, lam) + _f1_pv((avg_e - rad_e) ** 2, lam)
                                   - _f1_pv(a_e ** 2, lam) - _f1_pv(b_e ** 2, lam))
        ev4 = eigvalsh(H4)
        full_f = np.sum(_f1_pv(ev4 * ev4, lam) - _f1_pv(diag * diag, lam))
        return full_f - edge_f

    corr_B4 = -1.0 * wk * (eval_B4_sector(even_idx, odd_idx, od_pos) + eval_B4_sector(odd_idx, even_idx, ev_pos)) / ((2.0 * np.pi) ** 3)
    return corr_B12, corr_B4, N

def dOmega_3f_CubeX_Bloch(D2, D3, q, dmu0, chi, inv4H, dz=0.0, p_cut=850.0, M=4, mu=MU, lam=LAM, executor=None):
    dmu_B1 = dmu0 - 0.5 * chi; dmu_43 = dmu0 + 0.5 * chi; dmu_42 = -(dmu0 + 0.5 * chi)
    base_B12 = 4.0 * dOmega_FF_exact(D3, q, dmu_B1, inv4H, mu=mu, lam=lam, n_u=64)
    base_B4 = 2.0 * dOmega_FF_exact(D3, q, dmu_43, inv4H, mu=mu + dmu_43, lam=lam, n_u=64) + (
              2.0 * dOmega_FF_exact(D2, q, abs(dmu_42), inv4H, mu=mu + dmu_42, lam=lam, n_u=64) if D2 != 0.0 else 0.0)
    Gstep = 2.0 * q / np.sqrt(3.0)
    k_dim, w_dim = _generate_cubex_bz(M)
    tasks = [(kv * Gstep, wv * (Gstep ** 3), D2, D3, q, dmu_B1, dmu_43, dmu_42, dz, p_cut, mu, lam)
             for kv, wv in zip(k_dim, w_dim)]
    res = list(executor.map(_eval_kpoint_cubex_3f, tasks)) if executor else [_eval_kpoint_cubex_3f(t) for t in tasks]
    return base_B12 + sum(r[0] for r in res), base_B4 + sum(r[1] for r in res)

# ==============================================================================
# PART B: Weak-Coupling HDET 1D-Ray 2x2 Magnus + 3x3 SU(1,2) Riccati Solver
# ==============================================================================
ETA_WC = optimize.brentq(lambda x: 0.5 / x * np.log((x + 1.0) / (x - 1.0)) - 1.0, 1.1, 1.3, xtol=1e-15)
DMU2_WC = 1.0 / (2.0 * np.sqrt(ETA_WC * ETA_WC - 1.0))
D_2SC = 2.0 ** (1.0 / 3.0)
X2_WC = 8.0 * D_2SC * DMU2_WC  # 7.6042544

def ff_dOm_dD_exact(D, q, dmu, Delta_2SC=1.0):
    if D == 0.0:
        return 0.0
    dmu = abs(dmu)
    if q == 0.0:
        return D * (np.log(D / Delta_2SC) + (0.0 if dmu <= D else np.arccosh(dmu / D)))
    def H(x):
        return 0.0 if x <= 1.0 else (x * np.arccosh(x) - np.sqrt(x * x - 1.0))
    ap = (q + dmu) / D; am = (q - dmu) / D
    sgn = 1.0 if am >= 0.0 else -1.0
    return D * (np.log(D / Delta_2SC) + (D / (2.0 * q)) * (H(ap) + sgn * H(abs(am))))

def ff_Omega_exact(D, q, dmu, Delta_2SC=1.0):
    if D == 0.0:
        return 0.0
    dmu = abs(dmu)
    pts = [0.0] + [c for c in (abs(q - dmu), q + dmu) if 0.0 < c < D] + [D]
    pts = sorted(set(pts))
    t, w = np.polynomial.legendre.leggauss(24)
    return sum(np.dot(0.5 * (b - a) * w, [ff_dOm_dD_exact(x, q, dmu, Delta_2SC) for x in 0.5 * (b - a) * t + 0.5 * (b + a)])
               for a, b in zip(pts[:-1], pts[1:]))

def ff_dn_exact(D, q, dmu):
    if D == 0.0:
        return 0.0
    sgn_mu = 1.0 if dmu >= 0.0 else -1.0
    dmu = abs(dmu)
    if q == 0.0:
        return sgn_mu * (0.5 * dmu if dmu <= D else 0.5 * (dmu - np.sqrt(dmu * dmu - D * D)))
    def F_even(x):
        ax = abs(x)
        if ax <= D:
            return 0.5 * x * x
        s = np.sqrt(ax * ax - D * D)
        return 0.5 * (x * x - ax * s + D * D * np.arccosh(ax / D))
    return sgn_mu * (F_even(dmu + q) - F_even(dmu - q)) / (4.0 * q)

def crystal_wavevectors(name):
    k = 1.0 / np.sqrt(3.0)
    if name == "LO":
        return np.array([[0.0, 0.0, 1.0], [0.0, 0.0, -1.0]]), None
    if name == "BCC":
        return np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dtype=float), None
    if name == "FCC":
        return np.array([[sx * k, sy * k, sz * k] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], dtype=float), None
    if name == "2PW":
        return np.array([[0.0, 0.0, 1.0]]), np.array([[0.0, 0.0, 1.0]])
    if name == "CubeX":
        q2 = k * np.array([[1, 1, 1], [-1, -1, -1], [-1, -1, 1], [1, 1, -1]], dtype=float)
        q3 = k * np.array([[-1, 1, 1], [1, -1, -1], [1, -1, 1], [-1, 1, -1]], dtype=float)
        return q2, q3
    if name == "2Cube45z":
        q2 = k * np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], dtype=float)
        s2 = np.sqrt(2.0)
        q3 = k * np.array([[s2, 0, 1], [-s2, 0, -1], [-s2, 0, 1], [s2, 0, -1],
                           [0, s2, 1], [0, -s2, -1], [0, -s2, 1], [0, s2, -1]], dtype=float)
        return q2, q3
    raise ValueError(name)

def generate_rays(n_theta, n_phi, sym="octant"):
    ct_n, ct_w = np.polynomial.legendre.leggauss(n_theta)
    if sym == "cubex":
        ct = 0.5 * (ct_n + 1.0); w_ct = ct_w * 0.5
        phi_n, phi_w = np.polynomial.legendre.leggauss(n_phi)
        phi = 0.5 * np.pi * (phi_n + 1.0); w_phi = 0.5 * phi_w
    elif sym == "octant":
        ct = 0.5 * (ct_n + 1.0); w_ct = ct_w * 0.5
        phi_n, phi_w = np.polynomial.legendre.leggauss(n_phi)
        phi = 0.125 * np.pi * (phi_n + 1.0); w_phi = 0.5 * phi_w
    elif sym == "axial_sym":
        ct = 0.5 * (ct_n + 1.0); w_ct = ct_w * 0.5
        phi = np.array([0.0]); w_phi = np.array([1.0])
    elif sym == "axial_full":
        ct = ct_n; w_ct = ct_w * 0.5
        phi = np.array([0.0]); w_phi = np.array([1.0])
    else:
        raise ValueError(sym)
    CT, PHI = np.meshgrid(ct, phi, indexing="ij")
    WCT, WPHI = np.meshgrid(w_ct, w_phi, indexing="ij")
    st = np.sqrt(np.maximum(0.0, 1.0 - CT * CT))
    v_hat = np.stack([(st * np.cos(PHI)).ravel(), (st * np.sin(PHI)).ravel(), CT.ravel()], axis=1)
    w_v = (WCT * WPHI).ravel(); w_v /= np.sum(w_v)
    return v_hat, w_v

def generate_omega_grid(n_omega, scale=1.0, w_max=22.0):
    t, w = np.polynomial.legendre.leggauss(n_omega)
    u = 0.5 * (t + 1.0); u_max = w_max / (1.0 + w_max); us = u * u_max
    return scale * us / (1.0 - us), w * (0.5 * u_max * scale / ((1.0 - us) ** 2))

def _magnus_2x2_step(b, D_mid, c, h):
    chalf = 0.5 * c
    lam = np.sqrt(chalf * chalf + np.abs(D_mid) ** 2)
    lam = np.where(np.real(lam) < 0.0, -lam, lam)
    e2 = np.exp(-2.0 * lam * h)
    t = (1.0 - e2) / ((1.0 + e2) * lam)
    return (-1j * D_mid * t + (1.0 - chalf * t) * b) / ((1.0 + chalf * t) + 1j * np.conj(D_mid) * t * b)

def _su12_strang_step(b3, b2, D3_mid, D2_mid, ec3, ec2, h):
    b3 = ec3 * b3; b2 = ec2 * b2
    om = np.sqrt(np.abs(D3_mid) ** 2 + np.abs(D2_mid) ** 2)
    mask = om > 1e-14; safe = np.where(mask, om, 1.0)
    n3 = np.where(mask, D3_mid / safe, 0.0); n2 = np.where(mask, D2_mid / safe, 0.0)
    ho = h * om; em2 = np.exp(-2.0 * ho)
    tau = (1.0 - em2) / (1.0 + em2); inv_g = 2.0 * np.exp(-ho) / (1.0 + em2)
    dot_nb = np.conj(n3) * b3 + np.conj(n2) * b2
    den = 1.0 + 1j * tau * dot_nb; coef = (1.0 - inv_g) * dot_nb
    b3 = (-1j * tau * n3 + inv_g * b3 + coef * n3) / den
    b2 = (-1j * tau * n2 + inv_g * b2 + coef * n2) / den
    return ec3 * b3, ec2 * b2

def _eval_omega_riccati(args):
    (w, ww, Delta2, Delta3, dmu_2, dmu_3, k2, e_ph2, k3, e_ph3,
     w_rep, s_nodes, s_mids, wt_node, h, L_avg, L_warm_min, L_warm_max) = args
    has2 = k2 is not None; has3 = k3 is not None
    M = len(w_rep); n_avg = len(s_mids)
    c3 = 2.0 * w + 1j * dmu_3; c2 = 2.0 * w + 1j * dmu_2
    ff_G2 = ff_G3 = ff_Gs = ff_Gd = 0.0
    if has2:
        z2 = w + 0.5j * (dmu_2 + k2)
        E2 = np.sqrt(z2 * z2 + Delta2 * Delta2); E2 = np.where(np.real(E2) < 0.0, -E2, E2)
        ff_G2 = np.dot(w_rep, np.sum(np.real(Delta2 / E2 - Delta2 / z2), axis=1))
        ff_Gs = np.dot(w_rep, np.sum(np.real(0.25j * (Delta2 ** 2) / (z2 ** 2) + 0.5j * (z2 / E2 - 1.0)), axis=1))
        B2_init = (-1j * Delta2 / (z2 + E2)) * e_ph2; A2_init = (-1j * Delta2 / (z2 + E2)) * np.conj(e_ph2)
    if has3:
        z3 = w + 0.5j * (dmu_3 + k3)
        E3 = np.sqrt(z3 * z3 + Delta3 * Delta3); E3 = np.where(np.real(E3) < 0.0, -E3, E3)
        ff_G3 = np.dot(w_rep, np.sum(np.real(Delta3 / E3 - Delta3 / z3), axis=1))
        ff_Gd = np.dot(w_rep, np.sum(np.real(0.25j * (Delta3 ** 2) / (z3 ** 2) + 0.5j * (z3 / E3 - 1.0)), axis=1))
        B3_init = (-1j * Delta3 / (z3 + E3)) * e_ph3; A3_init = (-1j * Delta3 / (z3 + E3)) * np.conj(e_ph3)
    ff_Gu = ff_Gs + ff_Gd
    L_warm = min(max(L_warm_min, 5.5 / w), L_warm_max)
    n_warm = max(4, int(np.ceil(L_warm / h)))
    s_start = -n_warm * h; s_end = L_avg + n_warm * h
    f2_nodes = [(e_ph2 * np.exp(1j * k2 * sv)).sum(axis=1) for sv in s_nodes] if has2 else None
    f3_nodes = [(e_ph3 * np.exp(1j * k3 * sv)).sum(axis=1) for sv in s_nodes] if has3 else None
    f2_mids = [(e_ph2 * np.exp(1j * k2 * sv)).sum(axis=1) for sv in s_mids] if has2 else None
    f3_mids = [(e_ph3 * np.exp(1j * k3 * sv)).sum(axis=1) for sv in s_mids] if has3 else None

    if has3 and not has2:
        ech3 = np.exp(-c3 * h)
        B3_d = (-1j * Delta3 / c3) * (1.0 - ech3) / (np.exp(0.5j * k3 * h) - ech3 * np.exp(-0.5j * k3 * h))
        ic3 = B3_d * e_ph3; ic3a = B3_d * np.conj(e_ph3)
        b3 = (B3_init * np.exp(1j * k3 * s_start)).sum(axis=1)
        nrm = np.abs(b3); b3 = np.where(nrm > 0.92, b3 * (0.92 / np.maximum(nrm, 1e-30)), b3)
        for j in range(n_warm):
            b3 = _magnus_2x2_step(b3, Delta3 * (e_ph3 * np.exp(1j * k3 * (s_start + (j + 0.5) * h))).sum(axis=1), c3, h)
        b3_arr = np.empty((n_avg + 1, M), dtype=np.complex128); b3_arr[0] = b3
        for j in range(n_avg):
            b3 = _magnus_2x2_step(b3, Delta3 * f3_mids[j], c3, h); b3_arr[j + 1] = b3
        a3 = (A3_init * np.exp(-1j * k3 * s_end)).sum(axis=1)
        nrm = np.abs(a3); a3 = np.where(nrm > 0.92, a3 * (0.92 / np.maximum(nrm, 1e-30)), a3)
        for j in range(n_warm):
            a3 = _magnus_2x2_step(a3, Delta3 * np.conj((e_ph3 * np.exp(1j * k3 * (s_end - (j + 0.5) * h))).sum(axis=1)), c3, h)
        dG3 = dGd = 0.0
        for j in range(n_avg, -1, -1):
            sv = s_nodes[j]; bb3 = b3_arr[j]; ff3 = f3_nodes[j]
            ab3 = a3 * bb3; invD = 1.0 / (1.0 - ab3); ep = np.exp(1j * k3 * sv)
            b3_1 = (ic3 * ep).sum(axis=1); a3_1 = (ic3a * np.conj(ep)).sum(axis=1)
            wt = wt_node[j]
            dG3 += wt * np.dot(w_rep, np.real(-1j * invD * (bb3 * np.conj(ff3) + a3 * ff3)) - np.real(-1j * (b3_1 * np.conj(ff3) + a3_1 * ff3)))
            dGd += wt * np.dot(w_rep, np.real(-1j * ab3 * invD) - np.real(-1j * a3_1 * b3_1))
            if j > 0:
                a3 = _magnus_2x2_step(a3, Delta3 * np.conj(f3_mids[j - 1]), c3, h)
        return (0.0, ww * (dG3 + ff_G3), ww * (dGd + ff_Gd), ww * (dGd + ff_Gd), 0.0)
    else:
        n_sub = max(1, int(np.ceil(w * h / 0.25))); h_sub = h / n_sub
        ec3 = np.exp(-0.5 * c3 * h_sub); ec2 = np.exp(-0.5 * c2 * h_sub)
        ech3 = ec3 * ec3; ech2 = ec2 * ec2
        B3_d = (-1j * Delta3 * h_sub * ec3) / (np.exp(0.5j * k3 * h_sub) - ech3 * np.exp(-0.5j * k3 * h_sub))
        B2_d = (-1j * Delta2 * h_sub * ec2) / (np.exp(0.5j * k2 * h_sub) - ech2 * np.exp(-0.5j * k2 * h_sub))
        ic3 = B3_d * e_ph3; ic3a = B3_d * np.conj(e_ph3); ic2 = B2_d * e_ph2; ic2a = B2_d * np.conj(e_ph2)
        b3 = (B3_init * np.exp(1j * k3 * s_start)).sum(axis=1); b2 = (B2_init * np.exp(1j * k2 * s_start)).sum(axis=1)
        nrm = np.sqrt(np.abs(b3) ** 2 + np.abs(b2) ** 2); fac = np.where(nrm > 0.92, 0.92 / np.maximum(nrm, 1e-30), 1.0)
        b3 *= fac; b2 *= fac
        for j in range(n_warm):
            s0 = s_start + j * h
            for isub in range(n_sub):
                sm = s0 + (isub + 0.5) * h_sub
                b3, b2 = _su12_strang_step(b3, b2, Delta3 * (e_ph3 * np.exp(1j * k3 * sm)).sum(axis=1),
                                           Delta2 * (e_ph2 * np.exp(1j * k2 * sm)).sum(axis=1), ec3, ec2, h_sub)
        b3_arr = np.empty((n_avg + 1, M), dtype=np.complex128); b2_arr = np.empty((n_avg + 1, M), dtype=np.complex128)
        b3_arr[0] = b3; b2_arr[0] = b2
        for j in range(n_avg):
            if n_sub == 1:
                b3, b2 = _su12_strang_step(b3, b2, Delta3 * f3_mids[j], Delta2 * f2_mids[j], ec3, ec2, h_sub)
            else:
                s0 = s_nodes[j]
                for isub in range(n_sub):
                    sm = s0 + (isub + 0.5) * h_sub
                    b3, b2 = _su12_strang_step(b3, b2, Delta3 * (e_ph3 * np.exp(1j * k3 * sm)).sum(axis=1),
                                               Delta2 * (e_ph2 * np.exp(1j * k2 * sm)).sum(axis=1), ec3, ec2, h_sub)
            b3_arr[j + 1] = b3; b2_arr[j + 1] = b2
        a3 = (A3_init * np.exp(-1j * k3 * s_end)).sum(axis=1); a2 = (A2_init * np.exp(-1j * k2 * s_end)).sum(axis=1)
        nrm = np.sqrt(np.abs(a3) ** 2 + np.abs(a2) ** 2); fac = np.where(nrm > 0.92, 0.92 / np.maximum(nrm, 1e-30), 1.0)
        a3 *= fac; a2 *= fac
        for j in range(n_warm):
            s0 = s_end - j * h
            for isub in range(n_sub):
                sm = s0 - (isub + 0.5) * h_sub
                a3, a2 = _su12_strang_step(a3, a2, Delta3 * np.conj((e_ph3 * np.exp(1j * k3 * sm)).sum(axis=1)),
                                           Delta2 * np.conj((e_ph2 * np.exp(1j * k2 * sm)).sum(axis=1)), ec3, ec2, h_sub)
        dG2 = dG3 = dGu = dGd = dGs = 0.0
        for j in range(n_avg, -1, -1):
            sv = s_nodes[j]; bb3 = b3_arr[j]; bb2 = b2_arr[j]; ff3 = f3_nodes[j]; ff2 = f2_nodes[j]
            ab3 = a3 * bb3; ab2 = a2 * bb2; ab = ab3 + ab2; invD = 1.0 / (1.0 - ab)
            ep3 = np.exp(1j * k3 * sv); b3_1 = (ic3 * ep3).sum(axis=1); a3_1 = (ic3a * np.conj(ep3)).sum(axis=1)
            ep2 = np.exp(1j * k2 * sv); b2_1 = (ic2 * ep2).sum(axis=1); a2_1 = (ic2a * np.conj(ep2)).sum(axis=1)
            wt = wt_node[j]
            dG3 += wt * np.dot(w_rep, np.real(-1j * invD * (bb3 * np.conj(ff3) + a3 * ff3)) - np.real(-1j * (b3_1 * np.conj(ff3) + a3_1 * ff3)))
            dG2 += wt * np.dot(w_rep, np.real(-1j * invD * (bb2 * np.conj(ff2) + a2 * ff2)) - np.real(-1j * (b2_1 * np.conj(ff2) + a2_1 * ff2)))
            dn_d1 = np.real(-1j * a3_1 * b3_1); dn_s1 = np.real(-1j * a2_1 * b2_1)
            dGd += wt * np.dot(w_rep, np.real(-1j * ab3 * invD) - dn_d1)
            dGs += wt * np.dot(w_rep, np.real(-1j * ab2 * invD) - dn_s1)
            dGu += wt * np.dot(w_rep, np.real(-1j * ab * invD) - (dn_d1 + dn_s1))
            if j > 0:
                if n_sub == 1:
                    a3, a2 = _su12_strang_step(a3, a2, Delta3 * np.conj(f3_mids[j - 1]), Delta2 * np.conj(f2_mids[j - 1]), ec3, ec2, h_sub)
                else:
                    s0 = s_nodes[j]
                    for isub in range(n_sub):
                        sm = s0 - (isub + 0.5) * h_sub
                        a3, a2 = _su12_strang_step(a3, a2, Delta3 * np.conj((e_ph3 * np.exp(1j * k3 * sm)).sum(axis=1)),
                                                   Delta2 * np.conj((e_ph2 * np.exp(1j * k2 * sm)).sum(axis=1)), ec3, ec2, h_sub)
        return (ww * (dG2 + ff_G2), ww * (dG3 + ff_G3), ww * (dGu + ff_Gu), ww * (dGd + ff_Gd), ww * (dGs + ff_Gs))

def solve_hdet_block(Delta2, Delta3, q2_vecs, q3_vecs, dmu_2, dmu_3,
                     v_hat, w_v, omegas, w_omegas, r0_list=None, r0_3_list=None,
                     L_avg=16.0, L_warm_min=8.0, L_warm_max=100.0, ds=0.08, Delta_2SC=1.0, executor=None):
    Nv = len(v_hat)
    if r0_list is None:
        r0_list = np.zeros((1, 3))
    Nr0 = len(r0_list)
    v_rep = np.tile(v_hat, (Nr0, 1))
    w_rep = np.tile(w_v, Nr0) / Nr0
    r0_rep = np.repeat(r0_list, Nv, axis=0)
    r0_3_rep = np.repeat(r0_3_list, Nv, axis=0) if r0_3_list is not None else r0_rep.copy()
    has2 = (Delta2 != 0.0) and (q2_vecs is not None)
    has3 = (Delta3 != 0.0) and (q3_vecs is not None)
    k2 = 2.0 * (v_rep @ q2_vecs.T) if has2 else None
    e_ph2 = np.exp(2j * (r0_rep @ q2_vecs.T)) if has2 else None
    k3 = 2.0 * (v_rep @ q3_vecs.T) if has3 else None
    e_ph3 = np.exp(2j * (r0_3_rep @ q3_vecs.T)) if has3 else None
    n_avg = max(16, int(np.ceil(L_avg / ds))); h = L_avg / n_avg
    s_nodes = np.linspace(0.0, L_avg, n_avg + 1); s_mids = 0.5 * (s_nodes[:-1] + s_nodes[1:])
    wt_node = np.full(n_avg + 1, 1.0 / n_avg); wt_node[0] *= 0.5; wt_node[-1] *= 0.5
    tasks = [(omegas[iw], w_omegas[iw], Delta2, Delta3, dmu_2, dmu_3,
              k2, e_ph2, k3, e_ph3, w_rep, s_nodes, s_mids, wt_node, h, L_avg, L_warm_min, L_warm_max)
             for iw in range(len(omegas))]
    res = list(executor.map(_eval_omega_riccati, tasks)) if executor else [_eval_omega_riccati(t) for t in tasks]
    base_dD2 = len(q2_vecs) * ff_dOm_dD_exact(Delta2, np.linalg.norm(q2_vecs[0]), 0.5 * dmu_2, Delta_2SC) if has2 else 0.0
    base_dD3 = len(q3_vecs) * ff_dOm_dD_exact(Delta3, np.linalg.norm(q3_vecs[0]), 0.5 * dmu_3, Delta_2SC) if has3 else 0.0
    base_dn2 = len(q2_vecs) * ff_dn_exact(Delta2, np.linalg.norm(q2_vecs[0]), 0.5 * dmu_2) if has2 else 0.0
    base_dn3 = len(q3_vecs) * ff_dn_exact(Delta3, np.linalg.norm(q3_vecs[0]), 0.5 * dmu_3) if has3 else 0.0
    return {
        "dOm_dD2": base_dD2 + sum(r[0] for r in res),
        "dOm_dD3": base_dD3 + sum(r[1] for r in res),
        "dn_u": (base_dn2 + base_dn3) + sum(r[2] for r in res),
        "dn_d": -(base_dn3 + sum(r[3] for r in res)),
        "dn_s": -(base_dn2 + sum(r[4] for r in res)),
    }

def _qmc_r0_grid(N, L_scale, offset=0.17):
    g = 1.32471795724474602596
    a = np.array([1.0 / g, 1.0 / (g * g), 1.0 / (g * g * g)])
    idx = np.arange(1, N + 1)[:, None]
    return ((offset + idx * a[None, :]) % 1.0) * L_scale

def make_3f_r0_pair(struct, q, mode="incomm", N_base=2, offset=0.17):
    L_cell = np.sqrt(3.0) * np.pi / (2.0 * q)
    if mode == "incomm":
        r0_base = _qmc_r0_grid(N_base, L_cell, offset=offset)
        r0_2 = np.repeat(r0_base, 4, axis=0)
        r0_3 = r0_2.copy()
        for m in range(4):
            r0_3[m::4, 2] += (m + 0.5) / 4.0 * L_cell
        r0_xy = _qmc_r0_grid(N_base, L_cell, offset=offset + 0.41)[:, :2]
        r0_3[:, :2] += np.repeat(r0_xy, 4, axis=0)
        return r0_2, r0_3
    elif mode == "antiphase":
        r0_2 = _qmc_r0_grid(4 * N_base, L_cell, offset=offset)
        r0_3 = r0_2.copy(); r0_3[:, 2] -= 0.5 * L_cell
        return r0_2, r0_3
    raise ValueError(mode)

def _solve_3f_neutral_point(args):
    struct, mode, sym, nt, np_, eta, Dbar, N_base, offset, L_avg, ds, nw = args
    v_hat, w_v = generate_rays(nt, np_, sym=sym)
    omegas, w_omegas = generate_omega_grid(nw, scale=1.0, w_max=22.0)
    q2_d, q3_d = crystal_wavevectors(struct)
    D_2SC_ref = 1.0 / DMU2_WC
    r0_2, r0_3 = make_3f_r0_pair(struct, eta, mode=mode, N_base=N_base, offset=offset)
    b1_0 = solve_hdet_block(0.0, Dbar, None, eta * q3_d, 0.0, 2.0, v_hat, w_v, omegas, w_omegas,
                            r0_list=r0_3, L_avg=L_avg, ds=ds, Delta_2SC=D_2SC_ref)
    b4_0 = solve_hdet_block(Dbar, Dbar, eta * q2_d, eta * q3_d, -2.0, 2.0, v_hat, w_v, omegas, w_omegas,
                            r0_list=r0_2, r0_3_list=r0_3, L_avg=L_avg, ds=ds, Delta_2SC=D_2SC_ref)
    dF_0 = 2.0 * b1_0["dOm_dD3"] + b4_0["dOm_dD2"] + b4_0["dOm_dD3"]
    dng_0 = b1_0["dn_u"] + b4_0["dn_d"]
    if abs(dng_0) < 5e-4:
        return struct, mode, eta, Dbar, float(dF_0), float(dF_0), 0.0, float(dng_0), 0.0
    chi = -(2.0 / 3.0) * dng_0
    res_prev = (0.0, 2.0 * dng_0); f_val = 2.0 * dng_0; dF_c = dF_0
    for _ in range(4):
        b1_c = solve_hdet_block(0.0, Dbar, None, eta * q3_d, 0.0, 2.0 - chi, v_hat, w_v, omegas, w_omegas,
                                r0_list=r0_3, L_avg=L_avg, ds=ds, Delta_2SC=D_2SC_ref)
        b4_c = solve_hdet_block(Dbar, Dbar, eta * q2_d, eta * q3_d, -(2.0 + chi), 2.0 + chi, v_hat, w_v, omegas, w_omegas,
                                r0_list=r0_2, r0_3_list=r0_3, L_avg=L_avg, ds=ds, Delta_2SC=D_2SC_ref)
        dng_c = b1_c["dn_u"] + b4_c["dn_d"]
        f_val = 3.0 * chi + 2.0 * dng_c
        dF_c = 2.0 * b1_c["dOm_dD3"] + b4_c["dOm_dD2"] + b4_c["dOm_dD3"]
        if abs(f_val) < 5e-4:
            break
        c_old, f_old = res_prev
        if abs(chi - c_old) > 1e-10:
            slope = max(1.5, (f_val - f_old) / (chi - c_old))
            step = float(np.clip(-f_val / slope, -0.025, 0.025))
            chi_new = float(np.clip(chi + step, -0.6, 0.6))
        else:
            chi_new = -(2.0 / 3.0) * dng_c
        res_prev = (chi, f_val); chi = chi_new
    return struct, mode, eta, Dbar, float(dF_c), float(dF_0), float(chi), float(dng_0), float(f_val)

def analytic_beta_32(struct):
    """Exact closed-form GL quartic cross-term beta_32 (Rajagopal-Sharma 0605316 Eqs. (1729)-(1745))."""
    q2_d, q3_d = crystal_wavevectors(struct)
    tot = 0.0
    for qa in q2_d:
        for qb in q3_d:
            cphi = float(np.clip(np.dot(qa, qb), -1.0, 1.0))
            half = 0.5 * math.acos(cphi)
            sh = math.sin(half); ch = math.cos(half)
            arg = (ETA_WC * sh) ** 2 - 1.0
            if ch < 1e-12:
                # Antipodal limit phi -> pi: arctan(s/x)/x -> 1/s => 1 / [4 * eta^2 * (eta^2 - 1)]? Wait: x = eta*ch -> 0,
                # lim_{ch->0} (1/(4*eta*ch*s)) * (pi/2) diverges (antipodal 2PW singularity); none of 2PW(0), CubeX, 2Cube45z have phi=pi!
                raise ValueError("Antipodal wave pair (phi=pi)")
            if arg > 1e-12:
                s = math.sqrt(arg)
                j = math.atan(s / (ETA_WC * ch)) / (4.0 * ETA_WC * ch * s)
            elif arg < -1e-12:
                s = math.sqrt(-arg)
                j = math.atanh(s / (ETA_WC * ch)) / (4.0 * ETA_WC * ch * s)
            else:
                j = 1.0 / (4.0 * (ETA_WC * ch) ** 2)
            tot += j
    return float(tot)

def _omega_B4_hom_exact(D1, D2, D3, c_u, c_d, c_s):
    Dsum2 = D1 * D1 + D2 * D2 + D3 * D3
    if Dsum2 == 0.0:
        return 0.0
    raw = sorted([-12.0, -3.0, 3.0, 12.0, c_u, c_d, c_s, 0.0, 0.5 * (c_u + c_d), 0.5 * (c_u + c_s), 0.5 * (c_d + c_s)])
    pts = [raw[0]]
    for p in raw[1:]:
        if p - pts[-1] > 1e-6:
            pts.append(p)
    t16, w16 = np.polynomial.legendre.leggauss(16)
    xis = []; wxs = []
    for a, c in zip(pts[:-1], pts[1:]):
        xis.append(0.5 * (c - a) * t16 + 0.5 * (c + a)); wxs.append(0.5 * (c - a) * w16)
    t20, w20 = np.polynomial.legendre.leggauss(20)
    ss = 0.5 * (t20 + 1.0); ws = 0.5 * w20
    xis.extend([12.0 / ss, -12.0 / ss]); wxs.extend([ws * 12.0 / (ss * ss), ws * 12.0 / (ss * ss)])
    xis = np.concatenate(xis); wxs = np.concatenate(wxs)
    H = np.zeros((len(xis), 6, 6))
    H[:, 0, 0] = xis - c_u; H[:, 1, 1] = xis - c_d; H[:, 2, 2] = xis - c_s
    H[:, 3, 3] = -(xis - c_u); H[:, 4, 4] = -(xis - c_d); H[:, 5, 5] = -(xis - c_s)
    H[:, 0, 4] = H[:, 4, 0] = H[:, 1, 3] = H[:, 3, 1] = D3
    H[:, 0, 5] = H[:, 5, 0] = H[:, 2, 3] = H[:, 3, 2] = D2
    H[:, 1, 5] = H[:, 5, 1] = H[:, 2, 4] = H[:, 4, 2] = D1
    evs = eigvalsh(H)
    sumE = np.sum(np.abs(evs), axis=1)
    normE = 2.0 * (np.abs(xis - c_u) + np.abs(xis - c_d) + np.abs(xis - c_s))
    ref = 2.0 * Dsum2 / np.sqrt(xis * xis + 1.0)
    return -0.5 * Dsum2 * np.log(D_2SC) - 0.125 * np.dot(wxs, sumE - normE - ref)

def omega_hom_exact(D1, D2, D3, d_e, mu8, x):
    mu_e = 0.25 * x + d_e
    dr = mu8 / 3.0; dg = mu8 / 3.0; db = -2.0 * mu8 / 3.0
    om_n = -0.5 * d_e * d_e - 0.75 * (dr * dr + dg * dg + db * db)
    om_1 = ff_Omega_exact(abs(D3), 0.0, 0.5 * (mu_e + dr - dg), D_2SC)
    om_2 = ff_Omega_exact(abs(D2), 0.0, 0.5 * (mu_e - 0.5 * x + dr - db), D_2SC)
    om_3 = ff_Omega_exact(abs(D1), 0.0, 0.5 * (-0.5 * x + dg - db), D_2SC)
    return om_n + om_1 + om_2 + om_3 + _omega_B4_hom_exact(
        abs(D1), abs(D2), abs(D3),
        -2.0 / 3.0 * mu_e + dr, 1.0 / 3.0 * mu_e + dg, 1.0 / 3.0 * mu_e - 0.5 * x + db
    )

def _find_dmu2_worker(args):
    return find_dmu2_FF(*args)

# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================
def main():
    t_start = time.time()
    print(f"=== PC-003722 STANDALONE VERIFICATION SUITE (workers={N_WORKERS}) ===\n", flush=True)

    # --------------------------------------------------------------------------
    # SECTION 1: Two-Flavor Benchmarks (1502.03392 & 0811.2400)
    # --------------------------------------------------------------------------
    t0 = time.time()
    print("[1/4] Two-Flavor Pauli-Villars HDE/NJL Benchmarks (1502.03392 & 0811.2400)...", flush=True)
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        (dmu2_100, qr2_100, inv4H_100), (dmu2_800, _, _), (dmu2_80, _, inv4H_80) = list(
            ex.map(_find_dmu2_worker, [(100.0, 400.0, 400.0), (100.0, 400.0, 800.0), (80.0, 400.0, 400.0)])
        )
        def _min_bcs(dm):
            return optimize.minimize_scalar(lambda D: dOmega_BCS_exact(D, dm, inv4H_100), bounds=(50.0, 140.0), method="bounded").fun
        dmu1_100 = optimize.brentq(_min_bcs, 65.0, 82.0, xtol=1e-5)
        print(f"  FF-N (Lam=400, D0=100): dmu2/D0 = {dmu2_100/100:.5f} (q/dmu2={qr2_100:.5f}), BCS-N dmu1/D0 = {dmu1_100/100:.5f}")
        print(f"  FF-N (Lam=800, D0=100): dmu2/D0 = {dmu2_800/100:.5f} | (Lam=400, D0=80): dmu2/D0 = {dmu2_80/80:.5f}")
        assert abs(dmu2_100 / 100.0 - 0.7986) < 1e-3
        assert abs(dmu2_800 / 100.0 - 0.7838) < 1e-3
        assert abs(dmu2_80 / 80.0 - 0.7839) < 1e-3
        assert abs(dmu1_100 / 100.0 - 0.75016) < 2e-4

        # 1D LO Fig. 6(b) benchmark (Delta_0=80 MeV, dmu=0.775*80, q=0.9*80, D=0.44*80 -> pub -0.092)
        lo_bench = dOmega_LO_FFsub(0.44 * 80.0, 0.9 * 80.0, 0.775 * 80.0, inv4H_80, p_cut=1400.0, nk_z=12) / (4.0 * OMEGA0)
        print(f"  1D LO Fig. 6(b) benchmark: dOmega/(4*Om0) = {lo_bench:+.5f} (published: -0.092)")
        assert abs(lo_bench - (-0.0914)) < 2e-3

        # Exact mathematical check: FCC conventional cubic cell (1502.03392 Eq. (39)) at k0
        # equals the exact sum of the 4 decoupled primitive-BCC cosets k0 + G*(0,0,0), (1,0,0), (0,1,0), (0,0,1)!
        G_fcc = 2.0 * 80.0 / np.sqrt(3.0)
        k0_test = G_fcc * np.array([0.13, 0.27, 0.41])
        v_conv, n_conv = _eval_kpoint_3d((k0_test, 1.0, 15.0, 80.0, 75.0, 750.0, "FCC_conv", MU, LAM))
        cosets = [np.array([0, 0, 0]), np.array([1, 0, 0]), np.array([0, 1, 0]), np.array([0, 0, 1])]
        res_prim = list(ex.map(_eval_kpoint_3d, [(k0_test + G_fcc * s, 1.0, 15.0, 80.0, 75.0, 750.0, "FCC", MU, LAM) for s in cosets]))
        v_prim = sum(r[0] for r in res_prim); n_prim = np.mean([r[1] for r in res_prim])
        diff_fcc = abs(v_prim - v_conv) / abs(v_conv)
        print(f"  FCC 4x primitive BCC (<N>={n_prim:.0f}) vs conventional cubic (<N>={n_conv:.0f}): rel diff = {diff_fcc:.2e}")
        assert diff_fcc < 1e-11

        # ----------------------------------------------------------------------
        # SECTION 2: Two-Flavor Exact 3D Bloch BCC vs FCC & Convergence
        # ----------------------------------------------------------------------
        print(f"\n[2/4] Two-Flavor Exact 3D Bloch Comparison (1D LO, 3D BCC, 3D FCC) [{time.time()-t0:.1f}s]...", flush=True)
        t1 = time.time()
        # (a) Convergence at 1502.03392 Fig. 7b benchmark point (dmu=75 MeV)
        bcc_c800, _ = dOmega_3D_FFsub(16.67, 1.07 * 75.0, 75.0, inv4H_100, "BCC", p_cut=800.0, M=6, executor=ex)
        bcc_c1100, _ = dOmega_3D_FFsub(16.67, 1.07 * 75.0, 75.0, inv4H_100, "BCC", p_cut=1100.0, M=6, executor=ex)
        bcc_m8, _ = dOmega_3D_FFsub(16.67, 1.07 * 75.0, 75.0, inv4H_100, "BCC", p_cut=1100.0, M=8, executor=ex)
        fcc_c800, _ = dOmega_3D_FFsub(12.0, 1.05 * 75.0, 75.0, inv4H_100, "FCC", p_cut=800.0, M=6, executor=ex)
        fcc_c1100, _ = dOmega_3D_FFsub(12.0, 1.05 * 75.0, 75.0, inv4H_100, "FCC", p_cut=1100.0, M=6, executor=ex)
        fcc_m8, _ = dOmega_3D_FFsub(12.0, 1.05 * 75.0, 75.0, inv4H_100, "FCC", p_cut=1100.0, M=8, executor=ex)
        bcc_c800 /= 4 * OMEGA0; bcc_c1100 /= 4 * OMEGA0; bcc_m8 /= 4 * OMEGA0
        fcc_c800 /= 4 * OMEGA0; fcc_c1100 /= 4 * OMEGA0; fcc_m8 /= 4 * OMEGA0
        print(f"  Convergence dmu=75 BCC (1502.03392 SBM=-0.3153): pc800/M6={bcc_c800:+.5f}, pc1100/M6={bcc_c1100:+.5f}, pc1100/M8={bcc_m8:+.5f}")
        print(f"  Convergence dmu=75 FCC (D=12, q/dmu=1.05):       pc800/M6={fcc_c800:+.5f}, pc1100/M6={fcc_c1100:+.5f}, pc1100/M8={fcc_m8:+.5f}")
        assert abs(bcc_m8 - bcc_c1100) < 0.008 and abs(fcc_m8 - fcc_c1100) < 0.008

        # (b) Head-to-head phase ranking at Delta_0=100 MeV (dmu=dmu2=79.863 & dmu=81.2 MeV) and Delta_0=80 MeV
        lo_dmu2 = dOmega_LO_FFsub(40.73, 1.1806 * 79.863, 79.863, inv4H_100, p_cut=1400.0, nk_z=12) / (4 * OMEGA0)
        bcc_dmu2, _ = dOmega_3D_FFsub(13.02, 1.0722 * 79.863, 79.863, inv4H_100, "BCC", p_cut=1100.0, M=8, executor=ex)
        fcc_dmu2, _ = dOmega_3D_FFsub(13.07, 1.0140 * 79.863, 79.863, inv4H_100, "FCC", p_cut=1100.0, M=8, executor=ex)
        bcc_812, _ = dOmega_3D_FFsub(12.0, 1.07 * 81.2, 81.2, inv4H_100, "BCC", p_cut=1100.0, M=6, executor=ex)
        fcc_812, _ = dOmega_3D_FFsub(12.80, 1.0003 * 81.2, 81.2, inv4H_100, "FCC", p_cut=1100.0, M=6, executor=ex)
        bcc_80, _ = dOmega_3D_FFsub(11.02, 1.0637 * dmu2_80, dmu2_80, inv4H_80, "BCC", p_cut=1100.0, M=6, executor=ex)
        fcc_80, _ = dOmega_3D_FFsub(10.21, 1.0178 * dmu2_80, dmu2_80, inv4H_80, "FCC", p_cut=1100.0, M=6, executor=ex)
        bcc_dmu2 /= 4 * OMEGA0; fcc_dmu2 /= 4 * OMEGA0
        bcc_812 /= 4 * OMEGA0; fcc_812 /= 4 * OMEGA0
        bcc_80 /= 4 * OMEGA0; fcc_80 /= 4 * OMEGA0
        print(f"  D0=100, dmu=dmu2=79.863: LO={lo_dmu2:+.5f}, BCC={bcc_dmu2:+.5f}, FCC={fcc_dmu2:+.5f}  [FCC wins >2x!]")
        print(f"  D0=100, dmu=81.2 MeV:    BCC={bcc_812:+.5f} (melted >0), FCC={fcc_812:+.5f} (condensed <0!)")
        print(f"  D0=80,  dmu=dmu2=62.709: BCC={bcc_80:+.5f}, FCC={fcc_80:+.5f}  [FCC wins again!]")
        assert fcc_dmu2 < lo_dmu2 < bcc_dmu2 < 0.0
        assert bcc_812 > 0.0 and fcc_812 < -0.025
        assert fcc_80 < bcc_80 < 0.0

        # ----------------------------------------------------------------------
        # SECTION 3: Weak-Coupling HDET Validation (0204079, 0605316, 0412449)
        # ----------------------------------------------------------------------
        print(f"\n[3/4] Weak-Coupling HDET Validation & Strict Weak-Coupling 2f BCC vs FCC [{time.time()-t1:.1f}s]...", flush=True)
        t2 = time.time()
        beta_ff = (ff_dOm_dD_exact(1e-3, ETA_WC, 1.0, 1.0 / DMU2_WC) / (1e-3 ** 3))
        b32_2pw = analytic_beta_32("2PW")
        b32_cx = analytic_beta_32("CubeX")
        b32_2c = analytic_beta_32("2Cube45z")
        print(f"  WC constants: eta*={ETA_WC:.7f}, dmu2/D_2SC={DMU2_WC:.7f}, x2_WC={X2_WC:.5f} ({25*X2_WC:.2f} MeV)")
        print(f"  Analytic GL beta_FF={beta_ff:.5f} (pub 0.56918) | beta_32: 2PW={b32_2pw:.4f} (0.2500), CubeX={b32_cx:.4f} (6.9605), 2Cube45z={b32_2c:.4f} (36.4126)")
        assert abs(X2_WC - 7.60425) < 1e-4
        assert abs(beta_ff - 0.56918) < 2e-4
        assert abs(b32_2pw - 0.2500) < 1e-6
        assert abs(b32_cx - 6.9605) < 5e-4
        assert abs(b32_2c - 36.4126) < 5e-4

        # Small-Delta 3x3 SU(1,2) & 2x2 Magnus Riccati validation on translationally invariant 3f 2PW
        om_v, wom_v = generate_omega_grid(24, scale=1.0, w_max=22.0)
        q2_pw, q3_pw = crystal_wavevectors("2PW")
        vh_ax, wv_ax = generate_rays(48, 1, sym="axial_full")
        D1_t = 0.02
        b1_pw = solve_hdet_block(0.0, D1_t, None, ETA_WC * q3_pw, 0.0, 2.0, vh_ax, wv_ax, om_v, wom_v,
                                 L_avg=20.0, ds=0.06, Delta_2SC=1.0 / DMU2_WC, executor=ex)
        b4_pw = solve_hdet_block(D1_t, D1_t, ETA_WC * q2_pw, ETA_WC * q3_pw, -2.0, 2.0, vh_ax, wv_ax, om_v, wom_v,
                                 L_avg=20.0, ds=0.06, Delta_2SC=1.0 / DMU2_WC, executor=ex)
        b2f_pw = b1_pw["dOm_dD3"] / (D1_t ** 3)
        beff_pw = 0.5 * (2.0 * b1_pw["dOm_dD3"] + b4_pw["dOm_dD2"] + b4_pw["dOm_dD3"]) / (D1_t ** 3)
        b32_pw = beff_pw - 2.0 * b2f_pw
        print(f"  Riccati 3x3 small-D 3f 2PW: b2f={b2f_pw:.5f} (exact 0.56918), b32={b32_pw:.5f} (exact 0.25000), beff={beff_pw:.5f}")
        assert abs(b2f_pw - 0.56918) < 0.02 and abs(b32_pw - 0.25000) < 0.015

        # Weak-coupling 2f BCC vs FCC comparison at dmu = dmu2 (Delta_0/mu -> 0): BCC narrowly beats FCC!
        q_bcc, _ = crystal_wavevectors("BCC"); q_fcc, _ = crystal_wavevectors("FCC")
        vh_oct, wv_oct = generate_rays(14, 10, sym="octant")
        u2 = (np.arange(2) + 0.13) / 2.0  # shifted off nodal planes cos(2qx)=0
        g2_b = np.array([(a, b, c) for a in u2 for b in u2 for c in u2]) * (np.pi / 1.12)
        g2_f = np.array([(a, b, c) for a in u2 for b in u2 for c in u2]) * (np.sqrt(3.0) * np.pi / 1.12)
        Ds_2f = np.array([0.04, 0.08, 0.12, 0.16, 0.20])
        dO_b = [solve_hdet_block(0.0, D, None, 1.12 * q_bcc, 0.0, 2.0, vh_oct, wv_oct, om_v, wom_v,
                                 r0_list=g2_b, L_avg=16.0, ds=0.08, Delta_2SC=1.0 / DMU2_WC, executor=ex)["dOm_dD3"] for D in Ds_2f]
        dO_f = [solve_hdet_block(0.0, D, None, 1.12 * q_fcc, 0.0, 2.0, vh_oct, wv_oct, om_v, wom_v,
                                 r0_list=g2_f, L_avg=16.0, ds=0.08, Delta_2SC=1.0 / DMU2_WC, executor=ex)["dOm_dD3"] for D in Ds_2f]
        Df_0 = np.concatenate([[0.0], Ds_2f])
        Om_b = np.array([2.0 * np.trapezoid(np.concatenate([[0.0], dO_b[:i + 1]]), Df_0[:i + 2]) for i in range(len(Ds_2f))])
        Om_f = np.array([2.0 * np.trapezoid(np.concatenate([[0.0], dO_f[:i + 1]]), Df_0[:i + 2]) for i in range(len(Ds_2f))])
        a_b = float(np.max(-Om_b / (6.0 * Ds_2f ** 2))); a_f = float(np.max(-Om_f / (8.0 * Ds_2f ** 2)))
        print(f"  Strict WC (D0/mu->0, q/dmu=1.12): BCC dmu*/dmu2={np.exp(a_b):.4f} (min Om={np.min(Om_b):+.5f}), FCC dmu*/dmu2={np.exp(a_f):.4f} (min Om={np.min(Om_f):+.5f}) [BCC narrowly beats FCC!]")
        assert np.exp(a_b) > np.exp(a_f) > 1.020 and np.min(Om_b) < np.min(Om_f) < 0.0

        # ----------------------------------------------------------------------
        # SECTION 4: Three-Flavor Beyond-GL Neutral Phase Diagram + 3D Bloch Cross-Check
        # ----------------------------------------------------------------------
        print(f"\n[4/4] Three-Flavor Beyond-GL CubeX & 2Cube45z with Exact Color Neutrality [{time.time()-t2:.1f}s]...", flush=True)
        t3 = time.time()
        # (a) Exact homogeneous neutral CFL (mu_e=0 => d_e=-x/4, mu_8=-x/2) & 2SC (mu_e=x/2 => d_e=+x/4, mu_8=0)
        om_cfl_num = omega_hom_exact(1.0, 1.0, 1.0, -0.25 * 2.0, -0.5 * 2.0, 2.0)
        om_cfl_an = -1.5 + (3.0 / 32.0) * (2.0 ** 2)
        om_2sc_num = omega_hom_exact(0.0, 0.0, D_2SC, 0.25 * 3.5, 0.0, 3.5)
        om_2sc_an = -0.5 * (D_2SC ** 2) + (3.5 ** 2) / 32.0
        x_cfl_2sc = math.sqrt(8.0 * (3.0 - D_2SC ** 2))
        print(f"  Homogeneous neutral check: CFL(x=2) num={om_cfl_num:+.6f} vs an={om_cfl_an:+.6f}; 2SC(x=3.5) num={om_2sc_num:+.6f} vs an={om_2sc_an:+.6f}; CFL-2SC crossing x={x_cfl_2sc:.4f}")
        assert abs(om_cfl_num - om_cfl_an) < 5e-4 and abs(om_2sc_num - om_2sc_an) < 5e-4

        # (b) Compute key beyond-GL neutral master curves for CubeX (incomm & antiphase) and 2Cube45z (incomm & antiphase)
        #     Sort heaviest jobs FIRST to prevent straggler idle time across N_WORKERS!
        jobs = []
        for D in [0.04, 0.08, 0.12, 0.16, 0.34]:
            jobs.append(("2Cube45z", "incomm", "octant", 10, 8, 1.12, D, 2, 0.17, 14.0, 0.09, 20))
        for D in [0.04, 0.08, 0.12, 0.16]:
            jobs.append(("2Cube45z", "antiphase", "octant", 10, 8, 1.14, D, 2, 0.17, 14.0, 0.09, 20))
        for D in [0.06, 0.16, 0.30, 0.50]:
            jobs.append(("CubeX", "incomm", "cubex", 8, 6, 1.08, D, 2, 0.17, 14.0, 0.09, 18))
        for D in [0.06, 0.12, 0.24]:
            jobs.append(("CubeX", "antiphase", "cubex", 8, 6, 1.14, D, 2, 0.17, 14.0, 0.09, 18))

        res_3f = list(ex.map(_solve_3f_neutral_point, jobs))
        curves = {}
        max_neut_res = 0.0
        for st, md, eta, D, dFc, dF0, chi, dng0, fval in res_3f:
            curves.setdefault((st, md, eta), []).append((D, dFc, dF0, chi, dng0, fval))
            max_neut_res = max(max_neut_res, abs(fval))

        # High-resolution QMC torus-offset convergence audit on 2Cube45z (parallelized over omegas across all workers!)
        vh_q, wv_q = generate_rays(12, 8, sym="octant")
        om_q, wom_q = generate_omega_grid(24, scale=1.0, w_max=22.0)
        q2_2c, q3_2c = crystal_wavevectors("2Cube45z")
        D_2SC_ref = 1.0 / DMU2_WC
        qmc_vals = []
        for off in (0.17, 0.63):
            r2_q, r3_q = make_3f_r0_pair("2Cube45z", 1.06, mode="incomm", N_base=2, offset=off)
            b1_q = solve_hdet_block(0.0, 0.16, None, 1.06 * q3_2c, 0.0, 2.0, vh_q, wv_q, om_q, wom_q,
                                    r0_list=r3_q, L_avg=16.0, ds=0.08, Delta_2SC=D_2SC_ref, executor=ex)
            b4_q = solve_hdet_block(0.16, 0.16, 1.06 * q2_2c, 1.06 * q3_2c, -2.0, 2.0, vh_q, wv_q, om_q, wom_q,
                                    r0_list=r2_q, r0_3_list=r3_q, L_avg=16.0, ds=0.08, Delta_2SC=D_2SC_ref, executor=ex)
            qmc_vals.append(2.0 * b1_q["dOm_dD3"] + b4_q["dOm_dD2"] + b4_q["dOm_dD3"])
        qmc_rel = abs(qmc_vals[1] - qmc_vals[0]) / abs(qmc_vals[0])
        print(f"  Self-consistent color neutrality max residual |3*chi+2*dn_g| = {max_neut_res:.2e} (< 5e-4 PASS)")
        print(f"  2Cube45z QMC offset convergence (0.17 vs 0.63 at Dbar=0.16, 12x8): {qmc_vals[0]:+.5f} vs {qmc_vals[1]:+.5f} (rel diff {100*qmc_rel:.2f}%)")
        assert max_neut_res < 5e-4
        assert qmc_rel < 0.04

        # Build exact analytic-slope PCHIP master curves & check upper critical points and phase ranking
        D_2SC_ref = 1.0 / DMU2_WC
        F_map = {}
        print("  Beyond-GL neutral upper critical points (vs sextic GL: CubeX a*=0.140, 2Cube45z a*=0.310):")
        for (st, md, eta), pts in curves.items():
            pts.sort(key=lambda t: t[0])
            P = 4 if st == "CubeX" else 8
            Ds = np.array([p[0] for p in pts]); dFc = np.array([p[1] for p in pts]); dF0 = np.array([p[2] for p in pts])
            chis = np.array([p[3] for p in pts])
            sq = 4.0 * P * (ff_dOm_dD_exact(1e-5, eta, 1.0, D_2SC_ref) / 1e-5)
            pc_c = PchipInterpolator(np.concatenate([[0.0], Ds]), np.concatenate([[0.0], dFc - sq * Ds])).antiderivative()
            pc_0 = PchipInterpolator(np.concatenate([[0.0], Ds]), np.concatenate([[0.0], dF0 - sq * Ds])).antiderivative()
            Fn = lambda D, s=sq, a=pc_c: 0.5 * s * D * D + a(D)
            F0 = lambda D, s=sq, a=pc_0: 0.5 * s * D * D + a(D)
            F_map[(st, md)] = (P, Ds, Fn, F0, chis)
            Df = np.linspace(Ds[0] * 0.5, Ds[-1], 400)
            af = -Fn(Df) / (2.0 * P * Df * Df); im = int(np.argmax(af))
            a_star = float(af[im]); x_star = X2_WC * np.exp(a_star)
            print(f"    {st:8s}_{md:9s} (eta={eta:.2f}): a* = {a_star:+.5f}, x* = {x_star:.3f} ({25*x_star:5.1f} MeV), Dbar* = {Df[im]:.3f}, max|chi| = {np.max(np.abs(chis)):.4f}")
            if st == "CubeX" and md == "incomm":
                assert a_star < 0.008  # >18x collapse vs sextic GL 0.140
            if st == "CubeX" and md == "antiphase":
                assert 0.001 < a_star < 0.015
            if st == "2Cube45z" and md == "incomm":
                assert 0.006 < a_star < 0.025  # ~24x collapse vs sextic GL 0.310
            if st == "2Cube45z" and md == "antiphase":
                assert 0.012 < a_star < 0.035

        # Direct phase ranking across x = 5.5, 6.5, 7.4, 7.604
        def eval_om(st, md, x, neut=True):
            P, Ds, Fn, F0, chis = F_map[(st, md)]
            Df = np.linspace(0.0, Ds[-1], 400)
            om = ((x / 8.0) ** 2) * (2.0 * P * np.log(x / X2_WC) * (Df ** 2) + (Fn(Df) if neut else F0(Df)))
            i = int(np.argmin(om))
            chi_i = float(np.interp(Df[i], np.concatenate([[0.0], Ds]), np.concatenate([[0.0], chis])))
            return float(min(0.0, om[i])), float(Df[i] * x / 8.0), float(-chi_i * x / 8.0)

        print("  Beyond-GL neutral phase ranking (Omega_tilde):")
        for x in [5.5, 6.5, 7.4, 7.604]:
            om_cx, D_cx_v, mu3_cx = eval_om("CubeX", "incomm", x, True)
            om_cx0, _, _ = eval_om("CubeX", "incomm", x, False)
            om_2c, D_2c_v, mu3_2c = eval_om("2Cube45z", "incomm", x, True)
            om_2c0, _, _ = eval_om("2Cube45z", "incomm", x, False)
            win = "CubeX" if om_cx < om_2c else ("2Cube45z" if om_2c < 0.0 else "Unpaired")
            print(f"    x={x:5.3f} ({25*x:5.1f} MeV): CubeX={om_cx:+.5f} (D/D0={D_cx_v:.3f}, mu3/D0={mu3_cx:+.4f}) | 2Cube45z={om_2c:+.5f} (D/D0={D_2c_v:.3f}, mu3/D0={mu3_2c:+.4f}) | WIN={win}")
            if x in (5.5, 6.5):
                assert om_cx < om_2c < 0.0
                assert abs(mu3_cx) > 0.004 and abs(mu3_2c) > 0.005
                assert abs(om_cx - om_cx0) / abs(om_cx) < 0.015
            if x in (7.4, 7.604):
                assert om_2c < om_cx <= 0.0 and om_2c < -0.0008

        # (c) Independent Finite-mu 3D Bloch-Space Cross-Check of 3-Flavor CubeX
        q_cx = 1.08 * 79.863
        z_half = np.sqrt(3.0) * np.pi / (4.0 * q_cx)
        z_qtr = np.sqrt(3.0) * np.pi / (8.0 * q_cx)
        o12_ref, _ = dOmega_3f_CubeX_Bloch(0.0, 16.0, q_cx, 79.863, 0.0, inv4H_100, dz=0.0, p_cut=800.0, M=3, mu=400.0 + 79.863, executor=ex)
        _, o4_ref = dOmega_3f_CubeX_Bloch(0.0, 16.0, q_cx, 79.863, 0.0, inv4H_100, dz=0.0, p_cut=800.0, M=3, mu=400.0, executor=ex)
        sdiff = abs(o12_ref - 2.0 * o4_ref) / (4.0 * OMEGA0)
        o12_ip, o4_ip = dOmega_3f_CubeX_Bloch(16.0, 16.0, q_cx, 79.863, 0.0, inv4H_100, dz=0.0, p_cut=800.0, M=3, executor=ex)
        o12_qt, o4_qt = dOmega_3f_CubeX_Bloch(16.0, 16.0, q_cx, 79.863, 0.0, inv4H_100, dz=z_qtr, p_cut=800.0, M=3, executor=ex)
        o12_ap, o4_ap = dOmega_3f_CubeX_Bloch(16.0, 16.0, q_cx, 79.863, 0.0, inv4H_100, dz=z_half, p_cut=800.0, M=3, executor=ex)
        t_ip = (o12_ip + o4_ip) / (4 * OMEGA0)
        t_qt = (o12_qt + o4_qt) / (4 * OMEGA0)
        t_ap = (o12_ap + o4_ap) / (4 * OMEGA0)
        print(f"  3D Bloch CubeX cross-check (D2=0 exact diff={sdiff:.2e}): in-phase={t_ip:+.5f}, quad={t_qt:+.5f}, anti-phase={t_ap:+.5f} [anti-phase stabilized!]")
        assert sdiff < 1e-12
        assert t_ap < 0.0 < t_qt < t_ip

    print(f"\nALL PC-003722 CHECKS PASSED (exit 0) in {time.time() - t_start:.1f} s!", flush=True)

if __name__ == "__main__":
    main()
