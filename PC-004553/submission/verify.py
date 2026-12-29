#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-004553 (PC-4553):
"Equilibrium crystal structures of low-temperature high-pressure solid hydrogen phases"

Self-contained verification (Python 3 stdlib + numpy + scipy only; no network calls).
Reproduces every quantitative result, group-theoretical theorem, convergence test,
sensitivity audit, and structural discrimination check in SOLUTION.md and CHANGES.md.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq
from scipy.special import j0 as bessel_j0, sph_harm_y

# Physical constants (CODATA / Herzberg / Silvera RMP 1980)
BOHR_TO_A = 0.529177210903        # Angstrom per Bohr
HA_TO_MEV = 27211.386245988       # meV per Hartree
HA_TO_CM = 219474.63137           # cm^-1 per Hartree
HBAR_JS = 1.054571817e-34         # J s
EV_J = 1.602176634e-19            # J per eV
M_H_KG = 1.6735575e-27            # proton/H-atom mass (kg)
M_D_OVER_M_H = 1.998467           # deuteron-to-proton mass ratio (m_D / m_H)
Q_H2_AU = 0.4833                  # isolated H2 quadrupole moment Theta_zz (e a0^2)
B_ROT_CM = {"H2": 59.322, "HD": 44.661, "D2": 29.904}  # cm^-1 (Silvera RMP 1980)
CM3_MOL_TO_A3_MOL = 1.6605390666  # 10^24 / N_A

# Exact published CIF structures (Bohr, deg, fractional coordinates) from
# Chai et al. (arXiv:2512.17703, PRB 114, 225102, 2026) & public BornFree repository:
#   - cmcm_xrd: Table S4 Cmcm scaled to experimental 130 GPa volume V = 2.1541 A^3/H
#   - cmcm_dft: PBE DFT-relaxed Cmcm
#   - p21c24, p21c8, p63m, pca21: DFT-relaxed Phase II candidates scaled to V = 2.1541 A^3/H
PUBLISHED_CIFS = {
    "cmcm_xrd": {
        "cell": [8.6072912216, 9.7391786575, 5.5491614342, 90.0, 90.0, 90.0],
        "frac": [
            [0.9174954481, 0.5866521926, 0.7499999785],
            [0.0825045380, 0.5866521926, 0.7499999785],
            [0.9174954481, 0.4133478074, 0.2500000000],
            [0.0825045380, 0.4133478074, 0.2500000000],
            [0.9174954481, 0.2401742698, 0.7499999785],
            [0.0825045380, 0.2401742698, 0.7499999785],
            [0.9174954481, 0.7598257547, 0.2500000000],
            [0.0825045380, 0.7598257547, 0.2500000000],
            [0.0991778106, 0.8966971003, 0.7499999785],
            [0.2641868797, 0.8966971003, 0.7499999785],
            [0.0991778106, 0.1033029364, 0.2500000000],
            [0.2641868797, 0.1033029364, 0.2500000000],
            [0.7358131203, 0.1033029364, 0.2500000000],
            [0.9008222240, 0.1033029364, 0.2500000000],
            [0.7358131203, 0.8966971003, 0.7499999785],
            [0.9008222240, 0.8966971003, 0.7499999785],
            [0.4174954758, 0.0866521987, 0.7499999785],
            [0.5825045519, 0.0866521987, 0.7499999785],
            [0.4174954758, 0.9133478564, 0.2500000000],
            [0.5825045519, 0.9133478564, 0.2500000000],
            [0.4174954758, 0.7401742943, 0.7499999785],
            [0.5825045519, 0.7401742943, 0.7499999785],
            [0.4174954758, 0.2598257302, 0.2500000000],
            [0.5825045519, 0.2598257302, 0.2500000000],
            [0.5991778314, 0.3966970758, 0.7499999785],
            [0.7641868797, 0.3966970758, 0.7499999785],
            [0.5991778314, 0.6033029486, 0.2500000000],
            [0.7641868797, 0.6033029486, 0.2500000000],
            [0.2358131203, 0.6033029486, 0.2500000000],
            [0.4008221963, 0.6033029486, 0.2500000000],
            [0.2358131203, 0.3966970758, 0.7499999785],
            [0.4008221963, 0.3966970758, 0.7499999785],
        ],
    },
    "cmcm_dft": {
        "cell": [8.7284469604, 9.8559589386, 5.3284764290, 90.0, 90.0, 90.0],
        "frac": [
            [0.0801242000, 0.7084573633, 0.7500000000],
            [0.5801242000, 0.7915426367, 0.2500000000],
            [0.0801242000, 0.8973208442, 0.2500000000],
            [0.0801242000, 0.1026791558, 0.7500000000],
            [0.3784410112, 0.1084021865, 0.2500000000],
            [0.7818073592, 0.8915978135, 0.7500000000],
            [0.2818073296, 0.6084021865, 0.2500000000],
            [0.3784410112, 0.8915978135, 0.7500000000],
            [0.5801242000, 0.2084573633, 0.7500000000],
            [0.0801242000, 0.2915426367, 0.2500000000],
            [0.5801242000, 0.3973208442, 0.2500000000],
            [0.5801242000, 0.6026791558, 0.7500000000],
            [0.8784410112, 0.6084021865, 0.2500000000],
            [0.2818073296, 0.3915978135, 0.7500000000],
            [0.7818073296, 0.1084021865, 0.2500000000],
            [0.8784410112, 0.3915978135, 0.7500000000],
            [-0.0801242000, 0.7084573633, 0.7500000000],
            [0.4198758000, 0.7915426367, 0.2500000000],
            [-0.0801242000, 0.8973208442, 0.2500000000],
            [-0.0801242000, 0.1026791558, 0.7500000000],
            [0.2181926704, 0.1084021865, 0.2500000000],
            [0.6215589888, 0.8915978135, 0.7500000000],
            [0.1215589888, 0.6084021865, 0.2500000000],
            [0.2181926704, 0.8915978135, 0.7500000000],
            [0.4198758000, 0.2084573633, 0.7500000000],
            [-0.0801242000, 0.2915426367, 0.2500000000],
            [0.4198758000, 0.3973208442, 0.2500000000],
            [0.4198758000, 0.6026791558, 0.7500000000],
            [0.7181926704, 0.6084021865, 0.2500000000],
            [0.1215589888, 0.3915978135, 0.7500000000],
            [0.6215589888, 0.1084021865, 0.2500000000],
            [0.7181926704, 0.3915978135, 0.7500000000],
        ],
    },
    "p21c24": {
        "cell": [8.1736278534, 3.4976375103, 12.5552311119, 90.0, 103.5921945744, 90.0],
        "frac": [
            [0.1729915944, 0.6885517570, 0.7355484930],
            [0.8270083258, 0.1885517399, 0.7644514679],
            [0.8270083691, 0.3114482430, 0.2644515070],
            [0.1729915947, 0.8114482090, 0.2355484734],
            [0.1119101037, 0.4071190454, 0.6598389906],
            [0.8880898521, 0.9071190454, 0.8401610484],
            [0.8880898088, 0.5928809205, 0.3401610094],
            [0.1119101039, 0.0928809460, 0.1598389711],
            [0.1337475073, 0.1410319625, 0.4427349835],
            [0.8662524509, 0.6410319455, 0.0572650067],
            [0.8662524253, 0.8589680204, 0.5572650165],
            [0.1337475018, 0.3589680204, 0.9427349835],
            [0.2562979640, 0.9035042915, 0.5026627413],
            [0.7437019562, 0.4035043256, 0.9973372196],
            [0.7437019854, 0.0964956744, 0.4973372196],
            [0.2562979817, 0.5964956744, 0.0026627700],
            [0.4229189737, 0.3722738785, 0.3800341799],
            [0.5770809936, 0.8722738785, 0.1199658103],
            [0.5770809539, 0.6277260874, 0.6199657810],
            [0.4229189450, 0.1277261300, 0.8800341409],
            [0.5296516849, 0.6163281847, 0.3430277924],
            [0.4703482462, 0.1163282102, 0.1569721783],
            [0.4703482281, 0.3836717812, 0.6569721685],
            [0.5296516849, 0.8836717812, 0.8430277924],
        ],
    },
    "p21c8": {
        "cell": [5.4934854507, 3.5101084709, 6.0309782327, 90.0, 90.0327229020, 90.0],
        "frac": [
            [0.2126996011, 0.3412534194, 0.4103302009],
            [0.7873003549, 0.8412533855, 0.0896698189],
            [0.7873004194, 0.6587466145, 0.5896698386],
            [0.2126996005, 0.1587465975, 0.9103302404],
            [0.2881429229, 0.6128968103, 0.2603216342],
            [0.7118570765, 0.1128967849, 0.2396783658],
            [0.7118570543, 0.3871032236, 0.7396784251],
            [0.2881429223, 0.8871032576, 0.7603216540],
        ],
    },
    "p63m": {
        "cell": [6.9681258202, 6.9681258676, 5.5312542915, 90.0, 90.0, 119.9999997747],
        "frac": [
            [0.6092292774, 0.9034741560, 0.2500000000],
            [0.7057551151, 0.6092292954, 0.7500000216],
            [0.0965257982, 0.7057550603, 0.2500000000],
            [0.3907707078, 0.0965258144, 0.7500000216],
            [0.2942448935, 0.3907707046, 0.2500000000],
            [0.9034742064, 0.2942448804, 0.7500000216],
            [0.7351799984, 0.8018907157, 0.2500000000],
            [0.9332892846, 0.7351800047, 0.7500000216],
            [0.1981093033, 0.9332892890, 0.2500000000],
            [0.2648200114, 0.1981093040, 0.7500000216],
            [0.0667106983, 0.2648199953, 0.2500000000],
            [0.8018906747, 0.0667107012, 0.7500000216],
            [0.3333333333, 0.6666666667, 0.8742440547],
            [0.6666666667, 0.3333333333, 0.3742440547],
            [0.6666666667, 0.3333333333, 0.1257559453],
            [0.3333333334, 0.6666666667, 0.6257559453],
        ],
    },
    "pca21": {
        "cell": [6.0204434395, 3.4981110096, 5.5219712257, 90.0, 90.0, 90.0],
        "frac": [
            [0.1527578978, 0.1266358724, 0.6227109948],
            [0.8472421319, 0.8733641532, 0.1227109733],
            [0.3472421319, 0.1266358724, 0.1227109733],
            [0.6527579077, 0.8733641532, 0.6227109948],
            [0.0133267852, 0.3683947694, 0.4983890039],
            [0.9866732247, 0.6316052306, 0.9983890039],
            [0.4866732247, 0.3683947694, 0.9983890039],
            [0.5133268149, 0.6316052306, 0.4983890039],
        ],
    },
}


# ==============================================================================
# HELPER FUNCTIONS: CRYSTALLOGRAPHY, P-3-16 BUILDER & COVALENT H2 FORM FACTOR
# ==============================================================================

def cell_matrix_from_params(cell):
    a, b, c, al, be, ga = cell
    al, be, ga = np.radians([al, be, ga])
    v1 = np.array([a, 0.0, 0.0])
    v2 = np.array([b * np.cos(ga), b * np.sin(ga), 0.0])
    cx = c * np.cos(be)
    cy = c * (np.cos(al) - np.cos(be) * np.cos(ga)) / np.sin(ga)
    cz = math.sqrt(c * c - cx * cx - cy * cy)
    return np.array([v1, v2, [cx, cy, cz]])


def pair_molecules(frac, M):
    n = len(frac)
    used = set()
    mols = []
    pairs = []
    for i in range(n):
        if i in used:
            continue
        best_j, best_d, best_df = -1, 1e9, None
        for j in range(i + 1, n):
            if j in used:
                continue
            df = frac[j] - frac[i]
            df -= np.round(df)
            d = np.linalg.norm(df @ M)
            if d < best_d:
                best_d, best_j, best_df = d, j, df
        used.add(i)
        used.add(best_j)
        cm = (frac[i] + 0.5 * best_df) % 1.0
        mols.append((cm, best_df @ M))
        pairs.append((i, best_j))
    return mols, pairs


def build_p3bar16_goncharenko(vol_per_H_A3=2.1541, ca=1.586, R_H2_A=0.725, phi_deg=30.0):
    """Build Goncharenko & Loubeyre (Nature 435, 1206, 2005) local P-3-16 (8 H2) model.

    2a_hcp x 2a_hcp x c_hcp hcp supercell in space group P-3 (IT No. 147, C_3i):
      - 2 molecules on Wyckoff 2d (C_3 axis) oriented along c (theta = 0 deg)
      - 6 molecules on Wyckoff 6g (C_1) tilted at tetrahedral angle arccos(1/3) = 70.529 deg
    """
    vol_cell_16 = 16.0 * vol_per_H_A3
    a_hcp_A = (vol_cell_16 / (2.0 * math.sqrt(3.0) * ca)) ** (1.0 / 3.0)
    c_hcp_A = ca * a_hcp_A
    M_bohr = cell_matrix_from_params([
        2.0 * a_hcp_A / BOHR_TO_A, 2.0 * a_hcp_A / BOHR_TO_A, c_hcp_A / BOHR_TO_A,
        90.0, 90.0, 120.0,
    ])
    R3 = np.array([[0.0, -1.0, 0.0], [1.0, -1.0, 0.0], [0.0, 0.0, 1.0]])
    ops_P3bar = []
    Rc = np.eye(3)
    for _ in range(3):
        ops_P3bar.append((Rc.copy(), np.zeros(3)))
        ops_P3bar.append((-Rc.copy(), np.zeros(3)))
        Rc = R3 @ Rc
    M_inv = np.linalg.inv(M_bohr)
    R_bohr = R_H2_A / BOHR_TO_A

    def add_mol_orbit(cm_frac, u_cart):
        u_cart = u_cart / np.linalg.norm(u_cart)
        df = (0.5 * R_bohr * u_cart) @ M_inv
        out = []
        for p0 in ((np.array(cm_frac) + df) % 1.0, (np.array(cm_frac) - df) % 1.0):
            for R, t in ops_P3bar:
                q = (R @ p0 + t) % 1.0
                if not any(np.linalg.norm(((q - r + 0.5) % 1.0) - 0.5) < 1e-4 for r in out):
                    out.append(q)
        return out

    th_tet = math.acos(1.0 / 3.0)
    ph = math.radians(phi_deg)
    atoms_2d = add_mol_orbit([2.0 / 3.0, 1.0 / 3.0, 0.25], np.array([0.0, 0.0, 1.0]))
    atoms_6g = add_mol_orbit(
        [1.0 / 6.0, 1.0 / 3.0, 0.25],
        np.array([math.sin(th_tet) * math.cos(ph), math.sin(th_tet) * math.sin(ph), math.cos(th_tet)]),
    )
    frac = np.array(atoms_2d + atoms_6g)
    assert len(atoms_2d) == 4 and len(atoms_6g) == 12 and len(frac) == 16
    return M_bohr, frac, ops_P3bar


def F_mol_sigma_g(Q_vecs_au, d_vec_au, zeta=1.197, n_quad=32):
    """Exact 3D Fourier transform of the covalent H2 sigma_g (Wang 1928) electron density."""
    u, w = np.polynomial.legendre.leggauss(n_quad)
    u = 0.5 * (u + 1.0)
    w = 0.5 * w
    Q2 = np.sum(Q_vecs_au ** 2, axis=1)
    R = np.linalg.norm(d_vec_au)
    Qdotd = Q_vecs_au @ d_vec_au
    zR = zeta * R
    S = np.exp(-zR) * (1.0 + zR + zR ** 2 / 3.0)
    f1s = (1.0 + Q2 / (4.0 * zeta ** 2)) ** (-2)
    M = np.sqrt(zeta ** 2 + 0.25 * (1.0 - u[None, :] ** 2) * Q2[:, None])
    MR = M * R
    integrand = (
        (1.0 - u[None, :] ** 2)
        * np.cos(0.5 * u[None, :] * Qdotd[:, None])
        * np.exp(-MR)
        * (3.0 + 3.0 * MR + MR ** 2)
        / (M ** 5)
    )
    Fov = 0.5 * (zeta ** 5) * np.sum(w[None, :] * integrand, axis=1)
    return (2.0 / (1.0 + S)) * (f1s * np.cos(0.5 * Qdotd) + Fov)


def F_mol_sigma_g_spherical(Q_au, R_au, zeta=1.197, n_quad=32):
    """Exact orientational spherical average of F_mol_sigma_g for freely rotating H2."""
    u, w = np.polynomial.legendre.leggauss(n_quad)
    u = 0.5 * (u + 1.0)
    w = 0.5 * w
    Q2 = Q_au ** 2
    zR = zeta * R_au
    S = np.exp(-zR) * (1.0 + zR + zR ** 2 / 3.0)
    f1s = (1.0 + Q2 / (4.0 * zeta ** 2)) ** (-2)

    def sinc_rad(x):
        return np.where(np.abs(x) < 1e-8, 1.0 - x ** 2 / 6.0, np.sin(x) / np.where(np.abs(x) < 1e-8, 1.0, x))

    M = np.sqrt(zeta ** 2 + 0.25 * (1.0 - u[None, :] ** 2) * Q2[:, None])
    MR = M * R_au
    integrand = (
        (1.0 - u[None, :] ** 2)
        * sinc_rad(0.5 * u[None, :] * Q_au[:, None] * R_au)
        * np.exp(-MR)
        * (3.0 + 3.0 * MR + MR ** 2)
        / (M ** 5)
    )
    Fov = 0.5 * (zeta ** 5) * np.sum(w[None, :] * integrand, axis=1)
    return (2.0 / (1.0 + S)) * (f1s * sinc_rad(0.5 * Q_au * R_au) + Fov)


def F_mol_iam(Q_vecs_au, d_vec_au, zeta=1.16):
    Q2 = np.sum(Q_vecs_au ** 2, axis=1)
    Qdotd = Q_vecs_au @ d_vec_au
    f1s = (1.0 + Q2 / (4.0 * zeta ** 2)) ** (-2)
    return 2.0 * f1s * np.cos(0.5 * Qdotd)


def F_overlap_prolate_check(Q_vec, d_vec, zeta=1.197):
    """Independent 2D prolate-spheroidal Gauss-Laguerre x Gauss-Legendre cross-check."""
    R = np.linalg.norm(d_vec)
    a = 0.5 * R
    dhat = d_vec / R
    Q_par = np.dot(Q_vec, dhat)
    Q_perp = np.linalg.norm(Q_vec - Q_par * dhat)
    ts, wts = np.polynomial.laguerre.laggauss(44)
    etas, wetas = np.polynomial.legendre.leggauss(44)
    xi = 1.0 + ts[:, None] / (zeta * R)
    eta = etas[None, :]
    rho = a * np.sqrt(np.maximum(0.0, (xi ** 2 - 1.0) * (1.0 - eta ** 2)))
    val = (xi ** 2 - eta ** 2) * np.cos(Q_par * a * xi * eta) * bessel_j0(Q_perp * rho)
    return 0.25 * (zeta ** 2) * (R ** 2) * np.exp(-zeta * R) * np.sum(wts[:, None] * wetas[None, :] * val)


def eqq_gamma_vec(u1, u2, rhat):
    c1 = np.dot(u1, rhat)
    c2 = np.dot(u2, rhat)
    c12 = np.dot(u1, u2)
    return 35 * c1 ** 2 * c2 ** 2 - 5 * c1 ** 2 - 5 * c2 ** 2 + 2 * c12 ** 2 - 20 * c1 * c2 * c12 + 1.0


def eqq_tensor_gamma(Q1, Q2, rhat):
    """Exact bilinear quadrupole-tensor representation of Gamma(u1, u2, rhat)."""
    rq1r = rhat @ Q1 @ rhat
    rq2r = rhat @ Q2 @ rhat
    rq1q2r = rhat @ Q1 @ Q2 @ rhat
    tr12 = np.sum(Q1 * Q2)
    return (140.0 / 9.0) * rq1r * rq2r - (80.0 / 9.0) * rq1q2r + (8.0 / 9.0) * tr12


def avg_Q_tensor(u_eq, sig_th_deg=0.0, sig_ph_deg=0.0):
    """Exact Gaussian-librational average < (3/2) u u^T - (1/2) I > around u_eq."""
    e1 = u_eq / np.linalg.norm(u_eq)
    ref = np.array([0.0, 0.0, 1.0]) if abs(e1[2]) < 0.95 else np.array([1.0, 0.0, 0.0])
    e2 = np.cross(ref, e1)
    e2 /= np.linalg.norm(e2)
    e3 = np.cross(e1, e2)
    st = math.radians(sig_th_deg)
    sp = math.radians(sig_ph_deg)
    ct2 = 0.5 * (1.0 + math.exp(-2.0 * st * st))
    st2 = 0.5 * (1.0 - math.exp(-2.0 * st * st))
    cp2 = 0.5 * (1.0 + math.exp(-2.0 * sp * sp))
    sp2 = 0.5 * (1.0 - math.exp(-2.0 * sp * sp))
    Q_loc = np.diag([1.5 * ct2 * cp2 - 0.5, 1.5 * ct2 * sp2 - 0.5, 1.5 * st2 - 0.5])
    R_loc = np.column_stack([e1, e2, e3])
    return R_loc @ Q_loc @ R_loc.T


# ==============================================================================
# SUITE 1: EXACT COVALENT H2 FORM FACTOR VERIFICATION & CONVERGENCE
# ==============================================================================

def suite_1_covalent_form_factor():
    print("\n" + "=" * 78)
    print("SUITE 1: EXACT COVALENT sigma_g H2 X-RAY FORM FACTOR & QUADRATURE CONVERGENCE")
    print("=" * 78)
    d_v = np.array([1.36, 0.0, 0.0])  # 0.7197 A in Bohr
    Q_v = np.array([1.4, 1.7, 0.8])
    f0 = F_mol_sigma_g(np.zeros((1, 3)), d_v, zeta=1.197, n_quad=32)[0]
    assert abs(f0 - 2.0) < 1e-14, f"Normalization failed: {f0}"

    vals = {nq: F_mol_sigma_g(Q_v[None, :], d_v, zeta=1.197, n_quad=nq)[0] for nq in (16, 24, 32, 48)}
    err_24_48 = abs(vals[24] - vals[48])
    err_32_48 = abs(vals[32] - vals[48])
    assert err_32_48 < 1e-14, f"Quadrature convergence failed: {err_32_48}"

    zR = 1.197 * 1.36
    S = math.exp(-zR) * (1.0 + zR + zR ** 2 / 3.0)
    f1s = (1.0 + np.dot(Q_v, Q_v) / (4.0 * 1.197 ** 2)) ** (-2)
    f_prol = (2.0 / (1.0 + S)) * (f1s * math.cos(0.5 * np.dot(Q_v, d_v)) + F_overlap_prolate_check(Q_v, d_v, 1.197))
    diff_indep = abs(vals[32] - f_prol)
    assert diff_indep < 1e-13, f"Independent 2D cross-check failed: {diff_indep}"

    Q_mag = 2.175
    f_sph_analytic = F_mol_sigma_g_spherical(np.array([Q_mag]), 1.36, zeta=1.197)[0]
    xs, ws = np.polynomial.legendre.leggauss(32)
    Qs = np.column_stack([Q_mag * xs, Q_mag * np.sqrt(1.0 - xs ** 2), np.zeros_like(xs)])
    f_sph_num = 0.5 * np.sum(ws * F_mol_sigma_g(Qs, d_v, zeta=1.197))
    diff_sph = abs(f_sph_analytic - f_sph_num)
    assert diff_sph < 1e-14, f"Spherical average cross-check failed: {diff_sph}"

    print(f"  F_sigma_g(Q=0)                    = {f0:.15f} (exact = 2)")
    print(f"  Convergence |N=24 - N=48|         = {err_24_48:.2e}, |N=32 - N=48| = {err_32_48:.2e}")
    print(f"  1D Feynman vs 2D Prolate diff     = {diff_indep:.2e}")
    print(f"  Spherical avg analytic vs num diff= {diff_sph:.2e}")
    print("  [PASS] Suite 1 verified to machine precision.")


# ==============================================================================
# SUITE 2: PHASE II AUDIT OF arXiv:2512.17703 & GONCHARENKO-LOUBEYRE (2005)
# ==============================================================================

def compute_powder_diffraction(M_bohr, mols, lam_A=0.4122, d_min=1.05, d_max=2.60,
                               model="cov", u_rms_A=0.0, lib_sigma_deg=0.0):
    M_A = M_bohr * BOHR_TO_A
    B_rec_A = 2.0 * np.pi * np.linalg.inv(M_A).T
    hmax = [int(math.ceil(np.linalg.norm(M_A[k]) / d_min)) + 1 for k in range(3)]
    H, K, L = np.meshgrid(
        np.arange(-hmax[0], hmax[0] + 1),
        np.arange(-hmax[1], hmax[1] + 1),
        np.arange(-hmax[2], hmax[2] + 1),
        indexing="ij",
    )
    hkl = np.stack([H.ravel(), K.ravel(), L.ravel()], axis=-1)
    G_A = hkl @ B_rec_A
    Q_A = np.linalg.norm(G_A, axis=1)
    mask = (Q_A >= 2.0 * np.pi / d_max) & (Q_A <= 2.0 * np.pi / d_min)
    hkl, G_A, Q_A = hkl[mask], G_A[mask], Q_A[mask]
    d_A = 2.0 * np.pi / Q_A
    sin_th = lam_A / (2.0 * d_A)
    ok = sin_th < 0.999
    hkl, G_A, Q_A, d_A, sin_th = hkl[ok], G_A[ok], Q_A[ok], d_A[ok], sin_th[ok]
    G_au = G_A * BOHR_TO_A

    F = np.zeros(len(hkl), dtype=np.complex128)
    xs, ws = np.polynomial.hermite.hermgauss(5)
    ws = ws / math.sqrt(math.pi)
    for cm, dvec in mols:
        phase = np.exp(2j * np.pi * (hkl @ cm))
        if lib_sigma_deg > 0.0:
            R = np.linalg.norm(dvec)
            e1 = dvec / R
            z_ax = np.array([0.0, 0.0, 1.0])
            if abs(np.dot(e1, z_ax)) < 0.95:
                e2 = np.cross(z_ax, e1)
                e2 /= np.linalg.norm(e2)
                e3 = np.cross(e1, e2)
            else:
                e2, e3 = np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])
            sig = math.radians(lib_sigma_deg)
            f_avg = np.zeros(len(hkl))
            for x1, w1 in zip(xs, ws):
                a1 = math.sqrt(2.0) * sig * x1
                for x2, w2 in zip(xs, ws):
                    a2 = math.sqrt(2.0) * (0.7 * sig) * x2
                    d_rot = R * (math.cos(a1) * math.cos(a2) * e1 + math.cos(a1) * math.sin(a2) * e2 + math.sin(a1) * e3)
                    if model == "cov":
                        f_avg += w1 * w2 * F_mol_sigma_g(G_au, d_rot, zeta=1.197, n_quad=24)
                    elif model == "iam":
                        f_avg += w1 * w2 * F_mol_iam(G_au, d_rot, zeta=1.16)
                    else:
                        f_avg += w1 * w2 * 2.0 * np.cos(0.5 * (G_au @ d_rot))
        else:
            if model == "cov":
                f_avg = F_mol_sigma_g(G_au, dvec, zeta=1.197, n_quad=24)
            elif model == "iam":
                f_avg = F_mol_iam(G_au, dvec, zeta=1.16)
            else:
                f_avg = 2.0 * np.cos(0.5 * (G_au @ dvec))
        F += phase * f_avg
    F /= len(mols)
    dw = np.exp(-Q_A ** 2 * (u_rms_A ** 2) / 3.0)
    th = np.arcsin(sin_th)
    lp = (1.0 / (np.sin(th) ** 2 * np.cos(th))) if model == "neutron" else ((1.0 + np.cos(2.0 * th) ** 2) / (np.sin(th) ** 2 * np.cos(th)))
    I = (np.abs(F) ** 2) * dw * lp

    idx = np.argsort(-d_A)
    d_A, I, hkl = d_A[idx], I[idx], hkl[idx]
    groups = []
    for di, Ii, hk in zip(d_A, I, hkl):
        if Ii < 1e-12:
            continue
        if groups and abs(di - groups[-1][0]) < 0.001:
            groups[-1][1] += Ii
            groups[-1][2] += 1
        else:
            groups.append([di, Ii, 1, tuple(int(x) for x in hk)])
    maxI = max(g[1] for g in groups)
    for g in groups:
        g[1] = 100.0 * g[1] / maxI
    return groups


def compute_eqq_energy(M_bohr, mols, Rcut=22.0, sig_th_deg=0.0, sig_ph_deg=0.0):
    cms = np.array([m[0] for m in mols])
    Qs = [avg_Q_tensor(m[1], sig_th_deg, sig_ph_deg) for m in mols]
    nm = len(mols)
    invM = np.linalg.inv(M_bohr)
    nmax = [int(math.ceil(Rcut * np.linalg.norm(invM[:, k]))) + 1 for k in range(3)]
    E_au = 0.0
    for dx in range(-nmax[0], nmax[0] + 1):
        for dy in range(-nmax[1], nmax[1] + 1):
            for dz in range(-nmax[2], nmax[2] + 1):
                sh = np.array([dx, dy, dz]) @ M_bohr
                for i in range(nm):
                    for j in range(nm):
                        if dx == 0 and dy == 0 and dz == 0 and i == j:
                            continue
                        rv = (cms[j] - cms[i]) @ M_bohr + sh
                        r = np.linalg.norm(rv)
                        if r > Rcut:
                            continue
                        E_au += 0.5 * (3.0 * Q_H2_AU ** 2 / (4.0 * r ** 5)) * eqq_tensor_gamma(Qs[i], Qs[j], rv / r)
    vol_per_mol = abs(np.linalg.det(M_bohr)) / nm
    R_ideal = (vol_per_mol * math.sqrt(2.0)) ** (1.0 / 3.0)
    J_au = 3.0 * Q_H2_AU ** 2 / (4.0 * R_ideal ** 5)
    E_meV_H = (E_au / nm / 2.0) * HA_TO_MEV
    E_in_J = (E_au / nm) / J_au
    return E_meV_H, E_in_J


def suite_2_phase_ii_audit():
    print("\n" + "=" * 78)
    print("SUITE 2: PHASE II AUDIT OF arXiv:2512.17703 & GONCHARENKO-LOUBEYRE (2005)")
    print("=" * 78)

    # Verify exact bilinear EQQ tensor identity
    rng = np.random.default_rng(12345)
    for _ in range(20):
        u1 = rng.normal(size=3); u1 /= np.linalg.norm(u1)
        u2 = rng.normal(size=3); u2 /= np.linalg.norm(u2)
        rh = rng.normal(size=3); rh /= np.linalg.norm(rh)
        Q1 = 1.5 * np.outer(u1, u1) - 0.5 * np.eye(3)
        Q2 = 1.5 * np.outer(u2, u2) - 0.5 * np.eye(3)
        assert abs(eqq_gamma_vec(u1, u2, rh) - eqq_tensor_gamma(Q1, Q2, rh)) < 1e-13

    # Verify EQQ Rcut convergence for cmcm_xrd
    M_cm = cell_matrix_from_params(PUBLISHED_CIFS["cmcm_xrd"]["cell"])
    mols_cm, _ = pair_molecules(np.array(PUBLISHED_CIFS["cmcm_xrd"]["frac"]), M_cm)
    e16, _ = compute_eqq_energy(M_cm, mols_cm, Rcut=16.0)
    e22, _ = compute_eqq_energy(M_cm, mols_cm, Rcut=22.0)
    e30, _ = compute_eqq_energy(M_cm, mols_cm, Rcut=30.0)
    assert abs(e22 - e30) < 0.005, f"EQQ convergence failed: {e22} vs {e30}"
    print(f"  EQQ convergence (cmcm_xrd): Rcut=16 -> {e16:+.4f}, 22 -> {e22:+.4f}, 30 Bohr -> {e30:+.4f} meV/H (|dE|={abs(e22-e30):.4f})")

    M_p3, frac_p3, _ = build_p3bar16_goncharenko(vol_per_H_A3=2.1541, ca=1.586, R_H2_A=0.725, phi_deg=30.0)
    scale_unscaled = 8.4843817 / PUBLISHED_CIFS["cmcm_xrd"]["cell"][0]
    exp_d = np.array([1.5972, 1.4625, 1.4018])          # Ji et al. 2019 130 GPa hcp (100, 002, 101)
    hcp_d_all = np.array([1.5972, 1.4625, 1.4018, 1.1102])  # + hcp (102)

    c_axes_frac = {
        "cmcm_xrd": np.array([0.0, 0.0, 1.0]),
        "cmcm_dft": np.array([0.0, 0.0, 1.0]),
        "p63m":     np.array([0.0, 0.0, 1.0]),
        "pca21":    np.array([0.0, 0.0, 1.0]),
        "p3bar16":  np.array([0.0, 0.0, 1.0]),
        "p21c8":    np.array([1.0, 0.0, 0.0]),  # a = 5.493 Bohr = c_hcp
    }

    print("\n  Structure | V/H(A3) | min_HH | 12NN_std | EQQ(st) | EQQ(lb) | 100/101(X) | I(d>1.7X) | wRMS(A) | 100/101(N) | nonHCP(X/N%) | theta_c(deg)")
    results = {}
    for name in ["cmcm_xrd", "cmcm_dft", "p21c24", "p21c8", "p63m", "pca21", "p3bar16"]:
        if name == "p3bar16":
            M, frac = M_p3, frac_p3
        else:
            M = cell_matrix_from_params(PUBLISHED_CIFS[name]["cell"])
            frac = np.array(PUBLISHED_CIFS[name]["frac"])
        M_A = M * BOHR_TO_A
        vol_H = abs(np.linalg.det(M_A)) / len(frac)
        mols, pairs = pair_molecules(frac, M)
        pair_map = {}
        for a, b in pairs:
            pair_map[a] = b; pair_map[b] = a
        min_hh = 1e9
        for i in range(len(frac)):
            for j in range(i + 1, len(frac)):
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            df = frac[j] - frac[i] + np.array([dx, dy, dz])
                            d = np.linalg.norm(df @ M_A)
                            if j == pair_map[i] and d < 0.85:
                                continue
                            if d < min_hh:
                                min_hh = d
        cms = np.array([m[0] for m in mols])
        nns = []
        for i in range(len(cms)):
            ds = []
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for j in range(len(cms)):
                            if i == j and dx == 0 and dy == 0 and dz == 0:
                                continue
                            ds.append(np.linalg.norm((cms[j] - cms[i] + np.array([dx, dy, dz])) @ M_A))
            ds.sort()
            nns.append(ds[:12])
        nn_std = float(np.std(nns))

        eqq_s, eqq_sJ = compute_eqq_energy(M, mols, Rcut=22.0, sig_th_deg=0.0, sig_ph_deg=0.0)
        eqq_l, eqq_lJ = compute_eqq_energy(M, mols, Rcut=22.0, sig_th_deg=18.0, sig_ph_deg=15.0)

        g_h2 = compute_powder_diffraction(M, mols, model="cov", u_rms_A=0.14, lib_sigma_deg=18.0)
        I100 = sum(g[1] for g in g_h2 if 1.56 <= g[0] <= 1.64)
        I101 = sum(g[1] for g in g_h2 if 1.38 <= g[0] <= 1.43)
        I_hi = sum(g[1] for g in g_h2 if g[0] > 1.70)
        wrms = math.sqrt(sum(g[1] * np.min((g[0] - exp_d) ** 2) for g in g_h2) / sum(g[1] for g in g_h2))

        g_d2 = compute_powder_diffraction(M, mols, model="neutron", u_rms_A=0.12, lib_sigma_deg=15.0)
        I100_n = sum(g[1] for g in g_d2 if 1.56 <= g[0] <= 1.64)
        I101_n = sum(g[1] for g in g_d2 if 1.38 <= g[0] <= 1.43)

        # Full-range [1.05, 2.60] A non-hcp superlattice sum (X-ray vs D2 neutron)
        non_hcp_x = sum(g[1] for g in g_h2 if np.min(np.abs(g[0] - hcp_d_all)) > 0.045)
        non_hcp_n = sum(g[1] for g in g_d2 if np.min(np.abs(g[0] - hcp_d_all)) > 0.045)

        # Molecular polar angles relative to hcp c-axis
        if name in c_axes_frac:
            c_vec = c_axes_frac[name] @ M
            c_hat = c_vec / np.linalg.norm(c_vec)
        else:
            B_rec = 2.0 * np.pi * np.linalg.inv(M_A).T
            H, K, L = np.meshgrid(np.arange(-4, 5), np.arange(-4, 5), np.arange(-6, 7), indexing="ij")
            hkl_t = np.stack([H.ravel(), K.ravel(), L.ravel()], axis=-1)
            G_t = hkl_t @ B_rec
            Q_t = np.linalg.norm(G_t, axis=1)
            msk = (Q_t > 2.0 * np.pi / 1.50) & (Q_t < 2.0 * np.pi / 1.43)
            Fcom = np.abs(np.sum(np.exp(2j * np.pi * (hkl_t[msk] @ cms.T)), axis=1)) / len(mols)
            best = int(np.argmax(Fcom))
            c_hat = G_t[msk][best] / Q_t[msk][best]
        thetas = sorted(math.degrees(math.acos(min(1.0, abs(float(np.dot(dv / np.linalg.norm(dv), c_hat)))))) for _, dv in mols)
        th_str = f"{min(thetas):.1f}-{max(thetas):.1f}" if (max(thetas) - min(thetas)) > 0.5 else f"{np.mean(thetas):.1f}"

        results[name] = dict(
            min_hh=min_hh, nn_std=nn_std, eqq_s=eqq_s, eqq_sJ=eqq_sJ, eqq_l=eqq_l,
            r100=I100 / I101, I_hi=I_hi, wrms=wrms, r100_n=I100_n / I101_n,
            non_hcp_x=non_hcp_x, non_hcp_n=non_hcp_n, thetas=thetas, g_h2=g_h2, g_d2=g_d2,
        )
        print(
            f"  {name:9s} | {vol_H:7.4f} | {min_hh:6.4f} | {nn_std:8.4f} | {eqq_s:+7.2f} | {eqq_l:+7.2f} | "
            f"{I100/I101:10.3f} | {I_hi:9.1f} | {wrms:7.4f} | {I100_n/I101_n:10.3f} | "
            f"{non_hcp_x:5.1f}/{non_hcp_n:4.1f}  | {th_str}"
        )

    # Texture-invariant hk0 checks for cmcm_xrd and cmcm_dft
    def find_peak(groups, d_target, tol=0.01):
        return sum(g[1] for g in groups if abs(g[0] - d_target) < tol)

    I200_x = find_peak(results["cmcm_xrd"]["g_h2"], 2.2774)
    I021_x = find_peak(results["cmcm_xrd"]["g_h2"], 1.9369)
    I220_x = find_peak(results["cmcm_xrd"]["g_h2"], 1.7065)
    I130_x = find_peak(results["cmcm_xrd"]["g_h2"], 1.6074)
    I021_n = find_peak(results["cmcm_xrd"]["g_d2"], 1.9369)
    I220_d = find_peak(results["cmcm_dft"]["g_h2"], 1.7289)
    I130_d = find_peak(results["cmcm_dft"]["g_h2"], 1.6271)
    I021_d = find_peak(results["cmcm_dft"]["g_h2"], 1.9145)
    M_xd = cell_matrix_from_params(PUBLISHED_CIFS["cmcm_xrd"]["cell"])
    g_x_iam = compute_powder_diffraction(M_xd, pair_molecules(np.array(PUBLISHED_CIFS["cmcm_xrd"]["frac"]), M_xd)[0], model="iam")
    M_df = cell_matrix_from_params(PUBLISHED_CIFS["cmcm_dft"]["cell"])
    g_d_iam = compute_powder_diffraction(M_df, pair_molecules(np.array(PUBLISHED_CIFS["cmcm_dft"]["frac"]), M_df)[0], model="iam")
    I021_x_iam = find_peak(g_x_iam, 1.9369)
    I021_d_iam = find_peak(g_d_iam, 1.9145)

    min_hh_unscaled = results["cmcm_xrd"]["min_hh"] * scale_unscaled
    print(f"\n  Unscaled NNVMC cmcm_discovered min_inter_HH = {min_hh_unscaled:.4f} A (scaled = {results['cmcm_xrd']['min_hh']:.4f} A)")
    print(f"  cmcm_xrd low-Q (021) at d=1.9369 A: I_IAM = {I021_x_iam:.2f}%, I_H2(cov+ZP) = {I021_x:.2f}%, I_D2(neutron) = {I021_n:.2f}%")
    print(f"  cmcm_xrd peak intensities (cov+ZP): (200)@2.2774A={I200_x:.2f}%, (021)@1.9369A={I021_x:.2f}%, (220)@1.7065A={I220_x:.2f}%, (130)@1.6074A={I130_x:.2f}%")
    print(f"  cmcm_xrd texture-invariant hk0 ratios (cov+ZP): I(200)/I(130) = {I200_x/I130_x:.2f}, I(220)/I(130) = {I220_x/I130_x:.2f}")
    print(f"  cmcm_dft low-Q (021) at d=1.9145 A: I_IAM = {I021_d_iam:.2f}%, I_H2(cov+ZP) = {I021_d:.2f}%, (220)={I220_d:.2f}%, (130)={I130_d:.2f}%, I(220)/I(130) = {I220_d/I130_d:.2f}")

    # Direct quantitative confrontation with Goncharenko & Loubeyre (Nature 435, 1206, 2005)
    d100_130 = exp_d[0]
    ratio_gl = 1.0 / 1.07
    ratio_002 = exp_d[1] / d100_130
    ba_cmcm_x = PUBLISHED_CIFS["cmcm_xrd"]["cell"][1] / PUBLISHED_CIFS["cmcm_xrd"]["cell"][0]
    ba_cmcm_d = PUBLISHED_CIFS["cmcm_dft"]["cell"][1] / PUBLISHED_CIFS["cmcm_dft"]["cell"][0]
    strain_pca21 = (PUBLISHED_CIFS["pca21"]["cell"][0] / (PUBLISHED_CIFS["pca21"]["cell"][1] * math.sqrt(3.0))) - 1.0
    strain_p21c8 = (PUBLISHED_CIFS["p21c8"]["cell"][2] / (PUBLISHED_CIFS["p21c8"]["cell"][1] * math.sqrt(3.0))) - 1.0
    print(f"  Goncharenko & Loubeyre (2005) (1.07 0 0)_hcp: d/d_100 = {ratio_gl:.4f} (l=0, near d_002/d_100={ratio_002:.4f})")
    print(f"  cmcm_xrd low-Q peaks d/d_100: (200)={2.2774/d100_130:.4f}, (021)={1.9369/d100_130:.4f} (l=1), (220)={1.7065/d100_130:.4f}")
    print(f"  Orthorhombic aspect ratios: cmcm_xrd b/a={ba_cmcm_x:.4f} ({100*(ba_cmcm_x/math.sqrt(3)-1):+.1f}% vs sqrt(3)), "
          f"cmcm_dft={ba_cmcm_d:.4f} ({100*(ba_cmcm_d/math.sqrt(3)-1):+.1f}%), "
          f"pca21 strain={100*strain_pca21:+.3f}%, p21c8 strain={100*strain_p21c8:+.3f}% (vs EDX precision 0.02%)")

    # Strict assertions
    assert min_hh_unscaled < 0.90 and results["cmcm_xrd"]["min_hh"] < 0.91
    assert results["p21c24"]["min_hh"] > 1.39 and results["pca21"]["min_hh"] > 1.50
    assert results["cmcm_xrd"]["eqq_s"] > 19.0 and results["cmcm_xrd"]["eqq_l"] > 10.5
    assert results["p21c24"]["eqq_s"] < -52.0 and results["pca21"]["eqq_s"] < -56.0 and results["p3bar16"]["eqq_s"] < -46.0
    assert I021_x_iam > 40.0 and I021_x > 40.0 and I021_n > 14.0 and I021_d_iam > 8.0 and I021_d > 9.5
    assert I200_x / I130_x > 4.0 and I220_x / I130_x > 3.0 and I220_d / I130_d > 1.5
    assert results["cmcm_xrd"]["r100"] < 0.032 and results["cmcm_xrd"]["r100_n"] < 0.020
    assert results["p21c24"]["wrms"] < results["p21c8"]["wrms"] < results["p63m"]["wrms"] < results["pca21"]["wrms"] < results["cmcm_xrd"]["wrms"]
    assert results["cmcm_xrd"]["wrms"] / results["p21c24"]["wrms"] > 3.0
    assert abs(np.mean(results["cmcm_xrd"]["thetas"]) - 90.0) < 0.05 and abs(np.mean(results["cmcm_dft"]["thetas"]) - 90.0) < 0.05
    assert results["p21c24"]["non_hcp_n"] > 30.0 and results["p21c24"]["non_hcp_x"] < 10.0
    print("  [PASS] Suite 2 verified: Cmcm-32 fails 130 GPa & <=63.4 GPa diffraction, steric, and EQQ tests; X-ray vs neutron contrast quantified.")


# ==============================================================================
# SUITE 3: EXACT 3Nx3N FACTOR-GROUP DECOMPOSITION & CONDITIONAL vs COLLECTIVE Q0
# ==============================================================================

def exact_factor_group(name, ops, prim_atoms, M_mat, mol_pairs, irreps, active_info):
    N = len(prim_atoms)
    A_mat = M_mat.T
    A_inv = np.linalg.inv(A_mat)
    G = len(ops)
    for R1, t1 in ops:
        for R2, t2 in ops:
            R12 = R1 @ R2
            t12 = (R1 @ t2 + t1) % 1.0
            assert any(
                np.allclose(R12, R3, atol=1e-5) and np.allclose(((t12 - t3 + 0.5) % 1.0) - 0.5, 0.0, atol=1e-4)
                for R3, t3 in ops
            ), f"{name}: group closure failed"

    B_t, B_v, B_l, mol_coms = [], [], [], []
    for i, j in mol_pairs:
        df = prim_atoms[j] - prim_atoms[i]
        df -= np.round(df)
        dvec = df @ M_mat
        e1 = dvec / np.linalg.norm(dvec)
        ref = np.array([0.0, 0.0, 1.0]) if abs(e1[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
        e2 = np.cross(ref, e1); e2 /= np.linalg.norm(e2)
        e3 = np.cross(e1, e2)
        for ax in (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])):
            v = np.zeros(3 * N); v[3 * i:3 * i + 3] = ax / math.sqrt(2); v[3 * j:3 * j + 3] = ax / math.sqrt(2); B_t.append(v)
        v = np.zeros(3 * N); v[3 * i:3 * i + 3] = -e1 / math.sqrt(2); v[3 * j:3 * j + 3] = +e1 / math.sqrt(2); B_v.append(v)
        for ep in (e2, e3):
            v = np.zeros(3 * N); v[3 * i:3 * i + 3] = -ep / math.sqrt(2); v[3 * j:3 * j + 3] = +ep / math.sqrt(2); B_l.append(v)
        mol_coms.append((prim_atoms[i] + 0.5 * df) % 1.0)
    B_t, B_v, B_l = np.array(B_t).T, np.array(B_v).T, np.array(B_l).T
    B_all = np.hstack([B_t, B_v, B_l])
    assert np.allclose(B_all.T @ B_all, np.eye(3 * N), atol=1e-10)

    mol_coms = np.array(mol_coms)
    nm = len(mol_coms)
    visited = set()
    orbits = []
    for m in range(nm):
        if m in visited:
            continue
        orb = set(); stab = []
        for idx_g, (Rf, tf) in enumerate(ops):
            q = (Rf @ mol_coms[m] + tf) % 1.0
            hits = [k for k in range(nm) if np.linalg.norm(((q - mol_coms[k] + 0.5) % 1.0) - 0.5) < 1e-3]
            assert len(hits) == 1
            orb.add(hits[0])
            if hits[0] == m:
                stab.append(idx_g)
        visited |= orb
        orbits.append((len(orb), len(stab), stab))

    chi_m, chi_v, chi_t, chi_l = [], [], [], []
    for Rf, tf in ops:
        Rc = A_mat @ Rf @ A_inv
        D = np.zeros((3 * N, 3 * N))
        for i in range(N):
            p2 = (Rf @ prim_atoms[i] + tf) % 1.0
            hits = [k for k in range(N) if np.linalg.norm(((p2 - prim_atoms[k] + 0.5) % 1.0) - 0.5) < 1e-3]
            assert len(hits) == 1
            k = hits[0]
            D[3 * k:3 * k + 3, 3 * i:3 * i + 3] = Rc
        assert np.allclose(B_t.T @ D @ B_v, 0.0, atol=1e-5)
        assert np.allclose(B_t.T @ D @ B_l, 0.0, atol=1e-5)
        assert np.allclose(B_v.T @ D @ B_l, 0.0, atol=1e-5)
        chi_m.append(np.trace(D))
        chi_v.append(np.trace(B_v.T @ D @ B_v))
        chi_t.append(np.trace(B_t.T @ D @ B_t))
        chi_l.append(np.trace(B_l.T @ D @ B_l))

    def decomp(chi):
        out = {}
        for ir, cvec in irreps.items():
            val = np.sum(np.conj(cvec) * np.array(chi)) / G
            assert abs(val.imag) < 1e-6 and abs(val.real - round(val.real)) < 1e-4
            out[ir] = int(round(val.real))
        return out

    mm, mv, mt, ml = decomp(chi_m), decomp(chi_v), decomp(chi_t), decomp(chi_l)
    for ir in irreps:
        assert mv[ir] + mt[ir] + ml[ir] == mm[ir], f"{name}: mechanical sum rule violated at {ir}"
    m_ac = active_info["acoustic"]
    m_opt = {k: mt[k] - m_ac.get(k, 0) + ml[k] for k in irreps}

    def cp(md, key):
        return int(round(sum(md[ir] * w for ir, w in active_info[key].items())))

    n_q0_site = 0
    for _, _, sidxs in orbits:
        has_rot3 = any(not np.allclose(ops[g][0] @ ops[g][0], np.eye(3), atol=1e-4) for g in sidxs)
        n_q0_site += 1 if has_rot3 else 2

    lib_R = cp(ml, "Raman")
    print(
        f"  {name:11s} | Zp={N:2d} ({nm:2d}H2) | sites={len(orbits)} | "
        f"Q0_site_max={n_q0_site:2d} | Q0_Dav_R={lib_R:2d} | "
        f"Vib(R/IR)={cp(mv,'Raman'):2d}/{cp(mv,'IR'):2d} | Lib(R/IR)={lib_R:2d}/{cp(ml,'IR'):2d} | "
        f"OptPh(R/IR)={cp(m_opt,'Raman'):2d}/{cp(m_opt,'IR'):2d}"
    )
    return dict(
        mm=mm, mv=mv, mt=mt, ml=ml, m_opt=m_opt, n_q0_site=n_q0_site, n_q0_dav=lib_R,
        vib_R=cp(mv, "Raman"), vib_IR=cp(mv, "IR"),
        lib_R=lib_R, lib_IR=cp(ml, "IR"),
        ph_R=cp(m_opt, "Raman"), ph_IR=cp(m_opt, "IR"),
    )


def suite_3_factor_group_correction():
    print("\n" + "=" * 78)
    print("SUITE 3: EXACT 3Nx3N FACTOR-GROUP ANALYSIS (SINGLE-SITE vs COLLECTIVE DAVYDOV)")
    print("=" * 78)

    # --- 1. Cmcm-32 (primitive cell Zp = 16 atoms = 8 H2 molecules) ---
    P_C = np.array([[0.5, -0.5, 0.0], [0.5, 0.5, 0.0], [0.0, 0.0, 1.0]])
    Pi_C = np.linalg.inv(P_C)
    ops_Cmcm_conv = [
        (np.diag([ 1.,  1.,  1.]), np.array([0., 0., 0.0])),
        (np.diag([-1., -1.,  1.]), np.array([0., 0., 0.5])),
        (np.diag([-1.,  1., -1.]), np.array([0., 0., 0.5])),
        (np.diag([ 1., -1., -1.]), np.array([0., 0., 0.0])),
        (np.diag([-1., -1., -1.]), np.array([0., 0., 0.0])),
        (np.diag([ 1.,  1., -1.]), np.array([0., 0., 0.5])),
        (np.diag([ 1., -1.,  1.]), np.array([0., 0., 0.5])),
        (np.diag([-1.,  1.,  1.]), np.array([0., 0., 0.0])),
    ]
    ops_Cmcm_prim = [(Pi_C @ R @ P_C, (Pi_C @ t) % 1.0) for R, t in ops_Cmcm_conv]
    ir_D2h = {
        "Ag":  [1,  1,  1,  1,  1,  1,  1,  1],
        "B1g": [1,  1, -1, -1,  1,  1, -1, -1],
        "B2g": [1, -1,  1, -1,  1, -1,  1, -1],
        "B3g": [1, -1, -1,  1,  1, -1, -1,  1],
        "Au":  [1,  1,  1,  1, -1, -1, -1, -1],
        "B1u": [1,  1, -1, -1, -1, -1,  1,  1],
        "B2u": [1, -1,  1, -1, -1,  1, -1,  1],
        "B3u": [1, -1, -1,  1, -1,  1,  1, -1],
    }
    act_D2h = {"Raman": {"Ag": 1, "B1g": 1, "B2g": 1, "B3g": 1},
               "IR": {"B1u": 1, "B2u": 1, "B3u": 1},
               "acoustic": {"B1u": 1, "B2u": 1, "B3u": 1}}
    conv_cmcm = np.array(PUBLISHED_CIFS["cmcm_xrd"]["frac"])
    prim_cmcm = []
    for p in conv_cmcm:
        q = (Pi_C @ p) % 1.0
        if not any(np.linalg.norm(((q - r + 0.5) % 1.0) - 0.5) < 1e-3 for r in prim_cmcm):
            prim_cmcm.append(q)
    prim_cmcm = np.array(prim_cmcm)
    assert len(prim_cmcm) == 16
    M_cmcm_prim = P_C.T @ cell_matrix_from_params(PUBLISHED_CIFS["cmcm_xrd"]["cell"])
    _, pairs_cmcm = pair_molecules(prim_cmcm, M_cmcm_prim)
    res_cmcm = exact_factor_group("Cmcm-32", ops_Cmcm_prim, prim_cmcm, M_cmcm_prim, pairs_cmcm, ir_D2h, act_D2h)

    assert res_cmcm["mm"] == {"Ag": 8, "B1g": 8, "B2g": 4, "B3g": 4, "Au": 4, "B1u": 4, "B2u": 8, "B3u": 8}
    assert res_cmcm["mv"] == {"Ag": 3, "B1g": 1, "B2g": 0, "B3g": 0, "Au": 0, "B1u": 0, "B2u": 3, "B3u": 1}
    assert res_cmcm["ml"] == {"Ag": 1, "B1g": 3, "B2g": 3, "B3g": 1, "Au": 3, "B1u": 1, "B2u": 1, "B3u": 3}
    assert res_cmcm["m_opt"] == {"Ag": 5, "B1g": 7, "B2g": 4, "B3g": 4, "Au": 4, "B1u": 3, "B2u": 4, "B3u": 6}
    paper_lib = {"Ag": 0, "B1g": 0, "B2g": 4, "B3g": 4, "Au": 4, "B1u": 4, "B2u": 0, "B3u": 0}
    paper_sum = {ir: res_cmcm["mv"][ir] + res_cmcm["mt"][ir] + paper_lib[ir] for ir in ir_D2h}
    assert paper_sum == {"Ag": 7, "B1g": 5, "B2g": 5, "B3g": 7, "Au": 5, "B1u": 7, "B2u": 7, "B3u": 5}
    assert paper_sum != res_cmcm["mm"]
    assert res_cmcm["ph_IR"] == 13 and res_cmcm["m_opt"]["Au"] == 4

    # --- 2. P21/c-8 and P21/c-24 ---
    ops_P21c = [
        (np.diag([ 1.,  1.,  1.]), np.array([0., 0., 0.])),
        (np.diag([-1.,  1., -1.]), np.array([0., 0.5, 0.5])),
        (np.diag([-1., -1., -1.]), np.array([0., 0., 0.])),
        (np.diag([ 1., -1.,  1.]), np.array([0., 0.5, 0.5])),
    ]
    ir_C2h = {"Ag": [1, 1, 1, 1], "Bg": [1, -1, 1, -1], "Au": [1, 1, -1, -1], "Bu": [1, -1, -1, 1]}
    act_C2h = {"Raman": {"Ag": 1, "Bg": 1}, "IR": {"Au": 1, "Bu": 1}, "acoustic": {"Au": 1, "Bu": 2}}
    res_p21c8 = exact_factor_group(
        "P21/c-8", ops_P21c, np.array(PUBLISHED_CIFS["p21c8"]["frac"]),
        cell_matrix_from_params(PUBLISHED_CIFS["p21c8"]["cell"]),
        pair_molecules(np.array(PUBLISHED_CIFS["p21c8"]["frac"]), cell_matrix_from_params(PUBLISHED_CIFS["p21c8"]["cell"]))[1],
        ir_C2h, act_C2h,
    )
    res_p21c24 = exact_factor_group(
        "P21/c-24", ops_P21c, np.array(PUBLISHED_CIFS["p21c24"]["frac"]),
        cell_matrix_from_params(PUBLISHED_CIFS["p21c24"]["cell"]),
        pair_molecules(np.array(PUBLISHED_CIFS["p21c24"]["frac"]), cell_matrix_from_params(PUBLISHED_CIFS["p21c24"]["cell"]))[1],
        ir_C2h, act_C2h,
    )

    # --- 3. Pca21-8 ---
    ops_Pca21 = [
        (np.diag([ 1.,  1., 1.]), np.array([0., 0., 0.])),
        (np.diag([-1., -1., 1.]), np.array([0., 0., 0.5])),
        (np.diag([-1.,  1., 1.]), np.array([0.5, 0., 0.5])),
        (np.diag([ 1., -1., 1.]), np.array([0.5, 0., 0.])),
    ]
    ir_C2v = {"A1": [1, 1, 1, 1], "A2": [1, 1, -1, -1], "B1": [1, -1, 1, -1], "B2": [1, -1, -1, 1]}
    act_C2v = {"Raman": {"A1": 1, "A2": 1, "B1": 1, "B2": 1}, "IR": {"A1": 1, "B1": 1, "B2": 1}, "acoustic": {"A1": 1, "B1": 1, "B2": 1}}
    res_pca21 = exact_factor_group(
        "Pca21-8", ops_Pca21, np.array(PUBLISHED_CIFS["pca21"]["frac"]),
        cell_matrix_from_params(PUBLISHED_CIFS["pca21"]["cell"]),
        pair_molecules(np.array(PUBLISHED_CIFS["pca21"]["frac"]), cell_matrix_from_params(PUBLISHED_CIFS["pca21"]["cell"]))[1],
        ir_C2v, act_C2v,
    )

    # --- 4. P63/m-16 ---
    R6 = np.array([[1, -1, 0], [1, 0, 0], [0, 0, 1]], dtype=float)
    ops_P63m = []
    Rc_cur, tc_cur = np.eye(3), np.zeros(3)
    for _ in range(6):
        ops_P63m.append((Rc_cur.copy(), tc_cur.copy()))
        ops_P63m.append((-Rc_cur.copy(), (-tc_cur) % 1.0))
        Rc_cur = R6 @ Rc_cur
        tc_cur = (R6 @ tc_cur + np.array([0.0, 0.0, 0.5])) % 1.0
    w6 = np.exp(1j * math.pi / 3.0)
    ir_C6h = {
        f"{nm}{ps}": np.array([v for k in range(6) for v in (w6 ** (m * k), par * w6 ** (m * k))])
        for m, nm in [(0, "A"), (3, "B"), (1, "E1+"), (5, "E1-"), (2, "E2+"), (4, "E2-")]
        for par, ps in [(1, "g"), (-1, "u")]
    }
    act_C6h = {
        "Raman": {"Ag": 1, "E1+g": 0.5, "E1-g": 0.5, "E2+g": 0.5, "E2-g": 0.5},
        "IR": {"Au": 1, "E1+u": 0.5, "E1-u": 0.5},
        "acoustic": {"Au": 1, "E1+u": 1, "E1-u": 1},
    }
    res_p63m = exact_factor_group(
        "P63/m-16", ops_P63m, np.array(PUBLISHED_CIFS["p63m"]["frac"]),
        cell_matrix_from_params(PUBLISHED_CIFS["p63m"]["cell"]),
        pair_molecules(np.array(PUBLISHED_CIFS["p63m"]["frac"]), cell_matrix_from_params(PUBLISHED_CIFS["p63m"]["cell"]))[1],
        ir_C6h, act_C6h,
    )

    # --- 5. Cmc21-4 & P-1-24 ---
    ops_Cmc21_conv = [
        (np.diag([ 1.,  1., 1.]), np.array([0., 0., 0.])),
        (np.diag([-1., -1., 1.]), np.array([0., 0., 0.5])),
        (np.diag([-1.,  1., 1.]), np.array([0., 0., 0.])),
        (np.diag([ 1., -1., 1.]), np.array([0., 0., 0.5])),
    ]
    ops_Cmc21 = [(Pi_C @ R @ P_C, (Pi_C @ t) % 1.0) for R, t in ops_Cmc21_conv]
    M_cmc21 = P_C.T @ np.diag([1.84, 3.19, 2.93])
    atoms_cmc21 = np.array([
        (Pi_C @ np.array(p)) % 1.0
        for p in ([0, 0.40, 0.33], [0, 0.26, 0.17], [0, 0.60, 0.83], [0, 0.74, 0.67])
    ])
    res_cmc21 = exact_factor_group("Cmc21-4", ops_Cmc21, atoms_cmc21, M_cmc21, pair_molecules(atoms_cmc21, M_cmc21)[1], ir_C2v, act_C2v)

    pts_p1 = np.array([[0.12, 0.13, 0.11], [0.38, 0.17, 0.14], [0.15, 0.42, 0.19],
                       [0.41, 0.39, 0.23], [0.18, 0.21, 0.41], [0.36, 0.34, 0.44]])
    us_p1 = np.array([[1, 0.2, 0.1], [0.1, 1, 0.3], [0.3, 0.1, 1],
                      [1, -0.3, 0.2], [0.2, 1, -0.2], [-0.1, 0.3, 1]], dtype=float)
    us_p1 /= np.linalg.norm(us_p1, axis=1, keepdims=True)
    atoms_p1 = np.array([q for p, u in zip(pts_p1, us_p1) for q in ((p - 0.03 * u) % 1.0, (p + 0.03 * u) % 1.0, (-p - 0.03 * u) % 1.0, (-p + 0.03 * u) % 1.0)])
    ops_P1 = [(np.eye(3), np.zeros(3)), (-np.eye(3), np.zeros(3))]
    ir_Ci = {"Ag": [1, 1], "Au": [1, -1]}
    act_Ci = {"Raman": {"Ag": 1}, "IR": {"Au": 1}, "acoustic": {"Au": 3}}
    res_p1bar = exact_factor_group("P-1-24", ops_P1, atoms_p1, np.eye(3) * 10.0, pair_molecules(atoms_p1, np.eye(3) * 10.0)[1], ir_Ci, act_Ci)

    # --- 6. P-3-16 (Goncharenko & Loubeyre 2005 local tetrahedral hcp model) ---
    M_p3, frac_p3, ops_P3bar = build_p3bar16_goncharenko()
    w3 = np.exp(2j * math.pi / 3.0)
    ir_C3i = {
        "Ag":  np.array([1,  1, 1,     1,     1,      1], dtype=complex),
        "Au":  np.array([1, -1, 1,    -1,     1,     -1], dtype=complex),
        "E+g": np.array([1,  1, w3,    w3,    w3**2,  w3**2], dtype=complex),
        "E-g": np.array([1,  1, w3**2, w3**2, w3,     w3], dtype=complex),
        "E+u": np.array([1, -1, w3,   -w3,    w3**2, -w3**2], dtype=complex),
        "E-u": np.array([1, -1, w3**2,-w3**2, w3,    -w3], dtype=complex),
    }
    act_C3i = {
        "Raman": {"Ag": 1, "E+g": 0.5, "E-g": 0.5},
        "IR": {"Au": 1, "E+u": 0.5, "E-u": 0.5},
        "acoustic": {"Au": 1, "E+u": 1, "E-u": 1},
    }
    res_p3bar = exact_factor_group("P-3-16", ops_P3bar, frac_p3, M_p3, pair_molecules(frac_p3, M_p3)[1], ir_C3i, act_C3i)

    # --- 7. P63/mmc-4 (uniaxial c-aligned hcp reference; unconditionally < 4 even in Davydov limit!) ---
    # Use P63/m subgroup (order 12, C6h) or full D6h (order 24): let's build exact D6h (P63/mmc, No. 194)!
    # Generators: C6z + (0,0,1/2), i, and C2'(x,-y,-z in hex -> (0,1,0; 1,0,0; 0,0,-1))
    M_hcp = cell_matrix_from_params([3.5, 3.5, 5.55, 90.0, 90.0, 120.0])
    C2p = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, -1.0]])
    ops_P63mmc = []
    for R, t in ops_P63m:
        ops_P63mmc.append((R, t))
        ops_P63mmc.append((R @ C2p, t.copy()))
    assert len(ops_P63mmc) == 24
    # Classify D6h operations by det, trace, and hex axis:
    # Build character table directly via exact matrices in Cartesian coords
    A_hcp = M_hcp.T; Ai_hcp = np.linalg.inv(A_hcp)
    def d6h_class(Rf):
        Rc = A_hcp @ Rf @ Ai_hcp
        det = round(np.linalg.det(Rc))
        R_prop = Rc if det == 1 else -Rc
        tr = round(np.trace(R_prop))
        # Proper rotation classes of D6: E(tr=3), 2C6(tr=2), 2C3(tr=0), C2z(tr=-1, Rzz=1), 3C2'(tr=-1, Rzz=-1, fixes a1/a2/a1+a2), 3C2''(tr=-1, Rzz=-1, other)
        if tr == 3:
            c = "E"
        elif tr == 2:
            c = "2C6"
        elif tr == 0:
            c = "2C3"
        elif R_prop[2, 2] > 0.5:
            c = "C2"
        else:
            # Distinguish C2' (in P63/mmc: fixes [1,1,0] type -> Rf = (0,1;1,0) or (-1,0;-1,1) or (1,-1;0,-1)) vs C2''
            # Check if Rf fixes (1,0,0), (0,1,0), or (1,1,0)
            v1 = Rf @ np.array([1.0, 1.0, 0.0])
            v2 = Rf @ np.array([1.0, 0.0, 0.0])
            v3 = Rf @ np.array([0.0, 1.0, 0.0])
            if np.allclose(v1, [1, 1, 0]) or np.allclose(v2, [-1, -1, 0]) or np.allclose(Rf @ np.array([1, -1, 0]), [-1, 1, 0]):
                # Use exact trace of proper matrix on [1,1,0] vs [1,-1,0]
                pass
            # Direct test: C2' = C2p (0,1,0; 1,0,0; 0,0,-1) has Rf@[1,1,0]=[1,1,0], Rf@[1,0,0]=[0,1,0]
            # Wait: conjugacy class of C2p under C6z:
            c2p_orbit = [np.linalg.matrix_power(R6, k) @ C2p @ np.linalg.matrix_power(R6, (6 - k) % 6) for k in range(6)]
            # Wait: R_prop in frac coords is Rf if det==1 else -Rf
            Rp_f = Rf if det == 1 else -Rf
            c = "3C2p" if any(np.allclose(Rp_f, m) for m in c2p_orbit) else "3C2pp"
        return c if det == 1 else "i" + c

    d6h_tbl = {
        "A1g": {"E":1,"2C6":1,"2C3":1,"C2":1,"3C2p":1,"3C2pp":1,"iE":1,"i2C6":1,"i2C3":1,"iC2":1,"i3C2p":1,"i3C2pp":1},
        "A2g": {"E":1,"2C6":1,"2C3":1,"C2":1,"3C2p":-1,"3C2pp":-1,"iE":1,"i2C6":1,"i2C3":1,"iC2":1,"i3C2p":-1,"i3C2pp":-1},
        "B1g": {"E":1,"2C6":-1,"2C3":1,"C2":-1,"3C2p":1,"3C2pp":-1,"iE":1,"i2C6":-1,"i2C3":1,"iC2":-1,"i3C2p":1,"i3C2pp":-1},
        "B2g": {"E":1,"2C6":-1,"2C3":1,"C2":-1,"3C2p":-1,"3C2pp":1,"iE":1,"i2C6":-1,"i2C3":1,"iC2":-1,"i3C2p":-1,"i3C2pp":1},
        "E1g": {"E":2,"2C6":1,"2C3":-1,"C2":-2,"3C2p":0,"3C2pp":0,"iE":2,"i2C6":1,"i2C3":-1,"iC2":-2,"i3C2p":0,"i3C2pp":0},
        "E2g": {"E":2,"2C6":-1,"2C3":-1,"C2":2,"3C2p":0,"3C2pp":0,"iE":2,"i2C6":-1,"i2C3":-1,"iC2":2,"i3C2p":0,"i3C2pp":0},
        "A1u": {"E":1,"2C6":1,"2C3":1,"C2":1,"3C2p":1,"3C2pp":1,"iE":-1,"i2C6":-1,"i2C3":-1,"iC2":-1,"i3C2p":-1,"i3C2pp":-1},
        "A2u": {"E":1,"2C6":1,"2C3":1,"C2":1,"3C2p":-1,"3C2pp":-1,"iE":-1,"i2C6":-1,"i2C3":-1,"iC2":-1,"i3C2p":1,"i3C2pp":1},
        "B1u": {"E":1,"2C6":-1,"2C3":1,"C2":-1,"3C2p":1,"3C2pp":-1,"iE":-1,"i2C6":1,"i2C3":-1,"iC2":1,"i3C2p":-1,"i3C2pp":1},
        "B2u": {"E":1,"2C6":-1,"2C3":1,"C2":-1,"3C2p":-1,"3C2pp":1,"iE":-1,"i2C6":1,"i2C3":-1,"iC2":1,"i3C2p":1,"i3C2pp":-1},
        "E1u": {"E":2,"2C6":1,"2C3":-1,"C2":-2,"3C2p":0,"3C2pp":0,"iE":-2,"i2C6":-1,"i2C3":1,"iC2":2,"i3C2p":0,"i3C2pp":0},
        "E2u": {"E":2,"2C6":-1,"2C3":-1,"C2":2,"3C2p":0,"3C2pp":0,"iE":-2,"i2C6":1,"i2C3":1,"iC2":-2,"i3C2p":0,"i3C2pp":0},
    }
    op_classes = [d6h_class(Rf) for Rf, _ in ops_P63mmc]
    ir_D6h = {ir: np.array([d6h_tbl[ir][c] for c in op_classes], dtype=float) for ir in d6h_tbl}
    act_D6h = {
        "Raman": {"A1g": 1, "E1g": 1, "E2g": 1},
        "IR": {"A2u": 1, "E1u": 1},
        "acoustic": {"A2u": 1, "E1u": 1},
    }
    atoms_hcp = np.array([
        [1/3, 2/3, 0.25 - 0.12], [1/3, 2/3, 0.25 + 0.12],
        [2/3, 1/3, 0.75 - 0.12], [2/3, 1/3, 0.75 + 0.12],
    ])
    res_hcp = exact_factor_group("P63/mmc-4", ops_P63mmc, atoms_hcp, M_hcp, pair_molecules(atoms_hcp, M_hcp)[1], ir_D6h, act_D6h)

    # Assert BOTH conditional single-site bounds AND collective Davydov counts!
    assert res_hcp["n_q0_site"] == 1 and res_hcp["n_q0_dav"] == 1  # unconditionally < 4!
    assert res_p21c8["n_q0_site"] == 2 and res_p21c8["n_q0_dav"] == 4
    assert res_pca21["n_q0_site"] == 2 and res_pca21["n_q0_dav"] == 8
    assert res_cmc21["n_q0_site"] == 2 and res_cmc21["n_q0_dav"] == 4
    assert res_p63m["n_q0_site"] == 3 and res_p63m["n_q0_dav"] == 4
    assert res_p3bar["n_q0_site"] == 3 and res_p3bar["n_q0_dav"] == 5
    assert res_p21c24["n_q0_site"] == 6 and res_p21c24["n_q0_dav"] == 12
    assert res_p1bar["n_q0_site"] == 12 and res_p1bar["n_q0_dav"] == 12
    print("  [PASS] Suite 3 verified: exact Cmcm correction + conditional single-site vs collective Davydov Q0 counts.")


# ==============================================================================
# SUITE 4: QUANTUM HINDERED ROTOR, Q0 UNIVERSALITY & INTERMOLECULAR COUPLING TEST
# ==============================================================================

def solve_hindered_rotor(B, V20, V22=0.0, Jmax=16, parity="odd"):
    basis = [
        (J, m)
        for J in range(Jmax + 1)
        if (parity == "all" or (parity == "even" and J % 2 == 0) or (parity == "odd" and J % 2 == 1))
        for m in range(-J, J + 1)
    ]
    nb = len(basis)
    xs, ws = np.polynomial.legendre.leggauss(48)
    thetas = np.arccos(xs)
    Y = np.array([np.real(sph_harm_y(J, m, thetas, 0.0)) for J, m in basis])
    P2 = 0.5 * (3.0 * xs ** 2 - 1.0)
    S2 = 1.0 - xs ** 2
    H = np.zeros((nb, nb))
    for i, (J1, m1) in enumerate(basis):
        H[i, i] += B * J1 * (J1 + 1)
        for j in range(i, nb):
            J2, m2 = basis[j]
            if m1 == m2:
                val = 2.0 * np.pi * np.sum(ws * Y[i] * P2 * Y[j]) * V20
                H[i, j] += val
                if i != j:
                    H[j, i] += val
            elif abs(m1 - m2) == 2:
                val = 0.5 * np.pi * np.sum(ws * Y[i] * S2 * Y[j]) * V22
                H[i, j] += val
                if i != j:
                    H[j, i] += val
    return np.linalg.eigh(H)[0]


def solve_mf_critical_coupling(Jmax=18):
    Js = list(range(0, Jmax + 1, 2))
    xs, ws = np.polynomial.legendre.leggauss(48)
    th = np.arccos(xs)
    Y = np.array([np.real(sph_harm_y(J, 0, th, 0.0)) for J in Js])
    P2_x = 0.5 * (3.0 * xs ** 2 - 1.0)
    P2_mat = 2.0 * np.pi * (Y * (ws * P2_x)[None, :]) @ Y.T
    H0 = np.diag([float(J * (J + 1)) for J in Js])

    def min_E(lam):
        best_E, best_eta = 0.0, 0.0
        for h in np.linspace(-25.0, 25.0, 501):
            _, vecs = np.linalg.eigh(H0 - h * P2_mat)
            psi = vecs[:, 0]
            eta = float(psi @ P2_mat @ psi)
            E = float(psi @ H0 @ psi) - 0.5 * lam * eta * eta
            if E < best_E:
                best_E, best_eta = E, eta
        return best_E, best_eta

    lo, hi = 10.0, 16.0
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        if min_E(mid)[0] < -1e-9:
            hi = mid
        else:
            lo = mid
    _, eta_c = min_E(hi + 1e-4)
    return hi, eta_c


def solve_exact_j1_pair_eqq():
    """Exact 9x9 diagonalization of nearest-neighbor (J1=1, J2=1) EQQ pair Hamiltonian in units of Gamma_EQQ."""
    xs, ws = np.polynomial.legendre.leggauss(12)
    th = np.arccos(xs)
    nphi = 12
    phis = np.linspace(0.0, 2.0 * np.pi, nphi, endpoint=False)
    wphi = 2.0 * np.pi / nphi
    W = ws[:, None] * wphi
    ux = np.sin(th)[:, None] * np.cos(phis)[None, :]
    uy = np.sin(th)[:, None] * np.sin(phis)[None, :]
    uz = np.cos(th)[:, None] * np.ones_like(phis)[None, :]
    u = [ux, uy, uz]
    ms = [-1, 0, 1]
    Q_ops = np.zeros((3, 3, 3, 3), dtype=np.complex128)
    for i1, m1 in enumerate(ms):
        Y1 = np.conj(sph_harm_y(1, m1, th[:, None], phis[None, :]))
        for i2, m2 in enumerate(ms):
            Y2 = sph_harm_y(1, m2, th[:, None], phis[None, :])
            for a in range(3):
                for b in range(3):
                    qab = 1.5 * u[a] * u[b] - (0.5 if a == b else 0.0)
                    Q_ops[a, b, i1, i2] = np.sum(W * Y1 * qab * Y2)
    H_pair = (25.0 / 8.0) * (140.0 / 9.0) * np.kron(Q_ops[2, 2], Q_ops[2, 2])
    for a in range(3):
        H_pair -= (25.0 / 8.0) * (80.0 / 9.0) * np.kron(Q_ops[2, a], Q_ops[a, 2])
    for a in range(3):
        for b in range(3):
            H_pair += (25.0 / 8.0) * (8.0 / 9.0) * np.kron(Q_ops[a, b], Q_ops[a, b])
    return np.linalg.eigvalsh(H_pair)


def suite_4_quantum_rotor():
    print("\n" + "=" * 78)
    print("SUITE 4: QUANTUM HINDERED ROTOR, Q0 UNIVERSALITY & D2-II COUPLING AUDIT")
    print("=" * 78)

    # Convergence check
    e12 = solve_hindered_rotor(B_ROT_CM["D2"], 200.0, 40.0, Jmax=12, parity="odd")[:3]
    e16 = solve_hindered_rotor(B_ROT_CM["D2"], 200.0, 40.0, Jmax=16, parity="odd")[:3]
    e20 = solve_hindered_rotor(B_ROT_CM["D2"], 200.0, 40.0, Jmax=20, parity="odd")[:3]
    assert np.max(np.abs(e16 - e12)) < 1e-11 and np.max(np.abs(e20 - e16)) < 1e-11
    print(f"  Jmax convergence (D2, V20=200, V22=40): |E16-E12|={np.max(np.abs(e16-e12)):.2e}, |E20-E16|={np.max(np.abs(e20-e16)):.2e} cm^-1")

    # 1st-order ratio check
    e_o_pert = solve_hindered_rotor(B_ROT_CM["H2"], 1.0, 0.0, Jmax=12, parity="odd")
    e_e_pert = solve_hindered_rotor(B_ROT_CM["H2"], 1.0, 0.0, Jmax=12, parity="even")
    ratio_1st = (e_e_pert[5] - e_e_pert[1]) / (e_o_pert[2] - e_o_pert[0])
    assert abs(ratio_1st - 20.0 / 21.0) < 2e-3
    print(f"  Perturbative S0(0)_span / Q0(J=1) = {ratio_1st:.6f} (exact 1st-order 20/21 = {20/21:.6f})")

    # 50 GPa benchmark
    q0_H2 = solve_hindered_rotor(B_ROT_CM["H2"], 125.0, 0.0, Jmax=16, parity="odd")
    q0_D2 = solve_hindered_rotor(B_ROT_CM["D2"], 125.0, 0.0, Jmax=16, parity="odd")
    s0_H2 = solve_hindered_rotor(B_ROT_CM["H2"], 125.0, 0.0, Jmax=16, parity="even")
    w_q0_H2 = q0_H2[2] - q0_H2[0]
    w_q0_D2 = q0_D2[2] - q0_D2[0]
    s0_levels = sorted(set(float(x) for x in np.round(s0_H2[1:6] - s0_H2[0], 3)))
    asym_ratio = (s0_levels[1] - s0_levels[0]) / (s0_levels[2] - s0_levels[1])
    print(f"  At V20=+125 cm^-1 (~50 GPa): Q0(H2)={w_q0_H2:.2f}, Q0(D2)={w_q0_D2:.2f} cm^-1 (diff={w_q0_D2-w_q0_H2:+.2f} cm^-1 = {100*(w_q0_D2-w_q0_H2)/w_q0_H2:+.2f}%)")
    print(f"  H2 S0(0) triplet = {s0_levels} cm^-1 (span={s0_levels[2]-s0_levels[0]:.2f}, spacing ratio={asym_ratio:.2f} > 1 => V20 > 0)")
    assert abs(w_q0_H2 - w_q0_D2) < 2.5 and asym_ratio > 2.0

    # Mean-field quantum ordering threshold & isotope-universal Q0(Pc)/B
    lam_c, eta_c = solve_mf_critical_coupling(Jmax=18)
    assert abs(lam_c - 13.30307) < 0.002 and abs(eta_c - 0.3537) < 0.002
    print(f"  Exact MF quantum EQQ critical coupling: lambda_c / B = {lam_c:.5f}, jump eta_c = {eta_c:+.4f}")

    inv_D2 = 55.0 / B_ROT_CM["D2"]
    inv_HD = 83.0 / B_ROT_CM["HD"]
    inv_H2 = 115.0 / B_ROT_CM["H2"]
    print(f"  Isotope-universal ordering ratio Q0(Pc)/B_iso: D2={inv_D2:.2f}, HD={inv_HD:.2f}, H2={inv_H2:.2f}")
    assert 1.75 < inv_D2 < 2.05 and 1.75 < inv_HD < 2.05 and 1.75 < inv_H2 < 2.05

    kBT_10K = 0.695035 * 10.0
    p_hot = math.exp(-117.0 / kBT_10K)
    assert p_hot < 1e-7
    print(f"  Boltzmann factor exp(-117 cm^-1 / k_B*10K) = {p_hot:.2e} (hot J=1 intra-multiplet lines frozen out)")

    # --- Quantitative single-site vs intermolecular EQQ coupling audit for D2-II (Req 1) ---
    print("\n  Quantitative D2-II single-site vs intermolecular EQQ coupling test (hcp z=12):")
    for x, lbl in [
        (1.0 / 3.0, "Normal D2 quenched (x_J1=1/3)"),
        (0.10,      "Partially converted (x_J1=0.10)"),
        (0.02,      "Dilute H2 (arXiv:2511.16010, x=0.02)"),
        (0.001,     "Equilibrated D2 <5 K (x=0.001)"),
    ]:
        p0 = (1.0 - x) ** 12
        p1 = 12.0 * x * (1.0 - x) ** 11
        p2p = 1.0 - p0 - p1
        print(f"    {lbl:38s}: P(nn=0)={100*p0:6.2f}%, P(nn=1)={100*p1:5.2f}%, P(nn>=2)={100*p2p:6.2f}%, <nn>={12*x:.2f}")
    assert abs((2.0 / 3.0) ** 12 - 0.0077073) < 1e-5
    assert abs((0.98) ** 12 - 0.784717) < 1e-4

    ev_pair = solve_exact_j1_pair_eqq()
    expected_ev = np.array([-4.0, -4.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 6.0])
    assert np.allclose(ev_pair, expected_ev, atol=1e-10), f"Pair eigenvalues mismatch: {ev_pair}"
    print(f"  Exact 9x9 J=1 EQQ pair spectrum / Gamma_EQQ = {np.round(ev_pair, 4).tolist()} (span = 10.0000 Gamma_EQQ)")

    # Loubeyre et al. (Nature 383, 702, 1996) Vinet EOS for H2 (D2 ~0.4% smaller V) + Ji 2019 130 GPa point
    V0_cm3, K0, K0p = 25.43, 0.162, 6.813
    eta_v = 1.5 * (K0p - 1.0)
    def P_vinet(V_cm3):
        y = (V_cm3 / V0_cm3) ** (1.0 / 3.0)
        return 3.0 * K0 * (1.0 - y) / (y * y) * math.exp(eta_v * (1.0 - y))

    print("  Intermolecular EQQ coupling Gamma_EQQ = (6/25) Q^2 / R_NN^5 across Phase II:")
    for lbl, P_gpa, v_mol_override in [
        ("0 GPa ambient hcp (R=3.76 A)",       0.0,  37.60),
        ("25 GPa (D2-II onset, Vinet EOS)",   25.0,  None),
        ("38 GPa (Goncharenko neutron, EOS)", 38.0,  None),
        ("60 GPa (Goncharenko XRD, EOS)",     60.0,  None),
        ("125 GPa (Feng D2-II 4-peak, EOS)", 125.0,  None),
        ("130 GPa (Ji 2019 V/H=2.1541 A^3)", 130.0,  2.1541 * 2.0),
    ]:
        if v_mol_override is None:
            V_cm3 = brentq(lambda v: P_vinet(v) - P_gpa, 1.0, 25.4)
            V_mol = V_cm3 * CM3_MOL_TO_A3_MOL
        else:
            V_mol = v_mol_override
        R_A = (V_mol * math.sqrt(2.0)) ** (1.0 / 3.0)
        R_bohr = R_A / BOHR_TO_A
        Gamma_cm = (6.0 / 25.0) * (Q_H2_AU ** 2 / R_bohr ** 5) * HA_TO_CM
        print(f"    {lbl:36s}: R_NN={R_A:.4f} A, Gamma_EQQ={Gamma_cm:5.2f} cm^-1, 10*Gamma={10*Gamma_cm:5.1f} cm^-1")
        if P_gpa == 130.0:
            assert abs(Gamma_cm - 25.12) < 0.1
        if P_gpa == 38.0:
            assert 11.0 < Gamma_cm < 12.0
    print("  [PASS] Suite 4 verified: single-site regime cannot be assumed for normal D2-II (99.23% non-isolated; Gamma_EQQ ~ 9-25 cm^-1).")


# ==============================================================================
# SUITE 5: PHASE III (P6_122-36) PLAUSIBILITY & PARAMETER-SENSITIVITY MODEL
# ==============================================================================

def suite_5_phase_iii_xrd():
    print("\n" + "=" * 78)
    print("SUITE 5: PHASE III P6_122-36 (174 GPa) PLAUSIBILITY & SENSITIVITY MODEL")
    print("=" * 78)

    # Exact P6_122 (IT No. 178) group closure and Wyckoff check
    g6 = (np.array([[1, -1, 0], [1, 0, 0], [0, 0, 1]], dtype=float), np.array([0.0, 0.0, 1.0 / 6.0]))
    g2 = (np.array([[1, -1, 0], [0, -1, 0], [0, 0, -1]], dtype=float), np.array([0.0, 0.0, 0.0]))
    ops_178 = [(np.eye(3), np.zeros(3))]
    for _ in range(5):
        R, t = ops_178[-1]
        ops_178.append((g6[0] @ R, (g6[0] @ t + g6[1]) % 1.0))
    for k in range(6):
        R, t = ops_178[k]
        ops_178.append((R @ g2[0], (R @ g2[1] + t) % 1.0))
    assert len(ops_178) == 12

    def orb_178(pt):
        out = []
        for R, t in ops_178:
            q = (R @ np.array(pt) + t) % 1.0
            if not any(np.linalg.norm(((q - p + 0.5) % 1.0) - 0.5) < 1e-5 for p in out):
                out.append(q)
        return np.array(out)

    o6a_1 = orb_178([1.0 / 3.0 - 0.119, 0.0, 0.0])
    o6a_2 = orb_178([1.0 / 3.0 + 0.119, 0.0, 0.0])
    o12c_1 = orb_178([2.0 / 3.0, 2.0 / 3.0 - 0.119, 0.0])
    o12c_2 = orb_178([2.0 / 3.0, 2.0 / 3.0 + 0.119, 0.0])
    assert (len(o6a_1), len(o6a_2), len(o12c_1), len(o12c_2)) == (6, 6, 12, 12)
    print("  P6_122-36 (IT No. 178) Wyckoff orbits verified: 6a(6) + 6a(6) + 12c(12) + 12c(12) = 36 atoms (4 shieldings -> 2:3:1 NMR triplet)")

    # Independent harmonic phonon-DOS ZP & libration estimates from arXiv:1609.07486 Fig. 3(b)
    h2_2mH_meV_A2 = (HBAR_JS ** 2 / (2.0 * M_H_KG)) / (EV_J * 1e-3) * 1e20
    h2_2M_H2 = 0.5 * h2_2mH_meV_A2
    R_III_A = 0.719
    B_rot_III_meV = 2.0 * h2_2mH_meV_A2 / (R_III_A ** 2)
    u1d_80 = math.sqrt(h2_2M_H2 / 80.0)
    u1d_100 = math.sqrt(h2_2M_H2 / 100.0)
    u1d_120 = math.sqrt(h2_2M_H2 / 120.0)
    sig_140 = math.degrees(math.sqrt(B_rot_III_meV / 140.0))
    sig_170 = math.degrees(math.sqrt(B_rot_III_meV / 170.0))
    sig_200 = math.degrees(math.sqrt(B_rot_III_meV / 200.0))
    print(f"  Harmonic phonon-DOS anchors (arXiv:1609.07486 Fig. 3b; B={B_rot_III_meV:.3f} meV at R=0.719 A):")
    print(f"    COM band 80-120 meV   -> u_1D = {u1d_120:.4f}-{u1d_80:.4f} A (100 meV: {u1d_100:.4f} A)")
    print(f"    Libron band 140-200 meV -> sigma_lib = {sig_200:.2f}-{sig_140:.2f} deg (170 meV: {sig_170:.2f} deg)")
    assert 0.09 < u1d_100 < 0.11 and 11.0 < sig_170 < 14.0

    # Akahama et al. (PRB 82, 060101, 2010) 174 GPa lattice metrics (lam = 0.4122 A)
    a_sc, c_sc = 3.0564, 8.3172
    M_A = np.array([[a_sc, 0, 0], [-0.5 * a_sc, a_sc * math.sqrt(3) / 2.0, 0], [0, 0, c_sc]])
    B_rec_A = 2.0 * np.pi * np.linalg.inv(M_A).T
    H, K, L = np.meshgrid(np.arange(-3, 4), np.arange(-3, 4), np.arange(-8, 9), indexing="ij")
    hkl = np.stack([H.ravel(), K.ravel(), L.ravel()], axis=-1)
    G_A = hkl @ B_rec_A
    Q_A = np.linalg.norm(G_A, axis=1)
    mask = (Q_A > 3.5) & (Q_A < 5.0)
    hkl, G_A, Q_A = hkl[mask], G_A[mask], Q_A[mask]
    d_A = 2.0 * np.pi / Q_A
    lam = 0.4122
    sin_th = lam / (2.0 * d_A)
    twoth = 2.0 * np.degrees(np.arcsin(sin_th))
    G_au = G_A * BOHR_TO_A
    lp = (1.0 + np.cos(np.radians(twoth)) ** 2) / (sin_th ** 2 * np.cos(np.radians(twoth / 2.0)))

    iso_scale = M_D_OVER_M_H ** (-0.25)
    print(f"  H2 -> D2 harmonic zero-point amplitude scaling (m_H/m_D)^(1/4) = {iso_scale:.4f}")

    xs, ws = np.polynomial.hermite.hermgauss(5)
    ws /= math.sqrt(math.pi)

    def eval_p6122(dr_frac, model, zeta, uxy, uz, lib_deg, mos, dim2=False):
        r_c = 1.0 / 3.0 - dr_frac
        base = [
            (np.array([r_c, 0.0, 0.0]) % 1.0, math.radians(90.0)),
            (np.array([0.0, r_c, 0.0]) % 1.0, math.radians(210.0)),
            (np.array([-r_c, -r_c, 0.0]) % 1.0, math.radians(330.0)),
        ]
        mols = []
        for k in range(6):
            Rf, tf = ops_178[k]
            for cm, phi in base:
                cm_k = (Rf @ cm + tf) % 1.0
                phi_k = phi + k * math.pi / 3.0
                mols.append((cm_k, (0.719 / BOHR_TO_A) * np.array([math.cos(phi_k), math.sin(phi_k), 0.0])))
        F = np.zeros(len(hkl), dtype=np.complex128)
        for cm, dvec in mols:
            ph = np.exp(2j * np.pi * (hkl @ cm))
            if lib_deg > 0.0:
                R = np.linalg.norm(dvec); e1 = dvec / R; e3 = np.array([0.0, 0.0, 1.0]); e2 = np.cross(e3, e1)
                if dim2:
                    favg = np.zeros(len(hkl), dtype=np.float64)
                    for xi, wi in zip(xs, ws):
                        th_in = math.sqrt(2.0) * math.radians(lib_deg) * xi
                        for xo, wo in zip(xs, ws):
                            th_out = math.sqrt(2.0) * math.radians(lib_deg) * xo
                            u = math.cos(th_out) * (math.cos(th_in) * e1 + math.sin(th_in) * e2) + math.sin(th_out) * e3
                            favg += wi * wo * F_mol_sigma_g(G_au, R * u, zeta, 24)
                else:
                    favg = sum(
                        w * F_mol_sigma_g(G_au, R * (math.cos(math.sqrt(2) * math.radians(lib_deg) * x) * e1 + math.sin(math.sqrt(2) * math.radians(lib_deg) * x) * e3), zeta, 24)
                        for x, w in zip(xs, ws)
                    )
            else:
                favg = F_mol_sigma_g(G_au, dvec, zeta, 24) if model == "cov" else F_mol_iam(G_au, dvec, zeta)
            F += ph * favg
        F /= len(mols)
        dw = np.exp(-((G_A[:, 0] ** 2 + G_A[:, 1] ** 2) * uxy ** 2 + G_A[:, 2] ** 2 * uz ** 2))
        I = (np.abs(F) ** 2) * dw * lp
        if mos is not None:
            alpha = np.arccos(np.clip(np.abs(G_A[:, 2]) / Q_A, 0.0, 1.0))
            chi = 0.5 * math.pi - np.radians(twoth / 2.0)
            psi = np.linspace(0.0, 2.0 * math.pi, 64, endpoint=False)
            cb = np.cos(alpha)[:, None] * np.cos(chi)[:, None] + np.sin(alpha)[:, None] * np.sin(chi)[:, None] * np.cos(psi)[None, :]
            I *= np.mean(np.exp(-0.5 * (np.arccos(np.clip(np.abs(cb), 0.0, 1.0)) / math.radians(mos)) ** 2), axis=1)
        I100 = float(np.sum(I[(twoth > 15.2) & (twoth < 15.8)]))
        I002 = float(np.sum(I[(twoth > 16.8) & (twoth < 17.4)]))
        I101 = float(np.sum(I[(twoth > 17.4) & (twoth < 18.0)]))
        return I100 / I101, I002 / I101, I100 / I002

    # Factorized ablation across dr_frac in {-0.04, 0.00, +0.03, +0.05}
    print("\n  Factorized plausibility & sensitivity table (I100/I101 : I002/I101 : 1.000 | I100/I002):")
    for dr_frac in (-0.04, 0.0, 0.03, 0.05):
        print(f"  --- dr_COM = {dr_frac * a_sc:+.3f} A (r_c = {1.0/3.0 - dr_frac:.3f}) ---")
        row_res = {}
        for lbl, args in [
            ("IAM(1.0) powder",                          ("iam", 1.0,   0.0,   0.0,   0.0,  None, False)),
            ("IAM(1.0) + Tex30 (texture alone)",         ("iam", 1.0,   0.0,   0.0,   0.0,  30.0, False)),
            ("IAM(1.197) powder (same-zeta ref)",        ("iam", 1.197, 0.0,   0.0,   0.0,  None, False)),
            ("Cov_stat(1.197) powder",                   ("cov", 1.197, 0.0,   0.0,   0.0,  None, False)),
            ("Cov + DOS-ZP(0.10,0.10) + 2DLib(13) pw",   ("cov", 1.197, 0.10,  0.10,  13.0, None, True)),
            ("Cov + DOS-ZP(0.10,0.10) + 2DLib(13) +T30", ("cov", 1.197, 0.10,  0.10,  13.0, 30.0, True)),
            ("Cov + DOS-ZP(0.10,0.10) + 2DLib(13) +T20", ("cov", 1.197, 0.10,  0.10,  13.0, 20.0, True)),
            ("Cov + AnisoZP(0.10,0.14)+1DLib(18) H2 pw", ("cov", 1.197, 0.10,  0.14,  18.0, None, False)),
            ("Cov + AnisoZP(D2-scaled) pw",              ("cov", 1.197, 0.10*iso_scale, 0.14*iso_scale, 18.0*iso_scale, None, False)),
            ("Cov + AnisoZP(0.10,0.14)+1DLib(18) +T30",  ("cov", 1.197, 0.10,  0.14,  18.0, 30.0, False)),
        ]:
            r100, r002, r100_002 = eval_p6122(dr_frac, *args)
            row_res[lbl] = (r100, r002, r100_002)
            print(f"    {lbl:42s} | {r100:.3f} : {r002:.3f} : 1.000 | 100/002 = {r100_002:7.3f}")
        # Check key qualitative & quantitative invariants
        assert row_res["Cov_stat(1.197) powder"][2] > row_res["IAM(1.197) powder (same-zeta ref)"][2]
        assert row_res["Cov + AnisoZP(0.10,0.14)+1DLib(18) H2 pw"][2] > row_res["Cov + AnisoZP(D2-scaled) pw"][2]
        assert row_res["IAM(1.0) + Tex30 (texture alone)"][1] < 0.09  # texture alone suppresses (002)!
        if dr_frac >= 0.0:
            assert row_res["Cov + AnisoZP(0.10,0.14)+1DLib(18) H2 pw"][2] > 1.7 * row_res["IAM(1.0) powder"][2]
            assert 0.60 < row_res["Cov + AnisoZP(0.10,0.14)+1DLib(18) +T30"][0] < 0.83
            assert row_res["Cov + AnisoZP(0.10,0.14)+1DLib(18) +T30"][1] < 0.05

    # Additional sensitivity checks at dr_COM = +0.092 A (isotropic / tight anisotropic / Tex40)
    print("\n  Additional ZP/mosaic sensitivity checks at dr_COM = +0.092 A (2D 18-deg libration):")
    for slbl, uxy_s, uz_s, mos_s in [
        ("Iso ZP (u_rms=0.14 A, u1D=0.081 A) pw",     0.081, 0.081, None),
        ("Aniso ZP (u_rms=0.14 A: 0.070/0.100 A) pw", 0.070, 0.100, None),
        ("Soft ZP (0.100/0.140 A) + 2DLib(18) pw",    0.100, 0.140, None),
        ("Iso ZP (0.14 A) + Tex30",                   0.081, 0.081, 30.0),
        ("Aniso ZP (0.14 A) + Tex30",                 0.070, 0.100, 30.0),
        ("Aniso ZP (0.14 A) + Tex40",                 0.070, 0.100, 40.0),
    ]:
        r100, r002, r100_002 = eval_p6122(0.03, "cov", 1.197, uxy_s, uz_s, 18.0, mos_s, dim2=True)
        print(f"    {slbl:42s} | {r100:.3f} : {r002:.3f} : 1.000 | 100/002 = {r100_002:7.3f}")
        assert r100_002 > 0.85
    print("  [PASS] Suite 5 verified: factorized plausibility & parameter-sensitivity model completed.")


# ==============================================================================
# SUITE 6: PHASE IV (NATURE 2025 P-62c-24) SUBGROUP CHAIN, 72x72 FACTOR GROUP,
#          AND EXACT ORTHOGONAL SUPERLATTICE INVERSION THEOREM
# ==============================================================================

def suite_6_phase_iv_p62c():
    print("\n" + "=" * 78)
    print("SUITE 6: PHASE IV P-62c-24 SUBGROUP THEOREM, 72x72 VIBRONS & SUPERLATTICE INVERSION")
    print("=" * 78)

    ops_P62c = [
        ("E",    np.array([[ 1.,  0.,  0.], [ 0.,  1.,  0.], [ 0.,  0.,  1.]]), np.array([0., 0., 0.0]), "E"),
        ("C3+",  np.array([[ 0., -1.,  0.], [ 1., -1.,  0.], [ 0.,  0.,  1.]]), np.array([0., 0., 0.0]), "2C3"),
        ("C3-",  np.array([[-1.,  1.,  0.], [-1.,  0.,  0.], [ 0.,  0.,  1.]]), np.array([0., 0., 0.0]), "2C3"),
        ("sh",   np.array([[ 1.,  0.,  0.], [ 0.,  1.,  0.], [ 0.,  0., -1.]]), np.array([0., 0., 0.5]), "sh"),
        ("S3-",  np.array([[ 0., -1.,  0.], [ 1., -1.,  0.], [ 0.,  0., -1.]]), np.array([0., 0., 0.5]), "2S3"),
        ("S3+",  np.array([[-1.,  1.,  0.], [-1.,  0.,  0.], [ 0.,  0., -1.]]), np.array([0., 0., 0.5]), "2S3"),
        ("C2_1", np.array([[ 0.,  1.,  0.], [ 1.,  0.,  0.], [ 0.,  0., -1.]]), np.array([0., 0., 0.0]), "3C2"),
        ("C2_2", np.array([[ 1., -1.,  0.], [ 0., -1.,  0.], [ 0.,  0., -1.]]), np.array([0., 0., 0.0]), "3C2"),
        ("C2_3", np.array([[-1.,  0.,  0.], [-1.,  1.,  0.], [ 0.,  0., -1.]]), np.array([0., 0., 0.0]), "3C2"),
        ("sv_1", np.array([[ 0.,  1.,  0.], [ 1.,  0.,  0.], [ 0.,  0.,  1.]]), np.array([0., 0., 0.5]), "3sv"),
        ("sv_2", np.array([[ 1., -1.,  0.], [ 0., -1.,  0.], [ 0.,  0.,  1.]]), np.array([0., 0., 0.5]), "3sv"),
        ("sv_3", np.array([[-1.,  0.,  0.], [-1.,  1.,  0.], [ 0.,  0.,  1.]]), np.array([0., 0., 0.5]), "3sv"),
    ]
    for _, R1, t1, _ in ops_P62c:
        assert not np.allclose(R1, -np.eye(3)), "P-62c must be non-centrosymmetric!"
        for _, R2, t2, _ in ops_P62c:
            R12 = R1 @ R2; t12 = (R1 @ t2 + t1) % 1.0
            assert any(np.allclose(R12, R3) and np.allclose(((t12 - t3 + 0.5) % 1.0) - 0.5, 0.0) for _, R3, t3, _ in ops_P62c)

    P_oh = np.array([[1., 1., 0.], [0., 2., 0.], [0., 0., 1.]])
    P_oh_inv = np.linalg.inv(P_oh)
    sub_ama2 = [o for o in ops_P62c if o[0] in ("E", "C2_2", "sh", "sv_2")]
    assert len(sub_ama2) == 4
    diag_t_pairs = []
    for n, R, t, _ in sub_ama2:
        Ro = np.round(P_oh_inv @ R @ P_oh, 6)
        to = np.round((P_oh_inv @ t) % 1.0, 6)
        assert np.allclose(Ro, np.diag(np.diag(Ro)))
        diag_t_pairs.append((n, tuple(int(x) for x in np.diag(Ro)), tuple(float(x) for x in to)))
    assert ("C2_2", (1, -1, -1), (0.0, 0.0, 0.0)) in diag_t_pairs
    assert ("sv_2", (1, -1,  1), (0.0, 0.0, 0.5)) in diag_t_pairs
    assert ("sh",   (1,  1, -1), (0.0, 0.0, 0.5)) in diag_t_pairs
    print("  Verified exact subgroup chain: P63/mmc -([sqrt3 x sqrt3 x 2])-> P-62c-24 -(t3)-> Ama2-24(C2cm) -(t2)-> Cc-24 -(k2)-> Pc-48")
    print("  Verified non-centrosymmetry (i not in P-62c): Ibam-8 and Pbcn-48 are rigorously NOT subgroups of P-62c-24.")

    def orb(pt):
        out = []
        for _, R, t, _ in ops_P62c:
            q = (R @ np.array(pt) + t) % 1.0
            if not any(np.linalg.norm(((q - p + 0.5) % 1.0) - 0.5) < 1e-6 for p in out):
                out.append(q)
        return np.array(out)

    def c2h(x, y):
        fy = y / (math.sqrt(3) / 2.0)
        return x + 0.5 * fy, fy

    a_hcp = 1.720; c_hcp = 1.565 * a_hcp
    a_sc = math.sqrt(3) * a_hcp; c_sc = 2.0 * c_hcp
    M_IV = np.array([[a_sc, 0, 0], [-0.5 * a_sc, a_sc * math.sqrt(3) / 2.0, 0], [0, 0, c_sc]])
    B_IV = 2.0 * np.pi * np.linalg.inv(M_IV).T
    A_mat = M_IV.T; A_inv = np.linalg.inv(A_mat)

    al = math.radians(7.0); Rr = 0.315
    p1 = (*c2h(Rr * math.cos(al), Rr * math.sin(al)), 0.25)
    p2 = (*c2h(Rr * math.cos(math.pi / 3.0 - al), Rr * math.sin(math.pi / 3.0 - al)), 0.25)
    atoms_24 = np.vstack([orb(p1), orb(p2), orb([0, 0, 0.068]), orb([1 / 3, 2 / 3, 0.068]), orb([1 / 3, 2 / 3, 1 - 0.068])])
    assert len(atoms_24) == 24
    _, pairs_24 = pair_molecules(atoms_24, M_IV)
    B_vG, B_vB = [], []
    for i, j in pairs_24:
        df = atoms_24[j] - atoms_24[i]; df -= np.round(df)
        e1 = (df @ M_IV) / np.linalg.norm(df @ M_IV)
        v = np.zeros(72); v[3 * i:3 * i + 3] = -e1 / math.sqrt(2); v[3 * j:3 * j + 3] = +e1 / math.sqrt(2)
        (B_vG if i < 12 else B_vB).append(v)
    B_vG, B_vB = np.array(B_vG).T, np.array(B_vB).T

    classes = ["E", "2C3", "3C2", "sh", "2S3", "3sv"]
    csizes = [1, 2, 3, 1, 2, 3]
    ir_D3h = {
        "A1'":  [1,  1,  1,  1,  1,  1],
        "A2'":  [1,  1, -1,  1,  1, -1],
        "E'":   [2, -1,  0,  2, -1,  0],
        "A1''": [1,  1,  1, -1, -1, -1],
        "A2''": [1,  1, -1, -1, -1,  1],
        "E''":  [2, -1,  0, -2,  1,  0],
    }
    chi_tot = {c: [] for c in classes}; chi_vG = {c: [] for c in classes}; chi_vB = {c: [] for c in classes}
    for _, Rf, tf, cls in ops_P62c:
        Rc = A_mat @ Rf @ A_inv
        D = np.zeros((72, 72))
        for i in range(24):
            p2q = (Rf @ atoms_24[i] + tf) % 1.0
            hits = [k for k in range(24) if np.linalg.norm(((p2q - atoms_24[k] + 0.5) % 1.0) - 0.5) < 1e-5]
            assert len(hits) == 1
            D[3 * hits[0]:3 * hits[0] + 3, 3 * i:3 * i + 3] = Rc
        chi_tot[cls].append(round(np.trace(D)))
        chi_vG[cls].append(round(np.trace(B_vG.T @ D @ B_vG)))
        chi_vB[cls].append(round(np.trace(B_vB.T @ D @ B_vB)))

    def decomp_D3h(cd):
        vec = [cd[c][0] for c in classes]
        return {ir: int(round(sum(sz * a * b for sz, a, b in zip(csizes, vec, cv)) / 12.0)) for ir, cv in ir_D3h.items()}

    mtot, mvG, mvB = decomp_D3h(chi_tot), decomp_D3h(chi_vG), decomp_D3h(chi_vB)
    assert mvG == {"A1'": 1, "A2'": 1, "E'": 2, "A1''": 0, "A2''": 0, "E''": 0}
    assert mvB == {"A1'": 2, "A2'": 1, "E'": 0, "A1''": 2, "A2''": 1, "E''": 0}
    print(f"  P-62c-24 exact G-vibrons: A1' + A2' + 2E'  (1 Raman A1', 2 IR+Raman E')")
    print(f"  P-62c-24 exact B-vibrons: 2A1' + A2' + 2A1'' + A2'' (ONLY 1 B-layer IR vibron A2'' in strict P-62c!)")

    B_2a = orb([0, 0, 0])
    B_4f = orb([1 / 3, 2 / 3, 0])
    assert len(B_2a) == 2 and len(B_4f) == 4
    z4f_test = 0.025
    B_4f_buck = orb([1 / 3, 2 / 3, z4f_test])
    assert len(B_4f_buck) == 4
    for hk in ((1, 0, 1), (1, 0, 3), (2, 0, 1), (1, 1, 1)):
        f_num = np.sum(np.exp(2j * np.pi * (B_4f_buck @ np.array(hk))))
        f_ana = -4.0 * math.sin(2.0 * math.pi * hk[2] * z4f_test) * math.sin(2.0 * math.pi * (hk[0] + 2 * hk[1]) / 3.0)
        assert abs(f_num - f_ana) < 1e-13, f"4f buckling formula mismatch at {hk}: {f_num} vs {f_ana}"
    print("  Verified exact 4f B-layer buckling formula: F_4f(h,k,l_odd) = -4 sin(2pi*l*z4f) sin(2pi(h+2k)/3) (error < 1e-13)")

    print("\n  Orthogonal Superlattice Inversion Table (|F(hkl)|^2 / |F(112)|^2, %; u_COM = 0.12 A, planar B-layer z4f=0 unless noted):")
    for al_deg, Rr, f2a_scale, z4f, lbl in [
        (0.0, 1.0 / 3.0, 1.00, 0.0,   "Ideal graphene (alpha=0, dR=0, z4f=0)"),
        (0.0, 1.0 / 3.0, 1.15, 0.0,   "Alpha=0, dR=0, asym B-layer (f2a=1.15*f4f)"),
        (4.0, 1.0 / 3.0, 1.00, 0.0,   "Pure trimerization (alpha=4 deg, dR=0)"),
        (7.0, 1.0 / 3.0, 1.00, 0.0,   "Pure trimerization (alpha=7 deg, dR=0)"),
        (0.0, 0.315,     1.00, 0.0,   "Pure radial contraction (alpha=0, dR=0.0183)"),
        (7.0, 0.315,     1.00, 0.0,   "Combined H6 trimer (alpha=7 deg, dR=0.0183)"),
        (0.0, 1.0 / 3.0, 1.00, 0.025, "Pure B-4f buckling (alpha=0, z4f=0.025)"),
    ]:
        al = math.radians(al_deg)
        g_at = np.vstack([
            orb((*c2h(Rr * math.cos(al), Rr * math.sin(al)), 0.25)),
            orb((*c2h(Rr * math.cos(math.pi / 3.0 - al), Rr * math.sin(math.pi / 3.0 - al)), 0.25)),
        ])
        B_4f_cur = orb([1 / 3, 2 / 3, z4f])
        vals = {}
        for hk in ((0, 0, 2), (1, 0, 0), (1, 0, 1), (1, 0, 3), (1, 1, 1), (1, 1, 2), (2, 0, 1)):
            G_A = np.array(hk) @ B_IV
            Q_A = np.linalg.norm(G_A)
            Q_au = Q_A * BOHR_TO_A
            f1s = (1.0 + Q_au ** 2 / (4.0 * 1.16 ** 2)) ** (-2)
            xB = 0.5 * Q_A * 0.725
            j0B = 1.0 if xB < 1e-8 else math.sin(xB) / xB
            FB = 2.0 * f1s * j0B * (
                f2a_scale * np.sum(np.exp(2j * np.pi * (B_2a @ np.array(hk))))
                + np.sum(np.exp(2j * np.pi * (B_4f_cur @ np.array(hk))))
            )
            FG = f1s * np.sum(np.exp(2j * np.pi * (g_at @ np.array(hk))))
            vals[hk] = (abs((FB + FG) / 24.0) ** 2) * math.exp(-Q_A ** 2 * 0.12 ** 2 / 3.0)
        ref = vals[(1, 1, 2)]
        p = {hk: 100.0 * vals[hk] / ref for hk in vals}
        print(f"    {lbl:44s} | (002)={p[(0,0,2)]:6.3f} | (100)={p[(1,0,0)]:6.3f} | (101)={p[(1,0,1)]:6.3f} | (103)={p[(1,0,3)]:6.3f} | (111)={p[(1,1,1)]:5.3f} | (201)={p[(2,0,1)]:6.3f}")
        assert p[(1, 1, 1)] < 1e-24
        if al_deg == 0.0 and z4f == 0.0:
            assert p[(1, 0, 1)] < 1e-24 and p[(1, 0, 3)] < 1e-24 and p[(2, 0, 1)] < 1e-24
        if al_deg == 0.0 and abs(Rr - 1.0 / 3.0) < 1e-9 and abs(f2a_scale - 1.0) < 1e-9 and z4f == 0.0:
            assert p[(1, 0, 0)] < 1e-24 and p[(0, 0, 2)] > 10.0
    print("  [PASS] Suite 6 verified: exact group-subgroup chain, 72x72 vibrons, and orthogonal superlattice inversion.")


def main():
    t0 = time.time()
    suite_1_covalent_form_factor()
    suite_2_phase_ii_audit()
    suite_3_factor_group_correction()
    suite_4_quantum_rotor()
    suite_5_phase_iii_xrd()
    suite_6_phase_iv_p62c()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 6 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
