#!/usr/bin/env python3
"""
Independent verification script for PC-009090 (PC-9090):
Quark-pair production in a finite expanding confining flux tube.

Verifies all analytic theorems, spectral boundary-integral calculations,
exact two-break hadron-segment boundary-value problem (bipolar spectral and
independent Euclidean multipole solvers, large-separation asymptotics, and
exact contact-limit Riccati ODE), finite-strip 2/27 conformal theorem,
nonlinear Nambu-Goto helicoid saddles, and full m_u / kappa_0 sensitivity
diagnostics reported in SOLUTION.md.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

import time
import numpy as np
from scipy.special import i0, i1, k0, k1, iv, kv, ivp, kvp, gamma as gamma_fn
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad, solve_ivp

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
# Shared Two-Break Hadron-Segment BVP Solvers (Bipolar Spectral & Multipole)
# ============================================================================
def solve_two_break_bipolar(ell, R1, R2, N=100):
    """
    Exact minimization of the two-break quadratic Euclidean action:
        S_E^(2) = (kappa/2) int_Omega |grad z|^2 d^2x
                + (kappa/2) sum_{i=1,2} int_0^{2pi} (d_{theta_i} z)^2 dtheta_i
                = (kappa / (4*pi)) * Lambda_had(ell; R1, R2) * (Delta z)^2
    via spectral Fourier expansion in bipolar coordinates (block-tridiagonal system).
    Returns (Lambda_exact, Lambda_LB, Lambda_UB, Lambda_asymp).
    """
    assert ell > R1 + R2, "Breakup disks must be disjoint (ell > R1 + R2)"
    arg = (ell**2 - R1**2 - R2**2) / (2.0 * R1 * R2)
    Sigma = np.arccosh(arg)
    c = np.sqrt((ell**2 - (R1 + R2)**2) * (ell**2 - (R1 - R2)**2)) / (2.0 * ell)
    s1 = np.arcsinh(c / R1)
    s2 = np.arcsinh(c / R2)
    assert abs((s1 + s2) - Sigma) < 1e-12

    coth1, csch1 = 1.0 / np.tanh(s1), 1.0 / np.sinh(s1)
    coth2, csch2 = 1.0 / np.tanh(s2), 1.0 / np.sinh(s2)

    M = np.zeros((2 * N, 2 * N))
    f = np.zeros(2 * N)
    f[0] = csch1
    f[N] = csch2

    ns = np.arange(1, N + 1, dtype=float)
    arg_nS = ns * Sigma
    # Overflow-safe coth(n*Sigma) and csch(n*Sigma)
    coth_nS = np.ones_like(arg_nS)
    csch_nS = np.zeros_like(arg_nS)
    mask = arg_nS < 35.0
    coth_nS[mask] = 1.0 / np.tanh(arg_nS[mask])
    csch_nS[mask] = 1.0 / np.sinh(arg_nS[mask])

    for i in range(N):
        n = ns[i]
        M[i, i] = coth_nS[i] / n + coth1
        M[N + i, N + i] = coth_nS[i] / n + coth2
        M[i, N + i] = -csch_nS[i] / n
        M[N + i, i] = -csch_nS[i] / n
        if i + 1 < N:
            M[i, i + 1] = -0.5 * csch1
            M[i + 1, i] = -0.5 * csch1
            M[N + i, N + i + 1] = -0.5 * csch2
            M[N + i + 1, N + i] = -0.5 * csch2

    v = np.linalg.solve(M, -f)
    Lam_UB = Sigma + coth1 + coth2
    Lam_exact = Lam_UB + 0.5 * np.dot(f, v)
    Lam_LB = 2.0 + Sigma
    Lam_asymp = 2.0 + np.log(ell**2 / (R1 * R2)) + (R1**4 + R2**4) / (6.0 * ell**4)
    return Lam_exact, Lam_LB, Lam_UB, Lam_asymp

def solve_two_break_multipole(ell, R1, R2, K=40, Npts=256):
    """
    Independent Euclidean-plane multipole/Laurent BVP solver directly enforcing
    (d_{theta_i}^2 + R_i d_{r_i}) z = Im(-R_i^2 e^{2i theta_i} H''(u)) = 0
    on both circles without using bipolar coordinates.
    Returns (Lambda_exact, max_EOM_residual).
    """
    th = np.linspace(0.0, 2.0 * np.pi, Npts, endpoint=False)
    dth = 2.0 * np.pi / Npts
    e_th = np.exp(1j * th)
    u1 = R1 * e_th
    u2 = ell + R2 * e_th

    sin_m = np.array([np.sin(m * th) for m in range(1, K + 1)])
    def proj_sin(vals):
        return (2.0 / Npts) * (sin_m @ vals)

    A = np.zeros((2 * K, 2 * K))
    rhs = np.zeros(2 * K)

    F0pp_1 = -(1.0 / (2.0 * np.pi)) * (-1.0 / u1**2 + 1.0 / (u1 - ell)**2)
    F0pp_2 = -(1.0 / (2.0 * np.pi)) * (-1.0 / u2**2 + 1.0 / (u2 - ell)**2)
    rhs[:K] = -proj_sin(np.imag(-(R1 * e_th)**2 * F0pp_1))
    rhs[K:] = -proj_sin(np.imag(-(R2 * e_th)**2 * F0pp_2))

    for j in range(K):
        k = j + 1
        G1pp_1 = k * (k + 1) * (R1**k) / (u1**(k + 2))
        G1pp_2 = k * (k + 1) * (R1**k) / (u2**(k + 2))
        A[:K, j] = proj_sin(np.imag(-(R1 * e_th)**2 * G1pp_1))
        A[K:, j] = proj_sin(np.imag(-(R2 * e_th)**2 * G1pp_2))

        G2pp_1 = k * (k + 1) * (R2**k) / ((u1 - ell)**(k + 2))
        G2pp_2 = k * (k + 1) * (R2**k) / ((u2 - ell)**(k + 2))
        A[:K, K + j] = proj_sin(np.imag(-(R1 * e_th)**2 * G2pp_1))
        A[K:, K + j] = proj_sin(np.imag(-(R2 * e_th)**2 * G2pp_2))

    sol = np.linalg.solve(A, rhs)
    a_k, b_k = sol[:K], sol[K:]

    def H_and_Hp(u):
        H_re = -(1.0 / (2.0 * np.pi)) * np.log(np.abs(u / (u - ell)))
        H_im = -(1.0 / (2.0 * np.pi)) * np.angle(u / (u - ell))
        Hp = -(1.0 / (2.0 * np.pi)) * (1.0 / u - 1.0 / (u - ell))
        H = H_re + 1j * H_im
        for j in range(K):
            k = j + 1
            H = H + a_k[j] * (R1 / u)**k + b_k[j] * (R2 / (u - ell))**k
            Hp = Hp - k * a_k[j] * (R1**k) / (u**(k + 1)) - k * b_k[j] * (R2**k) / ((u - ell)**(k + 1))
        return H, Hp

    H1, Hp1 = H_and_Hp(u1)
    H2, Hp2 = H_and_Hp(u2)
    dth_z1 = np.imag(1j * R1 * e_th * Hp1)
    dth_z2 = np.imag(1j * R2 * e_th * Hp2)
    Rdr_z1 = np.imag(R1 * e_th * Hp1)

    Hpp1 = F0pp_1.copy()
    Hpp2 = F0pp_2.copy()
    for j in range(K):
        k = j + 1
        Hpp1 += k * (k + 1) * (a_k[j] * R1**k / u1**(k + 2) + b_k[j] * R2**k / (u1 - ell)**(k + 2))
        Hpp2 += k * (k + 1) * (a_k[j] * R1**k / u2**(k + 2) + b_k[j] * R2**k / (u2 - ell)**(k + 2))
    res_max = max(
        float(np.max(np.abs(np.imag(-(R1 * e_th)**2 * Hpp1)))),
        float(np.max(np.abs(np.imag(-(R2 * e_th)**2 * Hpp2)))),
    )

    Lam_end = 2.0 * np.pi * (np.sum(dth_z1**2) * dth + np.sum(dth_z2**2) * dth)

    m_arr = np.arange(1, Npts // 2)
    z1_sm = np.imag(H1) - (0.5 - th / (2.0 * np.pi))
    z1_sm[0] = 0.0
    s_m1 = -2.0 * np.imag(np.fft.fft(Rdr_z1)[1:Npts // 2]) / Npts
    I_hole1 = np.sum(s_m1 / m_arr) + np.sum(z1_sm * Rdr_z1) * dth

    u2_psi = ell + R2 * np.exp(1j * (th + np.pi))
    H2p, Hp2p = H_and_Hp(u2_psi)
    z2_sm_p = np.imag(H2p) + (0.5 - th / (2.0 * np.pi))
    z2_sm_p[0] = 0.0
    Rdr_2p = np.imag(R2 * np.exp(1j * (th + np.pi)) * Hp2p)
    s_m2 = -2.0 * np.imag(np.fft.fft(Rdr_2p)[1:Npts // 2]) / Npts
    I_hole2 = -np.sum(s_m2 / m_arr) + np.sum(z2_sm_p * Rdr_2p) * dth

    H_right, _ = H_and_Hp(ell - R2 + 0j)
    H_left, _ = H_and_Hp(R1 + 0j)
    slit_term = -np.real(H_right - H_left)
    Lam_bulk = 2.0 * np.pi * (slit_term - I_hole1 - I_hole2)
    return float(Lam_bulk + Lam_end), res_max

def contact_limit_equal_radii(qmax=40.0):
    """Exact contact limit ell -> (2R)^+ via scalar Riccati ODE u' = u^2 - (1 + 2 tanh(q)/q)."""
    def rhs(q, u):
        v = 1.0 + (2.0 if q < 1e-12 else 2.0 * np.tanh(q) / q)
        return u**2 - v
    u_inf = 1.0 + 1.0 / qmax - 1.0 / qmax**2 + 2.0 / qmax**3
    sol = solve_ivp(rhs, [qmax, 0.0], [u_inf], method='DOP853', rtol=1e-13, atol=1e-13)
    return float(2.0 * sol.y[0, -1])

def contact_limit_general(R1, R2, qmax=40.0):
    """
    Exact contact limit ell -> (R1 + R2)^+ via the singularity-free rotated (+,-)
    Neumann-to-Dirichlet 2x2 Riccati ODE: Q' = -D_tilde^{-1} + Q V_tilde(k) Q.
    Here q_{++}(k) is smooth down to k -> 0^+ while q_{+-}, q_{--} = O(k),
    eliminating the 1/k divergence of W_{--} and yielding Lambda_contact = 2 / q_{++}(0).
    """
    Rbar = R1 * R2 / (R1 + R2)
    dp = 0.5 * (1.0 / R1 + 1.0 / R2)
    dm = 0.5 * (1.0 / R1 - 1.0 / R2)
    Dinv_t = np.array([[dp, dm], [dm, dp]])

    def rhs(k, q_vec):
        qpp, qpm, qmm = q_vec
        Q = np.array([[qpp, qpm], [qpm, qmm]])
        x = k / (2.0 * Rbar)
        if x > 35.0:
            vpp = dp + 2.0 / k
            vmm = dp + 2.0 / k
        else:
            thx = np.tanh(x)
            vpp = dp + 2.0 * thx / k
            vmm = dp + 2.0 / (k * thx)
        V = np.array([[vpp, dm], [dm, vmm]])
        dQ = -Dinv_t + Q @ V @ Q
        return [dQ[0, 0], dQ[0, 1], dQ[1, 1]]

    W_inf = np.diag([1.0 + R1 / qmax, 1.0 + R2 / qmax])
    U = np.array([[1.0, 1.0], [1.0, -1.0]]) / np.sqrt(2.0)
    Q_inf = U @ np.linalg.inv(W_inf) @ U.T
    y0 = [Q_inf[0, 0], Q_inf[0, 1], Q_inf[1, 1]]
    sol = solve_ivp(rhs, [qmax, 1e-12], y0, method='DOP853', rtol=1e-13, atol=1e-14)
    return float(2.0 / sol.y[0, -1])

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

print("\nDestructive phase phi = pi/2 (m_q=1.0, m_a=1.85):")
c_sup = np.zeros(14); c_sup[0] = 1.0
for A_s in [0.02, 0.04, 0.05, 0.060, 0.065, 0.070]:
    ok, B_s, c_sup, e_s, r0_s, rt_s = solve_nl_axion_bounce(1.0, 1.0, 1.85, make_homog(A_s, 1.85, np.pi / 2), c_sup, M_pts=96)
    assert ok and e_s < 1e-9
    print(f"  A={A_s:.3f}: B_NL={B_s:.6f} (B_LW={np.pi/(1-1.85**2*A_s**2):.6f}), r(0)={r0_s:.4f}, r(pi/2)={rt_s:.4f}, eom={e_s:.1e}")

# Exact mean-radius (c0) continuation across the destructive-phase saddle-node fold bifurcation
def solve_destructive_at_c0(c0_t, x_init, M_pts=128, K=20, W_log=None):
    if W_log is None:
        W_log = kress_log_weights(M_pts)
    th = np.linspace(0.0, 2.0 * np.pi, M_pts, endpoint=False)
    dth = 2.0 * np.pi / M_pts
    c_th, s_th = np.cos(th), np.sin(th)
    cos_b = np.array([np.cos(2 * idx * th) for idx in range(K)])
    sin_b = np.array([np.sin(2 * idx * th) for idx in range(K)])
    ms = 2.0 * np.arange(K)
    def eval_x(xv_in):
        c_vec = np.concatenate([[c0_t], xv_in[1:]])
        r = c_vec @ cos_b
        rp = -(c_vec * ms) @ sin_b; rpp = -(c_vec * ms**2) @ cos_b
        xv, tv = r * c_th, r * s_th
        xp, tp = rp * c_th - r * s_th, rp * s_th + r * c_th
        xpp, tpp = (rpp - r) * c_th - 2.0 * rp * s_th, (rpp - r) * s_th + 2.0 * rp * c_th
        ds_dth = np.sqrt(r**2 + rp**2)
        curv = (r**2 + 2.0 * rp**2 - r * rpp) / (ds_dth**3)
        a_b, da_dt, dB = solve_bie_kress(xv, tv, xp, tp, xpp, tpp, 1.85, make_homog(xv_in[0], 1.85, np.pi / 2), W_log)
        eps_s = 0.5 * (da_dt / ds_dth)**2 + 0.5 * (1.85**2) * (a_b**2)
        B_tot = np.real(np.sum(ds_dth) * dth - 0.5 * np.sum(r**2) * dth + dB)
        eom = np.real(curv - 1.0 - eps_s)
        res = np.empty(K); res[0] = np.mean(eom)
        for idx in range(1, K):
            res[idx] = 2.0 * np.mean(eom * cos_b[idx])
        return B_tot, res, np.max(np.abs(eom)), r[0], r[M_pts // 4]
    x_var = x_init.copy()
    for _ in range(15):
        B, res, eom, r0, rt = eval_x(x_var)
        if np.linalg.norm(res) < 1e-12:
            break
        J = np.empty((K, K))
        for j in range(K):
            xp = x_var.copy(); xp[j] += 1e-7
            J[:, j] = (eval_x(xp)[1] - res) / 1e-7
        x_var = x_var + np.linalg.solve(J, -res)
    return x_var, B, eom, r0, rt, eval_x

M_f, K_f = 128, 20
W_f = kress_log_weights(M_f)
x_f = np.zeros(K_f); x_f[0] = 0.070; x_f[1:len(c_sup)] = c_sup[1:]
for c0_step in [1.35, 1.50, 1.60, 1.64]:
    x_f, _, _, _, _, _ = solve_destructive_at_c0(c0_step, x_f, M_f, K_f, W_f)
opt_fold = minimize_scalar(lambda c0v: -solve_destructive_at_c0(c0v, x_f, M_f, K_f, W_f)[0][0],
                           bounds=(1.62, 1.66), method='bounded', options={'xatol': 1e-6})
x_fold, B_fold, eom_fold, r0_fold, rt_fold, _ = solve_destructive_at_c0(opt_fold.x, x_f, M_f, K_f, W_f)
# Verify breathing-mode Jacobian eigenvalue sign change across the fold (c0 = 1.60 vs 1.68)
def min_jac_eig_at_c0(c0_t, x_guess):
    xv_s, _, _, _, _, _ = solve_destructive_at_c0(c0_t, x_guess, M_f, K_f, W_f)
    A_fix = xv_s[0]; c_fix = np.concatenate([[c0_t], xv_s[1:]])
    th = np.linspace(0.0, 2.0 * np.pi, M_f, endpoint=False)
    cos_b = np.array([np.cos(2 * idx * th) for idx in range(K_f)])
    sin_b = np.array([np.sin(2 * idx * th) for idx in range(K_f)])
    ms = 2.0 * np.arange(K_f); c_th, s_th = np.cos(th), np.sin(th)
    def res_c(cv):
        r = cv @ cos_b; rp = -(cv * ms) @ sin_b; rpp = -(cv * ms**2) @ cos_b
        xv, tv = r * c_th, r * s_th
        xp, tp = rp * c_th - r * s_th, rp * s_th + r * c_th
        xpp, tpp = (rpp - r) * c_th - 2.0 * rp * s_th, (rpp - r) * s_th + 2.0 * rp * c_th
        ds = np.sqrt(r**2 + rp**2); curv = (r**2 + 2.0 * rp**2 - r * rpp) / ds**3
        a_b, da_dt, _ = solve_bie_kress(xv, tv, xp, tp, xpp, tpp, 1.85, make_homog(A_fix, 1.85, np.pi / 2), W_f)
        eom = np.real(curv - 1.0 - 0.5 * (da_dt / ds)**2 - 0.5 * (1.85**2) * (a_b**2))
        out = np.empty(K_f); out[0] = np.mean(eom)
        for idx in range(1, K_f): out[idx] = 2.0 * np.mean(eom * cos_b[idx])
        return out
    r0_v = res_c(c_fix); Jc = np.empty((K_f, K_f))
    for j in range(K_f):
        cp = c_fix.copy(); cp[j] += 1e-7; Jc[:, j] = (res_c(cp) - r0_v) / 1e-7
    eigs = np.linalg.eigvals(Jc)
    return float(np.real(eigs[np.argmin(np.abs(eigs))])), A_fix

eig_lo, A_lo = min_jac_eig_at_c0(1.60, x_fold)
eig_hi, A_hi = min_jac_eig_at_c0(1.68, x_fold)
assert eom_fold < 1e-9 and eig_lo < 0.0 < eig_hi and A_lo < x_fold[0] and A_hi < x_fold[0]
print(f"  Exact fold bifurcation (M=128, K=20): A_crit={x_fold[0]:.6f}, B_crit={B_fold:.6f}, r(0)={r0_fold:.4f}, r(pi/2)={rt_fold:.4f}, eom={eom_fold:.1e}")
print(f"  Breathing-mode Jacobian eigenvalue across fold: c0=1.60 -> {eig_lo:+.2e} (A={A_lo:.6f}), c0=1.68 -> {eig_hi:+.2e} (A={A_hi:.6f})")
print("SUITE 2 PASSED.\n")

# ============================================================================
# SUITE 3: Finite-Strip 2/27 Theorem, Exact Two-Break BVP & Helicoid Bounce
# ============================================================================
print("=" * 78)
print("SUITE 3: Finite-Strip 2/27 Theorem, Exact Two-Break BVP & Helicoid Bounce")
print("=" * 78)

# 3a. Single-break finite-strip conformal theorem (2/27 fourth-order constant)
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

print("3a. Finite-strip conformal theorem: (lam_exact - [1 + ln(2L/(pi R))]) / alpha^4 -> 2/27:")
for ratio in [4.0, 8.0, 16.0, 32.0]:
    lam_ex = exact_strip_lam_spectral(1.0, ratio)
    alpha = np.pi / (2.0 * ratio)
    c4_val = (lam_ex - (1.0 + np.log(1.0 / alpha))) / alpha**4
    print(f"  L/R={ratio:4.1f}: lam_exact={lam_ex:.10f}, 1+ln(2L/piR)={1+np.log(1/alpha):.10f}, coeff={c4_val:.10f} (2/27={2/27:.10f})")
assert abs((exact_strip_lam_spectral(1.0, 32.0) - (1.0 + np.log(64.0 / np.pi))) / (np.pi / 64.0)**4 - 2.0 / 27.0) < 1e-6

# 3b. Exact two-break hadron-segment quadratic BVP (Bipolar Spectral vs Multipole, Asymptotics & Contact)
kappa0 = 0.18
hbarc = 0.1973269804
m_u = 0.30
P_su_monash = 0.217
m_s_k0 = np.sqrt(m_u**2 + (kappa0 / np.pi) * np.log(1.0 / P_su_monash))

print("\n3b. Exact two-break hadron BVP: Bipolar spectral vs independent Euclidean multipole:")
R_u = m_u / kappa0
R_s = m_s_k0 / kappa0
bench_cases = [
    ("Benchmark (0.85 fm, u ubar)", 0.85 / hbarc, R_u, R_u),
    ("rho(770)  (0.775/k0, u ubar)", 0.775 / kappa0, R_u, R_u),
    ("K*(892)   (0.892/k0, u sbar)", 0.892 / kappa0, R_u, R_s),
    ("phi(1020) (1.019/k0, s sbar)", 1.019 / kappa0, R_s, R_s),
    ("a2(1320)  (1.318/k0, u ubar)", 1.318 / kappa0, R_u, R_u),
    ("rho3(1690)(1.689/k0, u ubar)", 1.689 / kappa0, R_u, R_u),
    ("Asymmetric (1.20/k0, .2/.6)", 1.200 / kappa0, 0.20 / kappa0, 0.60 / kappa0),
]
for label, ell_v, r1_v, r2_v in bench_cases:
    L_bip, L_lb, L_ub, L_as = solve_two_break_bipolar(ell_v, r1_v, r2_v, N=100)
    L_mul, res_m = solve_two_break_multipole(ell_v, r1_v, r2_v, K=40, Npts=256)
    diff_bm = abs(L_bip - L_mul)
    assert L_lb < L_bip < L_ub, "Strict two-sided bounds violated"
    assert diff_bm < 1e-13 and res_m < 1e-10
    print(f"  {label:28s}: Exact={L_bip:.12f}, Mul={L_mul:.12f}, diff={diff_bm:.2e}, EOM={res_m:.2e}, LB={L_lb:.6f}, UB={L_ub:.6f}")

print("\nTwo-break large-separation theorem check: Lambda_had = 2 + ln(ell^2/(R1 R2)) + (R1^4+R2^4)/(6 ell^4) + O(ell^-6):")
for r1_a, r2_a in [(1.0, 1.0), (1.0, 2.0)]:
    for ell_a in [10.0, 20.0, 40.0, 80.0]:
        L_ex, L_lb, _, _ = solve_two_break_bipolar(ell_a, r1_a, r2_a, N=60)
        lead = 2.0 + np.log(ell_a**2 / (r1_a * r2_a))
        pred_4 = (r1_a**4 + r2_a**4) / (6.0 * ell_a**4)
        pred_lb = (r1_a**2 + r2_a**2) / ell_a**2 + ((2.0 / 3.0) * (r1_a**4 + r2_a**4) + 2.0 * r1_a**2 * r2_a**2) / ell_a**4
        if ell_a in [20.0, 80.0]:
            print(f"  R=({r1_a:.0f},{r2_a:.0f}), ell={ell_a:4.1f}: (Lam-lead)/[(R1^4+R2^4)/(6 ell^4)] = {(L_ex-lead)/pred_4:.8f}, (Lam-LB)/pred_LB = {(L_ex-L_lb)/pred_lb:.8f}")
    assert abs((L_ex - lead) / pred_4 - 1.0) < 1e-3
    assert abs((L_ex - L_lb) / pred_lb - 1.0) < 1e-5

Lc_eq = contact_limit_equal_radii(qmax=40.0)
Lc_eq_2x2 = contact_limit_general(1.0, 1.0, qmax=40.0)
Lc_ks = contact_limit_general(1.0, m_s_k0 / m_u, qmax=40.0)
Lc_r2 = contact_limit_general(1.0, 2.0, qmax=40.0)
L_near, LB_near, _, _ = solve_two_break_bipolar(2.0 + 1e-3, 1.0, 1.0, N=600)
L_near_r2, _, _, _ = solve_two_break_bipolar(3.0 + 1e-3, 1.0, 2.0, N=600)
print(f"\nExact contact limit ell -> (R1 + R2)^+ (strictly > 2):")
print(f"  Equal radii R1=R2: Scalar Riccati 2*u(0) = {Lc_eq:.12f} (2x2 Q-Riccati diff={abs(Lc_eq_2x2-Lc_eq):.2e}; bounds: 2 < {Lc_eq:.6f} < 2*sqrt(3)={2*np.sqrt(3):.6f})")
print(f"  Bipolar cross-check at ell=2R+1e-3*R: Lambda={L_near:.10f} (LB={LB_near:.10f}, diff from ODE={L_near-Lc_eq:+.2e})")
print(f"  Unequal radii (2x2 Q-Riccati): R2/R1 = m_s/m_u = {m_s_k0/m_u:.4f} -> {Lc_ks:.8f};  R2/R1 = 2.0 -> {Lc_r2:.8f} (bipolar eps=1e-3: {L_near_r2:.8f})")
assert 2.0 < Lc_eq < 2.0 * np.sqrt(3.0) and abs(Lc_eq_2x2 - Lc_eq) < 1e-11 and abs(L_near - Lc_eq) < 1e-3 and abs(L_near_r2 - Lc_r2) < 1e-3

# 3c. Exact nonlinear helicoid saddle equations & small-P^4 expansion
def helicoid_parametric(m_q, kappa, R_eff, n_pts=400):
    R0 = m_q / kappa
    if R_eff <= R0 * 1.0001:
        return None
    a_lim = np.sqrt(R_eff**2 - R0 * R_eff) * (1.0 - 1e-11)
    def P_of_a(a):
        R = (m_q + np.sqrt(m_q**2 + 4.0 * kappa**2 * a**2)) / (2.0 * kappa)
        sR = np.sqrt(R**2 - a**2)
        sE = np.sqrt(R_eff**2 - a**2)
        return m_q * a / sR + kappa * a * np.log((R_eff + sE) / (R + sR))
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

R0_u = m_u / kappa0
L_2fm = 2.0 / hbarc
Reff_2fm = 2.0 * L_2fm / np.pi
a_arr, R_arr, P_arr, dB_arr, pq_arr, pstr_arr, Pcrit_2fm = helicoid_parametric(m_u, kappa0, Reff_2fm, n_pts=1000)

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
g1, g2 = 2.0 * np.pi * a1 / P1, 2.0 * np.pi * a2 / P2
c4_num = (g2 - g1) / (4.0 * (P2**2 - P1**2))
c2_num = 0.5 * (g1 - 4.0 * c4_num * P1**2)
P_chk, dB_chk = single_P_dB(0.015, m_u, kappa0, Reff_2fm)
dB_tay = c2_ana * P_chk**2 + c4_ana * P_chk**4
print(f"\n3c. Helicoid small-P^4 expansion (L=2.0 fm, m_u=0.30 GeV, kappa0=0.18 GeV^2):")
print(f"  c2_num = {c2_num:.10f}, c2_ana = {c2_ana:.10f}, rel_err = {abs(c2_num-c2_ana)/c2_ana:.2e}")
print(f"  c4_num = {c4_num:.10f}, c4_ana = {c4_ana:.10f}, rel_err = {abs(c4_num-c4_ana)/c4_ana:.2e}")
print(f"  Direct dB check at P={P_chk:.5f} GeV: exact={dB_chk:.10e}, Taylor(P^4)={dB_tay:.10e}, rel_err={abs(dB_chk-dB_tay)/dB_chk:.2e}")
assert abs(c2_num - c2_ana) / c2_ana < 1e-10 and abs(c4_num - c4_ana) / c4_ana < 1e-5 and abs(dB_chk - dB_tay) / dB_chk < 1e-6

idx_40 = np.argmin(np.abs(P_arr - 0.40))
a_40, R_40, P_40 = a_arr[idx_40], R_arr[idx_40], P_arr[idx_40]
def B_raw(R, a, P):
    sR = np.sqrt(R**2 - a**2); sE = np.sqrt(Reff_2fm**2 - a**2)
    bulk = Reff_2fm * sE - Reff_2fm**2 - R * sR - a**2 * np.log((Reff_2fm + sE) / (R + sR))
    return 2.0 * np.pi * P * a + 2.0 * np.pi * m_u * sR + np.pi * kappa0 * bulk
h_fd = 1e-7
dBdR = (B_raw(R_40 + h_fd, a_40, P_40) - B_raw(R_40 - h_fd, a_40, P_40)) / (2.0 * h_fd)
dBda = (B_raw(R_40, a_40 + h_fd, P_40) - B_raw(R_40, a_40 - h_fd, P_40)) / (2.0 * h_fd)
# All-orders relativistic energy balance check at R_eff -> inf: 2*(m_q R_* - kappa*(R_*^2 - a^2))/sqrt(R_*^2 - a^2) = 0
dE_inf = 2.0 * (m_u * R_40 - kappa0 * (R_40**2 - a_40**2)) / np.sqrt(R_40**2 - a_40**2)
print(f"  Saddle stationarity at P={P_40:.3f} GeV: |dB/dR|={abs(dBdR):.2e}, |dB/da|={abs(dBda):.2e}, |dE_inf|={abs(dE_inf):.2e}")
assert abs(dBdR) < 1e-8 and abs(dBda) < 1e-8 and abs(dE_inf) < 1e-14
print("SUITE 3 PASSED.\n")

# ============================================================================
# SUITE 4: Expanding-Tube Diagnostics, m_u/kappa_0 Sensitivity & Exact Hadrons
# ============================================================================
print("=" * 78)
print("SUITE 4: Expanding-Tube Diagnostics, m_u/kappa_0 Scan & Exact Two-Break Hadrons")
print("=" * 78)

a_lund, b_lund = 0.68, 0.98
sigma_monash = 0.335
m_s_const = 0.50

def helicoid_eval_dP(a, m_q, kappa, R_eff):
    """Exact helicoid P_perp(a), analytic dP_perp/da, and bounce increment dB(a)."""
    sq = np.sqrt(m_q**2 + 4.0 * kappa**2 * a**2)
    R = (m_q + sq) / (2.0 * kappa)
    dR = 2.0 * kappa * a / sq
    sR = np.sqrt(R**2 - a**2)
    sE = np.sqrt(R_eff**2 - a**2)
    lt = np.log((R_eff + sE) / (R + sR))
    P = m_q * a / sR + kappa * a * lt
    dP = (
        m_q / sR
        - m_q * a * (R * dR - a) / (sR**3)
        + kappa * lt
        - kappa * a * (a / (sE * (R_eff + sE)) + (dR * sR + R * dR - a) / (sR * (R + sR)))
    )
    bulk = R_eff * sE - R_eff**2 - R * sR - a**2 * lt
    dB = 2.0 * np.pi * P * a + 2.0 * np.pi * m_q * sR + np.pi * kappa * bulk - np.pi * m_q**2 / kappa
    return P, dP, dB

def helicoid_a_crit(m_q, kappa, R_eff):
    R0 = m_q / kappa
    if R_eff <= R0 * 1.0001:
        return None
    a_lim = np.sqrt(R_eff**2 - R0 * R_eff) * (1.0 - 1e-12)
    g = np.linspace(0.0, a_lim, 160)
    Pg = helicoid_eval_dP(g, m_q, kappa, R_eff)[0]
    im = int(np.argmax(Pg))
    lo = g[max(0, im - 1)]; hi = g[min(len(g) - 1, im + 1)]
    dlo = helicoid_eval_dP(lo, m_q, kappa, R_eff)[1]
    dhi = helicoid_eval_dP(hi, m_q, kappa, R_eff)[1]
    if dlo > 0.0 and dhi < 0.0:
        return float(brentq(lambda x: helicoid_eval_dP(x, m_q, kappa, R_eff)[1], lo, hi, xtol=1e-14))
    return float(g[im])

_GL64_XI, _GL64_WI = np.polynomial.legendre.leggauss(64)

def helicoid_moments_gl(m_q, kappa, R_eff):
    """Exact-Jacobian 64-pt Gauss-Legendre moments in a in [0, a_crit] (converged < 1e-8)."""
    ac = helicoid_a_crit(m_q, kappa, R_eff)
    if ac is None:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    aa = 0.5 * ac * (_GL64_XI + 1.0)
    wa = 0.5 * ac * _GL64_WI
    Pa, dPa, dBa = helicoid_eval_dP(aa, m_q, kappa, R_eff)
    w = wa * dPa * Pa * np.exp(-dBa)
    Z = float(np.sum(w))
    p2 = float(np.sum(w * Pa**2) / Z)
    p4 = float(np.sum(w * Pa**4) / Z)
    P_cr = float(helicoid_eval_dP(ac, m_q, kappa, R_eff)[0])
    return p2, p4, Z, ac, P_cr

def helicoid_moments_fast(m_q, kappa, R_eff):
    p2, p4, _, _, P_cr = helicoid_moments_gl(m_q, kappa, R_eff)
    if p2 <= 0.0:
        return 0.0, 0.0, 0.0
    return np.sqrt(p2), p4 / (2.0 * p2**2) - 1.0, P_cr

print("4a. Fixed-length tube (fiducial m_u=0.30 GeV, kappa0=0.18 GeV^2; naive Lund sigma0=0.2394 GeV; Monash=0.335 GeV):")
print(f"{'L (fm)':>7} | {'sig_quad(u)':>11} | {'sig_NL(u)':>9} | {'kurt(u)':>8} | {'P_crit(u)':>9} | {'sig_NL(s0)':>10} | {'s/u sig':>7}")
for L_fm in [1.0, 1.5, 2.0, 2.5, 3.0, 4.0]:
    Reff = 2.0 * (L_fm / hbarc) / np.pi
    sig_q = np.sqrt(kappa0 * (1.0 + np.log(Reff / R0_u)) / np.pi)
    sig_u, ku, pcu = helicoid_moments_fast(m_u, kappa0, Reff)
    sig_s, _, _ = helicoid_moments_fast(m_s_k0, kappa0, Reff)
    print(f"{L_fm:7.2f} | {sig_q:11.4f} | {sig_u:9.4f} | {ku:+8.4f} | {pcu:9.4f} | {sig_s:10.4f} | {sig_s/sig_u:7.4f}")

def P_Gamma_pdf(G):
    return (b_lund**(a_lund + 1.0) / gamma_fn(a_lund + 1.0)) * (G**a_lund) * np.exp(-b_lund * G)

def expanding_tube_exact(mq, kappa=0.18, thresh_fac=1.25, nG=140, Gmax=30.0, compute_tails=True):
    """Converged nested Gauss-Legendre quadrature in (u=sqrt(Gamma), a) with exact root-finding tails."""
    R0 = mq / kappa
    u_min = thresh_fac * np.pi * mq / 4.0
    u_max = np.sqrt(Gmax)
    xi, wi = np.polynomial.legendre.leggauss(nG)
    us = 0.5 * (u_max - u_min) * xi + 0.5 * (u_max + u_min)
    w_u = 0.5 * (u_max - u_min) * wi
    Gs = us**2
    wG = w_u * 2.0 * us * P_Gamma_pdf(Gs)
    w_tot = float(np.sum(wG))

    p2_nl_acc = 0.0; p4_nl_acc = 0.0
    p2_q_acc = 0.0; p4_q_acc = 0.0
    for G, wg in zip(Gs, wG):
        Reff = 4.0 * np.sqrt(G) / (np.pi * kappa)
        p2_g, p4_g, _, _, _ = helicoid_moments_gl(mq, kappa, Reff)
        p2_nl_acc += wg * p2_g
        p4_nl_acc += wg * p4_g
        sig2_q = kappa * (1.0 + np.log(Reff / R0)) / np.pi
        p2_q_acc += wg * sig2_q
        p4_q_acc += wg * (2.0 * sig2_q**2)

    p2_nl = p2_nl_acc / w_tot; p4_nl = p4_nl_acc / w_tot
    p2_q = p2_q_acc / w_tot; p4_q = p4_q_acc / w_tot
    kurt_nl = p4_nl / (2.0 * p2_nl**2) - 1.0
    kurt_q = p4_q / (2.0 * p2_q**2) - 1.0

    r09 = r12 = np.nan
    if compute_tails:
        tails = []
        for pt in [0.9, 1.2]:
            def pcrit_u(u):
                Reff = 4.0 * u / (np.pi * kappa)
                ac = helicoid_a_crit(mq, kappa, Reff)
                return float(helicoid_eval_dP(ac, mq, kappa, Reff)[0])
            if pcrit_u(u_max) <= pt:
                tails.append(0.0)
                continue
            u_lo = u_min if pcrit_u(u_min) >= pt else brentq(lambda u: pcrit_u(u) - pt, u_min, u_max, xtol=1e-12)
            xit, wit = np.polynomial.legendre.leggauss(64)
            ust = 0.5 * (u_max - u_lo) * xit + 0.5 * (u_max + u_lo)
            wGt = 0.5 * (u_max - u_lo) * wit * 2.0 * ust * P_Gamma_pdf(ust**2)
            acc = 0.0
            for G, wg in zip(ust**2, wGt):
                Reff = 4.0 * np.sqrt(G) / (np.pi * kappa)
                _, _, Z, ac, _ = helicoid_moments_gl(mq, kappa, Reff)
                a_pt = brentq(lambda x: helicoid_eval_dP(x, mq, kappa, Reff)[0] - pt, 0.0, ac, xtol=1e-13)
                dB_pt = float(helicoid_eval_dP(a_pt, mq, kappa, Reff)[2])
                acc += wg * (np.exp(-dB_pt) / Z)
            gauss_pt = np.exp(-pt**2 / p2_nl) / (0.5 * p2_nl)
            tails.append((acc / w_tot) / gauss_pt)
        r09, r12 = tails
    return np.sqrt(p2_nl), np.sqrt(p2_q), np.pi * p2_nl, kurt_nl, kurt_q, r09, r12, w_tot

print("\n4b. Expanding tube averaged over Lund P(Gamma) (a=0.68, b=0.98 GeV^-2, kappa0=0.18 GeV^2):")
print("  Fiducial m_u = 0.300 GeV benchmark:")
for label, mq in [("u/d (0.300 GeV)", m_u), ("s   (0.421 GeV)", m_s_k0), ("s*  (0.500 GeV)", m_s_const)]:
    snl, sq, keff, knl, kq, r09, r12, wacc = expanding_tube_exact(mq, kappa0, 1.25, nG=140, compute_tails=True)
    print(f"    {label}: sqrt(<P^2>)_NL={snl:.4f} GeV (kappa_eff={keff:.4f} GeV^2), kurt_NL={knl:+.4f}, kurt_Q={kq:+.4f}, tail(0.9/1.2 GeV)={r09:.3f}/{r12:.3f}")

print("\n  Full dressed light-quark mass m_u sensitivity scan (kappa0 = 0.18 GeV^2; Monash = 0.335 GeV):")
print(f"  {'m_u(GeV)':>8} | {'B0':>6} | {'R0(fm)':>6} | {'sig_NL(u)':>9} | {'vsMonash':>8} | {'sig_Q(u)':>8} | {'kurt_NL':>8} | {'m_s(GeV)':>8} | {'sig_NL(s)':>9} | {'s/u sig':>7}")
mu_scan_results = {}
for mu_v in [0.05, 0.10, 0.20, 0.25, 0.30, 0.33, 0.38, 0.45]:
    snl, sq, keff, knl, kq, _, _, _ = expanding_tube_exact(mu_v, kappa0, 1.25, nG=140, compute_tails=False)
    ms_v = np.sqrt(mu_v**2 + (kappa0 / np.pi) * np.log(1.0 / P_su_monash))
    snl_s, _, _, _, _, _, _, _ = expanding_tube_exact(ms_v, kappa0, 1.25, nG=140, compute_tails=False)
    B0_v = np.pi * mu_v**2 / kappa0
    rel_m = (snl - sigma_monash) / sigma_monash * 100.0
    mu_scan_results[mu_v] = snl
    print(f"  {mu_v:8.3f} | {B0_v:6.3f} | {mu_v/kappa0*hbarc:6.3f} | {snl:9.4f} | {rel_m:+7.2f}% | {sq:8.4f} | {knl:+8.4f} | {ms_v:8.4f} | {snl_s:9.4f} | {snl_s/snl:7.4f}")

# Verify exact Monash crossing and sensitivity to kappa0 and cutoff thresh_fac
mu_star = brentq(lambda m: expanding_tube_exact(m, kappa0, 1.25, nG=100, compute_tails=False)[0] - sigma_monash, 0.30, 0.45, xtol=1e-4)
snl_t101 = expanding_tube_exact(m_u, kappa0, 1.01, nG=140, compute_tails=False)[0]
snl_k16 = expanding_tube_exact(m_u, 0.16, 1.25, nG=140, compute_tails=False)[0]
snl_k20 = expanding_tube_exact(m_u, 0.20, 1.25, nG=140, compute_tails=False)[0]
print(f"  Exact Monash crossing (sig_NL = 0.335 GeV at kappa0=0.18): m_u* = {mu_star:.4f} GeV (B0 = {np.pi*mu_star**2/kappa0:.3f})")
print(f"  Threshold check at m_u=0.30 GeV: Reff>1.25*R0 -> {mu_scan_results[0.30]:.4f} GeV vs Reff>1.01*R0 -> {snl_t101:.4f} GeV")
print(f"  Static tension scan at m_u=0.30 GeV: kappa0=0.16 -> {snl_k16:.4f} GeV, 0.18 -> {mu_scan_results[0.30]:.4f} GeV, 0.20 -> {snl_k20:.4f} GeV")
assert 0.370 < mu_scan_results[0.10] < 0.380
assert 0.355 < mu_scan_results[0.20] < 0.365
assert 0.340 < mu_scan_results[0.30] < 0.350
assert 0.323 < mu_scan_results[0.45] < 0.332

print("\n4c. Corrected two-break finite hadron spectra (exact BVP vs lower bound 2+arccosh, kappa0=0.18 GeV^2):")
print(f"  Fiducial m_u = 0.300 GeV, m_s = {m_s_k0:.4f} GeV:")
print(f"  {'Hadron':20s} | {'ell(fm)':>7} | {'Lam_ex':>7} | {'Lam_LB':>7} | {'LB err':>7} | {'Lam_as':>7} | {'sig_q_ex':>8} | {'pT_h_ex':>7} | {'pT_h_LB':>7}")
for hname, mh, m1, m2 in [
    ("rho(770)  [u ubar]", 0.775, m_u, m_u),
    ("K*(892)   [u sbar]", 0.892, m_u, m_s_k0),
    ("phi(1020) [s sbar]", 1.019, m_s_k0, m_s_k0),
    ("a2(1320)  [u ubar]", 1.318, m_u, m_u),
    ("rho3(1690)[u ubar]", 1.689, m_u, m_u),
]:
    ell = mh / kappa0; R1 = m1 / kappa0; R2 = m2 / kappa0
    Lam_ex, Lam_lb, _, Lam_as = solve_two_break_bipolar(ell, R1, R2, N=100)
    pT_ex = np.sqrt(kappa0 * Lam_ex / np.pi)
    pT_lb = np.sqrt(kappa0 * Lam_lb / np.pi)
    sig_q_ex = pT_ex / np.sqrt(2.0)
    err_pct = (Lam_lb - Lam_ex) / Lam_ex * 100.0
    print(f"  {hname:20s} | {ell*hbarc:7.3f} | {Lam_ex:7.4f} | {Lam_lb:7.4f} | {err_pct:+6.2f}% | {Lam_as:7.4f} | {sig_q_ex:8.4f} | {pT_ex:7.4f} | {pT_lb:7.4f}")

print("\n  Two-break hadron sqrt(<pT_h^2>) sensitivity to m_u (exact BVP, kappa0=0.18 GeV^2):")
for mu_v in [0.10, 0.20, 0.30, 0.33, 0.45]:
    ms_v = np.sqrt(mu_v**2 + (kappa0 / np.pi) * np.log(1.0 / P_su_monash))
    entries = []
    for hname, mh, m1, m2 in [
        ("rho(770)", 0.775, mu_v, mu_v),
        ("K*(892)", 0.892, mu_v, ms_v),
        ("phi(1020)", 1.019, ms_v, ms_v),
        ("a2(1320)", 1.318, mu_v, mu_v),
        ("rho3(1690)", 1.689, mu_v, mu_v),
    ]:
        if mh <= m1 + m2:
            entries.append(f"{hname}=overlap")
        else:
            Lam_e, _, _, _ = solve_two_break_bipolar(mh / kappa0, m1 / kappa0, m2 / kappa0, N=100)
            entries.append(f"{hname}={np.sqrt(kappa0 * Lam_e / np.pi):.4f}")
    print(f"    m_u={mu_v:.2f} (m_s={ms_v:.3f}): " + ", ".join(entries))

j01 = 2.404825557695773
w0_fm = 0.40
L0_fm = 0.50
print("\n4d. Luscher transverse broadening vs Wong-Wang-Wu transverse confinement threshold (m_0=0.005 GeV):")
for L_fm in [0.6, 1.0, 2.0, 3.0]:
    w_perp_fm = np.sqrt(w0_fm**2 + (hbarc**2 / (np.pi * kappa0)) * np.log(L_fm / L0_fm))
    m_perp0 = np.sqrt(0.005**2 + (j01 * hbarc / w_perp_fm)**2)
    L_th_fm = (2.0 * m_perp0 / kappa0) * hbarc
    print(f"  L={L_fm:.1f} fm: w_perp(L)={w_perp_fm:.3f} fm, m_perp0(WWW)={m_perp0:.3f} GeV, L_th(WWW)={L_th_fm:.2f} fm")
print("SUITE 4 PASSED.\n")

# ============================================================================
# SUITE 5: Flavor-Ratio Diagnostics under Lattice Worldsheet Axions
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

print(f"All 25 nonlinear bounces converged (m_a=1.85 sqrt(k0), m_u=0.30 GeV; max |eom| = {max_eom_s5:.2e}):")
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
# High-resolution spectral cross-check for hardest charm bounce (m_c = 1.27 GeV, A = 0.30)
c_ch128 = np.zeros(24); c_ch128[:len(c_s5)] = c_s5
ok_ch, B_ch128, _, eom_ch128, _, _ = solve_nl_axion_bounce(mc_d, 1.0, 1.85, make_homog(0.30), c_ch128, M_pts=128)
assert ok_ch and eom_ch128 < 1e-7 and abs(B_ch128 - B_tab[-1, -1]) < 1e-10
print(f"Charm (m_c=1.27 GeV, A=0.30) M=128/K=24 cross-check: |B96-B128|={abs(B_ch128-B_tab[-1,-1]):.2e}, eom_128={eom_ch128:.2e}")

# Sensitivity check at A = 0.20 for m_u in {0.20, 0.30, 0.45} GeV and lattice fit m_a = 1.812 sqrt(k0)
print("\nSensitivity of flavor ratios at A = 0.20 to m_u and m_a:")
for ma_chk, mu_chk in [(1.85, 0.20), (1.85, 0.30), (1.85, 0.45), (1.812, 0.30)]:
    ms_chk = np.sqrt(mu_chk**2 + (kappa0 / np.pi) * np.log(1.0 / P_su_monash))
    c_chk = np.zeros(16); c_chk[0] = mu_chk / sk0
    for a_s in [0.05, 0.10, 0.15, 0.20]:
        ok, Bu_c, c_chk, _, _, _ = solve_nl_axion_bounce(mu_chk / sk0, 1.0, ma_chk, make_homog(a_s, ma_chk), c_chk, M_pts=96)
        assert ok
    ok, Bs_c, c_chk, ev_s, _, _ = solve_nl_axion_bounce(ms_chk / sk0, 1.0, ma_chk, make_homog(0.20, ma_chk), c_chk, M_pts=96)
    assert ok and ev_s < 1e-5
    su_c = np.exp(-(Bs_c - Bu_c))
    print(f"  m_a={ma_chk:.3f}*sqrt(k0), m_u={mu_chk:.2f} GeV (m_s={ms_chk:.4f} GeV): (s/u)_NL = {su_c:.4f} ({su_c/P_su_monash:.2f}x baseline)")
print("SUITE 5 PASSED.\n")

elapsed = time.perf_counter() - t_start
print("=" * 78)
print(f"ALL 5 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.2f} s.")
print("=" * 78)
