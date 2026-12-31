#!/usr/bin/env python3
"""
Standalone verification script for PC-001352:
Strong pinning and loss of crystalline order in two-dimensional dipolar colloids.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no network).
Loads raw per-realization production archives from ./data/ relative to this script
(so it may be invoked from any working directory, e.g. `cd /tmp && python3 -W error .../verify.py`)
and recomputes all tables, thresholds, bootstrap uncertainties, observation-window scaling,
pair-defect checks, and finite-temperature phase boundaries from raw per-realization data.
"""
import math
import sys
import time
import pathlib
import numpy as np
from scipy.special import zeta, erfc, i0, i1, j0
from scipy.spatial import cKDTree, Voronoi
from scipy.optimize import minimize, linear_sum_assignment
from scipy.integrate import solve_ivp

DATA_DIR = pathlib.Path(__file__).resolve().parent / "data"

# =============================================================================
# FUNDAMENTAL CONSTANTS FOR 2D 1/r^3 DIPOLAR TRIANGULAR LATTICE (a_0 = 1 units)
# =============================================================================
V0 = math.sqrt(3.0) / 2.0
A0_OVER_AWS = math.sqrt(2.0 * math.pi / math.sqrt(3.0))
E_TO_GAMMA = A0_OVER_AWS ** (-3)  # multiply V=1/r^3 energy by this to get Gamma * k_B T
G0_MAG = 4.0 * math.pi / math.sqrt(3.0)
RC_HORN = 10.0 / A0_OVER_AWS      # 5.25037568... a_0 (= 10 a_WS, Horn et al. PRE 2013)
R_EXCL_HORN = 1.0 / A0_OVER_AWS   # 0.52503757... a_0 (= a_WS)


def make_tri_lattice(nx, ny):
    assert ny % 2 == 0
    Lx, Ly = float(nx), float(ny) * V0
    ii, jj = np.meshgrid(np.arange(nx), np.arange(ny), indexing="xy")
    x = (ii + 0.5 * (jj % 2)) % Lx
    y = jj * V0
    return np.column_stack([x.ravel(), y.ravel()]).astype(np.float64), Lx, Ly


def wrap_pbc(pos, Lx, Ly):
    pos[:, 0] = np.mod(pos[:, 0], Lx)
    pos[:, 1] = np.mod(pos[:, 1], Ly)
    pos[pos[:, 0] >= Lx, 0] = 0.0
    pos[pos[:, 1] >= Ly, 1] = 0.0


# =============================================================================
# PURE NUMPY/SCIPY SHIFTED-FORCE 1/r^3 & EXACT 2D EWALD EVALUATORS
# =============================================================================
def sf_energy_forces_pairs(pos, Lx, Ly, rcut, i_idx, j_idx):
    dx = pos[i_idx, 0] - pos[j_idx, 0]
    dy = pos[i_idx, 1] - pos[j_idx, 1]
    dx -= Lx * np.round(dx / Lx)
    dy -= Ly * np.round(dy / Ly)
    r2 = dx * dx + dy * dy
    m = r2 < rcut * rcut
    if not np.any(m):
        return 0.0, np.zeros_like(pos)
    dxm, dym, r2m = dx[m], dy[m], r2[m]
    im, jm = i_idx[m], j_idx[m]
    r = np.sqrt(r2m)
    inv_r = 1.0 / r
    inv_r3 = inv_r / r2m
    inv_rc3 = 1.0 / (rcut ** 3)
    inv_rc4 = inv_rc3 / rcut
    E = float(np.sum(inv_r3 - inv_rc3 + 3.0 * (r - rcut) * inv_rc4))
    fr = 3.0 * (inv_r3 / r2m - inv_rc4 * inv_r)
    fx = fr * dxm
    fy = fr * dym
    F = np.zeros_like(pos)
    np.add.at(F[:, 0], im, fx)
    np.add.at(F[:, 1], im, fy)
    np.add.at(F[:, 0], jm, -fx)
    np.add.at(F[:, 1], jm, -fy)
    return E, F


def sf_energy_forces(pos, Lx, Ly, rcut):
    wrap_pbc(pos, Lx, Ly)
    tree = cKDTree(pos, boxsize=[Lx, Ly])
    pairs = tree.query_pairs(r=rcut, output_type="ndarray")
    if len(pairs) == 0:
        return 0.0, np.zeros_like(pos)
    return sf_energy_forces_pairs(pos, Lx, Ly, rcut, pairs[:, 0], pairs[:, 1])


def lbfgs_sf(pos_init, pinned, Lx, Ly, rcut, gtol=1e-7, maxiter=400):
    free_idx = np.where(~pinned)[0]
    pos_w = pos_init.copy()
    wrap_pbc(pos_w, Lx, Ly)
    if len(free_idx) == 0:
        E, _ = sf_energy_forces(pos_w, Lx, Ly, rcut)
        return pos_w, E, np.zeros_like(pos_w), 0.0
    skin = 0.75
    rlist = rcut + skin
    hskin2 = (0.45 * skin) ** 2
    tree = cKDTree(pos_w, boxsize=[Lx, Ly])
    pairs = tree.query_pairs(r=rlist, output_type="ndarray")
    state = [pairs[:, 0], pairs[:, 1], pos_w.copy()]

    def fg(x):
        pos_w[free_idx] = x.reshape(-1, 2)
        wrap_pbc(pos_w, Lx, Ly)
        ddx = pos_w[:, 0] - state[2][:, 0]
        ddy = pos_w[:, 1] - state[2][:, 1]
        ddx -= Lx * np.round(ddx / Lx)
        ddy -= Ly * np.round(ddy / Ly)
        if np.max(ddx * ddx + ddy * ddy) > hskin2:
            tr = cKDTree(pos_w, boxsize=[Lx, Ly])
            pr = tr.query_pairs(r=rlist, output_type="ndarray")
            state[0], state[1], state[2] = pr[:, 0], pr[:, 1], pos_w.copy()
        E, F = sf_energy_forces_pairs(pos_w, Lx, Ly, rcut, state[0], state[1])
        return E, -F[free_idx].ravel()

    res = minimize(
        fg, pos_w[free_idx].ravel(), method="L-BFGS-B", jac=True,
        options={"gtol": gtol, "ftol": 1e-14, "maxiter": maxiter, "maxcor": 18},
    )
    pos_w[free_idx] = res.x.reshape(-1, 2)
    wrap_pbc(pos_w, Lx, Ly)
    E, F = sf_energy_forces(pos_w, Lx, Ly, rcut)
    fmax = float(np.max(np.linalg.norm(F[free_idx], axis=1)))
    return pos_w, float(E), F, fmax


def langevin_sf(pos, pinned, Lx, Ly, rcut, beta_eff, n_steps, dt, gamma_damp, seed, skin=0.65):
    rng = np.random.default_rng(seed)
    N = len(pos)
    free = ~pinned
    sigma_v = math.sqrt(1.0 / beta_eff)
    vel = np.zeros((N, 2), dtype=np.float64)
    vel[free] = sigma_v * rng.standard_normal((int(np.sum(free)), 2))
    c1 = math.exp(-gamma_damp * dt)
    c2 = math.sqrt(1.0 - c1 * c1) * sigma_v
    hskin2 = (0.46 * skin) ** 2
    rlist = rcut + skin
    wrap_pbc(pos, Lx, Ly)
    pairs = cKDTree(pos, boxsize=[Lx, Ly]).query_pairs(r=rlist, output_type="ndarray")
    ip, jp = pairs[:, 0], pairs[:, 1]
    ref = pos.copy()
    E, F = sf_energy_forces_pairs(pos, Lx, Ly, rcut, ip, jp)
    nf = int(np.sum(free))
    for _ in range(n_steps):
        vel[free] += 0.5 * dt * F[free]
        pos[free] += 0.5 * dt * vel[free]
        vel[free] = c1 * vel[free] + c2 * rng.standard_normal((nf, 2))
        pos[free] += 0.5 * dt * vel[free]
        wrap_pbc(pos, Lx, Ly)
        ddx = pos[:, 0] - ref[:, 0]
        ddy = pos[:, 1] - ref[:, 1]
        ddx -= Lx * np.round(ddx / Lx)
        ddy -= Ly * np.round(ddy / Ly)
        if np.max(ddx * ddx + ddy * ddy) > hskin2:
            pairs = cKDTree(pos, boxsize=[Lx, Ly]).query_pairs(r=rlist, output_type="ndarray")
            ip, jp = pairs[:, 0], pairs[:, 1]
            ref = pos.copy()
        E, F = sf_energy_forces_pairs(pos, Lx, Ly, rcut, ip, jp)
        vel[free] += 0.5 * dt * F[free]
    return E


def make_ewald_kvecs(Lx, Ly, alpha, kcut):
    A = Lx * Ly
    nx_m = int(math.ceil(kcut * Lx / (2.0 * math.pi)))
    ny_m = int(math.ceil(kcut * Ly / (2.0 * math.pi)))
    kxs, kys, fks = [], [], []
    for nx in range(0, nx_m + 1):
        for ny in range(-ny_m, ny_m + 1):
            if nx == 0 and ny <= 0:
                continue
            kx = 2.0 * math.pi * nx / Lx
            ky = 2.0 * math.pi * ny / Ly
            k = math.hypot(kx, ky)
            if k <= kcut:
                w = k / (2.0 * alpha)
                val = (2.0 * alpha / math.sqrt(math.pi)) * math.exp(-w * w) - k * erfc(w)
                kxs.append(kx)
                kys.append(ky)
                fks.append(2.0 * (math.pi / A) * val)
    return np.array(kxs), np.array(kys), np.array(fks)


def ewald_energy_forces(pos, Lx, Ly, alpha, rcut, kxs, kys, fks):
    N = len(pos)
    wrap_pbc(pos, Lx, Ly)
    inv_sqrt_pi = 1.0 / math.sqrt(math.pi)
    pairs = cKDTree(pos, boxsize=[Lx, Ly]).query_pairs(r=rcut, output_type="ndarray")
    F = np.zeros_like(pos)
    e_real = 0.0
    if len(pairs) > 0:
        i, j = pairs[:, 0], pairs[:, 1]
        dx = pos[i, 0] - pos[j, 0]
        dy = pos[i, 1] - pos[j, 1]
        dx -= Lx * np.round(dx / Lx)
        dy -= Ly * np.round(dy / Ly)
        r2 = dx * dx + dy * dy
        r = np.sqrt(r2)
        u = alpha * r
        ex = np.exp(-u * u)
        er = erfc(u)
        inv_r3 = 1.0 / (r2 * r)
        e_real = float(np.sum((er + 2.0 * inv_sqrt_pi * u * ex) * inv_r3))
        fr = (3.0 * er + 2.0 * inv_sqrt_pi * u * (3.0 + 2.0 * u * u) * ex) * inv_r3 / r2
        fx, fy = fr * dx, fr * dy
        np.add.at(F[:, 0], i, fx)
        np.add.at(F[:, 1], i, fy)
        np.add.at(F[:, 0], j, -fx)
        np.add.at(F[:, 1], j, -fy)
    ph = kxs[:, None] * pos[None, :, 0] + kys[:, None] * pos[None, :, 1]
    c = np.cos(ph)
    s = np.sin(ph)
    cre = np.sum(c, axis=1)
    cim = np.sum(s, axis=1)
    e_rec = float(np.sum(fks * (cre * cre + cim * cim)))
    fac = 2.0 * fks[:, None] * (cre[:, None] * s - cim[:, None] * c)
    F[:, 0] += np.sum(fac * kxs[:, None], axis=0)
    F[:, 1] += np.sum(fac * kys[:, None], axis=0)
    A = Lx * Ly
    e_self = -N * (2.0 / (3.0 * math.sqrt(math.pi))) * (alpha ** 3)
    e_k0 = (N * N) * (2.0 * math.sqrt(math.pi) / A) * alpha
    return e_real + e_rec + e_self + e_k0, F


def voronoi_defects_and_psi6(pos, Lx, Ly):
    N = len(pos)
    margin = min(4.2, 0.45 * min(Lx, Ly))
    pts_list = [pos]
    orig_idx = [np.arange(N, dtype=np.int64)]
    for ox in (-Lx, 0.0, Lx):
        for oy in (-Ly, 0.0, Ly):
            if ox == 0.0 and oy == 0.0:
                continue
            sh = pos + np.array([ox, oy])
            m = (sh[:, 0] > -margin) & (sh[:, 0] < Lx + margin) & (sh[:, 1] > -margin) & (sh[:, 1] < Ly + margin)
            if np.any(m):
                pts_list.append(sh[m])
                orig_idx.append(np.where(m)[0])
    all_pts = np.vstack(pts_list)
    all_orig = np.concatenate(orig_idx)
    vor = Voronoi(all_pts)
    nbrs = [[] for _ in range(N)]
    psi6 = np.zeros(N, dtype=np.complex128)
    z = np.zeros(N, dtype=np.int64)
    for p1, p2 in vor.ridge_points:
        if p1 >= N and p2 >= N:
            continue
        if p1 < N:
            ang = math.atan2(all_pts[p2, 1] - all_pts[p1, 1], all_pts[p2, 0] - all_pts[p1, 0])
            psi6[p1] += complex(math.cos(6.0 * ang), math.sin(6.0 * ang))
            z[p1] += 1
            nbrs[p1].append(int(all_orig[p2]))
        if p2 < N:
            ang = math.atan2(all_pts[p1, 1] - all_pts[p2, 1], all_pts[p1, 0] - all_pts[p2, 0])
            psi6[p2] += complex(math.cos(6.0 * ang), math.sin(6.0 * ang))
            z[p2] += 1
            nbrs[p2].append(int(all_orig[p1]))
    psi6 /= np.maximum(z, 1)
    visited = np.zeros(N, dtype=bool)
    n_iso_disl = 0
    n_quartet = 0
    n_free_discl = 0
    comps = []
    for i in range(N):
        if z[i] == 6 or visited[i]:
            continue
        comp, q = [], [i]
        visited[i] = True
        while q:
            u = q.pop()
            comp.append(u)
            for v in nbrs[u]:
                if z[v] != 6 and not visited[v]:
                    visited[v] = True
                    q.append(v)
        zs = sorted(int(z[u]) for u in comp)
        comps.append(zs)
        q_net = sum(6 - int(z[u]) for u in comp)
        if q_net != 0:
            n_free_discl += abs(q_net)
        elif zs == [5, 7]:
            n_iso_disl += 1
        elif zs == [5, 5, 7, 7]:
            n_quartet += 1
    return z, psi6, float(np.sum(z != 6)) / N, n_iso_disl, n_quartet, n_free_discl, comps


def generate_horn_pins(Lx, Ly, n_pin, seed):
    rng = np.random.default_rng(seed)
    r2_min = R_EXCL_HORN * R_EXCL_HORN
    pins = np.empty((n_pin, 2), dtype=np.float64)
    for k in range(n_pin):
        for _ in range(20000):
            x, y = rng.uniform(0.0, Lx), rng.uniform(0.0, Ly)
            if k == 0:
                pins[k] = (x, y)
                break
            dx = pins[:k, 0] - x
            dy = pins[:k, 1] - y
            dx -= Lx * np.round(dx / Lx)
            dy -= Ly * np.round(dy / Ly)
            if not np.any(dx * dx + dy * dy < r2_min):
                pins[k] = (x, y)
                break
    return pins


def embed_pins_in_crystal(nx, ny, pins):
    lat, Lx, Ly = make_tri_lattice(nx, ny)
    N, n_pin = len(lat), len(pins)
    if n_pin == 0:
        return lat, np.zeros(N, dtype=bool), Lx, Ly
    dx = pins[:, None, 0] - lat[None, :, 0]
    dy = pins[:, None, 1] - lat[None, :, 1]
    dx -= Lx * np.round(dx / Lx)
    dy -= Ly * np.round(dy / Ly)
    _, col_ind = linear_sum_assignment(dx * dx + dy * dy)
    used = np.zeros(N, dtype=bool)
    used[col_ind] = True
    pos = np.vstack([pins, lat[~used]])
    pinned = np.zeros(N, dtype=bool)
    pinned[:n_pin] = True
    return pos, pinned, Lx, Ly


def compute_corr_eta_live(pos, psi6, Lx, Ly, r_min=3.0):
    N = len(pos)
    r_max = 0.48 * min(Lx, Ly)
    ii, jj = np.triu_indices(N, k=1)
    dx = pos[jj, 0] - pos[ii, 0]
    dy = pos[jj, 1] - pos[ii, 1]
    dx -= Lx * np.round(dx / Lx)
    dy -= Ly * np.round(dy / Ly)
    r = np.hypot(dx, dy)
    m = (r >= r_min - 0.5) & (r < r_max)
    dx, dy, r, ii, jj = dx[m], dy[m], r[m], ii[m], jj[m]

    Psi6 = np.mean(psi6)
    ang0 = math.atan2(Psi6.imag, Psi6.real) / 6.0 + math.pi / 6.0
    m_ref = (r >= 3.0) & (r <= min(8.0, r_max))
    dxr, dyr = dx[m_ref], dy[m_ref]

    def score(ag):
        s = 0.0
        for k in range(3):
            a = ag + k * math.pi / 3.0
            s += float(np.mean(np.cos(G0_MAG * math.cos(a) * dxr + G0_MAG * math.sin(a) * dyr)))
        return -s / 3.0

    best_a, best_v = ang0, score(ang0)
    for a_init in (ang0, math.pi / 2.0):
        for da in (-0.04, -0.02, 0.0, 0.02, 0.04):
            v = score(a_init + da)
            if v < best_v:
                best_v, best_a = v, a_init + da
    res = minimize(lambda x: score(float(x[0])), np.array([best_a]), method="Nelder-Mead",
                   options={"xatol": 1e-4, "maxiter": 60})
    ag = float(res.x[0])

    gt_pair = np.zeros(len(r), dtype=np.float64)
    for k in range(3):
        a = ag + k * math.pi / 3.0
        gt_pair += np.cos(G0_MAG * math.cos(a) * dx + G0_MAG * math.sin(a) * dy) / 3.0
    g6_pair = psi6[ii].real * psi6[jj].real + psi6[ii].imag * psi6[jj].imag

    rs, gts, g6s = [], [], []
    for s in range(int(r_min), int(r_max - 0.5) + 1):
        ms = (r >= s - 0.5) & (r < s + 0.5)
        if np.sum(ms) >= 50:
            rs.append(float(s))
            gts.append(float(np.mean(gt_pair[ms])))
            g6s.append(float(np.mean(g6_pair[ms])))
    rs, gts, g6s = np.array(rs), np.array(gts), np.array(g6s)
    etaT, xiT, _ = fit_corr_profile(rs, gts, r_min=r_min)
    eta6, xi6, _ = fit_corr_profile(rs, g6s, r_min=r_min)
    return etaT, xiT, eta6, xi6


# =============================================================================
# STATISTICAL / CORRELATION FITTING HELPERS (OPERATING ON RAW PER-REALIZATION DATA)
# =============================================================================
def fit_corr_profile(rs, y, r_min=3.0, r_max=None, y_floor=2e-3):
    m = (rs >= r_min) & np.isfinite(y) & (y > y_floor)
    if r_max is not None:
        m = m & (rs <= r_max + 1e-9)
    if int(np.sum(m)) < 4:
        return float("nan"), float("nan"), float("nan")
    xs, ys = rs[m], y[m]
    lx, ly = np.log(xs), np.log(ys)
    pa = np.polyfit(lx, ly, 1)
    pe = np.polyfit(xs, ly, 1)
    eta = -float(pa[0])
    xi = -1.0 / float(pe[0]) if pe[0] < -1e-6 else 1e6
    chi_alg = float(np.mean((ly - np.polyval(pa, lx)) ** 2))
    chi_exp = float(np.mean((ly - np.polyval(pe, xs)) ** 2))
    ratio = chi_alg / chi_exp if chi_exp > 1e-18 else float("nan")
    return eta, xi, ratio


def linear_crossing(xs, ys, thresh):
    """First upward crossing of threshold by linear interpolation."""
    for k in range(len(xs) - 1):
        y0, y1 = ys[k], ys[k + 1]
        if math.isfinite(y0) and math.isfinite(y1) and y0 <= thresh and y1 >= thresh and y1 > y0:
            return float(xs[k] + (thresh - y0) / (y1 - y0) * (xs[k + 1] - xs[k]))
    return float("nan")


def bootstrap_fss_size(path, rfrac=0.35, typical=True, n_boot=2000, seed=2026):
    d = np.load(path, allow_pickle=False)
    N = int(d["N"])
    Lx, Ly = float(d["Lx"]), float(d["Ly"])
    rs = d["rs"]
    cs = np.unique(d["c"])
    rmax = min(float(rs[-1]), rfrac * min(Lx, Ly))
    if rmax < 6.0:
        rmax = float(rs[-1])

    gt_c, g6_c, Ms = [], [], []
    for cv in cs:
        m = np.abs(d["c"] - cv) < 1e-12
        gt_c.append(d["gt"][m])
        g6_c.append(d["g6"][m])
        Ms.append(int(np.sum(m)))

    if typical:
        per_eT = [np.array([fit_corr_profile(rs, row, r_max=rmax)[0] for row in g]) for g in gt_c]
        per_e6 = [np.array([fit_corr_profile(rs, row, r_max=rmax)[0] for row in g]) for g in g6_c]
        eT_pt = np.array([float(np.nanmean(a)) for a in per_eT])
        e6_pt = np.array([float(np.nanmean(a)) for a in per_e6])
    else:
        eT_pt = np.array([fit_corr_profile(rs, np.mean(g, axis=0), r_max=rmax)[0] for g in gt_c])
        e6_pt = np.array([fit_corr_profile(rs, np.mean(g, axis=0), r_max=rmax)[0] for g in g6_c])

    c13 = linear_crossing(cs, eT_pt, 1.0 / 3.0)
    c40 = linear_crossing(cs, eT_pt, 40.0 / 121.0)
    c16 = linear_crossing(cs, eT_pt, 1.0 / 6.0)
    chx = linear_crossing(cs, e6_pt, 0.25)

    rng = np.random.default_rng(seed + N)
    b13 = np.empty(n_boot)
    b16 = np.empty(n_boot)
    bhx = np.empty(n_boot)
    for b in range(n_boot):
        eT = np.empty(len(cs))
        e6 = np.empty(len(cs))
        for j in range(len(cs)):
            idx = rng.integers(0, Ms[j], size=Ms[j])
            if typical:
                eT[j] = float(np.nanmean(per_eT[j][idx]))
                e6[j] = float(np.nanmean(per_e6[j][idx]))
            else:
                eT[j] = fit_corr_profile(rs, np.mean(gt_c[j][idx], axis=0), r_max=rmax)[0]
                e6[j] = fit_corr_profile(rs, np.mean(g6_c[j][idx], axis=0), r_max=rmax)[0]
        b13[b] = linear_crossing(cs, eT, 1.0 / 3.0)
        b16[b] = linear_crossing(cs, eT, 1.0 / 6.0)
        bhx[b] = linear_crossing(cs, e6, 0.25)

    return {
        "N": N, "L_eff": math.sqrt(Lx * Ly), "R_max": rmax, "cs": cs, "Ms": Ms,
        "c13": c13, "c13_se": float(np.nanstd(b13, ddof=1)),
        "c13_p16": float(np.nanpercentile(b13, 16)), "c13_p84": float(np.nanpercentile(b13, 84)),
        "c40": c40,
        "c16": c16, "c16_se": float(np.nanstd(b16, ddof=1)),
        "chx": chx, "chx_se": float(np.nanstd(bhx, ddof=1)),
        "chx_p16": float(np.nanpercentile(bhx, 16)), "chx_p84": float(np.nanpercentile(bhx, 84)),
        "eT_pt": eT_pt, "e6_pt": e6_pt,
    }


# =============================================================================
# STAGE 1: EXACT 1/r^3 LATTICE SUMS, ELASTIC MODULI, CUTOFF CANCELLATION & EWALD
# =============================================================================
def stage1_exact_lattice():
    print("=" * 84)
    print("STAGE 1: EXACT 2D 1/r^3 LATTICE SUMS, ELASTIC MODULI & 2D EWALD VERIFICATION")
    print("=" * 84)
    L_m3 = lambda z: 3.0 ** (-z) * (zeta(z, 1.0 / 3.0) - zeta(z, 2.0 / 3.0))
    S3 = 6.0 * zeta(1.5) * L_m3(1.5)
    S5 = 6.0 * zeta(2.5) * L_m3(2.5)
    S7 = 6.0 * zeta(3.5) * L_m3(3.5)

    pos0, Lx0, Ly0 = make_tri_lattice(12, 14)
    kxs, kys, fks = make_ewald_kvecs(Lx0, Ly0, 1.2, 10.8)
    E_ew, F_ew = ewald_energy_forces(pos0, Lx0, Ly0, 1.2, 5.5, kxs, kys, fks)
    ew_err = abs(E_ew / len(pos0) - 0.5 * S3)
    fmax_ew = float(np.max(np.abs(F_ew)))

    mu0 = (3.0 / 16.0) * S3 / V0
    B0 = 10.0 * mu0
    lam0 = 9.0 * mu0
    c11_0 = 11.0 * mu0
    K0 = (40.0 / 11.0) * mu0
    nu_P = lam0 / c11_0
    etaG_16pi = (4.0 * math.pi / 3.0) * (12.0 / (11.0 * (11.0 / 40.0) * 16.0 * math.pi))

    # Exact Born lattice sums for shifted-force vs Horn unshifted-force cutoff r_c = 10 a_WS
    s3_cut, s1_cut = 0.0, 0.0
    for m in range(-12, 13):
        for n in range(-12, 13):
            if m == 0 and n == 0:
                continue
            r = math.hypot(m + 0.5 * n, V0 * n)
            if r < RC_HORN:
                s3_cut += r ** (-3)
                s1_cut += r
    s3_ratio = s3_cut / S3
    mu_sf_born = (3.0 * s3_cut + 9.0 * s1_cut * (RC_HORN ** -4)) / (16.0 * V0)
    B_sf_born = (15.0 * s3_cut - 3.0 * s1_cut * (RC_HORN ** -4)) / (8.0 * V0)
    K_sf_born = 4.0 * mu_sf_born * B_sf_born / (B_sf_born + mu_sf_born)

    # Cross-check Born formula against direct finite strain on 24x26 lattice
    pos_p, Lx_p, Ly_p = make_tri_lattice(24, 26)
    Ep0, _ = sf_energy_forces(pos_p, Lx_p, Ly_p, RC_HORN)
    eps = 1e-4
    ps = pos_p.copy(); ps[:, 0] *= (1.0 + eps); ps[:, 1] /= (1.0 + eps)
    Eps, _ = sf_energy_forces(ps, Lx_p * (1.0 + eps), Ly_p / (1.0 + eps), RC_HORN)
    mu_sf = (Eps - Ep0) / (2.0 * Lx_p * Ly_p * eps ** 2)
    s1, s2 = math.sqrt(1.0 + eps), math.sqrt(1.0 - eps)
    Eb1, _ = sf_energy_forces(pos_p * s1, Lx_p * s1, Ly_p * s1, RC_HORN)
    Eb2, _ = sf_energy_forces(pos_p * s2, Lx_p * s2, Ly_p * s2, RC_HORN)
    B_sf = (Eb1 - 2.0 * Ep0 + Eb2) / (Lx_p * Ly_p * eps ** 2)
    K_sf = 4.0 * mu_sf * B_sf / (B_sf + mu_sf)

    print(f"  S_3 = {S3:.15f}, S_5 = {S5:.12f}, S_7 = {S7:.12f}")
    print(f"  Ewald check (N=168): |E/N - S_3/2| = {ew_err:.2e}, max|F| = {fmax_ew:.2e}")
    print(f"  a_0 / a_WS = {A0_OVER_AWS:.8f}, (a_WS/a_0)^3 = {E_TO_GAMMA:.10f}")
    print(f"  Exact T=0 moduli (in Gamma k_B T / a_0^2):")
    print(f"    mu_0 = {mu0 * E_TO_GAMMA:.8f}, B_0 = {B0 * E_TO_GAMMA:.8f}, lam+2mu = {c11_0 * E_TO_GAMMA:.8f}, K_0 = {K0 * E_TO_GAMMA:.8f}")
    print(f"    B_0/mu_0 = 10, K_0/mu_0 = 40/11, nu_P = 9/11 = {nu_P:.8f}, eta_G(K=16pi) = 40/121 = {etaG_16pi:.8f}")
    print(f"  Shifted-force rc={RC_HORN:.4f} a_0 (Born exact): mu_sf/mu_0 = {mu_sf_born/mu0:.6f}, B_sf/B_0 = {B_sf_born/B0:.6f}, K_sf/K_0 = {K_sf_born/K0:.6f}")
    print(f"    (Finite-strain check: mu_sf/mu_0 = {mu_sf/mu0:.6f}, K_sf/K_0 = {K_sf/K0:.6f})")
    print(f"  Unshifted Horn cutoff: S_3(r<5.25)/S_3 = {s3_ratio:.6f} (60.0 / 0.87268 = {60.0/s3_ratio:.2f})")

    assert ew_err < 1e-11 and fmax_ew < 1e-12
    assert abs(S3 - 11.034175734914808) < 1e-12
    assert abs(mu0 * E_TO_GAMMA - 0.34576551) < 1e-6
    assert abs(K0 * E_TO_GAMMA - 1.25732914) < 1e-6
    assert abs(etaG_16pi - 40.0 / 121.0) < 1e-12
    assert abs(mu_sf_born - mu_sf) / mu0 < 5e-4
    assert abs(mu_sf_born / mu0 - 0.99242) < 1e-4
    assert abs(K_sf_born / K0 - 0.97927) < 1e-4
    assert abs(s3_ratio - 0.872682) < 5e-5
    return {"S3": S3, "mu0": mu0, "K0": K0, "mu_sf": mu_sf_born, "K_sf": K_sf_born, "u0_sf": Ep0 / len(pos_p)}


# =============================================================================
# STAGE 2: LIVE E_c, KTHNY RG, SINGLE-PIN, TWO-PIN BOUND QUARTETS & EXCLUSION AUDIT
# =============================================================================
def stage2_microscopic_and_point3(c1):
    print("\n" + "=" * 84)
    print("STAGE 2: DISLOCATION E_c, SINGLE-PIN THEORY, TWO-PIN QUARTETS & POINT-3 AUDIT")
    print("=" * 84)
    # 2a. Live 5-7 dislocation dipole core energy E_c (20x24)
    nx, ny = 20, 24
    Lx, Ly = nx - 0.5, ny * V0
    pts = []
    for j in range(ny):
        y = (j + 0.5) * V0
        if j < ny // 2:
            dx_r = Lx / (nx - 1)
            for m in range(nx - 1):
                pts.append([((m + 0.5 + 0.5 * (j % 2)) * dx_r) % Lx, y])
        else:
            dx_r = Lx / nx
            for m in range(nx):
                pts.append([((m + 0.5 * (j % 2)) * dx_r) % Lx, y])
    pts = np.array(pts, dtype=np.float64)
    pts = (pts + 0.03 * np.random.default_rng(7).standard_normal(pts.shape)) % np.array([Lx, Ly])
    pos_d, E_d, _, fmax_d = lbfgs_sf(pts, np.zeros(len(pts), dtype=bool), Lx, Ly, RC_HORN, gtol=1e-7, maxiter=400)
    z, _, _, n_disl_d, _, n_discl_d, _ = voronoi_defects_and_psi6(pos_d, Lx, Ly)
    d5, d7 = np.where(z == 5)[0], np.where(z == 7)[0]
    assert len(d5) == 2 and len(d7) == 2 and n_discl_d == 0 and n_disl_d == 2
    c_list = []
    for i5 in d5:
        dists = [math.hypot((pos_d[i5, 0] - pos_d[i7, 0] + Lx / 2) % Lx - Lx / 2,
                            (pos_d[i5, 1] - pos_d[i7, 1] + Ly / 2) % Ly - Ly / 2) for i7 in d7]
        j7 = d7[int(np.argmin(dists))]
        dx = (pos_d[j7, 0] - pos_d[i5, 0] + Lx / 2) % Lx - Lx / 2
        dy = (pos_d[j7, 1] - pos_d[i5, 1] + Ly / 2) % Ly - Ly / 2
        c_list.append(((pos_d[i5, 0] + 0.5 * dx) % Lx, (pos_d[i5, 1] + 0.5 * dy) % Ly))
    rx = (c_list[1][0] - c_list[0][0] + Lx / 2) % Lx - Lx / 2
    ry = (c_list[1][1] - c_list[0][1] + Ly / 2) % Ly - Ly / 2

    Lam = 12.0
    nx_m = int(math.ceil(5.5 * Lam * Lx / (2 * math.pi)))
    ny_m = int(math.ceil(5.5 * Lam * Ly / (2 * math.pi)))
    kx = 2 * math.pi * np.arange(-nx_m, nx_m + 1) / Lx
    ky = 2 * math.pi * np.arange(-ny_m, ny_m + 1) / Ly
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX ** 2 + KY ** 2
    mk = K2 > 0
    fac = 2.0 * (1.0 - np.cos(KX[mk] * rx + KY[mk] * ry))
    s_disc = (0.5 / (Lx * Ly)) * float(np.sum((KY[mk] ** 2 / K2[mk] ** 2) * fac * np.exp(-K2[mk] / (2 * Lam ** 2))))
    gamma_E = 0.5772156649015329
    eff_log = s_disc - (1.0 / (4.0 * math.pi)) * (math.log(Lam) + 0.5 * (gamma_E - math.log(2.0)))
    Ec = 0.5 * ((E_d - len(pos_d) * c1["u0_sf"]) - c1["K_sf"] * eff_log)
    print(f"  Live 5-7 dipole (20x24, fmax={fmax_d:.1e}): E_c = {Ec:.5f} eps_0 = {Ec * E_TO_GAMMA:.5f} Gamma k_B T (E_c/K = {Ec / c1['K_sf']:.5f})")
    assert 0.51 < Ec < 0.55

    # 2b. Clean KTHNY RG benchmark
    def kthny_Gamma_m(ec_over_G):
        lo, hi = 45.0, 90.0
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            K_i = c1["K0"] * E_TO_GAMMA * mid
            y_i = math.exp(-ec_over_G * mid)
            def rhs(l, st):
                invK, y = st
                K = 1.0 / max(invK, 1e-12)
                if y > 5.0 or K < 1.0:
                    return [0.0, 0.0]
                a = K / (8.0 * math.pi)
                return [(3.0 * math.pi / 4.0) * (2.0 * i0(a) - i1(a)) * y * y,
                        (2.0 - a) * y + 2.0 * math.pi * i0(a) * y * y]
            sol = solve_ivp(rhs, [0.0, 15.0], [1.0 / K_i, y_i], max_step=0.05)
            if sol.y[1, -1] > 0.5 or 1.0 / sol.y[0, -1] < 16.0 * math.pi:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    Gm_rg = kthny_Gamma_m(0.0676)
    print(f"  Clean KTHNY RG benchmark (E_c=0.0676*Gamma): Gamma_m = {Gm_rg:.2f} (Keim 2007: 61.3 +- 0.4)")
    assert 59.0 < Gm_rg < 61.5

    # 2c. Live 9-point WS-wedge single-pin quadrature
    pos_b, Lx_b, Ly_b = make_tri_lattice(20, 24)
    Eb0, _ = sf_energy_forces(pos_b, Lx_b, Ly_b, RC_HORN)
    i0_idx = 0
    i1_idx = int(np.argmin(np.hypot(pos_b[:, 0] - Lx_b / 2, pos_b[:, 1] - Ly_b / 2)))
    pin2 = np.zeros(len(pos_b), dtype=bool)
    pin2[i0_idx] = True
    pin2[i1_idx] = True

    def virial(p):
        p = p.copy()
        wrap_pbc(p, Lx_b, Ly_b)
        pairs = cKDTree(p, boxsize=[Lx_b, Ly_b]).query_pairs(r=RC_HORN, output_type="ndarray")
        ii, jj = pairs[:, 0], pairs[:, 1]
        dx = p[ii, 0] - p[jj, 0]; dy = p[ii, 1] - p[jj, 1]
        dx -= Lx_b * np.round(dx / Lx_b); dy -= Ly_b * np.round(dy / Ly_b)
        r2 = dx * dx + dy * dy; r = np.sqrt(r2)
        fr = 3.0 * (1.0 / (r2 * r2 * r) - 1.0 / (r * RC_HORN ** 4))
        fx, fy = fr * dx, fr * dy
        return np.array([[np.sum(dx * fx), np.sum(dx * fy)], [np.sum(dx * fy), np.sum(dy * fy)]])

    W0 = virial(pos_b)
    M_pt = np.array([0.5, 0.0])
    K_pt = np.array([0.5, 1.0 / (2.0 * math.sqrt(3.0))])
    pts_q = []
    ng = 3
    for iu in range(ng):
        for iv in range(ng - iu):
            pts_q.append(((iu + 1 / 3) / ng) * M_pt + ((iv + 1 / 3) / ng) * K_pt)
            if iu + iv + 1 < ng:
                pts_q.append(((iu + 2 / 3) / ng) * M_pt + ((iv + 2 / 3) / ng) * K_pt)
    dEs, F2s, Piso2, Pdev2 = [], [], [], []
    for pt in pts_q:
        ptry = pos_b.copy(); ptry[i1_idx] += pt
        prel, Erel, Frel, _ = lbfgs_sf(ptry, pin2, Lx_b, Ly_b, RC_HORN, gtol=1e-7, maxiter=250)
        dEs.append(Erel - Eb0)
        F2s.append(float(Frel[i1_idx, 0] ** 2 + Frel[i1_idx, 1] ** 2))
        dW = virial(prel) - W0
        Piso2.append((0.5 * (dW[0, 0] + dW[1, 1])) ** 2)
        Pdev2.append((0.5 * (dW[0, 0] - dW[1, 1])) ** 2 + dW[0, 1] ** 2)
    F_rms = math.sqrt(float(np.mean(F2s)))
    mu0, K0 = c1["mu0"], c1["K0"]
    sig_per_c = (2.0 / (K0 ** 2 * V0)) * (np.mean(Pdev2) * (9.0 / 11.0) + np.mean(Piso2) * (1.0 / 121.0))
    c_nelson = (1.0 / (64.0 * math.pi)) / sig_per_c
    C_L_per_c = (1.0 / (8.0 * math.pi * V0)) * float(np.mean(F2s)) * (1.0 / mu0 ** 2 + 1.0 / (11.0 * mu0) ** 2)
    Rc_sqrtc = math.sqrt((4.0 / G0_MAG ** 2) / C_L_per_c)
    print(f"  Single-pin WS quadrature (N=480): <dE>={np.mean(dEs):.4f} eps_0, F_rms={F_rms:.4f}, c_Nelson={100*c_nelson:.1f}%, R_c={Rc_sqrtc:.3f}*a_0/sqrt(c)")
    assert 0.20 < np.mean(dEs) < 0.30 and 0.40 < c_nelson < 1.20 and 1.9 < Rc_sqrtc < 2.7

    # 2d. LIVE pure-NumPy/SciPy verification of Reviewer Point 3: explicit d < 2 a_0 bound 5-7-5-7 quartets vs d >= 2 defect-free
    p1 = pos_b[i1_idx].copy()
    print("  Live two-pin checks (pure NumPy/SciPy, N=480):")
    for d_sep, th_deg, exp_q, exp_iso in [(1.50, 0.0, 1, 0), (1.20, 30.0, 1, 0), (2.00, 0.0, 0, 0)]:
        th = math.radians(th_deg)
        p2 = (p1 + np.array([d_sep * math.cos(th), d_sep * math.sin(th)])) % np.array([Lx_b, Ly_b])
        p_init, p_mask, _, _ = embed_pins_in_crystal(20, 24, np.vstack([p1, p2]))
        p_rel, E_rel, _, fm_rel = lbfgs_sf(p_init, p_mask, Lx_b, Ly_b, RC_HORN, gtol=1e-7, maxiter=300)
        _, _, fdef, n_iso, n_q, n_dsc, comps = voronoi_defects_and_psi6(p_rel, Lx_b, Ly_b)
        print(f"    d={d_sep:.2f} a_0, th={th_deg:4.1f} deg: dE={E_rel-Eb0:+.4f}, f_def={fdef:.4f}, quartets={n_q}, iso_disl={n_iso}, discl={n_dsc}, comps={comps}")
        assert n_q == exp_q and n_iso == exp_iso and n_dsc == 0

    # 2e. Full audit of saved pair_and_exclusion.npz (110 two-pin configs + N=2500 exclusion control)
    dp = np.load(DATA_DIR / "pair_and_exclusion.npz", allow_pickle=False)
    n_tp = len(dp["tp_d"])
    n_def_gs = int(np.sum(dp["tp_best_ndef"] > 0))
    n_iso_gs = int(np.sum(dp["tp_best_iso"] > 0))
    n_q_gs = int(np.sum(dp["tp_best_quartet"] > 0))
    min_iso_ex = float(np.nanmin(dp["tp_iso_excess_E"]))
    print(f"  Saved 110-config two-pin scan (d in [0.525, 3.0] a_0): defective GS = {n_def_gs}/{n_tp} "
          f"(all bound 5-7-5-7 quartets: {n_q_gs}/{n_def_gs}), isolated 5-7 GS = {n_iso_gs}/{n_tp}, "
          f"min excess energy of metastable [5,7]+[5,7] = +{min_iso_ex:.4f} eps_0")
    for idx in np.where(dp["tp_best_ndef"] > 0)[0]:
        print(f"    Defective GS pair: d={dp['tp_d'][idx]:.3f} a_0, th={dp['tp_th'][idx]:4.1f} deg, "
              f"dE={dp['tp_dE_best'][idx]:+.4f} eps_0, quartets={dp['tp_best_quartet'][idx]}, "
              f"iso_disl={dp['tp_best_iso'][idx]}, min_iso_excess=+{dp['tp_iso_excess_E'][idx]:.4f}")
    assert n_tp == 110 and n_def_gs >= 4 and n_def_gs == n_q_gs and n_iso_gs == 0 and min_iso_ex > 0.1
    assert np.all(dp["ex_u_b2"] <= dp["ex_u_b1"] + 1e-12), "VGS energy violation in pair_and_exclusion.npz"

    print("  Saved N=2500 pin-pair exclusion-radius control experiment (removing all pairs < r_excl):")
    rs_ex = dp["ex_rs"]
    rmax_ex = 0.35 * 50.0 * V0
    for cv in np.unique(dp["ex_c"]):
        iso_by_rx = {}
        for rx in np.unique(dp["ex_r_excl"]):
            m = (np.abs(dp["ex_c"] - cv) < 1e-9) & (np.abs(dp["ex_r_excl"] - rx) < 1e-6)
            M = int(np.sum(m))
            p2 = float(np.mean(dp["ex_n_pairs_lt2"][m]))
            p3 = float(np.mean(dp["ex_n_pairs_lt3"][m]))
            du = float(np.mean(dp["ex_u_b2"][m] - dp["ex_u_b1"][m])) * 1e4
            iso_m = float(np.mean(dp["ex_n_iso_disl"][m]))
            iso_se = float(np.std(dp["ex_n_iso_disl"][m], ddof=1)) / math.sqrt(M)
            et_m = float(np.nanmean([fit_corr_profile(rs_ex, row, r_max=rmax_ex)[0] for row in dp["ex_gt"][m]]))
            iso_by_rx[round(float(rx), 2)] = (iso_m, iso_se, et_m)
            print(f"    c={cv:.3f} r_excl={rx:.3f} (M={M:2d}): pairs<2={p2:4.1f}, pairs<3={p3:4.1f}, "
                  f"du={du:+6.2f}e-4, iso_disl={iso_m:5.2f}+-{iso_se:4.2f}, eta_T={et_m:.3f}")
        # Assert eliminating all pairs < 3.0 a_0 does NOT eliminate isolated dislocations
        assert iso_by_rx[3.0][0] > 0.5 * iso_by_rx[round(R_EXCL_HORN, 2)][0] or iso_by_rx[3.0][0] > 0.5

    # Spatial proximity of isolated dislocations to closest pin pairs (Horn r_excl=0.525)
    for cv in np.unique(dp["prox_c"]):
        m = np.abs(dp["prox_c"] - cv) < 1e-9
        print(f"  Dislocation-pin proximity (Horn, c={cv:.3f}, N_disl={int(np.sum(m))}): "
              f"median r1={np.median(dp['prox_r1'][m]):.2f}, median d12={np.median(dp['prox_d12'][m]):.2f} a_0, "
              f"frac(d12<2)={np.mean(dp['prox_d12'][m] < 2.0):.3f}, frac(d12<3)={np.mean(dp['prox_d12'][m] < 3.0):.3f}")


# =============================================================================
# STAGE 3: LIVE N=400 3-REGIME + EWALD CHECK & SAVED SHEAR/FLUID-PIN AUDITS
# =============================================================================
def stage3_live_and_robustness(c1):
    print("\n" + "=" * 84)
    print("STAGE 3: LIVE N=400 3-REGIME + EWALD CHECK, SHEAR MODULUS & FLUID-PIN AUDITS")
    print("=" * 84)
    nx, ny = 20, 20
    N = nx * ny
    Lx, Ly = float(nx), float(ny) * V0
    alpha_ew = 0.75
    kxs, kys, fks = make_ewald_kvecs(Lx, Ly, alpha_ew, 2.0 * alpha_ew * 3.8)

    live_out = {}
    for c_val, label, seed in [(0.004, "Solid", 120400), (0.025, "Hexatic glass", 122500), (0.085, "Amorphous glass", 128500)]:
        pins = generate_horn_pins(Lx, Ly, int(round(c_val * N)), seed)
        pos, pinned, _, _ = embed_pins_in_crystal(nx, ny, pins)
        pos, _, _, _ = lbfgs_sf(pos, pinned, Lx, Ly, RC_HORN, gtol=1e-5, maxiter=120)
        for k, (G, nst) in enumerate([(67.0, 350), (74.0, 450), (95.0, 300), (260.0, 200)]):
            langevin_sf(pos, pinned, Lx, Ly, RC_HORN, G * E_TO_GAMMA, nst, 0.04, 1.0, seed + 100 + k)
        pos, E0, _, _ = lbfgs_sf(pos, pinned, Lx, Ly, RC_HORN, gtol=1e-8, maxiter=350)
        _, psi6, f_def, n_disl, _, n_discl, _ = voronoi_defects_and_psi6(pos, Lx, Ly)
        P6sq = float(abs(np.mean(psi6)) ** 2)
        etaT, _, eta6, _ = compute_corr_eta_live(pos, psi6, Lx, Ly, r_min=3.0)

        ew_str = ""
        if abs(c_val - 0.025) < 1e-9:
            free_idx = np.where(~pinned)[0]
            pw = pos.copy()
            def fg_ew(x):
                pw[free_idx] = x.reshape(-1, 2)
                wrap_pbc(pw, Lx, Ly)
                E, F = ewald_energy_forces(pw, Lx, Ly, alpha_ew, 5.5, kxs, kys, fks)
                return E, -F[free_idx].ravel()
            res_ew = minimize(fg_ew, pw[free_idx].ravel(), method="L-BFGS-B", jac=True, options={"gtol": 1e-6, "maxiter": 60})
            pw[free_idx] = res_ew.x.reshape(-1, 2); wrap_pbc(pw, Lx, Ly)
            dx = pw[:, 0] - pos[:, 0]; dy = pw[:, 1] - pos[:, 1]
            dx -= Lx * np.round(dx / Lx); dy -= Ly * np.round(dy / Ly)
            rms_ew = math.sqrt(float(np.mean(dx * dx + dy * dy)))
            _, _, fdef_ew, _, _, _, _ = voronoi_defects_and_psi6(pw, Lx, Ly)
            ew_str = f" | Ewald rms={rms_ew:.5f} a_0, df_def={abs(fdef_ew-f_def):.4f}"
            assert rms_ew < 2e-3 and abs(fdef_ew - f_def) < 1e-9

        print(f"  Live N=400 c={c_val:.3f} ({label:15s}): f_def={f_def:.4f}, disl={n_disl:2d}, discl={n_discl:2d}, "
              f"eta_T={etaT:.3f}, eta_6={eta6:.3f}, |Psi6|^2={P6sq:.3f}{ew_str}")
        live_out[c_val] = (etaT, eta6, P6sq)

    assert live_out[0.004][0] < 1.0 / 3.0 and live_out[0.004][1] < 0.05
    assert live_out[0.025][0] > 1.0 / 3.0 and live_out[0.025][1] < 0.25 and live_out[0.025][2] > 0.65
    assert live_out[0.085][0] > 1.0 / 3.0 and live_out[0.085][1] > 0.25

    # Saved multi-realization T=0 static mechanical shear modulus audit (N=400, M=12 per c)
    ds = np.load(DATA_DIR / "shear_modulus_N400.npz", allow_pickle=False)
    print("  Saved T=0 static mechanical shear modulus (N=400, VGS, M=12 per c):")
    for cv in np.unique(ds["c"]):
        m = np.abs(ds["c"] - cv) < 1e-9
        vals = ds["mu_ratio"][m]
        mu_m, mu_se = float(np.mean(vals)), float(np.std(vals, ddof=1)) / math.sqrt(len(vals))
        print(f"    c={cv:.3f} (M={len(vals):2d}): mu_mech/mu_sf = {mu_m:.4f} +- {mu_se:.4f}")
        assert mu_m > 0.50

    # Saved equilibrated Gamma=40 dipolar-fluid pin robustness check (N=1024, M=10 per c)
    df = np.load(DATA_DIR / "fluid_pins_N1024.npz", allow_pickle=False)
    dh = np.load(DATA_DIR / "fss_t0_N1024.npz", allow_pickle=False)
    rmax_1024 = 0.35 * float(dh["Ly"])
    print("  Saved Horn hard-disk vs Gamma=40 dipolar-fluid pins robustness (N=1024):")
    for cv in np.unique(df["c"]):
        mf = np.abs(df["c"] - cv) < 1e-12
        mh = np.abs(dh["c"] - cv) < 1e-12
        et_f = float(np.nanmean([fit_corr_profile(df["rs"], row, r_max=rmax_1024)[0] for row in df["gt"][mf]]))
        e6_f = float(np.nanmean([fit_corr_profile(df["rs"], row, r_max=rmax_1024)[0] for row in df["g6"][mf]]))
        et_h = float(np.nanmean([fit_corr_profile(dh["rs"], row, r_max=rmax_1024)[0] for row in dh["gt"][mh]]))
        e6_h = float(np.nanmean([fit_corr_profile(dh["rs"], row, r_max=rmax_1024)[0] for row in dh["g6"][mh]]))
        print(f"    c={cv:.3f}: Horn(M={int(np.sum(mh))}) eta_T={et_h:.3f}, eta_6={e6_h:.3f} | "
              f"Fluid(M={int(np.sum(mf))}) eta_T={et_f:.3f}, eta_6={e6_f:.3f}")


# =============================================================================
# STAGE 4: FIVE-SIZE FSS (N=400..10000), TABLES 1-2 & OBSERVATION-WINDOW AUDIT
# =============================================================================
def stage4_five_size_fss():
    print("\n" + "=" * 84)
    print("STAGE 4: FIVE-SIZE T->0 FSS (N=400..10000), TABLES 1-2 & WINDOW-SCALING AUDIT")
    print("=" * 84)
    sizes = [400, 1024, 2500, 4900, 10000]
    total_runs = 0

    # Verify VGS energy certification (u_best <= u_b1) and clean c=0 zero defects across ALL archives
    for N in sizes:
        d = np.load(DATA_DIR / f"fss_t0_N{N}.npz", allow_pickle=False)
        total_runs += len(d["c"])
        assert np.all(d["u_best"] <= d["u_b1"] + 1e-12), f"VGS energy violation at N={N}"
        mc0 = d["c"] == 0.0
        if np.any(mc0):
            assert float(np.max(d["f_def"][mc0])) == 0.0, f"Clean c=0 defect at N={N}"
    print(f"  Verified VGS energy certification (u_best <= u_b1) on all {total_runs} realizations across N={sizes} (0 clean defects).")

    # Exact 2D periodic harmonic Green's function turnover check (explaining 0.35*Ly vs 0.48*Ly)
    Lx49, Ly49 = 70.0, 70.0 * V0
    kx = 2.0 * math.pi * np.arange(-35, 36) / Lx49
    ky = 2.0 * math.pi * np.arange(-35, 36) / Ly49
    KX, KY = np.meshgrid(kx, ky, indexing="ij")
    K2 = KX * KX + KY * KY
    mk = (K2 > 0) & (K2 <= math.pi ** 2)
    K2m = K2[mk]
    km = np.sqrt(K2m)
    rs_g = np.arange(3, 29, dtype=np.float64)
    vals_g = np.array([float(np.sum((1.0 - j0(km * r)) / K2m)) for r in rs_g])
    norm = (1.0 / 3.0) / ((vals_g[3] - vals_g[0]) / math.log(2.0))
    G_pbc = np.exp(-norm * vals_g)
    eta_35 = -float(np.polyfit(np.log(rs_g[rs_g <= 21]), np.log(G_pbc[rs_g <= 21]), 1)[0])
    eta_46 = -float(np.polyfit(np.log(rs_g), np.log(G_pbc), 1)[0])
    print(f"  Exact PBC harmonic turnover (70x60.62 box, true eta=0.333): apparent eta(0.35 Ly)={eta_35:.3f}, eta(0.46 Ly)={eta_46:.3f}")
    assert eta_35 > eta_46 and eta_46 < 0.295

    # Primary Table 1: PBC-safe (R_max = 0.35 min(Lx,Ly)) typical (realization-averaged) eta_T/eta_6
    print("\n  TABLE 1A (Primary: PBC-safe R_max = 0.35*L_min, typical realization-averaged eta, B=2000 bootstrap):")
    res_prim = []
    for N in sizes:
        r = bootstrap_fss_size(DATA_DIR / f"fss_t0_N{N}.npz", rfrac=0.35, typical=True, n_boot=2000, seed=2026)
        res_prim.append(r)
        M_range = f"{min(r['Ms'][1:] if r['cs'][0]==0 else r['Ms'])}-{max(r['Ms'])}" if len(set(r['Ms'][1:] if r['cs'][0]==0 else r['Ms'])) > 1 else f"{r['Ms'][-1]}"
        print(f"    N={r['N']:5d} L={r['L_eff']:5.2f} R={r['R_max']:4.1f} M={M_range:>5s} | "
              f"c*(1/3)={100*r['c13']:.2f}+-{100*r['c13_se']:.2f}% [{100*r['c13_p16']:.2f},{100*r['c13_p84']:.2f}] | "
              f"c*(40/121)={100*r['c40']:.2f}% | c*(1/6)={100*r['c16']:.2f}+-{100*r['c16_se']:.2f}% | "
              f"c_hex={100*r['chx']:.2f}+-{100*r['chx_se']:.2f}% | ratio={r['chx']/r['c13']:.2f}")

    # Sensitivity check Table 1B: Full-window (R_max = 0.48*L_min) ensemble-averaged G_T(r)
    print("\n  TABLE 1B (Sensitivity: Full-window R_max = 0.48*L_min, ensemble-averaged G_T/g_6, B=2000 bootstrap):")
    for N in sizes:
        r = bootstrap_fss_size(DATA_DIR / f"fss_t0_N{N}.npz", rfrac=0.48, typical=False, n_boot=2000, seed=2026)
        print(f"    N={r['N']:5d} L={r['L_eff']:5.2f} R={r['R_max']:4.1f} | "
              f"c*(1/3)={100*r['c13']:.2f}+-{100*r['c13_se']:.2f}% | c*(1/6)={100*r['c16']:.2f}+-{100*r['c16_se']:.2f}% | "
              f"c_hex={100*r['chx']:.2f}+-{100*r['chx_se']:.2f}% | ratio={r['chx']/r['c13']:.2f}")

    # Assert key FSS trends: strong drop N=400->2500, near-plateau across N=2500..10000, wide hexatic window >= 3x
    assert res_prim[0]["c13"] > res_prim[1]["c13"] > res_prim[2]["c13"]
    assert all(r["chx"] / r["c13"] > 3.0 for r in res_prim)
    assert 0.007 < res_prim[4]["c13"] < 0.012
    assert 0.042 < res_prim[4]["chx"] < 0.052

    # Fixed-box observation-window scaling inside N=10000 (bulk windows R_max = 8..40 a_0)
    print("\n  Fixed-box observation-window scaling inside N=10000 (L_eff=93.06 a_0, Ly/2=43.30 a_0):")
    d10 = np.load(DATA_DIR / "fss_t0_N10000.npz", allow_pickle=False)
    rs10, cs10 = d10["rs"], np.unique(d10["c"])
    win_c13, win_c16, win_chx = [], [], []
    for rmax in [8.0, 11.0, 15.0, 20.0, 26.0, 32.0, 40.0]:
        eT = [float(np.nanmean([fit_corr_profile(rs10, row, r_max=rmax)[0] for row in d10["gt"][np.abs(d10["c"] - cv) < 1e-12]])) for cv in cs10]
        e6 = [float(np.nanmean([fit_corr_profile(rs10, row, r_max=rmax)[0] for row in d10["g6"][np.abs(d10["c"] - cv) < 1e-12]])) for cv in cs10]
        c13_w = linear_crossing(cs10, eT, 1.0 / 3.0)
        c16_w = linear_crossing(cs10, eT, 1.0 / 6.0)
        chx_w = linear_crossing(cs10, e6, 0.25)
        win_c13.append(c13_w); win_c16.append(c16_w); win_chx.append(chx_w)
        print(f"    R_max={rmax:4.1f} a_0: c*(1/3)={100*c13_w:.2f}%, c*(1/6)={100*c16_w:.2f}%, c_hex={100*chx_w:.2f}%")
    assert win_c13[0] > win_c13[4] and all(win_c16[k] > win_c16[k + 1] for k in range(len(win_c16) - 1))
    assert max(win_chx) - min(win_chx) < 0.002

    # Print Table 2 for N=4900 and N=10000
    for N in [4900, 10000]:
        d = np.load(DATA_DIR / f"fss_t0_N{N}.npz", allow_pickle=False)
        A = float(d["Lx"]) * float(d["Ly"])
        rs, cs = d["rs"], np.unique(d["c"])
        rmax_s = 0.35 * min(float(d["Lx"]), float(d["Ly"]))
        print(f"\n  TABLE 2 (N={N}, L_eff={math.sqrt(A):.2f} a_0, PBC-safe R_max={rmax_s:.1f} a_0):")
        for cv in cs:
            m = np.abs(d["c"] - cv) < 1e-12
            M = int(np.sum(m))
            du = float(np.mean(d["u_best"][m] - d["u_b1"][m])) * 1e4
            fdef = float(np.mean(d["f_def"][m]))
            disl = float(np.mean(d["n_iso_disl"][m]))
            discl = float(np.mean(d["n_free_discl"][m]))
            ldisl = math.sqrt(A / disl) if disl > 0 else float("inf")
            p6 = float(np.mean(d["psi6_sq"][m]))
            et = float(np.nanmean([fit_corr_profile(rs, row, r_max=rmax_s)[0] for row in d["gt"][m]]))
            e6 = float(np.nanmean([fit_corr_profile(rs, row, r_max=rmax_s)[0] for row in d["g6"][m]]))
            _, xiT, _ = fit_corr_profile(rs, np.mean(d["gt"][m], axis=0), r_max=rmax_s)
            _, xi6, chir = fit_corr_profile(rs, np.mean(d["g6"][m], axis=0), r_max=rmax_s)
            xi6_str = ">999" if xi6 > 999 else f"{xi6:5.1f}"
            ld_str = "inf" if not math.isfinite(ldisl) else f"{ldisl:5.1f}"
            print(f"    c={cv:.4f} (M={M:2d}): du={du:+6.2f}e-4 fdef={fdef:.4f} disl={disl:6.2f} l_d={ld_str:>5s} "
                  f"discl={discl:5.2f} | etaT={et:.3f} xiT={min(xiT,999):5.1f} |P6|^2={p6:.4f} eta6={e6:.3f} xi6={xi6_str:>5s} chi_r={chir:.2f}")


# =============================================================================
# STAGE 5: FINITE-TEMPERATURE (c, Gamma^{-1}) PHASE DIAGRAM AUDIT (TABLE 3)
# =============================================================================
def stage5_finite_T_audit():
    print("\n" + "=" * 84)
    print("STAGE 5: FINITE-TEMPERATURE (c, Gamma^{-1}) PHASE DIAGRAM AUDIT (TABLE 3, N=2500)")
    print("=" * 84)
    d = np.load(DATA_DIR / "finite_T_N2500.npz", allow_pickle=False)
    rs = d["rs"]
    invG = d["inv_gammas"]
    cs = np.unique(d["c"])
    rmax_s = 0.35 * min(float(d["Lx"]), float(d["Ly"]))

    rng = np.random.default_rng(202605)
    n_boot = 2000
    Tm_vals, Ti_vals = [], []
    print(f"  N={int(d['N'])} (L_eff={math.sqrt(float(d['Lx'])*float(d['Ly'])):.2f} a_0, PBC-safe R_max={rmax_s:.1f} a_0, B={n_boot} bootstrap):")
    for cv in cs:
        m = np.abs(d["c"] - cv) < 1e-12
        M = int(np.sum(m))
        gt_m = d["gt"][m]  # (M, nG, n_shells)
        g6_m = d["g6"][m]
        nG = gt_m.shape[1]

        per_eT = np.array([[fit_corr_profile(rs, gt_m[i, ig], r_max=rmax_s)[0] for ig in range(nG)] for i in range(M)])
        per_e6 = np.array([[fit_corr_profile(rs, g6_m[i, ig], r_max=rmax_s)[0] for ig in range(nG)] for i in range(M)])
        eT_mean = np.nanmean(per_eT, axis=0)
        e6_mean = np.nanmean(per_e6, axis=0)

        def get_T_cross(etas, thresh):
            if etas[0] >= thresh:
                return 0.0
            return linear_crossing(invG, etas, thresh)

        Tm = get_T_cross(eT_mean, 1.0 / 3.0)
        Ti = get_T_cross(e6_mean, 0.25)

        bTm = np.empty(n_boot)
        bTi = np.empty(n_boot)
        for b in range(n_boot):
            idx = rng.integers(0, M, size=M)
            bTm[b] = get_T_cross(np.nanmean(per_eT[idx], axis=0), 1.0 / 3.0)
            bTi[b] = get_T_cross(np.nanmean(per_e6[idx], axis=0), 0.25)
        Tm_se = float(np.nanstd(bTm, ddof=1))
        Ti_se = float(np.nanstd(bTi, ddof=1))

        Gm_str = "inf" if Tm == 0.0 else (f"{1.0/Tm:5.1f}" if math.isfinite(Tm) else "nan")
        Gi_str = "inf" if Ti == 0.0 else (f"{1.0/Ti:5.1f}" if math.isfinite(Ti) else "nan")
        print(f"    c={cv:.3f} (M={M}): Tm=1/Gm={Tm:.5f}+-{Tm_se:.5f} (Gm={Gm_str:>5s}) | "
              f"Ti=1/Gi={Ti:.5f}+-{Ti_se:.5f} (Gi={Gi_str:>5s}) | etaT(0)={eT_mean[0]:.3f}, eta6(0)={e6_mean[0]:.3f}")
        Tm_vals.append((cv, Tm, Ti, eT_mean[0], e6_mean[0]))

    # Assert physical phase topology:
    # Clean c=0 (shifted-force r_c=10 a_WS) melts in two steps at Gamma_m ~ 66.8, Gamma_i ~ 64.4
    # (consistent with Horn et al. PRE 2013 r_c=10 a_WS MC Gamma_m ~ 68.5, Gamma_i ~ 67.6);
    # Tm drops to 0 above c*; Ti stays finite across the hexatic-glass window (c=0.013..0.025) and hits 0 at c=0.056.
    c0_row = Tm_vals[0]
    assert 63.0 < 1.0 / c0_row[1] < 71.0, f"Unexpected clean Gamma_m={1.0/c0_row[1]}"
    assert 61.0 < 1.0 / c0_row[2] < 68.0, f"Unexpected clean Gamma_i={1.0/c0_row[2]}"
    assert c0_row[1] < c0_row[2]  # solid melts before hexatic (two-step melting!)
    row_013 = [r for r in Tm_vals if abs(r[0] - 0.013) < 1e-9][0]
    row_018 = [r for r in Tm_vals if abs(r[0] - 0.018) < 1e-9][0]
    row_025 = [r for r in Tm_vals if abs(r[0] - 0.025) < 1e-9][0]
    row_056 = [r for r in Tm_vals if abs(r[0] - 0.056) < 1e-9][0]
    assert row_013[1] == 0.0 and row_013[2] > 0.013
    assert row_018[1] == 0.0 and row_018[2] > 0.013
    assert row_025[1] == 0.0 and row_025[2] > 0.013
    assert row_056[1] == 0.0 and row_056[2] == 0.0


if __name__ == "__main__":
    assert "numba" not in sys.modules, "verify.py must not import numba"
    t_start = time.time()
    c1 = stage1_exact_lattice()
    stage2_microscopic_and_point3(c1)
    stage3_live_and_robustness(c1)
    stage4_five_size_fss()
    stage5_finite_T_audit()
    assert "numba" not in sys.modules, "verify.py must not import numba"
    elapsed = time.time() - t_start
    print("\n" + "=" * 84)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (exit 0) in {elapsed:.2f} s! (numba absent)")
    print("=" * 84)
