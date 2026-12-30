#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-2043 (Issue #11690, Revision 1):
"Orientation and Fermi-surface location of superconducting gap nodes in Sr2RuO4"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Run with: python3 -W error verify.py
Recomputes every quantitative result, symmetry proof, convergence check, and
equal-footing multi-probe test reported in SOLUTION.md and CHANGES.md.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import digamma, zeta

T_START = time.time()

# Physical constants (SI) and Sr2RuO4 lattice constants (Bergemann 2000; Mackenzie 2003)
A_LAT = 3.87e-10
C_LAT = 12.74e-10
D_LAT = C_LAT / 2.0
HBAR = 1.054571817e-34
KB = 1.380649e-23
M_E = 9.1093837015e-31
E_CHG = 1.602176634e-19
PHI0 = 2.067833848e-15
N_A = 6.02214076e23
V_MOL = N_A * (A_LAT**2 * C_LAT) / 2.0  # Z = 2 formula units per BCT unit cell
TC_CLEAN = 1.50
GAMMA_N_EXP = 37.5    # mJ / (mol K^2), Nishizaki et al. (2000)
LAM0_EXP = 134e-9     # m, Landaeta et al. (2024)
DELTA_STM_MEV = 0.35  # meV, Sharma et al. (2020) / Firmo et al. (2013)

# ==============================================================================
# SHARED 6-BAND ORBITAL-SPIN BASIS & PUBLISHED 3D TIGHT-BINDING MODELS
# ==============================================================================
LAM = {
    0: np.eye(3, dtype=complex),
    1: np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=complex),
    2: np.array([[0, 0, 1], [0, 0, 0], [1, 0, 0]], dtype=complex),
    3: np.array([[0, 0, 0], [0, 0, 1], [0, 1, 0]], dtype=complex),
    4: np.array([[0, -1j, 0], [1j, 0, 0], [0, 0, 0]], dtype=complex),
    5: np.array([[0, 0, -1j], [0, 0, 0], [1j, 0, 0]], dtype=complex),
    6: np.array([[0, 0, 0], [0, 0, -1j], [0, 1j, 0]], dtype=complex),
    7: np.array([[1, 0, 0], [0, -1, 0], [0, 0, 0]], dtype=complex),
    8: np.array([[1, 0, 0], [0, 1, 0], [0, 0, -2]], dtype=complex) / np.sqrt(3.0),
}
SIG = {
    0: np.eye(2, dtype=complex),
    1: np.array([[0, 1], [1, 0]], dtype=complex),
    2: np.array([[0, -1j], [1j, 0]], dtype=complex),
    3: np.array([[1, 0], [0, -1]], dtype=complex),
}
M_MAT = {(a, b): np.kron(LAM[a], SIG[b]) for a in range(9) for b in range(4)}
ISIG2 = np.kron(np.eye(3), 1j * SIG[2])
D_OAST_EG = (M_MAT[(5, 3)] + 1j * M_MAT[(6, 3)]) @ ISIG2 / np.sqrt(2.0)

# Suh et al. PRR 2, 032023 (2020) Table S2 (meV)
SUH_DFT = dict(
    t11_x=-362.4, t11_y=-134.0, t33_x=-262.4, t11_xy=-44.01, t11_xx=-1.021,
    t11_yy=-5.727, t33_xy=-43.73, t33_xx=34.23, t12_xy=16.25, t11_xxy=-13.93,
    t11_xyy=-7.52, t33_xxy=8.069, t12_xxy=3.94, eta=57.39, mu=438.5,
    mu1=218.6, t11_z=-0.0228, t33_z=1.811, t12_z=19.95, t13_z=8.304,
    t11_zz=2.522, t33_zz=-3.159, t_soc_56z=-1.247, t_soc_12z=-3.576,
    t_soc_5162=-1.008, t_soc_5261=0.3779,
)
# Suh et al. (2020) Fig. 1(b)/2(b)/3 E_g-stabilized parameters
SUH_EG = dict(SUH_DFT, eta=40.0, t_soc_56z=12.0)
# Tamai et al. PRX 9, 021048 (2019) enhanced SOC sensitivity (~2x atomic SOC)
SUH_2SOC = dict(SUH_DFT, eta=100.0)

# Roising et al. PRR 1, 033108 (2019) Tables I-II (meV)
ROIS_P = dict(
    t1=257.8, t2=27.8, t3=-35.5, t4=-22.4, t5=-4.7, t6=-2.4, t7=3.2, t8=54.5,
    mu1D=286.9, tb1=356.8, tb2=126.3, tb3=17.0, tb4=22.3, tb5=-4.1, mu2D=351.9,
    eta=59.2, tint1=2.0, tint2=-15.5, tint3=-5.4,
)

# Romer et al. PRR 4, 033011 (2022) Table I (meV)
ROMER_P = dict(
    t1=88.0, t2=9.0, t3=80.0, t4=40.0, t5=5.0, mu=109.0,
    tp=3.0, tpp=-2.5, tint=-2.0, lsoc=35.0, t12z=5.0, t56z=3.0,
)

# Bergemann et al. PRL 84, 2662 (2000) Table I (m^-1) & Mackenzie et al. (1998/2003)
BERG_P = {
    'alpha': dict(m=3.3,  k00=304.7e7, k01=0.0,   k02=0.33e7, k21=1.3e7, k41=0.0,    k42=-1.0e7),
    'beta':  dict(m=7.0,  k00=623.0e7, k01=3.9e7, k02=0.0,    k21=0.0,   k41=-1.9e7, k42=0.0),
    'gamma': dict(m=16.0, k00=754.0e7, k01=0.0,   k02=0.5e7,  k21=0.0,   k41=0.0,    k42=0.3e7),
}


def suh_H0(kx, ky, kz, p=SUH_DFT):
    kx, ky, kz = np.broadcast_arrays(np.asarray(kx, float), np.asarray(ky, float), np.asarray(kz, float))
    cx, cy = np.cos(kx), np.cos(ky)
    sx, sy = np.sin(kx), np.sin(ky)
    c2x, c2y = np.cos(2 * kx), np.cos(2 * ky)
    s2x, s2y = np.sin(2 * kx), np.sin(2 * ky)
    chx, chy, chz = np.cos(0.5 * kx), np.cos(0.5 * ky), np.cos(0.5 * kz)
    shx, shy, shz = np.sin(0.5 * kx), np.sin(0.5 * ky), np.sin(0.5 * kz)
    cz = np.cos(kz)
    xi11 = (2 * p['t11_x'] * cx + 2 * p['t11_y'] * cy + 8 * p['t11_z'] * chx * chy * chz
            + 4 * p['t11_xy'] * cx * cy + 2 * p['t11_xx'] * c2x + 2 * p['t11_yy'] * c2y
            + 4 * p['t11_xxy'] * c2x * cy + 4 * p['t11_xyy'] * c2y * cx + 2 * p['t11_zz'] * (cz - 1.0) - p['mu'])
    xi22 = (2 * p['t11_y'] * cx + 2 * p['t11_x'] * cy + 8 * p['t11_z'] * chx * chy * chz
            + 4 * p['t11_xy'] * cx * cy + 2 * p['t11_yy'] * c2x + 2 * p['t11_xx'] * c2y
            + 4 * p['t11_xyy'] * c2x * cy + 4 * p['t11_xxy'] * c2y * cx + 2 * p['t11_zz'] * (cz - 1.0) - p['mu'])
    xi33 = (2 * p['t33_x'] * (cx + cy) + 8 * p['t33_z'] * chx * chy * chz
            + 4 * p['t33_xy'] * cx * cy + 2 * p['t33_xx'] * (c2x + c2y)
            + 4 * p['t33_xxy'] * (c2x * cy + c2y * cx) + 2 * p['t33_zz'] * (cz - 1.0) - p['mu1'])
    lam_k = 4 * p['t12_z'] * shx * shy * chz - 4 * p['t12_xy'] * sx * sy - 4 * p['t12_xxy'] * (s2x * sy + s2y * sx)
    h00 = (xi11 + xi22 + xi33) / 3.0
    h80 = (xi11 + xi22 - 2.0 * xi33) / (2.0 * np.sqrt(3.0))
    h70 = 0.5 * (xi22 - xi11)
    H = np.zeros(kx.shape + (6, 6), dtype=complex)
    for c, mat in [
        (h00, M_MAT[(0, 0)]), (h80, M_MAT[(8, 0)]), (h70, M_MAT[(7, 0)]), (lam_k, M_MAT[(1, 0)]),
        (8 * p['t13_z'] * shz * shx * chy, M_MAT[(2, 0)]), (8 * p['t13_z'] * shz * chx * shy, M_MAT[(3, 0)]),
        (-p['eta'], M_MAT[(4, 3)]), (p['eta'], M_MAT[(5, 2)] - M_MAT[(6, 1)]),
        (2 * p['t_soc_5261'] * (cx - cy), M_MAT[(5, 2)] + M_MAT[(6, 1)]),
        (4 * p['t_soc_5162'] * sx * sy, M_MAT[(5, 1)] - M_MAT[(6, 2)]),
        (8 * p['t_soc_12z'] * shz * shx * chy, M_MAT[(4, 1)]), (8 * p['t_soc_12z'] * shz * chx * shy, M_MAT[(4, 2)]),
        (-8 * p['t_soc_56z'] * shz * shx * chy, M_MAT[(6, 3)]), (8 * p['t_soc_56z'] * shz * chx * shy, M_MAT[(5, 3)]),
    ]:
        H += np.asarray(c)[..., None, None] * mat
    return H


def roising_H0(kx, ky, kz, p=ROIS_P):
    kx, ky, kz = np.broadcast_arrays(np.asarray(kx, float), np.asarray(ky, float), np.asarray(kz, float))
    cx, cy = np.cos(kx), np.cos(ky)
    sx, sy = np.sin(kx), np.sin(ky)
    c2x, c2y = np.cos(2 * kx), np.cos(2 * ky)
    c3x, c3y = np.cos(3 * kx), np.cos(3 * ky)
    chx, chy, chz = np.cos(0.5 * kx), np.cos(0.5 * ky), np.cos(0.5 * kz)
    shx, shy, shz = np.sin(0.5 * kx), np.sin(0.5 * ky), np.sin(0.5 * kz)
    xi11 = (-2 * p['t1'] * cx - 2 * p['t2'] * cy - 2 * p['t3'] * c2x - 4 * p['t4'] * cx * cy
            - 4 * p['t5'] * c2x * cy - 2 * p['t6'] * c3x - 2 * p['t7'] * c2y
            - 2 * p['t8'] * chx * chy * chz - p['mu1D'])
    xi22 = (-2 * p['t1'] * cy - 2 * p['t2'] * cx - 2 * p['t3'] * c2y - 4 * p['t4'] * cy * cx
            - 4 * p['t5'] * c2y * cx - 2 * p['t6'] * c3y - 2 * p['t7'] * c2x
            - 2 * p['t8'] * chy * chx * chz - p['mu1D'])
    xi33 = (-2 * p['tb1'] * (cx + cy) - 4 * p['tb2'] * cx * cy - 2 * p['tb3'] * (c2x + c2y)
            - 4 * p['tb4'] * (c2x * cy + c2y * cx) - 2 * p['tb5'] * chz * chx * chy - p['mu2D'])
    eAB = -4 * p['tint1'] * sx * sy - 4 * p['tint2'] * shx * shy * chz
    eBC = -4 * p['tint3'] * shz * shx * chy
    eAC = -4 * p['tint3'] * shz * chx * shy
    h00 = (xi11 + xi22 + xi33) / 3.0
    h80 = (xi11 + xi22 - 2.0 * xi33) / (2.0 * np.sqrt(3.0))
    h70 = 0.5 * (xi22 - xi11)
    H = np.zeros(kx.shape + (6, 6), dtype=complex)
    for c, mat in [
        (h00, M_MAT[(0, 0)]), (h80, M_MAT[(8, 0)]), (h70, M_MAT[(7, 0)]), (eAB, M_MAT[(1, 0)]),
        (eBC, M_MAT[(2, 0)]), (eAC, M_MAT[(3, 0)]),
        (-p['eta'], M_MAT[(4, 3)]), (p['eta'], M_MAT[(5, 2)] - M_MAT[(6, 1)]),
    ]:
        H += np.asarray(c)[..., None, None] * mat
    return H


def romer_H0(kx, ky, kz, p=ROMER_P):
    kx, ky, kz = np.broadcast_arrays(np.asarray(kx, float), np.asarray(ky, float), np.asarray(kz, float))
    cx, cy = np.cos(kx), np.cos(ky)
    sx, sy = np.sin(kx), np.sin(ky)
    c2x, c2y = np.cos(2 * kx), np.cos(2 * ky)
    chx, chy, chz = np.cos(0.5 * kx), np.cos(0.5 * ky), np.cos(0.5 * kz)
    shx, shy, shz = np.sin(0.5 * kx), np.sin(0.5 * ky), np.sin(0.5 * kz)
    xi11 = -2 * p['t1'] * cx - 2 * p['t2'] * cy - p['mu']
    xi22 = -2 * p['t2'] * cx - 2 * p['t1'] * cy - p['mu']
    xi33 = -2 * p['t3'] * (cx + cy) - 4 * p['t4'] * cx * cy - 2 * p['t5'] * (c2x + c2y) - p['mu']
    g_k = -4 * p['tp'] * sx * sy - 8 * p['tpp'] * shx * shy * chz
    fx, fy = chx * shy * shz, shx * chy * shz
    h00 = (xi11 + xi22 + xi33) / 3.0
    h80 = (xi11 + xi22 - 2.0 * xi33) / (2.0 * np.sqrt(3.0))
    h70 = 0.5 * (xi22 - xi11)
    eta = 0.5 * p['lsoc']
    H = np.zeros(kx.shape + (6, 6), dtype=complex)
    for c, mat in [
        (h00, M_MAT[(0, 0)]), (h80, M_MAT[(8, 0)]), (h70, M_MAT[(7, 0)]), (g_k, M_MAT[(1, 0)]),
        (-8 * p['tint'] * fy, M_MAT[(2, 0)]), (-8 * p['tint'] * fx, M_MAT[(3, 0)]),
        (-eta, M_MAT[(4, 3)]), (eta, M_MAT[(5, 2)] - M_MAT[(6, 1)]),
        (8 * p['t12z'] * fy, M_MAT[(4, 1)]), (8 * p['t12z'] * fx, M_MAT[(4, 2)]),
        (-8 * p['t56z'] * fy, M_MAT[(6, 3)]), (8 * p['t56z'] * fx, M_MAT[(5, 3)]),
    ]:
        H += np.asarray(c)[..., None, None] * mat
    return H


def trace_fs_3d_vec(Hfn, phis, kzs):
    """Vectorized bisection tracing all 3 sheets (alpha, gamma, beta) to <1e-8 meV."""
    P, KZ = np.meshgrid(phis, kzs, indexing='ij')
    dk = 1e-5
    sheets = {}
    for name, bidx, ctr, rlo, rhi in [
        ('alpha', 0, (np.pi, np.pi), 0.05, 1.90),
        ('gamma', 2, (0.0, 0.0),     0.10, 3.10),
        ('beta',  4, (0.0, 0.0),     0.10, 2.90),
    ]:
        lo = np.full_like(P, rlo)
        hi = np.full_like(P, rhi)
        cp, sp = np.cos(P), np.sin(P)
        flo = np.linalg.eigvalsh(Hfn(ctr[0] + lo * cp, ctr[1] + lo * sp, KZ))[..., bidx]
        fhi = np.linalg.eigvalsh(Hfn(ctr[0] + hi * cp, ctr[1] + hi * sp, KZ))[..., bidx]
        assert np.all(flo * fhi < 0.0), f"Root bracket failed on {name}"
        for _ in range(38):
            mid = 0.5 * (lo + hi)
            fm = np.linalg.eigvalsh(Hfn(ctr[0] + mid * cp, ctr[1] + mid * sp, KZ))[..., bidx]
            same = (fm * flo) > 0.0
            lo = np.where(same, mid, lo)
            flo = np.where(same, fm, flo)
            hi = np.where(~same, mid, hi)
        rf = 0.5 * (lo + hi)
        kx = ctr[0] + rf * cp
        ky = ctr[1] + rf * sp
        res = float(np.max(np.abs(np.linalg.eigvalsh(Hfn(kx, ky, KZ))[..., bidx])))
        assert res < 1e-6, f"FS residual too large on {name}: {res}"
        dex = (np.linalg.eigvalsh(Hfn(kx + dk, ky, KZ))[..., bidx]
               - np.linalg.eigvalsh(Hfn(kx - dk, ky, KZ))[..., bidx]) / (2 * dk)
        dey = (np.linalg.eigvalsh(Hfn(kx, ky + dk, KZ))[..., bidx]
               - np.linalg.eigvalsh(Hfn(kx, ky - dk, KZ))[..., bidx]) / (2 * dk)
        dez = (np.linalg.eigvalsh(Hfn(kx, ky, KZ + dk))[..., bidx]
               - np.linalg.eigvalsh(Hfn(kx, ky, KZ - dk))[..., bidx]) / (2 * dk)
        w = rf / np.abs(cp * dex + sp * dey)
        sheets[name] = dict(
            kx=kx, ky=ky, kz=KZ, phi=P, w=w, bidx=bidx, res=res,
            vx=dex * 3.87, vy=dey * 3.87, vz=dez * 12.74,
        )
    return sheets


# ==============================================================================
# SECTION 0: MACHINE-PRECISION SYMMETRY & MIRROR-PLANE VERIFICATION
# ==============================================================================
print("=" * 84)
print("SECTION 0: SYMMETRY & I4/mmm BCT MIRROR-PLANE VERIFICATION (ALL 3 TB MODELS)")
print("=" * 84)
for mname, Hfn in [
    ("Suh (2020) DFT",   lambda x, y, z: suh_H0(x, y, z, SUH_DFT)),
    ("Suh (2020) Eg",    lambda x, y, z: suh_H0(x, y, z, SUH_EG)),
    ("Roising (2019)",   roising_H0),
    ("Romer (2022)",     romer_H0),
]:
    e0 = np.linalg.eigvalsh(Hfn(0.7, 0.3, 0.9))
    e_c4 = np.linalg.eigvalsh(Hfn(0.3, -0.7, 0.9))
    e_sh = np.linalg.eigvalsh(Hfn(0.7, 0.3, -0.9))
    e_bct = np.linalg.eigvalsh(Hfn(0.7 + 2 * np.pi, 0.3, 0.9 + 2 * np.pi))
    err_c4 = float(np.max(np.abs(e0 - e_c4)))
    err_sh = float(np.max(np.abs(e0 - e_sh)))
    err_kr = float(np.max(np.abs(e0[::2] - e0[1::2])))
    err_bct = float(np.max(np.abs(e0 - e_bct)))
    dk = 1e-5
    vz_0 = float(np.max(np.abs(np.linalg.eigvalsh(Hfn(0.7, 0.3, dk)) - np.linalg.eigvalsh(Hfn(0.7, 0.3, -dk))) / (2 * dk)))
    vz_2p = float(np.max(np.abs(np.linalg.eigvalsh(Hfn(0.7, 0.3, 2 * np.pi + dk)) - np.linalg.eigvalsh(Hfn(0.7, 0.3, 2 * np.pi - dk))) / (2 * dk)))
    vz_p = float(np.max(np.abs(np.linalg.eigvalsh(Hfn(0.7, 0.3, np.pi + dk)) - np.linalg.eigvalsh(Hfn(0.7, 0.3, np.pi - dk))) / (2 * dk)))
    e_scale = max(1.0, float(np.max(np.abs(e0))))
    assert max(err_c4, err_sh, err_kr, err_bct) < 1e-12 * e_scale
    assert vz_0 < 1e-5 and vz_2p < 1e-5 and vz_p > 1e-2
    print(f"  {mname:16s} | C4={err_c4:.1e}, sig_h={err_sh:.1e}, Kramers={err_kr:.1e}, BCT={err_bct:.1e} | "
          f"|vz|(0,2pi,pi)=({vz_0:.1e},{vz_2p:.1e},{vz_p:.2f})")

U_sh = np.kron(np.diag([-1.0, -1.0, 1.0]), -1j * SIG[3])
err_eg_parity = float(np.max(np.abs(U_sh @ D_OAST_EG @ U_sh.T + D_OAST_EG)))
assert err_eg_parity < 1e-14
print(f"  Exact E_g OAST mirror-odd parity check ||U_sh Delta U_sh^T + Delta|| = {err_eg_parity:.1e}")


# ==============================================================================
# PILLAR 1: MIRROR-PLANE OBSTRUCTION, CLOSED-FORM BFS KUBO KERNEL & CHIRAL E_g OAST
# ==============================================================================
print("\n" + "=" * 84)
print("PILLAR 1: EXACT BFS+IMPURITY KUBO KERNEL & 12-BAND CHIRAL E_g OAST DIAGNOSTIC")
print("=" * 84)


def tau_eff_exact(D, h, gam):
    """Exact closed-form zero-T impurity+BFS Kubo relaxation kernel (verified vs quadrature)."""
    z = -h + 1j * gam
    w = np.sqrt(D**2 - z**2)
    w = np.where(np.real(w) < 0.0, -w, w)
    return (1.0 / (4.0 * np.real(w))) * (1.0 + (np.abs(z)**2 - D**2) / (np.abs(w)**2))


def tau_eff_quad(D, h, gam):
    """Direct numerical xi-quadrature of thermal Kubo bubble (1/2) Tr[tau_3 Im G^R tau_3 Im G^R]."""
    def integrand(xi):
        z = -h + 1j * gam
        denom = z**2 - xi**2 - D**2
        g0_im = np.imag(z / denom)
        g3_im = np.imag(xi / denom)
        f_im = np.imag(D / denom)
        return (g0_im**2 + g3_im**2 - f_im**2) / np.pi
    val, _ = quad(integrand, -np.inf, np.inf, limit=400, epsabs=1e-12, epsrel=1e-10)
    return val


max_kern_err = 0.0
for D_t, h_t, g_t in [(0.35, 0.0, 0.02), (0.0, 0.01, 0.02), (0.10, 0.15, 0.005), (0.35, 0.008, 0.01), (0.05, 0.05, 0.002)]:
    t_ex = float(tau_eff_exact(D_t, h_t, g_t))
    t_qd = tau_eff_quad(D_t, h_t, g_t)
    rel_err = abs(t_ex - t_qd) / max(t_qd, 1e-12)
    max_kern_err = max(max_kern_err, rel_err)
assert max_kern_err < 1e-6, f"Kubo kernel mismatch: {max_kern_err}"
t_graf = 0.02**2 / (2.0 * (0.35**2 + 0.02**2)**1.5)
assert abs(float(tau_eff_exact(0.35, 0.0, 0.02)) - t_graf) / t_graf < 1e-14
t_boltz = float(tau_eff_exact(0.06, 0.10, 1e-7)) * (2.0 * 1e-7)
assert abs(t_boltz - np.sqrt(0.10**2 - 0.06**2) / 0.10) < 1e-6
print(f"  BFS+impurity Kubo kernel max relative error vs xi-quadrature = {max_kern_err:.2e}")
print(f"  Boltzmann BFS limit check (D=0.06, h=0.10): ratio = {t_boltz:.6f} (exact = {np.sqrt(0.1**2-0.06**2)/0.1:.6f})")


def run_oast_12band(label, p, n_phi=96, n_kz_gl=64):
    """Exact 12-band BdG OAST [5,3]+i[6,3] gap, BFS, and 3D Kubo R_ca on Gauss-Legendre kz grid."""
    phis = (np.arange(n_phi) + 0.5) * 2.0 * np.pi / n_phi
    xg, wg = np.polynomial.legendre.leggauss(n_kz_gl // 2)
    s = 0.5 * (xg + 1.0)
    ws = 0.5 * wg
    kz_lo = np.pi * (s**2)
    wkz_lo = (2.0 * s * ws) * 0.5
    kz_hi = 2.0 * np.pi - np.pi * (s**2)
    wkz_hi = (2.0 * s * ws) * 0.5
    kzs = np.concatenate([kz_lo, kz_hi])
    wkzs = np.concatenate([wkz_lo, wkz_hi])
    assert abs(np.sum(wkzs) - 1.0) < 1e-14

    shs = trace_fs_3d_vec(lambda x, y, z: suh_H0(x, y, z, p), phis, kzs)
    shs_pi = trace_fs_3d_vec(lambda x, y, z: suh_H0(x, y, z, p), np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False), np.array([np.pi]))
    g_max_unit = 0.0
    for sname in ('alpha', 'beta', 'gamma'):
        sh_p = shs_pi[sname]
        _, U_p = np.linalg.eigh(suh_H0(sh_p['kx'], sh_p['ky'], sh_p['kz'], p))
        Un_p = U_p[..., sh_p['bidx']:sh_p['bidx'] + 2]
        Dnn_p = np.einsum('...ia,ij,...jb->...ab', Un_p.conj(), D_OAST_EG, Un_p.conj())
        g_max_unit = max(g_max_unit, float(np.max(np.sqrt(0.5 * np.real(np.einsum('...ab,...ab->...', Dnn_p.conj(), Dnn_p))))))

    raw = {}
    for sname in ('alpha', 'beta', 'gamma'):
        sh = shs[sname]
        H = suh_H0(sh['kx'], sh['ky'], sh['kz'], p)
        E, U = np.linalg.eigh(H)
        b = sh['bidx']
        U_n = U[..., b:b + 2]
        D_nn = np.einsum('...ia,ij,...jb->...ab', U_n.conj(), D_OAST_EG, U_n.conj())
        g_unit = np.sqrt(0.5 * np.real(np.einsum('...ab,...ab->...', D_nn.conj(), D_nn)))
        g_max_unit = max(g_max_unit, float(np.max(g_unit)))
        other_idx = [j for j in range(6) if j not in (b, b + 1)]
        U_o = U[..., other_idx]
        E_o = E[..., other_idx]
        D_no = np.einsum('...ia,ij,...jb->...ab', U_n.conj(), D_OAST_EG, U_o.conj())
        M_eff = np.einsum('...am,...bm,...m->...ab', D_no, D_no.conj(), 1.0 / E_o)
        ev_m = np.linalg.eigvalsh(M_eff)
        h_unit = 0.5 * np.abs(ev_m[..., 1] - ev_m[..., 0])
        raw[sname] = dict(sh=sh, g_unit=g_unit, h_unit=h_unit)

    D0 = DELTA_STM_MEV / g_max_unit
    phi_c = 0.35
    r_c = brentq(lambda r: float(np.linalg.eigvalsh(suh_H0(r * np.cos(phi_c), r * np.sin(phi_c), 0.0, p))[2]), 0.1, 3.1, xtol=1e-12)
    H0_c = suh_H0(r_c * np.cos(phi_c), r_c * np.sin(phi_c), 0.0, p)
    Ec, Uc = np.linalg.eigh(H0_c)
    Un_c, Uo_c, Eo_c = Uc[:, 2:4], Uc[:, [0, 1, 4, 5]], Ec[[0, 1, 4, 5]]
    Dno_c = Un_c.conj().T @ (D0 * D_OAST_EG) @ Uo_c.conj()
    Meff_c = np.einsum('am,bm,m->ab', Dno_c, Dno_c.conj(), 1.0 / Eo_c)
    ev_sw = np.sort(np.abs(np.linalg.eigvalsh(Meff_c)))
    Hbdg_c = np.block([[H0_c, D0 * D_OAST_EG], [D0 * D_OAST_EG.conj().T, -H0_c.T]])
    ev_bdg_pos = np.sort(np.linalg.eigvalsh(Hbdg_c))[6:8]
    sw_err = float(np.max(np.abs(ev_bdg_pos - ev_sw)) / np.max(ev_bdg_pos))
    assert sw_err < 1e-3, f"SW vs 12x12 BdG mismatch: {ev_sw} vs {ev_bdg_pos}"

    sa_tot = sc_tot = dos_tot = bfs_dos_tot = 0.0
    h_max_all = 0.0
    h_mean_num = 0.0
    bfs_h_sheets = {}
    ka_gam = {g: 0.0 for g in (1e-4, 0.01, 0.03)}
    kc_gam = {g: 0.0 for g in (1e-4, 0.01, 0.03)}
    kc_gam_nobfs = {g: 0.0 for g in (1e-4, 0.01, 0.03)}
    for sname in ('alpha', 'beta', 'gamma'):
        sh = raw[sname]['sh']
        D = D0 * raw[sname]['g_unit']
        h = (D0**2) * raw[sname]['h_unit']
        h_max_all = max(h_max_all, float(np.max(h)))
        W = sh['w'] * wkzs[None, :] / n_phi
        va2 = 0.5 * (sh['vx']**2 + sh['vy']**2)
        vz2 = sh['vz']**2
        dos_s = float(np.sum(W))
        sa_s = float(np.sum(W * va2))
        sc_s = float(np.sum(W * vz2))
        dkz0 = sh['kz'][0, 0]
        dkz2p = 2.0 * np.pi - sh['kz'][0, n_kz_gl // 2]
        s0_kz = D[:, 0] / dkz0
        s2p_kz = D[:, n_kz_gl // 2] / dkz2p
        h0_kz = h[:, 0]
        h2p_kz = h[:, n_kz_gl // 2]
        nbfs_phi = 0.5 * (h0_kz / (2.0 * np.maximum(s0_kz, 1e-12)) + h2p_kz / (2.0 * np.maximum(s2p_kz, 1e-12)))
        w_phi_avg = np.sum(W, axis=1)
        bfs_dos_tot += float(np.sum(w_phi_avg * nbfs_phi))
        h_mean_num += float(np.sum(W * h))
        bfs_h_sheets[sname] = float(np.mean(nbfs_phi) * (2.0 / np.pi))
        dos_tot += dos_s
        sa_tot += sa_s
        sc_tot += sc_s
        for g in (1e-4, 0.01, 0.03):
            tau_b = tau_eff_exact(D, h, g) * (2.0 * g)
            tau_0 = tau_eff_exact(D, 0.0, g) * (2.0 * g)
            ka_gam[g] += float(np.sum(W * va2 * tau_b))
            kc_gam[g] += float(np.sum(W * vz2 * tau_b))
            kc_gam_nobfs[g] += float(np.sum(W * vz2 * tau_0))

    Rca_clean = (kc_gam[1e-4] / sc_tot) / (ka_gam[1e-4] / sa_tot)
    Rca_s1 = (kc_gam[0.01] / sc_tot) / (ka_gam[0.01] / sa_tot)
    Rca_s3 = (kc_gam[0.03] / sc_tot) / (ka_gam[0.03] / sa_tot)
    bfs_enh_s1 = (kc_gam[0.01] / kc_gam_nobfs[0.01] - 1.0) * 100.0
    h_mean = h_mean_num / dos_tot
    print(f"  [{label}] (n_phi={n_phi}, n_kz={n_kz_gl}):")
    print(f"    sigma_a/sigma_c = {sa_tot/sc_tot:.1f} | D0 = {D0:.3f} meV | h_mean={h_mean*1e3:.2f} ueV, h_max={h_max_all*1e3:.2f} ueV (h_max/Dmax={h_max_all/DELTA_STM_MEV:.4f})")
    print(f"    BFS kz-height (a,b,g) = ({100*bfs_h_sheets['alpha']:.2f}%, {100*bfs_h_sheets['beta']:.2f}%, {100*bfs_h_sheets['gamma']:.2f}%) | N_BFS(0)/N_N = {100*bfs_dos_tot/dos_tot:.3f}%")
    print(f"    R_ca(gam=0.1 ueV, clean) = {Rca_clean:.2e} | R_ca(gam=10,30 ueV) = ({Rca_s1:.4f}, {Rca_s3:.4f}) | BFS enh @ 10 ueV = {bfs_enh_s1:+.3f}%")
    return dict(aniso=sa_tot / sc_tot, D0=D0, h_mean=h_mean, h_max=h_max_all, bfs_dos=bfs_dos_tot / dos_tot,
                Rca_clean=Rca_clean, Rca_s1=Rca_s1, Rca_s3=Rca_s3, bfs_enh=bfs_enh_s1)


oast_dft_c = run_oast_12band("Suh Table S2 DFT [coarse]", SUH_DFT, n_phi=96, n_kz_gl=48)
oast_dft = run_oast_12band("Suh Table S2 DFT [fine]",   SUH_DFT, n_phi=128, n_kz_gl=64)
oast_eg = run_oast_12band("Suh Fig.1b/3 Eg-stab",       SUH_EG,  n_phi=128, n_kz_gl=64)
conv_oast = abs(oast_dft['Rca_s1'] - oast_dft_c['Rca_s1']) / oast_dft['Rca_s1']
assert conv_oast < 1e-2, f"OAST mesh convergence drift: {conv_oast}"
print(f"  Mesh convergence check (96x48 vs 128x64): R_ca(10 ueV) drift = {100*conv_oast:.3f}% (<1% PASS)")

# 1B: Direct Suh OAST VHS Gap & Sheet-Profile Audit (correcting Palle 2023 VHS attribution!)
print("\n  1B. Suh (2020) OAST Direct Van Hove (0,pi,pi) & kz=pi Sheet Gap Audit (Delta_max=350 ueV):")
for lbl, p, D0_val in [("Suh DFT", SUH_DFT, oast_dft['D0']), ("Suh Eg-stab", SUH_EG, oast_eg['D0'])]:
    ev_v, U_v = np.linalg.eigh(suh_H0(0.0, np.pi, np.pi, p))
    bi_v = int(np.argmin(np.abs(ev_v))) // 2 * 2
    Dnn_v = U_v[:, bi_v:bi_v + 2].conj().T @ D_OAST_EG @ U_v[:, bi_v:bi_v + 2].conj()
    dg_vhs = D0_val * np.sqrt(0.5 * np.real(np.sum(Dnn_v.conj() * Dnn_v))) * 1e3
    _, U_m0 = np.linalg.eigh(suh_H0(0.0, np.pi, 0.0, p))
    Dnn_m0 = U_m0[:, bi_v:bi_v + 2].conj().T @ D_OAST_EG @ U_m0[:, bi_v:bi_v + 2].conj()
    dg_m0 = D0_val * np.sqrt(0.5 * np.real(np.sum(Dnn_m0.conj() * Dnn_m0))) * 1e3
    assert dg_vhs > 250.0 and dg_m0 < 1e-10
    sh_pi = trace_fs_3d_vec(lambda x, y, z: suh_H0(x, y, z, p), np.array([0.0, 0.25 * np.pi]), np.array([np.pi]))
    vals_pi = {}
    for s in ('alpha', 'beta', 'gamma'):
        sh = sh_pi[s]
        _, Up = np.linalg.eigh(suh_H0(sh['kx'], sh['ky'], sh['kz'], p))
        Un = Up[..., sh['bidx']:sh['bidx'] + 2]
        Dnn = np.einsum('...ia,ij,...jb->...ab', Un.conj(), D_OAST_EG, Un.conj())
        gp = D0_val * np.sqrt(0.5 * np.real(np.einsum('...ab,...ab->...', Dnn.conj(), Dnn))) * 1e3
        vals_pi[s] = (float(gp[0, 0]), float(gp[1, 0]))
    print(f"    [{lbl:11s}] |Delta_OAST(0,pi,pi)|={dg_vhs:5.1f} ueV ({100*dg_vhs/350:5.1f}% of 350; VHS GAPPED, Palle Eq.17) | @(0,pi,0)={dg_m0:.1e}")
    print(f"      kz=pi gaps ([100],[110]) ueV: alpha=({vals_pi['alpha'][0]:.1f},{vals_pi['alpha'][1]:.1f}), "
          f"beta=({vals_pi['beta'][0]:.1f},{vals_pi['beta'][1]:.1f}), gamma=({vals_pi['gamma'][0]:.1f},{vals_pi['gamma'][1]:.1f})")


# ==============================================================================
# PILLAR 2: AZIMUTHAL v_z^2(phi) SELECTION THEOREM & 4-MODEL 3D AUDIT
# ==============================================================================
print("\n" + "=" * 84)
print("PILLAR 2: AZIMUTHAL v_z^2(phi) SELECTION THEOREM ACROSS ALL 4 PUBLISHED 3D MODELS")
print("=" * 84)


def bergemann_eval(c4_b=0.0, c4_g=0.0, use_b03_wa=False, n_phi=256, n_kap=128):
    phis = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    kaps = np.linspace(0.0, 2.0 * np.pi, n_kap, endpoint=False)
    P, K = np.meshgrid(phis, kaps, indexing='ij')
    c4_map = {'alpha': 0.0, 'beta': c4_b, 'gamma': c4_g}
    sh = {}
    for s, p in BERG_P.items():
        v0 = HBAR * p['k00'] / (p['m'] * M_E)
        vp = v0 * (1.0 + c4_map[s] * np.cos(4.0 * P))
        dk_dkap = (-p['k01'] * np.sin(K) - 2.0 * p['k02'] * np.sin(2.0 * K)
                   - p['k21'] * np.sin(2.0 * P) * np.sin(K)
                   - p['k41'] * np.cos(4.0 * P) * np.sin(K)
                   - 2.0 * p['k42'] * np.cos(4.0 * P) * np.sin(2.0 * K))
        vz = -vp * D_LAT * dk_dkap
        w_raw = 1.0 / (1.0 + c4_map[s] * np.cos(4.0 * P))
        w = w_raw / np.mean(w_raw)
        N_s = (p['m'] * M_E) / (2.0 * np.pi * HBAR**2 * D_LAT)
        sa = float(N_s * np.mean(w * 0.5 * vp**2))
        sc = float(N_s * np.mean(w * vz**2))
        i0, i45 = 0, n_phi // 8
        ik0, ik_p4, ik_p2 = 0, n_kap // 8, n_kap // 4
        sh[s] = dict(
            N=N_s, sa=sa, sc=sc,
            Wva100=float(np.mean(w[i0] * 0.5 * vp[i0]**2) / np.mean(w * 0.5 * vp**2)),
            Wva110=float(np.mean(w[i45] * 0.5 * vp[i45]**2) / np.mean(w * 0.5 * vp**2)),
            Wvc100=float(np.mean(w[i0] * vz[i0]**2) / np.mean(w * vz**2)),
            Wvc110=float(np.mean(w[i45] * vz[i45]**2) / np.mean(w * vz**2)),
            Hc0=float(np.mean(w[:, ik0] * vz[:, ik0]**2) / np.mean(w * vz**2)),
            Hcp4=float(np.mean(w[:, ik_p4] * vz[:, ik_p4]**2) / np.mean(w * vz**2)),
            Hcp2=float(np.mean(w[:, ik_p2] * vz[:, ik_p2]**2) / np.mean(w * vz**2)),
            v_rms=float(np.sqrt(np.mean(w * vp**2))),
        )
    tot_a = sum(r['sa'] for r in sh.values())
    tot_c = sum(r['sc'] for r in sh.values())
    wa = {'alpha': 0.18, 'beta': 0.37, 'gamma': 0.45} if use_b03_wa else {s: sh[s]['sa'] / tot_a for s in sh}
    wc = {s: sh[s]['sc'] / tot_c for s in sh}

    def rca(sub, ka_key, kc_key, slope_g=1.0):
        sl = {'alpha': 1.0, 'beta': 1.0, 'gamma': slope_g}
        num = sum(wc[s] * (1.0 if kc_key is None else sh[s][kc_key]) / sl[s] for s in sub)
        den = sum(wa[s] * (1.0 if ka_key is None else sh[s][ka_key]) / sl[s] for s in sub)
        return num / den

    sg_req = brentq(lambda sg: rca(('alpha', 'beta', 'gamma'), 'Wva110', 'Wvc110', sg) - 1.15, 0.01, 2.0)
    return dict(
        sh=sh, aniso=tot_a / tot_c, wa=wa, wc=wc,
        R_b1g_all=rca(('alpha', 'beta', 'gamma'), 'Wva110', 'Wvc110'),
        R_b1g_ab=rca(('alpha', 'beta'), 'Wva110', 'Wvc110'),
        R_b2g_all=rca(('alpha', 'beta', 'gamma'), 'Wva100', 'Wvc100'),
        R_eg_all=rca(('alpha', 'beta', 'gamma'), None, 'Hc0'),
        R_iida_all=rca(('alpha', 'beta', 'gamma'), None, 'Hcp4'),
        R_iida_ab=rca(('alpha', 'beta'), None, 'Hcp4'),
        R_zr_all=rca(('alpha', 'beta', 'gamma'), None, 'Hcp2'),
        sg_req_115=sg_req,
    )


b_pure = bergemann_eval(0.0, 0.0, False)
b_tamai = bergemann_eval(+0.08, -0.35, False)
b_b03 = bergemann_eval(+0.08, -0.35, True)
beta_enh_ratio = b_pure['sh']['beta']['Wvc110'] / b_pure['sh']['beta']['Wvc100']
assert abs(beta_enh_ratio - (5.8 / 2.0)**2) < 1e-12
gamma_dhva = (2.0 * np.pi**2 / 3.0) * KB**2 * V_MOL * sum(b_pure['sh'][s]['N'] for s in BERG_P) * 1e3
print(f"  Bergemann dHvA gamma_N = {gamma_dhva:.2f} mJ/(mol K^2) (measured: 37.5-38.5)")
print(f"  Exact Bergemann beta-sheet v_z^2([110])/v_z^2([100]) = {beta_enh_ratio:.4f} (analytical (5.8/2.0)^2 = 8.4100)")
for lbl, r in [
    ("Bergemann (2000) pure dHvA",          b_pure),
    ("Bergemann + Tamai (2019) v_F(phi)",   b_tamai),
    ("Bergemann + Tamai + Bergemann03 w_a", b_b03),
]:
    print(f"  [{lbl}] aniso={r['aniso']:.0f}, w_a=({r['wa']['alpha']:.3f},{r['wa']['beta']:.3f},{r['wa']['gamma']:.3f}), "
          f"w_c=({r['wc']['alpha']:.3f},{r['wc']['beta']:.3f},{r['wc']['gamma']:.3f})")
    print(f"    Wvc([110])=(a:{r['sh']['alpha']['Wvc110']:.3f}, b:{r['sh']['beta']['Wvc110']:.3f}, g:{r['sh']['gamma']['Wvc110']:.3f}) | "
          f"R_ca(clean): B1g(all)={r['R_b1g_all']:.3f}, B1g(ab)={r['R_b1g_ab']:.3f}, B2g={r['R_b2g_all']:.3f}, "
          f"Eg(kz=0)={r['R_eg_all']:.4f}, Iida cos(ckz)={r['R_iida_all']:.3f} (ab:{r['R_iida_ab']:.3f}), cos(ckz/2)={r['R_zr_all']:.3f}")
    print(f"    Required gamma/beta nodal slope S_g/S_b for clean R_ca <= 1.15 (1-sigma): <= {r['sg_req_115']:.3f}")

phis_tb = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
kzs_tb = (np.arange(16) + 0.5) * 2.0 * np.pi / 16.0
for mname, Hfn in [
    ("Suh (2020) 26-param TB",    lambda x, y, z: suh_H0(x, y, z, SUH_DFT)),
    ("Roising (2019) 19-param",   roising_H0),
    ("Romer (2022) 3D SOC+kSOC",  romer_H0),
]:
    shs = trace_fs_3d_vec(Hfn, phis_tb, kzs_tb)
    sa_s = {s: float(np.mean(shs[s]['w'] * 0.5 * (shs[s]['vx']**2 + shs[s]['vy']**2))) for s in shs}
    sc_s = {s: float(np.mean(shs[s]['w'] * shs[s]['vz']**2)) for s in shs}
    tot_a, tot_c = sum(sa_s.values()), sum(sc_s.values())
    i0, i45 = 0, 64 // 8
    wvc100_b = float(np.mean(shs['beta']['w'][i0] * shs['beta']['vz'][i0]**2)) / sc_s['beta']
    wvc110_b = float(np.mean(shs['beta']['w'][i45] * shs['beta']['vz'][i45]**2)) / sc_s['beta']
    num_b1g = sum((sc_s[s] / tot_c) * (float(np.mean(shs[s]['w'][i45] * shs[s]['vz'][i45]**2)) / sc_s[s]) for s in shs)
    den_b1g = sum((sa_s[s] / tot_a) * (float(np.mean(shs[s]['w'][i45] * 0.5 * (shs[s]['vx'][i45]**2 + shs[s]['vy'][i45]**2))) / sa_s[s]) for s in shs)
    shs_pi2 = trace_fs_3d_vec(Hfn, phis_tb, np.array([0.5 * np.pi]))
    num_iida = sum((sc_s[s] / tot_c) * (float(np.mean(shs_pi2[s]['w'] * shs_pi2[s]['vz']**2)) / sc_s[s]) for s in shs)
    den_iida = sum((sa_s[s] / tot_a) * (float(np.mean(shs_pi2[s]['w'] * 0.5 * (shs_pi2[s]['vx']**2 + shs_pi2[s]['vy']**2))) / sa_s[s]) for s in shs)
    print(f"  [{mname:24s}] aniso={tot_a/tot_c:6.1f} | w_c=(a:{sc_s['alpha']/tot_c:.3f}, b:{sc_s['beta']/tot_c:.3f}, g:{sc_s['gamma']/tot_c:.3f}) | "
          f"beta Wvc([100],[110])=({wvc100_b:.2f},{wvc110_b:.2f}) | R_ca: B1g={num_b1g/den_b1g:.3f}, Iida={num_iida/den_iida:.3f}")


# ==============================================================================
# PILLAR 3: NONLOCAL ELECTRODYNAMICS — SPHERE DUALITY, BULK-VORTEX H_c1(T) & PLANAR BOUNDS
# ==============================================================================
print("\n" + "=" * 84)
print("PILLAR 3: NONLOCAL Delta_lambda(T)/lambda_0 — SPHERE DUALITY & BULK-VORTEX H_c1(T)")
print("=" * 84)

GL_X, GL_W = np.polynomial.legendre.leggauss(64)
Y_01 = 0.5 * (GL_X + 1.0)
WY_01 = 0.5 * GL_W


def F_1D(u):
    u_arr = np.asarray(u, dtype=float)
    is_scalar = (u_arr.ndim == 0)
    uf = np.atleast_1d(u_arr)
    xm = np.minimum(uf, 40.0)
    x = xm[..., None] * Y_01[None, :]
    wx = xm[..., None] * WY_01[None, :]
    f = 1.0 / (np.exp(x) + 1.0)
    rat = np.where(uf[..., None] > 1e-12, x / np.where(uf[..., None] > 1e-12, uf[..., None], 1.0), 0.0)
    out = 1.0 - np.sum(wx * f * np.sqrt(np.maximum(0.0, 1.0 - rat**2)), axis=-1) / np.log(2.0)
    return float(out[0]) if is_scalar else out.reshape(u_arr.shape)


def F_vert(z):
    return F_1D((np.pi / np.sqrt(8.0)) * np.asarray(z, dtype=float))


def F_horz(z):
    u_arr = 0.5 * np.pi * np.asarray(z, dtype=float)
    is_scalar = (u_arr.ndim == 0)
    uf = np.atleast_1d(u_arr)
    xm = np.minimum(uf, 40.0)
    x = xm[..., None] * Y_01[None, :]
    wx = xm[..., None] * WY_01[None, :]
    f = 1.0 / (np.exp(x) + 1.0)
    rat = np.where(uf[..., None] > 1e-12, x / np.where(uf[..., None] > 1e-12, uf[..., None], 1.0), 0.0)
    out = 1.0 - np.sum(wx * f * (1.0 - rat)**2, axis=-1) / np.log(2.0)
    return float(out[0]) if is_scalar else out.reshape(u_arr.shape)


z_asym = 2000.0
err_fv = abs(float(F_vert(z_asym)) - (6.0 * zeta(3) / (np.pi**2 * np.log(2.0))) / z_asym**2) / float(F_vert(z_asym))
err_fh = abs(float(F_horz(z_asym)) - (np.pi / (3.0 * np.log(2.0))) / z_asym) / float(F_horz(z_asym))
assert err_fv < 1e-5 and err_fh < 1e-3

U_PSI64, W_PSI64 = np.polynomial.legendre.leggauss(64)
PSI64 = 0.25 * np.pi * (U_PSI64 + 1.0)
WPSI64 = 0.5 * W_PSI64
max_duality_err = 0.0
for z_chk in [0.1, 0.5, 1.0, 5.0, 20.0, 100.0]:
    favg = float(np.sum(WPSI64 * (np.sin(PSI64)**2 * F_1D(0.5 * np.pi * z_chk * np.cos(PSI64))
                                  + np.cos(PSI64)**2 * F_1D(0.5 * np.pi * z_chk * np.sin(PSI64)))))
    max_duality_err = max(max_duality_err, abs(favg - float(F_horz(z_chk))))
assert max_duality_err < 2e-7, f"Sphere-Equator duality error: {max_duality_err}"
print(f"  Exact Sphere-Equator Duality max |<F_v(z;psi)>_psi - F_h(z)| = {max_duality_err:.2e} (<2e-7 PASS)")

U_PHI_C = (0.25 * np.pi) * (Y_01**3)
JAC_PHI_C = 3.0 * (Y_01**2)
S_XI = 2.4 * (GL_X + 1.0)
W_XI = 2.4 * GL_W


def bcs_delta(t_red):
    if t_red <= 0.0:
        return 1.0
    if t_red >= 1.0:
        return 0.0
    return float(np.tanh(1.74 * np.sqrt(1.0 / t_red - 1.0)))


def delta_k_local(t_red, ratio_2D_Tc, c6=0.0, h_over_D=0.0):
    T = t_red / (0.5 * ratio_2D_Tc)
    DT = bcs_delta(t_red)
    if T <= 0.0 or DT <= 0.0:
        return 0.0 if T <= 0.0 else -1.0
    phi = 0.25 * np.pi - U_PHI_C
    D_phi = DT * np.abs((1.0 - c6) * np.cos(2.0 * phi) + c6 * np.cos(6.0 * phi))
    xi = T * np.sinh(S_XI)
    E = np.sqrt(xi[:, None]**2 + D_phi[None, :]**2)
    u = E / (2.0 * T)
    sech2 = np.where(u < 40.0, 1.0 / np.cosh(np.minimum(u, 40.0))**2, 0.0)
    integ = np.sum(W_XI[:, None] * np.cosh(S_XI)[:, None] * 0.5 * sech2, axis=0)
    dk0 = -float(np.sum(WY_01 * JAC_PHI_C * integ))
    if h_over_D == 0.0:
        return dk0
    h = h_over_D * (DT**2)
    return dk0 + (2.0 * T / DT) * (np.log(2.0) - np.log(1.0 + np.exp(-min(h / T, 40.0))))


dk_chk = delta_k_local(0.002, 3.53, c6=0.0)
dk_ana = -2.0 * np.log(2.0) * (0.002 / (0.5 * 3.53))
assert abs(dk_chk / dk_ana - 1.0) < 1e-4

TH_Q = 0.25 * np.pi * (GL_X + 1.0)
Q_GRID = np.tan(TH_Q)
DQ_GRID = 0.25 * np.pi * GL_W / (np.cos(TH_Q)**2)

# Exact T=0 nonlocal Pippard kernel K0(q_tilde, phi_q) (Kosztin-Leggett Eq. 4, warning-free!)
TH_K0 = np.linspace(0.0, 2.0 * np.pi, 128, endpoint=False)
KZ_K0 = (np.arange(32) + 0.5) * np.pi / 32.0


def K0_pippard_grid(q_grid, kappa, phi_q, gap_type='v'):
    cos_a = np.cos(TH_K0 - phi_q)
    sin2_a = np.sin(TH_K0 - phi_q)**2
    if gap_type == 'v':
        f_gap = np.maximum(np.abs(np.cos(2.0 * TH_K0)), 1e-8)
        x = (0.5 * np.pi / kappa) * q_grid[:, None] * np.abs(cos_a)[None, :] / f_gap[None, :]
        xs = np.where(x > 1e-6, x, 1.0)
        g = np.where(x > 1e-6, np.arcsinh(xs) / (xs * np.sqrt(1.0 + xs**2)), 1.0 - (2.0 / 3.0) * x**2)
        return 2.0 * np.mean(sin2_a[None, :] * g, axis=1)
    f_gap = np.maximum(np.abs(np.sin(KZ_K0)), 1e-8)
    x = (0.5 * np.pi / kappa) * q_grid[:, None, None] * np.abs(cos_a)[None, :, None] / f_gap[None, None, :]
    xs = np.where(x > 1e-6, x, 1.0)
    g = np.where(x > 1e-6, np.arcsinh(xs) / (xs * np.sqrt(1.0 + xs**2)), 1.0 - (2.0 / 3.0) * x**2)
    return 2.0 * np.mean(sin2_a[None, :, None] * g, axis=(1, 2))


def make_psi_grid(n_psi=24, clustered=True):
    ux, wx = np.polynomial.legendre.leggauss(n_psi)
    u = 0.5 * (ux + 1.0)
    wu = 0.5 * wx
    if clustered:
        return 0.25 * np.pi * (u**3), 3.0 * (u**2) * wu
    return 0.25 * np.pi * u, wu


def nonlocal_dlambda(t_arr, bands, bc='spec', geom='flat100', use_K0=False):
    """Multi-sheet nonlocal Delta_lambda(T)/lambda_0 for surface Meissner screening.
    geom in {'flat100', 'equator', 'sphere3d'}; bc in {'spec', 'diff'}."""
    out = []
    psi_g, wpsi_g = make_psi_grid(n_psi=24, clustered=True)
    ut, wt = np.polynomial.legendre.leggauss(12)
    mu_g = 0.5 * (ut + 1.0)
    wmu_g = 0.5 * wt * 1.5 * (1.0 - mu_g**2)

    K0_cache = {}
    if use_K0 and geom == 'sphere3d':
        for im, mu in enumerate(mu_g):
            st = np.sqrt(1.0 - mu**2)
            for ip, psi in enumerate(psi_g):
                phi_q = psi + 0.25 * np.pi
                k0 = np.zeros_like(Q_GRID)
                for b in bands:
                    k0 += b['w'] * K0_pippard_grid(Q_GRID * st, b['kappa'], phi_q, b['type'])
                K0_cache[(im, ip)] = k0

    def eval_single_q(dK, K0=1.0):
        if bc == 'spec':
            return -(2.0 / np.pi) * float(np.sum(DQ_GRID * dK / ((K0 + Q_GRID**2) * (K0 + Q_GRID**2 + dK))))
        K = K0 + dK
        return np.pi / float(np.sum(DQ_GRID * np.log(1.0 + K / np.maximum(Q_GRID**2, 1e-30)))) - 1.0

    for t in t_arr:
        dks = [delta_k_local(t, b['ratio'], c6=b.get('c6', 0.0), h_over_D=b.get('h_over_D', 0.0)) for b in bands]
        z0s = [Q_GRID * (0.5 * b['ratio']) / (b['kappa'] * t) for b in bands]
        if geom == 'flat100':
            dK = np.zeros_like(Q_GRID)
            for b, dk, z0 in zip(bands, dks, z0s):
                Fn = F_vert(z0) if b['type'] == 'v' else F_horz(z0)
                dK += b['w'] * dk * Fn
            out.append(eval_single_q(dK))
        elif geom == 'equator':
            acc = 0.0
            for psi, wps in zip(psi_g, wpsi_g):
                dK = np.zeros_like(Q_GRID)
                for b, dk, z0 in zip(bands, dks, z0s):
                    if b['type'] == 'v':
                        Fn = (np.sin(psi)**2 * F_1D(0.5 * np.pi * z0 * np.cos(psi))
                              + np.cos(psi)**2 * F_1D(0.5 * np.pi * z0 * np.sin(psi)))
                    else:
                        Fn = F_horz(z0)
                    dK += b['w'] * dk * Fn
                acc += wps * eval_single_q(dK)
            out.append(acc)
        elif geom == 'sphere3d':
            acc = 0.0
            for im, (mu, wm) in enumerate(zip(mu_g, wmu_g)):
                st = np.sqrt(1.0 - mu**2)
                for ip, (psi, wps) in enumerate(zip(psi_g, wpsi_g)):
                    dK = np.zeros_like(Q_GRID)
                    for b, dk, z0 in zip(bands, dks, z0s):
                        zt = z0 * st
                        if b['type'] == 'v':
                            Fn = (np.sin(psi)**2 * F_1D(0.5 * np.pi * zt * np.cos(psi))
                                  + np.cos(psi)**2 * F_1D(0.5 * np.pi * zt * np.sin(psi)))
                        else:
                            Fn = F_horz(zt)
                        dK += b['w'] * dk * Fn
                    K0 = K0_cache[(im, ip)] if use_K0 else 1.0
                    acc += wm * wps * eval_single_q(dK, K0=K0)
            out.append(acc)
    return np.array(out)


def brandt_C(kappa):
    """Brandt (2003) exact GL interpolation for H_c1 = (Phi_0 / 4pi lam^2) C(kappa), Landaeta SM."""
    lk = np.log(kappa)
    alpha = 0.49693 + np.exp(-0.41477 - 0.775 * lk - 0.1303 * lk**2)
    return lk + alpha


C0_BRANDT = brandt_C(1.92)
LAM0_VORTEX = float(np.sqrt(np.exp(2.0 * C0_BRANDT) - 1.0))


def vortex_hc1_dlambda(t_arr, bands, Lam=LAM0_VORTEX, use_K0=False, invert='brandt', kap0=1.92, n_psi=32):
    """Exact 2D nonlocal single-vortex line energy H_c1(T) = 4pi eps_1(T) / Phi_0,
    inverted to Delta_lambda_eff(T)/lambda_0 via Brandt's C(kappa) formula (Landaeta Eq. 1)."""
    q_g = Lam * (Y_01**2)
    dq_g = Lam * 2.0 * Y_01 * WY_01
    psi_g, wpsi_g = make_psi_grid(n_psi=n_psi, clustered=True)
    if use_K0:
        K0_mat = np.zeros((len(psi_g), len(q_g)))
        for ip, psi in enumerate(psi_g):
            phi_q = psi + 0.25 * np.pi
            for b in bands:
                K0_mat[ip] += b['w'] * K0_pippard_grid(q_g, b['kappa'], phi_q, b['type'])
    else:
        K0_mat = np.ones((len(psi_g), len(q_g)))

    e1_0 = float(np.sum(wpsi_g[:, None] * dq_g[None, :] * q_g[None, :] * K0_mat / (q_g[None, :]**2 + K0_mat)))
    C0_val = brandt_C(kap0)
    out = []
    for t in t_arr:
        dks = [delta_k_local(t, b['ratio'], c6=b.get('c6', 0.0), h_over_D=b.get('h_over_D', 0.0)) for b in bands]
        e1_T = 0.0
        for ip, (psi, wps) in enumerate(zip(psi_g, wpsi_g)):
            dK = np.zeros_like(q_g)
            for b, dk in zip(bands, dks):
                z0 = q_g * (0.5 * b['ratio']) / (b['kappa'] * t)
                if b['type'] == 'v':
                    Fn = (np.sin(psi)**2 * F_1D(0.5 * np.pi * z0 * np.cos(psi))
                          + np.cos(psi)**2 * F_1D(0.5 * np.pi * z0 * np.sin(psi)))
                else:
                    Fn = F_horz(z0)
                dK += b['w'] * dk * Fn
            K_T = np.maximum(K0_mat[ip] + dK, 1e-12)
            e1_T += wps * float(np.sum(dq_g * q_g * K_T / (q_g**2 + K_T)))
        rat = e1_T / e1_0
        if invert == 'simple':
            out.append(1.0 / np.sqrt(rat) - 1.0)
        else:
            L = brentq(lambda x: (1.0 / x**2) * (brandt_C(kap0 * x) / C0_val) - rat, 0.99, 10.0)
            out.append(L - 1.0)
    return np.array(out), e1_0


def nl_metrics(t_arr, y_arr):
    m30 = t_arr <= 0.305
    n_eff = float(np.polyfit(np.log(t_arr[m30]), np.log(y_arr[m30]), 1)[0])
    i30 = int(np.argmin(np.abs(t_arr - 0.30)))
    C = float((y_arr[0] / t_arr[0]**2) / (y_arr[i30] / t_arr[i30]**2))
    A = float(np.sum(y_arr * t_arr**2) / np.sum(t_arr**4))
    return n_eff, C, A


def make_b1g_bands(Da, Db, Dg, c6g=0.0, gtype='v', mix_ab_h=False):
    sh_t = b_tamai['sh']
    tot_a = sum(sh_t[s]['sa'] for s in BERG_P)
    Dmap = {'alpha': Da, 'beta': Db, 'gamma': Dg}
    c6map = {'alpha': 0.0, 'beta': 0.0, 'gamma': c6g}
    bs = []
    for s in ('alpha', 'beta', 'gamma'):
        DJ = Dmap[s] * 1e-6 * E_CHG
        xi0_m = HBAR * sh_t[s]['v_rms'] / (np.pi * DJ)
        tp = ('h' if (mix_ab_h and s in ('alpha', 'beta')) else gtype)
        bs.append(dict(w=sh_t[s]['sa'] / tot_a, kappa=LAM0_EXP / xi0_m,
                       ratio=2.0 * DJ / (KB * TC_CLEAN), type=tp, c6=c6map[s]))
    return bs


ts_nl = np.linspace(0.04, 0.40, 19)
b320_v = make_b1g_bands(320, 320, 160, gtype='v')
b320_h = make_b1g_bands(320, 320, 160, gtype='h')
b320_m = make_b1g_bands(320, 320, 160, gtype='v', mix_ab_h=True)

# 3A: Surface Meissner Screening Audit (single-band AND multi-sheet (320,320,160) on sphere3d!)
print("  3A. Surface Meissner Screening Audit (Single-Band 3.16 & Multi-Sheet (320,320,160)):")
for lbl, bs, bc, gm, uk0 in [
    ("1-band 3.16 Flat [100] Vertical, specular",       [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], 'spec', 'flat100',  False),
    ("1-band 3.16 Flat [100] Vertical, diffuse",        [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], 'diff', 'flat100',  False),
    ("1-band 3.16 Equator Vertical avg, specular",      [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], 'spec', 'equator',  False),
    ("1-band 3.16 Equator Vertical avg, diffuse",       [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], 'diff', 'equator',  False),
    ("1-band 3.16 Flat/Cyl Horizontal, specular",       [dict(w=1.0, kappa=1.92, ratio=3.16, type='h')], 'spec', 'flat100',  False),
    ("1-band 3.16 Flat/Cyl Horizontal, diffuse",        [dict(w=1.0, kappa=1.92, ratio=3.16, type='h')], 'diff', 'flat100',  False),
    ("1-band 3.16 Sphere3D Vertical, spec (K0=1)",      [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], 'spec', 'sphere3d', False),
    ("1-band 3.16 Sphere3D Horizontal, spec (K0=1)",    [dict(w=1.0, kappa=1.92, ratio=3.16, type='h')], 'spec', 'sphere3d', False),
    ("(320,320,160) Flat [100] Vertical, spec",         b320_v,                                          'spec', 'flat100',  False),
    ("(320,320,160) Sphere3D Vertical, spec (K0=1)",    b320_v,                                          'spec', 'sphere3d', False),
    ("(320,320,160) Sphere3D Horizontal, spec (K0=1)",  b320_h,                                          'spec', 'sphere3d', False),
    ("(320,320,160) Sphere3D Vertical, exact K0",       b320_v,                                          'spec', 'sphere3d', True),
    ("(320,320,160) Sphere3D Horizontal, exact K0",     b320_h,                                          'spec', 'sphere3d', True),
]:
    y = nonlocal_dlambda(ts_nl, bs, bc=bc, geom=gm, use_K0=uk0)
    ne, C, A = nl_metrics(ts_nl, y)
    y30 = float(y[np.argmin(np.abs(ts_nl - 0.30))])
    print(f"    {lbl:48s} | n_eff={ne:.3f} | C={C:.3f} | A={A:.3f} | y(0.30)={y30:.4f}")

# 3B: Exact Bulk-Vortex H_c1(T) Duality & T^2 Theorem (what Landaeta et al. 2024 actually measured!)
print(f"\n  3B. Exact 2D Bulk-Vortex H_c1(T) Duality & T^2 Theorem (Brandt C(1.92)={C0_BRANDT:.4f}, Lam0={LAM0_VORTEX:.2f}):")
hc1_rat_th = C0_BRANDT / (2.0 * 1.92**2)
assert abs(hc1_rat_th - 13.9 / 67.0) < 1e-3
t_asym_v = np.array([0.002])
y_lo_v, e10_v = vortex_hc1_dlambda(t_asym_v, [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], Lam=LAM0_VORTEX, use_K0=False, invert='simple', n_psi=48)
y_lo_h, _ = vortex_hc1_dlambda(t_asym_v, [dict(w=1.0, kappa=1.92, ratio=3.16, type='h')], Lam=LAM0_VORTEX, use_K0=False, invert='simple', n_psi=48)
A_vort_ana = (0.5 / e10_v) * (np.pi / 3.0) * (np.arctan(LAM0_VORTEX) - LAM0_VORTEX / (1.0 + LAM0_VORTEX**2)) * 1.92 / (0.5 * 3.16)**2
err_vort_v = abs((y_lo_v[0] / t_asym_v[0]**2) / A_vort_ana - 1.0)
err_vort_h = abs((y_lo_h[0] / t_asym_v[0]**2) / A_vort_ana - 1.0)
assert err_vort_v < 2e-3 and err_vort_h < 2e-3
print(f"    Analytical low-T vortex T^2 asymptote check (t=0.002): A_ana={A_vort_ana:.6f} | "
      f"V={y_lo_v[0]/t_asym_v[0]**2:.6f} (err={100*err_vort_v:.2f}%) | H={y_lo_h[0]/t_asym_v[0]**2:.6f} (err={100*err_vort_h:.2f}%)")
for lbl, bs, Lam, uk0 in [
    ("1-band 3.16 Vertical   (K0=1, Lam=1.92)",       [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], 1.92,        False),
    ("1-band 3.16 Horizontal (K0=1, Lam=1.92)",       [dict(w=1.0, kappa=1.92, ratio=3.16, type='h')], 1.92,        False),
    ("1-band 3.16 Vertical   (K0=1, Lam=4.49)",       [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], LAM0_VORTEX, False),
    ("1-band 3.16 Horizontal (K0=1, Lam=4.49)",       [dict(w=1.0, kappa=1.92, ratio=3.16, type='h')], LAM0_VORTEX, False),
    ("(320,320,160) Vertical   (K0=1, Lam=4.49)",     b320_v,                                          LAM0_VORTEX, False),
    ("(320,320,160) Horizontal (K0=1, Lam=4.49)",     b320_h,                                          LAM0_VORTEX, False),
    ("(320,320,160) Mixed a+b H (K0=1, Lam=4.49)",    b320_m,                                          LAM0_VORTEX, False),
    ("1-band 3.16 Vertical   (exact K0, Lam=4.49)",   [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')], LAM0_VORTEX, True),
    ("1-band 3.16 Horizontal (exact K0, Lam=4.49)",   [dict(w=1.0, kappa=1.92, ratio=3.16, type='h')], LAM0_VORTEX, True),
    ("(320,320,160) Vertical   (exact K0, Lam=4.49)", b320_v,                                          LAM0_VORTEX, True),
    ("(320,320,160) Horizontal (exact K0, Lam=4.49)", b320_h,                                          LAM0_VORTEX, True),
    ("(320,320,160) Mixed a+b H (exact K0, Lam=4.49)",b320_m,                                          LAM0_VORTEX, True),
]:
    y, _ = vortex_hc1_dlambda(ts_nl, bs, Lam=Lam, use_K0=uk0, invert='brandt', n_psi=24)
    ne, C, A = nl_metrics(ts_nl, y)
    y30 = float(y[np.argmin(np.abs(ts_nl - 0.30))])
    print(f"    {lbl:48s} | n_eff={ne:.3f} | C={C:.3f} | A={A:.3f} | y(0.30)={y30:.4f}")

# 3C: Predictive Planar [100]-Facet Mixed-Node & OAST BFS Curves (for FUTURE clean prisms, NOT Landaeta's sphere!)
print("\n  3C. Predictive Planar [100]-Facet Mixed-Node Curves (Future Clean-Prism Test, NOT Landaeta Sphere):")
ref_v316 = nonlocal_dlambda(ts_nl, [dict(w=1.0, kappa=1.92, ratio=3.16, type='v')])
A_ref = float(np.sum(ref_v316 * ts_nl**2) / np.sum(ts_nl**4))
target_t2 = A_ref * ts_nl**2
for fh in [0.00, 0.19, 0.29, 0.52, 0.71, 1.00]:
    bs = ([dict(w=1.0 - fh, kappa=1.92, ratio=3.16, type='v')] if 1.0 - fh > 0 else []) + \
         ([dict(w=fh, kappa=1.92, ratio=3.16, type='h')] if fh > 0 else [])
    y_fix = nonlocal_dlambda(ts_nl, bs)
    ne, C, _ = nl_metrics(ts_nl, y_fix)
    def loss(r):
        bsf = ([dict(w=1.0 - fh, kappa=1.92, ratio=r, type='v')] if 1.0 - fh > 0 else []) + \
              ([dict(w=fh, kappa=1.92, ratio=r, type='h')] if fh > 0 else [])
        return float(np.mean((nonlocal_dlambda(ts_nl, bsf) - target_t2)**2))
    opt = minimize_scalar(loss, bounds=(2.5, 5.5), method='bounded')
    bsf = ([dict(w=1.0 - fh, kappa=1.92, ratio=opt.x, type='v')] if 1.0 - fh > 0 else []) + \
          ([dict(w=fh, kappa=1.92, ratio=opt.x, type='h')] if fh > 0 else [])
    y_opt = nonlocal_dlambda(ts_nl, bsf)
    rms_pct = 100.0 * np.sqrt(np.mean((y_opt - target_t2)**2)) / target_t2[-1]
    exc10 = 100.0 * (y_opt[3] / target_t2[3] - 1.0)
    print(f"    f_h={fh:4.2f} | n_eff={ne:.3f} | C={C:.3f} | best 2D/Tc={opt.x:.2f} | RMS/y(0.4)={rms_pct:.2f}% | exc@t=0.10={exc10:+.1f}%")

print("\n  3D. Predictive Planar [100]-Facet OAST BFS Cutoff (Future Clean-Prism Test):")
for h_rat, tag in [(0.000, "Uninflated horizontal (h=0)"),
                   (0.0022, "Suh Eg-stab OAST (h_max/D=0.0022)"),
                   (0.0060, "Suh DFT OAST (h_mean/D=0.0060)"),
                   (0.0200, "Suh DFT OAST (h_max/D=0.0200)")]:
    y_o = nonlocal_dlambda(ts_nl, [dict(w=1.0, kappa=1.92, ratio=3.16, type='h', h_over_D=h_rat)])
    ne, C, A = nl_metrics(ts_nl, y_o)
    print(f"    {tag:36s} | n_eff={ne:.3f} | C={C:.3f} | A={A:.3f}")


# ==============================================================================
# PILLAR 4: EQUAL-FOOTING 3D UNITARY SCTA AUDIT (H=0 & H||c), DEEP MINIMA & SENSITIVITY
# ==============================================================================
print("\n" + "=" * 84)
print("PILLAR 4: EQUAL-FOOTING 3D UNITARY SCTA (H=0 & H||c), DEEP MINIMA & GAP-RATIO SCAN")
print("=" * 84)

GAMMA_E = 0.5772156649015329
GAMMA_C_OVER_TC0 = np.pi / (2.0 * np.exp(GAMMA_E))
D0_OVER_GC = 4.0 / np.sqrt(np.e)  # Exact weak-coupling d-wave Delta_0(0)/Gamma_c = 2.42612
GC_UEV = GAMMA_C_OVER_TC0 * KB * TC_CLEAN / E_CHG * 1e6
D0_WC_UEV = D0_OVER_GC * GC_UEV   # 276.58 ueV


def ag_gamma_from_tc(tc_ratio):
    target = np.log(1.0 / tc_ratio)
    return brentq(lambda g: digamma(0.5 + g / (2.0 * np.pi * tc_ratio)) - digamma(0.5) - target,
                  1e-8, 0.999 * GAMMA_C_OVER_TC0)


x_suz1 = ag_gamma_from_tc(1.44 / 1.50) / GAMMA_C_OVER_TC0
x_has12 = ag_gamma_from_tc(1.20 / 1.50) / GAMMA_C_OVER_TC0
GN_suz1 = x_suz1 * GC_UEV
GN_has12 = x_has12 * GC_UEV

# Exact self-consistent zero-T unitary BCS gap suppression Delta(Gamma_N)/Delta(0)
TH_WN = 0.5 * np.pi * Y_01
WN_BCS = np.tan(TH_WN)
DWN_BCS = 0.5 * np.pi * WY_01 / (np.cos(TH_WN)**2)
PH_BCS = (np.arange(128) + 0.5) * (0.25 * np.pi) / 128.0
F_BCS = np.cos(2.0 * PH_BCS)


def exact_bcs_suppression(x_ratio):
    Gc = np.sqrt(np.e) / 4.0
    GN = x_ratio * Gc
    def solve_wt(wn, D):
        wt = max(wn, 1e-6)
        for _ in range(100):
            g0 = float(np.mean(wt / np.sqrt(wt**2 + (D * F_BCS)**2)))
            wt_new = wn + GN / g0
            if abs(wt_new - wt) < 1e-12 * (1.0 + wt):
                return wt_new
            wt = 0.5 * (wt + wt_new)
        return wt
    def gap_eq(D):
        acc = 0.0
        for wn, dw in zip(WN_BCS, DWN_BCS):
            wt = solve_wt(wn, D)
            acc += dw * (float(np.mean(F_BCS**2 / np.sqrt(wt**2 + (D * F_BCS)**2)))
                         - float(np.mean(F_BCS**2 / np.sqrt(wn**2 + F_BCS**2))))
        return acc
    return brentq(gap_eq, 0.05, 1.0, xtol=1e-9)


sup_suz1 = exact_bcs_suppression(x_suz1)
sup_017 = exact_bcs_suppression(0.17)
sup_has12 = exact_bcs_suppression(x_has12)
print(f"  Exact AG disorder ratios: Suz#1 (1.44K) x={x_suz1:.4f} (GN={GN_suz1:.2f} ueV) | "
      f"Hassinger (1.20K) x={x_has12:.4f} (GN={GN_has12:.2f} ueV)")
print(f"  Exact self-consistent unitary BCS Delta(Gamma_N)/Delta(0): Suz#1={sup_suz1:.5f} | "
      f"x=0.17: {sup_017:.5f} | Hass12={sup_has12:.5f} (GC={GC_UEV:.2f}, D0_wc={D0_WC_UEV:.2f} ueV)")


def solve_unitary_gamma(Gamma_N, D_arr, h_arr=0.0):
    def f(gam):
        z = gam + 1j * h_arr
        s = np.sqrt(D_arr**2 + z**2)
        s = np.where(np.real(s) < 0.0, -s, s)
        return gam * float(np.mean(np.real(z / s))) - Gamma_N
    return brentq(f, 1e-10, max(10.0 * Gamma_N, 10.0 * float(np.max(D_arr))), xtol=1e-12)


# 4A: Deep vertical minima R = Delta_min / Delta_max bound in exact unitary SCTA
phis_u = (np.arange(1024) + 0.5) * (0.5 * np.pi) / 1024.0
print("\n  4A. Deep Vertical Gap Minima Bound (R = Delta_min / Delta_max) in Exact Unitary SCTA:")
ref_scta = {}
for R in [0.00, 0.02, 0.05, 0.08, 0.10, 0.15, 0.20]:
    row = []
    for xg, sup in ((x_suz1, sup_suz1), (0.17, sup_017), (x_has12, sup_has12)):
        D_sc = D0_OVER_GC * sup
        D_arr = D_sc * np.sqrt((1.0 - R**2) * np.cos(2.0 * phis_u)**2 + R**2)
        gam = solve_unitary_gamma(xg, D_arr)
        k_val = float(np.mean(2.0 * tau_eff_exact(D_arr, 0.0, gam)))
        if R == 0.0:
            ref_scta[xg] = k_val
        row.append((k_val / ref_scta[xg], gam / D_sc))
    print(f"    R={R:4.2f} | Suz#1 (0.057): {row[0][0]:.3f} (g/D={row[0][1]:.3f}) | "
          f"Suz#2 (0.17): {row[1][0]:.3f} | Hass 1.2K (0.279): {row[2][0]:.3f} (g/D={row[2][1]:.3f})")

# 4B: Equal-Footing 3D Unitary SCTA Across ALL Candidates on Bergemann + Tamai FS
def build_berg_fs_grid(n_phi, n_kap):
    phis = (np.arange(n_phi) + 0.5) * 2.0 * np.pi / n_phi
    kaps = (np.arange(n_kap) + 0.5) * np.pi / n_kap
    P, K = np.meshgrid(phis, kaps, indexing='ij')
    c4_map = {'alpha': 0.0, 'beta': +0.08, 'gamma': -0.35}
    fs = {}
    tot_N = tot_sa = tot_sc = 0.0
    for s, p in BERG_P.items():
        v0 = HBAR * p['k00'] / (p['m'] * M_E)
        vp = v0 * (1.0 + c4_map[s] * np.cos(4.0 * P))
        dk_dkap = (-p['k01'] * np.sin(K) - 2.0 * p['k02'] * np.sin(2.0 * K)
                   - p['k21'] * np.sin(2.0 * P) * np.sin(K)
                   - p['k41'] * np.cos(4.0 * P) * np.sin(K)
                   - 2.0 * p['k42'] * np.cos(4.0 * P) * np.sin(2.0 * K))
        vz = -vp * D_LAT * dk_dkap
        w_raw = 1.0 / (1.0 + c4_map[s] * np.cos(4.0 * P))
        w = w_raw / np.mean(w_raw)
        N_s = (p['m'] * M_E) / (2.0 * np.pi * HBAR**2 * D_LAT)
        sa = N_s * float(np.mean(w * 0.5 * vp**2))
        sc = N_s * float(np.mean(w * vz**2))
        fs[s] = dict(N=N_s, w=w, vp=vp, vz=vz, sa=sa, sc=sc, v_rms=float(np.sqrt(np.mean(w * vp**2))))
        tot_N += N_s
        tot_sa += sa
        tot_sc += sc
    return phis, kaps, P, K, fs, tot_N, tot_sa, tot_sc


PH128, KP128, P128, K128, FS128, TN128, TSA128, TSC128 = build_berg_fs_grid(128, 128)
PH64, KP32, P64, K64, FS64, TN64, TSA64, TSC64 = build_berg_fs_grid(64, 32)


def eval_scta_3d(D0_dict, GN_ueV, sup, fs, tot_N, h0_dict=None):
    D_dict = {s: sup * D0_dict[s] for s in ('alpha', 'beta', 'gamma')}
    h_dict = {s: 0.0 for s in ('alpha', 'beta', 'gamma')} if h0_dict is None else {s: (sup**2) * h0_dict[s] for s in ('alpha', 'beta', 'gamma')}
    def f(gam):
        g0 = 0.0
        for s in ('alpha', 'beta', 'gamma'):
            z = gam + 1j * h_dict[s]
            sq = np.sqrt(D_dict[s]**2 + z**2)
            sq = np.where(np.real(sq) < 0.0, -sq, sq)
            g0 += (fs[s]['N'] / tot_N) * float(np.mean(fs[s]['w'] * np.real(z / sq)))
        return gam * g0 - GN_ueV
    dmax = max(float(np.max(D_dict[s])) for s in ('alpha', 'beta', 'gamma'))
    gam = brentq(f, 1e-9, max(20.0 * GN_ueV, 10.0 * dmax), xtol=1e-11)
    pref = HBAR / (1e-6 * E_CHG)
    tau_N = HBAR / (2.0 * GN_ueV * 1e-6 * E_CHG)
    ka_s, kc_s = {}, {}
    for s in ('alpha', 'beta', 'gamma'):
        te = pref * tau_eff_exact(D_dict[s], h_dict[s], gam)
        ka_s[s] = (np.pi**2 * KB**2 / 3.0) * 2.0 * fs[s]['N'] * float(np.mean(fs[s]['w'] * 0.5 * fs[s]['vp']**2 * te)) * 10.0
        kc_s[s] = (np.pi**2 * KB**2 / 3.0) * 2.0 * fs[s]['N'] * float(np.mean(fs[s]['w'] * fs[s]['vz']**2 * te)) * 1e4
    kaN_s = {s: (np.pi**2 * KB**2 / 3.0) * 2.0 * fs[s]['sa'] * tau_N * 10.0 for s in ('alpha', 'beta', 'gamma')}
    kcN_s = {s: (np.pi**2 * KB**2 / 3.0) * 2.0 * fs[s]['sc'] * tau_N * 1e4  for s in ('alpha', 'beta', 'gamma')}
    ka0 = sum(ka_s.values())
    kc0 = sum(kc_s.values())
    ka_rat = ka0 / sum(kaN_s.values())
    kc_rat = kc0 / sum(kcN_s.values())
    wa_b03 = {'alpha': 0.18, 'beta': 0.37, 'gamma': 0.45}
    ka_rat_b03 = sum(wa_b03[s] * (ka_s[s] / kaN_s[s]) for s in ('alpha', 'beta', 'gamma'))
    d2 = sum((fs[s]['N'] / tot_N) * float(np.mean(fs[s]['w'] * D0_dict[s]**2)) for s in ('alpha', 'beta', 'gamma'))
    d4 = sum((fs[s]['N'] / tot_N) * float(np.mean(fs[s]['w'] * D0_dict[s]**4)) for s in ('alpha', 'beta', 'gamma'))
    return dict(ka0=ka0, kc0=kc0, ka_rat=ka_rat, kc_rat=kc_rat,
                Rca_eq=kc_rat / ka_rat, Rca_b03=kc_rat / ka_rat_b03,
                gam=gam, dC=1.426 * d2**2 / d4, ka_s=ka_s, kc_s=kc_s)


def suh_oast_profiles_on_grid(p, D0_meV, phis_g, kaps_g):
    shs = trace_fs_3d_vec(lambda x, y, z: suh_H0(x, y, z, p), phis_g, 2.0 * kaps_g)
    D_ueV, h_ueV = {}, {}
    for s in ('alpha', 'beta', 'gamma'):
        sh = shs[s]
        E, U = np.linalg.eigh(suh_H0(sh['kx'], sh['ky'], sh['kz'], p))
        b = sh['bidx']
        U_n = U[..., b:b + 2]
        D_nn = np.einsum('...ia,ij,...jb->...ab', U_n.conj(), D_OAST_EG, U_n.conj())
        g_unit = np.sqrt(0.5 * np.real(np.einsum('...ab,...ab->...', D_nn.conj(), D_nn)))
        other_idx = [j for j in range(6) if j not in (b, b + 1)]
        U_o, E_o = U[..., other_idx], E[..., other_idx]
        D_no = np.einsum('...ia,ij,...jb->...ab', U_n.conj(), D_OAST_EG, U_o.conj())
        M_eff = np.einsum('...am,...bm,...m->...ab', D_no, D_no.conj(), 1.0 / E_o)
        ev_m = np.linalg.eigvalsh(M_eff)
        h_unit = 0.5 * np.abs(ev_m[..., 1] - ev_m[..., 0])
        D_ueV[s] = D0_meV * g_unit * 1e3
        h_ueV[s] = (D0_meV**2) * h_unit * 1e3
    return D_ueV, h_ueV


suh_dft_D64, suh_dft_h64 = suh_oast_profiles_on_grid(SUH_DFT, oast_dft['D0'], PH64, KP32)
suh_eg_D64,  suh_eg_h64  = suh_oast_profiles_on_grid(SUH_EG,  oast_eg['D0'],  PH64, KP32)

tauN_h12 = HBAR / (2.0 * GN_has12 * 1e-6 * E_CHG)
kaN_h12 = (np.pi**2 * KB**2 / 3.0) * 2.0 * TSA128 * tauN_h12 * 10.0
kcN_h12 = (np.pi**2 * KB**2 / 3.0) * 2.0 * TSC128 * tauN_h12 * 1e4
print(f"\n  4B. Equal-Footing 3D Unitary SCTA on Bergemann+Tamai FS (H=0; Drude kaN={kaN_h12:.1f}, kcN={kcN_h12:.1f} vs exp 67+-7):")
hdr_4b = (f"    {'Candidate':34s} | {'Suz1 ka0':8s} {'kc0':5s} {'Rca':5s} | "
          f"{'H12 ka0':7s} {'kc0':5s} {'kc/N':6s} {'Rca(eq/B03)':11s} | "
          f"{'zR(eq/B03)':11s} {'z(kc0)':6s} {'z(kc/N)':7s} | {'dC/gTc':6s}")
print(hdr_4b)
print("    " + "-" * (len(hdr_4b) - 4))

def ugap(D0, prof):
    return {s: D0 * prof for s in ('alpha', 'beta', 'gamma')}

def b1g_g(Da, Db, Dg, Pm, R=0.0):
    f = np.sqrt((1.0 - R**2) * np.cos(2.0 * Pm)**2 + R**2)
    return {'alpha': Da * f, 'beta': Db * f, 'gamma': Dg * f}

def b1g_ab_g(Da, Db, Dg, Pm):
    f = np.abs(np.cos(2.0 * Pm))
    return {'alpha': Da * f, 'beta': Db * f, 'gamma': Dg * np.ones_like(Pm)}

def b2g_g(Da, Db, Dg, Pm):
    f = np.abs(np.sin(2.0 * Pm))
    return {'alpha': Da * f, 'beta': Db * f, 'gamma': Dg * f}


scta_results = {}
cands_4b = [
    ("Mirror Eg |sin(ckz/2)| (277)",      ugap(D0_WC_UEV, np.abs(np.sin(K128))),    None,        FS128, TN128),
    ("Mirror Eg |sin(ckz/2)| (350)",      ugap(350.0, np.abs(np.sin(K128))),        None,        FS128, TN128),
    ("Mirror Eg + BFS h/D=0.02 (277)",    ugap(D0_WC_UEV, np.abs(np.sin(K128))),    ugap(0.02 * D0_WC_UEV, np.ones_like(K128)), FS128, TN128),
    ("Suh DFT OAST [5,3]+i[6,3] (350)",   suh_dft_D64,                              suh_dft_h64, FS64,  TN64),
    ("Suh Eg-stab OAST (350)",            suh_eg_D64,                               suh_eg_h64,  FS64,  TN64),
    ("Off-mirror A1g |cos(ckz)| (277)",   ugap(D0_WC_UEV, np.abs(np.cos(2 * K128))),None,        FS128, TN128),
    ("Off-mirror A1g |cos(ckz)| (350)",   ugap(350.0, np.abs(np.cos(2 * K128))),    None,        FS128, TN128),
    ("Off-mirror A1g |cos(ckz/2)|(277)",  ugap(D0_WC_UEV, np.abs(np.cos(K128))),    None,        FS128, TN128),
    ("B1g uniform (277)",                 b1g_g(D0_WC_UEV, D0_WC_UEV, D0_WC_UEV, P128), None,    FS128, TN128),
    ("B1g uniform (350)",                 b1g_g(350, 350, 350, P128),               None,        FS128, TN128),
    ("B1g (320,320,160) [chosen 1/2]",    b1g_g(320, 320, 160, P128),               None,        FS128, TN128),
    ("B1g (320,320,160) R=0.05",          b1g_g(320, 320, 160, P128, R=0.05),       None,        FS128, TN128),
    ("B1g (320,320,160) R=0.10",          b1g_g(320, 320, 160, P128, R=0.10),       None,        FS128, TN128),
    ("B1g (320,320,160) a+b only",        b1g_ab_g(320, 320, 160, P128),            None,        FS128, TN128),
    ("B2g uniform (277)",                 b2g_g(D0_WC_UEV, D0_WC_UEV, D0_WC_UEV, P128), None,    FS128, TN128),
    ("B2g (320,320,160)",                 b2g_g(320, 320, 160, P128),               None,        FS128, TN128),
]
for name, D0, h0, fsm, tnm in cands_4b:
    r1 = eval_scta_3d(D0, GN_suz1, sup_suz1, fsm, tnm, h0_dict=h0)
    r2 = eval_scta_3d(D0, GN_has12, sup_has12, fsm, tnm, h0_dict=h0)
    scta_results[name] = (r1, r2)
    zRe = (r2['Rca_eq'] - 0.75) / 0.40
    zRb = (r2['Rca_b03'] - 0.75) / 0.40
    zkc = (r2['kc0'] - 10.0) / 5.0
    zkn = (r2['kc_rat'] - 0.15) / 0.08
    print(f"    {name:34s} | {r1['ka0']:8.1f} {r1['kc0']:5.2f} {r1['Rca_eq']:5.3f} | "
          f"{r2['ka0']:7.1f} {r2['kc0']:5.2f} {r2['kc_rat']:6.4f} {r2['Rca_eq']:5.3f}/{r2['Rca_b03']:5.3f} | "
          f"{zRe:+5.2f}/{zRb:+5.2f} {zkc:+6.2f} {zkn:+7.2f} | {r2['dC']:6.3f}")

# Assert exact 1D-equivalent ka0 identity between |sin(ckz/2)| and |cos(ckz)| (<0.1% mesh convergence check!)
ka_eg_s1 = scta_results["Mirror Eg |sin(ckz/2)| (277)"][0]['ka0']
ka_a1_s1 = scta_results["Off-mirror A1g |cos(ckz)| (277)"][0]['ka0']
assert abs(ka_eg_s1 - ka_a1_s1) / ka_eg_s1 < 1e-3, f"Mesh mismatch sin vs cos2: {ka_eg_s1} vs {ka_a1_s1}"
# Assert BFS changes Hassinger 1.2K mirror-Eg kc0 by < 0.2%
kc_nobfs = scta_results["Mirror Eg |sin(ckz/2)| (277)"][1]['kc0']
kc_wbfs  = scta_results["Mirror Eg + BFS h/D=0.02 (277)"][1]['kc0']
assert abs(kc_wbfs - kc_nobfs) / kc_nobfs < 2e-3

# 4C: Equal-Footing Finite-Field H || c Volovik-Doppler SCTA at Hassinger 1.2K (Fig. 5)
HC2_H12 = 0.055  # Tesla (Hassinger 1.2K crystal, Fig. 5)
XI_H12 = np.sqrt(PHI0 / (2.0 * np.pi * HC2_H12))
print(f"\n  4C. Equal-Footing Finite-Field H || c Volovik-Doppler SCTA at Hassinger 1.2K (Hc2=55 mT, xi={XI_H12*1e9:.1f} nm):")
print("      Hassinger Fig. 5 targets: H/Hc2=0.18 -> 0.34+-0.07 | H/Hc2=0.36 -> 0.44+-0.07 | H/Hc2=0.55 -> 0.58+-0.07")


def eval_volovik_kc(D0_dict, h_over_hc2, c_dop=1.0):
    H = h_over_hc2 * HC2_H12
    R_v = np.sqrt(PHI0 / (np.pi * H))
    r2_g = np.linspace(XI_H12**2, R_v**2, 8)
    r_g = np.sqrt(0.5 * (r2_g[:-1] + r2_g[1:]))
    th_g = (np.arange(6) + 0.5) * (0.5 * np.pi) / 6.0
    D_dict = {s: sup_has12 * D0_dict[s] for s in ('alpha', 'beta', 'gamma')}
    hv_ueV_m = {s: (0.5 * HBAR * FS64[s]['vp']) / (1e-6 * E_CHG) for s in ('alpha', 'beta', 'gamma')}
    def f_gam(gam):
        g0 = 0.0
        for r in r_g:
            for th in th_g:
                st = np.sin(th)
                for s in ('alpha', 'beta', 'gamma'):
                    Ed = c_dop * hv_ueV_m[s] * st / r
                    z = gam + 1j * Ed
                    sq = np.sqrt(D_dict[s]**2 + z**2)
                    sq = np.where(np.real(sq) < 0.0, -sq, sq)
                    g0 += (FS64[s]['N'] / TN64) * float(np.mean(FS64[s]['w'] * np.real(z / sq)))
        return gam * (g0 / (len(r_g) * len(th_g))) - GN_has12
    dmax = max(float(np.max(D_dict[s])) for s in ('alpha', 'beta', 'gamma'))
    gam = brentq(f_gam, 1e-8, max(20.0 * GN_has12, 10.0 * dmax), xtol=1e-9)
    kc_num = 0.0
    for r in r_g:
        for th in th_g:
            st = np.sin(th)
            for s in ('alpha', 'beta', 'gamma'):
                Ed = c_dop * hv_ueV_m[s] * st / r
                tr = 2.0 * GN_has12 * tau_eff_exact(D_dict[s], Ed, gam)
                kc_num += (FS64[s]['sc'] / TSC64) * float(np.mean(FS64[s]['w'] * FS64[s]['vz']**2 * tr)) / (FS64[s]['sc'] / FS64[s]['N'])
    kc_ext = kc_num / (len(r_g) * len(th_g))
    f_core = XI_H12**2 / R_v**2
    return kc_ext, (1.0 - f_core) * kc_ext + f_core


print(f"    {'Candidate':32s} | {'H=0.18 ext (c=0.7/1.0/1.3)':26s} | {'H=0.18 +core (c=1.0)':20s} | {'H=0.36 (ext/tot)':16s}")
for name, D0 in [
    ("Mirror Eg |sin(ckz/2)| (277)",    ugap(D0_WC_UEV, np.abs(np.sin(K64)))),
    ("Mirror Eg |sin(ckz/2)| (350)",    ugap(350.0, np.abs(np.sin(K64)))),
    ("Suh DFT OAST (350)",              suh_dft_D64),
    ("Suh Eg-stab OAST (350)",          suh_eg_D64),
    ("Off-mirror A1g |cos(ckz)| (277)", ugap(D0_WC_UEV, np.abs(np.cos(2 * K64)))),
    ("B1g uniform (277)",               b1g_g(D0_WC_UEV, D0_WC_UEV, D0_WC_UEV, P64)),
    ("B1g (320,320,160)",               b1g_g(320, 320, 160, P64)),
    ("B2g uniform (277)",               b2g_g(D0_WC_UEV, D0_WC_UEV, D0_WC_UEV, P64)),
]:
    e07, _ = eval_volovik_kc(D0, 0.18, c_dop=0.7)
    e10, t10 = eval_volovik_kc(D0, 0.18, c_dop=1.0)
    e13, _ = eval_volovik_kc(D0, 0.18, c_dop=1.3)
    e36, t36 = eval_volovik_kc(D0, 0.36, c_dop=1.0)
    print(f"    {name:32s} | {e07:.3f} / {e10:.3f} / {e13:.3f}         | {t10:.3f} (z={(t10-0.34)/0.07:+.2f})      | {e36:.3f} / {t36:.3f}")

# 4D: Sensitivity Scan over Chosen Phenomenological Gap Ratio Delta_gamma / Delta_{a,b}
def exact_spec_heat_ratio(t_over_d0):
    ps = (np.arange(512) + 0.5) * (0.5 * np.pi) / 512.0
    Dp = np.abs(np.cos(2.0 * ps))
    def int_xi(xi):
        E = np.sqrt(xi**2 + Dp**2)
        u = E / (2.0 * t_over_d0)
        s2 = np.where(u < 30.0, 1.0 / np.cosh(np.minimum(u, 30.0))**2, 0.0)
        return float(np.mean((xi**2 + Dp**2) * s2))
    val, _ = quad(int_xi, 0.0, 25.0 * t_over_d0, limit=200)
    return (3.0 / (2.0 * np.pi**2 * t_over_d0**3)) * val


c_num = exact_spec_heat_ratio(0.01)
c_ana = (27.0 * zeta(3) / np.pi**2) * 0.01
assert abs(c_num / c_ana - 1.0) < 1e-3

print("\n  4D. Sensitivity Scan over Chosen Input Ratio Delta_gamma / Delta_{a,b} (B1g, Da=Db=320 ueV, vs c6g=0.14):")
print("    Model (Da,Db,Dg;c6g) | xi0 (a,b,g) nm   | H12 ka0 kc0  Rca(eq/B03) | alpC | dC/gTc | n_sph3d | n_vort | n_pred[100]")
for Da, Db, Dg, c6g, tag in [
    (320, 320,  96, 0.00, "Dg/Dab=0.30 (96)"),
    (320, 320, 128, 0.00, "Dg/Dab=0.40 (128)"),
    (320, 320, 160, 0.00, "Dg/Dab=0.50 (160)*"),
    (320, 320, 192, 0.00, "Dg/Dab=0.60 (192)"),
    (320, 320, 256, 0.00, "Dg/Dab=0.80 (256)"),
    (320, 320, 320, 0.00, "Dg/Dab=1.00 (320)"),
    (350, 350, 350, 0.14, "Unif350 c6g=0.14"),
]:
    Dmap = {'alpha': Da, 'beta': Db, 'gamma': Dg}
    c6map = {'alpha': 0.0, 'beta': 0.0, 'gamma': c6g}
    D0_m = {s: Dmap[s] * np.abs((1.0 - c6map[s]) * np.cos(2.0 * P128) + c6map[s] * np.cos(6.0 * P128))
            for s in ('alpha', 'beta', 'gamma')}
    r_h12 = eval_scta_3d(D0_m, GN_has12, sup_has12, FS128, TN128)
    xi_s = {}
    alpha_C = 0.0
    for s in ('alpha', 'beta', 'gamma'):
        mu = 2.0 - 8.0 * c6map[s]
        DJ = Dmap[s] * 1e-6 * E_CHG
        xi_s[s] = (HBAR * FS128[s]['v_rms'] / (np.pi * DJ)) * 1e9
        alpha_C += GAMMA_N_EXP * (27.0 * zeta(3) / np.pi**2) * (FS128[s]['N'] / TN128) * (2.0 / mu) * (KB / DJ)
    bs_nl = make_b1g_bands(Da, Db, Dg, c6g=c6g, gtype='v')
    ne_sph, _, _ = nl_metrics(ts_nl, nonlocal_dlambda(ts_nl, bs_nl, bc='spec', geom='sphere3d'))
    yv, _ = vortex_hc1_dlambda(ts_nl, bs_nl, Lam=LAM0_VORTEX, use_K0=False, invert='brandt', n_psi=24)
    ne_vrt, _, _ = nl_metrics(ts_nl, yv)
    ne_f100, _, _ = nl_metrics(ts_nl, nonlocal_dlambda(ts_nl, bs_nl, bc='spec', geom='flat100'))
    print(f"    {tag:20s} | ({xi_s['alpha']:4.1f},{xi_s['beta']:4.1f},{xi_s['gamma']:5.1f}) | "
          f"{r_h12['ka0']:7.1f} {r_h12['kc0']:4.1f} {r_h12['Rca_eq']:5.2f}/{r_h12['Rca_b03']:4.2f}  | "
          f"{alpha_C:4.1f} | {r_h12['dC']:6.3f} |   {ne_sph:.3f} |  {ne_vrt:.3f} |       {ne_f100:.3f}")
print("    Measured targets     | xi0 ~ 70 nm       |  20+-2  10+5 0.75+-0.40  | 52.7 |  ~0.70 |  N/A*   | ~1.9-2 |  (future test)")


# ==============================================================================
# PILLAR 5: 3D SOC SPIN SUSCEPTIBILITY (KNIGHT SHIFT) & 3D FS-NESTING INS
# ==============================================================================
print("\n" + "=" * 84)
print("PILLAR 5: 12-BAND BdG KNIGHT SHIFT & 3D FS-NESTING INS COHERENCE FACTORS")
print("=" * 84)

Sx6, Sz6 = M_MAT[(0, 1)], M_MAT[(0, 3)]


def normal_pauli_vv_decomp(label, p, nk_xy=48, nk_z=12, kT=10.0):
    ks = (np.arange(nk_xy) + 0.5) * 2.0 * np.pi / nk_xy - np.pi
    kzs = (np.arange(nk_z) + 0.5) * 4.0 * np.pi / nk_z
    KX, KY, KZ = np.meshgrid(ks, ks, kzs, indexing='ij')
    E, U = np.linalg.eigh(suh_H0(KX, KY, KZ, p))
    E = E.reshape(-1, 6)
    U = U.reshape(-1, 6, 6)
    xf = np.clip(E / kT, -50.0, 50.0)
    f = 1.0 / (np.exp(xf) + 1.0)
    df = -f * (1.0 - f) / kT
    dE = E[:, :, None] - E[:, None, :]
    dfd = f[:, :, None] - f[:, None, :]
    rat = np.where(np.abs(dE) < 1e-6, df[:, :, None], dfd / np.where(np.abs(dE) < 1e-6, 1.0, dE))
    intra_mask = np.zeros((6, 6), dtype=bool)
    for b in (0, 2, 4):
        intra_mask[b:b + 2, b:b + 2] = True
    out = {}
    for nm, S6 in (('xx', Sx6), ('zz', Sz6)):
        Se = np.einsum('nki,kl,nlj->nij', U.conj(), S6, U)
        W = np.abs(Se)**2 * (-rat)
        cp = float(np.mean(np.sum(W * intra_mask[None, :, :], axis=(1, 2))))
        cv = float(np.mean(np.sum(W * (~intra_mask)[None, :, :], axis=(1, 2))))
        out[nm] = (cp, cv, cv / (cp + cv))
    print(f"  [{label:22s}] Bare Van Vleck share: xx={100*out['xx'][2]:.1f}%, zz={100*out['zz'][2]:.1f}% | "
          f"Pauli aniso zz/xx={out['zz'][0]/out['xx'][0]:.3f}")
    return out


print("  5A. Exact 3D Kubo Pauli vs Interband Van Vleck Decomposition (Suh 2020):")
normal_pauli_vv_decomp("Suh Table S2 DFT", SUH_DFT)
normal_pauli_vv_decomp("Suh Eg-stabilized", SUH_EG)
normal_pauli_vv_decomp("Suh 2x SOC (Tamai)", SUH_2SOC)

Sx12 = np.block([[Sx6, np.zeros((6, 6))], [np.zeros((6, 6)), -Sx6.T]])
Sz12 = np.block([[Sz6, np.zeros((6, 6))], [np.zeros((6, 6)), -Sz6.T]])
A_XI = 0.002
B_XI = np.arcsinh(8.0 / A_XI)
GL48_X, GL48_W = np.polynomial.legendre.leggauss(48)
XIS_48 = A_XI * np.sinh(B_XI * GL48_X)
WXIS_48 = GL48_W * A_XI * B_XI * np.cosh(B_XI * GL48_X)


def bdg_fs_knight_shift(p, D0_oast, kT=0.002, n_phi=16, n_kz=24):
    phis = (np.arange(n_phi) + 0.5) * 2.0 * np.pi / n_phi
    kzs = (np.arange(n_kz) + 0.5) * 2.0 * np.pi / n_kz
    shs = trace_fs_3d_vec(lambda x, y, z: suh_H0(x, y, z, p), phis, kzs)
    cache = []
    chiNx = chiNz = 0.0
    for s in ('alpha', 'beta', 'gamma'):
        sh = shs[s]
        kx, ky, kz, w0 = sh['kx'].ravel(), sh['ky'].ravel(), sh['kz'].ravel(), sh['w'].ravel()
        H0p = suh_H0(kx, ky, kz, p)
        H0m = suh_H0(-kx, -ky, -kz, p)
        _, U0 = np.linalg.eigh(H0p)
        Un = U0[:, :, sh['bidx']:sh['bidx'] + 2]
        sxn = np.einsum('nia,ij,njb->nab', Un.conj(), Sx6, Un)
        szn = np.einsum('nia,ij,njb->nab', Un.conj(), Sz6, Un)
        chiNx += float(np.sum(w0 * np.real(np.einsum('nab,nba->n', sxn, sxn))))
        chiNz += float(np.sum(w0 * np.real(np.einsum('nab,nba->n', szn, szn))))
        cache.append((kx, ky, kz, w0, H0p, np.swapaxes(H0m, -1, -2)))

    def eval_pairing(D_fn):
        cx = cz = 0.0
        I6 = np.eye(6, dtype=complex)[None, :, :]
        for kx, ky, kz, w0, H0p, HmT in cache:
            N = len(kx)
            Dk = D_fn(kx, ky, kz)
            Hbdg = np.zeros((N, 12, 12), dtype=complex)
            Hbdg[:, :6, 6:] = Dk
            Hbdg[:, 6:, :6] = np.swapaxes(Dk.conj(), -1, -2)
            for xi, wxi in zip(XIS_48, WXIS_48):
                Hbdg[:, :6, :6] = H0p + xi * I6
                Hbdg[:, 6:, 6:] = -(HmT + xi * I6)
                ev, ec = np.linalg.eigh(Hbdg)
                idx4 = np.argsort(np.abs(ev), axis=1)[:, :4]
                ev4 = np.take_along_axis(ev, idx4, axis=1)
                ec4 = np.take_along_axis(ec, idx4[:, None, :], axis=2)
                xf = np.clip(ev4 / kT, -50.0, 50.0)
                f4 = 1.0 / (np.exp(xf) + 1.0)
                df4 = -f4 * (1.0 - f4) / kT
                dE = ev4[:, :, None] - ev4[:, None, :]
                dfd = f4[:, :, None] - f4[:, None, :]
                rat = np.where(np.abs(dE) < 1e-9, df4[:, :, None], dfd / np.where(np.abs(dE) < 1e-9, 1.0, dE))
                Sex = np.einsum('nki,kl,nlj->nij', ec4.conj(), Sx12, ec4)
                Sez = np.einsum('nki,kl,nlj->nij', ec4.conj(), Sz12, ec4)
                cx += float(np.sum(w0 * wxi * 0.5 * np.sum(np.abs(Sex)**2 * (-rat), axis=(1, 2))))
                cz += float(np.sum(w0 * wxi * 0.5 * np.sum(np.abs(Sez)**2 * (-rat), axis=(1, 2))))
        return cx / chiNx, cz / chiNz

    res = {}
    for pname, fn in [
        ("Normal calibration",        lambda x, y, z: np.zeros((len(x), 6, 6), dtype=complex)),
        ("B1g d_{x2-y2} (singlet)",   lambda x, y, z: (DELTA_STM_MEV * (np.cos(x) - np.cos(y)) / 1.55)[:, None, None] * ISIG2[None, :, :]),
        ("Chiral Eg OAST [5,3]+i[6,3]", lambda x, y, z: D0_oast * np.broadcast_to(D_OAST_EG, (len(x), 6, 6)).copy()),
        ("Chiral odd-parity Eu (d||z)", lambda x, y, z: (DELTA_STM_MEV * (np.sin(x) + 1j * np.sin(y)))[:, None, None] * (M_MAT[(0, 3)] @ ISIG2)[None, :, :]),
        ("Helical odd-parity A1u",    lambda x, y, z: DELTA_STM_MEV * (np.sin(x)[:, None, None] * (M_MAT[(0, 1)] @ ISIG2)[None, :, :]
                                                                       + np.sin(y)[:, None, None] * (M_MAT[(0, 2)] @ ISIG2)[None, :, :])),
    ]:
        res[pname] = eval_pairing(fn)
    assert abs(res["Normal calibration"][0] - 1.0) < 1e-3 and abs(res["Normal calibration"][1] - 1.0) < 1e-3
    return res


print("\n  5B. Direct FS-Resolved 12-Band BdG SC Knight Shift at Physical Delta_max=0.35 meV, T=23 mK (kT=2 ueV):")
ks_dft = bdg_fs_knight_shift(SUH_DFT, oast_dft['D0'], kT=0.002, n_phi=16, n_kz=24)
for pn, (rx, rz) in ks_dft.items():
    print(f"    [Suh DFT]     {pn:30s} | chi_xx^FS/N = {100*rx:6.2f}% | chi_zz^FS/N = {100*rz:6.2f}%")
ks_eg = bdg_fs_knight_shift(SUH_EG, oast_eg['D0'], kT=0.002, n_phi=16, n_kz=24)
print(f"    [Suh Eg-stab] {'Chiral Eg OAST [5,3]+i[6,3]':30s} | chi_xx^FS/N = {100*ks_eg['Chiral Eg OAST [5,3]+i[6,3]'][0]:6.2f}% | "
      f"chi_zz^FS/N = {100*ks_eg['Chiral Eg OAST [5,3]+i[6,3]'][1]:6.2f}%")

print("\n  5C. 3D FS-Nesting INS BCS Coherence Factors & Im chi_0^SC / Im chi_0^N at Q_IC=(0.3,0.3,L):")


def I_SC_pair(w, d1a, d2a, P12, n_gl=32):
    a, b = d1a, w - d2a
    mask = b > a
    out = np.zeros_like(a, dtype=float)
    if not np.any(mask):
        return out
    am, bm = a[mask][:, None], b[mask][:, None]
    d1m, d2m, P12m = d1a[mask][:, None], d2a[mask][:, None], P12[mask][:, None]
    th = (np.arange(n_gl) + 0.5) * np.pi / n_gl
    E1 = am + (bm - am) * np.sin(0.5 * th[None, :])**2
    E2 = w - E1
    denom = np.sqrt((E1 + d1m) * (E2 + d2m))
    out[mask] = ((np.pi / n_gl) * np.sum((E1 * E2 - P12m) / np.maximum(denom, 1e-15), axis=1)) / w
    return out


assert abs(I_SC_pair(0.70001, np.array([0.35]), np.array([0.35]), np.array([-0.35**2]))[0] - 0.5 * np.pi) < 1e-3
assert abs(I_SC_pair(0.70001, np.array([0.35]), np.array([0.35]), np.array([+0.35**2]))[0]) < 1e-3

shs_ins = trace_fs_3d_vec(lambda x, y, z: suh_H0(x, y, z, SUH_DFT),
                          (np.arange(96) + 0.5) * 2.0 * np.pi / 96.0,
                          (np.arange(24) + 0.5) * 4.0 * np.pi / 24.0)


def gap_ins(name, kx, ky, kz):
    if name == "A1g cos(c kz) [Iida 2020]":
        return DELTA_STM_MEV * np.cos(kz)
    if name == "B1g cos(kx)-cos(ky) [d_{x2-y2}]":
        return DELTA_STM_MEV * (np.cos(kx) - np.cos(ky)) / 1.55
    if name == "B1g + i A2g [chiral d+ig]":
        d = (np.cos(kx) - np.cos(ky)) / 1.55
        g = np.sin(kx) * np.sin(ky) * (np.cos(kx) - np.cos(ky))
        return DELTA_STM_MEV * (d + 0.5j * g)
    if name == "Eg BCT sin(c kz/2)(sx+isy) [Suh]":
        return DELTA_STM_MEV * np.sin(0.5 * kz) * (np.sin(0.5 * kx) * np.cos(0.5 * ky) + 1j * np.cos(0.5 * kx) * np.sin(0.5 * ky)) / 0.75
    raise ValueError(name)


eta_nest = 8.0
ins_models = [
    "A1g cos(c kz) [Iida 2020]",
    "B1g cos(kx)-cos(ky) [d_{x2-y2}]",
    "B1g + i A2g [chiral d+ig]",
    "Eg BCT sin(c kz/2)(sx+isy) [Suh]",
]
for L in (0.0, 0.5, 1.0):
    Qx, Qy, Qz = 0.6 * np.pi, 0.6 * np.pi, 2.0 * np.pi * L
    pairs = []
    for s1 in ('alpha', 'beta'):
        sh1 = shs_ins[s1]
        kx1, ky1, kz1, w1 = sh1['kx'].ravel(), sh1['ky'].ravel(), sh1['kz'].ravel(), sh1['w'].ravel()
        _, U1 = np.linalg.eigh(suh_H0(kx1, ky1, kz1, SUH_DFT))
        u1 = U1[:, :, sh1['bidx']:sh1['bidx'] + 2]
        kx2, ky2, kz2 = kx1 + Qx, ky1 + Qy, kz1 + Qz
        E2, U2 = np.linalg.eigh(suh_H0(kx2, ky2, kz2, SUH_DFT))
        for s2, b2 in (('alpha', 0), ('beta', 4)):
            e2 = E2[:, b2]
            u2 = U2[:, :, b2:b2 + 2]
            mel = np.einsum('nia,ij,njb->nab', u1.conj(), Sz6, u2)
            W = w1 * np.sum(np.abs(mel)**2, axis=(1, 2)) * (eta_nest / (e2**2 + eta_nest**2))
            pairs.append((kx1, ky1, kz1, kx2, ky2, kz2, s1, s2, W))
    W_tot = sum(float(np.sum(x[-1])) for x in pairs)
    W_ab = sum(float(np.sum(x[-1])) for x in pairs if x[6] != x[7])
    print(f"    L={L:3.1f} (alpha<->beta nesting share={100*W_ab/W_tot:.1f}%):")
    for gm in ins_models:
        s_acc = f_neg = r25 = r56 = r70 = 0.0
        for kx1, ky1, kz1, kx2, ky2, kz2, s1, s2, W in pairs:
            D1 = gap_ins(gm, kx1, ky1, kz1)
            D2 = gap_ins(gm, kx2, ky2, kz2)
            d1a, d2a = np.abs(D1), np.abs(D2)
            P12 = np.real(D1 * np.conj(D2))
            sc = P12 / np.maximum(d1a * d2a, 1e-12)
            s_acc += float(np.sum(W * sc))
            f_neg += float(np.sum(W * (sc < -0.5)))
            r25 += float(np.sum(W * I_SC_pair(0.25, d1a, d2a, P12)))
            r56 += float(np.sum(W * I_SC_pair(0.56, d1a, d2a, P12)))
            r70 += float(np.sum(W * I_SC_pair(0.70, d1a, d2a, P12)))
        print(f"      {gm:34s} | <s_coh>={s_acc/W_tot:+6.3f} | f(s<-.5)={f_neg/W_tot:.3f} | "
              f"R(0.25,0.56,0.70)=({r25/W_tot:.3f},{r56/W_tot:.3f},{r70/W_tot:.3f})")

print("\n" + "=" * 84)
print(f"ALL ASSERTIONS, SYMMETRY PROOFS & CONVERGENCE CHECKS PASSED in {time.time() - T_START:.1f}s")
print("=" * 84)
