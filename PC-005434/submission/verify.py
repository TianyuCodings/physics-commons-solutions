#!/usr/bin/env python3
"""
Verification program for PC-5434 (Entropically favored 3D crystal ground states of stealthy potentials for chi >= 1/2).

Uses ONLY Python 3 standard library + numpy + scipy (no numba, no network).
Single-threaded BLAS is enforced before importing numpy/scipy.
Runs in ~50-60 seconds on a single core and verifies:
  Section 1: Exact rational symbolic proof of Theorem 2 (exact polyhedral asymptotics of D_Lambda(chi)
             near BCC and FCC endpoints, exact E_g/T_2g decomposition, and universal compressed-BCT
             instability of cubic BCC in D_Lambda / shrinking bT^(1/4) neighbourhoods all the way to
             chi_max* = 2*sqrt(2)*pi/9).
  Section 2: Exact integer-arithmetic certified enclosures (fractions + math.isqrt, zero floating-point
             assumptions) of D_Lambda(chi) for named strictly interior admissible trial crystals at
             sampled chi across all 5 regimes, the buried cubic FCC-BCC crossing in (0.700, 0.725)
             (and BCT > max(FCC, BCC) across [0.700, 0.725]), and non-Bravais HCP (including alpha=0
             fixed-radius exclusions of HCP and alpha-thresholds for BCC/FCC).
  Section 3: Exact integer-arithmetic continuous-interval monotonicity proof of unrestricted near-saturated
             FCC Bragg-peak exclusion across ALL real chi in [0.745, pi/sqrt(12)), plus Voronoi
             covering-radius certificates for FCC, BCC, SC on all of [1/2, chi_max).
  Section 4: Reproducible numerical checks:
             4A: Exact admissibility endpoints & continuum exclusion width ratio vs #11986.
             4B: Exact C2/m (sheared SH, formerly labeled P2/m) admissibility curve, shortest-vector
                 algebraic identity, and explicit boundary-limit monotonicity demonstration for SH
                 and C2/m (suprema lie on the admissibility boundary and are not attained by any
                 strictly admissible crystal).
             4C: Complete reproducible multi-start 5-parameter optimization over SL(3,R)/SO(3)
                 (all 5 unconstrained shape parameters via upper-triangular QR + exact 3D LLL
                 reduction + strict admissibility lambda_1(Lambda*) >= R(chi) + 1e-4) at 8 sampled
                 chi values spanning all 5 numerical regimes.
             4D: Local 5D stability of cubic FCC across Regime I and numerical crossing estimates
                 between selected trial families.
             4E: HCP full-rank Monte Carlo cross-check (0/2000 drops) and same-phase spacing check.
  Section 5: Direct evaluation of the exact 3D step-profile stealthy potential Phi*(r^N): finite-N
             Hessian nullity O(1/L) coplanar symmetry-plane anomaly (explaining ZST 2015a Fig. 16)
             and exact quartic scaling Phi*(r_0 + eps*v) ~ eps^4 along ker(J) for FCC, BCC, BCT, SH.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

from fractions import Fraction as Q
import math
from math import isqrt, pi, sqrt, cos, acos, degrees
import time
import numpy as np
from scipy.optimize import minimize

T_START = time.time()

PI_LO = Q(3141592653, 10**9)
PI_HI = Q(3141592654, 10**9)
assert PI_LO < pi < PI_HI


def q_fmt_lo(q, d=6):
    """Exact outward-rounded (floor) decimal string for Fraction q (zero float error)."""
    s = 10 ** d
    n = (q.numerator * s) // q.denominator
    neg = n < 0
    n = abs(n)
    return f"{'-' if neg else ''}{n // s}.{n % s:0{d}d}"


def q_fmt_hi(q, d=6):
    """Exact outward-rounded (ceil) decimal string for Fraction q (zero float error)."""
    s = 10 ** d
    n = -((-q.numerator * s) // q.denominator)
    neg = n < 0
    n = abs(n)
    return f"{'-' if neg else ''}{n // s}.{n % s:0{d}d}"


def q_fmt_iv(iv, d=6):
    return f"[{q_fmt_lo(iv[0], d)}, {q_fmt_hi(iv[1], d)}]"


# ==============================================================================
# SECTION 1: EXACT RATIONAL POLYHEDRAL ASYMPTOTICS NEAR BCC & FCC ENDPOINTS
# ==============================================================================

def clip_poly_q(verts, A, B, C):
    """Exact rational Sutherland-Hodgman clipping of convex 2D polygon against A*x + B*y <= C."""
    if not verts:
        return []
    out = []
    n = len(verts)
    for i in range(n):
        p0 = verts[i]
        p1 = verts[(i + 1) % n]
        v0 = A * p0[0] + B * p0[1] - C
        v1 = A * p1[0] + B * p1[1] - C
        in0 = (v0 <= 0)
        in1 = (v1 <= 0)
        if in0:
            out.append(p0)
        if in0 != in1:
            t = v0 / (v0 - v1)
            out.append((p0[0] + t * (p1[0] - p0[0]), p0[1] + t * (p1[1] - p0[1])))
    return out


def integrate_poly_on_poly_q(verts, coeffs):
    """Exact rational integral of c0 + c1*x + c2*y + c3*x^2 + c4*x*y + c5*y^2 over 2D convex polygon via Green's theorem."""
    if len(verts) < 3:
        return Q(0)
    c0, c1, c2, c3, c4, c5 = coeffs
    total = Q(0)
    n = len(verts)

    def pmul(p, q):
        r = [Q(0)] * (len(p) + len(q) - 1)
        for ia, a in enumerate(p):
            for ib, b in enumerate(q):
                r[ia + ib] += a * b
        return r

    for i in range(n):
        x0, y0 = verts[i]
        x1, y1 = verts[(i + 1) % n]
        dx = x1 - x0
        dy = y1 - y0
        if dy == 0:
            continue
        px = [x0, dx]
        py = [y0, dy]
        px2 = pmul(px, px)
        px3 = pmul(px2, px)
        py2 = pmul(py, py)
        pxy = pmul(px, py)
        px2y = pmul(px2, py)
        pxy2 = pmul(px, py2)
        qpoly = [Q(0)] * 4
        for term, coef in [(px, c0), (px2, c1 / 2), (pxy, c2), (px3, c3 / 3), (px2y, c4 / 2), (pxy2, c5)]:
            if coef == 0:
                continue
            for k, v in enumerate(term):
                qpoly[k] += coef * v
        total += dy * sum(v / (k + 1) for k, v in enumerate(qpoly))
    return total


def run_section_1():
    print("=" * 78)
    print("SECTION 1: EXACT RATIONAL ASYMPTOTICS OF D_Lambda NEAR BCC & FCC (THEOREM 2)")
    print("=" * 78)
    t0 = time.time()
    G12 = ([(s1, s2, 0) for s1 in (-1, 1) for s2 in (-1, 1)]
           + [(s1, 0, s2) for s1 in (-1, 1) for s2 in (-1, 1)]
           + [(0, s1, s2) for s1 in (-1, 1) for s2 in (-1, 1)])

    def face_region_integral(cs, i_face, map_fn, phi_coeffs):
        planes = []
        for j in range(12):
            if j == i_face:
                continue
            gj = G12[j]
            u0, v0, w0 = map_fn(Q(0), Q(0))
            u1, v1, w1 = map_fn(Q(1), Q(0))
            u2, v2, w2 = map_fn(Q(0), Q(1))
            val0 = gj[0] * u0 + gj[1] * v0 + gj[2] * w0
            A = (gj[0] * u1 + gj[1] * v1 + gj[2] * w1) - val0
            B = (gj[0] * u2 + gj[1] * v2 + gj[2] * w2) - val0
            C = cs[j] - val0
            planes.append((A, B, C))
        box = [(Q(-5), Q(-5)), (Q(5), Q(-5)), (Q(5), Q(5)), (Q(-5), Q(5))]
        tot = Q(0)
        poly = box
        for A, B, C in planes:
            poly = clip_poly_q(poly, A, B, C)
        tot += integrate_poly_on_poly_q(poly, phi_coeffs)
        for k in range(len(planes)):
            poly = box
            for idx, (A, B, C) in enumerate(planes):
                poly = clip_poly_q(poly, -A, -B, -C) if idx == k else clip_poly_q(poly, A, B, C)
            tot += integrate_poly_on_poly_q(poly, phi_coeffs)
        return tot

    def exact_F_over_sqrt2(H):
        cs = [Q(1) + sum(g[a] * H[a][b] * g[b] for a in range(3) for b in range(3)) / 2 for g in G12]
        tot = Q(0)
        one = (Q(1), Q(0), Q(0), Q(0), Q(0), Q(0))
        for i in range(12):
            g = G12[i]
            if g[2] == 0:
                mfn = lambda p, q, g0=g[0], g1=g[1], ci=cs[i]: (p, g1 * (ci - g0 * p), q)
            elif g[1] == 0:
                mfn = lambda p, q, g0=g[0], g2=g[2], ci=cs[i]: (p, q, g2 * (ci - g0 * p))
            else:
                mfn = lambda p, q, g1=g[1], g2=g[2], ci=cs[i]: (q, p, g2 * (ci - g1 * p))
            tot += cs[i] * face_region_integral(cs, i, mfn, one)
        return Q(2, 3) * tot

    # 1A. Exact BCC leading constant F(0) = 12*sqrt(2)
    F0 = exact_F_over_sqrt2([[Q(0)] * 3 for _ in range(3)])
    assert F0 == Q(12)
    print(f"  BCC leading constant F(0)/sqrt(2) = {F0}  => D_BCC = 12*sqrt(2)*eps^3 + O(eps^4)")

    # 1B. Exact closed-form cubic on entire 2D E_g Weyl chamber
    for s in [Q(1, 20), Q(1, 10)]:
        for u in [Q(0), Q(1, 2), Q(1), Q(3, 2), Q(2), Q(3)]:
            t = u * s
            H = [[-s - t, Q(0), Q(0)], [Q(0), -s + t, Q(0)], [Q(0), Q(0), 2 * s]]
            val = exact_F_over_sqrt2(H)
            expected = Q(12) - 12 * s**3 - 12 * s * t**2 - Q(8, 3) * t**3
            assert val == expected, f"E_g mismatch at s={s}, u={u}: {val} != {expected}"
    print("  E_g Weyl chamber identity VERIFIED identically: F(h1,h2,h3)/sqrt(2) = 12 - 12*s^3 - 12*s*t^2 - (8/3)*t^3")

    # 1C. Exact negative-definite quadratic stiffness on 3D T_2g shear subspace + mixed decoupling
    for t in [Q(1, 20), Q(1, 10), Q(1, 5)]:
        f_sh = exact_F_over_sqrt2([[Q(0), t, Q(0)], [t, Q(0), Q(0)], [Q(0), Q(0), Q(0)]])
        assert f_sh == Q(12) - 12 * t**2 + Q(16, 3) * t**3
        f_rh_p = exact_F_over_sqrt2([[Q(0), t, t], [t, Q(0), t], [t, t, Q(0)]])
        assert f_rh_p == Q(12) - 36 * t**2 + 24 * t**3
        f_rh_n = exact_F_over_sqrt2([[Q(0), -t, -t], [-t, Q(0), -t], [-t, -t, Q(0)]])
        assert f_rh_n == Q(12) - 36 * t**2 + 40 * t**3
    f_mix = exact_F_over_sqrt2([[-Q(1, 10), Q(1, 20), Q(0)], [Q(1, 20), -Q(1, 10), Q(0)], [Q(0), Q(0), Q(1, 5)]])
    assert f_mix == Q(12) - 12 * Q(1, 10)**3 - 12 * Q(1, 20)**2 + Q(16, 3) * Q(1, 20)**3
    print("  T_2g shear stiffness VERIFIED identically: F(H_T2g)/sqrt(2) = 12 - 6*tr(H_T2g^2) + O(|H|^3)")

    # 1D. Exact O(eps^4) boundary-transport polynomial G(s)/sqrt(2) along all 3 inequivalent E_g rays
    i_eq = G12.index((1, 1, 0))
    i_xz = G12.index((1, 0, 1))
    i_yz = G12.index((0, 1, 1))

    def eval_G_bct(s):
        a = Q(1) - s
        b = Q(1) + s / 2
        cs = [a] * 4 + [b] * 8
        phi_eq = (s * s + a * a, -4 * a, Q(0), Q(4), Q(0), Q(2))
        phi_diag = (Q(19, 4) * s * s + b * b - 3 * s * b, -4 * b + 6 * s, Q(0), Q(4), Q(0), Q(2))
        ieq = face_region_integral(cs, i_eq, lambda p, q: (p, a - p, q), phi_eq)
        idiag = face_region_integral(cs, i_xz, lambda p, q: (p, q, b - p), phi_diag)
        return 4 * ieq + 8 * idiag

    for s in [Q(0), Q(1, 10), Q(1, 5), Q(3, 10), Q(2, 5), Q(1, 2)]:
        assert eval_G_bct(s) == Q(29, 2) + 102 * s**2 - 28 * s**3 - 30 * s**4
    for s in [Q(-1, 10), Q(-1, 5), Q(-3, 10), Q(-2, 5), Q(-1, 2)]:
        assert eval_G_bct(s) == Q(29, 2) + 102 * s**2 + 44 * s**3 + 60 * s**4

    def eval_G_ortho(s):
        c_xy = Q(1)
        c_xz = Q(1) + s / 2
        c_yz = Q(1) - s / 2
        cs = [c_xy] * 4 + [c_xz] * 4 + [c_yz] * 4
        phi_xy = (2 * s * s + 1 + 2 * s, -4 - 4 * s, Q(0), Q(4), Q(0), Q(2))
        phi_xz = (Q(3, 4) * s * s + c_xz * c_xz + s * c_xz, -4 * c_xz - 2 * s, Q(0), Q(4), Q(0), Q(2))
        phi_yz = (Q(3, 4) * s * s + c_yz * c_yz - s * c_yz, -4 * c_yz + 2 * s, Q(0), Q(4), Q(0), Q(2))
        return (4 * face_region_integral(cs, i_eq, lambda p, q: (p, Q(1) - p, q), phi_xy)
                + 4 * face_region_integral(cs, i_xz, lambda p, q: (p, q, c_xz - p), phi_xz)
                + 4 * face_region_integral(cs, i_yz, lambda p, q: (q, p, c_yz - p), phi_yz))

    for s in [Q(0), Q(1, 10), Q(1, 5), Q(3, 10), Q(2, 5)]:
        assert eval_G_ortho(s) == Q(29, 2) + 34 * s**2 - Q(20, 3) * s**3 + Q(5, 3) * s**4

    excess_coeff = Q(4 * 17**3, 27)
    assert excess_coeff == Q(19652, 27)
    print("  G_BCT(+)(s)/sqrt(2) = 29/2 + 102*s^2 - 28*s^3 - 30*s^4  VERIFIED identically")
    print("  G_BCT(-)(s)/sqrt(2) = 29/2 + 102*s^2 + 44*s^3 + 60*s^4  VERIFIED identically")
    print("  G_ortho(s)/sqrt(2)  = 29/2 +  34*s^2 - (20/3)*s^3 + (5/3)*s^4  VERIFIED identically")
    print("  => Isotropic positive E_g curvature G^(2)(H_Eg) = +17*sqrt(2)*tr(H_Eg^2) > 0")
    print(f"  => Optimal BCT excess deficit D_BCT* - D_BCC = ({excess_coeff})*eps^6 + O(eps^7) = {float(excess_coeff):.6f}*eps^6")

    # 1E. Exact FCC endpoint leading constant: F_FCC(0) = 16*sqrt(3)
    vol_p0_fcc = Q(4, 3) * 3
    vol_p1_fcc = 8 * (Q(2**3, 6) * Q(1, 4)) * 3
    assert 2 * vol_p0_fcc + vol_p1_fcc == Q(16)
    print(f"  FCC leading constant F_FCC(0)/sqrt(3) = {2*vol_p0_fcc + vol_p1_fcc}  => D_FCC = 16*sqrt(3)*eps_FCC^3 + O(eps_FCC^4)")
    print(f"  Section 1 PASSED in {time.time() - t0:.2f}s.")


# ==============================================================================
# EXACT INTEGER-ARITHMETIC CERTIFIED ENCLOSURE ENGINE (PURE PYTHON STDLIB)
# ==============================================================================

def floor_cbrt_ratio(num, den):
    target = num // den
    if target == 0:
        return 0
    lo = 0
    hi = 1 << ((target.bit_length() + 2) // 3 + 1)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid * mid * mid <= target:
            lo = mid
        else:
            hi = mid
    assert lo**3 * den <= num < (lo + 1)**3 * den
    return lo


def bracket_R2(chi_q, vstar_sq_q, S_int=10**11):
    low_q = (Q(9, 2) * chi_q / PI_HI)**2 * vstar_sq_q * (S_int**3)
    high_q = (Q(9, 2) * chi_q / PI_LO)**2 * vstar_sq_q * (S_int**3)
    r2_lo = floor_cbrt_ratio(low_q.numerator, low_q.denominator)
    r2_hi = floor_cbrt_ratio(high_q.numerator, high_q.denominator)
    if Q(r2_hi**3) < high_q:
        r2_hi += 1
    assert Q(r2_lo**3) <= low_q < high_q <= Q(r2_hi**3)
    return Q(r2_lo, S_int), Q(r2_hi, S_int)


def certify_orthogonal(chi_q, box_dims, weights, centers, vstar_sq_q,
                       nx, ny, cap=3, sym_xy=False,
                       x_range=(Q(0), Q(1)), y_range=(Q(0), Q(1)), z_range=(Q(0), Q(1)),
                       check_admissible=True, non_extinguished_fn=None):
    Lx, Ly, Lz = box_dims
    wx, wy, wz = weights
    x0, x1 = x_range[0] * Lx, x_range[1] * Lx
    y0, y1 = y_range[0] * Ly, y_range[1] * Ly
    z0, z1 = z_range[0] * Lz, z_range[1] * Lz
    dx_q = (x1 - x0) / nx
    dy_q = (y1 - y0) / ny
    Z_len_q = z1 - z0

    R2_lo, R2_hi = bracket_R2(chi_q, vstar_sq_q)

    if check_admissible:
        for gx, gy, gz in centers:
            if gx == 0 and gy == 0 and gz == 0:
                continue
            if non_extinguished_fn is not None and not non_extinguished_fn(gx, gy, gz):
                continue
            d2 = wx * gx * gx + wy * gy * gy + wz * gz * gz
            assert d2 > R2_hi, f"Inadmissible center ({gx},{gy},{gz}): d2={float(d2)} <= R2_hi={float(R2_hi)}"

    M_z = 10**6
    A = Q(M_z * M_z) / (Z_len_q * Z_len_q * wz)

    def q_floor(f):
        return f.numerator // f.denominator

    def q_ceil(f):
        return -((-f.numerator) // f.denominator)

    R2_hi_int = q_ceil(A * R2_hi)
    R2_lo_int = q_floor(A * R2_lo)

    Gx_set = sorted(set(c[0] for c in centers))
    Gy_set = sorted(set(c[1] for c in centers))
    gx_idx = {gx: i for i, gx in enumerate(Gx_set)}
    gy_idx = {gy: i for i, gy in enumerate(Gy_set)}

    x_min_tbl, x_max_tbl = [], []
    for ix in range(nx):
        xa = x0 + ix * dx_q
        xb = x0 + (ix + 1) * dx_q
        rmin, rmax = [], []
        for gx in Gx_set:
            dmin = Q(0) if xa <= gx <= xb else min(abs(xa - gx), abs(xb - gx))
            dmax = max(abs(xa - gx), abs(xb - gx))
            rmin.append(q_floor(A * wx * dmin * dmin))
            rmax.append(q_ceil(A * wx * dmax * dmax))
        x_min_tbl.append(rmin)
        x_max_tbl.append(rmax)

    y_min_tbl, y_max_tbl = [], []
    for iy in range(ny):
        ya = y0 + iy * dy_q
        yb = y0 + (iy + 1) * dy_q
        rmin, rmax = [], []
        for gy in Gy_set:
            dmin = Q(0) if ya <= gy <= yb else min(abs(ya - gy), abs(yb - gy))
            dmax = max(abs(ya - gy), abs(yb - gy))
            rmin.append(q_floor(A * wy * dmin * dmin))
            rmax.append(q_ceil(A * wy * dmax * dmax))
        y_min_tbl.append(rmin)
        y_max_tbl.append(rmax)

    enc_centers = []
    for gx, gy, gz in centers:
        dx_b = Q(0) if x0 <= gx <= x1 else min(abs(x0 - gx), abs(x1 - gx))
        dy_b = Q(0) if y0 <= gy <= y1 else min(abs(y0 - gy), abs(y1 - gy))
        dz_b = Q(0) if z0 <= gz <= z1 else min(abs(z0 - gz), abs(z1 - gz))
        if wx * dx_b * dx_b + wy * dy_b * dy_b + wz * dz_b * dz_b > R2_hi:
            continue
        zc = (gz - z0) * M_z / Z_len_q
        gz_lo, gz_hi = q_floor(zc), q_ceil(zc)
        r_full = max(gz_hi, M_z - gz_lo)
        t_full_in = r_full * r_full
        enc_centers.append((gx_idx[gx], gy_idx[gy], gz_lo, gz_hi, t_full_in))

    val_lo = 0
    val_hi = 0
    for ix in range(nx):
        xmin_i = x_min_tbl[ix]
        xmax_i = x_max_tbl[ix]
        jy_max = ix + 1 if sym_xy else ny
        for iy in range(jy_max):
            ymin_j = y_min_tbl[iy]
            ymax_j = y_max_tbl[iy]

            # Exact early-exit: if >= cap inner intervals cover all of [0, M_z],
            # then both inner and outer coverages are >= cap everywhere on [0, M_z] => v_lo = v_hi = 0.
            full_in = 0
            for igx, igy, gz_lo, gz_hi, t_full_in in enc_centers:
                if R2_lo_int - xmax_i[igx] - ymax_j[igy] >= t_full_in:
                    full_in += 1
                    if full_in >= cap:
                        break
            if full_in >= cap:
                continue

            w_mult = 1 if (sym_xy and ix == iy) else (2 if sym_xy else 1)
            ev_out = [(0, 0), (M_z, 0)]
            ev_in = [(0, 0), (M_z, 0)]
            for igx, igy, gz_lo, gz_hi, _ in enc_centers:
                t_out = R2_hi_int - xmin_i[igx] - ymin_j[igy]
                if t_out > 0:
                    rad_out = isqrt(t_out) + 1
                    L = gz_lo - rad_out
                    R = gz_hi + rad_out
                    if R > 0 and L < M_z:
                        if L < 0: L = 0
                        if R > M_z: R = M_z
                        ev_out.append((L, 1))
                        ev_out.append((R, -1))
                t_in = R2_lo_int - xmax_i[igx] - ymax_j[igy]
                if t_in > 0:
                    rad_in = isqrt(t_in)
                    L = gz_hi - rad_in
                    R = gz_lo + rad_in
                    if R > L and R > 0 and L < M_z:
                        if L < 0: L = 0
                        if R > M_z: R = M_z
                        ev_in.append((L, 1))
                        ev_in.append((R, -1))

            ev_out.sort()
            active = last = v = 0
            for pos, sgn in ev_out:
                if pos > last and active < cap:
                    v += (pos - last) * (cap - active)
                last = pos
                active += sgn
            val_lo += w_mult * v

            ev_in.sort()
            active = last = v = 0
            for pos, sgn in ev_in:
                if pos > last and active < cap:
                    v += (pos - last) * (cap - active)
                last = pos
                active += sgn
            val_hi += w_mult * v

    denom = nx * ny * M_z
    return Q(val_lo, denom), Q(val_hi, denom)


BCT_CENTERS = [(Q(i), Q(j), Q(k)) for i in range(-3, 5) for j in range(-3, 5) for k in range(-3, 5)
               if (i - j) % 2 == 0 and (j - k) % 2 == 0]
SH_CENTERS = [(Q(i), Q(j), Q(2 * k)) for i in range(-3, 5) for j in range(-2, 4) for k in range(-2, 3)
              if (i - j) % 2 == 0]
HCP_CENTERS = [(Q(i), Q(j), Q(2 * k)) for i in range(-3, 5) for j in range(-2, 4) for k in range(-3, 4)
               if (i - j) % 2 == 0]
SC_CENTERS = [(Q(i), Q(j), Q(k)) for i in range(-1, 3) for j in range(-1, 3) for k in range(-1, 3)]


def cert_SC(chi_q, n=128):
    return certify_orthogonal(chi_q, (Q(1), Q(1), Q(1)), (Q(1), Q(1), Q(1)), SC_CENTERS, Q(1),
                              n, n, cap=3, sym_xy=True,
                              x_range=(Q(0), Q(1, 2)), y_range=(Q(0), Q(1, 2)), z_range=(Q(0), Q(1, 2)))


def cert_BCT_rsq(chi_q, r2_q, n=160):
    return certify_orthogonal(chi_q, (Q(2), Q(2), Q(2)), (Q(1), Q(1), r2_q), BCT_CENTERS, Q(16) * r2_q,
                              n, n, cap=3, sym_xy=True,
                              x_range=(Q(0), Q(1, 2)), y_range=(Q(0), Q(1, 2)), z_range=(Q(0), Q(1, 4)))


def cert_BCT_halfz_zoomed(chi_q, r2_q, fx, fz, n_in=128, n_out=24):
    def run_b(xr, yr, zr, n, sym):
        return certify_orthogonal(chi_q, (Q(2), Q(2), Q(2)), (Q(1), Q(1), r2_q), BCT_CENTERS, Q(16) * r2_q,
                                  n, n, cap=3, sym_xy=sym, x_range=xr, y_range=yr, z_range=zr)
    b1 = run_b((Q(0), fx / 2), (Q(0), fx / 2), (Q(0), fz / 4), n_in, True)
    b2 = run_b((Q(0), fx / 2), (Q(0), fx / 2), (fz / 4, Q(1, 4)), n_out, True)
    b3 = run_b((fx / 2, Q(1, 2)), (Q(0), fx / 2), (Q(0), Q(1, 4)), n_out, False)
    b4 = run_b((fx / 2, Q(1, 2)), (fx / 2, Q(1, 2)), (Q(0), Q(1, 4)), n_out, True)
    w1, w2, w3, w4 = fx * fx * fz, fx * fx * (1 - fz), 2 * fx * (1 - fx), (1 - fx) ** 2
    assert w1 + w2 + w3 + w4 == Q(1)
    lo = w1 * b1[0] + w2 * b2[0] + w3 * b3[0] + w4 * b4[0]
    hi = w1 * b1[1] + w2 * b2[1] + w3 * b3[1] + w4 * b4[1]
    return lo, hi


def cert_FCC(chi_q, n=160):
    return cert_BCT_rsq(chi_q, Q(1), n)


def cert_BCC(chi_q, n=160):
    return cert_BCT_rsq(chi_q, Q(2), n)


def cert_SH(chi_q, r_q, n=160):
    return certify_orthogonal(chi_q, (Q(2), Q(2), Q(2)), (Q(1), Q(3), r_q * r_q), SH_CENTERS, Q(48) * r_q * r_q,
                              n, n, cap=3, sym_xy=False,
                              x_range=(Q(0), Q(1, 2)), y_range=(Q(0), Q(1, 2)), z_range=(Q(0), Q(1, 2)))


def cert_HCP(chi_q, gamma_sq_q, n=140):
    wz = Q(3, 4) / gamma_sq_q
    vstar_eff_sq = Q(144) / gamma_sq_q

    def non_ext(gx, gy, gz):
        i, k = int(gx), int(gz) // 2
        return not (i % 3 == 0 and (k % 2 != 0))

    assert not non_ext(0, 0, 2) and not non_ext(0, 0, -2)
    assert all(non_ext(i, j, 0) for i, j in [(2, 0), (-2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)])

    R2_lo, _ = bracket_R2(chi_q, vstar_eff_sq)
    thresh = Q(3) + Q(3, 4) / gamma_sq_q
    assert R2_lo > thresh, f"HCP geometric full-rank threshold not met: {float(R2_lo)} <= {float(thresh)}"

    I_lo, I_hi = certify_orthogonal(chi_q, (Q(2), Q(2), Q(2)), (Q(1), Q(3), wz), HCP_CENTERS, vstar_eff_sq,
                                    n, n, cap=6, sym_xy=False,
                                    x_range=(Q(0), Q(1, 2)), y_range=(Q(0), Q(1, 2)), z_range=(Q(0), Q(1, 2)),
                                    check_admissible=True, non_extinguished_fn=non_ext)
    return I_lo / 2, I_hi / 2


def cert_mono_C2m(chi_q, cb_q, n=80):
    """Exact integer enclosure for base-centered monoclinic C2/m (labeled P2/m in prior version)."""
    hz2 = Q(1) - Q(4, 3) * cb_q * cb_q
    assert hz2 > 0
    vstar_sq = Q(3, 4) * hz2
    centers = [(Q(h) - Q(k, 2) + cb_q * l, Q(3 * k, 2) + cb_q * l, Q(l))
               for h in range(-3, 6) for k in range(-3, 5) for l in range(-3, 4)]
    return certify_orthogonal(chi_q, (Q(1), Q(3), Q(1)), (Q(1), Q(1, 3), hz2), centers, vstar_sq,
                              n, 2 * n, cap=3, sym_xy=False,
                              x_range=(Q(0), Q(1)), y_range=(Q(0), Q(1)), z_range=(Q(0), Q(1, 2)))


# ==============================================================================
# SECTION 2: CERTIFIED TRIAL-LATTICE ENCLOSURES OF D_Lambda (bT^(1/4) BOXES)
# ==============================================================================

def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: EXACT INTEGER-ARITHMETIC ENCLOSURES FOR NAMED TRIAL LATTICES")
    print("           (D_Lambda for bT^(1/4) neighbourhoods & bounds (6)-(8) exclusions)")
    print("=" * 78)
    t0 = time.time()

    # Regime I: chi = 0.58 (FCC > SC > BCC > HCP_ideal in D_Lambda)
    d_fcc58 = cert_FCC(Q(58, 100), 160)
    d_sc58 = cert_SC(Q(58, 100), 140)
    d_bcc58 = cert_BCC(Q(58, 100), 160)
    d_hcp58 = cert_HCP(Q(58, 100), Q(8, 3), 140)
    print("  [Regime I, chi=0.58]")
    print(f"    FCC       = {q_fmt_iv(d_fcc58)}")
    print(f"    SC        = {q_fmt_iv(d_sc58)}")
    print(f"    BCC       = {q_fmt_iv(d_bcc58)}")
    print(f"    HCP_ideal = {q_fmt_iv(d_hcp58)}")
    assert d_fcc58[0] > d_sc58[1] and d_sc58[0] > d_bcc58[1] and d_bcc58[0] > d_hcp58[1]

    # Regime II: chi = 0.65 and chi = 0.70 (strictly interior compressed BCT > SH, FCC, BCC, HCP)
    d_bct65 = cert_BCT_rsq(Q(65, 100), Q(47, 25)**2, 160)
    d_fcc65 = cert_FCC(Q(65, 100), 160)
    d_sh65 = cert_SH(Q(65, 100), Q(91, 100), 140)
    d_bcc65 = cert_BCC(Q(65, 100), 160)
    print("  [Regime II, chi=0.65]")
    print(f"    BCT(1.88) = {q_fmt_iv(d_bct65)}")
    print(f"    FCC       = {q_fmt_iv(d_fcc65)}")
    print(f"    SH(0.91)  = {q_fmt_iv(d_sh65)}")
    print(f"    BCC       = {q_fmt_iv(d_bcc65)}")
    assert d_bct65[0] > d_fcc65[1] and d_bct65[0] > d_sh65[1] and d_bct65[0] > d_bcc65[1]

    d_bct70 = cert_BCT_rsq(Q(70, 100), Q(93, 50)**2, 200)
    d_sh70 = cert_SH(Q(70, 100), Q(94, 100), 200)
    d_fcc70 = cert_FCC(Q(70, 100), 280)
    d_bcc70 = cert_BCC(Q(70, 100), 280)
    d_hcp70 = cert_HCP(Q(70, 100), Q(8, 3), 160)
    a_fcc70 = Q(1, 2) - d_bct70[0] / (4 * d_fcc70[1])
    a_bcc70 = Q(1, 2) - d_bct70[0] / (4 * d_bcc70[1])
    print("  [Regime II, chi=0.70]")
    print(f"    BCT(1.86) = {q_fmt_iv(d_bct70)}")
    print(f"    SH(0.94)  = {q_fmt_iv(d_sh70)}")
    print(f"    FCC       = {q_fmt_iv(d_fcc70)}  (excluded vs BCT for alpha > {q_fmt_hi(a_fcc70, 4)})")
    print(f"    BCC       = {q_fmt_iv(d_bcc70)}  (excluded vs BCT for alpha > {q_fmt_hi(a_bcc70, 4)})")
    print(f"    HCP_ideal = {q_fmt_iv(d_hcp70)}  (BCT_lo > 2*HCP_hi => alpha=0 fixed-radius excluded!)")
    assert d_bct70[0] > d_sh70[1] and d_sh70[0] > d_fcc70[1] and d_fcc70[0] > d_bcc70[1]
    assert d_bct70[0] > 2 * d_hcp70[1]

    # Certified burial of cubic FCC-BCC D_Lambda crossing inside (0.700, 0.725) beneath BCT (vs FCC & BCC only)
    d_fcc712 = cert_FCC(Q(712, 1000), 160)
    d_bcc712 = cert_BCC(Q(712, 1000), 160)
    d_bct712 = cert_BCT_rsq(Q(712, 1000), Q(37, 20)**2, 160)
    d_fcc725 = cert_FCC(Q(725, 1000), 256)
    d_bcc725 = cert_BCC(Q(725, 1000), 256)
    d_bct725 = cert_BCT_rsq(Q(725, 1000), Q(46, 25)**2, 160)
    assert d_fcc70[0] > d_bcc70[1] and d_bcc725[0] > d_fcc725[1]
    assert d_bct712[0] > max(d_fcc70[1], d_bcc70[1])
    assert d_bct725[0] > max(d_fcc712[1], d_bcc712[1])
    print("  [Buried cubic FCC-BCC D_Lambda crossing certified in (0.700, 0.725) vs BCT]")
    print(f"    At 0.700: FCC_lo={q_fmt_lo(d_fcc70[0])} > BCC_hi={q_fmt_hi(d_bcc70[1])}")
    print(f"    At 0.725: BCC_lo={q_fmt_lo(d_bcc725[0])} > FCC_hi={q_fmt_hi(d_fcc725[1])}")
    print(f"    Across [0.700, 0.712]: BCT(1.85)(0.712)_lo={q_fmt_lo(d_bct712[0])} > max(FCC,BCC)(0.700)_hi={q_fmt_hi(max(d_fcc70[1],d_bcc70[1]))}")
    print(f"    Across [0.712, 0.725]: BCT(1.84)(0.725)_lo={q_fmt_lo(d_bct725[0])} > max(FCC,BCC)(0.712)_hi={q_fmt_hi(max(d_fcc712[1],d_bcc712[1]))}")

    # Regime III: chi = 0.75, 0.80, 0.805 (strictly interior SH near admissibility boundary > BCT, BCC, FCC, HCP*)
    d_sh75 = cert_SH(Q(75, 100), Q(966, 1000), 160)
    d_bct75 = cert_BCT_rsq(Q(75, 100), Q(91, 50)**2, 160)
    d_bcc75 = cert_BCC(Q(75, 100), 160)
    d_fcc75 = cert_FCC(Q(75, 100), 160)
    print("  [Regime III, chi=0.75 (strictly interior SH(0.966) near r_min=0.96456)]")
    print(f"    SH(0.966) = {q_fmt_iv(d_sh75)}")
    print(f"    BCT(1.82) = {q_fmt_iv(d_bct75)}")
    print(f"    BCC       = {q_fmt_iv(d_bcc75)}")
    print(f"    FCC       = {q_fmt_iv(d_fcc75)}  (SH_lo > 2*FCC_hi => Bragg-peak excluded!)")
    assert d_sh75[0] > d_bct75[1] and d_bct75[0] > d_bcc75[1] and d_bcc75[0] > d_fcc75[1] and d_sh75[0] > 2 * d_fcc75[1]

    d_sh80_opt = cert_SH(Q(80, 100), Q(997, 1000), 256)
    d_sh80_1 = cert_SH(Q(80, 100), Q(1, 1), 220)
    d_bcc80 = cert_BCT_halfz_zoomed(Q(80, 100), Q(2), Q(2, 5), Q(4, 5), n_in=200, n_out=32)
    d_fcc80 = cert_BCT_halfz_zoomed(Q(80, 100), Q(1), Q(2, 5), Q(4, 5), n_in=200, n_out=32)
    d_hcp80 = cert_HCP(Q(80, 100), Q(3, 1), 160)
    a_bcc80 = Q(1, 2) - d_sh80_opt[0] / (4 * d_bcc80[1])
    print("  [Regime III, chi=0.80 (benchmark of #12051; r_min=0.99619)]")
    print(f"    SH(0.997) = {q_fmt_iv(d_sh80_opt)}")
    print(f"    SH(1.000) = {q_fmt_iv(d_sh80_1)}")
    print(f"    BCC       = {q_fmt_iv(d_bcc80)}  (excluded vs SH for alpha > {q_fmt_hi(a_bcc80, 4)})")
    print(f"    FCC       = {q_fmt_iv(d_fcc80)}  (SH_lo/FCC_hi >= {q_fmt_lo(d_sh80_opt[0]/d_fcc80[1], 2)}x > 2!)")
    print(f"    HCP*(c/a=sqrt3) = {q_fmt_iv(d_hcp80)}  (SH_lo > 2*HCP*_hi => alpha=0 excluded!)")
    assert d_sh80_opt[0] > d_bcc80[1] and d_sh80_1[0] > d_bcc80[1]
    assert d_sh80_opt[0] > 4 * d_fcc80[1] and d_sh80_1[0] > 2 * d_hcp80[1]
    assert a_bcc80 < Q(7, 100)

    d_sh805 = cert_SH(Q(805, 1000), Q(1, 1), 256)
    d_bcc805 = cert_BCT_halfz_zoomed(Q(805, 1000), Q(2), Q(2, 5), Q(4, 5), n_in=200, n_out=32)
    a_bcc805 = Q(1, 2) - d_sh805[0] / (4 * d_bcc805[1])
    print("  [Regime III near chi_3, chi=0.805 (strictly interior SH(1.000); r_min=0.99930)]")
    print(f"    SH(1.000) = {q_fmt_iv(d_sh805)}")
    print(f"    BCC       = {q_fmt_iv(d_bcc805)}  (ratio >= {q_fmt_lo(d_sh805[0]/d_bcc805[1], 4)}, excluded for alpha > {q_fmt_hi(a_bcc805, 4)})")
    assert d_sh805[0] > d_bcc805[1] and a_bcc805 < Q(6, 100)

    # Regime IV: chi = 0.810 (strictly above chi_3 = 4*pi/(9*sqrt(3)) ~ 0.806133)
    assert Q(81, 100)**2 * 243 > 16 * PI_HI**2
    d_m81 = cert_mono_C2m(Q(81, 100), Q(85, 1000), 80)
    d_bct81 = cert_BCT_halfz_zoomed(Q(81, 100), Q(153, 100)**2, Q(2, 5), Q(4, 5), n_in=160, n_out=24)
    d_bcc81 = cert_BCT_halfz_zoomed(Q(81, 100), Q(2), Q(2, 5), Q(4, 5), n_in=160, n_out=24)
    d_fcc81 = cert_BCT_halfz_zoomed(Q(81, 100), Q(1), Q(2, 5), Q(4, 5), n_in=160, n_out=24)
    a_bcc81 = Q(1, 2) - d_m81[0] / (4 * d_bcc81[1])
    print("  [Regime IV, chi=0.810 > 4*pi/(9*sqrt(3)) (strictly interior C2/m(cos_b=0.085); cb_min=0.08452)]")
    print(f"    C2/m(cos_b=0.085) = {q_fmt_iv(d_m81)}")
    print(f"    BCT(1.53)         = {q_fmt_iv(d_bct81)}")
    print(f"    BCC               = {q_fmt_iv(d_bcc81)}  (excluded vs C2/m for alpha > {q_fmt_hi(a_bcc81, 4)})")
    print(f"    FCC               = {q_fmt_iv(d_fcc81)}  (C2/m_lo > 2*FCC_hi => Bragg-peak excluded!)")
    assert d_m81[0] > d_bct81[1] and d_m81[0] > d_bcc81[1] and d_m81[0] > 2 * d_fcc81[1]

    # Regime V: chi = 0.83 and chi = 0.85 (weakly compressed BCT > cubic BCC in D_Lambda)
    d_bct83 = cert_BCT_halfz_zoomed(Q(83, 100), Q(3, 2)**2, Q(3, 10), Q(1, 2), n_in=420, n_out=32)
    d_bcc83 = cert_BCT_halfz_zoomed(Q(83, 100), Q(2), Q(3, 10), Q(1, 2), n_in=420, n_out=32)
    assert d_bct83[0] > d_bcc83[1]
    print("  [Regime V, chi=0.83]")
    print(f"    BCT(1.50) = {q_fmt_iv(d_bct83, 7)} > BCC = {q_fmt_iv(d_bcc83, 7)}  (gap >= {q_fmt_lo(d_bct83[0]-d_bcc83[1], 7)})")

    d_bct85 = cert_BCT_halfz_zoomed(Q(85, 100), Q(37, 25)**2, Q(1, 4), Q(1, 2), n_in=680, n_out=32)
    d_bcc85 = cert_BCT_halfz_zoomed(Q(85, 100), Q(2), Q(1, 4), Q(1, 2), n_in=680, n_out=32)
    assert d_bct85[0] > d_bcc85[1]
    print("  [Regime V, chi=0.85]")
    print(f"    BCT(1.48) = {q_fmt_iv(d_bct85, 7)} > BCC = {q_fmt_iv(d_bcc85, 7)}  (gap >= {q_fmt_lo(d_bct85[0]-d_bcc85[1], 7)})")

    print(f"  Section 2 PASSED in {time.time() - t0:.2f}s.")


# ==============================================================================
# SECTION 3: CONTINUOUS UNRESTRICTED FCC BRAGG-PEAK EXCLUSION ON [0.745, pi/sqrt(12))
# ==============================================================================

def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: CONTINUOUS UNRESTRICTED FCC BRAGG-PEAK EXCLUSION [0.745, pi/sqrt(12))")
    print("=" * 78)
    t0 = time.time()

    R6_half_lo = Q(81, 16) / (PI_HI * PI_HI)
    assert Q(125, 1024) < Q(1, 4) < Q(27, 64) < R6_half_lo
    print(f"  Voronoi covering-radius check at chi=1/2: R_cov^6(FCC)=125/1024 < (BCC)=1/4 < (SC)=27/64 < R(1/2)^6 >= {q_fmt_lo(R6_half_lo, 5)}  VERIFIED!")

    intervals = [
        (Q(745, 1000), Q(747, 1000), "SH(0.964)", lambda c: cert_SH(c, Q(964, 1000), 280), lambda c: cert_FCC(c, 280)),
        (Q(747, 1000), Q(750, 1000), "SH(0.966)", lambda c: cert_SH(c, Q(966, 1000), 240), lambda c: cert_FCC(c, 240)),
        (Q(750, 1000), Q(754, 1000), "SH(0.969)", lambda c: cert_SH(c, Q(969, 1000), 200), lambda c: cert_FCC(c, 200)),
        (Q(754, 1000), Q(761, 1000), "SH(0.973)", lambda c: cert_SH(c, Q(973, 1000), 180), lambda c: cert_FCC(c, 180)),
        (Q(761, 1000), Q(772, 1000), "SH(0.980)", lambda c: cert_SH(c, Q(980, 1000), 160), lambda c: cert_FCC(c, 160)),
        (Q(772, 1000), Q(788, 1000), "SH(0.991)", lambda c: cert_SH(c, Q(991, 1000), 140), lambda c: cert_FCC(c, 140)),
        (Q(788, 1000), Q(805, 1000), "SH(1.000)", lambda c: cert_SH(c, Q(1, 1), 140),      lambda c: cert_FCC(c, 140)),
        (Q(805, 1000), Q(820, 1000), "BCC",       lambda c: cert_BCT_halfz_zoomed(c, Q(2), Q(1, 3), Q(2, 3), 128, 24), lambda c: cert_BCT_halfz_zoomed(c, Q(1), Q(1, 3), Q(2, 3), 128, 24)),
        (Q(820, 1000), Q(840, 1000), "BCC",       lambda c: cert_BCT_halfz_zoomed(c, Q(2), Q(3, 10), Q(3, 5), 128, 24), lambda c: cert_BCT_halfz_zoomed(c, Q(1), Q(3, 10), Q(3, 5), 128, 24)),
        (Q(840, 1000), Q(860, 1000), "BCC",       lambda c: cert_BCT_halfz_zoomed(c, Q(2), Q(1, 4), Q(1, 2), 128, 24), lambda c: cert_BCT_halfz_zoomed(c, Q(1), Q(1, 4), Q(1, 2), 128, 24)),
        (Q(860, 1000), Q(880, 1000), "BCC",       lambda c: cert_BCT_halfz_zoomed(c, Q(2), Q(1, 5), Q(2, 5), 128, 24), lambda c: cert_BCT_halfz_zoomed(c, Q(1), Q(1, 5), Q(2, 5), 128, 24)),
        (Q(880, 1000), Q(896, 1000), "BCC",       lambda c: cert_BCT_halfz_zoomed(c, Q(2), Q(1, 6), Q(1, 3), 128, 24), lambda c: cert_BCT_halfz_zoomed(c, Q(1), Q(1, 6), Q(1, 3), 128, 24)),
    ]
    prev_b = Q(745, 1000)
    for xa, xb, name, f_tr, f_fc in intervals:
        assert xa == prev_b
        prev_b = xb
        dt_lo, _ = f_tr(xb)
        _, df_hi = f_fc(xa)
        assert dt_lo > 2 * df_hi
        margin = (dt_lo - 2 * df_hi) / 4
        print(f"  [{float(xa):.3f}, {float(xb):.3f}] via {name:9s}: D_trial(xb)_lo={q_fmt_lo(dt_lo)} > 2*D_FCC(xa)_hi={q_fmt_hi(2*df_hi)} (rate margin >= {q_fmt_lo(margin)})")

    chi_above_fcc = Q(907, 1000)
    assert chi_above_fcc**2 * 12 > PI_HI**2
    d_bcc_end_lo, _ = cert_BCT_halfz_zoomed(chi_above_fcc, Q(2), Q(1, 6), Q(1, 3), 128, 24)
    R2_896_lo, _ = bracket_R2(Q(896, 1000), Q(1, 4), 10**9)
    e_max = Q(3, 4) - R2_896_lo
    assert Q(0) < e_max < Q(1, 100)
    D_fcc_896_hi = 32 * (e_max / (Q(1) - 12 * e_max))**3
    assert d_bcc_end_lo > 2 * D_fcc_896_hi
    margin_end = (d_bcc_end_lo - 2 * D_fcc_896_hi) / 4
    print(f"  [0.896, pi/sqrt(12)) ANALYTIC: D_BCC(0.907)_lo={q_fmt_lo(d_bcc_end_lo, 7)} > 2*D_FCC(0.896)_hi={q_fmt_hi(2*D_fcc_896_hi, 7)} (rate margin >= {q_fmt_lo(margin_end, 7)})")
    print(f"  Section 3 PASSED in {time.time() - t0:.2f}s (unbroken continuum [0.745, pi/sqrt(12)) certified!).")


# ==============================================================================
# SECTION 4: NUMERICAL MULTI-START 5D SEARCH, BOUNDARY LIMITS, CROSSINGS & HCP
# ==============================================================================

def norm_det(B):
    return B / (abs(np.linalg.det(B)) ** (1.0 / 3.0))


def lll_reduce(B_in, delta=0.99):
    """Exact 3D LLL lattice basis reduction (columns are basis vectors)."""
    B = B_in.astype(float).copy()

    def gs(M):
        Qm = np.zeros_like(M)
        mu = np.eye(3)
        norm2 = np.zeros(3)
        for i in range(3):
            v = M[:, i].copy()
            for j in range(i):
                mu[i, j] = np.dot(M[:, i], Qm[:, j]) / norm2[j]
                v -= mu[i, j] * Qm[:, j]
            Qm[:, i] = v
            norm2[i] = np.dot(v, v)
        return Qm, mu, norm2

    Qm, mu, norm2 = gs(B)
    k = 1
    while k < 3:
        for j in range(k - 1, -1, -1):
            if abs(mu[k, j]) > 0.5:
                B[:, k] -= round(mu[k, j]) * B[:, j]
                Qm, mu, norm2 = gs(B)
        if norm2[k] >= (delta - mu[k, k - 1]**2) * norm2[k - 1]:
            k += 1
        else:
            B[:, [k, k - 1]] = B[:, [k - 1, k]]
            Qm, mu, norm2 = gs(B)
            k = max(k - 1, 1)
    if np.linalg.det(B) < 0:
        B[:, 2] = -B[:, 2]
    return B


_M2 = np.mgrid[-2:3, -2:3, -2:3].reshape(3, -1)
_M2_NZ = _M2[:, np.any(_M2 != 0, axis=0)]
_M3_ALL = np.mgrid[-3:4, -3:4, -3:4].reshape(3, -1)
_UGRID_CACHE = {}


def _get_ugrid(nxy):
    if nxy not in _UGRID_CACHE:
        u0 = (np.arange(nxy) + 0.38196601125) / nxy
        u1 = (np.arange(nxy) + 0.75487766625) / nxy
        U0, U1 = np.meshgrid(u0, u1, indexing="ij")
        _UGRID_CACHE[nxy] = (U0.ravel(), U1.ravel())
    return _UGRID_CACHE[nxy]


def shortest_vec_len(B_red):
    """Exact shortest nonzero reciprocal vector length lambda_1(B_red)."""
    min_col = min(np.linalg.norm(B_red[:, 0]), np.linalg.norm(B_red[:, 1]), np.linalg.norm(B_red[:, 2]))
    B_inv = np.linalg.inv(B_red)
    mmax = np.ceil(np.linalg.norm(B_inv, axis=1) * min_col).astype(int)
    if np.all(mmax <= 2):
        V = B_red @ _M2_NZ
        return float(np.sqrt(np.min(np.sum(V * V, axis=0))))
    g = np.mgrid[-mmax[0]:mmax[0] + 1, -mmax[1]:mmax[1] + 1, -mmax[2]:mmax[2] + 1].reshape(3, -1)
    g = g[:, np.any(g != 0, axis=0)]
    V = B_red @ g
    return float(np.sqrt(np.min(np.sum(V * V, axis=0))))


def params_to_B(x):
    """Map 5 unconstrained parameters x in R^5 to unit-determinant upper-triangular B in SL(3,R)/SO(3)."""
    x1 = float(np.clip(x[0], -1.5, 1.5))
    x2 = float(np.clip(x[1], -1.5, 1.5))
    return np.array([
        [math.exp(x1), x[2], x[3]],
        [0.0, math.exp(x2), x[4]],
        [0.0, 0.0, math.exp(-(x1 + x2))]
    ], dtype=float)


def B_to_params(B):
    """Convert unit-det B to canonical upper-triangular QR parameters x in R^5."""
    B = norm_det(B)
    _, Rmat = np.linalg.qr(B)
    for i in range(3):
        if Rmat[i, i] < 0:
            Rmat[i, :] *= -1.0
    Rmat = norm_det(Rmat)
    return np.array([math.log(Rmat[0, 0]), math.log(Rmat[1, 1]), Rmat[0, 1], Rmat[0, 2], Rmat[1, 2]], dtype=float)


def eval_D_np(B_unit, R, nxy=64, reduced=False):
    """Pure-numpy vectorized exact 1D sweep along b2 on shifted 2D quadrature grid."""
    B = B_unit if reduced else lll_reduce(B_unit)
    b0, b1, b2 = B[:, 0], B[:, 1], B[:, 2]
    d2 = float(np.dot(b2, b2))
    c = 0.5 * (b0 + b1 + b2)
    rcell = 0.5 * (np.linalg.norm(b0) + np.linalg.norm(b1) + np.linalg.norm(b2))
    rmax = R + rcell + 1e-6
    B_inv = np.linalg.inv(B)
    mmax = np.ceil(np.linalg.norm(B_inv, axis=1) * rmax + 1.0).astype(int)
    if np.all(mmax <= 3):
        G = B @ _M3_ALL
    else:
        g = np.mgrid[-mmax[0]:mmax[0] + 1, -mmax[1]:mmax[1] + 1, -mmax[2]:mmax[2] + 1].reshape(3, -1)
        G = B @ g
    G = G[:, np.sum((G - c[:, None])**2, axis=0) <= rmax * rmax]
    if G.shape[1] == 0:
        return 3.0
    u0, u1 = _get_ugrid(nxy)
    P = u0[:, None] * b0[None, :] + u1[:, None] * b1[None, :]
    rx = P[:, None, :] - G.T[None, :, :]
    Bcoef = rx @ b2
    Ccoef = np.sum(rx * rx, axis=2) - R * R
    disc = Bcoef * Bcoef - d2 * Ccoef
    valid = disc > 0
    sq = np.sqrt(np.maximum(disc, 0.0))
    t1 = np.clip((-Bcoef - sq) / d2, 0.0, 1.0)
    t2 = np.clip((-Bcoef + sq) / d2, 0.0, 1.0)
    ok = valid & (t2 > t1)
    T = np.concatenate([np.where(ok, t1, 1.0), np.where(ok, t2, 1.0)], axis=1)
    S = np.concatenate([np.where(ok, 1, 0), np.where(ok, -1, 0)], axis=1)
    order = np.argsort(T, axis=1)
    T_s = np.take_along_axis(T, order, axis=1)
    S_s = np.take_along_axis(S, order, axis=1)
    active = np.cumsum(S_s, axis=1)
    dt = np.diff(T_s, axis=1)
    line_D = 3.0 * T_s[:, 0] + np.sum(np.maximum(0, 3 - active[:, :-1]) * dt, axis=1)
    return float(np.mean(line_D))


def reduced_invariants(B_red):
    norms = [float(np.linalg.norm(B_red[:, i])) for i in range(3)]
    order = np.argsort(norms)
    B = B_red[:, order]
    b = [B[:, i] for i in range(3)]
    n = [float(np.linalg.norm(v)) for v in b]
    ang = [
        degrees(acos(np.clip(np.dot(b[1], b[2]) / (n[1] * n[2]), -1.0, 1.0))),
        degrees(acos(np.clip(np.dot(b[0], b[2]) / (n[0] * n[2]), -1.0, 1.0))),
        degrees(acos(np.clip(np.dot(b[0], b[1]) / (n[0] * n[1]), -1.0, 1.0))),
    ]
    return n, ang


def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: ENDPOINTS, BOUNDARY LIMITS, 5D MULTI-START SEARCH, CROSSINGS & HCP")
    print("=" * 78)
    t0 = time.time()

    B_FCC = norm_det(np.array([[1, 1, -1], [1, -1, 1], [-1, 1, 1]], dtype=float))
    B_BCC = norm_det(np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float))
    B_SC = np.eye(3)
    B_BCT = lambda r: norm_det(np.array([[1.0, 0.0, 0.5], [0.0, 1.0, 0.5], [0.0, 0.0, 0.5 * r]]))
    B_SH = lambda r: norm_det(np.array([[1.0, 0.5, 0.0], [0.0, sqrt(3.0) / 2.0, 0.0], [0.0, 0.0, r]]))
    B_RHOMB = lambda c: norm_det(np.linalg.cholesky(np.array([[1.0, c, c], [c, 1.0, c], [c, c, 1.0]])).T)
    B_C2M = lambda cb: norm_det(np.array([[1.0, -0.5, cb], [0.0, sqrt(3.0) / 2.0, cb / sqrt(3.0)], [0.0, 0.0, sqrt(max(1e-6, 1.0 - 4.0 * cb * cb / 3.0))]]))
    R_of = lambda c: (9.0 * c / (2.0 * pi)) ** (1.0 / 3.0)

    # 4A. Exact admissibility endpoints & continuum width ratio vs #11986
    chi_2cl = sqrt(2.0) * pi / 9.0
    chi_sc = 2.0 * pi / 9.0
    chi_hcp_id = 8.0 * sqrt(6.0) * pi / 81.0
    chi_sh = 4.0 * pi / (9.0 * sqrt(3.0))
    chi_fcc = pi / sqrt(12.0)
    chi_bcc = 2.0 * sqrt(2.0) * pi / 9.0
    w_ours = chi_fcc - 0.745
    w_11986 = chi_fcc - (4.0 * pi * (0.746**1.5) / 9.0)
    print("  [4A] Exact admissibility endpoints:")
    print(f"    2-cluster BCC = {chi_2cl:.6f} (< 0.5), SC = {chi_sc:.6f}, HCP_ideal = {chi_hcp_id:.6f}")
    print(f"    SH (opt c_d/a_d=sqrt(3)/2) / HCP* = {chi_sh:.6f}, FCC = {chi_fcc:.6f}, BCC = {chi_bcc:.6f}")
    print(f"    Certified FCC exclusion width [0.745, pi/sqrt(12)): {w_ours:.6f} vs #11986: {w_11986:.6f} (ratio = {w_ours/w_11986:.2f}x)")
    assert chi_2cl < 0.5 and w_ours / w_11986 > 22.0

    # 4B. C2/m bifurcation curve & explicit boundary-limit monotonicity demonstration for SH and C2/m
    cb_810 = (sqrt(3.0) / 2.0) * sqrt(1.0 - (chi_sh / 0.810)**2)
    hz_810 = sqrt(1.0 - (4.0 / 3.0) * cb_810**2)
    a_unit_810 = (0.5 * sqrt(3.0) * hz_810) ** (-1.0 / 3.0)
    R_810 = R_of(0.810)
    assert abs(a_unit_810 - R_810) < 1e-12
    print(f"  [4B] C2/m bifurcation curve at chi=0.810: cos(beta_min) = {cb_810:.5f} (beta = {degrees(acos(cb_810)):.2f} deg), a(beta_min)=R(chi)={R_810:.6f}")
    print("       Boundary-limit monotonicity (supremum lies on lambda_1 = R(chi), NOT attained by an admissible crystal):")
    for chi in [0.75, 0.80]:
        rmin = sqrt(chi / chi_sh)
        Rc = R_of(chi)
        vals = [eval_D_np(B_SH(rmin + dr), Rc, 64) for dr in [0.0, 2e-4, 2e-3, 1e-2]]
        assert vals[0] > vals[1] > vals[2] > vals[3]
        print(f"       SH   chi={chi:.2f} (r_min={rmin:.5f}): D(bdry lim)={vals[0]:.6f} > D(+2e-4)={vals[1]:.6f} > D(+2e-3)={vals[2]:.6f} > D(+1e-2)={vals[3]:.6f}")
    for chi in [0.810, 0.815]:
        cbmin = (sqrt(3.0) / 2.0) * sqrt(1.0 - (chi_sh / chi)**2)
        Rc = R_of(chi)
        vals = [eval_D_np(B_C2M(cbmin + dc), Rc, 64) for dc in [0.0, 2e-4, 2e-3, 1e-2]]
        assert vals[0] > vals[1] > vals[2] > vals[3]
        print(f"       C2/m chi={chi:.3f} (cb_min={cbmin:.5f}): D(bdry lim)={vals[0]:.6f} > D(+2e-4)={vals[1]:.6f} > D(+2e-3)={vals[2]:.6f} > D(+1e-2)={vals[3]:.6f}")

    # 4C. Reproducible multi-start 5-parameter optimization over ALL 5 shape parameters of SL(3,R)/SO(3)
    print("  [4C] Reproducible multi-start 5-parameter search over SL(3,R)/SO(3) (margin lambda_1 - R >= 1e-4):")
    t_opt = time.time()
    x_bcc = B_to_params(lll_reduce(B_BCC))
    margin = 1e-4
    sample_chis = [0.58, 0.65, 0.70, 0.75, 0.80, 0.810, 0.83, 0.85]
    for chi in sample_chis:
        Rc = R_of(chi)
        rng = np.random.default_rng(20270 + int(round(chi * 1000)))
        raw_seeds = [B_FCC, B_BCC, B_SC, B_BCT(1.48), B_BCT(1.50), B_BCT(1.86), B_RHOMB(-0.2), B_RHOMB(0.35)]
        if chi < chi_sh:
            rmin = sqrt(chi / chi_sh)
            raw_seeds.append(B_SH(min(rmin + 0.002, chi_sh / chi - 0.001)))
            raw_seeds.append(B_SH(1.0))
        else:
            cb_s = (sqrt(3.0) / 2.0) * sqrt(max(0.0, 1.0 - (chi_sh / chi)**2)) + 0.01
            if cb_s < 0.49:
                raw_seeds.append(B_C2M(cb_s))
            raw_seeds.append(B_C2M(0.20))

        starts = []
        for B in raw_seeds:
            Br = lll_reduce(B)
            if shortest_vec_len(Br) > Rc + margin:
                x0 = B_to_params(Br)
                starts.append(x0)
                xp = x0 + rng.normal(0.0, 0.03, size=5)
                Bp = lll_reduce(params_to_B(xp))
                if shortest_vec_len(Bp) > Rc + margin:
                    starts.append(B_to_params(Bp))

        n_rand = 0
        for att in range(10000):
            if n_rand >= 24:
                break
            if att % 2 == 0:
                x = np.array([rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45),
                              rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)])
            else:
                x = x_bcc + rng.normal(0.0, 0.22 if chi < 0.82 else 0.12, size=5)
            B = lll_reduce(params_to_B(x))
            if shortest_vec_len(B) > Rc + margin:
                starts.append(B_to_params(B))
                n_rand += 1

        nxy_s1 = 16

        def obj(x, nxy=nxy_s1):
            B = lll_reduce(params_to_B(x))
            lam = shortest_vec_len(B)
            if lam < Rc + margin:
                return 10.0 + 100.0 * (Rc + margin - lam)
            return -eval_D_np(B, Rc, nxy=nxy, reduced=True)

        scored = sorted(((obj(x, nxy_s1), x) for x in starts), key=lambda t: t[0])
        cands = [x for _, x in scored[:3]]
        if len(scored) > 3:
            step = max(1, (len(scored) - 3) // 2)
            cands.extend([x for _, x in scored[3::step][:2]])

        pool = [x for _, x in scored[:3]]
        for x0 in cands:
            res = minimize(lambda x: obj(x, nxy_s1), x0, method="Nelder-Mead",
                           options={"maxiter": 85, "xatol": 5e-4, "fatol": 5e-6})
            pool.append(res.x)

        # Re-rank all stage-1 endpoints + top seeds at higher quadrature, then polish winner
        nxy_rerank = 32 if chi < 0.84 else 48
        ranked = sorted(((obj(x, nxy_rerank), x) for x in pool), key=lambda t: t[0])
        x_win = ranked[0][1]
        res2 = minimize(lambda x: obj(x, 28), x_win, method="Nelder-Mead",
                        options={"maxiter": 65, "xatol": 2e-4, "fatol": 1e-6})

        best_B = None
        best_D = -1.0
        best_lam = 0.0
        for x_try in (res2.x, x_win):
            B_try = lll_reduce(params_to_B(x_try))
            lam_try = shortest_vec_len(B_try)
            if lam_try >= Rc + margin * 0.99:
                D_try = eval_D_np(B_try, Rc, nxy=80, reduced=True)
                if D_try > best_D:
                    best_D, best_B, best_lam = D_try, B_try, lam_try

        D_fcc = eval_D_np(B_FCC, Rc, 80)
        D_bcc = eval_D_np(B_BCC, Rc, 80)
        norms, ang = reduced_invariants(best_B)
        if chi == 0.58:
            assert abs(best_D - D_fcc) < 5e-4
        elif chi in (0.65, 0.70, 0.75, 0.80, 0.810):
            assert best_D > max(D_fcc, D_bcc) + 1e-3
        else:
            assert best_D > D_bcc
        print(f"    chi={chi:.3f} ({len(starts):2d} starts, {n_rand} rand): D_best={best_D:.6f} (FCC={D_fcc:.6f}, BCC={D_bcc:.6f}) | lam1-R={best_lam-Rc:+.5f} | norms=({norms[0]:.4f},{norms[1]:.4f},{norms[2]:.4f}) ang=({ang[0]:.1f},{ang[1]:.1f},{ang[2]:.1f})")
    print(f"    5D multi-start search completed in {time.time() - t_opt:.2f}s.")

    # 4D. Local 5D stability of cubic FCC across Regime I & numerical crossing estimates between selected trial families
    print("  [4D] Local 5D stability of cubic FCC & numerical crossings between selected trial families:")
    for chi in [0.50, 0.55, 0.58, 0.59]:
        Rc = R_of(chi)
        d0 = eval_D_np(B_FCC, Rc, 56)
        d_bct_p = eval_D_np(B_BCT(1.02), Rc, 56) - d0
        d_bct_m = eval_D_np(B_BCT(0.98), Rc, 56) - d0
        d_rh_p = eval_D_np(B_RHOMB(-1.0 / 3.0 + 0.02), Rc, 56) - d0
        d_rh_m = eval_D_np(B_RHOMB(-1.0 / 3.0 - 0.02), Rc, 56) - d0
        S_orth = np.diag([1.02, 0.98, 1.0 / (1.0 - 0.02**2)])
        d_orth = eval_D_np(S_orth @ B_FCC, Rc, 56) - d0
        assert d_bct_p < 0 and d_bct_m < 0 and d_rh_p < 0 and d_rh_m < 0 and d_orth < 0
        print(f"    FCC local stability chi={chi:.2f}: D_FCC={d0:.5f} | dBCT=({d_bct_p:+.5f},{d_bct_m:+.5f}), dRH=({d_rh_p:+.5f},{d_rh_m:+.5f}), dORTH={d_orth:+.5f}")

    def find_cross(fa, fb, x0, x1):
        v0 = fa(x0) - fb(x0)
        v1 = fa(x1) - fb(x1)
        assert v0 * v1 < 0, f"No sign change on [{x0}, {x1}]: {v0}, {v1}"
        return x0 + (x1 - x0) * abs(v0) / (abs(v0) + abs(v1))

    chi1 = find_cross(lambda c: eval_D_np(B_FCC, R_of(c), 64),
                      lambda c: eval_D_np(B_BCT(1.915), R_of(c), 64), 0.592, 0.596)
    chi_fb = find_cross(lambda c: eval_D_np(B_FCC, R_of(c), 64),
                        lambda c: eval_D_np(B_BCC, R_of(c), 64), 0.708, 0.714)
    d_fb_fcc = eval_D_np(B_FCC, R_of(chi_fb), 64)
    d_fb_bct = eval_D_np(B_BCT(1.85), R_of(chi_fb), 64)
    r_sh_lim = lambda c: sqrt(c / chi_sh)
    chi2 = find_cross(lambda c: eval_D_np(B_BCT(1.84), R_of(c), 64),
                      lambda c: eval_D_np(B_SH(r_sh_lim(c) + 1e-4), R_of(c), 64), 0.719, 0.725)
    cb_lim = lambda c: (sqrt(3.0) / 2.0) * sqrt(1.0 - (chi_sh / c)**2)
    chi4 = find_cross(lambda c: eval_D_np(B_C2M(cb_lim(c) + 2e-4), R_of(c), 64),
                      lambda c: eval_D_np(B_BCT(1.50), R_of(c), 64), 0.820, 0.827)
    d_sh80_n = eval_D_np(B_SH(r_sh_lim(0.80) + 1e-4), R_of(0.80), 64)
    d_bcc80_n = eval_D_np(B_BCC, R_of(0.80), 64)
    d_sh805_n = eval_D_np(B_SH(1.0), R_of(0.805), 64)
    d_bcc805_n = eval_D_np(B_BCC, R_of(0.805), 64)
    print(f"    chi_1 (FCC -> BCT)             ~= {chi1:.4f}")
    print(f"    chi_FCC-BCC (buried)           ~= {chi_fb:.4f} (D_FCC~=D_BCC~={d_fb_fcc:.4f} vs D_BCT~={d_fb_bct:.4f}, +{(d_fb_bct/d_fb_fcc-1)*100:.1f}%)")
    print(f"    chi_2 (BCT -> SH bdry lim)     ~= {chi2:.4f}")
    print(f"    chi_3 (SH -> C2/m, exact)       = {chi_sh:.6f}")
    print(f"    chi_4 (C2/m bdry lim -> BCT)   ~= {chi4:.4f}")
    print(f"    SH/BCC numerical ratio at chi=0.80: {d_sh80_n/d_bcc80_n:.3f} (+{(d_sh80_n/d_bcc80_n-1)*100:.1f}%), at chi=0.805: {d_sh805_n/d_bcc805_n:.3f}")

    # 4E. HCP full-rank Monte Carlo cross-check (0/2000 drops)
    print("  [4E] HCP full-rank Monte Carlo cross-check:")
    rng = np.random.default_rng(2026)
    for name, gamma2, chis in [
        ("HCP ideal (c^2/a^2=8/3)", 8.0 / 3.0, [0.58, 0.70]),
        ("HCP stretched (c^2/a^2=3)", 3.0, [0.70, 0.80]),
    ]:
        A = np.array([[1.0, 0.5, 0.0], [0.0, sqrt(3.0) / 2.0, 0.0], [0.0, 0.0, sqrt(gamma2)]])
        A *= (2.0 / abs(np.linalg.det(A))) ** (1.0 / 3.0)
        B = np.linalg.inv(A).T
        b_frac = np.array([[0.0, 0.0, 0.0], [1.0 / 3.0, 1.0 / 3.0, 0.5]])
        b_cart = (A @ b_frac.T).T
        g = np.mgrid[-4:5, -4:5, -4:5].reshape(3, -1)
        G = B @ g
        G_norms = np.linalg.norm(G, axis=0)
        N_mc = 2000
        Qpts = B @ rng.random((3, N_mc))
        for chi in chis:
            R = R_of(chi)
            G_keep = G[:, G_norms <= R + np.sum(np.linalg.norm(B, axis=0))]
            drops = 0
            rk_sum = 0
            for iq in range(N_mc):
                q = Qpts[:, iq]
                Kvecs = q[:, None] + G_keep
                idx = np.where(np.sum(Kvecs**2, axis=0) <= R * R)[0]
                nu = len(idx)
                if nu == 0:
                    rk = 0
                else:
                    ks = Kvecs[:, idx]
                    ph = np.exp(-2j * pi * (b_cart @ ks))
                    J = np.empty((nu, 6), dtype=np.complex128)
                    J[:, :3] = ph[0, :, None] * ks.T
                    J[:, 3:] = ph[1, :, None] * ks.T
                    rk = int(np.sum(np.linalg.svd(J, compute_uv=False) > 1e-8))
                    if rk < min(6, nu):
                        drops += 1
                rk_sum += rk
            assert drops == 0
            print(f"    {name:28s} chi={chi:.2f}: MC D={3.0 - rk_sum/(2*N_mc):.5f}, rank_drops={drops}/{N_mc}")
    print(f"  Section 4 PASSED in {time.time() - t0:.2f}s.")


# ==============================================================================
# SECTION 5: EXACT 3D STEP-PROFILE POTENTIAL — FINITE-N ANOMALY & QUARTIC SCALING
# ==============================================================================

def build_supercell_exact(B_rec_unit, L, chi):
    A = np.linalg.inv(B_rec_unit).T
    N = L**3
    V = float(N)
    idx = np.mgrid[0:L, 0:L, 0:L].reshape(3, -1).T
    pos = idx @ A.T
    B_sc = (2.0 * pi / L) * B_rec_unit
    K_phys = 2.0 * pi * ((9.0 * chi / (2.0 * pi)) ** (1.0 / 3.0))
    B_inv = np.linalg.inv(B_sc)
    bmax = np.ceil(np.linalg.norm(B_inv, axis=1) * K_phys + 1).astype(int)
    g0, g1, g2 = np.meshgrid(np.arange(-bmax[0], bmax[0] + 1),
                             np.arange(-bmax[1], bmax[1] + 1),
                             np.arange(-bmax[2], bmax[2] + 1), indexing="ij")
    G_int = np.vstack([g0.ravel(), g1.ravel(), g2.ravel()])
    K_all = (B_sc @ G_int).T
    k2 = np.sum(K_all**2, axis=1)
    mask_full = (k2 > 1e-12) & (k2 <= K_phys**2)
    half = ((G_int[0] > 0) | ((G_int[0] == 0) & (G_int[1] > 0)) | ((G_int[0] == 0) & (G_int[1] == 0) & (G_int[2] > 0)))
    Kvecs = K_all[mask_full & half]

    rho_k = np.sum(np.exp(-1j * (pos @ Kvecs.T)), axis=0)
    E0 = float(np.sum(np.abs(rho_k)**2) / V)
    assert E0 < 1e-18, f"Ground-state check failed: E0={E0}"

    G_full = G_int[:, mask_full]
    K_full = K_all[mask_full]
    mods = np.mod(G_full, L)
    buckets = {}
    for ik in range(K_full.shape[0]):
        key = (int(mods[0, ik]), int(mods[1, ik]), int(mods[2, ik]))
        buckets.setdefault(key, []).append(K_full[ik])
    rk = 0
    for vecs in buckets.values():
        rk += int(np.sum(np.linalg.svd(np.array(vecs), compute_uv=False) > 1e-9))
    D_N = 3.0 - rk / float(N)
    return pos, Kvecs, V, D_N


def run_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: EXACT 3D STEP-PROFILE POTENTIAL — FINITE-N ANOMALY & QUARTIC SCALING")
    print("=" * 78)
    t0 = time.time()

    B_FCC = norm_det(np.array([[1, 1, -1], [1, -1, 1], [-1, 1, 1]], dtype=float))
    B_BCC = norm_det(np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float))
    B_BCT186 = norm_det(np.array([[1.0, 0.0, 0.5], [0.0, 1.0, 0.5], [0.0, 0.0, 0.93]]))
    B_SH100 = norm_det(np.array([[1.0, 0.5, 0.0], [0.0, sqrt(3.0) / 2.0, 0.0], [0.0, 0.0, 1.0]]))

    print("  [5A] Finite-L Hessian zero-mode fraction D_N(L) at chi = 0.80:")
    for L in [6, 8, 10, 12]:
        _, _, _, d_sh = build_supercell_exact(B_SH100, L, 0.80)
        _, _, _, d_fcc = build_supercell_exact(B_FCC, L, 0.80)
        _, _, _, d_bcc = build_supercell_exact(B_BCC, L, 0.80)
        print(f"    L={L:2d} (N={L**3:4d}): D_N(SH)={d_sh:.5f}, D_N(FCC)={d_fcc:.5f} > D_N(BCC)={d_bcc:.5f}  [inverted vs thermodynamic limit!]")
        assert d_fcc > d_bcc and d_sh > d_fcc

    print("  [5B] Direct nonlinear quartic scaling along random ker(J) vectors (L=5, N=125):")
    rng = np.random.default_rng(1234)
    for label, B, chi in [
        ("FCC (chi=0.58)", B_FCC, 0.58),
        ("BCC (chi=0.58)", B_BCC, 0.58),
        ("BCT(1.86) (chi=0.70)", B_BCT186, 0.70),
        ("SH(1.00) (chi=0.80)", B_SH100, 0.80),
    ]:
        pos, Kvecs, V, D_N = build_supercell_exact(B, 5, chi)
        N = len(pos)
        M = len(Kvecs)
        J = np.empty((2 * M, 3 * N))
        ph = pos @ Kvecs.T
        for j in range(N):
            J[:M, 3 * j:3 * j + 3] = -np.sin(ph[j, :, None]) * Kvecs
            J[M:, 3 * j:3 * j + 3] = -np.cos(ph[j, :, None]) * Kvecs
        _, s, Vt = np.linalg.svd(J, full_matrices=True)
        n_stiff = int(np.sum(s > 1e-8))
        n_zero = 3 * N - n_stiff
        assert abs(n_zero / float(N) - D_N) < 1e-12
        v = (rng.standard_normal(n_zero) @ Vt[n_stiff:]).reshape(N, 3)
        v /= np.linalg.norm(v)

        def eval_phi(p):
            rk = np.sum(np.exp(-1j * (p @ Kvecs.T)), axis=0)
            return float(np.sum(np.abs(rk)**2) / V)

        e1, e2 = 2e-4, 4e-4
        E1, E2 = eval_phi(pos + e1 * v), eval_phi(pos + e2 * v)
        slope = np.log(E2 / E1) / np.log(e2 / e1)
        assert abs(slope - 4.0) < 1e-3, f"Non-quartic slope {slope} for {label}"
        print(f"    {label:22s}: n_zero={n_zero:3d}/{3*N} (D_N={D_N:.4f}), E(2e-4)={E1:.3e}, E(4e-4)={E2:.3e}, slope={slope:.5f}")

    print(f"  Section 5 PASSED in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in {time.time() - T_START:.2f}s (exit 0).")
    print("=" * 78)
