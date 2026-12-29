#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000446 (PC-446), Revision 1:
"Microscopic pairing in iron-based superconductors with only electron or only hole pockets."

Dependencies: Python 3 stdlib + numpy ONLY (zero network, zero external files).
Reproduces every quantitative result, algebraic identity, phase boundary, convergence
check, channel-resolved orbital-fluctuation audit, and actual-eigenvector dynamical
spectroscopic diagnostic reported in SOLUTION.md and CHANGES.md.
"""
import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")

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
    """5-orbital 3D DFT tight-binding Hamiltonian for BaFe2As2: Graser et al.,
    PRB 81, 214503 (2010) [arXiv:1003.0133], Appendix A, Tables I-II.
    Applied to hole-only KFe2As2 via rigid chemical-potential shift mu (at kz=0).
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
    """Unfolded 1-Fe bare-DFT FeSe model: Eschrig & Koepernik, PRB 80, 104503 (2009) [arXiv:0905.4844].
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
# CORE MULTIORBITAL RPA, FERMI SURFACE, AND DYNAMICAL SPECTROSCOPY ENGINES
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
        LP = (L @ Pc).reshape(-1, 25)
        M = (P_q.reshape(-1, 25).T @ LP) * invN2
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
    aC_grid = np.max(np.linalg.eigvals(-Uc_c0[:qmax, :qmax]).real, axis=-1)
    qcx, qcy = np.unravel_index(np.argmax(aC_grid), aC_grid.shape)
    aC = float(aC_grid[qcx, qcy])
    q_peak_c = (round(float(qcx) * 2.0 / Nk, 2), round(float(qcy) * 2.0 / Nk, 2))
    if aS >= 0.998 or aC >= 0.998:
        return {"unstable": True, "U": U, "alpha_S": aS, "alpha_C": aC, "q_peak_c": q_peak_c}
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
        "unstable": False, "U": U, "alpha_S": aS, "alpha_C": aC, "q_peak": q_peak, "q_peak_c": q_peak_c,
        "chi_s_peak": float(chi_phys[qx_i, qy_i]),
        "Gam_s_pp": Gam_s.reshape(Nk, Nk, 5, 5, 5, 5).transpose(0, 1, 2, 5, 3, 4).reshape(Nk, Nk, 25, 25),
        "Gam_t_pp": Gam_t.reshape(Nk, Nk, 5, 5, 5, 5).transpose(0, 1, 2, 5, 3, 4).reshape(Nk, Nk, 25, 25),
    }


def solve_kfe2as2(chi0_full, fk, fb, fw, fv, fvm, Z_xy=1.0, Z_x2y2=1.0, J_over_U=0.25, alpha_target=0.90,
                  include_eps=True, eps_dos_boost=1.0, fw_override=None, Uc_delta=None, G_cache=None):
    Nk = chi0_full.shape[0]
    rG = np.hypot(fk[:, 0], fk[:, 1])
    rM = np.hypot(((fk[:, 0] - np.pi + np.pi) % (2 * np.pi)) - np.pi, ((fk[:, 1] - np.pi + np.pi) % (2 * np.pi)) - np.pi)
    pockets = np.where(rG < 1.45, "Gamma", np.where(rM < 1.35, "gamma_M", "eps_XY"))
    sqZ = np.array([1.0, 1.0, np.sqrt(Z_x2y2), np.sqrt(Z_xy), 1.0])

    sel = np.ones(len(fk), bool) if include_eps else (pockets != "eps_XY")
    fk_s, fb_s, p_s = fk[sel], fb[sel], pockets[sel]
    fw_s = (fw if fw_override is None else fw_override)[sel].copy()
    if include_eps and fw_override is None and eps_dos_boost != 1.0:
        fw_s[p_s == "eps_XY"] *= eps_dos_boost
    Nfs = len(fk_s)

    if G_cache is not None:
        G, rpa = G_cache
    else:
        rpa = compute_rpa_vertices(chi0_full, sqZ, alpha_target=alpha_target, J_over_U=J_over_U, Uc_delta=Uc_delta)
        if rpa["unstable"]:
            return rpa
        Gam_pp = rpa["Gam_s_pp"]
        vZ, vmZ = fv[sel] * sqZ[None, :], fvm[sel] * sqZ[None, :]
        Vin_p = (vZ[:, :, None] * vmZ[:, None, :]).reshape(Nfs, 25)
        Vin_m = (vmZ[:, :, None] * vZ[:, None, :]).reshape(Nfs, 25)
        Vout = np.conj(Vin_p)
        G = np.zeros((Nfs, Nfs))
        for i in range(Nfs):
            vG = Vout[i] @ Gam_pp
            gm = interp_3d_grid(vG, fk_s[i, 0] - fk_s[:, 0], fk_s[i, 1] - fk_s[:, 1], Nk)
            gp = interp_3d_grid(vG, fk_s[i, 0] + fk_s[:, 0], fk_s[i, 1] + fk_s[:, 1], Nk)
            G[i] = 0.5 * np.real(np.sum(gm * Vin_p, axis=1) + np.sum(gp * Vin_m, axis=1))
    sw = np.sqrt(fw_s)
    M = -(sw[:, None] * G * sw[None, :]); M = 0.5 * (M + M.T)
    u_spp = sw / np.linalg.norm(sw)
    rq_spp = float(u_spp @ M @ u_spp)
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
        g = g / np.max(np.abs(g))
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
        top.append({
            "lam": float(ev[n]), "irrep": ir, "par": float(par), "tar": tar,
            "a": sa, "b": sb, "g": sg, "e": se, "vec": g,
        })
    return {
        "unstable": False, "U": rpa["U"], "alpha_S": rpa["alpha_S"], "alpha_C": rpa["alpha_C"],
        "q_peak": rpa["q_peak"], "rq_spp": rq_spp, "top": top, "G_cache": (G, rpa),
    }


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
        rms = float(np.sqrt(np.sum(fw * g_fs ** 2) / np.sum(fw)))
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
            "lam": float(ev[n]), "irrep": ir, "par": float(par), "tar": tar, "rms": rms,
            "m_e1": m_e1, "m_e2": m_e2, "m_inc": m_inc,
            "e1_range": (float(np.min(g_e1)), float(np.max(g_e1))),
            "e2_range": (float(np.min(g_e2)), float(np.max(g_e2))),
            "vec_fs": g_fs.copy(),
        })
    return {
        "U": rpa["U"], "E_h_top": E_h_top, "N_inc": N_inc, "trip_fs": trip_fs, "g_cross": g_cross,
        "fk": fk, "fb": fb, "fw": fw, "phi": phi, "bands_fs": bands_u, "top": top,
    }


def compute_matsubara_hwhm(H5_fn, sqZ, alpha_target=0.90, J_over_U=0.10, Nk=40, T=0.010):
    k1 = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(k1, k1, indexing="ij")
    E, Vm = np.linalg.eigh(H5_fn(KX, KY))
    f = 1.0 / (np.exp(np.clip(E / T, -100.0, 100.0)) + 1.0)
    df = -f * (1.0 - f) / T
    P = (Vm[:, :, :, None, :] * np.conj(Vm[:, :, None, :, :])).transpose(0, 1, 4, 2, 3).reshape(Nk, Nk, 5, 25)
    Pc = np.conj(P)
    invN2 = 1.0 / (Nk * Nk)
    sqZ2 = np.outer(sqZ, sqZ).reshape(25)
    Z_fac = np.outer(sqZ2, sqZ2)

    def chi0_mats(iqx, iqy, Omegas):
        Eq = np.roll(np.roll(E, -iqx, axis=0), -iqy, axis=1)
        fq = np.roll(np.roll(f, -iqx, axis=0), -iqy, axis=1)
        Pq = np.roll(np.roll(P, -iqx, axis=0), -iqy, axis=1)
        dfq = np.roll(np.roll(df, -iqx, axis=0), -iqy, axis=1)
        dE = Eq[:, :, :, None] - E[:, :, None, :]
        small = np.abs(dE) < 1e-7
        out = np.zeros((len(Omegas), 25, 25), dtype=np.complex128)
        for io, Om in enumerate(Omegas):
            if Om < 1e-12:
                L = np.where(small, -0.5 * (dfq[:, :, :, None] + df[:, :, None, :]),
                             -(fq[:, :, :, None] - f[:, :, None, :]) / np.where(small, 1.0, dE))
            else:
                L = -(fq[:, :, :, None] - f[:, :, None, :]) / (dE - 1j * Om)
            LP = (L @ Pc).reshape(-1, 25)
            M = (Pq.reshape(-1, 25).T @ LP) * invN2
            out[io] = M.reshape(5, 5, 5, 5).transpose(0, 2, 1, 3).reshape(25, 25) * Z_fac
        return out

    Oms = np.linspace(0.0, 0.30, 61)
    c0_pipi = chi0_mats(Nk // 2, Nk // 2, Oms)
    c0_pi0 = chi0_mats(Nk // 2, 0, Oms)
    Us1, _ = build_Us_Uc(1.0, J_over_U)
    U_t = alpha_target / float(np.max(np.linalg.eigvals(Us1 @ c0_pipi[0]).real))
    Us_t, _ = build_Us_Uc(U_t, J_over_U * U_t)
    res = {}
    for lbl, c0_arr in [("(pi,pi)", c0_pipi), ("(pi,0)", c0_pi0)]:
        chi_p, _ = rpa_spin_spectrum(c0_arr, Us_t)
        vals = chi_p.real
        half = 0.5 * vals[0]
        idx = int(np.where(vals <= half)[0][0])
        hwhm = Oms[idx - 1] + (Oms[idx] - Oms[idx - 1]) * (vals[idx - 1] - half) / (vals[idx - 1] - vals[idx])
        res[lbl] = (float(vals[0]), float(hwhm * 1000.0))
    return res


def prepare_fine_q_shell_5x5(H_fn, Nk, q_frac, E_win, T_bg=0.005):
    k1 = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(k1, k1, indexing="ij")
    E, Vmat = np.linalg.eigh(H_fn(KX, KY))
    iqx, iqy = int(round(q_frac[0] * Nk / 2.0)) % Nk, int(round(q_frac[1] * Nk / 2.0)) % Nk
    E1, V1 = np.roll(np.roll(E, -iqx, axis=0), -iqy, axis=1), np.roll(np.roll(Vmat, -iqx, axis=0), -iqy, axis=1)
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
        P2c = np.conj((Vmat[ix0:ix1, :, :, None, :] * np.conj(Vmat[ix0:ix1, :, None, :, :])).transpose(0, 1, 4, 2, 3).reshape(-1, 5, 25))
        LP = (L_bg[ix0:ix1].reshape(-1, 5, 5) @ P2c).reshape(-1, 25)
        M = (P1.reshape(-1, 25).T @ LP) * invN2
        chi0_bg += M.reshape(5, 5, 5, 5).transpose(0, 2, 1, 3).reshape(25, 25)
    ix_s, iy_s, mu_s, nu_s = np.where(in_shell)
    v1_s, v2_s = V1[ix_s, iy_s, :, mu_s], Vmat[ix_s, iy_s, :, nu_s]
    return {
        "invN2": invN2, "chi0_bg": chi0_bg, "Ns": len(ix_s),
        "k1x": KX[(ix_s + iqx) % Nk, (iy_s + iqy) % Nk], "k1y": KY[(ix_s + iqx) % Nk, (iy_s + iqy) % Nk],
        "k2x": KX[ix_s, iy_s], "k2y": KY[ix_s, iy_s],
        "b1": mu_s, "b2": nu_s,
        "xi1": E1[ix_s, iy_s, mu_s], "xi2": E[ix_s, iy_s, nu_s],
        "P1": (v1_s[:, :, None] * np.conj(v1_s)[:, None, :]).reshape(-1, 25),
        "P2c": np.conj((v2_s[:, :, None] * np.conj(v2_s)[:, None, :]).reshape(-1, 25)),
    }


def eval_bcs_chi0_shell_5x5(sh, D1, D2, omegas, T, eta, sqZ):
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


def prepare_fine_qpi_shell_10x10(H5_fn, lam_soc, Nk, E_win, T_bg=0.005):
    """Exact 10x10 Kramers-block BCS-RPA shell at Q=(pi,pi) for spin-z susceptibility."""
    k1 = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(k1, k1, indexing="ij")
    E, V10 = np.linalg.eigh(H10_kramers_plus(H5_fn, KX, KY, lam_soc=lam_soc, basis="fese"))
    iq = Nk // 2
    E1, V1 = np.roll(np.roll(E, -iq, axis=0), -iq, axis=1), np.roll(np.roll(V10, -iq, axis=0), -iq, axis=1)
    invN2 = 1.0 / (2.0 * Nk * Nk)
    in_shell = (np.abs(E1[:, :, :, None]) <= E_win) & (np.abs(E[:, :, None, :]) <= E_win)
    f1 = 1.0 / (np.exp(np.clip(E1 / T_bg, -100.0, 100.0)) + 1.0)
    f2 = 1.0 / (np.exp(np.clip(E / T_bg, -100.0, 100.0)) + 1.0)
    dE = E1[:, :, :, None] - E[:, :, None, :]
    small = np.abs(dE) < 1e-7
    L_bg = np.where(in_shell, 0.0, np.where(small, 0.0, (f2[:, :, None, :] - f1[:, :, :, None]) / np.where(small, 1.0, dE)))
    u0, u1 = V10[:, :, :5, :], V10[:, :, 5:, :]
    u0q, u1q = V1[:, :, :5, :], V1[:, :, 5:, :]
    chi0_bg = np.zeros((25, 25), dtype=np.complex128)
    for ix in range(Nk):
        O = (u0q[ix, :, :, None, :, None] * np.conj(u0[ix, :, None, :, None, :])
             - u1q[ix, :, :, None, :, None] * np.conj(u1[ix, :, None, :, None, :])).transpose(0, 3, 4, 1, 2).reshape(-1, 25)
        wL = L_bg[ix].ravel()
        nz = wL != 0.0
        if np.any(nz):
            On = O[nz]
            chi0_bg += ((On.T * wL[nz][None, :]) @ np.conj(On)) * invN2
    ix_s, iy_s, mu_s, nu_s = np.where(in_shell)
    u0_s, u1_s = u0[ix_s, iy_s, :, nu_s], u1[ix_s, iy_s, :, nu_s]
    u0q_s, u1q_s = u0q[ix_s, iy_s, :, mu_s], u1q[ix_s, iy_s, :, mu_s]
    O_s = (u0q_s[:, :, None] * np.conj(u0_s)[:, None, :] - u1q_s[:, :, None] * np.conj(u1_s)[:, None, :]).reshape(-1, 25)
    return {
        "invN2": invN2, "chi0_bg": chi0_bg, "Ns": len(ix_s),
        "k1x": KX[(ix_s + iq) % Nk, (iy_s + iq) % Nk], "k1y": KY[(ix_s + iq) % Nk, (iy_s + iq) % Nk],
        "k2x": KX[ix_s, iy_s], "k2y": KY[ix_s, iy_s],
        "b1": mu_s, "b2": nu_s,
        "xi1": E1[ix_s, iy_s, mu_s], "xi2": E[ix_s, iy_s, nu_s],
        "O_s": O_s, "u0_s": u0_s, "u1_s": u1_s, "u0q_s": u0q_s, "u1q_s": u1q_s,
    }


def eval_bcs_chi0_shell_10x10(sh, D1, D2, omegas, T, eta, sqZ):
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
    O_s, invN2, bg = sh["O_s"], sh["invN2"], sh["chi0_bg"]
    O_c = np.conj(O_s)
    out = np.zeros((len(omegas), 25, 25), dtype=np.complex128)
    for iw, w in enumerate(omegas):
        z = w + 1j * eta
        B = C_same * (df_pp / (dE_mm - z) + df_mm / (-dE_mm - z)) + C_opp * (df_mp / (dE_pp - z) + df_pm / (-dE_pp - z))
        out[iw] = (bg + (O_s.T * B[None, :]) @ O_c * invN2) * Z_fac
    return out


def map_1fe_gap_by_band(kx, ky, b_arr, fk, fb, g_fs, D0):
    out = np.zeros(len(kx))
    for b in np.unique(b_arr):
        m_sh = (b_arr == b)
        m_fs = (fb == b)
        if not np.any(m_fs):
            continue
        dx = ((kx[m_sh, None] - fk[None, m_fs, 0] + np.pi) % (2 * np.pi)) - np.pi
        dy = ((ky[m_sh, None] - fk[None, m_fs, 1] + np.pi) % (2 * np.pi)) - np.pi
        d2 = dx ** 2 + dy ** 2
        idx2 = np.argpartition(d2, 2, axis=1)[:, :2]
        w = 1.0 / np.maximum(np.sqrt(np.take_along_axis(d2, idx2, axis=1)), 1e-8)
        out[m_sh] = D0 * np.sum(w * g_fs[m_fs][idx2], axis=1) / np.sum(w, axis=1)
    return out


def map_2fe_gap_periodic(kx, ky, b_arr, phi_fs, fb_fs, g_fs, D0):
    """Map 2-Fe BZ gap eigenvector (periodic under k -> k + (pi,pi)) onto shell momenta."""
    dxX = ((kx - np.pi + np.pi) % (2 * np.pi)) - np.pi
    dyX = ((ky + np.pi) % (2 * np.pi)) - np.pi
    dxY = ((kx + np.pi) % (2 * np.pi)) - np.pi
    dyY = ((ky - np.pi + np.pi) % (2 * np.pi)) - np.pi
    near_Y = (dxY ** 2 + dyY ** 2) < (dxX ** 2 + dyX ** 2)
    phi_q = np.arctan2(np.where(near_Y, dyY, dyX), np.where(near_Y, dxY, dxX))
    out = np.zeros(len(kx))
    for b in np.unique(b_arr):
        m_sh = (b_arr == b)
        m_fs = (fb_fs == b)
        if not np.any(m_fs):
            continue
        pf = phi_fs[m_fs]
        gf = g_fs[m_fs]
        ord_p = np.argsort(pf)
        pf, gf = pf[ord_p], gf[ord_p]
        out[m_sh] = D0 * np.interp(
            phi_q[m_sh],
            np.concatenate([pf - 2 * np.pi, pf, pf + 2 * np.pi]),
            np.concatenate([gf, gf, gf]),
        )
    return out


def compute_anisotropic_bcs_dos(fw_fs, g_fs, D0, w_dos, eta_dos=0.0008):
    D_fs = D0 * g_fs
    w_norm = fw_fs / np.sum(fw_fs)
    z = w_dos[:, None] + 1j * eta_dos
    return np.sum(w_norm[None, :] * np.real(np.abs(z) / np.sqrt(z ** 2 - D_fs[None, :] ** 2 + 0j)), axis=1)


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
    print("=" * 80)
    print("PC-000446 (PC-446) REVISION 1 VERIFICATION SUITE")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # MODULE 1: EXACT HAMILTONIANS, SOC ALGEBRA, 10x10 BCS IDENTITY, & LIFSHITZ
    # -------------------------------------------------------------------------
    print("\n[Module 1] Exact Hamiltonians, l=2 SOC Algebra, 10x10 Identities, & Lifshitz Transition")
    for name, fn, basis in [
        ("Graser2010_Ba122(mu=-0.28)", lambda x, y: H_graser_ba122(x, y, 0.0, -0.28), "graser"),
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
        Uq = np.block([[np.zeros((5, 5)), Pz], [Pz, np.zeros((5, 5))]])
        Hp = H10_kramers_plus(fn, 0.37, 0.81, 0.04, basis)
        Hm = H10_kramers_plus(fn, -0.37, -0.81, 0.04, basis)
        Hq = H10_kramers_plus(fn, 0.37 + np.pi, 0.81 + np.pi, 0.04, basis)
        uinv_err = float(np.max(np.abs(Uinv @ Hm @ Uinv - Hp)))
        uq_err = float(np.max(np.abs(Uq @ Hp.conj() @ Uq.T - Hq)))
        ev0 = np.linalg.eigvalsh(Hp)
        c4_err = float(np.max(np.abs(ev0 - np.linalg.eigvalsh(H10_kramers_plus(fn, -0.81, 0.37, 0.04, basis)))))
        c2_err = float(np.max(np.abs(ev0 - np.linalg.eigvalsh(H10_kramers_plus(fn, 0.37, -0.81, 0.04, basis)))))
        assert uinv_err < 1e-14 and uq_err < 1e-14 and c4_err < 1e-14 and c2_err < 1e-14
        print(f"  {name:26s}: TR={tr_err:.1e}, Uinv={uinv_err:.1e}, Uq={uq_err:.1e}, C4={c4_err:.1e}, C2x={c2_err:.1e} [PASS]")

    # Verify exact 10x10 vs 5x5 BCS chi0 equivalence at lam_soc=0 for d(B1g)
    H_fe60 = lambda x, y: H_fese_wannier_2d(x, y, mu=0.060)
    sqZ_kr = np.array([0.4273, 0.8000, 0.9826, 0.9826, 0.7000])
    sh5_t = prepare_fine_q_shell_5x5(H_fe60, Nk=60, q_frac=(1.0, 1.0), E_win=0.14)
    sh10_t = prepare_fine_qpi_shell_10x10(H_fe60, lam_soc=0.0, Nk=60, E_win=0.14)
    w_t = np.array([0.010, 0.025, 0.035])
    D1_5t = 0.014 * 0.5 * (np.cos(sh5_t["k1x"]) - np.cos(sh5_t["k1y"]))
    D2_5t = 0.014 * 0.5 * (np.cos(sh5_t["k2x"]) - np.cos(sh5_t["k2y"]))
    wt1 = np.sum(np.abs(sh10_t["u0q_s"]) ** 2, axis=1) - np.sum(np.abs(sh10_t["u1q_s"]) ** 2, axis=1)
    wt2 = np.sum(np.abs(sh10_t["u0_s"]) ** 2, axis=1) - np.sum(np.abs(sh10_t["u1_s"]) ** 2, axis=1)
    D1_10t = 0.014 * 0.5 * (np.cos(sh10_t["k1x"]) - np.cos(sh10_t["k1y"])) * wt1
    D2_10t = 0.014 * 0.5 * (np.cos(sh10_t["k2x"]) - np.cos(sh10_t["k2y"])) * wt2
    c5_t = eval_bcs_chi0_shell_5x5(sh5_t, D1_5t, D2_5t, w_t, 0.001, 0.0012, sqZ_kr)
    c10_t = eval_bcs_chi0_shell_10x10(sh10_t, D1_10t, D2_10t, w_t, 0.001, 0.0012, sqZ_kr)
    bcs_err = float(np.max(np.abs(c10_t - c5_t)))
    assert bcs_err < 1e-13
    print(f"  10x10 vs 5x5 BCS chi0(Q_M, w) at lam_soc=0 for d(B1g): max_err={bcs_err:.2e} [PASS]")

    # Verify Graser (2010) BaFe2As2 Lifshitz transition under rigid chemical-potential shift
    ts = np.linspace(0, 0.8, 81)
    b2_m26 = float(np.max(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.26))[:, 2])) * 1000
    b2_m27 = float(np.max(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.27))[:, 2])) * 1000
    b2_m28 = float(np.max(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.28))[:, 2])) * 1000
    b3_m26 = float(np.min(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.26))[:, 3])) * 1000
    b3_m27 = float(np.min(np.linalg.eigvalsh(H_graser_ba122(np.pi - ts, 0 * ts, 0.0, -0.27))[:, 3])) * 1000
    assert b3_m26 < 0 < b3_m27 and b2_m26 < 0 < b2_m27 and b2_m28 > 10.0
    print(f"  Graser2010 BaFe2As2 rigid-shift Lifshitz: mu=-0.26 (e_min={b3_m26:+.1f} meV, eps_max={b2_m26:+.1f} meV) -> "
          f"mu=-0.27 (e_min={b3_m27:+.1f}, eps_max={b2_m27:+.1f}) -> mu=-0.28 (eps_max={b2_m28:+.1f} meV) [PASS]")

    # -------------------------------------------------------------------------
    # MODULE 2: HOLE-ONLY KFe2As2 MODEL (Rigid-Shifted Graser 2010 BaFe2As2)
    # -------------------------------------------------------------------------
    print("\n[Module 2] Hole-Only KFe2As2 Model (Graser 2010 BaFe2As2, rigid shift mu=-0.28 eV, kz=0)")
    H_k28 = lambda x, y: H_graser_ba122(x, y, 0.0, mu=-0.28)
    chi0_k40 = compute_chi0_full(H_k28, Nk=40, T=0.015)
    chi0_k48 = compute_chi0_full(H_k28, Nk=48, T=0.015)
    fk_k, fb_k, fw_k, fv_k, fvm_k = extract_1fe_fs(H_k28, Nk=160)

    rG_k = np.hypot(fk_k[:, 0], fk_k[:, 1])
    rM_k = np.hypot(((fk_k[:, 0] - np.pi + np.pi) % (2 * np.pi)) - np.pi, ((fk_k[:, 1] - np.pi + np.pi) % (2 * np.pi)) - np.pi)
    pock_k_lbl = np.where(rG_k < 1.45, "Gamma", np.where(rM_k < 1.35, "gamma_M", "eps_XY"))
    ma_k = (pock_k_lbl == "Gamma") & (fb_k == 1)
    mb_k = (pock_k_lbl == "Gamma") & (fb_k == 2)
    mg_k = pock_k_lbl == "gamma_M"
    me_k = pock_k_lbl == "eps_XY"
    wtot_k = float(np.sum(fw_k))
    print(f"  Bare FS DOS fractions (total={wtot_k:.4f}): "
          f"alpha={100*np.sum(fw_k[ma_k])/wtot_k:.1f}%, beta={100*np.sum(fw_k[mb_k])/wtot_k:.1f}%, "
          f"gamma={100*np.sum(fw_k[mg_k])/wtot_k:.1f}%, eps={100*np.sum(fw_k[me_k])/wtot_k:.1f}%")
    for plbl, pmsk in [("alpha", ma_k), ("beta", mb_k), ("gamma", mg_k), ("eps", me_k)]:
        ow = np.sum(fw_k[pmsk, None] * np.abs(fv_k[pmsk]) ** 2, axis=0) / np.sum(fw_k[pmsk])
        print(f"    {plbl:5s} orbital weight: xz+yz={100*(ow[0]+ow[1]):4.1f}%, x2-y2={100*ow[2]:4.1f}%, xy={100*ow[3]:4.1f}%, z2={100*ow[4]:4.1f}%")

    # 2a. Baseline omitting epsilon lobes (reproduces Thomale 2011 / Maiti 2012 B2g d_xy)
    r_noeps_1 = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=1.0, J_over_U=0.25, include_eps=False)
    assert r_noeps_1["top"][0]["irrep"] == "B2g(dxy)" and r_noeps_1["top"][0]["par"] > 0.99
    print(f"  2a. No-eps baseline (Z_xy=1.0): #1={r_noeps_1['top'][0]['irrep']}({r_noeps_1['top'][0]['lam']:.4f}) "
          f"#2={r_noeps_1['top'][1]['irrep']}({r_noeps_1['top'][1]['lam']:.4f}) Q={r_noeps_1['q_peak']}")

    # 2b. Fine Z_xy scan with ZERO eps boost (boost=1.0) on BOTH Nk=40 and Nk=48 (Reviewer Point 3!)
    print("  2b. Bare (boost=1.0) fine Z_xy scan (J/U=0.25, alpha_S=0.90) on Nk=40 and Nk=48:")
    g_caches_40 = {}
    k_saved_modes = {}
    for Z_xy in [1.00, 0.96, 0.94, 0.92, 0.90, 0.88, 0.85, 0.82, 0.80, 0.70, 0.60, 0.50, 0.40, 0.20]:
        r40 = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=Z_xy, J_over_U=0.25, alpha_target=0.90)
        t0_, t1_, t2_ = r40["top"][0], r40["top"][1], r40["top"][2]
        assert t0_["par"] > 0.99
        if Z_xy in (1.00, 0.90, 0.80, 0.60, 0.40):
            g_caches_40[Z_xy] = r40["G_cache"]
        if Z_xy == 0.90:
            k_saved_modes["Z90_bare"] = (r40, np.array([1.0, 1.0, 1.0, np.sqrt(0.90), 1.0]))
            assert t0_["irrep"] == "s_pm(GM)" and t1_["irrep"] == "B1g(dx2-y2)" and t0_["lam"] > t1_["lam"]
        if Z_xy == 1.00:
            assert t0_["irrep"] == "B2g(dxy)"
        if Z_xy == 0.60:
            assert t0_["irrep"] == "B1g(dx2-y2)" and t1_["irrep"] == "s_pm(GM)"
        print(f"    Nk=40 Z_xy={Z_xy:.2f} (Q={str(r40['q_peak']):12s}): "
              f"#1={t0_['irrep']:11s}({t0_['lam']:.4f}, TAR={t0_['tar']:.2f}, a={t0_['a']:+.2f}, b={t0_['b']:+.2f}, g={t0_['g']:+.2f}, e={t0_['e']:+.2f}) "
              f"#2={t1_['irrep']:11s}({t1_['lam']:.4f}) #3={t2_['irrep']:11s}({t2_['lam']:.4f})")

    for Z_xy in [1.00, 0.94, 0.92, 0.90, 0.88, 0.85, 0.80, 0.60, 0.40]:
        r48 = solve_kfe2as2(chi0_k48, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=Z_xy, J_over_U=0.25, alpha_target=0.90)
        t0_, t1_ = r48["top"][0], r48["top"][1]
        if Z_xy == 0.90:
            assert t0_["irrep"] == "s_pm(GM)" and t1_["irrep"] == "B1g(dx2-y2)" and t0_["lam"] > t1_["lam"]
        if Z_xy == 0.60:
            assert t0_["irrep"] == "B1g(dx2-y2)"
        print(f"    Nk=48 Z_xy={Z_xy:.2f} (Q={str(r48['q_peak']):12s}): "
              f"#1={t0_['irrep']:11s}({t0_['lam']:.4f}) #2={t1_['irrep']:11s}({t1_['lam']:.4f})")

    # 2c. Consistent 5-orbital OS-RPA varying (Z_xy, Z_x2y2) in BOTH chi0 and vertex (ZERO FS-only boost)
    print("  2c. Consistent 5-orbital OS-RPA (Z_xy, Z_x2y2) in chi0 & vertex (zero FS-only boost):")
    for Nk_lbl, c0_use in [("Nk=40", chi0_k40), ("Nk=48", chi0_k48)]:
        for Z_xy, Z_x2y2 in [(0.70, 0.60), (0.55, 0.60), (0.40, 0.60)]:
            r_c = solve_kfe2as2(c0_use, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=Z_xy, Z_x2y2=Z_x2y2,
                                J_over_U=0.25, alpha_target=0.90)
            t0_, t1_ = r_c["top"][0], r_c["top"][1]
            assert t0_["irrep"] == "s_pm(GM)" and t1_["irrep"] == "B1g(dx2-y2)"
            if Nk_lbl == "Nk=40" and Z_xy == 0.55:
                k_saved_modes["Z55_Zx260_bare"] = (r_c, np.array([1.0, 1.0, np.sqrt(0.60), np.sqrt(0.55), 1.0]))
            print(f"    {Nk_lbl} Z_xy={Z_xy:.2f}, Z_x2y2={Z_x2y2:.2f}: "
                  f"#1={t0_['irrep']:11s}({t0_['lam']:.4f}, TAR={t0_['tar']:.2f}, a={t0_['a']:+.2f}, b={t0_['b']:+.2f}, g={t0_['g']:+.2f}, e={t0_['e']:+.2f}) "
                  f"#2={t1_['irrep']:11s}({t1_['lam']:.4f})")

    # 2d. Phenomenological FS-only weight sensitivity tests (explicitly labeled as FS-only assumptions)
    print("  2d. Phenomenological FS-only DOS assumptions (chi0 & vertex unchanged):")
    for boost in [2.0, 4.0]:
        for Z_xy in [1.00, 0.60, 0.40]:
            r_b = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=Z_xy, J_over_U=0.25,
                                eps_dos_boost=boost, G_cache=g_caches_40[Z_xy])
            t0_, t1_ = r_b["top"][0], r_b["top"][1]
            if boost == 4.0 and Z_xy == 0.60:
                k_saved_modes["Z60_b4"] = (r_b, np.array([1.0, 1.0, 1.0, np.sqrt(0.60), 1.0]))
                assert t0_["irrep"] == "s_pm(GM)" and t0_["a"] * t0_["e"] < 0 and abs(t0_["g"]) < 0.05
            print(f"    eps-only boost={boost:.1f} Z_xy={Z_xy:.2f}: "
                  f"#1={t0_['irrep']:11s}({t0_['lam']:.4f}, TAR={t0_['tar']:.2f}, a={t0_['a']:+.2f}, b={t0_['b']:+.2f}, g={t0_['g']:+.2f}, e={t0_['e']:+.2f}) "
                  f"#2={t1_['irrep']:11s}({t1_['lam']:.4f})")

    # All-band Wu et al. (2024) Table S1 experimental Sommerfeld fractions (a:7.9%, b:15.0%, g:31.8%, e:45.3%)
    # and relative m*/m_b factors (a:1.00, b:1.05, g:1.87, e:2.04)
    fw_wu_exp = fw_k.copy()
    for msk, frac in [(ma_k, 8.7 / 109.6), (mb_k, 16.4 / 109.6), (mg_k, 34.9 / 109.6), (me_k, 49.6 / 109.6)]:
        fw_wu_exp[msk] *= (frac * wtot_k) / np.sum(fw_k[msk])
    fw_wu_rel = fw_k.copy()
    for msk, mult in [(ma_k, 1.0), (mb_k, 1.05), (mg_k, 1.87), (me_k, 2.04)]:
        fw_wu_rel[msk] *= mult
    fw_wu_rel *= wtot_k / np.sum(fw_wu_rel)
    for lbl_w, fw_u in [("Wu-all-Sommerfeld", fw_wu_exp), ("Wu-all-rel-m*", fw_wu_rel)]:
        for Z_xy in [1.00, 0.80, 0.60, 0.40]:
            r_w = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=Z_xy, J_over_U=0.25,
                                fw_override=fw_u, G_cache=g_caches_40[Z_xy])
            t0_, t1_ = r_w["top"][0], r_w["top"][1]
            print(f"    {lbl_w:17s} Z_xy={Z_xy:.2f}: "
                  f"#1={t0_['irrep']:11s}({t0_['lam']:.4f}, a={t0_['a']:+.2f}, b={t0_['b']:+.2f}, g={t0_['g']:+.2f}, e={t0_['e']:+.2f}) "
                  f"#2={t1_['irrep']:11s}({t1_['lam']:.4f})")

    # Grid convergence check Nk=32 vs Nk=40 vs Nk=48 at Z_xy=0.60, boost=4.0
    chi0_k32 = compute_chi0_full(H_k28, Nk=32, T=0.015)
    r_k32 = solve_kfe2as2(chi0_k32, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=0.60, J_over_U=0.25, eps_dos_boost=4.0)
    r_k40_b4 = k_saved_modes["Z60_b4"][0]
    r_k48_b4 = solve_kfe2as2(chi0_k48, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=0.60, J_over_U=0.25, eps_dos_boost=4.0)
    conv_32_40 = abs(r_k32["top"][0]["lam"] - r_k40_b4["top"][0]["lam"]) / r_k40_b4["top"][0]["lam"]
    conv_40_48 = abs(r_k48_b4["top"][0]["lam"] - r_k40_b4["top"][0]["lam"]) / r_k48_b4["top"][0]["lam"]
    assert conv_32_40 < 0.02 and conv_40_48 < 0.01
    print(f"    Nk convergence (Z_xy=0.60, boost=4.0): Nk=32 ({r_k32['top'][0]['lam']:.4f}) vs "
          f"Nk=40 ({r_k40_b4['top'][0]['lam']:.4f}, diff={conv_32_40*100:.2f}%) vs "
          f"Nk=48 ({r_k48_b4['top'][0]['lam']:.4f}, diff={conv_40_48*100:.2f}%) [PASS]")

    # 2e. KFe2As2 channel-resolved quadrupole fluctuations (Z_xy=0.50, alpha_S=0.88)
    print("  2e. KFe2As2 quadrupole fluctuations (Z_xy=0.50, aS=0.88, bare boost=1.0):")
    q1 = np.zeros(25); q1[0 * 5 + 0] = 1.0; q1[1 * 5 + 1] = -1.0  # B1g
    q2 = np.zeros(25); q2[0 * 5 + 1] = 1.0; q2[1 * 5 + 0] = 1.0   # B2g
    q3 = np.zeros(25); q3[0 * 5 + 3] = 1.0; q3[3 * 5 + 0] = 1.0   # Eg1
    q4 = np.zeros(25); q4[1 * 5 + 3] = 1.0; q4[3 * 5 + 1] = 1.0   # Eg2
    P_k_all = np.outer(q1, q1) + np.outer(q2, q2) + np.outer(q3, q3) + np.outer(q4, q4)
    for lbl_q, Uc_d in [
        ("bare g=0", None),
        ("B1g g=0.45", -2.0 * 0.45 * np.outer(q1, q1)),
        ("B2g g=0.45", -2.0 * 0.45 * np.outer(q2, q2)),
        ("Eg  g=0.65", -2.0 * 0.65 * (np.outer(q3, q3) + np.outer(q4, q4))),
        ("ALL g=0.48", -2.0 * 0.48 * P_k_all),
    ]:
        rq = solve_kfe2as2(chi0_k40, fk_k, fb_k, fw_k, fv_k, fvm_k, Z_xy=0.50, J_over_U=0.25,
                           alpha_target=0.88, Uc_delta=Uc_d)
        t0_, t1_ = rq["top"][0], rq["top"][1]
        assert t0_["irrep"] == "B1g(dx2-y2)" and t1_["irrep"] == "s_pm(GM)" and rq["rq_spp"] < 0
        print(f"    {lbl_q:10s}: aC={rq['alpha_C']:.3f} | #1={t0_['irrep']}({t0_['lam']:.4f}) "
              f"#2={t1_['irrep']}({t1_['lam']:.4f}) | RQ(s++)={rq['rq_spp']:+.4f}")

    # -------------------------------------------------------------------------
    # MODULE 3: ELECTRON-ONLY FeSe (Wannier90 & EK09) + CORRECTED ORBITAL AUDIT
    # -------------------------------------------------------------------------
    print("\n[Module 3] Electron-Only FeSe: Benchmark, HWHM, Synergy, & Corrected Orbital-Fluctuation Audit")
    chi0_fe40 = compute_chi0_full(H_fe60, Nk=40, T=0.010)
    sqZ_uni = np.ones(5)

    # 3a. Kreisel 2017 benchmark & direct Matsubara spin-fluctuation HWHM
    rpa_kr = compute_rpa_vertices(chi0_fe40, sqZ_kr, alpha_target=0.90, J_over_U=0.10)
    diag5 = [a * 5 + a for a in range(5)]
    sqZ2_k = np.outer(sqZ_kr, sqZ_kr).reshape(25)
    chi0_pi = float(0.5 * np.sum((chi0_fe40[20, 20] * np.outer(sqZ2_k, sqZ2_k))[np.ix_(diag5, diag5)]).real)
    hwhm = compute_matsubara_hwhm(H_fe60, sqZ_kr, alpha_target=0.90, J_over_U=0.10, Nk=40, T=0.010)
    assert 1.8 < chi0_pi < 2.1 and 115.0 < hwhm["(pi,pi)"][1] < 135.0 and 160.0 < hwhm["(pi,0)"][1] < 180.0
    print(f"  3a. Kreisel 2017 benchmark (W90 mu=+60 meV, KreiselZ): chi0_tilde(pi,pi)={chi0_pi:.3f}, "
          f"chi_RPA(pi,pi)={hwhm['(pi,pi)'][0]:.2f}, U(aS=0.90)={rpa_kr['U']:.4f} eV")
    print(f"      Matsubara spin-fluctuation HWHM: Q=(pi,pi)={hwhm['(pi,pi)'][1]:.1f} meV, "
          f"Q=(pi,0)={hwhm['(pi,0)'][1]:.1f} meV (anchors Lambda_sf=150 meV) [PASS]")

    # 3b. Pure 2-Fe SOC alone (FS-only, no incipient band): W90 & bare DFT EK09
    r_fs_0 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.0, alpha_target=0.90, J_over_U=0.10, include_inc=False)
    r_fs_20 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=False)
    assert r_fs_0["g_cross"] == [] and r_fs_20["g_cross"] == []
    assert r_fs_0["top"][0]["irrep"] == "d(B1g)" and r_fs_20["top"][0]["irrep"] == "d(B1g)"
    assert r_fs_20["top"][0]["par"] > 0.99 and r_fs_20["top"][0]["lam"] > 1.5 * r_fs_20["top"][1]["lam"]
    print(f"  3b. FS-only + SOC (W90 KreiselZ, G_cross=[]): lam=0 d={r_fs_0['top'][0]['lam']:.4f} | "
          f"lam=20 meV #1={r_fs_20['top'][0]['irrep']}({r_fs_20['top'][0]['lam']:.4f}) vs #2={r_fs_20['top'][1]['irrep']}({r_fs_20['top'][1]['lam']:.4f}) [PASS]")

    H_ek28 = lambda x, y: H_eschrig_fese_5orb(x, y, mu=0.28)
    ek_e0 = np.linalg.eigvalsh(H10_kramers_plus(H_ek28, 0.0, 0.0, lam_soc=0.0, basis="fese"))
    ek_e80 = np.linalg.eigvalsh(H10_kramers_plus(H_ek28, 0.0, 0.0, lam_soc=0.080, basis="fese"))
    eh_ek0 = float(np.max(ek_e0[ek_e0 < 0])) * 1000.0
    eh_ek80 = float(np.max(ek_e80[ek_e80 < 0])) * 1000.0
    chi0_ek32 = compute_chi0_full(H_ek28, Nk=32, T=0.015)
    r_ek0 = solve_fese_2fe_soc(H_ek28, chi0_ek32, sqZ_uni, lam_soc=0.0, alpha_target=0.90, J_over_U=0.25, include_inc=False)
    r_ek80 = solve_fese_2fe_soc(H_ek28, chi0_ek32, sqZ_uni, lam_soc=0.080, alpha_target=0.90, J_over_U=0.25, include_inc=False)
    assert r_ek80["g_cross"] == [] and r_ek80["top"][0]["irrep"] == "d(B1g)" and r_ek80["trip_fs"] > 0.20
    print(f"      Bare DFT EK09 (mu=+280 meV, Eh_Gamma={eh_ek0:+.1f}->{eh_ek80:+.1f} meV, Z=1, G_cross=[]): lam=0 d={r_ek0['top'][0]['lam']:.4f} -> "
          f"lam=80 meV d={r_ek80['top'][0]['lam']:.4f} (suppressed {(1 - r_ek80['top'][0]['lam']/r_ek0['top'][0]['lam'])*100:.1f}%, "
          f"trip={r_ek80['trip_fs']:.3f}) [PASS]")

    # 3c. Three-way synergy ablation, SOC threshold, cutoff/triplet/J/U/grid checks
    r_z1_inc = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_uni, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20)
    r_kr_0 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.0, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20)
    r_kr_8 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.008, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20)
    r_kr_20 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20)
    r_kr_20_notrip = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20, include_triplet=False)
    r_kr_20_ph = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=20, g_ph_fwd=0.6)
    r_kr_20_j14 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.14, include_inc=True, Nk_inc=20)
    r_kr_20_j18 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.18, include_inc=True, Nk_inc=20)
    r_kr_20_j25 = solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.25, include_inc=True, Nk_inc=20)

    assert r_z1_inc["top"][0]["irrep"] == "d(B1g)" and r_z1_inc["top"][0]["lam"] > 5.0 * r_z1_inc["top"][1]["lam"]
    assert r_kr_0["top"][0]["irrep"] == "d(B1g)" and r_kr_0["top"][1]["irrep"] == "ba_s_pm"
    assert r_kr_8["top"][0]["irrep"] == "ba_s_pm" and r_kr_20["top"][0]["irrep"] == "ba_s_pm"
    assert r_kr_20["g_cross"] == [] and r_kr_20["E_h_top"] < -0.040
    assert r_kr_20["top"][0]["lam"] > 1.10 * r_kr_20["top"][1]["lam"] and r_kr_20["top"][0]["e2_range"][1] < -0.25
    assert r_kr_20_ph["top"][0]["irrep"] == "ba_s_pm" and r_kr_20_ph["top"][0]["lam"] > r_kr_20["top"][0]["lam"]
    assert r_kr_20_j14["top"][0]["irrep"] == "ba_s_pm" and r_kr_20_j18["top"][0]["irrep"] == "d(B1g)" and r_kr_20_j25["top"][0]["irrep"] == "d(B1g)"
    print(f"  3c. Three-way synergy ablation (W90 mu=+60 meV, Lsf=0.15 eV, G_cross=[]):")
    print(f"      (i)   Z=1 + SOC(20) + inc : #1={r_z1_inc['top'][0]['irrep']}({r_z1_inc['top'][0]['lam']:.4f}) vs #2={r_z1_inc['top'][1]['irrep']}({r_z1_inc['top'][1]['lam']:.4f})")
    print(f"      (ii)  KrZ + SOC(0)  + inc : #1={r_kr_0['top'][0]['irrep']}({r_kr_0['top'][0]['lam']:.4f}, Eh={r_kr_0['E_h_top']*1000:.1f} meV) vs #2={r_kr_0['top'][1]['irrep']}({r_kr_0['top'][1]['lam']:.4f})")
    print(f"      (iii) KrZ + SOC(8)  + inc : #1={r_kr_8['top'][0]['irrep']}({r_kr_8['top'][0]['lam']:.4f}, Eh={r_kr_8['E_h_top']*1000:.1f} meV) vs #2={r_kr_8['top'][1]['irrep']}({r_kr_8['top'][1]['lam']:.4f})")
    t_ba, t_d = r_kr_20["top"][0], r_kr_20["top"][1]
    print(f"      (iv)  KrZ + SOC(20) + inc : #1={t_ba['irrep']}({t_ba['lam']:.4f}, Eh={r_kr_20['E_h_top']*1000:.1f} meV, "
          f"e1={t_ba['m_e1']:+.2f} {tuple(round(x,2) for x in t_ba['e1_range'])}, "
          f"e2={t_ba['m_e2']:+.2f} {tuple(round(x,2) for x in t_ba['e2_range'])}, inc={t_ba['m_inc']:+.2f}, TAR={t_ba['tar']:.2f}, RMS={t_ba['rms']:.3f}) "
          f"vs #2={t_d['irrep']}({t_d['lam']:.4f}, RMS={t_d['rms']:.3f})")
    print(f"      (v)   No triplet (SOC=20) : #1={r_kr_20_notrip['top'][0]['irrep']}({r_kr_20_notrip['top'][0]['lam']:.4f}) vs #2={r_kr_20_notrip['top'][1]['irrep']}({r_kr_20_notrip['top'][1]['lam']:.4f})")
    print(f"      (vi)  + fwd phonon (0.6)  : #1={r_kr_20_ph['top'][0]['irrep']}({r_kr_20_ph['top'][0]['lam']:.4f}) vs #2={r_kr_20_ph['top'][1]['irrep']}({r_kr_20_ph['top'][1]['lam']:.4f})")
    print(f"      (vii) J/U scan (SOC=20)   : J/U=0.14 {r_kr_20_j14['top'][0]['irrep']}({r_kr_20_j14['top'][0]['lam']:.4f} vs {r_kr_20_j14['top'][1]['lam']:.4f}) | "
          f"J/U=0.18 {r_kr_20_j18['top'][0]['irrep']}({r_kr_20_j18['top'][0]['lam']:.4f} vs {r_kr_20_j18['top'][1]['lam']:.4f}) | "
          f"J/U=0.25 {r_kr_20_j25['top'][0]['irrep']}({r_kr_20_j25['top'][0]['lam']:.4f} vs {r_kr_20_j25['top'][1]['lam']:.4f})")

    # Cutoff robustness & Nk grid convergence (directly verified inside verify.py!)
    cut_strs = []
    for Lsf in [0.10, 0.12, 0.15, 0.18]:
        rc = r_kr_20 if Lsf == 0.15 else solve_fese_2fe_soc(H_fe60, chi0_fe40, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Lambda_sf=Lsf, Nk_inc=20)
        assert rc["top"][0]["irrep"] == "ba_s_pm"
        cut_strs.append(f"Lsf={Lsf:.2f}: {rc['top'][0]['lam']:.4f} vs {rc['top'][1]['lam']:.4f}")
    print("      Cutoff check: " + " | ".join(cut_strs))
    chi0_fe48 = compute_chi0_full(H_fe60, Nk=48, T=0.010)
    r_fe48 = solve_fese_2fe_soc(H_fe60, chi0_fe48, sqZ_kr, lam_soc=0.020, alpha_target=0.90, J_over_U=0.10, include_inc=True, Nk_inc=24)
    assert r_fe48["top"][0]["irrep"] == "ba_s_pm"
    rat40 = r_kr_20["top"][0]["lam"] / r_kr_20["top"][1]["lam"]
    rat48 = r_fe48["top"][0]["lam"] / r_fe48["top"][1]["lam"]
    print(f"      Grid convergence (Nk_chi,Nk_inc): (40,20) {r_kr_20['top'][0]['lam']:.4f} vs {r_kr_20['top'][1]['lam']:.4f} (ratio={rat40:.3f}) | "
          f"(48,24) {r_fe48['top'][0]['lam']:.4f} vs {r_fe48['top'][1]['lam']:.4f} (ratio={rat48:.3f}) [PASS]")

    # 3d. CORRECTED channel-resolved orbital-fluctuation audit on W90 FeSe (Reviewer Point 1!)
    print("  3d. Corrected channel-resolved orbital-fluctuation audit on W90 FeSe (Z=1, aS=0.88, J/U=0.10):")
    v_b1g = np.zeros(25); v_b1g[2 * 5 + 2] = 1.0; v_b1g[3 * 5 + 3] = -1.0  # n_xz - n_yz (orbital-diagonal!)
    v_b2g = np.zeros(25); v_b2g[2 * 5 + 3] = 1.0; v_b2g[3 * 5 + 2] = 1.0   # d_xz^+ d_yz + h.c. (orbital-off-diagonal!)
    P_eg = np.zeros((25, 25))
    for o in (2, 3):
        ve = np.zeros(25); ve[0 * 5 + o] = 1 / np.sqrt(2); ve[o * 5 + 0] = 1 / np.sqrt(2)
        P_eg += np.outer(ve, ve)
    P_fe_all = np.outer(v_b1g, v_b1g) + np.outer(v_b2g, v_b2g) + P_eg

    fk_f, fb_f, fw_f, fv_f, fvm_f = extract_1fe_fs(H_fe60, Nk=160)
    Nfs_f = len(fk_f)
    dx_f = ((fk_f[:, 0] - np.pi + np.pi) % (2 * np.pi)) - np.pi
    isX_f = (dx_f ** 2 + fk_f[:, 1] ** 2) < (fk_f[:, 0] ** 2 + (((fk_f[:, 1] - np.pi + np.pi) % (2 * np.pi)) - np.pi) ** 2)
    c4_f, my_f = np.zeros(Nfs_f, int), np.zeros(Nfs_f, int)
    for i in range(Nfs_f):
        dx = ((fk_f[:, 0] + fk_f[i, 1] + np.pi) % (2 * np.pi)) - np.pi
        dy = ((fk_f[:, 1] - fk_f[i, 0] + np.pi) % (2 * np.pi)) - np.pi
        c4_f[i] = int(np.argmin(dx ** 2 + dy ** 2))
        dx2 = ((fk_f[:, 0] - fk_f[i, 0] + np.pi) % (2 * np.pi)) - np.pi
        dy2 = ((fk_f[:, 1] + fk_f[i, 1] + np.pi) % (2 * np.pi)) - np.pi
        my_f[i] = int(np.argmin(dx2 ** 2 + dy2 ** 2))
    Vin_fp = (fv_f[:, :, None] * fvm_f[:, None, :]).reshape(Nfs_f, 25)
    Vin_fm = (fvm_f[:, :, None] * fv_f[:, None, :]).reshape(Nfs_f, 25)
    Vout_f = np.conj(Vin_fp)
    sw_f = np.sqrt(fw_f)
    u_spp_f = sw_f / np.linalg.norm(sw_f)
    u_d_f = (np.where(isX_f, 1.0, -1.0) * sw_f) / np.linalg.norm(sw_f)

    def eval_fe_orb(label, Uc_d, Gpp_ref=None):
        rpa = compute_rpa_vertices(chi0_fe40, sqZ_uni, alpha_target=0.88, J_over_U=0.10, Uc_delta=Uc_d)
        Gpp = rpa["Gam_s_pp"]
        G = np.zeros((Nfs_f, Nfs_f))
        for i in range(Nfs_f):
            vG = Vout_f[i] @ Gpp
            gm = interp_3d_grid(vG, fk_f[i, 0] - fk_f[:, 0], fk_f[i, 1] - fk_f[:, 1], 40)
            gp = interp_3d_grid(vG, fk_f[i, 0] + fk_f[:, 0], fk_f[i, 1] + fk_f[:, 1], 40)
            G[i] = 0.5 * np.real(np.sum(gm * Vin_fp, axis=1) + np.sum(gp * Vin_fm, axis=1))
        M = -(sw_f[:, None] * G * sw_f[None, :]); M = 0.5 * (M + M.T)
        rq_spp = float(u_spp_f @ M @ u_spp_f)
        rq_d = float(u_d_f @ M @ u_d_f)
        ev, vc = np.linalg.eigh(M); ord_e = np.argsort(ev)[::-1]; ev, vc = ev[ord_e], vc[:, ord_e]
        best = {}
        for m in range(len(ev)):
            g = vc[:, m] / sw_f; g /= np.max(np.abs(g))
            rp, rm = np.sum(fw_f * (g - g[c4_f]) ** 2), np.sum(fw_f * (g + g[c4_f]) ** 2)
            c4 = (rm - rp) / (rm + rp + 1e-15)
            mp, mm = np.sum(fw_f * (g - g[my_f]) ** 2), np.sum(fw_f * (g + g[my_f]) ** 2)
            my = (mm - mp) / (mm + mp + 1e-15)
            ir = "A1g" if (c4 > 0.5 and my > 0.5) else ("B1g" if (c4 < -0.5 and my > 0.5) else "other")
            if ir not in best:
                if np.mean(g[isX_f]) < 0:
                    g = -g
                best[ir] = (float(ev[m]), float(np.min(g)), float(np.max(g)))
        vinfo = ""
        d_inter_pair = 0.0
        if Gpp_ref is not None:
            diff = (Gpp - Gpp_ref).real
            # Composite pp indices in fese basis [0:xy, 1:x2-y2, 2:xz, 3:yz, 4:z2]:
            # (xz,xz)=12, (yz,yz)=18, (xz,yz)=13
            d_intra = float(np.max(np.abs(diff[:, :, 12, 12])))
            d_inter_pair = float(np.max(np.abs(diff[:, :, 12, 18])))
            d_inter_orb = float(np.max(np.abs(diff[:, :, 13, 13])))
            qpi_pair = float(diff[20, 20, 12, 18])
            q0_intra = float(diff[0, 0, 12, 12])
            q0_iorb = float(diff[0, 0, 13, 13])
            vinfo = (f" | max|dG|: intra={d_intra:.3f}(q0={q0_intra:+.3f}), "
                     f"(xz,xz;yz,yz)={d_inter_pair:.2e}(qpi={qpi_pair:+.2f}), "
                     f"(xz,yz;xz,yz)={d_inter_orb:.3f}(q0={q0_iorb:+.3f})")
        lead_ir = "B1g" if best["B1g"][0] >= best["A1g"][0] else "A1g"
        print(f"    {label:14s}: aC={rpa['alpha_C']:.3f} qC={str(rpa['q_peak_c']):12s} | "
              f"lead={lead_ir} | B1g={best['B1g'][0]:+.4f} A1g={best['A1g'][0]:+.4f} "
              f"(A1g_rng=[{best['A1g'][1]:+.2f},{best['A1g'][2]:+.2f}]) | "
              f"RQ(s++)={rq_spp:+.4f} RQ(d)={rq_d:+.4f}{vinfo}")
        return {"Gpp": Gpp, "aC": rpa["alpha_C"], "B1g": best["B1g"][0], "A1g": best["A1g"][0],
                "A1g_rng": (best["A1g"][1], best["A1g"][2]), "rq_spp": rq_spp, "rq_d": rq_d,
                "d_inter_pair": d_inter_pair}

    o0 = eval_fe_orb("bare g=0", None)
    ob10 = eval_fe_orb("B1g g=0.10", -2.0 * 0.10 * np.outer(v_b1g, v_b1g), o0["Gpp"])
    ob15 = eval_fe_orb("B1g g=0.15", -2.0 * 0.15 * np.outer(v_b1g, v_b1g), o0["Gpp"])
    ob155 = eval_fe_orb("B1g g=0.155", -2.0 * 0.155 * np.outer(v_b1g, v_b1g), o0["Gpp"])
    oe20 = eval_fe_orb("Eg  g=0.20", -2.0 * 0.20 * P_eg, o0["Gpp"])
    oe21 = eval_fe_orb("Eg  g=0.21", -2.0 * 0.21 * P_eg, o0["Gpp"])
    ob2g14 = eval_fe_orb("B2g g=0.14", -2.0 * 0.14 * np.outer(v_b2g, v_b2g), o0["Gpp"])
    ob2g15 = eval_fe_orb("B2g g=0.15", -2.0 * 0.15 * np.outer(v_b2g, v_b2g), o0["Gpp"])
    oall14 = eval_fe_orb("ALL g=0.14", -2.0 * 0.14 * P_fe_all, o0["Gpp"])
    oall15 = eval_fe_orb("ALL g=0.15", -2.0 * 0.15 * P_fe_all, o0["Gpp"])

    # Assertions verifying Reviewer Point 1 corrections:
    assert ob15["d_inter_pair"] < 4e-6  # (yz,yz)->(xz,xz) unchanged by orbital-diagonal n_xz - n_yz!
    assert ob15["rq_spp"] > o0["rq_spp"] + 0.10  # RQ(s++) goes UP (-0.366 -> -0.257), more than RQ(d)!
    assert (ob15["rq_spp"] - o0["rq_spp"]) > (ob15["rq_d"] - o0["rq_d"])
    assert ob15["B1g"] > ob15["A1g"] and ob155["B1g"] > ob155["A1g"]  # d still leads up to aC=0.996
    assert oe20["B1g"] > 3.5 * o0["B1g"] and oe21["A1g_rng"][0] > 0.5  # Eg boosts d & raises nodeless s++
    assert ob2g15["A1g"] > ob2g15["B1g"] and oall15["A1g"] > oall15["B1g"]  # Off-diagonal B2g flips to A1g!
    print("    Orbital-fluctuation index selection rule & Rayleigh quotient assertions [PASS]")

    # -------------------------------------------------------------------------
    # MODULE 4: RECOMPUTED INS & HLOBIL STS USING ACTUAL GAP EIGENVECTORS
    # -------------------------------------------------------------------------
    print("\n[Module 4] Dynamical BCS-RPA INS & Hlobil Inelastic STS Using ACTUAL Computed Eigenvectors")

    # 4a & 4b. Electron-only FeSe: Exact 10x10 SOC(20) BCS-RPA INS & actual-DOS Hlobil STS
    D0_fe, T_fe, eta_fe = 0.014, 0.0010, 0.0012
    w_fe = np.linspace(0.002, 0.048, 47)
    sub_fe = w_fe < 2 * D0_fe
    w_dos_fe = np.linspace(-0.080, 0.080, 321)
    V_g = np.linspace(0.0, 0.056, 113)
    sub3 = (V_g >= 0.020) & (V_g <= 0.041)

    g_ba_act = r_kr_20["top"][0]["vec_fs"]
    g_d_act = r_kr_20["top"][1]["vec_fs"]
    rms_ba = r_kr_20["top"][0]["rms"]
    rms_d = r_kr_20["top"][1]["rms"]
    g_spp_fe = np.ones_like(g_ba_act)
    phi_fe, fb_fe, fw_fe = r_kr_20["phi"], r_kr_20["fb"], r_kr_20["fw"]

    print("  4a-4b. Electron-only FeSe exact 10x10 SOC(20) INS at Q_M=(pi,pi) & actual-DOS Hlobil STS:")
    fe_subwt_check = {}
    for Nk_fe in [160, 240]:
        sh10 = prepare_fine_qpi_shell_10x10(H_fe60, lam_soc=0.020, Nk=Nk_fe, E_win=0.14)
        Z0 = np.zeros(sh10["Ns"])
        c0_0 = eval_bcs_chi0_shell_10x10(sh10, Z0, Z0, [0.0], 0.010, 1e-4, sqZ_kr)[0]
        Us1_f, _ = build_Us_Uc(1.0, 0.10)
        e0_fe = float(np.max(np.linalg.eigvals(Us1_f @ c0_0).real))
        U_cons_fe = r_kr_20["U"]
        aS_loc_fe = U_cons_fe * e0_fe
        U_95_fe = 0.95 / e0_fe

        # Precompute chi0_w for actual eigenvectors & assumed uniform s_++
        c_N_fe = eval_bcs_chi0_shell_10x10(sh10, Z0, Z0, w_fe, T_fe, eta_fe, sqZ_kr)
        cases_fe = [
            ("ba_s_pm (actual #1)", g_ba_act, 1.0, eta_fe),
            ("d(B1g)  (actual #2)", g_d_act, 1.0, eta_fe),
            ("s_++ / plain_inc   ", g_spp_fe, 1.0, eta_fe),
            ("s_++ (0.25eta)     ", g_spp_fe, 1.0, 0.25 * eta_fe),
        ]
        if Nk_fe == 160:
            cases_fe.insert(1, ("ba_s_pm (RMS=D0)   ", g_ba_act, 1.0 / rms_ba, eta_fe))
            cases_fe.insert(3, ("d(B1g)  (RMS=D0)   ", g_d_act, 1.0 / rms_d, eta_fe))
        c_fe_map = {}
        for nm, gv, sfac, eu in cases_fe:
            D1 = map_2fe_gap_periodic(sh10["k1x"], sh10["k1y"], sh10["b1"], phi_fe, fb_fe, gv, D0_fe * sfac)
            D2 = map_2fe_gap_periodic(sh10["k2x"], sh10["k2y"], sh10["b2"], phi_fe, fb_fe, gv, D0_fe * sfac)
            c_fe_map[nm] = eval_bcs_chi0_shell_10x10(sh10, D1, D2, w_fe, T_fe, eu, sqZ_kr)

        print(f"    --- Nk={Nk_fe} (Ns={sh10['Ns']}, consistent U={U_cons_fe:.4f} -> aS_loc={aS_loc_fe:.4f}) ---")
        for ulbl, U_u in [("consistent aS=0.90", U_cons_fe), ("comparison aS=0.95", U_95_fe)]:
            Us_u, _ = build_Us_Uc(U_u, 0.10 * U_u)
            chi_N, _ = rpa_spin_spectrum(c_N_fe, Us_u)
            scale_sts = 1.0 / float(np.max(chi_N.imag))
            print(f"      [{ulbl}] U={U_u:.4f} eV:")
            sts_res = {}
            for nm, gv, sfac, eu in cases_fe:
                chi_sc, st = rpa_spin_spectrum(c_fe_map[nm], Us_u)
                im_sc, im_N = chi_sc.imag, chi_N.imag
                ipk, ipks = int(np.argmax(im_sc)), int(np.argmax(im_sc[sub_fe]))
                wt = float(np.sum(im_sc[sub_fe]) / np.sum(im_N[sub_fe]))
                print(f"        INS {nm}: glob={w_fe[ipk]*1000:4.1f}meV ({im_sc[ipk]/im_N[ipk]:5.2f}x), "
                      f"sub2D_pk={im_sc[ipks]/im_N[ipks]:4.2f}x @ {w_fe[ipks]*1000:4.1f}meV, "
                      f"maxSt_sub={np.max(st[sub_fe]):.3f}, sub_wt={wt:.3f}")
                if Nk_fe == 240 and ulbl == "consistent aS=0.90":
                    fe_subwt_check[nm.strip()] = wt
                if Nk_fe == 240 and "0.25eta" not in nm:
                    dos_sc = compute_anisotropic_bcs_dos(fw_fe, gv * sfac, D0_fe, w_dos_fe)
                    _, si = hlobil_inelastic_sts(V_g, dos_sc, w_dos_fe, im_sc * scale_sts, w_fe, 0.0005, c_inel=10.0)
                    d1 = np.gradient(si, V_g)
                    pk_s = float(np.max(d1[sub3]))
                    pk_v = float(V_g[sub3][int(np.argmax(d1[sub3]))] * 1000.0)
                    sts_res[nm.strip()] = pk_s
                    print(f"        STS {nm}: max sub-3D d(sig_i)/dV = {pk_s:6.2f} @ {pk_v:4.1f} meV")
            if Nk_fe == 240 and ulbl == "consistent aS=0.90":
                assert sts_res["ba_s_pm (actual #1)"] > 8.0 * sts_res["s_++ / plain_inc"]
                assert sts_res["d(B1g)  (actual #2)"] > 10.0 * sts_res["s_++ / plain_inc"]
    assert fe_subwt_check["ba_s_pm (actual #1)"] > 25.0 * fe_subwt_check["s_++ / plain_inc"]
    assert fe_subwt_check["d(B1g)  (actual #2)"] > 30.0 * fe_subwt_check["s_++ / plain_inc"]
    assert fe_subwt_check["s_++ (0.25eta)"] < 0.01

    # Also verify 1-Fe (lam_soc=0) actual d(B1g) vs hand-written cos(kx)-cos(ky) at Nk=200
    print("  4b-check. 1-Fe (lam_soc=0) FeSe actual d(B1g) vs hand-written cos(kx)-cos(ky) at Q_M=(pi,pi), Nk=200:")
    sh_fe1 = prepare_fine_q_shell_5x5(H_fe60, Nk=200, q_frac=(1.0, 1.0), E_win=0.14)
    # Solve 1-Fe FeSe at KreiselZ, aS=0.90
    vZ_f, vmZ_f = fv_f * sqZ_kr[None, :], fvm_f * sqZ_kr[None, :]
    Vin_f1p = (vZ_f[:, :, None] * vmZ_f[:, None, :]).reshape(Nfs_f, 25)
    Vin_f1m = (vmZ_f[:, :, None] * vZ_f[:, None, :]).reshape(Nfs_f, 25)
    Vout_f1 = np.conj(Vin_f1p)
    G_f1 = np.zeros((Nfs_f, Nfs_f))
    for i in range(Nfs_f):
        vG = Vout_f1[i] @ rpa_kr["Gam_s_pp"]
        gm = interp_3d_grid(vG, fk_f[i, 0] - fk_f[:, 0], fk_f[i, 1] - fk_f[:, 1], 40)
        gp = interp_3d_grid(vG, fk_f[i, 0] + fk_f[:, 0], fk_f[i, 1] + fk_f[:, 1], 40)
        G_f1[i] = 0.5 * np.real(np.sum(gm * Vin_f1p, axis=1) + np.sum(gp * Vin_f1m, axis=1))
    M_f1 = -(sw_f[:, None] * G_f1 * sw_f[None, :]); M_f1 = 0.5 * (M_f1 + M_f1.T)
    ev_f1, vc_f1 = np.linalg.eigh(M_f1); i0_f1 = int(np.argmax(ev_f1))
    g_d1fe = vc_f1[:, i0_f1] / sw_f; g_d1fe /= np.max(np.abs(g_d1fe))
    rms_d1fe = float(np.sqrt(np.sum(fw_f * g_d1fe ** 2) / np.sum(fw_f)))
    Z0_f1 = np.zeros(sh_fe1["Ns"])
    c0_f10 = eval_bcs_chi0_shell_5x5(sh_fe1, Z0_f1, Z0_f1, [0.0], 0.010, 1e-4, sqZ_kr)[0]
    Us1_f, _ = build_Us_Uc(1.0, 0.10)
    U_f1_95 = 0.95 / float(np.max(np.linalg.eigvals(Us1_f @ c0_f10).real))
    D1_1fe = map_1fe_gap_by_band(sh_fe1["k1x"], sh_fe1["k1y"], sh_fe1["b1"], fk_f, fb_f, g_d1fe, D0_fe)
    D2_1fe = map_1fe_gap_by_band(sh_fe1["k2x"], sh_fe1["k2y"], sh_fe1["b2"], fk_f, fb_f, g_d1fe, D0_fe)
    D1_hd = D0_fe * 0.5 * (np.cos(sh_fe1["k1x"]) - np.cos(sh_fe1["k1y"]))
    D2_hd = D0_fe * 0.5 * (np.cos(sh_fe1["k2x"]) - np.cos(sh_fe1["k2y"]))
    cN_f1 = eval_bcs_chi0_shell_5x5(sh_fe1, Z0_f1, Z0_f1, w_fe, T_fe, eta_fe, sqZ_kr)
    cAct_f1 = eval_bcs_chi0_shell_5x5(sh_fe1, D1_1fe, D2_1fe, w_fe, T_fe, eta_fe, sqZ_kr)
    cRms_f1 = eval_bcs_chi0_shell_5x5(sh_fe1, D1_1fe / rms_d1fe, D2_1fe / rms_d1fe, w_fe, T_fe, eta_fe, sqZ_kr)
    cHd_f1 = eval_bcs_chi0_shell_5x5(sh_fe1, D1_hd, D2_hd, w_fe, T_fe, eta_fe, sqZ_kr)
    for ulbl, U_u in [("aS=0.90", rpa_kr["U"]), ("aS=0.95", U_f1_95)]:
        Us_u, _ = build_Us_Uc(U_u, 0.10 * U_u)
        chi_N, _ = rpa_spin_spectrum(cN_f1, Us_u)
        for nm, ca in [("1Fe actual d(max=D0)", cAct_f1), ("1Fe actual d(RMS=D0)", cRms_f1), ("1Fe model cosx-cosy ", cHd_f1)]:
            chi_sc, _ = rpa_spin_spectrum(ca, Us_u)
            im_sc, im_N = chi_sc.imag, chi_N.imag
            ipk, ipks = int(np.argmax(im_sc)), int(np.argmax(im_sc[sub_fe]))
            wt = float(np.sum(im_sc[sub_fe]) / np.sum(im_N[sub_fe]))
            print(f"    [{ulbl}] {nm}: glob={w_fe[ipk]*1000:4.1f}meV, sub2D_pk={im_sc[ipks]/im_N[ipks]:4.2f}x @ {w_fe[ipks]*1000:4.1f}meV, sub_wt={wt:.3f}")

    # 4c. Hole-only KFe2As2 model INS at Q=(0.58pi, 0):
    #     (i) Expose discrete-mesh artifact of previous bare-bandwidth Nk=400 vs Nk=800
    print("  4c(i). Mesh-artifact audit of previous bare-bandwidth KFe2As2 INS (Z_xy=0.20, aS_loc=0.94, hand-written gaps):")
    D0_k, T_k, eta_k_old = 0.0010, 0.00008, 0.00010
    w_k = np.linspace(0.0001, 0.0036, 36)
    sub_k = w_k < 2 * D0_k
    sqZ_k20 = np.array([1.0, 1.0, 1.0, np.sqrt(0.20), 1.0])
    def pock_k_id(kx, ky):
        rg = np.hypot(kx, ky)
        rm = np.hypot(((kx - np.pi + np.pi) % (2 * np.pi)) - np.pi, ((ky - np.pi + np.pi) % (2 * np.pi)) - np.pi)
        return np.where(rg < 1.45, 0, np.where(rm < 1.35, 1, 2))
    old_audit = {}
    for Nk_aud in [400, 800]:
        sh_a = prepare_fine_q_shell_5x5(H_k28, Nk=Nk_aud, q_frac=(0.58, 0.0), E_win=0.015)
        Z0_a = np.zeros(sh_a["Ns"])
        c0_a0 = eval_bcs_chi0_shell_5x5(sh_a, Z0_a, Z0_a, [0.0], 0.015, 1e-4, sqZ_k20)[0]
        Us1_k, _ = build_Us_Uc(1.0, 0.25)
        U94_a = 0.94 / float(np.max(np.linalg.eigvals(Us1_k @ c0_a0).real))
        Us94_a, _ = build_Us_Uc(U94_a, 0.25 * U94_a)
        chi_Na, _ = rpa_spin_spectrum(eval_bcs_chi0_shell_5x5(sh_a, Z0_a, Z0_a, w_k, T_k, eta_k_old, sqZ_k20), Us94_a)
        fn_spm = lambda x, y: np.where(pock_k_id(x, y) == 0, +D0_k, np.where(pock_k_id(x, y) == 1, 0.0, -0.85 * D0_k))
        fn_b2g = lambda x, y: D0_k * np.sin(x) * np.sin(y)
        for nm_a, fn_a in [("hand s_pm", fn_spm), ("hand B2g ", fn_b2g)]:
            chi_sa, _ = rpa_spin_spectrum(eval_bcs_chi0_shell_5x5(sh_a, fn_a(sh_a["k1x"], sh_a["k1y"]), fn_a(sh_a["k2x"], sh_a["k2y"]), w_k, T_k, eta_k_old, sqZ_k20), Us94_a)
            ipks = int(np.argmax(chi_sa.imag[sub_k]))
            rat_a = float(chi_sa.imag[ipks] / chi_Na.imag[ipks])
            old_audit[(Nk_aud, nm_a.strip())] = (float(chi_sa.imag[ipks]), rat_a)
            print(f"    Nk={Nk_aud} {nm_a}: im_pk={chi_sa.imag[ipks]:.4f} ({rat_a:5.2f}x) @ {w_k[ipks]*1000:.2f} meV")
    assert old_audit[(400, "hand s_pm")][1] > 8.0 and old_audit[(800, "hand s_pm")][1] < 1.5
    assert old_audit[(400, "hand B2g")][1] < 1.2 and old_audit[(800, "hand B2g")][1] > 10.0

    #     (ii) Continuum-converged (z_m=8, D0=1.0 meV, eta=0.25 meV) INS with ACTUAL computed eigenvectors
    print("  4c(ii). Continuum-converged KFe2As2 INS (z_m=8, D0=1.0 meV, eta=0.25 meV, Q=(0.58pi,0)) with ACTUAL eigenvectors:")
    z_m = 8.0
    D0_kb, T_kb, eta_kb = 0.0010 * z_m, 0.00008 * z_m, 0.00025 * z_m
    w_kb = w_k * z_m
    k_conv_wt = {}
    for Nk_kc in [400, 600]:
        sh_k = prepare_fine_q_shell_5x5(H_k28, Nk=Nk_kc, q_frac=(0.58, 0.0), E_win=0.060)
        Z0_k = np.zeros(sh_k["Ns"])
        print(f"    --- Nk={Nk_kc} (Ns={sh_k['Ns']}) ---")
        for lbl_m, key_m in [
            ("Z_xy=0.90 bare (aS=0.90)", "Z90_bare"),
            ("Z_xy=0.55,Zx2=0.60 bare ", "Z55_Zx260_bare"),
            ("Z_xy=0.60, boost=4.0    ", "Z60_b4"),
        ]:
            rm, sqZ_m = k_saved_modes[key_m]
            Us_m, _ = build_Us_Uc(rm["U"], 0.25 * rm["U"])
            chi_N, _ = rpa_spin_spectrum(eval_bcs_chi0_shell_5x5(sh_k, Z0_k, Z0_k, w_kb, T_kb, eta_kb, sqZ_m), Us_m)
            print(f"      [{lbl_m}] consistent U={rm['U']:.4f} eV:")
            for imode in range(3):
                tm = rm["top"][imode]
                D1 = map_1fe_gap_by_band(sh_k["k1x"], sh_k["k1y"], sh_k["b1"], fk_k, fb_k, tm["vec"], D0_kb)
                D2 = map_1fe_gap_by_band(sh_k["k2x"], sh_k["k2y"], sh_k["b2"], fk_k, fb_k, tm["vec"], D0_kb)
                chi_sc, _ = rpa_spin_spectrum(eval_bcs_chi0_shell_5x5(sh_k, D1, D2, w_kb, T_kb, eta_kb, sqZ_m), Us_m)
                ipks = int(np.argmax(chi_sc.imag[sub_k]))
                wt = float(np.sum(chi_sc.imag[sub_k]) / np.sum(chi_N.imag[sub_k]))
                print(f"        #{imode+1} {tm['irrep']:11s} (lam={tm['lam']:.4f}): "
                      f"sub2D_pk={chi_sc.imag[ipks]/chi_N.imag[ipks]:4.2f}x @ {w_k[ipks]*1000:4.2f} meV, sub_wt={wt:.3f}")
                if imode == 0:
                    k_conv_wt[(Nk_kc, key_m)] = wt
            for nm_s, eu_s in [("s_++ (uniform)", eta_kb), ("s_++ (0.25eta)", 0.25 * eta_kb)]:
                Ds = np.full(sh_k["Ns"], D0_kb)
                chi_s, _ = rpa_spin_spectrum(eval_bcs_chi0_shell_5x5(sh_k, Ds, Ds, w_kb, T_kb, eu_s, sqZ_m), Us_m)
                ipks = int(np.argmax(chi_s.imag[sub_k]))
                wt = float(np.sum(chi_s.imag[sub_k]) / np.sum(chi_N.imag[sub_k]))
                print(f"        ref {nm_s:14s}: sub2D_pk={chi_s.imag[ipks]/chi_N.imag[ipks]:4.2f}x @ {w_k[ipks]*1000:4.2f} meV, sub_wt={wt:.3f}")
                if Nk_kc == 600 and "0.25" in nm_s:
                    assert wt < 0.10
    for key_m in ["Z90_bare", "Z55_Zx260_bare", "Z60_b4"]:
        assert abs(k_conv_wt[(400, key_m)] - k_conv_wt[(600, key_m)]) < 0.02

    print("\n" + "=" * 80)
    print(f"ALL PC-000446 REVISION 1 VERIFICATION CHECKS PASSED in {time.time() - t0:.2f}s (exit 0)")
    print("=" * 80)


if __name__ == "__main__":
    main()
