#!/usr/bin/env python3
"""
Self-contained verification script for PC-001683 (PC-1683):
Classical endpoint and angular cascade of the Kerr-AdS4 superradiant instability.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Verifies:
  1. Closed-form algebraic reformulation of Kim et al. (2305.08922, Sec. 3.2) and
     physical Grey Galaxy domain condition; analytic multi-BH no-fragmentation
     inequality & finite-(E,J) non-interacting hair dominance (Theorem 1);
     audit of 2305.08922 Eq. (6.11); exact microcanonical Hessian jump & C_J
     sign flip across Omega_H L = 1 (Theorem 2).
  2. Exact coupled s=-2 Kerr-AdS4 Teukolsky solver: raw Chambers-Moss ODE residuals,
     grid convergence, and benchmarks against global AdS4, Schwarzschild-AdS4
     (Michalogiorgakis-Pufu hep-th/0612065 & Cardoso-Lemos gr-qc/0105103),
     Cardoso et al. (1312.5323), Chesler-Lowe (1801.09711), and Chesler (2109.06901).
  3. Exact large-m eikonal/WKB theory: equatorial spheroidal eigenvalue, exact WKB
     exponents b_core(a) and closed-form extremal NHEK-AdS4 limit b_ext(r_+),
     exact single-sum C_grav(beta), exact cumulative chiral-gas energy fraction
     F_beta(alpha) with quantiles alpha_q(beta), and convention-dependent heuristic
     linear-WKB Grey Galaxy timescale exponents.
  4. Exact radial-overtone exponential dominance at fixed Omega_H L > 1 (p=0..5 up
     to m=20) with Nz=60, 80, 100 grid-convergence verification.
  5. Effective-core s=-2 Teukolsky analysis of Chesler (2109.06901) with explicit
     two-digit frequency rounding uncertainty propagation (plausible qualitative /
     order-of-magnitude explanation of the apparent plateau).
  6. Large-BH spectral instability gap m_gap(R_+): exact m=2/3 scalar crossing,
     direct exact scalar (m=2..22) and vector (m=2..37) spectra at R+=1.00,
     Omega_H=1.050, converged m=2 onset curves for R+=0.6..5.0, and R+^-6 scaling.
"""

import time
import numpy as np
from scipy.linalg import solve
from scipy.optimize import brentq
from scipy.integrate import quad

# ==============================================================================
# CORE KERR-AdS4 THERMODYNAMICS & SPECTRAL TEUKOLSKY SOLVER (L = 1, G = 1 units)
# ==============================================================================

def bh_thermo(rp, a):
    """Exact Kerr-AdS4 thermodynamics (L=1; eps=GE, j=GJ, s=GS/pi)."""
    Xi = 1.0 - a * a
    M = 0.5 * (rp * rp + a * a) * (1.0 + rp * rp) / rp
    eps = M / (Xi * Xi)
    j = M * a / (Xi * Xi)
    s = (rp * rp + a * a) / Xi
    Om = a * (1.0 + rp * rp) / (rp * rp + a * a)
    Th = (3.0 * rp**4 + (1.0 + a * a) * rp * rp - a * a) / (4.0 * np.pi * rp * (rp * rp + a * a))
    return eps, j, s, Om, Th, M

def rp_ext_of_a(a):
    """Exact extremal horizon radius r_+^ext(a) for |a| < 1."""
    a2 = a * a
    return np.sqrt((-(1.0 + a2) + np.sqrt((1.0 + a2)**2 + 12.0 * a2)) / 6.0)

def a_ext_of_rp(rp):
    """Exact extremal spin a_ext(r_+) for 0 < r_+ < 1/sqrt(3)."""
    return rp * np.sqrt((1.0 + 3.0 * rp * rp) / (1.0 - rp * rp))

def s_gg_of_tau(tau):
    """Exact closed-form Grey Galaxy entropy s_GG(tau) = (sqrt(1 + 16 tau^2) - 1)/2."""
    return 0.5 * (np.sqrt(1.0 + 16.0 * tau * tau) - 1.0)

def gg_core_from_tau(tau):
    """Exact Omega_H L = 1 core parameters (u=sqrt(a_GG), a_GG, eps_SR, j_SR, beta_SR) from tau."""
    u = 4.0 * tau / (1.0 + np.sqrt(1.0 + 16.0 * tau * tau))  # cancellation-free
    a_gg = u * u
    eps_sr = u / (2.0 * (1.0 - a_gg)**2)
    j_sr = a_gg * eps_sr
    beta_sr = 4.0 * np.pi * u / (1.0 + a_gg)
    return u, a_gg, eps_sr, j_sr, beta_sr

def bh_from_ej(eps, j):
    """Invert (eps, j) -> (rp, a, s, |Om|, Th) for legal Kerr-AdS4 BH, or None."""
    if eps <= 0.0:
        return None
    a = j / eps
    if abs(a) >= 1.0:
        return None
    Xi = 1.0 - a * a
    M = eps * Xi * Xi
    rpe = rp_ext_of_a(abs(a))
    Me = 0.5 * (rpe * rpe + a * a) * (1.0 + rpe * rpe) / rpe
    if M < Me * (1.0 - 1e-12):
        return None
    if M <= Me:
        rp = rpe
    else:
        hi = max(rpe + 1.0, (2.0 * M)**(1.0 / 3.0) + 1.0)
        while hi**4 + (1.0 + a * a) * hi**2 - 2.0 * M * hi + a * a < 0.0:
            hi *= 2.0
        rp = brentq(lambda r: r**4 + (1.0 + a * a) * r**2 - 2.0 * M * r + a * a,
                    rpe, hi, xtol=1e-15, rtol=1e-15)
    _, _, s, Om, Th, _ = bh_thermo(rp, a)
    return rp, a, s, abs(Om), Th

def cheb_diff(N):
    """Chebyshev-Gauss-Lobatto nodes on [-1, 1] (+1 down to -1) and D, D2."""
    j = np.arange(N + 1)
    x = np.cos(np.pi * j / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0)**j
    X = np.tile(x[:, None], (1, N + 1))
    dX = X - X.T
    D = (c[:, None] / c[None, :]) / (dX + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    D2 = D @ D
    return x, D, D2

_CHEB_CACHE = {}
def get_cheb(N):
    if N not in _CHEB_CACHE:
        _CHEB_CACHE[N] = cheb_diff(N)
    return _CHEB_CACHE[N]

def build_angular_matrix(omega, a, m, x, D, D2):
    """Exact pole-cancelled s=-2 Kerr-AdS4 angular operator Lmat: (-Lmat) u = lam u."""
    ap = abs(m - 2) / 2.0
    am = abs(m + 2) / 2.0
    F = 1.0 - a**2 * x**2
    Dx = (1.0 - x**2) * F
    Dxp = -2.0 * x * (1.0 + a**2 - 2.0 * a**2 * x**2)
    Dxpp = -2.0 * (1.0 + a**2) + 12.0 * a**2 * x**2
    Khp = 2.0 * a * (omega - m * a) * x
    P_w = (am - ap) - (ap + am) * x
    Qm = (am - ap)**2 - m**2

    A = Dx
    B = Dxp + 2.0 * F * P_w
    C = (
        F * Qm
        + 2.0 * a * (m - 2.0 * x) * (omega + 2.0 * a * x)
        - a**2 * (omega + 2.0 * a * x)**2 * (1.0 - x**2) / F
        - (ap + am) * F
        - 2.0 * a**2 * x * P_w
        + 6.0 * a**2 * x**2
        + 4.0 * Khp
        + Dxpp
    )
    return np.diag(A) @ D2 + np.diag(B) @ D + np.diag(C)

def angular_eigenvalue(omega, a, ell, m, Nx=36, lam_guess=None, return_vec=False):
    """Return exact separation constant lam(omega) for (ell, m)."""
    x, D, D2 = get_cheb(Nx)
    Lmat = build_angular_matrix(omega, a, m, x, D, D2)
    if return_vec:
        vals, vecs = np.linalg.eig(-Lmat)
    else:
        vals = np.linalg.eigvals(-Lmat)
    if lam_guess is not None:
        idx = int(np.argmin(np.abs(vals - lam_guess)))
    else:
        k = ell - max(abs(m), 2)
        idx = int(np.argsort(np.real(vals))[k])
    if return_vec:
        return vals[idx], vecs[:, idx], x, D, D2
    return vals[idx]

def dias_santos_beta(omega, lam, a, m, sector='scalar'):
    """Exact Dias-Santos (1302.1580 / 1312.5323 Eqs. 2.20-2.22) Robin BC parameter (L=1)."""
    Xi = 1.0 - a**2
    wt = (omega - m * a) / Xi
    L0 = (
        2.0 * a**2 * (lam - 6.0)
        - 8.0 * (lam + 1.0) * wt**2 * Xi**2
        + 8.0 * wt**4 * Xi**4
        + lam * (lam + 2.0)
        - 4.0 * Xi**2 * a * wt * (5.0 * (m - a * wt) + 2.0 * a * wt)
    )
    L1 = (
        4.0 * a**4 * (lam - 6.0)**2
        + lam**2 * (lam + 2.0)**2
        + 48.0 * (lam + 6.0) * a**3 * Xi**2 * wt * (m - a * wt)
        + 8.0 * lam * (5.0 * lam + 6.0) * (m - a * wt) * Xi**2 * a * wt
        + 4.0 * a**2 * (
            lam * (-12.0 + (lam - 4.0) * lam + 24.0 * (m - a * wt)**2 * Xi**2)
            + 12.0 * Xi**2 * wt**2 * (2.0 * lam + 3.0 * (m - a * wt)**2 * Xi**2)
        )
    )
    L2 = 4.0 * Xi * (2.0 * a * m + wt * (2.0 + lam - 2.0 * wt**2 * Xi**2))
    sqL1 = np.sqrt(L1 + 0j)
    if sector == 'scalar':
        return (L0 - sqL1) / L2
    elif sector == 'vector':
        return (L0 + sqL1) / L2
    raise ValueError("sector must be 'scalar' or 'vector'")

def build_radial_matrix(omega, lam, rp, a, m, sector, Nz=50):
    """Exact pole-cancelled s=-2 radial Teukolsky operator on z = r_+/r in [0, 1]."""
    x_c, D_x, D2_x = get_cheb(Nz)
    z = 0.5 * (1.0 - x_c)
    Dz = -2.0 * D_x
    D2z = 4.0 * D2_x

    M_bh = (rp**2 + a**2) * (1.0 + rp**2) / (2.0 * rp)
    Omega_h = a * (1.0 + rp**2) / (rp**2 + a**2)
    T_h = (3.0 * rp**4 + rp**2 * (1.0 + a**2) - a**2) / (4.0 * np.pi * rp * (rp**2 + a**2))
    varpi = (omega - m * Omega_h) / (4.0 * np.pi * T_h)
    gam = 1.0 - 1j * varpi

    c2 = (1.0 + a**2 + rp**2) / rp**2
    c3 = -a**2 / rp**4
    Phat = 1.0 + z + c2 * z**2 + c3 * z**3
    Phatp = 1.0 + 2.0 * c2 * z + 3.0 * c3 * z**2
    D_z = (1.0 - z) * Phat

    k0 = (m * a - omega) / rp
    k2 = a * (m - a * omega) / rp**3
    d2 = 2.0 * (1.0 + a**2) / rp**2
    d3 = -2.0 * M_bh / rp**3
    g2 = -1j * d2
    g3 = k2 - 1j * d3

    p_QD = np.array([(1.0 + a**2) / rp**2, -2.0 * M_bh / rp**3, a**2 / rp**4], dtype=complex)
    p_16 = np.array([16.0, 8j * k0], dtype=complex)
    p_HG = np.array([
        k0**2 - 8j * g2,
        2.0 * k0 * g2 - 8j * g3,
        g2**2 + 2.0 * k0 * g3,
        2.0 * g2 * g3,
        g3**2
    ], dtype=complex)
    p_Num = np.convolve(p_16, p_QD)
    p_Num_full = np.zeros(7, dtype=complex)
    p_Num_full[:len(p_Num)] += p_Num
    p_Num_full[:len(p_HG)] += p_HG

    p_Phat = np.array([1.0, 1.0, c2, c3], dtype=complex)
    p_Phat2 = np.convolve(p_Phat, p_Phat)
    p_Total = p_Num_full + (gam**2) * p_Phat2
    q_poly = np.cumsum(p_Total[:-1])
    quot = np.zeros_like(z, dtype=complex)
    for coeff in q_poly[::-1]:
        quot = quot * z + coeff

    A_r = D_z
    B_r = -(1.0 + 2.0 * gam) * Phat + (1.0 - z) * Phatp
    C_r = (
        quot / Phat
        - gam * Phatp
        - (2.0 * M_bh / rp**3) * z
        + (2.0 * a**2 / rp**4) * z**2
        + (2.0 * (1.0 + a**2) - lam) / rp**2
    )

    M = np.diag(A_r) @ D2z + np.diag(B_r) @ Dz + np.diag(C_r)
    beta = dias_santos_beta(omega, lam, a, m, sector=sector)
    M[0, :] = Dz[0, :]
    M[0, 0] -= (gam + 1j * beta / rp)
    return M, z

def solve_qnm(rp, a, ell, m, sector, omega_init, Nz=52, Nx=36, tol=1e-12, max_iter=30):
    """Coupled Newton-Raphson solver normalized at the AdS boundary q[0]=1."""
    lam = angular_eigenvalue(omega_init, a, ell, m, Nx=Nx)
    om = complex(omega_init)

    def residual(w, lam_hint):
        lam_w = angular_eigenvalue(w, a, ell, m, Nx=Nx, lam_guess=lam_hint)
        M, _ = build_radial_matrix(w, lam_w, rp, a, m, sector, Nz=Nz)
        q_rest = solve(M[1:, 1:], -M[1:, 0])
        q = np.concatenate(([1.0 + 0j], q_rest))
        g = M[0, :] @ q
        return g, lam_w, q

    g, lam, q = residual(om, lam)
    for _ in range(max_iter):
        if abs(g) < tol:
            break
        dw = max(1e-7 * abs(om), 1e-8)
        g2, _, _ = residual(om + dw, lam)
        dg = (g2 - g) / dw
        step = -g / dg
        if abs(step) > 0.5:
            step *= 0.5 / abs(step)
        om = om + step
        g, lam, q = residual(om, lam)
        if abs(step) < tol:
            break
    return om, lam, abs(g), q

def raw_chambers_moss_residuals(rp, a, ell, m, sector, om, lam, q, Nz, Nx):
    """Check raw Chambers-Moss angular & radial ODEs (1312.5323 Eqs. 2.11-2.12) directly."""
    _, u, x, D_x, _ = angular_eigenvalue(om, a, ell, m, Nx=Nx, lam_guess=lam, return_vec=True)
    ap = abs(m - 2) / 2.0
    am = abs(m + 2) / 2.0
    w_fac = (1.0 - x)**ap * (1.0 + x)**am
    S = w_fac * u
    Sp = D_x @ S
    F = 1.0 - a**2 * x**2
    Dx = (1.0 - x**2) * F
    Dxpp = -2.0 * (1.0 + a**2) + 12.0 * a**2 * x**2
    d_DxSp = D_x @ (Dx * Sp)
    sl_a = slice(2, -2)
    xi = x[sl_a]
    Fi = F[sl_a]
    res_ang = d_DxSp[sl_a] + (
        -Fi * (m - 2.0 * xi)**2 / (1.0 - xi**2)
        - a**2 * (om + 2.0 * a * xi)**2 * (1.0 - xi**2) / Fi
        + 2.0 * a * (m - 2.0 * xi) * (om + 2.0 * a * xi)
        + 8.0 * a * (om - m * a) * xi
        + 6.0 * a**2 * xi**2
        + Dxpp[sl_a]
        + lam
    ) * S[sl_a]
    ang_err = np.max(np.abs(res_ang)) / np.max(np.abs(S[sl_a]))

    # Radial Teukolsky ODE for R_Teuk = Delta_r * R_CM^{(-2)} = (Delta_r/r)*(1-z)^(1-i varpi)*q(z)
    xc, Dx_z, _ = get_cheb(Nz)
    z = 0.5 * (1.0 - xc)
    Dz = -2.0 * Dx_z
    M_bh = (rp**2 + a**2) * (1.0 + rp**2) / (2.0 * rp)
    Om_h = a * (1.0 + rp**2) / (rp**2 + a**2)
    T_h = (3.0 * rp**4 + rp**2 * (1.0 + a**2) - a**2) / (4.0 * np.pi * rp * (rp**2 + a**2))
    varpi = (om - m * Om_h) / (4.0 * np.pi * T_h)
    gam = 1.0 - 1j * varpi

    sl = slice(2, -2)
    zs = z[sl]
    r = rp / zs
    Dr = (r**2 + a**2) * (1.0 + r**2) - 2.0 * M_bh * r
    Drp = 4.0 * r**3 + 2.0 * (1.0 + a**2) * r - 2.0 * M_bh
    Kr = (m * a - om) * r**2 + a * (m - a * om)

    qp = Dz @ q
    qpp = (Dz @ Dz) @ q
    c2 = (1.0 + a**2 + rp**2) / rp**2
    c3 = -a**2 / rp**4
    P = 1.0 + zs + c2 * zs**2 + c3 * zs**3
    Pp = 1.0 + 2.0 * c2 * zs + 3.0 * c3 * zs**2
    Ppp = 2.0 * c2 + 6.0 * c3 * zs
    H = (rp**3 / zs**3) * (1.0 - zs)**(1.0 + gam) * P
    hlp = Pp / P - (1.0 + gam) / (1.0 - zs) - 3.0 / zs
    hlpp = (Ppp * P - Pp**2) / P**2 - (1.0 + gam) / (1.0 - zs)**2 + 3.0 / zs**2
    R_teuk = H * q[sl]
    R_z = H * (qp[sl] + hlp * q[sl])
    R_zz = H * (qpp[sl] + 2.0 * hlp * qp[sl] + (hlp**2 + hlpp) * q[sl])
    R_r = -(zs**2 / rp) * R_z
    R_rr = (zs**4 / rp**2) * R_zz + (2.0 * zs**3 / rp**2) * R_z
    V_teuk = (Kr**2 - 2j * Drp * Kr) / Dr + 8j * (m * a - om) * r + 6.0 * r**2 - lam
    res_rad = Dr * R_rr - Drp * R_r + V_teuk * R_teuk
    rad_err = np.max(np.abs(res_rad)) / np.max(np.abs(V_teuk * R_teuk))
    return ang_err, rad_err

def b_wkb(rp, a, w):
    """Exact WKB tunneling exponent b(r_+, a; w) = 2 int_{r_B}^{r_A} sqrt(-Q)/Delta_r dr."""
    Xi = 1.0 - a * a
    M = 0.5 * (rp * rp + a * a) * (1.0 + rp * rp) / rp
    Om_H = a * (1.0 + rp * rp) / (rp * rp + a * a)
    if abs(w - 1.0) < 1e-13:
        rB = 2.0 * M / (1.0 + a)**2
        def f(t):
            r = rB + t * t
            Dr = (r * r + a * a) * (1.0 + r * r) - 2.0 * M * r
            return 4.0 * Xi * np.sqrt(r) * t * t / Dr
        val, _ = quad(f, 0.0, np.inf, epsabs=1e-13, epsrel=1e-13, limit=200)
        return val
    c3 = Xi * (w * w - 1.0)
    if abs(w - Om_H) < 1e-13:
        Drp = (3.0 * rp**4 + (1.0 + a * a) * rp * rp - a * a) / rp
        Ppr = -(1.0 - a * w)**2 * Drp / rp
        s_val = -Ppr / c3
        uA = 2.0 * s_val / (3.0 * rp + np.sqrt(9.0 * rp * rp + 4.0 * s_val))
        u_neg = -(3.0 * rp + uA)
        def integrand(th):
            s2 = np.sin(th)**2
            c2 = np.cos(th)**2
            u = uA * s2
            r = rp + u
            D1 = Drp + (6.0 * rp * rp + 1.0 + a * a) * u + 4.0 * rp * u * u + u**3
            return 4.0 * uA * c2 * np.sqrt(r * c3 * (u - u_neg)) / D1
        val, _ = quad(integrand, 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13, limit=200)
        return val
    c1 = -Xi * (1.0 - a * a * w * w)
    c0 = 2.0 * M * (1.0 - a * w)**2
    rts = np.roots([c3, 0.0, c1, c0])
    pos = sorted([r.real for r in rts if abs(r.imag) < 1e-11 and r.real > rp * (1.0 - 1e-10)])
    if len(pos) < 2:
        return 0.0
    rB, rA = pos[0], pos[1]
    r_neg = -(rA + rB)
    def integrand(th):
        r = rB + (rA - rB) * np.sin(th)**2
        Dr = (r * r + a * a) * (1.0 + r * r) - 2.0 * M * r
        return 4.0 * np.sqrt(r * c3 * (r - r_neg)) * (rA - rB)**2 * (np.sin(th) * np.cos(th))**2 / Dr
    val, _ = quad(integrand, 0.0, 0.5 * np.pi, epsabs=1e-13, epsrel=1e-13, limit=200)
    return val

def b_core(a):
    """Exact WKB tunneling exponent on the Omega_H L = 1 curve (r_+ = sqrt(a), w = 1)."""
    Xi = 1.0 - a * a
    sa = np.sqrt(a)
    val, _ = quad(
        lambda t: 4.0 * Xi * np.sqrt(sa + t * t) / (
            (sa + t * t)**3 + sa * (sa + t * t)**2 + (1.0 + a + a * a) * (sa + t * t) - a**1.5
        ),
        0.0, np.inf, epsabs=1e-13, epsrel=1e-13, limit=200
    )
    return val

def b_ext_closed(rp):
    """Exact closed-form NHEK-AdS4 extremal tunneling exponent (0 < r_+ < 1/sqrt(3))."""
    return np.pi * (1.0 - 3.0 * rp * rp) * np.sqrt(1.0 - rp * rp) / (
        2.0 * np.sqrt(1.0 + 3.0 * rp * rp) + np.sqrt(3.0) * (1.0 + rp * rp)
    )

def C_grav_abs(beta):
    """Exact |C_grav(beta)| = sum_{k>=1} 1 / (4 k^2 sinh^2(k beta / 2))."""
    k = np.arange(1, 2000, dtype=float)
    x = np.exp(-beta)
    return float(np.sum((x**k) / (k * k * (1.0 - x**k)**2)))

def F_gas_cumul(alpha, beta):
    """Exact cumulative fraction of chiral graviton gas energy at l <= alpha * l_*."""
    k = np.arange(1, 2000, dtype=float)
    x = np.exp(-beta)
    w = (x**k) / (k * k * (1.0 - x**k)**2)
    return float(np.sum(w * (1.0 - (1.0 + k * alpha) * np.exp(-k * alpha))) / np.sum(w))

def alpha_quantile(q, beta):
    """Exact quantile multiplier alpha_q(beta) solving F_gas_cumul(alpha_q, beta) = q."""
    return brentq(lambda a: F_gas_cumul(a, beta) - q, 1e-8, 50.0, xtol=1e-13)

def mean_scaled_l(beta):
    """Exact mean <l> / l_* of the equilibrium chiral graviton gas energy distribution."""
    k = np.arange(1, 2000, dtype=float)
    x = np.exp(-beta)
    w2 = (x**k) / (k * k * (1.0 - x**k)**2)
    w3 = (x**k) / (k**3 * (1.0 - x**k)**2)
    return float(2.0 * np.sum(w3) / np.sum(w2))

def rp_a_from_Rp_Om(Rp, Om):
    a = (Rp * Rp * Om) / (1.0 + Rp * Rp)
    rp = np.sqrt(Rp * Rp * (1.0 - a * a) - a * a)
    return rp, a


# ==============================================================================
# MAIN VERIFICATION SUITE
# ==============================================================================

def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-001683 VERIFICATION SUITE: Kerr-AdS4 Superradiant Instability & Cascade")
    print("=" * 78)

    # --------------------------------------------------------------------------
    # SECTION 1: Closed-Form Reformulation of Kim et al. Sec. 3.2 & Theorems 1-2
    # --------------------------------------------------------------------------
    print("\n[1] THERMODYNAMICS: KIM ET AL. REFORMULATION & ANALYTIC THEOREMS 1-2")
    rng = np.random.default_rng(2026)

    # 1a. Closed-form algebraic reformulation of Kim et al. (2305.08922, Sec. 3.2)
    #     and exact physical Grey Galaxy existence domain (Delta eps_gas > 0 <=> |Om_H| > 1)
    max_id_err = 0.0
    max_s_ratio = 0.0
    n_sr, n_sub = 0, 0
    for _ in range(50000):
        rp = 10.0**rng.uniform(-2.5, 1.5)
        a_max = min(0.9999, a_ext_of_rp(rp)) if rp < 1.0 / np.sqrt(3.0) else 0.9999
        a = rng.uniform(-a_max, a_max)
        eps, j, s, Om, Th, _ = bh_thermo(rp, a)
        tau = eps - abs(j)
        lhs = 4.0 * tau * tau - s * (s + 1.0)
        rhs = ((rp * rp + a * a) * (1.0 + rp * rp) /
               (rp * rp * (1.0 - abs(a))**2 * (1.0 + abs(a))**4)) * (rp * rp - abs(a))**2
        rel = abs(lhs - rhs) / (4.0 * tau * tau + s * (s + 1.0))
        if rel > max_id_err:
            max_id_err = rel
        ratio = s / s_gg_of_tau(tau)
        if ratio > max_s_ratio:
            max_s_ratio = ratio
        assert s <= s_gg_of_tau(tau) * (1.0 + 1e-13)
        _, _, eps_sr, _, _ = gg_core_from_tau(tau)
        if abs(Om) > 1.0 + 1e-12:
            assert eps > eps_sr
            n_sr += 1
        elif abs(Om) < 1.0 - 1e-12:
            assert eps < eps_sr
            n_sub += 1
    print("  1a. Closed-form algebraic reformulation of Kim et al. (2305.08922, Sec. 3.2):")
    print(f"      50,000 random BHs ({n_sr} with |Om|>1, {n_sub} with |Om|<1): max rel err = {max_id_err:.2e}, max s_BH/s_GG = {max_s_ratio:.12f}")
    print("      Physical GG domain check (Delta eps_gas > 0 iff |Om_H| > 1): 0 violations")
    assert max_id_err < 1e-11
    assert max_s_ratio <= 1.0 + 1e-12

    # 1b. Theorem 1: Analytic multi-BH no-fragmentation (k=2..4) & single-BH + strict hair
    max_frag_ratio = 0.0
    for _ in range(10000):
        k_bh = int(rng.integers(2, 5))
        s_sum = 0.0
        e_sum = 0.0
        j_sum = 0.0
        for _ in range(k_bh):
            rp = 10.0**rng.uniform(-1.5, 0.8)
            a_max = min(0.999, a_ext_of_rp(rp)) if rp < 1.0 / np.sqrt(3.0) else 0.999
            a = rng.uniform(-a_max, a_max)
            e, j, s, _, _, _ = bh_thermo(rp, a)
            s_sum += s
            e_sum += e
            j_sum += j
        j_ext = rng.uniform(-1.0, 1.0)
        e_ext = abs(j_ext) + rng.uniform(0.0, 0.5)
        tau_tot = (e_sum + e_ext) - abs(j_sum + j_ext)
        ratio = s_sum / s_gg_of_tau(tau_tot)
        if ratio > max_frag_ratio:
            max_frag_ratio = ratio
        assert s_sum < s_gg_of_tau(tau_tot)
    # Also test k=1 BH + strict finite-frequency hair (including sub-extremal total charges)
    max_hair_ratio = 0.0
    n_subext = 0
    for _ in range(5000):
        rp = 10.0**rng.uniform(-1.5, 0.5)
        a_max = min(0.995, a_ext_of_rp(rp)) if rp < 1.0 / np.sqrt(3.0) else 0.995
        a = rng.uniform(-a_max, a_max)
        e1, j1, s1, _, _, _ = bh_thermo(rp, a)
        j_ext = rng.uniform(0.05, 2.0) * (1.0 if a >= 0 else -1.0)
        e_ext = abs(j_ext) * rng.uniform(1.01, 1.50)
        etot, jtot = e1 + e_ext, j1 + j_ext
        if bh_from_ej(etot, jtot) is None:
            n_subext += 1
        r = s1 / s_gg_of_tau(etot - abs(jtot))
        if r > max_hair_ratio:
            max_hair_ratio = r
        assert r < 1.0
    print("  1b. Theorem 1 (Analytic multi-BH no-fragmentation & non-interacting hair dominance):")
    print(f"      10,000 multi-BH trials (k=2..4 + hair): max (sum s_BH)/s_GG = {max_frag_ratio:.10f} < 1 (0 violations)")
    print(f"      5,000 single-BH + strict hair trials ({n_subext} in sub-extremal wedge): max s_BH/s_GG = {max_hair_ratio:.10f} < 1")

    # 1c. Audit of arXiv:2305.08922 Eq. (6.11)
    e_big, j_big, s_big, _, _, _ = bh_thermo(12.0, 0.15)
    _, _, s_sum_big, om_sum_big, _ = bh_from_ej(2.0 * e_big, 2.0 * j_big)
    ratio_big = (2.0 * s_big) / s_sum_big
    print("  1c. Audit of 2305.08922 Eq. (6.11):")
    print(f"      Large-BH regime (Om12={om_sum_big:.4f}<1): 2*s_BH/s_BH(2e,2j) = {ratio_big:.6f} > 1 (violated, approaches 2^(1/3)=1.2599)")
    assert ratio_big > 1.24

    n_sr_pairs = 0
    max_sr_611 = 0.0
    for _ in range(30000):
        a1 = rng.uniform(0.01, 0.995)
        rp1_e = rp_ext_of_a(a1)
        rp1 = rp1_e + (np.sqrt(a1) * 1.2 - rp1_e) * rng.uniform(0.0, 1.0)**2
        a2 = rng.uniform(0.01, 0.995)
        rp2_e = rp_ext_of_a(a2)
        rp2 = rp2_e + (np.sqrt(a2) * 1.2 - rp2_e) * rng.uniform(0.0, 1.0)**2
        e1, j1, s1, _, _, _ = bh_thermo(rp1, a1)
        e2, j2, s2, _, _, _ = bh_thermo(rp2, a2)
        res = bh_from_ej(e1 + e2, j1 + j2)
        if res is None or res[3] < 1.0:
            continue
        n_sr_pairs += 1
        r = (s1 + s2) / res[2]
        if r > max_sr_611:
            max_sr_611 = r
        assert r < 1.0
    print(f"      Superradiant regime (Om12>=1, {n_sr_pairs} legal pairs): max (s1+s2)/s12 = {max_sr_611:.8f} < 1 (0 violations)")

    # 1d. Theorem 2: Exact microcanonical Hessian jump & C_J sign flip across Omega_H L = 1
    def beta_over_pi_fixed_j(eps, j):
        res = bh_from_ej(eps, j)
        rp, a = res[0], res[1]
        return 4.0 * rp * (rp * rp + a * a) / (3.0 * rp**4 + (1.0 + a * a) * rp * rp - a * a)

    max_hess_err = 0.0
    for a in [0.02, 0.05, 0.10, 0.25, 0.50, 0.80, 0.95]:
        eps, j, _, _, _, _ = bh_thermo(np.sqrt(a), a)
        h = 1e-7 * eps
        d2_num = (beta_over_pi_fixed_j(eps + h, j) - beta_over_pi_fixed_j(eps - h, j)) / (2.0 * h)
        d2_bh = 8.0 * (1.0 - a) * (1.0 - 11.0 * a - 5.0 * a * a - a**3) / (1.0 + a)**3
        d2_gg = 8.0 * (1.0 - a)**3 / (1.0 + a)**3
        jump = 8.0 * a * (1.0 - a) * (3.0 + a)**2 / (1.0 + a)**3
        assert abs((d2_gg - d2_bh) - jump) < 1e-14
        rel = abs(d2_bh - d2_num) / abs(d2_bh)
        max_hess_err = max(max_hess_err, rel)
    a_c = brentq(lambda a: 1.0 - 11.0 * a - 5.0 * a * a - a**3, 0.0, 1.0, xtol=1e-15)
    Rp_c = np.sqrt(a_c / (1.0 - a_c))
    print(f"  1d. Theorem 2 (Exact microcanonical Hessian jump across Omega_H L = 1): max rel err = {max_hess_err:.2e}")
    print(f"      C_J^BH sign-flip point on Omega_H=1: a_c = {a_c:.12f}, R_+c = {Rp_c:.10f}")
    assert max_hess_err < 1e-7
    assert abs(a_c - 0.087378025384153) < 1e-12

    # --------------------------------------------------------------------------
    # SECTION 2: Exact s=-2 Teukolsky Solver Residuals & Literature Benchmarks
    # --------------------------------------------------------------------------
    print("\n[2] EXACT s=-2 KERR-AdS4 TEUKOLSKY SOLVER: ODE RESIDUALS & BENCHMARKS")

    # 2a. Raw Chambers-Moss ODE residuals
    om_cm, lam_cm, res_cm, q_cm = solve_qnm(0.445, 0.589, 2, 2, 'scalar', 2.09 + 0.02j, Nz=60, Nx=36)
    ang_err, rad_err = raw_chambers_moss_residuals(0.445, 0.589, 2, 2, 'scalar', om_cm, lam_cm, q_cm, 60, 36)
    print("  2a. Direct raw Chambers-Moss ODE check (rp=0.445, a=0.589, l=m=2 scalar):")
    print(f"      omega = {om_cm.real:.8f}{om_cm.imag:+.8f}i | ang_err = {ang_err:.2e} | rad_err = {rad_err:.2e}")
    assert ang_err < 1e-11 and rad_err < 1e-12

    # 2b. Small-BH AdS4 limit (rp=0.05) & Schw-AdS4 (rp=1, l=2) scalar & vector benchmarks
    om_ads_s, _, _, _ = solve_qnm(0.05, 0.0, 2, 2, 'scalar', 2.95 - 1e-7j, Nz=80, Nx=24)
    om_ads_v, _, _, _ = solve_qnm(0.05, 0.0, 2, 2, 'vector', 3.93 - 1e-7j, Nz=80, Nx=24)
    om_sch_s, _, _, _ = solve_qnm(1.0, 0.0, 2, 2, 'scalar', 2.156 - 0.285j, Nz=50, Nx=24)
    om_sch_v, _, _, _ = solve_qnm(1.0, 0.0, 2, 2, 'vector', 3.033 - 2.404j, Nz=50, Nx=24)
    print(f"  2b. Small-BH AdS4 limit (rp=0.05, l=2): scalar = {om_ads_s.real:.6f} (AdS: 3), vector = {om_ads_v.real:.6f} (AdS: 4)")
    print(f"      Schw-AdS4 (rp=1, l=2 scalar): {om_sch_s.real:.8f}{om_sch_s.imag:+.8f}i (Michalogiorgakis-Pufu 0612065 Table 1: 2.156-0.285i)")
    print(f"      Schw-AdS4 (rp=1, l=2 vector): {om_sch_v.real:.8f}{om_sch_v.imag:+.8f}i (Cardoso-Lemos 0105103 Table 3: 3.033-2.404i)")
    assert abs(om_ads_s.real - 2.94941) < 1e-4 and abs(om_ads_v.real - 3.92881) < 1e-4
    assert abs(om_sch_s - (2.15571516 - 0.28549650j)) < 1e-6
    assert abs(om_sch_v - (3.03311419 - 2.40423430j)) < 1e-6

    # 2c. Cardoso et al. (1312.5323, Eqs. 4.7 & 4.10) peak growth rates
    om_cs = om_cm
    wt_cs = (om_cs - 2.0 * 0.589) / (1.0 - 0.589**2)
    om_cv, _, _, _ = solve_qnm(0.325, 0.386, 2, 2, 'vector', 3.04 + 0.05j, Nz=55, Nx=36)
    wt_cv = (om_cv - 2.0 * 0.386) / (1.0 - 0.386**2)
    print("  2c. Cardoso et al. (1312.5323, Eqs. 4.7 & 4.10) peaks (boundary omega vs rotating tilde_omega):")
    print(f"      Scalar (0.445,0.589): omega={om_cs.real:.5f}{om_cs.imag:+.5f}i | tilde_omega={wt_cs.real:.5f}{wt_cs.imag:+.5f}i (pub ~1.397+0.032i)")
    print(f"      Vector (0.325,0.386): omega={om_cv.real:.5f}{om_cv.imag:+.5f}i | tilde_omega={wt_cv.real:.5f}{wt_cv.imag:+.5f}i (pub ~2.667+0.058i)")
    assert abs(wt_cs.real - 1.397) < 0.01 and abs(wt_cs.imag - 0.032) < 0.002
    assert abs(wt_cv.real - 2.667) < 0.01 and abs(wt_cv.imag - 0.058) < 0.002

    # 2d. Chesler-Lowe (1801.09711) Table I (all 6 modes) & Chesler (2109.06901) initial BH
    E_cl, J_cl = 0.2783, 0.06350
    rp_cl, a_cl, _, _, _ = bh_from_ej(E_cl, J_cl)
    print(f"  2d. Chesler-Lowe (1801.09711) Table I (rp={rp_cl:.6f}, a={a_cl:.6f}):")
    table1 = [
        ('F122', 2, 'scalar', 2.52 + 0.00424j),
        ('F222', 2, 'vector', 3.38 + 0.0225j),
        ('F133', 3, 'scalar', 3.74 + 0.000218j),
        ('F233', 3, 'vector', 4.55 + 0.00136j),
        ('F144', 4, 'scalar', 4.83 + 0.0000108j),
        ('F244', 4, 'vector', 5.64 + 0.0000710j),
    ]
    for lbl, mv, sec, pub in table1:
        om, _, res, _ = solve_qnm(rp_cl, a_cl, mv, mv, sec, pub, Nz=56, Nx=36)
        rel_re = abs(om.real - pub.real) / pub.real
        rel_im = abs(om.imag - pub.imag) / pub.imag
        print(f"      {lbl}: calc = {om.real:.6f}{om.imag:+.7f}i | pub = {pub.real:.2f}{pub.imag:+.7f}i | res={res:.1e}")
        assert rel_re < 0.005 and rel_im < 0.02 and res < 1e-10

    a_c21, M_c21 = 0.2177, 0.2375
    rp_c21 = brentq(lambda r: (r * r + a_c21**2) * (1.0 + r * r) - 2.0 * M_c21 * r,
                    rp_ext_of_a(a_c21), 2.0, xtol=1e-14)
    om_c21, _, res_c21, _ = solve_qnm(rp_c21, a_c21, 2, 2, 'vector', 3.41 + 0.02j, Nz=56, Nx=36)
    print(f"      Chesler (2109.06901) F222: calc = {om_c21.real:.6f}{om_c21.imag:+.6f}i | pub = 3.41+0.020i | res={res_c21:.1e}")
    assert abs(om_c21.real - 3.41) < 0.01 and abs(om_c21.imag - 0.020) < 0.001

    # --------------------------------------------------------------------------
    # SECTION 3: Exact Large-m Eikonal/WKB Theory, Gas Quantiles & Heuristic Estimates
    # --------------------------------------------------------------------------
    print("\n[3] EXACT LARGE-m EIKONAL/WKB THEORY, CHIRAL GAS DISTRIBUTION & HEURISTIC ESTIMATES")

    # 3a. Equatorial spin-weighted spheroidal eigenvalue asymptotic check (k=0 and k=1)
    a_t, w_t = 0.6, 1.15
    Xi_t = 1.0 - a_t * a_t
    sq_t = np.sqrt(Xi_t * (1.0 - a_t**2 * w_t**2))
    print(f"  3a. Equatorial spheroidal eigenvalue lam - [(m-a*om)^2 + (2k+1)m*sqrt(Xi(1-a^2 w^2))] (a={a_t}, w={w_t}):")
    diffs_k0 = []
    for mv in [16, 32, 48, 64]:
        om_v = mv * w_t
        lam0 = angular_eigenvalue(om_v, a_t, mv, mv, Nx=max(56, mv + 16)).real
        lam1 = angular_eigenvalue(om_v, a_t, mv + 1, mv, Nx=max(56, mv + 16)).real
        lam0_asy = (mv - a_t * om_v)**2 + mv * sq_t
        lam1_asy = (mv - a_t * om_v)**2 + 3.0 * mv * sq_t
        diffs_k0.append(lam0 - lam0_asy)
        print(f"      m={mv:2d}: k=0 res={lam0 - lam0_asy:+9.5f} (res/m={(lam0-lam0_asy)/mv:+.4f}) | "
              f"k=1 res={lam1 - lam1_asy:+9.5f} | (lam1-lam0)/(2m)={(lam1-lam0)/(2*mv):.5f} (asy {sq_t:.5f})")
    assert abs(diffs_k0[-1] - diffs_k0[-2]) < 0.25 and abs(diffs_k0[-1]) / 64.0 < 0.20

    # 3b. Exact b_core(a) asymptotics (a->0 and a->1)
    C1, _ = quad(lambda t: 8.0 * np.sqrt(1.0 + t * t) / (t**6 + 4.0 * t**4 + 8.0 * t**2 + 4.0),
                 0.0, np.inf, epsabs=1e-13, epsrel=1e-13)
    b_small = b_core(1e-6)
    b_small_asy = np.log(16.0 / 1e-6)
    b_large = b_core(1.0 - 1e-4)
    b_large_asy = C1 * 1e-4
    print("  3b. Exact b_core(a) asymptotics:")
    print(f"      a=1e-6: b_core={b_small:.8f} vs ln(16/a)={b_small_asy:.8f} (diff={b_small-b_small_asy:+.2e})")
    print(f"      a=1-1e-4: b_core/(1-a)={b_large/1e-4:.8f} vs C1={C1:.8f} (rel err={abs(b_large-b_large_asy)/b_large_asy:.2e})")
    assert abs(b_small - b_small_asy) < 5e-3
    assert abs(b_large - b_large_asy) / b_large_asy < 2e-4

    # 3c. Exact closed-form extremal NHEK-AdS4 tunneling exponent b_ext(rp)
    max_bext_err = 0.0
    max_alpha_err = 0.0
    for rp_t in [0.001, 0.1, 0.3, 0.5, 0.57]:
        a_e = a_ext_of_rp(rp_t)
        Om_e = a_e * (1.0 + rp_t**2) / (rp_t**2 + a_e**2)
        c3_e = (1.0 - a_e**2) * (Om_e**2 - 1.0)
        alpha_raw = (6.0 * rp_t**2 + 1.0 + a_e**2) * (1.0 - a_e * Om_e)**2 / (3.0 * rp_t**2 * c3_e)
        alpha_cl = (1.0 + 6.0 * rp_t**2 - 3.0 * rp_t**4) / (3.0 * (1.0 + rp_t**2)**2)
        max_alpha_err = max(max_alpha_err, abs(alpha_raw - alpha_cl))

        a_near = a_e * (1.0 - 1e-10)
        Om_near = a_near * (1.0 + rp_t**2) / (rp_t**2 + a_near**2)
        b_num = b_wkb(rp_t, a_near, Om_near)
        b_ex = b_ext_closed(rp_t)
        rel = abs(b_num - b_ex) / b_ex
        max_bext_err = max(max_bext_err, rel)
    b_nhek_flat = np.pi * (2.0 - np.sqrt(3.0))
    print("  3c. Closed-form extremal b_ext(r_+) vs numerical NHEK limit (T_h->0+):")
    print(f"      intermediate alpha identity max err = {max_alpha_err:.2e}, b_ext max rel err = {max_bext_err:.2e}")
    print(f"      b_ext(0+) = pi(2-sqrt(3)) = {b_nhek_flat:.10f}, b_ext(0.3) = {b_ext_closed(0.3):.10f}")
    assert max_alpha_err < 1e-13 and max_bext_err < 1e-8

    # 3d. Exact single-sum C_grav(beta), exact cumulative chiral-gas distribution F_beta(alpha),
    #     quantiles alpha_q(beta), and convention-dependent heuristic linear-WKB timescale exponents
    c_double = 0.0
    for D_dim in (1, 2):
        for n in range(25):
            for a_idx in range(40):
                z = np.exp(-2.0 * np.pi * (D_dim + 2 * n + a_idx))
                if z < 1e-18:
                    break
                ks = np.arange(1, 30, dtype=float)
                c_double += float(np.sum((z**ks) / (ks * ks)))
    Cg_2pi = C_grav_abs(2.0 * np.pi)
    assert abs(c_double - Cg_2pi) < 1e-15

    # Cross-check F_gas_cumul(alpha, beta) against direct numerical quadrature of u * rho_beta(u)
    def rho_direct(u, beta):
        # Sum over Delta in {1,2}, n>=0, a>=0 of 1/(exp(beta*(Delta+2n+a)+u) - 1)
        tot = 0.0
        for D_dim in (1, 2):
            for n in range(30):
                for a_idx in range(60):
                    arg = beta * (D_dim + 2 * n + a_idx) + u
                    if arg > 50.0:
                        break
                    tot += 1.0 / np.expm1(arg)
        return tot

    F_num_chk, _ = quad(lambda u: u * rho_direct(u, 2.0 * np.pi), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)
    F_num_chk /= Cg_2pi
    F_2pi_1 = F_gas_cumul(1.0, 2.0 * np.pi)
    assert abs(F_num_chk - F_2pi_1) < 1e-12

    C_scale_sup = C1 * np.sqrt((3.0 * np.sqrt(3.0) - 4.0) / (8.0 * Cg_2pi))
    # Chesler 2021 BH
    eps_c21, j_c21, _, _, _, _ = bh_thermo(rp_c21, a_c21)
    tau_c21 = eps_c21 - j_c21
    _, a_gg_c21, eps_gg_c21, _, beta_sr_c21 = gg_core_from_tau(tau_c21)
    C_scale_c21 = b_core(a_gg_c21) * np.sqrt((eps_c21 - eps_gg_c21) / C_grav_abs(beta_sr_c21))

    # Monotonicity scan of C_scale along extremal curve (100 points from a_ext=1e-3 to 1-1e-4)
    a_ext_scan = np.unique(np.concatenate([
        np.geomspace(1e-3, 0.1, 20),
        np.linspace(0.1, 0.9, 50),
        1.0 - np.geomspace(0.1, 1e-4, 30),
    ]))
    c_scan = []
    for a_e in a_ext_scan:
        rp_e = rp_ext_of_a(a_e)
        ee, je, _, _, _, _ = bh_thermo(rp_e, a_e)
        _, agg, egg, _, bsr = gg_core_from_tau(ee - je)
        c_val = b_core(agg) * np.sqrt((ee - egg) / C_grav_abs(bsr))
        c_scan.append(c_val)
        assert c_val < C_scale_sup
    assert np.all(np.diff(c_scan) > 0.0)
    assert abs(c_scan[-1] - C_scale_sup) < 2e-7

    # Compute exact quantiles for beta = 2*pi, Chesler beta_SR, and beta -> 0+
    F_c21_1 = F_gas_cumul(1.0, beta_sr_c21)
    F_0_1 = F_gas_cumul(1.0, 0.01)
    F_k1_1 = 1.0 - 2.0 * np.exp(-1.0)
    a50_2pi, a90_2pi, a95_2pi, a99_2pi = [alpha_quantile(q, 2.0 * np.pi) for q in (0.50, 0.90, 0.95, 0.99)]
    a50_c21, a90_c21, a99_c21 = [alpha_quantile(q, beta_sr_c21) for q in (0.50, 0.90, 0.99)]
    print("  3d. Exact pure-gravity chiral gas distribution F_beta(alpha) & heuristic WKB exponents:")
    print(f"      C1 = {C1:.12f}, |C_grav(2*pi)| = {Cg_2pi:.12e}")
    print(f"      Gas energy fraction at l <= l_* (alpha=1): F_(2pi)(1) = {F_2pi_1:.6f} (pure k=1: {F_k1_1:.6f}),")
    print(f"        F_Chesler(1) = {F_c21_1:.6f} (beta_SR={beta_sr_c21:.6f}), F_(beta->0)(1) = {F_0_1:.6f}; <l>/l_* = {mean_scaled_l(2.0*np.pi):.6f} at 2pi")
    print(f"      Quantile multipliers at beta=2*pi: alpha_50={a50_2pi:.6f}, alpha_90={a90_2pi:.6f}, alpha_95={a95_2pi:.6f}, alpha_99={a99_2pi:.6f}")
    print(f"      Unit-scale (alpha=1, ~26.4% gas) heuristic exponent: Chesler={C_scale_c21:.6f}, Kerr-AdS4 sup={C_scale_sup:.10f} (max gas frac={1-4/(3*np.sqrt(3)):.6f})")
    print(f"      50%-energy quantile heuristic exponent: Chesler={a50_c21*C_scale_c21:.6f}, Kerr-AdS4 sup={a50_2pi*C_scale_sup:.6f}")
    print(f"      90%-energy quantile heuristic exponent: Chesler={a90_c21*C_scale_c21:.6f}, Kerr-AdS4 sup={a90_2pi*C_scale_sup:.6f}")
    print(f"      99%-energy quantile heuristic exponent: Chesler={a99_c21*C_scale_c21:.6f}, Kerr-AdS4 sup={a99_2pi*C_scale_sup:.6f}")
    print(f"      Extremal curve strict-monotonicity check ({len(a_ext_scan)} pts up to a_ext=0.9999): C_scale={c_scan[-1]:.10f} < sup")

    # --------------------------------------------------------------------------
    # SECTION 4: Radial-Overtone Exponential Dominance at Fixed Omega_H L > 1
    # --------------------------------------------------------------------------
    print("\n[4] RADIAL-OVERTONE EXPONENTIAL DOMINANCE AT rp=0.45, a=0.55 (Omega_H=1.309653)")
    rp_ov, a_ov = 0.45, 0.55
    Om_ov = a_ov * (1.0 + rp_ov**2) / (rp_ov**2 + a_ov**2)
    b1_ov = b_wkb(rp_ov, a_ov, 1.0)
    bOm_ov = b_wkb(rp_ov, a_ov, Om_ov)
    print(f"  Exact WKB exponents: b(w=1) = {b1_ov:.6f}, b(w=Om_H) = {bOm_ov:.6f} (ratio {b1_ov/bOm_ov:.3f}x)")

    overtone_cases = [
        (10, 0, 10.805 + 1.0e-5j, 2, 12.836 + 7.2e-4j),
        (14, 0, 14.872 + 1.1e-7j, 3, 18.063 + 8.0e-5j),
        (16, 0, 16.891 + 1.2e-8j, 4, 20.916 + 2.4e-5j),
        (18, 0, 18.904 + 1.2e-9j, 4, 23.266 + 1.0e-5j),
        (20, 0, 20.915 + 1.3e-10j, 5, 26.117 + 4.4e-6j),
    ]
    im_p0_map, im_best_map = {}, {}
    for mv, p0, g0, pb, gb in overtone_cases:
        Nz_use = 80 if mv >= 14 else 64
        om0, _, r0, _ = solve_qnm(rp_ov, a_ov, mv, mv, 'scalar', g0, Nz=Nz_use, Nx=44)
        omb, _, rb, _ = solve_qnm(rp_ov, a_ov, mv, mv, 'scalar', gb, Nz=Nz_use, Nx=44)
        gain = omb.imag / om0.imag
        im_p0_map[mv] = om0.imag
        im_best_map[mv] = omb.imag
        print(f"  m={mv:2d}: p=0: {om0.real:9.6f}{om0.imag:+.4e}i (w={om0.real/mv:.4f}) | "
              f"p*={pb}: {omb.real:9.6f}{omb.imag:+.4e}i (w={omb.real/mv:.4f}) | gain={gain:8.1f}x")
        assert r0 < 1e-10 and rb < 1e-10 and om0.imag > 0 and omb.imag > om0.imag
    slope_p0 = 0.5 * np.log(im_p0_map[18] / im_p0_map[20])
    slope_best = 0.25 * np.log(im_best_map[16] / im_best_map[20])
    print(f"  Empirical decay slopes: p=0 (m=18->20) = {slope_p0:.4f} (WKB b(1)={b1_ov:.4f}) | "
          f"p_* (m=16->20) = {slope_best:.4f} (WKB b(Om_H)={bOm_ov:.4f})")
    assert abs(slope_p0 - b1_ov) / b1_ov < 0.03
    assert abs(slope_best - bOm_ov) / bOm_ov < 0.12
    assert im_best_map[20] / im_p0_map[20] > 30000.0

    print("  Grid convergence check (Nz=60, 80, 100):")
    for mv, lbl, g in [(16, 'p=0', 16.890846 + 1.168e-8j), (16, 'p=4', 20.915634 + 2.405e-5j),
                       (20, 'p=0', 20.914822 + 1.348e-10j), (20, 'p=5', 26.117155 + 4.367e-6j)]:
        res_list = []
        for Nz_c in (60, 80, 100):
            omc, _, _, _ = solve_qnm(rp_ov, a_ov, mv, mv, 'scalar', g, Nz=Nz_c, Nx=48)
            res_list.append(omc)
        rd = abs(res_list[1].imag - res_list[2].imag) / abs(res_list[2].imag)
        print(f"    m={mv}, {lbl}: Nz=60:{res_list[0].imag:+.6e} | Nz=80:{res_list[1].imag:+.6e} | "
              f"Nz=100:{res_list[2].imag:+.6e} | rel_diff(80,100)={rd:.2e}")
        assert rd < 1.5e-3

    # --------------------------------------------------------------------------
    # SECTION 5: Effective-Core Model of Chesler (2109.06901) & Uncertainty Bands
    # --------------------------------------------------------------------------
    print("\n[5] EFFECTIVE-CORE MODEL OF CHESLER (2109.06901) & UNCERTAINTY PROPAGATION")
    eps0, j0, s0, Om0, _, _ = bh_thermo(rp_c21, a_c21)
    print(f"  Initial BH: rp0={rp_c21:.6f}, a0={a_c21:.6f}, Om0={Om0:.6f}, s0={s0:.6f}")

    def solve_core_at_Om(Om_t):
        rp_e = brentq(lambda r: np.sqrt((1.0 + 3.0 * r * r) * (1.0 - r * r)) / (2.0 * r) - Om_t,
                      1e-4, 1.0 / np.sqrt(3.0) - 1e-8)
        a_e = a_ext_of_rp(rp_e)
        rhs = eps0 - Om_t * j0
        def f_a(av):
            rp_v = np.sqrt(av * (1.0 - Om_t * av) / (Om_t - av))
            ev, jv, _, _, _, _ = bh_thermo(rp_v, av)
            return (ev - Om_t * jv) - rhs
        ac = brentq(f_a, 1e-6, a_e, xtol=1e-13)
        rpc = np.sqrt(ac * (1.0 - Om_t * ac) / (Om_t - ac))
        ec, jc, sc, _, _, _ = bh_thermo(rpc, ac)
        return rpc, ac, sc, 100.0 * (sc - s0) / s0

    # Stage-1/2 core sensitivity to Om_222 = 1.68 +/- 0.005
    rp_s1, a_s1, _, dA_s1 = solve_core_at_Om(1.68)
    om_s1_122, _, _, _ = solve_qnm(rp_s1, a_s1, 2, 2, 'scalar', 2.56 + 0.0022j, Nz=56, Nx=36)
    s1_rates = []
    for om1 in (1.675, 1.680, 1.685):
        r1, a1, _, _ = solve_core_at_Om(om1)
        o1, _, _, _ = solve_qnm(r1, a1, 2, 2, 'scalar', 2.56 + 0.0022j, Nz=56, Nx=36)
        s1_rates.append(o1.imag)
    print(f"  Stage-1/2 core (Om_222=1.68+/-0.005): rp={rp_s1:.6f}, a={a_s1:.6f}, dA/A0={dA_s1:+.2f}%")
    print(f"    Linear (1,2,2): omega = {om_s1_122.real:.6f}{om_s1_122.imag:+.6e}i (band [{s1_rates[0]:.3e}, {s1_rates[2]:.3e}]; Chesler NR ~2.2e-3)")
    assert abs(om_s1_122.imag - 0.002255) < 5e-5

    # Stage-2/3 core at Om_122 = 1.29 and full two-digit rounding uncertainty propagation
    rp_s2, a_s2, _, dA_s2 = solve_core_at_Om(1.29)
    dA_lo = solve_core_at_Om(1.295)[3]
    dA_hi = solve_core_at_Om(1.285)[3]
    print(f"  Stage-2/3 core (Om_122=1.29+/-0.005): rp={rp_s2:.6f}, a={a_s2:.6f}, dA/A0={dA_s2:+.2f}% (band [{dA_lo:+.2f}%, {dA_hi:+.2f}%]; Chesler NR +11%)")
    assert abs(dA_s2 - 11.05) < 0.05
    chesler_modes = [
        ('scalar', 2, 2.57 + 5e-5j),
        ('vector', 2, 3.30 - 0.07j),
        ('scalar', 3, 3.77 + 1e-5j),
        ('vector', 3, 4.54 - 0.0026j),
        ('scalar', 4, 4.85 + 6e-7j),
        ('vector', 4, 5.65 - 1.4e-4j),
        ('vector', 5, 6.72 - 6.6e-6j),
        ('vector', 6, 7.77 - 1.2e-7j),
        ('vector', 7, 8.81 + 1.6e-10j),
    ]
    om_133_central = None
    for sec, mv, g in chesler_modes:
        Nz_ch = 68 if mv >= 6 else 56
        om, _, res, _ = solve_qnm(rp_s2, a_s2, mv, mv, sec, g, Nz=Nz_ch, Nx=36)
        status = "UNSTABLE" if om.imag > 0 else "DAMPED  "
        print(f"    ({sec[:3]}, m={mv}): omega = {om.real:.6f}{om.imag:+.6e}i | Re/m={om.real/mv:.5f} | {status} | res={res:.1e}")
        assert res < 1e-10
        if sec == 'vector' and mv <= 6:
            assert om.imag < 0.0
        if sec == 'vector' and mv == 7:
            assert om.imag > 0.0
        if sec == 'scalar' and mv == 3:
            om_133_central = om
            assert abs(om.imag - 1.0625e-5) < 5e-7

    # Propagate two-digit rounding on Om_122 in [1.285, 1.295] and Om_133 in [1.265, 1.275]
    lin_133_rates = []
    scaled_fixed_122 = []
    scaled_joint = []
    for om2 in (1.285, 1.290, 1.295):
        r2, a2, _, _ = solve_core_at_Om(om2)
        o3, _, _, _ = solve_qnm(r2, a2, 3, 3, 'scalar', 3.77 + 1e-5j, Nz=56, Nx=36)
        lin_133_rates.append(o3.imag)
        for om3_obs in (1.265, 1.270, 1.275):
            sc_r = o3.imag * (om2 - om3_obs) / (om2 - o3.real / 3.0)
            scaled_joint.append(sc_r)
            if abs(om2 - 1.290) < 1e-12:
                scaled_fixed_122.append(sc_r)
    tau_min = 1.0 / max(lin_133_rates)
    tau_max = 1.0 / min(lin_133_rates)
    tau_cen = 1.0 / om_133_central.imag
    print(f"  Stage-3 scalar (1,3,3) uncertainty propagation (plausible qualitative explanation only):")
    print(f"    Linear Kerr-AdS4 core rate (Om_122=1.29+/-0.005): {om_133_central.imag:.3e} (band [{min(lin_133_rates):.3e}, {max(lin_133_rates):.3e}])")
    print(f"    Linear e-folding time tau_133 = {tau_cen:.2e} L (band [{tau_min:.2e}, {tau_max:.2e}] L = {tau_min/3060:.1f}-{tau_max/3060:.1f}x v_max)")
    print(f"    Heuristic rescaling by Om_133=1.27+/-0.005 (fixed Om_122=1.29): {scaled_fixed_122[1]:.2e} (band [{min(scaled_fixed_122):.2e}, {max(scaled_fixed_122):.2e}])")
    print(f"    Joint two-digit rounding band (Om_122=1.29+/-0.005, Om_133=1.27+/-0.005): [{min(scaled_joint):.2e}, {max(scaled_joint):.2e}]")
    assert 4.7e-6 < min(scaled_fixed_122) < 4.9e-6 and 7.9e-6 < max(scaled_fixed_122) < 8.1e-6

    # --------------------------------------------------------------------------
    # SECTION 6: Large-BH Spectral Instability Gap m_gap(R_+) (Scalar & Vector)
    # --------------------------------------------------------------------------
    print("\n[6] LARGE-BH SPECTRAL INSTABILITY GAP m_gap(R_+) (BOTH SECTORS) & R+^-6 SCALING")

    def find_onset_direct(Rp, m, sector, Om_guess, Nx=52, Nz=50):
        Om = Om_guess
        for it in range(15):
            rp_v, a_v = rp_a_from_Rp_Om(Rp, Om)
            om, _, res, _ = solve_qnm(rp_v, a_v, m, m, sector, m * Om + 0j, Nx=Nx, Nz=Nz)
            dOm = om.real / m - Om
            if abs(dOm) < 1e-11:
                return Om, om, res
            if it == 0:
                Om_p, f_p = Om, dOm
                Om = om.real / m
            else:
                df = (dOm - f_p) / (Om - Om_p)
                step = -dOm / df
                if abs(step) > 0.35 * abs(Om - 1.0):
                    step = np.sign(step) * 0.35 * abs(Om - 1.0)
                Om_p, f_p = Om, dOm
                Om = Om + step
        return Om, om, res

    # 6a. Exact m=2 / m=3 scalar onset crossing
    Rp_cross = brentq(
        lambda Rp: find_onset_direct(Rp, 2, 'scalar', 1.25, Nx=44, Nz=52)[0]
                   - find_onset_direct(Rp, 3, 'scalar', 1.25, Nx=44, Nz=52)[0],
        0.42, 0.50, xtol=1e-7
    )
    Om_cross, _, _ = find_onset_direct(Rp_cross, 2, 'scalar', 1.25, Nx=44, Nz=52)
    print(f"  6a. Exact scalar m=2 / m=3 onset crossing: R_+ = {Rp_cross:.6f}, Omega_H = {Om_cross:.6f}")
    assert abs(Rp_cross - 0.456051) < 1e-4

    # 6b. Direct exact spectrum across the gap at R+ = 1.00, Omega_H = 1.050 (BOTH scalar & vector)
    rp_g, a_g = rp_a_from_Rp_Om(1.0, 1.050)
    print(f"  6b. Direct exact spectrum at R+=1.00, Omega_H=1.050 (rp={rp_g:.6f}, a={a_g:.6f}):")
    gap_damped = []
    om_prev = None
    for mv in range(2, 23):
        g = (2.09 + 5e-4j) if mv == 2 else (om_prev + 1.02)
        Nz_g = 80 if mv >= 16 else 56
        Nx_g = 44 if mv >= 16 else 36
        om, _, res, _ = solve_qnm(rp_g, a_g, mv, mv, 'scalar', g, Nz=Nz_g, Nx=Nx_g)
        om_prev = om
        if 3 <= mv <= 17:
            assert om.imag < 0.0
            gap_damped.append(mv)
        else:
            assert om.imag > 0.0
        if mv in (2, 3, 5, 10, 15, 17, 18, 19, 20, 22):
            tag = "UNSTABLE" if om.imag > 0 else "DAMPED  "
            print(f"      sca m={mv:2d}: omega={om.real:9.6f}{om.imag:+.4e}i | Re/m={om.real/mv:.6f} | {tag} | res={res:.1e}")
        assert res < 1e-10
    print(f"      Confirmed scalar damped gap: m = {gap_damped[0]}..{gap_damped[-1]} ({len(gap_damped)} consecutive modes), resumes at m=18!")

    # Verify vector sector p=0 branch is ALSO damped across m=2..36 (onset only at m=37)
    vec_checks = [
        (2, 2.64 - 0.66j, 60, 40),
        (3, 3.71 - 0.50j, 56, 36),
        (5, 5.94 - 0.22j, 56, 36),
        (10, 11.40 - 9.9e-3j, 56, 36),
        (17, 18.64 - 2.5e-6j, 80, 44),
        (20, 21.69 - 4.5e-8j, 80, 44),
        (36, 37.80 + 0j, 90, 60),
        (37, 38.80 + 0j, 90, 60),
    ]
    for mv, gv, Nz_v, Nx_v in vec_checks:
        om_v, _, res_v, _ = solve_qnm(rp_g, a_g, mv, mv, 'vector', gv, Nz=Nz_v, Nx=Nx_v)
        vtag = "SUPER-ONSET (Re/m<Om_H)" if (mv >= 37 and om_v.real / mv < 1.050) else "DAMPED  "
        print(f"      vec m={mv:2d}: omega={om_v.real:9.6f}{om_v.imag:+.4e}i | Re/m={om_v.real/mv:.6f} | {vtag} | res={res_v:.1e}")
        assert res_v < 1e-10
        if mv <= 20:
            assert om_v.imag < 0.0 and om_v.real / mv > 1.050
        if mv == 36:
            assert om_v.real / mv > 1.050
        if mv == 37:
            assert om_v.real / mv < 1.050

    # 6c. Converged large-R+ scaling of Omega_h^OC(R+, m=2) - 1 ~ c_2 (1-a)^3 ~ c_2 R+^-6
    print("  6c. Converged exact m=2 scalar onset curve Omega_h^OC(R_+, 2) & large-R+ (1-a)^3 scaling:")
    onset_pts = [
        (0.6, 1.15636), (0.8, 1.08611), (1.0, 1.04683), (1.2, 1.02573),
        (1.5, 1.01092), (2.0, 1.00302), (3.0, 1.000377), (4.0, 1.0000767), (5.0, 1.0000214)
    ]
    c2_vals = []
    oc_map = {}
    for Rp, g in onset_pts:
        Nx_o = 72 if Rp >= 4.0 else (56 if Rp >= 2.0 else 40)
        Nz_o = 60 if Rp >= 4.0 else 50
        Om_oc, om, res = find_onset_direct(Rp, 2, 'scalar', g, Nx=Nx_o, Nz=Nz_o)
        oc_map[Rp] = Om_oc
        d = Om_oc - 1.0
        _, a_v = rp_a_from_Rp_Om(Rp, Om_oc)
        c2 = d / (1.0 - a_v)**3
        c2_vals.append(c2)
        m_gap_est = 1.0 / d
        b_c = b_core(Rp * Rp / (1.0 + Rp * Rp))
        print(f"      R+={Rp:3.1f}: Om_OC(2)-1={d:.6e} | d/(1-a)^3={c2:.5f} | m_gap~{m_gap_est:8.1f} | m_gap*b_core~{m_gap_est*b_c:7.1f}")
        assert abs(om.imag) < 1e-11 and res < 1e-7
    assert 0.37 < c2_vals[-1] < 0.380

    # 6d. Exact integer gap edge m_gap(R_+) right at Omega_H = Omega_h^OC(R_+, 2)
    print("  6d. Exact integer gap edge m_gap(R_+) right at Omega_H = Omega_h^OC(R_+, 2):")
    for Rp, expected_mgap in [(0.6, 5), (0.8, 10), (1.0, 20)]:
        Om_oc = oc_map[Rp]
        rp_v, a_v = rp_a_from_Rp_Om(Rp, Om_oc)
        m_lo = expected_mgap - 1
        Nz_e = 80 if expected_mgap >= 16 else 60
        om_lo, _, _, _ = solve_qnm(rp_v, a_v, m_lo, m_lo, 'scalar', m_lo + 0.85, Nz=Nz_e, Nx=44)
        om_hi, _, _, _ = solve_qnm(rp_v, a_v, expected_mgap, expected_mgap, 'scalar', expected_mgap + 0.85, Nz=Nz_e, Nx=44)
        assert om_lo.real / m_lo > Om_oc and om_hi.real / expected_mgap < Om_oc
        b_c = b_core(Rp * Rp / (1.0 + Rp * Rp))
        print(f"      R+={Rp:.1f} (Om_OC={Om_oc:.6f}): m={m_lo:2d} Re/m={om_lo.real/m_lo:.6f} (DAMPED) -> "
              f"m_gap={expected_mgap:2d} Re/m={om_hi.real/expected_mgap:.6f} (UNSTABLE), m_gap*b_core={expected_mgap*b_c:.2f}")

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
