#!/usr/bin/env python3
"""
verify.py — Complete self-contained verification script for PC-001173 (Revision Round 2):
Carbon dioxide threshold for ending Cryogenian Snowball glaciations.

Uses ONLY Python standard library, numpy, and scipy. Zero network calls,
zero external file reads. Embeds:
  1. Verbatim SMART line-by-line (LBL) TOA/tropopause fluxes and two-stream
     shortwave parameters extracted from Byrne & Goldblatt (2014, Clim. Past
     10, 1779-1801) open-access SI (doi:10.5194/cp-10-1779-2014-supplement).
  2. Vector-digitized SMART Wordsworth et al. (2010) CO2-CO2 CIA forcing
     from Byrne & Goldblatt (2014) Fig. 3 (max tick residual 0.047 W m^-2).
  3. Pixel-digitized equatorial annual-mean temperatures at 100 mbar CO2 for
     the four stable non-FOAM GCMs (LMDz, CAM, GENESIS, SP-CAM; ECHAM is
     unstable at 100 mbar and excluded; FOAM is cloud-poor outlier) from
     Hoffman et al. (2017, Sci. Adv. 3, e1600983) Fig. 8A (max tick residual
     0.086 K), alongside Hu et al. (2011, Clim. Past 7, 17-25) CAM3.

Physical baselines and forcing definitions:
  - Primary baseline: Snow-retained hard Snowball anchored on Hu et al. (2011)
    CAM3 (256.5 K) + 4-GCM Hoffman et al. (2017) cloud spread -> 254.5-258.7 K,
    retaining net snow accumulation in the near subtropics and extratropics
    (Hoffman et al. 2017 Fig. 9E-F). Uniform bare-ice alpha=0.60 cases
    (H1b-H1d, H2a-H2c-bare) are labeled strictly as hypothetical globally
    snow-free sensitivity cases.
  - Sea-glacier tropical dust-belt forcing: Derived directly from Tasistro-Hart
    et al. (2025) (20 deg equatorial belt |phi|<=10 deg of dusty ice alpha=0.3
    lowering global planetary albedo 0.64 -> 0.59, Delta alpha_p = -0.05 ->
    16.12 W m^-2 at Marinoan insolation, measured from snow-covered alpha_p=0.64)
    and scaled to Hoffman et al. (2017) Fig. 18A's Cryogenian oceanic sublimation
    area (0.12 of global area within the equatorial belt -> 11.14 W m^-2; exact
    geometric sensitivity across 6e7 km^2=0.1176, +/-15 deg belt, and equatorial
    cap |phi|<=6.89 deg spans 10.86-11.17 W m^-2).

Reproduces every number, table, theorem inequality, sensitivity sweep, and
assertion in SOLUTION.md and CHANGES.md.
"""
import math
import time
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp

T_START = time.time()

# =============================================================================
# 1. PHYSICAL CONSTANTS & EXACT ATMOSPHERIC STOICHIOMETRY
# =============================================================================
R_EARTH = 6.371e6                                     # m
G_ACC = 9.80665                                       # m s^-2
AREA_EARTH = 4.0 * math.pi * R_EARTH**2               # 5.10064e14 m^2
MU_CO2 = 44.01e-3                                     # kg mol^-1
MU_AIR_MOD = 28.97e-3                                 # kg mol^-1 (modern dry air)
MU_BG_CRYO = 28.11e-3                                 # kg mol^-1 (Cryogenian ~97.5% N2 + 2.5% O2 at ~10% PAL O2)
N_CO2_BAR = AREA_EARTH * 1.0e5 / (G_ACC * MU_CO2)     # 1.1818e20 mol C bar^-1 (hydrostatic)
N_AIR_BAR = AREA_EARTH * 1.0e5 / (G_ACC * MU_AIR_MOD) # 1.7954e20 mol bar^-1 (trace-limit n_0)

S0_MOD = 1361.0  # W m^-2
def solar_gough(age_Ma):
    """Gough (1981) standard solar luminosity evolution."""
    return S0_MOD / (1.0 + 0.4 * (age_Ma / 4600.0))

S_STURT = solar_gough(661.0)  # 1287.024 W m^-2 (0.9456 S0)
S_MARIN = solar_gough(635.0)  # 1289.782 W m^-2 (0.9477 S0)
S_GCM_REF = 1285.0            # 0.94 * 1367 W m^-2 (Hoffman 2017 Fig. 8 & Hu 2011)

def x_from_dP(dP, P_bg=0.80, mu_bg=MU_BG_CRYO):
    """Exact volume mixing ratio x_CO2 from hydrostatic column-mass CO2 pressure dP [bar]."""
    r = MU_CO2 / mu_bg
    y = dP / P_bg
    return y / (r + y)

def pDalton_from_dP(dP, P_bg=0.80, mu_bg=MU_BG_CRYO):
    """Exact Dalton surface partial pressure p_CO2 = x_CO2 * (P_bg + dP) [bar]."""
    return x_from_dP(dP, P_bg, mu_bg) * (P_bg + dP)

def dP_from_pDalton(p_dal, P_bg=0.80, mu_bg=MU_BG_CRYO):
    """Exact closed-form inverse: hydrostatic column-mass dP [bar] from Dalton p_CO2 [bar]."""
    r = MU_CO2 / mu_bg
    q = p_dal / P_bg
    y = 0.5 * (-(1.0 - q) + np.sqrt((1.0 - q)**2 + 4.0 * r * q))
    return y * P_bg

def dP_from_x(x, P_bg=1.0, mu_bg=MU_AIR_MOD):
    """Exact hydrostatic column-mass dP [bar] from volume mixing ratio x at fixed background P_bg."""
    return (x / (1.0 - x)) * (MU_CO2 / mu_bg) * P_bg

# =============================================================================
# 2. EMBEDDED BYRNE & GOLDBLATT (2014) SMART LBL TABLES + FIG. 3 CIA TABLE
#    Flux tables extracted verbatim from doi:10.5194/cp-10-1779-2014-supplement
#    (SI/CO2/*.hrt; verified max diff 5e-6). ISCCP D2 random-overlap clouds:
#    f_high=0.21, f_mid=0.19, f_low=0.26. Ref: N2=1.0 bar, a=10^-3.6 (idx 6).
# =============================================================================
CONCS_NEG_LOG10 = np.array([
    5.0, 4.6, 4.4, 4.2, 4.0, 3.8, 3.6, 3.4, 3.2, 3.0, 2.8, 2.6, 2.4, 2.2, 2.0,
    1.8, 1.6, 1.4, 1.2, 1.0, 0.8, 0.6, 0.4, 0.2, 0.0
])
A_GRID = 10.0**(-CONCS_NEG_LOG10)
DP_GRID = A_GRID * (MU_CO2 / MU_AIR_MOD)  # exact hydrostatic bar CO2 (0.000015 to 1.5192 bar)
LOG_DP_GRID = np.log(DP_GRID)
I_REF = 6  # conc_3.6

SMART_LW_TOA_ALL = {
    0.5: np.array([-24.34929, -20.64228, -18.61104, -16.50565, -14.32545, -12.14055, -10.01127, -7.77845, -5.42859, -3.00069, -0.46251, 2.21771, 5.01581, 7.95662, 9.95593, 13.54123, 17.55339, 22.39202, 28.16079, 35.62669, 45.22197, 55.93477, 69.38974, 83.70941, 97.42616]),
    1.0: np.array([-14.70614, -10.55959, -8.51718, -6.44796, -4.35553, -2.21094, 0.00000, 2.33764, 4.74246, 7.23756, 9.82150, 12.53894, 15.37981, 18.40113, 21.71322, 25.47934, 29.76895, 34.86398, 40.90251, 48.19511, 57.02097, 67.37064, 78.91555, 90.81532, 103.20589]),
    2.0: np.array([-3.25402, 0.67087, 2.68235, 4.72604, 6.82340, 8.99888, 11.25123, 13.49559, 15.78612, 18.09585, 20.53415, 23.15229, 26.05793, 29.26810, 32.95930, 37.22046, 42.10989, 47.76218, 54.19895, 61.54256, 69.93423, 79.27136, 88.98287, 99.05276, 108.55429]),
}
SMART_LW_TOA_CLR = {
    0.5: np.array([-29.61000, -25.23000, -22.88000, -20.47000, -18.01000, -15.51000, -12.96000, -10.33000, -7.60000, -4.75000, -1.78000, 1.36000, 4.66000, 8.13000, 11.92000, 16.17000, 20.92000, 26.62000, 33.52000, 42.17000, 53.16000, 66.59000, 81.83000, 97.80000, 113.48000]),
    1.0: np.array([-16.72000, -12.06000, -9.73000, -7.39000, -5.01000, -2.55000, 0.00000, 2.68000, 5.45000, 8.35000, 11.35000, 14.51000, 17.87000, 21.48000, 25.51000, 30.06000, 35.26000, 41.40000, 48.60000, 57.17000, 67.39000, 79.20000, 92.28000, 105.65000, 118.93000]),
    2.0: np.array([-4.91000, -0.44000, 1.84000, 4.17000, 6.56000, 9.03000, 11.57000, 14.15000, 16.80000, 19.54000, 22.42000, 25.61000, 29.14000, 33.07000, 37.63000, 42.82000, 48.77000, 55.56000, 63.22000, 71.84000, 81.55000, 92.25000, 103.21000, 114.49000, 125.27000]),
}
SMART_LW_TRP_ALL = {
    0.5: np.array([-33.97080, -29.51516, -26.96284, -24.23365, -21.35062, -18.39012, -15.46283, -12.43159, -9.29973, -6.08749, -3.81764, 0.72855, 4.44618, 8.32654, 11.35908, 16.04342, 21.22666, 27.28730, 34.11322, 42.74485, 53.55024, 65.70595, 81.57473, 99.60793, 118.33554]),
    1.0: np.array([-20.04801, -14.56993, -11.72247, -8.82247, -5.91280, -2.97500, 0.00000, 3.09287, 6.26773, 9.57083, 12.99276, 16.59107, 20.33327, 24.25339, 28.43432, 33.03573, 38.06813, 43.87627, 50.61385, 58.64219, 68.40994, 80.16154, 93.94051, 109.58992, 126.79885]),
    2.0: np.array([-4.68572, 0.83409, 3.66929, 6.53419, 9.44195, 12.41359, 15.47889, 18.55389, 21.70842, 24.89417, 28.22472, 31.71393, 35.44623, 39.39640, 43.72595, 48.54815, 53.97373, 60.16758, 67.17078, 75.35700, 85.09127, 96.47632, 109.04712, 122.93095, 136.66418]),
}
SMART_LW_TRP_CLR = {
    0.5: np.array([-39.26640, -34.14390, -31.26720, -28.22360, -25.05750, -21.77600, -18.42600, -14.99400, -11.47900, -7.83400, -5.08600, -0.12400, 4.09200, 8.49900, 13.34800, 18.69300, 24.59100, 31.48600, 39.47500, 49.20000, 61.35400, 76.28500, 93.89600, 113.57900, 134.30600]),
    1.0: np.array([-22.12400, -16.10900, -12.95900, -9.78000, -6.57700, -3.31800, 0.00000, 3.43900, 6.99000, 10.70200, 14.54900, 18.60100, 22.86100, 27.37500, 32.26000, 37.64300, 43.56100, 50.37100, 58.23800, 67.50200, 78.63000, 91.83400, 107.14500, 124.29200, 142.42800]),
    2.0: np.array([-6.41900, -0.33800, 2.77000, 5.93300, 9.14300, 12.40900, 15.77500, 19.19100, 22.70700, 26.32000, 30.08800, 34.14300, 38.48400, 43.12800, 48.31000, 54.04500, 60.49800, 67.80700, 76.00700, 85.45100, 96.49000, 109.24000, 123.08800, 138.15700, 153.22200]),
}
SMART_SW_ALL_DARK = {
    0.5: np.array([6.81581, 6.71138, 6.65209, 6.57653, 6.49270, 6.39429, 6.28706, 6.17169, 6.03765, 5.90646, 6.20144, 5.55944, 5.35683, 5.11788, 4.30979, 4.26100, 4.00843, 3.49439, 2.35727, 1.72796, 0.37444, -1.75292, -3.94740, -7.37798, -11.70272]),
    1.0: np.array([0.74336, 0.59071, 0.49637, 0.39840, 0.27730, 0.14637, 0.00000, -0.16926, -0.29095, -0.38688, -0.65559, -0.93569, -1.14400, -1.45316, -1.49221, -1.92023, -2.23253, -2.73619, -3.47026, -4.37645, -5.60763, -7.25600, -9.48931, -12.54234, -17.50688]),
    2.0: np.array([-5.98725, -6.17830, -6.29245, -6.41742, -6.54685, -6.69361, -6.82363, -6.99521, -7.19126, -7.42513, -7.68965, -8.05162, -8.38799, -8.79446, -9.27354, -9.78738, -10.39499, -11.09840, -11.96218, -12.95907, -14.26388, -15.87596, -18.04368, -20.55032, -24.04058]),
}
SMART_TRP_SW_CHECK_1BAR = {
    6:  (0.08000, 0.76420, 0.97558),
    19: (0.08700, 0.74700, 0.95047),
    21: (0.09531, 0.73400, 0.93950),
    23: (0.11399, 0.70787, 0.92343),
}
SMART_RA_CLR = {
    0.5: np.array([0.06104, 0.06106, 0.06107, 0.06108, 0.06110, 0.06112, 0.06115, 0.06118, 0.06122, 0.06135, 0.06149, 0.06160, 0.06187, 0.06211, 0.06256, 0.06315, 0.06400, 0.06524, 0.06714, 0.07003, 0.07442, 0.08098, 0.09081, 0.10447, 0.12369]),
    1.0: np.array([0.09553, 0.09555, 0.09556, 0.09555, 0.09556, 0.09559, 0.09562, 0.09566, 0.09570, 0.09572, 0.09578, 0.09649, 0.09649, 0.09649, 0.09711, 0.09768, 0.09808, 0.09893, 0.10069, 0.10260, 0.10606, 0.11126, 0.11929, 0.13041, 0.14659]),
    2.0: np.array([0.14624, 0.14626, 0.14626, 0.14628, 0.14629, 0.14631, 0.14634, 0.14636, 0.14636, 0.14641, 0.14643, 0.14691, 0.14685, 0.14689, 0.14735, 0.14767, 0.14800, 0.14858, 0.14983, 0.15115, 0.15363, 0.15731, 0.16312, 0.17117, 0.18356]),
}
SMART_TA_CLR = {
    0.5: np.array([0.78948, 0.78911, 0.78890, 0.78860, 0.78824, 0.78780, 0.78726, 0.78659, 0.78582, 0.78452, 0.78319, 0.78183, 0.77968, 0.77775, 0.77509, 0.77201, 0.76839, 0.76405, 0.75842, 0.75097, 0.74091, 0.72734, 0.70844, 0.68504, 0.65408]),
    1.0: np.array([0.74664, 0.74624, 0.74595, 0.74565, 0.74525, 0.74474, 0.74409, 0.74333, 0.74242, 0.74142, 0.74022, 0.73629, 0.73494, 0.73360, 0.72986, 0.72648, 0.72391, 0.72019, 0.71379, 0.70861, 0.69965, 0.68821, 0.67208, 0.65231, 0.62599]),
    2.0: np.array([0.68588, 0.68545, 0.68517, 0.68477, 0.68430, 0.68371, 0.68305, 0.68222, 0.68124, 0.68001, 0.67858, 0.67592, 0.67447, 0.67238, 0.66900, 0.66563, 0.66296, 0.65929, 0.65362, 0.64872, 0.64111, 0.63188, 0.61869, 0.60344, 0.58240]),
}
SMART_CIA_289 = {
    0.5: np.array([0.0]*15 + [0.00, 0.08, 0.08, 0.25, 0.59, 1.34, 2.58, 4.24, 5.98, 7.80]),
    1.0: np.array([0.0]*15 + [0.00, 0.08, 0.17, 0.34, 0.75, 1.50, 2.83, 4.57, 6.22, 7.80]),
    2.0: np.array([0.0]*15 + [0.08, 0.08, 0.17, 0.34, 0.75, 1.50, 2.74, 4.23, 5.81, 7.30]),
}

def interp_n2(dP, P_bg, tbl):
    """Interpolate SMART table linearly in ln(dP) and exact quadratic in ln(P_bg) over {0.5, 1.0, 2.0} bar."""
    ldp = np.log(dP)
    f05 = np.interp(ldp, LOG_DP_GRID, tbl[0.5])
    f10 = np.interp(ldp, LOG_DP_GRID, tbl[1.0])
    f20 = np.interp(ldp, LOG_DP_GRID, tbl[2.0])
    u = np.log(P_bg) / math.log(2.0)
    return f10 + 0.5 * (f20 - f05) * u + 0.5 * (f20 - 2.0 * f10 + f05) * (u * u)

def alpha_p_two_stream(ra, ta, a_s):
    """Exact Lambertian two-stream planetary albedo for atmospheric reflectance ra and transmittance ta."""
    return ra + (ta * ta * a_s) / (1.0 - ra * a_s)

def F_snowball(dP, P_bg=1.0, f_cold=0.815, w_clr=0.30, include_sw=True, a_s=0.60,
               S=S_GCM_REF, sw_atten=0.75, k_cia=1.0):
    """
    Vertically consistent TOA effective Snowball CO2 radiative forcing [W m^-2]
    relative to preindustrial (1 bar N2, 251 ppmv). Works for scalars or numpy arrays.
    """
    flw = (1.0 - w_clr) * interp_n2(dP, P_bg, SMART_LW_TOA_ALL) + w_clr * interp_n2(dP, P_bg, SMART_LW_TOA_CLR)
    F = f_cold * flw
    if np.any(k_cia != 1.0):
        F = F + (k_cia - 1.0) * f_cold * interp_n2(dP, P_bg, SMART_CIA_289)
    if include_sw:
        ra = interp_n2(dP, P_bg, SMART_RA_CLR)
        ta = interp_n2(dP, P_bg, SMART_TA_CLR)
        ra0, ta0 = SMART_RA_CLR[1.0][I_REF], SMART_TA_CLR[1.0][I_REF]
        d_ap = alpha_p_two_stream(ra, ta, a_s) - alpha_p_two_stream(ra0, ta0, a_s)
        F = F + sw_atten * (-(S / 4.0) * d_ap)
    return F

def inv_F_snowball(F_tgt, P_bg=1.0, **kw):
    lo, hi = float(DP_GRID[0]), float(DP_GRID[-1])
    if F_snowball(lo, P_bg, **kw) >= F_tgt:
        return lo
    if F_snowball(hi, P_bg, **kw) <= F_tgt:
        return float("nan")
    return float(brentq(lambda p: F_snowball(p, P_bg, **kw) - F_tgt, lo, hi, xtol=1e-9))

def inv_F_snowball_vec(F_tgt, P_bg, f_cold, w_clr, S, sw_atten, k_cia, a_s=0.60, n_iter=46):
    """Exact vectorized bisection inverse of F_snowball in ln(dP) (agrees with brentq to <1e-11 bar)."""
    n = len(F_tgt)
    l_lo = np.full(n, float(LOG_DP_GRID[0]))
    l_hi = np.full(n, float(LOG_DP_GRID[-1]))
    f_lo = F_snowball(np.exp(l_lo), P_bg, f_cold=f_cold, w_clr=w_clr, include_sw=True, a_s=a_s, S=S, sw_atten=sw_atten, k_cia=k_cia)
    f_hi = F_snowball(np.exp(l_hi), P_bg, f_cold=f_cold, w_clr=w_clr, include_sw=True, a_s=a_s, S=S, sw_atten=sw_atten, k_cia=k_cia)
    at_lo = f_lo >= F_tgt
    out_hi = f_hi <= F_tgt
    for _ in range(n_iter):
        l_mid = 0.5 * (l_lo + l_hi)
        f_mid = F_snowball(np.exp(l_mid), P_bg, f_cold=f_cold, w_clr=w_clr, include_sw=True, a_s=a_s, S=S, sw_atten=sw_atten, k_cia=k_cia)
        go_hi = f_mid < F_tgt
        l_lo = np.where(go_hi, l_mid, l_lo)
        l_hi = np.where(go_hi, l_hi, l_mid)
    res = np.exp(0.5 * (l_lo + l_hi))
    res = np.where(at_lo, float(DP_GRID[0]), res)
    res = np.where(out_hi, np.nan, res)
    return res

def F_100mbar_gcm_baseline(f_cold=0.815, w_clr=0.30, include_sw=True, a_s=0.60,
                           S=S_GCM_REF, sw_atten=0.75, cia_014_override=None):
    """
    Forcing represented in a fixed-Ps=1.0 bar GCM at x_CO2=0.10 (dP_fix = 0.14442 bar),
    evaluated at P_bg = 1.0 - dP_fix minus SMART's default CIA at (dP_fix, 1 - dP_fix)
    (0.68 W m^-2 at 289 K from BG14 Fig. 3, since fixed-Ps GCMs omit CIA).
    """
    dP_fix = 0.1 * (MU_CO2 / (MU_AIR_MOD * 0.9 + MU_CO2 * 0.1))  # 0.14442 bar
    P_bg_fix = 1.0 - dP_fix
    cia_289 = float(interp_n2(dP_fix, P_bg_fix, SMART_CIA_289)) if cia_014_override is None else cia_014_override
    kw = dict(f_cold=f_cold, w_clr=w_clr, include_sw=include_sw, a_s=a_s, S=S, sw_atten=sw_atten, k_cia=1.0)
    return F_snowball(dP_fix, P_bg_fix, **kw) - f_cold * cia_289

# =============================================================================
# 2B. EXACT SPHERICAL INSOLATION-WEIGHTED SEA-GLACIER DUST-BELT DERIVATION
# =============================================================================
def compute_belt_insolation_fractions(obliquity_deg=23.5):
    """
    Exact annual-mean TOA insolation distribution Q_bar(phi)/(S/4) for circular
    orbit at obliquity eps, and global insolation fraction f_sol(|phi| <= phi0).
    """
    eps = math.radians(obliquity_deg)
    phis = np.linspace(0.0, 0.5 * math.pi, 901)
    lam = np.linspace(0.0, 2.0 * math.pi, 360, endpoint=False)
    decl = np.arcsin(math.sin(eps) * np.sin(lam))
    Q_bar = np.empty_like(phis)
    for i, phi in enumerate(phis):
        x = np.clip(-math.tan(phi) * np.tan(decl), -1.0, 1.0)
        H0 = np.arccos(x)
        daily = (H0 * math.sin(phi) * np.sin(decl) + math.cos(phi) * np.cos(decl) * np.sin(H0)) / math.pi
        Q_bar[i] = 4.0 * float(np.mean(daily))
    w = np.cos(phis)
    tot = float(np.trapezoid(Q_bar * w, phis))
    def f_sol(phi0_deg):
        phi0 = math.radians(phi0_deg)
        m = phis < phi0
        p_sub = np.append(phis[m], phi0)
        q_sub = np.append(Q_bar[m], float(np.interp(phi0, phis, Q_bar)))
        return float(np.trapezoid(q_sub * np.cos(p_sub), p_sub)) / tot
    return phis, Q_bar, f_sol

# =============================================================================
# 3. COUPLED 2-BOX OCEAN-ATMOSPHERE-SEAFLOOR CARBONATE CHEMISTRY ODE
#    Thomas & Catling (2024, Nat. Comm., PMC11327254 Eq. 1) +
#    Krissansen-Totton & Catling (2017, Nat. Comm., PMC5458154)
# =============================================================================
def carb_constants(T, S):
    """Weiss (1974) K0 [mol kg^-1 bar^-1], Roy et al. (1993) K1/K2, Mucci (1983) Ksp, Millero (1995) Kw."""
    K0 = math.exp(-60.2409 + 93.4517 * (100.0 / T) + 23.3585 * math.log(T / 100.0)
                  + S * (0.023517 - 0.023656 * (T / 100.0) + 0.0047036 * (T / 100.0)**2)) / 1.01325
    K1 = math.exp(2.83655 - 2307.1266 / T - 1.5529413 * math.log(T)
                  + (-0.20760841 - 4.0484 / T) * math.sqrt(S) + 0.08468345 * S - 0.00654208 * S**1.5
                  + math.log(1.0 - 0.001005 * S))
    K2 = math.exp(-9.226508 - 3351.6106 / T - 0.2005743 * math.log(T)
                  + (-0.10690177 - 23.9722 / T) * math.sqrt(S) + 0.1130822 * S - 0.00846934 * S**1.5
                  + math.log(1.0 - 0.001005 * S))
    Ksp = 10.0**(-171.9065 - 0.077993 * T + 2839.319 / T + 71.595 * math.log10(T)
                 + (-0.77712 + 0.0028426 * T + 178.34 / T) * math.sqrt(S) - 0.07711 * S + 0.0041249 * S**1.5)
    Kw = math.exp(148.96502 - 13847.26 / T - 23.6521 * math.log(T)
                  + (-5.977 + 118.67 / T + 1.0495 * math.log(T)) * math.sqrt(S) - 0.01615 * S)
    return K0, K1, K2, Ksp, Kw

def solve_ocean_atm(C_tot, ALK, M_o, K0, K1, K2, Kw, P_bg=0.80, mode="exact"):
    def res(pH):
        h = 10.0**(-pH)
        ALK_c = ALK - Kw / h + h
        if ALK_c <= 0.0:
            return -1e9
        p_dal = ALK_c / (K0 * (K1 / h + 2.0 * K1 * K2 / (h * h)))
        dic = K0 * p_dal * (1.0 + K1 / h + K1 * K2 / (h * h))
        if mode == "exact":
            n_atm = N_CO2_BAR * float(dP_from_pDalton(p_dal, P_bg))
        else:
            n_atm = 1.80e20 * p_dal
        return (dic + n_atm / M_o) - C_tot
    pH = brentq(res, 3.5, 10.5, xtol=1e-9)
    h = 10.0**(-pH)
    ALK_c = ALK - Kw / h + h
    p_dal = ALK_c / (K0 * (K1 / h + 2.0 * K1 * K2 / (h * h)))
    dic = K0 * p_dal * (1.0 + K1 / h + K1 * K2 / (h * h))
    co3 = K0 * p_dal * K1 * K2 / (h * h)
    dP = float(dP_from_pDalton(p_dal, P_bg)) if mode == "exact" else p_dal
    return pH, p_dal, dP, dic, co3

def solve_pore(DIC_p, ALK_p, K1p, K2p, Kwp):
    def res(pH):
        h = 10.0**(-pH)
        f1 = (K1p / h + 2.0 * K1p * K2p / (h * h)) / (1.0 + K1p / h + K1p * K2p / (h * h))
        return DIC_p * f1 + Kwp / h - h - ALK_p
    pH = brentq(res, 3.0, 11.0, xtol=1e-9)
    h = 10.0**(-pH)
    co3 = DIC_p * (K1p * K2p / (h * h)) / (1.0 + K1p / h + K1p * K2p / (h * h))
    return pH, co3

_, _K1pm, _K2pm, _Ksppm, _Kwpm = carb_constants(283.0, 35.0)
_pHpm, _co3pm = solve_pore(2.15e-3, 2.32e-3, _K1pm, _K2pm, _Kwpm)
H_P_MOD = 10.0**(-_pHpm)
OM_P_MOD = (0.0103 * _co3pm) / _Ksppm

def run_snowball_ode(dt_Myr, V_C=8.5e12, W_sea_base=0.45e12, W_mult=1.0, gamma=0.27,
                     E_bas=75.0e3, f_ice=0.20, J=1.0e16, n_precip=1.7, P_bg=0.80,
                     mode="exact", A_shelf_frac=0.4, rtol=1e-5, atol=1e-8,
                     dyn_Ca=False, return_diag=False):
    M_o = 1.35e21 * (1.0 - f_ice)
    M_p = 1.35e19
    S = 35.0 / (1.0 - f_ice)
    T_o, T_p = 269.5, 278.5
    Ca_0 = 0.0103 / (1.0 - f_ice)
    ALK_0 = 2.32e-3 / (1.0 - f_ice)
    K0, K1, K2, Ksp, Kw = carb_constants(T_o, S)
    _, K1p, K2p, Ksp_p, Kwp = carb_constants(T_p, S)
    k_pore = W_sea_base / max(OM_P_MOD - 1.0, 0.2)**n_precip
    k_shelf = (14.0e12 * A_shelf_frac) / (3.5**n_precip)

    p0 = 3.0e-4
    pH0 = brentq(lambda ph: K0 * p0 * (K1 / 10**(-ph) + 2 * K1 * K2 / 10**(-2 * ph)) + Kw / 10**(-ph) - 10**(-ph) - ALK_0, 5.0, 10.0)
    h0 = 10.0**(-pH0)
    DIC_0 = K0 * p0 * (1.0 + K1 / h0 + K1 * K2 / (h0 * h0))
    dP_0 = float(dP_from_pDalton(p0, P_bg)) if mode == "exact" else p0
    C_o_0 = DIC_0 + (N_CO2_BAR * dP_0 if mode == "exact" else 1.80e20 * p0) / M_o
    arrh = math.exp(-(E_bas / 8.31446) * (1.0 / T_p - 1.0 / 283.0))

    if return_diag:
        def rhs(t, y):
            C_o, A_o, C_p, A_p, _, _, _ = y
            _, _, _, DIC_o, co3_o = solve_ocean_atm(C_o, A_o, M_o, K0, K1, K2, Kw, P_bg, mode)
            pH_p, co3_p = solve_pore(C_p, A_p, K1p, K2p, Kwp)
            Ca_o_c = Ca_0 + 0.5 * (A_o - ALK_0) if dyn_Ca else Ca_0
            Ca_p_c = Ca_0 + 0.5 * (A_p - ALK_0) if dyn_Ca else Ca_0
            Om_o = (Ca_o_c * co3_o) / Ksp
            Om_p = (Ca_p_c * co3_p) / Ksp_p
            P_shelf = k_shelf * (Om_o - 1.0)**n_precip if Om_o > 1.0 else 0.0
            P_pore = k_pore * (Om_p - 1.0)**n_precip if Om_p > 1.0 else 0.0
            W_sea = W_sea_base * W_mult * (10.0**(-pH_p) / H_P_MOD)**gamma * arrh
            return [
                (-J * (DIC_o - C_p) + V_C - P_shelf) / M_o,
                (-J * (A_o - A_p) - 2.0 * P_shelf) / M_o,
                (-J * (C_p - DIC_o) - P_pore) / M_p,
                (-J * (A_p - A_o) + 2.0 * W_sea - 2.0 * P_pore) / M_p,
                W_sea, P_shelf, P_pore,
            ]
        sol = solve_ivp(rhs, [0.0, dt_Myr * 1.0e6], [C_o_0, ALK_0, DIC_0, ALK_0, 0.0, 0.0, 0.0],
                        method="Radau", rtol=rtol, atol=atol)
        C_f, A_f, Cp_f, Ap_f, int_W, int_Ps, int_Pp = sol.y[:, -1]
        pH_o, p_dal, dP, DIC_o, _ = solve_ocean_atm(C_f, A_f, M_o, K0, K1, K2, Kw, P_bg, mode)
        tot_C_0, tot_C_f = M_o * C_o_0 + M_p * DIC_0, M_o * C_f + M_p * Cp_f
        tot_A_0, tot_A_f = M_o * ALK_0 + M_p * ALK_0, M_o * A_f + M_p * Ap_f
        c_rel = abs((tot_C_f - tot_C_0) - (V_C * dt_Myr * 1.0e6 - int_Ps - int_Pp)) / tot_C_f
        a_rel = abs((tot_A_f - tot_A_0) - (2.0 * int_W - 2.0 * int_Ps - 2.0 * int_Pp)) / tot_A_f
        return dP, p_dal, pH_o, A_f * 1e3, DIC_o * 1e3, c_rel, a_rel

    def rhs(t, y):
        C_o, A_o, C_p, A_p = y
        _, _, _, DIC_o, co3_o = solve_ocean_atm(C_o, A_o, M_o, K0, K1, K2, Kw, P_bg, mode)
        pH_p, co3_p = solve_pore(C_p, A_p, K1p, K2p, Kwp)
        Ca_o_c = Ca_0 + 0.5 * (A_o - ALK_0) if dyn_Ca else Ca_0
        Ca_p_c = Ca_0 + 0.5 * (A_p - ALK_0) if dyn_Ca else Ca_0
        Om_o = (Ca_o_c * co3_o) / Ksp
        Om_p = (Ca_p_c * co3_p) / Ksp_p
        P_shelf = k_shelf * (Om_o - 1.0)**n_precip if Om_o > 1.0 else 0.0
        P_pore = k_pore * (Om_p - 1.0)**n_precip if Om_p > 1.0 else 0.0
        W_sea = W_sea_base * W_mult * (10.0**(-pH_p) / H_P_MOD)**gamma * arrh
        return [
            (-J * (DIC_o - C_p) + V_C - P_shelf) / M_o,
            (-J * (A_o - A_p) - 2.0 * P_shelf) / M_o,
            (-J * (C_p - DIC_o) - P_pore) / M_p,
            (-J * (A_p - A_o) + 2.0 * W_sea - 2.0 * P_pore) / M_p,
        ]

    sol = solve_ivp(rhs, [0.0, dt_Myr * 1.0e6], [C_o_0, ALK_0, DIC_0, ALK_0],
                    method="Radau", rtol=rtol, atol=atol)
    C_f, A_f, Cp_f, Ap_f = sol.y[:, -1]
    pH_o, p_dal, dP, DIC_o, _ = solve_ocean_atm(C_f, A_f, M_o, K0, K1, K2, Kw, P_bg, mode)
    return dP, p_dal, pH_o, A_f * 1e3, DIC_o * 1e3

# =============================================================================
# 4. DELTA-17O PHOTOCHEMICAL PROXY (CAO & BAO 2013; GRAHAM ET AL. 2019 EQ. 11)
# =============================================================================
PHI_INF = 0.519 * 146.0 - 7.1738  # 68.6002 per mil
PO2_MOD = 0.2095                  # bar
TAU_MOD = 1244.0                  # yr (Cao & Bao 2013 / Graham et al. 2019)

def d17O_O2(pCO2_bar, pO2_bar, gT, tau_yr):
    """Exact steady-state Delta-17O of tropospheric O2 [per mil], Graham et al. (2019) Eq. (11)."""
    rho = pO2_bar / pCO2_bar
    Phi = 0.519 * (64.0 + 146.0 * (rho / 1.23)) / (1.0 + rho / 1.23) - 7.1738
    return -Phi * gT * tau_yr / (1.0 + rho + gT * tau_yr)

def d17O_closed_form_lower_bound(d17_so4_mag, f_prod, f_O2, gT_max=0.0030):
    """Exact pO2-independent analytical lower bound on molar CO2 abundance a_CO2 = n_CO2/N_air [bar-eq]."""
    K_d17 = PHI_INF * gT_max * TAU_MOD / PO2_MOD  # 1222.0 per mil / bar at gT=0.0030
    return (f_prod * d17_so4_mag) / (K_d17 * f_O2)

def d17O_exact_pco2_bounds(d17_O2_mag, pO2_bar, f_prod, gT=0.0026):
    """Exact numerical root bounds [p_lo, p_hi] on Dalton p_CO2 [bar] from Eq. (11)."""
    tau = TAU_MOD * (pO2_bar / PO2_MOD) / f_prod
    grid = np.logspace(-5, 0.7, 4000)
    mags = -d17O_O2(grid, pO2_bar, gT, tau)
    pk = float(mags.max())
    if pk < d17_O2_mag:
        return None, None, pk
    ipk = int(np.argmax(mags))
    p_lo = float(brentq(lambda p: -d17O_O2(p, pO2_bar, gT, tau) - d17_O2_mag, grid[0], grid[ipk]))
    if mags[-1] < d17_O2_mag:
        p_hi = float(brentq(lambda p: -d17O_O2(p, pO2_bar, gT, tau) - d17_O2_mag, grid[ipk], grid[-1]))
    else:
        p_hi = float("inf")
    return p_lo, p_hi, pk


def main():
    print("=" * 96)
    print("PC-001173 VERIFICATION SUITE (ROUND 2) — CRYOGENIAN SNOWBALL CO2 DEGLACIATION THRESHOLDS")
    print("=" * 96)

    # -------------------------------------------------------------------------
    # SECTION 1: EXACT STOICHIOMETRY, SOLAR LUMINOSITY & SEA-GLACIER BELT DERIVATION
    # -------------------------------------------------------------------------
    print("\n--- SECTION 1: EXACT STOICHIOMETRY, SOLAR LUMINOSITY & SEA-GLACIER DUST-BELT FORCING ---")
    dP_hu_01 = dP_from_x(0.10, 1.0, MU_AIR_MOD)
    dP_hu_02 = dP_from_x(0.20, 1.0, MU_AIR_MOD)
    dP_hu_04 = dP_from_x(0.40, 1.0, MU_AIR_MOD)
    pD_hu_02 = pDalton_from_dP(dP_hu_02, 1.0, MU_AIR_MOD)
    dP_rt_err = abs(dP_from_pDalton(pD_hu_02, 1.0, MU_AIR_MOD) - dP_hu_02)
    print(f"Solar (Gough 1981, S0=1361): Sturtian 661 Ma = {S_STURT:.2f} W/m2 (S/4={S_STURT/4:.2f}), "
          f"Marinoan 635 Ma = {S_MARIN:.2f} W/m2 (S/4={S_MARIN/4:.2f}, dS = +{S_MARIN - S_STURT:.2f} W/m2)")
    print(f"Column molar capacity: N_CO2 = {N_CO2_BAR:.4e} mol/bar vs trace N_air = {N_AIR_BAR:.4e} mol/bar (ratio = {N_AIR_BAR/N_CO2_BAR:.4f}x)")
    print(f"Hu (2011) x=0.1/0.2/0.4 (1 bar air): dP = {dP_hu_01:.4f} / {dP_hu_02:.4f} / {dP_hu_04:.4f} bar (Ps = {1+dP_hu_01:.3f} / {1+dP_hu_02:.3f} / {1+dP_hu_04:.3f} bar)")
    print(f"At x=0.20: hydrostatic dP = {dP_hu_02:.4f} bar vs Dalton p_CO2 = {pD_hu_02:.4f} bar ({100*(1 - pD_hu_02/dP_hu_02):.1f}% gap); round-trip err = {dP_rt_err:.2e}")
    assert abs(dP_hu_01 - 0.1688) < 1e-3 and abs(dP_hu_02 - 0.3798) < 1e-3 and abs(dP_hu_04 - 1.0128) < 1e-3
    assert dP_rt_err < 1e-13

    # Exact sea-glacier tropical dust-belt radiative forcing (Request #2)
    # Tasistro-Hart et al. (2025, PMC12067226): "a 20 deg band of latitude around the equator"
    # (|phi|<=10 deg, 20 deg total width) of dusty ice (alpha=0.3) decreases global planetary albedo
    # from 0.64 -> 0.59 (Delta alpha_p = -0.05) on a snow-covered Snowball.
    # Hoffman et al. (2017, PMC5677351, Fig. 18A): Cryogenian oceanic sublimation area = ~6e7 km^2 or 0.12 of global area.
    _, _, f_sol_fn = compute_belt_insolation_fractions(23.5)
    f_area_20 = math.sin(math.radians(10.0))          # 0.17365 (20 deg total equatorial band, |phi|<=10 deg)
    f_area_40 = math.sin(math.radians(20.0))          # 0.34202 (40 deg band |phi|<=20 deg cross-check)
    f_area_H17 = 0.12                                 # Hoffman et al. (2017) Fig. 18A stated fraction (0.12 global)
    f_area_6e7 = 6.0e13 / AREA_EARTH                  # 0.11763 (exact 6e7 km^2 / 5.10064e8 km^2)
    phi_H17_deg = math.degrees(math.asin(f_area_H17)) # 6.892 deg equivalent equatorial cap half-width
    f_sol_20 = f_sol_fn(10.0)                         # 0.21105
    f_sol_15 = f_sol_fn(15.0)                         # 0.31277
    f_sol_40 = f_sol_fn(20.0)                         # 0.41007
    f_sol_H17_cap = f_sol_fn(phi_H17_deg)             # 0.14620 (exact integral to 6.892 deg)
    d_ap_TH25 = 0.64 - 0.59                           # 0.0500 (global-mean planetary albedo drop)
    # Cryogenian continents occupy part of the tropical longitudes inside the +/-10 deg sublimation belt:
    # longitudinal ocean-fraction scaling preserves the latitude insolation profile -> exact ratio = 0.12 / sin(10 deg)
    ratio_H17 = f_area_H17 / f_area_20                # 0.69105
    ratio_6e7 = f_area_6e7 / f_area_20                # 0.67742
    ratio_H17_15 = (f_sol_15 * (f_area_H17 / math.sin(math.radians(15.0)))) / f_sol_20  # 0.68712 (0.12 across +/-15 deg)
    ratio_H17_cap = f_sol_H17_cap / f_sol_20          # 0.69272 (exact equatorial cap |phi|<=6.892 deg)
    d_ap_H17 = d_ap_TH25 * ratio_H17                  # 0.03455
    dF_belt_TH25_Ma = d_ap_TH25 * (S_MARIN / 4.0)     # 16.12 W m^-2
    dF_belt_TH25_St = d_ap_TH25 * (S_STURT / 4.0)     # 16.09 W m^-2
    dF_belt_H17_Ma  = d_ap_H17 * (S_MARIN / 4.0)      # 11.14 W m^-2
    dF_belt_H17_St  = d_ap_H17 * (S_STURT / 4.0)      # 11.12 W m^-2
    dF_belt_6e7_Ma  = d_ap_TH25 * ratio_6e7 * (S_MARIN / 4.0)      # 10.92 W m^-2
    dF_belt_H17_15_Ma = d_ap_TH25 * ratio_H17_15 * (S_MARIN / 4.0) # 11.08 W m^-2
    dF_belt_H17_cap_Ma = d_ap_TH25 * ratio_H17_cap * (S_MARIN / 4.0) # 11.17 W m^-2
    tau_TOA_030 = d_ap_TH25 / (f_sol_20 * 0.30)       # 0.790 (|phi|<=10 deg, d_as = 0.60 -> 0.30)
    tau_TOA_033 = d_ap_TH25 / (f_sol_20 * 0.33)       # 0.718 (|phi|<=10 deg, Hoffman Fig. 13A d_as = 0.63 -> 0.30)
    tau_TOA_40_030 = d_ap_TH25 / (f_sol_40 * 0.30)    # 0.406 (unphysically low if |phi|<=20 deg!)
    tau_TOA_40_033 = d_ap_TH25 / (f_sol_40 * 0.33)    # 0.369 (unphysically low if |phi|<=20 deg!)
    # Brighter clean meteoric-ice lower forcing bound (Hoffman Fig. 13A alpha=0.63 vs Hu 2011 bare sea ice 0.50 over 20 deg belt,
    # using tau_TOA = 0.75 = midpoint of [0.718, 0.790]); also check 0.50 -> 0.30 dust forcing if bare 0.50 ice already exposed at 100 mbar
    dF_bright_ice_Ma = -(S_MARIN / 4.0) * f_sol_20 * (0.63 - 0.50) * 0.75  # -6.64 W m^-2
    dF_dust_from050_lo = dF_belt_H17_Ma * (0.20 / 0.33)                    # 6.75 W m^-2
    dF_dust_from050_hi = dF_belt_TH25_Ma * (0.20 / 0.33)                   # 9.77 W m^-2
    print(f"\nSea-glacier dust-belt forcing derivation (measured from snow-covered alpha_p=0.64, NOT uniform alpha_s=0.60):")
    print(f"  Tasistro-Hart et al. (2025) 20 deg belt (|phi|<=10 deg, f_area={f_area_20:.4f}, f_sol={f_sol_20:.4f}):")
    print(f"    Delta alpha_p = 0.64 -> 0.59 (-0.0500) => dF_Ma = {dF_belt_TH25_Ma:.2f} W/m2 (St = {dF_belt_TH25_St:.2f} W/m2)")
    print(f"    Two-stream check (|phi|<=10 deg): implied tau_TOA = {tau_TOA_030:.3f} (d_as=0.30) / {tau_TOA_033:.3f} (d_as=0.33, Hoffman Fig. 13A)")
    print(f"    Width cross-check (if |phi|<=20 deg, f_area={f_area_40:.4f}, f_sol={f_sol_40:.4f}): tau_TOA = {tau_TOA_40_033:.3f}-{tau_TOA_40_030:.3f} (unphysically opaque -> confirms +/-10 deg)")
    print(f"  Hoffman et al. (2017) Fig. 18A Cryogenian oceanic sublimation area (~6e7 km^2 = 0.12 global):")
    print(f"    Ocean-fraction scaling in +/-10 deg belt (0.12/sin10={ratio_H17:.4f}): Delta alpha_p = {d_ap_H17:.4f} => dF_Ma = {dF_belt_H17_Ma:.2f} W/m2 (St = {dF_belt_H17_St:.2f} W/m2)")
    print(f"    Geometric sensitivity: exact 6e7 km^2 (0.1176) = {dF_belt_6e7_Ma:.2f} W/m2; 0.12 in +/-15 deg = {dF_belt_H17_15_Ma:.2f} W/m2; exact cap |phi|<=6.89 deg (f_sol={f_sol_H17_cap:.4f}, ratio={ratio_H17_cap:.4f}) = {dF_belt_H17_cap_Ma:.2f} W/m2")
    print(f"  Adopted sourced sea-glacier belt range on snow-retained baseline: [{dF_belt_H17_Ma:.2f}, {dF_belt_TH25_Ma:.2f}] W/m2 (Marinoan; upper-envelope vs 0.50->0.30 bare-ice {dF_dust_from050_lo:.2f}-{dF_dust_from050_hi:.2f} W/m2)")
    print(f"  Brighter clean meteoric-ice cooling offset (0.63 vs 0.50 over 20 deg belt, tau=0.75): {dF_bright_ice_Ma:.2f} W/m2")
    assert abs(dF_belt_TH25_Ma - 16.12) < 0.05 and abs(dF_belt_H17_Ma - 11.14) < 0.05
    assert ratio_H17_cap > ratio_H17 > ratio_H17_15 > ratio_6e7  # exact insolation monotonicity check
    assert 0.70 < tau_TOA_033 < 0.85 and 0.70 < tau_TOA_030 < 0.85 and tau_TOA_40_030 < 0.45
    assert abs(dF_bright_ice_Ma - (-6.64)) < 0.1

    # -------------------------------------------------------------------------
    # SECTION 2: SMART LBL VERIFICATION, HU (2011) CALIBRATION & STRUCTURAL LAMBDA
    # -------------------------------------------------------------------------
    print("\n--- SECTION 2: SMART LBL VERIFICATION, HU (2011) CALIBRATION & STRUCTURAL LAMBDA ---")
    bg14_net = {p: float(SMART_LW_TRP_ALL[p][14] + SMART_SW_ALL_DARK[p][14]) for p in (0.5, 1.0, 2.0)}
    print(f"BG14 all-sky tropopause Net at a=1e-2 (0.5 / 1.0 / 2.0 bar N2): {bg14_net[0.5]:.2f} / {bg14_net[1.0]:.2f} / {bg14_net[2.0]:.2f} W/m2 (paper: 15 / 26 / 35)")
    assert abs(bg14_net[0.5] - 15.67) < 0.1 and abs(bg14_net[1.0] - 26.94) < 0.1 and abs(bg14_net[2.0] - 34.45) < 0.1

    Sq_ref = S_GCM_REF / 4.0
    ra0_t, ta0_t, ft0_t = SMART_TRP_SW_CHECK_1BAR[I_REF]
    def F_trp_idx(ci):
        flw_t = 0.70 * SMART_LW_TRP_ALL[1.0][ci] + 0.30 * SMART_LW_TRP_CLR[1.0][ci]
        rt, tt, ft = SMART_TRP_SW_CHECK_1BAR[ci]
        sw_t = Sq_ref * (ft * (1.0 - alpha_p_two_stream(rt, tt, 0.60)) - ft0_t * (1.0 - alpha_p_two_stream(ra0_t, ta0_t, 0.60)))
        return 0.815 * flw_t + 0.75 * sw_t
    F_toa_038, F_trp_038 = F_snowball(DP_GRID[21], 1.0), F_trp_idx(21)
    dF_toa_span = F_snowball(DP_GRID[23], 1.0) - F_snowball(DP_GRID[19], 1.0)
    dF_trp_span = F_trp_idx(23) - F_trp_idx(19)
    print(f"Stratospheric level-consistency check (a_s=0.60, 1 bar N2): @0.382b TOA={F_toa_038:.2f} vs TRP={F_trp_038:.2f} W/m2 (diff={F_toa_038-F_trp_038:+.2f}); "
          f"span 0.152->0.959b TOA={dF_toa_span:.2f} vs TRP={dF_trp_span:.2f} W/m2")
    assert abs(F_toa_038 - F_trp_038) < 0.5 and abs(dF_toa_span - dF_trp_span) < 0.5

    Sq = 1288.0 / 4.0
    ra0, ta0 = SMART_RA_CLR[1.0][I_REF], SMART_TA_CLR[1.0][I_REF]
    dSW_dark_038 = -Sq * (alpha_p_two_stream(SMART_RA_CLR[1.0][21], SMART_TA_CLR[1.0][21], 0.125) - alpha_p_two_stream(ra0, ta0, 0.125))
    dSW_ice_038  = -Sq * (alpha_p_two_stream(SMART_RA_CLR[1.0][21], SMART_TA_CLR[1.0][21], 0.60)  - alpha_p_two_stream(ra0, ta0, 0.60))
    dSW_dark_05  = -Sq * (alpha_p_two_stream(SMART_RA_CLR[0.5][I_REF], SMART_TA_CLR[0.5][I_REF], 0.125) - alpha_p_two_stream(ra0, ta0, 0.125))
    dSW_ice_05   = -Sq * (alpha_p_two_stream(SMART_RA_CLR[0.5][I_REF], SMART_TA_CLR[0.5][I_REF], 0.60)  - alpha_p_two_stream(ra0, ta0, 0.60))
    dF_bg_10_08_lo = F_snowball(0.10, 0.80) - F_snowball(0.10, 1.00)
    dF_bg_10_08_hi = F_snowball(0.38, 0.80) - F_snowball(0.38, 1.00)
    print(f"Two-stream TOA SW sign flip at dP=0.382 bar (1 bar N2): dark ocean (0.125) = {dSW_dark_038:+.2f} W/m2 vs bright ice (0.60) = {dSW_ice_038:+.2f} W/m2")
    print(f"Rayleigh shift for P_bg 1.0->0.5 bar (ref CO2): dark ocean = {dSW_dark_05:+.2f} W/m2 vs bright ice = {dSW_ice_05:+.2f} W/m2")
    print(f"Uncompensated Cryogenian P_bg 1.0->0.8 bar TOA penalty (270 K): {dF_bg_10_08_lo:+.2f} W/m2 (@0.10b), {dF_bg_10_08_hi:+.2f} W/m2 (@0.38b)")
    assert dSW_dark_038 < 0.0 and dSW_ice_038 > 8.0 and abs(dSW_ice_05) < 0.5 and dF_bg_10_08_lo < -2.8

    kw_base = dict(f_cold=0.815, w_clr=0.30, include_sw=True, a_s=0.60, S=S_GCM_REF, sw_atten=0.75, k_cia=1.0)
    dP_fix_100 = 0.1 * (MU_CO2 / (MU_AIR_MOD * 0.9 + MU_CO2 * 0.1))
    cia_014_289 = float(interp_n2(dP_fix_100, 1.0 - dP_fix_100, SMART_CIA_289))
    cia_038_289 = float(interp_n2(0.380, 1.0, SMART_CIA_289))
    F100_base = F_100mbar_gcm_baseline(0.815, 0.30, True, 0.60, S_GCM_REF, 0.75)

    dF_pb_cam3 = F_snowball(0.380, 1.0, **kw_base) - F_snowball(0.380, 0.620, **kw_base)
    dF_pb_rcm  = (F_snowball(0.380, 1.0, f_cold=0.815, w_clr=1.0, include_sw=True, a_s=0.663, S=S_GCM_REF, sw_atten=1.0)
                  - F_snowball(0.380, 0.620, f_cold=0.815, w_clr=1.0, include_sw=True, a_s=0.663, S=S_GCM_REF, sw_atten=1.0))
    Lam_PB_cam3 = dF_pb_cam3 / 5.6
    Lam_PB_rcm  = dF_pb_rcm / 9.0
    Lam_cal_hu = (F_snowball(0.380, 1.0, **kw_base) - F100_base) / (271.35 - 256.5)

    dP_fix_0128 = 0.0128 * (MU_CO2 / (MU_AIR_MOD * (1.0 - 0.0128) + MU_CO2 * 0.0128))
    F_fix_0128 = F_snowball(dP_fix_0128, 1.0 - dP_fix_0128, **kw_base)
    Lam_cam3_1b = (F100_base - F_fix_0128) / (256.5 - 244.6)
    dF_7b_nocia = (F_snowball(0.380, 1.0, **kw_base) - F_snowball(0.0197, 1.0, **kw_base)) - 0.815 * cia_038_289
    Lam_cam3_7b_nocia = dF_7b_nocia / (266.1 - 246.1)

    dP_fix_0001 = 1.0e-4 * (MU_CO2 / MU_AIR_MOD)
    dF_h17_span = F100_base - F_snowball(dP_fix_0001, 1.0 - dP_fix_0001, **kw_base)
    Lam_h17_cam = dF_h17_span / (265.4 - 247.6)
    Lam_h17_lmdz = dF_h17_span / (263.4 - 246.0)
    Lam_h17_gen = dF_h17_span / (267.1 - 251.3)

    hu_dp_by_lam = {L: inv_F_snowball(F100_base + L * (271.35 - 256.5), 1.0, **kw_base) for L in (1.14, Lam_cal_hu, 1.72, 1.98, 2.00)}
    hu_dp_kcia_lo = inv_F_snowball(F100_base + 2.00 * (271.35 - 256.5), 1.0, **{**kw_base, "k_cia": 0.5})
    hu_dp_kcia_hi = inv_F_snowball(F100_base + 1.14 * (271.35 - 256.5), 1.0, **{**kw_base, "k_cia": 2.0})

    dF_sol_Ma = (1.0 - 0.60) * 0.82 * (S_MARIN - S_GCM_REF) / 4.0
    dF_sol_St = (1.0 - 0.60) * 0.82 * (S_STURT - S_GCM_REF) / 4.0

    # Verify vectorized bisection matches brentq to <1e-10 bar
    _v_chk = inv_F_snowball_vec(
        np.array([F100_base + Lam_cal_hu * (271.35 - 256.5), F100_base + 1.5 * (265.45 - 256.5)]),
        np.array([1.0, 0.8]), np.array([0.815, 0.815]), np.array([0.30, 0.30]),
        S_GCM_REF, np.array([0.75, 0.75]), np.array([1.0, 1.0])
    )
    _b_chk = np.array([
        inv_F_snowball(F100_base + Lam_cal_hu * (271.35 - 256.5), 1.0, **kw_base),
        inv_F_snowball(F100_base + 1.5 * (265.45 - 256.5), 0.8, **kw_base),
    ])
    assert float(np.max(np.abs(_v_chk - _b_chk))) < 1e-10

    print(f"BG14 Fig. 3 exact vector CIA (289 K): @100mbar fixed-Ps = {cia_014_289:.2f} W/m2; @0.380 bar = {cia_038_289:.2f} W/m2 ({0.815*cia_038_289:.2f} W/m2 at 270 K)")
    print(f"Hu (2011) PB diagnostic (CIA-free): CAM3 dF_PB={dF_pb_cam3:.2f} W/m2 -> Lam_PB={Lam_PB_cam3:.2f} vs Kasting RCM Lam_RCM={Lam_PB_rcm:.2f} W m^-2 K^-1 ({Lam_PB_cam3/Lam_PB_rcm:.2f}x stiffer)")
    print(f"Hu (2011) 0.380 bar CALIBRATION (assumes +5.6 K CIA): Lam_cal_Hu = {Lam_cal_hu:.3f} W m^-2 K^-1")
    print(f"Non-circular CIA-free CAM3 spans: Fig. 1b (0.0128->0.10, +11.9 K) = {Lam_cam3_1b:.3f}; Fig. 7b (0.0197->0.380, +20.0 K, no CIA) = {Lam_cam3_7b_nocia:.3f} W m^-2 K^-1")
    print(f"Hoffman Fig. 8A cold-to-warm fixed-Ps spans (0.1->100 mbar, uni alpha=0.60): CAM={Lam_h17_cam:.2f}, LMDz={Lam_h17_lmdz:.2f}, GENESIS={Lam_h17_gen:.2f} W m^-2 K^-1")
    print(f"Hu CAM3 (1 bar N2, 271.35 K) across structural Lam [1.14, 1.47, 1.72, 1.98, 2.00]: "
          + " / ".join(f"{hu_dp_by_lam[L]:.3f}" for L in (1.14, Lam_cal_hu, 1.72, 1.98, 2.00))
          + f" bar (with k_cia in [0.5, 2.0]: {hu_dp_kcia_hi:.3f} to {hu_dp_kcia_lo:.3f} bar)")
    assert Lam_PB_cam3 / Lam_PB_rcm > 1.30 and 1.40 < Lam_cal_hu < 1.55 and 1.90 < Lam_cam3_7b_nocia < 2.05

    # Yan, Yang & Li (2025, Pt 2): ~10 (+/-1) W/m2 surface + 0.4-1.5 W/m2 atmospheric = [9.4, 12.5] W/m2
    r_yan_lo_94  = 0.02 / inv_F_snowball(F_snowball(0.02, 1.0, **kw_base) -  9.4, 1.0, **kw_base)
    r_yan_lo_125 = 0.02 / inv_F_snowball(F_snowball(0.02, 1.0, **kw_base) - 12.5, 1.0, **kw_base)
    r_yan_hi_94  = 0.38 / inv_F_snowball(F_snowball(0.38, 1.0, **kw_base) -  9.4, 1.0, **kw_base)
    r_yan_hi_125 = 0.38 / inv_F_snowball(F_snowball(0.38, 1.0, **kw_base) - 12.5, 1.0, **kw_base)
    print(f"Yan (2025) Pt 2 dust ratio check ([9.4, 12.5] W/m2 = 10+/-1 surf + 0.4-1.5 atm): "
          f"@0.02b = {r_yan_lo_94:.2f}x-{r_yan_lo_125:.2f}x (no ice sheets ~4-7x); "
          f"@0.38b = {r_yan_hi_94:.2f}x-{r_yan_hi_125:.2f}x (with ice sheets ~1.5-2.0x)")
    assert 3.5 < r_yan_lo_94 < 4.5 and 5.5 < r_yan_lo_125 < 7.0 and 1.50 < r_yan_hi_94 < r_yan_hi_125 < 2.00

    print("\nHarmonized GCM Anchor Table (Pixel-Digitized Hoffman 2017 Fig. 8A + Hu 2011 CAM3, Consistent TOA):")
    print(f"  {'GCM (Surface Setup)':26s} | {'Teq100':>6s} | {'C1(1.0b)@1.47':>13s} | {'C1_Ma [1.14, 1.47, 2.00]':>24s} | {'C1_Ma@2.67':>10s} | {'C3_Ma [1.14, 1.47, 2.00]':>24s}")
    gcm_anchors = [
        ("Hu2011_CAM3 (snow, 271.35)", 256.5, 271.35),
        ("Hu2011_CAM3 (snow, C1)",     256.5, 273.15),
        ("Hoff17_LMDz (uni 0.60)",     263.4, 273.15),
        ("Hoff17_CAM  (uni 0.60)",     265.4, 273.15),
        ("Hoff17_GENESIS (uni 0.60)",  267.1, 273.15),
        ("Hoff17_SP-CAM (uni 0.60)",   267.6, 273.15),
        ("Hoff17_FOAM* (uni 0.60)",    255.8, 273.15),
    ]
    gcm_c1_10 = {}
    for gname, teq, tmelt in gcm_anchors:
        c1_10 = inv_F_snowball(F100_base + Lam_cal_hu * (tmelt - teq), 1.0, **kw_base)
        c1_ma = [inv_F_snowball(F100_base + L * (tmelt - teq + 0.70) - dF_sol_Ma, 0.80, **kw_base) for L in (1.14, Lam_cal_hu, 2.00, 2.67)]
        c3_ma = [inv_F_snowball(F100_base + L * (265.45 - teq + 0.70) - dF_sol_Ma, 0.80, **kw_base) for L in (1.14, Lam_cal_hu, 2.00)]
        gcm_c1_10[gname] = (c1_10, c1_ma, c3_ma)
        print(f"  {gname:26s} | {teq:5.1f}K | {c1_10:13.3f} | [{c1_ma[0]:.3f}, {c1_ma[1]:.3f}, {c1_ma[2]:.3f}] | {c1_ma[3]:10.3f} | [{c3_ma[0]:.3f}, {c3_ma[1]:.3f}, {c3_ma[2]:.3f}]")
    assert abs(gcm_c1_10["Hu2011_CAM3 (snow, 271.35)"][0] - 0.380) < 0.002
    assert gcm_c1_10["Hoff17_LMDz (uni 0.60)"][0] > gcm_c1_10["Hoff17_CAM  (uni 0.60)"][0] > gcm_c1_10["Hoff17_GENESIS (uni 0.60)"][0] > gcm_c1_10["Hoff17_SP-CAM (uni 0.60)"][0]

    # -------------------------------------------------------------------------
    # SECTION 3: CONDITIONAL 4-GCM MONTE CARLO REGIME BOUNDS (SNOW-RETAINED PRIMARY vs HYPOTHETICAL SNOW-FREE)
    # -------------------------------------------------------------------------
    print("\n--- SECTION 3: CONDITIONAL 4-GCM MONTE CARLO REGIME BOUNDS (N=4000, PAIRED St vs Ma) ---")
    print("  Primary snow-retained baseline: Hu (2011) CAM3 256.5 K + 4-GCM Hoffman cloud spread [-2.0,+2.2] K -> U(254.5, 258.7) K")
    print("  Hypothetical globally snow-free baseline: Hoffman (2017) Fig. 8A uniform alpha=0.60 -> U(263.4, 267.6) K")
    print("  Structural: Lam ~ U(1.14, 2.00) W m^-2 K^-1, k_CIA ~ U(0.5, 2.0) | Calib: Lam ~ U(1.35, 1.75), k_CIA = 1.0")
    rng_rad = np.random.default_rng(20261173)
    N1 = 4000
    Teq_bare_mc = rng_rad.uniform(263.4, 267.6, N1)
    Teq_snow_mc = 256.5 + (Teq_bare_mc - 265.4)  # U(254.5, 258.7) K
    fcold_mc    = rng_rad.uniform(0.75, 0.88, N1)
    wclr_mc     = rng_rad.uniform(0.00, 0.60, N1)
    Lam_str     = rng_rad.uniform(1.14, 2.00, N1)
    Lam_cal     = rng_rad.uniform(1.35, 1.75, N1)
    kcia_str    = rng_rad.uniform(0.50, 2.00, N1)
    Pbg_mc      = rng_rad.uniform(0.75, 0.90, N1)
    dTO3_mc     = rng_rad.uniform(0.40, 1.00, N1)
    swatt_mc    = rng_rad.uniform(0.65, 0.85, N1)
    ones_N1     = np.ones(N1)
    F100_mc     = F_100mbar_gcm_baseline(fcold_mc, wclr_mc, True, 0.60, S_GCM_REF, swatt_mc)

    # Part A: Physically consistent snow-retained hard-Snowball routes
    # Spec: (name, anchor_mode, Tm, dust_lo, dust_hi, orb_lo, orb_hi, scale_dust_with_S)
    primary_regimes = [
        ("R1a-C1_Snow",          "snow", 273.15,  0.00,  0.00, 0.00, 0.00, False),
        ("R1a-C3_Snow+MP",       "snow", 265.45,  0.00,  0.00, 0.00, 0.00, False),
        ("R2a_Snow+Yan25_C1",    "snow", 273.15,  9.40, 12.50, 0.00, 0.00, False),
        ("R2b_Snow+Yan25_C3",    "snow", 265.45,  9.40, 12.50, 0.00, 0.00, False),
        ("R2c_Snow+Yan25_Orb",   "snow", 265.45,  9.40, 12.50, 3.30, 5.00, False),
        ("R3a_Snow+Belt_C1",     "snow", 273.15, dF_belt_H17_Ma, dF_belt_TH25_Ma, 0.00, 0.00, True),
        ("R3b_Snow+Belt_C3",     "snow", 265.45, dF_belt_H17_Ma, dF_belt_TH25_Ma, 0.00, 0.00, True),
        ("R3c_Snow+Belt_Orb",    "snow", 265.45, dF_belt_H17_Ma, dF_belt_TH25_Ma, 3.30, 5.00, True),
        ("R3a_TH25_16.1_C1",     "snow", 273.15, dF_belt_TH25_Ma, dF_belt_TH25_Ma, 0.00, 0.00, True),
        ("R3b_TH25_16.1_C3",     "snow", 265.45, dF_belt_TH25_Ma, dF_belt_TH25_Ma, 0.00, 0.00, True),
        ("R3c_TH25_16.1_Orb",    "snow", 265.45, dF_belt_TH25_Ma, dF_belt_TH25_Ma, 3.30, 5.00, True),
    ]
    # Part B: Hypothetical globally snow-free (uniform alpha=0.60) sensitivity cases
    hyp_bare_regimes = [
        ("H1b_HypBare_C1",       "bare", 273.15,  0.00,  0.00, 0.00, 0.00, False),
        ("H1c_HypBare_C3",       "bare", 265.45,  0.00,  0.00, 0.00, 0.00, False),
        ("H1d_HypBare_C3Orb",    "bare", 265.45,  0.00,  0.00, 3.30, 5.00, False),
        ("H2a_HypBare+Yan_C1",   "bare", 273.15,  9.40, 12.50, 0.00, 0.00, False),
        ("H2b_HypBare+Yan_C3",   "bare", 265.45,  9.40, 12.50, 0.00, 0.00, False),
        ("H2c_HypBare+Yan_Orb",  "bare", 265.45,  9.40, 12.50, 3.30, 5.00, False),
    ]

    mc_Ma_str, mc_St_str, mc_Ma_cal = {}, {}, {}
    def run_regime_block(title, specs):
        print(f"\n  [{title}]")
        print(f"  {'Regime':21s} | {'Ma dP Str [5,50,95]':>21s} | {'Ma pDal Str [5,50,95]':>21s} | {'St dP Str [5,50,95]':>21s} | {'St/Ma':>6s} | {'dexStr':>6s} {'dexCal':>6s}")
        for name, amode, Tm, d_lo, d_hi, o_lo, o_hi, scale_S in specs:
            dF_dust_ma = d_lo + (d_hi - d_lo) * rng_rad.uniform(0.0, 1.0, N1)
            dF_orb     = o_lo + (o_hi - o_lo) * rng_rad.uniform(0.0, 1.0, N1)
            dF_ma = dF_dust_ma + dF_orb
            dF_st = (dF_dust_ma * (S_STURT / S_MARIN) if scale_S else dF_dust_ma) + dF_orb
            Teq_use = Teq_snow_mc if amode == "snow" else Teq_bare_mc
            F_ma_s = F100_mc + Lam_str * (Tm - Teq_use + dTO3_mc) - dF_sol_Ma - dF_ma
            F_st_s = F100_mc + Lam_str * (Tm - Teq_use + dTO3_mc) - dF_sol_St - dF_st
            F_ma_c = F100_mc + Lam_cal * (Tm - Teq_use + dTO3_mc) - dF_sol_Ma - dF_ma
            dP_ms = inv_F_snowball_vec(F_ma_s, Pbg_mc, fcold_mc, wclr_mc, S_MARIN, swatt_mc, kcia_str)
            dP_ss = inv_F_snowball_vec(F_st_s, Pbg_mc, fcold_mc, wclr_mc, S_STURT, swatt_mc, kcia_str)
            pD_ms = pDalton_from_dP(dP_ms, Pbg_mc)
            dP_mc_cal = inv_F_snowball_vec(F_ma_c, Pbg_mc, fcold_mc, wclr_mc, S_MARIN, swatt_mc, ones_N1)
            mc_Ma_str[name] = (dP_ms, pD_ms)
            mc_St_str[name] = dP_ss
            mc_Ma_cal[name] = dP_mc_cal
            qm  = np.nanpercentile(dP_ms, [5, 50, 95])
            qdm = np.nanpercentile(pD_ms, [5, 50, 95])
            qs  = np.nanpercentile(dP_ss, [5, 50, 95])
            qc  = np.nanpercentile(dP_mc_cal, [5, 50, 95])
            r_med = float(np.nanmedian(dP_ss / dP_ms))
            dex_s = math.log10(qm[2] / qm[0])
            dex_c = math.log10(qc[2] / qc[0])
            print(f"  {name:21s} | {qm[1]:.3f} [{qm[0]:.3f},{qm[2]:.3f}] | {qdm[1]:.3f} [{qdm[0]:.3f},{qdm[2]:.3f}] | "
                  f"{qs[1]:.3f} [{qs[0]:.3f},{qs[2]:.3f}] | {r_med:5.3f}x | {dex_s:6.2f} {dex_c:6.2f}")

    run_regime_block("Part A: Primary Snow-Retained Hard-Snowball Routes (Hu CAM3 + 4-GCM Cloud Spread)", primary_regimes)
    run_regime_block("Part B: Hypothetical Globally Snow-Free Sensitivity Cases (Uniform alpha=0.60)", hyp_bare_regimes)

    r_snow_yan = float(np.nanmedian(mc_Ma_str["R1a-C1_Snow"][0]) / np.nanmedian(mc_Ma_str["R2a_Snow+Yan25_C1"][0]))
    r_bare_yan = float(np.nanmedian(mc_Ma_str["H1b_HypBare_C1"][0]) / np.nanmedian(mc_Ma_str["H2a_HypBare+Yan_C1"][0]))
    print(f"\n  Implied clean/Yan25-dust median ratio: snow-retained = {r_snow_yan:.2f}x (Yan 2025 w/ ice sheets: 1.5-2.0x); hyp. bare = {r_bare_yan:.2f}x")
    assert 1.50 <= r_snow_yan <= 2.00 and 1.50 <= r_bare_yan <= 2.00
    assert 0.45 < float(np.nanmedian(mc_Ma_str["R1a-C1_Snow"][0])) < 0.55
    assert 0.25 < float(np.nanmedian(mc_Ma_str["R3a_Snow+Belt_C1"][0])) < 0.31
    assert 0.13 < float(np.nanmedian(mc_Ma_str["R3b_Snow+Belt_C3"][0])) < 0.17

    # Unconditioned Hard-Snowball Physical Spread (Primary Snow-Retained)
    dFs_u_all  = rng_rad.uniform(dF_bright_ice_Ma, dF_belt_TH25_Ma + 5.0, N1)  # [-6.64, +21.12] W m^-2
    dFs_u_dust = rng_rad.uniform(0.0, dF_belt_TH25_Ma, N1)                     # [0.0, +16.12] W m^-2
    Tm_u = rng_rad.choice([273.15, 265.45], N1)
    dP_unc_all = inv_F_snowball_vec(F100_mc + Lam_str * (Tm_u - Teq_snow_mc + dTO3_mc) - dF_sol_Ma - dFs_u_all,
                                    Pbg_mc, fcold_mc, wclr_mc, S_MARIN, swatt_mc, kcia_str)
    dP_unc_dust = inv_F_snowball_vec(F100_mc + Lam_str * (Tm_u - Teq_snow_mc + dTO3_mc) - dF_sol_Ma - dFs_u_dust,
                                     Pbg_mc, fcold_mc, wclr_mc, S_MARIN, swatt_mc, kcia_str)
    q_uall  = np.nanpercentile(dP_unc_all, [5, 50, 95])
    q_udust = np.nanpercentile(dP_unc_dust, [5, 50, 95])
    env_r3b_lo = float(np.nanpercentile(mc_Ma_str["R3b_Snow+Belt_C3"][0], 5))
    env_r3c_lo = float(np.nanpercentile(mc_Ma_str["R3c_Snow+Belt_Orb"][0], 5))
    env_r1a_hi = float(np.nanpercentile(mc_Ma_str["R1a-C1_Snow"][0], 95))
    env_hyp_lo = float(np.nanpercentile(mc_Ma_str["H2c_HypBare+Yan_Orb"][0], 5))
    print(f"\nUnconditioned Primary Snow-Retained Physical Spread (Marinoan, structural Lam+CIA):")
    print(f"  Continuous surface+orbit [-6.6, +21.1 W/m2], C1/C3: {q_uall[1]:.3f} [{q_uall[0]:.3f}, {q_uall[2]:.3f}] bar "
          f"({math.log10(q_uall[2]/q_uall[0]):.2f} dex, {q_uall[2]/q_uall[0]:.1f}x)")
    print(f"  Continuous dust-only [0.0, +16.1 W/m2], C1/C3:      {q_udust[1]:.3f} [{q_udust[0]:.3f}, {q_udust[2]:.3f}] bar "
          f"({math.log10(q_udust[2]/q_udust[0]):.2f} dex, {q_udust[2]/q_udust[0]:.1f}x)")
    print(f"  Primary snow-retained regime envelope (R3c p5 to R1a-C1 p95): [{env_r3c_lo:.3f}, {env_r1a_hi:.3f}] bar "
          f"({math.log10(env_r1a_hi/env_r3c_lo):.2f} dex, {env_r1a_hi/env_r3c_lo:.1f}x)")
    print(f"  Primary snow-retained without orbit (R3b p5 to R1a-C1 p95):   [{env_r3b_lo:.3f}, {env_r1a_hi:.3f}] bar "
          f"({math.log10(env_r1a_hi/env_r3b_lo):.2f} dex, {env_r1a_hi/env_r3b_lo:.1f}x)")
    print(f"  Hypothetical snow-free lower end (H2c-bare p5 to R1a-C1 p95): [{env_hyp_lo:.3f}, {env_r1a_hi:.3f}] bar "
          f"({math.log10(env_r1a_hi/env_hyp_lo):.2f} dex, {env_r1a_hi/env_hyp_lo:.1f}x)")

    # Global Sobol Total-Effect Variance Decomposition (Primary Snow-Retained [-6.6, +21.1 W/m2])
    def eval_y_log10(dF_s, Tm, Teq, Pbg, dTO3, fc, wc, Lm, swa, kc):
        f100 = F_100mbar_gcm_baseline(fc, wc, True, 0.60, S_GCM_REF, swa)
        Ft = f100 + Lm * (Tm - Teq + dTO3) - dF_sol_Ma - dF_s
        return np.log10(inv_F_snowball_vec(Ft, Pbg, fc, wc, S_MARIN, swa, kc))

    Nv = 4000
    dFs_A = rng_rad.uniform(dF_bright_ice_Ma, dF_belt_TH25_Ma + 5.0, Nv); dFs_B = rng_rad.uniform(dF_bright_ice_Ma, dF_belt_TH25_Ma + 5.0, Nv)
    Tm_A  = rng_rad.choice([273.15, 265.45], Nv);                        Tm_B  = rng_rad.choice([273.15, 265.45], Nv)
    Teq_A = rng_rad.uniform(254.5, 258.7, Nv);                           Teq_B = rng_rad.uniform(254.5, 258.7, Nv)
    Pbg_A = rng_rad.uniform(0.75, 0.90, Nv);                             Pbg_B = rng_rad.uniform(0.75, 0.90, Nv)
    O3_A  = rng_rad.uniform(0.40, 1.00, Nv);                             O3_B  = rng_rad.uniform(0.40, 1.00, Nv)
    fc_A  = rng_rad.uniform(0.75, 0.88, Nv);                             fc_B  = rng_rad.uniform(0.75, 0.88, Nv)
    wc_A  = rng_rad.uniform(0.00, 0.60, Nv);                             wc_B  = rng_rad.uniform(0.00, 0.60, Nv)
    Lm_A  = rng_rad.uniform(1.14, 2.00, Nv);                             Lm_B  = rng_rad.uniform(1.14, 2.00, Nv)
    sw_A  = rng_rad.uniform(0.65, 0.85, Nv);                             sw_B  = rng_rad.uniform(0.65, 0.85, Nv)
    kc_A  = rng_rad.uniform(0.50, 2.00, Nv);                             kc_B  = rng_rad.uniform(0.50, 2.00, Nv)

    yA = eval_y_log10(dFs_A, Tm_A, Teq_A, Pbg_A, O3_A, fc_A, wc_A, Lm_A, sw_A, kc_A)
    yB = eval_y_log10(dFs_B, Tm_B, Teq_B, Pbg_B, O3_B, fc_B, wc_B, Lm_B, sw_B, kc_B)
    varY = float(np.var(np.concatenate([yA, yB])))
    def S_T(y_swap):
        return 0.5 * float(np.mean((yA - y_swap)**2)) / varY
    ST_surf = S_T(eval_y_log10(dFs_B, Tm_A, Teq_A, Pbg_A, O3_A, fc_A, wc_A, Lm_A, sw_A, kc_A))
    ST_trig = S_T(eval_y_log10(dFs_A, Tm_B, Teq_A, Pbg_A, O3_A, fc_A, wc_A, Lm_A, sw_A, kc_A))
    ST_rt   = S_T(eval_y_log10(dFs_A, Tm_A, Teq_A, Pbg_A, O3_A, fc_B, wc_B, Lm_B, sw_B, kc_B))
    ST_gcm  = S_T(eval_y_log10(dFs_A, Tm_A, Teq_B, Pbg_A, O3_A, fc_A, wc_A, Lm_A, sw_A, kc_A))
    ST_cryo = S_T(eval_y_log10(dFs_A, Tm_A, Teq_A, Pbg_B, O3_B, fc_A, wc_A, Lm_A, sw_A, kc_A))
    print(f"\nGlobal Sobol Total-Effect Indices on log10(dP_CO2*) (Snow-Retained Marinoan, N={Nv}, structural Lam+CIA):")
    print(f"  Surface albedo/dust/orbit [-6.6,+21.1 W/m2]: S_T = {ST_surf:.3f}")
    print(f"  Melt-pond trigger criterion (C1 vs C3):      S_T = {ST_trig:.3f}")
    print(f"  Structural RT/feedback (Lam, CIA, f_cold):   S_T = {ST_rt:.3f}")
    print(f"  4-GCM non-FOAM cloud spread (254.5-258.7K):  S_T = {ST_gcm:.3f}")
    print(f"  Cryogenian P_bg + O3 deficit:                S_T = {ST_cryo:.3f}")
    assert ST_surf > ST_trig > ST_rt > ST_gcm > ST_cryo and ST_surf > 0.45 and ST_trig > 0.25

    # -------------------------------------------------------------------------
    # SECTION 4: COUPLED 2-BOX OCEAN-ATMOSPHERE-SEAFLOOR CARBON-CYCLE ODE
    # -------------------------------------------------------------------------
    print("\n--- SECTION 4: COUPLED 2-BOX OCEAN-ATMOSPHERE-SEAFLOOR CARBON-CYCLE ODE ---")
    tc_tr_lo = run_snowball_ode(10.0, V_C=6.6e12, W_sea_base=0.45e12, mode="trace")
    tc_tr_hi = run_snowball_ode(10.0, V_C=8.5e12, W_sea_base=0.45e12, mode="trace")
    tc_ex_hi = run_snowball_ode(10.0, V_C=8.5e12, W_sea_base=0.45e12, mode="exact")
    d_std = run_snowball_ode(4.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=1.0, rtol=1e-5, atol=1e-8, return_diag=True)
    d_tig = run_snowball_ode(4.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=1.0, rtol=1e-9, atol=1e-12, return_diag=True)
    d_ca1 = run_snowball_ode(4.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=1.0, dyn_Ca=True)
    d_ca5 = run_snowball_ode(4.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=5.0, dyn_Ca=True)
    d_fx5 = run_snowball_ode(4.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=5.0, dyn_Ca=False)
    print(f"Thomas & Catling (2024) 10 Myr trace check (V=6.6..8.5 Tmol/yr): pCO2 = {tc_tr_lo[1]:.3f}..{tc_tr_hi[1]:.3f} bar (lit: 0.13-0.35), pH={tc_tr_lo[2]:.2f}..{tc_tr_hi[2]:.2f}, ALK={tc_tr_lo[3]:.1f}..{tc_tr_hi[3]:.1f} mmol eq kg^-1")
    print(f"Exact hydrostatic/Dalton stoichiometry at 10 Myr (V=8.5): pDal={tc_ex_hi[1]:.3f} bar, dP={tc_ex_hi[0]:.3f} bar (+{100*(tc_ex_hi[0]/tc_tr_hi[1]-1):.1f}% vs trace)")
    print(f"ODE audit (4 Myr, V=8.5): C_err={d_std[5]:.2e}, ALK_err={d_std[6]:.2e} | tol conv={abs(d_std[0]-d_tig[0]):.2e} bar | dyn-Ca={100*(d_ca1[0]/d_std[0]-1):+.1f}% (1xW), {100*(d_ca5[0]/d_fx5[0]-1):+.1f}% (5xW)")
    assert 0.13 < tc_tr_lo[1] < 0.35 and 0.13 < tc_tr_hi[1] < 0.35 and tc_ex_hi[0] / tc_tr_hi[1] > 1.40
    assert d_std[5] < 1e-13 and d_std[6] < 1e-13 and abs(d_std[0] - d_tig[0]) < 1e-6

    print("\nMarinoan 4.0 Myr deterministic benchmarks (exact stoichiometry, P_bg=0.80 bar):")
    mar_det = [
        ("V=6.5, W=0.45 (1x KT17)",  dict(dt_Myr=4.0, V_C=6.5e12,  W_sea_base=0.45e12, W_mult=1.0)),
        ("V=8.5, W=0.00 (no Wsea)",  dict(dt_Myr=4.0, V_C=8.5e12,  W_sea_base=0.45e12, W_mult=0.0)),
        ("V=8.5, W=0.45 (1x KT17)",  dict(dt_Myr=4.0, V_C=8.5e12,  W_sea_base=0.45e12, W_mult=1.0)),
        ("V=8.5, W=1.60 (1x LeHir)", dict(dt_Myr=4.0, V_C=8.5e12,  W_sea_base=1.60e12, W_mult=1.0)),
        ("V=8.5, W=5x KT17",         dict(dt_Myr=4.0, V_C=8.5e12,  W_sea_base=0.45e12, W_mult=5.0)),
        ("V=8.5, W=10x KT17",        dict(dt_Myr=4.0, V_C=8.5e12,  W_sea_base=0.45e12, W_mult=10.0)),
        ("V=10.5, W=0.45 (1x KT17)", dict(dt_Myr=4.0, V_C=10.5e12, W_sea_base=0.45e12, W_mult=1.0)),
        ("V=15.0, W=0.00 (extreme)", dict(dt_Myr=4.0, V_C=15.0e12, W_sea_base=0.45e12, W_mult=0.0)),
    ]
    for tag, kw in mar_det:
        dp, pd, ph, alk, _ = run_snowball_ode(**kw)
        print(f"  {tag:28s} -> dP={dp:.4f} bar, pDal={pd:.4f} bar, pH={ph:.2f}, ALK={alk:.1f} mmol eq kg^-1")

    rng_cc = np.random.default_rng(20261174)
    N2 = 500
    def run_cc_ensemble(V_lo, V_hi, Wb_lo, Wb_hi, Wm_lo, Wm_hi, label):
        dPs, pDs, pHs, ALKs = np.empty(N2), np.empty(N2), np.empty(N2), np.empty(N2)
        dts = rng_cc.uniform(3.5, 4.5, N2)
        Vs  = rng_cc.uniform(V_lo, V_hi, N2) * 1e12
        Wbs = rng_cc.uniform(Wb_lo, Wb_hi, N2) * 1e12
        if Wm_lo > 0.0 and Wm_hi / Wm_lo > 2.0:
            Wms = np.exp(rng_cc.uniform(math.log(Wm_lo), math.log(Wm_hi), N2))
        else:
            Wms = rng_cc.uniform(Wm_lo, Wm_hi, N2)
        gams  = rng_cc.uniform(0.05, 0.45, N2)
        Ebs   = rng_cc.uniform(40e3, 110e3, N2)
        fices = rng_cc.uniform(0.10, 0.30, N2)
        Js    = np.exp(rng_cc.uniform(math.log(0.6e16), math.log(2.0e16), N2))
        Pbgs  = rng_cc.uniform(0.75, 0.90, N2)
        for i in range(N2):
            dPs[i], pDs[i], pHs[i], ALKs[i], _ = run_snowball_ode(
                dts[i], Vs[i], Wbs[i], Wms[i], gams[i], Ebs[i], fices[i], Js[i], 1.7, Pbgs[i], "exact"
            )
        qd = np.percentile(dPs, [5, 50, 95])
        qp = np.percentile(pDs, [5, 50, 95])
        print(f"  {label:36s} | dP=[{qd[0]:.3f}, {qd[1]:.3f}, {qd[2]:.3f}] (max {dPs.max():.3f}) | "
              f"pDal=[{qp[0]:.3f}, {qp[1]:.3f}, {qp[2]:.3f}] | med pH={np.median(pHs):.2f}, ALK={np.median(ALKs):.1f}")
        return dPs, pDs

    print(f"\nMarinoan 4.0 +/- 0.5 Myr Carbon-Cycle MC Ensembles (N={N2}):")
    cc_core_dP, cc_core_pD = run_cc_ensemble(6.5, 10.5, 0.45, 1.60, 1.0, 1.0, "Core V=[6.5,10.5], modern W_sea")
    cc_enh_dP,  cc_enh_pD  = run_cc_ensemble(6.5, 10.5, 0.45, 1.60, 1.0, 5.0, "Core V=[6.5,10.5], W_sea 1-5x")
    cc_zero_dP, cc_zero_pD = run_cc_ensemble(6.5, 10.5, 0.45, 0.45, 0.0, 0.0, "Zero-weathering cap (V=[6.5,10.5])")
    cc_wide_dP, cc_wide_pD = run_cc_ensemble(5.0, 15.0, 0.45, 1.60, 0.0, 10.0,"Wide V=[5,15], W_sea 0-10x")
    dts_iso = rng_cc.uniform(3.5, 4.5, N2)
    Vs_iso  = rng_cc.uniform(6.5, 10.5, N2) * 1e12
    Pbg_iso = rng_cc.uniform(0.75, 0.90, N2)
    cc_iso_dP = (0.75 * Vs_iso * dts_iso * 1.0e6) / N_CO2_BAR
    cc_iso_pD = pDalton_from_dP(cc_iso_dP, Pbg_iso)
    qdi, qpi = np.percentile(cc_iso_dP, [5, 50, 95]), np.percentile(cc_iso_pD, [5, 50, 95])
    print(f"  {'Isolated atm (75% subaerial, no oc)':36s} | dP=[{qdi[0]:.3f}, {qdi[1]:.3f}, {qdi[2]:.3f}] (max {cc_iso_dP.max():.3f}) | "
          f"pDal=[{qpi[0]:.3f}, {qpi[1]:.3f}, {qpi[2]:.3f}]")
    assert 0.11 < float(np.median(cc_core_dP)) < 0.15
    assert float(np.median(cc_enh_dP)) < float(np.median(cc_core_dP)) < float(np.median(cc_zero_dP)) < float(np.median(cc_iso_dP))

    print("\nSturtian Tripartite Carbon-Cycle Checks (56 Myr vs Minsky 2026 cycles):")
    st_cases = [
        ("H1a: 56Myr V=8.5, W=0.45 (1x KT17)",    dict(dt_Myr=56.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=1.0)),
        ("H1b: 56Myr V=8.5, W=1.60 (1x LeHir)",   dict(dt_Myr=56.0, V_C=8.5e12, W_sea_base=1.60e12, W_mult=1.0)),
        ("H2a: 56Myr V=8.5, W=12x KT17 (g=0.27)", dict(dt_Myr=56.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=12.0, gamma=0.27)),
        ("H2b: 56Myr V=8.5, W=25x KT17 (g=0.0)",  dict(dt_Myr=56.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=25.0, gamma=0.0)),
        ("H2c: 56Myr V=8.5, W=30x KT17 (g=0.0)",  dict(dt_Myr=56.0, V_C=8.5e12, W_sea_base=0.45e12, W_mult=30.0, gamma=0.0)),
        ("H2d: 56Myr Dutk24 low V=2.5, W=1x",     dict(dt_Myr=56.0, V_C=2.5e12, W_sea_base=0.45e12, W_mult=1.0)),
        ("H3a: Minsky26 1.8Myr cycle, W=0.45",    dict(dt_Myr=1.8,  V_C=8.5e12, W_sea_base=0.45e12, W_mult=1.0)),
        ("H3b: Minsky26 4.6Myr cycle, W=0.45",    dict(dt_Myr=4.6,  V_C=8.5e12, W_sea_base=0.45e12, W_mult=1.0)),
        ("H3c: Minsky26 4.6Myr cycle, W=1.60",    dict(dt_Myr=4.6,  V_C=8.5e12, W_sea_base=1.60e12, W_mult=1.0)),
    ]
    st_res = {}
    for tag, kw in st_cases:
        dp, pd, ph, alk, _ = run_snowball_ode(**kw)
        st_res[tag[:3]] = dp
        print(f"  {tag:40s} -> dP={dp:.3f} bar, pDal={pd:.3f} bar, pH={ph:.2f}, ALK={alk:.1f} mmol eq kg^-1")
    assert st_res["H1a"] > 1.5 and st_res["H1b"] > 1.2 and st_res["H3b"] < 0.22
    assert 0.25 < st_res["H2a"] < 0.40 and 0.35 < st_res["H2d"] < 0.50

    # -------------------------------------------------------------------------
    # SECTION 5: EXACT DELTA-17O PHOTOCHEMICAL LOWER-BOUND THEOREM & INVERSION
    # -------------------------------------------------------------------------
    print("\n--- SECTION 5: EXACT DELTA-17O PHOTOCHEMICAL LOWER-BOUND THEOREM & INVERSION ---")
    rng_d17 = np.random.default_rng(20261175)
    d17_mod = d17O_O2(375e-6, PO2_MOD, 0.0022, TAU_MOD)
    d17_g19 = d17O_O2(0.1, 0.1, 0.0022, TAU_MOD)
    K_d17_max = PHI_INF * 0.0030 * TAU_MOD / PO2_MOD
    K_d17_mid = PHI_INF * 0.0026 * TAU_MOD / PO2_MOD
    print(f"Modern check: d17O_O2 = {d17_mod:.4f} per mil (lit: -0.34); Graham (2019) Fig. 11 (rho=1): {d17_g19:.3f} per mil")
    print(f"Exact analytical constant K_d17 = Phi_inf*gT*tau_mod/pO2_mod: {K_d17_mid:.1f} (gT=0.0026) / {K_d17_max:.1f} (gT=0.0030) per mil bar^-1")

    pco2_t = 10.0**rng_d17.uniform(-4.5, 0.5, 10000)
    po2_t  = 10.0**rng_d17.uniform(-3.0, -0.3, 10000)
    gT_t   = rng_d17.uniform(0.0022, 0.0030, 10000)
    fp_t   = 10.0**rng_d17.uniform(-2.0, 0.5, 10000)
    tau_t  = TAU_MOD * (po2_t / PO2_MOD) / fp_t
    mag_exact = -d17O_O2(pco2_t, po2_t, gT_t, tau_t)
    mag_upper = (PHI_INF * gT_t * TAU_MOD / PO2_MOD) * (pco2_t / fp_t)
    n_viol = int(np.sum(mag_exact >= mag_upper))
    print(f"Strict pO2-independent inequality check across 10,000 draws: violations = {n_viol} (max ratio exact/bound = {float(np.max(mag_exact/mag_upper)):.5f} < 1)")
    assert n_viol == 0 and abs(d17_mod - (-0.3334)) < 0.005
    assert abs(d17_g19 - (-26.073)) < 0.05 and abs(K_d17_max - 1222.0) < 1.0

    print("\nMarinoan Delta-17O Lower Bounds (Bao et al. 2024 global barites -1.3‰ & Svalbard -1.6‰):")
    for obs_lbl, d17_so4 in [("Global barite -1.3‰ (Bao 2024)", 1.3), ("Svalbard -1.6‰ (Hoffman 2017)", 1.6)]:
        for f_O2, f_prod in [(0.25, 0.50), (0.25, 1.00), (0.15, 0.50), (0.10, 0.50)]:
            p_cf = d17O_closed_form_lower_bound(d17_so4, f_prod, f_O2, gT_max=0.0030)
            p_ex10, _, pk10 = d17O_exact_pco2_bounds(d17_so4 / f_O2, 0.10 * PO2_MOD, f_prod, gT=0.0026)
            p_ex20, _, pk20 = d17O_exact_pco2_bounds(d17_so4 / f_O2, 0.20 * PO2_MOD, f_prod, gT=0.0026)
            s10 = f"{p_ex10:.4f}" if p_ex10 is not None else f"IMPOSS(pk={pk10:.1f})"
            s20 = f"{p_ex20:.4f}" if p_ex20 is not None else f"IMPOSS(pk={pk20:.1f})"
            print(f"  {obs_lbl:31s} f_O2={f_O2:.2f} f_prod={f_prod:.2f} -> closed-form > {p_cf:.4f} bar | exact(0.1/0.2 PAL): {s10} / {s20} bar")

    # -------------------------------------------------------------------------
    # SECTION 6: JOINT MARINOAN FEASIBILITY, PRIOR-SENSITIVE POSTERIOR & INVERSION
    # -------------------------------------------------------------------------
    print("\n--- SECTION 6: JOINT MARINOAN (4 MYR) FEASIBILITY & PRIOR SENSITIVITY ---")
    PD_D17_LO = 0.005
    PD_BOR_HI = 0.090  # Kasemann et al. (2005) upper limit (cited in Graham et al. 2019)

    feas_core, feas_enh, feas_zero, feas_iso = {}, {}, {}, {}
    def print_feas_block(title, specs):
        print(f"\n  [{title}]")
        print(f"  {'Route':21s} | {'CoreW1x':>8s} {'Enh1-5x':>8s} {'ZeroW':>7s} {'Wide':>7s} {'IsoAtm':>7s} | {'Core+d17':>8s} {'Core+Bor':>8s}")
        for name, *_ in specs:
            dP_m, pD_m = mc_Ma_str[name]
            v = np.isfinite(dP_m)
            dp_v, pd_v = dP_m[v][:, None], pD_m[v][:, None]
            fv = float(np.mean(v))
            pc  = float(np.mean(dp_v <= cc_core_dP[None, :])) * fv
            pe  = float(np.mean(dp_v <= cc_enh_dP[None, :]))  * fv
            pz  = float(np.mean(dp_v <= cc_zero_dP[None, :])) * fv
            pw  = float(np.mean(dp_v <= cc_wide_dP[None, :])) * fv
            pi  = float(np.mean(dp_v <= cc_iso_dP[None, :]))  * fv
            pcd = float(np.mean((dp_v <= cc_core_dP[None, :]) & (pd_v >= PD_D17_LO))) * fv
            pcb = float(np.mean((dp_v <= cc_core_dP[None, :]) & (pd_v >= PD_D17_LO) & (pd_v <= PD_BOR_HI))) * fv
            feas_core[name], feas_enh[name], feas_zero[name], feas_iso[name] = pc, pe, pz, pi
            print(f"  {name:21s} | {100*pc:7.1f}% {100*pe:7.1f}% {100*pz:6.1f}% {100*pw:6.1f}% {100*pi:6.1f}% | {100*pcd:7.1f}% {100*pcb:7.1f}%")

    print_feas_block("Part A: Primary Snow-Retained Hard-Snowball Routes", primary_regimes)
    print_feas_block("Part B: Hypothetical Globally Snow-Free Sensitivity Cases (Uniform alpha=0.60)", hyp_bare_regimes)

    # Assertions reflecting the corrected snow-retained physics
    assert feas_core["R1a-C1_Snow"] == 0.0 and feas_core["R1a-C3_Snow+MP"] < 0.005
    assert feas_core["R2a_Snow+Yan25_C1"] < 0.01 and feas_core["R3a_Snow+Belt_C1"] < 0.03
    assert 0.12 < feas_core["R2b_Snow+Yan25_C3"] < 0.23 and 0.03 < feas_enh["R2b_Snow+Yan25_C3"] < 0.09
    assert 0.25 < feas_core["R3b_Snow+Belt_C3"] < 0.40 and feas_zero["R3b_Snow+Belt_C3"] > 0.78
    assert feas_core["H2b_HypBare+Yan_C3"] > 0.90  # hypothetical snow-free upper sensitivity

    # Comprehensive Prior-Dependent Joint Marinoan Posterior Sensitivity Table
    # Primary block: Snow-Retained Baseline (254.5-258.7 K) with sourced forcing benchmarks
    rng_jp = np.random.default_rng(20261176)
    N_joint = 20000
    idx1 = rng_jp.integers(0, N1, N_joint)
    idx2 = rng_jp.integers(0, N2, N_joint)
    Tm_50 = rng_jp.choice([273.15, 265.45], N_joint)
    Tm_c1 = np.full(N_joint, 273.15)
    Tm_c3 = np.full(N_joint, 265.45)
    u_j   = rng_jp.uniform(0.0, 1.0, N_joint)
    tri16 = rng_jp.triangular(0.0, 0.0, dF_belt_TH25_Ma, N_joint)
    tri21 = rng_jp.triangular(0.0, 0.0, dF_belt_TH25_Ma + 5.0, N_joint)

    def eval_joint_prior(label, dF_arr, Tm_arr, Teq_arr, Lam_arr, kcia_arr, cc_arr, use_bor=False):
        Ft = F100_mc[idx1] + Lam_arr[idx1] * (Tm_arr - Teq_arr[idx1] + dTO3_mc[idx1]) - dF_sol_Ma - dF_arr
        dp_j = inv_F_snowball_vec(Ft, Pbg_mc[idx1], fcold_mc[idx1], wclr_mc[idx1], S_MARIN, swatt_mc[idx1], kcia_arr[idx1])
        pd_j = pDalton_from_dP(dp_j, Pbg_mc[idx1])
        m = np.isfinite(dp_j) & (dp_j <= cc_arr[idx2]) & (pd_j >= PD_D17_LO)
        if use_bor:
            m = m & (pd_j <= PD_BOR_HI)
        qd = np.percentile(dp_j[m], [5, 16, 50, 84, 95])
        qp = np.percentile(pd_j[m], [5, 50, 95])
        dex = math.log10(qd[4] / qd[0])
        print(f"  {label:48s} | acc={100*np.mean(m):4.1f}% (n={int(np.sum(m)):5d}) | "
              f"dP={qd[2]:.3f} [{qd[0]:.3f}, {qd[4]:.3f}] (dex={dex:.2f}) | pDal={qp[1]:.3f} [{qp[0]:.3f}, {qp[2]:.3f}]")
        return qd, qp, float(np.mean(m))

    print(f"\nPrior-Dependent Joint Marinoan Terminal CO2 Posterior Sensitivity (N_joint={N_joint}):")
    print("  [Part A: Primary Snow-Retained Baseline (Hu CAM3 + 4-GCM Cloud Spread, 254.5-258.7 K)]")
    q_s12, _, a_s12 = eval_joint_prior("Snow | U(0, 12.5) C1/C3 | Core+d17 (Yan25)",     12.50 * u_j,                        Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    q_s16, _, a_s16 = eval_joint_prior("Snow | U(0, 16.1) C1/C3 | Core+d17 (TH25 ref)",  dF_belt_TH25_Ma * u_j,              Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    q_s21, _, a_s21 = eval_joint_prior("Snow | U(0, 21.1) C1/C3 | Core+d17 (+orbit)",    (dF_belt_TH25_Ma + 5.0) * u_j,      Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    q_s30, _, a_s30 = eval_joint_prior("Snow | U(0, 30.0) C1/C3 | Core+d17 (wide sens)",  30.00 * u_j,                        Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("Snow | CalLam U(0,16.1) | Core+d17",                               dF_belt_TH25_Ma * u_j,              Tm_50, Teq_snow_mc, Lam_cal, ones_N1,  cc_core_dP)
    eval_joint_prior("Snow | U(-6.6,16.1) C1/C3| Core+d17",                              dF_bright_ice_Ma + (dF_belt_TH25_Ma - dF_bright_ice_Ma) * u_j, Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("Snow | Tri(0,0,16.1)    | Core+d17",                               tri16,                              Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("Snow | Tri(0,0,21.1)    | Core+d17",                               tri21,                              Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("Snow | U(0, 16.1) C1-onl| Core+d17",                               dF_belt_TH25_Ma * u_j,              Tm_c1, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("Snow | U(0, 16.1) C3-onl| Core+d17",                               dF_belt_TH25_Ma * u_j,              Tm_c3, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("Snow | U(0, 21.1) C3-onl| Core+d17",                               (dF_belt_TH25_Ma + 5.0) * u_j,      Tm_c3, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("Snow | U(0, 16.1) C1/C3 | Enh1-5x+d17",                            dF_belt_TH25_Ma * u_j,              Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_enh_dP)
    eval_joint_prior("Snow | U(0, 21.1) C1/C3 | Enh1-5x+d17",                            (dF_belt_TH25_Ma + 5.0) * u_j,      Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_enh_dP)
    eval_joint_prior("Snow | U(0, 30.0) C1/C3 | Enh1-5x+d17",                            30.00 * u_j,                        Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_enh_dP)
    eval_joint_prior("Snow | U(0, 16.1) C1/C3 | ZeroW+d17",                              dF_belt_TH25_Ma * u_j,              Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_zero_dP)
    eval_joint_prior("Snow | U(0, 21.1) C1/C3 | ZeroW+d17",                              (dF_belt_TH25_Ma + 5.0) * u_j,      Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_zero_dP)
    eval_joint_prior("Snow | U(0, 16.1) C1/C3 | IsoAtm+d17",                             dF_belt_TH25_Ma * u_j,              Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_iso_dP)
    eval_joint_prior("Snow | U(0, 21.1) C1/C3 | IsoAtm+d17",                             (dF_belt_TH25_Ma + 5.0) * u_j,      Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_iso_dP)
    eval_joint_prior("Snow | U(0, 16.1) C1/C3 | Core+d17+Bor",                           dF_belt_TH25_Ma * u_j,              Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP, use_bor=True)
    eval_joint_prior("Snow | U(0, 21.1) C1/C3 | Core+d17+Bor",                           (dF_belt_TH25_Ma + 5.0) * u_j,      Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP, use_bor=True)
    eval_joint_prior("Snow | U(0, 30.0) C1/C3 | Core+d17+Bor",                           30.00 * u_j,                        Tm_50, Teq_snow_mc, Lam_str, kcia_str, cc_core_dP, use_bor=True)

    print("  [Part B: Hypothetical Globally Snow-Free Sensitivity (Uniform alpha=0.60, 263.4-267.6 K)]")
    q_h12, _, _ = eval_joint_prior("HypBare | U(0, 12.5) C1/C3 | Core+d17",              12.50 * u_j,                        Tm_50, Teq_bare_mc, Lam_str, kcia_str, cc_core_dP)
    q_h16, _, _ = eval_joint_prior("HypBare | U(0, 16.1) C1/C3 | Core+d17",              dF_belt_TH25_Ma * u_j,              Tm_50, Teq_bare_mc, Lam_str, kcia_str, cc_core_dP)
    eval_joint_prior("HypBare | U(0, 12.5) C1/C3 | Enh1-5x+d17",                         12.50 * u_j,                        Tm_50, Teq_bare_mc, Lam_str, kcia_str, cc_enh_dP)
    eval_joint_prior("HypBare | U(0, 16.1) C1/C3 | Enh1-5x+d17",                         dF_belt_TH25_Ma * u_j,              Tm_50, Teq_bare_mc, Lam_str, kcia_str, cc_enh_dP)
    assert q_s12[2] > q_s16[2] > q_s21[2] > q_s30[2]
    assert a_s12 < a_s16 < a_s21 < a_s30 and a_s16 < 0.12
    assert q_s16[2] > q_h16[2]

    # Inversion for minimum required pre-melt radiative enhancement Delta F_req [W m^-2] (Structural Lam + k_CIA)
    print("\nInversion — Minimum Pre-Melt Radiative Enhancement Delta F_req [W m^-2] (4-Myr Marinoan, Structural Lam+CIA):")
    for base_lbl, Teq_arr in [
        ("Primary: vs Interactive Snow+Cont (Hu CAM3 256.5 + 4-GCM spread)", Teq_snow_mc),
        ("Hypothetical Sensitivity: vs Uniform Bare-Ice alpha=0.60 (Hoffman Fig. 8A)", Teq_bare_mc),
    ]:
        print(f"  === {base_lbl} ===")
        for cc_lbl, cc_arr in [
            ("Core modern W_sea (V=6.5-10.5)",   cc_core_dP),
            ("Enhanced 1-5x W_sea (V=6.5-10.5)", cc_enh_dP),
            ("Zero-weathering cap (V=6.5-10.5)", cc_zero_dP),
            ("Isolated atm (75% subaerial)",     cc_iso_dP),
        ]:
            dF1_list, dF3_list = [], []
            for i in range(500):
                F_c1 = F100_mc[i] + Lam_str[i] * (273.15 - Teq_arr[i] + dTO3_mc[i]) - dF_sol_Ma
                F_c3 = F100_mc[i] + Lam_str[i] * (265.45 - Teq_arr[i] + dTO3_mc[i]) - dF_sol_Ma
                F_av = F_snowball(cc_arr, Pbg_mc[i], f_cold=fcold_mc[i], w_clr=wclr_mc[i], include_sw=True,
                                  a_s=0.60, S=S_MARIN, sw_atten=swatt_mc[i], k_cia=kcia_str[i])
                dF1_list.append(F_c1 - F_av)
                dF3_list.append(F_c3 - F_av)
            dF1 = np.concatenate(dF1_list)
            dF3 = np.concatenate(dF3_list)
            q1 = np.percentile(dF1, [5, 50, 95])
            q3 = np.percentile(dF3, [5, 50, 95])
            print(f"    {cc_lbl:34s}: C1 dF_req={q1[1]:+5.1f} [{q1[0]:+5.1f},{q1[2]:+5.1f}] W/m2 (d_ap={q1[1]/(S_MARIN/4):.3f}) | "
                  f"C3 dF_req={q3[1]:+5.1f} [{q3[0]:+5.1f},{q3[2]:+5.1f}] W/m2 (P<=0: {100*np.mean(dF3<=0):4.1f}%)")
            if "Core modern" in cc_lbl and "Interactive Snow" in base_lbl:
                assert 25.0 < q1[1] < 32.0 and 13.0 < q3[1] < 19.0
            if "Core modern" in cc_lbl and "Uniform Bare-Ice" in base_lbl:
                assert 12.0 < q1[1] < 17.0 and 0.0 < q3[1] < 5.0

    print("\n" + "=" * 96)
    print(f"ALL ASSERTIONS PASSED. Total runtime: {time.time() - T_START:.2f} s")
    print("=" * 96)


if __name__ == "__main__":
    main()
