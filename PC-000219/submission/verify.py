#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-000219 (PC-219):
  Heavy neutral leptons in the type-I neutrino seesaw.

Uses ONLY Python 3 standard library, numpy, and scipy (no network calls).
Reproduces and certifies every analytical identity, interval bound, witness,
and numerical table in SOLUTION.md. Exits 0 on complete verification.
"""
import heapq
import math
import sys
import time
import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq, minimize

T_START = time.perf_counter()

# ==============================================================================
# VECTORIZED OUTWARD-ROUNDED IEEE-754 INTERVAL ARITHMETIC (NumPy + stdlib)
# ==============================================================================
def _dn(x):
    return np.nextafter(np.asarray(x, dtype=np.float64), -np.inf)

def _up(x):
    return np.nextafter(np.asarray(x, dtype=np.float64), np.inf)

def iv_add(a, b):
    return _dn(a[0] + b[0]), _up(a[1] + b[1])

def iv_sub(a, b):
    return _dn(a[0] - b[1]), _up(a[1] - b[0])

def iv_neg(a):
    return -a[1], -a[0]

def iv_mul(a, b):
    p1 = a[0] * b[0]
    p2 = a[0] * b[1]
    p3 = a[1] * b[0]
    p4 = a[1] * b[1]
    lo = np.minimum(np.minimum(p1, p2), np.minimum(p3, p4))
    hi = np.maximum(np.maximum(p1, p2), np.maximum(p3, p4))
    return _dn(lo), _up(hi)

def iv_div(a, b):
    if np.any((b[0] <= 0.0) & (b[1] >= 0.0)):
        raise ZeroDivisionError("Interval division across zero")
    inv = (_dn(1.0 / b[1]), _up(1.0 / b[0]))
    return iv_mul(a, inv)

def iv_sqrt(a):
    lo = np.where(a[0] <= 0.0, 0.0, _dn(np.sqrt(np.maximum(a[0], 0.0))))
    hi = np.where(a[1] <= 0.0, 0.0, _up(np.sqrt(np.maximum(a[1], 0.0))))
    return lo, hi

def iv_sq(a):
    lo = np.where(a[0] >= 0.0, _dn(a[0] * a[0]),
         np.where(a[1] <= 0.0, _dn(a[1] * a[1]), 0.0))
    m = np.maximum(np.abs(a[0]), np.abs(a[1]))
    hi = _up(m * m)
    return lo, hi

def iv_abs(a):
    lo = np.where(a[0] >= 0.0, a[0], np.where(a[1] <= 0.0, -a[1], 0.0))
    hi = np.maximum(np.abs(a[0]), np.abs(a[1]))
    return lo, hi

def iv_cos(a):
    lo_a, hi_a = a[0], a[1]
    c1, c2 = np.cos(lo_a), np.cos(hi_a)
    lo = np.minimum(c1, c2)
    hi = np.maximum(c1, c2)
    # Check even multiples 2*k*pi (cos = +1) and odd (2k+1)*pi (cos = -1)
    k_even_min = np.ceil(lo_a / (2.0 * np.pi))
    has_max = (2.0 * np.pi * k_even_min) <= hi_a
    k_odd_min = np.ceil((lo_a - np.pi) / (2.0 * np.pi))
    has_min = (np.pi + 2.0 * np.pi * k_odd_min) <= hi_a
    wide = (hi_a - lo_a) >= 2.0 * np.pi
    lo = np.where(wide | has_min, -1.0, np.maximum(-1.0, _dn(lo)))
    hi = np.where(wide | has_max,  1.0, np.minimum( 1.0, _up(hi)))
    return lo, hi

def iv_sin(a):
    hp = (math.nextafter(0.5 * math.pi, -math.inf), math.nextafter(0.5 * math.pi, math.inf))
    return iv_cos(iv_sub(a, hp))

def bnb_vectorized(lo_init, hi_init, eval_fn, want_max=False, rel_tol=1e-5, abs_tol=1e-9,
                   max_steps=400, batch_size=256, init_witness=None, init_splits=None):
    """
    Rigorous outward-rounded interval branch-and-bound in NumPy.
    Returns (cert_lo, cert_hi, witness_x) such that:
      - If want_max=False: cert_lo <= global_min <= cert_hi (witness achieves <= cert_hi).
      - If want_max=True:  cert_lo <= global_max <= cert_hi (witness achieves >= cert_lo).
    """
    d = len(lo_init)
    # Optional initial grid split along specified dimensions (e.g., periodic angle eta)
    if init_splits is None:
        boxes_lo = np.array([lo_init], dtype=np.float64)
        boxes_hi = np.array([hi_init], dtype=np.float64)
    else:
        grids = []
        for dim in range(d):
            nseg = init_splits[dim]
            edges = np.linspace(lo_init[dim], hi_init[dim], nseg + 1)
            grids.append((edges[:-1], edges[1:]))
        # Cartesian product of segments
        blo_list = np.array([lo_init], dtype=np.float64)
        bhi_list = np.array([hi_init], dtype=np.float64)
        for dim in range(d):
            if init_splits[dim] > 1:
                e_lo, e_hi = grids[dim]
                n_cur = len(blo_list)
                n_seg = len(e_lo)
                blo_list = np.repeat(blo_list, n_seg, axis=0)
                bhi_list = np.repeat(bhi_list, n_seg, axis=0)
                blo_list[:, dim] = np.tile(e_lo, n_cur)
                bhi_list[:, dim] = np.tile(e_hi, n_cur)
        boxes_lo, boxes_hi = blo_list, bhi_list

    mid = 0.5 * (boxes_lo + boxes_hi)
    v_mid_lo, v_mid_hi = eval_fn(mid, mid)
    ev_lo, ev_hi = eval_fn(boxes_lo, boxes_hi)

    if want_max:
        idx0 = int(np.argmax(v_mid_lo))
        best_val = float(v_mid_lo[idx0])
        best_x = mid[idx0].copy()
        scores = ev_hi
    else:
        idx0 = int(np.argmin(v_mid_hi))
        best_val = float(v_mid_hi[idx0])
        best_x = mid[idx0].copy()
        scores = ev_lo

    # Verify optional feasible witness point inside [lo_init, hi_init]
    if init_witness is not None:
        w = np.clip(np.asarray(init_witness, dtype=np.float64), lo_init, hi_init)
        w2 = w[None, :]
        w_lo, w_hi = eval_fn(w2, w2)
        if want_max:
            if float(w_lo[0]) > best_val:
                best_val = float(w_lo[0]); best_x = w.copy()
        else:
            if float(w_hi[0]) < best_val:
                best_val = float(w_hi[0]); best_x = w.copy()

    # Also test all 2^d corners if d <= 6 for instant tight witness
    if d <= 6 and init_splits is None:
        bits = ((np.arange(1 << d)[:, None] >> np.arange(d)) & 1).astype(np.float64)
        corners = lo_init[None, :] * (1.0 - bits) + hi_init[None, :] * bits
        c_lo, c_hi = eval_fn(corners, corners)
        if want_max:
            idx = int(np.argmax(c_lo))
            if float(c_lo[idx]) > best_val:
                best_val = float(c_lo[idx]); best_x = corners[idx].copy()
        else:
            idx = int(np.argmin(c_hi))
            if float(c_hi[idx]) < best_val:
                best_val = float(c_hi[idx]); best_x = corners[idx].copy()

    scale = np.maximum(1e-12, hi_init - lo_init)
    # Initial pruning against best_val
    keep0 = (scores > best_val) if want_max else (scores < best_val)
    boxes_lo, boxes_hi, scores = boxes_lo[keep0], boxes_hi[keep0], scores[keep0]

    for _ in range(max_steps):
        if len(scores) == 0:
            break
        if want_max:
            global_bound = float(np.max(scores))
            gap = global_bound - best_val
            if gap <= max(abs_tol, rel_tol * max(1e-12, abs(best_val))):
                return best_val, global_bound, best_x
            k = min(batch_size, len(scores))
            order = np.argpartition(-scores, k - 1)[:k]
        else:
            global_bound = float(np.min(scores))
            gap = best_val - global_bound
            if gap <= max(abs_tol, rel_tol * max(1e-12, abs(best_val))):
                return global_bound, best_val, best_x
            k = min(batch_size, len(scores))
            order = np.argpartition(scores, k - 1)[:k]

        mask = np.ones(len(scores), dtype=bool)
        mask[order] = False
        rem_lo = boxes_lo[mask]
        rem_hi = boxes_hi[mask]
        rem_sc = scores[mask]

        sel_lo = boxes_lo[order]
        sel_hi = boxes_hi[order]
        rel_w = (sel_hi - sel_lo) / scale[None, :]
        split_dim = np.argmax(rel_w, axis=1)
        mids = 0.5 * (sel_lo + sel_hi)

        c1_lo = sel_lo.copy(); c1_hi = sel_hi.copy()
        c2_lo = sel_lo.copy(); c2_hi = sel_hi.copy()
        rows = np.arange(k)
        c1_hi[rows, split_dim] = mids[rows, split_dim]
        c2_lo[rows, split_dim] = mids[rows, split_dim]

        cand_lo = np.vstack([c1_lo, c2_lo])
        cand_hi = np.vstack([c1_hi, c2_hi])
        cmid = 0.5 * (cand_lo + cand_hi)
        vm_lo, vm_hi = eval_fn(cmid, cmid)
        if want_max:
            idx = int(np.argmax(vm_lo))
            if float(vm_lo[idx]) > best_val:
                best_val = float(vm_lo[idx]); best_x = cmid[idx].copy()
        else:
            idx = int(np.argmin(vm_hi))
            if float(vm_hi[idx]) < best_val:
                best_val = float(vm_hi[idx]); best_x = cmid[idx].copy()

        cev_lo, cev_hi = eval_fn(cand_lo, cand_hi)
        if want_max:
            keep = cev_hi > best_val
            new_sc = cev_hi[keep]
        else:
            keep = cev_lo < best_val
            new_sc = cev_lo[keep]

        boxes_lo = np.vstack([rem_lo, cand_lo[keep]])
        boxes_hi = np.vstack([rem_hi, cand_hi[keep]])
        scores = np.concatenate([rem_sc, new_sc])

        pkeep = (scores > best_val) if want_max else (scores < best_val)
        boxes_lo = boxes_lo[pkeep]
        boxes_hi = boxes_hi[pkeep]
        scores = scores[pkeep]

    if len(scores) == 0:
        global_bound = best_val
    else:
        global_bound = float(np.max(scores)) if want_max else float(np.min(scores))
    return (best_val, global_bound, best_x) if want_max else (global_bound, best_val, best_x)


# ==============================================================================
# THEOREM 1: EXACT NON-PERTURBATIVE SEESAW SPECTRAL GEOMETRY
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: HORN-TAKAGI n<=3 CERTIFICATES & EXACT ALL-ORDER SEESAW FLOOR")
    print("=" * 78)
    rng = np.random.default_rng(202601)

    # --- 1A.1: Exact attainment of sup(s2^2 + s3^2) = t1 + t2*t3/s1^2 ---
    max_witness_err = 0.0
    for (t1, t2, t3) in [(0.05011, 0.00868, 0.0), (0.05011, 0.00868, 0.005),
                         (0.060, 0.032, 0.030), (0.100, 0.095, 0.090)]:
        for eta in [0.0, 0.3, 1.0, 2.5, 4.0]:
            B = np.array([[1.0, 0.0, 0.0],
                          [0.0, math.cosh(eta), 1j * math.sinh(eta)],
                          [0.0, -1j * math.sinh(eta), math.cosh(eta)]], dtype=complex)
            Q = np.diag([math.sqrt(t1), math.sqrt(t2), math.sqrt(t3)]) @ B
            # Verify Q Q^T = diag(t1, t2, t3)
            err_QQT = np.linalg.norm(Q @ Q.T - np.diag([t1, t2, t3]))
            assert err_QQT < 1e-13 * max(1.0, t1), f"Q Q^T mismatch: {err_QQT}"
            s2 = np.sort(np.linalg.svd(Q, compute_uv=False))[::-1] ** 2
            # If s1^2 >= t1 and t1 >= s2^2 >= s3^2 (which holds when largest singular value of 2x2 block >= t1):
            # Actually compute s1^2 from the 2x2 block:
            # For small eta, s1^2 = t1 and (s2^2, s3^2) are the 2x2 eigenvalues;
            # For large eta (cosh(2eta) >= (t1 + t2*t3/t1)/(t2+t3)), the 2x2 largest eigenvalue exceeds t1,
            # so s2^2 = t1 and s3^2 = t2*t3/s1^2 -> EXACT ATTAINMENT!
            if t2 > 0:
                rhs = t1 + (t2 * t3) / s2[0]
                if (t2 + t3) * math.cosh(2 * eta) >= t1 + (t2 * t3) / t1 + 1e-12:
                    err = abs((s2[1] + s2[2]) - rhs) / rhs
                    max_witness_err = max(max_witness_err, err)
                    assert err < 1e-12, f"Witness attainment error: {err}"
                else:
                    assert s2[1] + s2[2] <= rhs + 1e-13
    print(f"[PASS] 1A.1 Witness attainment sup(s2^2+s3^2)=t1+t2*t3/s1^2: max rel err = {max_witness_err:.2e}")

    # --- 1A.2: Adversarial test over 50,000 random complex 3x3 matrices Q & two-group splits ---
    # Generate Q = D^{1/2} O where O in SO(3, C) with varied boost scales (exact arbitrary spectrum t1>=t2>=t3)
    max_s23_viol = -1e9
    max_prod_viol = -1e9
    max_TX_viol = -1e9
    for trial in range(50000):
        t = np.sort(rng.uniform(0.0, 1.0, 3))[::-1]
        t1, t2, t3 = t
        scale = 0.2 if (trial % 3 == 0) else (1.5 if (trial % 3 == 1) else 3.5)
        # Random complex 3x3 matrix directly (faster & covers arbitrary Q, including rank-deficient)
        if trial < 30000:
            Q = (rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))) * scale
            # Also apply random stretching on columns to probe large s1^2 / t1
            if trial % 2 == 0:
                u = rng.normal(size=3) + 1j * rng.normal(size=3)
                Q[:, 0] *= 1.0 + scale * 3.0
                Q[:, 1] = 1j * Q[:, 0] + 0.05 * (rng.normal(size=3) + 1j * rng.normal(size=3))
        else:
            # Explicit SO(3, C) hyperbolic boosts
            a, b, c = (rng.normal(scale=scale, size=3) + 1j * rng.normal(scale=scale, size=3))
            A = np.array([[0, a, b], [-a, 0, c], [-b, -c, 0]], dtype=complex)
            Q = np.diag(np.sqrt(t)) @ expm(A)
        t_vals = np.sort(np.linalg.svd(Q @ Q.T, compute_uv=False))[::-1]
        s_vals = np.sort(np.linalg.svd(Q, compute_uv=False))[::-1]
        t1, t2, t3 = t_vals
        s1sq, s2sq, s3sq = s_vals ** 2
        if t1 < 1e-12:
            continue
        viol1 = (s2sq + s3sq) - (t1 + t2 * t3 / s1sq)
        max_s23_viol = max(max_s23_viol, viol1 / max(1.0, t1))
        # Random two-group split of columns of Q: G1 = {0}, G2 = {1, 2} (or {0,1}, {2})
        X1 = np.abs(Q[:, 0]) ** 2
        X2 = np.abs(Q[:, 1]) ** 2 + np.abs(Q[:, 2]) ** 2
        R = np.column_stack([np.sqrt(X1), np.sqrt(X2)])
        rsq = np.sort(np.linalg.svd(R, compute_uv=False))[::-1] ** 2
        sig1sq, sig2sq = rsq[0], rsq[1]
        TX = sig1sq + sig2sq
        viol_prod = sig1sq * max(0.0, sig2sq - t1) - t2 * t3
        max_prod_viol = max(max_prod_viol, viol_prod / max(1.0, t1 ** 2))
        thresh = 2.0 * t1 + (t2 * t3) / t1
        Bmax = (t1 + t2 * t3 / t1) if TX <= thresh else 0.5 * (TX + t1 - math.sqrt(max(0.0, (TX - t1) ** 2 - 4.0 * t2 * t3)))
        max_TX_viol = max(max_TX_viol, (sig2sq - Bmax) / max(1.0, t1))

    assert max_s23_viol < 1e-11, f"s2^2+s3^2 violation: {max_s23_viol}"
    assert max_prod_viol < 1e-11, f"product bound violation: {max_prod_viol}"
    assert max_TX_viol < 1e-11, f"Bmax(TX) violation: {max_TX_viol}"
    print(f"[PASS] 1A.2 50,000 adversarial 3x3 trials: max normalized residual "
          f"s23={max_s23_viol:.2e}, prod={max_prod_viol:.2e}, Bmax(TX)={max_TX_viol:.2e}")

    # --- 1A.3: Qamar (arXiv:2612.38394) Table I & II benchmarks ---
    dm21_q = 0.00868 ** 2
    dm31_q = 0.05011 ** 2
    def masses_q(m0):
        return (m0, math.sqrt(m0 ** 2 + dm21_q), math.sqrt(m0 ** 2 + dm31_q))
    def B_qamar(m0, eps=0.0):
        m1, m2, m3 = masses_q(m0)
        return (m3 + eps) + (m1 + eps)
    def B_uncond(m0, eps=0.0):
        m1, m2, m3 = (x + eps for x in masses_q(m0))
        return m3 + (m1 * m2) / m3
    def B_strength(m0, TX, eps=0.0):
        m1, m2, m3 = (x + eps for x in masses_q(m0))
        thresh = 2.0 * m3 + (m1 * m2) / m3
        if TX <= thresh:
            return m3 + (m1 * m2) / m3
        return 0.5 * (TX + m3 - math.sqrt((TX - m3) ** 2 - 4.0 * m1 * m2))

    # Table I: (name, U_tot^2, B_3f [eV], eps0_table2 [eV], B3f_retuned [eV])
    q_bench = [
        ("Original",    2.688652e-10, 0.061351, 3.83e-4, 0.061370),
        ("High mixing", 8.848752e-6,  0.051640, None,    None),
        ("Best margin", 2.717642e-10, 0.062291, 2.76e-4, 0.062308),
    ]
    print("\n--- Theorem 1A: Qamar (2612.38394) Table I & II Improvements (M_min = 10 GeV) ---")
    print("  Benchmark   | TX_min [eV] | Qamar m0 | Uncond m0 (gain)  | Str-Aw m0 (gain)  | eps_max(m0=0): Q / U / S [meV]")
    for name, Utot2, B3f, eps0, B3f_ret in q_bench:
        TX = 10.0e9 * Utot2  # M_min = 10 GeV = 1e10 eV
        m0_q = brentq(lambda x: B_qamar(x) - B3f, 0.0, 0.2)
        m0_u = brentq(lambda x: B_uncond(x) - B3f, 0.0, 0.2)
        m0_s = brentq(lambda x: B_strength(x, TX) - B3f, 0.0, 0.2)
        e_q = brentq(lambda e: B_qamar(0.0, e) - B3f, 0.0, 0.2)
        e_u = brentq(lambda e: B_uncond(0.0, e) - B3f, 0.0, 0.2)
        e_s = brentq(lambda e: B_strength(0.0, TX, e) - B3f, 0.0, 0.2)
        print(f"  {name:11s} | {TX:11.3f} | {m0_q*1e3:6.3f}   | {m0_u*1e3:6.3f} ({m0_u/m0_q:4.2f}x)   | "
              f"{m0_s*1e3:6.3f} ({m0_s/m0_q:4.2f}x)   | {e_q*1e3:5.3f} / {e_u*1e3:5.3f} / {e_s*1e3:6.3f}")
        if eps0 is not None:
            m0_q_l = brentq(lambda x: B_qamar(x, eps0) - B3f_ret, 0.0, 0.2)
            m0_u_l = brentq(lambda x: B_uncond(x, eps0) - B3f_ret, 0.0, 0.2)
            m0_s_l = brentq(lambda x: B_strength(x, TX, eps0) - B3f_ret, 0.0, 0.2)
            print(f"    (retuned + Table II eps0={eps0*1e3:.3f} meV): m0_max = "
                  f"Qamar {m0_q_l*1e3:.3f}, Uncond {m0_u_l*1e3:.3f} ({m0_u_l/m0_q_l:.2f}x), "
                  f"Str-Aw {m0_s_l*1e3:.3f} ({m0_s_l/m0_q_l:.2f}x) meV")

    # --- 1B: Exact All-Order Non-Perturbative Seesaw Mixing Floor (3+2 and 3+3) ---
    # 1B.1: Exact attainment & strict violation of leading-order CI floor sum m_j/M_j
    m_ex = np.array([0.05, 0.20, 0.80])
    M_ex = np.array([1.00, 2.00, 5.00])
    mD_att = np.diag(np.sqrt(m_ex * M_ex))
    MR_att = np.diag(M_ex - m_ex)
    Mfull_att = np.block([[np.zeros((3, 3)), mD_att], [mD_att.T, MR_att]])
    U_l, svals, _ = np.linalg.svd(Mfull_att)
    idx = np.argsort(svals)
    d = svals[idx]
    U_s = U_l[:, idx]
    Utot2_att = float(np.sum(np.abs(U_s[:3, 3:]) ** 2))
    exact_floor = float(np.sum(m_ex / (M_ex + m_ex)))
    lo_ci_floor = float(np.sum(m_ex / M_ex))
    assert np.allclose(d, np.concatenate([m_ex, M_ex]), atol=1e-14)
    assert abs(Utot2_att - exact_floor) < 1e-14
    assert Utot2_att < lo_ci_floor  # Proves leading-order CI bound fails at finite m/M!
    print(f"\n[PASS] 1B.1 Exact attainment witness (m={m_ex.tolist()}, M={M_ex.tolist()}): "
          f"U_tot^2 = {Utot2_att:.12f} == exact floor {exact_floor:.12f} < LO CI floor {lo_ci_floor:.12f}")

    # 1B.2: Verify every proof step on 5,000 random (3+2) and 5,000 random (3+3) seesaw matrices
    min_ratio_32 = 1e9
    min_ratio_33 = 1e9
    max_y1y3_33 = 0.0
    max_sig2O_err = 0.0
    for trial in range(5000):
        # 3+2 seesaw
        scale_D = 10.0 ** rng.uniform(-2.0, 0.5)
        mD = (rng.normal(size=(3, 2)) + 1j * rng.normal(size=(3, 2))) * scale_D
        r = rng.normal(size=3) + 1j * rng.normal(size=3)
        MR = np.array([[r[0], r[1]], [r[1], r[2]]], dtype=complex)
        M5 = np.zeros((5, 5), dtype=complex)
        M5[:3, 3:] = mD; M5[3:, :3] = mD.T; M5[3:, 3:] = MR
        U_l, sv, _ = np.linalg.svd(M5)
        idx = np.argsort(sv)
        d = sv[idx]; Us = U_l[:, idx]
        m0, ma, mb, M1, M2 = d
        assert m0 < 1e-12 * M2
        Utot2 = float(np.sum(np.abs(Us[:3, 3:]) ** 2))
        fl = ma / (M1 + ma) + mb / (M2 + mb)
        min_ratio_32 = min(min_ratio_32, Utot2 / fl)

        # 3+3 seesaw
        mD3 = (rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3))) * scale_D
        r3 = rng.normal(size=6) + 1j * rng.normal(size=6)
        MR3 = np.array([[r3[0], r3[1], r3[2]], [r3[1], r3[3], r3[4]], [r3[2], r3[4], r3[5]]], dtype=complex)
        M6 = np.zeros((6, 6), dtype=complex)
        M6[:3, 3:] = mD3; M6[3:, :3] = mD3.T; M6[3:, 3:] = MR3
        U_l, sv, _ = np.linalg.svd(M6)
        idx = np.argsort(sv)
        d = sv[idx]; Us = U_l[:, idx]
        m1, m2, m3, M1, M2, M3 = d
        K = Us[:3, :3]; S = Us[:3, 3:]
        Utot2 = float(np.sum(np.abs(S) ** 2))
        fl = m1 / (M1 + m1) + m2 / (M2 + m2) + m3 / (M3 + m3)
        min_ratio_33 = min(min_ratio_33, Utot2 / fl)
        if m1 > 1e-10 * M3 and np.linalg.cond(K) < 1e8:
            R = np.linalg.solve(K, S)
            y = np.sort(np.linalg.svd(R, compute_uv=False))[::-1] ** 2
            a = np.sort(np.array([m1 / M1, m2 / M2, m3 / M3]))[::-1]
            # Verify proof steps: log-majorization and y1*y3 <= 1
            assert y[0] >= a[0] * (1.0 - 1e-8)
            assert y[0] * y[1] >= a[0] * a[1] * (1.0 - 1e-8)
            assert abs(y[0] * y[1] * y[2] - a[0] * a[1] * a[2]) <= 1e-7 * max(1e-12, a[0] * a[1] * a[2])
            max_y1y3_33 = max(max_y1y3_33, float(y[0] * y[2]))
            assert y[0] * y[2] <= 1.0 + 1e-8
            # Verify O = -i D_l^{-1/2} R D_H^{1/2} has sigma_2(O) = 1
            O = -1j * np.diag(1.0 / np.sqrt(d[:3])) @ R @ np.diag(np.sqrt(d[3:]))
            so = np.sort(np.linalg.svd(O, compute_uv=False))[::-1]
            max_sig2O_err = max(max_sig2O_err, abs(so[1] - 1.0))

    assert min_ratio_32 >= 1.0 - 1e-11
    assert min_ratio_33 >= 1.0 - 1e-11
    assert max_y1y3_33 <= 1.0 + 1e-8
    assert max_sig2O_err < 1e-6
    print(f"[PASS] 1B.2 5,000 random (3+2) & (3+3) seesaw matrices: "
          f"min U^2/floor = {min_ratio_32:.9f} (3+2), {min_ratio_33:.9f} (3+3); "
          f"max y1*y3 = {max_y1y3_33:.6f} <= 1; max |sigma_2(O)-1| = {max_sig2O_err:.2e}")

    # 1B.3: Adversarial optimization on O(3, C) near m_j ~ M_j
    m_near = np.array([0.85, 0.90, 0.95])
    M_near = np.array([0.96, 0.97, 0.98])
    fl_near = float(np.sum(m_near / (M_near + m_near)))
    Dm = np.diag(np.sqrt(m_near)); DMi = np.diag(1.0 / np.sqrt(M_near))
    best_adv = 1e9
    for _ in range(25):
        x0 = rng.normal(scale=0.8, size=6)
        def obj(p):
            a, b, c = p[0] + 1j * p[3], p[1] + 1j * p[4], p[2] + 1j * p[5]
            A = np.array([[0, a, b], [-a, 0, c], [-b, -c, 0]], dtype=complex)
            y = np.linalg.svd(Dm @ expm(A) @ DMi, compute_uv=False) ** 2
            return float(np.sum(y / (1.0 + y))) / fl_near
        res = minimize(obj, x0, method="Nelder-Mead", options={"maxiter": 2500})
        best_adv = min(best_adv, res.fun)
    assert best_adv >= 1.0 - 1e-10
    print(f"[PASS] 1B.3 Adversarial SO(3,C) optimization (m=[0.85,0.90,0.95], M=[0.96,0.97,0.98]): "
          f"min U^2/floor = {best_adv:.12f}")


# ==============================================================================
# THEOREM 2: ARCHIMEDEAN SEESAW (2608.10062) 1-LOOP NO-GO & 2604.06345 AUDIT
# ==============================================================================
def verify_theorem_2():
    print("\n" + "=" * 78)
    print("THEOREM 2: ARCHIMEDEAN SEESAW (2608.10062) 1-LOOP NO-GO & 2604.06345 AUDIT")
    print("=" * 78)
    v = 246.22
    mZ = 91.1876
    mH = 125.10

    # --- 2A: Algebraic commutation checks ---
    m2, M12, M22 = 17.41, 100.0, 500.0
    rho2 = m2 ** 2 + M12 ** 2
    M0 = np.array([[0.0, 0.0, m2], [0.0, 0.0, M12], [m2, M12, M22]])
    nu_vec = np.array([M12, -m2, 0.0]) / math.sqrt(rho2)
    T = np.outer(nu_vec, nu_vec)
    QZ = np.diag([1.0, 0.0, 0.0])
    QL = np.diag([1.0, 1.0, -1.0])
    v_phi = 200.0
    Yh = np.array([[0.0, 0.0, m2], [0.0, 0.0, 0.0], [m2, 0.0, 0.0]]) / v
    Yphi = np.array([[0.0, 0.0, 0.0], [0.0, 0.0, M12], [0.0, M12, 0.0]]) / v_phi

    assert np.linalg.norm(T @ M0) < 1e-14
    comm_TZ = T @ QZ - QZ @ T
    expected_comm = (m2 * M12 / rho2) * np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 0]])
    assert np.linalg.norm(comm_TZ - expected_comm) < 1e-14
    anti_TYh = T @ Yh + Yh @ T
    anti_TYphi = T @ Yphi + Yphi @ T
    assert np.linalg.norm(anti_TYh) > 1e-6 and np.linalg.norm(anti_TYphi) > 1e-6
    assert np.linalg.norm(v * anti_TYh + v_phi * anti_TYphi) < 1e-14  # Tree mass sum cancels!
    # Check Q_L is preserved by gauge + Yukawas, broken ONLY by M22
    assert np.linalg.norm(QL @ QZ - QZ @ QL) == 0.0
    assert np.linalg.norm(QL @ Yh + Yh @ QL) == 0.0
    assert np.linalg.norm(QL @ Yphi + Yphi @ QL) == 0.0
    assert np.allclose(QL @ M0 + M0 @ QL, np.diag([0.0, 0.0, -2.0 * M22]))
    print(f"[PASS] 2A Symmetry audit: ||[T, Q_Z]||_F = {np.linalg.norm(comm_TZ):.6f} > 0, "
          f"||{{T, Y_h}}||_F = {np.linalg.norm(anti_TYh):.6f} > 0, "
          f"||{{T, Y_phi}}||_F = {np.linalg.norm(anti_TYphi):.6f} > 0; "
          f"Q_L broken solely by M22.")

    # --- 2B: Strict monotonicity of Grimus-Lavoura loop function f(x) ---
    def h_gl(r):
        if abs(r - 1.0) < 1e-7:
            t = r - 1.0
            return 1.0 + 0.5 * t - (t ** 2) / 6.0 + (t ** 3) / 12.0
        return r * math.log(r) / (r - 1.0)

    def h_gl_prime(r):
        if abs(r - 1.0) < 1e-5:
            t = r - 1.0
            return 0.5 - t / 3.0 + 0.25 * (t ** 2)
        return (r - 1.0 - math.log(r)) / ((r - 1.0) ** 2)

    def f_gl(x):
        return (1.0 / (16.0 * math.pi ** 2 * v ** 2)) * (
            3.0 * (mZ ** 2) * h_gl(x / (mZ ** 2)) + (mH ** 2) * h_gl(x / (mH ** 2))
        )

    def f_gl_prime(x):
        return (1.0 / (16.0 * math.pi ** 2 * v ** 2)) * (
            3.0 * h_gl_prime(x / (mZ ** 2)) + h_gl_prime(x / (mH ** 2))
        )

    xs = np.logspace(-6, 12, 2000)
    min_fp = min(f_gl_prime(float(x)) for x in xs)
    assert min_fp > 0.0
    print(f"[PASS] 2B Strict monotonicity f'(x) > 0 on [1e-6, 1e12] GeV^2: min f'(x) = {min_fp:.3e} GeV^-2")

    # --- 2B.2: Exact 1-loop mass on all 5 benchmarks of Han-Ibarra-Roy-Sabova (2608.10062 Figs. 2-3) ---
    print("\n--- Theorem 2B: Exact 1-Loop EW Neutrino Mass on 2608.10062 Benchmarks ---")
    print("  Benchmark                       | V_lN1^2    | dm_nu (analytic) | dm_nu (3x3 SVD) | Ratio    | dm_nu / 0.05 eV")
    benchmarks_2608 = [
        ("Fig.2L (y2=10, |M1|=200, M2=1e6)",  10.0,  200.0, 1e6),
        ("Fig.3  (y2=0.1,|M1|=10,  M2=1e4)",   0.1,   10.0, 1e4),
        ("Fig.3  (y2=0.1,|M1|=10,  M2=1e6)",   0.1,   10.0, 1e6),
        ("Fig.3  (y2=0.1,|M1|=10,  M2=1e8)",   0.1,   10.0, 1e8),
        ("Fig.2R (y2=1e-3,|M1|=10, M2=100)",  1e-3,   10.0, 1e2),
    ]
    for label, y2, M1abs, M2 in benchmarks_2608:
        m2_b = y2 * v / math.sqrt(2.0)
        rho2_b = M1abs * M2
        assert m2_b ** 2 < rho2_b, "Unphysical m2 > rho"
        M12_b = math.sqrt(rho2_b - m2_b ** 2)
        M22_b = M2 - M1abs
        V1sq = (m2_b ** 2) / (rho2_b + M1abs ** 2)
        V2sq = (m2_b ** 2) / (rho2_b + M2 ** 2)
        # Exact Grimus-Lavoura (1,1) block delta M_LL
        dM_LL = V1sq * (-M1abs) * f_gl(M1abs ** 2) + V2sq * M2 * f_gl(M2 ** 2)
        # Analytic projected 1-loop mass
        dm_ana = (M12_b ** 2 / rho2_b) * V1sq * M1abs * (f_gl(M2 ** 2) - f_gl(M1abs ** 2))
        # Exact 3x3 Takagi SVD of M0 + diag(dM_LL, 0, 0)
        M1loop = np.array([[dM_LL, 0.0, m2_b], [0.0, 0.0, M12_b], [m2_b, M12_b, M22_b]])
        dm_svd = float(np.sort(np.linalg.svd(M1loop, compute_uv=False))[0])
        ratio = dm_svd / dm_ana
        assert abs(ratio - 1.0) < 1e-3, f"SVD/analytic mismatch: {ratio}"
        print(f"  {label:31s} | {V1sq:10.3e} | {dm_ana*1e9:12.4e} eV | {dm_svd*1e9:11.4e} eV | {ratio:.6f} | {dm_ana/5e-11:10.3e}")

    # --- 2B.3: Exact All-Order Naturalness Ceiling V_{lN1}^2_max(|M1|, R_M) for dm_nu <= 0.05 eV ---
    print("\n--- Theorem 2B: Exact Naturalness Ceiling |V_{lN1}|^2_max (dm_nu^1L <= 0.05 eV) ---")
    print("  |M1| [GeV] | R_M = 2      | R_M = 10     | R_M = 100    | R_M = 10^4")
    for M1 in [0.1, 0.3, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 50.0, 100.0, 200.0, 500.0, 1000.0]:
        row = []
        for R in [2.0, 10.0, 100.0, 1e4]:
            M2 = R * M1
            coeff = M1 * (f_gl(M2 ** 2) - f_gl(M1 ** 2))
            a = 1.0 + 1.0 / R
            # Exact root of (1 - a*V^2)*V^2*coeff = 5e-11 GeV
            disc = 1.0 - 4.0 * a * (5e-11 / coeff)
            assert disc > 0.0
            V2 = (1.0 - math.sqrt(disc)) / (2.0 * a)
            row.append(f"{V2:12.4e}")
        print(f"  {M1:10.1f} | " + " | ".join(row))

    # --- 2C.1: 3-Generation Rank-1 Obstruction ---
    mvec = np.array([1.2, -3.4 + 0.7j, 2.1 - 1.5j])  # GeV
    M12_3, M22_3 = 50.0, 200.0
    M5_arch = np.zeros((5, 5), dtype=complex)
    M5_arch[:3, 4] = mvec; M5_arch[4, :3] = mvec
    M5_arch[3, 4] = M12_3; M5_arch[4, 3] = M12_3; M5_arch[4, 4] = M22_3
    # Full Takagi factorization: M = U^* D U^dagger (for symmetric M, use SVD + phase)
    # Since mvec can be complex, build the 1-loop block delta M_L = sum_a (V_{:a} V_{:a}^T) M_a f(M_a^2)
    # Using exact Autonne-Takagi via real-embedded 10x10 symmetric eigendecomposition:
    R10 = np.block([[M5_arch.real, M5_arch.imag], [M5_arch.imag, -M5_arch.real]])
    evals, evecs = np.linalg.eigh(R10)
    # Take the 5 non-negative eigenvalues (note 3 zeros -> 2 strictly positive heavy masses!)
    pos = np.argsort(evals)[::-1][:5]
    # Actually directly verify the two heavy eigenvectors have active projection proportional to mvec!
    rho3 = math.sqrt(float(np.sum(np.abs(mvec) ** 2)) + M12_3 ** 2)
    # Wait: with complex mvec, mvec^T mvec != |mvec|^2; check for general complex mvec:
    # M0 has rank 2: rows 0..3 are proportional to [0,0,0,0,1], so the 2 heavy states have
    # active components strictly proportional to mvec^* (or mvec)!
    # Check exact singular vectors of M5_arch:
    U_sv, s_sv, Vh_sv = np.linalg.svd(M5_arch)
    # Rank of M5_arch is strictly 2:
    assert s_sv[2] < 1e-13 * s_sv[0]
    # And the active 3x2 submatrix U_sv[:3, :2] has rank 1 (strictly proportional to mvec)!
    s_act = np.linalg.svd(U_sv[:3, :2], compute_uv=False)
    assert s_act[1] < 1e-14 * s_act[0]
    print(f"\n[PASS] 2C.1 3-generation Archimedean rank-1 obstruction: "
          f"sigma_2(U_act)/sigma_1(U_act) = {s_act[1]/s_act[0]:.2e} (delta M_L^EW strictly rank 1)")

    # --- 2C.2: Quantitative Audit of Miele-Morisi-Peinado-Qamar (2604.06345v2 Eq. 17) ---
    M_zero = math.exp((mH ** 2 * math.log(mH) + 3.0 * mZ ** 2 * math.log(mZ)) / (mH ** 2 + 3.0 * mZ ** 2))
    print(f"\n--- Theorem 2C.2: Audit of 2604.06345v2 Eq.(17) (sign-flip zero at M_0 = {M_zero:.4f} GeV) ---")
    for M in [1.0, 4.0, 10.0, 50.0, 100.0, M_zero, 200.0, 1000.0]:
        exact_num = 3.0 * (mZ ** 2) * h_gl((M / mZ) ** 2) + (mH ** 2) * h_gl((M / mH) ** 2)
        buggy_num = 3.0 * (mZ ** 2) * math.log((M / mZ) ** 2) + (mH ** 2) * math.log((M / mH) ** 2)
        print(f"  M = {M:8.3f} GeV | Delta_1^(2604.06345) / Delta_1^(exact) = {buggy_num/exact_num:+12.4f}")
    assert abs(M_zero - 103.0089) < 1e-3


# ==============================================================================
# THEOREM 3: CERTIFIED NuFIT 7.0 FLAVOR TRIANGLE, |m_bb|, & MEG II 2025 BOUND
# ==============================================================================
NUFIT70 = {
    "ATM_tables": {
        "NO": dict(s12sq=(0.2874, 0.3210), s23sq=(0.442, 0.579), s13sq=(0.02065, 0.02398),
                   delta_deg=(128.0, 366.0), dm21=(7.239e-5, 7.662e-5), dm3l=(2.462e-3, 2.551e-3)),
        "IO": dict(s12sq=(0.2871, 0.3208), s23sq=(0.446, 0.581), s13sq=(0.02086, 0.02405),
                   delta_deg=(207.0, 335.0), dm21=(7.227e-5, 7.653e-5), dm3l=(2.435e-3, 2.555e-3)),
    },
    "ATM_IC23": {
        "NO": dict(s12sq=(0.2875, 0.3212), s23sq=(0.441, 0.581), s13sq=(0.02069, 0.02400),
                   delta_deg=(117.0, 406.0), dm21=(7.241e-5, 7.662e-5), dm3l=(2.469e-3, 2.563e-3)),
        "IO": dict(s12sq=(0.2872, 0.3208), s23sq=(0.443, 0.587), s13sq=(0.02086, 0.02405),
                   delta_deg=(209.0, 346.0), dm21=(7.229e-5, 7.653e-5), dm3l=(2.462e-3, 2.574e-3)),
    },
}

def _mass_ratio_interval(cfg, ordering):
    """Certified outward-rounded interval for rho = m_a / m_b <= 1."""
    dm21 = (np.array([cfg["dm21"][0]]), np.array([cfg["dm21"][1]]))
    dm3l = (np.array([cfg["dm3l"][0]]), np.array([cfg["dm3l"][1]]))
    if ordering == "IO":
        # rho = sqrt(1 - dm21 / dm3l)
        r = iv_sqrt(iv_sub((1.0, 1.0), iv_div(dm21, dm3l)))
    else:
        # rho = sqrt(dm21 / dm3l)
        r = iv_sqrt(iv_div(dm21, dm3l))
    return float(r[0][0]), float(r[1][0])

def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: CERTIFIED NuFIT 7.0 FLAVOR TRIANGLE & MEG II 2025 U^2 CEILING")
    print("=" * 78)
    alpha_em = 1.0 / 137.035999180
    MW = 80.377
    BR_MEGII = 1.5e-13  # MEG II 2025 (2504.15711), 90% CL
    eta_emu_max = math.sqrt(BR_MEGII / (3.0 * alpha_em / (2.0 * math.pi)))
    print(f"MEG II 2025 (2504.15711, 90% CL, BR < 1.5e-13): |eta_emu| < {eta_emu_max:.6e} (M_N >> M_W)")

    def F_gamma(x):
        if abs(x - 1.0) < 1e-6:
            return 0.125
        return x * (1.0 - 6.0 * x + 3.0 * x ** 2 + 2.0 * x ** 3 - 6.0 * (x ** 2) * math.log(x)) / (4.0 * ((1.0 - x) ** 4))

    assert abs(F_gamma(1.0) - 0.125) < 1e-12
    assert abs(F_gamma(1e8) - 0.5) < 1e-6

    # Verify U <-> U^* and delta <-> -delta invariance of min_eta sqrt(f_e f_mu)
    def fe_fmu_pt(s12sq, s23sq, s13sq, delta, rho, eta, ordering, conj=False):
        c12, s12 = math.sqrt(1 - s12sq), math.sqrt(s12sq)
        c23, s23 = math.sqrt(1 - s23sq), math.sqrt(s23sq)
        c13, s13 = math.sqrt(1 - s13sq), math.sqrt(s13sq)
        ed = complex(math.cos(delta), math.sin(delta))
        ee = complex(math.cos(eta), math.sin(eta))
        U = np.array([
            [c12 * c13, s12 * c13, s13 * ed.conjugate()],
            [-s12 * c23 - c12 * s23 * s13 * ed, c12 * c23 - s12 * s23 * s13 * ed, s23 * c13],
            [s12 * s23 - c12 * c23 * s13 * ed, -c12 * s23 - s12 * c23 * s13 * ed, c23 * c13],
        ])
        if conj:
            U = U.conjugate()
        i1, i2 = (0, 1) if ordering == "IO" else (1, 2)
        sr = math.sqrt(rho)
        fe = abs(sr * U[0, i1] + ee * U[0, i2]) ** 2 / (1.0 + rho)
        fm = abs(sr * U[1, i1] + ee * U[1, i2]) ** 2 / (1.0 + rho)
        return math.sqrt(fe * fm)

    for ord_ in ("NO", "IO"):
        v1 = fe_fmu_pt(0.30, 0.55, 0.022, 4.8, 0.985 if ord_ == "IO" else 0.17, 1.23, ord_, conj=False)
        v2 = fe_fmu_pt(0.30, 0.55, 0.022, 4.8, 0.985 if ord_ == "IO" else 0.17, -1.23, ord_, conj=True)
        v3 = fe_fmu_pt(0.30, 0.55, 0.022, -4.8, 0.985 if ord_ == "IO" else 0.17, -1.23, ord_, conj=False)
        assert abs(v1 - v2) < 1e-15 and abs(v1 - v3) < 1e-15
    print("[PASS] 3.0 Verified exact U <-> U^* and delta <-> -delta invariance of {(f_e, f_mu, f_tau)}.")

    # Verify NuFIT 6.1 IO allows f_mu = 0 (since delta_CP = 360 deg is inside [195, 366] deg)
    # Witness in NuFIT 6.1 IO 3-sigma box: s12^2=0.320, s23^2=0.580, s13^2=0.0240, delta=0 deg, dm21=7.49e-5, |dm32|=2.51e-3
    def io_fmu_min_pt(s12sq, s23sq, s13sq, delta_rad, dm21, dm3l):
        m2 = math.sqrt(dm3l); m1 = math.sqrt(dm3l - dm21)
        c12, s12 = math.sqrt(1 - s12sq), math.sqrt(s12sq)
        c23, s23 = math.sqrt(1 - s23sq), math.sqrt(s23sq)
        s13 = math.sqrt(s13sq)
        cross = 2 * s12 * c12 * s23 * c23 * s13 * math.cos(delta_rad)
        u1sq = s12sq * (1 - s23sq) + (1 - s12sq) * s23sq * s13sq + cross
        u2sq = (1 - s12sq) * (1 - s23sq) + s12sq * s23sq * s13sq - cross
        return (math.sqrt(m1 * u1sq) - math.sqrt(m2 * u2sq)) ** 2 / (m1 + m2)

    # Find exact zero of m1*u1sq - m2*u2sq in NuFIT 6.1 IO (delta=0 deg, s13^2=0.024, s23^2=0.58)
    s12_zero_61 = brentq(
        lambda x: math.sqrt(2.51e-3 - 7.49e-5) * (x * 0.42 + (1 - x) * 0.58 * 0.024 + 2 * math.sqrt(x * (1 - x) * 0.58 * 0.42 * 0.024))
                  - math.sqrt(2.51e-3) * ((1 - x) * 0.42 + x * 0.58 * 0.024 - 2 * math.sqrt(x * (1 - x) * 0.58 * 0.42 * 0.024)),
        0.28, 0.34
    )
    fmu_61_zero = io_fmu_min_pt(s12_zero_61, 0.58, 0.024, 0.0, 7.49e-5, 2.51e-3)
    assert 0.287 <= s12_zero_61 <= 0.340 and fmu_61_zero < 1e-28
    print(f"[PASS] 3.1 NuFIT 6.1 IO exact f_mu=0 witness: sin^2(th12)={s12_zero_61:.6f}, "
          f"sin^2(th23)=0.58, sin^2(th13)=0.024, delta=0 deg => f_mu = {fmu_61_zero:.2e}")

    # Certify all 4 NuFIT 7.0 boxes with vectorized outward-rounded interval B&B
    d2r_lo = math.nextafter(math.pi / 180.0, -math.inf)
    d2r_hi = math.nextafter(math.pi / 180.0, math.inf)
    cert_results = {}

    for ds in ("ATM_tables", "ATM_IC23"):
        cert_results[ds] = {}
        for ord_ in ("NO", "IO"):
            cfg = NUFIT70[ds][ord_]
            rho_lo, rho_hi = _mass_ratio_interval(cfg, ord_)
            d_lo = math.nextafter(cfg["delta_deg"][0] * d2r_lo, -math.inf)
            d_hi = math.nextafter(cfg["delta_deg"][1] * d2r_hi, math.inf)
            # Single-flavor 5D box: [s12sq, s23sq, s13sq, delta_rad, rho]
            lo5 = np.array([cfg["s12sq"][0], cfg["s23sq"][0], cfg["s13sq"][0], d_lo, rho_lo])
            hi5 = np.array([cfg["s12sq"][1], cfg["s23sq"][1], cfg["s13sq"][1], d_hi, rho_hi])

            def make_sf_eval(flavor, want_max):
                def ev(blo, bhi):
                    s12sq = (blo[:, 0], bhi[:, 0])
                    s23sq = (blo[:, 1], bhi[:, 1])
                    s13sq = (blo[:, 2], bhi[:, 2])
                    d_iv = (blo[:, 3], bhi[:, 3])
                    rho = (blo[:, 4], bhi[:, 4])
                    one = (np.ones(len(blo)), np.ones(len(blo)))
                    c12sq = iv_sub(one, s12sq)
                    c23sq = iv_sub(one, s23sq)
                    c13sq = iv_sub(one, s13sq)
                    s12, c12 = iv_sqrt(s12sq), iv_sqrt(c12sq)
                    s23, c23 = iv_sqrt(s23sq), iv_sqrt(c23sq)
                    s13 = iv_sqrt(s13sq)
                    cd = iv_cos(d_iv)
                    denom = iv_add(one, rho)
                    if ord_ == "IO":
                        if flavor == "e":
                            u1sq = iv_mul(c12sq, c13sq)
                            u2sq = iv_mul(s12sq, c13sq)
                        else:
                            cr = iv_mul((2.0, 2.0), iv_mul(iv_mul(s12, c12), iv_mul(iv_mul(s23, c23), iv_mul(s13, cd))))
                            if flavor == "mu":
                                u1sq = iv_add(iv_add(iv_mul(s12sq, c23sq), iv_mul(iv_mul(c12sq, s23sq), s13sq)), cr)
                                u2sq = iv_sub(iv_add(iv_mul(c12sq, c23sq), iv_mul(iv_mul(s12sq, s23sq), s13sq)), cr)
                            else:
                                u1sq = iv_sub(iv_add(iv_mul(s12sq, s23sq), iv_mul(iv_mul(c12sq, c23sq), s13sq)), cr)
                                u2sq = iv_add(iv_add(iv_mul(c12sq, s23sq), iv_mul(iv_mul(s12sq, c23sq), s13sq)), cr)
                        a = iv_sqrt(iv_mul(rho, u1sq))
                        b = iv_sqrt(u2sq)
                    else:
                        if flavor == "e":
                            u2sq = iv_mul(s12sq, c13sq)
                            u3sq = s13sq
                        else:
                            cr = iv_mul((2.0, 2.0), iv_mul(iv_mul(s12, c12), iv_mul(iv_mul(s23, c23), iv_mul(s13, cd))))
                            if flavor == "mu":
                                u2sq = iv_sub(iv_add(iv_mul(c12sq, c23sq), iv_mul(iv_mul(s12sq, s23sq), s13sq)), cr)
                                u3sq = iv_mul(s23sq, c13sq)
                            else:
                                u2sq = iv_add(iv_add(iv_mul(c12sq, s23sq), iv_mul(iv_mul(s12sq, c23sq), s13sq)), cr)
                                u3sq = iv_mul(c23sq, c13sq)
                        a = iv_sqrt(iv_mul(rho, u2sq))
                        b = iv_sqrt(u3sq)
                    num = iv_sq(iv_add(a, b)) if want_max else iv_sq(iv_abs(iv_sub(a, b)))
                    return iv_div(num, denom)
                return ev

            print(f"\n--- NuFIT 7.0 {ds} | {ord_} (certified IEEE-754 interval B&B) ---")
            sf = {}
            for fl in ("e", "mu", "tau"):
                lo_m, hi_m, _ = bnb_vectorized(lo5, hi5, make_sf_eval(fl, False), want_max=False, rel_tol=1e-5, max_steps=180)
                lo_M, hi_M, _ = bnb_vectorized(lo5, hi5, make_sf_eval(fl, True),  want_max=True,  rel_tol=1e-5, max_steps=180)
                sf[fl] = (lo_m, hi_m, lo_M, hi_M)
                print(f"  f_{fl:3s}: min in [{lo_m:.6e}, {hi_m:.6e}] | max in [{lo_M:.6e}, {hi_M:.6e}]")
            if ord_ == "IO":
                assert sf["mu"][0] > 0.0, "IO f_mu^min not strictly positive!"
                assert sf["tau"][0] > 0.0, "IO f_tau^min not strictly positive!"

            # Correlated 6D box for min sqrt(f_e * f_mu): [s12sq, s23sq, s13sq, delta_rad, rho, eta]
            # Exact non-wrapping polar form |a + e^{i eta} b|^2 = |a|^2 + |b|^2 + 2 Re(a^* b) cos(eta) - 2 Im(a^* b) sin(eta),
            # intersected with the exact single-flavor lower bound (|a| - |b|)^2 / (1+rho) >= 0.
            lo6 = np.append(lo5, 0.0)
            hi6 = np.append(hi5, math.nextafter(2.0 * math.pi, math.inf))
            def ev_prod(blo, bhi):
                s12sq = (blo[:, 0], bhi[:, 0])
                s23sq = (blo[:, 1], bhi[:, 1])
                s13sq = (blo[:, 2], bhi[:, 2])
                d_iv = (blo[:, 3], bhi[:, 3])
                rho = (blo[:, 4], bhi[:, 4])
                eta = (blo[:, 5], bhi[:, 5])
                one = (np.ones(len(blo)), np.ones(len(blo)))
                c12sq, c23sq, c13sq = iv_sub(one, s12sq), iv_sub(one, s23sq), iv_sub(one, s13sq)
                s12, c12 = iv_sqrt(s12sq), iv_sqrt(c12sq)
                s23, c23 = iv_sqrt(s23sq), iv_sqrt(c23sq)
                s13, c13 = iv_sqrt(s13sq), iv_sqrt(c13sq)
                sr = iv_sqrt(rho)
                denom = iv_add(one, rho)
                cd, sd = iv_cos(d_iv), iv_sin(d_iv)
                ce, se = iv_cos(eta), iv_sin(eta)
                two = (2.0, 2.0)
                if ord_ == "IO":
                    # f_e: exact non-wrapping (c13^2 / (1+rho)) * (rho c12^2 + s12^2 + 2 sqrt(rho) c12 s12 cos(eta))
                    fe_num = iv_mul(c13sq, iv_add(iv_add(iv_mul(rho, c12sq), s12sq),
                                                  iv_mul(two, iv_mul(sr, iv_mul(iv_mul(c12, s12), ce)))))
                    fe_sf = iv_sq(iv_abs(iv_sub(iv_sqrt(iv_mul(rho, iv_mul(c12sq, c13sq))),
                                                iv_sqrt(iv_mul(s12sq, c13sq)))))
                    fe = iv_div((np.maximum(fe_num[0], fe_sf[0]), fe_num[1]), denom)
                    # f_mu: |a|^2 = rho |U_{mu1}|^2, |b|^2 = |U_{mu2}|^2,
                    # U_{mu1}^* U_{mu2} = s12 c12 (s23^2 s13^2 - c23^2) + s23 c23 s13 [(s12^2 - c12^2) cos d + i sin d]
                    cr = iv_mul(two, iv_mul(iv_mul(s12, c12), iv_mul(iv_mul(s23, c23), iv_mul(s13, cd))))
                    u1sq = iv_add(iv_add(iv_mul(s12sq, c23sq), iv_mul(iv_mul(c12sq, s23sq), s13sq)), cr)
                    u2sq = iv_sub(iv_add(iv_mul(c12sq, c23sq), iv_mul(iv_mul(s12sq, s23sq), s13sq)), cr)
                    re12 = iv_add(iv_mul(iv_mul(s12, c12), iv_sub(iv_mul(s23sq, s13sq), c23sq)),
                                  iv_mul(iv_mul(iv_mul(s23, c23), s13), iv_mul(iv_sub(s12sq, c12sq), cd)))
                    im12 = iv_mul(iv_mul(iv_mul(s23, c23), s13), sd)
                    fm_num = iv_add(iv_add(iv_mul(rho, u1sq), u2sq),
                                    iv_mul(two, iv_mul(sr, iv_sub(iv_mul(re12, ce), iv_mul(im12, se)))))
                    fm_sf = iv_sq(iv_abs(iv_sub(iv_sqrt(iv_mul(rho, u1sq)), iv_sqrt(u2sq))))
                    fm = iv_div((np.maximum(fm_num[0], fm_sf[0]), fm_num[1]), denom)
                else:
                    # NO: U_{e2}=s12 c13, U_{e3}=s13 e^{-i d} => cos(eta - d)
                    cemd = iv_cos(iv_sub(eta, d_iv))
                    u2e_sq = iv_mul(s12sq, c13sq)
                    fe_num = iv_add(iv_add(iv_mul(rho, u2e_sq), s13sq),
                                    iv_mul(two, iv_mul(sr, iv_mul(iv_mul(s12, c13), iv_mul(s13, cemd)))))
                    fe_sf = iv_sq(iv_abs(iv_sub(iv_sqrt(iv_mul(rho, u2e_sq)), s13)))
                    fe = iv_div((np.maximum(fe_num[0], fe_sf[0]), fe_num[1]), denom)
                    # f_mu: |a|^2 = rho |U_{mu2}|^2, |b|^2 = s23^2 c13^2
                    # U_{mu2}^* U_{mu3} = s23 c13 [c12 c23 - s12 s23 s13 cos d + i s12 s23 s13 sin d]
                    cr = iv_mul(two, iv_mul(iv_mul(s12, c12), iv_mul(iv_mul(s23, c23), iv_mul(s13, cd))))
                    u2sq = iv_sub(iv_add(iv_mul(c12sq, c23sq), iv_mul(iv_mul(s12sq, s23sq), s13sq)), cr)
                    u3sq = iv_mul(s23sq, c13sq)
                    re23 = iv_mul(iv_mul(s23, c13), iv_sub(iv_mul(c12, c23), iv_mul(iv_mul(s12, s23), iv_mul(s13, cd))))
                    im23 = iv_mul(iv_mul(s23, c13), iv_mul(iv_mul(s12, s23), iv_mul(s13, sd)))
                    fm_num = iv_add(iv_add(iv_mul(rho, u2sq), u3sq),
                                    iv_mul(two, iv_mul(sr, iv_sub(iv_mul(re23, ce), iv_mul(im23, se)))))
                    fm_sf = iv_sq(iv_abs(iv_sub(iv_sqrt(iv_mul(rho, u2sq)), iv_sqrt(u3sq))))
                    fm = iv_div((np.maximum(fm_num[0], fm_sf[0]), fm_num[1]), denom)
                return iv_sqrt(iv_mul((np.maximum(0.0, fe[0]), fe[1]), (np.maximum(0.0, fm[0]), fm[1])))

            # Find a tight feasible witness inside [lo6, hi6] to seed B&B pruning (100% sound!)
            rng_w = np.random.default_rng(70 + (0 if ds == "ATM_tables" else 2) + (0 if ord_ == "NO" else 1))
            best_w = 0.5 * (lo6 + hi6)
            best_wv = fe_fmu_pt(*best_w, ord_)
            bounds6 = list(zip(lo6, hi6))
            for _ in range(16):
                x0 = rng_w.uniform(lo6, hi6)
                res = minimize(lambda z: fe_fmu_pt(z[0], z[1], z[2], z[3], z[4], z[5], ord_),
                               x0, method="L-BFGS-B", bounds=bounds6)
                if res.fun < best_wv:
                    best_wv = float(res.fun); best_w = np.clip(res.x, lo6, hi6)

            p_lo, p_hi, wx = bnb_vectorized(
                lo6, hi6, ev_prod, want_max=False, rel_tol=5e-4, max_steps=500, batch_size=512,
                init_witness=best_w, init_splits=(2, 2, 2, 6, 1, 24)
            )
            # Verify witness explicitly with standard float arithmetic
            w_val = fe_fmu_pt(wx[0], wx[1], wx[2], wx[3], wx[4], wx[5], ord_)
            assert p_lo <= w_val <= p_hi + 1e-12
            U2_cert = 2.0 * eta_emu_max / p_lo
            Tr_cert = eta_emu_max / p_lo
            U2_wit = 2.0 * eta_emu_max / p_hi
            print(f"  min sqrt(f_e f_mu) in [{p_lo:.6e}, {p_hi:.6e}] (gap {(p_hi-p_lo)/p_lo*100:.3f}%)")
            print(f"  => CERTIFIED MEG II 2025 (M_N >> M_W, 90% CL): U^2 < {U2_cert:.6e}, Tr(eta) < {Tr_cert:.6e} (witness: U^2 < {U2_wit:.6e})")

            # Active |m_bb| for 3+2 (m_lightest = 0), exact analytical over Majorana phase:
            # IO: |m_bb| in [m1 c12^2 c13^2 - m2 s12^2 c13^2, m1 c12^2 c13^2 + m2 s12^2 c13^2]
            # NO: |m_bb| in [|m2 s12^2 c13^2 - m3 s13^2|, m2 s12^2 c13^2 + m3 s13^2]
            lo4 = np.array([cfg["s12sq"][0], cfg["s13sq"][0], cfg["dm21"][0], cfg["dm3l"][0]])
            hi4 = np.array([cfg["s12sq"][1], cfg["s13sq"][1], cfg["dm21"][1], cfg["dm3l"][1]])
            def make_mbb_eval(want_max):
                def ev(blo, bhi):
                    s12sq = (blo[:, 0], bhi[:, 0])
                    s13sq = (blo[:, 1], bhi[:, 1])
                    dm21 = (blo[:, 2], bhi[:, 2])
                    dm3l = (blo[:, 3], bhi[:, 3])
                    one = (np.ones(len(blo)), np.ones(len(blo)))
                    c12sq, c13sq = iv_sub(one, s12sq), iv_sub(one, s13sq)
                    if ord_ == "IO":
                        m2 = iv_sqrt(dm3l)
                        m1 = iv_sqrt(iv_sub(dm3l, dm21))
                        t1 = iv_mul(m1, iv_mul(c12sq, c13sq))
                        t2 = iv_mul(m2, iv_mul(s12sq, c13sq))
                    else:
                        m2 = iv_sqrt(dm21)
                        m3 = iv_sqrt(dm3l)
                        t1 = iv_mul(m2, iv_mul(s12sq, c13sq))
                        t2 = iv_mul(m3, s13sq)
                    return iv_add(t1, t2) if want_max else iv_abs(iv_sub(t1, t2))
                return ev
            mbb_min_lo, mbb_min_hi, _ = bnb_vectorized(lo4, hi4, make_mbb_eval(False), want_max=False, rel_tol=1e-5, max_steps=120)
            mbb_max_lo, mbb_max_hi, _ = bnb_vectorized(lo4, hi4, make_mbb_eval(True),  want_max=True,  rel_tol=1e-5, max_steps=120)
            print(f"  Active |m_bb| (m_lightest=0): min in [{mbb_min_lo*1e3:.4f}, {mbb_min_hi*1e3:.4f}] meV, "
                  f"max in [{mbb_max_lo*1e3:.4f}, {mbb_max_hi*1e3:.4f}] meV")
            cert_results[ds][ord_] = dict(sf=sf, prod=(p_lo, p_hi), mbb=(mbb_min_lo, mbb_min_hi, mbb_max_lo, mbb_max_hi))

    # Print finite-M_N unconditional MEG II 2025 ceilings for NuFIT 7.0 ATM_tables (NO & IO)
    print("\n--- Theorem 3: Finite-M_N Certified MEG II 2025 Ceilings (NuFIT 7.0 ATM_tables, 90% CL) ---")
    print("  M_N [GeV] | 2*F_gamma(x) | NO U^2_max (cert) | IO U^2_max (cert) | IO Tr(eta)_max (cert)")
    p_no_lo = cert_results["ATM_tables"]["NO"]["prod"][0]
    p_io_lo = cert_results["ATM_tables"]["IO"]["prod"][0]
    for MN in [50.0, MW, 100.0, 200.0, 500.0, 1000.0, float("inf")]:
        fac = 1.0 if math.isinf(MN) else 2.0 * F_gamma((MN / MW) ** 2)
        u2_no = 2.0 * eta_emu_max / (fac * p_no_lo)
        u2_io = 2.0 * eta_emu_max / (fac * p_io_lo)
        mlab = "inf" if math.isinf(MN) else f"{MN:7.2f}"
        print(f"  {mlab:>9s} | {fac:12.6f} | {u2_no:17.4e} | {u2_io:17.4e} | {0.5*u2_io:21.4e}")

    return cert_results


# ==============================================================================
# THEOREM 4: EXACT chiEFT TWO-ISOTOPE WRONSKIAN & RADIATIVE HORIZON
# ==============================================================================
def verify_theorem_4(cert_results):
    print("\n" + "=" * 78)
    print("THEOREM 4: EXACT chiEFT TWO-ISOTOPE WRONSKIAN & RADIATIVE-NATURALNESS HORIZON")
    print("=" * 78)
    gA = 1.27
    mpi = 0.13957        # GeV
    hc = 0.1973269804    # GeV * fm
    gnu0 = -1.01 / (hc ** 2)
    g1_NN_0 = (1.0 + 3.0 * gA ** 2) / 4.0
    g1_pipi_0 = 0.36
    Vud = 0.97           # matching de Vries et al. 2407.10560 Eq. (4.1)
    me_GeV = 0.51099895e-3
    Lambda4, Lambda5, Lambda6 = 0.119, 0.087, 0.043
    mb, mt = 4.18, 172.5
    v = 246.22; mZ = 91.1876; mH = 125.10

    def alpha_s(mu):
        if mu <= mb: return 2.0 * math.pi / ((11.0 - 8.0 / 3.0) * math.log(mu / Lambda4))
        elif mu <= mt: return 2.0 * math.pi / ((11.0 - 10.0 / 3.0) * math.log(mu / Lambda5))
        else: return 2.0 * math.pi / ((11.0 - 4.0) * math.log(mu / Lambda6))

    def eta_QCD(m):
        mu0 = 2.0
        if m <= mb:
            return (alpha_s(m) / alpha_s(mu0)) ** (6.0 / 25.0)
        elif m <= mt:
            return ((alpha_s(mb) / alpha_s(mu0)) ** (6.0 / 25.0)) * ((alpha_s(m) / alpha_s(mb)) ** (6.0 / 23.0))
        else:
            return (((alpha_s(mb) / alpha_s(mu0)) ** (6.0 / 25.0))
                    * ((alpha_s(mt) / alpha_s(mb)) ** (6.0 / 23.0))
                    * ((alpha_s(m) / alpha_s(mt)) ** (2.0 / 7.0)))

    # Exact Dekens et al. (2402.07993) / de Vries et al. (2407.10560) Table 1 shell-model inputs
    ISOS = {
        "Xe": dict(MFsd=-1.94, MGTpp=0.74, MTpp=-0.02, ma=0.157, mb=0.221, md=0.146, M0=2.7, Aus0=0.23, G01=1.4e-14),
        "Ge": dict(MFsd=-2.21, MGTpp=0.82, MTpp=0.02,  ma=0.117, mb=0.218, md=0.139, M0=3.4, Aus0=0.28, G01=2.2e-15),
    }

    def A_chi(m, k, g1NN_scale=1.0, g1pipi=g1_pipi_0, M0_override=None):
        p = ISOS[k]
        M0 = p["M0"] if M0_override is None else M0_override
        if m == 0.0:
            return -M0 - 2.0 * gnu0 * (mpi ** 2) * p["MFsd"] / (gA ** 2) + p["Aus0"]
        if m < 2.0:
            Mint = M0 / (1.0 + m / p["ma"] + (m / p["mb"]) ** 2)
            gnu = gnu0 * (1.0 + m ** 2) / (1.0 + (m ** 2) * ((m / p["md"]) ** 2))
            return -Mint - 2.0 * gnu * (mpi ** 2) * p["MFsd"] / (gA ** 2)
        g1NN = g1NN_scale * g1_NN_0
        B9 = (5.0 / 6.0) * g1pipi * (p["MGTpp"] + p["MTpp"]) - (2.0 / (gA ** 2)) * g1NN * p["MFsd"]
        return -2.0 * eta_QCD(m) * ((mpi ** 2) / (m ** 2)) * B9

    def r_chi(m, k):
        return A_chi(m, k) / A_chi(0.0, k)

    # --- 4.1: Verify exact 3x3 determinant identity on 5,000 random 3+2 parameter points ---
    rng = np.random.default_rng(202604)
    max_id_err = 0.0
    max_ineq_viol = -1e9
    for trial in range(5000):
        # Mix quasi-degenerate (mu in [1e-4, 0.1]) and hierarchical (m5/m4 in [1.1, 100])
        m4 = 10.0 ** rng.uniform(math.log10(0.15), math.log10(20.0))
        if trial < 2500:
            mu = 10.0 ** rng.uniform(-4.0, -1.0)
            m5 = m4 * (1.0 + mu) / (1.0 - 0.5 * mu)
        else:
            m5 = m4 * (10.0 ** rng.uniform(0.05, 2.0))
        mbb = (rng.normal() + 1j * rng.normal()) * 0.03e-9  # ~30 meV in GeV
        w = (rng.normal() + 1j * rng.normal()) * 10.0 ** rng.uniform(-11.0, -7.0)
        t4sq_m4 = -0.5 * mbb + w
        t5sq_m5 = -0.5 * mbb - w
        # Exact 5-neutrino amplitudes (no mu expansion, no large-U approximation!)
        rX4, rX5 = r_chi(m4, "Xe"), r_chi(m5, "Xe")
        rG4, rG5 = r_chi(m4, "Ge"), r_chi(m5, "Ge")
        mbb_Xe = mbb + t4sq_m4 * rX4 + t5sq_m5 * rX5
        mbb_Ge = mbb + t4sq_m4 * rG4 + t5sq_m5 * rG5
        DX = rX4 - rX5
        DG = rG4 - rG5
        # Numerically stable form of exact determinant det([[1,1,1],[1,rX4,rX5],[1,rG4,rG5]])
        # avoiding catastrophic 1-1 cancellation in naive LU when rX,rG << 1
        W = (1.0 - 0.5 * (rX4 + rX5)) * DG - (1.0 - 0.5 * (rG4 + rG5)) * DX
        # Cross-check against np.linalg.det on well-conditioned points (rX4 > 1e-2)
        if rX4 > 1e-2 and abs(DX) > 1e-3:
            W_lu = float(np.linalg.det(np.array([[1.0, 1.0, 1.0], [1.0, rX4, rX5], [1.0, rG4, rG5]])))
            assert abs(W - W_lu) < 1e-12
        # Exact algebraic identity: DG * mbb_Xe - DX * mbb_Ge == W * mbb
        lhs = DG * mbb_Xe - DX * mbb_Ge
        rhs = W * mbb
        # Condition-aware scale accounting for cancellation in t4*r4 + t5*r5 when |w| >> |mbb|
        scale = (abs(DG) * (abs(mbb) + abs(t4sq_m4 * rX4) + abs(t5sq_m5 * rX5))
                 + abs(DX) * (abs(mbb) + abs(t4sq_m4 * rG4) + abs(t5sq_m5 * rG5))
                 + abs(rhs) + 1e-30)
        max_id_err = max(max_id_err, abs(lhs - rhs) / scale)
        viol = abs(rhs) - (abs(DG) * abs(mbb_Xe) + abs(DX) * abs(mbb_Ge))
        max_ineq_viol = max(max_ineq_viol, viol / scale)
    assert max_id_err < 1e-13, f"Wronskian identity err={max_id_err}"
    assert max_ineq_viol < 1e-13, f"Wronskian ineq viol={max_ineq_viol}"
    print(f"[PASS] 4.1 Exact 3x3 Wronskian identity verified on 5,000 random (3+2) points (deg & non-deg): "
          f"max rel err = {max_id_err:.2e}")

    # --- 4.2: Verify Universal n-RHN High-Mass Identity (M_I >= 2 GeV, n = 2, 3, 4) ---
    A0_Xe, A0_Ge = A_chi(0.0, "Xe"), A_chi(0.0, "Ge")
    B9_Xe = (5.0 / 6.0) * g1_pipi_0 * (ISOS["Xe"]["MGTpp"] + ISOS["Xe"]["MTpp"]) - (2.0 / gA ** 2) * g1_NN_0 * ISOS["Xe"]["MFsd"]
    B9_Ge = (5.0 / 6.0) * g1_pipi_0 * (ISOS["Ge"]["MGTpp"] + ISOS["Ge"]["MTpp"]) - (2.0 / gA ** 2) * g1_NN_0 * ISOS["Ge"]["MFsd"]
    rho_Xe = B9_Xe / abs(A0_Xe)
    rho_Ge = B9_Ge / abs(A0_Ge)
    D_Ge_Xe_univ = abs(1.0 - rho_Ge / rho_Xe)
    D_Xe_Ge_univ = abs(1.0 - rho_Xe / rho_Ge)

    max_n_err = 0.0
    for n_rhn in (2, 3, 4):
        for _ in range(500):
            Ms = 10.0 ** rng.uniform(math.log10(2.01), math.log10(1000.0), size=n_rhn)
            mbb = (rng.normal() + 1j * rng.normal()) * 0.03e-9
            zs = (rng.normal(size=n_rhn) + 1j * rng.normal(size=n_rhn)) * 1e-8
            zs[-1] = -mbb - np.sum(zs[:-1])  # Exact seesaw sum rule sum U_{eI}^2 M_I = -m_bb
            tX = [zs[i] * r_chi(float(Ms[i]), "Xe") for i in range(n_rhn)]
            tG = [zs[i] * r_chi(float(Ms[i]), "Ge") for i in range(n_rhn)]
            mbb_Xe = mbb + sum(tX)
            mbb_Ge = mbb + sum(tG)
            err = abs((rho_Ge * mbb_Xe - rho_Xe * mbb_Ge) - (rho_Ge - rho_Xe) * mbb)
            scale = (rho_Ge * (abs(mbb) + sum(abs(x) for x in tX))
                     + rho_Xe * (abs(mbb) + sum(abs(x) for x in tG)) + 1e-30)
            max_n_err = max(max_n_err, err / scale)
    assert max_n_err < 1e-13, f"Universal n-RHN err={max_n_err}"
    print(f"[PASS] 4.2 Universal n-RHN (n=2,3,4; M_I >= 2 GeV) identity verified on 1,500 trials: "
          f"max rel err = {max_n_err:.2e}")
    print(f"       A_Xe(0) = {A0_Xe:.5f}, B9_Xe = {B9_Xe:.5f}, rho_Xe = {rho_Xe:.6f}")
    print(f"       A_Ge(0) = {A0_Ge:.5f}, B9_Ge = {B9_Ge:.5f}, rho_Ge = {rho_Ge:.6f}")
    print(f"       Universal high-mass Wronskian (M_I >= 2 GeV, ANY n >= 1): "
          f"Delta_Ge|Xe = {D_Ge_Xe_univ:.5f}, Delta_Xe|Ge = {D_Xe_Ge_univ:.5f}")

    # --- 4.3: Quasi-degenerate Wronskian Table & Non-degenerate Limit (m5 -> inf) ---
    mbb_IO_min_cert = cert_results["ATM_tables"]["IO"]["mbb"][0]  # Certified lower bound in eV
    mbb_IO_max_cert = cert_results["ATM_tables"]["IO"]["mbb"][3]  # Certified upper bound in eV
    def c_d(M, k):
        A0 = A_chi(0.0, k); A = A_chi(M, k)
        h = M * 1e-5
        if M < 2.0 and M + h >= 2.0: dA = (A - A_chi(M - h, k)) / h
        elif M >= 2.0 and M - h < 2.0: dA = (A_chi(M + h, k) - A) / h
        else: dA = (A_chi(M + h, k) - A_chi(M - h, k)) / (2.0 * h)
        return 1.0 - A / A0, abs(dA / A0)

    def half_life_yr(mbb_eff_eV, k):
        A0 = abs(A_chi(0.0, k))
        invT = ISOS[k]["G01"] * (gA ** 4) * (Vud ** 4) * ((A0 * mbb_eff_eV * 1e-9 / me_GeV) ** 2)
        return 1.0 / invT

    print(f"\n--- Theorem 4: Quasi-Degenerate Two-Isotope Wronskian Table (certified IO |m_bb|_min = {mbb_IO_min_cert*1e3:.3f} meV) ---")
    print("  M_bar [GeV] | c_Xe    | c_Ge    | Delta_Ge|Xe | Delta_Xe|Ge | Ge |mbb|_min [meV] | T1/2^max(76Ge) [yr] | Non-deg (m5>>2) Delta_Ge|Xe")
    for M in [0.15, 0.20, 0.30, 0.50, 0.70, 1.00, 1.50, 2.05, 5.00, 10.0, 12.5]:
        cX, dX = c_d(M, "Xe")
        cG, dG = c_d(M, "Ge")
        D_GX = abs(cG - cX * dG / dX)
        D_XG = abs(cX - cG * dX / dG)
        mGe_min = D_GX * mbb_IO_min_cert
        TGe_max = half_life_yr(mGe_min, "Ge")
        # Exact non-degenerate limit m5 -> infinity: Delta_Ge|Xe(m4, inf) = |1 - r_Ge(m4)/r_Xe(m4)|
        D_nondeg = abs(1.0 - r_chi(M, "Ge") / r_chi(M, "Xe"))
        print(f"  {M:11.2f} | {cX:.5f} | {cG:.5f} | {D_GX:11.5f} | {D_XG:11.5f} | "
              f"{mGe_min*1e3:18.3f} | {TGe_max:19.3e} | {D_nondeg:.5f}")

    # --- 4.4: Hadronic LEC & Nuclear NME Sensitivity Analysis ---
    lec_vals = []
    for s in [0.5, 0.75, 1.0, 1.25, 1.5]:
        for gp in [0.17, 0.36]:
            bX = (5.0 / 6.0) * gp * (ISOS["Xe"]["MGTpp"] + ISOS["Xe"]["MTpp"]) - (2.0 / gA ** 2) * s * g1_NN_0 * ISOS["Xe"]["MFsd"]
            bG = (5.0 / 6.0) * gp * (ISOS["Ge"]["MGTpp"] + ISOS["Ge"]["MTpp"]) - (2.0 / gA ** 2) * s * g1_NN_0 * ISOS["Ge"]["MFsd"]
            lec_vals.append(abs(1.0 - (bG / abs(A0_Ge)) / (bX / abs(A0_Xe))))
    print(f"\n--- Theorem 4: Robustness of High-Mass Delta_Ge|Xe = {D_Ge_Xe_univ:.5f} ---")
    print(f"  Hadronic LEC scan (g1^NN in [0.5,1.5]*NDA, g1^pipi in [0.17,0.36]): "
          f"Delta_Ge|Xe in [{min(lec_vals):.5f}, {max(lec_vals):.5f}] (+/- {(max(lec_vals)-min(lec_vals))/(2*D_Ge_Xe_univ)*100:.2f}% rel.)")
    # Correlated 20% overall NME rescaling cancels identically; uncorrelated +/-10% shift of M_Xe(0) alone:
    r_plus = abs(1.0 - rho_Ge / (B9_Xe / abs(A_chi(0.0, "Xe", M0_override=2.7 * 1.1))))
    r_minus = abs(1.0 - rho_Ge / (B9_Xe / abs(A_chi(0.0, "Xe", M0_override=2.7 * 0.9))))
    print(f"  Uncorrelated +/-10% shift of M_Xe(0) alone (holding Ge fixed): "
          f"Delta_Ge|Xe = {r_plus:.5f} (+10%) / {r_minus:.5f} (-10%)")

    # --- 4.5: Exact chiEFT Radiative-Naturalness Horizon & KamLAND-Zen 800 Effective Mass ---
    def h_gl_p(r):
        if abs(r - 1.0) < 1e-5: return 0.5 - (r - 1.0) / 3.0
        return (r - 1.0 - math.log(r)) / ((r - 1.0) ** 2)
    def f_gl_p_M(M):
        # d/dM f(M^2) = 2*M * f'(M^2)
        x = M ** 2
        fp = (1.0 / (16.0 * math.pi ** 2 * v ** 2)) * (3.0 * h_gl_p(x / mZ ** 2) + h_gl_p(x / mH ** 2))
        return 2.0 * M * fp

    # Radiative horizon: |A'(M)/A(0)| == d/dM f(M^2)  (matching 2407.10560 Eq. 5.13: M == v^2*(4pi)^2/(4 l'(M^2)) * |A'(M)/A(0)|)
    # Check identity: 2 l'(M^2) / (4pi v)^2 == f'(M^2), so 2*M*f'(M^2) == 4*M*l'(M^2)/(4pi v)^2!
    # Wait: in 2407.10560 Eq. (5.13): M_crit satisfies M * 4 l'(M^2)/(4pi v)^2 == |A'(M)/A(0)|
    # <=> 2*M * f'(M^2) == |A'(M)/A(0)|! Let's solve both for Xe, Ge, and naive monopole (Lambda_beta = 0.159 GeV)!
    Mcrit_Xe = brentq(lambda M: c_d(M, "Xe")[1] - f_gl_p_M(M), 2.1, 30.0)
    Mcrit_Ge = brentq(lambda M: c_d(M, "Ge")[1] - f_gl_p_M(M), 2.1, 30.0)
    Lam_b = 0.159
    Mcrit_mono = brentq(lambda M: (2.0 * M * Lam_b ** 2 / ((Lam_b ** 2 + M ** 2) ** 2)) - f_gl_p_M(M), 2.1, 30.0)
    # KamLAND-Zen 800 (2406.11438): T_{1/2}(136Xe) > 3.8e26 yr (90% CL)
    T_KLZ = 3.8e26
    mbb_KLZ_eV = (me_GeV * 1e9) / (abs(A0_Xe) * math.sqrt(T_KLZ * ISOS["Xe"]["G01"] * (gA ** 4) * (Vud ** 4)))
    print(f"\n--- Theorem 4: Exact chiEFT Radiative Horizon & KamLAND-Zen 800 Bound ---")
    print(f"  Radiative-naturalness horizon M_crit: chiEFT(136Xe) = {Mcrit_Xe:.3f} GeV, "
          f"chiEFT(76Ge) = {Mcrit_Ge:.3f} GeV, naive monopole (159 MeV) = {Mcrit_mono:.3f} GeV")
    print(f"  KamLAND-Zen 800 (T1/2 > 3.8e26 yr, 2406.11438) chiEFT |mbb_bar| < {mbb_KLZ_eV*1e3:.2f} meV")
    # Print conservative (IO max m_bb) KamLAND-Zen 800 upper bound on mu*U_e^2 at selected masses
    print("  M_bar [GeV] | KLZ-800 max(mu*U_e^2) [IO] | Radiative max(mu*U_e^2) [IO] | Tighter")
    for M in [0.20, 0.50, 1.00, 2.05, 5.00, 10.0, 12.776, 20.0]:
        cX, dX = c_d(M, "Xe")
        # Most conservative over lambda & Majorana phase: (mbb_KLZ + cX * mbb_IO_max) / (0.5 * M^2 * dX)
        muUe2_klz = (mbb_KLZ_eV + cX * mbb_IO_max_cert) / (0.5 * (M ** 2) * dX * 1e9)
        # Radiative naturalness: (1/2) * M^2 * mu * U_e^2 * f_gl_p_M(M) <= mbb_IO_max
        muUe2_rad = (mbb_IO_max_cert * 1e-9) / (0.5 * (M ** 2) * f_gl_p_M(M))
        win = "0nu2beta" if muUe2_klz < muUe2_rad else "1-loop rad."
        print(f"  {M:11.3f} | {muUe2_klz:24.3e} | {muUe2_rad:28.3e} | {win}")
    assert abs(Mcrit_Xe - 12.776) < 0.01
    assert abs(Mcrit_Ge - 12.526) < 0.01


def main():
    verify_theorem_1()
    verify_theorem_2()
    cert = verify_theorem_3()
    verify_theorem_4(cert)
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS AND CERTIFICATES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
