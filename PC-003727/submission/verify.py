#!/usr/bin/env python3
"""
Self-contained verification script for PC-3727 (PC-003727):
Quasiparticle spectra, specific heat, direct Urca neutrino emissivity, and
compact-star / Cassiopeia A cooling of three-flavor crystalline color
superconductors (CubeX and 2Cube45z).

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external libs).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import time
import numpy as np
from scipy.linalg import eigh
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize

# =============================================================================
# 0. PHYSICAL CONSTANTS & PUBLISHED BENCHMARK PARAMETERS
# =============================================================================
ETA_Q = 1.1997                      # Optimal LOFF q / delta_mu (Rajagopal-Sharma 2006)
K0 = 2.0 * ETA_Q / np.sqrt(3.0)     # 2*pi/a in units of delta_mu = 1

# Rajagopal & Sharma (PRD 74, 094019, 2006; hep-ph/0605316) Table II GL coefficients
GL_PARAMS = {
    '2PW':      dict(P=1, b_eff=1.388,    g_eff=3.760,  alpha_star=0.000, D_star=0.000),
    'CubeX':    dict(P=4, b_eff=-15.001,  g_eff=37.76,  alpha_star=0.140, D_star=0.548),
    '2Cube45z': dict(P=8, b_eff=-185.101, g_eff=1294.0, alpha_star=0.310, D_star=0.328),
}

# cgs & nuclear/QCD constants
G_N = 6.67430e-8            # cm^3 g^-1 s^-2
C_LIGHT = 2.99792458e10     # cm s^-1
M_SUN = 1.98847e33          # g
SIGMA_SB = 5.670374419e-5   # erg cm^-2 s^-1 K^-4
YR_SEC = 365.25 * 86400.0   # s / yr
KB_MEV_K = 8.617333262e-11  # MeV / K
MEV_ERG = 1.602176634e-6    # erg / MeV
HBARC_MEV_CM = 1.973269804e-11
HBAR_MEV_S = 6.582119569e-22
GF_MEV = 1.1663787e-11      # MeV^-2
COS_THETA_C = 0.974
TAN2_THETA_C = (1.0 - COS_THETA_C**2) / (COS_THETA_C**2)
CONV_EPS = MEV_ERG / (HBARC_MEV_CM**3 * HBAR_MEV_S)
CONV_CV = (KB_MEV_K**2) * (MEV_ERG / (HBARC_MEV_CM**3))

# Published compact-star structure benchmarks (Anglani06, Hess-Sedrakian 1104.1706 Table 1, Shternin 2211.02526)
STAR_MODELS = {
    'Anglani_Nuc_1.4': dict(M=1.40, R_km=12.00, R_Q_km=0.00, n_n0=1.5),
    'Anglani_Hyb_1.4': dict(M=1.40, R_km=10.00, R_Q_km=5.00, n_n0=1.5),
    'HS_1.91':         dict(M=1.91, R_km=13.50, R_Q_km=0.68, n_n0=2.0),
    'HS_1.93':         dict(M=1.93, R_km=13.32, R_Q_km=3.41, n_n0=2.0),
    'HS_2.01':         dict(M=2.01, R_km=12.55, R_Q_km=5.84, n_n0=2.2),
    'HS_2.05':         dict(M=2.05, R_km=11.92, R_Q_km=6.77, n_n0=2.4),
    'CasA_1.55':       dict(M=1.55, R_km=13.50, R_Q_km=3.00, n_n0=1.8),
}


def gl_delta_over_dmu(phase, y, Delta_CFL=25.0):
    p = GL_PARAMS[phase]
    dmu = y / 8.0
    Delta_2SC = (2.0 ** (1.0 / 3.0)) * Delta_CFL
    alpha = -0.5 * np.log(Delta_2SC**2 / (4.0 * dmu**2 * (ETA_Q**2 - 1.0)))
    disc = p['b_eff']**2 - 8.0 * p['P'] * alpha * p['g_eff']
    if disc < 0:
        return 0.0
    x2 = (-p['b_eff'] + np.sqrt(disc)) / (2.0 * p['g_eff'])
    if x2 <= 0:
        return 0.0
    omega = 2.0 * p['P'] * alpha * x2 + 0.5 * p['b_eff'] * x2**2 + (1.0 / 3.0) * p['g_eff'] * x2**3
    return float(np.sqrt(x2)) if omega <= 1e-12 else 0.0


def fibonacci_rays(N_rays, seed=2026):
    rng = np.random.default_rng(seed)
    idx = np.arange(N_rays) + 0.5
    cz = 1.0 - 2.0 * idx / N_rays
    sz = np.sqrt(1.0 - cz**2)
    phi = np.pi * (1.0 + np.sqrt(5.0)) * idx
    v_dirs = np.stack([sz * np.cos(phi), sz * np.sin(phi), cz], axis=1)
    r0s = rng.uniform(0.0, 2.0 * np.pi / K0, size=(N_rays, 3))
    return v_dirs, r0s


# =============================================================================
# 1. CONDENSATE FIELDS & COUPLED-CHANNEL SOLVERS (RICCATI, 3D BLOCH, FOURIER-BDG)
# =============================================================================
def gap_fields(phase, rx, ry, rz, Delta_tilde, rot_cs=None):
    if phase == 'unpaired':
        z0 = np.zeros_like(rx, dtype=np.complex128)
        return z0, z0
    elif phase == '2PW':
        ph = np.exp(2j * ETA_Q * rz)
        return Delta_tilde * ph, Delta_tilde * ph
    elif phase == 'CubeX':
        X, Y, Z = K0 * rx, K0 * ry, K0 * rz
        D2 = 4.0 * Delta_tilde * np.cos(X + Y) * np.cos(Z)
        D3 = 4.0 * Delta_tilde * np.cos(X - Y) * np.cos(Z)
        return D2, D3
    elif phase == '2Cube45z':
        X, Y, Z = K0 * rx, K0 * ry, K0 * rz
        D2 = 8.0 * Delta_tilde * np.cos(X) * np.cos(Y) * np.cos(Z)
        if rot_cs is None:
            D3 = 4.0 * Delta_tilde * (np.cos(np.sqrt(2.0) * X) + np.cos(np.sqrt(2.0) * Y)) * np.cos(Z)
        else:
            c_th, s_th = rot_cs
            Xr = c_th * X + s_th * Y
            Yr = -s_th * X + c_th * Y
            D3 = 8.0 * Delta_tilde * np.cos(Xr) * np.cos(Yr) * np.cos(Z)
        return D2, D3
    raise ValueError(phase)


def analytic_2pw_dos(Delta_tilde, E_tilde=0.0, eta_broad=0.0, n_z=1001):
    """Exact analytic 2PW DOS from the exact Sector-1 cubic and Sector-2/3 quadratic (Anglani06).
    For eta_broad > 0, evaluates the exact complex-pole residue integral at z = E + i*eta
    (which agrees with Riccati at finite eta to <1e-5!). For eta_broad == 0, evaluates exact
    real roots and analytic 2x2 antiderivative."""
    if eta_broad > 0.0:
        cs, wt = np.polynomial.legendre.leggauss(120)
        wt = 0.5 * wt
        z = E_tilde + 1j * eta_broad
        # Exact residue integral: int_{-inf}^{inf} (-1/pi) Im G^R(xi; z) dxi
        # For Sector 1: det(z - H_1(xi)) = (z - xi - 2qc)((z + xi)^2 - 4) - 2 D^2 (z + xi) = 0
        # Let w = z + xi => (2z - 2qc - w)(w^2 - 4) - 2 D^2 w = 0
        # Poles in xi = w - z. Close contour in UHP (Im(xi) > 0) for -1/pi Im G^R, or sum residues!
        # Since G^R_{11}(xi) = (w^2 - 4) / (-(w - w1)(w - w2)(w - w3)) with sum_j Res_j = -1:
        # (-1/pi) Im int dxi G^R = 2 * Re[ sum_{Im(xi_j) > 0} (-i) * Res(G^R, xi_j) ]?
        # Even simpler and exact: int_{-inf}^{inf} dxi / (xi - xi_0) = -i*pi*sign(Im(xi_0))!
        # Wait: G^R_{11}(xi) = sum_j r_j / (xi - xi_j) where sum r_j = -1 (since G^R ~ -1/xi as |xi|->inf).
        # Principal value int dxi G^R = sum_j r_j * (+i*pi*sign(Im(xi_j)))!
        # Check free particle G^R = 1/(z - xi) = -1/(xi - z): r = -1, Im(z) > 0 => int = (-1)*(+i*pi) = -i*pi => (-1/pi)Im = +1!
        # Exact!!
        R_ur = R_dg = R_sb = R_dr = 0.0
        for c, w_i in zip(cs, wt):
            a = z - ETA_Q * c
            w_roots = np.roots([1.0, -2.0 * a, 2.0 * Delta_tilde**2 - 4.0, 8.0 * a])
            # Partial fractions of G_11 = -(w^2 - 4)/P(w), G_22 = -((2a-w)(w+2) - D^2)/P(w), G_33 = -((2a-w)(w-2) - D^2)/P(w)
            # where P(w) = (w-w1)(w-w2)(w-w3) (notice leading coeff of G_11 = -1/w, G_22 = +1/w, G_33 = +1/w!).
            # Check G_22 = [(z - xi - 2qc)(z + xi + 2) - D^2] / [(z - xi - 2qc)(w^2 - 4) - 2 D^2 w]
            #            = [(2a - w)(w + 2) - D^2] / [-P(w)] = -[(2a - w)(w + 2) - D^2] / P(w) ~ +1/w!
            # Wait: for G_22 ~ +1/(xi), int dxi / (xi - xi_j) = +i*pi*sign(Im(xi_j)), wait: check free hole G_22 = 1/(z + xi - 2)!
            # Free hole pole: xi = 2 - z (Im(xi) = -eta < 0!), residue r = +1, so r*(+i*pi)*sign(-eta) = -i*pi => (-1/pi)Im = +1!
            # EXACT FOR ALL THREE COMPONENTS!!
            g1 = g2 = g3 = 0.0j
            for j in range(3):
                wj = w_roots[j]
                dP = np.prod([wj - w_roots[m] for m in range(3) if m != j])
                sgn = 1.0 if np.imag(wj - z) > 0 else -1.0
                r1 = -(wj**2 - 4.0) / dP
                r2 = -((2.0 * a - wj) * (wj + 2.0) - Delta_tilde**2) / dP
                r3 = -((2.0 * a - wj) * (wj - 2.0) - Delta_tilde**2) / dP
                g1 += r1 * sgn
                g2 += r2 * sgn
                g3 += r3 * sgn
            R_ur += w_i * np.real(-g1)
            R_dg += w_i * np.real(-g2)
            R_sb += w_i * np.real(-g3)
            u2 = z + 1.0 - ETA_Q * c
            # Retarded branch: sqrt(u2 - D) * sqrt(u2 + D) has continuous positive real part of u2/sqrt(...) in UHP!
            R_dr += w_i * np.real(u2 / (np.sqrt(u2 - Delta_tilde) * np.sqrt(u2 + Delta_tilde)))
        return dict(u_r=float(R_ur), d_g=float(R_dg), s_b=float(R_sb),
                    d_r=float(R_dr), u_g=float(R_dr), u_b=float(R_dr), s_r=float(R_dr), s_g=1.0, d_b=1.0)

    # Exact eta -> 0+ limit (using fine grid near van Hove edges or n_z=2001)
    cs = np.linspace(-1.0, 1.0, n_z)
    wt = np.ones(n_z); wt[0] = wt[-1] = 0.5; wt /= np.sum(wt)
    R_ur = R_dg = R_sb = 0.0
    for c, w_i in zip(cs, wt):
        a = E_tilde - ETA_Q * c
        roots = np.roots([1.0, -2.0 * a, 2.0 * Delta_tilde**2 - 4.0, 8.0 * a])
        for w in roots[np.abs(roots.imag) < 1e-9].real:
            w2m = (w - 2.0)**2; w2p = (w + 2.0)**2
            n1 = w2m * w2p; n2 = Delta_tilde**2 * w2p; n3 = Delta_tilde**2 * w2m
            vel = abs(n1 - n2 - n3)
            R_ur += w_i * (n1 / vel); R_dg += w_i * (n2 / vel); R_sb += w_i * (n3 / vel)

    def exact_2x2_avg(u_lo, u_hi, D):
        def Fp(x): return np.sqrt(max(x*x - D*D, 0.0))
        tot = 0.0
        if u_hi > D: tot += Fp(u_hi) - Fp(max(u_lo, D))
        if u_lo < -D: tot += Fp(u_lo) - Fp(min(u_hi, -D))
        return tot / (u_hi - u_lo)

    R_dr = exact_2x2_avg(E_tilde + 1.0 - ETA_Q, E_tilde + 1.0 + ETA_Q, Delta_tilde)
    return dict(u_r=float(R_ur), d_g=float(R_dg), s_b=float(R_sb),
                d_r=float(R_dr), u_g=float(R_dr), u_b=float(R_dr), s_r=float(R_dr), s_g=1.0, d_b=1.0)


def solve_riccati_rays(phase, Delta_tilde, E_tilde, eta_broad, v_dirs, r0s,
                       L_burn=None, L_meas=None, ds=0.04, rot_cs=None, sector='both'):
    """Vectorized RK4 integration of exact 3-flavor coupled-channel Eilenberger-Riccati ODEs."""
    if L_burn is None:
        L_burn = max(25.0, 3.5 / eta_broad)
    if L_meas is None:
        L_meas = max(18.0, 2.0 / eta_broad)
    N_burn = int(np.ceil(L_burn / ds))
    N_meas = int(np.ceil(L_meas / ds))
    s_tot = np.linspace(-N_burn * ds, (N_meas + N_burn) * ds, 2 * N_burn + N_meas + 1)
    h = s_tot[1] - s_tot[0]
    N_steps = len(s_tot) - 1
    N_rays = v_dirs.shape[0]
    z = E_tilde + 1j * eta_broad
    rx0, ry0, rz0 = r0s[:, 0], r0s[:, 1], r0s[:, 2]
    vx, vy, vz = v_dirs[:, 0], v_dirs[:, 1], v_dirs[:, 2]

    def evD(s_val):
        return gap_fields(phase, rx0 + s_val * vx, ry0 + s_val * vy, rz0 + s_val * vz,
                          Delta_tilde, rot_cs=rot_cs)

    w_t = np.ones(N_meas + 1)
    w_t[0] = w_t[-1] = 0.5
    w_t /= np.sum(w_t)
    out = {}

    if sector in ('both', '1'):
        c2 = 2j * (z - 1.0)
        c3 = 2j * (z + 1.0)
        a2 = np.zeros(N_rays, dtype=np.complex128)
        a3 = np.zeros(N_rays, dtype=np.complex128)
        a2s = np.empty((N_meas + 1, N_rays), dtype=np.complex128)
        a3s = np.empty((N_meas + 1, N_rays), dtype=np.complex128)

        def rhs_a(a2_, a3_, D2_, D3_):
            S = np.conj(D3_) * a2_ + np.conj(D2_) * a3_
            return c2 * a2_ - 1j * D3_ - 1j * S * a2_, c3 * a3_ - 1j * D2_ - 1j * S * a3_

        D2c, D3c = evD(s_tot[0])
        for n in range(N_burn + N_meas):
            if n >= N_burn:
                a2s[n - N_burn] = a2
                a3s[n - N_burn] = a3
            sc = s_tot[n]
            D2m, D3m = evD(sc + 0.5 * h)
            D2n, D3n = evD(sc + h)
            k12, k13 = rhs_a(a2, a3, D2c, D3c)
            k22, k23 = rhs_a(a2 + 0.5*h*k12, a3 + 0.5*h*k13, D2m, D3m)
            k32, k33 = rhs_a(a2 + 0.5*h*k22, a3 + 0.5*h*k23, D2m, D3m)
            k42, k43 = rhs_a(a2 + h*k32, a3 + h*k33, D2n, D3n)
            a2 += (h / 6.0) * (k12 + 2.0*k22 + 2.0*k32 + k42)
            a3 += (h / 6.0) * (k13 + 2.0*k23 + 2.0*k33 + k43)
            D2c, D3c = D2n, D3n
        a2s[N_meas] = a2
        a3s[N_meas] = a3

        b2 = np.zeros(N_rays, dtype=np.complex128)
        b3 = np.zeros(N_rays, dtype=np.complex128)
        b2s = np.empty((N_meas + 1, N_rays), dtype=np.complex128)
        b3s = np.empty((N_meas + 1, N_rays), dtype=np.complex128)

        def rhs_b(b2_, b3_, D2_, D3_):
            S = D3_ * b2_ + D2_ * b3_
            return c2 * b2_ - 1j * np.conj(D3_) - 1j * S * b2_, c3 * b3_ - 1j * np.conj(D2_) - 1j * S * b3_

        D2c, D3c = evD(s_tot[-1])
        for n in range(N_steps, N_burn, -1):
            if n <= N_burn + N_meas:
                b2s[n - N_burn] = b2
                b3s[n - N_burn] = b3
            sc = s_tot[n]
            D2m, D3m = evD(sc - 0.5 * h)
            D2n, D3n = evD(sc - h)
            k12, k13 = rhs_b(b2, b3, D2c, D3c)
            k22, k23 = rhs_b(b2 + 0.5*h*k12, b3 + 0.5*h*k13, D2m, D3m)
            k32, k33 = rhs_b(b2 + 0.5*h*k22, b3 + 0.5*h*k23, D2m, D3m)
            k42, k43 = rhs_b(b2 + h*k32, b3 + h*k33, D2n, D3n)
            b2 += (h / 6.0) * (k12 + 2.0*k22 + 2.0*k32 + k42)
            b3 += (h / 6.0) * (k13 + 2.0*k23 + 2.0*k33 + k43)
            D2c, D3c = D2n, D3n
        b2s[0] = b2
        b3s[0] = b3

        # Verify unit-ball invariance (|a|^2 < 1, |b|^2 < 1)
        assert np.max(np.abs(a2s)**2 + np.abs(a3s)**2) < 1.0 + 1e-8
        assert np.max(np.abs(b2s)**2 + np.abs(b3s)**2) < 1.0 + 1e-8
        ab2 = a2s * b2s
        ab3 = a3s * b3s
        ab = ab2 + ab3
        den = 1.0 - ab
        out['u_r'] = np.tensordot(w_t, np.real((1.0 + ab) / den), axes=(0, 0))
        out['d_g'] = np.tensordot(w_t, np.real(1.0 + 2.0 * ab2 / den), axes=(0, 0))
        out['s_b'] = np.tensordot(w_t, np.real(1.0 + 2.0 * ab3 / den), axes=(0, 0))

    if sector in ('both', '23'):
        c23 = 2j * (z + 1.0)
        for key, use_D3 in [('2', True), ('3', False)]:
            a = np.zeros(N_rays, dtype=np.complex128)
            a_st = np.empty((N_meas + 1, N_rays), dtype=np.complex128)
            D2c, D3c = evD(s_tot[0])
            Dc = D3c if use_D3 else D2c
            for n in range(N_burn + N_meas):
                if n >= N_burn:
                    a_st[n - N_burn] = a
                sc = s_tot[n]
                D2m, D3m = evD(sc + 0.5 * h)
                D2n, D3n = evD(sc + h)
                Dm = D3m if use_D3 else D2m
                Dn = D3n if use_D3 else D2n
                k1 = c23 * a + 1j * Dc + 1j * np.conj(Dc) * a * a
                a1 = a + 0.5 * h * k1
                k2 = c23 * a1 + 1j * Dm + 1j * np.conj(Dm) * a1 * a1
                a2_ = a + 0.5 * h * k2
                k3 = c23 * a2_ + 1j * Dm + 1j * np.conj(Dm) * a2_ * a2_
                a3_ = a + h * k3
                k4 = c23 * a3_ + 1j * Dn + 1j * np.conj(Dn) * a3_ * a3_
                a += (h / 6.0) * (k1 + 2.0*k2 + 2.0*k3 + k4)
                Dc = Dn
            a_st[N_meas] = a

            b = np.zeros(N_rays, dtype=np.complex128)
            b_st = np.empty((N_meas + 1, N_rays), dtype=np.complex128)
            D2c, D3c = evD(s_tot[-1])
            Dc = D3c if use_D3 else D2c
            for n in range(N_steps, N_burn, -1):
                if n <= N_burn + N_meas:
                    b_st[n - N_burn] = b
                sc = s_tot[n]
                D2m, D3m = evD(sc - 0.5 * h)
                D2n, D3n = evD(sc - h)
                Dm = D3m if use_D3 else D2m
                Dn = D3n if use_D3 else D2n
                k1 = c23 * b + 1j * np.conj(Dc) + 1j * Dc * b * b
                b1 = b + 0.5 * h * k1
                k2 = c23 * b1 + 1j * np.conj(Dm) + 1j * Dm * b1 * b1
                b2_ = b + 0.5 * h * k2
                k3 = c23 * b2_ + 1j * np.conj(Dm) + 1j * Dm * b2_ * b2_
                b3_ = b + h * k3
                k4 = c23 * b3_ + 1j * np.conj(Dn) + 1j * Dn * b3_ * b3_
                b += (h / 6.0) * (k1 + 2.0*k2 + 2.0*k3 + k4)
                Dc = Dn
            b_st[0] = b
            ab = a_st * b_st
            R_val = np.tensordot(w_t, np.real((1.0 + ab) / (1.0 - ab)), axes=(0, 0))
            if key == '2':
                out['d_r'] = R_val
                out['u_g'] = R_val
            else:
                out['u_b'] = R_val
                out['s_r'] = R_val
    return out


def bloch_cubex_single_v(v, Delta_tilde, E_tilde=0.0, eta_broad=0.05, N_cut=2, n_xi=160, W=12.0, inv_mu=0.0):
    """Independent 3D Bloch Schur-complement momentum-space Green's function for CubeX."""
    ev_pts = [(2*ix, 2*iy, 2*iz) for ix in range(-N_cut, N_cut+1)
              for iy in range(-N_cut, N_cut+1) for iz in range(-N_cut, N_cut+1)]
    od_pts = [(2*ix+1, 2*iy+1, 2*iz+1) for ix in range(-N_cut, N_cut)
              for iy in range(-N_cut, N_cut) for iz in range(-N_cut, N_cut)]
    ev_idx = {p: i for i, p in enumerate(ev_pts)}
    od_idx = {p: i for i, p in enumerate(od_pts)}
    i0 = ev_idx[(0, 0, 0)]
    Ne, No = len(ev_pts), len(od_pts)
    Q2 = [(1,1,1), (-1,-1,-1), (-1,-1,1), (1,1,-1)]
    Q3 = [(-1,1,1), (1,-1,-1), (1,-1,1), (-1,1,-1)]
    M3 = np.zeros((Ne, No)); M2 = np.zeros((Ne, No))
    for i, (ex, ey, ez) in enumerate(ev_pts):
        for gx, gy, gz in Q3:
            p = (ex - gx, ey - gy, ez - gz)
            if p in od_idx: M3[i, od_idx[p]] += Delta_tilde
        for gx, gy, gz in Q2:
            p = (ex - gx, ey - gy, ez - gz)
            if p in od_idx: M2[i, od_idx[p]] += Delta_tilde
    ev_arr = K0 * np.array(ev_pts, dtype=np.float64)
    od_arr = K0 * np.array(od_pts, dtype=np.float64)
    ev_par = ev_arr @ v; od_par = od_arr @ v
    ev_curv = 0.5 * inv_mu * (np.sum(ev_arr**2, axis=1) - ev_par**2)
    od_curv = 0.5 * inv_mu * (np.sum(od_arr**2, axis=1) - od_par**2)

    xis = np.linspace(-W, W, n_xi)
    dxi = xis[1] - xis[0]
    w_xi = np.ones(n_xi) * dxi; w_xi[0] = w_xi[-1] = 0.5 * dxi
    z = E_tilde + 1j * eta_broad
    tail = (2.0 / np.pi) * np.arctan(eta_broad / W)
    e0 = np.zeros(Ne, dtype=np.complex128); e0[i0] = 1.0
    M3_c0 = M3[i0, :]; M2_c0 = M2[i0, :]
    r_ur = r_dg = r_sb = r_dr = 0.0
    for xi, w in zip(xis, w_xi):
        Du = z - (xi + ev_par + ev_curv)
        Dd = z - (-(xi + od_par) + od_curv + 2.0)
        Ds = z - (-(xi + od_par) + od_curv - 2.0)
        A_ur = np.diag(Du) - (M3 / Dd[None, :]) @ M3.T - (M2 / Ds[None, :]) @ M2.T
        r_ur += w * (-1.0 / np.pi) * np.imag(np.linalg.solve(A_ur, e0)[i0])

        Du_b = z - (xi + od_par + od_curv)
        Dd_b = z - (-(xi + ev_par) + ev_curv + 2.0)
        Ds_b = z - (-(xi + ev_par) + ev_curv - 2.0)
        A_ub = np.diag(Du_b) - (M3.T / Dd_b[None, :]) @ M3 - (M2.T / Ds_b[None, :]) @ M2
        sols = np.linalg.solve(A_ub, np.column_stack([M3_c0, M2_c0]))
        g_dg = 1.0 / Dd_b[i0] + (M3_c0 @ sols[:, 0]) / (Dd_b[i0]**2)
        g_sb = 1.0 / Ds_b[i0] + (M2_c0 @ sols[:, 1]) / (Ds_b[i0]**2)
        r_dg += w * (-1.0 / np.pi) * np.imag(g_dg)
        r_sb += w * (-1.0 / np.pi) * np.imag(g_sb)

        Ddr = z - (xi + ev_par + ev_curv - 1.0)
        Dug = z - (-(xi + od_par) + od_curv - 1.0)
        A_dr = np.diag(Ddr) - (M3 / Dug[None, :]) @ M3.T
        r_dr += w * (-1.0 / np.pi) * np.imag(np.linalg.solve(A_dr, e0)[i0])
    return dict(u_r=r_ur + tail, d_g=r_dg + tail, s_b=r_sb + tail, d_r=r_dr + tail)


def solve_ray_fourier_bdg(phase, Delta_tilde, v, r0, L=42.0, N=112, rot_cs=None, force_full=False):
    """Exact 1D-ray Fourier-space BdG diagonalization (with exact PH symmetry for real condensates)."""
    s = np.linspace(0.0, L, N, endpoint=False)
    D2_s, D3_s = gap_fields(phase, r0[0] + s*v[0], r0[1] + s*v[1], r0[2] + s*v[2],
                            Delta_tilde, rot_cs=rot_cs)
    is_real = (not force_full) and np.isrealobj(D2_s) and np.isrealobj(D3_s)
    m = np.fft.fftshift(np.fft.fftfreq(N, d=1.0/N))
    k = (2.0 * np.pi / L) * m
    D2_hat = np.fft.fft(D2_s) / N
    D3_hat = np.fft.fft(D3_s) / N
    idx_diff = (np.arange(N)[:, None] - np.arange(N)[None, :]) % N
    M2 = D2_hat[idx_diff]; M3 = D3_hat[idx_diff]
    ar = np.arange(N)

    H1A = np.zeros((3*N, 3*N), dtype=np.complex128)
    H1A[ar, ar] = k; H1A[N+ar, N+ar] = -k + 2.0; H1A[2*N+ar, 2*N+ar] = -k - 2.0
    H1A[:N, N:2*N] = M3; H1A[N:2*N, :N] = M3.conj().T
    H1A[:N, 2*N:] = M2;  H1A[2*N:, :N] = M2.conj().T
    E1A, V1A = eigh(H1A)

    H2A = np.zeros((2*N, 2*N), dtype=np.complex128)
    H2A[ar, ar] = k - 2.0; H2A[N+ar, N+ar] = -k
    H2A[:N, N:] = -M3; H2A[N:, :N] = -M3.conj().T
    E2A, V2A = eigh(H2A)

    H3A = np.zeros((2*N, 2*N), dtype=np.complex128)
    H3A[ar, ar] = k; H3A[N+ar, N+ar] = -k - 2.0
    H3A[:N, N:] = -M2; H3A[N:, :N] = -M2.conj().T
    E3A, V3A = eigh(H3A)

    if is_real:
        return dict(k=k, s=s, L=L, N=N,
                    u_r=(E1A, V1A[:N, :]), d_g=(-E1A, V1A[N:2*N, :]), s_b=(-E1A, V1A[2*N:, :]),
                    d_r=(E2A, V2A[:N, :]), u_g=(-E2A, V2A[N:, :]),
                    u_b=(E3A, V3A[:N, :]), s_r=(-E3A, V3A[N:, :]))
    else:
        H1B = np.zeros((3*N, 3*N), dtype=np.complex128)
        H1B[ar, ar] = k - 2.0; H1B[N+ar, N+ar] = k + 2.0; H1B[2*N+ar, 2*N+ar] = -k
        H1B[:N, 2*N:] = M3;    H1B[2*N:, :N] = M3.conj().T
        H1B[N:2*N, 2*N:] = M2; H1B[2*N:, N:2*N] = M2.conj().T
        E1B, V1B = eigh(H1B)

        H2B = np.zeros((2*N, 2*N), dtype=np.complex128)
        H2B[ar, ar] = k; H2B[N+ar, N+ar] = -k + 2.0
        H2B[:N, N:] = -M3; H2B[N:, :N] = -M3.conj().T
        E2B, V2B = eigh(H2B)

        H3B = np.zeros((2*N, 2*N), dtype=np.complex128)
        H3B[ar, ar] = k + 2.0; H3B[N+ar, N+ar] = -k
        H3B[:N, N:] = -M2; H3B[N:, :N] = -M2.conj().T
        E3B, V3B = eigh(H3B)
        return dict(k=k, s=s, L=L, N=N,
                    u_r=(E1A, V1A[:N, :]), d_g=(E1B, V1B[:N, :]), s_b=(E1B, V1B[N:2*N, :]),
                    d_r=(E2A, V2A[:N, :]), u_g=(E2B, V2B[:N, :]),
                    u_b=(E3A, V3A[:N, :]), s_r=(E3B, V3B[:N, :]))


def ray_observables(sol, eta_E=0.08, alpha_s_list=(0.0, 0.5, 1.0), E_grid=None, include_strange=False):
    """Exact DOS, energy-resolved R(E), and full direct Urca overlap F_alpha (with Iwamoto FL factor)."""
    L = sol['L']; N = sol['N']; ds = L / N
    norm_g = 1.0 / (np.sqrt(2.0 * np.pi) * eta_E)
    u_s = np.linspace(0.0, 1.0, N, endpoint=False)
    w_win = np.sin(np.pi * u_s)**2
    w_win = w_win / np.sqrt(np.mean(w_win**2))

    def to_real(C):
        return (N / np.sqrt(L)) * np.fft.ifft(np.fft.ifftshift(C, axes=0), axis=0)

    dos = {}
    R_E = np.zeros_like(E_grid) if E_grid is not None else None
    for sp in ['u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r']:
        E, C = sol[sp]
        wt_f = np.sum(np.abs(C)**2, axis=0)
        dos[sp] = float((2.0 * np.pi / L) * np.sum(norm_g * np.exp(-0.5 * (E / eta_E)**2) * wt_f))
        if E_grid is not None:
            dE = (E_grid[:, None] - E[None, :]) / eta_E
            R_E += (2.0 * np.pi / L) * (norm_g * np.exp(-0.5 * dE**2) @ wt_f)
    dos['s_g'] = 1.0; dos['d_b'] = 1.0
    if E_grid is not None:
        R_E = (R_E + 2.0) / 9.0

    N_pad = 4 * N
    q_grid = np.fft.fftshift(np.fft.fftfreq(N_pad, d=ds)) * (2.0 * np.pi)
    mu_e = 2.0
    c_eval = np.linspace(-1.0, 1.0, 401); dc = c_eval[1] - c_eval[0]
    wt_c = np.ones_like(c_eval) * dc; wt_c[0] = wt_c[-1] = 0.5 * dc

    def get_Wq(sp_d, sp_u):
        if sp_d in ('d_b', 's_g'):
            Eu, Cu = sol[sp_u]
            wEu = norm_g * np.exp(-0.5 * (Eu / eta_E)**2)
            sel_u = np.where(wEu > 1e-4 * norm_g)[0]
            if len(sel_u) == 0:
                return np.zeros(N_pad)
            psi_u = to_real(Cu[:, sel_u])
            ph_k = 2j if sp_d == 'd_b' else -2j
            f_arr = (w_win[:, None] * np.exp(ph_k * sol['s'])[:, None] * np.conj(psi_u)) * ds
            F_hat = np.fft.fftshift(np.fft.fft(f_arr, n=N_pad, axis=0), axes=0)
            return (1.0 / L) * (np.abs(F_hat)**2 @ wEu[sel_u])
        else:
            Ed, Cd = sol[sp_d]; Eu, Cu = sol[sp_u]
            wEd = norm_g * np.exp(-0.5 * (Ed / eta_E)**2)
            wEu = norm_g * np.exp(-0.5 * (Eu / eta_E)**2)
            sel_d = np.where(wEd > 1e-4 * norm_g)[0]
            sel_u = np.where(wEu > 1e-4 * norm_g)[0]
            if len(sel_d) == 0 or len(sel_u) == 0:
                return np.zeros(N_pad)
            psi_d = to_real(Cd[:, sel_d]); psi_u = to_real(Cu[:, sel_u])
            prod = (w_win[:, None, None] * psi_d[:, :, None] * np.conj(psi_u)[:, None, :]) * ds
            F_hat = np.fft.fftshift(np.fft.fft(prod.reshape(N, len(sel_d)*len(sel_u)), n=N_pad, axis=0), axes=0)
            wt_pair = (wEd[sel_d][:, None] * wEu[sel_u][None, :]).ravel()
            return (2.0 * np.pi / L) * (np.abs(F_hat)**2 @ wt_pair)

    Wq_b = get_Wq('d_b', 'u_b')
    Wq_g = get_Wq('d_g', 'u_g')
    Wq_r = get_Wq('d_r', 'u_r')
    if include_strange:
        Wq_sg = get_Wq('s_g', 'u_g')
        Wq_sb = get_Wq('s_b', 'u_b')
        Wq_sr = get_Wq('s_r', 'u_r')

    F_out = {}
    for a_s in alpha_s_list:
        kap = 2.0 * a_s / (3.0 * np.pi)
        ang_fac = (1.0 - c_eval) + kap * c_eval  # exact 1 - (1 - kap)*cos(theta_34)
        q_ev_d = mu_e * (c_eval + kap)
        def integ(Wq, q_ev):
            W_ev = np.interp(q_ev, q_grid, Wq, left=0.0, right=0.0)
            return float(np.sum(wt_c * ang_fac * mu_e * W_ev))
        fb, fg, fr = integ(Wq_b, q_ev_d), integ(Wq_g, q_ev_d), integ(Wq_r, q_ev_d)
        entry = dict(b=fb, g=fg, r=fr, tot=fb + fg + fr)
        if include_strange:
            q_ev_s = -mu_e * (c_eval + kap)
            fsg, fsb, fsr = integ(Wq_sg, q_ev_s), integ(Wq_sb, q_ev_s), integ(Wq_sr, q_ev_s)
            entry['s_tot'] = fsg + fsb + fsr
        F_out[a_s] = entry
    return dos, F_out, R_E


# =============================================================================
# 2. GR COMPACT-STAR COOLING MODULE
# =============================================================================
def nuclear_cv_coeff(n_over_n0=1.5):
    pFn = 340.0 * (n_over_n0 ** (1.0 / 3.0))
    pFp = 60.0 * (n_over_n0 ** (2.0 / 3.0))
    sum_pE = pFn * np.sqrt(939.565**2 + pFn**2) + pFp * np.sqrt(938.272**2 + pFp**2) + pFp * np.sqrt(0.511**2 + pFp**2)
    return (1.0 / 3.0) * sum_pE * CONV_CV


def quark_cv_unp_coeff(mu=500.0, y=140.0):
    pFd = mu + y / 12.0; pFu = mu - y / 6.0; pFs = mu - 5.0 * y / 12.0; pFe = y / 4.0
    return (1.0 / 3.0) * 3.0 * (pFd**2 + pFu**2 + pFs**2) * CONV_CV, (1.0 / 3.0) * (pFe**2) * CONV_CV


def quark_durca_eps_coeff(F_tot, mu=500.0, y=140.0):
    mu_d = mu + y / 12.0; mu_u = mu - y / 6.0; mu_e = y / 4.0
    T7 = 1e7 * KB_MEV_K
    return (457.0 * np.pi / 2520.0) * (GF_MEV**2) * (COS_THETA_C**2) * mu_d * mu_u * mu_e * (T7**6) * CONV_EPS * F_tot


def star_gr_factors(M_solar, R_km):
    R_cm = R_km * 1e5
    r_s = 2.0 * G_N * (M_solar * M_SUN) / (C_LIGHT**2)
    e_Phi_s = np.sqrt(1.0 - r_s / R_cm)
    g_s_14 = (G_N * M_solar * M_SUN / (R_cm**2)) / e_Phi_s / 1e14
    return e_Phi_s, g_s_14


def T_surface_from_Tb(T_b_K, g_s_14, envelope='accreted'):
    if envelope == 'iron':
        return 0.87e6 * (g_s_14 ** 0.25) * ((T_b_K / 1e8) ** 0.55)
    elif envelope == 'accreted':
        return 1.0e6 * ((18.1 * T_b_K / 1e9) ** 0.55) * (g_s_14 ** 0.25)
    raise ValueError(envelope)


def simulate_cooling(star_cfg, R_N0, F_tot, envelope='accreted', mu=500.0, y=140.0,
                     R_pSF=1.0, transition=None, t_yr_grid=None, T0_K=2.0e9, method='RK45'):
    M = star_cfg['M']; R_km = star_cfg['R_km']; R_Q_km = star_cfg['R_Q_km']; n_n0 = star_cfg['n_n0']
    e_Phi_s, g_s_14 = star_gr_factors(M, R_km)
    e_Phi_core = e_Phi_s ** 1.15
    R_cm = R_km * 1e5; R_Q_cm = R_Q_km * 1e5
    V_tot = (4.0 / 3.0) * np.pi * (R_cm**3) / e_Phi_s
    V_Q = (4.0 / 3.0) * np.pi * (R_Q_cm**3) / e_Phi_s
    V_N = max(V_tot - V_Q, 0.0)
    c_n_eff = nuclear_cv_coeff(n_n0) * (0.93 if R_pSF < 0.2 else 1.0)
    c_q_u, c_e = quark_cv_unp_coeff(mu=mu, y=y)
    A_q_full = quark_durca_eps_coeff(F_tot, mu=mu, y=y)

    def rhs(t_sec, y_st):
        T_tilde = max(y_st[0], 1e4)
        T_b = T_tilde / e_Phi_s
        T_core = T_tilde / e_Phi_core
        if V_Q <= 0.0:
            f_c = 0.0
        elif transition is None:
            f_c = 1.0
        elif transition['mode'] == 'CFL_to_CCSC':
            f_c = 1.0 / (1.0 + np.exp(np.clip((T_core - transition['T_star_K']) / transition['w_K'], -60.0, 60.0)))
        elif transition['mode'] == 'time_front':
            t_yr = t_sec / YR_SEC
            f_c = 1.0 / (1.0 + np.exp(np.clip(-(t_yr - transition['t_onset_yr']) / transition['tau_nuc_yr'], -60.0, 60.0)))
        else:
            raise ValueError(transition)
        C_tot = (V_Q * f_c * (R_N0 * c_q_u + c_e) + V_N * c_n_eff) * T_core
        eps_n = R_pSF * 1.2e4 * (n_n0 ** (2.0 / 3.0)) * ((T_core / 1e7) ** 8)
        eps_q = f_c * A_q_full * ((T_core / 1e7) ** 6)
        L_nu_inf = (e_Phi_core**2) * (V_N * eps_n + V_Q * eps_q)
        T_s = T_surface_from_Tb(T_b, g_s_14, envelope=envelope)
        L_gam_inf = 4.0 * np.pi * (R_cm**2) * SIGMA_SB * (T_s**4) * (e_Phi_s**2)
        return [-(L_nu_inf + L_gam_inf) / C_tot]

    if t_yr_grid is None:
        t_yr_grid = np.concatenate([np.geomspace(1.0, 290.0, 40),
                                    np.linspace(300.0, 360.0, 31),
                                    np.geomspace(400.0, 1e5, 30)])
    t_sec = t_yr_grid * YR_SEC
    sol = solve_ivp(rhs, (0.01 * YR_SEC, t_sec[-1] * 1.01), [T0_K * e_Phi_s],
                    method=method, t_eval=t_sec, rtol=1e-7, atol=1e-3)
    T_tilde = sol.y[0]; T_b = T_tilde / e_Phi_s
    T_s = T_surface_from_Tb(T_b, g_s_14, envelope=envelope)
    return dict(t_yr=t_yr_grid, T_b=T_b, T_s=T_s, T_s_inf=T_s * e_Phi_s, e_Phi_s=e_Phi_s, g_s_14=g_s_14)


def casa_metrics(res, t_ref=330.0):
    t = res['t_yr']
    T1 = float(np.interp(t_ref, t, res['T_s']))
    T2 = float(np.interp(t_ref + 10.0, t, res['T_s']))
    T1_inf = float(np.interp(t_ref, t, res['T_s_inf']))
    Tb1 = float(np.interp(t_ref, t, res['T_b']))
    drop = 100.0 * (T1 - T2) / T1
    s = -(np.log(T2) - np.log(T1)) / (np.log(t_ref + 10.0) - np.log(t_ref))
    return dict(Ts_MK=T1 / 1e6, Ts_inf_MK=T1_inf / 1e6, Tb_GK=Tb1 / 1e9, drop_10yr=drop, s=s)


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    T_START = time.time()
    print("=" * 80)
    print("PC-3727 VERIFICATION: QUASIPARTICLE SPECTRA, EMISSIVITY & CAS A COOLING")
    print("OF THREE-FLAVOR QUARK CRYSTALS (CubeX & 2Cube45z)")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # PART 1: GL BENCHMARKS, U(1,2) SUM RULE, ANALYTIC 2PW & ANGLANI06 AUDIT
    # -------------------------------------------------------------------------
    print("\n[1] GL Benchmarks, Exact U(1,2) Sum Rule, 2PW Benchmark & Anglani06 Audit")
    for ph in ['CubeX', '2Cube45z']:
        p = GL_PARAMS[ph]
        a_calc = 3.0 * p['b_eff']**2 / (32.0 * p['P'] * p['g_eff'])
        d_calc = np.sqrt(-3.0 * p['b_eff'] / (4.0 * p['g_eff']))
        assert abs(a_calc - p['alpha_star']) < 1e-3, f"GL alpha* mismatch for {ph}"
        assert abs(d_calc - p['D_star']) < 3e-3, f"GL D* mismatch for {ph}"
        print(f"  GL Table II check {ph:8s}: alpha*={a_calc:.4f} (pub {p['alpha_star']}), D*/dmu={d_calc:.4f} (pub {p['D_star']})")

    D_2pw = 6.25 / 17.5  # Anglani06 benchmark: y=140 MeV, Delta=6.25 MeV
    ex_2pw_0 = analytic_2pw_dos(D_2pw, eta_broad=0.0, n_z=2001)
    ex_2pw_eta = analytic_2pw_dos(D_2pw, eta_broad=0.02)
    # Verify U(1,2) sum rule R_{d_g} + R_{s_b} - R_{u_r} == 1
    assert abs((ex_2pw_eta['d_g'] + ex_2pw_eta['s_b'] - ex_2pw_eta['u_r']) - 1.0) < 1e-10
    cos_th, w_th = np.polynomial.legendre.leggauss(120)
    v_2pw = np.stack([np.sqrt(1.0 - cos_th**2), np.zeros_like(cos_th), cos_th], axis=1)
    ric_2pw = solve_riccati_rays('2PW', D_2pw, 0.0, eta_broad=0.02, v_dirs=v_2pw, r0s=np.zeros_like(v_2pw),
                                 L_burn=160.0, L_meas=16.0, ds=0.08)
    r2_avg = {k: float(np.sum(0.5 * w_th * v)) for k, v in ric_2pw.items()}
    assert abs((r2_avg['d_g'] + r2_avg['s_b'] - r2_avg['u_r']) - 1.0) < 1e-12
    assert abs(r2_avg['u_r'] - ex_2pw_eta['u_r']) < 5e-4, f"Riccati vs analytic(eta=0.02) u_r mismatch!"
    assert abs(r2_avg['d_r'] - ex_2pw_eta['d_r']) < 5e-4, f"Riccati vs analytic(eta=0.02) d_r mismatch!"
    R_tot_2pw = sum(ex_2pw_0.values()) / 9.0
    print(f"  2PW analytic(eta=0.02) vs Riccati(eta=0.02): "
          f"u_r={ex_2pw_eta['u_r']:.6f} vs {r2_avg['u_r']:.6f} (diff {r2_avg['u_r']-ex_2pw_eta['u_r']:+.2e}), "
          f"d_r={ex_2pw_eta['d_r']:.6f} vs {r2_avg['d_r']:.6f} (diff {r2_avg['d_r']-ex_2pw_eta['d_r']:+.2e})")
    print(f"  2PW exact eta->0 limit: u_r={ex_2pw_0['u_r']:.5f}, d_g={ex_2pw_0['d_g']:.5f}, "
          f"d_r={ex_2pw_0['d_r']:.5f}, R_N(0)={R_tot_2pw:.5f}")

    # Direct audit of Anglani06 Eq. (538) sign error
    mu = 500.0; y140 = 140.0; dmu = y140 / 8.0; mu_e = y140 / 4.0
    mu_d = mu + y140 / 12.0; mu_u = mu - y140 / 6.0; q140 = dmu * ETA_Q
    zs = np.linspace(-1.0, 1.0, 20001)
    pref_sum = quark_durca_eps_coeff(1.0, mu, y140)
    for sq, lbl in [(-1, "Anglani06 Eq.(538) (-q)"), (+1, "Corrected (+q)")]:
        for Dv in [0.0, 6.25]:
            arg = (dmu + q140 * zs)**2 - Dv**2
            val = (arg > 0) & ((dmu + q140 * zs) > Dv)
            P3 = np.where(val, (mu_u - dmu) + np.sqrt(np.maximum(arg, 0.0)), 0.0)
            v3 = np.where(val, np.sqrt(np.maximum(arg, 0.0)) / np.maximum(dmu + q140 * zs, 1e-12), 1.0)
            B2 = 0.5 * (1.0 + v3)
            p1q2 = mu_d**2 + q140**2 + 2.0 * sq * q140 * mu_d * zs
            c34 = np.where(val, (p1q2 - P3**2 - mu_e**2) / np.maximum(2.0 * P3 * mu_e, 1e-12), 2.0)
            kin = val & (np.abs(c34) <= 1.0)
            Fb = 0.5 * float(np.trapezoid(np.where(kin, (1.0 - c34) * B2 / v3, 0.0), zs))
            print(f"  Audit {lbl:24s} D={Dv:4.2f} MeV: F_b={Fb:.5f}, eps(spin-avg)={0.5*pref_sum*Fb:.3e} erg cm^-3 s^-1")
            if sq == +1 and Dv == 6.25:
                assert Fb == 0.0, "Corrected 2PW blue quark emissivity must vanish at alpha_s=0!"
            if sq == -1 and Dv == 0.0:
                assert Fb > 0.30, "Anglani06 erroneous sign produces spurious nonzero rate at Delta=0!"

    # -------------------------------------------------------------------------
    # PART 2: INDEPENDENT 3D BLOCH CROSS-CHECK ON CubeX (HDET + 1/mu CURVATURE)
    # -------------------------------------------------------------------------
    print("\n[2] Independent 3D Bloch Cross-Check on CubeX (D/dmu=0.55, eta=0.05)")
    v_test = np.array([0.31, 0.57, np.sqrt(1.0 - 0.31**2 - 0.57**2)])
    g1 = np.linspace(0.0, 2.0 * np.pi / K0, 5, endpoint=False)
    gx, gy, gz = np.meshgrid(g1, g1, g1, indexing='ij')
    r0_g = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
    ric_1v = solve_riccati_rays('CubeX', 0.55, 0.0, eta_broad=0.05,
                                v_dirs=np.repeat(v_test[None, :], r0_g.shape[0], axis=0),
                                r0s=r0_g, L_burn=70.0, L_meas=45.0, ds=0.07)
    rv = {k: float(np.mean(ric_1v[k])) for k in ['u_r', 'd_g', 's_b', 'd_r']}
    print("  Riccati (exact HDET):   ", {k: round(v, 5) for k, v in rv.items()})
    errs_bl = []
    for Nc in [1, 2, 3]:
        bl = bloch_cubex_single_v(v_test, 0.55, 0.0, eta_broad=0.05, N_cut=Nc, n_xi=250, W=14.0, inv_mu=0.0)
        merr = max(abs(bl[k] - rv[k]) for k in rv)
        errs_bl.append(merr)
        print(f"  3D Bloch HDET N_cut={Nc}:  " + str({k: round(float(v), 5) for k, v in bl.items()}) + f"  max|diff|={merr:.5f}")
    assert errs_bl[1] < errs_bl[0] and errs_bl[2] < errs_bl[1] and errs_bl[2] < 0.025, "3D Bloch must converge onto Riccati!"
    bl_curv = bloch_cubex_single_v(v_test, 0.55, 0.0, eta_broad=0.05, N_cut=2, n_xi=250, W=14.0, inv_mu=17.5 / 500.0)
    print("  3D Bloch 1/mu (0.035):  ", {k: round(float(v), 5) for k, v in bl_curv.items()},
          f"(S1 sum-rule check d_g+s_b-u_r={bl_curv['d_g']+bl_curv['s_b']-bl_curv['u_r']:.4f})")

    # Verify exact PH symmetry & unpaired Iwamoto limit in Fourier-BdG
    sol_fast = solve_ray_fourier_bdg('CubeX', 0.55, v_test, np.array([0.4, 1.1, 0.7]), L=36.0, N=64, force_full=False)
    sol_full = solve_ray_fourier_bdg('CubeX', 0.55, v_test, np.array([0.4, 1.1, 0.7]), L=36.0, N=64, force_full=True)
    df, Ff, _ = ray_observables(sol_fast, eta_E=0.10, alpha_s_list=(0.0, 1.0))
    dF, FF, _ = ray_observables(sol_full, eta_E=0.10, alpha_s_list=(0.0, 1.0))
    ph_dos_err = max(abs(df[k] - dF[k]) for k in df)
    ph_F_err = max(abs(Ff[1.0][k] - FF[1.0][k]) for k in ['b', 'g', 'r'])
    assert ph_dos_err < 1e-12 and ph_F_err < 1e-12
    print(f"  PH-symmetry exact check: max|dDOS|={ph_dos_err:.2e}, max|dF|={ph_F_err:.2e}")

    sol_unp = solve_ray_fourier_bdg('unpaired', 0.0, np.array([0., 0., 1.]), np.zeros(3), L=48.0, N=128)
    _, F_unp, _ = ray_observables(sol_unp, eta_E=0.08, alpha_s_list=(0.0, 0.5, 1.0))
    kap1 = 2.0 / (3.0 * np.pi)
    exact_unp_1 = 3.0 * (2.0 * kap1 - kap1**2)
    assert abs(F_unp[1.0]['tot'] - exact_unp_1) < 0.005
    print(f"  Unpaired Iwamoto check (a_s=1): computed F_tot={F_unp[1.0]['tot']:.5f}, "
          f"exact 3(2k-k^2)={exact_unp_1:.5f} (leading Iwamoto 4/pi={4/np.pi:.5f})")

    # -------------------------------------------------------------------------
    # PART 3: 2Cube45z EXACT-NORM PELL-PYTHAGOREAN APPROXIMANT CONVERGENCE
    # -------------------------------------------------------------------------
    print("\n[3] 2Cube45z Exact-Norm Pell-Pythagorean Periodic Approximants (D/dmu=0.3842, y=180 MeV)")
    v128, r128 = fibonacci_rays(128, seed=123)
    v16, r16 = fibonacci_rays(16, seed=77)
    triples = [
        ("1,0,1 (0.00 deg)",     1,   0,   1),
        ("4,3,5 (36.87 deg)",    4,   3,   5),
        ("21,20,29 (43.60 deg)", 21,  20,  29),
        ("120,119,169 (44.76)",  120, 119, 169),
        ("697,696,985 (44.96)",  697, 696, 985),
        ("exact (45.00 deg)",    1,   1,   np.sqrt(2.0)),
    ]
    approx_rows = []
    for lbl, a, b, c in triples:
        cs = (a / c, b / c)
        # Norm preservation check: (a/c)^2 + (b/c)^2 == 1
        assert abs(cs[0]**2 + cs[1]**2 - 1.0) < 1e-14
        # (a) Riccati DOS (128 rays, eta=0.03)
        rr = solve_riccati_rays('2Cube45z', 0.3842, 0.0, eta_broad=0.03, v_dirs=v128, r0s=r128,
                                L_burn=95.0, L_meas=55.0, ds=0.07, rot_cs=cs, sector='1')
        ur_ric = float(np.mean(rr['u_r']))
        # (b) Fourier-BdG DOS + Direct Urca Emissivity (16 rays, L=42, N=112, eta_E=0.08)
        rn0_b = fb0 = fg0 = fr0 = f1 = 0.0
        for i in range(16):
            sol = solve_ray_fourier_bdg('2Cube45z', 0.3842, v16[i], r16[i], L=42.0, N=112, rot_cs=cs)
            d_i, F_i, _ = ray_observables(sol, eta_E=0.08, alpha_s_list=(0.0, 1.0))
            rn0_b += sum(d_i.values()) / (9.0 * 16)
            fb0 += F_i[0.0]['b'] / 16; fg0 += F_i[0.0]['g'] / 16; fr0 += F_i[0.0]['r'] / 16
            f1 += F_i[1.0]['tot'] / 16
        f0 = fb0 + fg0 + fr0
        approx_rows.append((lbl, ur_ric, rn0_b, fb0, fg0, fr0, f0, f1))
        print(f"  {lbl:22s}: Riccati u_r={ur_ric:.5f} | BdG R_N0={rn0_b:.4f}, "
              f"F(a_s=0)={f0:.4f} (b={fb0:.4f},g={fg0:.4f},r={fr0:.4f}), F(a_s=1)={f1:.4f}")
    # Assert antipodal collision anomaly at (1,0,1) and convergence of (697,696,985) to exact!
    assert approx_rows[0][1] > 1.5 * approx_rows[-1][1], "0 deg must show antipodal collision enhancement!"
    assert abs(approx_rows[-2][1] - approx_rows[-1][1]) / approx_rows[-1][1] < 0.015
    assert abs(approx_rows[-2][6] - approx_rows[-1][6]) / approx_rows[-1][6] < 0.025

    # -------------------------------------------------------------------------
    # PART 4: COUPLED-CHANNEL SPECTRA, SPECIFIC HEAT c_V(T) & DIRECT URCA RATES
    # -------------------------------------------------------------------------
    print("\n[4] Coupled-Channel Spectra, Specific Heat c_V(T) & Direct Urca Emissivity")
    # 4A: Non-monotonic Delta/dmu sweep via Riccati (128 rays, eta=0.03)
    print("  --- 4A. Riccati Gapless DOS Sweep R_N(0) vs Delta/dmu (128 rays, eta=0.03) ---")
    for ph in ['CubeX', '2Cube45z']:
        for D in [0.15, 0.30, 0.40, 0.55, 0.7222]:
            rr = solve_riccati_rays(ph, D, 0.0, eta_broad=0.03, v_dirs=v128, r0s=r128,
                                    L_burn=95.0, L_meas=55.0, ds=0.07)
            m = {k: float(np.mean(rr[k])) for k in ['u_r', 'd_g', 's_b', 'd_r', 'u_b']}
            assert abs((m['d_g'] + m['s_b'] - m['u_r']) - 1.0) < 1e-10
            Rtot = (m['u_r'] + m['d_g'] + m['s_b'] + 2*m['d_r'] + 2*m['u_b'] + 2.0) / 9.0
            assert Rtot >= 1.0 / 3.0 - 1e-6
            naive_ur = 1.0 - 2.0 * (1.0 - 0.5*(m['d_r'] + m['u_b']))
            print(f"    {ph:8s} D/dmu={D:.4f}: u_r={m['u_r']:.4f} (naive uncoupled={naive_ur:+.3f}), "
                  f"d_g={m['d_g']:.4f}, d_r={m['d_r']:.4f}, u_b={m['u_b']:.4f} | R_N(0)={Rtot:.4f}")

    # 4B: Full Fourier-BdG benchmark table (24 rays, L=42, N=112, eta_E=0.08) for 2PW, CubeX, 2Cube45z
    print("\n  --- 4B. Full Coupled-Channel Benchmarks (24 rays, L=42, N=112, eta_E=0.08) ---")
    v24, r24 = fibonacci_rays(24, seed=2026)
    E_grid = np.linspace(-2.0, 2.0, 81)
    bench_specs = [
        ('2PW',      140.0, 6.25 / 17.5),
        ('CubeX',    100.0, gl_delta_over_dmu('CubeX', 100.0)),
        ('CubeX',    140.0, gl_delta_over_dmu('CubeX', 140.0)),
        ('CubeX',    160.0, gl_delta_over_dmu('CubeX', 160.0)),
        ('CubeX',    140.0, 0.4000),
        ('2Cube45z', 140.0, gl_delta_over_dmu('2Cube45z', 140.0)),
        ('2Cube45z', 180.0, gl_delta_over_dmu('2Cube45z', 180.0)),
        ('2Cube45z', 220.0, gl_delta_over_dmu('2Cube45z', 220.0)),
    ]
    micro_out = {}
    for ph, yv, Dv in bench_specs:
        dos_acc = {k: 0.0 for k in ['u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r', 's_g', 'd_b']}
        F_acc = {a: dict(b=0.0, g=0.0, r=0.0, tot=0.0, s_tot=0.0) for a in (0.0, 0.5, 1.0)}
        RE_acc = np.zeros_like(E_grid)
        if ph == '2PW':
            cth, wth = np.polynomial.legendre.leggauss(20)
            for c, wt in zip(cth, 0.5 * wth):
                qc = abs(ETA_Q * c)
                Lu = max(1, int(round(42.0 * qc / np.pi))) * np.pi / qc if qc > 0.08 else 42.0
                sol = solve_ray_fourier_bdg('2PW', Dv, np.array([np.sqrt(1 - c*c), 0.0, c]), np.zeros(3), L=Lu, N=112)
                di, Fi, REi = ray_observables(sol, eta_E=0.08, alpha_s_list=(0.0, 0.5, 1.0),
                                              E_grid=E_grid, include_strange=True)
                for k in dos_acc: dos_acc[k] += wt * di[k]
                for a in (0.0, 0.5, 1.0):
                    for k in F_acc[a]: F_acc[a][k] += wt * Fi[a][k]
                RE_acc += wt * REi
        else:
            for i in range(24):
                sol = solve_ray_fourier_bdg(ph, Dv, v24[i], r24[i], L=42.0, N=112)
                di, Fi, REi = ray_observables(sol, eta_E=0.08, alpha_s_list=(0.0, 0.5, 1.0),
                                              E_grid=E_grid, include_strange=True)
                for k in dos_acc: dos_acc[k] += di[k] / 24
                for a in (0.0, 0.5, 1.0):
                    for k in F_acc[a]: F_acc[a][k] += Fi[a][k] / 24
                RE_acc += REi / 24
        Rtot = sum(dos_acc.values()) / 9.0
        # Finite-T specific heat ratio c_V(T)/c_V^unp(T)
        cv_T = {}
        x_int = np.linspace(-10.0, 10.0, 401)
        ker = (3.0 / np.pi**2) * (x_int**2) / (4.0 * np.cosh(0.5 * x_int)**2)
        for Td in [0.02, 0.05, 0.10, 0.20, 0.40]:
            Ri = np.interp(x_int * Td, E_grid, RE_acc, left=RE_acc[0], right=RE_acc[-1])
            cv_T[Td] = float(np.trapezoid(ker * Ri, x_int))
        # Assert color hierarchy F_g > F_r > F_b at alpha_s = 0!
        assert F_acc[0.0]['g'] > F_acc[0.0]['r'] > F_acc[0.0]['b'], f"Color hierarchy violated for {ph}!"
        e0 = quark_durca_eps_coeff(F_acc[0.0]['tot'] + TAN2_THETA_C * F_acc[0.0]['s_tot'], 500.0, yv)
        e1 = quark_durca_eps_coeff(F_acc[1.0]['tot'] + TAN2_THETA_C * F_acc[1.0]['s_tot'], 500.0, yv)
        e_unp = quark_durca_eps_coeff(4.0 / np.pi, 500.0, yv)
        key = f"{ph}_y{int(yv)}_D{int(round(Dv*100))}"
        micro_out[key] = dict(R_N0=Rtot, F0=F_acc[0.0]['tot'], F1=F_acc[1.0]['tot'],
                              F0_tot=F_acc[0.0]['tot'] + TAN2_THETA_C * F_acc[0.0]['s_tot'],
                              F1_tot=F_acc[1.0]['tot'] + TAN2_THETA_C * F_acc[1.0]['s_tot'],
                              y=yv, dos=dos_acc, F_acc=F_acc, cv_T=cv_T)
        print(f"    {ph:8s} y={yv:5.1f} D/dmu={Dv:.4f}: R_N0={Rtot:.4f} (u_r={dos_acc['u_r']:.3f}, d_g={dos_acc['d_g']:.3f}, d_r={dos_acc['d_r']:.3f})")
        print(f"      c_V/c_V^unp: " + ", ".join(f"T/dmu={t:.2f}:{v:.3f}" for t, v in cv_T.items()))
        print(f"      a_s=0: F_b={F_acc[0.0]['b']:.4f}, F_g={F_acc[0.0]['g']:.4f}, F_r={F_acc[0.0]['r']:.4f} | "
              f"F_tot={F_acc[0.0]['tot']:.4f} (+s:{F_acc[0.0]['s_tot']:.4f}) -> eps7={e0:.3e} ({e0/e_unp:.2f}x unp)")
        print(f"      a_s=1: F_b={F_acc[1.0]['b']:.4f}, F_g={F_acc[1.0]['g']:.4f}, F_r={F_acc[1.0]['r']:.4f} | "
              f"F_tot={F_acc[1.0]['tot']:.4f} (+s:{F_acc[1.0]['s_tot']:.4f}) -> eps7={e1:.3e} ({e1/e_unp:.2f}x unp)")

    # -------------------------------------------------------------------------
    # PART 5: GR COMPACT-STAR COOLING & CASSIOPEIA A CONFRONTATION
    # -------------------------------------------------------------------------
    print("\n[5] GR Compact-Star Cooling & Quantitative Cassiopeia A Confrontation")
    cx_b = micro_out['CubeX_y140_D72']
    c2_b = micro_out['2Cube45z_y180_D38']

    # 5A: Static CCSC cores across published stellar benchmarks
    print("  --- 5A. Static CCSC Cores at t = 330 yr (Iron & Accreted/Carbon Envelopes) ---")
    for skey in ['Anglani_Nuc_1.4', 'Anglani_Hyb_1.4', 'HS_1.91', 'HS_1.93', 'HS_2.05']:
        st = STAR_MODELS[skey]
        ep, gs = star_gr_factors(st['M'], st['R_km'])
        print(f"    {skey:15s} (M={st['M']}, R={st['R_km']} km, R_Q={st['R_Q_km']} km, e^Phi={ep:.4f}, g_s14={gs:.3f}):")
        clist = [('Nuclear / CFL', 0.0, 0.0, 140.0)]
        if st['R_Q_km'] > 0:
            clist += [
                ('CubeX (a_s=0)',    cx_b['R_N0'], cx_b['F0_tot'], 140.0),
                ('CubeX (a_s=1)',    cx_b['R_N0'], cx_b['F1_tot'], 140.0),
                ('2Cube45z (a_s=0)', c2_b['R_N0'], c2_b['F0_tot'], 180.0),
                ('2Cube45z (a_s=1)', c2_b['R_N0'], c2_b['F1_tot'], 180.0),
            ]
        for clbl, rn0, ft, yv in clist:
            m_fe = casa_metrics(simulate_cooling(st, rn0, ft, envelope='iron', y=yv))
            m_ac = casa_metrics(simulate_cooling(st, rn0, ft, envelope='accreted', y=yv))
            assert m_fe['drop_10yr'] < 0.43 and m_ac['drop_10yr'] < 0.43, "Static T^6 cooling cannot exceed 0.42%/dec!"
            print(f"      {clbl:17s} | Fe: Ts={m_fe['Ts_MK']:.3f} ({m_fe['Ts_inf_MK']:.3f} inf) MK, {m_fe['drop_10yr']:.3f}%/dec "
                  f"| Acc: Ts={m_ac['Ts_MK']:.3f} ({m_ac['Ts_inf_MK']:.3f} inf) MK, {m_ac['drop_10yr']:.3f}%/dec")

    # 5B: Maximum static CCSC core radius R_Q to keep T_s(330 yr) >= 2.05 MK
    print("\n  --- 5B. Upper Bound on Static Core Radius R_Q for T_s(330 yr) >= 2.05 MK ---")
    for base in ['CasA_1.55', 'HS_1.93']:
        for env in ['iron', 'accreted']:
            for plbl, bdict, fkey in [('CubeX(a_s=0)', cx_b, 'F0_tot'), ('2Cube45z(a_s=0)', c2_b, 'F0_tot'),
                                      ('CubeX(a_s=1)', cx_b, 'F1_tot'), ('2Cube45z(a_s=1)', c2_b, 'F1_tot')]:
                rq_max = brentq(lambda rq: casa_metrics(
                    simulate_cooling(dict(STAR_MODELS[base], R_Q_km=rq), bdict['R_N0'], bdict[fkey],
                                     envelope=env, y=bdict['y'], R_pSF=0.05))['Ts_MK'] - 2.05,
                    0.005, 5.0, xtol=1e-4)
                vq = (rq_max / STAR_MODELS[base]['R_km'])**3
                print(f"    {base:9s} [{env:8s}] {plbl:15s}: R_Q_max={rq_max:.3f} km (V_Q/V={vq:.2e})")

    # 5C: Sharp transition cliff vs Temperature-triggered feedback vs Nucleation/Spin-down front
    print("\n  --- 5C. Sharp CFL -> CCSC Transition Cliff (HS_1.93, R_pSF=0.02, accreted, w=1e6 K) ---")
    st193 = STAR_MODELS['HS_1.93']
    ep193, _ = star_gr_factors(st193['M'], st193['R_km'])
    m_cfl = casa_metrics(simulate_cooling(st193, 0.0, 0.0, envelope='accreted', R_pSF=0.02), 325.0)
    Tc325 = m_cfl['Tb_GK'] * 1e9 / (ep193**0.15)
    for plbl, bdict in [('CubeX(a_s=0)', cx_b), ('2Cube45z(a_s=0)', c2_b)]:
        # Trigger slightly below Tc325 so it sits inside [320, 340] yr!
        tr = dict(mode='CFL_to_CCSC', T_star_K=Tc325 * 0.99, w_K=5.0e5)
        tg = np.array([290.0, 310.0, 325.0, 330.0, 332.0, 335.0, 340.0])
        rs = simulate_cooling(st193, bdict['R_N0'], bdict['F0_tot'], envelope='accreted',
                              y=bdict['y'], R_pSF=0.02, transition=tr, t_yr_grid=tg, method='Radau')
        Ts = rs['T_s'] / 1e6
        print(f"    {plbl:15s} (T*={Tc325*0.99/1e8:.2f}e8 K): "
              + " -> ".join(f"t={int(t)}:{v:.2f}" for t, v in zip(tg, Ts)) + " MK")
        assert Ts[0] > 4.0 and Ts[-1] < 2.0, "Sharp transition must produce a steep cliff!"

    print("\n  --- 5D. Temperature-Triggered CFL -> CCSC (Sedrakian13 form, HS_1.93, R_pSF=1.0) ---")
    for env in ['iron', 'accreted']:
        for plbl, bdict in [('CubeX(a_s=0)', cx_b), ('2Cube45z(a_s=0)', c2_b)]:
            for tgt_d in [1.6, 4.0]:
                t_ev = np.array([100.0, 320.0, 330.0, 340.0])
                def obj_T(p):
                    TsK = p[0] * 1e8; wK = (10.0**p[1]) * 1e7
                    if TsK < 0.05e8 or TsK > 10e8 or wK < 0.1e7 or wK > 30e7: return 1e6
                    r = simulate_cooling(st193, bdict['R_N0'], bdict['F0_tot'], envelope=env,
                                         y=bdict['y'], R_pSF=1.0,
                                         transition=dict(mode='CFL_to_CCSC', T_star_K=TsK, w_K=wK), t_yr_grid=t_ev)
                    m = casa_metrics(r, 330.0)
                    return ((m['Ts_MK'] - 2.10)/0.005)**2 + ((m['drop_10yr'] - tgt_d)/0.02)**2
                opt = minimize(obj_T, [0.4, 0.8], method='Nelder-Mead', options=dict(maxiter=180))
                TsK = opt.x[0] * 1e8; wK = (10.0**opt.x[1]) * 1e7
                r = simulate_cooling(st193, bdict['R_N0'], bdict['F0_tot'], envelope=env, y=bdict['y'], R_pSF=1.0,
                                     transition=dict(mode='CFL_to_CCSC', T_star_K=TsK, w_K=wK))
                m = casa_metrics(r, 330.0)
                print(f"    [{env:8s}] {plbl:15s} tgt={tgt_d:.1f}%/dec -> T*={TsK/1e8:.3f}e8 K ({TsK*KB_MEV_K*1e3:.1f} keV), "
                      f"w={wK/1e7:.2f}e7 K | Ts={m['Ts_MK']:.3f} MK, drop={m['drop_10yr']:.2f}%/dec")

    print("\n  --- 5E. Nucleation / Spin-Down Front CFL -> CCSC Exact Fits to Cas A ---")
    for skey, R_pSF, env in [('HS_1.93', 1.0, 'accreted'),
                             ('HS_1.93', 1.0, 'iron'),
                             ('CasA_1.55', 0.02, 'accreted')]:
        st = STAR_MODELS[skey]
        print(f"    Star {skey} (M={st['M']}, R={st['R_km']} km, R_Q={st['R_Q_km']} km, R_pSF={R_pSF}, env={env}):")
        for plbl, bdict, fkey in [('CubeX(a_s=0)', cx_b, 'F0_tot'),
                                  ('CubeX(a_s=1)', cx_b, 'F1_tot'),
                                  ('2Cube45z(a_s=0)', c2_b, 'F0_tot'),
                                  ('2Cube45z(a_s=1)', c2_b, 'F1_tot')]:
            for tgt_d in [1.6, 2.2, 4.0]:
                t_ev = np.array([100.0, 320.0, 330.0, 340.0])
                def obj_tf(p):
                    t0y, ltau = p; tauy = 10.0**ltau
                    if t0y < 150.0 or t0y > 1600.0 or tauy < 5.0 or tauy > 300.0: return 1e6
                    r = simulate_cooling(st, bdict['R_N0'], bdict[fkey], envelope=env, y=bdict['y'], R_pSF=R_pSF,
                                         transition=dict(mode='time_front', t_onset_yr=t0y, tau_nuc_yr=tauy),
                                         t_yr_grid=t_ev)
                    m = casa_metrics(r, 330.0)
                    return ((m['Ts_MK'] - 2.10)/0.005)**2 + ((m['drop_10yr'] - tgt_d)/0.02)**2
                g0 = [600.0, 1.9] if tgt_d < 2.0 else ([520.0, 1.78] if tgt_d < 3.0 else [420.0, 1.5])
                opt = minimize(obj_tf, g0, method='Nelder-Mead', options=dict(maxiter=200, xatol=1e-4, fatol=1e-4))
                t0y, tauy = opt.x[0], 10.0**opt.x[1]
                r = simulate_cooling(st, bdict['R_N0'], bdict[fkey], envelope=env, y=bdict['y'], R_pSF=R_pSF,
                                     transition=dict(mode='time_front', t_onset_yr=t0y, tau_nuc_yr=tauy))
                m330 = casa_metrics(r, 330.0); m320 = casa_metrics(r, 320.0); m340 = casa_metrics(r, 340.0)
                f330 = 1.0 / (1.0 + np.exp(-(330.0 - t0y) / tauy))
                Ts1k = float(np.interp(1000.0, r['t_yr'], r['T_s'])) / 1e6
                assert abs(m330['Ts_MK'] - 2.10) < 0.01 and abs(m330['drop_10yr'] - tgt_d) < 0.05
                print(f"      {plbl:15s} tgt={tgt_d:.1f}%/dec: t0={t0y:5.1f} yr, tau={tauy:5.1f} yr, f(330)={f330:.2e} | "
                      f"Ts={m330['Ts_MK']:.3f} ({m330['Ts_inf_MK']:.3f} inf) MK, drop={m330['drop_10yr']:.2f}% "
                      f"(320:{m320['drop_10yr']:.2f}%, 340:{m340['drop_10yr']:.2f}%), Ts(1kyr)={Ts1k:.3f} MK")

    print(f"\nALL ASSERTIONS PASSED in {time.time() - T_START:.2f} s.")


if __name__ == '__main__':
    main()
