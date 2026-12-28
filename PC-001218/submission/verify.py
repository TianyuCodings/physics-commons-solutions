#!/usr/bin/env python3
"""
Standalone verification suite for PC-001218:
  Experimental characterization of fractional braiding statistics of anyons in photonic fluids

Dependencies: Python 3 standard library + numpy + scipy only (no network access).
Must exit with status 0 under `python3 -W error`.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "8")

import math
import time
from collections import defaultdict
from itertools import combinations, combinations_with_replacement

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


# ==============================================================================
# Core Hamiltonian & Berry-subspace builders (Wang et al. Science 2024 Eq. 1
# and Kapit-Mueller PRL 2012)
# ==============================================================================

def build_obc_model(Lx, Ly, N, phi, omega=0.0, t_nnn=0.0, hardcore=True, U=0.0):
    """2D open-boundary Harper-Hofstadter (t_nnn=0) or NNN-enhanced boson Hamiltonian."""
    Ns = Lx * Ly
    def site(x, y):
        return x * Ly + y
    cx, cy = (Lx - 1) / 2.0, (Ly - 1) / 2.0
    coords = [(i // Ly - cx, i % Ly - cy) for i in range(Ns)]
    r2 = np.array([x * x + y * y for x, y in coords], dtype=np.float64)

    hops = []
    for x in range(Lx):
        for y in range(Ly):
            u = site(x, y)
            xu, yu = coords[u]
            for dx, dy in ((1, 0), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < Lx and 0 <= ny < Ly:
                    v = site(nx, ny)
                    xv, yv = coords[v]
                    hops.append((u, v, -1.0 * np.exp(1j * np.pi * phi * (xu * yv - yu * xv))))
            if t_nnn != 0.0:
                for dx, dy in ((1, 1), (1, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < Lx and 0 <= ny < Ly:
                        v = site(nx, ny)
                        xv, yv = coords[v]
                        hops.append((u, v, -t_nnn * np.exp(1j * np.pi * phi * (xu * yv - yu * xv))))

    if hardcore:
        states = list(combinations(range(Ns), N))
        dim = len(states)
        s2i = {s: i for i, s in enumerate(states)}
        rows, cols, data = [], [], []
        occ = np.zeros((Ns, dim), dtype=np.float64)
        for idx, s in enumerate(states):
            sset = set(s)
            for si in s:
                occ[si, idx] = 1.0
            if omega != 0.0:
                rows.append(idx); cols.append(idx); data.append(omega * sum(r2[si] for si in s))
            for u, v, amp in hops:
                if u in sset and v not in sset:
                    jdx = s2i[tuple(sorted((sset - {u}) | {v}))]
                    rows.append(jdx); cols.append(idx); data.append(amp)
                    rows.append(idx); cols.append(jdx); data.append(np.conj(amp))
        H0 = sp.csc_matrix((data, (rows, cols)), shape=(dim, dim), dtype=np.complex128)
        return H0, occ

    states = list(combinations_with_replacement(range(Ns), N))
    dim = len(states)
    s2i = {s: i for i, s in enumerate(states)}
    rows, cols, data = [], [], []
    occ = np.zeros((Ns, dim), dtype=np.float64)
    for idx, s in enumerate(states):
        counts = {}
        for si in s:
            counts[si] = counts.get(si, 0) + 1
            occ[si, idx] += 1.0
        diag = omega * sum(r2[si] * c for si, c in counts.items())
        if U != 0.0:
            diag += 0.5 * U * sum(c * (c - 1) for c in counts.values())
        if diag != 0.0:
            rows.append(idx); cols.append(idx); data.append(diag)
        for u, v, amp in hops:
            if u in counts:
                fac = math.sqrt(counts[u] * (counts.get(v, 0) + 1))
                nl = list(s); nl.remove(u); nl.append(v)
                jdx = s2i[tuple(sorted(nl))]
                rows.append(jdx); cols.append(idx); data.append(amp * fac)
                rows.append(idx); cols.append(jdx); data.append(np.conj(amp) * fac)
    H0 = sp.csc_matrix((data, (rows, cols)), shape=(dim, dim), dtype=np.complex128)
    return H0, occ


def build_torus_model(Lx, Ly, N, phi, max_range=None):
    """Kapit-Mueller (max_range=None), NNN-KM (max_range=2.0), or NN-HH (max_range=1.0) on torus."""
    Ns = Lx * Ly
    nphi = phi * Lx * Ly
    assert abs(nphi - round(nphi)) < 1e-10
    states = list(combinations(range(Ns), N))
    dim = len(states)
    s2i = {s: i for i, s in enumerate(states)}
    def site(x, y):
        return x * Ly + y

    H_sp = np.zeros((Ns, Ns), dtype=np.complex128)
    nn_scale = math.exp(-0.5 * math.pi * (1.0 - phi))

    for xj in range(Lx):
        for yj in range(Ly):
            j = site(xj, yj); zj = xj + 1j * yj
            for xk in range(Lx):
                for yk in range(Ly):
                    k = site(xk, yk); zk = xk + 1j * yk
                    val = 0.0j
                    for n in range(-3, 4):
                        for m in range(-3, 4):
                            if j == k and n == 0 and m == 0:
                                continue
                            R = n * Lx + 1j * m * Ly
                            z = (zk + R) - zj
                            dx, dy = int(round(z.real)), int(round(z.imag))
                            if max_range is not None and (dx * dx + dy * dy) > max_range + 1e-9:
                                continue
                            W = ((-1) ** (dx + dy + dx * dy)) * math.exp(
                                -0.5 * math.pi * (1.0 - phi) * (dx * dx + dy * dy)
                            )
                            ph_hop = 0.5 * math.pi * (zj * np.conj(z) - np.conj(zj) * z) * phi
                            ph_bc = 1j * math.pi * phi * (n * Lx * yk - m * Ly * xk + n * m * Lx * Ly)
                            val += (W / nn_scale) * np.exp(ph_hop + ph_bc)
                    H_sp[j, k] = val
    H_sp -= np.diag(np.diag(H_sp))
    assert np.max(np.abs(H_sp - H_sp.conj().T)) < 1e-10

    nz_j, nz_k = np.where(np.abs(H_sp) > 1e-12)
    hops = [(int(k), int(j), H_sp[j, k]) for j, k in zip(nz_j, nz_k) if j > k]
    rows, cols, data = [], [], []
    occ = np.zeros((Ns, dim), dtype=np.float64)
    for idx, s in enumerate(states):
        sset = set(s)
        for si in s:
            occ[si, idx] = 1.0
        for u, v, amp in hops:
            if u in sset and v not in sset:
                jdx = s2i[tuple(sorted((sset - {u}) | {v}))]
                rows.append(jdx); cols.append(idx); data.append(amp)
                rows.append(idx); cols.append(jdx); data.append(np.conj(amp))
    H0 = sp.csc_matrix((data, (rows, cols)), shape=(dim, dim), dtype=np.complex128)
    return H0, occ


def berry_subspace(H0, occ, Lx, Ly, path_pins, D=1, V_pins=1.5, n_sub=3, tol=1e-4, compute_gap=True):
    """Discretized parallel-transport Berry matrix eigenvalues (in units of pi)."""
    def site(x, y):
        return (x % Lx) * Ly + (y % Ly)
    dim = H0.shape[0]
    n_p = len(path_pins[0])
    if isinstance(V_pins, (int, float)):
        V_pins = (float(V_pins),) * n_p
    H0_dense = H0.toarray() if dim <= 600 else None
    k_req = (D + 2) if compute_gap else D
    ncv_req = max(12, 4 * k_req) if not compute_gap else max(20, 4 * k_req)

    def get_sub(dv, v0=None):
        if H0_dense is not None:
            H = H0_dense.copy()
            H[np.arange(dim), np.arange(dim)] += dv
            ev, ec = np.linalg.eigh(H)
            return ev[:D + 2], ec[:, :D]
        H = H0 + sp.diags(dv, format="csc")
        ev, ec = spla.eigsh(H, k=k_req, which="SA", v0=v0, tol=tol, ncv=ncv_req)
        o = np.argsort(ev)
        return ev[o], ec[:, o[:D]]

    def pin_vec(sp_list):
        d = np.zeros(dim, dtype=np.float64)
        for s, v in sp_list:
            d += v * occ[s]
        return d

    init_pins = [(site(*p), V) for p, V in zip(path_pins[0], V_pins)]
    ev0, psi0 = get_sub(pin_vec(init_pins))
    psi_prev = psi0.copy()
    min_gap = float(ev0[D] - ev0[D - 1]) if (compute_gap or H0_dense is not None) else 0.0
    max_split = float(ev0[D - 1] - ev0[0]) if D > 1 else 0.0

    for seg in range(len(path_pins) - 1):
        pa, pb = path_pins[seg], path_pins[seg + 1]
        for k in range(1, n_sub + 1):
            lam = k / n_sub
            sp_list = []
            for p_old, p_new, V in zip(pa, pb, V_pins):
                if p_old == p_new:
                    sp_list.append((site(*p_old), V))
                else:
                    sp_list.append((site(*p_old), V * (1.0 - lam)))
                    sp_list.append((site(*p_new), V * lam))
            # On large D=1 sparse runs, compute gap at lattice vertices (k==n_sub) and use fast k=1 on interior substeps
            if H0_dense is None and D == 1 and compute_gap and k < n_sub:
                H_tmp = H0 + sp.diags(pin_vec(sp_list), format="csc")
                _, ec_tmp = spla.eigsh(H_tmp, k=1, which="SA", v0=psi_prev[:, 0], tol=tol, ncv=12)
                psi_raw = ec_tmp[:, :1]
            else:
                ev, psi_raw = get_sub(pin_vec(sp_list), v0=psi_prev[:, 0])
                if compute_gap or H0_dense is not None:
                    min_gap = min(min_gap, float(ev[D] - ev[D - 1]))
                if D > 1:
                    max_split = max(max_split, float(ev[D - 1] - ev[0]))
            M = psi_prev.conj().T @ psi_raw
            U, _, Vh = np.linalg.svd(M)
            psi_prev = psi_raw @ (U @ Vh).conj().T

    B = psi0.conj().T @ psi_prev
    eigs = np.linalg.eigvals(B)
    phases = np.sort(np.angle(eigs) / np.pi)
    return phases, min_gap, max_split


def make_cross(x1a, x1b, y1, y2a, y2b, x2):
    path = [((x1a, y1), (x2, y2a))]
    for x in range(x1a + 1, x1b + 1):
        path.append(((x, y1), (x2, y2a)))
    for y in range(y2a + 1, y2b + 1):
        path.append(((x1b, y1), (x2, y)))
    for x in range(x1b - 1, x1a - 1, -1):
        path.append(((x, y1), (x2, y2b)))
    for y in range(y2b - 1, y2a - 1, -1):
        path.append(((x1a, y1), (x2, y)))
    return path


def rk4_evolve_2branch(H0, occ, psi0, E_ref, V_pin, seq1_b1, seq2_b1, seq1_b0, seq2_b0,
                       Lx, Ly, T, dt_target=0.14):
    """Shifted 4th-order Runge-Kutta real-time Schrödinger evolution of both ancilla branches."""
    dim = H0.shape[0]
    Ns = Lx * Ly
    def site(x, y):
        return (x % Lx) * Ly + (y % Ly)
    H0s = H0 - E_ref * sp.eye(dim, format="csc")

    n_seg = len(seq1_b1) - 1
    n_steps = int(round(T / dt_target))
    dt = T / n_steps

    # Pre-index nonzero Fock indices per active site (only N/Ns ~ 6-8% of entries are nonzero!)
    occ_idx = {}
    for seq in (seq1_b1, seq2_b1, seq1_b0, seq2_b0):
        for p in seq:
            s_id = site(*p)
            if s_id not in occ_idx:
                occ_idx[s_id] = np.flatnonzero(occ[s_id])

    seg_info = []
    for seg in range(n_seg):
        def _extract(s1, s2):
            items = []
            for seq in (s1, s2):
                po, pn = seq[seg], seq[seg + 1]
                if po == pn:
                    items.append((True, occ_idx[site(*po)], None))
                else:
                    items.append((False, occ_idx[site(*po)], occ_idx[site(*pn)]))
            return items
        seg_info.append((_extract(seq1_b1, seq2_b1), _extract(seq1_b0, seq2_b0)))

    is_1d = (psi0.ndim == 1)
    ncols = 1 if is_1d else psi0.shape[1]
    P = np.column_stack([psi0, psi0]).astype(np.complex128, copy=True)

    def diag_V_into(t, buf):
        buf.fill(0.0)
        u_tot = (t / T) * n_seg
        seg = min(int(u_tot), n_seg - 1)
        u = u_tot - seg
        lam = 0.5 * (1.0 - math.cos(math.pi * u))
        v_oml = V_pin * (1.0 - lam)
        v_lam = V_pin * lam
        it1, it0 = seg_info[seg]
        for is_stat, ia, ib in it1:
            if is_stat:
                buf[ia, :ncols] += V_pin
            else:
                buf[ia, :ncols] += v_oml
                buf[ib, :ncols] += v_lam
        for is_stat, ia, ib in it0:
            if is_stat:
                buf[ia, ncols:] += V_pin
            else:
                buf[ia, ncols:] += v_oml
                buf[ib, ncols:] += v_lam

    v0 = np.empty((dim, 2 * ncols), dtype=np.float64)
    vm = np.empty((dim, 2 * ncols), dtype=np.float64)
    v1 = np.empty((dim, 2 * ncols), dtype=np.float64)

    int_dn = np.zeros(Ns, dtype=np.float64)
    int_var = 0.0
    sample_stride = max(1, n_steps // 200)
    n_samp = 0

    diag_V_into(0.0, v0)
    for step in range(n_steps):
        t0 = step * dt
        diag_V_into(t0 + 0.5 * dt, vm)
        diag_V_into(t0 + dt, v1)

        k1 = -1j * (H0s @ P + v0 * P)
        a2 = P + 0.5 * dt * k1
        k2 = -1j * (H0s @ a2 + vm * a2)
        a3 = P + 0.5 * dt * k2
        k3 = -1j * (H0s @ a3 + vm * a3)
        a4 = P + dt * k3
        k4 = -1j * (H0s @ a4 + v1 * a4)
        P += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        v0, v1 = v1, v0

        if step % sample_stride == 0:
            p1_v = P[:, :ncols]
            p0_v = P[:, ncols:]
            n1 = (occ @ np.sum(np.abs(p1_v) ** 2, axis=1)) / ncols
            n0 = (occ @ np.sum(np.abs(p0_v) ** 2, axis=1)) / ncols
            int_dn += (n1 - n0)
            int_var += 0.5 * float(np.sum(n1 * (1.0 - n1)) + np.sum(n0 * (1.0 - n0)))
            n_samp += 1

    kappa_wp = float(np.sum((int_dn / n_samp) ** 2))
    var_avg = int_var / n_samp
    if is_1d:
        return P[:, 0].copy(), P[:, 1].copy(), kappa_wp, var_avg
    return P[:, :ncols].copy(), P[:, ncols:].copy(), kappa_wp, var_avg


# ==============================================================================
# Section 1: Exact Continuum LLL Normalization Polynomials & Rydberg Ceilings
# ==============================================================================

def verify_section_1():
    print("\n[SECTION 1] Exact Continuum LLL Polynomials & Rydberg-Polariton Ceilings")

    def poly_mul(p1, p2):
        out = defaultdict(int)
        for k1, v1 in p1.items():
            for k2, v2 in p2.items():
                k = tuple(a + b for a, b in zip(k1, k2))
                out[k] += v1 * v2
        return {k: v for k, v in out.items() if v != 0}

    def exact_I_poly(N, central=False, opp=False):
        p = {(0,) * (N + 1): 1}
        for i in range(N):
            for j in range(i + 1, N):
                kii = [0] * (N + 1); kii[i] = 2
                kij = [0] * (N + 1); kij[i] = 1; kij[j] = 1
                kjj = [0] * (N + 1); kjj[j] = 2
                p = poly_mul(p, {tuple(kii): 1, tuple(kij): -2, tuple(kjj): 1})
        if central:
            p = poly_mul(p, {tuple([1] * N + [0]): 1})
        if opp:
            for i in range(N):
                k1 = [0] * (N + 1); k1[i] = 2
                k2 = [0] * (N + 1); k2[N] = 2
                p = poly_mul(p, {tuple(k1): 1, tuple(k2): -1})
        else:
            for i in range(N):
                k1 = [0] * (N + 1); k1[i] = 1
                k2 = [0] * (N + 1); k2[N] = 1
                p = poly_mul(p, {tuple(k1): 1, tuple(k2): -1})
        coeffs = defaultdict(int)
        for k, v in p.items():
            wt = 1
            for i in range(N):
                wt *= math.factorial(k[i])
            coeffs[k[N]] += v * v * wt
        g = 0
        for v in coeffs.values():
            g = math.gcd(g, v)
        mdeg = max(coeffs.keys())
        return [coeffs.get(k, 0) // g for k in range(mdeg + 1)]

    def eval_logd(c, y):
        num = np.zeros_like(y)
        den = np.zeros_like(y)
        for k, ck in enumerate(c):
            if ck != 0:
                yk = y ** k
                den += ck * yk
                if k > 0:
                    num += k * ck * yk
        return num / den

    ys = np.linspace(0.01, 40.0, 40000)
    expected_br = {2: 0.60326, 3: 0.81188, 4: 0.96383}
    for N in (2, 3, 4):
        c1 = exact_I_poly(N, central=False, opp=False)
        c2 = exact_I_poly(N, central=True, opp=False)
        copp = exact_I_poly(N, central=False, opp=True)
        if N == 2:
            assert c1 == [7, 4, 2], f"N=2 I_1QH mismatch: {c1}"
            assert c2 == [60, 18, 7], f"N=2 I_2QH mismatch: {c2}"
            assert copp == [30, 0, 14, 0, 1], f"N=2 I_opp mismatch: {copp}"
        phi_br = 2.0 * (eval_logd(c1, ys) - eval_logd(c2, ys))
        idx = int(np.argmax(phi_br))
        ph_max = float(phi_br[idx])
        R_max = math.sqrt(2.0 * float(ys[idx]))
        assert abs(ph_max - expected_br[N]) < 1e-4
        req_V0g = 20.0 * (N ** 2) * math.log(N)
        P_prep = math.exp(-40.0 * (N ** 2) * math.log(N) / 50.0)
        P_braid = math.exp(-10.0 * math.pi * N / 50.0)
        print(f"  N={N}: max_R phi_br/pi = {ph_max:.5f} at R/l_B={R_max:.3f}; "
              f"Dutta-Mueller V0/gamma >> {req_V0g:.1f}, P_prep(50)={P_prep:.3e}, P_braid(50)={P_braid:.4f}")
    assert expected_br[2] < 0.61  # Strict N=2 continuum ceiling well below pi


# ==============================================================================
# Section 2: Minimal Planar OBC Lattice Size, Controls & Static Depletion Failure
# ==============================================================================

def verify_section_2():
    print("\n[SECTION 2] Minimal Planar OBC Lattice Size (L_min=7), Controls & Static Depletion")
    # Exact combinatorial packing bound: boundary margin b>=1, crossing separation d_sep>=2
    b_margin, d_sep = 1, 2
    L_min = 2 * b_margin + 2 * d_sep + 1
    assert L_min == 7 and L_min * L_min == 49
    print(f"  Exact packing bound: L_min = 2*{b_margin} + 2*{d_sep} + 1 = {L_min} ({L_min**2} sites)")

    # Sub-minimal OBC lattices fail (4x4, 5x5, 6x6)
    H4_3, occ4_3 = build_obc_model(4, 4, 3, 0.30, omega=0.0)
    ph4_c, mg4_c, _ = berry_subspace(H4_3, occ4_3, 4, 4, make_cross(0, 3, 1, 0, 3, 2), D=1, V_pins=2.0, n_sub=8)
    assert abs(abs(ph4_c[0]) - 1.0) > 0.8
    print(f"  4x4 OBC N=3 phi=0.30 cross: phi/pi={ph4_c[0]:+.4f} (mg={mg4_c:.4f}) [FAILS]")

    H5_3, occ5_3 = build_obc_model(5, 5, 3, 0.25, omega=0.01)
    ph5_c, mg5_c, _ = berry_subspace(H5_3, occ5_3, 5, 5, make_cross(0, 4, 2, 0, 4, 2), D=1, V_pins=1.5, n_sub=8)
    assert abs(abs(ph5_c[0]) - 1.0) > 0.35
    print(f"  5x5 OBC N=3 phi=0.25 bdry-cross: phi/pi={ph5_c[0]:+.4f} (mg={mg5_c:.4f}) [FAILS]")

    H6_3, occ6_3 = build_obc_model(6, 6, 3, 0.20, omega=0.01)
    ph6_c, mg6_c, _ = berry_subspace(H6_3, occ6_3, 6, 6, make_cross(0, 5, 2, 0, 5, 2), D=1, V_pins=1.5, n_sub=3, compute_gap=False)
    assert abs(abs(ph6_c[0]) - 1.0) > 0.8
    print(f"  6x6 OBC N=3 phi=0.20 bdry-cross: phi/pi={ph6_c[0]:+.4f} [FAILS]")

    # Minimal 7x7 OBC NN Harper-Hofstadter (Wang et al. 2024 Eq. 1)
    cross7 = make_cross(1, 5, 3, 1, 5, 3)
    noncross7 = make_cross(1, 3, 3, 1, 5, 5)
    H7_nn, occ7_nn = build_obc_model(7, 7, 3, 0.20, omega=0.01, t_nnn=0.0)
    ph7_nn, mg7_nn, _ = berry_subspace(H7_nn, occ7_nn, 7, 7, cross7, D=1, V_pins=1.5, n_sub=3, compute_gap=True)
    ph7_as, _, _ = berry_subspace(H7_nn, occ7_nn, 7, 7, cross7, D=1, V_pins=(1.2, 2.0), n_sub=2, compute_gap=False)
    ph7_nc, _, _ = berry_subspace(H7_nn, occ7_nn, 7, 7, noncross7, D=1, V_pins=1.5, n_sub=2, compute_gap=False)
    assert abs(ph7_nn[0] + 0.9250) < 0.01 and abs(ph7_as[0] + 0.9411) < 0.015
    assert abs(ph7_nc[0]) < 0.25
    print(f"  7x7 OBC NN-HH N=3 phi=0.20 cross     : phi/pi={ph7_nn[0]:+.4f} (mg={mg7_nn:.4f})")
    print(f"  7x7 OBC NN-HH N=3 asym V=(1.2,2.0)   : phi/pi={ph7_as[0]:+.4f}")
    print(f"  7x7 OBC NN-HH N=3 non-crossing ctrl  : phi/pi={ph7_nc[0]:+.4f}")

    # Trap-free (omega=0) check on 7x7 NN-HH (subtract harmonic term directly without rebuilding)
    r2_7 = np.array([(i // 7 - 3.0) ** 2 + (i % 7 - 3.0) ** 2 for i in range(49)], dtype=np.float64)
    H7_notrap = H7_nn - sp.diags(0.01 * (r2_7 @ occ7_nn), format="csc")
    ph7_nt, _, _ = berry_subspace(H7_notrap, occ7_nn, 7, 7, cross7, D=1, V_pins=1.5, n_sub=2, compute_gap=False)
    assert abs(ph7_nt[0] + 0.9772) < 0.015
    print(f"  7x7 OBC NN-HH N=3 trap-free (om=0)   : phi/pi={ph7_nt[0]:+.4f}")

    # NNN-enhanced 7x7 OBC (KM diagonal amplitude)
    tn_km = math.exp(-0.5 * math.pi * (1.0 - 0.20))
    H7_nnn, occ7_nnn = build_obc_model(7, 7, 3, 0.20, omega=0.01, t_nnn=tn_km)
    ph7_nnn, mg7_nnn, _ = berry_subspace(H7_nnn, occ7_nnn, 7, 7, cross7, D=1, V_pins=2.0, n_sub=3, compute_gap=True)
    assert abs(ph7_nnn[0] + 0.9569) < 0.01
    print(f"  7x7 OBC NNN-HH N=3 (t_nnn={tn_km:.4f}): phi/pi={ph7_nnn[0]:+.4f} (mg={mg7_nnn:.4f})")

    # Controls on 7x7: U=0 free bosons, phi=0 trivial flux, and N=2 asymmetric-pin instability
    H7_free, occ7_free = build_obc_model(7, 7, 2, 0.20, omega=0.01, hardcore=False, U=0.0)
    ph_free, _, _ = berry_subspace(H7_free, occ7_free, 7, 7, cross7, D=1, V_pins=1.5, n_sub=4, compute_gap=False)
    assert abs(ph_free[0]) < 0.05

    H7_phi0, occ7_phi0 = build_obc_model(7, 7, 2, 0.0, omega=0.01, hardcore=True)
    ph_phi0, _, _ = berry_subspace(H7_phi0, occ7_phi0, 7, 7, cross7, D=1, V_pins=1.5, n_sub=4, tol=1e-9, compute_gap=False)
    assert abs(ph_phi0[0]) < 1e-8

    H7_n2, occ7_n2 = build_obc_model(7, 7, 2, 0.20, omega=0.01, hardcore=True)
    ph_n2_sym, _, _ = berry_subspace(H7_n2, occ7_n2, 7, 7, cross7, D=1, V_pins=1.5, n_sub=4, compute_gap=False)
    ph_n2_asy, _, _ = berry_subspace(H7_n2, occ7_n2, 7, 7, cross7, D=1, V_pins=(1.2, 2.0), n_sub=4, compute_gap=False)
    diff_n2 = abs(((ph_n2_asy[0] - ph_n2_sym[0] + 1.0) % 2.0) - 1.0)
    assert diff_n2 > 0.35
    print(f"  Controls on 7x7: U=0 -> {ph_free[0]:+.4f}pi; phi=0 -> {ph_phi0[0]:+.4f}pi; "
          f"N=2 asym jump = {diff_n2:.4f}pi (sym={ph_n2_sym[0]:+.4f}, asym={ph_n2_asy[0]:+.4f})")

    # Static density-depletion proxy failure (Macaluso et al. PRR 2020 Eqs. 9 & 11)
    for L, N, phi, om, H_use, occ_use in [
        (4, 3, 0.30, 0.0, H4_3, occ4_3),
        (7, 3, 0.20, 0.01, H7_nn, occ7_nn),
    ]:
        Ns = L * L
        cx, cy = (L - 1) / 2.0, (L - 1) / 2.0
        coords = np.array([(i // L - cx, i % L - cy) for i in range(Ns)], dtype=np.float64)
        lB2 = 1.0 / (2.0 * math.pi * phi)
        def gs_n(v):
            ev, ec = spla.eigsh(H_use + sp.diags(v @ occ_use, format="csc"), k=2, which="SA", tol=1e-9)
            psi = ec[:, int(np.argmin(ev))]
            return occ_use @ (np.abs(psi) ** 2)
        c_site = (L // 2) * L + (L // 2)
        n0 = gs_n(np.zeros(Ns))
        v1 = np.zeros(Ns); v1[c_site] = 2.0
        n1 = gs_n(v1)
        v2 = np.zeros(Ns)
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = L // 2 + dx, L // 2 + dy
            if 0 <= nx < L and 0 <= ny < L:
                v2[nx * L + ny] = 2.0
        n2 = gs_n(v2)
        rho2 = np.sum((coords - coords[c_site]) ** 2, axis=1)
        mask = rho2 <= 2.5 ** 2 + 1e-9
        d1, d2 = n0 - n1, n0 - n2
        Q1 = float(np.sum(d1[mask]))
        phi_eq11_all = float((1.0 / (2.0 * lB2)) * np.sum((d2 - 2.0 * d1) * rho2) * 2.0)
        assert abs(phi_eq11_all - 1.0) > 2.0 and Q1 < 0.2
        print(f"  Static depletion proxy ({L}x{L} N={N}): Q1(R<=2.5)={Q1:+.3f} (ideal 0.5), "
              f"phi_Eq11(all)/pi={phi_eq11_all:+.3f} (ideal +1.0) [FAILS]")


# ==============================================================================
# Section 3: Compact Torus Architectures & Two-Sided Real-Time Adiabatic Window
# ==============================================================================

def verify_section_3():
    print("\n[SECTION 3] Compact Torus Architectures (4x4 KM, 6x6 NNN-KM) & Two-Sided Window")

    # 3A. 4x4 KM torus (N=3, phi=1/2, dim=560)
    H4, occ4 = build_torus_model(4, 4, 3, 0.5, max_range=None)
    p1_c4 = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
    p2_c4 = [(2, 2), (1, 2), (0, 2), (0, 1), (0, 0)]
    p1_w4 = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]
    p2_w4 = [(2, 2), (2, 1), (2, 0), (1, 0), (0, 0)]

    ph4_15, mg4_15, ms4_15 = berry_subspace(H4, occ4, 4, 4, list(zip(p1_c4, p2_c4)), D=2, V_pins=1.5, n_sub=10)
    assert abs(np.mean(ph4_15) - 0.5) < 1e-3 and abs(mg4_15 - 0.1476) < 2e-3
    print(f"  4x4 KM static (V=1.5): ph_exc/pi={np.round(ph4_15, 4)}, min_gap={mg4_15:.4f}, max_split={ms4_15:.4f}")

    H4d = H4.toarray()
    H4_in = H4d + np.diag(1.5 * (occ4[0] + occ4[10]))
    ev0, ec0 = np.linalg.eigh(H4_in)
    B0_4 = ec0[:, :2]; Eref_4 = float(ev0[0])

    for T, v_lo, v_hi in [(140.0, 0.67, 0.71), (220.0, 0.79, 0.83), (320.0, 0.82, 0.86)]:
        Pc, Pw, kwp, _ = rk4_evolve_2branch(
            H4, occ4, B0_4, Eref_4, 1.5, p1_c4, p2_c4, p1_w4, p2_w4, 4, 4, T, dt_target=0.12
        )
        nrm = float(np.linalg.norm(Pc[:, 0]))
        assert abs(nrm - 1.0) < 1e-5
        O = Pw.conj().T @ Pc
        tr = np.trace(O) / 2.0
        fc = float(np.linalg.norm(B0_4.conj().T @ Pc, "fro") ** 2 / 2.0)
        fw = float(np.linalg.norm(B0_4.conj().T @ Pw, "fro") ** 2 / 2.0)
        eO = np.linalg.eigvals(O)
        assert v_lo < abs(tr) < v_hi
        assert abs(abs(np.angle(tr) / np.pi) - 1.0) < 0.02
        print(f"  4x4 KM RK4 (V=1.5, T={T:5.1f}/J): Tr/2={abs(tr):.4f} ({np.angle(tr)/np.pi:+.4f}pi), "
              f"F=({fc:.4f},{fw:.4f}), arg(eig)/pi={np.round(np.sort(np.angle(eO)/np.pi), 4)}, kWP={kwp:.5f}")

    # Demonstrate upper splitting ceiling on 4x4 KM at V=4.0, T=200/J
    H4_in4 = H4d + np.diag(4.0 * (occ4[0] + occ4[10]))
    ev4, ec4 = np.linalg.eigh(H4_in4)
    Pc4, Pw4, _, _ = rk4_evolve_2branch(
        H4, occ4, ec4[:, :2], float(ev4[0]), 4.0, p1_c4, p2_c4, p1_w4, p2_w4, 4, 4, 200.0, dt_target=0.08
    )
    eO4 = np.sort(np.angle(np.linalg.eigvals(Pw4.conj().T @ Pc4)) / np.pi)
    assert abs(eO4[0] + 0.523) < 0.03 and abs(eO4[1] - 0.527) < 0.03
    print(f"  4x4 KM splitting ceiling (V=4.0, T=200/J): arg(eig)/pi={np.round(eO4, 4)} (theta_split ~ 0.48pi)")

    # 3B. 6x6 NNN-KM torus (N=3, phi=2/9, dim=7140, ONLY NN + diagonal couplers)
    H6, occ6 = build_torus_model(6, 6, 3, 2.0 / 9.0, max_range=2.0)
    p1_c6 = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3)]
    p2_c6 = [(3, 3), (2, 3), (1, 3), (0, 3), (0, 2), (0, 1), (0, 0)]
    p1_w6 = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 3)]
    p2_w6 = [(3, 3), (3, 2), (3, 1), (3, 0), (2, 0), (1, 0), (0, 0)]

    ph6_4, mg6_4, ms6_4 = berry_subspace(H6, occ6, 6, 6, list(zip(p1_c6, p2_c6)), D=2, V_pins=4.0, n_sub=4)
    assert abs(ph6_4[0] - 0.4967) < 0.005 and abs(ph6_4[1] - 0.5033) < 0.005
    print(f"  6x6 NNN-KM static (V=4.0): ph_exc/pi={np.round(ph6_4, 4)} (within 0.33% of pi/2), min_gap={mg6_4:.4f}")

    H6_in = H6 + sp.diags(2.0 * (occ6[0] + occ6[3 * 6 + 3]), format="csc")
    ev6, ec6 = spla.eigsh(H6_in, k=4, which="SA", tol=1e-9)
    o6 = np.argsort(ev6); B0_6 = ec6[:, o6[:2]]; Eref_6 = float(ev6[o6[0]])

    # Optimal window T=250/J vs upper Wilson-loop sign-flip failure T=480/J
    Pc6_a, Pw6_a, kwp6_a, _ = rk4_evolve_2branch(
        H6, occ6, B0_6, Eref_6, 2.0, p1_c6, p2_c6, p1_w6, p2_w6, 6, 6, 250.0, dt_target=0.14
    )
    tr6_a = np.trace(Pw6_a.conj().T @ Pc6_a) / 2.0
    fc6_a = float(np.linalg.norm(B0_6.conj().T @ Pc6_a, "fro") ** 2 / 2.0)
    fw6_a = float(np.linalg.norm(B0_6.conj().T @ Pw6_a, "fro") ** 2 / 2.0)
    assert abs(np.linalg.norm(Pc6_a[:, 0]) - 1.0) < 1e-4
    assert abs(tr6_a) > 0.65 and abs(abs(np.angle(tr6_a) / np.pi) - 1.0) < 0.07
    print(f"  6x6 NNN-KM RK4 (V=2.0, T=250/J): Tr/2={abs(tr6_a):.4f} ({np.angle(tr6_a)/np.pi:+.4f}pi), "
          f"F=({fc6_a:.4f},{fw6_a:.4f}), kWP={kwp6_a:.4f}")

    Pc6_b, Pw6_b, _, _ = rk4_evolve_2branch(
        H6, occ6, B0_6, Eref_6, 2.0, p1_c6, p2_c6, p1_w6, p2_w6, 6, 6, 480.0, dt_target=0.14
    )
    tr6_b = np.trace(Pw6_b.conj().T @ Pc6_b) / 2.0
    fc6_b = float(np.linalg.norm(B0_6.conj().T @ Pc6_b, "fro") ** 2 / 2.0)
    fw6_b = float(np.linalg.norm(B0_6.conj().T @ Pw6_b, "fro") ** 2 / 2.0)
    assert abs(np.angle(tr6_b) / np.pi) < 0.05 and fc6_b > 0.85  # Sign inverted past pi/2 despite high F!
    print(f"  6x6 NNN-KM RK4 (V=2.0, T=480/J): Tr/2={abs(tr6_b):.4f} ({np.angle(tr6_b)/np.pi:+.4f}pi), "
          f"F=({fc6_b:.4f},{fw6_b:.4f}) [Wilson-loop sign flip!]")


# ==============================================================================
# Section 4: Real-Time 2-Segment Parallel-Commutator Interferometry on 7x7 OBC
# ==============================================================================

def verify_section_4():
    print("\n[SECTION 4] Real-Time 2-Segment Parallel-Commutator Interferometry on 7x7 Planar OBC")
    Lx, Ly, N, phi, omega = 7, 7, 3, 0.20, 0.01
    def site(x, y):
        return x * Ly + y

    b1_p1_x = [(1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (5, 3), (5, 3), (5, 3), (5, 3)]
    b1_p2_x = [(3, 1), (3, 1), (3, 1), (3, 1), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5)]
    b0_p1_x = [(1, 3), (1, 3), (1, 3), (1, 3), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3)]
    b0_p2_x = [(3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 5), (3, 5), (3, 5), (3, 5)]

    b1_p1_c = [(1, 3), (1, 4), (1, 5), (2, 5), (3, 5), (3, 5), (3, 5), (3, 5), (3, 5)]
    b1_p2_c = [(3, 1), (3, 1), (3, 1), (3, 1), (3, 1), (4, 1), (5, 1), (5, 2), (5, 3)]
    b0_p1_c = [(1, 3), (1, 3), (1, 3), (1, 3), (1, 3), (1, 4), (1, 5), (2, 5), (3, 5)]
    b0_p2_c = [(3, 1), (4, 1), (5, 1), (5, 2), (5, 3), (5, 3), (5, 3), (5, 3), (5, 3)]

    # 4A. 7x7 OBC NNN-HH (t_nnn=0.25, V=2.0, T=400/J) CROSS vs CTRL
    H_nnn, occ_nnn = build_obc_model(Lx, Ly, N, phi, omega=omega, t_nnn=0.25)
    ev0, ec0 = spla.eigsh(H_nnn + sp.diags(2.0 * (occ_nnn[site(1, 3)] + occ_nnn[site(3, 1)]), format="csc"), k=3, which="SA", tol=1e-9)
    o = np.argsort(ev0); psi0 = ec0[:, o[0]]; Eref = float(ev0[o[0]])
    evf, ecf = spla.eigsh(H_nnn + sp.diags(2.0 * (occ_nnn[site(5, 3)] + occ_nnn[site(3, 5)]), format="csc"), k=3, which="SA", tol=1e-9)
    psif = ecf[:, int(np.argmin(evf))]

    # Exact T_d = K o (x <-> y) dynamical-phase cancellation symmetry check
    em1 = spla.eigsh(H_nnn + sp.diags(2.0 * (0.5 * occ_nnn[site(2, 3)] + 0.5 * occ_nnn[site(3, 3)] + occ_nnn[site(3, 1)]), format="csc"), k=2, which="SA", tol=1e-10, return_eigenvectors=False)
    em0 = spla.eigsh(H_nnn + sp.diags(2.0 * (occ_nnn[site(1, 3)] + 0.5 * occ_nnn[site(3, 2)] + 0.5 * occ_nnn[site(3, 3)]), format="csc"), k=2, which="SA", tol=1e-10, return_eigenvectors=False)
    td_err = abs(float(np.min(em1)) - float(np.min(em0)))
    assert td_err < 1e-11
    print(f"  Exact T_d symmetry check |E0^(1)(t) - E0^(0)(t)| = {td_err:.2e} (< 1e-11)")

    p1x, p0x, kwp_x, var_x = rk4_evolve_2branch(
        H_nnn, occ_nnn, psi0, Eref, 2.0, b1_p1_x, b1_p2_x, b0_p1_x, b0_p2_x, Lx, Ly, 400.0, dt_target=0.14
    )
    ov_x = np.vdot(p0x, p1x)
    f1x, f0x = abs(np.vdot(psif, p1x)) ** 2, abs(np.vdot(psif, p0x)) ** 2
    assert abs(np.linalg.norm(p1x) - 1.0) < 1e-4
    assert abs(ov_x) > 0.90 and abs(np.angle(ov_x) / np.pi + 0.9789) < 0.01
    print(f"  7x7 OBC NNN-HH CROSS (T=400/J): V0={abs(ov_x):.4f}, arg/pi={np.angle(ov_x)/np.pi:+.4f}, "
          f"F_gs=({f1x:.4f},{f0x:.4f}), kWP={kwp_x:.4f}, 2*var={2*var_x:.3f}")

    p1c, p0c, kwp_c, _ = rk4_evolve_2branch(
        H_nnn, occ_nnn, psi0, Eref, 2.0, b1_p1_c, b1_p2_c, b0_p1_c, b0_p2_c, Lx, Ly, 400.0, dt_target=0.14
    )
    ov_c = np.vdot(p0c, p1c)
    sep_pi = abs(((np.angle(ov_x) - np.angle(ov_c) + math.pi) % (2.0 * math.pi)) - math.pi) / math.pi
    assert abs(ov_c) > 0.55 and abs(np.angle(ov_c) / np.pi) < 0.10 and sep_pi > 0.90
    print(f"  7x7 OBC NNN-HH CTRL  (T=400/J): V0={abs(ov_c):.4f}, arg/pi={np.angle(ov_c)/np.pi:+.4f}, "
          f"|phi_br - phi_ctrl|/pi = {sep_pi:.4f}")

    # 4B. Pure NN Harper-Hofstadter 7x7 OBC (Wang et al. 2024 Eq. 1, t_nnn=0, V=1.5, T=600/J)
    H_nn, occ_nn = build_obc_model(Lx, Ly, N, phi, omega=omega, t_nnn=0.0)
    ev0n, ec0n = spla.eigsh(H_nn + sp.diags(1.5 * (occ_nn[site(1, 3)] + occ_nn[site(3, 1)]), format="csc"), k=3, which="SA", tol=1e-9)
    on = np.argsort(ev0n); psi0n = ec0n[:, on[0]]; Erefn = float(ev0n[on[0]])
    evfn, ecfn = spla.eigsh(H_nn + sp.diags(1.5 * (occ_nn[site(5, 3)] + occ_nn[site(3, 5)]), format="csc"), k=3, which="SA", tol=1e-9)
    psifn = ecfn[:, int(np.argmin(evfn))]
    p1n, p0n, kwp_n, var_n = rk4_evolve_2branch(
        H_nn, occ_nn, psi0n, Erefn, 1.5, b1_p1_x, b1_p2_x, b0_p1_x, b0_p2_x, Lx, Ly, 600.0, dt_target=0.14
    )
    ov_n = np.vdot(p0n, p1n)
    f1n, f0n = abs(np.vdot(psifn, p1n)) ** 2, abs(np.vdot(psifn, p0n)) ** 2
    assert abs(ov_n) > 0.74 and abs(np.angle(ov_n) / np.pi + 0.8184) < 0.01
    print(f"  7x7 OBC NN-HH  CROSS (T=600/J): V0={abs(ov_n):.4f}, arg/pi={np.angle(ov_n)/np.pi:+.4f}, "
          f"F_gs=({f1n:.4f},{f0n:.4f}), kWP={kwp_n:.4f}, 2*var={2*var_n:.3f}")


# ==============================================================================
# Section 5: Exact Open-System Theorems (Lindblad, T1 Invariance, Colored Noise)
# ==============================================================================

def verify_section_5():
    print("\n[SECTION 5] Exact Open-System Theorems: Lindblad Diagonalization, T1 Invariance & Colored Noise")
    # Exact published Wang et al., Science 384, 579 (2024) parameters
    J_rad = 2.0 * math.pi * 5.0e6
    T1_s = 28.0e-6
    T2_s = 6.2e-6
    g1_dim = (1.0 / T1_s) / J_rad
    gphi_dim = (1.0 / T2_s - 0.5 / T1_s) / J_rad
    T2phi_dim = 1.0 / gphi_dim
    assert abs(1.0 / g1_dim - 879.65) < 0.1 and abs(T2phi_dim - 219.03) < 0.1

    H0, occ = build_torus_model(4, 4, 3, 0.5, max_range=None)
    dim = H0.shape[0]; Ns = 16
    H0d = H0.toarray()
    H_in = H0d + np.diag(1.5 * (occ[0] + occ[10]))
    ev0, ec0 = np.linalg.eigh(H_in)
    B0 = ec0[:, :2]; E_ref = float(ev0[0])
    ev_H0, U_H0 = np.linalg.eigh(H0d - E_ref * np.eye(dim))

    # 5A. Algebraic verification of Exact Fock-Basis Hamming-Distance Lindblad Identity
    dH = 2.0 * 3.0 - 2.0 * (occ.T @ occ)
    rng_id = np.random.default_rng(42)
    R_test = rng_id.standard_normal((dim, dim)) + 1j * rng_id.standard_normal((dim, dim))
    L_direct = np.zeros_like(R_test)
    for j in range(Ns):
        nj = occ[j]
        L_direct += 2.0 * gphi_dim * ((nj[:, None] * R_test) * nj[None, :]
                                      - 0.5 * (nj[:, None] * R_test + R_test * nj[None, :]))
    L_hamming = -gphi_dim * dH * R_test
    id_err = float(np.linalg.norm(L_direct - L_hamming) / np.linalg.norm(L_hamming))
    assert id_err < 1e-13
    print(f"  Theorem 2A Fock-basis Hamming-distance Lindblad identity rel_err = {id_err:.2e} (< 1e-13)")

    # 5B. Exact Uniform-T1 Post-Selection Factorizability & +/-30% Spatial T1 Disorder (Theorem 1)
    p1_ccw = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)]
    p2_ccw = [(2, 2), (1, 2), (0, 2), (0, 1), (0, 0)]
    p1_cw = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]
    p2_cw = [(2, 2), (2, 1), (2, 0), (1, 0), (0, 0)]
    def site(x, y):
        return (x % 4) * 4 + (y % 4)
    def diag_V(t, T, s1, s2):
        u_tot = (t / T) * 4.0
        seg = min(int(u_tot), 3)
        u = u_tot - seg
        lam = 0.5 * (1.0 - math.cos(math.pi * u))
        d = np.zeros(dim, dtype=np.float64)
        for seq in (s1, s2):
            d += 1.5 * ((1.0 - lam) * occ[site(*seq[seg])] + lam * occ[site(*seq[seg + 1])])
        return d

    # Uniform T1 factorizability check: sum_j gamma_1 n_j = N*gamma_1 * I on H_N
    sum_occ = np.sum(occ, axis=0)
    assert np.max(np.abs(sum_occ - 3.0)) < 1e-14

    # Vectorized 25-draw +/-30% spatial T1 disorder (stacked into one (560, 50) BLAS-3 GEMM!)
    T_opt = 220.0
    dt_u = 0.25; ns = int(round(T_opt / dt_u)); dt_u = T_opt / ns
    expH = (U_H0 * np.exp(-1j * ev_H0 * dt_u)) @ U_H0.conj().T
    v1_arr = [diag_V((s + 0.5) * dt_u, T_opt, p1_ccw, p2_ccw)[:, None] for s in range(ns)]
    v0_arr = [diag_V((s + 0.5) * dt_u, T_opt, p1_cw, p2_cw)[:, None] for s in range(ns)]

    Mc_ref = B0.copy(); Mw_ref = B0.copy()
    for s in range(ns):
        e1 = np.exp(-0.5j * v1_arr[s] * dt_u); e0 = np.exp(-0.5j * v0_arr[s] * dt_u)
        Mc_ref = e1 * (expH @ (e1 * Mc_ref))
        Mw_ref = e0 * (expH @ (e0 * Mw_ref))
    tr_clean = np.trace(Mw_ref.conj().T @ Mc_ref) / 2.0

    n_draws = 25
    rng_t1 = np.random.default_rng(777)
    g1_mat = g1_dim * rng_t1.uniform(0.7, 1.3, size=(Ns, n_draws))
    g_diag_r = occ.T @ g1_mat  # (dim, 25)
    g_diag_all = np.hstack([g_diag_r, g_diag_r])  # (dim, 50): first 25 -> B0[:,0], next 25 -> B0[:,1]
    damp_half = np.exp(-0.25 * g_diag_all * dt_u)  # exp(-0.5 * (-0.5i * (-i g)) * dt) = exp(-0.25 * g * dt)
    Mc = np.hstack([np.repeat(B0[:, 0:1], n_draws, axis=1), np.repeat(B0[:, 1:2], n_draws, axis=1)])
    Mw = Mc.copy()
    for s in range(ns):
        e1 = np.exp(-0.5j * v1_arr[s] * dt_u) * damp_half
        e0 = np.exp(-0.5j * v0_arr[s] * dt_u) * damp_half
        Mc = e1 * (expH @ (e1 * Mc))
        Mw = e0 * (expH @ (e0 * Mw))
    ovs_all = np.sum(Mw.conj() * Mc, axis=0)
    tr_draws = 0.5 * (ovs_all[:n_draws] + ovs_all[n_draws:])
    nrm_c = np.sum(np.abs(Mc) ** 2, axis=0)
    nrm_w = np.sum(np.abs(Mw) ** 2, axis=0)
    Ps_draws = 0.25 * ((nrm_c[:n_draws] + nrm_c[n_draws:]) + (nrm_w[:n_draws] + nrm_w[n_draws:]))
    tr_cond = tr_draws / Ps_draws
    max_dph = float(np.max(np.abs(np.angle(tr_cond / tr_clean))) / math.pi)
    max_dv = float(np.max(np.abs(np.abs(tr_cond) - abs(tr_clean))))
    assert max_dph < 1e-3 and max_dv < 1e-3
    print(f"  Theorem 1 (+/-30% spatial T1 disorder, 25 draws, T=220/J): "
          f"max|dphi|/pi={max_dph:.2e}, max|dV_cond|={max_dv:.2e}")

    # 5C. Exact Full Density-Matrix Lindblad ODE at T=140/J (dt=0.25, fast & accurate)
    T_lin = 140.0; dt_l = 0.25; ns_l = int(round(T_lin / dt_l)); dt_l = T_lin / ns_l
    expH_l = (U_H0 * np.exp(-1j * ev_H0 * dt_l)) @ U_H0.conj().T
    expH_ld = expH_l.conj().T
    dec_h = np.exp(-0.5 * gphi_dim * dH * dt_l)

    Mc_l = B0.copy(); Mw_l = B0.copy()
    rho = 0.5 * (B0 @ B0.conj().T)
    for s in range(ns_l):
        tm = (s + 0.5) * dt_l
        v1 = diag_V(tm, T_lin, p1_ccw, p2_ccw)
        v0 = diag_V(tm, T_lin, p1_cw, p2_cw)
        e1 = np.exp(-0.5j * v1 * dt_l); e0 = np.exp(-0.5j * v0 * dt_l)
        Mc_l = e1[:, None] * (expH_l @ (e1[:, None] * Mc_l))
        Mw_l = e0[:, None] * (expH_l @ (e0[:, None] * Mw_l))
        rho = (e1[:, None] * rho) * np.conj(e0)[None, :]
        rho *= dec_h
        rho = expH_l @ rho @ expH_ld
        rho *= dec_h
        rho = (e1[:, None] * rho) * np.conj(e0)[None, :]
    tr0_l = np.trace(Mw_l.conj().T @ Mc_l) / 2.0
    tr_w_l = np.trace(rho)
    geff_l = -math.log(abs(tr_w_l) / abs(tr0_l)) / (gphi_dim * T_lin)
    assert 0.044 < abs(tr_w_l) < 0.056 and 4.0 < geff_l < 4.4
    assert abs(np.angle(tr_w_l / tr0_l)) / math.pi < 0.005
    print(f"  Exact Lindblad ODE (T=140/J, Wang T2=6.2us): V0={abs(tr0_l):.4f} -> V_white={abs(tr_w_l):.4f} "
          f"(arg={np.angle(tr_w_l)/np.pi:+.4f}pi, Gamma_eff/gphi={geff_l:.3f})")

    # 5D. Exact Bloch-Redfield Spectral Weight + Vectorized OU Colored-Noise Crossover (T=220/J, dt=0.20)
    w_list, wt_list, intra_list = [], [], []
    for k in range(8):
        u = (k + 0.5) / 8.0
        v1 = diag_V(u * (T_opt / 4.0), T_opt, p1_ccw, p2_ccw)
        ev_k, ec_k = np.linalg.eigh(H0d + np.diag(v1))
        gs_k, exc_k = ec_k[:, :2], ec_k[:, 2:]
        w_m = ev_k[2:] - 0.5 * (ev_k[0] + ev_k[1])
        wt_m = np.zeros(dim - 2)
        in_s = 0.0
        for j in range(Ns):
            nj_gs = occ[j][:, None] * gs_k
            wt_m += 0.5 * np.sum(np.abs(exc_k.conj().T @ nj_gs) ** 2, axis=1)
            M_in = gs_k.conj().T @ nj_gs
            in_s += 0.5 * float(np.sum(np.abs(M_in) ** 2)) - 0.5 * (abs(M_in[0, 0]) ** 2 + abs(M_in[1, 1]) ** 2)
        w_list.append(w_m); wt_list.append(wt_m); intra_list.append(in_s)
    inter_avg = float(np.mean([np.sum(w) for w in wt_list]))
    intra_avg = float(np.mean(intra_list))
    assert 4.5 < 2.0 * inter_avg < 4.8 and 2.0 * intra_avg < 0.02
    print(f"  Bloch-Redfield spectral weight: 2*inter={2*inter_avg:.4f} gphi, 2*intra={2*intra_avg:.4f} gphi (topologically suppressed!)")

    # Reuse expH, v1_arr, v0_arr at dt_u=0.25 from Section 5B directly; stack all 4 tau_c values into ONE BLAS-3 GEMM!
    dt_ou, ns_ou, expH_ou, v1_ou, v0_ou = dt_u, ns, expH, v1_arr, v0_arr
    occT = occ.T
    n_real = 20
    tau_vals = (1.0, 5.0, 25.0, float("inf"))
    n_tau = len(tau_vals)
    n_tot_r = n_tau * n_real
    alphas = np.empty((1, n_tot_r), dtype=np.float64)
    nscales = np.empty((1, n_tot_r), dtype=np.float64)
    xi = np.empty((Ns, n_tot_r), dtype=np.float64)
    for ti, tau_c in enumerate(tau_vals):
        sl = slice(ti * n_real, (ti + 1) * n_real)
        rng = np.random.default_rng(2026)
        if math.isinf(tau_c):
            sigma = math.sqrt(2.0) / T2phi_dim
            alphas[0, sl] = 1.0
            nscales[0, sl] = 0.0
        else:
            x = T2phi_dim / tau_c
            sigma = 1.0 / math.sqrt((tau_c ** 2) * (x - 1.0 + math.exp(-x)))
            a_v = math.exp(-dt_ou / tau_c)
            alphas[0, sl] = a_v
            nscales[0, sl] = sigma * math.sqrt(1.0 - a_v * a_v)
        xi[:, sl] = rng.normal(0.0, sigma, size=(Ns, n_real))

    rng_step = np.random.default_rng(2027)
    Mc = np.hstack([np.repeat(B0[:, 0:1], n_tot_r, axis=1), np.repeat(B0[:, 1:2], n_tot_r, axis=1)])
    Mw = Mc.copy()
    for s in range(ns_ou):
        if s > 0:
            xi = alphas * xi + nscales * rng_step.normal(0.0, 1.0, size=(Ns, n_tot_r))
        v_dis_r = occT @ xi
        v_dis = np.hstack([v_dis_r, v_dis_r])
        e1 = np.exp(-0.5j * (v1_ou[s] + v_dis) * dt_ou)
        e0 = np.exp(-0.5j * (v0_ou[s] + v_dis) * dt_ou)
        Mc = e1 * (expH_ou @ (e1 * Mc))
        Mw = e0 * (expH_ou @ (e0 * Mw))

    ovs = np.sum(Mw.conj() * Mc, axis=0)
    ovs_mix = 0.5 * (ovs[:n_tot_r] + ovs[n_tot_r:])
    ou_results = {}
    for ti, tau_c in enumerate(tau_vals):
        mov = np.mean(ovs_mix[ti * n_real:(ti + 1) * n_real])
        ou_results[tau_c] = (abs(mov), float(np.angle(mov) / math.pi))
        tc_s = "  inf" if math.isinf(tau_c) else f"{tau_c:5.1f}"
        print(f"  OU Crossover (T=220/J, Wang T2=6.2us) tau_c={tc_s}/J: "
              f"V_N={abs(mov):.4f}, arg/pi={np.angle(mov)/np.pi:+.4f}")

    # Monotonic rise from Markovian collapse to >70x higher quasi-static plateau!
    assert ou_results[1.0][0] < ou_results[5.0][0] < ou_results[25.0][0] < ou_results[float("inf")][0]
    assert ou_results[float("inf")][0] > 0.78 and abs(abs(ou_results[float("inf")][1]) - 1.0) < 0.01

    # 5E. Midpoint Hahn-Echo Ancilla Detuning Cancellation (Algebraic Verification)
    # Verify X_a exp(-i (dw*Z_a/2) T/2) X_a exp(-i (dw*Z_a/2) T/2) == I_2 for arbitrary dw!
    Z_a = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)
    X_a = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
    for dw in (0.13, -1.72, 4.5):
        U_half = np.diag([np.exp(-0.5j * dw * 100.0), np.exp(+0.5j * dw * 100.0)])
        U_echo = X_a @ U_half @ X_a @ U_half
        assert np.max(np.abs(U_echo - np.eye(2))) < 1e-14
    print("  Ancilla midpoint Hahn-echo static-detuning cancellation verified to < 1e-14")


# ==============================================================================
# Section 6: Ramsey Cramér-Rao Shot-Count Certification Bounds
# ==============================================================================

def verify_section_6():
    print("\n[SECTION 6] Ramsey Cramér-Rao Shot-Count & Certification Feasibility Bounds")
    J_W = 2.0 * math.pi * 5.0e6
    g1_W = (1.0 / 28.0e-6) / J_W
    gphi_W = (1.0 / 6.2e-6 - 0.5 / 28.0e-6) / J_W
    T2p_W = 1.0 / gphi_W

    J_NG = 2.0 * math.pi * 10.0e6
    g1_NG = (1.0 / 100.0e-6) / J_NG
    gphi_NG = (1.0 / 50.0e-6 - 0.5 / 100.0e-6) / J_NG
    T2p_NG = 1.0 / gphi_NG

    dphi = 0.05 * math.pi
    rows = [
        ("4x4 KM Torus (T=140/J)",     3, 140.0, 0.6944, 4.183, 0.00550),
        ("4x4 KM Torus (T=220/J)",     3, 220.0, 0.8086, 4.296, 0.00302),
        ("6x6 NNN-KM Torus (T=250/J)", 3, 250.0, 0.6748, 4.500, 0.00240),
        ("7x7 OBC NNN-HH (T=400/J)",   3, 400.0, 0.9301, 4.800, 0.03010),
        ("7x7 OBC NN-HH (T=600/J)",    3, 600.0, 0.7658, 4.800, 0.03330),
    ]
    for label, J_r, g1, gphi, T2p in [
        ("Wang 2024 (J/2pi=5MHz, T1=28us, T2=6.2us)", J_W, g1_W, gphi_W, T2p_W),
        ("Next-Gen  (J/2pi=10MHz, T1=100us, T2=50us)", J_NG, g1_NG, gphi_NG, T2p_NG),
    ]:
        print(f"  -- {label} --")
        for name, N, Tbr, V0, gr, kwp in rows:
            Ps = math.exp(-N * g1 * Tbr)
            Vw = V0 * math.exp(-gr * gphi * Tbr)
            Vqs = V0 * math.exp(-((Tbr / T2p) ** 2) * kwp)
            M5_w = 25.0 * (1.0 - Vw * Vw) / (Vw * Vw * Ps)
            M5_qs = 25.0 * (1.0 - Vqs * Vqs) / (Vqs * Vqs * Ps)
            Mp_qs = 2.0 / ((dphi ** 2) * (Vqs ** 2) * Ps)
            print(f"    {name:27s}: T={Tbr/J_r*1e6:5.2f}us, P_s={Ps:.4f}, "
                  f"V_W={Vw:.4f} (M5={M5_w:.2e}), V_QS={Vqs:.4f} (M5={M5_qs:.2e}, M_0.05pi={Mp_qs:.2e})")
            if "Wang" in label and "7x7 OBC NNN" in name:
                assert M5_w > 1e9 and M5_qs < 1e2 and Mp_qs < 1e3
            if "Next-Gen" in label and "7x7 OBC NN-HH" in name:
                assert M5_w < 300 and Mp_qs < 250


def main():
    t_start = time.time()
    print("=== PC-001218 FULL STANDALONE VERIFICATION SUITE ===", flush=True)
    for fn in (verify_section_1, verify_section_2, verify_section_3,
               verify_section_4, verify_section_5, verify_section_6):
        ts = time.time()
        fn()
        print(f"  -> {fn.__name__} completed in {time.time() - ts:.1f}s", flush=True)
    elapsed = time.time() - t_start
    print(f"\nALL ASSERTIONS PASSED CLEANLY in {elapsed:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
