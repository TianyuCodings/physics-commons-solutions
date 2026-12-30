#!/usr/bin/env python3
"""
Verification suite for PC-000080 (Revision Round 2):
Exact Azimuthal-Mode Radiative Transfer, Finite-Extent & Compton-Recoil Beaming
Analysis, Extended Outflow/Klein-Nishina Monte Carlo Grid, and Accretor-Type
Bounds in Ultraluminous X-Ray Source Funnels.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
All Monte Carlo checks use fixed RNG seeds for bit-for-bit reproducibility.
"""

import time
import numpy as np
from scipy import integrate, linalg, optimize, special
from numpy.polynomial.legendre import leggauss

t_start = time.time()

# ==============================================================================
# 1. EXACT CYLINDER & CONE AZIMUTHAL KERNELS, ANTIDERIVATIVES, AND EIGENVALUES
# ==============================================================================
print("=" * 80)
print("SECTION 1: EXACT AZIMUTHAL KERNELS, CONE-TO-CYLINDER REDUCTION & EIGENVALUES")
print("=" * 80)

def K0_cyl(u):
    u = np.abs(u)
    w = np.sqrt(u**2 + 4.0)
    w3 = w**3
    return (6.0 * u**2 + 32.0) / (w3 * (w3 + u * (u**2 + 6.0)))

def K1_cyl(u):
    u = np.abs(u)
    w = np.sqrt(u**2 + 4.0)
    w3 = w**3
    return -u * (4.0 * u**2 + 18.0) / (w3 * (u * w3 + u**4 + 6.0 * u**2 + 6.0))

def F0_cyl(s):
    sgn = np.sign(s)
    a = np.abs(s)
    return sgn * 0.5 * (a - (a**2 + 2.0) / np.sqrt(a**2 + 4.0) + 1.0)

def F1_cyl(s):
    sgn = np.sign(s)
    a = np.abs(s)
    return sgn * (1.0 / 6.0) * (a**3 - (a**4 + 2.0 * a**2 - 2.0) / np.sqrt(a**2 + 4.0) - 1.0)

def K_cone_m(s, th, m):
    st, ct = np.sin(th), np.cos(th)
    u_eff = 2.0 * np.abs(np.sinh(0.5 * s)) / st
    kc = K0_cyl(u_eff) if m == 0 else K1_cyl(u_eff)
    return np.exp(s) * (ct**2 / st) * kc

def lam1_cone(th):
    v1, _ = integrate.quad(lambda s: K_cone_m(s, th, 1), -50.0, 0.0, limit=200)
    v2, _ = integrate.quad(lambda s: K_cone_m(s, th, 1), 0.0, 50.0, limit=200)
    return v1 + v2

# 1a. Verify closed-form K0_cyl, K1_cyl against direct azimuthal quadrature
max_err_cyl = 0.0
for s in [0.01, 0.1, 0.5, 1.0, 2.0, 5.0]:
    k0_num, _ = integrate.quad(
        lambda dp: (4.0 / np.pi) * (np.sin(0.5 * dp)**4) / (s**2 + 4.0 * np.sin(0.5 * dp)**2)**2,
        -np.pi, np.pi, limit=200
    )
    k1_num, _ = integrate.quad(
        lambda dp: (4.0 / np.pi) * (np.sin(0.5 * dp)**4) * np.cos(dp) / (s**2 + 4.0 * np.sin(0.5 * dp)**2)**2,
        -np.pi, np.pi, limit=200
    )
    max_err_cyl = max(max_err_cyl, abs(K0_cyl(s) - k0_num), abs(K1_cyl(s) - k1_num))
    assert K0_cyl(s) > 0.0
    assert K1_cyl(s) < 0.0
assert max_err_cyl < 1e-13
print(f"Closed-form K0_cyl(s)>0, K1_cyl(s)<0 verified vs quadrature: max_err = {max_err_cyl:.2e}")

# 1b. Verify exact antiderivatives F0_cyl, F1_cyl
max_err_ant = 0.0
for s in [0.1, 0.5, 1.0, 3.0, 10.0]:
    n0, _ = integrate.quad(K0_cyl, 0.0, s, limit=200)
    n1, _ = integrate.quad(K1_cyl, 0.0, s, limit=200)
    max_err_ant = max(max_err_ant, abs(F0_cyl(s) - n0), abs(F1_cyl(s) - n1))
assert max_err_ant < 1e-13
print(f"Exact elementary antiderivatives F0_cyl, F1_cyl verified:    max_err = {max_err_ant:.2e}")

# 1c. Verify infinite-cylinder eigenvalues lambda_m = -1/(4m^2 - 1) and second moment 8/3
for m in range(5):
    def Km_of_s(s, m_val=m):
        val, _ = integrate.quad(
            lambda dp: (4.0 / np.pi) * (np.sin(0.5 * dp)**4) * np.cos(m_val * dp)
                       / (s**2 + 4.0 * np.sin(0.5 * dp)**2)**2,
            -np.pi, np.pi, limit=200
        )
        return val
    lam_num, _ = integrate.quad(lambda s: 2.0 * Km_of_s(s), 0.0, np.inf, limit=200)
    lam_ana = -1.0 / (4 * m**2 - 1)
    assert abs(lam_num - lam_ana) < 1e-10
    print(f"  Cylinder eigenvalue m={m}: numerical={lam_num:+.12f}, exact -1/(4m^2-1)={lam_ana:+.12f}")

I2_cyl, _ = integrate.quad(lambda u: 2.0 * (u**2) * K0_cyl(u), 0.0, np.inf, limit=300)
assert abs(I2_cyl - 8.0 / 3.0) < 1e-10
print(f"  Cylinder second moment int s^2 K0_cyl(s) ds = {I2_cyl:.12f} (exact 8/3 = {8/3:.12f}, D = 4/3)")

# 1d. Verify exact cone-to-cylinder reduction identity & cone eigenvalues
max_err_red = 0.0
for th_deg in [10.0, 30.0, 45.0]:
    th = np.deg2rad(th_deg)
    st, ct = np.sin(th), np.cos(th)
    for s in [-1.5, -0.3, 0.2, 1.2]:
        for m in [0, 1]:
            num, _ = integrate.quad(
                lambda dp: (1.0 / (4.0 * np.pi)) * np.exp(s) * (st**3) * (ct**2) * (np.sin(0.5 * dp)**4) * np.cos(m * dp)
                           / (np.sinh(0.5 * s)**2 + (st**2) * (np.sin(0.5 * dp)**2))**2,
                -np.pi, np.pi, limit=200
            )
            ana = K_cone_m(s, th, m)
            max_err_red = max(max_err_red, abs(num - ana))
            if m == 1:
                assert ana < 0.0
assert max_err_red < 1e-13
print(f"Cone-to-cylinder reduction identity verified:                max_err = {max_err_red:.2e}")

res_lam1_min = optimize.minimize_scalar(lam1_cone, bounds=(0.01, np.pi / 2.0 - 0.01), method='bounded')
th_cross = optimize.brentq(lambda th: lam1_cone(th) + 1.0 / 3.0, np.deg2rad(20.0), np.deg2rad(35.0))
a_cross = 2.0 / (np.sin(th_cross)**2)
print(f"Cone lam1 minimum = {res_lam1_min.fun:.10f} at th = {np.rad2deg(res_lam1_min.x):.6f} deg")
print(f"Cone lam1 crosses -1/3 at th = {np.rad2deg(th_cross):.4f} deg (a_inf = {a_cross:.4f})")

print("\nCone exact re-interception lam0 = 1 - sin^3(th), lam1, and radial log-drift:")
for th_deg in [5.0, 10.0, 15.0, 20.0, 30.0, 45.0, 60.0]:
    th = np.deg2rad(th_deg)
    st = np.sin(th)
    l0_p, _ = integrate.quad(lambda s: K_cone_m(s, th, 0), 0.0, 50.0, limit=200)
    l0_m, _ = integrate.quad(lambda s: K_cone_m(s, th, 0), -50.0, 0.0, limit=200)
    lam0 = l0_p + l0_m
    exact0 = 1.0 - st**3
    assert abs(lam0 - exact0) < 1e-12
    l1 = lam1_cone(th)
    assert l1 < 0.0 and abs(l1) <= 0.3402
    mu_p, _ = integrate.quad(lambda s: s * K_cone_m(s, th, 0), 0.0, 50.0, limit=300)
    mu_m, _ = integrate.quad(lambda s: s * K_cone_m(s, th, 0), -50.0, 0.0, limit=300)
    mu_xi = mu_p + mu_m
    N_inf = 1.0 / (st**3)
    ln_r = N_inf * mu_xi
    print(f"  th={th_deg:4.1f} deg: a_inf={2/st**2:6.2f}, lam0={lam0:.10f} (err={abs(lam0-exact0):.1e}), "
          f"lam1={l1:+.8f}, mu_xi={mu_xi:.6f}, <N>={N_inf:7.2f}, <ln(r_esc/r_in)>={ln_r:6.2f} (r_esc/r_in~{np.exp(min(ln_r,700)):.2e})")

# ==============================================================================
# 2. CYLINDER DIFFUSION ASYMPTOTICS & EXACT DETERMINISTIC FREDHOLM TRUNCATED BICONES
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 2: CYLINDER DIFFUSION & EXACT FREDHOLM TRUNCATED BICONES (0 TO 30 DEG)")
print("=" * 80)

def Phi_cyl(alpha):
    x_hi = min(2.0, 2.0 / alpha)
    def integrand(x):
        return np.sqrt(max(0.0, 1.0 - 0.25 * (alpha * x)**2)) * (1.0 - abs(1.0 - x))
    if x_hi <= 1.0:
        val, _ = integrate.quad(integrand, 0.0, x_hi)
    else:
        v1, _ = integrate.quad(integrand, 0.0, 1.0)
        v2, _ = integrate.quad(integrand, 1.0, x_hi)
        val = v1 + v2
    return (1.5 / np.pi) * alpha * val

res_cyl = optimize.minimize_scalar(lambda a: -Phi_cyl(a), bounds=(0.5, 2.0), method='bounded')
alpha_star_cyl = res_cyl.x
c0_cyl = -res_cyl.fun
assert abs(Phi_cyl(2.0) - 1.0 / np.pi) < 1e-12
print(f"Exact analytical cylinder peak: alpha* = h*tan(i_pk) = {alpha_star_cyl:.8f}, c0 = a_pk/h -> {c0_cyl:.8f}")

_bicone_kernel_cache = {}

def _build_bicone_kernels(th_deg, H, N):
    key = (float(th_deg), float(H), int(N))
    if key in _bicone_kernel_cache:
        return _bicone_kernel_cache[key]
    th = np.deg2rad(th_deg)
    st, ct, tt = np.sin(th), np.cos(th), np.tan(th)

    if th_deg < 1e-6:
        edges = np.linspace(0.0, H, N + 1)
        z = 0.5 * (edges[:-1] + edges[1:])
        M0 = (F0_cyl(edges[1:, None] - z[None, :]) - F0_cyl(edges[:-1, None] - z[None, :])
              + F0_cyl(edges[1:, None] + z[None, :]) - F0_cyl(edges[:-1, None] + z[None, :]))
        M1 = (F1_cyl(edges[1:, None] - z[None, :]) - F1_cyl(edges[:-1, None] - z[None, :])
              + F1_cyl(edges[1:, None] + z[None, :]) - F1_cyl(edges[:-1, None] + z[None, :]))
    else:
        z_split = min(H, 8.0)
        if H <= 10.0:
            edges = np.linspace(0.0, H, N + 1)
        else:
            N1 = N // 4
            N2 = N - N1
            ed1 = np.linspace(0.0, z_split, N1 + 1)
            ed2 = np.expm1(np.linspace(np.log(1.0 + z_split * tt), np.log(1.0 + H * tt), N2 + 1)) / tt
            edges = np.concatenate([ed1[:-1], ed2])
        z = 0.5 * (edges[:-1] + edges[1:])
        dz = edges[1:] - edges[:-1]
        xi_ed = np.log(1.0 + edges * tt)
        xi = np.log(1.0 + z * tt)

        # Same half-cone with exact cylinder antiderivative subtraction
        s_a = xi_ed[:-1, None] - xi[None, :]
        s_b = xi_ed[1:, None]  - xi[None, :]
        u_a = 2.0 * np.sinh(0.5 * s_a) / st
        u_b = 2.0 * np.sinh(0.5 * s_b) / st
        M0_same = (ct**2) * (F0_cyl(u_b) - F0_cyl(u_a))
        M1_same = (ct**2) * (F1_cyl(u_b) - F1_cyl(u_a))
        gl_x, gl_w = leggauss(8)
        mid_s = 0.5 * (s_a + s_b)
        half_s = 0.5 * (s_b - s_a)
        rem0 = np.zeros((N, N))
        rem1 = np.zeros((N, N))
        for q in range(8):
            sq = mid_s + half_s * gl_x[q]
            uq = 2.0 * np.sinh(0.5 * sq) / st
            fac = gl_w[q] * ((np.expm1(sq) - 2.0 * (np.sinh(0.25 * sq)**2)) / st)
            rem0 += fac * K0_cyl(uq)
            rem1 += fac * K1_cyl(uq)
        M0_same += (ct**2) * half_s * rem0
        M1_same += (ct**2) * half_s * rem1

        # Opposite half-cone through waist aperture (rho <= 1 at z=0)
        glz_x, glz_w = leggauss(4)
        gl24_x, gl24_w = leggauss(24)
        M0_opp = np.zeros((N, N))
        M1_opp = np.zeros((N, N))
        Rj = (1.0 + z * tt)[None, :]
        zj = z[None, :]
        for qz in range(4):
            zi_q = z + 0.5 * dz * glz_x[qz]
            Ri_q = (1.0 + zi_q * tt)[:, None]
            zsum = zi_q[:, None] + zj
            lam = zj / zsum
            c_waist = (1.0 - ((1.0 - lam)**2) * (Rj**2) - (lam**2) * (Ri_q**2)) / (2.0 * lam * (1.0 - lam) * Ri_q * Rj)
            c_n1 = (Rj - tt * zsum) / Ri_q
            c_n2 = (Ri_q - tt * zsum) / Rj
            c_max = np.minimum(c_waist, np.minimum(c_n1, c_n2))
            vis = c_max > -1.0
            if np.any(vis):
                ii, jj = np.where(vis)
                cm = np.clip(c_max[ii, jj], -1.0, 1.0)
                dp_min = np.arccos(cm)
                mid_dp = 0.5 * (np.pi + dp_min)
                half_dp = 0.5 * (np.pi - dp_min)
                dp = mid_dp[:, None] + half_dp[:, None] * gl24_x[None, :]
                cdp = np.cos(dp)
                Ri_v = (1.0 + zi_q[ii] * tt)[:, None]
                Rj_v = (1.0 + z[jj] * tt)[:, None]
                zs_v = zsum[ii, jj, None]
                d2 = Ri_v**2 + Rj_v**2 - 2.0 * Ri_v * Rj_v * cdp + zs_v**2
                nd1 = ct * (Rj_v - Ri_v * cdp) - st * zs_v
                nd2 = ct * (Ri_v - Rj_v * cdp) - st * zs_v
                ig = np.maximum(0.0, nd1) * np.maximum(0.0, nd2) / (d2**2)
                pref = (2.0 / np.pi) * (1.0 + zi_q[ii] * tt) * (0.5 * dz[ii] * glz_w[qz] / ct) * half_dp
                M0_opp[ii, jj] += pref * np.sum(gl24_w[None, :] * ig, axis=1)
                M1_opp[ii, jj] += pref * np.sum(gl24_w[None, :] * ig * cdp, axis=1)
        M0 = M0_same + M0_opp
        M1 = M1_same + M1_opp

    R_ed = 1.0 + edges * tt
    mu_ed = edges / np.sqrt(edges**2 + R_ed**2)
    P0_src = 0.5 * (mu_ed[1:] - mu_ed[:-1])
    ant1 = 0.125 * (mu_ed * np.sqrt(np.maximum(0.0, 1.0 - mu_ed**2)) + np.arcsin(np.clip(mu_ed, -1.0, 1.0)))
    P1_src = ant1[1:] - ant1[:-1]
    res = (z, M0, M1, P0_src, P1_src)
    _bicone_kernel_cache[key] = res
    return res

def solve_bicone_fredholm(th_deg, H, omega=1.0, N=300):
    """
    Exact deterministic m=0 & m=1 Fredholm solver for symmetric truncated bicone
    R(z) = 1 + |z|*tan(th), z in [-H, H], wall albedo omega in (0, 1].
    """
    th = np.deg2rad(th_deg)
    st, ct, tt = np.sin(th), np.cos(th), np.tan(th)
    z, M0, M1, P0_src, P1_src = _build_bicone_kernels(th_deg, H, N)

    P0 = linalg.solve(np.eye(N) - omega * M0, omega * P0_src)
    P1 = linalg.solve(np.eye(N) - omega * M1, omega * P1_src)
    mean_N = float(2.0 * np.sum(P0) / omega)

    R_z = 1.0 + z * tt
    t_grid = np.linspace(0.0, 1.0, 1201)
    mu_edges = 1.0 - t_grid**3
    mu_mids = 0.5 * (mu_edges[:-1] + mu_edges[1:])
    dmu = mu_edges[:-1] - mu_edges[1:]
    incs = np.arccos(mu_mids)

    a_tot = np.zeros_like(incs)
    a_refl = np.zeros_like(incs)
    pf_dip = np.zeros_like(incs)
    for k, inc in enumerate(incs):
        si, ci, ti = np.sin(inc), np.cos(inc), np.tan(inc)
        a_dir = 1.0 if ti <= (1.0 / H + tt) else 0.0
        l1_dir = si if ti <= (1.0 / H + tt) else 0.0
        if inc <= th + 1e-12:
            a_up = np.sum(P0) * (4.0 * st * ci)
            l1_up = np.sum(P1) * (-4.0 * ct * si)
            a_lo = 0.0
            l1_lo = 0.0
        else:
            c_max_u = (tt / ti) - (H - z) * (ti**2 - tt**2) / (2.0 * R_z * ti)
            vis_u = c_max_u > -1.0
            if np.any(vis_u):
                cm = np.clip(c_max_u[vis_u], -1.0, 1.0)
                phi0 = np.arccos(cm)
                sq = np.sqrt(np.maximum(0.0, 1.0 - cm**2))
                wt0 = (4.0 / np.pi) * (st * ci * (np.pi - phi0) + ct * si * sq)
                wt1 = (4.0 / np.pi) * (-2.0 * st * ci * sq - ct * si * ((np.pi - phi0) - cm * sq))
                a_up = np.sum(P0[vis_u] * wt0)
                l1_up = np.sum(P1[vis_u] * wt1)
            else:
                a_up = 0.0
                l1_up = 0.0
            c1 = -tt / ti
            c2 = (1.0 - R_z**2 - (z * ti)**2) / (2.0 * R_z * z * ti)
            c3 = ((1.0 + H * tt)**2 - R_z**2 - ((H + z) * ti)**2) / (2.0 * R_z * (H + z) * ti)
            c_lo = np.minimum(c1, np.minimum(c2, c3))
            vis_l = c_lo > -1.0
            if np.any(vis_l):
                cm = np.clip(c_lo[vis_l], -1.0, 1.0)
                phi0 = np.arccos(cm)
                sq = np.sqrt(np.maximum(0.0, 1.0 - cm**2))
                wt0 = (4.0 / np.pi) * (-st * ci * (np.pi - phi0) + ct * si * sq)
                wt1 = (4.0 / np.pi) * (2.0 * st * ci * sq - ct * si * ((np.pi - phi0) - cm * sq))
                a_lo = np.sum(P0[vis_l] * np.maximum(0.0, wt0))
                l1_lo = np.sum(P1[vis_l] * wt1)
            else:
                a_lo = 0.0
                l1_lo = 0.0
        a_refl[k] = a_up + a_lo
        a_tot[k] = a_dir + a_refl[k]
        pf_dip[k] = abs(l1_dir + l1_up + l1_lo) / max(a_tot[k], 1e-30)

    E_cons = float(np.sum(a_tot * dmu))
    k_pk = int(np.argmax(a_tot))
    k_rpk = int(np.argmax(a_refl))
    m_ulx = a_tot >= 2.0
    if np.any(m_ulx):
        f5 = float(np.sum(dmu[m_ulx & (pf_dip < 0.05)]) / np.sum(dmu[m_ulx]))
        f10 = float(np.sum(dmu[m_ulx & (pf_dip < 0.10)]) / np.sum(dmu[m_ulx]))
        max_pf = float(np.max(pf_dip[m_ulx]))
    else:
        f5, f10, max_pf = 1.0, 1.0, 0.0
    return {
        'a_pk': float(a_tot[k_pk]),
        'inc_pk': float(np.rad2deg(incs[k_pk])),
        'a_rpk': float(a_refl[k_rpk]),
        'alpha_rpk': float(H * np.tan(incs[k_rpk])),
        'a0': float(a_tot[0]),
        'E_cons': E_cons,
        'mean_N': mean_N,
        'max_pf': max_pf,
        'f_hid5': f5,
        'f_hid10': f10,
    }

print("\n2A. Cylinder limit (theta_f = 0 deg) scaling vs King (2009) quadratic 2*h^2:")
cyl_res = {}
for h in [2.0, 5.0, 10.0, 20.0, 30.0, 50.0, 100.0, 240.0]:
    r = solve_bicone_fredholm(0.0, h, omega=1.0, N=350)
    assert abs(r['E_cons'] - 1.0) < 5e-4
    cyl_res[h] = r
    print(f"  h={h:5.1f}: E={r['E_cons']:.5f}, a_pk={r['a_pk']:6.2f} (King 2h^2={2*h**2:8.0f}), "
          f"a_rpk/h={r['a_rpk']/h:.5f}, alpha*={r['alpha_rpk']:.4f}, "
          f"maxPF_dip={r['max_pf']:.4f}, Hid(<5%,<10%)=({r['f_hid5']:5.1%},{r['f_hid10']:5.1%})")
slope_50_100 = (cyl_res[100.0]['a_pk'] - cyl_res[50.0]['a_pk']) / 50.0
assert abs(slope_50_100 - c0_cyl) < 0.006
assert cyl_res[100.0]['a_pk'] > 43.0 and cyl_res[100.0]['a_pk'] < 44.5
assert cyl_res[240.0]['a_pk'] > 99.0 and cyl_res[240.0]['a_pk'] < 103.0
print(f"  Verified cylinder linear slope (h=50->100): {slope_50_100:.5f} vs exact c0 = {c0_cyl:.5f}")

print("\n2B. Unit-albedo truncated bicones R(z) = 1 + |z|tan(th) (exact continuum Fredholm, N=300):")
bicone_100 = {}
for H in [10.0, 30.0, 100.0]:
    print(f"  --- H/R_in = {H:.0f} ---")
    th_list = [0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 15.0, 20.0, 30.0] if H == 100.0 else [0.0, 1.0, 5.0, 10.0, 20.0, 30.0]
    prev_apk = np.inf
    for th_deg in th_list:
        r = solve_bicone_fredholm(th_deg, H, omega=1.0, N=300)
        assert abs(r['E_cons'] - 1.0) < 5e-4
        assert r['a_pk'] <= prev_apk + 0.05
        prev_apk = r['a_pk']
        if H == 100.0:
            bicone_100[th_deg] = r
        Rout = 1.0 + H * np.tan(np.deg2rad(th_deg))
        print(f"    th={th_deg:5.2f}d (Rout/Rin={Rout:5.2f}): E={r['E_cons']:.5f}, <N>={r['mean_N']:6.1f}, "
              f"a_pk={r['a_pk']:5.2f} (@i={r['inc_pk']:5.2f}d), a(0)={r['a0']:5.2f}, "
              f"maxPF={r['max_pf']:.4f}, Hid(<5%,<10%)=({r['f_hid5']:5.1%},{r['f_hid10']:5.1%})")

r_g200 = solve_bicone_fredholm(1.0, 100.0, omega=1.0, N=200)
r_g400 = solve_bicone_fredholm(1.0, 100.0, omega=1.0, N=400)
assert abs(r_g400['a_pk'] - r_g200['a_pk']) / r_g400['a_pk'] < 0.005
assert bicone_100[1.0]['a_pk'] > 30.5 and bicone_100[1.0]['a_pk'] < 32.0
assert bicone_100[5.0]['a_pk'] > 17.8 and bicone_100[5.0]['a_pk'] < 18.4
print(f"  Grid convergence (th=1 deg, H=100): N=200 a_pk={r_g200['a_pk']:.2f} vs N=400 a_pk={r_g400['a_pk']:.2f}")

print("\n2C. Finite-albedo collapse of narrow near-cylinders at H/R_in = 100 (Fredholm, N=250):")
max_om99 = 0.0
max_om98 = 0.0
for th_deg in [0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0, 20.0, 30.0]:
    vals = []
    for om in [1.0, 0.99, 0.98, 0.95, 0.90]:
        r = solve_bicone_fredholm(th_deg, 100.0, omega=om, N=250)
        vals.append(f"w={om:.2f}:{r['a_pk']:5.2f}")
        if om == 0.99:
            max_om99 = max(max_om99, r['a_pk'])
        if om == 0.98:
            max_om98 = max(max_om98, r['a_pk'])
    print(f"  th={th_deg:4.1f}d: " + " | ".join(vals))
assert max_om99 < 12.0 and max_om98 < 9.5

# ==============================================================================
# 3. CHANDRASEKHAR H-FUNCTION & STATIC-WALL FINITE-ALBEDO / COMPTON CEILINGS
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 3: CHANDRASEKHAR H-FUNCTION & STATIC-WALL COMPTON-RECOIL ASYMPTOTICS")
print("=" * 80)

mu_gl, w_gl = leggauss(128)
mu_gl = 0.5 * (mu_gl + 1.0)
w_gl = 0.5 * w_gl
K_H = mu_gl[None, :] / (mu_gl[:, None] + mu_gl[None, :])

def solve_H_exact(varpi=1.0, tol=1e-14):
    H = np.ones_like(mu_gl)
    s1 = np.sqrt(max(0.0, 1.0 - varpi))
    for _ in range(500):
        H_rhs = 1.0 / (s1 + 0.5 * varpi * (K_H @ (w_gl * H)))
        H_new = np.sqrt(H * H_rhs)
        if np.max(np.abs(H_new - H)) < tol:
            return H_new
        H = H_new
    return H

H1 = solve_H_exact(1.0)
alpha_0 = np.sum(w_gl * H1)
alpha_1 = np.sum(w_gl * mu_gl * H1)
assert abs(alpha_0 - 2.0) < 1e-13
assert abs(alpha_1 - 2.0 / np.sqrt(3.0)) < 1e-13
print(f"Chandrasekhar H(mu;1): alpha_0 = {alpha_0:.14f}, alpha_1 = {alpha_1:.14f} (exact 2/sqrt(3), err={abs(alpha_1-2/np.sqrt(3)):.2e})")
He8 = solve_H_exact(1.0 - 1e-8)
A_bar8 = 1.0 - 2.0 * 1e-4 * np.sum(w_gl * mu_gl * He8)
assert abs((1.0 - A_bar8) / 1e-4 - 4.0 / np.sqrt(3.0)) < 5e-4
print(f"Hemispherical albedo slope at 1-varpi=1e-8: {(1-A_bar8)/1e-4:.8f} (exact 4/sqrt(3) = {4/np.sqrt(3):.8f})")

C_omega = (2.0**(5.0 / 3.0)) / 3.0
for om in [0.99, 0.98, 0.95, 0.90]:
    a_ana = C_omega * ((om / (1.0 - om))**(2.0 / 3.0))
    res_om = optimize.minimize_scalar(lambda x: -(2.0 * om * x) / (1.0 - om + om * x**3), bounds=(1e-5, 1.0), method='bounded', options={'xatol': 1e-12})
    assert abs(a_ana - (-res_om.fun)) < 1e-11
    print(f"  Constant albedo omega={om:.2f}: exact max a_refl = {a_ana:7.4f} at th_opt = {np.rad2deg(np.arcsin(res_om.x)):5.2f} deg")

u_star = optimize.brentq(lambda u: np.exp(u) - 1.0 - 1.5 * u, 0.1, 2.0)
C_1sc = 2.0 * (1.0 - np.exp(-u_star)) / (u_star**(2.0 / 3.0))
res_Th = optimize.minimize_scalar(lambda y: -(1.0 - special.erfcx(y)) / (y**(2.0 / 3.0)), bounds=(1e-3, 10.0), method='bounded')
y_star_Th = res_Th.x
C_Th = 2.0 * ((np.sqrt(3.0) / 4.0)**(2.0 / 3.0)) * (-res_Th.fun)
print(f"Single-scatter ceiling constant (static wall):       u* = {u_star:.8f}, C_1sc = {C_1sc:.8f}")
print(f"Semi-infinite Thomson asymptotic constant (static):  y* = {y_star_Th:.8f}, C_Th  = {C_Th:.8f}")

m_e_keV = 510.99895
def N_compton_warm(E_cut, E0=np.inf, kTe=0.0):
    if kTe == 0.0:
        return m_e_keV * (1.0 / E_cut - (0.0 if np.isinf(E0) else 1.0 / E0))
    T4 = 4.0 * kTe
    num = 1.0 if np.isinf(E0) else (1.0 - T4 / E0)
    den = 1.0 - T4 / E_cut
    return (m_e_keV / T4) * np.log(num / den)

print("\nStatic-wall Kompaneets Compton asymptotics (E > 10 keV):")
for E0_lbl, E0 in [("inf", np.inf), ("200", 200.0), ("50", 50.0), ("30", 30.0), ("20", 20.0)]:
    parts = []
    for kTe in [0.0, 0.3, 1.0]:
        Nc = N_compton_warm(10.0, E0, kTe)
        parts.append(f"kTe={kTe:.1f}:(N={Nc:4.1f}, a_Th={C_Th*Nc**(1/3):.2f}, a_1sc={C_1sc*Nc**(2/3):.2f})")
    print(f"  E0={E0_lbl:>3s} -> E>10 keV: " + " | ".join(parts))

print("\nEnergy-band dependence of static-wall Thomson asymptotics (kTe=0.0):")
for E_cut in [10.0, 5.0, 3.0, 2.0]:
    N20 = N_compton_warm(E_cut, 20.0, 0.0)
    Ninf = N_compton_warm(E_cut, np.inf, 0.0)
    print(f"  E>{E_cut:4.1f} keV: E0=20 (N={N20:5.1f}, a_Th={C_Th*N20**(1/3):.2f}) | E0=inf (N={Ninf:5.1f}, a_Th={C_Th*Ninf**(1/3):.2f})")

# Exact Klein-Nishina total cross-section ratio sigma_KN(E)/sigma_T verification
def sigma_kn_ratio(E_keV):
    x = np.asarray(E_keV, dtype=np.float64) / m_e_keV
    small = x < 0.003
    xs = np.where(small, 1.0, x)
    t1 = (1.0 + xs) / (xs**3) * (2.0 * xs * (1.0 + xs) / (1.0 + 2.0 * xs) - np.log1p(2.0 * xs))
    t2 = np.log1p(2.0 * xs) / (2.0 * xs)
    t3 = -(1.0 + 3.0 * xs) / ((1.0 + 2.0 * xs)**2)
    exact = 0.75 * (t1 + t2 + t3)
    taylor = 1.0 - 2.0 * x + 5.2 * (x**2) - 13.3 * (x**3) + (1144.0 / 35.0) * (x**4)
    return np.where(small, taylor, exact)

max_kn_err = 0.0
for E_test in [1.0, 10.0, 20.0, 50.0, 200.0, 511.0]:
    x_t = E_test / m_e_keV
    num_kn, _ = integrate.quad(
        lambda mu: 0.375 * (1.0 / (1.0 + x_t * (1.0 - mu)))**2
                   * (1.0 / (1.0 + x_t * (1.0 - mu)) + (1.0 + x_t * (1.0 - mu)) - 1.0 + mu**2),
        -1.0, 1.0
    )
    max_kn_err = max(max_kn_err, abs(num_kn - float(sigma_kn_ratio(E_test))))
assert max_kn_err < 1e-10
print(f"\nExact Klein-Nishina sigma_KN(E)/sigma_T verified vs quadrature: max_err = {max_kn_err:.2e}")
print(f"  sigma_KN/sigma_T at E = (20, 50, 200) keV: ({float(sigma_kn_ratio(20.0)):.4f}, {float(sigma_kn_ratio(50.0)):.4f}, {float(sigma_kn_ratio(200.0)):.4f})")

# ==============================================================================
# 4. INDEPENDENT 3D MONTE CARLO CROSS-CHECKS (EXTENDED OUTFLOW & KN GRID)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 4: INDEPENDENT 3D MONTE CARLO CROSS-CHECKS (FIXED SEEDS)")
print("=" * 80)

def mc_cone_compton(th_deg, r_ratio=np.inf, n_photons=150000, wall_type='lambertian',
                    E0_keV=None, E_floor=4.0, beta_w=0.0, inject='horizontal',
                    varpi=1.0, spectrum=None, seed=100):
    rng = np.random.default_rng(seed)
    th = np.deg2rad(th_deg)
    st, ct, tt = np.sin(th), np.cos(th), np.tan(th)
    gamma_w = 1.0 / np.sqrt(1.0 - beta_w**2) if beta_w != 0.0 else 1.0

    # Active-photon arrays (compacted each bounce for high speed)
    x = np.full(n_photons, st)
    y = np.zeros(n_photons)
    z = np.full(n_photons, ct)
    if inject == 'horizontal':
        vx = np.ones(n_photons)
        vy = np.zeros(n_photons)
        vz = np.zeros(n_photons)
        w_scale = 1.0
    elif inject == 'isotropic':
        mu0 = rng.random(n_photons) * ct
        sin0 = np.sqrt(np.maximum(0.0, 1.0 - mu0**2))
        vx = sin0
        vy = np.zeros(n_photons)
        vz = mu0
        w_scale = ct
    else:
        raise ValueError(inject)

    if spectrum is not None:
        if spectrum == 'ulx_cpl':
            # Walton+18 hard ULX pulsar cutoff power-law: dN/dE ~ E^(-0.7) exp(-E/7 keV), E >= 10 keV
            E = np.empty(n_photons)
            todo = np.arange(n_photons)
            while len(todo) > 0:
                e_try = 10.0 - 7.0 * np.log(rng.random(len(todo)))
                acc = rng.random(len(todo)) < (e_try / 10.0)**(-0.7)
                E[todo[acc]] = e_try[acc]
                todo = todo[~acc]
        elif spectrum == 'pl2_200':
            # Hard power-law dN/dE ~ E^(-2.0) on [10, 200] keV
            u_sp = rng.random(n_photons)
            E = 1.0 / (0.1 - u_sp * (0.1 - 1.0 / 200.0))
        else:
            raise ValueError(spectrum)
        E_init_sum = float(np.sum(E))
    elif E0_keV is not None:
        E = np.full(n_photons, float(E0_keV))
        E_init_sum = float(n_photons) * float(E0_keV)
    else:
        E = None
        E_init_sum = None

    nb = np.zeros(n_photons, dtype=np.int32)
    esc_vz = np.empty(n_photons, dtype=np.float64)
    esc_phi = np.empty(n_photons, dtype=np.float64)
    esc_nb = np.empty(n_photons, dtype=np.int32)
    esc_E = np.empty(n_photons, dtype=np.float64) if E is not None else None
    n_esc = 0

    def sample_kn_mu(E_arr):
        n = len(E_arr)
        mu_out = np.empty(n)
        x_all = E_arr / m_e_keV
        todo = np.arange(n)
        while len(todo) > 0:
            m_t = len(todo)
            mu_try = 2.0 * rng.random(m_t) - 1.0
            r_kn = 1.0 / (1.0 + x_all[todo] * (1.0 - mu_try))
            val_kn = (r_kn**2) * (r_kn + 1.0 / r_kn - 1.0 + mu_try**2)
            acc = (2.0 * rng.random(m_t)) <= val_kn
            mu_out[todo[acc]] = mu_try[acc]
            todo = todo[~acc]
        return mu_out

    E_cut_loc = E_floor / (gamma_w * (1.0 + abs(beta_w))) if beta_w != 0.0 else E_floor
    max_steps = 8000 if E is None else 500

    for _ in range(max_steps):
        m = len(x)
        if m == 0:
            break
        nb += 1
        r_xy = np.hypot(x, y)
        cp = x / r_xy
        sp = y / r_xy

        if wall_type == 'lambertian':
            u1 = rng.random(m)
            k_n = np.sqrt(u1)
            sz = np.sqrt(1.0 - u1)
            az = 2.0 * np.pi * rng.random(m)
            k_tr = sz * np.cos(az)
            k_tp = sz * np.sin(az)
            if E is not None:
                v_tr = vx*(st*cp) + vy*(st*sp) + vz*ct
                v_tp = -vx*sp + vy*cp
                v_n  = vx*(-ct*cp) + vy*(-ct*sp) + vz*st
                cos_Th = v_tr * k_tr + v_tp * k_tp + v_n * k_n
                E = E / (1.0 + (E / m_e_keV) * (1.0 - cos_Th))
                surv = E >= E_floor
                if not np.all(surv):
                    if not np.any(surv):
                        break
                    x = x[surv]; y = y[surv]; z = z[surv]; nb = nb[surv]; E = E[surv]
                    k_tr = k_tr[surv]; k_tp = k_tp[surv]; k_n = k_n[surv]
                    cp = cp[surv]; sp = sp[surv]
        else:
            v_tr = vx*(st*cp) + vy*(st*sp) + vz*ct
            v_tp = -vx*sp + vy*cp
            v_n  = vx*(-ct*cp) + vy*(-ct*sp) + vz*st
            if beta_w != 0.0:
                din = 1.0 - beta_w * v_tr
                v_tr_p = (v_tr - beta_w) / din
                v_tp_p = v_tp / (gamma_w * din)
                v_n_p  = v_n / (gamma_w * din)
                E_loc = E * (gamma_w * din)
            else:
                v_tr_p, v_tp_p, v_n_p = v_tr, v_tp, v_n
                E_loc = E.copy()

            kx = v_tr_p
            ky = v_tp_p
            kz = np.minimum(v_n_p, -1e-6)
            n0 = np.sqrt(kx*kx + ky*ky + kz*kz)
            kx /= n0; ky /= n0; kz /= n0
            depth = np.zeros(m)
            orig = np.arange(m)
            out_kx = np.empty(m); out_ky = np.empty(m); out_kz = np.empty(m); out_E = np.empty(m)
            surv_mask = np.zeros(m, dtype=bool)

            while len(orig) > 0:
                tau = -np.log(rng.random(len(orig)))
                ds_T = tau / sigma_kn_ratio(E_loc) if wall_type == 'kn' else tau
                d_new = depth - kz * ds_T
                esc_w = d_new <= 0.0
                if np.any(esc_w):
                    eo = orig[esc_w]
                    surv_mask[eo] = True
                    out_kx[eo] = kx[esc_w]; out_ky[eo] = ky[esc_w]; out_kz[eo] = kz[esc_w]; out_E[eo] = E_loc[esc_w]
                keep = ~esc_w
                if not np.any(keep):
                    break
                orig = orig[keep]; depth = d_new[keep]
                kx = kx[keep]; ky = ky[keep]; kz = kz[keep]; E_loc = E_loc[keep]
                if varpi < 1.0:
                    al = rng.random(len(orig)) < varpi
                    if not np.all(al):
                        orig = orig[al]; depth = depth[al]
                        kx = kx[al]; ky = ky[al]; kz = kz[al]; E_loc = E_loc[al]
                        if len(orig) == 0:
                            break
                if wall_type == 'kn':
                    mu_sc = sample_kn_mu(E_loc)
                else:
                    q = 4.0 * rng.random(len(orig)) - 2.0
                    sq = np.sqrt(q*q + 1.0)
                    mu_sc = np.cbrt(q + sq) + np.cbrt(q - sq)
                E_loc = E_loc / (1.0 + (E_loc / m_e_keV) * (1.0 - mu_sc))
                warm = E_loc >= E_cut_loc
                if not np.all(warm):
                    orig = orig[warm]; depth = depth[warm]
                    kx = kx[warm]; ky = ky[warm]; kz = kz[warm]; E_loc = E_loc[warm]
                    mu_sc = mu_sc[warm]
                    if len(orig) == 0:
                        break
                sin_sc = np.sqrt(np.maximum(0.0, 1.0 - mu_sc*mu_sc))
                az_sc = 2.0 * np.pi * rng.random(len(orig))
                pole = np.abs(kz) > 0.9
                e1x = np.where(pole, 0.0, -ky)
                e1y = np.where(pole, kz, kx)
                e1z = np.where(pole, -ky, 0.0)
                n1 = np.sqrt(e1x*e1x + e1y*e1y + e1z*e1z)
                e1x /= n1; e1y /= n1; e1z /= n1
                e2x = ky * e1z - kz * e1y
                e2y = kz * e1x - kx * e1z
                e2z = kx * e1y - ky * e1x
                ca, sa = np.cos(az_sc), np.sin(az_sc)
                kx = mu_sc * kx + sin_sc * (ca * e1x + sa * e2x)
                ky = mu_sc * ky + sin_sc * (ca * e1y + sa * e2y)
                kz = mu_sc * kz + sin_sc * (ca * e1z + sa * e2z)

            if not np.any(surv_mask):
                break
            k_tr_p = out_kx[surv_mask]; k_tp_p = out_ky[surv_mask]; k_n_p = out_kz[surv_mask]
            E_out_p = out_E[surv_mask]
            x = x[surv_mask]; y = y[surv_mask]; z = z[surv_mask]; nb = nb[surv_mask]
            cp = cp[surv_mask]; sp = sp[surv_mask]
            if beta_w != 0.0:
                dout = 1.0 + beta_w * k_tr_p
                k_tr = (k_tr_p + beta_w) / dout
                k_tp = k_tp_p / (gamma_w * dout)
                k_n  = k_n_p / (gamma_w * dout)
                E = E_out_p * (gamma_w * dout)
            else:
                k_tr, k_tp, k_n = k_tr_p, k_tp_p, k_n_p
                E = E_out_p

        nvx = k_tr * (st*cp) - k_tp * sp + k_n * (-ct*cp)
        nvy = k_tr * (st*sp) + k_tp * cp + k_n * (-ct*sp)
        nvz = k_tr * ct                  + k_n * st
        nrm = np.sqrt(nvx*nvx + nvy*nvy + nvz*nvz)
        nvx /= nrm; nvy /= nrm; nvz /= nrm

        A = nvx*nvx + nvy*nvy - (tt*tt) * (nvz*nvz)
        B = 2.0 * (x * nvx + y * nvy - (tt*tt) * z * nvz)
        esc_inf = A <= 1e-14
        t_hit = np.where(~esc_inf, -B / np.where(~esc_inf, A, 1.0), np.inf)
        z_hit = z + t_hit * nvz
        esc = esc_inf | ((~esc_inf) & (z_hit > r_ratio * ct))
        if np.any(esc):
            ke = int(np.sum(esc))
            esc_vz[n_esc:n_esc+ke] = nvz[esc]
            esc_phi[n_esc:n_esc+ke] = np.arctan2(nvy[esc], nvx[esc])
            esc_nb[n_esc:n_esc+ke] = nb[esc]
            if E is not None:
                esc_E[n_esc:n_esc+ke] = E[esc]
            n_esc += ke
        hit = ~esc
        if not np.any(hit):
            break
        thit = t_hit[hit]
        vx = nvx[hit]; vy = nvy[hit]; vz = nvz[hit]
        x = x[hit] + thit * vx
        y = y[hit] + thit * vy
        z = z[hit] + thit * vz
        nb = nb[hit]
        if E is not None:
            E = E[hit]

    mu_e = esc_vz[:n_esc]
    phi_e = esc_phi[:n_esc]
    dmu = 0.1 * (1.0 - ct)
    m_face = mu_e >= (1.0 - dmu)
    m_rim = (mu_e >= ct) & (mu_e < ct + dmu)
    out = {
        'mean_N': float(np.mean(esc_nb[:n_esc])) if n_esc > 0 else 0.0,
        'a0': float(w_scale * np.sum(m_face) / (n_photons * dmu)),
        'pf_rim': float(2.0 * np.mean(np.cos(phi_e[m_rim]))) if np.sum(m_rim) > 0 else 0.0,
    }
    if esc_E is not None:
        E_e = esc_E[:n_esc]
        m10 = m_face & (E_e >= 10.0)
        c10 = int(np.sum(m10))
        c5 = int(np.sum(m_face & (E_e >= 5.0)))
        out['a0_E10'] = float(w_scale * c10 / (n_photons * dmu))
        out['err_E10'] = float(w_scale * np.sqrt(max(c10, 1)) / (n_photons * dmu))
        out['a0_E5'] = float(w_scale * c5 / (n_photons * dmu))
        E_m10 = E_e[m10]
        out['a0_E10_lum'] = float(w_scale * np.sum(E_m10) / (E_init_sum * dmu))
        out['err_E10_lum'] = float(w_scale * np.sqrt(max(float(np.sum(E_m10**2)), 1e-30)) / (E_init_sum * dmu))
    return out

print("4A. Infinite Lambertian cone MC (150k photons) vs exact analytical Theorem 1 & 2:")
for th_deg in [30.0, 20.0, 15.0]:
    th = np.deg2rad(th_deg)
    st, ct = np.sin(th), np.cos(th)
    l1 = lam1_cone(th)
    N_ana = 1.0 / (st**3)
    a0_ana = 2.0 / (st**2)
    i_rim = np.arccos(ct + 0.05 * (1.0 - ct))
    pf_ana = -(st**3 / (1.0 - l1)) * (np.tan(i_rim) / np.tan(th))
    mc = mc_cone_compton(th_deg, r_ratio=np.inf, n_photons=150000, wall_type='lambertian', seed=700+int(th_deg))
    assert abs(mc['mean_N'] - N_ana) / N_ana < 0.015
    assert abs(mc['a0'] - a0_ana) / a0_ana < 0.03
    assert abs(mc['pf_rim'] - pf_ana) < 0.025
    print(f"  th={th_deg:4.1f} deg: <N> MC={mc['mean_N']:6.2f} (Ana={N_ana:6.2f}) | "
          f"a(0) MC={mc['a0']:5.2f} (Ana={a0_ana:5.2f}) | PF_rim MC={mc['pf_rim']:+.4f} (Ana={pf_ana:+.4f})")

print("\n4B. Extended 3D Semi-Infinite Thomson/Rayleigh + Klein-Nishina + Cold Compton Recoil MC:")
print("    150k photons, r_ratio=100, E_floor=4 keV; reporting BOTH photon-number (a_num) & energy-flux (a_lum) >10 keV:")

# 4B(i): Full (E0, beta_w, theta_f) grid for Thomson wall, horizontal injection
grid_peaks_num = {}
grid_peaks_lum = {}
seed_bases = {
    20.0:  (8000, 8200, 8300),
    50.0:  (9500, 9600, 9650),
    200.0: (11000, 11200, 11300),
}
for E0 in [20.0, 50.0, 200.0]:
    Nc_E0 = N_compton_warm(10.0, E0, 0.0)
    a_Th_ana_max = C_Th * (Nc_E0**(1.0 / 3.0))
    print(f"\n  4B(i) Monoenergetic E0 = {E0:3.0f} -> E > 10 keV (Thomson wall, horizontal; static-wall Ana_max = {a_Th_ana_max:.2f}):")
    s0, s2, s3 = seed_bases[E0]
    p_num = {0.0: (0.0, 0.0, 0.0), 0.2: (0.0, 0.0, 0.0), 0.3: (0.0, 0.0, 0.0)}
    p_lum = {0.0: (0.0, 0.0, 0.0), 0.2: (0.0, 0.0, 0.0), 0.3: (0.0, 0.0, 0.0)}
    for th_deg in [15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0]:
        st = np.sin(np.deg2rad(th_deg))
        ana_Th = (2.0 / st**2) * (1.0 - special.erfcx((np.sqrt(3.0) / 4.0) * (st**3) * np.sqrt(Nc_E0)))
        mc0 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=E0, E_floor=10.0, beta_w=0.0, seed=s0+int(th_deg))
        mc2 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=E0, beta_w=0.2, seed=s2+int(th_deg))
        mc3 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=E0, beta_w=0.3, seed=s3+int(th_deg))
        assert mc0['a0_E10'] < ana_Th + 0.05
        for bw, mres in [(0.0, mc0), (0.2, mc2), (0.3, mc3)]:
            assert mres['a0_E10_lum'] <= mres['a0_E10'] + 1e-9
            if mres['a0_E10'] > p_num[bw][0]:
                p_num[bw] = (mres['a0_E10'], mres['err_E10'], th_deg)
            if mres['a0_E10_lum'] > p_lum[bw][0]:
                p_lum[bw] = (mres['a0_E10_lum'], mres['err_E10_lum'], th_deg)
        extra_e5 = f" [E>5:{mc2['a0_E5']:.2f}]" if E0 == 20.0 else ""
        print(f"    th={th_deg:4.1f}d: Ana_stat={ana_Th:.2f} | b=0.0:{mc0['a0_E10']:.2f}+/-{mc0['err_E10']:.2f}(L={mc0['a0_E10_lum']:.2f}) | "
              f"b=0.2:{mc2['a0_E10']:.2f}+/-{mc2['err_E10']:.2f}(L={mc2['a0_E10_lum']:.2f}){extra_e5} | "
              f"b=0.3:{mc3['a0_E10']:.2f}+/-{mc3['err_E10']:.2f}(L={mc3['a0_E10_lum']:.2f})")
    assert p_num[0.0][0] < a_Th_ana_max
    grid_peaks_num[E0] = p_num
    grid_peaks_lum[E0] = p_lum
    print(f"    Peak a_num (E0={E0:3.0f}): b=0.0:{p_num[0.0][0]:.2f}+/-{p_num[0.0][1]:.2f} (@{p_num[0.0][2]:.0f}d < {a_Th_ana_max:.2f}), "
          f"b=0.2:{p_num[0.2][0]:.2f}+/-{p_num[0.2][1]:.2f} (@{p_num[0.2][2]:.0f}d), "
          f"b=0.3:{p_num[0.3][0]:.2f}+/-{p_num[0.3][1]:.2f} (@{p_num[0.3][2]:.0f}d)")
    print(f"    Peak a_lum (E0={E0:3.0f}): b=0.0:{p_lum[0.0][0]:.2f} (@{p_lum[0.0][2]:.0f}d), "
          f"b=0.2:{p_lum[0.2][0]:.2f} (@{p_lum[0.2][2]:.0f}d), "
          f"b=0.3:{p_lum[0.3][0]:.2f} (@{p_lum[0.3][2]:.0f}d)")

# Explicit assertions verifying Round 1 & Round 2 extended Thomson outflow numbers:
assert grid_peaks_num[20.0][0.2][0] > 2.18 and grid_peaks_num[20.0][0.2][0] < 2.40
assert grid_peaks_num[20.0][0.3][0] > 2.70 and grid_peaks_num[20.0][0.3][0] < 3.00
assert grid_peaks_num[50.0][0.2][0] > 2.80 and grid_peaks_num[50.0][0.2][0] < 3.10
assert grid_peaks_num[50.0][0.3][0] > 3.35 and grid_peaks_num[50.0][0.3][0] < 3.70   # reviewer: ~3.45 at 25 deg
assert grid_peaks_num[200.0][0.2][0] > 3.05 and grid_peaks_num[200.0][0.2][0] < 3.35 # reviewer: ~3.2
assert grid_peaks_num[200.0][0.3][0] > 3.70 and grid_peaks_num[200.0][0.3][0] < 4.15 # reviewer: ~3.8-4.0
assert grid_peaks_lum[200.0][0.3][0] < 1.25  # Compton recoil strongly suppresses E-flux at E0=200 keV!

# 4B(ii): Isotropic central-source injection across E0 = 20, 50, 200 keV
print("\n  4B(ii) Isotropic central-source injection (Thomson wall, 150k photons, E0 = 20, 50, 200 keV):")
iso_peaks_num = {}
iso_seed_bases = {20.0: (9000, 9200, 9300), 50.0: (12000, 12200, 12300), 200.0: (13000, 13200, 13300)}
for E0 in [20.0, 50.0, 200.0]:
    s0, s2, s3 = iso_seed_bases[E0]
    p_iso = {0.0: 0.0, 0.2: 0.0, 0.3: 0.0}
    for th_deg in [20.0, 25.0, 30.0]:
        m0 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=E0, E_floor=10.0, beta_w=0.0, inject='isotropic', seed=s0+int(th_deg))
        m2 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=E0, beta_w=0.2, inject='isotropic', seed=s2+int(th_deg))
        m3 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=E0, beta_w=0.3, inject='isotropic', seed=s3+int(th_deg))
        p_iso[0.0] = max(p_iso[0.0], m0['a0_E10'])
        p_iso[0.2] = max(p_iso[0.2], m2['a0_E10'])
        p_iso[0.3] = max(p_iso[0.3], m3['a0_E10'])
        print(f"    E0={E0:3.0f}, th={th_deg:4.1f}d: iso(b=0)={m0['a0_E10']:.2f}+/-{m0['err_E10']:.2f}(L={m0['a0_E10_lum']:.2f}), "
              f"iso(b=0.2)={m2['a0_E10']:.2f}+/-{m2['err_E10']:.2f}(L={m2['a0_E10_lum']:.2f}), "
              f"iso(b=0.3)={m3['a0_E10']:.2f}+/-{m3['err_E10']:.2f}(L={m3['a0_E10_lum']:.2f})")
    iso_peaks_num[E0] = p_iso

# 4B(iii): Exact Klein-Nishina wall cross-check (differential cross-section + sigma_KN(E)/sigma_T depth tracking)
print("\n  4B(iii) Exact Klein-Nishina wall vs Thomson wall (horizontal, 150k photons, th = 20, 25, 30 deg):")
kn_peaks_num = {}
for E0 in [20.0, 50.0, 200.0]:
    p_kn = {0.0: 0.0, 0.2: 0.0, 0.3: 0.0}
    for th_deg in [20.0, 25.0, 30.0]:
        k0 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='kn', E0_keV=E0, E_floor=10.0, beta_w=0.0, seed=14000+int(10*E0)+int(th_deg))
        k2 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='kn', E0_keV=E0, beta_w=0.2, seed=14200+int(10*E0)+int(th_deg))
        k3 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='kn', E0_keV=E0, beta_w=0.3, seed=14300+int(10*E0)+int(th_deg))
        p_kn[0.0] = max(p_kn[0.0], k0['a0_E10'])
        p_kn[0.2] = max(p_kn[0.2], k2['a0_E10'])
        p_kn[0.3] = max(p_kn[0.3], k3['a0_E10'])
        print(f"    E0={E0:3.0f}, th={th_deg:4.1f}d: KN(b=0)={k0['a0_E10']:.2f}+/-{k0['err_E10']:.2f}(L={k0['a0_E10_lum']:.2f}), "
              f"KN(b=0.2)={k2['a0_E10']:.2f}+/-{k2['err_E10']:.2f}(L={k2['a0_E10_lum']:.2f}), "
              f"KN(b=0.3)={k3['a0_E10']:.2f}+/-{k3['err_E10']:.2f}(L={k3['a0_E10_lum']:.2f})")
    kn_peaks_num[E0] = p_kn
# Assert Klein-Nishina penetration-trapping reduces E0=200 keV reflection below Thomson approximation
assert kn_peaks_num[200.0][0.3] < grid_peaks_num[200.0][0.3][0] - 0.30
assert kn_peaks_num[200.0][0.2] < grid_peaks_num[200.0][0.2][0] - 0.20

# 4B(iv): Realistic ULX/HLX hard continuum spectra & finite wall single-scatter absorption (varpi=0.95)
print("\n  4B(iv) Realistic ULX/HLX continua (th=25 deg, 150k photons) & finite wall absorption (varpi=0.95):")
spec_res = {}
for sp_name, sp_lbl in [('ulx_cpl', 'ULX CPL (Gamma=0.7, Ecut=7 keV, E>=10)'), ('pl2_200', 'Hard PL (Gamma=2.0, 10-200 keV)')]:
    for wt in ['thomson', 'kn']:
        parts = []
        for bw in [0.0, 0.2, 0.3]:
            r = mc_cone_compton(25.0, r_ratio=100.0, n_photons=150000, wall_type=wt, spectrum=sp_name, beta_w=bw,
                                seed=16000 + (0 if sp_name == 'ulx_cpl' else 500) + (0 if wt == 'thomson' else 100) + int(10*bw))
            spec_res[(sp_name, wt, bw)] = r
            parts.append(f"b={bw:.1f}:N={r['a0_E10']:.2f}+/-{r['err_E10']:.2f}(L={r['a0_E10_lum']:.2f})")
        print(f"    {sp_lbl:38s} [{wt:7s}]: " + " | ".join(parts))
assert spec_res[('ulx_cpl', 'kn', 0.3)]['a0_E10_lum'] < 2.25
assert spec_res[('pl2_200', 'kn', 0.3)]['a0_E10_lum'] < 2.10

for E0 in [20.0, 50.0, 200.0]:
    r_w95 = mc_cone_compton(25.0, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=E0, beta_w=0.3, varpi=0.95, seed=17000+int(E0))
    assert r_w95['a0_E10'] < 2.30
    print(f"    Finite wall single-scatter absorption (varpi=0.95, th=25d, b=0.3, E0={E0:3.0f}): "
          f"a_num={r_w95['a0_E10']:.2f}+/-{r_w95['err_E10']:.2f}, a_lum={r_w95['a0_E10_lum']:.2f}")

print("  4B(v) Single-scatter minimum-recoil (n_sub=1, E0=20->10 keV, 60k photons) cross-check:")
Nc_20_10 = N_compton_warm(10.0, 20.0, 0.0)
for th_deg in [45.0, 30.0, 20.0, 15.0]:
    st = np.sin(np.deg2rad(th_deg))
    ana_1s = (2.0 / st**2) * (1.0 - (1.0 - st**3)**Nc_20_10)
    mc1 = mc_cone_compton(th_deg, r_ratio=np.inf, n_photons=60000, wall_type='lambertian', E0_keV=20.0, beta_w=0.0, seed=9700+int(th_deg))
    assert mc1['a0_E10'] < C_1sc * (Nc_20_10**(2.0 / 3.0)) + 0.5
    print(f"    th={th_deg:4.1f}d: 1sc_MC={mc1['a0_E10']:5.2f}+/-{mc1['err_E10']:.2f} (Ana_1sc={ana_1s:5.2f})")

print("\n4C. Finite truncated bicone 3D MC bin-resolution convergence & light-travel-time smearing (200k photons):")
def mc_bicone_check(th_deg, H, n_photons=200000, seed=3000, max_steps=6000):
    rng = np.random.default_rng(seed)
    th = np.deg2rad(th_deg)
    st, ct, tt = np.sin(th), np.cos(th), np.tan(th)
    mu0 = 2.0 * rng.random(n_photons) - 1.0
    sin0 = np.sqrt(np.maximum(0.0, 1.0 - mu0**2))

    denom0 = sin0 - np.abs(mu0) * tt
    t_wall0 = np.where(denom0 > 1e-14, 1.0 / np.where(denom0 > 1e-14, denom0, 1.0), np.inf)
    t_exit0 = np.where(np.abs(mu0) > 1e-14, H / np.where(np.abs(mu0) > 1e-14, np.abs(mu0), 1.0), np.inf)
    dir_esc = t_exit0 <= t_wall0

    esc_mu = np.empty(n_photons, dtype=np.float64)
    esc_pl = np.empty(n_photons, dtype=np.float64)
    esc_nb = np.empty(n_photons, dtype=np.int32)
    n_esc = int(np.sum(dir_esc))
    if n_esc > 0:
        esc_mu[:n_esc] = np.abs(mu0[dir_esc])
        esc_pl[:n_esc] = t_exit0[dir_esc]
        esc_nb[:n_esc] = 0

    hit0 = ~dir_esc
    x = t_wall0[hit0] * sin0[hit0]
    y = np.zeros(len(x), dtype=np.float64)
    z = t_wall0[hit0] * mu0[hit0]
    nb = np.zeros(len(x), dtype=np.int32)
    pl = t_wall0[hit0].copy()

    for _ in range(max_steps):
        m = len(x)
        if m == 0:
            break
        nb += 1
        r_xy = np.hypot(x, y)
        cp = x / r_xy
        sp = y / r_xy
        sz_sgn = np.where(z >= 0.0, 1.0, -1.0)
        u1 = rng.random(m)
        kn = np.sqrt(u1); ks = np.sqrt(1.0 - u1)
        az = 2.0 * np.pi * rng.random(m)
        ktr = ks * np.cos(az); ktp = ks * np.sin(az)
        nvx = ktr * (st*cp) - ktp * sp + kn * (-ct*cp)
        nvy = ktr * (st*sp) + ktp * cp + kn * (-ct*sp)
        nvz = ktr * (sz_sgn*ct)        + kn * (sz_sgn*st)
        nrm = np.sqrt(nvx*nvx + nvy*nvy + nvz*nvz)
        nvx /= nrm; nvy /= nrm; nvz /= nrm

        t_top = np.where(nvz > 1e-14, (H - z) / np.where(nvz > 1e-14, nvz, 1.0), np.inf)
        t_bot = np.where(nvz < -1e-14, (-H - z) / np.where(nvz < -1e-14, nvz, -1.0), np.inf)
        use_top = t_top < t_bot
        t_best = np.where(use_top, t_top, t_bot)
        hit_type = np.where(use_top, 1, -1)

        for s_cone in (+1.0, -1.0):
            R_s = 1.0 + s_cone * z * tt
            dR_s = s_cone * nvz * tt
            A = nvx*nvx + nvy*nvy - dR_s*dR_s
            B = 2.0 * (x * nvx + y * nvy - R_s * dR_s)
            C = x*x + y*y - R_s*R_s
            same = (sz_sgn == s_cone)
            t_same = np.where(same & (A > 1e-14) & (B < -1e-14), -B / np.where(A > 1e-14, A, 1.0), np.inf)
            z_same = z + t_same * nvz
            ok_same = same & np.isfinite(t_same) & (t_same > 1e-11) & (s_cone * z_same >= -1e-12) & (np.abs(z_same) <= H + 1e-12)
            upd = ok_same & (t_same < t_best)
            t_best = np.where(upd, t_same, t_best)
            hit_type = np.where(upd, 0, hit_type)

            disc = B*B - 4.0 * A * C
            opp = (~same) & (disc >= 0.0)
            if np.any(opp):
                sqd = np.sqrt(np.maximum(0.0, disc))
                near_lin = opp & (np.abs(A) < 1e-12)
                t_lin = np.where(near_lin & (np.abs(B) > 1e-14), -C / np.where(np.abs(B) > 1e-14, B, 1.0), np.inf)
                t1 = np.where(opp & (~near_lin), (-B - sqd) / np.where(np.abs(A) >= 1e-12, 2.0 * A, 1.0), t_lin)
                t2 = np.where(opp & (~near_lin), (-B + sqd) / np.where(np.abs(A) >= 1e-12, 2.0 * A, 1.0), np.inf)
                for tr in (t1, t2):
                    zr = z + tr * nvz
                    ok_r = opp & (tr > 1e-11) & (s_cone * zr >= -1e-12) & (np.abs(zr) <= H + 1e-12) & (2.0 * A * tr + B > 0.0)
                    upd_r = ok_r & (tr < t_best)
                    t_best = np.where(upd_r, tr, t_best)
                    hit_type = np.where(upd_r, 0, hit_type)

        pl += t_best
        done = hit_type != 0
        if np.any(done):
            ke = int(np.sum(done))
            esc_mu[n_esc:n_esc+ke] = np.abs(nvz[done])
            esc_pl[n_esc:n_esc+ke] = pl[done]
            esc_nb[n_esc:n_esc+ke] = nb[done]
            n_esc += ke
        stay = ~done
        if not np.any(stay):
            break
        tb_s = t_best[stay]
        x = x[stay] + tb_s * nvx[stay]
        y = y[stay] + tb_s * nvy[stay]
        z = z[stay] + tb_s * nvz[stay]
        nb = nb[stay]
        pl = pl[stay]

    mu_e = esc_mu[:n_esc]
    pl_e = esc_pl[:n_esc]
    res = {'f_esc': float(n_esc / n_photons), 'mean_N': float(np.mean(esc_nb[:n_esc]))}
    for nbins in [200, 2000, 5000]:
        dmu = 1.0 / nbins
        bidx = np.clip((mu_e * nbins).astype(np.int32), 0, nbins - 1)
        counts = np.bincount(bidx, minlength=nbins)
        a_bins = (counts / n_photons) / dmu
        k_pk = int(np.argmax(a_bins))
        err_pk = (np.sqrt(max(counts[k_pk], 1)) / n_photons) / dmu
        res[nbins] = (float(a_bins[k_pk]), float(err_pk))
        if nbins == 2000:
            mu_cut = np.min(np.where(a_bins >= 0.5 * a_bins[k_pk])[0]) * dmu
            pl_beam = pl_e[mu_e >= mu_cut]
            res['std_t_H'] = float(np.std(pl_beam) / H)
            res['H0_1'] = float(abs(np.mean(np.exp(1j * 1.0 * (pl_beam / H)))))
            res['H0_2'] = float(abs(np.mean(np.exp(1j * 2.0 * (pl_beam / H)))))
    return res

for th_deg, H in [(1.0, 100.0), (2.0, 100.0), (5.0, 100.0), (10.0, 100.0),
                  (5.0, 30.0), (10.0, 30.0), (20.0, 30.0), (20.0, 10.0), (30.0, 10.0)]:
    rf = solve_bicone_fredholm(th_deg, H, omega=1.0, N=300)
    mc = mc_bicone_check(th_deg, H, n_photons=200000, seed=5000 + int(10*th_deg + H))
    assert abs(mc['f_esc'] - 1.0) < 1e-3
    assert abs(mc['mean_N'] - rf['mean_N']) / max(rf['mean_N'], 1.0) < 0.025
    if th_deg >= 5.0:
        assert abs(mc[2000][0] - rf['a_pk']) < max(3.5 * mc[2000][1], 0.9)
    else:
        assert abs(mc[5000][0] - rf['a_pk']) < max(3.5 * mc[5000][1], 1.5)
    print(f"  th={th_deg:4.1f}d, H={H:3.0f}: Fredholm[a_pk={rf['a_pk']:5.2f}, <N>={rf['mean_N']:5.1f}] | "
          f"MC[<N>={mc['mean_N']:5.1f}; 200b={mc[200][0]:5.2f}, 2000b={mc[2000][0]:5.2f}+/-{mc[2000][1]:.2f}, "
          f"5000b={mc[5000][0]:5.2f}+/-{mc[5000][1]:.2f}] | sig(t)/H={mc['std_t_H']:5.2f}, |H0(1,2)|=({mc['H0_1']:.3f},{mc['H0_2']:.3f})")

# ==============================================================================
# 5. PULX CATALOG EXCLUSION AUDIT, M82 X-2 ORBITAL DECAY, & MODEL-DEPENDENT HLXs
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 5: PULX EXCLUSION AUDIT, M82 X-2 ORBITAL DECAY & MODEL-DEPENDENT HLXs")
print("=" * 80)

def pf_refl_upper_exact(a):
    if a <= 2.0:
        return 1.0
    th_max = np.arcsin(np.sqrt(2.0 / a))
    factor = 0.75 if th_max <= th_cross else 1.0 / (1.0 - lam1_cone(th_max))
    return min(1.0, factor * (2.0 * np.sqrt(2.0)) / (a**1.5))

def pf_sin_tot_upper(a, a_src_peak=2.0):
    half_pk = 0.5 * a_src_peak
    if a <= half_pk:
        return 1.0
    a_r = a - half_pk
    pf_r = pf_refl_upper_exact(a_r) if a_r > 2.0 else 1.0
    return min(1.0, (half_pk + a_r * pf_r) / a)

def pf_pp_tot_upper(a, a_src_peak=2.0):
    if a <= a_src_peak + 2.0:
        return 1.0
    a_r = a - a_src_peak
    pf_r = pf_refl_upper_exact(a_r)
    return min(1.0, (0.5 * a_src_peak + a_r * pf_r) / (a - 0.5 * a_src_peak))

def pf_misalign_vent_upper(a, a_src_peak=2.0):
    if a <= 2.0:
        return 1.0
    one_m_c = (2.0 / a) / (1.0 + np.sqrt(1.0 - 2.0 / a))
    f_dir_max = 0.5 * one_m_c * a_src_peak
    if f_dir_max >= 0.5:
        return 1.0
    return f_dir_max / (1.0 - f_dir_max)

def pf_misalign_comb_upper(a_r0, a_src_peak=2.0):
    if a_r0 <= 2.0:
        return 1.0
    one_m_c = (2.0 / a_r0) / (1.0 + np.sqrt(1.0 - 2.0 / a_r0))
    pf_r = pf_refl_upper_exact(a_r0)
    F_max = a_src_peak + a_r0 * (1.0 + pf_r)
    F_min = max(0.0, a_r0 * (1.0 - one_m_c * a_src_peak) * (1.0 - pf_r))
    return (F_max - F_min) / (F_max + F_min)

def invert_a(pf_obs, fn):
    if fn(2.001) < pf_obs:
        return 2.0
    return optimize.brentq(lambda a: fn(a) - pf_obs, 2.001, 1e5)

print("5A. Universal PF upper bounds at beaming a = 10, 20, 50, 100:")
for a in [10.0, 20.0, 50.0, 100.0]:
    print(f"  a={a:5.1f}: PF_refl<={pf_refl_upper_exact(a):5.2%} | PF_sin(pk=2)<={pf_sin_tot_upper(a,2):5.2%}, "
          f"(pk=4)<={pf_sin_tot_upper(a,4):5.2%} | PF_pp(pk=2)<={pf_pp_tot_upper(a,2):5.2%}, (pk=4)<={pf_pp_tot_upper(a,4):5.2%} | "
          f"PF_vent(pk=2)<={pf_misalign_vent_upper(a,2):5.2%} | PF_mis_comb(pk=2)<={pf_misalign_comb_upper(a,2):5.2%}, "
          f"(pk=4)<={pf_misalign_comb_upper(a,4):5.2%}")
assert pf_refl_upper_exact(20.0) < 0.024
assert pf_refl_upper_exact(100.0) < 0.0022
assert pf_misalign_comb_upper(100.0, 4.0) < 0.043

print("\n5B. Complete exclusion audit for all 6 confirmed extragalactic PULXs:")
print("    Benchmarks: a_KL (KL20/M+21 ref), KL20 (exact 1/b Table 1), KLM23 (exact 1/b Table 3).")
print("    Flags [sin2/sin4/mc2/mc4] indicate whether a_max < a_KL (Y=excluded, N=NOT excluded):")
pulxs = [
    ("NGC 5907 ULX-1 (lo 10%)",    1.0e41, 0.10, 100.0, 111.1, 100.0),
    ("NGC 5907 ULX-1 (<2.5k 12%)", 1.0e41, 0.12, 100.0, 111.1, 100.0),
    ("NGC 5907 ULX-1 (>7k 20%)",   1.0e41, 0.20, 100.0, 111.1, 100.0),
    ("NGC 300 ULX-1 (lo 50%)",     4.7e39, 0.50,  20.0,  20.0,   7.7),
    ("NGC 300 ULX-1 (3-20k 72%)",  4.7e39, 0.72,  20.0,  20.0,   7.7),
    ("NGC 300 ULX-1 (hi 80%)",     4.7e39, 0.80,  20.0,  20.0,   7.7),
    ("NGC 7793 P13 (lo 20%)",      1.0e40, 0.20,  20.0,  20.0,   8.3),
    ("NGC 7793 P13 (hi 25%)",      1.0e40, 0.25,  20.0,  20.0,   8.3),
    ("NGC 7793 P13 (10-20k 30%)",  1.0e40, 0.30,  20.0,  20.0,   8.3),
    ("M82 X-2 (3-30k 13%)",        1.0e40, 0.13,  20.0,  16.7,  33.3),
    ("M82 X-2 (ref 20%)",          1.0e40, 0.20,  20.0,  16.7,  33.3),
    ("M82 X-2 (10-30k max 23%)",   1.0e40, 0.23,  20.0,  16.7,  33.3),
    ("M51 ULX-7 (lo 12%)",         7.0e39, 0.12,  15.0,  11.1,  11.1),
    ("M51 ULX-7 (hi 20%)",         7.0e39, 0.20,  15.0,  11.1,  11.1),
    ("NGC 1313 X-2 (0.3-10k 5%)",  6.0e39, 0.05,  15.0,  None,  33.3),
]
for name, Lx, pf, a_kl, a_kl20, a_klm23 in pulxs:
    a_r   = invert_a(pf, pf_refl_upper_exact)
    a_s2  = invert_a(pf, lambda a: pf_sin_tot_upper(a, 2.0))
    a_s4  = invert_a(pf, lambda a: pf_sin_tot_upper(a, 4.0))
    a_mc2 = invert_a(pf, lambda a: pf_misalign_comb_upper(a, 2.0))
    a_mc4 = invert_a(pf, lambda a: pf_misalign_comb_upper(a, 4.0))
    flags = "/".join("Y" if x < a_kl else "N" for x in [a_s2, a_s4, a_mc2, a_mc4])
    s20 = f"{a_kl20:5.1f}" if a_kl20 is not None else "  ---"
    L_int_mc4 = Lx / a_mc4
    B_str = f", B_min(M15)={1e12*((L_int_mc4/3.5e38)**(4/3)):.2e} G" if L_int_mc4 >= 2.0e39 else " (L_int<2e39)"
    print(f"  {name:26s} (PF={pf:3.0%}, aKL={a_kl:3.0f}, KL20={s20}, KLM23={a_klm23:5.1f}): "
          f"a_max[refl={a_r:5.2f}, sin2={a_s2:5.2f}, sin4={a_s4:5.2f}, mc2={a_mc2:5.2f}, mc4={a_mc4:5.2f}] "
          f"| Excl[{flags}] | L_int(mc4)>={L_int_mc4:.2e}{B_str}")

assert invert_a(0.10, lambda a: pf_misalign_comb_upper(a, 4.0)) < 44.0
assert invert_a(0.50, lambda a: pf_misalign_comb_upper(a, 4.0)) < 10.0
assert invert_a(0.25, lambda a: pf_misalign_comb_upper(a, 4.0)) < 19.0
assert invert_a(0.20, lambda a: pf_misalign_comb_upper(a, 4.0)) > 22.0
assert invert_a(0.20, lambda a: pf_misalign_comb_upper(a, 2.0)) < 13.5
assert invert_a(0.12, lambda a: pf_misalign_comb_upper(a, 4.0)) > 36.0
assert invert_a(0.05, lambda a: pf_misalign_comb_upper(a, 4.0)) > 84.0

print("\n5C. M82 X-2 orbital decay (Bachetti+2022, arXiv:2112.00339; caveat King & Lasota 2021, arXiv:2112.03779):")
P_orb_s = 2.532948 * 86400.0
P_dot_orb = -5.69e-8
yr_s = 365.25 * 86400.0
rel_Pdot_yr = (P_dot_orb / P_orb_s) * yr_s
assert abs(rel_Pdot_yr - (-8.205e-6)) < 1e-8
M1 = 1.4
M_dot_Edd = 2.0e-8
for M2 in [5.2, 8.0, 10.0]:
    q = M2 / M1
    for beta, lbl in [(1.0, "cons (b=1)"), (0.0, "iso-reem (b=0)")]:
        br = 1.0 - q * (beta + q + (1.0 - beta) / 3.0) / (1.0 + q)
        Mdot = (M2 / (3.0 * abs(br))) * abs(rel_Pdot_yr)
        mdot = Mdot / M_dot_Edd
        b_KL = 73.0 / (mdot**2)
        L_KL = 1.8e38 * (1.0 + np.log(mdot)) / b_KL
        assert mdot > 200.0 and L_KL > 7e41
        print(f"  M2={M2:4.1f} Msun, {lbl:14s}: Mdot={Mdot:.2e} Msun/yr ({mdot:5.1f} Mdot_Edd) => "
              f"King a={1/b_KL:6.1f}, L_app_KL={L_KL:.2e} erg/s, PF_refl<={pf_refl_upper_exact(1/b_KL):.4%}")

print("\n5D. Model-dependent hard-band (>10 keV) & bolometric HLX luminosity estimates (UPDATED OUTFLOW GRID):")
print("    Assumptions stated explicitly: Shakura-Sunyaev L_int = L_Edd(M)*(1+ln mdot_0),")
print("    hard-band factor (1 + a_refl) applied to f_hard*L_int (f_hard=1 upper bound vs f_hard=0.3 typical ULX).")
L_Edd_1 = 1.48e38  # cosmic X=0.7
Nc_inf = N_compton_warm(10.0, np.inf, 0.3)
Nc_20  = N_compton_warm(10.0, 20.0, 0.3)
a_Th_stat_20 = 1.0 + C_Th * (Nc_20**(1.0 / 3.0))
a_Th_stat_inf = 1.0 + C_Th * (Nc_inf**(1.0 / 3.0))
a_1s_20 = 1.0 + C_1sc * (Nc_20**(2.0 / 3.0))
a_1s_inf = 1.0 + C_1sc * (Nc_inf**(2.0 / 3.0))

# Updated outflow-boosted total factors (1 + a_refl,num) across FULL E0 = 20, 50, 200 keV & beta_w = 0.2, 0.3 grid:
f_out_20_02  = 1.0 + grid_peaks_num[20.0][0.2][0]
f_out_20_03  = 1.0 + grid_peaks_num[20.0][0.3][0]
f_out_50_02  = 1.0 + grid_peaks_num[50.0][0.2][0]
f_out_50_03  = 1.0 + grid_peaks_num[50.0][0.3][0]
f_out_200_02 = 1.0 + grid_peaks_num[200.0][0.2][0]
f_out_200_03 = 1.0 + grid_peaks_num[200.0][0.3][0]
f_kn_200_03  = 1.0 + kn_peaks_num[200.0][0.3]
f_lum_max    = 1.0 + max(grid_peaks_lum[20.0][0.3][0], grid_peaks_lum[50.0][0.3][0], grid_peaks_lum[200.0][0.3][0])

print(f"  Total >10 keV factors (1+a_refl):")
print(f"    Static-wall asymptotics (kTe=0.3): E0=20:{a_Th_stat_20:.2f}, E0=inf:{a_Th_stat_inf:.2f}")
print(f"    Thomson-wall 3D MC photon-number (1+a_num, horizontal):")
print(f"      E0= 20 keV: 0.2c={f_out_20_02:.2f}, 0.3c={f_out_20_03:.2f}")
print(f"      E0= 50 keV: 0.2c={f_out_50_02:.2f}, 0.3c={f_out_50_03:.2f}")
print(f"      E0=200 keV: 0.2c={f_out_200_02:.2f}, 0.3c={f_out_200_03:.2f} (iso 0.3c={1.0+iso_peaks_num[200.0][0.3]:.2f}; exact KN 0.3c={f_kn_200_03:.2f})")
print(f"    Energy-flux (1+a_lum) peak over E0=20..200 keV (0.3c): {f_lum_max:.2f} (ULX CPL KN 0.3c={1.0+spec_res[('ulx_cpl','kn',0.3)]['a0_E10_lum']:.2f})")
print(f"    Single-scatter minimum-recoil (n_sub=1, kTe=0.3): E0=20:{a_1s_20:.2f}, E0=inf:{a_1s_inf:.2f}")

print("\n  (i) Mass sweep at fixed mdot_0 = 100 (f_hard = 1.0 conservative upper envelope on >10 keV):")
for M in [1.4, 10.0, 20.0, 30.0, 50.0, 100.0, 400.0, 1000.0]:
    L_int = L_Edd_1 * M * (1.0 + np.log(100.0))
    print(f"    M={M:6.1f} Msun: L_int={L_int:.2e} | stat(inf)={L_int*a_Th_stat_inf:.2e} | "
          f"out(20,0.3c)={L_int*f_out_20_03:.2e}, out(50,0.3c)={L_int*f_out_50_03:.2e}, out(200,0.3c)={L_int*f_out_200_03:.2e} | "
          f"1sc(inf)={L_int*a_1s_inf:.2e}")

print("\n  (ii) Sensitivity to mdot_0 = 30..1000 and f_hard = 0.3 vs 1.0 for sBHs (M = 10, 20, 30 Msun):")
print("       Showing (stat_inf, out_50_0.3c, out_200_0.3c_Th) columns:")
for M in [10.0, 20.0, 30.0]:
    for mdot in [30.0, 100.0, 300.0, 1000.0]:
        L_int = L_Edd_1 * M * (1.0 + np.log(mdot))
        print(f"    M={M:4.0f}, mdot={mdot:4.0f}: L_int={L_int:.2e} | "
              f"f=1.0:({L_int*a_Th_stat_inf:.2e},{L_int*f_out_50_03:.2e},{L_int*f_out_200_03:.2e}) | "
              f"f=0.3:({0.3*L_int*a_Th_stat_inf:.2e},{0.3*L_int*f_out_50_03:.2e},{0.3*L_int*f_out_200_03:.2e})")

L_10_Th_inf = L_Edd_1 * 10.0 * (1.0 + np.log(100.0)) * a_Th_stat_inf
L_10_out200 = L_Edd_1 * 10.0 * (1.0 + np.log(100.0)) * f_out_200_03
L_20_1sc_inf = L_Edd_1 * 20.0 * (1.0 + np.log(100.0)) * a_1s_inf
assert L_10_Th_inf < 3.5e40
assert L_10_out200 < 4.5e40
assert L_20_1sc_inf < 3.5e41

elapsed = time.time() - t_start
print("\n" + "=" * 80)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 80)
