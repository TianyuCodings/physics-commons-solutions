#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000334 (Issue #11544, Revision Round 2):
"Decay channels and homogeneous linewidth of thorium-229 in clock crystals"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Reproduces every quantitative result, algebraic identity, experimental benchmark,
statistical/systematic bound, structural-proxy comparison, and small-cluster ED
benchmark reported in SOLUTION.md and CHANGES.md, asserting all key checks.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import math
import time
import numpy as np
from scipy.linalg import eigh, expm
from scipy.integrate import quad
from scipy.optimize import brentq, minimize
from scipy.special import erf
import scipy.sparse as sp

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
# citing Porsev et al. 2021, Yamaguchi et al. 2024 for mu_e, Zhang et al. 2406.18719, Higgins et al. 2409.11590;
# trapped-ion vacuum half-life T1/2^vac = 1400 +600/-300 s from Yamaguchi et al. 2024 as cited in Hiraki et al. 2405.09577)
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

# Site 2 spectroscopic constants (Zhang et al. 2406.18719; Higgins et al. 2409.11590 Table 1; Ooi et al. 2507.01180)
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
PREF_B = MU_0_OVER_4PI * HBAR * GAMMA_F
PREF_FF = MU_0_OVER_4PI * HBAR * GAMMA_F**2
THETA_D_CAF2 = 510.0                 # K (CaF2 Debye temperature)
OMEGA_D_CAF2 = KB * THETA_D_CAF2 / HBAR
RHO_CAF2 = 3180.0                    # kg / m^3
N_ATOM_CAF2 = 12.0 / (A_CAF2**3)
V_D_CAF2 = OMEGA_D_CAF2 / ((6.0 * np.pi**2 * N_ATOM_CAF2)**(1.0 / 3.0))
N_CAF2_VUV = 1.585                   # CaF2 refractive index at 148.38 nm (brackets 1.588 [2405.09577] & 1.582 [2607.21245])

# Bath shape factors alpha = int_0^inf g(u) du with g''(0) = -1:
_a_abr, _b_abr = math.sqrt(3.0 * 0.72), math.sqrt(0.28)
ALPHA_ABR, _ = quad(lambda u: (math.sin(_a_abr*u)/(_a_abr*u) if u > 1e-12 else 1.0) * math.exp(-0.5*_b_abr**2*u**2), 0, 40)
ALPHA_GAU = math.sqrt(math.pi / 2.0)
ALPHA_SEC = math.pi / 2.0

# =============================================================================
# HELPER FUNCTIONS: SPIN ALGEBRA, KRAMERS DOUBLETS, M1 OPERATORS, LATTICE PROXIES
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
        for op, c_val, s2 in ((Ix, cx, SX2), (Iy, cy, SY2), (Iz, cz, SZ2)):
            assert np.allclose(P.conj().T @ op @ P, c_val * s2, atol=1e-12)
        doublets.append((float(evals[k]), P, np.array([cx, cy, cz])))
    return doublets


def build_m1_ops():
    """Normalized Cartesian M1 transition operators T_x, T_y, T_z (4x6), sum_a ||T_a||_F^2 = 1."""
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
    Ixg, Iyg, Izg = spin_ops(I_G)
    Ixe, Iye, Ize = spin_ops(I_E)
    assert np.allclose(Ize @ Tx - Tx @ Izg, 1j * Ty, atol=1e-12)
    assert np.allclose(Ixe @ Ty - Ty @ Ixg, 1j * Tz, atol=1e-12)
    assert np.allclose(Iye @ Tz - Tz @ Iyg, 1j * Tx, atol=1e-12)
    assert np.isclose(sum(np.sum(np.abs(T)**2) for T in (Tx, Ty, Tz)), 1.0, atol=1e-12)
    return Tx, Ty, Tz


def build_fluorite_f_lattice(R_cut_A, geom="pristine_Oh"):
    """
    Build 19F sublattice structural proxies around substitutional Th at origin:
      - pristine_Oh:          Bare fluorite 19F sublattice (no local Fi-; proxy for bare dimer 2509.00041 / 2610.04205).
      - M_2607_expcage:       Rehn et al. (2607.12202 Tables S8/S11, prim. 5^3 ISIF=3: Vzz=+100.1 V/A^2, eta=0.533):
                              d_Th-Fi = 2.296 A, theta = 71.52 deg symmetric about [110], 8-F host cage expanded to 2.410 A.
      - M_2607_unexp:         Same 2607.12202 interstitial coords (2.296 A, 71.52 deg) with unexpanded 2.360 A host cage.
      - M_2607_90deg_exp:     Angle-sensitivity test: r_Th-Fi = 2.296 A at theta = 90 deg, expanded 2.410 A host cage.
      - M_2607_90deg_unexp:   Angle-sensitivity test: r_Th-Fi = 2.296 A at theta = 90 deg, unexpanded 2.360 A host cage.
      - M_2610_TableS8:       Y. Li et al. (2610.39288 Table S8, 98-atom cell: Vzz=+157/146, eta=0.33/0.16; legacy check):
                              d_Th-Fi = 2.298 A, theta = 70.80 deg, unexpanded host cage.
      - M_unrelaxed_90:       Ideal unrelaxed C_2v + 2Fi- at r = a/2 = 2.7255 A, theta = 90 deg.
      - D211_proxy:           Wang & Zhao (2612.12630) [211] C2/m neutral dimer proxy (Vzz=+102.6, eta=0.569, theta_<100>=10.7 deg):
                              two inversion-related 10-coord F_90-like cages around Th1=(0,0,0) & Th2=(a,a/2,a/2) across i=(a/2,a/4,a/4),
                              mirror plane (01-1), triad r=2.32 A, t=0.18.
      - D211_proxy_t25:       Sensitivity check for D211_proxy with wider triad (r=2.35 A, t=0.25).
      - C3v_monomer_F90:      10-coord C_3v F_90 monomer (Site 1 frozen state, Pimon et al. 2612.15403 & 2612.12630).
    """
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
    r_cage_0 = math.sqrt(3.0) * ra / 2.0  # 2.36035 A

    def expand_host_cage(arr, r_new=2.410):
        d = np.linalg.norm(arr, axis=1)
        cage = d < 2.5
        assert np.sum(cage) == 8
        arr[cage] *= (r_new / r_cage_0)
        return arr

    if geom == "pristine_Oh":
        pass
    elif geom == "M_unrelaxed_90":
        fi = np.array([[ra, 0.0, 0.0], [0.0, ra, 0.0]])
        pts = np.vstack([pts, fi])
    elif geom == "M_2610_TableS8":
        a1 = math.radians(45.0 - 70.8 / 2.0)
        a2 = math.radians(45.0 + 70.8 / 2.0)
        fi = np.array([[2.298 * math.cos(a1), 2.298 * math.sin(a1), 0.0],
                       [2.298 * math.cos(a2), 2.298 * math.sin(a2), 0.0]])
        pts = np.vstack([pts, fi])
    elif geom == "M_2607_unexp":
        a1 = math.radians(45.0 - 71.52 / 2.0)
        a2 = math.radians(45.0 + 71.52 / 2.0)
        fi = np.array([[2.296 * math.cos(a1), 2.296 * math.sin(a1), 0.0],
                       [2.296 * math.cos(a2), 2.296 * math.sin(a2), 0.0]])
        pts = np.vstack([pts, fi])
    elif geom == "M_2607_expcage":
        pts = expand_host_cage(pts, 2.410)
        a1 = math.radians(45.0 - 71.52 / 2.0)
        a2 = math.radians(45.0 + 71.52 / 2.0)
        fi = np.array([[2.296 * math.cos(a1), 2.296 * math.sin(a1), 0.0],
                       [2.296 * math.cos(a2), 2.296 * math.sin(a2), 0.0]])
        pts = np.vstack([pts, fi])
    elif geom == "M_2607_90deg_unexp":
        fi = np.array([[2.296, 0.0, 0.0], [0.0, 2.296, 0.0]])
        pts = np.vstack([pts, fi])
    elif geom == "M_2607_90deg_exp":
        pts = expand_host_cage(pts, 2.410)
        fi = np.array([[2.296, 0.0, 0.0], [0.0, 2.296, 0.0]])
        pts = np.vstack([pts, fi])
    elif geom in ("D211_proxy", "D211_proxy_t25"):
        i_pt = np.array([ra, 0.5 * ra, 0.5 * ra])
        vf1 = np.array([0.5, 0.5, 0.5]) * ra
        vf2 = 2.0 * i_pt - vf1  # (1.5, 0.5, 0.5) * ra
        m1 = np.all(np.isclose(pts, vf1, atol=1e-6), axis=1)
        m2 = np.all(np.isclose(pts, vf2, atol=1e-6), axis=1)
        assert np.sum(m1) == 1 and np.sum(m2) == 1
        pts = pts[~(m1 | m2)]
        t_tri, r_tri = (0.18, 2.32) if geom == "D211_proxy" else (0.25, 2.35)
        v1 = np.array([1.0, t_tri, t_tri]); v1 /= np.linalg.norm(v1)
        v2 = np.array([t_tri, 1.0, t_tri]); v2 /= np.linalg.norm(v2)
        v3 = np.array([t_tri, t_tri, 1.0]); v3 /= np.linalg.norm(v3)
        tri1 = np.vstack([v1, v2, v3]) * r_tri
        tri2 = 2.0 * i_pt - tri1
        pts = np.vstack([pts, tri1, tri2])
    elif geom == "C3v_monomer_F90":
        mask = ~np.all(np.isclose(pts, np.array([0.5, 0.5, 0.5]) * ra, atol=1e-6), axis=1)
        pts = pts[mask]
        t_tri = 0.18
        v1 = np.array([1.0, t_tri, t_tri]); v1 /= np.linalg.norm(v1)
        v2 = np.array([t_tri, 1.0, t_tri]); v2 /= np.linalg.norm(v2)
        v3 = np.array([t_tri, t_tri, 1.0]); v3 /= np.linalg.norm(v3)
        pts = np.vstack([pts, np.vstack([v1, v2, v3]) * 2.32])
    else:
        raise ValueError(f"Unknown geom: {geom}")

    pts = pts * 1e-10  # meters
    dists = np.linalg.norm(pts, axis=1)
    order = np.argsort(dists)
    pts, dists = pts[order], dists[order]
    sub_chk = pts[dists <= 12.0e-10]
    dr_chk = np.linalg.norm(sub_chk[:, None, :] - sub_chk[None, :, :], axis=2)
    np.fill_diagonal(dr_chk, 1.0)
    assert np.min(dr_chk) > 1.85e-10, f"Unphysical F-F overlap in {geom}: {np.min(dr_chk)*1e10:.3f} A"
    return pts, dists


# =============================================================================
# SECTION 1: RADIATIVE BRANCHING RATIO & QUALIFIED LIFETIME COMPARISONS (PART 1)
# =============================================================================
print("=" * 78)
print("SECTION 1: RADIATIVE BRANCHING RATIO & QUALIFIED LIFETIME COMPARISONS")
print("=" * 78)

# Hiraki et al. (Science 2026, arXiv:2509.00041 Table 5 [Appendix]): statistical 1-sigma errors ONLY.
# Concentrations in 2509.00041 Sec. 2: X2 = 5.0e18 cm^-3, C13 = 0.8e18, C10 = 0.4e18.
# (Nominal concentrations in K. Li et al. 2610.04205: X2 = 4.0e18, C13 = 0.8e18, C10 = 0.3e18.)
# Apparatus systematics documented in 2509.00041 Sec. 2 & Appendix D:
#   - Selection efficiency: >94% in C10 & C13 vs. 45% in X2 (background 0.2, 0.3, 1.0 cps)
#   - Efficiency correction shifts fitted lifetimes "typically by a few seconds"
#   - Acquisition window: 5400 s for Sites 1 & 2 vs. 3600 s for Sites 3 & 4
hiraki_s1 = [("X2", 5.0, 628.9, 1.4), ("C13", 0.8, 626.9, 1.3), ("C10", 0.4, 630.4, 1.4)]
hiraki_s2 = [("X2", 5.0, 629.9, 1.1), ("C13", 0.8, 633.1, 2.0), ("C10", 0.4, 632.6, 2.6)]
hiraki_s3 = [("X2", 5.0, 619.4, 5.1), ("C13", 0.8, 600.2, 20.0)]
hiraki_s4 = [("X2", 5.0, 619.0, 2.7), ("C13", 0.8, 632.0, 9.1)]


def weighted_mean(rows):
    vals = np.array([r[2] for r in rows], float)
    errs = np.array([r[3] for r in rows], float)
    w = 1.0 / errs**2
    mu = float(np.sum(w * vals) / np.sum(w))
    sig = float(1.0 / np.sqrt(np.sum(w)))
    c2 = float(np.sum(((vals - mu) / errs)**2))
    return mu, sig, c2, len(rows) - 1


def diff_rate(tA, sA, tB, sB, sys_dt=0.0):
    dG = 1.0 / tA - 1.0 / tB
    s_stat = math.sqrt((sA / tA**2)**2 + (sB / tB**2)**2)
    t_mid = 0.5 * (tA + tB)
    s_sys = sys_dt / (t_mid**2)
    return dG, s_stat, s_sys, math.hypot(s_stat, s_sys)


tau_s1, sig_s1, c2_s1, dof_s1 = weighted_mean(hiraki_s1)
tau_s2, sig_s2, c2_s2, dof_s2 = weighted_mean(hiraki_s2)
tau_s3, sig_s3, c2_s3, dof_s3 = weighted_mean(hiraki_s3)
tau_s4, sig_s4, c2_s4, dof_s4 = weighted_mean(hiraki_s4)
tau_s34, sig_s34, c2_s34, dof_s34 = weighted_mean(hiraki_s3 + hiraki_s4)
tau_s12, sig_s12, _, _ = weighted_mean(hiraki_s1 + hiraki_s2)

print("1.1 Crystal-by-crystal lifetimes (2509.00041 Table 5, stat 1-sigma only):")
for cry in ("X2", "C13", "C10"):
    r1 = [r for r in hiraki_s1 if r[0] == cry][0]
    r2 = [r for r in hiraki_s2 if r[0] == cry][0]
    dG12, st12, _, _ = diff_rate(r1[2], r1[3], r2[2], r2[3])
    print(f"  {cry:3s}: S1={r1[2]:.1f}+/-{r1[3]:.1f} s, S2={r2[2]:.1f}+/-{r2[3]:.1f} s | "
          f"S1-S2: dtau={r1[2]-r2[2]:+.1f}+/-{math.hypot(r1[3],r2[3]):.1f} s, "
          f"dG={dG12*1e6:+.2f}+/-{st12*1e6:.2f} us^-1 ({dG12/st12:+.2f} sig stat)")
    r3l = [r for r in hiraki_s3 if r[0] == cry]
    r4l = [r for r in hiraki_s4 if r[0] == cry]
    if r3l and r4l:
        r3, r4 = r3l[0], r4l[0]
        t34c, e34c, c2c, _ = weighted_mean([r3, r4])
        dG3, st3, _, _ = diff_rate(r3[2], r3[3], r2[2], r2[3])
        dG4, st4, _, _ = diff_rate(r4[2], r4[3], r2[2], r2[3])
        dG34c, st34c, _, _ = diff_rate(t34c, e34c, r2[2], r2[3])
        z_sys3 = dG34c / diff_rate(t34c, e34c, r2[2], r2[3], 3.0)[3]
        z_sys5 = dG34c / diff_rate(t34c, e34c, r2[2], r2[3], 5.0)[3]
        print(f"       S3={r3[2]:.1f}+/-{r3[3]:.1f} s ({dG3/st3:+.2f} sig) | "
              f"S4={r4[2]:.1f}+/-{r4[3]:.1f} s ({dG4/st4:+.2f} sig)")
        print(f"       S3+4 pooled={t34c:.2f}+/-{e34c:.2f} s vs {cry} S2: "
              f"dtau={t34c-r2[2]:+.2f}+/-{math.hypot(e34c,r2[3]):.2f} s, "
              f"dG={dG34c*1e6:+.2f}+/-{st34c*1e6:.2f} us^-1 "
              f"({dG34c/st34c:+.2f} sig stat; {z_sys3:+.2f} sig w/ 3s sys; {z_sys5:+.2f} sig w/ 5s sys)")
        if cry == "C13":
            assert abs(dG34c / st34c - 0.76) < 0.05
        if cry == "X2":
            assert abs(dG34c / st34c - 4.07) < 0.05 and z_sys5 < 2.0

print(f"  Pooled across crystals (stat-only; S3+4 withdrawn as finding due to X2 dominance + systematics):")
w_x2_s34 = 1.0 / 5.1**2 + 1.0 / 2.7**2
w_c13_s34 = 1.0 / 20.0**2 + 1.0 / 9.1**2
w_x2_s1 = (1.0 / 1.4**2) / sum(1.0 / r[3]**2 for r in hiraki_s1)
w_x2_s2 = (1.0 / 1.1**2) / sum(1.0 / r[3]**2 for r in hiraki_s2)
print(f"    S1={tau_s1:.2f}+/-{sig_s1:.2f} s (chi2/dof={c2_s1:.2f}/{dof_s1}) | "
      f"S2={tau_s2:.2f}+/-{sig_s2:.2f} s (chi2/dof={c2_s2:.2f}/{dof_s2}) | "
      f"S3+4={tau_s34:.2f}+/-{sig_s34:.2f} s (chi2/dof={c2_s34:.2f}/{dof_s34})")
print(f"    X2 inverse-variance weight share: {100.0*w_x2_s34/(w_x2_s34+w_c13_s34):.1f}% of pooled S3+4; "
      f"{100.0*w_x2_s1:.1f}% of pooled S1 vs {100.0*w_x2_s2:.1f}% of pooled S2 ({100.0*abs(w_x2_s2-w_x2_s1):.1f}% X2 shift leakage in pooled S1-S2)")

# 1.2 Differential Site 1 vs Site 2 bounds: explicit separation of stat-only vs systematic-inclusive
print("\n1.2 Site 1 vs. Site 2 differential bounds (stat-only vs. uncancelled efficiency/baseline systematic):")
d_pairs = [("X2", 0, 628.9 - 629.9, math.hypot(1.4, 1.1)),
           ("C13", 0, 626.9 - 633.1, math.hypot(1.3, 2.0)),
           ("C10", 0, 630.4 - 632.6, math.hypot(1.4, 2.6))]
dt_pair, e_pair, c2_pair, dof_pair = weighted_mean(d_pairs)
dG_pair_rows = []
for r1, r2 in zip(hiraki_s1, hiraki_s2):
    dGc, sGc, _, _ = diff_rate(r1[2], r1[3], r2[2], r2[3])
    dG_pair_rows.append((r1[0], 0, dGc, sGc))
dG_pair, sG_pair, c2_Gpair, dof_Gpair = weighted_mean(dG_pair_rows)
pdg_pair = math.sqrt(max(1.0, c2_Gpair / dof_Gpair))
b95_pair_pdg = abs(dG_pair) + 1.96 * (sG_pair * pdg_pair)
print(f"  Within-crystal paired (cancels crystal-wide shifts): dtau(S1-S2) = {dt_pair:+.2f} +/- {e_pair:.2f} s, "
      f"dG = {dG_pair*1e6:+.2f} +/- {sG_pair*1e6:.2f} us^-1 ({dG_pair/sG_pair:+.2f} sig stat, chi2/dof={c2_Gpair:.2f}/{dof_Gpair}, PDG S={pdg_pair:.2f} => stat-PDG 95% <= {b95_pair_pdg*1e6:.2f} us^-1, {b95_pair_pdg*tau_s2*100:.2f}%)")
for sys_dt in (0.0, 1.0, 2.0, 3.0, 5.0):
    s_sys_p = sys_dt / (630.0**2)
    sto_p = math.hypot(sG_pair, s_sys_p)
    b95_p = abs(dG_pair) + 1.96 * sto_p
    dG, sst, ssy, sto = diff_rate(tau_s1, sig_s1, tau_s2, sig_s2, sys_dt)
    b95 = abs(dG) + 1.96 * sto
    tag = "stat-only (NOT sys-inclusive)" if sys_dt == 0.0 else f"stat + {sys_dt:.0f}s uncancelled sys"
    print(f"  [{tag:29s}]: paired 95% |dG| <= {b95_p*1e6:5.2f} us^-1 ({b95_p*tau_s2*100:4.2f}%) | "
          f"pooled 95% |dG| <= {b95*1e6:5.2f} us^-1 ({b95*tau_s2*100:4.2f}%)")

# 1.3 Concentration slope dGamma/dn_Th: crystal-level (avoiding correlated X2 double-counting) + systematics
def crystal_level_slope(concs, sys_x2_s):
    pts = []
    for idx, (cry, cval) in enumerate(zip(("X2", "C13", "C10"), concs)):
        tc, ec_st, _, _ = weighted_mean([hiraki_s1[idx], hiraki_s2[idx]])
        ec_tot = math.hypot(ec_st, sys_x2_s if cry == "X2" else 0.0)
        pts.append((cval, tc, ec_tot))
    x = np.array([p[0] for p in pts])
    y = np.array([1.0 / p[1] for p in pts])
    sy = np.array([p[2] / p[1]**2 for p in pts])
    w = 1.0 / sy**2
    S, Sx, Sy, Sxx, Sxy = np.sum(w), np.sum(w*x), np.sum(w*y), np.sum(w*x**2), np.sum(w*x*y)
    det = S * Sxx - Sx**2
    sl = float((S*Sxy - Sx*Sy) / det)
    sle = float(np.sqrt(S / det))
    return sl, sle, abs(sl) + 1.96 * sle


def persite_stat_slope(concs):
    def wslope(rows):
        x = np.array([r[1] for r in rows]); y = np.array([1.0/r[2] for r in rows])
        sy = np.array([r[3]/r[2]**2 for r in rows]); w = 1.0 / sy**2
        S, Sx, Sy, Sxx, Sxy = np.sum(w), np.sum(w*x), np.sum(w*y), np.sum(w*x**2), np.sum(w*x*y)
        det = S*Sxx - Sx**2
        return float((S*Sxy - Sx*Sy)/det), float(np.sqrt(S/det))
    s1 = [(hiraki_s1[i][0], concs[i], hiraki_s1[i][2], hiraki_s1[i][3]) for i in range(3)]
    s2 = [(hiraki_s2[i][0], concs[i], hiraki_s2[i][2], hiraki_s2[i][3]) for i in range(3)]
    a1, e1 = wslope(s1); a2, e2 = wslope(s2)
    w = 1.0/e1**2 + 1.0/e2**2
    sl = (a1/e1**2 + a2/e2**2)/w; sle = 1.0/math.sqrt(w)
    return sl, sle, abs(sl) + 1.96*sle


print("\n1.3 Concentration slope dGamma/dn_Th (X2=45% eff vs C10/C13>94% eff -> X2 eff shift does NOT cancel):")
sl_ps, sle_ps, b95_ps = persite_stat_slope((5.0, 0.8, 0.4))
print(f"  Per-site stat-only reference (2509.00041 conc): {sl_ps*1e6:+.2f}+/-{sle_ps*1e6:.2f} => 95% <= {b95_ps*1e6:.2f} us^-1/(10^18 cm^-3)")
for cname, concs in [("2509.00041 conc (0.4/0.8/5.0)", (5.0, 0.8, 0.4)),
                     ("2610.04205 conc (0.3/0.8/4.0)", (4.0, 0.8, 0.3))]:
    c_x2 = concs[0]
    print(f"  Crystal-level S1+S2 [{cname}]:")
    for sys_x2 in (0.0, 1.5, 3.0, 5.0):
        sl, sle, b95 = crystal_level_slope(concs, sys_x2)
        tag = "stat-only" if sys_x2 == 0.0 else f"sys_X2={sys_x2:.1f}s"
        print(f"    {tag:12s}: slope={sl*1e6:+.2f}+/-{sle*1e6:.2f} => 95% <= {b95*1e6:.2f} us^-1/(10^18 cm^-3) (at {c_x2:.0f}e18: < {b95*c_x2*630*100:.2f}%)")

# 1.4 First-order Fisher-information check (cross-checked against nonlinear Poisson MLE) of 3-parameter fit p0*exp(-t/tau)+p2 bias
print("\n1.4 3-parameter decay-fit systematic sensitivity (p0*exp(-t/tau)+p2; 5400s vs 3600s; linear Fisher vs NL Poisson MLE):")
tau0_f = 630.0
for T_win, S0, B0, lbl in [
    (5400.0, 200.0, 1.0, "X2  S1/2 (T=5400s, S0=200 cps, B=1.0 cps)"),
    (3600.0,  10.0, 1.0, "X2  S3/4 (T=3600s, S0= 10 cps, B=1.0 cps)"),
    (5400.0, 200.0, 0.3, "C13 S1/2 (T=5400s, S0=200 cps, B=0.3 cps)"),
    (3600.0,   3.0, 0.3, "C13 S3/4 (T=3600s, S0=  3 cps, B=0.3 cps)"),
]:
    t_f = np.linspace(0.0, T_win, 500)
    mu_f = S0 * np.exp(-t_f / tau0_f) + B0
    J_f = np.column_stack([np.exp(-t_f/tau0_f), S0*(t_f/tau0_f**2)*np.exp(-t_f/tau0_f), np.ones_like(t_f)])
    W_f = 1.0 / mu_f
    Cov_f = np.linalg.inv(J_f.T @ (W_f[:, None] * J_f))
    dmu_eff = -0.01 * (mu_f / mu_f[0]) * mu_f
    dmu_ag = 0.05 * np.exp(-t_f / 1800.0)
    dt_eff = float((Cov_f @ (J_f.T @ (W_f * dmu_eff)))[1])
    dt_ag = float((Cov_f @ (J_f.T @ (W_f * dmu_ag)))[1])
    def _pmle_dt(y_obs):
        r = minimize(lambda p: float(np.sum((p[0]*np.exp(-t_f/p[1]) + p[2]) - y_obs*np.log(np.maximum(p[0]*np.exp(-t_f/p[1]) + p[2], 1e-30)))),
                     [S0, tau0_f, B0], method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-9, "maxiter": 4000})
        return float(r.x[1] - tau0_f)
    dt_eff_nl = _pmle_dt(mu_f + dmu_eff)
    dt_ag_nl = _pmle_dt(mu_f + dmu_ag)
    assert abs(dt_eff - dt_eff_nl) < 0.05 and abs(dt_ag - dt_ag_nl) < 0.10
    print(f"  {lbl}: 1% rate-dep eff residual -> dtau={dt_eff:+.2f} s (NL {dt_eff_nl:+.2f} s) | 0.05 cps 1800s drift -> dtau={dt_ag:+.2f} s (NL {dt_ag_nl:+.2f} s)")

# 1.5 Global bulk unquenched CaF2 lifetime & Common-mode B_rad bounds
exps_glob = [
    ("Hiraki 2024",  0, 645.0, 37.0),
    ("Tiedau 2024",  0, 630.0, 15.0),
    ("Zhang 2024",   0, 641.0,  4.0),
    ("Schaden 2025", 0, 618.0,  9.0),
    ("Hiraki 2026",  0, tau_s12, sig_s12),
    ("Huang 2026",   0, 631.0,  2.0),
]
tau_glob, sig_glob_raw, c2_glob, dof_glob = weighted_mean(exps_glob)
pdg_S = math.sqrt(max(1.0, c2_glob / dof_glob))
sig_glob_pdg = sig_glob_raw * pdg_S
tau_c_use, sig_tc_use = 630.0, 3.0
FWHM_RAD = 1.0 / (2.0 * np.pi * tau_c_use)
print(f"\n1.5 Global bulk CaF2 lifetime (6 expts): {tau_glob:.2f} +/- {sig_glob_raw:.2f} s "
      f"(chi2/dof={c2_glob:.2f}/{dof_glob}, PDG S={pdg_S:.2f} => +/-{sig_glob_pdg:.2f} s; sys-inclusive 630.0 +/- 3.0 s)")
print(f"    Natural radiative FWHM = 1/(2*pi*tau_c) = {FWHM_RAD*1e3:.4f} mHz, T_2_max = 2*tau_c = {2*tau_c_use:.1f} s")

G_VAC_OBS = math.log(2.0) / 1400.0
SIG_G_HI = math.log(2.0) / 1100.0 - G_VAC_OBS
SIG_G_LO = G_VAC_OBS - math.log(2.0) / 2000.0
SIG_G_VAC = 0.5 * (SIG_G_HI + SIG_G_LO)
B_grid = np.linspace(1e-6, 1.0, 2001)
_gh_x, _gh_w = np.polynomial.hermite.hermgauss(25)
_gh_w = _gh_w / math.sqrt(math.pi)
_gh_w2d = np.outer(_gh_w, _gh_w).ravel()


def brad_bounds(label, F_mean, F_sig):
    F_pts = F_mean + math.sqrt(2.0) * F_sig * _gh_x
    tc_pts = tau_c_use + math.sqrt(2.0) * sig_tc_use * _gh_x
    prod = np.outer(F_pts, tc_pts).ravel()[:, None]
    Gpred = B_grid[None, :] / prod
    def _q_trap(post, q):
        cdf = np.empty_like(post)
        cdf[0] = 0.0
        cdf[1:] = np.cumsum(0.5 * (post[:-1] + post[1:]))
        cdf /= cdf[-1]
        return float(np.interp(q, cdf, B_grid))

    post_rg = _gh_w2d @ np.exp(-0.5 * ((Gpred - G_VAC_OBS) / SIG_G_VAC)**2)
    b90_rg = _q_trap(post_rg, 0.10)
    b95_rg = _q_trap(post_rg, 0.05)

    sig_asym = np.where(Gpred >= G_VAC_OBS, SIG_G_HI, SIG_G_LO)
    post_as = _gh_w2d @ np.exp(-0.5 * ((Gpred - G_VAC_OBS) / sig_asym)**2)
    b90_as = _q_trap(post_as, 0.10)

    def _prof_nll(B):
        res = minimize(
            lambda u: 0.5 * ((B / (u[0] * u[1]) - G_VAC_OBS) / SIG_G_VAC)**2
                      + 0.5 * ((u[0] - F_mean) / F_sig)**2
                      + 0.5 * ((u[1] - tau_c_use) / sig_tc_use)**2,
            [F_mean, tau_c_use], method="Nelder-Mead",
            options={"xatol": 1e-6, "fatol": 1e-8},
        )
        return float(res.fun)

    B_hat_u = F_mean * tau_c_use * G_VAC_OBS
    nll_min = 0.0 if B_hat_u <= 1.0 else _prof_nll(1.0)
    b90_pl = float(brentq(lambda B: 2.0 * (_prof_nll(B) - nll_min) - 1.6424,
                          1e-6, min(1.0, B_hat_u), xtol=1e-6))

    tpred = prod / B_grid[None, :]
    tsig = np.where(tpred >= 2020.0, 866.0, 433.0)
    post_st = _gh_w2d @ np.exp(-0.5 * ((tpred - 2020.0) / tsig)**2)
    b90_st = _q_trap(post_st, 0.10)

    Gnr_90_rg = (1.0 - b90_rg) / tau_c_use
    print(f"  {label:43s} | F={F_mean:.3f}+/-{F_sig:.3f} | "
          f"Bay90>={b90_rg:.2f} (asym>={b90_as:.2f}, Bay95>={b95_rg:.2f}, Prof90>={b90_pl:.2f}) | "
          f"Split-tau>={b90_st:.2f} | Gnr<={Gnr_90_rg*1e4:.2f}e-4 s^-1")
    return b90_rg, b90_as, b95_rg, b90_pl, b90_st


F_n3 = N_CAF2_VUV**3
F_n3_sig = 3.0 * N_CAF2_VUV**2 * 0.005
F_lor = N_CAF2_VUV * ((N_CAF2_VUV**2 + 2.0) / 3.0)**2
F_emp = N_CAF2_VUV * (3.0 * N_CAF2_VUV**2 / (2.0 * N_CAF2_VUV**2 + 1.0))**2
print("Common-mode radiative branching ratio B_rad lower bounds (vs Yamaguchi 2024 T1/2 = 1400 +600/-300 s, cited in 2405.09577):")
print(f"  Unconstrained MLE at F=n^3: B_hat = {F_n3*tau_c_use*G_VAC_OBS:.3f} (>1, constrained max at physical boundary B=1)")
b1 = brad_bounds("Macroscopic M1 n^3 (n = 1.585 +/- 0.005)", F_n3, F_n3_sig)
b2 = brad_bounds("M1 n^3 + +/-15% EB/local-field check", F_n3, 0.15 * F_n3)
b3 = brad_bounds("E1 Lorentz-cavity stress-test (+/-5%)", F_lor, 0.05 * F_lor)
b4 = brad_bounds("E1 empty-cavity stress-test (+/-5%)", F_emp, 0.05 * F_emp)
assert b1[0] >= 0.54 and b2[0] >= 0.52 and b1[3] >= 0.70


# =============================================================================
# SECTION 2: ZERO-FIELD 19F SECOND-CUMULANT MODEL ESTIMATES & SMALL-CLUSTER ED
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2: ZERO-FIELD 19F SECOND-CUMULANT ESTIMATES ACROSS SITE 2 PROXIES")
print("=" * 78)

# Benchmark 1: Classic CaF2 19F homonuclear NMR Van Vleck sqrt(M2) (Bruce 1957: 3.60, 2.22, 1.50 G)
ra_m = A_CAF2 / 2.0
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
    m2_nmr[dlab] = m2_T2 * 1e8
print("Benchmark 1 — CaF2 19F NMR Van Vleck sqrt(M2) (a=5.463 A):")
print(f"  [100]: {math.sqrt(m2_nmr['[100]']):.3f} G (Bruce 1957: 3.60 G) | "
      f"[110]: {math.sqrt(m2_nmr['[110]']):.3f} G (2.22 G) | "
      f"[111]: {math.sqrt(m2_nmr['[111]']):.3f} G (1.50 G)")
assert abs(math.sqrt(m2_nmr["[100]"]) - 3.60) / 3.60 < 0.02
assert abs(math.sqrt(m2_nmr["[110]"]) - 2.22) / 2.22 < 0.02
assert abs(math.sqrt(m2_nmr["[111]"]) - 1.50) / 1.50 < 0.02

EPS3 = np.zeros((3, 3, 3))
EPS3[0, 1, 2] = EPS3[1, 2, 0] = EPS3[2, 0, 1] = 1.0
EPS3[0, 2, 1] = EPS3[2, 1, 0] = EPS3[1, 0, 2] = -1.0


def zf_bath_tensors(pts_m, inner_cut_m=10.5e-10):
    """Zero-field non-secular 3x3 covariance tensors <B_a B_b>, <Bdot_a Bdot_b> and per-spin self tensors in crystal frame."""
    r = np.linalg.norm(pts_m, axis=1)
    n = pts_m / r[:, None]
    eye3 = np.eye(3)[None, :, :]
    G = (PREF_B / (r**3))[:, None, None] * (3.0 * n[:, :, None] * n[:, None, :] - eye3)
    B2_j_mat = 0.25 * np.einsum("nad,nbd->nab", G, G)  # (N, 3, 3)
    Cov_B = np.sum(B2_j_mat, axis=0)
    mask = r <= inner_cut_m
    P, Gp = pts_m[mask], G[mask]
    M = len(P)
    Cov_Bdot = np.zeros((3, 3))
    Bdot2_self_mat = np.zeros((M, 3, 3))
    for j in range(M):
        dv = P - P[j]
        rk = np.linalg.norm(dv, axis=1)
        sub_all = (rk > 1e-12) & (rk <= 9.0e-10)
        if np.any(sub_all):
            nk_a = dv[sub_all] / rk[sub_all, None]
            Jk_a = (PREF_FF / (rk[sub_all]**3))[:, None, None] * (eye3 - 3.0 * nk_a[:, :, None] * nk_a[:, None, :])
            Aj = np.einsum("bde,ad->aeb", EPS3, Gp[j])
            M1_a = -np.einsum("aeb,kbc->kaec", Aj, Jk_a)
            Bdot2_self_mat[j] = (1.0 / 16.0) * np.einsum("kaec,kbec->ab", M1_a, M1_a)
        if j < M - 1:
            dv2 = P[j + 1:] - P[j]
            rk2 = np.linalg.norm(dv2, axis=1)
            sub2 = rk2 <= 9.0e-10
            if not np.any(sub2):
                continue
            nk2 = dv2[sub2] / rk2[sub2, None]
            Jk2 = (PREF_FF / (rk2[sub2]**3))[:, None, None] * (eye3 - 3.0 * nk2[:, :, None] * nk2[:, None, :])
            Aj2 = np.einsum("bde,ad->aeb", EPS3, Gp[j])
            M1 = -np.einsum("aeb,kbc->kaec", Aj2, Jk2)
            Ak2 = np.einsum("bdc,kad->kacb", EPS3, Gp[j + 1:][sub2])
            M2 = -np.einsum("kacb,keb->kaec", Ak2, Jk2)
            M12 = M1 + M2
            Cov_Bdot += (1.0 / 16.0) * np.einsum("kaec,kbec->ab", M12, M12)
    return Cov_B, Cov_Bdot, B2_j_mat[:M], Bdot2_self_mat


def project_zf_moments(Cov_B, Cov_Bdot, B2_j_in, Bdot2_self_in, R_frame=None):
    """Project crystal-frame 3x3 bath covariance tensors onto EFG frame R_frame."""
    if R_frame is None:
        R_frame = np.eye(3)
    B2 = np.diag(R_frame.T @ Cov_B @ R_frame)
    Bdot2 = np.diag(R_frame.T @ Cov_Bdot @ R_frame)
    tau_flip = np.sqrt(B2 / Bdot2)
    w_in = np.einsum("ai,nab,bi->ni", R_frame, B2_j_in, R_frame)
    bd_in = np.einsum("ai,nab,bi->ni", R_frame, Bdot2_self_in, R_frame)
    tau_self_j = np.sqrt(w_in / np.maximum(bd_in, 1e-99))
    tau_site_in = np.sum(w_in * tau_self_j, axis=0) / np.sum(w_in, axis=0)
    tau_harm_in = np.sqrt(np.sum(w_in, axis=0) / np.sum(bd_in, axis=0))
    return B2, Bdot2, tau_flip, tau_site_in / tau_harm_in


def zf_bath_moments(pts_m, R_frame=None, inner_cut_m=10.5e-10):
    Cov_B, Cov_Bdot, B2_j_in, Bdot2_self_in = zf_bath_tensors(pts_m, inner_cut_m=inner_cut_m)
    return project_zf_moments(Cov_B, Cov_Bdot, B2_j_in, Bdot2_self_in, R_frame=R_frame)


Tx, Ty, Tz = build_m1_ops()
T_cart = [Tx, Ty, Tz]


def zf_line_rates(eta, mu_g_val, mu_e_val, B2_vec, tau_vec, alpha_shape=ALPHA_GAU):
    """Second-cumulant zero-field optical coherence rates Gamma_2/(2*pi) and FWHM = Gamma_2/pi."""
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
            pol_info[alab] = (s, gam_hz, 2.0 * gam_hz, float(np.sqrt(np.sum(M2_b))) / (2.0 * np.pi))
            w_sum += s * gam_hz
            s_sum += s
        out[lname] = (pol_info, w_sum / s_sum if s_sum > 0 else 0.0, s_sum)
    return out


# Benchmark 2: Algebraic reproduction of Kazakov (2012) Eq. (71) algebraic coefficients
kaz_B2 = np.full(3, (48.5 / 3.0) * 1e-8)
kaz_tc = np.full(3, 15.0e-6)
mg_k, me_k = 0.45, -0.076
kaz_rates = zf_line_rates(0.0, mg_k * MU_N, me_k * MU_N, kaz_B2, kaz_tc, alpha_shape=1.0)
kaz_pref = (48.5e-8 * 15.0e-6 / (3.0 * HBAR**2)) * (MU_N**2) / (2.0 * np.pi)
assert np.isclose(kaz_rates["b (5/2->3/2)"][1], kaz_pref * (me_k**2 - 2.0*me_k*mg_k + mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["a (3/2->1/2)"][1], kaz_pref * (me_k**2 - 0.4*me_k*mg_k + 0.36*mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["d (3/2->3/2)"][1], kaz_pref * (me_k**2 - 1.2*me_k*mg_k + 0.36*mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["e (1/2->3/2)"][1], kaz_pref * (me_k**2 - 0.4*me_k*mg_k + 0.76*mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["c (1/2->1/2)"][0]["x"][1], kaz_pref * (me_k**2 + (2.0/15.0)*me_k*mg_k + 0.76*mg_k**2), rtol=1e-12)
assert np.isclose(kaz_rates["c (1/2->1/2)"][0]["z"][1], kaz_pref * (me_k**2 - (26.0/15.0)*me_k*mg_k + 0.76*mg_k**2), rtol=1e-12)
print("\nBenchmark 2 — Kazakov (2012) Eq. (71) algebraic verification (alpha=1, H^2=48.5 G^2, tc=15 us, eta=0):")
print(f"  <1e-12 algebraic match: Line b={kaz_rates['b (5/2->3/2)'][1]:.2f} Hz (Kaz: 251), "
      f"a={kaz_rates['a (3/2->1/2)'][1]:.2f} (84), d={kaz_rates['d (3/2->3/2)'][1]:.2f} (108), e={kaz_rates['e (1/2->3/2)'][1]:.2f} (158)")

# EFG-frame-intrinsic Site 2 Kramers doublet moments (direct diagonalization from measured eta=0.59163, mu_g, mu_e)
dbl_g_s2 = quad_doublets(I_G, ETA_S2_150)
dbl_e_s2 = quad_doublets(I_E, ETA_S2_150)
print("\nEFG-frame-intrinsic Site 2 Kramers doublet moments (direct diagonalization; eta=0.59163, mu_g=+0.366, mu_e=-0.378 mu_N):")
for _lab, _d in zip(("g_1/2", "g_3/2", "g_5/2"), dbl_g_s2):
    print(f"  {_lab}: {np.round((MU_G_N/I_G)*_d[2], 5)} mu_N")
for _lab, _d in zip(("e_1/2", "e_3/2"), dbl_e_s2):
    print(f"  {_lab}: {np.round((MU_E_N/I_E)*_d[2], 5)} mu_N")

# Symmetry-allowed EFG frames for each Site 2 structural assignment:
u_100  = np.array([1.,  0.,  0.])
u_001  = np.array([0.,  0.,  1.])
u_110  = np.array([1.,  1.,  0.]) / np.sqrt(2.0)
u_1m10 = np.array([1., -1.,  0.]) / np.sqrt(2.0)
u_011  = np.array([0.,  1.,  1.]) / np.sqrt(2.0)
u_01m1 = np.array([0.,  1., -1.]) / np.sqrt(2.0)

R_CUB = np.eye(3)
R_C3V = np.column_stack([u_1m10, np.array([1., 1., -2.]) / np.sqrt(6.0), np.array([1., 1., 1.]) / np.sqrt(3.0)])
R_C2V_PERMS = {
    "z=[001],y=[110]":  np.column_stack([u_1m10, u_110,  u_001]),
    "z=[001],y=[1-10]": np.column_stack([u_110,  u_1m10, u_001]),
    "z=[110],y=[001]":  np.column_stack([u_1m10, u_001,  u_110]),
    "z=[110],y=[1-10]": np.column_stack([u_001,  u_1m10, u_110]),
    "z=[1-10],y=[001]": np.column_stack([u_110,  u_001,  u_1m10]),
    "z=[1-10],y=[110]": np.column_stack([u_001,  u_110,  u_1m10]),
}
_th107 = math.radians(10.7)
_ez_p = math.cos(_th107) * u_100 + math.sin(_th107) * u_011
_ew_p = -math.sin(_th107) * u_100 + math.cos(_th107) * u_011
_ez_m = math.cos(_th107) * u_100 - math.sin(_th107) * u_011
_ew_m = math.sin(_th107) * u_100 + math.cos(_th107) * u_011
R_D211_FRAMES = {
    "D211(+10.7,y=in)":  np.column_stack([u_01m1, _ew_p,  _ez_p]),
    "D211(+10.7,y=out)": np.column_stack([_ew_p,  u_01m1, _ez_p]),
    "D211(-10.7,y=in)":  np.column_stack([u_01m1, _ew_m,  _ez_m]),
    "D211(-10.7,y=out)": np.column_stack([_ew_m,  u_01m1, _ez_m]),
}

print(f"\nZero-field second-cumulant model estimates across ALL Site 2 structural proxies (Gaussian alpha={ALPHA_GAU:.4f}; shape bracket [Abragam {ALPHA_ABR/ALPHA_GAU:.3f}x, Fine {ALPHA_SEC/ALPHA_GAU:.3f}x]):")
zf_proxy_summary = {}


def report_zf_proxy(gkey, label, frames_dict):
    pts26, d26 = build_fluorite_f_lattice(26.0, gkey)
    S6 = float(np.sum((ra_m / d26)**6))
    Cov_B, Cov_Bdot, B2_j_in, Bdot2_self_in = zf_bath_tensors(pts26, inner_cut_m=10.5e-10)
    fwhm_b_list = []
    rep_rates = None
    rep_info = None
    for idx_f, (fname, Rf) in enumerate(frames_dict.items()):
        B2, _, tau_f, het = project_zf_moments(Cov_B, Cov_Bdot, B2_j_in, Bdot2_self_in, R_frame=Rf)
        rates = zf_line_rates(ETA_S2_150, MU_G, MU_E, B2, tau_f, ALPHA_GAU)
        fb = 2.0 * rates["b (5/2->3/2)"][1]
        fwhm_b_list.append((fname, fb, math.sqrt(float(np.sum(B2)))*1e4, tau_f*1e6, het))
        if idx_f == 0:
            rep_rates = rates
            rep_info = (S6, B2, tau_f, het)
    fmin = min(x[1] for x in fwhm_b_list)
    fmax = max(x[1] for x in fwhm_b_list)
    Brms = fwhm_b_list[0][2]
    het0 = fwhm_b_list[0][4]
    tau0 = fwhm_b_list[0][3]
    print(f"  {label:38s}: S6={S6:6.3f}, B_rms={Brms:5.3f} G, tau_f={np.round(tau0,2)} us, het={np.round(het0,3)} | "
          f"Line b FWHM = {fmin:5.1f}--{fmax:5.1f} Hz (across {len(frames_dict)} sym frames)")
    zf_proxy_summary[gkey] = (fmin, fmax, fwhm_b_list, rep_rates, rep_info)
    return fmin, fmax, rep_rates


m_exp_lo, m_exp_hi, m_exp_rates = report_zf_proxy("M_2607_expcage", "Monomer 2607.12202 (71.5deg, exp cage)", R_C2V_PERMS)
m_unx_lo, m_unx_hi, _           = report_zf_proxy("M_2607_unexp",   "Monomer 2607.12202 (71.5deg, unexp)",  R_C2V_PERMS)
m_90e_lo, m_90e_hi, _           = report_zf_proxy("M_2607_90deg_exp", "Monomer angle test (90deg, exp cage)", R_C2V_PERMS)
m_90u_lo, m_90u_hi, _           = report_zf_proxy("M_2607_90deg_unexp", "Monomer angle test (90deg, unexp)",  R_C2V_PERMS)
m_leg_lo, m_leg_hi, _           = report_zf_proxy("M_2610_TableS8", "Legacy 2610.39288 S8 (70.8deg, unexp)", R_C2V_PERMS)
m_unr_lo, m_unr_hi, _           = report_zf_proxy("M_unrelaxed_90", "Unrelaxed C2v + 2Fi- (2.726A, 90deg)", R_C2V_PERMS)
d211_lo, d211_hi, d211_rates    = report_zf_proxy("D211_proxy",     "Dimer D211 2612.12630 (r=2.32,t=0.18)", R_D211_FRAMES)
d211b_lo, d211b_hi, _           = report_zf_proxy("D211_proxy_t25", "Dimer D211 check (r=2.35, t=0.25)",    R_D211_FRAMES)
oh_lo, oh_hi, oh_rates          = report_zf_proxy("pristine_Oh",    "Bare lattice proxy (pristine O_h)",    {"Cubic": R_CUB, "C2v": R_C2V_PERMS["z=[001],y=[110]"]})

# Frozen Site 1 F_90 (eta = 0, C3v EFG frame)
pts_f90, d_f90 = build_fluorite_f_lattice(26.0, "C3v_monomer_F90")
B2_f90, _, tau_f90, het_f90 = zf_bath_moments(pts_f90, R_frame=R_C3V, inner_cut_m=10.5e-10)
s1_f90_rates = zf_line_rates(0.0, MU_G, MU_E, B2_f90, tau_f90, ALPHA_GAU)
fwhm_s1_19f = 2.0 * s1_f90_rates["b (5/2->3/2)"][1]
print(f"  Frozen Site 1 F_90 (eta=0, C3v EFG)   : S6={float(np.sum((ra_m/d_f90)**6)):6.3f}, "
      f"B_rms={math.sqrt(float(np.sum(B2_f90)))*1e4:5.3f} G, tau_f={np.round(tau_f90*1e6,2)} us | "
      f"Line b FWHM = {fwhm_s1_19f:5.1f} Hz, Line a = {2*s1_f90_rates['a (3/2->1/2)'][1]:5.1f} Hz")

# Print polarization-resolved zero-field table for representative Monomer (2607.12202) and Dimer D211 (2612.12630)
print("\nRepresentative zero-field polarization-resolved model estimates (Lines a-e):")
for tlab, rdict in [("Monomer 2607.12202 (exp cage, z=[001],y=[110])", m_exp_rates),
                    ("Dimer D211 2612.12630 (+10.7 deg, y=in)",       d211_rates)]:
    print(f"  {tlab}:")
    for lname in ["b (5/2->3/2)", "a (3/2->1/2)", "c (1/2->1/2)", "d (3/2->3/2)", "e (1/2->3/2)"]:
        pinfo, gam_avg, _ = rdict[lname]
        fwhm_avg = 2.0 * gam_avg
        pol_str = ", ".join(f"{k}:{v[2]:.1f}Hz(s={v[0]:.4f})" for k, v in pinfo.items() if v[0] > 1e-3)
        print(f"    Line {lname}: avg={fwhm_avg:5.1f} Hz (T2={1e3/(np.pi*fwhm_avg):.2f} ms) | {pol_str}")

assert abs(zf_proxy_summary["pristine_Oh"][4][0] - 20.639) < 0.01
assert 655 < m_exp_lo < 665 and 735 < m_exp_hi < 746
assert 825 < d211b_lo < 855 and 840 < d211_hi < 855


# =============================================================================
# SECTION 2.4: SMALL-CLUSTER MANY-BODY ED BENCHMARKS (HONEST FINITE-CLUSTER SCOPE)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 2.4: SMALL-CLUSTER MANY-BODY ED BENCHMARKS (SCOPE & LIMITS)")
print("=" * 78)


def ed_zf_bath_kurtosis(pts_m, R_frame, label):
    """Direct matrix diagonalization of H_FF (dim=2^N) to extract bath kurtosis M4/M2^2 and int C(t)dt."""
    N = len(pts_m)
    dim = 1 << N
    idx = np.arange(dim, dtype=np.int32)

    def sp_p(j, a):
        bit = 1 << j
        if a == 2:
            return sp.csr_matrix((np.where((idx & bit) == 0, 0.5, -0.5), (idx, idx)), shape=(dim, dim), dtype=complex)
        elif a == 0:
            return sp.csr_matrix((np.full(dim, 0.5), (idx, idx ^ bit)), shape=(dim, dim), dtype=complex)
        else:
            return sp.csr_matrix((np.where((idx & bit) == 0, -0.5j, 0.5j), (idx, idx ^ bit)), shape=(dim, dim), dtype=complex)

    S = [[sp_p(j, a) for a in range(3)] for j in range(N)]
    p_rot = pts_m @ R_frame
    Hff = sp.csr_matrix((dim, dim), dtype=complex)
    for j in range(N):
        for k in range(j + 1, N):
            dv = p_rot[k] - p_rot[j]; r = np.linalg.norm(dv); nv = dv / r
            D = np.eye(3) - 3.0 * np.outer(nv, nv)
            for a in range(3):
                for b in range(3):
                    if abs(D[a, b]) > 1e-12:
                        Hff = Hff + (PREF_FF / r**3) * D[a, b] * (S[j][a] @ S[k][b])
    Bs = [sp.csr_matrix((dim, dim), dtype=complex) for _ in range(3)]
    for j in range(N):
        dv = p_rot[j]; r = np.linalg.norm(dv); nv = dv / r
        Tm = 3.0 * np.outer(nv, nv) - np.eye(3)
        for a in range(3):
            for b in range(3):
                if abs(Tm[a, b]) > 1e-12:
                    Bs[a] = Bs[a] + (PREF_B / r**3) * Tm[a, b] * S[j][b]
    ev, U = eigh(Hff.toarray())
    dE = ev[:, None] - ev[None, :]
    T_int = 50.0e-6
    sinc_int = T_int * np.sinc(dE * (T_int / np.pi))
    kurts, ratios, taus = [], [], []
    for a in range(3):
        W = np.abs(U.conj().T @ Bs[a].toarray() @ U)**2 / dim
        B2 = float(np.sum(W))
        Bd2 = float(np.sum(W * dE**2))
        Bdd2 = float(np.sum(W * dE**4))
        tf = math.sqrt(B2 / Bd2)
        kurt = (Bdd2 * B2) / (Bd2**2)
        t_int = float(np.sum(W * sinc_int)) / B2
        kurts.append(kurt); ratios.append(t_int / (ALPHA_GAU * tf)); taus.append(tf * 1e6)
    print(f"  {label:38s}: tau_f={np.round(taus,2)} us | kurtosis M4/M2^2={np.round(kurts,2)} | "
          f"int_0^50us C(t)dt / (alpha_Gau*tau_f) = {np.round(ratios,2)}x")
    return Hff, Bs, kurts, ratios


# ED-1: Distorted 8-F cube without interstitials (512x512 coupled ED across ALL active polarizations on Lines b & a)
pts_8 = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], dtype=float) * (A_CAF2 / 4.0)
pts_8_dist = pts_8 * (1.0 + 0.03 * np.random.default_rng(42).standard_normal(pts_8.shape))
print("ED-1 — Zero-field bath kurtosis & 512x512 coupled ED (distorted 8-F cube, NO interstitials; all pols, Lines b & a):")
Hff8_sp, B8_sp, k8, r8 = ed_zf_bath_kurtosis(pts_8_dist, R_CUB, "Distorted 8-F cube (N=8, dim=256)")
H_FF8 = Hff8_sp.toarray()
B8 = [b.toarray() for b in B8_sp]
B2_ed8 = np.array([float(np.real(np.trace(B8[a] @ B8[a]))) / 256 for a in range(3)])
Bdot2_ed8 = np.array([float(np.real(np.trace((1j*(H_FF8@B8[a] - B8[a]@H_FF8)) @ (1j*(H_FF8@B8[a] - B8[a]@H_FF8))))) / 256 for a in range(3)])
B2_an8, Bdot2_an8, tau_an8, _ = zf_bath_moments(pts_8_dist, inner_cut_m=10.0e-10)
assert np.allclose(B2_ed8, B2_an8, rtol=1e-11) and np.allclose(Bdot2_ed8, Bdot2_an8, rtol=1e-11)
assert all(2.85 < k < 3.05 for k in k8)

for lname, gi, ei, pols in [("Line b (5/2->3/2)", 2, 1, ("x", "y")),
                            ("Line a (3/2->1/2)", 1, 0, ("x", "y", "z"))]:
    _, Pg_l, cg_l = dbl_g_s2[gi]; _, Pe_l, ce_l = dbl_e_s2[ei]
    mg_l = (MU_G / I_G) * cg_l; me_l = (MU_E / I_E) * ce_l
    Hg512 = np.kron(np.eye(2), H_FF8); He512 = np.kron(np.eye(2), H_FF8)
    for a in range(3):
        Hg512 -= (mg_l[a] / HBAR) * np.kron(SIG2[a], B8[a])
        He512 -= (me_l[a] / HBAR) * np.kron(SIG2[a], B8[a])
    eg5, Ug5 = eigh(Hg512); ee5, Ue5 = eigh(He512)
    dE5 = ee5[:, None] - eg5[None, :]
    for p_idx, plab in enumerate(("x", "y", "z")):
        if plab not in pols:
            continue
        T2 = Pe_l.conj().T @ T_cart[p_idx] @ Pg_l
        s = float(np.sum(np.abs(T2)**2))
        W5 = np.abs(Ue5.conj().T @ np.kron(T2, np.eye(256)) @ Ug5)**2 / (256 * s)
        M2a = np.array([B2_ed8[b] * float(np.real(np.sum(np.abs((me_l[b]/HBAR)*(SIG2[b]@T2) - (mg_l[b]/HBAR)*(T2@SIG2[b]))**2))) / s for b in range(3)])
        assert np.isclose(np.sum(M2a), float(np.sum(W5 * dE5**2)), rtol=1e-10)
        parts = []
        for t_us in (40, 100, 150, 200, 300):
            t = t_us * 1e-6
            ced = float(np.sum(W5 * np.cos(dE5 * t)))
            chi_g = sum(M2a[a]*(tau_an8[a]**2)*(ALPHA_GAU*(t/tau_an8[a])*erf((t/tau_an8[a])/math.sqrt(2)) + math.exp(-0.5*(t/tau_an8[a])**2) - 1.0) for a in range(3))
            cc = math.exp(-chi_g)
            parts.append(f"{t_us}us:{ced:.4f}/{cc:.4f}")
            if lname.startswith("Line b") and t_us <= 150:
                assert abs(ced - cc) < 0.01
        print(f"    {lname} pol={plab} (s={s:.4f}) ED/GaussCum: " + " | ".join(parts))

# ED-2: N=10 WITH interstitials (Monomer 10-F shell & D211 10-F shell): bath kurtosis + 2048x2048 Line b ED!
print("\nED-2 — Zero-field bath kurtosis & 2048x2048 ED WITH interstitials (N=10 first-shell clusters):")
pts_mon10, _ = build_fluorite_f_lattice(14.0, "M_2607_expcage")
p10_mon = pts_mon10[:10]
pts_d10, _ = build_fluorite_f_lattice(14.0, "D211_proxy")
p10_d211 = pts_d10[:10]
R_C2V_0 = R_C2V_PERMS["z=[001],y=[110]"]
R_D211_0 = R_D211_FRAMES["D211(+10.7,y=in)"]
Hff10_m, B10_m, k10_m, r10_m = ed_zf_bath_kurtosis(p10_mon, R_C2V_0, "Monomer 10-F (8 host F + 2 Fi-, C2v)")
_, _, k10_d, r10_d = ed_zf_bath_kurtosis(p10_d211, R_D211_0, "D211 10-F (7 host F + 3 triad F)")
assert min(k10_m) > 3.3 and min(r10_m) > 1.35 and min(k10_d) > 3.1

# Coupled 2048x2048 zero-field ED on Monomer 10-F (Line b, pol x & y)
_, Pg_b, cg_b = dbl_g_s2[2]; _, Pe_b, ce_b = dbl_e_s2[1]
mg_b = (MU_G / I_G) * cg_b; me_b = (MU_E / I_E) * ce_b
I2s = sp.eye(2, format="csr", dtype=complex)
Hg2048 = sp.kron(I2s, Hff10_m, format="csr")
He2048 = sp.kron(I2s, Hff10_m, format="csr")
for a in range(3):
    Hg2048 = Hg2048 - (mg_b[a] / HBAR) * sp.kron(sp.csr_matrix(SIG2[a]), B10_m[a], format="csr")
    He2048 = He2048 - (me_b[a] / HBAR) * sp.kron(sp.csr_matrix(SIG2[a]), B10_m[a], format="csr")
eg2048, Ug2048 = eigh(Hg2048.toarray())
ee2048, Ue2048 = eigh(He2048.toarray())
dE2048 = ee2048[:, None] - eg2048[None, :]
B2_10m, _, tau_10m, _ = zf_bath_moments(p10_mon, R_frame=R_C2V_0, inner_cut_m=10.0e-10)
for p_idx, plab in ((0, "x"), (1, "y")):
    T2 = Pe_b.conj().T @ T_cart[p_idx] @ Pg_b
    s = float(np.sum(np.abs(T2)**2))
    TUg = np.einsum("ij,jkn->ikn", T2, Ug2048.reshape(2, 1024, 2048)).reshape(2048, 2048)
    W2048 = np.abs(Ue2048.conj().T @ TUg)**2 / (1024 * s)
    M2a = np.array([B2_10m[b] * float(np.real(np.sum(np.abs((me_b[b]/HBAR)*(SIG2[b]@T2) - (mg_b[b]/HBAR)*(T2@SIG2[b]))**2))) / s for b in range(3)])
    parts = []
    for t_us in (20, 50, 100, 150, 200, 300):
        t = t_us * 1e-6
        ced = float(np.sum(W2048 * np.cos(dE2048 * t)))
        chi_g = sum(M2a[a]*(tau_10m[a]**2)*(ALPHA_GAU*(t/tau_10m[a])*erf((t/tau_10m[a])/math.sqrt(2)) + math.exp(-0.5*(t/tau_10m[a])**2) - 1.0) for a in range(3))
        cc = math.exp(-chi_g)
        parts.append(f"{t_us}us:{ced:.4f}/{cc:.4f}")
        if t_us == 20:
            assert abs(ced - cc) < 0.005
        if t_us == 150:
            assert cc - ced > 0.05
    print(f"    Monomer 10-F 2048x2048 Line b pol={plab} ED/GaussCum: " + " | ".join(parts))

# ED-3: N=10 finite-field Mz-conserving secular ED (FID & Hahn echo, demonstrating Mz zero-modes & non-Gaussian tails)
print("\nED-3 — N=10 finite-field secular ED (Mz-block diagonalization, max block 252x252; FID & Hahn Echo):")
sectors10 = {}
for st in range(1 << 10):
    sectors10.setdefault(st.bit_count(), []).append(st)


def ed_hf_secular10(pts, b_c, v_c, times_us):
    d = np.linalg.norm(pts, axis=1)
    n = pts / d[:, None]
    nb = n @ b_c; nv = n @ v_c; bv = float(b_c @ v_c)
    Aj = (MU_0_OVER_4PI * GAMMA_F / d**3) * (3.0 * nb * nv - bv)
    M2_val = 0.25 * float(np.sum(Aj**2))
    static_frac = (0.25 * 10 * (float(np.mean(Aj))**2)) / M2_val
    dmat = np.zeros((10, 10))
    C2_val = 0.0
    for j in range(10):
        for k in range(j + 1, 10):
            dv = pts[k] - pts[j]; r = np.linalg.norm(dv)
            djk = PREF_FF / r**3 * (1.0 - 3.0 * (float(dv @ b_c) / r)**2)
            dmat[j, k] = dmat[k, j] = djk
            C2_val += (1.0 / 32.0) * (djk**2) * ((Aj[j] - Aj[k])**2)
    tau = math.sqrt(M2_val / C2_val)
    fid_ed = np.zeros(len(times_us)); echo_ed = np.zeros(len(times_us))
    for _, states in sectors10.items():
        m = len(states); st = np.array(states, dtype=np.int32)
        pos = {s: i for i, s in enumerate(states)}
        sz = np.array([np.where((st & (1 << j)) == 0, 0.5, -0.5) for j in range(10)])
        diag_ff = np.zeros(m)
        for j in range(10):
            for k in range(j + 1, 10):
                diag_ff += dmat[j, k] * sz[j] * sz[k]
        Hff = np.diag(diag_ff).astype(float)
        for j in range(10):
            bj = 1 << j
            for k in range(j + 1, 10):
                val = -0.25 * dmat[j, k]
                if abs(val) < 1e-12:
                    continue
                bk = 1 << k
                idxs = np.where(((st & bj) == 0) ^ ((st & bk) == 0))[0]
                if len(idxs) == 0:
                    continue
                j_idxs = np.array([pos[int(f)] for f in (st[idxs] ^ (bj | bk))], dtype=np.int32)
                Hff[idxs, j_idxs] += val
        diag_hf = Aj @ sz
        ee, Ue = eigh(Hff + 0.5 * np.diag(diag_hf))
        eg, Ug = eigh(Hff - 0.5 * np.diag(diag_hf))
        O = Ue.T @ Ug; O2 = O**2; dE = ee[:, None] - eg[None, :]
        for ti, tus in enumerate(times_us):
            t = tus * 1e-6
            fid_ed[ti] += float(np.sum(O2 * np.cos(dE * t))) / 1024.0
            pe = np.exp(-0.5j * ee * t); pg = np.exp(-0.5j * eg * t)
            Ug_e = (O * pg[None, :]) @ O.T
            echo_ed[ti] += float(np.real(np.sum(np.conj(pe[:, None] * Ug_e) * (Ug_e * pe[None, :])))) / 1024.0
    fid_g = [math.exp(-M2_val*(tau**2)*(ALPHA_GAU*(t*1e-6/tau)*erf((t*1e-6/tau)/math.sqrt(2)) + math.exp(-0.5*(t*1e-6/tau)**2) - 1.0)) for t in times_us]
    return M2_val, tau, static_frac, fid_ed, fid_g, echo_ed


for lbl, pts_c, b_c, v_mag, ts in [
    ("Monomer 10-F, B0||[001] (v=0.727)", p10_mon, u_001, 0.72696, [50, 150, 300]),
    ("Monomer 10-F, B0||[110] (v=0.727)", p10_mon, u_110, 0.72696, [50, 150, 300]),
    ("Monomer 10-F, Transv [110] (v=0.055)", p10_mon, u_110, 0.0550, [500, 2000, 4000]),
    ("D211 10-F, Transv [01-1] (v=0.055)", p10_d211, u_01m1, 0.0550, [500, 2000, 4000]),
]:
    M2v, tv, sf, f_ed, f_gc, e_ed = ed_hf_secular10(pts_c, b_c, b_c * (v_mag * MU_N), ts)
    print(f"  {lbl:36s}: tau={tv*1e6:4.1f} us, Mz-static={sf*100:4.1f}% | "
          + " ; ".join(f"{t}us: FID={fe:.3f}(cum {fg:.3f}), Echo={ec:.3f}" for t, fe, fg, ec in zip(ts, f_ed, f_gc, e_ed)))


# =============================================================================
# SECTION 3: HIGH-FIELD NON-MARKOVIAN DYNAMICS, CCE-2, CPMG-N & VUV RABI LIMIT
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 3: HIGH-FIELD NON-MARKOVIAN MODEL, ECHO/CPMG-N & VUV RABI LIMIT")
print("=" * 78)

pts_hf, d_hf = build_fluorite_f_lattice(14.0, "pristine_Oh")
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


# Verify short-time 1/32 C2 T^4 Hahn-echo identity in: (1) Gaussian cumulant, (2) 2-spin 4x4 CCE-2, and (3) non-Gaussian 4-spin many-body matrix exponentials (BCH proof)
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

# Direct non-Gaussian 4-spin many-body BCH verification of 1 - Re L_echo(T) = (1/32) C2 T^4 + O(T^6)
_rng_bch = np.random.default_rng(999); _dim_b = 16; _idx_b = np.arange(_dim_b)
def _op_b(j, a):
    b = 1 << j; M = np.zeros((_dim_b, _dim_b), complex)
    if a == 2: M[_idx_b, _idx_b] = np.where((_idx_b & b) == 0, 0.5, -0.5)
    elif a == 0: M[_idx_b, _idx_b ^ b] = 0.5
    else: M[_idx_b, _idx_b ^ b] = np.where((_idx_b & b) == 0, -0.5j, 0.5j)
    return M
_Sz_b = [_op_b(j, 2) for j in range(4)]
_Sp_b = [_op_b(j, 0) + 1j*_op_b(j, 1) for j in range(4)]
_Sm_b = [_op_b(j, 0) - 1j*_op_b(j, 1) for j in range(4)]
_Aj_b = _rng_bch.normal(0.0, 5000.0, 4)
_dm_b = _rng_bch.normal(0.0, 2000.0, (4, 4)); _dm_b = 0.5 * (_dm_b + _dm_b.T); np.fill_diagonal(_dm_b, 0.0)
_Hff_b = sum(_dm_b[j, k]*(_Sz_b[j]@_Sz_b[k] - 0.25*(_Sp_b[j]@_Sm_b[k] + _Sm_b[j]@_Sp_b[k])) for j in range(4) for k in range(j+1, 4))
_V_b = sum(_Aj_b[j]*_Sz_b[j] for j in range(4))
_C2_b = sum((1.0/32.0)*(_dm_b[j, k]**2)*((_Aj_b[j] - _Aj_b[k])**2) for j in range(4) for k in range(j+1, 4))
_Tb = 5.0e-6
_Ueb = expm(-1j * (_Hff_b + 0.5*_V_b) * (0.5*_Tb))
_Ugb = expm(-1j * (_Hff_b - 0.5*_V_b) * (0.5*_Tb))
_Lb = np.trace(_Ugb.conj().T @ _Ueb.conj().T @ _Ugb @ _Ueb) / _dim_b
assert np.isclose(1.0 - float(np.real(_Lb)), (1.0 / 32.0) * _C2_b * (_Tb**4), rtol=1e-4) and abs(float(np.imag(_Lb))) < 1e-14

v_b_z = abs(me_b[2] - mg_b[2])
print(f"Site 2 Line b longitudinal differential moment |m_e,z - m_g,z| = {v_b_z/MU_N:.5f} mu_N")
print(f"Pristine O_h high-field model (N_in={N_in}, R=9.6 A, Gaussian bath; 4x4 CCE-2 verified to <1e-12):")
hf_m2_unit, hf_tau = {}, {}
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
    d_jk = PREF_FF / (rp**3) * (1.0 - 3.0 * c_jk**2)
    C2_unit = (1.0 / 32.0) * float(np.sum((d_jk**2) * (Aj_in[iu] - Aj_in[ju])**2))
    tau_f = math.sqrt(M2_unit / C2_unit)
    hf_tau[dlab] = tau_f
    M2 = M2_unit * (v_b_z / MU_N)**2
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
    A_vec = Aj_in * (v_b_z / MU_N)
    sub_p = rp <= 7.0e-10
    wx_p = 0.5 * d_jk[sub_p]; wz_p = 0.5 * (A_vec[iu[sub_p]] - A_vec[ju[sub_p]])
    w_p = np.sqrt(wx_p**2 + wz_p**2)
    def cce2_echo(T):
        s4 = np.sin(0.25 * w_p * T)**4
        num = np.where(w_p > 1e-12, 4.0 * (wx_p**2) * (wz_p**2) / np.where(w_p > 1e-12, w_p**4, 1.0), 0.0)
        return float(np.prod(np.maximum(1.0 - num * s4, 1e-30)))
    C2_sub = (1.0 / 32.0) * float(np.sum((d_jk[sub_p]**2) * (A_vec[iu[sub_p]] - A_vec[ju[sub_p]])**2))
    assert np.isclose(-math.log(cce2_echo(1e-6)), (1.0 / 32.0) * C2_sub * (1e-6)**4, rtol=1e-3)
    tc_hi = 1e-4
    while cce2_echo(tc_hi) > math.exp(-1.0) and tc_hi < 0.05:
        tc_hi *= 1.5
    T2_cce2 = brentq(lambda t: cce2_echo(t) - math.exp(-1.0), 1e-6, tc_hi, rtol=1e-3)
    print(f"  B0 || {dlab}: sqrt(M2)/2pi={math.sqrt(M2)/(2*np.pi):5.0f} Hz, tau_flip={tau_f*1e6:5.1f} us, kappa={kappa:.3f} | "
          f"FID={T2_c[0]*1e3:.3f} ms, Echo(cum)={T2_c[1]*1e3:.3f} ms, Echo(CCE2)={T2_cce2*1e3:.3f} ms | "
          f"CPMG-4={T2_c[4]*1e3:.3f} ms, CPMG-16={T2_c[16]*1e3:.3f} ms, CPMG-64={T2_c[64]*1e3:.3f} ms")

# VUV M1 Rabi frequency & optical CPMG threshold (optimal circular vs linear y-pol on Line b)
br_line_b = m_exp_rates["b (5/2->3/2)"][2] / 0.5  # 0.6550 (matches 4*sv_max^2 = 0.6537 for optimal circular pol to 0.2%)
A_branch_b = br_line_b / tau_c_use
I_for_1Hz = ((2.0 * np.pi)**2) * (2.0 * np.pi * H_PLANCK * C_LIGHT * N_CAF2_VUV**2) / (3.0 * LAM_VAC**3 * A_branch_b)
I_10uW_50um = 2.0 * 10e-6 / (np.pi * (50e-6)**2)
f_rabi_10uW = math.sqrt(I_10uW_50um / I_for_1Hz)
I_50kHz = I_for_1Hz * (50e3)**2
s_by_lin = m_exp_rates["b (5/2->3/2)"][0]["y"][0]
I_50kHz_liny = I_50kHz * (br_line_b / (2.0 * s_by_lin))
print(f"VUV M1 optical CPMG check (148.38 nm, n=1.585, tau=630 s, Line b M1 BR={br_line_b:.4f}, optimal circ. pol.):")
print(f"  10 uW CW at w0=50 um (I={I_10uW_50um*1e-4:.3f} W/cm^2) => f_Rabi = {f_rabi_10uW:.1f} Hz (t_pi = {0.5/f_rabi_10uW*1e3:.1f} ms)")
print(f"  Optical CPMG threshold (t_pi=10 us < tau_flip, f_Rabi=50 kHz): I = {I_50kHz*1e-4:.2e} W/cm^2 (linear y-pol: {I_50kHz_liny*1e-4:.2e} W/cm^2; infeasible CW)")
assert I_50kHz * 1e-4 > 2e6


# =============================================================================
# SECTION 4: TRANSVERSE-FIELD QUENCHING & 3D ZEFOZ ACROSS SITE 2 PROXIES
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 4: TRANSVERSE QUENCHING & 3D ZEFOZ (INTRINSIC + PROXY RANGES)")
print("=" * 78)

Ixg, Iyg, Izg = spin_ops(I_G)
Ixe, Iye, Ize = spin_ops(I_E)


def diag_site2(Bvec, mu_g_val=MU_G, mu_e_val=MU_E, qvg_hz=QV_G_150_HZ, qve_hz=QV_E_150_HZ, eta=ETA_S2_150):
    Bx, By, Bz = Bvec
    HgQ = (qvg_hz / (4.0 * I_G * (2.0 * I_G - 1.0))) * (3.0*Izg@Izg - I_G*(I_G+1)*np.eye(6) + eta*(Ixg@Ixg - Iyg@Iyg))
    HeQ = (qve_hz / (4.0 * I_E * (2.0 * I_E - 1.0))) * (3.0*Ize@Ize - I_E*(I_E+1)*np.eye(4) + eta*(Ixe@Ixe - Iye@Iye))
    Hg = HgQ - (mu_g_val / (I_G * H_PLANCK)) * (Bx*Ixg + By*Iyg + Bz*Izg)
    He = HeQ - (mu_e_val / (I_E * H_PLANCK)) * (Bx*Ixe + By*Iye + Bz*Ize)
    eg, Ug = eigh(Hg); ee, Ue = eigh(He)
    return eg, Ug, ee, Ue


def transition_props(Bvec, ig, ie, mu_g_val=MU_G, mu_e_val=MU_E, qvg_hz=QV_G_150_HZ, qve_hz=QV_E_150_HZ, eta=ETA_S2_150):
    h = 2e-4
    eg0, Ug0, ee0, Ue0 = diag_site2(Bvec, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)
    nu0 = ee0[ie] - eg0[ig]
    s_xyz = [float(abs(Ue0[:, ie].conj() @ T @ Ug0[:, ig])**2) for T in (Tx, Ty, Tz)]
    fZg = abs(eg0[ig] - eg0[ig ^ 1]); fZe = abs(ee0[ie] - ee0[ie ^ 1])
    mu_op_g = [(mu_g_val / (I_G * H_PLANCK)) * op for op in (Ixg, Iyg, Izg)]
    mu_op_e = [(mu_e_val / (I_E * H_PLANCK)) * op for op in (Ixe, Iye, Ize)]
    grad = np.array([-float(np.real(Ue0[:, ie].conj() @ mu_op_e[a] @ Ue0[:, ie]))
                     + float(np.real(Ug0[:, ig].conj() @ mu_op_g[a] @ Ug0[:, ig])) for a in range(3)])
    B0 = np.array(Bvec, dtype=float)
    Hess = np.zeros((3, 3))
    for a in range(3):
        ea = np.zeros(3); ea[a] = h
        egp, _, eep, _ = diag_site2(B0 + ea, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)
        egm, _, eem, _ = diag_site2(B0 - ea, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)
        Hess[a, a] = ((eep[ie] - egp[ig]) - 2.0 * nu0 + (eem[ie] - egm[ig])) / (h**2)
        for b in range(a + 1, 3):
            eb = np.zeros(3); eb[b] = h
            egpp, _, epp, _ = diag_site2(B0 + ea + eb, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)
            egpm, _, epm, _ = diag_site2(B0 + ea - eb, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)
            egmp, _, emp, _ = diag_site2(B0 - ea + eb, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)
            egmm, _, emm, _ = diag_site2(B0 - ea - eb, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)
            Hess[a, b] = Hess[b, a] = ((epp[ie]-egpp[ig]) - (epm[ie]-egpm[ig]) - (emp[ie]-egmp[ig]) + (emm[ie]-egmm[ig])) / (4.0*h**2)
    return nu0, grad, Hess, sum(s_xyz), s_xyz, fZg, fZe


# 4.1 EFG-frame-intrinsic nuclear spin-Hamiltonian results (100% independent of lattice proxy!)
def find_zefoz(mu_g_val=MU_G, mu_e_val=MU_E, qvg_hz=QV_G_150_HZ, qve_hz=QV_E_150_HZ, eta=ETA_S2_150, ig=0, ie=2):
    return brentq(lambda Bx: transition_props([Bx, 0.0, 0.0], ig, ie, mu_g_val, mu_e_val, qvg_hz, qve_hz, eta)[1][0], 1e-4, 1.5, xtol=1e-8)


B_zefoz = find_zefoz(MU_G, MU_E)
_, gr_z, Hess_z, s_z, s_z_xyz, fZg_z, fZe_z = transition_props([B_zefoz, 0.0, 0.0], 0, 2)
B_z_corners = [find_zefoz((MU_G_N + sg*SIG_MU_G_N)*MU_N, (MU_E_N + se*SIG_MU_E_N)*MU_N) for sg in (-1, 1) for se in (-1, 1)]
dB_qvg = (find_zefoz(qvg_hz=(339.258 + 0.007)*CONV_EB_VA2_TO_HZ) - B_zefoz) * 1e6
dB_qve = (find_zefoz(qve_hz=(193.387 + 0.005)*CONV_EB_VA2_TO_HZ) - B_zefoz) * 1e6
dB_eta = (find_zefoz(eta=ETA_S2_150 + 0.00005) - B_zefoz) * 1e3
r_crit_150 = brentq(lambda r: transition_props([1e-5, 0.0, 0.0], 0, 2, MU_N, -r*MU_N)[1][0], 0.5, 2.0)
B_zefoz_293_p = find_zefoz(qvg_hz=335.331*CONV_EB_VA2_TO_HZ, qve_hz=191.140*CONV_EB_VA2_TO_HZ, eta=ETA_S2_293, ig=1, ie=3)
# Debye T^4 extrapolation of Higgins et al. (2409.11590 Table 1) EFG constants from 150/229/293 K to 4 K
def _fdeb4_T(T_val):
    I3v, _ = quad(lambda x: x**3 / (math.exp(x) - 1.0) if x > 1e-6 else x**2, 0.0, min(THETA_D_CAF2 / T_val, 200.0))
    return (T_val / THETA_D_CAF2)**4 * I3v
_f_pts = np.array([_fdeb4_T(150.0), _fdeb4_T(229.0), _fdeb4_T(293.0)])
_f4 = _fdeb4_T(4.0)
QVG_4K = float(np.polyval(np.polyfit(_f_pts, [339.258, 337.320, 335.331], 1), _f4))
QVE_4K = float(np.polyval(np.polyfit(_f_pts, [193.387, 192.282, 191.140], 1), _f4))
ETA_4K = float(np.polyval(np.polyfit(_f_pts, [0.59163, 0.58067, 0.57184], 1), _f4))
B_zefoz_4K = find_zefoz(qvg_hz=QVG_4K*CONV_EB_VA2_TO_HZ, qve_hz=QVE_4K*CONV_EB_VA2_TO_HZ, eta=ETA_4K, ig=0, ie=2)
_, _, Hess_z_4K, _, _, _, _ = transition_props([B_zefoz_4K, 0.0, 0.0], 0, 2, qvg_hz=QVG_4K*CONV_EB_VA2_TO_HZ, qve_hz=QVE_4K*CONV_EB_VA2_TO_HZ, eta=ETA_4K)
f_F_zefoz = GAMMA_F * B_zefoz / (2.0 * np.pi)
ac_zeeman_supp = (max(fZg_z, fZe_z) / f_F_zefoz)**2
B_zefoz_b = brentq(lambda Bz: transition_props([0.0, 0.0, Bz], 4, 2)[1][2], 1.0, 8.0, xtol=1e-7)
_, _, _, s_zb, _, _, _ = transition_props([0.0, 0.0, B_zefoz_b], 4, 2)

print("4.1 EFG-frame-intrinsic Site 2 nuclear spin-Hamiltonian results (direct diagonalization from measured Q*Vzz, eta, mu_g, mu_e):")
for B_T in (0.05, 0.25, 0.50, 1.00):
    _, g0, _, s0, _, fZg0, fZe0 = transition_props([0.0, B_T, 0.0], 4, 2)
    _, g1, _, s1, _, _, _ = transition_props([0.0, B_T, 0.0], 4, 3)
    v0 = float(np.linalg.norm(g0 * H_PLANCK)) / MU_N
    v1 = float(np.linalg.norm(g1 * H_PLANCK)) / MU_N
    f_exp = math.exp(-0.5 * (2.0 * np.pi * fZg0 * 15e-6)**2)
    print(f"  Line b B0={B_T:4.2f}T || y_EFG: fZg={fZg0*1e-3:5.1f} kHz, fZe={fZe0*1e-3:5.1f} kHz (T1 supp={f_exp:.1e}) | "
          f"br0: |v|={v0:.4f} mu_N (s={s0:.4f}) | br1: |v|={v1:.4f} mu_N (s={s1:.4f})")
    if abs(B_T - 0.50) < 1e-6:
        v0_50_diag = v0

_, gr_cy, _, s_cy, _, fZg_c, _ = transition_props([0.0, 0.25, 0.0], 0, 0)
_, gr_ax, _, s_ax, _, fZg_a, _ = transition_props([0.25, 0.0, 0.0], 2, 0)
print(f"  Line c (B0=0.25T || y_EFG): |v|={np.linalg.norm(gr_cy*H_PLANCK)/MU_N:.4f} mu_N (s={s_cy:.4f}, fZg={fZg_c*1e-3:.0f} kHz)")
print(f"  Line a (B0=0.25T || x_EFG): |v|={np.linalg.norm(gr_ax*H_PLANCK)/MU_N:.4f} mu_N (s={s_ax:.4f}, fZg={fZg_a*1e-3:.0f} kHz)")
print(f"  3D ZEFOZ Line e (ig=0->ie=2, B0 || x_EFG, 150K EFG): B0* = {B_zefoz:.4f} T (1-sig moment box [{min(B_z_corners):.3f}, {max(B_z_corners):.3f}] T)")
print(f"    |grad nu_e(B0*)| = {np.linalg.norm(gr_z):.2e} Hz/T | K_diag = ({Hess_z[0,0]*1e-3:+.2f}, {Hess_z[1,1]*1e-3:+.1f}, {Hess_z[2,2]*1e-3:+.1f}) kHz/T^2")
print(f"    s = {s_z:.5f} (100% x-pol), fZg = {fZg_z*1e-3:.1f} kHz, fZe = {fZe_z*1e-3:.1f} kHz, f_F = {f_F_zefoz*1e-6:.2f} MHz (AC-Zeeman <= {ac_zeeman_supp:.1e})")
print(f"    EFG sensitivity (+1sig QVg/QVe/eta): {dB_qvg:+.1f} uT / {dB_qve:+.1f} uT / {dB_eta:+.2f} mT | partner transfer below r_crit={r_crit_150:.4f} (293K br 1->3: B0*={B_zefoz_293_p:.4f} T)")
print(f"    4K Debye-T^4 EFG extrap (eta={ETA_4K:.4f}): B0*={B_zefoz_4K:.4f} T, K_diag=({Hess_z_4K[0,0]*1e-3:+.2f}, {Hess_z_4K[1,1]*1e-3:+.1f}, {Hess_z_4K[2,2]*1e-3:+.1f}) kHz/T^2 (2.4x smaller K_trans^2)")
print(f"    High-field scan note: weak Line b (4->2, B0||z) ZEFOZ at B0*={B_zefoz_b:.2f} T (s={s_zb:.2e})")
assert np.linalg.norm(gr_z) < 1e-2 and 0.35 < B_zefoz < 0.45 and 0.55 < B_zefoz_4K < 0.68 and 0.25 < B_zefoz_293_p < 0.32

# Unit test of spin-1/2 quadratic operator M2_quad and C2_quad formulas against 4-spin dense matrix commutators
_rng4 = np.random.default_rng(7); _dim4 = 16; _idx4 = np.arange(_dim4)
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
assert np.isclose(_M2q_dense, _M2q_form, rtol=1e-13) and np.isclose(_C2q_dense, _C2q_form, rtol=1e-13)


# 4.2 Finite-field 19F second-cumulant proxy survey across ALL THREE Site 2 assignments & symmetry frames
def make_hf_proxy(gkey):
    pts, d = build_fluorite_f_lattice(14.0, gkey)
    pts_in = pts[d <= 9.6e-10]
    n_all = pts / d[:, None]
    dr = pts_in[:, None, :] - pts_in[None, :, :]
    rjk = np.linalg.norm(dr, axis=2)
    iu, ju = np.triu_indices(len(pts_in), k=1)
    rp = rjk[iu, ju]; drp = dr[iu, ju]

    def fwhm_vec(b_c, v_c):
        nb = n_all @ b_c; nv = n_all @ v_c; bv = float(b_c @ v_c)
        Aj = (MU_0_OVER_4PI * GAMMA_F / d**3) * (3.0 * nb * nv - bv)
        M2 = 0.25 * float(np.sum(Aj**2))
        Aj_i = Aj[:len(pts_in)]
        cjk = (drp @ b_c) / rp
        djk = PREF_FF / rp**3 * (1.0 - 3.0 * cjk**2)
        C2 = (1.0 / 32.0) * float(np.sum((djk**2) * (Aj_i[iu] - Aj_i[ju])**2))
        tau = math.sqrt(M2 / C2)
        return (ALPHA_GAU / np.pi) * M2 * tau, tau

    def line_fw(Bv_efg, ig, ie, R_efg):
        _, gr, _, _, _, _, _ = transition_props(Bv_efg, ig, ie)
        v_efg = gr * H_PLANCK
        b_efg = np.array(Bv_efg, float); b_efg /= np.linalg.norm(b_efg)
        return fwhm_vec(R_efg @ b_efg, R_efg @ v_efg)[0]

    def zefoz_quad(R_efg):
        ex, ey, ez = R_efg[:, 0], R_efg[:, 1], R_efg[:, 2]
        nx, ny, nz = n_all @ ex, n_all @ ey, n_all @ ez
        c = np.stack([(PREF_B / d**3) * (3.0*nx*nx - 1.0),
                      (PREF_B / d**3) * (3.0*ny*nx),
                      (PREF_B / d**3) * (3.0*nz*nx)], axis=1)
        R = 0.25 * (c.T @ c); wK = 2.0 * np.pi * np.diag(Hess_z)
        Qjj = np.sum(wK[None, :] * (c**2), axis=1)
        M2q = 0.5 * float(np.sum(np.outer(wK, wK) * (R**2))) - (1.0 / 32.0) * float(np.sum(Qjj**2))
        c_in = c[:len(pts_in)]; cjk = (drp @ ex) / rp; djk = PREF_FF / rp**3 * (1.0 - 3.0*cjk**2)
        Qm = (c_in * wK[None, :]) @ c_in.T; dQ = Qm[iu, :] - Qm[ju, :]
        pidx = np.arange(len(iu)); dQ[pidx, iu] = 0.0; dQ[pidx, ju] = 0.0
        C2q = (1.0 / 128.0) * float(np.sum((djk**2) * np.sum(dQ**2, axis=1)))
        tauq = math.sqrt(M2q / C2q)
        return (ALPHA_GAU / np.pi) * M2q * tauq, tauq

    return fwhm_vec, line_fw, zefoz_quad


# Parallel K_hf comparison (pristine O_h vs Monomer 2607.12202 vs D211)
K_hf_oh = {dlab: (ALPHA_GAU / np.pi) * hf_m2_unit[dlab] * hf_tau[dlab] for dlab in ("[100]", "[110]", "[111]")}
fvec_m, lfw_m, zq_m = make_hf_proxy("M_2607_expcage")
fvec_m90, lfw_m90, zq_m90 = make_hf_proxy("M_2607_90deg_exp")
fvec_mu, lfw_mu, zq_mu = make_hf_proxy("M_2607_unexp")
fvec_m90u, lfw_m90u, zq_m90u = make_hf_proxy("M_2607_90deg_unexp")
fvec_leg, lfw_leg, zq_leg = make_hf_proxy("M_2610_TableS8")
fvec_d, lfw_d, zq_d = make_hf_proxy("D211_proxy")
fvec_d2, lfw_d2, zq_d2 = make_hf_proxy("D211_proxy_t25")
fvec_oh, lfw_oh, zq_oh = make_hf_proxy("pristine_Oh")

K_m_010 = fvec_m(np.array([0., 1., 0.]), np.array([0., 1., 0.]) * MU_N)[0]
K_m_001 = fvec_m(u_001, u_001 * MU_N)[0]
K_m_110 = fvec_m(u_110, u_110 * MU_N)[0]
K_d_100 = fvec_d(u_100, u_100 * MU_N)[0]
K_d_01m1 = fvec_d(u_01m1, u_01m1 * MU_N)[0]
print("\n4.2 High-field parallel K_hf = FWHM_19F / (v_eff/mu_N)^2 [Hz/mu_N^2] (structural-proxy estimates):")
print(f"  Pristine O_h:          [100]={K_hf_oh['[100]']:.0f}, [110]={K_hf_oh['[110]']:.0f}, [111]={K_hf_oh['[111]']:.0f}")
print(f"  Monomer 2607.12202:    [010]={K_m_010:.0f} ({K_m_010/K_hf_oh['[100]']:.1f}x vs pristine [100]), [001]={K_m_001:.0f}, [110]={K_m_110:.0f}")
print(f"  Dimer D211 2612.12630: [100]={K_d_100:.0f} ({K_d_100/K_hf_oh['[100]']:.1f}x vs pristine [100]), [01-1]={K_d_01m1:.0f}")

print("\n4.3 Finite-field 19F second-cumulant proxy brackets across Site 2 assignments & symmetry-allowed EFG frames:")
hf_ranges = {}


def summarize_hf_assignment(akey, label, lfw, zq, frames_dict, calc_tols=False):
    rows = []
    for fname, Rf in frames_dict.items():
        fbz = lfw([0.0, 0.0, 0.25], 4, 3, Rf)
        fby = lfw([0.0, 0.50, 0.0], 4, 2, Rf)
        fcy = lfw([0.0, 0.25, 0.0], 0, 0, Rf)
        fax = lfw([0.25, 0.0, 0.0], 2, 0, Rf)
        fz, tq = zq(Rf)
        tol_b = tol_z = fc15 = fb107 = None
        if calc_tols:
            tol_b = brentq(lambda d: lfw([0.0, 0.50*math.cos(math.radians(d)), 0.50*math.sin(math.radians(d))], 4, 2, Rf) - 2.0*fby, 0.0, 2.0)
            tol_z = brentq(lambda d: lfw([B_zefoz*math.cos(math.radians(d)), 0.0, B_zefoz*math.sin(math.radians(d))], 0, 2, Rf) - 1.0, 0.0, 3.0)
            fc15  = lfw([0.0, 0.25*math.cos(math.radians(15.0)), 0.25*math.sin(math.radians(15.0))], 0, 0, Rf)
            fb107 = lfw([0.0, 0.50*math.cos(math.radians(10.7)), 0.50*math.sin(math.radians(10.7))], 4, 2, Rf)
        rows.append((fname, fbz, fby, fcy, fax, fz*1e3, tq*1e6, tol_b, tol_z, fc15, fb107))
    rng_fn = lambda col: (min(r[col] for r in rows), max(r[col] for r in rows))
    b_z, b_y, c_y, a_x, z_q = rng_fn(1), rng_fn(2), rng_fn(3), rng_fn(4), rng_fn(5)
    print(f"  {label:38s}: b(B||z)={b_z[0]:5.0f}--{b_z[1]:4.0f} Hz | b(B||y)={b_y[0]:4.2f}--{b_y[1]:5.2f} Hz | "
          f"c(B||y)={c_y[0]:.2f}--{c_y[1]:.2f} Hz | a(B||x)={a_x[0]:.2f}--{a_x[1]:.2f} Hz | ZEFOZ={z_q[0]:.2f}--{z_q[1]:.2f} mHz")
    if calc_tols:
        tb, tz, c15, b107 = rng_fn(7), rng_fn(8), rng_fn(9), rng_fn(10)
        print(f"    -> 3D proxy tolerances: Line b 2x-FWHM tol={tb[0]:.2f}--{tb[1]:.2f} deg (10.7deg={b107[0]:.1f}--{b107[1]:.1f} Hz) | "
              f"Line c(15deg)={c15[0]:.2f}--{c15[1]:.2f} Hz | ZEFOZ<1Hz tol={tz[0]:.2f}--{tz[1]:.2f} deg")
    hf_ranges[akey] = (b_z, b_y, c_y, a_x, z_q, rows)


summarize_hf_assignment("M_2607_exp",    "A1. Monomer 2607.12202 (exp cage, 6f)", lfw_m,    zq_m,    R_C2V_PERMS, calc_tols=True)
summarize_hf_assignment("M_2607_unexp",  "A2. Monomer 2607.12202 (unexp, 6f)",    lfw_mu,   zq_mu,   R_C2V_PERMS)
summarize_hf_assignment("M_90deg_exp",   "A3. Angle test 90deg (exp cage, 6f)",   lfw_m90,  zq_m90,  R_C2V_PERMS)
summarize_hf_assignment("M_90deg_unexp", "A4. Angle test 90deg (unexp, 6f)",      lfw_m90u, zq_m90u, R_C2V_PERMS)
summarize_hf_assignment("M_legacy",      "A5. Legacy 2610.39288 S8 (70.8deg)",    lfw_leg,  zq_leg,  {"z=[001],y=[110]": R_C2V_PERMS["z=[001],y=[110]"]})
summarize_hf_assignment("D211",          "B1. Dimer D211 2612.12630 (4 C2/m f)",  lfw_d,    zq_d,    R_D211_FRAMES, calc_tols=True)
summarize_hf_assignment("D211_t25",      "B2. Dimer D211 triad check (r=2.35)",   lfw_d2,   zq_d2,   R_D211_FRAMES)
summarize_hf_assignment("Bare_Oh",       "C.  Bare lattice proxy (O_h, 3f)",      lfw_oh,   zq_oh,   {"Cubic": R_CUB, "z=[001],y=[110]": R_C2V_PERMS["z=[001],y=[110]"], "z=[110],y=[001]": R_C2V_PERMS["z=[110],y=[001]"]})

# Explicit angle-sensitivity diagnostic requested by reviewer (71.52 deg -> 90 deg at fixed r=2.296 A, z=[001], y=[110]):
_zf_71 = zf_proxy_summary["M_2607_unexp"][2][0][1]
_zf_90 = zf_proxy_summary["M_2607_90deg_unexp"][2][0][1]
_hf_71 = hf_ranges["M_2607_unexp"][5][0]
_hf_90 = hf_ranges["M_90deg_unexp"][5][0]
print("\n4.4 Explicit angle-sensitivity test (71.52 deg -> 90 deg at fixed r=2.296 A, z=[001], y=[110]):")
print(f"  Zero-field Line b: {_zf_71:.1f} -> {_zf_90:.1f} Hz ({(_zf_90/_zf_71 - 1)*100:+.1f}%) | "
      f"b(B||z): {_hf_71[1]:.1f} -> {_hf_90[1]:.1f} Hz ({(_hf_90[1]/_hf_71[1] - 1)*100:+.1f}%) | "
      f"b(B||y): {_hf_71[2]:.2f} -> {_hf_90[2]:.2f} Hz ({(_hf_90[2]/_hf_71[2] - 1)*100:+.1f}%) | "
      f"ZEFOZ: {_hf_71[5]:.2f} -> {_hf_90[5]:.2f} mHz ({(_hf_90[5]/_hf_71[5] - 1)*100:+.1f}%)")

# Isotropic full-field upper estimate on ZEFOZ quadratic 19F FWHM
B2_d211_0 = zf_proxy_summary["D211_proxy"][4][1]
M2_quad_hi = 0.5 * float(np.sum((2.0 * np.pi * np.diag(Hess_z))**2 * (B2_d211_0**2)))
fwhm_zefoz_hi = (ALPHA_GAU / np.pi) * M2_quad_hi * (30e-6 / math.sqrt(2.0))
print(f"  Isotropic full-field upper estimate on Line e ZEFOZ quadratic 19F FWHM: {fwhm_zefoz_hi*1e3:.2f} mHz (T2 = {1.0/(np.pi*fwhm_zefoz_hi):.1f} s)")
assert fwhm_zefoz_hi < 0.025


# =============================================================================
# SECTION 5: 229Th-229Th INTRA-DIMER & INTER-DOPANT DIPOLAR BROADENING
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 5: 229Th-229Th INTRA-DIMER & INTER-DOPANT MAGNETIC DIPOLAR BROADENING")
print("=" * 78)

mg_all = [(MU_G / I_G) * d[2] for d in dbl_g_s2]
mp2_axes = np.mean([mv**2 for mv in mg_all], axis=0)
mb_abs_axes = np.mean([np.abs(mv) for mv in mg_all], axis=0)
v_b_y50 = v0_50_diag * MU_N

print("Assignment A (Monomer 2607.12202): intra-dimer Th-Th dipolar splitting = 0 Hz (isolated monomer).")
print("Assignment B (Dimer D211 2612.12630, d=6.37 A along [211]):")
r_hat_211 = np.array([2.0, 1.0, 1.0]) / math.sqrt(6.0)
dm_d211 = 6.37e-10
d211_th_z, d211_th_y = [], []
for fname, Rf in R_D211_FRAMES.items():
    n_efg = Rf.T @ r_hat_211
    T_ab = (MU_0_OVER_4PI / dm_d211**3) * (3.0 * np.outer(n_efg, n_efg) - np.eye(3))
    df_z = v_b_z * math.sqrt(float(np.sum((T_ab[2, :]**2) * mp2_axes))) / H_PLANCK
    df_y = v_b_y50 * abs(T_ab[1, 1]) * math.sqrt(mp2_axes[1]) / H_PLANCK
    d211_th_z.append(df_z); d211_th_y.append(df_y)
print(f"  [211]-direction bond vector across 4 C2/m EFG frames: B0=0 Line b = {min(d211_th_z):.2f}--{max(d211_th_z):.2f} Hz | "
      f"B0||y (0.5T) Line b = {min(d211_th_y):.3f}--{max(d211_th_y):.3f} Hz | Line e ZEFOZ = 0 Hz (1st order)")
print("  Orientation-averaged rms splittings (2612.12630 distances; max aligned <= sqrt(5)x):")
for sname, d_A in [("Site 2 (D_211, 6.37 A)", 6.37), ("Site 4 (D_200, 5.10 A)", 5.10), ("Site 3 (D_01, 4.00 A)", 4.00)]:
    dm = d_A * 1e-10
    Bz_rms = (MU_0_OVER_4PI / dm**3) * math.sqrt(0.8 * mp2_axes[2] + 0.6 * (mp2_axes[0] + mp2_axes[1]))
    By_rms = (MU_0_OVER_4PI / dm**3) * math.sqrt(0.8 * mp2_axes[1])
    print(f"    {sname:24s}: B0=0 Line b = {v_b_z*Bz_rms/H_PLANCK:6.3f} Hz | B0||y (0.5T) = {v_b_y50*By_rms/H_PLANCK:6.4f} Hz | ZEFOZ = 0 Hz")

pref_aw = (8.0 * np.pi / (9.0 * math.sqrt(3.0))) * MU_0_OVER_4PI / HBAR
print("Statistical inter-dopant Anderson-Weiss dipolar FWHM (applies to both monomer & dimer):")
for n_cm3 in (1e17, 1e18, 4e18):
    nm3 = n_cm3 * 1e6
    print(f"  n_Th = {n_cm3:.0e} cm^-3: Line b (B0||z) = {pref_aw*nm3*v_b_z*mb_abs_axes[2]*1e3:5.2f} mHz | "
          f"Line b (B0||y) = {pref_aw*nm3*v_b_y50*mb_abs_axes[1]*1e3:5.3f} mHz")


# =============================================================================
# SECTION 6: PHONON HOMOGENEOUS BROADENING BUDGET & SITE-1 HOPPING FREEZE-OUT
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 6: PHONON MODEL ESTIMATES (SOD, RAMAN, T_1Q) & SITE-1 HOPPING")
print("=" * 78)


def debye_Jn(u, n):
    if u < 1e-6:
        return u**(n - 1) / (n - 1)
    val, _ = quad(lambda x: (x**n)/(4.0*math.sinh(0.5*x)**2) if x > 1e-5 else x**(n-2)*(1-x**2/12.0), 0.0, min(u, 250.0), limit=200)
    return val


assert np.isclose(debye_Jn(200.0, 6), 16.0 * np.pi**6 / 21.0, rtol=1e-7)
assert np.isclose(debye_Jn(200.0, 4), 4.0 * np.pi**4 / 15.0, rtol=1e-7)

LAM_CA = M_TH / M_CA - 1.0
Y_RES = 1.0 / math.sqrt(3.0 * LAM_CA)
def g_deb(y): return 3.0 * y**2
def g_th(y):
    if y <= 0.0 or y >= 1.0:
        return 0.0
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
    f_deb = sod_fwhm(T, g_deb); f_th = sod_fwhm(T, g_th, Y_RES)
    print(f"  T={T:5.1f} K: Kazakov static={kaz_sod_slope*T:6.2f} Hz | Debye={f_deb:.2e} Hz | Th/Ca defect={f_th:.2e} Hz (narrowing {kaz_sod_slope*T/f_th:.2e}x)")
assert sod_fwhm(293.0, g_th, Y_RES) < 1.5e-7


def site2_line_freqs_kHz(QVg, QVe, eta, iso_kHz):
    Hg = (QVg*CONV_EB_VA2_TO_HZ/(4*I_G*(2*I_G-1)))*(3*Izg@Izg - I_G*(I_G+1)*np.eye(6) + eta*(Ixg@Ixg - Iyg@Iyg))
    He = (QVe*CONV_EB_VA2_TO_HZ/(4*I_E*(2*I_E-1)))*(3*Ize@Ize - I_E*(I_E+1)*np.eye(4) + eta*(Ixe@Ixe - Iye@Iye))
    eg = eigh(Hg)[0][::2] * 1e-3; ee = eigh(He)[0][::2] * 1e-3
    return {"a": ee[0]-eg[1]+iso_kHz, "b": ee[1]-eg[2]+iso_kHz, "c": ee[0]-eg[0]+iso_kHz, "d": ee[1]-eg[1]+iso_kHz, "e": ee[1]-eg[0]+iso_kHz}


f_150 = site2_line_freqs_kHz(339.258, 193.387, 0.59163, 0.0)
f_229 = site2_line_freqs_kHz(337.320, 192.282, 0.58067, -409.0)
f_293 = site2_line_freqs_kHz(335.331, 191.140, 0.57184, -776.0)  # 2409.11590 Table 1: 191.140(5)
S_c_260 = abs((f_293["c"] - f_229["c"]) / 64.0) * 1e3
S_e_260 = abs((f_293["e"] - f_229["e"]) / 64.0) * 1e3
S_b_ch = 15.0e3

ruby_pred = (2.0 * np.pi * 400.0**2) / (3.0 * 530.0)
assert abs(ruby_pred - 544.0) / 544.0 < 0.20

f_D_caf2 = OMEGA_D_CAF2 / (2.0 * np.pi)
F4_260 = (260.0 / THETA_D_CAF2)**3 * debye_Jn(THETA_D_CAF2 / 260.0, 4)
def raman_pure_bound(T, S_T_hzK, heavy_enh=1.0):
    F6 = (T / THETA_D_CAF2)**7 * debye_Jn(THETA_D_CAF2 / T, 6)
    return heavy_enh * (2.0 * np.pi * S_T_hzK**2 * THETA_D_CAF2**2 / f_D_caf2) * F6 / (F4_260**2)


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

ratio_eg_Q = (((2*I_E+3)/(I_E**2*(2*I_E-1))) * Q_E_EB**2) / (((2*I_G+3)/(I_G**2*(2*I_G-1))) * Q_G_EB**2)
print(f"\n6.2-6.3 Phonon Broadening Budget vs T (V_lig=55 V/A^2=V_zz/2; S_c(260K)={S_c_260*1e-3:.1f}, S_e(260K)={S_e_260*1e-3:.1f} kHz/K):")
print(f"  {'T(K)':>5s} | {'eta_d':>6s} | {'Ram b<=':>9s} | {'Ram e<=':>9s} | {'T1Q FWHM [lo,hi] (Hz)':>26s} | {'|dnu_e/dT|':>10s}")
t1q_cal_map = {}
for T in (4.0, 20.0, 40.0, 77.0, 150.0, 195.0, 293.0):
    boost_sod = sod_fwhm(T, g_th, Y_RES) / sod_fwhm(T, g_deb)
    eta_disp = max(1.0, boost_sod / ((1.0 + LAM_CA)**2))
    ram_b = raman_pure_bound(T, S_b_ch, eta_disp)
    ram_e = raman_pure_bound(T, S_e_260, eta_disp)
    fw_lo  = (1.0 + ratio_eg_Q) * W_vk(Q_G_EB, 55.0, I_G, RHO_CAF2, V_D_CAF2, THETA_D_CAF2, T,  75.0) * eta_disp / (2.0 * np.pi)
    fw_mid = (1.0 + ratio_eg_Q) * W_vk(Q_G_EB, 55.0, I_G, RHO_CAF2, V_D_CAF2, THETA_D_CAF2, T, 200.0) * eta_disp / (2.0 * np.pi)
    fw_hi  = (1.0 + ratio_eg_Q) * W_vk(Q_G_EB, 55.0, I_G, RHO_CAF2, V_D_CAF2, THETA_D_CAF2, T, 480.0) * eta_disp / (2.0 * np.pi)
    t1q_cal_map[T] = (fw_lo, fw_mid, fw_hi)
    slope_e = S_e_260 * ((T / THETA_D_CAF2)**3 * debye_Jn(THETA_D_CAF2 / T, 4)) / F4_260
    print(f"  {T:5.1f} | {eta_disp:5.2f}x | {ram_b:9.2e} | {ram_e:9.2e} | {fw_mid:8.2e} [{fw_lo:.1e},{fw_hi:.1e}] | {slope_e:10.2e}")

# 6.4 Site 1 (O-center) hopping freeze-out (Pimon et al. 2612.15403)
EA_O, NU_STAR_O = 0.1319, 2.6e12
def fwhm_o_slow(T): return 2.593 * NU_STAR_O * math.exp(-EA_O * E_CHARGE / (KB * T)) / np.pi
T_cross_19F = brentq(lambda T: fwhm_o_slow(T) - fwhm_s1_19f, 20.0, 130.0)
T_cross_1Hz = brentq(lambda T: fwhm_o_slow(T) - 1.0, 20.0, 130.0)
T_cross_rad = brentq(lambda T: fwhm_o_slow(T) - FWHM_RAD, 15.0, 130.0)
print(f"\n6.4 Site 1 (O-center) hopping freeze-out (Pimon et al. 2612.15403, Line b):")
print(f"  Below frozen 19F floor ({fwhm_s1_19f:.0f} Hz): T < {T_cross_19F:.1f} K | "
      f"< 1 Hz: T < {T_cross_1Hz:.1f} K | < {FWHM_RAD*1e3:.4f} mHz rad limit: T < {T_cross_rad:.1f} K")
assert 68.0 < T_cross_19F < 74.0 and 51.0 < T_cross_1Hz < 57.0


# =============================================================================
# SECTION 7: MODEL-ESTIMATED COHERENCE & QPN STABILITY RANGES (N_eff = 10^12)
# =============================================================================
print("\n" + "=" * 78)
print("SECTION 7: MODEL-ESTIMATED COHERENCE & QPN STABILITY RANGES (N_eff = 10^12)")
print("=" * 78)

N_EFF = 1.0e12
m_by_lo, m_by_hi = hf_ranges["M_2607_exp"][1]
d_by_lo, d_by_hi = hf_ranges["D211"][1]
m_cy_lo, m_cy_hi = hf_ranges["M_2607_exp"][2]
d_cy_lo, d_cy_hi = hf_ranges["D211"][2]
m_zq_lo, m_zq_hi = hf_ranges["M_2607_exp"][4][0]*1e-3, hf_ranges["M_2607_exp"][4][1]*1e-3
d_zq_lo, d_zq_hi = hf_ranges["D211"][4][0]*1e-3,       hf_ranges["D211"][4][1]*1e-3


def qpn_metrics(fw_lo, fw_hi):
    # Narrower FWHM -> longer T2 -> lower QPN!
    T2_lo, T2_hi = 1.0 / (np.pi * fw_hi), 1.0 / (np.pi * fw_lo)
    s_lo = math.sqrt(2.0 * math.e) / (OMEGA_0 * math.sqrt(N_EFF * T2_hi))
    s_hi = math.sqrt(2.0 * math.e) / (OMEGA_0 * math.sqrt(N_EFF * T2_lo))
    l_lo = s_lo * math.sqrt(1.0 + 10.0 / (0.5 * T2_hi))
    l_hi = s_hi * math.sqrt(1.0 + 10.0 / (0.5 * T2_lo))
    return T2_lo, T2_hi, s_lo, s_hi, l_lo, l_hi


regime_brackets = [
    ("1. Current EFG-inhom (C10 Line b, exp)",              28.6e3,                               28.6e3),
    ("2a. Zero-field Line b — Monomer 2607.12202 (6f)",     m_exp_lo + FWHM_RAD,                  m_exp_hi + FWHM_RAD),
    ("2b. Zero-field Line b — Dimer D211 2612.12630 (4f)",  d211_lo + FWHM_RAD,                   d211_hi + FWHM_RAD),
    ("3a. Transv B0||y Line b, 195K (Monomer+T1Q mid+rad)", m_by_lo + t1q_cal_map[195.0][1]+FWHM_RAD, m_by_hi + t1q_cal_map[195.0][1]+FWHM_RAD),
    ("3b. Transv B0||y Line b, 195K (D211+T1Q mid+rad)",    d_by_lo + t1q_cal_map[195.0][1]+FWHM_RAD, d_by_hi + t1q_cal_map[195.0][1]+FWHM_RAD),
    ("4a. Transv B0||y Line b, <=20K (Monomer+T1Q+rad)",    m_by_lo + t1q_cal_map[20.0][1]+FWHM_RAD,  m_by_hi + t1q_cal_map[20.0][1]+FWHM_RAD),
    ("4b. Transv B0||y Line b, <=20K (D211+T1Q+rad)",       d_by_lo + t1q_cal_map[20.0][1]+FWHM_RAD,  d_by_hi + t1q_cal_map[20.0][1]+FWHM_RAD),
    ("5a. Transv B0||y Line c, <=20K (Monomer+T1Q+rad)",    m_cy_lo + t1q_cal_map[20.0][1]+FWHM_RAD,  m_cy_hi + t1q_cal_map[20.0][1]+FWHM_RAD),
    ("5b. Transv B0||y Line c, <=20K (D211+T1Q+rad)",       d_cy_lo + t1q_cal_map[20.0][1]+FWHM_RAD,  d_cy_hi + t1q_cal_map[20.0][1]+FWHM_RAD),
    ("6a. ZEFOZ Line e 20K (Monomer+T1Q mid+rad)",          m_zq_lo + t1q_cal_map[20.0][1]+FWHM_RAD,  m_zq_hi + t1q_cal_map[20.0][1]+FWHM_RAD),
    ("6b. ZEFOZ Line e 20K (D211+T1Q mid+rad)",             d_zq_lo + t1q_cal_map[20.0][1]+FWHM_RAD,  d_zq_hi + t1q_cal_map[20.0][1]+FWHM_RAD),
    ("7a. ZEFOZ Line e 4K (Monomer 2nd-ord 19F+rad)",       m_zq_lo + FWHM_RAD,                   m_zq_hi + FWHM_RAD),
    ("7b. ZEFOZ Line e 4K (D211 2nd-ord 19F+rad)",          d_zq_lo + FWHM_RAD,                   d_zq_hi + FWHM_RAD),
    ("7c. ZEFOZ Line e 4K (iso full-field 19F+rad)",          fwhm_zefoz_hi + FWHM_RAD,             fwhm_zefoz_hi + FWHM_RAD),
    ("8.  Radiative T1 limit (2*tau_rad = 1260 s)",         FWHM_RAD,                             FWHM_RAD),
]

print(f"  {'Operating regime (model est.; #1 exp, #8 rad lim)':52s} | {'FWHM (Hz)':>17s} | {'T_2 (ms)':>17s} | {'QPN(1s) [Ramsey]':>19s} | {'QPN+10s LIQ':>19s}")
for rname, flo, fhi in regime_brackets:
    T2lo, T2hi, slo, shi, llo, lhi = qpn_metrics(flo, fhi)
    if abs(flo - fhi) < 1e-12 * max(1.0, flo):
        fstr = f"{flo:17.4g}"
        tstr = f"{T2lo*1e3:17.4g}"
        sstr = f"{slo:19.2e}"
        lstr = f"{llo:19.2e}"
    else:
        fstr = f"{flo:.3g}--{fhi:.3g}"
        tstr = f"{T2lo*1e3:.3g}--{T2hi*1e3:.3g}"
        sstr = f"{slo:.2e}--{shi:.2e}"
        lstr = f"{llo:.2e}--{lhi:.2e}"
    print(f"  {rname:52s} | {fstr:>17s} | {tstr:>17s} | {sstr:>19s} | {lstr:>19s}")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - T_START:.2f} s")
print("=" * 78)
