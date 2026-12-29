#!/usr/bin/env python3
"""
Verification script for PC-006543 (revised for Issue #11837 Requests 1, 2, 3):
Conditions for a gamma Fermi-surface pocket in strained superconducting
bilayer nickelate films.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
All Hamiltonian, interaction, mass-renormalization, defect, structural, and
experimental parameters are taken directly from opened published sources
cited in SOLUTION.md.
"""

import time
import numpy as np
from scipy.optimize import brentq


# =============================================================================
# 1. PUBLISHED INPUT DATA (VERBATIM VALUES FROM OPENED SOURCES)
# =============================================================================

# 1A. Ryee et al., Phys. Rev. Lett. 135, 236003 (2025) [arXiv:2506.21480], Table S1:
#     10-strain PBE MLWF 4-orbital bilayer Hamiltonian parameters (in eV).
RYEE_STRAINS = np.array([-3.0, -2.5, -2.25, -2.0, -1.5, -1.0, 0.0, 1.0, 2.0, 3.0])
RYEE_TABLE_S1 = {
    "eps0":  np.array([ 0.7306,  0.6467,  0.6045,  0.5556,  0.4963,  0.4308,  0.3049,  0.1891,  0.0856, -0.0105]),
    "tx1":   np.array([-0.4999, -0.4925, -0.4884, -0.4829, -0.4756, -0.4666, -0.4486, -0.4313, -0.4148, -0.3986]),
    "tx2":   np.array([ 0.0727,  0.0714,  0.0708,  0.0700,  0.0690,  0.0677,  0.0656,  0.0637,  0.0617,  0.0594]),
    "tx3":   np.array([-0.0544, -0.0524, -0.0514, -0.0501, -0.0489, -0.0477, -0.0455, -0.0430, -0.0405, -0.0385]),
    "tz1":   np.array([-0.0825, -0.0870, -0.0892, -0.0914, -0.0947, -0.0998, -0.1085, -0.1162, -0.1232, -0.1306]),
    "tz2":   np.array([-0.0142, -0.0141, -0.0142, -0.0143, -0.0148, -0.0158, -0.0174, -0.0184, -0.0194, -0.0206]),
    "txp":   np.array([-0.0021, -0.0023, -0.0023, -0.0025, -0.0029, -0.0036, -0.0052, -0.0062, -0.0073, -0.0085]),
    "txp1":  np.array([-0.0036, -0.0035, -0.0033, -0.0031, -0.0031, -0.0032, -0.0031, -0.0030, -0.0030, -0.0031]),
    "txp2":  np.array([ 0.0018,  0.0019,  0.0019,  0.0020,  0.0021,  0.0023,  0.0027,  0.0030,  0.0031,  0.0033]),
    "tzp":   np.array([-0.6408, -0.6424, -0.6418, -0.6406, -0.6380, -0.6265, -0.6048, -0.5909, -0.5832, -0.5752]),
    "tzp1":  np.array([ 0.0049,  0.0074,  0.0087,  0.0102,  0.0126,  0.0165,  0.0235,  0.0283,  0.0316,  0.0343]),
    "tzp2":  np.array([ 0.0080,  0.0086,  0.0086,  0.0088,  0.0088,  0.0084,  0.0077,  0.0072,  0.0073,  0.0072]),
    "txz1":  np.array([ 0.2084,  0.2103,  0.2113,  0.2124,  0.2145,  0.2178,  0.2227,  0.2253,  0.2273,  0.2292]),
    "txz3":  np.array([ 0.0242,  0.0235,  0.0232,  0.0228,  0.0226,  0.0226,  0.0224,  0.0221,  0.0216,  0.0213]),
    "txzp1": np.array([-0.0276, -0.0286, -0.0291, -0.0291, -0.0295, -0.0302, -0.0307, -0.0309, -0.0311, -0.0313]),
}

# 1B. Wang et al., arXiv:2604.02191, Table II (Appendix B, SCAN meta-GGA, 1/3-Pr VCA, eV):
WANG_SCAN_TB = {
    "SLAO": dict(
        eps0=0.9416 - 0.3072, tx1=-0.4732, tx2=0.0779, tx3=0.0,
        tz1=-0.0759, tz2=-0.0154, txp=0.0081, txp1=0.0, txp2=0.0,
        tzp=-0.5868, tzp1=0.0, tzp2=0.0, txz1=0.2022, txz3=0.0, txzp1=-0.0263
    ),
    "LAO": dict(
        eps0=0.8011 - 0.3631, tx1=-0.4609, tx2=0.0743, tx3=0.0,
        tz1=-0.0877, tz2=-0.0158, txp=0.0087, txp1=0.0, txp2=0.0,
        tzp=-0.5845, tzp1=0.0, tzp2=0.0, txz1=0.2106, txz3=0.0, txzp1=-0.0294
    ),
}

# 1C. Yue et al., Natl. Sci. Rev., nwaf253 (2025) [arXiv:2501.06875], Table 2 (0.5 UC exp STEM, full hoppings):
YUE_05UC_TB = dict(
    eps0=0.870 - 0.351, tx1=-0.466, tx2=0.062, tx3=-0.064, tx5=-0.015,
    tz1=-0.126, tz2=-0.016, tz3=-0.014, tz5=-0.003,
    txp=0.001, txp1=0.033, txp2=0.0,
    tzp=-0.439, tzp1=-0.001, tzp2=0.0, txz1=0.229, txz3=0.026, txzp1=-0.032
)

# 1D. Bhatta et al., arXiv:2502.01624, Table 1 (-2.5% DFT+U=3.5 eV, avg x/y):
BHATTA_DFTU_TB = dict(
    eps0=1.034 - (-0.165), tx1=-0.4515, tx2=0.0768, tx3=0.0,
    tz1=-0.0637, tz2=-0.0116, txp=0.007, txp1=0.0, txp2=0.0,
    tzp=-0.631, tzp1=0.0, tzp2=0.0, txz1=-0.185, txz3=0.0, txzp1=0.030
)

# 1E. Leonov, arXiv:2608.14810, Table II (DFT+DMFT m*/m vs strain, U=6 eV, J=0.95 eV, 290 K):
LEONOV_STRAINS = np.array([-4.0, -2.0, 0.0, 2.0, 4.0])
LEONOV_MZ = np.array([2.73, 3.29, 3.57, 3.86, 4.14])
LEONOV_MX = np.array([2.29, 2.53, 2.92, 3.30, 3.70])

# 1F. Published cRPA / DMFT Kanamori interaction sets (U, J in eV):
CRPA_SETS = [
    ("Yue cRPA (2501.06875)",       "Yue cRPA",   3.770, 0.560),
    ("Ushio/Chr cRPA (2506.20497)", "Ushio cRPA", 3.685, 0.610),
    ("Jiang DMFT (2512.00301)",     "Jiang DMFT", 3.400, 0.600),
]

# 1G. Jiang et al., arXiv:2512.00301, Table I (0 GPa DFT+DMFT):
#     delta =  0.0 : Delta = +0.25 eV, nx = 0.67, nz = 0.83, Zx = 0.42, Zz = 0.27
#     delta = +0.5 : Delta = -0.09 eV, nx = 0.63, nz = 0.37, Zx = 0.54, Zz = 0.66
#     delta = -0.5 : pyr: Delta = +1.55 eV, nx = 0.49, nz = 1.98 (n_pyr = 2.47)
#                    oct: Delta = +0.01 eV, nx = 0.63, nz = 0.90 (n_oct = 1.53)
JIANG_DCF_DINT = (-0.09 - 0.25) / 0.5            # -0.68 eV per interstitial O/f.u.
JIANG_DCF_DVAC = (0.01 - 0.25) / 0.5             # -0.48 eV per apical vacancy/f.u. (intact NiO6)
JIANG_DNOCT_DVAC = ((0.63 + 0.90) - 1.50) / 0.5  # +0.06 e-/Ni per apical vacancy/f.u.

# 1H. Li et al., arXiv:2512.17625, Table II (1 UC LNO/SLAO 8-orbital DFT+U=3.5 eV MLWF, eV):
LI_1UC_LAYERS = [
    dict(ex=1.098, ez=0.376, tx1=-0.480, tz1=-0.100, txz1=0.226, tx2=0.070, tz2=-0.012, tx3=-0.061, tz3=-0.012, txz3=0.031),
    dict(ex=1.157, ez=0.277, tx1=-0.477, tz1=-0.087, txz1=0.211, tx2=0.071, tz2=-0.010, tx3=-0.060, tz3=-0.012, txz3=0.031),
    dict(ex=1.148, ez=0.246, tx1=-0.478, tz1=-0.086, txz1=0.209, tx2=0.071, tz2=-0.010, tx3=-0.059, tz3=-0.012, txz3=0.030),
    dict(ex=0.959, ez=0.526, tx1=-0.481, tz1=-0.143, txz1=0.245, tx2=0.068, tz2=-0.018, tx3=-0.060, tz3=-0.012, txz3=0.025),
]
LI_1UC_TZP_S1 = -0.613
LI_1UC_TXZP_S1 = -0.030
LI_1UC_TZP_S2 = -0.589
LI_1UC_TXZP_S2 = -0.068
LI_1UC_T_INTERBL = -0.028  # eV (cf. -0.025 eV in Hu 2503.17223, -0.031 eV in Gu 2306.07275)

# 1I. Gu et al., Phys. Rev. B 111, 174506 (2025) [arXiv:2306.07275], Eqs. (354)-(396):
#     3D I4/mmm Wannier model with explicit bct inter-bilayer hopping.
GU_MU = 10.1277  # eV (n = 3.0)


# =============================================================================
# 2. CORE SOLVERS (EXACT C4v IBZ, 4-ORBITAL BILAYER, KHF, KUBO-BOLTZMANN R_H)
# =============================================================================

_IBZ_CACHE = {}


def make_ibz(Nk):
    """
    Exact C4v irreducible Brillouin zone of an Nk x Nk uniform grid:
      0 <= ky <= kx <= pi with exact symmetry multiplicities summing to 1.
    Returns (kx, ky, w, cx, cy, c2x, c2y, c3x, c3y).
    """
    if Nk in _IBZ_CACHE:
        return _IBZ_CACHE[Nk]
    half = Nk // 2
    counts = np.zeros((half + 1, half + 1), dtype=np.int64)
    idx = np.arange(Nk)
    fold = np.minimum(idx, Nk - idx)
    fx, fy = np.meshgrid(fold, fold, indexing="ij")
    a = np.maximum(fx, fy)
    b = np.minimum(fx, fy)
    np.add.at(counts, (a, b), 1)
    ii, jj = np.nonzero(counts)
    w = counts[ii, jj].astype(float) / (Nk * Nk)
    kx = 2.0 * np.pi * ii / Nk
    ky = 2.0 * np.pi * jj / Nk
    res = (kx, ky, w, np.cos(kx), np.cos(ky), np.cos(2.0 * kx), np.cos(2.0 * ky), np.cos(3.0 * kx), np.cos(3.0 * ky))
    _IBZ_CACHE[Nk] = res
    return res


def interp_ryee(eps):
    return {k: float(np.interp(eps, RYEE_STRAINS, v)) for k, v in RYEE_TABLE_S1.items()}


def get_Zz(eps):
    return 1.0 / float(np.interp(eps, LEONOV_STRAINS, LEONOV_MZ))


def precompute_bilayer_base(p, Nk=240, d_tzp=0.0):
    """Precompute d_eps0-independent mirror-block terms on exact C4v IBZ."""
    kx, ky, w, cx, cy, c2x, c2y, c3x, c3y = make_ibz(Nk)
    eps0 = p["eps0"]
    tzp = p["tzp"] + d_tzp
    tz3 = p.get("tz3", 0.0)
    tx5 = p.get("tx5", 0.0)
    tz5 = p.get("tz5", 0.0)

    h11 =  0.5 * eps0 + 2.0 * p["tx1"] * (cx + cy) + 4.0 * p["tx2"] * cx * cy + 2.0 * p["tx3"] * (c2x + c2y) + 2.0 * tx5 * (c3x + c3y)
    h22 = -0.5 * eps0 + 2.0 * p["tz1"] * (cx + cy) + 4.0 * p["tz2"] * cx * cy + 2.0 * tz3 * (c2x + c2y) + 2.0 * tz5 * (c3x + c3y)
    h12 =  2.0 * p["txz1"] * (cx - cy) + 2.0 * p["txz3"] * (c2x - c2y)
    h13 =  p["txp"] + 2.0 * p["txp1"] * (cx + cy) + 4.0 * p["txp2"] * cx * cy
    h14 =  2.0 * p["txzp1"] * (cx - cy)
    h24 =  tzp + 2.0 * p["tzp1"] * (cx + cy) + 4.0 * p["tzp2"] * cx * cy

    a0p, d0p, bp2 = h11 + h13, h22 + h24, (h12 + h14) ** 2
    a0m, d0m, bm2 = h11 - h13, h22 - h24, (h12 - h14) ** 2
    Eg0_raw = (-0.5 * eps0 - 4.0 * p["tz1"] + 4.0 * p["tz2"] + 4.0 * tz3 - 4.0 * tz5) + (tzp - 4.0 * p["tzp1"] + 4.0 * p["tzp2"])
    assert abs(kx[-1] - np.pi) < 1e-12 and abs(ky[-1] - np.pi) < 1e-12
    return (w, a0p, d0p, bp2, a0m, d0m, bm2, Eg0_raw)


def eval_from_base(base, d_eps0=0.0):
    """Evaluate 4-band dispersion and orbital weights from precomputed base at shift d_eps0."""
    w, a0p, d0p, bp2, a0m, d0m, bm2, Eg0_raw = base
    ap_m_dp = (a0p - d0p) + d_eps0
    am_m_dm = (a0m - d0m) + d_eps0
    trp = 0.5 * (a0p + d0p)
    trm = 0.5 * (a0m + d0m)
    radp = np.sqrt(0.25 * ap_m_dp * ap_m_dp + bp2)
    radm = np.sqrt(0.25 * am_m_dm * am_m_dm + bm2)
    E = np.stack([trp - radp, trp + radp, trm - radm, trm + radm], axis=-1)
    Eg_raw = Eg0_raw - 0.5 * d_eps0
    assert abs(Eg_raw - E[-1, 0]) < 1e-12
    wz_p_low = 0.5 * (1.0 + ap_m_dp / (2.0 * radp + 1e-30))
    wz_m_low = 0.5 * (1.0 + am_m_dm / (2.0 * radm + 1e-30))
    return E, w, Eg_raw, wz_p_low, wz_m_low


def eval_bilayer_ibz(p, Nk=240, d_eps0=0.0, d_tzp=0.0):
    """Closed-form block diagonalization of the 4-orbital bilayer Hamiltonian on exact C4v IBZ."""
    return eval_from_base(precompute_bilayer_base(p, Nk=Nk, d_tzp=d_tzp), d_eps0=d_eps0)


def solve_filling_ibz(E, w, Eg_raw, wz_p, wz_m, n_BL=3.0, T=0.005, mu_guess=None):
    """Solve chemical potential mu for n_BL electrons per bilayer via safeguarded Newton-Raphson."""
    invT = 1.0 / T
    lo = float(E.min()) - 1.0
    hi = float(E.max()) + 1.0
    mu = float(np.median(E)) if mu_guess is None else float(mu_guess)
    if not (lo < mu < hi):
        mu = 0.5 * (lo + hi)
    for _ in range(30):
        x = np.clip((E - mu) * invT, -300.0, 300.0)
        f = 1.0 / (np.exp(x) + 1.0)
        val = 2.0 * float(np.sum(w[:, None] * f)) - n_BL
        if abs(val) < 1e-12:
            break
        if val < 0.0:
            lo = mu
        else:
            hi = mu
        deriv = 2.0 * float(np.sum(w[:, None] * f * (1.0 - f))) * invT
        if deriv > 1e-12:
            mu_new = mu - val / deriv
            if lo < mu_new < hi:
                mu = mu_new
            else:
                mu = 0.5 * (lo + hi)
        else:
            mu = 0.5 * (lo + hi)
        if hi - lo < 1e-12:
            break

    x = np.clip((E - mu) * invT, -300.0, 300.0)
    f = 1.0 / (np.exp(x) + 1.0)
    df = f * (1.0 - f) * invT
    dos_per_Ni = float(np.sum(w[:, None] * df))
    dos_bands = np.sum(w[:, None] * df, axis=0)
    dos_zp = float(np.sum(w * (df[:, 0] * wz_p + df[:, 1] * (1.0 - wz_p))))
    dos_zm = float(np.sum(w * (df[:, 2] * wz_m + df[:, 3] * (1.0 - wz_m))))
    dos_z_orb = dos_zp + dos_zm
    dos_x_orb = dos_per_Ni - dos_z_orb
    nz = float(np.sum(w * (f[:, 0] * wz_p + f[:, 1] * (1.0 - wz_p) + f[:, 2] * wz_m + f[:, 3] * (1.0 - wz_m))))
    nx = n_BL / 2.0 - nz
    return (Eg_raw - mu) * 1000.0, mu, dos_per_Ni, dos_bands, nx, nz, (dos_x_orb, dos_z_orb, dos_zp, dos_zm)


def solve_kanamori_hf(p, U, J, n_BL=3.0, d_eps0_ext=0.0, d_tzp=0.0, Nk=240, T=0.005, base=None):
    """
    Self-consistent paramagnetic Kanamori Hartree-Fock orbital polarization:
      Sigma_z^HF - Sigma_x^HF = [(5J - U) / 2] * (n_z - n_x),
    yielding effective crystal field eps0_eff = eps0 + d_eps0_ext + [(U - 5J) / 2] * (n_z - n_x).
    """
    if base is None:
        base = precompute_bilayer_base(p, Nk=Nk, d_tzp=d_tzp)
    alpha = (U - 5.0 * J) / 2.0
    mu_cache = [None]

    def resid(d_cf_int):
        E, w, Eg_raw, wzp, wzm = eval_from_base(base, d_eps0=d_eps0_ext + d_cf_int)
        _, mu, _, _, nx, nz, _ = solve_filling_ibz(E, w, Eg_raw, wzp, wzm, n_BL=n_BL, T=T, mu_guess=mu_cache[0])
        mu_cache[0] = mu
        return d_cf_int - alpha * (nz - nx)

    d_cf_int = brentq(resid, -1.5, 2.5, xtol=1e-6)
    E, w, Eg_raw, wzp, wzm = eval_from_base(base, d_eps0=d_eps0_ext + d_cf_int)
    Eg_meV, mu, dos, dos_b, nx, nz, _ = solve_filling_ibz(E, w, Eg_raw, wzp, wzm, n_BL=n_BL, T=T, mu_guess=mu_cache[0])
    return Eg_meV, d_cf_int, nx, nz, dos


def compute_hall_RH(p, n_BL=3.0, d_eps0=0.0, Nk=160, T=0.015, a_A=3.756, dBL_A=10.36):
    """
    Isotropic-tau Boltzmann/Kubo Hall coefficient R_H = sigma_xy / (B * sigma_xx^2)
    (following Wang et al. 2604.02191 Appendix D) in units of 10^-3 cm^3/C.
    """
    k = np.linspace(0.0, 2.0 * np.pi, Nk, endpoint=False)
    kx, ky = np.meshgrid(k, k, indexing="ij")
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    eps0 = p["eps0"] + d_eps0
    h11 =  0.5 * eps0 + 2.0 * p["tx1"] * (cx + cy) + 4.0 * p["tx2"] * cx * cy + 2.0 * p["tx3"] * (c2x + c2y)
    h22 = -0.5 * eps0 + 2.0 * p["tz1"] * (cx + cy) + 4.0 * p["tz2"] * cx * cy
    h12 =  2.0 * p["txz1"] * (cx - cy) + 2.0 * p["txz3"] * (c2x - c2y)
    h13 =  p["txp"] + 2.0 * p["txp1"] * (cx + cy) + 4.0 * p["txp2"] * cx * cy
    h14 =  2.0 * p["txzp1"] * (cx - cy)
    h24 =  p["tzp"] + 2.0 * p["tzp1"] * (cx + cy) + 4.0 * p["tzp2"] * cx * cy
    ap, dp, bp = h11 + h13, h22 + h24, h12 + h14
    am, dm, bm = h11 - h13, h22 - h24, h12 - h14
    trp, radp = 0.5 * (ap + dp), np.sqrt(0.25 * (ap - dp) ** 2 + bp ** 2)
    trm, radm = 0.5 * (am + dm), np.sqrt(0.25 * (am - dm) ** 2 + bm ** 2)
    E = np.stack([trp - radp, trp + radp, trm - radm, trm + radm], axis=-1)
    Eg_raw = (-0.5 * eps0 - 4.0 * p["tz1"] + 4.0 * p["tz2"]) + (p["tzp"] - 4.0 * p["tzp1"] + 4.0 * p["tzp2"])

    flat = E.ravel()
    N2 = Nk * Nk
    mu = brentq(lambda m: 2.0 * np.sum(1.0 / (np.exp(np.clip((flat - m) / 0.004, -300, 300)) + 1.0)) / N2 - n_BL,
                flat.min() - 1.0, flat.max() + 1.0, xtol=1e-11)
    Eg_meV = (Eg_raw - mu) * 1000.0

    dk = 2.0 * np.pi / Nk
    vx = (np.roll(E, -1, axis=0) - np.roll(E, 1, axis=0)) / (2.0 * dk)
    vy = (np.roll(E, -1, axis=1) - np.roll(E, 1, axis=1)) / (2.0 * dk)
    myy = (np.roll(E, -1, axis=1) - 2.0 * E + np.roll(E, 1, axis=1)) / (dk ** 2)
    mxy = (
        np.roll(np.roll(E, -1, axis=0), -1, axis=1)
        - np.roll(np.roll(E, -1, axis=0), 1, axis=1)
        - np.roll(np.roll(E, 1, axis=0), -1, axis=1)
        + np.roll(np.roll(E, 1, axis=0), 1, axis=1)
    ) / (4.0 * dk ** 2)
    x = np.clip((E - mu) / T, -300.0, 300.0)
    df = np.exp(x) / ((np.exp(x) + 1.0) ** 2 * T)

    I_xx = 2.0 * np.sum((vx ** 2) * df) / N2
    I_xy_b = 2.0 * np.sum((vx ** 2 * myy - vx * vy * mxy) * df, axis=(0, 1)) / N2
    I_xy = float(np.sum(I_xy_b))

    V_BL_cm3 = (a_A * 1e-8) ** 2 * (dBL_A * 1e-8)
    e_C = 1.602176634e-19
    pref = -(V_BL_cm3 / e_C) * 1e3
    RH = pref * (I_xy / (I_xx ** 2))
    RH_bands = pref * (I_xy_b / (I_xx ** 2))
    return Eg_meV, RH, RH_bands


def gu_H3D(kx, ky, kz, dz=0.2):
    """Gu et al. (2306.07275 Eqs. 354-396) 4x4 block-diagonalized 3D I4/mmm Wannier Hamiltonian."""
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    h11 = 10.920 + 2.0 * (-0.512) * (cx + cy) + 4.0 * 0.062 * cx * cy + 2.0 * (-0.053) * (c2x + c2y)
    h22 = 10.501 + 2.0 * (-0.123) * (cx + cy) + 4.0 * (-0.005) * cx * cy + 2.0 * (-0.022) * (c2x + c2y)
    h12 = 2.0 * 0.250 * (cx - cy) + 2.0 * 0.035 * (c2x - c2y)
    h13 = (-0.030 + 2.0 * 0.001 * (cx + cy) + 4.0 * 0.023 * cx * cy + 2.0 * (-0.015) * (c2x + c2y)) * np.exp(1j * dz * kz)
    h14 = (2.0 * (-0.038) * (cx - cy) + 2.0 * (-0.006) * (c2x - c2y)) * np.exp(1j * dz * kz)
    h24 = (-0.601 + 2.0 * 0.025 * (cx + cy) + 4.0 * (-0.011) * cx * cy + 2.0 * 0.011 * (c2x + c2y)) * np.exp(1j * dz * kz)
    H2D = np.array([
        [h11, h12, h13, h14],
        [h12, h22, h14, h24],
        [np.conj(h13), np.conj(h14), h11, h12],
        [np.conj(h14), np.conj(h24), h12, h22],
    ], dtype=complex)
    f_bct = np.cos(kx / 2.0) * np.cos(ky / 2.0)
    Hz11 = 8.0 * 0.001 * np.cos(kz / 2.0) * f_bct
    Hz22 = 8.0 * (-0.006) * np.cos(kz / 2.0) * f_bct
    Hz13 = 4.0 * 0.0004 * np.exp(-1j * (0.5 - dz) * kz) * f_bct
    Hz24 = 4.0 * (-0.031) * np.exp(-1j * (0.5 - dz) * kz) * f_bct
    Hz = np.array([
        [Hz11, 0.0, Hz13, 0.0],
        [0.0, Hz22, 0.0, Hz24],
        [np.conj(Hz13), 0.0, Hz11, 0.0],
        [0.0, np.conj(Hz24), 0.0, Hz22],
    ], dtype=complex)
    return H2D + Hz


def classify_regime(eg_qp, dz):
    if eg_qp + dz < 0.0:
        return "I (sub)"
    elif eg_qp - dz > 0.0:
        return "III (open)"
    else:
        return "II (part)"


# =============================================================================
# 3. MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 92)
    print("VERIFICATION SUITE FOR PC-006543 (REVISED FOR ISSUE #11837 REQUESTS 1, 2, 3)")
    print("=" * 92)

    # -------------------------------------------------------------------------
    # CHECK 1: Analytical Slater-Condon / Kanamori vs. Dudarev Orbital Polarization
    # -------------------------------------------------------------------------
    print("\n[1] ANALYTICAL e_g KANAMORI-vs-DUDAREV ORBITAL-POLARIZATION IDENTITY")
    for F0, F2, F4 in [(4.0, 8.0, 5.0), (3.5, 7.5, 4.7)]:
        U_mm = F0 + (4.0 / 49.0) * F2 + (4.0 / 49.0) * F4
        U_xz = F0 - (4.0 / 49.0) * F2 + (6.0 / 441.0) * F4
        J_xz = (4.0 / 49.0) * F2 + (15.0 / 441.0) * F4
        assert abs((U_mm - U_xz) - 2.0 * J_xz) < 1e-14
    print("  Verified Slater-Condon identity U_mm - U_xz = 2*J_xz for 3d e_g doublet (<1e-14).")
    for name, _, U, J in CRPA_SETS:
        assert U > 5.0 * J
        Up = U - 2.0 * J
        nx_t, nz_t = 0.67, 0.83
        sig_z = U * (nz_t / 2.0) + Up * (nx_t / 2.0) + (Up - J) * (nx_t / 2.0)
        sig_x = U * (nx_t / 2.0) + Up * (nz_t / 2.0) + (Up - J) * (nz_t / 2.0)
        assert abs((sig_z - sig_x) - ((5.0 * J - U) / 2.0) * (nz_t - nx_t)) < 1e-14
        kan_coeff = (U - 5.0 * J) / 2.0
        dud_coeff = (U - J) / 2.0
        print(f"  {name:30s}: (U-5J)/2 = {kan_coeff:.4f} eV, Dudarev (U-J)/2 = {dud_coeff:.4f} eV, ratio = {dud_coeff/kan_coeff:.2f}x")
    ushio_up_coeff = (2.0 * 2.39 - 0.61 - 3.685) / 2.0
    print(f"  Ushio explicit U'=2.39 eV     : (2U'-J-Ubar)/2 = {ushio_up_coeff:.4f} eV, Dudarev ratio = {1.5375 / ushio_up_coeff:.2f}x")
    assert abs((3.77 - 0.56) / (3.77 - 5 * 0.56) - 3.309278) < 1e-4
    assert abs((3.685 - 0.61) / (3.685 - 5 * 0.61) - 4.842520) < 1e-4
    assert abs((3.40 - 0.60) / (3.40 - 5 * 0.60) - 7.000000) < 1e-6

    # -------------------------------------------------------------------------
    # CHECK 2: Exact C4v IBZ Verification, Hellmann-Feynman Susceptibilities & Lifshitz Kink
    # -------------------------------------------------------------------------
    print("\n[2] HELLMANN-FEYNMAN SUSCEPTIBILITIES & TWO-RESERVOIR LIFSHITZ-KINK THEOREM (RYEE 2506.21480)")
    # Verify exact equivalence of C4v IBZ with full BZ on Nk=120:
    p_test = interp_ryee(-2.0)
    E_ibz, w_ibz, Eg_raw_t, wzp_t, wzm_t = eval_bilayer_ibz(p_test, Nk=120)
    _, mu_ibz, *_ = solve_filling_ibz(E_ibz, w_ibz, Eg_raw_t, wzp_t, wzm_t, n_BL=3.0, T=0.005)
    k_f = np.linspace(0.0, 2.0 * np.pi, 120, endpoint=False)
    kxf, kyf = np.meshgrid(k_f, k_f, indexing="ij")
    cxf, cyf = np.cos(kxf), np.cos(kyf)
    c2xf, c2yf = np.cos(2.0 * kxf), np.cos(2.0 * kyf)
    h11 = 0.5 * p_test["eps0"] + 2 * p_test["tx1"] * (cxf + cyf) + 4 * p_test["tx2"] * cxf * cyf + 2 * p_test["tx3"] * (c2xf + c2yf)
    h22 = -0.5 * p_test["eps0"] + 2 * p_test["tz1"] * (cxf + cyf) + 4 * p_test["tz2"] * cxf * cyf
    h12 = 2 * p_test["txz1"] * (cxf - cyf) + 2 * p_test["txz3"] * (c2xf - c2yf)
    h13 = p_test["txp"] + 2 * p_test["txp1"] * (cxf + cyf) + 4 * p_test["txp2"] * cxf * cyf
    h14 = 2 * p_test["txzp1"] * (cxf - cyf)
    h24 = p_test["tzp"] + 2 * p_test["tzp1"] * (cxf + cyf) + 4 * p_test["tzp2"] * cxf * cyf
    ap, dp, bp = h11 + h13, h22 + h24, h12 + h14
    am, dm, bm = h11 - h13, h22 - h24, h12 - h14
    trp, radp = 0.5 * (ap + dp), np.sqrt(0.25 * (ap - dp) ** 2 + bp ** 2)
    trm, radm = 0.5 * (am + dm), np.sqrt(0.25 * (am - dm) ** 2 + bm ** 2)
    Ef = np.stack([trp - radp, trp + radp, trm - radm, trm + radm], axis=-1).ravel()
    mu_full = brentq(lambda m: 2.0 * np.sum(1.0 / (np.exp(np.clip((Ef - m) / 0.005, -300, 300)) + 1.0)) / (120 ** 2) - 3.0, Ef.min() - 1, Ef.max() + 1, xtol=1e-12)
    assert abs(mu_ibz - mu_full) < 1e-13
    print(f"  Verified C4v IBZ vs full 120x120 BZ exactness: |mu_ibz - mu_full| = {abs(mu_ibz - mu_full):.2e} eV.")

    print(f"  {'eps(%)':>6} {'Eg_PBE':>8} {'DOS':>6} {'N_x^orb':>8} {'dEg/dp':>8} {'dEg/dCF':>8} {'HF_dCF':>8} {'dEg/d|tzp|':>10} {'HF_tzp':>8} {'p_c':>8}")
    kink_data = {}
    for eps in [-3.0, -2.5, -2.25, -2.0, -1.0, 0.0, 2.0]:
        p = interp_ryee(eps)
        E0, w0, Eg0, wzp, wzm = eval_bilayer_ibz(p, Nk=240)
        Eg_meV, mu0, dos, dos_b, nx, nz, (dx_orb, dz_orb, dzp, dzm) = solve_filling_ibz(E0, w0, Eg0, wzp, wzm, n_BL=3.0, T=0.005)
        dp_fd, dCF, dt = 0.001, 0.002, 0.002
        Eg_p, *_ = solve_filling_ibz(E0, w0, Eg0, wzp, wzm, n_BL=3.0 - 2.0 * dp_fd, T=0.005)
        Eg_m, *_ = solve_filling_ibz(E0, w0, Eg0, wzp, wzm, n_BL=3.0 + 2.0 * dp_fd, T=0.005)
        dEg_dp = (Eg_p - Eg_m) / (2.0 * dp_fd) / 1000.0

        Ep, wp, Egp, wzpp, wzmp = eval_bilayer_ibz(p, Nk=240, d_eps0=dCF)
        Em, wm, Egm, wzpm, wzmm = eval_bilayer_ibz(p, Nk=240, d_eps0=-dCF)
        Eg_cfp, *_ = solve_filling_ibz(Ep, wp, Egp, wzpp, wzmp, n_BL=3.0, T=0.005)
        Eg_cfm, *_ = solve_filling_ibz(Em, wm, Egm, wzpm, wzmm, n_BL=3.0, T=0.005)
        dEg_dCF = (Eg_cfp - Eg_cfm) / (2.0 * dCF) / 1000.0

        Etp, wtp, Egtp, wztpp, wztmp = eval_bilayer_ibz(p, Nk=240, d_tzp=-dt)
        Etm, wtm, Egtm, wztpm, wztmm = eval_bilayer_ibz(p, Nk=240, d_tzp=+dt)
        Eg_tp, *_ = solve_filling_ibz(Etp, wtp, Egtp, wztpp, wztmp, n_BL=3.0, T=0.005)
        Eg_tm, *_ = solve_filling_ibz(Etm, wtm, Egtm, wztpm, wztmm, n_BL=3.0, T=0.005)
        dEg_dtzp = (Eg_tp - Eg_tm) / (2.0 * dt) / 1000.0

        hf_dp = 1.0 / dos
        hf_dcf = -dx_orb / dos
        hf_tzp = -(1.0 - (dzp - dzm) / dos)
        assert abs(dEg_dp - hf_dp) < 3e-3
        assert abs(dEg_dCF - hf_dcf) < 3e-3
        assert abs(dEg_dtzp - hf_tzp) < 3e-3

        pc = brentq(lambda ph: solve_filling_ibz(E0, w0, Eg0, wzp, wzm, n_BL=3.0 - 2.0 * ph, T=0.005)[0], -0.4, 0.4, xtol=1e-5)
        kink_data[eps] = (Eg_meV, dos, dos_b[0], dx_orb, dEg_dp, dEg_dCF, dEg_dtzp, pc)
        print(f"  {eps:+6.2f} {Eg_meV:+8.2f} {dos:6.3f} {dx_orb:8.3f} {dEg_dp:+8.3f} {dEg_dCF:+8.3f} {hf_dcf:+8.3f} {dEg_dtzp:+10.3f} {hf_tzp:+8.3f} {pc:+8.4f}")

    dos_jump = kink_data[-2.0][1] / kink_data[-3.0][1]
    dp_jump = kink_data[-3.0][4] / kink_data[-2.0][4]
    dcf_jump = kink_data[-3.0][5] / kink_data[-2.0][5]
    dtzp_jump = kink_data[-3.0][6] / kink_data[-2.0][6]
    slope_sub = (kink_data[-2.5][0] - kink_data[-3.0][0]) / 0.5
    slope_pin = (kink_data[0.0][0] - kink_data[-2.0][0]) / 2.0
    print(f"  Lifshitz-kink jumps (-2.0% -> -3.0%): DOS drop {dos_jump:.2f}x | dEg/dp {dp_jump:.2f}x | dEg/dCF {dcf_jump:.2f}x | dEg/d|tzp| {dtzp_jump:.2f}x")
    print(f"  Bare PBE strain slope: submerged [-3%,-2.5%] = {slope_sub:+.1f} meV/%, pinned [-2%,0%] = {slope_pin:+.1f} meV/% (ratio {slope_sub/slope_pin:.2f}x)")
    assert dos_jump > 2.6 and dp_jump > 2.6 and dcf_jump > 2.4 and dtzp_jump > 2.5

    wang_dftu_shift = -210.0
    wang_obs_shift = -71.0 - (-50.0)
    print(f"  Wang 2504.16372 check: Zz*(-210 meV) = {wang_dftu_shift/7.0:.1f} meV (range [{wang_dftu_shift/4.0:.1f}, {wang_dftu_shift/10.0:.1f}] meV) vs observed {wang_obs_shift:.1f} meV.")
    straighten_meV = ((-4.0 * (-0.110) - 0.579) - (-4.0 * (-0.061) - 0.501)) * 1000.0
    assert abs(straighten_meV - 118.0) < 1e-9
    print(f"  Octahedral straightening (Leonov 2608.14810 Amam->Fmmm at 0%): d(-4*tz1 + tzp) = {straighten_meV:+.1f} meV bare.")

    # -------------------------------------------------------------------------
    # CHECK 3: Cross-Model Benchmark Across 6 Published MLWF Tables
    # -------------------------------------------------------------------------
    print("\n[3] CROSS-MODEL COMPARISON AT ~-2% STRAIN (4-ORBITAL DIAGONALIZATION, Nk=240 IBZ)")
    bench_models = [
        ("Ryee PBE (-2.0%)",      interp_ryee(-2.0)),
        ("Ryee PBE (-2.5%)",      interp_ryee(-2.5)),
        ("Wang SCAN (SLAO)",      WANG_SCAN_TB["SLAO"]),
        ("Wang SCAN (LAO)",       WANG_SCAN_TB["LAO"]),
        ("Yue exp-STEM (0.5 UC)", YUE_05UC_TB),
        ("Bhatta DFT+U (-2.5%)",  BHATTA_DFTU_TB),
    ]
    for mname, mp in bench_models:
        E, w, Eg_raw, wzp, wzm = eval_bilayer_ibz(mp, Nk=240)
        Eg_meV, _, dos, _, nx, nz, _ = solve_filling_ibz(E, w, Eg_raw, wzp, wzm, n_BL=3.0, T=0.005)
        pc = brentq(lambda ph: solve_filling_ibz(E, w, Eg_raw, wzp, wzm, n_BL=3.0 - 2.0 * ph, T=0.005)[0], -0.4, 0.6, xtol=1e-5)
        print(f"  {mname:22s}: Delta_CF={mp['eps0']:.3f} eV, tzp={mp['tzp']:+.3f} eV | Eg(n=3)={Eg_meV:+7.1f} meV | p_c={pc:+.4f} h+/Ni")

    # -------------------------------------------------------------------------
    # CHECK 4 (REQUEST 3): I4/mmm kz Symmetry Theorem, Derived M-Point kz Half-Width,
    #                      and Updated Stoichiometric 3-Regime Phase Diagram
    # -------------------------------------------------------------------------
    print("\n[4] REQUEST 3: I4/mmm kz THEOREM, B2g/TILT M-POINT HALF-WIDTH & UPDATED PHASE DIAGRAM")
    # 4A. Exact vanishing of ALL odd-half-c bct stars at M and along M-X:
    max_S_M, max_S_MX = 0.0, 0.0
    for m_idx in range(0, 6):
        for n_idx in range(0, 6):
            pts = set()
            for sx in (-1, 1):
                for sy in (-1, 1):
                    pts.add((sx * (m_idx + 0.5), sy * (n_idx + 0.5)))
                    pts.add((sx * (n_idx + 0.5), sy * (m_idx + 0.5)))
            max_S_M = max(max_S_M, abs(sum(np.exp(1j * (np.pi * rx + np.pi * ry)) for rx, ry in pts)))
            for q in (0.0, 0.37, 1.13, np.pi):
                max_S_MX = max(max_S_MX, abs(sum(np.exp(1j * ((np.pi - q) * rx + np.pi * ry)) for rx, ry in pts)))
    assert max_S_M < 1e-14 and max_S_MX < 1e-13
    print(f"  4A. All odd-half-c I4/mmm bct stars (m,n<=5): max|S(M)|={max_S_M:.2e}, max|S(M-X)|={max_S_MX:.2e} (exact zero).")

    # 4B. Direct 3D diagonalization of Gu et al. (2306.07275 Eqs. 354-396):
    kzs_gu = np.linspace(0.0, 4.0 * np.pi, 41)
    eM_gu = [np.linalg.eigvalsh(gu_H3D(np.pi, np.pi, kz))[0] - GU_MU for kz in kzs_gu]
    spread_gu = (max(eM_gu) - min(eM_gu)) * 1e3
    assert spread_gu < 1e-9
    kF_MX_0 = brentq(lambda q: np.linalg.eigvalsh(gu_H3D(np.pi - q, np.pi, 0.0))[0] - GU_MU, 0.0, np.pi)
    kF_MX_2 = brentq(lambda q: np.linalg.eigvalsh(gu_H3D(np.pi - q, np.pi, 2 * np.pi))[0] - GU_MU, 0.0, np.pi)
    kF_MG_0 = brentq(lambda q: np.linalg.eigvalsh(gu_H3D(np.pi - q, np.pi - q, 0.0))[0] - GU_MU, 0.0, np.pi)
    kF_MG_2 = brentq(lambda q: np.linalg.eigvalsh(gu_H3D(np.pi - q, np.pi - q, 2 * np.pi))[0] - GU_MU, 0.0, np.pi)
    e_q25_0 = np.linalg.eigvalsh(gu_H3D(0.75 * np.pi, 0.75 * np.pi, 0.0))[0] - GU_MU
    e_q25_2 = np.linalg.eigvalsh(gu_H3D(0.75 * np.pi, 0.75 * np.pi, 2 * np.pi))[0] - GU_MU
    assert abs(kF_MX_0 - kF_MX_2) < 1e-12
    print(f"  4B. Gu 2306.07275 3D Wannier model: E_gamma(M,kz) = {eM_gu[0]*1e3:+.2f} meV (spread {spread_gu:.2e} meV);")
    print(f"      kF(M-X) = {kF_MX_0/np.pi:.4f}pi (kz=0) vs {kF_MX_2/np.pi:.4f}pi (kz=2pi) [zero kz warping];")
    print(f"      kF(M-G) = {kF_MG_0/np.pi:.4f}pi (kz=0) vs {kF_MG_2/np.pi:.4f}pi (kz=2pi) [off-M bare hw={abs(e_q25_0-e_q25_2)/2*1e3:.2f} meV at q=0.25pi].")

    # 4C. Verify 3D bct inter-bilayer hopping never shifts the global gamma maximum away from M:
    qs_chk = np.linspace(0.0, np.pi, 401)
    for eps in [-2.5, -2.0, -1.0, 0.0, 2.0]:
        p = interp_ryee(eps)
        e_M_ref = None
        best_e = -1e9
        for kz in (0.0, 2.0 * np.pi):
            kx = ky = np.pi - qs_chk
            cx, cy = np.cos(kx), np.cos(ky)
            h22 = -0.5 * p["eps0"] + 2.0 * p["tz1"] * (cx + cy) + 4.0 * p["tz2"] * cx * cy
            h24 = p["tzp"] + 2.0 * p["tzp1"] * (cx + cy) + 4.0 * p["tzp2"] * cx * cy
            F_tb = 4.0 * LI_1UC_T_INTERBL * np.cos(kx / 2.0) * np.cos(ky / 2.0)
            e_bond = h22 - np.abs(h24 + F_tb * np.exp(1j * kz / 2.0))
            if e_M_ref is None:
                e_M_ref = float(e_bond[0])
            best_e = max(best_e, float(e_bond.max()))
        assert abs(best_e - e_M_ref) < 1e-12
    print("  4C. Verified across Ryee [-2.5%, +2.0%]: 3D bct coupling keeps global gamma max strictly at M (<1e-12 eV).")

    # 4D. Symmetry-broken B2g / orthorhombic / tilt M-point dispersion Delta_z^QP(M) = 2 * Zz * |tb - ta| = 2 * Zz * |t_bct| * eta_t:
    Zz_m2 = get_Zz(-2.0)
    print("  4D. Derived B2g/tilt M-point half-width Delta_z^QP(M) = 2*Zz*|t_bct|*eta_t (|t_bct|=28 meV, -2.0% Zz=0.304):")
    for eta, desc in [
        (0.00, "Ideal I4/mmm nearest-bct"),
        (0.10, "Weak Fmmm / direct (00c) baseline (|tb-ta| or |t00c| = 2.8 meV)"),
        (0.30, "Moderately buckled/tilted film (|tb-ta| = 8.4 meV)"),
        (1.00, "Unphysical single-diagonal bound (old 2*Zz*28 meV formula)"),
    ]:
        ta = LI_1UC_T_INTERBL * (1.0 - 0.5 * eta)
        tb = LI_1UC_T_INTERBL * (1.0 + 0.5 * eta)
        F_M = 2.0 * (tb - ta)
        hw_exact = 0.5 * abs((-abs(-0.6406 + F_M)) - (-abs(-0.6406 - F_M))) * 1e3
        hw_lin = 2.0 * abs(LI_1UC_T_INTERBL) * eta * 1e3
        assert abs(hw_exact - hw_lin) < 1e-12
        print(f"      eta_t={eta:4.2f}: bare hw={hw_exact:5.2f} meV -> QP(-2.0%)={Zz_m2*hw_exact:5.2f} meV  [{desc}]")
    print(f"      Compare Ran 2611.39754 apparent spread (>=50 meV, hw>=25 meV): requires bare hw >= {25.0/Zz_m2:.1f} meV at M!")

    # 4E. Updated stoichiometric KHF + DMFT Zz(eps) phase diagram (Nk=240 IBZ, T=0.005):
    print("\n  4E. UPDATED STOICHIOMETRIC (p=0, delta=0) PHASE DIAGRAM (Nk=240 IBZ, T=0.005 eV)")
    eps_crit_map = {}
    for cname, sname, U, J in CRPA_SETS:
        print(f"\n  --- {cname} (U={U:.3f}, J={J:.3f}, (U-5J)/2={(U-5*J)/2:.3f} eV) ---")
        print(f"  {'eps(%)':>6} {'Eg_KHF':>7} {'Zz':>6} {'EgQP':>7} {'dz(.1)':>6} {'dz(.3)':>6} | {'Reg(0)':>10} {'Reg(.1)':>10} {'Reg(.3)':>10} {'Reg(25)':>10} | {'pc(0)':>7} {'dc(0)':>7}")
        for eps in [-3.0, -2.5, -2.14, -2.0, -1.86, -1.6, -1.2, -1.07, 0.0, 0.91, 1.0, 1.9, 2.0]:
            p = interp_ryee(eps)
            base = precompute_bilayer_base(p, Nk=240)
            Zz = get_Zz(eps)
            eg_khf, *_ = solve_kanamori_hf(p, U, J, n_BL=3.0, Nk=240, T=0.005, base=base)
            eg_qp = Zz * eg_khf
            dz1 = 2.0 * Zz * abs(LI_1UC_T_INTERBL) * 0.10 * 1000.0
            dz2 = 2.0 * Zz * abs(LI_1UC_T_INTERBL) * 0.30 * 1000.0
            pc0 = brentq(lambda ph: solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * ph, Nk=240, T=0.005, base=base)[0], -0.4, 0.5, xtol=1e-4)
            dc0 = brentq(lambda di: solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * di, d_eps0_ext=JIANG_DCF_DINT * di, Nk=240, T=0.005, base=base)[0], -0.4, 0.4, xtol=1e-4)
            print(f"  {eps:+6.2f} {eg_khf:+7.1f} {Zz:6.3f} {eg_qp:+7.1f} {dz1:6.2f} {dz2:6.2f} | "
                  f"{classify_regime(eg_qp, 0.0):>10} {classify_regime(eg_qp, dz1):>10} {classify_regime(eg_qp, dz2):>10} {classify_regime(eg_qp, 25.0):>10} | {pc0:+7.4f} {dc0:+7.4f}")
            # Assert ALL THREE interaction sets are Regime I (fully submerged) at stoichiometric -2.00% and -2.14% for eta_t <= 0.30!
            if eps in (-2.0, -2.14):
                assert eg_qp + dz2 < 0.0, f"Expected Regime I at stoich {eps}% for {cname}"
        eps_c = brentq(lambda e: solve_kanamori_hf(interp_ryee(e), U, J, n_BL=3.0, Nk=240, T=0.005)[0], -3.0, 2.0, xtol=1e-3)
        eps_crit_map[cname] = eps_c
        print(f"  => 2D stoichiometric Lifshitz critical strain eps_c = {eps_c:+.3f}%")
        assert -2.0 < eps_c < -0.5

    # R-site chemical pressure on fixed SLAO (a_SLAO = 3.756 A):
    eps_La3 = (3.756 - 3.833) / 3.833 * 100.0
    eps_La2Pr = (3.756 - 3.827) / 3.827 * 100.0
    Eg_y_La3, *_ = solve_kanamori_hf(interp_ryee(eps_La3), 3.77, 0.56, Nk=240, T=0.005)
    Eg_y_La2Pr, *_ = solve_kanamori_hf(interp_ryee(eps_La2Pr), 3.77, 0.56, Nk=240, T=0.005)
    Eg_y_m16, *_ = solve_kanamori_hf(interp_ryee(-1.60), 3.77, 0.56, Nk=240, T=0.005)
    print(f"\n  R-site chemical pressure on SLAO: La3 ({eps_La3:.2f}%) -> La2Pr ({eps_La2Pr:.2f}%, d_eps={eps_La2Pr-eps_La3:+.2f}%): "
          f"dEg_QP = {get_Zz(eps_La2Pr)*Eg_y_La2Pr - get_Zz(eps_La3)*Eg_y_La3:+.1f} meV (fixed-Zz: {Zz_m2*(Eg_y_La2Pr-Eg_y_La3):+.1f} meV); "
          f"to -1.60% (Pr/Sm): {get_Zz(-1.60)*Eg_y_m16 - get_Zz(eps_La3)*Eg_y_La3:+.1f} meV (fixed-Zz: {Zz_m2*(Eg_y_m16-Eg_y_La3):+.1f} meV).")

    # -------------------------------------------------------------------------
    # CHECK 5: Dual-Branch (V-Shaped) Oxygen Stoichiometry E_gamma(delta) at -2.0%
    # -------------------------------------------------------------------------
    print("\n[5] DUAL-BRANCH (V-SHAPED) OXYGEN STOICHIOMETRY E_gamma(delta) AT -2.0% (ALL 3 SETS + SCAN)")
    p_slao = interp_ryee(-2.0)
    base_slao = precompute_bilayer_base(p_slao, Nk=240)
    for cname, sname, U, J in CRPA_SETS:
        eg0, *_ = solve_kanamori_hf(p_slao, U, J, n_BL=3.0, Nk=240, T=0.005, base=base_slao)
        eg_i10, *_ = solve_kanamori_hf(p_slao, U, J, n_BL=3.0 - 0.20, d_eps0_ext=JIANG_DCF_DINT * 0.10, Nk=240, T=0.005, base=base_slao)
        eg_i15, *_ = solve_kanamori_hf(p_slao, U, J, n_BL=3.0 - 0.30, d_eps0_ext=JIANG_DCF_DINT * 0.15, Nk=240, T=0.005, base=base_slao)
        eg_v20, *_ = solve_kanamori_hf(p_slao, U, J, n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.20, d_eps0_ext=JIANG_DCF_DVAC * 0.20, Nk=240, T=0.005, base=base_slao)
        eg_v50, *_ = solve_kanamori_hf(p_slao, U, J, n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.50, d_eps0_ext=JIANG_DCF_DVAC * 0.50, Nk=240, T=0.005, base=base_slao)
        eg_nv50, *_ = solve_kanamori_hf(p_slao, U, J, n_BL=3.0 + 1.0, d_eps0_ext=0.0, Nk=240, T=0.005, base=base_slao)
        dv_c = brentq(lambda dv: solve_kanamori_hf(p_slao, U, J, n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * dv, d_eps0_ext=JIANG_DCF_DVAC * dv, Nk=240, T=0.005, base=base_slao)[0], 0.0, 0.8, xtol=1e-4)
        print(f"  {cname:28s}: d=0:{Zz_m2*eg0:+6.1f} | +0.10:{Zz_m2*eg_i10:+5.1f} ({Zz_m2*(eg_i10-eg0):+5.1f}) | +0.15:{Zz_m2*eg_i15:+5.1f} | "
              f"-0.20:{Zz_m2*eg_v20:+5.1f} ({Zz_m2*(eg_v20-eg0):+5.1f}) | -0.50:{Zz_m2*eg_v50:+5.1f} ({Zz_m2*(eg_v50-eg0):+5.1f}) | "
              f"naive -0.50:{Zz_m2*eg_nv50:+6.1f} | d_vac,c=-{dv_c:.3f}")
        assert eg_i10 > eg0 and eg_v20 > eg0 and eg_v50 > 0.0 and eg_nv50 < eg0

    # Cross-check on Wang SCAN SLAO:
    E_ws0, w_ws0, Eg_ws0, wzp, wzm = eval_bilayer_ibz(WANG_SCAN_TB["SLAO"], Nk=240)
    scan_0 = solve_filling_ibz(E_ws0, w_ws0, Eg_ws0, wzp, wzm, n_BL=3.0, T=0.005)[0]
    E_wsi, w_wsi, Eg_wsi, wzpi, wzmi = eval_bilayer_ibz(WANG_SCAN_TB["SLAO"], Nk=240, d_eps0=JIANG_DCF_DINT * 0.10)
    scan_int10 = solve_filling_ibz(E_wsi, w_wsi, Eg_wsi, wzpi, wzmi, n_BL=3.0 - 0.20, T=0.005)[0]
    E_wsv, w_wsv, Eg_wsv, wzpv, wzmv = eval_bilayer_ibz(WANG_SCAN_TB["SLAO"], Nk=240, d_eps0=JIANG_DCF_DVAC * 0.50)
    scan_vac50 = solve_filling_ibz(E_wsv, w_wsv, Eg_wsv, wzpv, wzmv, n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.50, T=0.005)[0]
    print(f"  Wang SCAN SLAO cross-check  : d=0:{scan_0:+6.1f} | +0.10:{scan_int10:+5.1f} | -0.50:{scan_vac50:+5.1f} meV (bare)")
    assert scan_0 < 0.0 and scan_int10 > 0.0 and scan_vac50 > 0.0

    # -------------------------------------------------------------------------
    # CHECK 6: Parameter-Free Kubo-Boltzmann Three-Route Hall Diagnostic (R_H)
    # -------------------------------------------------------------------------
    print("\n[6] PARAMETER-FREE KUBO-BOLTZMANN THREE-ROUTE HALL DIAGNOSTIC (R_H)")
    print("  Route 1 (Strain, Ryee Table S1):")
    rh_strain = {}
    for eps in [-2.5, -2.0, -1.0, 0.0, 2.0]:
        Eg, RH, RHb = compute_hall_RH(interp_ryee(eps), n_BL=3.0, Nk=160)
        rh_strain[eps] = (Eg, RH, RHb)
        print(f"    eps={eps:+5.2f}%: Eg={Eg:+6.1f} meV, R_H={RH:+7.3f} x10^-3 cm3/C, band_contribs={np.round(RHb, 3)}")
    assert rh_strain[-2.5][1] < 0.0 and rh_strain[-1.0][1] > 0.0 and rh_strain[2.0][1] > rh_strain[-1.0][1]
    assert abs(rh_strain[2.0][2][0]) / abs(rh_strain[2.0][2][1]) < 0.06

    print("  Route 2 (O-vacancies on Wang SCAN SLAO) vs Route 3 (Interstitial O / Sr hole doping):")
    _, rh_s0, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0, Nk=160)
    eg_v3, rh_v3, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.30, d_eps0=JIANG_DCF_DVAC * 0.30, Nk=160)
    eg_v5, rh_v5, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.50, d_eps0=JIANG_DCF_DVAC * 0.50, Nk=160)
    eg_i1, rh_i1, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 - 0.20, d_eps0=JIANG_DCF_DINT * 0.10, Nk=160)
    eg_p2, rh_p2, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 - 0.40, d_eps0=0.0, Nk=160)
    eg_lao, rh_lao, _ = compute_hall_RH(WANG_SCAN_TB["LAO"], n_BL=3.0, Nk=160)
    print(f"    SLAO stoich  (delta= 0.00): R_H = {rh_s0:+7.3f} x10^-3 cm3/C")
    print(f"    LAO stoich   (strain rel.): Eg={eg_lao:+6.1f} meV, R_H = {rh_lao:+7.3f} (delta R_H = {rh_lao-rh_s0:+.3f}, POSITIVE)")
    print(f"    SLAO O-vac   (delta=-0.30): Eg={eg_v3:+6.1f} meV, R_H = {rh_v3:+7.3f} (delta R_H = {rh_v3-rh_s0:+.3f}, POSITIVE)")
    print(f"    SLAO O-vac   (delta=-0.50): Eg={eg_v5:+6.1f} meV, R_H = {rh_v5:+7.3f} (delta R_H = {rh_v5-rh_s0:+.3f}, POSITIVE)")
    print(f"    SLAO O-int   (delta=+0.10): Eg={eg_i1:+6.1f} meV, R_H = {rh_i1:+7.3f} (delta R_H = {rh_i1-rh_s0:+.3f}, NEGATIVE)")
    print(f"    SLAO Sr-hole (p=+0.20 h+) : Eg={eg_p2:+6.1f} meV, R_H = {rh_p2:+7.3f} (delta R_H = {rh_p2-rh_s0:+.3f}, NEGATIVE)")
    assert (rh_lao - rh_s0) > 0 and (rh_v5 - rh_s0) > 0 and (rh_i1 - rh_s0) < 0 and (rh_p2 - rh_s0) < 0

    # -------------------------------------------------------------------------
    # CHECK 7 (REQUEST 2): Audit of Li et al. (2512.17625 Table II) Unresolved
    #                      Inconsistency, Thickness Dilution & IMFP Attenuation
    # -------------------------------------------------------------------------
    print("\n[7] REQUEST 2: AUDIT OF LI ET AL. (2512.17625 TABLE II), THICKNESS DILUTION & IMFP WEIGHTS")
    # Closed-form M-point diagonal z^2 energies:
    ezM = []
    for idx, lp in enumerate(LI_1UC_LAYERS, 1):
        val = lp["ez"] - 4.0 * lp["tz1"] + 4.0 * lp["tz2"] + 4.0 * lp["tz3"]
        ezM.append(val)
        print(f"  Layer {idx}: Delta_CF = {lp['ex']-lp['ez']:.3f} eV, eps_z(M) = {val:+.4f} eV (ez={lp['ez']:.3f}, -4*tz1={-4*lp['tz1']:+.3f})")
    E_S1_exact = (0.5 * (ezM[0] + ezM[1]) - np.sqrt(0.25 * (ezM[0] - ezM[1]) ** 2 + LI_1UC_TZP_S1 ** 2)) * 1000.0
    E_S2_exact = (0.5 * (ezM[2] + ezM[3]) - np.sqrt(0.25 * (ezM[2] - ezM[3]) ** 2 + LI_1UC_TZP_S2 ** 2)) * 1000.0
    print(f"  Closed-form decoupled M-point bonding gamma: Stack 1 (L1-L2) = {E_S1_exact:+.2f} meV, Stack 2 (L3-L4) = {E_S2_exact:+.2f} meV")

    kx8, ky8, w8, cx8, cy8, c2x8, c2y8, _, _ = make_ibz(240)
    Q_Sr_bct = None
    for mode in ("bct", "const", "zero"):
        H8 = np.zeros((len(w8), 8, 8))
        for l, lp in enumerate(LI_1UC_LAYERS):
            ix, iz = 2 * l, 2 * l + 1
            H8[:, ix, ix] = lp["ex"] + 2.0 * lp["tx1"] * (cx8 + cy8) + 4.0 * lp["tx2"] * cx8 * cy8 + 2.0 * lp["tx3"] * (c2x8 + c2y8)
            H8[:, iz, iz] = lp["ez"] + 2.0 * lp["tz1"] * (cx8 + cy8) + 4.0 * lp["tz2"] * cx8 * cy8 + 2.0 * lp["tz3"] * (c2x8 + c2y8)
            vxz = 2.0 * lp["txz1"] * (cx8 - cy8) + 2.0 * lp["txz3"] * (c2x8 - c2y8)
            H8[:, ix, iz] = H8[:, iz, ix] = vxz
        H8[:, 1, 3] = H8[:, 3, 1] = LI_1UC_TZP_S1
        v12 = 2.0 * LI_1UC_TXZP_S1 * (cx8 - cy8)
        H8[:, 0, 3] = H8[:, 3, 0] = H8[:, 1, 2] = H8[:, 2, 1] = v12
        H8[:, 5, 7] = H8[:, 7, 5] = LI_1UC_TZP_S2
        v34 = 2.0 * LI_1UC_TXZP_S2 * (cx8 - cy8)
        H8[:, 4, 7] = H8[:, 7, 4] = H8[:, 5, 6] = H8[:, 6, 5] = v34
        if mode == "bct":
            H8[:, 3, 5] = H8[:, 5, 3] = 4.0 * LI_1UC_T_INTERBL * np.cos(kx8 / 2.0) * np.cos(ky8 / 2.0)
        elif mode == "const":
            H8[:, 3, 5] = H8[:, 5, 3] = LI_1UC_T_INTERBL

        ev8, vec8 = np.linalg.eigh(H8)
        f8 = 1.0 / (np.exp(np.clip(ev8 / 0.005, -300.0, 300.0)) + 1.0)
        n_1uc = float(2.0 * np.sum(w8[:, None] * f8))
        Q_Sr = 6.0 - n_1uc
        w_orb = np.sum((vec8 ** 2) * f8[:, None, :], axis=-1)
        n_orb = 2.0 * np.sum(w8[:, None] * w_orb, axis=0)
        nL = [float(n_orb[2 * l] + n_orb[2 * l + 1]) for l in range(4)]
        E_b0_M = float(ev8[-1, 0] * 1000.0)
        E_b1_M = float(ev8[-1, 1] * 1000.0)
        wb0 = vec8[-1, :, 0] ** 2
        wb1 = vec8[-1, :, 1] ** 2
        wS1 = float(wb0[1] + wb0[3])
        wS2 = float(wb1[5] + wb1[7])
        print(f"  Table II [{mode:5s}]: n_tot={n_1uc:.4f} (Q_Sr={Q_Sr:.4f}, p_avg={Q_Sr/4:.4f}) | "
              f"n_S1={nL[0]+nL[1]:.4f}, n_S2={nL[2]+nL[3]:.4f} | "
              f"S1(L1-L2)={E_b0_M:+6.2f} meV ({wS1*100:.1f}% S1), S2(L3-L4)={E_b1_M:+6.2f} meV ({wS2*100:.1f}% S2)")
        assert E_b0_M < 0.0 and E_b1_M > 100.0 and wS1 > 0.97 and wS2 > 0.97
        if mode in ("bct", "zero"):
            assert abs(E_b0_M - E_S1_exact) < 1e-9 and abs(E_b1_M - E_S2_exact) < 1e-9
        if mode == "bct":
            Q_Sr_bct = Q_Sr
    print("  => CONFIRMED UNRESOLVED INTERNAL INCONSISTENCY IN 2512.17625: text/abstract/Fig. S8 claim Stack 1 (interface)")
    print("     hosts gamma, whereas Table II (all 3 inter-bilayer forms) puts Stack 1 < 0 and Stack 2 (surface) > +104 meV.")

    print(f"  Interfacial Sr-reservoir thickness dilution (Q_Sr = {Q_Sr_bct:.4f} h+/u.c., p_avg = Q_Sr/(4*N_UC)):")
    for N_UC in [0.5, 1.0, 2.0, 3.0, 4.0, 5.0]:
        p_avg = Q_Sr_bct / (4.0 * N_UC)
        Eg_y, *_ = solve_kanamori_hf(p_slao, 3.77, 0.56, n_BL=3.0 - 2.0 * p_avg, Nk=240, T=0.005, base=base_slao)
        Eg_u, *_ = solve_kanamori_hf(p_slao, 3.685, 0.61, n_BL=3.0 - 2.0 * p_avg, Nk=240, T=0.005, base=base_slao)
        Eg_j, *_ = solve_kanamori_hf(p_slao, 3.40, 0.60, n_BL=3.0 - 2.0 * p_avg, Nk=240, T=0.005, base=base_slao)
        print(f"    N_UC={N_UC:3.1f}: p_avg={p_avg:.4f} | Yue={Zz_m2*Eg_y:+6.1f} | Ushio={Zz_m2*Eg_u:+6.1f} | Jiang={Zz_m2*Eg_j:+6.1f} meV")

    print("  Photoemission depth weights (d_BL = 10.36 A):")
    d_BL = 10.36
    for lam in [4.5, 5.5, 7.0, 8.5]:
        for N_UC in [1, 2, 3]:
            w = np.exp(-np.arange(2 * N_UC) * d_BL / lam)
            w /= w.sum()
            w_bot1UC = float(w[-2] + w[-1])
            print(f"    lam={lam:3.1f} A, {N_UC} UC: top_BL={w[0]*100:5.2f}%, BL2={w[1]*100:5.2f}%, bottom_1UC={w_bot1UC*100:7.4f}%")
            if N_UC == 3:
                assert w_bot1UC < 0.01

    # -------------------------------------------------------------------------
    # CHECK 8 (REQUEST 1): Complete Sample-by-Sample Test of All 7 ARPES Datasets
    # -------------------------------------------------------------------------
    print("\n[8] REQUEST 1: SAMPLE-BY-SAMPLE QUANTITATIVE TEST OF ALL SEVEN ARPES DATASETS")

    # 8A. Directly constrained datasets (Wang, Sun, P. Li, Ran):
    print("\n  [8A] DIRECTLY CONSTRAINED DATASETS (MEASURED delta, LUTTINGER p, OR STRAIN SERIES)")
    # (1) Wang et al. (2504.16372): La2PrNi2O7/SLAO (-2.01% nom / -1.86% eff, cryo-EELS delta~0):
    print("  1. Wang 2504.16372 (La2PrNi2O7/SLAO, delta~0, obs -71 meV at 150 eV & submerged at 200 eV):")
    for tag, eps in [("nom -2.01%", -2.01), ("eff -1.86%", -1.86)]:
        p = interp_ryee(eps)
        base = precompute_bilayer_base(p, Nk=240)
        Zz = get_Zz(eps)
        dz1, dz2 = 2.0 * Zz * 2.8, 2.0 * Zz * 8.4
        row = []
        for cname, sname, U, J in CRPA_SETS:
            eg_q = Zz * solve_kanamori_hf(p, U, J, n_BL=3.0, Nk=240, T=0.005, base=base)[0]
            row.append(f"{sname}={eg_q:+5.1f} [{classify_regime(eg_q, dz1)}/{classify_regime(eg_q, dz2)}]")
        print(f"     {tag}: " + " | ".join(row))

    # (2) Sun et al. (2507.07409): La2.79Sr0.21Ni2O7/SLAO (-2.01%, Luttinger net p~0 vs uncompensated p=+0.105):
    print("  2. Sun 2507.07409 (La2.79Sr0.21Ni2O7/SLAO, -2.01%, obs -75+/-5 meV; Luttinger n_x2y2=0.45 => net p~0):")
    p_sun = interp_ryee(-2.01)
    base_sun = precompute_bilayer_base(p_sun, Nk=240)
    Zz_sun = get_Zz(-2.01)
    dz2_sun = 2.0 * Zz_sun * 8.4
    for tag, ph in [("Compensated p=0.000", 0.0), ("Uncompensated p=0.105", 0.105)]:
        row = []
        for cname, sname, U, J in CRPA_SETS:
            eg_q = Zz_sun * solve_kanamori_hf(p_sun, U, J, n_BL=3.0 - 2.0 * ph, Nk=240, T=0.005, base=base_sun)[0]
            row.append(f"{sname}={eg_q:+5.1f} [{classify_regime(eg_q, dz2_sun)}]")
        print(f"     {tag:22s}: " + " | ".join(row))

    # (3) P. Li et al. (2501.09255): La2.85Pr0.15Ni2O7/SLAO (-2.00%, measured Luttinger p = 0.21 +/- 0.05, single hv=200 eV):
    print("  3. P. Li 2501.09255 (La2.85Pr0.15Ni2O7/SLAO, -2.00%, measured p=0.21+/-0.05, obs open at single hv=200 eV):")
    dz1_m2 = 2.0 * Zz_m2 * 2.8
    dz2_m2 = 2.0 * Zz_m2 * 8.4
    for cname, sname, U, J in CRPA_SETS:
        print(f"     {cname}:")
        for ph in (0.16, 0.21, 0.26):
            eg_r = Zz_m2 * solve_kanamori_hf(p_slao, U, J, n_BL=3.0 - 2.0 * ph, d_eps0_ext=0.0, Nk=240, T=0.005, base=base_slao)[0]
            eg_m = Zz_m2 * solve_kanamori_hf(p_slao, U, J, n_BL=3.0 - 2.0 * ph, d_eps0_ext=JIANG_DCF_DINT * 0.5 * ph, Nk=240, T=0.005, base=base_slao)[0]
            print(f"       p={ph:.2f} (rigid): EgQP={eg_r:+5.1f} meV | Reg(0)={classify_regime(eg_r,0):10s} "
                  f"Reg(1.7)={classify_regime(eg_r,dz1_m2):10s} Reg(5.1)={classify_regime(eg_r,dz2_m2):10s} "
                  f"Reg(17)={classify_regime(eg_r,17.0):10s} Reg(25)={classify_regime(eg_r,25.0):10s} | 50% O-int={eg_m:+5.1f}")
            if sname == "Yue cRPA" and abs(ph - 0.21) < 1e-9:
                assert eg_r > dz2_m2 and eg_r < 17.0

    # (4) Ran et al. (2611.39754): La1.5Pr1.5Ni2O7 strain series (STO, LSAT, LAO, SC SLAO) + O-def SLAO:
    print("  4. Ran 2611.39754 (3-UC La1.5Pr1.5Ni2O7 strain series, delta unmeasured):")
    for sub, eps_n, eps_e in [("STO", +1.90, +2.13), ("LSAT", +0.90, +1.13), ("LAO", -1.20, -0.98), ("SLAO", -2.00, -1.78)]:
        bn = precompute_bilayer_base(interp_ryee(eps_n), Nk=240)
        be = precompute_bilayer_base(interp_ryee(eps_e), Nk=240)
        r_n, r_e = [], []
        for cname, sname, U, J in CRPA_SETS:
            en = get_Zz(eps_n) * solve_kanamori_hf(interp_ryee(eps_n), U, J, n_BL=3.0, Nk=240, T=0.005, base=bn)[0]
            ee = get_Zz(eps_e) * solve_kanamori_hf(interp_ryee(eps_e), U, J, n_BL=3.0, Nk=240, T=0.005, base=be)[0]
            r_n.append(f"{sname}={en:+5.1f}")
            r_e.append(f"{sname}={ee:+5.1f}")
        print(f"     {sub:4s} (nom {eps_n:+5.2f}%): " + " | ".join(r_n) + f"   || (Pr-eff {eps_e:+5.2f}%): " + " | ".join(r_e))

    # 8B. Unmeasured-stoichiometry / hypothesis-dependent datasets (Shen 2502.17831, Y. Li 2604.08430, Miao 2608.03908):
    print("\n  [8B] UNMEASURED-STOICHIOMETRY DATASETS (2502.17831, 2604.08430, 2608.03908): CONDITIONAL THRESHOLDS")
    cond_cases = [
        ("2502.17831 / 2604.08430 SLAO (nom -2.00%)", -2.00),
        ("2502.17831 / 2604.08430 PrSm (eff -1.70%)", -1.70),
        ("2608.03908 NAO (nom -2.14%)",               -2.14),
        ("2608.03908 NAO La2Pr (eff -1.99%)",         -1.99),
        ("2608.03908 SLAO La2Pr (eff -1.86%)",        -1.86),
    ]
    for label, eps in cond_cases:
        p = interp_ryee(eps)
        base = precompute_bilayer_base(p, Nk=240)
        Zz = get_Zz(eps)
        dz1, dz2 = 2.0 * Zz * 2.8, 2.0 * Zz * 8.4
        print(f"\n  {label} (Zz={Zz:.3f}, dz1={dz1:.2f}, dz2={dz2:.2f} meV):")
        for cname, sname, U, J in CRPA_SETS:
            vals = {}
            for di in (0.0, 0.10, 0.15, 0.20):
                vals[di] = Zz * solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * di, d_eps0_ext=JIANG_DCF_DINT * di, Nk=240, T=0.005, base=base)[0]
            dc0 = brentq(lambda di: Zz * solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * di, d_eps0_ext=JIANG_DCF_DINT * di, Nk=240, T=0.005, base=base)[0], -0.2, 0.4, xtol=1e-4)
            dc1 = brentq(lambda di: Zz * solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * di, d_eps0_ext=JIANG_DCF_DINT * di, Nk=240, T=0.005, base=base)[0] - dz1, -0.2, 0.4, xtol=1e-4)
            dc2 = brentq(lambda di: Zz * solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * di, d_eps0_ext=JIANG_DCF_DINT * di, Nk=240, T=0.005, base=base)[0] - dz2, -0.2, 0.4, xtol=1e-4)
            dc25 = brentq(lambda di: Zz * solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * di, d_eps0_ext=JIANG_DCF_DINT * di, Nk=240, T=0.005, base=base)[0] - 25.0, -0.2, 0.5, xtol=1e-4)
            pc0 = brentq(lambda ph: Zz * solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * ph, d_eps0_ext=0.0, Nk=240, T=0.005, base=base)[0], -0.2, 0.5, xtol=1e-4)
            pc2 = brentq(lambda ph: Zz * solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * ph, d_eps0_ext=0.0, Nk=240, T=0.005, base=base)[0] - dz2, -0.2, 0.5, xtol=1e-4)
            print(f"    {sname:10s}: d=0:{vals[0.0]:+6.1f}, +.10:{vals[0.10]:+5.1f} [{classify_regime(vals[0.10], dz2):>10s}], "
                  f"+.15:{vals[0.15]:+5.1f}, +.20:{vals[0.20]:+5.1f} | "
                  f"dc(0)={dc0:.3f}, dc(dz1)={dc1:.3f}, dc(dz2)={dc2:.3f}, dc(25)={dc25:.3f} | pc(0)={pc0:.3f}, pc(dz2)={pc2:.3f}")
            assert vals[0.0] < 0.0
            if eps == -2.00 and sname == "Yue cRPA":
                assert dz1 < vals[0.10] < dz2

    # 8C. Stoichiometric surface-BL3 alternative (Zhang 2611.23595: n=2.89 -> p=+0.055, |tzp| reduced 7%):
    print("\n  [8C] ALTERNATIVE STOICHIOMETRIC SURFACE-BL3 ROUTE (Zhang 2611.23595: p_BL3=+0.055, 7% |tzp| drop)")
    for label, eps in [("SLAO -2.00%", -2.00), ("NAO -2.14%", -2.14)]:
        p = interp_ryee(eps)
        Zz = get_Zz(eps)
        d_tzp_surf = +0.07 * abs(p["tzp"])
        b0 = precompute_bilayer_base(p, Nk=240)
        bs = precompute_bilayer_base(p, Nk=240, d_tzp=d_tzp_surf)
        print(f"    {label} (d_tzp = {d_tzp_surf*1e3:+.1f} meV, p_BL3 = +0.055):")
        for cname, sname, U, J in CRPA_SETS:
            e0 = Zz * solve_kanamori_hf(p, U, J, n_BL=3.0, Nk=240, T=0.005, base=b0)[0]
            es1 = Zz * solve_kanamori_hf(p, U, J, n_BL=2.89, d_tzp=d_tzp_surf, Nk=240, T=0.005, base=bs)[0]
            es2 = Zz * solve_kanamori_hf(p, U, J, n_BL=2.89, d_tzp=d_tzp_surf, d_eps0_ext=-0.15, Nk=240, T=0.005, base=bs)[0]
            print(f"      {sname:10s}: bulk={e0:+6.1f} -> BL3(p+tzp)={es1:+6.1f} meV -> BL3(p+tzp+dCF=-0.15)={es2:+6.1f} meV")

    # -------------------------------------------------------------------------
    # CHECK 9: Free-Electron kz(hv) Phase & Bilayer Interference Registry
    # -------------------------------------------------------------------------
    print("\n[9] FREE-ELECTRON kz(hv) & BILAYER INTERFERENCE REGISTRY (a=3.756 A, c=20.72 A, V0=10 eV, phi=4.5 eV)")
    C_k = 0.26246829
    kM2 = 2.0 * (np.pi / 3.756) ** 2
    c_slao = 20.72
    d_NiNi = 4.00
    print(f"  {'hv(eV)':>6} {'kz(A^-1)':>9} {'kz/(4pi/c)':>11} {'cos(kz*c/2)':>12} {'cos^2(kz*d/2)':>14} {'ARPES datasets':>32}")
    hv_map = [
        (63,  "Shen 2502.17831, Miao 2608.03908"),
        (70,  "Y. Li 2604.08430 (kz~0, M)"),
        (75,  "Ran 2611.39754 (crosses EF)"),
        (103, "Y. Li, Miao, Ran (gamma ext., A)"),
        (150, "Wang 2504.16372, Sun 2507.07409"),
        (153, "Ran 2611.39754 (-50 meV, A)"),
        (200, "P. Li 2501.09255, Wang (fades)"),
    ]
    kz_vals = {}
    for hv, desc in hv_map:
        kz = float(np.sqrt(C_k * (hv - 4.5 + 10.0) - kM2))
        q_half = kz / (4.0 * np.pi / c_slao)
        c_disp = float(np.cos(kz * c_slao / 2.0))
        me_int = float(np.cos(kz * d_NiNi / 2.0) ** 2)
        kz_vals[hv] = (kz, q_half, c_disp, me_int)
        print(f"  {hv:6d} {kz:9.4f} {q_half:11.3f} {c_disp:+12.3f} {me_int:14.3f}   {desc}")
    assert kz_vals[70][2] > 0.85 and kz_vals[200][2] > 0.85
    assert kz_vals[103][2] < -0.85 and kz_vals[153][2] < -0.85
    assert kz_vals[150][3] > 0.95 and kz_vals[153][3] > 0.95
    assert kz_vals[103][3] < 0.35 and kz_vals[200][3] < 0.15

    V0_grid = np.linspace(8.0, 14.0, 61)
    for hv_chk, label in [(150, "150 eV"), (153, "153 eV"), (200, "200 eV")]:
        kzs = np.sqrt(C_k * (hv_chk - 4.5 + V0_grid) - kM2)
        cdisps = np.cos(kzs * c_slao / 2.0)
        vis = np.cos(kzs * d_NiNi / 2.0) ** 2
        print(f"  V0 sensitivity [8, 14] eV at {label}: cos(kz*c/2) in [{cdisps.min():+.3f}, {cdisps.max():+.3f}], "
              f"cos^2(kz*d/2) in [{vis.min():.3f}, {vis.max():.3f}]")
        if hv_chk in (150, 153):
            assert cdisps.max() < -0.20 and vis.min() > 0.92
        else:
            assert cdisps.min() > 0.75 and vis.max() < 0.25

    for d_test, d_lab in [(3.82, "Ran 2611.39754"), (4.00, "SLAO baseline"), (4.28, "Yue 2501.06875")]:
        v63 = float(np.cos(kz_vals[63][0] * d_test / 2.0) ** 2)
        v70 = float(np.cos(kz_vals[70][0] * d_test / 2.0) ** 2)
        v150 = float(np.cos(kz_vals[150][0] * d_test / 2.0) ** 2)
        v200 = float(np.cos(kz_vals[200][0] * d_test / 2.0) ** 2)
        print(f"  d_NiNi = {d_test:.2f} A ({d_lab:14s}): cos^2 = {v63:.3f} (63 eV), {v70:.3f} (70 eV), {v150:.3f} (150 eV), {v200:.3f} (200 eV)")

    print("\n" + "=" * 92)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 92)


if __name__ == "__main__":
    main()
