#!/usr/bin/env python3
"""
Standalone verification & reproduction script for Physics Commons problem PC-004718 (PC-4718):
Microscopic photocurrent in a 1 um gold-graphene-gold junction driven by a spatially
and temporally varying few-cycle optical near field.

Requirements: Python 3 stdlib, numpy, scipy ONLY (no numba, no network, no external data).
Run from any directory (e.g. `python3 /workspace/submission/PC-004718/verify.py`).

Reproduces every quantitative result in SOLUTION.md:
  1. 2D TM Maxwell FDFD electrodynamics of the 30 nm Au / 5 nm Ti / 1 um graphene / 4H-SiC
     junction (Boolakee et al., Nature 605, 251 (2022), Fig. S4a), verifying bare-SiC limit,
     near-field amplitude/carrier-phase match to Fig. S4, plasmonic group-delay shift of
     true local CEP, and under-contact field penetration.
  2. Exact origin- and gauge-invariance proof (Velocity/Peierls, Length/PZW with compensating
     lead shifts Delta_alpha(t), +370 nm shifted-origin Length/PZW, and nonlinear space-time
     mixed gauge chi(x,t)) with distributed contact overlap and gauge-covariant T2=20 fs
     dephasing, plus O(dt^4) convergence, audit of unshifted length gauge (Delta_alpha=0),
     and complex64 / Strang-T2 precision audits against complex128 continuous RK4.
  3. Full 2D Brillouin-zone-integrated open-system WBL + Pade-ADM (contiguous CSR ETD4RK)
     microscopic transport on unscaled monolayer graphene (tau=-3.0 eV, a=0.246 nm, T=300 K):
       (a) Core uniform-field vs 2D Maxwell FDFD near-field comparison across CEP (mu_F=0),
           including spatially resolved conduction-band excitations, interfacial polarization,
           and prompt (t=16 fs) vs post-pulse (18-22.5 fs) ballistic real-carrier currents;
       (b) Extended under-metal contact-overlap (6 nm beneath Ti/Au, G=0.1 & 0.4 eV),
           2 nm rounded-corner FDFD, and non-dispersive digitized Fig. S4 ablation models;
       (c) Experimental epitaxial graphene doping (mu_F = +0.3 eV), resolving individual
           per-lead charges Q_L(phi_CE) and Q_R(phi_CE) = Q_L(phi_CE + pi) and symmetric
           gradient-enhanced photo-charging Q_sym = (Q_L + Q_R)/2;
       (d) Incident field-strength onset scaling (E0 = 0.9, 1.8, 2.3 V/nm), coupling
           scaling (Gamma_L = 0.4 eV), and gauge-covariant dephasing (T2 = 20 fs);
       (e) Full L = 1 um strip conduction-band excitation budget and Local-Field
           Approximation (LFA) vs exact nonlocal open-system TD-NEGF comparison.
  4. Convergence assertions: complex64 vs complex128 (< 1e-6), Strang-T2 vs continuous RK4,
     causal window convergence (L_win = 20 vs 28 nm), and charge conservation (< 1e-13).
"""
import os
# Prevent BLAS thread oversubscription inside worker processes (must be set before numpy import)
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import scipy.sparse as sp
from scipy.sparse import _sparsetools
import scipy.sparse.linalg as spla
from scipy.interpolate import CubicSpline
from scipy.linalg import eigh, solve_banded
from scipy.special import erf

# ==============================================================================
# Physical constants (units: nm, fs, eV, elementary charge |e| = 1)
# ==============================================================================
C0 = 299.792458             # nm / fs
HBAR = 0.6582119569         # eV * fs
KB_T = 0.025851991          # eV at T = 300 K
ALPHA_FS = 1.0 / 137.035999 # fine-structure constant
A_LAT = 0.246               # nm (graphene lattice constant)
A_CC = A_LAT / np.sqrt(3.0) # 0.142028 nm
TAU_HOP = -3.0              # eV (nearest-neighbor hopping, Boolakee et al. 2022)
LY_CELL = np.sqrt(3.0) * A_LAT  # 0.426085 nm (periodic y-cell, zigzag-along-x)
V_FERMI = np.sqrt(3.0) * A_LAT * abs(TAU_HOP) / (2.0 * HBAR)  # 0.9718 nm/fs
PA_PER_E_80MHZ = 1.602176634e-19 * 80e6 * 1e12  # 12.817413 pA / (e per pulse)
def _detect_workers(cap=12):
    ncpu = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max", "r") as _f:
            parts = _f.read().split()
            if parts[0] != "max":
                ncpu = min(ncpu, max(1, int(round(int(parts[0]) / int(parts[1])))))
    except Exception:
        pass
    try:
        ncpu = min(ncpu, len(os.sched_getaffinity(0)))
    except Exception:
        pass
    return max(1, min(ncpu, cap))

N_WORKERS = _detect_workers(12)


# ==============================================================================
# PART 1: 2D TM MAXWELL FDFD SOLVER FOR Au(30nm)/Ti(5nm)/Graphene/4H-SiC
# ==============================================================================
def eps_au_vial(hw_ev):
    """Causal Drude-Lorentz permittivity of Au (Vial et al., PRB 71, 085416 (2005))."""
    w = hw_ev
    return 5.9673 - 8.737**2 / (w**2 + 1j * 0.0658 * w) - 1.09 * 2.685**2 / (w**2 - 2.685**2 + 2j * 0.433 * w)


def eps_ti_drude(hw_ev):
    """Causal Drude permittivity of Ti fitted to Johnson & Christy at 827 nm (-6.09 + 25.34i)."""
    w = hw_ev
    return 6.58 - 11.94**2 / (w**2 + 1j * 3.00 * w)


def build_maxwell_grids(L_gap=1000.0, h_ti=5.0, h_au=30.0, d_fine=1.0, d_coarse=16.0):
    x_edge = 0.5 * L_gap
    x_half_span = 2500.0
    n_f = int(round(44.0 / d_fine))
    x_fine = np.linspace(x_edge - 22.0, x_edge + 22.0, n_f + 1)
    x_left, pos, dx = [], x_edge - 22.0, d_fine
    while pos > 0.0:
        dx = min(9.0, dx * 1.16)
        if pos - dx <= 0.0:
            break
        pos -= dx
        x_left.append(pos)
    x_left = np.array([0.0] + x_left[::-1])
    if len(x_left) > 2 and (x_left[1] - x_left[0]) < 0.5 * (x_left[2] - x_left[1]):
        x_left = np.delete(x_left, 1)
    x_right, pos, dx = [], x_edge + 22.0, d_fine
    while pos < x_half_span:
        dx = min(d_coarse, dx * 1.16)
        pos += dx
        x_right.append(pos)
    x_pos = np.concatenate((x_left, x_fine, np.array(x_right)))
    x_p = np.concatenate((-x_pos[:0:-1], x_pos))

    n_zf = int(round((h_ti + h_au + 14.0) / d_fine))
    z_mid = np.linspace(-7.0, h_ti + h_au + 7.0, n_zf + 1)
    z_up, pos, dz = [], z_mid[-1], d_fine
    while pos < 760.0:
        dz = min(d_coarse, dz * 1.16)
        pos += dz
        z_up.append(pos)
    z_dn, pos, dz = [], z_mid[0], d_fine
    while pos > -680.0:
        dz = min(d_coarse, dz * 1.16)
        pos -= dz
        z_dn.append(pos)
    z_p = np.concatenate((np.array(z_dn[::-1]), z_mid, np.array(z_up)))
    return x_p, z_p


def _solve_fdfd_freq_pair(args):
    hw_ev, x_p, z_p, L_gap, h_ti, h_au, n_sic, w0_beam = args
    w_rad = hw_ev / HBAR
    k0 = w_rad / C0
    Nx, Nz = len(x_p) - 1, len(z_p) - 1
    x_h = 0.5 * (x_p[:-1] + x_p[1:])
    z_h = 0.5 * (z_p[:-1] + z_p[1:])
    dx_p, dz_p = np.diff(x_p), np.diff(z_p)
    dx_h, dz_h = np.diff(x_h), np.diff(z_h)
    k_gr = int(np.argmin(np.abs(z_p)))

    pml_x, pml_z = 360.0, 240.0
    x_ps = x_p[-1] - pml_x
    z_pt, z_pb = z_p[-1] - pml_z, z_p[0] + pml_z

    def s_pml(coord, c_start, width, n_bg=1.0):
        s_max = -4.0 * np.log(1e-7) * C0 / (2.0 * n_bg * width)
        d = np.clip((coord - c_start) / width, 0.0, 1.0)
        return 1.0 + 1j * (s_max / w_rad) * (d ** 3)

    dx_p_c = dx_p * s_pml(np.abs(x_h), x_ps, pml_x, 1.0)
    dx_h_c = dx_h * s_pml(np.abs(x_p[1:-1]), x_ps, pml_x, 1.0)
    dz_p_c = dz_p * (s_pml(z_h, z_pt, pml_z, 1.0) + s_pml(-z_h, -z_pb, pml_z, n_sic) - 1.0)
    dz_h_c = dz_h * (s_pml(z_p[1:-1], z_pt, pml_z, 1.0) + s_pml(-z_p[1:-1], -z_pb, pml_z, n_sic) - 1.0)

    eps_au, eps_ti = eps_au_vial(hw_ev), eps_ti_drude(hw_ev)
    XX_ex, ZZ_ex = np.meshgrid(x_h, z_p[1:-1], indexing='ij')
    XX_ez, ZZ_ez = np.meshgrid(x_p[1:-1], z_h, indexing='ij')

    def build_eps(X, Z, struct):
        eps = np.ones(X.shape, dtype=np.complex128)
        if not struct:
            return eps
        eps[Z < -1e-9] = n_sic**2
        eps[(np.abs(Z) <= 1e-9) & (np.abs(X) < 0.5 * L_gap)] = 0.5 * (1.0 + n_sic**2)
        in_m = np.abs(X) >= 0.5 * L_gap - 1e-9
        eps[in_m & (Z > 1e-9) & (Z < h_ti - 1e-9)] = eps_ti
        eps[in_m & (np.abs(Z) <= 1e-9)] = 0.5 * (n_sic**2 + eps_ti)
        eps[in_m & (Z > h_ti + 1e-9) & (Z < h_ti + h_au - 1e-9)] = eps_au
        eps[in_m & (np.abs(Z - h_ti) <= 1e-9)] = 0.5 * (eps_ti + eps_au)
        eps[in_m & (np.abs(Z - (h_ti + h_au)) <= 1e-9)] = 0.5 * (1.0 + eps_au)
        return eps

    k_src = int(np.argmin(np.abs(z_p - 380.0)))
    beam_x = np.exp(-(x_h / w0_beam)**2)
    beam_x *= np.where(np.abs(x_h) > x_ps - 100.0, np.exp(-((np.abs(x_h) - (x_ps - 100.0)) / 120.0)**2), 1.0)
    H_inc_below = beam_x * np.exp(-1j * k0 * (z_h[k_src - 1] - z_p[k_src]))
    H_inc_above = beam_x * np.exp(-1j * k0 * (z_h[k_src] - z_p[k_src]))

    def solve_one(struct):
        e_ex = build_eps(XX_ex, ZZ_ex, struct)
        e_ez = build_eps(XX_ez, ZZ_ez, struct)
        if struct:
            dz_gr = 0.5 * (dz_p[k_gr - 1] + dz_p[k_gr])
            e_ex[:, k_gr - 1] += 1j * (np.pi * ALPHA_FS) / (k0 * dz_gr)
        fx = 1.0 / (e_ez * dx_h_c[:, None])
        fz = 1.0 / (e_ex * dz_h_c[None, :])
        diag = np.full((Nx, Nz), k0**2, dtype=np.complex128)
        cx_p, cx_m = fx / dx_p_c[:-1, None], fx / dx_p_c[1:, None]
        cz_p, cz_m = fz / dz_p_c[None, :-1], fz / dz_p_c[None, 1:]
        diag[:-1, :] -= cx_p; diag[1:, :] -= cx_m
        diag[:, :-1] -= cz_p; diag[:, 1:] -= cz_m

        off_zp = np.zeros((Nx, Nz), dtype=np.complex128); off_zp[:, :-1] = cz_p
        off_zm = np.zeros((Nx, Nz), dtype=np.complex128); off_zm[:, 1:] = cz_m
        off_xp = np.zeros((Nx, Nz), dtype=np.complex128); off_xp[:-1, :] = cx_p
        off_xm = np.zeros((Nx, Nz), dtype=np.complex128); off_xm[1:, :] = cx_m
        A = sp.diags([off_xm.ravel()[Nz:], off_zm.ravel()[1:], diag.ravel(),
                      off_zp.ravel()[:-1], off_xp.ravel()[:-Nz]],
                     offsets=[-Nz, -1, 0, 1, Nz], format='csc')
        rhs = np.zeros((Nx, Nz), dtype=np.complex128)
        rhs[:, k_src - 1] = -cz_p[:, k_src - 1] * H_inc_above
        rhs[:, k_src] = +cz_m[:, k_src - 1] * H_inc_below
        H_sol = spla.spsolve(A, rhs.ravel()).reshape(Nx, Nz)
        return -(H_sol[:, k_gr] - H_sol[:, k_gr - 1]) / (1j * k0 * e_ex[:, k_gr - 1] * dz_h_c[k_gr - 1])

    Ex_vac = solve_one(False)
    Ex_het = solve_one(True)
    i_cen = int(np.argmin(np.abs(x_h)))
    return x_h, Ex_het / Ex_vac[i_cen]


def compute_maxwell_transfer(pool):
    x_p, z_p = build_maxwell_grids(d_fine=1.0, d_coarse=16.0)
    hw_raw = np.linspace(0.4, 2.6, 31)
    args = [(float(hw), x_p, z_p, 1000.0, 5.0, 30.0, 2.6, 1800.0) for hw in hw_raw]
    outs = list(pool.map(_solve_fdfd_freq_pair, args))
    x_h = outs[0][0]
    T_xw = np.array([o[1] for o in outs])
    T_xw = 0.5 * (T_xw + T_xw[:, ::-1])
    mask_x = np.abs(x_h) <= 650.0
    x_nm = x_h[mask_x]
    xi_sic = 2.0 / (1.0 + 2.6)
    T_rel_raw = T_xw[:, mask_x] / xi_sic

    hw_dense = np.linspace(0.4, 2.6, 441)
    T_dense = (CubicSpline(hw_raw, T_rel_raw.real, axis=0)(hw_dense)
               + 1j * CubicSpline(hw_raw, T_rel_raw.imag, axis=0)(hw_dense))
    w0 = 1.5 / HBAR
    tau0 = 6.0 / (2.0 * np.sqrt(np.log(2.0)))
    w_dense = hw_dense / HBAR
    dw = w_dense[1] - w_dense[0]
    A_spec = -(1j / w0) * np.sqrt(2.0 * np.pi) * tau0 * np.exp(-0.5 * ((w_dense - w0) * tau0)**2)
    E_spec = 1j * w_dense * A_spec
    return (x_nm, w_dense, dw, T_dense, A_spec, E_spec, xi_sic)


def synth_maxwell(x_eval, t_grid, mpack):
    x_nm, w_dense, dw, T_dense, A_spec, E_spec, _ = mpack
    Nw, Nx_e = len(w_dense), len(x_eval)
    T_eval = np.empty((Nw, Nx_e), dtype=np.complex128)
    for iw in range(Nw):
        T_eval[iw] = np.interp(x_eval, x_nm, T_dense[iw].real) + 1j * np.interp(x_eval, x_nm, T_dense[iw].imag)
    phase_wt = np.exp(-1j * w_dense[:, None] * t_grid[None, :])
    A_an = (dw / (2.0 * np.pi)) * (T_eval.T @ (A_spec[:, None] * phase_wt))
    E_an = (dw / (2.0 * np.pi)) * (T_eval.T @ (E_spec[:, None] * phase_wt))
    return A_an, E_an


def eval_fig_s4_digitized(x_nm):
    """Vector-path digitized Fig. S4b & S4c of Boolakee et al., Nature 605, 251 (2022)."""
    def ec(p0, p1, p2, p3, ts):
        return ((1-ts)**3)*p0 + 3*((1-ts)**2)*ts*p1 + 3*(1-ts)*(ts**2)*p2 + (ts**3)*p3

    x0, y0 = 28.177, 99.715
    sb = [('L',(0,0),(.057,-2.262)),('L',(.057,-2.262),(.114,-5.136)),('L',(.114,-5.136),(.171,-8.361)),
          ('L',(.171,-8.361),(.229,-11.676)),('C',(.229,-11.676),(.604,-42.425),(2.132,-34.027),(22.108,-32.628)),
          ('L',(22.108,-32.628),(22.222,-32.619)),('C',(22.222,-32.619),(29.539,-31.996),(36.836,-32.309),(44.159,-32.57)),
          ('L',(44.159,-32.57),(44.33,-32.576)),('C',(44.33,-32.576),(59.141,-33.318),(73.607,-32.088),(88.375,-32.059)),
          ('L',(88.375,-32.059),(88.604,-32.059))]
    xb, yb = [], []
    ts = np.linspace(0, 1, 150)
    for seg in sb:
        if seg[0] == 'L':
            for p in seg[1:]: xb.append(x0+p[0]); yb.append(y0+p[1])
        else:
            xb.extend(x0 + ec(seg[1][0], seg[2][0], seg[3][0], seg[4][0], ts))
            yb.extend(y0 + ec(seg[1][1], seg[2][1], seg[3][1], seg[4][1], ts))
    xb = (-0.5 + (np.array(xb) - 27.999) / 177.391) * 1000.0
    xib = 0.5 + (np.array(yb) - 66.286) / 22.552
    ob = np.argsort(xb); xb, xib = xb[ob], xib[ob]

    x0, y0 = 28.177, 22.54
    sc = [('L',(0,0),(.057,.633)),('L',(.057,.633),(.114,1.299)),('L',(.114,1.299),(.171,1.981)),
          ('L',(.171,1.981),(.229,2.66)),('L',(.229,2.66),(.286,3.319)),
          ('C',(.286,3.319),(1.088,10.184),(2.945,24.165),(11.083,26.91)),('L',(11.083,26.91),(11.197,26.952)),
          ('C',(11.197,26.952),(14.546,28.167),(18.542,27.965),(22.051,27.75)),('L',(22.051,27.75),(22.222,27.739)),
          ('C',(22.222,27.739),(29.636,27.143),(36.694,26.479),(44.159,26.943)),('L',(44.159,26.943),(44.33,26.953)),
          ('C',(44.33,26.953),(59.484,28.256),(73.006,29.888),(88.375,29.546)),('L',(88.375,29.546),(88.604,29.546))]
    xc, yc = [], []
    for seg in sc:
        if seg[0] == 'L':
            for p in seg[1:]: xc.append(x0+p[0]); yc.append(y0+p[1])
        else:
            xc.extend(x0 + ec(seg[1][0], seg[2][0], seg[3][0], seg[4][0], ts))
            yc.extend(y0 + ec(seg[1][1], seg[2][1], seg[3][1], seg[4][1], ts))
    xc = (-0.5 + (np.array(xc) - 27.999) / 177.391) * 1000.0
    dphic = ((np.array(yc) - 50.705) / 63.9) * np.pi
    oc = np.argsort(xc); xc, dphic = xc[oc], dphic[oc]

    xa = -np.abs(x_nm)
    return np.interp(xa, xb, xib), np.interp(xa, xc, dphic)


# ==============================================================================
# PART 2: EXACT ORIGIN- & GAUGE-CONSISTENT OPEN-SYSTEM WBL + PADE-ADM TD-NEGF
# ==============================================================================
def pade_fermi_poles(N_p=20):
    M = 2 * N_p
    j = np.arange(1, M, dtype=float)
    b = 1.0 / (2.0 * np.sqrt((2.0 * j - 1.0) * (2.0 * j + 1.0)))
    evals, evecs = np.linalg.eigh(np.diag(b, 1) + np.diag(b, -1))
    mask = evals > 0
    lams, v0 = evals[mask], evecs[0, mask]
    z_p, R_p = 1.0 / lams, (v0 ** 2) / (4.0 * lams ** 2)
    idx = np.argsort(z_p)
    return z_p[idx], R_p[idx]


def etd4rk_coeffs(z):
    z = np.asarray(z, dtype=np.float64)
    E, E2 = np.exp(z), np.exp(0.5 * z)
    z2 = 0.5 * z
    small2 = np.abs(z2) < 1e-4
    z2s = np.where(small2, 1.0, z2)
    phi1_2 = np.where(small2, 1.0 + 0.5*z2 + z2**2/6.0 + z2**3/24.0, (np.exp(z2s) - 1.0) / z2s)
    r = np.exp(1j * np.pi * (np.arange(1, 33) - 0.5) / 32.0)
    Z = z[:, None] + r[None, :]
    eZ = np.exp(Z)
    f1_c = np.real(np.mean((-4.0 - Z + eZ*(4.0 - 3.0*Z + Z**2)) / Z**3, axis=1))
    f2_c = np.real(np.mean((2.0 + Z + eZ*(-2.0 + Z)) / Z**3, axis=1))
    f3_c = np.real(np.mean((-4.0 - 3.0*Z - Z**2 + eZ*(4.0 - Z)) / Z**3, axis=1))
    big = np.abs(z) >= 0.5
    zb = np.where(big, z, -1.0); eb = np.exp(zb)
    f1 = np.where(big, (-4.0 - zb + eb*(4.0 - 3.0*zb + zb**2)) / zb**3, f1_c)
    f2 = np.where(big, (2.0 + zb + eb*(-2.0 + zb)) / zb**3, f2_c)
    f3 = np.where(big, (-4.0 - 3.0*zb - zb**2 + eb*(4.0 - zb)) / zb**3, f3_c)
    return E, E2, phi1_2, f1, f2, f3


def _gauge_test_worker(args):
    """Exact dense complex128 WBL + Pade-ADM for arbitrary gauge (phi, A_x) + T2 dephasing."""
    gname, dt, T2_fs, unshifted_bug = args
    Ns = 6
    N = 2 * Ns
    dx = 0.5 * A_LAT
    x_sl = (np.arange(Ns) - 0.5 * (Ns - 1)) * dx
    x_orb = np.repeat(x_sl, 2)
    halfL = 0.5 * (Ns - 1) * dx
    ky = 0.4
    gL = {0: 0.2, 1: 0.2, 2: 0.15, 3: 0.15}
    gR = {N-4: 0.15, N-3: 0.15, N-2: 0.2, N-1: 0.2}
    x_L_ref, x_R_ref = x_sl[0] - 0.5, x_sl[-1] + 0.5

    w0 = 1.5 / HBAR
    tau0 = 6.0 / (2.0 * np.sqrt(np.log(2.0)))
    E0, cep = 2.3, 0.35
    lam1, lam2 = 1.5, 2.5
    F_sp = lambda x: x + 1.5 * 0.5 * np.sqrt(np.pi) * lam1 * (erf((x + halfL)/lam1) + erf((x - halfL)/lam1))
    G_sp = lambda x: -0.8 * 0.5 * np.sqrt(np.pi) * lam2 * (erf((x + halfL)/lam2) + erf((x - halfL)/lam2))
    A_q = lambda t, ph: -(E0 / w0) * np.exp(-t**2 / (2.0 * tau0**2)) * np.sin(w0 * t + ph)
    E_q = lambda t, ph: E0 * np.exp(-t**2 / (2.0 * tau0**2)) * (np.cos(w0*t + ph) - (t/(w0*tau0**2))*np.sin(w0*t + ph))
    intE = lambda xa, xb, t: (F_sp(xb) - F_sp(xa)) * E_q(t, cep) + (G_sp(xb) - G_sp(xa)) * E_q(t, cep + 0.5*np.pi)
    intA = lambda xa, xb, t: (F_sp(xb) - F_sp(xa)) * A_q(t, cep) + (G_sp(xb) - G_sp(xa)) * A_q(t, cep + 0.5*np.pi)

    def chi_fn(x, t):
        return 1.7 * (0.4 * x + np.sin(0.55 * x + 0.3)) * np.exp(-((t + 1.0) / 3.5)**2) * np.cos(1.3 * t + 0.2)

    def dchi_dt(x, t):
        u = (t + 1.0) / 3.5; env = np.exp(-u**2)
        return 1.7 * (0.4 * x + np.sin(0.55 * x + 0.3)) * (
            (-2.0 * u / 3.5) * env * np.cos(1.3*t + 0.2) - 1.3 * env * np.sin(1.3*t + 0.2)
        )

    if gname == 'vel':
        phi_f = lambda x, t: np.zeros_like(x, dtype=float)
        iA_f = intA
    elif gname == 'len0':
        phi_f = lambda x, t: -intE(0.0, x, t)
        iA_f = lambda xa, xb, t: np.zeros_like(xa, dtype=float)
    elif gname == 'len370':
        phi_f = lambda x, t: -intE(370.0, x, t)
        iA_f = lambda xa, xb, t: np.zeros_like(xa, dtype=float)
    elif gname == 'mixed':
        phi_f = lambda x, t: -dchi_dt(x, t)
        iA_f = lambda xa, xb, t: intA(xa, xb, t) + (chi_fn(xb, t) - chi_fn(xa, t))

    phi_y = 0.5 * ky * LY_CELL
    H0 = np.zeros((N, N), dtype=np.complex128)
    for n in range(Ns):
        H0[2*n, 2*n+1] = TAU_HOP * np.exp(1j * phi_y)
        H0[2*n+1, 2*n] = TAU_HOP * np.exp(-1j * phi_y)
        if n + 1 < Ns:
            H0[2*n, 2*(n+1)+1] = H0[2*(n+1)+1, 2*n] = TAU_HOP
            H0[2*n+1, 2*(n+1)] = H0[2*(n+1), 2*n+1] = TAU_HOP

    g_tot = np.zeros(N); channels = []
    for j, v in gL.items(): g_tot[j] = v; channels.append((0, j, np.sqrt(v), x_L_ref))
    for j, v in gR.items(): g_tot[j] = v; channels.append((1, j, np.sqrt(v), x_R_ref))
    n_ch = len(channels)
    ch_sites = np.array([c[1] for c in channels], dtype=int)
    ch_w = np.array([c[2] for c in channels], dtype=float)
    ch_lead = np.array([c[0] for c in channels], dtype=int)
    ch_xref = np.array([c[3] for c in channels], dtype=float)

    N_pade = 18
    z_p, R_p = pade_fermi_poles(N_pade)
    beta = 1.0 / KB_T
    eps_p = 1j * z_p / beta
    H_eff0 = H0 - 0.5j * np.diag(g_tot)
    I_N = np.eye(N, dtype=np.complex128)
    rho = 0.5 * I_N.copy()
    chi = np.zeros((n_ch, N_pade, N), dtype=np.complex128)
    for p in range(N_pade):
        Gp = np.linalg.inv(eps_p[p] * I_N - H_eff0)
        rho += (R_p[p] / beta) * (Gp + Gp.conj().T)
        for c in range(n_ch):
            chi[c, p] = (-1.0j * R_p[p] / beta) * ch_w[c] * Gp[:, ch_sites[c]]
    rho = 0.5 * (rho + rho.conj().T)
    rho_eq = rho.copy()
    evals0, evecs0 = eigh(H0)
    V_cb = evecs0[:, evals0 > 0.0]
    idx_n = np.arange(Ns - 1)
    idx_N = np.arange(N)

    def get_I(rc, cc):
        jl, jr = 0.0, 0.0
        for c in range(n_ch):
            j, w = ch_sites[c], ch_w[c]
            Jc = ((w*w)*(np.real(rc[j, j]) - 0.5) + 2.0*w*np.sum(np.imag(cc[c, :, j]))) / HBAR
            if ch_lead[c] == 0: jl += Jc
            else: jr += Jc
        return -jl, -jr

    def rhs(rc, cc, t):
        V_orb = np.repeat(-phi_f(x_sl, t), 2)
        intA_b = iA_f(x_sl[:-1], x_sl[1:], t)
        ph = TAU_HOP * np.exp(1j * intA_b / HBAR)
        H_S = H0.copy()
        H_S[2*idx_n, 2*idx_n+3] = ph; H_S[2*idx_n+1, 2*idx_n+2] = ph
        H_S[2*idx_n+3, 2*idx_n] = np.conj(ph); H_S[2*idx_n+2, 2*idx_n+1] = np.conj(ph)
        H_S[idx_N, idx_N] += V_orb
        H_eff = H_S - 0.5j * np.diag(g_tot)

        if unshifted_bug:
            dch = np.zeros(n_ch)
        else:
            dch = np.array([-phi_f(np.array([x_orb[ch_sites[c]]]), t)[0] - float(intE(ch_xref[c], x_orb[ch_sites[c]], t))
                            for c in range(n_ch)])

        M_tot = n_ch * N_pade
        cmat = cc.reshape(M_tot, N).T
        shift = (eps_p[None, :] + dch[:, None]).reshape(M_tot)
        dc = ((H_eff @ cmat) - cmat * shift[None, :]).T.reshape(n_ch, N_pade, N)
        for c in range(n_ch):
            dc[c, :, ch_sites[c]] -= (1.0j * R_p / beta) * ch_w[c]
        dc *= (-1.0j / HBAR)

        Hrho = H_eff @ rc
        comm = Hrho - Hrho.conj().T
        comm[idx_N, idx_N] += 0.5j * g_tot
        csum = np.sum(cc, axis=1)
        for c in range(n_ch):
            j, w = ch_sites[c], ch_w[c]
            comm[j, :] += w * np.conj(csum[c])
            comm[:, j] -= w * csum[c]
        dr = (-1.0j / HBAR) * comm

        if T2_fs is not None:
            u = np.repeat(np.exp(-1j * np.concatenate(([0.0], np.cumsum(intA_b))) / HBAR), 2)
            rL = (np.conj(u)[:, None] * rc * u[None, :]) - rho_eq
            rE = evecs0.conj().T @ rL @ evecs0
            np.fill_diagonal(rE, 0.0)
            dL = evecs0 @ rE @ evecs0.conj().T
            dr -= (1.0 / T2_fs) * (u[:, None] * dL * np.conj(u)[None, :])
        il, ir = get_I(rc, cc)
        return dr, dc, il, ir

    Nt = int(round(26.0 / dt)) + 1
    tg = np.linspace(-18.0, 8.0, Nt)
    IL, IR, QL, QR, Ncb, Ntot = np.zeros(Nt), np.zeros(Nt), np.zeros(Nt), np.zeros(Nt), np.zeros(Nt), np.zeros(Nt)
    qL, qR = 0.0, 0.0
    for k in range(Nt):
        t = tg[k]
        IL[k], IR[k] = get_I(rho, chi)
        QL[k], QR[k] = qL, qR
        Ntot[k] = float(np.real(np.trace(rho)))
        intA_b = iA_f(x_sl[:-1], x_sl[1:], t)
        u = np.repeat(np.exp(-1j * np.concatenate(([0.0], np.cumsum(intA_b))) / HBAR), 2)
        rL = np.conj(u)[:, None] * rho * u[None, :]
        Ncb[k] = float(np.real(np.sum(np.conj(V_cb) * (rL @ V_cb))))
        if k < Nt - 1:
            k1 = rhs(rho, chi, t)
            k2 = rhs(rho + 0.5*dt*k1[0], chi + 0.5*dt*k1[1], t + 0.5*dt)
            k3 = rhs(rho + 0.5*dt*k2[0], chi + 0.5*dt*k2[1], t + 0.5*dt)
            k4 = rhs(rho + dt*k3[0], chi + dt*k3[1], t + dt)
            rho = rho + (dt/6.0)*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0])
            chi = chi + (dt/6.0)*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1])
            qL += (dt/6.0)*(k1[2] + 2*k2[2] + 2*k3[2] + k4[2])
            qR += (dt/6.0)*(k1[3] + 2*k2[3] + 2*k3[3] + k4[3])
    return {'gname': gname, 'dt': dt, 'bug': unshifted_bug, 'IL': IL, 'IR': IR, 'QL': QL, 'QR': QR, 'Ncb': Ncb, 'Ntot': Ntot}


# ==============================================================================
# PART 3: CONTIGUOUS CSR ETD4RK OPEN-SYSTEM GRAPHENE SOLVER (PER-ky CACHED EQ)
# ==============================================================================
def eval_local_cb_from_rho(rho_full, intA_bond_t, Q_pol):
    rAA = rho_full[0::2, 0::2].astype(np.complex128)
    rAB = rho_full[0::2, 1::2].astype(np.complex128)
    rBB = rho_full[1::2, 1::2].astype(np.complex128)
    cumA = np.concatenate(([0.0], np.cumsum(intA_bond_t)))
    u = np.exp(-1j * cumA / HBAR)
    uc = np.conj(u)
    L_AA = uc[:, None] * rAA * u[None, :]
    L_AB = uc[:, None] * rAB * u[None, :]
    L_BA = L_AB.conj().T
    L_BB = uc[:, None] * rBB * u[None, :]
    Qh = Q_pol.conj().T
    M = 0.5 * (L_AA + Q_pol @ L_BA + L_AB @ Qh + Q_pol @ L_BB @ Qh)
    nA = 0.5 * np.real(np.diag(M))
    nB = 0.5 * np.real(np.sum(np.conj(Q_pol) * (M @ Q_pol), axis=0))
    return nA + nB


def build_eq_and_csr(Ns, ky, gL, gR, mu_F=0.0, N_pade=20, need_svd=True):
    N = 2 * Ns
    g_tot = np.zeros(N); channels = []
    for j, val in gL.items(): g_tot[j] += val; channels.append((0, j, np.sqrt(val)))
    for j, val in gR.items(): g_tot[j] += val; channels.append((1, j, np.sqrt(val)))
    n_ch = len(channels)
    ch_sites = np.array([c[1] for c in channels], dtype=int)
    ch_w = np.array([c[2] for c in channels], dtype=float)
    ch_lead = np.array([c[0] for c in channels], dtype=int)

    z_p, R_p = pade_fermi_poles(N_pade)
    beta = 1.0 / KB_T
    eps_p = mu_F + 1j * z_p / beta
    phi_y = 0.5 * ky * LY_CELL
    t_ab = TAU_HOP * np.exp(1j * phi_y); t_ba = TAU_HOP * np.exp(-1j * phi_y)
    ab_base = np.zeros((7, N), dtype=np.complex128)
    ab_base[2, 1::2] = -t_ab; ab_base[2, 2::2] = -TAU_HOP
    ab_base[4, 0::2] = -t_ba; ab_base[4, 1:-1:2] = -TAU_HOP
    ab_base[0, 3::2] = -TAU_HOP; ab_base[6, 0:-3:2] = -TAU_HOP
    I_N = np.eye(N, dtype=np.complex128)
    rho_eq = 0.5 * I_N.copy()
    chi_eq = np.zeros((N, n_ch * N_pade), dtype=np.complex128)
    for p in range(N_pade):
        ab = ab_base.copy(); ab[3, :] = eps_p[p] + 0.5j * g_tot
        Gp = solve_banded((3, 3), ab, I_N, overwrite_ab=True, overwrite_b=False, check_finite=False)
        rho_eq += (R_p[p] / beta) * (Gp + Gp.conj().T)
        for c in range(n_ch):
            chi_eq[:, c * N_pade + p] = (-1.0j * R_p[p] / beta) * ch_w[c] * Gp[:, ch_sites[c]]
    rho_eq = 0.5 * (rho_eq + rho_eq.conj().T)

    Q_pol = U_svd = Vh_svd = n_cb_eq = None
    if need_svd:
        H_AB0 = np.zeros((Ns, Ns), dtype=np.complex128)
        idx = np.arange(Ns); H_AB0[idx, idx] = t_ab
        H_AB0[idx[:-1], idx[1:]] = TAU_HOP; H_AB0[idx[1:], idx[:-1]] = TAU_HOP
        U_svd, _, Vh_svd = np.linalg.svd(H_AB0)
        Q_pol = U_svd @ Vh_svd
        n_cb_eq = eval_local_cb_from_rho(rho_eq, np.zeros(Ns - 1), Q_pol)

    return {
        'Ns': Ns, 'N': N, 'ky': ky, 'g_tot': g_tot, 'ch_sites': ch_sites,
        'ch_w': ch_w, 'ch_lead': ch_lead, 'rho_eq': rho_eq, 'chi_eq': chi_eq,
        'z_p': z_p, 'R_p': R_p, 'beta': beta, 'mu_F': mu_F, 'N_pade': N_pade,
        'Q_pol': Q_pol, 'U_svd': U_svd, 'Vh_svd': Vh_svd, 'n_cb_eq': n_cb_eq,
    }


def run_csr_etd4rk(eq, x_slices, A_bond_t, delta_ch_t, t_grid,
                   T2_fs=None, cb_times=None, use_c64=True, strang_every=4, track_obs=True):
    """100% C-contiguous low-storage CSR ETD4RK propagator for velocity-gauge WBL + Pade-ADM."""
    Ns, N = eq['Ns'], eq['N']
    ch_sites, ch_w, ch_lead = eq['ch_sites'], eq['ch_w'], eq['ch_lead']
    n_ch, N_pade = len(ch_sites), eq['N_pade']
    M = n_ch * N_pade
    z_p, R_p, beta, mu_F = eq['z_p'], eq['R_p'], eq['beta'], eq['mu_F']
    g_tot = eq['g_tot']

    cdtype = np.complex64 if use_c64 else np.complex128
    rdtype = np.float32 if use_c64 else np.float64

    phi_y = 0.5 * eq['ky'] * LY_CELL
    t_ab = cdtype(TAU_HOP * np.exp(1j * phi_y))
    t_ba = cdtype(TAU_HOP * np.exp(-1j * phi_y))
    rows, cols, vals = [], [], []
    for n in range(Ns):
        a, b = 2 * n, 2 * n + 1
        rows += [a, a, b, b]; cols += [a, b, a, b]
        vals += [-0.5j * g_tot[a], t_ab, t_ba, -0.5j * g_tot[b]]
        if n + 1 < Ns:
            a1, b1 = 2 * (n + 1), 2 * (n + 1) + 1
            rows += [a, b1, b, a1]; cols += [b1, a, a1, b]
            vals += [TAU_HOP, TAU_HOP, TAU_HOP, TAU_HOP]
    H_csr = sp.csr_matrix((np.array(vals, dtype=cdtype), (rows, cols)), shape=(N, N))
    rc_to_idx = {(r, int(H_csr.indices[p])): p for r in range(N) for p in range(H_csr.indptr[r], H_csr.indptr[r+1])}
    idx_ph1 = np.array([rc_to_idx[(2*n, 2*(n+1)+1)] for n in range(Ns-1)], dtype=np.intp)
    idx_ph2 = np.array([rc_to_idx[(2*n+1, 2*(n+1))] for n in range(Ns-1)], dtype=np.intp)
    idx_phc1 = np.array([rc_to_idx[(2*(n+1)+1, 2*n)] for n in range(Ns-1)], dtype=np.intp)
    idx_phc2 = np.array([rc_to_idx[(2*(n+1), 2*n+1)] for n in range(Ns-1)], dtype=np.intp)
    H_indptr, H_indices, H_data = H_csr.indptr, H_csr.indices, H_csr.data

    rho = np.array(eq['rho_eq'], dtype=cdtype, order='C', copy=True)
    chi = np.array(eq['chi_eq'], dtype=cdtype, order='C', copy=True)
    sr = np.empty_like(rho); sc = np.empty_like(chi)
    kr = np.empty_like(rho); kc = np.empty_like(chi)
    k1c = np.empty_like(chi); ac_c = np.empty_like(chi)
    ar = np.empty_like(rho); ac = np.empty_like(chi)
    tmp_r = np.empty_like(rho); tmp_c = np.empty_like(chi)
    Wr = np.empty_like(rho); Wc = np.empty_like(chi)
    n_eq_sl = (np.real(np.diag(eq['rho_eq']))[0::2] + np.real(np.diag(eq['rho_eq']))[1::2]).copy()

    dt = float(t_grid[1] - t_grid[0])
    E_p, E2_p, p12_p, f1_p, f2_p, f3_p = etd4rk_coeffs(-(z_p / (HBAR * beta)) * dt)
    E_c = np.tile(E_p, n_ch)[None, :].astype(rdtype)
    E2_c = np.tile(E2_p, n_ch)[None, :].astype(rdtype)
    p12_c = (0.5 * dt * np.tile(p12_p, n_ch))[None, :].astype(rdtype)
    f1_c = (dt * np.tile(f1_p, n_ch))[None, :].astype(rdtype)
    f2_c = (2.0 * dt * np.tile(f2_p, n_ch))[None, :].astype(rdtype)
    f3_c = (dt * np.tile(f3_p, n_ch))[None, :].astype(rdtype)

    col_ch = np.repeat(np.arange(n_ch), N_pade)
    src_p = (-1.0j * R_p / beta).astype(cdtype)
    src_ch = (ch_w[:, None] * src_p[None, :]).astype(cdtype)
    ch_w_r = ch_w.astype(rdtype)
    ch_w2 = (ch_w * ch_w).astype(np.float64)
    ch_idx = np.arange(n_ch)
    m_leadL = (ch_lead == 0)
    m_leadR = ~m_leadL
    ph_all = (TAU_HOP * np.exp(1j * A_bond_t / HBAR)).astype(cdtype)
    phc_all = np.conj(ph_all)
    dc_col_all = (mu_F + delta_ch_t)[col_ch, :].astype(rdtype)
    g_diag_src = (0.5j * g_tot).astype(cdtype)
    inv_ih = cdtype(-1.0j / HBAR)
    inv_hbar = 1.0 / HBAR
    h2, h1, srk, two_r = rdtype(0.5 * dt), rdtype(dt), rdtype(dt / 6.0), rdtype(2.0)
    idx_N = np.arange(N)

    use_strang = (T2_fs is not None) and (strang_every > 0)
    use_cont_t2 = (T2_fs is not None) and (strang_every == 0)
    if T2_fs is not None:
        U_s = eq['U_svd'].astype(cdtype); Uh_s = eq['U_svd'].conj().T.astype(cdtype)
        Vh_s = eq['Vh_svd'].astype(cdtype); V_s = eq['Vh_svd'].conj().T.astype(cdtype)
        rAA_eq_s = eq['rho_eq'][0::2, 0::2].astype(cdtype)
        rAB_eq_s = eq['rho_eq'][0::2, 1::2].astype(cdtype)
        rBB_eq_s = eq['rho_eq'][1::2, 1::2].astype(cdtype)
        invT2 = rdtype(1.0 / T2_fs)

    def apply_t2_projector(rho_in, tidx, factor):
        u = np.exp(-1j * np.concatenate(([0.0], np.cumsum(A_bond_t[:, tidx]))) / HBAR).astype(cdtype)
        uc = np.conj(u)
        L_AA = uc[:, None] * rho_in[0::2, 0::2] * u[None, :] - rAA_eq_s
        L_AB = uc[:, None] * rho_in[0::2, 1::2] * u[None, :] - rAB_eq_s
        L_BB = uc[:, None] * rho_in[1::2, 1::2] * u[None, :] - rBB_eq_s
        tA_d = np.real(np.sum(np.conj(U_s) * (L_AA @ U_s), axis=0))
        tD_d = np.real(np.sum(np.conj(V_s) * (L_BB @ V_s), axis=0))
        tB_d = np.sum(np.conj(U_s) * (L_AB @ V_s), axis=0)
        dp_avg = rdtype(0.5) * (tA_d + tD_d)
        D_AA = (U_s * dp_avg[None, :]) @ Uh_s
        D_BB = (V_s * dp_avg[None, :]) @ Vh_s
        D_AB = (U_s * tB_d[None, :]) @ Vh_s
        dAA = factor * (u[:, None] * (L_AA - D_AA) * uc[None, :])
        dAB = factor * (u[:, None] * (L_AB - D_AB) * uc[None, :])
        dBB = factor * (u[:, None] * (L_BB - D_BB) * uc[None, :])
        return dAA, dAB, dBB

    def rhs(r_in, c_in, tidx, out_r, out_c):
        p = ph_all[:, tidx]; pc = phc_all[:, tidx]
        H_data[idx_ph1] = p; H_data[idx_ph2] = p
        H_data[idx_phc1] = pc; H_data[idx_phc2] = pc
        Wr.fill(0); Wc.fill(0)
        _sparsetools.csr_matvecs(N, N, N, H_indptr, H_indices, H_data, r_in, Wr)
        _sparsetools.csr_matvecs(N, N, M, H_indptr, H_indices, H_data, c_in, Wc)
        np.conj(Wr.T, out=tmp_r)
        np.subtract(Wr, tmp_r, out=out_r)
        out_r[idx_N, idx_N] += g_diag_src
        np.multiply(c_in, dc_col_all[:, tidx][None, :], out=out_c)
        np.subtract(Wc, out_c, out=out_c)
        sc_all = c_in.reshape(N, n_ch, N_pade).sum(axis=2)
        out_c_v = out_c.reshape(N, n_ch, N_pade)
        out_c_v[ch_sites, ch_idx, :] += src_ch
        w_sc = sc_all * ch_w_r[None, :]
        out_r[ch_sites, :] += np.conj(w_sc.T)
        out_r[:, ch_sites] -= w_sc
        out_r *= inv_ih
        out_c *= inv_ih
        if use_cont_t2:
            dAA, dAB, dBB = apply_t2_projector(r_in, tidx, invT2)
            out_r[0::2, 0::2] -= dAA; out_r[0::2, 1::2] -= dAB
            out_r[1::2, 0::2] -= dAB.conj().T; out_r[1::2, 1::2] -= dBB
        Jc = (ch_w2 * (r_in[ch_sites, ch_sites].real - 0.5) + 2.0 * ch_w * sc_all[ch_sites, ch_idx].imag) * inv_hbar
        return -float(Jc[m_leadL].sum()), -float(Jc[m_leadR].sum())

    Nt = len(t_grid)
    IL, QL = np.zeros(Nt), np.zeros(Nt)
    P_int12, P_int20, Q_pile15 = np.zeros(Nt), np.zeros(Nt), np.zeros(Nt)
    m_int15 = (x_slices >= -500.0) & (x_slices <= -485.0)
    m_dip12 = (x_slices >= x_slices[0]) & (x_slices <= -488.0)
    m_dip20 = (x_slices >= x_slices[0]) & (x_slices <= -480.0)
    x_rel12 = x_slices[m_dip12] - (-500.0)
    x_rel20 = x_slices[m_dip20] - (-500.0)
    snaps = {int(np.argmin(np.abs(t_grid - ts))): ts for ts in (cb_times or [])}
    cb_snaps = {}

    qL, qR = 0.0, 0.0
    if use_strang:
        decay_strang = rdtype(1.0 - np.exp(-strang_every * dt / T2_fs))

    for k in range(Nt):
        QL[k] = qL
        if track_obs:
            diag_r = np.real(np.diag(rho)).astype(float)
            dn = (diag_r[0::2] + diag_r[1::2]) - n_eq_sl
            Q_pile15[k] = -float(np.sum(dn[m_int15]))
            P_int12[k] = -float(np.sum(x_rel12 * dn[m_dip12]))
            P_int20[k] = -float(np.sum(x_rel20 * dn[m_dip20]))
        if k in snaps:
            cb_snaps[snaps[k]] = eval_local_cb_from_rho(rho, A_bond_t[:, 2 * k], eq['Q_pol']) - eq['n_cb_eq']

        if k < Nt - 1:
            t0i, tmi, t1i = 2 * k, 2 * k + 1, 2 * k + 2
            il1, ir1 = rhs(rho, chi, t0i, kr, k1c)
            IL[k] = il1
            np.copyto(ar, kr)
            np.multiply(f1_c, k1c, out=ac)
            np.multiply(h2, kr, out=sr); sr += rho
            np.multiply(E2_c, chi, out=ac_c); np.multiply(p12_c, k1c, out=tmp_c); ac_c += tmp_c
            np.copyto(sc, ac_c)

            il2, ir2 = rhs(sr, sc, tmi, kr, kc)
            np.multiply(two_r, kr, out=tmp_r); ar += tmp_r
            np.multiply(f2_c, kc, out=tmp_c); ac += tmp_c
            np.multiply(h2, kr, out=sr); sr += rho
            np.multiply(E2_c, chi, out=sc); np.multiply(p12_c, kc, out=tmp_c); sc += tmp_c

            il3, ir3 = rhs(sr, sc, tmi, kr, kc)
            np.multiply(two_r, kr, out=tmp_r); ar += tmp_r
            np.multiply(f2_c, kc, out=tmp_c); ac += tmp_c
            np.multiply(h1, kr, out=sr); sr += rho
            np.multiply(E2_c, ac_c, out=sc)
            np.multiply(two_r, kc, out=tmp_c); tmp_c -= k1c; tmp_c *= p12_c; sc += tmp_c

            il4, ir4 = rhs(sr, sc, t1i, kr, kc)
            ar += kr; np.multiply(srk, ar, out=tmp_r); rho += tmp_r
            np.multiply(f3_c, kc, out=tmp_c); ac += tmp_c
            chi *= E_c; chi += ac
            qL += (dt / 6.0) * (il1 + 2.0 * (il2 + il3) + il4)
            qR += (dt / 6.0) * (ir1 + 2.0 * (ir2 + ir3) + ir4)

            if use_strang and (((k + 1) % strang_every == 0) or (k == Nt - 2)):
                rem = (k + 1) % strang_every
                fac = decay_strang if rem == 0 else rdtype(1.0 - np.exp(-rem * dt / T2_fs))
                dAA, dAB, dBB = apply_t2_projector(rho, t1i, fac)
                rho[0::2, 0::2] -= dAA; rho[0::2, 1::2] -= dAB
                rho[1::2, 0::2] -= dAB.conj().T; rho[1::2, 1::2] -= dBB
        else:
            sc_end = chi.reshape(N, n_ch, N_pade).sum(axis=2)
            Jc = (ch_w2 * (rho[ch_sites, ch_sites].real - 0.5) + 2.0 * ch_w * sc_end[ch_sites, ch_idx].imag) * inv_hbar
            IL[k] = -float(Jc[m_leadL].sum())

    diag_end = np.real(np.diag(rho)).astype(float)
    dN_end = float(np.sum((diag_end[0::2] + diag_end[1::2]) - n_eq_sl))
    cons = abs(-dN_end + qL + qR)
    return {'t': t_grid, 'x_slices': x_slices, 'IL': IL, 'QL': QL,
            'P_int12': P_int12, 'P_int20': P_int20, 'Q_pile15': Q_pile15,
            'cb_snaps': cb_snaps, 'cons': cons}

def make_field_drive(mode, cep, E0, x_sl, gL, t_full, mpack):
    Ns = len(x_sl)
    dx = x_sl[1] - x_sl[0]
    x_mids = 0.5 * (x_sl[:-1] + x_sl[1:])
    w0 = 1.5 / HBAR
    tau0 = 6.0 / (2.0 * np.sqrt(np.log(2.0)))
    if mode == 'uniform':
        A_t = -(E0 / w0) * np.exp(-t_full**2 / (2.0 * tau0**2)) * np.sin(w0 * t_full + cep)
        E_t = E0 * np.exp(-t_full**2 / (2.0 * tau0**2)) * (
            np.cos(w0 * t_full + cep) - (t_full / (w0 * tau0**2)) * np.sin(w0 * t_full + cep)
        )
        A_bond = np.outer(np.full(Ns - 1, dx), A_t)
        E_bond = np.outer(np.full(Ns - 1, dx), E_t)
    elif mode == 'maxwell_fdfd':
        A_an, E_an = synth_maxwell(x_mids, t_full, mpack)
        A_bond = np.real(E0 * A_an * np.exp(-1j * cep)) * dx
        E_bond = np.real(E0 * E_an * np.exp(-1j * cep)) * dx
    elif mode == 'maxwell_rounded':
        x_eff = np.where((x_mids > -500.0) & (x_mids < -498.5), -498.5, x_mids)
        A_an, E_an = synth_maxwell(x_eff, t_full, mpack)
        A_bond = np.real(E0 * A_an * np.exp(-1j * cep)) * dx
        E_bond = np.real(E0 * E_an * np.exp(-1j * cep)) * dx
    elif mode == 'fig_s4':
        xi_m, dphi_m = eval_fig_s4_digitized(np.maximum(x_mids, -499.0))
        eta_m = xi_m / (2.0 / 3.6)
        env = np.exp(-t_full**2 / (2.0 * tau0**2))
        ph = w0 * t_full[None, :] + cep + dphi_m[:, None]
        A_bond = -(E0 / w0) * (eta_m * dx)[:, None] * env[None, :] * np.sin(ph)
        E_bond = E0 * (eta_m * dx)[:, None] * env[None, :] * (np.cos(ph) - (t_full[None, :] / (w0 * tau0**2)) * np.sin(ph))

    cumE = np.vstack([np.zeros((1, len(t_full))), np.cumsum(E_bond, axis=0)])
    n_ch = len(gL) + 2
    delta_ch = np.zeros((n_ch, len(t_full)))
    for c_idx, j_orb in enumerate(gL.keys()):
        delta_ch[c_idx] = -cumE[j_orb // 2]
    return A_bond, delta_ch


def _audit_worker(args):
    T2_fs, use_c64, strang_every, mpack = args
    dx_a = 0.5 * A_LAT; Ns_a = int(round(10.0 / dx_a)) + 1
    x_a = -500.0 + np.arange(Ns_a) * dx_a
    gL_a = {0: 0.1, 1: 0.1}; gR_a = {2*Ns_a - 2: 6.0, 2*Ns_a - 1: 6.0}
    eq_a = build_eq_and_csr(Ns_a, 1.8, gL_a, gR_a, mu_F=0.0, N_pade=20, need_svd=(T2_fs is not None))
    t_ga = np.linspace(-12.5, 16.0, int(round(28.5 / 0.072)) + 1)
    t_fa = np.linspace(-12.5, 16.0, 2 * len(t_ga) - 1)
    Ab_a, dc_a = make_field_drive('maxwell_fdfd', 0.0, 2.3, x_a, gL_a, t_fa, mpack)
    r = run_csr_etd4rk(eq_a, x_a, Ab_a, dc_a, t_ga, T2_fs, None, use_c64, strang_every)
    return float(r['QL'][-1]), float(r['cons'])


def _ky_group_worker(args):
    """Run multiple (mode, cep, E0, T2, cb_times) trajectories sharing ONE eq + SVD per ky."""
    (ky, L_win, L_c, n_csl, gamma_L, mu_F, t0, t_end, dt, need_svd, specs, mpack) = args
    dx = 0.5 * A_LAT
    Ns_c = int(round(L_c / dx)) if L_c > 0 else 0
    Ns_g = int(round(L_win / dx)) + 1
    Ns = Ns_c + Ns_g
    x_sl = -500.0 + (np.arange(Ns) - Ns_c) * dx
    Nt = int(round((t_end - t0) / dt)) + 1
    t_grid = np.linspace(t0, t_end, Nt)
    t_full = np.linspace(t0, t_end, 2 * Nt - 1)

    gL = {}
    if Ns_c == 0:
        gL[0] = gamma_L; gL[1] = gamma_L
    else:
        for s in np.unique(np.round(np.linspace(0, Ns_c, n_csl)).astype(int)):
            gL[2 * int(s)] = gamma_L; gL[2 * int(s) + 1] = gamma_L
    gR = {2 * Ns - 2: 6.0, 2 * Ns - 1: 6.0}

    eq = build_eq_and_csr(Ns, ky, gL, gR, mu_F=mu_F, N_pade=14, need_svd=need_svd)

    x_mids = 0.5 * (x_sl[:-1] + x_sl[1:])
    needed_modes = set(sp_item[0] for sp_item in specs)
    cache = {}
    if 'maxwell_fdfd' in needed_modes:
        cache['maxwell_fdfd'] = synth_maxwell(x_mids, t_full, mpack)
    if 'maxwell_rounded' in needed_modes:
        x_eff = np.where((x_mids > -500.0) & (x_mids < -498.5), -498.5, x_mids)
        cache['maxwell_rounded'] = synth_maxwell(x_eff, t_full, mpack)

    results = []
    for (mode, cep, E0, T2_fs, cb_times) in specs:
        if mode in cache:
            A_an, E_an = cache[mode]
            A_bond = np.real(E0 * A_an * np.exp(-1j * cep)) * dx
            E_bond = np.real(E0 * E_an * np.exp(-1j * cep)) * dx
            cumE = np.vstack([np.zeros((1, len(t_full))), np.cumsum(E_bond, axis=0)])
            delta_ch = np.zeros((len(gL) + 2, len(t_full)))
            for c_idx, j_orb in enumerate(gL.keys()):
                delta_ch[c_idx] = -cumE[j_orb // 2]
        else:
            A_bond, delta_ch = make_field_drive(mode, cep, E0, x_sl, gL, t_full, mpack)
        r = run_csr_etd4rk(eq, x_sl, A_bond, delta_ch, t_grid,
                           T2_fs=T2_fs, cb_times=cb_times, use_c64=True, strang_every=4, track_obs=need_svd)
        results.append(r)
    return results


def make_ky_quad(n1=9, n2=6, n3=3):
    ky_max = np.pi / LY_CELL
    kys, wts = [], []
    for a, b, n in [(0.0, 2.2, n1), (2.2, 5.2, n2), (5.2, ky_max, n3)]:
        gx, gw = np.polynomial.legendre.leggauss(n)
        kys.append(0.5 * (b - a) * gx + 0.5 * (a + b))
        wts.append(0.5 * (b - a) * gw)
    kys, wts = np.concatenate(kys), np.concatenate(wts)
    return kys, (2.0 / np.pi) * wts


# ==============================================================================
# PART 4: EXACT 2D BULK MONOLAYER GRAPHENE BLOCH SOLVER (1 um INTERIOR & LFA)
# ==============================================================================
def _bulk_station(args):
    x_pos, mode, cep, E0, mpack = args
    t_grid = np.linspace(-15.0, 23.0, 761)
    t_full = np.linspace(-15.0, 23.0, 1521)
    w0 = 1.5 / HBAR; tau0 = 6.0 / (2.0 * np.sqrt(np.log(2.0)))
    if mode == 'uniform':
        A_t = -(E0 / w0) * np.exp(-t_full**2 / (2.0 * tau0**2)) * np.sin(w0 * t_full + cep)
    else:
        A_an, _ = synth_maxwell(np.array([x_pos]), t_full, mpack)
        A_t = np.real(E0 * A_an[0] * np.exp(-1j * cep))

    nkx, nky = 140, 56
    kx_v = np.linspace(-2.0 * np.pi / A_LAT, 2.0 * np.pi / A_LAT, nkx, endpoint=False)
    g1x, g1w = np.polynomial.legendre.leggauss(nky // 2)
    g2x, g2w = np.polynomial.legendre.leggauss(nky - nky // 2)
    ks = 0.45 * (np.pi / LY_CELL)
    ky_v = np.concatenate((0.5*ks*(g1x + 1.0), ks + 0.5*(np.pi/LY_CELL - ks)*(g2x + 1.0)))
    ky_w = np.concatenate((0.5*ks*g1w, 0.5*(np.pi/LY_CELL - ks)*g2w))
    dkx = (4.0 * np.pi / A_LAT) / nkx
    w2d = np.broadcast_to(2.0 * (dkx / (2.0*np.pi)) * (2.0 * ky_w[None, :] / (2.0*np.pi)), (nkx, nky))

    KX = kx_v[:, None]; phiy = 0.5 * ky_v[None, :] * LY_CELL
    cp, sp_y = np.cos(phiy), np.sin(phiy)
    hx0 = TAU_HOP * (cp + 2.0 * np.cos(0.5 * KX * A_LAT))
    hy0 = np.broadcast_to(-TAU_HOP * sp_y, (nkx, nky)).copy()
    E0k = np.maximum(np.hypot(hx0, hy0), 1e-12)
    fp = 1.0 / (1.0 + np.exp(np.clip(E0k / KB_T, -500, 500)))
    fm = 1.0 / (1.0 + np.exp(np.clip(-E0k / KB_T, -500, 500)))
    S0 = fp - fm
    Sx, Sy, Sz = S0 * (hx0 / E0k), S0 * (hy0 / E0k), np.zeros_like(hx0)
    fac = 2.0 / HBAR

    def rhs_b(sx, sy, sz, tidx):
        hx = TAU_HOP * (cp + 2.0 * np.cos(0.5 * (KX + A_t[tidx] / HBAR) * A_LAT))
        return fac * hy0 * sz, -fac * hx * sz, fac * (hx * sy - hy0 * sx)

    Nt = len(t_grid)
    Jx, ncb = np.zeros(Nt), np.zeros(Nt)
    dt = t_grid[1] - t_grid[0]
    for k in range(Nt):
        kxk = KX + A_t[2*k] / HBAR
        hx = TAU_HOP * (cp + 2.0 * np.cos(0.5 * kxk * A_LAT))
        vx = (-TAU_HOP * A_LAT / HBAR) * np.sin(0.5 * kxk * A_LAT)
        Jx[k] = -float(np.sum(w2d * vx * Sx))
        Ek = np.maximum(np.hypot(hx, hy0), 1e-12)
        ncb[k] = 0.5 * float(np.sum(w2d * ((Sx*hx + Sy*hy0)/Ek - S0)))
        if k < Nt - 1:
            k1 = rhs_b(Sx, Sy, Sz, 2*k)
            k2 = rhs_b(Sx + 0.5*dt*k1[0], Sy + 0.5*dt*k1[1], Sz + 0.5*dt*k1[2], 2*k+1)
            k3 = rhs_b(Sx + 0.5*dt*k2[0], Sy + 0.5*dt*k2[1], Sz + 0.5*dt*k2[2], 2*k+1)
            k4 = rhs_b(Sx + dt*k3[0], Sy + dt*k3[1], Sz + dt*k3[2], 2*k+2)
            Sx += (dt/6.0)*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0])
            Sy += (dt/6.0)*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1])
            Sz += (dt/6.0)*(k1[2] + 2*k2[2] + 2*k3[2] + k4[2])

    m_avg = (t_grid >= 15.0) & (t_grid <= 23.0)
    return {'x': x_pos, 'n_cb_res': float(np.mean(ncb[m_avg])), 'Jx_ball': float(np.mean(Jx[m_avg]))}


# ==============================================================================
# MAIN VERIFICATION PIPELINE
# ==============================================================================
def main():
    t_all = time.time()
    print(f"PC-004718 Standalone Verification (workers={N_WORKERS}, numpy={np.__version__})")
    print("=" * 88)

    with ProcessPoolExecutor(max_workers=N_WORKERS) as pool:
        # ------------------------------------------------------------------
        # 1. 2D TM MAXWELL FDFD NEAR-FIELD COMPUTATION & FIG. S4 VALIDATION
        # ------------------------------------------------------------------
        t0 = time.time()
        mpack = compute_maxwell_transfer(pool)
        x_nm, w_dense, dw, T_dense, A_spec, E_spec, xi_sic = mpack
        t_m = np.linspace(-25.0, 25.0, 2001)
        A_an_all, E_an_all = synth_maxwell(x_nm, t_m, mpack)
        dt_m = t_m[1] - t_m[0]
        dA_dt = (-A_an_all[:, 4:] + 8.0*A_an_all[:, 3:-1] - 8.0*A_an_all[:, 1:-3] + A_an_all[:, :-4]) / (12.0 * dt_m)
        maxwell_err = float(np.max(np.abs(-dA_dt - E_an_all[:, 2:-2])))
        tail_err = float(max(np.max(np.abs(A_an_all[:, 0])), np.max(np.abs(A_an_all[:, -1]))))
        assert maxwell_err < 1e-5 and tail_err < 5e-5, f"Maxwell check failed: {maxwell_err}, {tail_err}"

        iw0 = int(np.argmin(np.abs(w_dense * HBAR - 1.5)))
        xi_td = np.max(np.abs(E_an_all), axis=1) * xi_sic
        env2 = np.abs(E_an_all)**2
        t_bar = (env2 @ t_m) / np.sum(env2, axis=1)
        dphi_car = np.angle(np.conj(T_dense[iw0]))
        dphi_true = np.array([
            -np.angle(np.interp(t_bar[i], t_m, E_an_all[i].real) + 1j * np.interp(t_bar[i], t_m, E_an_all[i].imag))
            for i in range(len(x_nm))
        ])
        print(f"\n[1] 2D TM MAXWELL FDFD (Au 30nm / Ti 5nm / 1um Graphene / 4H-SiC) [{time.time()-t0:.1f}s]")
        print(f"    Bare-SiC analytic xi_SiC = {xi_sic:.4f}; max|-dA/dt - E| = {maxwell_err:.2e}; tail = {tail_err:.2e}")
        print("    d_edge(nm) | xi_TD  | eta=xi/xi_SiC | t_bar(fs) | -argT(w0)/pi | dphi_CEP_true/pi | Fig.S4 xi / dphi/pi")
        for d in [-20, -5, -1.5, -0.5, 0.5, 1.5, 2.5, 4.5, 9.5, 19.5, 30, 50, 100, 200, 500]:
            idx = int(np.argmin(np.abs(x_nm - (-500.0 + d))))
            s4_str = "   (under metal)"
            if d >= 1.0:
                xi_s4, dp_s4 = eval_fig_s4_digitized(np.array([x_nm[idx]]))
                s4_str = f"  {xi_s4[0]:.4f} / {dp_s4[0]/np.pi:+.4f}"
            print(f"    {d:+7.1f}    | {xi_td[idx]:.4f} |    {xi_td[idx]/xi_sic:6.4f}     |  {t_bar[idx]:+7.4f}  |   {dphi_car[idx]/np.pi:+8.4f}   |     {dphi_true[idx]/np.pi:+8.4f}     |{s4_str}")
        i_cen = int(np.argmin(np.abs(x_nm)))
        assert abs(xi_td[i_cen] - xi_sic) / xi_sic < 0.02
        for d_chk in [10.0, 20.0, 30.0, 50.0, 100.0, 200.0]:
            idx = int(np.argmin(np.abs(x_nm - (-500.0 + d_chk))))
            xi_s4, dp_s4 = eval_fig_s4_digitized(np.array([x_nm[idx]]))
            assert abs(xi_td[idx] - xi_s4[0]) / xi_s4[0] < 0.06
            assert abs(dphi_car[idx] - dp_s4[0]) < 0.06 * np.pi

        # ------------------------------------------------------------------
        # 2. EXACT ORIGIN- & GAUGE-INVARIANCE PROOF + PARALLEL PRECISION AUDITS
        # ------------------------------------------------------------------
        # Pre-submit ALL independent job groups into the pool (eliminates barrier idle time)
        kys20, w20 = make_ky_quad(10, 7, 3)
        kys16, w16 = make_ky_quad(8, 5, 3)
        ceps8 = np.linspace(0.0, 2.0 * np.pi, 8, endpoint=False)
        specs_long = [('uniform', 0.0, 2.3, None, [0.0, 16.0]),
                      ('uniform', 0.5*np.pi, 2.3, None, [0.0, 16.0]),
                      ('maxwell_fdfd', 0.0, 2.3, None, [0.0, 16.0]),
                      ('maxwell_fdfd', 0.5*np.pi, 2.3, None, [0.0, 16.0])]
        specs_mid  = [('uniform', 0.25*np.pi, 2.3, None, None),
                      ('uniform', 0.75*np.pi, 2.3, None, None),
                      ('maxwell_fdfd', 0.25*np.pi, 2.3, None, None),
                      ('maxwell_fdfd', 0.75*np.pi, 2.3, None, None),
                      ('maxwell_fdfd', 0.5*np.pi, 2.3, None, None)]
        specs_ce = [('maxwell_rounded', 0.0, 2.3, None, [16.0]),
                    ('maxwell_rounded', 0.5*np.pi, 2.3, None, [16.0]),
                    ('fig_s4', 0.0, 2.3, None, [16.0]),
                    ('fig_s4', 0.5*np.pi, 2.3, None, [16.0]),
                    ('uniform', 0.0, 2.3, 20.0, [16.0]),
                    ('uniform', 0.5*np.pi, 2.3, 20.0, [16.0]),
                    ('maxwell_fdfd', 0.0, 2.3, 20.0, [16.0]),
                    ('maxwell_fdfd', 0.5*np.pi, 2.3, 20.0, [16.0])]
        specs_ov = [('maxwell_fdfd', 0.0, 2.3, None, [16.0]),
                    ('maxwell_fdfd', 0.5*np.pi, 2.3, None, [16.0])]
        ceps4_full = [0.0, 0.5*np.pi, np.pi, 1.5*np.pi]
        specs_D = [(mode, float(cep), 2.3, None, None) for mode in ['uniform', 'maxwell_fdfd'] for cep in ceps4_full]
        E0_scan = [0.9, 1.8]
        specs_E = [(mode, float(cep), float(E0v), None, [16.0])
                   for E0v in E0_scan for mode in ['uniform', 'maxwell_fdfd'] for cep in [0.0, 0.5*np.pi]]
        specs_G = [(mode, float(cep), 2.3, None, [16.0])
                   for mode in ['uniform', 'maxwell_fdfd'] for cep in [0.0, 0.5*np.pi]]
        x_st = np.array([-499.5, -499.0, -498.0, -497.0, -495.0, -492.0, -488.0, -482.0,
                         -476.0, -460.0, -430.0, -380.0, -300.0, -200.0, -100.0, 0.0])
        b_jobs = [(0.0, 'uniform', 0.0, 2.3, mpack), (0.0, 'uniform', 0.5*np.pi, 2.3, mpack)]
        for cep in [0.0, 0.5 * np.pi]:
            for xp in x_st:
                b_jobs.append((float(xp), 'maxwell_fdfd', float(cep), 2.3, mpack))

        g_jobs = [(gn, dt_g, 20.0, False) for dt_g in [0.02, 0.01, 0.005] for gn in ['vel', 'len0', 'len370', 'mixed']]
        g_jobs.append(('len0', 0.01, 20.0, True))
        aud_specs = [(None, False, 0, mpack), (None, True, 0, mpack), (20.0, False, 0, mpack), (20.0, True, 4, mpack)]

        t_pool_start = time.time()
        fut_g = [pool.submit(_gauge_test_worker, j) for j in g_jobs]
        fut_a = [pool.submit(_audit_worker, j) for j in aud_specs]
        fut_long = [pool.submit(_ky_group_worker, (float(ky), 28.0, 0.0, 1, 0.1, 0.0, -12.0, 22.5, 0.082, True,  specs_long, mpack)) for ky in kys20]
        fut_mid  = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.1, 0.0, -12.0, 16.0, 0.082, False, specs_mid,  mpack)) for ky in kys20]
        fut_ce1  = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.1, 0.0, -12.0, 16.0, 0.082, True,  specs_ce[:4], mpack)) for ky in kys16]
        fut_ce2  = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.1, 0.0, -12.0, 16.0, 0.082, True,  specs_ce[4:], mpack)) for ky in kys16]
        fut_ov1  = [pool.submit(_ky_group_worker, (float(ky), 17.0, 6.0, 4, 0.1/4.0, 0.0, -12.0, 16.0, 0.082, True, specs_ov, mpack)) for ky in kys16]
        fut_ov4  = [pool.submit(_ky_group_worker, (float(ky), 17.0, 6.0, 4, 0.4/4.0, 0.0, -12.0, 16.0, 0.082, True, specs_ov, mpack)) for ky in kys16]
        fut_D1   = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.1, 0.3, -12.0, 16.0, 0.082, False, specs_D[:4], mpack)) for ky in kys16]
        fut_D2   = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.1, 0.3, -12.0, 16.0, 0.082, False, specs_D[4:], mpack)) for ky in kys16]
        fut_E1   = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.1, 0.0, -12.0, 16.0, 0.082, True,  specs_E[:4], mpack)) for ky in kys16]
        fut_E2   = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.1, 0.0, -12.0, 16.0, 0.082, True,  specs_E[4:], mpack)) for ky in kys16]
        fut_G    = [pool.submit(_ky_group_worker, (float(ky), 20.0, 0.0, 1, 0.4, 0.0, -12.0, 16.0, 0.082, True,  specs_G, mpack)) for ky in kys16]
        fut_b    = [pool.submit(_bulk_station, j) for j in b_jobs]

        t0 = t_pool_start
        g_outs = [f.result() for f in fut_g]
        aud_outs = [f.result() for f in fut_a]

        print(f"\n[2] ORIGIN & GAUGE INVARIANCE PROOF (distributed contacts, T2=20 fs, complex128) [{time.time()-t0:.1f}s]")
        errs_vl = []
        for idx_dt, dt_g in enumerate([0.02, 0.01, 0.005]):
            rv, rl0, rl3, rm = g_outs[4*idx_dt : 4*idx_dt + 4]
            e_vl = float(np.max(np.abs(rv['IL'] - rl0['IL'])))
            e_orig = float(np.max(np.abs(rl0['IL'] - rl3['IL'])))
            e_vm = float(np.max(np.abs(rv['IL'] - rm['IL'])))
            e_cb = float(np.max(np.abs(rv['Ncb'] - rl0['Ncb'])))
            cons = float(np.max(np.abs(-(rv['Ntot'] - rv['Ntot'][0]) + rv['QL'] + rv['QR'])))
            errs_vl.append(e_vl)
            print(f"    dt={dt_g:.4f} fs: |Vel-Len0|={e_vl:.2e}, |Len0-Len370(origin)|={e_orig:.2e}, "
                  f"|Vel-Mixed|={e_vm:.2e}, |dN_cb|={e_cb:.2e}, cons={cons:.2e}, eq_I={abs(rv['IL'][0]):.1e}")
            assert e_orig < 1e-13 and cons < 1e-13
        ratio1, ratio2 = errs_vl[0] / errs_vl[1], errs_vl[1] / errs_vl[2]
        print(f"    RK4 gauge convergence ratios (exact 2^4=16): {ratio1:.2f}x, {ratio2:.2f}x")
        assert 14.0 < ratio1 < 18.0 and 14.0 < ratio2 < 18.0
        r_ref, r_bug = g_outs[4], g_outs[-1]
        bug_err_Q = abs(r_bug['QL'][-1] - r_ref['QL'][-1]) / abs(r_ref['QL'][-1])
        bug_err_tr = float(np.max(np.abs(r_bug['QL'] - r_ref['QL'])))
        print(f"    Audit of unshifted length gauge (Delta_alpha=0, x0=0): QL_exact={r_ref['QL'][-1]:+.6f} e "
              f"vs QL_bug={r_bug['QL'][-1]:+.6f} e (rel err={100*bug_err_Q:.1f}%, max transient err={bug_err_tr:.3f} e)")
        assert bug_err_Q > 0.50

        (q128, c128), (q64, _), (qt128, ct128), (qt64, _) = aud_outs
        c64_diff = abs(q64 - q128); t2_diff = abs(qt64 - qt128)
        print(f"    Precision audit (Lw=10nm, ky=1.8): |c64-c128|={c64_diff:.2e} e (c128 cons={c128:.2e}); "
              f"|StrangT2(c64)-ContT2(c128)|={t2_diff:.2e} e (c128 cons={ct128:.2e})")
        assert c64_diff < 5e-6 and c128 < 1e-13 and t2_diff < 2e-4 and ct128 < 1e-13

        # ------------------------------------------------------------------
        # 3. FULL 2D BRILLOUIN-ZONE OPEN-SYSTEM TD-NEGF PRODUCTION SUITE
        # ------------------------------------------------------------------
        t0 = time.time()
        outs_long = [f.result() for f in fut_long]
        outs_mid  = [f.result() for f in fut_mid]
        print(f"\n[3a] CORE 2D-BZ COMPARISON: UNIFORM vs 2D MAXWELL FDFD (20 ky x 4 CEP, E0=2.3 V/nm, mu_F=0) [{time.time()-t0:.1f}s]")

        t_lg = outs_long[0][0]['t']
        i16_lg = int(np.argmin(np.abs(t_lg - 16.0)))
        m_pulse = np.abs(t_lg) <= 4.0
        m_post = (t_lg >= 18.0) & (t_lg <= 22.5)
        x_lg = outs_long[0][0]['x_slices']; dx_lg = x_lg[1] - x_lg[0]
        m_nf15 = (x_lg >= -500.0) & (x_lg <= -485.0)

        core_res, post_res = {}, {}
        for im, mode in enumerate(['uniform', 'maxwell_fdfd']):
            QL16 = np.zeros(4); P20_pk = np.zeros(2); P12_pk = np.zeros(2); Qp_pk = np.zeros(2)
            cb0_x = np.zeros((2, len(x_lg))); cb16_x = np.zeros((2, len(x_lg)))
            ip_c, q22_c = [], []

            for ic_l, ic_full in [(0, 0), (1, 2)]:
                si = im * 2 + ic_l
                QL_t  = sum(w20[ik] * outs_long[ik][si]['QL'] for ik in range(20))
                IL_t  = sum(w20[ik] * outs_long[ik][si]['IL'] for ik in range(20))
                P20_t = sum(w20[ik] * outs_long[ik][si]['P_int20'] for ik in range(20))
                P12_t = sum(w20[ik] * outs_long[ik][si]['P_int12'] for ik in range(20))
                Qp_t  = sum(w20[ik] * outs_long[ik][si]['Q_pile15'] for ik in range(20))
                QL16[ic_full] = float(QL_t[i16_lg])
                P20_pk[ic_l] = float(np.max(np.abs(P20_t[m_pulse])))
                P12_pk[ic_l] = float(np.max(np.abs(P12_t[m_pulse])))
                Qp_pk[ic_l]  = float(np.max(np.abs(Qp_t[m_pulse])))
                q22_c.append(-float(QL_t[-1]))
                ip_c.append(-float(np.mean(IL_t[m_post])))
                for ik in range(20):
                    cb0_x[ic_l]  += w20[ik] * outs_long[ik][si]['cb_snaps'][0.0] / dx_lg
                    cb16_x[ic_l] += w20[ik] * outs_long[ik][si]['cb_snaps'][16.0] / dx_lg

            for ic_m, ic_full in [(0, 1), (1, 3)]:
                si = im * 2 + ic_m
                QL16[ic_full] = float(sum(w20[ik] * outs_mid[ik][si]['QL'][-1] for ik in range(20)))

            arr8 = np.concatenate([-QL16, +QL16])
            c1 = 0.25 * np.sum(arr8 * np.cos(ceps8)); s1 = 0.25 * np.sum(arr8 * np.sin(ceps8))
            c3 = 0.25 * np.sum(arr8 * np.cos(3 * ceps8)); s3 = 0.25 * np.sum(arr8 * np.sin(3 * ceps8))
            A1, A3, ph = float(np.hypot(c1, s1)), float(np.hypot(c3, s3)), float(np.arctan2(s1, c1))
            cb_nf_pk = float(np.mean(cb0_x[0, m_nf15]))
            cb_nf_res = float(np.mean(cb16_x[0, m_nf15]))
            core_res[mode] = {'c1': c1, 's1': s1, 'A1': A1, 'A3': A3, 'ph': ph, 'QL16': QL16,
                              'P20_pk': P20_pk, 'P12_pk': P12_pk, 'Qp_pk': Qp_pk, 'cb0_x': cb0_x,
                              'cb16_x': cb16_x, 'cb_nf_pk': cb_nf_pk, 'cb_nf_res': cb_nf_res}
            post_res[mode] = {'q22': q22_c, 'ip': ip_c, 'Ip_amp': float(np.hypot(*ip_c)), 'Ip_ph': float(np.arctan2(ip_c[1], ip_c[0]))}
            print(f"    [{mode:12s}] Q_net(16fs): cos={c1:+.5f}, sin={s1:+.5f} | A1={A1:.5f} e/nm, "
                  f"phi_pk={ph/np.pi:+.3f}pi, A3/A1={A3/A1:.3f} | W=5.2nm: {A1*5.2:.4f} e | W=1.8um: {A1*1800*PA_PER_E_80MHZ:.1f} pA")
            print(f"      Pulse(|t|<=4fs) P_int20(0/90)={P20_pk[0]:.4f}/{P20_pk[1]:.4f} e, "
                  f"P_int12(0/90)={P12_pk[0]:.4f}/{P12_pk[1]:.4f} e, Q_pile={Qp_pk[0]:.4f} e/nm | "
                  f"CB_nf[0-15nm]: pk={cb_nf_pk:.4f}, res={cb_nf_res:.4f} nm^-2")

        print("    Spatial CB density dn_CB(x) [nm^-2] (cep=0) showing ballistic hotspot propagation at v_F:")
        for dv in [1.0, 2.0, 5.0, 8.0, 12.0, 18.0]:
            m = np.abs((x_lg + 500.0) - dv) <= 0.5
            pu, ru = float(np.mean(core_res['uniform']['cb0_x'][0, m])), float(np.mean(core_res['uniform']['cb16_x'][0, m]))
            pm, rm = float(np.mean(core_res['maxwell_fdfd']['cb0_x'][0, m])), float(np.mean(core_res['maxwell_fdfd']['cb16_x'][0, m]))
            print(f"      d={dv:4.1f} nm: UNIF pk/res={pu:.3f}/{ru:.3f} | MAXW pk/res={pm:.3f}/{rm:.3f} (pk {pm/pu:.2f}x, res {rm/ru:.2f}x)")

        q_chk20 = -float(sum(w20[ik] * outs_mid[ik][4]['QL'][-1] for ik in range(20)))
        q_chk28 = -float(core_res['maxwell_fdfd']['QL16'][2])
        print(f"\n[3b] POST-PULSE REAL-CARRIER STREAM (18-22.5 fs, Lw=28nm) & CAUSAL CONVERGENCE")
        for mode in ['uniform', 'maxwell_fdfd']:
            pr = post_res[mode]
            print(f"    [{mode:12s}] Q_net(22.5fs,0/90)={pr['q22'][0]:+.5f}/{pr['q22'][1]:+.5f} | "
                  f"I_post(18-22.5fs,0/90)={pr['ip'][0]:+.6f}/{pr['ip'][1]:+.6f} e/fs/nm (A={pr['Ip_amp']:.5f}, ph={pr['Ip_ph']/np.pi:+.3f}pi)")
        print(f"    Causal window convergence (MAXW, cep=pi/2, t=16fs): Lw=20nm {q_chk20:+.6f} vs Lw=28nm {q_chk28:+.6f} (|diff|={abs(q_chk20-q_chk28):.2e})")
        assert abs(q_chk20 - q_chk28) < 5e-4

        def red_group_pair(outs_grp, w_arr, si0, si9):
            nk = len(w_arr); x_m = outs_grp[0][si0]['x_slices']; t_m_g = outs_grp[0][si0]['t']
            mp = np.abs(t_m_g) <= 4.0; mnf = (x_m >= -500.0) & (x_m <= -485.0)
            q0 = -sum(w_arr[k] * outs_grp[k][si0]['QL'][-1] for k in range(nk))
            q9 = -sum(w_arr[k] * outs_grp[k][si9]['QL'][-1] for k in range(nk))
            p12 = float(np.max(np.abs(sum(w_arr[k] * outs_grp[k][si0]['P_int12'] for k in range(nk))[mp])))
            cb0 = sum(w_arr[k] * np.sum(outs_grp[k][si0]['cb_snaps'][16.0][mnf]) / 15.0 for k in range(nk))
            return q0, q9, p12, cb0

        # ---- Group 3c (16 ky, Lw=20nm L2-resident): Contact overlap (6 nm), 2 nm rounding, Fig. S4, & T2=20 fs ----
        t0 = time.time()
        outs_ce  = [f1.result() + f2.result() for f1, f2 in zip(fut_ce1, fut_ce2)]
        outs_ov1 = [f.result() for f in fut_ov1]
        outs_ov4 = [f.result() for f in fut_ov4]
        print(f"\n[3c] CONTACT OVERLAP (6 nm under Ti/Au), CORNER ROUNDING (2 nm), & FIG. S4 ABLATION [{time.time()-t0:.1f}s]")
        ov1 = red_group_pair(outs_ov1, w16, 0, 1)
        ov4 = red_group_pair(outs_ov4, w16, 0, 1)
        rnd = red_group_pair(outs_ce,  w16, 0, 1)
        fs4 = red_group_pair(outs_ce,  w16, 2, 3)
        ut  = red_group_pair(outs_ce,  w16, 4, 5)
        mt  = red_group_pair(outs_ce,  w16, 6, 7)
        for lbl, r_tup in [("overlap_6nm(G=0.1)", ov1), ("overlap_6nm(G=0.4)", ov4),
                           ("maxwell_rounded2nm", rnd), ("fig_s4(no_gdelay)", fs4)]:
            q0, q9, p12, cb0 = r_tup
            print(f"    [{lbl:18s}] Q_net(0/90)={q0:+.5f}/{q9:+.5f} | A1~{np.hypot(q0,q9):.5f} e/nm, "
                  f"phi_pk~{np.arctan2(q9,q0)/np.pi:+.3f}pi | P_int12={p12:.4f} e | CB_nf={cb0:.4f} nm^-2")

        # ---- Group 3d & 3e (16 ky, Lw=20nm L2-resident): mu_F=+0.3, E0 onset (0.9, 1.8), Gamma=0.4 ----
        t0 = time.time()
        outs_D = [f1.result() + f2.result() for f1, f2 in zip(fut_D1, fut_D2)]
        outs_E = [f1.result() + f2.result() for f1, f2 in zip(fut_E1, fut_E2)]
        outs_G = [f.result() for f in fut_G]
        print(f"\n[3d] EXPERIMENTAL DOPING mu_F = +0.3 eV: PER-LEAD Q_L(cep) vs Q_R(cep) [{time.time()-t0:.1f}s]")
        qsym_res = {}
        for im, mode in enumerate(['uniform', 'maxwell_fdfd']):
            QL4 = np.array([sum(w16[ik] * outs_D[ik][im * 4 + ic]['QL'][-1] for ik in range(16)) for ic in range(4)])
            QR4 = np.roll(QL4, 2)  # exact parity: Q_R(cep) = Q_L(cep + pi)
            Qnet4 = 0.5 * (QR4 - QL4); Qsym4 = 0.5 * (QR4 + QL4)
            Q0 = float(np.mean(Qsym4))
            c1, s1 = float(Qnet4[0]), float(Qnet4[1])
            qsym_res[mode] = Q0
            print(f"    [{mode:12s}] Q_net(0/90)={c1:+.5f}/{s1:+.5f} (A1={np.hypot(c1,s1):.5f}, ph={np.arctan2(s1,c1)/np.pi:+.3f}pi) | "
                  f"Q_sym(DC)={Q0:+.5f} e/nm")
            print(f"      Q_L(0, pi/2, pi, 3pi/2) = {[round(float(v), 5) for v in QL4]}")
            print(f"      Q_R(0, pi/2, pi, 3pi/2) = {[round(float(v), 5) for v in QR4]}")
        assert qsym_res['maxwell_fdfd'] / qsym_res['uniform'] > 2.4

        print(f"\n[3e] FIELD-STRENGTH ONSET SCALING, Gamma_L=0.4 eV, & T2=20 fs DEPHASING")
        print("    E0(V/nm) | [UNIF] Q(0)    Q(pi/2)  A1     P12   CB_nf | [MAXW] Q(0)    Q(pi/2)  A1     P12   CB_nf")
        for ie, E0v in enumerate(E0_scan):
            u = red_group_pair(outs_E, w16, 4 * ie, 4 * ie + 1)
            m = red_group_pair(outs_E, w16, 4 * ie + 2, 4 * ie + 3)
            print(f"    {E0v:6.2f}   | {u[0]:+.5f} {u[1]:+.5f} {np.hypot(u[0],u[1]):.5f} {u[2]:5.3f} {u[3]:5.3f} | "
                  f"{m[0]:+.5f} {m[1]:+.5f} {np.hypot(m[0],m[1]):.5f} {m[2]:5.3f} {m[3]:5.3f}")
        u23, m23 = core_res['uniform'], core_res['maxwell_fdfd']
        print(f"      2.30   | {-u23['QL16'][0]:+.5f} {-u23['QL16'][2]:+.5f} {u23['A1']:.5f} {u23['P12_pk'][0]:5.3f} {u23['cb_nf_res']:5.3f} | "
              f"{-m23['QL16'][0]:+.5f} {-m23['QL16'][2]:+.5f} {m23['A1']:.5f} {m23['P12_pk'][0]:5.3f} {m23['cb_nf_res']:5.3f}")
        ug = red_group_pair(outs_G, w16, 0, 1)
        mg = red_group_pair(outs_G, w16, 2, 3)
        print(f"    Gamma=0.4 eV | UNIF Q(0/90)={ug[0]:+.5f}/{ug[1]:+.5f} (A1={np.hypot(ug[0],ug[1]):.5f}, P12={ug[2]:.3f}, CB={ug[3]:.3f}) | "
              f"MAXW Q(0/90)={mg[0]:+.5f}/{mg[1]:+.5f} (A1={np.hypot(mg[0],mg[1]):.5f}, P12={mg[2]:.3f}, CB={mg[3]:.3f})")
        print(f"    T2=20 fs     | UNIF Q(0/90)={ut[0]:+.5f}/{ut[1]:+.5f} (A1={np.hypot(ut[0],ut[1]):.5f}, P12={ut[2]:.3f}, CB={ut[3]:.3f}) | "
              f"MAXW Q(0/90)={mt[0]:+.5f}/{mt[1]:+.5f} (A1={np.hypot(mt[0],mt[1]):.5f}, P12={mt[2]:.3f}, CB={mt[3]:.3f})")

        # ------------------------------------------------------------------
        # 4. FULL L = 1 um STRIP BUDGET & LFA vs NONLOCAL COMPARISON
        # ------------------------------------------------------------------
        t0 = time.time()
        b_outs = [f.result() for f in fut_b]
        ncb_u0 = b_outs[0]['n_cb_res']
        ncb_m0 = np.array([o['n_cb_res'] for o in b_outs[2 : 2 + len(x_st)]])

        # Stitch exact open-system TD-NEGF on [-500, -474] nm (26 nm each contact = 52 nm)
        # with exact 2D bulk interior [-474, +474] nm (948 nm)
        m_c26 = (x_lg >= -500.0) & (x_lg <= -474.0)
        x_int_grid = np.linspace(-474.0, 0.0, 500)
        Ncb_u_con = 2.0 * float(np.sum(core_res['uniform']['cb16_x'][0, m_c26]) * dx_lg)
        Ncb_u_int = 948.0 * ncb_u0
        Ncb_m_con = 2.0 * float(np.sum(core_res['maxwell_fdfd']['cb16_x'][0, m_c26]) * dx_lg)
        Ncb_m_int = 2.0 * float(np.trapezoid(np.interp(x_int_grid, x_st, ncb_m0), x_int_grid))
        print(f"\n[4] FULL L = 1 um CONDUCTION-BAND EXCITATION BUDGET & LFA COMPARISON [{time.time()-t0:.1f}s]")
        print(f"    Uniform 1um : contact(52nm)={Ncb_u_con:6.2f}, interior(948nm)={Ncb_u_int:6.2f}, TOTAL={Ncb_u_con+Ncb_u_int:6.2f} /nm")
        print(f"    Maxwell 1um : contact(52nm)={Ncb_m_con:6.2f} ({Ncb_m_con/Ncb_u_con:.2f}x), "
              f"interior(948nm)={Ncb_m_int:6.2f} ({Ncb_m_int/Ncb_u_int:.3f}x), "
              f"TOTAL={Ncb_m_con+Ncb_m_int:6.2f} /nm ({(Ncb_m_con+Ncb_m_int)/(Ncb_u_con+Ncb_u_int):.3f}x)")
        m1 = np.abs((x_lg + 500.0) - 1.0) <= 0.5; m12 = np.abs((x_lg + 500.0) - 12.0) <= 0.5
        td1 = float(np.mean(core_res['maxwell_fdfd']['cb16_x'][0, m1]))
        td12 = float(np.mean(core_res['maxwell_fdfd']['cb16_x'][0, m12]))
        lfa1 = float(np.interp(-499.0, x_st, ncb_m0)); lfa12 = float(np.interp(-488.0, x_st, ncb_m0))
        print(f"    LFA vs Nonlocal TD-NEGF (t=16fs): d=1nm LFA={lfa1:.3f} vs Nonlocal={td1:.3f} ({td1/lfa1:.2f}x); "
              f"d=12nm LFA={lfa12:.3f} vs Nonlocal={td12:.3f} ({td12/lfa12:.2f}x)")

        # Key physical assertions
        assert core_res['maxwell_fdfd']['P20_pk'][0] / core_res['uniform']['P20_pk'][0] > 15.0
        assert core_res['maxwell_fdfd']['P12_pk'][0] / core_res['uniform']['P12_pk'][0] > 15.0
        assert core_res['maxwell_fdfd']['cb_nf_res'] / core_res['uniform']['cb_nf_res'] > 2.4
        assert core_res['maxwell_fdfd']['A1'] / core_res['uniform']['A1'] > 5.0
        assert td12 / lfa12 > 2.8 and td1 / lfa1 < 0.20

    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION CHECKS PASSED! Total runtime: {time.time() - t_all:.2f} s")


if __name__ == "__main__":
    main()
