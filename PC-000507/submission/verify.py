#!/usr/bin/env python3
"""
Self-contained numerical and analytical verification for PC-000507 (Revised):
Initiation and structural evolution of shear bands in metallic glasses.

Uses only Python standard library, numpy, and scipy (no network access).
Reproduces every analytical theorem, monotonicity bound, barrier/spinodal
calculation, PDE simulation, and quantitative sensitivity audit reported in
SOLUTION.md and CHANGES.md.
"""

import time
import numpy as np
from scipy.optimize import brentq, minimize, minimize_scalar


# =============================================================================
# PART 1: EXACT 2D & 3D ESHELBY BIHARMONIC MEAN-VALUE THEOREMS (THEOREM 1)
# =============================================================================

def eshelby_2d_fields(x, y, a, mu, nu_e, eps_s, eps_v):
    """Exact exterior stress/strain fields of a 2D circular Eshelby inclusion
    of radius a with eigenstrain diag(eps_s + eps_v, -eps_s + eps_v).
    nu_e = nu (plane strain) or nu/(1+nu) (plane stress)."""
    lam = 2.0 * mu * nu_e / (1.0 - 2.0 * nu_e)

    def u_xy(X, Y):
        R2 = X**2 + Y**2
        a2r2 = a**2 / R2
        c2 = (X**2 - Y**2) / R2
        ux_s = (eps_s / (4.0 * (1.0 - nu_e))) * a2r2 * (2.0 * (1.0 - 2.0 * nu_e) + a2r2) * X \
             + (eps_s / (2.0 * (1.0 - nu_e))) * a2r2 * (1.0 - a2r2) * c2 * X
        uy_s = (eps_s / (4.0 * (1.0 - nu_e))) * a2r2 * (2.0 * (1.0 - 2.0 * nu_e) + a2r2) * (-Y) \
             + (eps_s / (2.0 * (1.0 - nu_e))) * a2r2 * (1.0 - a2r2) * c2 * Y
        ux_v = (eps_v / (2.0 * (1.0 - nu_e))) * a2r2 * X
        uy_v = (eps_v / (2.0 * (1.0 - nu_e))) * a2r2 * Y
        return ux_s + ux_v, uy_s + uy_v

    h = 1e-30
    ux_x = np.imag(u_xy(x + 1j * h, y)[0]) / h
    uy_x = np.imag(u_xy(x + 1j * h, y)[1]) / h
    ux_y = np.imag(u_xy(x, y + 1j * h)[0]) / h
    uy_y = np.imag(u_xy(x, y + 1j * h)[1]) / h
    exx = ux_x
    eyy = uy_y
    exy = 0.5 * (ux_y + uy_x)
    tr = exx + eyy
    sxx = lam * tr + 2.0 * mu * exx
    syy = lam * tr + 2.0 * mu * eyy
    sxy = 2.0 * mu * exy
    return sxx, syy, sxy, exx, eyy, exy


def sphere_3d_u_out(X, Y, Z, a, nu, eps_star):
    """Exact exterior displacement of a 3D spherical Eshelby inclusion of radius a
    with uniform symmetric eigenstrain eps_star (Mura 1987, Eq. 11.14)."""
    r2 = X**2 + Y**2 + Z**2
    r = np.sqrt(r2)
    c = a**3 / (6.0 * (1.0 - nu))
    coords = [X, Y, Z]
    phi_j = [-coords[j] / r**3 for j in range(3)]
    tr_e = eps_star[0, 0] + eps_star[1, 1] + eps_star[2, 2]
    u = [0.0 * X, 0.0 * X, 0.0 * X]
    for i in range(3):
        val = -2.0 * nu * tr_e * phi_j[i]
        for j in range(3):
            val = val - 4.0 * (1.0 - nu) * eps_star[i, j] * phi_j[j]
            for k in range(3):
                if eps_star[j, k] == 0.0:
                    continue
                d_sym = ((1 if j == k else 0) * coords[i]
                         + (1 if i == k else 0) * coords[j]
                         + (1 if i == j else 0) * coords[k])
                p3_r = -d_sym / r**3 + 3.0 * coords[i] * coords[j] * coords[k] / r**5
                p3_invr = 3.0 * d_sym / r**5 - 15.0 * coords[i] * coords[j] * coords[k] / r**7
                psi_ijk = p3_r + (a**2 / 5.0) * p3_invr
                val = val + psi_ijk * eps_star[j, k]
        u[i] = c * val
    return u


def sphere_3d_stress_out(X, Y, Z, a, mu, nu, eps_star):
    """Exact exterior stress tensor of a 3D spherical Eshelby inclusion via complex-step."""
    lam = 2.0 * mu * nu / (1.0 - 2.0 * nu)
    h = 1e-30
    ux_x, uy_x, uz_x = [np.imag(v) / h for v in sphere_3d_u_out(X + 1j * h, Y, Z, a, nu, eps_star)]
    ux_y, uy_y, uz_y = [np.imag(v) / h for v in sphere_3d_u_out(X, Y + 1j * h, Z, a, nu, eps_star)]
    ux_z, uy_z, uz_z = [np.imag(v) / h for v in sphere_3d_u_out(X, Y, Z + 1j * h, a, nu, eps_star)]
    g = [[ux_x, ux_y, ux_z], [uy_x, uy_y, uy_z], [uz_x, uz_y, uz_z]]
    tr = ux_x + uy_y + uz_z
    sig = [[None] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            eij = 0.5 * (g[i][j] + g[j][i])
            sig[i][j] = 2.0 * mu * eij + (lam * tr if i == j else 0.0)
    return sig


def sphere_3d_pair_ball_avg(X0, Y0, Z0, a, mu, nu, eps_star):
    """Returns (U_pt / E0_3D, U_ball / E0_3D) via exact 3D biharmonic mean-value
    theorem f_ball = f0 + (a^2/10) * nabla^2 f0."""
    V0 = 4.0 * np.pi * a**3 / 3.0
    E0 = V0 * 2.0 * mu * (7.0 - 5.0 * nu) / (15.0 * (1.0 - nu))

    def fval(x, y, z):
        s = sphere_3d_stress_out(x, y, z, a, mu, nu, eps_star)
        acc = 0.0
        for i in range(3):
            for j in range(3):
                if eps_star[i, j] != 0.0:
                    acc = acc + eps_star[i, j] * s[i][j]
        return -V0 * acc

    f0 = fval(X0, Y0, Z0)
    r = np.sqrt(X0**2 + Y0**2 + Z0**2)
    h = 1e-4 * r
    lap = (fval(X0 + h, Y0, Z0) + fval(X0 - h, Y0, Z0)
           + fval(X0, Y0 + h, Z0) + fval(X0, Y0 - h, Z0)
           + fval(X0, Y0, Z0 + h) + fval(X0, Y0, Z0 - h) - 6.0 * f0) / h**2
    return f0 / E0, (f0 + (a**2 / 10.0) * lap) / E0


def U_pair_3d_shear_exact(X, Y, Z, a, nu):
    """Exact closed-form 3D ball-averaged shear pair energy U_pair^3D(X,Y,Z) / E0^3D
    for eps*_xy = eps*_yx = eps_s*, derived from (1 + (a^2/10) nabla^2) psi = V0 (r + 2a^2/(5r))."""
    r2 = X**2 + Y**2 + Z**2
    r = np.sqrt(r2)
    u = X**2 / r2
    v = Y**2 / r2
    c3 = -10.0 / (7.0 - 5.0 * nu) * ((1.0 - 2.0 * nu) + 3.0 * nu * (u + v) - 15.0 * u * v)
    c5 = 12.0 / (7.0 - 5.0 * nu) * (-1.0 + 5.0 * (u + v) - 35.0 * u * v)
    return c3 * (a / r)**3 + c5 * (a / r)**5


def compute_2d_lattice_sums(lat_type, Nmax=120, Rcut=90.0):
    """Exact 2D planar lattice sums S_3 = sum r^{-3} and S_5 = sum r^{-5} with tail integral."""
    m = np.arange(-Nmax, Nmax + 1)
    M, N = np.meshgrid(m, m, indexing='ij')
    mask = ~((M == 0) & (N == 0))
    if lat_type == 'hex':
        rx = M[mask] + 0.5 * N[mask]
        rz = (np.sqrt(3.0) / 2.0) * N[mask]
        area = np.sqrt(3.0) / 2.0
    elif lat_type == 'sq':
        rx = M[mask].astype(float)
        rz = N[mask].astype(float)
        area = 1.0
    else:
        raise ValueError(lat_type)
    r2 = rx**2 + rz**2
    inc = r2 <= Rcut**2
    S3 = float(np.sum(r2[inc]**(-1.5)) + 2.0 * np.pi / (area * Rcut))
    S5 = float(np.sum(r2[inc]**(-2.5)) + 2.0 * np.pi / (3.0 * area * Rcut**3))
    return S3, S5


def r_sheet_ratio(x, nu, S3, S5, eta_IS=0.0):
    """Zero-net-energy advance strain ratio gamma_sheet / gamma_0^3D for a 2D planar
    lattice of spherical Eshelby inclusions with spacing parameter x = a/R."""
    A3 = -5.0 * (2.0 - nu) / (7.0 - 5.0 * nu)
    A5 = 18.0 / (7.0 - 5.0 * nu)
    return 1.0 + (0.5 / (1.0 + eta_IS)) * (A3 * S3 * x**3 + A5 * S5 * x**5)


def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: BIHARMONIC ESHELBY ARRAYS, SPACING LOWER BOUND & BARRIER ANALYSIS")
    print("=" * 78)

    # 1.1 Verify 2D traction continuity, biharmonic disk integral, and Gibbs factor (-1)
    a, mu, nu_e = 1.0, 1.0, 0.35
    eps_s, eps_v = 1.0, 0.25
    lam = 2.0 * mu * nu_e / (1.0 - 2.0 * nu_e)
    ec_xx = (3.0 - 4.0 * nu_e) / (4.0 * (1.0 - nu_e)) * eps_s + eps_v / (2.0 * (1.0 - nu_e))
    ec_yy = -(3.0 - 4.0 * nu_e) / (4.0 * (1.0 - nu_e)) * eps_s + eps_v / (2.0 * (1.0 - nu_e))
    sxx_in = lam * (ec_xx + ec_yy - 2.0 * eps_v) + 2.0 * mu * (ec_xx - (eps_s + eps_v))
    syy_in = lam * (ec_xx + ec_yy - 2.0 * eps_v) + 2.0 * mu * (ec_yy - (-eps_s + eps_v))
    max_tjump_2d = 0.0
    for th in np.linspace(0.0, 2.0 * np.pi, 17):
        sxx, syy, sxy, *_ = eshelby_2d_fields(a * np.cos(th), a * np.sin(th), a, mu, nu_e, eps_s, eps_v)
        max_tjump_2d = max(max_tjump_2d,
                           abs(sxx * np.cos(th) + sxy * np.sin(th) - sxx_in * np.cos(th)),
                           abs(sxy * np.cos(th) + syy * np.sin(th) - syy_in * np.sin(th)))
    assert max_tjump_2d < 1e-13

    E0_2d = np.pi * a**2 * mu / (2.0 * (1.0 - nu_e))
    rg, wg = np.polynomial.legendre.leggauss(32)
    rr = 0.5 * a * (rg + 1.0)
    wr = 0.5 * a * wg
    phis = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
    dphi = 2.0 * np.pi / 64
    RR, PP = np.meshgrid(rr, phis, indexing='ij')
    max_2d_disk_err = 0.0
    for delta in [0.0, 0.2]:
        for R in [2.2, 3.0, 5.0]:
            for deg in [0.0, 30.0, 45.0, 60.0]:
                th = np.deg2rad(deg)
                X0, Y0 = R * np.cos(th), R * np.sin(th)
                SXX, SYY, *_ = eshelby_2d_fields(X0 + RR * np.cos(PP), Y0 + RR * np.sin(PP),
                                                 a, mu, nu_e, 1.0, delta)
                u_num = -np.sum((SXX * (1.0 + delta) + SYY * (-1.0 + delta)) * RR * wr[:, None] * dphi) / E0_2d
                x = a / R
                u_ana = (4.0 * np.cos(4.0 * th) + 8.0 * delta * np.cos(2.0 * th)) * x**2 \
                        - 12.0 * np.cos(4.0 * th) * x**4
                max_2d_disk_err = max(max_2d_disk_err, abs(u_num - u_ana))
    assert max_2d_disk_err < 1e-12

    zeta2 = np.pi**2 / 6.0
    zeta4 = np.pi**4 / 90.0
    min_2d_dhp = 1.0 - (4.0 * zeta2)**2 / (4.0 * 6.0 * zeta4)
    min_2d_exact = 1.0 - (4.0 * zeta2)**2 / (4.0 * 12.0 * zeta4)
    val_2d_contact = 1.0 - 4.0 * zeta2 * 0.25 + 12.0 * zeta4 * 0.0625
    assert abs(min_2d_dhp - (-2.0 / 3.0)) < 1e-14
    assert abs(min_2d_exact - (1.0 / 6.0)) < 1e-14

    # 2D Gibbs external-work factor (-1 vs DHP's -1/2)
    g_ext, es_test = 0.10, 0.05
    S_sh_2d = (3.0 - 4.0 * nu_e) / (4.0 * (1.0 - nu_e))
    sig_inf_xx, sig_inf_yy = 2.0 * mu * g_ext, -2.0 * mu * g_ext
    eps_in_el = g_ext + (S_sh_2d - 1.0) * es_test
    U_in = np.pi * a**2 * (2.0 * mu * eps_in_el**2)
    U0_in = np.pi * a**2 * (2.0 * mu * g_ext**2)
    ug, wu = np.polynomial.legendre.leggauss(60)
    tg = 0.5 * np.log(200.0) * (ug + 1.0)
    wt = 0.5 * np.log(200.0) * wu
    rs = np.exp(tg)
    wr_log = rs * wt
    RR2, PP2 = np.meshgrid(rs, phis, indexing='ij')
    sxx, syy, sxy, exx, eyy, exy = eshelby_2d_fields(RR2 * np.cos(PP2), RR2 * np.sin(PP2), a, mu, nu_e, es_test, 0.0)
    term_cross = np.sum((sig_inf_xx * exx + sig_inf_yy * eyy) * RR2 * wr_log[:, None] * dphi)
    term_quad = 0.5 * np.sum((sxx * exx + syy * eyy + 2.0 * sxy * exy) * RR2 * wr_log[:, None] * dphi)
    W_ext_c = np.pi * a**2 * (sig_inf_xx * S_sh_2d * es_test + sig_inf_yy * (-S_sh_2d * es_test)) + term_cross
    Delta_Pi_num = (U_in - U0_in) + term_cross + term_quad - W_ext_c
    Delta_Pi_ana = (np.pi * a**2 * mu * es_test**2 / (2.0 * (1.0 - nu_e))) - np.pi * a**2 * (2.0 * sig_inf_xx * es_test)
    assert abs(Delta_Pi_num - Delta_Pi_ana) / abs(Delta_Pi_ana) < 1e-5
    print(f"[1.1] 2D biharmonic disk theorem verified (max err = {max_2d_disk_err:.2e}, traction jump = {max_tjump_2d:.2e})")
    print(f"      2D chain min at gamma=0: DHP point = {min_2d_dhp:+.6f} (<0 unphysical), "
          f"EXACT disk = {min_2d_exact:+.6f} (>0), contact x=1/2 = {val_2d_contact:.6f}")
    print(f"      2D Gibbs work check: Delta_Pi_num = {Delta_Pi_num:.8f}, exact (-1 factor) = {Delta_Pi_ana:.8f}")

    # 1.2 Verify 3D traction continuity, biharmonic ball average, and general-(X,Y,Z) closed form
    nu3 = 0.37
    eps_shear_3d = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    S_sh_3d = 2.0 * (4.0 - 5.0 * nu3) / (15.0 * (1.0 - nu3))
    sig_in_3d = 2.0 * mu * (S_sh_3d - 1.0) * eps_shear_3d
    rng = np.random.default_rng(42)
    pts = rng.normal(size=(8, 3))
    pts /= np.linalg.norm(pts, axis=1, keepdims=True)
    max_tjump_3d = 0.0
    for p in pts:
        sig_o = np.array(sphere_3d_stress_out(p[0], p[1], p[2], a, mu, nu3, eps_shear_3d))
        max_tjump_3d = max(max_tjump_3d, np.max(np.abs(sig_o @ p - sig_in_3d @ p)))
    assert max_tjump_3d < 1e-13

    _, u_ball_biharm = sphere_3d_pair_ball_avg(2.5, 0.0, 0.0, a, mu, nu3, eps_shear_3d)
    nr3, nth3, nph3 = 12, 16, 16
    rg3, wg3 = np.polynomial.legendre.leggauss(nr3)
    rr3 = 0.5 * a * (rg3 + 1.0)
    wr3 = 0.5 * a * wg3
    cg3, wth3 = np.polynomial.legendre.leggauss(nth3)
    ph3 = np.linspace(0.0, 2.0 * np.pi, nph3, endpoint=False)
    dph3 = 2.0 * np.pi / nph3
    RR3, CC3, PP3 = np.meshgrid(rr3, cg3, ph3, indexing='ij')
    SS3 = np.sqrt(1.0 - CC3**2)
    sig_q3 = sphere_3d_stress_out(2.5 + RR3 * SS3 * np.cos(PP3), RR3 * SS3 * np.sin(PP3), RR3 * CC3,
                                  a, mu, nu3, eps_shear_3d)
    W3 = (RR3**2 * wr3[:, None, None]) * wth3[None, :, None] * dph3
    V0 = 4.0 * np.pi * a**3 / 3.0
    E0_3d = V0 * 2.0 * mu * (7.0 - 5.0 * nu3) / (15.0 * (1.0 - nu3))
    u_ball_quad = -np.sum(2.0 * sig_q3[0][1] * W3) / E0_3d
    assert abs(u_ball_biharm - u_ball_quad) < 1e-5

    # Verify universal factor-of-2 doubling for a completely general symmetric 3x3 eigenstrain tensor
    eps_gen_3d = np.array([[0.7, 0.9, -0.4], [0.9, -0.3, 0.6], [-0.4, 0.6, 0.5]])
    _, u_gen_biharm = sphere_3d_pair_ball_avg(1.8, 1.3, 1.1, a, mu, nu3, eps_gen_3d)
    sig_qg = sphere_3d_stress_out(1.8 + RR3 * SS3 * np.cos(PP3), 1.3 + RR3 * SS3 * np.sin(PP3), 1.1 + RR3 * CC3,
                                  a, mu, nu3, eps_gen_3d)
    u_gen_quad = -sum(eps_gen_3d[i, j] * np.sum(sig_qg[i][j] * W3) for i in range(3) for j in range(3)) / E0_3d
    assert abs(u_gen_biharm - u_gen_quad) < 1e-5

    max_3d_plane_err = 0.0
    for nu_v in [0.30, 0.37, 0.40, 0.41]:
        for deg in [0.0, 30.0, 45.0, 90.0]:
            ph = np.deg2rad(deg)
            R = 3.0
            u_pt, u_ball = sphere_3d_pair_ball_avg(R * np.cos(ph), 0.0, R * np.sin(ph), a, mu, nu_v, eps_shear_3d)
            c3 = -(5.0 * (2.0 - nu_v) + 15.0 * nu_v * np.cos(2.0 * ph)) / (7.0 - 5.0 * nu_v)
            c5_ball = (18.0 + 30.0 * np.cos(2.0 * ph)) / (7.0 - 5.0 * nu_v)
            c5_pt = 0.5 * c5_ball
            max_3d_plane_err = max(max_3d_plane_err,
                                   abs(u_ball - (c3 * (a / R)**3 + c5_ball * (a / R)**5)),
                                   abs(u_pt - (c3 * (a / R)**3 + c5_pt * (a / R)**5)))
    assert max_3d_plane_err < 1e-8

    max_3d_gen_err = 0.0
    for nu_v in [0.30, 0.37, 0.40]:
        for X, Y, Z in [(2.5, 0.0, 0.0), (2.0, 1.5, 0.7), (1.2, 2.3, 1.8), (3.1, 0.8, 2.4)]:
            _, u_num = sphere_3d_pair_ball_avg(X, Y, Z, a, mu, nu_v, eps_shear_3d)
            u_ana = U_pair_3d_shear_exact(X, Y, Z, a, nu_v)
            max_3d_gen_err = max(max_3d_gen_err, abs(u_num - u_ana))
    assert max_3d_gen_err < 1e-8
    print(f"[1.2] 3D biharmonic ball theorem verified (plane err = {max_3d_plane_err:.2e}, "
          f"general 3D err = {max_3d_gen_err:.2e}, 3D quad err = {abs(u_ball_biharm - u_ball_quad):.2e})")

    # 1.3 Monotonicity proof, close-packed lower bound & full spacing curve r_hex(x, nu)
    S3_hex, S5_hex = compute_2d_lattice_sums('hex')
    S3_sq, S5_sq = compute_2d_lattice_sums('sq')
    x_rcp = 0.5 * np.sqrt(0.82 / (np.pi / (2.0 * np.sqrt(3.0))))  # 0.475447 (external geometric input phi_2D=0.82)
    print(f"[1.3] Exact 2D lattice sums: S3_hex = {S3_hex:.6f}, S5_hex = {S5_hex:.6f} | S3_sq = {S3_sq:.6f}, S5_sq = {S5_sq:.6f}")

    # Turning point dr_hex/dx = 0 lies strictly outside non-overlapping domain (0, 0.5] for all nu in [0, 0.5]
    for nu_v in [0.0, 0.30, 0.37, 0.40, 0.41, 0.50]:
        x_turn = np.sqrt((2.0 - nu_v) * S3_hex / (6.0 * S5_hex))
        assert x_turn > 0.63
    x_turn_040 = np.sqrt((2.0 - 0.40) * S3_hex / (6.0 * S5_hex))
    print(f"      Strict monotonicity proved: dr_hex/dx < 0 on (0, 0.5] for all nu in [0, 0.5] "
          f"(turning point x_turn(nu=0.40) = {x_turn_040:.4f} > 0.5)")

    # Full spacing curve at nu = 0.40
    nu_PdSi = 0.40
    print(f"      Full hexagonal-sheet spacing curve r_hex(x, nu={nu_PdSi:.2f}, eta_IS=0):")
    for x_val, note in [(0.05, "dilute"), (0.10, "dilute"), (0.20, "sparse"), (0.30, "sparse"),
                        (0.40, "intermediate"), (0.45, "dense"),
                        (x_rcp, "phi_2D=0.82 (external geometric input, NOT derived)"),
                        (0.50, "close-packed contact (TRUE geometric lower bound)")]:
        phi_2d = (2.0 * np.pi / np.sqrt(3.0)) * x_val**2
        r_val = r_sheet_ratio(x_val, nu_PdSi, S3_hex, S5_hex, 0.0)
        print(f"        x = {x_val:.6f} (phi_2D = {phi_2d:.4f}): r_hex = {r_val:.4f}  [{note}]")

    # Verify exact benchmark values at nu = 0.40
    r_hex_050 = r_sheet_ratio(0.50, nu_PdSi, S3_hex, S5_hex, 0.0)
    r_hex_rcp = r_sheet_ratio(x_rcp, nu_PdSi, S3_hex, S5_hex, 0.0)
    r_hex_040 = r_sheet_ratio(0.40, nu_PdSi, S3_hex, S5_hex, 0.0)
    assert abs(r_hex_050 - 0.276946) < 1e-5
    assert abs(r_hex_rcp - 0.347004) < 1e-5
    assert abs(r_hex_040 - 0.559689) < 1e-5

    # Tang et al. (2019, arXiv:1901.05137) MD structural basin energy: 0.008 eV/atom, Omega_a = 17.44 A^3
    e_is_J = 0.008 * 1.602176634e-19
    Omega_a = 17.44e-30
    u_is_density = e_is_J / Omega_a  # 73.49 MPa
    e0_CuZr = 2.0 * 33e9 * (7.0 - 5.0 * 0.37) / (15.0 * (1.0 - 0.37)) * (0.10**2)  # 359.7 MPa
    eta_IS_Tang = u_is_density / e0_CuZr
    assert abs(eta_IS_Tang - 0.2043) < 0.002

    print("      Close-packed lower bound r_hex(x=1/2) & reference packing/aging values across MGs:")
    ratios_hex = []
    for name, nu_v in [("Al88Y7Fe5", 0.30), ("Z2 (FeCuAlZr)", 0.365), ("Vit105 (Zr)", 0.37),
                       ("Pd71Si29 (Glushko 2024)", 0.40), ("Pd40Ni40P20", 0.41)]:
        r_hex = r_sheet_ratio(0.50, nu_v, S3_hex, S5_hex, 0.0)
        A3_v = -5.0 * (2.0 - nu_v) / (7.0 - 5.0 * nu_v)
        A5_pt = 9.0 / (7.0 - 5.0 * nu_v)
        r_hex_pt = 1.0 + 0.5 * (A3_v * S3_hex * 0.5**3 + A5_pt * S5_hex * 0.5**5)
        r_rcp = r_sheet_ratio(x_rcp, nu_v, S3_hex, S5_hex, 0.0)
        r_sq = r_sheet_ratio(0.50, nu_v, S3_sq, S5_sq, 0.0)
        r_aged = r_sheet_ratio(0.50, nu_v, S3_hex, S5_hex, eta_IS_Tang)
        ratios_hex.append(r_hex)
        print(f"        {name:24s} (nu={nu_v:.3f}): hex_bound={r_hex:.4f} (pt_err={r_hex_pt:.4f}), "
              f"x=0.475(phi=0.82)={r_rcp:.4f}, sq_contact={r_sq:.4f}, aged_hex(eta=0.204)={r_aged:.4f}")
    assert (max(ratios_hex) - min(ratios_hex)) / min(ratios_hex) < 0.015

    # Glushko et al. (2024) plane-stress pure-shear conversion (continuum kinematics check)
    conv_vM_to_gamma = 2.0 * (1.0 + nu_PdSi) / np.sqrt(3.0)
    gamma_arr_mid = conv_vM_to_gamma * 0.017
    gamma_arr_lo, gamma_arr_hi = conv_vM_to_gamma * 0.015, conv_vM_to_gamma * 0.019
    gamma_ini_mid = conv_vM_to_gamma * 0.048
    ratio_glushko_mid = 0.017 / 0.048
    assert r_hex_050 < 0.015 / 0.051  # true lower bound lies below experimental range [0.294, 0.422]
    assert abs(gamma_arr_mid - 0.0267) < 0.0020
    print(f"      Glushko et al. (2024) Pd71Si29 pure-shear conversion (nu=0.40, factor={conv_vM_to_gamma:.4f}):")
    print(f"        gamma_max^arr = {gamma_arr_mid:.4f} ({gamma_arr_lo:.4f}-{gamma_arr_hi:.4f}) "
          f"vs Johnson-Samwer 0.0267 +/- 0.0020")
    print(f"        (eps_arr/eps_ini)_exp = {ratio_glushko_mid:.4f} [{0.015/0.051:.3f}, {0.019/0.045:.3f}] "
          f"vs close-packed lower bound = {r_hex_050:.4f}")

    # 1.3b Direct evaluation on genuinely disordered 2D hard-disk STZ packings (nu = 0.40)
    print("[1.3b] Exact 3D ball-averaged sheet threshold on disordered 2D hard-disk STZ packings (nu = 0.40):")
    A3_040 = -5.0 * (2.0 - nu_PdSi) / (7.0 - 5.0 * nu_PdSi)
    A3c_040 = -15.0 * nu_PdSi / (7.0 - 5.0 * nu_PdSi)
    A5_040 = 18.0 / (7.0 - 5.0 * nu_PdSi)
    A5c_040 = 30.0 / (7.0 - 5.0 * nu_PdSi)

    # Exact uncorrelated hard-disk gas (g(r) = Theta(r - 2a)): Sigma_3 = phi_2D, Sigma_5 = phi_2D / 12
    def r_gas_fn(phi_2d, nu_v):
        return 1.0 - (17.0 - 10.0 * nu_v) / (4.0 * (7.0 - 5.0 * nu_v)) * phi_2d

    for phi_g in [0.547, 0.82, np.pi / (2.0 * np.sqrt(3.0))]:
        r_g_analytic = r_gas_fn(phi_g, nu_PdSi)
        r_g_direct = 1.0 + 0.5 * (A3_040 * phi_g + A5_040 * (phi_g / 12.0))
        assert abs(r_g_analytic - r_g_direct) < 1e-14
    assert abs(r_gas_fn(0.547, nu_PdSi) - 0.64445) < 1e-5
    assert abs(r_gas_fn(0.82, nu_PdSi) - 0.46700) < 1e-5
    assert abs(r_gas_fn(np.pi / (2.0 * np.sqrt(3.0)), nu_PdSi) - 0.410515) < 1e-5
    print(f"      Uncorrelated hard-disk gas r_gas(phi, 0.40) = 1 - 0.65*phi: "
          f"phi=0.547 -> {r_gas_fn(0.547, nu_PdSi):.4f}, "
          f"phi=0.82 -> {r_gas_fn(0.82, nu_PdSi):.4f}, "
          f"phi=0.9069 -> {r_gas_fn(np.pi / (2.0 * np.sqrt(3.0)), nu_PdSi):.4f}")

    def eval_2d_packing(pos, L):
        N_p = len(pos)
        phi_p = N_p * np.pi / (L**2)
        Rc = 0.5 * L
        dx_p = pos[:, 0:1] - pos[None, :, 0]
        dz_p = pos[:, 1:2] - pos[None, :, 1]
        dx_p -= L * np.round(dx_p / L)
        dz_p -= L * np.round(dz_p / L)
        r2_p = dx_p**2 + dz_p**2
        np.fill_diagonal(r2_p, np.inf)
        r_p = np.sqrt(r2_p)
        rmin_p = float(np.min(r_p))
        assert rmin_p >= 2.0 - 1e-5, f"Overlapping disks: rmin={rmin_p}"
        mask_p = r_p <= Rc
        inv_r3 = np.where(mask_p, r_p**(-3), 0.0)
        inv_r5 = np.where(mask_p, r_p**(-5), 0.0)
        c2_p = np.where(mask_p, (dx_p**2 - dz_p**2) / np.where(mask_p, r2_p, 1.0), 0.0)
        # Exact periodic minimum-image sum inside r <= L/2 + exact continuum tail for r > L/2
        sig3 = float(np.sum(inv_r3) / N_p) + 2.0 * phi_p / Rc
        sig5 = float(np.sum(inv_r5) / N_p) + (2.0 * phi_p / 3.0) / (Rc**3)
        sig3c = float(np.sum(inv_r3 * c2_p) / N_p)
        sig5c = float(np.sum(inv_r5 * c2_p) / N_p)
        r_iso = 1.0 + 0.5 * (A3_040 * sig3 + A5_040 * sig5)
        r_ex = 1.0 + 0.5 * (A3_040 * sig3 + A3c_040 * sig3c + A5_040 * sig5 + A5c_040 * sig5c)
        z_touch = float(np.sum(r_p < 2.05) / N_p)
        idx6 = np.argpartition(r_p, 6, axis=1)[:, :6]
        ang6 = np.arctan2(np.take_along_axis(dz_p, idx6, axis=1),
                          np.take_along_axis(dx_p, idx6, axis=1))
        psi6_g = float(np.abs(np.mean(np.mean(np.exp(6j * ang6), axis=1))))
        return phi_p, rmin_p, sig3, sig5, r_iso, r_ex, z_touch, psi6_g

    # (i) 2D Random Sequential Adsorption (RSA, deterministic seed=507)
    rng_rsa = np.random.default_rng(507)
    L_rsa = 40.0
    cand_rsa = rng_rsa.uniform(0.0, L_rsa, size=(120000, 2))
    pts_rsa = np.empty((350, 2))
    n_rsa = 0
    for idx_r in range(len(cand_rsa)):
        p_c = cand_rsa[idx_r]
        if n_rsa == 0:
            pts_rsa[0] = p_c
            n_rsa = 1
            continue
        d_r = pts_rsa[:n_rsa] - p_c
        d_r -= L_rsa * np.round(d_r / L_rsa)
        if np.all(d_r[:, 0]**2 + d_r[:, 1]**2 >= 4.0):
            pts_rsa[n_rsa] = p_c
            n_rsa += 1
    phi_rsa, rmin_rsa, s3_rsa, s5_rsa, r_rsa, rex_rsa, zt_rsa, p6_rsa = eval_2d_packing(pts_rsa[:n_rsa], L_rsa)
    x_rsa_eq = np.sqrt(phi_rsa * 2.0 * np.sqrt(3.0) / np.pi) / 2.0
    r_hex_rsa = r_sheet_ratio(x_rsa_eq, nu_PdSi, S3_hex, S5_hex, 0.0)
    assert abs(phi_rsa - 0.5419) < 0.002 and abs(r_rsa - 0.5906) < 0.002 and p6_rsa < 0.05
    print(f"      2D RSA (N={n_rsa}, phi={phi_rsa:.4f}, rmin={rmin_rsa:.4f}a, |<psi6>|={p6_rsa:.3f}, z_touch={zt_rsa:.2f}): "
          f"r_RSA = {r_rsa:.4f} (ex {rex_rsa:.4f}) vs r_hex = {r_hex_rsa:.4f} (diff {r_rsa - r_hex_rsa:+.4f}; vs gas {r_gas_fn(phi_rsa, nu_PdSi):.4f})")

    # (ii) Disordered non-overlapping 2D hard-disk packings via exact harmonic un-overlapping
    def make_disordered_hd(N_p, phi_t, seed_p):
        rng_l = np.random.default_rng(seed_p)
        L_p = np.sqrt(N_p * np.pi / phi_t)
        pos_0 = rng_l.uniform(0.0, L_p, size=(N_p, 2))

        def overlap_energy_grad(x_flat):
            P = x_flat.reshape((N_p, 2))
            dx_p = P[:, 0:1] - P[None, :, 0]
            dz_p = P[:, 1:2] - P[None, :, 1]
            dx_p -= L_p * np.round(dx_p / L_p)
            dz_p -= L_p * np.round(dz_p / L_p)
            r2_p = dx_p**2 + dz_p**2
            np.fill_diagonal(r2_p, 100.0)
            mask_p = r2_p < 4.0
            if not np.any(mask_p):
                return 0.0, np.zeros_like(x_flat)
            r_p = np.sqrt(np.where(mask_p, r2_p, 1.0))
            ov = np.where(mask_p, 2.0 - r_p, 0.0)
            E_ov = 0.25 * float(np.sum(ov**2))
            f_p = np.where(mask_p, -ov / r_p, 0.0)
            return E_ov, np.column_stack([np.sum(f_p * dx_p, axis=1),
                                          np.sum(f_p * dz_p, axis=1)]).ravel()

        res_p = minimize(overlap_energy_grad, pos_0.ravel(), jac=True, method="L-BFGS-B",
                         options={"maxiter": 800, "ftol": 1e-15, "gtol": 1e-12})
        return res_p.x.reshape((N_p, 2)) % L_p, L_p

    print("      Disordered 2D hard-disk packings (N=256, 5 seeds each, rmin >= 2.0000a asserted):")
    r_dis_082_mean = None
    for phi_t in [0.55, 0.72, 0.80, 0.82]:
        outs = [eval_2d_packing(*make_disordered_hd(256, phi_t, 100 + sd)) for sd in range(5)]
        rmin_m = min(o[1] for o in outs)
        s3_m = float(np.mean([o[2] for o in outs]))
        s5_m = float(np.mean([o[3] for o in outs]))
        ri_m, ri_s = float(np.mean([o[4] for o in outs])), float(np.std([o[4] for o in outs]))
        re_m, re_s = float(np.mean([o[5] for o in outs])), float(np.std([o[5] for o in outs]))
        zt_m = float(np.mean([o[6] for o in outs]))
        p6_m = float(np.mean([o[7] for o in outs]))
        x_eq = np.sqrt(phi_t * 2.0 * np.sqrt(3.0) / np.pi) / 2.0
        r_hex_eq = r_sheet_ratio(x_eq, nu_PdSi, S3_hex, S5_hex, 0.0)
        assert p6_m < 0.25, f"Unexpected crystallization at phi={phi_t}: |<psi6>|={p6_m}"
        assert ri_m > r_hex_050  # strictly above crystalline close-packed lower bound 0.2769
        if abs(phi_t - 0.82) < 1e-6:
            r_dis_082_mean = ri_m
            assert abs(ri_m - 0.3506) < 0.001 and abs(ri_m - r_hex_eq) < 0.005
            assert abs(zt_m - 4.08) < 0.2
        print(f"        phi={phi_t:.2f}: rmin={rmin_m:.4f}a, |<psi6>|={p6_m:.3f}, z_touch={zt_m:.2f}, "
              f"Sig3={s3_m:.5f}, Sig5={s5_m:.5f} -> r_dis={ri_m:.4f}+/-{ri_s:.4f} "
              f"(ex {re_m:.4f}+/-{re_s:.4f}) vs r_hex={r_hex_eq:.4f} (diff {ri_m - r_hex_eq:+.4f})")

    # Finite-size check at N=400, phi=0.82
    P400, L400 = make_disordered_hd(400, 0.82, 507)
    _, rmin4, s3_4, s5_4, ri_4, re_4, zt_4, p6_4 = eval_2d_packing(P400, L400)
    assert abs(ri_4 - r_dis_082_mean) < 0.001
    print(f"      Finite-size check (N=400, phi=0.82, rmin={rmin4:.5f}a, |<psi6>|={p6_4:.3f}, z_touch={zt_4:.2f}): "
          f"r_dis = {ri_4:.4f} (ex {re_4:.4f}) vs r_hex = {r_hex_rcp:.4f} (diff {ri_4 - r_hex_rcp:+.4f}, |N=400 - N=256| = {abs(ri_4 - r_dis_082_mean):.4f})")

    # 1.4 Point 2: Barrier & spinodal calculations (separating break-even gamma_0 from nucleation & spinodal!)
    print("[1.4] Point 2 barrier & spinodal analysis (nu = 0.40):")
    # (a) Discrete fixed-eigenstrain 3D close-packed cluster nucleation barrier Delta_Pi_cl*(gamma)
    pts_hex = []
    for m in range(-25, 26):
        for n in range(-25, 26):
            rx = 2.0 * (m + 0.5 * n)
            rz = 2.0 * (np.sqrt(3.0) / 2.0) * n
            pts_hex.append((rx**2 + rz**2, rx, rz))
    pts_hex.sort()
    coords = np.array([[p[1], p[2]] for p in pts_hex[:600]])
    dx = coords[:, 0:1] - coords[None, :, 0]
    dz = coords[:, 1:2] - coords[None, :, 1]
    r2 = dx**2 + dz**2
    np.fill_diagonal(r2, 1.0)
    r_dist = np.sqrt(r2)
    c2phi = (dx**2 - dz**2) / r2
    U_mat = (-(5.0 * (2.0 - nu_PdSi) + 15.0 * nu_PdSi * c2phi) / (7.0 - 5.0 * nu_PdSi)) / r_dist**3 \
            + ((18.0 + 30.0 * c2phi) / (7.0 - 5.0 * nu_PdSi)) / r_dist**5
    np.fill_diagonal(U_mat, 0.0)

    # Greedy minimum-energy cluster growth sequence
    in_cl = np.zeros(len(coords), dtype=bool)
    in_cl[0] = True
    field = U_mat[0].copy()
    U_greedy = np.zeros(501)
    for N_c in range(2, 501):
        cand = np.where(~in_cl, field, np.inf)
        best = int(np.argmin(cand))
        U_greedy[N_c] = U_greedy[N_c - 1] + field[best]
        in_cl[best] = True
        field += U_mat[best]

    print("      (a) Fixed-eigenstrain 3D close-packed cluster-assembly barrier (greedy min-energy path):")
    prev_bar = np.inf
    for g_rat in [0.45, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00]:
        Ns = np.arange(1, 501)
        dPi = Ns * (1.0 - g_rat) + U_greedy[1:]
        idx = int(np.argmax(dPi))
        neg = np.where(dPi <= 0.0)[0]
        N_zero = int(Ns[neg[0]])
        bar = float(dPi[idx])
        assert bar < prev_bar
        prev_bar = bar
        print(f"        gamma/gamma_0 = {g_rat:.2f}: DeltaPi_cl*/E0 = {bar:7.4f} at N* = {Ns[idx]:3d} (DeltaPi <= 0 at N = {N_zero})")
    assert abs(prev_bar) < 1e-14  # vanishes at gamma/gamma_0 = 1.00

    # (b) Continuous-coordinate intra-STZ double-well U_loc(xi) = 16 w E0 xi^2(1-xi)^2
    # Exact Gibbs energy: Pi(xi; g)/E0 = r*xi^2 - g*xi + 16*w*xi^2*(1-xi)^2, so Pi(1)=Pi(0)=0 at g=r!
    # Proves gamma_0 is an energetic break-even strain, NOT a mechanical spinodal (g_spin > r for all w > r/8)!
    def double_well_spinodal(w, r_el):
        disc = 1.0 / 12.0 - r_el / (96.0 * w)
        assert disc > 0.0
        xi_s = 0.5 - np.sqrt(disc)
        g_s = 2.0 * r_el * xi_s + 32.0 * w * xi_s * (1.0 - xi_s) * (1.0 - 2.0 * xi_s)
        # Verify Pi'(xi_s) = 0 and Pi''(xi_s) = 0 analytically
        d1 = 2.0 * r_el * xi_s - g_s + 32.0 * w * xi_s * (1.0 - xi_s) * (1.0 - 2.0 * xi_s)
        d2 = 2.0 * r_el + 32.0 * w * (1.0 - 6.0 * xi_s + 6.0 * xi_s**2)
        assert abs(d1) < 1e-13 and abs(d2) < 1e-13
        assert g_s > r_el  # Landau stability: spinodal strictly exceeds equal-energy break-even load g = r
        # Exact symmetric barrier at equal-energy break-even load g = r_el (where Pi(0) = Pi(1) = 0):
        Pi_be = lambda x: r_el * x**2 - r_el * x + 16.0 * w * x**2 * (1.0 - x)**2
        assert abs(Pi_be(0.0)) < 1e-15 and abs(Pi_be(1.0)) < 1e-15
        xi_min = brentq(lambda x: 2.0 * r_el * x - r_el + 32.0 * w * x * (1.0 - x) * (1.0 - 2.0 * x), 0.0, xi_s)
        bar_be = float(Pi_be(0.5) - Pi_be(xi_min))
        bar_exact = (8.0 * w - r_el)**2 / (64.0 * w)
        assert abs(bar_be - bar_exact) < 1e-14 and bar_be > 0.0
        return xi_s, g_s, bar_be

    print("      (b) Continuous double-well Pi(xi;g)/E0 = r*xi^2 - g*xi + 16*w*xi^2*(1-xi)^2 saddle-node spinodal:")
    for w_val in [0.2, 0.5, 1.0, 2.0, 5.0]:
        xi_i, g_i, bar_i = double_well_spinodal(w_val, 1.0)
        xi_s, g_s, bar_s = double_well_spinodal(w_val, r_hex_050)
        print(f"        w = W_b/E0 = {w_val:3.1f}: iso g_spin/g0 = {g_i:7.4f} (barrier@g0: {bar_i:.4f} E0) | "
              f"hex_sheet g_spin/g0 = {g_s:7.4f} (barrier@g_sh: {bar_s:.4f} E0, ratio sheet/iso = {g_s/g_i:.4f})")

    return S3_hex, S5_hex, S3_sq, S5_sq, x_rcp


# =============================================================================
# PART 2: 3D DILATANT INCLINATION & CONVERGED 90-DEGREE BRANCHING (THEOREM 2)
# =============================================================================

def verify_theorem_2(S3_hex, S5_hex, x_rcp):
    print("\n" + "=" * 78)
    print("THEOREM 2: 3D DILATANT INCLINATION ANGLES & CONVERGED 90-DEGREE BRANCHING")
    print("=" * 78)

    # 2.1 Verify exact 3D dilatant sheet azimuthal average <c3(th)> and <c5(th)>
    a, mu = 1.0, 1.0
    phis = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)
    Rs = np.array([4.0, 8.0])
    M_r = np.column_stack([(a / Rs)**3, (a / Rs)**5])
    max_dil_err = 0.0
    for nu_v in [0.30, 0.37, 0.40]:
        for delta in [0.0, 0.2]:
            eps_d = np.diag([1.0 + delta, -1.0 + delta, delta])
            for deg in [25.0, 45.0, 60.0]:
                th = np.deg2rad(deg)
                avgs = [np.mean([sphere_3d_pair_ball_avg(R * np.cos(th) * np.cos(ph),
                                                         R * np.sin(th) * np.cos(ph),
                                                         R * np.sin(ph), a, mu, nu_v, eps_d)[1]
                                 for ph in phis]) for R in Rs]
                c3_num, c5_num = np.linalg.solve(M_r, avgs)
                c3_ana = ((5.0 * nu_v - 95.0 / 32.0)
                          + 15.0 * (1.0 + nu_v) * delta * np.cos(2.0 * th)
                          + (225.0 / 32.0) * np.cos(4.0 * th)) / (7.0 - 5.0 * nu_v)
                c5_ana = (-(27.0 / 16.0) - (315.0 / 16.0) * np.cos(4.0 * th)) / (7.0 - 5.0 * nu_v)
                max_dil_err = max(max_dil_err, abs(c3_num - c3_ana), abs(c5_num - c5_ana))
    assert max_dil_err < 1e-7
    print(f"[2.1] Exact 3D dilatant sheet formula verified across nu, delta, theta (max err = {max_dil_err:.2e})")

    # Report alpha_3D(nu, x) and kappa_eff(nu, x) across x (transparently showing spacing dependence)
    for nu_v, lbl_mg in [(0.37, "Vit105 / Zr-BMG"), (0.41, "Pd40Ni40P20")]:
        print(f"      {lbl_mg} (nu={nu_v:.2f}) spacing dependence of alpha_3D(nu, x) & tilt cancellation:")
        for x_val in [0.0, 0.30, 0.40, x_rcp, 0.50]:
            denom = 1.0 - (14.0 / 5.0) * (S5_hex / S3_hex) * x_val**2
            alpha_3d = 8.0 * (1.0 + nu_v) / (15.0 * denom)
            kappa_eff = 1.0 - 4.0 * (1.0 + nu_v) * S3_hex * x_val**3 / (15.0 * denom)
            assert kappa_eff > 0.0
            dC_inv = np.cos(np.deg2rad(2.0 * 42.0)) / alpha_3d
            dT_inv = -np.cos(np.deg2rad(2.0 * 54.0)) / alpha_3d
            print(f"        x={x_val:.4f}: alpha_3D={alpha_3d:.4f}, kappa_eff={kappa_eff:.4f} "
                  f"(cancel {(1-kappa_eff)*100:4.1f}%), inv(42/54 deg): dC={dC_inv:.3f}, dT={dT_inv:.3f}")

    denom_hex = 1.0 - (14.0 / 5.0) * (S5_hex / S3_hex) * 0.25
    keff_incomp = 1.0 - 4.0 * 1.5 * S3_hex * 0.125 / (15.0 * denom_hex)
    assert keff_incomp > 0.03
    print(f"      Strict convexity check at incompressible limit nu=0.50, x=0.50: kappa_eff = {keff_incomp:.4f} > 0")

    # 2.2 Converged 90-degree intersection branching across hex_col, hex_row, and sq close-packed sheets
    # Uses exact closed-form U_pair_3d_shear_exact + exact analytic half-plane tail integral!
    nu_p = 0.40

    def tip_assist_converged(dy_over_w, lat='hex_col', Rcut=160.0):
        if lat == 'sq':
            A_cell = 4.0
            xp = 2.0
            mmax = int(np.ceil(Rcut / 2.0)) + 2
            ms = np.arange(0, mmax)
            ns = np.arange(-mmax, mmax + 1)
            MM, NN = np.meshgrid(ms, ns, indexing='ij')
            X = xp + 2.0 * MM
            Z = 2.0 * NN
        elif lat == 'hex_col':
            A_cell = 2.0 * np.sqrt(3.0)
            xp = 2.0
            nmax = int(np.ceil(Rcut / np.sqrt(3.0))) + 2
            mmax = int(np.ceil(Rcut / 2.0)) + nmax + 2
            xs, zs = [], []
            for n in range(-nmax, nmax + 1):
                z = np.sqrt(3.0) * n
                m_hi = int(np.floor(-0.5 * n + 1e-12))
                ms = np.arange(m_hi - mmax, m_hi + 1)
                xj = 2.0 * ms + n
                mask = (xp - xj)**2 + z**2 <= Rcut**2
                xs.append(xp - xj[mask])
                zs.append(np.full(int(np.sum(mask)), -z))
            X = np.concatenate(xs)
            Z = np.concatenate(zs)
        elif lat == 'hex_row':
            # Next valid close-packed hexagonal site ahead of x <= 0 is (sqrt(3), 0, 1.0)
            # (equidistant r_min = 2a from (0,0,0) and (0,0,2); avoids overlap at (sqrt(3),0,0)!)
            A_cell = 2.0 * np.sqrt(3.0)
            xp, zp = np.sqrt(3.0), 1.0
            kmax = int(np.ceil(Rcut / np.sqrt(3.0))) + 2
            nmax = int(np.ceil(Rcut / 2.0)) + 2
            xs, zs = [], []
            for k in range(0, kmax):
                xj = -k * np.sqrt(3.0)
                ns = np.arange(-nmax, nmax + 1)
                zj = 2.0 * ns + (1.0 if k % 2 == 1 else 0.0)
                mask = (xp - xj)**2 + (zp - zj)**2 <= Rcut**2
                xs.append(np.full(int(np.sum(mask)), xp - xj))
                zs.append(zp - zj[mask])
            X = np.concatenate(xs)
            Z = np.concatenate(zs)
        else:
            raise ValueError(lat)

        r2 = X**2 + Z**2
        inc = r2 <= Rcut**2
        X, Z = X[inc], Z[inc]
        Y = np.full_like(X, dy_over_w * 2.0)
        assert float(np.min(np.sqrt(X**2 + Y**2 + Z**2))) >= 2.0 - 1e-9  # enforce non-overlapping spheres!
        u_b = U_pair_3d_shear_exact(X, Y, Z, 1.0, nu_p)
        tail = (np.pi / (A_cell * Rcut)) * (5.0 * (2.0 - nu_p) / (7.0 - 5.0 * nu_p))
        return float(-np.sum(u_b) + tail)

    print(f"[2.2] Converged 90-deg intersection branching (Glushko et al. 2024 Fig. 4, nu={nu_p:.2f}, Rcut=160a + exact tail):")
    for lat in ['hex_col', 'hex_row', 'sq']:
        Phi0_80 = tip_assist_converged(0.0, lat, 80.0)
        Phi0 = tip_assist_converged(0.0, lat, 160.0)
        assert abs(Phi0 - Phi0_80) < 1e-4
        Phi1 = tip_assist_converged(1.0, lat, 160.0)
        Phi125 = tip_assist_converged(1.25, lat, 160.0)
        d_shadow = brentq(lambda d: tip_assist_converged(d, lat, 160.0), 0.45, 0.95)
        d_branch_36 = brentq(lambda d: (Phi0 - tip_assist_converged(d, lat, 160.0)) - 0.36, 0.25, 0.85)
        assert Phi0 > 0.47 and Phi1 < -0.05
        assert 0.70 < d_shadow < 0.85
        assert 0.45 < d_branch_36 < 0.62
        print(f"      {lat:8s}: Phi(0)={Phi0:+.4f}, Phi(1)={Phi1:+.4f}, Phi(1.25)={Phi125:+.4f} | "
              f"d_shadow/w={d_shadow:.3f}, d_branch(36%)/w={d_branch_36:.3f}, max_soft(d=w)={Phi0-Phi1:.3f}")


# =============================================================================
# PART 3: DENSITY ASYMMETRY, AIRY DECAY & COARSENING/ENTHALPY AUDIT (THEOREM 3)
# =============================================================================

def verify_theorem_3():
    print("\n" + "=" * 78)
    print("THEOREM 3: DENSITY ASYMMETRY, AIRY DECAY & HONEST COARSENING/ENTHALPY AUDIT")
    print("=" * 78)

    # 3.1 Exact 3D Eshelby shear divergence & RBZ (2024, arXiv:2407.07733 Table 1) asymmetry
    nu3, a = 0.37, 1.0
    eps_yz = np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])
    X, Y, Z = 0.7, 1.3, 2.1
    h = 1e-30
    div_num = (np.imag(sphere_3d_u_out(X + 1j * h, Y, Z, a, nu3, eps_yz)[0])
               + np.imag(sphere_3d_u_out(X, Y + 1j * h, Z, a, nu3, eps_yz)[1])
               + np.imag(sphere_3d_u_out(X, Y, Z + 1j * h, a, nu3, eps_yz)[2])) / h
    r = np.sqrt(X**2 + Y**2 + Z**2)
    div_ana = -2.0 * (1.0 - 2.0 * nu3) / (1.0 - nu3) * (a / r)**3 * (Y * Z / r**2)
    assert abs(div_num - div_ana) < 1e-14

    eps_dil, C_rbz = 1.002, 0.0038  # arXiv:2407.07733 Table 1 (Vitreloy 105, lambda = 422 nm)
    drho_min = 1.0 / (eps_dil * (1.0 + C_rbz)) - 1.0
    drho_max = 1.0 / (eps_dil * (1.0 - C_rbz)) - 1.0
    asym_ratio = abs(drho_min) / drho_max
    asym_exact = ((eps_dil * (1.0 + C_rbz) - 1.0) / (1.0 - eps_dil * (1.0 - C_rbz))) * ((1.0 - C_rbz) / (1.0 + C_rbz))
    assert abs(asym_ratio - asym_exact) < 1e-12
    print(f"[3.1] 3D Eshelby div(u) identity verified (err = {abs(div_num - div_ana):.2e})")
    print(f"      Vit105 (RBZ 2024, arXiv:2407.07733 Table 1, lam=422 nm): drho_min = {drho_min*100:.3f}%, "
          f"drho_max = {drho_max*100:+.3f}%, asymmetry |min|/max = {asym_ratio:.2f}; "
          f"exclusive-dilation bound eps_dil-1 >= {C_rbz/(1-C_rbz):.5f}")

    # 3.2 Exact 2D Airy biharmonic half-space z-invariance of tau_compat(y)
    k_w, C1, C2 = 0.042, 1.27, 1.0
    for yv in [0.0, 25.0, 75.0]:
        taus = []
        for zv in [0.0, 13.7, 39.2, 88.1]:
            syy = -k_w**2 * (C1 + C2 * k_w * yv) * np.exp(-k_w * yv) * np.cos(k_w * zv)
            szz = k_w**2 * (C1 - 2.0 * C2 + C2 * k_w * yv) * np.exp(-k_w * yv) * np.cos(k_w * zv)
            syz = k_w**2 * (C2 - C1 - C2 * k_w * yv) * np.exp(-k_w * yv) * np.sin(k_w * zv)
            taus.append(np.sqrt(0.25 * (szz - syy)**2 + syz**2))
        tau_ana = k_w**2 * abs((C1 - C2) + C2 * k_w * yv) * np.exp(-k_w * yv)
        assert max(abs(t - tau_ana) for t in taus) < 1e-14
    print("[3.2] Exact Airy half-space z-invariance of tau_compat(y) and exp(-k y) decay verified to 1e-14")

    # 3.3 He et al. (2016) parameter-anchored dissolution check + HONEST coarsening & enthalpy audit (Point 3)
    gamma_int = 0.3
    V_m = 11.4e-6
    X_eq = 0.13
    R_gas = 8.314462618
    k_B = 1.380649e-23
    T_room = 298.0
    T_c = 1410.0
    t_load = 280.0
    a_at = 0.256e-9
    d0_nm = 3.3
    w_core_nm = 15.0
    du_nm = 100.0

    K_LSW = 8.0 * gamma_int * V_m * X_eq / (9.0 * R_gas * T_room)
    D_edge = ((5.0e-9)**3 - (0.5 * d0_nm * 1e-9)**3) / (K_LSW * t_load)
    eta_SE = k_B * T_room / (3.0 * np.pi * a_at * D_edge)
    dot_gamma_Martin = (6.0 * D_edge / a_at**2) * (T_c / T_room - 1.0)
    gamma_diss_geom = (d0_nm * 1e-9) / (2.0 * a_at)
    gamma_core = du_nm / w_core_nm
    assert gamma_core > gamma_diss_geom
    assert 2.0e-18 < D_edge < 3.5e-18
    assert 8.0e2 < dot_gamma_Martin < 1.1e3

    print(f"[3.3] He et al. (2016) Z2 parameter-anchored core dissolution consistency check:")
    print(f"      K_LSW = {K_LSW:.4e} m, D_edge = {D_edge:.3e} m^2/s, eta_SE = {eta_SE:.2e} Pa.s")
    print(f"      Martin ballistic threshold = {dot_gamma_Martin:.2e} s^-1; geometric thinning gamma_diss = {gamma_diss_geom:.2f} < gamma_core = {gamma_core:.2f}")

    # Point 3a: SAZ coarsening profile sensitivity audit (WITHDRAWING "zero-fit" claim)
    y_fig3b = np.array([7.5, 25.0, 50.0, 75.0, 100.0, 150.0, 200.0])
    d_fig3b = np.array([9.2, 7.0, 5.2, 4.3, 3.8, 3.4, 3.3])  # digitized guide curve; edge point 9.2 nm anchored!

    def coarsen_rmse(l_D):
        d_p = (d0_nm**3 + (9.2**3 - d0_nm**3) * np.exp(-(y_fig3b - 0.5 * w_core_nm) / l_D))**(1.0 / 3.0)
        rmse_all = float(np.sqrt(np.mean((d_p - d_fig3b)**2)))
        rmse_interior = float(np.sqrt(np.mean((d_p[1:] - d_fig3b[1:])**2)))
        return rmse_all, rmse_interior, d_p

    rmse_150, rmse_150_int, _ = coarsen_rmse(150.0 / (2.0 * np.pi))
    rmse_422, rmse_422_int, _ = coarsen_rmse(422.0 / (2.0 * np.pi))
    res_fit = minimize_scalar(lambda lD: coarsen_rmse(lD)[0]**2, bounds=(5.0, 200.0), method='bounded')
    lD_fit = float(res_fit.x)
    rmse_fit, rmse_fit_int, _ = coarsen_rmse(lD_fit)

    assert abs(rmse_150 - 0.157) < 0.005
    assert abs(rmse_422 - 1.787) < 0.01  # confirms reviewer's ~1.8 nm for RBZ Table 1 lam = 422 nm!
    assert abs(lD_fit - 22.28) < 0.1
    print("      Point 3a — SAZ coarsening sensitivity audit (d_edge=9.2 nm anchored to first point; NOT zero-fit):")
    print(f"        Vit105 HS-2017 (arXiv:1701.04864 Tab 1, lam=150 nm, l_D=23.87 nm): RMSE(all)={rmse_150:.3f} nm, RMSE(excl edge)={rmse_150_int:.3f} nm")
    print(f"        Vit105 RBZ-2024 (arXiv:2407.07733 Tab 1, lam=422 nm, l_D=67.16 nm): RMSE(all)={rmse_422:.3f} nm, RMSE(excl edge)={rmse_422_int:.3f} nm")
    print(f"        Calibrated least-squares fit (l_D={lD_fit:.2f} nm, lam_eff={2*np.pi*lD_fit:.1f} nm): RMSE(all)={rmse_fit:.3f} nm, RMSE(excl edge)={rmse_fit_int:.3f} nm")

    # Point 3b: Pan et al. (2011) enthalpy rescaling sensitivity audit (WITHDRAWING enthalpy prediction)
    H_slab = 80e-6
    DeltaH_slab = 1.7  # kJ/mol measured over 80 um slab (Pan et al. 2011, as quoted in He et al. 2016)
    DeltaH_boxcar_core = DeltaH_slab * (H_slab / 20e-9)  # 6800 kJ/mol = 6.8 MJ/mol
    assert abs(DeltaH_boxcar_core - 6800.0) < 1e-9
    print("      Point 3b — Pan et al. (2011) enthalpy rescaling audit (H_slab = 80 um, DeltaH_slab = 1.7 kJ/mol; NOT a prediction):")
    print(f"        Boxcar 20 nm core: DeltaH_core = {DeltaH_boxcar_core:.1f} kJ/mol ({DeltaH_boxcar_core/1000:.1f} MJ/mol)")
    for lbl, L_saz in [("20 nm (core decay)", 20e-9),
                       ("23.87 nm (Airy l_D for lam=150 nm)", 150e-9 / (2.0 * np.pi)),
                       ("67.16 nm (Airy l_D for lam=422 nm)", 422e-9 / (2.0 * np.pi)),
                       ("100 nm (He et al. Fig 3b slip offset)", 100e-9),
                       ("1 um", 1e-6),
                       ("10 um", 10e-6),
                       ("80 um (assumed = H_slab / Pan half-zone)", 80e-6)]:
        eff = (2.0 * L_saz / H_slab) * (1.0 - np.exp(-H_slab / (2.0 * L_saz)))
        dh_peak = DeltaH_slab / eff
        if abs(L_saz - 100e-9) < 1e-12:
            assert abs(dh_peak - 680.0) < 0.1  # confirms several hundred kJ/mol!
        if abs(L_saz - 80e-6) < 1e-12:
            assert abs(dh_peak - 2.1603) < 0.01  # confirms 2.16 kJ/mol is merely rescaling with assumed 80 um!
        print(f"        L_SAZ = {lbl:42s}: eff_frac = {eff:.6f}, DeltaH_peak = {dh_peak:8.2f} kJ/mol")


# =============================================================================
# PART 4 & 5: ELASTODYNAMIC-STZ DISPERSION & QUASI-STATIC MULTIPLICATION
# =============================================================================

def verify_theorems_4_and_5():
    print("\n" + "=" * 78)
    print("THEOREMS 4 & 5: ELASTODYNAMIC-STZ DISPERSION & QUASI-STATIC MULTIPLICATION")
    print("=" * 78)

    # 4.1 Exact cubic dispersion relation & shifted-cubic verification (fixing float64 cancellation)
    G = 33e9
    rho = 6600.0
    c_s = np.sqrt(G / rho)
    tau_y = 0.86e9
    c0 = 1.0
    chi_inf = 0.15
    chi_0_lin = 0.065
    a_STZ = 1.5e-9
    m_s = 15.0
    E_c = c0 * tau_y

    print(f"[4.1] Zr-BMG elastodynamic-STZ wavelength selection (c_s = {c_s:.1f} m/s, chi_0 = {chi_0_lin}):")
    for dg in [1e-4, 1e-1, 1e2, 1e5]:
        a_s = G * m_s * dg / tau_y
        a_c = G * dg / (chi_0_lin**2)
        b_s = (dg / E_c) * (1.0 - chi_0_lin / chi_inf) * (1.0 + m_s)
        b_c = (tau_y * dg / E_c) * ((1.0 - chi_0_lin / chi_inf) / (chi_0_lin**2) - 1.0 / chi_inf)
        Gamma_c = a_c * b_s
        D_chi = a_STZ**2 * dg
        Delta_0 = Gamma_c - a_s * b_c
        Delta_0_id = (G * dg**2 / E_c) * ((1.0 - chi_0_lin / chi_inf) / (chi_0_lin**2) + m_s / chi_inf)
        assert Delta_0 > 0.0 and abs(Delta_0 - Delta_0_id) / Delta_0_id < 1e-13

        k_ana = (Gamma_c * b_c / (D_chi * c_s**2))**0.25
        # Verify exact G-cancellation and rho^(-1/4) dimensional scaling: lambda_* ~ (a_STZ^2 E_c^2 / (rho tau_y))^(1/4) chi_0 / sqrt(dg)
        k_ana_G2 = (((2.0 * G * dg / chi_0_lin**2) * b_s) * b_c / (D_chi * (2.0 * G / rho)))**0.25
        assert abs(k_ana_G2 - k_ana) < 1e-14 * k_ana

        # Solve shifted cubic for u = b_c - omega > 0 directly (zero float64 cancellation!)
        def u_exact(k):
            u = D_chi * k**2 + Gamma_c * b_c / (c_s**2 * k**2 + b_c**2 + a_s * b_c)
            for _ in range(30):
                w = b_c - u
                u_new = D_chi * k**2 + Gamma_c * w / (c_s**2 * k**2 + w**2 + a_s * w)
                if abs(u_new - u) <= 1e-16 * abs(u_new):
                    u = u_new
                    break
                u = u_new
            # Verify residual of shifted cubic dispersion relation directly in u = b_c - omega
            w = b_c - u
            res_cub = (D_chi * k**2 - u) * (w**2 + a_s * w + c_s**2 * k**2) + Gamma_c * w
            assert abs(res_cub) < 1e-12 * max(Gamma_c * abs(w), c_s**2 * k**2 * abs(u))
            return u

        res = minimize_scalar(lambda logk: u_exact(np.exp(logk)),
                              bounds=(np.log(0.2 * k_ana), np.log(5.0 * k_ana)),
                              method='bounded', options={'xatol': 1e-12})
        k_num = float(np.exp(res.x))
        lam_num_um = 2.0 * np.pi / k_num * 1e6
        lam_ana_um = 2.0 * np.pi / k_ana * 1e6
        rel_err = abs(k_ana / k_num - 1.0)
        assert rel_err < 1e-5
        print(f"      dot_gamma = {dg:7.1e} s^-1: lam*_exact = {lam_num_um:10.3f} um, "
              f"lam*_closed = {lam_ana_um:10.3f} um (rel err = {rel_err:.2e})")

    # 4.2 Full nonlinear spectral-RK4 integration of coupled elastodynamic-STZ PDE
    mu_star = G / tau_y
    chi_0 = 0.058
    pref = 2.0e7

    def C_stz(s):
        return np.where(s > 0.0, -2.0 + s + np.exp(-s) * (2.0 + s), 0.0)

    def q_pl_fn(s, chi, sy=1.0):
        sr = s / sy
        active = sr > 1.0
        sr_s = np.where(active, sr, 1.0)
        return np.where(active, pref * C_stz(sr_s) * (1.0 - 1.0 / sr_s) * np.exp(-1.0 / chi), 0.0)

    s_m = brentq(lambda s: pref * (-2.0 + s + np.exp(-s) * (2.0 + s)) * (1.0 - 1.0 / s) * np.exp(-1.0 / chi_0) - 1.0,
                 1.0001, 20.0)
    h_s = 1e-6
    dq_ds = (q_pl_fn(s_m + h_s, chi_0) - q_pl_fn(s_m - h_s, chi_0)) / (2.0 * h_s)
    a_c_d = mu_star / (chi_0**2)
    b_s_d = (1.0 / c0) * (chi_inf - chi_0) * (1.0 + s_m * dq_ds)
    b_c_d = (s_m / c0) * ((chi_inf - chi_0) / (chi_0**2) - 1.0)
    Gamma_d = a_c_d * b_s_d

    D_star = 2.0e-4
    N = 192
    k_fft = 2.0 * np.pi * np.fft.rfftfreq(N, d=1.0 / N)
    y = np.linspace(0.0, 1.0, N, endpoint=False)
    rng = np.random.default_rng(7)
    noise = sum(np.cos(2.0 * np.pi * m * y + rng.uniform(0.0, 2.0 * np.pi)) for m in range(1, 25))
    noise = 5e-4 * noise / np.std(noise)

    print("[4.2] Full nonlinear elastodynamic-STZ PDE onset multi-band nucleation:")
    onset_counts = []
    for n_target in [2.0, 4.0, 6.0]:
        k_t = 2.0 * np.pi * n_target
        c_s_hat2 = Gamma_d * b_c_d / (D_star * k_t**4)
        eps_in = mu_star / c_s_hat2
        c_s_hat = np.sqrt(c_s_hat2)
        dx = 1.0 / N
        dt = min(0.3 * dx / c_s_hat, 0.15 * dx**2 / D_star, 1.5e-4)
        chi = chi_0 + noise.copy()
        s = np.full(N, 1.0)
        u_t = np.zeros(N)
        t = 0.0
        n_bands = 0
        while t < 0.10:
            def rhs(u_a, s_a, c_a):
                du_dy = np.fft.irfft(1j * k_fft * np.fft.rfft(u_a), n=N)
                ds_dy = np.fft.irfft(1j * k_fft * np.fft.rfft(s_a), n=N)
                d2c = np.fft.irfft(-(k_fft**2) * np.fft.rfft(c_a), n=N)
                q = q_pl_fn(s_a, np.clip(c_a, 0.01, 0.5))
                return ds_dy / eps_in, mu_star * (1.0 + du_dy - q), (1.0 / c0) * s_a * q * (chi_inf - c_a) + D_star * d2c
            k1 = rhs(u_t, s, chi)
            k2 = rhs(u_t + 0.5 * dt * k1[0], s + 0.5 * dt * k1[1], chi + 0.5 * dt * k1[2])
            k3 = rhs(u_t + 0.5 * dt * k2[0], s + 0.5 * dt * k2[1], chi + 0.5 * dt * k2[2])
            k4 = rhs(u_t + dt * k3[0], s + dt * k3[1], chi + dt * k3[2])
            u_t += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            s += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
            chi += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
            t += dt
            if np.max(chi) >= 0.12:
                is_pk = (chi > np.roll(chi, 1)) & (chi > np.roll(chi, -1)) & (chi > 0.085)
                n_bands = int(np.sum(is_pk))
                break
        onset_counts.append(n_bands)
        print(f"      Analytical n* = {n_target:.1f} (c_s_hat = {c_s_hat:6.1f}): onset at gamma = {t:.4f}, bands nucleated = {n_bands}")
    assert onset_counts[0] < onset_counts[1] < onset_counts[2]

    # 5.1 Quasi-static STZ PDE with phenomenological back-stress pinning & spatial heterogeneity
    def run_seq_mult(k_pin, het_amp=0.06, n_het=12, t_end=0.50):
        rng_m = np.random.default_rng(11)
        sy = np.ones(N)
        if het_amp > 0.0:
            hf = sum(rng_m.normal() * np.cos(2.0 * np.pi * m * y + rng_m.uniform(0.0, 2.0 * np.pi))
                     for m in range(4, n_het + 4))
            sy = 1.0 + het_amp * hf / np.std(hf)
        chi = chi_0 + 5e-4 * np.cos(2.0 * np.pi * y)
        gp = np.zeros(N)
        s = 1.0
        D_s = 1.0e-4
        dx = 1.0 / N
        dt = min(0.15 * dx**2 / D_s, 2e-4)
        nsteps = int(np.ceil(t_end / dt))
        dt = t_end / nsteps
        snaps = {}
        for step in range(1, nsteps + 1):
            def rhs(sv, ca, gpa):
                d2c = np.fft.irfft(-(k_fft**2) * np.fft.rfft(ca), n=N)
                seff = np.maximum(sv - k_pin * gpa, 0.0)
                q = q_pl_fn(seff, np.clip(ca, 0.01, 0.5), sy)
                return mu_star * (1.0 - np.mean(q)), (1.0 / c0) * seff * q * (chi_inf - ca) + D_s * d2c, q
            k1 = rhs(s, chi, gp)
            k2 = rhs(s + 0.5 * dt * k1[0], chi + 0.5 * dt * k1[1], gp + 0.5 * dt * k1[2])
            k3 = rhs(s + 0.5 * dt * k2[0], chi + 0.5 * dt * k2[1], gp + 0.5 * dt * k2[2])
            k4 = rhs(s + dt * k3[0], chi + dt * k3[1], gp + dt * k3[2])
            s += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            chi += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
            gp += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
            t = step * dt
            for tg in [0.10, 0.25, 0.50]:
                if tg not in snaps and t >= tg - 0.5 * dt:
                    is_pk = (gp > np.roll(gp, 1)) & (gp > np.roll(gp, -1)) & (gp > 0.6)
                    snaps[tg] = (int(np.sum(is_pk)), float(np.max(gp)), float(s))
        return snaps

    s_mono = run_seq_mult(0.0, het_amp=0.0)
    s_weak = run_seq_mult(0.10, het_amp=0.06)
    s_z2 = run_seq_mult(0.25, het_amp=0.06)
    assert s_mono[0.50][0] == 1 and s_mono[0.50][1] > 6.0
    assert s_z2[0.50][0] >= 6 and abs(s_z2[0.10][1] - s_z2[0.50][1]) < 0.05
    print("[5.1] Quasi-static STZ PDE sequential shear-band multiplication (phenomenological pinning):")
    for lbl, sn in [("Monolithic (k_pin=0, homogeneous)", s_mono),
                    ("Weak pinning (k_pin=0.10, 6% het)", s_weak),
                    ("Pinned/het Z2-like (k_pin=0.25, 6% het)", s_z2)]:
        txt = " | ".join([f"eps={g:.2f}: N_SB={v[0]}, max_gp={v[1]:.2f}, s={v[2]:.2f}" for g, v in sn.items()])
        print(f"      {lbl:40s} => {txt}")

    # 5.2 Kinematic spacing consistency check against He et al. (2016) Z2
    H_Z2 = 3.0e-3
    E_Z2 = 86e9
    th_Z2 = np.deg2rad(42.0)
    du_small_lo = H_Z2 * 1.0e6 / (E_Z2 * np.cos(th_Z2)) * 1e9
    du_small_hi = H_Z2 * 3.0e6 / (0.8 * E_Z2 * np.cos(th_Z2)) * 1e9
    lam_110_lo = 40.0 * np.sin(th_Z2) * np.cos(th_Z2) / 1.10
    lam_110_hi = 100.0 * np.sin(th_Z2) * np.cos(th_Z2) / 1.10
    assert 15.0 <= lam_110_lo <= 25.0 and 40.0 <= lam_110_hi <= 50.0
    print(f"[5.2] He et al. (2016) Z2 kinematic spacing consistency check:")
    print(f"      Minor serration offset (1-3 MPa, H=3 mm, E~86 GPa): {du_small_lo:.1f}-{du_small_hi:.1f} nm (Fig. 3b: ~100 nm)")
    print(f"      Kinematic spacing at eps_p = 110% for du_arr = 40-100 nm: {lam_110_lo:.1f}-{lam_110_hi:.1f} nm "
          f"(observed TEM: 20-50 nm, interaction zones 15-30 nm)")


def main():
    t0 = time.time()
    S3_hex, S5_hex, S3_sq, S5_sq, x_rcp = verify_theorem_1()
    verify_theorem_2(S3_hex, S5_hex, x_rcp)
    verify_theorem_3()
    verify_theorems_4_and_5()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
