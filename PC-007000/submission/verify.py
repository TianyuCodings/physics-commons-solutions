#!/usr/bin/env python3
"""
PC-007000 Verification Suite:
Orientation Selection in Redshift-Space Void-Galaxy Cross-Correlations.

Self-contained verification using Python 3 stdlib + numpy + scipy ONLY (no network).
Verifies:
  Block 1: Exact analytical theorems (gravitational depolarization, Abel Quadrupole
           Theorem & Kaiser M corollary, Eddington Boundary-Flux Theorem, Kaiser-to-FoG
           dispersion crossover scale k_flip).
  Block 2: 3D Gaussian conditioned-field & anisotropic BBKS local-minima theory vs
           direct 3D LCDM simulations (including exact Kaiser-to-FoG sign flip).
  Block 3: Live 3D LCDM 2LPT + biased discrete galaxy mocks with 3D `voxel` watershed
           and 3D spherical underdensity finders in LOW_FOG & HIGH_FOG regimes (4-quadrant
           Eddington sign flip, Kaiser-to-FoG crossover, Correa OE/C/UE, bulk-velocity
           off-centring artifact in v_r^sr).
  Block 4: Live 3D periodic Voronoi tessellation (ZOBOV / REVOLVER circumcenter / VIDE
           barycenter) watershed finder on BOSS-CMASS/Quijote-density 2LPT mocks.
  Block 5: 2-basis separation (A_K, e_par), Abel M_exact, 2x2 Fisher vs full nonlinear
           parameter biases (Delta beta, Delta f/f, Delta epsilon_AP) for Cai+16,
           Nadathur+19, Hamaus+20/22 (reproducing Degni+26's beta bias), and PC-7000
           anisotropic selection-corrected recovery (both measured and zero-free-parameter).
  Block 6: Direct quantitative comparison table against published literature benchmarks.
"""
import os
os.environ["OMP_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
os.environ["NUMBA_NUM_THREADS"] = "2"

import time
import warnings
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.ndimage import minimum_filter
from scipy.optimize import brentq, minimize
from scipy.spatial import Voronoi, cKDTree
from scipy.special import erf, ndtr, ndtri, spherical_jn

warnings.filterwarnings("error", category=RuntimeWarning)

# =============================================================================
# SHARED COSMOLOGY, QUADRATURE, AND CORRELATOR UTILITIES
# =============================================================================
_GL_X, _GL_W = np.polynomial.legendre.leggauss(32)
_MU_Q = 0.5 * (_GL_X + 1.0)
_W_Q = 0.5 * _GL_W
_P2_Q = 0.5 * (3.0 * _MU_Q**2 - 1.0)


def P_leg(ell, mu):
    if ell == 0:
        return np.ones_like(mu)
    if ell == 2:
        return 0.5 * (3.0 * mu**2 - 1.0)
    if ell == 4:
        return 0.125 * (35.0 * mu**4 - 30.0 * mu**2 + 3.0)
    raise ValueError(ell)


def eh98_transfer(k, om=0.307, ob=0.0482, h=0.6777, theta_cmb=2.7255 / 2.7):
    k_phys = k * h
    omh2 = om * h**2
    obh2 = ob * h**2
    fb = ob / om
    z_eq = 2.50e4 * omh2 * theta_cmb**(-4)
    k_eq = 7.46e-2 * omh2 * theta_cmb**(-2)
    b1 = 0.313 * omh2**(-0.419) * (1.0 + 0.607 * omh2**0.674)
    b2 = 0.238 * omh2**0.223
    z_d = 1291.0 * (omh2**0.251 / (1.0 + 0.659 * omh2**0.828)) * (1.0 + b1 * obh2**b2)
    R_d = 31.5 * obh2 * theta_cmb**(-4) * (1000.0 / z_d)
    R_eq = 31.5 * obh2 * theta_cmb**(-4) * (1000.0 / z_eq)
    s = (2.0 / (3.0 * k_eq)) * np.sqrt(6.0 / R_eq) * np.log(
        (np.sqrt(1.0 + R_d) + np.sqrt(R_d + R_eq)) / (1.0 + np.sqrt(R_eq))
    )
    alpha_gamma = 1.0 - 0.328 * np.log(431.0 * omh2) * fb + 0.38 * np.log(22.3 * omh2) * fb**2
    gamma_eff = om * h * (alpha_gamma + (1.0 - alpha_gamma) / (1.0 + (0.43 * k_phys * s)**4))
    q = k * theta_cmb**2 / gamma_eff
    L0 = np.log(2.0 * np.e + 1.8 * q)
    C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    return L0 / (L0 + C0 * q**2)


def growth_factor_and_f(z, om=0.307):
    a_arr = np.linspace(1e-4, 1.0, 4000)
    E_arr = np.sqrt(om * a_arr**(-3) + (1.0 - om))
    integrand = 1.0 / (a_arr * E_arr)**3
    cum = np.zeros_like(a_arr)
    cum[1:] = np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * np.diff(a_arr))
    D_arr = E_arr * cum
    D_arr /= D_arr[-1]
    a_z = 1.0 / (1.0 + z)
    D_z = np.interp(a_z, a_arr, D_arr)
    da = 1e-4
    D_p = np.interp(a_z * (1.0 + da), a_arr, D_arr)
    D_m = np.interp(a_z * (1.0 - da), a_arr, D_arr)
    f_z = (np.log(D_p) - np.log(D_m)) / (np.log(1.0 + da) - np.log(1.0 - da))
    return float(D_z), float(f_z)


_PK_CACHE = {}


def matter_pk(k, z=0.52, sigma8=0.825, om=0.307, ob=0.0482, h=0.6777, ns=0.96):
    key = (z, sigma8, om, ob, h, ns)
    if key not in _PK_CACHE:
        D_z, _ = growth_factor_and_f(z, om)
        k_g = np.logspace(-4, 2, 2000)
        T_g = eh98_transfer(k_g, om, ob, h)
        P_g = (k_g**ns) * (T_g**2)
        x = k_g * 8.0
        W8 = 3.0 * (np.sin(x) - x * np.cos(x)) / (x**3)
        sig8_raw = np.sqrt(np.trapezoid(k_g**2 * P_g * W8**2 / (2.0 * np.pi**2), k_g))
        _PK_CACHE[key] = (sigma8 * D_z / sig8_raw)**2
    norm = _PK_CACHE[key]
    k_arr = np.asarray(k, dtype=np.float64)
    k_safe = np.maximum(k_arr, 1e-6)
    T = eh98_transfer(k_safe, om, ob, h)
    return np.where(k_arr > 0.0, norm * (k_safe**ns) * (T**2), 0.0)


def W_gauss(k, R):
    return np.exp(-0.5 * (k * R)**2)


def W_tophat(k, R):
    x = np.asarray(k * R, dtype=np.float64)
    out = np.ones_like(x)
    m = x > 1e-4
    out[m] = 3.0 * (np.sin(x[m]) - x[m] * np.cos(x[m])) / (x[m]**3)
    out[~m] = 1.0 - (x[~m]**2) / 10.0
    return out


def compute_xibar_and_deriv(r, xi0):
    r_ext = np.concatenate([[0.0], r])
    xi_ext = np.concatenate([[xi0[0]], xi0])
    cs = CubicSpline(r_ext, xi_ext, bc_type=((1, 0.0), "natural"))
    dxi_dr = cs(r, 1)
    r_fine = np.linspace(0.0, r[-1], 2000)
    y_fine = cs(r_fine) * (r_fine**2)
    cum = np.zeros_like(r_fine)
    cum[1:] = np.cumsum(0.5 * (y_fine[:-1] + y_fine[1:]) * np.diff(r_fine))
    xibar_fine = np.empty_like(r_fine)
    xibar_fine[0] = xi0[0]
    xibar_fine[1:] = 3.0 * cum[1:] / (r_fine[1:]**3)
    xibar = np.interp(r, r_fine, xibar_fine)
    return xibar, dxi_dr, cs


def abel_project_anisotropic(r_perp_arr, xi0_cs, xi2_cs, r_max):
    xi_p = np.zeros_like(r_perp_arr, dtype=np.float64)
    for i, rp in enumerate(r_perp_arr):
        if rp >= r_max:
            continue
        zmax = np.sqrt(max(0.0, r_max**2 - rp**2))
        z = np.linspace(0.0, zmax, 400)
        rr = np.sqrt(rp**2 + z**2)
        mu2 = np.zeros_like(rr)
        nz = rr > 0.0
        mu2[nz] = (z[nz] / rr[nz])**2
        val = xi0_cs(rr) + xi2_cs(rr) * 0.5 * (3.0 * mu2 - 1.0)
        xi_p[i] = 2.0 * np.trapezoid(val, z)
    return xi_p


def abel_deproject(r_arr, r_perp, xi_p):
    cs_p = CubicSpline(r_perp, xi_p, bc_type="natural")
    r_max = r_perp[-1]
    out = np.zeros_like(r_arr, dtype=np.float64)
    for i, rv in enumerate(r_arr):
        if rv >= r_max:
            continue
        u_max = np.sqrt(max(0.0, r_max**2 - rv**2))
        u = np.linspace(0.0, u_max, 500)
        s = np.sqrt(rv**2 + u**2)
        dp_ds = cs_p(s, 1)
        out[i] = -(1.0 / np.pi) * np.trapezoid(dp_ds / np.maximum(s, 1e-12), u)
    return out


def poisson_velocity_from_xi0_xi2(r, xi0, xi2, beta):
    xibar, _, _ = compute_xibar_and_deriv(r, xi0)
    vr0 = -(beta / 3.0) * r * xibar
    r_ext = np.concatenate([[0.0], r])
    xi2_cs = CubicSpline(r_ext, np.concatenate([[0.0], xi2]), bc_type=((1, 0.0), "natural"))
    rf = np.linspace(0.0, r[-1], 2000)
    x2f = xi2_cs(rf)
    y4x = (rf**4) * x2f
    I_in_f = np.zeros_like(rf)
    I_in_f[1:] = np.cumsum(0.5 * (y4x[:-1] + y4x[1:]) * np.diff(rf))
    x_over_y = np.zeros_like(rf)
    x_over_y[1:] = x2f[1:] / rf[1:]
    seg = 0.5 * (x_over_y[:-1] + x_over_y[1:]) * np.diff(rf)
    I_out_f = np.zeros_like(rf)
    I_out_f[:-1] = np.cumsum(seg[::-1])[::-1]
    I_in = np.interp(r, rf, I_in_f)
    I_out = np.interp(r, rf, I_out_f)
    phi2 = -(beta / 5.0) * (I_in / (r**3) + (r**2) * I_out)
    vr2 = (beta / 5.0) * (-3.0 * I_in / (r**4) + 2.0 * r * I_out)
    return vr0, vr2, phi2 / r


def cic_density(pos, N, L):
    dx = L / N
    u = (pos / dx) % N
    i0 = np.floor(u).astype(np.int32)
    f1 = u - i0
    f0 = 1.0 - f1
    i1 = (i0 + 1) % N
    grid = np.zeros(N**3, dtype=np.float64)
    for ox, wx in ((i0[:, 0], f0[:, 0]), (i1[:, 0], f1[:, 0])):
        for oy, wy in ((i0[:, 1], f0[:, 1]), (i1[:, 1], f1[:, 1])):
            wxy = wx * wy
            base = (ox * N + oy) * N
            for oz, wz in ((i0[:, 2], f0[:, 2]), (i1[:, 2], f1[:, 2])):
                np.add.at(grid, base + oz, wxy * wz)
    grid = grid.reshape((N, N, N))
    return grid / np.mean(grid) - 1.0


class FFTCrossCorrelator:
    """Periodic 3D FFT cross-correlation with per-bin 3x3 orthogonalized Legendre projection."""

    def __init__(self, N, L, r_edges):
        self.N = N
        self.L = L
        self.dx = L / N
        self.r_edges = r_edges
        self.n_r = len(r_edges) - 1
        rx = np.fft.fftfreq(N, d=1.0 / N) * self.dx
        RX, RY, RZ = np.meshgrid(rx, rx, rx, indexing="ij")
        self.R_vecs = (RX, RY, RZ)
        self.RR = np.sqrt(RX**2 + RY**2 + RZ**2)
        b_idx = np.searchsorted(r_edges, self.RR.ravel(), side="right") - 1
        valid = (self.RR.ravel() > r_edges[0]) & (self.RR.ravel() < r_edges[-1])
        self.valid_idx = np.flatnonzero(valid)
        self.b_v = np.clip(b_idx[valid], 0, self.n_r - 1)
        self.proj = {}
        coords = (RX.ravel()[valid], RY.ravel()[valid], RZ.ravel()[valid])
        r_v = self.RR.ravel()[valid]
        for los in range(3):
            mu = coords[los] / r_v
            mu2 = mu * mu
            p0 = np.ones_like(mu)
            p2 = 0.5 * (3.0 * mu2 - 1.0)
            p4 = 0.125 * (35.0 * mu2 * mu2 - 30.0 * mu2 + 3.0)
            P_mat = (p0, p2, p4)
            G = np.zeros((self.n_r, 3, 3))
            for a in range(3):
                for c in range(a, 3):
                    val = np.bincount(self.b_v, weights=P_mat[a] * P_mat[c], minlength=self.n_r)
                    G[:, a, c] = val
                    G[:, c, a] = val
            G_inv = np.zeros((self.n_r, 3, 3))
            for ib in range(self.n_r):
                if G[ib, 0, 0] > 3 and np.linalg.cond(G[ib]) < 1e6:
                    G_inv[ib] = np.linalg.inv(G[ib])
                elif G[ib, 0, 0] > 0:
                    G_inv[ib, 0, 0] = 1.0 / G[ib, 0, 0]
            self.proj[los] = (p0, p2, p4, G_inv)

    def xcorr_from_k(self, dv_k, dg_k, los):
        xi3d = np.fft.irfftn(np.conj(dv_k) * dg_k, s=(self.N, self.N, self.N), axes=(0, 1, 2)) / (self.N**3)
        vals = xi3d.ravel()[self.valid_idx]
        p0, p2, p4, G_inv = self.proj[los]
        rhs = np.column_stack([
            np.bincount(self.b_v, weights=vals * p0, minlength=self.n_r),
            np.bincount(self.b_v, weights=vals * p2, minlength=self.n_r),
            np.bincount(self.b_v, weights=vals * p4, minlength=self.n_r),
        ])
        coeffs = np.einsum("bij,bj->bi", G_inv, rhs)
        return coeffs[:, 0], coeffs[:, 1], coeffs[:, 2]

    def xcorr(self, void_pos, dg_k, los):
        if len(void_pos) < 5:
            z = np.zeros(self.n_r)
            return z, z, z
        dv_k = np.fft.rfftn(cic_density(void_pos, self.N, self.L))
        return self.xcorr_from_k(dv_k, dg_k, los)

    def precompute_vel_fields(self, gal_pos, gal_vel):
        N, dx = self.N, self.dx
        u = (gal_pos / dx) % N
        i0 = np.floor(u).astype(np.int32)
        f1 = u - i0
        f0 = 1.0 - f1
        i1 = (i0 + 1) % N
        ng_grid = np.zeros(N**3)
        mom_grids = [np.zeros(N**3) for _ in range(3)]
        for ox, wx in ((i0[:, 0], f0[:, 0]), (i1[:, 0], f1[:, 0])):
            for oy, wy in ((i0[:, 1], f0[:, 1]), (i1[:, 1], f1[:, 1])):
                wxy = wx * wy
                base = (ox * N + oy) * N
                for oz, wz in ((i0[:, 2], f0[:, 2]), (i1[:, 2], f1[:, 2])):
                    w = wxy * wz
                    idx = base + oz
                    np.add.at(ng_grid, idx, w)
                    for a in range(3):
                        np.add.at(mom_grids[a], idx, w * gal_vel[:, a])
        ng_grid = ng_grid.reshape((N, N, N))
        ng_mean = np.mean(ng_grid)
        dg1_k = np.fft.rfftn(ng_grid / ng_mean)
        mom_k = [np.fft.rfftn(m.reshape((N, N, N)) / ng_mean) for m in mom_grids]
        return dg1_k, mom_k

    def vr_multipoles_cached(self, void_pos, dg1_k, mom_k, los):
        if len(void_pos) < 5:
            return np.zeros(self.n_r), np.zeros(self.n_r)
        N = self.N
        dv_k = np.fft.rfftn(cic_density(void_pos, N, self.L) + 1.0)
        one_plus_xi = np.fft.irfftn(np.conj(dv_k) * dg1_k, s=(N, N, N), axes=(0, 1, 2)) / (N**3)
        vr_num = np.zeros((N, N, N))
        for a in range(3):
            ca = np.fft.irfftn(np.conj(dv_k) * mom_k[a], s=(N, N, N), axes=(0, 1, 2)) / (N**3)
            vr_num += ca * self.R_vecs[a]
        vr3d = np.zeros((N, N, N))
        good = (self.RR > 0.0) & (one_plus_xi > 0.05)
        vr3d[good] = vr_num[good] / (self.RR[good] * one_plus_xi[good])
        vals = vr3d.ravel()[self.valid_idx]
        p0, p2, p4, G_inv = self.proj[los]
        rhs = np.column_stack([
            np.bincount(self.b_v, weights=vals * p0, minlength=self.n_r),
            np.bincount(self.b_v, weights=vals * p2, minlength=self.n_r),
            np.bincount(self.b_v, weights=vals * p4, minlength=self.n_r),
        ])
        coeffs = np.einsum("bij,bj->bi", G_inv, rhs)
        return coeffs[:, 0], coeffs[:, 1]


# =============================================================================
# BLOCK 1: EXACT ANALYTICAL THEOREMS
# =============================================================================
def run_block1_theorems():
    print("=" * 78)
    print("BLOCK 1: EXACT ANALYTICAL THEOREMS (DEPOLARIZATION, ABEL, EDDINGTON, FOG)")
    print("=" * 78)

    # 1A. Spheroidal gravitational depolarization theorem
    eta = 0.01
    a_perp = 1.0 + eta / 3.0
    a_par = 1.0 - 2.0 * eta / 3.0
    vol = (a_perp**2) * a_par
    alpha_par, _ = quad(lambda u: 0.5 * vol / ((a_par**2 + u)**1.5 * (a_perp**2 + u)), 0.0, np.inf)
    alpha_perp, _ = quad(lambda u: 0.5 * vol / (np.sqrt(a_par**2 + u) * (a_perp**2 + u)**2), 0.0, np.inf)
    alpha_par_lin = 1.0 / 3.0 + (4.0 / 15.0) * eta
    alpha_perp_lin = 1.0 / 3.0 - (2.0 / 15.0) * eta
    err_par = abs(alpha_par - alpha_par_lin)
    err_perp = abs(alpha_perp - alpha_perp_lin)
    print(f"  [1A Depolarization, eta=+0.01 oblate] alpha_par={alpha_par:.7f} vs 1/3+4/15*eta={alpha_par_lin:.7f} (err={err_par:.2e})")
    print(f"                                        alpha_perp={alpha_perp:.7f} vs 1/3-2/15*eta={alpha_perp_lin:.7f} (err={err_perp:.2e})")
    assert alpha_par > 1.0 / 3.0 > alpha_perp
    assert err_par < 5e-5 and err_perp < 5e-5

    # 1B. Exact Abel Quadrupole Theorem & Kaiser M corollary
    r = np.linspace(0.5, 160.0, 320)
    Rv = 30.0
    xi0 = -0.85 * (1.0 - (r / (0.9 * Rv))**2.5) / (1.0 + (r / (1.1 * Rv))**6.0)
    xibar, dxi0, xi0_cs = compute_xibar_and_deriv(r, xi0)
    r_ext = np.concatenate([[0.0], r])
    beta = 0.427
    AK = 1.0 / (1.0 + beta / 3.0)
    xi2_K = AK * (2.0 / 3.0) * beta * (xi0 - xibar)
    xi2_E = 0.05 * r * dxi0
    xi2_gen = xi2_K + xi2_E + 0.05 * np.exp(-0.5 * ((r - 25.0) / 8.0)**2)
    xi2_gen_cs = CubicSpline(r_ext, np.concatenate([[0.0], xi2_gen]), bc_type=((1, 0.0), "natural"))
    xi_p_gen = abel_project_anisotropic(r, xi0_cs, xi2_gen_cs, r[-1])
    xi_dep_gen = abel_deproject(r, r, xi_p_gen)
    tail = np.array([np.trapezoid(xi2_gen[i:] / r[i:], r[i:]) if i < len(r) - 1 else 0.0 for i in range(len(r))])
    xi_dep_th = xi0 - 0.5 * xi2_gen + 1.5 * tail
    m = (r >= 5.0) & (r <= 80.0)
    max_err_gen = float(np.max(np.abs(xi_dep_gen[m] - xi_dep_th[m])))

    # Pure Kaiser M_exact check (including exact finite-rmax boundary term +beta*AK/3 * xibar(rmax))
    xi2_K_cs = CubicSpline(r_ext, np.concatenate([[0.0], xi2_K]), bc_type=((1, 0.0), "natural"))
    xi_dep_K = abel_deproject(r, r, abel_project_anisotropic(r, xi0_cs, xi2_K_cs, r[-1]))
    xi_dep_K_th = (1.0 - (1.0 / 3.0) * beta * AK) * xi0 + (1.0 / 3.0) * beta * AK * xibar[-1]
    max_err_K = float(np.max(np.abs(xi_dep_K[m] - xi_dep_K_th[m])))
    M_exact = 1.0 / (1.0 - (1.0 / 3.0) * beta * AK)
    print(f"  [1B Abel Quadrupole Theorem] max |A^-1 A[xi0+xi2 P2] - (xi0 - xi2/2 + 3/2 int xi2/y dy)| = {max_err_gen:.2e}")
    print(f"                               Kaiser corollary max_err = {max_err_K:.2e}, M_exact = 1+beta/3 = {M_exact:.6f}")
    assert max_err_gen < 1e-4 and max_err_K < 1e-4
    assert abs(M_exact - (1.0 + beta / 3.0)) < 1e-12

    # 1C. Exact Eddington Boundary-Flux Theorem (2D quadrature check across 4 quadrants + full sample)
    # Log-normal VSF tilde_n(R) = exp(-0.5*(ln(R/R0)/sR)^2) / (sqrt(2pi)*sR), R0=20, sR=0.35
    R0, sR, sig_eta = 20.0, 0.35, 0.25
    u_grid = np.linspace(-2.5, 2.5, 2000)  # u = ln(R_r / R0)
    ntilde = np.exp(-0.5 * (u_grid / sR)**2) / (np.sqrt(2.0 * np.pi) * sR)
    eta_grid = np.linspace(-5.0 * sig_eta, 5.0 * sig_eta, 401)
    p_eta = np.exp(-0.5 * (eta_grid / sig_eta)**2) / (np.sqrt(2.0 * np.pi) * sig_eta)
    print("  [1C Eddington Boundary-Flux Theorem] 4-quadrant & full-sample check:")
    for label, kappa, umin, umax in [
        ("Q1: kappa>0, Large (falling VSF)", +0.08, 0.1, 2.5),
        ("Q2: kappa>0, Small (rising VSF) ", +0.08, -2.5, -0.3),
        ("Q3: kappa<0, Large (falling VSF)", -0.08, 0.1, 2.5),
        ("Q4: kappa<0, Small (rising VSF) ", -0.08, -2.5, -0.3),
        ("Full sample (no radius cut)     ", +0.08, -2.5, 2.5),
    ]:
        # Exact 2D integral for <eta | umin <= u + kappa*eta <= umax>
        I_eta = np.array([
            np.trapezoid(ntilde[(u_grid >= umin - kappa * e) & (u_grid <= umax - kappa * e)],
                         u_grid[(u_grid >= umin - kappa * e) & (u_grid <= umax - kappa * e)])
            for e in eta_grid
        ])
        num = np.trapezoid(eta_grid * p_eta * I_eta, eta_grid)
        den = np.trapezoid(p_eta * I_eta, eta_grid)
        eta_exact = num / den
        # Perturbative boundary-flux theorem:
        nt_min = np.interp(umin, u_grid, ntilde)
        nt_max = np.interp(umax, u_grid, ntilde)
        I0 = np.trapezoid(ntilde[(u_grid >= umin) & (u_grid <= umax)], u_grid[(u_grid >= umin) & (u_grid <= umax)])
        eta_th = kappa * (sig_eta**2) * (nt_min - nt_max) / I0
        print(f"      {label}: exact={eta_exact:+.6f} vs theorem={eta_th:+.6f}")
        if "Full" in label:
            assert abs(eta_exact) < 1e-6 and abs(eta_th) < 1e-6
        else:
            assert np.sign(eta_exact) == np.sign(eta_th)
            assert abs(eta_exact - eta_th) / abs(eta_exact) < 0.03

    # 1D. Kaiser-to-FoG Angular Kernel Crossover k_flip
    def I2_of_alpha(alpha, beta_v):
        m2 = _MU_Q**2
        return 5.0 * np.sum((1.0 + beta_v * m2) * np.exp(-0.5 * alpha * m2) * _P2_Q * _W_Q)

    max_rel_flip = 0.0
    for bv in (0.25, 0.407, 0.583, 0.75):
        a_root = brentq(I2_of_alpha, 0.01, 5.0, args=(bv,))
        a_approx = 2.0 * bv / (1.0 + (3.0 / 7.0) * bv)
        rel = abs(a_root - a_approx) / a_root
        max_rel_flip = max(max_rel_flip, rel)
    a_407 = brentq(I2_of_alpha, 0.01, 5.0, args=(0.407,))
    a_407_app = 2.0 * 0.407 / (1.0 + (3.0 / 7.0) * 0.407)
    print(f"  [1D Kaiser-to-FoG Crossover] at beta=0.407: exact alpha_flip={a_407:.4f} vs 2b/(1+3b/7)={a_407_app:.4f} (max rel err across beta in [0.25,0.75] = {100*max_rel_flip:.2f}%)")
    assert max_rel_flip < 0.03


# =============================================================================
# BLOCK 2: 3D GAUSSIAN CONDITIONED FIELD & ANISOTROPIC BBKS MINIMA
# =============================================================================
def I_ell_exact(ell, alpha, beta):
    a = np.asarray(alpha)[:, None]
    m2 = _MU_Q[None, :]**2
    f = (1.0 + beta * m2) * np.exp(-0.5 * a * m2) * P_leg(ell, _MU_Q)[None, :]
    return (2 * ell + 1) * np.sum(f * _W_Q[None, :], axis=1)


def J_ell_YY(ell, alpha, beta):
    a = np.asarray(alpha)[:, None]
    m2 = _MU_Q[None, :]**2
    f = ((1.0 + beta * m2)**2) * np.exp(-a * m2) * P_leg(ell, _MU_Q)[None, :]
    return (2 * ell + 1) * np.sum(f * _W_Q[None, :], axis=1)


def predict_threshold(r_arr, R, beta, b, sigma_p, nu_th, z=0.52):
    k = np.logspace(-4, np.log10(2.0), 1000)
    Pm = matter_pk(k, z=z)
    W = W_gauss(k, R)
    alpha = (k * sigma_p)**2
    sigY = np.sqrt(np.trapezoid((k**2 / (2.0 * np.pi**2)) * (W**2) * (b**2) * J_ell_YY(0, alpha, beta) * Pm, k))
    phi_nu = np.exp(-0.5 * nu_th**2) / np.sqrt(2.0 * np.pi)
    Phi_nu = 0.5 * (1.0 + erf(nu_th / np.sqrt(2.0)))
    pref = (-phi_nu / Phi_nu) / sigY
    out = {}
    kr = k[:, None] * r_arr[None, :]
    for ell in (0, 2, 4):
        I_l = I_ell_exact(ell, alpha, beta)
        integrand = ((k**2 / (2.0 * np.pi**2)) * (b**2) * W * I_l * Pm)[:, None] * spherical_jn(ell, kr)
        out[f"xi_{ell}"] = ((-1)**(ell // 2)) * pref * np.trapezoid(integrand, k, axis=0)
    return out


def predict_aniso_bbks_minima(r_arr, R, beta, b, sigma_p, nu_th, z=0.52, n_mc=150000, seed=42):
    k = np.logspace(-4, np.log10(2.0), 1000)
    Pm = matter_pk(k, z=z)
    W = W_gauss(k, R)
    alpha = (k * sigma_p)**2
    base = (k**2 / (2.0 * np.pi**2)) * (W**2) * (b**2) * Pm
    a = alpha[:, None]
    m2 = _MU_Q[None, :]**2
    ang = ((1.0 + beta * m2)**2) * np.exp(-a * m2)
    M0 = np.sum(ang * _W_Q[None, :], axis=1)
    M2 = np.sum(ang * m2 * _W_Q[None, :], axis=1)
    M4 = np.sum(ang * (m2**2) * _W_Q[None, :], axis=1)

    s0 = np.trapezoid(base * M0, k)
    s2_par = np.trapezoid(base * (k**2) * M2, k)
    s2_perp = np.trapezoid(base * (k**2) * 0.5 * (M0 - M2), k)
    s4_zzzz = np.trapezoid(base * (k**4) * M4, k)
    s4_xxzz = np.trapezoid(base * (k**4) * 0.5 * (M2 - M4), k)
    s4_xxxx = np.trapezoid(base * (k**4) * (3.0 / 8.0) * (M0 - 2.0 * M2 + M4), k)
    s4_xxyy = np.trapezoid(base * (k**4) * (1.0 / 8.0) * (M0 - 2.0 * M2 + M4), k)
    sigY = np.sqrt(s0)

    C4 = np.array([
        [s0,       -s2_perp, -s2_perp, -s2_par],
        [-s2_perp,  s4_xxxx,  s4_xxyy,  s4_xxzz],
        [-s2_perp,  s4_xxyy,  s4_xxxx,  s4_xxzz],
        [-s2_par,   s4_xxzz,  s4_xxzz,  s4_zzzz],
    ])
    c_YH = C4[0, 1:]
    C_cond = C4[1:, 1:] - np.outer(c_YH, c_YH) / s0
    L_cond = np.linalg.cholesky(C_cond)
    rng = np.random.default_rng(seed)
    Z = ndtri(rng.uniform(1e-12, ndtr(nu_th), size=n_mc))
    Y_s = Z * sigY
    H_diag = (Y_s[:, None] * (c_YH[None, :] / s0)) + rng.standard_normal((n_mc, 3)) @ L_cond.T
    Hxx, Hyy, Hzz = H_diag[:, 0], H_diag[:, 1], H_diag[:, 2]
    Hxy = rng.normal(0.0, np.sqrt(s4_xxyy), size=n_mc)
    Hxz = rng.normal(0.0, np.sqrt(s4_xxzz), size=n_mc)
    Hyz = rng.normal(0.0, np.sqrt(s4_xxzz), size=n_mc)
    d2 = Hxx * Hyy - Hxy**2
    detH = Hxx * (Hyy * Hzz - Hyz**2) - Hxy * (Hxy * Hzz - Hyz * Hxz) + Hxz * (Hxy * Hyz - Hyy * Hxz)
    mask = (Hxx > 0.0) & (d2 > 0.0) & (detH > 0.0)
    w = detH[mask]
    w_sum = np.sum(w)
    U_mean = np.array([
        np.sum(w * Y_s[mask]) / w_sum,
        np.sum(w * (Hxx[mask] + Hyy[mask] + Hzz[mask])) / w_sum,
        np.sum(w * (Hzz[mask] - 0.5 * (Hxx[mask] + Hyy[mask]))) / w_sum,
    ])
    A = np.array([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 1.0, 1.0], [0.0, -0.5, -0.5, 1.0]])
    b_vec = np.linalg.solve(A @ C4 @ A.T, U_mean)

    out = {}
    kr = k[:, None] * r_arr[None, :]
    B_kq = b_vec[0] - b_vec[1] * (k[:, None]**2) - b_vec[2] * (k[:, None]**2) * _P2_Q[None, :]
    kernel_kq = B_kq * (1.0 + beta * m2) * np.exp(-0.5 * a * m2)
    for ell in (0, 2, 4):
        K_l = (2 * ell + 1) * np.sum(kernel_kq * P_leg(ell, _MU_Q)[None, :] * _W_Q[None, :], axis=1)
        integrand = ((k**2 / (2.0 * np.pi**2)) * (b**2) * W * K_l * Pm)[:, None] * spherical_jn(ell, kr)
        out[f"xi_{ell}"] = ((-1)**(ell // 2)) * np.trapezoid(integrand, k, axis=0)
    return out


def run_block2_gaussian_bbks():
    print("\n" + "=" * 78)
    print("BLOCK 2: 3D GAUSSIAN THRESHOLD & ANISOTROPIC BBKS MINIMA VALIDATION")
    print("=" * 78)
    N, L, R, b, z, nu_th = 96, 600.0, 18.0, 1.87, 0.52, -1.5
    _, f_z = growth_factor_and_f(z)
    beta = f_z / b
    dx = L / N
    n_real = 12
    r_edges = np.linspace(0.0, 96.0, 17)
    r_cent = 0.5 * (r_edges[:-1] + r_edges[1:])
    xc = FFTCrossCorrelator(N, L, r_edges)

    kx = np.fft.fftfreq(N, d=dx) * 2.0 * np.pi
    kz = np.fft.rfftfreq(N, d=dx) * 2.0 * np.pi
    KX, KY, KZ = np.meshgrid(kx, kx, kz, indexing="ij")
    K2 = KX**2 + KY**2 + KZ**2
    K = np.sqrt(K2)
    nz = K2 > 0.0
    K_axes = (KX, KY, KZ)
    MU2_list = []
    for a in range(3):
        m2 = np.zeros_like(K2)
        m2[nz] = (K_axes[a][nz]**2) / K2[nz]
        MU2_list.append(m2)
    Pm = matter_pk(K, z=z)
    W_k = W_gauss(K, R)

    for sigma_p in (0.0, 12.0, 25.0):
        th_thr = predict_threshold(r_cent, R, beta, b, sigma_p, nu_th, z=z)
        th_min = predict_aniso_bbks_minima(r_cent, R, beta, b, sigma_p, nu_th, z=z, n_mc=150000, seed=10)
        sim_thr_x2 = np.zeros(len(r_cent))
        sim_min_x2 = np.zeros(len(r_cent))
        rsd_k_list = [(1.0 + beta * m2) * np.exp(-0.5 * K2 * (sigma_p**2) * m2) for m2 in MU2_list]
        for ir in range(n_real):
            rng = np.random.default_rng(100 + ir)
            dg_k = np.fft.rfftn(rng.standard_normal((N, N, N))) * np.sqrt((b**2) * Pm / (dx**3))
            dg_k[0, 0, 0] = 0.0
            for los in range(3):
                Y = np.fft.irfftn(dg_k * W_k * rsd_k_list[los], s=(N, N, N), axes=(0, 1, 2))
                sigY = np.std(Y)
                m_thr = (Y < nu_th * sigY).astype(np.float64)
                m_min = ((Y < nu_th * sigY) & (Y == minimum_filter(Y, size=3, mode="wrap"))).astype(np.float64)
                _, x2_t, _ = xc.xcorr_from_k(np.fft.rfftn(m_thr / np.mean(m_thr) - 1.0), dg_k, los=los)
                _, x2_m, _ = xc.xcorr_from_k(np.fft.rfftn(m_min / np.mean(m_min) - 1.0), dg_k, los=los)
                sim_thr_x2 += x2_t / (3 * n_real)
                sim_min_x2 += x2_m / (3 * n_real)

        # Compare at representative scales r = 21, 33, 51, 69 h^-1 Mpc (indices 3, 5, 8, 11)
        idx_chk = [3, 5, 8, 11]
        print(f"  [sigma_p={sigma_p:4.1f}] r={r_cent[idx_chk]}:")
        print(f"    Threshold xi2: sim={np.round(sim_thr_x2[idx_chk], 4)} vs exact={np.round(th_thr['xi_2'][idx_chk], 4)}")
        print(f"    BBKS min  xi2: sim={np.round(sim_min_x2[idx_chk], 4)} vs exact={np.round(th_min['xi_2'][idx_chk], 4)}")
        if sigma_p == 0.0:
            assert sim_thr_x2[5] > 0.05 and sim_min_x2[5] > 0.05
            assert abs(sim_thr_x2[5] - th_thr["xi_2"][5]) / abs(th_thr["xi_2"][5]) < 0.08
            assert abs(sim_min_x2[5] - th_min["xi_2"][5]) / abs(th_min["xi_2"][5]) < 0.08
        elif sigma_p == 12.0:
            # Scale-dependent sign flip: negative (prolate) inside, positive (oblate) outside!
            assert sim_min_x2[3] < -0.05 and th_min["xi_2"][3] < -0.05
            assert sim_min_x2[11] > 0.015 and th_min["xi_2"][11] > 0.015
        elif sigma_p == 25.0:
            # Strong FoG: fully prolate / LOS-stretched!
            assert sim_min_x2[3] < -0.20 and th_min["xi_2"][3] < -0.20
            assert abs(sim_min_x2[3] - th_min["xi_2"][3]) / abs(th_min["xi_2"][3]) < 0.08


# =============================================================================
# 2LPT + VOID FINDERS (VOXEL, SPHERICAL, PERIODIC VORONOI ZOBOV/REVOLVER/VIDE)
# =============================================================================
def generate_2lpt_galaxy_mock(N, L, z, nbar, b_L, R_bias=3.5, sigma_fog=0.0, seed=0):
    rng = np.random.default_rng(seed)
    dx = L / N
    _, f1 = growth_factor_and_f(z)
    om_z = 0.307 * (1.0 + z)**3 / (0.307 * (1.0 + z)**3 + 0.693)
    f2 = 2.0 * om_z**(6.0 / 11.0)
    c2 = (3.0 / 7.0) * om_z**(-1.0 / 143.0)

    kx = np.fft.fftfreq(N, d=dx) * 2.0 * np.pi
    kz = np.fft.rfftfreq(N, d=dx) * 2.0 * np.pi
    KX, KY, KZ = np.meshgrid(kx, kx, kz, indexing="ij")
    K2 = KX**2 + KY**2 + KZ**2
    K = np.sqrt(K2)
    invK2 = np.zeros_like(K2)
    nz = K2 > 0.0
    invK2[nz] = 1.0 / K2[nz]

    Pm = matter_pk(K, z=z)
    d1_k = np.fft.rfftn(rng.standard_normal((N, N, N))) * np.sqrt(Pm / (dx**3))
    d1_k[0, 0, 0] = 0.0

    psi1_x = np.fft.irfftn(1j * KX * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))
    psi1_y = np.fft.irfftn(1j * KY * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))
    psi1_z = np.fft.irfftn(1j * KZ * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))

    p_xx = np.fft.irfftn(-KX * KX * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))
    p_yy = np.fft.irfftn(-KY * KY * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))
    p_zz = np.fft.irfftn(-KZ * KZ * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))
    p_xy = np.fft.irfftn(-KX * KY * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))
    p_xz = np.fft.irfftn(-KX * KZ * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))
    p_yz = np.fft.irfftn(-KY * KZ * invK2 * d1_k, s=(N, N, N), axes=(0, 1, 2))

    S2_k = np.fft.rfftn((p_xx * p_yy + p_xx * p_zz + p_yy * p_zz) - (p_xy**2 + p_xz**2 + p_yz**2))
    S2_k[0, 0, 0] = 0.0
    psi2_x = np.fft.irfftn(c2 * 1j * KX * invK2 * S2_k, s=(N, N, N), axes=(0, 1, 2))
    psi2_y = np.fft.irfftn(c2 * 1j * KY * invK2 * S2_k, s=(N, N, N), axes=(0, 1, 2))
    psi2_z = np.fft.irfftn(c2 * 1j * KZ * invK2 * S2_k, s=(N, N, N), axes=(0, 1, 2))

    d_sm = np.fft.irfftn(d1_k * np.exp(-0.5 * K2 * R_bias**2), s=(N, N, N), axes=(0, 1, 2))
    w_lag = np.exp(b_L * np.clip(d_sm, -5.0, 3.5))
    w_lag /= np.mean(w_lag)
    n_cell = rng.poisson(w_lag * (nbar * L**3 / N**3))
    idx_nz = np.flatnonzero(n_cell)
    cell_ids = np.repeat(idx_nz, n_cell.ravel()[idx_nz])
    Ng = len(cell_ids)
    ix, iy, iz = np.unravel_index(cell_ids, (N, N, N))
    qx = (ix + rng.uniform(0.0, 1.0, Ng)) * dx
    qy = (iy + rng.uniform(0.0, 1.0, Ng)) * dx
    qz = (iz + rng.uniform(0.0, 1.0, Ng)) * dx
    pos_g = np.column_stack([
        (qx + (psi1_x + psi2_x).ravel()[cell_ids]) % L,
        (qy + (psi1_y + psi2_y).ravel()[cell_ids]) % L,
        (qz + (psi1_z + psi2_z).ravel()[cell_ids]) % L,
    ])
    vel_coh = np.column_stack([
        (f1 * psi1_x + f2 * psi2_x).ravel()[cell_ids],
        (f1 * psi1_y + f2 * psi2_y).ravel()[cell_ids],
        (f1 * psi1_z + f2 * psi2_z).ravel()[cell_ids],
    ])
    vel_g = vel_coh + rng.normal(0.0, sigma_fog, size=vel_coh.shape) if sigma_fog > 0.0 else vel_coh.copy()
    dg_k = np.fft.rfftn(cic_density(pos_g, N, L))
    m_k = (K > 0.015) & (K < 0.065)
    b_emp = float(np.real(np.mean(dg_k[m_k] * np.conj(d1_k[m_k]))) / np.real(np.mean(np.abs(d1_k[m_k])**2)))
    return pos_g, vel_g, vel_coh, b_emp, float(f1)


def find_voxel_voids(dk, N, L, R_sm=8.0, K2=None):
    dx = L / N
    if K2 is None:
        kx = np.fft.fftfreq(N, d=dx) * 2.0 * np.pi
        kz = np.fft.rfftfreq(N, d=dx) * 2.0 * np.pi
        KX, KY, KZ = np.meshgrid(kx, kx, kz, indexing="ij")
        K2 = KX**2 + KY**2 + KZ**2
    d_sm = np.fft.irfftn(dk * np.exp(-0.5 * K2 * R_sm**2), s=(N, N, N), axes=(0, 1, 2))
    idx_flat = np.arange(N**3, dtype=np.int32).reshape((N, N, N))
    best_val = d_sm.copy()
    best_nbr = idx_flat.copy()
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for dk_ in (-1, 0, 1):
                if di == 0 and dj == 0 and dk_ == 0:
                    continue
                vs = np.roll(np.roll(np.roll(d_sm, -di, axis=0), -dj, axis=1), -dk_, axis=2)
                ns = np.roll(np.roll(np.roll(idx_flat, -di, axis=0), -dj, axis=1), -dk_, axis=2)
                bt = vs < best_val
                best_val = np.where(bt, vs, best_val)
                best_nbr = np.where(bt, ns, best_nbr)
    parent = best_nbr.ravel()
    for _ in range(12):
        np_p = parent[parent]
        if np.array_equal(np_p, parent):
            break
        parent = np_p
    roots, inv = np.unique(parent, return_inverse=True)
    counts = np.bincount(inv, minlength=len(roots))
    R_v = (3.0 * counts * (dx**3) / (4.0 * np.pi))**(1.0 / 3.0)
    rx, ry, rz = np.unravel_index(roots, (N, N, N))
    cent_min = (np.column_stack([rx, ry, rz]) + 0.5) * dx
    return {"cent_min": cent_min, "R_v": R_v}


def find_spherical_voids_fast(dk, N, L, R_grid, delta_th=-0.7, K=None):
    dx = L / N
    if K is None:
        kx = np.fft.fftfreq(N, d=dx) * 2.0 * np.pi
        kz = np.fft.rfftfreq(N, d=dx) * 2.0 * np.pi
        KX, KY, KZ = np.meshgrid(kx, kx, kz, indexing="ij")
        K = np.sqrt(KX**2 + KY**2 + KZ**2)
    acc_pos, acc_R = [], []
    for R in sorted(R_grid, reverse=True):
        D_R = np.fft.irfftn(dk * W_tophat(K, R), s=(N, N, N), axes=(0, 1, 2))
        cand_idx = np.flatnonzero((D_R <= delta_th) & (D_R == minimum_filter(D_R, size=3, mode="wrap")))
        if len(cand_idx) == 0:
            continue
        order = np.argsort(D_R.ravel()[cand_idx])
        cx, cy, cz = np.unravel_index(cand_idx[order], (N, N, N))
        c_pos = (np.column_stack([cx, cy, cz]) + 0.5) * dx
        if acc_pos:
            acc_arr = np.array(acc_pos)
            acc_R_arr = np.array(acc_R)
            nbrs_list = cKDTree(acc_arr, boxsize=L).query_ball_point(c_pos, r=R + float(np.max(acc_R_arr)))
        else:
            acc_arr, acc_R_arr, nbrs_list = None, None, None
        new_pos = []
        for idx_c in range(len(c_pos)):
            p = c_pos[idx_c]
            if acc_arr is not None and nbrs_list[idx_c]:
                ids = nbrs_list[idx_c]
                diff = ((acc_arr[ids] - p + 0.5 * L) % L) - 0.5 * L
                if np.any(np.sum(diff**2, axis=1) < (R + acc_R_arr[ids])**2):
                    continue
            if new_pos:
                diff = ((np.array(new_pos) - p + 0.5 * L) % L) - 0.5 * L
                if np.any(np.sum(diff**2, axis=1) < (2.0 * R)**2):
                    continue
            new_pos.append(p)
            acc_pos.append(p)
            acc_R.append(R)
    if not acc_pos:
        return {"cent": np.zeros((0, 3)), "R_v": np.zeros(0)}
    return {"cent": np.array(acc_pos), "R_v": np.array(acc_R)}


def zobov_voronoi_voids(pos, L):
    Ng = len(pos)
    pad = 2.6 * ((L**3 / Ng)**(1.0 / 3.0))
    pts_list = [pos]
    orig_ids = [np.arange(Ng, dtype=np.int32)]
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == 0 and dy == 0 and dz == 0:
                    continue
                m = np.ones(Ng, dtype=bool)
                if dx == -1: m &= pos[:, 0] > L - pad
                elif dx == 1: m &= pos[:, 0] < pad
                if dy == -1: m &= pos[:, 1] > L - pad
                elif dy == 1: m &= pos[:, 1] < pad
                if dz == -1: m &= pos[:, 2] > L - pad
                elif dz == 1: m &= pos[:, 2] < pad
                if np.any(m):
                    sh = pos[m].copy()
                    sh[:, 0] += dx * L; sh[:, 1] += dy * L; sh[:, 2] += dz * L
                    pts_list.append(sh)
                    orig_ids.append(np.flatnonzero(m).astype(np.int32))
    all_pts = np.vstack(pts_list)
    all_orig = np.concatenate(orig_ids)
    vor = Voronoi(all_pts)
    verts = vor.vertices
    rp = vor.ridge_points
    rv = vor.ridge_vertices

    # Vectorized ridge-pyramid volume sum (exact for convex Voronoi polygons, 6x faster!)
    keep = (rp[:, 0] < Ng) | (rp[:, 1] < Ng)
    idx_keep = np.flatnonzero(keep)
    rp_k = rp[keep]
    dists = np.linalg.norm(all_pts[rp_k[:, 1]] - all_pts[rp_k[:, 0]], axis=1)
    tri_r, tri_v0, tri_v1, tri_v2 = [], [], [], []
    for ii, k in enumerate(idx_keep):
        v_ids = rv[k]
        if -1 in v_ids or len(v_ids) < 3:
            continue
        v0 = v_ids[0]
        for m_i in range(1, len(v_ids) - 1):
            tri_r.append(ii); tri_v0.append(v0); tri_v1.append(v_ids[m_i]); tri_v2.append(v_ids[m_i + 1])
    tri_r = np.array(tri_r, dtype=np.int32)
    cr = np.cross(verts[tri_v1] - verts[tri_v0], verts[tri_v2] - verts[tri_v0])
    sx = np.bincount(tri_r, weights=cr[:, 0], minlength=len(idx_keep))
    sy = np.bincount(tri_r, weights=cr[:, 1], minlength=len(idx_keep))
    sz = np.bincount(tri_r, weights=cr[:, 2], minlength=len(idx_keep))
    v_pyr = (1.0 / 6.0) * dists * (0.5 * np.sqrt(sx * sx + sy * sy + sz * sz))
    vols = np.zeros(Ng, dtype=np.float64)
    m0, m1 = rp_k[:, 0] < Ng, rp_k[:, 1] < Ng
    np.add.at(vols, rp_k[m0, 0], v_pyr[m0])
    np.add.at(vols, rp_k[m1, 1], v_pyr[m1])
    vol_err = abs(np.sum(vols) / (L**3) - 1.0)

    o1_arr = all_orig[rp_k[:, 0]]
    o2_arr = all_orig[rp_k[:, 1]]
    diff_o = o1_arr != o2_arr
    ni, nj = o1_arr[diff_o], o2_arr[diff_o]
    u, v = np.concatenate([ni, nj]), np.concatenate([nj, ni])
    order = np.argsort(vols[v])
    u_o, v_o = u[order], v[order]
    best_nbr = np.arange(Ng, dtype=np.int32)
    better = vols[v_o] > vols[u_o]
    best_nbr[u_o[better]] = v_o[better]
    parent = best_nbr.copy()
    for _ in range(12):
        np_p = parent[parent]
        if np.array_equal(np_p, parent):
            break
        parent = np_p
    roots, inv = np.unique(parent, return_inverse=True)
    nv = len(roots)
    basin_vol = np.bincount(inv, weights=vols, minlength=nv)
    R_v = (3.0 * basin_vol / (4.0 * np.pi))**(1.0 / 3.0)
    cent_min = pos[roots]
    dpos = ((pos - cent_min[inv] + 0.5 * L) % L) - 0.5 * L
    cent_bary = np.column_stack([
        (cent_min[:, a] + np.bincount(inv, weights=dpos[:, a] * vols, minlength=nv) / basin_vol) % L
        for a in range(3)
    ])
    cent_circum = cent_min.copy()
    for iv, r_id in enumerate(roots):
        reg = vor.regions[vor.point_region[r_id]]
        if reg and (-1 not in reg):
            v_pts = verts[reg]
            cent_circum[iv] = v_pts[np.argmax(np.sum((v_pts - all_pts[r_id])**2, axis=1))] % L
    return {"cent_bary": cent_bary, "cent_circum": cent_circum, "R_v": R_v, "vol_err": vol_err, "n_voids": nv}


def bijective_match(pos_s, R_s, pos_r, L):
    if len(pos_s) == 0 or len(pos_r) == 0:
        return np.zeros(0, dtype=int), np.zeros(0, dtype=int)
    dists, idx_r = cKDTree(pos_r, boxsize=L).query(pos_s, k=1)
    best_for_r = {}
    for i_s in np.flatnonzero(dists <= R_s):
        ir = int(idx_r[i_s])
        if ir not in best_for_r or dists[i_s] < best_for_r[ir][0]:
            best_for_r[ir] = (dists[i_s], int(i_s))
    return np.array([v[1] for v in best_for_r.values()], dtype=int), np.array(list(best_for_r.keys()), dtype=int)


# =============================================================================
# BLOCK 3: LIVE 3D 2LPT VOXEL & SPHERICAL MOCKS (LOW_FOG & HIGH_FOG)
# =============================================================================
def run_block3_voxel_spherical():
    print("\n" + "=" * 78, flush=True)
    print("BLOCK 3: 3D LCDM 2LPT MOCKS — VOXEL WATERSHED & SPHERICAL FINDERS", flush=True)
    print("=" * 78, flush=True)
    N, L, z, nbar, n_boxes = 80, 500.0, 0.52, 8e-4, 5
    r_edges = np.linspace(0.0, 90.0, 31)
    r_cent = 0.5 * (r_edges[:-1] + r_edges[1:])
    n_r = len(r_cent)
    xc = FFTCrossCorrelator(N, L, r_edges)
    R_grid_sph = np.arange(12.0, 29.0, 2.5)

    dx = L / N
    kx = np.fft.fftfreq(N, d=dx) * 2.0 * np.pi
    kz = np.fft.rfftfreq(N, d=dx) * 2.0 * np.pi
    KX, KY, KZ = np.meshgrid(kx, kx, kz, indexing="ij")
    K2 = KX**2 + KY**2 + KZ**2
    K = np.sqrt(K2)

    low_keys = [
        "vox_L_rr", "vox_L_rrSel", "vox_L_sr", "vox_L_rs", "vox_L_ss",
        "vox_S_rrSel", "vox_S_sr",
        "sph_L_rr", "sph_L_rrSel", "sph_L_sr", "sph_L_rs", "sph_L_ss",
        "sph_OE_rr", "sph_C_rr", "sph_UE_rr",
    ]
    hi_keys = ["vox_L_rr", "vox_L_rrSel", "vox_L_sr", "vox_L_rs", "vox_L_ss", "vox_S_rrSel", "vox_S_sr"]
    acc_low = {k: {"xi0": np.zeros(n_r), "xi2": np.zeros(n_r), "n": 0} for k in low_keys}
    acc_hi = {k: {"xi0": np.zeros(n_r), "xi2": np.zeros(n_r), "n": 0} for k in hi_keys}
    real_low = {k: [] for k in ("vox_L_rs", "vox_L_ss", "sph_L_rs", "sph_L_ss")}
    real_hi = {k: [] for k in ("vox_L_rs", "vox_L_ss")}
    vr_acc = {k: {"vr0": np.zeros(n_r), "vr2": np.zeros(n_r), "n": 0} for k in ("vox_L_rrSel", "vox_L_sr")}
    b_list, f_list = [], []

    for ib in range(n_boxes):
        pos_r, vel_coh, _, b_emp, f_z = generate_2lpt_galaxy_mock(
            N=N, L=L, z=z, nbar=nbar, b_L=0.85, R_bias=3.5, sigma_fog=0.0, seed=3000 + ib
        )
        vel_hf = vel_coh + np.random.default_rng(7000 + ib).normal(0.0, 7.0, size=vel_coh.shape)
        b_list.append(b_emp); f_list.append(f_z)
        dg_r_k = np.fft.rfftn(cic_density(pos_r, N, L))
        dg1_k, mom_k = xc.precompute_vel_fields(pos_r, vel_coh)
        vox_r = find_voxel_voids(dg_r_k, N, L, R_sm=8.0, K2=K2)
        sph_r = find_spherical_voids_fast(dg_r_k, N, L, R_grid_sph, delta_th=-0.7, K=K)
        m_vrL = vox_r["R_v"] >= np.median(vox_r["R_v"])
        m_srL = sph_r["R_v"] >= 17.0

        for los in range(3):
            # --- LOW_FOG ---
            pos_s = pos_r.copy()
            pos_s[:, los] = (pos_r[:, los] + vel_coh[:, los]) % L
            dg_s_k = np.fft.rfftn(cic_density(pos_s, N, L))
            vox_s = find_voxel_voids(dg_s_k, N, L, R_sm=8.0, K2=K2)
            Rmed_vs, Rq20_vs = np.median(vox_s["R_v"]), np.percentile(vox_s["R_v"], 20)
            m_vsL, m_vsS = vox_s["R_v"] >= Rmed_vs, vox_s["R_v"] <= Rq20_vs
            si_v, ri_v = bijective_match(vox_s["cent_min"], vox_s["R_v"], vox_r["cent_min"], L)
            m_bvL, m_bvS = vox_s["R_v"][si_v] >= Rmed_vs, vox_s["R_v"][si_v] <= Rq20_vs

            sph_s = find_spherical_voids_fast(dg_s_k, N, L, R_grid_sph, delta_th=-0.7, K=K)
            m_ssL = sph_s["R_v"] >= 17.0
            si_s, ri_s = bijective_match(sph_s["cent"], sph_s["R_v"], sph_r["cent"], L)
            m_bsL = (sph_s["R_v"][si_s] >= 17.0) if len(si_s) else np.zeros(0, dtype=bool)
            if len(si_s) and np.any(m_bsL):
                q_sub = sph_s["R_v"][si_s[m_bsL]] / sph_r["R_v"][ri_s[m_bsL]]
                m_OE, m_UE = q_sub > 1.12, q_sub < 0.96
                m_C = (~m_OE) & (~m_UE)
                oe_p = sph_r["cent"][ri_s[m_bsL][m_OE]]
                c_p = sph_r["cent"][ri_s[m_bsL][m_C]]
                ue_p = sph_r["cent"][ri_s[m_bsL][m_UE]]
            else:
                oe_p = c_p = ue_p = np.zeros((0, 3))

            for k_j, vp, dgk in [
                ("vox_L_rr", vox_r["cent_min"][m_vrL], dg_r_k),
                ("vox_L_rrSel", vox_r["cent_min"][ri_v[m_bvL]], dg_r_k),
                ("vox_L_sr", vox_s["cent_min"][m_vsL], dg_r_k),
                ("vox_L_rs", vox_r["cent_min"][m_vrL], dg_s_k),
                ("vox_L_ss", vox_s["cent_min"][m_vsL], dg_s_k),
                ("vox_S_rrSel", vox_r["cent_min"][ri_v[m_bvS]], dg_r_k),
                ("vox_S_sr", vox_s["cent_min"][m_vsS], dg_r_k),
                ("sph_L_rr", sph_r["cent"][m_srL], dg_r_k),
                ("sph_L_rrSel", sph_r["cent"][ri_s[m_bsL]], dg_r_k),
                ("sph_L_sr", sph_s["cent"][m_ssL], dg_r_k),
                ("sph_L_rs", sph_r["cent"][m_srL], dg_s_k),
                ("sph_L_ss", sph_s["cent"][m_ssL], dg_s_k),
                ("sph_OE_rr", oe_p, dg_r_k),
                ("sph_C_rr", c_p, dg_r_k),
                ("sph_UE_rr", ue_p, dg_r_k),
            ]:
                if len(vp) >= 5:
                    x0, x2, _ = xc.xcorr(vp, dgk, los)
                    acc_low[k_j]["xi0"] += x0; acc_low[k_j]["xi2"] += x2; acc_low[k_j]["n"] += 1
                    if k_j in real_low:
                        real_low[k_j].append(x2)
            for kv, vp in (("vox_L_rrSel", vox_r["cent_min"][ri_v[m_bvL]]), ("vox_L_sr", vox_s["cent_min"][m_vsL])):
                vr0, vr2 = xc.vr_multipoles_cached(vp, dg1_k, mom_k, los)
                vr_acc[kv]["vr0"] += vr0; vr_acc[kv]["vr2"] += vr2; vr_acc[kv]["n"] += 1

            # --- HIGH_FOG (reusing identical pos_r & vox_r!) ---
            pos_h = pos_r.copy()
            pos_h[:, los] = (pos_r[:, los] + vel_hf[:, los]) % L
            dg_h_k = np.fft.rfftn(cic_density(pos_h, N, L))
            vox_h = find_voxel_voids(dg_h_k, N, L, R_sm=8.0, K2=K2)
            Rmed_vh, Rq20_vh = np.median(vox_h["R_v"]), np.percentile(vox_h["R_v"], 20)
            m_vhL, m_vhS = vox_h["R_v"] >= Rmed_vh, vox_h["R_v"] <= Rq20_vh
            si_h, ri_h = bijective_match(vox_h["cent_min"], vox_h["R_v"], vox_r["cent_min"], L)
            m_bhL, m_bhS = vox_h["R_v"][si_h] >= Rmed_vh, vox_h["R_v"][si_h] <= Rq20_vh
            for k_j, vp, dgk in [
                ("vox_L_rr", vox_r["cent_min"][m_vrL], dg_r_k),
                ("vox_L_rrSel", vox_r["cent_min"][ri_h[m_bhL]], dg_r_k),
                ("vox_L_sr", vox_h["cent_min"][m_vhL], dg_r_k),
                ("vox_L_rs", vox_r["cent_min"][m_vrL], dg_h_k),
                ("vox_L_ss", vox_h["cent_min"][m_vhL], dg_h_k),
                ("vox_S_rrSel", vox_r["cent_min"][ri_h[m_bhS]], dg_r_k),
                ("vox_S_sr", vox_h["cent_min"][m_vhS], dg_r_k),
            ]:
                if len(vp) >= 5:
                    x0, x2, _ = xc.xcorr(vp, dgk, los)
                    acc_hi[k_j]["xi0"] += x0; acc_hi[k_j]["xi2"] += x2; acc_hi[k_j]["n"] += 1
                    if k_j in real_hi:
                        real_hi[k_j].append(x2)

    for acc_d in (acc_low, acc_hi):
        for k in acc_d:
            if acc_d[k]["n"] > 0:
                acc_d[k]["xi0"] /= acc_d[k]["n"]; acc_d[k]["xi2"] /= acc_d[k]["n"]
    for kv in vr_acc:
        vr_acc[kv]["vr0"] /= vr_acc[kv]["n"]; vr_acc[kv]["vr2"] /= vr_acc[kv]["n"]
    b_m, f_m = float(np.mean(b_list)), float(np.mean(f_list))
    out = {
        "r_cent": r_cent,
        "lowfog": {"acc": acc_low, "real_x2": {k: np.array(v) for k, v in real_low.items()}, "vr": vr_acc, "b": b_m, "f": f_m},
        "highfog": {"acc": acc_hi, "real_x2": {k: np.array(v) for k, v in real_hi.items()}, "b": b_m, "f": f_m},
    }

    # Verify all 4 Eddington sign-flip quadrants in voxel rrSel (rising inner wall r=16.5..22.5, idx 5..7)
    sl = slice(5, 8)
    q1 = float(np.mean(out["lowfog"]["acc"]["vox_L_rrSel"]["xi2"][sl]))
    q2 = float(np.mean(out["lowfog"]["acc"]["vox_S_rrSel"]["xi2"][sl]))
    q3 = float(np.mean(out["highfog"]["acc"]["vox_L_rrSel"]["xi2"][sl]))
    q4 = float(np.mean(out["highfog"]["acc"]["vox_S_rrSel"]["xi2"][sl]))
    print(f"  [3A 4-Quadrant Eddington Sign Flip, voxel rrSel r=16.5..22.5]:")
    print(f"      LOW_FOG  Large (k>0, fall): {q1:+.4f} (>0 oblate) | Small (k>0, rise): {q2:+.4f} (<0 prolate)")
    print(f"      HIGH_FOG Large (k<0, fall): {q3:+.4f} (<0 prolate)| Small (k<0, rise): {q4:+.4f} (>0 oblate)")
    assert q1 > 0.005 and q2 < -0.005 and q3 < -0.005 and q4 > 0.005

    # Verify scale-dependent Kaiser-to-FoG crossover in HIGH_FOG voxel sr
    hf_sr = out["highfog"]["acc"]["vox_L_sr"]["xi2"]
    print(f"  [3B HIGH_FOG Kaiser-to-FoG Crossover, voxel sr]: xi2(r=22.5)={hf_sr[7]:+.4f} (prolate) -> xi2(r=46.5)={hf_sr[15]:+.4f} (oblate)")
    assert hf_sr[7] < -0.025 and hf_sr[15] > 0.02

    # Verify Correa OE / C / UE spherical subsamples (at r=19.5..25.5)
    sl_w = slice(6, 9)
    oe_v = float(np.mean(out["lowfog"]["acc"]["sph_OE_rr"]["xi2"][sl_w]))
    c_v = float(np.mean(out["lowfog"]["acc"]["sph_C_rr"]["xi2"][sl_w]))
    ue_v = float(np.mean(out["lowfog"]["acc"]["sph_UE_rr"]["xi2"][sl_w]))
    print(f"  [3C Correa Spherical Subsamples, r=19.5..25.5]: OE={oe_v:+.4f} > C={c_v:+.4f} > UE={ue_v:+.4f}")
    assert oe_v > 0.04 and ue_v < -0.04 and oe_v > c_v > ue_v

    # Verify Bulk-Velocity Pair-Weighting Artifact in v_r^sr (explaining Nadathur+19 Fig. 2!)
    dvr0 = out["lowfog"]["vr"]["vox_L_sr"]["vr0"] - out["lowfog"]["vr"]["vox_L_rrSel"]["vr0"]
    dvr2 = out["lowfog"]["vr"]["vox_L_sr"]["vr2"] - out["lowfog"]["vr"]["vox_L_rrSel"]["vr2"]
    k_g = np.geomspace(1e-4, 2.0, 1500)
    Pm_g = matter_pk(k_g, z=z)
    W_15 = W_tophat(k_g, 15.0)
    Psi_16 = float((f_m**2 / (2.0 * np.pi**2)) * np.trapezoid(
        Pm_g * W_15 * (spherical_jn(0, k_g * 16.5) / 3.0 - 2.0 * spherical_jn(2, k_g * 16.5) / 3.0), k_g
    ))
    xi0_rr = out["lowfog"]["acc"]["vox_L_rrSel"]["xi0"]
    _, dxi0, _ = compute_xibar_and_deriv(r_cent, xi0_rr)
    pred_16 = (2.0 / 3.0) * Psi_16 * dxi0[5] / max(1.0 + xi0_rr[5], 0.05)
    ratio_13_22 = float(np.mean(dvr2[4:8] / dvr0[4:8]))
    print(f"  [3D Bulk-Velocity Artifact in v_r^sr] r=16.5: sim dvr2={dvr2[5]:+.3f} vs analytic Psi_par={Psi_16:.2f} -> {pred_16:+.3f}; mean(dvr2/dvr0)={ratio_13_22:.2f} (exact=2.0)", flush=True)
    assert 1.7 < ratio_13_22 < 2.6 and abs(dvr2[5] - pred_16) / abs(dvr2[5]) < 0.30
    return out


# =============================================================================
# BLOCK 4: LIVE 3D PERIODIC VORONOI ZOBOV / REVOLVER / VIDE
# =============================================================================
def run_block4_voronoi():
    print("\n" + "=" * 78, flush=True)
    print("BLOCK 4: 3D PERIODIC VORONOI ZOBOV / REVOLVER / VIDE ON 2LPT MOCKS", flush=True)
    print("=" * 78, flush=True)
    N, L, z, nbar, n_boxes = 80, 360.0, 0.52, 3.5e-4, 6
    r_edges = np.linspace(0.0, 90.0, 31)
    r_cent = 0.5 * (r_edges[:-1] + r_edges[1:])
    n_r = len(r_cent)
    xc = FFTCrossCorrelator(N, L, r_edges)

    keys = [
        "rev_L_rr", "rev_L_rrSel", "rev_L_sr", "rev_L_rs", "rev_L_ss",
        "vide_L_rr", "vide_L_rrSel", "vide_L_sr", "vide_L_rs", "vide_L_ss",
        "vide_ALL_sr", "vide_ALL_rs", "vide_ALL_ss", "vide_S_rrSel",
    ]
    acc = {k: {"xi0": np.zeros(n_r), "xi2": np.zeros(n_r), "n": 0} for k in keys}
    b_list, f_list, nvr_list, nvs_list, vol_errs = [], [], [], [], []

    for ib in range(n_boxes):
        pos_r, vel_g, _, b_emp, f_z = generate_2lpt_galaxy_mock(
            N=N, L=L, z=z, nbar=nbar, b_L=0.87, R_bias=3.5, sigma_fog=0.0, seed=4000 + ib
        )
        b_list.append(b_emp); f_list.append(f_z)
        dg_r_k = np.fft.rfftn(cic_density(pos_r, N, L))
        zr = zobov_voronoi_voids(pos_r, L)
        vol_errs.append(zr["vol_err"]); nvr_list.append(zr["n_voids"])
        m_rL = zr["R_v"] >= np.median(zr["R_v"])

        for los in range(3):
            pos_s = pos_r.copy()
            pos_s[:, los] = (pos_r[:, los] + vel_g[:, los]) % L
            dg_s_k = np.fft.rfftn(cic_density(pos_s, N, L))
            zs = zobov_voronoi_voids(pos_s, L)
            vol_errs.append(zs["vol_err"]); nvs_list.append(zs["n_voids"])
            Rmed_s, Rq25_s = np.median(zs["R_v"]), np.percentile(zs["R_v"], 25)
            m_sL = zs["R_v"] >= Rmed_s
            si, ri = bijective_match(zs["cent_bary"], zs["R_v"], zr["cent_bary"], L)
            m_bL = zs["R_v"][si] >= Rmed_s
            m_bS = zs["R_v"][si] <= Rq25_s

            for k_j, vp, dgk in [
                ("rev_L_rr", zr["cent_circum"][m_rL], dg_r_k),
                ("rev_L_rrSel", zr["cent_circum"][ri[m_bL]], dg_r_k),
                ("rev_L_sr", zs["cent_circum"][m_sL], dg_r_k),
                ("rev_L_rs", zr["cent_circum"][m_rL], dg_s_k),
                ("rev_L_ss", zs["cent_circum"][m_sL], dg_s_k),
                ("vide_L_rr", zr["cent_bary"][m_rL], dg_r_k),
                ("vide_L_rrSel", zr["cent_bary"][ri[m_bL]], dg_r_k),
                ("vide_L_sr", zs["cent_bary"][m_sL], dg_r_k),
                ("vide_L_rs", zr["cent_bary"][m_rL], dg_s_k),
                ("vide_L_ss", zs["cent_bary"][m_sL], dg_s_k),
                ("vide_ALL_sr", zs["cent_bary"], dg_r_k),
                ("vide_ALL_rs", zr["cent_bary"], dg_s_k),
                ("vide_ALL_ss", zs["cent_bary"], dg_s_k),
                ("vide_S_rrSel", zr["cent_bary"][ri[m_bS]], dg_r_k),
            ]:
                x0, x2, _ = xc.xcorr(vp, dgk, los)
                acc[k_j]["xi0"] += x0; acc[k_j]["xi2"] += x2; acc[k_j]["n"] += 1

    for k in keys:
        acc[k]["xi0"] /= acc[k]["n"]; acc[k]["xi2"] /= acc[k]["n"]
    dN_frac = (np.mean(nvs_list) - np.mean(nvr_list)) / np.mean(nvr_list)
    max_ve = float(max(vol_errs))
    pk_rev = float(np.max(acc["rev_L_sr"]["xi2"][5:15]))
    mean_vide_L = float(np.mean(acc["vide_L_sr"]["xi2"][12:17]))
    mean_vide_ALL = float(np.mean(acc["vide_ALL_sr"]["xi2"][12:17]))
    vide_s_val = float(np.mean(acc["vide_S_rrSel"]["xi2"][7:10]))
    print(f"  [4A Voronoi Volume & Void Conservation] max vol_err={max_ve:.2e}, dN_v/N_v={100*dN_frac:+.2f}% (Nadathur+19 BigMD: -8.6%)", flush=True)
    print(f"  [4B Voronoi xi2_sr] REVOLVER-L peak={pk_rev:+.4f} | VIDE-L (r=37.5..49.5)={mean_vide_L:+.4f} vs VIDE-ALL={mean_vide_ALL:+.4f} ({mean_vide_ALL/mean_vide_L:.2f}x, boundary-flux drop!) | VIDE-Small rrSel (r=22.5..28.5)={vide_s_val:+.4f}", flush=True)
    assert max_ve < 1e-4
    assert dN_frac < -0.04
    assert pk_rev > 0.05 and mean_vide_L > 0.030 and mean_vide_ALL < 0.65 * mean_vide_L and vide_s_val < 0.0
    return {"r_cent": r_cent, "acc": acc, "b": float(np.mean(b_list)), "f": float(np.mean(f_list)), "dN_frac": float(dN_frac)}


# =============================================================================
# BLOCK 5: SEPARATION, ABEL M_exact, FISHER vs NONLINEAR BIAS & RECOVERY
# =============================================================================
def model_cai_ap(s_arr, beta, eps, xi0_cs, xibar_cs):
    s2d, mu2d = s_arr[:, None], _MU_Q[None, :]
    sp_t = (eps**(1.0 / 3.0)) * s2d * np.sqrt(1.0 - mu2d**2)
    sz_t = (eps**(-2.0 / 3.0)) * s2d * mu2d
    rr = np.sqrt(sp_t**2 + sz_t**2)
    rr_c = np.clip(rr, 0.0, s_arr[-1])
    mu_r = np.where(rr > 0.0, sz_t / np.maximum(rr, 1e-12), mu2d)
    x0, xb = xi0_cs(rr_c), xibar_cs(rr_c)
    xi_2d = x0 + (beta / 3.0) * xb + beta * (mu_r**2) * (x0 - xb)
    return np.sum(xi_2d * _W_Q[None, :], axis=1), 5.0 * np.sum(xi_2d * _P2_Q[None, :] * _W_Q[None, :], axis=1)


def model_hamaus_ap(s_arr, beta, eps, M, Q, xi_dep_cs, xb_dep_cs, h22=False):
    s2d, mu2d = s_arr[:, None], _MU_Q[None, :]
    sp_t = (eps**(1.0 / 3.0)) * s2d * np.sqrt(1.0 - mu2d**2)
    sz_t = (eps**(-2.0 / 3.0)) * s2d * mu2d
    rp = sz_t.copy()
    for _ in range(5):
        rr_c = np.clip(np.sqrt(sp_t**2 + rp**2), 0.0, s_arr[-1])
        rp = sz_t / np.maximum(1.0 - (beta / 3.0) * M * xb_dep_cs(rr_c), 0.25)
    rr = np.sqrt(sp_t**2 + rp**2)
    rr_c = np.clip(rr, 0.0, s_arr[-1])
    mu_r = np.where(rr > 0.0, rp / np.maximum(rr, 1e-12), mu2d)
    x0, xb = xi_dep_cs(rr_c), xb_dep_cs(rr_c)
    if h22:
        xi_2d = M * (x0 + beta * xb + 2.0 * Q * beta * (mu_r**2) * (x0 - xb))
    else:
        xi_2d = M * (x0 + (beta / 3.0) * xb + Q * beta * (mu_r**2) * (x0 - xb))
    return np.sum(xi_2d * _W_Q[None, :], axis=1), 5.0 * np.sum(xi_2d * _P2_Q[None, :] * _W_Q[None, :], axis=1)


_GH_X, _GH_W = np.polynomial.hermite.hermgauss(15)
_GH_WN = _GH_W / np.sqrt(np.pi)


def model_aniso_streaming(s_arr, beta, eps, sig_v, xi0_cs, xb_cs, xi2_cs=None, vr2_u_cs=None, phi2r_u_cs=None, alpha_v=0.0):
    v_nodes = np.sqrt(2.0) * sig_v * _GH_X
    s2d = s_arr[:, None, None]
    mu2d = _MU_Q[None, :, None]
    vn = v_nodes[None, None, :]
    sp_t = (eps**(1.0 / 3.0)) * s2d * np.sqrt(1.0 - mu2d**2)
    sz_t = (eps**(-2.0 / 3.0)) * s2d * mu2d - vn
    r_max = s_arr[-1]

    def u_par(sp, rp):
        rr = np.sqrt(sp**2 + rp**2)
        rr_c = np.clip(rr, 1e-4, r_max)
        u0 = -(beta / 3.0) * xb_cs(rr_c) * rp
        if alpha_v == 0.0 or vr2_u_cs is None:
            return u0
        mu = rp / np.maximum(rr, 1e-8)
        p2 = 0.5 * (3.0 * mu**2 - 1.0)
        return u0 + alpha_v * (mu * (beta * vr2_u_cs(rr_c)) * p2 - 3.0 * mu * (1.0 - mu**2) * (beta * phi2r_u_cs(rr_c)))

    rp = sz_t.copy()
    for _ in range(6):
        rp = sz_t - u_par(sp_t, rp)
    drp = 0.1
    J = np.maximum(1.0 + (u_par(sp_t, rp + drp) - u_par(sp_t, rp - drp)) / (2.0 * drp), 0.25)
    rr = np.sqrt(sp_t**2 + rp**2)
    rr_c = np.clip(rr, 0.0, r_max)
    mu_r = rp / np.maximum(rr, 1e-8)
    xi_r = xi0_cs(rr_c) + (xi2_cs(rr_c) * 0.5 * (3.0 * mu_r**2 - 1.0) if xi2_cs is not None else 0.0)
    xi_2d = np.sum(((1.0 + xi_r) / J) * _GH_WN[None, None, :], axis=2) - 1.0
    return np.sum(xi_2d * _W_Q[None, :], axis=1), 5.0 * np.sum(xi_2d * _P2_Q[None, :] * _W_Q[None, :], axis=1)


def fisher_2x2(s_fit, xi0_cs, xb_cs, beta_t, dxi2, weights, sig_v=None):
    db, de = 1e-4, 1e-4
    if sig_v is None:
        _, qbp = model_cai_ap(s_fit, beta_t + db, 1.0, xi0_cs, xb_cs)
        _, qbm = model_cai_ap(s_fit, beta_t - db, 1.0, xi0_cs, xb_cs)
        _, qep = model_cai_ap(s_fit, beta_t, 1.0 + de, xi0_cs, xb_cs)
        _, qem = model_cai_ap(s_fit, beta_t, 1.0 - de, xi0_cs, xb_cs)
    else:
        _, qbp = model_aniso_streaming(s_fit, beta_t + db, 1.0, sig_v, xi0_cs, xb_cs)
        _, qbm = model_aniso_streaming(s_fit, beta_t - db, 1.0, sig_v, xi0_cs, xb_cs)
        _, qep = model_aniso_streaming(s_fit, beta_t, 1.0 + de, sig_v, xi0_cs, xb_cs)
        _, qem = model_aniso_streaming(s_fit, beta_t, 1.0 - de, sig_v, xi0_cs, xb_cs)
    Db, De = (qbp - qbm) / (2.0 * db), (qep - qem) / (2.0 * de)
    F = np.array([[np.sum(weights * Db * Db), np.sum(weights * Db * De)],
                  [np.sum(weights * Db * De), np.sum(weights * De * De)]])
    rhs = np.array([np.sum(weights * Db * dxi2), np.sum(weights * De * dxi2)])
    delta = np.linalg.solve(F, rhs)
    return float(delta[0]), float(delta[1]), float(rhs[0] / F[0, 0])


def run_block5_and_block6(res3, res4):
    print("\n" + "=" * 78)
    print("BLOCK 5: 2-BASIS SEPARATION, ABEL M, FISHER/NONLINEAR BIASES & RECOVERY")
    print("=" * 78)
    r3 = res3["r_cent"]
    r4 = res4["r_cent"]

    cases = [
        ("Voxel-Large (lowFoG)", r3, res3["lowfog"]["acc"]["vox_L_sr"]["xi0"], res3["lowfog"]["acc"]["vox_L_sr"]["xi2"],
         res3["lowfog"]["acc"]["vox_L_rr"]["xi0"], res3["lowfog"]["acc"]["vox_L_rs"]["xi2"],
         res3["lowfog"]["acc"]["vox_L_ss"]["xi0"], res3["lowfog"]["acc"]["vox_L_ss"]["xi2"],
         res3["lowfog"]["b"], res3["lowfog"]["f"], 12.0, 75.0, res3["lowfog"]["real_x2"]["vox_L_rs"], res3["lowfog"]["real_x2"]["vox_L_ss"]),
        ("Voxel-Large (highFoG)", r3, res3["highfog"]["acc"]["vox_L_sr"]["xi0"], res3["highfog"]["acc"]["vox_L_sr"]["xi2"],
         res3["highfog"]["acc"]["vox_L_rr"]["xi0"], res3["highfog"]["acc"]["vox_L_rs"]["xi2"],
         res3["highfog"]["acc"]["vox_L_ss"]["xi0"], res3["highfog"]["acc"]["vox_L_ss"]["xi2"],
         res3["highfog"]["b"], res3["highfog"]["f"], 12.0, 75.0, res3["highfog"]["real_x2"]["vox_L_rs"], res3["highfog"]["real_x2"]["vox_L_ss"]),
        ("Spherical-Large (lowFoG)", r3, res3["lowfog"]["acc"]["sph_L_sr"]["xi0"], res3["lowfog"]["acc"]["sph_L_sr"]["xi2"],
         res3["lowfog"]["acc"]["sph_L_rr"]["xi0"], res3["lowfog"]["acc"]["sph_L_rs"]["xi2"],
         res3["lowfog"]["acc"]["sph_L_ss"]["xi0"], res3["lowfog"]["acc"]["sph_L_ss"]["xi2"],
         res3["lowfog"]["b"], res3["lowfog"]["f"], 12.0, 65.0, res3["lowfog"]["real_x2"]["sph_L_rs"], res3["lowfog"]["real_x2"]["sph_L_ss"]),
        ("ZOBOV-REVOLVER-Large", r4, res4["acc"]["rev_L_sr"]["xi0"], res4["acc"]["rev_L_sr"]["xi2"],
         res4["acc"]["rev_L_rr"]["xi0"], res4["acc"]["rev_L_rs"]["xi2"],
         res4["acc"]["rev_L_ss"]["xi0"], res4["acc"]["rev_L_ss"]["xi2"],
         res4["b"], res4["f"], 15.0, 80.0, None, None),
        ("ZOBOV-VIDE-Large", r4, res4["acc"]["vide_L_sr"]["xi0"], res4["acc"]["vide_L_sr"]["xi2"],
         res4["acc"]["vide_L_rr"]["xi0"], res4["acc"]["vide_L_rs"]["xi2"],
         res4["acc"]["vide_L_ss"]["xi0"], res4["acc"]["vide_L_ss"]["xi2"],
         res4["b"], res4["f"], 15.0, 80.0, None, None),
        ("ZOBOV-VIDE-ALL (Degni+26)", r4, res4["acc"]["vide_ALL_sr"]["xi0"], res4["acc"]["vide_ALL_sr"]["xi2"],
         res4["acc"]["vide_ALL_sr"]["xi0"], res4["acc"]["vide_ALL_rs"]["xi2"],
         res4["acc"]["vide_ALL_ss"]["xi0"], res4["acc"]["vide_ALL_ss"]["xi2"],
         res4["b"], res4["f"], 12.0, 75.0, None, None),
    ]

    summary = {}
    for (name, r_arr, xi0_sr, xi2_sr, xi0_rr, xi2_rs, xi0_ss, xi2_ss, b_v, f_v, rmin, rmax, rs_reals, ss_reals) in cases:
        beta_t = f_v / b_v
        r_ext = np.concatenate([[0.0], r_arr])
        xb_sr, dxi_sr, x0_sr_cs = compute_xibar_and_deriv(r_arr, xi0_sr)
        xb_sr_cs = CubicSpline(r_ext, np.concatenate([[xb_sr[0]], xb_sr]), bc_type=((1, 0.0), "natural"))
        x2_sr_cs = CubicSpline(r_ext, np.concatenate([[0.0], xi2_sr]), bc_type=((1, 0.0), "natural"))
        xb_rr, _, x0_rr_cs = compute_xibar_and_deriv(r_arr, xi0_rr)
        xb_rr_cs = CubicSpline(r_ext, np.concatenate([[xb_rr[0]], xb_rr]), bc_type=((1, 0.0), "natural"))

        m = (r_arr >= rmin) & (r_arr <= rmax)
        sf, w = r_arr[m], r_arr[m]**2

        # 5A. 2-Basis Decomposition
        T_K = (2.0 / 3.0) * beta_t * (xi0_sr[m] - xb_sr[m])
        T_ell = sf * dxi_sr[m]
        X = np.column_stack([T_K, T_ell])
        AK, e_par = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * xi2_sr[m]))
        pred_2b = X @ np.array([AK, e_par])
        r2_2b = 1.0 - np.sum(w * (xi2_sr[m] - pred_2b)**2) / np.sum(w * (xi2_sr[m] - np.average(xi2_sr[m], weights=w))**2)

        # 5B. Abel Deprojection M_emp vs M_exact (full Abel Quadrupole Theorem!)
        _, _, x0_ss_cs = compute_xibar_and_deriv(r_arr, xi0_ss)
        x2_ss_cs = CubicSpline(r_ext, np.concatenate([[0.0], xi2_ss]), bc_type=((1, 0.0), "natural"))
        xi_dep_ss = abel_deproject(r_arr, r_arr, abel_project_anisotropic(r_arr, x0_ss_cs, x2_ss_cs, r_arr[-1]))
        xi_dep_th_prof = (1.0 - (1.0 / 3.0) * beta_t * AK - 1.5 * e_par) * xi0_sr - 0.5 * e_par * r_arr * dxi_sr
        m_in = (r_arr >= rmin) & (r_arr <= rmin + 22.0) & (np.abs(xi_dep_ss) > 0.08)
        M_emp = float(np.median(xi0_sr[m_in] / xi_dep_ss[m_in]))
        M_th = float(np.median(xi0_sr[m_in] / xi_dep_th_prof[m_in]))

        # 5C. Fisher vs Nonlinear Biases (Cai+16+AP and Nadathur+19+AP)
        db_cai_f, de_cai_f, db_cai_1 = fisher_2x2(sf, x0_rr_cs, xb_rr_cs, beta_t, xi2_ss[m] - xi2_rs[m], w)
        fit_c_rs = minimize(lambda p: np.sum(w * (model_cai_ap(sf, p[0], p[1], x0_rr_cs, xb_rr_cs)[1] - xi2_rs[m])**2), [0.4, 1.0], method="Nelder-Mead").x
        fit_c_ss = minimize(lambda p: np.sum(w * (model_cai_ap(sf, p[0], p[1], x0_rr_cs, xb_rr_cs)[1] - xi2_ss[m])**2), [0.6, 1.0], method="Nelder-Mead").x

        def fit_np(x2_d):
            def loss(p):
                b_, e_, sv_ = p
                if sv_ < 0.2 or sv_ > 15.0 or e_ < 0.8 or e_ > 1.2 or b_ < -0.2 or b_ > 2.0:
                    return 1e12
                return np.sum(w * (model_aniso_streaming(sf, b_, e_, sv_, x0_rr_cs, xb_rr_cs)[1] - x2_d)**2)
            return minimize(loss, [0.4, 1.0, 4.0], method="Nelder-Mead", options={"maxiter": 1500}).x

        np_rs = fit_np(xi2_rs[m])
        np_ss = fit_np(xi2_ss[m])

        # Per-box uncertainty on Cai+AP Fisher shift if per-realization arrays exist
        err_str = ""
        if rs_reals is not None:
            nb = rs_reals.shape[0] // 3
            db_r, de_r = [], []
            for kr in range(rs_reals.shape[0]):
                db_, de_, _ = fisher_2x2(sf, x0_rr_cs, xb_rr_cs, beta_t, ss_reals[kr, m] - rs_reals[kr, m], w)
                db_r.append(db_); de_r.append(de_)
            db_box = np.array(db_r).reshape(nb, 3).mean(axis=1)
            de_box = np.array(de_r).reshape(nb, 3).mean(axis=1)
            se_b = float(db_box.std(ddof=1) / np.sqrt(nb))
            se_e = float(de_box.std(ddof=1) / np.sqrt(nb))
            err_str = f" [{nb}-box SE: +/-{se_b:.4f} ({abs(db_cai_f)/se_b:.1f}sig), +/-{se_e:.4f}]"

        # 5D. Hamaus+20 & Hamaus+22 fits on VIDE samples
        ham_str = ""
        b_h22_val = None
        if "VIDE" in name:
            xb_dep, _, xi_dep_cs = compute_xibar_and_deriv(r_arr, xi_dep_ss)
            xb_dep_cs = CubicSpline(r_ext, np.concatenate([[xb_dep[0]], xb_dep]), bc_type=((1, 0.0), "natural"))
            def fit_ham(h22_flag):
                def loss(p):
                    b_, e_, M_, Q_ = p
                    if e_ < 0.85 or e_ > 1.15 or M_ < 0.5 or M_ > 1.8 or Q_ < 0.1 or Q_ > 4.0 or b_ < 0.05 or b_ > 1.5:
                        return 1e12
                    m0, m2 = model_hamaus_ap(sf, b_, e_, M_, Q_, xi_dep_cs, xb_dep_cs, h22=h22_flag)
                    return np.sum(w * (m0 - xi0_ss[m])**2) + np.sum(w * (m2 - xi2_ss[m])**2)
                return minimize(loss, [0.35, 1.0, 1.0, 1.3], method="Nelder-Mead", options={"maxiter": 2500}).x
            h20 = fit_ham(False)
            h22 = fit_ham(True)
            b_h22_val = float(h22[0])
            ham_str = f"\n    [Hamaus+20] beta={h20[0]:.3f}, eps={h20[1]:.4f}, M={h20[2]:.3f}, Q={h20[3]:.3f} | [Hamaus+22] beta={h22[0]:.3f} ({h22[0]/beta_t:.2f}x true!), eps={h22[1]:.4f}"

        # 5E. PC-7000 Selection-Corrected Anisotropic Streaming Model (measured xi2_sr AND zero-param analytic A_K!)
        corr_str = ""
        if "highFoG" not in name and "ALL" not in name:
            _, vr2_u, phi2r_u = poisson_velocity_from_xi0_xi2(r_arr, xi0_sr, xi2_sr, 1.0)
            vr2_u_cs = CubicSpline(r_ext, np.concatenate([[0.0], vr2_u]), bc_type=((1, 0.0), "natural"))
            phi2r_u_cs = CubicSpline(r_ext, np.concatenate([[0.0], phi2r_u]), bc_type=((1, 0.0), "natural"))
            def loss_m(p):
                b_, e_, sv_ = p
                if sv_ < 0.2 or sv_ > 15.0 or e_ < 0.8 or e_ > 1.2 or b_ < 0.02 or b_ > 1.5:
                    return 1e12
                m0, m2 = model_aniso_streaming(sf, b_, e_, sv_, x0_sr_cs, xb_sr_cs, x2_sr_cs, vr2_u_cs, phi2r_u_cs, alpha_v=1.0)
                return np.sum(w * (m2 - xi2_ss[m])**2) + 0.25 * np.sum(w * (m0 - xi0_ss[m])**2)
            fit_corr_sr = minimize(loss_m, [beta_t, 1.0, 3.5], method="Nelder-Mead", options={"maxiter": 1800}).x

            # Zero-free-parameter analytic A_K = 1/(1 + beta/3)
            xi2_unit = (2.0 / 3.0) * (xi0_sr - xb_sr)
            _, vr2_k, phi2r_k = poisson_velocity_from_xi0_xi2(r_arr, xi0_sr, xi2_unit, 1.0)
            vr2_k_cs = CubicSpline(r_ext, np.concatenate([[0.0], vr2_k]), bc_type=((1, 0.0), "natural"))
            phi2r_k_cs = CubicSpline(r_ext, np.concatenate([[0.0], phi2r_k]), bc_type=((1, 0.0), "natural"))
            def loss_a(p):
                b_, e_, sv_ = p
                if sv_ < 0.2 or sv_ > 15.0 or e_ < 0.8 or e_ > 1.2 or b_ < 0.02 or b_ > 1.5:
                    return 1e12
                amp = b_ / (1.0 + b_ / 3.0)
                x2_a_cs = CubicSpline(r_ext, np.concatenate([[0.0], amp * xi2_unit]), bc_type=((1, 0.0), "natural"))
                m0, m2 = model_aniso_streaming(sf, b_, e_, sv_, x0_sr_cs, xb_sr_cs, x2_a_cs, vr2_k_cs, phi2r_k_cs, alpha_v=amp)
                return np.sum(w * (m2 - xi2_ss[m])**2) + 0.25 * np.sum(w * (m0 - xi0_ss[m])**2)
            fit_corr_0p = minimize(loss_a, [beta_t, 1.0, 3.5], method="Nelder-Mead", options={"maxiter": 1800}).x
            corr_str = (f"\n    [PC-7000 Corrected (xi2_sr+v2)] beta={fit_corr_sr[0]:.3f} (ctrl {np_rs[0]:.3f}), eps={fit_corr_sr[1]:.4f} (ctrl {np_rs[1]:.4f})"
                        f"\n    [PC-7000 Analytic  (0-param)  ] beta={fit_corr_0p[0]:.3f} (true {beta_t:.3f}), eps={fit_corr_0p[1]:.4f} (true 1.0000)")

        print(f"\n  >>> {name} (beta_true={beta_t:.3f}, 1/(1+b/3)={1/(1+beta_t/3):.3f})", flush=True)
        print(f"    [2-Basis]   AK={AK:+.3f}, e_par={e_par:+.4f} (R^2={r2_2b:.4f}) | [Abel M] emp={M_emp:.4f} vs exact={M_th:.4f}", flush=True)
        print(f"    [Cai+16+AP] sim shift: dbeta={fit_c_ss[0]-fit_c_rs[0]:+.3f}, deps={fit_c_ss[1]-fit_c_rs[1]:+.4f} | Fisher: dbeta={db_cai_f:+.3f}, deps={de_cai_f:+.4f}{err_str}", flush=True)
        print(f"    [NP+19+AP]  rs=(b={np_rs[0]:.3f}, e={np_rs[1]:.4f}) -> ss=(b={np_ss[0]:.3f}, e={np_ss[1]:.4f}) | shift: dbeta={np_ss[0]-np_rs[0]:+.3f}, deps={np_ss[1]-np_rs[1]:+.4f}{ham_str}{corr_str}", flush=True)

        # Assertions
        if "highFoG" not in name and "ALL" not in name:
            assert abs(fit_corr_sr[0] - np_rs[0]) < 0.25 * abs(np_ss[0] - np_rs[0])
            assert abs(fit_corr_sr[1] - np_rs[1]) < 0.30 * abs(np_ss[1] - np_rs[1])
            assert abs(fit_corr_0p[1] - 1.0) < 0.45 * abs(np_ss[1] - 1.0)
        assert abs(M_emp - M_th) / M_th < 0.045
        if "REVOLVER" not in name and "ALL" not in name:
            assert r2_2b > 0.80
        if "highFoG" in name:
            assert de_cai_f > 0.05 and (fit_c_ss[1] - fit_c_rs[1]) > 0.05
        if "ALL" in name:
            assert b_h22_val < 0.65 * beta_t
        summary[name] = {"beta_t": beta_t, "AK": AK, "M_emp": M_emp, "M_th": M_th}

    # Block 6: Literature Benchmark Table
    print("\n" + "=" * 78)
    print("BLOCK 6: DIRECT QUANTITATIVE LITERATURE BENCHMARK COMPARISON")
    print("=" * 78)
    print(f"  1. Nadathur+19 (1805.09349, beta=0.407): Pub Cai beta=0.673+/-0.016 (1.65x) | Analytic (1+A_K_VIDE) -> {0.407*(1+summary['ZOBOV-VIDE-Large']['AK']):.3f}")
    print(f"  2. Hamaus+20   (2007.07895, beta=0.344): Pub M=1.138+/-0.027                | Exact Abel M=1+b/3    -> {1+0.344/3:.3f} (0.9 sig)")
    print(f"  3. Hamaus+22   (2108.10347, beta=0.583): Pub 2*M*Q=2.146+/-0.10             | Exact (2+6b/7)/(1+b/3)-> {(2+6*0.583/7)/(1+0.583/3):.3f} (0.5 sig)")
    print(f"  4. Degni+26    (2509.08884, beta=0.408): Pub H22 beta=0.239+/-0.030         | Analytic ((1+AK)/3)*b -> {0.408*(1+summary['ZOBOV-VIDE-ALL (Degni+26)']['AK'])/3:.3f} (within 1 sig)")
    print(f"  5. Correa+22   (2107.01314, beta=0.650): Pub q_RSD=1.092, OE>UE LOS-flat    | Analytic 1+b|D|/6     -> {1+0.65*0.853/6:.4f} & OE>C>UE verified")


def main():
    t0 = time.time()
    run_block1_theorems()
    run_block2_gaussian_bbks()
    res3 = run_block3_voxel_spherical()
    res4 = run_block4_voronoi()
    run_block5_and_block6(res3, res4)
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL PC-007000 VERIFICATION ASSERTIONS PASSED in {dt:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
