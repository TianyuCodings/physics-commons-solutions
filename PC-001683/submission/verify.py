#!/usr/bin/env python3
"""
Self-contained verification script for PC-001683 (PC-1683):
Classical endpoint and angular cascade of the Kerr-AdS4 superradiant instability.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Verifies:
  1. Exact global microcanonical entropy identity, no-fragmentation theorem,
     Hessian jump across Omega_H L = 1, and audit of arXiv:2305.08922 Eq. (6.11).
  2. Exact coupled s=-2 Kerr-AdS4 Teukolsky solver: raw Chambers-Moss ODE residuals,
     grid convergence, and benchmarks against global AdS4, Schwarzschild-AdS4,
     Cardoso et al. (1312.5323), Chesler-Lowe (1801.09711), and Chesler (2109.06901).
  3. Exact large-m eikonal/WKB theory: equatorial spheroidal eigenvalue, exact WKB
     exponents b_core(a) and closed-form extremal NHEK-AdS4 limit b_ext(r_+), and
     exact Grey Galaxy equilibration exponent C_GG(eps, j) with universal upper bound.
  4. Exact radial-overtone exponential dominance at fixed Omega_H L > 1 (p=0..5 up to m=20)
     with Nz=60, 80, 100 grid-convergence verification.
  5. Quantitative diagnosis of Chesler (2109.06901) Stage-1/2 and Stage-2/3 effective
     cores (horizon area increase, secondary (1,2,2) rate, Stage-3 (1,3,3) cascade mode).
  6. Large-BH scalar spectral instability gap m_gap(R_+): direct exact spectrum across
     m=2..24 at R+=1.00, Omega_H=1.050, onset curves for R+=0.40..5.00, and R+^-6 scaling.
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

def bh_from_ej(eps, j):
    """Invert (eps, j) -> (rp, a, s, Om, Th) for legal Kerr-AdS4 BH, or None."""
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
    """Exact Dias-Santos (1302.1580 / 1312.5323 Eqs. 2.22-2.24) Robin BC parameter (L=1)."""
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
    # Angular ODE check on interior nodes
    _, u, x, D_x, D2_x = angular_eigenvalue(om, a, ell, m, Nx=Nx, lam_guess=lam, return_vec=True)
    ap = abs(m - 2) / 2.0
    am = abs(m + 2) / 2.0
    w_fac = (1.0 - x)**ap * (1.0 + x)**am
    S = w_fac * u
    Sp = D_x @ S
    F = 1.0 - a**2 * x**2
    Dx = (1.0 - x**2) * F
    # Direct Chambers-Moss s=-2 angular ODE (1312.5323 Eq. 2.12, L=1) on interior nodes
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

    # Direct Chambers-Moss s=-2 radial ODE (1312.5323 Eq. 2.11, L=1) for
    # R_CM(r) = (Delta_r(r) / r) * (1 - z)^(1 - i varpi) * q(z) on interior nodes z = rp/r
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
    Rcm = H * q[sl]
    Rcm_z = H * (qp[sl] + hlp * q[sl])
    Rcm_zz = H * (qpp[sl] + 2.0 * hlp * qp[sl] + (hlp**2 + hlpp) * q[sl])
    Rcm_r = -(zs**2 / rp) * Rcm_z
    Rcm_rr = (zs**4 / rp**2) * Rcm_zz + (2.0 * zs**3 / rp**2) * Rcm_z
    V_CM = (Kr**2 - 2j * Drp * Kr) / Dr + 8j * (m * a - om) * r + 6.0 * r**2 - lam
    res_rad = Dr * Rcm_rr - Drp * Rcm_r + V_CM * Rcm
    rad_err = np.max(np.abs(res_rad)) / np.max(np.abs(V_CM * Rcm))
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
        # Cancellation-free formulation near extremality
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
    k = np.arange(1, 500, dtype=float)
    x = np.exp(-beta)
    return float(np.sum((x**k) / (k * k * (1.0 - x**k)**2)))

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
    # SECTION 1: Exact Global Thermodynamic, No-Fragmentation, & Hessian Theorems
    # --------------------------------------------------------------------------
    print("\n[1] EXACT THERMODYNAMIC, NO-FRAGMENTATION, AND HESSIAN THEOREMS")
    rng = np.random.default_rng(2026)

    # 1a. Verify exact algebraic sum-of-squares identity across 50,000 random BHs
    max_id_err = 0.0
    max_s_ratio = 0.0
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
    print(f"  1a. Algebraic identity 4*tau^2 - s(s+1) = [...]*(rp^2-|a|)^2:")
    print(f"      50,000 random BHs (both Om<1 & Om>1): max rel err = {max_id_err:.2e}, max s_BH/s_GG = {max_s_ratio:.12f}")
    assert max_id_err < 1e-11
    assert max_s_ratio <= 1.0 + 1e-12

    # 1b. Multi-BH superadditivity & resonator dominance check (k=2,3,4 BHs + hair)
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
        # Add exterior hair/gas with e_ext >= |j_ext|
        j_ext = rng.uniform(-1.0, 1.0)
        e_ext = abs(j_ext) + rng.uniform(0.0, 0.5)
        tau_tot = (e_sum + e_ext) - abs(j_sum + j_ext)
        ratio = s_sum / s_gg_of_tau(tau_tot)
        if ratio > max_frag_ratio:
            max_frag_ratio = ratio
        assert s_sum < s_gg_of_tau(tau_tot)
    print(f"  1b. Global multi-BH no-fragmentation (10,000 trials, k=2..4 + exterior hair):")
    print(f"      max (sum s_BH) / s_GG(tau_tot) = {max_frag_ratio:.10f} < 1 (0 violations)")

    # 1c. Audit of arXiv:2305.08922 Eq. (6.11): violated for Om12 < 1, holds for Om12 >= 1
    e_big, j_big, s_big, om_big, _, _ = bh_thermo(12.0, 0.15)
    _, _, s_sum_big, om_sum_big, _ = bh_from_ej(2.0 * e_big, 2.0 * j_big)
    ratio_big = (2.0 * s_big) / s_sum_big
    print(f"  1c. Audit of 2305.08922 Eq. (6.11):")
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

    # 1d. Exact microcanonical Hessian jump across Omega_H L = 1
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
    print(f"  1d. Exact Hessian across Omega_H L = 1: max rel err vs finite-diff = {max_hess_err:.2e}")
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
    print(f"  2a. Direct raw Chambers-Moss ODE check (rp=0.445, a=0.589, l=m=2 scalar):")
    print(f"      omega = {om_cm.real:.8f}{om_cm.imag:+.8f}i | ang_err = {ang_err:.2e} | rad_err = {rad_err:.2e}")
    assert ang_err < 1e-11 and rad_err < 1e-12

    # 2b. Small-BH AdS4 limit (rp=0.05) & Schwarzschild-AdS4 (rp=1) benchmarks
    om_ads_s, _, _, _ = solve_qnm(0.05, 0.0, 2, 2, 'scalar', 2.95 - 1e-7j, Nz=80, Nx=24)
    om_ads_v, _, _, _ = solve_qnm(0.05, 0.0, 2, 2, 'vector', 3.93 - 1e-7j, Nz=80, Nx=24)
    om_sch_v, _, _, _ = solve_qnm(1.0, 0.0, 2, 2, 'vector', 3.033 - 2.404j, Nz=50, Nx=24)
    print(f"  2b. Small-BH AdS4 limit (rp=0.05, l=2): scalar = {om_ads_s.real:.6f} (AdS: 3), vector = {om_ads_v.real:.6f} (AdS: 4)")
    print(f"      Schw-AdS4 (rp=1, l=2 vector): {om_sch_v.real:.8f}{om_sch_v.imag:+.8f}i (Dias-Santos 1302.1580: 3.0331-2.4042i)")
    assert abs(om_ads_s.real - 2.94941) < 1e-4 and abs(om_ads_v.real - 3.92881) < 1e-4
    assert abs(om_sch_v - (3.03311419 - 2.40423430j)) < 1e-6

    # 2c. Cardoso et al. (1312.5323) peak growth rates (noting tilde_omega = (omega - m*a)/Xi)
    om_cs = om_cm
    wt_cs = (om_cs - 2.0 * 0.589) / (1.0 - 0.589**2)
    om_cv, _, _, _ = solve_qnm(0.325, 0.386, 2, 2, 'vector', 3.04 + 0.05j, Nz=55, Nx=36)
    wt_cv = (om_cv - 2.0 * 0.386) / (1.0 - 0.386**2)
    print(f"  2c. Cardoso et al. (1312.5323) peaks (boundary omega vs rotating-frame tilde_omega):")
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
    # SECTION 3: Exact Large-m Eikonal/WKB Theory & Universal Bound C_GG^max
    # --------------------------------------------------------------------------
    print("\n[3] EXACT LARGE-m EIKONAL/WKB THEORY & GREY GALAXY EXPONENT C_GG")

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
    print(f"  3b. Exact b_core(a) asymptotics:")
    print(f"      a=1e-6: b_core={b_small:.8f} vs ln(16/a)={b_small_asy:.8f} (diff={b_small-b_small_asy:+.2e})")
    print(f"      a=1-1e-4: b_core/(1-a)={b_large/1e-4:.8f} vs C1={C1:.8f} (rel err={abs(b_large-b_large_asy)/b_large_asy:.2e})")
    assert abs(b_small - b_small_asy) < 5e-3
    assert abs(b_large - b_large_asy) / b_large_asy < 2e-4

    # 3c. Exact closed-form extremal NHEK-AdS4 tunneling exponent b_ext(rp)
    max_bext_err = 0.0
    for rp_t in [0.001, 0.1, 0.3, 0.5, 0.57]:
        a_e = a_ext_of_rp(rp_t)
        a_near = a_e * (1.0 - 1e-10)
        Om_near = a_near * (1.0 + rp_t**2) / (rp_t**2 + a_near**2)
        b_num = b_wkb(rp_t, a_near, Om_near)
        b_ex = b_ext_closed(rp_t)
        rel = abs(b_num - b_ex) / b_ex
        max_bext_err = max(max_bext_err, rel)
    b_nhek_flat = np.pi * (2.0 - np.sqrt(3.0))
    print(f"  3c. Closed-form extremal b_ext(r_+) vs numerical NHEK limit (T_h->0+):")
    print(f"      max rel err across r_+ in [0.001, 0.57] = {max_bext_err:.2e}")
    print(f"      b_ext(0+) = pi(2-sqrt(3)) = {b_nhek_flat:.10f}, b_ext(0.3) = {b_ext_closed(0.3):.10f}")
    assert max_bext_err < 1e-8

    # 3d. Exact C_grav identity & universal upper bound C_GG^max
    # Direct double-sum check of C_grav(2*pi) vs single sum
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

    C_GG_max = C1 * np.sqrt((3.0 * np.sqrt(3.0) - 4.0) / (8.0 * Cg_2pi))
    # Chesler 2021 BH C_GG
    eps_c21, j_c21, _, _, _, _ = bh_thermo(rp_c21, a_c21)
    tau_c21 = eps_c21 - j_c21
    u_gg = (-1.0 + np.sqrt(1.0 + 16.0 * tau_c21**2)) / (4.0 * tau_c21)
    a_gg_c21 = u_gg * u_gg
    eps_gg_c21 = u_gg / (2.0 * (1.0 - a_gg_c21)**2)
    beta_sr_c21 = 4.0 * np.pi * u_gg / (1.0 + a_gg_c21)
    C_GG_c21 = b_core(a_gg_c21) * np.sqrt((eps_c21 - eps_gg_c21) / C_grav_abs(beta_sr_c21))

    # Extremal curve scan up to 1 - a_ext = 1e-5
    cgg_ext_list = []
    for a_e in [0.1, 0.2, 0.5, 0.8, 0.95, 0.99, 0.999, 0.99999]:
        rp_e = rp_ext_of_a(a_e)
        ee, je, _, _, _, _ = bh_thermo(rp_e, a_e)
        tau_e = ee - je
        ue = (-1.0 + np.sqrt(1.0 + 16.0 * tau_e**2)) / (4.0 * tau_e)
        agg = ue * ue
        egg = ue / (2.0 * (1.0 - agg)**2)
        bsr = 4.0 * np.pi * ue / (1.0 + agg)
        cgg_val = b_core(agg) * np.sqrt((ee - egg) / C_grav_abs(bsr))
        cgg_ext_list.append((a_e, agg, (ee - egg) / ee, cgg_val))
        assert cgg_val < C_GG_max
    print(f"  3d. Pure-gravity Grey Galaxy equilibration exponent C_GG(eps, j):")
    print(f"      C1 = {C1:.12f}, |C_grav(2*pi)| = {Cg_2pi:.12e}")
    print(f"      Universal upper bound C_GG^max = {C_GG_max:.10f} (max gas fraction = {1.0 - 4.0/(3.0*np.sqrt(3.0)):.6f})")
    print(f"      Chesler (2109.06901) BH: a_GG={a_gg_c21:.6f}, b_core={b_core(a_gg_c21):.6f}, C_GG={C_GG_c21:.6f}")
    print(f"      Extremal curve (a_ext=0.99999): gas_frac={cgg_ext_list[-1][2]:.6f}, C_GG={cgg_ext_list[-1][3]:.10f}")
    assert abs(cgg_ext_list[-1][3] - C_GG_max) < 1e-4

    # --------------------------------------------------------------------------
    # SECTION 4: Radial-Overtone Exponential Dominance at Fixed Omega_H L > 1
    # --------------------------------------------------------------------------
    print("\n[4] RADIAL-OVERTONE EXPONENTIAL DOMINANCE AT rp=0.45, a=0.55 (Omega_H=1.309653)")
    rp_ov, a_ov = 0.45, 0.55
    Om_ov = a_ov * (1.0 + rp_ov**2) / (rp_ov**2 + a_ov**2)
    b1_ov = b_wkb(rp_ov, a_ov, 1.0)
    bOm_ov = b_wkb(rp_ov, a_ov, Om_ov)
    print(f"  Exact WKB exponents: b(w=1) = {b1_ov:.6f}, b(w=Om_H) = {bOm_ov:.6f} (ratio {b1_ov/bOm_ov:.3f}x)")

    # Targeted exact seeds for p=0 and optimal p_* at m=10, 14, 16, 18, 20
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

    # Grid convergence check at m=16 (p=0,4) and m=20 (p=0,5)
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
    # SECTION 5: Quantitative Diagnosis of Chesler (2109.06901) Evolution
    # --------------------------------------------------------------------------
    print("\n[5] QUANTITATIVE DIAGNOSIS OF CHESLER (2109.06901) EFFECTIVE CORES")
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

    rp_s1, a_s1, s_s1, dA_s1 = solve_core_at_Om(1.68)
    om_s1_122, _, _, _ = solve_qnm(rp_s1, a_s1, 2, 2, 'scalar', 2.56 + 0.0022j, Nz=56, Nx=36)
    print(f"  Stage-1/2 core (Om_222=1.68): rp={rp_s1:.6f}, a={a_s1:.6f}, dA/A0={dA_s1:+.2f}%")
    print(f"    Predicted secondary (1,2,2): omega = {om_s1_122.real:.6f}{om_s1_122.imag:+.6e}i (Om={om_s1_122.real/2:.4f}; Chesler NR: Im~0.0022)")
    assert abs(om_s1_122.imag - 0.002255) < 5e-5

    rp_s2, a_s2, s_s2, dA_s2 = solve_core_at_Om(1.29)
    print(f"  Stage-2/3 core (Om_122=1.29): rp={rp_s2:.6f}, a={a_s2:.6f}, dA/A0={dA_s2:+.2f}% (Chesler NR at v=3000: +11%)")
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
            tau_133 = 1.0 / om.imag
            scaled_rate = om.imag * (1.29 - 1.27) / (1.29 - om.real / 3.0)
            print(f"      => Stage-3 timescale tau_133 = {tau_133:.2e} L (~{tau_133/3060.0:.1f}x Chesler v_max=3060)")
            print(f"      => Nonlinear shift (Om_133: {om.real/3:.4f}->1.27) scales rate to {scaled_rate:.2e} (Chesler NR: ~7e-6)")
            assert abs(om.imag - 1.0625e-5) < 5e-7

    # --------------------------------------------------------------------------
    # SECTION 6: Large-BH Scalar Spectral Instability Gap m_gap(R_+)
    # --------------------------------------------------------------------------
    print("\n[6] LARGE-BH SCALAR SPECTRAL INSTABILITY GAP m_gap(R_+) & R+^-6 SCALING")

    # 6a. Direct exact spectrum across the gap at R+ = 1.00, Omega_H = 1.050 (m=2..22)
    rp_g, a_g = rp_a_from_Rp_Om(1.0, 1.050)
    print(f"  6a. Direct exact spectrum at R+=1.00, Omega_H=1.050 (rp={rp_g:.6f}, a={a_g:.6f}):")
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
            print(f"      m={mv:2d}: omega={om.real:9.6f}{om.imag:+.4e}i | Re/m={om.real/mv:.6f} | {tag} | res={res:.1e}")
        assert res < 1e-10
    print(f"      Confirmed completely damped gap: m = {gap_damped[0]}..{gap_damped[-1]} ({len(gap_damped)} consecutive modes), resumes at m=18!")

    # 6b. Large-R+ scaling of Omega_h^OC(R+, m=2) - 1 ~ c_2 (1-a)^3 ~ c_2 R+^-6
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

    print("  6b. Exact m=2 scalar onset curve Omega_h^OC(R_+, 2) & large-R+ (1-a)^3 scaling:")
    onset_pts = [
        (0.6, 1.15636), (0.8, 1.08611), (1.0, 1.04683), (1.2, 1.02573),
        (1.5, 1.01092), (2.0, 1.00302), (3.0, 1.000377), (4.0, 1.0000767), (5.0, 1.0000214)
    ]
    c2_vals = []
    oc_map = {}
    for Rp, g in onset_pts:
        Nx_o = 56 if Rp >= 2.0 else 40
        Om_oc, om, res = find_onset_direct(Rp, 2, 'scalar', g, Nx=Nx_o, Nz=50)
        oc_map[Rp] = Om_oc
        d = Om_oc - 1.0
        rp_v, a_v = rp_a_from_Rp_Om(Rp, Om_oc)
        c2 = d / (1.0 - a_v)**3
        c2_vals.append(c2)
        m_gap_est = 1.0 / d
        b_c = b_core(Rp * Rp / (1.0 + Rp * Rp))
        print(f"      R+={Rp:3.1f}: Om_OC(2)-1={d:.6e} | d/(1-a)^3={c2:.5f} | m_gap~{m_gap_est:8.1f} | m_gap*b_core~{m_gap_est*b_c:7.1f}")
        assert abs(om.imag) < 1e-11 and res < 1e-7
    assert 0.37 < c2_vals[-1] < 0.382

    # 6c. Exact integer gap edge m_gap(R_+) right at Omega_H = Omega_h^OC(R_+, 2)
    print("  6c. Exact integer gap edge m_gap(R_+) right at Omega_H = Omega_h^OC(R_+, 2):")
    for Rp, expected_mgap in [(0.6, 5), (0.8, 10), (1.0, 20)]:
        Om_oc = oc_map[Rp]
        rp_v, a_v = rp_a_from_Rp_Om(Rp, Om_oc)
        # Verify m_gap - 1 is damped (Re/m > Om_oc) and m_gap is unstable (Re/m < Om_oc)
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
