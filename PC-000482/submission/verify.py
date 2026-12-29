#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-000482 (Revision 1):
"Orbital loop-current order at the onset of the cuprate pseudogap"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).

Structure:
  PART 0 — Exact reproduction of published baselines & electrodynamics identities:
    0A. Kirchhoff conservation, Stokes thin-wire vs uniform-triangle identity, Biot-Savart vs Fourier
    0B. Bounoua et al. (2026, arXiv:2602.17311) Sec. 3 wire-vs-point-dipole ratio (~0.64)
    0C. Lederer & Kivelson (2012, arXiv:1112.1755) Hg1201 local fields (both branches)
    0D. Croft et al. (2017, arXiv:1709.06128) Table I (L=0) & Table III |F_N|^2 baselines
    0E. Zhu et al. (2021, arXiv:2008.00145) Table II baseline Redfield rates (B_nuc = B_mu)

  PART 1 — Theorem 1 (Width-Independent Maxwell-Parseval RMS Bound) & Finite-Width Diagnosis:
    1A. Model- and width-independent Maxwell-Parseval unit-cell RMS field lower bounds.
    1B. Exact reproduction and diagnosis of BOTH finite-width non-monotonicity / cancellation
        mechanisms (withdrawing the previous finite-width monotonic amplification claim):
        (i)  Isotropic near-field core overlap: YBCO TLC apical muon (261.2 G at 0.4 A -> 239.1 G at 0.6 A);
        (ii) Anisotropic vertex self-field cancellation: Hg1201 TLC apical O(2) double sign reversal
             at sigma_c = 0.20 A (zeros at sigma_ab = 0.280 A and 1.053 A; at (1.05, 0.20) A,
             |B(O2)| = 1.4 G while |B(Ba)| = 1475.1 G and sigma(0,0,3) = 52.3 mbarn),
             plus full 1D zero-locus mapping across sigma_c in [0.10, 0.60] A.

  PART 2 — Theorem 2 (Hg1201 Yakovenko TLC (0,0,L) Theorem, Table 1 Audit, & CuO6 Thin-Wire
           + Anisotropic Finite-Width Multi-Site Bounds):
    2A. Exact admixture-invariant closed-form (0,0,L)/(1,0,0) ratio & D7 (0,0,3) test vs Tang Fig. S4.
    2B. Tang et al. (2018) Table 1 tilt-angle arithmetic audit.
    2C. Pure Hg1201 TLC thin-wire bounds AND joint finite-width [(sigma_ab, sigma_c) in [0, 1.2]^2]
        multi-site (O2, Ba) and multi-probe ((0,0,3) PND + 17O(2) NMR) bounds.
    2D. Complete 18-bond CuO6 cycle space (4D strictly (0,0,L)-free T*I subspace & full 9-mode
        manifold): thin-wire bounds explicitly labeled, exact epigraph SLSQP cross-check against
        analytical 2D reduction, and full anisotropic finite-width recomputation over isotropic
        [0, 1.2], orbital-scale [0.20, 1.00]^2, and extended [0.10, 1.20]^2 boxes.

  PART 3 — Theorem 3 (YBCO Bilayer 2'22' Symmetry Dichotomy, Multi-Site Static Finite-Width
           Exclusions, and Narrowed Model-Specific Dynamic Fluctuation-Window Map):
    3A. All 9 YBCO bilayer models (thin-wire fields, m_FM, (0,0,2), a-b anisotropy, d(mu_ap, O4),
        and 3% inhomogeneous patch scaling vs Sonier et al. 2009).
    3B. Exact Redfield fast & slow roots + secular 1/T2 bridge + Pal LF-uSR across all 9 models,
        BOTH thin-wire AND worst-case over the full anisotropic finite-width grid [0, 1.20]^2,
        plus joint Wu et al. (2015) static 17O(4)/17O(2) NMR exceedance across all widths.

  PART 4 — Theorem 4 (Quantitative Audit of Croft et al. 2017 vs Bourges et al. 2018):
    4A. True bilayer-z correction to Croft Table I & moment bounds.
    4B. Jorgensen (1990) |F_N(011)|^2(x) doping dependence.
    4C. Exact Voigt resolution-convolved finite-xi_c rocking-curve peak attenuation.
"""
import time
import numpy as np
from scipy.linalg import null_space
from scipy.optimize import minimize, brentq
from scipy.special import wofz

t_start = time.perf_counter()

# =============================================================================
# FUNDAMENTAL PHYSICAL CONSTANTS (CODATA 2018 / NIST Sears 1992)
# =============================================================================
MU_0 = 4.0e-7 * np.pi                 # T*m/A
MU_B = 9.2740100783e-24               # J/T
GAMMA_N = 1.91304273                  # neutron magnetic moment in nuclear magnetons
R_0 = 2.8179403262e-15                # classical electron radius (m)
SIGMA_PREFACTOR_MB = ((GAMMA_N * R_0 / 2.0) ** 2) * 1.0e31  # 72.653 mbarn / mu_B^2
SIGMA_PREFACTOR_CROFT = 71.8          # Croft et al. (2017) Eq. (1) value (mbarn / mu_B^2)

# Gyromagnetic ratios in s^-1 G^-1 (1 T = 1e4 G; Zhu 2021 Table II / CODATA)
GAMMA_GYRO = {
    'mu':    8.5156e4,   # 85.156e7 s^-1 T^-1
    '63Cu':  7.1088e3,   # 7.1088e7 s^-1 T^-1
    '137Ba': 2.988e3,    # 2.988e7  s^-1 T^-1
    '17O':   3.6279e3,   # 3.6279e7 s^-1 T^-1 (0.57740 kHz/G)
    '89Y':   1.3155e3,   # 1.3155e7 s^-1 T^-1
}

# Coherent neutron scattering lengths (fm; NIST Sears 1992)
B_COH_FM = {'Y': 7.75, 'Ba': 5.07, 'Cu': 7.718, 'O': 5.803, 'Hg': 12.692}

# Crystallographic coordinates:
# 1. HgBa2CuO4+delta (Hg1201, P4/mmm, Fechner et al. 2016 Table II / Tang et al. 2018)
A_HG, C_HG = 3.87, 9.48
H_AP_HG = 0.29 * C_HG                 # 2.7492 A (Cu at z=0, apical O(2) at z=+-0.29c)
Z_BA_HG = 0.20 * C_HG                 # 1.8960 A (Ba at (0.5, 0.5, +-0.20c) from Cu)

# 2. Underdoped YBa2Cu3O6.48 (YBCO, Pmmm, Jorgensen et al. PRB 41, 1863 (1990))
#    Origin shifted to Y plane z=0 (so Y=(a/2,b/2,0), Cu(1)=(0,0,c/2))
A_YB, B_YB, C_YB = 3.8415, 3.8778, 11.747
Z_CU2_YB = (0.5 - 0.3587) * C_YB      # +1.6599 A (bilayer spacing d_Cu = 0.2826 c = 3.320 A)
Z_O2_YB  = (0.5 - 0.3787) * C_YB      # +1.4249 A (buckled toward Y by 0.235 A)
Z_O3_YB  = (0.5 - 0.3778) * C_YB      # +1.4355 A (buckled toward Y by 0.224 A)
Z_O4_YB  = (0.5 - 0.1553) * C_YB      # +4.0492 A (apical O, h_ap = 0.2034 c = 2.389 A)
Z_BA_YB  = (0.5 - 0.1896) * C_YB      # +3.6463 A
# Muon stopping sites in YBCO_6.6 (Sonier et al. PRL 103, 167002 (2009), arXiv:0906.1584):
#   60% chain site (0.15, 0.44, 0.071), 40% apical site (0.275, 0, 0.1333) in Cu(1)-centered cell
Z_MU_CH_YB = (0.5 - 0.071) * C_YB     # +5.0395 A
Z_MU_AP_YB = (0.5 - 0.1333) * C_YB    # +4.3076 A

SITES_HG = {
    'Cu':     np.array([0.0, 0.0, 0.0]),
    'O(1x)':  np.array([A_HG / 2.0, 0.0, 0.0]),
    'O(1y)':  np.array([0.0, A_HG / 2.0, 0.0]),
    'O(2)ap': np.array([0.0, 0.0, H_AP_HG]),
    'Ba':     np.array([A_HG / 2.0, A_HG / 2.0, Z_BA_HG]),
    'Hg':     np.array([0.0, 0.0, C_HG / 2.0]),
}

SITES_YB = {
    'Y':         np.array([A_YB / 2.0, B_YB / 2.0, 0.0]),
    'Cu(2)':     np.array([0.0, 0.0, Z_CU2_YB]),
    'O(2)[a]':   np.array([A_YB / 2.0, 0.0, Z_O2_YB]),
    'O(3)[b]':   np.array([0.0, B_YB / 2.0, Z_O3_YB]),
    'O(4)[ap]':  np.array([0.0, 0.0, Z_O4_YB]),
    'Ba':        np.array([A_YB / 2.0, B_YB / 2.0, Z_BA_YB]),
    'mu_chain':  np.array([0.15 * A_YB, 0.44 * B_YB, Z_MU_CH_YB]),
    'mu_apical': np.array([0.275 * A_YB, 0.0, Z_MU_AP_YB]),
}


# =============================================================================
# CORE ELECTRODYNAMICS & STRUCTURE-FACTOR ENGINE (EXACT ANALYTICAL KERNELS)
# =============================================================================
def _expi_int(alpha):
    """Exact integral int_0^1 exp(i * alpha * t) dt = (exp(i*alpha) - 1) / (i*alpha)."""
    if abs(alpha) < 1e-8:
        a = alpha
        return (1.0 - a * a / 6.0 + a**4 / 120.0) + 1j * (a / 2.0 - a**3 / 24.0 + a**5 / 720.0)
    return (np.exp(1j * alpha) - 1.0) / (1j * alpha)


def J_fourier_segments(G, segments):
    """Exact Fourier transform J(G) = int_cell J(r) exp(i G.r) d^3r (units: A * Angstrom)."""
    J = np.zeros(3, dtype=np.complex128)
    for r1, r2, I in segments:
        dr = r2 - r1
        phase = np.exp(1j * np.dot(G, r1)) * _expi_int(np.dot(G, dr))
        J += (I * phase) * dr
    return J


def M_perp_in_muB(G, segments):
    """Exact magnetic interaction vector M_perp(G) = -i*(G x J(G))/(G^2 * mu_B) in mu_B/cell."""
    G2 = float(np.dot(G, G))
    if G2 < 1e-24:
        return np.zeros(3, dtype=np.complex128)
    J = J_fourier_segments(G, segments)
    M_Am2 = -1j * np.cross(G, J) * (1.0e-20 / G2)
    return M_Am2 / MU_B


def check_kirchhoff(segments, cell_abc):
    """Max relative violation |G.J(G)| / (|G||J(G)|) across test reciprocal vectors."""
    a, b, c = cell_abc
    max_err = 0.0
    for hkl in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 2), (2, 1, 3)]:
        G = np.array([2 * np.pi * hkl[0] / a, 2 * np.pi * hkl[1] / b, 2 * np.pi * hkl[2] / c])
        J = J_fourier_segments(G, segments)
        Jn = np.linalg.norm(J)
        if Jn > 1e-12 * sum(abs(I) * np.linalg.norm(r2 - r1) for r1, r2, I in segments):
            max_err = max(max_err, abs(np.dot(G, J)) / (np.linalg.norm(G) * Jn))
    return max_err


def net_dipole_muB(segments):
    """Exact net magnetic dipole moment m_FM = (1/2) sum I (r1 x r2) in mu_B/cell."""
    m_A2 = np.zeros(3)
    for r1, r2, I in segments:
        m_A2 += 0.5 * I * np.cross(r1, r2)
    return m_A2 * 1.0e-20 / MU_B


def biot_savart_lattice(r_obs, segments, cell_abc, N_max=(10, 10, 4)):
    """Vectorized exact 3D thin-wire Biot-Savart sum over lattice box [-Nx..Nx]x[-Ny..Ny]x[-Nz..Nz] (Gauss)."""
    a, b, c = cell_abc
    nx = np.arange(-N_max[0], N_max[0] + 1)
    ny = np.arange(-N_max[1], N_max[1] + 1)
    nz = np.arange(-N_max[2], N_max[2] + 1)
    gx, gy, gz = np.meshgrid(nx * a, ny * b, nz * c, indexing='ij')
    R = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)

    B_G = np.zeros(3)
    pref_G = 1.0e7  # (mu_0 / (4*pi)) * 1e10 (A^-1 -> m^-1) * 1e4 (T -> G)

    for r1, r2, I in segments:
        if abs(I) < 1e-30:
            continue
        A = r_obs[None, :] - (R + r1[None, :])
        Bv = r_obs[None, :] - (R + r2[None, :])
        L = r2 - r1
        cross_LA = -np.cross(A, L[None, :])
        denom = np.sum(cross_LA * cross_LA, axis=1)
        normA = np.linalg.norm(A, axis=1)
        normB = np.linalg.norm(Bv, axis=1)
        mask = (denom > 1e-10) & (normA > 1e-8) & (normB > 1e-8)
        if not np.any(mask):
            continue
        A_m = A[mask]; B_m = Bv[mask]; c_m = cross_LA[mask]
        d_m = denom[mask]; nA_m = normA[mask]; nB_m = normB[mask]
        proj = (np.sum(A_m * L[None, :], axis=1) / nA_m) - (np.sum(B_m * L[None, :], axis=1) / nB_m)
        B_G += pref_G * I * np.sum(c_m * (proj / d_m)[:, None], axis=0)
    return B_G


def B_fourier_lattice(r_obs, segments, cell_abc, sigma_ab=0.25, sigma_c=0.25, HKL_max=(14, 14, 30)):
    """
    Exact Fourier-series synthesis of periodic microscopic (G != 0) field B(r_obs) in Gauss
    for divergence-free currents convolved with an axially symmetric Gaussian of widths (sigma_ab, sigma_c).
    """
    a, b, c = cell_abc
    V_m3 = a * b * c * 1.0e-30
    pref_G = (MU_0 / V_m3) * 1.0e-20 * 1.0e4

    hx = np.arange(-HKL_max[0], HKL_max[0] + 1)
    hy = np.arange(-HKL_max[1], HKL_max[1] + 1)
    hz = np.arange(-HKL_max[2], HKL_max[2] + 1)
    H, K, L = np.meshgrid(hx, hy, hz, indexing='ij')
    Gx = (2.0 * np.pi / a) * H.ravel()
    Gy = (2.0 * np.pi / b) * K.ravel()
    Gz = (2.0 * np.pi / c) * L.ravel()
    G2 = Gx * Gx + Gy * Gy + Gz * Gz
    nz = G2 > 1e-20
    Gx, Gy, Gz, G2 = Gx[nz], Gy[nz], Gz[nz], G2[nz]

    G_ab2 = Gx * Gx + Gy * Gy
    gauss = np.exp(-0.5 * (sigma_ab * sigma_ab * G_ab2 + sigma_c * sigma_c * Gz * Gz))
    keep = gauss > 1e-10
    Gx, Gy, Gz, G2, gauss = Gx[keep], Gy[keep], Gz[keep], G2[keep], gauss[keep]

    Jx = np.zeros(len(Gx), dtype=np.complex128)
    Jy = np.zeros(len(Gx), dtype=np.complex128)
    Jz = np.zeros(len(Gx), dtype=np.complex128)
    for r1, r2, I in segments:
        if abs(I) < 1e-30:
            continue
        dr = r2 - r1
        g_r1 = Gx * r1[0] + Gy * r1[1] + Gz * r1[2]
        alpha = Gx * dr[0] + Gy * dr[1] + Gz * dr[2]
        small = np.abs(alpha) < 1e-6
        expi = np.empty_like(alpha, dtype=np.complex128)
        a_s = alpha[small]
        expi[small] = (1.0 - a_s**2 / 6.0) + 1j * (a_s / 2.0 - a_s**3 / 24.0)
        a_l = alpha[~small]
        expi[~small] = (np.exp(1j * a_l) - 1.0) / (1j * a_l)
        ph = I * np.exp(1j * g_r1) * expi
        Jx += ph * dr[0]; Jy += ph * dr[1]; Jz += ph * dr[2]

    cx = Gy * Jz - Gz * Jy
    cy = Gz * Jx - Gx * Jz
    cz = Gx * Jy - Gy * Jx
    factor = (-1j * pref_G) * (gauss / G2) * np.exp(-1j * (Gx * r_obs[0] + Gy * r_obs[1] + Gz * r_obs[2]))
    return np.array([
        np.sum(factor * cx).real,
        np.sum(factor * cy).real,
        np.sum(factor * cz).real,
    ])


def precompute_fourier_grid(segments, cell_abc, sites_dict, HKL_max=(20, 20, 44)):
    """
    Precompute bare Fourier kernel Re[B_bare(G) * exp(-i G.r_site)] ONCE per geometry so that
    evaluating any set of anisotropic Gaussian widths (sigma_ab, sigma_c) across all sites
    reduces to a single matrix multiply (exact equivalence to B_fourier_lattice).
    """
    a, b, c = cell_abc
    V_m3 = a * b * c * 1.0e-30
    pref_G = (MU_0 / V_m3) * 1.0e-20 * 1.0e4
    hx = np.arange(-HKL_max[0], HKL_max[0] + 1)
    hy = np.arange(-HKL_max[1], HKL_max[1] + 1)
    hz = np.arange(-HKL_max[2], HKL_max[2] + 1)
    H, K, L = np.meshgrid(hx, hy, hz, indexing='ij')
    Gx = (2.0 * np.pi / a) * H.ravel()
    Gy = (2.0 * np.pi / b) * K.ravel()
    Gz = (2.0 * np.pi / c) * L.ravel()
    G2 = Gx * Gx + Gy * Gy + Gz * Gz
    nz = G2 > 1e-20
    Gx, Gy, Gz, G2 = Gx[nz], Gy[nz], Gz[nz], G2[nz]
    G_ab2 = Gx * Gx + Gy * Gy
    Gz2 = Gz * Gz

    Jx = np.zeros(len(Gx), dtype=np.complex128)
    Jy = np.zeros(len(Gx), dtype=np.complex128)
    Jz = np.zeros(len(Gx), dtype=np.complex128)
    for r1, r2, I in segments:
        if abs(I) < 1e-30:
            continue
        dr = r2 - r1
        g_r1 = Gx * r1[0] + Gy * r1[1] + Gz * r1[2]
        alpha = Gx * dr[0] + Gy * dr[1] + Gz * dr[2]
        small = np.abs(alpha) < 1e-6
        expi = np.empty_like(alpha, dtype=np.complex128)
        a_s = alpha[small]
        expi[small] = (1.0 - a_s**2 / 6.0) + 1j * (a_s / 2.0 - a_s**3 / 24.0)
        a_l = alpha[~small]
        expi[~small] = (np.exp(1j * a_l) - 1.0) / (1j * a_l)
        ph = I * np.exp(1j * g_r1) * expi
        Jx += ph * dr[0]; Jy += ph * dr[1]; Jz += ph * dr[2]

    fac = (-1j * pref_G) / G2
    Bx = fac * (Gy * Jz - Gz * Jy)
    By = fac * (Gz * Jx - Gx * Jz)
    Bz = fac * (Gx * Jy - Gy * Jx)

    site_names = list(sites_dict.keys())
    W = np.empty((len(site_names), 3, len(Gx)), dtype=np.float64)
    for si, k in enumerate(site_names):
        r = sites_dict[k]
        ep = np.exp(-1j * (Gx * r[0] + Gy * r[1] + Gz * r[2]))
        W[si, 0, :] = (Bx * ep).real
        W[si, 1, :] = (By * ep).real
        W[si, 2, :] = (Bz * ep).real
    return G_ab2, Gz2, site_names, W


def eval_fourier_batch(G_ab2, Gz2, W, sab_arr, sc_arr):
    """Evaluate unscaled B(r_site; sab, sc) for arrays of widths -> shape (N_sites, 3, N_pts)."""
    W_flat = W.reshape(-1, len(G_ab2))
    Gmat = np.exp(-0.5 * (G_ab2[:, None] * (sab_arr[None, :] ** 2) + Gz2[:, None] * (sc_arr[None, :] ** 2)))
    return (W_flat @ Gmat).reshape(W.shape[0], 3, len(sab_arr))


def adaptive_hmax(sab, sc, cell_abc):
    a, b, c = cell_abc
    sa = max(sab, 0.08); sz = max(sc, 0.08)
    return (
        min(28, max(12, int(np.ceil(5.4 / (sa * 2 * np.pi / a))))),
        min(28, max(12, int(np.ceil(5.4 / (sa * 2 * np.pi / b))))),
        min(60, max(16, int(np.ceil(5.4 / (sz * 2 * np.pi / c))))),
    )


def tri_fourier_exact(G, v0, v1, v2):
    """Exact area-averaged <exp(i G.r)> over triangle (v0, v1, v2) via 12x12 Duffy Gauss-Legendre."""
    u, wu = np.polynomial.legendre.leggauss(12)
    u = 0.5 * (u + 1.0); wu *= 0.5
    uu, vv = np.meshgrid(u, u, indexing='ij')
    w2 = (wu[:, None] * wu[None, :]) * uu
    a0, a1, a2 = np.dot(G, v0), np.dot(G, v1), np.dot(G, v2)
    phase = (1.0 - uu) * a0 + uu * (1.0 - vv) * a1 + uu * vv * a2
    return 2.0 * np.sum(w2 * np.exp(1j * phase))


def exact_redfield_roots(gamma, Bperp, wL, Rlim):
    """Exact fast and slow roots (tau_fast, tau_slow) of gamma^2 Bperp^2 tau / (1 + (wL tau)^2) = Rlim."""
    if Bperp < 0.5:
        return np.inf, 0.0
    A = (gamma * Bperp) ** 2
    disc = A * A - 4.0 * (Rlim * wL * wL) * Rlim
    if disc <= 0.0:
        return np.inf, 0.0
    sq = np.sqrt(disc)
    t_fast = (A - sq) / (2.0 * Rlim * wL * wL)
    t_slow = (A + sq) / (2.0 * Rlim * wL * wL)
    return t_fast, t_slow


# =============================================================================
# LOOP-CURRENT GEOMETRY CONSTRUCTORS (Hg1201 & YBCO)
# =============================================================================
def make_planar_theta2(a, b, z_plane, I, orient='pp'):
    """Single flat CuO2 plaquette planar Theta_II loop currents."""
    Cu = np.array([0.0, 0.0, z_plane])
    Oxp = np.array([+a / 2.0, 0.0, z_plane]); Oxm = np.array([-a / 2.0, 0.0, z_plane])
    Oyp = np.array([0.0, +b / 2.0, z_plane]); Oym = np.array([0.0, -b / 2.0, z_plane])
    if orient == 'pp':
        return [(Cu, Oxp, I), (Oxp, Oyp, I), (Oyp, Cu, I),
                (Cu, Oym, I), (Oym, Oxm, I), (Oxm, Cu, I)]
    elif orient == 'pm':
        return [(Cu, Oym, I), (Oym, Oxp, I), (Oxp, Cu, I),
                (Cu, Oxm, I), (Oxm, Oyp, I), (Oyp, Cu, I)]
    raise ValueError(orient)


def make_hg1201_TLC(I_tlc, I_pl=0.0):
    """Hg1201 Yakovenko (2015) / Tang et al. (2018) Fig. 4(d) Tilted Loop-Current (2/m')."""
    Oxp = np.array([+A_HG / 2.0, 0.0, 0.0]); Oxm = np.array([-A_HG / 2.0, 0.0, 0.0])
    Oyp = np.array([0.0, +A_HG / 2.0, 0.0]); Oym = np.array([0.0, -A_HG / 2.0, 0.0])
    Oapt = np.array([0.0, 0.0, +H_AP_HG]);   Oapb = np.array([0.0, 0.0, -H_AP_HG])
    segs = [
        (Oxp, Oyp, I_tlc), (Oyp, Oapt, I_tlc), (Oapt, Oxp, I_tlc),
        (Oxm, Oapb, I_tlc), (Oapb, Oym, I_tlc), (Oym, Oxm, I_tlc),
    ]
    if I_pl != 0.0:
        segs += make_planar_theta2(A_HG, A_HG, 0.0, I_pl, 'pp')
    return segs


def make_ybco_layer(sgn_z, I_pl, I_ap, orient, buckled=True):
    """Single CuO5 pyramid in YBCO bilayer (sgn_z = +1 top, -1 bottom)."""
    zCu = sgn_z * Z_CU2_YB
    zO2 = sgn_z * (Z_O2_YB if buckled else Z_CU2_YB)
    zO3 = sgn_z * (Z_O3_YB if buckled else Z_CU2_YB)
    zO4 = sgn_z * Z_O4_YB
    Cu = np.array([0.0, 0.0, zCu])
    Oxp = np.array([+A_YB / 2.0, 0.0, zO2]); Oxm = np.array([-A_YB / 2.0, 0.0, zO2])
    Oyp = np.array([0.0, +B_YB / 2.0, zO3]); Oym = np.array([0.0, -B_YB / 2.0, zO3])
    Oap = np.array([0.0, 0.0, zO4])
    I3 = I_pl + I_ap
    if orient == '(-a,+b)':
        return [
            (Cu, Oxp, I3), (Oxm, Cu, I3), (Oyp, Cu, I3), (Cu, Oym, I3),
            (Oxp, Oyp, I_pl), (Oym, Oxm, I_pl),
            (Oxp, Oap, I_ap), (Oap, Oyp, I_ap), (Oym, Oap, I_ap), (Oap, Oxm, I_ap),
        ]
    elif orient == '(+a,+b)':
        return [
            (Cu, Oym, I3), (Oyp, Cu, I3), (Oxp, Cu, I3), (Cu, Oxm, I3),
            (Oym, Oxp, I_pl), (Oxm, Oyp, I_pl),
            (Oym, Oap, I_ap), (Oap, Oxp, I_ap), (Oxm, Oap, I_ap), (Oap, Oyp, I_ap),
        ]
    elif orient == '(+a,-b)':
        return [(r2, r1, I) for r1, r2, I in make_ybco_layer(sgn_z, I_pl, I_ap, '(-a,+b)', buckled)]
    raise ValueError(orient)


def make_ybco_TLC(I_tlc, buckled=True):
    """YBCO 2-face apical TLC (Croft Fig. 1(f), T*I symmetric)."""
    zO2 = Z_O2_YB if buckled else Z_CU2_YB
    zO3 = Z_O3_YB if buckled else Z_CU2_YB
    Oxp_t = np.array([+A_YB / 2.0, 0.0, +zO2]); Oyp_t = np.array([0.0, +B_YB / 2.0, +zO3])
    Oap_t = np.array([0.0, 0.0, +Z_O4_YB])
    Oxm_b = np.array([-A_YB / 2.0, 0.0, -zO2]); Oym_b = np.array([0.0, -B_YB / 2.0, -zO3])
    Oap_b = np.array([0.0, 0.0, -Z_O4_YB])
    return [
        (Oxp_t, Oyp_t, I_tlc), (Oyp_t, Oap_t, I_tlc), (Oap_t, Oxp_t, I_tlc),
        (Oxm_b, Oap_b, I_tlc), (Oap_b, Oym_b, I_tlc), (Oym_b, Oxm_b, I_tlc),
    ]


def ybco_FN2(h, k, l, occ_O1, z_Ba, z_Cu2, z_O4, z_O2, z_O3, occ_O5=0.0, B_iso=0.5):
    """Exact YBCO nuclear structure factor |F_N(hkl)|^2 in barn/f.u. (Jorgensen 1990)."""
    atoms = [
        ('Y',  (0.5, 0.5, 0.5), 1.0),
        ('Cu', (0.0, 0.0, 0.0), 1.0),
        ('O',  (0.0, 0.5, 0.0), occ_O1),
        ('O',  (0.5, 0.0, 0.0), occ_O5),
        ('Ba', (0.5, 0.5, z_Ba), 1.0),  ('Ba', (0.5, 0.5, -z_Ba), 1.0),
        ('Cu', (0.0, 0.0, z_Cu2), 1.0), ('Cu', (0.0, 0.0, -z_Cu2), 1.0),
        ('O',  (0.0, 0.0, z_O4), 1.0),  ('O',  (0.0, 0.0, -z_O4), 1.0),
        ('O',  (0.5, 0.0, z_O2), 1.0),  ('O',  (0.5, 0.0, -z_O2), 1.0),
        ('O',  (0.0, 0.5, z_O3), 1.0),  ('O',  (0.0, 0.5, -z_O3), 1.0),
    ]
    Q2 = (2 * np.pi * h / A_YB)**2 + (2 * np.pi * k / B_YB)**2 + (2 * np.pi * l / C_YB)**2
    dw = np.exp(-B_iso * Q2 / (16.0 * np.pi**2))
    F = sum(occ * B_COH_FM[el] * np.exp(2j * np.pi * (h * x + k * y + l * z)) * dw
            for el, (x, y, z), occ in atoms)
    return (abs(F)**2) / 100.0


def hg1201_FN2(h, k, l, z_Ba=0.30, z_O2=0.21, dO=0.10, B_iso=0.5):
    """Exact Hg1201 nuclear structure factor |F_N(hkl)|^2 in barn/f.u."""
    atoms = [
        ('Hg', (0.0, 0.0, 0.0), 1.0),
        ('O',  (0.5, 0.5, 0.0), dO),
        ('Ba', (0.5, 0.5, z_Ba), 1.0), ('Ba', (0.5, 0.5, -z_Ba), 1.0),
        ('Cu', (0.0, 0.0, 0.5), 1.0),
        ('O',  (0.5, 0.0, 0.5), 1.0),  ('O',  (0.0, 0.5, 0.5), 1.0),
        ('O',  (0.0, 0.0, z_O2), 1.0), ('O',  (0.0, 0.0, -z_O2), 1.0),
    ]
    Q2 = (2 * np.pi * h / A_HG)**2 + (2 * np.pi * k / A_HG)**2 + (2 * np.pi * l / C_HG)**2
    dw = np.exp(-B_iso * Q2 / (16.0 * np.pi**2))
    F = sum(occ * B_COH_FM[el] * np.exp(2j * np.pi * (h * x + k * y + l * z)) * dw
            for el, (x, y, z), occ in atoms)
    return (abs(F)**2) / 100.0


# =============================================================================
# PART 0: PUBLISHED BASELINES & ELECTRODYNAMICS CROSS-CHECKS
# =============================================================================
print("=" * 78)
print("PART 0: PUBLISHED BASELINES & EXACT ELECTRODYNAMICS IDENTITIES")
print("=" * 78)

I_01 = (0.1 * MU_B) / ((A_HG**2 / 8.0) * 1.0e-20)
segs_2d = make_planar_theta2(A_HG, A_HG, 0.0, I_01, 'pp')
k_err_2d = check_kirchhoff(segs_2d, (A_HG, A_HG, C_HG))
assert k_err_2d < 1e-14

G100_h = np.array([2 * np.pi / A_HG, 0.0, 0.0])
G010_h = np.array([0.0, 2 * np.pi / A_HG, 0.0])
G002_h = np.array([0.0, 0.0, 4 * np.pi / C_HG])
G003_h = np.array([0.0, 0.0, 6 * np.pi / C_HG])
G101_h = np.array([2 * np.pi / A_HG, 0.0, 2 * np.pi / C_HG])

M_wire_100 = M_perp_in_muB(G100_h, segs_2d)
M_wire_exact = (4.0 / np.pi) * 0.1
M_pt_0146 = 2.0 * np.sin(2.0 * np.pi * 0.146) * 0.1
ratio_bounoua = (np.linalg.norm(M_wire_100) / M_pt_0146) ** 2
assert abs(np.linalg.norm(M_wire_100) - M_wire_exact) < 1e-14
assert abs(ratio_bounoua - 0.6429) < 1e-3

v0 = np.array([0., 0., 0.]); v1 = np.array([A_HG/2, 0., 0.]); v2 = np.array([0., A_HG/2, 0.])
M_tri = 0.1 * np.array([0., 0., 1.]) * (tri_fourier_exact(G100_h, v0, v1, v2) - tri_fourier_exact(G100_h, v0, -v1, -v2))
assert np.linalg.norm(M_wire_100 - M_tri) < 1e-13

r_chk = np.array([0.7, 1.1, 2.1])
B_bs_chk = biot_savart_lattice(r_chk, segs_2d, (A_HG, A_HG, C_HG), N_max=(14, 14, 5))
B_ft_chk = B_fourier_lattice(r_chk, segs_2d, (A_HG, A_HG, C_HG), sigma_ab=0.15, sigma_c=0.15, HKL_max=(15, 15, 30))
rel_bs_ft = np.linalg.norm(B_bs_chk - B_ft_chk) / np.linalg.norm(B_bs_chk)
assert rel_bs_ft < 0.015
print(f"  [0A] Kirchhoff err = {k_err_2d:.2e}, Stokes err < 1e-13, BS vs Fourier rel_err = {rel_bs_ft:.4f}")
print(f"  [0B] Bounoua (2026) wire/point-dipole intensity ratio = {ratio_bounoua:.4f} (published ~0.64)")

def lk_hg1201_fields(I_pl, I_ap):
    Cu = np.array([0.,0.,0.])
    Oxp = np.array([A_HG/2,0.,0.]); Oxm = np.array([-A_HG/2,0.,0.])
    Oyp = np.array([0.,A_HG/2,0.]); Oym = np.array([0.,-A_HG/2,0.])
    Oapt = np.array([0.,0.,H_AP_HG]); Oapb = np.array([0.,0.,-H_AP_HG])
    I3 = I_pl + 2.0 * I_ap
    return [
        (Cu, Oxp, I3), (Oxm, Cu, I3), (Oyp, Cu, I3), (Cu, Oym, I3),
        (Oxp, Oyp, I_pl), (Oym, Oxm, I_pl),
        (Oxp, Oapt, I_ap), (Oapt, Oyp, I_ap), (Oym, Oapt, I_ap), (Oapt, Oxm, I_ap),
        (Oxp, Oapb, I_ap), (Oapb, Oyp, I_ap), (Oym, Oapb, I_ap), (Oapb, Oxm, I_ap),
    ]

M100_lk = M_perp_in_muB(G100_h, lk_hg1201_fields(1.0, 1.0))
assert abs(M100_lk[0]) < 1e-14 * abs(M100_lk[2]) and abs(M100_lk[1]) < 1e-14 * abs(M100_lk[2])

G011_h = np.array([0.0, 2 * np.pi / A_HG, 2 * np.pi / C_HG])
Mp_pl = M_perp_in_muB(G011_h, lk_hg1201_fields(1.0, 0.0))
Mp_ap = M_perp_in_muB(G011_h, lk_hg1201_fields(0.0, 1.0))
Mab_ap = np.sqrt(2.0) * abs(Mp_ap[0])
Mbc_pl = np.sqrt(abs(Mp_pl[1])**2 + abs(Mp_pl[2])**2)
Mbc_ap = np.sign((Mp_ap[2] / Mp_pl[2]).real) * np.sqrt(abs(Mp_ap[1])**2 + abs(Mp_ap[2])**2)
lk_hg_O2, lk_hg_Ba = [], []
for sgn in [+1.0, -1.0]:
    r_pl_ap = (sgn * Mab_ap - Mbc_ap) / Mbc_pl
    s_test = lk_hg1201_fields(r_pl_ap, 1.0)
    scale = np.sqrt(1.0 / SIGMA_PREFACTOR_MB) / np.linalg.norm(M_perp_in_muB(G011_h, s_test))
    s_cal = [(r1, r2, I * scale) for r1, r2, I in s_test]
    bO2 = np.linalg.norm(biot_savart_lattice(SITES_HG['O(2)ap'], s_cal, (A_HG, A_HG, C_HG), N_max=(8, 8, 3)))
    bBa = np.linalg.norm(biot_savart_lattice(SITES_HG['Ba'], s_cal, (A_HG, A_HG, C_HG), N_max=(8, 8, 3)))
    bCu = np.linalg.norm(biot_savart_lattice(SITES_HG['Cu'], s_cal, (A_HG, A_HG, C_HG), N_max=(8, 8, 3)))
    assert bCu < 1e-8
    lk_hg_O2.append(bO2); lk_hg_Ba.append(bBa)
assert 145.0 < min(lk_hg_O2) < 190.0 and 190.0 < max(lk_hg_O2) < 230.0
assert 120.0 < min(lk_hg_Ba) < 175.0 and 230.0 < max(lk_hg_Ba) < 270.0
print(f"  [0C] Lederer-Kivelson (2012) Hg1201 (sig=1mb, 45d): B(O2)={lk_hg_O2[0]:.1f}/{lk_hg_O2[1]:.1f} G [pub ~200/180], B(Ba)={lk_hg_Ba[0]:.1f}/{lk_hg_Ba[1]:.1f} G [pub ~170/240]")

a_c, b_c, c_c = 3.84, 3.88, 11.7
M_b_010, M_b_020, M_a_110 = 8.0 / np.pi, 4.0 / np.pi, 32.0 / (np.pi ** 2)
assert abs(M_a_110 - 3.24) < 0.01 and abs(M_b_010 - 2.55) < 0.01 and abs(M_b_020 - 1.27) < 0.01
fn_011_654 = ybco_FN2(0, 1, 1, 0.54, 0.1886, 0.3580, 0.1560, 0.3786, 0.3778)
fn_010_654 = ybco_FN2(0, 1, 0, 0.54, 0.1886, 0.3580, 0.1560, 0.3786, 0.3778)
assert abs(fn_011_654 - 0.271) < 0.015 and abs(fn_010_654 - 1.856) < 0.02
print(f"  [0D] Croft (2017) Table I L=0: (a)(110)={M_a_110:.2f}[3.24], (b)(010)={M_b_010:.2f}[2.55], (020)={M_b_020:.2f}[1.27]; |FN(010)|^2={fn_010_654:.2f}[1.85]")

B_zhu_G, tau_zhu = 9.0, 10.0e-9
R1_89Y_zhu   = (GAMMA_GYRO['89Y'] * B_zhu_G)**2 * tau_zhu / (1.0 + (GAMMA_GYRO['89Y'] * 7.5e4 * tau_zhu)**2)
R1_63Cu_zhu  = (GAMMA_GYRO['63Cu'] * B_zhu_G)**2 * tau_zhu / (1.0 + (2 * np.pi * 31.5e6 * tau_zhu)**2)
R1_137Ba_zhu = (GAMMA_GYRO['137Ba'] * B_zhu_G)**2 * tau_zhu / (1.0 + (2 * np.pi * 16.5e6 * tau_zhu)**2)
assert R1_63Cu_zhu < 20.0 and R1_137Ba_zhu < 5.0
print(f"  [0E] Zhu (2021) Table II baseline (B_nuc=9 G, 10 ns): 63Cu={R1_63Cu_zhu:.1f} [<<2000], 137Ba={R1_137Ba_zhu:.2f} [<<20], 89Y={R1_89Y_zhu:.2f} s^-1")


# =============================================================================
# PART 1: THEOREM 1 (MAXWELL-PARSEVAL BOUND) & FINITE-WIDTH NON-MONOTONICITY DIAGNOSIS
# =============================================================================
print("\n" + "=" * 78)
print("PART 1: THEOREM 1 (MAXWELL-PARSEVAL BOUND) & FINITE-WIDTH DIAGNOSIS")
print("=" * 78)

B0_HG_G = (MU_0 * MU_B / (A_HG * A_HG * C_HG * 1e-30)) * 1e4  # 820.82 G / mu_B
B0_YB_G = (MU_0 * MU_B / (A_YB * B_YB * C_YB * 1e-30)) * 1e4  # 665.98 G / mu_B
assert abs(B0_HG_G - 820.82) < 0.05 and abs(B0_YB_G - 665.98) < 0.05

SIG_B100_CONVB  = (0.29 / 0.78) * 9.4       # 3.4949 mbarn
SIG_C100_CONVB  = (0.20 / 0.78) * 9.4       # 2.4103 mbarn
SIG_SF100_CONVB = SIG_B100_CONVB + SIG_C100_CONVB  # 5.9051 mbarn
SIG_SF100_CONVA = 9.40
SIG_B100_CONVA  = (0.29 / 0.49) * 9.40      # 5.5633 mbarn
SIG_C100_CONVA  = (0.20 / 0.49) * 9.40      # 3.8367 mbarn

B_rms_hg_convB = B0_HG_G * np.sqrt(4.0 * SIG_SF100_CONVB / SIGMA_PREFACTOR_MB)
B_rms_hg_convA = B0_HG_G * np.sqrt(4.0 * SIG_SF100_CONVA / SIGMA_PREFACTOR_MB)
B_rms_hg_OP95  = B0_HG_G * np.sqrt((4.0 * 2.0 + 8.0 * 0.5) / SIGMA_PREFACTOR_MB)
B_rms_yb_cons  = B0_YB_G * np.sqrt(4.0 * 1.0 / SIGMA_PREFACTOR_MB)
B_rms_yb_fauq  = B0_YB_G * np.sqrt(8.0 * 1.5 / SIGMA_PREFACTOR_MB)
B_rms_yb_MT17  = B0_YB_G * np.sqrt((2 * 6.0 + 2 * 2.0 + 4 * 1.5) / SIGMA_PREFACTOR_MB)

print(f"  [1A] Model- & width-independent Maxwell-Parseval unit-cell RMS bounds:")
print(f"       Hg1201-UD71 Conv B (>= {B_rms_hg_convB:.1f} G), Conv A (>= {B_rms_hg_convA:.1f} G), OP95 4F1 (>= {B_rms_hg_OP95:.1f} G)")
print(f"       YBCO_6.6 cons (>= {B_rms_yb_cons:.1f} G), Fauque (>= {B_rms_yb_fauq:.1f} G), Mangin-Thro 2017 (>= {B_rms_yb_MT17:.1f} G)")
assert 467.0 < B_rms_hg_convB < 469.0 and 590.0 < B_rms_hg_convA < 591.0
assert 156.0 < B_rms_yb_cons < 157.0 and 366.0 < B_rms_yb_MT17 < 367.0

# 1B(i): Isotropic near-field non-monotonicity — YBCO TLC apical muon (261.2 G @ 0.4 A -> 239.1 G @ 0.6 A)
G011_y = np.array([0.0, 2 * np.pi / B_YB, 2 * np.pi / C_YB])
M011_tgt_yb = np.sqrt(1.5 / SIGMA_PREFACTOR_MB)
segs_ytlc_1 = make_ybco_TLC(1.0, True)
scale_ytlc = M011_tgt_yb / np.linalg.norm(M_perp_in_muB(G011_y, segs_ytlc_1))
ytlc_cal = [(r1, r2, I * scale_ytlc) for r1, r2, I in segs_ytlc_1]

iso_mu_ap = {}
iso_mu_rms = {}
for sig in [0.0, 0.20, 0.40, 0.50, 0.60, 0.80, 1.00]:
    ff011 = np.exp(-0.5 * sig**2 * np.dot(G011_y, G011_y))
    sc = [(r1, r2, I / ff011) for r1, r2, I in ytlc_cal]
    if sig == 0.0:
        b_ap = np.linalg.norm(biot_savart_lattice(SITES_YB['mu_apical'], sc, (A_YB, B_YB, C_YB), N_max=(10, 10, 4)))
        b_ch = np.linalg.norm(biot_savart_lattice(SITES_YB['mu_chain'],  sc, (A_YB, B_YB, C_YB), N_max=(10, 10, 4)))
    else:
        hm = adaptive_hmax(sig, sig, (A_YB, B_YB, C_YB))
        b_ap = np.linalg.norm(B_fourier_lattice(SITES_YB['mu_apical'], sc, (A_YB, B_YB, C_YB), sig, sig, hm))
        b_ch = np.linalg.norm(B_fourier_lattice(SITES_YB['mu_chain'],  sc, (A_YB, B_YB, C_YB), sig, sig, hm))
    iso_mu_ap[sig] = b_ap
    iso_mu_rms[sig] = np.sqrt(0.6 * b_ch**2 + 0.4 * b_ap**2)

assert abs(iso_mu_ap[0.0] - 226.6) < 0.8
assert abs(iso_mu_ap[0.40] - 261.2) < 0.8 and abs(iso_mu_ap[0.60] - 239.1) < 0.8
assert iso_mu_ap[0.60] < iso_mu_ap[0.40] and iso_mu_rms[0.60] < iso_mu_rms[0.40]
print(f"  [1B-i]  Isotropic near-field non-monotonicity (YBCO TLC mu_ap, d(mu_ap,O4)=1.088 A):")
print(f"          sig=0.0->0.40->0.60->1.00 A: |B(mu_ap)| = {iso_mu_ap[0.0]:.1f} -> {iso_mu_ap[0.40]:.1f} -> {iso_mu_ap[0.60]:.1f} -> {iso_mu_ap[1.00]:.1f} G")
print(f"          B_mu,rms = {iso_mu_rms[0.0]:.1f} -> {iso_mu_rms[0.40]:.1f} -> {iso_mu_rms[0.60]:.1f} -> {iso_mu_rms[1.00]:.1f} G (NON-MONOTONIC!)")

# 1B(ii): Anisotropic vertex self-field cancellation — Hg1201 TLC at sigma_c = 0.20 A & full zero locus
segs_tlc_1 = make_hg1201_TLC(1.0)
M100_tlc_1 = M_perp_in_muB(G100_h, segs_tlc_1)
M003_tlc_1 = M_perp_in_muB(G003_h, segs_tlc_1)
M002_tlc_1 = M_perp_in_muB(G002_h, segs_tlc_1)
I_tlc_convB = np.sqrt(SIG_SF100_CONVB / SIGMA_PREFACTOR_MB) / np.linalg.norm(M100_tlc_1)
segs_tlc_B = make_hg1201_TLC(I_tlc_convB)

# Precompute Fourier grid for Hg1201 pure TLC (HKL=(24,24,52) -> converged to <1e-6 down to 0.12 A!)
Gab2_ht, Gz2_ht, sn_ht, W_ht = precompute_fourier_grid(segs_tlc_B, (A_HG, A_HG, C_HG), SITES_HG, HKL_max=(24, 24, 52))
idx_ht = {k: i for i, k in enumerate(sn_ht)}

def tlc_eval_pair(sab, sc):
    ff100 = np.exp(-0.5 * sab**2 * G100_h[0]**2)
    ff003 = np.exp(-0.5 * sc**2 * G003_h[2]**2)
    if sab == 0.0 and sc == 0.0:
        B_O2 = biot_savart_lattice(SITES_HG['O(2)ap'], segs_tlc_B, (A_HG, A_HG, C_HG), N_max=(10, 10, 4))
        B_Ba = biot_savart_lattice(SITES_HG['Ba'], segs_tlc_B, (A_HG, A_HG, C_HG), N_max=(10, 10, 4))
    else:
        B_b = eval_fourier_batch(Gab2_ht, Gz2_ht, W_ht, np.array([sab]), np.array([sc]))[:, :, 0] / ff100
        B_O2 = B_b[idx_ht['O(2)ap']]
        B_Ba = B_b[idx_ht['Ba']]
    sig003 = np.sum(np.abs(M003_tlc_1)**2) * ((I_tlc_convB / ff100)**2) * (ff003**2) * SIGMA_PREFACTOR_MB
    return B_O2, B_Ba, sig003

B_O2_aniso, B_Ba_aniso, s003_aniso = tlc_eval_pair(1.05, 0.20)
bO2_105, bBa_105 = np.linalg.norm(B_O2_aniso), np.linalg.norm(B_Ba_aniso)
assert bO2_105 < 2.0 and bBa_105 > 1450.0 and s003_aniso > 50.0

# Exact zero-locus roots across sigma_c in [0.15, 0.60] A
zero_roots = []
for sc in [0.15, 0.20, 0.25, 0.30, 0.40, 0.60]:
    xs = np.linspace(sc, 1.25, 45)
    B_batch = eval_fourier_batch(Gab2_ht, Gz2_ht, W_ht, xs, np.full_like(xs, sc))
    ff100_v = np.exp(-0.5 * (xs**2) * G100_h[0]**2)
    signed_O2 = (B_batch[idx_ht['O(2)ap'], 0, :] + B_batch[idx_ht['O(2)ap'], 1, :]) / (np.sqrt(2.0) * ff100_v)
    for i in range(len(xs) - 1):
        if signed_O2[i] * signed_O2[i+1] <= 0:
            r = brentq(lambda x: (tlc_eval_pair(x, sc)[0][0] + tlc_eval_pair(x, sc)[0][1]) / np.sqrt(2.0),
                       xs[i], xs[i+1], xtol=1e-4)
            bo2, bba, s3 = tlc_eval_pair(r, sc)
            zero_roots.append((sc, r, np.linalg.norm(bo2), np.linalg.norm(bba), s3))

# Confirm no zero roots for sc >= 0.30 A, and exact double zero at sc=0.20 A:
roots_020 = [z for z in zero_roots if abs(z[0] - 0.20) < 1e-6]
assert len(roots_020) == 2 and abs(roots_020[0][1] - 0.280) < 0.005 and abs(roots_020[1][1] - 1.053) < 0.005
assert all(z[0] < 0.30 for z in zero_roots)
min_Ba_zero = min(z[3] for z in zero_roots)
min_s003_zero = min(z[4] for z in zero_roots)
assert min_Ba_zero > 360.0 and min_s003_zero > 3.30
print(f"  [1B-ii] Anisotropic vertex cancellation (Hg1201 TLC, fixed sig_SF(100)=5.91 mb):")
print(f"          At (1.05, 0.20) A: |B(O2)| = {bO2_105:.1f} G [thin-wire 265.7 G], |B(Ba)| = {bBa_105:.1f} G, sig(0,0,3) = {s003_aniso:.1f} mb")
print(f"          Exact B(O2)=0 double root at sc=0.20 A: sab = {roots_020[0][1]:.3f} A (Ba={roots_020[0][3]:.1f} G, s003={roots_020[0][4]:.2f} mb) & {roots_020[1][1]:.3f} A (Ba={roots_020[1][3]:.1f} G, s003={roots_020[1][4]:.1f} mb)")
print(f"          Zero locus closes below sc=0.30 A; along entire locus (sc>=0.15 A): |B(Ba)| >= {min_Ba_zero:.1f} G, sig(0,0,3) >= {min_s003_zero:.2f} mb")


# =============================================================================
# PART 2: THEOREM 2 — Hg1201 TLC (0,0,L) THEOREM, TABLE 1 AUDIT & CuO6 FINITE-WIDTH MINIMAX
# =============================================================================
print("\n" + "=" * 78)
print("PART 2: THEOREM 2 — Hg1201 TLC, TABLE 1 AUDIT & CuO6 THIN-WIRE + FINITE-WIDTH BOUNDS")
print("=" * 78)

assert check_kirchhoff(segs_tlc_1, (A_HG, A_HG, C_HG)) < 1e-14
assert np.linalg.norm(net_dipole_muB(segs_tlc_1)) < 1e-15

phi_tlc_exact = np.degrees(np.arctan(2.0 * np.sqrt(2.0) * H_AP_HG / A_HG))
phi_tlc_num = np.degrees(np.arctan(np.sqrt(2.0) * abs(M100_tlc_1[1]) / abs(M100_tlc_1[2])))
assert abs(phi_tlc_exact - phi_tlc_num) < 1e-12 and abs(phi_tlc_exact - 63.54) < 0.01

segs_tlc_admix = make_hg1201_TLC(1.0, I_pl=-0.73)
Mb100_sq_pure = abs(M100_tlc_1[1])**2
Mb100_sq_admix = abs(M_perp_in_muB(G100_h, segs_tlc_admix)[1])**2
assert abs(Mb100_sq_pure - Mb100_sq_admix) < 1e-14

ratios_00L = {}
for L in [1, 2, 3, 4]:
    GL = np.array([0.0, 0.0, 2 * np.pi * L / C_HG])
    alpha = 2 * np.pi * L * (H_AP_HG / C_HG)
    r_analytic = 2.0 * (np.pi ** 2) * (((1.0 - np.sin(alpha) / alpha) / alpha) ** 2)
    r_num = np.sum(np.abs(M_perp_in_muB(GL, segs_tlc_1)) ** 2) / Mb100_sq_pure
    r_admix = np.sum(np.abs(M_perp_in_muB(GL, segs_tlc_admix)) ** 2) / Mb100_sq_admix
    assert abs(r_analytic - r_num) < 1e-12 and abs(r_analytic - r_admix) < 1e-12
    ratios_00L[L] = r_analytic
assert abs(ratios_00L[1] - 1.3046) < 1e-3 and abs(ratios_00L[2] - 1.9053) < 1e-3 and abs(ratios_00L[3] - 0.8485) < 1e-3
print(f"  [2A] Exact TLC tilt phi_TLC = {phi_tlc_exact:.2f} deg; admixture-invariant (0,0,L)/(1,0,0) = {[round(float(ratios_00L[L]), 4) for L in [1,2,3,4]]}")

# D7 (0,0,3) polarization predictions vs Tang Fig. S4(a)-(c)
k_i_D7 = 2 * np.pi / 3.1
Q003 = 6 * np.pi / C_HG
theta_003 = np.arcsin(Q003 / (2.0 * k_i_D7))
alpha_003 = (np.pi / 2.0) - theta_003 + np.radians(41.6)
fX_003 = 0.5 * (1.0 + np.cos(alpha_003)**2)
fY_003 = 0.5 * (1.0 + np.sin(alpha_003)**2)
fZ_003 = 0.5
fn003_fech = hg1201_FN2(0, 0, 3, 0.300, 0.210, 0.10, 0.5)
fn003_bala = hg1201_FN2(0, 0, 3, 0.298, 0.207, 0.06, 0.5)
fn003_huan = hg1201_FN2(0, 0, 3, 0.2977, 0.205, 0.08, 0.4)
sig003_B = SIG_B100_CONVB * ratios_00L[3]
sig003_A = SIG_B100_CONVA * ratios_00L[3]
sig002_B = SIG_B100_CONVB * ratios_00L[2]
sig002_A = SIG_B100_CONVA * ratios_00L[2]
dFR_Y_low   = (fY_003 * sig003_B) / (fn003_huan * 1000.0)
dFR_Y_high  = (fY_003 * sig003_A) / (fn003_fech * 1000.0)
dFR_YmX_low = ((fY_003 - fX_003) * sig003_B) / (fn003_huan * 1000.0)
assert dFR_Y_low > 0.006 and dFR_Y_high > 0.013 and sig002_B > 6.6
print(f"       D7 (0,0,3): sig_tot = {sig003_B:.2f}-{sig003_A:.2f} mb -> d(1/FR)_Y = {dFR_Y_low*100:.2f}%-{dFR_Y_high*100:.2f}%, dI_SF^Y = {30.5*dFR_Y_low:.2f}-{30.5*dFR_Y_high:.2f} a.u. (Fig S4 span=0.10 a.u.)")
print(f"       D7 (0,0,2): sig_tot = {sig002_B:.2f}-{sig002_A:.2f} mb (stronger than (1,0,0)!)")

# 2B: Tang et al. (2018) Table 1 tilt-angle arithmetic audit
phi_M1_true = np.degrees(np.arctan(np.sqrt(0.58 / 0.20)))
phi_M2_true = np.degrees(np.arctan(np.sqrt(0.68 / 0.24)))
dphi_M1 = np.degrees((np.sqrt(0.58 / 0.20) / (2.0 * (1.0 + 0.58 / 0.20))) * np.hypot(0.14 / 0.58, 0.06 / 0.20))
dphi_M2 = np.degrees((np.sqrt(0.68 / 0.24) / (2.0 * (1.0 + 0.68 / 0.24))) * np.hypot(0.16 / 0.68, 0.09 / 0.24))
phi_M1_nosqrt = np.degrees(np.arctan(0.58 / 0.20))
phi_M2_nosqrt = np.degrees(np.arctan(0.68 / 0.24))
assert abs(phi_M1_true - 59.58) < 0.05 and abs(phi_M1_nosqrt - 70.97) < 0.05
print(f"  [2B] Tang Table 1 audit: M1 = {phi_M1_true:.1f}+/-{dphi_M1:.1f}d [no-sqrt {phi_M1_nosqrt:.1f}d vs 71+/-10d], M2 = {phi_M2_true:.1f}+/-{dphi_M2:.1f}d [no-sqrt {phi_M2_nosqrt:.1f}d vs 69+/-10d]")

# 2C: Pure Hg1201 TLC thin-wire bounds AND full 2D anisotropic finite-width trade-off over [0, 1.20]^2
B_tlc_B_0 = {k: biot_savart_lattice(r, segs_tlc_B, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)) for k, r in SITES_HG.items()}
assert np.linalg.norm(B_tlc_B_0['Cu']) < 1e-8 and np.linalg.norm(B_tlc_B_0['O(1x)']) < 0.5 and np.linalg.norm(B_tlc_B_0['Hg']) < 0.5
bO2_tlc_B = np.linalg.norm(B_tlc_B_0['O(2)ap'])
bBa_tlc_B = np.linalg.norm(B_tlc_B_0['Ba'])
scale_BA = np.sqrt(SIG_SF100_CONVA / SIG_SF100_CONVB)
bO2_tlc_A, bBa_tlc_A = bO2_tlc_B * scale_BA, bBa_tlc_B * scale_BA
wL_O64 = GAMMA_GYRO['17O'] * 6.4e4
tau_O2_tlc_B, tau_O2_tlc_B_slow = exact_redfield_roots(GAMMA_GYRO['17O'], bO2_tlc_B, wL_O64, 10.0)
tau_O2_tlc_A, _                 = exact_redfield_roots(GAMMA_GYRO['17O'], bO2_tlc_A, wL_O64, 10.0)
R1_O2_10ns_B = (GAMMA_GYRO['17O'] * bO2_tlc_B)**2 * 10e-9 / (1.0 + (wL_O64 * 10e-9)**2)
dnu_O2_10ns_B = (GAMMA_GYRO['17O']**2 * 0.5 * bO2_tlc_B**2 * 10e-9) / np.pi
assert 264.0 < bO2_tlc_B < 267.0 and 334.0 < bO2_tlc_A < 337.0

# Vectorized 2D scan of Pure Hg1201 TLC over [0.10, 1.20]^2 (23x23 = 529 points) + (0,0):
g_vals = np.linspace(0.10, 1.20, 23)
sa_g, sc_g = np.meshgrid(g_vals, g_vals, indexing='ij')
sa_f, sc_f = sa_g.ravel(), sc_g.ravel()
B_tlc_grid = eval_fourier_batch(Gab2_ht, Gz2_ht, W_ht, sa_f, sc_f)
ff100_g = np.exp(-0.5 * (sa_f**2) * G100_h[0]**2)
ff003_g = np.exp(-0.5 * (sc_f**2) * G003_h[2]**2)
B_tlc_grid /= ff100_g[None, None, :]
# Verify exact T*I zeros at Cu, O(1), Hg across ALL 529 anisotropic width points:
for inv_site in ['Cu', 'O(1x)', 'O(1y)', 'Hg']:
    assert np.max(np.linalg.norm(B_tlc_grid[idx_ht[inv_site]], axis=0)) < 1e-10

bO2_g = np.linalg.norm(B_tlc_grid[idx_ht['O(2)ap']], axis=0)
bBa_g = np.linalg.norm(B_tlc_grid[idx_ht['Ba']], axis=0)
s003_0_pure = np.sum(np.abs(M003_tlc_1)**2) * (I_tlc_convB**2) * SIGMA_PREFACTOR_MB  # 3.35 mbarn
s003_g = s003_0_pure * (ff003_g / ff100_g)**2

# Include thin-wire (0,0):
bO2_all = np.append(bO2_g, bO2_tlc_B)
bBa_all = np.append(bBa_g, bBa_tlc_B)
s003_all = np.append(s003_g, s003_0_pure)
sa_all = np.append(sa_f, 0.0); sc_all = np.append(sc_f, 0.0)

tlc_min_mm = np.min(np.maximum(bO2_all, bBa_all))
tlc_min_ba = np.min(bBa_all)
mask_030 = s003_all <= 0.30
mask_100 = s003_all <= 1.00
tlc_min_o2_030 = np.min(bO2_all[mask_030])
idx_030 = np.where(mask_030)[0][int(np.argmin(bO2_all[mask_030]))]
tlc_min_o2_100 = np.min(bO2_all[mask_100])
idx_100 = np.where(mask_100)[0][int(np.argmin(bO2_all[mask_100]))]
tau_tlc_030, _ = exact_redfield_roots(GAMMA_GYRO['17O'], tlc_min_o2_030, wL_O64, 10.0)
tau_tlc_100, _ = exact_redfield_roots(GAMMA_GYRO['17O'], tlc_min_o2_100, wL_O64, 10.0)
assert tlc_min_mm > 345.0 and tlc_min_ba > 260.0 and tlc_min_o2_030 > 650.0 and tau_tlc_030 * 1e12 < 2.0
print(f"  [2C] Pure Hg1201 TLC thin-wire (sig=0): |B(O2)| = {bO2_tlc_B:.1f}-{bO2_tlc_A:.1f} G ({bO2_tlc_B/0.4:.0f}-{bO2_tlc_A/0.4:.0f}x Mounce), |B(Ba)| = {bBa_tlc_B:.1f}-{bBa_tlc_A:.1f} G")
print(f"       Pure TLC dynamic 17O(2) (Conv B): 1/T1(6.4T,10ns)={R1_O2_10ns_B:.0f} s^-1, dnu_sec={dnu_O2_10ns_B:.0f} Hz; tau_max(1/T1<=10) = {tau_O2_tlc_B*1e12:.1f}-{tau_O2_tlc_A*1e12:.1f} ps")
print(f"       Pure TLC over ALL (sab,sc) in [0,1.20]^2 (Conv B, 530 pts; exact Cu=O1=Hg=0):")
print(f"         Joint (O2,Ba) minimax >= {tlc_min_mm:.1f} G, |B(Ba)| >= {tlc_min_ba:.1f} G everywhere")
print(f"         Joint (0,0,3)+17O(2): sig(0,0,3)<=0.30 mb -> |B(O2)| >= {tlc_min_o2_030:.1f} G at ({sa_all[idx_030]:.2f},{sc_all[idx_030]:.2f}) A ({tlc_min_o2_030/0.4:.0f}x Mounce, tau_max <= {tau_tlc_030*1e12:.2f} ps)")
print(f"                               sig(0,0,3)<=1.00 mb -> |B(O2)| >= {tlc_min_o2_100:.1f} G at ({sa_all[idx_100]:.2f},{sc_all[idx_100]:.2f}) A ({tlc_min_o2_100/0.4:.0f}x Mounce, tau_max <= {tau_tlc_100*1e12:.2f} ps)")

# 2D: Complete 18-bond CuO6 cycle space — thin-wire AND finite anisotropic widths
verts_oct = {
    0: np.array([0., 0., 0.]),
    1: np.array([+A_HG/2, 0., 0.]), 2: np.array([-A_HG/2, 0., 0.]),
    3: np.array([0., +A_HG/2, 0.]), 4: np.array([0., -A_HG/2, 0.]),
    5: np.array([0., 0., +H_AP_HG]), 6: np.array([0., 0., -H_AP_HG]),
}
edges_oct = [
    (0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
    (1,3),(3,2),(2,4),(4,1),
    (1,5),(3,5),(2,5),(4,5),
    (1,6),(3,6),(2,6),(4,6),
]
B_inc = np.zeros((7, 18)); M_dip_oct = np.zeros((3, 18))
for j, (u, v) in enumerate(edges_oct):
    B_inc[u, j] = -1.0; B_inc[v, j] = +1.0
    M_dip_oct[:, j] = 0.5 * np.cross(verts_oct[u], verts_oct[v])
inv_v = {0:0, 1:2, 2:1, 3:4, 4:3, 5:6, 6:5}
eidx = {e: i for i, e in enumerate(edges_oct)}
TI_mat = np.zeros((18, 18))
for j, (u, v) in enumerate(edges_oct):
    iu, iv = inv_v[u], inv_v[v]
    TI_mat[j, j] = 1.0
    if (iu, iv) in eidx:
        TI_mat[j, eidx[(iu, iv)]] += 1.0
    else:
        TI_mat[j, eidx[(iv, iu)]] -= 1.0

I_UNIT = 1.0e-4
Mb2_tgt = SIG_B100_CONVB / SIGMA_PREFACTOR_MB
Mc2_tgt = SIG_C100_CONVB / SIGMA_PREFACTOR_MB
mc_tgt = np.sqrt(Mc2_tgt)

# Verify dimensions: 9D Kirchhoff+m_FM=0, 6D T*I, 4D strictly (0,0,L)-free T*I
Z_all = null_space(np.vstack([B_inc, M_dip_oct])) * I_UNIT
Z_TI  = null_space(np.vstack([B_inc, M_dip_oct, TI_mat])) * I_UNIT
assert Z_all.shape[1] == 9 and Z_TI.shape[1] == 6
M003_TI = np.column_stack([M_perp_in_muB(G003_h, [(verts_oct[u], verts_oct[v], Z_TI[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(6)])
N003 = null_space(np.vstack([M003_TI.real, M003_TI.imag]))
assert N003.shape[1] == 4

# Verify all 9 modes produce identically ZERO field at Cu, O(1x), O(1y), Hg even at anisotropic widths:
for inv_site in ['Cu', 'O(1x)', 'O(1y)', 'Hg']:
    max_b_inv = max(np.linalg.norm(B_fourier_lattice(SITES_HG[inv_site],
                    [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)],
                    (A_HG, A_HG, C_HG), 0.40, 0.20, (14, 14, 32))) for c in range(9))
    assert max_b_inv < 1e-10

# Exact thin-wire 9D epigraph SLSQP cross-check against exact analytical 2D reduction (Planar P + TLC T):
segs_P = make_planar_theta2(A_HG, A_HG, 0.0, I_UNIT, 'pp')
segs_T = make_hg1201_TLC(I_UNIT, 0.0)
mcP0 = M_perp_in_muB(G100_h, segs_P)[2].imag
mcT0 = M_perp_in_muB(G100_h, segs_T)[2].imag
m003T0 = np.linalg.norm(M_perp_in_muB(G003_h, segs_T))
u11 = np.array([1.0, 1.0, 0.0]) / np.sqrt(2.0)

# Precompute Fourier grids for P and T once (HKL=(24,24,52)):
sites_OB = {'O(2)ap': SITES_HG['O(2)ap'], 'Ba': SITES_HG['Ba']}
Gab2_P, Gz2_P, sn_P, W_P = precompute_fourier_grid(segs_P, (A_HG, A_HG, C_HG), sites_OB, HKL_max=(24, 24, 52))
Gab2_T, Gz2_T, sn_T, W_T = precompute_fourier_grid(segs_T, (A_HG, A_HG, C_HG), sites_OB, HKL_max=(24, 24, 52))

# Thin-wire exact values:
pO0 = float(np.dot(biot_savart_lattice(SITES_HG['O(2)ap'], segs_P, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)), u11))
pB0 = float(np.dot(biot_savart_lattice(SITES_HG['Ba'],     segs_P, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)), u11))
tO0 = float(np.dot(biot_savart_lattice(SITES_HG['O(2)ap'], segs_T, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)), u11))
tB0 = float(np.dot(biot_savart_lattice(SITES_HG['Ba'],     segs_T, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)), u11))

def solve_2mode_exact(pO, pB, tO, tB, sab, sc, S_cap=0.30):
    ff100 = np.exp(-0.5 * sab**2 * G100_h[0]**2)
    ff003 = np.exp(-0.5 * sc**2 * G003_h[2]**2)
    A_O = (mc_tgt / (ff100 * mcP0)) * pO; S_O = tO - (mcT0 / mcP0) * pO
    A_B = (mc_tgt / (ff100 * mcP0)) * pB; S_B = tB - (mcT0 / mcP0) * pB
    cT_max = np.sqrt(S_cap / SIGMA_PREFACTOR_MB) / (m003T0 * ff003) if S_cap > 0 else 0.0
    cands = [-cT_max, 0.0, cT_max]
    for num, den in [(-A_O, S_O), (-A_B, S_B), (A_B - A_O, S_O - S_B), (-A_B - A_O, S_O + S_B),
                     (-(A_O * S_O + A_B * S_B), S_O * S_O + S_B * S_B)]:
        if abs(den) > 1e-12 and abs(num / den) <= cT_max:
            cands.append(num / den)
    mm = min(max(abs(A_O + S_O * c), abs(A_B + S_B * c)) for c in cands)
    quad = min(np.hypot(A_O + S_O * c, A_B + S_B * c) for c in cands)
    o2m = min(abs(A_O + S_O * c) for c in cands)
    ba0 = abs(A_B + S_B * (-A_O / S_O)) if (abs(S_O) > 1e-12 and abs(-A_O / S_O) <= cT_max) else np.inf
    return mm, quad, o2m, ba0, abs(A_O), abs(A_B)

mm0, quad0, o2m0, ba0_0, o4_0, b4_0 = solve_2mode_exact(pO0, pB0, tO0, tB0, 0.0, 0.0, 0.30)
assert abs(o4_0 - 43.85) < 0.2 and abs(b4_0 - 101.82) < 0.3
assert abs(mm0 - 75.35) < 0.2 and abs(quad0 - 105.97) < 0.3 and abs(ba0_0 - 138.68) < 0.3

# Cross-check thin-wire exact 2D analytical mm0 (75.35 G) with full 9D epigraph SLSQP:
M100_a = np.column_stack([M_perp_in_muB(G100_h, [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(9)])
M010_a = np.column_stack([M_perp_in_muB(G010_h, [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(9)])
M003_a = np.column_stack([M_perp_in_muB(G003_h, [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(9)])
BO2_a = np.column_stack([biot_savart_lattice(SITES_HG['O(2)ap'], [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), N_max=(10, 10, 4)) for c in range(9)])
BBa_a = np.column_stack([biot_savart_lattice(SITES_HG['Ba'],     [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), N_max=(10, 10, 4)) for c in range(9)])
Hab_a = 0.5 * (M100_a[1:2,:].conj().T @ M100_a[1:2,:] + M010_a[0:1,:].conj().T @ M010_a[0:1,:]).real / Mb2_tgt
Hc_a  = 0.5 * (M100_a[2:3,:].conj().T @ M100_a[2:3,:] + M010_a[2:3,:].conj().T @ M010_a[2:3,:]).real / Mc2_tgt
H003_a = (M003_a.conj().T @ M003_a).real * SIGMA_PREFACTOR_MB
HO2_a = BO2_a.T @ BO2_a; HBa_a = BBa_a.T @ BBa_a
rng = np.random.default_rng(7)
cons_epi = [
    {'type': 'eq',   'fun': lambda y: y[:9] @ Hab_a @ y[:9] - 1.0},
    {'type': 'eq',   'fun': lambda y: y[:9] @ Hc_a  @ y[:9] - 1.0},
    {'type': 'ineq', 'fun': lambda y: 0.30 - (y[:9] @ H003_a @ y[:9])},
    {'type': 'ineq', 'fun': lambda y: (y[9]**2 - y[:9] @ HO2_a @ y[:9]) / 1e4},
    {'type': 'ineq', 'fun': lambda y: (y[9]**2 - y[:9] @ HBa_a @ y[:9]) / 1e4},
]
epi_best = np.inf
for _ in range(12):
    y0 = np.append(rng.normal(size=9), 100.0)
    r = minimize(lambda y: y[9], y0, method='SLSQP', constraints=cons_epi, options={'ftol': 1e-11, 'maxiter': 400})
    x = r.x[:9]
    if abs(x @ Hab_a @ x - 1) < 1e-3 and abs(x @ Hc_a @ x - 1) < 1e-3 and (x @ H003_a @ x) <= 0.305:
        epi_best = min(epi_best, max(np.sqrt(max(0., x @ HO2_a @ x)), np.sqrt(max(0., x @ HBa_a @ x))))
assert abs(epi_best - mm0) < 0.05, f"Epigraph SLSQP {epi_best} != analytical {mm0}"

# Also cross-check full 9D epigraph SLSQP at anisotropic finite width (0.40, 0.20) A:
ff100_42 = np.exp(-0.5 * (0.40**2) * G100_h[0]**2)
ff003_42 = np.exp(-0.5 * (0.20**2) * G003_h[2]**2)
BO2_42 = np.column_stack([B_fourier_lattice(SITES_HG['O(2)ap'], [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), 0.40, 0.20, (14, 14, 34)) for c in range(9)])
BBa_42 = np.column_stack([B_fourier_lattice(SITES_HG['Ba'],     [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), 0.40, 0.20, (14, 14, 34)) for c in range(9)])
HO2_42 = BO2_42.T @ BO2_42; HBa_42 = BBa_42.T @ BBa_42
Hab_42 = Hab_a * (ff100_42**2); Hc_42 = Hc_a * (ff100_42**2); H003_42 = H003_a * (ff003_42**2)
cons_epi_42 = [
    {'type': 'eq',   'fun': lambda y: y[:9] @ Hab_42 @ y[:9] - 1.0},
    {'type': 'eq',   'fun': lambda y: y[:9] @ Hc_42  @ y[:9] - 1.0},
    {'type': 'ineq', 'fun': lambda y: 0.30 - (y[:9] @ H003_42 @ y[:9])},
    {'type': 'ineq', 'fun': lambda y: (y[9]**2 - y[:9] @ HO2_42 @ y[:9]) / 1e4},
    {'type': 'ineq', 'fun': lambda y: (y[9]**2 - y[:9] @ HBa_42 @ y[:9]) / 1e4},
]
epi_best_42 = np.inf
for _ in range(12):
    y0 = np.append(rng.normal(size=9) / ff100_42, 60.0)
    r = minimize(lambda y: y[9], y0, method='SLSQP', constraints=cons_epi_42, options={'ftol': 1e-11, 'maxiter': 400})
    x = r.x[:9]
    if abs(x @ Hab_42 @ x - 1) < 1e-3 and abs(x @ Hc_42 @ x - 1) < 1e-3 and (x @ H003_42 @ x) <= 0.305:
        epi_best_42 = min(epi_best_42, max(np.sqrt(max(0., x @ HO2_42 @ x)), np.sqrt(max(0., x @ HBa_42 @ x))))


# Vectorized 2D finite-width CuO6 recomputation over [0.10, 1.20]^2 (23x23 = 529 pts):
BP_grid = eval_fourier_batch(Gab2_P, Gz2_P, W_P, sa_f, sc_f)
BT_grid = eval_fourier_batch(Gab2_T, Gz2_T, W_T, sa_f, sc_f)
pO_v = (BP_grid[0, 0, :] + BP_grid[0, 1, :]) / np.sqrt(2.0)
pB_v = (BP_grid[1, 0, :] + BP_grid[1, 1, :]) / np.sqrt(2.0)
tO_v = (BT_grid[0, 0, :] + BT_grid[0, 1, :]) / np.sqrt(2.0)
tB_v = (BT_grid[1, 0, :] + BT_grid[1, 1, :]) / np.sqrt(2.0)

def box_summary(mask, S_cap=0.30, include_thin=False):
    res = [solve_2mode_exact(pO_v[i], pB_v[i], tO_v[i], tB_v[i], sa_f[i], sc_f[i], S_cap) + (sa_f[i], sc_f[i])
           for i in np.where(mask)[0]]
    if include_thin:
        res.append(solve_2mode_exact(pO0, pB0, tO0, tB0, 0.0, 0.0, S_cap) + (0.0, 0.0))
    best_mm = min(res, key=lambda r: r[0])
    best_4O = min(res, key=lambda r: r[4])
    best_4B = min(res, key=lambda r: r[5])
    return best_mm, best_4O, best_4B

mask_iso = np.abs(sa_f - sc_f) < 1e-9
mask_orb = (sa_f >= 0.20 - 1e-9) & (sa_f <= 1.00 + 1e-9) & (sc_f >= 0.20 - 1e-9) & (sc_f <= 1.00 + 1e-9)
mask_ext = np.ones(len(sa_f), dtype=bool)

iso_mm, iso_4O, iso_4B = box_summary(mask_iso, 0.30, include_thin=True)
orb_mm, orb_4O, orb_4B = box_summary(mask_orb, 0.30, include_thin=False)
ext_mm, ext_4O, ext_4B = box_summary(mask_ext, 0.30, include_thin=False)
ext_mm_010, _, _ = box_summary(mask_ext, 0.10, include_thin=False)
ext_mm_050, _, _ = box_summary(mask_ext, 0.50, include_thin=False)
ext_mm_100, _, _ = box_summary(mask_ext, 1.00, include_thin=False)

assert abs(iso_mm[0] - 75.35) < 0.2 and abs(iso_4O[4] - 43.85) < 0.2 and abs(iso_4B[5] - 101.82) < 0.3
assert 40.5 < orb_4O[4] < 42.0 and 106.0 < orb_4B[5] < 109.0 and 29.0 < orb_mm[0] < 33.0
assert abs(epi_best_42 - orb_mm[0]) < 0.05, f"Aniso 9D epigraph {epi_best_42} != analytical {orb_mm[0]}"
assert 38.0 < ext_4O[4] < 39.5 and 91.0 < ext_4B[5] < 93.0 and 26.5 < ext_mm[0] < 28.0
assert ext_mm_010[0] > 55.0 and ext_mm_050[0] < 10.0 and ext_mm_100[0] < 0.5

tau_4d_thin, _ = exact_redfield_roots(GAMMA_GYRO['17O'], o4_0, wL_O64, 10.0)
tau_4d_ext,  _ = exact_redfield_roots(GAMMA_GYRO['17O'], ext_4O[4], wL_O64, 10.0)
print(f"  [2D] 18-bond CuO6 thin-wire (sig=0): 4D (00L)-free |B(O2)|>={o4_0:.1f} G ({o4_0/0.4:.0f}x Mounce), |B(Ba)|>={b4_0:.1f} G; 9D exact minimax={mm0:.1f} G (epigraph={epi_best:.1f} G), Ba@O2=0={ba0_0:.1f} G")
print(f"       Isotropic [0, 1.2] A:    4D |B(O2)|>={iso_4O[4]:.1f} G, |B(Ba)|>={iso_4B[5]:.1f} G; 9D minimax={iso_mm[0]:.1f} G (at sig=0)")
print(f"       Orbital [0.2, 1.0]^2 A:  4D |B(O2)|>={orb_4O[4]:.1f} G ({orb_4O[4]/0.4:.0f}x Mounce), |B(Ba)|>={orb_4B[5]:.1f} G; 9D minimax={orb_mm[0]:.1f} G at ({orb_mm[6]:.2f},{orb_mm[7]:.2f}) [9D epigraph={epi_best_42:.1f} G]")
print(f"       Extended [0.1, 1.2]^2 A: 4D |B(O2)|>={ext_4O[4]:.1f} G ({ext_4O[4]/0.4:.0f}x Mounce), |B(Ba)|>={ext_4B[5]:.1f} G; 9D minimax={ext_mm[0]:.1f} G at ({ext_mm[6]:.2f},{ext_mm[7]:.2f})")
print(f"       9D sensitivity to sig(0,0,3) cap on [0.1,1.2]^2: <=0.10mb -> {ext_mm_010[0]:.1f} G, <=0.30mb -> {ext_mm[0]:.1f} G, <=0.50mb -> {ext_mm_050[0]:.1f} G, <=1.00mb -> {ext_mm_100[0]:.2f} G")
print(f"       4D (00L)-free dynamic 17O(2) (1/T1<=10 s^-1): tau_max = {tau_4d_thin*1e12:.0f} ps (thin-wire) to {tau_4d_ext*1e12:.0f} ps (extended) [leaves >10 ps window!]")


# =============================================================================
# PART 3: THEOREM 3 — YBCO 2'22' SYMMETRY, STATIC FINITE-WIDTH & NARROWED DYNAMIC MAP
# =============================================================================
print("\n" + "=" * 78)
print("PART 3: THEOREM 3 — YBCO BILAYERS: STATIC FINITE-WIDTH & DYNAMIC-WINDOW MAP")
print("=" * 78)

G100_y = np.array([2 * np.pi / A_YB, 0.0, 0.0])
G010_y = np.array([0.0, 2 * np.pi / B_YB, 0.0])
G101_y = np.array([2 * np.pi / A_YB, 0.0, 2 * np.pi / C_YB])
G002_y = np.array([0.0, 0.0, 4 * np.pi / C_YB])

ybco_configs = [
    ("Crisscross FLAT (I_ap=0)",    False, make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', False) + make_ybco_layer(-1, 1.0,  0.0, '(+a,+b)', False)),
    ("Crisscross BUCKLED (I_ap=0)", True,  make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0,  0.0, '(+a,+b)', True)),
    ("Crisscross PYR (I_ap=+I_pl)", True,  make_ybco_layer(+1, 1.0, +1.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0, +1.0, '(+a,+b)', True)),
    ("Crisscross PYR (I_ap=-I_pl)", True,  make_ybco_layer(+1, 1.0, -1.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0, -1.0, '(+a,+b)', True)),
    ("Parallel FLAT (I_ap=0)",      False, make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', False) + make_ybco_layer(-1, 1.0,  0.0, '(-a,+b)', False)),
    ("Parallel BUCKLED (I_ap=0)",   True,  make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0,  0.0, '(-a,+b)', True)),
    ("Parallel PYR (I_ap=+I_pl)",   True,  make_ybco_layer(+1, 1.0, +1.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0, +1.0, '(-a,+b)', True)),
    ("Antiparallel FLAT (T2=-T1)",  False, make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', False) + make_ybco_layer(-1, 1.0,  0.0, '(+a,-b)', False)),
    ("YBCO TLC 2-face (Croft f)",   True,  make_ybco_TLC(1.0, True)),
]

# Vectorized 2D grid for all 9 YBCO models over [0.15, 1.20]^2 (10x10 = 100 pts) + thin-wire (0,0):
yb_vals = np.array([0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.80, 1.00, 1.20])
ysa_g, ysc_g = np.meshgrid(yb_vals, yb_vals, indexing='ij')
ysa_f, ysc_f = ysa_g.ravel(), ysc_g.ravel()
ff011_yb_f = np.exp(-0.5 * (ysa_f**2 * G011_y[1]**2 + ysc_f**2 * G011_y[2]**2))
ff002_yb_f = np.exp(-0.5 * (ysc_f**2 * G002_y[2]**2))

yb_summary = {}
for name, is_buckled, s1 in ybco_configs:
    assert check_kirchhoff(s1, (A_YB, B_YB, C_YB)) < 1e-13
    scale = M011_tgt_yb / np.linalg.norm(M_perp_in_muB(G011_y, s1))
    sc_segs = [(r1, r2, I * scale) for r1, r2, I in s1]
    mtot = net_dipole_muB(sc_segs)
    mu0M = B0_YB_G * mtot
    sites_eval = dict(SITES_YB)
    if not is_buckled:
        sites_eval['O(2)[a]'] = np.array([A_YB / 2.0, 0.0, Z_CU2_YB])
        sites_eval['O(3)[b]'] = np.array([0.0, B_YB / 2.0, Z_CU2_YB])
    Bd0 = {k: biot_savart_lattice(r, sc_segs, (A_YB, B_YB, C_YB), N_max=(10, 10, 4)) - (2.0 / 3.0) * mu0M
           for k, r in sites_eval.items()}
    sig002_0 = np.sum(np.abs(M_perp_in_muB(G002_y, sc_segs))**2) * SIGMA_PREFACTOR_MB
    bmu_rms_0 = np.sqrt(0.6 * np.sum(Bd0['mu_chain']**2) + 0.4 * np.sum(Bd0['mu_apical']**2))
    Ic100 = abs(M_perp_in_muB(G100_y, sc_segs)[2])**2
    Ic010 = abs(M_perp_in_muB(G010_y, sc_segs)[2])**2
    Ic011 = abs(M_perp_in_muB(G011_y, sc_segs)[2])**2
    Ic101 = abs(M_perp_in_muB(G101_y, sc_segs)[2])**2

    # Fast batch Fourier over 100 anisotropic widths:
    Gab2_y, Gz2_y, sn_y, W_y = precompute_fourier_grid(sc_segs, (A_YB, B_YB, C_YB), sites_eval, HKL_max=(18, 18, 40))
    idx_y = {k: i for i, k in enumerate(sn_y)}
    B_batch_y = eval_fourier_batch(Gab2_y, Gz2_y, W_y, ysa_f, ysc_f) / ff011_yb_f[None, None, :]

    all_pts = [((0.0, 0.0), Bd0, sig002_0)] + [
        ((ysa_f[p], ysc_f[p]), {k: B_batch_y[idx_y[k], :, p] for k in sn_y}, sig002_0 * (ff002_yb_f[p] / ff011_yb_f[p])**2)
        for p in range(len(ysa_f))
    ]
    max_tau_base = (-1.0, None)   # Using 89Y, 137Ba, 63Cu, LF-uSR, 17O(2) secular T2
    max_tau_17O  = (-1.0, None)   # Also including 17O 1/T1 <= 30 s^-1 (Zhu Table II)
    min_wu_exc   = (np.inf, None) # Wu 2015 joint static O(4)<0.3 G & O(2)<4.0 G
    min_s002     = np.inf
    thin_tau_base = None; thin_tau_17O = None; thin_slow_bridge = None

    for (sab, sc), Bd, s002 in all_pts:
        min_s002 = min(min_s002, s002)
        BY_ab  = np.hypot(Bd['Y'][0], Bd['Y'][1])
        BCu_ab = np.hypot(Bd['Cu(2)'][0], Bd['Cu(2)'][1])
        BO2_ab = np.hypot(Bd['O(2)[a]'][0], Bd['O(2)[a]'][1])
        BO4_ab = np.hypot(Bd['O(4)[ap]'][0], Bd['O(4)[ap]'][1])
        BBa_ab = np.hypot(Bd['Ba'][0], Bd['Ba'][1])
        bmu_ab = np.sqrt(0.6 * (Bd['mu_chain'][0]**2 + Bd['mu_chain'][1]**2)
                         + 0.4 * (Bd['mu_apical'][0]**2 + Bd['mu_apical'][1]**2))

        tY, sY     = exact_redfield_roots(GAMMA_GYRO['89Y'],   BY_ab,  GAMMA_GYRO['89Y'] * 7.5e4,  0.02)
        tCu, sCu   = exact_redfield_roots(GAMMA_GYRO['63Cu'],  BCu_ab, 2 * np.pi * 31.5e6,       2000.0)
        tBa, sBa   = exact_redfield_roots(GAMMA_GYRO['137Ba'], BBa_ab, 2 * np.pi * 16.5e6,         20.0)
        tmu, smu   = exact_redfield_roots(GAMMA_GYRO['mu'],    bmu_ab, GAMMA_GYRO['mu'] * 500.0,   1e4)
        tO2_T2     = (np.pi * 1000.0) / (GAMMA_GYRO['17O']**2 * 0.5 * BO2_ab**2) if BO2_ab > 0.5 else np.inf
        tO4_T2     = (np.pi * 400.0)  / (GAMMA_GYRO['17O']**2 * 0.5 * BO4_ab**2) if BO4_ab > 0.5 else np.inf
        tO2_T1, _  = exact_redfield_roots(GAMMA_GYRO['17O'],   BO2_ab, GAMMA_GYRO['17O'] * 12e4,   30.0)
        tO4_T1, _  = exact_redfield_roots(GAMMA_GYRO['17O'],   BO4_ab, GAMMA_GYRO['17O'] * 12e4,   30.0)

        t_base_list = [tY, tCu, tBa, tmu, tO2_T2]
        t_base = min(t_base_list)
        l_base = ['Y', 'Cu', 'Ba', 'mu', 'O2_T2'][int(np.argmin(t_base_list))]
        t_17O_list = t_base_list + [tO2_T1, tO4_T1]
        t_17O = min(t_17O_list)
        l_17O = ['Y', 'Cu', 'Ba', 'mu', 'O2_T2', 'O2_T1', 'O4_T1'][int(np.argmin(t_17O_list))]
        if sab == 0.0 and sc == 0.0:
            thin_tau_base = (t_base * 1e12, l_base)
            thin_tau_17O  = (t_17O * 1e12, l_17O)
            # Check secular T2 bridges slow root into static regime:
            slow_max = max(sY, sCu, sBa, smu)
            t2_bridge = min(tO2_T2, tO4_T2)
            thin_slow_bridge = (slow_max, t2_bridge)
        if t_base * 1e12 > max_tau_base[0]:
            max_tau_base = (t_base * 1e12, (sab, sc, l_base))
        if t_17O * 1e12 > max_tau_17O[0]:
            max_tau_17O = (t_17O * 1e12, (sab, sc, l_17O))
        wu_exc = max(np.linalg.norm(Bd['O(4)[ap]']) / 0.3, np.linalg.norm(Bd['O(2)[a]']) / 4.0)
        if wu_exc < min_wu_exc[0]:
            min_wu_exc = (wu_exc, (sab, sc))

    yb_summary[name] = (mtot, Bd0, bmu_rms_0, sig002_0, Ic100, Ic010, Ic011, Ic101,
                        thin_tau_base, max_tau_base, thin_tau_17O, max_tau_17O, min_wu_exc, min_s002, thin_slow_bridge)
    print(f"  {name:27s}: |mFM|={np.linalg.norm(mtot):.4f} | Y={np.linalg.norm(Bd0['Y']):5.1f} Cu={np.linalg.norm(Bd0['Cu(2)']):5.1f} O2={np.linalg.norm(Bd0['O(2)[a]']):5.1f} O4={np.linalg.norm(Bd0['O(4)[ap]']):5.1f} Ba={np.linalg.norm(Bd0['Ba']):5.1f} mu={bmu_rms_0:5.1f} G | (002)={sig002_0:.2f} [min {min_s002:.2f}]")
    print(f"     -> Wu2015 static exc >= {min_wu_exc[0]:5.1f}x @({min_wu_exc[1][0]:.2f},{min_wu_exc[1][1]:.2f}) | tau_max(thin)={thin_tau_base[0]:6.2f} ps ({thin_tau_base[1]:2s}) | MAX over [0,1.2]^2={max_tau_base[0]:6.2f} ps @({max_tau_base[1][0]:.2f},{max_tau_base[1][1]:.2f},{max_tau_base[1][2]}) | w/17O_T1: {max_tau_17O[0]:6.2f} ps")

# Assertions for Theorem 3:
cf = yb_summary["Crisscross FLAT (I_ap=0)"]
cb = yb_summary["Crisscross BUCKLED (I_ap=0)"]
cp = yb_summary["Crisscross PYR (I_ap=+I_pl)"]
cm = yb_summary["Crisscross PYR (I_ap=-I_pl)"]
pf = yb_summary["Parallel FLAT (I_ap=0)"]
pb = yb_summary["Parallel BUCKLED (I_ap=0)"]
pp = yb_summary["Parallel PYR (I_ap=+I_pl)"]
af = yb_summary["Antiparallel FLAT (T2=-T1)"]
tl = yb_summary["YBCO TLC 2-face (Croft f)"]

assert np.linalg.norm(cf[0]) < 1e-14 and abs(np.linalg.norm(cf[1]['Y']) - 104.2) < 0.5
assert abs(cb[0][1] - 0.0373) < 0.001 and abs(np.linalg.norm(cb[1]['Y']) - 135.6) < 0.8
assert abs(abs(cp[0][1]) - 0.2850) < 0.002 and cp[3] > 4.0 and cp[2] > 275.0
assert abs(abs(cm[0][1]) - 0.2539) < 0.002 and cm[3] > 3.0 and cm[6] / cm[7] > 80.0
assert np.linalg.norm(pb[0]) < 1e-14 and np.linalg.norm(pb[1]['Y']) < 0.2 and abs(pb[4] / pb[5] - 1.0) < 0.05
assert cf[5] < 1e-4 * cf[4]
assert np.linalg.norm(tl[0]) < 1e-14 and tl[2] > 145.0 and tl[3] > 1.8

# All 9 models exceed Wu et al. (2015) static 17O NMR by >= 70x across ALL anisotropic widths [0, 1.2]^2:
for nm, tup in yb_summary.items():
    assert tup[12][0] > 70.0, f"{nm} Wu exceedance too low: {tup[12]}"
    # Secular T2 bridges slow Redfield root into static regime (t2_bridge < slow_max):
    assert tup[14][1] < tup[14][0], f"{nm} slow root not bridged: {tup[14]}"

# Models dynamically closed (< 10 ps) across ALL widths [0, 1.2]^2:
assert cf[9][0] < 1.5 and cb[9][0] < 2.0 and cm[9][0] < 3.0 and af[9][0] < 1.0
# Weak YBCO_6.85 (0.4 mbarn) flat crisscrossed still < 10 ps across ALL widths:
tau_cf_04_thin = cf[8][0] * (1.5 / 0.4)
tau_cf_04_max  = cf[9][0] * (1.5 / 0.4)
assert tau_cf_04_thin < 4.1 and tau_cf_04_max < 5.5

# Models leaving an allowed fast window > 10 ps (while ruling out 5-25 ns):
assert 600.0 < pf[8][0] < 650.0 and 860.0 < pb[8][0] < 900.0 and 70.0 < tl[8][0] < 76.0
assert pb[9][0] < 1000.0  # Still rules out Zhang/Zhu 5-25 ns by >5x across all widths

# Print & assert explicit 10 ns diagnostic rates for Crisscross FLAT, Parallel BUCKLED, YBCO TLC:
tau10 = 10.0e-9
BY_cf = np.hypot(cf[1]['Y'][0], cf[1]['Y'][1])
R1_Y10_cf = (GAMMA_GYRO['89Y'] * BY_cf)**2 * tau10 / (1.0 + (GAMMA_GYRO['89Y'] * 7.5e4 * tau10)**2)
_, tau_slow_Y_cf = exact_redfield_roots(GAMMA_GYRO['89Y'], BY_cf, GAMMA_GYRO['89Y'] * 7.5e4, 0.02)
BBa_cf = np.hypot(cf[1]['Ba'][0], cf[1]['Ba'][1])
R1_Ba10_cf = (GAMMA_GYRO['137Ba'] * BBa_cf)**2 * tau10 / (1.0 + (2 * np.pi * 16.5e6 * tau10)**2)
BBa_pb = np.hypot(pb[1]['Ba'][0], pb[1]['Ba'][1])
BCu_pb = np.hypot(pb[1]['Cu(2)'][0], pb[1]['Cu(2)'][1])
R1_Ba10_pb = (GAMMA_GYRO['137Ba'] * BBa_pb)**2 * tau10 / (1.0 + (2 * np.pi * 16.5e6 * tau10)**2)
R1_Cu10_pb = (GAMMA_GYRO['63Cu'] * BCu_pb)**2 * tau10 / (1.0 + (2 * np.pi * 31.5e6 * tau10)**2)
BCu_tl = np.hypot(tl[1]['Cu(2)'][0], tl[1]['Cu(2)'][1])
BBa_tl = np.hypot(tl[1]['Ba'][0], tl[1]['Ba'][1])
BO2_tl = np.hypot(tl[1]['O(2)[a]'][0], tl[1]['O(2)[a]'][1])
R1_Cu10_tl = (GAMMA_GYRO['63Cu'] * BCu_tl)**2 * tau10 / (1.0 + (2 * np.pi * 31.5e6 * tau10)**2)
R1_Ba10_tl = (GAMMA_GYRO['137Ba'] * BBa_tl)**2 * tau10 / (1.0 + (2 * np.pi * 16.5e6 * tau10)**2)
R2_O210_tl = (GAMMA_GYRO['17O']**2) * (0.5 * BO2_tl**2) * tau10
assert abs(R1_Y10_cf - 95.4) < 1.0 and tau_slow_Y_cf * 1e6 > 95.0 and R1_Ba10_pb > 105.0 and R2_O210_tl > 6700.0
print(f"  [3B] @10 ns thin-wire rates: Crisscross flat 89Y={R1_Y10_cf:.1f} [0.02] (slow root {tau_slow_Y_cf*1e6:.1f} us), 137Ba={R1_Ba10_cf:.1f} [20];")
print(f"       Parallel buckled 137Ba={R1_Ba10_pb:.1f} [20], 63Cu={R1_Cu10_pb:.0f} [2000]; YBCO TLC 63Cu={R1_Cu10_tl:.0f}, 137Ba={R1_Ba10_tl:.0f}, 17O_T2={R2_O210_tl:.0f} [3142] s^-1")

# Apical muon distance and 3% patch scaling vs Sonier (2009):
d_mu_O4 = np.linalg.norm(SITES_YB['mu_apical'] - SITES_YB['O(4)[ap]'])
B_ap_par = np.linalg.norm(pb[1]['mu_apical'])
B_patch_3pct = B_ap_par / np.sqrt(0.03)
assert abs(d_mu_O4 - 1.088) < 0.005 and abs(B_patch_3pct - 142.7) < 3.0
print(f"  [3C] Crisscross flat @ 0.4 mb (YBCO_6.85): tau_max = {tau_cf_04_thin:.2f} ps (thin-wire), <= {tau_cf_04_max:.2f} ps over [0,1.2]^2 (< 10 ps!)")
print(f"       d(mu_ap, O4) = {d_mu_O4:.3f} A; 3% patch scaling = {B_ap_par:.1f}/sqrt(0.03) = {B_patch_3pct:.1f} G (Sonier 2009: 142 +/- 11 G)")


# =============================================================================
# PART 4: THEOREM 4 — CROFT (2017) VS BOURGES (2018) QUANTITATIVE PND AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("PART 4: THEOREM 4 — CROFT (2017) VS BOURGES (2018) QUANTITATIVE PND AUDIT")
print("=" * 78)

qy_c = 2 * np.pi / b_c
qz_011_c = 2 * np.pi / c_c
qz_012_c = 4 * np.pi / c_c
d_true_frac = 1.0 - 2.0 * 0.3587
M_b011_true = (8.0 / np.pi) * (qy_c / np.hypot(qy_c, qz_011_c)) * abs(np.cos(np.pi * 1 * d_true_frac))
M_b012_true = (8.0 / np.pi) * (qy_c / np.hypot(qy_c, qz_012_c)) * abs(np.cos(np.pi * 2 * d_true_frac))
I_1muB_yb = (1.0 * MU_B) / ((A_YB * B_YB / 8.0) * 1.0e-20)
segs_cc_1muB = make_ybco_layer(+1, I_1muB_yb, 0.0, '(-a,+b)', False) + make_ybco_layer(-1, I_1muB_yb, 0.0, '(+a,+b)', False)
M_cc011_true = np.linalg.norm(M_perp_in_muB(G011_y, segs_cc_1muB))

Mperp_max_654 = np.sqrt(1.0e-3)
Mperp_max_667 = np.sqrt(2.2e-3)
assert abs(Mperp_max_654 / 2.36 - 0.0134) < 0.001 and abs(Mperp_max_667 / 2.36 - 0.0199) < 0.001
m0_654_corr = Mperp_max_654 / M_b011_true
m0_667_corr = Mperp_max_667 / M_b011_true
m0_654_cc   = Mperp_max_654 / M_cc011_true
assert abs(M_b011_true - 1.525) < 0.01 and abs(M_b012_true - 0.432) < 0.01 and abs(m0_654_corr - 0.0207) < 0.001
print(f"  [4A] Bilayer-z (d/c=0.2826): |M_perp(011)|/|m0| = {M_b011_true:.3f} [Croft 2.36], (012) = {M_b012_true:.3f} [1.91], crisscross (011) = {M_cc011_true:.3f}")
print(f"       Corrected inf-xi_c 1-sigma bounds: x=6.54 planar < {m0_654_corr:.3f} muB [0.013], cc < {m0_654_cc:.3f} muB; x=6.67 planar < {m0_667_corr:.3f} muB [0.020]")

fn_table = []
for x_lbl, pars in [
    ("0.48", (0.56, 0.1896, 0.3587, 0.1553, 0.3787, 0.3778, 0.06)),
    ("0.54", (0.54, 0.1886, 0.3580, 0.1560, 0.3786, 0.3778, 0.00)),
    ("0.67", (0.67, 0.1865, 0.3568, 0.1573, 0.3784, 0.3779, 0.00)),
    ("0.93", (0.93, 0.1843, 0.3556, 0.1584, 0.3781, 0.3779, 0.00)),
]:
    occ1, zBa, zCu, zO4, zO2, zO3, occ5 = pars
    f011 = ybco_FN2(0, 1, 1, occ1, zBa, zCu, zO4, zO2, zO3, occ5)
    f101 = ybco_FN2(1, 0, 1, occ1, zBa, zCu, zO4, zO2, zO3, occ5)
    fn_table.append((x_lbl, f011, f101, 0.5 * (f011 + f101)))
assert fn_table[0][1] / fn_table[-1][1] > 3.5 and fn_table[-1][3] > fn_table[0][3]
sig_667_tight = 0.25 * (fn_table[2][1] / 0.28)
assert abs(sig_667_tight - 0.170) < 0.01
print("  [4B] Jorgensen (1990) |F_N(011)|^2 vs x: " +
      ", ".join(f"x={x}: {f011:.3f} (twin {ft:.3f})" for x, f011, _, ft in fn_table) + f" barn; x=6.67 sigma -> +/-{sig_667_tight:.2f} mb")

qy_011 = 2 * np.pi / B_YB
sigma_inst_rad = np.radians(0.57) / (2.0 * np.sqrt(2.0 * np.log(2.0)))
voigt_atten = {xi_c: 1.0 / wofz(1j * (1.0 / (qy_011 * xi_c)) / (np.sqrt(2.0) * sigma_inst_rad)).real
               for xi_c in [130.0, 75.0, 50.0, 30.0, 15.0]}
assert abs(voigt_atten[130.0] - 2.04) < 0.02 and abs(voigt_atten[75.0] - 2.92) < 0.02
sig_654_comb_1sig = 0.133 * voigt_atten[75.0]
m0_654_comb_planar = m0_654_corr * np.sqrt(voigt_atten[75.0])
m0_654_comb_cc     = m0_654_cc * np.sqrt(voigt_atten[75.0])
assert sig_654_comb_1sig < 0.40 and m0_654_comb_planar < 0.036
print(f"  [4C] IN20 (011) Voigt attenuation: xi_c=130A->{voigt_atten[130.0]:.2f}x, 75A->{voigt_atten[75.0]:.2f}x, 50A->{voigt_atten[50.0]:.2f}x, 15A->{voigt_atten[15.0]:.2f}x")
print(f"       Combined x=6.54 1-sigma bounds (d/c + xi_c=75A): sig < {sig_654_comb_1sig:.2f} mb, |m0|_planar < {m0_654_comb_planar:.3f} muB, |m0|_cc < {m0_654_comb_cc:.3f} muB")

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED WITH ZERO WARNINGS in {elapsed:.2f} s!")
print("=" * 78)
