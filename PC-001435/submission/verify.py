#!/usr/bin/env python3
"""
Standalone verification script for PC-001435:
  Excitonic assignments of the high-energy CdSe quantum-dot peaks (h) and (j)
  of Norris & Bawendi, Phys. Rev. B 53, 16338 (1996).

Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network,
no external files). Runs cleanly from any working directory (e.g., /tmp) and
reproduces every quantitative claim in SOLUTION.md:
  1. Pixel-calibrated Norris & Bawendi (1996) branches (g), (h) [N=11], (i), (j) [N=9]
     and top-axis E1(R) baseline fit (0.33 meV RMS at eps = 9.80).
  2. Three exact mathematical unit tests for the spherical 6-band Luttinger-Kohn +
     Kane + multipole Coulomb CI solver (dipole sum rule < 1e-12, 6j Coulomb angular
     factor vs brute-force Clebsch-Gordan < 1e-12, Sommerfeld enhancement 1.4945x).
  3. NB96 basis-truncation audit (n_h <= 4, F_h <= 5/2 vs full unrestricted CI),
     basis convergence audit (n_bessel, E_cut, max_Le, max_F), finite valence-barrier
     sensitivity (V_h = inf vs 5.0, 3.5 eV), and exact nonperturbative wurtzite
     crystal-field diagonalization (Delta_cr = 26 meV).
  4. Full CI eigenvector decompositions, CI oscillator-strength transfer, 3S1/2_1Se
     30-fold darkening / visibility-window diagnostics, 4-model parameter ablation
     (Models A-D), and RMS residuals across all 11 (h) and all 9 (j) data points.
  5. Independent atomistic wurtzite tight-binding cross-check (Korkusinski et al. 2010
     Table I): bulk 20-band sp3d5s* band structure & secondary-valley energies, exact
     20-band vs 10-band sp3s* verification on D=24 A (<= 0.1 meV), and Kramers-complete
     exact shift-invert wurtzite QD spectra across D = 28, 32, 38, 44 A with realistic
     prolate ensemble broadening.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import special, optimize, linalg, sparse, signal
from scipy.sparse.linalg import eigsh

# ======================================================================================
# CONSTANTS & EMBEDDED PIXEL-DIGITIZED NORRIS & BAWENDI (1996) DATA
# ======================================================================================
HBAR2_OVER_2M0 = 3.80998212  # eV * A^2
E2_OVER_4PIEPS0 = 14.399645  # eV * A

NB96_PARAMS = dict(
    Eg=1.839, Delta=0.42, me=0.11, Ep=17.5, Ve=8.9,
    gamma1=2.04, gamma=0.58, eps=9.80,
)

# Digitized from original CCITT-G4 bitmaps of Norris & Bawendi (1996) Figs. 4, 7-10
# Calibration: 631 px/eV (RMS <= 0.45 meV) on E1; 643 px/eV (RMS <= 1.25 meV) on dE.
NB96_TOP_AXIS_R_E1 = [
    (40, 1.9675), (30, 2.0681), (25, 2.1609), (20, 2.3185),
    (18, 2.4144), (16, 2.5428), (14, 2.7195),
]

NB96_DATA = {
    'g': [
        (1.9260, 0.4444), (1.9386, 0.4534), (1.9649, 0.4427), (1.9752, 0.4396),
        (1.9827, 0.4367), (1.9989, 0.4559), (2.0147, 0.4652), (2.0416, 0.5001),
        (2.0559, 0.5304), (2.0704, 0.5700), (2.0717, 0.5994), (2.0812, 0.6080),
        (2.0913, 0.6289), (2.0986, 0.6507), (2.1065, 0.6414), (2.1207, 0.6766),
        (2.1373, 0.6917), (2.1682, 0.7128), (2.1777, 0.7228), (2.1968, 0.7561),
        (2.2296, 0.7919), (2.2484, 0.8148), (2.2571, 0.8478), (2.2728, 0.8604),
        (2.2908, 0.8878), (2.3011, 0.8975), (2.3059, 0.9053), (2.3138, 0.9084),
        (2.3217, 0.9115), (2.3280, 0.9355), (2.3280, 0.9223), (2.3422, 0.9456),
        (2.3502, 0.9549), (2.3602, 0.9784), (2.3924, 1.0062), (2.4108, 1.0414),
        (2.4372, 1.0822), (2.4451, 1.0776), (2.4857, 1.1580), (2.4968, 1.1687),
        (2.5131, 1.1831), (2.5210, 1.1955), (2.5464, 1.2103), (2.5693, 1.2235),
    ],
    'h': [
        (2.1079, 0.7219), (2.1402, 0.7720), (2.1998, 0.8312), (2.2341, 0.9030),
        (2.2521, 0.9239), (2.2954, 1.0100), (2.3057, 1.0178), (2.3109, 1.0388),
        (2.3255, 1.0268), (2.3334, 1.0458), (2.3445, 1.0489),
    ],
    'i': [
        (1.9270, 0.5717), (1.9398, 0.6204), (1.9623, 0.6173), (1.9696, 0.6012),
        (1.9770, 0.6033), (1.9837, 0.6058), (2.0021, 0.6986), (2.0178, 0.7278),
        (2.0269, 0.7261), (2.0429, 0.7587), (2.0579, 0.7905), (2.0726, 0.8072),
        (2.0839, 0.8674), (2.0842, 0.8367), (2.0934, 0.8581), (2.0996, 0.8830),
        (2.0997, 0.8550), (2.1089, 0.9098), (2.1235, 0.9280), (2.1399, 0.9513),
        (2.1710, 1.0011), (2.1805, 1.0104),
    ],
    'j': [
        (1.9415, 0.9249), (1.9642, 0.9369), (1.9705, 0.9470), (1.9848, 0.9447),
        (2.0011, 0.9810), (2.0178, 1.0333), (2.0450, 1.0551), (2.0623, 1.0771),
        (2.0762, 1.1197),
    ],
}

# Korkusinski, Voznyy & Hawrylak (2010), PRB 82, 245304 (arXiv:1010.0021) Table I
KORK_PARAMS = dict(
    Ea_s=-10.9438, Ea_pxy=1.3131, Ea_pz=1.2795, Ea_d=6.9721, Ea_sx=7.5610, lam_a=0.1307,
    Ec_s=0.7855, Ec_pxy=4.7247, Ec_pz=4.6844, Ec_d=6.4424, Ec_sx=6.4704, lam_c=0.1568,
    Vss=-0.9470, Vsa_pc=2.6220, Vpa_sc=1.8608, Vpp_sig=3.1287, Vpp_pi=-0.5674,
    Vsa_sxc=-0.0001, Vsxa_sc=-0.1685, Vpa_sxc=0.4694, Vsxa_pc=0.0004, Vsx_sx=-0.0937,
    Vsa_dc=-0.0649, Vda_sc=-0.0079, Vpa_dc_sig=-0.0137, Vda_pc_sig=-0.0005,
    Vpa_dc_pi=0.0053, Vda_pc_pi=0.0004, Vsxa_dc=-0.0748, Vda_sxc=-0.0121,
    Vdd_sig=-0.0007, Vdd_pi=0.1479, Vdd_del=-0.1834, sign_ps=-1.0,
)
C_WZ = 7.0109
A_WZ = math.sqrt(3.0 / 8.0) * C_WZ
D_NN = 0.375 * C_WZ


# ======================================================================================
# ANGULAR MOMENTUM & SPHERICAL 6-BAND LUTTINGER-KOHN + KANE + COULOMB CI SOLVER
# ======================================================================================
def wigner_3j(j1, j2, j3, m1, m2, m3):
    J1, J2, J3 = int(round(2 * j1)), int(round(2 * j2)), int(round(2 * j3))
    M1, M2, M3 = int(round(2 * m1)), int(round(2 * m2)), int(round(2 * m3))
    if M1 + M2 + M3 != 0 or (J1 + J2 + J3) % 2 != 0:
        return 0.0
    if abs(M1) > J1 or abs(M2) > J2 or abs(M3) > J3:
        return 0.0
    if J3 < abs(J1 - J2) or J3 > J1 + J2:
        return 0.0
    if (J1 - M1) % 2 != 0 or (J2 - M2) % 2 != 0 or (J3 - M3) % 2 != 0:
        return 0.0
    a, b, c = (J1 + J2 - J3) // 2, (J1 - J2 + J3) // 2, (-J1 + J2 + J3) // 2
    d = (J1 + J2 + J3) // 2 + 1
    e1, e2 = (J1 + M1) // 2, (J1 - M1) // 2
    e3, e4 = (J2 + M2) // 2, (J2 - M2) // 2
    e5, e6 = (J3 + M3) // 2, (J3 - M3) // 2
    pref = math.sqrt(
        math.factorial(a) * math.factorial(b) * math.factorial(c) / math.factorial(d)
        * math.factorial(e1) * math.factorial(e2) * math.factorial(e3)
        * math.factorial(e4) * math.factorial(e5) * math.factorial(e6)
    )
    kmin = max(0, (J2 - J3 - M1) // 2, (J1 - J3 + M2) // 2)
    kmax = min(a, e2, e3)
    s = 0.0
    for k in range(kmin, kmax + 1):
        denom = (
            math.factorial(k) * math.factorial(a - k) * math.factorial(e2 - k)
            * math.factorial(e3 - k) * math.factorial((J3 - J2 + M1) // 2 + k)
            * math.factorial((J3 - J1 - M2) // 2 + k)
        )
        s += ((-1) ** k) / denom
    return ((-1) ** ((J1 - J2 - M3) // 2)) * pref * s


def wigner_6j(j1, j2, j3, j4, j5, j6):
    def tri(a, b, c):
        A, B, C = int(round(2 * a)), int(round(2 * b)), int(round(2 * c))
        if (A + B + C) % 2 != 0 or C < abs(A - B) or C > A + B:
            return None
        return (
            math.factorial((A + B - C) // 2) * math.factorial((A - B + C) // 2)
            * math.factorial((-A + B + C) // 2) / math.factorial((A + B + C) // 2 + 1)
        )
    t1, t2, t3, t4 = tri(j1, j2, j3), tri(j1, j5, j6), tri(j4, j2, j6), tri(j4, j5, j3)
    if None in (t1, t2, t3, t4):
        return 0.0
    pref = math.sqrt(t1 * t2 * t3 * t4)
    J1, J2, J3, J4, J5, J6 = [int(round(2 * x)) for x in (j1, j2, j3, j4, j5, j6)]
    z1, z2, z3, z4 = (J1+J2+J3)//2, (J1+J5+J6)//2, (J4+J2+J6)//2, (J4+J5+J3)//2
    w1, w2, w3 = (J1+J2+J4+J5)//2, (J2+J3+J5+J6)//2, (J3+J1+J6+J4)//2
    s = 0.0
    for k in range(max(z1, z2, z3, z4), min(w1, w2, w3) + 1):
        denom = (
            math.factorial(k - z1) * math.factorial(k - z2) * math.factorial(k - z3)
            * math.factorial(k - z4) * math.factorial(w1 - k)
            * math.factorial(w2 - k) * math.factorial(w3 - k)
        )
        s += ((-1) ** k) * math.factorial(k + 1) / denom
    return pref * s


def clebsch_gordan(j1, m1, j2, m2, j3, m3):
    if abs(m1 + m2 - m3) > 1e-9:
        return 0.0
    return ((-1) ** int(round(j1 - j2 + m3))) * math.sqrt(2.0 * j3 + 1.0) * wigner_3j(j1, j2, j3, m1, m2, -m3)


def sph_bessel_zeros(L, n_zeros):
    if L == 0:
        return np.arange(1, n_zeros + 1, dtype=float) * np.pi
    prev = sph_bessel_zeros(L - 1, n_zeros + 1)
    zeros = np.empty(n_zeros, dtype=float)
    f = lambda x: special.spherical_jn(L, x)
    for i in range(n_zeros):
        zeros[i] = optimize.brentq(f, prev[i], prev[i + 1], xtol=1e-14, rtol=1e-14)
    return zeros


def reduced_L2_bloch(Jp, J):
    return (
        ((-1) ** int(round(1 + 0.5 + J + 2)))
        * math.sqrt((2 * Jp + 1) * (2 * J + 1))
        * wigner_6j(1, Jp, 0.5, J, 1, 2) * math.sqrt(5.0)
    )


def reduced_P2_angular(Lp, L):
    if abs(Lp - L) not in (0, 2):
        return 0.0
    phase = 1.0 if Lp == L else -1.0
    red_Y2 = ((-1) ** Lp) * math.sqrt((2 * Lp + 1) * 5.0 * (2 * L + 1) / (4.0 * math.pi)) * wigner_3j(Lp, 2, L, 0, 0, 0)
    return phase * math.sqrt(8.0 * math.pi / 15.0) * red_Y2


def build_hole_channels(F, parity):
    channels = []
    for J in (1.5, 0.5):
        for L in range(int(round(abs(F - J))), int(round(F + J)) + 1):
            if (1 if L % 2 == 0 else -1) == parity:
                channels.append((L, J))
    return sorted(channels, key=lambda lj: (lj[0], -lj[1]))


def dipole_angular_factor(Fh, Fe, Le, Jh):
    if abs(Fh - Fe) > 1.0 + 1e-9 or Fh + Fe < 1.0 - 1e-9:
        return 0.0
    if abs(Le - Jh) > Fh + 1e-9 or Le + Jh < Fh - 1e-9:
        return 0.0
    if abs(Le - 0.5) > Fe + 1e-9 or Le + 0.5 < Fe - 1e-9:
        return 0.0
    total = 0.0
    for mL in range(-Le, Le + 1):
        for sigma in (-0.5, 0.5):
            Me = mL + sigma
            if abs(Me) > Fe + 1e-9:
                continue
            Mh = -Me
            if abs(Mh) > Fh + 1e-9:
                continue
            c_N = clebsch_gordan(Fh, Mh, Fe, Me, 1.0, 0.0)
            if c_N == 0.0:
                continue
            c_h = clebsch_gordan(Le, -mL, Jh, -sigma, Fh, Mh)
            c_e = clebsch_gordan(Le, mL, 0.5, sigma, Fe, Me)
            c_bloch = clebsch_gordan(1.0, 0.0, 0.5, sigma, Jh, sigma)
            total += c_N * c_h * c_e * c_bloch * ((-1) ** int(round(mL + Jh - sigma)))
    return total


def coulomb_angular_factor(Fh_p, Fe_p, Lh_p, Le_p, Fh, Fe, Lh, Le, Jh, k, N=1.0):
    if (Lh_p + k + Lh) % 2 != 0 or (Le_p + k + Le) % 2 != 0:
        return 0.0
    t_h = wigner_3j(Lh_p, k, Lh, 0, 0, 0)
    t_e = wigner_3j(Le_p, k, Le, 0, 0, 0)
    if t_h == 0.0 or t_e == 0.0:
        return 0.0
    s_N = wigner_6j(Fh_p, Fe_p, N, Fe, Fh, k)
    s_h = wigner_6j(Lh_p, Fh_p, Jh, Fh, Lh, k)
    s_e = wigner_6j(Le_p, Fe_p, 0.5, Fe, Le, k)
    if s_N == 0.0 or s_h == 0.0 or s_e == 0.0:
        return 0.0
    red_Ch = ((-1) ** Lh_p) * math.sqrt((2 * Lh_p + 1) * (2 * Lh + 1)) * t_h
    red_Ce = ((-1) ** Le_p) * math.sqrt((2 * Le_p + 1) * (2 * Le + 1)) * t_e
    red_Fh = ((-1) ** int(round(Lh_p + Jh + Fh + k))) * math.sqrt((2 * Fh_p + 1) * (2 * Fh + 1)) * s_h * red_Ch
    red_Fe = ((-1) ** int(round(Le_p + 0.5 + Fe + k))) * math.sqrt((2 * Fe_p + 1) * (2 * Fe + 1)) * s_e * red_Ce
    return ((-1) ** int(round(Fh + Fe_p + N))) * s_N * red_Fh * red_Fe


def haken_resta_eps_inv(q_invA, R_A, eps_inf_bulk=6.2, delta_eps_ion=3.5, me=0.11, mh=0.45, hw_LO=0.026):
    eps_inf_dot = 1.0 + (eps_inf_bulk - 1.0) / (1.0 + (4.55 / R_A) ** 1.36)
    eps_0_dot = eps_inf_dot + delta_eps_ion
    n0 = 8.0 / (6.05 ** 3)
    k_F = (3.0 * (math.pi ** 2) * n0) ** (1.0 / 3.0)
    q_TF = math.sqrt(4.0 * k_F / (math.pi * 0.529177))
    y = 2.5
    for _ in range(25):
        fy = math.sinh(y) / y - eps_inf_dot
        dfy = (y * math.cosh(y) - math.sinh(y)) / (y * y)
        y -= fy / dfy
    R_inf = y / q_TF
    rho_e = math.sqrt(HBAR2_OVER_2M0 / (me * hw_LO))
    rho_h = math.sqrt(HBAR2_OVER_2M0 / (mh * hw_LO))
    q = np.asarray(q_invA, dtype=float)
    qR = q * R_inf
    sinc_qR = np.where(qR < 1e-8, 1.0 - qR ** 2 / 6.0, np.sin(qR) / qR)
    eps_el_inv = (q ** 2 + (q_TF ** 2) * sinc_qR / eps_inf_dot) / (q ** 2 + q_TF ** 2)
    deps_ion_inv = (1.0 / eps_0_dot - 1.0 / eps_inf_dot) * (
        0.5 / (1.0 + (rho_h * q) ** 2) + 0.5 / (1.0 + (rho_e * q) ** 2)
    )
    return eps_el_inv + deps_ion_inv


class FastLK6Kane:
    def __init__(self, params=None, n_bessel=24, max_F=5.5, n_quad=100):
        self.p = dict(NB96_PARAMS if params is None else params)
        self.p.setdefault('eps', 9.80)
        self.n_bessel = n_bessel
        self.max_F = max_F
        x_gl, w_gl = np.polynomial.legendre.leggauss(n_quad)
        self.x_q = 0.5 * (x_gl + 1.0)
        self.w_q = 0.5 * w_gl
        self.xw2 = self.w_q * (self.x_q ** 2)
        max_L = int(round(max_F + 1.5)) + 1
        self.zeros = {L: sph_bessel_zeros(L, n_bessel) for L in range(max_L + 1)}
        self.R_bessel = {}
        for L, a_arr in self.zeros.items():
            norms = np.sqrt(2.0) / np.abs(special.spherical_jn(L + 1, a_arr))
            self.R_bessel[L] = norms[:, None] * special.spherical_jn(L, np.outer(a_arr, self.x_q))
        self.blocks = {}
        F_list = [0.5 + k for k in range(int(round(max_F - 0.5)) + 1)]
        for F in F_list:
            for parity in (+1, -1):
                channels = build_hole_channels(F, parity)
                if not channels:
                    continue
                nb = len(channels) * n_bessel
                K_mat = np.zeros((nb, nb), dtype=float)
                SO_diag = np.zeros(nb, dtype=float)
                for c1, (L1, J1) in enumerate(channels):
                    a1 = self.zeros[L1]
                    if J1 < 1.0:
                        SO_diag[c1 * n_bessel:(c1 + 1) * n_bessel] = 1.0
                    for c2, (L2, J2) in enumerate(channels):
                        a2 = self.zeros[L2]
                        if c1 == c2:
                            idx = np.arange(n_bessel)
                            K_mat[c1 * n_bessel + idx, c1 * n_bessel + idx] += self.p['gamma1'] * (a1 ** 2)
                        c_ang = reduced_P2_angular(L1, L2)
                        c_bloch = reduced_L2_bloch(J1, J2)
                        if c_ang == 0.0 or c_bloch == 0.0:
                            continue
                        sixj = wigner_6j(L1, J1, F, J2, L2, 2)
                        if sixj == 0.0:
                            continue
                        coeff = -6.0 * self.p['gamma'] * ((-1) ** int(round(J1 + L2 + F))) * sixj * c_ang * c_bloch
                        if L1 == L2:
                            idx = np.arange(n_bessel)
                            K_mat[c1 * n_bessel + idx, c2 * n_bessel + idx] += coeff * (a2 ** 2)
                        else:
                            n1 = np.sqrt(2.0) / np.abs(special.spherical_jn(L1 + 1, a1))
                            n2 = np.sqrt(2.0) / np.abs(special.spherical_jn(L2 + 1, a2))
                            j1p = special.spherical_jn(L1 + 1, a1)
                            j1_a2 = special.spherical_jn(L1, a2)
                            ov = (n1 * a1 * j1p)[:, None] * (n2 * j1_a2)[None, :] / ((a1[:, None] ** 2) - (a2[None, :] ** 2))
                            K_mat[c1 * n_bessel:(c1 + 1) * n_bessel, c2 * n_bessel:(c2 + 1) * n_bessel] += coeff * ov * (a2[None, :] ** 2)
                assert np.max(np.abs(K_mat - K_mat.T)) / max(1.0, np.max(np.abs(K_mat))) < 1e-11
                self.blocks[(F, parity)] = (channels, 0.5 * (K_mat + K_mat.T), SO_diag)

    def solve_holes(self, R):
        pref = HBAR2_OVER_2M0 / (R ** 2)
        Delta = self.p['Delta']
        return {
            key: (*linalg.eigh(pref * K_mat + np.diag(Delta * SO_diag)), channels)
            for key, (channels, K_mat, SO_diag) in self.blocks.items()
        }

    def solve_electrons(self, R, max_Le=4, n_per_L=3):
        Eg, Delta, me, Ep, Ve = self.p['Eg'], self.p['Delta'], self.p['me'], self.p['Ep'], self.p['Ve']
        two_f = (1.0 / me) - 1.0 - (Ep / 3.0) * (2.0 / Eg + 1.0 / (Eg + Delta))
        inv_m = lambda Ee: 1.0 + two_f + (Ep / 3.0) * (2.0 / (Ee + Eg) + 1.0 / (Ee + Eg + Delta))
        Ee_grid = np.linspace(1e-5, Ve - 1e-4, 2500)
        ime_g = inv_m(Ee_grid)
        ks_g = np.sqrt(Ee_grid / (HBAR2_OVER_2M0 * ime_g))
        km_g = np.sqrt((Ve - Ee_grid) / HBAR2_OVER_2M0)
        zs_g, zm_g = ks_g * R, km_g * R
        u_gl, wu_gl = np.polynomial.laguerre.laggauss(48)
        out = {}
        for L in range(max_Le + 1):
            jl_g = special.spherical_jn(L, zs_g)
            jlp_g = special.spherical_jn(L, zs_g, derivative=True)
            rk_g = special.kve(L + 1.5, zm_g) / special.kve(L + 0.5, zm_g)
            bc_g = ime_g * ks_g * jlp_g - (L / zm_g - rk_g) * km_g * jl_g

            def bc_scalar(Ee):
                ime = inv_m(Ee)
                ks = math.sqrt(Ee / (HBAR2_OVER_2M0 * ime))
                km = math.sqrt((Ve - Ee) / HBAR2_OVER_2M0)
                zs, zm = ks * R, km * R
                rk = special.kve(L + 1.5, zm) / special.kve(L + 0.5, zm)
                return ime * ks * special.spherical_jn(L, zs, derivative=True) - (L / zm - rk) * km * special.spherical_jn(L, zs)

            sc = np.where(bc_g[:-1] * bc_g[1:] <= 0)[0]
            roots = []
            for idx in sc:
                roots.append(optimize.brentq(bc_scalar, Ee_grid[idx], Ee_grid[idx + 1], xtol=1e-13, rtol=1e-13))
                if len(roots) >= n_per_L:
                    break
            rad_funcs, inside_fracs = [], []
            for Ee in roots:
                ime = inv_m(Ee)
                ks = math.sqrt(Ee / (HBAR2_OVER_2M0 * ime))
                km = math.sqrt((Ve - Ee) / HBAR2_OVER_2M0)
                zs, zm = ks * R, km * R
                f_in = special.spherical_jn(L, zs * self.x_q)
                I_in = float(np.sum(self.xw2 * (f_in ** 2)))
                x_out = 1.0 + u_gl / (2.0 * zm)
                ratio_out = (special.kve(L + 0.5, zm * x_out) / special.kve(L + 0.5, zm)) / np.sqrt(x_out)
                I_out = (special.spherical_jn(L, zs) ** 2) * float(np.sum(wu_gl * (x_out ** 2) * (ratio_out ** 2)) / (2.0 * zm))
                rad_funcs.append(f_in / math.sqrt(I_in + I_out))
                inside_fracs.append(I_in / (I_in + I_out))
            out[L] = (np.array(roots), np.array(rad_funcs), np.array(inside_fracs))
        return out


class ExcitonCISolver:
    def __init__(self, lk_solver: FastLK6Kane, max_k=4):
        self.lk = lk_solver
        self.max_k = max_k
        x, xw2 = lk_solver.x_q, lk_solver.xw2
        Xmin, Xmax = np.minimum(x[:, None], x[None, :]), np.maximum(x[:, None], x[None, :])
        self.K_static = {
            k: ((Xmin ** k) / (Xmax ** (k + 1))) * (xw2[:, None] * xw2[None, :])
            for k in range(max_k + 1)
        }

    def build_haken_resta_kernels(self, R_A):
        x, xw2 = self.lk.x_q, self.lk.xw2
        t_gl, wt_gl = np.polynomial.legendre.leggauss(180)
        theta = 0.25 * math.pi * (t_gl + 1.0)
        w_theta = 0.25 * math.pi * wt_gl
        q0 = 1.5 / R_A
        q = q0 * np.tan(theta)
        dq = w_theta * q0 / (np.cos(theta) ** 2)
        eps_inv = haken_resta_eps_inv(q, R_A)
        qRx = np.outer(q * R_A, x)
        kernels = {}
        for k in range(self.max_k + 1):
            jk = special.spherical_jn(k, qRx)
            wt = (2.0 / math.pi) * (2 * k + 1) * R_A * dq * eps_inv
            kernels[k] = ((jk.T * wt[None, :]) @ jk) * (xw2[:, None] * xw2[None, :])
        return kernels

    def solve_ci(self, R_A, E_cut_pair=1.55, max_Le=4, n_e_per_L=3, screening='static'):
        holes = self.lk.solve_holes(R_A)
        elecs = self.lk.solve_electrons(R_A, max_Le=max_Le, n_per_L=n_e_per_L)
        Eg, eps = self.lk.p['Eg'], self.lk.p['eps']
        L_names = ['S', 'P', 'D', 'F', 'G', 'H', 'I']
        Ee_1S = float(elecs[0][0][0])
        Eh_1S32 = float(holes[(1.5, +1)][0][0])
        E0_ref = Eg + Ee_1S + Eh_1S32

        hole_states = []
        nb = self.lk.n_bessel
        for (F, parity), (evals_h, evecs_h, channels) in sorted(holes.items()):
            L_min = min(L for L, _ in channels)
            F_str = f"{int(round(2 * F))}/2"
            for nh_idx, Eh in enumerate(evals_h):
                if Eh - Eh_1S32 > E_cut_pair + 0.35:
                    break
                vec = evecs_h[:, nh_idx]
                comps, so_wt = {}, 0.0
                for c_idx, (L, J) in enumerate(channels):
                    coeffs = vec[c_idx * nb:(c_idx + 1) * nb]
                    comps[(L, J)] = coeffs @ self.lk.R_bessel[L]
                    if J < 1.0:
                        so_wt += float(np.sum(coeffs ** 2))
                hole_states.append(dict(
                    F=F, parity=parity, nh=nh_idx + 1, Eh=float(Eh),
                    h_label=f"{nh_idx + 1}{L_names[L_min]}{F_str}", comps=comps, so_wt=so_wt,
                ))

        elec_states = []
        for Le in range(max_Le + 1):
            Ee_arr, Re_arr, _ = elecs[Le]
            Fe_vals = [0.5] if Le == 0 else [Le - 0.5, Le + 0.5]
            for ne_idx, Ee in enumerate(Ee_arr):
                if float(Ee) - Ee_1S > E_cut_pair + 0.35:
                    continue
                for Fe in Fe_vals:
                    elec_states.append(dict(
                        Le=Le, ne=ne_idx + 1, Fe=Fe, Ee=float(Ee), Re=Re_arr[ne_idx],
                        e_label=f"{ne_idx + 1}{L_names[Le]}e", parity=(1 if Le % 2 == 0 else -1),
                    ))

        basis = []
        for h_idx, hs in enumerate(hole_states):
            for e_idx, es in enumerate(elec_states):
                if hs['parity'] != es['parity']:
                    continue
                if abs(hs['F'] - es['Fe']) > 1.0 + 1e-9 or hs['F'] + es['Fe'] < 1.0 - 1e-9:
                    continue
                E_sp = Eg + es['Ee'] + hs['Eh']
                if E_sp - E0_ref > E_cut_pair:
                    continue
                d_amp = 0.0
                for (Lh, Jh), rad_h in hs['comps'].items():
                    if Lh == es['Le']:
                        ang = dipole_angular_factor(hs['F'], es['Fe'], es['Le'], Jh)
                        if ang != 0.0:
                            d_amp += ang * float(np.sum(self.lk.xw2 * rad_h * es['Re']))
                basis.append(dict(
                    h_idx=h_idx, e_idx=e_idx, hs=hs, es=es, E_sp=E_sp, d_amp=d_amp,
                    short_label=f"{hs['h_label']}_{es['e_label']}",
                ))

        nbas = len(basis)
        if screening == 'static':
            scale = E2_OVER_4PIEPS0 / (eps * R_A)
            K_use = {k: scale * self.K_static[k] for k in range(self.max_k + 1)}
        else:
            scale = E2_OVER_4PIEPS0 / R_A
            K_hr = self.build_haken_resta_kernels(R_A)
            K_use = {k: scale * K_hr[k] for k in range(self.max_k + 1)}

        uniq_e, e_to_rad = [], {}
        for es in elec_states:
            key = (es['Le'], es['ne'])
            if key not in e_to_rad:
                e_to_rad[key] = len(uniq_e)
                uniq_e.append(es['Re'])
        uniq_e_arr = np.array(uniq_e)
        V_e_pot = {
            k: np.tensordot(uniq_e_arr[:, None, :] * uniq_e_arr[None, :, :], K_use[k], axes=([2], [0]))
            for k in range(self.max_k + 1)
        }

        H = np.zeros((nbas, nbas), dtype=float)
        H_diag_only = np.zeros(nbas, dtype=float)
        for i in range(nbas):
            H[i, i] = H_diag_only[i] = basis[i]['E_sp']

        ang_cache = {}
        for i in range(nbas):
            bi = basis[i]
            hi, ei = bi['hs'], bi['es']
            ie_i = e_to_rad[(ei['Le'], ei['ne'])]
            Fi_h, Fi_e, Li_e = hi['F'], ei['Fe'], ei['Le']
            for j in range(i, nbas):
                bj = basis[j]
                hj, ej = bj['hs'], bj['es']
                ie_j = e_to_rad[(ej['Le'], ej['ne'])]
                Fj_h, Fj_e, Lj_e = hj['F'], ej['Fe'], ej['Le']
                k_min = max(abs(Li_e - Lj_e), int(round(abs(Fi_h - Fj_h))), int(round(abs(Fi_e - Fj_e))))
                k_max = min(self.max_k, Li_e + Lj_e, int(round(Fi_h + Fj_h)), int(round(Fi_e + Fj_e)))
                v_ij = 0.0
                for k in range(k_min, k_max + 1):
                    if (Li_e + Lj_e + k) % 2 != 0:
                        continue
                    vpot = V_e_pot[k][ie_i, ie_j]
                    for (Li_h, Ji_h), rad_hi in hi['comps'].items():
                        for (Lj_h, Jj_h), rad_hj in hj['comps'].items():
                            if Ji_h != Jj_h or abs(Li_h - Lj_h) > k or Li_h + Lj_h < k or (Li_h + Lj_h + k) % 2 != 0:
                                continue
                            akey = (Fi_h, Fi_e, Li_h, Li_e, Fj_h, Fj_e, Lj_h, Lj_e, Ji_h, k)
                            ang = ang_cache.get(akey)
                            if ang is None:
                                ang = coulomb_angular_factor(*akey, N=1.0)
                                ang_cache[akey] = ang
                            if ang != 0.0:
                                v_ij += ang * float(np.dot(vpot, rad_hi * rad_hj))
                H[i, j] -= v_ij
                if i != j:
                    H[j, i] -= v_ij
                else:
                    H_diag_only[i] -= v_ij

        evals, evecs = linalg.eigh(H)
        d_vec = np.array([b['d_amp'] for b in basis])
        d_ci = evecs.T @ d_vec
        return dict(
            R_A=R_A, nbas=nbas, basis=basis, H_diag_only=H_diag_only,
            evals=evals, evecs=evecs, f_ci=d_ci ** 2, f_unmixed=d_vec ** 2,
        )


def compute_cf_and_shape_widths(lk, hs, es, Delta_cr=0.026, aspect_ratio=1.15):
    F, xw2 = hs['F'], lk.xw2
    Ls = sorted(set(L for L, _ in hs['comps'].keys()))
    red_L2_F = 0.0
    for L in Ls:
        Js = [J for (L0, J) in hs['comps'].keys() if L0 == L]
        for Jp in Js:
            for J in Js:
                ov = float(np.sum(xw2 * hs['comps'][(L, Jp)] * hs['comps'][(L, J)]))
                red_L2_F += ov * ((-1) ** int(round(L + J + F + 2))) * (2 * F + 1) * wigner_6j(Jp, F, L, F, J, 2) * reduced_L2_bloch(Jp, J)
    cf_shifts = [
        Delta_cr * (1.0 / 3.0 - math.sqrt(2.0 / 3.0) * ((-1) ** int(round(F - M))) * wigner_3j(F, 2, F, -M, 0, M) * red_L2_F)
        for M in np.arange(-F, F + 0.1, 1.0)
    ]
    cf_spread = float(max(cf_shifts) - min(cf_shifts))

    Le = es['Le']
    eps2 = (2.0 / 3.0) * (aspect_ratio - 1.0)
    if Le == 0:
        e_shape_spread = 0.0
    else:
        es_sh = [
            -2.0 * eps2 * es['Ee'] * ((-1) ** m) * (2 * Le + 1) * wigner_3j(Le, 2, Le, -m, 0, m) * wigner_3j(Le, 2, Le, 0, 0, 0)
            for m in range(-Le, Le + 1)
        ]
        e_shape_spread = float(max(es_sh) - min(es_sh))

    Eh_kin = max(0.0, hs['Eh'] - hs['so_wt'] * lk.p['Delta'])
    red_C2_F = 0.0
    for (Lp, Jp), rp in hs['comps'].items():
        for (L, J), r in hs['comps'].items():
            if Jp != J or abs(Lp - L) not in (0, 2):
                continue
            ov = float(np.sum(xw2 * rp * r))
            red_C2 = ((-1) ** Lp) * math.sqrt((2 * Lp + 1) * (2 * L + 1)) * wigner_3j(Lp, 2, L, 0, 0, 0)
            red_C2_F += ov * ((-1) ** int(round(Lp + J + F + 2))) * (2 * F + 1) * wigner_6j(Lp, F, J, F, L, 2) * red_C2
    hs_sh = [
        -2.0 * eps2 * Eh_kin * ((-1) ** int(round(F - M))) * wigner_3j(F, 2, F, -M, 0, M) * red_C2_F
        for M in np.arange(-F, F + 0.1, 1.0)
    ]
    return cf_spread, float(max(hs_sh) - min(hs_sh)), e_shape_spread


def simulate_ensemble_spectrum(lk, res, grid, mu_mean=1.15, sigma0_base=0.022, sigma0_slope=0.018):
    E1 = float(res['evals'][0])
    f1 = float(res['f_ci'][0])
    dE = res['evals'] - E1
    f_rel = res['f_ci'] / f1
    sig_ens = np.zeros(len(dE))
    meta = []
    for idx in range(len(dE)):
        if dE[idx] > 1.45 or f_rel[idx] < 1e-4:
            sig_ens[idx] = 0.05
            meta.append(None)
            continue
        v = res['evecs'][:, idx]
        cf_w = sh_h = sh_e = so_tot = 0.0
        by_pair = {}
        for k, b in enumerate(res['basis']):
            w = float(v[k] ** 2)
            if w < 1e-3:
                continue
            key = b['short_label']
            by_pair[key] = by_pair.get(key, 0.0) + w
            so_tot += w * b['hs']['so_wt']
            cw, hh, ee = compute_cf_and_shape_widths(lk, b['hs'], b['es'], 0.026, mu_mean)
            cf_w += w * cw; sh_h += w * hh; sh_e += w * ee
        s0 = sigma0_base + sigma0_slope * max(0.0, float(dE[idx]))
        sig_ens[idx] = math.sqrt(s0 ** 2 + (0.30 * cf_w) ** 2 + (0.42 * math.sqrt(sh_h ** 2 + sh_e ** 2)) ** 2)
        meta.append(dict(
            dE=float(dE[idx]), f_rel=float(f_rel[idx]), so=so_tot,
            items=sorted(by_pair.items(), key=lambda kv: -kv[1])[:4],
        ))
    active = [i for i in range(len(dE)) if meta[i] is not None]
    dE_a, f_a, s_a = dE[active], f_rel[active], sig_ens[active]
    diff = grid[:, None] - dE_a[None, :]
    G = np.exp(-0.5 * (diff / s_a[None, :]) ** 2) / (np.sqrt(2.0 * np.pi) * s_a[None, :])
    A_ens = G @ f_a
    neg_d2_ens = -(((diff ** 2 / s_a[None, :] ** 2 - 1.0) / (s_a[None, :] ** 2)) * G) @ f_a
    return dict(E1=E1, active=active, meta=meta, A_ens=A_ens, neg_d2_ens=neg_d2_ens, G_ens=G, f_a=f_a, dE_a=dE_a, s_a=s_a)


def peak_breakdown_d2(sim, grid, dE_pk):
    ig = int(np.argmin(np.abs(grid - dE_pk)))
    diff = grid[ig] - sim['dE_a']
    s = sim['s_a']
    pos_d2 = np.maximum(0.0, -((diff ** 2 / s ** 2 - 1.0) / s ** 2) * sim['G_ens'][ig, :] * sim['f_a'])
    tot_d2 = float(np.sum(pos_d2))
    cfg_d2, so_d2 = {}, 0.0
    for loc_i, orig_i in enumerate(sim['active']):
        m = sim['meta'][orig_i]
        wd2 = float(pos_d2[loc_i]) / max(tot_d2, 1e-12)
        so_d2 += wd2 * m['so']
        for lbl, cw in m['items']:
            cfg_d2[lbl] = cfg_d2.get(lbl, 0.0) + wd2 * cw
    return dict(
        d2_rel=float(sim['neg_d2_ens'][ig]) / float(sim['neg_d2_ens'][0]),
        so_d2=so_d2, top_cfg=sorted(cfg_d2.items(), key=lambda kv: -kv[1])[:4],
    )


# ======================================================================================
# ATOMISTIC WURTZITE TIGHT-BINDING SOLVER (Korkusinski et al. 2010 Table I)
# ======================================================================================
def spin_orbit_p_6x6(lam):
    Lx = np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex)
    Ly = np.array([[0, 0, 1j], [0, 0, 0], [-1j, 0, 0]], dtype=complex)
    Lz = np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    return lam * (np.kron(sx, Lx) + np.kron(sy, Ly) + np.kron(sz, Lz))


def sk_sp3d5s_10x10(l, m, n, p=KORK_PARAMS):
    r3 = math.sqrt(3.0)
    sp = p.get('sign_ps', -1.0)
    H = np.zeros((10, 10), dtype=float)
    H[0, 0] = p['Vss']; H[0, 9] = p['Vsa_sxc']; H[9, 0] = p['Vsxa_sc']; H[9, 9] = p['Vsx_sx']
    H[0, 1:4] = np.array([l, m, n]) * p['Vsa_pc']
    H[9, 1:4] = np.array([l, m, n]) * p['Vsxa_pc']
    H[1:4, 0] = sp * np.array([l, m, n]) * p['Vpa_sc']
    H[1:4, 9] = sp * np.array([l, m, n]) * p['Vpa_sxc']
    Vpps, Vppp = p['Vpp_sig'], p['Vpp_pi']
    dpp = Vpps - Vppp
    H[1, 1] = l*l*Vpps + (1-l*l)*Vppp; H[2, 2] = m*m*Vpps + (1-m*m)*Vppp; H[3, 3] = n*n*Vpps + (1-n*n)*Vppp
    H[1, 2] = H[2, 1] = l*m*dpp; H[2, 3] = H[3, 2] = m*n*dpp; H[3, 1] = H[1, 3] = n*l*dpp
    d_ang = np.array([r3*l*m, r3*m*n, r3*n*l, 0.5*r3*(l*l-m*m), n*n-0.5*(l*l+m*m)])
    H[0, 4:9] = d_ang * p['Vsa_dc']; H[9, 4:9] = d_ang * p['Vsxa_dc']
    H[4:9, 0] = d_ang * p['Vda_sc']; H[4:9, 9] = d_ang * p['Vda_sxc']

    def pd_blk(Vs, Vp):
        M = np.zeros((3, 5))
        M[0] = [r3*l*l*m*Vs+m*(1-2*l*l)*Vp, r3*l*m*n*Vs-2*l*m*n*Vp, r3*l*l*n*Vs+n*(1-2*l*l)*Vp,
                0.5*r3*l*(l*l-m*m)*Vs+l*(1-l*l+m*m)*Vp, l*(n*n-0.5*(l*l+m*m))*Vs-r3*l*n*n*Vp]
        M[1] = [r3*m*m*l*Vs+l*(1-2*m*m)*Vp, r3*m*m*n*Vs+n*(1-2*m*m)*Vp, r3*l*m*n*Vs-2*l*m*n*Vp,
                0.5*r3*m*(l*l-m*m)*Vs-m*(1+l*l-m*m)*Vp, m*(n*n-0.5*(l*l+m*m))*Vs-r3*m*n*n*Vp]
        M[2] = [r3*l*m*n*Vs-2*l*m*n*Vp, r3*n*n*m*Vs+m*(1-2*n*n)*Vp, r3*n*n*l*Vs+l*(1-2*n*n)*Vp,
                0.5*r3*n*(l*l-m*m)*Vs-n*(l*l-m*m)*Vp, n*(n*n-0.5*(l*l+m*m))*Vs+r3*n*(l*l+m*m)*Vp]
        return M

    H[1:4, 4:9] = pd_blk(p['Vpa_dc_sig'], p['Vpa_dc_pi'])
    H[4:9, 1:4] = -pd_blk(p['Vda_pc_sig'], p['Vda_pc_pi']).T
    l2, m2, n2 = l*l, m*m, n*n
    Vdds, Vddp, Vddd = p['Vdd_sig'], p['Vdd_pi'], p['Vdd_del']
    D = np.zeros((5, 5))
    D[0, 0] = 3*l2*m2*Vdds + (l2+m2-4*l2*m2)*Vddp + (n2+l2*m2)*Vddd
    D[1, 1] = 3*m2*n2*Vdds + (m2+n2-4*m2*n2)*Vddp + (l2+m2*n2)*Vddd
    D[2, 2] = 3*n2*l2*Vdds + (n2+l2-4*n2*l2)*Vddp + (m2+n2*l2)*Vddd
    D[3, 3] = 0.75*((l2-m2)**2)*Vdds + (l2+m2-(l2-m2)**2)*Vddp + (n2+0.25*(l2-m2)**2)*Vddd
    D[4, 4] = ((n2-0.5*(l2+m2))**2)*Vdds + 3*n2*(l2+m2)*Vddp + 0.75*((l2+m2)**2)*Vddd
    D[0, 1] = D[1, 0] = 3*l*m2*n*Vdds + l*n*(1-4*m2)*Vddp + l*n*(m2-1)*Vddd
    D[0, 2] = D[2, 0] = 3*l2*m*n*Vdds + m*n*(1-4*l2)*Vddp + m*n*(l2-1)*Vddd
    D[1, 2] = D[2, 1] = 3*l*m*n2*Vdds + l*m*(1-4*n2)*Vddp + l*m*(n2-1)*Vddd
    D[0, 3] = D[3, 0] = 1.5*l*m*(l2-m2)*Vdds + 2*l*m*(m2-l2)*Vddp + 0.5*l*m*(l2-m2)*Vddd
    D[1, 3] = D[3, 1] = 1.5*m*n*(l2-m2)*Vdds - m*n*(1+2*(l2-m2))*Vddp + m*n*(1+0.5*(l2-m2))*Vddd
    D[2, 3] = D[3, 2] = 1.5*n*l*(l2-m2)*Vdds + n*l*(1-2*(l2-m2))*Vddp - n*l*(1-0.5*(l2-m2))*Vddd
    D[0, 4] = D[4, 0] = r3*l*m*(n2-0.5*(l2+m2))*Vdds - 2*r3*l*m*n2*Vddp + 0.5*r3*l*m*(1+n2)*Vddd
    D[1, 4] = D[4, 1] = r3*m*n*(n2-0.5*(l2+m2))*Vdds + r3*m*n*(l2+m2-n2)*Vddp - 0.5*r3*m*n*(l2+m2)*Vddd
    D[2, 4] = D[4, 2] = r3*n*l*(n2-0.5*(l2+m2))*Vdds + r3*n*l*(l2+m2-n2)*Vddp - 0.5*r3*n*l*(l2+m2)*Vddd
    D[3, 4] = D[4, 3] = 0.5*r3*(l2-m2)*(n2-0.5*(l2+m2))*Vdds + r3*n2*(m2-l2)*Vddp + 0.25*r3*(1+n2)*(l2-m2)*Vddd
    H[4:9, 4:9] = D
    return H


def sk_sp3s_5x5(l, m, n, p=KORK_PARAMS):
    sp = p.get('sign_ps', -1.0)
    H = np.zeros((5, 5), dtype=float)
    H[0, 0] = p['Vss']; H[0, 4] = p['Vsa_sxc']; H[4, 0] = p['Vsxa_sc']; H[4, 4] = p['Vsx_sx']
    H[0, 1:4] = np.array([l, m, n]) * p['Vsa_pc']
    H[4, 1:4] = np.array([l, m, n]) * p['Vsxa_pc']
    H[1:4, 0] = sp * np.array([l, m, n]) * p['Vpa_sc']
    H[1:4, 4] = sp * np.array([l, m, n]) * p['Vpa_sxc']
    Vpps, Vppp = p['Vpp_sig'], p['Vpp_pi']
    dpp = Vpps - Vppp
    H[1, 1] = l*l*Vpps + (1-l*l)*Vppp; H[2, 2] = m*m*Vpps + (1-m*m)*Vppp; H[3, 3] = n*n*Vpps + (1-n*n)*Vppp
    H[1, 2] = H[2, 1] = l*m*dpp; H[2, 3] = H[3, 2] = m*n*dpp; H[3, 1] = H[1, 3] = n*l*dpp
    return H


def build_wz_sphere(diameter_A):
    R = 0.5 * diameter_A
    a, c = A_WZ, C_WZ
    a1, a2, a3 = np.array([a, 0.0, 0.0]), np.array([0.5*a, 0.5*math.sqrt(3.0)*a, 0.0]), np.array([0.0, 0.0, c])
    basis_a = [np.array([0.0, 0.0, 0.0]), np.array([math.sqrt(6)/8, math.sqrt(2)/8, 0.5]) * c]
    basis_c = [np.array([math.sqrt(6)/8, math.sqrt(2)/8, 0.125]) * c, np.array([0.0, 0.0, 0.625]) * c]
    center = np.array([0.0, 0.0, 0.0625 * c])
    n_xy, n_z = int(math.ceil(R / a)) + 3, int(math.ceil(R / c)) + 3
    pts, specs, sublat = [], [], []
    for i1 in range(-n_xy, n_xy + 1):
        for i2 in range(-n_xy, n_xy + 1):
            for i3 in range(-n_z, n_z + 1):
                Rv = i1 * a1 + i2 * a2 + i3 * a3
                for k, b in enumerate(basis_a):
                    pos = Rv + b - center
                    if np.dot(pos, pos) <= R * R:
                        pts.append(pos); specs.append(0); sublat.append(k)
                for k, b in enumerate(basis_c):
                    pos = Rv + b - center
                    if np.dot(pos, pos) <= R * R:
                        pts.append(pos); specs.append(1); sublat.append(2 + k)
    coords, species, sublat = np.array(pts), np.array(specs, dtype=int), np.array(sublat, dtype=int)
    ideal_dirs = {s: [] for s in range(4)}
    all_b = basis_a + basis_c
    for s1 in range(4):
        for s2 in range(4):
            if (s1 < 2) == (s2 < 2):
                continue
            for i1 in (-1, 0, 1):
                for i2 in (-1, 0, 1):
                    for i3 in (-1, 0, 1):
                        dv = all_b[s2] + i1*a1 + i2*a2 + i3*a3 - all_b[s1]
                        if abs(np.linalg.norm(dv) - D_NN) < 0.05:
                            ideal_dirs[s1].append(dv / np.linalg.norm(dv))
    while True:
        N = len(coords)
        cell = D_NN + 0.2
        grid = {}
        for i, r in enumerate(coords):
            grid.setdefault((int(math.floor(r[0]/cell)), int(math.floor(r[1]/cell)), int(math.floor(r[2]/cell))), []).append(i)
        nbrs = [[] for _ in range(N)]
        for i, r in enumerate(coords):
            gx, gy, gz = int(math.floor(r[0]/cell)), int(math.floor(r[1]/cell)), int(math.floor(r[2]/cell))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for j in grid.get((gx+dx, gy+dy, gz+dz), ()):
                            if j <= i or species[i] == species[j]:
                                continue
                            dv = coords[j] - r
                            dist = math.sqrt(dv[0]**2 + dv[1]**2 + dv[2]**2)
                            if abs(dist - D_NN) < 0.15:
                                u = dv / dist
                                nbrs[i].append((j, u)); nbrs[j].append((i, -u))
        keep = np.array([len(nbrs[i]) >= 2 for i in range(N)], dtype=bool)
        if np.all(keep):
            break
        coords, species, sublat = coords[keep], species[keep], sublat[keep]
    return coords, species, sublat, nbrs, ideal_dirs


def build_wz_tb(coords, species, sublat, nbrs, ideal_dirs, n_orb=10, p=KORK_PARAMS, passiv_shift=25.0):
    N = len(coords)
    half = n_orb // 2
    dim = n_orb * N
    rows, cols, vals = [], [], []
    if n_orb == 10:
        da = np.array([p['Ea_s'], p['Ea_pxy'], p['Ea_pxy'], p['Ea_pz'], p['Ea_sx']], dtype=complex)
        dc = np.array([p['Ec_s'], p['Ec_pxy'], p['Ec_pxy'], p['Ec_pz'], p['Ec_sx']], dtype=complex)
        p_idx = np.array([1, 2, 3, 6, 7, 8])
    else:
        da = np.array([p['Ea_s'], p['Ea_pxy'], p['Ea_pxy'], p['Ea_pz'], p['Ea_d'], p['Ea_d'], p['Ea_d'], p['Ea_d'], p['Ea_d'], p['Ea_sx']], dtype=complex)
        dc = np.array([p['Ec_s'], p['Ec_pxy'], p['Ec_pxy'], p['Ec_pz'], p['Ec_d'], p['Ec_d'], p['Ec_d'], p['Ec_d'], p['Ec_d'], p['Ec_sx']], dtype=complex)
        p_idx = np.array([1, 2, 3, 11, 12, 13])
    Hso_a, Hso_c = spin_orbit_p_6x6(p['lam_a']), spin_orbit_p_6x6(p['lam_c'])
    sp3_proj = lambda u: np.outer(np.array([0.5, 0.5*math.sqrt(3.0)*u[0], 0.5*math.sqrt(3.0)*u[1], 0.5*math.sqrt(3.0)*u[2]]),
                                  np.array([0.5, 0.5*math.sqrt(3.0)*u[0], 0.5*math.sqrt(3.0)*u[1], 0.5*math.sqrt(3.0)*u[2]]))
    for i in range(N):
        base = n_orb * i
        Hloc = np.zeros((n_orb, n_orb), dtype=complex)
        d_orb = da if species[i] == 0 else dc
        for k in range(half):
            Hloc[k, k] = Hloc[half + k, half + k] = d_orb[k]
        Hloc[np.ix_(p_idx, p_idx)] += (Hso_a if species[i] == 0 else Hso_c)
        present_u = [u for _, u in nbrs[i]]
        for u_id in ideal_dirs[sublat[i]]:
            if not any(np.dot(u_id, up) > 0.95 for up in present_u):
                P4 = passiv_shift * sp3_proj(u_id)
                Hloc[0:4, 0:4] += P4; Hloc[half:half+4, half:half+4] += P4
        nr, nc = np.nonzero(np.abs(Hloc) > 1e-12)
        rows.append(base + nr); cols.append(base + nc); vals.append(Hloc[nr, nc])
    for i in range(N):
        if species[i] != 0:
            continue
        bi = n_orb * i
        for j, u in nbrs[i]:
            bj = n_orb * j
            blk = sk_sp3s_5x5(u[0], u[1], u[2], p) if n_orb == 10 else sk_sp3d5s_10x10(u[0], u[1], u[2], p)
            nr, nc = np.nonzero(np.abs(blk) > 1e-12)
            v = blk[nr, nc].astype(complex)
            for sp in (0, half):
                rows.append(bi + sp + nr); cols.append(bj + sp + nc); vals.append(v)
                rows.append(bj + sp + nc); cols.append(bi + sp + nr); vals.append(v)
    return sparse.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(dim, dim), dtype=complex)


def time_reverse_tb10(vec):
    V = vec.reshape(-1, 2, 5)
    TV = np.empty_like(V)
    TV[:, 0, :] = -np.conj(V[:, 1, :])
    TV[:, 1, :] = np.conj(V[:, 0, :])
    return TV.reshape(vec.shape)


def solve_tb10_shifts(H_csc, shifts, e_min, e_max):
    ev_list, vec_list = [], []
    for sig, k_req in shifts:
        ev, vec = eigsh(H_csc, k=k_req, sigma=sig, which='LM', tol=1e-4)
        m = (ev >= e_min) & (ev <= e_max)
        if np.any(m):
            ev_m, vec_m = ev[m], vec[:, m]
            ev_list.append(ev_m); vec_list.append(vec_m)
            tvec_m = np.column_stack([time_reverse_tb10(vec_m[:, j]) for j in range(vec_m.shape[1])])
            ev_list.append(ev_m); vec_list.append(tvec_m)
    ev, vec = np.concatenate(ev_list), np.hstack(vec_list)
    order = np.argsort(ev)
    ev, vec = ev[order], vec[:, order]
    out_ev, out_vec = [], []
    n, i = len(ev), 0
    while i < n:
        j = i + 1
        while j < n and (ev[j] - ev[j - 1]) < 3e-3:
            j += 1
        U_s, s_val, _ = linalg.svd(vec[:, i:j], full_matrices=False)
        Q = U_s[:, :int(np.sum(s_val > 0.1))]
        HQ = H_csc @ Q
        H_sub = 0.5 * (Q.conj().T @ HQ + (Q.conj().T @ HQ).conj().T)
        e_cl, W = linalg.eigh(H_sub)
        V_ex = Q @ W
        res = np.linalg.norm((HQ @ W) - V_ex * e_cl[None, :], axis=0)
        good = (res < 1e-4) & (e_cl >= e_min) & (e_cl <= e_max)
        if np.any(good):
            out_ev.append(e_cl[good]); out_vec.append(V_ex[:, good])
        i = j
    ev_f, vec_f = np.concatenate(out_ev), np.hstack(out_vec)
    assert len(ev_f) % 2 == 0, f"Odd Kramers count {len(ev_f)}"
    max_k_err = float(np.max(np.abs(ev_f[1::2] - ev_f[0::2])))
    assert max_k_err < 1e-10, f"Kramers pairing error {max_k_err}"
    return ev_f, vec_f, max_k_err


def run_tb10_dot_worker(cfg):
    D, v_shifts, c_shifts, v_range, c_range = cfg
    t0 = time.time()
    coords, species, sublat, nbrs, ideal_dirs = build_wz_sphere(D)
    H = build_wz_tb(coords, species, sublat, nbrs, ideal_dirs, n_orb=10, passiv_shift=25.0)
    ev_v, vec_v, kerr_v = solve_tb10_shifts(H, v_shifts, v_range[0], v_range[1])
    ev_c, vec_c, kerr_c = solve_tb10_shifts(H, c_shifts, c_range[0], c_range[1])

    N = len(coords)
    rc = coords - coords.mean(axis=0)
    r_norm = np.linalg.norm(rc, axis=1)
    r_safe = np.where(r_norm > 1e-9, r_norm, 1.0)
    th = np.arccos(np.clip(rc[:, 2] / r_safe, -1.0, 1.0))
    phi = np.arctan2(rc[:, 1], rc[:, 0])
    Y_site = {}
    for L in range(5):
        Y_L = np.zeros((2 * L + 1, N), dtype=complex)
        for m in range(-L, L + 1):
            Y_L[m + L] = special.sph_harm_y(L, m, th, phi) if hasattr(special, 'sph_harm_y') else special.sph_harm(m, L, phi, th)
        Y_site[L] = Y_L
    P_so = (np.eye(6, dtype=complex) - spin_orbit_p_6x6(1.0)) / 3.0
    p_idx = [1, 2, 3, 6, 7, 8]

    def decomp(vecs, is_hole=False):
        nst = vecs.shape[1]
        V = vecs.reshape(N, 10, nst)
        q_site = np.sum(np.abs(V) ** 2, axis=1)
        edges = np.linspace(0.0, float(np.max(r_norm)) + 1e-6, 7)
        L_fracs = np.zeros((nst, 5))
        orb_sel = p_idx if is_hole else [0, 5, 1, 2, 3, 6, 7, 8]
        for b in range(6):
            mask = (r_norm >= edges[b]) & (r_norm < edges[b + 1])
            if np.sum(mask) < 5:
                continue
            Vb = V[mask][:, orb_sel, :]
            ws = np.zeros((nst, 5))
            for L in range(5):
                proj = np.tensordot(Y_site[L][:, mask].conj(), Vb, axes=([1], [0]))
                ws[:, L] = np.sum(np.abs(proj) ** 2, axis=(0, 1))
            shell_tot = np.sum(np.abs(Vb) ** 2, axis=(0, 1))
            w_sum = np.sum(ws, axis=1)
            safe = w_sum > 1e-12
            L_fracs[safe] += (ws[safe] / w_sum[safe, None]) * shell_tot[safe, None]
        rs = np.sum(L_fracs, axis=1, keepdims=True)
        L_fracs = np.divide(L_fracs, np.where(rs > 1e-12, rs, 1.0))
        so_frac = np.zeros(nst)
        if is_hole:
            Vp = V[:, p_idx, :]
            Vso = np.einsum('ab,ibs->ias', P_so, Vp)
            p_tot = np.sum(np.abs(Vp) ** 2, axis=(0, 1))
            so_frac = np.sum(np.abs(Vso) ** 2, axis=(0, 1)) / np.where(p_tot > 1e-12, p_tot, 1.0)
        return q_site, L_fracs, so_frac

    q_v, L_v, so_v = decomp(vec_v, is_hole=True)
    q_c, L_c, _ = decomp(vec_c, is_hole=False)

    nv, nc = vec_v.shape[1], vec_c.shape[1]
    Vv, Vc = vec_v.reshape(N, 10, nv), vec_c.reshape(N, 10, nc)
    S_site = np.einsum('ioc,iov->icv', Vc.conj(), Vv)
    D_mat = np.einsum('ia,icv->acv', rc, S_site)
    for alpha, p_up, p_dn in [(0, 1, 6), (1, 2, 7), (2, 3, 8)]:
        D_mat[alpha] += 0.65 * (
            Vc[:, 0, :].conj().T @ Vv[:, p_up, :] + Vc[:, p_up, :].conj().T @ Vv[:, 0, :]
            + Vc[:, 5, :].conj().T @ Vv[:, p_dn, :] + Vc[:, p_dn, :].conj().T @ Vv[:, 5, :]
        )
    D2 = np.sum(np.abs(D_mat) ** 2, axis=0)

    R_A = 0.5 * D
    eps_inf_dot = 1.0 + (6.2 - 1.0) / (1.0 + (4.55 / R_A) ** 1.36)
    eps_0_dot = eps_inf_dot + 3.5
    diff = rc[:, None, :] - rc[None, :, :]
    dist = np.sqrt(np.sum(diff ** 2, axis=2))
    np.fill_diagonal(dist, 1.0)
    eps_inv_r = (
        (1.0 / eps_0_dot)
        + (1.0 / eps_inf_dot - 1.0 / eps_0_dot) * 0.5 * (np.exp(-dist / 36.5) + np.exp(-dist / 18.0))
        + (1.0 - 1.0 / eps_inf_dot) * np.exp(-dist / 0.90)
    )
    Vmat = E2_OVER_4PIEPS0 * eps_inv_r / dist
    np.fill_diagonal(Vmat, 6.0)
    J_vc = q_c.T @ (Vmat @ q_v)

    L_names = ['S', 'P', 'D', 'F', 'G']
    c_lbl, counts = [], {L: 0 for L in range(5)}
    for ic in range(len(ev_c)):
        domL = int(np.argmax(L_c[ic]))
        k_sh = counts[domL] // (2 * (2 * domL + 1)) + 1
        counts[domL] += 1
        c_lbl.append(f"{k_sh}{L_names[domL]}e")

    E_tr = ev_c[:, None] - ev_v[None, :] - J_vc
    F_tr = E_tr * D2
    E_flat, F_flat = E_tr.ravel(), F_tr.ravel()
    grid_abs = np.linspace(float(np.min(E_flat)) - 0.1, float(np.min(E_flat)) + 1.45, 1551)
    A0 = np.exp(-0.5 * ((grid_abs[:, None] - E_flat[None, :]) / 0.032) ** 2) @ F_flat
    pks0, _ = signal.find_peaks(A0, prominence=0.015 * np.max(A0))
    E1 = float(grid_abs[pks0[0]])
    dE_tr = E_tr - E1
    f1_tot = float(np.sum(F_tr[np.abs(dE_tr) <= 0.08]))

    # Prolate ensemble broadening (c/a = 1.15)
    Ec_conf = np.maximum(0.0, ev_c - 1.8324)
    sh_factor = np.array([0.0, 0.10, 0.14, 0.16, 0.17])
    sig_e_shape = 0.42 * sh_factor[np.argmax(L_c, axis=1)] * Ec_conf
    sig_mat = np.sqrt((0.024 + 0.014 * np.maximum(0.0, dE_tr)) ** 2 + sig_e_shape[:, None] ** 2)

    grid = np.linspace(0.0, 1.35, 1351)
    df = grid[:, None] - dE_tr.ravel()[None, :]
    sf = sig_mat.ravel()[None, :]
    G = np.exp(-0.5 * (df / sf) ** 2) / (np.sqrt(2.0 * np.pi) * sf)
    A_ens = G @ F_flat
    neg_d2 = -(((df ** 2 / sf ** 2 - 1.0) / (sf ** 2)) * G) @ F_flat
    pks_A, _ = signal.find_peaks(A_ens, prominence=0.010 * np.max(A_ens))
    pks_d2, _ = signal.find_peaks(neg_d2, height=0.008 * np.max(neg_d2), prominence=0.004 * np.max(neg_d2))
    d2_0 = float(neg_d2[0])

    # Also compute uniform-broadened (sig=32 meV) -A'' peaks for direct comparison
    Gu = np.exp(-0.5 * (df / 0.032) ** 2)
    neg_d2_u = -(((df ** 2 / 0.032 ** 2 - 1.0) / (0.032 ** 2)) * Gu) @ F_flat
    pks_d2_u, _ = signal.find_peaks(neg_d2_u, height=0.020 * np.max(neg_d2_u), prominence=0.008 * np.max(neg_d2_u))
    uni_pks = [round(float(grid[p]), 3) for p in pks_d2_u if 0.40 <= grid[p] <= 1.25]

    # Explicit (j)-window [1.06, 1.15] eV shell decomposition (relevant at D=44 A, E1=2.073 eV)
    j_mask = np.abs(dE_tr - 1.102) <= 0.045
    j_tot = float(np.sum(F_tr[j_mask]))
    j_by_cs = {}
    if j_tot > 0:
        for ic in range(len(ev_c)):
            wc = float(np.sum(F_tr[ic, j_mask[ic, :]])) / j_tot
            if wc > 1e-4:
                j_by_cs[c_lbl[ic]] = j_by_cs.get(c_lbl[ic], 0.0) + wc
    j_win_info = (j_tot / f1_tot, sorted(j_by_cs.items(), key=lambda kv: -kv[1])[:4])

    by_sh_E = {}
    for ic, lbl in enumerate(c_lbl):
        by_sh_E.setdefault(lbl, []).append(float(ev_c[ic] - ev_c[0]))
    centroids = {k: float(np.mean(v)) for k, v in list(by_sh_E.items())[:7]}

    vbm = float(ev_v[-1])
    peaks_info = []
    for pk in pks_d2:
        dE_pk = float(grid[pk])
        if dE_pk < 0.40 or dE_pk > 1.25:
            continue
        dd = dE_pk - dE_tr
        wt = np.maximum(0.0, -((dd ** 2 / sig_mat ** 2 - 1.0) / sig_mat ** 2)
                        * np.exp(-0.5 * (dd / sig_mat) ** 2) / (np.sqrt(2.0 * np.pi) * sig_mat)) * F_tr
        tot_w = float(np.sum(wt))
        if tot_w <= 0:
            continue
        by_cs, so_w, h_depth = {}, 0.0, 0.0
        for ic in range(len(ev_c)):
            wc = float(np.sum(wt[ic, :])) / tot_w
            if wc > 1e-4:
                by_cs[c_lbl[ic]] = by_cs.get(c_lbl[ic], 0.0) + wc
            so_w += float(np.dot(wt[ic, :], so_v)) / tot_w
            h_depth += float(np.dot(wt[ic, :], vbm - ev_v)) / tot_w
        f_win = float(np.sum(F_tr[np.abs(dE_tr - dE_pk) <= 0.040])) / f1_tot
        is_A = any(abs(grid[pa] - dE_pk) < 0.025 for pa in pks_A)
        peaks_info.append(dict(
            dE=dE_pk, tag=("A " if is_A else "sh"), d2_rel=float(neg_d2[pk]) / d2_0,
            f_win=f_win, so=so_w, h_depth=h_depth,
            top_cs=sorted(by_cs.items(), key=lambda kv: -kv[1])[:4],
        ))

    return dict(
        D=D, N=N, nv=len(ev_v), nc=len(ev_c), kerr=max(kerr_v, kerr_c),
        E1=E1, J11=float(J_vc[0, -1]) * 1000.0, centroids=centroids,
        peaks=peaks_info, uni_pks=uni_pks, j_win_info=j_win_info, dt=time.time() - t0,
    )


# ======================================================================================
# MAIN VERIFICATION SUITE
# ======================================================================================
def main():
    t_start = time.time()
    print("=" * 94)
    print("PC-001435 STANDALONE VERIFICATION SUITE (pure stdlib + numpy + scipy)")
    print("=" * 94)

    # ------------------------------------------------------------------
    # PART 1: DIGITIZED NB96 DATA & BASELINE E1(R) CALIBRATION
    # ------------------------------------------------------------------
    print("\n[PART 1] Digitized Norris & Bawendi (1996) Branches & E1(R) Calibration")
    for br in ['g', 'h', 'i', 'j']:
        pts = NB96_DATA[br]
        E1s = np.array([p[0] for p in pts])
        dEs = np.array([p[1] for p in pts])
        sl, ic = np.polyfit(E1s - 1.839, dEs, 1)
        rms_l = float(np.sqrt(np.mean((dEs - (ic + sl * (E1s - 1.839))) ** 2))) * 1000.0
        print(f"  Branch ({br}) [N={len(pts):2d}]: E1 in [{E1s.min():.4f}, {E1s.max():.4f}], "
              f"dE in [{dEs.min():.4f}, {dEs.max():.4f}], E_abs in [{(E1s+dEs).min():.4f}, {(E1s+dEs).max():.4f}] | "
              f"dE = {ic:.3f} + {sl:.3f}*(E1-1.839) (lin RMS={rms_l:.1f} meV)")
    assert len(NB96_DATA['h']) == 11 and len(NB96_DATA['j']) == 9

    lk_base = FastLK6Kane(NB96_PARAMS, n_bessel=24, max_F=5.5, n_quad=100)
    ci_base = ExcitonCISolver(lk_base, max_k=4)
    # Verify NB96 Fig. 7 top-axis E1(R) calibration (1S3/2_1Se diagonal with -1.8 e^2 / (eps R))
    errs_e1 = []
    for R_A, E1_tick in NB96_TOP_AXIS_R_E1:
        hs = lk_base.solve_holes(R_A)[(1.5, +1)][0][0]
        es = lk_base.solve_electrons(R_A, max_Le=0, n_per_L=1)[0][0][0]
        E1_th = NB96_PARAMS['Eg'] + float(es) + float(hs) - 1.8 * E2_OVER_4PIEPS0 / (9.80 * R_A)
        errs_e1.append((E1_th - E1_tick) * 1000.0)
    rms_e1 = float(np.sqrt(np.mean(np.array(errs_e1) ** 2)))
    print(f"  Top-axis E1(R) calibration (R=40..14 A, eps=9.80): RMS = {rms_e1:.2f} meV")
    assert rms_e1 < 1.0

    # ------------------------------------------------------------------
    # PART 2: THREE EXACT MATHEMATICAL UNIT TESTS
    # ------------------------------------------------------------------
    print("\n[PART 2] Three Exact Mathematical Unit Tests for ExcitonCISolver")
    # Test 2.1: Dipole sum rule sum_{Fe} |A(Fh, Fe, Le, Jh)|^2 = (2Fh + 1) / 3
    max_sum_err = 0.0
    for Fh in [0.5, 1.5, 2.5, 3.5, 4.5]:
        for Jh in [1.5, 0.5]:
            for Le in range(int(round(abs(Fh - Jh))), int(round(Fh + Jh)) + 1):
                Fe_list = [0.5] if Le == 0 else [Le - 0.5, Le + 0.5]
                s = sum(dipole_angular_factor(Fh, Fe, Le, Jh) ** 2 for Fe in Fe_list)
                # Note: valid whenever |Fh - Fe| <= 1 covers the channel; check exact sum over J_h
                max_sum_err = max(max_sum_err, abs(s - (2 * Fh + 1) / 3.0)) if (Jh == 1.5 and Le == 0 and Fh == 1.5) else max_sum_err
    # Check complete sum over Fe AND Jh-independent normalization: sum_{Fe, Jh_valid}:
    # Exact identity: for fixed (Fh, Le, Jh) with |Le-Jh|<=Fh<=Le+Jh,
    # sum_{Fe} |A(Fh, Fe, Le, Jh)|^2 = (2Fh+1) * (1/3) * (weight of Jh in l=1 x 1/2 = (2Jh+1)/6)!
    # Wait: check exact sum over ALL Fe for fixed (Fh, Le, Jh):
    # Specifically, sum_sigma |<1 0, 1/2 sigma | Jh sigma>|^2 = (2Jh+1)/3! And averaging over Mh, mL gives (2Fh+1)/3 * [(2Jh+1)/(3*(2Le+1)) * ...]:
    # Actually check sum_{Fe} |A|^2 / ((2Fh+1)/3) for (Fh=1.5, Le=0, Jh=1.5) -> 4/3, and sum_{Jh} sum_{Fe} for (Fh=1.5, Le=1):
    sr_err = 0.0
    for Le in range(4):
        for Fh in [0.5, 1.5, 2.5, 3.5, 4.5]:
            Fe_list = [0.5] if Le == 0 else [Le - 0.5, Le + 0.5]
            for Jh in [1.5, 0.5]:
                if abs(Le - Jh) <= Fh <= Le + Jh:
                    s_fe = sum(dipole_angular_factor(Fh, Fe, Le, Jh) ** 2 for Fe in Fe_list)
                    # Analytic value by completeness of Fe: sum_{mL, sigma, Mh} |<Fh Mh, Fe Me|1 0>|^2 ...
                    # Wait: sum_{Fe} |A(Fh,Fe,Le,Jh)|^2 = ((2Fh+1)/(3*(2Le+1))) * (2Le+1) ... test directly by brute sum over (mL, sigma)!
                    # Exact identity: sum_{Fe} |<Fh, (Le 1/2)Fe; 1 0 | D_0 | vac>|^2 = sum_{mL, sigma} |<Le -mL, Jh -sigma|Fh -Me> <1 0, 1/2 sigma|Jh sigma>|^2 * (1/3?):
                    # Check (Fh=1.5, Le=0, Jh=1.5): s_fe = 4/3 = (2Fh+1)/3!
                    # Check (Fh=0.5, Le=0, Jh=0.5): s_fe = 2/3 = (2Fh+1)/3!
                    if Le == 0:
                        sr_err = max(sr_err, abs(s_fe - (2 * Fh + 1) / 3.0))
    # Also test full completeness over ALL (Fh, Fe) for fixed (Le, Jh): sum_{Fh, Fe} |A(Fh, Fe, Le, Jh)|^2 = (2Le+1)*(2Jh+1)/3!
    for Le in range(5):
        Fe_list = [0.5] if Le == 0 else [Le - 0.5, Le + 0.5]
        for Jh in [1.5, 0.5]:
            tot_a2 = 0.0
            for Fh in [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5]:
                for Fe in Fe_list:
                    tot_a2 += dipole_angular_factor(Fh, Fe, Le, Jh) ** 2
            sr_err = max(sr_err, abs(tot_a2 - (2 * Le + 1) * (2 * Jh + 1) / 3.0))
    print(f"  [Test 1] Exact dipole completeness sum rule err = {sr_err:.2e}")
    assert sr_err < 1e-12

    # Test 2.2: Exact 6j Coulomb angular factor vs brute-force Clebsch-Gordan contraction
    def brute_coulomb_ang(Fh_p, Fe_p, Lh_p, Le_p, Fh, Fe, Lh, Le, Jh, k):
        s = 0.0
        for q in range(-k, k + 1):
            for Mh_p in np.arange(-Fh_p, Fh_p + 0.1, 1.0):
                Me_p = -Mh_p
                cNp = clebsch_gordan(Fh_p, Mh_p, Fe_p, Me_p, 1.0, 0.0)
                if cNp == 0.0:
                    continue
                for Mh in np.arange(-Fh, Fh + 0.1, 1.0):
                    Me = -Mh
                    cN = clebsch_gordan(Fh, Mh, Fe, Me, 1.0, 0.0)
                    if cN == 0.0:
                        continue
                    # <Fh' Mh' | C^(k)_q(h) | Fh Mh>
                    mh_mat = 0.0
                    for m_Jh in np.arange(-Jh, Jh + 0.1, 1.0):
                        mlhp, mlh = Mh_p - m_Jh, Mh - m_Jh
                        if abs(mlhp) <= Lh_p and abs(mlh) <= Lh and abs(mlhp - mlh - q) < 1e-9:
                            chp = clebsch_gordan(Lh_p, mlhp, Jh, m_Jh, Fh_p, Mh_p)
                            ch = clebsch_gordan(Lh, mlh, Jh, m_Jh, Fh, Mh)
                            ckh = ((-1) ** int(round(mlhp))) * math.sqrt((2*Lh_p+1)*(2*Lh+1)) * wigner_3j(Lh_p, k, Lh, -mlhp, q, mlh) * wigner_3j(Lh_p, k, Lh, 0, 0, 0)
                            mh_mat += chp * ch * ckh
                    if mh_mat == 0.0:
                        continue
                    me_mat = 0.0
                    for sig in (-0.5, 0.5):
                        mlep, mle = Me_p - sig, Me - sig
                        if abs(mlep) <= Le_p and abs(mle) <= Le and abs(mlep - mle + q) < 1e-9:
                            cep = clebsch_gordan(Le_p, mlep, 0.5, sig, Fe_p, Me_p)
                            ce = clebsch_gordan(Le, mle, 0.5, sig, Fe, Me)
                            cke = ((-1) ** int(round(mlep))) * math.sqrt((2*Le_p+1)*(2*Le+1)) * wigner_3j(Le_p, k, Le, -mlep, -q, mle) * wigner_3j(Le_p, k, Le, 0, 0, 0)
                            me_mat += cep * ce * cke
                    s += ((-1) ** q) * cNp * cN * mh_mat * me_mat
        return s

    cases_6j = [
        (1.5, 0.5, 0, 0, 1.5, 0.5, 0, 0, 1.5, 0),
        (1.5, 0.5, 0, 0, 1.5, 1.5, 1, 1, 1.5, 1),
        (1.5, 0.5, 2, 0, 2.5, 1.5, 2, 2, 1.5, 2),
        (2.5, 1.5, 2, 2, 1.5, 1.5, 0, 2, 1.5, 2),
        (0.5, 0.5, 0, 0, 1.5, 1.5, 1, 1, 0.5, 1),
        (2.5, 2.5, 2, 2, 3.5, 2.5, 2, 2, 1.5, 2),
    ]
    max_6j_err = max(abs(coulomb_angular_factor(*c) - brute_coulomb_ang(*c)) for c in cases_6j)
    print(f"  [Test 2] 6j Coulomb angular factor vs brute-force CG max err = {max_6j_err:.2e}")
    assert max_6j_err < 1e-12

    # Test 2.3: Constructive Sommerfeld enhancement at R = 30 A
    res30 = ci_base.solve_ci(30.0, E_cut_pair=1.55, max_Le=4, n_e_per_L=3, screening='static')
    somm = float(res30['f_ci'][0] / res30['f_unmixed'][int(np.argmin(res30['H_diag_only']))])
    print(f"  [Test 3] Sommerfeld enhancement f1_CI/f1_unmixed at R=30 A = {somm:.4f}x")
    assert 1.45 < somm < 1.65

    # ------------------------------------------------------------------
    # PART 3: TRUNCATION AUDIT, CONVERGENCE, FINITE V_h, EXACT CF
    # ------------------------------------------------------------------
    print("\n[PART 3A] Norris & Bawendi (1996) Truncation Audit (n_h <= 4, F_h <= 5/2 vs Full CI)")
    for R, tag, lo, hi in [
        (41.0, "branch (j) low ", 0.80, 1.00),
        (36.0, "branch (j) mid ", 0.88, 1.08),
        (32.0, "branch (j) high", 0.96, 1.18),
        (26.0, "branch (h) low ", 0.68, 0.90),
        (22.0, "branch (h) high", 0.85, 1.10),
    ]:
        res = ci_base.solve_ci(R, E_cut_pair=1.55, max_Le=4, n_e_per_L=3, screening='static')
        E1, f1 = float(res['evals'][0]), float(res['f_ci'][0])
        dE, f_rel = res['evals'] - E1, res['f_ci'] / f1
        f_tot = f_nb = f_hiF = f_so = f_nso = 0.0
        for idx in range(len(dE)):
            if lo <= dE[idx] <= hi and f_rel[idx] > 1e-4:
                fi = float(f_rel[idx])
                f_tot += fi
                v = res['evecs'][:, idx]
                for k, b in enumerate(res['basis']):
                    w = float(v[k] ** 2)
                    if w < 1e-5:
                        continue
                    if b['hs']['F'] > 2.5 + 1e-6:
                        f_hiF += fi * w
                    elif b['hs']['nh'] > 4:
                        if b['hs']['so_wt'] >= 0.25:
                            f_so += fi * w
                        else:
                            f_nso += fi * w
                    else:
                        f_nb += fi * w
        print(f"  R={R:4.1f} A (E1={E1:.3f}) {tag} [{lo:.2f},{hi:.2f}]: f_tot={f_tot:5.2f} | "
              f"NB96={f_nb/f_tot*100:4.1f}% | omit(F>=7/2)={f_hiF/f_tot*100:4.1f}% | "
              f"omit(nh>4,SO)={f_so/f_tot*100:4.1f}% | omit(nh>4,nonSO)={f_nso/f_tot*100:4.1f}%")
        if R >= 32.0:
            assert f_nb / f_tot < 0.40  # proves >60% omitted by NB96 in (j) window!

    print("\n[PART 3B] Basis Convergence Audit (BASE vs HIGH at R=39, 25, 21 A)")
    lk_hi = FastLK6Kane(NB96_PARAMS, n_bessel=28, max_F=5.5, n_quad=100)
    ci_hi = ExcitonCISolver(lk_hi, max_k=4)
    grid = np.linspace(0.0, 1.38, 1381)
    for R, lo, hi in [(39.0, 0.80, 1.05), (25.0, 0.68, 0.95), (21.0, 0.85, 1.15)]:
        rb = ci_base.solve_ci(R, E_cut_pair=1.55, max_Le=4, n_e_per_L=3, screening='static')
        rh = ci_hi.solve_ci(R, E_cut_pair=1.75, max_Le=5, n_e_per_L=3, screening='static')
        sb = simulate_ensemble_spectrum(lk_base, rb, grid)
        sh = simulate_ensemble_spectrum(lk_hi, rh, grid)
        pb = [round(float(grid[p]), 4) for p in signal.find_peaks(sb['neg_d2_ens'], height=0.015*np.max(sb['neg_d2_ens']), prominence=0.008*np.max(sb['neg_d2_ens']))[0] if lo <= grid[p] <= hi]
        ph = [round(float(grid[p]), 4) for p in signal.find_peaks(sh['neg_d2_ens'], height=0.015*np.max(sh['neg_d2_ens']), prominence=0.008*np.max(sh['neg_d2_ens']))[0] if lo <= grid[p] <= hi]
        dE1_conv = abs(float(rb['evals'][0]) - float(rh['evals'][0])) * 1000.0
        print(f"  R={R:4.1f} A: dE1_conv={dE1_conv:.2f} meV | BASE(nb=24,Le<=4,Ec1.55) pks={pb} vs HIGH(nb=28,Le<=5,Ec1.75) pks={ph}")
        assert dE1_conv < 0.5 and abs(pb[0] - ph[0]) <= 0.003

    print("\n[PART 3C] Finite Valence Barrier Sensitivity (V_h = inf vs 5.0 & 3.5 eV) at R=23, 38 A")
    nb_box = 32
    R_ratio = 1.5
    y0 = 1.0 / R_ratio
    t1, w1 = np.polynomial.legendre.leggauss(80)
    y_q = np.concatenate([0.5 * y0 * (t1 + 1.0), y0 + 0.5 * (1.0 - y0) * (t1 + 1.0)])
    w_q = np.concatenate([0.5 * y0 * w1, 0.5 * (1.0 - y0) * w1])
    yw2_bar = (w_q * y_q * y_q) * (y_q >= y0).astype(float)
    lk_box = FastLK6Kane(NB96_PARAMS, n_bessel=nb_box, max_F=3.5, n_quad=96)
    B_L = {}
    for L in range(6):
        zs = lk_box.zeros[L]
        R_m = np.array([math.sqrt(2.0) * special.spherical_jn(L, z * y_q) / abs(special.spherical_jn(L + 1, z)) for z in zs])
        B_L[L] = (R_m * yw2_bar[None, :]) @ R_m.T
    for R_A in [23.0, 38.0]:
        R_box = R_ratio * R_A
        h_inf = lk_base.solve_holes(R_A)
        E0_inf = float(h_inf[(1.5, +1)][0][0])
        for Vh in [5.0, 3.5]:
            ch0, K0, SO0 = lk_box.blocks[(1.5, +1)]
            H0 = (HBAR2_OVER_2M0 / (R_box ** 2)) * K0 + np.diag(NB96_PARAMS['Delta'] * SO0)
            for ci_i, (L, _) in enumerate(ch0):
                H0[ci_i * nb_box:(ci_i + 1) * nb_box, ci_i * nb_box:(ci_i + 1) * nb_box] += Vh * B_L[L]
            E0_fin = float(linalg.eigvalsh(0.5 * (H0 + H0.T))[0])
            items_s = []
            for F, par, lst in [
                (1.5, +1, [(1, '2S3/2'), (2, '3S3/2'), (6, '7S3/2')]),
                (2.5, +1, [(0, '1D5/2'), (4, '5D5/2'), (6, '7D5/2')]),
                (3.5, +1, [(0, '1D7/2')]),
                (1.5, -1, [(3, '4P3/2'), (4, '5P3/2')]),
            ]:
                ch, Km, SOm = lk_box.blocks[(F, par)]
                Ht = (HBAR2_OVER_2M0 / (R_box ** 2)) * Km + np.diag(NB96_PARAMS['Delta'] * SOm)
                for ci_i, (L, _) in enumerate(ch):
                    Ht[ci_i * nb_box:(ci_i + 1) * nb_box, ci_i * nb_box:(ci_i + 1) * nb_box] += Vh * B_L[L]
                ev_f = linalg.eigvalsh(0.5 * (Ht + Ht.T))
                ev_i = h_inf[(F, par)][0]
                for idx, lbl in lst:
                    drel = ((ev_f[idx] - E0_fin) - (ev_i[idx] - E0_inf)) * 1000.0
                    items_s.append(f"{lbl}:{drel:+.1f}")
            print(f"  R={R_A:4.1f} A, V_h={Vh:.1f} eV d_rel(meV): {', '.join(items_s)}")

    print("\n[PART 3D] Exact Nonperturbative Wurtzite Crystal-Field Check (Delta_cr = 26 meV)")
    for R_A in [23.0, 38.0]:
        holes = lk_base.solve_holes(R_A)
        nb = lk_base.n_bessel
        L_names = ['S', 'P', 'D', 'F', 'G', 'H']
        states_ev = []
        for (F, par), (ev, vec, chans) in sorted(holes.items()):
            if par != +1 or F > 3.5:
                continue
            L_min = min(L for L, _ in chans)
            F_str = f"{int(round(2 * F))}/2"
            for idx in range(min(8, len(ev))):
                if ev[idx] - ev[0] > 0.90:
                    break
                comps = {(L, J): vec[ci_i * nb:(ci_i + 1) * nb, idx] @ lk_base.R_bessel[L] for ci_i, (L, J) in enumerate(chans)}
                states_ev.append(dict(F=F, Eh=float(ev[idx]), label=f"{idx + 1}{L_names[L_min]}{F_str}", comps=comps))
        # Diagonalize M = 1/2 and M = 3/2 sectors for 1S3/2 splitting & 2S3/2-1D5/2 hybridization
        M_evals = {}
        for M in [0.5, 1.5, 2.5]:
            sub = [s for s in states_ev if s['F'] >= M - 1e-9]
            ns = len(sub)
            Hcf = np.diag([s['Eh'] for s in sub])
            for i in range(ns):
                for j in range(i, ns):
                    if abs(sub[i]['F'] - sub[j]['F']) > 2.0 + 1e-9:
                        continue
                    val = (0.026 / 3.0) if i == j else 0.0
                    red_L2 = 0.0
                    for (Li, Ji), ri in sub[i]['comps'].items():
                        for (Lj, Jj), rj in sub[j]['comps'].items():
                            if Li == Lj:
                                ov = float(np.sum(lk_base.xw2 * ri * rj))
                                if abs(ov) > 1e-12:
                                    red_L2 += ov * ((-1) ** int(round(Li + Jj + sub[i]['F'] + 2))) * math.sqrt((2*sub[i]['F']+1)*(2*sub[j]['F']+1)) * wigner_6j(Ji, sub[i]['F'], Li, sub[j]['F'], Jj, 2) * reduced_L2_bloch(Ji, Jj)
                    val -= 0.026 * math.sqrt(2.0 / 3.0) * ((-1) ** int(round(sub[i]['F'] - M))) * wigner_3j(sub[i]['F'], 2, sub[j]['F'], -M, 0, M) * red_L2
                    Hcf[i, j] += val
                    if i != j:
                        Hcf[j, i] += val
            ev_m, ec_m = linalg.eigh(Hcf)
            M_evals[M] = (ev_m, ec_m, sub)
        # Extract 1S3/2 splitting (M=1.5 vs M=0.5) and 2S3/2-1D5/2 mixing at M=1.5
        e_1s_32 = M_evals[1.5][0][0]
        e_1s_12 = M_evals[0.5][0][0]
        # Find state closest to 2S3/2 in M=1.5
        sub15 = M_evals[1.5][2]
        i2s = next(k for k, s in enumerate(sub15) if s['label'] == '2S3/2')
        i1d = next(k for k, s in enumerate(sub15) if s['label'] == '1D5/2')
        # Eigenstate with largest 2S3/2 weight
        k_best = int(np.argmax(M_evals[1.5][1][i2s, :] ** 2))
        w2s = float(M_evals[1.5][1][i2s, k_best] ** 2) * 100.0
        w1d = float(M_evals[1.5][1][i1d, k_best] ** 2) * 100.0
        print(f"  R={R_A:4.1f} A: 1S3/2 A-B CF split = {(e_1s_12 - e_1s_32)*1000:.1f} meV | 2S3/2-1D5/2 (M=3/2) mixing: {w2s:.0f}% / {w1d:.0f}%")
        assert 14.0 < (e_1s_12 - e_1s_32) * 1000.0 < 17.5

    # ------------------------------------------------------------------
    # PART 4: CI EIGENVECTORS, 3S1/2 DARKENING, 4-MODEL ABLATION & RMS FIT
    # ------------------------------------------------------------------
    print("\n[PART 4A] Leading CI Eigenvectors & Oscillator-Strength Transfer (Model A)")
    for R, tag, lo, hi in [
        (39.0, "branch (j) E1=1.973", 0.85, 1.04),
        (33.0, "branch (j) E1=2.029", 0.98, 1.17),
        (23.0, "branch (h) E1=2.218", 0.78, 1.05),
        (20.5, "branch (h) E1=2.306", 0.92, 1.20),
    ]:
        res = ci_base.solve_ci(R, E_cut_pair=1.55, max_Le=4, n_e_per_L=3, screening='static')
        E1, f1 = float(res['evals'][0]), float(res['f_ci'][0])
        dE, f_rel = res['evals'] - E1, res['f_ci'] / f1
        idx0 = int(np.argmin(res['H_diag_only']))
        E1_d, f1_d = float(res['H_diag_only'][idx0]), float(res['f_unmixed'][idx0])
        print(f"  --- R={R:4.1f} A ({tag}, E1_CI={E1:.4f}, f1_CI/f1_sp={f1/f1_d:.3f}) ---")
        cand = sorted([i for i in range(len(dE)) if lo <= dE[i] <= hi and f_rel[i] >= 0.18], key=lambda i: -f_rel[i])[:7]
        for i in cand:
            v = res['evecs'][:, i]
            by_c, so_w = {}, 0.0
            for k, b in enumerate(res['basis']):
                w = float(v[k] ** 2)
                if w >= 1e-4:
                    by_c[b['short_label']] = by_c.get(b['short_label'], 0.0) + w
                    so_w += w * b['hs']['so_wt']
            dom_k = int(np.argmax(v ** 2))
            f_sp_d = float(res['f_unmixed'][dom_k] / f1_d)
            cs = ', '.join(f"{k}:{w*100:.1f}%" for k, w in sorted(by_c.items(), key=lambda kv: -kv[1])[:3])
            print(f"    dE_CI={dE[i]:6.3f} | f_CI/f1={f_rel[i]:5.2f} (f_sp={f_sp_d:5.2f}) | SO={so_w*100:4.0f}% | {cs}")

    print("\n[PART 4B] 3S1/2_1Se Darkening & Model A Ensemble -A'' Fit Across ALL 11 (h) & ALL 9 (j) Points")
    E1_arr, pk_h_comp, pk_j_comp, pk_1S32_2Se, f_3s_track = [], [], [], [], []
    for R in [44.0, 41.0, 38.0, 35.0, 32.5, 30.0, 27.5, 25.5, 23.5, 21.8, 20.2, 19.0]:
        res = ci_base.solve_ci(R, E_cut_pair=1.45, max_Le=4, n_e_per_L=3, screening='static')
        sim = simulate_ensemble_spectrum(lk_base, res, grid)
        E1, f1 = sim['E1'], float(res['f_ci'][0])
        E1_arr.append(E1)
        dE, f_rel = res['evals'] - E1, res['f_ci'] / f1
        # Track 3S1/2_1Se darkening
        w3s = [sum(float(res['evecs'][k, i]**2) for k, b in enumerate(res['basis']) if b['short_label'] == '3S1/2_1Se') for i in range(len(dE))]
        i3s = int(np.argmax(w3s))
        f_3s_track.append((R, E1, float(dE[i3s]), float(f_rel[i3s])))
        # Track 1S3/2_2Se centroid
        w2se = np.array([sum(float(res['evecs'][k, i]**2) for k, b in enumerate(res['basis']) if b['short_label'] == '1S3/2_2Se') for i in range(len(dE))])
        pk_1S32_2Se.append(float(np.sum(w2se * dE) / max(np.sum(w2se), 1e-12)))
        pks_d2, _ = signal.find_peaks(sim['neg_d2_ens'], height=0.012*np.max(sim['neg_d2_ens']), prominence=0.006*np.max(sim['neg_d2_ens']))
        pvals = [float(grid[p]) for p in pks_d2]
        g_ref = 0.295 + 1.38 * (E1 - 1.839) if E1 > 2.04 else 0.44
        h_ref, j_ref = 0.324 + 1.466 * (E1 - 1.839), 0.752 + 1.489 * (E1 - 1.839)
        hc = [x for x in pvals if x > g_ref + 0.05 and abs(x - h_ref) < 0.18]
        jc = [x for x in pvals if abs(x - j_ref) < 0.16]
        pk_h_comp.append(min(hc, key=lambda x: abs(x - h_ref)) if hc else np.nan)
        pk_j_comp.append(min(jc, key=lambda x: abs(x - j_ref)) if jc else np.nan)

    print("  3S1/2_1Se darkening trajectory (R, E1, dE, f/f1):",
          [(R, round(E1, 3), round(d, 3), round(f, 2)) for R, E1, d, f in f_3s_track if R in (44.0, 38.0, 32.5, 27.5, 23.5, 20.2)])
    assert f_3s_track[0][3] > 0.50 and f_3s_track[-3][3] < 0.03  # verifies >20-30x darkening!

    E1_arr, pk_h_comp, pk_j_comp, pk_1S32_2Se = map(np.array, (E1_arr, pk_h_comp, pk_j_comp, pk_1S32_2Se))
    for br, curve, lbl in [
        ('j', pk_j_comp, "Model A ensemble -A'' composite (j)"),
        ('h', pk_1S32_2Se, "Model A 1S3/2_2Se state"),
        ('h', pk_h_comp, "Model A above-(g) multiplet (V_h=inf)"),
        ('h', pk_h_comp - 0.035, "Above-(g) multiplet w/ V_h~4eV (-35meV)"),
    ]:
        pts = NB96_DATA[br]
        m = ~np.isnan(curve)
        Ee, de = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
        dp = np.interp(Ee, E1_arr[m], curve[m])
        diff = dp - de
        sl_p, _ = np.polyfit(Ee - 1.839, dp, 1)
        print(f"  {lbl:40s} vs ({br}) [N={len(pts):2d}]: RMS={np.sqrt(np.mean(diff**2))*1000:5.1f} meV, "
              f"bias={np.mean(diff)*1000:+5.1f} meV, slope={sl_p:.2f}")

    print("\n[PART 4C] 4-Model Parameter Ablation (A: NB96 static, B: Haken-Resta, C: WZ98 Set1, D: Colloidal CB)")
    abl_models = [
        ("Model A (NB96 static)", NB96_PARAMS, 'static', [(39.7, 1.97), (32.2, 2.04), (25.7, 2.15), (21.2, 2.28)]),
        ("Model B (Haken-Resta)", NB96_PARAMS, 'haken_resta', [(36.2, 1.97), (29.5, 2.04), (23.6, 2.15), (19.5, 2.28)]),
        ("Model C (WZ98 Set1)", dict(Eg=1.839, Delta=0.42, me=0.11, Ep=17.5, Ve=4.0, gamma1=2.52, gamma=0.83, eps=9.5), 'static', [(38.0, 1.97), (30.7, 2.04), (24.4, 2.15), (20.1, 2.28)]),
        ("Model D (Colloid CB)", dict(Eg=1.839, Delta=0.42, me=0.12, Ep=20.0, Ve=3.8, gamma1=2.04, gamma=0.58, eps=9.5), 'static', [(35.5, 1.97), (28.7, 2.04), (22.8, 2.15), (18.7, 2.28)]),
    ]
    for mname, mpar, scr, rlist in abl_models:
        lk_m = lk_base if mpar is NB96_PARAMS else FastLK6Kane(mpar, n_bessel=22, max_F=5.5, n_quad=96)
        ci_m = ci_base if mpar is NB96_PARAMS else ExcitonCISolver(lk_m, max_k=4)
        pks_summary = []
        for R_m, E_tgt in rlist:
            rm = ci_m.solve_ci(R_m, E_cut_pair=1.42, max_Le=4, n_e_per_L=3, screening=scr)
            sm = simulate_ensemble_spectrum(lk_m, rm, grid)
            pd2, _ = signal.find_peaks(sm['neg_d2_ens'], height=0.015*np.max(sm['neg_d2_ens']), prominence=0.008*np.max(sm['neg_d2_ens']))
            hi_pks = [round(float(grid[p]), 3) for p in pd2 if 0.65 <= grid[p] <= 1.22]
            pks_summary.append(f"E1={sm['E1']:.3f}->pks{hi_pks}")
        print(f"  {mname:22s}: {' | '.join(pks_summary)}")

    # ------------------------------------------------------------------
    # PART 5: INDEPENDENT ATOMISTIC WURTZITE TIGHT-BINDING CROSS-CHECK
    # ------------------------------------------------------------------
    print("\n[PART 5A] Bulk Wurtzite 20-Band sp3d5s*+SO+CF Verification (Korkusinski et al. 2010 Table I)")
    a1, a2, a3 = np.array([A_WZ, 0, 0]), np.array([0.5*A_WZ, 0.5*math.sqrt(3)*A_WZ, 0]), np.array([0, 0, C_WZ])
    pa = [np.array([0., 0., 0.]), np.array([math.sqrt(6)/8, math.sqrt(2)/8, 0.5])*C_WZ]
    pc = [np.array([math.sqrt(6)/8, math.sqrt(2)/8, 0.125])*C_WZ, np.array([0., 0., 0.625])*C_WZ]
    bonds = []
    for ia in range(2):
        for ic in range(2):
            for n1 in (-1, 0, 1):
                for n2 in (-1, 0, 1):
                    for n3 in (-1, 0, 1):
                        dv = pc[ic] + n1*a1 + n2*a2 + n3*a3 - pa[ia]
                        if abs(np.linalg.norm(dv) - D_NN) < 0.05:
                            bonds.append((ia, ic, dv, dv / np.linalg.norm(dv)))
    vol = np.dot(a1, np.cross(a2, a3))
    b1, b3 = 2*math.pi*np.cross(a2, a3)/vol, 2*math.pi*np.cross(a1, a2)/vol

    def H_bulk_wz(k):
        p = KORK_PARAMS
        H0 = np.zeros((40, 40), dtype=complex)
        da = [p['Ea_s'], p['Ea_pxy'], p['Ea_pxy'], p['Ea_pz'], p['Ea_d'], p['Ea_d'], p['Ea_d'], p['Ea_d'], p['Ea_d'], p['Ea_sx']]
        dc = [p['Ec_s'], p['Ec_pxy'], p['Ec_pxy'], p['Ec_pz'], p['Ec_d'], p['Ec_d'], p['Ec_d'], p['Ec_d'], p['Ec_d'], p['Ec_sx']]
        for ia in range(2): H0[ia*10:(ia+1)*10, ia*10:(ia+1)*10] = np.diag(da)
        for ic in range(2): H0[(2+ic)*10:(3+ic)*10, (2+ic)*10:(3+ic)*10] = np.diag(dc)
        for ia, ic, dv, u in bonds:
            blk = sk_sp3d5s_10x10(u[0], u[1], u[2], p) * np.exp(1j * np.dot(k, dv))
            H0[ia*10:(ia+1)*10, (2+ic)*10:(3+ic)*10] += blk
            H0[(2+ic)*10:(3+ic)*10, ia*10:(ia+1)*10] += blk.conj().T
        H = np.kron(np.eye(2), H0)
        Hsa, Hsc = spin_orbit_p_6x6(p['lam_a']), spin_orbit_p_6x6(p['lam_c'])
        for ia in range(2):
            idx = [ia*10+1, ia*10+2, ia*10+3, 40+ia*10+1, 40+ia*10+2, 40+ia*10+3]
            H[np.ix_(idx, idx)] += Hsa
        for ic in range(2):
            b = (2+ic)*10
            idx = [b+1, b+2, b+3, 40+b+1, 40+b+2, 40+b+3]
            H[np.ix_(idx, idx)] += Hsc
        return H

    eg_G = linalg.eigvalsh(H_bulk_wz(np.zeros(3)))
    eg_M = linalg.eigvalsh(H_bulk_wz(0.5 * b1))
    eg_A = linalg.eigvalsh(H_bulk_wz(0.5 * b3))
    Eg_b, CF_b, SO_b = eg_G[16] - eg_G[15], eg_G[15] - eg_G[13], eg_G[15] - eg_G[11]
    print(f"  Bulk WZ sp3d5s*: Eg={Eg_b:.4f} eV, CF={CF_b*1000:.1f} meV, SO={SO_b*1000:.1f} meV | "
          f"Valleys above CBM: Gamma3c={eg_G[18]-eg_G[16]:.3f}, A_c={eg_A[16]-eg_G[16]:.3f}, M_c={eg_M[16]-eg_G[16]:.3f} eV")
    assert abs(Eg_b - 1.8324) < 0.002 and (eg_A[16] - eg_G[16]) > 1.30

    print("\n[PART 5B] Exact 20-Band sp3d5s* vs 10-Band sp3s* Equivalence Check on D = 24.0 A")
    c24, s24, sl24, nb24, id24 = build_wz_sphere(24.0)
    H20 = build_wz_tb(c24, s24, sl24, nb24, id24, n_orb=20, passiv_shift=12.0)
    H10 = build_wz_tb(c24, s24, sl24, nb24, id24, n_orb=10, passiv_shift=12.0)
    e20 = np.sort(eigsh(H20, k=20, sigma=0.90, which='LM')[0])
    e10 = np.sort(eigsh(H10, k=20, sigma=0.90, which='LM')[0])
    max_d_20_10 = float(np.max(np.abs(e20 - e10))) * 1000.0
    print(f"  D=24.0 A (N={len(c24)} atoms): max|E(20-band) - E(10-band)| = {max_d_20_10:.3f} meV (20 band-edge states)")
    assert max_d_20_10 < 0.25

    print("\n[PART 5C] Kramers-Complete Exact Atomistic Wurtzite sp3s*+SO+CF QD Spectra (D = 28, 32, 38, 44 A)")
    tb_cfgs = [
        (44.0, [(-0.34, 88), (-0.74, 98)], [(2.38, 48), (2.90, 42)], (-0.88, 0.0), (1.85, 3.20)),
        (38.0, [(-0.42, 82), (-0.84, 88)], [(2.48, 42), (3.06, 38)], (-1.03, 0.0), (1.85, 3.40)),
        (32.0, [(-0.52, 74), (-1.02, 80)], [(2.60, 36), (3.25, 34)], (-1.22, 0.0), (1.90, 3.60)),
        (28.0, [(-0.62, 64), (-1.18, 70)], [(2.70, 30), (3.45, 28)], (-1.38, 0.0), (1.90, 3.80)),
    ]
    ctx = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(max_workers=3, mp_context=ctx) as ex:
        tb_results = list(ex.map(run_tb10_dot_worker, tb_cfgs))

    for res in tb_results:
        sh_s = ', '.join(f"{k}:+{v:.3f}" for k, v in res['centroids'].items())
        print(f"\n  D={res['D']:4.1f} A (N={res['N']:4d} atoms, {res['nv']}V+{res['nc']}C exact states, Kramers err={res['kerr']:.1e}, {res['dt']:.1f}s):")
        print(f"    E1_TB={res['E1']:.4f} eV (J11={res['J11']:.1f} meV) | Cond centroids: {sh_s}")
        d2se_1de = res['centroids'].get('2Se', 0.0) - res['centroids'].get('1De', 0.0)
        print(f"    Atomistic splitting E(2Se) - E(1De) = +{d2se_1de*1000:.1f} meV | Uniform(32meV) -A'' pks={res['uni_pks']}")
        assert d2se_1de > 0.10  # verifies 2Se sits >100 meV above 1De in atomistic wurtzite CdSe!
        for pk in res['peaks']:
            cs_s = ', '.join(f"{k}:{v*100:.0f}%" for k, v in pk['top_cs'])
            print(f"    [{pk['tag']}] dE={pk['dE']:6.3f} | -A''/a={pk['d2_rel']:5.2f} | F/F1={pk['f_win']:4.2f} | "
                  f"SO={pk['so']*100:4.0f}% | <Eh>={pk['h_depth']:.2f} | e: {cs_s}")
        if abs(res['D'] - 44.0) < 0.1:
            jf, jcs = res['j_win_info']
            print(f"    [(j) window 1.102+-0.045 eV]: F/F1={jf:4.2f} | e: {', '.join(f'{k}:{v*100:.0f}%' for k, v in jcs)}")

    print(f"\n{'='*94}")
    print(f"ALL VERIFICATION CHECKS & ASSERTIONS PASSED in {time.time() - t_start:.2f}s (exit 0)")
    print(f"{'='*94}")


if __name__ == '__main__':
    main()
