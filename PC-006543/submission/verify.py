#!/usr/bin/env python3
"""
Verification script for PC-006543:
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
    ("Yue cRPA (2501.06875)",          3.770, 0.560),
    ("Ushio/Chr cRPA (2506.20497)",    3.685, 0.610),
    ("Jiang DMFT (2512.00301)",        3.400, 0.600),
]

# 1G. Jiang et al., arXiv:2512.00301, Table I (0 GPa DFT+DMFT):
#     delta =  0.0 : Delta = +0.25 eV, nx = 0.67, nz = 0.83, Zx = 0.42, Zz = 0.27
#     delta = +0.5 : Delta = -0.09 eV, nx = 0.63, nz = 0.37, Zx = 0.54, Zz = 0.66
#     delta = -0.5 : pyr: Delta = +1.55 eV, nx = 0.49, nz = 1.98 (n_pyr = 2.47)
#                    oct: Delta = +0.01 eV, nx = 0.63, nz = 0.90 (n_oct = 1.53)
JIANG_DCF_DINT = (-0.09 - 0.25) / 0.5      # -0.68 eV per interstitial O/f.u.
JIANG_DCF_DVAC = (0.01 - 0.25) / 0.5       # -0.48 eV per apical vacancy/f.u. (intact NiO6)
JIANG_DNOCT_DVAC = ((0.63 + 0.90) - 1.50) / 0.5  # +0.06 e-/Ni per apical vacancy/f.u.
JIANG_DNPYR_DVAC = ((0.49 + 1.98) - 1.50) / 0.5  # +1.94 e-/Ni per apical vacancy/f.u. (0.97 at d=-0.5)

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
LI_1UC_T_INTERBL = -0.028  # eV


# =============================================================================
# 2. CORE SOLVERS (4-ORBITAL BILAYER, KANAMORI-HF, KUBO-BOLTZMANN R_H)
# =============================================================================

def interp_ryee(eps):
    return {k: float(np.interp(eps, RYEE_STRAINS, v)) for k, v in RYEE_TABLE_S1.items()}


def eval_bilayer(p, Nk=140, d_eps0=0.0, d_tzp=0.0):
    """Closed-form block diagonalization of the 4-orbital mirror-symmetric bilayer Hamiltonian."""
    k = np.linspace(0.0, 2.0 * np.pi, Nk, endpoint=False)
    kx, ky = np.meshgrid(k, k, indexing="ij")
    cx, cy = np.cos(kx), np.cos(ky)
    c2x, c2y = np.cos(2.0 * kx), np.cos(2.0 * ky)
    c3x, c3y = np.cos(3.0 * kx), np.cos(3.0 * ky)

    eps0 = p["eps0"] + d_eps0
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

    # Mirror-parity block diagonalization into mirror-even (+) and mirror-odd (-) 2x2 sectors:
    ap, dp, bp = h11 + h13, h22 + h24, h12 + h14
    am, dm, bm = h11 - h13, h22 - h24, h12 - h14
    trp, radp = 0.5 * (ap + dp), np.sqrt(0.25 * (ap - dp) ** 2 + bp ** 2)
    trm, radm = 0.5 * (am + dm), np.sqrt(0.25 * (am - dm) ** 2 + bm ** 2)

    E = np.stack([trp - radp, trp + radp, trm - radm, trm + radm], axis=-1)
    # Closed-form gamma bonding-band maximum at M = (pi, pi) where h12 = h14 = 0 identically:
    Eg_raw = (-0.5 * eps0 - 4.0 * p["tz1"] + 4.0 * p["tz2"] + 4.0 * tz3 - 4.0 * tz5) + (tzp - 4.0 * p["tzp1"] + 4.0 * p["tzp2"])
    # Verify agreement with numerical diagonalization at M:
    m = Nk // 2
    assert abs(Eg_raw - E[m, m, 0]) < 1e-12, f"Symmetry decoupling check failed: {Eg_raw} vs {E[m, m, 0]}"

    wz_p_low = 0.5 * (1.0 + (ap - dp) / (2.0 * radp + 1e-30))
    wz_m_low = 0.5 * (1.0 + (am - dm) / (2.0 * radm + 1e-30))
    return E, Eg_raw, wz_p_low, wz_m_low


def solve_filling(E, Eg_raw, wz_p, wz_m, n_BL=3.0, T=0.003):
    """Solve chemical potential mu for n_BL electrons per bilayer (2 Ni sites)."""
    flat = E.ravel()
    N2 = E.shape[0] * E.shape[1]

    def f_occ(mu):
        x = np.clip((flat - mu) / T, -300.0, 300.0)
        return 2.0 * np.sum(1.0 / (np.exp(x) + 1.0)) / N2 - n_BL

    mu = brentq(f_occ, flat.min() - 1.0, flat.max() + 1.0, xtol=1e-11)
    x = np.clip((E - mu) / T, -300.0, 300.0)
    f = 1.0 / (np.exp(x) + 1.0)
    df = f * (1.0 - f) / T
    dos_per_Ni = float(np.sum(df) / N2)
    dos_bands = np.sum(df, axis=(0, 1)) / N2
    # Orbital-projected DOS at EF per Ni (Hellmann-Feynman weights):
    dos_zp = float(np.sum(df[:, :, 0] * wz_p + df[:, :, 1] * (1.0 - wz_p)) / N2)
    dos_zm = float(np.sum(df[:, :, 2] * wz_m + df[:, :, 3] * (1.0 - wz_m)) / N2)
    dos_z_orb = dos_zp + dos_zm
    dos_x_orb = dos_per_Ni - dos_z_orb
    nz = float(np.mean(f[:, :, 0] * wz_p + f[:, :, 1] * (1.0 - wz_p) + f[:, :, 2] * wz_m + f[:, :, 3] * (1.0 - wz_m)))
    nx = n_BL / 2.0 - nz
    return (Eg_raw - mu) * 1000.0, mu, dos_per_Ni, dos_bands, nx, nz, (dos_x_orb, dos_z_orb, dos_zp, dos_zm)


def solve_kanamori_hf(p, U, J, n_BL=3.0, d_eps0_ext=0.0, Nk=140, T=0.003):
    """
    Self-consistent paramagnetic Kanamori Hartree-Fock orbital polarization:
      Sigma_z^HF - Sigma_x^HF = [(5J - U) / 2] * (n_z - n_x),
    yielding effective crystal field eps0_eff = eps0 + d_eps0_ext + [(U - 5J) / 2] * (n_z - n_x).
    """
    alpha = (U - 5.0 * J) / 2.0

    def resid(d_cf_int):
        E, Eg_raw, wzp, wzm = eval_bilayer(p, Nk=Nk, d_eps0=d_eps0_ext + d_cf_int)
        _, _, _, _, nx, nz, _ = solve_filling(E, Eg_raw, wzp, wzm, n_BL=n_BL, T=T)
        return d_cf_int - alpha * (nz - nx)

    d_cf_int = brentq(resid, -1.0, 2.0, xtol=1e-5)
    E, Eg_raw, wzp, wzm = eval_bilayer(p, Nk=Nk, d_eps0=d_eps0_ext + d_cf_int)
    Eg_meV, mu, dos, dos_b, nx, nz, _ = solve_filling(E, Eg_raw, wzp, wzm, n_BL=n_BL, T=T)
    return Eg_meV, d_cf_int, nx, nz, dos


def compute_hall_RH(p, n_BL=3.0, d_eps0=0.0, Nk=160, T=0.015, a_A=3.756, dBL_A=10.36):
    """
    Isotropic-tau Boltzmann/Kubo Hall coefficient R_H = sigma_xy / (B * sigma_xx^2)
    (following Wang et al. 2604.02191 Appendix D) in units of 10^-3 cm^3/C.
    """
    E, Eg_raw, wzp, wzm = eval_bilayer(p, Nk=Nk, d_eps0=d_eps0)
    Eg_meV, mu, *_ = solve_filling(E, Eg_raw, wzp, wzm, n_BL=n_BL, T=0.004)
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

    I_xx = 2.0 * np.sum((vx ** 2) * df) / (Nk ** 2)
    I_xy_b = 2.0 * np.sum((vx ** 2 * myy - vx * vy * mxy) * df, axis=(0, 1)) / (Nk ** 2)
    I_xy = float(np.sum(I_xy_b))

    V_BL_cm3 = (a_A * 1e-8) ** 2 * (dBL_A * 1e-8)
    e_C = 1.602176634e-19
    pref = -(V_BL_cm3 / e_C) * 1e3  # 10^-3 cm^3 / C
    RH = pref * (I_xy / (I_xx ** 2))
    RH_bands = pref * (I_xy_b / (I_xx ** 2))
    return Eg_meV, RH, RH_bands


# =============================================================================
# 3. MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 84)
    print("VERIFICATION SUITE FOR PC-006543")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # CHECK 1: Analytical Slater-Condon / Kanamori vs. Dudarev Orbital Polarization
    # -------------------------------------------------------------------------
    print("\n[1] ANALYTICAL e_g KANAMORI-vs-DUDAREV ORBITAL-POLARIZATION IDENTITY")
    # Slater-Condon Racah check for 3d e_g doublet (d_{x^2-y^2}, d_{3z^2-r^2}):
    # U_mm = F0 + (4/49)F2 + (4/49)F4; U_xz = F0 - (4/49)F2 + (6/441)F4; J_xz = (4/49)F2 + (15/441)F4
    for F0, F2, F4 in [(4.0, 8.0, 5.0), (3.5, 7.5, 4.7)]:
        U_mm = F0 + (4.0 / 49.0) * F2 + (4.0 / 49.0) * F4
        U_xz = F0 - (4.0 / 49.0) * F2 + (6.0 / 441.0) * F4
        J_xz = (4.0 / 49.0) * F2 + (15.0 / 441.0) * F4
        assert abs((U_mm - U_xz) - 2.0 * J_xz) < 1e-14
    print("  Verified Slater-Condon identity U_mm - U_xz = 2*J_xz for 3d e_g doublet (<1e-14).")
    for name, U, J in CRPA_SETS:
        assert U > 5.0 * J, f"Expected U > 5J for {name}"
        # Spin-summed paramagnetic Kanamori HF: Sigma_m = U*(n_m/2) + (U' + U' - J)*(n_m'/2) with U'=U-2J
        Up = U - 2.0 * J
        nx_t, nz_t = 0.67, 0.83
        sig_z = U * (nz_t / 2.0) + Up * (nx_t / 2.0) + (Up - J) * (nx_t / 2.0)
        sig_x = U * (nx_t / 2.0) + Up * (nz_t / 2.0) + (Up - J) * (nz_t / 2.0)
        assert abs((sig_z - sig_x) - ((5.0 * J - U) / 2.0) * (nz_t - nx_t)) < 1e-14
        kan_coeff = (U - 5.0 * J) / 2.0
        dud_coeff = (U - J) / 2.0
        ratio = dud_coeff / kan_coeff
        print(f"  {name:30s}: (U-5J)/2 = {kan_coeff:.4f} eV, Dudarev (U-J)/2 = {dud_coeff:.4f} eV, ratio = {ratio:.2f}x")
    # Also check Ushio's slightly screened explicit U' = 2.39 eV (2506.20497):
    ushio_up_coeff = (2.0 * 2.39 - 0.61 - 3.685) / 2.0
    print(f"  Ushio explicit U'=2.39 eV     : (2U'-J-Ubar)/2 = {ushio_up_coeff:.4f} eV, Dudarev ratio = {1.5375 / ushio_up_coeff:.2f}x")
    assert abs((3.77 - 0.56) / (3.77 - 5 * 0.56) - 3.309278) < 1e-4
    assert abs((3.685 - 0.61) / (3.685 - 5 * 0.61) - 4.842520) < 1e-4
    assert abs((3.40 - 0.60) / (3.40 - 5 * 0.60) - 7.000000) < 1e-6

    # -------------------------------------------------------------------------
    # CHECK 2: Analytical Hellmann-Feynman Susceptibility & Two-Reservoir Lifshitz-Kink Theorem
    # -------------------------------------------------------------------------
    print("\n[2] HELLMANN-FEYNMAN SUSCEPTIBILITIES & TWO-RESERVOIR LIFSHITZ-KINK THEOREM (RYEE 2506.21480)")
    print(f"  {'eps(%)':>6} {'Eg_PBE':>8} {'DOS':>6} {'N_x^orb':>8} {'dEg/dp':>8} {'dEg/dCF':>8} {'HF_dCF':>8} {'dEg/d|tzp|':>10} {'HF_tzp':>8} {'p_c':>8}")
    kink_data = {}
    for eps in [-3.0, -2.5, -2.25, -2.0, -1.0, 0.0, 2.0]:
        p = interp_ryee(eps)
        E0, Eg0, wzp, wzm = eval_bilayer(p, Nk=180)
        Eg_meV, mu0, dos, dos_b, nx, nz, (dx_orb, dz_orb, dzp, dzm) = solve_filling(E0, Eg0, wzp, wzm, n_BL=3.0, T=0.005)
        # Derivatives via small central finite difference
        dp = 0.001
        Eg_p, *_ = solve_filling(E0, Eg0, wzp, wzm, n_BL=3.0 - 2.0 * dp, T=0.005)
        Eg_m, *_ = solve_filling(E0, Eg0, wzp, wzm, n_BL=3.0 + 2.0 * dp, T=0.005)
        dEg_dp = (Eg_p - Eg_m) / (2.0 * dp) / 1000.0
        dCF = 0.002
        Ep, Egp, wzpp, wzmp = eval_bilayer(p, Nk=180, d_eps0=dCF)
        Em, Egm, wzpm, wzmm = eval_bilayer(p, Nk=180, d_eps0=-dCF)
        Eg_cfp, *_ = solve_filling(Ep, Egp, wzpp, wzmp, n_BL=3.0, T=0.005)
        Eg_cfm, *_ = solve_filling(Em, Egm, wzpm, wzmm, n_BL=3.0, T=0.005)
        dEg_dCF = (Eg_cfp - Eg_cfm) / (2.0 * dCF) / 1000.0
        dt = 0.002
        Etp, Egtp, wztpp, wztmp = eval_bilayer(p, Nk=180, d_tzp=-dt)
        Etm, Egtm, wztpm, wztmm = eval_bilayer(p, Nk=180, d_tzp=+dt)
        Eg_tp, *_ = solve_filling(Etp, Egtp, wztpp, wztmp, n_BL=3.0, T=0.005)
        Eg_tm, *_ = solve_filling(Etm, Egtm, wztpm, wztmm, n_BL=3.0, T=0.005)
        dEg_dtzp = (Eg_tp - Eg_tm) / (2.0 * dt) / 1000.0

        # Analytical Hellmann-Feynman predictions:
        hf_dp = 1.0 / dos
        hf_dcf = -dx_orb / dos
        hf_tzp = -(1.0 - (dzp - dzm) / dos)
        assert abs(dEg_dp - hf_dp) < 3e-3, f"HF dp mismatch: {dEg_dp} vs {hf_dp}"
        assert abs(dEg_dCF - hf_dcf) < 3e-3, f"HF dCF mismatch: {dEg_dCF} vs {hf_dcf}"
        assert abs(dEg_dtzp - hf_tzp) < 3e-3, f"HF tzp mismatch: {dEg_dtzp} vs {hf_tzp}"

        pc = brentq(lambda ph: solve_filling(E0, Eg0, wzp, wzm, n_BL=3.0 - 2.0 * ph, T=0.005)[0], -0.4, 0.4, xtol=1e-5)
        kink_data[eps] = (Eg_meV, dos, dos_b[0], dx_orb, dEg_dp, dEg_dCF, dEg_dtzp, pc)
        print(f"  {eps:+6.2f} {Eg_meV:+8.2f} {dos:6.3f} {dx_orb:8.3f} {dEg_dp:+8.3f} {dEg_dCF:+8.3f} {hf_dcf:+8.3f} {dEg_dtzp:+10.3f} {hf_tzp:+8.3f} {pc:+8.4f}")

    dos_jump = kink_data[-2.0][1] / kink_data[-3.0][1]
    dp_jump = kink_data[-3.0][4] / kink_data[-2.0][4]
    dcf_jump = kink_data[-3.0][5] / kink_data[-2.0][5]
    dtzp_jump = kink_data[-3.0][6] / kink_data[-2.0][6]
    print(f"  Verified all 3 Hellmann-Feynman susceptibility identities to < 3e-3 across all 7 strains!")
    print(f"  Lifshitz-kink jumps (-2.0% open -> -3.0% submerged): DOS drops {dos_jump:.2f}x | "
          f"dEg/dp jumps {dp_jump:.2f}x | dEg/dCF jumps {dcf_jump:.2f}x | dEg/d|tzp| jumps {dtzp_jump:.2f}x")
    assert dos_jump > 2.6 and dp_jump > 2.6 and dcf_jump > 2.4 and dtzp_jump > 2.5

    # Check bare strain slope in submerged [-3.0%, -2.5%] vs pinned [-2.0%, 0.0%]:
    slope_sub = (kink_data[-2.5][0] - kink_data[-3.0][0]) / 0.5
    slope_pin = (kink_data[0.0][0] - kink_data[-2.0][0]) / 2.0
    print(f"  Bare PBE strain slope: submerged [-3%,-2.5%] = {slope_sub:+.1f} meV/%, pinned [-2%,0%] = {slope_pin:+.1f} meV/% (ratio {slope_sub/slope_pin:.2f}x)")

    # Check Wang et al. (2504.16372) 5-10x DFT+U overestimate resolution:
    wang_dftu_shift = -210.0  # meV (experimental c, U=3.5 eV, 0% -> -2%, 2504.16372 p. 7 & S17)
    wang_obs_shift = -71.0 - (-50.0)  # -21.0 meV (ozone-treated film vs relaxed bulk)
    wang_Zz_center, wang_Zz_lo, wang_Zz_hi = 1.0 / 7.0, 1.0 / 10.0, 1.0 / 4.0
    print(f"  Wang 2504.16372 check: Zz * (-210 meV) = {wang_Zz_center*wang_dftu_shift:.1f} meV "
          f"(range [{wang_Zz_hi*wang_dftu_shift:.1f}, {wang_Zz_lo*wang_dftu_shift:.1f}] meV) vs observed {wang_obs_shift:.1f} meV.")

    # Check Amam (0%, tilted 168 deg) -> Fmmm/I4mmm (0%, untilted 180 deg) shift from Leonov 2608.14810 Tables I & III:
    amam_term = -4.0 * (-0.061) + (-0.501)   # -0.257 eV
    fmmm0_term = -4.0 * (-0.110) + (-0.579)  # -0.139 eV
    straighten_meV = (fmmm0_term - amam_term) * 1000.0
    assert abs(straighten_meV - 118.0) < 1e-9
    print(f"  Octahedral straightening shift (Leonov 2608.14810 Amam->Fmmm at 0%): d(-4*tz1 + tzp) = {straighten_meV:+.1f} meV bare.")

    # -------------------------------------------------------------------------
    # CHECK 3: Multi-Model Benchmark Across All Published MLWF Tables (~-2%)
    # -------------------------------------------------------------------------
    print("\n[3] CROSS-MODEL COMPARISON AT -2% STRAIN (4-ORBITAL DIAGONALIZATION)")
    bench_models = [
        ("Ryee PBE (-2.0%)",        interp_ryee(-2.0)),
        ("Ryee PBE (-2.5%)",        interp_ryee(-2.5)),
        ("Wang SCAN (SLAO)",        WANG_SCAN_TB["SLAO"]),
        ("Wang SCAN (LAO)",         WANG_SCAN_TB["LAO"]),
        ("Yue exp-STEM (0.5 UC)",   YUE_05UC_TB),
        ("Bhatta DFT+U (-2.5%)",    BHATTA_DFTU_TB),
    ]
    for mname, mp in bench_models:
        E, Eg_raw, wzp, wzm = eval_bilayer(mp, Nk=140)
        Eg_meV, _, dos, _, nx, nz, _ = solve_filling(E, Eg_raw, wzp, wzm, n_BL=3.0, T=0.003)
        pc = brentq(lambda ph: solve_filling(E, Eg_raw, wzp, wzm, n_BL=3.0 - 2.0 * ph, T=0.003)[0], -0.4, 0.6, xtol=1e-5)
        print(f"  {mname:22s}: Delta_CF={mp['eps0']:.3f} eV, tzp={mp['tzp']:+.3f} eV | Eg(n=3)={Eg_meV:+7.1f} meV | p_c={pc:+.4f} h+/Ni")

    # -------------------------------------------------------------------------
    # CHECK 4: Zero-Free-Parameter Kanamori-HF + DMFT Zz(eps) 3-Regime Phase Diagram
    # -------------------------------------------------------------------------
    print("\n[4] ZERO-FREE-PARAMETER KANAMORI-HF + DMFT Zz(eps) 3-REGIME PHASE DIAGRAM")
    for cname, U, J in CRPA_SETS:
        print(f"\n  --- {cname} (U={U:.3f}, J={J:.3f}, (U-5J)/2={(U-5*J)/2:.3f} eV) ---")
        print(f"  {'eps(%)':>6} {'Eg_KHF':>8} {'Zz':>6} {'EgQP_2D':>8} {'[kz_min, kz_max]':>18} {'Regime':>9} {'p_c(Sr)':>9} {'d_int,c':>9}")
        for eps in [-3.0, -2.5, -2.14, -2.0, -1.86, -1.6, -1.2, 0.0, 1.0, 2.0]:
            p = interp_ryee(eps)
            Eg_khf, _, _, _, _ = solve_kanamori_hf(p, U, J, n_BL=3.0, Nk=120)
            Zz = 1.0 / float(np.interp(eps, LEONOV_STRAINS, LEONOV_MZ))
            Eg_qp = Zz * Eg_khf
            # Inter-bilayer kz half-bandwidth from Li 2512.17625 Table II (|t_inter-BL^z| = 28 meV):
            dz = 2.0 * Zz * abs(LI_1UC_T_INTERBL) * 1000.0
            elo, ehi = Eg_qp - dz, Eg_qp + dz
            reg = "I (sub)" if ehi < 0 else ("III (open)" if elo > 0 else "II (3D)")
            pc = brentq(lambda ph: solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * ph, Nk=100)[0], -0.4, 0.5, xtol=1e-4)
            dic = brentq(lambda di: solve_kanamori_hf(p, U, J, n_BL=3.0 - 2.0 * di, d_eps0_ext=JIANG_DCF_DINT * di, Nk=100)[0], -0.4, 0.4, xtol=1e-4)
            print(f"  {eps:+6.2f} {Eg_khf:+8.1f} {Zz:6.3f} {Eg_qp:+8.1f} [{elo:+6.1f}, {ehi:+6.1f}] {reg:>9s} {pc:+9.4f} {dic:+9.4f}")
        eps_c = brentq(lambda e: solve_kanamori_hf(interp_ryee(e), U, J, n_BL=3.0, Nk=100)[0], -3.0, 2.0, xtol=1e-3)
        print(f"  => 2D stoichiometric Lifshitz critical strain eps_c = {eps_c:+.3f}%")
        assert -2.0 < eps_c < -0.5

    # Check R-site chemical pressure shift on fixed SLAO (a_SLAO = 3.756 A):
    # Bulk La3Ni2O7 a0 = 3.833 A -> eps = -2.009%; La2PrNi2O7 a0 = 3.827 A (2608.01295) -> eps = -1.855% (+0.154%)
    eps_La3 = (3.756 - 3.833) / 3.833 * 100.0
    eps_La2Pr = (3.756 - 3.827) / 3.827 * 100.0
    d_eps_Pr = eps_La2Pr - eps_La3
    Zz_m2 = 1.0 / float(np.interp(-2.0, LEONOV_STRAINS, LEONOV_MZ))
    Eg_y_La3, *_ = solve_kanamori_hf(interp_ryee(eps_La3), 3.77, 0.56, Nk=120)
    Eg_y_La2Pr, *_ = solve_kanamori_hf(interp_ryee(eps_La2Pr), 3.77, 0.56, Nk=120)
    Eg_y_m16, *_ = solve_kanamori_hf(interp_ryee(-1.60), 3.77, 0.56, Nk=120)
    print(f"\n  R-site chemical pressure on SLAO: La3 ({eps_La3:.2f}%) -> La2Pr ({eps_La2Pr:.2f}%, d_eps={d_eps_Pr:+.2f}%): "
          f"dEg_QP = {Zz_m2*(Eg_y_La2Pr - Eg_y_La3):+.1f} meV; to -1.60% (Pr/Sm): dEg_QP = {Zz_m2*(Eg_y_m16 - Eg_y_La3):+.1f} meV.")

    # -------------------------------------------------------------------------
    # CHECK 5: Dual-Branch (V-Shaped) Oxygen Stoichiometry at eps = -2.0%
    # -------------------------------------------------------------------------
    print("\n[5] DUAL-BRANCH (V-SHAPED) OXYGEN STOICHIOMETRY E_gamma(delta) AT -2.0%")
    p_slao = interp_ryee(-2.0)
    Eg0_y, *_ = solve_kanamori_hf(p_slao, 3.77, 0.56, n_BL=3.0, Nk=120)
    Eg_int10_y, *_ = solve_kanamori_hf(p_slao, 3.77, 0.56, n_BL=3.0 - 0.20, d_eps0_ext=JIANG_DCF_DINT * 0.10, Nk=120)
    Eg_vac20_y, *_ = solve_kanamori_hf(p_slao, 3.77, 0.56, n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.20, d_eps0_ext=JIANG_DCF_DVAC * 0.20, Nk=120)
    Eg_vac50_y, *_ = solve_kanamori_hf(p_slao, 3.77, 0.56, n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.50, d_eps0_ext=JIANG_DCF_DVAC * 0.50, Nk=120)
    Eg_naive50_y, *_ = solve_kanamori_hf(p_slao, 3.77, 0.56, n_BL=3.0 + 1.0, d_eps0_ext=0.0, Nk=120)
    print(f"  Yue cRPA (-2.0%): delta=0 -> Eg_QP={Zz_m2*Eg0_y:+.1f} meV (bare {Eg0_y:+.1f})")
    print(f"    Interstitial delta=+0.10: Eg_QP={Zz_m2*Eg_int10_y:+.1f} meV (shift {Zz_m2*(Eg_int10_y-Eg0_y):+.1f} meV, bare {Eg_int10_y:+.1f})")
    print(f"    Vacancy      delta=-0.20: Eg_QP={Zz_m2*Eg_vac20_y:+.1f} meV (shift {Zz_m2*(Eg_vac20_y-Eg0_y):+.1f} meV, bare {Eg_vac20_y:+.1f})")
    print(f"    Vacancy      delta=-0.50: Eg_QP={Zz_m2*Eg_vac50_y:+.1f} meV (shift {Zz_m2*(Eg_vac50_y-Eg0_y):+.1f} meV, bare {Eg_vac50_y:+.1f})")
    print(f"    NAIVE rigid-e delta=-0.50: Eg_QP={Zz_m2*Eg_naive50_y:+.1f} meV (shift {Zz_m2*(Eg_naive50_y-Eg0_y):+.1f} meV -- WRONG SIGN!)")
    # Verify V-shaped minimum strictly at delta = 0:
    assert Eg_int10_y > Eg0_y and Eg_vac20_y > Eg0_y and Eg_vac50_y > 0.0 and Eg_naive50_y < Eg0_y

    # Cross-check V-shape on Wang SCAN SLAO (2604.02191):
    E_ws0, Eg_ws0, wzp, wzm = eval_bilayer(WANG_SCAN_TB["SLAO"], Nk=140)
    scan_0 = solve_filling(E_ws0, Eg_ws0, wzp, wzm, n_BL=3.0)[0]
    E_wsi, Eg_wsi, wzpi, wzmi = eval_bilayer(WANG_SCAN_TB["SLAO"], Nk=140, d_eps0=JIANG_DCF_DINT * 0.10)
    scan_int10 = solve_filling(E_wsi, Eg_wsi, wzpi, wzmi, n_BL=3.0 - 0.20)[0]
    E_wsv, Eg_wsv, wzpv, wzmv = eval_bilayer(WANG_SCAN_TB["SLAO"], Nk=140, d_eps0=JIANG_DCF_DVAC * 0.50)
    scan_vac50 = solve_filling(E_wsv, Eg_wsv, wzpv, wzmv, n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.50)[0]
    print(f"  Wang SCAN SLAO cross-check: delta=0 -> {scan_0:+.1f} meV; delta=+0.10 -> {scan_int10:+.1f} meV; delta=-0.50 -> {scan_vac50:+.1f} meV")
    assert scan_0 < 0.0 and scan_int10 > 0.0 and scan_vac50 > 0.0

    # -------------------------------------------------------------------------
    # CHECK 6: Kubo-Boltzmann Three-Route Hall Diagnostic (R_H)
    # -------------------------------------------------------------------------
    print("\n[6] PARAMETER-FREE KUBO-BOLTZMANN THREE-ROUTE HALL DIAGNOSTIC (R_H)")
    print("  Route 1 (Strain, Ryee Table S1):")
    rh_strain = {}
    for eps in [-2.5, -2.0, -1.0, 0.0, 2.0]:
        Eg, RH, RHb = compute_hall_RH(interp_ryee(eps), n_BL=3.0, Nk=160)
        rh_strain[eps] = (Eg, RH, RHb)
        print(f"    eps={eps:+5.2f}%: Eg={Eg:+6.1f} meV, R_H={RH:+7.3f} x10^-3 cm3/C, band_contribs={np.round(RHb, 3)}")
    assert rh_strain[-2.5][1] < 0.0 and rh_strain[-1.0][1] > 0.0 and rh_strain[2.0][1] > rh_strain[-1.0][1]
    assert abs(rh_strain[2.0][2][0]) / abs(rh_strain[2.0][2][1]) < 0.06  # direct gamma Hall < 6% of alpha

    print("  Route 2 (O-vacancies on Wang SCAN SLAO) vs Route 3 (Interstitial O / Sr hole doping):")
    _, rh_s0, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0, Nk=160)
    eg_v3, rh_v3, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.30, d_eps0=JIANG_DCF_DVAC * 0.30, Nk=160)
    eg_v5, rh_v5, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 + 2.0 * JIANG_DNOCT_DVAC * 0.50, d_eps0=JIANG_DCF_DVAC * 0.50, Nk=160)
    eg_i1, rh_i1, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 - 0.20, d_eps0=JIANG_DCF_DINT * 0.10, Nk=160)
    eg_p2, rh_p2, _ = compute_hall_RH(WANG_SCAN_TB["SLAO"], n_BL=3.0 - 0.40, d_eps0=0.0, Nk=160)
    eg_lao, rh_lao, _ = compute_hall_RH(WANG_SCAN_TB["LAO"], n_BL=3.0, Nk=160)
    print(f"    SLAO stoich  (delta= 0.00): R_H = {rh_s0:+7.3f} x10^-3 cm3/C")
    print(f"    LAO stoich   (strain rel.): Eg={eg_lao:+6.1f} meV, R_H = {rh_lao:+7.3f} (delta R_H = {rh_lao-rh_s0:+.3f}, POSITIVE shift)")
    print(f"    SLAO O-vac   (delta=-0.30): Eg={eg_v3:+6.1f} meV, R_H = {rh_v3:+7.3f} (delta R_H = {rh_v3-rh_s0:+.3f}, POSITIVE shift)")
    print(f"    SLAO O-vac   (delta=-0.50): Eg={eg_v5:+6.1f} meV, R_H = {rh_v5:+7.3f} (delta R_H = {rh_v5-rh_s0:+.3f}, POSITIVE shift)")
    print(f"    SLAO O-int   (delta=+0.10): Eg={eg_i1:+6.1f} meV, R_H = {rh_i1:+7.3f} (delta R_H = {rh_i1-rh_s0:+.3f}, NEGATIVE shift!)")
    print(f"    SLAO Sr-hole (p=+0.20 h+) : Eg={eg_p2:+6.1f} meV, R_H = {rh_p2:+7.3f} (delta R_H = {rh_p2-rh_s0:+.3f}, MORE NEGATIVE!)")
    assert (rh_lao - rh_s0) > 0 and (rh_v5 - rh_s0) > 0 and (rh_i1 - rh_s0) < 0 and (rh_p2 - rh_s0) < 0

    # -------------------------------------------------------------------------
    # CHECK 7: Direct 8x8 Diagonalization of Li et al. (2512.17625 Table II)
    #          + Thickness Dilution + Photoemission Escape-Depth Attenuation
    # -------------------------------------------------------------------------
    print("\n[7] 8x8 DIAGONALIZATION OF LI ET AL. (2512.17625 TABLE II) & DEPTH WEIGHTING")
    Nk8 = 80
    k8 = np.linspace(0.0, 2.0 * np.pi, Nk8, endpoint=False)
    kx8, ky8 = np.meshgrid(k8, k8, indexing="ij")
    cx8, cy8 = np.cos(kx8), np.cos(ky8)
    c2x8, c2y8 = np.cos(2.0 * kx8), np.cos(2.0 * ky8)
    H8 = np.zeros((Nk8, Nk8, 8, 8))
    for l, lp in enumerate(LI_1UC_LAYERS):
        ix, iz = 2 * l, 2 * l + 1
        H8[:, :, ix, ix] = lp["ex"] + 2.0 * lp["tx1"] * (cx8 + cy8) + 4.0 * lp["tx2"] * cx8 * cy8 + 2.0 * lp["tx3"] * (c2x8 + c2y8)
        H8[:, :, iz, iz] = lp["ez"] + 2.0 * lp["tz1"] * (cx8 + cy8) + 4.0 * lp["tz2"] * cx8 * cy8 + 2.0 * lp["tz3"] * (c2x8 + c2y8)
        vxz = 2.0 * lp["txz1"] * (cx8 - cy8) + 2.0 * lp["txz3"] * (c2x8 - c2y8)
        H8[:, :, ix, iz] = H8[:, :, iz, ix] = vxz
    H8[:, :, 1, 3] = H8[:, :, 3, 1] = LI_1UC_TZP_S1
    v12 = 2.0 * LI_1UC_TXZP_S1 * (cx8 - cy8)
    H8[:, :, 0, 3] = H8[:, :, 3, 0] = H8[:, :, 1, 2] = H8[:, :, 2, 1] = v12
    H8[:, :, 5, 7] = H8[:, :, 7, 5] = LI_1UC_TZP_S2
    v34 = 2.0 * LI_1UC_TXZP_S2 * (cx8 - cy8)
    H8[:, :, 4, 7] = H8[:, :, 7, 4] = H8[:, :, 5, 6] = H8[:, :, 6, 5] = v34
    H8[:, :, 3, 5] = H8[:, :, 5, 3] = LI_1UC_T_INTERBL

    ev8, vec8 = np.linalg.eigh(H8)
    n_1uc = float(2.0 * np.mean(np.sum(ev8 < 0.0, axis=-1)))
    Q_Sr = 6.0 - n_1uc  # holes per in-plane u.c.
    p_1uc = Q_Sr / 4.0
    m8 = Nk8 // 2
    E_b0_M = float(ev8[m8, m8, 0] * 1000.0)
    E_b1_M = float(ev8[m8, m8, 1] * 1000.0)
    w_b0 = vec8[m8, m8, :, 0] ** 2
    w_b1 = vec8[m8, m8, :, 1] ** 2
    w_b0_S1 = float(w_b0[1] + w_b0[3])
    w_b1_S2 = float(w_b1[5] + w_b1[7])
    print(f"  Li 2512.17625 Table II: n_tot(EF=0) = {n_1uc:.4f} e-/1UC => Q_Sr = {Q_Sr:.4f} h+/u.c. (p_avg = {p_1uc:.4f} h+/Ni)")
    print(f"  At M=(pi,pi): Stack-1 (iface L1-L2) gamma = {E_b0_M:+6.1f} meV (Stack-1 z-wt = {w_b0_S1*100:.1f}%)")
    print(f"                Stack-2 (surf  L3-L4) gamma = {E_b1_M:+6.1f} meV (Stack-2 z-wt = {w_b1_S2*100:.1f}%)")
    assert E_b0_M < 0.0 and E_b1_M > 100.0 and w_b0_S1 > 0.95 and w_b1_S2 > 0.95

    # Thickness dilution of fixed interfacial Sr reservoir Q_Sr across N_UC = 0.5..5:
    print("  Interfacial Sr-reservoir thickness dilution (p_avg = Q_Sr / (4 * N_UC)):")
    for N_UC in [0.5, 1.0, 2.0, 3.0, 4.0, 5.0]:
        p_avg = Q_Sr / (4.0 * N_UC)
        Eg_y, *_ = solve_kanamori_hf(p_slao, 3.77, 0.56, n_BL=3.0 - 2.0 * p_avg, Nk=100)
        Eg_u, *_ = solve_kanamori_hf(p_slao, 3.685, 0.61, n_BL=3.0 - 2.0 * p_avg, Nk=100)
        print(f"    N_UC={N_UC:3.1f}: p_avg={p_avg:.4f} h+/Ni | Yue Eg_QP={Zz_m2*Eg_y:+6.1f} meV | Ushio Eg_QP={Zz_m2*Eg_u:+6.1f} meV")

    # Exponential photoelectron attenuation across N_UC = 1..4 and lambda = 4.5, 5.5, 7.0, 8.5 A:
    print("  Photoemission depth weights (d_BL = 10.36 A):")
    d_BL = 10.36
    for lam in [4.5, 5.5, 7.0, 8.5]:
        for N_UC in [1, 2, 3]:
            w = np.exp(-np.arange(2 * N_UC) * d_BL / lam)
            w /= w.sum()
            w_bot1UC = float(w[-2] + w[-1])
            print(f"    lam={lam:3.1f} A, {N_UC} UC: top_BL={w[0]*100:5.2f}%, BL2={w[1]*100:5.2f}%, bottom_1UC(Sr)={w_bot1UC*100:7.4f}%")
            if N_UC == 3:
                assert w_bot1UC < 0.01  # strictly < 1% in 3 UC across entire VUV IMFP range!

    # -------------------------------------------------------------------------
    # CHECK 8: Free-Electron kz(hv) Phase & Bilayer Interference Registry Across All 7 ARPES Datasets
    # -------------------------------------------------------------------------
    print("\n[8] FREE-ELECTRON kz(hv) & BILAYER INTERFERENCE REGISTRY (a=3.756 A, c=20.72 A, V0=10 eV, phi=4.5 eV)")
    C_k = 0.26246829
    kM2 = 2.0 * (np.pi / 3.756) ** 2
    c_slao = 20.72
    d_NiNi = 4.00  # A (within physical SLAO range 3.90-4.08 A)
    print(f"  {'hv(eV)':>6} {'kz(A^-1)':>9} {'kz/(4pi/c)':>11} {'cos(kz*c/2)':>12} {'cos^2(kz*d/2)':>14} {'ARPES datasets':>30}")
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
    # Verify key phase assertions:
    # 70 eV & 200 eV near kz = 0 (cos > +0.85); 103 eV & 153 eV near kz = pi (cos < -0.85);
    # 150-153 eV bilayer interference peak (> 0.95); 200 eV & 103 eV suppressed (< 0.35)!
    assert kz_vals[70][2] > 0.85 and kz_vals[200][2] > 0.85
    assert kz_vals[103][2] < -0.85 and kz_vals[153][2] < -0.85
    assert kz_vals[150][3] > 0.95 and kz_vals[153][3] > 0.95
    assert kz_vals[103][3] < 0.35 and kz_vals[200][3] < 0.15

    # Inner-potential robustness check over V0 in [8, 14] eV (at d_NiNi = 4.00 A):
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

    # Interlayer Ni-Ni spacing sensitivity (d = 3.82 A Ran 2611.39754 vs 4.00 A SLAO vs 4.28 A Yue 2501.06875):
    for d_test, d_lab in [(3.82, "Ran 2611.39754"), (4.00, "SLAO baseline"), (4.28, "Yue 2501.06875")]:
        v63 = float(np.cos(kz_vals[63][0] * d_test / 2.0) ** 2)
        v70 = float(np.cos(kz_vals[70][0] * d_test / 2.0) ** 2)
        v150 = float(np.cos(kz_vals[150][0] * d_test / 2.0) ** 2)
        v200 = float(np.cos(kz_vals[200][0] * d_test / 2.0) ** 2)
        print(f"  d_NiNi = {d_test:.2f} A ({d_lab:14s}): cos^2 = {v63:.3f} (63 eV), {v70:.3f} (70 eV), {v150:.3f} (150 eV), {v200:.3f} (200 eV)")

    # Verify I4/mmm bct inter-bilayer form-factor cancellation at M = (pi/a, pi/a):
    s_bct_M = sum(np.exp(1j * (np.pi / 2.0 * sx + np.pi / 2.0 * sy)) for sx in (-1, 1) for sy in (-1, 1))
    assert abs(s_bct_M) < 1e-14
    print(f"  Verified I4/mmm bct nearest-interbilayer form factor at M: |sum e^(i k.R)| = {abs(s_bct_M):.1e} (identically zero).")

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
