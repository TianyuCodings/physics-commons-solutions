#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003336 (PC-3336, revised):
"Experimental identification of point-node A versus line-node B equal-spin-triplet
states in UGe2, URhGe, and UCoGe"

Dependencies: Python 3 stdlib + numpy + scipy only (no network access).
Reproduces every analytical benchmark, material parameter conversion, coupled
SCTMA + Abrikosov-lattice SIV calculation, vortex-scattering sensitivity sweep
(alpha_v in [0, 2] and microscopic BPT Andreev transport), 5-crystal Taupin
UCoGe audit, full 3-axis D2h (Au, B1u, B2u, B3u) paramagnetic UCoGe comparison,
FMR spin-current obstruction bounds, and 3D field-angle-resolved specific heat
C(theta_H, phi_H) calculation reported in SOLUTION.md and CHANGES.md.
"""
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
def gap_f2(model, TH, PH, W, eps=1.0):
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
    return raw / np.sum(W * raw)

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

# ---------------------------------------------------------------------------
# Self-consistent T-matrix approximation (SCTMA) at B = 0 (Graf 9509046)
# ---------------------------------------------------------------------------
def solve_tilde_w(omega, delta0, f2, W, gamma_N, c_cot):
    if gamma_N <= 1e-15:
        return omega
    if delta0 <= 1e-15:
        return omega + gamma_N

    def resid(tw):
        g = np.sum(W * tw / np.sqrt(tw * tw + delta0 * delta0 * f2))
        return tw - omega - gamma_N * (1.0 + c_cot**2) * g / (c_cot**2 + g * g)

    lo = max(omega, 1e-16)
    hi = max(
        omega + 2.0 * gamma_N * (1.0 + c_cot**2) / max(c_cot**2, 1e-2),
        2.0 * delta0 * np.sqrt(np.max(f2)) + omega + 2.0 * gamma_N,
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
    f2 = gap_f2(model, TH_H, PH_H, W_H, eps)
    gamma_N = gamma_ratio * GAMMA_NC_OVER_TC0
    t_n, t_w = np.polynomial.legendre.leggauss(32)
    t = 0.5 * (t_n + 1.0)
    wt = 0.5 * t_w
    scale = max(d00, 1.0)
    om = scale * t / (1.0 - t)
    wj = wt * scale / (1.0 - t) ** 2

    def gap_eq(d0):
        diff = 0.0
        for w, ww in zip(om, wj):
            tw = solve_tilde_w(w, d0, f2, W_H, gamma_N, c_cot)
            diff += ww * (
                np.sum(W_H * f2 / np.sqrt(tw * tw + d0 * d0 * f2))
                - np.sum(W_H * f2 / np.sqrt(w * w + d00 * d00 * f2))
            )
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
    f2_s = gap_f2(model, TH_S, PH_S, W_S, eps)
    sin_t, cos_t = np.sin(TH_S), np.cos(TH_S)
    vx2_s = (sin_t * np.cos(PH_S)) ** 2
    vy2_s = (sin_t * np.sin(PH_S)) ** 2
    vz2_s = cos_t ** 2

    if b_field <= 1e-12:
        if gamma_N <= 1e-14:
            return 0.0, 0.0, 0.0, 0.0, 0.0
        f2_h = gap_f2(model, TH_H, PH_H, W_H, eps)
        st_h, ct_h = np.sin(TH_H), np.cos(TH_H)
        vx2_h = (st_h * np.cos(PH_H)) ** 2
        vy2_h = (st_h * np.sin(PH_H)) ** 2
        vz2_h = ct_h ** 2
        gam_sol = solve_tilde_w(0.0, d0, f2_h, W_H, gamma_N, c_cot)
        if gam_sol <= 1e-14:
            return 0.0, 0.0, 0.0, 0.0, 0.0
        n_sol = np.sum(W_H * gam_sol / np.sqrt(gam_sol**2 + d0**2 * f2_h))
        denom = (gam_sol**2 + d0**2 * f2_h) ** 1.5
        kxx = gamma_N * np.sum(W_H * (3.0 * vx2_h) * gam_sol**2 / denom)
        kyy = gamma_N * np.sum(W_H * (3.0 * vy2_h) * gam_sol**2 / denom)
        kzz = gamma_N * np.sum(W_H * (3.0 * vz2_h) * gam_sol**2 / denom)
        return n_sol, gam_sol, kxx, kyy, kzz

    x_xi = np.sqrt(0.5 * b_field)
    E_D0 = c_dop * np.sqrt(b_field) * d0_imp_band
    delta_r2 = (d0**2) * (X_R**2 / (X_R**2 + x_xi**2))
    vs_r = E_D0 * ((1.0 - X_R**2) * X_R / (X_R**2 + x_xi**2))

    is_axisym = (eps == 1.0) or (model in ('BW_full', 'A_iso', 'B_polar'))
    alphas = np.array([0.0]) if is_axisym else (np.arange(8) + 0.5) * (np.pi / 8.0)

    def eval_n_res(gam):
        n_acc = 0.0
        for al in alphas:
            ed_ang = sin_t * np.sin(PH_S - al)
            z = gam + 1j * (vs_r[:, None, None] * ed_ang[None, :, :])
            d2 = delta_r2[:, None, None] * f2_s[None, :, :]
            g_val = np.real(z / np.sqrt(z * z + d2))
            n_acc += np.sum(W_R[:, None, None] * W_S[None, :, :] * g_val)
        return n_acc / len(alphas)

    if gamma_N <= 1e-14:
        gam_sol = 2e-4 * d0_imp_band
        n_sol = eval_n_res(gam_sol)
        return n_sol, 0.0, 0.0, 0.0, 0.0

    def resid(g):
        nr = eval_n_res(g)
        return g - gamma_N * (1.0 + c_cot**2) * nr / (c_cot**2 + nr * nr + 1e-30)

    lo = 1e-7 * d0_imp_band
    hi = max(gamma_N * (1.0 + c_cot**2) / max(c_cot**2, 1e-2), 3.0 * d0_imp_band + 2.0 * gamma_N)
    if c_cot == 0.0:
        hi = max(5.0 * d0_imp_band, 5.0 * gamma_N)
    while resid(hi) < 0.0:
        hi *= 2.0
    gam_sol = lo if resid(lo) >= 0.0 else optimize.brentq(resid, lo, hi, xtol=1e-9, rtol=1e-7)
    n_sol = eval_n_res(gam_sol)

    gam_tr = gam_sol + alpha_v * (E_D0 / np.pi)
    kxx_acc = kyy_acc = kzz_acc = 0.0
    for al in alphas:
        ed_ang = sin_t * np.sin(PH_S - al)
        z = gam_tr + 1j * (vs_r[:, None, None] * ed_ang[None, :, :])
        d2 = delta_r2[:, None, None] * f2_s[None, :, :]
        w = np.sqrt(z * z + d2)
        wr = np.real(w)
        w2 = np.abs(w) ** 2
        K_ker = np.where(wr > 1e-30, (np.abs(z) ** 2 - d2 + w2) / (2.0 * wr * w2), 0.0)
        kxx_acc += gamma_N * np.sum(W_R[:, None, None] * W_S[None, :, :] * (3.0 * vx2_s[None, :, :]) * K_ker)
        kyy_acc += gamma_N * np.sum(W_R[:, None, None] * W_S[None, :, :] * (3.0 * vy2_s[None, :, :]) * K_ker)
        kzz_acc += gamma_N * np.sum(W_R[:, None, None] * W_S[None, :, :] * (3.0 * vz2_s[None, :, :]) * K_ker)

    kxx = kxx_acc / len(alphas)
    kyy = kyy_acc / len(alphas)
    kzz = kzz_acc / len(alphas)
    if is_axisym:
        kab = 0.5 * (kxx + kyy)
        kxx = kyy = kab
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

def compute_dos_spectrum(model, b_field, gr, c_cot=0.0, eps=1.0, E_grid=None):
    d00, _, c_dop = clean_bcs_params(model, eps)
    d1 = solve_gap_T0_single(model, gr, c_cot, eps)
    b_imp = min(0.999, b_field * (d00 / max(d1, 1e-9)) ** 2) if b_field > 0.0 else 0.0
    d0 = d1 * np.sqrt(max(1.0 - b_imp, 0.0))
    gamma_N = gr * GAMMA_NC_OVER_TC0
    f2_s = gap_f2(model, TH_S, PH_S, W_S, eps)
    sin_t = np.sin(TH_S)

    if b_imp > 1e-12:
        x_xi = np.sqrt(0.5 * b_imp)
        E_D0 = c_dop * np.sqrt(b_imp) * d1
        delta_r2 = (d0**2) * (X_R**2 / (X_R**2 + x_xi**2))
        vs_r = E_D0 * ((1.0 - X_R**2) * X_R / (X_R**2 + x_xi**2))
        ed_grid = vs_r[:, None, None] * (sin_t * np.sin(PH_S))[None, :, :]
        d2_grid = delta_r2[:, None, None] * f2_s[None, :, :]
        W_tot = W_R[:, None, None] * W_S[None, :, :]
    else:
        ed_grid = np.zeros_like(f2_s)[None, :, :]
        d2_grid = (d0**2 * f2_s)[None, :, :]
        W_tot = W_S[None, :, :]

    def avg_gR(te):
        wt = -1j * (te - ed_grid)
        return np.sum(W_tot * wt / np.sqrt(wt * wt + d2_grid))

    dos = []
    te_prev = 1j * max(0.1 * d0, gamma_N, 1e-3)
    for E_rel in E_grid:
        E = E_rel * d0
        te = E + 1j * max(np.imag(te_prev), 1e-4 * d0)
        for _ in range(120):
            g = avg_gR(te)
            te_new = E + 1j * gamma_N * (1.0 + c_cot**2) * g / (c_cot**2 + g * g)
            te = 0.5 * te + 0.5 * te_new
            if abs(te_new - te) < 1e-6 * max(d0, 0.1):
                break
        te_prev = te
        dos.append(np.real(avg_gR(te)))
    return np.array(dos), d0

def dos_rotated_field(model, b_field, gr, theta_H, phi_H=0.0, c_cot=0.0, eps=1.0):
    """3D Abrikosov-cell + SCTMA zero-T residual DOS n_res(theta_H, phi_H) for arbitrary field angle."""
    d00, _, _ = clean_bcs_params(model, eps)
    d1 = solve_gap_T0_single(model, gr, c_cot, eps)
    if d1 <= 1e-8 or b_field >= 1.0:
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
    sth, cth = np.sin(TH_H), np.cos(TH_H)
    kxh, kyh, kzh = sth * np.cos(PH_H), sth * np.sin(PH_H), cth
    kp2_h = np.maximum(1.0 - (kxh * h_hat[0] + kyh * h_hat[1] + kzh * h_hat[2]) ** 2, 1e-30)
    mask = f2_h > 1e-30
    avg_f2_lnf2 = np.sum(W_H[mask] * f2_h[mask] * np.log(f2_h[mask]))
    avg_f2_lnkp2 = np.sum(W_H * f2_h * np.log(kp2_h))
    c_dop_h = (1.0 / np.sqrt(2.0)) * np.exp(0.5 * avg_f2_lnf2 - 0.5 * avg_f2_lnkp2 + 0.5 * EULER_GAMMA)

    st, ct = np.sin(TH_S), np.cos(TH_S)
    kx, ky, kz = st * np.cos(PH_S), st * np.sin(PH_S), ct
    ke1 = kx * e1[0] + ky * e1[1] + kz * e1[2]
    ke2 = kx * e2[0] + ky * e2[1] + kz * e2[2]

    f2_s = gap_f2(model, TH_S, PH_S, W_S, eps)
    x_xi = np.sqrt(0.5 * b_imp)
    E_D0 = c_dop_h * np.sqrt(b_imp) * d1
    delta_r2 = (d0**2) * (X_R**2 / (X_R**2 + x_xi**2))
    vs_r = E_D0 * ((1.0 - X_R**2) * X_R / (X_R**2 + x_xi**2))
    alphas = (np.arange(8) + 0.5) * (np.pi / 8.0)

    def eval_n_res(gam):
        n_acc = 0.0
        for al in alphas:
            ed_ang = ke1 * np.cos(al) + ke2 * np.sin(al)
            z = gam + 1j * (vs_r[:, None, None] * ed_ang[None, :, :])
            d2 = delta_r2[:, None, None] * f2_s[None, :, :]
            n_acc += np.sum(W_R[:, None, None] * W_S[None, :, :] * np.real(z / np.sqrt(z * z + d2)))
        return n_acc / len(alphas)

    if gN <= 1e-14:
        return eval_n_res(2e-4 * d1)

    def resid(g):
        nr = eval_n_res(g)
        return g - gN * (1.0 + c_cot**2) * nr / (c_cot**2 + nr * nr + 1e-30)

    lo = 1e-7 * d1
    hi = max(gN * (1.0 + c_cot**2) / max(c_cot**2, 1e-2), 5.0 * max(d1, gN))
    while resid(hi) < 0.0:
        hi *= 2.0
    gam_sol = lo if resid(lo) >= 0.0 else optimize.brentq(resid, lo, hi, xtol=1e-8, rtol=1e-6)
    return eval_n_res(gam_sol)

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

elapsed = time.perf_counter() - T_START
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f} s.")
print("=" * 78)
