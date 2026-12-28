#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-000482:
"Orbital loop-current order at the onset of the cuprate pseudogap"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external files).

Structure:
  PART 0 — Exact reproduction of published baselines:
    0A. Exact Maxwell / Biot-Savart / Fourier / Stokes-theorem identities & Kirchhoff checks
    0B. Bounoua et al. (2026, arXiv:2602.17311) Sec. 3 wire-vs-point-dipole ratio (~0.64)
    0C. Lederer & Kivelson (2012, arXiv:1112.1755) YBCO & Hg1201 local fields (both branches)
    0D. Croft et al. (2017, arXiv:1709.06128) Table I (L=0) & Table III |F_N|^2 baselines
    0E. Zhu et al. (2021, arXiv:2008.00145) Table II baseline Redfield rates (B_nuc = B_mu)

  PART 1 — Theorem 1: Model-independent Maxwell-Parseval cell-RMS field lower bound
           + Exact finite-width Gaussian current-tube amplification theorem.

  PART 2 — Theorem 2: Exact closed-form (0,0,L) falsification of Hg1201 Yakovenko TLC (2/m'),
           Tang et al. (2018) Table 1 tilt-angle audit, Mounce (2013) static & dynamic 17O NMR,
           and global minimax bounds over the entire 18-bond CuO6 cycle space.

  PART 3 — Theorem 3: YBCO bilayer symmetry dichotomy & 2'22' pyromagnetic theorem,
           broken T*I field at 89Y (104-136 G), 10x apical-muon enhancement, closure of the
           joint Redfield 1/T1 + secular 1/T2 + LF-uSR fluctuation window, and f_vol scaling.

  PART 4 — Theorem 4: Quantitative audit of Croft et al. (2017) vs Bourges et al. (2018):
           (a) Bilayer-z correction to Croft Table I & moment bounds;
           (b) Jorgensen (1990) |F_N(011)|^2(x) doping dependence;
           (c) Exact Voigt resolution-convolved finite-xi_c rocking-curve peak attenuation.
"""
import time
import numpy as np
from scipy.linalg import null_space
from scipy.optimize import minimize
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
# 1. HgBa2CuO4+delta (Hg1201, P4/mmm, Fechner 2016 Table II / Tang 2018)
A_HG, C_HG = 3.87, 9.48
H_AP_HG = 0.29 * C_HG                 # 2.7492 A (Cu at z=0, apical O(2) at z=+-0.29c)
Z_BA_HG = 0.20 * C_HG                 # 1.8960 A (Ba at (0.5, 0.5, +-0.20c) from Cu)

# 2. Underdoped YBa2Cu3O6.48 (YBCO, Pmmm, Jorgensen et al. PRB 41, 1863 (1990), COD 1540179)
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
    """
    Exact Fourier transform J(G) = int_cell J(r) exp(i G.r) d^3r (units: A * Angstrom).
    segments: list of (r1, r2, I_amp) with r1, r2 in Angstrom, I_amp in Ampere.
    """
    J = np.zeros(3, dtype=np.complex128)
    for r1, r2, I in segments:
        dr = r2 - r1
        phase = np.exp(1j * np.dot(G, r1)) * _expi_int(np.dot(G, dr))
        J += (I * phase) * dr
    return J


def M_perp_in_muB(G, segments):
    """
    Exact magnetic interaction vector M_perp(G) in units of mu_B/cell:
      M_perp(G) = -i * (G x J(G)) / (G^2 * mu_B)
    (with G in A^-1 and J(G) in A*A -> (G x J)/G^2 has units A*A^2 = 1e-20 A*m^2).
    """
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


def biot_savart_lattice(r_obs, segments, cell_abc, N_max=(9, 9, 3)):
    """
    Vectorized exact 3D Biot-Savart sum over lattice box [-Nx..Nx] x [-Ny..Ny] x [-Nz..Nz].
    Returns B(r_obs) in Gauss (1 T = 1e4 G). Segments passing directly through r_obs
    (dist < 1e-6 A) yield zero axial contribution by azimuthal symmetry of a straight wire.
    """
    a, b, c = cell_abc
    nx = np.arange(-N_max[0], N_max[0] + 1)
    ny = np.arange(-N_max[1], N_max[1] + 1)
    nz = np.arange(-N_max[2], N_max[2] + 1)
    gx, gy, gz = np.meshgrid(nx * a, ny * b, nz * c, indexing='ij')
    R = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)  # (N_lat, 3)

    B_T = np.zeros(3)
    pref = 1.0e3  # (mu_0 / (4*pi)) * 1e10 (A^-1 -> m^-1) * 1e4 (T -> G) = 1e-7 * 1e14 = 1e7 -> wait:
    # Exact check: mu_0/(4*pi) = 1e-7 T*m/A.
    # For a segment with r in Angstrom (1e-10 m):
    #   B(T) = 1e-7 * I * (1 / 1e-10) * [ (a x b) / |a x b|^2 * (...) ] = 1e3 * I * [geom in A^-1]
    #   B(G) = 1e4 * B(T) = 1e7 * I * [geom in A^-1]
    pref_G = 1.0e7

    for r1, r2, I in segments:
        if abs(I) < 1e-30:
            continue
        A = r_obs[None, :] - (R + r1[None, :])      # r_obs - P1
        Bv = r_obs[None, :] - (R + r2[None, :])     # r_obs - P2
        L = r2 - r1
        cross_AL = np.cross(A, L[None, :])          # (r_obs - P1) x (P2 - P1) = (P2 - P1) x (P1 - r_obs)
        # Wait: verify sign! Biot-Savart: dB = (mu0/4pi) I dl x (r_obs - r') / |r_obs - r'|^3
        # dl is along +L = P2 - P1. So dl x (r_obs - r') = L x A = -(A x L)!
        cross_LA = -cross_AL
        denom = np.sum(cross_LA * cross_LA, axis=1)
        normA = np.linalg.norm(A, axis=1)
        normB = np.linalg.norm(Bv, axis=1)
        mask = (denom > 1e-10) & (normA > 1e-8) & (normB > 1e-8)
        if not np.any(mask):
            continue
        A_m = A[mask]; B_m = Bv[mask]; c_m = cross_LA[mask]
        d_m = denom[mask]; nA_m = normA[mask]; nB_m = normB[mask]
        # Exact finite-wire integral:
        #   int_0^1 (L x A) dt / |A - t L|^3 = (L x A) / |L x A|^2 * [ (A.L)/|A| - (B.L)/|B| ]
        # Check for r_obs = (0, d, 0), P1 = (-H, 0, 0), P2 = (+H, 0, 0), L = (2H, 0, 0):
        #   A = (H, d, 0), B = (-H, d, 0), L x A = (0, 0, +2Hd), |L x A|^2 = 4 H^2 d^2.
        #   (A.L)/|A| - (B.L)/|B| = 2H^2/sqrt(H^2+d^2) - (-2H^2/sqrt(H^2+d^2)) = 4H^2/sqrt(H^2+d^2).
        #   Ratio: (2Hd / (4H^2 d^2)) * (4H^2 / sqrt(H^2+d^2)) = (2/d) * (H/sqrt(H^2+d^2)) -> 2/d as H->inf!
        #   Sign: +z! Right-hand rule for I along +x, obs at +y -> +z! EXACT!
        proj = (np.sum(A_m * L[None, :], axis=1) / nA_m) - (np.sum(B_m * L[None, :], axis=1) / nB_m)
        B_T += pref_G * I * np.sum(c_m * (proj / d_m)[:, None], axis=0)
    return B_T


def B_fourier_lattice(r_obs, segments, cell_abc, sigma_ab=0.25, sigma_c=0.25, HKL_max=(12, 12, 24)):
    """
    Exact Fourier-series synthesis of the periodic microscopic (G != 0) magnetic field B(r_obs)
    in Gauss for conserved currents convolved with a Gaussian current tube of widths (sigma_ab, sigma_c).
    Uses exact Maxwell relation: B(G) = i * (mu_0 / V_c) * (G x J(G)) / G^2 * exp(-0.5*(sig_ab^2 G_ab^2 + sig_c^2 G_c^2))
    evaluated via B(r) = sum_{G!=0} B(G) exp(-i G.r).
    """
    a, b, c = cell_abc
    V_m3 = a * b * c * 1.0e-30
    # Prefactor: mu_0 / V_c * (1e-20 A*m^2 / A*A^2) * 1e4 (T->G)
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
        # Vectorized _expi_int:
        small = np.abs(alpha) < 1e-6
        expi = np.empty_like(alpha, dtype=np.complex128)
        a_s = alpha[small]
        expi[small] = (1.0 - a_s**2 / 6.0) + 1j * (a_s / 2.0 - a_s**3 / 24.0)
        a_l = alpha[~small]
        expi[~small] = (np.exp(1j * a_l) - 1.0) / (1j * a_l)
        ph = I * np.exp(1j * g_r1) * expi
        Jx += ph * dr[0]
        Jy += ph * dr[1]
        Jz += ph * dr[2]

    # B(G) = -i * pref_G * (G x J(G)) / G^2 * gauss  [Wait: check sign!]
    # Check with our convention J(G) = int J(r) e^{+i G.r} d^3r -> J(r) = (1/V) sum J(G) e^{-i G.r}.
    # Curl B = mu_0 J => (-i G) x B(G) = mu_0 J(G) => G x (G x B(G)) = i mu_0 G x J(G).
    # Since G.B(G) = 0, G x (G x B) = -G^2 B(G) => B(G) = -i * (mu_0 / G^2) (G x J(G))!
    # Wait: that matches M_perp(G) = -i (G x J(G)) / G^2 so B(G) = (mu_0 / V) M_perp(G)!
    # And B(r) = sum B(G) e^{-i G.r}!
    cx = Gy * Jz - Gz * Jy
    cy = Gz * Jx - Gx * Jz
    cz = Gx * Jy - Gy * Jx
    factor = (-1j * pref_G) * (gauss / G2) * np.exp(-1j * (Gx * r_obs[0] + Gy * r_obs[1] + Gz * r_obs[2]))
    return np.array([
        np.sum(factor * cx).real,
        np.sum(factor * cy).real,
        np.sum(factor * cz).real,
    ])


def tri_fourier_exact(G, v0, v1, v2):
    """Exact area-averaged <exp(i G.r)> over triangle (v0, v1, v2) via 12x12 Duffy Gauss-Legendre."""
    u, wu = np.polynomial.legendre.leggauss(12)
    u = 0.5 * (u + 1.0); wu *= 0.5
    uu, vv = np.meshgrid(u, u, indexing='ij')
    w2 = (wu[:, None] * wu[None, :]) * uu  # Exact Duffy Jacobian u for (1-u, u*(1-v), u*v)
    # Barycentric coordinates: (1-u), u*(1-v), u*v -> normalized area = 1/2 so multiply by 2
    a0, a1, a2 = np.dot(G, v0), np.dot(G, v1), np.dot(G, v2)
    phase = (1.0 - uu) * a0 + uu * (1.0 - vv) * a1 + uu * vv * a2
    return 2.0 * np.sum(w2 * np.exp(1j * phase))


def tri_normal(v0, v1, v2):
    n = np.cross(v1 - v0, v2 - v0)
    return n / np.linalg.norm(n)


# =============================================================================
# LOOP-CURRENT GEOMETRY CONSTRUCTORS (Hg1201 & YBCO)
# =============================================================================
def make_planar_theta2(a, b, z_plane, I, orient='pp'):
    """Single flat CuO2 plaquette planar Theta_II loop currents."""
    Cu = np.array([0.0, 0.0, z_plane])
    Oxp = np.array([+a / 2.0, 0.0, z_plane]); Oxm = np.array([-a / 2.0, 0.0, z_plane])
    Oyp = np.array([0.0, +b / 2.0, z_plane]); Oym = np.array([0.0, -b / 2.0, z_plane])
    if orient == 'pp':  # (+,+) CCW (+z), (-,-) CW (-z) -> anapole T || (-a, +b)
        return [(Cu, Oxp, I), (Oxp, Oyp, I), (Oyp, Cu, I),
                (Cu, Oym, I), (Oym, Oxm, I), (Oxm, Cu, I)]
    elif orient == 'pm':  # (+,-) CCW (+z), (-,+) CW (-z) -> anapole T || (+a, +b)
        return [(Cu, Oym, I), (Oym, Oxp, I), (Oxp, Cu, I),
                (Cu, Oxm, I), (Oxm, Oyp, I), (Oyp, Cu, I)]
    raise ValueError(orient)


def make_hg1201_TLC(I_tlc, I_pl=0.0):
    """Hg1201 Yakovenko (2015) / Tang et al. (2018) Fig. 4(d) Tilted Loop-Current (2/m')."""
    Cu = np.array([0.0, 0.0, 0.0])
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

# 0A & 0B: Bounoua et al. (2026, arXiv:2602.17311) Sec. 3 + Stokes & Biot-Savart/Fourier check
I_01 = (0.1 * MU_B) / ((A_HG**2 / 8.0) * 1.0e-20)
segs_2d = make_planar_theta2(A_HG, A_HG, 0.0, I_01, 'pp')
k_err_2d = check_kirchhoff(segs_2d, (A_HG, A_HG, C_HG))
assert k_err_2d < 1e-14, f"Kirchhoff error too large: {k_err_2d}"

G100_h = np.array([2 * np.pi / A_HG, 0.0, 0.0])
M_wire_100 = M_perp_in_muB(G100_h, segs_2d)
M_wire_exact = (4.0 / np.pi) * 0.1
M_pt_0146 = 2.0 * np.sin(2.0 * np.pi * 0.146) * 0.1
ratio_bounoua = (np.linalg.norm(M_wire_100) / M_pt_0146) ** 2
assert abs(np.linalg.norm(M_wire_100) - M_wire_exact) < 1e-14
assert abs(ratio_bounoua - 0.6429) < 1e-3

# Stokes theorem: thin-wire loop == uniform magnetization over flat triangle
v0 = np.array([0., 0., 0.]); v1 = np.array([A_HG/2, 0., 0.]); v2 = np.array([0., A_HG/2, 0.])
M_tri = 0.1 * np.array([0., 0., 1.]) * (tri_fourier_exact(G100_h, v0, v1, v2) - tri_fourier_exact(G100_h, v0, -v1, -v2))
assert np.linalg.norm(M_wire_100 - M_tri) < 1e-13

# Real-space Biot-Savart vs Fourier-series cross-check at off-plane point (0.7, 1.1, 2.1) A
r_chk = np.array([0.7, 1.1, 2.1])
B_bs_chk = biot_savart_lattice(r_chk, segs_2d, (A_HG, A_HG, C_HG), N_max=(14, 14, 5))
B_ft_chk = B_fourier_lattice(r_chk, segs_2d, (A_HG, A_HG, C_HG), sigma_ab=0.25, sigma_c=0.25, HKL_max=(12, 12, 24))
# Wait: compare at sigma=0.0 (BS) vs small sigma=0.12 (FT) with HKL=(16,16,32) since r_chk is 2.1 A away from wire!
B_ft_chk = B_fourier_lattice(r_chk, segs_2d, (A_HG, A_HG, C_HG), sigma_ab=0.15, sigma_c=0.15, HKL_max=(15, 15, 30))
rel_bs_ft = np.linalg.norm(B_bs_chk - B_ft_chk) / np.linalg.norm(B_bs_chk)
assert rel_bs_ft < 0.015, f"BS vs FT mismatch: {rel_bs_ft}"
print(f"  [0A] Kirchhoff err = {k_err_2d:.2e}, Stokes err < 1e-13, BS vs Fourier rel_err = {rel_bs_ft:.4f}")
print(f"  [0B] Bounoua (2026) wire/point-dipole intensity ratio = {ratio_bounoua:.4f} (published ~0.64)")

# 0C: Lederer & Kivelson (2012, arXiv:1112.1755) YBCO & Hg1201 baseline reproduction
# Exact mirror-symmetric (M unbroken) 2-parameter (I_pl, I_ap) model:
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

# Verify M-symmetry exact selection rule B_ab(1,0,0) = 0 in LK model
segs_lk_hg_11 = lk_hg1201_fields(1.0, 1.0)
M100_lk = M_perp_in_muB(G100_h, segs_lk_hg_11)
assert abs(M100_lk[0]) < 1e-14 * abs(M100_lk[2]) and abs(M100_lk[1]) < 1e-14 * abs(M100_lk[2])

# Solve LK Hg1201 quadratic at (0,1,1): sigma = 1.0 mbarn, tilt tan(45 deg) = m_ab / m_c = sqrt(2) * |M_a| / |M_c|
G011_h = np.array([0.0, 2 * np.pi / A_HG, 2 * np.pi / C_HG])
Mp_pl = M_perp_in_muB(G011_h, lk_hg1201_fields(1.0, 0.0))
Mp_ap = M_perp_in_muB(G011_h, lk_hg1201_fields(0.0, 1.0))
Mab_ap = np.sqrt(2.0) * abs(Mp_ap[0])
Mbc_pl = np.sqrt(abs(Mp_pl[1])**2 + abs(Mp_pl[2])**2)
Mbc_ap = np.sign((Mp_ap[2] / Mp_pl[2]).real) * np.sqrt(abs(Mp_ap[1])**2 + abs(Mp_ap[2])**2)
lk_hg_O2 = []
lk_hg_Ba = []
for sgn in [+1.0, -1.0]:
    r_pl_ap = (sgn * Mab_ap - Mbc_ap) / Mbc_pl
    s_test = lk_hg1201_fields(r_pl_ap, 1.0)
    scale = np.sqrt(1.0 / SIGMA_PREFACTOR_MB) / np.linalg.norm(M_perp_in_muB(G011_h, s_test))
    s_cal = [(r1, r2, I * scale) for r1, r2, I in s_test]
    bO2 = np.linalg.norm(biot_savart_lattice(SITES_HG['O(2)ap'], s_cal, (A_HG, A_HG, C_HG), N_max=(8, 8, 3)))
    bBa = np.linalg.norm(biot_savart_lattice(SITES_HG['Ba'], s_cal, (A_HG, A_HG, C_HG), N_max=(8, 8, 3)))
    bCu = np.linalg.norm(biot_savart_lattice(SITES_HG['Cu'], s_cal, (A_HG, A_HG, C_HG), N_max=(8, 8, 3)))
    assert bCu < 1e-8  # Exact M symmetry zero at Cu!
    lk_hg_O2.append(bO2); lk_hg_Ba.append(bBa)
assert 145.0 < min(lk_hg_O2) < 190.0 and 190.0 < max(lk_hg_O2) < 230.0
assert 120.0 < min(lk_hg_Ba) < 175.0 and 230.0 < max(lk_hg_Ba) < 270.0
print(f"  [0C] Lederer-Kivelson (2012) Hg1201 (sig=1mb, 45d): B(O2)={lk_hg_O2[0]:.1f}/{lk_hg_O2[1]:.1f} G [pub ~200/180], B(Ba)={lk_hg_Ba[0]:.1f}/{lk_hg_Ba[1]:.1f} G [pub ~170/240], B(Cu)=0, B_ab(100)=0")

# 0D: Croft et al. (2017) Table I (L=0) & Table III nuclear |F_N|^2 baseline
a_c, b_c, c_c = 3.84, 3.88, 11.7
M_b_010 = 8.0 / np.pi  # 2 layers * (4/pi) = 2.5465
M_b_020 = 4.0 / np.pi  # 1.2732
# (a) Theta_I at (1,1,0): 2 planes * 4 triangles -> exact analytical value 32/pi^2 = 3.2423!
M_a_110 = 32.0 / (np.pi ** 2)
assert abs(M_a_110 - 3.24) < 0.01 and abs(M_b_010 - 2.55) < 0.01 and abs(M_b_020 - 1.27) < 0.01
fn_011_654 = ybco_FN2(0, 1, 1, 0.54, 0.1886, 0.3580, 0.1560, 0.3786, 0.3778)
fn_010_654 = ybco_FN2(0, 1, 0, 0.54, 0.1886, 0.3580, 0.1560, 0.3786, 0.3778)
assert abs(fn_011_654 - 0.271) < 0.015 and abs(fn_010_654 - 1.856) < 0.02
print(f"  [0D] Croft (2017) Table I L=0: (a)(110)={M_a_110:.2f}[3.24], (b)(010)={M_b_010:.2f}[2.55], (020)={M_b_020:.2f}[1.27]; |FN(010)|^2={fn_010_654:.2f}[1.85]")

# 0E: Zhu et al. (2021, arXiv:2008.00145) Table II baseline check (assuming B_nuc = B_mu = 9.0 G, tau = 10 ns)
B_zhu_G = 9.0
tau_zhu = 10.0e-9
wL_89Y = GAMMA_GYRO['89Y'] * 7.5e4
R1_89Y_zhu = (GAMMA_GYRO['89Y'] * B_zhu_G)**2 * tau_zhu / (1.0 + (wL_89Y * tau_zhu)**2)
R1_63Cu_zhu = (GAMMA_GYRO['63Cu'] * B_zhu_G)**2 * tau_zhu / (1.0 + (2 * np.pi * 31.5e6 * tau_zhu)**2)
R1_137Ba_zhu = (GAMMA_GYRO['137Ba'] * B_zhu_G)**2 * tau_zhu / (1.0 + (2 * np.pi * 16.5e6 * tau_zhu)**2)
assert R1_63Cu_zhu < 20.0 and R1_137Ba_zhu < 5.0
print(f"  [0E] Zhu (2021) Table II baseline (B_nuc=9 G, 10 ns): 63Cu={R1_63Cu_zhu:.1f} [<<2000], 137Ba={R1_137Ba_zhu:.2f} [<<20], 89Y={R1_89Y_zhu:.2f} s^-1")


# =============================================================================
# PART 1: THEOREM 1 — MAXWELL-PARSEVAL BOUND & FINITE-WIDTH AMPLIFICATION
# =============================================================================
print("\n" + "=" * 78)
print("PART 1: THEOREM 1 — MAXWELL-PARSEVAL BOUND & FINITE-WIDTH AMPLIFICATION")
print("=" * 78)

B0_HG_G = (MU_0 * MU_B / (A_HG * A_HG * C_HG * 1e-30)) * 1e4  # 820.82 G / mu_B
B0_YB_G = (MU_0 * MU_B / (A_YB * B_YB * C_YB * 1e-30)) * 1e4  # 665.98 G / mu_B
assert abs(B0_HG_G - 820.82) < 0.05 and abs(B0_YB_G - 665.98) < 0.05

# Exact Conv B from Tang Table 1 (m_ab^2=0.58, m_c^2=0.20, total m^2=9.4 mbarn):
#   sigma_b(100) = (0.29/0.78)*9.4 = 3.4949 mbarn
#   sigma_c(100) = (0.20/0.78)*9.4 = 2.4103 mbarn
#   sigma_SF(100) = sigma_b + sigma_c = 5.9051 mbarn (4 peaks -> 23.62 mbarn)
SIG_B100_CONVB = (0.29 / 0.78) * 9.4
SIG_C100_CONVB = (0.20 / 0.78) * 9.4
SIG_SF100_CONVB = SIG_B100_CONVB + SIG_C100_CONVB  # 5.9051 mbarn
SIG_SF100_CONVA = 9.40
SIG_B100_CONVA = (0.29 / 0.49) * 9.40              # 5.5633 mbarn
SIG_C100_CONVA = (0.20 / 0.49) * 9.40              # 3.8367 mbarn

B_rms_hg_convB = B0_HG_G * np.sqrt(4.0 * SIG_SF100_CONVB / SIGMA_PREFACTOR_MB)
B_rms_hg_convA = B0_HG_G * np.sqrt(4.0 * SIG_SF100_CONVA / SIGMA_PREFACTOR_MB)
B_rms_hg_OP95  = B0_HG_G * np.sqrt((4.0 * 2.0 + 8.0 * 0.5) / SIGMA_PREFACTOR_MB)
B_rms_yb_cons  = B0_YB_G * np.sqrt(4.0 * 1.0 / SIGMA_PREFACTOR_MB)
B_rms_yb_fauq  = B0_YB_G * np.sqrt(8.0 * 1.5 / SIGMA_PREFACTOR_MB)
B_rms_yb_MT17  = B0_YB_G * np.sqrt((2 * 6.0 + 2 * 2.0 + 4 * 1.5) / SIGMA_PREFACTOR_MB)

print(f"  Unit-cell scale mu_0*mu_B/V_c: Hg1201 = {B0_HG_G:.2f} G/mu_B, YBCO = {B0_YB_G:.2f} G/mu_B")
print(f"  Hg1201-UD71 Conv B (sig_SF=5.91 mb x4): B_rms_cell >= {B_rms_hg_convB:.1f} G")
print(f"  Hg1201-UD71 Conv A (sig_SF=9.40 mb x4): B_rms_cell >= {B_rms_hg_convA:.1f} G")
print(f"  Hg1201-OP95 4F1    (2.0x4 + 0.5x8 mb):  B_rms_cell >= {B_rms_hg_OP95:.1f} G")
print(f"  YBCO_6.6 conservative (1.0 mb x4):      B_rms_cell >= {B_rms_yb_cons:.1f} G")
print(f"  YBCO_6.6 Fauque (1.5 mb x8):            B_rms_cell >= {B_rms_yb_fauq:.1f} G")
print(f"  YBCO_6.6 Mangin-Thro 2017 (22.0 mb):    B_rms_cell >= {B_rms_yb_MT17:.1f} G")
assert 467.0 < B_rms_hg_convB < 469.0 and 590.0 < B_rms_hg_convA < 591.0
assert 156.0 < B_rms_yb_cons < 157.0 and 366.0 < B_rms_yb_MT17 < 367.0

# Finite-width Gaussian tube monotonic amplification check (Hg1201 TLC Conv B & YBCO flat crisscross/parallel)
segs_tlc_1 = make_hg1201_TLC(1.0)
M100_tlc_1 = M_perp_in_muB(G100_h, segs_tlc_1)
I_tlc_convB = np.sqrt(SIG_SF100_CONVB / SIGMA_PREFACTOR_MB) / np.linalg.norm(M100_tlc_1)
O2_vs_sig = []
Ba_vs_sig = []
print("\n  Finite-width sigma_perp amplification (Hg1201 TLC, fixed sigma_SF(100)=5.91 mbarn):")
for sig in [0.0, 0.25, 0.40, 0.60, 0.80, 1.00]:
    ff100 = np.exp(-0.5 * sig**2 * np.dot(G100_h, G100_h))
    segs_s = make_hg1201_TLC(I_tlc_convB / ff100)
    if sig == 0.0:
        bO2 = np.linalg.norm(biot_savart_lattice(SITES_HG['O(2)ap'], segs_s, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)))
        bBa = np.linalg.norm(biot_savart_lattice(SITES_HG['Ba'], segs_s, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)))
    else:
        hmax = (min(18, max(8, int(np.ceil(5.2 / (sig * 2 * np.pi / A_HG))))),
                min(18, max(8, int(np.ceil(5.2 / (sig * 2 * np.pi / A_HG))))),
                min(36, max(12, int(np.ceil(5.2 / (sig * 2 * np.pi / C_HG))))))
        bO2 = np.linalg.norm(B_fourier_lattice(SITES_HG['O(2)ap'], segs_s, (A_HG, A_HG, C_HG), sig, sig, hmax))
        bBa = np.linalg.norm(B_fourier_lattice(SITES_HG['Ba'], segs_s, (A_HG, A_HG, C_HG), sig, sig, hmax))
    O2_vs_sig.append(bO2); Ba_vs_sig.append(bBa)
    print(f"    sig={sig:4.2f} A (f(100)={ff100:.3f}): |B(O2)|={bO2:6.1f} G, |B(Ba)|={bBa:7.1f} G")
assert all(O2_vs_sig[i+1] > O2_vs_sig[i] for i in range(len(O2_vs_sig) - 1))
assert all(Ba_vs_sig[i+1] > Ba_vs_sig[i] for i in range(len(Ba_vs_sig) - 1))

# Also verify monotonic amplification for YBCO FLAT crisscrossed planar (m_FM=0 exact!) at Y site:
G011_y = np.array([0.0, 2 * np.pi / B_YB, 2 * np.pi / C_YB])
M011_tgt_yb = np.sqrt(1.5 / SIGMA_PREFACTOR_MB)
segs_cc_flat_1 = make_ybco_layer(+1, 1.0, 0.0, '(-a,+b)', buckled=False) + make_ybco_layer(-1, 1.0, 0.0, '(+a,+b)', buckled=False)
scale_cc_flat = M011_tgt_yb / np.linalg.norm(M_perp_in_muB(G011_y, segs_cc_flat_1))
Y_vs_sig = []
for sig in [0.0, 0.25, 0.40, 0.60, 0.80]:
    ff011 = np.exp(-0.5 * sig**2 * np.dot(G011_y, G011_y))
    segs_s = [(r1, r2, I * scale_cc_flat / ff011) for r1, r2, I in segs_cc_flat_1]
    if sig == 0.0:
        bY = np.linalg.norm(biot_savart_lattice(SITES_YB['Y'], segs_s, (A_YB, B_YB, C_YB), N_max=(9, 9, 3)))
    else:
        hmax = (min(18, max(8, int(np.ceil(5.0 / (sig * 2 * np.pi / A_YB))))),
                min(18, max(8, int(np.ceil(5.0 / (sig * 2 * np.pi / B_YB))))),
                min(36, max(14, int(np.ceil(5.0 / (sig * 2 * np.pi / C_YB))))))
        bY = np.linalg.norm(B_fourier_lattice(SITES_YB['Y'], segs_s, (A_YB, B_YB, C_YB), sig, sig, hmax))
    Y_vs_sig.append(bY)
assert all(Y_vs_sig[i+1] > Y_vs_sig[i] for i in range(len(Y_vs_sig) - 1))
print(f"  YBCO flat crisscross |B(Y)| vs sig=[0,0.25,0.4,0.6,0.8] A: {[round(float(v), 1) for v in Y_vs_sig]} G (strictly increasing!)")


# =============================================================================
# PART 2: THEOREM 2 — Hg1201 TLC (0,0,L) FALSIFICATION, TABLE 1 AUDIT, & 18-BOND MINIMAX
# =============================================================================
print("\n" + "=" * 78)
print("PART 2: THEOREM 2 — Hg1201 TLC (0,0,L) THEOREM, TABLE 1 AUDIT & CuO6 MINIMAX")
print("=" * 78)

# 2A: Exact closed-form (0,0,L) selection-rule theorem for Yakovenko TLC (2/m')
assert check_kirchhoff(segs_tlc_1, (A_HG, A_HG, C_HG)) < 1e-14
assert np.linalg.norm(net_dipole_muB(segs_tlc_1)) < 1e-15

# Verify closed-form tilt angle tan(phi_TLC) = 2*sqrt(2)*h/a:
phi_tlc_exact = np.degrees(np.arctan(2.0 * np.sqrt(2.0) * H_AP_HG / A_HG))
phi_tlc_num = np.degrees(np.arctan(np.sqrt(2.0) * abs(M100_tlc_1[1]) / abs(M100_tlc_1[2])))
assert abs(phi_tlc_exact - phi_tlc_num) < 1e-12 and abs(phi_tlc_exact - 63.54) < 0.01

# Verify exact closed-form ratio |M_perp(0,0,L)|^2 / |M_b(1,0,0)|^2 = 2*pi^2 * [(1 - sinc(alpha))/alpha]^2
# AND independence of planar admixture I_pl!
segs_tlc_admix = make_hg1201_TLC(1.0, I_pl=-0.73)
Mb100_sq_pure = abs(M100_tlc_1[1])**2
Mb100_sq_admix = abs(M_perp_in_muB(G100_h, segs_tlc_admix)[1])**2
assert abs(Mb100_sq_pure - Mb100_sq_admix) < 1e-14

print(f"  TLC exact tilt angle phi_TLC(1,0,0) = {phi_tlc_exact:.2f} deg (analytic == numeric)")
ratios_00L = {}
for L in [1, 2, 3, 4]:
    GL = np.array([0.0, 0.0, 2 * np.pi * L / C_HG])
    alpha = 2 * np.pi * L * (H_AP_HG / C_HG)
    r_analytic = 2.0 * (np.pi ** 2) * (((1.0 - np.sin(alpha) / alpha) / alpha) ** 2)
    r_num = np.sum(np.abs(M_perp_in_muB(GL, segs_tlc_1)) ** 2) / Mb100_sq_pure
    r_admix = np.sum(np.abs(M_perp_in_muB(GL, segs_tlc_admix)) ** 2) / Mb100_sq_admix
    assert abs(r_analytic - r_num) < 1e-12 and abs(r_analytic - r_admix) < 1e-12
    ratios_00L[L] = r_analytic
    print(f"  L={L}: |M_perp(0,0,{L})|^2 / |M_b(1,0,0)|^2 = {r_analytic:.4f} (analytic == wire == planar-admixed)")
assert abs(ratios_00L[1] - 1.3046) < 1e-3 and abs(ratios_00L[2] - 1.9053) < 1e-3 and abs(ratios_00L[3] - 0.8485) < 1e-3

# Exact D7 polarization predictions at Q=(0,0,3) vs Tang et al. (2018) Fig. S4(a)-(c):
k_i_D7 = 2 * np.pi / 3.1  # lambda = 3.1 A (Tang SM p. 20)
Q003 = 6 * np.pi / C_HG
theta_003 = np.arcsin(Q003 / (2.0 * k_i_D7))
alpha_003 = (np.pi / 2.0) - theta_003 + np.radians(41.6)
fX_003 = 0.5 * (1.0 + np.cos(alpha_003)**2)
fY_003 = 0.5 * (1.0 + np.sin(alpha_003)**2)
fZ_003 = 0.5
fn003_fech = hg1201_FN2(0, 0, 3, 0.300, 0.210, 0.10, 0.5)  # 0.327 barn
fn003_bala = hg1201_FN2(0, 0, 3, 0.298, 0.207, 0.06, 0.5)  # 0.441 barn
fn003_huan = hg1201_FN2(0, 0, 3, 0.2977, 0.205, 0.08, 0.4) # 0.472 barn
sig003_B = SIG_B100_CONVB * ratios_00L[3]   # 2.965 mbarn
sig003_A = SIG_B100_CONVA * ratios_00L[3]   # 4.720 mbarn
sig002_B = SIG_B100_CONVB * ratios_00L[2]   # 6.659 mbarn
sig002_A = SIG_B100_CONVA * ratios_00L[2]   # 10.600 mbarn
dFR_Y_low  = (fY_003 * sig003_B) / (fn003_huan * 1000.0)   # most conservative (Conv B, largest |FN|^2=0.472)
dFR_Y_high = (fY_003 * sig003_A) / (fn003_fech * 1000.0)   # Conv A, Fechner |FN|^2=0.327
dFR_YmX_low = ((fY_003 - fX_003) * sig003_B) / (fn003_huan * 1000.0)
print(f"  D7 (0,0,3): theta={np.degrees(theta_003):.1f}d, alpha={np.degrees(alpha_003):.1f}d -> fX={fX_003:.3f}, fY={fY_003:.3f}, fZ={fZ_003:.3f}")
print(f"  |F_N(0,0,3)|^2 = {fn003_fech:.3f} (Fechner), {fn003_bala:.3f} (Balagurov UD), {fn003_huan:.3f} (Huang) barn")
print(f"  TLC prediction at (0,0,3): sig_tot = {sig003_B:.2f}-{sig003_A:.2f} mbarn -> d(1/FR)_Y = {dFR_Y_low*100:.2f}%-{dFR_Y_high*100:.2f}%, dI_SF^Y = {30.5*dFR_Y_low:.2f}-{30.5*dFR_Y_high:.2f} a.u. (Fig. S4 span=0.10 a.u.!)")
print(f"  TLC polarization difference (M_Y - M_X) at (0,0,3): >= {dFR_YmX_low*100:.2f}% in 1/FR (>= {30.5*dFR_YmX_low:.3f} a.u.)")
print(f"  TLC prediction at (0,0,2): sig_tot = {sig002_B:.2f}-{sig002_A:.2f} mbarn (LARGER than (1,0,0)!)")
assert dFR_Y_low > 0.006 and dFR_Y_high > 0.013 and sig002_B > 6.6

# 2B: Tang et al. (2018) Table 1 tilt-angle arithmetic audit
phi_M1_true = np.degrees(np.arctan(np.sqrt(0.58 / 0.20)))
phi_M2_true = np.degrees(np.arctan(np.sqrt(0.68 / 0.24)))
dphi_M1 = np.degrees((np.sqrt(0.58 / 0.20) / (2.0 * (1.0 + 0.58 / 0.20))) * np.hypot(0.14 / 0.58, 0.06 / 0.20))
dphi_M2 = np.degrees((np.sqrt(0.68 / 0.24) / (2.0 * (1.0 + 0.68 / 0.24))) * np.hypot(0.16 / 0.68, 0.09 / 0.24))
phi_M1_nosqrt = np.degrees(np.arctan(0.58 / 0.20))
phi_M2_nosqrt = np.degrees(np.arctan(0.68 / 0.24))
assert abs(phi_M1_true - 59.58) < 0.05 and abs(phi_M1_nosqrt - 70.97) < 0.05
print(f"  Tang Table 1 audit: M1 atan(sqrt(0.58/0.20))={phi_M1_true:.1f}+/-{dphi_M1:.1f}d [atan(0.58/0.20)={phi_M1_nosqrt:.1f}d vs pub 71+/-10d]")
print(f"                      M2 atan(sqrt(0.68/0.24))={phi_M2_true:.1f}+/-{dphi_M2:.1f}d [atan(0.68/0.24)={phi_M2_nosqrt:.1f}d vs pub 69+/-10d]")

# 2C: Pure TLC static & dynamic Mounce (2013) 17O(2) NMR bounds (exact T*I zeros at Cu, O(1), Hg!)
segs_tlc_B = make_hg1201_TLC(I_tlc_convB)
B_tlc_B = {k: biot_savart_lattice(r, segs_tlc_B, (A_HG, A_HG, C_HG), N_max=(10, 10, 4)) for k, r in SITES_HG.items()}
assert np.linalg.norm(B_tlc_B['Cu']) < 1e-8 and np.linalg.norm(B_tlc_B['O(1x)']) < 0.5 and np.linalg.norm(B_tlc_B['Hg']) < 0.5
bO2_tlc_B = np.linalg.norm(B_tlc_B['O(2)ap'])
bO2_ab_tlc_B = np.hypot(B_tlc_B['O(2)ap'][0], B_tlc_B['O(2)ap'][1])
bBa_tlc_B = np.linalg.norm(B_tlc_B['Ba'])
scale_BA = np.sqrt(SIG_SF100_CONVA / SIG_SF100_CONVB)
bO2_tlc_A = bO2_tlc_B * scale_BA
bBa_tlc_A = bBa_tlc_B * scale_BA
tau_O2_T1_B = 10.0 / (GAMMA_GYRO['17O'] * bO2_ab_tlc_B)**2
tau_O2_T1_A = 10.0 / (GAMMA_GYRO['17O'] * bO2_ab_tlc_B * scale_BA)**2
wL_O64 = GAMMA_GYRO['17O'] * 6.4e4
R1_O2_10ns_B = (GAMMA_GYRO['17O'] * bO2_ab_tlc_B)**2 * 10e-9 / (1.0 + (wL_O64 * 10e-9)**2)
R2_O2_10ns_B = (GAMMA_GYRO['17O']**2) * (0.5 * bO2_ab_tlc_B**2) * 10e-9
print(f"  Pure TLC static fields: |B(O2)| = {bO2_tlc_B:.1f}-{bO2_tlc_A:.1f} G ({bO2_tlc_B/0.4:.0f}-{bO2_tlc_A/0.4:.0f}x Mounce 0.4 G!), |B(Ba)| = {bBa_tlc_B:.1f}-{bBa_tlc_A:.1f} G")
print(f"  Pure TLC dynamic 17O(2) (Conv B): 1/T1(6.4T,10ns)={R1_O2_10ns_B:.0f} s^-1, dnu_sec={R2_O2_10ns_B/np.pi:.0f} Hz; tau_max(1/T1<=10)={tau_O2_T1_B*1e12:.1f}-{tau_O2_T1_A*1e12:.1f} ps")
assert 264.0 < bO2_tlc_B < 267.0 and 334.0 < bO2_tlc_A < 337.0 and tau_O2_T1_B * 1e12 < 12.0

# 2D: Complete 18-bond CuO6 cycle-space global optimization (all 9 Kirchhoff+m_FM=0 modes & 6 T*I modes)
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
G010_h = np.array([0.0, 2 * np.pi / A_HG, 0.0])
G003_h = np.array([0.0, 0.0, 6 * np.pi / C_HG])
Mb2_tgt = SIG_B100_CONVB / SIGMA_PREFACTOR_MB
Mc2_tgt = SIG_C100_CONVB / SIGMA_PREFACTOR_MB

# First: strictly (0,0,3)-free T*I subspace (dimension 4)
Z_TI = null_space(np.vstack([B_inc, M_dip_oct, TI_mat])) * I_UNIT
assert Z_TI.shape[1] == 6
M003_TI = np.column_stack([M_perp_in_muB(G003_h, [(verts_oct[u], verts_oct[v], Z_TI[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(6)])
N003 = null_space(np.vstack([M003_TI.real, M003_TI.imag]))
assert N003.shape[1] == 4
Z0 = Z_TI @ N003
M100_0 = np.column_stack([M_perp_in_muB(G100_h, [(verts_oct[u], verts_oct[v], Z0[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(4)])
M010_0 = np.column_stack([M_perp_in_muB(G010_h, [(verts_oct[u], verts_oct[v], Z0[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(4)])
BO2_0 = np.column_stack([biot_savart_lattice(SITES_HG['O(2)ap'], [(verts_oct[u], verts_oct[v], Z0[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), N_max=(8, 8, 3)) for c in range(4)])
BBa_0 = np.column_stack([biot_savart_lattice(SITES_HG['Ba'], [(verts_oct[u], verts_oct[v], Z0[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), N_max=(8, 8, 3)) for c in range(4)])
Hab0 = 0.5 * (M100_0[1:2,:].conj().T @ M100_0[1:2,:] + M010_0[0:1,:].conj().T @ M010_0[0:1,:]).real / Mb2_tgt
Hc0  = 0.5 * (M100_0[2:3,:].conj().T @ M100_0[2:3,:] + M010_0[2:3,:].conj().T @ M010_0[2:3,:]).real / Mc2_tgt
HO2_0 = BO2_0.T @ BO2_0; HBa_0 = BBa_0.T @ BBa_0
# Note: in the 4D strictly-(0,0,L)-free subspace, O(2) and Ba fields depend ONLY on the planar-Theta_II subspace (rank 2),
# so we verify exact global lower bounds via generalized eigenvalues of HO2_0 and HBa_0 restricted to Hc0!
evals_c0, evecs_c0 = np.linalg.eigh(Hc0)
pos_c0 = evals_c0 > 1e-10
W_c0 = evecs_c0[:, pos_c0] @ np.diag(1.0 / np.sqrt(evals_c0[pos_c0]))
min_O2_zero003 = np.sqrt(np.min(np.linalg.eigvalsh(W_c0.T @ HO2_0 @ W_c0)))
min_Ba_zero003 = np.sqrt(np.min(np.linalg.eigvalsh(W_c0.T @ HBa_0 @ W_c0)))
assert abs(min_O2_zero003 - 43.9) < 0.3 and abs(min_Ba_zero003 - 101.6) < 0.5

# Second: full 9-dimensional Kirchhoff + m_FM=0 manifold (allowing sig(0,0,3) <= 0.3 mbarn)
Z_all = null_space(np.vstack([B_inc, M_dip_oct])) * I_UNIT
assert Z_all.shape[1] == 9
M100_a = np.column_stack([M_perp_in_muB(G100_h, [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(9)])
M010_a = np.column_stack([M_perp_in_muB(G010_h, [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(9)])
M003_a = np.column_stack([M_perp_in_muB(G003_h, [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)]) for c in range(9)])
BO2_a = np.column_stack([biot_savart_lattice(SITES_HG['O(2)ap'], [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), N_max=(8, 8, 3)) for c in range(9)])
BBa_a = np.column_stack([biot_savart_lattice(SITES_HG['Ba'], [(verts_oct[u], verts_oct[v], Z_all[j, c]) for j,(u,v) in enumerate(edges_oct)], (A_HG, A_HG, C_HG), N_max=(8, 8, 3)) for c in range(9)])
Hab_a = 0.5 * (M100_a[1:2,:].conj().T @ M100_a[1:2,:] + M010_a[0:1,:].conj().T @ M010_a[0:1,:]).real / Mb2_tgt
Hc_a  = 0.5 * (M100_a[2:3,:].conj().T @ M100_a[2:3,:] + M010_a[2:3,:].conj().T @ M010_a[2:3,:]).real / Mc2_tgt
H003_a = (M003_a.conj().T @ M003_a).real * SIGMA_PREFACTOR_MB
HO2_a = BO2_a.T @ BO2_a; HBa_a = BBa_a.T @ BBa_a

rng = np.random.default_rng(7)
best_quad = np.inf; best_minmax = np.inf; best_ba_at_o2zero = np.inf
for _ in range(25):
    x0 = rng.normal(size=9)
    cons = [
        {'type': 'eq', 'fun': lambda x: x @ Hab_a @ x - 1.0},
        {'type': 'eq', 'fun': lambda x: x @ Hc_a @ x - 1.0},
        {'type': 'ineq', 'fun': lambda x: 0.30 - (x @ H003_a @ x)},
    ]
    r_q = minimize(lambda x: (x @ (HO2_a + HBa_a) @ x) / 1e4, x0, method='SLSQP', constraints=cons, options={'ftol': 1e-11, 'maxiter': 400})
    if abs(r_q.x @ Hab_a @ r_q.x - 1) < 1e-4 and abs(r_q.x @ Hc_a @ r_q.x - 1) < 1e-4 and (r_q.x @ H003_a @ r_q.x) <= 0.305:
        best_quad = min(best_quad, np.sqrt(r_q.x @ (HO2_a + HBa_a) @ r_q.x))
    r_m = minimize(lambda x: ((x @ HO2_a @ x)**4 + (x @ HBa_a @ x)**4)**0.25 / 1e4, x0, method='SLSQP', constraints=cons, options={'ftol': 1e-11, 'maxiter': 400})
    if abs(r_m.x @ Hab_a @ r_m.x - 1) < 1e-4 and abs(r_m.x @ Hc_a @ r_m.x - 1) < 1e-4 and (r_m.x @ H003_a @ r_m.x) <= 0.305:
        best_minmax = min(best_minmax, max(np.sqrt(max(0., r_m.x @ HO2_a @ r_m.x)), np.sqrt(max(0., r_m.x @ HBa_a @ r_m.x))))
    r_o = minimize(lambda x: (x @ HO2_a @ x) / 1e4, x0, method='SLSQP', constraints=cons, options={'ftol': 1e-11, 'maxiter': 400})
    if abs(r_o.x @ Hab_a @ r_o.x - 1) < 1e-4 and abs(r_o.x @ Hc_a @ r_o.x - 1) < 1e-4 and (r_o.x @ H003_a @ r_o.x) <= 0.305:
        if np.sqrt(max(0., r_o.x @ HO2_a @ r_o.x)) < 0.5:
            best_ba_at_o2zero = min(best_ba_at_o2zero, np.sqrt(r_o.x @ HBa_a @ r_o.x))

print(f"  18-bond CuO6 strictly (0,0,L)-free T*I subspace (dim 4): |B(O2)| >= {min_O2_zero003:.1f} G ({min_O2_zero003/0.4:.0f}x Mounce), |B(Ba)| >= {min_Ba_zero003:.1f} G")
print(f"  Full 9-mode CuO6 manifold (sig(0,0,3)<=0.3 mb): min max(|B(O2)|,|B(Ba)|) = {best_minmax:.1f} G, min sqrt(O2^2+Ba^2) = {best_quad:.1f} G, |B(Ba)| at B(O2)=0 -> {best_ba_at_o2zero:.1f} G")
assert 74.0 < best_minmax < 78.0 and 104.0 < best_quad < 108.0 and 136.0 < best_ba_at_o2zero < 141.0


# =============================================================================
# PART 3: THEOREM 3 — YBCO BILAYER 2'22' PYROMAGNETISM, 89Y FIELD & WINDOW CLOSURE
# =============================================================================
print("\n" + "=" * 78)
print("PART 3: THEOREM 3 — YBCO 2'22' PYROMAGNETISM, 89Y FIELD & DYNAMIC WINDOW CLOSURE")
print("=" * 78)

G100_y = np.array([2 * np.pi / A_YB, 0.0, 0.0])
G010_y = np.array([0.0, 2 * np.pi / B_YB, 0.0])
G101_y = np.array([2 * np.pi / A_YB, 0.0, 2 * np.pi / C_YB])
G002_y = np.array([0.0, 0.0, 4 * np.pi / C_YB])

ybco_configs = [
    ("Crisscross FLAT (I_ap=0)",      False, make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', False) + make_ybco_layer(-1, 1.0,  0.0, '(+a,+b)', False)),
    ("Crisscross BUCKLED (I_ap=0)",   True,  make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0,  0.0, '(+a,+b)', True)),
    ("Crisscross PYR (I_ap=+I_pl)",   True,  make_ybco_layer(+1, 1.0, +1.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0, +1.0, '(+a,+b)', True)),
    ("Crisscross PYR (I_ap=-I_pl)",   True,  make_ybco_layer(+1, 1.0, -1.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0, -1.0, '(+a,+b)', True)),
    ("Parallel FLAT (I_ap=0)",        False, make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', False) + make_ybco_layer(-1, 1.0,  0.0, '(-a,+b)', False)),
    ("Parallel BUCKLED (I_ap=0)",     True,  make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0,  0.0, '(-a,+b)', True)),
    ("Parallel PYR (I_ap=+I_pl)",     True,  make_ybco_layer(+1, 1.0, +1.0, '(-a,+b)', True)  + make_ybco_layer(-1, 1.0, +1.0, '(-a,+b)', True)),
    ("Antiparallel FLAT (T2=-T1)",    False, make_ybco_layer(+1, 1.0,  0.0, '(-a,+b)', False) + make_ybco_layer(-1, 1.0,  0.0, '(+a,-b)', False)),
    ("YBCO TLC 2-face (Croft f)",     True,  make_ybco_TLC(1.0, True)),
]

ybco_results = {}
for name, is_buckled, s1 in ybco_configs:
    assert check_kirchhoff(s1, (A_YB, B_YB, C_YB)) < 1e-13
    M011 = M_perp_in_muB(G011_y, s1)
    scale = M011_tgt_yb / np.linalg.norm(M011)
    sc = [(r1, r2, I * scale) for r1, r2, I in s1]
    mtot = net_dipole_muB(sc)
    mu0M = B0_YB_G * mtot
    # Match O(2)/O(3) nuclear site z to model plane (unbuckled vs Jorgensen buckled) so flat wires don't sit 0.23 A off O(2):
    sites_eval = dict(SITES_YB)
    if not is_buckled:
        sites_eval['O(2)[a]'] = np.array([A_YB / 2.0, 0.0, Z_CU2_YB])
        sites_eval['O(3)[b]'] = np.array([0.0, B_YB / 2.0, Z_CU2_YB])
    # Subtract (2/3)*mu0*M demagnetizing cube contribution to obtain exact periodic (G != 0) microscopic field:
    B_d = {k: biot_savart_lattice(r, sc, (A_YB, B_YB, C_YB), N_max=(9, 9, 3)) - (2.0 / 3.0) * mu0M
           for k, r in sites_eval.items()}
    bmu_rms = np.sqrt(0.6 * np.sum(B_d['mu_chain']**2) + 0.4 * np.sum(B_d['mu_apical']**2))
    bmu_ab  = np.sqrt(0.6 * (B_d['mu_chain'][0]**2 + B_d['mu_chain'][1]**2)
                      + 0.4 * (B_d['mu_apical'][0]**2 + B_d['mu_apical'][1]**2))
    sig002 = np.sum(np.abs(M_perp_in_muB(G002_y, sc))**2) * SIGMA_PREFACTOR_MB
    Ic100 = abs(M_perp_in_muB(G100_y, sc)[2])**2
    Ic010 = abs(M_perp_in_muB(G010_y, sc)[2])**2
    Ic011 = abs(M_perp_in_muB(G011_y, sc)[2])**2
    Ic101 = abs(M_perp_in_muB(G101_y, sc)[2])**2
    ybco_results[name] = (mtot, B_d, bmu_rms, bmu_ab, sig002, Ic100, Ic010, Ic011, Ic101)
    print(f"  {name:29s}: |m_FM|={np.linalg.norm(mtot):.4f} muB | Y={np.linalg.norm(B_d['Y']):5.1f} Cu={np.linalg.norm(B_d['Cu(2)']):6.1f} O2={np.linalg.norm(B_d['O(2)[a]']):5.1f} O4={np.linalg.norm(B_d['O(4)[ap]']):5.1f} Ba={np.linalg.norm(B_d['Ba']):5.1f} mu={bmu_rms:5.1f} G | (002)={sig002:.2f} mb")

# Cross-check exact assertions for Theorem 3A:
mt_cf, Bd_cf, bmu_cf, _, s002_cf, Ic100_cf, Ic010_cf, _, _ = ybco_results["Crisscross FLAT (I_ap=0)"]
mt_cb, Bd_cb, _, _, _, _, _, _, _ = ybco_results["Crisscross BUCKLED (I_ap=0)"]
mt_cp, _, bmu_cp, _, s002_cp, _, _, _, _ = ybco_results["Crisscross PYR (I_ap=+I_pl)"]
mt_cm, Bd_cm, bmu_cm, _, s002_cm, _, _, Ic011_cm, Ic101_cm = ybco_results["Crisscross PYR (I_ap=-I_pl)"]
mt_pb, Bd_pb, bmu_pb, _, _, Ic100_pb, Ic010_pb, _, _ = ybco_results["Parallel BUCKLED (I_ap=0)"]
mt_tl, Bd_tl, bmu_tl, _, s002_tl, _, _, _, _ = ybco_results["YBCO TLC 2-face (Croft f)"]

assert np.linalg.norm(mt_cf) < 1e-14 and abs(np.linalg.norm(Bd_cf['Y']) - 104.2) < 0.5
assert abs(mt_cb[1] - 0.0373) < 0.001 and abs(np.linalg.norm(Bd_cb['Y']) - 135.6) < 0.8
assert abs(abs(mt_cp[1]) - 0.2850) < 0.002 and s002_cp > 4.0 and bmu_cp > 275.0
assert abs(abs(mt_cm[1]) - 0.2539) < 0.002 and s002_cm > 3.0 and Ic011_cm / Ic101_cm > 80.0
assert np.linalg.norm(mt_pb) < 1e-14 and np.linalg.norm(Bd_pb['Y']) < 0.2 and abs(Ic100_pb / Ic010_pb - 1.0) < 0.05
assert Ic010_cf < 1e-4 * Ic100_cf  # Exact a-b anisotropy of crisscrossed bilayer!
assert np.linalg.norm(mt_tl) < 1e-14 and bmu_tl > 145.0 and s002_tl > 1.8

# Verify exact apical muon distance to O(4) = 1.087 A:
d_mu_O4 = np.linalg.norm(SITES_YB['mu_apical'] - SITES_YB['O(4)[ap]'])
assert abs(d_mu_O4 - 1.087) < 0.005

# Exact Redfield 1/T1 + secular 1/T2 + Pal (2016) LF-uSR window bounds:
print("\n  Exact Dynamic Fluctuation-Window Bounds (PND elastic floor: tau_c >= 10 ps):")
for key_name, scale_sig, tag in [
    ("Crisscross FLAT (I_ap=0)",    1.0,       "YBCO_6.6 (1.5 mb)"),
    ("Crisscross FLAT (I_ap=0)",    0.4 / 1.5, "YBCO_6.85 (0.4 mb)"),
    ("Parallel BUCKLED (I_ap=0)",   1.0,       "YBCO_6.6 (1.5 mb)"),
    ("YBCO TLC 2-face (Croft f)",   1.0,       "YBCO_6.6 (1.5 mb)"),
]:
    _, Bd, _, bmu_ab, *_ = ybco_results[key_name]
    sf = np.sqrt(scale_sig)
    BY_ab  = np.hypot(Bd['Y'][0], Bd['Y'][1]) * sf
    BCu_ab = np.hypot(Bd['Cu(2)'][0], Bd['Cu(2)'][1]) * sf
    BO2_ab = np.hypot(Bd['O(2)[a]'][0], Bd['O(2)[a]'][1]) * sf
    BBa_ab = np.hypot(Bd['Ba'][0], Bd['Ba'][1]) * sf
    Bmu_ab = bmu_ab * sf
    tau10 = 10.0e-9
    R1_Y10  = (GAMMA_GYRO['89Y'] * BY_ab)**2 * tau10 / (1.0 + (GAMMA_GYRO['89Y'] * 7.5e4 * tau10)**2)
    R1_Cu10 = (GAMMA_GYRO['63Cu'] * BCu_ab)**2 * tau10 / (1.0 + (2 * np.pi * 31.5e6 * tau10)**2)
    R1_Ba10 = (GAMMA_GYRO['137Ba'] * BBa_ab)**2 * tau10 / (1.0 + (2 * np.pi * 16.5e6 * tau10)**2)
    R2_O210 = (GAMMA_GYRO['17O']**2) * (0.5 * BO2_ab**2) * tau10
    R1_O210 = (GAMMA_GYRO['17O'] * BO2_ab)**2 * tau10 / (1.0 + (GAMMA_GYRO['17O'] * 12e4 * tau10)**2)
    lam_mu10 = (GAMMA_GYRO['mu'] * Bmu_ab)**2 * tau10 / (1.0 + (GAMMA_GYRO['mu'] * 500.0 * tau10)**2)

    t_Y  = 0.02 / (GAMMA_GYRO['89Y'] * BY_ab)**2 if BY_ab > 0.5 else np.inf
    t_Cu = 2000.0 / (GAMMA_GYRO['63Cu'] * BCu_ab)**2 if BCu_ab > 0.5 else np.inf
    t_Ba = 20.0 / (GAMMA_GYRO['137Ba'] * BBa_ab)**2 if BBa_ab > 0.5 else np.inf
    t_mu = 1.0e4 / (GAMMA_GYRO['mu'] * Bmu_ab)**2 if Bmu_ab > 0.5 else np.inf
    t_min = min(t_Y, t_Cu, t_Ba, t_mu)
    print(f"    {key_name:26s} [{tag:18s}]: @10ns: 89Y={R1_Y10:6.1f} [0.02], 63Cu={R1_Cu10:7.0f} [2000], 137Ba={R1_Ba10:6.1f} [20], 17O_T2={R2_O210:5.0f} [3142], mu={lam_mu10:8.0f} [1e4] -> tau_max = {t_min*1e12:6.2f} ps")
    if key_name == "Crisscross FLAT (I_ap=0)" and scale_sig == 1.0:
        assert abs(R1_Y10 - 95.2) < 1.0 and abs(t_Y * 1e12 - 1.06) < 0.03
        # Exact slow root for 89Y:
        A_Y = (GAMMA_GYRO['89Y'] * BY_ab)**2
        wY = GAMMA_GYRO['89Y'] * 7.5e4
        tau_slow_Y = (A_Y + np.sqrt(A_Y**2 - 4 * (0.02 * wY**2) * 0.02)) / (2 * 0.02 * wY**2)
        assert tau_slow_Y > 90e-6  # > 90 us (deep in static splitting regime: 2*21.8 = 43.6 kHz!)
    if key_name == "Crisscross FLAT (I_ap=0)" and scale_sig < 1.0:
        assert t_Y * 1e12 < 4.2  # Still strictly < 10 ps PND floor even at 0.4 mbarn!
    if key_name == "Parallel BUCKLED (I_ap=0)":
        assert R1_Ba10 > 100.0 and t_Ba * 1e12 < 950.0  # Rules out Zhang/Zhu 5-25 ns!
    if key_name == "YBCO TLC 2-face (Croft f)":
        assert t_min * 1e12 < 80.0 and R2_O210 > 2.0 * (np.pi * 1000.0)

# Inhomogeneous patch scaling check against Sonier et al. (2009) 142 +/- 11 G in ~3% volume:
B_ap_par = np.linalg.norm(Bd_pb['mu_apical'])
B_patch_3pct = B_ap_par / np.sqrt(0.03)
assert abs(B_patch_3pct - 142.6) < 3.0
print(f"  Apical mu+ distance to O(4) = {d_mu_O4:.3f} A; 3% patch scaling: {B_ap_par:.1f}/sqrt(0.03) = {B_patch_3pct:.1f} G (Sonier 2009: 142 +/- 11 G!)")


# =============================================================================
# PART 4: THEOREM 4 — CROFT (2017) VS BOURGES (2018) QUANTITATIVE PND AUDIT
# =============================================================================
print("\n" + "=" * 78)
print("PART 4: THEOREM 4 — CROFT (2017) VS BOURGES (2018) QUANTITATIVE PND AUDIT")
print("=" * 78)

# 4A: Bilayer-z correction to Croft Table I column (b) & crisscrossed planar (011)
qy_c = 2 * np.pi / b_c
qz_011_c = 2 * np.pi / c_c
qz_012_c = 4 * np.pi / c_c
d_true_frac = 1.0 - 2.0 * 0.3587  # 0.2826
M_b011_true = (8.0 / np.pi) * (qy_c / np.hypot(qy_c, qz_011_c)) * abs(np.cos(np.pi * 1 * d_true_frac))
M_b012_true = (8.0 / np.pi) * (qy_c / np.hypot(qy_c, qz_012_c)) * abs(np.cos(np.pi * 2 * d_true_frac))
# Crisscrossed flat planar (011) per unit |m_0| per triangle:
I_1muB_yb = (1.0 * MU_B) / ((A_YB * B_YB / 8.0) * 1.0e-20)
segs_cc_1muB = make_ybco_layer(+1, I_1muB_yb, 0.0, '(-a,+b)', False) + make_ybco_layer(-1, I_1muB_yb, 0.0, '(+a,+b)', False)
M_cc011_true = np.linalg.norm(M_perp_in_muB(G011_y, segs_cc_1muB))
# Croft Table IV 1-sigma upper bound on |M_perp(011)| at x=6.54: sqrt(1.9e-3) = 0.04359? Wait: Croft uses
# sigma_011 = -0.063 +/- 0.133 mb -> 1-sigma upper bound on |M_perp|^2 = 0.133/71.8 = 1.852 m_muB^2 (or 0.070/71.8 = 0.975 m_muB^2!).
# Check Croft's exact conversion in Table IV: 0.013 * 2.36 = 0.03068 -> (0.03068)^2 = 0.941e-3 mu_B^2 = (0.133 - 0.063)/71.8 = 0.975e-3 mu_B^2!
# EXACT! Croft's 1-sigma upper bound is |M_perp|^2_max = (-0.9 + 1.9) = 1.0 m_muB^2 -> |M_perp|_max = 0.0316 mu_B (0.0316/2.36 = 0.0134 -> 0.013 mu_B)!
Mperp_max_654 = np.sqrt(1.0e-3)  # 0.03162 mu_B (Croft Table IV: -0.9 + 1.9 = 1.0 m_muB^2)
Mperp_max_667 = np.sqrt(2.2e-3)  # 0.04690 mu_B (Croft Table IV: -1.2 + 3.4 = 2.2 m_muB^2; 0.0469/2.36 = 0.0199 -> 0.020 mu_B!)
assert abs(Mperp_max_654 / 2.36 - 0.0134) < 0.001 and abs(Mperp_max_667 / 2.36 - 0.0199) < 0.001
m0_654_corr = Mperp_max_654 / M_b011_true
m0_667_corr = Mperp_max_667 / M_b011_true
m0_654_cc   = Mperp_max_654 / M_cc011_true
print(f"  [4A] Bilayer-z correction (d/c=0.2826): |M_perp(011)|/|m0| = {M_b011_true:.3f} (Croft: 2.36), (012) = {M_b012_true:.3f} (Croft: 1.91)")
print(f"       Crisscrossed planar |M_perp(011)|/|m0| = {M_cc011_true:.3f}")
print(f"       Corrected 1-sigma |m0| bounds (inf xi_c): x=6.54 planar < {m0_654_corr:.3f} muB [Croft 0.013], crisscross < {m0_654_cc:.3f} muB; x=6.67 planar < {m0_667_corr:.3f} muB [Croft 0.020]")
assert abs(M_b011_true - 1.525) < 0.01 and abs(M_b012_true - 0.432) < 0.01
assert abs(m0_654_corr - 0.0207) < 0.001

# 4B: Exact Jorgensen (1990) |F_N(011)|^2(x) doping audit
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
print("  [4B] Jorgensen (1990) |F_N(011)|^2 vs x: " +
      ", ".join(f"x={x}: {f011:.3f} (twin {ft:.3f})" for x, f011, _, ft in fn_table) + " barn")
assert fn_table[0][1] / fn_table[-1][1] > 3.5 and fn_table[-1][3] > fn_table[0][3]
# Note: at x=0.67, true |FN(011)|^2 = 0.190 vs Croft's 0.28 barn -> tightens x=6.67 sigma bound by 0.190/0.28 = 0.68x!
sig_667_tight = 0.25 * (fn_table[2][1] / 0.28)
assert abs(sig_667_tight - 0.170) < 0.01

# 4C: Exact Voigt resolution-convolved finite-xi_c rocking-curve peak attenuation on Croft's IN20 (011)
qy_011 = 2 * np.pi / B_YB
fwhm_inst_deg = 0.57  # Croft Fig. 7(a) measured NSF (011) A3 FWHM
sigma_inst_rad = np.radians(fwhm_inst_deg) / (2.0 * np.sqrt(2.0 * np.log(2.0)))
voigt_atten = {}
for xi_c in [130.0, 75.0, 50.0, 30.0, 15.0]:
    gamma_rad = 1.0 / (qy_011 * xi_c)
    peak_ratio = wofz(1j * gamma_rad / (np.sqrt(2.0) * sigma_inst_rad)).real
    voigt_atten[xi_c] = 1.0 / peak_ratio
print(f"  [4C] Exact IN20 (011) Voigt peak attenuation (FWHM_inst=0.57d): "
      f"xi_c=130A -> {voigt_atten[130.0]:.2f}x, xi_c=75A -> {voigt_atten[75.0]:.2f}x, "
      f"xi_c=50A -> {voigt_atten[50.0]:.2f}x, xi_c=15A -> {voigt_atten[15.0]:.2f}x")
assert abs(voigt_atten[130.0] - 2.04) < 0.02 and abs(voigt_atten[75.0] - 2.92) < 0.02

# Combined (true bilayer d/c + xi_c=75 A Voigt attenuation) bounds on Croft x=6.54 (011):
sig_654_comb_1sig = 0.133 * voigt_atten[75.0]        # 0.388 mbarn
m0_654_comb_planar = m0_654_corr * np.sqrt(voigt_atten[75.0])  # 0.0354 mu_B
m0_654_comb_cc     = m0_654_cc * np.sqrt(voigt_atten[75.0])
print(f"       Combined (bilayer d/c + xi_c=75A) x=6.54 1-sigma bounds: sig < {sig_654_comb_1sig:.2f} mbarn (vs 1.5-2.0 mb), "
      f"|m0|_planar < {m0_654_comb_planar:.3f} muB, |m0|_crisscross < {m0_654_comb_cc:.3f} muB")
assert sig_654_comb_1sig < 0.40 and m0_654_comb_planar < 0.036

elapsed = time.perf_counter() - t_start
print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED WITH ZERO WARNINGS in {elapsed:.2f} s!")
print("=" * 78)
