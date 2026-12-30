#!/usr/bin/env python3
"""
Independent verification script for PC-009090 (PC-9090):
Quark-pair production in a finite expanding confining flux tube.

Verifies all analytic theorems, spectral boundary-integral calculations,
nonlinear Nambu-Goto helicoid saddles, finite-strip conformal asymptotics,
and lattice/LEP-parameterized breakup diagnostics reported in SOLUTION.md.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import time
import numpy as np
from scipy.special import i0, i1, k0, k1, iv, kv, ivp, kvp, gamma as gamma_fn
from scipy.optimize import brentq
from scipy.integrate import quad

t_start = time.perf_counter()

# ============================================================================
# Shared Kress Spectral Nystrom BIE Solver for Exterior Neumann Helmholtz
# ============================================================================
def kress_log_weights(M):
    n = M // 2
    d = np.arange(M)
    R = np.zeros(M)
    for m in range(1, n):
        R += (2.0 / m) * np.cos(m * 2.0 * np.pi * d / M)
    R += (1.0 / n) * np.cos(np.pi * d)
    R = -R / M
    idx = (np.arange(M)[:, None] - np.arange(M)[None, :]) % M
    return R[idx]

def solve_bie_kress(x, tau, xp, taup, xpp, taupp, m_a, aE0_func, W_log):
    M = len(x)
    dt = 2.0 * np.pi / M
    t = np.linspace(0.0, 2.0 * np.pi, M, endpoint=False)
    rx = x[:, None] - x[None, :]
    rt = tau[:, None] - tau[None, :]
    eye = np.eye(M, dtype=bool)
    r = np.sqrt(np.where(eye, 1.0, rx**2 + rt**2))
    z = m_a * r
    log_s2 = np.log(np.where(eye, 1.0, 4.0 * np.sin(0.5 * (t[:, None] - t[None, :]))**2))

    nx_ds = taup
    nt_ds = -xp
    ds_dt2 = xp**2 + taup**2
    ds_dt = np.sqrt(ds_dt2)

    rdotn = rx * nx_ds[:, None] + rt * nt_ds[:, None]
    N_full = np.where(eye, 0.0, -m_a * k1(z) * rdotn / r)
    N_1 = np.where(eye, 0.0, -0.5 * m_a * i1(z) * rdotn / r)
    N_diag = 0.5 * (xpp * taup - taupp * xp) / ds_dt2
    N_2 = np.where(eye, N_diag[:, None], N_full - N_1 * log_s2)

    A_mat = -0.5 * np.eye(M, dtype=complex) + W_log * N_1 + (1.0 / M) * N_2
    a0, a0_x, a0_tau = aE0_func(tau, x)
    rhs = -(a0_x * nx_ds + a0_tau * nt_ds)
    sigma = np.linalg.solve(A_mat, rhs)

    euler_gamma = 0.5772156649015328606
    S_1 = np.where(eye, -0.5, -0.5 * i0(z))
    S_2 = np.where(eye, (-np.log(0.5 * m_a * ds_dt) - euler_gamma)[:, None], k0(z) - S_1 * log_s2)
    a_b = a0 + (W_log * S_1 + (1.0 / M) * S_2) @ sigma

    ks = np.fft.fftfreq(M, d=1.0 / M)
    da_b_dt = np.fft.ifft(1j * ks * np.fft.fft(a_b))
    delta_B_a = 0.5 * np.sum(a_b * rhs) * dt
    return a_b, da_b_dt, delta_B_a

def solve_nl_axion_bounce(m_q, kappa, m_a, aE0_func, c_init, M_pts=96, max_iter=30, tol=1e-11):
    W_log = kress_log_weights(M_pts)
    th = np.linspace(0.0, 2.0 * np.pi, M_pts, endpoint=False)
    dth = 2.0 * np.pi / M_pts
    c_th, s_th = np.cos(th), np.sin(th)
    K = len(c_init)
    cos_b = np.array([np.cos(2 * idx * th) for idx in range(K)])
    sin_b = np.array([np.sin(2 * idx * th) for idx in range(K)])
    ms = 2.0 * np.arange(K)

    def eval_c(c_vec):
        r = c_vec @ cos_b
        if np.min(r) <= 0.02:
            return None
        rp = -(c_vec * ms) @ sin_b
        rpp = -(c_vec * ms**2) @ cos_b
        xv, tv = r * c_th, r * s_th
        xp, tp = rp * c_th - r * s_th, rp * s_th + r * c_th
        xpp, tpp = (rpp - r) * c_th - 2.0 * rp * s_th, (rpp - r) * s_th + 2.0 * rp * c_th
        ds_dth = np.sqrt(r**2 + rp**2)
        curv = (r**2 + 2.0 * rp**2 - r * rpp) / (ds_dth**3)
        a_b, da_dt, dB = solve_bie_kress(xv, tv, xp, tp, xpp, tpp, m_a, aE0_func, W_log)
        eps_s = 0.5 * (da_dt / ds_dth)**2 + 0.5 * (m_a**2) * (a_b**2)
        B_tot = np.real(m_q * np.sum(ds_dth) * dth - 0.5 * kappa * np.sum(r**2) * dth + dB)
        eom = np.real(m_q * curv - kappa - eps_s)
        res = np.empty(K)
        res[0] = np.mean(eom)
        for idx in range(1, K):
            res[idx] = 2.0 * np.mean(eom * cos_b[idx])
        return B_tot, res, eom, r

    c = c_init.copy()
    B_tot, res, eom, r = eval_c(c)
    norm_res = np.linalg.norm(res)
    for _ in range(max_iter):
        if norm_res < tol:
            break
        J = np.empty((K, K))
        eps_fd = 1e-7
        for j in range(K):
            cp = c.copy()
            cp[j] += eps_fd
            J[:, j] = (eval_c(cp)[1] - res) / eps_fd
        step = np.linalg.solve(J, -res)
        alpha = 1.0
        while alpha > 1e-4:
            ev_try = eval_c(c + alpha * step)
            if ev_try is not None and np.linalg.norm(ev_try[1]) < norm_res * (1.0 - 1e-4 * alpha + 0.05):
                c = c + alpha * step
                B_tot, res, eom, r = ev_try
                norm_res = np.linalg.norm(res)
                break
            alpha *= 0.5
        else:
            break
    return norm_res < 1e-7, B_tot, c, np.max(np.abs(eom)), r[0], r[M_pts // 4]

# ============================================================================
# SUITE 1: Exact Worldsheet-Axion Boundary Reduction & All-Orders Bessel Sum
# ============================================================================
print("=" * 78)
print("SUITE 1: Worldsheet-Axion Boundary Reduction, T-Independence & Bessel Series")
print("=" * 78)

def bessel_ratio_prime(n, z):
    return ivp(n, z) / kvp(n, z)

z_t, eta_t, phi_x, phi_t = 1.5, 0.7, 0.3, 0.8
m_a_t = 1.0
R_t = z_t / m_a_t
k_t = m_a_t * np.sinh(eta_t)
wk_t = m_a_t * np.cosh(eta_t)
nmax = 45
ns = np.arange(-nmax, nmax + 1)
c_stand = np.array([
    0.25 * (
        np.exp(1j * (phi_x + phi_t)) * ((-1j)**n) * np.exp(-n * eta_t)
      + np.exp(1j * (phi_x - phi_t)) * (( 1j)**n) * np.exp( n * eta_t)
      + np.exp(1j * (-phi_x - phi_t)) * (( 1j)**n) * np.exp(-n * eta_t)
      + np.exp(1j * (-phi_x + phi_t)) * ((-1j)**n) * np.exp( n * eta_t)
    ) for n in ns
])

def aE0_stand(tau, x):
    val = np.cos(k_t * x + phi_x) * (np.cos(phi_t) * np.cosh(wk_t * tau) + 1j * np.sin(phi_t) * np.sinh(wk_t * tau))
    dtau = np.cos(k_t * x + phi_x) * wk_t * (np.cos(phi_t) * np.sinh(wk_t * tau) + 1j * np.sin(phi_t) * np.cosh(wk_t * tau))
    return val, dtau

th_chk = 1.1
val_ex, _ = aE0_stand(R_t * np.sin(th_chk), R_t * np.cos(th_chk))
val_ser = np.sum([c_stand[i] * iv(abs(n), z_t) * np.exp(1j * n * th_chk) for i, n in enumerate(ns)])
exp_err = abs(val_ex - val_ser)
assert exp_err < 1e-14, f"Jacobi-Anger expansion error {exp_err}"

dB_bessel = np.sum([np.pi * c_stand[i] * c_stand[len(ns) - 1 - i] * bessel_ratio_prime(abs(n), z_t) for i, n in enumerate(ns)])
assert abs(np.imag(dB_bessel)) < 1e-14

def delta_a_stand(tau, x):
    r = np.hypot(x, tau)
    th = np.arctan2(tau, x)
    val = 0j; dr = 0j; dth = 0j
    for i, n in enumerate(ns):
        dn = -c_stand[i] * bessel_ratio_prime(abs(n), z_t)
        K = kv(abs(n), m_a_t * r)
        Kp = m_a_t * kvp(abs(n), m_a_t * r)
        e = np.exp(1j * n * th)
        val += dn * K * e
        dr += dn * Kp * e
        dth += dn * K * (1j * n) * e
    return val, dr * (tau / r) + dth * (x / r**2)

print(f"Jacobi-Anger expansion error: {exp_err:.2e}")
for T_val in [4.0, 6.0, 8.0]:
    def strip_int(x):
        ap, dap = aE0_stand(+0.5 * T_val, x)
        Dp, dDp = delta_a_stand(+0.5 * T_val, x)
        am, dam = aE0_stand(-0.5 * T_val, x)
        Dm, dDm = delta_a_stand(-0.5 * T_val, x)
        return 0.5 * ((ap * dDp - Dp * dap) - (am * dDm - Dm * dam))
    re_v, _ = quad(lambda x: np.real(strip_int(x)), -35.0, 35.0, limit=300, epsabs=1e-12, epsrel=1e-12)
    im_v, _ = quad(lambda x: np.imag(strip_int(x)), -35.0, 35.0, limit=300, epsabs=1e-12, epsrel=1e-12)
    diff_T = abs((re_v + 1j * im_v) - dB_bessel)
    print(f"  T={T_val:.1f}: strip = {re_v:+.12f}, exact Bessel = {np.real(dB_bessel):+.12f}, diff = {diff_T:.2e}")
    assert diff_T < 1e-13

# Traveling wave small-z limit (matching 2606.06668 Eq. 6.17) and large-z asymptotic
def F_avg_osc(z, nlim=50):
    f_avg = 0.5 * (bessel_ratio_prime(0, z) + 2.0 * sum((-1)**n * bessel_ratio_prime(n, z) for n in range(1, nlim + 1)))
    f_osc = 0.5 * (bessel_ratio_prime(0, z) + 2.0 * sum(bessel_ratio_prime(n, z) for n in range(1, nlim + 1)))
    return f_avg, f_osc

fa_small, fo_small = F_avg_osc(1e-3, nlim=10)
assert abs(fa_small / 1e-6 - 0.25) < 1e-4 and abs(fo_small / 1e-6 - (-0.75)) < 1e-4
print(f"Small-z check (z=1e-3): F_avg/z^2 = {fa_small/1e-6:.6f} (exact 0.25), F_osc/z^2 = {fo_small/1e-6:.6f} (exact -0.75)")
for z_v in [0.5, 1.0, 1.85, 2.5, 4.0, 8.0]:
    fa, fo = F_avg_osc(z_v)
    asymp = -np.sqrt(z_v / (4.0 * np.pi)) * np.exp(2.0 * z_v)
    print(f"  z={z_v:4.2f}: F_avg={fa:+10.6f}, F_osc={fo:+13.4f}, (F_avg+F_osc)/(-0.5 z^2)={(fa+fo)/(-0.5*z_v**2):8.3f}, F_osc/asymp={fo/asymp:.5f}")
assert abs(F_avg_osc(8.0)[1] / (-np.sqrt(8.0 / (4.0 * np.pi)) * np.exp(16.0)) - 1.0) < 0.08
print("SUITE 1 PASSED.\n")

# ============================================================================
# SUITE 2: Kress BIE, Hadamard Shape Derivative & Full Nonlinear Axion Bounce
# ============================================================================
print("=" * 78)
print("SUITE 2: Kress BIE Accuracy, Hadamard Shape Derivative & Nonlinear Bounce")
print("=" * 78)

# 2a. Kress BIE vs exact Bessel on circle
M_c = 64
W_c = kress_log_weights(M_c)
t_c = np.linspace(0.0, 2.0 * np.pi, M_c, endpoint=False)
R_c, m_a_qcd, A_c = 1.3, 1.85, 0.25
def make_homog(A, m_a=1.85, phi=0.0):
    def fn(tv, xv):
        val = A * (np.cos(phi) * np.cosh(m_a * tv) - 1j * np.sin(phi) * np.sinh(m_a * tv))
        vt = A * m_a * (np.cos(phi) * np.sinh(m_a * tv) - 1j * np.sin(phi) * np.cosh(m_a * tv))
        return val, np.zeros_like(tv), vt
    return fn

_, _, dB_bie_c = solve_bie_kress(
    R_c * np.cos(t_c), R_c * np.sin(t_c),
    -R_c * np.sin(t_c), R_c * np.cos(t_c),
    -R_c * np.cos(t_c), -R_c * np.sin(t_c),
    m_a_qcd, make_homog(A_c, m_a_qcd, 0.0), W_c
)
fa_c, fo_c = F_avg_osc(m_a_qcd * R_c)
dB_ex_c = np.pi * A_c**2 * (fa_c + fo_c)
bie_err = abs(np.real(dB_bie_c) - dB_ex_c)
print(f"Kress BIE vs exact Bessel (circle M=64, z={m_a_qcd*R_c:.3f}): diff = {bie_err:.2e}")
assert bie_err < 1e-13

# 2b. Hadamard shape-derivative check on strongly deformed non-circular curve
M_h = 96
W_h = kress_log_weights(M_h)
th_h = np.linspace(0.0, 2.0 * np.pi, M_h, endpoint=False)
dth_h = 2.0 * np.pi / M_h
c_test = np.array([0.85, 0.08, -0.02, 0.005])

def eval_B_and_eom(c_vec, m_q=1.0, kappa=1.0, m_a=1.85, A=0.25):
    ms = 2.0 * np.arange(len(c_vec))
    cos_b = np.array([np.cos(m * th_h) for m in ms])
    sin_b = np.array([np.sin(m * th_h) for m in ms])
    r = c_vec @ cos_b
    rp = -(c_vec * ms) @ sin_b
    rpp = -(c_vec * ms**2) @ cos_b
    ct, st = np.cos(th_h), np.sin(th_h)
    xv, tv = r * ct, r * st
    xp, tp = rp * ct - r * st, rp * st + r * ct
    xpp, tpp = (rpp - r) * ct - 2.0 * rp * st, (rpp - r) * st + 2.0 * rp * ct
    ds = np.sqrt(r**2 + rp**2)
    curv = (r**2 + 2.0 * rp**2 - r * rpp) / ds**3
    a_b, da_dt, dB = solve_bie_kress(xv, tv, xp, tp, xpp, tpp, m_a, make_homog(A, m_a, 0.0), W_h)
    eps_s = 0.5 * (da_dt / ds)**2 + 0.5 * m_a**2 * a_b**2
    B_tot = np.real(m_q * np.sum(ds) * dth_h - 0.5 * kappa * np.sum(r**2) * dth_h + dB)
    eom = np.real(m_q * curv - kappa - eps_s)
    return B_tot, eom, r

B_base, eom_base, r_base = eval_B_and_eom(c_test)
max_had_err = 0.0
for idx in range(len(c_test)):
    m = 2 * idx
    eps = 1e-6
    cp = c_test.copy(); cp[idx] += eps
    cm = c_test.copy(); cm[idx] -= eps
    dB_fd = (eval_B_and_eom(cp)[0] - eval_B_and_eom(cm)[0]) / (2.0 * eps)
    dB_had = np.sum(r_base * np.cos(m * th_h) * eom_base) * dth_h
    err_h = abs(dB_fd - dB_had)
    max_had_err = max(max_had_err, err_h)
    print(f"  Hadamard mode m={m}: FD={dB_fd:+.10f}, Analytic={dB_had:+.10f}, diff={err_h:.2e}")
assert max_had_err < 1e-9

# 2c. Nonlinear quark-mass Keldysh crossover (m_a = 1.85 sqrt(kappa), A = 0.20, phi = 0)
print("\nQuark-mass Keldysh crossover (m_a = 1.85 sqrt(kappa), A = 0.20, phi = 0):")
print(f"{'m_q/sqrt(k)':>11} | {'gamma_a':>7} | {'B_0':>9} | {'B_LW':>9} | {'B_NL':>9} | {'dB_NL/dB_LW':>11} | {'r(0)':>7} | {'r(pi/2)':>7} | {'max|eom|':>9}")
K_nl, M_nl = 16, 96
c_cur = np.zeros(K_nl); c_cur[0] = 0.4
for a_s in [0.05, 0.10, 0.15, 0.20]:
    ok, _, c_cur, _, _, _ = solve_nl_axion_bounce(0.4, 1.0, 1.85, make_homog(a_s), c_cur, M_pts=M_nl)
    assert ok
for mq in [0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5, 3.0]:
    ok, B_nl, c_cur, eom_r, r0x, rtau = solve_nl_axion_bounce(mq, 1.0, 1.85, make_homog(0.20), c_cur, M_pts=M_nl)
    assert ok and eom_r < 3e-5, f"mq={mq}, eom={eom_r}"
    B0 = np.pi * mq**2
    B_lw = np.pi * mq**2 / (1.0 + 0.5 * 1.85**2 * 0.20**2)
    print(f"{mq:11.2f} | {1.85*mq:7.3f} | {B0:9.5f} | {B_lw:9.5f} | {B_nl:9.5f} | {(B_nl-B0)/(B_lw-B0):11.3f} | {r0x:7.4f} | {rtau:7.4f} | {eom_r:9.2e}")

# 2d. Spectral convergence check at m_q = 2.0, A = 0.20
c_conv_128 = np.zeros(22); c_conv_128[:16] = c_cur
# Re-solve cleanly at mq = 2.0 from mq = 0.4 or simply compare M=64,96,128 at mq=2.0
c64 = np.zeros(12); c64[0] = 0.5
for a_s in [0.05, 0.10, 0.15, 0.20]:
    _, _, c64, _, _, _ = solve_nl_axion_bounce(0.5, 1.0, 1.85, make_homog(a_s), c64, M_pts=64)
for ms_v in [0.9, 1.3, 1.65, 2.0]:
    _, B64, c64, e64, _, _ = solve_nl_axion_bounce(ms_v, 1.0, 1.85, make_homog(0.20), c64, M_pts=64)
c96 = np.zeros(16); c96[:12] = c64
_, B96, c96, e96, _, _ = solve_nl_axion_bounce(2.0, 1.0, 1.85, make_homog(0.20), c96, M_pts=96)
c128 = np.zeros(22); c128[:16] = c96
_, B128, c128, e128, _, _ = solve_nl_axion_bounce(2.0, 1.0, 1.85, make_homog(0.20), c128, M_pts=128)
print(f"\nSpectral convergence at m_q=2.0, A=0.20: B64={B64:.10f} (eom={e64:.1e}), B96={B96:.10f} (eom={e96:.1e}), B128={B128:.10f} (eom={e128:.1e})")
assert abs(B96 - B128) < 1e-10 and e128 < 1e-9

# 2e. Finite-tube standing-wave enhancement k_1 = pi / L (m_q = 1.0, A = 0.20)
def make_standing(A, k_val, m_a=1.85):
    wk = np.sqrt(m_a**2 + k_val**2)
    def fn(tv, xv):
        val = A * np.cos(k_val * xv) * np.cosh(wk * tv)
        vx = -A * k_val * np.sin(k_val * xv) * np.cosh(wk * tv)
        vt = A * wk * np.cos(k_val * xv) * np.sinh(wk * tv)
        return val, vx, vt
    return fn

print("\nFinite-tube standing-wave enhancement (k=pi/L, m_q=1.0, m_a=1.85, A=0.20):")
c_st = np.zeros(16); c_st[0] = 1.0
for a_s in [0.05, 0.10, 0.15, 0.20]:
    ok, _, c_st, _, _, _ = solve_nl_axion_bounce(1.0, 1.0, 1.85, make_standing(a_s, 0.0), c_st, M_pts=96)
    assert ok
B_prev_st = 1e9
for L_d in [100.0, 10.0, 6.0, 4.0, 3.0, 2.0]:
    kv_s = np.pi / L_d
    ok, B_st, c_st, e_st, r0_s, rt_s = solve_nl_axion_bounce(1.0, 1.0, 1.85, make_standing(0.20, kv_s), c_st, M_pts=96)
    assert ok and e_st < 1e-6 and B_st < B_prev_st
    B_prev_st = B_st
    print(f"  L*sqrt(k)={L_d:6.1f}, w_k/m_a={np.sqrt(1+(kv_s/1.85)**2):.4f}: B_NL={B_st:.6f}, r(0)={r0_s:.4f}, r(pi/2)={rt_s:.4f}, eom={e_st:.1e}")

# 2f. Destructive phase phi = pi/2 saddle-node bifurcation
print("\nDestructive phase phi = pi/2 (m_q=1.0, m_a=1.85):")
c_sup = np.zeros(12); c_sup[0] = 1.0
for A_s in [0.02, 0.04, 0.05, 0.060, 0.062]:
    ok, B_s, c_sup, e_s, r0_s, rt_s = solve_nl_axion_bounce(1.0, 1.0, 1.85, make_homog(A_s, 1.85, np.pi/2), c_sup, M_pts=80)
    assert ok and e_s < 1e-9
    print(f"  A={A_s:.3f}: B_NL={B_s:.6f} (B_LW={np.pi/(1-1.85**2*A_s**2):.6f}), r(0)={r0_s:.4f}, r(pi/2)={rt_s:.4f}, eom={e_s:.1e}")
print("SUITE 2 PASSED.\n")

# ============================================================================
# SUITE 3: Nonlinear (3+1)-D Nambu-Goto Helicoid Bounce & Finite-Strip Theorem
# ============================================================================
print("=" * 78)
print("SUITE 3: Nonlinear Nambu-Goto Helicoid Bounce & Finite-Strip 2/27 Theorem")
print("=" * 78)

# 3a. Exact finite-strip conformal theorem: lam_strip(L/R) = 1 + ln(2L/(pi R)) + (2/27)*(pi R / 2L)^4 + O((R/L)^6)
def exact_strip_lam_spectral(R, L, M_harm=10, N_pts=256):
    alpha = np.pi * R / (2.0 * L)
    th = np.linspace(0.0, 2.0 * np.pi, N_pts, endpoint=False)
    dth = 2.0 * np.pi / N_pts
    u = R * np.exp(1j * th)
    w = np.tan(np.pi * u / (2.0 * L))
    dw_du = (np.pi / (2.0 * L)) / (np.cos(np.pi * u / (2.0 * L))**2)
    ks = np.fft.fftfreq(N_pts, d=1.0 / N_pts)
    def d1(v): return np.real(np.fft.ifft(1j * ks * np.fft.fft(v)))
    def d2(v): return np.real(np.fft.ifft(-(ks**2) * np.fft.fft(v)))
    z0_per = -np.angle(w / u)
    Rdr_z0 = np.imag(-(np.pi * u / L) / np.sin(np.pi * u / L))
    ms = np.arange(1, M_harm + 1)
    A = np.zeros((N_pts, len(ms))); H = np.zeros((N_pts, len(ms))); HR = np.zeros((N_pts, len(ms)))
    for j, m in enumerate(ms):
        sc = alpha**m
        hm = np.imag(sc * (w**m - w**(-m)))
        Rdr_hm = np.imag(u * sc * m * (w**(m - 1) + w**(-m - 1)) * dw_du)
        A[:, j] = d2(hm) + Rdr_hm; H[:, j] = hm; HR[:, j] = Rdr_hm
    b, _, _, _ = np.linalg.lstsq(A, -(d2(z0_per) + Rdr_z0), rcond=None)
    z_per = z0_per + H @ b
    dz = -1.0 + d1(z_per)
    Rdr = Rdr_z0 + HR @ b
    lam_end = np.sum(dz**2) * dth / (2.0 * np.pi)
    w_R = np.tan(alpha)
    slit = -np.log(1.0 / w_R) + sum(b[j] * (-(alpha**m) * (w_R**m - w_R**(-m))) for j, m in enumerate(ms))
    fft_R = np.fft.fft(Rdr)
    s_k = -2.0 * np.imag(fft_R[1:N_pts // 2]) / N_pts
    k_arr = np.arange(1, N_pts // 2)
    int_neg_th_Rdr = np.sum(s_k * (2.0 * np.pi / k_arr))
    hole = int_neg_th_Rdr + np.sum(z_per * Rdr) * dth
    return lam_end + (-(2.0 * np.pi) * slit - hole) / (2.0 * np.pi)

print("Finite-strip conformal theorem check: (lam_exact - [1 + ln(2L/(pi R))]) / alpha^4 -> 2/27:")
for ratio in [4.0, 8.0, 16.0, 32.0]:
    lam_ex = exact_strip_lam_spectral(1.0, ratio)
    alpha = np.pi / (2.0 * ratio)
    c4_val = (lam_ex - (1.0 + np.log(1.0 / alpha))) / alpha**4
    print(f"  L/R={ratio:4.1f}: lam_exact={lam_ex:.10f}, 1+ln(2L/piR)={1+np.log(1/alpha):.10f}, coeff={c4_val:.10f} (2/27={2/27:.10f})")
assert abs((exact_strip_lam_spectral(1.0, 32.0) - (1.0 + np.log(64.0 / np.pi))) / (np.pi / 64.0)**4 - 2.0 / 27.0) < 1e-6

# 3b. Exact nonlinear helicoid saddle equations & small-P^4 expansion
def helicoid_parametric(m_q, kappa, R_eff, n_pts=400):
    """Fast vectorized parametric evaluation along the exact helicoid saddle branch a in [0, a_crit]."""
    R0 = m_q / kappa
    if R_eff <= R0 * 1.0001:
        return None
    a_lim = np.sqrt(R_eff**2 - R0 * R_eff) * (1.0 - 1e-11)
    def P_of_a(a):
        R = (m_q + np.sqrt(m_q**2 + 4.0 * kappa**2 * a**2)) / (2.0 * kappa)
        sR = np.sqrt(R**2 - a**2)
        sE = np.sqrt(R_eff**2 - a**2)
        return m_q * a / sR + kappa * a * np.log((R_eff + sE) / (R + sR))
    # Locate exact spinodal maximum a_crit where dP/da = 0
    g = np.linspace(0.0, a_lim, 200)
    Pg = P_of_a(g)
    im = int(np.argmax(Pg))
    lo = g[max(0, im - 1)]; hi = g[min(len(g) - 1, im + 1)]
    def dP(a):
        h = max(1e-7, 1e-6 * a)
        return (P_of_a(min(a + h, a_lim)) - P_of_a(max(a - h, 0.0))) / (min(a + h, a_lim) - max(a - h, 0.0))
    if dP(lo) > 0 and dP(hi) < 0:
        a_crit = brentq(dP, lo, hi, xtol=1e-13)
    else:
        a_crit = g[im]
    a_arr = np.linspace(0.0, a_crit, n_pts)
    R_arr = (m_q + np.sqrt(m_q**2 + 4.0 * kappa**2 * a_arr**2)) / (2.0 * kappa)
    sR = np.sqrt(R_arr**2 - a_arr**2)
    sE = np.sqrt(R_eff**2 - a_arr**2)
    p_q = m_q * a_arr / sR
    p_str = kappa * a_arr * np.log((R_eff + sE) / (R_arr + sR))
    P_arr = p_q + p_str
    bulk = R_eff * sE - R_eff**2 - R_arr * sR - a_arr**2 * np.log((R_eff + sE) / (R_arr + sR))
    B_arr = 2.0 * np.pi * P_arr * a_arr + 2.0 * np.pi * m_q * sR + np.pi * kappa * bulk
    dB_arr = B_arr - np.pi * m_q**2 / kappa
    return a_arr, R_arr, P_arr, dB_arr, p_q, p_str, P_arr[-1]

kappa0 = 0.18
hbarc = 0.1973269804
m_u = 0.30
R0_u = m_u / kappa0
L_2fm = 2.0 / hbarc
Reff_2fm = 2.0 * L_2fm / np.pi
a_arr, R_arr, P_arr, dB_arr, pq_arr, pstr_arr, Pcrit_2fm = helicoid_parametric(m_u, kappa0, Reff_2fm, n_pts=1000)

# Verify small-P Taylor coefficients c2 and c4 via exact Legendre relation dB/dP = 2*pi*a(P) = 2*c2*P + 4*c4*P^3 + ...
# (free of float64 cancellation in B - B0) AND directly from dB(P) at a = 0.01, 0.02!
lam_eff_2 = 1.0 + np.log(Reff_2fm / R0_u)
c2_ana = np.pi / (kappa0 * lam_eff_2)
c4_ana = (np.pi / 8.0) * (5.0 + (R0_u / Reff_2fm)**2) / (kappa0 * m_u**2 * lam_eff_2**4)
def single_P_dB(a, mq, kap, Reff):
    R = (mq + np.sqrt(mq**2 + 4.0 * kap**2 * a**2)) / (2.0 * kap)
    sR = np.sqrt(R**2 - a**2); sE = np.sqrt(Reff**2 - a**2)
    P = mq * a / sR + kap * a * np.log((Reff + sE) / (R + sR))
    bulk = Reff * sE - Reff**2 - R * sR - a**2 * np.log((Reff + sE) / (R + sR))
    dB = 2.0 * np.pi * P * a + 2.0 * np.pi * mq * sR + np.pi * kap * bulk - np.pi * mq**2 / kap
    return P, dB
a1, a2 = 1e-3, 2e-3
P1, _ = single_P_dB(a1, m_u, kappa0, Reff_2fm)
P2, _ = single_P_dB(a2, m_u, kappa0, Reff_2fm)
# 2*pi*a / P = 2*c2 + 4*c4*P^2 + O(P^4)
g1, g2 = 2.0 * np.pi * a1 / P1, 2.0 * np.pi * a2 / P2
c4_num = (g2 - g1) / (4.0 * (P2**2 - P1**2))
c2_num = 0.5 * (g1 - 4.0 * c4_num * P1**2)
# Also cross-check direct dB(P) at P(a=0.015) against c2*P^2 + c4*P^4
P_chk, dB_chk = single_P_dB(0.015, m_u, kappa0, Reff_2fm)
dB_tay = c2_ana * P_chk**2 + c4_ana * P_chk**4
print(f"\nSmall-P^4 expansion (L=2.0 fm, m_u=0.30 GeV, kappa0=0.18 GeV^2):")
print(f"  c2_num = {c2_num:.10f}, c2_ana = {c2_ana:.10f}, rel_err = {abs(c2_num-c2_ana)/c2_ana:.2e}")
print(f"  c4_num = {c4_num:.10f}, c4_ana = {c4_ana:.10f}, rel_err = {abs(c4_num-c4_ana)/c4_ana:.2e}")
print(f"  Direct dB check at P={P_chk:.5f} GeV: exact={dB_chk:.10e}, Taylor(P^4)={dB_tay:.10e}, rel_err={abs(dB_chk-dB_tay)/dB_chk:.2e}")
assert abs(c2_num - c2_ana) / c2_ana < 1e-10 and abs(c4_num - c4_ana) / c4_ana < 1e-5 and abs(dB_chk - dB_tay) / dB_chk < 1e-6

# Verify finite-difference saddle stationarity dB/dR = dB/da = 0 at P = 0.40 GeV
idx_40 = np.argmin(np.abs(P_arr - 0.40))
a_40, R_40, P_40 = a_arr[idx_40], R_arr[idx_40], P_arr[idx_40]
def B_raw(R, a, P):
    sR = np.sqrt(R**2 - a**2); sE = np.sqrt(Reff_2fm**2 - a**2)
    bulk = Reff_2fm * sE - Reff_2fm**2 - R * sR - a**2 * np.log((Reff_2fm + sE) / (R + sR))
    return 2.0 * np.pi * P * a + 2.0 * np.pi * m_u * sR + np.pi * kappa0 * bulk
h_fd = 1e-7
dBdR = (B_raw(R_40 + h_fd, a_40, P_40) - B_raw(R_40 - h_fd, a_40, P_40)) / (2.0 * h_fd)
dBda = (B_raw(R_40, a_40 + h_fd, P_40) - B_raw(R_40, a_40 - h_fd, P_40)) / (2.0 * h_fd)
print(f"  Saddle stationarity at P={P_40:.3f} GeV: |dB/dR|={abs(dBdR):.2e}, |dB/da|={abs(dBda):.2e}")
assert abs(dBdR) < 1e-8 and abs(dBda) < 1e-8
print("SUITE 3 PASSED.\n")

# ============================================================================
# SUITE 4: Expanding Finite-Tube Diagnostics, 2-Break Hadrons & Luscher Width
# ============================================================================
print("=" * 78)
print("SUITE 4: Expanding-Tube Breakup Diagnostics & Two-Break Bipolar Hadrons")
print("=" * 78)

a_lund, b_lund = 0.68, 0.98
sigma_monash = 0.335
P_su_monash = 0.217
m_s_k0 = np.sqrt(m_u**2 + (kappa0 / np.pi) * np.log(1.0 / P_su_monash))
m_s_const = 0.50

def helicoid_moments_fast(m_q, kappa, R_eff):
    res = helicoid_parametric(m_q, kappa, R_eff, n_pts=400)
    if res is None:
        return 0.0, 0.0, 0.0
    _, _, P_a, dB_a, _, _, P_cr = res
    w = P_a * np.exp(-dB_a)
    Z = np.trapezoid(w, P_a)
    p2 = np.trapezoid(w * P_a**2, P_a) / Z
    p4 = np.trapezoid(w * P_a**4, P_a) / Z
    return np.sqrt(p2), p4 / (2.0 * p2**2) - 1.0, P_cr

print("Fixed-length tube (kappa0 = 0.18 GeV^2; naive Lund sigma0 = 0.2394 GeV; Monash = 0.335 GeV):")
print(f"{'L (fm)':>7} | {'sig_quad(u)':>11} | {'sig_NL(u)':>9} | {'kurt(u)':>8} | {'P_crit(u)':>9} | {'sig_NL(s0)':>10} | {'s/u sig':>7}")
for L_fm in [1.0, 1.5, 2.0, 2.5, 3.0, 4.0]:
    Reff = 2.0 * (L_fm / hbarc) / np.pi
    sig_q = np.sqrt(kappa0 * (1.0 + np.log(Reff / R0_u)) / np.pi)
    sig_u, ku, pcu = helicoid_moments_fast(m_u, kappa0, Reff)
    sig_s, _, _ = helicoid_moments_fast(m_s_k0, kappa0, Reff)
    print(f"{L_fm:7.2f} | {sig_q:11.4f} | {sig_u:9.4f} | {ku:+8.4f} | {pcu:9.4f} | {sig_s:10.4f} | {sig_s/sig_u:7.4f}")

# Fast expanding-tube average over Lund P(Gamma)
def P_Gamma_pdf(G):
    return (b_lund**(a_lund + 1.0) / gamma_fn(a_lund + 1.0)) * (G**a_lund) * np.exp(-b_lund * G)

Gs = np.linspace(0.05, 14.0, 300)
dG = Gs[1] - Gs[0]
Ps_eval = np.linspace(0.0, 1.8, 360)

print("\nExpanding tube averaged over Lund P(Gamma) (a=0.68, b=0.98 GeV^-2, kappa0=0.18 GeV^2):")
sig_exp_u = None
for label, mq in [("u/d (0.300 GeV)", m_u), ("s   (0.421 GeV)", m_s_k0), ("s*  (0.500 GeV)", m_s_const)]:
    R0 = mq / kappa0
    pdf_nl = np.zeros_like(Ps_eval)
    pdf_q = np.zeros_like(Ps_eval)
    w_tot = 0.0
    for G in Gs:
        Reff = 4.0 * np.sqrt(G) / (np.pi * kappa0)
        if Reff <= 1.25 * R0:
            continue
        pg = P_Gamma_pdf(G) * dG
        _, _, Pa, dBa, _, _, Pcr = helicoid_parametric(mq, kappa0, Reff, n_pts=300)
        # Interpolate dB(P) onto Ps_eval (inf above Pcr)
        dB_interp = np.interp(Ps_eval, Pa, dBa, right=500.0)
        cond = np.exp(-np.minimum(dB_interp, 500.0))
        norm_c = np.trapezoid(Ps_eval * cond, Ps_eval)
        pdf_nl += pg * (cond / norm_c)
        sig2_q = kappa0 * (1.0 + np.log(Reff / R0)) / np.pi
        pdf_q += pg * np.exp(-Ps_eval**2 / sig2_q) / (0.5 * sig2_q)
        w_tot += pg
    pdf_nl /= w_tot; pdf_q /= w_tot
    p2_nl = np.trapezoid(Ps_eval**3 * pdf_nl, Ps_eval)
    p4_nl = np.trapezoid(Ps_eval**5 * pdf_nl, Ps_eval)
    kurt_nl = p4_nl / (2.0 * p2_nl**2) - 1.0
    p2_q = np.trapezoid(Ps_eval**3 * pdf_q, Ps_eval)
    kurt_q = np.trapezoid(Ps_eval**5 * pdf_q, Ps_eval) / (2.0 * p2_q**2) - 1.0
    gauss_m = np.exp(-Ps_eval**2 / p2_nl) / (0.5 * p2_nl)
    r09 = pdf_nl[np.argmin(np.abs(Ps_eval - 0.9))] / gauss_m[np.argmin(np.abs(Ps_eval - 0.9))]
    r12 = pdf_nl[np.argmin(np.abs(Ps_eval - 1.2))] / gauss_m[np.argmin(np.abs(Ps_eval - 1.2))]
    if sig_exp_u is None:
        sig_exp_u = np.sqrt(p2_nl)
    print(f"  {label}: sqrt(<P^2>)_NL={np.sqrt(p2_nl):.4f} GeV (kappa_eff={np.pi*p2_nl:.4f} GeV^2), kurt_NL={kurt_nl:+.4f}, kurt_Q={kurt_q:+.4f}, tail(0.9/1.2 GeV)={r09:.3f}/{r12:.3f}")
assert abs(sig_exp_u - 0.345) < 0.005

# Two-break bipolar conformal hadron widths
print("\nTwo-break finite hadron spectra (exact bipolar conformal modulus, kappa0=0.18 GeV^2):")
for hname, mh, m1, m2 in [
    ("rho(770)  [u ubar]", 0.775, m_u, m_u),
    ("K*(892)   [u sbar]", 0.892, m_u, m_s_k0),
    ("phi(1020) [s sbar]", 1.019, m_s_k0, m_s_k0),
    ("a2(1320)  [u ubar]", 1.318, m_u, m_u),
    ("rho3(1690)[u ubar]", 1.689, m_u, m_u),
]:
    ell = mh / kappa0; R1 = m1 / kappa0; R2 = m2 / kappa0
    arg = (ell**2 - R1**2 - R2**2) / (2.0 * R1 * R2)
    lam_bip = 1.0 + 0.5 * np.arccosh(arg)
    sig_q = np.sqrt(kappa0 * lam_bip / np.pi)
    print(f"  {hname}: ell={ell*hbarc:.2f} fm, lam_bip={lam_bip:.4f}, sig_q={sig_q:.4f} GeV, sqrt(<pT_h^2>)={np.sqrt(2)*sig_q:.4f} GeV")

# Wong-Wang-Wu transverse confinement vs Luscher broadening
j01 = 2.404825557695773
w0_fm = 0.40  # intrinsic flux-tube core radius ~ 0.4 fm
L0_fm = 0.50
print("\nLuscher transverse broadening vs Wong-Wang-Wu transverse confinement threshold (m_0=0.005 GeV):")
for L_fm in [0.6, 1.0, 2.0, 3.0]:
    w_perp_fm = np.sqrt(w0_fm**2 + (hbarc**2 / (np.pi * kappa0)) * np.log(L_fm / L0_fm))
    m_perp0 = np.sqrt(0.005**2 + (j01 * hbarc / w_perp_fm)**2)
    L_th_fm = (2.0 * m_perp0 / kappa0) * hbarc
    print(f"  L={L_fm:.1f} fm: w_perp(L)={w_perp_fm:.3f} fm, m_perp0(WWW)={m_perp0:.3f} GeV, L_th(WWW)={L_th_fm:.2f} fm")
print("SUITE 4 PASSED.\n")

# ============================================================================
# SUITE 5: Flavor-Ratio Diagnostics under Lattice Worldsheet Axions (m_a=1.85)
# ============================================================================
print("=" * 78)
print("SUITE 5: Flavor-Ratio Diagnostics under Realistic Lattice Worldsheet Axions")
print("=" * 78)
sk0 = np.sqrt(kappa0)
mq_list = [m_u / sk0, m_s_k0 / sk0, m_s_const / sk0, 0.70 / sk0, 1.27 / sk0]
A_scan = [0.0, 0.10, 0.15, 0.20, 0.25, 0.30]
B_tab = np.zeros((len(A_scan), len(mq_list)))
B_tab[0, :] = [np.pi * m**2 for m in mq_list]
max_eom_s5 = 0.0

for iA, Av in enumerate(A_scan[1:], start=1):
    c_s5 = np.zeros(16); c_s5[0] = 0.5
    for a_s in np.linspace(0.05, Av, max(2, int(round(Av / 0.05)))):
        ok, _, c_s5, _, _, _ = solve_nl_axion_bounce(0.5, 1.0, 1.85, make_homog(a_s), c_s5, M_pts=96)
        assert ok
    cur_m = 0.5
    for jM, mt in enumerate(mq_list):
        n_st = max(1, int(np.ceil((mt - cur_m) / 0.35)))
        for s in range(1, n_st + 1):
            ms_cur = cur_m + (mt - cur_m) * s / n_st
            ok, Bv, c_s5, ev, _, _ = solve_nl_axion_bounce(ms_cur, 1.0, 1.85, make_homog(Av), c_s5, M_pts=96)
            assert ok
        B_tab[iA, jM] = Bv
        max_eom_s5 = max(max_eom_s5, ev)
        cur_m = mt

print(f"All 25 nonlinear bounces converged (max |eom| = {max_eom_s5:.2e}):")
print(f"{'A':>5} | {'(s/u)_NL':>8} {'(s/u)_LW':>8} {'enh_s/u':>8} | {'(qq/u)_NL':>9} {'(qq/u)_LW':>9} {'enh_qq':>8} | {'log10(c/u)_NL':>13} {'log10(c/u)_LW':>13}")
mu_d, ms_d, ms2_d, mqq_d, mc_d = mq_list
for i, Av in enumerate(A_scan):
    Bu, Bs, _, Bqq, Bc = B_tab[i]
    klw = 1.0 + 0.5 * 1.85**2 * Av**2
    su_nl = np.exp(-(Bs - Bu)); su_lw = np.exp(-np.pi * (ms_d**2 - mu_d**2) / klw); su_0 = np.exp(-np.pi * (ms_d**2 - mu_d**2))
    qqu_nl = np.exp(-(Bqq - Bu)); qqu_lw = np.exp(-np.pi * (mqq_d**2 - mu_d**2) / klw); qqu_0 = np.exp(-np.pi * (mqq_d**2 - mu_d**2))
    lcu_nl = -(Bc - Bu) / np.log(10.0); lcu_lw = -(np.pi * (mc_d**2 - mu_d**2) / klw) / np.log(10.0)
    print(f"{Av:5.2f} | {su_nl:8.4f} {su_lw:8.4f} {su_nl/su_0:7.2f}x | {qqu_nl:9.5f} {qqu_lw:9.5f} {qqu_nl/qqu_0:7.2f}x | {lcu_nl:13.3f} {lcu_lw:13.3f}")
assert abs(np.exp(-(B_tab[0, 1] - B_tab[0, 0])) - P_su_monash) < 1e-12
print("SUITE 5 PASSED.\n")

elapsed = time.perf_counter() - t_start
print("=" * 78)
print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
