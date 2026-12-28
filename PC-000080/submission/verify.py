#!/usr/bin/env python3
"""
Verification suite for PC-000080:
Exact Azimuthal-Mode Radiative Transfer, Compton-Recoil Beaming Ceilings,
and Accretor-Type Bounds in Ultraluminous X-Ray Source Funnels.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
All Monte Carlo checks use fixed seeds for bit-for-bit reproducibility.
"""

import time
import numpy as np
from scipy import integrate, linalg, optimize, special
from numpy.polynomial.legendre import leggauss

t_start = time.time()

# ==============================================================================
# 1. EXACT CYLINDER & CONE AZIMUTHAL KERNELS, ANTIDERIVATIVES, AND EIGENVALUES
# ==============================================================================
print("=" * 78)
print("SECTION 1: EXACT AZIMUTHAL KERNELS, CONE-TO-CYLINDER REDUCTION & EIGENVALUES")
print("=" * 78)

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
# 2. CYLINDER DIFFUSION ASYMPTOTICS & DETERMINISTIC FREDHOLM PULSATION HIDING
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: CYLINDER DIFFUSION ASYMPTOTICS & EXACT FREDHOLM HIDING FRACTIONS")
print("=" * 78)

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

cyl_results = {}
for h in [2.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
    N = 400
    edges = np.linspace(-h, h, N + 1)
    u = 0.5 * (edges[:-1] + edges[1:])
    du = edges[1] - edges[0]
    M0 = F0_cyl(u[:, None] - edges[None, :-1]) - F0_cyl(u[:, None] - edges[None, 1:])
    M1 = F1_cyl(u[:, None] - edges[None, :-1]) - F1_cyl(u[:, None] - edges[None, 1:])
    R0 = linalg.inv(np.eye(N) - M0)
    R1 = linalg.inv(np.eye(N) - M1)
    S0 = (1.0 / (4.0 * np.pi)) / (1.0 + u**2)**1.5
    S1_dip = S0 / np.sqrt(1.0 + u**2)
    S1_m1 = S0.copy()
    J0 = R0 @ S0
    J1_dip = R1 @ S1_dip
    J1_m1 = R1 @ S1_m1

    t_grid = np.linspace(0.0, 1.0, 1001)
    mu_edges = 1.0 - t_grid**3
    mu_mids = 0.5 * (mu_edges[:-1] + mu_edges[1:])
    dmu = mu_edges[:-1] - mu_edges[1:]
    incs = np.arccos(mu_mids)

    a_tot = np.zeros_like(incs)
    a_refl = np.zeros_like(incs)
    pf_dip = np.zeros_like(incs)
    pf_m1 = np.zeros_like(incs)
    for k, inc in enumerate(incs):
        si, ti = np.sin(inc), np.tan(inc)
        mc = 0.5 * (h - u) * ti
        vis = mc < 1.0
        L0_r = L1_rd = L1_rm = 0.0
        if np.any(vis):
            mcv = mc[vis]
            sq = np.sqrt(1.0 - mcv**2)
            E0 = (2.0 / np.pi) * si * sq
            E1 = -(1.0 / np.pi) * si * (np.arccos(mcv) + mcv * sq)
            L0_r = 4.0 * np.pi * np.sum(E0 * J0[vis]) * du
            L1_rd = 4.0 * np.pi * np.sum(E1 * J1_dip[vis]) * du
            L1_rm = 4.0 * np.pi * np.sum(E1 * J1_m1[vis]) * du
        L0_d = 1.0 if ti <= 1.0 / h else 0.0
        L1_dd = si if ti <= 1.0 / h else 0.0
        L1_dm = 1.0 if ti <= 1.0 / h else 0.0
        a_refl[k] = L0_r
        a_tot[k] = L0_d + L0_r
        pf_dip[k] = abs(L1_dd + L1_rd) / max(a_tot[k], 1e-30)
        pf_m1[k] = abs(L1_dm + L1_rm) / max(a_tot[k], 1e-30)

    E_cons = np.sum(a_tot * dmu)
    assert abs(E_cons - 1.0) < 5e-4
    k_pk = np.argmax(a_tot)
    k_rpk = np.argmax(a_refl)
    m_ulx = a_tot >= 2.0
    f_hid5 = np.sum(dmu[m_ulx & (pf_dip < 0.05)]) / np.sum(dmu[m_ulx])
    f_hid10 = np.sum(dmu[m_ulx & (pf_dip < 0.10)]) / np.sum(dmu[m_ulx])
    f_hid10_m1 = np.sum(dmu[m_ulx & (pf_m1 < 0.10)]) / np.sum(dmu[m_ulx])
    cyl_results[h] = (a_tot[k_pk], np.max(pf_dip[m_ulx]), f_hid5, f_hid10)
    print(f"  h={h:5.1f}: E={E_cons:.5f}, a_pk={a_tot[k_pk]:6.2f}, a_rpk/h={a_refl[k_rpk]/h:.5f}, "
          f"alpha*={h*np.tan(incs[k_rpk]):.4f}, maxPF_dip={np.max(pf_dip[m_ulx]):.4f}, "
          f"Hid_dip(<5%,<10%)=({f_hid5:5.1%},{f_hid10:5.1%}), Hid_m1(<10%)={f_hid10_m1:5.1%}")

slope_50_100 = (cyl_results[100.0][0] - cyl_results[50.0][0]) / 50.0
assert abs(slope_50_100 - c0_cyl) < 0.005
print(f"  Verified linear slope (h=50->100): {slope_50_100:.5f} vs exact c0 = {c0_cyl:.5f}")

# ==============================================================================
# 3. CHANDRASEKHAR H-FUNCTION & FINITE-ALBEDO / COMPTON-RECOIL CEILINGS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: CHANDRASEKHAR H-FUNCTION & HARD-BAND COMPTON-RECOIL CEILINGS")
print("=" * 78)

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

# Constant-albedo ceiling: a_max(omega) = (2^(5/3)/3) * (omega/(1-omega))^(2/3)
C_omega = (2.0**(5.0 / 3.0)) / 3.0
for om in [0.98, 0.95, 0.90]:
    a_ana = C_omega * ((om / (1.0 - om))**(2.0 / 3.0))
    res_om = optimize.minimize_scalar(lambda x: -(2.0 * om * x) / (1.0 - om + om * x**3), bounds=(1e-5, 1.0), method='bounded', options={'xatol': 1e-12})
    assert abs(a_ana - (-res_om.fun)) < 1e-11
    print(f"  Constant albedo omega={om:.2f}: exact max a_refl = {a_ana:7.4f} at th_opt = {np.rad2deg(np.arcsin(res_om.x)):5.2f} deg")

# Single-scatter & semi-infinite Thomson ceiling constants
u_star = optimize.brentq(lambda u: np.exp(u) - 1.0 - 1.5 * u, 0.1, 2.0)
C_1sc = 2.0 * (1.0 - np.exp(-u_star)) / (u_star**(2.0 / 3.0))
res_Th = optimize.minimize_scalar(lambda y: -(1.0 - special.erfcx(y)) / (y**(2.0 / 3.0)), bounds=(1e-3, 10.0), method='bounded')
y_star_Th = res_Th.x
C_Th = 2.0 * ((np.sqrt(3.0) / 4.0)**(2.0 / 3.0)) * (-res_Th.fun)
print(f"Single-scatter ceiling constant:       u* = {u_star:.8f}, C_1sc = {C_1sc:.8f}")
print(f"Semi-infinite Thomson ceiling constant: y* = {y_star_Th:.8f}, C_Th  = {C_Th:.8f}")

m_e_keV = 510.99895
def N_compton_warm(E_cut, E0=np.inf, kTe=0.0):
    if kTe == 0.0:
        return m_e_keV * (1.0 / E_cut - (0.0 if np.isinf(E0) else 1.0 / E0))
    T4 = 4.0 * kTe
    num = 1.0 if np.isinf(E0) else (1.0 - T4 / E0)
    den = 1.0 - T4 / E_cut
    return (m_e_keV / T4) * np.log(num / den)

print("\nWarm-wall Kompaneets Compton ceilings (E > 10 keV):")
for E0_lbl, E0 in [("inf", np.inf), ("30", 30.0), ("20", 20.0)]:
    parts = []
    for kTe in [0.0, 0.3, 1.0]:
        Nc = N_compton_warm(10.0, E0, kTe)
        parts.append(f"kTe={kTe:.1f}:(N={Nc:4.1f}, a_Th={C_Th*Nc**(1/3):.2f}, a_1sc={C_1sc*Nc**(2/3):.2f})")
    print(f"  E0={E0_lbl:>3s} -> E>10 keV: " + " | ".join(parts))

# ==============================================================================
# 4. INDEPENDENT 3D MONTE CARLO CROSS-CHECKS:
#    (4A) Infinite Lambertian cones vs exact analytical Theorem 1 & 2
#    (4B) Semi-infinite Thomson/Rayleigh walls + Compton recoil + 0.2c outflow
#    (4C) Finite truncated biconical funnels: beaming ceiling, hiding, light-travel time
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: INDEPENDENT 3D MONTE CARLO CROSS-CHECKS (FIXED SEEDS)")
print("=" * 78)

def mc_cone_compton(th_deg, r_ratio=np.inf, n_photons=40000, wall_type='lambertian',
                    E0_keV=None, E_floor=3.0, beta_w=0.0, seed=100):
    rng = np.random.default_rng(seed)
    th = np.deg2rad(th_deg)
    st, ct, tt = np.sin(th), np.cos(th), np.tan(th)
    gamma_w = 1.0 / np.sqrt(1.0 - beta_w**2) if beta_w != 0.0 else 1.0

    x = np.full(n_photons, st)
    y = np.zeros(n_photons)
    z = np.full(n_photons, ct)
    vx = np.ones(n_photons)
    vy = np.zeros(n_photons)
    vz = np.zeros(n_photons)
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
        'a0': float(np.sum(m_face) / (n_photons * dmu)),
        'pf_rim': float(2.0 * np.mean(np.cos(phi_e[m_rim]))) if np.sum(m_rim) > 0 else 0.0,
    }
    if E is not None:
        E_e = E[esc_idx]
        out['a0_E10'] = float(np.sum(m_face & (E_e >= 10.0)) / (n_photons * dmu))
        out['a0_E5'] = float(np.sum(m_face & (E_e >= 5.0)) / (n_photons * dmu))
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

print("\n4B. Semi-infinite Thomson/Rayleigh + cold Compton recoil (E0=20 -> E>10 keV) MC vs Analytical:")
Nc_20_10 = N_compton_warm(10.0, 20.0, 0.0)
for th_deg in [45.0, 30.0, 20.0, 15.0, 10.0]:
    th = np.deg2rad(th_deg)
    st = np.sin(th)
    ana_Th = (2.0 / st**2) * (1.0 - special.erfcx((np.sqrt(3.0) / 4.0) * (st**3) * np.sqrt(Nc_20_10)))
    ana_1s = (2.0 / st**2) * (1.0 - (1.0 - st**3)**Nc_20_10)
    mc_T = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=30000, wall_type='thomson', E0_keV=20.0, E_floor=4.0, beta_w=0.0, seed=800+int(th_deg))
    mc_Tw = mc_cone_compton(th_deg, r_ratio=100.0, n_photons=30000, wall_type='thomson', E0_keV=20.0, E_floor=4.0, beta_w=0.2, seed=900+int(th_deg))
    mc_1s = mc_cone_compton(th_deg, r_ratio=np.inf, n_photons=30000, wall_type='lambertian', E0_keV=20.0, E_floor=4.0, beta_w=0.0, seed=950+int(th_deg))
    assert mc_T['a0_E10'] < 2.2
    assert mc_Tw['a0_E10'] < 2.8
    assert mc_1s['a0_E10'] < C_1sc * (Nc_20_10**(2.0 / 3.0)) + 0.5
    print(f"  th={th_deg:4.1f} deg: Thom(b=0)={mc_T['a0_E10']:4.2f} (Ana_Th={ana_Th:4.2f}), "
          f"Thom(b=0.2)={mc_Tw['a0_E10']:4.2f}, 1sc_MC={mc_1s['a0_E10']:5.2f} (Ana_1sc={ana_1s:5.2f})")

print("\n4C. Finite truncated biconical funnel R(z) = 1 + |z|tan(th), z in [-H, H] (equal-dmu bins, 150k photons):")
def mc_biconical_equal_dmu(th_deg, H, n_photons=150000, seed=3000):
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

    for _ in range(4000):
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
    phi_e = np.arctan2(vy[escaped], vx[escaped])
    sin0_e = sin0[escaped]
    pl_e = path_len[escaped]
    # Use 200 equal-solid-angle bins in mu in [0, 1] (dmu = 0.005 => >= 1500 photons in every beamed bin!)
    nbins = 200
    dmu = 1.0 / nbins
    bidx = np.clip((mu_e * nbins).astype(np.int32), 0, nbins - 1)
    counts = np.bincount(bidx, minlength=nbins)
    a_bins = (counts / n_photons) / dmu
    sum_dip = np.bincount(bidx, weights=sin0_e * np.cos(phi_e), minlength=nbins)
    pf_dip = np.abs(sum_dip) / np.maximum(counts, 1)

    E_cons = float(np.sum(a_bins) * dmu)
    a_pk = float(np.max(a_bins))
    m_ulx = a_bins >= 2.0
    f_hid5 = float(np.sum(m_ulx & (pf_dip < 0.05)) / max(np.sum(m_ulx), 1))
    f_hid10 = float(np.sum(m_ulx & (pf_dip < 0.10)) / max(np.sum(m_ulx), 1))
    # Light-travel-time transfer |H0(xi_H)| inside beaming peak (a >= 0.5*a_pk):
    mu_cut = np.min(np.where(a_bins >= 0.5 * a_pk)[0]) * dmu
    pl_beam = pl_e[mu_e >= mu_cut]
    H0_1 = float(abs(np.mean(np.exp(1j * 1.0 * (pl_beam / H)))))
    H0_2 = float(abs(np.mean(np.exp(1j * 2.0 * (pl_beam / H)))))
    return {
        'E_cons': E_cons, 'a_pk': a_pk, 'a_face': float(a_bins[-1]),
        'mean_N': float(np.mean(n_bounces[escaped])),
        'std_t_H': float(np.std(pl_beam) / H),
        'max_pf_dip': float(np.max(pf_dip[m_ulx])),
        'f_hid5': f_hid5, 'f_hid10': f_hid10,
        'H0_1': H0_1, 'H0_2': H0_2,
    }

for th_deg, H in [(5.0, 30.0), (5.0, 100.0), (10.0, 10.0), (10.0, 30.0), (10.0, 100.0),
                  (15.0, 30.0), (20.0, 10.0), (20.0, 30.0), (30.0, 10.0), (30.0, 30.0)]:
    r = mc_biconical_equal_dmu(th_deg, H, n_photons=150000, seed=3000 + int(10*th_deg + H))
    assert abs(r['E_cons'] - 1.0) < 1e-3
    print(f"  th={th_deg:4.0f} deg, H/Rin={H:3.0f}: E={r['E_cons']:.4f}, a_pk={r['a_pk']:5.2f}, "
          f"<N>={r['mean_N']:5.1f}, sig(t)/H={r['std_t_H']:4.2f}, maxPF_dip={r['max_pf_dip']:.4f}, "
          f"Hid(<5%,<10%)=({r['f_hid5']:5.1%},{r['f_hid10']:5.1%}), |H0(1,2)|=({r['H0_1']:.3f},{r['H0_2']:.3f})")

# ==============================================================================
# 5. QUANTITATIVE PULX CATALOG, M82 X-2 ORBITAL DECAY, & sBH-VS-IMBH HLX BOUNDS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 5: PULX CATALOG BOUNDS, M82 X-2 ORBITAL DECAY & HLX/IMBH CEILINGS")
print("=" * 78)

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

print("5A. Universal PF upper bounds at King-Lasota beaming a = 10, 20, 50, 100:")
for a in [10.0, 20.0, 50.0, 100.0]:
    print(f"  a={a:5.1f}: PF_refl<={pf_refl_upper_exact(a):5.2%} | PF_sin(pk=2)<={pf_sin_tot_upper(a,2):5.2%}, "
          f"(pk=4)<={pf_sin_tot_upper(a,4):5.2%} | PF_pp(pk=2)<={pf_pp_tot_upper(a,2):5.2%}, (pk=4)<={pf_pp_tot_upper(a,4):5.2%} | "
          f"PF_vent(pk=2)<={pf_misalign_vent_upper(a,2):5.2%} | PF_mis_comb(pk=2)<={pf_misalign_comb_upper(a,2):5.2%}, "
          f"(pk=4)<={pf_misalign_comb_upper(a,4):5.2%}")
assert pf_refl_upper_exact(20.0) < 0.024
assert pf_refl_upper_exact(100.0) < 0.0022
assert pf_misalign_comb_upper(100.0, 4.0) < 0.043

print("\n5B. Quantitative bounds on all 6 confirmed extragalactic PULXs:")
pulxs = [
    ("M82 X-2",             1.0e40, 0.20,  20.0),
    ("NGC 5907 ULX-1 (lo)", 1.0e41, 0.10, 100.0),
    ("NGC 5907 ULX-1 (hi)", 1.0e41, 0.20, 100.0),
    ("NGC 7793 P13 (lo)",   1.0e40, 0.20,  20.0),
    ("NGC 7793 P13 (hi)",   1.0e40, 0.25,  20.0),
    ("NGC 300 ULX-1 (lo)",  4.7e39, 0.50,  20.0),
    ("NGC 300 ULX-1 (hi)",  4.7e39, 0.80,  20.0),
    ("M51 ULX-7 (lo)",      7.0e39, 0.12,  15.0),
    ("M51 ULX-7 (hi)",      7.0e39, 0.20,  15.0),
    ("NGC 1313 X-2",        6.0e39, 0.05,  15.0),
]
for name, Lx, pf, a_kl in pulxs:
    a_r  = invert_a(pf, pf_refl_upper_exact)
    a_s2 = invert_a(pf, lambda a: pf_sin_tot_upper(a, 2.0))
    a_s4 = invert_a(pf, lambda a: pf_sin_tot_upper(a, 4.0))
    a_v2 = invert_a(pf, lambda a: pf_misalign_vent_upper(a, 2.0))
    a_mc4 = invert_a(pf, lambda a: pf_misalign_comb_upper(a, 4.0))
    L_int_min = Lx / a_s4
    B_min = 1e12 * ((L_int_min / 3.5e38)**(4.0 / 3.0)) if L_int_min > 3.5e38 else 0.0
    print(f"  {name:19s} (PF={pf:4.0%}, a_KL={a_kl:3.0f}): a_max[refl={a_r:5.2f}, sin2={a_s2:5.2f}, sin4={a_s4:5.2f}, "
          f"vent2={a_v2:5.2f}, mis_comb4={a_mc4:5.2f}] | L_int>={L_int_min:.2e}, B_min(M15)={B_min:.2e} G")

# Key assertions excluding King & Lasota beaming for M82 X-2, NGC 5907, NGC 7793 P13, NGC 300:
assert invert_a(0.20, lambda a: pf_sin_tot_upper(a, 4.0)) < 14.0  # < 20 for M82 X-2, NGC 7793 P13
assert invert_a(0.10, lambda a: pf_misalign_comb_upper(a, 4.0)) < 45.0  # << 100 for NGC 5907 ULX-1
assert invert_a(0.50, lambda a: pf_sin_tot_upper(a, 4.0)) < 6.5   # << 20 for NGC 300 ULX-1

print("\n5C. M82 X-2 orbital decay (Bachetti+2022) exact mass-transfer consistency:")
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

print("\n5D. Hard-band (>10 keV, kTe=0.3 keV) funnel-beamed luminosity ceilings by mass (mdot_0=100):")
L_Edd_1 = 1.48e38  # cosmic X=0.7
Nc_inf = N_compton_warm(10.0, np.inf, 0.3)
Nc_20  = N_compton_warm(10.0, 20.0, 0.3)
a_Th_20 = 1.0 + C_Th * (Nc_20**(1.0 / 3.0))
a_Th_inf = 1.0 + C_Th * (Nc_inf**(1.0 / 3.0))
a_1s_20 = 1.0 + C_1sc * (Nc_20**(2.0 / 3.0))
a_1s_inf = 1.0 + C_1sc * (Nc_inf**(2.0 / 3.0))
print(f"  Total hard-band caps (1 + a_refl): Thom(20->10)={a_Th_20:.2f}, Thom(inf->10)={a_Th_inf:.2f}, "
      f"1sc(20->10)={a_1s_20:.2f}, 1sc(inf->10)={a_1s_inf:.2f}")
for M in [1.4, 10.0, 20.0, 50.0, 100.0, 400.0, 1000.0]:
    L_int = L_Edd_1 * M * (1.0 + np.log(100.0))
    print(f"  M={M:6.1f} Msun: L_int={L_int:.2e} | L_Th(20->10)={L_int*a_Th_20:.2e}, L_Th(inf->10)={L_int*a_Th_inf:.2e} | "
          f"L_1sc(20->10)={L_int*a_1s_20:.2e}, L_1sc(inf->10)={L_int*a_1s_inf:.2e} | King(b=73/100^2)={L_int*(100**2/73):.2e}")

# Assert sBH hard-band ceilings lie far below HLX-1 (1e42 erg/s):
L_10_Th_inf = L_Edd_1 * 10.0 * (1.0 + np.log(100.0)) * a_Th_inf
L_20_1sc_inf = L_Edd_1 * 20.0 * (1.0 + np.log(100.0)) * a_1s_inf
assert L_10_Th_inf < 3.5e40
assert L_20_1sc_inf < 3.5e41

elapsed = time.time() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
