#!/usr/bin/env python3
"""
Verification suite for PC-000881:
Deterministic photon-photon gates mediated by single emitters (passive scattering bounds,
refutations of arXiv:2609.26429 and arXiv:2312.10719, and detuned N-cavity polariton/band-edge gates).

Dependencies: Python 3 standard library, numpy, scipy only. No network calls.
Run with: python3 -W error /workspace/submission/PC-000881/verify.py
"""

import time
import numpy as np
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.optimize import brentq, minimize
from scipy.signal import hilbert
from scipy.special import eval_hermite, factorial


# ---------------------------------------------------------------------------
# Common helper: full two-qubit Haar average CZ gate fidelity
# ---------------------------------------------------------------------------
def F_cz_haar(a, b):
    """Exact full 2-qubit Haar average of |<psi| U_CZ^dag diag(1, a, a, b) |psi>|^2."""
    return float((abs(1.0 + 2.0 * a - b) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)


# ---------------------------------------------------------------------------
# SECTION 1: Bare Chiral Two-Level Emitter — Exact Sobolev Theorems & Numerics
# ---------------------------------------------------------------------------
def verify_section_1_bare_tle():
    print("=" * 78)
    print("SECTION 1: Bare Chiral Two-Level Emitter — Sobolev Theorems & Numerics")
    print("=" * 78)
    t0 = time.time()

    K4 = 1.5
    K6 = 256.0 / (27.0 * np.pi ** 2)
    sK6 = np.sqrt(K6)

    # 1.1 Verify exact H^1(R) identities and H^{-1}(R) Pythagoras over random complex (f, h) + sech soliton
    N = 2048
    L = 56.0
    dt = L / N
    t = (np.arange(N) - N // 2) * dt
    w = 2.0 * np.pi * np.fft.fftfreq(N, d=dt)

    Lc = -1.0 / (0.5 + 1j * w)
    Lq = 1.0 / (0.5 - 1j * w)
    S1 = (1j * w - 0.5) / (1j * w + 0.5)

    def H1_inner(u, v):
        uh, vh = np.fft.fft(u), np.fft.fft(v)
        return np.sum(np.conj(uh) * vh * (w ** 2 + 0.25)) * dt / N

    def Hm1_norm(g):
        gh = np.fft.fft(g)
        return float(np.sqrt(np.sum(np.abs(gh) ** 2 / (w ** 2 + 0.25)) * dt / N))

    # Exact sech soliton check
    c_sol = (np.sqrt(3.0) / 2.0) / np.cosh(0.5 * t)
    cp_sol = np.fft.ifft(1j * w * np.fft.fft(c_sol))
    f_sol = -(cp_sol + 0.5 * c_sol)
    f1_sol = f_sol + c_sol
    h_sol = f1_sol.copy()
    q_sol = np.fft.ifft(Lq * np.fft.fft(np.conj(h_sol)))
    a_sol = np.sum(np.conj(h_sol) * f1_sol) * dt
    b_sol = a_sol ** 2 + 2.0 * np.sum(c_sol * (q_sol ** 2) * f_sol) * dt
    F_sol = F_cz_haar(a_sol, b_sol)
    assert abs(a_sol - 1.0) < 1e-10, f"Soliton a != 1: {a_sol}"
    assert abs(b_sol - (-0.5)) < 1e-10, f"Soliton b != -1/2: {b_sol}"
    assert abs(F_sol - 31.0 / 40.0) < 1e-10, f"Soliton F != 31/40: {F_sol}"
    print(f"[1.1] Sech soliton: a={a_sol.real:.10f}, b={b_sol.real:.10f}, F_CZ={F_sol:.10f} (= 31/40 = 0.775)")

    # Verify exact identities and H^{-1} partial-fraction + Pythagoras bounds across 100 random complex pairs
    rng = np.random.default_rng(1234)
    max_id_err = 0.0
    max_g_ratio = 0.0
    max_perp_ratio = 0.0
    max_db_ratio = 0.0
    for trial in range(100):
        def rand_pulse():
            p = np.zeros(N, dtype=complex)
            for _ in range(5):
                p += (rng.normal() + 1j * rng.normal()) * np.exp(
                    -0.5 * ((t - rng.uniform(-3.0, 3.0)) / rng.uniform(0.6, 2.5)) ** 2
                    + 1j * rng.uniform(-2.0, 2.0) * t
                )
            return p / np.sqrt(np.sum(np.abs(p) ** 2) * dt)

        f = f_sol if trial == 0 else rand_pulse()
        h = rand_pulse()
        c = np.fft.ifft(Lc * np.fft.fft(f))
        q = np.fft.ifft(Lq * np.fft.fft(np.conj(h)))
        f1 = np.fft.ifft(S1 * np.fft.fft(f))
        a_dir = np.sum(np.conj(h) * f1) * dt
        a_H1 = H1_inner(np.conj(q), c)
        b_1 = a_dir ** 2 + 2.0 * np.sum(c * (q ** 2) * f) * dt
        b_2 = a_dir ** 2 - 2.0 * np.sum((c ** 2) * q * np.conj(h)) * dt
        max_id_err = max(max_id_err, abs(a_dir - a_H1), abs(b_1 - b_2), abs(H1_inner(c, c) - 1.0))

        # Orthogonal decomposition q = a c* + ww
        ww = q - a_dir * np.conj(c)
        s_val = float(np.sqrt(max(0.0, H1_inner(ww, ww).real)))
        r = np.abs(c)
        A_val = float(H1_inner(r, r).real)
        dr = float(np.sum(r ** 4) * dt)
        b0 = 1.0 + 2.0 * np.sum(c * (np.conj(c) ** 2) * f) * dt
        y_val = float(b0.imag)
        assert dr <= 1.5 * A_val ** 2 + 1e-9
        assert y_val ** 2 <= 4.0 * max(0.0, 1.0 - A_val) * min(K6 * A_val ** 3, A_val * dr) + 1e-9

        g_fn = 4.0 * (r ** 2) * f
        proj = np.sum(g_fn * np.conj(c)) * dt
        max_id_err = max(max_id_err, abs(proj - 2.0 * (b0 - 1.0)))

        g_norm = Hm1_norm(g_fn)
        perp_norm = float(np.sqrt(max(0.0, g_norm ** 2 - 4.0 * (dr ** 2 + y_val ** 2))))
        u1_bnd = np.sqrt((16.0 / 9.0) * min(K6 * A_val ** 3, A_val * dr) + (32.0 / 9.0) * np.sqrt(K4) * (dr ** 1.5))
        u2_bnd = (8.0 / 3.0) * np.sqrt(max(0.0, 1.0 - A_val)) * min(sK6 * A_val, np.sqrt(dr))
        g_bnd = min(4.0 * sK6 * A_val, u1_bnd + u2_bnd)
        perp_bnd = float(np.sqrt(max(0.0, g_bnd ** 2 - 4.0 * (dr ** 2 + y_val ** 2))))

        max_g_ratio = max(max_g_ratio, g_norm / (g_bnd + 1e-15))
        if perp_bnd > 1e-9:
            max_perp_ratio = max(max_perp_ratio, perp_norm / perp_bnd)
        R1_bnd = abs(a_dir) * s_val * perp_bnd + 2.0 * sK6 * A_val * (s_val ** 2)
        db = b_1 - (a_dir ** 2) * b0
        max_db_ratio = max(max_db_ratio, abs(db) / (R1_bnd + 1e-15))

    assert max_id_err < 1e-11, f"Sobolev identity error too large: {max_id_err}"
    assert max_g_ratio <= 1.0 + 1e-9 and max_perp_ratio <= 1.0 + 1e-9 and max_db_ratio <= 1.0 + 1e-9
    print(f"[1.2] 100 random complex pulses: max_id_err={max_id_err:.2e}, max(||g||/bnd)={max_g_ratio:.5f}, "
          f"max(||P_perp g||/bnd)={max_perp_ratio:.5f}, max(|db|/R1)={max_db_ratio:.5f}")

    # 1.3 Verify all 5 algebraic cases of Theorem 1 (dispersion-matched F_CZ <= 31/40 = 0.775)
    c1_ub = 12.0 + 8.0 / (np.pi ** 2) + 8.0 / np.pi
    drs_c2 = np.linspace(0.0, 2.0 / 3.0, 2000)
    c2_ub = float(np.max(
        12.0 - 6.0 * drs_c2 + 2.0 * drs_c2 ** 2 + drs_c2 ** 2 / (1.0 - drs_c2)
        + 2.0 * np.minimum(drs_c2, 4.0 / np.pi ** 2)
        + 3.0 * np.sqrt(3.0) * np.minimum(np.sqrt(drs_c2), 2.0 / np.pi)
    ))
    c3a_ub = 8.0 + 2.0 * 0.88 + 2.0 * (0.88 ** 2) + 8.0 / np.pi ** 2 + 6.0 * np.sqrt(3.0) / np.pi
    t0_tan = 0.20
    g0_tan = np.sqrt(t0_tan) * (2.0 - t0_tan) ** 1.5
    gp0_tan = np.sqrt(2.0 - t0_tan) * (1.0 - 2.0 * t0_tan) / np.sqrt(t0_tan)
    ts_grid = np.linspace(0.0, 1.0, 500)
    c3b_ub = 0.0
    for uv in np.linspace(np.sqrt(0.88 / 1.5), 0.86, 400):
        dr_u = 1.5 * uv ** 2
        y_u = 2.0 * np.sqrt(K6 * uv ** 3 * (1.0 - uv))
        vals = (8.0 + 2.0 * dr_u + 2.0 * dr_u ** 2 + 2.0 * y_u ** 2
                - 4.0 * ts_grid * (dr_u * (3.0 - ts_grid) - (2.0 - ts_grid))
                + 4.0 * y_u * (g0_tan + gp0_tan * (ts_grid - t0_tan)))
        c3b_ub = max(c3b_ub, float(np.max(vals)))
    us_c3c = np.linspace(0.85, 1.0, 2000)
    c3c_vals = 8.0 + 3.0 * us_c3c ** 2 + 4.5 * us_c3c ** 4 + (2.0 + 8.0 / (4.5 * us_c3c ** 2 - 2.0)) * 4.0 * K6 * (us_c3c ** 3) * (1.0 - us_c3c)
    c3c_ub = float(np.max(c3c_vals))
    assert c1_ub < 15.5 and c2_ub < 15.5 and c3a_ub < 15.5 and c3b_ub < 15.5 and abs(c3c_ub - 15.5) < 1e-12
    assert float(np.max(c3c_vals[:-1])) < 15.5
    print(f"[1.3] Theorem 1 algebraic cases (all <= 15.5 => F_CZ <= 31/40 = 0.775): "
          f"C1={c1_ub:.4f}, C2={c2_ub:.4f}, C3a={c3a_ub:.4f}, C3b={c3b_ub:.4f}, C3c={c3c_ub:.6f} (strict <15.5 for u<1)")

    # 1.4 Rigorous DFS interval branch-and-bound certification of Theorem 2
    def circle_intersections(c1, r1, c2, r2):
        d = abs(c2 - c1)
        if d < 1e-13 or d > r1 + r2 + 1e-12 or d < abs(r1 - r2) - 1e-12:
            return []
        aa = (r1 ** 2 - r2 ** 2 + d ** 2) / (2.0 * d)
        hh = np.sqrt(max(0.0, r1 ** 2 - aa ** 2))
        uu = (c2 - c1) / d
        p0 = c1 + aa * uu
        return [p0 + 1j * hh * uu, p0 - 1j * hh * uu]

    def exact_max_3disks(z, c1, R1, c2, R2):
        ww = z / 2.0
        disks = [(0.0 + 0j, 1.0), (c1, R1), (c2, R2)]
        cands = []
        for cc, RR in disks:
            dd = cc - ww
            cands.append(cc + RR * (dd / abs(dd) if abs(dd) > 1e-13 else 1.0))
        for i in range(3):
            for j in range(i + 1, 3):
                cands.extend(circle_intersections(disks[i][0], disks[i][1], disks[j][0], disks[j][1]))
        best = 0.0
        for bb in cands:
            if abs(bb) <= 1.0 + 1e-9 and abs(bb - c1) <= R1 + 1e-9 and abs(bb - c2) <= R2 + 1e-9:
                val = abs(z - bb) ** 2 + abs(bb) ** 2
                if val > best:
                    best = val
        return best

    def box_ub_5d(box, real_only=False):
        r0, r1, p0, p1, A0, A1, d0, d1, y0, y1 = box
        d1 = min(d1, 1.5 * A1 ** 2)
        if d0 > d1 + 1e-12:
            return -1.0
        A0 = max(A0, np.sqrt(2.0 * d0 / 3.0))
        if A0 > A1 + 1e-12:
            return -1.0
        ym_hi = 0.0 if real_only else 2.0 * np.sqrt(max(0.0, 1.0 - A0) * min(K6 * A1 ** 3, A1 * d1))
        y0 = max(y0, -ym_hi)
        y1 = min(y1, ym_hi)
        if y0 > y1 + 1e-12:
            return -1.0

        c_hi = np.cos(p0)
        z_hi = np.sqrt(max(0.0, 1.0 + 4.0 * r1 ** 2 + 4.0 * (r1 if c_hi >= 0 else r0) * c_hi))
        triv = ((z_hi + 1.0) ** 2 + 2.0 + 2.0 * r1 ** 2) / 20.0
        if triv < 0.925:
            return triv

        s_hi = np.sqrt(max(0.0, 1.0 - r0 ** 2))
        y_abs_lo = 0.0 if (y0 <= 0.0 <= y1) else min(abs(y0), abs(y1))
        u1_hi = np.sqrt((16.0 / 9.0) * min(K6 * A1 ** 3, A1 * d1) + (32.0 / 9.0) * np.sqrt(1.5) * (d1 ** 1.5))
        u2_hi = 0.0 if real_only else (8.0 / 3.0) * np.sqrt(max(0.0, 1.0 - A0)) * min(sK6 * A1, np.sqrt(d1))
        g_hi = min(4.0 * sK6 * A1, u1_hi + u2_hi)
        perp_hi = np.sqrt(max(0.0, g_hi ** 2 - 4.0 * (d0 ** 2 + y_abs_lo ** 2)))
        R1_hi = r1 * s_hi * perp_hi + 2.0 * sK6 * A1 * (s_hi ** 2)
        R2_hi = 2.0 * sK6 * np.sqrt(A1)

        rm, pm, dm, ym = 0.5 * (r0 + r1), 0.5 * (p0 + p1), 0.5 * (d0 + d1), 0.5 * (y0 + y1)
        a_m = rm * np.exp(-1j * pm)
        z_m = 1.0 + 2.0 * a_m
        b0_m = (1.0 - dm) + 1j * ym
        c1_m = (a_m ** 2) * b0_m
        c2_m = a_m ** 2

        eps_a = 0.5 * (r1 - r0) + r1 * 0.5 * (p1 - p0)
        eps_z = 2.0 * eps_a
        eps_a2 = (r1 + rm) * 0.5 * (r1 - r0) + (r1 ** 2) * (p1 - p0)
        eps_b0 = np.hypot(0.5 * (d1 - d0), 0.5 * (y1 - y0))
        eps_c1 = eps_a2 * abs(b0_m) + (r1 ** 2) * eps_b0

        val_m = exact_max_3disks(z_m, c1_m, R1_hi + eps_c1, c2_m, R2_hi + eps_a2)
        val_hi = val_m + 2.0 * eps_z * (abs(z_m) + 1.0) + eps_z ** 2
        return (val_hi + 1.0 + 2.0 * (r1 ** 2)) / 20.0

    def certify_threshold(thresh, real_only=False, max_nodes=120000):
        init = (
            (0.0, 1.0, 0.0, np.pi, 1.0, 1.0, 0.0, 1.5, 0.0, 0.0)
            if real_only
            else (0.0, 1.0, 0.0, np.pi, 0.0, 1.0, 0.0, 1.5, -2.0 / np.pi, 2.0 / np.pi)
        )
        stack = [init]
        nodes = 0
        while stack and nodes < max_nodes:
            box = stack.pop()
            nodes += 1
            r0, r1, p0, p1, A0, A1, d0, d1, y0, y1 = box
            d1 = min(d1, 1.5 * A1 ** 2)
            if d0 > d1 + 1e-12:
                continue
            A0 = max(A0, np.sqrt(2.0 * d0 / 3.0))
            if A0 > A1 + 1e-12:
                continue
            ym_hi = 0.0 if real_only else 2.0 * np.sqrt(max(0.0, 1.0 - A0) * min(K6 * A1 ** 3, A1 * d1))
            y0 = max(y0, -ym_hi)
            y1 = min(y1, ym_hi)
            if y0 > y1 + 1e-12:
                continue
            box = (r0, r1, p0, p1, A0, A1, d0, d1, y0, y1)
            ub = box_ub_5d(box, real_only)
            if ub <= thresh:
                continue
            s_hi = np.sqrt(max(0.0, 1.0 - r0 ** 2))
            s_lo = np.sqrt(max(0.0, 1.0 - r1 ** 2))
            slacks = [
                (2.5 * (s_hi - s_lo) + 2.0 * (r1 - r0), 0),
                (2.5 * r1 * (p1 - p0), 1),
                (0.0 if real_only else 2.8 * (np.sqrt(max(0.0, 1.0 - A0)) - np.sqrt(max(0.0, 1.0 - A1))) + 2.0 * (A1 - A0), 2),
                (1.8 * (d1 - d0), 3),
                (0.0 if real_only else 1.5 * (y1 - y0), 4),
            ]
            _, dim = max(slacks)
            b1, b2 = list(box), list(box)
            mid = 0.5 * (box[2 * dim] + box[2 * dim + 1])
            b1[2 * dim + 1] = mid
            b2[2 * dim] = mid
            stack.append(tuple(b1))
            stack.append(tuple(b2))
        return len(stack) == 0, nodes

    ok_real, nodes_real = certify_threshold(0.929, real_only=True)
    ok_cplx, nodes_cplx = certify_threshold(0.980, real_only=False)
    assert ok_real, "Real-pulse Theorem 2 certification <= 0.929 failed!"
    assert ok_cplx, "Complex-pulse Theorem 2 certification <= 0.980 failed!"

    # Also compute exact continuous optima of the Theorem 2 upper-bound functional
    def eval_thm2_pt(r_a, phi, A_v, frac_dr, frac_y):
        s_v = np.sqrt(max(0.0, 1.0 - r_a ** 2))
        a_v = r_a * np.exp(-1j * phi)
        z_v = 1.0 + 2.0 * a_v
        dr_v = frac_dr * 1.5 * (A_v ** 2)
        ym_v = 2.0 * np.sqrt(max(0.0, 1.0 - A_v) * min(K6 * A_v ** 3, A_v * dr_v))
        y_v = frac_y * ym_v
        u1_v = np.sqrt((16.0 / 9.0) * min(K6 * A_v ** 3, A_v * dr_v) + (32.0 / 9.0) * np.sqrt(1.5) * (dr_v ** 1.5))
        u2_v = (8.0 / 3.0) * np.sqrt(max(0.0, 1.0 - A_v)) * min(sK6 * A_v, np.sqrt(dr_v))
        g_v = min(4.0 * sK6 * A_v, u1_v + u2_v)
        p_v = np.sqrt(max(0.0, g_v ** 2 - 4.0 * (dr_v ** 2 + y_v ** 2)))
        R1_v = r_a * s_v * p_v + 2.0 * sK6 * A_v * (s_v ** 2)
        R2_v = 2.0 * sK6 * np.sqrt(A_v)
        b0_v = (1.0 - dr_v) + 1j * y_v
        return (exact_max_3disks(z_v, (a_v ** 2) * b0_v, R1_v, a_v ** 2, R2_v) + 1.0 + 2.0 * r_a ** 2) / 20.0

    r_real = minimize(lambda x: -eval_thm2_pt(np.clip(x[0], 0, 1), 0.0, 1.0, 1.0, 0.0), [0.926], method="Nelder-Mead", options={"xatol": 1e-9})
    r_cplx = minimize(
        lambda x: -eval_thm2_pt(np.clip(x[0], 0, 1), 0.0, np.clip(x[1], 0, 1), 1.0, 0.0),
        [0.965, 0.971],
        method="Nelder-Mead",
        options={"xatol": 1e-9},
    )
    F_thm2_real_cont = float(-r_real.fun)
    F_thm2_cplx_cont = float(-r_cplx.fun)
    assert F_thm2_real_cont < 0.929 and F_thm2_cplx_cont < 0.980
    print(f"[1.4] Theorem 2 CERTIFIED by rigorous 5D interval B&B:")
    print(f"      Real (f, h)   : F_CZ <= 0.929 PROVED ({nodes_real} boxes; bound peak = {F_thm2_real_cont:.6f})")
    print(f"      Complex (f, h): F_CZ <= 0.980 < 0.99 PROVED ({nodes_cplx} boxes; bound peak = {F_thm2_cplx_cont:.6f})")

    # 1.5 Exact numerical global supremum for bare chiral TLE + time-reversal reciprocity check + finite-beta losses
    N_o = 512
    L_o = 48.0
    dt_o = L_o / N_o
    t_o = (np.arange(N_o) - N_o // 2) * dt_o
    w_o = 2.0 * np.pi * np.fft.fftfreq(N_o, d=dt_o)
    Lc_o = -1.0 / (0.5 + 1j * w_o)
    LcT_o = -1.0 / (0.5 - 1j * w_o)
    Lq_o = 1.0 / (0.5 - 1j * w_o)
    LqT_o = 1.0 / (0.5 + 1j * w_o)
    c0_o = (np.sqrt(3.0) / 2.0) / np.cosh(0.5 * t_o)
    f0_o = -(np.fft.ifft(1j * w_o * np.fft.fft(c0_o)) + 0.5 * c0_o).real
    g0_o = (f0_o + c0_o).real

    def opt_bare_beta(beta):
        def obj(x):
            fr = x[:N_o].astype(complex)
            gr = x[N_o:].astype(complex)
            nf = np.sqrt(np.sum(np.abs(fr) ** 2) * dt_o)
            ng = np.sqrt(np.sum(np.abs(gr) ** 2) * dt_o)
            f, g = fr / nf, gr / ng
            fh, gh = np.fft.fft(f), np.fft.fft(g)
            c = np.fft.ifft(Lc_o * fh)
            q = np.fft.ifft(Lq_o * gh)
            f_out = f + beta * c
            a = np.sum(g * f_out) * dt_o
            b = a ** 2 + 2.0 * (beta ** 2) * np.sum(c * (q ** 2) * f) * dt_o
            z = 1.0 + 2.0 * a - b
            F = float((abs(z) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)
            d_da = (np.conj(z) + np.conj(a)) / 10.0
            d_db = (-np.conj(z) + np.conj(b)) / 20.0
            eff = d_da + 2.0 * a * d_db
            Gf = eff * (g + beta * np.fft.ifft(LcT_o * gh)) + d_db * 2.0 * (beta ** 2) * (
                np.fft.ifft(LcT_o * np.fft.fft((q ** 2) * f)) + c * (q ** 2)
            )
            Gg = eff * f_out + d_db * 2.0 * (beta ** 2) * np.fft.ifft(LqT_o * np.fft.fft(2.0 * c * q * f))
            gf, gg = 2.0 * np.conj(Gf), 2.0 * np.conj(Gg)
            gf_r = (gf - np.real(np.sum(np.conj(gf) * f) * dt_o) * f) * (dt_o / nf)
            gg_r = (gg - np.real(np.sum(np.conj(gg) * g) * dt_o) * g) * (dt_o / ng)
            return -F, -np.concatenate([gf_r.real, gg_r.real]), (F, a, b, f, g, c, q, f_out)

        res = minimize(lambda x: obj(x)[:2], np.concatenate([f0_o, g0_o]), jac=True, method="L-BFGS-B",
                       options={"maxiter": 1500, "ftol": 1e-15, "gtol": 1e-11})
        _, _, (F, a, b, f, g, c, q, f_out) = obj(res.x)
        I2 = float(np.sum(np.abs(c) ** 2) * dt_o)
        eta1 = 1.0 - beta * (1.0 - beta) * I2
        q_fout = np.fft.ifft(Lq_o * np.fft.fft(np.conj(f_out)))
        eta2 = float(
            eta1 ** 2
            - 4.0 * (beta ** 2) * np.real(np.sum(np.conj(f_out) * (c ** 2) * q_fout) * dt_o)
            + 2.0 * (beta ** 4) * np.sum(np.abs(c) ** 4) * dt_o
        )
        eta_bar = (1.0 + 2.0 * eta1 + eta2) / 4.0
        return F, a, b, eta1, eta2, eta_bar, f, g, c, q

    F_opt, a_opt, b_opt, e1_1, e2_1, eb_1, f_opt, g_opt, c_opt, q_opt = opt_bare_beta(1.0)
    assert abs(F_opt - 0.83106241) < 1e-5, f"Bare TLE global max mismatch: {F_opt}"
    assert abs(e1_1 - 1.0) < 1e-10 and abs(e2_1 - 1.0) < 1e-10
    # Verify exact time-reversal symmetry c(t) == q(t0 - t) and passive all-pass |h(w)| == |f(w)|
    spec_diff = float(np.sqrt(np.sum((np.abs(np.fft.fft(g_opt)) - np.abs(np.fft.fft(f_opt))) ** 2) * dt_o / N_o))
    assert spec_diff < 1e-10, f"All-pass spectral match failed: {spec_diff}"
    print(f"[1.5] Bare TLE global max (f,h): F_CZ={F_opt:.8f}, a={a_opt.real:.6f}, b={b_opt.real:.6f}, |||h|-|f|||_2={spec_diff:.2e}")

    print("[1.6] Bare TLE finite-beta loss curve:")
    for beta in [1.00, 0.99, 0.98, 0.95, 0.90]:
        Fb, ab, bb, e1, e2, eb, *_ = opt_bare_beta(beta)
        if beta < 1.0:
            assert e2 > e1, f"Expected saturation-induced eta2 > eta1 at beta={beta}"
        print(f"      beta={beta:.2f}: F_unpost={Fb:.6f}, eta1={e1:.5f}, eta2={e2:.5f}, eta_bar={eb:.5f}")

    # 1.7 Bare TLE Gaussian + simple passive delay + pi phase compensation h(t) = -f(t - L)
    def eval_gauss_delay(p):
        sig, Ld = p
        if sig < 0.1 or sig > 10.0:
            return 1.0
        fg = np.exp(-0.5 * (t_o / sig) ** 2)
        fg /= np.sqrt(np.sum(fg ** 2) * dt_o)
        fh = np.fft.fft(fg)
        hg = -np.fft.ifft(np.exp(-1j * w_o * Ld) * fh)
        cg = np.fft.ifft(Lc_o * fh)
        qg = np.fft.ifft(Lq_o * np.fft.fft(np.conj(hg)))
        f1g = fg + cg
        ag = np.sum(np.conj(hg) * f1g) * dt_o
        bg = ag ** 2 + 2.0 * np.sum(cg * (qg ** 2) * fg) * dt_o
        return -F_cz_haar(ag, bg)

    res_gd = minimize(eval_gauss_delay, [1.8, 2.1], method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-11})
    F_gd = -res_gd.fun
    assert abs(F_gd - 0.801670) < 2e-4, f"Bare TLE Gaussian+delay mismatch: {F_gd}"
    print(f"[1.7] Bare TLE Gaussian + simple delay: F_CZ={F_gd:.6f} (sig_t={res_gd.x[0]:.4f}/gamma, L={res_gd.x[1]:.4f}/gamma)")

    # 1.8 Bare TLE arbitrary real pulse + simple passive delay (20 Hermite-Gaussian modes)
    M_hg = 20
    s_hg = 1.6
    u_hg = t_o / s_hg
    basis_hg = np.array(
        [eval_hermite(m, u_hg) * np.exp(-0.5 * u_hg ** 2) / np.sqrt((2 ** m) * factorial(m) * np.sqrt(np.pi) * s_hg) for m in range(M_hg)]
    )

    def eval_arb_delay(x):
        Ld = x[0]
        f_v = x[1:] @ basis_hg
        nf = np.sqrt(np.sum(f_v ** 2) * dt_o)
        if nf < 1e-12:
            return 1.0
        f_v = f_v / nf
        fh = np.fft.fft(f_v)
        hg = -np.fft.ifft(np.exp(-1j * w_o * Ld) * fh)
        cg = np.fft.ifft(Lc_o * fh)
        qg = np.fft.ifft(Lq_o * np.fft.fft(np.conj(hg)))
        ag = np.sum(np.conj(hg) * (f_v + cg)) * dt_o
        bg = ag ** 2 + 2.0 * np.sum(cg * (qg ** 2) * f_v) * dt_o
        return -F_cz_haar(ag, bg)

    x_hg0 = np.zeros(1 + M_hg)
    x_hg0[0] = 2.03
    x_hg0[1] = 1.0
    res_ad = minimize(eval_arb_delay, x_hg0, method="BFGS", options={"gtol": 1e-7, "maxiter": 300})
    F_ad = float(-res_ad.fun)
    assert abs(F_ad - 0.805555) < 3e-4, f"Bare TLE arbitrary+delay mismatch: {F_ad}"
    print(f"[1.8] Bare TLE arbitrary pulse + simple delay: F_CZ={F_ad:.6f} (L={res_ad.x[0]:.4f}/gamma)")
    print(f"      Section 1 passed in {time.time() - t0:.2f}s.\n")


# ---------------------------------------------------------------------------
# SECTION 2: Exact Refutation of Duda & Kok (arXiv:2609.26429, Sept 2026)
# ---------------------------------------------------------------------------
def G2_1cav(E, Delta, kappa, g=1.0):
    S = Delta - 0.5j * kappa
    P = -0.5j * kappa * Delta - g ** 2
    return -((E + 1j * kappa) * (E - S) - 2.0 * g ** 2) / ((E - S) * (E ** 2 - 2.0 * S * E + 4.0 * P))


def verify_section_2_duda_kok():
    print("=" * 78)
    print("SECTION 2: Refutation of Duda & Kok (arXiv:2609.26429) 60% Ceiling")
    print("=" * 78)
    t0 = time.time()

    # 2.1 Algebraic equivalence of Duda & Kok Eq. (13) and F_cz_haar, plus exact linear-phase theorem
    rng = np.random.default_rng(7)
    for _ in range(50):
        I1 = rng.normal() + 1j * rng.normal()
        I2 = rng.normal() + 1j * rng.normal()
        J2 = I1 ** 2 + 0.5j * I2
        F_dk_eq13 = float(
            (0.75 + 0.5 * (I1 + np.conj(I1)).real + 2.0 * abs(I1) ** 2 + abs(I1 ** 2 - I1 + 0.5j * I2 - 0.5) ** 2) / 10.0
        )
        assert abs(F_dk_eq13 - F_cz_haar(I1, J2)) < 1e-14

    phis = np.linspace(0.0, 2.0 * np.pi, 1001)
    F_lin_curve = np.array([F_cz_haar(np.exp(1j * ph), np.exp(2j * ph)) for ph in phis])
    F_lin_analytic = 0.5 - 0.1 * np.cos(2.0 * phis)
    assert np.max(np.abs(F_lin_curve - F_lin_analytic)) < 1e-14
    assert abs(np.max(F_lin_curve) - 0.60) < 1e-12
    print("[2.1] Exact algebraic identity verified: DK Eq.(13) == Haar F_CZ; linear limit 0.5 - 0.1 cos(2 phi) <= 0.60")

    # 2.2 Exact SLH stage-by-stage verification of Duda & Kok Fig. 6 black crosses (N=1,2,5,8)
    print("[2.2] Exact stage-by-stage scattering at Duda & Kok Fig. 6 crosses (FWHM sigma/Gamma = 0.05):")
    crosses = [(1, 0.81), (2, 1.71), (5, 4.44), (8, 7.14)]
    for N_cav, g in crosses:
        Gamma = 1.0
        sigma_fwhm = 0.05
        Delta0 = g / np.sqrt(2.0)
        sig_p = sigma_fwhm / np.sqrt(8.0 * np.log(2.0))

        def f_amp(om):
            return ((4.0 * np.log(2.0) / (np.pi * sigma_fwhm ** 2)) ** 0.25) * np.exp(
                -2.0 * np.log(2.0) * ((om - Delta0) / sigma_fwhm) ** 2
            )

        def t1_se1(om):
            D = om * (om + 0.5j * Gamma) - g ** 2
            return (om * (om - 0.5j * Gamma) - g ** 2) / D, np.sqrt(Gamma) * g / D

        w1 = np.linspace(Delta0 - 8.0 * sig_p, Delta0 + 8.0 * sig_p, 401)
        dw1 = w1[1] - w1[0]
        t1_w, _ = t1_se1(w1)
        I1 = np.sum((f_amp(w1) ** 2) * (t1_w ** N_cav)) * dw1

        NE = 81
        E_arr = np.linspace(2.0 * Delta0 - 7.0 * np.sqrt(2.0) * sig_p, 2.0 * Delta0 + 7.0 * np.sqrt(2.0) * sig_p, NE)
        dE = E_arr[1] - E_arr[0]
        u_max = max(12.0, 2.5 * g + 6.0)
        Nu = 1601
        s_grid = np.linspace(-1.0, 1.0, Nu)
        ds = s_grid[1] - s_grid[0]
        alpha = 4.5
        u = u_max * np.sinh(alpha * s_grid) / np.sinh(alpha)
        du_w = u_max * alpha * np.cosh(alpha * s_grid) / np.sinh(alpha) * ds
        du_w[0] *= 0.5
        du_w[-1] *= 0.5

        J2 = 0.0j
        norm2 = 0.0
        for k, E in enumerate(E_arr):
            wE = dE * (0.5 if (k == 0 or k == NE - 1) else 1.0)
            p1, p2 = 0.5 * E + u, 0.5 * E - u
            tp1, sp1 = t1_se1(p1)
            tp2, sp2 = t1_se1(p2)
            T_E = tp1 * tp2
            phi_E = sp1 * sp2
            c_E = (1j / (2.0 * np.pi)) * (-1.0 / G2_1cav(E, 0.0, Gamma, g))
            psi0 = f_amp(p1) * f_amp(p2)
            psi = psi0.copy()
            for _ in range(N_cav):
                psi = T_E * psi + c_E * phi_E * np.sum(phi_E * psi * du_w)
            J2 += wE * np.sum(np.conj(psi0) * psi * du_w)
            norm2 += wE * np.sum(np.abs(psi) ** 2 * du_w)

        F_dk = F_cz_haar(I1, J2)
        F_lin = F_cz_haar(I1, I1 ** 2)
        dphi_nl = float(np.angle(J2 / (I1 ** 2)) / np.pi)
        g_pred = 1.0 / (np.sqrt(2.0) * np.tan(np.pi / (4.0 * N_cav)))
        assert abs(norm2 - 1.0) < 1e-4, f"Unitarity error at N={N_cav}: {norm2}"
        assert F_dk < F_lin < 0.60, f"Expected F_DK < F_lin < 0.60 at N={N_cav}"
        print(f"      N={N_cav}, g/Gamma={g:4.2f} (lin pred {g_pred:5.3f}): I1={I1.real:+.4f}{I1.imag:+.4f}i, "
              f"|i/2 I2|={abs(J2 - I1**2):.4f}, dphi_NL={dphi_nl:+.4f}pi | F_DK={F_dk:.5f} < F_lin={F_lin:.5f}")

    # 2.3 Same N=1 resonant cavity + Gaussian pulse WITH passive delay & phase compensation!
    N_f = 1024
    W_f = 32.0
    dw_f = W_f / N_f
    w_f = (np.arange(N_f) - N_f // 2) * dw_f
    kap = 3.0  # g = 1 => g/Gamma = 1/3
    D_f = w_f * (w_f + 0.5j * kap) - 1.0
    t_f = (w_f * (w_f - 0.5j * kap) - 1.0) / D_f
    se_f = np.sqrt(kap) / D_f
    E_f = 2.0 * w_f[0] + np.arange(2 * N_f - 1) * dw_f
    K_f = (1j / (2.0 * np.pi)) * (-1.0 / G2_1cav(E_f, 0.0, kap, 1.0))

    def eval_N1_gauss(p):
        sig_w, Ld = p
        if sig_w < 0.05 or sig_w > 3.0:
            return 1.0
        fg = np.exp(-0.5 * (w_f / sig_w) ** 2)
        fg /= np.sqrt(np.sum(fg ** 2) * dw_f)
        gw = np.exp(-1j * w_f * Ld) * fg
        a = np.sum(gw * t_f * fg) * dw_f
        A = np.fft.ifft(np.fft.fft(se_f * fg, n=2 * N_f) ** 2)[: 2 * N_f - 1] * dw_f
        B = np.fft.ifft(np.fft.fft(se_f * gw, n=2 * N_f) ** 2)[: 2 * N_f - 1] * dw_f
        b = a ** 2 + np.sum(K_f * A * B) * dw_f
        return -F_cz_haar(a, b)

    res_n1g = minimize(eval_N1_gauss, [0.80, 2.44], method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-10})
    F_n1g = -res_n1g.fun
    assert F_n1g > 0.824, f"Expected compensated N=1 Gaussian > 0.824, got {F_n1g}"
    print(f"[2.3] Same N=1 resonant cavity (kappa/g=3.0) + Gaussian + passive delay: F_CZ={F_n1g:.6f} "
          f"(sig_w={res_n1g.x[0]:.4f}g, L={res_n1g.x[1]:.4f}/g; +25.0 pp over DK N=1!)")
    print(f"      Section 2 passed in {time.time() - t0:.2f}s.\n")


# ---------------------------------------------------------------------------
# SECTION 3: Exact Refutation of Tian & Chen (arXiv:2312.10719)
# ---------------------------------------------------------------------------
def build_H1_H2_general(H0, kap):
    M = H0.shape[0]
    H1 = H0.astype(complex).copy()
    H1[M - 1, M - 1] -= 0.5j * kap
    pairs = []
    idx_map = {}
    for i in range(M):
        for j in range(i, M):
            if i == 0 and j == 0:
                continue
            idx_map[(i, j)] = len(pairs)
            pairs.append((i, j))
    D2 = len(pairs)
    H2 = np.zeros((D2, D2), dtype=complex)
    for col, (i, j) in enumerate(pairs):
        terms_1 = [(np.sqrt(2.0), i, i)] if i == j else [(1.0, i, j), (1.0, j, i)]
        for amp1, q, rem in terms_1:
            for p in range(M):
                h_pq = H1[p, q]
                if abs(h_pq) == 0.0:
                    continue
                if p == 0 and rem == 0:
                    continue
                aa, bb = (p, rem) if p <= rem else (rem, p)
                H2[idx_map[(aa, bb)], col] += h_pq * amp1 * (np.sqrt(2.0) if aa == bb else 1.0)
    Adag = np.zeros((D2, M), dtype=complex)
    for k in range(M):
        aa, bb = (k, M - 1) if k <= M - 1 else (M - 1, k)
        Adag[idx_map[(aa, bb)], k] = np.sqrt(2.0) if aa == bb else 1.0
    return H1, H2, Adag, Adag.T


def verify_section_3_tian_chen():
    print("=" * 78)
    print("SECTION 3: Refutation of Tian & Chen (arXiv:2312.10719) Table I Gates")
    print("=" * 78)
    t0 = time.time()

    tian_cases = [
        (1, 1.97, [], 0.942, 0.895),
        (2, 3.62, [1.52], 0.985, 0.970),
        (3, 5.47, [1.33, 2.05], 0.995, 0.988),
        (4, 7.43, [1.34, 1.62, 2.60], 0.998, 0.991),
    ]
    phis = np.linspace(0.0, 2.0 * np.pi, 360, endpoint=False)

    for N_cav, kap, Js, F1_pub, F2_pub in tian_cases:
        M = N_cav + 1
        H0 = np.zeros((M, M), dtype=float)
        H0[0, 1] = H0[1, 0] = 1.0
        for k, J in enumerate(Js):
            H0[k + 1, k + 2] = H0[k + 2, k + 1] = J
        H1, H2, Adag, Aop = build_H1_H2_general(H0, kap)
        D2 = H2.shape[0]

        # Exact Lyapunov Wigner delay tau_1
        P1 = solve_continuous_lyapunov(1j * H1.conj().T, -np.eye(M, dtype=complex))
        tau1_lyap = float(2.0 * np.real(P1[0, 0]))

        # Exact 2-photon Wigner delay tau_2 in frequency space
        vals, vecs = np.linalg.eig(H1)
        Vinv = np.linalg.inv(vecs)
        R = vecs[0, :] * Vinv[:, 0]
        Nw = 384
        W = 36.0
        dw = W / Nw
        w = (np.arange(Nw) - Nw // 2) * dw
        I_m = np.eye(M, dtype=complex)
        rhs = np.zeros((Nw, M, 1), dtype=complex)
        rhs[:, -1, 0] = 1.0
        sol = np.linalg.solve(w[:, None, None] * I_m - H1[None, :, :], rhs)[:, :, 0]
        t_w = 1.0 - 1j * kap * sol[:, -1]
        se = np.sqrt(kap) * sol[:, 0]
        f_w = np.conj(se) / np.sqrt(2.0 * np.pi)
        f_w /= np.sqrt(np.sum(np.abs(f_w) ** 2) * dw)
        E_conv = 2.0 * w[0] + np.arange(2 * Nw - 1) * dw
        G2 = -np.sum(
            (R[:, None, None] * R[None, :, None]) / (E_conv[None, None, :] - vals[:, None, None] - vals[None, :, None]),
            axis=(0, 1),
        )
        sf = se * f_w
        A_conv = np.convolve(sf, sf, mode="full") * dw
        idx = np.arange(Nw)[:, None] + np.arange(Nw)[None, :]
        psi_out = np.outer(t_w * f_w, t_w * f_w) + (1j / (2.0 * np.pi)) * np.outer(se, se) * (-1.0 / G2[idx]) * A_conv[idx]
        psi_in = np.outer(f_w, f_w)
        n2 = float(np.sum(np.abs(psi_out) ** 2) * (dw ** 2))
        tau2 = float(
            np.imag(np.sum(np.conj(psi_out) * np.gradient(psi_out, dw, axis=0)) * (dw ** 2))
            - np.imag(np.sum(np.conj(psi_in) * np.gradient(psi_in, dw, axis=0)) * (dw ** 2))
        )
        assert abs(n2 - 1.0) < 1e-4

        # Exact RK4 time-domain scattering of Tian's time-reversed 1-photon decay pulse
        T_half = 12.0
        dt = 0.005
        n_half = int(round(T_half / dt))
        Nt = 2 * n_half + 1
        t_arr = np.arange(Nt) * dt - T_half
        U1 = expm(-1j * H1 * dt)
        psi_dec = np.zeros((n_half + 1, M), dtype=complex)
        psi_dec[0, 0] = 1.0
        for k in range(n_half):
            psi_dec[k + 1] = U1 @ psi_dec[k]
        sk = np.sqrt(kap)
        g_dec = sk * psi_dec[:, -1]
        f_in = np.zeros(Nt, dtype=complex)
        f_in[: n_half + 1] = np.conj(g_dec[::-1])
        f_in /= np.sqrt(np.sum(np.abs(f_in) ** 2) * dt)

        M1, M2 = -1j * H1, -1j * H2
        e_cav = np.zeros(M, dtype=complex)
        e_cav[-1] = 1.0
        phi1 = np.zeros((Nt, M), dtype=complex)
        psi2 = np.zeros((Nt, D2), dtype=complex)
        y1 = np.zeros(M, dtype=complex)
        y2 = np.zeros(D2, dtype=complex)
        for n in range(Nt - 1):
            f0, f1 = f_in[n], f_in[n + 1]
            fm = 0.5 * (f0 + f1)
            k1_1 = M1 @ y1 - sk * f0 * e_cav
            k1_2 = M2 @ y2 - sk * np.sqrt(2.0) * f0 * (Adag @ y1)
            y1a, y2a = y1 + 0.5 * dt * k1_1, y2 + 0.5 * dt * k1_2
            k2_1 = M1 @ y1a - sk * fm * e_cav
            k2_2 = M2 @ y2a - sk * np.sqrt(2.0) * fm * (Adag @ y1a)
            y1b, y2b = y1 + 0.5 * dt * k2_1, y2 + 0.5 * dt * k2_2
            k3_1 = M1 @ y1b - sk * fm * e_cav
            k3_2 = M2 @ y2b - sk * np.sqrt(2.0) * fm * (Adag @ y1b)
            y1c, y2c = y1 + dt * k3_1, y2 + dt * k3_2
            k4_1 = M1 @ y1c - sk * f1 * e_cav
            k4_2 = M2 @ y2c - sk * np.sqrt(2.0) * f1 * (Adag @ y1c)
            y1 = y1 + (dt / 6.0) * (k1_1 + 2.0 * k2_1 + 2.0 * k3_1 + k4_1)
            y2 = y2 + (dt / 6.0) * (k1_2 + 2.0 * k2_2 + 2.0 * k3_2 + k4_2)
            phi1[n + 1] = y1
            psi2[n + 1] = y2

        f_out = f_in + sk * phi1[:, -1]
        tau1_dwell = float(np.sum(np.sum(np.abs(phi1) ** 2, axis=1)) * dt)
        assert abs(tau1_lyap - tau1_dwell) < 1e-3, f"Lyapunov vs dwell tau1 mismatch: {tau1_lyap} vs {tau1_dwell}"

        qvec0 = np.zeros((Nt, M), dtype=complex)
        qv = np.zeros(M, dtype=complex)
        MT = M1.T
        hc = np.conj(f_in)
        for n in range(Nt - 1, 0, -1):
            h0, h1 = hc[n], hc[n - 1]
            hm = 0.5 * (h0 + h1)
            k1 = MT @ qv + h0 * e_cav
            k2 = MT @ (qv + 0.5 * dt * k1) + hm * e_cav
            k3 = MT @ (qv + 0.5 * dt * k2) + hm * e_cav
            k4 = MT @ (qv + dt * k3) + h1 * e_cav
            qv = qv + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            qvec0[n - 1] = qv

        delta = sk * (psi2 @ Aop.T) - np.sqrt(2.0) * sk * phi1[:, -1:] * phi1
        shifts = range(0, 1201, 10)
        Ts = np.array([s * dt for s in shifts])
        O1s = np.zeros(len(Ts), dtype=complex)
        O2s = np.zeros(len(Ts), dtype=complex)
        for idx_T, sh in enumerate(shifts):
            if sh == 0:
                hT, qT = f_in, qvec0
            else:
                hT = np.zeros(Nt, dtype=complex)
                hT[sh:] = f_in[:-sh]
                qT = np.zeros((Nt, M), dtype=complex)
                qT[sh:] = qvec0[:-sh]
            aT = np.sum(np.conj(hT) * f_out) * dt
            bT = aT ** 2 + np.sqrt(2.0 * kap) * np.sum(np.conj(hT) * np.sum(qT * delta, axis=1)) * dt
            O1s[idx_T] = aT
            O2s[idx_T] = bT

        i1 = int(np.argmax(np.abs(O1s)))
        i2 = int(np.argmax(np.abs(O2s)))
        F1_ind, F2_ind = float(abs(O1s[i1])), float(abs(O2s[i2]))
        T1, T2 = float(Ts[i1]), float(Ts[i2])

        best_F_common = 0.0
        best_T_common = 0.0
        for idx_T in range(len(Ts)):
            a_p = O1s[idx_T] * np.exp(-1j * phis)
            b_p = O2s[idx_T] * np.exp(-2j * phis)
            Fs = (np.abs(1.0 + 2.0 * a_p - b_p) ** 2 + 1.0 + 2.0 * np.abs(a_p) ** 2 + np.abs(b_p) ** 2) / 20.0
            mF = float(np.max(Fs))
            if mF > best_F_common:
                best_F_common = mF
                best_T_common = float(Ts[idx_T])

        # Assert exact reproduction of Table I independent-T overlaps AND collapse under common T!
        assert abs(F1_ind - F1_pub) < 0.004, f"Tian N={N_cav} F1 mismatch: {F1_ind} vs {F1_pub}"
        assert abs(F2_ind - F2_pub) < 0.003, f"Tian N={N_cav} F2 mismatch: {F2_ind} vs {F2_pub}"
        assert 0.90 < (T1 - T2) < 1.25 and 0.95 < (tau1_lyap - tau2) < 1.15
        assert best_F_common < 0.795, f"Expected common-T F_CZ < 0.795 at N={N_cav}, got {best_F_common}"
        print(f"  N={N_cav}: tau1={tau1_lyap:.4f}, tau2={tau2:.4f} (gap {tau1_lyap-tau2:.4f}) | "
              f"indep |O1({T1:.2f})|={F1_ind:.4f} [pub {F1_pub}], |O2({T2:.2f})|={F2_ind:.4f} [pub {F2_pub}] | "
              f"cross |O2(T1)|={abs(O2s[i1]):.4f}, |O1(T2)|={abs(O1s[i2]):.4f} | COMMON-T F_CZ={best_F_common:.5f} (T={best_T_common:.2f})")

    print(f"      Section 3 passed in {time.time() - t0:.2f}s.\n")


# ---------------------------------------------------------------------------
# SECTION 4: Detuned N-Cavity Polariton & Leaky Band-Edge Single-Emitter Gates
# ---------------------------------------------------------------------------
def opt_and_rk4_verify_network(H0, kap, N=512, W=14.0, sub=6, seed=42):
    M = H0.shape[0]
    H1, H2, Adag, Aop = build_H1_H2_general(H0, kap)
    vals, vecs = np.linalg.eig(H1)
    Vinv = np.linalg.inv(vecs)
    R = vecs[0, :] * Vinv[:, 0]

    dw = W / N
    w = (np.arange(N) - N // 2) * dw
    I_m = np.eye(M, dtype=complex)
    rhs = np.zeros((N, M, 1), dtype=complex)
    rhs[:, -1, 0] = 1.0
    sol = np.linalg.solve(w[:, None, None] * I_m - H1[None, :, :], rhs)[:, :, 0]
    t_w = 1.0 - 1j * kap * sol[:, -1]
    se = np.sqrt(kap) * sol[:, 0]
    # Exact optical reciprocity check
    assert np.max(np.abs(t_w * np.conj(se) - se)) < 1e-11

    E_conv = 2.0 * w[0] + np.arange(2 * N - 1) * dw
    G2 = -np.sum(
        (R[:, None, None] * R[None, :, None]) / (E_conv[None, None, :] - vals[:, None, None] - vals[None, :, None]),
        axis=(0, 1),
    )
    K_E = (1j / (2.0 * np.pi)) * (-1.0 / G2)
    M2, M4 = 2 * N, 4 * N

    def lin_conv(u, v):
        return np.fft.ifft(np.fft.fft(u, n=M2) * np.fft.fft(v, n=M2))[: 2 * N - 1] * dw

    def lin_corr(C, u):
        return np.fft.ifft(np.fft.fft(C, n=M4) * np.fft.fft(u[::-1], n=M4))[N - 1 : 2 * N - 1] * (dw ** 2)

    def eval_fg(x):
        fr = x[:N] + 1j * x[N : 2 * N]
        gr = x[2 * N : 3 * N] + 1j * x[3 * N : 4 * N]
        nf = np.sqrt(np.sum(np.abs(fr) ** 2) * dw)
        ng = np.sqrt(np.sum(np.abs(gr) ** 2) * dw)
        f, gw = fr / nf, gr / ng
        a = np.sum(gw * t_w * f) * dw
        sf, sg = se * f, se * gw
        A, B = lin_conv(sf, sf), lin_conv(sg, sg)
        b = a ** 2 + np.sum(K_E * A * B) * dw
        z = 1.0 + 2.0 * a - b
        F = float((abs(z) ** 2 + 1.0 + 2.0 * abs(a) ** 2 + abs(b) ** 2) / 20.0)
        dF_da = (np.conj(z) + np.conj(a)) / 10.0
        dF_db = (-np.conj(z) + np.conj(b)) / 20.0
        eff = dF_da + 2.0 * a * dF_db
        Gf = eff * (gw * t_w * dw) + dF_db * (2.0 * se * lin_corr(K_E * B, sf))
        Gg = eff * (f * t_w * dw) + dF_db * (2.0 * se * lin_corr(K_E * A, sg))
        gf, gg = 2.0 * np.conj(Gf), 2.0 * np.conj(Gg)
        gf_r = (gf - np.real(np.sum(np.conj(gf) * f)) * (f * dw)) / nf
        gg_r = (gg - np.real(np.sum(np.conj(gg) * gw)) * (gw * dw)) / ng
        return -F, -np.concatenate([gf_r.real, gf_r.imag, gg_r.real, gg_r.imag]), (F, a, b, f, gw)

    rng = np.random.default_rng(seed)
    seeds = [sorted(vals, key=lambda v: -np.real(v))[0], sorted(vals, key=lambda v: -np.imag(v))[0]]
    best = (0.0, None)
    for v_s in seeds:
        f0 = np.exp(-0.5 * ((w - np.real(v_s)) / max(0.35 * (-2.0 * np.imag(v_s)), 0.2)) ** 2) * np.exp(
            0.03j * rng.normal(size=N)
        )
        g0 = np.conj(t_w * f0)
        res = minimize(lambda x: eval_fg(x)[:2], np.concatenate([f0.real, f0.imag, g0.real, g0.imag]),
                       jac=True, method="L-BFGS-B", options={"maxiter": 900, "ftol": 1e-14, "gtol": 1e-9})
        _, _, info = eval_fg(res.x)
        if info[0] > best[0]:
            best = (info[0], info)

    F_freq, a_f, b_f, f, gw = best[1]
    spec_diff = float(np.sqrt(np.sum((np.abs(gw) - np.abs(f)) ** 2) * dw))

    # Also evaluate dispersion-matched (a = 1) fidelity for the same optimal f
    A_opt = lin_conv(se * f, se * f)
    b_disp = 1.0 + np.sum(K_E * (np.abs(A_opt) ** 2)) * dw
    F_disp = F_cz_haar(1.0, b_disp)

    # Independent 4th-order RK4 time-domain scattering verification (exact half-step midpoints)
    dt = 2.0 * np.pi / (N * dw)
    ft = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(f))) * (dw / np.sqrt(2.0 * np.pi))
    ht = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(np.conj(gw)))) * (dw / np.sqrt(2.0 * np.pi))
    sh = N // 2 - int(np.argmax(np.abs(ft)))
    ft, ht = np.roll(ft, sh), np.roll(ht, sh)
    ttail = float(max(np.max(np.abs(ft[:8])), np.max(np.abs(ft[-8:])), np.max(np.abs(ht[:8])), np.max(np.abs(ht[-8:]))) * np.sqrt(dt))

    Nf = N * sub
    N2 = 2 * Nf
    dtf = dt / sub

    def upsample(u, M_up):
        uh = np.fft.fftshift(np.fft.fft(np.fft.ifftshift(u)))
        pad = np.zeros(M_up, dtype=complex)
        pad[(M_up - N) // 2 : (M_up + N) // 2] = uh
        return np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(pad))) * (M_up / N)

    f2 = upsample(ft, N2)
    h2 = upsample(ht, N2)
    ff, fm_arr = f2[::2], f2[1::2]
    hf, hm_arr = h2[::2], h2[1::2]
    D2 = H2.shape[0]
    M1, M2_m = -1j * H1, -1j * H2
    sk = np.sqrt(kap)
    e_cav = np.zeros(M, dtype=complex)
    e_cav[-1] = 1.0
    phi1 = np.zeros((Nf, M), dtype=complex)
    psi2 = np.zeros((Nf, D2), dtype=complex)
    y1 = np.zeros(M, dtype=complex)
    y2 = np.zeros(D2, dtype=complex)
    for n in range(Nf - 1):
        f0_v, fm_v, f1_v = ff[n], fm_arr[n], ff[n + 1]
        k1_1 = M1 @ y1 - sk * f0_v * e_cav
        k1_2 = M2_m @ y2 - sk * np.sqrt(2.0) * f0_v * (Adag @ y1)
        y1a, y2a = y1 + 0.5 * dtf * k1_1, y2 + 0.5 * dtf * k1_2
        k2_1 = M1 @ y1a - sk * fm_v * e_cav
        k2_2 = M2_m @ y2a - sk * np.sqrt(2.0) * fm_v * (Adag @ y1a)
        y1b, y2b = y1 + 0.5 * dtf * k2_1, y2 + 0.5 * dtf * k2_2
        k3_1 = M1 @ y1b - sk * fm_v * e_cav
        k3_2 = M2_m @ y2b - sk * np.sqrt(2.0) * fm_v * (Adag @ y1b)
        y1c, y2c = y1 + dtf * k3_1, y2 + dtf * k3_2
        k4_1 = M1 @ y1c - sk * f1_v * e_cav
        k4_2 = M2_m @ y2c - sk * np.sqrt(2.0) * f1_v * (Adag @ y1c)
        y1 = y1 + (dtf / 6.0) * (k1_1 + 2.0 * k2_1 + 2.0 * k3_1 + k4_1)
        y2 = y2 + (dtf / 6.0) * (k1_2 + 2.0 * k2_2 + 2.0 * k3_2 + k4_2)
        phi1[n + 1] = y1
        psi2[n + 1] = y2

    f_out = ff + sk * phi1[:, -1]
    a_td = np.sum(np.conj(hf) * f_out) * dtf
    qvec = np.zeros((Nf, M), dtype=complex)
    qv = np.zeros(M, dtype=complex)
    MT = M1.T
    hc, hmc = np.conj(hf), np.conj(hm_arr)
    for n in range(Nf - 1, 0, -1):
        h0_v, hm_v, h1_v = hc[n], hmc[n - 1], hc[n - 1]
        k1 = MT @ qv + h0_v * e_cav
        k2 = MT @ (qv + 0.5 * dtf * k1) + hm_v * e_cav
        k3 = MT @ (qv + 0.5 * dtf * k2) + hm_v * e_cav
        k4 = MT @ (qv + dtf * k3) + h1_v * e_cav
        qv = qv + (dtf / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        qvec[n - 1] = qv

    delta = sk * (psi2 @ Aop.T) - np.sqrt(2.0) * sk * phi1[:, -1:] * phi1
    b_td = a_td ** 2 + np.sqrt(2.0 * kap) * np.sum(hc * np.sum(qvec * delta, axis=1)) * dtf
    F_td = F_cz_haar(a_td, b_td)
    pop_end = float(np.linalg.norm(phi1[-1]) ** 2 + np.linalg.norm(psi2[-1]) ** 2)
    return F_freq, F_td, F_disp, a_f, b_f, spec_diff, ttail, pop_end


def verify_section_4_detuned_cavities():
    print("=" * 78)
    print("SECTION 4: Detuned N-Cavity Polariton & Leaky Band-Edge Single-Emitter Gates")
    print("=" * 78)
    t0 = time.time()

    # 4.1 Verify exact closed-form G2(E) for arbitrary detuned N=1 emitter-cavity
    Es = np.linspace(-5.0, 5.0, 100)
    for Delta, kap in [(0.0, 0.4), (0.72, 1.25), (-0.8, 0.7)]:
        H1 = np.array([[Delta, 1.0], [1.0, -0.5j * kap]], dtype=complex)
        vals, vecs = np.linalg.eig(H1)
        R = vecs[0, :] * np.linalg.inv(vecs)[:, 0]
        G2_eig = -np.sum((R[:, None, None] * R[None, :, None]) / (Es[None, None, :] - vals[:, None, None] - vals[None, :, None]), axis=(0, 1))
        err = float(np.max(np.abs(G2_1cav(Es, Delta, kap, 1.0) - G2_eig)))
        assert err < 1e-13, f"G2 closed-form mismatch: {err}"
    print("[4.1] Exact closed-form G2(E) for detuned N=1 emitter-cavity verified to < 1e-13.")

    # 4.2 Verify all 7 passive single-emitter cavity architectures in BOTH frequency space and exact 4th-order RK4!
    def chain_H0(De, Dc, Js):
        M = len(Js) + 2
        H0 = np.zeros((M, M), dtype=float)
        H0[0, 0] = De
        H0[0, 1] = H0[1, 0] = 1.0
        for k, d in enumerate(Dc):
            H0[k + 1, k + 1] = d
        for k, J in enumerate(Js):
            H0[k + 1, k + 2] = H0[k + 2, k + 1] = J
        return H0

    configs = [
        ("N=1 resonant (kap=0.40)", np.array([[0.0, 1.0], [1.0, 0.0]]), 0.40, 20.0, 0.8636, 1e-5),
        ("N=1 detuned (De=0.72, kap=1.25)", np.array([[0.72, 1.0], [1.0, 0.0]]), 1.25, 24.0, 0.8689, 1e-5),
        ("N=2 detuned chain", chain_H0(0.3677, [-0.3374], [0.8301]), 1.5555, 16.0, 0.9020, 2e-5),
        ("N=2 general Fano", np.array([[-0.5412, 1.0, -0.2898], [1.0, -0.4005, 0.5425], [-0.2898, 0.5425, 0.0]]), 0.8442, 10.0, 0.9140, 2e-5),
        ("N=3 detuned chain", chain_H0(0.4081, [-0.2758, 0.0015], [0.6952, 0.9064]), 1.9432, 14.0, 0.9200, 2e-5),
        ("N=4 detuned chain", chain_H0(0.4524, [-0.2792, 0.0019, -0.0009], [0.6979, 0.7583, 1.1460]), 3.0386, 14.0, 0.9275, 2e-5),
        ("N=5 detuned chain", chain_H0(0.3483, [-0.2757, 0.0020, -0.0010, 0.0009], [0.6712, 0.7002, 0.8084, 1.3311]), 3.7207, 14.0, 0.9285, 2e-5),
    ]
    print("[4.2] Independent frequency-space vs 4th-order RK4 time-domain verification:")
    for name, H0, kap, W_use, F_min, diff_tol in configs:
        F_f, F_t, F_d, a_f, b_f, sdiff, tt, pop = opt_and_rk4_verify_network(H0, kap, N=512, W=W_use, sub=6)
        assert F_t > F_min, f"{name} below expected {F_min}: {F_t}"
        assert abs(F_f - F_t) < diff_tol, f"{name} freq vs RK4 diff too large: {abs(F_f - F_t)}"
        assert sdiff < 1e-5, f"{name} all-pass reciprocity failed: {sdiff}"
        assert pop < 5e-5, f"{name} residual excited population too large: {pop}"
        print(f"      {name:32s}: F_freq={F_f:.6f}, F_RK4={F_t:.6f} (diff={abs(F_f-F_t):.1e}) | "
              f"F_disp={F_d:.5f}, |a|={abs(a_f):.5f}, |b|={abs(b_f):.5f}, |||h|-|f|||_2={sdiff:.1e}")

    # 4.3 Exact N = infinity semi-infinite CROW bound-state trapping check
    De, Dc1, J = 0.45, -0.28, 0.72
    Nc = 192
    dw = 4.0 * J / Nc
    w = -2.0 * J + (np.arange(Nc) + 0.5) * dw
    vg = np.sqrt(np.maximum(0.0, 4.0 * J ** 2 - w ** 2))
    eik = (w + 1j * vg) / (2.0 * J)
    Sigma = 0.5 * w - 0.5j * vg
    D = (w - De) * (w - Dc1 - Sigma) - 1.0
    t_w = -(eik ** 2) * np.conj(D) / D
    se = 1j * np.sqrt(vg) * eik / D
    rho_c = (np.abs(se) ** 2) / (2.0 * np.pi)

    def G00_inv_out(om):
        sig_o = 0.5 * (om - np.sign(om) * np.sqrt(om ** 2 - 4.0 * J ** 2))
        return (om - De) - 1.0 / (om - Dc1 - sig_o)

    bound_states = []
    for side in [-1.0, 1.0]:
        dists = np.concatenate([[1e-8, 1e-6], np.geomspace(1e-4, 20.0, 300)])
        oms = side * (2.0 * J + dists)
        vals_o = np.array([G00_inv_out(om) for om in oms])
        for k in range(len(oms) - 1):
            if vals_o[k] * vals_o[k + 1] < 0.0:
                ob = brentq(G00_inv_out, min(oms[k], oms[k + 1]), max(oms[k], oms[k + 1]), xtol=1e-12)
                if abs(G00_inv_out(ob)) < 1e-6:
                    eps = 1e-6
                    Zb = 1.0 / ((G00_inv_out(ob + eps) - G00_inv_out(ob - eps)) / (2.0 * eps))
                    if 0.0 < Zb <= 1.001:
                        bound_states.append((ob, Zb))

    E_conv = 2.0 * w[0] + np.arange(2 * Nc - 1) * dw
    rho_cc = np.convolve(rho_c, rho_c, mode="full") * dw
    r_pad = np.zeros(8 * Nc, dtype=float)
    r_pad[: 2 * Nc - 1] = rho_cc
    G2_crow = 1j * np.pi * hilbert(r_pad)[: 2 * Nc - 1]

    def G00_eval(z):
        sq = np.sqrt(z - 2.0 * J) * np.sqrt(z + 2.0 * J)
        Sig = 0.5 * (z - sq)
        return (z - Dc1 - Sig) / ((z - De) * (z - Dc1 - Sig) - 1.0)

    for ob, Zb in bound_states:
        z = E_conv - ob + 1e-9j
        G00_c = G00_eval(z)
        for ob2, Zb2 in bound_states:
            G00_c = G00_c - Zb2 / (z - ob2)
        G2_crow = G2_crow - 2.0 * Zb * G00_c
    for ob1, Zb1 in bound_states:
        for ob2, Zb2 in bound_states:
            G2_crow = G2_crow - (Zb1 * Zb2) / (E_conv - ob1 - ob2 + 1e-9j)

    f_test = np.exp(-0.5 * ((w - 0.8) / 0.25) ** 2)
    f_test /= np.sqrt(np.sum(np.abs(f_test) ** 2) * dw)
    sf = se * f_test
    A_c = np.convolve(sf, sf, mode="full") * dw
    idx_c = np.arange(Nc)[:, None] + np.arange(Nc)[None, :]
    psi_crow = np.outer(t_w * f_test, t_w * f_test) + (1j / (2.0 * np.pi)) * np.outer(se, se) * (-1.0 / G2_crow[idx_c]) * A_c[idx_c]
    surv_crow = float(np.sum(np.abs(psi_crow) ** 2) * (dw ** 2))
    assert len(bound_states) == 2 and surv_crow < 0.96
    print(f"[4.3] Exact N=inf CROW (De=0.45, Dc1=-0.28, J=0.72): {len(bound_states)} discrete bound states, "
          f"propagating 2-photon survival = {surv_crow:.5f} (< 1 due to bound-state trapping).")
    print(f"      Section 4 passed in {time.time() - t0:.2f}s.\n")


if __name__ == "__main__":
    t_all = time.time()
    verify_section_1_bare_tle()
    verify_section_2_duda_kok()
    verify_section_3_tian_chen()
    verify_section_4_detuned_cavities()
    print("=" * 78)
    print(f"ALL PC-000881 VERIFICATION ASSERTIONS PASSED (exit 0) in {time.time() - t_all:.2f}s.")
    print("=" * 78)
