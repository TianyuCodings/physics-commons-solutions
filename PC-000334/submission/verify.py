#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000334 (PC-334):
"Decay channels and homogeneous linewidth of thorium-229 in clock crystals"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Reproduces every quantitative result, algebraic identity, experimental benchmark,
and statistical/physical bound reported in SOLUTION.md, asserting all key claims.
"""
import math
import time
import numpy as np
from scipy.linalg import eigh, expm
from scipy.integrate import quad
from scipy.optimize import brentq, minimize
from scipy.special import erf

T_START = time.time()

# =============================================================================
# 0. FUNDAMENTAL CONSTANTS & MEASURED 229Th:CaF2 PARAMETERS
# =============================================================================
HBAR = 1.054571817e-34            # J s (CODATA 2018)
H_PLANCK = 6.62607015e-34         # J s
KB = 1.380649e-23                 # J / K
C_LIGHT = 299792458.0             # m / s
E_CHARGE = 1.602176634e-19        # C
EPS0 = 8.8541878128e-12           # F / m
MU_0_OVER_4PI = 1.0e-7            # T m / A
MU_N = 5.0507837461e-27           # J / T (nuclear magneton)
AMU = 1.66053906660e-27           # kg

# Recommended 229Th nuclear parameters (Derevianko et al. 2606.11048 Table 1;
# citing Porsev et al. 2021, Yamaguchi et al. 2024, Zhang et al. 2406.18719, Higgins et al. 2409.11590)
I_G, I_E = 2.5, 1.5
MU_G_N, SIG_MU_G_N = 0.366, 0.006    # +0.366(6) mu_N
MU_E_N, SIG_MU_E_N = -0.378, 0.008   # -0.378(8) mu_N
MU_G = MU_G_N * MU_N
MU_E = MU_E_N * MU_N
Q_G_EB = 3.11                        # 3.11(2) e b
Q_E_EB = 1.77                        # 1.77(1) e b (Q_e/Q_g = 0.57003(1))
M_TH = 229.031762 * AMU
M_CA = 40.078 * AMU
M_F = 18.998403 * AMU

# Site 2 spectroscopic constants (Higgins et al. 2409.11590 Table 1; Ooi et al. 2507.01180)
NU_0 = 2.020407384335e15             # Hz (Site 2 unsplit at 150 K)
OMEGA_0 = 2.0 * np.pi * NU_0
LAM_VAC = C_LIGHT / NU_0             # 148.38218 nm
CONV_EB_VA2_TO_HZ = E_CHARGE * 1e-28 * 1e20 / H_PLANCK  # 2.417989242e6 Hz / (e b V/A^2)
QV_G_150_HZ = 339.258 * CONV_EB_VA2_TO_HZ  # 820.322 MHz
QV_E_150_HZ = 193.387 * CONV_EB_VA2_TO_HZ  # 467.608 MHz
ETA_S2_150 = 0.59163                 # +/- 0.00005
ETA_S2_293 = 0.57184                 # +/- 0.00005

# Host CaF2 constants
A_CAF2 = 5.451e-10                   # m (CaF2 lattice constant ~150 K; 5.463 A at 295 K)
MU_F = 2.628868 * MU_N               # 19F magnetic moment (I = 1/2, 100% natural abundance)
GAMMA_F = 2.0 * MU_F / HBAR          # 2.51815e8 rad / (s T)
THETA_D_CAF2 = 510.0                 # K (CaF2 Debye temperature)
OMEGA_D_CAF2 = KB * THETA_D_CAF2 / HBAR
RHO_CAF2 = 3180.0                    # kg / m^3
N_ATOM_CAF2 = 12.0 / (A_CAF2**3)
V_D_CAF2 = OMEGA_D_CAF2 / ((6.0 * np.pi**2 * N_ATOM_CAF2)**(1.0 / 3.0))
N_CAF2_VUV = 1.585                   # CaF2 refractive index at 148.38 nm (brackets 1.588 at 148.2 nm [2405.09577] & 1.582 at 148.5 nm [2607.21245])


# =============================================================================
# HELPER FUNCTIONS: SPIN ALGEBRA, KRAMERS DOUBLETS, M1 OPERATORS, LATTICE
# =============================================================================
SX2 = np.array([[0, 1], [1, 0]], dtype=complex)
SY2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
SZ2 = np.array([[1, 0], [0, -1]], dtype=complex)
SIG2 = [SX2, SY2, SZ2]


def spin_ops(I):
    dim = int(round(2 * I + 1))
    m = np.arange(I, -I - 0.5, -1.0)
    Iz = np.diag(m).astype(complex)
    Ip = np.zeros((dim, dim), dtype=complex)
    for k in range(dim - 1):
        Ip[k, k + 1] = np.sqrt(I * (I + 1) - m[k + 1] * (m[k + 1] + 1))
    Im = Ip.conj().T
    Ix = 0.5 * (Ip + Im)
    Iy = -0.5j * (Ip - Im)
    return Ix, Iy, Iz


def quad_doublets(I, eta):
    """Return sorted Kramers doublets [(E, P_(dimx2), c_xyz)] where P^dag I_a P = c_a sigma_a."""
    Ix, Iy, Iz = spin_ops(I)
    dim = int(round(2 * I + 1))
    Hq = 3.0 * (Iz @ Iz) - I * (I + 1.0) * np.eye(dim) + eta * (Ix @ Ix - Iy @ Iy)
    evals, evecs = eigh(Hq)
    doublets = []
    for k in range(0, dim, 2):
        assert abs(evals[k + 1] - evals[k]) < 1e-11
        P = evecs[:, [k, k + 1]]
        _, u = eigh(P.conj().T @ Iz @ P)
        P = P @ u[:, [1, 0]]
        mx = P[:, 0].conj() @ Ix @ P[:, 1]
        if abs(mx) > 1e-12:
            P[:, 1] *= np.conj(mx / abs(mx))
        else:
            my = P[:, 0].conj() @ Iy @ P[:, 1]
            if abs(my) > 1e-12:
                P[:, 1] *= np.conj(my / (1j * abs(my)))
        cx = float(np.real((P.conj().T @ Ix @ P)[0, 1]))
        cy = float(np.real(+1j * (P.conj().T @ Iy @ P)[0, 1]))
        cz = float(np.real((P.conj().T @ Iz @ P)[0, 0]))
        # Verify exact Pauli projection P^dag I_a P = c_a sigma_a for all a in {x, y, z}
        for op, c_val, s2 in ((Ix, cx, SX2), (Iy, cy, SY2), (Iz, cz, SZ2)):
            assert np.allclose(P.conj().T @ op @ P, c_val * s2, atol=1e-12)
        doublets.append((float(evals[k]), P, np.array([cx, cy, cz])))
    return doublets


def build_m1_ops():
    """Exact normalized Cartesian M1 transition operators T_x, T_y, T_z (4x6), sum_a ||T_a||_F^2 = 1."""
    def wigner3j(j1, j2, j3, m1, m2, m3):
        if abs(m1 + m2 + m3) > 1e-9 or not (abs(j1 - j2) <= j3 <= j1 + j2):
            return 0.0
        f = lambda x: math.factorial(int(round(x)))
        tri = math.sqrt(f(j1+j2-j3)*f(j1-j2+j3)*f(-j1+j2+j3)/f(j1+j2+j3+1))
        pref = ((-1)**int(round(j1-j2-m3)) * tri *
                math.sqrt(f(j1+m1)*f(j1-m1)*f(j2+m2)*f(j2-m2)*f(j3+m3)*f(j3-m3)))
        kmin = int(round(max(0, j2-j3-m1, j1-j3+m2)))
        kmax = int(round(min(j1+j2-j3, j1-m1, j2+m2)))
        s = sum(((-1)**k) / (f(k)*f(j1+j2-j3-k)*f(j1-m1-k)*f(j2+m2-k)
                             *f(j3-j2+m1+k)*f(j3-j1-m2+k)) for k in range(kmin, kmax + 1))
        return pref * s

    mg = np.arange(I_G, -I_G - 0.5, -1.0)
    me = np.arange(I_E, -I_E - 0.5, -1.0)
    Tq = {}
    for q in (-1, 0, 1):
        M = np.zeros((4, 6), dtype=complex)
        for ie, m_e in enumerate(me):
            for ig, m_g in enumerate(mg):
                M[ie, ig] = ((-1)**int(round(I_E - m_e))
                             * wigner3j(I_E, 1.0, I_G, -m_e, q, m_g))
        Tq[q] = M
    Tx = (Tq[-1] - Tq[1]) / np.sqrt(2.0)
    Ty = 1j * (Tq[-1] + Tq[1]) / np.sqrt(2.0)
    Tz = Tq[0]
    norm = np.sqrt(sum(np.sum(np.abs(T)**2) for T in (Tx, Ty, Tz)))
    Tx, Ty, Tz = Tx / norm, Ty / norm, Tz / norm
    # Verify rotational equivariance (vector operator commutation [I_a, T_b] = i eps_abc T_c)
    Ixg, Iyg, Izg = spin_ops(I_G)
    Ixe, Iye, Ize = spin_ops(I_E)
    assert np.allclose(Ize @ Tx - Tx @ Izg, 1j * Ty, atol=1e-12)
    assert np.allclose(Ixe @ Ty - Ty @ Ixg, 1j * Tz, atol=1e-12)
    assert np.allclose(Iye @ Tz - Tz @ Iyg, 1j * Tx, atol=1e-12)
    assert np.isclose(sum(np.sum(np.abs(T)**2) for T in (Tx, Ty, Tz)), 1.0, atol=1e-12)
    return Tx, Ty, Tz


def build_fluorite_f_lattice(R_cut_A, geom="pristine_Oh"):
    """Build 19F sublattice around substitutional Th at origin for the 4 physical defect geometries."""
    ra = (A_CAF2 * 1e10) / 2.0  # 2.7255 A
    nmax = int(math.ceil(R_cut_A / ra)) + 1
    pts = []
    for ix in range(-nmax, nmax + 1):
        for iy in range(-nmax, nmax + 1):
            for iz in range(-nmax, nmax + 1):
                r = np.array([ix + 0.5, iy + 0.5, iz + 0.5]) * ra
                if np.linalg.norm(r) <= R_cut_A:
                    pts.append(r)
    pts = np.array(pts, dtype=float)
    if geom == "C2v_unrelaxed_2Fi":
        fi = np.array([[ra, 0.0, 0.0], [0.0, ra, 0.0]])
        pts = np.vstack([pts, fi])
    elif geom == "C2v_DFT_relaxed_2Fi":
        # Y. Li et al. (arXiv:2610.39288, Supplement Table): 98-atom neutral Th_Ca + 2 F_i^- monomer core
        # with r_Th-Fi = 2.298 A and F_i^- - Th - F_i^- angle = 70.8 deg symmetric around [110]
        a1 = math.radians(45.0 - 70.8 / 2.0)
        a2 = math.radians(45.0 + 70.8 / 2.0)
        fi = np.array([[2.298 * math.cos(a1), 2.298 * math.sin(a1), 0.0],
                       [2.298 * math.cos(a2), 2.298 * math.sin(a2), 0.0]])
        pts = np.vstack([pts, fi])
    elif geom == "C3v_monomer_F90":
        # Schematic 10-coordinate C_3v F_90 monomer (Pimon et al. 2612.15403 Fig. 1 & Wang & Zhao 2612.12630):
        # 7 cube corners + 3 fluorines arranged in a C_3v triangle around the vacant [111] corner at r ~ 2.32 A
        mask = ~np.all(np.isclose(pts, np.array([0.5, 0.5, 0.5]) * ra, atol=1e-9), axis=1)
        pts = pts[mask]
        t = 0.18
        v1 = np.array([1.0, t, t]); v1 /= np.linalg.norm(v1)
        v2 = np.array([t, 1.0, t]); v2 /= np.linalg.norm(v2)
        v3 = np.array([t, t, 1.0]); v3 /= np.linalg.norm(v3)
        pts = np.vstack([pts, np.vstack([v1, v2, v3]) * 2.32])
    elif geom != "pristine_Oh":
        raise ValueError(f"Unknown geom: {geom}")
    pts = pts * 1e-10  # meters
    dists = np.linalg.norm(pts, axis=1)
    order = np.argsort(dists)
    pts, dists = pts[order], dists[order]
    # Steric sanity check on inner 16 spins: no unphysical F-F overlap (< 1.85 A)
    p16 = pts[:16]
    dr16 = np.linalg.norm(p16[:, None, :] - p16[None, :, :], axis=2)
    np.fill_diagonal(dr16, 1.0)
    assert np.min(dr16) > 1.85e-10, f"Unphysical F-F overlap in {geom}: {np.min(dr16)*1e10:.3f} A"
    return pts, dists


# =============================================================================
# SECTION 1: RADIATIVE BRANCHING RATIO & NONRADIATIVE QUENCHING BOUNDS (PART 1)
# =============================================================================
print("=" * 78)
print("SECTION 1: RADIATIVE BRANCHING RATIO & DARK/RADIATION QUENCHING BOUNDS")
print("=" * 78)

# 1.1 Site-resolved unquenched lifetimes (Hiraki et al., Science 2026, arXiv:2509.00041 Table 5 [Appendix])
# Concentrations reported in 2509.00041 Sec. 2: X2 = 5.0e18 cm^-3 (5e15 mm^-3), C13 = 0.8e18, C10 = 0.4e18.
# (Nominal values reported in K. Li et al. 2610.04205: X2 ~ 4.0e18, C13 ~ 0.8e18, C10 ~ 0.3e18 — checked below.)
hiraki_s1 = [("X2", 5.0, 628.9, 1.4), ("C13", 0.8, 626.9, 1.3), ("C10", 0.4, 630.4, 1.4)]
hiraki_s2 = [("X2", 5.0, 629.9, 1.1), ("C13", 0.8, 633.1, 2.0), ("C10", 0.4, 632.6, 2.6)]
hiraki_s3 = [("X2", 5.0, 619.4, 5.1), ("C13", 0.8, 600.2, 20.0)]
hiraki_s4 = [("X2", 5.0, 619.0, 2.7), ("C13", 0.8, 632.0, 9.1)]

def weighted_mean(rows):
    vals = np.array([r[2] for r in rows])
    errs = np.array([r[3] for r in rows])
    w = 1.0 / errs**2
    mu = float(np.sum(w * vals) / np.sum(w))
    sig = float(1.0 / np.sqrt(np.sum(w)))
    c2 = float(np.sum(((vals - mu) / errs)**2))
    return mu, sig, c2, len(rows) - 1

tau_s1, sig_s1, c2_s1, dof_s1 = weighted_mean(hiraki_s1)
tau_s2, sig_s2, c2_s2, dof_s2 = weighted_mean(hiraki_s2)
tau_s3, sig_s3, c2_s3, dof_s3 = weighted_mean(hiraki_s3)
tau_s4, sig_s4, c2_s4, dof_s4 = weighted_mean(hiraki_s4)
tau_s34, sig_s34, c2_s34, dof_s34 = weighted_mean(hiraki_s3 + hiraki_s4)
tau_s12, sig_s12, _, _ = weighted_mean(hiraki_s1 + hiraki_s2)

print("Site-resolved unquenched lifetimes (Hiraki et al. 2509.00041 Table 5 [Appendix], stat 1-sigma):")
print(f"  Site 1 (O-center): tau = {tau_s1:.2f} +/- {sig_s1:.2f} s  (chi2/dof={c2_s1:.2f}/{dof_s1})")
print(f"  Site 2 (D211):     tau = {tau_s2:.2f} +/- {sig_s2:.2f} s  (chi2/dof={c2_s2:.2f}/{dof_s2})")
print(f"  Site 3 (D01):      tau = {tau_s3:.2f} +/- {sig_s3:.2f} s  (chi2/dof={c2_s3:.2f}/{dof_s3})")
print(f"  Site 4 (D200):     tau = {tau_s4:.2f} +/- {sig_s4:.2f} s  (chi2/dof={c2_s4:.2f}/{dof_s4})")
print(f"  Sites 3+4 pooled:  tau = {tau_s34:.2f} +/- {sig_s34:.2f} s  (chi2/dof={c2_s34:.2f}/{dof_s34})")

# Model-independent differential dark quenching bounds (independent of n^3 and tau_vac)
dG_12 = 1.0 / tau_s1 - 1.0 / tau_s2
dG_12_err = math.sqrt((sig_s1 / tau_s1**2)**2 + (sig_s2 / tau_s2**2)**2)
bound_12_95 = abs(dG_12) + 1.96 * dG_12_err
frac_12_95 = bound_12_95 * tau_s2

dG_34_2 = 1.0 / tau_s34 - 1.0 / tau_s2
dG_34_2_err = math.sqrt((sig_s34 / tau_s34**2)**2 + (sig_s2 / tau_s2**2)**2)
z_34_2 = dG_34_2 / dG_34_2_err

dG_34_12 = 1.0 / tau_s34 - 1.0 / tau_s12
dG_34_12_err = math.sqrt((sig_s34 / tau_s34**2)**2 + (sig_s12 / tau_s12**2)**2)
z_34_12 = dG_34_12 / dG_34_12_err

print("Model-independent differential decay rates (zero local-field / tau_vac dependence):")
print(f"  Gamma(S1)-Gamma(S2)    = {dG_12*1e6:+.2f} +/- {dG_12_err*1e6:.2f} us^-1 ({dG_12/dG_12_err:+.2f} sigma)"
      f" => |Delta Gamma_nr| <= {bound_12_95*1e6:.2f} us^-1 (< {frac_12_95*100:.2f}% of Gamma_rad, 95% CL)")
print(f"  Gamma(S3+4)-Gamma(S2)  = {dG_34_2*1e6:+.2f} +/- {dG_34_2_err*1e6:.2f} us^-1 ({z_34_2:+.2f} sigma; {dG_34_2*tau_s2*100:+.2f}%)")
print(f"  Gamma(S3+4)-Gamma(S1+2)= {dG_34_12*1e6:+.2f} +/- {dG_34_12_err*1e6:.2f} us^-1 ({z_34_12:+.2f} sigma; {dG_34_12*tau_s12*100:+.2f}%)")
assert frac_12_95 < 0.008
assert z_34_2 > 4.0

# Concentration slope dGamma/dn_Th: primary with 2509.00041 own concentrations (0.4, 0.8, 5.0) x 10^18 cm^-3
# plus sensitivity check with 2610.04205 nominal concentrations (0.3, 0.8, 4.0) x 10^18 cm^-3.
def weighted_slope(rows):
    x = np.array([r[1] for r in rows])
    y = np.array([1.0 / r[2] for r in rows])
    sy = np.array([r[3] / r[2]**2 for r in rows])
    w = 1.0 / sy**2
    S, Sx, Sy, Sxx, Sxy = np.sum(w), np.sum(w*x), np.sum(w*y), np.sum(w*x**2), np.sum(w*x*y)
    det = S * Sxx - Sx**2
    return float((S*Sxy - Sx*Sy) / det), float(np.sqrt(S / det))

def comb_slope(c_x2, c_c13, c_c10):
    s1 = [("X2", c_x2, 628.9, 1.4), ("C13", c_c13, 626.9, 1.3), ("C10", c_c10, 630.4, 1.4)]
    s2 = [("X2", c_x2, 629.9, 1.1), ("C13", c_c13, 633.1, 2.0), ("C10", c_c10, 632.6, 2.6)]
    sl1, sle1 = weighted_slope(s1)
    sl2, sle2 = weighted_slope(s2)
    w_sl = 1.0 / sle1**2 + 1.0 / sle2**2
    sl = (sl1 / sle1**2 + sl2 / sle2**2) / w_sl
    sle = 1.0 / math.sqrt(w_sl)
    return sl, sle, abs(sl) + 1.96 * sle

sl_p, sle_p, sl_b95_p = comb_slope(5.0, 0.8, 0.4)
sl_alt, sle_alt, sl_b95_alt = comb_slope(4.0, 0.8, 0.3)
print(f"Concentration slope dGamma/dn_Th (S1+S2 combined, 2509.00041 conc 0.4/0.8/5.0e18 cm^-3):")
print(f"  Primary: {sl_p*1e6:+.2f} +/- {sle_p*1e6:.2f} us^-1/(10^18 cm^-3) => 95% CL |dGamma/dn_Th| <= {sl_b95_p*1e6:.2f} us^-1/(10^18 cm^-3)")
print(f"  Check (2610.04205 conc 0.3/0.8/4.0e18): {sl_alt*1e6:+.2f} +/- {sle_alt*1e6:.2f} => <= {sl_b95_alt*1e6:.2f} us^-1/(10^18 cm^-3)")
assert sl_b95_p < 2.5e-6 and sl_b95_alt < 3.0e-6

# 1.2 Global bulk unquenched CaF2 lifetime (6 independent measurements, 2024-2026)
exps_glob = [
    ("Hiraki 2024", 0, 645.0, 37.0),
    ("Tiedau 2024", 0, 630.0, 15.0),
    ("Zhang 2024",  0, 641.0,  4.0),
    ("Schaden 2025",0, 618.0,  9.0),
    ("Hiraki 2026", 0, tau_s12, sig_s12),
    ("Huang 2026",  0, 631.0,  2.0),
]
tau_glob, sig_glob_raw, c2_glob, dof_glob = weighted_mean(exps_glob)
pdg_S = math.sqrt(max(1.0, c2_glob / dof_glob))
sig_glob_pdg = sig_glob_raw * pdg_S
tau_c_use, sig_tc_use = 630.0, 3.0  # conservative systematic-inclusive bulk CaF2 lifetime
FWHM_RAD = 1.0 / (2.0 * np.pi * tau_c_use)
print(f"Global bulk CaF2 lifetime (6 expts): {tau_glob:.2f} +/- {sig_glob_raw:.2f} s (chi2/dof={c2_glob:.2f}/{dof_glob}, PDG S={pdg_S:.2f} => +/-{sig_glob_pdg:.2f} s; conservative 630.0 +/- 3.0 s)")
print(f"  Natural radiative FWHM = 1/(2*pi*tau_c) = {FWHM_RAD*1e3:.4f} mHz, T_2_max = 2*tau_c = {2*tau_c_use:.1f} s")

# 1.3 Common-mode B_rad bounds vs trapped-ion tau_vac = 2020 (+866/-433) s (Yamaguchi 2024, T_1/2 = 1400 +600/-300 s)
#     using rate-Gaussian likelihood (both symmetric sigma and exact asymmetric +1.350/-1.485e-4 s^-1)
#     and TRUE exact profile likelihood over nuisance parameters (F, tau_CaF2) constrained to B_rad in (0, 1].
G_VAC_OBS = math.log(2.0) / 1400.0
SIG_G_HI = math.log(2.0) / 1100.0 - G_VAC_OBS   # +1.350e-4 s^-1
SIG_G_LO = G_VAC_OBS - math.log(2.0) / 2000.0   # -1.485e-4 s^-1
SIG_G_VAC = 0.5 * (SIG_G_HI + SIG_G_LO)         #  1.418e-4 s^-1
B_grid = np.linspace(0.001, 1.0, 1000)
rng = np.random.default_rng(20260334)

def brad_bounds(label, F_mean, F_sig):
    F_draws = rng.normal(F_mean, F_sig, 20000) if F_sig > 0 else np.full(20000, F_mean)
    tc_draws = rng.normal(tau_c_use, sig_tc_use, 20000)
    prod = (F_draws * tc_draws)[:, None]
    Gpred = B_grid[None, :] / prod
    # Bayesian flat-prior [0,1] posterior: symmetric rate-Gaussian AND exact asymmetric rate-Gaussian
    post_rg = np.mean(np.exp(-0.5 * ((Gpred - G_VAC_OBS) / SIG_G_VAC)**2), axis=0)
    cdf_rg = np.cumsum(post_rg) / np.sum(post_rg)
    b90_rg = float(B_grid[np.searchsorted(cdf_rg, 0.10)])
    b95_rg = float(B_grid[np.searchsorted(cdf_rg, 0.05)])

    sig_asym = np.where(Gpred >= G_VAC_OBS, SIG_G_HI, SIG_G_LO)
    post_as = np.mean(np.exp(-0.5 * ((Gpred - G_VAC_OBS) / sig_asym)**2), axis=0)
    cdf_as = np.cumsum(post_as) / np.sum(post_as)
    b90_as = float(B_grid[np.searchsorted(cdf_as, 0.10)])

    # True exact profile likelihood over nuisance parameters (F, tau_c), referenced to constrained max on (0, 1]
    prof_nll = np.empty_like(B_grid)
    for idx_b, B in enumerate(B_grid):
        res = minimize(
            lambda u: 0.5 * ((B / (u[0] * u[1]) - G_VAC_OBS) / SIG_G_VAC)**2
                      + 0.5 * ((u[0] - F_mean) / F_sig)**2
                      + 0.5 * ((u[1] - tau_c_use) / sig_tc_use)**2,
            [F_mean, tau_c_use],
            method="Nelder-Mead",
            options={"xatol": 1e-6, "fatol": 1e-8},
        )
        prof_nll[idx_b] = res.fun
    d2ll_pl = 2.0 * (prof_nll - np.min(prof_nll))
    b90_pl = float(B_grid[np.where(d2ll_pl <= 1.6424)[0][0]])

    # Sensitivity check: Split-normal in tau_vac = 2020 (+866/-433) s
    tpred = prod / B_grid[None, :]
    tsig = np.where(tpred >= 2020.0, 866.0, 433.0)
    post_st = np.mean(np.exp(-0.5 * ((tpred - 2020.0) / tsig)**2), axis=0)
    cdf_st = np.cumsum(post_st) / np.sum(post_st)
    b90_st = float(B_grid[np.searchsorted(cdf_st, 0.10)])

    Gnr_90_rg = (1.0 - b90_rg) / tau_c_use
    print(f"  {label:43s} | F={F_mean:.3f}+/-{F_sig:.3f} | "
          f"Bay90>={b90_rg:.2f} (asym>={b90_as:.2f}, Bay95>={b95_rg:.2f}, Prof90>={b90_pl:.2f}) | "
          f"Split-tau>={b90_st:.2f} | Gnr<={Gnr_90_rg*1e4:.2f}e-4 s^-1")
    return b90_rg, b90_as, b95_rg, b90_pl, b90_st

F_n3 = N_CAF2_VUV**3
F_n3_sig = 3.0 * N_CAF2_VUV**2 * 0.005
F_lor = N_CAF2_VUV * ((N_CAF2_VUV**2 + 2.0) / 3.0)**2
F_emp = N_CAF2_VUV * (3.0 * N_CAF2_VUV**2 / (2.0 * N_CAF2_VUV**2 + 1.0))**2
print("Common-mode radiative branching ratio B_rad lower bounds (vs Yamaguchi 2024 T1/2 = 1400 +600/-300 s):")
print(f"  Unconstrained MLE at F=n^3: B_hat = {F_n3*tau_c_use*G_VAC_OBS:.3f} (>1, constrained max at physical boundary B=1)")
b1 = brad_bounds("M1 exact n^3 (n = 1.585 +/- 0.005)", F_n3, F_n3_sig)
b2 = brad_bounds("M1 n^3 + conservative +/-15% EB/local-field", F_n3, 0.15 * F_n3)
b3 = brad_bounds("E1 Lorentz-cavity stress-test (+/-5%)", F_lor, 0.05 * F_lor)
b4 = brad_bounds("E1 empty-cavity stress-test (+/-5%)", F_emp, 0.05 * F_emp)
assert b1[0] >= 0.54 and b2[0] >= 0.52 and b1[3] >= 0.70


# =============================================================================
# SECTION 2: EXACT ZERO-FIELD 19F SPIN-BATH DEPHASING & 512x512 ED VALIDATION
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: EXACT ZERO-FIELD 19F SPIN-BATH DEPHASING & 512x512 ED VALIDATION")
print("=" * 78)

# 2.1 Benchmark 1: Classic CaF2 19F homonuclear NMR Van Vleck sqrt(M2) (Bruce 1957: 3.60, 2.22, 1.50 G;
#     corresponding to M2 = 12.96, 4.93, 2.25 G^2)
ra_m = A_CAF2 / 2.0  # 2.7255 A (150 K)
a_295 = 5.463e-10
pts_ff = []
for ix in range(-6, 7):
    for iy in range(-6, 7):
        for iz in range(-6, 7):
            if ix == 0 and iy == 0 and iz == 0:
                continue
            r = np.array([ix, iy, iz], dtype=float) * (a_295 / 2.0)
            if np.linalg.norm(r) <= 15.0e-10:
                pts_ff.append(r)
pts_ff = np.array(pts_ff)
r_ff = np.linalg.norm(pts_ff, axis=1)
m2_nmr = {}
for dlab, bhat in [("[100]", np.array([1., 0., 0.])),
                   ("[110]", np.array([1., 1., 0.]) / np.sqrt(2)),
                   ("[111]", np.array([1., 1., 1.]) / np.sqrt(3))]:
    c = (pts_ff @ bhat) / r_ff
    m2_T2 = 0.75 * (GAMMA_F * HBAR)**2 * 0.75 * (MU_0_OVER_4PI**2) * np.sum(((1.0 - 3.0*c**2)**2) / r_ff**6)
    m2_nmr[dlab] = m2_T2 * 1e8  # G^2
print("Benchmark 1 — CaF2 19F NMR Van Vleck sqrt(M2) (a=5.463 A):")
print(f"  [100]: {math.sqrt(m2_nmr['[100]']):.3f} G (Bruce 1957: 3.60 G) | "
      f"[110]: {math.sqrt(m2_nmr['[110]']):.3f} G (2.22 G) | "
      f"[111]: {math.sqrt(m2_nmr['[111]']):.3f} G (1.50 G)")
assert abs(math.sqrt(m2_nmr["[100]"]) - 3.60) / 3.60 < 0.02
assert abs(math.sqrt(m2_nmr["[110]"]) - 2.22) / 2.22 < 0.02
assert abs(math.sqrt(m2_nmr["[111]"]) - 1.50) / 1.50 < 0.02

# 2.2 Exact infinite-3D-lattice zero-field non-secular <B_a^2> and <Bdot_a^2> across 4 defect geometries,
#     evaluated in each geometry's true EFG principal frame (R_frame columns = e_x, e_y, e_z).
def zf_bath_moments(pts_m, R_frame=None, inner_cut_m=10.5e-10):
    """Exact zero-field non-secular <B_a^2> (T^2) and <Bdot_a^2> (T^2/s^2) in frame R_frame."""
    p_rot = pts_m if R_frame is None else (pts_m @ R_frame)
    r = np.linalg.norm(p_rot, axis=1)
    n = p_rot / r[:, None]
    pref_B = MU_0_OVER_4PI * HBAR * GAMMA_F
    pref_FF = MU_0_OVER_4PI * HBAR * GAMMA_F**2
    eye3 = np.eye(3)[None, :, :]
    G = (pref_B / (r**3))[:, None, None] * (3.0 * n[:, :, None] * n[:, None, :] - eye3)
    B2 = 0.25 * np.sum(G**2, axis=(0, 2))
    mask = r <= inner_cut_m
    P = p_rot[mask]
    Gp = G[mask]
    M = len(P)
    Bdot2 = np.zeros(3)
    eps = np.zeros((3, 3, 3))
    eps[0, 1, 2] = eps[1, 2, 0] = eps[2, 0, 1] = 1.0
    eps[0, 2, 1] = eps[2, 1, 0] = eps[1, 0, 2] = -1.0
    for j in range(M - 1):
        dv = P[j + 1:] - P[j]
        rk = np.linalg.norm(dv, axis=1)
        sub = rk <= 9.0e-10
        if not np.any(sub):
            continue
        dv = dv[sub]; rk = rk[sub]
        nk = dv / rk[:, None]
        Jk = (pref_FF / (rk**3))[:, None, None] * (np.eye(3)[None, :, :] - 3.0 * nk[:, :, None] * nk[:, None, :])
        Aj = np.einsum("bde,ad->aeb", eps, Gp[j])
        M1 = -np.einsum("aeb,kbc->kaec", Aj, Jk)
        Ak = np.einsum("bdc,kad->kacb", eps, Gp[j + 1:][sub])
        M2 = -np.einsum("kacb,keb->kaec", Ak, Jk)
        Bdot2 += (1.0 / 16.0) * np.sum((M1 + M2)**2, axis=(0, 2, 3))
    tau_flip = np.sqrt(B2 / Bdot2)
    return B2, Bdot2, tau_flip

# Rotation matrices (columns = EFG principal axes [e_x, e_y, e_z] in crystal cubic coordinates):
R_CUB = np.eye(3)
R_C2V = np.column_stack([[1., -1., 0.] / np.sqrt(2), [1., 1., 0.] / np.sqrt(2), [0., 0., 1.]])
R_C3V = np.column_stack([[1., -1., 0.] / np.sqrt(2), [1., 1., -2.] / np.sqrt(6), [1., 1., 1.] / np.sqrt(3)])

geoms = [
    ("Pristine O_h CaF2",              "pristine_Oh",        R_CUB),
    ("Unrelaxed C2v + 2Fi- (EFG)",     "C2v_unrelaxed_2Fi",  R_C2V),
    ("DFT-relaxed 2Fi- (C2v EFG)",     "C2v_DFT_relaxed_2Fi",R_C2V),
    ("DFT-relaxed 2Fi- (cubic frame)", "C2v_DFT_relaxed_2Fi",R_CUB),
    ("10-coord F_90 (C3v EFG)",        "C3v_monomer_F90",    R_C3V),
]
zf_results = {}
print("Infinite-3D-lattice exact zero-field non-secular 19F bath moments (R_B=26 A, R_pair=10.5 A):")
for gname, gkey, Rmat in geoms:
    pts_g, d_g = build_fluorite_f_lattice(26.0, gkey)
    S6 = float(np.sum((ra_m / d_g)**6))
    B2, Bdot2, tau_f = zf_bath_moments(pts_g, R_frame=Rmat, inner_cut_m=10.5e-10)
    B_rms_G = math.sqrt(float(np.sum(B2))) * 1e4
    prod_G2us = (B2 * 1e8) * (tau_f * 1e6)
    zf_results[gname] = (S6, B2, Bdot2, tau_f, B_rms_G, prod_G2us)
    print(f"  {gname:30s}: S6={S6:6.3f} | B_rms={B_rms_G:5.3f} G | "
          f"tau_flip={np.round(tau_f*1e6, 2)} us | B_a^2*tau_a={np.round(prod_G2us, 1)} G^2*us")

assert abs(zf_results["Pristine O_h CaF2"][0] - 20.639) < 0.01

# 2.3 Benchmark 2: Exact reproduction of Kazakov (2012) Eq. (71) algebraic coefficients & rates
#     + exact updated zero-field polarization-resolved linewidths for Site 2 & frozen Site 1!
Tx, Ty, Tz = build_m1_ops()
T_cart = [Tx, Ty, Tz]

def zf_line_rates(eta, mu_g_val, mu_e_val, B2_vec, tau_vec, alpha_shape=math.sqrt(math.pi / 2.0)):
    """Exact zero-field optical coherence rates Gamma_2/(2*pi) and FWHM = Gamma_2/pi for all 6 lines & polarizations."""
    dbl_g = quad_doublets(I_G, eta)
    dbl_e = quad_doublets(I_E, eta)
    lines = [
        ("a (3/2->1/2)", 1, 0),
        ("b (5/2->3/2)", 2, 1),
        ("c (1/2->1/2)", 0, 0),
        ("d (3/2->3/2)", 1, 1),
        ("e (1/2->3/2)", 0, 1),
        ("f (5/2->1/2)", 2, 0),
    ]
    out = {}
    for lname, gi, ei in lines:
        _, Pg, cg = dbl_g[gi]
        _, Pe, ce = dbl_e[ei]
        mg = (mu_g_val / I_G) * cg
        me = (mu_e_val / I_E) * ce
        pol_info = {}
        w_sum, s_sum = 0.0, 0.0
        for a_idx, alab in enumerate(("x", "y", "z")):
            T2 = Pe.conj().T @ T_cart[a_idx] @ Pg
            s = float(np.sum(np.abs(T2)**2))
            if s < 1e-10:
                continue
            M2_b = np.zeros(3)
            for b in range(3):
                comm = (me[b] / HBAR) * (SIG2[b] @ T2) - (mg[b] / HBAR) * (T2 @ SIG2[b])
                M2_b[b] = B2_vec[b] * float(np.real(np.sum(np.conj(comm) * comm))) / s
                D_T2 = ((me[b]**2 + mg[b]**2) * T2 - 2.0 * me[b] * mg[b] * (SIG2[b] @ T2 @ SIG2[b])) / (HBAR**2)
                assert np.allclose(B2_vec[b] * D_T2, M2_b[b] * T2, atol=1e-6 * max(1.0, M2_b[b]))
            gam_rad_s = alpha_shape * float(np.sum(M2_b * tau_vec))
            gam_hz = gam_rad_s / (2.0 * np.pi)
            fwhm_hz = 2.0 * gam_hz
            pol_info[alab] = (s, gam_hz, fwhm_hz, float(np.sqrt(np.sum(M2_b))) / (2.0 * np.pi))
            w_sum += s * gam_hz
            s_sum += s
        out[lname] = (pol_info, w_sum / s_sum if s_sum > 0 else 0.0, s_sum)
    return out

# Benchmark 2: Exact match to Kazakov (2012) Eq. (71) analytical formulas (H_Th^2 = 48.5 G^2, tc = 15 us, eta = 0)
kaz_B2 = np.full(3, (48.5 / 3.0) * 1e-8)
kaz_tc = np.full(3, 15.0e-6)
mg_k, me_k = 0.45, -0.076
kaz_rates = zf_line_rates(0.0, mg_k * MU_N, me_k * MU_N, kaz_B2, kaz_tc, alpha_shape=1.0)
kaz_pref = (48.5e-8 * 15.0e-6 / (3.0 * HBAR**2)) * (MU_N**2) / (2.0 * np.pi)
# Verify EXACT machine-precision match to Kazakov Eq. (71) algebraic expressions:
assert np.isclose(kaz_rates["b (5/2->3/2)"][1], kaz_pref * (me_k**2 - 2.0*me_k*mg_k + mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["a (3/2->1/2)"][1], kaz_pref * (me_k**2 - 0.4*me_k*mg_k + 0.36*mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["d (3/2->3/2)"][1], kaz_pref * (me_k**2 - 1.2*me_k*mg_k + 0.36*mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["e (1/2->3/2)"][1], kaz_pref * (me_k**2 - 0.4*me_k*mg_k + 0.76*mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["c (1/2->1/2)"][0]["x"][1], kaz_pref * (me_k**2 + (2.0/15.0)*me_k*mg_k + 0.76*mg_k**2), rtol=1e-12)
# On z-pol of Line c (1/2->1/2), T_z ~ I couples |+1/2><+1/2| and |-1/2><-1/2| via secular coherence transfer (-24/15 mu_e mu_g),
# giving -26/15 mu_e mu_g instead of Kazakov's diagonal-only -2/15 mu_e mu_g:
assert np.isclose(kaz_rates["c (1/2->1/2)"][0]["z"][1], kaz_pref * (me_k**2 - (26.0/15.0)*me_k*mg_k + 0.76*mg_k**2), rtol=1e-12)
print("\nBenchmark 2 — Kazakov (2012) Eq. (71) exact algebraic verification (alpha=1, H^2=48.5 G^2, tc=15 us, eta=0):")
print("  Exact <1e-12 match to Kazakov Eq.(71) on Lines a,b,d,e & c(x/y-pol) (~2.5% vs Kazakov's rounded printed numbers);")
print("  on c(z-pol), exact 2x2 dissipator also captures the -24/15 mu_e*mu_g secular coherence-transfer term.")
print(f"  Line b: {kaz_rates['b (5/2->3/2)'][1]:.2f} Hz (Kaz: 251) | Line a: {kaz_rates['a (3/2->1/2)'][1]:.2f} Hz (Kaz: 84) | "
      f"Line d: {kaz_rates['d (3/2->3/2)'][1]:.2f} Hz (Kaz: 108) | Line e: {kaz_rates['e (1/2->3/2)'][1]:.2f} Hz (Kaz: 158)")

# Print exact Site 2 Kramers doublet moments (P^dag I_a P = c_a sigma_a, verified to <1e-12)
_dg_s2 = quad_doublets(I_G, ETA_S2_150)
_de_s2 = quad_doublets(I_E, ETA_S2_150)
print("\nExact Site 2 Kramers doublet Pauli moments (eta=0.59163, mu_g=+0.366, mu_e=-0.378 mu_N):")
for _lab, _d in zip(("g_1/2", "g_3/2", "g_5/2"), _dg_s2):
    print(f"  {_lab}: {np.round((MU_G_N/I_G)*_d[2], 5)} mu_N")
for _lab, _d in zip(("e_1/2", "e_3/2"), _de_s2):
    print(f"  {_lab}: {np.round((MU_E_N/I_E)*_d[2], 5)} mu_N")

# Bath shape factors alpha = int_0^inf g(u) du with g''(0) = -1:
a_abr, b_abr = math.sqrt(3.0 * 0.72), math.sqrt(0.28)
ALPHA_ABR, _ = quad(lambda u: (math.sin(a_abr*u)/(a_abr*u) if u > 1e-12 else 1.0) * math.exp(-0.5*b_abr**2*u**2), 0, 40)
ALPHA_GAU = math.sqrt(math.pi / 2.0)
ALPHA_SEC = math.pi / 2.0

B2_dft_c2v, _, tau_dft_c2v = zf_results["DFT-relaxed 2Fi- (C2v EFG)"][1:4]
B2_dft_cub, _, tau_dft_cub = zf_results["DFT-relaxed 2Fi- (cubic frame)"][1:4]
B2_oh, _, tau_oh           = zf_results["Pristine O_h CaF2"][1:4]
B2_f90, _, tau_f90         = zf_results["10-coord F_90 (C3v EFG)"][1:4]

s2_dft_rates = zf_line_rates(ETA_S2_150, MU_G, MU_E, B2_dft_c2v, tau_dft_c2v, ALPHA_GAU)
s2_cub_rates = zf_line_rates(ETA_S2_150, MU_G, MU_E, B2_dft_cub, tau_dft_cub, ALPHA_GAU)
s2_oh_rates  = zf_line_rates(ETA_S2_150, MU_G, MU_E, B2_oh, tau_oh, ALPHA_GAU)
s1_f90_rates = zf_line_rates(0.0, MU_G, MU_E, B2_f90, tau_f90, ALPHA_GAU)

print(f"\nUpdated Zero-Field Homogeneous Linewidths (Gaussian bath alpha={ALPHA_GAU:.4f}; shape bracket [Abragam {ALPHA_ABR/ALPHA_GAU:.3f}x, Fine {ALPHA_SEC/ALPHA_GAU:.3f}x]):")
print("  Site 2 (eta = 0.59163, DFT-relaxed 2Fi- in true C2v EFG frame [1-10],[110],[001]):")
for lname in ["b (5/2->3/2)", "a (3/2->1/2)", "c (1/2->1/2)", "d (3/2->3/2)", "e (1/2->3/2)"]:
    pinfo, gam_avg, s_tot = s2_dft_rates[lname]
    fwhm_avg = 2.0 * gam_avg
    pol_str = ", ".join(f"{k}: FWHM={v[2]:.1f}Hz (s={v[0]:.4f})" for k, v in pinfo.items() if v[0] > 1e-3)
    print(f"    Line {lname}: avg FWHM={fwhm_avg:5.1f} Hz (T2={1e3/(np.pi*fwhm_avg):.2f} ms) | {pol_str}")
print(f"  Site 2 Line b comparisons: cubic-frame DFT-2Fi- = {2*s2_cub_rates['b (5/2->3/2)'][1]:.1f} Hz | "
      f"pristine O_h = {2*s2_oh_rates['b (5/2->3/2)'][1]:.1f} Hz (T2={1e3/(2*np.pi*s2_oh_rates['b (5/2->3/2)'][1]):.2f} ms)")
print(f"  Frozen Site 1 (eta=0, C3v F_90 EFG frame): Line b FWHM = {2*s1_f90_rates['b (5/2->3/2)'][1]:.1f} Hz, "
      f"Line a FWHM = {2*s1_f90_rates['a (3/2->1/2)'][1]:.1f} Hz")

# 2.4 Exact 512x512 zero-field many-body ED validation (229Th + distorted 19F_8 cube)
pts_8 = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], dtype=float) * (A_CAF2 / 4.0)
pts_8_dist = pts_8 * (1.0 + 0.03 * np.random.default_rng(42).standard_normal(pts_8.shape))
dimB = 256
idx8 = np.arange(dimB)
def pauli8(j, a):
    bit = 1 << j
    M = np.zeros((dimB, dimB), dtype=complex)
    if a == 2: M[idx8, idx8] = np.where((idx8 & bit) == 0, 0.5, -0.5)
    elif a == 0: M[idx8, idx8 ^ bit] = 0.5
    else: M[idx8, idx8 ^ bit] = np.where((idx8 & bit) == 0, -0.5j, 0.5j)
    return M
S8 = [[pauli8(j, a) for a in range(3)] for j in range(8)]
H_FF8 = np.zeros((dimB, dimB), dtype=complex)
pref_FF = MU_0_OVER_4PI * HBAR * GAMMA_F**2
pref_B = MU_0_OVER_4PI * HBAR * GAMMA_F
for j in range(8):
    for k in range(j + 1, 8):
        dv = pts_8_dist[k] - pts_8_dist[j]; r = np.linalg.norm(dv); nv = dv / r
        D = np.eye(3) - 3.0 * np.outer(nv, nv)
        for a in range(3):
            for b in range(3):
                if abs(D[a, b]) > 1e-12:
                    H_FF8 += (pref_FF / r**3) * D[a, b] * (S8[j][a] @ S8[k][b])
B8 = [np.zeros((dimB, dimB), dtype=complex) for _ in range(3)]
for j in range(8):
    dv = pts_8_dist[j]; r = np.linalg.norm(dv); nv = dv / r
    Tm = 3.0 * np.outer(nv, nv) - np.eye(3)
    for a in range(3):
        for b in range(3):
            if abs(Tm[a, b]) > 1e-12:
                B8[a] += (pref_B / r**3) * Tm[a, b] * S8[j][b]

B2_ed8 = np.array([float(np.real(np.trace(B8[a] @ B8[a]))) / dimB for a in range(3)])
Bdot2_ed8 = np.array([float(np.real(np.trace((1j*(H_FF8@B8[a] - B8[a]@H_FF8)) @ (1j*(H_FF8@B8[a] - B8[a]@H_FF8))))) / dimB for a in range(3)])
B2_an8, Bdot2_an8, tau_an8 = zf_bath_moments(pts_8_dist, inner_cut_m=10.0e-10)
assert np.allclose(B2_ed8, B2_an8, rtol=1e-11)
assert np.allclose(Bdot2_ed8, Bdot2_an8, rtol=1e-11)

dbl_g_s2 = quad_doublets(I_G, ETA_S2_150)
dbl_e_s2 = quad_doublets(I_E, ETA_S2_150)
_, Pg_b, cg_b = dbl_g_s2[2]; _, Pe_b, ce_b = dbl_e_s2[1]
mg_b = (MU_G / I_G) * cg_b; me_b = (MU_E / I_E) * ce_b
Hg512 = np.kron(np.eye(2), H_FF8); He512 = np.kron(np.eye(2), H_FF8)
for a in range(3):
    Hg512 -= (mg_b[a] / HBAR) * np.kron(SIG2[a], B8[a])
    He512 -= (me_b[a] / HBAR) * np.kron(SIG2[a], B8[a])
eg512, Ug512 = eigh(Hg512); ee512, Ue512 = eigh(He512)
T2_bx = Pe_b.conj().T @ Tx @ Pg_b
s_bx = float(np.sum(np.abs(T2_bx)**2))
T512 = np.kron(T2_bx, np.eye(dimB))
W512 = np.abs(Ue512.conj().T @ T512 @ Ug512)**2 / (dimB * s_bx)
dE512 = ee512[:, None] - eg512[None, :]
M2_ed512 = float(np.sum(W512 * dE512**2))
M2_axes = np.array([B2_ed8[b] * float(np.real(np.sum(np.abs((me_b[b]/HBAR)*(SIG2[b]@T2_bx) - (mg_b[b]/HBAR)*(T2_bx@SIG2[b]))**2))) / s_bx for b in range(3)])
assert np.isclose(np.sum(M2_axes), M2_ed512, rtol=1e-10)
print("\nExact 512x512 Zero-Field ED Validation (229Th + distorted 19F_8, Line b pol x):")
print(f"  Trace vs analytical pair formula: exact match to <1e-11 (tau_flip = {np.round(tau_an8*1e6, 2)} us)")
for t_us in (20, 40, 80, 150):
    t = t_us * 1e-6
    C_ed = float(np.sum(W512 * np.cos(dE512 * t)))
    chi_g = sum(M2_axes[a] * (tau_an8[a]**2) * (math.sqrt(math.pi/2)*(t/tau_an8[a])*erf((t/tau_an8[a])/math.sqrt(2)) + math.exp(-0.5*(t/tau_an8[a])**2) - 1.0) for a in range(3))
    C_cum = math.exp(-chi_g)
    print(f"  t = {t_us:3d} us ({t_us/(tau_an8[2]*1e6):4.1f} tau_flip): C_ED = {C_ed:.4f} vs C_GaussCum = {C_cum:.4f} (diff = {C_ed-C_cum:+.4f})")
    assert abs(C_ed - C_cum) < 0.015


# =============================================================================
# SECTION 3: HIGH-FIELD NON-MARKOVIAN DYNAMICS, CCE-2, CPMG-N & VUV RABI LIMIT
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: HIGH-FIELD NON-MARKOVIAN SPIN BATH, ECHO/CPMG-N & VUV RABI LIMIT")
print("=" * 78)

pts_hf, d_hf = build_fluorite_f_lattice(14.0)
mask_in = d_hf <= 9.6e-10
pts_in = pts_hf[mask_in]
N_in = len(pts_in)

def Y_cpmg_sq(w, T, N):
    x = w * T
    if N == 0:
        return np.where(x > 1e-9, 4.0 * np.sin(0.5 * x)**2 / np.where(x > 1e-9, w**2, 1.0), T**2)
    phi = 0.5 * x / N
    c = np.cos(phi)
    s_num = np.sin(N * phi) if (N % 2 == 0) else np.cos(N * phi)
    ratio = np.where(np.abs(c) > 1e-7, s_num / np.where(np.abs(c) > 1e-7, c, 1.0), float(N))
    return np.where(w > 1e-12, 16.0 * (np.sin(0.5 * phi)**4) * (ratio**2) / np.where(w > 1e-12, w**2, 1.0), 0.0)

def chi_gauss_cpmg(T, N, M2, tau):
    u = np.linspace(1e-6, 10.0, 12001)
    w = u / tau
    S_w = M2 * np.sqrt(2.0 * np.pi) * tau * np.exp(-0.5 * u**2)
    return float((1.0 / (2.0 * np.pi)) * np.trapezoid(S_w * Y_cpmg_sq(w, T, N), w))

# Verify exact 1/32 C2 T^4 Hahn-echo theorem AND exact 4x4 2-spin CCE-2 Hahn-echo formula
assert np.isclose(chi_gauss_cpmg(1e-7, 1, 1e6, 1e-5), (1.0 / 32.0) * (1e6 / 1e-10) * (1e-7)**4, rtol=1e-3)
I2 = np.eye(2, dtype=complex)
Iz1, Iz2 = 0.5 * np.kron(SZ2, I2), 0.5 * np.kron(I2, SZ2)
Ip1, Im1 = np.kron(0.5 * (SX2 + 1j*SY2), I2), np.kron(0.5 * (SX2 - 1j*SY2), I2)
Ip2, Im2 = np.kron(I2, 0.5 * (SX2 + 1j*SY2)), np.kron(I2, 0.5 * (SX2 - 1j*SY2))
_d, _Aj, _Ak, _T = 2345.0, 12000.0, -4500.0, 3e-4
_Hff = _d * (Iz1 @ Iz2 - 0.25 * (Ip1 @ Im2 + Im1 @ Ip2))
_Ue = expm(-1j * (_Hff + 0.5*(_Aj*Iz1 + _Ak*Iz2)) * (0.5*_T))
_Ug = expm(-1j * (_Hff - 0.5*(_Aj*Iz1 + _Ak*Iz2)) * (0.5*_T))
_L_mat = float(np.real(np.trace(_Ug.conj().T @ _Ue.conj().T @ _Ug @ _Ue))) / 4.0
_wx, _wz = 0.5 * _d, 0.5 * (_Aj - _Ak); _w = math.hypot(_wx, _wz)
_L_an = 1.0 - (4.0 * _wx**2 * _wz**2 / _w**4) * (math.sin(0.25 * _w * _T)**4)
assert np.isclose(_L_mat, _L_an, rtol=1e-12)

v_b_z = abs(me_b[2] - mg_b[2])
print(f"Site 2 Line b exact longitudinal differential moment |m_e,z - m_g,z| = {v_b_z/MU_N:.5f} mu_N")
print(f"Infinite-3D-lattice high-field dynamics (N_in={N_in} inner spins, R=9.6 A, Gaussian bath; 4x4 CCE-2 verified to <1e-12):")
hf_m2_unit = {}
hf_tau = {}
for dlab, bhat in [("[100]", np.array([1., 0., 0.])),
                   ("[110]", np.array([1., 1., 0.]) / np.sqrt(2)),
                   ("[111]", np.array([1., 1., 1.]) / np.sqrt(3))]:
    cos_j = (pts_hf @ bhat) / d_hf
    Aj_unit = MU_0_OVER_4PI * MU_N * GAMMA_F / (d_hf**3) * (3.0 * cos_j**2 - 1.0)
    M2_unit = 0.25 * float(np.sum(Aj_unit**2))
    hf_m2_unit[dlab] = M2_unit
    Aj_in = Aj_unit[:N_in]
    diff_r = pts_in[:, None, :] - pts_in[None, :, :]
    r_jk = np.linalg.norm(diff_r, axis=2)
    iu, ju = np.triu_indices(N_in, k=1)
    rp = r_jk[iu, ju]
    c_jk = (diff_r[iu, ju] @ bhat) / rp
    d_jk = MU_0_OVER_4PI * HBAR * GAMMA_F**2 / (rp**3) * (1.0 - 3.0 * c_jk**2)
    C2_unit = (1.0 / 32.0) * float(np.sum((d_jk**2) * (Aj_in[iu] - Aj_in[ju])**2))
    tau_f = math.sqrt(M2_unit / C2_unit)
    hf_tau[dlab] = tau_f
    M2 = M2_unit * (v_b_z / MU_N)**2
    C2 = C2_unit * (v_b_z / MU_N)**2
    kappa = math.sqrt(M2) * tau_f
    T2_c = {}
    for Np in (0, 1, 4, 16, 64):
        th = 1e-4
        while chi_gauss_cpmg(th, Np, M2, tau_f) < 1.0 and th < 100.0:
            th *= 2.0
        tl = th / 2.0
        while chi_gauss_cpmg(tl, Np, M2, tau_f) > 1.0 and tl > 1e-8:
            tl /= 2.0
        T2_c[Np] = brentq(lambda t: chi_gauss_cpmg(t, Np, M2, tau_f) - 1.0, tl, th, rtol=1e-4)
    # Vectorized exact SU(2) CCE-2 Hahn echo over all inner pairs r_jk <= 7.0 A:
    # For H_e/g = H_FF^sec +/- (1/2) sum A_j I_jz, each pair gives L_pair = 1 - [4 wx^2 wz^2 / (wx^2+wz^2)^2] sin^4(w T / 4)
    # with wx = d_jk / 2, wz = (A_j - A_k) / 2 (verified to 1e-12 vs 4x4 matrix exponential above).
    A_vec = Aj_in * (v_b_z / MU_N)
    sub_p = rp <= 7.0e-10
    wx_p = 0.5 * d_jk[sub_p]
    wz_p = 0.5 * (A_vec[iu[sub_p]] - A_vec[ju[sub_p]])
    w_p = np.sqrt(wx_p**2 + wz_p**2)
    def cce2_echo(T):
        s4 = np.sin(0.25 * w_p * T)**4
        num = np.where(w_p > 1e-12, 4.0 * (wx_p**2) * (wz_p**2) / np.where(w_p > 1e-12, w_p**4, 1.0), 0.0)
        return float(np.prod(np.maximum(1.0 - num * s4, 1e-30)))
    T_chk = 1.0e-6
    C2_sub = (1.0 / 32.0) * float(np.sum((d_jk[sub_p]**2) * (A_vec[iu[sub_p]] - A_vec[ju[sub_p]])**2))
    assert np.isclose(-math.log(cce2_echo(T_chk)), (1.0 / 32.0) * C2_sub * T_chk**4, rtol=1e-3)
    tc_hi = 1e-4
    while cce2_echo(tc_hi) > math.exp(-1.0) and tc_hi < 0.05:
        tc_hi *= 1.5
    T2_cce2 = brentq(lambda t: cce2_echo(t) - math.exp(-1.0), 1e-6, tc_hi, rtol=1e-3)
    print(f"  B0 || {dlab}: sqrt(M2)/2pi={math.sqrt(M2)/(2*np.pi):5.0f} Hz, tau_flip={tau_f*1e6:5.1f} us, kappa={kappa:.3f} | "
          f"FID={T2_c[0]*1e3:.3f} ms, Echo(cum)={T2_c[1]*1e3:.3f} ms, Echo(CCE2)={T2_cce2*1e3:.3f} ms | "
          f"CPMG-4={T2_c[4]*1e3:.3f} ms, CPMG-16={T2_c[16]*1e3:.3f} ms, CPMG-64={T2_c[64]*1e3:.3f} ms")

# VUV M1 Rabi frequency & optical CPMG feasibility using exact Site 2 Line b branching fraction
br_line_b = s2_dft_rates["b (5/2->3/2)"][2] / 0.5  # 0.6546 (exact for eta = 0.59163; 2/3 at eta = 0)
A_branch_b = br_line_b / tau_c_use
I_for_1Hz = ((2.0 * np.pi)**2) * (2.0 * np.pi * H_PLANCK * C_LIGHT * N_CAF2_VUV**2) / (3.0 * LAM_VAC**3 * A_branch_b)
I_10uW_50um = 2.0 * 10e-6 / (np.pi * (50e-6)**2)
f_rabi_10uW = math.sqrt(I_10uW_50um / I_for_1Hz)
I_50kHz = I_for_1Hz * (50e3)**2
print(f"VUV M1 optical CPMG check (148.38 nm, n=1.585, tau=630 s, exact Line b BR={br_line_b:.4f}):")
print(f"  10 uW CW at w0=50 um (I={I_10uW_50um*1e-4:.3f} W/cm^2) => f_Rabi = {f_rabi_10uW:.1f} Hz (t_pi = {0.5/f_rabi_10uW*1e3:.1f} ms)")
print(f"  Optical CPMG threshold (t_pi=10 us < tau_flip, f_Rabi=50 kHz): I = {I_50kHz*1e-4:.2e} W/cm^2 (infeasible CW!)")
assert I_50kHz * 1e-4 > 2e6


# =============================================================================
# SECTION 4: TRANSVERSE-FIELD KRAMERS QUENCHING & EXACT 3D ZEFOZ ON SITE 2
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: TRANSVERSE-FIELD QUENCHING & EXACT 3D ZEFOZ SWEET SPOT (SITE 2)")
print("=" * 78)

Ixg, Iyg, Izg = spin_ops(I_G)
Ixe, Iye, Ize = spin_ops(I_E)
Hg_Q = (QV_G_150_HZ / (4.0 * I_G * (2.0 * I_G - 1.0))) * (3.0*Izg@Izg - I_G*(I_G+1)*np.eye(6) + ETA_S2_150*(Ixg@Ixg - Iyg@Iyg))
He_Q = (QV_E_150_HZ / (4.0 * I_E * (2.0 * I_E - 1.0))) * (3.0*Ize@Ize - I_E*(I_E+1)*np.eye(4) + ETA_S2_150*(Ixe@Ixe - Iye@Iye))

def diag_site2(Bvec, mu_g_val=MU_G, mu_e_val=MU_E):
    Bx, By, Bz = Bvec
    Hg = Hg_Q - (mu_g_val / (I_G * H_PLANCK)) * (Bx*Ixg + By*Iyg + Bz*Izg)
    He = He_Q - (mu_e_val / (I_E * H_PLANCK)) * (Bx*Ixe + By*Iye + Bz*Ize)
    eg, Ug = eigh(Hg)
    ee, Ue = eigh(He)
    return eg, Ug, ee, Ue

def transition_props(Bvec, ig, ie, mu_g_val=MU_G, mu_e_val=MU_E):
    """Exact frequency, gradient (Hz/T), 3x3 Hessian (Hz/T^2), M1 strength, and doublet splittings."""
    h = 2e-4
    eg0, Ug0, ee0, Ue0 = diag_site2(Bvec, mu_g_val, mu_e_val)
    nu0 = ee0[ie] - eg0[ig]
    s_xyz = [float(abs(Ue0[:, ie].conj() @ T @ Ug0[:, ig])**2) for T in (Tx, Ty, Tz)]
    pg = ig ^ 1; pe = ie ^ 1
    fZg = abs(eg0[ig] - eg0[pg])
    fZe = abs(ee0[ie] - ee0[pe])
    mu_op_g = [(mu_g_val / (I_G * H_PLANCK)) * op for op in (Ixg, Iyg, Izg)]
    mu_op_e = [(mu_e_val / (I_E * H_PLANCK)) * op for op in (Ixe, Iye, Ize)]
    grad = np.array([
        -float(np.real(Ue0[:, ie].conj() @ mu_op_e[a] @ Ue0[:, ie]))
        + float(np.real(Ug0[:, ig].conj() @ mu_op_g[a] @ Ug0[:, ig]))
        for a in range(3)
    ])
    B0 = np.array(Bvec, dtype=float)
    Hess = np.zeros((3, 3))
    for a in range(3):
        ea = np.zeros(3); ea[a] = h
        egp, _, eep, _ = diag_site2(B0 + ea, mu_g_val, mu_e_val)
        egm, _, eem, _ = diag_site2(B0 - ea, mu_g_val, mu_e_val)
        Hess[a, a] = ((eep[ie] - egp[ig]) - 2.0 * nu0 + (eem[ie] - egm[ig])) / (h**2)
        for b in range(a + 1, 3):
            eb = np.zeros(3); eb[b] = h
            egpp, _, epp, _ = diag_site2(B0 + ea + eb, mu_g_val, mu_e_val)
            egpm, _, epm, _ = diag_site2(B0 + ea - eb, mu_g_val, mu_e_val)
            egmp, _, emp, _ = diag_site2(B0 - ea + eb, mu_g_val, mu_e_val)
            egmm, _, emm, _ = diag_site2(B0 - ea - eb, mu_g_val, mu_e_val)
            Hess[a, b] = Hess[b, a] = ((epp[ie]-egpp[ig]) - (epm[ie]-egpm[ig]) - (emp[ie]-egmp[ig]) + (emm[ie]-egmm[ig])) / (4.0*h**2)
    return nu0, grad, Hess, sum(s_xyz), s_xyz, fZg, fZe

# Exact 3D vector high-field secular 19F dephasing in DFT-relaxed 2Fi- lattice:
# For arbitrary B0 direction b_hat and arbitrary 3D sensitivity vector v_eff = -h grad_B(nu),
# A_j = (mu0/4pi * gamma_F / r_j^3) * [3 (n_j.b_hat)(n_j.v_eff) - b_hat.v_eff] includes BOTH
# longitudinal and transverse secular dipolar fields identically!
pts_dft, d_dft = build_fluorite_f_lattice(14.0, "C2v_DFT_relaxed_2Fi")
pts_dft_in = pts_dft[d_dft <= 9.6e-10]
n_dft = pts_dft / d_dft[:, None]
dr_dft = pts_dft_in[:, None, :] - pts_dft_in[None, :, :]
rjk_dft = np.linalg.norm(dr_dft, axis=2)
iu_d, ju_d = np.triu_indices(len(pts_dft_in), k=1)
rp_d = rjk_dft[iu_d, ju_d]
drp_d = dr_dft[iu_d, ju_d]

def hf_sec_vec_fwhm(b_c, v_c):
    """Exact 3D secular 19F FWHM (Hz) & flip time (s) for field unit vector b_c and moment vector v_c (J/T) in crystal frame."""
    nb = n_dft @ b_c
    nv = n_dft @ v_c
    bv = float(b_c @ v_c)
    Aj = (MU_0_OVER_4PI * GAMMA_F / (d_dft**3)) * (3.0 * nb * nv - bv)
    M2 = 0.25 * float(np.sum(Aj**2))
    Aj_i = Aj[:len(pts_dft_in)]
    cjk = (drp_d @ b_c) / rp_d
    djk = pref_FF / (rp_d**3) * (1.0 - 3.0 * cjk**2)
    C2 = (1.0 / 32.0) * float(np.sum((djk**2) * (Aj_i[iu_d] - Aj_i[ju_d])**2))
    tau = math.sqrt(M2 / C2)
    return (ALPHA_GAU / np.pi) * M2 * tau, tau

def exact_3d_line_fwhm(Bv_efg, ig, ie, R_efg=R_CUB):
    """Exact 3D secular 19F FWHM for Site 2 transition (ig->ie) at Bv_efg, with EFG axes mapped to crystal via R_efg."""
    _, gr_efg, _, s_tot, _, fZg, fZe = transition_props(Bv_efg, ig, ie)
    v_efg = gr_efg * H_PLANCK
    b_efg = np.array(Bv_efg, float); b_efg /= np.linalg.norm(b_efg)
    fw, tau = hf_sec_vec_fwhm(R_efg @ b_efg, R_efg @ v_efg)
    return fw, float(np.linalg.norm(v_efg)) / MU_N, tau, s_tot, fZg, fZe

# Compare parallel K_hf coefficients across pristine O_h and DFT-2Fi-
K_hf_100 = (ALPHA_GAU / np.pi) * hf_m2_unit["[100]"] * hf_tau["[100]"]
K_hf_110 = (ALPHA_GAU / np.pi) * hf_m2_unit["[110]"] * hf_tau["[110]"]
K_hf_111 = (ALPHA_GAU / np.pi) * hf_m2_unit["[111]"] * hf_tau["[111]"]
K_hf_dft_010, tauf_dft_010 = hf_sec_vec_fwhm(np.array([0., 1., 0.]), np.array([0., 1., 0.]) * MU_N)
K_hf_dft_001, tauf_dft_001 = hf_sec_vec_fwhm(np.array([0., 0., 1.]), np.array([0., 0., 1.]) * MU_N)
K_hf_dft_110, tauf_dft_110 = hf_sec_vec_fwhm(np.array([1., 1., 0.])/np.sqrt(2), np.array([1., 1., 0.])/np.sqrt(2) * MU_N)
K_hf_dft_1m10, tauf_dft_1m10 = hf_sec_vec_fwhm(np.array([1., -1., 0.])/np.sqrt(2), np.array([1., -1., 0.])/np.sqrt(2) * MU_N)
print("High-field parallel 19F FWHM coefficient K_hf = FWHM_19F / (v_eff/mu_N)^2 [Hz / mu_N^2]:")
print(f"  Pristine O_h:  [100]={K_hf_100:.0f}, [110]={K_hf_110:.0f}, [111]={K_hf_111:.0f}")
print(f"  DFT-2Fi-:      [010]={K_hf_dft_010:.0f} ({K_hf_dft_010/K_hf_100:.1f}x vs pristine [100]!), "
      f"[001]={K_hf_dft_001:.0f}, [110]={K_hf_dft_110:.0f}, [1-10]={K_hf_dft_1m10:.0f}")
assert K_hf_dft_010 / K_hf_100 > 8.0

# 4.1 Transverse-field Kramers quenching on Site 2 Line b (B0 || y_EFG)
#     Reported for BOTH cubic-aligned EFG (y_EFG || [010], approx D211 theta=10.7 deg) and C2v EFG (y_EFG || [110]).
print("\nSite 2 Line b transverse-field quenching (B0 || y_EFG; exact 3D secular coupling + intra-doublet T1 check):")
v0_50_exact = None
for B_T in (0.05, 0.25, 0.50, 1.00):
    fw0_cub, v0, _, s0, fZg0, fZe0 = exact_3d_line_fwhm([0.0, B_T, 0.0], 4, 2, R_CUB)
    fw0_c2v, _,  _, _,  _,    _    = exact_3d_line_fwhm([0.0, B_T, 0.0], 4, 2, R_C2V)
    fw1_cub, v1, _, s1, _,    _    = exact_3d_line_fwhm([0.0, B_T, 0.0], 4, 3, R_CUB)
    fw1_c2v, _,  _, _,  _,    _    = exact_3d_line_fwhm([0.0, B_T, 0.0], 4, 3, R_C2V)
    f_exp = math.exp(-0.5 * (2.0 * np.pi * fZg0 * 15e-6)**2)
    print(f"  B0={B_T:4.2f} T: fZg={fZg0*1e-3:5.1f} kHz, fZe={fZe0*1e-3:6.1f} kHz (T1 supp={f_exp:.1e}) | "
          f"br0 (s={s0:.4f}): |v|={v0:.4f} mu_N, FWHM={fw0_cub:5.2f} Hz [cub] / {fw0_c2v:5.2f} Hz [C2v] | "
          f"br1 (s={s1:.4f}): |v|={v1:.4f}, FWHM={fw1_cub:5.2f}/{fw1_c2v:5.2f} Hz")
    if abs(B_T - 0.50) < 1e-6:
        v0_50_exact = v0
        assert v0 < 0.06 and s0 > 0.075 and fw0_cub < 6.5 and fw0_c2v < 11.0

# Exact 3D vector comparison of high-field lines & tilts (using full v_eff . delta_B^sec(b_hat)!)
fw_bz,   v_bz, _, s_bz, _, _       = exact_3d_line_fwhm([0.0, 0.0, 0.25], 4, 3, R_CUB)
th_c = math.radians(10.7)
B_cant = [0.0, 0.50 * math.cos(th_c), 0.50 * math.sin(th_c)]
fw_bc_c, v_bc, _, s_bc, _, _       = exact_3d_line_fwhm(B_cant, 4, 2, R_CUB)
fw_bc_2, _,    _, _,    _, _       = exact_3d_line_fwhm(B_cant, 4, 2, R_C2V)
fw_cy_c, v_cy, _, s_cy, fZg_c, _   = exact_3d_line_fwhm([0.0, 0.25, 0.0], 0, 0, R_CUB)
fw_cy_2, _,    _, _,    _,     _   = exact_3d_line_fwhm([0.0, 0.25, 0.0], 0, 0, R_C2V)
fw_ax_c, v_ax, _, s_ax, fZg_a, _   = exact_3d_line_fwhm([0.25, 0.0, 0.0], 2, 0, R_CUB)
fw_ax_2, _,    _, _,    _,     _   = exact_3d_line_fwhm([0.25, 0.0, 0.0], 2, 0, R_C2V)
th_15 = math.radians(15.0)
fw_c15_c, v_c15, _, _, _, _        = exact_3d_line_fwhm([0.0, 0.25*math.cos(th_15), 0.25*math.sin(th_15)], 0, 0, R_CUB)
fw_c15_2, _,     _, _, _, _        = exact_3d_line_fwhm([0.0, 0.25*math.cos(th_15), 0.25*math.sin(th_15)], 0, 0, R_C2V)

fw0_b50_cub = exact_3d_line_fwhm([0.0, 0.50, 0.0], 4, 2, R_CUB)[0]
fw0_b50_c2v = exact_3d_line_fwhm([0.0, 0.50, 0.0], 4, 2, R_C2V)[0]
tilt_2x_cub = brentq(lambda d: exact_3d_line_fwhm([0.0, 0.50*math.cos(math.radians(d)), 0.50*math.sin(math.radians(d))], 4, 2, R_CUB)[0] - 2.0*fw0_b50_cub, 0.0, 2.0)
tilt_2x_c2v = brentq(lambda d: exact_3d_line_fwhm([0.0, 0.50*math.cos(math.radians(d)), 0.50*math.sin(math.radians(d))], 4, 2, R_C2V)[0] - 2.0*fw0_b50_c2v, 0.0, 2.0)

print("Exact 3D-vector comparison of high-field lines at B0=0.25-0.50 T (DFT-2Fi- [cub EFG] / [C2v EFG]):")
print(f"  Line b bright (B0||z, 0.25T, s={s_bz:.4f}): |v|={v_bz:.4f} mu_N => FWHM_19F = {fw_bz:6.1f} Hz (z=[001])")
print(f"  Line b br0 (D211 10.7 deg tilt, 0.5T, s={s_bc:.4f}): |v|={v_bc:.4f} mu_N => FWHM_19F = {fw_bc_c:5.1f} Hz [cub] / {fw_bc_2:5.1f} Hz [C2v]")
print(f"  Line c (1/2->1/2, B0||y, 0.25T, s={s_cy:.4f}): |v|={v_cy:.4f} mu_N => FWHM_19F = {fw_cy_c:5.2f} Hz [cub] / {fw_cy_2:5.2f} Hz [C2v] (fZg={fZg_c*1e-3:.0f} kHz)")
print(f"  Line a (3/2->1/2, B0||x, 0.25T, s={s_ax:.4f}): |v|={v_ax:.4f} mu_N => FWHM_19F = {fw_ax_c:5.2f} Hz [cub] / {fw_ax_2:5.2f} Hz [C2v] (fZg={fZg_a*1e-3:.0f} kHz)")
print(f"  Line b 2x-FWHM tilt tolerance around y_EFG (exact 3D, B0=0.5T): delta_theta <= {tilt_2x_cub:.2f} deg [cub] / {tilt_2x_c2v:.2f} deg [C2v]")
print(f"  Line c wide angular tolerance (15 deg tilt, 0.25T): |v|={v_c15:.4f} mu_N => FWHM_19F = {fw_c15_c:.2f} Hz [cub] / {fw_c15_2:.2f} Hz [C2v]")
assert v_cy < 0.020 and v_ax < 0.045 and v_bz > 0.70

# 4.2 Exact 3D ZEFOZ clock point on Site 2 Line e (ig=0, ie=2, B0 || x_EFG)
def find_zefoz(mu_g_val, mu_e_val):
    return brentq(lambda Bx: transition_props([Bx, 0.0, 0.0], 0, 2, mu_g_val, mu_e_val)[1][0], 0.01, 1.5, xtol=1e-8)

B_zefoz = find_zefoz(MU_G, MU_E)
_, gr_z, Hess_z, s_z, s_z_xyz, fZg_z, fZe_z = transition_props([B_zefoz, 0.0, 0.0], 0, 2)
B_z_corners = [find_zefoz((MU_G_N + sg*SIG_MU_G_N)*MU_N, (MU_E_N + se*SIG_MU_E_N)*MU_N)
               for sg in (-1, 1) for se in (-1, 1)]

# Unit test of exact spin-1/2 quadratic operator M2_quad and C2_quad formulas against 4-spin dense matrix commutators!
_rng4 = np.random.default_rng(7)
_dim4 = 16; _idx4 = np.arange(_dim4)
def _S4(j, a):
    b = 1 << j; M = np.zeros((_dim4, _dim4), complex)
    if a == 2: M[_idx4, _idx4] = np.where((_idx4 & b) == 0, 0.5, -0.5)
    elif a == 0: M[_idx4, _idx4 ^ b] = 0.5
    else: M[_idx4, _idx4 ^ b] = np.where((_idx4 & b) == 0, -0.5j, 0.5j)
    return M
_Sz4 = [_S4(j, 2) for j in range(4)]
_Sp4 = [_S4(j, 0) + 1j*_S4(j, 1) for j in range(4)]
_Sm4 = [_S4(j, 0) - 1j*_S4(j, 1) for j in range(4)]
_c4 = _rng4.normal(size=(4, 3)); _wK4 = np.array([1.2, 27.7, -32.4])
_dW4 = sum(0.5 * _wK4[a] * (sum(_c4[j, a] * _Sz4[j] for j in range(4)) @ sum(_c4[j, a] * _Sz4[j] for j in range(4))) for a in range(3))
_dW4 -= (np.trace(_dW4) / _dim4) * np.eye(_dim4)
_M2q_dense = float(np.real(np.trace(_dW4 @ _dW4))) / _dim4
_R4 = 0.25 * (_c4.T @ _c4); _Qjj4 = np.sum(_wK4[None, :] * (_c4**2), axis=1)
_M2q_form = 0.5 * float(np.sum(np.outer(_wK4, _wK4) * (_R4**2))) - (1.0 / 32.0) * float(np.sum(_Qjj4**2))
_dm4 = _rng4.normal(size=(4, 4)); _dm4 = 0.5 * (_dm4 + _dm4.T); np.fill_diagonal(_dm4, 0.0)
_Hff4 = sum(_dm4[j, k] * (_Sz4[j] @ _Sz4[k] - 0.25 * (_Sp4[j] @ _Sm4[k] + _Sm4[j] @ _Sp4[k])) for j in range(4) for k in range(j + 1, 4))
_cm4 = 1j * (_Hff4 @ _dW4 - _dW4 @ _Hff4)
_C2q_dense = float(np.real(np.trace(_cm4 @ _cm4))) / _dim4
_Qm4 = (_c4 * _wK4[None, :]) @ _c4.T
_iu4, _ju4 = np.triu_indices(4, k=1)
_dQ4 = _Qm4[_iu4, :] - _Qm4[_ju4, :]; _dQ4[np.arange(len(_iu4)), _iu4] = 0.0; _dQ4[np.arange(len(_iu4)), _ju4] = 0.0
_C2q_form = (1.0 / 128.0) * float(np.sum((_dm4[_iu4, _ju4]**2) * np.sum(_dQ4**2, axis=1)))
assert np.isclose(_M2q_dense, _M2q_form, rtol=1e-13)
assert np.isclose(_C2q_dense, _C2q_form, rtol=1e-13)

def zefoz_quad_exact(R_efg, Hess):
    """Exact spin-1/2 quadratic 19F M2_quad, C2_quad, tau_quad, and FWHM for B0 || e_x = R_efg[:, 0]."""
    e_x, e_y, e_z = R_efg[:, 0], R_efg[:, 1], R_efg[:, 2]
    nx, ny, nz = n_dft @ e_x, n_dft @ e_y, n_dft @ e_z
    c = np.stack([
        (pref_B / d_dft**3) * (3.0*nx*nx - 1.0),
        (pref_B / d_dft**3) * (3.0*ny*nx),
        (pref_B / d_dft**3) * (3.0*nz*nx),
    ], axis=1)
    R = 0.25 * (c.T @ c)
    wK = 2.0 * np.pi * np.diag(Hess)
    Q_jj = np.sum(wK[None, :] * (c**2), axis=1)
    M2_q = 0.5 * float(np.sum(np.outer(wK, wK) * (R**2))) - (1.0 / 32.0) * float(np.sum(Q_jj**2))
    c_in = c[:len(pts_dft_in)]
    cjk = (drp_d @ e_x) / rp_d
    djk = pref_FF / (rp_d**3) * (1.0 - 3.0 * cjk**2)
    Q_mat = (c_in * wK[None, :]) @ c_in.T
    diffQ = Q_mat[iu_d, :] - Q_mat[ju_d, :]
    pidx = np.arange(len(iu_d))
    diffQ[pidx, iu_d] = 0.0
    diffQ[pidx, ju_d] = 0.0
    C2_q = (1.0 / 128.0) * float(np.sum((djk**2) * np.sum(diffQ**2, axis=1)))
    tau_q = math.sqrt(M2_q / C2_q)
    fwhm_q = (ALPHA_GAU / np.pi) * M2_q * tau_q
    return fwhm_q, tau_q, np.sqrt(np.diag(R)) * 1e4  # FWHM (Hz), tau_q (s), B_sec_rms (G)

fwhm_zefoz_cub, tau_q_cub, Bsec_cub = zefoz_quad_exact(R_CUB, Hess_z)
fwhm_zefoz_c2v, tau_q_c2v, Bsec_c2v = zefoz_quad_exact(R_C2V, Hess_z)
# Conservative full-3D isotropic upper bound (using full zero-field B2_dft_c2v, tau = 30 us / sqrt(2))
M2_quad_hi = 0.5 * float(np.sum((2.0*np.pi*np.diag(Hess_z))**2 * (B2_dft_c2v**2)))
fwhm_zefoz_hi = (ALPHA_GAU / np.pi) * M2_quad_hi * (30e-6 / math.sqrt(2.0))
# Exact 3D angular alignment tolerance around x_EFG for FWHM_19F < 1 Hz (worst axis: x->z)
dth_z_cub = brentq(lambda d: exact_3d_line_fwhm([B_zefoz*math.cos(math.radians(d)), 0.0, B_zefoz*math.sin(math.radians(d))], 0, 2, R_CUB)[0] - 1.0, 0.0, 3.0)
dth_z_c2v = brentq(lambda d: exact_3d_line_fwhm([B_zefoz*math.cos(math.radians(d)), 0.0, B_zefoz*math.sin(math.radians(d))], 0, 2, R_C2V)[0] - 1.0, 0.0, 3.0)
f_F_zefoz = GAMMA_F * B_zefoz / (2.0 * np.pi)
ac_zeeman_supp = (max(fZg_z, fZe_z) / f_F_zefoz)**2

# Check also high-field Line b candidate ZEFOZ (4->2, B0 || z_EFG)
B_zefoz_b = brentq(lambda Bz: transition_props([0.0, 0.0, Bz], 4, 2)[1][2], 1.0, 8.0, xtol=1e-7)
_, gr_zb, Hess_zb, s_zb, _, _, _ = transition_props([0.0, 0.0, B_zefoz_b], 4, 2)

print("\nEXACT 3D ZEFOZ CLOCK POINT — Site 2 Line e (ig=0 -> ie=2, B0 || x_EFG):")
print(f"  B0* = {B_zefoz:.4f} T  (1-sigma nuclear-moment range: [{min(B_z_corners):.3f}, {max(B_z_corners):.3f}] T)")
print(f"  |grad nu_e(B0*)| = {np.linalg.norm(gr_z):.2e} Hz/T  (exact 3D zero!)")
print(f"  Diagonal Hessian (kHz/T^2): K_xx={Hess_z[0,0]*1e-3:+.2f}, K_yy={Hess_z[1,1]*1e-3:+.1f}, K_zz={Hess_z[2,2]*1e-3:+.1f}")
print(f"  M1 strength s = {s_z:.5f} (100% x-pol), fZg = {fZg_z*1e-3:.1f} kHz, fZe = {fZe_z*1e-3:.1f} kHz, f_F = {f_F_zefoz*1e-6:.2f} MHz")
print(f"  Adiabaticity hierarchy: 1/(2pi tau_q) ~ {1/(2*np.pi*tau_q_cub)*1e-3:.1f} kHz << fZ ~ 460 kHz << f_F = {f_F_zefoz*1e-6:.2f} MHz (non-sec AC-Zeeman <= {ac_zeeman_supp:.1e})")
print(f"  Exact spin-1/2 quadratic 19F FWHM (4-spin trace verified to <1e-13):")
print(f"    Cubic EFG: Bsec={np.round(Bsec_cub,2)} G, tau_q={tau_q_cub*1e6:.2f} us => FWHM = {fwhm_zefoz_cub*1e3:.2f} mHz (T2_19F = {1.0/(np.pi*fwhm_zefoz_cub):.1f} s)")
print(f"    C2v   EFG: Bsec={np.round(Bsec_c2v,2)} G, tau_q={tau_q_c2v*1e6:.2f} us => FWHM = {fwhm_zefoz_c2v*1e3:.2f} mHz (T2_19F = {1.0/(np.pi*fwhm_zefoz_c2v):.1f} s)")
print(f"    Conservative isotropic upper bound: FWHM = {fwhm_zefoz_hi*1e3:.2f} mHz (T2_19F = {1.0/(np.pi*fwhm_zefoz_hi):.1f} s)")
print(f"  Exact 3D angular alignment for FWHM_19F < 1 Hz: delta_theta <= {dth_z_cub:.2f} deg [cub] / {dth_z_c2v:.2f} deg [C2v]")
print(f"  High-field scan note: weak Line b (4->2, B0||z) ZEFOZ at B0*={B_zefoz_b:.2f} T (s={s_zb:.2e}, sensitive to mu_e/mu_g)")
assert np.linalg.norm(gr_z) < 1e-2
assert 0.35 < B_zefoz < 0.45
assert fwhm_zefoz_hi < 0.025


# =============================================================================
# SECTION 5: 229Th-229Th INTRA-DIMER & INTER-DOPANT DIPOLAR BROADENING
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5: 229Th-229Th INTRA-DIMER & INTER-DOPANT MAGNETIC DIPOLAR BROADENING")
print("=" * 78)

mg_all = [(MU_G / I_G) * d[2] for d in dbl_g_s2]  # [1/2, 3/2, 5/2]
mp2_axes = np.mean([mv**2 for mv in mg_all], axis=0)
mb_abs_axes = np.mean([np.abs(mv) for mv in mg_all], axis=0)
v_b_y50 = v0_50_exact * MU_N

print("Intra-dimer 229Th-229Th orientation-averaged rms dipolar splitting (Wang & Zhao 2612.12630 distances; max aligned <= sqrt(5)x):")
for sname, d_A in [("Site 2 (D_211, 6.37 A)", 6.37), ("Site 4 (D_200, 5.10 A)", 5.10), ("Site 3 (D_01, 4.00 A)", 4.00)]:
    dm = d_A * 1e-10
    Bz_rms = (MU_0_OVER_4PI / dm**3) * math.sqrt(0.8 * mp2_axes[2] + 0.6 * (mp2_axes[0] + mp2_axes[1]))
    By_sec_rms = (MU_0_OVER_4PI / dm**3) * math.sqrt(0.8 * mp2_axes[1])
    df_z = (v_b_z * Bz_rms) / H_PLANCK
    df_y = (v_b_y50 * By_sec_rms) / H_PLANCK
    print(f"  {sname:24s}: B0=0/B0||z Line b = {df_z:6.3f} Hz | B0||y (0.5T) Line b = {df_y:6.4f} Hz | Line e ZEFOZ = 0 Hz (1st order)")
assert ((v_b_z * (MU_0_OVER_4PI / (6.37e-10)**3) * math.sqrt(0.8*mp2_axes[2]+0.6*(mp2_axes[0]+mp2_axes[1]))) / H_PLANCK) < 3.5

# Statistical inter-dopant Anderson-Weiss Lorentzian FWHM (upper bound on homogeneous Th-Th dephasing)
pref_aw = (8.0 * np.pi / (9.0 * math.sqrt(3.0))) * MU_0_OVER_4PI / HBAR
print("Statistical inter-dopant 229Th-229Th dipolar FWHM (upper bound on homogeneous Th-Th broadening):")
for n_cm3 in (1e17, 1e18, 4e18):
    nm3 = n_cm3 * 1e6
    f_bz = pref_aw * nm3 * v_b_z * mb_abs_axes[2]
    f_by = pref_aw * nm3 * v_b_y50 * mb_abs_axes[1]
    print(f"  n_Th = {n_cm3:.0e} cm^-3: Line b (B0||z) = {f_bz*1e3:5.2f} mHz | Line b (B0||y) = {f_by*1e3:5.3f} mHz")


# =============================================================================
# SECTION 6: PHONON HOMOGENEOUS BROADENING BUDGET & SITE-1 HOPPING FREEZE-OUT
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: PHONON HOMOGENEOUS BROADENING (SOD, RAMAN, T_1Q) & SITE-1 HOPPING")
print("=" * 78)

def debye_Jn(u, n):
    if u < 1e-6: return u**(n - 1) / (n - 1)
    val, _ = quad(lambda x: (x**n)/(4.0*math.sinh(0.5*x)**2) if x > 1e-5 else x**(n-2)*(1-x**2/12.0), 0.0, min(u, 250.0), limit=200)
    return val

assert np.isclose(debye_Jn(200.0, 6), 16.0 * np.pi**6 / 21.0, rtol=1e-7)
assert np.isclose(debye_Jn(200.0, 4), 4.0 * np.pi**4 / 15.0, rtol=1e-7)

# 6.1 Brout-Visscher / Dawber-Elliott heavy-Th mass-defect LDOS (M_Th/M_Ca = 5.715, zero free parameters)
LAM_CA = M_TH / M_CA - 1.0
Y_RES = 1.0 / math.sqrt(3.0 * LAM_CA)
def g_deb(y): return 3.0 * y**2
def g_th(y):
    if y <= 0.0 or y >= 1.0: return 0.0
    g0 = 3.0 * y**2
    reG = -3.0 * (1.0 - 0.5 * y * math.log((1.0 + y) / (1.0 - y)))
    return (1.0 + LAM_CA) * g0 / ((1.0 + LAM_CA * y**2 * reG)**2 + (0.5 * np.pi * LAM_CA * y * g0)**2)

norm_gth, _ = quad(g_th, 1e-6, 1.0 - 1e-9, limit=400, points=[Y_RES])
assert abs(norm_gth - 1.0) < 1e-5

def sod_fwhm(T, g_func, pk=None):
    u = THETA_D_CAF2 / T
    I_w, _ = quad(lambda y: (y**2)*(g_func(y)**2) / (4.0*math.sinh(0.5*y*u)**2) if y*u < 250.0 else 0.0,
                  1e-7, 1.0 - 1e-9, limit=400, points=[pk] if pk else None)
    return 3.0 * ((HBAR * OMEGA_0 / (2.0 * M_TH * C_LIGHT**2))**2) * OMEGA_D_CAF2 * I_w

assert np.isclose(sod_fwhm(20000.0, g_deb), (27.0/20.0)*(OMEGA_0*KB*20000.0/(M_TH*C_LIGHT**2))**2 / OMEGA_D_CAF2, rtol=1e-3)

kaz_sod_slope = math.sqrt(6.0) * KB * NU_0 / (2.0 * M_TH * C_LIGHT**2)
print(f"6.1 Second-Order Doppler (SOD) motional narrowing (Brout-Visscher LDOS sum rule = {norm_gth:.8f}, T_res = {Y_RES*THETA_D_CAF2:.0f} K):")
for T in (4.0, 20.0, 40.0, 77.0, 195.0, 293.0):
    f_deb = sod_fwhm(T, g_deb)
    f_th = sod_fwhm(T, g_th, Y_RES)
    print(f"  T={T:5.1f} K: Kazakov static={kaz_sod_slope*T:6.2f} Hz | Debye={f_deb:.2e} Hz | Th/Ca defect={f_th:.2e} Hz (narrowing {kaz_sod_slope*T/f_th:.2e}x)")
assert sod_fwhm(293.0, g_th, Y_RES) < 1.5e-7

# 6.2 Measured Site 2 thermal slopes from Higgins et al. (2409.11590 Table 1) & Ooi et al. (2507.01180)
#     used directly in McCumber-Sturge two-phonon Raman pure-dephasing bounds!
def site2_line_freqs_kHz(QVg, QVe, eta, iso_kHz):
    Hg = (QVg*CONV_EB_VA2_TO_HZ/(4*I_G*(2*I_G-1)))*(3*Izg@Izg - I_G*(I_G+1)*np.eye(6) + eta*(Ixg@Ixg - Iyg@Iyg))
    He = (QVe*CONV_EB_VA2_TO_HZ/(4*I_E*(2*I_E-1)))*(3*Ize@Ize - I_E*(I_E+1)*np.eye(4) + eta*(Ixe@Ixe - Iye@Iye))
    eg = eigh(Hg)[0][::2] * 1e-3
    ee = eigh(He)[0][::2] * 1e-3
    return {"a": ee[0]-eg[1]+iso_kHz, "b": ee[1]-eg[2]+iso_kHz, "c": ee[0]-eg[0]+iso_kHz,
            "d": ee[1]-eg[1]+iso_kHz, "e": ee[1]-eg[0]+iso_kHz}

f_150 = site2_line_freqs_kHz(339.258, 193.387, 0.59163, 0.0)
f_229 = site2_line_freqs_kHz(337.320, 192.282, 0.58067, -409.0)
f_293 = site2_line_freqs_kHz(335.331, 191.148, 0.57184, -776.0)
S_c_260 = abs((f_293["c"] - f_229["c"]) / 64.0) * 1e3  # 17.32 kHz/K (2507.01180 quadratic fit gives 17.48 kHz/K at 260 K)
S_e_260 = abs((f_293["e"] - f_229["e"]) / 64.0) * 1e3  # 45.72 kHz/K at 229-293 K (-42.31 kHz/K mean 150-293 K)
S_b_ch  = 15.0e3  # conservative uncancelled monopole+quadrupole channel bound for Line b (|S_mono|+|S_quad| ~ 12 kHz/K)

# Benchmark 3: McCumber & Sturge (1963) ruby R1 line (alpha=-400 cm^-1, f_D=530 cm^-1, N_ch=3 -> 632 cm^-1 vs exp 544 cm^-1)
ruby_pred = (2.0 * np.pi * 400.0**2) / (3.0 * 530.0)
assert abs(ruby_pred - 544.0) / 544.0 < 0.20

f_D_caf2 = OMEGA_D_CAF2 / (2.0 * np.pi)
F4_260 = (260.0 / THETA_D_CAF2)**3 * debye_Jn(THETA_D_CAF2 / 260.0, 4)
def raman_pure_bound(T, S_T_hzK, heavy_enh=1.0):
    F6 = (T / THETA_D_CAF2)**7 * debye_Jn(THETA_D_CAF2 / T, 6)
    return heavy_enh * (2.0 * np.pi * S_T_hzK**2 * THETA_D_CAF2**2 / f_D_caf2) * F6 / (F4_260**2)

# 6.3 Van Kranendonk quadrupole spin-lattice relaxation T_1Q(T) benchmarked against NaCl, CsBr, CsI (Wikner et al. 1960)
def vD_of(th, nat): return (KB*th/HBAR) / ((6.0*np.pi**2*nat)**(1.0/3.0))
def W_vk(Q_eb, V_VA2, I, rho, vD, th, T, E_eff=200.0):
    eQV = (Q_eb * E_CHARGE * 1e-28) * (V_VA2 * 1e20)
    F_s = (2.0*I + 3.0) / (I**2 * (2.0*I - 1.0))
    return (E_eff / (16.0*np.pi**3)) * (2.0/5.0) * F_s * (eQV**2 / (rho**2 * vD**10)) * ((KB*T/HBAR)**7) * debye_Jn(th/T, 6)

a_nacl = 5.64e-10; V_na = 2*E_CHARGE*5.5/(4*np.pi*EPS0*(a_nacl/2)**3)*1e-20
a_csbr = 4.296e-10; V_br = 2*E_CHARGE*100.0/(4*np.pi*EPS0*(math.sqrt(3)*a_csbr/2)**3)*1e-20
a_csi = 4.567e-10; V_i = 2*E_CHARGE*140.0/(4*np.pi*EPS0*(math.sqrt(3)*a_csi/2)**3)*1e-20
w_nacl = W_vk(0.104, V_na, 1.5, 2165, vD_of(321.0, 8/a_nacl**3), 321.0, 295.0, 200.0)
w_csbr = W_vk(0.31,  V_br, 1.5, 4440, vD_of(149.0, 2/a_csbr**3), 149.0, 295.0, 200.0)
w_csi  = W_vk(0.71,  V_i,  2.5, 4510, vD_of(128.0, 2/a_csi**3),  128.0, 295.0, 200.0)
print(f"\nBenchmark 3 & 4 — McCumber-Sturge ruby R1 = {ruby_pred:.0f} cm^-1 (exp 544); Van Kranendonk (E_eff=200):")
print(f"  23Na:NaCl {w_nacl:.3f} s^-1 (exp 0.083) | 79Br:CsBr {w_csbr:.1f} s^-1 (exp 12.3) | 127I:CsI {w_csi:.1f} s^-1 (exp 100)")
assert 0.3 < w_nacl / 0.083 < 3.0 and 0.3 < w_csbr / 12.3 < 3.0 and 0.3 < w_csi / 100.0 < 3.0

# 229Th:CaF2 T_1Q optical FWHM = (1/T_1Q^g + 1/T_1Q^e) / (2*pi) with excited/ground spin-Q ratio = 1.350
ratio_eg_Q = (((2*I_E+3)/(I_E**2*(2*I_E-1))) * Q_E_EB**2) / (((2*I_G+3)/(I_G**2*(2*I_G-1))) * Q_G_EB**2)
print(f"\n6.2-6.3 Complete Phonon Broadening Budget vs T (V_lig=55 V/A^2=V_zz/2; S_c(260K)={S_c_260*1e-3:.1f}, S_e(260K)={S_e_260*1e-3:.1f} kHz/K):")
print(f"  {'T(K)':>5s} | {'eta_d':>6s} | {'Ram b<=':>9s} | {'Ram e<=':>9s} | {'T1Q FWHM [lo,hi] (Hz)':>26s} | {'|dnu_e/dT|':>10s}")
t1q_cal_map = {}
for T in (4.0, 20.0, 40.0, 77.0, 150.0, 195.0, 293.0):
    boost_sod = sod_fwhm(T, g_th, Y_RES) / sod_fwhm(T, g_deb)
    eta_disp = max(1.0, boost_sod / ((1.0 + LAM_CA)**2))
    ram_b = raman_pure_bound(T, S_b_ch, eta_disp)
    ram_e = raman_pure_bound(T, S_e_260, eta_disp)
    w1g_lo  = W_vk(Q_G_EB, 55.0, I_G, RHO_CAF2, V_D_CAF2, THETA_D_CAF2, T, 75.0) * eta_disp
    w1g_mid = W_vk(Q_G_EB, 55.0, I_G, RHO_CAF2, V_D_CAF2, THETA_D_CAF2, T, 200.0) * eta_disp
    w1g_hi  = W_vk(Q_G_EB, 55.0, I_G, RHO_CAF2, V_D_CAF2, THETA_D_CAF2, T, 480.0) * eta_disp
    fw_lo  = (1.0 + ratio_eg_Q) * w1g_lo  / (2.0 * np.pi)
    fw_mid = (1.0 + ratio_eg_Q) * w1g_mid / (2.0 * np.pi)
    fw_hi  = (1.0 + ratio_eg_Q) * w1g_hi  / (2.0 * np.pi)
    t1q_cal_map[T] = (fw_lo, fw_mid, fw_hi)
    slope_e = S_e_260 * ((T / THETA_D_CAF2)**3 * debye_Jn(THETA_D_CAF2 / T, 4)) / F4_260
    print(f"  {T:5.1f} | {eta_disp:5.2f}x | {ram_b:9.2e} | {ram_e:9.2e} | {fw_mid:8.2e} [{fw_lo:.1e},{fw_hi:.1e}] | {slope_e:10.2e}")

# 6.4 Site 1 (O-center) hopping freeze-out (Pimon et al. 2612.15403 Table 1 & Eq. slow)
EA_O = 0.1319
NU_STAR_O = 2.6e12
def fwhm_o_slow(T, c_l=2.593, Ea=EA_O, ns=NU_STAR_O):
    return c_l * ns * math.exp(-Ea * E_CHARGE / (KB * T)) / np.pi
fwhm_s1_19f = 2.0 * s1_f90_rates["b (5/2->3/2)"][1]
T_cross_19F = brentq(lambda T: fwhm_o_slow(T) - fwhm_s1_19f, 20.0, 130.0)
T_cross_1Hz = brentq(lambda T: fwhm_o_slow(T) - 1.0, 20.0, 130.0)
T_cross_rad = brentq(lambda T: fwhm_o_slow(T) - FWHM_RAD, 15.0, 130.0)
print(f"\n6.4 Site 1 (O-center) hopping freeze-out (Pimon et al. 2612.15403, Line b):")
print(f"  Below frozen 19F floor ({fwhm_s1_19f:.0f} Hz): T < {T_cross_19F:.1f} K | "
      f"< 1 Hz: T < {T_cross_1Hz:.1f} K | < {FWHM_RAD*1e3:.4f} mHz rad limit: T < {T_cross_rad:.1f} K")
assert 68.0 < T_cross_19F < 74.0 and 51.0 < T_cross_1Hz < 57.0


# =============================================================================
# SECTION 7: FUNDAMENTAL COHERENCE & CLOCK-STABILITY LIMITS (ALLAN DEVIATION)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 7: FUNDAMENTAL COHERENCE & CLOCK-STABILITY LIMITS (N_eff = 10^12)")
print("=" * 78)

N_EFF = 1.0e12
fwhm_s2b_zf = 2.0 * s2_dft_rates["b (5/2->3/2)"][1]

regimes = [
    ("1. Current EFG-inhom (C10/TS1 Line b)",               28.6e3),
    ("2. Zero-field 19F hom (Site 2 Line b, 2Fi-)",         fwhm_s2b_zf + FWHM_RAD),
    ("3. Transv B0||y (Line b, 195K, 19F+T1Q mid+rad)",     fw0_b50_cub + t1q_cal_map[195.0][1] + FWHM_RAD),
    ("4. Transv B0||y (Line b, <=20K, 19F+T1Q+rad)",        fw0_b50_cub + t1q_cal_map[20.0][1] + FWHM_RAD),
    ("5. Transv B0||y (Line c, <=20K, 19F+T1Q+rad)",        fw_cy_c + t1q_cal_map[20.0][1] + FWHM_RAD),
    ("6. ZEFOZ B0||x 0.40T (Line e, 20K, 19F+T1Q+rad)",     fwhm_zefoz_cub + t1q_cal_map[20.0][1] + FWHM_RAD),
    ("7. ZEFOZ B0||x 0.40T (Line e, 4K, 2nd-ord 19F+rad)",  fwhm_zefoz_cub + FWHM_RAD),
    ("8. Radiative T1 limit (2*tau_rad = 1260 s)",          FWHM_RAD),
]
print(f"  {'Operating regime':50s} | {'FWHM (Hz)':>10s} | {'T_2 (ms)':>10s} | {'QPN Ramsey(1s)':>14s} | {'QPN+10s LIQ':>12s}")
for rname, fw in regimes:
    T2 = 1.0 / (np.pi * fw)
    sig_ram = math.sqrt(2.0 * math.e) / (OMEGA_0 * math.sqrt(N_EFF * T2))
    sig_liq = sig_ram * math.sqrt(1.0 + 10.0 / (0.5 * T2))
    print(f"  {rname:50s} | {fw:10.4g} | {T2*1e3:10.4g} | {sig_ram:14.2e} | {sig_liq:12.2e}")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - T_START:.2f} s")
print("=" * 78)
