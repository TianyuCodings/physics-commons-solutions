#!/usr/bin/env python3
"""
Standalone offline verification script for Physics Commons problem PC-95 (PC-000095):
"Unexplained tracking residuals in historical Earth gravity assists"

Dependencies: Python 3 stdlib, numpy, scipy (ZERO network calls, ZERO external file reads).
Runtime: < 15 seconds.

Reproduces and asserts every quantitative result in SOLUTION.md across three pillars:
  Pillar 1: Exact GR Killing energy conservation (Kerr & 1PN ODE integration), line-by-line
            mathematical/numerical audit of Biswas (2024, arXiv:2411.12053), exact dimensional
            audit of Mirza (2019, MNRAS 489, 3232 / arXiv:1909.08083) Eq. (15) (K = 4*pi*B_0^2*R,
            dimension L^-1 inverse length) plus verbatim Table I reproduction and published
            altitude-reduction evaluation, and 15-flyby (1990-2024) multi-model benchmark
            including out-of-sample falsification by Solar Orbiter (2021).
  Pillar 2: Analytical and numerical resolution of the Jouannic et al. (2015, ISSFD) direct-SRP
            fixed-SOI-boundary perigee-speed artifact on Galileo I, Galileo II, and NEAR.
  Pillar 3: Untested screening hypothesis & multi-mission thermodynamic feasibility study via
            32x64 Gauss-Legendre spherical-cap Earth albedo & IR radiative integration across
            all 15 characterized Earth flybys (1990-2024), BepiColombo Venus-2 (2021), and
            5 unanalyzed Earth flybys (2015-2026); corrected in-sample statistical suite with
            all 5 repeat Earth passes (Galileo II, Rosetta II/III, EPOXI II/III) excluded from
            first-pass subsets (10 first-pass flybys: 4/4 vs 0/6, Fisher p = 1/210); explicit
            documentation of proxy limits (Rosetta III attitude mismatch vs Hoffmann & Budnik
            2026; OSIRIS-REx & JUICE Earth-2 fluence-only exceedance) and the explicit
            3-condition screening rule used for predictions.

Data provenance (all directly opened and verified):
  - Spacecraft closest-approach ICRF state vectors (r, v) and central-body-to-Sun ICRF vectors
    (r_sun) from official NASA/JPL Horizons reconstructed trajectories
    (https://ssd.jpl.nasa.gov/api/horizons.api).
  - NEAR pre-perigee state vector at 1998-Jan-23 07:00:00 CT verbatim from Iorio (2009,
    arXiv:0811.3924, Table 1).
  - Mirza (2019, arXiv:1909.08083) Eq. (15) & Table I verbatim from the arXiv LaTeX e-print
    and PDF.
  - Observed flyby residuals (dV_inf, sigma, dV_p) and spacecraft masses/areas from Anderson,
    Campbell & Nieto (2007, arXiv:astro-ph/0608087), Anderson et al. (2008, PRL 100, 091102),
    Jouannic, Noomen & van den IJssel (2015, ISSFD, TU Delft), Acedo (2017, arXiv:1701.05735),
    and Hoffmann & Budnik (2026, ISSFD / arXiv:2609.23482, Table 1 & Sec. II/VI/VII, which
    also cite Thompson et al. 2014, De Filippis et al. 2025, and Syndercombe et al. 2025).
  - ESA official mission factsheets for BepiColombo (4100 kg), Solar Orbiter (1800 kg),
    and JUICE (~6000 kg wet mass).
  - Daily total sunspot numbers (V2.0) from WDC-SILSO, Royal Observatory of Belgium
    (https://www.sidc.be/SILSO/DATA/SN_d_tot_V2.0.txt).
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.stats import fisher_exact, mannwhitneyu, spearmanr

# ==============================================================================
# PHYSICAL & ASTRONOMICAL CONSTANTS (SI & km-s)
# ==============================================================================
MU_E = 398600.4415       # Earth GM [km^3/s^2] (Anderson+07, Biswas 2024)
RE_E = 6378.1363         # Earth equatorial reference radius [km] (Anderson+07)
J2_E = 1.08262668e-3     # Earth zonal harmonic J2 (EGM96 / Acedo 2017)
OMEGA_E = 7.292115e-5    # Earth sidereal rotation rate [rad/s]
OMEGA_BIS = 2.0 * math.pi / 86400.0  # Solar-day rate used in Biswas (2024)
MOI_EARTH = 0.3307       # Actual Earth normalized polar moment of inertia C/(M R^2)
MOI_SOLID = 0.4          # Uniform solid-sphere value 2/5 used in Biswas (2024)

MU_V = 324858.592        # Venus GM [km^3/s^2]
RE_V = 6051.8            # Venus mean radius [km]

C_MS = 299792458.0       # Speed of light [m/s]
C_KM = C_MS / 1000.0     # Speed of light [km/s]
S0 = 1361.0              # Total solar irradiance at 1 AU [W/m^2]
AU_KM = 149597870.7      # Astronomical unit [km] (IAU 2012)
R_SUN_KM = 695700.0      # Nominal solar radius [km] (IAU 2015)
P_SUN = S0 / C_MS        # Solar radiation pressure at 1 AU [N/m^2]

SIGMA_SB = 5.670374419e-8  # Stefan-Boltzmann constant [W/(m^2 K^4)]
R_GAS = 8.314462618        # Molar gas constant [J/(mol K)]
M_H2O = 0.01801528         # Molar mass of H2O [kg/mol]
L_SUB = 2.834e6            # Latent heat of sublimation of water ice [J/kg]
T_TRIP = 273.16            # Water triple-point temperature [K]
P_TRIP = 611.657           # Water triple-point vapor pressure [Pa]

K_AND = 2.0 * OMEGA_E * RE_E / C_KM  # 3.10297e-6 (3.099e-6 with R_mean=6371 km)
K_AND_PAPER = 3.099e-6               # Anderson et al. (2008) PRL stated constant

# ==============================================================================
# EMBEDDED OFFICIAL NASA/JPL HORIZONS ICRF CLOSEST-APPROACH STATE VECTORS
# (Geocentric ICRF for Earth flybys; Venus-centric ICRF for BepiColombo Venus-2)
# Units: r [km], v [km/s], r_sun [km] (central body -> Sun vector at epoch)
# ==============================================================================
HORIZONS_STATES = {
    'Galileo I'     : {'cmd': '-77',  'epoch': '1990-Dec-08 20:36:00.0000', 'r': [5119.813997, -4347.565301, 2963.942862],   'v': [-5.32196269, -11.18853848, -5.93050390], 'r_sun': [-34088499.00, -131524525.31, -57026638.04]},
    'Galileo II'    : {'cmd': '-77',  'epoch': '1992-Dec-08 15:10:00.0000', 'r': [3038.257830, -4748.748091, -3584.561730],  'v': [-12.62359897, -3.47254014, -5.17007201], 'r_sun': [-33408806.49, -131658709.00, -57083482.64]},
    'NEAR'          : {'cmd': '-93',  'epoch': '1998-Jan-23 07:24:00.0000', 'r': [1042.012912, -5712.077054, 3747.429099],   'v': [-3.44582062, -7.17594807, -9.94597231],  'r_sun': [80440204.85, -113156544.36, -49059702.21]},
    'Cassini'       : {'cmd': '-82',  'epoch': '1999-Aug-18 03:29:00.0000', 'r': [-2954.937932, -6323.796645, -2923.919839], 'v': [17.94358178, -5.50333648, -3.08117078],  'r_sun': [-123730811.70, 80124135.90, 34738865.45]},
    'Rosetta I'     : {'cmd': '-226', 'epoch': '2005-Mar-04 22:10:00.0000', 'r': [7170.629101, 3041.829659, 2963.124755],    'v': [5.13873919, -7.82233480, -4.79479285],   'r_sun': [142886150.26, -36683104.52, -15904051.35]},
    'MESSENGER'     : {'cmd': '-236', 'epoch': '2005-Aug-02 19:14:00.0000', 'r': [5831.410472, -1195.490416, 6364.933790],   'v': [-2.20698877, -10.15179646, -0.00703977], 'r_sun': [-98599092.52, 105903876.12, 45913878.27]},
    'Rosetta II'    : {'cmd': '-226', 'epoch': '2007-Nov-13 20:58:00.0000', 'r': [2837.186532, -4085.042354, -10570.065381], 'v': [-9.65230499, -7.88141343, 0.77988097],   'r_sun': [-93177463.33, -105538340.10, -45754347.03]},
    'EPOXI I'       : {'cmd': '-140', 'epoch': '2007-Dec-31 19:30:00.0000', 'r': [-19017.054482, 8473.867747, -6937.158686], 'v': [-3.03238091, -6.18616603, 0.86704446],   'r_sun': [24599423.41, -133060389.35, -57686237.07]},
    'EPOXI II'      : {'cmd': '-140', 'epoch': '2008-Dec-29 21:41:00.0000', 'r': [8337.062414, -31421.689246, -37762.178698],'v': [0.64041215, -3.96498227, 3.44151020],   'r_sun': [21586724.32, -133508085.68, -57879961.45]},
    'Rosetta III'   : {'cmd': '-226', 'epoch': '2009-Nov-13 07:47:00.0000', 'r': [1032.912812, -8720.110811, -1180.056358],  'v': [-12.06718911, -2.33908065, 5.18242434],  'r_sun': [-93309546.02, -105451110.35, -45715935.77]},
    'EPOXI III'     : {'cmd': '-140', 'epoch': '2010-Jun-27 22:05:00.0000', 'r': [-13149.297075, -19435.850917, -28423.802366],'v':[0.62767558, 4.55736794, -3.41155934],   'r_sun': [-15887856.74, 138760602.71, 60156347.22]},
    'Juno'          : {'cmd': '-61',  'epoch': '2013-Oct-09 19:23:00.0000', 'r': [5698.654831, -1420.665470, -3700.790963],  'v': [8.03028594, 10.36038570, 7.13842581],    'r_sun': [-143272776.82, -38870647.93, -16850606.31]},
    'BepiColombo'   : {'cmd': '-121', 'epoch': '2020-Apr-10 04:26:00.0000', 'r': [-3794.300181, -17561.040494, -6376.052576],'v': [-7.31748527, 1.87842506, -0.78201366],   'r_sun': [140394513.08, 48144322.76, 20870377.89]},
    'SolarOrbiter'  : {'cmd': '-144', 'epoch': '2021-Nov-27 04:32:00.0000', 'r': [-2773.633643, 5096.943181, 3615.439199],   'v': [13.57335609, 4.58788222, 4.87987591],    'r_sun': [-62757694.79, -122593442.71, -53142998.77]},
    'JUICE I'       : {'cmd': '-28',  'epoch': '2024-Aug-20 21:57:00.0000', 'r': [-2187.033317, 11849.872477, 5415.788947],  'v': [-8.29582045, -1.55083601, -0.12948091],  'r_sun': [-128368252.05, 73545824.66, 31881726.54]},
    # Accelerometer-confirmed Venus outgassing benchmark (De Filippis+25 as cited in Hoffmann & Budnik 2026)
    'Bepi Venus-2'  : {'cmd': '-121', 'epoch': '2021-Aug-10 13:53:00.0000', 'r': [6490.009030, -652.153193, 1035.954777],    'v': [0.55829279, 12.14170901, 3.82712300],    'r_sun': [73890382.38, 73810600.02, 28536249.05]},
    # 5 Unanalyzed / out-of-sample prediction Earth flybys
    'Hayabusa2'     : {'cmd': '-37',  'epoch': '2015-Dec-03 10:09:00.0000', 'r': [5370.125231, 7252.241870, 3034.755242],    'v': [-1.09555365, 4.40827683, -8.61208992],   'r_sun': [-48760511.48, -127696296.94, -55357537.52]},
    'OSIRIS-REx'    : {'cmd': '-64',  'epoch': '2017-Sep-22 16:53:00.0000', 'r': [-6125.649804, 1464.095713, -22735.570348], 'v': [-8.18834976, -0.99876703, 2.13091582],   'r_sun': [-150132320.09, 884316.24, 384501.22]},
    'Lucy I'        : {'cmd': '-49',  'epoch': '2022-Oct-16 11:06:00.0000', 'r': [6022.114951, -2718.728190, -1332.748910],  'v': [5.66674196, 9.86134506, 4.17066450],     'r_sun': [-137530398.05, -52927882.21, -22942601.05]},
    'Lucy II'       : {'cmd': '-49',  'epoch': '2024-Dec-13 04:17:00.0000', 'r': [5196.766435, 1971.835248, 3803.126933],    'v': [-7.10916138, 13.09714765, 3.15479570],   'r_sun': [-22267852.44, -133565199.91, -57898192.85]},
    'JUICE Earth-2' : {'cmd': '-28',  'epoch': '2026-Sep-28 11:46:00.0000', 'r': [-739.991818, -13888.502783, -5669.494420], 'v': [-13.09523943, 0.75702570, 0.38600217],   'r_sun': [-149330120.85, -11996040.39, -5198687.83]},
}

# Published observations for the 15 characterized Earth flybys (1990-2024)
# Fields: (name, dv_inf [mm/s], sig_dv_inf [mm/s], dv_p [mm/s], mass [kg], A_cold [m^2 or None], sn_v2, is_repeat, is_contam)
# Note on is_repeat: True for ALL repeat Earth flybys of a spacecraft that previously passed Earth:
#   Galileo II (-77), Rosetta II (-226), Rosetta III (-226), EPOXI II (-140), and EPOXI III (-140).
#   This yields exactly 10 first-pass Earth flybys (4 positive vs 6 non-positive).
EARTH_CATALOG = [
    ('Galileo I',    +3.92, 0.03, +2.56,   2497.10, 4.52, 269, False, False),
    ('Galileo II',   -4.60, 1.00, -2.90,   2497.10, None,  93, True,  True),   # 2nd Galileo Earth pass + drag at 303 km
    ('NEAR',        +13.46, 0.01, +7.21,    730.40, 2.25,  56, False, False),  # aft deck 2.25 m^2 (+8.64 solar backs)
    ('Cassini',      -0.50, 0.50, -0.42,   4612.10, None,  58, False, True),   # 1st Earth pass; RCS thruster firings
    ('Rosetta I',    +1.80, 0.03, +0.655,  2895.21, 5.15,  13, False, False),  # -X face 2.0*2.575 = 5.15 m^2
    ('MESSENGER',    +0.02, 0.01, +0.0071, 1085.60, None, 115, False, False),
    ('Rosetta II',    0.00, 0.10,  0.00,   2895.21, None,   0, True,  False),  # 2nd Rosetta Earth pass
    ('EPOXI I',       0.00, 0.10,  0.00,    650.00, None,   0, False, False),  # 1st Deep Impact/EPOXI (-140) Earth pass
    ('EPOXI II',      0.00, 0.10,  0.00,    650.00, None,   0, True,  False),  # 2nd Deep Impact/EPOXI (-140) Earth pass
    ('Rosetta III',   0.00, 0.10,  0.00,   2895.21, None,  12, True,  False),  # 3rd Rosetta Earth pass
    ('EPOXI III',     0.00, 0.10,  0.00,    650.00, None,  11, True,  False),  # 3rd Deep Impact/EPOXI (-140) Earth pass (2010-06-27)
    ('Juno',          0.00, 0.10,  0.00,   3625.00, None, 106, False, False),
    ('BepiColombo',   0.00, 0.10,  0.00,   4100.00, None,   0, False, False),  # 1st Earth pass, distant (12,686 km)
    ('SolarOrbiter',  0.00, 0.10,  0.00,   1800.00, None,  41, False, False),
    ('JUICE I',      +0.60, 0.20, +0.10,   6000.00, 9.00, 217, False, False),  # Hoffmann & Budnik 2026 Table 1
]

# Verbatim Table I of Mirza (2019, MNRAS 489, 3232 / arXiv:1909.08083) for its 12 flybys (1990-2013):
# Fields: name -> (V_inf_tab [km/s], h_tab [km], phi_i_tab [deg], phi_o_tab [deg], Delta_tab, dVo_tab, dVp_tab [mm/s])
# Note: Mirza's Table I uses K = 3.1e-6 (actual V_inf) for rows 1-6, and a uniform K/10 = 3.1e-7 with
#       V_inf = 10.0 km/s for rows 7-12 (including low-altitude Juno at h = 561 km). On EPOXI III,
#       Mirza dropped the minus sign on cos(-63.88) - cos(-8.04) = -0.5499, printing +0.549 and +1.7 mm/s.
MIRZA_TABLE_I = {
    'Galileo I'  : (8.949,    960, -12.52, -34.15, +0.149,  +3.92,  +4.133),
    'Galileo II' : (8.877,    303, -34.26,  -4.87, -0.170,  -4.60,  -4.678),
    'NEAR'       : (6.851,    539, -20.76, -71.96, +0.626, +13.46, +13.295),
    'Cassini'    : (16.010,  1175, -12.92,  -4.99, -0.022,  -2.00,  -1.090),
    'Rosetta I'  : (3.863,   1955,  -2.81, -34.29, +0.172,  +1.80,  +2.058),
    'MESSENGER'  : (4.056,   2347, +31.44, -31.92, +0.005,  +0.02,  +0.062),
    'Rosetta II' : (10.000,  5301, -10.80, +18.60, +0.034,   0.00,  +0.100),
    'EPOXI I'    : (10.000, 15614,  -5.18, +16.90, +0.039,   0.00,  +0.120),
    'EPOXI II'   : (10.000, 43415, +17.03, +64.12, +0.519,   0.00,  +1.600),
    'Rosetta III': (10.000,  2480, +18.49, +24.37, +0.040,   0.00,  +0.120),
    'EPOXI III'  : (10.000, 30404, -63.88,  -8.04, +0.549,   0.00,  +1.700),
    'Juno'       : (10.000,   561, +14.17, +39.50, +0.197,   0.00,  +0.600),
}

# Unanalyzed Earth flybys (name, is_repeat) for out-of-sample screening predictions
UNANALYZED_FLYBYS = [
    ('Hayabusa2',     False),  # 2015-12-03, 1st Earth pass
    ('OSIRIS-REx',    False),  # 2017-09-22, 1st Earth pass
    ('Lucy I',        False),  # 2022-10-16, 1st Earth pass
    ('Lucy II',       True),   # 2024-12-13, 2nd Earth pass of Lucy (-49)
    ('JUICE Earth-2', True),   # 2026-09-28, 2nd Earth pass of JUICE (-28)
]


# ==============================================================================
# HELPER FUNCTIONS: OSCULATING ELEMENTS, J2 PROPAGATOR, SPHERICAL-CAP QUADRATURE
# ==============================================================================
def osculating_elements(r, v, mu=MU_E, R_body=RE_E):
    rm = float(np.linalg.norm(r))
    vm = float(np.linalg.norm(v))
    h_vec = np.cross(r, v)
    hmag = float(np.linalg.norm(h_vec))
    e_vec = np.cross(v, h_vec) / mu - r / rm
    e = float(np.linalg.norm(e_vec))
    a = -mu / (vm * vm - 2.0 * mu / rm)
    rp = -a * (e - 1.0)
    hp = rp - R_body
    v_inf = math.sqrt(-mu / a)
    v_p = math.sqrt(v_inf * v_inf + 2.0 * mu / rp)
    inc = math.degrees(math.acos(np.clip(h_vec[2] / hmag, -1.0, 1.0)))
    p_hat = e_vec / e
    phi_p = math.degrees(math.asin(np.clip(p_hat[2], -1.0, 1.0)))
    w_hat = h_vec / hmag
    q_hat = np.cross(w_hat, p_hat)
    cf = -1.0 / e
    sf = math.sqrt(max(0.0, 1.0 - 1.0 / (e * e)))
    v_out = cf * p_hat + sf * q_hat
    v_in = -(cf * p_hat - sf * q_hat)
    d_in = math.degrees(math.asin(np.clip(v_in[2], -1.0, 1.0)))
    d_out = math.degrees(math.asin(np.clip(v_out[2], -1.0, 1.0)))
    return {
        'rp': rp, 'hp': hp, 'e': e, 'a': a, 'v_inf': v_inf, 'v_p': v_p,
        'inc': inc, 'phi_p': phi_p, 'd_in': d_in, 'd_out': d_out, 'p_hat': p_hat,
    }


def prop_j2(r0, v0, t_half, dt, mu=MU_E, R=RE_E, J2=J2_E):
    def rhs(t, y):
        r = y[:3]
        v = y[3:]
        rm2 = float(np.dot(r, r))
        rm = math.sqrt(rm2)
        acc = -mu * r / (rm2 * rm)
        if J2 != 0.0:
            z2 = (r[2] * r[2]) / rm2
            fac = -1.5 * J2 * mu * (R * R) / (rm2 * rm2 * rm)
            acc = acc + fac * np.array([r[0] * (1.0 - 5.0 * z2),
                                        r[1] * (1.0 - 5.0 * z2),
                                        r[2] * (3.0 - 5.0 * z2)])
        return np.concatenate([v, acc])

    t_neg = np.arange(0.0, -t_half - 1e-6, -dt)
    t_pos = np.arange(0.0, +t_half + 1e-6, +dt)
    y0 = np.concatenate([r0, v0])
    sb = solve_ivp(rhs, [0.0, -t_half], y0, t_eval=t_neg, rtol=1e-11, atol=1e-11)
    sf = solve_ivp(rhs, [0.0, +t_half], y0, t_eval=t_pos, rtol=1e-11, atol=1e-11)
    ts = np.concatenate([sb.t[::-1][:-1], sf.t])
    rs = np.concatenate([sb.y[:3, ::-1][:, :-1], sf.y[:3]], axis=1).T
    vs = np.concatenate([sb.y[3:, ::-1][:, :-1], sf.y[3:]], axis=1).T
    return ts, rs, vs


# Precomputed 32x64 Gauss-Legendre spherical-cap quadrature nodes
_XB, _WB = np.polynomial.legendre.leggauss(32)
_PHI_G = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
_DPHI = 2.0 * np.pi / 64.0
_COS_P = np.cos(_PHI_G)
_SIN_P = np.sin(_PHI_G)


def cap_rad_quad(r_sc, r_sun, n_face, R_body, albedo, F_ir_surf):
    """High-precision 32x64 Gauss-Legendre integral of Lambertian albedo & uniform IR onto flat plate n_face."""
    rmag = float(np.linalg.norm(r_sc))
    r_hat = r_sc / rmag
    rsun_n = float(np.linalg.norm(r_sun))
    s_hat = r_sun / rsun_n
    S_loc = S0 * (AU_KM / rsun_n) ** 2
    tmp = np.array([1.0, 0.0, 0.0]) if abs(r_hat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(r_hat, tmp)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(r_hat, e1)
    mu_min = R_body / rmag
    mu_vals = 0.5 * (1.0 - mu_min) * _XB + 0.5 * (1.0 + mu_min)
    w_mu = 0.5 * (1.0 - mu_min) * _WB
    sin_b = np.sqrt(np.maximum(0.0, 1.0 - mu_vals ** 2))
    n_E = (sin_b[:, None, None] * (_COS_P[None, :, None] * e1[None, None, :]
                                   + _SIN_P[None, :, None] * e2[None, None, :])
           + mu_vals[:, None, None] * r_hat[None, None, :])
    d = r_sc[None, None, :] - R_body * n_E
    d2 = np.sum(d * d, axis=2)
    d_hat = d / np.sqrt(d2)[:, :, None]
    cos_e = np.sum(n_E * d_hat, axis=2)
    cos_inc = np.sum((-d_hat) * n_face[None, None, :], axis=2)
    cos_s = np.sum(n_E * s_hat[None, None, :], axis=2)
    geom = np.where((cos_e > 0.0) & (cos_inc > 0.0),
                    (R_body ** 2 / d2) * cos_e * cos_inc * (w_mu[:, None] * _DPHI) / np.pi,
                    0.0)
    I_alb = albedo * S_loc * float(np.sum(geom * np.maximum(0.0, cos_s)))
    I_ir = F_ir_surf * float(np.sum(geom))
    return I_alb, I_ir


# ==============================================================================
# PILLAR 1: GR CONSERVATION, BISWAS (2024) & MIRZA (2019) AUDITS, 15-FLYBY BENCHMARK
# ==============================================================================
def run_pillar_1():
    print("=" * 108)
    print("PILLAR 1: GR CONSERVATION THEOREM, BISWAS (2024) & MIRZA (2019) AUDITS, 15-FLYBY BENCHMARK")
    print("=" * 108)

    # 1A. Biswas (2024, arXiv:2411.12053) eigenvalue truncation & determinant audit
    GM_SI = MU_E * 1e9
    RE_SI = RE_E * 1e3
    j_solid = MOI_SOLID * OMEGA_BIS * RE_SI ** 2
    j_real = MOI_EARTH * OMEGA_E * RE_SI ** 2

    print("\n[1A] Biswas (2024, arXiv:2411.12053) Eqs. (19)-(25) Eigenvalue Truncation & Eq. (30) Audit:")
    biswas_ratios = {}
    for name, hp_km, lat_deg in [("NEAR", 532.5, 32.96), ("Galileo I", 956.1, 25.27), ("Rosetta I", 1954.3, 20.18)]:
        r = RE_SI + hp_km * 1e3
        theta = math.radians(90.0 - lat_deg)
        b = 2.0 * GM_SI / (C_MS ** 2 * r)
        A_s = 2.0 * GM_SI * j_solid / (C_MS ** 3 * r ** 2) * math.sin(theta)
        A_r = 2.0 * GM_SI * j_real / (C_MS ** 3 * r ** 2) * math.sin(theta)
        exact_shift_s = (A_s ** 2) / (b + math.sqrt(b ** 2 - A_s ** 2))
        exact_shift_r = (A_r ** 2) / (b + math.sqrt(b ** 2 - A_r ** 2))
        ratio_s = A_s / exact_shift_s
        ratio_r = A_r / exact_shift_r
        det_err_s = (2.0 * b * A_s + 2.0 * A_s ** 2) * (1.0 + b) ** 2
        biswas_ratios[name] = (ratio_s, ratio_r)
        print(f"  {name:10s}: b={b:.4e}, A(solid)={A_s:.4e}, exact A^2/(2b)={exact_shift_s:.4e} | "
              f"Spurious O(A)/exact = {ratio_s:.3e}x (solid) / {ratio_r:.3e}x (real Earth MoI) | "
              f"det error = +{det_err_s:.3e}")
    assert biswas_ratios["NEAR"][0] > 4.1e6 and biswas_ratios["NEAR"][1] > 5.0e6

    # 1B. Frobenius twist norm check on Biswas Eq. (7) Lense-Thirring metric
    r_n = RE_SI + 532.5e3
    lat_n = math.radians(32.96)
    x0, y0, z0 = r_n * math.cos(lat_n), 0.0, r_n * math.sin(lat_n)

    def xi_cov(x, y, z):
        rr = math.sqrt(x * x + y * y + z * z)
        bb = 2.0 * GM_SI / (C_MS ** 2 * rr)
        aa = 2.0 * GM_SI * j_real / (C_MS ** 3 * rr ** 3)
        return np.array([-1.0 + bb, aa * y, -aa * x, 0.0])

    eps_m = 1.0
    dxi = np.zeros((3, 4))
    for i in range(3):
        dp = np.zeros(3)
        dp[i] = eps_m
        dxi[i] = (xi_cov(x0 + dp[0], y0 + dp[1], z0 + dp[2])
                  - xi_cov(x0 - dp[0], y0 - dp[1], z0 - dp[2])) / (2.0 * eps_m)
    xi0 = xi_cov(x0, y0, z0)
    curl_A = np.array([dxi[1, 3] - dxi[2, 2], dxi[2, 1] - dxi[0, 3], dxi[0, 2] - dxi[1, 1]])
    w_num = float(np.linalg.norm(-0.5 * (xi0[0] * curl_A + np.cross(xi0[1:], dxi[:, 0]))))
    w_ana = (GM_SI * j_real / (C_MS ** 3 * r_n ** 3)) * math.sqrt(1.0 + 3.0 * (z0 / r_n) ** 2)
    rel_twist = abs(w_num - w_ana) / w_ana
    print(f"\n[1B] Frobenius Twist Obstruction at NEAR Perigee (Lense-Thirring Metric):")
    print(f"  |omega| numeric = {w_num:.10e} m^-1, analytic = {w_ana:.10e} m^-1, rel_diff = {rel_twist:.3e}")
    assert w_num > 0.0 and rel_twist < 1e-8

    # 1C. Cancellation-free Boyer-Lindquist Kerr geodesic integration (NEAR-like inclined orbit)
    M_g = MU_E / (C_KM ** 2)
    a_K = MOI_EARTH * OMEGA_E * (RE_E ** 2) / C_KM
    rp = 6910.63
    v_inf_c = 6.851 / C_KM
    g_inv = math.sqrt(1.0 - v_inf_c ** 2)
    Et = (v_inf_c ** 2) / (g_inv * (1.0 + g_inv))
    E = 1.0 + Et
    E2m1 = 2.0 * Et + Et * Et
    theta0 = math.radians(90.0 - 32.96)
    vp_c = math.sqrt(v_inf_c ** 2 + 2.0 * M_g / rp)
    Lz = rp * vp_c * math.cos(math.radians(107.97))

    r2a2_0 = rp * rp + a_K * a_K
    Del0 = r2a2_0 - 2.0 * M_g * rp
    st0 = math.sin(theta0)
    Bt0 = Lz / st0 - a_K * E * st0
    rem0 = (-2.0 * M_g * rp * r2a2_0 - (r2a2_0 ** 2) * E2m1
            - a_K * a_K * st0 * st0 * Del0 + 2.0 * a_K * r2a2_0 * E * Lz - a_K * a_K * Lz * Lz) / Del0
    pth0 = math.sqrt(-(Bt0 * Bt0 + rem0))

    def rhs_kerr(tau, y):
        r, th, pr, pth = y
        r2a2 = r * r + a_K * a_K
        Del = r2a2 - 2.0 * M_g * r
        st = math.sin(th)
        ct = math.cos(th)
        Sig = r2a2 - a_K * a_K * st * st
        Bt = Lz / st - a_K * E * st
        F_r = -2.0 * M_g * r * r2a2 - (r2a2 ** 2) * E2m1 + 2.0 * a_K * r2a2 * E * Lz - a_K * a_K * Lz * Lz
        dF_dr = -2.0 * M_g * (3.0 * r * r + a_K * a_K) - 4.0 * r * r2a2 * E2m1 + 4.0 * a_K * r * E * Lz
        dDel_dr = 2.0 * r - 2.0 * M_g
        drem_dr = (dF_dr * Del - F_r * dDel_dr) / (Del * Del)
        drem_dth = -2.0 * a_K * a_K * st * ct
        dBt_dth = -Lz * ct / (st * st) - a_K * E * ct
        return [Del * pr / Sig, pth / Sig,
                -(dDel_dr * pr * pr + drem_dr) / (2.0 * Sig),
                -(2.0 * Bt * dBt_dth + drem_dth) / (2.0 * Sig)]

    tau_span = 3.0e10  # c*tau = 3e10 km (~27.8 h)
    sb = solve_ivp(rhs_kerr, [0.0, -tau_span], [rp, theta0, 0.0, pth0], rtol=1e-13, atol=1e-13)
    sf = solve_ivp(rhs_kerr, [0.0, +tau_span], [rp, theta0, 0.0, pth0], rtol=1e-13, atol=1e-13)

    def recover_kerr_vinf(y):
        r, th, pr, pth = y
        r2a2 = r * r + a_K * a_K
        Del = r2a2 - 2.0 * M_g * r
        st = math.sin(th)
        A2 = r2a2 * r2a2 / Del - a_K * a_K * st * st
        B1 = 2.0 * A2 - 2.0 * a_K * Lz * (2.0 * M_g * r / Del)
        Bt1 = Lz / st - a_K * st
        C0 = -(Del * pr * pr + pth * pth + Bt1 * Bt1
               + (-2.0 * M_g * r * r2a2 + 2.0 * a_K * r2a2 * Lz - a_K * a_K * Lz * Lz) / Del
               - a_K * a_K * st * st)
        Et_rec = (-B1 + math.sqrt(B1 * B1 - 4.0 * A2 * C0)) / (2.0 * A2)
        E_rec = 1.0 + Et_rec
        vinf_rec = C_KM * math.sqrt(2.0 * Et_rec + Et_rec * Et_rec) / E_rec
        Q = pth * pth + (math.cos(th) ** 2) * (Lz * Lz / (st * st) - a_K * a_K * (2.0 * Et_rec + Et_rec * Et_rec))
        return r, vinf_rec, Q

    rb_k, vb_k, Qb_k = recover_kerr_vinf(sb.y[:, -1])
    rf_k, vf_k, Qf_k = recover_kerr_vinf(sf.y[:, -1])
    dv_kerr = abs(vf_k - vb_k) * 1e6
    dQ_rel = abs(Qf_k - Qb_k) / Qb_k
    print(f"\n[1C] Exact Kerr Geodesic Integration (NEAR-like inclined orbit, r_asymp = {rb_k:.0f} km):")
    print(f"  v_inf(in)  = {vb_k:.14f} km/s, v_inf(out) = {vf_k:.14f} km/s")
    print(f"  Exact Kerr |dV_inf| = {dv_kerr:.3e} mm/s | Carter |dQ/Q| = {dQ_rel:.3e}")
    assert dv_kerr < 1e-8 and dQ_rel < 1e-12

    # 1D. Direct 1PN GE+GM ODE integration on Iorio (2009) Table 1 NEAR state vector
    r0_ior = np.array([4496.885594909381, 6930.477153733549, 13199.11503591246])
    v0_ior = np.array([-1.712684317202157, -8.679677119077454, -4.455285829060190])
    j_km2s = MOI_EARTH * (RE_E ** 2) * OMEGA_E
    GS_c2 = MU_E * j_km2s / (C_KM ** 2)

    def rhs_1pn(t, y, ge, gm):
        r = y[:3]
        v = y[3:]
        rm = float(np.linalg.norm(r))
        v2 = float(np.dot(v, v))
        rv = float(np.dot(r, v))
        acc = -MU_E * r / (rm ** 3)
        if ge:
            acc = acc + (MU_E / (C_KM ** 2 * rm ** 3)) * ((4.0 * MU_E / rm - v2) * r + 4.0 * rv * v)
        if gm:
            rh = r / rm
            acc = acc + 2.0 * (GS_c2 / (rm ** 3)) * np.cross(v, np.array([0.0, 0.0, 1.0]) - 3.0 * rh[2] * rh)
        return np.concatenate([v, acc])

    rh0 = r0_ior / np.linalg.norm(r0_ior)
    a_gm0 = 2.0 * (GS_c2 / (np.linalg.norm(r0_ior) ** 3)) * np.cross(v0_ior, np.array([0.0, 0.0, 1.0]) - 3.0 * rh0[2] * rh0)
    work_gm = abs(float(np.dot(v0_ior, a_gm0)))
    assert work_gm < 1e-25

    t_eval = np.linspace(0.0, 4000.0, 401)
    y0_ior = np.concatenate([r0_ior, v0_ior])
    s_newt = solve_ivp(lambda t, y: rhs_1pn(t, y, False, False), [0.0, 4000.0], y0_ior, t_eval=t_eval, rtol=1e-13, atol=1e-13)
    s_gm = solve_ivp(lambda t, y: rhs_1pn(t, y, False, True), [0.0, 4000.0], y0_ior, t_eval=t_eval, rtol=1e-13, atol=1e-13)
    s_gegm = solve_ivp(lambda t, y: rhs_1pn(t, y, True, True), [0.0, 4000.0], y0_ior, t_eval=t_eval, rtol=1e-13, atol=1e-13)
    dv_trans_gm = float(np.max(np.abs(np.linalg.norm(s_gm.y[3:], axis=0) - np.linalg.norm(s_newt.y[3:], axis=0)))) * 1e6
    dv_trans_gegm = float(np.max(np.abs(np.linalg.norm(s_gegm.y[3:], axis=0) - np.linalg.norm(s_newt.y[3:], axis=0)))) * 1e6

    T10d = 10.0 * 86400.0
    sb_1pn = solve_ivp(lambda t, y: rhs_1pn(t, y, True, True), [0.0, -T10d], y0_ior, rtol=1e-13, atol=1e-13)
    sf_1pn = solve_ivp(lambda t, y: rhs_1pn(t, y, True, True), [0.0, +T10d], y0_ior, rtol=1e-13, atol=1e-13)

    def vinf_1pn(y):
        r = y[:3]
        v = y[3:]
        rm = float(np.linalg.norm(r))
        v2 = float(np.dot(v, v))
        E1 = 0.5 * v2 - MU_E / rm + (3.0 / 8.0) * v2 * v2 / (C_KM ** 2) + 1.5 * MU_E * v2 / (rm * C_KM ** 2) + 0.5 * (MU_E ** 2) / (rm * rm * C_KM ** 2)
        c2 = 3.0 / (8.0 * C_KM ** 2)
        u = (-0.5 + math.sqrt(0.25 + 4.0 * c2 * E1)) / (2.0 * c2)
        return math.sqrt(u)

    dv_1pn_asymp = abs(vinf_1pn(sf_1pn.y[:, -1]) - vinf_1pn(sb_1pn.y[:, -1])) * 1e6
    print(f"\n[1D] Direct 1PN GE+GM Integration on NEAR (Iorio 2009 Table 1 state vector):")
    print(f"  Instantaneous |v . a_GM| = {work_gm:.2e} km^2/s^3 (strictly zero work)")
    print(f"  Asymptotic |dV_inf| (+/-10 d) = {dv_1pn_asymp:.3e} mm/s")
    print(f"  Peak transient |dv(t)| near C/A: GM = {dv_trans_gm:.3e} mm/s, GE+GM = {dv_trans_gegm:.3e} mm/s")
    assert dv_1pn_asymp < 1e-6 and 1e-5 < dv_trans_gm < 5e-5 and 1e-2 < dv_trans_gegm < 3e-2

    # 1E. Mirza (2019, MNRAS 489, 3232 / arXiv:1909.08083) Eq. (15) dimensional audit & Table I reproduction
    G_CGS = 6.67430e-8       # cm^3/(g s^2)
    C_CGS = 2.99792458e10    # cm/s
    B0_G = 0.5               # Earth surface magnetic field used by Mirza [Gauss, cgs]
    RE_CM = RE_E * 1e5       # Earth equatorial radius [cm]
    MU_E_CGS = MU_E * 1e15   # Earth GM [cm^3/s^2]

    # Geometrized units (G = c = 1): [B_geom] = L^-1, [4*pi*B_geom^2] = L^-2, so Eq. (15) K = 4*pi*B_0^2*R has dimension L^-1 (inverse length)!
    B_geom_cm = math.sqrt(G_CGS) * B0_G / (C_CGS ** 2)   # cm^-1
    B_geom_m = B_geom_cm * 100.0                         # m^-1
    K_eq15_cm = 4.0 * math.pi * (B_geom_cm ** 2) * RE_CM # cm^-1
    K_eq15_m = K_eq15_cm * 100.0                         # m^-1
    K_eq15_km = K_eq15_m * 1000.0                        # km^-1
    # In Gaussian cgs: [4*pi*B_0^2*R] = erg cm^-2 = g s^-2 (energy per unit area)
    K_eq15_cgs = 4.0 * math.pi * (B0_G ** 2) * RE_CM
    # Genuine dimensionless Einstein-Maxwell GR magnetic backreaction scale G*u_B*R^2/c^4 = (B_geom*R)^2 / (8*pi)
    h_mag_gr = ((B_geom_cm * RE_CM) ** 2) / (8.0 * math.pi)
    phi_newt = MU_E_CGS / (C_CGS ** 2 * RE_CM)
    E_B_over_Mc2 = ((1.0 / 3.0) * (B0_G ** 2) * (RE_CM ** 3)) / ((MU_E_CGS / G_CGS) * (C_CGS ** 2))

    print(f"\n[1E] Mirza (2019, MNRAS 489, 3232 / arXiv:1909.08083) Eq. (15) Dimensional Audit & Table I Check:")
    print(f"  Mirza Eq. (15): K = 4*pi*B_0^2*R -> in geometrized units (G=c=1), [B_0] = L^-1 => [4*pi*B_0^2] = L^-2 (!= [2*omega/c] = L^-1),")
    print(f"    so [K] = L^-2 * L = L^-1 (INVERSE LENGTH, NOT dimensionless; cannot enter dV = K*V_inf*Delta).")
    print(f"  B_geom (0.5 G)        = {B_geom_cm:.4e} cm^-1 = {B_geom_m:.4e} m^-1")
    print(f"  4*pi*B_geom^2*R_E     = {K_eq15_cm:.4e} cm^-1 = {K_eq15_m:.4e} m^-1 = {K_eq15_km:.4e} km^-1 (unit-dependent!)")
    print(f"  Gaussian cgs 4*pi*B^2*R = {K_eq15_cgs:.4e} erg cm^-2 (= g s^-2, energy/area, NOT dimensionless)")
    print(f"  True dimensionless GR magnetic curvature scale: G*u_B*R_E^2/c^4 = (B_geom*R_E)^2/(8*pi) = {h_mag_gr:.4e}")
    print(f"    (vs Newtonian GM_E/(c^2 R_E) = {phi_newt:.4e}; exterior dipole E_B/(M_E c^2) = {E_B_over_Mc2:.4e})")
    assert abs(K_eq15_m / K_eq15_cm - 100.0) < 1e-12
    assert abs(K_eq15_km / K_eq15_m - 1000.0) < 1e-12
    assert K_eq15_cm < 1e-39 and h_mag_gr < 1e-33 and E_B_over_Mc2 < 1e-23

    # Verify exact reproduction of Mirza's published Table I (12 flybys: K=3.1e-6 pre-2006; K/10 & V=10 km/s post-2005)
    max_tab1_diff = 0.0
    mirza_tab1_post6 = []
    for idx, (name, dv_obs, sig_obs, *_rest) in enumerate(EARTH_CATALOG[:12]):
        vm, hm, pim, pom, dm, dvom, dvpm = MIRZA_TABLE_I[name]
        K_row = 3.1e-6 if idx < 6 else 0.31e-6
        pred_tab = K_row * vm * 1e6 * dm
        max_tab1_diff = max(max_tab1_diff, abs(pred_tab - dvpm))
        if idx >= 6:
            mirza_tab1_post6.append(dvpm)
    # Check EPOXI III sign drop in Mirza's Table I
    ep3_true_delta = math.cos(math.radians(-63.88)) - math.cos(math.radians(-8.04))
    p_m6 = np.array(mirza_tab1_post6)
    rmse_m6 = math.sqrt(float(np.mean(p_m6 ** 2)))
    max_m6 = float(np.max(np.abs(p_m6)))
    chi2_m6 = float(np.sum((p_m6 / 0.10) ** 2))
    print(f"  Mirza Table I verbatim reproduction (12 rows; K=3.1e-6 rows 1-6, blanket K/10 & V=10 km/s rows 7-12):")
    print(f"    Max |recipe - Table I| = {max_tab1_diff:.4f} mm/s (Juno h=561 km -> {MIRZA_TABLE_I['Juno'][6]:+.1f} mm/s; EPOXI II h=43415 km -> {MIRZA_TABLE_I['EPOXI II'][6]:+.1f} mm/s)")
    print(f"    EPOXI III sign error in Table I: cos(-63.88°)-cos(-8.04°) = {ep3_true_delta:+.4f}, printed as +0.549 -> +1.7 mm/s")
    print(f"    Mirza Table I verbatim Post-2005 (6 null flybys, nominal sig=0.10 mm/s): RMSE(6)={rmse_m6:.2f} mm/s, max|err|={max_m6:.2f} mm/s, chi2(6)={chi2_m6:.1f}")
    assert max_tab1_diff < 0.015
    assert ep3_true_delta < -0.54
    assert abs(rmse_m6 - 0.987) < 0.01 and abs(chi2_m6 - 584.9) < 0.2

    # 1F. Full 15-flyby (1990-2024) multi-model benchmark
    print("\n[1F] Full 15-Flyby (1990-2024) Multi-Model Out-of-Sample Benchmark [mm/s]:")
    print(f"  {'Spacecraft':12s} | {'h_p':7s} | {'I':6s} | {'phi_p':6s} | {'Obs':6s} | {'And08':6s} | {'Jou15':6s} | {'Ace17':6s} | {'MirTabI':7s} | {'Mir1/hc':7s} | {'Bis24':6s}")
    print("  " + "-" * 107)
    obs_arr = []
    sig_arr = []
    model_keys = [
        "Anderson08",
        "Jouannic15",
        "Acedo17",
        "Mirza19-TabI (K/10,V=10)",
        "Mirza19-TabI (K/10,V_act)",
        "Mirza19-1/h (cap 1000km)",
        "Mirza19-1/h (uncapped)",
        "Biswas24",
    ]
    preds = {k: [] for k in model_keys}
    orb_map = {}
    for idx, (name, dv_obs, sig_obs, dv_p, mass, A_cold, sn2, is_rep, is_con) in enumerate(EARTH_CATALOG):
        st = HORIZONS_STATES[name]
        oe = osculating_elements(np.array(st['r']), np.array(st['v']))
        orb_map[name] = oe
        cd = math.cos(math.radians(oe['d_in'])) - math.cos(math.radians(oe['d_out']))
        p_and = K_AND * oe['v_inf'] * 1e6 * cd
        p_jou = 30922.11 * (oe['v_inf'] * 1e3) * (0.6 * sn2) * cd / (mass * oe['hp'] * 1e3)
        p_ace = (16.2247e-6 * (oe['v_inf'] * 1e6)
                 * (6371.0 / (6371.0 + oe['hp'])) ** 21.8739
                 * (abs(math.cos(2.0 * math.radians(oe['inc']))) ** 1.1537)
                 * math.sin(2.0 * math.radians(oe['phi_p'])))
        # Mirza (2019) variants:
        # 1. Published Table I recipe (pre-2006: K=3.1e-6, actual V_inf; post-2005: blanket K/10=3.1e-7, fixed V_inf=10 km/s)
        p_mir_tab = (3.1e-6 * oe['v_inf'] * 1e6 * cd) if idx < 6 else (0.31e-6 * 10.0 * 1e6 * cd)
        # 2. Published Table I blanket K/10 reduction with actual V_inf
        p_mir_tab_vact = (3.1e-6 if idx < 6 else 0.31e-6) * oe['v_inf'] * 1e6 * cd
        # 3. Mirza text 1/h altitude law (B_0 ~ 1/sqrt(h) => K ~ 1/h anchored at h0 = 1000 km), capped at 1000 km
        p_mir_1hc = 3.1e-6 * min(1.0, 1000.0 / oe['hp']) * oe['v_inf'] * 1e6 * cd
        # 4. Mirza text 1/h altitude law uncapped
        p_mir_1hu = 3.1e-6 * (1000.0 / oe['hp']) * oe['v_inf'] * 1e6 * cd

        p_bis = 2.4 * (RE_E / (RE_E + oe['hp'])) * (OMEGA_E * RE_E / C_KM) * oe['v_inf'] * 1e6 * cd

        obs_arr.append(dv_obs)
        sig_arr.append(sig_obs)
        preds["Anderson08"].append(p_and)
        preds["Jouannic15"].append(p_jou)
        preds["Acedo17"].append(p_ace)
        preds["Mirza19-TabI (K/10,V=10)"].append(p_mir_tab)
        preds["Mirza19-TabI (K/10,V_act)"].append(p_mir_tab_vact)
        preds["Mirza19-1/h (cap 1000km)"].append(p_mir_1hc)
        preds["Mirza19-1/h (uncapped)"].append(p_mir_1hu)
        preds["Biswas24"].append(p_bis)
        print(f"  {name:12s} | {oe['hp']:7.1f} | {oe['inc']:6.2f} | {oe['phi_p']:+6.2f} | {dv_obs:+6.2f} | "
              f"{p_and:+6.2f} | {p_jou:+6.2f} | {p_ace:+6.2f} | {p_mir_tab:+7.2f} | {p_mir_1hc:+7.2f} | {p_bis:+6.2f}")

    obs_arr = np.array(obs_arr)
    sig_arr = np.array(sig_arr)
    print("\n  Summary Metrics (All 15 / Post-2005 [9 flybys] / Post-2015 [3 flybys: Bepi, SolO, JUICE I]):")
    metrics = {}
    for m, vals in preds.items():
        p = np.array(vals)
        rmse15 = math.sqrt(float(np.mean((p - obs_arr) ** 2)))
        r2_15 = 1.0 - float(np.sum((p - obs_arr) ** 2) / np.sum((obs_arr - np.mean(obs_arr)) ** 2))
        rmse9 = math.sqrt(float(np.mean((p[6:] - obs_arr[6:]) ** 2)))
        max9 = float(np.max(np.abs(p[6:] - obs_arr[6:])))
        chi2_9 = float(np.sum(((p[6:] - obs_arr[6:]) / sig_arr[6:]) ** 2))
        rmse3 = math.sqrt(float(np.mean((p[12:] - obs_arr[12:]) ** 2)))
        solo_err = p[13] - obs_arr[13]
        metrics[m] = (rmse15, r2_15, rmse9, max9, chi2_9, rmse3, solo_err)
        print(f"    {m:25s}: RMSE(15)={rmse15:4.2f}, R2(15)={r2_15:+6.3f} | "
              f"Post-2005(9): RMSE={rmse9:4.2f}, max|err|={max9:5.2f}, chi2={chi2_9:7.1f} | "
              f"Post-2015(3) RMSE={rmse3:4.2f}, SolarOrbiter={solo_err:+5.2f} mm/s")

    # Assert Solar Orbiter & post-2005 falsification metrics for all models
    assert abs(preds["Acedo17"][13] - 6.95) < 0.1
    assert abs(preds["Anderson08"][13] - (-3.83)) < 0.1
    assert abs(preds["Biswas24"][13] - (-4.29)) < 0.1
    assert abs(preds["Biswas24"][11] - 7.04) < 0.1
    assert abs(preds["Jouannic15"][13] - (-1.15)) < 0.1
    assert abs(preds["Jouannic15"][4] - 0.03) < 0.05
    # Mirza published Table I assertions (EPOXI II ~1.61, EPOXI III ~-1.70, Juno ~0.61, Solar Orbiter ~-0.36)
    assert abs(preds["Mirza19-TabI (K/10,V=10)"][8] - 1.61) < 0.02
    assert abs(preds["Mirza19-TabI (K/10,V=10)"][10] - (-1.70)) < 0.02
    assert abs(preds["Mirza19-TabI (K/10,V=10)"][11] - 0.61) < 0.02
    assert abs(preds["Mirza19-TabI (K/10,V=10)"][13] - (-0.36)) < 0.02
    assert abs(metrics["Mirza19-TabI (K/10,V=10)"][2] - 0.84) < 0.02
    assert abs(metrics["Mirza19-TabI (K/10,V=10)"][4] - 613.9) < 2.0
    # Mirza stated 1/h altitude law assertions
    assert abs(preds["Mirza19-1/h (cap 1000km)"][11] - 6.37) < 0.05
    assert abs(preds["Mirza19-1/h (cap 1000km)"][13] - (-3.82)) < 0.05
    assert abs(preds["Mirza19-1/h (uncapped)"][11] - 11.48) < 0.05
    assert abs(preds["Mirza19-1/h (uncapped)"][13] - (-8.42)) < 0.05
    return orb_map


# ==============================================================================
# PILLAR 2: RESOLUTION OF JOUANNIC ET AL. (2015) DIRECT-SRP PERIGEE-SPEED ARTIFACT
# ==============================================================================
def run_pillar_2():
    print("\n" + "=" * 108)
    print("PILLAR 2: RESOLUTION OF JOUANNIC ET AL. (2015) DIRECT-SRP BOUNDARY-VALUE ARTIFACT")
    print("=" * 108)
    gl1_infls = []
    for name, cfg, m_sc, A_eff, dCR in [
        ("Galileo I",  "broadside 23.54 m^2", 2497.10, 9.752 * (1.0 + math.sqrt(2.0)), 0.019),
        ("Galileo I",  "axial +X   4.52 m^2", 2497.10, 4.52,                           0.017),
        ("Galileo II", "broadside 23.54 m^2", 2497.10, 9.752 * (1.0 + math.sqrt(2.0)), 0.030),
        ("NEAR",       "Sun +X    10.41 m^2",  730.40, 10.41,                          0.250),
    ]:
        st = HORIZONS_STATES[name]
        r0 = np.array(st['r'])
        v0 = np.array(st['v'])
        rsun = np.array(st['r_sun'])
        s_hat = rsun / np.linalg.norm(rsun)
        a_unit = (A_eff / m_sc) * P_SUN * 1e-3  # km/s^2 per unit CR
        v_inf = math.sqrt(float(np.dot(v0, v0)) - 2.0 * MU_E / float(np.linalg.norm(r0)))
        T_soi = 924000.0 / v_inf

        def prop_srp(ri, vi, T, CR):
            def rhs(t, y):
                r = y[:3]
                v = y[3:]
                return np.concatenate([v, -MU_E * r / (np.linalg.norm(r) ** 3) - CR * a_unit * s_hat])
            return solve_ivp(rhs, [0.0, T], np.concatenate([ri, vi]), rtol=1e-13, atol=1e-13)

        s_in = prop_srp(r0, v0, -T_soi, 1.5)
        s_out = prop_srp(r0, v0, +T_soi, 1.5)
        r_in, v_in = s_in.y[:3, -1], s_in.y[3:, -1]
        r_out, v_out = s_out.y[:3, -1], s_out.y[3:, -1]

        def to_peri(ri, vi, Tmax, CR):
            def rhs(t, y):
                r = y[:3]
                v = y[3:]
                return np.concatenate([v, -MU_E * r / (np.linalg.norm(r) ** 3) - CR * a_unit * s_hat])
            def ev(t, y):
                return float(np.dot(y[:3], y[3:]))
            ev.terminal = True
            sol = solve_ivp(rhs, [0.0, Tmax], np.concatenate([ri, vi]), events=ev, rtol=1e-13, atol=1e-13)
            yp = sol.y_events[0][0]
            rp = float(np.linalg.norm(yp[:3]))
            vp = float(np.linalg.norm(yp[3:]))
            return rp, vp, 0.5 * vp * vp - MU_E / rp

        rp_f, vp_f, eps_f = to_peri(r_in, v_in, +1.5 * T_soi, 1.5 + dCR)
        rp_b, vp_b, eps_b = to_peri(r_out, v_out, -1.5 * T_soi, 1.5 + dCR)
        dr_p = (rp_b - rp_f) * 1e3  # m
        dVp_speed = (vp_b - vp_f) * 1e6  # mm/s
        dE_num = (eps_b - eps_f) * 1e6   # J/kg
        dE_ana = dCR * a_unit * float(np.dot(s_hat, r_out - r_in)) * 1e6  # J/kg
        dVp_energy = dE_num / (0.5 * (vp_f + vp_b))  # mm/s
        dVinf_true = (math.sqrt(2.0 * eps_b) - math.sqrt(2.0 * eps_f)) * 1e6  # mm/s
        dVp_pot = -(MU_E / (rp_f ** 2 * vp_f)) * (dr_p * 1e-3) * 1e6  # mm/s
        inflation = abs(dVp_speed / dVp_energy)
        rel_work = abs(dE_num - dE_ana) / abs(dE_ana)
        if name == "Galileo I":
            gl1_infls.append(inflation)
        print(f"  {name:10s} [{cfg}] (T_SOI={T_soi/3600:.1f} h, dCR={dCR:.3f}): dr_p={dr_p:+7.3f} m | "
              f"dVp_speed={dVp_speed:+7.4f} (pot={dVp_pot:+7.4f}) vs true dVp_energy={dVp_energy:+6.4f} "
              f"(dV_inf={dVinf_true:+6.4f}) | Infl={inflation:4.1f}x | work_err={rel_work:.2e}")
        assert rel_work < 1e-4
        assert inflation > 15.0
    inv_diff = abs(gl1_infls[0] - gl1_infls[1]) / gl1_infls[0]
    print(f"  Trajectory-invariance check (Galileo I 23.54 vs 4.52 m^2): Infl = {gl1_infls[0]:.4f}x vs {gl1_infls[1]:.4f}x (rel diff = {inv_diff:.2e})")
    assert inv_diff < 1e-3


# ==============================================================================
# PILLAR 3: UNTESTED OUTGASSING SCREENING HYPOTHESIS & THERMODYNAMIC FEASIBILITY
# ==============================================================================
def p_vap_ice(T):
    return P_TRIP * math.exp((L_SUB * M_H2O / R_GAS) * (1.0 / T_TRIP - 1.0 / T))


def hk_flux(T):
    return p_vap_ice(T) * math.sqrt(M_H2O / (2.0 * math.pi * R_GAS * T))  # kg/(m^2 s)


def v_eff_hk(T):
    return math.sqrt(math.pi * R_GAS * T / (2.0 * M_H2O))  # m/s


def v_max_iso(T, gamma=4.0 / 3.0):
    return math.sqrt((2.0 * gamma / (gamma - 1.0)) * R_GAS * T / M_H2O)  # m/s


def analyze_flyby_rad(name, mu=MU_E, Rb=RE_E, J2=J2_E, alb=0.30, fir=240.0):
    st = HORIZONS_STATES[name]
    r0 = np.array(st['r'])
    v0 = np.array(st['v'])
    rsun = np.array(st['r_sun'])
    d_sun = float(np.linalg.norm(rsun))
    s_hat = rsun / d_sun
    oe = osculating_elements(r0, v0, mu=mu, R_body=Rb)
    hp = oe['hp']
    v_inf = oe['v_inf']
    v_p = oe['v_p']
    psi_p = math.degrees(math.acos(np.clip(float(np.dot(oe['p_hat'], s_hat)), -1.0, 1.0)))
    t_half = 10800.0 if hp > 8000.0 else 7200.0
    dt = 120.0
    ts, rs, vs = prop_j2(r0, v0, t_half, dt, mu=mu, R=Rb, J2=J2)
    n = len(ts)
    albs = np.zeros(n)
    irs = np.zeros(n)
    vs_dots = np.zeros(n)
    psis = np.zeros(n)
    ecl_mins = []
    for k in range(n):
        albs[k], irs[k] = cap_rad_quad(rs[k], rsun, -s_hat, Rb, alb, fir)
        vs_dots[k] = float(np.dot(vs[k], s_hat))
        rk_n = float(np.linalg.norm(rs[k]))
        psis[k] = math.degrees(math.acos(np.clip(float(np.dot(rs[k] / rk_n, s_hat)), -1.0, 1.0)))
        proj = float(np.dot(rs[k], s_hat))
        if proj < 0.0:
            r_umb = Rb - (-proj) * (R_SUN_KM - Rb) / d_sun
            if float(np.linalg.norm(rs[k] - proj * s_hat)) < r_umb:
                ecl_mins.append(ts[k] / 60.0)
    pk = int(np.argmax(albs))
    k_ss = int(np.argmin(psis))
    F_alb = float(np.trapezoid(albs, dx=dt)) / 1000.0   # kJ/m^2
    F_ir = float(np.trapezoid(irs, dx=dt)) / 1000.0     # kJ/m^2
    E_alb = float(np.trapezoid(albs * (vs_dots / v_inf), dx=dt)) / 1000.0
    E_tot = float(np.trapezoid((albs + irs) * (vs_dots / v_inf), dx=dt)) / 1000.0
    T_mli = float(np.max(((0.90 * albs + 0.85 * irs) / (0.85 * SIGMA_SB)) ** 0.25))
    T_rad = float(np.max(((0.25 * albs + 0.85 * irs) / (0.85 * SIGMA_SB)) ** 0.25))
    vs_pk = float(vs_dots[pk] / np.linalg.norm(vs[pk]))
    if ecl_mins:
        t_es, t_ee = min(ecl_mins), max(ecl_mins)
        dur = t_ee - t_es + dt / 60.0
        tag = "Pre" if t_ee < 0.0 else ("Post" if t_es > 0.0 else "C/A")
        ecl_lbl = f"{tag}:{dur:.0f}m"
    else:
        ecl_lbl = "No"
    return {
        'hp': hp, 'v_inf': v_inf, 'v_p': v_p, 'psi_p': psi_p, 'min_psi': float(psis[k_ss]),
        'pk_alb': float(albs[pk]), 'pk_ir': float(np.max(irs)), 'pk_tot': float(np.max(albs + irs)),
        'F_alb': F_alb, 'F_ir': F_ir, 'E_alb': E_alb, 'E_tot': E_tot,
        't_pk_min': float(ts[pk] / 60.0), 'vs_pk': vs_pk, 'in_ecl': len(ecl_mins) > 0,
        'ecl_lbl': ecl_lbl, 'T_mli': T_mli, 'T_rad': T_rad, 'mdot_mli': hk_flux(T_mli) * 1e3,
    }


def run_pillar_3():
    print("\n" + "=" * 108)
    print("PILLAR 3: UNTESTED ALBEDO-OUTGASSING SCREENING HYPOTHESIS & THERMODYNAMIC FEASIBILITY (1990-2026)")
    print("=" * 108)

    # 3A. Validate Gauss-Legendre spherical-cap integrator against analytical subsolar view factor (R/r)^2
    r_val = np.array([RE_E + 532.5, 0.0, 0.0])
    rsun_val = np.array([AU_KM, 0.0, 0.0])
    _, vf_num = cap_rad_quad(r_val, rsun_val, np.array([-1.0, 0.0, 0.0]), RE_E, 0.30, 1.0)
    vf_exact = (RE_E / (RE_E + 532.5)) ** 2
    vf_err = abs(vf_num - vf_exact) / vf_exact
    print(f"\n[3A] 32x64 Gauss-Legendre Cap Quadrature vs Analytical View Factor (R/r)^2:")
    print(f"  Numeric = {vf_num:.12f}, Analytical = {vf_exact:.12f}, Rel err = {vf_err:.3e}")
    assert vf_err < 1e-9

    # 3B. Sublimation momentum amplification factor A_sub = c * v / L_sub
    A_hk_250 = C_MS * v_eff_hk(250.0) / L_SUB
    A_iso_293 = C_MS * v_max_iso(293.15) / L_SUB
    print(f"\n[3B] Sublimation Momentum Amplification Factor A_sub = c * v / L_sub:")
    print(f"  Hertz-Knudsen (250 K, v_eff={v_eff_hk(250.0):.1f} m/s): A_sub = {A_hk_250:.3e}")
    print(f"  Isentropic max (293 K, v_max={v_max_iso(293.15):.1f} m/s): A_sub = {A_iso_293:.3e}")
    assert 4.0e4 < A_hk_250 < 5.0e4 and 1.0e5 < A_iso_293 < 1.2e5

    # 3C. Evaluate all 15 characterized Earth flybys + BepiColombo Venus-2
    print("\n[3C] Idealized Anti-Sun-Face (-s_hat) Radiative & Thermal Screening Table (15 Earth + Bepi Venus-2):")
    print(f"  {'Spacecraft':12s} | {'dV_inf':6s} | {'h_p':6s} | {'psi_p':5s} | {'minPsi':6s} | {'Umbra':8s} | {'PkAlb':6s} | "
          f"{'F_alb':6s} | {'E_alb':7s} | {'v.s@pk':6s} | {'T_MLI':5s} | {'mdot(g/m2s)':11s} | Class")
    print("  " + "-" * 130)
    rad_map = {}
    for name, dv_obs, sig_obs, dv_p, mass, A_cold, sn2, is_rep, is_con in EARTH_CATALOG:
        res = analyze_flyby_rad(name)
        rad_map[name] = res
        if dv_obs > 0.3:
            cls = "POS-1st-DAY"
        elif is_rep:
            cls = "REPEAT (drag)" if is_con else ("REPEAT (dist)" if res['hp'] > 10000 else "REPEAT")
        elif res['hp'] > 10000:
            cls = "DISTANT-1st"
        else:
            cls = "NIGHT-1st (RCS)" if is_con else "NIGHT-1st"
        print(f"  {name:12s} | {dv_obs:+6.2f} | {res['hp']:6.0f} | {res['psi_p']:5.1f} | {res['min_psi']:6.1f} | {res['ecl_lbl']:8s} | "
              f"{res['pk_alb']:6.1f} | {res['F_alb']:6.1f} | {res['E_alb']:+7.1f} | {res['vs_pk']:+6.3f} | "
              f"{res['T_mli']:5.1f} | {res['mdot_mli']:11.2e} | {cls}")

    res_bv2 = analyze_flyby_rad("Bepi Venus-2", mu=MU_V, Rb=RE_V, J2=0.0, alb=0.76, fir=157.0)
    print(f"  {'Bepi Venus-2':12s} | {'+0.50':6s} | {res_bv2['hp']:6.0f} | {res_bv2['psi_p']:5.1f} | {res_bv2['min_psi']:6.1f} | {'No':8s} | "
          f"{res_bv2['pk_alb']:6.1f} | {res_bv2['F_alb']:6.1f} | {res_bv2['E_alb']:+7.1f} | {res_bv2['vs_pk']:+6.3f} | "
          f"{res_bv2['T_mli']:5.1f} | {res_bv2['mdot_mli']:11.2e} | ISA-BENCH")

    supp_near_juno = rad_map['NEAR']['mdot_mli'] / rad_map['Juno']['mdot_mli']
    supp_near_solo = rad_map['NEAR']['mdot_mli'] / rad_map['SolarOrbiter']['mdot_mli']
    print(f"\n  Hertz-Knudsen flux ratio NEAR / Juno = {supp_near_juno:.2e}x, NEAR / Solar Orbiter = {supp_near_solo:.2e}x")
    assert supp_near_juno > 1e6 and supp_near_solo > 5e5

    # Explicitly verify and document the Rosetta III un-oriented proxy limitation vs Hoffmann & Budnik (2026) Fig. 11
    r1_pk, r2_pk, r3_pk = rad_map['Rosetta I']['pk_alb'], rad_map['Rosetta II']['pk_alb'], rad_map['Rosetta III']['pk_alb']
    r1_r3_ratio = r1_pk / r3_pk
    print(f"  [Proxy Limit Check - Rosetta III] Idealized -s_hat proxy gives Rosetta III PeakAlb = {r3_pk:.1f} W/m^2 "
          f"(only {r1_r3_ratio:.2f}x below Rosetta I's {r1_pk:.1f} W/m^2) and E_alb = {rad_map['Rosetta III']['E_alb']:+.1f} kJ/m^2 (>50),")
    print(f"    whereas Hoffmann & Budnik (2026, Sec. VI.D, Fig. 11) reconstructed attitude shows >4x less -X/-Z illumination than Rosetta I.")
    assert rad_map['Rosetta III']['E_alb'] > 50.0 and r1_r3_ratio < 2.0

    # 3D. Corrected in-sample statistical sensitivity suite (10 first-pass Earth flybys; EPOXI II & III excluded as repeats)
    print("\n[3D] In-Sample Exploratory Statistical Sensitivity Across All 8 Inclusion Subsets:")
    print("     (All 5 repeat Earth passes excluded from first-pass subsets: Galileo II, Rosetta II/III, EPOXI II/III)")
    all_15 = [c[0] for c in EARTH_CATALOG]
    first_10 = [c[0] for c in EARTH_CATALOG if not c[7]]
    assert len(first_10) == 10
    assert set(all_15) - set(first_10) == {'Galileo II', 'Rosetta II', 'Rosetta III', 'EPOXI II', 'EPOXI III'}
    pos_4 = {'Galileo I', 'NEAR', 'Rosetta I', 'JUICE I'}
    pos_3 = {'Galileo I', 'NEAR', 'Rosetta I'}
    obs_lookup = {c[0]: c[1] for c in EARTH_CATALOG}

    variants = [
        ("All 15 Earth flybys (4 pos vs 11 non-pos)", all_15, pos_4),
        ("All 13 uncontaminated (excl. Galileo II drag & Cassini RCS)", [n for n in all_15 if n not in {'Galileo II', 'Cassini'}], pos_4),
        ("All 10 first-pass Earth flybys (excl. all 5 repeat passes)", first_10, pos_4),
        ("All 9 clean first-pass (excl. 5 repeats & Cassini RCS)", [n for n in first_10 if n != 'Cassini'], pos_4),
        ("9 first-pass flybys with h_p < 15,000 km", [n for n in first_10 if rad_map[n]['hp'] < 15000], pos_4),
        ("8 close first-pass flybys with h_p < 7,000 km", [n for n in first_10 if rad_map[n]['hp'] < 7000], pos_4),
        ("Sensitivity excl. JUICE I: 14 flybys (3 pos vs 11)", [n for n in all_15 if n != 'JUICE I'], pos_3),
        ("Sensitivity excl. JUICE I: 9 first-pass (3 pos vs 6)", [n for n in first_10 if n != 'JUICE I'], pos_3),
    ]
    stat_results = {}
    for label, subset, pset in variants:
        y = [n in pset for n in subset]
        x_single = [rad_map[n]['E_alb'] > 50.0 for n in subset]
        x_joint = [(rad_map[n]['E_alb'] > 50.0 and rad_map[n]['pk_alb'] > 50.0) for n in subset]
        # Verify single threshold (E_alb > 50) and joint rule (E_alb > 50 & PeakAlb > 50) are identical on all 15 historical flybys
        assert x_single == x_joint
        a = sum(yi and xi for yi, xi in zip(y, x_single))
        b = sum((not yi) and xi for yi, xi in zip(y, x_single))
        c = sum(yi and (not xi) for yi, xi in zip(y, x_single))
        d = sum((not yi) and (not xi) for yi, xi in zip(y, x_single))
        _, pf1 = fisher_exact([[a, b], [c, d]], alternative='greater')
        _, pf2 = fisher_exact([[a, b], [c, d]], alternative='two-sided')
        e_p = [rad_map[n]['E_alb'] for n in subset if n in pset]
        e_n = [rad_map[n]['E_alb'] for n in subset if n not in pset]
        _, pmw = mannwhitneyu(e_p, e_n, alternative='greater')
        rho_s, p_sp = spearmanr([rad_map[n]['E_alb'] for n in subset], [obs_lookup[n] for n in subset])
        stat_results[label] = (a, b, c, d, pf1, pf2, pmw, rho_s, p_sp)
        print(f"  {label:60s} | [[{a},{b}],[{c},{d}]] | Fish1={pf1:.4f} Fish2={pf2:.4f} | MW(E_alb)={pmw:.4f} | Spear rho={rho_s:+.3f} (p={p_sp:.4f})")

    # Assert exact Fisher & Mann-Whitney values on all corrected key subsets
    assert abs(stat_results["All 15 Earth flybys (4 pos vs 11 non-pos)"][4] - 1.0 / 39.0) < 1e-6
    assert stat_results["All 15 Earth flybys (4 pos vs 11 non-pos)"][6] < 0.005
    assert abs(stat_results["All 10 first-pass Earth flybys (excl. all 5 repeat passes)"][4] - 1.0 / 210.0) < 1e-6
    assert abs(stat_results["All 10 first-pass Earth flybys (excl. all 5 repeat passes)"][6] - 1.0 / 210.0) < 1e-6
    assert abs(stat_results["All 9 clean first-pass (excl. 5 repeats & Cassini RCS)"][4] - 1.0 / 126.0) < 1e-6
    assert abs(stat_results["9 first-pass flybys with h_p < 15,000 km"][4] - 1.0 / 126.0) < 1e-6
    assert abs(stat_results["8 close first-pass flybys with h_p < 7,000 km"][4] - 1.0 / 70.0) < 1e-6
    assert abs(stat_results["Sensitivity excl. JUICE I: 9 first-pass (3 pos vs 6)"][4] - 1.0 / 84.0) < 1e-6

    # 3E. Mass, impulse, latent-heat, and direct-radiation-pressure budgets for positive flybys
    print("\n[3E] Thermodynamic Mass, Impulse, & Energy Budgets for Positive Flybys (+ BepiColombo Venus-2):")
    for name, dv_obs, sig_obs, dv_p, mass, A_cold, sn2, is_rep, is_con in EARTH_CATALOG:
        if dv_obs <= 0.3:
            continue
        res = rad_map[name]
        v_inf = res['v_inf']
        v_p = res['v_p']
        vs_avg = (res['E_alb'] / res['F_alb']) * v_inf
        dE_obs = mass * v_inf * dv_obs
        J_min = dE_obs / (v_p * 1e3)
        J_sun = dE_obs / (vs_avg * 1e3)
        m_min_iso = (J_min / v_max_iso(273.16)) * 1e3
        m_min_hk = (J_min / v_eff_hk(250.0)) * 1e3
        m_sun_iso = (J_sun / v_max_iso(273.16)) * 1e3
        m_sun_hk = (J_sun / v_eff_hk(250.0)) * 1e3
        Q_sub_min_hk = m_min_hk * 1e-3 * L_SUB / 1e3
        Q_sub_sun_hk = m_sun_hk * 1e-3 * L_SUB / 1e3
        Q_alb = A_cold * res['F_alb']
        Q_tot = A_cold * (res['F_alb'] + res['F_ir'])
        dVinf_rad = (A_cold / (mass * C_MS)) * (res['E_tot'] * 1e3) * 1e3
        print(f"  {name:10s} (m={mass:.1f} kg, A_cold={A_cold:.2f} m^2): dVinf_rad={dVinf_rad:+.4f} mm/s | "
              f"J_min={J_min:.2f} Ns -> {m_min_iso:.2f}-{m_min_hk:.2f} g ({Q_sub_min_hk/Q_tot*100:.1f}% Q_tot) | "
              f"J_sun={J_sun:.2f} Ns -> {m_sun_iso:.2f}-{m_sun_hk:.2f} g ({Q_sub_sun_hk/Q_alb*100:.1f}% Q_alb, {Q_sub_sun_hk/Q_tot*100:.1f}% Q_tot)")
        if name == 'NEAR':
            Q_alb_full = 10.89 * res['F_alb']
            Q_tot_full = 10.89 * (res['F_alb'] + res['F_ir'])
            print(f"    NEAR w/ solar-array backs (A=10.89 m^2): Q_alb={Q_alb_full:.1f} kJ ({Q_sub_sun_hk/Q_alb_full*100:.1f}%), "
                  f"Q_tot={Q_tot_full:.1f} kJ ({Q_sub_sun_hk/Q_tot_full*100:.1f}%)")
            assert Q_sub_sun_hk / Q_tot < 0.20 and Q_sub_sun_hk / Q_tot_full < 0.05
        if name == 'JUICE I':
            dv_inf_earth = dv_p * (v_p / v_inf)
            dE_e = mass * v_inf * dv_inf_earth
            Jm_e = dE_e / (v_p * 1e3)
            Js_e = dE_e / (vs_avg * 1e3)
            ms_e_iso = (Js_e / v_max_iso(273.16)) * 1e3
            ms_e_hk = (Js_e / v_eff_hk(250.0)) * 1e3
            Qs_e = ms_e_hk * 1e-3 * L_SUB / 1e3
            print(f"    JUICE I (Earth-only dV_p=0.10 mm/s -> dV_inf={dv_inf_earth:.3f} mm/s): "
                  f"J_min={Jm_e:.2f} Ns, J_sun={Js_e:.2f} Ns -> {ms_e_iso:.2f}-{ms_e_hk:.2f} g "
                  f"({Qs_e/Q_alb*100:.2f}% Q_alb, {Qs_e/Q_tot*100:.2f}% Q_tot)")
    J_bv2 = 4100.0 * 0.50e-3
    print(f"  {'BepiVen-2':10s} (m=4100.0 kg, dV~0.50 mm/s ISA): J_min={J_bv2:.2f} Ns -> "
          f"{(J_bv2/v_max_iso(273.16))*1e3:.2f}-{(J_bv2/v_eff_hk(250.0))*1e3:.2f} g (cf. ~2 g in De Filippis+25)")

    # 3F. NEAR attitude-tilt sensitivity (0 deg, 15 deg, 30 deg around -s_hat)
    st_n = HORIZONS_STATES['NEAR']
    r0_n, v0_n, rsun_n = np.array(st_n['r']), np.array(st_n['v']), np.array(st_n['r_sun'])
    s_n = rsun_n / np.linalg.norm(rsun_n)
    vinf_n = math.sqrt(float(np.dot(v0_n, v0_n)) - 2.0 * MU_E / float(np.linalg.norm(r0_n)))
    ts_n, rs_n, vs_n = prop_j2(r0_n, v0_n, 7200.0, 120.0)
    u1 = np.cross(s_n, np.array([0.0, 0.0, 1.0]))
    u1 /= np.linalg.norm(u1)
    u2 = np.cross(s_n, u1)
    print("\n[3F] NEAR Off-Sun Attitude-Tilt Sensitivity (12 Azimuths per Tilt Cone):")
    for tilt_deg in [0.0, 15.0, 30.0]:
        azs = [0.0] if tilt_deg == 0.0 else np.linspace(0.0, 2.0 * np.pi, 12, endpoint=False)
        pks, fals, eals = [], [], []
        for az in azs:
            tr = math.radians(tilt_deg)
            nf = -math.cos(tr) * s_n + math.sin(tr) * (math.cos(az) * u1 + math.sin(az) * u2)
            ft = -nf
            albs = np.array([cap_rad_quad(rs_n[k], rsun_n, nf, RE_E, 0.30, 240.0)[0] for k in range(len(ts_n))])
            vf = np.array([float(np.dot(vs_n[k], ft)) for k in range(len(ts_n))])
            pks.append(float(np.max(albs)))
            fals.append(float(np.trapezoid(albs, dx=120.0)) / 1000.0)
            eals.append(float(np.trapezoid(albs * (vf / vinf_n), dx=120.0)) / 1000.0)
        print(f"  Tilt {tilt_deg:4.1f}°: PeakAlb in [{min(pks):5.1f}, {max(pks):5.1f}] W/m^2 | "
              f"F_alb in [{min(fals):5.1f}, {max(fals):5.1f}] kJ/m^2 | E_alb in [{min(eals):+6.1f}, {max(eals):+6.1f}] kJ/m^2")
        if tilt_deg <= 15.0:
            assert min(eals) > 40.0 and min(pks) > 100.0

    # 3G. Explicit screening-rule predictions for 5 unanalyzed Earth flybys (2015-2026)
    print("\n[3G] Screening-Hypothesis Predictions for 5 Unanalyzed Earth Flybys (2015-2026):")
    print("     Joint rule: (C1: 1st Earth pass) AND (C2: E_alb > 50 kJ/m^2) AND (C3: PeakAlb > 50 W/m^2, T_MLI >= 200 K)")
    un_map = {}
    for name, is_rep in UNANALYZED_FLYBYS:
        st = HORIZONS_STATES[name]
        oe = osculating_elements(np.array(st['r']), np.array(st['v']))
        res = analyze_flyby_rad(name)
        un_map[name] = res
        cd = math.cos(math.radians(oe['d_in'])) - math.cos(math.radians(oe['d_out']))
        p_and = K_AND * oe['v_inf'] * 1e6 * cd
        p_bis = 2.4 * (RE_E / (RE_E + oe['hp'])) * (OMEGA_E * RE_E / C_KM) * oe['v_inf'] * 1e6 * cd
        c1 = not is_rep
        c2 = res['E_alb'] > 50.0
        c3 = res['pk_alb'] > 50.0
        pred_single_1st = "POS" if (c1 and c2) else "NULL"
        pred_joint = "POS" if (c1 and c2 and c3) else "NULL"
        fails = [lbl for lbl, ok in [("C1:repeat", c1), ("C2:E_alb<=50", c2), ("C3:PkAlb<=50", c3)] if not ok]
        print(f"  {name:14s}: 1st={'Y' if c1 else 'N'}, h_p={oe['hp']:7.1f} km, psi_p={res['psi_p']:5.1f}°, "
              f"PkAlb={res['pk_alb']:5.1f} W/m^2, E_alb={res['E_alb']:+6.1f} kJ/m^2, T_MLI={res['T_mli']:5.1f} K, "
              f"mdot={res['mdot_mli']:.2e} | And08={p_and:+5.2f}, Bis24={p_bis:+5.2f} | "
              f"C1&C2={pred_single_1st:4s}, Joint={pred_joint:4s} (fails: {', '.join(fails)})")
        assert pred_joint == "NULL"
        assert res['pk_alb'] < 35.0 and res['T_mli'] < 195.0

    # Explicitly assert OSIRIS-REx and JUICE Earth-2 exceed E_alb > 50 yet are strongly thermally suppressed
    supp_near_osiris = rad_map['NEAR']['mdot_mli'] / un_map['OSIRIS-REx']['mdot_mli']
    supp_near_juice2 = rad_map['NEAR']['mdot_mli'] / un_map['JUICE Earth-2']['mdot_mli']
    print(f"  [Threshold Divergence Check] OSIRIS-REx (E_alb={un_map['OSIRIS-REx']['E_alb']:+.1f} kJ/m^2) and "
          f"JUICE Earth-2 (E_alb={un_map['JUICE Earth-2']['E_alb']:+.1f} kJ/m^2) BOTH exceed 50 kJ/m^2,")
    print(f"    yet Hertz-Knudsen sublimation flux is suppressed by {supp_near_osiris:.2e}x (OSIRIS-REx, T_MLI={un_map['OSIRIS-REx']['T_mli']:.1f} K) "
          f"and {supp_near_juice2:.2e}x (JUICE Earth-2, T_MLI={un_map['JUICE Earth-2']['T_mli']:.1f} K, also repeat pass) vs NEAR.")
    assert un_map['OSIRIS-REx']['E_alb'] > 50.0 and un_map['JUICE Earth-2']['E_alb'] > 50.0
    assert supp_near_osiris > 1e9 and supp_near_juice2 > 1e6


if __name__ == "__main__":
    t0 = time.time()
    run_pillar_1()
    run_pillar_2()
    run_pillar_3()
    elapsed = time.time() - t0
    print("\n" + "=" * 108)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s (offline, zero network calls).")
    print("=" * 108)
