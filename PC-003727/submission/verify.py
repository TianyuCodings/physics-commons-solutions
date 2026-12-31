#!/usr/bin/env python3
"""
Self-contained verification script for PC-3727 (PC-003727, revision of issue #14934):
Quasiparticle spectra, gapless phase-space weights, finite-T specific heat,
converged direct Urca neutrino emissivity (with error bars and convergence studies
over eta_E, L, N, N_rays, R_cut, ds, and 1/mu curvature detuning), exact-norm
Pell-Pythagorean 2Cube45z periodic approximants, and GR compact-star cooling /
Cassiopeia A physical obstruction & latent-heat audit for CubeX and 2Cube45z.

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external libs).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import eigh
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize

# Keep concurrency modest so runtime stays fast without oversubscribing shared containers
N_WORKERS = min(os.cpu_count() or 1, 8)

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
HBARC_MEV_FM = 197.3269804
HBAR_MEV_S = 6.582119569e-22
GF_MEV = 1.1663787e-11      # MeV^-2
COS_THETA_C = 0.974
TAN2_THETA_C = (1.0 - COS_THETA_C**2) / (COS_THETA_C**2)
CONV_EPS = MEV_ERG / (HBARC_MEV_CM**3 * HBAR_MEV_S)
CONV_CV = (KB_MEV_K**2) * (MEV_ERG / (HBARC_MEV_CM**3))
CONV_OM_ERG_CM3 = MEV_ERG / (HBARC_MEV_CM**3)      # MeV^4 -> erg cm^-3
CONV_OM_MEV_FM3 = 1.0 / (HBARC_MEV_FM**3)          # MeV^4 -> MeV fm^-3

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


def gl_condensation_energy(phase, y, mu=500.0, Delta_CFL=25.0):
    """Rajagopal & Sharma (2006) Eq. (2000): Omega_CCSC - Omega_unp in MeV^4, MeV fm^-3, erg cm^-3."""
    p = GL_PARAMS[phase]
    dmu = y / 8.0
    Delta_2SC = (2.0 ** (1.0 / 3.0)) * Delta_CFL
    alpha = -0.5 * np.log(Delta_2SC**2 / (4.0 * dmu**2 * (ETA_Q**2 - 1.0)))
    x = gl_delta_over_dmu(phase, y, Delta_CFL)
    x2 = x * x
    dimless = 2.0 * p['P'] * alpha * x2 + 0.5 * p['b_eff'] * x2**2 + (1.0 / 3.0) * p['g_eff'] * x2**3
    om_mev4 = (2.0 * mu**2 / (np.pi**2)) * (dmu**2) * dimless
    return dict(MeV4=float(om_mev4), MeV_fm3=float(om_mev4 * CONV_OM_MEV_FM3),
                erg_cm3=float(om_mev4 * CONV_OM_ERG_CM3))


def fibonacci_rays(N_rays, seed=2026):
    rng = np.random.default_rng(seed)
    idx = np.arange(N_rays) + 0.5
    cz = 1.0 - 2.0 * idx / N_rays
    sz = np.sqrt(1.0 - cz**2)
    phi = np.pi * (1.0 + np.sqrt(5.0)) * idx
    v_dirs = np.stack([sz * np.cos(phi), sz * np.sin(phi), cz], axis=1)
    r0s = rng.uniform(0.0, 2.0 * np.pi / K0, size=(N_rays, 3))
    return v_dirs, r0s


def _halton_seq(n, base):
    out = np.empty(n, dtype=np.float64)
    for i in range(n):
        f = 1.0; r = 0.0; k = i + 1
        while k > 0:
            f /= base; r += f * (k % base); k //= base
        out[i] = r
    return out


def wedge_rays(symmetry, N_rays):
    """
    Nested deterministic 5D Halton quasi-random rays inside the exact crystal irreducible wedge:
      - 'CubeX' (8-fold D_2h: v_z >= 0, phi in [-pi/4, pi/4]) -> N_equiv = 8 * N_rays
      - '2Cube45z' (16-fold D_4h: v_z >= 0, phi in [0, pi/4]) -> N_equiv = 16 * N_rays
      - '2Cube45z_rot' (8-fold C_4h: v_z >= 0, phi in [0, pi/2]) -> N_equiv = 8 * N_rays
    Every prefix [:k] (k = 32, 64, 128, ...) is itself a balanced low-discrepancy sample.
    """
    cz = _halton_seq(N_rays, 2)
    sz = np.sqrt(1.0 - cz**2)
    u_phi = _halton_seq(N_rays, 3)
    if symmetry == 'CubeX':
        phi = -0.25 * np.pi + 0.5 * np.pi * u_phi
    elif symmetry == '2Cube45z':
        phi = 0.25 * np.pi * u_phi
    elif symmetry == '2Cube45z_rot':
        phi = 0.5 * np.pi * u_phi
    else:
        raise ValueError(symmetry)
    v_dirs = np.stack([sz * np.cos(phi), sz * np.sin(phi), cz], axis=1)
    r0s = (2.0 * np.pi / K0) * np.stack([_halton_seq(N_rays, 5),
                                         _halton_seq(N_rays, 7),
                                         _halton_seq(N_rays, 11)], axis=1)
    return v_dirs, r0s


# =============================================================================
# 1. CONDENSATE FIELDS & EXACT ZERO-ENERGY BENCHMARKS (UNPAIRED & 2PW)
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


def exact_unpaired_transfer_matrix(L_per=10.0, n_steps=128, alpha_s_list=(0.0, 0.5, 1.0)):
    """Exact E=0 (eta_E -> 0+) transfer-matrix Bloch check for unpaired matter."""
    ds = L_per / n_steps
    s_grid = np.arange(n_steps) * ds
    # Exact diagonal transfer matrices for Delta = 0 at E = 0:
    # M1 = diag(0, +2i, -2i), M2 = diag(+2i, 0), M3 = diag(0, -2i)
    T1 = np.zeros((n_steps + 1, 3, 3), dtype=np.complex128)
    T2 = np.zeros((n_steps + 1, 2, 2), dtype=np.complex128)
    T3 = np.zeros((n_steps + 1, 2, 2), dtype=np.complex128)
    s_all = np.arange(n_steps + 1) * ds
    T1[:, 0, 0] = 1.0; T1[:, 1, 1] = np.exp(2j * s_all); T1[:, 2, 2] = np.exp(-2j * s_all)
    T2[:, 0, 0] = np.exp(2j * s_all); T2[:, 1, 1] = 1.0
    T3[:, 0, 0] = 1.0; T3[:, 1, 1] = np.exp(-2j * s_all)

    def extract_modes(T, J_diag):
        evals, evecs = np.linalg.eig(T[-1])
        modes = []
        for j, lam in enumerate(evals):
            if abs(abs(lam) - 1.0) < 1e-8:
                c = evecs[:, j]
                kB = np.angle(lam) / L_per
                Psi = np.einsum('nij,j->ni', T[:-1], c)
                u_s = Psi * np.exp(-1j * kB * s_grid)[:, None]
                norm2 = float(np.mean(np.sum(np.abs(u_s)**2, axis=1)))
                u_s /= np.sqrt(norm2); c_n = c / np.sqrt(norm2)
                vF = float(np.real(np.sum(J_diag * (np.abs(c_n)**2))))
                modes.append((kB, vF, np.mean(np.abs(u_s)**2, axis=0), u_s))
        return modes

    m1 = extract_modes(T1, np.array([1.0, -1.0, -1.0]))
    m2 = extract_modes(T2, np.array([1.0, -1.0]))
    m3 = extract_modes(T3, np.array([1.0, -1.0]))
    dos = dict(u_r=sum(w[0]/abs(v) for _, v, w, _ in m1),
               d_g=sum(w[1]/abs(v) for _, v, w, _ in m1),
               s_b=sum(w[2]/abs(v) for _, v, w, _ in m1),
               d_r=sum(w[0]/abs(v) for _, v, w, _ in m2),
               u_b=sum(w[0]/abs(v) for _, v, w, _ in m3))
    G = np.fft.fftshift(np.fft.fftfreq(n_steps, d=ds)) * (2.0 * np.pi)
    mu_e = 2.0

    def pair_F(md, cd, mu_m, cu, kap):
        F = 0.0
        for kd, vd, _, ud in md:
            for ku, vu, _, uu in mu_m:
                Mp = np.fft.fftshift(np.fft.fft(ud[:, cd] * np.conj(uu[:, cu]))) / n_steps
                cp = ((kd - ku) + G) / mu_e - kap
                msk = (cp >= -1.0) & (cp <= 1.0)
                F += float(np.sum(((1.0 - cp[msk]) + kap * cp[msk]) * (np.abs(Mp[msk])**2))) / (abs(vd) * abs(vu))
        return F

    def blue_F(mu_m, cu, kap):
        F = 0.0
        for ku, vu, _, uu in mu_m:
            Cm = np.fft.fftshift(np.fft.fft(uu[:, cu])) / n_steps
            cm = (2.0 - ku - G) / mu_e - kap
            msk = (cm >= -1.0) & (cm <= 1.0)
            F += float(np.sum(((1.0 - cm[msk]) + kap * cm[msk]) * (np.abs(Cm[msk])**2))) / abs(vu)
        return F

    F_out = {}
    for a_s in alpha_s_list:
        kap = 2.0 * a_s / (3.0 * np.pi)
        fb = blue_F(m3, 0, kap); fg = pair_F(m1, 1, m2, 1, kap); fr = pair_F(m2, 0, m1, 0, kap)
        F_out[a_s] = dict(b=fb, g=fg, r=fr, tot=fb + fg + fr)
    return dos, F_out


def analytic_2pw_dos(Delta_tilde, E_tilde=0.0, eta_broad=0.0, n_z=1001):
    """Exact analytic 2PW DOS from the exact Sector-1 cubic and Sector-2/3 quadratic."""
    if eta_broad > 0.0:
        cs, wt = np.polynomial.legendre.leggauss(120)
        wt = 0.5 * wt
        z = E_tilde + 1j * eta_broad
        R_ur = R_dg = R_sb = R_dr = 0.0
        for c, w_i in zip(cs, wt):
            a = z - ETA_Q * c
            w_roots = np.roots([1.0, -2.0 * a, 2.0 * Delta_tilde**2 - 4.0, 8.0 * a])
            g1 = g2 = g3 = 0.0j
            for j in range(3):
                wj = w_roots[j]
                dP = np.prod([wj - w_roots[m] for m in range(3) if m != j])
                sgn = 1.0 if np.imag(wj - z) > 0 else -1.0
                r1 = -(wj**2 - 4.0) / dP
                r2 = -((2.0 * a - wj) * (wj + 2.0) - Delta_tilde**2) / dP
                r3 = -((2.0 * a - wj) * (wj - 2.0) - Delta_tilde**2) / dP
                g1 += r1 * sgn; g2 += r2 * sgn; g3 += r3 * sgn
            R_ur += w_i * np.real(-g1); R_dg += w_i * np.real(-g2); R_sb += w_i * np.real(-g3)
            u2 = z + 1.0 - ETA_Q * c
            R_dr += w_i * np.real(u2 / (np.sqrt(u2 - Delta_tilde) * np.sqrt(u2 + Delta_tilde)))
        return dict(u_r=float(R_ur), d_g=float(R_dg), s_b=float(R_sb),
                    d_r=float(R_dr), u_g=float(R_dr), u_b=float(R_dr), s_r=float(R_dr), s_g=1.0, d_b=1.0)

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


def exact_2pw_urca(D_tilde, alpha_s_list=(0.0, 0.5, 1.0), n_sub=80):
    """Exact analytic (eta_E -> 0+) 2PW DOS and direct Urca (d->u and s->u) via exact E=0 roots
    with endpoint-desingularized Gauss-Legendre quadrature split at all van Hove / gap edges."""
    q = ETA_Q
    mu_e = 2.0

    # Exact singular points in [-1, 1]: 2x2 gap edges +- (1 +- D)/q and Sector-1 cubic discriminant zeros
    def cub_disc(qc):
        # Discriminant of u^3 + b*u^2 + c*u + d = 0 with b=2*qc, c=2*D^2-4, d=-8*qc
        b = 2.0 * qc; c_ = 2.0 * D_tilde**2 - 4.0; d = -8.0 * qc
        return 18*b*c_*d - 4*(b**3)*d + (b**2)*(c_**2) - 4*(c_**3) - 27*(d**2)

    raw_pts = [-1.0, 1.0]
    for p in [-(1.0 - D_tilde)/q, (1.0 - D_tilde)/q, -(1.0 + D_tilde)/q, (1.0 + D_tilde)/q]:
        if -1.0 < p < 1.0:
            raw_pts.append(p)
    # Locate cubic discriminant roots in (-1, 1)
    grid_d = np.linspace(-1.0, 1.0, 401)
    vals_d = np.array([cub_disc(q * x) for x in grid_d])
    for i in range(len(grid_d) - 1):
        if vals_d[i] * vals_d[i+1] < 0.0:
            raw_pts.append(brentq(lambda x: cub_disc(q * x), grid_d[i], grid_d[i+1], xtol=1e-13))
    pts = sorted(raw_pts)

    # Desingularize 1/sqrt(x-a) and 1/sqrt(b-x) on each subinterval [a,b] via c = a + (b-a)*sin^2(t)
    tg, wg = np.polynomial.legendre.leggauss(n_sub)
    t_01 = 0.25 * np.pi * (tg + 1.0)
    w_01 = 0.25 * np.pi * wg
    s2 = np.sin(t_01)**2
    jac = np.sin(2.0 * t_01)

    cs_list = []; wt_list = []
    for a, b in zip(pts[:-1], pts[1:]):
        if b - a < 1e-12:
            continue
        cs_list.append(a + (b - a) * s2)
        wt_list.append(0.5 * (b - a) * jac * w_01)
    cs = np.concatenate(cs_list); wt = np.concatenate(wt_list)

    F_res = {a: dict(b=0.0, g=0.0, r=0.0, tot=0.0, s_tot=0.0) for a in alpha_s_list}
    dos_res = {k: 0.0 for k in ['u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r']}
    dos_res['s_g'] = 1.0; dos_res['d_b'] = 1.0

    for c, w_i in zip(cs, wt):
        qc = q * c
        # H1A: u_r at k+qc, d_g^c and s_b^c at k-qc
        u1a = np.roots([1.0, 2.0*qc, 2.0*D_tilde**2 - 4.0, -8.0*qc])
        ur_roots = []
        for u in u1a[np.abs(u1a.imag) < 1e-10].real:
            H = np.array([[u + 2.0*qc, D_tilde, D_tilde], [D_tilde, -u + 2.0, 0.0], [D_tilde, 0.0, -u - 2.0]])
            ev, evec = eigh(H)
            vec = evec[:, np.argmin(np.abs(ev))]
            vF = abs(vec[0]**2 - vec[1]**2 - vec[2]**2)
            ur_roots.append((u + 2.0*qc, vF, vec[0]**2))
            dos_res['u_r'] += w_i * (vec[0]**2 / vF)

        # H1B: d_g and s_b at k+qc, u_r^c at k-qc
        u1b = np.roots([1.0, -2.0*qc, 2.0*D_tilde**2 - 4.0, 8.0*qc])
        dg_roots = []; sb_roots = []
        for u in u1b[np.abs(u1b.imag) < 1e-10].real:
            H = np.array([[u - 2.0, 0.0, D_tilde], [0.0, u + 2.0, D_tilde], [D_tilde, D_tilde, -u + 2.0*qc]])
            ev, evec = eigh(H)
            vec = evec[:, np.argmin(np.abs(ev))]
            vF = abs(vec[0]**2 + vec[1]**2 - vec[2]**2)
            dg_roots.append((u, vF, vec[0]**2))
            sb_roots.append((u, vF, vec[1]**2))
            dos_res['d_g'] += w_i * (vec[0]**2 / vF)
            dos_res['s_b'] += w_i * (vec[1]**2 / vF)

        # H2A (d_r)
        dr_roots = []
        if (1.0 - qc)**2 > D_tilde**2:
            sq = np.sqrt((1.0 - qc)**2 - D_tilde**2)
            for sgn in (-1.0, 1.0):
                k = 1.0 + sgn * sq
                H = np.array([[k + qc - 2.0, -D_tilde], [-D_tilde, -(k - qc)]])
                ev, evec = eigh(H)
                vec = evec[:, np.argmin(np.abs(ev))]
                vF = abs(vec[0]**2 - vec[1]**2)
                dr_roots.append((k + qc, vF, vec[0]**2))
                dos_res['d_r'] += w_i * (vec[0]**2 / vF)

        # H2B (u_g)
        ug_roots = []
        if (1.0 + qc)**2 > D_tilde**2:
            sq = np.sqrt((1.0 + qc)**2 - D_tilde**2)
            for sgn in (-1.0, 1.0):
                k = 1.0 + sgn * sq
                H = np.array([[k + qc, -D_tilde], [-D_tilde, -(k - qc) + 2.0]])
                ev, evec = eigh(H)
                vec = evec[:, np.argmin(np.abs(ev))]
                vF = abs(vec[0]**2 - vec[1]**2)
                ug_roots.append((k + qc, vF, vec[0]**2))
                dos_res['u_g'] += w_i * (vec[0]**2 / vF)

        # H3A (u_b)
        ub_roots = []
        if (1.0 - qc)**2 > D_tilde**2:
            sq = np.sqrt((1.0 - qc)**2 - D_tilde**2)
            for sgn in (-1.0, 1.0):
                k = -1.0 + sgn * sq
                H = np.array([[k + qc, -D_tilde], [-D_tilde, -(k - qc) - 2.0]])
                ev, evec = eigh(H)
                vec = evec[:, np.argmin(np.abs(ev))]
                vF = abs(vec[0]**2 - vec[1]**2)
                ub_roots.append((k + qc, vF, vec[0]**2))
                dos_res['u_b'] += w_i * (vec[0]**2 / vF)

        # H3B (s_r)
        sr_roots = []
        if (1.0 + qc)**2 > D_tilde**2:
            sq = np.sqrt((1.0 + qc)**2 - D_tilde**2)
            for sgn in (-1.0, 1.0):
                k = -1.0 + sgn * sq
                H = np.array([[k + qc + 2.0, -D_tilde], [-D_tilde, -(k - qc)]])
                ev, evec = eigh(H)
                vec = evec[:, np.argmin(np.abs(ev))]
                vF = abs(vec[0]**2 - vec[1]**2)
                sr_roots.append((k + qc, vF, vec[0]**2))
                dos_res['s_r'] += w_i * (vec[0]**2 / vF)

        for a_s in alpha_s_list:
            kap = 2.0 * a_s / (3.0 * np.pi)
            def acc_pair(rd, ru, sgn_q=+1.0):
                tot = 0.0
                for pd, vd, wd in rd:
                    for pu, vu, wu in ru:
                        c_e = sgn_q * (pd - pu) / mu_e - kap
                        if -1.0 <= c_e <= 1.0:
                            tot += ((1.0 - c_e) + kap * c_e) * (wd * wu) / (vd * vu)
                return tot
            fb = acc_pair([(2.0, 1.0, 1.0)], ub_roots, +1.0)
            fg = acc_pair(dg_roots, ug_roots, +1.0)
            fr = acc_pair(dr_roots, ur_roots, +1.0)
            fsg = acc_pair([(-2.0, 1.0, 1.0)], ug_roots, -1.0)
            fsb = acc_pair(sb_roots, ub_roots, -1.0)
            fsr = acc_pair(sr_roots, ur_roots, -1.0)
            F_res[a_s]['b'] += w_i * fb; F_res[a_s]['g'] += w_i * fg; F_res[a_s]['r'] += w_i * fr
            F_res[a_s]['tot'] += w_i * (fb + fg + fr)
            F_res[a_s]['s_tot'] += w_i * (fsg + fsb + fsr)
    return dos_res, F_res


# =============================================================================
# 2. EXACT INFINITE-LINE RICCATI SOLVERS (DOS & DIRECT URCA GREEN'S FUNCTION)
# =============================================================================
def solve_riccati_rays(phase, Delta_tilde, E_tilde, eta_broad, v_dirs, r0s,
                       L_burn=None, L_meas=None, ds=0.06, rot_cs=None, sector='both'):
    """Vectorized RK4 integration of 3-flavor coupled-channel Eilenberger-Riccati ODEs (stacked a/b sweeps)."""
    if L_burn is None:
        L_burn = min(400.0, max(30.0, 4.0 / eta_broad))
    if L_meas is None:
        L_meas = min(200.0, max(25.0, 2.5 / eta_broad))
    N_burn = int(np.ceil(L_burn / ds))
    N_meas = int(np.ceil(L_meas / ds))
    s_tot = np.linspace(-N_burn * ds, (N_meas + N_burn) * ds, 2 * N_burn + N_meas + 1)
    h = s_tot[1] - s_tot[0]
    h2 = 0.5 * h
    h6 = h / 6.0
    N_steps = len(s_tot) - 1
    N_rays = v_dirs.shape[0]
    n_steps = N_burn + N_meas
    z = E_tilde + 1j * eta_broad

    rx = r0s[None, :, 0] + s_tot[:, None] * v_dirs[None, :, 0]
    ry = r0s[None, :, 1] + s_tot[:, None] * v_dirs[None, :, 1]
    rz = r0s[None, :, 2] + s_tot[:, None] * v_dirs[None, :, 2]
    D2_g, D3_g = gap_fields(phase, rx, ry, rz, Delta_tilde, rot_cs=rot_cs)
    sm = s_tot[:-1] + h2
    D2_m, D3_m = gap_fields(phase,
                            r0s[None, :, 0] + sm[:, None] * v_dirs[None, :, 0],
                            r0s[None, :, 1] + sm[:, None] * v_dirs[None, :, 1],
                            r0s[None, :, 2] + sm[:, None] * v_dirs[None, :, 2],
                            Delta_tilde, rot_cs=rot_cs)

    is_real = np.isrealobj(D2_g) and np.isrealobj(D3_g)
    stop_g = N_burn - 1 if N_burn > 0 else None
    if is_real:
        D2_ab_g = np.concatenate([D2_g[:n_steps + 1], D2_g[N_steps:stop_g:-1]], axis=1)
        D3_ab_g = np.concatenate([D3_g[:n_steps + 1], D3_g[N_steps:stop_g:-1]], axis=1)
        D2_ab_m = np.concatenate([D2_m[:n_steps],     D2_m[N_steps - 1:stop_g:-1]], axis=1)
        D3_ab_m = np.concatenate([D3_m[:n_steps],     D3_m[N_steps - 1:stop_g:-1]], axis=1)
        mD2_g = -1j * D2_ab_g; mD3_g = -1j * D3_ab_g
        mD2_m = -1j * D2_ab_m; mD3_m = -1j * D3_ab_m
        mC2_g, mC3_g, mC2_m, mC3_m = mD2_g, mD3_g, mD2_m, mD3_m
    else:
        D2_ab_g = np.concatenate([D2_g[:n_steps + 1], np.conj(D2_g[N_steps:stop_g:-1])], axis=1)
        D3_ab_g = np.concatenate([D3_g[:n_steps + 1], np.conj(D3_g[N_steps:stop_g:-1])], axis=1)
        D2_ab_m = np.concatenate([D2_m[:n_steps],     np.conj(D2_m[N_steps - 1:stop_g:-1])], axis=1)
        D3_ab_m = np.concatenate([D3_m[:n_steps],     np.conj(D3_m[N_steps - 1:stop_g:-1])], axis=1)
        mD2_g = -1j * D2_ab_g; mD3_g = -1j * D3_ab_g
        mD2_m = -1j * D2_ab_m; mD3_m = -1j * D3_ab_m
        mC2_g = -1j * np.conj(D2_ab_g); mC3_g = -1j * np.conj(D3_ab_g)
        mC2_m = -1j * np.conj(D2_ab_m); mC3_m = -1j * np.conj(D3_ab_m)

    w_t = np.ones(N_meas + 1); w_t[0] = w_t[-1] = 0.5; w_t /= np.sum(w_t)
    out = {}

    if sector in ('both', '1'):
        c2 = 2j * (z - 1.0); c3 = 2j * (z + 1.0)
        if np.ndim(c2) > 0:
            c2 = np.concatenate([c2, c2]); c3 = np.concatenate([c3, c3])
        u2 = np.zeros(2 * N_rays, dtype=np.complex128)
        u3 = np.zeros(2 * N_rays, dtype=np.complex128)
        u2s = np.empty((N_meas + 1, 2 * N_rays), dtype=np.complex128)
        u3s = np.empty((N_meas + 1, 2 * N_rays), dtype=np.complex128)
        for n in range(n_steps):
            if n >= N_burn:
                u2s[n - N_burn] = u2; u3s[n - N_burn] = u3
            md2c, md3c, mc2c, mc3c = mD2_g[n], mD3_g[n], mC2_g[n], mC3_g[n]
            md2m, md3m, mc2m, mc3m = mD2_m[n], mD3_m[n], mC2_m[n], mC3_m[n]
            md2n, md3n, mc2n, mc3n = mD2_g[n + 1], mD3_g[n + 1], mC2_g[n + 1], mC3_g[n + 1]
            S = mc3c * u2 + mc2c * u3
            k12 = (c2 + S) * u2 + md3c; k13 = (c3 + S) * u3 + md2c
            t2 = u2 + h2 * k12; t3 = u3 + h2 * k13
            S = mc3m * t2 + mc2m * t3
            k22 = (c2 + S) * t2 + md3m; k23 = (c3 + S) * t3 + md2m
            t2 = u2 + h2 * k22; t3 = u3 + h2 * k23
            S = mc3m * t2 + mc2m * t3
            k32 = (c2 + S) * t2 + md3m; k33 = (c3 + S) * t3 + md2m
            t2 = u2 + h * k32; t3 = u3 + h * k33
            S = mc3n * t2 + mc2n * t3
            k42 = (c2 + S) * t2 + md3n; k43 = (c3 + S) * t3 + md2n
            u2 += h6 * (k12 + 2.0 * (k22 + k32) + k42)
            u3 += h6 * (k13 + 2.0 * (k23 + k33) + k43)
        u2s[N_meas] = u2; u3s[N_meas] = u3
        a2s, a3s = u2s[:, :N_rays], u3s[:, :N_rays]
        b2s, b3s = u2s[::-1, N_rays:], u3s[::-1, N_rays:]

        assert np.max(np.abs(a2s)**2 + np.abs(a3s)**2) < 1.0 + 1e-8
        assert np.max(np.abs(b2s)**2 + np.abs(b3s)**2) < 1.0 + 1e-8
        ab2 = a2s * b2s; ab3 = a3s * b3s; ab = ab2 + ab3; den = 1.0 - ab
        out['u_r'] = np.tensordot(w_t, np.real((1.0 + ab) / den), axes=(0, 0))
        out['d_g'] = np.tensordot(w_t, np.real(1.0 + 2.0 * ab2 / den), axes=(0, 0))
        out['s_b'] = np.tensordot(w_t, np.real(1.0 + 2.0 * ab3 / den), axes=(0, 0))

    if sector in ('both', '23'):
        c23 = 2j * (z + 1.0)
        if np.ndim(c23) > 0:
            c23 = np.tile(c23, 4)
        pD23_g = np.concatenate([-mD3_g[:, :N_rays], -mD2_g[:, :N_rays],
                                 -mD3_g[:, N_rays:], -mD2_g[:, N_rays:]], axis=1)
        pD23_m = np.concatenate([-mD3_m[:, :N_rays], -mD2_m[:, :N_rays],
                                 -mD3_m[:, N_rays:], -mD2_m[:, N_rays:]], axis=1)
        if is_real:
            pC23_g, pC23_m = pD23_g, pD23_m
        else:
            pC23_g = np.concatenate([-mC3_g[:, :N_rays], -mC2_g[:, :N_rays],
                                     -mC3_g[:, N_rays:], -mC2_g[:, N_rays:]], axis=1)
            pC23_m = np.concatenate([-mC3_m[:, :N_rays], -mC2_m[:, :N_rays],
                                     -mC3_m[:, N_rays:], -mC2_m[:, N_rays:]], axis=1)
        u23 = np.zeros(4 * N_rays, dtype=np.complex128)
        u23s = np.empty((N_meas + 1, 4 * N_rays), dtype=np.complex128)
        for n in range(n_steps):
            if n >= N_burn:
                u23s[n - N_burn] = u23
            dc, cc = pD23_g[n], pC23_g[n]
            dm, cm = pD23_m[n], pC23_m[n]
            dn, cn = pD23_g[n + 1], pC23_g[n + 1]
            k1 = (c23 + cc * u23) * u23 + dc; t = u23 + h2 * k1
            k2 = (c23 + cm * t) * t + dm;     t = u23 + h2 * k2
            k3 = (c23 + cm * t) * t + dm;     t = u23 + h * k3
            k4 = (c23 + cn * t) * t + dn
            u23 += h6 * (k1 + 2.0 * (k2 + k3) + k4)
        u23s[N_meas] = u23
        ab_2 = u23s[:, :N_rays] * u23s[::-1, 2 * N_rays:3 * N_rays]
        ab_3 = u23s[:, N_rays:2 * N_rays] * u23s[::-1, 3 * N_rays:]
        R2 = np.tensordot(w_t, np.real((1.0 + ab_2) / (1.0 - ab_2)), axes=(0, 0))
        R3 = np.tensordot(w_t, np.real((1.0 + ab_3) / (1.0 - ab_3)), axes=(0, 0))
        out['d_r'] = R2; out['u_g'] = R2
        out['u_b'] = R3; out['s_r'] = R3
    return out


def exact_Kq_kernel(r_arr, kap, mu_e=2.0, strange=False):
    """Exact closed-form integral 2*pi * int_{-1}^{1} dc [(1-c)+kap*c] * mu_e * exp(-i * q_e(c) * r)."""
    sgn = -1.0 if strange else 1.0
    x = sgn * mu_e * r_arr
    small = np.abs(x) < 1e-4
    xs = np.where(small, 1.0, x)
    I0 = np.where(small, 2.0 - (x**2)/3.0 + (x**4)/60.0, 2.0 * np.sin(xs) / xs)
    I1 = np.where(small, -2j * x / 3.0 + 2j * (x**3) / 15.0,
                  2j * (xs * np.cos(xs) - np.sin(xs)) / (xs**2))
    return (2.0 * np.pi * mu_e) * np.exp(-1j * x * kap) * (I0 - (1.0 - kap) * I1)


def _riccati_pole_state(D2_g, D3_g, D2_m, D3_m, eta, N_burn, N_cut, N_meas, N_win, h,
                        stride_s=5, E1_shift=0.0, E2_shift=0.0):
    """Solve Riccati fields and step propagators for one pole z = E + i*eta (stacked a/b RK4, 2D <18 MB)."""
    N_tot = D2_g.shape[0] - 1
    K = D2_g.shape[1]
    z1 = E1_shift + 1j * eta
    z2 = E2_shift + 1j * eta
    h2 = 0.5 * h
    h6 = h / 6.0
    n_steps = N_burn + N_win - 1
    is_real = np.isrealobj(D2_g) and np.isrealobj(D3_g)
    stop_g = N_burn - 1 if N_burn > 0 else None

    if is_real:
        D2_ab_g = np.concatenate([D2_g[:n_steps + 1], D2_g[N_tot:stop_g:-1]], axis=1)
        D3_ab_g = np.concatenate([D3_g[:n_steps + 1], D3_g[N_tot:stop_g:-1]], axis=1)
        D2_ab_m = np.concatenate([D2_m[:n_steps],     D2_m[N_tot - 1:stop_g:-1]], axis=1)
        D3_ab_m = np.concatenate([D3_m[:n_steps],     D3_m[N_tot - 1:stop_g:-1]], axis=1)
        mD2_g = -1j * D2_ab_g; mD3_g = -1j * D3_ab_g
        mD2_m = -1j * D2_ab_m; mD3_m = -1j * D3_ab_m
        mC2_g, mC3_g, mC2_m, mC3_m = mD2_g, mD3_g, mD2_m, mD3_m
    else:
        D2_ab_g = np.concatenate([D2_g[:n_steps + 1], np.conj(D2_g[N_tot:stop_g:-1])], axis=1)
        D3_ab_g = np.concatenate([D3_g[:n_steps + 1], np.conj(D3_g[N_tot:stop_g:-1])], axis=1)
        D2_ab_m = np.concatenate([D2_m[:n_steps],     np.conj(D2_m[N_tot - 1:stop_g:-1])], axis=1)
        D3_ab_m = np.concatenate([D3_m[:n_steps],     np.conj(D3_m[N_tot - 1:stop_g:-1])], axis=1)
        mD2_g = -1j * D2_ab_g; mD3_g = -1j * D3_ab_g
        mD2_m = -1j * D2_ab_m; mD3_m = -1j * D3_ab_m
        mC2_g = -1j * np.conj(D2_ab_g); mC3_g = -1j * np.conj(D3_ab_g)
        mC2_m = -1j * np.conj(D2_ab_m); mC3_m = -1j * np.conj(D3_ab_m)

    # Sector 1A at z1: stacked forward (a2,a3) and backward (b2,b3) in ONE 2K RK4 sweep
    c2 = 2j * (z1 - 1.0); c3 = 2j * (z1 + 1.0)
    u2 = np.zeros(2 * K, dtype=np.complex128); u3 = np.zeros(2 * K, dtype=np.complex128)
    u2w = np.empty((N_win, 2 * K), dtype=np.complex128); u3w = np.empty((N_win, 2 * K), dtype=np.complex128)
    for n in range(n_steps):
        if n >= N_burn:
            u2w[n - N_burn] = u2; u3w[n - N_burn] = u3
        md2c, md3c, mc2c, mc3c = mD2_g[n], mD3_g[n], mC2_g[n], mC3_g[n]
        md2m, md3m, mc2m, mc3m = mD2_m[n], mD3_m[n], mC2_m[n], mC3_m[n]
        md2n, md3n, mc2n, mc3n = mD2_g[n + 1], mD3_g[n + 1], mC2_g[n + 1], mC3_g[n + 1]
        S = mc3c * u2 + mc2c * u3
        k12 = (c2 + S) * u2 + md3c; k13 = (c3 + S) * u3 + md2c
        t2 = u2 + h2 * k12; t3 = u3 + h2 * k13
        S = mc3m * t2 + mc2m * t3
        k22 = (c2 + S) * t2 + md3m; k23 = (c3 + S) * t3 + md2m
        t2 = u2 + h2 * k22; t3 = u3 + h2 * k23
        S = mc3m * t2 + mc2m * t3
        k32 = (c2 + S) * t2 + md3m; k33 = (c3 + S) * t3 + md2m
        t2 = u2 + h * k32; t3 = u3 + h * k33
        S = mc3n * t2 + mc2n * t3
        k42 = (c2 + S) * t2 + md3n; k43 = (c3 + S) * t3 + md2n
        u2 += h6 * (k12 + 2.0 * (k22 + k32) + k42)
        u3 += h6 * (k13 + 2.0 * (k23 + k33) + k43)
    u2w[N_win - 1] = u2; u3w[N_win - 1] = u3
    a2w, a3w = u2w[:, :K], u3w[:, :K]
    b2w, b3w = u2w[::-1, K:], u3w[::-1, K:]

    # Sectors 2A and 3A: stacked (a_2, a_3, b_2, b_3) in ONE 4K RK4 sweep
    c23 = 2j * (z2 + 1.0)
    pD23_g = np.concatenate([-mD3_g[:, :K], -mD2_g[:, :K], -mD3_g[:, K:], -mD2_g[:, K:]], axis=1)
    pD23_m = np.concatenate([-mD3_m[:, :K], -mD2_m[:, :K], -mD3_m[:, K:], -mD2_m[:, K:]], axis=1)
    if is_real:
        pC23_g, pC23_m = pD23_g, pD23_m
    else:
        pC23_g = np.concatenate([-mC3_g[:, :K], -mC2_g[:, :K], -mC3_g[:, K:], -mC2_g[:, K:]], axis=1)
        pC23_m = np.concatenate([-mC3_m[:, :K], -mC2_m[:, :K], -mC3_m[:, K:], -mC2_m[:, K:]], axis=1)
    u23 = np.zeros(4 * K, dtype=np.complex128); u23w = np.empty((N_win, 4 * K), dtype=np.complex128)
    for n in range(n_steps):
        if n >= N_burn:
            u23w[n - N_burn] = u23
        dc, cc = pD23_g[n], pC23_g[n]
        dm, cm = pD23_m[n], pC23_m[n]
        dn, cn = pD23_g[n + 1], pC23_g[n + 1]
        k1 = (c23 + cc * u23) * u23 + dc; t = u23 + h2 * k1
        k2 = (c23 + cm * t) * t + dm;     t = u23 + h2 * k2
        k3 = (c23 + cm * t) * t + dm;     t = u23 + h * k3
        k4 = (c23 + cn * t) * t + dn
        u23 += h6 * (k1 + 2.0 * (k2 + k3) + k4)
    u23w[N_win - 1] = u23
    a_2, a_3 = u23w[:, :K], u23w[:, K:2 * K]
    b_2, b_3 = u23w[::-1, 2 * K:3 * K], u23w[::-1, 3 * K:]

    D2w = D2_g[N_burn : N_burn + N_win]
    D3w = D3_g[N_burn : N_burn + N_win]
    idx0 = np.arange(N_cut, N_cut + N_meas, stride_s)
    M = len(idx0)

    ap1 = 1j*z1 - 1j*(D3w*b2w + D2w*b3w)
    ap2 = 1j*(z2 + 2.0) + 1j*(D3w*b_2)
    ap3 = 1j*z2 + 1j*(D2w*b_3)
    am2 = -1j*z2 - 1j*(np.conj(D3w)*a_2)
    am3 = -1j*(z2 + 2.0) - 1j*(np.conj(D2w)*a_3)
    step_p1 = np.exp(0.5 * h * (ap1[:-1] + ap1[1:]))
    step_p2 = np.exp(0.5 * h * (ap2[:-1] + ap2[1:]))
    step_p3 = np.exp(0.5 * h * (ap3[:-1] + ap3[1:]))
    step_m2 = np.exp(-0.5 * h * (am2[:-1] + am2[1:]))
    step_m3 = np.exp(-0.5 * h * (am3[:-1] + am3[1:]))

    B00 = -1j*(z1 - 2.0) + 1j*np.conj(D3w)*a2w; B01 = 1j*np.conj(D3w)*a3w
    B10 =  1j*np.conj(D2w)*a2w;                 B11 = -1j*(z1 + 2.0) + 1j*np.conj(D2w)*a3w
    O00 = -0.5*h*(B00[:-1] + B00[1:]); O01 = -0.5*h*(B01[:-1] + B01[1:])
    O10 = -0.5*h*(B10[:-1] + B10[1:]); O11 = -0.5*h*(B11[:-1] + B11[1:])
    tr = 0.5*(O00 + O11); A00 = O00 - tr; A11 = O11 - tr
    mu2 = np.sqrt(-(A00*A11 - O01*O10) + 0j)
    etr = np.exp(tr); cmu = np.cosh(mu2)
    smu = np.where(np.abs(mu2) > 1e-12,
                   np.sinh(mu2) / np.where(np.abs(mu2) > 1e-12, mu2, 1.0),
                   1.0 + mu2**2/6.0)
    U00 = etr*(cmu + smu*A00); U01 = etr*(smu*O01)
    U10 = etr*(smu*O10);       U11 = etr*(cmu + smu*A11)

    a2_0, a3_0, b2_0, b3_0 = a2w[idx0], a3w[idx0], b2w[idx0], b3w[idx0]
    a22_0, b22_0 = a_2[idx0], b_2[idx0]
    a33_0, b33_0 = a_3[idx0], b_3[idx0]
    return dict(
        a2w=a2w, a3w=a3w, b2w=b2w, b3w=b3w, a_2=a_2, b_2=b_2, a_3=a_3, b_3=b_3,
        step_p1=step_p1, step_p2=step_p2, step_p3=step_p3, step_m2=step_m2, step_m3=step_m3,
        U00=U00, U01=U01, U10=U10, U11=U11, idx0=idx0,
        a2_0=a2_0, a3_0=a3_0, b2_0=b2_0, b3_0=b3_0, den1_0=1.0 - (a2_0*b2_0 + a3_0*b3_0),
        a22_0=a22_0, b22_0=b22_0, den2_0=1.0 - a22_0*b22_0,
        a33_0=a33_0, b33_0=b33_0, den3_0=1.0 - a33_0*b33_0,
        P1=np.ones((M, K), dtype=np.complex128), P2=np.ones((M, K), dtype=np.complex128),
        P3=np.ones((M, K), dtype=np.complex128), Q2=np.ones((M, K), dtype=np.complex128),
        Q3=np.ones((M, K), dtype=np.complex128),
        F00=np.ones((M, K), dtype=np.complex128), F01=np.zeros((M, K), dtype=np.complex128),
        F10=np.zeros((M, K), dtype=np.complex128), F11=np.ones((M, K), dtype=np.complex128),
    )


def _step_spectral_slice(st, m, N_cut):
    """Evaluate 2D (M, K) spectral slice at lag m and advance propagators in-place (L2-cache resident)."""
    inv2pi = 1.0 / (2.0 * np.pi)
    idx = st['idx0'] + m
    if m == 0:
        a2_0, a3_0, b2_0, b3_0, d1 = st['a2_0'], st['a3_0'], st['b2_0'], st['b3_0'], st['den1_0']
        ur = np.real((1.0 + (a2_0*b2_0 + a3_0*b3_0)) / d1) * inv2pi
        dg = np.real(1.0 + 2.0*a2_0*b2_0 / d1) * inv2pi
        sb = np.real(1.0 + 2.0*a3_0*b3_0 / d1) * inv2pi
        dr = np.real((1.0 + st['a22_0']*st['b22_0']) / st['den2_0']) * inv2pi
        ub = np.real((1.0 + st['a33_0']*st['b33_0']) / st['den3_0']) * inv2pi
        ug, sr = dr, ub
    else:
        a2_s, a3_s, b2_s, b3_s = st['a2w'][idx], st['a3w'][idx], st['b2w'][idx], st['b3w'][idx]
        d1_s = 1.0 - (a2_s*b2_s + a3_s*b3_s)
        a22_s, b22_s = st['a_2'][idx], st['b_2'][idx]; d2_s = 1.0 - a22_s*b22_s
        a33_s, b33_s = st['a_3'][idx], st['b_3'][idx]; d3_s = 1.0 - a33_s*b33_s
        P1, P2, P3, Q2, Q3 = st['P1'], st['P2'], st['P3'], st['Q2'], st['Q3']
        d1_0, d2_0, d3_0 = st['den1_0'], st['den2_0'], st['den3_0']
        a2_0, a3_0, a22_0, a33_0 = st['a2_0'], st['a3_0'], st['a22_0'], st['a33_0']

        GR_ur_f = (-1j / d1_0) * P1
        GR_dg_f = (-1j / d1_0) * b2_s * P1 * a2_0
        GR_sb_f = (-1j / d1_0) * b3_s * P1 * a3_0
        GR_dr_f = (-1j / d2_0) * P2
        GR_ug_f = (-1j / d2_0) * b22_s * P2 * a22_0
        GR_ub_f = (-1j / d3_0) * P3
        GR_sr_f = (-1j / d3_0) * b33_s * P3 * a33_0

        F00, F01, F10, F11 = st['F00'], st['F01'], st['F10'], st['F11']
        vb0 = F00*b2_s + F01*b3_s; vb1 = F10*b2_s + F11*b3_s
        GR_ur_b = (-1j / d1_s) * (a2_0*vb0 + a3_0*vb1)
        GR_dg_b = -1j * (F00 + vb0 * a2_s / d1_s)
        GR_sb_b = -1j * (F11 + vb1 * a3_s / d1_s)
        GR_dr_b = (-1j / d2_s) * a22_0 * Q2 * b22_s
        GR_ug_b = (-1j / d2_s) * Q2
        GR_ub_b = (-1j / d3_s) * a33_0 * Q3 * b33_s
        GR_sr_b = (-1j / d3_s) * Q3

        c_ = 1j * inv2pi
        ur = c_ * (GR_ur_f - np.conj(GR_ur_b))
        dg = c_ * (GR_dg_f - np.conj(GR_dg_b))
        sb = c_ * (GR_sb_f - np.conj(GR_sb_b))
        dr = c_ * (GR_dr_f - np.conj(GR_dr_b))
        ug = c_ * (GR_ug_f - np.conj(GR_ug_b))
        ub = c_ * (GR_ub_f - np.conj(GR_ub_b))
        sr = c_ * (GR_sr_f - np.conj(GR_sr_b))

    if m < N_cut:
        st['P1'] *= st['step_p1'][idx]; st['P2'] *= st['step_p2'][idx]; st['P3'] *= st['step_p3'][idx]
        st['Q2'] *= st['step_m2'][idx]; st['Q3'] *= st['step_m3'][idx]
        u00, u01, u10, u11 = st['U00'][idx], st['U01'][idx], st['U10'][idx], st['U11'][idx]
        F00, F01, F10, F11 = st['F00'], st['F01'], st['F10'], st['F11']
        st['F00'] = F00*u00 + F01*u10; st['F01'] = F00*u01 + F01*u11
        st['F10'] = F10*u00 + F11*u10; st['F11'] = F10*u01 + F11*u11
    return ur, dg, sb, dr, ug, ub, sr


def riccati_urca_worker(args):
    """Exact infinite-line Riccati DOS and direct Urca (streaming 2D L2-cache correlators, zero 3D RAM)."""
    phase, D, v_dirs, r0s, eta, L_meas, R_cut, ds, stride_s, rot_cs, sharp, E1_shift, E2_shift = args
    L_burn = min(200.0, max(35.0, 2.5 / eta))
    N_burn = int(np.ceil(L_burn / ds))
    N_cut = int(np.ceil(R_cut / ds))
    N_meas = int(np.ceil(L_meas / ds))
    N_win = N_meas + 2 * N_cut + 1
    N_tot = 2 * N_burn + N_win - 1
    s_tot = (np.arange(N_tot + 1) - (N_burn + N_cut)) * ds
    h = ds
    K = v_dirs.shape[0]

    rx = r0s[None, :, 0] + s_tot[:, None] * v_dirs[None, :, 0]
    ry = r0s[None, :, 1] + s_tot[:, None] * v_dirs[None, :, 1]
    rz = r0s[None, :, 2] + s_tot[:, None] * v_dirs[None, :, 2]
    D2_g, D3_g = gap_fields(phase, rx, ry, rz, D, rot_cs=rot_cs)
    sm = s_tot[:-1] + 0.5 * h
    D2_m, D3_m = gap_fields(phase,
                            r0s[None, :, 0] + sm[:, None] * v_dirs[None, :, 0],
                            r0s[None, :, 1] + sm[:, None] * v_dirs[None, :, 1],
                            r0s[None, :, 2] + sm[:, None] * v_dirs[None, :, 2],
                            D, rot_cs=rot_cs)

    st1 = _riccati_pole_state(D2_g, D3_g, D2_m, D3_m, eta, N_burn, N_cut, N_meas, N_win, h,
                              stride_s, E1_shift, E2_shift)
    st2 = (_riccati_pole_state(D2_g, D3_g, D2_m, D3_m, 2.0*eta, N_burn, N_cut, N_meas, N_win, h,
                               stride_s, E1_shift, E2_shift) if sharp else None)

    r_arr = np.arange(N_cut + 1) * h
    inv2pi = 1.0 / (2.0 * np.pi)
    if sharp:
        A_db_v = inv2pi * np.exp(2j * r_arr) * (2.0 * np.exp(-eta * r_arr) - np.exp(-2.0 * eta * r_arr))
        A_sg_v = inv2pi * np.exp(-2j * r_arr) * (2.0 * np.exp(-eta * r_arr) - np.exp(-2.0 * eta * r_arr))
    else:
        A_db_v = inv2pi * np.exp(2j * r_arr - eta * r_arr)
        A_sg_v = inv2pi * np.exp(-2j * r_arr - eta * r_arr)

    C_b  = np.empty((N_cut + 1, K), dtype=np.complex128)
    C_g  = np.empty((N_cut + 1, K), dtype=np.complex128)
    C_r  = np.empty((N_cut + 1, K), dtype=np.complex128)
    C_sg = np.empty((N_cut + 1, K), dtype=np.complex128)
    C_sb = np.empty((N_cut + 1, K), dtype=np.complex128)
    C_sr = np.empty((N_cut + 1, K), dtype=np.complex128)
    dos = {}

    for m in range(N_cut + 1):
        ur, dg, sb, dr, ug, ub, sr = _step_spectral_slice(st1, m, N_cut)
        if sharp:
            ur2, dg2, sb2, dr2, ug2, ub2, sr2 = _step_spectral_slice(st2, m, N_cut)
            ur = 2.0*ur - ur2; dg = 2.0*dg - dg2; sb = 2.0*sb - sb2
            dr = 2.0*dr - dr2; ug = 2.0*ug - ug2; ub = 2.0*ub - ub2; sr = 2.0*sr - sr2
        if m == 0:
            for sp, arr in (('u_r', ur), ('d_g', dg), ('s_b', sb), ('d_r', dr),
                            ('u_g', ug), ('u_b', ub), ('s_r', sr)):
                dos[sp] = 2.0 * np.pi * np.mean(np.real(arr), axis=0)
        C_b[m]  = A_db_v[m] * np.mean(np.conj(ub), axis=0)
        C_g[m]  = np.mean(dg * np.conj(ug), axis=0)
        C_r[m]  = np.mean(dr * np.conj(ur), axis=0)
        C_sg[m] = A_sg_v[m] * np.mean(np.conj(ug), axis=0)
        C_sb[m] = np.mean(sb * np.conj(ub), axis=0)
        C_sr[m] = np.mean(sr * np.conj(ur), axis=0)

    w_r = np.full(N_cut + 1, 2.0 * h); w_r[0] = h; w_r[-1] = h
    F_out = {}
    for a_s in (0.0, 0.5, 1.0):
        kap = 2.0 * a_s / (3.0 * np.pi)
        wKd = w_r * exact_Kq_kernel(r_arr, kap, strange=False)
        wKs = w_r * exact_Kq_kernel(r_arr, kap, strange=True)
        fb = np.real(wKd @ C_b); fg = np.real(wKd @ C_g); fr = np.real(wKd @ C_r)
        fs = np.real(wKs @ (C_sg + C_sb + C_sr))
        F_out[a_s] = dict(b=fb, g=fg, r=fr, tot=fb + fg + fr, s_tot=fs)
    return dos, F_out


def summarize_riccati_raw(dos_arr, F_arr, n_sub=None):
    """Compute mean and SEM over the first n_sub rays (or all rays if n_sub is None)."""
    sl = slice(None) if n_sub is None else slice(0, n_sub)
    N_r = len(dos_arr['u_r'][sl])
    sq = np.sqrt(N_r)
    rn0_arr = (dos_arr['u_r'][sl] + dos_arr['d_g'][sl] + dos_arr['s_b'][sl]
               + 2.0 * dos_arr['d_r'][sl] + 2.0 * dos_arr['u_b'][sl] + 2.0) / 9.0
    dos_mean = {sp: float(dos_arr[sp][sl].mean()) for sp in dos_arr}
    dos_mean['s_g'] = 1.0; dos_mean['d_b'] = 1.0
    dos_se = {sp: float(dos_arr[sp][sl].std(ddof=1) / sq) if N_r > 1 else 0.0 for sp in dos_arr}
    F_mean = {}; F_se = {}
    for a_s in (0.0, 0.5, 1.0):
        F_mean[a_s] = {}; F_se[a_s] = {}
        for k in ('b', 'g', 'r', 'tot', 's_tot'):
            arr = F_arr[a_s][k][sl]
            F_mean[a_s][k] = float(arr.mean())
            F_se[a_s][k] = float(arr.std(ddof=1) / sq) if N_r > 1 else 0.0
    return (dos_mean, dos_se, float(rn0_arr.mean()),
            float(rn0_arr.std(ddof=1) / sq) if N_r > 1 else 0.0, F_mean, F_se)


def run_riccati_urca_parallel(ex, phase, D, v_dirs, r0s, eta=0.01, L_meas=60.0, R_cut=45.0,
                              ds=0.08, stride_s=5, rot_cs=None, sharp=False, E1_shift=0.0, E2_shift=0.0,
                              return_raw=False):
    """Run exact infinite-line Riccati direct Urca across rays in parallel with full SEM error bars."""
    N_rays = v_dirs.shape[0]
    n_chunks = min(N_WORKERS, N_rays)
    idx_splits = np.array_split(np.arange(N_rays), n_chunks)
    tasks = [(phase, D, v_dirs[ix], r0s[ix], eta, L_meas, R_cut, ds, stride_s, rot_cs, sharp, E1_shift, E2_shift)
             for ix in idx_splits]
    res = list(ex.map(riccati_urca_worker, tasks))
    dos_arr = {sp: np.concatenate([d[sp] for d, _ in res]) for sp in ('u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r')}
    F_arr = {a_s: {k: np.concatenate([F[a_s][k] for _, F in res]) for k in ('b', 'g', 'r', 'tot', 's_tot')}
             for a_s in (0.0, 0.5, 1.0)}
    summ = summarize_riccati_raw(dos_arr, F_arr)
    return (summ, dos_arr, F_arr) if return_raw else summ


# =============================================================================
# 3. INDEPENDENT 3D BLOCH & FOURIER-BDG CROSS-CHECK SOLVERS
# =============================================================================
def _bloch_xi_worker(args):
    xis, w_xi, z, ev_par, od_par, ev_curv, od_curv, M3, M2, i0 = args
    Ne = len(ev_par)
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
    return r_ur, r_dg, r_sb, r_dr


def bloch_cubex_single_v(v, Delta_tilde, E_tilde=0.0, eta_broad=0.05, N_cut=2, n_xi=220, W=14.0, inv_mu=0.0, ex=None):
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
    for i, (ex_, ey_, ez_) in enumerate(ev_pts):
        for gx, gy, gz in Q3:
            p = (ex_ - gx, ey_ - gy, ez_ - gz)
            if p in od_idx: M3[i, od_idx[p]] += Delta_tilde
        for gx, gy, gz in Q2:
            p = (ex_ - gx, ey_ - gy, ez_ - gz)
            if p in od_idx: M2[i, od_idx[p]] += Delta_tilde
    ev_arr = K0 * np.array(ev_pts, dtype=np.float64)
    od_arr = K0 * np.array(od_pts, dtype=np.float64)
    ev_par = ev_arr @ v; od_par = od_arr @ v
    ev_curv = 0.5 * inv_mu * (np.sum(ev_arr**2, axis=1) - ev_par**2)
    od_curv = 0.5 * inv_mu * (np.sum(od_arr**2, axis=1) - od_par**2)

    xis = np.linspace(-W, W, n_xi); dxi = xis[1] - xis[0]
    w_xi = np.ones(n_xi) * dxi; w_xi[0] = w_xi[-1] = 0.5 * dxi
    z = E_tilde + 1j * eta_broad
    tail = (2.0 / np.pi) * np.arctan(eta_broad / W)
    if ex is not None and N_cut >= 2:
        splits = np.array_split(np.arange(n_xi), N_WORKERS)
        tasks = [(xis[ix], w_xi[ix], z, ev_par, od_par, ev_curv, od_curv, M3, M2, i0) for ix in splits]
        parts = list(ex.map(_bloch_xi_worker, tasks))
        r_ur, r_dg, r_sb, r_dr = np.sum(parts, axis=0)
    else:
        r_ur, r_dg, r_sb, r_dr = _bloch_xi_worker((xis, w_xi, z, ev_par, od_par, ev_curv, od_curv, M3, M2, i0))
    return dict(u_r=float(r_ur + tail), d_g=float(r_dg + tail), s_b=float(r_sb + tail), d_r=float(r_dr + tail))


def solve_ray_fourier_bdg(phase, Delta_tilde, v, r0, L=42.0, N=112, rot_cs=None, force_full=False, E_win=0.6):
    """1D-ray Fourier-space BdG diagonalization (independent cross-check solver)."""
    s = np.linspace(0.0, L, N, endpoint=False)
    D2_s, D3_s = gap_fields(phase, r0[0] + s*v[0], r0[1] + s*v[1], r0[2] + s*v[2],
                            Delta_tilde, rot_cs=rot_cs)
    is_real = (not force_full) and np.isrealobj(D2_s) and np.isrealobj(D3_s)
    m = np.fft.fftshift(np.fft.fftfreq(N, d=1.0/N))
    k = (2.0 * np.pi / L) * m
    D2_hat = np.fft.fft(D2_s) / N; D3_hat = np.fft.fft(D3_s) / N
    idx_diff = (np.arange(N)[:, None] - np.arange(N)[None, :]) % N
    M2 = D2_hat[idx_diff]; M3 = D3_hat[idx_diff]
    ar = np.arange(N)
    kw = (dict(subset_by_value=(-E_win, E_win), driver='evr', check_finite=False, overwrite_a=True)
          if (E_win is not None and N >= 160)
          else dict(check_finite=False, overwrite_a=True))

    H1A = np.zeros((3*N, 3*N), dtype=np.complex128)
    H1A[ar, ar] = k; H1A[N+ar, N+ar] = -k + 2.0; H1A[2*N+ar, 2*N+ar] = -k - 2.0
    H1A[:N, N:2*N] = M3; H1A[N:2*N, :N] = M3.conj().T
    H1A[:N, 2*N:] = M2;  H1A[2*N:, :N] = M2.conj().T
    E1A, V1A = eigh(H1A, **kw)

    H2A = np.zeros((2*N, 2*N), dtype=np.complex128)
    H2A[ar, ar] = k - 2.0; H2A[N+ar, N+ar] = -k
    H2A[:N, N:] = -M3; H2A[N:, :N] = -M3.conj().T
    E2A, V2A = eigh(H2A, **kw)

    H3A = np.zeros((2*N, 2*N), dtype=np.complex128)
    H3A[ar, ar] = k; H3A[N+ar, N+ar] = -k - 2.0
    H3A[:N, N:] = -M2; H3A[N:, :N] = -M2.conj().T
    E3A, V3A = eigh(H3A, **kw)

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
        E1B, V1B = eigh(H1B, **kw)
        H2B = np.zeros((2*N, 2*N), dtype=np.complex128)
        H2B[ar, ar] = k; H2B[N+ar, N+ar] = -k + 2.0
        H2B[:N, N:] = -M3; H2B[N:, :N] = -M3.conj().T
        E2B, V2B = eigh(H2B, **kw)
        H3B = np.zeros((2*N, 2*N), dtype=np.complex128)
        H3B[ar, ar] = k + 2.0; H3B[N+ar, N+ar] = -k
        H3B[:N, N:] = -M2; H3B[N:, :N] = -M2.conj().T
        E3B, V3B = eigh(H3B, **kw)
        return dict(k=k, s=s, L=L, N=N,
                    u_r=(E1A, V1A[:N, :]), d_g=(E1B, V1B[:N, :]), s_b=(E1B, V1B[N:2*N, :]),
                    d_r=(E2A, V2A[:N, :]), u_g=(E2B, V2B[:N, :]),
                    u_b=(E3A, V3A[:N, :]), s_r=(E3B, V3B[:N, :]))


def ray_observables(sol, eta_E=0.08, alpha_s_list=(0.0, 1.0)):
    """Gaussian-broadened Fourier-BdG DOS and direct Urca overlap (used for convergence cross-checks)."""
    L = sol['L']; N = sol['N']; ds = L / N
    norm_g = 1.0 / (np.sqrt(2.0 * np.pi) * eta_E)
    u_s = np.linspace(0.0, 1.0, N, endpoint=False)
    w_win = np.sin(np.pi * u_s)**2
    w_win = w_win / np.sqrt(np.mean(w_win**2))

    def to_real(C):
        return (N / np.sqrt(L)) * np.fft.ifft(np.fft.ifftshift(C, axes=0), axis=0)

    dos = {}
    for sp in ['u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r']:
        E, C = sol[sp]
        wt_f = np.sum(np.abs(C)**2, axis=0)
        dos[sp] = float((2.0 * np.pi / L) * np.sum(norm_g * np.exp(-0.5 * (E / eta_E)**2) * wt_f))
    dos['s_g'] = 1.0; dos['d_b'] = 1.0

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
            if len(sel_u) == 0: return np.zeros(N_pad)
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
            if len(sel_d) == 0 or len(sel_u) == 0: return np.zeros(N_pad)
            psi_d = to_real(Cd[:, sel_d]); psi_u = to_real(Cu[:, sel_u])
            prod = (w_win[:, None, None] * psi_d[:, :, None] * np.conj(psi_u)[:, None, :]) * ds
            F_hat = np.fft.fftshift(np.fft.fft(prod.reshape(N, len(sel_d)*len(sel_u)), n=N_pad, axis=0), axes=0)
            wt_pair = (wEd[sel_d][:, None] * wEu[sel_u][None, :]).ravel()
            return (2.0 * np.pi / L) * (np.abs(F_hat)**2 @ wt_pair)

    Wq_b = get_Wq('d_b', 'u_b'); Wq_g = get_Wq('d_g', 'u_g'); Wq_r = get_Wq('d_r', 'u_r')
    F_out = {}
    for a_s in alpha_s_list:
        kap = 2.0 * a_s / (3.0 * np.pi)
        ang_fac = (1.0 - c_eval) + kap * c_eval
        q_ev = mu_e * (c_eval + kap)
        def integ(Wq):
            return float(np.sum(wt_c * ang_fac * mu_e * np.interp(q_ev, q_grid, Wq, left=0.0, right=0.0)))
        fb, fg, fr = integ(Wq_b), integ(Wq_g), integ(Wq_r)
        F_out[a_s] = dict(b=fb, g=fg, r=fr, tot=fb + fg + fr)
    return dos, F_out


def fbdg_ray_worker(args):
    ph, D, v, r0, L, N, eta_list = args
    sol = solve_ray_fourier_bdg(ph, D, v, r0, L=L, N=N)
    rows = []
    for eta_E in eta_list:
        d, F = ray_observables(sol, eta_E=eta_E, alpha_s_list=(0.0, 1.0))
        rows.append((sum(d.values()) / 9.0, d['u_r'], d['d_r'],
                     F[0.0]['b'], F[0.0]['g'], F[0.0]['r'], F[0.0]['tot'], F[1.0]['tot']))
    return rows


def riccati_E_profile_batch(args):
    """Vectorized energy-profile R(E) across all energies in E_grid in ONE Riccati sweep per phase."""
    ph, D, E_grid, eta, v_base, r_base = args
    n_E = len(E_grid); n_r = len(v_base)
    v_tile = np.tile(v_base, (n_E, 1))
    r_tile = np.tile(r_base, (n_E, 1))
    E_vec = np.repeat(E_grid, n_r)
    rr = solve_riccati_rays(ph, D, E_vec, eta, v_tile, r_tile,
                            L_burn=min(140.0, max(40.0, 2.5/eta)),
                            L_meas=60.0, ds=0.08, sector='both')
    rn = (rr['u_r'] + rr['d_g'] + rr['s_b'] + 2.0*rr['d_r'] + 2.0*rr['u_b'] + 2.0) / 9.0
    return rn.reshape(n_E, n_r).mean(axis=1)


# =============================================================================
# 4. GR COMPACT-STAR COOLING & THERMODYNAMIC LATENT-HEAT MODULE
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
                     R_pSF=1.0, transition=None, t_yr_grid=None, T0_K=2.0e9, method='RK45', rtol=1e-7):
    """
    GR isothermal-core cooling ODE, optionally including reversible endothermic latent heat
    L_lat^rev = e^{Phi_core} * V_Q * T_core * Delta_s * df/dt (where Delta_s = c_V^CCSC(T_core),
    and df/dt is w.r.t. coordinate time t at infinity; equivalently e^{2 Phi_core} * ... * df/dtau)
    and/or irreversible exothermic overstress heating Q_exo = e^{Phi_core} * V_Q * q_exo * df/dt.
    """
    M = star_cfg['M']; R_km = star_cfg['R_km']; R_Q_km = star_cfg['R_Q_km']; n_n0 = star_cfg['n_n0']
    e_Phi_s, g_s_14 = star_gr_factors(M, R_km)
    e_Phi_core = e_Phi_s ** 1.15
    R_cm = R_km * 1e5; R_Q_cm = R_Q_km * 1e5
    V_tot = (4.0 / 3.0) * np.pi * (R_cm**3) / e_Phi_s
    V_Q = (4.0 / 3.0) * np.pi * (R_Q_cm**3) / e_Phi_s
    V_N = max(V_tot - V_Q, 0.0)
    c_n_eff = nuclear_cv_coeff(n_n0) * (0.93 if R_pSF < 0.2 else 1.0)
    c_q_u, c_e = quark_cv_unp_coeff(mu=mu, y=y)
    c_q_eff = R_N0 * c_q_u + c_e
    A_q_full = quark_durca_eps_coeff(F_tot, mu=mu, y=y)

    def rhs(t_sec, y_st):
        T_tilde = max(y_st[0], 1e4)
        T_b = T_tilde / e_Phi_s
        T_core = T_tilde / e_Phi_core
        df_dt = 0.0
        if V_Q <= 0.0:
            f_c = 0.0
        elif transition is None:
            f_c = 1.0
        elif transition['mode'] == 'CFL_to_CCSC':
            f_c = 1.0 / (1.0 + np.exp(np.clip((T_core - transition['T_star_K']) / transition['w_K'], -60.0, 60.0)))
        elif transition['mode'] == 'time_front':
            t_yr = t_sec / YR_SEC
            x = np.clip(-(t_yr - transition['t_onset_yr']) / transition['tau_nuc_yr'], -60.0, 60.0)
            f_c = 1.0 / (1.0 + np.exp(x))
            df_dt = f_c * (1.0 - f_c) / (transition['tau_nuc_yr'] * YR_SEC)
        else:
            raise ValueError(transition)

        C_tot = (V_Q * f_c * c_q_eff + V_N * c_n_eff) * T_core
        eps_n = R_pSF * 1.2e4 * (n_n0 ** (2.0 / 3.0)) * ((T_core / 1e7) ** 8)
        eps_q = f_c * A_q_full * ((T_core / 1e7) ** 6)
        L_nu_inf = (e_Phi_core**2) * (V_N * eps_n + V_Q * eps_q)
        T_s = T_surface_from_Tb(T_b, g_s_14, envelope=envelope)
        L_gam_inf = 4.0 * np.pi * (R_cm**2) * SIGMA_SB * (T_s**4) * (e_Phi_s**2)

        L_lat_inf = 0.0
        if transition is not None and transition.get('include_rev_latent', False) and df_dt != 0.0:
            # Reversible endothermic heat absorbed creating gapless CCSC entropy Delta_s = c_q_eff * T_core:
            # L_lat^rev = e^{Phi_core} * V_Q * T_core * Delta_s * df/dt (in redshifted energy balance,
            # C_tot dT_tilde/dt = -L_nu_inf - L_gam_inf - e^{Phi_core} V_Q T_core^2 c_q_eff df/dt)
            L_lat_inf += e_Phi_core * V_Q * c_q_eff * (T_core**2) * df_dt
        if transition is not None and transition.get('q_exo_erg_cm3', 0.0) != 0.0 and df_dt != 0.0:
            # Irreversible exothermic heating (negative cooling):
            L_lat_inf -= e_Phi_core * V_Q * transition['q_exo_erg_cm3'] * df_dt

        return [-(L_nu_inf + L_gam_inf + L_lat_inf) / C_tot]

    if t_yr_grid is None:
        t_yr_grid = np.concatenate([np.geomspace(1.0, 290.0, 40),
                                    np.linspace(300.0, 360.0, 31),
                                    np.geomspace(400.0, 1e5, 30)])
    t_sec = t_yr_grid * YR_SEC
    sol = solve_ivp(rhs, (0.01 * YR_SEC, t_sec[-1] * 1.01), [T0_K * e_Phi_s],
                    method=method, t_eval=t_sec, rtol=rtol, atol=1e-3)
    T_tilde = sol.y[0]; T_b = T_tilde / e_Phi_s
    T_s = T_surface_from_Tb(T_b, g_s_14, envelope=envelope)
    return dict(t_yr=t_yr_grid, T_b=T_b, T_s=T_s, T_s_inf=T_s * e_Phi_s,
                e_Phi_s=e_Phi_s, e_Phi_core=e_Phi_core, g_s_14=g_s_14,
                V_Q=V_Q, V_N=V_N, c_n_eff=c_n_eff, c_q_eff=c_q_eff)


def casa_metrics(res, t_ref=330.0):
    t = res['t_yr']
    T1 = float(np.interp(t_ref, t, res['T_s']))
    T2 = float(np.interp(t_ref + 10.0, t, res['T_s']))
    T1_inf = float(np.interp(t_ref, t, res['T_s_inf']))
    Tb1 = float(np.interp(t_ref, t, res['T_b']))
    drop = 100.0 * (T1 - T2) / T1
    return dict(Ts_MK=T1 / 1e6, Ts_inf_MK=T1_inf / 1e6, Tb_GK=Tb1 / 1e9, drop_10yr=drop)


def _unpaired_fb_worker(args):
    L, N, eta_E = args
    sol_u = solve_ray_fourier_bdg('unpaired', 0.0, np.array([0., 0., 1.]), np.zeros(3), L=L, N=N)
    _, Fu = ray_observables(sol_u, eta_E=eta_E, alpha_s_list=(0.0, 1.0))
    return (L, N, eta_E, Fu[0.0]['tot'], 3.0 * eta_E / (2.0 * np.sqrt(np.pi)), Fu[1.0]['tot'])


def _soliton_bdg_worker(args):
    Dv, v_sol, r_sol = args
    s_bdg = solve_ray_fourier_bdg('CubeX', Dv, v_sol, r_sol, L=84.0, N=224)
    E2_ = s_bdg['d_r'][0]
    return (Dv, float(np.mean(E2_[np.argsort(np.abs(E2_))[:4]])))


def _p6a_worker(args):
    st, rn0, ft, ft_lo, ft_hi, yv = args
    m_fe = casa_metrics(simulate_cooling(st, rn0, ft, envelope='iron', y=yv))
    m_ac = casa_metrics(simulate_cooling(st, rn0, ft, envelope='accreted', y=yv))
    m_ac_hiT = casa_metrics(simulate_cooling(st, rn0, ft_lo, envelope='accreted', y=yv)) if ft > 0 else None
    m_ac_loT = casa_metrics(simulate_cooling(st, rn0, ft_hi, envelope='accreted', y=yv)) if ft > 0 else None
    return m_fe, m_ac, m_ac_loT, m_ac_hiT


def _p6b_worker(args):
    base, env, rn0, yv, f_c, f_lo, f_hi = args
    st_base = STAR_MODELS[base]
    def solve_rq(fval):
        return brentq(lambda rq: casa_metrics(
            simulate_cooling(dict(st_base, R_Q_km=rq), rn0, fval,
                             envelope=env, y=yv, R_pSF=0.05))['Ts_MK'] - 2.05,
            0.005, 5.0, xtol=1e-4)
    return solve_rq(f_c), solve_rq(f_hi), solve_rq(f_lo)


def _p6c_ttrig_worker(args):
    st193, env, rn0, f0_eff, yv, tgt_d = args
    t_ev = np.array([100.0, 320.0, 330.0, 340.0])
    def obj_T(p):
        TsK = p[0] * 1e8; wK = (10.0**p[1]) * 1e7
        if TsK < 0.05e8 or TsK > 10e8 or wK < 0.1e7 or wK > 30e7: return 1e6
        r = simulate_cooling(st193, rn0, f0_eff, envelope=env, y=yv, R_pSF=1.0,
                             transition=dict(mode='CFL_to_CCSC', T_star_K=TsK, w_K=wK),
                             t_yr_grid=t_ev, rtol=1e-5)
        m = casa_metrics(r, 330.0)
        return ((m['Ts_MK'] - 2.10)/0.005)**2 + ((m['drop_10yr'] - tgt_d)/0.02)**2
    opt = minimize(obj_T, [0.4, 0.8], method='Nelder-Mead', options=dict(maxiter=120))
    TsK = opt.x[0] * 1e8; wK = (10.0**opt.x[1]) * 1e7
    r = simulate_cooling(st193, rn0, f0_eff, envelope=env, y=yv, R_pSF=1.0,
                         transition=dict(mode='CFL_to_CCSC', T_star_K=TsK, w_K=wK))
    return TsK, wK, casa_metrics(r, 330.0)


def _p6e_front_worker(args):
    skey, R_pSF, env, plbl, rn0, fval, yv, tgt_d, rev_lat = args
    st = STAR_MODELS[skey]
    t_ev = np.array([100.0, 320.0, 330.0, 340.0])
    def obj_tf(p):
        t0y, ltau = p; tauy = 10.0**ltau
        if t0y < 150.0 or t0y > 1600.0 or tauy < 5.0 or tauy > 300.0: return 1e6
        r = simulate_cooling(st, rn0, fval, envelope=env, y=yv, R_pSF=R_pSF,
                             transition=dict(mode='time_front', t_onset_yr=t0y, tau_nuc_yr=tauy,
                                             include_rev_latent=rev_lat),
                             t_yr_grid=t_ev, rtol=1e-5)
        m = casa_metrics(r, 330.0)
        return ((m['Ts_MK'] - 2.10)/0.005)**2 + ((m['drop_10yr'] - tgt_d)/0.02)**2
    g0 = [600.0, 1.9] if tgt_d < 2.0 else [520.0, 1.78]
    opt = minimize(obj_tf, g0, method='Nelder-Mead', options=dict(maxiter=130, xatol=1e-3, fatol=1e-3))
    t0y, tauy = opt.x[0], 10.0**opt.x[1]
    r = simulate_cooling(st, rn0, fval, envelope=env, y=yv, R_pSF=R_pSF,
                         transition=dict(mode='time_front', t_onset_yr=t0y, tau_nuc_yr=tauy,
                                         include_rev_latent=rev_lat))
    m330 = casa_metrics(r, 330.0)
    f330 = 1.0 / (1.0 + np.exp(-(330.0 - t0y) / tauy))
    Ts1k = float(np.interp(1000.0, r['t_yr'], r['T_s'])) / 1e6
    exo_res = None
    if skey == 'HS_1.93' and plbl == 'CubeX(a_s=0)' and tgt_d == 1.6 and rev_lat:
        om_cx = abs(gl_condensation_energy('CubeX', 140.0)['erg_cm3'])
        r_exo1 = simulate_cooling(st, rn0, fval, envelope=env, y=yv, R_pSF=R_pSF,
                                  transition=dict(mode='time_front', t_onset_yr=t0y, tau_nuc_yr=tauy,
                                                  include_rev_latent=True, q_exo_erg_cm3=1e-3 * om_cx))
        r_exo5 = simulate_cooling(st, rn0, fval, envelope=env, y=yv, R_pSF=R_pSF,
                                  transition=dict(mode='time_front', t_onset_yr=t0y, tau_nuc_yr=tauy,
                                                  include_rev_latent=True, q_exo_erg_cm3=1e-2 * om_cx))
        exo_res = (casa_metrics(r_exo1, 330.0), casa_metrics(r_exo5, 330.0))
    return t0y, tauy, f330, m330, Ts1k, exo_res


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    T_START = time.time()
    print("=" * 84)
    print(f"PC-3727 (REVISION #14934) VERIFICATION SUITE  [workers={N_WORKERS}]")
    print("Converged Coupled-Channel Spectra, Direct Urca Emissivity (with Error Bars),")
    print("2Cube45z Periodic Approximants & Cassiopeia A Cooling / Latent-Heat Audit")
    print("=" * 84, flush=True)

    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        # ---------------------------------------------------------------------
        # PART 1: GL BENCHMARKS, UNPAIRED ZERO CHECK, EXACT 2PW & ANGLANI06 AUDIT
        # ---------------------------------------------------------------------
        print("\n[1] GL Benchmarks, Unpaired Exact Zero Check, Exact 2PW & Anglani06 Audit", flush=True)
        for ph in ['CubeX', '2Cube45z']:
            p = GL_PARAMS[ph]
            a_calc = 3.0 * p['b_eff']**2 / (32.0 * p['P'] * p['g_eff'])
            d_calc = np.sqrt(-3.0 * p['b_eff'] / (4.0 * p['g_eff']))
            assert abs(a_calc - p['alpha_star']) < 1e-3
            assert abs(d_calc - p['D_star']) < 3e-3
            yv = 140.0 if ph == 'CubeX' else 180.0
            om = gl_condensation_energy(ph, yv)
            print(f"  GL Table II {ph:8s}: alpha*={a_calc:.4f} (pub {p['alpha_star']}), "
                  f"D*/dmu={d_calc:.4f} (pub {p['D_star']}) | "
                  f"Omega_cond(y={int(yv)})={om['MeV_fm3']:.3f} MeV/fm^3 ({om['erg_cm3']:.3e} erg/cm^3)")

        # Launch Part 1 heavy checks in parallel while running fast analytic benchmarks on main thread
        D_2pw = 6.25 / 17.5
        c48, w48 = np.polynomial.legendre.leggauss(48); w48 = 0.5 * w48
        v48_2pw = np.stack([np.sqrt(1.0 - c48**2), np.zeros_like(c48), c48], axis=1)
        unp_fb_futs = [ex.submit(_unpaired_fb_worker, sp) for sp in [(42.0, 112, 0.08), (84.0, 224, 0.04), (168.0, 448, 0.02)]]
        unp_sh_futs = [ex.submit(riccati_urca_worker,
                                 ('unpaired', 0.0, np.array([[0., 0., 1.]]), np.zeros((1, 3)),
                                  eta, 10.0, min(180.0, 6.0 / eta), 0.06, 4, None, True, 0.0, 0.0))
                       for eta in [0.04, 0.02, 0.01]]
        f_2pw_sh = ex.submit(riccati_urca_worker,
                             ('2PW', D_2pw, v48_2pw, np.zeros_like(v48_2pw),
                              0.01, 1.0, 120.0, 0.06, 10, None, True, 0.0, 0.0))

        # 1A: Unpaired matter benchmarks
        kap1 = 2.0 / (3.0 * np.pi)
        exact_unp_1 = 3.0 * (2.0 * kap1 - kap1**2)
        dos_tm, F_tm = exact_unpaired_transfer_matrix()
        assert abs(dos_tm['u_r'] - 1.0) < 1e-12
        assert F_tm[0.0]['tot'] < 1e-15, f"Unpaired exact TM F_tot(0) must be 0, got {F_tm[0.0]['tot']}"
        assert abs(F_tm[1.0]['tot'] - exact_unp_1) < 1e-10
        print(f"  Unpaired exact TM (eta=0+): R_ur={dos_tm['u_r']:.12f}, "
              f"F_tot(a_s=0)={F_tm[0.0]['tot']:.2e} (exact 0), "
              f"F_tot(a_s=1)={F_tm[1.0]['tot']:.12f} (exact {exact_unp_1:.12f})")

        unp_fb = [f.result() for f in unp_fb_futs]
        for L, N, eta_E, f0v, an_g, f1v in unp_fb:
            print(f"  Unpaired Gaussian FBdG (L={L:5.1f}, N={N:3d}, eta_E={eta_E:.2f}): "
                  f"F_tot(0)={f0v:.5f} (analytic 3*eta/(2*sqrt(pi))={an_g:.5f}), F_tot(1)={f1v:.5f}")
        rich_fb = 2.0 * unp_fb[2][3] - unp_fb[1][3]
        assert abs(rich_fb) < 0.002, f"Unpaired Gaussian Richardson extrapolation failed: {rich_fb}"
        print(f"  Unpaired Gaussian FBdG Richardson [2*F(0.02)-F(0.04)]: {rich_fb:+.5f} (target 0)")

        c_sharp_unp = 3.0 * (24.0 * np.log(3.0) - 32.0 * np.log(2.0)) / (4.0 * np.pi)
        unp_sh = []
        for eta, fut in zip([0.04, 0.02, 0.01], unp_sh_futs):
            d_s, F_s = fut.result()
            unp_sh.append((eta, float(F_s[0.0]['tot'][0]), float(F_s[1.0]['tot'][0])))
            assert abs(F_s[0.0]['tot'][0] - c_sharp_unp * eta) < 5e-4
            assert abs(F_s[1.0]['tot'][0] - exact_unp_1) < 1e-3
            print(f"  Unpaired 2-pole Sharp Riccati (eta={eta:.3f}): "
                  f"F_tot(0)={F_s[0.0]['tot'][0]:.6f} (analytic {c_sharp_unp*eta:.6f}), F_tot(1)={F_s[1.0]['tot'][0]:.6f}")
        rich_sh = 2.0 * unp_sh[1][1] - unp_sh[0][1]
        assert abs(rich_sh) < 5e-4
        print(f"  Unpaired 2-pole Sharp Richardson [2*F(0.02)-F(0.04)]: {rich_sh:+.6f} (target 0)")

        # 1B: Exact 2PW analytic (eta->0+) DOS & Direct Urca + Riccati cross-check + Anglani06 audit
        d2pw_ex, F2pw_ex = exact_2pw_urca(D_2pw)
        R_tot_2pw = sum(d2pw_ex.values()) / 9.0
        assert abs((d2pw_ex['d_g'] + d2pw_ex['s_b'] - d2pw_ex['u_r']) - 1.0) < 1e-10
        assert F2pw_ex[0.0]['b'] == 0.0, "Exact 2PW blue quark emissivity must vanish identically at alpha_s=0!"
        print(f"  2PW exact analytic (eta->0+): u_r={d2pw_ex['u_r']:.6f}, d_g={d2pw_ex['d_g']:.6f}, "
              f"d_r={d2pw_ex['d_r']:.6f}, R_N(0)={R_tot_2pw:.6f}")
        print(f"  2PW exact Urca (a_s=0): F_b={F2pw_ex[0.0]['b']:.6f}, F_g={F2pw_ex[0.0]['g']:.6f}, "
              f"F_r={F2pw_ex[0.0]['r']:.6f}, F_tot={F2pw_ex[0.0]['tot']:.6f} (+s:{F2pw_ex[0.0]['s_tot']:.6f})")
        print(f"  2PW exact Urca (a_s=1): F_b={F2pw_ex[1.0]['b']:.6f}, F_g={F2pw_ex[1.0]['g']:.6f}, "
              f"F_r={F2pw_ex[1.0]['r']:.6f}, F_tot={F2pw_ex[1.0]['tot']:.6f} (+s:{F2pw_ex[1.0]['s_tot']:.6f})")

        ex_2pw_eta = analytic_2pw_dos(D_2pw, eta_broad=0.02)
        cos_th, w_th = np.polynomial.legendre.leggauss(120)
        v_2pw = np.stack([np.sqrt(1.0 - cos_th**2), np.zeros_like(cos_th), cos_th], axis=1)
        ric_2pw = solve_riccati_rays('2PW', D_2pw, 0.0, eta_broad=0.02, v_dirs=v_2pw, r0s=np.zeros_like(v_2pw),
                                     L_burn=160.0, L_meas=16.0, ds=0.08)
        r2_avg = {k: float(np.sum(0.5 * w_th * v)) for k, v in ric_2pw.items()}
        assert abs((r2_avg['d_g'] + r2_avg['s_b'] - r2_avg['u_r']) - 1.0) < 1e-12
        assert abs(r2_avg['u_r'] - ex_2pw_eta['u_r']) < 5e-4 and abs(r2_avg['d_r'] - ex_2pw_eta['d_r']) < 5e-4
        print(f"  2PW Riccati vs exact complex-pole (eta=0.02): "
              f"u_r diff={r2_avg['u_r']-ex_2pw_eta['u_r']:+.2e}, d_r diff={r2_avg['d_r']-ex_2pw_eta['d_r']:+.2e}")

        _, F2pw_sh = f_2pw_sh.result()
        f0_2pw_ric = float(w48 @ F2pw_sh[0.0]['tot']); fb_2pw_ric = float(w48 @ F2pw_sh[0.0]['b'])
        f1_2pw_ric = float(w48 @ F2pw_sh[1.0]['tot'])
        assert abs(f0_2pw_ric - F2pw_ex[0.0]['tot']) / F2pw_ex[0.0]['tot'] < 0.015
        assert fb_2pw_ric < 5e-4 and abs(f1_2pw_ric - F2pw_ex[1.0]['tot']) / F2pw_ex[1.0]['tot'] < 0.02
        print(f"  2PW Riccati Urca cross-check (2-pole sharp eta=0.01): "
              f"F_b={fb_2pw_ric:.5f}, F0={f0_2pw_ric:.6f} (exact {F2pw_ex[0.0]['tot']:.6f}), "
              f"F1={f1_2pw_ric:.6f} (exact {F2pw_ex[1.0]['tot']:.6f})")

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
                print(f"  Audit {lbl:24s} D={Dv:4.2f} MeV: F_b={Fb:.5f}, eps(spin-avg)={0.5*pref_sum*Fb:.3e} erg/cm^3/s")
                if sq == +1 and Dv == 6.25: assert Fb == 0.0
                if sq == -1 and Dv == 0.0: assert Fb > 0.30

        # ---------------------------------------------------------------------
        # PART 2: 3D BLOCH CROSS-CHECK, PH SYMMETRY & EXACT POINT-GROUP WEDGES
        # ---------------------------------------------------------------------
        print("\n[2] Independent 3D Bloch Cross-Check, PH Symmetry & Exact Point-Group Wedges", flush=True)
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
            bl = bloch_cubex_single_v(v_test, 0.55, 0.0, eta_broad=0.05, N_cut=Nc, n_xi=180, W=12.0, inv_mu=0.0, ex=ex)
            merr = max(abs(bl[k] - rv[k]) for k in rv)
            errs_bl.append(merr)
            print(f"  3D Bloch HDET N_cut={Nc}:  { {k: round(v, 5) for k, v in bl.items()} }  max|diff|={merr:.5f}")
        assert errs_bl[1] < errs_bl[0] and errs_bl[2] < errs_bl[1] and errs_bl[2] < 0.03
        bl_curv = bloch_cubex_single_v(v_test, 0.55, 0.0, eta_broad=0.05, N_cut=2, n_xi=180, W=12.0, inv_mu=17.5/500.0, ex=ex)
        print(f"  3D Bloch 1/mu (0.035):   { {k: round(v, 5) for k, v in bl_curv.items()} } "
              f"(S1 sum-rule={bl_curv['d_g']+bl_curv['s_b']-bl_curv['u_r']:.4f})")

        sol_fast = solve_ray_fourier_bdg('CubeX', 0.55, v_test, np.array([0.4, 1.1, 0.7]), L=36.0, N=64, force_full=False)
        sol_full = solve_ray_fourier_bdg('CubeX', 0.55, v_test, np.array([0.4, 1.1, 0.7]), L=36.0, N=64, force_full=True)
        df, Ff = ray_observables(sol_fast, eta_E=0.10, alpha_s_list=(0.0, 1.0))
        dF, FF = ray_observables(sol_full, eta_E=0.10, alpha_s_list=(0.0, 1.0))
        ph_dos_err = max(abs(df[k] - dF[k]) for k in df)
        ph_F_err = max(abs(Ff[1.0][k] - FF[1.0][k]) for k in ['b', 'g', 'r'])
        assert ph_dos_err < 1e-12 and ph_F_err < 1e-12
        print(f"  Fourier-BdG exact PH check: max|dDOS|={ph_dos_err:.2e}, max|dF|={ph_F_err:.2e}")

        # Verify exact crystal point-group invariances for irreducible-wedge sampling (vectorized & parallel!)
        D_cx140 = gl_delta_over_dmu('CubeX', 140.0)
        D_2c180 = gl_delta_over_dmu('2Cube45z', 180.0)
        vs0 = np.array([[0.63, 0.21, np.sqrt(1.0 - 0.63**2 - 0.21**2)]])
        rs0 = np.array([[1.2, 0.5, 2.1]])
        sym_groups = [
            ('CubeX', D_cx140, None, [
                (vs0[0], rs0[0]),
                ([vs0[0,0], vs0[0,1], -vs0[0,2]], [rs0[0,0], rs0[0,1], -rs0[0,2]]),
                ([vs0[0,1], vs0[0,0],  vs0[0,2]], [rs0[0,1], rs0[0,0],  rs0[0,2]]),
                ([-vs0[0,1], -vs0[0,0], vs0[0,2]], [-rs0[0,1], -rs0[0,0], rs0[0,2]]),
            ]),
            ('2Cube45z', D_2c180, None, [
                (vs0[0], rs0[0]),
                ([-vs0[0,0], vs0[0,1], vs0[0,2]], [-rs0[0,0], rs0[0,1], rs0[0,2]]),
                ([vs0[0,0], -vs0[0,1], vs0[0,2]], [rs0[0,0], -rs0[0,1], rs0[0,2]]),
                ([vs0[0,0], vs0[0,1], -vs0[0,2]], [rs0[0,0], rs0[0,1], -rs0[0,2]]),
                ([vs0[0,1], vs0[0,0],  vs0[0,2]], [rs0[0,1], rs0[0,0],  rs0[0,2]]),
            ]),
            ('2Cube45z', D_2c180, (0.8, 0.6), [
                (vs0[0], rs0[0]),
                ([vs0[0,0], vs0[0,1], -vs0[0,2]], [rs0[0,0], rs0[0,1], -rs0[0,2]]),
                ([-vs0[0,1], vs0[0,0], vs0[0,2]], [-rs0[0,1], rs0[0,0], rs0[0,2]]),
            ]),
        ]
        sym_tasks = [(ph, Dv, np.asarray([o[0] for o in ops], dtype=np.float64),
                      np.asarray([o[1] for o in ops], dtype=np.float64),
                      0.02, 30.0, 30.0, 0.06, 4, rot_cs, False, 0.0, 0.0)
                     for ph, Dv, rot_cs, ops in sym_groups]
        sym_res = list(ex.map(riccati_urca_worker, sym_tasks))
        e_cx_sym, e_2c_sym, e_rot_sym = [float(np.max(np.abs(F[0.0]['tot'] - F[0.0]['tot'][0]))) for _, F in sym_res]
        assert e_cx_sym < 1e-12 and e_2c_sym < 1e-12 and e_rot_sym < 1e-12
        print(f"  Exact wedge symmetries: CubeX(8x D_2h)={e_cx_sym:.1e}, "
              f"2Cube45z(16x D_4h)={e_2c_sym:.1e}, 2Cube45z_rot(8x C_4h)={e_rot_sym:.1e}")

        # ---------------------------------------------------------------------
        # PART 3: COMPREHENSIVE CONVERGENCE STUDIES (eta_E, L, N, N_rays, 1/mu)
        # ---------------------------------------------------------------------
        print("\n[3] Convergence Studies over (eta_E, L, N, N_rays, R_cut, ds) & CubeX Soliton Band", flush=True)
        v24, r24 = fibonacci_rays(24, seed=2026)
        vcx256, rcx256 = wedge_rays('CubeX', 256)        # 256w = 2048 equiv full-sphere CubeX rays
        v2c256, r2c256 = wedge_rays('2Cube45z', 256)     # 256w = 4096 equiv full-sphere 2Cube45z rays
        vcx16, rcx16 = vcx256[:16], rcx256[:16]
        vcx32, rcx32 = vcx256[:32], rcx256[:32]
        vcx64, rcx64 = vcx256[:64], rcx256[:64]
        v2c32, r2c32 = v2c256[:32], r2c256[:32]
        v2c64, r2c64 = v2c256[:64], r2c256[:64]

        # 3A: Fourier-BdG (L, N, eta_E, N_rays) table (all 256 ray jobs batched longest-N first!)
        t0_3a = time.time()
        print("  --- 3A. Fourier-BdG Convergence: CubeX y=140 (D/dmu=0.7222) ---", flush=True)
        fbdg_specs = [
            ('CubeX', D_cx140, 42.0,   80, (0.08,),       v24,   r24,   "24 [N=80] "),
            ('CubeX', D_cx140, 42.0,  112, (0.08,),       v24,   r24,   "24 full   "),
            ('CubeX', D_cx140, 42.0,  160, (0.08,),       v24,   r24,   "24 [N=160]"),
            ('CubeX', D_cx140, 84.0,  224, (0.04,),       v24,   r24,   "24 full   "),
            ('CubeX', D_cx140, 42.0,  112, (0.08,),       vcx32, rcx32, "32w (256e)"),
            ('CubeX', D_cx140, 84.0,  188, (0.08, 0.04),  vcx32, rcx32, "32w (256e)"),
            ('CubeX', D_cx140, 126.0, 280, (0.04, 0.02),  vcx32, rcx32, "32w (256e)"),
            ('CubeX', D_cx140, 168.0, 368, (0.02,),       vcx32, rcx32, "32w (256e)"),
            ('2Cube45z', D_2c180, 126.0, 280, (0.04, 0.02), v2c32, r2c32, "32w (512e)"),
        ]
        all_fb_items = []
        for s_idx, (ph_f, Dv_f, L, N, etas_f, vs, rs, nr_lbl) in enumerate(fbdg_specs):
            for i in range(len(vs)):
                all_fb_items.append((-N, s_idx, i, (ph_f, Dv_f, vs[i], rs[i], L, N, etas_f)))
        all_fb_items.sort(key=lambda x: x[0])
        fb_raw = list(ex.map(fbdg_ray_worker, [it[3] for it in all_fb_items]))
        fb_grouped = [[None] * len(sp[5]) for sp in fbdg_specs]
        for (_, s_idx, i, _), val in zip(all_fb_items, fb_raw):
            fb_grouped[s_idx][i] = val
        dt_3a = time.time() - t0_3a
        for s_idx, (ph_f, Dv_f, L, N, etas_f, vs, rs, nr_lbl) in enumerate(fbdg_specs):
            n_r = len(vs)
            res_f = np.array(fb_grouped[s_idx])
            for j, eta_E in enumerate(etas_f):
                arr = res_f[:, j, :]
                m = arr.mean(axis=0); se = arr.std(axis=0, ddof=1) / np.sqrt(n_r)
                tag = f"{ph_f:8s} N_rays={nr_lbl:10s}"
                print(f"    {tag} L={L:5.1f} N={N:3d} eta_E={eta_E:.2f}: "
                      f"R_N0={m[0]:.4f}±{se[0]:.4f} | F0={m[6]:.4f}±{se[6]:.4f} "
                      f"(b={m[3]:.3f},g={m[4]:.3f},r={m[5]:.3f}) | F1={m[7]:.4f}±{se[7]:.4f}", flush=True)
                if ph_f == 'CubeX' and L == 42.0 and N == 112 and eta_E == 0.08 and n_r == 24: f0_old_24 = m[6]
                if ph_f == 'CubeX' and L == 42.0 and N == 160 and eta_E == 0.08 and n_r == 24: f0_n160_24 = m[6]
                if ph_f == 'CubeX' and L == 126.0 and eta_E == 0.02 and n_r == 32: f0_126_32, se_126_32 = m[6], se[6]
                if ph_f == 'CubeX' and L == 168.0 and eta_E == 0.02 and n_r == 32: f0_168_32 = m[6]
        print(f"    (Part 3A batched 256 Fourier-BdG ray jobs completed in {dt_3a:.1f}s)", flush=True)
        assert abs(f0_n160_24 - f0_old_24) / f0_old_24 < 0.005, "UV cutoff N not converged!"
        assert abs(f0_168_32 - f0_126_32) < max(0.08 * f0_126_32, 0.5 * se_126_32), "Box length L not converged at eta_E=0.02!"

        # 3B: Infinite-Line Riccati Discretization (R_cut, ds, stride_s) & Nested Halton N_rays
        print("\n  --- 3B. Exact Infinite-Line Riccati Discretization (R_cut, ds, stride_s) & N_rays ---", flush=True)
        disc_specs = [("R_cut=45,ds=0.08,st=5", 45.0, 0.08, 5),
                      ("R_cut=60,ds=0.08,st=5", 60.0, 0.08, 5),
                      ("R_cut=90,ds=0.08,st=5", 90.0, 0.08, 5),
                      ("R_cut=45,ds=0.04,st=5", 45.0, 0.04, 5),
                      ("R_cut=45,ds=0.08,st=1", 45.0, 0.08, 1)]
        disc_tasks = [('CubeX', D_cx140, vcx16, rcx16, 0.02, 60.0, Rc, ds_v, st_v, None, False, 0.0, 0.0)
                      for _, Rc, ds_v, st_v in disc_specs]
        disc_res = list(ex.map(riccati_urca_worker, disc_tasks))
        disc_vals = {}
        for (lbl, _, _, _), (d_r, F_r) in zip(disc_specs, disc_res):
            _, _, rn0, _, Fm, _ = summarize_riccati_raw(d_r, F_r)
            disc_vals[lbl] = Fm[0.0]['tot']
            print(f"    CubeX(16w,eta=0.02) {lbl:22s}: R_N0={rn0:.5f}, F0={Fm[0.0]['tot']:.5f}, F1={Fm[1.0]['tot']:.5f}")
        assert abs(disc_vals["R_cut=45,ds=0.08,st=5"] - disc_vals["R_cut=90,ds=0.08,st=5"]) / disc_vals["R_cut=90,ds=0.08,st=5"] < 1e-3
        assert abs(disc_vals["R_cut=45,ds=0.08,st=5"] - disc_vals["R_cut=45,ds=0.04,st=5"]) / disc_vals["R_cut=45,ds=0.04,st=5"] < 5e-3
        assert abs(disc_vals["R_cut=45,ds=0.08,st=5"] - disc_vals["R_cut=45,ds=0.08,st=1"]) / disc_vals["R_cut=45,ds=0.08,st=1"] < 5e-3

        # Compute 256w (=2048e CubeX, =4096e 2Cube45z) in ONE batched map (8 workers x 64 rays!)
        t0 = time.time()
        b256_tasks = []
        for ph, Dv, vs, rs in [('CubeX', D_cx140, vcx256, rcx256), ('2Cube45z', D_2c180, v2c256, r2c256)]:
            for ix in np.array_split(np.arange(256), 4):
                b256_tasks.append((ph, Dv, vs[ix], rs[ix], 0.01, 60.0, 45.0, 0.08, 5, None, False, 0.0, 0.0))
        b256_res = list(ex.map(riccati_urca_worker, b256_tasks))
        dt256 = time.time() - t0
        raw_256 = {}
        print(f"    Nested Halton ray-count convergence in exact irreducible wedge (Riccati, eta=0.01; {dt256:.1f}s):", flush=True)
        for p_idx, (ph, lbl, mul) in enumerate([('CubeX', 'CubeX(y=140)', 8), ('2Cube45z', '2Cube45z(y=180)', 16)]):
            chunk = b256_res[4*p_idx : 4*p_idx + 4]
            d_raw = {sp: np.concatenate([d[sp] for d, _ in chunk]) for sp in ('u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r')}
            F_raw = {a_s: {k: np.concatenate([F[a_s][k] for _, F in chunk]) for k in ('b', 'g', 'r', 'tot', 's_tot')}
                     for a_s in (0.0, 0.5, 1.0)}
            raw_256[ph] = (summarize_riccati_raw(d_raw, F_raw), d_raw, F_raw)
            for n_r in (16, 32, 64, 128, 256):
                _, _, rn0, rn0_se, Fm, Fs = summarize_riccati_raw(d_raw, F_raw, n_sub=n_r)
                print(f"      {lbl:15s} {n_r:3d}w ({n_r*mul:4d}e): R_N0={rn0:.4f}±{rn0_se:.4f} | "
                      f"F0={Fm[0.0]['tot']:.4f}±{Fs[0.0]['tot']:.4f} | F1={Fm[1.0]['tot']:.4f}±{Fs[1.0]['tot']:.4f}", flush=True)

        # 3C: Broadening eta-convergence ladder on paired 64w rays (split sharp 64w into 2x32w, longest-first!)
        t0 = time.time()
        print("\n  --- 3C. Broadening eta-Convergence Ladder on Paired 64w Rays (Infinite-Line Riccati) ---", flush=True)
        eta_specs = [
            ('CubeX',    D_cx140, vcx64, rcx64, 'CubeX y=140 (GL, 64w=512e)',      False, [0.08, 0.04, 0.02, 0.01, 0.005]),
            ('CubeX',    0.4000,  vcx64, rcx64, 'CubeX y=140 (low-D, 2-pole sharp)', True, [0.04, 0.02, 0.01]),
            ('2Cube45z', D_2c180, v2c64, r2c64, '2Cube45z y=180 (GL, 64w=1024e)',  False, [0.08, 0.04, 0.02, 0.01, 0.005]),
        ]
        eta_items = []
        for ph, Dv, vs, rs, lbl, use_sharp, etas in eta_specs:
            for eta in etas:
                if (not use_sharp) and eta == 0.01 and ph in raw_256:
                    continue
                n_ch = 2 if use_sharp else 1
                cost = (2.0 if use_sharp else 1.0) * min(200.0, max(35.0, 2.5 / eta)) / n_ch
                for c_idx, ix in enumerate(np.array_split(np.arange(len(vs)), n_ch)):
                    eta_items.append((-cost, (lbl, eta), c_idx, n_ch,
                                      (ph, Dv, vs[ix], rs[ix], eta, 60.0, 45.0, 0.08, 5, None, use_sharp, 0.0, 0.0)))
        eta_items.sort(key=lambda x: x[0])
        eta_res = list(ex.map(riccati_urca_worker, [it[4] for it in eta_items]))
        eta_chunks = {}
        for (_, key, c_idx, n_ch, _), res_pair in zip(eta_items, eta_res):
            eta_chunks.setdefault(key, [None] * n_ch)[c_idx] = res_pair
        eta_out_map = {}
        for key, ch in eta_chunks.items():
            if len(ch) == 1:
                eta_out_map[key] = summarize_riccati_raw(ch[0][0], ch[0][1])
            else:
                d_raw = {sp: np.concatenate([d[sp] for d, _ in ch]) for sp in ('u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r')}
                F_raw = {a_s: {k: np.concatenate([F[a_s][k] for _, F in ch]) for k in ('b', 'g', 'r', 'tot', 's_tot')}
                         for a_s in (0.0, 0.5, 1.0)}
                eta_out_map[key] = summarize_riccati_raw(d_raw, F_raw)
        dt_3c = time.time() - t0
        print(f"    (Batched 11 eta-ladder runs completed in {dt_3c:.1f}s)", flush=True)
        eta_conv = {}
        for ph, Dv, vs, rs, lbl, use_sharp, etas in eta_specs:
            print(f"    {lbl}:", flush=True)
            eta_conv[lbl] = []
            for eta in etas:
                if (not use_sharp) and eta == 0.01 and ph in raw_256:
                    dm, dse, rn0, rn0_se, Fm, Fs = summarize_riccati_raw(raw_256[ph][1], raw_256[ph][2], n_sub=64)
                else:
                    dm, dse, rn0, rn0_se, Fm, Fs = eta_out_map[(lbl, eta)]
                eta_conv[lbl].append((eta, rn0, rn0_se, Fm, Fs, dm))
                print(f"      eta={eta:.4f}: R_N0={rn0:.4f}±{rn0_se:.4f} "
                      f"(ur={dm['u_r']:.3f},dr={dm['d_r']:.3f}) | "
                      f"F0={Fm[0.0]['tot']:.4f}±{Fs[0.0]['tot']:.4f} "
                      f"(b={Fm[0.0]['b']:.3f},g={Fm[0.0]['g']:.3f},r={Fm[0.0]['r']:.3f}) | "
                      f"F1={Fm[1.0]['tot']:.4f}±{Fs[1.0]['tot']:.4f}", flush=True)

        # 3D: CubeX Jackiw-Rebbi Soliton Band Crossing E=0, Nodal Resonance & 1/mu Regulation
        t0 = time.time()
        print("\n  --- 3D. CubeX Jackiw-Rebbi Soliton Band, Nodal Resonance & 1/mu Curvature Regulation ---", flush=True)
        dE_curv = 0.5 * (K0**2) * (17.5 / 500.0)  # k0^2 / (2 mu) = 0.03358 delta_mu
        print(f"    Physical 1/mu curvature scale at mu=500 MeV, y=140 MeV: dE_curv = k0^2/(2*mu) = {dE_curv:.4f} dmu")
        v_sol = np.array([0.778, -0.582, 0.237]); v_sol /= np.linalg.norm(v_sol)
        r_sol = np.array([0.5, 1.1, 0.3])
        sol_Es = list(ex.map(_soliton_bdg_worker, [(Dv, v_sol, r_sol) for Dv in [0.40, 0.55, 0.65, D_cx140, 0.80, 0.90]]))
        print("    Jackiw-Rebbi soliton band E_sol(Delta/dmu) on [1,-1,0] lobe: " +
              ", ".join(f"D={d:.2f}:{e:+.4f}" for d, e in sol_Es))
        assert sol_Es[0][1] < -0.015 and abs(sol_Es[3][1]) < 0.003 and sol_Es[-1][1] > 0.008

        # Batch Ray 242 checks AND 64w (=512e) 1/mu curvature regulation into ONE parallel ex.map (longest-first)!
        v256_f, r256_f = fibonacci_rays(256, seed=2026)
        v242, r242 = v256_f[242:243], r256_f[242:243]
        wp242 = K0 * abs(v242[0, 0] + v242[0, 1])
        curv_specs = [("E1=-dE, E2=0  ", -dE_curv, 0.0), ("E1=-dE, E2=-dE", -dE_curv, -dE_curv)]
        d3_tasks = []
        for eta in [0.04, 0.02, 0.01, 0.005]:
            d3_tasks.append(('CubeX', D_cx140, v242, r242, eta, 60.0, 45.0, 0.06, 6, None, False, 0.0, 0.0))
            d3_tasks.append(('CubeX', D_cx140, v242, r242, eta, 60.0, 45.0, 0.06, 6, None, False, -dE_curv, 0.0))
        d3_tasks.append(('CubeX', D_cx140, v242, r242, 0.005, 60.0, 150.0, 0.06, 6, None, False, 0.0, 0.0))
        for _, E1_s, E2_s in curv_specs:
            for eta in [0.04, 0.02, 0.01, 0.005]:
                d3_tasks.append(('CubeX', D_cx140, vcx64, rcx64, eta, 60.0, 45.0, 0.08, 5, None, False, E1_s, E2_s))
        d3_order = sorted(range(len(d3_tasks)),
                          key=lambda idx: -(d3_tasks[idx][2].shape[0] * (min(200.0, 2.5 / d3_tasks[idx][4]) + d3_tasks[idx][6])))
        d3_raw = list(ex.map(riccati_urca_worker, [d3_tasks[idx] for idx in d3_order]))
        d3_res = [None] * len(d3_tasks)
        for idx, val in zip(d3_order, d3_raw):
            d3_res[idx] = val
        r242_strict = [float(d3_res[2*i][1][0.0]['tot'][0]) for i in range(4)]
        r242_det = [float(d3_res[2*i+1][1][0.0]['tot'][0]) for i in range(4)]
        f242_150 = float(d3_res[8][1][0.0]['tot'][0])
        assert abs(r242_strict[-1] - f242_150) / r242_strict[-1] < 1e-4
        print(f"    Near-nodal ray 242 (wp={wp242:.3f}): strict HDET F0(0.04..0.005)={[round(x,2) for x in r242_strict]} "
              f"[R_cut=150:{f242_150:.2f}] vs 1/mu-detuned(-{dE_curv:.3f})={[round(x,2) for x in r242_det]}")
        assert r242_strict[-1] > 4.0 * r242_strict[0] and r242_det[-1] < 0.25 * r242_strict[-1]

        curv_brackets = {}
        for c_i, (lbl_c, _, _) in enumerate(curv_specs):
            vals_0 = []; vals_1 = []
            for e_i, eta in enumerate([0.04, 0.02, 0.01, 0.005]):
                d_r, F_r = d3_res[9 + 4*c_i + e_i]
                _, _, _, _, Fm, Fs = summarize_riccati_raw(d_r, F_r)
                vals_0.append((eta, Fm[0.0]['tot'], Fs[0.0]['tot']))
                vals_1.append((eta, Fm[1.0]['tot'], Fs[1.0]['tot']))
            curv_brackets[lbl_c] = (vals_0, vals_1)
            print(f"    64w(512e) CubeX ({lbl_c}) F0(0.04,0.02,0.01,0.005): " +
                  ", ".join(f"{v:.3f}±{s:.3f}" for _, v, s in vals_0) +
                  f" | F1(0.005)={vals_1[-1][1]:.3f}±{vals_1[-1][2]:.3f}", flush=True)
        print(f"    (Part 3D completed in {time.time()-t0:.1f}s)", flush=True)
        for lbl_c in curv_brackets:
            v01, v005 = curv_brackets[lbl_c][0][2][1], curv_brackets[lbl_c][0][3][1]
            assert abs(v005 - v01) / v01 < 0.15, f"1/mu-detuned CubeX did not stabilize for {lbl_c}: {v01}->{v005}"

        # ---------------------------------------------------------------------
        # PART 4: 2Cube45z EXACT-NORM PELL-PYTHAGOREAN APPROXIMANTS (TABLE 2)
        # ---------------------------------------------------------------------
        t0 = time.time()
        print("\n[4] 2Cube45z Exact-Norm Pell-Pythagorean Approximants (64w C_4h = 512e, Riccati eta=0.01)", flush=True)
        vrot64, rrot64 = wedge_rays('2Cube45z_rot', 64)
        triples = [
            ("1,0,1 (0.00 deg)",     1,   0,   1),
            ("4,3,5 (36.87 deg)",    4,   3,   5),
            ("21,20,29 (43.60 deg)", 21,  20,  29),
            ("120,119,169 (44.76)",  120, 119, 169),
            ("697,696,985 (44.96)",  697, 696, 985),
            ("exact (45.00 deg)",    1,   1,   np.sqrt(2.0)),
        ]
        p4_tasks = []
        for lbl, a, b, c in triples:
            cs = (a / c, b / c)
            assert abs(cs[0]**2 + cs[1]**2 - 1.0) < 1e-14
            p4_tasks.append(('2Cube45z', D_2c180, vrot64, rrot64, 0.01, 60.0, 45.0, 0.08, 5, cs, False, 0.0, 0.0))
        p4_res = list(ex.map(riccati_urca_worker, p4_tasks))
        approx_rows = []
        for (lbl, _, _, _), (d_r, F_r) in zip(triples, p4_res):
            dm, dse, rn0, rn0_se, Fm, Fs = summarize_riccati_raw(d_r, F_r)
            approx_rows.append((lbl, dm['u_r'], dse['u_r'], rn0, rn0_se,
                                Fm[0.0]['b'], Fm[0.0]['g'], Fm[0.0]['r'],
                                Fm[0.0]['tot'], Fs[0.0]['tot'], Fm[1.0]['tot'], Fs[1.0]['tot']))
            print(f"  {lbl:22s}: u_r={dm['u_r']:.4f}±{dse['u_r']:.4f}, R_N0={rn0:.4f}±{rn0_se:.4f} | "
                  f"F(a_s=0)={Fm[0.0]['tot']:.4f}±{Fs[0.0]['tot']:.4f} "
                  f"(b={Fm[0.0]['b']:.3f},g={Fm[0.0]['g']:.3f},r={Fm[0.0]['r']:.3f}) | "
                  f"F(a_s=1)={Fm[1.0]['tot']:.4f}±{Fs[1.0]['tot']:.4f}", flush=True)
        print(f"  (Part 4 batched 6 triples completed in {time.time()-t0:.1f}s)", flush=True)
        assert approx_rows[0][1] > 1.5 * approx_rows[-1][1], "0 deg must show antipodal collision spike!"
        assert abs(approx_rows[-2][1] - approx_rows[-1][1]) / approx_rows[-1][1] < 0.025
        assert abs(approx_rows[-2][3] - approx_rows[-1][3]) / approx_rows[-1][3] < 0.01
        assert abs(approx_rows[-2][8] - approx_rows[-1][8]) / approx_rows[-1][8] < 0.02

        # ---------------------------------------------------------------------
        # PART 5: CONVERGED TABLE 3 (ALL 8 BENCHMARKS + FINITE-T SPECIFIC HEAT)
        # ---------------------------------------------------------------------
        t0_p5 = time.time()
        print("\n[5] Converged Coupled-Channel Benchmarks (Table 3: Wedge Riccati + Exact 2PW)", flush=True)
        bench_specs = [
            ('2PW',      140.0, 6.25 / 17.5, False),
            ('CubeX',    100.0, gl_delta_over_dmu('CubeX', 100.0), False),
            ('CubeX',    140.0, gl_delta_over_dmu('CubeX', 140.0), False),
            ('CubeX',    160.0, gl_delta_over_dmu('CubeX', 160.0), False),
            ('CubeX',    140.0, 0.4000, True),
            ('2Cube45z', 140.0, gl_delta_over_dmu('2Cube45z', 140.0), False),
            ('2Cube45z', 180.0, gl_delta_over_dmu('2Cube45z', 180.0), False),
            ('2Cube45z', 220.0, gl_delta_over_dmu('2Cube45z', 220.0), False),
        ]
        # Non-uniform energy grid dense around E=0 for finite-T specific heat c_V(T)/c_V^unp(T)
        E_grid_cv = np.array([-2.0, -1.2, -0.7, -0.35, -0.15, -0.06, -0.02,
                               0.0, 0.02, 0.06, 0.15, 0.35, 0.7, 1.2, 2.0])
        x_int = np.linspace(-10.0, 10.0, 401)
        ker_cv = (3.0 / np.pi**2) * (x_int**2) / (4.0 * np.cosh(0.5 * x_int)**2)
        vcx128, rcx128 = vcx256[:128], rcx256[:128]
        v2c128, r2c128 = v2c256[:128], r2c256[:128]
        vcx24, rcx24 = vcx256[:24], rcx256[:24]
        v2c24, r2c24 = v2c256[:24], r2c256[:24]

        micro_out = {}
        cached_t3 = {
            ('CubeX', D_cx140, False): raw_256['CubeX'][0],
            ('CubeX', 0.4000,  True):  (eta_conv['CubeX y=140 (low-D, 2-pole sharp)'][2][5], None,
                                        eta_conv['CubeX y=140 (low-D, 2-pole sharp)'][2][1],
                                        eta_conv['CubeX y=140 (low-D, 2-pole sharp)'][2][2],
                                        eta_conv['CubeX y=140 (low-D, 2-pole sharp)'][2][3],
                                        eta_conv['CubeX y=140 (low-D, 2-pole sharp)'][2][4]),
            ('2Cube45z', D_2c180, False): raw_256['2Cube45z'][0],
        }
        # Batch the 4 uncached Table 3 benchmarks (128w each = 1024e CubeX / 2048e 2Cube45z, 2 chunks of 64 -> 8 tasks!)
        uncached_specs = [(ph, yv, Dv, use_sharp) for ph, yv, Dv, use_sharp in bench_specs
                          if ph != '2PW' and (ph, Dv, use_sharp) not in cached_t3]
        t3_tasks = []
        for ph, yv, Dv, use_sharp in uncached_specs:
            vs_ph, rs_ph = (vcx128, rcx128) if ph == 'CubeX' else (v2c128, r2c128)
            for ix in np.array_split(np.arange(128), 2):
                t3_tasks.append((ph, Dv, vs_ph[ix], rs_ph[ix], 0.01, 60.0, 45.0, 0.08, 5, None, use_sharp, 0.0, 0.0))
        t3_res = list(ex.map(riccati_urca_worker, t3_tasks))
        for b_i, (ph, yv, Dv, use_sharp) in enumerate(uncached_specs):
            ch = t3_res[2*b_i : 2*b_i + 2]
            d_raw = {sp: np.concatenate([d[sp] for d, _ in ch]) for sp in ('u_r', 'd_g', 's_b', 'd_r', 'u_g', 'u_b', 's_r')}
            F_raw = {a_s: {k: np.concatenate([F[a_s][k] for _, F in ch]) for k in ('b', 'g', 'r', 'tot', 's_tot')}
                     for a_s in (0.0, 0.5, 1.0)}
            cached_t3[(ph, Dv, use_sharp)] = summarize_riccati_raw(d_raw, F_raw)

        # Batch ALL finite-T DOS profiles (7 phases x 15 energies = 7 vectorized tasks in ONE ex.map!)
        cv_tasks = []; cv_keys = []
        for ph, yv, Dv, use_sharp in bench_specs:
            if ph != '2PW':
                v24_ph, r24_ph = (vcx24, rcx24) if ph == 'CubeX' else (v2c24, r2c24)
                cv_keys.append((ph, Dv, use_sharp))
                cv_tasks.append((ph, Dv, E_grid_cv, 0.02, v24_ph, r24_ph))
        RE_map = dict(zip(cv_keys, ex.map(riccati_E_profile_batch, cv_tasks)))

        for ph, yv, Dv, use_sharp in bench_specs:
            if ph == '2PW':
                dm = d2pw_ex; rn0 = R_tot_2pw; rn0_se = 0.0
                Fm = F2pw_ex; Fs = {a: {k: 0.0 for k in Fm[a]} for a in Fm}
                RE_arr = np.array([sum(analytic_2pw_dos(Dv, E_tilde=Ev, eta_broad=0.01).values()) / 9.0
                                   for Ev in E_grid_cv])
                sys_frac = 0.005  # exact analytic quadrature precision
            else:
                ckey = (ph, Dv, use_sharp)
                dm, _, rn0, rn0_se, Fm, Fs = cached_t3[ckey]
                assert abs((dm['d_g'] + dm['s_b'] - dm['u_r']) - 1.0) < 1e-10
                assert rn0 >= 1.0 / 3.0 - 1e-6
                RE_arr = RE_map[ckey]
                # Honest systematic uncertainty from eta-dependence + 1/mu detuning (from Part 3C/3D):
                if ph == 'CubeX' and Dv > 0.6:
                    sys_frac = 0.25   # encompasses strict-HDET eta=0.02..0.005 & 1/mu-detuned band
                elif ph == 'CubeX':
                    sys_frac = 0.15   # residual sharp-kernel eta->0 trend
                else:
                    sys_frac = 0.12   # 2Cube45z eta=0.02..0.005 trend + FBdG cross-check

            cv_T = {}
            for Td in [0.02, 0.05, 0.10, 0.20, 0.40]:
                Ri = np.interp(x_int * Td, E_grid_cv, RE_arr, left=RE_arr[0], right=RE_arr[-1])
                cv_T[Td] = float(np.trapezoid(ker_cv * Ri, x_int))

            # Assert robust color hierarchy reversal: green + red dominate over blue (>80% of F_tot(0))!
            gr_frac = (Fm[0.0]['g'] + Fm[0.0]['r']) / Fm[0.0]['tot']
            assert gr_frac > 0.80 and Fm[0.0]['g'] > 2.5 * Fm[0.0]['b'] and Fm[0.0]['r'] > 2.5 * Fm[0.0]['b']

            F0_eff = Fm[0.0]['tot'] + TAN2_THETA_C * Fm[0.0]['s_tot']
            F1_eff = Fm[1.0]['tot'] + TAN2_THETA_C * Fm[1.0]['s_tot']
            # Combined 1-sigma (stat + sys in quadrature)
            F0_err = float(np.hypot(Fs[0.0]['tot'], sys_frac * Fm[0.0]['tot']))
            F1_err = float(np.hypot(Fs[1.0]['tot'], sys_frac * Fm[1.0]['tot']))
            e0 = quark_durca_eps_coeff(F0_eff, 500.0, yv)
            e1 = quark_durca_eps_coeff(F1_eff, 500.0, yv)
            e0_err = quark_durca_eps_coeff(F0_err * (F0_eff / Fm[0.0]['tot']), 500.0, yv)
            e1_err = quark_durca_eps_coeff(F1_err * (F1_eff / Fm[1.0]['tot']), 500.0, yv)
            e_unp = quark_durca_eps_coeff(4.0 / np.pi, 500.0, yv)

            key = f"{ph}_y{int(yv)}_D{int(round(Dv*100))}"
            micro_out[key] = dict(
                R_N0=rn0, R_N0_se=rn0_se, dos=dm, cv_T=cv_T, y=yv,
                F0=Fm[0.0]['tot'], F0_se=Fs[0.0]['tot'], F0_tot_err=F0_err,
                F1=Fm[1.0]['tot'], F1_se=Fs[1.0]['tot'], F1_tot_err=F1_err,
                F0_eff=F0_eff, F1_eff=F1_eff,
                F0_eff_lo=max(F0_eff - F0_err * (F0_eff / Fm[0.0]['tot']), 0.01),
                F0_eff_hi=F0_eff + F0_err * (F0_eff / Fm[0.0]['tot']),
                F1_eff_lo=max(F1_eff - F1_err * (F1_eff / Fm[1.0]['tot']), 0.01),
                F1_eff_hi=F1_eff + F1_err * (F1_eff / Fm[1.0]['tot']),
                Fm=Fm, Fs=Fs, e0=e0, e1=e1, e0_err=e0_err, e1_err=e1_err,
            )
            print(f"  {ph:8s} y={yv:5.1f} D/dmu={Dv:.4f}: "
                  f"R_N0={rn0:.4f}±{rn0_se:.4f} (ur={dm['u_r']:.3f},dg={dm['d_g']:.3f},dr={dm['d_r']:.3f})")
            print(f"    c_V/c_V^unp: " + ", ".join(f"T/dmu={t:.2f}:{v:.3f}" for t, v in cv_T.items()))
            print(f"    a_s=0: F_b={Fm[0.0]['b']:.4f}, F_g={Fm[0.0]['g']:.4f}, F_r={Fm[0.0]['r']:.4f} | "
                  f"F_tot={Fm[0.0]['tot']:.4f}±{Fs[0.0]['tot']:.4f}(stat)±{sys_frac*Fm[0.0]['tot']:.4f}(sys) "
                  f"[g+r={100*gr_frac:.1f}%, +s:{Fm[0.0]['s_tot']:.3f}] -> eps7=({e0:.3e}±{e0_err:.2e}) ({e0/e_unp:.2f}x unp)")
            print(f"    a_s=1: F_b={Fm[1.0]['b']:.4f}, F_g={Fm[1.0]['g']:.4f}, F_r={Fm[1.0]['r']:.4f} | "
                  f"F_tot={Fm[1.0]['tot']:.4f}±{Fs[1.0]['tot']:.4f}(stat)±{sys_frac*Fm[1.0]['tot']:.4f}(sys) "
                  f"[+s:{Fm[1.0]['s_tot']:.3f}] -> eps7=({e1:.3e}±{e1_err:.2e}) ({e1/e_unp:.2f}x unp)", flush=True)
        print(f"  (Part 5 batched benchmarks + finite-T c_V completed in {time.time()-t0_p5:.1f}s)", flush=True)

        # ---------------------------------------------------------------------
        # PART 6: GR COMPACT-STAR COOLING, ERROR PROPAGATION & CAS A OBSTRUCTION AUDIT
        # ---------------------------------------------------------------------
        t0_p6 = time.time()
        print("\n[6] GR Compact-Star Cooling (with Propagated Error Bars) & Cassiopeia A Audit", flush=True)
        cx_b = micro_out['CubeX_y140_D72']
        c2_b = micro_out['2Cube45z_y180_D38']

        # 6A: Static CCSC cores across published benchmarks (parallelized via ex.map!)
        print("  --- 6A. Static CCSC Cores at t = 330 yr (Central [lo, hi] from Table 3 Error Bars) ---")
        p6a_meta = []; p6a_tasks = []
        for skey in ['Anglani_Nuc_1.4', 'Anglani_Hyb_1.4', 'HS_1.91', 'HS_1.93', 'HS_2.05']:
            st = STAR_MODELS[skey]
            clist = [('Nuclear / CFL', 0.0, 0.0, 0.0, 0.0, 140.0)]
            if st['R_Q_km'] > 0:
                clist += [
                    ('CubeX (a_s=0)',    cx_b['R_N0'], cx_b['F0_eff'], cx_b['F0_eff_lo'], cx_b['F0_eff_hi'], 140.0),
                    ('CubeX (a_s=1)',    cx_b['R_N0'], cx_b['F1_eff'], cx_b['F1_eff_lo'], cx_b['F1_eff_hi'], 140.0),
                    ('2Cube45z (a_s=0)', c2_b['R_N0'], c2_b['F0_eff'], c2_b['F0_eff_lo'], c2_b['F0_eff_hi'], 180.0),
                    ('2Cube45z (a_s=1)', c2_b['R_N0'], c2_b['F1_eff'], c2_b['F1_eff_lo'], c2_b['F1_eff_hi'], 180.0),
                ]
            for clbl, rn0, ft, ft_lo, ft_hi, yv in clist:
                p6a_meta.append((skey, clbl, ft))
                p6a_tasks.append((st, rn0, ft, ft_lo, ft_hi, yv))
        p6a_res = list(ex.map(_p6a_worker, p6a_tasks))
        last_skey = None
        for (skey, clbl, ft), (m_fe, m_ac, m_ac_loT, m_ac_hiT) in zip(p6a_meta, p6a_res):
            if skey != last_skey:
                st = STAR_MODELS[skey]
                ep, gs = star_gr_factors(st['M'], st['R_km'])
                print(f"    {skey:15s} (M={st['M']}, R={st['R_km']} km, R_Q={st['R_Q_km']} km, e^Phi={ep:.4f}, g_s14={gs:.3f}):")
                last_skey = skey
            assert m_fe['drop_10yr'] < 0.43 and m_ac['drop_10yr'] < 0.43
            band = f"[{m_ac_loT['Ts_MK']:.3f},{m_ac_hiT['Ts_MK']:.3f}]" if ft > 0 else ""
            print(f"      {clbl:17s} | Fe: Ts={m_fe['Ts_MK']:.3f} ({m_fe['Ts_inf_MK']:.3f} inf) MK, {m_fe['drop_10yr']:.3f}%/dec "
                  f"| Acc: Ts={m_ac['Ts_MK']:.3f} {band:13s} ({m_ac['Ts_inf_MK']:.3f} inf) MK, {m_ac['drop_10yr']:.3f}%/dec")

        # 6B: Maximum static CCSC core radius R_Q for T_s(330 yr) >= 2.05 MK (parallelized!)
        print("\n  --- 6B. Upper Bound on Static Core Radius R_Q for T_s(330 yr) >= 2.05 MK ---")
        p6b_meta = []; p6b_tasks = []
        for base in ['CasA_1.55', 'HS_1.93']:
            for env in ['iron', 'accreted']:
                for plbl, bdict, fkey, flo, fhi in [
                    ('CubeX(a_s=0)',    cx_b, 'F0_eff', 'F0_eff_lo', 'F0_eff_hi'),
                    ('CubeX(a_s=1)',    cx_b, 'F1_eff', 'F1_eff_lo', 'F1_eff_hi'),
                    ('2Cube45z(a_s=0)', c2_b, 'F0_eff', 'F0_eff_lo', 'F0_eff_hi'),
                    ('2Cube45z(a_s=1)', c2_b, 'F1_eff', 'F1_eff_lo', 'F1_eff_hi'),
                ]:
                    p6b_meta.append((base, env, plbl))
                    p6b_tasks.append((base, env, bdict['R_N0'], bdict['y'], bdict[fkey], bdict[flo], bdict[fhi]))
        for (base, env, plbl), (rq_c, rq_lo, rq_hi) in zip(p6b_meta, ex.map(_p6b_worker, p6b_tasks)):
            vq = (rq_c / STAR_MODELS[base]['R_km'])**3
            print(f"    {base:9s} [{env:8s}] {plbl:15s}: R_Q_max={rq_c:.3f} [{rq_lo:.3f},{rq_hi:.3f}] km (V_Q/V={vq:.2e})")

        # 6C: Sharp transition cliff & Temperature-triggered (Sedrakian13 form) obstruction (parallelized!)
        print("\n  --- 6C. Sharp Transition Cliff & Temperature-Triggered (Sedrakian13) Obstruction ---")
        st193 = STAR_MODELS['HS_1.93']
        ep193, _ = star_gr_factors(st193['M'], st193['R_km'])
        m_cfl = casa_metrics(simulate_cooling(st193, 0.0, 0.0, envelope='accreted', R_pSF=0.02), 325.0)
        Tc325 = m_cfl['Tb_GK'] * 1e9 / (ep193**0.15)
        for plbl, bdict in [('CubeX(a_s=0)', cx_b), ('2Cube45z(a_s=0)', c2_b)]:
            tr = dict(mode='CFL_to_CCSC', T_star_K=Tc325 * 0.99, w_K=5.0e5)
            tg = np.array([290.0, 310.0, 325.0, 330.0, 332.0, 335.0, 340.0])
            rs = simulate_cooling(st193, bdict['R_N0'], bdict['F0_eff'], envelope='accreted',
                                  y=bdict['y'], R_pSF=0.02, transition=tr, t_yr_grid=tg, method='Radau')
            Ts = rs['T_s'] / 1e6
            print(f"    Sharp cliff {plbl:15s} (T*={Tc325*0.99/1e8:.2f}e8 K): "
                  + " -> ".join(f"t={int(t)}:{v:.2f}" for t, v in zip(tg, Ts)) + " MK")
            assert Ts[0] > 4.0 and Ts[-1] < 2.0

        p6c_meta = []; p6c_tasks = []
        for env in ['iron', 'accreted']:
            for plbl, bdict in [('CubeX(a_s=0)', cx_b), ('2Cube45z(a_s=0)', c2_b)]:
                for tgt_d in [1.6, 4.0]:
                    p6c_meta.append((env, plbl, tgt_d))
                    p6c_tasks.append((st193, env, bdict['R_N0'], bdict['F0_eff'], bdict['y'], tgt_d))
        for (env, plbl, tgt_d), (TsK, wK, m) in zip(p6c_meta, ex.map(_p6c_ttrig_worker, p6c_tasks)):
            print(f"    T-trig [{env:8s}] {plbl:15s} tgt={tgt_d:.1f}%/dec -> "
                  f"T*={TsK/1e8:.3f}e8 K ({TsK*KB_MEV_K*1e3:.1f} keV), w={wK/1e7:.2f}e7 K | "
                  f"Ts={m['Ts_MK']:.3f} MK, drop={m['drop_10yr']:.2f}%/dec")

        # 6D: Physical Obstruction Audit (Latent Heat, Exothermic Energy Budget, Spin-Down Timescale)
        print("\n  --- 6D. Physical Conversion Obstructions: Latent Heat, Exothermic Budget & Spin-Down ---")
        for skey, plbl, ph, yv, bdict in [('HS_1.93', 'CubeX(y=140)', 'CubeX', 140.0, cx_b),
                                          ('HS_1.93', '2Cube45z(y=180)', '2Cube45z', 180.0, c2_b),
                                          ('CasA_1.55', 'CubeX(y=140)', 'CubeX', 140.0, cx_b)]:
            st = STAR_MODELS[skey]
            r_ref = simulate_cooling(st, 0.0, 0.0, envelope='accreted', y=yv, R_pSF=1.0)
            T_b_210 = (1e9 / 18.1) * ((2.10 / (r_ref['g_s_14']**0.25)) ** (1.0 / 0.55))
            T_core_210 = T_b_210 * (r_ref['e_Phi_s'] / r_ref['e_Phi_core'])
            E_th_star = 0.5 * (r_ref['V_N'] * r_ref['c_n_eff']) * (T_core_210**2)
            E_rev_full = r_ref['V_Q'] * (bdict['R_N0'] * quark_cv_unp_coeff(500.0, yv)[0] + quark_cv_unp_coeff(500.0, yv)[1]) * (T_core_210**2)
            om = gl_condensation_energy(ph, yv)
            E_cond_full = r_ref['V_Q'] * abs(om['erg_cm3'])
            f_diag = 0.03
            frac_exo_crit = E_th_star / (f_diag * E_cond_full)
            print(f"    {skey:9s} {plbl:15s}: T_core(Ts=2.1MK)={T_core_210/1e8:.2f}e8 K ({T_core_210*KB_MEV_K*1e3:.1f} keV), "
                  f"E_th={E_th_star:.2e} erg, E_lat^rev(f=1)={E_rev_full:.2e} erg, "
                  f"E_cond(f=1)={E_cond_full:.2e} erg | critical overstress (f=3%): dOm/|Om_cond|={frac_exo_crit:.2e}")
            assert E_cond_full > 1e3 * E_th_star and frac_exo_crit < 1e-2

        I_ns = 1.5e45; R_ns = 1.33e6
        sd_check = {}
        for B_G, P0_ms in [(1e11, 100.0), (1e11, 10.0), (1e11, 1.0), (3e10, 100.0)]:
            P0 = P0_ms * 1e-3
            tau_sd_sec = (3.0 * I_ns * (C_LIGHT**3) * (P0**2)) / (4.0 * (np.pi**2) * (B_G**2) * (R_ns**6))
            tau_sd_yr = tau_sd_sec / YR_SEC
            Edot_sd = (2.0 * (np.pi**2) * I_ns) / ((P0**2) * tau_sd_sec)
            sd_check[(B_G, P0_ms)] = (tau_sd_yr, Edot_sd)
            print(f"    Dipole spin-down (B={B_G:.1e} G, P0={P0_ms:5.1f} ms): "
                  f"tau_sd={tau_sd_yr:.2e} yr, Edot={Edot_sd:.2e} erg/s")
        assert sd_check[(1e11, 100.0)][0] > 1e7, "CCO at P0=100 ms, B=1e11 G must have tau_sd > 1e7 yr!"
        assert sd_check[(1e11, 1.0)][1] > 1e41, "Forced 1 ms spin at B=1e11 G exceeds Cas A PWN bounds by >10^7!"

        # 6E: Diagnostic-only phenomenological f(t) fits (parallelized!)
        print("\n  --- 6E. Diagnostic-Only Phenomenological f(t) Comparison (NOT Established; Fitted to Cas A) ---")
        p6e_meta = []; p6e_tasks = []
        for skey, R_pSF, env in [('HS_1.93', 1.0, 'accreted'), ('CasA_1.55', 0.02, 'accreted')]:
            for plbl, ph, bdict, fkey in [('CubeX(a_s=0)', 'CubeX', cx_b, 'F0_eff'),
                                          ('2Cube45z(a_s=0)', '2Cube45z', c2_b, 'F0_eff')]:
                for tgt_d in [1.6, 2.2]:
                    for rev_lat in [False, True]:
                        p6e_meta.append((skey, plbl, tgt_d, rev_lat))
                        p6e_tasks.append((skey, R_pSF, env, plbl, bdict['R_N0'], bdict[fkey], bdict['y'], tgt_d, rev_lat))
        for (skey, plbl, tgt_d, rev_lat), (t0y, tauy, f330, m330, Ts1k, exo_res) in zip(p6e_meta, ex.map(_p6e_front_worker, p6e_tasks)):
            lat_lbl = "+revLat" if rev_lat else "noLat  "
            print(f"    {skey:9s} {plbl:15s} tgt={tgt_d:.1f}% [{lat_lbl}]: t0={t0y:5.1f} yr, tau={tauy:5.1f} yr, "
                  f"f(330)={f330:.2e} | Ts={m330['Ts_MK']:.3f} ({m330['Ts_inf_MK']:.3f} inf) MK, "
                  f"drop={m330['drop_10yr']:.2f}%/dec, Ts(1kyr)={Ts1k:.3f} MK")
            if exo_res is not None:
                m_exo1, m_exo5 = exo_res
                print(f"      -> With 1e-3*|Om_cond| exothermic overstress: Ts(330)={m_exo1['Ts_MK']:.3f} MK, "
                      f"drop={m_exo1['drop_10yr']:+.2f}%/dec (halves cooling rate; spoils Cas A!)")
                print(f"      -> With 1e-2*|Om_cond| exothermic overstress: Ts(330)={m_exo5['Ts_MK']:.3f} MK, "
                      f"drop={m_exo5['drop_10yr']:+.2f}%/dec (heats star >2.5 MK & stalls/reverses cooling!)")
                assert m_exo1['drop_10yr'] < 1.0 and m_exo5['Ts_MK'] > 2.5 and m_exo5['drop_10yr'] < 0.2, \
                    "Exothermic overstress must spoil/stall Cas A cooling!"
        print(f"  (Part 6 parallelized GR cooling + obstruction audit completed in {time.time()-t0_p6:.1f}s)", flush=True)

    elapsed = time.time() - T_START
    print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")


if __name__ == '__main__':
    main()
