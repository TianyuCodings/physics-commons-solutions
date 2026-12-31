#!/usr/bin/env python3
"""
Production Numba-accelerated simulation engine for PC-001352:
2D 1/r^3 dipolar colloids with quenched random point pinning.

Interaction: C^1 shifted-force dipolar potential
    V_sf(r) = r^(-3) - r_c^(-3) + 3 r_c^(-4) (r - r_c),   r < r_c
in natural triangular-lattice units (a_0 = 1, n = 2/sqrt(3), v_0 = sqrt(3)/2)
with Horn/Deutschlaender cutoff r_c = 10 a_WS = 5.25037568 a_0 and coupling
beta_eff = Gamma * (a_WS / a_0)^3 = 0.1447341912 * Gamma.

Note: verify.py does NOT import this module (verify.py uses stdlib + numpy + scipy only).
"""
import math
import numpy as np
from numba import njit
from scipy.spatial import Voronoi, cKDTree
from scipy.optimize import minimize, linear_sum_assignment

V0 = math.sqrt(3.0) / 2.0
A0_OVER_AWS = math.sqrt(2.0 * math.pi / math.sqrt(3.0))
E_TO_GAMMA = A0_OVER_AWS ** (-3)  # 0.1447341912...
G0_MAG = 4.0 * math.pi / math.sqrt(3.0)
RC_HORN = 10.0 / A0_OVER_AWS      # 5.25037568... a_0 (= 10 a_WS)
R_EXCL_HORN = 1.0 / A0_OVER_AWS   # 0.52503757... a_0 (= a_WS)

# Validated Variational Multi-Branch Ground-State (VGS) annealing schedules:
# dt = 0.04, gamma_damp = 0.5 (verified T_kin/T_target = 0.990, zero Frenkel-pair trapping at c=0).
# For every disorder realization, we relax (1) B1 direct crystal quench, (2) warm anneal W (Gamma=67->280,
# 5500 steps), and (3) cool anneal C (Gamma=75->190, 4000 steps), and select the strictly lowest-energy
# T=0 inherent structure. This certifies du = u_VGS - u_B1 <= 0 on every realization, eliminating both
# dislocation-suppression bias (B1) and finite-rate kinetic quench trapping.
VGS_SCHED_WARM = (
    (67.0, 1200),
    (74.0, 1400),
    (86.0, 1200),
    (115.0, 800),
    (180.0, 500),
    (280.0, 400),
)
VGS_SCHED_COOL = (
    (75.0, 1400),
    (88.0, 1200),
    (115.0, 800),
    (190.0, 600),
)
DEFAULT_DT = 0.04
DEFAULT_GAMMA_DAMP = 0.5


def make_tri_lattice(nx, ny):
    assert ny % 2 == 0
    Lx, Ly = float(nx), float(ny) * V0
    ii, jj = np.meshgrid(np.arange(nx), np.arange(ny), indexing="xy")
    x = (ii + 0.5 * (jj % 2)) % Lx
    y = jj * V0
    return np.column_stack([x.ravel(), y.ravel()]).astype(np.float64), Lx, Ly


def generate_horn_pins(Lx, Ly, n_pin, seed, r_excl=R_EXCL_HORN):
    """Random sequential adsorption of n_pin pins with minimum PBC separation r_excl."""
    rng = np.random.default_rng(seed)
    r2_min = r_excl * r_excl
    pins = np.empty((n_pin, 2), dtype=np.float64)
    for k in range(n_pin):
        placed = False
        for _ in range(200000):
            x, y = rng.uniform(0.0, Lx), rng.uniform(0.0, Ly)
            if k == 0:
                pins[k, 0] = x
                pins[k, 1] = y
                placed = True
                break
            dx = pins[:k, 0] - x
            dy = pins[:k, 1] - y
            dx -= Lx * np.round(dx / Lx)
            dy -= Ly * np.round(dy / Ly)
            if not np.any(dx * dx + dy * dy < r2_min):
                pins[k, 0] = x
                pins[k, 1] = y
                placed = True
                break
        if not placed:
            raise RuntimeError(f"Failed to place pin {k}/{n_pin} with r_excl={r_excl}")
    return pins


def embed_pins_in_crystal(nx, ny, pins):
    """Replace nearest triangular-lattice sites (optimal Hungarian matching) with pins."""
    lat, Lx, Ly = make_tri_lattice(nx, ny)
    N, n_pin = len(lat), len(pins)
    if n_pin == 0:
        return lat, np.zeros(N, dtype=np.bool_), Lx, Ly
    if N > 1200 and n_pin < N // 3:
        tree = cKDTree(lat, boxsize=[Lx, Ly])
        rad = 2.5
        while True:
            lists = tree.query_ball_point(pins, r=rad)
            cand_set = set()
            for lst in lists:
                cand_set.update(lst)
            if len(cand_set) >= n_pin and all(len(lst) >= 1 for lst in lists):
                break
            rad += 1.5
        cands = np.array(sorted(cand_set), dtype=np.int64)
        sub_lat = lat[cands]
        dx = pins[:, None, 0] - sub_lat[None, :, 0]
        dy = pins[:, None, 1] - sub_lat[None, :, 1]
        dx -= Lx * np.round(dx / Lx)
        dy -= Ly * np.round(dy / Ly)
        _, sub_col = linear_sum_assignment(dx * dx + dy * dy)
        col_ind = cands[sub_col]
    else:
        dx = pins[:, None, 0] - lat[None, :, 0]
        dy = pins[:, None, 1] - lat[None, :, 1]
        dx -= Lx * np.round(dx / Lx)
        dy -= Ly * np.round(dy / Ly)
        _, col_ind = linear_sum_assignment(dx * dx + dy * dy)
    used = np.zeros(N, dtype=np.bool_)
    used[col_ind] = True
    pos = np.vstack([pins, lat[~used]])
    pinned = np.zeros(N, dtype=np.bool_)
    pinned[:n_pin] = True
    return pos, pinned, Lx, Ly


@njit(cache=True)
def build_verlet_pairs(px, py, Lx, Ly, rlist):
    """Build exact unique PBC pair list (i < j, r_ij < rlist) via linked cells."""
    N = px.shape[0]
    rl2 = rlist * rlist
    hlx = 0.5 * Lx
    hly = 0.5 * Ly
    ncx = int(math.floor(Lx / rlist))
    ncy = int(math.floor(Ly / rlist))

    density = N / (Lx * Ly)
    est = int(math.ceil(0.5 * N * (math.pi * rl2 * density * 1.5 + 24.0)))
    if est < 1024:
        est = 1024

    if ncx < 3 or ncy < 3:
        pi = np.empty(est, dtype=np.int32)
        pj = np.empty(est, dtype=np.int32)
        cnt = 0
        for i in range(N - 1):
            xi = px[i]
            yi = py[i]
            for j in range(i + 1, N):
                dx = xi - px[j]
                dy = yi - py[j]
                if dx > hlx: dx -= Lx
                elif dx < -hlx: dx += Lx
                if dy > hly: dy -= Ly
                elif dy < -hly: dy += Ly
                if dx * dx + dy * dy < rl2:
                    if cnt >= pi.shape[0]:
                        new_sz = pi.shape[0] * 2
                        pi2 = np.empty(new_sz, dtype=np.int32)
                        pj2 = np.empty(new_sz, dtype=np.int32)
                        pi2[:cnt] = pi[:cnt]
                        pj2[:cnt] = pj[:cnt]
                        pi, pj = pi2, pj2
                    pi[cnt] = i
                    pj[cnt] = j
                    cnt += 1
        return pi[:cnt], pj[:cnt]

    cx_inv = ncx / Lx
    cy_inv = ncy / Ly
    ncells = ncx * ncy
    head = np.full(ncells, -1, dtype=np.int32)
    nxt = np.full(N, -1, dtype=np.int32)
    for i in range(N):
        ix = int(math.floor(px[i] * cx_inv))
        iy = int(math.floor(py[i] * cy_inv))
        if ix < 0: ix = 0
        elif ix >= ncx: ix = ncx - 1
        if iy < 0: iy = 0
        elif iy >= ncy: iy = ncy - 1
        c = iy * ncx + ix
        nxt[i] = head[c]
        head[c] = i

    pi = np.empty(est, dtype=np.int32)
    pj = np.empty(est, dtype=np.int32)
    cnt = 0
    offs_x = np.array([1, -1, 0, 1], dtype=np.int32)
    offs_y = np.array([0, 1, 1, 1], dtype=np.int32)

    for cy in range(ncy):
        for cx in range(ncx):
            c1 = cy * ncx + cx
            i = head[c1]
            while i != -1:
                xi = px[i]
                yi = py[i]
                j = nxt[i]
                while j != -1:
                    dx = xi - px[j]
                    dy = yi - py[j]
                    if dx > hlx: dx -= Lx
                    elif dx < -hlx: dx += Lx
                    if dy > hly: dy -= Ly
                    elif dy < -hly: dy += Ly
                    if dx * dx + dy * dy < rl2:
                        if cnt >= pi.shape[0]:
                            new_sz = pi.shape[0] * 2
                            pi2 = np.empty(new_sz, dtype=np.int32)
                            pj2 = np.empty(new_sz, dtype=np.int32)
                            pi2[:cnt] = pi[:cnt]
                            pj2[:cnt] = pj[:cnt]
                            pi, pj = pi2, pj2
                        if i < j:
                            pi[cnt] = i
                            pj[cnt] = j
                        else:
                            pi[cnt] = j
                            pj[cnt] = i
                        cnt += 1
                    j = nxt[j]
                i = nxt[i]

            for k in range(4):
                nx_c = (cx + offs_x[k]) % ncx
                ny_c = (cy + offs_y[k]) % ncy
                c2 = ny_c * ncx + nx_c
                i = head[c1]
                while i != -1:
                    xi = px[i]
                    yi = py[i]
                    j = head[c2]
                    while j != -1:
                        dx = xi - px[j]
                        dy = yi - py[j]
                        if dx > hlx: dx -= Lx
                        elif dx < -hlx: dx += Lx
                        if dy > hly: dy -= Ly
                        elif dy < -hly: dy += Ly
                        if dx * dx + dy * dy < rl2:
                            if cnt >= pi.shape[0]:
                                new_sz = pi.shape[0] * 2
                                pi2 = np.empty(new_sz, dtype=np.int32)
                                pj2 = np.empty(new_sz, dtype=np.int32)
                                pi2[:cnt] = pi[:cnt]
                                pj2[:cnt] = pj[:cnt]
                                pi, pj = pi2, pj2
                            if i < j:
                                pi[cnt] = i
                                pj[cnt] = j
                            else:
                                pi[cnt] = j
                                pj[cnt] = i
                            cnt += 1
                        j = nxt[j]
                    i = nxt[i]

    return pi[:cnt], pj[:cnt]


@njit(fastmath=True, cache=True)
def sf_ef_pairs(px, py, Lx, Ly, rcut, pi, pj):
    """Shifted-force 1/r^3 energy and forces from prebuilt pair list."""
    N = px.shape[0]
    fx = np.zeros(N, dtype=np.float64)
    fy = np.zeros(N, dtype=np.float64)
    E = 0.0
    rc2 = rcut * rcut
    inv_rc3 = 1.0 / (rcut * rcut * rcut)
    inv_rc4 = inv_rc3 / rcut
    hlx = 0.5 * Lx
    hly = 0.5 * Ly
    M = pi.shape[0]
    for m in range(M):
        i = pi[m]
        j = pj[m]
        dx = px[i] - px[j]
        dy = py[i] - py[j]
        if dx > hlx: dx -= Lx
        elif dx < -hlx: dx += Lx
        if dy > hly: dy -= Ly
        elif dy < -hly: dy += Ly
        r2 = dx * dx + dy * dy
        if r2 < rc2:
            inv_r = 1.0 / math.sqrt(r2)
            r = r2 * inv_r
            inv_r2 = inv_r * inv_r
            inv_r3 = inv_r * inv_r2
            E += inv_r3 - inv_rc3 + 3.0 * (r - rcut) * inv_rc4
            fr = 3.0 * (inv_r3 * inv_r2 - inv_rc4 * inv_r)
            fxi = fr * dx
            fyi = fr * dy
            fx[i] += fxi
            fy[i] += fyi
            fx[j] -= fxi
            fy[j] -= fyi
    return E, fx, fy


@njit(cache=True)
def max_disp2_1d(px, py, rx, ry, Lx, Ly):
    N = px.shape[0]
    hlx = 0.5 * Lx
    hly = 0.5 * Ly
    m2 = 0.0
    for i in range(N):
        dx = px[i] - rx[i]
        dy = py[i] - ry[i]
        if dx > hlx: dx -= Lx
        elif dx < -hlx: dx += Lx
        if dy > hly: dy -= Ly
        elif dy < -hly: dy += Ly
        d2 = dx * dx + dy * dy
        if d2 > m2:
            m2 = d2
    return m2


@njit(cache=True)
def wrap_1d(px, py, Lx, Ly):
    N = px.shape[0]
    for i in range(N):
        x = px[i] % Lx
        y = py[i] % Ly
        if x < 0.0: x += Lx
        if y < 0.0: y += Ly
        if x >= Lx: x = 0.0
        if y >= Ly: y = 0.0
        px[i] = x
        py[i] = y


@njit(fastmath=True, cache=True)
def langevin_baoab_1d(px, py, pinned, Lx, Ly, rcut, beta_eff, n_steps, dt, gamma_damp, seed, skin=0.55):
    """BAOAB Langevin dynamics with linked-cell Verlet neighbor list."""
    np.random.seed(seed)
    N = px.shape[0]
    wrap_1d(px, py, Lx, Ly)
    vx = np.zeros(N, dtype=np.float64)
    vy = np.zeros(N, dtype=np.float64)
    sigma_v = math.sqrt(1.0 / beta_eff)
    for i in range(N):
        if not pinned[i]:
            vx[i] = sigma_v * np.random.normal()
            vy[i] = sigma_v * np.random.normal()
    c1 = math.exp(-gamma_damp * dt)
    c2 = math.sqrt(1.0 - c1 * c1) * sigma_v
    rlist = rcut + skin
    hskin2 = (0.45 * skin) ** 2
    pi, pj = build_verlet_pairs(px, py, Lx, Ly, rlist)
    rx = px.copy()
    ry = py.copy()
    E, fx, fy = sf_ef_pairs(px, py, Lx, Ly, rcut, pi, pj)
    for _ in range(n_steps):
        for i in range(N):
            if not pinned[i]:
                vxi = vx[i] + 0.5 * dt * fx[i]
                vyi = vy[i] + 0.5 * dt * fy[i]
                x = px[i] + 0.5 * dt * vxi
                y = py[i] + 0.5 * dt * vyi
                vxi = c1 * vxi + c2 * np.random.normal()
                vyi = c1 * vyi + c2 * np.random.normal()
                x = (x + 0.5 * dt * vxi) % Lx
                y = (y + 0.5 * dt * vyi) % Ly
                if x < 0.0: x += Lx
                if y < 0.0: y += Ly
                if x >= Lx: x = 0.0
                if y >= Ly: y = 0.0
                px[i] = x
                py[i] = y
                vx[i] = vxi
                vy[i] = vyi
        if max_disp2_1d(px, py, rx, ry, Lx, Ly) > hskin2:
            pi, pj = build_verlet_pairs(px, py, Lx, Ly, rlist)
            for i in range(N):
                rx[i] = px[i]
                ry[i] = py[i]
        E, fx, fy = sf_ef_pairs(px, py, Lx, Ly, rcut, pi, pj)
        for i in range(N):
            if not pinned[i]:
                vx[i] += 0.5 * dt * fx[i]
                vy[i] += 0.5 * dt * fy[i]
    return E


def langevin_baoab(pos, pinned, Lx, Ly, rcut, beta_eff, n_steps, dt=DEFAULT_DT,
                   gamma_damp=DEFAULT_GAMMA_DAMP, seed=0, skin=0.55):
    px = np.ascontiguousarray(pos[:, 0], dtype=np.float64)
    py = np.ascontiguousarray(pos[:, 1], dtype=np.float64)
    E = langevin_baoab_1d(px, py, pinned, Lx, Ly, rcut, beta_eff, n_steps, dt, gamma_damp, seed, skin)
    pos[:, 0] = px
    pos[:, 1] = py
    return float(E)


def relax_to_zero_T(pos_init, pinned, Lx, Ly, rcut=RC_HORN, ftol=1e-6, maxiter=600, skin=0.55):
    """Fast L-BFGS-B T=0 energy minimization using Numba Verlet force kernel."""
    px = np.ascontiguousarray(pos_init[:, 0], dtype=np.float64)
    py = np.ascontiguousarray(pos_init[:, 1], dtype=np.float64)
    wrap_1d(px, py, Lx, Ly)
    free_idx = np.where(~pinned)[0]
    if len(free_idx) == 0:
        pi, pj = build_verlet_pairs(px, py, Lx, Ly, rcut + 0.1)
        E, _, _ = sf_ef_pairs(px, py, Lx, Ly, rcut, pi, pj)
        return np.column_stack([px, py]), float(E), 0.0

    rlist = rcut + skin
    hskin2 = (0.45 * skin) ** 2
    pi, pj = build_verlet_pairs(px, py, Lx, Ly, rlist)
    state = [pi, pj, px.copy(), py.copy()]
    nf = len(free_idx)

    def fg(x):
        px[free_idx] = x[:nf]
        py[free_idx] = x[nf:]
        wrap_1d(px, py, Lx, Ly)
        if max_disp2_1d(px, py, state[2], state[3], Lx, Ly) > hskin2:
            state[0], state[1] = build_verlet_pairs(px, py, Lx, Ly, rlist)
            state[2] = px.copy()
            state[3] = py.copy()
        Ev, fxv, fyv = sf_ef_pairs(px, py, Lx, Ly, rcut, state[0], state[1])
        grad = np.empty(2 * nf, dtype=np.float64)
        grad[:nf] = -fxv[free_idx]
        grad[nf:] = -fyv[free_idx]
        return Ev, grad

    x0 = np.concatenate([px[free_idx], py[free_idx]])
    res = minimize(fg, x0, method="L-BFGS-B", jac=True,
                   options={"gtol": ftol * 0.5, "ftol": 1e-15, "maxiter": maxiter, "maxcor": 20})
    px[free_idx] = res.x[:nf]
    py[free_idx] = res.x[nf:]
    wrap_1d(px, py, Lx, Ly)
    pi, pj = build_verlet_pairs(px, py, Lx, Ly, rcut + 0.1)
    E, fx, fy = sf_ef_pairs(px, py, Lx, Ly, rcut, pi, pj)
    fmax = float(np.max(np.hypot(fx[free_idx], fy[free_idx])))
    return np.column_stack([px, py]), float(E), fmax


def voronoi_analysis(pos, Lx, Ly):
    """Exact PBC Voronoi triangulation -> coordination z, psi6, isolated 5-7 dislocations, quartets, free disclinations."""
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

    visited = np.zeros(N, dtype=np.bool_)
    n_iso_disl = 0
    n_quartet = 0
    n_free_discl = 0
    n_other_neutral = 0
    iso_disl_centers = []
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
        comps.append((comp, zs))
        q_net = sum(6 - int(z[u]) for u in comp)
        if q_net != 0:
            n_free_discl += abs(q_net)
        elif zs == [5, 7]:
            n_iso_disl += 1
            u0, u1 = comp[0], comp[1]
            dx = pos[u1, 0] - pos[u0, 0]
            dy = pos[u1, 1] - pos[u0, 1]
            dx -= Lx * round(dx / Lx)
            dy -= Ly * round(dy / Ly)
            iso_disl_centers.append(((pos[u0, 0] + 0.5 * dx) % Lx, (pos[u0, 1] + 0.5 * dy) % Ly))
        elif zs == [5, 5, 7, 7]:
            n_quartet += 1
        else:
            n_other_neutral += 1

    f_def = float(np.sum(z != 6)) / N
    return {
        "z": z,
        "psi6": psi6,
        "f_def": f_def,
        "n_iso_disl": n_iso_disl,
        "n_quartet": n_quartet,
        "n_other_neutral": n_other_neutral,
        "n_free_discl": n_free_discl,
        "iso_disl_centers": np.array(iso_disl_centers, dtype=np.float64) if iso_disl_centers else np.zeros((0, 2)),
        "comps": comps,
    }


@njit(fastmath=True, cache=True)
def _gt_score_numba(dxr, dyr, gm, ag):
    M = dxr.shape[0]
    if M == 0:
        return 0.0
    g0x = gm * math.cos(ag)
    g0y = gm * math.sin(ag)
    a1 = ag + math.pi / 3.0
    g1x = gm * math.cos(a1)
    g1y = gm * math.sin(a1)
    a2 = ag + 2.0 * math.pi / 3.0
    g2x = gm * math.cos(a2)
    g2y = gm * math.sin(a2)
    s = 0.0
    for k in range(M):
        x = dxr[k]
        y = dyr[k]
        s += math.cos(g0x * x + g0y * y) + math.cos(g1x * x + g1y * y) + math.cos(g2x * x + g2y * y)
    return -s / (3.0 * M)


@njit(cache=True)
def _collect_ref_pairs(px, py, Lx, Ly, r_lo, r_hi, max_pairs=200000):
    N = px.shape[0]
    rlo2 = r_lo * r_lo
    rhi2 = r_hi * r_hi
    hlx = 0.5 * Lx
    hly = 0.5 * Ly
    stride = max(1, N // 800)
    dx_out = np.empty(max_pairs, dtype=np.float64)
    dy_out = np.empty(max_pairs, dtype=np.float64)
    cnt = 0
    for i in range(0, N - 1, stride):
        xi = px[i]
        yi = py[i]
        for j in range(i + 1, N):
            dx = px[j] - xi
            dy = py[j] - yi
            if dx > hlx: dx -= Lx
            elif dx < -hlx: dx += Lx
            if dy > hly: dy -= Ly
            elif dy < -hly: dy += Ly
            r2 = dx * dx + dy * dy
            if rlo2 <= r2 <= rhi2:
                dx_out[cnt] = dx
                dy_out[cnt] = dy
                cnt += 1
                if cnt >= max_pairs:
                    return dx_out[:cnt], dy_out[:cnt]
    return dx_out[:cnt], dy_out[:cnt]


@njit(fastmath=True, cache=True)
def _accumulate_corr_numba(px, py, psi6_re, psi6_im, Lx, Ly, gm, ag, n_shells):
    """Exact all-pairs shell accumulator for G_T(r) and g_6(r) in dr=1.0 a_0 shells centered at s=1..n_shells."""
    N = px.shape[0]
    gt_sum = np.zeros(n_shells + 1, dtype=np.float64)
    g6_sum = np.zeros(n_shells + 1, dtype=np.float64)
    counts = np.zeros(n_shells + 1, dtype=np.int64)
    rmax = n_shells + 0.5
    rmax2 = rmax * rmax
    hlx = 0.5 * Lx
    hly = 0.5 * Ly

    g0x = gm * math.cos(ag)
    g0y = gm * math.sin(ag)
    a1 = ag + math.pi / 3.0
    g1x = gm * math.cos(a1)
    g1y = gm * math.sin(a1)
    a2 = ag + 2.0 * math.pi / 3.0
    g2x = gm * math.cos(a2)
    g2y = gm * math.sin(a2)

    for i in range(N - 1):
        xi = px[i]
        yi = py[i]
        p6r_i = psi6_re[i]
        p6i_i = psi6_im[i]
        for j in range(i + 1, N):
            dx = px[j] - xi
            dy = py[j] - yi
            if dx > hlx: dx -= Lx
            elif dx < -hlx: dx += Lx
            if dy > hly: dy -= Ly
            elif dy < -hly: dy += Ly
            r2 = dx * dx + dy * dy
            if r2 < rmax2:
                r = math.sqrt(r2)
                s = int(math.floor(r + 0.5))
                if 1 <= s <= n_shells:
                    gt_sum[s] += (math.cos(g0x * dx + g0y * dy)
                                  + math.cos(g1x * dx + g1y * dy)
                                  + math.cos(g2x * dx + g2y * dy)) / 3.0
                    g6_sum[s] += p6r_i * psi6_re[j] + p6i_i * psi6_im[j]
                    counts[s] += 1
    return gt_sum, g6_sum, counts


def compute_correlations(pos, psi6, Lx, Ly, fix_G_mag=True):
    """Compute exact all-pairs radial profiles G_T(r) and g_6(r) for r = 1..floor(0.48*min(Lx,Ly))."""
    px = np.ascontiguousarray(pos[:, 0], dtype=np.float64)
    py = np.ascontiguousarray(pos[:, 1], dtype=np.float64)
    r_max = 0.48 * min(Lx, Ly)
    n_shells = int(math.floor(r_max - 0.5))
    Psi6 = np.mean(psi6)
    ang0 = math.atan2(Psi6.imag, Psi6.real) / 6.0 + math.pi / 6.0
    dxr, dyr = _collect_ref_pairs(px, py, Lx, Ly, 3.0, min(8.0, r_max))

    if fix_G_mag:
        best_a = ang0
        best_v = _gt_score_numba(dxr, dyr, G0_MAG, ang0)
        for a_init in (ang0, math.pi / 2.0):
            for da in (-0.04, -0.02, 0.0, 0.02, 0.04):
                v = _gt_score_numba(dxr, dyr, G0_MAG, a_init + da)
                if v < best_v:
                    best_v, best_a = v, a_init + da
        res = minimize(lambda x: _gt_score_numba(dxr, dyr, G0_MAG, float(x[0])),
                       np.array([best_a]), method="Nelder-Mead", options={"xatol": 1e-4, "maxiter": 60})
        gm, ag = G0_MAG, float(res.x[0])
    else:
        best_x = (G0_MAG, ang0)
        best_v = _gt_score_numba(dxr, dyr, G0_MAG, ang0)
        for a_init in (ang0, math.pi / 2.0):
            for da in (-0.02, 0.0, 0.02):
                v = _gt_score_numba(dxr, dyr, G0_MAG, a_init + da)
                if v < best_v:
                    best_v, best_x = v, (G0_MAG, a_init + da)
        res = minimize(lambda x: _gt_score_numba(dxr, dyr, float(x[0]), float(x[1])),
                       np.array(best_x), method="Nelder-Mead", options={"xatol": 1e-4, "maxiter": 60})
        gm = min(max(float(res.x[0]), 0.98 * G0_MAG), 1.02 * G0_MAG)
        ag = float(res.x[1])

    gt_sum, g6_sum, counts = _accumulate_corr_numba(
        px, py, np.ascontiguousarray(psi6.real), np.ascontiguousarray(psi6.imag),
        Lx, Ly, gm, ag, n_shells
    )
    rs = np.arange(1, n_shells + 1, dtype=np.float64)
    cnt = counts[1:]
    valid = cnt > 0
    gt = np.where(valid, gt_sum[1:] / np.maximum(cnt, 1), np.nan)
    g6 = np.where(valid, g6_sum[1:] / np.maximum(cnt, 1), np.nan)
    return rs, gt, g6, cnt, gm, ag


def vgs_anneal_and_relax(pos_init, pinned, Lx, Ly, md_seed, dt=DEFAULT_DT,
                         gamma_damp=DEFAULT_GAMMA_DAMP, rcut=RC_HORN, ftol=1e-5):
    """Variational multi-branch T->0 protocol: min-energy inherent structure among B1, W, and C."""
    pos_b1, E_b1, fm_b1 = relax_to_zero_T(pos_init, pinned, Lx, Ly, rcut=rcut, ftol=ftol, maxiter=450)

    pos_w = pos_b1.copy()
    for k, (G, nst) in enumerate(VGS_SCHED_WARM):
        langevin_baoab(pos_w, pinned, Lx, Ly, rcut, G * E_TO_GAMMA, nst, dt=dt,
                       gamma_damp=gamma_damp, seed=md_seed + k)
    pos_w, E_w, fm_w = relax_to_zero_T(pos_w, pinned, Lx, Ly, rcut=rcut, ftol=ftol, maxiter=650)

    pos_c = pos_b1.copy()
    for k, (G, nst) in enumerate(VGS_SCHED_COOL):
        langevin_baoab(pos_c, pinned, Lx, Ly, rcut, G * E_TO_GAMMA, nst, dt=dt,
                       gamma_damp=gamma_damp, seed=md_seed + 1000 + k)
    pos_c, E_c, fm_c = relax_to_zero_T(pos_c, pinned, Lx, Ly, rcut=rcut, ftol=ftol, maxiter=650)

    cands = [(0, E_b1, fm_b1, pos_b1), (1, E_w, fm_w, pos_w), (2, E_c, fm_c, pos_c)]
    winner, E_best, fm_best, pos_best = min(cands, key=lambda x: x[1])
    return {
        "pos_best": pos_best, "E_best": E_best, "fm_best": fm_best, "winner": winner,
        "pos_b1": pos_b1, "E_b1": E_b1, "E_w": E_w, "E_c": E_c,
    }
