#!/usr/bin/env python3
"""
Verification suite for PC-000080 (Revised):
Exact Azimuthal-Mode Radiative Transfer, Finite-Extent & Compton-Recoil Beaming
Analysis, and Accretor-Type Bounds in Ultraluminous X-Ray Source Funnels.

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

def solve_bicone_fredholm(th_deg, H, omega=1.0, N=300):
    """
    Exact deterministic m=0 & m=1 Fredholm solver for symmetric truncated bicone
    R(z) = 1 + |z|*tan(th), z in [-H, H], wall albedo omega in (0, 1].
    Uses antiderivative subtraction on the same-half-cone kernel and 4x24 Gauss-Legendre
    quadrature on the waist-occulted opposite-half-cone kernel, yielding zero angular-binning
    bias and zero Monte Carlo noise.
    """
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
    # Exact m=1 cosine moment for dipole f = 1 + sin(theta)*cos(phi):
    ant1 = 0.125 * (mu_ed * np.sqrt(np.maximum(0.0, 1.0 - mu_ed**2)) + np.arcsin(np.clip(mu_ed, -1.0, 1.0)))
    P1_src = ant1[1:] - ant1[:-1]

    P0 = linalg.solve(np.eye(N) - omega * M0, omega * P0_src)
    P1 = linalg.solve(np.eye(N) - omega * M1, omega * P1_src)
    mean_N = float(2.0 * np.sum(P0) / omega)

    # Fine inclination grid clustered near pole (exact continuum peak resolution)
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
        assert r['a_pk'] <= prev_apk + 0.05  # monotonic decrease from cylinder limit
        prev_apk = r['a_pk']
        if H == 100.0:
            bicone_100[th_deg] = r
        Rout = 1.0 + H * np.tan(np.deg2rad(th_deg))
        print(f"    th={th_deg:5.2f}d (Rout/Rin={Rout:5.2f}): E={r['E_cons']:.5f}, <N>={r['mean_N']:6.1f}, "
              f"a_pk={r['a_pk']:5.2f} (@i={r['inc_pk']:5.2f}d), a(0)={r['a0']:5.2f}, "
              f"maxPF={r['max_pf']:.4f}, Hid(<5%,<10%)=({r['f_hid5']:5.1%},{r['f_hid10']:5.1%})")

# Verify N=200 vs N=400 grid convergence at the sharpest narrow-cone case (th=1 deg, H=100)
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
for E0_lbl, E0 in [("inf", np.inf), ("50", 50.0), ("30", 30.0), ("20", 20.0)]:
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

# ==============================================================================
# 4. INDEPENDENT 3D MONTE CARLO CROSS-CHECKS (CONVERGED PHOTONS & BINNING)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 4: INDEPENDENT 3D MONTE CARLO CROSS-CHECKS (FIXED SEEDS)")
print("=" * 80)

def mc_cone_compton(th_deg, r_ratio=np.inf, n_photons=150000, wall_type='lambertian',
                    E0_keV=None, E_floor=4.0, beta_w=0.0, inject='horizontal', seed=100):
    rng = np.random.default_rng(seed)
    th = np.deg2rad(th_deg)
    st, ct, tt = np.sin(th), np.cos(th), np.tan(th)
    gamma_w = 1.0 / np.sqrt(1.0 - beta_w**2) if beta_w != 0.0 else 1.0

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

    E = np.full(n_photons, float(E0_keV)) if E0_keV is not None else None
    alive = np.ones(n_photons, dtype=bool)
    escaped = np.zeros(n_photons, dtype=bool)
    n_bounces = np.zeros(n_photons, dtype=np.int32)

    max_steps = 8000 if E0_keV is None else 500
    for _ in range(max_steps):
        idx = np.where(alive)[0]
        if len(idx) == 0:
            break
        n_bounces[idx] += 1
        phi = np.arctan2(y[idx], x[idx])
        cp, sp = np.cos(phi), np.sin(phi)

        if wall_type == 'lambertian':
            u1 = rng.random(len(idx))
            k_n = np.sqrt(u1)
            sz = np.sqrt(1.0 - u1)
            az = 2.0 * np.pi * rng.random(len(idx))
            k_tr = sz * np.cos(az)
            k_tp = sz * np.sin(az)
            if E is not None:
                v_tr = vx[idx]*(st*cp) + vy[idx]*(st*sp) + vz[idx]*ct
                v_tp = -vx[idx]*sp + vy[idx]*cp
                v_n  = vx[idx]*(-ct*cp) + vy[idx]*(-ct*sp) + vz[idx]*st
                cos_Th = v_tr * k_tr + v_tp * k_tp + v_n * k_n
                E[idx] = E[idx] / (1.0 + (E[idx] / m_e_keV) * (1.0 - cos_Th))
                cold = E[idx] < E_floor
                if np.any(cold):
                    alive[idx[cold]] = False
                    surv = ~cold
                    idx = idx[surv]
                    if len(idx) == 0:
                        break
                    k_tr, k_tp, k_n = k_tr[surv], k_tp[surv], k_n[surv]
                    cp, sp = cp[surv], sp[surv]
        else:
            v_tr = vx[idx]*(st*cp) + vy[idx]*(st*sp) + vz[idx]*ct
            v_tp = -vx[idx]*sp + vy[idx]*cp
            v_n  = vx[idx]*(-ct*cp) + vy[idx]*(-ct*sp) + vz[idx]*st
            if beta_w != 0.0:
                din = 1.0 - beta_w * v_tr
                v_tr_p = (v_tr - beta_w) / din
                v_tp_p = v_tp / (gamma_w * din)
                v_n_p  = v_n / (gamma_w * din)
                E_p = E[idx] * gamma_w * din
            else:
                v_tr_p, v_tp_p, v_n_p = v_tr, v_tp, v_n
                E_p = E[idx].copy()

            m = len(idx)
            kx = v_tr_p.copy()
            ky = v_tp_p.copy()
            kz = np.minimum(v_n_p, -1e-6)
            n0 = np.sqrt(kx**2 + ky**2 + kz**2)
            kx /= n0; ky /= n0; kz /= n0
            depth = np.zeros(m)
            E_loc = E_p.copy()
            in_wall = np.ones(m, dtype=bool)
            dead = np.zeros(m, dtype=bool)
            E_cut_loc = E_floor / (gamma_w * (1.0 + abs(beta_w))) if beta_w != 0.0 else E_floor

            while np.any(in_wall):
                j = np.where(in_wall)[0]
                tau = -np.log(rng.random(len(j)))
                d_new = depth[j] - kz[j] * tau
                esc_w = d_new <= 0.0
                in_wall[j[esc_w]] = False
                stay = j[~esc_w]
                if len(stay) == 0:
                    break
                depth[stay] = d_new[~esc_w]
                U = rng.random(len(stay))
                q = 4.0 * U - 2.0
                sq = np.sqrt(q**2 + 1.0)
                mu_sc = np.cbrt(q + sq) + np.cbrt(q - sq)
                sin_sc = np.sqrt(np.maximum(0.0, 1.0 - mu_sc**2))
                az_sc = 2.0 * np.pi * rng.random(len(stay))
                E_loc[stay] = E_loc[stay] / (1.0 + (E_loc[stay] / m_e_keV) * (1.0 - mu_sc))
                cold = E_loc[stay] < E_cut_loc
                if np.any(cold):
                    dead[stay[cold]] = True
                    in_wall[stay[cold]] = False
                stay2 = stay[~cold]
                if len(stay2) == 0:
                    continue
                mu_s = mu_sc[~cold]; sin_s = sin_sc[~cold]; az_s = az_sc[~cold]
                ox, oy, oz = kx[stay2], ky[stay2], kz[stay2]
                pole = np.abs(oz) > 0.9
                e1x = np.where(pole, 0.0, -oy)
                e1y = np.where(pole, oz, ox)
                e1z = np.where(pole, -oy, 0.0)
                n1 = np.sqrt(e1x**2 + e1y**2 + e1z**2)
                e1x /= n1; e1y /= n1; e1z /= n1
                e2x = oy * e1z - oz * e1y
                e2y = oz * e1x - ox * e1z
                e2z = ox * e1y - oy * e1x
                ca, sa = np.cos(az_s), np.sin(az_s)
                kx[stay2] = mu_s * ox + sin_s * (ca * e1x + sa * e2x)
                ky[stay2] = mu_s * oy + sin_s * (ca * e1y + sa * e2y)
                kz[stay2] = mu_s * oz + sin_s * (ca * e1z + sa * e2z)

            alive[idx[dead]] = False
            surv = ~dead
            idx = idx[surv]
            if len(idx) == 0:
                break
            k_tr_p, k_tp_p, k_n_p = kx[surv], ky[surv], kz[surv]
            E_out_p = E_loc[surv]
            cp, sp = cp[surv], sp[surv]
            if beta_w != 0.0:
                dout = 1.0 + beta_w * k_tr_p
                k_tr = (k_tr_p + beta_w) / dout
                k_tp = k_tp_p / (gamma_w * dout)
                k_n  = k_n_p / (gamma_w * dout)
                E[idx] = E_out_p * gamma_w * dout
            else:
                k_tr, k_tp, k_n = k_tr_p, k_tp_p, k_n_p
                E[idx] = E_out_p

        nvx = k_tr * (st*cp) - k_tp * sp + k_n * (-ct*cp)
        nvy = k_tr * (st*sp) + k_tp * cp + k_n * (-ct*sp)
        nvz = k_tr * ct                  + k_n * st
        nrm = np.sqrt(nvx**2 + nvy**2 + nvz**2)
        nvx /= nrm; nvy /= nrm; nvz /= nrm
        vx[idx], vy[idx], vz[idx] = nvx, nvy, nvz

        A = nvx**2 + nvy**2 - (tt**2) * (nvz**2)
        B = 2.0 * (x[idx] * nvx + y[idx] * nvy - (tt**2) * z[idx] * nvz)
        esc_inf = A <= 1e-14
        t_hit = np.where(~esc_inf, -B / np.where(~esc_inf, A, 1.0), np.inf)
        z_hit = z[idx] + t_hit * nvz
        esc = esc_inf | ((~esc_inf) & (z_hit > r_ratio * ct))
        escaped[idx[esc]] = True
        alive[idx[esc]] = False
        hit = idx[~esc]
        if len(hit) > 0:
            thit = t_hit[~esc]
            x[hit] += thit * vx[hit]
            y[hit] += thit * vy[hit]
            z[hit] += thit * vz[hit]

    esc_idx = np.where(escaped)[0]
    mu_e = vz[esc_idx]
    phi_e = np.arctan2(vy[esc_idx], vx[esc_idx])
    dmu = 0.1 * (1.0 - ct)
    m_face = mu_e >= (1.0 - dmu)
    m_rim = (mu_e >= ct) & (mu_e < ct + dmu)
    out = {
        'mean_N': float(np.mean(n_bounces[esc_idx])),
        'a0': float(w_scale * np.sum(m_face) / (n_photons * dmu)),
        'pf_rim': float(2.0 * np.mean(np.cos(phi_e[m_rim]))) if np.sum(m_rim) > 0 else 0.0,
    }
    if E is not None:
        E_e = E[esc_idx]
        c10 = int(np.sum(m_face & (E_e >= 10.0)))
        c5 = int(np.sum(m_face & (E_e >= 5.0)))
        out['a0_E10'] = float(w_scale * c10 / (n_photons * dmu))
        out['err_E10'] = float(w_scale * np.sqrt(max(c10, 1)) / (n_photons * dmu))
        out['a0_E5'] = float(w_scale * c5 / (n_photons * dmu))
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

print("\n4B. Converged 3D Semi-Infinite Thomson/Rayleigh + Cold Compton Recoil MC (150k photons, E0=20->10 keV):")
print("    Comparing static wall (beta_w=0) vs moving outflows (beta_w=0.2, 0.3) and horizontal vs isotropic injection:")
Nc_20_10 = N_compton_warm(10.0, 20.0, 0.0)
a_Th_stat_20 = C_Th * (Nc_20_10**(1.0 / 3.0))
max_stat_mc = 0.0
max_b02_mc = 0.0
max_b03_mc = 0.0
for th_deg in [15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0]:
    st = np.sin(np.deg2rad(th_deg))
    ana_Th = (2.0 / st**2) * (1.0 - special.erfcx((np.sqrt(3.0) / 4.0) * (st**3) * np.sqrt(Nc_20_10)))
    mc0 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=20.0, beta_w=0.0, seed=8000+int(th_deg))
    mc2 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=20.0, beta_w=0.2, seed=8200+int(th_deg))
    mc3 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=20.0, beta_w=0.3, seed=8300+int(th_deg))
    max_stat_mc = max(max_stat_mc, mc0['a0_E10'])
    max_b02_mc = max(max_b02_mc, mc2['a0_E10'])
    max_b03_mc = max(max_b03_mc, mc3['a0_E10'])
    # Static-wall 3D MC stays below static-wall asymptotic formula at every angle
    assert mc0['a0_E10'] < ana_Th + 0.05
    print(f"  th={th_deg:4.1f}d: Ana_stat={ana_Th:.2f} | MC(b=0)={mc0['a0_E10']:.2f}+/-{mc0['err_E10']:.2f} | "
          f"MC(b=0.2)={mc2['a0_E10']:.2f}+/-{mc2['err_E10']:.2f} [E>5:{mc2['a0_E5']:.2f}] | "
          f"MC(b=0.3)={mc3['a0_E10']:.2f}+/-{mc3['err_E10']:.2f}")

# Explicitly assert static-wall ceiling holds for b=0 AND is exceeded for b=0.2 and b=0.3:
assert max_stat_mc < a_Th_stat_20
assert max_b02_mc > a_Th_stat_20 + 0.12  # confirms ~2.24-2.28 > 2.06 at 25-30 deg!
assert max_b03_mc > 2.55                 # confirms ~2.65-2.75 at 20-25 deg!
print(f"  Peak E0=20->10 keV: Static-wall Ana={a_Th_stat_20:.2f}, MC(b=0)={max_stat_mc:.2f} (<Ana), "
      f"MC(b=0.2)={max_b02_mc:.2f} (>Ana!), MC(b=0.3)={max_b03_mc:.2f} (>Ana!)")

# Isotropic central-source injection & E0=50 keV cross-check (150k photons)
print("  Isotropic central-source injection (E0=20->10 keV, 150k photons):")
for th_deg in [20.0, 25.0, 30.0]:
    m0 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=20.0, beta_w=0.0, inject='isotropic', seed=9000+int(th_deg))
    m2 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=20.0, beta_w=0.2, inject='isotropic', seed=9200+int(th_deg))
    m3 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=20.0, beta_w=0.3, inject='isotropic', seed=9300+int(th_deg))
    print(f"    th={th_deg:4.1f}d: MC_iso(b=0)={m0['a0_E10']:.2f}+/-{m0['err_E10']:.2f}, "
          f"MC_iso(b=0.2)={m2['a0_E10']:.2f}+/-{m2['err_E10']:.2f}, MC_iso(b=0.3)={m3['a0_E10']:.2f}+/-{m3['err_E10']:.2f}")

print("  Higher initial energy E0=50->10 keV (horizontal, 150k photons; static-wall Ana_max=2.41):")
max_b02_50_mc = 0.0
for th_deg in [25.0, 30.0, 35.0]:
    m0 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=50.0, beta_w=0.0, seed=9500+int(th_deg))
    m2 = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=150000, wall_type='thomson', E0_keV=50.0, beta_w=0.2, seed=9600+int(th_deg))
    max_b02_50_mc = max(max_b02_50_mc, m2['a0_E10'])
    print(f"    th={th_deg:4.1f}d: MC(b=0)={m0['a0_E10']:.2f}+/-{m0['err_E10']:.2f}, MC(b=0.2)={m2['a0_E10']:.2f}+/-{m2['err_E10']:.2f}")
    assert m2['a0_E10'] > 2.65  # exceeds even E0=inf, kTe=0.3 static-wall 2.65!

print("  Single-scatter minimum-recoil (n_sub=1, E0=20->10 keV, 60k photons) cross-check:")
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
    x = np.zeros(n_photons); y = np.zeros(n_photons); z = np.zeros(n_photons)
    vx = sin0.copy(); vy = np.zeros(n_photons); vz = mu0.copy()
    alive = np.ones(n_photons, dtype=bool)
    escaped = np.zeros(n_photons, dtype=bool)
    n_bounces = np.zeros(n_photons, dtype=np.int32)
    path_len = np.zeros(n_photons, dtype=np.float64)

    denom0 = sin0 - np.abs(mu0) * tt
    t_wall0 = np.where(denom0 > 1e-14, 1.0 / np.where(denom0 > 1e-14, denom0, 1.0), np.inf)
    t_exit0 = np.where(np.abs(mu0) > 1e-14, H / np.where(np.abs(mu0) > 1e-14, np.abs(mu0), 1.0), np.inf)
    dir_esc = t_exit0 <= t_wall0
    escaped[dir_esc] = True
    path_len[dir_esc] = t_exit0[dir_esc]
    alive[dir_esc] = False
    hit0 = ~dir_esc
    x[hit0] = t_wall0[hit0] * vx[hit0]
    y[hit0] = t_wall0[hit0] * vy[hit0]
    z[hit0] = t_wall0[hit0] * vz[hit0]
    path_len[hit0] = t_wall0[hit0]

    for _ in range(max_steps):
        idx = np.where(alive)[0]
        if len(idx) == 0:
            break
        n_bounces[idx] += 1
        phi = np.arctan2(y[idx], x[idx])
        cp, sp = np.cos(phi), np.sin(phi)
        sz_sgn = np.where(z[idx] >= 0.0, 1.0, -1.0)
        u1 = rng.random(len(idx))
        kn = np.sqrt(u1); ks = np.sqrt(1.0 - u1)
        az = 2.0 * np.pi * rng.random(len(idx))
        ktr = ks * np.cos(az); ktp = ks * np.sin(az)
        nvx = ktr * (st*cp) - ktp * sp + kn * (-ct*cp)
        nvy = ktr * (st*sp) + ktp * cp + kn * (-ct*sp)
        nvz = ktr * (sz_sgn*ct)        + kn * (sz_sgn*st)
        nrm = np.sqrt(nvx**2 + nvy**2 + nvz**2)
        nvx /= nrm; nvy /= nrm; nvz /= nrm
        vx[idx], vy[idx], vz[idx] = nvx, nvy, nvz

        xi, yi, zi = x[idx], y[idx], z[idx]
        t_top = np.where(nvz > 1e-14, (H - zi) / np.where(nvz > 1e-14, nvz, 1.0), np.inf)
        t_bot = np.where(nvz < -1e-14, (-H - zi) / np.where(nvz < -1e-14, nvz, -1.0), np.inf)
        use_top = t_top < t_bot
        t_best = np.where(use_top, t_top, t_bot)
        hit_type = np.where(use_top, 1, -1)

        for s_cone in (+1.0, -1.0):
            R_s = 1.0 + s_cone * zi * tt
            dR_s = s_cone * nvz * tt
            A = nvx**2 + nvy**2 - dR_s**2
            B = 2.0 * (xi * nvx + yi * nvy - R_s * dR_s)
            C = xi**2 + yi**2 - R_s**2
            same = (sz_sgn == s_cone)
            t_same = np.where(same & (A > 1e-14) & (B < -1e-14), -B / np.where(A > 1e-14, A, 1.0), np.inf)
            z_same = zi + t_same * nvz
            ok_same = same & np.isfinite(t_same) & (t_same > 1e-11) & (s_cone * z_same >= -1e-12) & (np.abs(z_same) <= H + 1e-12)
            upd = ok_same & (t_same < t_best)
            t_best = np.where(upd, t_same, t_best)
            hit_type = np.where(upd, 0, hit_type)

            disc = B**2 - 4.0 * A * C
            opp = (~same) & (disc >= 0.0)
            if np.any(opp):
                sqd = np.sqrt(np.maximum(0.0, disc))
                near_lin = opp & (np.abs(A) < 1e-12)
                t_lin = np.where(near_lin & (np.abs(B) > 1e-14), -C / np.where(np.abs(B) > 1e-14, B, 1.0), np.inf)
                t1 = np.where(opp & (~near_lin), (-B - sqd) / np.where(np.abs(A) >= 1e-12, 2.0 * A, 1.0), t_lin)
                t2 = np.where(opp & (~near_lin), (-B + sqd) / np.where(np.abs(A) >= 1e-12, 2.0 * A, 1.0), np.inf)
                for tr in (t1, t2):
                    zr = zi + tr * nvz
                    ok_r = opp & (tr > 1e-11) & (s_cone * zr >= -1e-12) & (np.abs(zr) <= H + 1e-12) & (2.0 * A * tr + B > 0.0)
                    upd_r = ok_r & (tr < t_best)
                    t_best = np.where(upd_r, tr, t_best)
                    hit_type = np.where(upd_r, 0, hit_type)

        path_len[idx] += t_best
        x[idx] += t_best * nvx
        y[idx] += t_best * nvy
        z[idx] += t_best * nvz
        done = hit_type != 0
        escaped[idx[done]] = True
        alive[idx[done]] = False

    mu_e = np.abs(vz[escaped])
    pl_e = path_len[escaped]
    res = {'f_esc': float(np.mean(escaped)), 'mean_N': float(np.mean(n_bounces[escaped]))}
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
    # High-resolution MC agrees with exact Fredholm within ~3-sigma (or 2000-bin for wide cones)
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
print("    Benchmarks: a_KL (KL20/M+21 ref), KL20 (exact 1/b Table 1), KLM23 (exact 1/b Table 2).")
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
    # Mushtukov et al. (2015) L_39** ~ 0.35 B_12^(3/4) valid for L_int >= 2e39 erg/s (B >= 1e13 G)
    B_str = f", B_min(M15)={1e12*((L_int_mc4/3.5e38)**(4/3)):.2e} G" if L_int_mc4 >= 2.0e39 else " (L_int<2e39)"
    print(f"  {name:26s} (PF={pf:3.0%}, aKL={a_kl:3.0f}, KL20={s20}, KLM23={a_klm23:5.1f}): "
          f"a_max[refl={a_r:5.2f}, sin2={a_s2:5.2f}, sin4={a_s4:5.2f}, mc2={a_mc2:5.2f}, mc4={a_mc4:5.2f}] "
          f"| Excl[{flags}] | L_int(mc4)>={L_int_mc4:.2e}{B_str}")

# Exact assertions matching honest exclusion boundaries (Request 3):
assert invert_a(0.10, lambda a: pf_misalign_comb_upper(a, 4.0)) < 44.0   # NGC 5907 ULX-1 excluded << 100
assert invert_a(0.50, lambda a: pf_misalign_comb_upper(a, 4.0)) < 10.0   # NGC 300 ULX-1 excluded < 20
assert invert_a(0.25, lambda a: pf_misalign_comb_upper(a, 4.0)) < 19.0   # NGC 7793 P13 (25%) excluded < 20
assert invert_a(0.20, lambda a: pf_misalign_comb_upper(a, 4.0)) > 22.0   # M82 X-2 / P13 (20%) NOT excluded vs 20 at pk=4!
assert invert_a(0.20, lambda a: pf_misalign_comb_upper(a, 2.0)) < 13.5   # ...but ARE excluded vs 20 at pk=2!
assert invert_a(0.12, lambda a: pf_misalign_comb_upper(a, 4.0)) > 36.0   # M51 ULX-7 (12%) NOT excluded vs 15
assert invert_a(0.05, lambda a: pf_misalign_comb_upper(a, 4.0)) > 84.0   # NGC 1313 X-2 (5%) NOT excluded vs 15

print("\n5C. M82 X-2 orbital decay (Bachetti+2022, arXiv:2112.00339; caveat King & Lasota 2021, arXiv:2112.03779):")
P_orb_s = 2.532948 * 86400.0
P_dot_orb = -5.69e-8
yr_s = 365.25 * 86400.0
rel_Pdot_yr = (P_dot_orb / P_orb_s) * yr_s
assert abs(rel_Pdot_yr - (-8.205e-6)) < 1e-8
M1 = 1.4
M_dot_Edd = 2.0e-8  # M_sun/yr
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

print("\n5D. Model-dependent hard-band (>10 keV) & bolometric HLX luminosity estimates:")
print("    Assumptions stated explicitly: Shakura-Sunyaev L_int = L_Edd(M)*(1+ln mdot_0),")
print("    hard-band factor (1 + a_refl) applied to f_hard*L_int (f_hard=1 upper bound vs f_hard=0.3 typical ULX).")
L_Edd_1 = 1.48e38  # cosmic X=0.7
Nc_inf = N_compton_warm(10.0, np.inf, 0.3)
Nc_20  = N_compton_warm(10.0, 20.0, 0.3)
a_Th_stat_20 = 1.0 + C_Th * (Nc_20**(1.0 / 3.0))
a_Th_stat_inf = 1.0 + C_Th * (Nc_inf**(1.0 / 3.0))
a_1s_20 = 1.0 + C_1sc * (Nc_20**(2.0 / 3.0))
a_1s_inf = 1.0 + C_1sc * (Nc_inf**(2.0 / 3.0))
# Outflow-boosted total factors from Section 4B converged 3D MC:
a_out_02_20 = 1.0 + max_b02_mc    # E0=20, beta=0.2 (~3.28)
a_out_03_20 = 1.0 + max_b03_mc    # E0=20, beta=0.3 (~3.85)
a_out_02_50 = 1.0 + max_b02_50_mc # E0=50, beta=0.2 (~3.93)
print(f"  Total >10 keV factors (1+a_refl): stat_Th(20,inf)=({a_Th_stat_20:.2f},{a_Th_stat_inf:.2f}), "
      f"MC_outflow(0.2c/20,0.3c/20,0.2c/50)=({a_out_02_20:.2f},{a_out_03_20:.2f},{a_out_02_50:.2f}), 1sc(20,inf)=({a_1s_20:.2f},{a_1s_inf:.2f})")
print("  (i) Mass sweep at fixed mdot_0 = 100 (f_hard = 1.0 conservative upper envelope on >10 keV):")
for M in [1.4, 10.0, 20.0, 30.0, 50.0, 100.0, 400.0, 1000.0]:
    L_int = L_Edd_1 * M * (1.0 + np.log(100.0))
    print(f"    M={M:6.1f} Msun: L_int={L_int:.2e} | stat_Th(inf)={L_int*a_Th_stat_inf:.2e}, "
          f"out(0.2c,50)={L_int*a_out_02_50:.2e}, out(0.3c,20)={L_int*a_out_03_20:.2e} | "
          f"1sc(inf)={L_int*a_1s_inf:.2e}")
print("  (ii) Sensitivity to mdot_0 = 30..1000 and f_hard = 0.3 vs 1.0 for sBHs (M = 10, 20, 30 Msun):")
for M in [10.0, 20.0, 30.0]:
    for mdot in [30.0, 100.0, 300.0, 1000.0]:
        L_int = L_Edd_1 * M * (1.0 + np.log(mdot))
        print(f"    M={M:4.0f}, mdot={mdot:4.0f}: L_int={L_int:.2e} | "
              f"L_hard(f=1,stat/0.2c50)=({L_int*a_Th_stat_inf:.2e},{L_int*a_out_02_50:.2e}) | "
              f"L_hard(f=0.3,stat/0.2c50)=({0.3*L_int*a_Th_stat_inf:.2e},{0.3*L_int*a_out_02_50:.2e})")

L_10_Th_inf = L_Edd_1 * 10.0 * (1.0 + np.log(100.0)) * a_Th_stat_inf
L_20_1sc_inf = L_Edd_1 * 20.0 * (1.0 + np.log(100.0)) * a_1s_inf
assert L_10_Th_inf < 3.5e40
assert L_20_1sc_inf < 3.5e41

elapsed = time.time() - t_start
print("\n" + "=" * 80)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 80)
