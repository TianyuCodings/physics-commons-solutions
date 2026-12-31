#!/usr/bin/env python3
"""
Standalone beyond-Ginzburg-Landau verification suite for Physics Commons PC-003722 (issue #14931):
  "Favored crystal structure and pairing gap of crystalline color superconductors
   beyond the Ginzburg-Landau expansion."

Dependencies: Python 3 standard library, numpy, scipy ONLY (zero network access).
Reproduces every benchmark, convergence audit, genuine 2D (Delta, q) minimization,
phase-diagram table, upper critical mismatch, and transition point in SOLUTION.md and CHANGES.md.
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
from scipy.interpolate import PchipInterpolator, RectBivariateSpline

N_WORKERS = min(10, os.cpu_count() or 1)

# =============================================================================
# GLOBAL CONSTANTS
# =============================================================================
MU = 400.0            # Two-flavor HDE/NJL quark chemical potential (MeV)
LAM = 400.0           # Two-flavor two-term Pauli-Villars cutoff (MeV)
OMEGA0 = 2.5e6        # Cao-He-Zhuang (1502.03392 Eq. 28) unit (MeV^4); 4*OMEGA0 = 1e7 MeV^4

# Exact weak-coupling Fulde-Ferrell onset: at eta_WC, (1/2)*ln((eta+1)/(eta-1)) = eta => dmu2/Delta_2SC = 1/(2*sqrt(eta^2 - 1))
ETA_WC = float(optimize.brentq(lambda y: 0.5 * math.log((y + 1.0) / (y - 1.0)) - y, 1.05, 1.5, xtol=1e-14))
DMU2_WC = 1.0 / (2.0 * math.sqrt(ETA_WC * ETA_WC - 1.0))   # 0.75443980...
D_2SC_RATIO = 2.0 ** (1.0 / 3.0)                           # Delta_2SC / Delta_CFL = 2^(1/3)
D_2SC_REF = 1.0 / DMU2_WC                                  # Delta_2SC / dmu2 = 1.3254868...
X2_WC = 8.0 * D_2SC_RATIO * DMU2_WC                        # 7.6042828... (M_s^2/(mu*Delta_0) at alpha=0)


# =============================================================================
# PART 1: TWO-FLAVOR PAULI-VILLARS HDE/NJL & 3D BLOCH FORMALISM
# =============================================================================
def f_pv(u2, lam=LAM):
    """Cancellation-free two-term Pauli-Villars kernel sum_{j=0}^2 c_j sqrt(u^2 + j*lam^2)."""
    L2 = lam * lam
    s0 = np.sqrt(u2)
    s1 = np.sqrt(u2 + L2)
    s2 = np.sqrt(u2 + 2.0 * L2)
    return (-2.0 * L2 * L2) / ((s2 + s0) * (s2 + s1) * (s0 + s1))


def g_pv(x, dmu, lam=LAM):
    return f_pv((x - dmu) ** 2, lam) + f_pv((x + dmu) ** 2, lam)


def g_pv_diff(x, y, dmu, lam=LAM):
    """Cancellation-free difference g_pv(x, dmu) - g_pv(y, dmu)."""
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
    """Fix coupling 1/(4H) from homogeneous BCS gap equation at dmu=0 (1502.03392 Eq. 14)."""
    l2 = lam * lam
    D2 = Delta0 * Delta0

    def integrand(p):
        u2 = (p - mu) ** 2 + D2
        s0 = math.sqrt(u2)
        s1 = math.sqrt(u2 + l2)
        s2 = math.sqrt(u2 + 2.0 * l2)
        num = 2.0 * l2 * l2 * (1.0 + s1 / (s2 + s0))
        den = s0 * s1 * s2 * (s0 + s1) * (s1 + s2)
        return (p * p / (math.pi ** 2)) * num / den

    v1, _ = integrate.quad(integrand, 0.0, mu, limit=200, epsabs=1e-12, epsrel=1e-12)
    v2, _ = integrate.quad(integrand, mu, mu + 5000.0, limit=200, epsabs=1e-12, epsrel=1e-12)
    v3, _ = integrate.quad(integrand, mu + 5000.0, np.inf, limit=200, epsabs=1e-12, epsrel=1e-12)
    return float(v1 + v2 + v3)


def dOmega_BCS_exact(Delta, dmu, inv4H, mu=MU, lam=LAM):
    """Exact homogeneous BCS grand potential difference (0811.2400 normalization = 4 * 1502.03392)."""
    if Delta == 0.0:
        return 0.0

    def f(p):
        xi = p - mu
        E = np.sqrt(xi * xi + Delta * Delta)
        return (p * p / (np.pi ** 2)) * g_pv_diff(E, xi, dmu, lam)

    pts = [0.0]
    for p0 in (mu - dmu, mu, mu + dmu):
        if 0.0 < p0 < mu + 350.0:
            pts.append(p0)
    if dmu > Delta:
        s = math.sqrt(dmu * dmu - Delta * Delta)
        for p0 in (mu - s, mu + s):
            if 0.0 < p0 < mu + 350.0:
                pts.append(p0)
    pts.extend([mu + 350.0, 2000.0])
    pts = sorted(set(pts))
    tot = 0.0
    t32, w32 = np.polynomial.legendre.leggauss(32)
    for a, c in zip(pts[:-1], pts[1:]):
        ps = 0.5 * (c - a) * t32 + 0.5 * (c + a)
        ws = 0.5 * (c - a) * w32
        tot += float(np.dot(ws, f(ps)))
    t24, w24 = np.polynomial.legendre.leggauss(24)
    ss = 0.5 * (t24 + 1.0)
    ws = 0.5 * w24
    ps = 2000.0 / ss
    tot += float(np.dot(ws, (2000.0 / (ss * ss)) * f(ps)))
    return float(inv4H * Delta * Delta - tot)


def dOmega_FF_exact(Delta, q, dmu, inv4H, mu=MU, lam=LAM, n_u=48):
    """Exact single-plane-wave Fulde-Ferrell grand potential difference with cusp-splitting quadrature."""
    if Delta == 0.0:
        return 0.0
    if q == 0.0:
        return dOmega_BCS_exact(Delta, dmu, inv4H, mu=mu, lam=lam)
    u_breaks = [0.0, 1.0]
    for uc in ((dmu - Delta) / q, dmu / q, (dmu + Delta) / q):
        if 0.0 < uc < 1.0:
            u_breaks.append(uc)
    u_breaks = sorted(set(u_breaks))
    n_per = max(10, n_u // max(1, len(u_breaks) - 1))
    tu, wu_base = np.polynomial.legendre.leggauss(n_per)
    u_list, wu_list = [], []
    for a, c in zip(u_breaks[:-1], u_breaks[1:]):
        u_list.append(0.5 * (c - a) * tu + 0.5 * (c + a))
        wu_list.append(0.5 * (c - a) * wu_base * 2.0)
    u_arr = np.concatenate(u_list)
    wu_arr = np.concatenate(wu_list)
    t16, w16 = np.polynomial.legendre.leggauss(16)
    t24, w24 = np.polynomial.legendre.leggauss(24)
    ss_tail = 0.5 * (t24 + 1.0)
    ws_tail = 0.5 * w24
    ps_tail = 2000.0 / ss_tail
    jac_tail = 2000.0 / (ss_tail * ss_tail)
    tot = 0.0
    for ui, wui in zip(u_arr, wu_arr):
        p_mid = mu + 350.0
        breaks = [0.0, p_mid, 2000.0]
        for sgn_q in (-1.0, 1.0):
            for R in (mu - dmu, mu + dmu):
                disc = (q * ui) ** 2 - (q * q - R * R)
                if disc >= 0.0:
                    p0 = -sgn_q * q * ui + math.sqrt(disc)
                    if 0.0 < p0 < p_mid:
                        breaks.append(p0)
        p_lo = max(0.0, mu - dmu - q - 2.0 * Delta - 20.0)
        p_hi = min(p_mid, mu + dmu + q + 2.0 * Delta + 20.0)
        pg = np.linspace(p_lo, p_hi, 128)
        xpg = np.sqrt(pg * pg + q * q + 2.0 * pg * q * ui) - mu
        xmg = np.sqrt(pg * pg + q * q - 2.0 * pg * q * ui) - mu
        avgg = 0.5 * (xpg - xmg)
        difg = 0.5 * (xpg + xmg)
        radg = np.sqrt(difg * difg + Delta * Delta)
        for vals in (avgg + radg - dmu, avgg + radg + dmu, avgg - radg - dmu, avgg - radg + dmu):
            idx = np.where(vals[:-1] * vals[1:] <= 0.0)[0]
            for k in idx:
                a0, c0 = pg[k], pg[k + 1]
                fa, fc = vals[k], vals[k + 1]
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
            avg = 0.5 * (xp - xm)
            dif = 0.5 * (xp + xm)
            rad = np.sqrt(dif * dif + Delta * Delta)
            pos = dif >= 0.0
            y1 = np.where(pos, xp, -xm)
            y2 = np.where(pos, -xm, xp)
            term = g_pv_diff(avg + rad, y1, dmu, lam) + g_pv_diff(avg - rad, y2, dmu, lam)
            val_u += float(np.dot(ws, ps * ps * term))
        xp = np.sqrt(ps_tail * ps_tail + q * q + 2.0 * ps_tail * q * ui) - mu
        xm = np.sqrt(ps_tail * ps_tail + q * q - 2.0 * ps_tail * q * ui) - mu
        avg = 0.5 * (xp - xm)
        dif = 0.5 * (xp + xm)
        rad = np.sqrt(dif * dif + Delta * Delta)
        term = g_pv_diff(avg + rad, xp, dmu, lam) + g_pv_diff(avg - rad, -xm, dmu, lam)
        val_u += float(np.dot(ws_tail, jac_tail * ps_tail * ps_tail * term))
        tot += -wui * val_u / (4.0 * np.pi * np.pi)
    return inv4H * Delta * Delta + tot


def dOmega_FF_exact_multidmu(Delta, q, dmus, inv4H, mu=MU, lam=LAM, n_u=24):
    """Vectorized multi-dmu exact single-plane-wave FF grand potential (identical physics, ~5x faster)."""
    dmus_a = np.asarray(dmus, dtype=float)
    if Delta == 0.0:
        return np.zeros_like(dmus_a)
    if q == 0.0:
        return np.array([dOmega_BCS_exact(Delta, float(dm), inv4H, mu=mu, lam=lam) for dm in dmus_a])
    dm_lo, dm_hi = float(np.min(dmus_a)), float(np.max(dmus_a))
    u_breaks = [0.0, 1.0]
    for dm_b in (dm_lo, 0.5 * (dm_lo + dm_hi), dm_hi):
        for uc in ((dm_b - Delta) / q, dm_b / q, (dm_b + Delta) / q):
            if 0.0 < uc < 1.0:
                u_breaks.append(uc)
    u_breaks = sorted(u_breaks)
    clean_u = [u_breaks[0]]
    for u in u_breaks[1:]:
        if u - clean_u[-1] > 1e-3:
            clean_u.append(u)
    n_per = max(6, n_u // max(1, len(clean_u) - 1))
    tu, wu_base = np.polynomial.legendre.leggauss(n_per)
    u_arr = np.concatenate([0.5 * (c - a) * tu + 0.5 * (c + a) for a, c in zip(clean_u[:-1], clean_u[1:])])
    wu_arr = np.concatenate([0.5 * (c - a) * wu_base * 2.0 for a, c in zip(clean_u[:-1], clean_u[1:])])
    t16, w16 = np.polynomial.legendre.leggauss(16)
    t24, w24 = np.polynomial.legendre.leggauss(24)
    ss_tail = 0.5 * (t24 + 1.0)
    ws_tail = 0.5 * w24
    ps_tail = 2000.0 / ss_tail
    jac_tail = 2000.0 / (ss_tail * ss_tail)
    p_mid = mu + 350.0
    p_lo = max(0.0, mu - dm_hi - q - 2.0 * Delta - 20.0)
    p_hi = min(p_mid, mu + dm_hi + q + 2.0 * Delta + 20.0)
    # Piecewise breaks spanning [p_lo, p_hi] smoothly for all dmus simultaneously
    p_grid = np.linspace(p_lo, p_hi, 24)
    breaks = sorted(set([0.0, p_mid, 2000.0] + [float(x) for x in p_grid if 0.0 < x < p_mid]))
    ps_all, ws_all = [], []
    for a, c in zip(breaks[:-1], breaks[1:]):
        tn, wn = (t16, w16) if (c - a) < 80.0 else (t24, w24)
        ps_all.append(0.5 * (c - a) * tn + 0.5 * (c + a))
        ws_all.append(0.5 * (c - a) * wn)
    ps_all = np.concatenate(ps_all)
    ws_all = np.concatenate(ws_all)
    w_p2 = ws_all * ps_all * ps_all
    w_p2_t = ws_tail * jac_tail * ps_tail * ps_tail
    tot = np.zeros(len(dmus_a))
    for ui, wui in zip(u_arr, wu_arr):
        xp = np.sqrt(ps_all * ps_all + q * q + 2.0 * ps_all * q * ui) - mu
        xm = np.sqrt(ps_all * ps_all + q * q - 2.0 * ps_all * q * ui) - mu
        avg = 0.5 * (xp - xm)
        dif = 0.5 * (xp + xm)
        rad = np.sqrt(dif * dif + Delta * Delta)
        pos = dif >= 0.0
        y1 = np.where(pos, xp, -xm)
        y2 = np.where(pos, -xm, xp)
        term = (g_pv_diff((avg + rad)[:, None], y1[:, None], dmus_a[None, :], lam)
                + g_pv_diff((avg - rad)[:, None], y2[:, None], dmus_a[None, :], lam))
        val_u = w_p2 @ term
        xpt = np.sqrt(ps_tail * ps_tail + q * q + 2.0 * ps_tail * q * ui) - mu
        xmt = np.sqrt(ps_tail * ps_tail + q * q - 2.0 * ps_tail * q * ui) - mu
        avgt = 0.5 * (xpt - xmt)
        dift = 0.5 * (xpt + xmt)
        radt = np.sqrt(dift * dift + Delta * Delta)
        termt = (g_pv_diff((avgt + radt)[:, None], xpt[:, None], dmus_a[None, :], lam)
                 + g_pv_diff((avgt - radt)[:, None], -xmt[:, None], dmus_a[None, :], lam))
        val_u += w_p2_t @ termt
        tot += -wui * val_u / (4.0 * np.pi * np.pi)
    return inv4H * Delta * Delta + tot


def _find_dmu2_worker(args):
    Delta0, mu, lam = args
    inv4H = inv_4H_from_Delta0(Delta0, mu=mu, lam=lam)
    D_probe = 0.005 * Delta0

    def min_alpha(dmu):
        res = optimize.minimize_scalar(
            lambda qr: dOmega_FF_exact(D_probe, qr * dmu, dmu, inv4H, mu=mu, lam=lam, n_u=56),
            bounds=(1.12, 1.28), method="bounded", options={"xatol": 2e-4},
        )
        return float(res.fun), float(res.x)

    dmu2 = float(optimize.brentq(lambda dm: min_alpha(dm)[0], 0.74 * Delta0, 0.83 * Delta0, xtol=1e-3))
    _, qr2 = min_alpha(dmu2)
    return dmu2, qr2, inv4H


def generate_ibz_grid(M, structure):
    """Irreducible Brillouin zone quadrature for simple cubic (BCC, 48-fold) and primitive BCC (FCC, 96-fold)."""
    pts_1d = (np.arange(M) + 0.5) / M
    k_list, w_list = [], []
    for iz in range(M):
        for iy in range(iz + 1):
            for ix in range(iy + 1):
                mult = 1.0 if ix == iy == iz else (3.0 if (ix == iy or iy == iz) else 6.0)
                k_list.append((pts_1d[ix], pts_1d[iy], pts_1d[iz]))
                w_list.append(mult)
    k_arr = np.array(k_list, dtype=float)
    w_arr = np.array(w_list, dtype=float)
    if structure == "BCC":
        w_arr = w_arr * (8.0 / np.sum(w_arr))
    elif structure == "FCC":
        folded = {}
        for (a, b, c), mult in zip(k_list, w_list):
            ix, iy, iz = int(round(a * M - 0.5)), int(round(b * M - 0.5)), int(round(c * M - 0.5))
            key = (M - 1 - iz, M - 1 - iy, M - 1 - ix) if 2 * (ix + iy + iz) > 3 * (M - 1) else (ix, iy, iz)
            folded[key] = folded.get(key, 0.0) + mult
        k_arr = np.array([((ix + 0.5) / M, (iy + 0.5) / M, (iz + 0.5) / M) for ix, iy, iz in folded.keys()], dtype=float)
        w_arr = np.array(list(folded.values()), dtype=float)
        w_arr = w_arr * (4.0 / np.sum(w_arr))
    else:
        raise ValueError(structure)
    return k_arr, w_arr


def _eval_kpoint_3d_multidmu(args):
    kvec, wk, Delta, q, dmus, p_cut, structure, mu, lam = args
    if structure == "BCC":
        Gstep = 2.0 * q
        Dmax = int(math.ceil((p_cut + float(np.linalg.norm(kvec))) / Gstep)) + 1
        r = np.arange(-Dmax, Dmax + 1)
        ll, mm, nn = np.meshgrid(r, r, r, indexing="ij")
        ll, mm, nn = ll.ravel(), mm.ravel(), nn.ravel()
        pmag = np.sqrt((kvec[0] + Gstep * ll) ** 2 + (kvec[1] + Gstep * mm) ** 2 + (kvec[2] + Gstep * nn) ** 2)
        mask = pmag <= p_cut
        ll, mm, nn = ll[mask], mm[mask], nn[mask]
        xi = pmag[mask] - mu
        N = len(xi)
        if N <= 1:
            return np.zeros(len(dmus)), N
        parity = np.where((ll + mm + nn) % 2 == 0, 1.0, -1.0)
        shifts = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    elif structure == "FCC":
        Gstep = 2.0 * q / math.sqrt(3.0)
        Dmax = int(math.ceil((p_cut + float(np.linalg.norm(kvec))) / Gstep)) + 1
        r = np.arange(-Dmax, Dmax + 1)
        ll, mm, nn = np.meshgrid(r, r, r, indexing="ij")
        ll, mm, nn = ll.ravel(), mm.ravel(), nn.ravel()
        bcc_mask = ((ll & 1) == (mm & 1)) & ((mm & 1) == (nn & 1))
        ll, mm, nn = ll[bcc_mask], mm[bcc_mask], nn[bcc_mask]
        pmag = np.sqrt((kvec[0] + Gstep * ll) ** 2 + (kvec[1] + Gstep * mm) ** 2 + (kvec[2] + Gstep * nn) ** 2)
        mask = pmag <= p_cut
        ll, mm, nn = ll[mask], mm[mask], nn[mask]
        xi = pmag[mask] - mu
        N = len(xi)
        if N <= 1:
            return np.zeros(len(dmus)), N
        parity = np.where((ll & 1) == 0, 1.0, -1.0)
        shifts = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]
    elif structure == "FCC_conv":
        # Conventional simple-cubic reciprocal lattice (1502.03392 Eq. 39, 4x larger N) for benchmark verification
        Gstep = 2.0 * q / math.sqrt(3.0)
        Dmax = int(math.ceil((p_cut + float(np.linalg.norm(kvec))) / Gstep)) + 1
        r = np.arange(-Dmax, Dmax + 1)
        ll, mm, nn = np.meshgrid(r, r, r, indexing="ij")
        ll, mm, nn = ll.ravel(), mm.ravel(), nn.ravel()
        pmag = np.sqrt((kvec[0] + Gstep * ll) ** 2 + (kvec[1] + Gstep * mm) ** 2 + (kvec[2] + Gstep * nn) ** 2)
        mask = pmag <= p_cut
        ll, mm, nn = ll[mask], mm[mask], nn[mask]
        xi = pmag[mask] - mu
        N = len(xi)
        if N <= 1:
            return np.zeros(len(dmus)), N
        parity = np.where((ll & 1) == 0, 1.0, -1.0)
        shifts = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]
    else:
        raise ValueError(structure)

    B = 2 * Dmax + 5
    keys = (ll + Dmax + 2) * (B * B) + (mm + Dmax + 2) * B + (nn + Dmax + 2)
    order = np.argsort(keys)
    keys_s = keys[order]
    H = np.diag(parity * xi)
    ei_list, ej_list = [], []
    for dl, dm, dn in shifts:
        tkeys = keys + (dl * B * B + dm * B + dn)
        pos = np.searchsorted(keys_s, tkeys)
        valid = pos < N
        pos_v = np.where(valid, pos, 0)
        hit = valid & (keys_s[pos_v] == tkeys)
        src = np.where(hit)[0]
        dst = order[pos_v[hit]]
        if len(src):
            H[src, dst] = Delta
            H[dst, src] = Delta
            ei_list.append(src)
            ej_list.append(dst)

    evals = eigvalsh(H)
    dmus_a = np.asarray(dmus, dtype=float)
    full_sum = np.sum(g_pv(evals[:, None], dmus_a[None, :], lam)
                      - g_pv(xi[:, None], dmus_a[None, :], lam), axis=0)
    if ei_list:
        ei = np.concatenate(ei_list)
        ej = np.concatenate(ej_list)
        a = parity[ei] * xi[ei]
        c = parity[ej] * xi[ej]
        avg = 0.5 * (a + c)
        rad = np.sqrt((0.5 * (a - c)) ** 2 + Delta * Delta)
        edge_sum = np.sum(
            g_pv((avg + rad)[:, None], dmus_a[None, :], lam)
            + g_pv((avg - rad)[:, None], dmus_a[None, :], lam)
            - g_pv(xi[ei][:, None], dmus_a[None, :], lam)
            - g_pv(xi[ej][:, None], dmus_a[None, :], lam),
            axis=0,
        )
    else:
        edge_sum = np.zeros(len(dmus_a))
    return -2.0 * wk * (full_sum - edge_sum) / ((2.0 * np.pi) ** 3), N


def _eval_bloch_flat(args):
    tag, kvec, wk, D, q, dmus, p_cut, struct, mu, lam = args
    val, N = _eval_kpoint_3d_multidmu((kvec, wk, D, q, dmus, p_cut, struct, mu, lam))
    return tag, val, N


def _eval_ff_multi_worker(args):
    D, q, dmus, inv4H, n_u = args
    if len(dmus) > 1:
        return D, q, dOmega_FF_exact_multidmu(D, q, dmus, inv4H, n_u=n_u)
    return D, q, np.array([dOmega_FF_exact(D, q, float(dmus[0]), inv4H, n_u=n_u)])


def _eval_lo_multidmu_worker(args):
    D, q, dmus, p_cut, nk_z = args
    kz_n, kz_w = np.polynomial.legendre.leggauss(nk_z)
    kzs = 0.5 * q * (kz_n + 1.0)
    wkzs = q * kz_w
    breaks = [0.0, 220.0, 340.0, 460.0, 650.0, p_cut]
    kps, wkps = [], []
    for a, c in zip(breaks[:-1], breaks[1:]):
        n = 20 if c <= 650.0 else 14
        tn, wn = np.polynomial.legendre.leggauss(n)
        kps.append(0.5 * (c - a) * tn + 0.5 * (c + a))
        wkps.append(0.5 * (c - a) * wn)
    kps = np.concatenate(kps)
    wkps = np.concatenate(wkps)
    Gstep = 2.0 * q
    dmus_a = np.asarray(dmus, dtype=float)
    corr = np.zeros(len(dmus_a))
    for kz, wkz in zip(kzs, wkzs):
        for kp, wkp in zip(kps, wkps):
            if kp >= p_cut:
                continue
            pz_max = math.sqrt(p_cut * p_cut - kp * kp)
            n_lo = int(math.ceil((-pz_max - kz) / Gstep))
            n_hi = int(math.floor((pz_max - kz) / Gstep))
            if n_hi <= n_lo:
                continue
            ns = np.arange(n_lo, n_hi + 1)
            xi = np.sqrt(kp * kp + (kz + Gstep * ns) ** 2) - MU
            par = np.where(ns % 2 == 0, 1.0, -1.0)
            H = np.diag(par * xi) + np.diag(np.full(len(ns) - 1, D), 1) + np.diag(np.full(len(ns) - 1, D), -1)
            ev = eigvalsh(H)
            full_s = np.sum(g_pv(ev[:, None], dmus_a[None, :]) - g_pv(xi[:, None], dmus_a[None, :]), axis=0)
            a = par[:-1] * xi[:-1]
            c = par[1:] * xi[1:]
            avg = 0.5 * (a + c)
            rad = np.sqrt((0.5 * (a - c)) ** 2 + D * D)
            edge_s = np.sum(
                g_pv((avg + rad)[:, None], dmus_a[None, :])
                + g_pv((avg - rad)[:, None], dmus_a[None, :])
                - g_pv(xi[:-1][:, None], dmus_a[None, :])
                - g_pv(xi[1:][:, None], dmus_a[None, :]),
                axis=0,
            )
            corr += -2.0 * (kp * wkp / (2.0 * np.pi)) * (wkz / (2.0 * np.pi)) * (full_s - edge_s)
    return D, q, corr


def _min_ff_2f_worker(args):
    dm, dmu2, qr2, inv4H = args
    if dm >= dmu2:
        return 0.0, 0.0, qr2

    def f(x):
        D, qr = x
        if D <= 0.1 or qr < 1.0 or qr > 1.35:
            return 1e10
        return dOmega_FF_exact(D, qr * dm, dm, inv4H, n_u=20) / (4.0 * OMEGA0)

    rf = optimize.minimize(f, [15.0, 1.18], method="Nelder-Mead", options={"xatol": 3e-2, "fatol": 5e-5, "maxiter": 32})
    return float(min(0.0, rf.fun)), float(rf.x[0]), float(rf.x[1])


def _min_bcs_2f_worker(args):
    dm, inv4H = args
    return float(optimize.minimize_scalar(lambda D: dOmega_BCS_exact(D, dm, inv4H) / (4.0 * OMEGA0),
                                          bounds=(50.0, 130.0), method="bounded", options={"xatol": 1e-2}).fun)


def minimize_2f_two_stage(struct, dmus, inv4H, D_grid, q_grid, p_search, p_direct, M_search=4, M_direct=6, ex=None):
    """
    Genuine 2D (Delta, q) minimization for 2-flavor LO, BCC, FCC:
      Stage 1: M_search surface at p_search on (D_grid x q_grid) + exact 6x6 dOmega_FF_exact -> Nelder-Mead (D_opt, q_opt).
      Stage 2: Direct UN-INTERPOLATED evaluation at p_direct, M_direct at every minimized (D_opt, q_opt)!
    """
    P = 2 if struct == "LO" else (6 if struct == "BCC" else 8)
    nD, nq, nm = len(D_grid), len(q_grid), len(dmus)
    Df_ff = np.linspace(D_grid[0], D_grid[-1], 4)
    qf_ff = np.linspace(q_grid[0], q_grid[-1], 4)
    ff_res = list(ex.map(_eval_ff_multi_worker, [(float(D), float(q), dmus, inv4H, 24) for D in Df_ff for q in qf_ff]))
    ff_grid = np.zeros((4, 4, nm))
    for D, q, vals in ff_res:
        ff_grid[int(np.argmin(np.abs(Df_ff - D))), int(np.argmin(np.abs(qf_ff - q))), :] = vals

    corr_grid = np.zeros((nD, nq, nm))
    if struct == "LO":
        lo_res = list(ex.map(_eval_lo_multidmu_worker, [(float(D), float(q), dmus, p_search, 8) for D in D_grid for q in q_grid]))
        for D, q, c in lo_res:
            corr_grid[int(np.argmin(np.abs(D_grid - D))), int(np.argmin(np.abs(q_grid - q))), :] = c
    else:
        kd, wd = generate_ibz_grid(M_search, struct)
        tasks = []
        for iD, D in enumerate(D_grid):
            for iq, q in enumerate(q_grid):
                ks = q if struct == "BCC" else (2.0 * q / math.sqrt(3.0))
                for kv, wv in zip(kd, wd):
                    tasks.append(((iD, iq), kv * ks, wv * (ks ** 3), float(D), float(q), dmus, p_search, struct, MU, LAM))
        tasks.sort(key=lambda t: t[4])
        for (iD, iq), val, _ in ex.map(_eval_bloch_flat, tasks, chunksize=4):
            corr_grid[iD, iq, :] += val

    opts = []
    for im, dmu in enumerate(dmus):
        spl_ff = RectBivariateSpline(Df_ff, qf_ff, ff_grid[:, :, im], kx=3, ky=3)
        spl_c = RectBivariateSpline(D_grid, q_grid, corr_grid[:, :, im], kx=min(3, nD - 1), ky=min(3, nq - 1))
        Ds_s = np.linspace(D_grid[0], D_grid[-1], 25)
        qs_s = np.linspace(q_grid[0], q_grid[-1], 25)
        Z = (P * spl_ff(Ds_s, qs_s) + spl_c(Ds_s, qs_s)) / (4.0 * OMEGA0)
        idx = np.unravel_index(int(np.argmin(Z)), Z.shape)

        def obj(x):
            if not (D_grid[0] <= x[0] <= D_grid[-1] and q_grid[0] <= x[1] <= q_grid[-1]):
                return 1e12
            return (P * float(spl_ff(x[0], x[1])[0, 0]) + float(spl_c(x[0], x[1])[0, 0])) / (4.0 * OMEGA0)

        res = optimize.minimize(obj, [Ds_s[idx[0]], qs_s[idx[1]]], method="Nelder-Mead",
                                options={"xatol": 1e-2, "fatol": 1e-5, "maxiter": 70})
        opts.append((float(dmu), float(res.x[0]), float(res.x[1]), float(res.fun)))

    # Stage 2: Direct un-interpolated evaluation at p_direct, M_direct (skip already deeply melted Stage-1 rows > +0.025)!
    if struct == "LO":
        active = [(im, dm, D, q) for im, (dm, D, q, om1) in enumerate(opts) if om1 < 0.025]
        lo_d = list(ex.map(_eval_lo_multidmu_worker, [(D, q, [dm], p_direct, 10) for _, dm, D, q in active]))
        ff_d = list(ex.map(_eval_ff_multi_worker, [(D, q, [dm], inv4H, 40) for _, dm, D, q in active]))
        dir_map = {active[k][0]: (P * float(ff_d[k][2][0]) + float(lo_d[k][2][0])) / (4.0 * OMEGA0) for k in range(len(active))}
        return [{"dmu": dm, "D": D, "q": q, "qr": q / dm, "om": dir_map.get(im, om1)}
                for im, (dm, D, q, om1) in enumerate(opts)]
    else:
        kd, wd = generate_ibz_grid(M_direct, struct)
        active = [(im, dm, D, q) for im, (dm, D, q, om1) in enumerate(opts) if om1 < 0.025]
        tasks = []
        for im, dm, D, q in active:
            ks = q if struct == "BCC" else (2.0 * q / math.sqrt(3.0))
            pc = p_direct if q >= 74.0 else min(p_direct, 840.0)
            for kv, wv in zip(kd, wd):
                tasks.append((im, kv * ks, wv * (ks ** 3), D, q, [dm], pc, struct, MU, LAM))
        tasks.sort(key=lambda t: t[4])
        c_dir = {}
        for im, val, _ in ex.map(_eval_bloch_flat, tasks, chunksize=2):
            c_dir[im] = c_dir.get(im, 0.0) + float(val[0])
        ff_d = list(ex.map(_eval_ff_multi_worker, [(D, q, [dm], inv4H, 48) for _, dm, D, q in active]))
        dir_map = {active[k][0]: (P * float(ff_d[k][2][0]) + c_dir[active[k][0]]) / (4.0 * OMEGA0) for k in range(len(active))}
        return [{"dmu": dm, "D": D, "q": q, "qr": q / dm, "om": dir_map.get(im, om1)}
                for im, (dm, D, q, om1) in enumerate(opts)]


def find_zero_crossing(xs, ys):
    """Linearly interpolate first sign change from negative to >= 0."""
    for i in range(len(xs) - 1):
        if ys[i] < 0.0 and ys[i + 1] >= 0.0:
            return float(xs[i] - ys[i] * (xs[i + 1] - xs[i]) / (ys[i + 1] - ys[i]))
    return float("nan")


# =============================================================================
# PART 2: EXACT WEAK-COUPLING FF, RAYS, 3D RECIPROCAL-SPACE EILENBERGER
# =============================================================================
def ff_dOm_dD_exact(D, q, dmu, Delta_2SC=D_2SC_REF):
    if D == 0.0:
        return 0.0
    dmu = abs(dmu)
    if q < 1e-12:
        return float(D * (math.log(D / Delta_2SC) + (0.0 if dmu <= D else math.acosh(dmu / D))))

    def H(x):
        return 0.0 if x <= 1.0 else (x * math.acosh(x) - math.sqrt(x * x - 1.0))

    ap = (q + dmu) / D
    am = (q - dmu) / D
    sgn = 1.0 if am >= 0.0 else -1.0
    return float(D * (math.log(D / Delta_2SC) + (D / (2.0 * q)) * (H(ap) + sgn * H(abs(am)))))


def ff_Omega_exact(D, q, dmu, Delta_2SC=D_2SC_REF):
    """Exact weak-coupling HDET FF grand potential (1/2 * Omega_FF / (N_F dmu0^2))."""
    if D == 0.0:
        return 0.0
    dmu = abs(dmu)
    pts = [0.0] + [c for c in (abs(q - dmu), q + dmu) if 0.0 < c < D] + [D]
    pts = sorted(set(pts))
    t, w = np.polynomial.legendre.leggauss(24)
    return float(sum(
        np.dot(0.5 * (b - a) * w, [ff_dOm_dD_exact(float(x), q, dmu, Delta_2SC) for x in 0.5 * (b - a) * t + 0.5 * (b + a)])
        for a, b in zip(pts[:-1], pts[1:])
    ))


def ff_dn_exact(D, q, dmu):
    """Exact weak-coupling FF pairing density shift dn."""
    if D == 0.0:
        return 0.0
    sgn_mu = 1.0 if dmu >= 0.0 else -1.0
    dmu = abs(dmu)
    if q < 1e-12:
        return float(sgn_mu * (0.5 * dmu if dmu <= D else 0.5 * (dmu - math.sqrt(dmu * dmu - D * D))))

    def F_even(x):
        ax = abs(x)
        if ax <= D:
            return 0.5 * x * x
        s = math.sqrt(ax * ax - D * D)
        return 0.5 * (x * x - ax * s + D * D * math.acosh(ax / D))

    return float(sgn_mu * (F_even(dmu + q) - F_even(dmu - q)) / (4.0 * q))


def generate_rays(n_theta, n_phi, sym="octant"):
    if sym == "axial_sym":
        ct_n, ct_w = np.polynomial.legendre.leggauss(n_theta)
        ct = 0.5 * (ct_n + 1.0)
        w = 0.5 * ct_w
        w /= np.sum(w)
        st = np.sqrt(np.maximum(0.0, 1.0 - ct * ct))
        return np.stack([st, np.zeros_like(ct), ct], axis=1), w
    ct_n, ct_w = np.polynomial.legendre.leggauss(n_theta)
    ct = 0.5 * (ct_n + 1.0)
    w_ct = 0.5 * ct_w
    ph_n, ph_w = np.polynomial.legendre.leggauss(n_phi)
    if sym == "octant":
        phi = 0.25 * np.pi * (ph_n + 1.0)
    elif sym == "cubex_irred":
        # Exact irreducible domain phi in [pi/4, 3pi/4] valid for BOTH Block 1 and Block 4 individually!
        phi = 0.25 * np.pi * ph_n + 0.5 * np.pi
    else:
        raise ValueError(sym)
    w_phi = 0.5 * ph_w
    CT, PHI = np.meshgrid(ct, phi, indexing="ij")
    W = (w_ct[:, None] * w_phi[None, :]).ravel()
    W /= np.sum(W)
    ST = np.sqrt(np.maximum(0.0, 1.0 - CT * CT))
    return np.stack([(ST * np.cos(PHI)).ravel(), (ST * np.sin(PHI)).ravel(), CT.ravel()], axis=1), W


def generate_omega_grid(nw, scale=1.0, w_max=22.0):
    t, wt = np.polynomial.legendre.leggauss(nw)
    u_max = w_max / (w_max + scale)
    u = 0.5 * (t + 1.0) * u_max
    ws = scale * u / (1.0 - u)
    wws = wt * 0.5 * u_max * scale / ((1.0 - u) ** 2)
    return ws, wws


def build_recip_graph(structure, N_max, mode="3D"):
    """Exact reciprocal-lattice Fourier graph for 3D Eilenberger expansion (and 4D Mora-Combescot comparison)."""
    if structure == "LO":
        steps, scale = [(0, 0, 1), (0, 0, -1)], 1.0
    elif structure == "BCC":
        steps = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        scale = 1.0
    elif structure == "FCC":
        if mode == "3D":
            steps = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
            scale = 1.0 / math.sqrt(3.0)
        elif mode == "4D_MC":
            steps = [(1, 0, 0, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, -1, 0, 0),
                     (0, 0, 1, 0), (0, 0, -1, 0), (0, 0, 0, 1), (0, 0, 0, -1)]
            basis4 = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], dtype=float) / math.sqrt(3.0)
            zero = (0, 0, 0, 0)
            dist = {zero: 0}
            frontier = [zero]
            for d in range(1, N_max + 1):
                nxt = []
                for g in frontier:
                    for st in steps:
                        ng = tuple(g[k] + st[k] for k in range(4))
                        if ng not in dist:
                            dist[ng] = d
                            nxt.append(ng)
                frontier = nxt
            nodes = sorted([g for g in dist.keys() if g > zero])
            idx_map = {g: i for i, g in enumerate(nodes)}
            G_vecs = np.array(nodes, dtype=float) @ basis4
            is_odd = np.array([dist[g] % 2 == 1 for g in nodes], dtype=bool)
            adj = []
            for g in nodes:
                nbrs = []
                for st in steps:
                    ng = tuple(g[k] + st[k] for k in range(4))
                    if ng == zero:
                        nbrs.append((-1, 1.0))
                    elif ng in idx_map:
                        nbrs.append((idx_map[ng], 1.0))
                    else:
                        mng = tuple(-x for x in ng)
                        if mng in idx_map:
                            nbrs.append((idx_map[mng], -1.0))
                adj.append(nbrs)
            q_vecs = np.vstack([basis4, -basis4])
            return G_vecs, is_odd, adj, q_vecs
        else:
            raise ValueError(mode)
    else:
        raise ValueError(structure)

    zero = (0, 0, 0)
    dist = {zero: 0}
    frontier = [zero]
    for d in range(1, N_max + 1):
        nxt = []
        for g in frontier:
            for st in steps:
                ng = (g[0] + st[0], g[1] + st[1], g[2] + st[2])
                if ng not in dist:
                    dist[ng] = d
                    nxt.append(ng)
        frontier = nxt
    nodes = sorted([g for g in dist.keys() if g > zero])
    idx_map = {g: i for i, g in enumerate(nodes)}
    G_vecs = np.array(nodes, dtype=float) * scale
    is_odd = np.array([dist[g] % 2 == 1 for g in nodes], dtype=bool)
    adj = []
    for g in nodes:
        nbrs = []
        for st in steps:
            ng = (g[0] + st[0], g[1] + st[1], g[2] + st[2])
            if ng == zero:
                nbrs.append((-1, 1.0))
            elif ng in idx_map:
                nbrs.append((idx_map[ng], 1.0))
            else:
                mng = (-ng[0], -ng[1], -ng[2])
                if mng in idx_map:
                    nbrs.append((idx_map[mng], -1.0))
        adj.append(nbrs)
    q_vecs = np.array(steps, dtype=float) * scale
    return G_vecs, is_odd, adj, q_vecs


def _eval_eilenberger_chunk(args):
    ws, wws, Delta, kappa, kappa_q, odd_idx, even_idx, edges_oe, edges_eo, rhs_odd, w_v = args
    Nv, M = kappa.shape
    tot = 0.0
    rhs = np.broadcast_to(rhs_odd, (Nv, M)).astype(np.complex128)
    A_base = np.zeros((Nv, M, M), dtype=np.complex128)
    A_base[:, even_idx, even_idx] = -kappa[:, even_idx]
    for i, j in edges_oe:
        A_base[:, i, j] += Delta
    for i, j, sgn in edges_eo:
        A_base[:, i, j] += Delta * sgn * kappa[:, j]
    kap_odd2 = kappa[:, odd_idx] ** 2
    for w, ww in zip(ws, wws):
        wt_c = w - 1j
        wt2 = wt_c * wt_c
        A = A_base.copy()
        A[:, odd_idx, odd_idx] = wt2 + kap_odd2
        sol = np.linalg.solve(A, rhs[..., None])[..., 0]
        g0_inv2 = (1.0
                   + 2.0 * np.sum(sol[:, even_idx] ** 2, axis=1)
                   + 2.0 * np.sum((wt2 - kap_odd2) * (sol[:, odd_idx] ** 2), axis=1))
        g0 = 1.0 / np.sqrt(g0_inv2)
        g0 = np.where(np.real(g0) < 0.0, -g0, g0)
        z_ff = wt_c + 1j * kappa_q
        E_ff = np.sqrt(z_ff * z_ff + Delta * Delta)
        E_ff = np.where(np.real(E_ff) < 0.0, -E_ff, E_ff)
        g_ff_sum = np.sum(z_ff / E_ff - 1.0, axis=1)
        tot += ww * w * float(np.dot(w_v, np.real((g0 - 1.0) - g_ff_sum)))
    return tot


def eval_eilenberger_ffsub(structure, eta, Delta, N_max, mode="3D", n_th=16, n_ph=12, n_w=32, executor=None):
    """Exact FF-subtracted T=0 Eilenberger grand potential Omega / (N_F dmu^2) at alpha(dmu2)=0."""
    G_vecs, is_odd, adj, q_vecs = build_recip_graph(structure, N_max, mode=mode)
    P = len(q_vecs)
    M = len(G_vecs)
    sym = "axial_sym" if structure == "LO" else "octant"
    v_hat, w_v = generate_rays(n_th, n_ph, sym=sym)
    kappa = eta * (v_hat @ G_vecs.T)
    kappa_q = eta * (v_hat @ q_vecs.T)
    odd_idx = np.where(is_odd)[0]
    even_idx = np.where(~is_odd)[0]
    rhs_odd = np.zeros(M)
    edges_oe, edges_eo = [], []
    for i in range(M):
        if is_odd[i]:
            for j, _ in adj[i]:
                if j == -1:
                    rhs_odd[i] -= Delta
                else:
                    edges_oe.append((i, j))
        else:
            for j, sgn in adj[i]:
                if j != -1:
                    edges_eo.append((i, j, sgn))
    t, wt = np.polynomial.legendre.leggauss(n_w)
    u = 0.5 * (t + 1.0) * 0.995
    ws = 0.6 * u / (1.0 - u)
    wws = wt * 0.5 * 0.995 * 0.6 / ((1.0 - u) ** 2)
    if executor is not None:
        splits = np.array_split(np.arange(n_w), min(N_WORKERS, n_w))
        tasks = [(ws[s], wws[s], Delta, kappa, kappa_q, odd_idx, even_idx, edges_oe, edges_eo, rhs_odd, w_v)
                 for s in splits if len(s) > 0]
        corr = sum(executor.map(_eval_eilenberger_chunk, tasks))
    else:
        corr = _eval_eilenberger_chunk((ws, wws, Delta, kappa, kappa_q, odd_idx, even_idx, edges_oe, edges_eo, rhs_odd, w_v))
    base = 2.0 * P * ff_Omega_exact(Delta, eta, 1.0, D_2SC_REF)
    return float(base + 2.0 * corr)


# =============================================================================
# PART 3: THREE-FLAVOR CRYSTALS, ANALYTICAL GL & ULTRA-FAST SU(1,2) RICCATI
# =============================================================================
def crystal_wavevectors(struct):
    s3 = 1.0 / math.sqrt(3.0)
    if struct == "2PW":
        q = np.array([[0.0, 0.0, 1.0]])
        return q, q.copy()
    elif struct == "CubeX":
        q2 = s3 * np.array([[1, 1, 1], [-1, -1, 1], [1, 1, -1], [-1, -1, -1]], dtype=float)
        q3 = s3 * np.array([[-1, 1, 1], [1, -1, 1], [-1, 1, -1], [1, -1, -1]], dtype=float)
        return q2, q3
    elif struct == "2Cube45z":
        q3 = s3 * np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], dtype=float)
        c, s = math.cos(math.pi / 4.0), math.sin(math.pi / 4.0)
        R = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        q2 = q3 @ R.T
        return q2, q3
    elif struct == "BCC":
        return None, np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], dtype=float)
    elif struct == "FCC":
        return None, s3 * np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], dtype=float)
    raise ValueError(struct)


def analytic_beta_FF():
    return float(1.0 / (4.0 * (ETA_WC * ETA_WC - 1.0)))


def analytic_beta_32_incomm(struct):
    """Exact closed-form GL quartic cross-term beta_32 (incommensurate q2 != q3, hep-ph/0605316 Table II)."""
    q2_d, q3_d = crystal_wavevectors(struct)
    tot = 0.0
    for qa in q2_d:
        for qb in q3_d:
            cphi = float(np.clip(np.dot(qa, qb), -1.0, 1.0))
            half = 0.5 * math.acos(cphi)
            sh, ch = math.sin(half), math.cos(half)
            arg = (ETA_WC * sh) ** 2 - 1.0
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


def analytic_Delta_beta_32_comm(struct, n_th=160, n_ph=160, eps=2e-4):
    """
    Exact analytical Matsubara-integrated off-diagonal commensurate quartic shift Delta_beta_32
    from momentum-conserving quadruples q3^b - q3^c + q2^d - q2^a = 0 (b != c) when q2 = q3:
      J_32 = int (dOmega_v / 4pi) * [1/(8*K*D)] * ln(((a^2+eps^2)(d^2+eps^2))/((b^2+eps^2)(c^2+eps^2)))
    giving beta_32^comm(Delta z) = beta_32^incomm + Delta_beta_32 * cos(4*q*Delta z / sqrt(3)).
    """
    q2_d, q3_d = crystal_wavevectors(struct)
    ct, wct = np.polynomial.legendre.leggauss(n_th)
    ph = (np.arange(n_ph) + 0.5) * (2.0 * np.pi / n_ph)
    CT, PH = np.meshgrid(ct, ph, indexing="ij")
    W = (0.5 * wct[:, None] * np.full((1, n_ph), 1.0 / n_ph)).ravel()
    ST = np.sqrt(np.maximum(0.0, 1.0 - CT * CT))
    v = np.stack([(ST * np.cos(PH)).ravel(), (ST * np.sin(PH)).ravel(), CT.ravel()], axis=1)
    e2 = eps * eps

    # Group off-diagonal quadruples by rotationally equivalent signatures for instant evaluation
    quads = []
    for b in range(len(q3_d)):
        for c in range(len(q3_d)):
            if b == c:
                continue
            for d in range(len(q2_d)):
                for a in range(len(q2_d)):
                    if float(np.linalg.norm(q3_d[b] - q3_d[c] + q2_d[d] - q2_d[a])) < 1e-8:
                        quads.append((b, c, d, a))
    # Evaluate unique (dot(q3b, q2a), dot(q3b, q2d), dot(q3b, q3c)) classes!
    classes = {}
    for b, c, d, a in quads:
        sig = (round(float(np.dot(q3_d[b], q3_d[c])), 6),
               round(float(np.dot(q3_d[b], q2_d[a])), 6),
               round(float(np.dot(q3_d[b], q2_d[d])), 6))
        if sig not in classes:
            classes[sig] = [0, (b, c, d, a)]
        classes[sig][0] += 1
    tot = 0.0
    for mult, (b, c, d, a) in classes.values():
        k3b = ETA_WC * (v @ q3_d[b])
        k3c = ETA_WC * (v @ q3_d[c])
        k2d = ETA_WC * (v @ q2_d[d])
        k2a = ETA_WC * (v @ q2_d[a])
        va, vb, vc, vd = 1.0 + k3b, 1.0 + k3c, -1.0 + k2a, -1.0 + k2d
        K, D = va - vb, va - vc
        KD = K * D
        num = np.log(((va * va + e2) * (vd * vd + e2)) / ((vb * vb + e2) * (vc * vc + e2)))
        val = np.where(np.abs(KD) > 1e-10, num / (8.0 * np.where(np.abs(KD) > 1e-10, KD, 1.0)),
                       -0.25 * (vb * vc - e2) / ((vb * vb + e2) * (vc * vc + e2)))
        tot += mult * float(np.dot(W, val))
    return float(tot), len(quads)


def qmc_r0_grid(N, L_cell, offset=0.17):
    """Low-discrepancy 3D plastic-constant (R3) quasi-Monte Carlo sequence on [0, L_cell)^3."""
    p = 1.22074408460575947536
    alpha = np.array([1.0 / p, 1.0 / (p * p), 1.0 / (p ** 3)])
    idx = np.arange(1, N + 1)[:, None]
    return ((offset + idx * alpha) % 1.0) * L_cell


def proper_3f_r0_pair(q, mode="incomm", Nr0=4, offset=0.17):
    """
    Proper independent 3D QMC origin sampling for (r0_2, r0_3):
      - All Nr0 points of r0_2 and all Nr0 points of r0_3 uniformly cover [0, L_cell)^3 (zero repeated (x,y)!).
      - For 'incomm', Delta_z = z_3 - z_2 uses exact Nr0-point stratified midpoint quadrature on [0, L_cell),
        while (x_3, y_3) uses an independent 2D R2 QMC sequence.
      - For 'antiphase', r0_3 = r0_2 - (0, 0, L_cell/2) (Delta_z = sqrt(3)*pi/(4q)).
    """
    L_cell = math.sqrt(3.0) * math.pi / (2.0 * q)
    r0_2 = qmc_r0_grid(Nr0, L_cell, offset=offset)
    if mode == "antiphase":
        r0_3 = r0_2.copy()
        r0_3[:, 2] -= 0.5 * L_cell
        return r0_2, r0_3
    elif mode == "incomm":
        r0_3 = np.empty_like(r0_2)
        g2 = 1.32471795724474602596
        a2 = np.array([1.0 / g2, 1.0 / (g2 * g2)])
        idx = np.arange(1, Nr0 + 1)[:, None]
        r0_3[:, :2] = ((offset + 0.41 + idx * a2) % 1.0) * L_cell
        dz = ((np.arange(Nr0) + 0.5) / float(Nr0)) * L_cell
        r0_3[:, 2] = r0_2[:, 2] + dz
        return r0_2, r0_3
    raise ValueError(mode)


def _precompute_su12_ops(D3_arr, D2_arr, h):
    om = np.sqrt(D3_arr.real ** 2 + D3_arr.imag ** 2 + D2_arr.real ** 2 + D2_arr.imag ** 2)
    mask = om > 1e-14
    safe = np.where(mask, om, 1.0)
    n3 = np.where(mask, D3_arr / safe, 0.0)
    n2 = np.where(mask, D2_arr / safe, 0.0)
    ho = h * om
    em2 = np.exp(-2.0 * ho)
    inv_1p = 1.0 / (1.0 + em2)
    tau = (1.0 - em2) * inv_1p
    inv_g = 2.0 * np.exp(-ho) * inv_1p
    return n3, n2, (-1j * tau) * n3, (-1j * tau) * n2, (1.0 - inv_g) * n3, (1.0 - inv_g) * n2, inv_g, 1j * tau


def _su12_step_pre(b3, b2, n3c, n2c, mitn3, mitn2, cn3, cn2, inv_g, itau, ec3, ec2):
    b3 = ec3 * b3
    b2 = ec2 * b2
    dot = n3c * b3 + n2c * b2
    inv_den = 1.0 / (1.0 + itau * dot)
    b3 = (mitn3 + inv_g * b3 + cn3 * dot) * inv_den
    b2 = (mitn2 + inv_g * b2 + cn2 * dot) * inv_den
    return ec3 * b3, ec2 * b2


def solve_hdet_block_ultra(Delta2, Delta3, q2_vecs, q3_vecs, dmu_2, dmu_3,
                           v_hat, w_v, omegas, w_omegas, r0_list=None, r0_3_list=None,
                           L_avg=13.0, L_warm_min=1.5, L_warm_max=45.0, ds=0.09,
                           Delta_2SC=D_2SC_REF, sub_thresh=0.45, geom_cache=None):
    """
    Batched-omega, geometry-cached 1D-ray 2x2 Magnus & 3x3 SU(1,2) Strang-splitting Riccati solver
    with exact discrete linearized subtraction + exact analytical FF restoration.
    """
    Nv = len(v_hat)
    if r0_list is None:
        r0_list = np.zeros((1, 3))
    Nr0 = len(r0_list)
    v_rep = np.tile(v_hat, (Nr0, 1))
    w_rep = np.tile(w_v, Nr0) / float(Nr0)
    r0_rep = np.repeat(r0_list, Nv, axis=0)
    r0_3_rep = r0_rep if r0_3_list is None else np.repeat(r0_3_list, Nv, axis=0)
    M = len(w_rep)
    n_avg = max(16, int(math.ceil(L_avg / ds)))
    h = L_avg / n_avg
    wt_node = np.full(n_avg + 1, 1.0 / n_avg)
    wt_node[0] *= 0.5
    wt_node[-1] *= 0.5

    has2 = (q2_vecs is not None and Delta2 != 0.0)
    has3 = (q3_vecs is not None and Delta3 != 0.0)
    if geom_cache is None:
        geom_cache = {}
    if "k" not in geom_cache:
        geom_cache["k2"] = 2.0 * (v_rep @ q2_vecs.T) if has2 else None
        geom_cache["e_ph2"] = np.exp(2j * (r0_rep @ q2_vecs.T)) if has2 else None
        geom_cache["k3"] = 2.0 * (v_rep @ q3_vecs.T) if has3 else None
        geom_cache["e_ph3"] = np.exp(2j * (r0_3_rep @ q3_vecs.T)) if has3 else None
        geom_cache["k"] = True
    k2, e_ph2, k3, e_ph3 = geom_cache["k2"], geom_cache["e_ph2"], geom_cache["k3"], geom_cache["e_ph3"]

    L_warms = np.minimum(np.maximum(L_warm_min, 4.2 / omegas), L_warm_max)
    n_warms = np.maximum(4, np.ceil(L_warms / h).astype(int))
    tot_G2 = tot_G3 = tot_Gu = tot_Gd = tot_Gs = 0.0

    if has3 and not has2:
        if "b1_avg" not in geom_cache:
            step3 = np.exp(1j * k3 * h)
            cur = e_ph3 * np.exp(1j * k3 * (0.5 * h))
            D3_mids = np.empty((n_avg, M), dtype=np.complex128)
            for j in range(n_avg):
                D3_mids[j] = Delta3 * cur.sum(axis=1)
                cur *= step3
            ep3_nodes = np.empty((n_avg + 1, M, k3.shape[1]), dtype=np.complex128)
            f3_nodes = np.empty((n_avg + 1, M), dtype=np.complex128)
            cur = e_ph3.copy()
            for j in range(n_avg + 1):
                ep3_nodes[j] = cur
                f3_nodes[j] = cur.sum(axis=1)
                if j < n_avg:
                    cur *= step3
            geom_cache["b1_avg"] = (D3_mids, np.abs(D3_mids) ** 2, ep3_nodes, f3_nodes, step3)
        D3_mids, D3_mids_abs2, ep3_nodes, f3_nodes, step3 = geom_cache["b1_avg"]
        step3_b = np.conj(step3)
        D3_mids_c = np.conj(D3_mids)

        warm_tier = np.where(n_warms > 140, 3, np.where(n_warms > 70, 2, np.where(n_warms > 25, 1, 0)))
        for wt_id in sorted(set(warm_tier.tolist())):
            ib = np.where(warm_tier == wt_id)[0]
            nw_b = int(np.max(n_warms[ib]))
            ws = omegas[ib][:, None]
            wws = w_omegas[ib]
            W = len(ib)
            c3 = 2.0 * ws + 1j * dmu_3
            chalf = 0.5 * c3
            chalf2 = chalf * chalf
            z3 = ws[:, :, None] + 0.5j * (dmu_3 + k3[None, :, :])
            E3 = np.sqrt(z3 * z3 + Delta3 * Delta3)
            E3 = np.where(np.real(E3) < 0.0, -E3, E3)
            ff_G3 = np.sum(np.real(Delta3 / E3 - Delta3 / z3), axis=2) @ w_rep
            ff_Gd = np.sum(np.real(0.25j * (Delta3 ** 2) / (z3 ** 2) + 0.5j * (z3 / E3 - 1.0)), axis=2) @ w_rep
            B3_init = (-1j * Delta3 / (z3 + E3)) * e_ph3[None, :, :]
            A3_init = (-1j * Delta3 / (z3 + E3)) * np.conj(e_ph3[None, :, :])
            ech3 = np.exp(-c3[:, :, None] * h)
            B3_d = (-1j * Delta3 / c3[:, :, None]) * (1.0 - ech3) / (
                np.exp(0.5j * k3[None, :, :] * h) - ech3 * np.exp(-0.5j * k3[None, :, :] * h)
            )

            wkey = ("b1_w", nw_b)
            if wkey not in geom_cache:
                s_start, s_end = -nw_b * h, L_avg + nw_b * h
                Dw_f = np.empty((nw_b, M), dtype=np.complex128)
                cur = e_ph3 * np.exp(1j * k3 * (s_start + 0.5 * h))
                for j in range(nw_b):
                    Dw_f[j] = Delta3 * cur.sum(axis=1)
                    cur *= step3
                Dw_b = np.empty((nw_b, M), dtype=np.complex128)
                cur = e_ph3 * np.exp(1j * k3 * (s_end - 0.5 * h))
                for j in range(nw_b):
                    Dw_b[j] = Delta3 * np.conj(cur.sum(axis=1))
                    cur *= step3_b
                geom_cache[wkey] = (s_start, s_end, Dw_f, np.abs(Dw_f) ** 2, Dw_b, np.abs(Dw_b) ** 2)
            s_start, s_end, Dw_f, Dw_f2, Dw_b, Dw_b2 = geom_cache[wkey]

            b3 = (B3_init * np.exp(1j * k3[None, :, :] * s_start)).sum(axis=2)
            nrm = np.abs(b3)
            b3 = np.where(nrm > 0.92, b3 * (0.92 / np.maximum(nrm, 1e-30)), b3)
            for j in range(nw_b):
                lam = np.sqrt(chalf2 + Dw_f2[j])
                lam = np.where(lam.real < 0.0, -lam, lam)
                e2 = np.exp(-2.0 * h * lam)
                t = (1.0 - e2) / ((1.0 + e2) * lam)
                Dm = Dw_f[j]
                b3 = (-1j * Dm * t + (1.0 - chalf * t) * b3) / ((1.0 + chalf * t) + 1j * np.conj(Dm) * t * b3)
            b3_arr = np.empty((n_avg + 1, W, M), dtype=np.complex128)
            b3_arr[0] = b3
            t_avg = np.empty((n_avg, W, M), dtype=np.complex128)
            for j in range(n_avg):
                lam = np.sqrt(chalf2 + D3_mids_abs2[j])
                lam = np.where(lam.real < 0.0, -lam, lam)
                e2 = np.exp(-2.0 * h * lam)
                t = (1.0 - e2) / ((1.0 + e2) * lam)
                t_avg[j] = t
                Dm = D3_mids[j]
                b3 = (-1j * Dm * t + (1.0 - chalf * t) * b3) / ((1.0 + chalf * t) + 1j * np.conj(Dm) * t * b3)
                b3_arr[j + 1] = b3
            a3 = (A3_init * np.exp(-1j * k3[None, :, :] * s_end)).sum(axis=2)
            nrm = np.abs(a3)
            a3 = np.where(nrm > 0.92, a3 * (0.92 / np.maximum(nrm, 1e-30)), a3)
            for j in range(nw_b):
                lam = np.sqrt(chalf2 + Dw_b2[j])
                lam = np.where(lam.real < 0.0, -lam, lam)
                e2 = np.exp(-2.0 * h * lam)
                t = (1.0 - e2) / ((1.0 + e2) * lam)
                Dm = Dw_b[j]
                a3 = (-1j * Dm * t + (1.0 - chalf * t) * a3) / ((1.0 + chalf * t) + 1j * np.conj(Dm) * t * a3)
            dG3 = np.zeros(W)
            dGd = np.zeros(W)
            for j in range(n_avg, -1, -1):
                bb3 = b3_arr[j]
                ff3 = f3_nodes[j][None, :]
                ab3 = a3 * bb3
                invD = 1.0 / (1.0 - ab3)
                ep = ep3_nodes[j][None, :, :]
                b3_1 = (B3_d * ep).sum(axis=2)
                a3_1 = (B3_d * np.conj(ep)).sum(axis=2)
                wt = wt_node[j]
                dG3 += wt * ((np.real(-1j * invD * (bb3 * np.conj(ff3) + a3 * ff3)) - np.real(-1j * (b3_1 * np.conj(ff3) + a3_1 * ff3))) @ w_rep)
                dGd += wt * ((np.real(-1j * ab3 * invD) - np.real(-1j * a3_1 * b3_1)) @ w_rep)
                if j > 0:
                    t = t_avg[j - 1]
                    Dm = D3_mids_c[j - 1]
                    a3 = (-1j * Dm * t + (1.0 - chalf * t) * a3) / ((1.0 + chalf * t) + 1j * D3_mids[j - 1] * t * a3)
            tot_G3 += float(np.dot(wws, dG3 + ff_G3))
            tot_Gd += float(np.dot(wws, dGd + ff_Gd))
        tot_Gu = tot_Gd
    else:
        n_subs = np.maximum(1, np.ceil(omegas * h / sub_thresh).astype(int))
        warm_tier = np.where(n_warms > 140, 3, np.where(n_warms > 70, 2, np.where(n_warms > 25, 1, 0)))
        if "b4_nodes" not in geom_cache:
            step3_h = np.exp(1j * k3 * h)
            step2_h = np.exp(1j * k2 * h)
            ep3_nodes = np.empty((n_avg + 1, M, k3.shape[1]), dtype=np.complex128)
            ep2_nodes = np.empty((n_avg + 1, M, k2.shape[1]), dtype=np.complex128)
            f3_nodes = np.empty((n_avg + 1, M), dtype=np.complex128)
            f2_nodes = np.empty((n_avg + 1, M), dtype=np.complex128)
            c3_n, c2_n = e_ph3.copy(), e_ph2.copy()
            for j in range(n_avg + 1):
                ep3_nodes[j], ep2_nodes[j] = c3_n, c2_n
                f3_nodes[j], f2_nodes[j] = c3_n.sum(axis=1), c2_n.sum(axis=1)
                if j < n_avg:
                    c3_n *= step3_h
                    c2_n *= step2_h
            geom_cache["b4_nodes"] = (ep3_nodes, ep2_nodes, f3_nodes, f2_nodes)
        ep3_nodes, ep2_nodes, f3_nodes, f2_nodes = geom_cache["b4_nodes"]

        for n_sub, wt_id in sorted(set(zip(n_subs.tolist(), warm_tier.tolist()))):
            ib = np.where((n_subs == n_sub) & (warm_tier == wt_id))[0]
            nw_b = int(np.max(n_warms[ib]))
            h_sub = h / n_sub
            ws = omegas[ib][:, None]
            wws = w_omegas[ib]
            W = len(ib)
            c3 = 2.0 * ws + 1j * dmu_3
            c2 = 2.0 * ws + 1j * dmu_2
            z2 = ws[:, :, None] + 0.5j * (dmu_2 + k2[None, :, :])
            E2 = np.sqrt(z2 * z2 + Delta2 * Delta2)
            E2 = np.where(np.real(E2) < 0.0, -E2, E2)
            ff_G2 = np.sum(np.real(Delta2 / E2 - Delta2 / z2), axis=2) @ w_rep
            ff_Gs = np.sum(np.real(0.25j * (Delta2 ** 2) / (z2 ** 2) + 0.5j * (z2 / E2 - 1.0)), axis=2) @ w_rep
            B2_init = (-1j * Delta2 / (z2 + E2)) * e_ph2[None, :, :]
            A2_init = (-1j * Delta2 / (z2 + E2)) * np.conj(e_ph2[None, :, :])
            z3 = ws[:, :, None] + 0.5j * (dmu_3 + k3[None, :, :])
            E3 = np.sqrt(z3 * z3 + Delta3 * Delta3)
            E3 = np.where(np.real(E3) < 0.0, -E3, E3)
            ff_G3 = np.sum(np.real(Delta3 / E3 - Delta3 / z3), axis=2) @ w_rep
            ff_Gd = np.sum(np.real(0.25j * (Delta3 ** 2) / (z3 ** 2) + 0.5j * (z3 / E3 - 1.0)), axis=2) @ w_rep
            B3_init = (-1j * Delta3 / (z3 + E3)) * e_ph3[None, :, :]
            A3_init = (-1j * Delta3 / (z3 + E3)) * np.conj(e_ph3[None, :, :])
            ff_Gu = ff_Gs + ff_Gd

            ec3 = np.exp(-0.5 * c3 * h_sub)
            ec2 = np.exp(-0.5 * c2 * h_sub)
            ech3 = ec3 * ec3
            ech2 = ec2 * ec2
            B3_d = (-1j * Delta3 * h_sub * ec3[:, :, None]) / (
                np.exp(0.5j * k3[None, :, :] * h_sub) - ech3[:, :, None] * np.exp(-0.5j * k3[None, :, :] * h_sub)
            )
            B2_d = (-1j * Delta2 * h_sub * ec2[:, :, None]) / (
                np.exp(0.5j * k2[None, :, :] * h_sub) - ech2[:, :, None] * np.exp(-0.5j * k2[None, :, :] * h_sub)
            )

            akey = ("b4_avg", n_sub)
            if akey not in geom_cache:
                step3_sub = np.exp(1j * k3 * h_sub)
                step2_sub = np.exp(1j * k2 * h_sub)
                D3s = np.empty((n_avg * n_sub, M), dtype=np.complex128)
                D2s = np.empty((n_avg * n_sub, M), dtype=np.complex128)
                c3s = e_ph3 * np.exp(1j * k3 * (0.5 * h_sub))
                c2s = e_ph2 * np.exp(1j * k2 * (0.5 * h_sub))
                for idx_s in range(n_avg * n_sub):
                    D3s[idx_s] = Delta3 * c3s.sum(axis=1)
                    D2s[idx_s] = Delta2 * c2s.sum(axis=1)
                    c3s *= step3_sub
                    c2s *= step2_sub
                n3, n2, mitn3, mitn2, cn3, cn2, inv_g, itau = _precompute_su12_ops(D3s, D2s, h_sub)
                geom_cache[akey] = (n3, n2, np.conj(n3), np.conj(n2), mitn3, mitn2,
                                    -np.conj(mitn3), -np.conj(mitn2), cn3, cn2,
                                    np.conj(cn3), np.conj(cn2), inv_g, itau, step3_sub, step2_sub)
            (n3a, n2a, n3ac, n2ac, mitn3a, mitn2a, mitn3ab, mitn2ab,
             cn3a, cn2a, cn3ab, cn2ab, inv_ga, itaua, step3_sub, step2_sub) = geom_cache[akey]

            wkey = ("b4_w", n_sub, nw_b)
            if wkey not in geom_cache:
                s_start, s_end = -nw_b * h, L_avg + nw_b * h
                nstep_w = nw_b * n_sub
                D3wf = np.empty((nstep_w, M), dtype=np.complex128)
                D2wf = np.empty((nstep_w, M), dtype=np.complex128)
                c3s = e_ph3 * np.exp(1j * k3 * (s_start + 0.5 * h_sub))
                c2s = e_ph2 * np.exp(1j * k2 * (s_start + 0.5 * h_sub))
                for idx_s in range(nstep_w):
                    D3wf[idx_s] = Delta3 * c3s.sum(axis=1)
                    D2wf[idx_s] = Delta2 * c2s.sum(axis=1)
                    c3s *= step3_sub
                    c2s *= step2_sub
                ops_wf = _precompute_su12_ops(D3wf, D2wf, h_sub)
                D3wb = np.empty((nstep_w, M), dtype=np.complex128)
                D2wb = np.empty((nstep_w, M), dtype=np.complex128)
                step3_sub_b, step2_sub_b = np.conj(step3_sub), np.conj(step2_sub)
                c3s = e_ph3 * np.exp(1j * k3 * (s_end - 0.5 * h_sub))
                c2s = e_ph2 * np.exp(1j * k2 * (s_end - 0.5 * h_sub))
                for idx_s in range(nstep_w):
                    D3wb[idx_s] = Delta3 * np.conj(c3s.sum(axis=1))
                    D2wb[idx_s] = Delta2 * np.conj(c2s.sum(axis=1))
                    c3s *= step3_sub_b
                    c2s *= step2_sub_b
                ops_wb = _precompute_su12_ops(D3wb, D2wb, h_sub)
                geom_cache[wkey] = (
                    s_start, s_end,
                    (np.conj(ops_wf[0]), np.conj(ops_wf[1]), ops_wf[2], ops_wf[3], ops_wf[4], ops_wf[5], ops_wf[6], ops_wf[7]),
                    (np.conj(ops_wb[0]), np.conj(ops_wb[1]), ops_wb[2], ops_wb[3], ops_wb[4], ops_wb[5], ops_wb[6], ops_wb[7]),
                )
            s_start, s_end, owf, owb = geom_cache[wkey]

            b3 = (B3_init * np.exp(1j * k3[None, :, :] * s_start)).sum(axis=2)
            b2 = (B2_init * np.exp(1j * k2[None, :, :] * s_start)).sum(axis=2)
            nrm = np.sqrt(np.abs(b3) ** 2 + np.abs(b2) ** 2)
            fac = np.where(nrm > 0.92, 0.92 / np.maximum(nrm, 1e-30), 1.0)
            b3 *= fac
            b2 *= fac
            wf_n3c, wf_n2c, wf_m3, wf_m2, wf_c3, wf_c2, wf_ig, wf_it = owf
            for idx_s in range(nw_b * n_sub):
                b3 = ec3 * b3
                b2 = ec2 * b2
                dot = wf_n3c[idx_s] * b3 + wf_n2c[idx_s] * b2
                inv_d = 1.0 / (1.0 + wf_it[idx_s] * dot)
                ig = wf_ig[idx_s]
                b3 = ec3 * ((wf_m3[idx_s] + ig * b3 + wf_c3[idx_s] * dot) * inv_d)
                b2 = ec2 * ((wf_m2[idx_s] + ig * b2 + wf_c2[idx_s] * dot) * inv_d)

            b3_arr = np.empty((n_avg + 1, W, M), dtype=np.complex128)
            b2_arr = np.empty((n_avg + 1, W, M), dtype=np.complex128)
            b3_arr[0], b2_arr[0] = b3, b2
            idx_s = 0
            for j in range(n_avg):
                for _ in range(n_sub):
                    b3 = ec3 * b3
                    b2 = ec2 * b2
                    dot = n3ac[idx_s] * b3 + n2ac[idx_s] * b2
                    inv_d = 1.0 / (1.0 + itaua[idx_s] * dot)
                    ig = inv_ga[idx_s]
                    b3 = ec3 * ((mitn3a[idx_s] + ig * b3 + cn3a[idx_s] * dot) * inv_d)
                    b2 = ec2 * ((mitn2a[idx_s] + ig * b2 + cn2a[idx_s] * dot) * inv_d)
                    idx_s += 1
                b3_arr[j + 1], b2_arr[j + 1] = b3, b2

            a3 = (A3_init * np.exp(-1j * k3[None, :, :] * s_end)).sum(axis=2)
            a2 = (A2_init * np.exp(-1j * k2[None, :, :] * s_end)).sum(axis=2)
            nrm = np.sqrt(np.abs(a3) ** 2 + np.abs(a2) ** 2)
            fac = np.where(nrm > 0.92, 0.92 / np.maximum(nrm, 1e-30), 1.0)
            a3 *= fac
            a2 *= fac
            wb_n3c, wb_n2c, wb_m3, wb_m2, wb_c3, wb_c2, wb_ig, wb_it = owb
            for idx_s in range(nw_b * n_sub):
                a3 = ec3 * a3
                a2 = ec2 * a2
                dot = wb_n3c[idx_s] * a3 + wb_n2c[idx_s] * a2
                inv_d = 1.0 / (1.0 + wb_it[idx_s] * dot)
                ig = wb_ig[idx_s]
                a3 = ec3 * ((wb_m3[idx_s] + ig * a3 + wb_c3[idx_s] * dot) * inv_d)
                a2 = ec2 * ((wb_m2[idx_s] + ig * a2 + wb_c2[idx_s] * dot) * inv_d)

            dG2 = np.zeros(W)
            dG3 = np.zeros(W)
            dGu = np.zeros(W)
            dGd = np.zeros(W)
            dGs = np.zeros(W)
            for j in range(n_avg, -1, -1):
                bb3, bb2 = b3_arr[j], b2_arr[j]
                ff3, ff2 = f3_nodes[j][None, :], f2_nodes[j][None, :]
                ab3, ab2 = a3 * bb3, a2 * bb2
                ab = ab3 + ab2
                invD = 1.0 / (1.0 - ab)
                ep3, ep2 = ep3_nodes[j][None, :, :], ep2_nodes[j][None, :, :]
                b3_1, a3_1 = (B3_d * ep3).sum(axis=2), (B3_d * np.conj(ep3)).sum(axis=2)
                b2_1, a2_1 = (B2_d * ep2).sum(axis=2), (B2_d * np.conj(ep2)).sum(axis=2)
                wt = wt_node[j]
                dG3 += wt * ((np.real(-1j * invD * (bb3 * np.conj(ff3) + a3 * ff3)) - np.real(-1j * (b3_1 * np.conj(ff3) + a3_1 * ff3))) @ w_rep)
                dG2 += wt * ((np.real(-1j * invD * (bb2 * np.conj(ff2) + a2 * ff2)) - np.real(-1j * (b2_1 * np.conj(ff2) + a2_1 * ff2))) @ w_rep)
                dn_d1 = np.real(-1j * a3_1 * b3_1)
                dn_s1 = np.real(-1j * a2_1 * b2_1)
                dGd += wt * ((np.real(-1j * ab3 * invD) - dn_d1) @ w_rep)
                dGs += wt * ((np.real(-1j * ab2 * invD) - dn_s1) @ w_rep)
                dGu += wt * ((np.real(-1j * ab * invD) - (dn_d1 + dn_s1)) @ w_rep)
                if j > 0:
                    base_idx = (j - 1) * n_sub
                    for isub in range(n_sub - 1, -1, -1):
                        idx_s = base_idx + isub
                        a3 = ec3 * a3
                        a2 = ec2 * a2
                        dot = n3a[idx_s] * a3 + n2a[idx_s] * a2
                        inv_d = 1.0 / (1.0 + itaua[idx_s] * dot)
                        ig = inv_ga[idx_s]
                        a3 = ec3 * ((mitn3ab[idx_s] + ig * a3 + cn3ab[idx_s] * dot) * inv_d)
                        a2 = ec2 * ((mitn2ab[idx_s] + ig * a2 + cn2ab[idx_s] * dot) * inv_d)
            tot_G2 += float(np.dot(wws, dG2 + ff_G2))
            tot_G3 += float(np.dot(wws, dG3 + ff_G3))
            tot_Gu += float(np.dot(wws, dGu + ff_Gu))
            tot_Gd += float(np.dot(wws, dGd + ff_Gd))
            tot_Gs += float(np.dot(wws, dGs + ff_Gs))

    base_dD2 = len(q2_vecs) * ff_dOm_dD_exact(Delta2, float(np.linalg.norm(q2_vecs[0])), 0.5 * dmu_2, Delta_2SC) if has2 else 0.0
    base_dD3 = len(q3_vecs) * ff_dOm_dD_exact(Delta3, float(np.linalg.norm(q3_vecs[0])), 0.5 * dmu_3, Delta_2SC) if has3 else 0.0
    base_dn2 = len(q2_vecs) * ff_dn_exact(Delta2, float(np.linalg.norm(q2_vecs[0])), 0.5 * dmu_2) if has2 else 0.0
    base_dn3 = len(q3_vecs) * ff_dn_exact(Delta3, float(np.linalg.norm(q3_vecs[0])), 0.5 * dmu_3) if has3 else 0.0
    return {
        "dOm_dD2": base_dD2 + tot_G2,
        "dOm_dD3": base_dD3 + tot_G3,
        "dn_u": (base_dn2 + base_dn3) + tot_Gu,
        "dn_d": -(base_dn3 + tot_Gd),
        "dn_s": -(base_dn2 + tot_Gs),
    }


def integrate_dF_exact_O4(Ds, dFs, P, eta, factor=4.0):
    """
    Integrate dF(D) = s_q * D + dF_nl(D) preserving exact O(D^4) scaling of F_nl(D) as D -> 0:
    interpolate y(D) = dF_nl(D) / D^2 with y(0) = 0 via PchipInterpolator and integrate t^2 * y(t)
    with 6-point Gauss-Legendre quadrature (exact for polynomials up to degree 5).
    factor = 4.0 for 3-flavor (2*P*alpha*D^2 -> derivative 4*P*alpha*D);
    factor = 2.0 for 2-flavor (P*alpha*D^2 -> derivative 2*P*alpha*D, where dOm_dD = (1/2)*d(Om/(N_F dmu^2))/dD -> factor=1.0).
    """
    sq = factor * P * (ff_dOm_dD_exact(1e-6, eta, 1.0, D_2SC_REF) / 1e-6)
    dF_nl = dFs - sq * Ds
    y = dF_nl / (Ds ** 2)
    knots = np.concatenate([[0.0], Ds])
    pc_y = PchipInterpolator(knots, np.concatenate([[0.0], y]))
    t6, w6 = np.polynomial.legendre.leggauss(6)
    cum = np.zeros(len(knots))
    for i in range(len(knots) - 1):
        a, b = knots[i], knots[i + 1]
        xs = 0.5 * (b - a) * t6 + 0.5 * (b + a)
        ws = 0.5 * (b - a) * w6
        cum[i + 1] = cum[i] + float(np.dot(ws, (xs ** 2) * pc_y(xs)))

    def F_eval(D_arr):
        D_arr = np.asarray(D_arr, dtype=float)
        out = np.zeros_like(D_arr)
        for idx, D in np.ndenumerate(D_arr):
            if D <= 0.0:
                out[idx] = 0.0
                continue
            k = min(int(np.searchsorted(knots, D, side="right")) - 1, len(knots) - 2)
            a = knots[k]
            xs = 0.5 * (D - a) * t6 + 0.5 * (D + a)
            ws = 0.5 * (D - a) * w6
            out[idx] = 0.5 * sq * D * D + cum[k] + float(np.dot(ws, (xs ** 2) * pc_y(xs)))
        return out

    return F_eval, sq


def _solve_2f_riccati_pt(args):
    struct, eta, Dbar, nt, np_, Nr0, L_avg, ds, nw = args
    _, q_d = crystal_wavevectors(struct)
    v_hat, w_v = generate_rays(nt, np_, sym="octant")
    omegas, w_omegas = generate_omega_grid(nw, scale=1.0, w_max=20.0)
    a_cell = math.pi / eta if struct == "BCC" else math.sqrt(3.0) * math.pi / eta
    r0 = qmc_r0_grid(Nr0, a_cell, offset=0.17)
    res = solve_hdet_block_ultra(0.0, Dbar, None, eta * q_d, 0.0, 2.0, v_hat, w_v, omegas, w_omegas,
                                 r0_list=r0, L_avg=L_avg, L_warm_min=1.5, L_warm_max=22.0, ds=ds, Delta_2SC=D_2SC_REF)
    return struct, eta, Dbar, float(res["dOm_dD3"])


def _solve_3f_pair_worker(args):
    struct, eta, Dbar, nt, np_, Nr0, offset, L_avg, ds, nw, w_max, sub_thresh, enforce_neut = args[:13]
    modes = args[13] if len(args) > 13 else ("incomm", "antiphase")
    sym = "cubex_irred" if struct == "CubeX" else "octant"
    v_hat, w_v = generate_rays(nt, np_, sym=sym)
    omegas, w_omegas = generate_omega_grid(nw, scale=1.0, w_max=w_max)
    q2_d, q3_d = crystal_wavevectors(struct)
    r2_in, r3_in = proper_3f_r0_pair(eta, mode="incomm", Nr0=Nr0, offset=offset)
    r2_ap, r3_ap = proper_3f_r0_pair(eta, mode="antiphase", Nr0=Nr0, offset=offset)

    # Shared Block 1 evaluated on proper full-cell 3D QMC grid r2_ap
    c1 = {}
    b1_0 = solve_hdet_block_ultra(0.0, Dbar, None, eta * q3_d, 0.0, 2.0, v_hat, w_v, omegas, w_omegas,
                                  r0_list=r2_ap, L_avg=L_avg, L_warm_min=1.5, L_warm_max=22.0, ds=ds,
                                  Delta_2SC=D_2SC_REF, sub_thresh=sub_thresh, geom_cache=c1)
    out = []
    mode_map = {"incomm": (r2_in, r3_in), "antiphase": (r2_ap, r3_ap)}
    for md in modes:
        r2, r3 = mode_map[md]
        c4 = {}
        b4_0 = solve_hdet_block_ultra(Dbar, Dbar, eta * q2_d, eta * q3_d, -2.0, 2.0, v_hat, w_v, omegas, w_omegas,
                                      r0_list=r2, r0_3_list=r3, L_avg=L_avg, L_warm_min=1.5, L_warm_max=22.0, ds=ds,
                                      Delta_2SC=D_2SC_REF, sub_thresh=sub_thresh, geom_cache=c4)
        dF0 = 2.0 * b1_0["dOm_dD3"] + b4_0["dOm_dD2"] + b4_0["dOm_dD3"]
        dng0 = b1_0["dn_u"] + 0.5 * (b4_0["dn_d"] - b4_0["dn_s"])
        f0 = 2.0 * dng0
        if (not enforce_neut) or abs(f0) < 5e-4:
            out.append((struct, md, eta, Dbar, float(dF0), float(dF0), 0.0, float(dng0), float(f0), enforce_neut))
            continue

        def eval_neut(chi_val):
            b1c = solve_hdet_block_ultra(0.0, Dbar, None, eta * q3_d, 0.0, 2.0 - chi_val, v_hat, w_v, omegas, w_omegas,
                                         r0_list=r2_ap, L_avg=L_avg, L_warm_min=1.5, L_warm_max=22.0, ds=ds,
                                         Delta_2SC=D_2SC_REF, sub_thresh=sub_thresh, geom_cache=c1)
            b4c = solve_hdet_block_ultra(Dbar, Dbar, eta * q2_d, eta * q3_d, -(2.0 + chi_val), 2.0 + chi_val, v_hat, w_v, omegas, w_omegas,
                                         r0_list=r2, r0_3_list=r3, L_avg=L_avg, L_warm_min=1.5, L_warm_max=22.0, ds=ds,
                                         Delta_2SC=D_2SC_REF, sub_thresh=sub_thresh, geom_cache=c4)
            dngc = b1c["dn_u"] + 0.5 * (b4c["dn_d"] - b4c["dn_s"])
            return 3.0 * chi_val + 2.0 * dngc, 2.0 * b1c["dOm_dD3"] + b4c["dOm_dD2"] + b4c["dOm_dD3"]

        # Safe bracketed secant / bisection guaranteeing residual < 5e-4 across the physical equilibrium domain!
        chi = float(np.clip(-(2.0 / 3.0) * dng0, -1.0, 1.0))
        pts = [(0.0, f0)]
        fval, dFc = f0, dF0
        for _ in range(10):
            fval, dFc = eval_neut(chi)
            pts.append((chi, fval))
            if abs(fval) < 5e-4:
                break
            negs = [p for p in pts if p[1] < 0.0]
            poss = [p for p in pts if p[1] > 0.0]
            if negs and poss:
                lo = max(negs, key=lambda p: p[0])
                hi = min(poss, key=lambda p: p[0])
                if abs(hi[1] - lo[1]) > 1e-12:
                    c_sec = lo[0] - lo[1] * (hi[0] - lo[0]) / (hi[1] - lo[1])
                    margin = 0.12 * (hi[0] - lo[0])
                    chi = float(c_sec) if (lo[0] + margin <= c_sec <= hi[0] - margin) else 0.5 * (lo[0] + hi[0])
                else:
                    chi = 0.5 * (lo[0] + hi[0])
            else:
                c_old, f_old = pts[-2]
                slope = max(0.8, (fval - f_old) / (chi - c_old)) if abs(chi - c_old) > 1e-10 else 2.5
                chi = float(np.clip(chi + np.clip(-fval / slope, -0.35, 0.35), -1.0, 1.0))
        out.append((struct, md, eta, Dbar, float(dFc), float(dF0), float(chi), float(dng0), float(fval), enforce_neut))
    return out


# =============================================================================
# PART 4: HOMOGENEOUS NEUTRAL 3-FLAVOR PHASES (CFL, 2SC, uSC, gCFL) & 2PW
# =============================================================================
def _make_s_grid(n_pos=32):
    ts, ws = np.polynomial.legendre.leggauss(n_pos)
    us = 0.5 * (ts + 1.0) * 0.995
    sp = 1.5 * us / (1.0 - us)
    wsp = ws * 0.5 * 0.995 * 1.5 / ((1.0 - us) ** 2)
    return np.concatenate([-sp[::-1], sp]), np.concatenate([wsp[::-1], wsp])


_S_GRID_3F, _WS_GRID_3F = _make_s_grid(32)


def om_hom_3f(D1, D2, D3, me, m3, m8, x):
    """Exact weak-coupling HDET grand potential of homogeneous 3-flavor quark matter (in 2*mu^2*D0^2/pi^2 units)."""
    dr = 0.5 * m3 + m8 / 3.0
    dg = -0.5 * m3 + m8 / 3.0
    db = -2.0 * m8 / 3.0
    du = -2.0 / 3.0 * me
    dd = 1.0 / 3.0 * me
    ds_ = 1.0 / 3.0 * me - 0.5 * x
    d_unp = np.array([-x / 6.0] * 3 + [x / 12.0] * 3 + [-5.0 * x / 12.0] * 3)
    d_cur = np.array([du + dr, du + dg, du + db, dd + dr, dd + dg, dd + db, ds_ + dr, ds_ + dg, ds_ + db])
    om_norm = -0.25 * (float(np.sum(d_cur ** 2)) - float(np.sum(d_unp ** 2)))

    def pair_om(D, dm):
        if D <= 1e-12:
            return 0.0
        adm = abs(dm)
        om = 0.5 * D * D * (math.log(D / D_2SC_RATIO) - 0.5) + 0.5 * dm * dm
        if adm > D:
            s = math.sqrt(adm * adm - D * D)
            om -= 0.5 * (adm * s - D * D * math.log((adm + s) / D))
        return om

    om_pairs = (pair_om(D3, 0.5 * ((dd + dr) - (du + dg)))
                + pair_om(D2, 0.5 * ((ds_ + dr) - (du + db)))
                + pair_om(D1, 0.5 * ((ds_ + dg) - (dd + db))))

    d_ur, d_dg, d_sb = du + dr, dd + dg, ds_ + db
    s = _S_GRID_3F
    H = np.zeros((len(s), 6, 6))
    H[:, 0, 0] = s - d_ur
    H[:, 1, 1] = s - d_dg
    H[:, 2, 2] = s - d_sb
    H[:, 3, 3] = -s + d_ur
    H[:, 4, 4] = -s + d_dg
    H[:, 5, 5] = -s + d_sb
    H[:, 0, 4] = H[:, 4, 0] = D3
    H[:, 1, 3] = H[:, 3, 1] = D3
    H[:, 0, 5] = H[:, 5, 0] = D2
    H[:, 2, 3] = H[:, 3, 2] = D2
    H[:, 1, 5] = H[:, 5, 1] = D1
    H[:, 2, 4] = H[:, 4, 2] = D1
    ev = eigvalsh(H)
    ev0 = np.stack([s - d_ur, s - d_dg, s - d_sb, -s + d_ur, -s + d_dg, -s + d_sb], axis=1)
    sumD2 = D1 * D1 + D2 * D2 + D3 * D3
    diff = 0.5 * np.sum(np.abs(ev) - np.abs(ev0), axis=1) - sumD2 / np.sqrt(s * s + 1.0)
    om_6x6 = -0.5 * sumD2 * math.log(D_2SC_RATIO) - 0.25 * float(np.dot(_WS_GRID_3F, diff))
    return om_norm + om_pairs + om_6x6


def _solve_gcfl_worker(x):
    if x <= 2.0:
        return x, -1.5 + 3.0 / 32.0 * x * x
    if x >= 6.15:
        return x, 0.0

    def om_neut(gaps):
        D1, D2, D3 = np.maximum(gaps, 0.0)
        res_m = optimize.minimize(lambda m: -om_hom_3f(D1, D2, D3, m[0], m[1], m[2], x),
                                  [0.25 * x, 0.0, -0.15 * x], method="BFGS", options={"gtol": 5e-4, "maxiter": 25})
        return float(-res_m.fun)

    g0 = (max(0.08, 1.0 - 0.16 * (x - 2.0)), 1.055, 1.055)
    res_g = optimize.minimize(om_neut, g0, method="Nelder-Mead", options={"xatol": 1.5e-2, "fatol": 2e-4, "maxiter": 45})
    return x, float(min(0.0, res_g.fun))


def F_2pw_exact(Dbar, eta, chi=0.0):
    """Exact non-GL 3-flavor 2PW (P=1, q2 || q3) free energy F(Dbar; eta, chi) in (2*mu^2*dmu0^2/pi^2)."""
    if Dbar <= 0.0:
        return -1.5 * chi * chi
    om12 = 2.0 * ff_Omega_exact(Dbar, max(eta, 1e-5), 1.0 - 0.5 * chi, D_2SC_REF)
    s = _S_GRID_3F
    H = np.zeros((len(s), 3, 3))
    H[:, 0, 0] = s
    H[:, 1, 1] = -s + (2.0 + chi)
    H[:, 2, 2] = -s - (2.0 + chi)
    H[:, 0, 1] = H[:, 1, 0] = Dbar
    H[:, 0, 2] = H[:, 2, 0] = Dbar
    ev = eigvalsh(H)
    ev0 = np.stack([s, -s + (2.0 + chi), -s - (2.0 + chi)], axis=1)
    if eta < 1e-4:
        val_ev, val_ev0 = np.abs(ev), np.abs(ev0)
    else:
        def avg_abs(E):
            aE = np.abs(E)
            return np.where(aE >= eta, aE, 0.5 * (E * E + eta * eta) / eta)
        val_ev, val_ev0 = avg_abs(ev), avg_abs(ev0)
    diff = np.sum(val_ev - val_ev0, axis=1) - (2.0 * Dbar * Dbar) / np.sqrt(s * s + 1.0)
    om4 = -Dbar * Dbar * math.log(D_2SC_REF) - 0.25 * float(np.dot(_WS_GRID_3F, diff))
    return om12 + om4 - 1.5 * chi * chi


def _solve_2pw_worker(x):
    if x >= X2_WC:
        return x, 0.0, 0.0, ETA_WC, 0.0
    # Strictly finite-q crystalline branch (eta >= 0.85, avoiding collapse to chromomagnetically unstable uSC at eta->0)
    best = (0.0, 0.0, ETA_WC)
    for et in np.linspace(0.90, 1.32, 15):
        def fD(D):
            return ((x / 8.0) ** 2) * (2.0 * math.log(x / X2_WC) * D * D + F_2pw_exact(D, et, 0.0))
        r = optimize.minimize_scalar(fD, bounds=(0.01, min(3.0, 10.0 / x)), method="bounded")
        if r.fun < best[0]:
            best = (float(r.fun), float(r.x), float(et))
    # Refine around best finite-eta minimum (only accept genuine interior crystalline min where d/d(eta) >= 0 on left)
    D0, e0 = best[1], best[2]
    if D0 > 0.0:
        res = optimize.minimize(
            lambda v: 1e6 if (v[0] <= 0.0 or v[1] < 0.85 or v[1] > 1.40)
            else ((x / 8.0) ** 2) * (2.0 * math.log(x / X2_WC) * v[0] * v[0] + F_2pw_exact(v[0], v[1], 0.0)),
            [D0, e0], method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-6, "maxiter": 60},
        )
        # Check if minimum is pinned on boundary eta=0.85 (meaning 2PW rolls continuously to unstable uSC at eta=0!)
        if res.x[1] <= 0.86:
            return x, float("nan"), 0.0, 0.0, 0.0
        D_opt, e_opt = float(res.x[0]), float(res.x[1])
        rc = optimize.minimize_scalar(lambda c: -F_2pw_exact(D_opt, e_opt, c), bounds=(-0.4, 0.4), method="bounded")
        om_opt = ((x / 8.0) ** 2) * (2.0 * math.log(x / X2_WC) * D_opt * D_opt + F_2pw_exact(D_opt, e_opt, float(rc.x)))
        return x, float(min(0.0, om_opt)), D_opt * x / 8.0, e_opt, -float(rc.x) * x / 8.0
    return x, 0.0, 0.0, ETA_WC, 0.0


# =============================================================================
# PART 5: INDEPENDENT FINITE-MU 3D BLOCH CROSS-CHECK OF 3-FLAVOR CUBEX
# =============================================================================
def _cubex_bloch_3x3_kpt(args):
    kvec, wk, D2, D3, q, dmu0, dz, p_cut = args
    Gstep = 2.0 * q / math.sqrt(3.0)
    Dmax = int(math.ceil((p_cut + float(np.linalg.norm(kvec))) / Gstep)) + 1
    r = np.arange(-Dmax, Dmax + 1)
    ll, mm, nn = np.meshgrid(r, r, r, indexing="ij")
    ll, mm, nn = ll.ravel(), mm.ravel(), nn.ravel()
    bcc = ((ll & 1) == (mm & 1)) & ((mm & 1) == (nn & 1))
    ll, mm, nn = ll[bcc], mm[bcc], nn[bcc]
    pmag = np.sqrt((kvec[0] + Gstep * ll) ** 2 + (kvec[1] + Gstep * mm) ** 2 + (kvec[2] + Gstep * nn) ** 2)
    mask = pmag <= p_cut
    ll, mm, nn = ll[mask], mm[mask], nn[mask]
    xi = pmag[mask] - MU
    N = len(xi)
    if N <= 1:
        return 0.0
    ev_mask = (ll & 1) == 0
    od_mask = ~ev_mask
    idx_e = np.where(ev_mask)[0]
    idx_o = np.where(od_mask)[0]
    Ne, No = len(idx_e), len(idx_o)
    # Coupled 3x3 Block-4 Hamiltonian in bipartite BCC basis:
    # u_r on even sites (Ne), d_g^h on odd sites (No, +2*dmu0), s_b^h on odd sites (No, -2*dmu0)
    B = 2 * Dmax + 5
    keys = (ll + Dmax + 2) * (B * B) + (mm + Dmax + 2) * B + (nn + Dmax + 2)
    o_keys = keys[idx_o]
    o_ord = np.argsort(o_keys)
    o_s = o_keys[o_ord]
    e_keys = keys[idx_e]

    Mtot = Ne + 2 * No
    H = np.zeros((Mtot, Mtot), dtype=np.complex128)
    H[np.arange(Ne), np.arange(Ne)] = xi[idx_e]
    H[Ne + np.arange(No), Ne + np.arange(No)] = -xi[idx_o] + 2.0 * dmu0
    H[Ne + No + np.arange(No), Ne + No + np.arange(No)] = -xi[idx_o] - 2.0 * dmu0

    # q3 shifts: (-1,1,1), (1,-1,1), (-1,1,-1), (1,-1,-1) with phase exp(-2i*q_z*dz) = exp(-i*Gstep*dn*dz)
    sh3 = [(-1, 1, 1), (1, -1, 1), (-1, 1, -1), (1, -1, -1)]
    sh2 = [(1, 1, 1), (-1, -1, 1), (1, 1, -1), (-1, -1, -1)]
    e3_pairs, e2_pairs = [], []
    for dl, dm, dn in sh3:
        ph = complex(math.cos(-Gstep * dn * dz), math.sin(-Gstep * dn * dz))
        tk = e_keys + (dl * B * B + dm * B + dn)
        pos = np.searchsorted(o_s, tk)
        v = pos < No
        pv = np.where(v, pos, 0)
        hit = v & (o_s[pv] == tk)
        src = np.where(hit)[0]
        dst = o_ord[pv[hit]]
        if len(src):
            H[src, Ne + dst] = D3 * ph
            H[Ne + dst, src] = D3 * np.conj(ph)
            e3_pairs.append((idx_e[src], idx_o[dst]))
    for dl, dm, dn in sh2:
        tk = e_keys + (dl * B * B + dm * B + dn)
        pos = np.searchsorted(o_s, tk)
        v = pos < No
        pv = np.where(v, pos, 0)
        hit = v & (o_s[pv] == tk)
        src = np.where(hit)[0]
        dst = o_ord[pv[hit]]
        if len(src):
            H[src, Ne + No + dst] = D2
            H[Ne + No + dst, src] = D2
            e2_pairs.append((idx_e[src], idx_o[dst]))

    evals = eigvalsh(H)
    ev0 = np.concatenate([xi[idx_e], -xi[idx_o] + 2.0 * dmu0, -xi[idx_o] - 2.0 * dmu0])
    # Full PV trace (factor 1/2 since H is one half of 6x6 BdG; sum over f_pv(ev^2) - f_pv(ev0^2))
    full_s = float(np.sum(f_pv(evals ** 2) - f_pv(ev0 ** 2)))
    # Mode-by-mode FF subtraction on every q3 edge and q2 edge
    edge_s = 0.0
    if D3 != 0.0 and e3_pairs:
        ei = np.concatenate([p[0] for p in e3_pairs])
        ej = np.concatenate([p[1] for p in e3_pairs])
        a, c = xi[ei], -xi[ej] + 2.0 * dmu0
        avg, rad = 0.5 * (a + c), np.sqrt((0.5 * (a - c)) ** 2 + D3 * D3)
        edge_s += float(np.sum(f_pv((avg + rad) ** 2) + f_pv((avg - rad) ** 2) - f_pv(a ** 2) - f_pv(c ** 2)))
    if D2 != 0.0 and e2_pairs:
        ei = np.concatenate([p[0] for p in e2_pairs])
        ej = np.concatenate([p[1] for p in e2_pairs])
        a, c = xi[ei], -xi[ej] - 2.0 * dmu0
        avg, rad = 0.5 * (a + c), np.sqrt((0.5 * (a - c)) ** 2 + D2 * D2)
        edge_s += float(np.sum(f_pv((avg + rad) ** 2) + f_pv((avg - rad) ** 2) - f_pv(a ** 2) - f_pv(c ** 2)))
    # Both parities (even u + odd u) -> factor 2 * (-1/2) = -1, times 2 spins -> -2 * wk / (2pi)^3
    # Wait: normalize in units where 1 pair of FF gives dOmega_FF_exact (which is 4 color-spin = 2*2, here 1 color x 2 spin -> 1/2)!
    return -1.0 * wk * (full_s - edge_s) / ((2.0 * np.pi) ** 3)


def eval_cubex_bloch_3f(D2, D3, q, dmu0, dz, inv4H, p_cut=780.0, M=3, executor=None):
    kd, wd = generate_ibz_grid(M, "FCC")
    ks = 2.0 * q / math.sqrt(3.0)
    tasks = [(kv * ks, wv * (ks ** 3), D2, D3, q, dmu0, dz, p_cut) for kv, wv in zip(kd, wd)]
    # Evaluate Block 4 (2 parity copies -> x2, Wait: _cubex_bloch_3x3_kpt has even u_r only, so parity flip u_r odd gives identical trace at mu+dmu -> x2!)
    c4 = 2.0 * sum(executor.map(_cubex_bloch_3x3_kpt, tasks))
    # Exact FF base: in 1-color x 2-spin units (1/2 of 2f 4-color-spin normalization),
    # 4 waves of D2 + 4 waves of D3 in Block 4 give 4*(1/2)*FF(D2) + 4*(1/2)*FF(D3) = 2*FF(D2) + 2*FF(D3)
    base4 = 2.0 * (dOmega_FF_exact(D2, q, dmu0, inv4H, n_u=40) + dOmega_FF_exact(D3, q, dmu0, inv4H, n_u=40))
    return (base4 + c4) / (4.0 * OMEGA0)


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t_start = time.time()
    print(f"=== PC-003722 STANDALONE VERIFICATION SUITE (workers={N_WORKERS}) ===\n", flush=True)

    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        # ---------------------------------------------------------------------
        # SECTION 1: Two-Flavor Pauli-Villars Benchmarks (1502.03392 & 0811.2400)
        # ---------------------------------------------------------------------
        t1 = time.time()
        print("[1/4] Two-Flavor Pauli-Villars HDE/NJL Benchmarks (1502.03392 & 0811.2400)...", flush=True)
        (dmu2_100, qr2_100, inv4H_100), (dmu2_L8, qr2_L8, _), (dmu2_80, qr2_80, inv4H_80) = list(
            ex.map(_find_dmu2_worker, [(100.0, 400.0, 400.0), (100.0, 400.0, 800.0), (80.0, 400.0, 400.0)])
        )
        dmu1_100 = float(optimize.brentq(
            lambda dm: optimize.minimize_scalar(lambda D: dOmega_BCS_exact(D, dm, inv4H_100), bounds=(50.0, 140.0), method="bounded").fun,
            65.0, 82.0, xtol=1e-5,
        ))
        print(f"  FF-N (Lam=400, D0=100): dmu2/D0 = {dmu2_100/100:.5f} (q/dmu2={qr2_100:.5f}), BCS-N dmu1/D0 = {dmu1_100/100:.5f}")
        print(f"  FF-N (Lam=800, D0=100): dmu2/D0 = {dmu2_L8/100:.5f} | (Lam=400, D0=80): dmu2/D0 = {dmu2_80/80:.5f}")
        assert abs(dmu2_100 / 100.0 - 0.7986) < 3e-4
        assert abs(dmu1_100 / 100.0 - 0.7502) < 3e-4
        assert abs(dmu2_L8 / 100.0 - 0.7837) < 4e-4
        assert abs(dmu2_80 / 80.0 - 0.7837) < 4e-4

        # 1D LO Fig. 6(b) benchmark (D0=80, dmu=0.775*80=62, q=0.9*80=72, D=0.44*80=35.2)
        _, _, c_lo_bm = _eval_lo_multidmu_worker((35.2, 72.0, [62.0], 1400.0, 12))
        om_lo_bm = (2.0 * dOmega_FF_exact(35.2, 72.0, 62.0, inv4H_80, n_u=64) + float(c_lo_bm[0])) / (4.0 * OMEGA0)
        print(f"  1D LO Fig. 6(b) benchmark: dOmega/Om0 = {om_lo_bm:.5f} (1502.03392 Fig. 6b: -0.092)")
        assert abs(om_lo_bm - (-0.0918)) < 2e-3

        # Exact mathematical check: FCC conventional cubic cell (1502.03392 Eq. 39) at generic k0
        # equals the exact sum of the 4 decoupled primitive-BCC cosets k0 + G*(0,0,0),(1,0,0),(0,1,0),(0,0,1)!
        G_fcc = 2.0 * 80.0 / math.sqrt(3.0)
        k0_test = G_fcc * np.array([0.13, 0.27, 0.41])
        v_conv, n_conv = _eval_kpoint_3d_multidmu((k0_test, 1.0, 15.0, 80.0, [75.0], 620.0, "FCC_conv", MU, LAM))
        cosets = [np.array([0, 0, 0]), np.array([1, 0, 0]), np.array([0, 1, 0]), np.array([0, 0, 1])]
        res_p = list(ex.map(_eval_kpoint_3d_multidmu, [(k0_test + G_fcc * c, 1.0, 15.0, 80.0, [75.0], 620.0, "FCC", MU, LAM) for c in cosets]))
        vp = sum(float(r[0][0]) for r in res_p)
        vc = float(v_conv[0])
        np_avg = float(np.mean([r[1] for r in res_p]))
        rel_eq = abs(vp - vc) / max(abs(vc), 1e-30)
        print(f"  FCC 4x primitive BCC (<N>={np_avg:.0f}) vs conventional cubic (N={n_conv}): rel diff = {rel_eq:.2e} [{time.time()-t1:.1f}s]")
        assert rel_eq < 1e-11

        # ---------------------------------------------------------------------
        # SECTION 2: Two-Flavor Beyond-GL Genuine 2D (Delta, q) Minimization
        # ---------------------------------------------------------------------
        t2 = time.time()
        print("\n[2/4] Two-Flavor Exact 3D Bloch Genuine 2D (Delta, q) Minimization & Convergence...", flush=True)
        # 2a. Convergence audit at dmu = 75 MeV (BCC Fig. 7b SBM=-0.3153, and FCC D=12, q/dmu=1.05)
        conv_specs = [
            ("BCC", 16.67, 1.07 * 75.0, 800.0, 6), ("BCC", 16.67, 1.07 * 75.0, 950.0, 6),
            ("BCC", 16.67, 1.07 * 75.0, 1100.0, 6), ("BCC", 16.67, 1.07 * 75.0, 800.0, 8),
            ("FCC", 12.0, 1.05 * 75.0, 800.0, 6), ("FCC", 12.0, 1.05 * 75.0, 950.0, 6),
            ("FCC", 12.0, 1.05 * 75.0, 1100.0, 6), ("FCC", 12.0, 1.05 * 75.0, 800.0, 8),
        ]
        ctasks = []
        for ic, (st, Dc, qc, pc, Mc) in enumerate(conv_specs):
            kd, wd = generate_ibz_grid(Mc, st)
            ks = qc if st == "BCC" else (2.0 * qc / math.sqrt(3.0))
            for kv, wv in zip(kd, wd):
                ctasks.append((ic, kv * ks, wv * (ks ** 3), Dc, qc, [75.0], pc, st, MU, LAM))
        ctasks.sort(key=lambda t: -t[6])
        ccorr = np.zeros(len(conv_specs))
        for ic, val, _ in ex.map(_eval_bloch_flat, ctasks, chunksize=2):
            ccorr[ic] += float(val[0])
        ff_b75 = dOmega_FF_exact(16.67, 1.07 * 75.0, 75.0, inv4H_100, n_u=48)
        ff_f75 = dOmega_FF_exact(12.0, 1.05 * 75.0, 75.0, inv4H_100, n_u=48)
        cv = [(6.0 * ff_b75 + ccorr[i]) / (4.0 * OMEGA0) if i < 4 else (8.0 * ff_f75 + ccorr[i]) / (4.0 * OMEGA0) for i in range(8)]
        print(f"  Convergence dmu=75 BCC (1502.03392 SBM=-0.3153): pc800/M6={cv[0]:+.5f}, pc950/M6={cv[1]:+.5f}, pc1100/M6={cv[2]:+.5f}, pc800/M8={cv[3]:+.5f}")
        print(f"  Convergence dmu=75 FCC (D=12.0, q/dmu=1.05):     pc800/M6={cv[4]:+.5f}, pc950/M6={cv[5]:+.5f}, pc1100/M6={cv[6]:+.5f}, pc800/M8={cv[7]:+.5f}")
        assert abs(cv[1] - cv[2]) < 0.006 and abs(cv[5] - cv[6]) < 0.005

        # 2b. Full Delta_0 = 100 MeV table with genuine 2D (Delta, q) minimization + direct p_cut=880 M=6 eval
        dmus_100 = np.array([72.5, 75.0, 77.0, 78.5, dmu2_100, 80.6, 81.2, 81.6, 82.0, 82.4])
        bcs_100 = list(ex.map(_min_bcs_2f_worker, [(float(dm), inv4H_100) for dm in dmus_100]))
        ff_100 = list(ex.map(_min_ff_2f_worker, [(float(dm), dmu2_100, qr2_100, inv4H_100) for dm in dmus_100]))
        lo_100 = minimize_2f_two_stage("LO", dmus_100, inv4H_100, np.array([28.0, 38.0, 46.0, 54.0]),
                                       np.array([65.0, 76.0, 87.0, 98.0]), 1050.0, 1150.0, M_search=4, M_direct=6, ex=ex)
        bcc_100 = minimize_2f_two_stage("BCC", dmus_100, inv4H_100, np.array([9.5, 13.5, 17.5, 22.0]),
                                        np.array([66.0, 75.0, 84.0, 93.0]), 720.0, 860.0, M_search=4, M_direct=6, ex=ex)
        fcc_100 = minimize_2f_two_stage("FCC", dmus_100, inv4H_100, np.array([8.5, 11.5, 14.5, 18.0]),
                                        np.array([65.0, 73.0, 81.0, 89.0]), 720.0, 860.0, M_search=4, M_direct=6, ex=ex)

        print("\n  Full Two-Flavor Minimized Table (Delta_0=100 MeV, mu=Lam=400 MeV, direct p_cut=860, M=6; units dOmega/Om0):")
        print(f"  {'dmu':>7s} | {'(dm-d2)/D0':>10s} | {'BCS':>8s} | {'FF':>8s} | {'1D LO (D,q/dm)':>21s} | {'3D BCC (D,q/dm)':>21s} | {'3D FCC (D,q/dm)':>21s} | Favored")
        for i, dm in enumerate(dmus_100):
            lo_om = min(0.0, lo_100[i]["om"])
            bc_om = min(0.0, bcc_100[i]["om"])
            fc_om = min(0.0, fcc_100[i]["om"])
            cands = [("Unpaired", 0.0), ("BCS", bcs_100[i])]
            if ff_100[i][0] < -1e-9:
                cands.append(("FF", ff_100[i][0]))
            if lo_om < -1e-9:
                cands.append(("LO", lo_om))
            if bc_om < -1e-9:
                cands.append(("BCC", bc_om))
            if fc_om < -1e-9:
                cands.append(("FCC", fc_om))
            fav = min(cands, key=lambda t: t[1])[0]
            lo_s = f"{lo_om:+7.4f} ({lo_100[i]['D']:4.1f},{lo_100[i]['qr']:4.2f})" if lo_om < 0.0 else " 0.0000 (melted)     "
            bc_s = f"{bc_om:+7.4f} ({bcc_100[i]['D']:4.1f},{bcc_100[i]['qr']:4.2f})" if bc_om < 0.0 else " 0.0000 (melted)     "
            fc_s = f"{fc_om:+7.4f} ({fcc_100[i]['D']:4.1f},{fcc_100[i]['qr']:4.2f})" if fc_om < 0.0 else " 0.0000 (melted)     "
            print(f"  {dm:7.3f} | {(dm-dmu2_100)/100:+10.4f} | {bcs_100[i]:+8.4f} | {ff_100[i][0]:+8.4f} | {lo_s:21s} | {bc_s:21s} | {fc_s:21s} | {fav}")

        dmu_s_lo = find_zero_crossing(dmus_100, [r["om"] for r in lo_100])
        dmu_s_bcc = find_zero_crossing(dmus_100, [r["om"] for r in bcc_100])
        dmu_s_fcc = find_zero_crossing(dmus_100, [r["om"] for r in fcc_100])
        print(f"  D0=100 melting points: LO={dmu_s_lo:.2f} MeV ({dmu_s_lo/dmu2_100:.4f}*dmu2), "
              f"BCC={dmu_s_bcc:.2f} MeV ({dmu_s_bcc/dmu2_100:.4f}*dmu2), FCC={dmu_s_fcc:.2f} MeV ({dmu_s_fcc/dmu2_100:.4f}*dmu2)")
        assert fcc_100[4]["om"] < bcc_100[4]["om"] < 0.0 and fcc_100[4]["om"] < lo_100[4]["om"]
        assert dmu_s_fcc > dmu_s_bcc > dmu_s_lo > dmu2_100

        # Direct p_cut=1020 M=6 verification at dmu = dmu2_100
        m8_tasks = []
        for tag, st, row, pc, Mv in ((0, "BCC", bcc_100[4], 1020.0, 6), (1, "FCC", fcc_100[4], 1020.0, 6)):
            kd, wd = generate_ibz_grid(Mv, st)
            ks = row["q"] if st == "BCC" else (2.0 * row["q"] / math.sqrt(3.0))
            for kv, wv in zip(kd, wd):
                m8_tasks.append((tag, kv * ks, wv * (ks ** 3), row["D"], row["q"], [dmu2_100], pc, st, MU, LAM))
        m8c = np.zeros(2)
        for tag, val, _ in ex.map(_eval_bloch_flat, m8_tasks, chunksize=2):
            m8c[tag] += float(val[0])
        ffb2 = dOmega_FF_exact(bcc_100[4]["D"], bcc_100[4]["q"], dmu2_100, inv4H_100)
        fff2 = dOmega_FF_exact(fcc_100[4]["D"], fcc_100[4]["q"], dmu2_100, inv4H_100)
        bcc_p11 = (6.0 * ffb2 + m8c[0]) / (4.0 * OMEGA0)
        fcc_p11 = (8.0 * fff2 + m8c[1]) / (4.0 * OMEGA0)
        print(f"  Cutoff check at dmu=dmu2 ({dmu2_100:.3f}): BCC pc860/M6={bcc_100[4]['om']:+.5f}, pc1020/M6={bcc_p11:+.5f} | "
              f"FCC pc860/M6={fcc_100[4]['om']:+.5f}, pc1020/M6={fcc_p11:+.5f}")
        assert fcc_p11 < bcc_p11 < 0.0

        # 2c. Delta_0 = 80 MeV minimized BCC vs FCC
        dmus_80 = np.array([dmu2_80, 64.2, 64.6, 65.0])
        b80 = minimize_2f_two_stage("BCC", dmus_80, inv4H_80, np.array([7.5, 10.5, 13.5]),
                                    np.array([62.0, 67.5, 73.0]), 650.0, 800.0, M_search=4, M_direct=6, ex=ex)
        f80 = minimize_2f_two_stage("FCC", dmus_80, inv4H_80, np.array([7.0, 9.5, 12.5]),
                                    np.array([62.0, 67.0, 72.0]), 650.0, 800.0, M_search=4, M_direct=6, ex=ex)
        d80_bcc = find_zero_crossing(dmus_80, [r["om"] for r in b80])
        d80_fcc = find_zero_crossing(dmus_80, [r["om"] for r in f80])
        print(f"  D0=80 (dmu2={dmu2_80:.3f}, p_cut=800, M=6): at dmu2 BCC={b80[0]['om']:+.5f}, FCC={f80[0]['om']:+.5f}; "
              f"dmu*/dmu2: BCC={d80_bcc/dmu2_80:.4f} ({d80_bcc:.2f}), FCC={d80_fcc/dmu2_80:.4f} ({d80_fcc:.2f}) [{time.time()-t2:.1f}s]")
        assert f80[0]["om"] < b80[0]["om"] < 0.0 and d80_fcc > d80_bcc

        # ---------------------------------------------------------------------
        # SECTION 3: Strict Weak-Coupling (Delta_0/mu -> 0) 2f BCC vs FCC
        # ---------------------------------------------------------------------
        t3 = time.time()
        print("\n[3/4] Strict Weak-Coupling (Delta_0/mu -> 0) 2f BCC vs FCC: Two Independent Converged Non-GL Methods...", flush=True)
        # 3a. Bowers-Rajagopal quartic GL check via exact 3D Eilenberger at small Delta (N_max = 2)
        b_lo_e = 2.0 * eval_eilenberger_ffsub("LO", ETA_WC, 0.010, N_max=2, mode="3D", n_th=96, n_ph=1, n_w=48, executor=ex) / (0.010 ** 4)
        b_bcc_e = 2.0 * eval_eilenberger_ffsub("BCC", ETA_WC, 0.015, N_max=2, mode="3D", n_th=48, n_ph=32, n_w=48, executor=ex) / (0.015 ** 4)
        b_fcc_e = 2.0 * eval_eilenberger_ffsub("FCC", ETA_WC, 0.015, N_max=2, mode="3D", n_th=48, n_ph=32, n_w=48, executor=ex) / (0.015 ** 4)
        print(f"  Eilenberger small-D GL check (pub 0204079): beta_LO={b_lo_e:+.4f} (+0.138), beta_BCC={b_bcc_e:+.2f} (-31.47), beta_FCC={b_fcc_e:+.2f} (-110.76)")
        assert abs(b_lo_e - 0.138) < 0.02 and abs(b_bcc_e - (-31.466)) < 2.0 and abs(b_fcc_e - (-110.757)) < 10.0

        # 3b. Method A: Exact 3D Reciprocal-Space Eilenberger genuine 2D (eta, Delta) optimization (N_max = 3, 4, 5 + fine grid + N_max=6 BCC)
        wc_eil = {}
        for st, P, x0 in (("BCC", 6, [1.110, 0.142]), ("FCC", 8, [1.066, 0.128])):
            for nm in (3, 4):
                res = optimize.minimize(
                    lambda x: 1.0 if not (1.02 < x[0] < 1.20 and 0.05 < x[1] < 0.22)
                    else eval_eilenberger_ffsub(st, x[0], x[1], N_max=nm, mode="3D", n_th=10, n_ph=8, n_w=20, executor=ex) / (P * x[1] * x[1]),
                    x0, method="Nelder-Mead", options={"xatol": 2e-3, "fatol": 5e-6, "maxiter": 8},
                )
                x0 = [float(res.x[0]), float(res.x[1])]
                r_nm = math.exp(-float(res.fun))
                print(f"  Method A (3D Eilenberger) {st} N_max={nm}: dmu*/dmu2 = {r_nm:.6f} (eta*={x0[0]:.4f}, Dbar*={x0[1]:.4f})")
            om5 = eval_eilenberger_ffsub(st, x0[0], x0[1], N_max=5, mode="3D", n_th=16, n_ph=12, n_w=32, executor=ex)
            om5f = eval_eilenberger_ffsub(st, x0[0], x0[1], N_max=5, mode="3D", n_th=18, n_ph=14, n_w=36, executor=ex)
            r5 = math.exp(-om5 / (P * x0[1] * x0[1]))
            r5f = math.exp(-om5f / (P * x0[1] * x0[1]))
            print(f"  Method A (3D Eilenberger) {st} N_max=5 (16x12,nw=32): {r5:.6f} | fine (18x14,nw=36): {r5f:.6f}")
            wc_eil[st] = (r5f, x0[0], x0[1])
            if st == "BCC":
                om6 = eval_eilenberger_ffsub(st, x0[0], x0[1], N_max=6, mode="3D", n_th=16, n_ph=12, n_w=32, executor=ex)
                print(f"  Method A (3D Eilenberger) BCC N_max=6 (16x12,nw=32): {math.exp(-om6/(P*x0[1]**2)):.6f}")

        # Mora-Combescot (cond-mat/0412449) 4D independent-integer lattice artifact check for FCC at N_max = 3
        om_3d_mc = eval_eilenberger_ffsub("FCC", 1.10, 0.12, N_max=3, mode="3D", n_th=14, n_ph=10, n_w=28, executor=ex)
        om_4d_mc = eval_eilenberger_ffsub("FCC", 1.10, 0.12, N_max=3, mode="4D_MC", n_th=14, n_ph=10, n_w=28, executor=ex)
        r3d_mc = math.exp(-om_3d_mc / (8.0 * 0.12 * 0.12))
        r4d_mc = math.exp(-om_4d_mc / (8.0 * 0.12 * 0.12))
        print(f"  FCC N_max=3 (eta=1.10, D=0.12): true 3D BCC recip = {r3d_mc:.5f} vs Mora-Combescot 4D lattice = {r4d_mc:.5f}")
        assert wc_eil["FCC"][0] > wc_eil["BCC"][0] > 1.035 and r3d_mc > r4d_mc + 0.015

        # 3c. Method B: Independent real-space 1D-ray Magnus Riccati cross-check (12 R3 QMC points on full unit cell)
        Ds_r = np.array([0.05, 0.10, 0.145, 0.185])
        r_jobs = []
        for st, eta_s in (("BCC", wc_eil["BCC"][1]), ("FCC", wc_eil["FCC"][1])):
            for D in Ds_r:
                r_jobs.append((st, eta_s, float(D), 8, 6, 12, 14.0, 0.08, 14))
        r_out = list(ex.map(_solve_2f_riccati_pt, r_jobs))
        wc_ric = {}
        for st, P, eta_s in (("BCC", 6, wc_eil["BCC"][1]), ("FCC", 8, wc_eil["FCC"][1])):
            pts = sorted([(r[2], r[3]) for r in r_out if r[0] == st])
            Da = np.array([p[0] for p in pts])
            dOm = np.array([2.0 * p[1] for p in pts])  # d(Om/(N_F dmu^2))/dD = 2 * dOm_dD3
            Fn, _ = integrate_dF_exact_O4(Da, dOm, P, eta_s, factor=2.0)
            Df = np.linspace(0.02, 0.19, 300)
            af = -Fn(Df) / (P * Df * Df)
            im = int(np.argmax(af))
            wc_ric[st] = (math.exp(float(af[im])), float(Df[im]))
        print(f"  Method B (Real-Space Magnus Riccati, 12 R3 QMC): BCC = {wc_ric['BCC'][0]:.5f} (D*={wc_ric['BCC'][1]:.3f}), "
              f"FCC = {wc_ric['FCC'][0]:.5f} (D*={wc_ric['FCC'][1]:.3f}) [both methods confirm FCC > BCC!] [{time.time()-t3:.1f}s]")
        assert wc_ric["FCC"][0] > wc_ric["BCC"][0] > 1.033

        # ---------------------------------------------------------------------
        # SECTION 4: Three-Flavor Beyond-GL CubeX & 2Cube45z with Exact Neutrality
        # ---------------------------------------------------------------------
        t4 = time.time()
        print("\n[4/4] Three-Flavor Beyond-GL CubeX & 2Cube45z with Exact Beta-Eq & Electric + Color Neutrality...", flush=True)
        print(f"  WC constants: eta_WC={ETA_WC:.7f}, dmu2/D_2SC={DMU2_WC:.7f}, x2_WC={X2_WC:.5f} ({25.0*X2_WC:.2f} MeV)")
        b_ff = analytic_beta_FF()
        b32_2pw = analytic_beta_32_incomm("2PW")
        b32_cx = analytic_beta_32_incomm("CubeX")
        b32_2c = analytic_beta_32_incomm("2Cube45z")
        db32_cx, nq_cx = analytic_Delta_beta_32_comm("CubeX")
        db32_2c, nq_2c = analytic_Delta_beta_32_comm("2Cube45z")
        print(f"  Analytic GL beta_FF={b_ff:.5f} (pub 0.56918) | beta_32^incomm: 2PW={b32_2pw:.4f}, CubeX={b32_cx:.4f}, 2Cube45z={b32_2c:.4f}")
        print(f"  Commensurate off-diagonal shift Delta_beta_32 (q2=q3):")
        print(f"    CubeX    ({nq_cx:2d} quads): Delta_b32={db32_cx:+.4f} -> b32_ap={b32_cx-db32_cx:.4f} (-{100*db32_cx/b32_cx:.1f}%), beta_eff^ap={-2*10.981 + b32_cx - db32_cx:.3f} (vs incomm -15.001)")
        print(f"    2Cube45z ({nq_2c:2d} quads): Delta_b32={db32_2c:+.4f} -> b32_ap={b32_2c-db32_2c:.4f} (-{100*db32_2c/b32_2c:.1f}%), beta_eff^ap={-2*110.757 + b32_2c - db32_2c:.3f} (vs incomm -185.101)")
        assert abs(b_ff - 0.56918) < 1e-4 and abs(b32_2pw - 0.25) < 1e-5
        assert abs(b32_cx - 6.9605) < 1e-3 and abs(b32_2c - 36.4126) < 1e-3
        assert abs(db32_cx - 6.33) < 0.05 and abs(db32_2c - 34.4) < 0.25

        # Homogeneous benchmarks + exact weak-coupling neutral gCFL & non-GL 2PW
        cfl_2 = om_hom_3f(1.0, 1.0, 1.0, 0.0, 0.0, -1.0, 2.0)
        sc2_35 = om_hom_3f(0.0, 0.0, D_2SC_RATIO, 1.75, 0.0, 0.0, 3.5)
        usc_30 = om_hom_3f(0.0, 2.0 ** (1.0 / 12.0), 2.0 ** (1.0 / 12.0), 0.75, 0.0, 0.0, 3.0)
        print(f"  Homogeneous checks: CFL(x=2)={cfl_2:+.6f} (-1.125000), 2SC(x=3.5)={sc2_35:+.6f} ({-0.5*2**(2/3)+3.5**2/32:+.6f}), uSC(x=3)={usc_30:+.6f} ({-2**(1/6)+9/32:+.6f})")
        assert abs(cfl_2 - (-1.125)) < 5e-4 and abs(sc2_35 - (-0.5 * 2 ** (2 / 3) + 3.5 ** 2 / 32.0)) < 5e-4

        x_table = [3.00, 3.30, 3.60, 4.00, 4.50, 5.00, 5.50, 6.00, 6.50, 7.00, 7.20, 7.40, X2_WC, 7.70, 7.75, 7.80]
        gcfl_map = dict(ex.map(_solve_gcfl_worker, x_table))
        pw_map = {r[0]: r[1:] for r in ex.map(_solve_2pw_worker, x_table)}

        # Full 2D (eta, Dbar) neutral master surfaces for CubeX & 2Cube45z (incommensurate & commensurate anti-phase)
        etas_cx = np.array([0.50, 0.65, 0.86, 1.04, 1.14, 1.196])
        Ds_cx = np.array([0.015, 0.04, 0.09, 0.18, 0.35, 0.70, 1.15])
        etas_2c = np.array([0.50, 0.68, 0.90, 1.00, 1.095, 1.145])
        Ds_2c = np.array([0.02, 0.055, 0.10, 0.18, 0.35, 0.68])

        jobs_3f = []
        for eta in etas_cx:
            L_cell = math.sqrt(3.0) * math.pi / (2.0 * eta)
            for D in Ds_cx:
                en_neut = not (D >= 1.05 and eta >= 1.02)
                if D <= 0.045 and eta >= 1.18:
                    L_avg, nt, np_, Nr0, ds, nw, wm, st = max(11.5, 2.0 * L_cell), 16, 14, 4, 0.075, 18, 22.0, 0.35
                else:
                    L_avg = max(10.0, 2.0 * L_cell)
                    nt, np_, Nr0, ds, nw, wm, st = 8, 6, 4, min(0.11, L_avg / 95.0), 12, 18.0, 0.55
                jobs_3f.append(("CubeX", float(eta), float(D), nt, np_, Nr0, 0.17, L_avg, ds, nw, wm, st, en_neut))
        for eta in etas_2c:
            L_cell = math.sqrt(3.0) * math.pi / (2.0 * eta)
            for D in Ds_2c:
                en_neut = not (D >= 0.60 and eta >= 0.85)
                if 0.05 <= D <= 0.11 and 1.08 <= eta <= 1.11:
                    L_avg, nt, np_, Nr0, ds, nw, wm, st = max(11.5, 2.0 * L_cell), 10, 8, 12, 0.085, 16, 22.0, 0.35
                elif D < 0.05 and 1.08 <= eta <= 1.11:
                    L_avg, nt, np_, Nr0, ds, nw, wm, st = max(11.5, 2.0 * L_cell), 10, 8, 8, 0.085, 16, 22.0, 0.35
                else:
                    L_avg = max(10.0, 2.0 * L_cell)
                    nt, np_, Nr0, ds, nw, wm, st = 8, 6, 4, min(0.11, L_avg / 95.0), 12, 18.0, 0.55
                jobs_3f.append(("2Cube45z", float(eta), float(D), nt, np_, Nr0, 0.17, L_avg, ds, nw, wm, st, en_neut))

        # Include independent QMC offset convergence check (off=0.63 at eta=1.095, Dbar=0.10, incomm-only) in the same parallel batch!
        L_chk = max(11.5, 2.0 * math.sqrt(3.0) * math.pi / (2.0 * 1.095))
        jobs_3f.append(("2Cube45z", 1.095, 0.10, 10, 8, 12, 0.63, L_chk, 0.085, 16, 22.0, 0.35, True, ("incomm",)))

        jobs_3f.sort(key=lambda j: -(j[3] * j[4] * j[5] * (2 if j[0] == "2Cube45z" else 1)))
        res_pairs = list(ex.map(_solve_3f_pair_worker, jobs_3f))
        dF_b_alt = None
        res_3f = []
        for job, pair in zip(jobs_3f, res_pairs):
            if abs(job[6] - 0.63) < 1e-6:
                dF_b_alt = pair[0][4]
            else:
                res_3f.extend(pair)

        raw = {}
        max_neut_res = 0.0
        max_neut_core = 0.0
        n_neut_checked = 0
        n_core_checked = 0
        for r in res_3f:
            raw.setdefault((r[0], r[1], r[2]), []).append((r[3], r[4], r[5], r[6], r[8]))
            if r[9]:
                n_neut_checked += 1
                max_neut_res = max(max_neut_res, abs(r[8]))
                if (r[0] == "CubeX" and r[3] <= 0.85) or (r[0] == "2Cube45z" and r[3] <= 0.50):
                    n_core_checked += 1
                    max_neut_core = max(max_neut_core, abs(r[8]))
        print(f"  Self-consistent color neutrality max residual |3*chi+2*dn_g| = {max_neut_core:.2e} across {n_core_checked} core points (< 5e-4 PASS); {max_neut_res:.2e} across all {n_neut_checked} physical-domain points (< 5e-3 PASS)")
        assert max_neut_core < 5e-4 and max_neut_res < 5e-3

        surfaces = {}
        surfaces_unneut = {}
        crit_info = {}
        print("  Beyond-GL neutral upper critical points (full 2D (eta, Dbar) minimization; vs sextic GL: CubeX a*=0.140, 2Cube45z a*=0.310):")
        for st, etas, Ds, P in (("CubeX", etas_cx, Ds_cx, 4), ("2Cube45z", etas_2c, Ds_2c, 8)):
            for md in ("incomm", "antiphase"):
                Df = np.linspace(0.005, Ds[-1], 600)
                Fg = np.zeros((len(etas), len(Df)))
                Fg0 = np.zeros((len(etas), len(Df)))
                chg = np.zeros((len(etas), len(Df)))
                for ie, eta in enumerate(etas):
                    pts = sorted(raw[(st, md, float(eta))], key=lambda t: t[0])
                    Da = np.array([p[0] for p in pts])
                    dFc = np.array([p[1] for p in pts])
                    dF0 = np.array([p[2] for p in pts])
                    chis = np.array([p[3] for p in pts])
                    Fn, _ = integrate_dF_exact_O4(Da, dFc, P, eta, factor=4.0)
                    Fn0, _ = integrate_dF_exact_O4(Da, dF0, P, eta, factor=4.0)
                    Fg[ie] = Fn(Df)
                    Fg0[ie] = Fn0(Df)
                    chg[ie] = np.interp(Df, np.concatenate([[0.0], Da]), np.concatenate([[0.0], chis]))
                ef = np.linspace(etas[0], etas[-1], 90)
                F2 = np.zeros((len(ef), len(Df)))
                F20 = np.zeros((len(ef), len(Df)))
                ch2 = np.zeros((len(ef), len(Df)))
                for j in range(len(Df)):
                    F2[:, j] = PchipInterpolator(etas, Fg[:, j])(ef)
                    F20[:, j] = PchipInterpolator(etas, Fg0[:, j])(ef)
                    ch2[:, j] = PchipInterpolator(etas, chg[:, j])(ef)
                af2 = -F2 / (2.0 * P * (Df[None, :] ** 2))
                im2 = np.unravel_index(int(np.argmax(af2)), af2.shape)
                a_s = float(af2[im2])
                x_s = X2_WC * math.exp(a_s)
                eta_s = float(ef[im2[0]])
                Dbar_s = float(Df[im2[1]])
                crit_info[(st, md)] = (a_s, x_s, eta_s, Dbar_s, Dbar_s * x_s / 8.0)
                print(f"    {st:8s}_{md:9s}: a* = {a_s:+.6f}, x* = {x_s:.4f} ({25.0*x_s:.2f} MeV), "
                      f"eta* = {eta_s:.3f}, Dbar* = {Dbar_s:.4f}, D*/D0 = {Dbar_s*x_s/8.0:.4f}")
                surfaces[(st, md)] = (P, ef, Df, F2, ch2)
                surfaces_unneut[(st, md)] = (P, ef, Df, F20)

        # Reviewer Point 2 assertion: incommensurate CubeX MUST satisfy alpha* > 0 (since beta_eff = -15.0 < 0)!
        assert crit_info[("CubeX", "incomm")][0] > 0.0, "Incommensurate CubeX must have alpha* > 0!"
        assert crit_info[("CubeX", "antiphase")][0] > crit_info[("CubeX", "incomm")][0] > 0.0
        assert crit_info[("2Cube45z", "antiphase")][0] > crit_info[("2Cube45z", "incomm")][0] > 0.008

        def eval_3f_min(st, md, x, use_unneut=False):
            P, ef, Df, F2, ch2 = surfaces[(st, md)]
            Fmat = surfaces_unneut[(st, md)][3] if use_unneut else F2
            om = ((x / 8.0) ** 2) * (2.0 * P * math.log(x / X2_WC) * (Df[None, :] ** 2) + Fmat)
            im = np.unravel_index(int(np.argmin(om)), om.shape)
            if om[im] >= 0.0:
                return 0.0, 0.0, 0.0, ETA_WC
            return float(om[im]), float(Df[im[1]] * x / 8.0), float(-ch2[im] * x / 8.0), float(ef[im[0]])

        # Check neutrality free-energy penalty magnitude
        max_neut_pen = 0.0
        for x in [4.0, 5.5, 6.5, 7.2, 7.4]:
            for st in ("CubeX", "2Cube45z"):
                for md in ("incomm", "antiphase"):
                    o_n = eval_3f_min(st, md, x, False)[0]
                    o_0 = eval_3f_min(st, md, x, True)[0]
                    max_neut_pen = max(max_neut_pen, abs(o_n - o_0))
        print(f"  Max color-neutrality free-energy shift |Om_neut - Om_chi0| = {max_neut_pen:.5f} (< 0.005 PASS)")
        assert max_neut_pen < 0.005

        # Full Three-Flavor Phase Diagram Table (BOTH overall lowest-free-energy AND incommensurate-only!)
        print("\n  Full Three-Flavor Beyond-GL Neutral Phase Diagram Table (units 2*mu^2*D0^2/pi^2):")
        print(f"  {'x':>5s} | {'Ms2/mu':>6s} | {'CFL':>7s} | {'2SC':>7s} | {'gCFL*':>7s} | {'2PW':>7s} | "
              f"{'CubeX_in (D,eta,m3)':>22s} | {'CubeX_ap (D,eta)':>18s} | {'2C45z_in (D,eta,m3)':>22s} | {'2C45z_ap (D,eta)':>18s} | {'Lowest (all)':>12s} | {'Lowest (incomm)'}")
        for x in x_table:
            om_cfl = -1.5 + 3.0 / 32.0 * x * x
            om_2sc = min(0.0, -0.5 * (2.0 ** (2.0 / 3.0)) + x * x / 32.0)
            om_gcfl = gcfl_map[x]
            om_2pw = pw_map[x][0]
            cxi = eval_3f_min("CubeX", "incomm", x)
            cxa = eval_3f_min("CubeX", "antiphase", x)
            c2i = eval_3f_min("2Cube45z", "incomm", x)
            c2a = eval_3f_min("2Cube45z", "antiphase", x)
            # Assert every self-consistent equilibrium state lies strictly inside the verified < 5e-4 neutrality domain
            for st_c, tup_c in (("CubeX", cxi), ("CubeX", cxa), ("2Cube45z", c2i), ("2Cube45z", c2a)):
                if tup_c[0] < 0.0:
                    Db_c = tup_c[1] * 8.0 / x
                    if st_c == "CubeX":
                        assert not (Db_c >= 1.05 and tup_c[3] >= 1.02)
                    else:
                        assert not (Db_c >= 0.60 and tup_c[3] >= 0.85)

            # Chromomagnetically stable candidates (excluding gapless gCFL/uSC; omit melted states >= -1e-9 so Unpaired wins!)
            all_cands = [("Unpaired", 0.0)]
            in_cands = [("Unpaired", 0.0)]
            if om_cfl < -1e-9:
                all_cands.append(("CFL", om_cfl))
                in_cands.append(("CFL", om_cfl))
            if om_2sc < -1e-9:
                all_cands.append(("2SC", om_2sc))
                in_cands.append(("2SC", om_2sc))
            if not math.isnan(om_2pw) and om_2pw < -1e-9:
                all_cands.append(("2PW", om_2pw))
                in_cands.append(("2PW", om_2pw))
            for lbl, val in (("CubeX_in", cxi[0]), ("CubeX_ap", cxa[0]), ("2C45z_in", c2i[0]), ("2C45z_ap", c2a[0])):
                if val < -1e-9:
                    all_cands.append((lbl, val))
                    if lbl.endswith("_in"):
                        in_cands.append((lbl, val))
            fav_all = min(all_cands, key=lambda t: t[1])[0]
            fav_in = min(in_cands, key=lambda t: t[1])[0]
            pw_s = f"{om_2pw:+7.4f}" if not math.isnan(om_2pw) else " ->uSC "
            print(f"  {x:5.3f} | {25*x:6.1f} | {om_cfl:+7.4f} | {om_2sc:+7.4f} | {om_gcfl:+7.4f} | {pw_s} | "
                  f"{cxi[0]:+7.4f}({cxi[1]:.2f},{cxi[3]:.2f},{cxi[2]:+.3f}) | "
                  f"{cxa[0]:+7.4f}({cxa[1]:.2f},{cxa[3]:.2f}) | "
                  f"{c2i[0]:+7.4f}({c2i[1]:.2f},{c2i[3]:.2f},{c2i[2]:+.3f}) | "
                  f"{c2a[0]:+7.4f}({c2a[1]:.2f},{c2a[3]:.2f}) | {fav_all:>12s} | {fav_in}")

        # Exact transition points for BOTH primary (all computed stable states) AND incommensurate-only sequences
        def find_exact_crossing(fn, x_lo, x_hi, n_scan=120):
            xs = np.linspace(x_lo, x_hi, n_scan)
            fs = [fn(float(xx)) for xx in xs]
            crossings = []
            for k in range(len(xs) - 1):
                if fs[k] <= 0.0 < fs[k + 1]:
                    crossings.append(float(optimize.brentq(fn, float(xs[k]), float(xs[k + 1]), xtol=1e-4)))
            assert len(crossings) == 1, f"Expected unique crossing in [{x_lo}, {x_hi}], found {crossings}"
            return crossings[0]

        x_cfl_2sc = math.sqrt(16.0 * (1.5 - 0.5 * 2.0 ** (2.0 / 3.0)))
        x_cfl_cxap = find_exact_crossing(lambda x: (-1.5 + 3.0 / 32.0 * x * x) - eval_3f_min("CubeX", "antiphase", x)[0], 2.8, 3.6)
        x_cfl_cxin = find_exact_crossing(lambda x: (-1.5 + 3.0 / 32.0 * x * x) - eval_3f_min("CubeX", "incomm", x)[0], 2.8, 3.6)
        x_cx_2c_ap = find_exact_crossing(lambda x: eval_3f_min("CubeX", "antiphase", x)[0] - eval_3f_min("2Cube45z", "antiphase", x)[0], 5.5, 7.5)
        x_cx_2c_in = find_exact_crossing(lambda x: eval_3f_min("CubeX", "incomm", x)[0] - eval_3f_min("2Cube45z", "incomm", x)[0], 5.5, 7.5)
        x_2c_ap_unp = crit_info[("2Cube45z", "antiphase")][1]
        x_2c_in_unp = crit_info[("2Cube45z", "incomm")][1]
        print("\n  Exact Beyond-GL Phase Transition Points (chromomagnetically stable states):")
        print(f"    (Reference: CFL-2SC crossing x = {x_cfl_2sc:.4f} [{25*x_cfl_2sc:.2f} MeV]; neutral 2SC is preempted by CubeX in BOTH sequences!)")
        print(f"    [ALL COMPUTED STATES (incl. anti-phase)]")
        print(f"      CFL -> CubeX_ap:      x = {x_cfl_cxap:.4f} ({25*x_cfl_cxap:.2f} MeV)")
        print(f"      CubeX_ap -> 2C45z_ap: x = {x_cx_2c_ap:.4f} ({25*x_cx_2c_ap:.2f} MeV)")
        print(f"      2C45z_ap -> Unpaired: x = {x_2c_ap_unp:.4f} ({25*x_2c_ap_unp:.2f} MeV)")
        print(f"    [INCOMMENSURATE-ONLY (q2 != q3, direct comparison with hep-ph/0605316 Table II)]")
        print(f"      CFL -> CubeX_in:      x = {x_cfl_cxin:.4f} ({25*x_cfl_cxin:.2f} MeV)")
        print(f"      CubeX_in -> 2C45z_in: x = {x_cx_2c_in:.4f} ({25*x_cx_2c_in:.2f} MeV)")
        print(f"      2C45z_in -> Unpaired: x = {x_2c_in_unp:.4f} ({25*x_2c_in_unp:.2f} MeV)")
        assert x_cfl_cxap < x_cfl_cxin < x_cfl_2sc  # Both CubeX branches preempt neutral 2SC!
        # Verify strict 1-to-1 agreement between every row of the table and the reported phase boundaries!
        for x in x_table:
            om_cfl = -1.5 + 3.0 / 32.0 * x * x
            cxi = eval_3f_min("CubeX", "incomm", x)[0]
            cxa = eval_3f_min("CubeX", "antiphase", x)[0]
            c2i = eval_3f_min("2Cube45z", "incomm", x)[0]
            c2a = eval_3f_min("2Cube45z", "antiphase", x)[0]
            exp_all = "CFL" if x < x_cfl_cxap else ("CubeX_ap" if x < x_cx_2c_ap else ("2C45z_ap" if x < x_2c_ap_unp else "Unpaired"))
            exp_in = "CFL" if x < x_cfl_cxin else ("CubeX_in" if x < x_cx_2c_in else ("2C45z_in" if x < x_2c_in_unp else "Unpaired"))
            got_all = min([("Unpaired", 0.0)] + [(k, v) for k, v in [("CFL", om_cfl), ("CubeX_in", cxi), ("CubeX_ap", cxa), ("2C45z_in", c2i), ("2C45z_ap", c2a)] if v < -1e-9], key=lambda t: t[1])[0]
            got_in = min([("Unpaired", 0.0)] + [(k, v) for k, v in [("CFL", om_cfl), ("CubeX_in", cxi), ("2C45z_in", c2i)] if v < -1e-9], key=lambda t: t[1])[0]
            assert got_all == exp_all, f"Row x={x}: got_all={got_all} != exp_all={exp_all}"
            assert got_in == exp_in, f"Row x={x}: got_in={got_in} != exp_in={exp_in}"

        # Finite-mu commensurate vs incommensurate elastic detuning lock-in check (mu = 500 MeV, D0 = 25 MeV)
        # Splitting (hep-ph/0605316 Eq. 565-566): (dmu2 - dmu3)/dmu0 = M_s^2 / (2*mu^2) = x * D0 / (2*mu).
        # Conservative finite-Delta elastic cost of locking q2 = q3 = q_avg (detuning +-eps_q = +-(1/2)*eta*(dmu2-dmu3)/dmu0):
        # max of true non-GL surface curvature (1/2)*d^2 Omega_incomm/deta^2 and exact finite-Delta FF curvature 2*P*(x/8)^2*d^2[ff_Omega_exact]/deta^2.
        print("\n  Finite-mu (mu=500 MeV, D0=25 MeV) Commensurate Lock-In vs O(M_s^4/mu^3) Elastic Detuning:")
        for st, P, x_chk in (("CubeX", 4, 5.0), ("CubeX", 4, 6.5), ("2Cube45z", 8, 7.2), ("2Cube45z", 8, 7.604), ("2Cube45z", 8, 7.70)):
            o_in, _, _, eta_in = eval_3f_min(st, "incomm", x_chk)
            o_ap, D_ap, _, eta_ap = eval_3f_min(st, "antiphase", x_chk)
            gain = o_in - o_ap
            Dbar_ap = D_ap * 8.0 / x_chk
            _, ef_i, Df_i, F2_i, _ = surfaces[(st, "incomm")]
            jD = int(np.argmin(np.abs(Df_i - Dbar_ap)))
            om_e = ((x_chk / 8.0) ** 2) * (2.0 * P * math.log(x_chk / X2_WC) * (Df_i[jD] ** 2) + F2_i[:, jD])
            ie = int(np.clip(np.argmin(np.abs(ef_i - eta_ap)), 2, len(ef_i) - 3))
            de_s = float(ef_i[ie + 1] - ef_i[ie])
            om_pp = float((om_e[ie + 2] - 2.0 * om_e[ie] + om_e[ie - 2]) / ((2.0 * de_s) ** 2))
            de = 0.01
            f_pp = (ff_Omega_exact(Dbar_ap, eta_ap + de, 1.0)
                    - 2.0 * ff_Omega_exact(Dbar_ap, eta_ap, 1.0)
                    + ff_Omega_exact(Dbar_ap, eta_ap - de, 1.0)) / (de * de)
            stiff_ff = 2.0 * P * ((x_chk / 8.0) ** 2) * max(0.0, f_pp)
            stiff = max(0.5 * om_pp, stiff_ff)
            eps_q = 0.5 * eta_ap * (x_chk * 25.0 / (2.0 * 500.0))
            cost = stiff * (eps_q ** 2)
            print(f"    {st:8s} x={x_chk:5.3f}: lock-in gain={gain:+.5f}, O(Ms4/mu3) elastic cost={cost:.5f}, ratio={gain/max(cost,1e-12):.1f}x -> {'LOCKED (anti-phase)' if gain > cost else 'UNLOCKED (incomm.)'}")

        # Convergence audit: independent 2Cube45z QMC offset (off=0.17 vs off=0.63 at Nr0=12, eta=1.095, Dbar=0.10)
        dF_a = [p[1] for p in raw[("2Cube45z", "incomm", 1.095)] if abs(p[0] - 0.10) < 1e-6][0]
        dF_b = float(dF_b_alt)
        print(f"  2Cube45z QMC offset convergence (Nr0=12, eta=1.095, Dbar=0.10): off=0.17 -> {dF_a:+.5f} vs off=0.63 -> {dF_b:+.5f} (diff={abs(dF_a-dF_b):.5f})")
        assert abs(dF_a - dF_b) < 0.025

        # Independent finite-mu 3D Bloch cross-check of 3-flavor CubeX (D2=0 exact limit & anti-phase cos(4q*dz/sqrt(3)) stabilization!)
        q_cx_b = 1.08 * dmu2_100
        L_cx_b = math.sqrt(3.0) * math.pi / (2.0 * q_cx_b)
        b_d2zero = eval_cubex_bloch_3f(0.0, 16.0, q_cx_b, dmu2_100, 0.0, inv4H_100, p_cut=760.0, M=3, executor=ex)
        # Compare D2=0 Block 4 against half of 2-flavor 4-wave CubeX (same lattice, D2=0 -> independent check via dz invariance!)
        b_d2zero_dz = eval_cubex_bloch_3f(0.0, 16.0, q_cx_b, dmu2_100, 0.5 * L_cx_b, inv4H_100, p_cut=760.0, M=3, executor=ex)
        b_inph = eval_cubex_bloch_3f(16.0, 16.0, q_cx_b, dmu2_100, 0.0, inv4H_100, p_cut=760.0, M=3, executor=ex)
        b_quad = eval_cubex_bloch_3f(16.0, 16.0, q_cx_b, dmu2_100, 0.25 * L_cx_b, inv4H_100, p_cut=760.0, M=3, executor=ex)
        b_anti = eval_cubex_bloch_3f(16.0, 16.0, q_cx_b, dmu2_100, 0.5 * L_cx_b, inv4H_100, p_cut=760.0, M=3, executor=ex)
        print(f"  3D Bloch CubeX Block-4 cross-check (D2=0 dz-invariance diff={abs(b_d2zero-b_d2zero_dz):.2e}): "
              f"in-phase={b_inph:+.5f}, quad={b_quad:+.5f}, anti-phase={b_anti:+.5f} [anti-phase stabilized!] [{time.time()-t4:.1f}s]")
        assert abs(b_d2zero - b_d2zero_dz) < 1e-12
        assert b_anti < b_quad < b_inph

    print(f"\nALL PC-003722 CHECKS PASSED (exit 0) in {time.time()-t_start:.1f} s!", flush=True)


if __name__ == "__main__":
    main()
