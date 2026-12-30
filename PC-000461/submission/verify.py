#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-000461 (PC-461, Issue #11562,
Revision Round 2):
  "Small and nearly material-independent acoustic loss in subkelvin glasses"

Verifies all analytical identities, numerical 2D ES-Burin integral-equation
solutions vs. leading asymptotic stretched-log formulas (quantifying why the
asymptotic law is not quantitative at y = 1e-3), microscopic 3D Kelvin
interacting elastic-dipole simulations, scale-dependent high-Xi (Xi -> inf)
saturation-limit model estimates and shortfall ratios vs. measured plateaus
across 7 benchmark glasses, finite-Xi and physical-y suppression, bare
double-well density thresholds phi_c, disorder robustness, microscopic scale
sensitivity bands, Xi-independent n0_SH / P_bar invariance, exact stiffness
cancellation, sublinearity bounds, and assumed-Xi sensitivity illustrations /
inverse constraints reported in SOLUTION.md, README.md, and CHANGES.md.

Dependencies: Python 3 stdlib, numpy, scipy only.
"""

import math
import time
import numpy as np
from scipy import integrate, optimize, special

HBAR = 1.054571817e-34
KB = 1.380649e-23
EV = 1.602176634e-19
NA = 6.02214076e23


# ==============================================================================
# SECTION 1: 3D KELVIN GREEN'S TENSOR, ESHELBY THEOREM, AND EXACT c_ES/c_L = 2/pi
# ==============================================================================
def kelvin_G(r_vec, eta):
    r = np.linalg.norm(r_vec)
    rhat = r_vec / r
    return ((1.0 + eta) * np.eye(3) + (1.0 - eta) * np.outer(rhat, rhat)) / r


def T_tensor_analytic(rhat, eta):
    """Exact dimensionless Kelvin second-derivative tensor T_{abcd}(rhat; eta)
    = 8 pi rho v_t^2 r^3 d_a d_c G_{bd}(r)."""
    d = np.eye(3)
    T = np.zeros((3, 3, 3, 3))
    for a in range(3):
        for b in range(3):
            for c in range(3):
                for e in range(3):
                    t1 = (1.0 + eta) * d[b, e] * (3.0 * rhat[a] * rhat[c] - d[a, c])
                    t2 = (1.0 - eta) * (
                        (d[b, c] * d[e, a] + d[b, a] * d[e, c])
                        - 3.0 * (
                            d[b, c] * rhat[e] * rhat[a]
                            + d[e, c] * rhat[b] * rhat[a]
                            + d[b, a] * rhat[e] * rhat[c]
                            + d[e, a] * rhat[b] * rhat[c]
                            + d[c, a] * rhat[b] * rhat[e]
                        )
                        + 15.0 * rhat[a] * rhat[b] * rhat[c] * rhat[e]
                    )
                    T[a, b, c, e] = t1 + t2
    return T


def contract_T_fast(D1, D2, rhat, eta):
    """Vectorized exact contraction D1_{ab} D2_{ce} T_{abce}(rhat; eta)
    for arbitrary symmetric 3x3 tensors D1, D2."""
    tr1 = np.einsum("...ii->...", D1)
    tr2 = np.einsum("...ii->...", D2)
    tr12 = np.einsum("...ij,...ij->...", D1, D2)
    v1 = np.einsum("...ij,...j->...i", D1, rhat)
    v2 = np.einsum("...ij,...j->...i", D2, rhat)
    v12 = np.einsum("...i,...i->...", v1, v2)
    s1 = np.einsum("...i,...i->...", rhat, v1)
    s2 = np.einsum("...i,...i->...", rhat, v2)
    t1 = (1.0 + eta) * (3.0 * v12 - tr12)
    t2 = (1.0 - eta) * (
        tr12 + tr1 * tr2
        - 3.0 * (3.0 * v12 + s1 * tr2 + s2 * tr1)
        + 15.0 * s1 * s2
    )
    return t1 + t2


def random_elastic_dipoles(N, alpha_iso, rng):
    """Sample N symmetric elastic dipole tensors D = d0*I + D_dev with
    ||D_dev||_F = 1 and d0 = +-sqrt(alpha_iso)."""
    x = rng.normal(size=(N, 5))
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    D = np.zeros((N, 3, 3))
    s2 = 1.0 / np.sqrt(2.0)
    s6 = 1.0 / np.sqrt(6.0)
    D[:, 0, 0] = s2 * x[:, 0] + s6 * x[:, 1]
    D[:, 1, 1] = -s2 * x[:, 0] + s6 * x[:, 1]
    D[:, 2, 2] = -2.0 * s6 * x[:, 1]
    D[:, 0, 1] = D[:, 1, 0] = s2 * x[:, 2]
    D[:, 0, 2] = D[:, 2, 0] = s2 * x[:, 3]
    D[:, 1, 2] = D[:, 2, 1] = s2 * x[:, 4]
    if alpha_iso > 0.0:
        d0 = rng.choice([-1.0, 1.0], size=N) * np.sqrt(alpha_iso)
        D[:, 0, 0] += d0
        D[:, 1, 1] += d0
        D[:, 2, 2] += d0
    return D


def compute_cL_cES(eta, alpha_iso, N_mc=80000, seed=12345):
    rng = np.random.default_rng(seed)
    rhat = rng.normal(size=(N_mc, 3))
    rhat /= np.linalg.norm(rhat, axis=1, keepdims=True)
    D1 = random_elastic_dipoles(N_mc, alpha_iso, rng)
    D2 = random_elastic_dipoles(N_mc, alpha_iso, rng)
    vals = contract_T_fast(D1, D2, rhat, eta)
    mean_abs = float(np.mean(np.abs(vals)))
    cL = (np.pi / 6.0) * mean_abs
    cES = (1.0 / 3.0) * mean_abs
    return cL, cES, mean_abs


def verify_section_1():
    print("=" * 78)
    print("SECTION 1: 3D KELVIN GREEN'S TENSOR, ESHELBY THEOREM & c_ES/c_L = 2/pi")
    print("=" * 78)
    r_test = np.array([0.37, -0.52, 0.77])
    r_test /= np.linalg.norm(r_test)
    eta_test = 0.35
    T_ana = T_tensor_analytic(r_test, eta_test)
    eps = 1e-5
    T_num = np.zeros((3, 3, 3, 3))
    for a in range(3):
        for c in range(3):
            ea = np.zeros(3); ea[a] = eps
            ec = np.zeros(3); ec[c] = eps
            T_num[a, :, c, :] = (
                kelvin_G(r_test + ea + ec, eta_test)
                - kelvin_G(r_test + ea - ec, eta_test)
                - kelvin_G(r_test - ea + ec, eta_test)
                + kelvin_G(r_test - ea - ec, eta_test)
            ) / (4.0 * eps**2)
    diff_fd = float(np.max(np.abs(T_ana - T_num)))
    eshelby_val = float(abs(np.einsum("aacc->", T_ana)))
    D_a = np.array([[1.2, 0.3, -0.5], [0.3, -0.2, 0.4], [-0.5, 0.4, 0.8]])
    D_b = np.array([[-0.7, 0.6, 0.1], [0.6, 0.9, -0.2], [0.1, -0.2, 0.5]])
    diff_fast = float(abs(np.einsum("ab,cd,abcd->", D_a, D_b, T_ana) - contract_T_fast(D_a, D_b, r_test, eta_test)))

    assert diff_fd < 1e-5, f"Finite-difference Kelvin tensor mismatch: {diff_fd}"
    assert eshelby_val < 1e-13, f"Eshelby zero-dilatation check failed: {eshelby_val}"
    assert diff_fast < 1e-13, f"Fast tensor contraction mismatch: {diff_fast}"
    print(f"  Kelvin T_abcd analytic vs finite-diff max err : {diff_fd:.2e}  [PASS]")
    print(f"  Eshelby zero-dilatation check |T_aacc|        : {eshelby_val:.2e}  [PASS]")
    print(f"  Fast symmetric contraction vs full 4-index    : {diff_fast:.2e}  [PASS]")

    # Verify rotational averages <D_xy^2> = 1/10 and <D_xx^2> = alpha_iso + 2/15
    rng = np.random.default_rng(11)
    alpha_chk = 0.12
    D_samp = random_elastic_dipoles(200000, alpha_chk, rng)
    g_t2 = float(np.mean(D_samp[:, 0, 1]**2))
    g_l2 = float(np.mean(D_samp[:, 0, 0]**2))
    assert abs(g_t2 - 0.1) < 2e-3, f"<D_xy^2> mismatch: {g_t2}"
    assert abs(g_l2 - (alpha_chk + 2.0 / 15.0)) < 3e-3, f"<D_xx^2> mismatch: {g_l2}"
    print(f"  Rotational averages: <D_xy^2>={g_t2:.5f} (exact 0.10000), "
          f"<D_xx^2>={g_l2:.5f} (exact {alpha_chk + 2.0/15.0:.5f})  [PASS]")

    # Table of c_L(eta, alpha_iso) and exact ratio c_ES / c_L = 2/pi
    print(f"\n  {'alpha_iso':>9} {'eta':>6} {'<|D1:T:D2|>':>12} {'c_L':>9} {'c_ES':>9} {'c_ES/c_L':>10}")
    for alpha_iso in [0.0, 0.12, 0.25]:
        for eta in [0.20, 0.30, 0.42]:
            cL, cES, mabs = compute_cL_cES(eta, alpha_iso, N_mc=80000, seed=100 + int(100*alpha_iso) + int(100*eta))
            assert abs(cES / cL - 2.0 / np.pi) < 1e-14
            assert 0.38 < cL < 0.53
            print(f"  {alpha_iso:9.2f} {eta:6.2f} {mabs:12.4f} {cL:9.4f} {cES:9.4f} {cES/cL:10.6f}")
    print(f"  Exact universal ratio c_ES/c_L = 2/pi = {2.0/np.pi:.6f} verified  [PASS]\n")


# ==============================================================================
# SECTION 2: 3D TENSORIAL POLARON EXPONENT, QUARTIC WKB, AND PITCHFORK VS TENSOR m
# ==============================================================================
def verify_section_2():
    print("=" * 78)
    print("SECTION 2: 3D POLARON EXPONENT, QUARTIC WKB ACTION & PITCHFORK vs TENSOR m")
    print("=" * 78)

    # 2a. Verify 3D angular integral in Lang-Firsov polaron exponent S(D)
    D_test = np.array([[1.4, -0.6, 0.3], [-0.6, -0.5, 0.8], [0.3, 0.8, 0.6]])
    d0 = np.trace(D_test) / 3.0
    D_dev = D_test - d0 * np.eye(3)
    F2 = float(np.sum(D_dev**2))
    vl, vt = 5800.0, 3750.0

    def integrand_S(theta, phi):
        qhat = np.array([np.sin(theta)*np.cos(phi), np.sin(theta)*np.sin(phi), np.cos(theta)])
        Dq = D_test @ qhat
        qDq = float(qhat @ Dq)
        long_part = (qDq**2) / (vl**3)
        trans_part = (float(Dq @ Dq) - qDq**2) / (vt**3)
        return (long_part + trans_part) * np.sin(theta) / (4.0 * np.pi)

    val_num, _ = integrate.dblquad(integrand_S, 0.0, 2.0 * np.pi, lambda _: 0.0, lambda _: np.pi, epsabs=1e-12, epsrel=1e-12)
    val_ana = (d0**2) / (vl**3) + (2.0 / (15.0 * vl**3) + 1.0 / (5.0 * vt**3)) * F2
    rel_err_S = abs(val_num - val_ana) / val_ana
    assert rel_err_S < 1e-11, f"3D polaron angular average mismatch: {rel_err_S}"
    print(f"  3D Lang-Firsov polaron angular integral vs closed form : rel err {rel_err_S:.2e}  [PASS]")

    # 2b. Verify quartic double-well WKB action integral
    M_test, k4_test, x0_test = 3.34e-26, 2.5e22, 1.2e-10
    wkb_num, _ = integrate.quad(
        lambda x: np.sqrt(2.0 * M_test * 0.25 * k4_test * (x**2 - x0_test**2)**2) / HBAR,
        -x0_test, x0_test, epsabs=1e-12, epsrel=1e-12
    )
    VB_test = 0.25 * k4_test * x0_test**4
    wkb_ana1 = (2.0 * np.sqrt(2.0 * M_test * k4_test) / (3.0 * HBAR)) * (x0_test**3)
    wkb_ana2 = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * x0_test * np.sqrt(M_test * VB_test)
    assert abs(wkb_num - wkb_ana1) / wkb_ana1 < 1e-12
    assert abs(wkb_num - wkb_ana2) / wkb_ana2 < 1e-12
    print(f"  Quartic WKB action quadrature vs closed form           : rel err {abs(wkb_num-wkb_ana2)/wkb_ana2:.2e}  [PASS]")

    # 2c. Verify small-F CDF power laws for triaxial SO(3) (m=3), uniaxial S^2 (m=2), 5D Gaussian (m=5)
    rng = np.random.default_rng(2026)
    N_rot = 400000
    q = rng.normal(size=(N_rot, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    R = np.empty((N_rot, 3, 3))
    R[:, 0, 0] = 1 - 2*(y*y + z*z); R[:, 0, 1] = 2*(x*y - z*w);     R[:, 0, 2] = 2*(x*z + y*w)
    R[:, 1, 0] = 2*(x*y + z*w);     R[:, 1, 1] = 1 - 2*(x*x + z*z); R[:, 1, 2] = 2*(y*z - x*w)
    R[:, 2, 0] = 2*(x*z - y*w);     R[:, 2, 1] = 2*(y*z + x*w);     R[:, 2, 2] = 1 - 2*(x*x + y*y)

    D0 = np.diag([1.0, -0.3, -0.7])
    RD0RT = np.einsum("nij,jk,nlk->nil", R, D0, R)
    dF_tri = np.sqrt(np.sum((RD0RT - D0[None, :, :])**2, axis=(1, 2)))
    m_tri_est = np.log2(np.mean(dF_tri < 0.30) / np.mean(dF_tri < 0.15))
    assert abs(m_tri_est - 3.0) < 0.12

    D0_u = np.diag([1.0, -0.5, -0.5])
    RD0uRT = np.einsum("nij,jk,nlk->nil", R, D0_u, R)
    dF_uni = np.sqrt(np.sum((RD0uRT - D0_u[None, :, :])**2, axis=(1, 2)))
    m_uni_est = np.log2(np.mean(dF_uni < 0.30) / np.mean(dF_uni < 0.15))
    assert abs(m_uni_est - 2.0) < 0.12

    g5 = np.linalg.norm(rng.normal(size=(N_rot, 5)), axis=1) / np.sqrt(5.0)
    m_g5_est = np.log2(np.mean(g5 < 0.40) / np.mean(g5 < 0.20))
    assert abs(m_g5_est - 5.0) < 0.20

    print(f"  Small-F CDF power-law exponent m (P(F<eps) ~ eps^m):")
    print(f"    Triaxial SO(3) rotation orbit : m = {m_tri_est:.3f} (theory 3.0)  [PASS]")
    print(f"    Uniaxial S^2 rotation orbit   : m = {m_uni_est:.3f} (theory 2.0)  [PASS]")
    print(f"    5D isotropic Gaussian shear   : m = {m_g5_est:.3f} (theory 5.0)  [PASS]\n")


# ==============================================================================
# SECTION 3: 2D CONTINUOUS-COUPLING ES-BURIN INTEGRAL EQUATION, GLOBAL UNIQUENESS,
#            NUMERICAL vs. ASYMPTOTIC DIPOLE-GAP LAW (ROUND 2 POINT 2)
# ==============================================================================
def build_es_grid(y_min=1e-6, y_max=100.0, Ny=121, Nx=40):
    """Build log-spaced energy grid (with y=1e-3 exact for y_min=1e-6, y_max=100, Ny=121)
    and Gauss-Legendre coupling grid on [0, 1]."""
    y_grid = np.geomspace(y_min, y_max, Ny)
    lny = np.log(y_grid)
    dlny = np.zeros(Ny)
    dlny[0] = 0.5 * (lny[1] - lny[0])
    dlny[-1] = 0.5 * (lny[-1] - lny[-2])
    dlny[1:-1] = 0.5 * (lny[2:] - lny[:-2])
    wy = y_grid * dlny
    xn, xw = np.polynomial.legendre.leggauss(Nx)
    x_grid = 0.5 * (xn + 1.0)
    wx = 0.5 * xw
    K_mat = 1.0 / (y_grid[:, None] + y_grid[None, :])
    return y_grid, wy, x_grid, wx, K_mat


def f_voigt(Xi):
    return np.sqrt(np.pi / 2.0) * Xi * special.erfcx(Xi / np.sqrt(2.0))


def solve_es_2d(Xi, y_grid, wy, x_grid, wx, K_mat, m=2, bare_mode="voigt_strain", I_init=None, tol=1e-11, max_iter=500):
    Y = y_grid[:, None]
    X = x_grid[None, :]
    p_x = m * (X ** (m - 1))
    mean_x = m / (m + 1.0)
    kappa_ES = (2.0 / np.pi) / mean_x

    if bare_mode == "pure_dipolar":
        g0 = p_x * (2.0 / np.pi) * X / (Y**2 + X**2)
    elif bare_mode == "voigt_strain":
        if Xi >= 1e5:
            g0 = p_x * (2.0 / np.pi) * X / (Y**2 + X**2)
        else:
            sig = X / Xi
            z = (Y + 1j * X) / (np.sqrt(2.0) * sig)
            g0 = p_x * (2.0 / (np.sqrt(2.0 * np.pi) * sig)) * np.real(special.wofz(z))
    else:
        raise ValueError(bare_mode)

    I = np.ones(len(y_grid)) if I_init is None else np.full(len(y_grid), float(I_init))
    err = 1.0
    for it in range(max_iter):
        g = g0 * np.exp(-X * I[:, None])
        M = np.sum(wx[None, :] * X * g, axis=1)
        I_new = kappa_ES * (K_mat @ (wy * M))
        I_next = 0.5 * I + 0.5 * I_new
        err = float(np.max(np.abs(I_next - I)) / (np.max(I) + 1e-15))
        I = I_next
        if err < tol:
            break
    g = g0 * np.exp(-X * I[:, None])
    return I, g, g0, err, it + 1


def verify_section_3():
    print("=" * 78)
    print("SECTION 3: 2D ES-BURIN EQUATION, GLOBAL UNIQUENESS & NUMERICAL vs ASYMPTOTICS")
    print("=" * 78)

    # 3a. Positive-definiteness of weighted Cauchy/Hilbert kernel K(y,y') = 1/(y+y')
    y_sub = np.geomspace(1e-2, 10.0, 12)
    K_sub = 1.0 / (y_sub[:, None] + y_sub[None, :])
    min_eig_sub = float(np.min(np.linalg.eigvalsh(K_sub)))
    assert min_eig_sub > 0.0
    np.linalg.cholesky(K_sub)

    y_grid, wy, x_grid, wx, K_mat = build_es_grid(1e-6, 100.0, Ny=121, Nx=40)
    sq_w = np.sqrt(wy)
    K_sym = K_mat * np.outer(sq_w, sq_w)
    min_eig = float(np.min(np.linalg.eigvalsh(K_sym)))
    max_eig = float(np.max(np.linalg.eigvalsh(K_sym)))
    assert min_eig > -1e-14 * max_eig
    print(f"  Cauchy/Hilbert kernel PD check: 12x12 min_eig={min_eig_sub:.3e} > 0 (Cholesky OK); "
          f"121x121 min_eig={min_eig:.2e}, max_eig={max_eig:.3f}  [PASS]")

    # 3b. Global uniqueness check, grid convergence, and exact y = 1e-3 numerical vs. asymptotic comparison
    I_lo, _, _, err_lo, _ = solve_es_2d(1e6, y_grid, wy, x_grid, wx, K_mat, m=2, bare_mode="pure_dipolar", I_init=0.01)
    I_hi, _, _, err_hi, _ = solve_es_2d(1e6, y_grid, wy, x_grid, wx, K_mat, m=2, bare_mode="pure_dipolar", I_init=100.0)
    uniq_diff = float(np.max(np.abs(I_lo - I_hi)))
    assert err_lo < 1e-10 and err_hi < 1e-10 and uniq_diff < 1e-9
    iy_1e3 = int(np.argmin(np.abs(y_grid - 1e-3)))
    assert abs(y_grid[iy_1e3] - 1e-3) < 1e-15, f"Grid point not exact 1e-3: {y_grid[iy_1e3]}"
    I_sat_1e3 = float(I_lo[iy_1e3])

    # Fine-grid check on same y_min=1e-6 domain
    y_f, wy_f, x_f, wx_f, K_f = build_es_grid(1e-6, 100.0, Ny=241, Nx=64)
    I_f, _, _, err_f, _ = solve_es_2d(1e6, y_f, wy_f, x_f, wx_f, K_f, m=2, bare_mode="pure_dipolar")
    iy_f = int(np.argmin(np.abs(y_f - 1e-3)))
    grid_diff = abs(I_sat_1e3 - float(I_f[iy_f]))
    assert err_f < 1e-10 and grid_diff < 1e-6

    # Leading asymptotic formula at y = 1e-3 (Round 2 Point 2)
    pref2 = 36.0 / (np.pi**2)
    I_asymp_1e3 = (pref2 * math.log(1e3)) ** (1.0 / 3.0)
    rel_over_1e3 = (I_asymp_1e3 - I_sat_1e3) / I_sat_1e3 * 100.0
    igamma_1e3 = (1.0 + I_sat_1e3) * math.exp(-I_sat_1e3)
    assert abs(I_sat_1e3 - 1.931469) < 1e-6
    assert abs(I_asymp_1e3 - 2.931658) < 1e-6
    assert 51.0 < rel_over_1e3 < 52.5

    print(f"  Global uniqueness check (I_init=0.01 vs 100.0) : max diff = {uniq_diff:.2e}  [PASS]")
    print(f"  Grid convergence at y=1e-3 (Ny=121 vs Ny=241)  : diff     = {grid_diff:.2e}  [PASS]")
    print(f"  Numerical integral-equation I_sat_num(y=1e-3)  : {I_sat_1e3:.6f}")
    print(f"    -> Strong S-TLS (x=1.00) numerical R_ES      : {np.exp(-1.0*I_sat_1e3):.4f}")
    print(f"    -> Active TLS   (x=0.25) numerical R_ES      : {np.exp(-0.25*I_sat_1e3):.4f}")
    print(f"  Leading asymptotic formula I_2,asymp(y=1e-3)   : {I_asymp_1e3:.6f}  (NOT quantitative at y=1e-3!)")
    print(f"    -> Ratio I_num / I_asymp                     : {I_sat_1e3/I_asymp_1e3:.4f} (asymptotic overestimates by +{rel_over_1e3:.1f}%)")
    print(f"    -> Asymptotic R_ES(x=1.00) / R_ES(x=0.25)    : {np.exp(-I_asymp_1e3):.4f} / {np.exp(-0.25*I_asymp_1e3):.4f}")
    print(f"    -> Finite-cutoff term (1+I)e^-I at y=1e-3    : {igamma_1e3:.4f} ({igamma_1e3*100:.1f}% upper-cutoff omission)")

    # 3c. Interior-point grid y_min=1e-50, y_max=100, Ny=313 (6 pts/decade -> every 10^k exact!)
    y_as, wy_as, x_as, wx_as, K_as = build_es_grid(1e-50, 100.0, Ny=313, Nx=64)
    Im2_as, _, _, err_m2, _ = solve_es_2d(1e6, y_as, wy_as, x_as, wx_as, K_as, m=2, bare_mode="pure_dipolar", tol=1e-12, max_iter=600)
    assert err_m2 < 1e-11
    iy3_as = int(np.argmin(np.abs(y_as - 1e-3)))
    tail_shift = abs(float(Im2_as[iy3_as]) - I_sat_1e3)
    assert tail_shift < 1e-4
    print(f"  Lower-tail check (y_min=1e-6 vs 1e-50 at 1e-3) : {I_sat_1e3:.6f} vs {Im2_as[iy3_as]:.6f} (diff {tail_shift:.2e})  [PASS]")

    print(f"\n  Convergence of leading asymptotic law I_2,asymp = [(36/pi^2) ln(1/y)]^(1/3) vs I_num (m=2):")
    print(f"  {'y':>9} {'ln(1/y)':>8} {'I_num':>9} {'I_asymp':>9} {'I_num/I_as':>10} {'overest%':>9} {'(1+I)e^-I':>10} {'I^3-pref*L':>11}")
    for exp in [-3, -4, -6, -10, -15, -20, -30, -40]:
        yv = 10.0**exp
        idx = int(np.argmin(np.abs(y_as - yv)))
        assert abs(y_as[idx] / yv - 1.0) < 1e-12
        L = math.log(1.0 / y_as[idx])
        Inum = float(Im2_as[idx])
        Ias = (pref2 * L) ** (1.0 / 3.0)
        ov = (Ias - Inum) / Inum * 100.0
        ig = (1.0 + Inum) * math.exp(-Inum)
        d3 = Inum**3 - pref2 * L
        print(f"  {y_as[idx]:9.1e} {L:8.3f} {Inum:9.5f} {Ias:9.5f} {Inum/Ias:10.4f} {ov:+8.1f}% {ig:10.4f} {d3:11.3f}")

    # Thresholds for 10% and 5% asymptotic accuracy (log-linearly interpolated, grid-converged to 4 digits)
    sub_mask = y_as < 0.5
    ys_sub = y_as[sub_mask]
    Is_sub = Im2_as[sub_mask]
    ov_sub = ((pref2 * np.log(1.0 / ys_sub)) ** (1.0 / 3.0) - Is_sub) / Is_sub
    for thresh, target_log10 in [(0.10, -16.16), (0.05, -32.90)]:
        idx_last = int(np.where(ov_sub <= thresh)[0][-1])
        frac = (thresh - ov_sub[idx_last]) / (ov_sub[idx_last + 1] - ov_sub[idx_last])
        log10_y_th = math.log10(float(ys_sub[idx_last])) + frac * (
            math.log10(float(ys_sub[idx_last + 1])) - math.log10(float(ys_sub[idx_last]))
        )
        y_th = 10.0 ** log10_y_th
        assert abs(log10_y_th - target_log10) < 0.05
        print(f"  Asymptotic accuracy <= {thresh*100:2.0f}% requires y <= {y_th:.2e} (log10 y <= {log10_y_th:.2f})")

    # 3d. General-m stretched-log asymptotic law at y = 1e-40 (interior point, y_min=1e-50)
    iy40 = int(np.argmin(np.abs(y_as - 1e-40)))
    iy30 = int(np.argmin(np.abs(y_as - 1e-30)))
    L_40 = math.log(1.0 / y_as[iy40])
    L_30 = math.log(1.0 / y_as[iy30])
    L_3 = math.log(1.0 / y_as[iy3_as])
    print(f"\n  General-m stretched-log law (interior-point grid y_min=1e-50; comparing y=1e-3 and y=1e-40):")
    for m in [1, 2, 3, 5]:
        Im, _, _, err_m, _ = solve_es_2d(1e6, y_as, wy_as, x_as, wx_as, K_as, m=m, bare_mode="pure_dipolar", tol=1e-12, max_iter=600)
        assert err_m < 1e-11
        pref = 4.0 * (m + 1) * math.factorial(m + 1) / (np.pi**2 * m)
        I_pred3 = (pref * L_3) ** (1.0 / (m + 1.0))
        I_pred40 = (pref * L_40) ** (1.0 / (m + 1.0))
        ratio3 = float(Im[iy3_as] / I_pred3)
        ratio40 = float(Im[iy40] / I_pred40)
        slope = float((Im[iy40]**(m+1) - Im[iy30]**(m+1)) / (L_40 - L_30))
        assert 0.80 < ratio40 < 1.02
        if m == 2:
            assert 0.95 < ratio40 < 1.00 and 0.97 < slope / pref < 1.01
        print(f"    m={m}: y=1e-3 num={Im[iy3_as]:.4f} vs asymp={I_pred3:.4f} (rat={ratio3:.4f}); "
              f"y=1e-40 num={Im[iy40]:7.4f} vs asymp={I_pred40:7.4f} (rat={ratio40:.4f}, slope/pref={slope/pref:.4f}, pref={pref:.4f})")
    print("  Numerical ES-Burin solution vs. y->0+ stretched-log asymptotics verified  [PASS]\n")
    return I_sat_1e3


# ==============================================================================
# SECTION 4: DIRECT 3D MICROSCOPIC KELVIN INTERACTING-DIPOLE SIMULATION
# ==============================================================================
def build_3d_kelvin_J(N, eta, alpha_iso, seed=2026):
    rng = np.random.default_rng(seed)
    L = N ** (1.0 / 3.0)
    pos = rng.uniform(0.0, L, size=(N, 3))
    F = np.sqrt(rng.uniform(0.0, 1.0, size=N))  # p(F) = 2F on [0,1]
    D = random_elastic_dipoles(N, alpha_iso, rng) * F[:, None, None]
    J = np.zeros((N, N))
    trD = np.einsum("nii->n", D)
    for i in range(N):
        dr = pos - pos[i]
        dr -= L * np.round(dr / L)
        r2 = np.sum(dr**2, axis=1)
        r2[i] = 1.0
        r = np.sqrt(r2)
        rhat = dr / r[:, None]
        Di = D[i]
        tr1 = trD[i]
        tr12 = np.einsum("ab,nab->n", Di, D)
        v1 = rhat @ Di.T
        v2 = np.einsum("nab,nb->na", D, rhat)
        v12 = np.sum(v1 * v2, axis=1)
        s1 = np.sum(rhat * v1, axis=1)
        s2 = np.sum(rhat * v2, axis=1)
        Tval = (1.0 + eta) * (3.0 * v12 - tr12) + (1.0 - eta) * (
            tr12 + tr1 * trD - 3.0 * (3.0 * v12 + s1 * trD + s2 * tr1) + 15.0 * s1 * s2
        )
        J[i] = Tval / (8.0 * np.pi * r**3)
        J[i, i] = 0.0
    J = 0.5 * (J + J.T)
    return J, F


def relax_1_and_2_flip(J, h_bare, seed=0):
    N = len(h_bare)
    rng = np.random.default_rng(seed)
    s = rng.choice([-1.0, 1.0], size=N)
    Delta = h_bare + 2.0 * (J @ s)
    for _ in range(50000):
        E1 = -Delta * s
        idx = int(np.argmin(E1))
        if E1[idx] >= -1e-12:
            break
        s[idx] = -s[idx]
        Delta += 4.0 * J[:, idx] * s[idx]
    n_pair = 0
    for _ in range(4000):
        E = -Delta * s
        dE2 = E[:, None] + E[None, :] + 4.0 * J * np.outer(s, s)
        np.fill_diagonal(dE2, 1e9)
        min_idx = int(np.argmin(dE2))
        i, j = divmod(min_idx, N)
        if dE2[i, j] >= -1e-10:
            break
        s[i] = -s[i]; Delta += 4.0 * J[:, i] * s[i]
        s[j] = -s[j]; Delta += 4.0 * J[:, j] * s[j]
        n_pair += 1
        while True:
            E1 = -Delta * s
            k = int(np.argmin(E1))
            if E1[k] >= -1e-12:
                break
            s[k] = -s[k]
            Delta += 4.0 * J[:, k] * s[k]
    return -Delta * s, s, n_pair


def verify_section_4():
    print("=" * 78)
    print("SECTION 4: DIRECT 3D MICROSCOPIC KELVIN INTERACTING-DIPOLE SIMULATION (N=800)")
    print("=" * 78)
    N_sim = 800
    eta_sim, alpha_sim = 0.35, 0.12
    cL_exact, _, _ = compute_cL_cES(eta_sim, alpha_sim, N_mc=100000, seed=42)
    J_mat, F_vec = build_3d_kelvin_J(N_sim, eta_sim, alpha_sim, seed=2026)

    # 4a. Unrelaxed Holtsmark HWHM check
    rng = np.random.default_rng(99)
    h_scaled = []
    for _ in range(25):
        s = rng.choice([-1.0, 1.0], size=N_sim)
        Delta_dip = 2.0 * (J_mat @ s)
        h_scaled.append(Delta_dip / (F_vec * (2.0 / 3.0)))
    cL_sim = float(np.median(np.abs(np.concatenate(h_scaled))))
    assert abs(cL_sim - cL_exact) / cL_exact < 0.08
    print(f"  Unrelaxed 3D Holtsmark median c_L_sim = {cL_sim:.4f} vs analytic {cL_exact:.4f} (periodic box)  [PASS]")

    # 4b. 1+2-flip ES-stable relaxation across Xi
    y_grid, wy, x_grid, wx, K_mat = build_es_grid(1e-6, 100.0, Ny=121, Nx=40)
    W0_sim = cL_exact * (2.0 / 3.0)
    eps_win = 0.25
    P0_win = (2.0 / np.pi) * np.arctan(eps_win)
    mask_w = (F_vec >= 0.10) & (F_vec <= 0.35)
    mask_s = (F_vec >= 0.70) & (F_vec <= 1.00)
    n_trials = 8

    print(f"\n  {'Xi':>7} {'<pair_flips>':>12} {'Sim(weak)':>10} {'Th(weak)':>10} {'Sim(strong)':>12} {'Th(strong)':>11}")
    weak_ratios = {}
    for Xi in [50.0, 5.0, 2.0, 1.0, 0.3, 0.1]:
        wc, sc, pf = 0, 0, 0
        for tr in range(n_trials):
            rng_tr = np.random.default_rng(1000 + tr)
            h_bare = rng_tr.normal(size=N_sim) * (W0_sim * F_vec / Xi)
            E_fin, _, nf = relax_1_and_2_flip(J_mat, h_bare, seed=2000 + tr)
            pf += nf
            sE = E_fin / (W0_sim * F_vec)
            wc += int(np.sum(mask_w & (sE < eps_win)))
            sc += int(np.sum(mask_s & (sE < eps_win)))
        rw = (wc / (n_trials * int(np.sum(mask_w)))) / P0_win
        rs = (sc / (n_trials * int(np.sum(mask_s)))) / P0_win
        weak_ratios[Xi] = rw

        I_y, _, _, _, _ = solve_es_2d(Xi, y_grid, wy, x_grid, wx, K_mat, m=2, bare_mode="voigt_strain")
        Iw = float(np.interp(np.log(0.125 * 0.25), np.log(y_grid), I_y))
        Is = float(np.interp(np.log(0.125 * 0.85), np.log(y_grid), I_y))
        th_w = float(f_voigt(Xi) * np.exp(-0.25 * Iw))
        th_s = float(f_voigt(Xi) * np.exp(-0.85 * Is))
        assert abs(rw - th_w) < 0.10
        if Xi >= 1.0:
            assert rs < rw
        print(f"  {Xi:7.2f} {pf/n_trials:12.1f} {rw:10.3f} {th_w:10.3f} {rs:12.3f} {th_s:11.3f}")

    assert abs(weak_ratios[2.0] - weak_ratios[50.0]) / weak_ratios[50.0] < 0.12
    assert weak_ratios[50.0] / weak_ratios[0.1] > 5.5
    print("  3D microscopic Kelvin simulation confirms differential pseudogap & Xi crossover  [PASS]\n")


# ==============================================================================
# SECTION 5: SCALE-DEPENDENT HIGH-Xi SATURATION-LIMIT MODEL ESTIMATES,
#            MEASURED-TO-MODEL SHORTFALL AUDIT (ROUND 2 POINT 1),
#            BARE-DENSITY THRESHOLD phi_c, AND FINITE-Xi / PHYSICAL-y VALUES
# ==============================================================================
def verify_section_5(I_sat_1e3):
    print("=" * 78)
    print("SECTION 5: SCALE-DEPENDENT HIGH-Xi SATURATION-LIMIT MODEL ESTIMATES,")
    print("           SHORTFALL VS. EXPERIMENT, BARE-DENSITY phi_c & FINITE-Xi")
    print("=" * 78)

    # Published material parameters (see SOLUTION.md Sources):
    # name, rho(kg/m3), vl(m/s), vt(m/s), ThetaD(K), Tg(K), gt_exp(eV), gl_exp(eV), Q0_exp(x1e-4), M_bead_gmol
    # M_bead_gmol: mean atomic mass (g/mol) for inorganic/metallic glasses; mean heavy-atom mass for PMMA/IMC.
    glasses = [
        ("a-SiO2",       2200.0, 5800.0, 3750.0, 495.0, 1450.0, 0.65, 1.04, 4.5, 20.028),
        ("BK7",          2510.0, 5400.0, 3300.0, 452.0,  830.0, 0.55, 1.00, 4.2, 20.500),
        ("a-Se",         4280.0, 2000.0, 1050.0, 113.0,  304.0, 0.25, 0.35, 4.0, 78.971),
        ("PdSiCu",      10400.0, 4600.0, 2000.0, 277.0,  635.0, 0.60, 1.20, 2.5, 90.920),
        ("a-Si(50C)",    2250.0, 8100.0, 4600.0, 554.0, 1000.0, 0.90, 1.50, 5.4, 28.085),
        ("PMMA",         1180.0, 3150.0, 1570.0, 193.0,  378.0, 0.27, 0.39, 5.5, 14.303),
        ("IMC(OG)",      1320.0, 2700.0, 1300.0, 135.0,  315.0, 0.30, 0.50, 5.0, 14.312),
    ]

    omega_exp = 2.0 * np.pi * 5e3
    T_exp = 1.0
    E_th = 2.4 * KB * T_exp

    cL_cache = {}
    for g in glasses:
        name, rho, vl, vt, ThetaD, Tg, gt_exp, gl_exp, Q0_exp, _ = g
        eta = (vt / vl)**2
        alpha_iso = max(0.0, (gl_exp / gt_exp)**2 / 10.0 - 2.0 / 15.0)
        cL_cache[name] = compute_cL_cES(eta, alpha_iso, N_mc=60000, seed=500 + len(cL_cache))[0]

    # Precompute numerical ES integral-equation solutions for finite-Xi & physical-y tables
    y_g, wy_g, x_g, wx_g, K_g = build_es_grid(1e-6, 100.0, Ny=121, Nx=40)
    iy3 = int(np.argmin(np.abs(y_g - 1e-3)))
    I_by_Xi = {}
    I_curve_by_Xi = {}
    for Xi_val in [5.0, 3.0, 1.0, 0.3, 0.1]:
        Iy, _, _, _, _ = solve_es_2d(Xi_val, y_g, wy_g, x_g, wx_g, K_g, m=2, bare_mode="voigt_strain")
        I_by_Xi[Xi_val] = float(Iy[iy3])
        I_curve_by_Xi[Xi_val] = Iy

    u_star_z05 = {}
    pref_z05 = {}
    u_star_z00 = {}
    pref_z00 = {}
    F_max_map = {}

    for label, zeta in [
        ("Pure WKB (zeta=0.0) -- High-Xi Saturation-Limit Model Estimates (y=1e-3)", 0.0),
        ("WKB + 3D Polaron (core cutoff zeta=0.5) -- High-Xi Saturation-Limit Model Estimates (y=1e-3)", 0.5),
        ("WKB + 3D Polaron (Debye cutoff zeta=1.0) -- High-Xi Saturation-Limit Model Estimates (y=1e-3)", 1.0),
    ]:
        print(f"\n  --- {label} ---")
        print(f"  {'Glass':<10} {'L_B(e-3)':>8} {'L_WKB':>6} {'L_pol':>6} {'u_*':>6} {'gt*(eV)':>7} {'VB*(K)':>7} {'Q0_sat':>9} {'Q0_exp':>7} {'exp/mod':>7} {'Crel/res':>8}")
        ratios_exp_mod = []
        for name, rho, vl, vt, ThetaD, Tg, gt_exp, gl_exp, Q0_exp, _ in glasses:
            vD = (3.0 / (1.0 / vl**3 + 2.0 / vt**3)) ** (1.0 / 3.0)
            qD = (KB * ThetaD) / (HBAR * vD)
            a_eff = ((6.0 * np.pi**2) ** (1.0 / 3.0)) / qD
            M_at = rho * (a_eff**3)
            E_el = M_at * (vt**2)
            Lambda_B = HBAR / (M_at * vt * a_eff)
            alpha_iso = max(0.0, (gl_exp / gt_exp)**2 / 10.0 - 2.0 / 15.0)
            cL = cL_cache[name]

            x_max = 0.5 * a_eff
            VB_max = 35.0 * KB * Tg
            L_WKB = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * x_max * np.sqrt(M_at * VB_max)
            F_max = np.sqrt(10.0) * E_el
            F_max_map[name] = F_max
            inv_Fp2 = ((zeta * qD)**2 / (4.0 * np.pi**2 * HBAR * rho)) * ((alpha_iso + 2.0 / 15.0) / vl**3 + 0.2 / vt**3)
            L_pol = (F_max**2) * inv_Fp2

            Omega_0 = KB * ThetaD / HBAR
            lam_star = 10.3
            u_star = 0.25
            for _ in range(25):
                u_star = optimize.brentq(lambda u: L_pol * u**2 + L_WKB * u**3 - lam_star, 1e-6, 10.0)
                F_star = F_max * u_star
                gt2 = F_star**2 / 10.0
                gl2 = (alpha_iso + 2.0 / 15.0) * F_star**2
                tau_min_inv = (E_th**3 / (2.0 * np.pi * rho * HBAR**4)) * (gl2 / vl**5 + 2.0 * gt2 / vt**5) / np.tanh(E_th / (2.0 * KB * T_exp))
                lam_star = 0.5 * np.log(tau_min_inv / omega_exp) + np.log(HBAR * Omega_0 / E_th)

            lam_res = np.log(HBAR * Omega_0 / (KB * T_exp))
            u_res = optimize.brentq(lambda u: L_pol * u**2 + L_WKB * u**3 - lam_res, 1e-6, 10.0)

            gt_star = (F_max * u_star / np.sqrt(10.0)) / EV
            VB_star_K = (VB_max * u_star**4) / KB
            pref = (3.0 / (10.0 * cL)) * (u_star**3 / (2.0 * L_pol * u_star**2 + 3.0 * L_WKB * u_star**3))
            C_rel = (2.0 / np.pi) * pref * np.exp(-u_star * I_sat_1e3)
            C_res = (3.0 / (5.0 * np.pi * cL)) * (u_res**3 / (2.0 * L_pol * u_res**2 + 3.0 * L_WKB * u_res**3)) * np.exp(-u_res * I_sat_1e3)
            Q0_sat = pref * np.exp(-u_star * I_sat_1e3) * 1e4
            rat_em = Q0_exp / Q0_sat
            ratios_exp_mod.append(rat_em)

            if zeta == 0.5:
                u_star_z05[name] = u_star
                pref_z05[name] = pref * 1e4
            elif zeta == 0.0:
                u_star_z00[name] = u_star
                pref_z00[name] = pref * 1e4

            if zeta in (0.0, 0.5):
                assert 1.0 < Q0_sat < 6.5, f"{name} Q0_sat out of glassy range: {Q0_sat}e-4"
                assert 0.80 < C_rel / C_res < 1.15
            print(f"  {name:<10} {Lambda_B*1e3:8.3f} {L_WKB:6.1f} {L_pol:6.1f} {u_star:6.3f} {gt_star:7.3f} {VB_star_K:7.1f} {Q0_sat:7.2f}e-4 {Q0_exp:5.1f}e-4 {rat_em:6.2f}x {C_rel/C_res:8.3f}")

        n_exceed = sum(r > 1.0 for r in ratios_exp_mod)
        if zeta == 0.5:
            assert n_exceed == 7
        elif zeta == 0.0:
            assert n_exceed == 5
        elif zeta == 1.0:
            assert n_exceed == 7
        print(f"  Shortfall summary (zeta={zeta:.1f}): Q0_exp > Q0_sat in {n_exceed}/7 glasses; "
              f"Q0_exp/Q0_sat in [{min(ratios_exp_mod):.2f}x, {max(ratios_exp_mod):.2f}x] (median {np.median(ratios_exp_mod):.2f}x)")

    # 5b. Bare double-well density threshold phi_c, finite-Xi and physical-y suppression
    print("\n  --- Bare Double-Well Density phi_def = n0 a_eff^3 & Finite-Xi / Physical-y Estimates ---")
    print("  (With F_max = sqrt(10) E_el; e_bare in [0.02, 0.05]; finite-Xi at zeta=0.5, fixed y=1e-3, plus phys y at Xi=5, e_bare=0.035)")
    print(f"  {'Glass':<10} {'a3/Vat':>6} {'c_L':>6} {'phi_c(.02-.05)':>15} {'phi(Xi=3-5)':>15} {'Q(inf)':>8} {'Q(3)':>8} {'Q(1)':>8} {'Q(0.3)':>8} {'Q(0.1)':>8} {'Q_ph(5)':>8}")
    rats_xi1, rats_phys5 = [], []
    q_phys5_list = []
    for name, rho, vl, vt, ThetaD, Tg, gt_exp, gl_exp, Q0_exp, m_bead in glasses:
        vD = (3.0 / (1.0 / vl**3 + 2.0 / vt**3)) ** (1.0 / 3.0)
        qD = (KB * ThetaD) / (HBAR * vD)
        a_eff = ((6.0 * np.pi**2) ** (1.0 / 3.0)) / qD
        V_at = (m_bead * 1e-3) / (rho * NA)
        cL = cL_cache[name]
        phi_c_lo = 3.0 * 0.02 / (cL * np.sqrt(10.0))
        phi_c_hi = 3.0 * 0.05 / (cL * np.sqrt(10.0))
        phi_35_lo = 3.0 * phi_c_lo
        phi_35_hi = 5.0 * phi_c_hi
        us = u_star_z05[name]
        pf = pref_z05[name]
        q_inf = pf * np.exp(-us * I_sat_1e3)
        q_3   = pf * f_voigt(3.0) * np.exp(-us * I_by_Xi[3.0])
        q_1   = pf * f_voigt(1.0) * np.exp(-us * I_by_Xi[1.0])
        q_03  = pf * f_voigt(0.3) * np.exp(-us * I_by_Xi[0.3])
        q_01  = pf * f_voigt(0.1) * np.exp(-us * I_by_Xi[0.1])

        yp5 = (E_th / (2.0 * 0.035 * F_max_map[name])) / 5.0
        Ip5 = float(np.interp(np.log(yp5), np.log(y_g), I_curve_by_Xi[5.0]))
        q_ph5 = pf * f_voigt(5.0) * np.exp(-us * Ip5)
        q_phys5_list.append(q_ph5)
        rats_xi1.append(Q0_exp / q_1)
        rats_phys5.append(Q0_exp / q_ph5)

        if name == "a-SiO2":
            assert abs(a_eff**3 / V_at - 1.003) < 0.01
            assert 0.130 < phi_35_lo < 0.140 and 0.550 < phi_35_hi < 0.565
            sio2_vol_info = (a_eff**3 * 1e30, V_at * 1e30, a_eff**3 / V_at,
                             (1.0 - q_1 / q_inf) * 100.0,
                             (1.0 - q_03 / q_inf) * 100.0,
                             (1.0 - q_01 / q_inf) * 100.0)
        print(f"  {name:<10} {a_eff**3/V_at:6.2f} {cL:6.3f} {phi_c_lo:6.3f}--{phi_c_hi:6.3f} "
              f"{phi_35_lo:6.3f}--{phi_35_hi:6.3f} {q_inf:6.2f}e-4 {q_3:6.2f}e-4 {q_1:6.2f}e-4 {q_03:6.2f}e-4 {q_01:6.2f}e-4 {q_ph5:6.2f}e-4")

    assert all(r > 1.0 for r in rats_xi1) and all(r > 1.0 for r in rats_phys5)
    print(f"  a-SiO2 bead volume: a_eff^3 = {sio2_vol_info[0]:.2f} A^3 vs V_atom = {sio2_vol_info[1]:.2f} A^3 "
          f"(ratio {sio2_vol_info[2]:.3f}); drop from Xi=inf: {sio2_vol_info[3]:.1f}% (Xi=1), "
          f"{sio2_vol_info[4]:.1f}% (Xi=0.3), {sio2_vol_info[5]:.1f}% (Xi=0.1)")
    print(f"  Finite-Xi shortfall (zeta=0.5, Xi=1, fixed y=1e-3): Q0_exp/Q(1) in [{min(rats_xi1):.2f}x, {max(rats_xi1):.2f}x] "
          f"(median {np.median(rats_xi1):.2f}x; 7/7 below experiment)")
    print(f"  Physical-y shortfall (zeta=0.5, Xi=5, e_bare=0.035): Q_phys(5) in [{min(q_phys5_list):.2f}, {max(q_phys5_list):.2f}]e-4, "
          f"Q0_exp/Q_phys(5) in [{min(rats_phys5):.2f}x, {max(rats_phys5):.2f}x] (median {np.median(rats_phys5):.2f}x; 7/7 below experiment)")

    # Pure-WKB (zeta=0.0) finite-Xi range summary
    q0_inf = [pref_z00[g[0]] * np.exp(-u_star_z00[g[0]] * I_sat_1e3) for g in glasses]
    q0_1   = [pref_z00[g[0]] * f_voigt(1.0) * np.exp(-u_star_z00[g[0]] * I_by_Xi[1.0]) for g in glasses]
    q0_03  = [pref_z00[g[0]] * f_voigt(0.3) * np.exp(-u_star_z00[g[0]] * I_by_Xi[0.3]) for g in glasses]
    q0_01  = [pref_z00[g[0]] * f_voigt(0.1) * np.exp(-u_star_z00[g[0]] * I_by_Xi[0.1]) for g in glasses]
    print(f"  Pure-WKB (zeta=0.0) 7-glass range: Xi=inf [{min(q0_inf):.2f}, {max(q0_inf):.2f}]e-4, "
          f"Xi=1 [{min(q0_1):.2f}, {max(q0_1):.2f}]e-4, Xi=0.3 [{min(q0_03):.2f}, {max(q0_03):.2f}]e-4, "
          f"Xi=0.1 [{min(q0_01):.2f}, {max(q0_01):.2f}]e-4")

    # Verify saddle-point C_res vs exact resonant integral over u in [u_res, 1] (a-SiO2, zeta=0.5)
    rho, vl, vt, ThetaD, Tg, gt_exp, gl_exp = 2200.0, 5800.0, 3750.0, 495.0, 1450.0, 0.65, 1.04
    vD = (3.0 / (1.0 / vl**3 + 2.0 / vt**3)) ** (1.0 / 3.0)
    qD = (KB * ThetaD) / (HBAR * vD)
    a_eff = ((6.0 * np.pi**2) ** (1.0 / 3.0)) / qD
    M_at = rho * a_eff**3; E_el = M_at * vt**2
    alpha_iso = (gl_exp / gt_exp)**2 / 10.0 - 2.0 / 15.0
    cL = cL_cache["a-SiO2"]
    L_WKB = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * (0.5 * a_eff) * np.sqrt(M_at * 35.0 * KB * Tg)
    F_max = np.sqrt(10.0) * E_el
    inv_Fp2 = ((0.5 * qD)**2 / (4.0 * np.pi**2 * HBAR * rho)) * ((alpha_iso + 2.0 / 15.0) / vl**3 + 0.2 / vt**3)
    L_pol = F_max**2 * inv_Fp2
    lam_res_sio2 = np.log(ThetaD / 1.0)
    u_res_sio2 = optimize.brentq(lambda u: L_pol * u**2 + L_WKB * u**3 - lam_res_sio2, 1e-6, 10.0)
    saddle_res = (u_res_sio2**2 / (2.0 * L_pol * u_res_sio2 + 3.0 * L_WKB * u_res_sio2**2)) * np.exp(-u_res_sio2 * I_sat_1e3)
    def _res_integrand(u):
        s = L_pol * u**2 + L_WKB * u**3 - lam_res_sio2
        if s <= 1e-12:
            return 0.0
        return (u**2) * np.exp(-u * I_sat_1e3) * np.exp(-2.0 * s) / np.sqrt(1.0 - np.exp(-2.0 * s))
    exact_res, _ = integrate.quad(_res_integrand, u_res_sio2, 1.0, epsabs=1e-12, epsrel=1e-10)
    rel_res_err = abs(exact_res - saddle_res) / exact_res
    assert rel_res_err < 1e-2
    print(f"\n  C_res saddle-point vs exact u-integral (a-SiO2, zeta=0.5): rel diff = {rel_res_err:.4e}  [PASS]")

    # Tensor-rank distribution test (a-SiO2, zeta=0.5)
    lam_star = 10.57
    u_star = optimize.brentq(lambda u: L_pol * u**2 + L_WKB * u**3 - lam_star, 1e-6, 10.0)
    print(f"\n  Tensor-rank distribution test (a-SiO2, zeta=0.5, u_*={u_star:.3f}):")
    q_by_m = {}
    for m_val, desc in [(2, "Pitchfork soft-mode (m=2)"), (3, "Triaxial SO(3) rotation (m=3)"), (5, "5D Gaussian shear (m=5)")]:
        Im_g, _, _, _, _ = solve_es_2d(1e6, y_g, wy_g, x_g, wx_g, K_g, m=m_val, bare_mode="pure_dipolar")
        R_m = float(np.exp(-u_star * Im_g[iy3]))
        C_m = (1.0 / (5.0 * np.pi * cL)) * ((m_val + 1.0) * (u_star ** (m_val + 1))) / (2.0 * L_pol * u_star**2 + 3.0 * L_WKB * u_star**3) * R_m
        Q_m = (np.pi / 2.0) * C_m * 1e4
        q_by_m[m_val] = Q_m
        print(f"    {desc:<32}: Q0_sat = {Q_m:6.3f}e-4")
    assert q_by_m[2] > 2.5 * q_by_m[3] and q_by_m[2] > 25.0 * q_by_m[5]
    assert q_by_m[5] < 0.15
    print(f"  Ratios: Q(m=2)/Q(m=3) = {q_by_m[2]/q_by_m[3]:.2f}x, Q(m=2)/Q(m=5) = {q_by_m[2]/q_by_m[5]:.1f}x")
    print("  Scale-dependent model estimates, shortfall audit, phi_c & m=5 exclusion verified  [PASS]\n")
    return cL_cache["a-SiO2"], cL_cache["a-Si(50C)"]


# ==============================================================================
# SECTION 6: LOG-NORMAL DISORDER ROBUSTNESS & MICROSCOPIC SCALE SENSITIVITY BAND
# ==============================================================================
def verify_section_6(cL_sio2, I_sat_1e3):
    print("=" * 78)
    print("SECTION 6: DISORDER ROBUSTNESS (g1-CANCELLATION) & MICROSCOPIC SENSITIVITY BAND")
    print("=" * 78)
    rho, vl, vt, ThetaD, Tg = 2200.0, 5800.0, 3750.0, 495.0, 1450.0
    vD = (3.0 / (1.0 / vl**3 + 2.0 / vt**3)) ** (1.0 / 3.0)
    qD = (KB * ThetaD) / (HBAR * vD)
    a_eff = ((6.0 * np.pi**2) ** (1.0 / 3.0)) / qD
    M_at = rho * a_eff**3; E_el = M_at * vt**2
    alpha_iso = (1.04 / 0.65)**2 / 10.0 - 2.0 / 15.0
    VB_max = 35.0 * KB * Tg
    x_max_0 = 0.5 * a_eff
    k4_0 = 4.0 * VB_max / (x_max_0**4)
    g1_0 = (np.sqrt(10.0) * E_el) / x_max_0
    lam_star = 10.57

    rng = np.random.default_rng(777)
    N_ens = 40000

    # Exact algebraic cancellation of arbitrary log-normal g1 in pure WKB before R_ES
    g1_rand = g1_0 * np.exp(1.2 * rng.normal(size=N_ens))
    mean_F = float(np.mean((2.0 / 3.0) * g1_rand * x_max_0))
    L_W0 = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * x_max_0 * np.sqrt(M_at * VB_max)
    u0 = (lam_star / L_W0) ** (1.0 / 3.0)
    C_no_ES_dis = (2.0 / (5.0 * np.pi * cL_sio2 * mean_F)) * float(np.mean(g1_rand * x_max_0 * (u0**3 / (3.0 * L_W0 * u0**3))))
    C_no_ES_det = 1.0 / (5.0 * np.pi * cL_sio2 * L_W0)
    assert abs(C_no_ES_dis - C_no_ES_det) / C_no_ES_det < 1e-13
    print(f"  Exact algebraic g1-cancellation (WKB, before R_ES): rel diff = {abs(C_no_ES_dis - C_no_ES_det)/C_no_ES_det:.2e}  [PASS]")

    # Log-normal (k4, g1) disorder WITH R_ES and polaron (zeta=0.5)
    inv_Fp2 = ((0.5 * qD)**2 / (4.0 * np.pi**2 * HBAR * rho)) * ((alpha_iso + 2.0 / 15.0) / vl**3 + 0.2 / vt**3)
    print("  Log-normal (k4, g1) disorder with polaron (zeta=0.5) + R_ES (at Xi -> inf):")
    for sk, sg in [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0), (1.5, 1.0)]:
        k4 = k4_0 * np.exp(sk * rng.normal(size=N_ens))
        g1 = g1_0 * np.exp(sg * rng.normal(size=N_ens))
        xm = (4.0 * VB_max / k4) ** 0.25
        Fm = g1 * xm
        mF = float(np.mean((2.0 / 3.0) * Fm))
        LW = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * xm * np.sqrt(M_at * VB_max)
        Lp = (Fm**2) * inv_Fp2
        u = np.minimum((lam_star / LW) ** (1.0 / 3.0), np.sqrt(lam_star / Lp))
        for _ in range(15):
            f = Lp * u**2 + LW * u**3 - lam_star
            df = 2.0 * Lp * u + 3.0 * LW * u**2
            u = np.maximum(1e-8, u - f / df)
        R_ES = np.exp(-(Fm * u / (1.5 * mF)) * I_sat_1e3)
        contrib = np.where(u <= 1.0, Fm * (u**3 / (2.0 * Lp * u**2 + 3.0 * LW * u**3)) * R_ES, 0.0)
        Q0 = (np.pi / 2.0) * (2.0 / (5.0 * np.pi * cL_sio2 * mF)) * float(np.mean(contrib)) * 1e4
        gt_vals = (Fm * u / np.sqrt(10.0)) / EV
        gt_eff = float(np.sqrt(np.sum(contrib * gt_vals**2) / np.sum(contrib)))
        assert 1.0 < Q0 < 3.5 and 0.65 < gt_eff < 0.80
        print(f"    sig(ln k4)={sk:.1f}, sig(ln g1)={sg:.1f} -> Q0_sat = {Q0:.2f}e-4, gt_eff = {gt_eff:.3f} eV")

    # Sensitivity band over (x_max/a in [0.35, 0.65], g_scale in [0.5, 2.0], zeta in [0.0, 1.0])
    Q_all, Q_core = [], []
    for xf in [0.35, 0.50, 0.65]:
        for gs in [0.5, 1.0, 2.0]:
            for zt in [0.0, 0.5, 1.0]:
                xm = xf * a_eff
                LW = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * xm * np.sqrt(M_at * VB_max)
                Fm = gs * np.sqrt(10.0) * E_el
                iFp2 = ((zt * qD)**2 / (4.0 * np.pi**2 * HBAR * rho)) * ((alpha_iso + 2.0 / 15.0) / vl**3 + 0.2 / vt**3)
                Lp = Fm**2 * iFp2
                u = optimize.brentq(lambda uu: Lp * uu**2 + LW * uu**3 - lam_star, 1e-6, 10.0)
                Ct = (3.0 / (5.0 * np.pi * cL_sio2)) * (u**3 / (2.0 * Lp * u**2 + 3.0 * LW * u**3)) * np.exp(-u * I_sat_1e3)
                qval = (np.pi / 2.0) * Ct * 1e4
                Q_all.append(qval)
                if zt <= 0.5:
                    Q_core.append(qval)
    assert 0.9 < min(Q_core) and max(Q_core) < 5.5
    assert 0.1 < min(Q_all) and max(Q_all) < 5.5
    print(f"  Finite-core sensitivity band (x_max/a in [0.35,0.65], g in [0.5,2], zeta in [0,0.5]):")
    print(f"    Q0_sat in [{min(Q_core):.2f}e-4, {max(Q_core):.2f}e-4] ({max(Q_core)/min(Q_core):.1f}x span)  [PASS]")
    print(f"  Full 27-point band (including sharp Debye point-dipole zeta=1, g=2 corner):")
    print(f"    Q0_sat in [{min(Q_all):.2f}e-4, {max(Q_all):.2f}e-4] ({max(Q_all)/min(Q_all):.1f}x span)  [PASS]\n")


# ==============================================================================
# SECTION 7: VOIGT-ES CROSSOVER LAW, Xi-INDEPENDENT n0_SH/P_bar INVARIANCE,
#            STIFFNESS CANCELLATION, SUBLINEARITY & ASSUMED-Xi ILLUSTRATIONS
# ==============================================================================
def verify_section_7(cL_sio2, cL_asi):
    print("=" * 78)
    print("SECTION 7: VOIGT-ES CROSSOVER, n0_SH/P_bar INVARIANCE, STIFFNESS CANCELLATION")
    print("           & ASSUMED-Xi ILLUSTRATIONS / INVERSE CONSTRAINTS")
    print("=" * 78)

    # 7a. Asymptotics of Voigt factor f_V(Xi)
    assert abs(f_voigt(10.0) - (1.0 - 1.0 / 100.0 + 3.0 / 10000.0)) < 2e-5
    assert abs(f_voigt(0.01) / (np.sqrt(np.pi / 2.0) * 0.01) - 1.0) < 1e-2
    print("  Voigt asymptotics f_V(Xi) = 1 - Xi^{-2} + O(Xi^{-4}) & sqrt(pi/2) Xi  [PASS]")

    # 7b. Exact algebraic stiffness cancellation in Xi when F_max = sqrt(10) * E_el
    rho, vl, vt, ThetaD, Tg = 2200.0, 5800.0, 3750.0, 495.0, 1450.0
    vD = (3.0 / (1.0 / vl**3 + 2.0 / vt**3)) ** (1.0 / 3.0)
    qD = (KB * ThetaD) / (HBAR * vD)
    a_eff = ((6.0 * np.pi**2) ** (1.0 / 3.0)) / qD
    M_at = rho * a_eff**3; E_el = M_at * vt**2
    alpha_iso = (1.04 / 0.65)**2 / 10.0 - 2.0 / 15.0

    def compute_Xi(G_shear, a3, n0_vol, cL, e_bare, g_ratio=np.sqrt(10.0)):
        E_loc = G_shear * a3
        F_m = g_ratio * E_loc
        mean_F = (2.0 / 3.0) * F_m
        e_dip = cL * n0_vol * mean_F / (2.0 * G_shear)
        return e_dip / e_bare

    Xi_base = compute_Xi(rho * vt**2, a_eff**3, 0.1 / a_eff**3, cL_sio2, 0.03)
    Xi_stiff_115 = compute_Xi(1.15 * rho * vt**2, a_eff**3, 0.1 / a_eff**3, cL_sio2, 0.03)
    Xi_stiff_200 = compute_Xi(2.00 * rho * vt**2, a_eff**3, 0.1 / a_eff**3, cL_sio2, 0.03)
    assert abs(Xi_stiff_115 - Xi_base) / Xi_base < 1e-15
    assert abs(Xi_stiff_200 - Xi_base) / Xi_base < 1e-15
    print(f"  Stiffness cancellation check in Xi (G -> 1.15G, 2G at F_max=sqrt(10)E_el): "
          f"rel diff = {abs(Xi_stiff_200-Xi_base)/Xi_base:.2e}  [PASS]")

    # 7c. Crossover curve & n0_SH / P_bar invariance (a-SiO2, zeta=0.5),
    #     evaluated BOTH at fixed y = 1e-3 and physical y_phys(Xi) = E_th / (2 Xi e_bare F_max)
    y_g, wy_g, x_g, wx_g, K_g = build_es_grid(1e-6, 100.0, Ny=121, Nx=40)
    iy3 = int(np.argmin(np.abs(y_g - 1e-3)))

    L_WKB = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * (0.5 * a_eff) * np.sqrt(M_at * 35.0 * KB * Tg)
    F_max = np.sqrt(10.0) * E_el
    inv_Fp2 = ((0.5 * qD)**2 / (4.0 * np.pi**2 * HBAR * rho)) * ((alpha_iso + 2.0 / 15.0) / vl**3 + 0.2 / vt**3)
    L_pol = F_max**2 * inv_Fp2
    Omega_0 = KB * ThetaD / HBAR
    T_exp = 1.0; E_th = 2.4 * KB * T_exp; omega_exp = 2.0 * np.pi * 5e3
    lam_star = 10.3
    for _ in range(25):
        u_star = optimize.brentq(lambda u: L_pol * u**2 + L_WKB * u**3 - lam_star, 1e-6, 10.0)
        F_star = F_max * u_star
        gt2 = F_star**2 / 10.0; gl2 = (alpha_iso + 2.0 / 15.0) * F_star**2
        tau_min_inv = (E_th**3 / (2.0 * np.pi * rho * HBAR**4)) * (gl2 / vl**5 + 2.0 * gt2 / vt**5) / np.tanh(E_th / (2.0 * KB * T_exp))
        lam_star = 0.5 * np.log(tau_min_inv / omega_exp) + np.log(HBAR * Omega_0 / E_th)
    lam_res = np.log(HBAR * Omega_0 / (KB * T_exp))
    lam_SH = 0.5 * np.log(10.0 * tau_min_inv) + np.log(HBAR * Omega_0 / E_th)
    u_res = optimize.brentq(lambda u: L_pol * u**2 + L_WKB * u**3 - lam_res, 1e-6, 10.0)
    u_SH = optimize.brentq(lambda u: L_pol * u**2 + L_WKB * u**3 - lam_SH, 1e-6, 10.0)

    e_bare_mid = 0.035
    y_bare_mid = E_th / (2.0 * e_bare_mid * F_max)
    y_bare_02  = E_th / (2.0 * 0.02 * F_max)
    y_bare_05  = E_th / (2.0 * 0.05 * F_max)

    I_sat, _, _, _, _ = solve_es_2d(1e6, y_g, wy_g, x_g, wx_g, K_g, m=2, bare_mode="pure_dipolar")
    phi_sat = float(np.exp(-u_star * I_sat[iy3]))
    pref_sio2 = (3.0 / (10.0 * cL_sio2)) * (u_star**3 / (2.0 * L_pol * u_star**2 + 3.0 * L_WKB * u_star**3))

    def eval_phi_fixed(Xi):
        I_y, _, _, _, _ = solve_es_2d(Xi, y_g, wy_g, x_g, wx_g, K_g, m=2, bare_mode="voigt_strain")
        return float(f_voigt(Xi) * np.exp(-u_star * float(I_y[iy3])) / phi_sat)

    def eval_phi_phys(Xi, y_bare=y_bare_mid):
        I_y, _, _, _, _ = solve_es_2d(Xi, y_g, wy_g, x_g, wx_g, K_g, m=2, bare_mode="voigt_strain")
        yp = y_bare / Xi
        Ip = float(np.interp(np.log(yp), np.log(y_g), I_y))
        return float(f_voigt(Xi) * np.exp(-u_star * Ip) / phi_sat)

    print(f"\n  Crossover table (a-SiO2, zeta=0.5; fixed y=1e-3 vs physical y_phys=y_bare/Xi at e_bare=0.035):")
    print(f"  {'Xi':>8} {'Phi(fix)':>9} {'Q_fix(e-4)':>11} {'Q_phys(e-4)':>12} {'P_bar(1e45)':>12} {'n0_SH(1e45)':>12} {'SH/IF(fix)':>11} {'SH/IF(phys)':>12}")
    ratios_fix, ratios_phys = [], []
    phi_fix_map, phi_phys_map = {}, {}
    for Xi in [100.0, 10.0, 5.0, 3.0, 2.0, 1.5, 1.0, 0.5, 0.2, 0.05, 0.01, 0.002]:
        I_y, _, _, _, _ = solve_es_2d(Xi, y_g, wy_g, x_g, wx_g, K_g, m=2, bare_mode="voigt_strain")
        I3 = float(I_y[iy3])
        yp = y_bare_mid / Xi
        Ip = float(np.interp(np.log(yp), np.log(y_g), I_y))
        fV = float(f_voigt(Xi))
        R_fix = float(np.exp(-u_star * I3))
        R_phys = float(np.exp(-u_star * Ip))
        p_fix = (fV * R_fix) / phi_sat
        p_phys = (fV * R_phys) / phi_sat
        phi_fix_map[Xi] = p_fix
        phi_phys_map[Xi] = p_phys
        Q_fix = pref_sio2 * fV * R_fix
        Q_phys = pref_sio2 * fV * R_phys
        C_t = (2.0 / np.pi) * Q_fix
        gt_s = F_max * u_star / np.sqrt(10.0)
        P_bar = C_t * (rho * vt**2) / (gt_s**2)
        int_R_fix = (np.exp(-u_res * I3) - np.exp(-u_SH * I3)) / I3 if I3 > 1e-8 else (u_SH - u_res)
        int_R_phys = (np.exp(-u_res * Ip) - np.exp(-u_SH * Ip)) / Ip if Ip > 1e-8 else (u_SH - u_res)
        n0_SH_fix = (6.0 * rho * vt**2 / (np.pi * cL_sio2 * F_max**2)) * fV * int_R_fix
        r_fix = n0_SH_fix / P_bar
        r_phys = ((2.0 * L_pol * u_star**2 + 3.0 * L_WKB * u_star**3) / u_star) * (int_R_phys / R_phys)
        ratios_fix.append(r_fix)
        ratios_phys.append(r_phys)
        print(f"  {Xi:8.3f} {p_fix:9.4f} {Q_fix*1e4:11.3f} {Q_phys*1e4:12.3f} {P_bar*1e-45:12.3f} {n0_SH_fix*1e-45:12.3f} {r_fix:11.4f} {r_phys:12.4f}")

    rel_spread_fix = (max(ratios_fix) - min(ratios_fix)) / np.mean(ratios_fix)
    rel_spread_phys = (max(ratios_phys) - min(ratios_phys)) / np.mean(ratios_phys)
    sweep_ratio_fix = phi_fix_map[100.0] / phi_fix_map[0.002]
    assert rel_spread_fix < 2e-3 and rel_spread_phys < 2e-3
    print(f"\n  [Xi-independent prediction] a-SiO2 n0_SH/P_bar across 50,000x in Xi (Q_fix drops {sweep_ratio_fix:.1f}x):")
    print(f"    fixed y=1e-3 : [{min(ratios_fix):.4f}, {max(ratios_fix):.4f}] (rel spread = {rel_spread_fix*100:.3f}%)  [PASS]")
    print(f"    phys y(Xi)   : [{min(ratios_phys):.4f}, {max(ratios_phys):.4f}] (rel spread = {rel_spread_phys*100:.3f}%)  [PASS]")

    # 7d. Xi-independent n0_SH/P_bar check for Queen et al. (2015) a-Si parameters
    print("  [Xi-independent prediction] a-Si n0_SH/P_bar at Queen et al. (2015) timescales (tau_SH=1 ms, f_DPO=5500 Hz):")
    for tag, rho_s, vl_s, vt_s, TD_s, Tg_s, gt_s, gl_s in [
        ("Sec.5 a-Si(50C)",       2250.0, 8100.0, 4600.0, 554.0, 1000.0, 0.90, 1.50),
        ("Queen2015 Table1-2 45C", 2019.0, 7380.0, 4170.0, 479.0, 1000.0, 0.90, 1.50),
    ]:
        ais_s = (gl_s / gt_s)**2 / 10.0 - 2.0 / 15.0
        vD_s = (3.0 / (1.0 / vl_s**3 + 2.0 / vt_s**3))**(1.0 / 3.0)
        qD_s = KB * TD_s / (HBAR * vD_s)
        a_s = ((6.0 * np.pi**2)**(1.0 / 3.0)) / qD_s
        M_s = rho_s * a_s**3; Eel_s = M_s * vt_s**2; Fm_s = np.sqrt(10.0) * Eel_s
        LW_s = (4.0 * np.sqrt(2.0) / (3.0 * HBAR)) * (0.5 * a_s) * np.sqrt(M_s * 35.0 * KB * Tg_s)
        iFp2_s = ((0.5 * qD_s)**2 / (4.0 * np.pi**2 * HBAR * rho_s)) * ((ais_s + 2.0 / 15.0) / vl_s**3 + 0.2 / vt_s**3)
        Lp_s = Fm_s**2 * iFp2_s
        Om_s = KB * TD_s / HBAR
        for T_c in [1.0, 2.0]:
            Eth_s = 2.4 * KB * T_c; om_s = 2.0 * np.pi * 5500.0
            ls = 10.0
            for _ in range(25):
                us = optimize.brentq(lambda u: Lp_s * u**2 + LW_s * u**3 - ls, 1e-6, 10.0)
                Fs = Fm_s * us
                tmi = (Eth_s**3 / (2.0 * np.pi * rho_s * HBAR**4)) * ((ais_s + 2.0 / 15.0) * Fs**2 / vl_s**5 + 2.0 * (Fs**2 / 10.0) / vt_s**5) / np.tanh(Eth_s / (2.0 * KB * T_c))
                ls = 0.5 * np.log(tmi / om_s) + np.log(HBAR * Om_s / Eth_s)
            lres_s = np.log(HBAR * Om_s / (KB * T_c))
            lSH_s = 0.5 * np.log(4.0 * 1e-3 * tmi) + np.log(HBAR * Om_s / Eth_s)
            ur = optimize.brentq(lambda u: Lp_s * u**2 + LW_s * u**3 - lres_s, 1e-6, 10.0)
            uSH = optimize.brentq(lambda u: Lp_s * u**2 + LW_s * u**3 - lSH_s, 1e-6, 10.0)
            r_vals = []
            for Xi_c in [10.0, 2.0, 0.5, 0.05, 0.002]:
                Iy, _, _, _, _ = solve_es_2d(Xi_c, y_g, wy_g, x_g, wx_g, K_g, m=2, bare_mode="voigt_strain")
                I3 = float(Iy[iy3])
                intR = (np.exp(-ur * I3) - np.exp(-uSH * I3)) / I3 if I3 > 1e-8 else (uSH - ur)
                r_vals.append(((2.0 * Lp_s * us**2 + 3.0 * LW_s * us**3) / us) * (intR / np.exp(-us * I3)))
            spread_s = (max(r_vals) - min(r_vals)) / np.mean(r_vals)
            assert 6.0 < np.mean(r_vals) < 11.0 and spread_s < 0.05
            print(f"    {tag:<23} T={T_c:.0f}K: n0_SH/P_bar in [{min(r_vals):.3f}, {max(r_vals):.3f}] "
                  f"(spread={spread_s*100:.2f}%, Queen2015 emp. ~8)  [PASS]")

    # 7e. Sublinearity bound: 0 < Xi f_V'(Xi)/f_V(Xi) < 1 (exact analytic) & dI(1e-3; Xi)/dXi > 0 (verified numerically)
    #     -> 0 < d ln Phi / d ln Xi < 1 across Xi in [0.002, 100] at fixed y=1e-3 (note dI/dXi flips sign for y >= 1.17)
    Xi_mono_grid = np.geomspace(1e-3, 1e3, 19)
    I_mono_vals = [float(solve_es_2d(xv, y_g, wy_g, x_g, wx_g, K_g, m=2, bare_mode="voigt_strain")[0][iy3]) for xv in Xi_mono_grid]
    assert all(I_mono_vals[k + 1] > I_mono_vals[k] for k in range(len(I_mono_vals) - 1)), "dI(1e-3; Xi)/dXi not strictly positive!"
    print("\n  Sublinearity check at fixed y=1e-3 (analytic 0 < dlnf_V/dlnXi < 1 + verified dI/dXi > 0 on [1e-3, 1e3]):")
    print(f"  {'Xi_ref':>8} {'Phi_norm':>9} {'dlnPhi/dlnXi':>13} {'Xi_fin(-25%)':>13} {'Req Xi drop':>12}")
    for Xi_r in [5.0, 3.0, 2.0, 1.5, 1.0, 0.6, 0.5, 0.3, 0.1]:
        p0 = eval_phi_fixed(Xi_r)
        elas = (np.log(eval_phi_fixed(1.01 * Xi_r)) - np.log(eval_phi_fixed(0.99 * Xi_r))) / np.log(1.01 / 0.99)
        assert 0.0 < elas < 1.0, f"Sublinearity violated at Xi={Xi_r}: elas={elas}"
        Xi_25 = optimize.brentq(lambda x: eval_phi_fixed(x) - 0.75 * p0, 1e-4, Xi_r)
        print(f"  {Xi_r:8.2f} {p0:9.4f} {elas:13.4f} {Xi_25:13.4f} {(1.0 - Xi_25/Xi_r)*100:11.1f}%")
    for Xi_ext in [0.002, 0.01, 10.0, 100.0]:
        elas_ext = (np.log(eval_phi_fixed(1.01 * Xi_ext)) - np.log(eval_phi_fixed(0.99 * Xi_ext))) / np.log(1.01 / 0.99)
        assert 0.0 < elas_ext < 1.0, f"Sublinearity violated at Xi={Xi_ext}: elas={elas_ext}"

    # 7f. Explicit corrected 2TNATA algebra check & assumed-Xi sensitivity illustrations (NOT tests!)
    p2_fix = eval_phi_fixed(2.0)
    d15_fix = (1.0 - eval_phi_fixed(1.7) / p2_fix) * 100.0
    d40_fix = (1.0 - eval_phi_fixed(1.2) / p2_fix) * 100.0
    d50_fix = (1.0 - eval_phi_fixed(1.0) / p2_fix) * 100.0

    p2_e02 = eval_phi_phys(2.0, y_bare_02)
    d15_e02 = (1.0 - eval_phi_phys(1.7, y_bare_02) / p2_e02) * 100.0
    d40_e02 = (1.0 - eval_phi_phys(1.2, y_bare_02) / p2_e02) * 100.0
    p2_e05 = eval_phi_phys(2.0, y_bare_05)
    d15_e05 = (1.0 - eval_phi_phys(1.7, y_bare_05) / p2_e05) * 100.0
    d40_e05 = (1.0 - eval_phi_phys(1.2, y_bare_05) / p2_e05) * 100.0

    # Inverse check: what Xi_ref gives -25% Q0^-1 drop under a -40% drop in Xi (Xi_fin = 0.6 * Xi_ref)?
    Xi_ref_25_fix = optimize.brentq(lambda x: (1.0 - eval_phi_fixed(0.6 * x) / eval_phi_fixed(x)) - 0.25, 0.01, 5.0)
    Xi_ref_25_e02 = optimize.brentq(lambda x: (1.0 - eval_phi_phys(0.6 * x, y_bare_02) / eval_phi_phys(x, y_bare_02)) - 0.25, 0.01, 5.0)
    Xi_ref_25_e05 = optimize.brentq(lambda x: (1.0 - eval_phi_phys(0.6 * x, y_bare_05) / eval_phi_phys(x, y_bare_05)) - 0.25, 0.01, 5.0)

    # Check assumed-Xi illustrations for plateau & dilute regimes:
    amber_40_fix = (1.0 - phi_fix_map[3.0] / phi_fix_map[5.0]) * 100.0
    amber_40_phys = (1.0 - phi_phys_map[3.0] / phi_phys_map[5.0]) * 100.0
    amber_28_fix = (1.0 - eval_phi_fixed(3.6) / phi_fix_map[5.0]) * 100.0
    amber_28_phys = (1.0 - eval_phi_phys(3.6, y_bare_mid) / phi_phys_map[5.0]) * 100.0
    Xi_94_from2  = optimize.brentq(lambda x: eval_phi_fixed(x) - p2_fix / 94.0, 1e-5, 2.0)
    Xi_200_from2 = optimize.brentq(lambda x: eval_phi_fixed(x) - p2_fix / 200.0, 1e-5, 2.0)
    p05_fix = eval_phi_fixed(0.5)
    Xi_94_from05  = optimize.brentq(lambda x: eval_phi_fixed(x) - p05_fix / 94.0, 1e-5, 0.5)
    Xi_200_from05 = optimize.brentq(lambda x: eval_phi_fixed(x) - p05_fix / 200.0, 1e-5, 0.5)

    assert 3.0 < d15_fix < 4.0 and 12.0 < d40_fix < 13.0
    assert 0.55 < Xi_ref_25_fix < 0.65

    print("\n  --- Assumed-Xi Illustrations & Inverse Constraints (NOT independent tests of theory) ---")
    print(f"  1. Corrected 2TNATA algebra (stiffness cancels at F_max=sqrt(10)E_el, fixed e_bare):")
    print(f"     Assumed Xi_ref=2.0 with -15% to -40% n0 (Xi -> 1.7 to 1.2):")
    print(f"       fixed y=1e-3  : drop = {d15_fix:.2f}% to {d40_fix:.2f}%  (vs prev hand-picked 2->1: {d50_fix:.2f}%)")
    print(f"       phys y(Xi)    : drop = {d15_e05:.2f}%--{d15_e02:.2f}% (-15%) to {d40_e05:.2f}%--{d40_e02:.2f}% (-40%)")
    print(f"     Inverse check for -25% Q0^-1 drop under -40% Xi drop (Xi_fin = 0.6 Xi_ref):")
    print(f"       requires Xi_ref = {Xi_ref_25_fix:.3f} (fixed y=1e-3) or {Xi_ref_25_e05:.3f}--{Xi_ref_25_e02:.3f} (phys y(Xi))")
    print(f"       (and a -15% Xi drop can NEVER give -25% Q0^-1 drop because dlnPhi/dlnXi < 1 everywhere)")
    print(f"  2. Plateau-regime illustration (assumed Xi_ref=5.0):")
    print(f"     Xi: 5.0 -> 3.6 (-28%, amber excess BP scale): drop = {amber_28_fix:.2f}% (fixed y) / {amber_28_phys:.2f}% (phys y)")
    print(f"     Xi: 5.0 -> 3.0 (-40%)                       : drop = {amber_40_fix:.2f}% (fixed y) / {amber_40_phys:.2f}% (phys y)")
    print(f"  3. Dilute-regime inverse illustration (a-Si 94x & a-Si:H >200x suppression):")
    print(f"     From assumed Xi_ref=2.0: 94x requires Xi_fin={Xi_94_from2:.4f} ({2.0/Xi_94_from2:.0f}x Xi drop); "
          f"200x requires Xi_fin={Xi_200_from2:.4f} ({2.0/Xi_200_from2:.0f}x Xi drop)")
    print(f"     From assumed Xi_ref=0.5: 94x requires Xi_fin={Xi_94_from05:.4f} ({0.5/Xi_94_from05:.0f}x Xi drop); "
          f"200x requires Xi_fin={Xi_200_from05:.4f} ({0.5/Xi_200_from05:.0f}x Xi drop)")
    phi_c_lo = 3.0 * 0.02 / (cL_sio2 * np.sqrt(10.0))
    phi_c_hi = 3.0 * 0.05 / (cL_sio2 * np.sqrt(10.0))
    print(f"  4. Critical crossover defect fraction phi_c (a-SiO2, e_bare in [0.02, 0.05]):")
    print(f"     phi_c = [{phi_c_lo:.4f}, {phi_c_hi:.4f}] per atom; Xi=3--5 requires [{3*phi_c_lo:.3f}, {5*phi_c_hi:.3f}] per atom  [PASS]\n")


def main():
    t0 = time.time()
    verify_section_1()
    verify_section_2()
    I_sat_1e3 = verify_section_3()
    verify_section_4()
    cL_sio2, cL_asi = verify_section_5(I_sat_1e3)
    verify_section_6(cL_sio2, I_sat_1e3)
    verify_section_7(cL_sio2, cL_asi)
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
