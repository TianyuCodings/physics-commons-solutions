#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000446 (PC-446):
"Microscopic pairing in iron-based superconductors with only electron or only hole pockets."

Dependencies: Python 3 stdlib + numpy + scipy ONLY (zero network, zero external files).
Reproduces all quantitative claims, algebraic identities, phase boundaries, convergence
checks, orbital-fluctuation audits, and dynamical spectroscopic diagnostics in SOLUTION.md.
"""
import math
import time
import numpy as np


# =============================================================================
# SECTION 0: EMBEDDED PUBLISHED TIGHT-BINDING HAMILTONIANS & EXACT l=2 SOC
# =============================================================================
# 1. Exact 177-hopping 2D Wannier90 FeSe tight-binding table (tb_FeSe_01_06_2015.csv)
#    embedded in Mukherjee, Kreisel, Hirschfeld, Andersen, PRL 115, 026402 (2015)
#    [arXiv:1502.03354] and used in Kreisel et al., PRB 95, 174504 (2017) [arXiv:1611.02643].
#    Format: (rx, ry, orb1, orb2, t_eV) in real basis [0:xy, 1:x^2-y^2, 2:xz, 3:yz, 4:z^2].
FESE_W90_2D_ROWS = [
    (-2, -2, 2, 2, 0.0045), (-2, -2, 3, 3, 0.0045), (-1, -2, 0, 0, -0.00283), (-1, -2, 2, 2, 0.00317),
    (-1, -2, 3, 3, -0.00267), (0, -2, 0, 0, -0.00183), (0, -2, 2, 2, -0.0075), (0, -2, 3, 3, 0.0015),
    (1, -2, 0, 0, -0.00283), (1, -2, 2, 2, 0.00317), (1, -2, 3, 3, -0.00267), (2, -2, 2, 2, 0.0045),
    (2, -2, 3, 3, 0.0045), (-2, -1, 0, 0, -0.00283), (-2, -1, 2, 2, -0.00267), (-2, -1, 3, 3, 0.00317),
    (-1, -1, 0, 0, 0.01433), (-1, -1, 0, 2, -0.00933), (-1, -1, 0, 3, -0.00933), (-1, -1, 0, 4, -0.01817),
    (-1, -1, 1, 1, -0.00733), (-1, -1, 1, 2, 0.01483), (-1, -1, 1, 3, -0.01483), (-1, -1, 2, 0, 0.00933),
    (-1, -1, 2, 1, -0.01483), (-1, -1, 2, 2, 0.03867), (-1, -1, 2, 3, 0.0165), (-1, -1, 2, 4, -0.02433),
    (-1, -1, 3, 0, 0.00933), (-1, -1, 3, 1, 0.01483), (-1, -1, 3, 2, 0.0165), (-1, -1, 3, 3, 0.03867),
    (-1, -1, 3, 4, -0.02433), (-1, -1, 4, 0, -0.01817), (-1, -1, 4, 2, 0.02433), (-1, -1, 4, 3, 0.02433),
    (0, -1, 0, 0, 0.03167), (0, -1, 0, 3, -0.12708), (0, -1, 1, 1, 0.04578), (0, -1, 1, 2, -0.09479),
    (0, -1, 1, 4, 0.03756), (0, -1, 2, 1, 0.09479), (0, -1, 2, 2, -0.06407), (0, -1, 2, 4, 0.03),
    (0, -1, 3, 0, 0.12708), (0, -1, 3, 3, -0.01677), (0, -1, 4, 1, 0.03756), (0, -1, 4, 2, -0.03),
    (1, -1, 0, 0, 0.01433), (1, -1, 0, 2, 0.00933), (1, -1, 0, 3, -0.00933), (1, -1, 0, 4, 0.01817),
    (1, -1, 1, 1, -0.00733), (1, -1, 1, 2, 0.01483), (1, -1, 1, 3, 0.01483), (1, -1, 2, 0, -0.00933),
    (1, -1, 2, 1, -0.01483), (1, -1, 2, 2, 0.03867), (1, -1, 2, 3, -0.0165), (1, -1, 2, 4, -0.02433),
    (1, -1, 3, 0, 0.00933), (1, -1, 3, 1, -0.01483), (1, -1, 3, 2, -0.0165), (1, -1, 3, 3, 0.03867),
    (1, -1, 3, 4, 0.02433), (1, -1, 4, 0, 0.01817), (1, -1, 4, 2, 0.02433), (1, -1, 4, 3, -0.02433),
    (2, -1, 0, 0, -0.00283), (2, -1, 2, 2, -0.00267), (2, -1, 3, 3, 0.00317), (-2, 0, 0, 0, -0.00183),
    (-2, 0, 2, 2, 0.0015), (-2, 0, 3, 3, -0.0075), (-1, 0, 0, 0, 0.03167), (-1, 0, 0, 2, -0.12708),
    (-1, 0, 1, 1, 0.04578), (-1, 0, 1, 3, 0.09479), (-1, 0, 1, 4, -0.03756), (-1, 0, 2, 0, 0.12708),
    (-1, 0, 2, 2, -0.01677), (-1, 0, 3, 1, -0.09479), (-1, 0, 3, 3, -0.06407), (-1, 0, 3, 4, 0.03),
    (-1, 0, 4, 1, -0.03756), (-1, 0, 4, 3, -0.03), (0, 0, 0, 0, 0.00233), (0, 0, 1, 1, -0.05989),
    (0, 0, 2, 2, 0.00333), (0, 0, 3, 3, 0.00333), (0, 0, 4, 4, -0.06456), (1, 0, 0, 0, 0.03167),
    (1, 0, 0, 2, 0.12708), (1, 0, 1, 1, 0.04578), (1, 0, 1, 3, -0.09479), (1, 0, 1, 4, -0.03756),
    (1, 0, 2, 0, -0.12708), (1, 0, 2, 2, -0.01677), (1, 0, 3, 1, 0.09479), (1, 0, 3, 3, -0.06407),
    (1, 0, 3, 4, -0.03), (1, 0, 4, 1, -0.03756), (1, 0, 4, 3, 0.03), (2, 0, 0, 0, -0.00183),
    (2, 0, 2, 2, 0.0015), (2, 0, 3, 3, -0.0075), (-2, 1, 0, 0, -0.00283), (-2, 1, 2, 2, -0.00267),
    (-2, 1, 3, 3, 0.00317), (-1, 1, 0, 0, 0.01433), (-1, 1, 0, 2, -0.00933), (-1, 1, 0, 3, 0.00933),
    (-1, 1, 0, 4, 0.01817), (-1, 1, 1, 1, -0.00733), (-1, 1, 1, 2, -0.01483), (-1, 1, 1, 3, -0.01483),
    (-1, 1, 2, 0, 0.00933), (-1, 1, 2, 1, 0.01483), (-1, 1, 2, 2, 0.03867), (-1, 1, 2, 3, -0.0165),
    (-1, 1, 2, 4, 0.02433), (-1, 1, 3, 0, -0.00933), (-1, 1, 3, 1, 0.01483), (-1, 1, 3, 2, -0.0165),
    (-1, 1, 3, 3, 0.03867), (-1, 1, 3, 4, -0.02433), (-1, 1, 4, 0, 0.01817), (-1, 1, 4, 2, -0.02433),
    (-1, 1, 4, 3, 0.02433), (0, 1, 0, 0, 0.03167), (0, 1, 0, 3, 0.12708), (0, 1, 1, 1, 0.04578),
    (0, 1, 1, 2, 0.09479), (0, 1, 1, 4, 0.03756), (0, 1, 2, 1, -0.09479), (0, 1, 2, 2, -0.06407),
    (0, 1, 2, 4, -0.03), (0, 1, 3, 0, -0.12708), (0, 1, 3, 3, -0.01677), (0, 1, 4, 1, 0.03756),
    (0, 1, 4, 2, 0.03), (1, 1, 0, 0, 0.01433), (1, 1, 0, 2, 0.00933), (1, 1, 0, 3, 0.00933),
    (1, 1, 0, 4, -0.01817), (1, 1, 1, 1, -0.00733), (1, 1, 1, 2, -0.01483), (1, 1, 1, 3, 0.01483),
    (1, 1, 2, 0, -0.00933), (1, 1, 2, 1, 0.01483), (1, 1, 2, 2, 0.03867), (1, 1, 2, 3, 0.0165),
    (1, 1, 2, 4, 0.02433), (1, 1, 3, 0, -0.00933), (1, 1, 3, 1, -0.01483), (1, 1, 3, 2, 0.0165),
    (1, 1, 3, 3, 0.03867), (1, 1, 3, 4, 0.02433), (1, 1, 4, 0, -0.01817), (1, 1, 4, 2, -0.02433),
    (1, 1, 4, 3, -0.02433), (2, 1, 0, 0, -0.00283), (2, 1, 2, 2, -0.00267), (2, 1, 3, 3, 0.00317),
    (-2, 2, 2, 2, 0.0045), (-2, 2, 3, 3, 0.0045), (-1, 2, 0, 0, -0.00283), (-1, 2, 2, 2, 0.00317),
    (-1, 2, 3, 3, -0.00267), (0, 2, 0, 0, -0.00183), (0, 2, 2, 2, -0.0075), (0, 2, 3, 3, 0.0015),
    (1, 2, 0, 0, -0.00283), (1, 2, 2, 2, 0.00317), (1, 2, 3, 3, -0.00267), (2, 2, 2, 2, 0.0045),
    (2, 2, 3, 3, 0.0045),
]

_FESE_BY_R = {}
for _rx, _ry, _o1, _o2, _t in FESE_W90_2D_ROWS:
    _FESE_BY_R.setdefault((_rx, _ry), []).append((_o1, _o2, _t))


def H_fese_wannier_2d(kx, ky, mu=0.0):
    kx, ky = np.broadcast_arrays(np.asarray(kx, float), np.asarray(ky, float))
    H = np.zeros(kx.shape + (5, 5), dtype=np.complex128)
    for (rx, ry), items in _FESE_BY_R.items():
        phase = np.exp(1j * (kx * rx + ky * ry))
        for o1, o2, t in items:
            H[..., o1, o2] += t * phase
    for i in range(5):
        H[..., i, i] -= mu
    return H


def H_graser_ba122(kx, ky, kz=0.0, mu=0.0):
    """Exact 5-orbital 3D DFT BaFe2As2/KFe2As2 model: Graser et al., PRB 81, 214503 (2010) [1003.0133].
    Basis: [0:xz, 1:yz, 2:x^2-y^2, 3:xy, 4:z^2]."""
    kx, ky, kz = np.broadcast_arrays(np.asarray(kx, float), np.asarray(ky, float), np.asarray(kz, float))
    H = np.zeros(kx.shape + (5, 5), dtype=np.complex128)
    e1, e2, e3, e4, e5 = 0.0987, 0.0987, -0.3595, 0.2078, -0.7516
    cx, cy, cz = np.cos(kx), np.cos(ky), np.cos(kz)
    sx, sy, sz = np.sin(kx), np.sin(ky), np.sin(kz)
    c2x, c2y = np.cos(2 * kx), np.cos(2 * ky)
    s2x, s2y = np.sin(2 * kx), np.sin(2 * ky)

    tx11, ty11, txx11, txy11, txxy11, txyy11, txxyy11, txz11, txxz11 = (
        -0.0604, -0.3005, 0.0253, 0.2388, -0.0414, -0.0237, 0.0158, -0.0101, 0.0126
    )
    xi11 = (2 * tx11 * cx + 2 * ty11 * cy + 4 * txy11 * cx * cy + 2 * txx11 * (c2x - c2y)
            + 4 * txxy11 * c2x * cy + 4 * txyy11 * c2y * cx + 4 * txxyy11 * c2x * c2y
            + 4 * txz11 * (cx + cy) * cz + 4 * txxz11 * (c2x - c2y) * cz)
    xi22 = (2 * ty11 * cx + 2 * tx11 * cy + 4 * txy11 * cx * cy - 2 * txx11 * (c2x - c2y)
            + 4 * txyy11 * c2x * cy + 4 * txxy11 * c2y * cx + 4 * txxyy11 * c2x * c2y
            + 4 * txz11 * (cx + cy) * cz - 4 * txxz11 * (c2x - c2y) * cz)
    xi33 = 2 * 0.3378 * (cx + cy) + 4 * (-0.0947) * cx * cy + 2 * 0.0011 * (c2x + c2y)
    xi44 = (2 * 0.1965 * (cx + cy) + 4 * 0.1259 * cx * cy + 2 * (-0.0528) * (c2x + c2y)
            + 4 * (-0.032) * (c2x * cy + c2y * cx) + 4 * 0.0045 * c2x * c2y
            + 2 * 0.1001 * cz + 4 * 0.0662 * (cx + cy) * cz + 8 * 0.0421 * cx * cy * cz)
    xi55 = (2 * (-0.0656) * (cx + cy) + 2 * 0.0001 * (c2x + c2y)
            + 4 * 0.01 * (c2x * cy + c2y * cx) + 4 * 0.0047 * c2x * c2y
            + 2 * 0.0563 * cz + 4 * (-0.0036) * (cx + cy) * cz)
    xi12 = 4 * 0.1934 * sx * sy + 4 * (-0.0325) * (s2x * sy + s2y * sx) + 4 * 0.0158 * s2x * s2y + 8 * (-0.0168) * sx * sy * cz
    xi13 = 2j * (-0.4224) * sy + 4j * 0.0589 * sy * cx - 4j * 0.0005 * (s2y * cx - c2x * sy)
    xi23 = 2j * (-0.4224) * sx + 4j * 0.0589 * sx * cy - 4j * 0.0005 * (s2x * cy - c2y * sx)
    xi14 = (2j * 0.1549 * sx + 4j * (-0.007) * cy * sx + 4j * (-0.0055) * s2x * cy
            + 4j * 0.0524 * sx * cz - 4 * 0.0566 * sx * sz
            + 8j * 0.0349 * cy * sx * cz + 8j * 0.0018 * s2x * cy * cz - 8 * 0.0283 * s2x * cy * sz)
    xi24 = (-2j * 0.1549 * sy - 4j * (-0.007) * cx * sy - 4j * (-0.0055) * s2y * cx
            - 4j * 0.0524 * sy * cz - 4 * 0.0566 * sy * sz
            - 8j * 0.0349 * cx * sy * cz - 8j * 0.0018 * s2y * cx * cz - 8 * 0.0283 * s2y * cx * sz)
    xi15 = 2j * (-0.0526) * sy - 4j * (-0.0862) * sy * cx - 8j * (-0.0203) * sy * cx * cz
    xi25 = -2j * (-0.0526) * sx + 4j * (-0.0862) * sx * cy + 8j * (-0.0203) * sx * cy * cz
    xi34 = 4 * (-0.0108) * (s2y * sx - s2x * sy)
    xi35 = 2 * (-0.2845) * (cx - cy) + 4 * 0.0046 * (c2x * cy - c2y * cx)
    xi45 = 4 * (-0.0475) * sx * sy + 4 * 0.0004 * s2x * s2y + 2j * (-0.019) * sz + 4j * (-0.0023) * (cx + cy) * sz

    H[..., 0, 0] = e1 + xi11 - mu
    H[..., 1, 1] = e2 + xi22 - mu
    H[..., 2, 2] = e3 + xi33 - mu
    H[..., 3, 3] = e4 + xi44 - mu
    H[..., 4, 4] = e5 + xi55 - mu
    for i, j, val in [(0, 1, xi12), (0, 2, xi13), (1, 2, xi23), (0, 3, xi14), (1, 3, xi24),
                      (0, 4, xi15), (1, 4, xi25), (2, 3, xi34), (2, 4, xi35), (3, 4, xi45)]:
        H[..., i, j] = val
        H[..., j, i] = np.conj(val)
    return H


def H_eschrig_fese_5orb(kx, ky, mu=0.0):
    """Exact 1-Fe unfolded bare DFT FeSe model: Eschrig & Koepernik, PRB 80, 104503 (2009) [0905.4844].
    Rotated to real basis [0:xy, 1:x^2-y^2, 2:xz, 3:yz, 4:z^2]."""
    kx, ky = np.broadcast_arrays(np.asarray(kx, float), np.asarray(ky, float))
    k1, k2 = kx + ky, -kx + ky
    Hpp = np.zeros(kx.shape + (5, 5), dtype=np.complex128)
    Hpm = np.zeros(kx.shape + (5, 5), dtype=np.complex128)
    ck1, ck2, sk1, sk2 = np.cos(k1), np.cos(k2), np.sin(k1), np.sin(k2)
    cx, cy, sx, sy, c2x, c2y = np.cos(kx), np.cos(ky), np.sin(kx), np.sin(ky), np.cos(2 * kx), np.cos(2 * ky)
    Hpp[..., 0, 0] = 0.014 + 2 * 0.086 * (ck1 + ck2) + 2 * (-0.028) * (np.cos(2 * k1) + np.cos(2 * k2)) - mu
    Hpp[..., 0, 2] = 2j * (-0.056j) * (sk1 - sk2)
    Hpp[..., 0, 3] = 2j * (-0.056j) * (sk1 + sk2)
    Hpp[..., 0, 4] = 2 * (-0.109) * (ck1 - ck2)
    Hpp[..., 1, 1] = -0.539 + 2 * (-0.066) * (ck1 + ck2) - mu
    Hpp[..., 1, 2] = 2j * 0.089j * (sk1 + sk2)
    Hpp[..., 1, 3] = 2j * 0.089j * (-sk1 + sk2)
    Hpp[..., 2, 2] = 0.020 + 2 * 0.232 * (ck1 + ck2) + 2 * 0.009 * c2x + 2 * (-0.045) * c2y + 4 * 0.027 * c2x * c2y - mu
    Hpp[..., 2, 3] = 2 * 0.099 * (ck1 - ck2)
    Hpp[..., 2, 4] = 2j * 0.146j * (sk1 + sk2)
    Hpp[..., 3, 3] = 0.020 + 2 * 0.232 * (ck1 + ck2) + 2 * (-0.045) * c2x + 2 * 0.009 * c2y + 4 * 0.027 * c2x * c2y - mu
    Hpp[..., 3, 4] = 2j * 0.146j * (sk1 - sk2)
    Hpp[..., 4, 4] = -0.581 - mu
    for i in range(5):
        for j in range(i + 1, 5):
            Hpp[..., j, i] = np.conj(Hpp[..., i, j])
    Hpm[..., 0, 0] = 2 * (-0.063) * (cx + cy) + 2 * 0.017 * ((ck1 + ck2) * (cx + cy) - sk1 * (sx + sy) + sk2 * (sx - sy))
    Hpm[..., 0, 2] = 2j * 0.305j * sx
    Hpm[..., 0, 3] = 2j * 0.305j * sy
    Hpm[..., 1, 1] = 2 * (-0.412) * (cx + cy)
    Hpm[..., 1, 2] = -2j * (-0.364j) * sy
    Hpm[..., 1, 3] = 2j * (-0.364j) * sx
    Hpm[..., 1, 4] = 2 * 0.338 * (cx - cy)
    Hpm[..., 2, 2] = (2 * 0.080 * cx + 2 * 0.311 * cy + 2 * 0.016 * ((ck1 + ck2) * cx - (sk1 - sk2) * sx)
                      + 2 * (-0.019) * ((ck1 + ck2) * cy - (sk1 + sk2) * sy))
    Hpm[..., 2, 4] = 2j * 0.180j * sy
    Hpm[..., 3, 3] = (2 * 0.311 * cx + 2 * 0.080 * cy + 2 * (-0.019) * ((ck1 + ck2) * cx - (sk1 - sk2) * sx)
                      + 2 * 0.016 * ((ck1 + ck2) * cy - (sk1 + sk2) * sy))
    Hpm[..., 3, 4] = 2j * 0.180j * sx
    for i in range(5):
        for j in range(i + 1, 5):
            Hpm[..., j, i] = Hpm[..., i, j]
    u = np.array([1.0, 1.0, 1j, 1j, 1.0])
    return (Hpp + Hpm) * (u[:, None] * np.conj(u)[None, :])


def get_L_matrices(basis="fese"):
    U_sph = np.zeros((5, 5), dtype=np.complex128)
    U_sph[:, 0] = np.array([1, 0, 0, 0, -1]) / (1j * np.sqrt(2))
    U_sph[:, 1] = np.array([1, 0, 0, 0, 1]) / np.sqrt(2)
    U_sph[:, 2] = np.array([0, -1, 0, 1, 0]) / np.sqrt(2)
    U_sph[:, 3] = np.array([0, 1j, 0, 1j, 0]) / np.sqrt(2)
    U_sph[:, 4] = np.array([0, 0, 1, 0, 0])
    Lz_s = np.diag([2.0, 1.0, 0.0, -1.0, -2.0])
    Lp_s, Lm_s = np.zeros((5, 5)), np.zeros((5, 5))
    for i, m in enumerate([1, 0, -1, -2]):
        val = np.sqrt(6.0 - m * (m + 1))
        Lp_s[i, i + 1] = val
        Lm_s[i + 1, i] = val
    Lx = U_sph.conj().T @ (0.5 * (Lp_s + Lm_s)) @ U_sph
    Ly = U_sph.conj().T @ (-0.5j * (Lp_s - Lm_s)) @ U_sph
    Lz = U_sph.conj().T @ Lz_s @ U_sph
    Pz = np.diag([1.0, 1.0, -1.0, -1.0, 1.0])
    if basis == "fese":
        return Lx, Ly, Lz, Pz
    perm = [2, 3, 1, 0, 4]
    return Lx[np.ix_(perm, perm)], Ly[np.ix_(perm, perm)], Lz[np.ix_(perm, perm)], Pz[np.ix_(perm, perm)]


def H10_kramers_plus(H5_fn, kx, ky, lam_soc=0.0, basis="fese"):
    Lx, Ly, Lz, _ = get_L_matrices(basis)
    A = H5_fn(kx, ky) + 0.5 * lam_soc * Lz
    B = H5_fn(kx + np.pi, ky + np.pi) - 0.5 * lam_soc * Lz
    C = 0.5 * lam_soc * (Lx - 1j * Ly)
    H = np.zeros(A.shape[:-2] + (10, 10), dtype=np.complex128)
    H[..., :5, :5] = A
    H[..., 5:, 5:] = B
    H[..., :5, 5:] = C
    H[..., 5:, :5] = C.conj().T
    return H


# =============================================================================
# CORE MULTIORBITAL RPA, FERMI SURFACE, AND SPECTROSCOPY ENGINES
# =============================================================================
def build_Us_Uc(U, J):
    Up, Jp = U - 2.0 * J, J
    Us, Uc = np.zeros((25, 25)), np.zeros((25, 25))
    for a in range(5):
        Us[a * 5 + a, a * 5 + a] = U
        Uc[a * 5 + a, a * 5 + a] = U
        for b in range(5):
            if a == b:
                continue
            Us[a * 5 + a, b * 5 + b] = J
            Us[a * 5 + b, a * 5 + b] = Up
            Us[a * 5 + b, b * 5 + a] = Jp
            Uc[a * 5 + a, b * 5 + b] = 2.0 * Up - J
            Uc[a * 5 + b, a * 5 + b] = 2.0 * J - Up
            Uc[a * 5 + b, b * 5 + a] = Jp
    return Us, Uc


def compute_chi0_full(H5_fn, Nk=36, T=0.010):
    k1 = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(k1, k1, indexing="ij")
    E, V = np.linalg.eigh(H5_fn(KX, KY))
    invN2 = 1.0 / (Nk * Nk)
    f = 1.0 / (np.exp(np.clip(E / T, -100.0, 100.0)) + 1.0)
    df = -f * (1.0 - f) / T
    P = (V[:, :, :, None, :] * np.conj(V[:, :, None, :, :])).transpose(0, 1, 4, 2, 3).reshape(Nk, Nk, 5, 25)
    Pc = np.conj(P)

    half_q, q_map = [], {}
    for ix in range(Nk):
        for iy in range(Nk):
            nix, niy = (-ix) % Nk, (-iy) % Nk
            if (nix, niy) in q_map:
                continue
            q_map[(ix, iy)] = len(half_q)
            half_q.append((ix, iy))

    chi0_half = np.zeros((len(half_q), 25, 25), dtype=np.complex128)
    for idx, (iqx, iqy) in enumerate(half_q):
        E_q = np.roll(np.roll(E, -iqx, axis=0), -iqy, axis=1)
        f_q = np.roll(np.roll(f, -iqx, axis=0), -iqy, axis=1)
        P_q = np.roll(np.roll(P, -iqx, axis=0), -iqy, axis=1)
        dE = E_q[:, :, :, None] - E[:, :, None, :]
        small = np.abs(dE) < 1e-7
        L = np.where(
            small,
            -0.5 * (np.roll(np.roll(df, -iqx, axis=0), -iqy, axis=1)[:, :, :, None] + df[:, :, None, :]),
            -(f_q[:, :, :, None] - f[:, :, None, :]) / np.where(small, 1.0, dE),
        )
        LP = np.einsum("ijmn,ijnb->ijmb", L, Pc, optimize=True)
        M = np.tensordot(P_q, LP, axes=([0, 1, 2], [0, 1, 2])) * invN2
        chi0_half[idx] = M.reshape(5, 5, 5, 5).transpose(0, 2, 1, 3).reshape(25, 25)

    chi0_full = np.zeros((Nk, Nk, 25, 25), dtype=np.complex128)
    for ix in range(Nk):
        for iy in range(Nk):
            if (ix, iy) in q_map:
                chi0_full[ix, iy] = chi0_half[q_map[(ix, iy)]]
            else:
                nix, niy = (-ix) % Nk, (-iy) % Nk
                chi0_full[ix, iy] = np.conj(chi0_half[q_map[(nix, niy)]])
    return chi0_full


def interp_3d_grid(arr, dqx, dqy, Nk):
    fx = (dqx / (2 * np.pi) * Nk) % Nk
    fy = (dqy / (2 * np.pi) * Nk) % Nk
    ix0, iy0 = np.floor(fx).astype(int) % Nk, np.floor(fy).astype(int) % Nk
    ix1, iy1 = (ix0 + 1) % Nk, (iy0 + 1) % Nk
    tx, ty = fx - np.floor(fx), fy - np.floor(fy)
    return (
        ((1 - tx) * (1 - ty))[..., None] * arr[ix0, iy0]
        + (tx * (1 - ty))[..., None] * arr[ix1, iy0]
        + ((1 - tx) * ty)[..., None] * arr[ix0, iy1]
        + (tx * ty)[..., None] * arr[ix1, iy1]
    )


def extract_1fe_fs(H_fn, Nk=160, M_bin=40):
    k1d = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    dk = 2 * np.pi / Nk
    KX, KY = np.meshgrid(k1d, k1d, indexing="ij")
    E = np.linalg.eigvalsh(H_fn(KX, KY))
    fs_k, fs_b, fs_ds = [], [], []
    for b in range(5):
        eb = E[:, :, b]
        if eb.min() >= 0 or eb.max() <= 0:
            continue
        eb_p = np.pad(eb, ((0, 1), (0, 1)), mode="wrap")
        e00, e10, e11, e01 = eb_p[:-1, :-1], eb_p[1:, :-1], eb_p[1:, 1:], eb_p[:-1, 1:]
        cross = ~(((e00 > 0) & (e10 > 0) & (e11 > 0) & (e01 > 0)) | ((e00 <= 0) & (e10 <= 0) & (e11 <= 0) & (e01 <= 0)))
        for i, j in zip(*np.where(cross)):
            vals = [e00[i, j], e10[i, j], e11[i, j], e01[i, j]]
            coords = [(k1d[i], k1d[j]), (k1d[i] + dk, k1d[j]), (k1d[i] + dk, k1d[j] + dk), (k1d[i], k1d[j] + dk)]
            pts = []
            for m in range(4):
                v1, v2 = vals[m], vals[(m + 1) % 4]
                if (v1 <= 0 < v2) or (v2 <= 0 < v1):
                    t = -v1 / (v2 - v1)
                    pts.append((coords[m][0] + t * (coords[(m + 1) % 4][0] - coords[m][0]),
                                coords[m][1] + t * (coords[(m + 1) % 4][1] - coords[m][1])))
            if len(pts) >= 2:
                ds = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
                if ds > 1e-10:
                    fs_k.append((0.5 * (pts[0][0] + pts[1][0]), 0.5 * (pts[0][1] + pts[1][1])))
                    fs_b.append(b)
                    fs_ds.append(ds)
    fs_k = ((np.array(fs_k) + np.pi) % (2 * np.pi)) - np.pi
    fs_b, fs_ds = np.array(fs_b, int), np.array(fs_ds)
    eps = 1e-5
    H0 = H_fn(fs_k[:, 0], fs_k[:, 1])
    _, V0 = np.linalg.eigh(H0)
    Hx = (H_fn(fs_k[:, 0] + eps, fs_k[:, 1]) - H_fn(fs_k[:, 0] - eps, fs_k[:, 1])) / (2 * eps)
    Hy = (H_fn(fs_k[:, 0], fs_k[:, 1] + eps) - H_fn(fs_k[:, 0], fs_k[:, 1] - eps)) / (2 * eps)
    vecs = np.array([V0[idx, :, fs_b[idx]] for idx in range(len(fs_b))])
    vf = np.hypot(np.real(np.einsum("ni,nij,nj->n", np.conj(vecs), Hx, vecs)),
                  np.real(np.einsum("ni,nij,nj->n", np.conj(vecs), Hy, vecs)))
    w_raw = fs_ds / ((2 * np.pi) ** 2 * np.maximum(vf, 1e-4))
    dk_b = 2 * np.pi / M_bin
    keep_k, keep_b, keep_w, keep_v = [], [], [], []
    for b in np.unique(fs_b):
        idx = np.where(fs_b == b)[0]
        ix = np.floor((fs_k[idx, 0] + np.pi) / dk_b).astype(int) % M_bin
        iy = np.floor((fs_k[idx, 1] + np.pi) / dk_b).astype(int) % M_bin
        cells = {}
        for pos, (a, c) in zip(idx, zip(ix, iy)):
            cells.setdefault((a, c), []).append(pos)
        for pts_i in cells.values():
            pts_k = fs_k[pts_i]
            cx_m = math.atan2(np.mean(np.sin(pts_k[:, 0])), np.mean(np.cos(pts_k[:, 0])))
            cy_m = math.atan2(np.mean(np.sin(pts_k[:, 1])), np.mean(np.cos(pts_k[:, 1])))
            d2 = (((pts_k[:, 0] - cx_m + np.pi) % (2 * np.pi)) - np.pi) ** 2 + (((pts_k[:, 1] - cy_m + np.pi) % (2 * np.pi)) - np.pi) ** 2
            best = pts_i[int(np.argmin(d2))]
            keep_k.append(fs_k[best]); keep_b.append(b); keep_w.append(float(np.sum(w_raw[pts_i]))); keep_v.append(vecs[best])
    fk, fb, fw, fv = np.array(keep_k), np.array(keep_b, int), np.array(keep_w), np.array(keep_v)
    return fk, fb, fw, fv, np.conj(fv)


def extract_fese_2fe_fs(H5_fn, lam_soc=0.0, Nk=140, target_pts=56):
    L = np.pi * 0.55
    d1 = np.linspace(-L, L, Nk)
    DKX, DKY = np.meshgrid(d1, d1, indexing="ij")
    KX, KY = np.pi + DKX, DKY
    E = np.linalg.eigvalsh(H10_kramers_plus(H5_fn, KX, KY, lam_soc=lam_soc, basis="fese"))
    kG = np.linspace(-0.8, 0.8, 33)
    GX, GY = np.meshgrid(kG, kG, indexing="ij")
    EG = np.linalg.eigvalsh(H10_kramers_plus(H5_fn, GX, GY, lam_soc=lam_soc, basis="fese"))
    gamma_cross = [b for b in range(10) if np.min(EG[:, :, b]) < 0 < np.max(EG[:, :, b])]

    raw_k, raw_b, raw_ds = [], [], []
    for b in range(10):
        Eb = E[:, :, b]
        if np.min(Eb) >= 0 or np.max(Eb) <= 0:
            continue
        e00, e10, e11, e01 = Eb[:-1, :-1], Eb[1:, :-1], Eb[1:, 1:], Eb[:-1, 1:]
        cross = ~(((e00 > 0) & (e10 > 0) & (e11 > 0) & (e01 > 0)) | ((e00 <= 0) & (e10 <= 0) & (e11 <= 0) & (e01 <= 0)))
        for ix, iy in zip(*np.where(cross)):
            vals = [e00[ix, iy], e10[ix, iy], e11[ix, iy], e01[ix, iy]]
            coords = [(KX[ix, iy], KY[ix, iy]), (KX[ix + 1, iy], KY[ix + 1, iy]),
                      (KX[ix + 1, iy + 1], KY[ix + 1, iy + 1]), (KX[ix, iy + 1], KY[ix, iy + 1])]
            pts = []
            for m in range(4):
                v1, v2 = vals[m], vals[(m + 1) % 4]
                if (v1 <= 0 < v2) or (v2 <= 0 < v1):
                    t = -v1 / (v2 - v1)
                    pts.append((coords[m][0] + t * (coords[(m + 1) % 4][0] - coords[m][0]),
                                coords[m][1] + t * (coords[(m + 1) % 4][1] - coords[m][1])))
            if len(pts) >= 2:
                xm, ym = 0.5 * (pts[0][0] + pts[1][0]), 0.5 * (pts[0][1] + pts[1][1])
                if max(abs(xm - np.pi), abs(ym)) < L * 0.92:
                    ds = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
                    if ds > 1e-10:
                        raw_k.append([xm, ym]); raw_b.append(b); raw_ds.append(ds)
    raw_k, raw_b, raw_ds = np.array(raw_k), np.array(raw_b), np.array(raw_ds)
    eps = 1e-5
    E0, V0 = np.linalg.eigh(H10_kramers_plus(H5_fn, raw_k[:, 0], raw_k[:, 1], lam_soc=lam_soc, basis="fese"))
    Ex = np.linalg.eigvalsh(H10_kramers_plus(H5_fn, raw_k[:, 0] + eps, raw_k[:, 1], lam_soc=lam_soc, basis="fese"))
    Ey = np.linalg.eigvalsh(H10_kramers_plus(H5_fn, raw_k[:, 0], raw_k[:, 1] + eps, lam_soc=lam_soc, basis="fese"))
    idx = np.arange(len(raw_k))
    vf = np.hypot((Ex[idx, raw_b] - E0[idx, raw_b]) / eps, (Ey[idx, raw_b] - E0[idx, raw_b]) / eps)
    u10 = V0[idx, :, raw_b]

    fk_l, fb_l, fw_l, u_l, phi_l = [], [], [], [], []
    bands_u = sorted(np.unique(raw_b))
    for b in bands_u:
        mask = raw_b == b
        k_b, ds_b, vf_b, u_b = raw_k[mask], raw_ds[mask], vf[mask], u10[mask]
        phi = np.arctan2(k_b[:, 1], k_b[:, 0] - np.pi)
        edges = np.linspace(-np.pi, np.pi, target_pts + 1)
        for m in range(target_pts):
            in_bin = (phi >= edges[m]) & (phi < edges[m + 1])
            if not np.any(in_bin):
                continue
            w_bin = np.sum(ds_b[in_bin] / np.maximum(vf_b[in_bin], 1e-6)) / (2 * np.pi) ** 2
            c_phi = 0.5 * (edges[m] + edges[m + 1])
            j = np.where(in_bin)[0][np.argmin(np.abs(phi[in_bin] - c_phi))]
            fk_l.append(k_b[j]); fb_l.append(b); fw_l.append(w_bin); u_l.append(u_b[j]); phi_l.append(phi[j])
    return np.array(fk_l), np.array(fb_l), np.array(fw_l), np.array(u_l), np.array(phi_l), bands_u, gamma_cross


def compute_rpa_vertices(chi0_full, sqZ, U=None, alpha_target=0.90, J_over_U=0.10, Uc_delta=None):
    Nk = chi0_full.shape[0]
    sqZ2 = np.outer(sqZ, sqZ).reshape(25)
    chi0_Z = chi0_full * np.outer(sqZ2, sqZ2)[None, None, :, :]
    # Fast matrix solve exploiting exact C2x/C2y quadrant symmetry for Stoner eigenvalues
    qmax = Nk // 2 + 1
    if U is None:
        Us1, _ = build_Us_Uc(1.0, J_over_U)
        max_eS1 = float(np.max(np.linalg.eigvals(Us1 @ chi0_Z[:qmax, :qmax]).real))
        U = alpha_target / max_eS1
        aS = alpha_target
    else:
        aS = None
    Us, Uc = build_Us_Uc(U, J_over_U * U)
    Uc_eff = Uc if Uc_delta is None else (Uc + Uc_delta)
    Us_c0 = Us @ chi0_Z
    Uc_c0 = Uc_eff @ chi0_Z
    if aS is None:
        aS = float(np.max(np.linalg.eigvals(Us_c0[:qmax, :qmax]).real))
    aC = float(np.max(np.linalg.eigvals(-Uc_c0[:qmax, :qmax]).real))
    if aS >= 0.998 or aC >= 0.998:
        return {"unstable": True, "U": U, "alpha_S": aS, "alpha_C": aC}
    I25 = np.eye(25)[None, None, :, :]
    chi_s = np.swapaxes(np.linalg.solve(I25 - np.swapaxes(Us_c0, -1, -2), np.swapaxes(chi0_Z, -1, -2)), -1, -2)
    chi_c = np.swapaxes(np.linalg.solve(I25 + np.swapaxes(Uc_c0, -1, -2), np.swapaxes(chi0_Z, -1, -2)), -1, -2)
    diag_idx = [a * 5 + a for a in range(5)]
    chi_phys = 0.5 * np.sum(chi_s[:, :, diag_idx, :][:, :, :, diag_idx], axis=(2, 3)).real
    qx_i, qy_i = np.unravel_index(np.argmax(chi_phys), (Nk, Nk))
    q_peak = (round(float(min(qx_i, Nk - qx_i)) * 2.0 / Nk, 2), round(float(min(qy_i, Nk - qy_i)) * 2.0 / Nk, 2))
    Us_cs_Us = (Us @ chi_s) @ Us
    Uc_cc_Uc = (Uc_eff @ chi_c) @ Uc_eff
    Gam_s = 1.5 * Us_cs_Us - 0.5 * Uc_cc_Uc + 0.5 * (Us + Uc_eff)[None, None, :, :]
    Gam_t = -0.5 * Us_cs_Us - 0.5 * Uc_cc_Uc + 0.5 * (Uc_eff - Us)[None, None, :, :]
    return {
        "unstable": False, "U": U, "alpha_S": aS, "alpha_C": aC, "q_peak": q_peak,
        "Gam_s_pp": Gam_s.reshape(Nk, Nk, 5, 5, 5, 5).transpose(0, 1, 2, 5, 3, 4).reshape(Nk, Nk, 25, 25),
        "Gam_t_pp": Gam_t.reshape(Nk, Nk, 5, 5, 5, 5).transpose(0, 1, 2, 5, 3, 4).reshape(Nk, Nk, 25, 25),
    }


def solve_kfe2as2(chi0_full, fk, fb, fw, fv, fvm, Z_xy=1.0, J_over_U=0.25, alpha_target=0.90,
                  include_eps=True, eps_dos_boost=1.0, g_orb=0.0, G_cache=None):
    Nk = chi0_full.shape[0]
    rG = np.hypot(fk[:, 0], fk[:, 1])
    rM = np.hypot(((fk[:, 0] - np.pi + np.pi) % (2 * np.pi)) - np.pi, ((fk[:, 1] - np.pi + np.pi) % (2 * np.pi)) - np.pi)
    pockets = np.where(rG < 1.45, "Gamma", np.where(rM < 1.35, "gamma_M", "eps_XY"))
    sqZ = np.array([1.0, 1.0, 1.0, np.sqrt(Z_xy), 1.0])

    sel = np.ones(len(fk), bool) if include_eps else (pockets != "eps_XY")
    fk_s, fb_s, fw_s, p_s = fk[sel], fb[sel], fw[sel].copy(), pockets[sel]
    if include_eps and eps_dos_boost != 1.0:
        fw_s[p_s == "eps_XY"] *= eps_dos_boost
    Nfs = len(fk_s)

    if G_cache is not None:
        G, rpa = G_cache
    else:
        Uc_delta = None
        if g_orb != 0.0:
            Uc_delta = np.zeros((25, 25))
            q1 = np.zeros(25); q1[0 * 5 + 0] = 1.0; q1[1 * 5 + 1] = -1.0
            q2 = np.zeros(25); q2[0 * 5 + 1] = 1.0; q2[1 * 5 + 0] = 1.0
            q3 = np.zeros(25); q3[0 * 5 + 3] = 1.0; q3[3 * 5 + 0] = 1.0
            q4 = np.zeros(25); q4[1 * 5 + 3] = 1.0; q4[3 * 5 + 1] = 1.0
            for q in (q1, q2, q3, q4):
                Uc_delta -= 2.0 * g_orb * np.outer(q, q)

        rpa = compute_rpa_vertices(chi0_full, sqZ, alpha_target=alpha_target, J_over_U=J_over_U, Uc_delta=Uc_delta)
        if rpa["unstable"]:
            return rpa
        Gam_pp = rpa["Gam_s_pp"]
        vZ, vmZ = fv[sel] * sqZ[None, :], fvm[sel] * sqZ[None, :]
        Vin_p = (vZ[:, :, None] * vmZ[:, None, :]).reshape(Nfs, 25)
        Vin_m = (vmZ[:, :, None] * vZ[:, None, :]).reshape(Nfs, 25)
        Vout = np.conj(Vin_p)
        G = np.zeros((Nfs, Nfs))
        # Pre-contract Vout[i] @ Gam_pp -> (Nk, Nk, 25), then bilinear-interpolate (algebraically exact, ~50x faster)
        for i in range(Nfs):
            vG = Vout[i] @ Gam_pp
            gm = interp_3d_grid(vG, fk_s[i, 0] - fk_s[:, 0], fk_s[i, 1] - fk_s[:, 1], Nk)
            gp = interp_3d_grid(vG, fk_s[i, 0] + fk_s[:, 0], fk_s[i, 1] + fk_s[:, 1], Nk)
            G[i] = 0.5 * np.real(np.sum(gm * Vin_p, axis=1) + np.sum(gp * Vin_m, axis=1))
    sw = np.sqrt(fw_s)
    M = -(sw[:, None] * G * sw[None, :]); M = 0.5 * (M + M.T)
    ev, vc = np.linalg.eigh(M); ord_e = np.argsort(ev)[::-1]; ev, vc = ev[ord_e], vc[:, ord_e]

    c4_s, my_s, inv_s = np.zeros(Nfs, int), np.zeros(Nfs, int), np.zeros(Nfs, int)
    for i in range(Nfs):
        same = np.where(fb_s == fb_s[i])[0]
        dx = ((fk_s[same, 0] + fk_s[i, 1] + np.pi) % (2 * np.pi)) - np.pi
        dy = ((fk_s[same, 1] - fk_s[i, 0] + np.pi) % (2 * np.pi)) - np.pi
        c4_s[i] = same[np.argmin(dx ** 2 + dy ** 2)]
        dx2 = ((fk_s[same, 0] - fk_s[i, 0] + np.pi) % (2 * np.pi)) - np.pi
        dy2 = ((fk_s[same, 1] + fk_s[i, 1] + np.pi) % (2 * np.pi)) - np.pi
        my_s[i] = same[np.argmin(dx2 ** 2 + dy2 ** 2)]
        dx3 = ((fk_s[same, 0] + fk_s[i, 0] + np.pi) % (2 * np.pi)) - np.pi
        dy3 = ((fk_s[same, 1] + fk_s[i, 1] + np.pi) % (2 * np.pi)) - np.pi
        inv_s[i] = same[np.argmin(dx3 ** 2 + dy3 ** 2)]

    top = []
    ma = (p_s == "Gamma") & (fb_s == 1)
    mb = (p_s == "Gamma") & (fb_s == 2)
    mg = p_s == "gamma_M"
    me = p_s == "eps_XY"
    for n in range(3):
        g = vc[:, n] / sw
        if np.any(ma) and np.mean(g[ma]) < -1e-3:
            g = -g
        g /= np.max(np.abs(g))
        rp, rm = np.sum(fw_s * (g - g[c4_s]) ** 2), np.sum(fw_s * (g + g[c4_s]) ** 2)
        c4 = (rm - rp) / (rm + rp + 1e-15)
        mp, mm = np.sum(fw_s * (g - g[my_s]) ** 2), np.sum(fw_s * (g + g[my_s]) ** 2)
        my = (mm - mp) / (mm + mp + 1e-15)
        ip, im = np.sum(fw_s * (g - g[inv_s]) ** 2), np.sum(fw_s * (g + g[inv_s]) ** 2)
        par = (im - ip) / (im + ip + 1e-15)
        tar = float(np.abs(np.sum(fw_s * g)) / np.sum(fw_s * np.abs(g)))
        sa = float(np.mean(g[ma])) if np.any(ma) else 0.0
        sb = float(np.mean(g[mb])) if np.any(mb) else 0.0
        sg = float(np.mean(g[mg])) if np.any(mg) else 0.0
        se = float(np.mean(g[me])) if np.any(me) else 0.0
        if c4 > 0.5 and my > 0.5:
            if np.any(me) and sa * se < 0 and sa * sb > 0:
                ir = "s_pm(GM)"
            elif np.min(g) * np.max(g) > 0:
                ir = "s_++"
            elif sa * sb < 0:
                ir = "s_pm(a-b)"
            else:
                ir = "A1g"
        elif c4 < -0.5 and my > 0.5:
            ir = "B1g(dx2-y2)"
        elif c4 < -0.5 and my < -0.5:
            ir = "B2g(dxy)"
        elif c4 > 0.5 and my < -0.5:
            ir = "A2g(g)"
        else:
            ir = f"mix({c4:.1f},{my:.1f})"
        top.append({"lam": float(ev[n]), "irrep": ir, "par": float(par), "tar": tar, "a": sa, "b": sb, "g": sg, "e": se})
    return {"unstable": False, "U": rpa["U"], "alpha_S": rpa["alpha_S"], "alpha_C": rpa["alpha_C"], "q_peak": rpa["q_peak"], "top": top, "G_cache": (G, rpa)}


def solve_fese_2fe_soc(H5_fn, chi0_full, sqZ, lam_soc=0.0, U=None, alpha_target=0.90, J_over_U=0.10,
                       include_inc=False, Lambda_sf=0.15, T_pair=0.004, Nk_inc=20, include_triplet=True, g_ph_fwd=0.0):
    Nk_chi = chi0_full.shape[0]
    rpa = compute_rpa_vertices(chi0_full, sqZ, U=U, alpha_target=alpha_target, J_over_U=J_over_U)
    if rpa["unstable"]:
        return rpa
    Gam_s, Gam_t = rpa["Gam_s_pp"], rpa["Gam_t_pp"]
    if g_ph_fwd != 0.0:
        k1_c = np.linspace(0, 2 * np.pi, Nk_chi, endpoint=False)
        QX, QY = np.meshgrid(k1_c, k1_c, indexing="ij")
        Qn = np.hypot(((QX + np.pi) % (2 * np.pi)) - np.pi, ((QY + np.pi) % (2 * np.pi)) - np.pi)
        diag5 = np.zeros(25)
        for a in range(5):
            diag5[a * 5 + a] = 1.0
        P_diag = np.outer(diag5, diag5).reshape(5, 5, 5, 5).transpose(0, 3, 1, 2).reshape(25, 25)
        Gam_s = Gam_s + (-g_ph_fwd * np.exp(-Qn / (0.2 * np.pi)))[:, :, None, None] * P_diag[None, None, :, :]

    fk, fb, fw, u10, phi, bands_fs, g_cross = extract_fese_2fe_fs(H5_fn, lam_soc=lam_soc, Nk=140, target_pts=56)
    N_fs = len(fk)
    gamma_E = 0.5772156649015329
    L_log = np.log(2.0 * np.exp(gamma_E) * Lambda_sf / (np.pi * T_pair)) if include_inc else 1.0
    all_k, all_w, all_u, all_t = [fk], [fw * L_log], [u10], [np.zeros(N_fs, int)]
    E_h_top, N_inc = -999.0, 0
    if include_inc:
        k1 = np.linspace(-np.pi, np.pi, Nk_inc, endpoint=False)
        KX, KY = np.meshgrid(k1, k1, indexing="ij")
        ab = np.abs(KX) + np.abs(KY)
        bz_mult = np.where(ab < np.pi - 1e-9, 1.0, np.where(np.abs(ab - np.pi) <= 1e-9, 0.5, 0.0))
        E10, V10 = np.linalg.eigh(H10_kramers_plus(H5_fn, KX, KY, lam_soc=lam_soc, basis="fese"))
        inc_k, inc_w, inc_u = [], [], []
        for b in range(10):
            Eb = E10[:, :, b]
            Eb_2 = Eb[bz_mult > 0]
            if np.max(Eb_2) < -1e-4 and np.max(Eb_2) >= -Lambda_sf:
                E_h_top = max(E_h_top, float(np.max(Eb_2)))
                for ix, iy in zip(*np.where((bz_mult > 0) & (Eb >= -Lambda_sf) & (Eb < -1e-4))):
                    en = abs(float(Eb[ix, iy]))
                    inc_k.append([KX[ix, iy], KY[ix, iy]])
                    inc_w.append((bz_mult[ix, iy] / (Nk_inc ** 2)) * np.tanh(en / (2 * T_pair)) / (2 * en))
                    inc_u.append(V10[ix, iy, :, b])
        if inc_k:
            N_inc = len(inc_k)
            all_k.append(np.array(inc_k)); all_w.append(np.array(inc_w))
            all_u.append(np.array(inc_u)); all_t.append(np.ones(N_inc, int))

    K_all = np.concatenate(all_k, 0); W_all = np.concatenate(all_w, 0)
    U_all = np.concatenate(all_u, 0); T_all = np.concatenate(all_t, 0)
    N_tot = len(K_all)
    _, _, _, Pz_mat = get_L_matrices("fese")
    pz25 = np.outer(np.diag(Pz_mat), np.diag(Pz_mat)).reshape(25)
    u0, u1 = U_all[:, :5] * sqZ[None, :], U_all[:, 5:] * sqZ[None, :]
    M00 = (u0[:, :, None] * np.conj(u0)[:, None, :]).reshape(N_tot, 25); M00_m = M00 * pz25[None, :]
    M11 = (np.conj(u1)[:, :, None] * u1[:, None, :]).reshape(N_tot, 25); M11_m = M11 * pz25[None, :]
    M01 = -(u0[:, :, None] * np.conj(u1)[:, None, :]).reshape(N_tot, 25); M01_T = -(u0[:, None, :] * np.conj(u1)[:, :, None]).reshape(N_tot, 25)
    M10 = (u1[:, :, None] * np.conj(u0)[:, None, :]).reshape(N_tot, 25); M10_T = (u1[:, None, :] * np.conj(u0)[:, :, None]).reshape(N_tot, 25)
    M01_m, M01_Tm = -M01 * pz25[None, :], -M01_T * pz25[None, :]
    M10_m, M10_Tm = -M10 * pz25[None, :], -M10_T * pz25[None, :]
    fs_mask, inc_mask = T_all == 0, T_all == 1
    trip_fs = float(np.mean(np.sum(np.abs(M01[fs_mask]) ** 2 + np.abs(M10[fs_mask]) ** 2, 1)
                            / np.maximum(np.sum(np.abs(M00[fs_mask]) ** 2 + np.abs(M11[fs_mask]) ** 2 + np.abs(M01[fs_mask]) ** 2 + np.abs(M10[fs_mask]) ** 2, 1), 1e-15)))
    do_trip = include_triplet and (lam_soc > 1e-8)
    M00_c, M11_c, M01_c, M10_c = np.conj(M00), np.conj(M11), np.conj(M01), np.conj(M10)
    G_tot = np.zeros((N_tot, N_tot))
    # Pre-contract left vector with Gam_s/Gam_t -> (Nk, Nk, 25), then bilinear-interpolate (exact, ~50x faster)
    for i in range(N_tot):
        dxm, dym = K_all[i, 0] - K_all[:, 0], K_all[i, 1] - K_all[:, 1]
        dxp, dyp = K_all[i, 0] + K_all[:, 0], K_all[i, 1] + K_all[:, 1]
        v00_s = M00_c[i] @ Gam_s
        v11_s = M11_c[i] @ Gam_s
        row = 0.5 * (
            np.sum(interp_3d_grid(v00_s, dxm, dym, Nk_chi) * M00, axis=1)
            + np.sum(interp_3d_grid(v00_s, dxp, dyp, Nk_chi) * M00_m, axis=1)
            + np.sum(interp_3d_grid(v11_s, dxm, dym, Nk_chi) * M11, axis=1)
            + np.sum(interp_3d_grid(v11_s, dxp, dyp, Nk_chi) * M11_m, axis=1)
            + np.sum(interp_3d_grid(v00_s, dxp + np.pi, dyp + np.pi, Nk_chi) * M11, axis=1)
            + np.sum(interp_3d_grid(v00_s, dxm + np.pi, dym + np.pi, Nk_chi) * M11_m, axis=1)
            + np.sum(interp_3d_grid(v11_s, dxp + np.pi, dyp + np.pi, Nk_chi) * M00, axis=1)
            + np.sum(interp_3d_grid(v11_s, dxm + np.pi, dym + np.pi, Nk_chi) * M00_m, axis=1)
        )
        if do_trip:
            v01_t = M01_c[i] @ Gam_t
            v10_t = M10_c[i] @ Gam_t
            row = row + 0.25 * (
                np.sum(interp_3d_grid(v01_t, dxm, dym, Nk_chi) * M01, axis=1)
                - np.sum(interp_3d_grid(v01_t, dxp + np.pi, dyp + np.pi, Nk_chi) * M01_T, axis=1)
                + np.sum(interp_3d_grid(v01_t, dxp, dyp, Nk_chi) * M01_m, axis=1)
                - np.sum(interp_3d_grid(v01_t, dxm + np.pi, dym + np.pi, Nk_chi) * M01_Tm, axis=1)
                + np.sum(interp_3d_grid(v10_t, dxm, dym, Nk_chi) * M10, axis=1)
                - np.sum(interp_3d_grid(v10_t, dxp + np.pi, dyp + np.pi, Nk_chi) * M10_T, axis=1)
                + np.sum(interp_3d_grid(v10_t, dxp, dyp, Nk_chi) * M10_m, axis=1)
                - np.sum(interp_3d_grid(v10_t, dxm + np.pi, dym + np.pi, Nk_chi) * M10_Tm, axis=1)
            )
        G_tot[i] = np.real(row)

    sw = np.sqrt(W_all)
    M = -(sw[:, None] * G_tot * sw[None, :]) / L_log; M = 0.5 * (M + M.T)
    ev, vc = np.linalg.eigh(M); ord_e = np.argsort(ev)[::-1]; ev, vc = ev[ord_e], vc[:, ord_e]

    dkx, dky = fk[:, 0] - np.pi, fk[:, 1]
    c4_i, my_i, inv_i = np.zeros(N_fs, int), np.zeros(N_fs, int), np.zeros(N_fs, int)
    for i in range(N_fs):
        same = np.where(fb == fb[i])[0]
        c4_i[i] = same[np.argmin((dkx[same] + dky[i]) ** 2 + (dky[same] - dkx[i]) ** 2)]
        my_i[i] = same[np.argmin((dkx[same] - dkx[i]) ** 2 + (dky[same] + dky[i]) ** 2)]
        inv_i[i] = same[np.argmin((dkx[same] + dkx[i]) ** 2 + (dky[same] + dky[i]) ** 2)]

    bands_u = sorted(np.unique(fb))
    top = []
    for n in range(2):
        g = vc[:, n] / sw; g_fs = g[fs_mask]
        norm = np.max(np.abs(g_fs))
        if norm > 1e-12:
            g /= norm; g_fs = g[fs_mask]
        if np.mean(g_fs[fb == bands_u[0]]) < -1e-3:
            g = -g; g_fs = -g_fs
        rp, rm = np.sum(fw * (g_fs - g_fs[c4_i]) ** 2), np.sum(fw * (g_fs + g_fs[c4_i]) ** 2)
        c4 = (rm - rp) / (rm + rp + 1e-15)
        mp, mm = np.sum(fw * (g_fs - g_fs[my_i]) ** 2), np.sum(fw * (g_fs + g_fs[my_i]) ** 2)
        my = (mm - mp) / (mm + mp + 1e-15)
        ip, im = np.sum(fw * (g_fs - g_fs[inv_i]) ** 2), np.sum(fw * (g_fs + g_fs[inv_i]) ** 2)
        par = (im - ip) / (im + ip + 1e-15)
        g_e1, g_e2 = g_fs[fb == bands_u[0]], g_fs[fb == bands_u[1]]
        m_e1, m_e2 = float(np.mean(g_e1)), float(np.mean(g_e2))
        if np.any(inc_mask):
            rG = np.hypot(K_all[inc_mask, 0], K_all[inc_mask, 1])
            m_inc = float(np.mean(g[inc_mask][rG < 1.2]))
        else:
            m_inc = 0.0
        tar = float(np.abs(np.sum(fw * g_fs)) / np.sum(fw * np.abs(g_fs)))
        if c4 > 0.5 and my > 0.5:
            ir = "ba_s_pm" if m_e1 * m_e2 < 0 else ("s_++" if np.min(g_fs) * np.max(g_fs) > 0 else "A1g(nod)")
        elif c4 < -0.5 and my > 0.5:
            ir = "d(B1g)"
        elif c4 < -0.5 and my < -0.5:
            ir = "d(B2g)"
        elif c4 > 0.5 and my < -0.5:
            ir = "g(A2g)"
        else:
            ir = f"mix({c4:.1f},{my:.1f})"
        top.append({
            "lam": float(ev[n]), "irrep": ir, "par": float(par), "tar": tar,
            "m_e1": m_e1, "m_e2": m_e2, "m_inc": m_inc,
            "e1_range": (float(np.min(g_e1)), float(np.max(g_e1))),
            "e2_range": (float(np.min(g_e2)), float(np.max(g_e2))),
        })
    return {"U": rpa["U"], "E_h_top": E_h_top, "N_inc": N_inc, "trip_fs": trip_fs, "g_cross": g_cross, "top": top}


def prepare_fine_q_shell(H_fn, Nk, q_frac, E_win, T_bg=0.005):
    k1 = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(k1, k1, indexing="ij")
    E, V = np.linalg.eigh(H_fn(KX, KY))
    iqx, iqy = int(round(q_frac[0] * Nk / 2.0)) % Nk, int(round(q_frac[1] * Nk / 2.0)) % Nk
    E1, V1 = np.roll(np.roll(E, -iqx, axis=0), -iqy, axis=1), np.roll(np.roll(V, -iqx, axis=0), -iqy, axis=1)
    invN2 = 1.0 / (Nk * Nk)
    in_shell = (np.abs(E1[:, :, :, None]) <= E_win) & (np.abs(E[:, :, None, :]) <= E_win)
    f1 = 1.0 / (np.exp(np.clip(E1 / T_bg, -100.0, 100.0)) + 1.0)
    f2 = 1.0 / (np.exp(np.clip(E / T_bg, -100.0, 100.0)) + 1.0)
    dE = E1[:, :, :, None] - E[:, :, None, :]
    small = np.abs(dE) < 1e-7
    L_bg = np.where(in_shell, 0.0, np.where(small, 0.0, (f2[:, :, None, :] - f1[:, :, :, None]) / np.where(small, 1.0, dE)))
    chi0_bg = np.zeros((25, 25), dtype=np.complex128)
    for ix0 in range(0, Nk, 50):
        ix1 = min(ix0 + 50, Nk)
        P1 = (V1[ix0:ix1, :, :, None, :] * np.conj(V1[ix0:ix1, :, None, :, :])).transpose(0, 1, 4, 2, 3).reshape(-1, 5, 25)
        P2c = np.conj((V[ix0:ix1, :, :, None, :] * np.conj(V[ix0:ix1, :, None, :, :])).transpose(0, 1, 4, 2, 3).reshape(-1, 5, 25))
        LP = np.einsum("pmn,pnb->pmb", L_bg[ix0:ix1].reshape(-1, 5, 5), P2c)
        M = np.tensordot(P1, LP, axes=([0, 1], [0, 1])) * invN2
        chi0_bg += M.reshape(5, 5, 5, 5).transpose(0, 2, 1, 3).reshape(25, 25)
    ix_s, iy_s, mu_s, nu_s = np.where(in_shell)
    v1_s, v2_s = V1[ix_s, iy_s, :, mu_s], V[ix_s, iy_s, :, nu_s]
    return {
        "invN2": invN2, "chi0_bg": chi0_bg, "Ns": len(ix_s),
        "k1x": KX[(ix_s + iqx) % Nk, (iy_s + iqy) % Nk], "k1y": KY[(ix_s + iqx) % Nk, (iy_s + iqy) % Nk],
        "k2x": KX[ix_s, iy_s], "k2y": KY[ix_s, iy_s],
        "xi1": E1[ix_s, iy_s, mu_s], "xi2": E[ix_s, iy_s, nu_s],
        "P1": (v1_s[:, :, None] * np.conj(v1_s)[:, None, :]).reshape(-1, 25),
        "P2c": np.conj((v2_s[:, :, None] * np.conj(v2_s)[:, None, :]).reshape(-1, 25)),
    }


def eval_bcs_chi0_shell(sh, D1, D2, omegas, T, eta, sqZ):
    xi1, xi2 = sh["xi1"], sh["xi2"]
    Eq1, Eq2 = np.sqrt(xi1 ** 2 + D1 ** 2), np.sqrt(xi2 ** 2 + D2 ** 2)
    Eq1_s, Eq2_s = np.maximum(Eq1, 1e-12), np.maximum(Eq2, 1e-12)
    fermi = lambda x: 1.0 / (np.exp(np.clip(x / T, -100.0, 100.0)) + 1.0)
    fp1, fm1, fp2, fm2 = fermi(Eq1), fermi(-Eq1), fermi(Eq2), fermi(-Eq2)
    ratio = (xi1 * xi2 + D1 * D2) / (Eq1_s * Eq2_s)
    C_same, C_opp = 0.25 * (1.0 + ratio), 0.25 * (1.0 - ratio)
    dE_mm, dE_pp = Eq1 - Eq2, Eq1 + Eq2
    df_pp, df_mm, df_mp, df_pm = fp2 - fp1, fm2 - fm1, fm2 - fp1, fp2 - fm1
    sqZ2 = np.outer(sqZ, sqZ).reshape(25)
    Z_fac = np.outer(sqZ2, sqZ2)
    P1, P2c, invN2, bg = sh["P1"], sh["P2c"], sh["invN2"], sh["chi0_bg"]
    out = np.zeros((len(omegas), 25, 25), dtype=np.complex128)
    for iw, w in enumerate(omegas):
        z = w + 1j * eta
        B = C_same * (df_pp / (dE_mm - z) + df_mm / (-dE_mm - z)) + C_opp * (df_mp / (dE_pp - z) + df_pm / (-dE_pp - z))
        M = (P1.T * B[None, :]) @ P2c * invN2
        out[iw] = (bg + M.reshape(5, 5, 5, 5).transpose(0, 2, 1, 3).reshape(25, 25)) * Z_fac
    return out


def rpa_spin_spectrum(chi0_w, Us):
    I25 = np.eye(25)
    diag = [a * 5 + a for a in range(5)]
    chi_p = np.zeros(chi0_w.shape[0], dtype=np.complex128)
    max_re = np.zeros(chi0_w.shape[0])
    for iw in range(chi0_w.shape[0]):
        Uc0 = Us @ chi0_w[iw]
        max_re[iw] = float(np.max(np.linalg.eigvals(Uc0).real))
        cs = np.linalg.solve(I25 - Uc0.T, chi0_w[iw].T).T
        chi_p[iw] = 0.5 * np.sum(cs[np.ix_(diag, diag)])
    return chi_p, max_re


def hlobil_inelastic_sts(V_grid, dos_w, w_dos, chi_im_w, w_chi, T_sts, c_inel=10.0):
    dw2, dw1 = w_dos[1] - w_dos[0], w_chi[1] - w_chi[0]
    dfermi = lambda x: -np.exp(np.clip(x / T_sts, -80, 80)) / (T_sts * (1 + np.exp(np.clip(x / T_sts, -80, 80))) ** 2)
    fermi = lambda x: 1.0 / (np.exp(np.clip(x / T_sts, -80, 80)) + 1.0)
    bose = lambda x: 1.0 / (np.exp(np.clip(x / T_sts, 1e-6, 80)) - 1.0)
    pos = w_chi > 1e-6
    w1, chi1 = w_chi[pos], chi_im_w[pos]
    nB1, nF2 = bose(w1), fermi(w_dos)
    sig_e, sig_i = np.zeros_like(V_grid), np.zeros_like(V_grid)
    for iv, U in enumerate(V_grid):
        sig_e[iv] = -np.sum(dfermi(w_dos + U) * dos_w) * dw2
        df_m = dfermi(w_dos[None, :] - w1[:, None] + U)
        df_p = dfermi(w_dos[None, :] + w1[:, None] + U)
        term = (df_m * (nB1[:, None] * (1 - nF2[None, :]) + (1 + nB1[:, None]) * nF2[None, :])
                + df_p * ((1 + nB1[:, None]) * (1 - nF2[None, :]) + nB1[:, None] * nF2[None, :]))
        sig_i[iv] = -2.0 * c_inel * np.sum(chi1[:, None] * dos_w[None, :] * term) * dw1 * dw2
    return sig_e, sig_i


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-000446 (PC-446) VERIFICATION SUITE")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # MODULE 1: EXACT HAMILTONIAN, SOC ALGEBRA, AND LIFSHITZ TRANSITION CHECKS
    # -------------------------------------------------------------------------
    print("\n[Module 1] Exact Hamiltonian, l=2 SOC Algebra, 10x10 Kramers Block, & Lifshitz Transition")
    for name, fn, basis in [
        ("Graser2010(mu=-0.28)", lambda x, y: H_graser_ba122(x, y, 0.0, -0.28), "graser"),
        ("FeSe_W90(mu=+0.06)", lambda x, y: H_fese_wannier_2d(x, y, 0.06), "fese"),
        ("FeSe_EK09(mu=+0.28)", lambda x, y: H_eschrig_fese_5orb(x, y, 0.28), "fese"),
    ]:
        Lx, Ly, Lz, Pz = get_L_matrices(basis)
        assert np.max(np.abs(Lx @ Ly - Ly @ Lx - 1j * Lz)) < 1e-14
        assert np.max(np.abs(Lx @ Lx + Ly @ Ly + Lz @ Lz - 6 * np.eye(5))) < 1e-14
        assert np.max(np.abs(Pz @ Lz @ Pz - Lz)) < 1e-14
        assert np.max(np.abs(Pz @ Lx @ Pz + Lx)) < 1e-14
        assert np.max(np.abs(Pz @ Ly @ Pz + Ly)) < 1e-14
        tr_err = float(np.max(np.abs(fn(-0.37, -0.81).conj() - fn(0.37, 0.81))))
        assert tr_err < 1e-14
        Uinv = np.block([[Pz, np.zeros((5, 5))], [np.zeros((5, 5)), -Pz]])
        Hp = H10_kramers_plus(fn, 0.37, 0.81, 0.04, basis)
        Hm = H10_kramers_plus(fn, -0.37, -0.81, 0.04, basis)
        uinv_err = float(np.max(np.abs(Uinv @ Hm @ Uinv - Hp)))
        ev0 = np.linalg.eigvalsh(Hp)
        c4_err = float(np.max(np.abs(ev0 - np.linalg.eigvalsh(H10_kramers_plus(fn, -0.81, 0.37, 0.04, basis)))))
        c2_err = float(np.max(np.abs(ev0 - np.linalg.eigvalsh(H10_kramers_plus(fn, 0.37, -0.81, 0.04, basis)))))
        assert uinv_err < 1e-14 and c4_err < 1e-14 and c2_err < 1e-14
        print(f"  {name:22s}: TR={tr_err:.1e}, Uinv={uinv_err:.1e}, C4={c4_err:.1e}, C2x={c2_err:.1e} [PASS]")

    # Verify exact Lifshitz transition in Graser 2010 BaFe2As2/KFe2As2
    ts = np.linspace(0, 0.8, 81)
    b2_m26 = float(np.max(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.26))[:, 2])) * 1000
    b2_m27 = float(np.max(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.27))[:, 2])) * 1000
    b2_m28 = float(np.max(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.28))[:, 2])) * 1000
    b3_m26 = float(np.min(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.26))[:, 3])) * 1000
    b3_m27 = float(np.min(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.27))[:, 3])) * 1000
    assert b3_m26 < 0 < b3_m27 and b2_m26 < 0 < b2_m27 and b2_m28 > 10.0
    print(f"  Graser2010 Lifshitz: mu=-0.26 (e_min={b3_m26:+.1f} meV, eps_max={b2_m26:+.1f} meV) -> "
          f"mu=-0.27 (e_min={b3_m27:+.1f}, eps_max={b2_m27:+.1f}) -> mu=-0.28 (eps_max={b2_m28:+.1f} meV) [PASS]")

    # -------------------------------------------------------------------------
    # MODULE 2: HOLE-ONLY KFe2As2 (Graser 2010, mu=-0.28 eV strictly hole-only)
    # -------------------------------------------------------------------------
    print("\n[Module 2] Hole-Only KFe2As2 (Graser 2010 mu=-0.28 eV): Three-Phase Diagram & Orbital Fluctuations")
    H_k28 = lambda x, y: H_graser_ba122(x, y, 0.0, mu=-0.28)
    chi0_k40 = compute_chi0_full(H_k28, Nk=40, T=0.015)
    fk_k, fb_k, fw_k, fv_k, fvm_k = extract_1fe_fs(H_k28, Nk=160)

    # 2a. Baseline omitting epsilon lobes (reproduces Thomale 2011 / Maiti 2012 B2g d_xy dominance)
    r_noeps_1 = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=1.0, J_over_U=0.25, include_eps=False)
    assert r_noeps_1["top"][0]["irrep"] == "B2g(dxy)" and r_noeps_1["top"][0]["par"] > 0.99
    print(f"  No-eps baseline (Z_xy=1.0): #1={r_noeps_1['top'][0]['irrep']}({r_noeps_1['top'][0]['lam']:.4f}) "
          f"#2={r_noeps_1['top'][1]['irrep']}({r_noeps_1['top'][1]['lam']:.4f}) Q={r_noeps_1['q_peak']}")

    # 2b. Full FS with epsilon lobes: B2g(dxy) -> B1g(dx2-y2) -> A1g s_pm(Gamma-eps)
    g_caches = {}
    for Z_xy in [1.0, 0.60, 0.40]:
        r_tmp = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=Z_xy, J_over_U=0.25,
                              include_eps=True, eps_dos_boost=1.0)
        g_caches[Z_xy] = r_tmp["G_cache"]
    for boost in [1.0, 2.0, 4.0]:
        for Z_xy in [1.0, 0.60, 0.40]:
            r = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=Z_xy, J_over_U=0.25,
                              include_eps=True, eps_dos_boost=boost, G_cache=g_caches[Z_xy])
            t0_, t1_ = r["top"][0], r["top"][1]
            assert t0_["par"] > 0.99
            print(f"  boost={boost:.1f} Z_xy={Z_xy:.2f}: #1={t0_['irrep']:11s}({t0_['lam']:.4f}, TAR={t0_['tar']:.2f}, "
                  f"a={t0_['a']:+.2f}, b={t0_['b']:+.2f}, g={t0_['g']:+.2f}, e={t0_['e']:+.2f}) "
                  f"#2={t1_['irrep']:11s}({t1_['lam']:.4f})")
            if boost == 1.0 and Z_xy == 1.0:
                assert t0_["irrep"] == "B2g(dxy)"
            if boost == 1.0 and Z_xy == 0.60:
                assert t0_["irrep"] == "B1g(dx2-y2)" and t1_["irrep"] == "s_pm(GM)"
            if boost == 4.0 and Z_xy == 0.60:
                assert t0_["irrep"] == "s_pm(GM)" and t0_["a"] * t0_["e"] < 0 and abs(t0_["g"]) < 0.05

    # 2c. Convergence check at Nk=32 vs Nk=40
    chi0_k32 = compute_chi0_full(H_k28, Nk=32, T=0.015)
    r32 = solve_kfe2as2(chi0_k32, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=0.60, J_over_U=0.25, eps_dos_boost=4.0)
    r40 = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=0.60, J_over_U=0.25, eps_dos_boost=4.0, G_cache=g_caches[0.60])
    conv_err = abs(r32["top"][0]["lam"] - r40["top"][0]["lam"]) / r40["top"][0]["lam"]
    assert conv_err < 0.02
    print(f"  KFe2As2 Nk=32 vs Nk=40 convergence: {r32['top'][0]['lam']:.4f} vs {r40['top'][0]['lam']:.4f} (diff={conv_err*100:.2f}%) [PASS]")

    # 2d. KFe2As2 orbital fluctuations (B1g+B2g+Eg quadrupole) up to alpha_C = 0.974
    r_g0 = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=0.50, J_over_U=0.25, alpha_target=0.88, g_orb=0.0)
    r_g48 = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=0.50, J_over_U=0.25, alpha_target=0.88, g_orb=0.48)
    assert r_g48["alpha_C"] > 0.96 and r_g48["top"][0]["irrep"] == "B1g(dx2-y2)" and r_g48["top"][1]["irrep"] == "s_pm(GM)"
    assert r_g48["top"][0]["lam"] > 1.8 * r_g0["top"][0]["lam"]
    print(f"  KFe2As2 quadrupole scan (Z_xy=0.50, aS=0.88): g=0 (aC={r_g0['alpha_C']:.3f}) -> "
          f"g=0.48 (aC={r_g48['alpha_C']:.3f}): B1g {r_g0['top'][0]['lam']:.4f}->{r_g48['top'][0]['lam']:.4f}, "
          f"s_pm {r_g0['top'][1]['lam']:.4f}->{r_g48['top'][1]['lam']:.4f} (no s_++!) [PASS]")

    # -------------------------------------------------------------------------
    # MODULE 3: ELECTRON-ONLY FeSe (Wannier90 mu=+60 meV & Bare DFT EK09)
    # -------------------------------------------------------------------------
    print("\n[Module 3] Electron-Only FeSe: Kreisel Benchmark, SOC No-Go, Three-Way Synergy, & Orbital/Phonon Audit")
    H_fe60 = lambda x, y: H_fese_wannier_2d(x, y, mu=0.060)
    chi0_fe40 = compute_chi0_full(H_fe60, Nk=40, T=0.010)
    sqZ_uni = np.ones(5)
    sqZ_kr = np.array([0.4273, 0.8000, 0.9826, 0.9826, 0.7000])

    # 3a. Exact Kreisel 2017 benchmark (chi_RPA(pi,pi) ~ 18.6, d(B1g) dominance) & Matsubara HWHM
    rpa_kr = compute_rpa_vertices(chi0_fe40, sqZ_kr, alpha_target=0.90, J_over_U=0.10)
    diag5 = [a * 5 + a for a in range(5)]
    sqZ2_k = np.outer(sqZ_kr, sqZ_kr).reshape(25)
    chi0_pi = float(0.5 * np.sum((chi0_fe40[20, 20] * np.outer(sqZ2_k, sqZ2_k))[np.ix_(diag5, diag5)]).real)
    assert 1.8 < chi0_pi < 2.1
    print(f"  Kreisel 2017 benchmark (W90 mu=+60 meV, KreiselZ): chi0_tilde(pi,pi)={chi0_pi:.3f}, U(aS=0.90)={rpa_kr['U']:.3f} eV [PASS]")

    # 3b. Pure 2-Fe SOC alone (FS-only, NO incipient band): d(B1g) stays leading across lam=0..30 meV!
    r_fs_0 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.0, alpha_target=0.90, J_over_U=0.10, include_inc=False)
    r_fs_20 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=False)
    assert r_fs_0["g_cross"] == [] and r_fs_20["g_cross"] == []
    assert r_fs_0["top"][0]["irrep"] == "d(B1g)" and r_fs_20["top"][0]["irrep"] == "d(B1g)"
    assert r_fs_20["top"][0]["par"] > 0.99 and r_fs_20["top"][0]["lam"] > 1.5 * r_fs_20["top"][1]["lam"]
    print(f"  FS-only + SOC (KreiselZ, G_cross=[]): lam=0 d={r_fs_0['top'][0]['lam']:.4f} | "
          f"lam=20 meV #1={r_fs_20['top'][0]['irrep']}({r_fs_20['top'][0]['lam']:.4f}) vs #2={r_fs_20['top'][1]['irrep']}({r_fs_20['top'][1]['lam']:.4f}) [PASS]")

    # 3c. Bare DFT EK09 (mu=+0.28 eV, Eh=-66 meV, Z=1): pure SOC up to 80 meV STILL fails to beat d(B1g)!
    H_ek28 = lambda x, y: H_eschrig_fese_5orb(x, y, mu=0.28)
    chi0_ek32 = compute_chi0_full(H_ek28, Nk=32, T=0.015)
    r_ek0 = solve_fese_2fe_soc(H_ek28, chi0_ek32, sqZ_uni, lam_soc=0.0, alpha_target=0.90, J_over_U=0.25, include_inc=False)
    r_ek80 = solve_fese_2fe_soc(H_ek28, chi0_ek32, sqZ_uni, lam_soc=0.080, alpha_target=0.90, J_over_U=0.25, include_inc=False)
    assert r_ek80["g_cross"] == [] and r_ek80["top"][0]["irrep"] == "d(B1g)" and r_ek80["trip_fs"] > 0.20
    print(f"  Bare DFT EK09 (mu=+280 meV, Z=1, G_cross=[]): lam=0 d={r_ek0['top'][0]['lam']:.4f} -> "
          f"lam=80 meV d={r_ek80['top'][0]['lam']:.4f} (suppressed {(1-r_ek80['top'][0]['lam']/r_ek0['top'][0]['lam'])*100:.1f}%, trip={r_ek80['trip_fs']:.3f}) [PASS]")

    # 3d. THREE-WAY SYNERGY on W90 FeSe (mu=+60 meV, strictly electron-only G_cross=[]):
    #     Verify ALL 3 ingredients are individually necessary and jointly sufficient!
    r_z1_inc = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_uni, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20)
    r_kr_0 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.0, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20)
    r_kr_20 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20)
    r_kr_20_ph = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20, g_ph_fwd=0.6)
    r_kr_20_j25 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.25, include_inc=True, Nk_inc=20)

    assert r_z1_inc["top"][0]["irrep"] == "d(B1g)" and r_z1_inc["top"][0]["lam"] > 5.0 * r_z1_inc["top"][1]["lam"]
    assert r_kr_0["top"][0]["irrep"] == "d(B1g)" and r_kr_0["top"][1]["irrep"] == "ba_s_pm"
    assert r_kr_20["g_cross"] == [] and r_kr_20["E_h_top"] < -0.040
    assert r_kr_20["top"][0]["irrep"] == "ba_s_pm" and r_kr_20["top"][1]["irrep"] == "d(B1g)"
    assert r_kr_20["top"][0]["lam"] > 1.10 * r_kr_20["top"][1]["lam"]
    assert r_kr_20["top"][0]["e2_range"][1] < -0.25  # outer pocket e2 strictly nodeless!
    assert r_kr_20_ph["top"][0]["irrep"] == "ba_s_pm" and r_kr_20_ph["top"][0]["lam"] > r_kr_20["top"][0]["lam"]
    assert r_kr_20_j25["top"][0]["irrep"] == "d(B1g)"
    print(f"  Synergy ablation (W90 mu=+60 meV, Lsf=0.15 eV, G_cross=[]):")
    print(f"    (i)   Z=1 + SOC(20) + inc : #1={r_z1_inc['top'][0]['irrep']}({r_z1_inc['top'][0]['lam']:.4f}) vs #2={r_z1_inc['top'][1]['irrep']}({r_z1_inc['top'][1]['lam']:.4f})")
    print(f"    (ii)  KrZ + SOC(0)  + inc : #1={r_kr_0['top'][0]['irrep']}({r_kr_0['top'][0]['lam']:.4f}) vs #2={r_kr_0['top'][1]['irrep']}({r_kr_0['top'][1]['lam']:.4f})")
    print(f"    (iii) KrZ + SOC(20) + inc : #1={r_kr_20['top'][0]['irrep']}({r_kr_20['top'][0]['lam']:.4f}, e1={r_kr_20['top'][0]['m_e1']:+.2f}, e2={r_kr_20['top'][0]['m_e2']:+.2f}, inc={r_kr_20['top'][0]['m_inc']:+.2f}, e2_rng={tuple(round(x,2) for x in r_kr_20['top'][0]['e2_range'])}, TAR={r_kr_20['top'][0]['tar']:.2f}) vs #2={r_kr_20['top'][1]['irrep']}({r_kr_20['top'][1]['lam']:.4f}) [PASS]")
    print(f"    (iv)  + fwd phonon (0.6)  : #1={r_kr_20_ph['top'][0]['irrep']}({r_kr_20_ph['top'][0]['lam']:.4f}) vs #2={r_kr_20_ph['top'][1]['irrep']}({r_kr_20_ph['top'][1]['lam']:.4f}) [PASS]")
    print(f"    (v)   High Hund J/U=0.25  : #1={r_kr_20_j25['top'][0]['irrep']}({r_kr_20_j25['top'][0]['lam']:.4f}) vs #2={r_kr_20_j25['top'][1]['irrep']}({r_kr_20_j25['top'][1]['lam']:.4f}) [PASS]")

    # 3e. Channel-resolved orbital fluctuation no-go on W90 FeSe (B1g & Eg amplify d(B1g), never yield s_++)
    v_b1g = np.zeros(25); v_b1g[2 * 5 + 2] = 1.0; v_b1g[3 * 5 + 3] = -1.0
    P_eg = np.zeros((25, 25))
    for o in (2, 3):
        ve = np.zeros(25); ve[0 * 5 + o] = 1 / np.sqrt(2); ve[o * 5 + 0] = 1 / np.sqrt(2)
        P_eg += np.outer(ve, ve)
    fk_f, fb_f, fw_f, fv_f, fvm_f = extract_1fe_fs(H_fe60, Nk=160)
    dx_f = ((fk_f[:, 0] - np.pi + np.pi) % (2 * np.pi)) - np.pi
    isX_f = (dx_f ** 2 + fk_f[:, 1] ** 2) < (fk_f[:, 0] ** 2 + (((fk_f[:, 1] - np.pi + np.pi) % (2 * np.pi)) - np.pi) ** 2)
    Vin_fp = (fv_f[:, :, None] * fvm_f[:, None, :]).reshape(len(fk_f), 25)
    Vin_fm = (fvm_f[:, :, None] * fv_f[:, None, :]).reshape(len(fk_f), 25)
    Vout_f = np.conj(Vin_fp)
    def eval_fe_1fe_chan(Uc_d):
        rpa = compute_rpa_vertices(chi0_fe40, sqZ_uni, alpha_target=0.88, J_over_U=0.10, Uc_delta=Uc_d)
        Gpp = rpa["Gam_s_pp"]
        G = np.zeros((len(fk_f), len(fk_f)))
        for i in range(len(fk_f)):
            vG = Vout_f[i] @ Gpp
            gm = interp_3d_grid(vG, fk_f[i, 0] - fk_f[:, 0], fk_f[i, 1] - fk_f[:, 1], 40)
            gp = interp_3d_grid(vG, fk_f[i, 0] + fk_f[:, 0], fk_f[i, 1] + fk_f[:, 1], 40)
            G[i] = 0.5 * np.real(np.sum(gm * Vin_fp, axis=1) + np.sum(gp * Vin_fm, axis=1))
        sw = np.sqrt(fw_f); M = -(sw[:, None] * G * sw[None, :]); M = 0.5 * (M + M.T)
        ev, vc = np.linalg.eigh(M); idx = np.argmax(ev)
        g = vc[:, idx] / sw; mX, mY = np.mean(g[isX_f]), np.mean(g[~isX_f])
        return float(ev[idx]), ("d(B1g)" if mX * mY < 0 else "s_++"), rpa["alpha_C"]
    l0, ir0, aC0 = eval_fe_1fe_chan(None)
    lb, irb, aCb = eval_fe_1fe_chan(-2.0 * 0.15 * np.outer(v_b1g, v_b1g))
    le, ire, aCe = eval_fe_1fe_chan(-2.0 * 0.20 * P_eg)
    assert ir0 == "d(B1g)" and irb == "d(B1g)" and ire == "d(B1g)" and lb > l0 and le > 3.5 * l0 and aCb > 0.96 and aCe > 0.93
    print(f"  FeSe orbital-fluctuation no-go (Z=1, aS=0.88): bare d={l0:.4f}(aC={aC0:.3f}) -> "
          f"B1g(g=0.15,aC={aCb:.3f}): {irb}={lb:.4f} | Eg(g=0.20,aC={aCe:.3f}): {ire}={le:.4f} (3.8x boost, no s_++!) [PASS]")

    # -------------------------------------------------------------------------
    # MODULE 4: DYNAMICAL BCS-RPA SPIN RESONANCE & HLOBIL INELASTIC STS
    # -------------------------------------------------------------------------
    print("\n[Module 4] Dynamical BCS-RPA Spin Resonance (INS) & Hlobil Inelastic STS (1603.05288)")
    # 4a. Electron-only FeSe at Q_M=(pi,pi), Nk=200, alpha_S=0.95, 2*Delta=28 meV
    D0_fe, T_fe, eta_fe = 0.014, 0.0010, 0.0012
    w_fe = np.linspace(0.002, 0.048, 47)
    sh_fe = prepare_fine_q_shell(H_fe60, Nk=200, q_frac=(1.0, 1.0), E_win=0.14)
    Z0_fe = np.zeros(sh_fe["Ns"])
    c0_fe0 = eval_bcs_chi0_shell(sh_fe, Z0_fe, Z0_fe, [0.0], 0.010, 1e-4, sqZ_kr)[0]
    Us1_f, _ = build_Us_Uc(1.0, 0.10)
    U_f95 = 0.95 / float(np.max(np.linalg.eigvals(Us1_f @ c0_fe0).real))
    Us_f95, _ = build_Us_Uc(U_f95, 0.10 * U_f95)
    chi_feN, _ = rpa_spin_spectrum(eval_bcs_chi0_shell(sh_fe, Z0_fe, Z0_fe, w_fe, T_fe, eta_fe, sqZ_kr), Us_f95)

    def fe_gap_ba(kx, ky):
        dxX = ((kx - np.pi + np.pi) % (2 * np.pi)) - np.pi
        dyY = ((ky - np.pi + np.pi) % (2 * np.pi)) - np.pi
        return D0_fe * np.tanh((np.minimum(np.hypot(dxX, ky), np.hypot(kx, dyY)) - 0.54) / 0.03)

    fe_spec = {}
    sub_fe = w_fe < 2 * D0_fe
    for nm, fn, eu in [
        ("d(B1g)", lambda x, y: D0_fe * 0.5 * (np.cos(x) - np.cos(y)), eta_fe),
        ("ba_s_pm", fe_gap_ba, eta_fe),
        ("plain_inc_s_pm", lambda x, y: -D0_fe * np.cos(x) * np.cos(y), eta_fe),
        ("s_++", lambda x, y: np.full_like(x, D0_fe), eta_fe),
        ("s_++(0.25eta)", lambda x, y: np.full_like(x, D0_fe), 0.25 * eta_fe),
    ]:
        chi_sc, st = rpa_spin_spectrum(eval_bcs_chi0_shell(sh_fe, fn(sh_fe["k1x"], sh_fe["k1y"]), fn(sh_fe["k2x"], sh_fe["k2y"]), w_fe, T_fe, eu, sqZ_kr), Us_f95)
        im_sc, im_N = chi_sc.imag, chi_feN.imag
        ipk, ipks = int(np.argmax(im_sc)), int(np.argmax(im_sc[sub_fe]))
        wt = float(np.sum(im_sc[sub_fe]) / np.sum(im_N[sub_fe]))
        fe_spec[nm] = (im_sc, im_N, float(w_fe[ipk] * 1000), float(im_sc[ipks] / im_N[ipks]), wt)
        print(f"  FeSe INS {nm:15s}: global_E={w_fe[ipk]*1000:4.1f} meV (E/2D={w_fe[ipk]/(2*D0_fe):.2f}), "
              f"sub-2D peak={im_sc[ipks]/im_N[ipks]:5.2f}x @ {w_fe[ipks]*1000:4.1f} meV, sub_wt={wt:.3f}")
    assert fe_spec["d(B1g)"][2] < 28.0 and fe_spec["d(B1g)"][3] > 2.0
    assert fe_spec["ba_s_pm"][4] > 20.0 * fe_spec["s_++"][4]
    assert fe_spec["plain_inc_s_pm"][4] < 0.08 and fe_spec["s_++(0.25eta)"][4] < 0.01

    # 4b. Hlobil et al. (PRL 2017 [1603.05288]) inelastic STS
    w_dos = np.linspace(-0.080, 0.080, 321)
    dos_sc = np.real(np.abs(w_dos + 0.0008j) / np.sqrt((w_dos + 0.0008j) ** 2 - D0_fe ** 2 + 0j))
    V_g = np.linspace(0.0, 0.056, 113)
    scale = 1.0 / float(np.max(chi_feN.imag))
    sub3 = (V_g >= 0.020) & (V_g <= 0.041)
    sts_slopes = {}
    for nm in ["d(B1g)", "ba_s_pm", "plain_inc_s_pm", "s_++"]:
        _, si = hlobil_inelastic_sts(V_g, dos_sc, w_dos, fe_spec[nm][0] * scale, w_fe, 0.0005, c_inel=10.0)
        d1 = np.gradient(si, V_g)
        sts_slopes[nm] = float(np.max(d1[sub3]))
        print(f"  Hlobil STS {nm:15s}: max sub-3D d(sig_i)/dV = {sts_slopes[nm]:6.2f} @ eV={V_g[sub3][int(np.argmax(d1[sub3]))]*1000:4.1f} meV")
    assert sts_slopes["d(B1g)"] > 25.0 * sts_slopes["s_++"] and sts_slopes["ba_s_pm"] > 5.0 * sts_slopes["s_++"]

    # 4c. Hole-only KFe2As2 at exact Gamma-eps nesting Q=(0.58pi, 0), Nk=400, Z_xy=0.20, aS=0.94, 2D=2.0 meV
    D0_k, T_k, eta_k = 0.0010, 0.00008, 0.00010
    w_k = np.linspace(0.0001, 0.0036, 36)
    sh_k = prepare_fine_q_shell(H_k28, Nk=400, q_frac=(0.58, 0.0), E_win=0.015)
    sqZ_k20 = np.array([1.0, 1.0, 1.0, np.sqrt(0.20), 1.0])
    Z0_k = np.zeros(sh_k["Ns"])
    c0_k0 = eval_bcs_chi0_shell(sh_k, Z0_k, Z0_k, [0.0], 0.015, 1e-4, sqZ_k20)[0]
    Us1_k, _ = build_Us_Uc(1.0, 0.25)
    U_k94 = 0.94 / float(np.max(np.linalg.eigvals(Us1_k @ c0_k0).real))
    Us_k94, _ = build_Us_Uc(U_k94, 0.25 * U_k94)
    chi_kN, _ = rpa_spin_spectrum(eval_bcs_chi0_shell(sh_k, Z0_k, Z0_k, w_k, T_k, eta_k, sqZ_k20), Us_k94)
    def pock_k(kx, ky):
        rG = np.hypot(kx, ky)
        rM = np.hypot(((kx - np.pi + np.pi) % (2 * np.pi)) - np.pi, ((ky - np.pi + np.pi) % (2 * np.pi)) - np.pi)
        return np.where(rG < 1.45, 0, np.where(rM < 1.35, 1, 2))
    sub_k = w_k < 2 * D0_k
    k_res = {}
    for nm, fn, eu in [
        ("s_pm(GM)", lambda x, y: np.where(pock_k(x, y) == 0, +D0_k, np.where(pock_k(x, y) == 1, 0.0, -0.85 * D0_k)), eta_k),
        ("B1g(dx2-y2)", lambda x, y: D0_k * 0.5 * (np.cos(x) - np.cos(y)), eta_k),
        ("B2g(dxy)", lambda x, y: D0_k * np.sin(x) * np.sin(y), eta_k),
        ("s_++", lambda x, y: np.full_like(x, D0_k), eta_k),
        ("s_++(0.25eta)", lambda x, y: np.full_like(x, D0_k), 0.25 * eta_k),
    ]:
        chi_sc, _ = rpa_spin_spectrum(eval_bcs_chi0_shell(sh_k, fn(sh_k["k1x"], sh_k["k1y"]), fn(sh_k["k2x"], sh_k["k2y"]), w_k, T_k, eu, sqZ_k20), Us_k94)
        im_sc, im_N = chi_sc.imag, chi_kN.imag
        ipks = int(np.argmax(im_sc[sub_k]))
        wt = float(np.sum(im_sc[sub_k]) / np.sum(im_N[sub_k]))
        k_res[nm] = (float(w_k[ipks] * 1000), float(im_sc[ipks] / im_N[ipks]), wt)
        print(f"  KFe2As2 INS {nm:14s}: sub-2D peak={im_sc[ipks]/im_N[ipks]:6.2f}x @ {w_k[ipks]*1000:4.2f} meV, sub_wt={wt:.3f}")
    assert k_res["s_pm(GM)"][1] > 8.0 and k_res["B1g(dx2-y2)"][1] > 10.0
    assert k_res["B2g(dxy)"][1] < 1.2 and k_res["s_++"][2] < 0.05 and k_res["s_++(0.25eta)"][2] < 0.02

    print("\n" + "=" * 78)
    print(f"ALL PC-000446 VERIFICATION CHECKS PASSED in {time.time() - t0:.2f}s (exit 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
