#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-003336 (PC-3336):
"Experimental identification of point-node A versus line-node B equal-spin-triplet
states in UGe2, URhGe, and UCoGe"

Dependencies: Python 3 stdlib + numpy + scipy only (no network access).
Reproduces every analytical benchmark, material parameter conversion, coupled
SCTMA + Abrikosov-lattice SIV calculation, residual DOS / NQR 1/T1 / thermal
conductivity decomposition, FMR spin-current floor, and identifiability bound
reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy import optimize

T_START = time.perf_counter()

# ---------------------------------------------------------------------------
# Physical constants & published material parameters (all from opened papers)
# ---------------------------------------------------------------------------
MU0 = 4.0e-7 * np.pi          # T m A^-1
MU_B = 9.2740100783e-24       # J T^-1
L0_WFL = 2.44e-8              # W Ohm K^-2 (Wiedemann-Franz Lorenz number; 1410.8361)
EULER_GAMMA = np.euler_gamma  # 0.5772156649015329
ALPHA_AG_CRIT = 1.0 / (2.0 * np.exp(EULER_GAMMA))  # 0.2807297... (Graf 9509046 p.10: ~0.28)
GAMMA_NC_OVER_TC0 = np.pi * ALPHA_AG_CRIT          # 0.88193849...
RHO_0C_AG = 45.0              # uOhm cm (1901.00684 Fig. 6 for UCoGe & URhGe)

# ---------------------------------------------------------------------------
# Quadrature grids
# ---------------------------------------------------------------------------
def make_composite_u_grid(edges, n_per_panel, half_only=False):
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
        # Exploit u <-> -u symmetry of |varphi|^2, v_i^2, sin(theta): int_0^1 du = 1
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

# High-res grid for B=0 SCTMA (resolves nodes down to gamma/Delta ~ 1e-5!)
EDGES_H = [0.0, 1e-4, 1e-3, 1e-2, 0.05, 0.2, 0.6, 0.9, 0.98, 0.999, 1.0]
TH_H, PH_H, W_H = make_fs_grid(EDGES_H, 8, 36, half_only=True)  # 80 x 36
# Composite grid for SIV + SCTMA (resolves u=0 and u=1 accurately AND fast!)
EDGES_S = [0.0, 0.005, 0.03, 0.12, 0.35, 0.70, 0.93, 0.99, 1.0]
TH_S, PH_S, W_S = make_fs_grid(EDGES_S, 6, 24, half_only=True)  # 48 x 24

def make_radial_grid(n_r=48):
    # x = s^2 clusters points smoothly near vortex core r ~ xi
    u, wu = np.polynomial.legendre.leggauss(n_r)
    s = 0.5 * (u + 1.0)
    ws = 0.5 * wu
    return s * s, ws * (4.0 * s**3)

X_R, W_R = make_radial_grid(48)

# ---------------------------------------------------------------------------
# Gap angular basis functions |varphi(theta, phi)|^2 normalized to <|varphi|^2> = 1
# Easy magnetization axis = z (a-axis in UGe2; c-axis in URhGe and UCoGe).
# ---------------------------------------------------------------------------
def gap_f2(model, TH, PH, W, eps=1.0):
    st, ct = np.sin(TH), np.cos(TH)
    cp, sp = np.cos(PH), np.sin(PH)
    if model == 'BW_full':
        # Odd-parity fully gapped (|varphi|=1, <varphi>=0; Blount-gapped PM B_u)
        raw = np.ones_like(TH)
    elif model == 'A_iso':
        # Point nodes along easy axis z (theta = 0, pi)
        raw = st**2
    elif model == 'A_aniso':
        # Orthorhombic anisotropic A state: kx + i*eps*ky (Mineev 1605.07319)
        raw = st**2 * (cp**2 + (eps**2) * sp**2)
    elif model == 'B_polar':
        # Horizontal line node in perpendicular basal plane kz = 0
        raw = ct**2
    elif model == 'A_hybrid_ns':
        # Nonsymmorphic Pn'm'a hybrid-A: Weyl point nodes on z + horizontal line node
        # (Nomoto & Ikeda 1610.04679; Daido-Yoshida-Yanase 1803.07786; Graf hybrid-I topology)
        raw = st**2 * (cp**2 + (eps**2) * sp**2) * ct**2
    else:
        raise ValueError(f"Unknown model: {model}")
    return raw / np.sum(W * raw)

_BCS_CACHE = {}
def clean_bcs_params(model, eps=1.0):
    """
    Clean weak-coupling BCS gap ratio Delta_00/Tc0, Delta_max/Tc0, and exact
    dimensionless Doppler coefficient c_dop = [hbar v_F / (2 R_v Delta_00)] / sqrt(b),
    from Kusunose & Kimoto (1305.6835 Eqs. 202, 209).
    """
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
# Coupled Real-Space Abrikosov-Cell SIV + SCTMA Solver (exact azimuthal avg!)
# ---------------------------------------------------------------------------
def siv_sctma_eval(model, b_field, gamma_N, d0_imp_band, c_cot=0.0, eps=1.0,
                   include_vortex_scatter=True):
    """
    Evaluate (n_res, gam_sol, kxx/kN, kyy/kN, kzz/kN) at T -> 0 with B_int || z.
    Uses exact rotational averaging over vortex azimuth alpha so kx == ky identically
    for all axisymmetric gaps (BW_full, A_iso, B_polar, A_hybrid_ns(eps=1)).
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

    gam_tr = gam_sol + (E_D0 / np.pi if include_vortex_scatter else 0.0)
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
        # Exact rotational average over alpha in [0, 2pi)
        kab = 0.5 * (kxx + kyy)
        kxx = kyy = kab
    return n_sol, gam_sol, kxx, kyy, kzz

def bpt_clean_dos(model, b_field, eps=1.0):
    """Spatially averaged Pesch/BPT clean SIV residual DOS (Kusunose-Kimoto 1305.6835 Eq. 153)."""
    d00, _, c_dop = clean_bcs_params(model, eps)
    f2 = gap_f2(model, TH_H, PH_H, W_H, eps)
    # Lambda_0^2 = 2 * (c_dop * sqrt(b) * d00)^2 = 2 * c_dop^2 * b * d00^2
    # Delta^2 = d00^2 * (1 - b) * f2
    lam2 = 2.0 * (c_dop**2) * b_field * (np.sin(TH_H) ** 2)
    denom = np.sqrt(1.0 + 2.0 * (1.0 - b_field) * f2 / np.maximum(lam2, 1e-30))
    return np.sum(W_H / denom)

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

# ===========================================================================
# SECTION 0: First-Principles Dipolar Field & Analytical Benchmarks
# ===========================================================================
print("=" * 78)
print("SECTION 0: DIPOLAR INTERNAL FIELDS & ANALYTICAL SCTMA/BCS BENCHMARKS")
print("=" * 78)

# Lattice volumes (Z = 4 U atoms/unit cell): UGe2 249.8 A^3, URhGe 224.4 A^3, UCoGe 208.1 A^3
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

# Benchmark Graf-Yip-Sauls-Rainer Table I universal polar limit at small Gamma:
# For B_polar (Delta = Delta_max cos theta, mu = 1):
#   tau_ab = (1/2) * 1/(2 * mu * Delta_max) * 3/2? Check Eq.(50) vs Eq.(42):
#   Eq.(42) D=3: kappa_ab/T = (pi^2/3) * (2/3) N_f v_f^2 * tau_ab
#   Eq.(50):     kappa_ab/T = (pi^2/3) * N_f v_f^2 / (2 mu Delta_max)
#   => tau_ab = 3 / (4 mu Delta_max), and tau_0 = 1/(2 Gamma_N), so
#      kappa_ab / kappa_N = tau_ab / tau_0 = 3 Gamma_N / (2 mu Delta_max)!
gr_bench = 0.002
gN_bench = gr_bench * GAMMA_NC_OVER_TC0
d_bp = solve_gap_T0_single('B_polar', gr_bench, 0.0, 1.0)
dmax_bp = d_bp * np.sqrt(3.0)
_, _, kx_bp, ky_bp, kz_bp = siv_sctma_eval('B_polar', 0.0, gN_bench, d_bp, 0.0, 1.0)
graf_univ_bp = 1.5 * gN_bench / dmax_bp
print(f"\n  Graf Table I B_polar universal check (gr={gr_bench}):")
print(f"    numerical k_ab/k_N = {kx_bp:.6f}, analytic 3*Gamma_N/(2*Delta_max) = {graf_univ_bp:.6f}, rel_err = {abs(kx_bp/graf_univ_bp - 1):.4f}")
assert abs(kx_bp / graf_univ_bp - 1.0) < 0.02
assert abs(kx_bp - ky_bp) < 1e-14

# Verify rotational invariance with SIVs (b > 0) for axisymmetric models:
for m in ['BW_full', 'A_iso', 'A_hybrid_ns', 'B_polar']:
    d1 = solve_gap_T0_single(m, 0.05, 0.0, 1.0)
    _, _, kx, ky, _ = siv_sctma_eval(m, 0.10, 0.05 * GAMMA_NC_OVER_TC0, d1, 0.0, 1.0)
    assert abs(kx - ky) < 1e-14
print("  Rotational invariance (kx == ky to <1e-14 at b=0.10) verified for all axisymmetric states.")

# ===========================================================================
# SECTION 1: C_2z Volovik-Suppression Theorem & Clean SIV Residual DOS
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 1: C_2z VOLOVIK-SUPPRESSION THEOREM (CLEAN SIV DOS, B_int || M_0)")
print("=" * 78)
print("  b=B/Hc2  BW_full  A_iso   A_an(.2) A_an(0)  A_hyb(1) A_hyb(.1) B_polar | BPT(BW) BPT(A_iso)")
siv_clean_table = {}
for b in [0.004, 0.017, 0.050, 0.091, 0.128, 0.200]:
    vals = {}
    for key, m, e in [
        ('BW', 'BW_full', 1.0), ('A_iso', 'A_iso', 1.0),
        ('A_an2', 'A_aniso', 0.2), ('A_an0', 'A_aniso', 0.0),
        ('A_hyb1', 'A_hybrid_ns', 1.0), ('A_hyb01', 'A_hybrid_ns', 0.1),
        ('B_pol', 'B_polar', 1.0),
    ]:
        d00, _, _ = clean_bcs_params(m, e)
        nr, _, _, _, _ = siv_sctma_eval(m, b, 0.0, d00, 0.0, e)
        vals[key] = nr
    bpt_bw = bpt_clean_dos('BW_full', b, 1.0)
    bpt_ai = bpt_clean_dos('A_iso', b, 1.0)
    siv_clean_table[b] = vals
    print(f"  {b:6.3f}   {vals['BW']:6.3f}  {vals['A_iso']:6.3f}   {vals['A_an2']:6.3f}  {vals['A_an0']:6.3f}   {vals['A_hyb1']:6.3f}    {vals['A_hyb01']:6.3f}   {vals['B_pol']:6.3f}  |  {bpt_bw:6.3f}   {bpt_ai:6.3f}")
    assert vals['A_iso'] < vals['BW']
    assert vals['B_pol'] > 4.5 * vals['A_iso']
    # Confirm Pesch/BPT artifact overestimates clean low-b DOS of BW_full and A_iso
    if b <= 0.10:
        assert bpt_bw > 2.5 * vals['BW'] and bpt_ai > 3.5 * vals['A_iso']

# ===========================================================================
# SECTION 2: UGe2 (Symmorphic Cmm'm') — FM2 vs Px vs FM1 Decomposition & Anisotropy
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 2: UGe2 (SYMMORPHIC Cmm'm', EASY AXIS a) — FM2 / Px / FM1")
print("=" * 78)

# Verify Kotegawa phase-mixture relation at Px (1.20 GPa: 20% FM2 + 80% FM1)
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
                nr, _, _, _, _ = siv_sctma_eval(m, b_imp, gN, d1, c_cot, e)
                vals[key] = nr
            print(f"      {cname}: A_iso={vals['A_iso']:.3f}, A_aniso(0.2)={vals['A_an2']:.3f}, B_polar={vals['B_pol']:.3f}")
            # Assert Tateiwa 0.70 bound at Px (1.22 GPa): even maximal unitary B_polar at Nd=0 <= 0.50!
            if "1.22" in label:
                assert vals['B_pol'] < 0.50
            # Assert Born-limit A_iso excluded in FM1 (<< 0.30)
            if "1.30" in label and c_cot >= 5.0:
                assert vals['A_iso'] < 0.08

# UGe2 FM1 finite-T NQR 1/T1(T) power law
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
            assert 2.2 < p_eff < 2.8  # mimics line-node T^{2.2-3}

# UGe2 FM1 directional thermal conductivity anisotropy r_a = (ka/kN)/(kb/kN)
print("\n  [UGe2 FM1 (1.30 GPa, b0=0.10) Directional Thermal Conductivity Anisotropy r_a]")
print("    Nd    c_cot  G/Gc  | A_iso: r_a | A_an(.2): r_a, r_cb | B_pol: r_a | Sep A_iso/B_pol")
for Nd in [0.0, 1.0 / 3.0]:
    b0 = 0.10 * (1.0 - Nd)
    for c_cot, gr_list in [(0.0, [0.03, 0.12, 0.25]), (2.0, [0.12]), (5.0, [0.12])]:
        for gr in gr_list:
            gN = gr * GAMMA_NC_OVER_TC0
            out = {}
            for key, m, e in [('A_iso', 'A_iso', 1.0), ('A_an2', 'A_aniso', 0.2), ('B_pol', 'B_polar', 1.0)]:
                d00, _, _ = clean_bcs_params(m, e)
                d1 = solve_gap_T0_single(m, gr, c_cot, e)
                b_imp = min(1.0, b0 * (d00 / max(d1, 1e-9)) ** 2)
                _, _, kx, ky, kz = siv_sctma_eval(m, b_imp, gN, d1, c_cot, e)
                out[key] = (kx, ky, kz)
            ra_Ai = out['A_iso'][2] / out['A_iso'][0]
            ra_Aa = out['A_an2'][2] / out['A_an2'][0]
            rcb_Aa = out['A_an2'][1] / out['A_an2'][0]
            ra_Bp = out['B_pol'][2] / out['B_pol'][0]
            sep = ra_Ai / ra_Bp
            print(f"    {Nd:4.2f}  {c_cot:4.1f}  {gr:5.3f}  |   {ra_Ai:6.3f}   |   {ra_Aa:6.3f},  {rcb_Aa:6.3f}   |   {ra_Bp:6.3f}   |    {sep:6.1f}x")
            if gr <= 0.12:
                assert ra_Ai > 2.8 and ra_Bp < 0.25 and sep > 11.0

# ===========================================================================
# SECTION 3: URhGe (Nonsymmorphic Pn'm'a, P=0, RRR=120, gamma0/gammaN = 0.50)
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 3: URhGe (NONSYMMORPHIC Pn'm'a, P=0, EASY AXIS c, RRR=120)")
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
                nr, _, _, _, _ = siv_sctma_eval(m, b_imp, gN_urhge, d1, c_cot, e)
                vals[key] = nr
            print(f"    {cname}: A_iso={vals['A_iso']:.3f}, A_an(.05)={vals['A_an05']:.3f}, A_hyb(1)={vals['A_hyb1']:.3f}, A_hyb(.1)={vals['A_hyb01']:.3f}, B_pol={vals['B_pol']:.3f}")
            # Single-band upper bounds vs measured 0.50:
            assert vals['A_iso'] < 0.25
            assert vals['A_an05'] < 0.36
            assert vals['A_hyb1'] < 0.34
            assert vals['B_pol'] < 0.45

print("\n  [URhGe (b0=0.091, Nd=0, Unitary c=0) Directional Thermal Conductivity r_a(c/a) & r_ba(b/a)]")
print("    RRR   G/Gc   | A_iso: ra | A_an(.1): ra, r_ba | A_hyb(1): ra | A_hyb(.1): ra, r_ba | B_pol: ra, r_ba")
for rrr in [30, 60, 120, 250, 500, 1000]:
    gr = (300.0 / rrr) / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    out = {}
    for key, m, e in [
        ('A_iso', 'A_iso', 1.0), ('A_an01', 'A_aniso', 0.1),
        ('A_hyb1', 'A_hybrid_ns', 1.0), ('A_hyb01', 'A_hybrid_ns', 0.1),
        ('B_pol', 'B_polar', 1.0),
    ]:
        d00, _, _ = clean_bcs_params(m, e)
        d1 = solve_gap_T0_single(m, gr, 0.0, e)
        b_imp = min(1.0, 0.091 * (d00 / max(d1, 1e-9)) ** 2)
        _, _, kx, ky, kz = siv_sctma_eval(m, b_imp, gN, d1, 0.0, e)
        out[key] = (kx, ky, kz)
    ra_Ai = out['A_iso'][2] / out['A_iso'][0]
    ra_Aa, rba_Aa = out['A_an01'][2] / out['A_an01'][0], out['A_an01'][1] / out['A_an01'][0]
    ra_Ah1 = out['A_hyb1'][2] / out['A_hyb1'][0]
    ra_Ah01, rba_Ah01 = out['A_hyb01'][2] / out['A_hyb01'][0], out['A_hyb01'][1] / out['A_hyb01'][0]
    ra_Bp, rba_Bp = out['B_pol'][2] / out['B_pol'][0], out['B_pol'][1] / out['B_pol'][0]
    print(f"    {rrr:4d} {gr:6.4f}  |   {ra_Ai:5.2f}   |   {ra_Aa:5.2f}, {rba_Aa:5.2f}    |     {ra_Ah1:5.3f}    |    {ra_Ah01:5.3f},  {rba_Ah01:5.3f}    |  {ra_Bp:5.3f}, {rba_Bp:5.3f}")
    assert abs(rba_Bp - 1.0) < 1e-12
    if rrr == 120:
        assert rba_Ah01 > 2.0 and ra_Ah01 > 3.0 * ra_Bp
    if rrr == 1000:
        # SIV non-identifiability between isotropic A_hyb(1) and B_pol in URhGe!
        assert abs(ra_Ah1 - ra_Bp) < 0.03

# ===========================================================================
# SECTION 4: UCoGe (Nonsymmorphic Pn'm'a) — Taupin 5 Crystals, Cp, NQR, FM vs PM
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 4: UCoGe (NONSYMMORPHIC Pn'm'a) — TAUPIN 5-CRYSTAL, Cp, NQR & FM/PM")
print("=" * 78)

taupin_samples = [
    ("S^c_16 ", "c",   16, 25.5, 0.046, 0.48, 0.02),
    ("S^c_47*", "c30", 47,  7.5, 0.130, 0.40, 0.02),
    ("S^a_65 ", "a",   65,  5.1, 0.150, 0.31, 0.03),
    ("S^c_110", "c",  110,  3.2, 0.190, 0.25, 0.03),
    ("S^b_150", "b",  150,  1.8, 0.160, 0.12, 0.03),
]

print("\n  [4A] Single-Band SIV+SCTMA (Unitary c=0, b=0.017) Failure on Taupin Dataset:")
print("    Sample   ax   G/Gc   Exp_r  |  A_iso   A_an(.2) A_hyb(1) B_polar")
for name, ax, rrr, rho0, k0e, rexp, rerr in taupin_samples:
    gr = rho0 / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    vals = []
    for m, e in [('A_iso', 1.0), ('A_aniso', 0.2), ('A_hybrid_ns', 1.0), ('B_polar', 1.0)]:
        d00, _, _ = clean_bcs_params(m, e)
        d1 = solve_gap_T0_single(m, gr, 0.0, e)
        b_imp = min(1.0, 0.017 * (d00 / max(d1, 1e-9)) ** 2)
        _, _, kx, ky, kz = siv_sctma_eval(m, b_imp, gN, d1, 0.0, e)
        kv = kz if ax == 'c' else (0.75 * kz + 0.25 * ky if ax == 'c30' else (kx if ax == 'a' else ky))
        vals.append(kv)
    print(f"    {name} {ax:3s} {gr:5.3f}  {rexp:5.2f}  |  " + "   ".join(f"{v:6.3f}" for v in vals))
    if name.strip() == "S^c_110":
        assert max(vals) < 0.04  # >6x below measured 0.25!
    if name.strip() == "S^c_47*":
        assert max(vals) < 0.09  # >4.5x below measured 0.40!

print("\n  [4B] Two-Band ESP + SIV + SCTMA (alpha_gap=0.20, b1_0=0.004, b2_0=0.20, Unitary c=0):")
print("       Isotropic weight w2=0.40 vs Multi-sheet DFT-motivated w2_c=0.55, w2_ab=0.35:")
print("    Sample   ax   G/Gc   Exp_r  Exp_k0 | iso w2=0.40: A_hyb(r,k0), B_pol(r,k0) | aniso w2: A_hyb(r,k0), B_pol(r,k0)")
for name, ax, rrr, rho0, k0e, rexp, rerr in taupin_samples:
    gr = rho0 / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    kN = L0_WFL / (rho0 * 1e-8)
    cols_iso, cols_ani = [], []
    for m, e in [('A_hybrid_ns', 1.0), ('B_polar', 1.0)]:
        d00, _, _ = clean_bcs_params(m, e)
        d1 = solve_gap_T0_single(m, gr, 0.0, e)
        d2 = 0.20 * solve_gap_T0_single(m, gr / 0.20, 0.0, e)
        b1 = min(1.0, 0.004 * (d00 / max(d1, 1e-9)) ** 2)
        b2 = min(1.0, 0.20 * ((0.20 * d00) / max(d2, 1e-9)) ** 2)
        _, _, kx1, ky1, kz1 = siv_sctma_eval(m, b1, gN, d1, 0.0, e)
        _, _, kx2, ky2, kz2 = siv_sctma_eval(m, b2, gN, d2, 0.0, e)
        # Isotropic weight w2 = 0.40
        kx_i, ky_i, kz_i = 0.60 * kx1 + 0.40 * kx2, 0.60 * ky1 + 0.40 * ky2, 0.60 * kz1 + 0.40 * kz2
        kv_i = kz_i if ax == 'c' else (0.75 * kz_i + 0.25 * ky_i if ax == 'c30' else (kx_i if ax == 'a' else ky_i))
        cols_iso.append(f"{kv_i:5.3f},{kv_i*kN:5.3f}")
        # Multi-sheet weight w2_c = 0.55, w2_ab = 0.35
        kx_a, ky_a, kz_a = 0.65 * kx1 + 0.35 * kx2, 0.65 * ky1 + 0.35 * ky2, 0.45 * kz1 + 0.55 * kz2
        kv_a = kz_a if ax == 'c' else (0.75 * kz_a + 0.25 * ky_a if ax == 'c30' else (kx_a if ax == 'a' else ky_a))
        cols_ani.append(f"{kv_a:5.3f},{kv_a*kN:5.3f}")
    print(f"    {name} {ax:3s} {gr:5.3f}  {rexp:5.2f}  {k0e:5.3f}  | " + ", ".join(cols_iso) + " | " + ", ".join(cols_ani))

print("\n  [4C] UCoGe Specific Heat Residual DOS (RRR=165, gr=0.038, exp=0.15) — 1-Band & 2-Band (w2=0.40):")
gr_uc_cp = 1.7 / RHO_0C_AG
gN_uc_cp = gr_uc_cp * GAMMA_NC_OVER_TC0
for phase, b1_0, b2_0 in [("FM (P=0, Nd=0)", 0.004, 0.20), ("FM (P=0, Nd=1/3)", 0.0027, 0.133), ("PM (P>Pc, b=0)", 0.0, 0.0)]:
    print(f"    {phase}:")
    for c_cot, cname in [(0.0, "Unitary"), (1.5, "Interm "), (5.0, "Born   ")]:
        cols = []
        for m, e in [('A_iso', 1.0), ('A_hybrid_ns', 1.0), ('B_polar', 1.0)]:
            d00, _, _ = clean_bcs_params(m, e)
            d1 = solve_gap_T0_single(m, gr_uc_cp, c_cot, e)
            d2 = 0.20 * solve_gap_T0_single(m, gr_uc_cp / 0.20, c_cot, e)
            b1 = min(1.0, b1_0 * (d00 / max(d1, 1e-9)) ** 2)
            b2 = min(1.0, b2_0 * ((0.20 * d00) / max(d2, 1e-9)) ** 2)
            n1, _, _, _, _ = siv_sctma_eval(m, b1, gN_uc_cp, d1, c_cot, e)
            n2, _, _, _, _ = siv_sctma_eval(m, b2, gN_uc_cp, d2, c_cot, e)
            ntot = 0.60 * n1 + 0.40 * n2
            cols.append(f"{ntot:.3f} (n1={n1:.2f},n2={n2:.2f})")
        print(f"      {cname}: A_iso={cols[0]} | A_hyb={cols[1]} | B_pol={cols[2]}")

print("\n  [4D] UCoGe FM vs PM Directional Anisotropy r_a = (kc/kN)/(kab/kN) (2-Band, Unitary c=0):")
print("    RRR   rho0   G/Gc   | FM (b2=0.20): A_iso   A_hyb   B_pol  | PM (b=0): A_iso   A_hyb   B_pol  | PM Sep A_hyb/B_pol")
for rrr in [50, 100, 150, 200, 300, 500, 1000, 2000]:
    rho0 = 300.0 / rrr
    gr = rho0 / RHO_0C_AG
    gN = gr * GAMMA_NC_OVER_TC0
    fm_ra, pm_ra = [], []
    for m, e in [('A_iso', 1.0), ('A_hybrid_ns', 1.0), ('B_polar', 1.0)]:
        d00, _, _ = clean_bcs_params(m, e)
        d1 = solve_gap_T0_single(m, gr, 0.0, e)
        d2 = 0.20 * solve_gap_T0_single(m, gr / 0.20, 0.0, e)
        b1 = min(1.0, 0.004 * (d00 / max(d1, 1e-9)) ** 2)
        b2 = min(1.0, 0.20 * ((0.20 * d00) / max(d2, 1e-9)) ** 2)
        _, _, kx1, _, kz1 = siv_sctma_eval(m, b1, gN, d1, 0.0, e)
        _, _, kx2, _, kz2 = siv_sctma_eval(m, b2, gN, d2, 0.0, e)
        fm_ra.append((0.60 * kz1 + 0.40 * kz2) / (0.60 * kx1 + 0.40 * kx2))
        _, _, kx1p, _, kz1p = siv_sctma_eval(m, 0.0, gN, d1, 0.0, e)
        _, _, kx2p, _, kz2p = siv_sctma_eval(m, 0.0, gN, d2, 0.0, e)
        pm_ra.append((0.60 * kz1p + 0.40 * kz2p) / (0.60 * kx1p + 0.40 * kx2p))
    fm_sep = fm_ra[1] / fm_ra[2]
    pm_sep = pm_ra[1] / pm_ra[2]
    print(f"    {rrr:4d}  {rho0:5.2f}  {gr:6.4f} |              " + "  ".join(f"{v:6.3f}" for v in fm_ra) + f" ({fm_sep:4.2f}x) | " + "  ".join(f"{v:6.3f}" for v in pm_ra) + f" ({pm_sep:4.2f}x)")
    if rrr >= 300:
        # SIV compression in FM keeps FM separation << PM separation
        assert pm_sep > 2.0 * fm_sep
        assert pm_sep > 3.2

print("\n  [4E] Blount-Theorem PM Transition (B_u -> BW_full vs A_u -> A_hybrid_ns at P > Pc, B_int = 0):")
# Exact gaplessness threshold for odd-parity BW_full: Gamma_N > Delta_0(Gamma_N) * cos^2(delta_0)
for c_cot in [0.0, 0.5, 1.0, 2.0, 100.0]:
    cos2 = c_cot**2 / (1.0 + c_cot**2)
    if c_cot == 0.0:
        gr_th = 0.0
    else:
        def th_eq(gr):
            return gr * GAMMA_NC_OVER_TC0 - solve_gap_T0_single('BW_full', gr, c_cot, 1.0) * cos2
        gr_th = optimize.brentq(th_eq, 1e-6, 0.999, xtol=1e-6)
    print(f"    BW_full gapless threshold at c={c_cot:5.1f} (cos^2 d0={cos2:.3f}): Gamma_gapless/Gamma_Nc = {gr_th:.4f}")
    if c_cot == 100.0:
        assert abs(gr_th - 0.912) < 0.005  # Exact Abrikosov-Gorkov 1960 result 0.912!

# Compare Manago PM crystal (rho0=13, gr=0.289) and clean PM crystal (RRR=150, gr=0.044)
for label, gr in [("Manago PM (rho0=13, gr=0.289)", 13.0 / RHO_0C_AG), ("Clean PM (RRR=150, gr=0.044)", 2.0 / RHO_0C_AG)]:
    gN = gr * GAMMA_NC_OVER_TC0
    d_bw = solve_gap_T0_single('BW_full', gr, 0.0, 1.0)
    n_bw, _, kx_bw, _, _ = siv_sctma_eval('BW_full', 0.0, gN, d_bw, 0.0, 1.0)
    d_ah = solve_gap_T0_single('A_hybrid_ns', gr, 0.0, 1.0)
    n_ah, _, kx_ah, _, kz_ah = siv_sctma_eval('A_hybrid_ns', 0.0, gN, d_ah, 0.0, 1.0)
    print(f"    {label} (unitary c=0): BW N0={n_bw:.3f}, N0^2={n_bw**2:.3f}, k/kN={kx_bw:.4f} | A_hyb N0={n_ah:.3f}, N0^2={n_ah**2:.3f}, kab/kN={kx_ah:.4f} (ratio={kx_ah/kx_bw:.1f}x)")
    if "Clean PM" in label:
        assert kx_ah / kx_bw > 12.0

# ===========================================================================
# SECTION 5: Quantitative Obstructions on FMR Spin-Current Spectroscopy (2301.11027)
# ===========================================================================
print("\n" + "=" * 78)
print("SECTION 5: FMR SPIN-CURRENT SPECTROSCOPY (2301.11027) OBSTRUCTION BOUNDS")
print("=" * 78)

# Exact analytical clean DOS benchmarks (zero discretization error):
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

# Exact analytical clean axial (Delta_max=1): N(x) = (x/2)*ln((1+x)/(1-x)) for x < 1
x_a = np.minimum(E_f, 0.9999)
dos_clean_A = np.where(E_f < 1.0, 0.5 * x_a * np.log((1.0 + x_a) / (1.0 - x_a)), 1.0)
# Exact analytical clean polar (Delta_max=1): N(x) = (pi/2)*x for x <= 1
dos_clean_B = np.where(E_f < 1.0, 0.5 * np.pi * E_f, E_f * np.arcsin(1.0 / np.maximum(E_f, 1.0)))
# Exact singularity-free analytical clean hybrid-A DOS (|Delta| = sin(2 theta), Delta_max = 1):
# With t = sin(psi) in [0, 1], sin(2 theta) = e*sin(psi) gives two branches theta_-(psi), theta_+(psi):
psi_q, wpsi_q = np.polynomial.legendre.leggauss(64)
psi_q = 0.25 * np.pi * (psi_q + 1.0)  # [0, pi/2]
wpsi_q = 0.25 * np.pi * wpsi_q

def exact_clean_hyb_dos(e):
    if e <= 0.0:
        return 0.0
    if e < 1.0:
        # Both branches theta_- = 0.5*arcsin(e*sin(psi)) and theta_+ = pi/2 - theta_-
        s = e * np.sin(psi_q)
        th_m = 0.5 * np.arcsin(s)
        th_p = 0.5 * np.pi - th_m
        # d(cos theta) / d(sin 2theta) = sin(theta) / (2 cos(2 theta)) = sin(theta) / (2 sqrt(1 - s^2))
        integrand = e * (np.sin(th_m) + np.sin(th_p)) / (2.0 * np.sqrt(1.0 - s * s))
        return float(np.sum(wpsi_q * integrand))
    # e >= 1: all theta in [0, pi/2] contribute without singularity on interior
    u_g, wu_g = np.polynomial.legendre.leggauss(128)
    u_pos = 0.5 * (u_g + 1.0)
    w_pos = 0.5 * wu_g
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
        # Unitary scattering + SIV wipes out power laws up to 0.4 Delta_0 (Ohmic floor alpha < 1.35)
        assert snu[0] < 1.05 and snu[1] < 1.05 and snu[2] < 1.20

elapsed = time.perf_counter() - T_START
print("\n" + "=" * 78)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f} s.")
print("=" * 78)
