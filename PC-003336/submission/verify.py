#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003336 (PC-3336, Revision Round 2):
"Experimental identification of point-node A versus line-node B equal-spin-triplet
states in UGe2, URhGe, and UCoGe"

Dependencies: Python 3 stdlib + numpy + scipy only (no network access).
Reproduces every analytical benchmark, material parameter conversion, coupled
SCTMA + Abrikosov-lattice SIV calculation, vortex-scattering sensitivity sweep
(alpha_v in [0, 2] and microscopic BPT Andreev transport), 5-crystal Taupin
UCoGe audit, full 3-axis D2h (Au, B1u, B2u, B3u) paramagnetic UCoGe comparison
including general anisotropic A_u(c_a, c_b, c_c) degeneracy bounds (Sec. 4F),
FMR spin-current obstruction bounds, and 3D field-angle-resolved specific heat
C(theta_H, phi_H) with URhGe amplitude/uncertainty overlap analysis (Sec. 6E)
reported in SOLUTION.md and CHANGES.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import time
import numpy as np
from scipy import optimize, special

T_START = time.perf_counter()

# ---------------------------------------------------------------------------
# Physical constants & published material parameters (all from opened papers)
# ---------------------------------------------------------------------------
MU0 = 4.0e-7 * np.pi          # T m A^-1
MU_B = 9.2740100783e-24       # J T^-1
N_A = 6.02214076e23           # mol^-1
NA_MUB_MJ = N_A * MU_B * 1e3  # 5584.9397... mJ mol^-1 T^-1
L0_WFL = 2.44e-8              # W Ohm K^-2 (Wiedemann-Franz Lorenz number; 1410.8361)
EULER_GAMMA = np.euler_gamma  # 0.5772156649015329
ALPHA_AG_CRIT = 1.0 / (2.0 * np.exp(EULER_GAMMA))  # 0.2807297... (Graf 9509046 p.10: ~0.28)
GAMMA_NC_OVER_TC0 = np.pi * ALPHA_AG_CRIT          # 0.88193849...
RHO_0C_AG = 45.0              # uOhm cm (1901.00684 Fig. 6 for UCoGe & URhGe)

# ---------------------------------------------------------------------------
# Quadrature grids
# ---------------------------------------------------------------------------
def make_composite_u_grid(edges, n_per_panel, half_only=True):
    """Composite Gauss-Legendre grid on u = cos(theta) resolving nodes at u=0 and u=+-1."""
    us, ws = [], []
    gn, gw = np.polynomial.legendre.leggauss(n_per_panel)
    for a, b in zip(edges[:-1], edges[1:]):
        mid = 0.5 * (a + b)
        hlf = 0.5 * (b - a)
        us.append(mid + hlf * gn)
        ws.append(hlf * gw)
    u_pos = np.concatenate(us)
    w_pos = np.concatenate(ws)
    if half_only:
        return u_pos, w_pos
    u_all = np.concatenate([-u_pos[::-1], u_pos])
    w_all = np.concatenate([w_pos[::-1], w_pos]) * 0.5
    return u_all, w_all

def make_fs_grid(edges, n_per_panel, n_ph, half_only=True):
    u, w_th = make_composite_u_grid(edges, n_per_panel, half_only=half_only)
    th = np.arccos(u)
    ph = (np.arange(n_ph) + 0.5) * (2.0 * np.pi / n_ph)
    w_ph = np.full(n_ph, 1.0 / n_ph)
    TH, PH = np.meshgrid(th, ph, indexing='ij')
    W = np.outer(w_th, w_ph)
    return TH, PH, W

# High-res grid for B=0 SCTMA & BPT (resolves nodes down to gamma/Delta ~ 1e-5)
EDGES_H = [0.0, 1e-4, 1e-3, 1e-2, 0.05, 0.2, 0.6, 0.9, 0.98, 0.999, 1.0]
TH_H, PH_H, W_H = make_fs_grid(EDGES_H, 8, 36, half_only=True)  # 80 x 36
# Composite grid for real-space Abrikosov-cell SIV + SCTMA
EDGES_S = [0.0, 0.005, 0.03, 0.12, 0.35, 0.70, 0.93, 0.99, 1.0]
TH_S, PH_S, W_S = make_fs_grid(EDGES_S, 6, 24, half_only=True)  # 48 x 24

# Precomputed trigonometric grids (exact, avoids repeated trig calls)
SIN_TH_H, COS_TH_H = np.sin(TH_H), np.cos(TH_H)
COS_PH_H, SIN_PH_H = np.cos(PH_H), np.sin(PH_H)
KX_H, KY_H, KZ_H = SIN_TH_H * COS_PH_H, SIN_TH_H * SIN_PH_H, COS_TH_H
VX2_H, VY2_H, VZ2_H = KX_H ** 2, KY_H ** 2, KZ_H ** 2

SIN_TH_S, COS_TH_S = np.sin(TH_S), np.cos(TH_S)
COS_PH_S, SIN_PH_S = np.cos(PH_S), np.sin(PH_S)
KX_S, KY_S, KZ_S = SIN_TH_S * COS_PH_S, SIN_TH_S * SIN_PH_S, COS_TH_S
VX2_S, VY2_S, VZ2_S = KX_S ** 2, KY_S ** 2, KZ_S ** 2

# Precomputed 32-point Gauss-Legendre Matsubara quadrature nodes/weights
_GL32_N, _GL32_W = np.polynomial.legendre.leggauss(32)
_GL32_T = 0.5 * (_GL32_N + 1.0)
_GL32_WT = 0.5 * _GL32_W

# Folded phi index subsets on PH_S (24 uniform points) exploiting exact symmetries
_PH_S_Q1 = slice(0, 6)                      # 4-fold symmetry (4x)
_PH_S_H1 = slice(0, 12)                     # pi-periodicity / even-cos symmetry (2x)
_PH_S_SIN_FOLD = np.array([0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17])  # sin(pi-ph)=sin(ph) (2x)

def make_radial_grid(n_r=48):
    u, wu = np.polynomial.legendre.leggauss(n_r)
    s = 0.5 * (u + 1.0)
    ws = 0.5 * wu
    return s * s, ws * (4.0 * s**3)

X_R, W_R = make_radial_grid(48)

# Singularity-free theta-grid for exact <|varphi|^-1> of point-node states
_th_n, _th_w = np.polynomial.legendre.leggauss(128)
TH_T_1D = 0.25 * np.pi * (_th_n + 1.0)
WTH_T_1D = 0.25 * np.pi * _th_w
PH_T_1D = (np.arange(128) + 0.5) * (2.0 * np.pi / 128)
WPH_T_1D = np.full(128, 1.0 / 128)
TH_T, PH_T = np.meshgrid(TH_T_1D, PH_T_1D, indexing='ij')
W_T_SIN = np.outer(WTH_T_1D * np.sin(TH_T_1D), WPH_T_1D)

# ---------------------------------------------------------------------------
# Gap angular basis functions |varphi(theta, phi)|^2 normalized to <|varphi|^2> = 1
# Canonical polar axis = unique symmetry axis z (easy axis M0 in FM;
# or principal nodal axis c/b/a via permutation perm in B=0 PM).
# ---------------------------------------------------------------------------
_GAP_F2_CACHE = {}
def gap_f2(model, TH, PH, W, eps=1.0):
    key = (model, id(TH), float(eps))
    cached = _GAP_F2_CACHE.get(key)
    if cached is not None:
        return cached
    if TH is TH_H:
        st, ct, cp, sp = SIN_TH_H, COS_TH_H, COS_PH_H, SIN_PH_H
    elif TH is TH_S:
        st, ct, cp, sp = SIN_TH_S, COS_TH_S, COS_PH_S, SIN_PH_S
    else:
        st, ct = np.sin(TH), np.cos(TH)
        cp, sp = np.cos(PH), np.sin(PH)
    if model == 'BW_full':
        raw = np.ones_like(TH)
    elif model == 'A_iso':
        raw = st**2
    elif model == 'A_aniso':
        raw = st**2 * (cp**2 + (eps**2) * sp**2)
    elif model == 'B_polar':
        raw = ct**2
    elif model == 'A_hybrid_ns':
        raw = st**2 * (cp**2 + (eps**2) * sp**2) * ct**2
    elif model == 'Au_zf_all':
        raw = (st * cp)**2 * (st * sp)**2 * (ct**2)
    else:
        raise ValueError(f"Unknown model: {model}")
    res = raw / np.sum(W * raw)
    _GAP_F2_CACHE[key] = res
    return res

def exact_inv_phi_avg(model, eps=1.0):
    """Exact <|varphi|^-1> for nodeless and linear point-node states."""
    if model == 'BW_full':
        return 1.0
    if model in ('A_iso', 'A_aniso'):
        e = 1.0 if model == 'A_iso' else eps
        ang = np.cos(PH_T)**2 + (e**2) * np.sin(PH_T)**2
        norm = np.sum(W_T_SIN * (np.sin(TH_T)**2) * ang)
        return float(np.sqrt(norm) * np.sum(np.outer(WTH_T_1D, WPH_T_1D) / np.sqrt(ang)))
    raise ValueError(f"<|varphi|^-1> diverges for line-node model: {model}")

_BCS_CACHE = {}
def clean_bcs_params(model, eps=1.0):
    """Clean weak-coupling BCS Delta_00/Tc0, Delta_max/Tc0, and c_dop (1305.6835 Eqs. 202, 209)."""
    key = (model, round(eps, 6))
    if key in _BCS_CACHE:
        return _BCS_CACHE[key]
    f2 = gap_f2(model, TH_H, PH_H, W_H, eps)
    st2 = np.maximum(np.sin(TH_H)**2, 1e-30)
    mask = f2 > 1e-30
    avg_f2_lnf2 = np.sum(W_H[mask] * f2[mask] * np.log(f2[mask]))
    avg_f2_lnsin2 = np.sum(W_H * f2 * np.log(st2))
    d00 = np.pi * np.exp(-0.5 * avg_f2_lnf2 - EULER_GAMMA)
    dmax = d00 * np.sqrt(np.max(f2))
    c_dop = (1.0 / np.sqrt(2.0)) * np.exp(
        0.5 * avg_f2_lnf2 - 0.5 * avg_f2_lnsin2 + 0.5 * EULER_GAMMA
    )
    res = (d00, dmax, c_dop)
    _BCS_CACHE[key] = res
    return res

def _collapse_phi_if_axisym(f2, W):
    """Collapse exact azimuthal symmetries (axisymmetry 36x, or 4-fold mirror/inversion 4x)."""
    if f2.ndim == 2:
        if np.max(np.ptp(f2, axis=1)) < 1e-14:
            return f2[:, 0].copy(), np.sum(W, axis=1)
        n_ph = f2.shape[1]
        if n_ph % 4 == 0:
            q = n_ph // 4
            f0 = f2[:, :q]
            if (
                np.max(np.abs(f0 - f2[:, 2 * q - 1 : q - 1 : -1])) < 1e-14
                and np.max(np.abs(f0 - f2[:, 2 * q : 3 * q])) < 1e-14
                and np.max(np.abs(f0 - f2[:, 4 * q - 1 : 3 * q - 1 : -1])) < 1e-14
            ):
                W_fold = (
                    W[:, :q]
                    + W[:, 2 * q - 1 : q - 1 : -1]
                    + W[:, 2 * q : 3 * q]
                    + W[:, 4 * q - 1 : 3 * q - 1 : -1]
                )
                return f0.ravel().copy(), W_fold.ravel()
    return f2.ravel(), W.ravel()

def _solve_tilde_w_vec(om, delta0, f2_c, W_c, gamma_N, c_cot, tw_init=None):
    """Vectorized safeguarded Newton solver for positive Matsubara frequencies om > 0."""
    if gamma_N <= 1e-15:
        return om.copy()
    if delta0 <= 1e-15:
        return om + gamma_N
    d2_f2 = (delta0 * delta0) * f2_c
    Wd2 = W_c * d2_f2
    c2 = c_cot * c_cot
    pref = gamma_N * (1.0 + c2)
    lo = np.maximum(om, 1e-16)
    hi = np.maximum(
        om + 2.0 * pref / max(c2, 1e-2),
        2.0 * delta0 * float(np.sqrt(np.max(f2_c))) + om + 2.0 * gamma_N,
    )
    while True:
        inv_s = 1.0 / np.sqrt(hi[:, None] * hi[:, None] + d2_f2[None, :])
        g_hi = hi * (inv_s @ W_c)
        bad = (hi - om - pref * g_hi / (c2 + g_hi * g_hi)) < 0.0
        if not np.any(bad):
            break
        hi[bad] *= 2.0

    if tw_init is not None:
        tw = np.where((tw_init > lo) & (tw_init < hi), tw_init, np.minimum(om + gamma_N, 0.5 * (lo + hi)))
    else:
        tw = np.minimum(om + gamma_N, 0.5 * (lo + hi))
    tw = np.where((tw > lo) & (tw < hi), tw, 0.5 * (lo + hi))

    active = np.arange(len(om))
    for _ in range(60):
        if active.size == 0:
            break
        tw_a = tw[active]
        om_a = om[active]
        s2 = tw_a[:, None] * tw_a[:, None] + d2_f2[None, :]
        inv_s = 1.0 / np.sqrt(s2)
        g = tw_a * (inv_s @ W_c)
        gp = (inv_s / s2) @ Wd2
        denom = c2 + g * g
        F = tw_a - om_a - pref * g / denom
        Fp = 1.0 - pref * gp * (c2 - g * g) / (denom * denom)
        lo_a = lo[active]
        hi_a = hi[active]
        neg = F < 0.0
        lo_a = np.where(neg, tw_a, lo_a)
        hi_a = np.where(neg, hi_a, tw_a)
        lo[active] = lo_a
        hi[active] = hi_a
        done_now = np.abs(F) <= 1e-15 * (1.0 + tw_a)
        pos_fp = Fp > 0.0
        safe_fp = np.where(pos_fp, Fp, 1.0)
        tw_nr = np.where(pos_fp, tw_a - F / safe_fp, 0.5 * (lo_a + hi_a))
        in_br = (tw_nr > lo_a) & (tw_nr < hi_a)
        tw_next = np.where(done_now, tw_a, np.where(in_br, tw_nr, 0.5 * (lo_a + hi_a)))
        tw[active] = tw_next
        tol = 1e-15 + 1e-14 * tw_next
        still = (~done_now) & (np.abs(tw_next - tw_a) > tol) & ((hi_a - lo_a) > tol)
        active = active[still]
    return tw

# ---------------------------------------------------------------------------
# Self-consistent T-matrix approximation (SCTMA) at B = 0 (Graf 9509046)
# ---------------------------------------------------------------------------
def solve_tilde_w(omega, delta0, f2, W, gamma_N, c_cot):
    if gamma_N <= 1e-15:
        return omega
    if delta0 <= 1e-15:
        return omega + gamma_N
    f2_c, W_c = _collapse_phi_if_axisym(f2, W)
    d2_f2 = (delta0 * delta0) * f2_c
    c2 = c_cot * c_cot
    pref = gamma_N * (1.0 + c2)

    def resid(tw):
        g = float(np.dot(W_c, tw / np.sqrt(tw * tw + d2_f2)))
        return tw - omega - pref * g / (c2 + g * g)

    lo = max(omega, 1e-16)
    hi = max(
        omega + 2.0 * pref / max(c2, 1e-2),
        2.0 * delta0 * float(np.sqrt(np.max(f2_c))) + omega + 2.0 * gamma_N,
    )
    while resid(hi) < 0.0:
        hi *= 2.0

    if omega == 0.0 and resid(1e-15) >= 0.0:
        xs = np.geomspace(1e-14, hi, 100)
        prev = resid(xs[0])
        for i in range(1, len(xs)):
            cur = resid(xs[i])
            if prev < 0.0 and cur >= 0.0:
                return optimize.brentq(resid, xs[i - 1], xs[i], xtol=1e-13, rtol=1e-11)
            prev = cur
        return 0.0
    if resid(lo) > 0.0:
        return lo
    return optimize.brentq(resid, lo, hi, xtol=1e-13, rtol=1e-11)

_GAP_CACHE = {}
def solve_gap_T0_single(model, gamma_ratio, c_cot=0.0, eps=1.0):
    key = (model, round(gamma_ratio, 6), round(c_cot, 4), round(eps, 4))
    if key in _GAP_CACHE:
        return _GAP_CACHE[key]
    if gamma_ratio >= 1.0:
        _GAP_CACHE[key] = 0.0
        return 0.0
    d00, _, _ = clean_bcs_params(model, eps)
    if gamma_ratio <= 1e-10:
        _GAP_CACHE[key] = d00
        return d00
    f2_c, W_c = _collapse_phi_if_axisym(gap_f2(model, TH_H, PH_H, W_H, eps), W_H)
    Wf2_c = W_c * f2_c
    gamma_N = gamma_ratio * GAMMA_NC_OVER_TC0
    scale = max(d00, 1.0)
    om = scale * _GL32_T / (1.0 - _GL32_T)
    wj = _GL32_WT * scale / (1.0 - _GL32_T) ** 2
    ref_vals = np.array([float(np.dot(Wf2_c, 1.0 / np.sqrt(w * w + (d00 * d00) * f2_c))) for w in om])
    f2_max_sqrt = float(np.sqrt(np.max(f2_c)))
    c2 = c_cot * c_cot
    pref = gamma_N * (1.0 + c2)
    hi_pref = 2.0 * pref / max(c2, 1e-2)

    def gap_eq(d0):
        d02_f2 = (d0 * d0) * f2_c
        hi_base = 2.0 * d0 * f2_max_sqrt + 2.0 * gamma_N
        diff = 0.0
        for w, ww, rv in zip(om, wj, ref_vals):
            if gamma_N <= 1e-15:
                tw = w
            elif d0 <= 1e-15:
                tw = w + gamma_N
            else:
                def resid(tw_):
                    g = float(np.dot(W_c, tw_ / np.sqrt(tw_ * tw_ + d02_f2)))
                    return tw_ - w - pref * g / (c2 + g * g)
                lo = w if w > 1e-16 else 1e-16
                hi = max(w + hi_pref, hi_base + w)
                while resid(hi) < 0.0:
                    hi *= 2.0
                tw = lo if resid(lo) > 0.0 else optimize.brentq(resid, lo, hi, xtol=1e-13, rtol=1e-11)
            diff += ww * (float(np.dot(Wf2_c, 1.0 / np.sqrt(tw * tw + d02_f2))) - rv)
        return diff

    if gap_eq(1e-7) <= 0.0:
        sol = 0.0
    else:
        sol = optimize.brentq(gap_eq, 1e-7, d00 * 1.001, xtol=1e-6, rtol=1e-5)
    _GAP_CACHE[key] = sol
    return sol

# ---------------------------------------------------------------------------
# Coupled Real-Space Abrikosov-Cell SIV + SCTMA Solver (parameterized alpha_v)
# and Exact Microscopic BPT Andreev-Scattering Transport Solver
# ---------------------------------------------------------------------------
def _make_real_nres_eval(W_base, d2_base, ed_list):
    """Exact real-valued in-place evaluator for <Re(z / sqrt(z^2 + d^2))> with z = g + i*ed."""
    N = d2_base.size
    bufA = np.empty(N)
    bufR = np.empty(N)
    buf1 = np.empty(N)
    buf2 = np.empty(N)
    precomp = []
    for ed in ed_list:
        e2 = ed * ed
        precomp.append((d2_base - e2, e2, np.abs(ed)))
    inv_n = 1.0 / len(precomp)

    def eval_n_res(g, bufA=bufA, bufR=bufR, buf1=buf1, buf2=buf2):
        g2 = g * g
        four_g2 = 4.0 * g2
        n_acc = 0.0
        for c_arr, e2, abs_e in precomp:
            np.add(c_arr, g2, out=bufA)
            np.multiply(bufA, bufA, out=bufR)
            np.multiply(e2, four_g2, out=buf1)
            bufR += buf1
            np.sqrt(bufR, out=bufR)
            np.abs(bufA, out=buf1)
            buf1 += bufR
            buf1 *= 0.5
            np.sqrt(buf1, out=buf2)
            bufR *= buf2
            np.add(buf1, e2, out=buf2)
            buf2 *= g
            neg = bufA < 0.0
            if np.any(neg):
                buf2[neg] = abs_e[neg] * (buf1[neg] + g2)
            buf2 /= bufR
            n_acc += float(np.dot(W_base, buf2))
        return n_acc * inv_n

    return eval_n_res, precomp, (bufA, bufR, buf1, buf2)

def _brentq_siv(eval_n_res, lo, hi, gamma_N, c_cot, xtol, rtol):
    """Exact Brent solver for g - gamma_N*(1+c^2)*nr(g)/(c^2+nr(g)^2+1e-30) = 0 returning (gam, nr)."""
    c2 = c_cot * c_cot
    pref = gamma_N * (1.0 + c2)

    def eval_f(g):
        nr = eval_n_res(g)
        return nr, g - pref * nr / (c2 + nr * nr + 1e-30)

    nr_lo, f_lo = eval_f(lo)
    if f_lo >= 0.0:
        return lo, nr_lo

    if c_cot >= 1.0:
        hi_try = min(hi, max(lo * 2.0, gamma_N * 1.0001))
    elif c_cot > 0.0:
        hi_try = min(hi, max(lo * 2.0, pref / (2.0 * c_cot) * 1.0001))
    else:
        hi_try = min(hi, max(lo * 2.0, gamma_N / max(nr_lo, 1e-6) * 1.05))

    nr_hi, f_hi = eval_f(hi_try)
    while f_hi < 0.0:
        lo, nr_lo, f_lo = hi_try, nr_hi, f_hi
        hi_try = max(hi_try * 2.0, hi) if hi_try < hi else hi_try * 2.0
        nr_hi, f_hi = eval_f(hi_try)

    a, fa, nr_a = lo, f_lo, nr_lo
    b, fb, nr_b = hi_try, f_hi, nr_hi
    c, fc, nr_c = b, fb, nr_b
    d = e = b - a
    for _ in range(100):
        if (fb > 0.0 and fc > 0.0) or (fb < 0.0 and fc < 0.0):
            c, fc, nr_c = a, fa, nr_a
            d = e = b - a
        if abs(fc) < abs(fb):
            a, fa, nr_a = b, fb, nr_b
            b, fb, nr_b = c, fc, nr_c
            c, fc, nr_c = a, fa, nr_a
        tol1 = 0.5 * (xtol + rtol * abs(b))
        xm = 0.5 * (c - b)
        if abs(xm) <= tol1 or fb == 0.0:
            return b, nr_b
        if abs(e) >= tol1 and abs(fa) > abs(fb):
            s = fb / fa
            if a == c:
                p = 2.0 * xm * s
                q = 1.0 - s
            else:
                q = fa / fc
                r = fb / fc
                p = s * (2.0 * xm * q * (q - r) - (b - a) * (r - 1.0))
                q = (q - 1.0) * (r - 1.0) * (s - 1.0)
            if p > 0.0:
                q = -q
            p = abs(p)
            min1 = 3.0 * xm * q - abs(tol1 * q)
            min2 = abs(e * q)
            if 2.0 * p < (min1 if min1 < min2 else min2):
                e = d
                d = p / q
            else:
                d = xm
                e = d
        else:
            d = xm
            e = d
        a, fa, nr_a = b, fb, nr_b
        if abs(d) > tol1:
            b += d
        else:
            b += tol1 if xm > 0.0 else -tol1
        nr_b, fb = eval_f(b)
    return b, nr_b

_SIV_B0_CACHE = {}
_SIV_GAM_CACHE = {}

def siv_sctma_eval(model, b_field, gamma_N, d0_imp_band, c_cot=0.0, eps=1.0,
                   alpha_v=1.0):
    """
    Evaluate (n_res, gam_sol, kxx/kN, kyy/kN, kzz/kN) at T -> 0 with B_int || z.
    alpha_v parameterizes phenomenological isotropic vortex scattering Gamma_v = alpha_v * E_D0 / pi:
      alpha_v = 0.0 -> pure Kubert-Hirschfeld Doppler shift (cond-mat/9801105);
      alpha_v = 1.0 -> strongly disordered vortex lattice with l_v = pi * R_v.
    """
    if d0_imp_band <= 1e-8 or b_field >= 1.0:
        return 1.0, gamma_N, 1.0, 1.0, 1.0
    _, _, c_dop = clean_bcs_params(model, eps)
    d0 = d0_imp_band * np.sqrt(1.0 - b_field)

    if b_field <= 1e-12:
        if gamma_N <= 1e-14:
            return 0.0, 0.0, 0.0, 0.0, 0.0
        b0_key = (model, float(gamma_N), float(d0_imp_band), float(c_cot), float(eps))
        cached_b0 = _SIV_B0_CACHE.get(b0_key)
        if cached_b0 is not None:
            return cached_b0
        f2_h = gap_f2(model, TH_H, PH_H, W_H, eps)
        gam_sol = solve_tilde_w(0.0, d0, f2_h, W_H, gamma_N, c_cot)
        if gam_sol <= 1e-14:
            res = (0.0, 0.0, 0.0, 0.0, 0.0)
            _SIV_B0_CACHE[b0_key] = res
            return res
        d2_f2_h = d0 * d0 * f2_h
        g2_d2 = gam_sol * gam_sol + d2_f2_h
        n_sol = np.sum(W_H * gam_sol / np.sqrt(g2_d2))
        denom = g2_d2 ** 1.5
        k_fac = W_H * (3.0 * gam_sol * gam_sol) / denom
        kxx = gamma_N * np.sum(k_fac * VX2_H)
        kyy = gamma_N * np.sum(k_fac * VY2_H)
        kzz = gamma_N * np.sum(k_fac * VZ2_H)
        res = (n_sol, gam_sol, kxx, kyy, kzz)
        _SIV_B0_CACHE[b0_key] = res
        return res

    f2_s = gap_f2(model, TH_S, PH_S, W_S, eps)
    x_xi = np.sqrt(0.5 * b_field)
    E_D0 = c_dop * np.sqrt(b_field) * d0_imp_band
    delta_r2 = (d0**2) * (X_R**2 / (X_R**2 + x_xi**2))
    vs_r = E_D0 * ((1.0 - X_R**2) * X_R / (X_R**2 + x_xi**2))

    is_axisym = (eps == 1.0) or (model in ('BW_full', 'A_iso', 'B_polar'))
    if is_axisym:
        # Exact 4-fold azimuthal symmetry on PH_S (24 -> 6)
        f2_sub = f2_s[:, _PH_S_Q1]
        W_sub = 4.0 * W_S[:, _PH_S_Q1]
        st_sub = SIN_TH_S[:, _PH_S_Q1]
        ph_sub = PH_S[:, _PH_S_Q1]
        vx2_sub, vy2_sub, vz2_sub = VX2_S[:, _PH_S_Q1], VY2_S[:, _PH_S_Q1], VZ2_S[:, _PH_S_Q1]
        alphas = np.array([0.0])
    else:
        # Exact pi-periodicity on PH_S (24 -> 12) + reflection symmetry al <-> pi-al (8 -> 4)
        f2_sub = f2_s[:, _PH_S_H1]
        W_sub = 2.0 * W_S[:, _PH_S_H1]
        st_sub = SIN_TH_S[:, _PH_S_H1]
        ph_sub = PH_S[:, _PH_S_H1]
        vx2_sub, vy2_sub, vz2_sub = VX2_S[:, _PH_S_H1], VY2_S[:, _PH_S_H1], VZ2_S[:, _PH_S_H1]
        alphas = (np.arange(4) + 0.5) * (np.pi / 8.0)

    d2_base = (delta_r2[:, None, None] * f2_sub[None, :, :]).ravel()
    W_base = (W_R[:, None, None] * W_sub[None, :, :]).ravel()
    ed_list = [(vs_r[:, None, None] * (st_sub * np.sin(ph_sub - al))[None, :, :]).ravel() for al in alphas]

    eval_n_res, precomp, (bufA, bufR, buf1, buf2) = _make_real_nres_eval(W_base, d2_base, ed_list)

    if gamma_N <= 1e-14:
        gam_sol = 2e-4 * d0_imp_band
        n_sol = eval_n_res(gam_sol)
        return n_sol, 0.0, 0.0, 0.0, 0.0

    gam_key = (model, float(b_field), float(gamma_N), float(d0_imp_band), float(c_cot), float(eps))
    cached_gam = _SIV_GAM_CACHE.get(gam_key)
    if cached_gam is not None:
        gam_sol, n_sol = cached_gam
    else:
        lo = 1e-7 * d0_imp_band
        hi = max(gamma_N * (1.0 + c_cot**2) / max(c_cot**2, 1e-2), 3.0 * d0_imp_band + 2.0 * gamma_N)
        if c_cot == 0.0:
            hi = max(5.0 * d0_imp_band, 5.0 * gamma_N)
        gam_sol, n_sol = _brentq_siv(eval_n_res, lo, hi, gamma_N, c_cot, xtol=1e-9, rtol=1e-7)
        _SIV_GAM_CACHE[gam_key] = (gam_sol, n_sol)

    gam_tr = gam_sol + alpha_v * (E_D0 / np.pi)
    g2 = gam_tr * gam_tr
    four_g2 = 4.0 * g2
    kxx_acc = kyy_acc = kzz_acc = 0.0
    if is_axisym:
        W_vab = W_base * (1.5 * np.broadcast_to((vx2_sub + vy2_sub)[None, :, :], (len(X_R),) + vx2_sub.shape).ravel())
        W_vz = W_base * (3.0 * np.broadcast_to(vz2_sub[None, :, :], (len(X_R),) + vz2_sub.shape).ravel())
    else:
        W_vx = W_base * (3.0 * np.broadcast_to(vx2_sub[None, :, :], (len(X_R),) + vx2_sub.shape).ravel())
        W_vy = W_base * (3.0 * np.broadcast_to(vy2_sub[None, :, :], (len(X_R),) + vy2_sub.shape).ravel())
        W_vz = W_base * (3.0 * np.broadcast_to(vz2_sub[None, :, :], (len(X_R),) + vz2_sub.shape).ravel())

    for c_arr, e2, abs_e in precomp:
        np.add(c_arr, g2, out=bufA)
        np.multiply(bufA, bufA, out=bufR)
        np.multiply(e2, four_g2, out=buf1)
        bufR += buf1
        np.sqrt(bufR, out=bufR)          # R = w2
        np.abs(bufA, out=buf1)
        buf1 += bufR
        buf1 *= 0.5
        np.sqrt(buf1, out=buf2)          # q
        # wr = u = q (A>=0) or gam_tr*|e|/q (A<0)
        neg = bufA < 0.0
        if np.any(neg):
            buf2[neg] = (gam_tr * abs_e[neg]) / buf2[neg]
        # K_ker = (g2 + e2 - d2 + R) / (2 * wr * R) = (2*g2 + R - A) / (2 * wr * R)
        # Compute numerator in buf1 = g2 - c_arr + bufR (exact match to z2 - d2 + w2)
        np.subtract(bufR, c_arr, out=buf1)
        buf1 += g2
        np.multiply(buf2, bufR, out=bufR)
        bufR *= 2.0
        valid = buf2 > 1e-30
        if np.all(valid):
            buf1 /= bufR
        else:
            buf1 = np.where(valid, buf1 / np.where(valid, bufR, 1.0), 0.0)
        if is_axisym:
            kxx_acc += gamma_N * float(np.dot(W_vab, buf1))
            kzz_acc += gamma_N * float(np.dot(W_vz, buf1))
        else:
            kxx_acc += gamma_N * float(np.dot(W_vx, buf1))
            kyy_acc += gamma_N * float(np.dot(W_vy, buf1))
            kzz_acc += gamma_N * float(np.dot(W_vz, buf1))

    if is_axisym:
        kxx = kyy = kxx_acc
        kzz = kzz_acc
    else:
        inv_na = 1.0 / len(alphas)
        kxx = kxx_acc * inv_na
        kyy = kyy_acc * inv_na
        kzz = kzz_acc * inv_na
    return n_sol, gam_sol, kxx, kyy, kzz

def bpt_transport_eval(model, b_field, gamma_N, d0_imp_band, c_cot=0.0, eps=1.0):
    """
    Microscopic BPT Andreev vortex-lattice thermal transport at T -> 0
    (Vekhter & Houghton cond-mat/9904077 Eq. (kernel); Vorontsov & Vekhter cond-mat/0702226 Eq. (eq:tauH)).
    Reduces identically to Graf et al. Eq. (43) as b_field -> 0.
    """
    if d0_imp_band <= 1e-8 or b_field >= 1.0:
        return 1.0, gamma_N, 1.0, 1.0, 1.0
    if b_field <= 1e-12:
        return siv_sctma_eval(model, 0.0, gamma_N, d0_imp_band, c_cot, eps, alpha_v=0.0)
    _, _, c_dop = clean_bcs_params(model, eps)
    d0 = d0_imp_band * np.sqrt(1.0 - b_field)
    f2 = gap_f2(model, TH_H, PH_H, W_H, eps)
    st, ct = np.sin(TH_H), np.cos(TH_H)
    vx2, vy2, vz2 = (st * np.cos(PH_H))**2, (st * np.sin(PH_H))**2, ct**2
    v_scale = np.sqrt(2.0) * c_dop * np.sqrt(b_field) * d0_imp_band * np.maximum(st, 1e-12)

    def eval_P(gam):
        x = gam / v_scale
        erfcx_x = special.erfcx(x)
        # Asymptotic expansion for x > 20 prevents floating-point cancellation
        w_term = np.where(
            x > 20.0,
            1.0 / (x**2) - 1.5 / (x**4) + 3.75 / (x**6),
            2.0 * (1.0 - np.sqrt(np.pi) * x * erfcx_x),
        )
        P = 1.0 / np.sqrt(1.0 + (d0**2 * f2 / (v_scale**2)) * w_term)
        return P, erfcx_x

    def resid(gam):
        P, _ = eval_P(gam)
        nr = np.sum(W_H * P)
        return gam - gamma_N * (1.0 + c_cot**2) * nr / (c_cot**2 + nr * nr + 1e-30)

    lo = 1e-9 * d0_imp_band
    hi = max(gamma_N * (1.0 + c_cot**2) / max(c_cot**2, 1e-2), 5.0 * max(d0_imp_band, gamma_N))
    while resid(hi) < 0.0:
        hi *= 2.0
    gam_sol = lo if resid(lo) >= 0.0 else optimize.brentq(resid, lo, hi, xtol=1e-10, rtol=1e-8)
    P, erfcx_x = eval_P(gam_sol)
    nr = np.sum(W_H * P)
    inv_2tau = gam_sol + np.sqrt(np.pi) * (d0**2 * f2 / v_scale) * erfcx_x
    K = P / inv_2tau
    kxx = gamma_N * np.sum(W_H * (3.0 * vx2) * K)
    kyy = gamma_N * np.sum(W_H * (3.0 * vy2) * K)
    kzz = gamma_N * np.sum(W_H * (3.0 * vz2) * K)
    return nr, gam_sol, kxx, kyy, kzz

def bpt_clean_dos(model, b_field, eps=1.0):
    """Spatially averaged Pesch/BPT clean SIV residual DOS (Kusunose-Kimoto 1305.6835 Eq. 153)."""
    _, _, c_dop = clean_bcs_params(model, eps)
    f2 = gap_f2(model, TH_H, PH_H, W_H, eps)
    lam2 = 2.0 * (c_dop**2) * b_field * (np.sin(TH_H) ** 2)
    denom = np.sqrt(1.0 + 2.0 * (1.0 - b_field) * f2 / np.maximum(lam2, 1e-30))
    return np.sum(W_H / denom)

def eval_pm_d2h(base_model, gr, c_cot=0.0, eps=1.0, perm=(0, 1, 2)):
    """
    Evaluate B = 0 (paramagnetic) 3-axis (n_res, ka/kN, kb/kN, kc/kN) aligning the
    high-resolution polar grid with the unique symmetry axis of each D2h irrep:
      B1u (nodes on c): perm = (0, 1, 2)
      B2u (nodes on b; gap kc^2 + eps^2 ka^2): canonical (x,y,z) = (c,a,b) -> perm = (1, 2, 0)
      B3u (nodes on a; gap kc^2 + eps^2 kb^2): canonical (x,y,z) = (c,b,a) -> perm = (2, 1, 0)
    """
    d0 = solve_gap_T0_single(base_model, gr, c_cot, eps)
    gN = gr * GAMMA_NC_OVER_TC0
    nr, _, kx, ky, kz = siv_sctma_eval(base_model, 0.0, gN, d0, c_cot, eps, alpha_v=0.0)
    ks = (kx, ky, kz)
    return nr, ks[perm[0]], ks[perm[1]], ks[perm[2]]

def eval_pm_d2h_2band(base_model, rrr, c_cot=0.0, eps=1.0, perm=(0, 1, 2), w2=0.40, alpha_gap=0.20):
    gr = (300.0 / rrr) / RHO_0C_AG
    n1, ka1, kb1, kc1 = eval_pm_d2h(base_model, gr, c_cot, eps, perm)
    n2, ka2, kb2, kc2 = eval_pm_d2h(base_model, gr / alpha_gap, c_cot, eps, perm)
    w1 = 1.0 - w2
    return w1 * n1 + w2 * n2, w1 * ka1 + w2 * ka2, w1 * kb1 + w2 * kb2, w1 * kc1 + w2 * kc2

def gap_f2_Au(ca, cb, cc, TH, PH, W):
    """
    Normalized |d_{A_u}|^2 = (c_a k_a)^2 + (c_b k_b)^2 + (c_c k_c)^2 on canonical
    polar grid aligned with the b-axis: (x, y, z) = (k_c, k_a, k_b).
    At c_b = 0 this reduces identically to |d_{B2u_pt}|^2 = c_c^2 k_c^2 + c_a^2 k_a^2.
    """
    if TH is TH_H:
        raw = (cc * cc) * VX2_H + (ca * ca) * VY2_H + (cb * cb) * VZ2_H
    elif TH is TH_S:
        raw = (cc * cc) * VX2_S + (ca * ca) * VY2_S + (cb * cb) * VZ2_S
    else:
        st, ct = np.sin(TH), np.cos(TH)
        cp, sp = np.cos(PH), np.sin(PH)
        raw = (cc * st * cp) ** 2 + (ca * st * sp) ** 2 + (cb * ct) ** 2
    return raw / np.sum(W * raw)

def inv_phi_avg_Au_ax(eta):
    """Exact closed-form <|varphi|^-1> for axisymmetric A_u(1, eta, 1)."""
    if eta >= 1.0 - 1e-12:
        return 1.0
    if eta <= 1e-12:
        return float(np.pi / np.sqrt(6.0))
    s = np.sqrt(1.0 - eta * eta)
    return float(np.sqrt((2.0 + eta * eta) / 3.0) * np.arcsin(s) / s)

_AU_GAP_CACHE = {}
def solve_gap_Au(ca, cb, cc, gr, c_cot=0.0):
    key = (round(ca, 6), round(cb, 6), round(cc, 6), round(gr, 6), round(c_cot, 4))
    if key in _AU_GAP_CACHE:
        return _AU_GAP_CACHE[key]
    if gr >= 1.0:
        _AU_GAP_CACHE[key] = 0.0
        return 0.0
    f2 = gap_f2_Au(ca, cb, cc, TH_H, PH_H, W_H)
    mask = f2 > 1e-30
    avg_f2_lnf2 = np.sum(W_H[mask] * f2[mask] * np.log(f2[mask]))
    d00 = np.pi * np.exp(-0.5 * avg_f2_lnf2 - EULER_GAMMA)
    if gr <= 1e-10:
        _AU_GAP_CACHE[key] = d00
        return d00
    f2_c, W_c = _collapse_phi_if_axisym(f2, W_H)
    Wf2_c = W_c * f2_c
    gN = gr * GAMMA_NC_OVER_TC0
    scale = max(d00, 1.0)
    om = scale * _GL32_T / (1.0 - _GL32_T)
    wj = _GL32_WT * scale / (1.0 - _GL32_T) ** 2
    ref_vals = (1.0 / np.sqrt(om[:, None] * om[:, None] + (d00 * d00) * f2_c[None, :])) @ Wf2_c
    tw_cache = [None]

    def gap_eq(d):
        d2_f2 = (d * d) * f2_c
        tw = _solve_tilde_w_vec(om, d, f2_c, W_c, gN, c_cot, tw_cache[0])
        tw_cache[0] = tw
        vals = (1.0 / np.sqrt(tw[:, None] * tw[:, None] + d2_f2[None, :])) @ Wf2_c
        return float(np.dot(wj, vals - ref_vals))

    sol = 0.0 if gap_eq(1e-7) <= 0.0 else optimize.brentq(gap_eq, 1e-7, d00 * 1.001, xtol=1e-6, rtol=1e-5)
    _AU_GAP_CACHE[key] = sol
    return sol

def eval_Au_1band(ca, cb, cc, gr, c_cot=0.0):
    d0 = solve_gap_Au(ca, cb, cc, gr, c_cot)
    if d0 <= 1e-8:
        return 1.0, 1.0, 1.0, 1.0
    f2 = gap_f2_Au(ca, cb, cc, TH_H, PH_H, W_H)
    gN = gr * GAMMA_NC_OVER_TC0
    gam = solve_tilde_w(0.0, d0, f2, W_H, gN, c_cot)
    if gam <= 1e-14:
        return 0.0, 0.0, 0.0, 0.0
    st, ct = np.sin(TH_H), np.cos(TH_H)
    vc2, va2, vb2 = (st * np.cos(PH_H)) ** 2, (st * np.sin(PH_H)) ** 2, ct ** 2
    nr = np.sum(W_H * gam / np.sqrt(gam**2 + d0**2 * f2))
    den = (gam**2 + d0**2 * f2) ** 1.5
    ka = gN * np.sum(W_H * (3.0 * va2) * gam**2 / den)
    kb = gN * np.sum(W_H * (3.0 * vb2) * gam**2 / den)
    kc = gN * np.sum(W_H * (3.0 * vc2) * gam**2 / den)
    return nr, ka, kb, kc

def eval_Au_2band(ca, cb, cc, rrr, c_cot=0.0, w2=0.40, alpha_gap=0.20):
    gr = (300.0 / rrr) / RHO_0C_AG
    n1, ka1, kb1, kc1 = eval_Au_1band(ca, cb, cc, gr, c_cot)
    n2, ka2, kb2, kc2 = eval_Au_1band(ca, cb, cc, gr / alpha_gap, c_cot)
    w1 = 1.0 - w2
    return w1 * n1 + w2 * n2, w1 * ka1 + w2 * ka2, w1 * kb1 + w2 * kb2, w1 * kc1 + w2 * kc2

def compute_dos_spectrum(model, b_field, gr, c_cot=0.0, eps=1.0, E_grid=None):
    d00, _, c_dop = clean_bcs_params(model, eps)
    d1 = solve_gap_T0_single(model, gr, c_cot, eps)
    b_imp = min(0.999, b_field * (d00 / max(d1, 1e-9)) ** 2) if b_field > 0.0 else 0.0
    d0 = d1 * np.sqrt(max(1.0 - b_imp, 0.0))
    gamma_N = gr * GAMMA_NC_OVER_TC0
    f2_s = gap_f2(model, TH_S, PH_S, W_S, eps)

    if b_imp > 1e-12:
        x_xi = np.sqrt(0.5 * b_imp)
        E_D0 = c_dop * np.sqrt(b_imp) * d1
        delta_r2 = (d0**2) * (X_R**2 / (X_R**2 + x_xi**2))
        vs_r = E_D0 * ((1.0 - X_R**2) * X_R / (X_R**2 + x_xi**2))
        # Exact mirror symmetry PH_S -> pi - PH_S leaves sin(PH_S) and f2_s invariant (24 -> 12)
        f2_sub = f2_s[:, _PH_S_SIN_FOLD]
        W_sub = 2.0 * W_S[:, _PH_S_SIN_FOLD]
        st_sp_sub = KY_S[:, _PH_S_SIN_FOLD]
        ed_grid = (vs_r[:, None, None] * st_sp_sub[None, :, :]).ravel()
        d2_grid = (delta_r2[:, None, None] * f2_sub[None, :, :]).ravel()
        W_tot = (W_R[:, None, None] * W_sub[None, :, :]).ravel()
    else:
        f2_c, W_c = _collapse_phi_if_axisym(f2_s, W_S)
        ed_grid = np.zeros_like(f2_c)
        d2_grid = (d0**2) * f2_c
        W_tot = W_c

    N = d2_grid.size
    bufY = np.empty(N)
    bufY2 = np.empty(N)
    bufA = np.empty(N)
    bufR = np.empty(N)
    buf1 = np.empty(N)
    buf2 = np.empty(N)
    bufU = np.empty(N)
    bufV = np.empty(N)

    def avg_gR(te, bufY=bufY, bufY2=bufY2, bufA=bufA, bufR=bufR, buf1=buf1, buf2=buf2, bufU=bufU, bufV=bufV):
        g = te.imag
        g2 = g * g
        np.subtract(ed_grid, te.real, out=bufY)
        np.multiply(bufY, bufY, out=bufY2)
        np.subtract(d2_grid, bufY2, out=bufA)
        bufA += g2
        np.multiply(bufA, bufA, out=bufR)
        np.multiply(bufY2, 4.0 * g2, out=buf1)
        bufR += buf1
        np.sqrt(bufR, out=bufR)
        np.abs(bufA, out=buf1)
        buf1 += bufR
        buf1 *= 0.5
        np.sqrt(buf1, out=buf2)
        np.copyto(bufU, buf2)
        np.multiply(bufY, g, out=bufV)
        bufV /= buf2
        neg = bufA < 0.0
        if np.any(neg):
            qn = buf2[neg]
            yn = bufY[neg]
            bufV[neg] = np.copysign(qn, yn)
            bufU[neg] = (g * np.abs(yn)) / qn
        np.divide(W_tot, bufR, out=buf1)
        np.multiply(buf1, bufY, out=buf2)
        re_val = g * float(np.dot(buf1, bufU)) + float(np.dot(buf2, bufV))
        im_val = float(np.dot(buf2, bufU)) - g * float(np.dot(buf1, bufV))
        return complex(re_val, im_val)

    c2 = c_cot * c_cot
    pref = gamma_N * (1.0 + c2)
    tol = 1e-9 * max(d0, 0.1)
    max_step = 2.0 * max(d0, gamma_N, 1.0)
    im_floor = 1e-12 * max(d0, 0.1)

    dos = []
    te_prev = 1j * max(0.1 * d0, gamma_N, 1e-3)
    te_prev2 = None
    for idx, E_rel in enumerate(E_grid):
        E = float(E_rel) * d0
        if idx >= 2 and te_prev2 is not None:
            te0 = 2.0 * te_prev - te_prev2
            if te0.imag < 1e-4 * d0:
                te0 = complex(E, max(te_prev.imag, 1e-4 * d0))
        else:
            te0 = complex(E, max(te_prev.imag, 1e-4 * d0))

        g0 = avg_gR(te0)
        fp0 = E + 1j * pref * g0 / (c2 + g0 * g0)
        f0 = te0 - fp0
        if abs(f0) < tol:
            te_sol, g_sol = fp0, g0
        else:
            te1 = fp0 if fp0.imag > im_floor else 0.5 * te0 + 0.5 * fp0
            g1 = avg_gR(te1)
            fp1 = E + 1j * pref * g1 / (c2 + g1 * g1)
            f1 = te1 - fp1
            te_sol, g_sol = te1, g1
            if abs(f1) >= tol:
                t_a, f_a = te0, f0
                t_b, f_b, fp_b = te1, f1, fp1
                for _ in range(120):
                    df = f_b - f_a
                    if abs(df) > 1e-18:
                        t_c = t_b - f_b * (t_b - t_a) / df
                    else:
                        t_c = 0.5 * t_b + 0.5 * fp_b
                    if (
                        not np.isfinite(t_c.real)
                        or not np.isfinite(t_c.imag)
                        or t_c.imag <= im_floor
                        or abs(t_c - t_b) > max_step
                    ):
                        t_c = 0.5 * t_b + 0.5 * fp_b
                        if t_c.imag <= im_floor:
                            t_c = complex(t_c.real, max(0.5 * t_b.imag, im_floor))
                    g_c = avg_gR(t_c)
                    fp_c = E + 1j * pref * g_c / (c2 + g_c * g_c)
                    f_c = t_c - fp_c
                    te_sol, g_sol = t_c, g_c
                    if abs(f_c) < tol:
                        break
                    t_a, f_a = t_b, f_b
                    t_b, f_b, fp_b = t_c, f_c, fp_c
        te_prev2 = te_prev
        te_prev = te_sol
        dos.append(g_sol.real)
    return np.array(dos), d0

def _make_cplx_nres_eval(W_base, d2_base, ed_list):
    """Bit-exact in-place complex128 evaluator for <Re(z / sqrt(z^2 + d^2))> with z = g + i*ed."""
    N = d2_base.size
    zbuf = np.empty(N, dtype=np.complex128)
    wbuf = np.empty(N, dtype=np.complex128)
    inv_n = 1.0 / len(ed_list)

    def eval_n_res(g, zbuf=zbuf, wbuf=wbuf):
        n_acc = 0.0
        for ed in ed_list:
            zbuf.real = g
            zbuf.imag = ed
            np.multiply(zbuf, zbuf, out=wbuf)
            wbuf.real += d2_base
            np.sqrt(wbuf, out=wbuf)
            np.divide(zbuf, wbuf, out=wbuf)
            n_acc += float(np.dot(W_base, wbuf.real))
        return n_acc * inv_n

    return eval_n_res

_ROT_DOS_CACHE = {}
def dos_rotated_field(model, b_field, gr, theta_H, phi_H=0.0, c_cot=0.0, eps=1.0):
    """3D Abrikosov-cell + SCTMA zero-T residual DOS n_res(theta_H, phi_H) for arbitrary field angle."""
    key = (model, round(float(b_field), 8), round(float(gr), 8), round(float(theta_H), 8),
           round(float(phi_H), 8), round(float(c_cot), 6), round(float(eps), 6))
    if key in _ROT_DOS_CACHE:
        return _ROT_DOS_CACHE[key]
    d00, _, _ = clean_bcs_params(model, eps)
    d1 = solve_gap_T0_single(model, gr, c_cot, eps)
    if d1 <= 1e-8 or b_field >= 1.0:
        _ROT_DOS_CACHE[key] = 1.0
        return 1.0
    b_imp = min(0.999, b_field * (d00 / max(d1, 1e-9)) ** 2)
    d0 = d1 * np.sqrt(max(1.0 - b_imp, 0.0))
    gN = gr * GAMMA_NC_OVER_TC0

    sh, ch = np.sin(theta_H), np.cos(theta_H)
    cp, sp = np.cos(phi_H), np.sin(phi_H)
    h_hat = np.array([sh * cp, sh * sp, ch])
    e1 = np.array([ch * cp, ch * sp, -sh])
    e2 = np.array([-sp, cp, 0.0])

    # Clean orbital c_dop(h_hat) generalizing Kusunose-Kimoto Eq. (209)
    f2_h = gap_f2(model, TH_H, PH_H, W_H, eps)
    kp2_h = np.maximum(1.0 - (KX_H * h_hat[0] + KY_H * h_hat[1] + KZ_H * h_hat[2]) ** 2, 1e-30)
    mask = f2_h > 1e-30
    avg_f2_lnf2 = np.sum(W_H[mask] * f2_h[mask] * np.log(f2_h[mask]))
    avg_f2_lnkp2 = np.sum(W_H * f2_h * np.log(kp2_h))
    c_dop_h = (1.0 / np.sqrt(2.0)) * np.exp(0.5 * avg_f2_lnf2 - 0.5 * avg_f2_lnkp2 + 0.5 * EULER_GAMMA)

    ke1 = KX_S * e1[0] + KY_S * e1[1] + KZ_S * e1[2]
    ke2 = KX_S * e2[0] + KY_S * e2[1] + KZ_S * e2[2]

    f2_s = gap_f2(model, TH_S, PH_S, W_S, eps)
    x_xi = np.sqrt(0.5 * b_imp)
    E_D0 = c_dop_h * np.sqrt(b_imp) * d1
    delta_r2 = (d0**2) * (X_R**2 / (X_R**2 + x_xi**2))
    vs_r = E_D0 * ((1.0 - X_R**2) * X_R / (X_R**2 + x_xi**2))

    is_axisym_f2 = (eps == 1.0) or (model in ('BW_full', 'A_iso', 'B_polar'))
    th_zero = abs(theta_H) < 1e-14
    th_halfpi = abs(theta_H - 0.5 * np.pi) < 1e-14
    ph_zero = abs(phi_H) < 1e-14
    ph_halfpi = abs(phi_H - 0.5 * np.pi) < 1e-14

    if th_zero and ph_zero and is_axisym_f2:
        # All 8 alphas share identical cos^2(PH_S - al) multiset + pi-periodicity (16x exact)
        alphas = np.array([0.5 * np.pi / 8.0])
        ph_idx, w_mult = _PH_S_H1, 2.0
    elif th_zero:
        alphas = (np.arange(4) + 0.5) * (np.pi / 8.0) if ph_zero else (np.arange(8) + 0.5) * (np.pi / 8.0)
        ph_idx, w_mult = _PH_S_H1, 2.0
    elif th_halfpi:
        # Preserve exact 8-alpha / 24-phi summation order at theta_H = pi/2 (bit-exact ULP sign of zero)
        alphas = (np.arange(8) + 0.5) * (np.pi / 8.0)
        ph_idx, w_mult = slice(None), 1.0
    elif ph_zero or ph_halfpi:
        # Exact mirror / inversion symmetry al <-> pi-al (2x exact)
        alphas = (np.arange(4) + 0.5) * (np.pi / 8.0)
        ph_idx, w_mult = slice(None), 1.0
    else:
        alphas = (np.arange(8) + 0.5) * (np.pi / 8.0)
        ph_idx, w_mult = slice(None), 1.0

    f2_sub = f2_s[:, ph_idx]
    W_sub = w_mult * W_S[:, ph_idx]
    ke1_sub = ke1[:, ph_idx]
    ke2_sub = ke2[:, ph_idx]

    d2_base = (delta_r2[:, None, None] * f2_sub[None, :, :]).ravel()
    W_base = (W_R[:, None, None] * W_sub[None, :, :]).ravel()
    ed_list = [(vs_r[:, None, None] * (ke1_sub * np.cos(al) + ke2_sub * np.sin(al))[None, :, :]).ravel() for al in alphas]

    eval_n_res = _make_cplx_nres_eval(W_base, d2_base, ed_list) if th_halfpi else _make_real_nres_eval(W_base, d2_base, ed_list)[0]

    if gN <= 1e-14:
        res = eval_n_res(2e-4 * d1)
        _ROT_DOS_CACHE[key] = res
        return res

    lo = 1e-7 * d1
    hi = max(gN * (1.0 + c_cot**2) / max(c_cot**2, 1e-2), 5.0 * max(d1, gN))
    if th_halfpi:
        # Exact Brent path with endpoint/final memoization (preserves bit-exact ULP symmetry at theta_H=pi/2)
        c2 = c_cot * c_cot
        pref = gN * (1.0 + c2)
        nr_memo = {}

        def resid(g):
            nr = nr_memo.get(g)
            if nr is None:
                nr = eval_n_res(g)
                nr_memo[g] = nr
            return g - pref * nr / (c2 + nr * nr + 1e-30)

        while resid(hi) < 0.0:
            hi *= 2.0
        gam_sol = lo if resid(lo) >= 0.0 else optimize.brentq(resid, lo, hi, xtol=1e-8, rtol=1e-6)
        res = nr_memo.get(gam_sol)
        if res is None:
            res = eval_n_res(gam_sol)
    else:
        _, res = _brentq_siv(eval_n_res, lo, hi, gN, c_cot, xtol=1e-8, rtol=1e-6)
    _ROT_DOS_CACHE[key] = res
    return res

# ===========================================================================
# SECTION 0: Dipolar Internal Fields & Analytical SCTMA / BPT / BCS Benchmarks
# ===========================================================================
print("=" * 78)
print("SECTION 0: DIPOLAR INTERNAL FIELDS & ANALYTICAL SCTMA / BPT / BCS BENCHMARKS")
print("=" * 78)

dip_cases = [
    ("UGe2 (P=0, FM2)",       1.48, 249.8 / 4.0, 0.28),
    ("UGe2 (1.15 GPa, FM2)",  1.35, 249.8 / 4.0, 0.25),
    ("UGe2 (1.22 GPa, Px)",   1.00, 249.8 / 4.0, 0.19),
    ("UGe2 (1.30 GPa, FM1)",  0.90, 249.8 / 4.0, 0.17),
    ("URhGe (P=0, FM)",       0.40, 224.4 / 4.0, 0.08),
    ("UCoGe (P=0, 0.05 muB)", 0.05, 208.1 / 4.0, 0.01),
]
for name, m_ub, v_u_A3, b_ref in dip_cases:
    b_calc = MU0 * (m_ub * MU_B) / (v_u_A3 * 1e-30)
    print(f"  {name:24s}: M0={m_ub:4.2f} muB, V_U={v_u_A3:5.2f} A^3 -> B_int={b_calc:.3f} T (lit: {b_ref:.2f} T)")
    assert abs(b_calc - b_ref) < 0.015

print(f"\n  AG critical alpha_cr = Gamma_Nc/(pi Tc0) = {ALPHA_AG_CRIT:.5f} (Graf 9509046: ~0.28)")
assert abs(ALPHA_AG_CRIT - 0.28073) < 1e-4

for m, e, d0_ref in [
    ('BW_full', 1.0, 1.7639),
    ('A_iso', 1.0, 1.6569),
    ('A_aniso', 0.2, 1.4648),
    ('A_hybrid_ns', 1.0, 1.5428),
    ('B_polar', 1.0, 1.4213),
]:
    d00, dmax, cdop = clean_bcs_params(m, e)
    print(f"  {m:12s} (eps={e:.1f}): Delta_00/Tc0={d00:.4f}, Delta_max/Tc0={dmax:.4f}, c_dop={cdop:.4f}")
    assert abs(d00 - d0_ref) < 0.005

inv_pt1 = exact_inv_phi_avg('A_iso', 1.0)
print(f"  Point-node <|phi|^-1> (eps=1.0): {inv_pt1:.6f} (exact pi/sqrt(6) = {np.pi/np.sqrt(6):.6f})")
assert abs(inv_pt1 - np.pi / np.sqrt(6.0)) < 1e-8

# Benchmark Graf Table I universal polar limit
gr_bench = 0.002
gN_bench = gr_bench * GAMMA_NC_OVER_TC0
d_bp = solve_gap_T0_single('B_polar', gr_bench, 0.0, 1.0)
dmax_bp = d_bp * np.sqrt(3.0)
_, _, kx_bp, ky_bp, _ = siv_sctma_eval('B_polar', 0.0, gN_bench, d_bp, 0.0, 1.0, alpha_v=0.0)
graf_univ_bp = 1.5 * gN_bench / dmax_bp
print(f"\n  Graf Table I B_polar universal check (gr={gr_bench}):")
print(f"    numerical k_ab/k_N = {kx_bp:.6f}, analytic 3*Gamma_N/(2*Delta_max) = {graf_univ_bp:.6f}, rel_err = {abs(kx_bp/graf_univ_bp - 1):.4f}")
assert abs(kx_bp / graf_univ_bp - 1.0) < 0.02
assert abs(kx_bp - ky_bp) < 1e-14

# Verify BPT transport reduces to Graf Eq. (43) as b -> 0
d_hyb_b = solve_gap_T0_single('A_hybrid_ns', 0.0444, 0.0, 1.0)
gN_b = 0.0444 * GAMMA_NC_OVER_TC0
_, _, kx_g, _, kz_g = siv_sctma_eval('A_hybrid_ns', 0.0, gN_b, d_hyb_b, 0.0, 1.0, alpha_v=0.0)
_, _, kx_bpt0, _, kz_bpt0 = bpt_transport_eval('A_hybrid_ns', 1e-7, gN_b, d_hyb_b, 0.0, 1.0)
print(f"  BPT b->0 reduction to Graf Eq.(43) (A_hyb, gr=0.0444): Graf=({kx_g:.5f},{kz_g:.5f}), BPT(1e-7)=({kx_bpt0:.5f},{kz_bpt0:.5f})")
assert abs(kx_bpt0 / kx_g - 1.0) < 1e-3 and abs(kz_bpt0 / kz_g - 1.0) < 1e-3

# Verify rotational invariance with SIVs (b > 0) for axisymmetric models
for m in ['BW_full', 'A_iso', 'A_hybrid_ns', 'B_polar']:
    d1 = solve_gap_T0_single(m, 0.05, 0.0, 1.0)
    _, _, kx, ky, _ = siv_sctma_eval(m, 0.10, 0.05 * GAMMA_NC_OVER_TC0, d1, 0.0, 1.0, alpha_v=1.0)
    assert abs(kx - ky) < 1e-14
print("  Rotational invariance (kx == ky to <1e-14 at b=0.10) verified for all axisymmetric states.")

# ===========================================================================
# SECTION 1: C_2z Volovik-Suppression Theorem & Clean SIV Residual DOS
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 1: C_2z VOLOVIK-SUPPRESSION THEOREM (CLEAN SIV DOS, B_int || M_0)")
print("=" * 78)
print("  b=B/Hc2  BW_full  A_iso   A_an(.2) A_an(0)  A_hyb(1) A_hyb(.1) B_polar | BPT(BW) BPT(A_iso)")
for b in [0.004, 0.017, 0.050, 0.091, 0.128, 0.200]:
    vals = {}
    for key, m, e in [
        ('BW', 'BW_full', 1.0), ('A_iso', 'A_iso', 1.0),
        ('A_an2', 'A_aniso', 0.2), ('A_an0', 'A_aniso', 0.0),
        ('A_hyb1', 'A_hybrid_ns', 1.0), ('A_hyb01', 'A_hybrid_ns', 0.1),
        ('B_pol', 'B_polar', 1.0),
    ]:
        d00, _, _ = clean_bcs_params(m, e)
        nr, _, _, _, _ = siv_sctma_eval(m, b, 0.0, d00, 0.0, e, alpha_v=0.0)
        vals[key] = nr
    bpt_bw = bpt_clean_dos('BW_full', b, 1.0)
    bpt_ai = bpt_clean_dos('A_iso', b, 1.0)
    print(f"  {b:6.3f}   {vals['BW']:6.3f}  {vals['A_iso']:6.3f}   {vals['A_an2']:6.3f}  {vals['A_an0']:6.3f}   {vals['A_hyb1']:6.3f}    {vals['A_hyb01']:6.3f}   {vals['B_pol']:6.3f}  |  {bpt_bw:6.3f}   {bpt_ai:6.3f}")
    assert vals['A_iso'] < vals['BW']
    assert vals['B_pol'] > 4.5 * vals['A_iso']
    if b <= 0.10:
        assert bpt_bw > 2.5 * vals['BW'] and bpt_ai > 3.5 * vals['A_iso']

# ===========================================================================
# SECTION 2: UGe2 (Symmorphic Cmm'm') — FM2 vs Px vs FM1, NQR & alpha_v Robustness
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 2: UGe2 (SYMMORPHIC Cmm'm', EASY AXIS a) — FM2 / Px / FM1")
print("=" * 78)

px_mix = 0.20 * 0.65 + 0.80 * 0.30
print(f"  Kotegawa Px phase-mixture check: 0.20*0.65 + 0.80*0.30 = {px_mix:.3f} (measured: 0.37)")
assert abs(px_mix - 0.37) < 1e-9

uge2_regimes = [
    ("FM2 1.15 GPa (Kotegawa, Tsc=0.35K, exp=0.65)", 0.486, 0.24),
    ("Px  1.20-1.22 GPa (Kot=0.37 / Tat=0.70, l/xi=11)", 0.090, 0.12),
    ("FM1 1.30 GPa (Kotegawa, Tsc=0.55K, exp=0.30)", 0.100, 0.12),
]
for Nd in [0.0, 1.0 / 3.0, 0.5]:
    print(f"\n  [UGe2 Residual DOS, Nd={Nd:.2f}]")
    for label, b0, gr in uge2_regimes:
        b_eff = (1.0 - Nd) * b0
        gN = gr * GAMMA_NC_OVER_TC0
        print(f"    {label} (b_eff={b_eff:.3f}, gr={gr:.2f}):")
        for c_cot, cname in [(0.0, "Unitary"), (1.5, "Interm "), (5.0, "Born   ")]:
            vals = {}
            for key, m, e in [('A_iso', 'A_iso', 1.0), ('A_an2', 'A_aniso', 0.2), ('B_pol', 'B_polar', 1.0)]:
                d00, _, _ = clean_bcs_params(m, e)
                d1 = solve_gap_T0_single(m, gr, c_cot, e)
                b_imp = min(1.0, b_eff * (d00 / max(d1, 1e-9)) ** 2)
                nr, _, _, _, _ = siv_sctma_eval(m, b_imp, gN, d1, c_cot, e, alpha_v=0.0)
                vals[key] = nr
            print(f"      {cname}: A_iso={vals['A_iso']:.3f}, A_aniso(0.2)={vals['A_an2']:.3f}, B_polar={vals['B_pol']:.3f}")
            if "1.22" in label:
                assert vals['B_pol'] < 0.50
            if "1.30" in label and c_cot >= 5.0:
                assert vals['A_iso'] < 0.08

print("\n  [UGe2 FM1 (1.30 GPa, b=0.10, gr=0.12) NQR 1/T1(T) effective exponent p_eff over 0.25-0.60 Tsc]")
E_g = np.linspace(0.0, 5.0, 160)
Tc_eff_uge2 = 0.83
T_list = [0.15, 0.25, 0.40, 0.60]
for c_cot, cname in [(0.0, "Unitary c=0"), (2.0, "Interm c=2")]:
    for m, e in [('A_iso', 1.0), ('A_aniso', 0.2), ('B_polar', 1.0)]:
        dos, d0 = compute_dos_spectrum(m, 0.10, 0.12, c_cot, e, E_g)
        rates = []
        for t_red in T_list:
            T = t_red * Tc_eff_uge2
            d_sc = np.tanh(1.74 * np.sqrt(max(1.0 / t_red - 1.0, 0.0)))
            E_abs = E_g * d0 * d_sc
            x = E_abs / (2.0 * T)
            kern = np.where(x < 50.0, 0.5 / (T * np.cosh(x) ** 2), 0.0)
            val = np.trapezoid(kern * dos**2, E_abs) + (1.0 - np.tanh(E_abs[-1] / (2.0 * T)))
            rates.append(val)
        p_eff = 1.0 + np.log(rates[3] / rates[1]) / np.log(T_list[3] / T_list[1])
        print(f"    {cname:11s} {m:8s} (N0={dos[0]:.3f}): 1/T1T(0.15..0.60Tc)={rates[0]:.3f},{rates[1]:.3f},{rates[2]:.3f},{rates[3]:.3f} | p_eff={p_eff:.2f}")
        if c_cot == 0.0 and m == 'A_iso':
            assert 2.2 < p_eff < 2.8

print("\n  [UGe2 FM1 (1.30 GPa, b0=0.10, gr=0.12) Vortex-Scattering Sensitivity of r_a = (ka/kN)/(kb/kN)]")
for c_cot in [0.0, 5.0]:
    print(f"    c = {c_cot:.1f} (Nd=0):")
    for av in [0.0, 0.25, 0.5, 1.0, 2.0, 'BPT']:
        ras = {}
        for key, m, e in [('A_iso', 'A_iso', 1.0), ('A_an2', 'A_aniso', 0.2), ('B_pol', 'B_polar', 1.0)]:
            d00, _, _ = clean_bcs_params(m, e)
            d1 = solve_gap_T0_single(m, 0.12, c_cot, e)
            b_imp = min(1.0, 0.10 * (d00 / max(d1, 1e-9)) ** 2)
            gN = 0.12 * GAMMA_NC_OVER_TC0
            if av == 'BPT':
                _, _, kx, ky, kz = bpt_transport_eval(m, b_imp, gN, d1, c_cot, e)
            else:
                _, _, kx, ky, kz = siv_sctma_eval(m, b_imp, gN, d1, c_cot, e, alpha_v=av)
            ras[key] = (kz / kx, ky / kx)
        lbl = f"alpha_v={av:4.2f}" if av != 'BPT' else "Exact BPT   "
        sep = ras['A_iso'][0] / ras['B_pol'][0]
        print(f"      {lbl}: A_iso r_a={ras['A_iso'][0]:5.3f}, A_an(.2) r_a={ras['A_an2'][0]:5.3f} (r_cb={ras['A_an2'][1]:5.3f}), B_pol r_a={ras['B_pol'][0]:5.3f} | Sep={sep:5.1f}x")
        assert sep > 6.5

# ===========================================================================
# SECTION 3: URhGe (Nonsymmorphic Pn'm'a, P=0) — DOS Bounds & alpha_v Sensitivity
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 3: URhGe (NONSYMMORPHIC Pn'm'a, P=0, EASY AXIS c) — DOS & alpha_v SWEEP")
print("=" * 78)

gr_urhge = 2.5 / RHO_0C_AG  # 0.0556
gN_urhge = gr_urhge * GAMMA_NC_OVER_TC0
for b_label, b0 in [("orbital Hc2=0.91T (b0=0.091)", 0.091), ("raw Hc2=0.65T (b0=0.128)", 0.128)]:
    for Nd in [0.0, 1.0 / 3.0]:
        b_eff = (1.0 - Nd) * b0
        print(f"\n  [URhGe {b_label}, Nd={Nd:.2f}, b_eff={b_eff:.3f}, gr={gr_urhge:.3f}]")
        for c_cot, cname in [(0.0, "Unitary"), (1.5, "Interm "), (5.0, "Born   ")]:
            vals = {}
            for key, m, e in [
                ('A_iso', 'A_iso', 1.0), ('A_an05', 'A_aniso', 0.05),
                ('A_hyb1', 'A_hybrid_ns', 1.0), ('A_hyb01', 'A_hybrid_ns', 0.1),
                ('B_pol', 'B_polar', 1.0),
            ]:
                d00, _, _ = clean_bcs_params(m, e)
                d1 = solve_gap_T0_single(m, gr_urhge, c_cot, e)
                b_imp = min(1.0, b_eff * (d00 / max(d1, 1e-9)) ** 2)
                nr, _, _, _, _ = siv_sctma_eval(m, b_imp, gN_urhge, d1, c_cot, e, alpha_v=0.0)
                vals[key] = nr
            print(f"    {cname}: A_iso={vals['A_iso']:.3f}, A_an(.05)={vals['A_an05']:.3f}, A_hyb(1)={vals['A_hyb1']:.3f}, A_hyb(.1)={vals['A_hyb01']:.3f}, B_pol={vals['B_pol']:.3f}")
            assert vals['A_iso'] < 0.25 and vals['A_an05'] < 0.36 and vals['A_hyb1'] < 0.34 and vals['B_pol'] < 0.45

print("\n  [URhGe (b0=0.091, Nd=0, c=0) Vortex-Scattering Sensitivity at RRR=120 and RRR=1000]")
for rrr in [120, 1000]:
    gr = (300.0 / rrr) / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    print(f"    RRR = {rrr} (gr = {gr:.4f}):")
    for av in [0.0, 0.25, 0.5, 1.0, 2.0, 'BPT']:
        out = {}
        for key, m, e in [
            ('A_hyb1', 'A_hybrid_ns', 1.0), ('A_hyb01', 'A_hybrid_ns', 0.1),
            ('A_an01', 'A_aniso', 0.1), ('B_pol', 'B_polar', 1.0),
        ]:
            d00, _, _ = clean_bcs_params(m, e)
            d1 = solve_gap_T0_single(m, gr, 0.0, e)
            b_imp = min(1.0, 0.091 * (d00 / max(d1, 1e-9)) ** 2)
            if av == 'BPT':
                _, _, kx, ky, kz = bpt_transport_eval(m, b_imp, gN, d1, 0.0, e)
            else:
                _, _, kx, ky, kz = siv_sctma_eval(m, b_imp, gN, d1, 0.0, e, alpha_v=av)
            out[key] = (kx, ky, kz)
        ra_h1 = out['A_hyb1'][2] / out['A_hyb1'][0]
        ra_B = out['B_pol'][2] / out['B_pol'][0]
        ra_h01, rba_h01 = out['A_hyb01'][2] / out['A_hyb01'][0], out['A_hyb01'][1] / out['A_hyb01'][0]
        rba_an01 = out['A_an01'][1] / out['A_an01'][0]
        lbl = f"alpha_v={av:4.2f}" if av != 'BPT' else "Exact BPT   "
        print(f"      {lbl}: A_hyb(1) ra={ra_h1:.3f} vs B_pol ra={ra_B:.3f} (ratio={ra_h1/ra_B:.2f}) | A_hyb(.1) ra={ra_h01:.3f}, r_ba={rba_h01:.2f} | A_an(.1) r_ba={rba_an01:.2f}")
        assert abs(out['B_pol'][1] / out['B_pol'][0] - 1.0) < 1e-12
        if rrr == 120:
            assert rba_h01 > 1.85 and rba_an01 > 4.5
        if rrr == 1000 and av == 0.0:
            # Reviewer benchmark: setting Gamma_v=0 yields 0.054 vs 0.133 (2.46x separation)
            assert abs(ra_h1 - 0.054) < 0.002 and abs(ra_B - 0.133) < 0.002
        if rrr == 1000 and av == 1.0:
            assert abs(ra_h1 - 0.152) < 0.002 and abs(ra_B - 0.155) < 0.002

# ===========================================================================
# SECTION 4: UCoGe — Taupin 5-Crystal Audit, Cp, FM alpha_v Sweep, & Full PM D2h
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 4: UCoGe — TAUPIN 5-CRYSTAL AUDIT, FM alpha_v SWEEP & FULL PM D2h")
print("=" * 78)

taupin_samples = [
    ("S^c_16 ", "c",   16, 25.5, 0.046, 0.48, 0.02),
    ("S^c_47*", "c30", 47,  7.5, 0.130, 0.40, 0.02),
    ("S^a_65 ", "a",   65,  5.1, 0.150, 0.31, 0.03),
    ("S^c_110", "c",  110,  3.2, 0.190, 0.25, 0.03),
    ("S^b_150", "b",  150,  1.8, 0.160, 0.12, 0.03),
]

print("\n  [4A] Single-Band SIV+SCTMA (Unitary c=0, b=0.017, alpha_v=1.0) Failure on Taupin Dataset:")
print("    Sample   ax   G/Gc   Exp_r  |  A_iso   A_an(.2) A_hyb(1) B_polar")
for name, ax, rrr, rho0, k0e, rexp, rerr in taupin_samples:
    gr = rho0 / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    vals = []
    for m, e in [('A_iso', 1.0), ('A_aniso', 0.2), ('A_hybrid_ns', 1.0), ('B_polar', 1.0)]:
        d00, _, _ = clean_bcs_params(m, e)
        d1 = solve_gap_T0_single(m, gr, 0.0, e)
        b_imp = min(1.0, 0.017 * (d00 / max(d1, 1e-9)) ** 2)
        _, _, kx, ky, kz = siv_sctma_eval(m, b_imp, gN, d1, 0.0, e, alpha_v=1.0)
        kv = kz if ax == 'c' else (0.75 * kz + 0.25 * ky if ax == 'c30' else (kx if ax == 'a' else ky))
        vals.append(kv)
    print(f"    {name} {ax:3s} {gr:5.3f}  {rexp:5.2f}  |  " + "   ".join(f"{v:6.3f}" for v in vals))
    if name.strip() == "S^c_110":
        assert max(vals) < 0.04
    if name.strip() == "S^c_47*":
        assert max(vals) < 0.09

print("\n  [4B] Complete 5-Crystal Taupin Audit (2-Band w2=0.40, alpha_gap=0.20, b1=0.004, b2=0.20, c=0)")
print("       Across alpha_v = 0.0, 0.5, 1.0 and Exact BPT (A_hyb / B_polar):")
misses_av1_hyb = 0
misses_av1_B = 0
for name, ax, rrr, rho0, k0e, rexp, rerr in taupin_samples:
    gr = rho0 / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    kN = L0_WFL / (rho0 * 1e-8)
    row = f"    {name} ({ax:3s}, exp={rexp:.2f}+/-{rerr:.2f}, k0={k0e:.3f}):"
    for av in [0.0, 0.5, 1.0, 'BPT']:
        vs = []
        for m in ['A_hybrid_ns', 'B_polar']:
            d00, _, _ = clean_bcs_params(m, 1.0)
            d1 = solve_gap_T0_single(m, gr, 0.0, 1.0)
            d2 = 0.20 * solve_gap_T0_single(m, gr / 0.20, 0.0, 1.0)
            b1 = min(1.0, 0.004 * (d00 / max(d1, 1e-9)) ** 2)
            b2 = min(1.0, 0.20 * ((0.20 * d00) / max(d2, 1e-9)) ** 2)
            if av == 'BPT':
                _, _, kx1, ky1, kz1 = bpt_transport_eval(m, b1, gN, d1, 0.0, 1.0)
                _, _, kx2, ky2, kz2 = bpt_transport_eval(m, b2, gN, d2, 0.0, 1.0)
            else:
                _, _, kx1, ky1, kz1 = siv_sctma_eval(m, b1, gN, d1, 0.0, 1.0, alpha_v=av)
                _, _, kx2, ky2, kz2 = siv_sctma_eval(m, b2, gN, d2, 0.0, 1.0, alpha_v=av)
            kx, ky, kz = 0.60 * kx1 + 0.40 * kx2, 0.60 * ky1 + 0.40 * ky2, 0.60 * kz1 + 0.40 * kz2
            kv = kz if ax == 'c' else (0.75 * kz + 0.25 * ky if ax == 'c30' else (kx if ax == 'a' else ky))
            vs.append(kv)
        lbl = f"av={av}" if av != 'BPT' else "BPT"
        row += f" | {lbl}:{vs[0]:.3f}/{vs[1]:.3f}"
        if av == 1.0:
            if abs(vs[0] / rexp - 1.0) > 0.25 and abs(vs[0] - rexp) > rerr:
                misses_av1_hyb += 1
            if abs(vs[1] / rexp - 1.0) > 0.25 and abs(vs[1] - rexp) > rerr:
                misses_av1_B += 1
            row += f" (k0={vs[0]*kN:.3f}/{vs[1]*kN:.3f})"
        if name.strip() == "S^c_110":
            assert vs[0] < 0.075 and vs[1] < 0.075  # misses S^c_110 by >3.3x in all models
    print(row)
print(f"    Summary at alpha_v=1.0: 2-band misses {misses_av1_hyb}/5 (A_hyb) and {misses_av1_B}/5 (B_polar) Taupin crystals (S^a_65, S^c_110, S^b_150).")
assert misses_av1_hyb == 3 and misses_av1_B == 3

print("\n  [4C] UCoGe Specific Heat Residual DOS (RRR=165, gr=0.038, exp=0.15) — 2-Band (w2=0.40):")
gr_uc_cp = 1.7 / RHO_0C_AG
gN_uc_cp = gr_uc_cp * GAMMA_NC_OVER_TC0
for phase, b1_0, b2_0 in [("FM (P=0, Nd=0)", 0.004, 0.20), ("FM (P=0, Nd=1/3)", 0.0027, 0.133), ("PM (P>Pc, b=0)", 0.0, 0.0)]:
    print(f"    {phase}:")
    for c_cot, cname in [(0.0, "Unitary"), (1.5, "Interm "), (5.0, "Born   ")]:
        cols = []
        for m in ['A_iso', 'A_hybrid_ns', 'B_polar']:
            d00, _, _ = clean_bcs_params(m, 1.0)
            d1 = solve_gap_T0_single(m, gr_uc_cp, c_cot, 1.0)
            d2 = 0.20 * solve_gap_T0_single(m, gr_uc_cp / 0.20, c_cot, 1.0)
            b1 = min(1.0, b1_0 * (d00 / max(d1, 1e-9)) ** 2)
            b2 = min(1.0, b2_0 * ((0.20 * d00) / max(d2, 1e-9)) ** 2)
            n1, _, _, _, _ = siv_sctma_eval(m, b1, gN_uc_cp, d1, c_cot, 1.0, alpha_v=0.0)
            n2, _, _, _, _ = siv_sctma_eval(m, b2, gN_uc_cp, d2, c_cot, 1.0, alpha_v=0.0)
            cols.append(f"{0.60*n1 + 0.40*n2:.3f} (n1={n1:.2f},n2={n2:.2f})")
        print(f"      {cname}: A_iso={cols[0]} | A_hyb={cols[1]} | B_pol={cols[2]}")

print("\n  [4D] Ambient FM UCoGe Vortex-Scattering Sensitivity of r_a = (kc/kN)/(kab/kN) (2-Band, c=0):")
for rrr in [150, 500, 2000]:
    gr = (300.0 / rrr) / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    print(f"    RRR = {rrr} (gr = {gr:.4f}):")
    for av in [0.0, 0.25, 0.5, 1.0, 2.0, 'BPT']:
        ras = {}
        for m in ['A_iso', 'A_hybrid_ns', 'B_polar']:
            d00, _, _ = clean_bcs_params(m, 1.0)
            d1 = solve_gap_T0_single(m, gr, 0.0, 1.0)
            d2 = 0.20 * solve_gap_T0_single(m, gr / 0.20, 0.0, 1.0)
            b1 = min(1.0, 0.004 * (d00 / max(d1, 1e-9)) ** 2)
            b2 = min(1.0, 0.20 * ((0.20 * d00) / max(d2, 1e-9)) ** 2)
            if av == 'BPT':
                _, _, kx1, _, kz1 = bpt_transport_eval(m, b1, gN, d1, 0.0, 1.0)
                _, _, kx2, _, kz2 = bpt_transport_eval(m, b2, gN, d2, 0.0, 1.0)
            else:
                _, _, kx1, _, kz1 = siv_sctma_eval(m, b1, gN, d1, 0.0, 1.0, alpha_v=av)
                _, _, kx2, _, kz2 = siv_sctma_eval(m, b2, gN, d2, 0.0, 1.0, alpha_v=av)
            ras[m] = (0.60 * kz1 + 0.40 * kz2) / (0.60 * kx1 + 0.40 * kx2)
        ratio = ras['A_hybrid_ns'] / ras['B_polar']
        lbl = f"alpha_v={av:4.2f}" if av != 'BPT' else "Exact BPT   "
        print(f"      {lbl}: A_iso={ras['A_iso']:5.3f}, A_hyb={ras['A_hybrid_ns']:5.3f}, B_pol={ras['B_polar']:5.3f} | A_hyb/B_pol = {ratio:5.3f}")
        if rrr == 2000 and av == 0.0:
            # Reviewer benchmark: Gamma_v = 0 gives A_hyb/B_pol = 0.49 (2.06x in opposite direction)
            assert abs(ratio - 0.486) < 0.005
        if rrr == 2000 and av == 1.0:
            assert abs(ratio - 1.188) < 0.005

print("\n  [4E] Paramagnetic UCoGe (P > Pc, B_int = 0): Full D2h (Au, B1u, B2u, B3u) 3-Axis Tensor")
pm_models = [
    ("Au_full (BW)",      'BW_full',     1.0, (0, 1, 2)),
    ("B1u_pt (c nodes)",  'A_iso',       1.0, (0, 1, 2)),
    ("B1u_hyb (A_hyb)",   'A_hybrid_ns', 1.0, (0, 1, 2)),
    ("B1u_hyb (eps=0.2)", 'A_hybrid_ns', 0.2, (0, 1, 2)),
    ("B2u_pt (b nodes)",  'A_iso',       1.0, (1, 2, 0)),
    ("B2u_pt (eps=0.5)",  'A_aniso',     0.5, (1, 2, 0)),
    ("B2u_pt (eps=0.2)",  'A_aniso',     0.2, (1, 2, 0)),
    ("B3u_pt (a nodes)",  'A_iso',       1.0, (2, 1, 0)),
    ("B3u_pt (eps=0.5)",  'A_aniso',     0.5, (2, 1, 0)),
    ("B3u_pt (eps=0.2)",  'A_aniso',     0.2, (2, 1, 0)),
    ("B2u_hyb (kb ZF)",   'A_hybrid_ns', 1.0, (1, 2, 0)),
    ("B3u_hyb (ka ZF)",   'A_hybrid_ns', 1.0, (2, 1, 0)),
    ("B_polar (kz=0 LN)", 'B_polar',     1.0, (0, 1, 2)),
    ("Au_zf_all (3 ZFs)", 'Au_zf_all',   1.0, (0, 1, 2)),
]

print("\n    (i) Two-Band PM UCoGe at RRR=150 (gr1=0.0444, gr2=0.2222, c=0):")
pm2_150 = {}
for name, bm, ep, pm in pm_models:
    pm2_150[name] = eval_pm_d2h_2band(bm, 150, 0.0, ep, pm)
_, ka_ah2, kb_ah2, kc_ah2 = pm2_150["B1u_hyb (A_hyb)"]
print(f"      {'State':18s} | {'ka/kN':>7s} {'kb/kN':>7s} {'kc/kN':>7s} | {'kc/ka':>6s} {'kc/kb':>6s} {'kb/ka':>6s} | {'N0':>5s} | A_hyb/X (a, b, c)")
for name, _, _, _ in pm_models:
    n0, ka, kb, kc = pm2_150[name]
    print(f"      {name:18s} | {ka:7.4f} {kb:7.4f} {kc:7.4f} | {kc/ka:6.3f} {kc/kb:6.3f} {kb/ka:6.3f} | {n0:5.3f} | ({ka_ah2/ka:4.2f}x, {kb_ah2/kb:4.2f}x, {kc_ah2/kc:4.2f}x)")

# Reviewer benchmark: B3u_pt(a nodes) has kc/ka = 0.226 (~0.23) vs B1u_hyb 0.252 (~0.25)
rca_b3u = pm2_150["B3u_pt (a nodes)"][3] / pm2_150["B3u_pt (a nodes)"][1]
rcb_b3u = pm2_150["B3u_pt (a nodes)"][3] / pm2_150["B3u_pt (a nodes)"][2]
rca_ah = pm2_150["B1u_hyb (A_hyb)"][3] / pm2_150["B1u_hyb (A_hyb)"][1]
assert abs(rca_b3u - 0.226) < 0.002 and abs(rca_ah - 0.252) < 0.002
assert abs(rcb_b3u - 1.000) < 1e-12

print("\n    (ii) One-Band PM UCoGe at RRR=150 (gr=0.0444, c=0) — Per-Direction Contrast vs B1u_hyb:")
print(f"      {'State':18s} | {'ka/kN':>7s} {'kb/kN':>7s} {'kc/kN':>7s} | {'kc/ka':>6s} {'kc/kb':>6s} {'kb/ka':>6s} | A_hyb/X (a, b, c)")
_, ka_ah1, kb_ah1, kc_ah1 = eval_pm_d2h('A_hybrid_ns', 2.0 / RHO_0C_AG, 0.0, 1.0, (0, 1, 2))
for name, bm, ep, pm in [
    ("Au_full (BW)",      'BW_full',     1.0, (0, 1, 2)),
    ("B1u_hyb (A_hyb)",   'A_hybrid_ns', 1.0, (0, 1, 2)),
    ("B2u_pt (b nodes)",  'A_iso',       1.0, (1, 2, 0)),
    ("B3u_pt (a nodes)",  'A_iso',       1.0, (2, 1, 0)),
    ("B2u_hyb (kb ZF)",   'A_hybrid_ns', 1.0, (1, 2, 0)),
    ("B3u_hyb (ka ZF)",   'A_hybrid_ns', 1.0, (2, 1, 0)),
    ("B_polar (kz=0 LN)", 'B_polar',     1.0, (0, 1, 2)),
]:
    _, ka, kb, kc = eval_pm_d2h(bm, 2.0 / RHO_0C_AG, 0.0, ep, pm)
    print(f"      {name:18s} | {ka:7.4f} {kb:7.4f} {kc:7.4f} | {kc/ka:6.3f} {kc/kb:6.3f} {kb/ka:6.3f} | ({ka_ah1/ka:5.2f}x, {kb_ah1/kb:5.2f}x, {kc_ah1/kc:5.2f}x)")
    if name == "Au_full (BW)":
        assert abs(ka_ah1 / ka - 27.9) < 0.3
    if name == "B3u_pt (a nodes)":
        assert abs(ka_ah1 / ka - 2.48) < 0.05 and abs(kb_ah1 / kb - 26.3) < 0.3

print("\n    (iii) Exact General Gaplessness Threshold Gamma_gapless/Gamma_Nc = (Delta_0 / <|phi|^-1>) cos^2(delta_0):")
for label, bm, ep in [("BW_full", 'BW_full', 1.0), ("pt (eps=1.0)", 'A_iso', 1.0), ("pt (eps=0.5)", 'A_aniso', 0.5), ("pt (eps=0.2)", 'A_aniso', 0.2)]:
    inv_avg = exact_inv_phi_avg(bm, ep)
    ths = []
    for c_cot in [0.25, 0.5, 1.0, 2.0, 100.0]:
        cos2 = c_cot**2 / (1.0 + c_cot**2)
        th = optimize.brentq(
            lambda gr: gr * GAMMA_NC_OVER_TC0 - solve_gap_T0_single(bm, gr, c_cot, ep) * cos2 / inv_avg,
            1e-6, 0.9999, xtol=1e-6,
        )
        ths.append(f"c={c_cot:g}:{th:.4f}")
        if bm == 'BW_full' and c_cot == 100.0:
            assert abs(th - 0.9118) < 0.002
        if bm == 'A_iso' and c_cot == 0.5:
            assert abs(th - 0.2490) < 0.002
        if bm == 'A_iso' and c_cot == 100.0:
            assert abs(th - 0.8066) < 0.002
    print(f"      {label:13s} (<|phi|^-1>={inv_avg:.4f}): " + "  ".join(ths))

print("\n    (iv) Two-Band PM UCoGe at RRR=150 Across Scattering Phase Shift c = 0.0, 0.25, 0.5, 1.0:")
for c_cot in [0.0, 0.25, 0.5, 1.0]:
    print(f"      c = {c_cot:.2f}:")
    for name, bm, ep, pm in [
        ("Au_full (BW)",     'BW_full',     1.0, (0, 1, 2)),
        ("B1u_hyb (A_hyb)",  'A_hybrid_ns', 1.0, (0, 1, 2)),
        ("B3u_pt (eps=1)",   'A_iso',       1.0, (2, 1, 0)),
        ("B3u_pt (eps=0.2)", 'A_aniso',     0.2, (2, 1, 0)),
        ("B3u_hyb (ka ZF)",  'A_hybrid_ns', 1.0, (2, 1, 0)),
        ("B_polar",          'B_polar',     1.0, (0, 1, 2)),
    ]:
        _, ka, kb, kc = eval_pm_d2h_2band(bm, 150, c_cot, ep, pm)
        print(f"        {name:17s}: ka={ka:7.4f}, kb={kb:7.4f}, kc={kc:7.4f}")
        if c_cot == 0.5 and name in ("Au_full (BW)", "B3u_pt (eps=1)"):
            assert ka == 0.0 and kb == 0.0 and kc == 0.0
        if c_cot == 1.0 and name == "B3u_pt (eps=0.2)":
            assert ka == 0.0 and kb == 0.0 and kc == 0.0
        if c_cot >= 0.5 and name == "B1u_hyb (A_hyb)":
            assert ka > 0.030 and kb > 0.030
        if c_cot >= 0.5 and name == "B3u_hyb (ka ZF)":
            assert kb > 0.030 and kc > 0.030 and kc > 9.0 * max(ka, 1e-12)

print("\n    (v) Two-Band PM UCoGe RRR Scaling (c=0, RRR=150..2000) — Separating Anisotropic B1u_hyb vs B2u_pt/B3u_pt & B3u_hyb:")
print("      RRR  | B1u_hyb(1): kc/ka,inv | B1u_hyb(.2): kc/ka,kc/kb,kb/ka,ka | B2u_pt(.5): kc/ka,kc/kb,kb/ka,ka (ka_rat) | B3u_pt(1): kc/ka,kc/kb | B3u_hyb(1): kc/ka")
for rrr in [150, 300, 500, 1000, 2000]:
    _, ka_h1, kb_h1, kc_h1 = eval_pm_d2h_2band('A_hybrid_ns', rrr, 0.0, 1.0, (0, 1, 2))
    _, ka_h2, kb_h2, kc_h2 = eval_pm_d2h_2band('A_hybrid_ns', rrr, 0.0, 0.2, (0, 1, 2))
    _, ka_25, kb_25, kc_25 = eval_pm_d2h_2band('A_aniso',     rrr, 0.0, 0.5, (1, 2, 0))
    _, ka_31, kb_31, kc_31 = eval_pm_d2h_2band('A_iso',       rrr, 0.0, 1.0, (2, 1, 0))
    _, ka_3h, kb_3h, kc_3h = eval_pm_d2h_2band('A_hybrid_ns', rrr, 0.0, 1.0, (2, 1, 0))
    print(f"      {rrr:4d} |   {kc_h1/ka_h1:5.3f}, {ka_h1/kc_h1:6.2f}x  |  {kc_h2/ka_h2:5.3f}, {kc_h2/kb_h2:5.3f}, {kb_h2/ka_h2:5.3f}, {ka_h2:6.4f}   |  {kc_25/ka_25:5.3f}, {kc_25/kb_25:5.3f}, {kb_25/ka_25:6.3f}, {ka_25:7.5f} ({ka_h2/ka_25:5.1f}x) |  {kc_31/ka_31:5.3f}, {kc_31/kb_31:5.3f}  |   {kc_3h/ka_3h:6.3f}")
    if rrr == 2000:
        assert (kb_25 / ka_25) > 10.0 and (kb_h2 / ka_h2) < 2.2
        assert abs(ka_h2 / ka_25 - 38.1) < 0.5
        assert abs(kc_3h / ka_3h - 20.285) < 0.05

# Manago PM crystal benchmark (rho0=13, gr=0.289)
gr_man = 13.0 / RHO_0C_AG
n_bw_m, ka_bw_m, _, _ = eval_pm_d2h('BW_full', gr_man, 0.0, 1.0, (0, 1, 2))
n_ah_m, ka_ah_m, _, _ = eval_pm_d2h('A_hybrid_ns', gr_man, 0.0, 1.0, (0, 1, 2))
n_b3_m, ka_b3_m, kb_b3_m, kc_b3_m = eval_pm_d2h('A_iso', gr_man, 0.0, 1.0, (2, 1, 0))
print(f"\n    Manago PM crystal (rho0=13, gr=0.289, c=0, 1-band): BW N0={n_bw_m:.3f} (k={ka_bw_m:.4f}), B3u_pt N0={n_b3_m:.3f} (ka={ka_b3_m:.4f}, kb=kc={kb_b3_m:.4f}), A_hyb N0={n_ah_m:.3f} (kab={ka_ah_m:.4f})")

print("\n  [4F] Anisotropic A_u d=(c_a k_a, c_b k_b, c_c k_c) vs B2u_pt/B1u_pt/B3u_pt/B_polar (Revision Round 2)")
_, ka_b2_ref, kb_b2_ref, kc_b2_ref = pm2_150["B2u_pt (b nodes)"]
print(f"    Reference B2u_pt (2-band, c=0, RRR=150): (ka,kb,kc)=({ka_b2_ref:.4f}, {kb_b2_ref:.4f}, {kc_b2_ref:.4f}), kb/ka={kb_b2_ref/ka_b2_ref:.3f}")

print("    (i) Axisymmetric A_u(1, eta, 1) scan at RRR=150, c=0 (2-band):")
for eta in [1.0, 0.7, 0.5, 0.35, 0.25, 0.20, 0.15, 0.10, 0.05, 0.02, 0.0]:
    n0_a, ka_a, kb_a, kc_a = eval_Au_2band(1.0, eta, 1.0, 150, 0.0)
    inv_ana = inv_phi_avg_Au_ax(eta)
    if eta > 0.0:
        f2_chk = gap_f2_Au(1.0, eta, 1.0, TH_H, PH_H, W_H)
        inv_num = float(np.sum(W_H / np.sqrt(f2_chk)))
        assert abs(inv_num - inv_ana) < 1e-4
    print(f"      eta={eta:4.2f}: (ka,kb,kc)=({ka_a:.4f}, {kb_a:.4f}, {kc_a:.4f}) | kb/ka={kb_a/ka_a:5.3f} (rel={((kb_a/ka_a)/(kb_b2_ref/ka_b2_ref)):.3f}) | N0={n0_a:.3f} | <|phi|^-1>={inv_ana:.4f}")
    if abs(eta - 0.10) < 1e-9:
        # Reviewer Round-2 benchmark: (0.0065, 0.0264, 0.0065) vs B2u_pt (0.0066, 0.0290, 0.0066)
        assert abs(ka_a - 0.0065) < 0.0001 and abs(kb_a - 0.0264) < 0.0001 and abs(kc_a - 0.0065) < 0.0001
    if eta == 0.0:
        # Exact mathematical identity |d_{A_u}(1,0,1)|^2 == |d_{B2u_pt}|^2
        assert abs(ka_a - ka_b2_ref) < 1e-12 and abs(kb_a - kb_b2_ref) < 1e-12 and abs(kc_a - kc_b2_ref) < 1e-12

print("    (ii) Anisotropy restriction thresholds eta_50 (>=2x sep in kb/ka) & eta_90 (within 10% of B2u_pt) vs RRR (2-band, c=0):")
for rrr, e50_ref, e90_ref in [(150, 0.427, 0.112), (500, 0.218, 0.058), (1000, 0.153, 0.040), (2000, 0.108, 0.028)]:
    _, ka_b, kb_b, _ = eval_pm_d2h_2band('A_iso', rrr, 0.0, 1.0, (1, 2, 0))
    rb = kb_b / ka_b
    def _rel_kbka(e):
        _, ka_t, kb_t, _ = eval_Au_2band(1.0, e, 1.0, rrr, 0.0)
        return (kb_t / ka_t) / rb
    eta50 = optimize.brentq(lambda e: _rel_kbka(e) - 0.50, 1e-4, 0.99, xtol=1e-4)
    eta90 = optimize.brentq(lambda e: _rel_kbka(e) - 0.90, 1e-4, 0.99, xtol=1e-4)
    _, ka_01, kb_01, _ = eval_Au_2band(1.0, 0.10, 1.0, rrr, 0.0)
    _, ka_05, kb_05, _ = eval_Au_2band(1.0, 0.05, 1.0, rrr, 0.0)
    _, ka_02, kb_02, _ = eval_Au_2band(1.0, 0.02, 1.0, rrr, 0.0)
    print(f"      RRR={rrr:4d} (B2u kb/ka={rb:6.3f}): eta_50={eta50:.3f}, eta_90={eta90:.3f} | kb/ka at eta=0.10:{kb_01/ka_01:6.3f}, 0.05:{kb_05/ka_05:6.3f}, 0.02:{kb_02/ka_02:6.3f}")
    assert abs(eta50 - e50_ref) < 0.005 and abs(eta90 - e90_ref) < 0.005

print("    (iii) Triaxial A_u(0.5, 0.1, 1.0) vs B2u_pt(eps=0.5) & two-small-component A_u(eta, eta, 1) vs B_polar (RRR=150, c=0 & 0.5):")
_, ka_25r, kb_25r, kc_25r = pm2_150["B2u_pt (eps=0.5)"]
_, ka_tr, kb_tr, kc_tr = eval_Au_2band(0.5, 0.1, 1.0, 150, 0.0)
print(f"      Triaxial RRR=150, c=0: Au(0.5,0.1,1)=({ka_tr:.4f},{kb_tr:.4f},{kc_tr:.4f}) [kb/ka={kb_tr/ka_tr:.3f}] vs B2u_pt(.5)=({ka_25r:.4f},{kb_25r:.4f},{kc_25r:.4f}) [kb/ka={kb_25r/ka_25r:.3f}]")
_, ka_bp150, _, kc_bp150 = pm2_150["B_polar (kz=0 LN)"]
for eta in [0.10, 0.05, 0.01]:
    # Permute b <-> c via ca=eta, cb=1.0, cc=eta so unique large component is c
    _, k_a_e, k_c_e, k_b_e = eval_Au_2band(eta, 1.0, eta, 150, 0.0)
    _, k_a_c5, k_c_c5, k_b_c5 = eval_Au_2band(eta, 1.0, eta, 150, 0.5)
    print(f"      Two-small Au({eta:.2f},{eta:.2f},1): c=0 ({k_a_e:.4f},{k_b_e:.4f},{k_c_e:.4f}) vs B_pol ({ka_bp150:.4f},{ka_bp150:.4f},{kc_bp150:.4f}) | c=0.5 ({k_a_c5:.4f},{k_b_c5:.4f},{k_c_c5:.4f})")

print("    (iv) Non-unitary c=0.25, 0.50 behavior & gaplessness threshold for A_u(1, eta, 1):")
for c_cot in [0.25, 0.50]:
    _, ka_a, kb_a, kc_a = eval_Au_2band(1.0, 0.1, 1.0, 150, c_cot)
    _, ka_b, kb_b, kc_b = eval_pm_d2h_2band('A_iso', 150, c_cot, 1.0, (1, 2, 0))
    print(f"      RRR=150, c={c_cot:.2f}: Au(1,0.1,1)=({ka_a:.5f},{kb_a:.5f},{kc_a:.5f}) vs B2u_pt=({ka_b:.5f},{kb_b:.5f},{kc_b:.5f})")
    if c_cot == 0.50:
        assert ka_a == 0.0 and kb_a == 0.0 and kc_a == 0.0 and kb_b == 0.0
for eta in [1.0, 0.5, 0.2, 0.1, 0.0]:
    inv_a = inv_phi_avg_Au_ax(eta)
    ths = []
    for c_cot in [0.25, 0.5, 1.0, 2.0, 100.0]:
        cos2 = c_cot**2 / (1.0 + c_cot**2)
        th = optimize.brentq(
            lambda gr: gr * GAMMA_NC_OVER_TC0 - solve_gap_Au(1.0, eta, 1.0, gr, c_cot) * cos2 / inv_a,
            1e-6, 0.9999, xtol=1e-6,
        )
        ths.append(f"c={c_cot:g}:{th:.4f}")
    print(f"      Gamma_gapless/Gamma_Nc Au(1,{eta:.1f},1) (<|phi|^-1>={inv_a:.4f}): " + "  ".join(ths))

# ===========================================================================
# SECTION 5: Quantitative Obstructions on FMR Spin-Current Spectroscopy (2301.11027)
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 5: FMR SPIN-CURRENT SPECTROSCOPY (2301.11027) OBSTRUCTION BOUNDS")
print("=" * 78)

E_f = np.linspace(0.0, 1.5, 301)
dE_f = E_f[1] - E_f[0]

def fmr_slopes(dos_arr):
    w_pts = [0.10, 0.20, 0.40, 0.60]
    s_nu, s_u = [], []
    for w_rel in w_pts:
        def eval_chi(w):
            k = max(2, int(round(w / dE_f)))
            seg = dos_arr[:k + 1]
            return np.trapezoid(seg, dx=dE_f), np.trapezoid(seg * seg[::-1], dx=dE_f)
        c1n, c1u = eval_chi(w_rel * 0.9)
        c2n, c2u = eval_chi(w_rel * 1.1)
        s_nu.append(np.log(c2n / c1n) / np.log(1.1 / 0.9))
        s_u.append(np.log(c2u / c1u) / np.log(1.1 / 0.9))
    return s_nu, s_u

x_a = np.minimum(E_f, 0.9999)
dos_clean_A = np.where(E_f < 1.0, 0.5 * x_a * np.log((1.0 + x_a) / (1.0 - x_a)), 1.0)
dos_clean_B = np.where(E_f < 1.0, 0.5 * np.pi * E_f, E_f * np.arcsin(1.0 / np.maximum(E_f, 1.0)))
psi_q, wpsi_q = np.polynomial.legendre.leggauss(64)
psi_q = 0.25 * np.pi * (psi_q + 1.0)
wpsi_q = 0.25 * np.pi * wpsi_q

def exact_clean_hyb_dos(e):
    if e <= 0.0:
        return 0.0
    if e < 1.0:
        s = e * np.sin(psi_q)
        th_m = 0.5 * np.arcsin(s)
        th_p = 0.5 * np.pi - th_m
        return float(np.sum(wpsi_q * e * (np.sin(th_m) + np.sin(th_p)) / (2.0 * np.sqrt(1.0 - s * s))))
    u_g, wu_g = np.polynomial.legendre.leggauss(128)
    u_pos, w_pos = 0.5 * (u_g + 1.0), 0.5 * wu_g
    f2_h = 4.0 * u_pos * u_pos * (1.0 - u_pos * u_pos)
    return float(np.sum(w_pos * e / np.sqrt(np.maximum(e * e - f2_h, 1e-18))))

dos_clean_hyb = np.array([exact_clean_hyb_dos(float(e)) for e in E_f])

for label, d_arr, exp_nu, exp_u in [
    ("Clean axial A_iso (2301.11027)", dos_clean_A, 3.0, 5.0),
    ("Clean polar B_pol (2301.11027)", dos_clean_B, 2.0, 3.0),
    ("Clean Pn'm'a A_hyb (URhGe/UCoGe)", dos_clean_hyb, 2.0, 3.0),
]:
    snu, su = fmr_slopes(d_arr)
    print(f"  {label:36s} | N0=0.00 | non-unit(0.1..0.6): " + ",".join(f"{v:.2f}" for v in snu) + " | unit: " + ",".join(f"{v:.2f}" for v in su))
    assert abs(snu[0] - exp_nu) < 0.08 and abs(su[0] - exp_u) < 0.12

for label, m, b, gr, c_cot in [
    ("UGe2 FM1 A_iso (b=0.10, gr=0.12, c=0)", 'A_iso', 0.10, 0.12, 0.0),
    ("UGe2 FM1 B_pol (b=0.10, gr=0.12, c=0)", 'B_polar', 0.10, 0.12, 0.0),
    ("UGe2 FM1 A_iso (b=0.10, gr=0.12, c=5)", 'A_iso', 0.10, 0.12, 5.0),
    ("UGe2 FM1 B_pol (b=0.10, gr=0.12, c=5)", 'B_polar', 0.10, 0.12, 5.0),
    ("URhGe A_hyb (b=0.091, gr=0.056, c=0)",  'A_hybrid_ns', 0.091, 0.056, 0.0),
    ("URhGe B_pol (b=0.091, gr=0.056, c=0)",  'B_polar', 0.091, 0.056, 0.0),
]:
    dos_m, _ = compute_dos_spectrum(m, b, gr, c_cot, 1.0, E_f)
    snu, su = fmr_slopes(dos_m)
    print(f"  {label:36s} | N0={dos_m[0]:.2f} | non-unit(0.1..0.6): " + ",".join(f"{v:.2f}" for v in snu) + " | unit: " + ",".join(f"{v:.2f}" for v in su))
    if c_cot == 0.0:
        assert snu[0] < 1.05 and snu[1] < 1.05 and snu[2] < 1.20

# ===========================================================================
# SECTION 6: Explicit 3D Angle-Resolved Specific Heat C(theta_H, phi_H)
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 6: 3D ANGLE-RESOLVED SPECIFIC HEAT C(theta_H, phi_H) & MAXWELL ISING TERM")
print("=" * 78)

print("\n  [6A] Thermodynamic Maxwell Normal-State Ising Suppression d(gamma_N)/dH_z = -2 M0 / T_C^2 (2207.07266):")
for mat, M0, TC, gN_mJ, H_test in [
    ("UCoGe (P=0, FM)",  0.05, 2.5,  57.0, 0.10),
    ("URhGe (P=0, FM)",  0.40, 9.5, 160.0, 0.20),
    ("UGe2 (FM1,1.3GPa)",0.90, 28.0, 98.0, 0.30),
]:
    dg = 2.0 * (M0 * NA_MUB_MJ / (TC**2)) * H_test
    pct = -100.0 * dg / gN_mJ
    print(f"    {mat:18s} (H_z={H_test:.2f}T): d(gamma_N) = -{dg:.2f} mJ/(mol K^2) ({pct:+.1f}%)")
    if "UCoGe" in mat:
        assert 7.0 < dg < 10.5  # matches Nakamura 2207.07266 ~7 mJ/(mol K^2) at 0.1 T

print("\n  [6B] Clean Constant-b = 0.10 Polar Scan (theta_H = 0 [easy axis] -> 90 deg [basal]):")
for label, m, ep in [
    ("BW_full", 'BW_full', 1.0), ("A_iso", 'A_iso', 1.0),
    ("A_an(0.2)", 'A_aniso', 0.2), ("A_hyb(1)", 'A_hybrid_ns', 1.0), ("B_polar", 'B_polar', 1.0),
]:
    vals = [dos_rotated_field(m, 0.10, 0.0, np.radians(th), 0.0, 0.0, ep) for th in [0, 30, 60, 90]]
    delta = (vals[3] - vals[0]) / (0.5 * (vals[0] + vals[3]))
    print(f"    {label:10s}: th=0:{vals[0]:.4f}, 30:{vals[1]:.4f}, 60:{vals[2]:.4f}, 90:{vals[3]:.4f} | (90-0)/avg = {delta:+.3f}")
    if label == "A_iso":
        assert delta > 0.80
    if label in ("A_hyb(1)", "B_polar"):
        assert delta < -0.20  # same sign for nonsymmorphic A_hyb and B_polar!

print("\n  [6C] Disordered Polar Scans — Constant-b vs Fixed External Field H_ext:")
# UGe2 FM1 (1.30 GPa, gr=0.12)
for mode in ["Const-b=0.10", "Fixed-H=0.30T (B_int=0.168T, Hc2_bc/a=1.8)"]:
    for c_cot in [0.0, 2.0]:
        print(f"    UGe2 FM1 {mode}, c={c_cot}:")
        for label, m, ep in [("A_iso", 'A_iso', 1.0), ("A_an(0.2)", 'A_aniso', 0.2), ("B_polar", 'B_polar', 1.0)]:
            vals = []
            for th in [0, 45, 90]:
                tr = np.radians(th)
                if "Const-b" in mode:
                    vals.append(dos_rotated_field(m, 0.10, 0.12, tr, 0.0, c_cot, ep))
                else:
                    Bz, Bx = 0.30 * np.cos(tr) + 0.168, 0.30 * np.sin(tr)
                    Bmag, th_eff = np.hypot(Bx, Bz), np.arctan2(Bx, Bz)
                    anis = np.sqrt(np.cos(th_eff)**2 + (np.sin(th_eff) / 1.8) ** 2)
                    b_th = min(0.999, (Bmag / 1.68) * anis)
                    vals.append(dos_rotated_field(m, b_th, 0.12, th_eff, 0.0, c_cot, ep))
            delta = (vals[2] - vals[0]) / (0.5 * (vals[0] + vals[2]))
            print(f"      {label:10s}: th=0:{vals[0]:.4f}, 45:{vals[1]:.4f}, 90:{vals[2]:.4f} | (90-0)/avg = {delta:+.3f}")
            if "Fixed-H" in mode and c_cot == 0.0:
                assert delta < 0.0  # all three have same negative sign at fixed H and c=0!

# URhGe (gr=0.0556, c=0)
for mode, h_ani in [("Const-b=0.091", 1.0), ("Fixed-H (Hc2_ab/c=3.0)", 3.0)]:
    print(f"    URhGe {mode}, c=0.0:")
    for label, m, ep in [("A_iso", 'A_iso', 1.0), ("A_hyb(1)", 'A_hybrid_ns', 1.0), ("B_polar", 'B_polar', 1.0)]:
        vals = []
        for th in [0, 45, 90]:
            tr = np.radians(th)
            b_th = 0.091 * np.sqrt(np.cos(tr)**2 + (np.sin(tr) / h_ani) ** 2)
            vals.append(dos_rotated_field(m, b_th, gr_urhge, tr, 0.0, 0.0, ep))
        delta = (vals[2] - vals[0]) / (0.5 * (vals[0] + vals[2]))
        print(f"      {label:10s}: th=0:{vals[0]:.4f}, 45:{vals[1]:.4f}, 90:{vals[2]:.4f} | (90-0)/avg = {delta:+.3f}")
        if label in ("A_hyb(1)", "B_polar"):
            assert delta < 0.0

# FM UCoGe 2-band fixed-H=0.20T (Hc2_b/Hc2_c=20)
print("    FM UCoGe (2-band, RRR=150, c=0) Fixed-H=0.20T (B_int=0.011T, Hc2_b/c=20):")
for label, m, ep in [("A_iso", 'A_iso', 1.0), ("A_hyb(1)", 'A_hybrid_ns', 1.0), ("B_polar", 'B_polar', 1.0)]:
    vals = []
    for th in [0, 45, 90]:
        tr = np.radians(th)
        Bz, Bx = 0.20 * np.cos(tr) + 0.011, 0.20 * np.sin(tr)
        Bmag, th_eff = np.hypot(Bx, Bz), np.arctan2(Bx, Bz)
        anis = np.sqrt(np.cos(th_eff)**2 + (np.sin(th_eff) / 20.0) ** 2)
        b1, b2 = min(0.999, (Bmag / 2.5) * anis), min(0.999, (Bmag / 0.05) * anis)
        n1 = dos_rotated_field(m, b1, 2.0 / RHO_0C_AG, th_eff, 0.0, 0.0, ep)
        n2 = dos_rotated_field(m, b2, 10.0 / RHO_0C_AG, th_eff, 0.0, 0.0, ep)
        vals.append(0.60 * n1 + 0.40 * n2)
    delta = (vals[2] - vals[0]) / (0.5 * (vals[0] + vals[2]))
    print(f"      {label:10s}: th=0:{vals[0]:.4f}, 45:{vals[1]:.4f}, 90:{vals[2]:.4f} | (90-0)/avg = {delta:+.3f}")
    assert -0.48 < delta < -0.40  # all three collapse to ~ -43% to -45% due to Hc2 anisotropy!

print("\n  [6D] Azimuthal ab-Plane Scans (theta_H=90 deg, phi_H=0 [a] -> 90 [b]):")
print("    FM (1-band, b=0.10, gr=0.0444, c=0):")
for label, m, ep in [
    ("A_iso", 'A_iso', 1.0), ("A_hyb(1)", 'A_hybrid_ns', 1.0),
    ("B_polar", 'B_polar', 1.0), ("A_an(0.2)", 'A_aniso', 0.2), ("A_hyb(0.2)", 'A_hybrid_ns', 0.2),
]:
    vals = [dos_rotated_field(m, 0.10, 2.0 / RHO_0C_AG, np.pi / 2, np.radians(ph), 0.0, ep) for ph in [0, 45, 90]]
    delta = (vals[2] - vals[0]) / (0.5 * (vals[0] + vals[2]))
    print(f"      {label:10s}: phi=0:{vals[0]:.4f}, 45:{vals[1]:.4f}, 90:{vals[2]:.4f} | (b-a)/avg = {delta:+.4f}")
    if label in ("A_iso", "A_hyb(1)", "B_polar"):
        assert abs(delta) < 1e-4

print("    PM UCoGe (P>Pc, M0=0, 2-band, RRR=150, c=0, b1=0.02, b2=0.50):")
for label, fn in [
    ("B1u_hyb(1)", lambda ph: 0.60 * dos_rotated_field('A_hybrid_ns', 0.02, 2.0 / RHO_0C_AG, np.pi / 2, ph, 0.0, 1.0)
                            + 0.40 * dos_rotated_field('A_hybrid_ns', 0.50, 10.0 / RHO_0C_AG, np.pi / 2, ph, 0.0, 1.0)),
    ("B3u_pt(1) ", lambda ph: 0.60 * dos_rotated_field('A_iso', 0.02, 2.0 / RHO_0C_AG, ph, 0.0, 0.0, 1.0)
                            + 0.40 * dos_rotated_field('A_iso', 0.50, 10.0 / RHO_0C_AG, ph, 0.0, 0.0, 1.0)),
    ("B2u_pt(1) ", lambda ph: 0.60 * dos_rotated_field('A_iso', 0.02, 2.0 / RHO_0C_AG, np.pi / 2 - ph, 0.0, 0.0, 1.0)
                            + 0.40 * dos_rotated_field('A_iso', 0.50, 10.0 / RHO_0C_AG, np.pi / 2 - ph, 0.0, 0.0, 1.0)),
]:
    vals = [fn(np.radians(ph)) for ph in [0, 45, 90]]
    delta = (vals[2] - vals[0]) / (0.5 * (vals[0] + vals[2]))
    print(f"      {label}: phi=0(a):{vals[0]:.4f}, 45:{vals[1]:.4f}, 90(b):{vals[2]:.4f} | (b-a)/avg = {delta:+.4f}")

print("\n  [6E] URhGe Polar C(theta_H) Amplitude vs Parameter/Uncertainty Overlap Audit (Revision Round 2):")
def _urhge_polar(m, c_cot=0.0, h_ani=1.0, b0=0.091, gr=gr_urhge, eps=1.0, phi_H=0.0, f_bg=0.0, H_ext=None):
    vals = []
    for th in [0.0, np.pi / 2.0]:
        if H_ext is not None:
            Bz, Bp = H_ext * np.cos(th) + 0.083, H_ext * np.sin(th)
            Bmag, th_e = np.hypot(Bp, Bz), np.arctan2(Bp, Bz)
            b_th = min(0.999, (Bmag / 0.91) * np.sqrt(np.cos(th_e)**2 + (np.sin(th_e) / h_ani)**2))
            n = dos_rotated_field(m, b_th, gr, th_e, phi_H, c_cot, eps)
        else:
            b_th = b0 * np.sqrt(np.cos(th)**2 + (np.sin(th) / h_ani)**2)
            n = dos_rotated_field(m, b_th, gr, th, phi_H, c_cot, eps)
        vals.append((1.0 - f_bg) * n + f_bg)
    return vals[0], vals[1], (vals[1] - vals[0]) / (0.5 * (vals[0] + vals[1]))

print("    (i) Single-band URhGe (RRR=120, b0=0.091) across scattering phase shift c in [0, 5]:")
dB_cb0 = dB_fh0 = 0.0
for mode, h_ani in [("Const-b", 1.0), ("Fixed-H (Gamma_H=3.0)", 3.0)]:
    print(f"      {mode}:")
    for c_cot in [0.0, 0.5, 1.0, 1.5, 2.0, 5.0]:
        vh = _urhge_polar('A_hybrid_ns', c_cot, h_ani)
        vb = _urhge_polar('B_polar', c_cot, h_ani)
        print(f"        c={c_cot:3.1f}: A_hyb(1)={100*vh[2]:+6.1f}% (0:{vh[0]:.3f},90:{vh[1]:.3f}) | B_pol={100*vb[2]:+6.1f}% (0:{vb[0]:.3f},90:{vb[1]:.3f}) | |B/A|={vb[2]/vh[2]:.2f}x")
        if c_cot == 0.0 and h_ani == 1.0:
            dB_cb0 = vb[2]
            assert abs(100 * vh[2] - (-5.3)) < 0.2 and abs(100 * vb[2] - (-21.6)) < 0.2
            assert abs(vb[2] / vh[2] - 4.05) < 0.1
        if c_cot == 0.0 and h_ani == 3.0:
            dB_fh0 = vb[2]
            assert abs(100 * vh[2] - (-18.2)) < 0.2 and abs(100 * vb[2] - (-33.7)) < 0.2
            assert abs(vb[2] / vh[2] - 1.85) < 0.05

c_cross_cb = optimize.brentq(lambda c: _urhge_polar('A_hybrid_ns', c, 1.0)[2] - dB_cb0, 0.0, 5.0, xtol=1e-3)
c_cross_fh = optimize.brentq(lambda c: _urhge_polar('A_hybrid_ns', c, 3.0)[2] - dB_fh0, 0.0, 5.0, xtol=1e-3)
print(f"      Exact phase-shift overlap: A_hyb(1) matches unitary B_polar at c={c_cross_cb:.3f} (Const-b, -21.6%) and c={c_cross_fh:.3f} (Fixed-H, -33.7%)")
assert abs(c_cross_cb - 0.678) < 0.015 and abs(c_cross_fh - 0.220) < 0.015

print("    (ii) Vector B_tot = B_int + mu0 H_ext + Maxwell Ising background (RRR=120, c=0, Gamma_H=3.0):")
for H_ext in [0.10, 0.20, 0.30]:
    vh = _urhge_polar('A_hybrid_ns', 0.0, 3.0, H_ext=H_ext)
    vb = _urhge_polar('B_polar', 0.0, 3.0, H_ext=H_ext)
    dg_rel = 2.0 * (0.40 * NA_MUB_MJ / (9.5**2)) * H_ext / 160.0
    dh_tot = (vh[1] - vh[0] * (1.0 - dg_rel)) / (0.5 * (vh[0] * (1.0 - dg_rel) + vh[1]))
    db_tot = (vb[1] - vb[0] * (1.0 - dg_rel)) / (0.5 * (vb[0] * (1.0 - dg_rel) + vb[1]))
    print(f"      H={H_ext:.2f}T (Ising +{100*dg_rel:.1f}%): SC-only A_hyb={100*vh[2]:+6.1f}%, B={100*vb[2]:+6.1f}% | w/Ising A_hyb={100*dh_tot:+6.1f}%, B={100*db_tot:+6.1f}% (|B/A|={db_tot/dh_tot:.2f}x)")

print("    (iii) Two-band URhGe (explaining gamma0/gammaN ~ 0.50 dynamically, RRR=120, c=0):")
for w2, ag in [(0.35, 0.25), (0.40, 0.30), (0.50, 0.35)]:
    for mode, h_ani in [("Const-b", 1.0), ("Fixed-H", 3.0)]:
        res2 = {}
        for m in ['A_hybrid_ns', 'B_polar']:
            b1_0, b2_0 = 0.091, min(0.999, 0.091 / (ag**2))
            vs = []
            for th in [0.0, np.pi / 2.0]:
                an = np.sqrt(np.cos(th)**2 + (np.sin(th) / h_ani)**2)
                n1 = dos_rotated_field(m, b1_0 * an, gr_urhge, th, 0.0, 0.0, 1.0)
                n2 = dos_rotated_field(m, min(0.999, b2_0 * an), gr_urhge / ag, th, 0.0, 0.0, 1.0)
                vs.append((1.0 - w2) * n1 + w2 * n2)
            res2[m] = (vs[0], (vs[1] - vs[0]) / (0.5 * (vs[0] + vs[1])))
        rat2 = res2['B_polar'][1] / res2['A_hybrid_ns'][1]
        print(f"      w2={w2:.2f}, a_gap={ag:.2f} {mode:7s}: A_hyb={100*res2['A_hybrid_ns'][1]:+6.1f}% (n0={res2['A_hybrid_ns'][0]:.3f}) | B_pol={100*res2['B_polar'][1]:+6.1f}% (n0={res2['B_polar'][0]:.3f}) | |B/A|={rat2:.2f}x")
        if mode == "Fixed-H":
            assert rat2 < 1.10  # 2-band gap hierarchy collapses fixed-H separation to <= 1.07x
        else:
            assert rat2 > 4.4   # Const-b retains > 4.5x ratio even in 2-band URhGe

print("    (iv) Constant ungapped background f_bg: constrained to gamma0/gammaN=0.50 vs unconstrained (RRR=120, b0=0.091):")
for c_cot in [0.0, 1.5]:
    for m, lbl in [('A_hybrid_ns', 'A_hyb(1)'), ('B_polar', 'B_polar ')]:
        n0_raw = dos_rotated_field(m, 0.091, gr_urhge, 0.0, 0.0, c_cot, 1.0)
        f_con = max(0.0, (0.50 - n0_raw) / (1.0 - n0_raw))
        v_cb = _urhge_polar(m, c_cot, 1.0, f_bg=f_con)
        v_fh = _urhge_polar(m, c_cot, 3.0, f_bg=f_con)
        print(f"      Constrained n0=0.50 c={c_cot:.1f} {lbl} (f_bg={f_con:.3f}): Const-b={100*v_cb[2]:+6.1f}% | Fixed-H={100*v_fh[2]:+6.1f}%")
for f_bg in [0.15, 0.25, 0.35]:
    da_cb15 = _urhge_polar('A_hybrid_ns', 1.5, 1.0, f_bg=f_bg)[2]
    db_cb00 = _urhge_polar('B_polar',     0.0, 1.0, f_bg=f_bg)[2]
    da_fh15 = _urhge_polar('A_hybrid_ns', 1.5, 3.0, f_bg=f_bg)[2]
    db_fh00 = _urhge_polar('B_polar',     0.0, 3.0, f_bg=f_bg)[2]
    print(f"      Unconstrained f_bg={f_bg:.2f}: Const-b A_hyb(c=1.5)={100*da_cb15:+6.1f}% vs B_pol(c=0)={100*db_cb00:+6.1f}% | Fixed-H A_hyb(c=1.5)={100*da_fh15:+6.1f}% vs B_pol(c=0)={100*db_fh00:+6.1f}%")

elapsed = time.perf_counter() - T_START
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f} s.")
print("=" * 78)
